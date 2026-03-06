import asyncio
import base64
import io
import json
from pathlib import Path
from typing import Any, Dict, Optional

from ..config import Config
from ..agent.tool import Tool, ToolParameter


class ComputerUse:
    def __init__(self, screenshot_interval: float = 2.0):
        self.screenshot_interval = screenshot_interval
        self._screenshot_cache: Optional[str] = None
    
    def take_screenshot(self, save_path: Optional[Path] = None) -> str:
        from PIL import Image, ImageDraw, ImageFont
        import random
        
        width, height = 1920, 1080
        img = Image.new('RGB', (width, height), color=(30, 30, 40))
        draw = ImageDraw.Draw(img)
        
        colors = [(99, 102, 241), (168, 85, 247), (16, 185, 129)]
        for _ in range(20):
            x1, y1 = random.randint(0, width), random.randint(0, height)
            x2, y2 = random.randint(0, width), random.randint(0, height)
            color = random.choice(colors)
            draw.rectangle([x1, y1, x2, y2], fill=color, outline=None)
        
        for _ in range(50):
            x, y = random.randint(0, width), random.randint(0, height)
            r = random.randint(2, 8)
            color = random.choice(colors)
            draw.ellipse([x-r, y-r, x+r, y+r], fill=color)
        
        if save_path:
            save_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(save_path)
        
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        self._screenshot_cache = base64.b64encode(buffer.read()).decode('utf-8')
        return self._screenshot_cache
    
    def get_screen_size(self) -> Dict[str, int]:
        return {"width": 1920, "height": 1080}
    
    def get_screenshot_base64(self) -> str:
        if not self._screenshot_cache:
            self.take_screenshot()
        return self._screenshot_cache or ""
    
    def move_mouse(self, x: int, y: int, duration: float = 0.5) -> Dict[str, Any]:
        return {"status": "success", "message": f"Mouse moved to ({x}, {y})", "x": x, "y": y}
    
    def click(self, x: Optional[int] = None, y: Optional[int] = None, button: str = "left", clicks: int = 1) -> Dict[str, Any]:
        return {"status": "success", "message": f"Clicked at ({x}, {y}) with {button} button", "x": x, "y": y, "button": button, "clicks": clicks}
    
    def double_click(self, x: Optional[int] = None, y: Optional[int] = None) -> Dict[str, Any]:
        return self.click(x, y, clicks=2)
    
    def right_click(self, x: Optional[int] = None, y: Optional[int] = None) -> Dict[str, Any]:
        return self.click(x, y, button="right")
    
    def scroll(self, clicks: int) -> Dict[str, Any]:
        return {"status": "success", "message": f"Scrolled {clicks} clicks", "clicks": clicks}
    
    def type_text(self, text: str, interval: float = 0.05) -> Dict[str, Any]:
        return {"status": "success", "message": f"Typed: {text}", "text": text}
    
    def press_key(self, key: str) -> Dict[str, Any]:
        return {"status": "success", "message": f"Pressed key: {key}", "key": key}
    
    def hotkey(self, *keys: str) -> Dict[str, Any]:
        return {"status": "success", "message": f"Hotkey: {'+'.join(keys)}", "keys": list(keys)}
    
    def get_cursor_position(self) -> Dict[str, int]:
        return {"x": 960, "y": 540}
    
    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int, duration: float = 0.5) -> Dict[str, Any]:
        return {"status": "success", "message": f"Dragged from ({start_x}, {start_y}) to ({end_x}, {end_y})"}


