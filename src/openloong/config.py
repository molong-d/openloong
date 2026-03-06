import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")


class Config:
    PROJECT_NAME = "openloong"
    VERSION = "0.1.0"
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
    
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
    
    DEFAULT_PROVIDER = os.getenv("DEFAULT_PROVIDER", "openai")
    
    SCREENSHOT_INTERVAL = 2.0
    MAX_STEPS_PER_TASK = 100
    MAX_TOKENS = 4096
    
    WORKSPACE_DIR = Path(os.getenv("WORKSPACE_DIR", "/app/workspace"))
    MEMORY_FILE = Path(os.getenv("MEMORY_FILE", "/app/memory.json"))
    
    BROWSER_HEADLESS = os.getenv("BROWSER_HEADLESS", "false").lower() == "true"
    
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
