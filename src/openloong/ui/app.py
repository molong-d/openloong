import os
import asyncio
from pathlib import Path

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from ..config import Config
from ..agent.core import Agent, AgentConfig
from ..agent.tool import ToolRegistry
from ..agent.skill import SkillManager
from ..agent.memory import Memory
from ..tools.computer_use import ComputerUse, create_computer_use_tools
from ..tools.browser import BrowserAutomation, create_browser_tools
from ..tools.system import create_system_tools


app = FastAPI(title="openLoong", version=Config.VERSION)

computer_use = ComputerUse(screenshot_interval=Config.SCREENSHOT_INTERVAL)
browser_automation = BrowserAutomation(headless=Config.BROWSER_HEADLESS)

tool_registry = ToolRegistry()
for tool in create_computer_use_tools(computer_use):
    tool_registry.register(tool)
for tool in create_browser_tools(browser_automation):
    tool_registry.register(tool)
for tool in create_system_tools():
    tool_registry.register(tool)

skill_manager = SkillManager()
memory = Memory(Config.MEMORY_FILE)

agent_config = AgentConfig(
    model=Config.OPENAI_MODEL if Config.DEFAULT_PROVIDER == "openai" else Config.ANTHROPIC_MODEL,
    provider=Config.DEFAULT_PROVIDER,
    max_tokens=Config.MAX_TOKENS
)

agent = Agent(
    config=agent_config,
    tool_registry=tool_registry,
    skill_manager=skill_manager,
    memory=memory
)

BASE_DIR = Path(__file__).parent.parent
templates = Jinja2Templates(directory=BASE_DIR / "ui" / "templates")


class ChatRequest(BaseModel):
    message: str
    context: dict = {}


class ToolCallRequest(BaseModel):
    tool_name: str
    parameters: dict = {}


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health():
    return {"status": "ok", "version": Config.VERSION}


@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        result = await agent.chat(request.message, request.context)
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.post("/task")
async def run_task(request: ChatRequest):
    try:
        result = await agent.run_task(request.message, max_steps=Config.MAX_STEPS_PER_TASK)
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.post("/tool")
async def call_tool(request: ToolCallRequest):
    try:
        tool = tool_registry.get(request.tool_name)
        if not tool:
            return JSONResponse(content={"error": f"Tool {request.tool_name} not found"}, status_code=404)
        
        result = await tool.execute(**request.parameters)
        return JSONResponse(content={"result": result})
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.get("/tools")
async def list_tools():
    tools = tool_registry.list_tools()
    return JSONResponse(content=[
        {
            "name": tool.name,
            "description": tool.description,
            "parameters": [p.model_dump() for p in tool.parameters]
        }
        for tool in tools
    ])


@app.get("/skills")
async def list_skills():
    skills = skill_manager.list_skills()
    return JSONResponse(content=[
        {
            "name": s.metadata.name,
            "description": s.metadata.description,
            "version": s.metadata.version
        }
        for s in skills
    ])


@app.post("/skill/{skill_name}/activate")
async def activate_skill(skill_name: str):
    success = skill_manager.activate(skill_name)
    return JSONResponse(content={"success": success})


@app.post("/skill/deactivate")
async def deactivate_skill():
    skill_manager.deactivate()
    return JSONResponse(content={"success": True})


@app.get("/memory")
async def get_memory():
    return JSONResponse(content={
        "messages": [
            {"role": m.role, "content": m.content, "timestamp": m.timestamp.isoformat()}
            for m in memory.get_messages()
        ],
        "tasks": memory.get_task_history()
    })


@app.post("/memory/clear")
async def clear_memory():
    memory.clear()
    return JSONResponse(content={"success": True})


@app.post("/browser/start")
async def start_browser():
    try:
        result = await browser_automation.start()
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.post("/browser/close")
async def close_browser():
    try:
        result = await browser_automation.close()
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.post("/screenshot")
async def take_screenshot():
    try:
        result = computer_use.take_screenshot()
        return JSONResponse(content={"screenshot": result})
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    try:
        while True:
            data = await websocket.receive_text()
            message_data = ChatRequest.model_validate_json(data)
            
            result = await agent.chat(message_data.message)
            await websocket.send_json(result)
            
    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({"error": str(e)})


def create_app() -> FastAPI:
    return app


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
