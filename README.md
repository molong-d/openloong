# 🦁 openLoong

<p align="center">
  <img src="https://img.shields.io/badge/version-0.1.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/python-3.11+-green" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange" alt="License">
</p>

openLoong 是 OpenClaw 的简化版本实现，是一个强大的本地运行 AI 助手框架。

## ✨ 特性

- 🤖 **AI Agent** - 基于大语言模型的智能代理
- 🖥️ **Computer Use** - 控制鼠标、键盘、截取屏幕
- 🌐 **浏览器自动化** - 使用 Playwright 控制浏览器
- 📁 **文件系统操作** - 读写文件、执行命令
- 💾 **记忆系统** - 持久化对话历史和任务记录
- 🎯 **Tools & Skills** - 可扩展的工具和技能系统
- 🎨 **Web UI** - 现代化的图形界面

## 🚀 快速开始（与 OpenClaw 相同的方式）

### 前置要求

- Docker Desktop (Windows/Mac/Linux)
- OpenAI API Key 或 Anthropic API Key

### 启动步骤

```bash
# 1. 克隆项目
git clone https://github.com/your-repo/openloong.git
cd openloong

# 2. 复制环境配置
copy .env.example .env
# 编辑 .env 填入你的 API Key

# 3. 一键启动（Docker Compose）
docker-compose up -d
```

然后在浏览器打开 http://localhost:8000

### 停止服务

```bash
docker-compose down
```

## 🔧 配置说明

编辑 `.env` 文件：

```env
# 选择 AI 提供商 (openai 或 anthropic)
DEFAULT_PROVIDER=openai

# OpenAI 配置
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4o

# Anthropic 配置 (二选一)
ANTHROPIC_API_KEY=your-anthropic-api-key
ANTHROPIC_MODEL=claude-sonnet-4-20250514

# 浏览器模式 (Docker 中建议设为 true)
BROWSER_HEADLESS=false
```

## 📖 API 端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `http://localhost:8000` | GET | Web UI 界面 |
| `/chat` | POST | 发送消息 |
| `/task` | POST | 运行任务 |
| `/tools` | GET | 列出工具 |
| `/skills` | GET | 列出技能 |
| `/browser/start` | POST | 启动浏览器 |
| `/screenshot` | POST | 截屏 |
| `/memory` | GET | 获取记忆 |

## 🛠️ 可用工具

### Computer Use
- `take_screenshot` - 截取屏幕
- `move_mouse` / `click` / `double_click` - 鼠标控制
- `scroll` / `type_text` / `press_key` / `hotkey` - 键盘控制

### Browser (Playwright)
- `browser_start` / `browser_navigate` - 浏览器控制
- `browser_click` / `browser_fill` / `browser_type` - 页面操作
- `browser_screenshot` - 页面截图

### System
- `read_file` / `write_file` - 文件操作
- `execute_command` - 执行命令
- `get_system_info` - 系统信息

## 📁 项目结构

```
openloong/
├── docker-compose.yml    # Docker 编排配置
├── Dockerfile            # Docker 镜像构建
├── requirements.txt      # Python 依赖
├── .env.example          # 环境变量示例
├── src/openloong/
│   ├── agent/            # Agent 核心
│   ├── tools/            # 工具实现
│   └── ui/               # Web 界面
└── README.md
```

## ⚠️ 注意事项

1. **API 费用**: 使用 OpenAI/Anthropic API 会产生费用
2. **Docker 权限**: 需要privileged 模式来控制鼠标/键盘
3. **开发模式**: 如需修改代码，可以挂载源代码目录

## 📝 License

MIT License
