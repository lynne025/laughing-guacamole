# 🔧 息流工具箱

> 碎片化信息自动化归集工具，让 FlowUs 成为你的第二大脑

## ✨ 功能特性

| 模块 | 功能 | 说明 |
|------|------|------|
| `fnote` | 命令行速记 | 单行速记、多行灵感、待办清单 |
| `fweb` | 网页剪藏 | 普通抓取、浏览器渲染、智能摘要 |
| `fscheduler` | 定时资讯 | 天气、热榜、GitHub 趋势 |
| `ftemplate` | 笔记模板 | 读书笔记、会议纪要、工作周报 |
| `fassist` | 自然语言 | 口语指令，人话操控 |

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆或下载项目
cd flowus_toolbox

# 创建虚拟环境（推荐）
python -m venv venv
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置 Token

```bash
# 复制配置模板
copy .env.example .env

# 编辑 .env，填入你的 FlowUs Token
# 获取方式: FlowUs -> 设置 -> 开发者设置 -> 机器人 Token
```

### 3. 运行

```bash
# 主入口
python main.py --help

# 或直接运行各模块
python -m flowus_toolbox.modules.fnote --help
python -m flowus_toolbox.modules.fweb --help
python -m flowus_toolbox.modules.fscheduler --help
python -m flowus_toolbox.modules.ftemplate --help
python -m flowus_toolbox.modules.fassist --help
```

## 📝 使用示例

### fnote - 命令行速记

```bash
# 快速速记
python main.py fnote "今天天气真好"

# 带标签速记
python main.py fnote "会议纪要" --tag "工作,重要"

# 添加待办
python main.py fnote "完成报告" --todo --due 2024-01-15

# 多行灵感模式
python main.py fnote -m
# 输入多行内容，Ctrl+D 结束

# 查看最近笔记
python main.py fnote --list -n 10
```

### fweb - 网页剪藏

```bash
# 普通网页抓取
python main.py fweb https://example.com

# 高反爬网站（知乎等）
python main.py fweb https://zhihu.com --browser

# 生成智能摘要
python main.py fweb https://article.com --summary

# 列出已收藏
python main.py fweb --list
```

### fscheduler - 定时任务

```bash
# 启动定时任务（每小时执行）
python main.py fscheduler

# 立即执行一次
python main.py fscheduler --once

# 自定义间隔（30分钟）
python main.py fscheduler --interval 1800
```

### ftemplate - 笔记模板

```bash
# 列出所有模板
python main.py ftemplate list

# 创建读书笔记
python main.py ftemplate book

# 创建会议纪要
python main.py ftemplate meeting --host 张三 --participants "李四,王五"

# 创建工作周报
python main.py ftemplate weekly -t "第25周周报"
```

### fassist - 自然语言助手

```bash
# 交互模式
python main.py fassist

# 或直接执行命令
python main.py fassist "记录今天天气真好"
python main.py fassist "添加待办：完成报告"
python main.py fassist "收藏 https://example.com"
```

## ⚙️ 配置说明

### .env 配置项

| 变量 | 必需 | 说明 |
|------|------|------|
| `FLOWUS_TOKEN` | ✅ | FlowUs 机器人 Token |
| `FLOWUS_DEFAULT_PAGE_ID` | - | 默认存储页面ID |
| `FLOWUS_NOTES_DATABASE_ID` | - | 速记数据库ID |
| `FLOWUS_WEBCLIP_DATABASE_ID` | - | 网页剪藏数据库ID |
| `FLOWUS_TODO_DATABASE_ID` | - | 待办数据库ID |
| `OPENAI_API_KEY` | - | OpenAI API（智能摘要） |

## 📦 依赖说明

### 必需
- `requests` - HTTP 请求

### 可选（增强功能）
- `beautifulsoup4` + `lxml` - 网页解析
- `cloudscraper` - 绕过反爬
- `playwright` - 浏览器渲染
- `openai` - AI 摘要
- `python-dotenv` - 环境变量加载

## 🔧 高级用法

### 安装为命令行工具

```bash
# Windows
pip install -e .
flowus fnote "测试"
```

### 使用代理

```bash
# 设置环境变量
set HTTP_PROXY=http://127.0.0.1:7890
set HTTPS_PROXY=http://127.0.0.1:7890
```

### 调试模式

```bash
# 查看详细日志
set LOG_LEVEL=DEBUG
python main.py fnote "测试"
```

## 📄 目录结构

```
flowus_toolbox/
├── main.py                    # 主入口
├── requirements.txt           # 依赖清单
├── .env.example              # 配置模板
├── README.md                  # 说明文档
├── flowus_toolbox/
│   ├── __init__.py
│   ├── core/
│   │   ├── config.py          # 配置管理
│   │   └── flowus_client.py  # API 客户端
│   ├── modules/
│   │   ├── fnote.py           # 速记模块
│   │   ├── fweb.py            # 网页剪藏
│   │   ├── fscheduler.py     # 定时任务
│   │   ├── ftemplate.py       # 模板
│   │   └── fassist.py         # 自然语言
│   └── templates/             # 模板目录
└── tests/                     # 测试目录
```

## 📜 协议

MIT License - 自由使用，歡迎貢獻

---

Made with ❤️ for FlowUs users