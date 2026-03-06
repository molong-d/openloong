import asyncio
import base64
from pathlib import Path
from typing import Any, Dict, List, Optional

from playwright.async_api import async_playwright, Browser, Page, ElementHandle
from PIL import Image

from ..config import Config
from ..agent.tool import Tool, ToolParameter


class BrowserAutomation:
    def __init__(self, headless: bool = False):
        self.headless = headless
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._page: Optional[Page] = None
    
    async def start(self) -> Dict[str, Any]:
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(headless=self.headless)
        self._page = await self._browser.new_page()
        return {"status": "started", "headless": self.headless}
    
    async def close(self) -> Dict[str, Any]:
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        self._browser = None
        self._page = None
        self._playwright = None
        return {"status": "closed"}
    
    async def navigate(self, url: str) -> Dict[str, Any]:
        if not self._page:
            await self.start()
        await self._page.goto(url)
        title = await self._page.title()
        return {"status": "navigated", "url": url, "title": title}
    
    async def screenshot(self, save_path: Optional[Path] = None, full_page: bool = False) -> str:
        if not self._page:
            return {"error": "Browser not started"}
        
        content = await self._page.screenshot(full_page=full_page)
        
        if save_path:
            save_path.parent.mkdir(parents=True, exist_ok=True)
            with open(save_path, 'wb') as f:
                f.write(content)
        
        return base64.b64encode(content).decode('utf-8')
    
    async def get_page_content(self) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        title = await self._page.title()
        url = self._page.url
        html = await self._page.content()
        
        return {"title": title, "url": url, "html": html[:5000]}
    
    async def click(self, selector: str) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.click(selector)
        return {"status": "clicked", "selector": selector}
    
    async def fill(self, selector: str, text: str) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.fill(selector, text)
        return {"status": "filled", "selector": selector, "text": text}
    
    async def type_text(self, selector: str, text: str, delay: int = 0) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.type(selector, text, delay=delay)
        return {"status": "typed", "selector": selector, "text": text}
    
    async def press(self, selector: str, key: str) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.press(selector, key)
        return {"status": "pressed", "selector": selector, "key": key}
    
    async def select(self, selector: str, value: str) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.select_option(selector, value)
        return {"status": "selected", "selector": selector, "value": value}
    
    async def hover(self, selector: str) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.hover(selector)
        return {"status": "hovered", "selector": selector}
    
    async def wait_for_selector(self, selector: str, timeout: int = 30000) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.wait_for_selector(selector, timeout=timeout)
        return {"status": "found", "selector": selector}
    
    async def wait_for_navigation(self, timeout: int = 30000) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.wait_for_load_state('networkidle', timeout=timeout)
        return {"status": "navigated"}
    
    async def evaluate(self, script: str) -> Any:
        if not self._page:
            return {"error": "Browser not started"}
        
        return await self._page.evaluate(script)
    
    async def get_elements(self, selector: str) -> List[Dict[str, Any]]:
        if not self._page:
            return [{"error": "Browser not started"}]
        
        elements = await self._page.query_selector_all(selector)
        results = []
        
        for el in elements:
            tag = await el.evaluate('el => el.tagName')
            text = await el.evaluate('el => el.textContent')
            href = await el.evaluate('el => el.href')
            results.append({
                "tag": tag,
                "text": text[:200] if text else "",
                "href": href
            })
        
        return results
    
    async def go_back(self) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.go_back()
        return {"status": "went_back"}
    
    async def go_forward(self) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.go_forward()
        return {"status": "went_forward"}
    
    async def reload(self) -> Dict[str, Any]:
        if not self._page:
            return {"error": "Browser not started"}
        
        await self._page.reload()
        return {"status": "reloaded"}


