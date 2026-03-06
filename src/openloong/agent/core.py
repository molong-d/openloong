import asyncio
import json
from typing import Any, Callable, Dict, List, Optional
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

from ..config import Config
from .tool import Tool, ToolRegistry
from .skill import Skill, SkillManager
from .memory import Memory


class AgentConfig:
    def __init__(
        self,
        model: str = "gpt-4o",
        provider: str = "openai",
        max_tokens: int = 4096,
        temperature: float = 0.7,
        system_prompt: str = ""
    ):
        self.model = model
        self.provider = provider
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.system_prompt = system_prompt


class Agent:
    def __init__(
        self,
        config: Optional[AgentConfig] = None,
        tool_registry: Optional[ToolRegistry] = None,
        skill_manager: Optional[SkillManager] = None,
        memory: Optional[Memory] = None
    ):
        self.config = config or AgentConfig(
            system_prompt="""你是一个强大的AI助手，可以帮助用户完成各种任务。
你具备以下能力：
1. 通过屏幕截图理解当前界面内容
2. 控制鼠标和键盘进行操作
3. 使用浏览器自动化工具浏览网页
4. 读写文件、执行命令

请按照用户的要求执行任务，并在需要时请求使用工具。"""
        )
        
        self.tool_registry = tool_registry or ToolRegistry()
        self.skill_manager = skill_manager or SkillManager()
        self.memory = memory or Memory(Config.MEMORY_FILE)
        
        self._client: Optional[AsyncOpenAI | AsyncAnthropic] = None
        self._init_client()
    
    def _init_client(self) -> None:
        if self.config.provider == "openai":
            self._client = AsyncOpenAI(api_key=Config.OPENAI_API_KEY)
        elif self.config.provider == "anthropic":
            self._client = AsyncAnthropic(api_key=Config.ANTHROPIC_API_KEY)
    
    async def chat(
        self,
        message: str,
        context: Optional[Dict[str, Any]] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        self.memory.add_message("user", message)
        
        messages = self._build_messages(context)
        
        tools = self.tool_registry.get_openai_tools()
        
        if stream:
            return await self._chat_stream(messages, tools)
        
        response = await self._client.chat.completions.create(
            model=self.config.model,
            messages=messages,
            tools=tools if tools else None,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature
        )
        
        assistant_message = response.choices[0].message
        self.memory.add_message("assistant", assistant_message.content)
        
        result = {
            "content": assistant_message.content,
            "tool_calls": []
        }
        
        if assistant_message.tool_calls:
            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)
                
                tool = self.tool_registry.get(tool_name)
                if tool:
                    tool_result = await tool.execute(**tool_args)
                    result["tool_calls"].append({
                        "tool": tool_name,
                        "args": tool_args,
                        "result": tool_result
                    })
                    
                    messages.append({
                        "role": "assistant",
                        "content": assistant_message.content,
                        "tool_calls": [
                            {
                                "id": tool_call.id,
                                "type": "function",
                                "function": {
                                    "name": tool_name,
                                    "arguments": tool_call.function.arguments
                                }
                            }
                        ]
                    })
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(tool_result)
                    })
                    
                    response2 = await self._client.chat.completions.create(
                        model=self.config.model,
                        messages=messages,
                        max_tokens=self.config.max_tokens
                    )
                    
                    final_message = response2.choices[0].message.content
                    self.memory.add_message("assistant", final_message)
                    result["content"] = final_message
        
        self.memory.save()
        return result
    
    async def _chat_stream(self, messages: List[Dict], tools: List[Dict]) -> Dict[str, Any]:
        response = await self._client.chat.completions.create(
            model=self.config.model,
            messages=messages,
            tools=tools if tools else None,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            stream=True
        )
        
        collected_content = ""
        async for chunk in response:
            if chunk.choices[0].delta.content:
                collected_content += chunk.choices[0].delta.content
        
        return {"content": collected_content, "stream": True}
    
    def _build_messages(self, context: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        messages = []
        
        active_skill = self.skill_manager.get_active_skill()
        if active_skill:
            system_content = f"{self.config.system_prompt}\n\n当前技能: {active_skill.metadata.name}\n{active_skill.instructions}"
        else:
            system_content = self.config.system_prompt
        
        messages.append({"role": "system", "content": system_content})
        
        history = self.memory.get_conversation_history(limit=20)
        messages.extend(history)
        
        if context:
            context_msg = json.dumps(context, ensure_ascii=False)
            messages.append({"role": "system", "content": f"上下文信息: {context_msg}"})
        
        return messages
    
    async def run_task(
        self,
        task: str,
        max_steps: int = 100,
        on_step: Optional[Callable] = None
    ) -> Dict[str, Any]:
        self.memory.add_task({"task": task, "status": "started"})
        
        steps = []
        current_step = 0
        
        while current_step < max_steps:
            result = await self.chat(task)
            
            steps.append({
                "step": current_step + 1,
                "task": task,
                "result": result
            })
            
            if on_step:
                await on_step(result)
            
            if not result.get("tool_calls"):
                break
            
            current_step += 1
        
        self.memory.add_task({"task": task, "status": "completed", "steps": len(steps)})
        
        return {
            "task": task,
            "completed": current_step < max_steps,
            "steps": steps
        }
    
    def add_tool(self, tool: Tool) -> None:
        self.tool_registry.register(tool)
    
    def add_skill(self, skill: Skill) -> None:
        self.skill_manager.register(skill)
    
    def activate_skill(self, name: str) -> bool:
        return self.skill_manager.activate(name)
    
    def deactivate_skill(self) -> None:
        self.skill_manager.deactivate()
