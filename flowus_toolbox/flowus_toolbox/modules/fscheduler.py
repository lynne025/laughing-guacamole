"""
息流工具箱 - fscheduler 定时资讯聚合模块
每日自动抓取天气、知乎热榜、GitHub 趋势，定时推送汇总存入 FlowUs
"""

import sys
import argparse
import time
import datetime
import json
import logging
from typing import Optional, Dict, List
from pathlib import Path

from ..core.flowus_client import FlowUsClient
from ..core.config import Config

logger = logging.getLogger(__name__)


class FScheduler:
    """定时资讯聚合工具"""

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.client = FlowUsClient()
        self.state_file = Path("scheduler_state.json")

    def run(self, args: argparse.Namespace):
        """执行定时任务"""
        if not self.config.validate():
            sys.exit(1)

        if args.status:
            self._show_status(args)
        elif args.stop:
            self._stop_scheduler()
        elif args.once:
            self._run_once(args)
        else:
            self._start_scheduler(args)

    def _start_scheduler(self, args: argparse.Namespace):
        """启动定时任务"""
        interval = args.interval or self.config.scheduler_interval
        target_page = args.page or self.config.default_page_id

        print(f"🚀 启动定时任务")
        print(f"   间隔: {interval} 秒")
        print(f"   目标: {target_page or '默认页面'}")

        # 获取资讯源配置
        sources = self._get_sources_config()

        print(f"   资讯源: {', '.join(sources.keys())}")

        print(f"\n📡 开始监控... (按 Ctrl+C 停止)")

        try:
            while True:
                print(f"\n[{datetime.datetime.now().strftime('%H:%M:%S')}] 获取资讯...")

                # 获取各类资讯
                news_items = []

                if "weather" in sources:
                    weather = self._fetch_weather()
                    news_items.extend(weather)

                if "zhihu" in sources:
                    zhihu = self._fetch_zhihu_hot()
                    news_items.extend(zhihu)

                if "github" in sources:
                    github = self._fetch_github_trending()
                    news_items.extend(github)

                # 汇总并保存
                if news_items:
                    self._save_news_digest(news_items, target_page)

                # 等待下一次
                print(f"   ⏳ 下次更新: {interval} 秒后")
                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n\n⏹️ 定时任务已停止")
            sys.exit(0)

    def _run_once(self, args: argparse.Namespace):
        """立即执行一次"""
        print("🔄 立即获取资讯...")

        target_page = args.page or self.config.default_page_id
        sources = self._get_sources_config()

        news_items = []

        if "weather" in sources:
            news_items.extend(self._fetch_weather())

        if "zhihu" in sources:
            news_items.extend(self._fetch_zhihu_hot())

        if "github" in sources:
            news_items.extend(self._fetch_github_trending())

        if news_items:
            self._save_news_digest(news_items, target_page)
            print(f"✅ 共获取 {len(news_items)} 条资讯")
        else:
            print("❌ 未获取到任何资讯")

    def _show_status(self, args: argparse.Namespace):
        """显示任务状态"""
        state = self._load_state()

        if state:
            print("📊 定时任务状态:")
            print(f"   上次运行: {state.get('last_run', '从未')}")
            print(f"   上次资讯数: {state.get('news_count', 0)}")
        else:
            print("📊 暂无运行记录")

    def _stop_scheduler(self):
        """停止定时任务"""
        print("⏹️ 定时任务已停止")
        # 可以通过写入状态文件来停止
        self._save_state({"running": False})

    def _get_sources_config(self) -> Dict:
        """获取资讯源配置"""
        sources = {
            "weather": True,
            "zhihu": True,
            "github": True
        }

        # 从环境变量读取
        enabled_sources = self.config.__dict__.get("scheduler_sources", "")
        if enabled_sources:
            enabled = [s.strip() for s in enabled_sources.split(",")]
            sources = {k: k in enabled for k in sources}

        return sources

    def _fetch_weather(self) -> List[Dict]:
        """获取天气信息"""
        try:
            import requests

            # 尝试获取本地天气（使用 wttr.in）
            try:
                response = requests.get("https://wttr.in/?format=j1", timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    current = data.get("current_condition", [{}])[0]

                    weather_desc = current.get("weatherDesc", ["未知"])[0]
                    temp = current.get("temp_C", "N/A")
                    humidity = current.get("humidity", "N/A")

                    return [{
                        "type": "weather",
                        "title": "🌤️ 今日天气",
                        "content": f"{weather_desc}，温度 {temp}°C，湿度 {humidity}%",
                        "time": datetime.datetime.now().strftime("%H:%M")
                    }]
            except:
                pass

            # 备用：简单返回
            return [{
                "type": "weather",
                "title": "🌤️ 今日天气",
                "content": "请配置天气 API 获取实时天气",
                "time": datetime.datetime.now().strftime("%H:%M")
            }]

        except Exception as e:
            logger.error(f"获取天气失败: {e}")
            return []

    def _fetch_zhihu_hot(self) -> List[Dict]:
        """获取知乎热榜"""
        try:
            import requests

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }

            # 使用知乎热榜 API
            response = requests.get(
                "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total",
                headers=headers,
                timeout=15
            )

            if response.status_code == 200:
                data = response.json()
                items = data.get("data", [])[:10]

                results = []
                for item in items:
                    title = item.get("target", {}).get("title", "无标题")
                    excerpt = item.get("target", {}).get("excerpt", "")
                    hot = item.get("detail_text", "")

                    results.append({
                        "type": "zhihu",
                        "title": f"🔥 {title}",
                        "content": f"{excerpt[:100]}... {hot}",
                        "time": ""
                    })

                return results

        except Exception as e:
            logger.error(f"获取知乎热榜失败: {e}")

        return [{
            "type": "zhihu",
            "title": "🔥 知乎热榜",
            "content": "获取失败，请检查网络或使用代理",
            "time": ""
        }]

    def _fetch_github_trending(self) -> List[Dict]:
        """获取 GitHub 趋势"""
        try:
            import requests
            from bs4 import BeautifulSoup

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }

            response = requests.get(
                "https://github.com/trending?since=weekly",
                headers=headers,
                timeout=15
            )

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "html.parser")
                repos = soup.select("article.box-shadow")[:10]

                results = []
                for repo in repos:
                    title_elem = repo.select_one("h2 a")
                    if not title_elem:
                        continue

                    title = title_elem.get_text(strip()).replace("\n", "").replace(" ", "")
                    desc = repo.select_one("p")
                    desc_text = desc.get_text(strip()) if desc else "无描述"
                    stars = repo.select_one("a[data-ga-click*='stars']")
                    stars_text = stars.get_text(strip()) if stars else ""

                    results.append({
                        "type": "github",
                        "title": f"⭐ {title}",
                        "content": f"{desc_text[:80]}... {stars_text}",
                        "time": ""
                    })

                return results

        except Exception as e:
            logger.error(f"获取 GitHub 趋势失败: {e}")

        return [{
            "type": "github",
            "title": "⭐ GitHub 趋势",
            "content": "获取失败",
            "time": ""
        }]

    def _save_news_digest(self, news_items: List[Dict], target_page: str = ""):
        """保存资讯汇总到 FlowUs"""
        # 生成 Markdown 格式
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

        content = f"""# 📡 每日资讯汇总

> 更新时间: {now}

---

"""

        # 按类型分组
        by_type = {}
        for item in news_items:
            t = item.get("type", "other")
            if t not in by_type:
                by_type[t] = []
            by_type[t].append(item)

        # 输出各类型
        type_names = {
            "weather": "🌤️ 天气预报",
            "zhihu": "🔥 知乎热榜",
            "github": "⭐ GitHub 趋势"
        }

        for t, items in by_type.items():
            content += f"## {type_names.get(t, t)}\n\n"
            for item in items:
                content += f"### {item['title']}\n\n"
                content += f"{item['content']}\n\n"
                content += "---\n\n"

        # 保存到 FlowUs
        title = f"每日资讯 {datetime.datetime.now().strftime('%Y-%m-%d')}"

        if target_page:
            # 追加到目标页面
            result = self.client.append_block_children(target_page, content)
        else:
            # 创建新页面
            result = self.client.create_page(title, content, icon="📡")

        if result.success:
            print(f"✅ 资讯已保存")
            self._save_state({
                "last_run": now,
                "news_count": len(news_items)
            })
        else:
            print(f"❌ 保存失败: {result.error}")

    def _load_state(self) -> Dict:
        """加载状态"""
        if self.state_file.exists():
            try:
                return json.loads(self.state_file.read_text(encoding="utf-8"))
            except:
                pass
        return {}

    def _save_state(self, state: Dict):
        """保存状态"""
        try:
            self.state_file.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
        except:
            pass


