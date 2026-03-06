from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import json
from pathlib import Path


class Message(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ConversationContext(BaseModel):
    messages: List[Message] = Field(default_factory=list)
    task_history: List[Dict[str, Any]] = Field(default_factory=list)
    variables: Dict[str, Any] = Field(default_factory=dict)


class Memory:
    def __init__(self, memory_file: Optional[Path] = None):
        self.memory_file = memory_file
        self.context = ConversationContext()
        self._load()
    
    def _load(self) -> None:
        if self.memory_file and self.memory_file.exists():
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.context = ConversationContext(**data)
            except Exception:
                pass
    
    def save(self) -> None:
        if self.memory_file:
            self.memory_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(
                    self.context.model_dump(mode='json'),
                    f,
                    indent=2,
                    ensure_ascii=False,
                    default=str
                )
    
    def add_message(self, role: str, content: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        message = Message(
            role=role,
            content=content,
            metadata=metadata or {}
        )
        self.context.messages.append(message)
        self.save()
    
    def get_messages(self) -> List[Message]:
        return self.context.messages
    
    def get_conversation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        recent = self.context.messages[-limit:] if self.context.messages else []
        return [
            {"role": msg.role, "content": msg.content}
            for msg in recent
        ]
    
    def set_variable(self, key: str, value: Any) -> None:
        self.context.variables[key] = value
        self.save()
    
    def get_variable(self, key: str, default: Any = None) -> Any:
        return self.context.variables.get(key, default)
    
    def clear(self) -> None:
        self.context = ConversationContext()
        self.save()
    
    def add_task(self, task: Dict[str, Any]) -> None:
        task_entry = {
            **task,
            "timestamp": datetime.now().isoformat()
        }
        self.context.task_history.append(task_entry)
        self.save()
    
    def get_task_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        return self.context.task_history[-limit:]
