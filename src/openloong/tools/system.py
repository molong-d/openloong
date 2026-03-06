import os
import subprocess
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..agent.tool import Tool, ToolParameter


def read_file(file_path: str, encoding: str = "utf-8") -> Dict[str, Any]:
    path = Path(file_path)
    if not path.exists():
        return {"error": f"File not found: {file_path}"}
    
    try:
        content = path.read_text(encoding=encoding)
        return {"status": "success", "content": content, "path": str(path)}
    except Exception as e:
        return {"error": str(e)}


def write_file(file_path: str, content: str, encoding: str = "utf-8") -> Dict[str, Any]:
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        path.write_text(content, encoding=encoding)
        return {"status": "success", "path": str(path), "bytes": len(content)}
    except Exception as e:
        return {"error": str(e)}


def append_file(file_path: str, content: str, encoding: str = "utf-8") -> Dict[str, Any]:
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(path, 'a', encoding=encoding) as f:
            f.write(content)
        return {"status": "success", "path": str(path), "bytes": len(content)}
    except Exception as e:
        return {"error": str(e)}


def list_directory(path: str = ".") -> Dict[str, Any]:
    dir_path = Path(path)
    if not dir_path.exists():
        return {"error": f"Directory not found: {path}"}
    
    try:
        items = []
        for item in dir_path.iterdir():
            items.append({
                "name": item.name,
                "type": "directory" if item.is_dir() else "file",
                "size": item.stat().st_size if item.is_file() else 0
            })
        return {"status": "success", "path": str(dir_path), "items": items}
    except Exception as e:
        return {"error": str(e)}


def create_directory(path: str) -> Dict[str, Any]:
    dir_path = Path(path)
    try:
        dir_path.mkdir(parents=True, exist_ok=True)
        return {"status": "success", "path": str(dir_path)}
    except Exception as e:
        return {"error": str(e)}


def delete_file(path: str) -> Dict[str, Any]:
    file_path = Path(path)
    try:
        if file_path.is_dir():
            shutil.rmtree(file_path)
        else:
            file_path.unlink()
        return {"status": "success", "path": str(file_path)}
    except Exception as e:
        return {"error": str(e)}


def copy_file(source: str, destination: str) -> Dict[str, Any]:
    src = Path(source)
    dst = Path(destination)
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_dir():
            shutil.copytree(src, dst)
        else:
            shutil.copy2(src, dst)
        return {"status": "success", "from": str(src), "to": str(dst)}
    except Exception as e:
        return {"error": str(e)}


def move_file(source: str, destination: str) -> Dict[str, Any]:
    src = Path(source)
    dst = Path(destination)
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        return {"status": "success", "from": str(src), "to": str(dst)}
    except Exception as e:
        return {"error": str(e)}


def execute_command(command: str, cwd: Optional[str] = None, timeout: int = 60) -> Dict[str, Any]:
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return {
            "status": "success",
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr
        }
    except subprocess.TimeoutExpired:
        return {"error": "Command timed out"}
    except Exception as e:
        return {"error": str(e)}


def get_file_info(path: str) -> Dict[str, Any]:
    file_path = Path(path)
    if not file_path.exists():
        return {"error": f"File not found: {path}"}
    
    try:
        stat = file_path.stat()
        return {
            "status": "success",
            "path": str(file_path),
            "name": file_path.name,
            "type": "directory" if file_path.is_dir() else "file",
            "size": stat.st_size,
            "modified": stat.st_mtime,
            "created": stat.st_ctime
        }
    except Exception as e:
        return {"error": str(e)}


def search_files(directory: str, pattern: str) -> Dict[str, Any]:
    dir_path = Path(directory)
    if not dir_path.exists():
        return {"error": f"Directory not found: {directory}"}
    
    try:
        matches = list(dir_path.rglob(pattern))
        results = []
        for match in matches[:50]:
            results.append(str(match))
        return {"status": "success", "pattern": pattern, "matches": results, "count": len(results)}
    except Exception as e:
        return {"error": str(e)}


def get_environment_variables() -> Dict[str, Any]:
    try:
        return {"status": "success", "variables": dict(os.environ)}
    except Exception as e:
        return {"error": str(e)}


def get_system_info() -> Dict[str, Any]:
    import platform
    import sys
    
    return {
        "status": "success",
        "platform": platform.platform(),
        "python_version": sys.version,
        "architecture": platform.machine(),
        "processor": platform.processor()
    }


def create_system_tools() -> list[Tool]:
    return [
        Tool(
            name="read_file",
            description="读取文件内容",
            parameters=[
                ToolParameter(name="file_path", description="文件路径", type="string", required=True),
                ToolParameter(name="encoding", description="文件编码", type="string", required=False, default="utf-8")
            ],
            function=read_file
        ),
        Tool(
            name="write_file",
            description="写入文件内容",
            parameters=[
                ToolParameter(name="file_path", description="文件路径", type="string", required=True),
                ToolParameter(name="content", description="文件内容", type="string", required=True),
                ToolParameter(name="encoding", description="文件编码", type="string", required=False, default="utf-8")
            ],
            function=write_file
        ),
        Tool(
            name="append_file",
            description="追加内容到文件",
            parameters=[
                ToolParameter(name="file_path", description="文件路径", type="string", required=True),
                ToolParameter(name="content", description="追加内容", type="string", required=True),
                ToolParameter(name="encoding", description="文件编码", type="string", required=False, default="utf-8")
            ],
            function=append_file
        ),
        Tool(
            name="list_directory",
            description="列出目录内容",
            parameters=[
                ToolParameter(name="path", description="目录路径", type="string", required=False, default=".")
            ],
            function=list_directory
        ),
        Tool(
            name="create_directory",
            description="创建目录",
            parameters=[
                ToolParameter(name="path", description="目录路径", type="string", required=True)
            ],
            function=create_directory
        ),
        Tool(
            name="delete_file",
            description="删除文件或目录",
            parameters=[
                ToolParameter(name="path", description="文件或目录路径", type="string", required=True)
            ],
            function=delete_file
        ),
        Tool(
            name="copy_file",
            description="复制文件或目录",
            parameters=[
                ToolParameter(name="source", description="源路径", type="string", required=True),
                ToolParameter(name="destination", description="目标路径", type="string", required=True)
            ],
            function=copy_file
        ),
        Tool(
            name="move_file",
            description="移动文件或目录",
            parameters=[
                ToolParameter(name="source", description="源路径", type="string", required=True),
                ToolParameter(name="destination", description="目标路径", type="string", required=True)
            ],
            function=move_file
        ),
        Tool(
            name="execute_command",
            description="执行shell命令",
            parameters=[
                ToolParameter(name="command", description="命令内容", type="string", required=True),
                ToolParameter(name="cwd", description="工作目录", type="string", required=False),
                ToolParameter(name="timeout", description="超时时间(秒)", type="integer", required=False, default=60)
            ],
            function=execute_command
        ),
        Tool(
            name="get_file_info",
            description="获取文件信息",
            parameters=[
                ToolParameter(name="path", description="文件路径", type="string", required=True)
            ],
            function=get_file_info
        ),
        Tool(
            name="search_files",
            description="搜索文件",
            parameters=[
                ToolParameter(name="directory", description="搜索目录", type="string", required=True),
                ToolParameter(name="pattern", description="搜索模式", type="string", required=True)
            ],
            function=search_files
        ),
        Tool(
            name="get_environment_variables",
            description="获取环境变量",
            parameters=[],
            function=get_environment_variables
        ),
        Tool(
            name="get_system_info",
            description="获取系统信息",
            parameters=[],
            function=get_system_info
        )
    ]