def create_parser() -> argparse.ArgumentParser:
    """创建定时任务命令解析器"""
    parser = argparse.ArgumentParser(
        prog="fscheduler",
        description="📡 息流定时任务 - 每日资讯自动聚合"
    )

    parser.add_argument(
        "-i", "--interval",
        type=int,
        help="执行间隔（秒），默认 3600 (1小时)"
    )

    parser.add_argument(
        "-p", "--page",
        type=str,
        help="目标页面ID（追加资讯）"
    )

    parser.add_argument(
        "--once",
        action="store_true",
        help="立即执行一次，不启动守护进程"
    )

    parser.add_argument(
        "--status",
        action="store_true",
        help="显示任务状态"
    )

    parser.add_argument(
        "--stop",
        action="store_true",
        help="停止定时任务"
    )

    return parser


def main():
    """主入口"""
    parser = create_parser()
    args = parser.parse_args()

    if len(sys.argv) == 1:
        parser.print_help()
        print("\n📌 示例:")
        print("   fscheduler                           # 启动定时任务（默认1小时）")
        print("   fscheduler --interval 1800           # 每30分钟执行")
        print("   fscheduler --once                    # 立即执行一次")
        print("   fscheduler --status                  # 查看状态")
        sys.exit(0)

    tool = FScheduler()
    tool.run(args)


if __name__ == "__main__":
    main()