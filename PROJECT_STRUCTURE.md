openloong/
├── docker-compose.yml    # Docker 编排配置（与 OpenClaw 一致）
├── Dockerfile            # Docker 镜像构建
├── requirements.txt      # Python 依赖
├── .env.example          # 环境变量示例
├── src/
│   └── openloong/
│       ├── __init__.py
│       ├── main.py
│       ├── config.py
│       ├── agent/
│       │   ├── __init__.py
│       │   ├── core.py
│       │   ├── tool.py
│       │   ├── skill.py
│       │   └── memory.py
│       ├── tools/
│       │   ├── __init__.py
│       │   ├── computer_use.py
│       │   ├── browser.py
│       │   └── system.py
│       ├── ui/
│       │   ├── __init__.py
│       │   ├── app.py
│       │   └── templates/
│       │       └── index.html
│       └── utils/
│           ├── __init__.py
│           └── logger.py
└── tests/
    └── __init__.py