def create_browser_tools(browser: BrowserAutomation) -> list[Tool]:
    async def _start():
        return await browser.start()
    
    async def _close():
        return await browser.close()
    
    async def _navigate(url: str):
        return await browser.navigate(url)
    
    async def _screenshot(save_path: str = None, full_page: bool = False):
        return await browser.screenshot(
            Path(save_path) if save_path else None,
            full_page
        )
    
    async def _get_content():
        return await browser.get_page_content()
    
    async def _click(selector: str):
        return await browser.click(selector)
    
    async def _fill(selector: str, text: str):
        return await browser.fill(selector, text)
    
    async def _type(selector: str, text: str, delay: int = 0):
        return await browser.type_text(selector, text, delay)
    
    async def _press(selector: str, key: str):
        return await browser.press(selector, key)
    
    async def _select(selector: str, value: str):
        return await browser.select(selector, value)
    
    async def _hover(selector: str):
        return await browser.hover(selector)
    
    async def _wait_selector(selector: str, timeout: int = 30000):
        return await browser.wait_for_selector(selector, timeout)
    
    async def _get_elements(selector: str):
        return await browser.get_elements(selector)
    
    async def _go_back():
        return await browser.go_back()
    
    async def _go_forward():
        return await browser.go_forward()
    
    async def _reload():
        return await browser.reload()
    
    return [
        Tool(
            name="browser_start",
            description="启动浏览器",
            parameters=[],
            function=_start
        ),
        Tool(
            name="browser_close",
            description="关闭浏览器",
            parameters=[],
            function=_close
        ),
        Tool(
            name="browser_navigate",
            description="导航到指定URL",
            parameters=[
                ToolParameter(name="url", description="目标URL", type="string", required=True)
            ],
            function=_navigate
        ),
        Tool(
            name="browser_screenshot",
            description="截取当前页面截图",
            parameters=[
                ToolParameter(name="save_path", description="保存路径(可选)", type="string", required=False),
                ToolParameter(name="full_page", description="是否截取完整页面", type="boolean", required=False, default=False)
            ],
            function=_screenshot
        ),
        Tool(
            name="browser_get_content",
            description="获取当前页面内容",
            parameters=[],
            function=_get_content
        ),
        Tool(
            name="browser_click",
            description="点击指定元素",
            parameters=[
                ToolParameter(name="selector", description="CSS选择器", type="string", required=True)
            ],
            function=_click
        ),
        Tool(
            name="browser_fill",
            description="填写表单输入框",
            parameters=[
                ToolParameter(name="selector", description="CSS选择器", type="string", required=True),
                ToolParameter(name="text", description="要填写的文本", type="string", required=True)
            ],
            function=_fill
        ),
        Tool(
            name="browser_type",
            description="输入文本(带延迟)",
            parameters=[
                ToolParameter(name="selector", description="CSS选择器", type="string", required=True),
                ToolParameter(name="text", description="要输入的文本", type="string", required=True),
                ToolParameter(name="delay", description="每个字符延迟(毫秒)", type="integer", required=False, default=0)
            ],
            function=_type
        ),
        Tool(
            name="browser_press",
            description="按键",
            parameters=[
                ToolParameter(name="selector", description="CSS选择器", type="string", required=True),
                ToolParameter(name="key", description="按键名称", type="string", required=True)
            ],
            function=_press
        ),
        Tool(
            name="browser_select",
            description="选择下拉选项",
            parameters=[
                ToolParameter(name="selector", description="CSS选择器", type="string", required=True),
                ToolParameter(name="value", description="选项值", type="string", required=True)
            ],
            function=_select
        ),
        Tool(
            name="browser_hover",
            description="悬停",
            parameters=[
                ToolParameter(name="selector", description="CSS选择器", type="string", required=True)
            ],
            function=_hover
        ),
        Tool(
            name="browser_wait_selector",
            description="等待元素出现",
            parameters=[
                ToolParameter(name="selector", description="CSS选择器", type="string", required=True),
                ToolParameter(name="timeout", description="超时时间(毫秒)", type="integer", required=False, default=30000)
            ],
            function=_wait_selector
        ),
        Tool(
            name="browser_get_elements",
            description="获取所有匹配元素",
            parameters=[
                ToolParameter(name="selector", description="CSS选择器", type="string", required=True)
            ],
            function=_get_elements
        ),
        Tool(
            name="browser_go_back",
            description="后退",
            parameters=[],
            function=_go_back
        ),
        Tool(
            name="browser_go_forward",
            description="前进",
            parameters=[],
            function=_go_forward
        ),
        Tool(
            name="browser_reload",
            description="刷新",
            parameters=[],
            function=_reload
        )
    ]
