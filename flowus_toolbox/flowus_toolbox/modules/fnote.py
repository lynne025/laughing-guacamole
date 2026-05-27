"""
息流工具箱 - fnote 命令行速记模块
支持单行速记、多行灵感录入、快速添加待办清单
"""

import sys
import argparse
import datetime
from typing import Optional, List

from ..core.flowus_client import FlowUsClient
from ..core.config import Config


class FNote:
    """命令行速记工具"""

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.client = FlowUsClient()

    def run(self, args: argparse.Namespace):
        """执行速记命令"""
        # 验证配置
        if not self.config.validate():
            sys.exit(1)

        if args.todo:
            self._add_todo(args)
        elif args.list:
            self._list_notes(args)
        elif args.multiline:
            self._add_multiline(args)
        else:
            self._quick_note(args)

    def _quick_note(self, args: argparse.Namespace):
        """快速单行速记"""
        content = args.content

        if not content:
            print("❌ 错误: 请输入速记内容")
            print("   用法: fnote \"今天天气真好\"")
            sys.exit(1)

        # 解析标签
        tags = []
        if args.tag:
            tags = [t.strip() for t in args.tag.split(",")]

        # 构建内容
        full_content = content
        if tags:
            full_content += "\n\n🏷️ 标签: " + " ".join([f"#{tag}" for tag in tags])

        # 执行速记
        print(f"📝 正在保存速记: {content[:50]}...")

        if args.page:
            # 追加到指定页面
            result = self.client.quick_note(full_content, target_page=args.page)
        else:
            # 创建新页面
            result = self.client.quick_note(full_content)

        if result.success:
            page_id = result.data.get("id", "") if isinstance(result.data, dict) else ""
            print(f"✅ 速记保存成功!")
            print(f"   页面ID: {page_id}")
        else:
            print(f"❌ 保存失败: {result.error}")
            sys.exit(1)

    def _add_todo(self, args: argparse.Namespace):
        """添加待办事项"""
        content = args.content

        if not content:
            print("❌ 错误: 请输入待办事项")
            print("   用法: fnote --todo \"完成报告\"")
            sys.exit(1)

        # 解析截止日期
        due_date = args.due if args.due else ""

        print(f"📋 正在添加待办: {content}")

        # 使用数据库或页面
        db_id = args.database or self.config.todo_database_id

        result = self.client.add_todo(content, due_date, db_id)

        if result.success:
            page_id = result.data.get("id", "") if isinstance(result.data, dict) else ""
            print(f"✅ 待办添加成功!")
            print(f"   页面ID: {page_id}")
        else:
            print(f"❌ 添加失败: {result.error}")
            sys.exit(1)

    def _add_multiline(self, args: argparse.Namespace):
        """多行灵感录入"""
        print("📝 多行灵感录入 (Ctrl+D 或 Ctrl+Z 结束):")

        lines = []
        try:
            for line in sys.stdin:
                lines.append(line.rstrip("\n"))
        except KeyboardInterrupt:
            pass

        content = "\n".join(lines)

        if not content.strip():
            print("❌ 错误: 内容不能为空")
            sys.exit(1)

        # 设置标题
        title = args.title
        if not title:
            title = args.content or f"灵感 {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}"

        print(f"💡 正在保存灵感...")

        result = self.client.create_page(
            title=title,
            content=content,
            icon="💡"
        )

        if result.success:
            page_id = result.data.get("id", "") if isinstance(result.data, dict) else ""
            print(f"✅ 灵感保存成功!")
            print(f"   页面ID: {page_id}")
        else:
            print(f"❌ 保存失败: {result.error}")
            sys.exit(1)

    def _list_notes(self, args: argparse.Namespace):
        """列出最近的笔记"""
        print("📚 最近的笔记:")

        # 搜索最近的笔记
        result = self.client.search(query=args.query or "速记", page_size=args.limit)

        if result.success:
            results = result.data.get("results", []) if isinstance(result.data, dict) else []
            if not results:
                print("   暂无笔记")
            for i, page in enumerate(results, 1):
                title = ""
                if isinstance(page, dict):
                    props = page.get("properties", {})
                    title_obj = props.get("title", {})
                    if isinstance(title_obj, dict):
                        title_list = title_obj.get("title", [])
                        if title_list:
                            title = title_list[0].get("text", {}).get("content", "无标题")

                print(f"   {i}. {title or '无标题'}")
        else:
            print(f"   查询失败: {result.error}")


def create_parser() -> argparse.ArgumentParser:
    """创建速记命令解析器"""
    parser = argparse.ArgumentParser(
        prog="fnote",
        description="📝 息流速记 - 命令行极速捕获"
    )

    # 位置参数
    parser.add_argument(
        "content",
        nargs="?",
        help="速记内容（支持多词）"
    )

    # 速记选项
    parser.add_argument(
        "-t", "--todo",
        action="store_true",
        help="添加为待办事项"
    )

    parser.add_argument(
        "-d", "--due",
        type=str,
        help="截止日期 (YYYY-MM-DD)"
    )

    parser.add_argument(
        "-m", "--multiline",
        action="store_true",
        help="多行灵感录入模式"
    )

    parser.add_argument(
        "--title",
        type=str,
        help="多行录入时的标题"
    )

    parser.add_argument(
        "--tag",
        type=str,
        help="标签 (逗号分隔)"
    )

    parser.add_argument(
        "-p", "--page",
        type=str,
        help="追加到指定页面ID"
    )

    parser.add_argument(
        "--database",
        type=str,
        help="数据库ID（待办/速记数据库）"
    )

    # 列表选项
    parser.add_argument(
        "-l", "--list",
        action="store_true",
        help="列出最近的笔记"
    )

    parser.add_argument(
        "-q", "--query",
        type=str,
        default="",
        help="搜索关键词"
    )

    parser.add_argument(
        "-n", "--limit",
        type=int,
        default=10,
        help="显示数量 (默认10)"
    )

    return parser


def main():
    """主入口"""
    parser = create_parser()
    args = parser.parse_args()

    # 如果没有参数，显示帮助
    if len(sys.argv) == 1:
        parser.print_help()
        print("\n📌 示例:")
        print("   fnote \"今天天气真好\"                    # 快速速记")
        print("   fnote \"买牛奶\" --todo --due 2024-01-15  # 添加待办")
        print("   fnote -m                                # 多行灵感模式")
        print("   fnote --list -n 5                       # 查看最近5条")
        print("   fnote --tag \"生活,重要\" \"会议纪要\"     # 带标签速记")
        sys.exit(0)

    # 执行
    tool = FNote()
    tool.run(args)


if __name__ == "__main__":
    main()