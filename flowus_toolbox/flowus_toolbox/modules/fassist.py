"""
息流工具箱 - fassist 自然语言指令模块
支持中文口语指令自动解析执行，人话直接操控
"""

import sys
import re
import argparse
import datetime
from typing import Optional, Dict, List, Tuple

from ..core.flowus_client import FlowUsClient
from ..core.config import Config


class FAssist:
    """自然语言指令工具"""

    # 意图模式匹配
    INTENTS = {
        "quick_note": [
            r"记(.*)",
            r"记录(.*)",
            r"写(.*)",
            r"备忘(.*)",
            r"速记(.*)",
            r"保存(.*)",
            r"(.*)一下"
        ],
        "todo": [
            r"待办(.*)",
            r"todo(.*)",
            r"要做(.*)",
            r"提醒(.*)",
            r"添加任务(.*)",
            r"安排(.*)"
        ],
        "webclip": [
            r"收藏(.*)",
            r"剪藏(.*)",
            r"保存网页(.*)",
            r"保存链接(.*)",
            r"捕获(.*)网页",
            r"帮我记住(.*)"
        ],
        "summary": [
            r"摘要(.*)",
            r"总结(.*)",
            r"提炼(.*)",
            r"概括(.*)"
        ],
        "create_note": [
            r"新建笔记(.*)",
            r"创建笔记(.*)",
            r"写笔记(.*)"
        ],
        "template": [
            r"模板(.*)",
            r"用模板(.*)"
        ],
        "help": [
            r"帮助",
            r"命令",
            r"怎么用",
            r"有什么功能"
        ]
    }

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.client = FlowUsClient()

    def run(self, args: argparse.Namespace):
        """执行自然语言指令"""
        # 无参数时进入交互模式
        if not args.command and not args.interactive:
            args.interactive = True

        if args.interactive:
            self._interactive_mode()
        elif args.command:
            self._execute_command(args.command)

    def _interactive_mode(self):
        """交互模式"""
        print("🤖 息流助手 - 自然语言指令")
        print("=" * 40)
        print("请输入指令（输入 q/quit 退出）")
        print("📌 示例:")
        print("   记录今天天气真好")
        print("   帮我记住 https://example.com")
        print("   添加待办：完成报告")
        print("   创建读书笔记")
        print("=" * 40)

        while True:
            try:
                user_input = input("\n> ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ["q", "quit", "exit", "退出"]:
                    print("👋 再见!")
                    break

                # 解析并执行
                self._parse_and_execute(user_input)

            except KeyboardInterrupt:
                print("\n👋 再见!")
                break
            except EOFError:
                break

    def _parse_and_execute(self, user_input: str):
        """解析并执行指令"""
        # 匹配意图
        intent, params = self._match_intent(user_input)

        print(f"🔍 识别意图: {intent}")

        if intent == "help":
            self._show_help()
            return

        # 执行对应功能
        if intent == "quick_note":
            self._do_quick_note(params.get("content", ""))

        elif intent == "todo":
            self._do_todo(params.get("content", ""), params.get("time", ""))

        elif intent == "webclip":
            self._do_webclip(params.get("url", ""), params.get("content", ""))

        elif intent == "summary":
            self._do_summary(params.get("url", ""))

        elif intent == "create_note":
            self._create_note(params.get("title", ""), params.get("type", ""))

        elif intent == "template":
            self._use_template(params.get("template", ""))

        else:
            print(f"❓ 抱歉，我不太理解这个指令")
            print("   输入 '帮助' 查看可用指令")

    def _match_intent(self, text: str) -> Tuple[str, Dict]:
        """匹配意图"""
        text = text.strip()

        # 提取 URL
        url_match = re.search(r"https?://[^\s]+", text)
        url = url_match.group(0) if url_match else ""

        # 提取时间（如今天、明天、周一）
        time_info = self._parse_time(text)

        # 检测意图
        for intent, patterns in self.INTENTS.items():
            for pattern in patterns:
                if re.search(pattern, text):
                    # 提取关键内容
                    content = text
                    for p in patterns:
                        match = re.search(p, text)
                        if match:
                            content = match.group(1).strip()
                            break

                    # 清理内容
                    if url in content:
                        content = content.replace(url, "").strip()

                    return intent, {
                        "content": content,
                        "url": url,
                        "time": time_info
                    }

        # 默认尝试作为速记
        return "quick_note", {"content": text}

    def _parse_time(self, text: str) -> str:
        """解析时间表达"""
        now = datetime.datetime.now()

        if "今天" in text:
            return now.strftime("%Y-%m-%d")
        elif "明天" in text:
            return (now + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        elif "后天" in text:
            return (now + datetime.timedelta(days=2)).strftime("%Y-%m-%d")
        elif "下周" in text:
            # 简单处理
            days = 7 - now.weekday() + 7
            return (now + datetime.timedelta(days=days)).strftime("%Y-%m-%d")

        return ""

    def _do_quick_note(self, content: str):
        """执行速记"""
        if not content:
            print("❌ 请提供速记内容")
            return

        print(f"📝 保存速记: {content[:30]}...")

        result = self.client.quick_note(content)

        if result.success:
            page_id = result.data.get("id", "") if isinstance(result.data, dict) else ""
            print(f"✅ 已保存到 FlowUs")
            print(f"   页面: https://flowus.cn/{page_id}")
        else:
            print(f"❌ 保存失败: {result.error}")

    def _do_todo(self, content: str, due_date: str = ""):
        """执行添加待办"""
        if not content:
            print("❌ 请提供待办内容")
            return

        print(f"📋 添加待办: {content}")

        result = self.client.add_todo(content, due_date, self.config.todo_database_id)

        if result.success:
            page_id = result.data.get("id", "") if isinstance(result.data, dict) else ""
            print(f"✅ 待办已添加")
            if due_date:
                print(f"   截止日期: {due_date}")
        else:
            print(f"❌ 添加失败: {result.error}")

    def _do_webclip(self, url: str, title: str = ""):
        """执行网页剪藏"""
        if not url:
            print("❌ 请提供要收藏的网页链接")
            return

        print(f"🔖 正在抓取: {url}")

        # 简单抓取
        try:
            from ..modules.fweb import FWeb

            web_tool = FTemplate(self.config)
            # 这里简化处理，实际可以复用 fweb 的功能

            result = self.client.webclip(url, title, "", self.config.webclip_database_id)

            if result.success:
                page_id = result.data.get("id", "") if isinstance(result.data, dict) else ""
                print(f"✅ 已收藏")
                print(f"   页面: https://flowus.cn/{page_id}")
            else:
                print(f"❌ 收藏失败: {result.error}")

        except Exception as e:
            print(f"❌ 抓取失败: {e}")

    def _do_summary(self, url: str):
        """执行摘要"""
        if not url:
            print("❌ 请提供要摘要的网页链接")
            return

        print(f"📄 正在生成摘要: {url}")

        try:
            from ..modules.fweb import FWeb

            web_tool = FWeb(self.config)
            # 简化处理
            print("💡 摘要功能请使用: fweb <url> --summary")

        except Exception as e:
            print(f"❌ 摘要失败: {e}")

    def _create_note(self, title: str, note_type: str = ""):
        """执行创建笔记"""
        if not title:
            print("❌ 请提供笔记标题")
            return

        # 根据关键词确定类型
        note_type = self._detect_note_type(title)

        templates = {
            "book": "📚 读书笔记",
            "meeting": "📋 会议纪要",
            "weekly": "📊 工作周报",
            "idea": "💡 灵感日志",
            "daily": "📅 每日日志"
        }

        icon = "📝"
        template = note_type

        print(f"📝 创建笔记: {title}")

        # 使用模板创建
        from ..modules.ftemplate import FTemplate

        tmpl_tool = FTemplate(self.config)
        tmpl_data = argparse.Namespace(
            template=template,
            title=title,
            create=True
        )

        # 简单调用
        result = self.client.create_page(title, "", icon)

        if result.success:
            page_id = result.data.get("id", "") if isinstance(result.data, dict) else ""
            print(f"✅ 已创建")
            print(f"   页面: https://flowus.cn/{page_id}")
        else:
            print(f"❌ 创建失败: {result.error}")

    def _detect_note_type(self, text: str) -> str:
        """检测笔记类型"""
        keywords = {
            "book": ["书", "读书", "阅读", "书籍"],
            "meeting": ["会议", "会谈", "讨论"],
            "weekly": ["周报", "周总结", "周计划", "每周"],
            "idea": ["灵感", "想法", "创意", "idea"],
            "daily": ["日记", "日常", "今天"]
        }

        for note_type, keys in keywords.items():
            if any(k in text for k in keys):
                return note_type

        return "idea"  # 默认灵感笔记

    def _use_template(self, template_name: str):
        """使用模板"""
        from ..modules.ftemplate import FTemplate

        tmpl_tool = FTemplate(self.config)

        # 映射
        template_map = {
            "读书": "book",
            "会议": "meeting",
            "周报": "weekly",
            "灵感": "idea",
            "日记": "daily"
        }

        template_key = template_map.get(template_name, template_name)

        if template_key not in FTemplate.TEMPLATES:
            print(f"❌ 未知模板: {template_name}")
            print(f"可用: {', '.join(FTemplate.TEMPLATES.keys())}")
            return

        tmpl_data = argparse.Namespace(
            template=template_key,
            title=f"{template_name} {datetime.datetime.now().strftime('%Y-%m-%d')}",
            create=True
        )

        tmpl_tool.run(tmpl_data)

    def _show_help(self):
        """显示帮助"""
        help_text = """
🤖 息流助手 - 可用指令

📝 速记功能
   "记录今天天气真好"
   "备忘：买牛奶"

📋 待办功能
   "添加待办：完成报告"
   "提醒我明天开会"

🔖 网页收藏
   "收藏 https://example.com"
   "帮我记住这个网页"

📝 笔记创建
   "创建读书笔记"
   "新建会议纪要"

📑 模板使用
   "用模板写周报"
   "模板：灵感日志"

💡 其他
   "帮助" - 显示此帮助
   "q/quit" - 退出
"""
        print(help_text)

    def _execute_command(self, command: str):
        """执行单条命令"""
        self._parse_and_execute(command)


# 解决循环导入
class FTemplate:
    pass


def create_parser() -> argparse.ArgumentParser:
    """创建命令解析器"""
    parser = argparse.ArgumentParser(
        prog="fassist",
        description="🤖 息流助手 - 自然语言口语化调用"
    )

    parser.add_argument(
        "command",
        nargs="?",
        help="自然语言指令"
    )

    parser.add_argument(
        "-i", "--interactive",
        action="store_true",
        help="交互模式"
    )

    return parser


def main():
    """主入口"""
    parser = create_parser()
    args = parser.parse_args()

    if len(sys.argv) == 1:
        # 默认进入交互模式
        tool = FAssist()
        tool._interactive_mode()
        sys.exit(0)

    tool = FAssist()
    tool.run(args)


if __name__ == "__main__":
    main()