"""
息流工具箱 - ftemplate 笔记模板模块
内置读书笔记、会议纪要、工作周报、灵感日志通用排版模板
"""

import sys
import argparse
import datetime
from typing import Optional, Dict

from ..core.flowus_client import FlowUsClient
from ..core.config import Config


class FTemplate:
    """笔记模板工具"""

    TEMPLATES = {
        "book": {
            "name": "读书笔记",
            "icon": "📚",
            "description": "用于记录阅读书籍的笔记",
            "template": """# 📚 {title}

> 作者: {author}
> 阅读日期: {date}
> 评分: ⭐⭐⭐⭐⭐

---

## 📖 内容简介

{summary}

---

## 💡 核心观点

1.

2.

3.

---

## 📝 读书感悟

---

## 🔖 精彩摘录

> ""

---

## 🎯 行动计划

- [ ]

---

**Tags**: #读书笔记 #书籍
"""
        },

        "meeting": {
            "name": "会议纪要",
            "icon": "📋",
            "description": "用于记录会议内容和决议",
            "template": """# 📋 {title}

> 时间: {date}
> 地点: {location}
> 主持人: {host}
> 参与者: {participants}

---

## 🎯 会议目的

-

---

## 📝 议程

1.

---

## 💬 讨论要点

### 议题一

-

### 议题二

-

---

## ✅ 决议事项

| 任务 | 负责人 | 完成时间 |
|------|--------|----------|
|      |        |          |

---

## 📅 下次会议

日期:

**Tags**: #会议纪要 #工作
"""
        },

        "weekly": {
            "name": "工作周报",
            "icon": "📊",
            "description": "用于总结本周工作内容和下周计划",
            "template": """# 📊 {title}

> 周次: 第{week}周
> 日期: {date_range}

---

## ✅ 本周完成

### 项目进展

- 

### 常规任务

- 

---

## 🔄 进行中

- 

---

## 📋 遇到的问题

-

---

## 🎯 下周计划

- [ ]

---

## 📈 数据统计

| 指标 | 数值 |
|------|------|
| 完成任务 | 0 |
| 会议参与 | 0 |

---

**Tags**: #周报 #工作
"""
        },

        "idea": {
            "name": "灵感日志",
            "icon": "💡",
            "description": "用于记录突发灵感和想法",
            "template": """# 💡 {title}

> 时间: {time}
> 场景: {scene}

---

## 🌟 核心灵感

-

---

## 🔍 问题背景

-

---

## 💡 解决思路

1.

2.

3.

---

## 🚀 行动计划

- [ ] 验证可行性
- [ ] 原型设计
- [ ] 落地执行

---

## 📎 相关链接

-

---

**Tags**: #灵感 #想法
"""
        },

        "daily": {
            "name": "每日日志",
            "icon": "📅",
            "description": "用于记录每日见闻和思考",
            "template": """# 📅 {title}

> 日期: {date}
> 天气:

---

## ☀️ 今日概要

-

---

## 📝 记录

### 早晨

-

### 下午

-

### 晚间

---

## 💭 今日思考

-

---

## 🎯 明日计划

- [ ]

---

## 📸 今日瞬间

-

**Tags**: #日记 #日常
"""
        }
    }

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.client = FlowUsClient()

    def run(self, args: argparse.Namespace):
        """执行模板命令"""
        if not self.config.validate():
            sys.exit(1)

        if args.list:
            self._list_templates()
        elif args.create:
            self._create_from_template(args)
        else:
            print("❌ 请指定操作")
            sys.exit(1)

    def _list_templates(self):
        """列出所有模板"""
        print("📑 可用模板:\n")
        print(f"{'模板名':<15} {'图标':<6} {'描述'}")
        print("-" * 60)

        for key, tmpl in self.TEMPLATES.items():
            print(f"{tmpl['name']:<15} {tmpl['icon']:<6} {tmpl['description']}")

    def _create_from_template(self, args: argparse.Namespace):
        """从模板创建笔记"""
        template_key = args.template

        if template_key not in self.TEMPLATES:
            print(f"❌ 未知模板: {template_key}")
            print(f"可用模板: {', '.join(self.TEMPLATES.keys())}")
            sys.exit(1)

        tmpl = self.TEMPLATES[template_key]

        # 填充模板变量
        now = datetime.datetime.now()
        variables = {
            "title": args.title or f"{tmpl['icon']} {tmpl['name']}",
            "date": args.date or now.strftime("%Y-%m-%d"),
            "time": now.strftime("%Y-%m-%d %H:%M"),
            "week": str(now.isocalendar()[1]),
            "date_range": f"{now.strftime('%Y-%m-%d')} - {(now + datetime.timedelta(days=6)).strftime('%Y-%m-%d')}",
            "author": args.author or "",
            "summary": args.summary or "",
            "location": args.location or "",
            "host": args.host or "",
            "participants": args.participants or "",
            "scene": args.scene or ""
        }

        content = tmpl["template"].format(**variables)

        print(f"📝 正在创建 {tmpl['name']}...")

        # 创建页面
        result = self.client.create_page(
            title=variables["title"],
            content=content,
            icon=tmpl["icon"]
        )

        if result.success:
            page_id = result.data.get("id", "") if isinstance(result.data, dict) else ""
            print(f"✅ 创建成功!")
            print(f"   页面ID: {page_id}")
            print(f"   页面URL: https://flowus.cn/{page_id}")
        else:
            print(f"❌ 创建失败: {result.error}")
            sys.exit(1)


