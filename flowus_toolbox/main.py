#!/usr/bin/env python3
"""
息流工具箱 - 主入口
碎片化信息自动化归集工具，让 FlowUs 成为你的第二大脑
"""

import sys
import argparse

# 导入各模块
from flowus_toolbox.modules.fnote import main as fnote_main
from flowus_toolbox.modules.fweb import main as fweb_main
from flowus_toolbox.modules.fscheduler import main as fscheduler_main
from flowus_toolbox.modules.ftemplate import main as ftemplate_main
from flowus_toolbox.modules.fassist import main as fassist_main


def main():
    """主入口"""
    parser = argparse.ArgumentParser(
        prog="flowus",
        description="""🔧 息流工具箱 - 碎片化信息自动化归集

让你的灵感、好文、资讯自动流入 FlowUs！

📝 fnote     - 命令行速记，单行速记/多行灵感/待办
🔖 fweb      - 网页剪藏，普通抓取/浏览器渲染
📡 fscheduler - 定时资讯聚合，天气/热榜/GitHub
📑 ftemplate  - 笔记模板，读书笔记/会议纪要/周报
🤖 fassist   - 自然语言指令，口语化操控

快速开始:
  flowus fnote "今天天气真好"
  fweb https://example.com --summary
  ftemplate book --title "读书笔记"
  fassist
""",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    # 子命令
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # fnote
    subparsers.add_parser("fnote", help="📝 命令行速记")

    # fweb
    subparsers.add_parser("fweb", help="🔖 网页剪藏")

    # fscheduler
    subparsers.add_parser("fscheduler", help="📡 定时任务")

    # ftemplate
    subparsers.add_parser("ftemplate", help="📑 笔记模板")

    # fassist
    subparsers.add_parser("fassist", help="🤖 自然语言助手")

    # 版本
    parser.add_argument(
        "--version", "-v",
        action="version",
        version="息流工具箱 v1.0.0"
    )

    args, unknown = parser.parse_known_args()

    # 执行对应模块
    if args.command == "fnote":
        fnote_main()
    elif args.command == "fweb":
        fweb_main()
    elif args.command == "fscheduler":
        fscheduler_main()
    elif args.command == "ftemplate":
        ftemplate_main()
    elif args.command == "fassist":
        fassist_main()
    else:
        # 显示帮助
        parser.print_help()
        print("\n📌 快速示例:")
        print("   python main.py fnote \"今天天气真好\"")
        print("   python main.py fweb https://example.com")
        print("   python main.py ftemplate book")
        print("   python main.py fassist")

        # 也可以直接运行各模块
        print("\n📌 或者直接运行模块:")
        print("   python -m flowus_toolbox.modules.fnote")
        print("   python -m flowus_toolbox.modules.fweb")
        print("   python -m flowus_toolbox.modules.fscheduler")
        print("   python -m flowus_toolbox.modules.ftemplate")
        print("   python -m flowus_toolbox.modules.fassist")


if __name__ == "__main__":
    main()