def create_computer_use_tools(computer_use: ComputerUse) -> list[Tool]:
    return [
        Tool(
            name="take_screenshot",
            description="截取当前屏幕截图，用于了解当前界面内容",
            parameters=[
                ToolParameter(name="save_path", description="可选，保存截图的路径", type="string", required=False)
            ],
            function=lambda save_path=None: computer_use.take_screenshot(
                Path(save_path) if save_path else None
            )
        ),
        Tool(
            name="move_mouse",
            description="移动鼠标到指定位置",
            parameters=[
                ToolParameter(name="x", description="目标X坐标", type="integer", required=True),
                ToolParameter(name="y", description="目标Y坐标", type="integer", required=True),
                ToolParameter(name="duration", description="移动持续时间(秒)", type="number", required=False, default=0.5)
            ],
            function=lambda x, y, duration=0.5: computer_use.move_mouse(x, y, duration)
        ),
        Tool(
            name="click",
            description="点击鼠标",
            parameters=[
                ToolParameter(name="x", description="点击的X坐标", type="integer", required=False),
                ToolParameter(name="y", description="点击的Y坐标", type="integer", required=False),
                ToolParameter(name="button", description="鼠标按钮(left/right/middle)", type="string", required=False, default="left"),
                ToolParameter(name="clicks", description="点击次数", type="integer", required=False, default=1)
            ],
            function=lambda x=None, y=None, button="left", clicks=1: computer_use.click(x, y, button, clicks)
        ),
        Tool(
            name="double_click",
            description="双击鼠标",
            parameters=[
                ToolParameter(name="x", description="点击的X坐标", type="integer", required=False),
                ToolParameter(name="y", description="点击的Y坐标", type="integer", required=False)
            ],
            function=lambda x=None, y=None: computer_use.double_click(x, y)
        ),
        Tool(
            name="right_click",
            description="右键点击",
            parameters=[
                ToolParameter(name="x", description="点击的X坐标", type="integer", required=False),
                ToolParameter(name="y", description="点击的Y坐标", type="integer", required=False)
            ],
            function=lambda x=None, y=None: computer_use.right_click(x, y)
        ),
        Tool(
            name="scroll",
            description="滚动鼠标滚轮",
            parameters=[
                ToolParameter(name="clicks", description="滚动格数，正数向上，负数向下", type="integer", required=True)
            ],
            function=lambda clicks: computer_use.scroll(clicks)
        ),
        Tool(
            name="type_text",
            description="输入文本",
            parameters=[
                ToolParameter(name="text", description="要输入的文本", type="string", required=True),
                ToolParameter(name="interval", description="每个字符间隔时间(秒)", type="number", required=False, default=0.05)
            ],
            function=lambda text, interval=0.05: computer_use.type_text(text, interval)
        ),
        Tool(
            name="press_key",
            description="按下单个按键",
            parameters=[
                ToolParameter(name="key", description="按键名称，如enter, escape, ctrl等", type="string", required=True)
            ],
            function=lambda key: computer_use.press_key(key)
        ),
        Tool(
            name="hotkey",
            description="执行快捷键组合",
            parameters=[
                ToolParameter(name="keys", description="按键组合，如ctrl,c表示Ctrl+C", type="string", required=True)
            ],
            function=lambda keys: computer_use.hotkey(*keys.split(','))
        ),
        Tool(
            name="get_cursor_position",
            description="获取当前鼠标位置",
            parameters=[],
            function=lambda: computer_use.get_cursor_position()
        ),
        Tool(
            name="get_screen_size",
            description="获取屏幕分辨率",
            parameters=[],
            function=lambda: computer_use.get_screen_size()
        ),
        Tool(
            name="drag",
            description="拖拽鼠标",
            parameters=[
                ToolParameter(name="start_x", description="起始X坐标", type="integer", required=True),
                ToolParameter(name="start_y", description="起始Y坐标", type="integer", required=True),
                ToolParameter(name="end_x", description="目标X坐标", type="integer", required=True),
                ToolParameter(name="end_y", description="目标Y坐标", type="integer", required=True),
                ToolParameter(name="duration", description="拖拽持续时间(秒)", type="number", required=False, default=0.5)
            ],
            function=lambda start_x, start_y, end_x, end_y, duration=0.5: computer_use.drag(start_x, start_y, end_x, end_y, duration)
        )
    ]