def create_parser() -> argparse.ArgumentParser:
    """创建模板命令解析器"""
    parser = argparse.ArgumentParser(
        prog="ftemplate",
        description="📑 息流模板 - 一键笔记排版"
    )

    subparsers = parser.add_subparsers(dest="command")

    # 列出模板
    list_parser = subparsers.add_parser("list", help="列出所有模板")

    # 创建笔记
    create_parser = subparsers.add_parser("create", help="从模板创建笔记")

    create_parser.add_argument(
        "template",
        nargs="?",
        help="模板名称 (book/meeting/weekly/idea/daily)"
    )

    create_parser.add_argument(
        "-t", "--title",
        help="笔记标题"
    )

    create_parser.add_argument(
        "--author",
        help="作者 (book 模板)"
    )

    create_parser.add_argument(
        "--summary",
        help="内容简介 (book 模板)"
    )

    create_parser.add_argument(
        "--date",
        help="日期"
    )

    create_parser.add_argument(
        "--location",
        help="地点 (meeting 模板)"
    )

    create_parser.add_argument(
        "--host",
        help="主持人 (meeting 模板)"
    )

    create_parser.add_argument(
        "--participants",
        help="参与者 (meeting 模板)"
    )

    create_parser.add_argument(
        "--scene",
        help="场景 (idea 模板)"
    )

    # 默认命令
    parser.add_argument(
        "-l", "--list",
        action="store_true",
        help="列出所有模板"
    )

    parser.add_argument(
        "-c", "--create",
        action="store_true",
        help="从模板创建笔记"
    )

    return parser


def main():
    """主入口"""
    parser = create_parser()
    args = parser.parse_args()

    # 处理子命令
    if hasattr(args, 'command') and args.command == "list":
        tool = FTemplate()
        tool._list_templates()
        sys.exit(0)

    if args.list:
        tool = FTemplate()
        tool._list_templates()
        sys.exit(0)

    if args.create or (len(sys.argv) > 1 and sys.argv[1] in FTemplate.TEMPLATES):
        tool = FTemplate()

        # 处理位置参数作为模板名
        if len(sys.argv) > 1 and sys.argv[1] in FTemplate.TEMPLATES:
            template_key = sys.argv[1]
            # 重新构建 args
            import argparse
            new_args = parser.parse_args([template_key, "-c"] + sys.argv[2:])
        else:
            new_args = args

        new_args.create = True
        tool.run(new_args)
        sys.exit(0)

    # 默认显示帮助
    parser.print_help()
    print("\n📌 示例:")
    print("   ftemplate list                           # 列出所有模板")
    print("   ftemplate book                           # 创建读书笔记")
    print("   ftemplate meeting --host 张三            # 创建会议纪要")
    print("   ftemplate weekly -t \"第25周周报\"         # 创建工作周报")
    print("   ftemplate idea --scene 散步时           # 创建灵感日志")
    print("   ftemplate daily                         # 创建每日日志")

    print("\n📑 模板列表:")
    print("   book     - 读书笔记")
    print("   meeting  - 会议纪要")
    print("   weekly   - 工作周报")
    print("   idea     - 灵感日志")
    print("   daily    - 每日日志")

    sys.exit(0)


if __name__ == "__main__":
    main()