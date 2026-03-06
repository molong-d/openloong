from typing import Any, Dict, Optional
from pydantic import BaseModel, Field
import json
from pathlib import Path


class SkillMetadata(BaseModel):
    name: str
    description: str
    version: str = "1.0.0"
    author: Optional[str] = None
    tags: list[str] = Field(default_factory=list)


class Skill(BaseModel):
    metadata: SkillMetadata
    instructions: str
    tools: list[str] = Field(default_factory=list)
    examples: list[str] = Field(default_factory=list)
    
    class Config:
        arbitrary_types_allowed = True
    
    def __init__(self, **data):
        super().__init__(**data)
        self._handler = data.get('handler')
    
    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if self._handler:
            return await self._handler(context)
        return {"status": "success", "message": "Skill executed"}


class SkillManager:
    def __init__(self):
        self._skills: Dict[str, Skill] = {}
        self._active_skill: Optional[Skill] = None
    
    def register(self, skill: Skill) -> None:
        self._skills[skill.metadata.name] = skill
    
    def get(self, name: str) -> Optional[Skill]:
        return self._skills.get(name)
    
    def list_skills(self) -> list[Skill]:
        return list(self._skills.values())
    
    def activate(self, name: str) -> bool:
        skill = self.get(name)
        if skill:
            self._active_skill = skill
            return True
        return False
    
    def deactivate(self) -> None:
        self._active_skill = None
    
    def get_active_skill(self) -> Optional[Skill]:
        return self._active_skill
    
    def load_from_file(self, file_path: Path) -> None:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            skill = Skill(**data)
            self.register(skill)
    
    def save_to_file(self, file_path: Path) -> None:
        data = {
            "metadata": self._active_skill.metadata.model_dump() if self._active_skill else {},
            "instructions": self._active_skill.instructions if self._active_skill else "",
            "tools": self._active_skill.tools if self._active_skill else [],
            "examples": self._active_skill.examples if self._active_skill else []
        }
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
