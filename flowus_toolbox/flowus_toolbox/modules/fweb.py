"""
息流工具箱 - fweb 网页剪藏模块
支持普通网页正文提取和高反爬站点（知乎等）浏览器渲染抓取
"""

import sys
import argparse
import re
import logging
from typing import Optional, Dict, Tuple
from urllib.parse import urlparse

from ..core.flowus_client import FlowUsClient
from ..core.config import Config

logger = logging.getLogger(__name__)


class FWeb:
    """网页剪藏工具"""

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.client = FlowUsClient()

    def run(self, args: argparse.Namespace):
        """执行网页剪藏命令"""
        # 验证配置
        if not self.config.validate():
            sys.exit(1)

        if args.url:
            self._webclip(args)
        elif args.list:
            self._list_clips(args)
        else:
            print("❌ 错误: 请指定网页 URL")
            print("   用法: fweb https://example.com")
            sys.exit(1)

    def _webclip(self, args: argparse.Namespace):
        """执行网页剪藏"""
        url = args.url

        # 验证 URL
        if not url.startswith(("http://", "https://")):
            print("❌ 错误: 请输入完整的 URL (http:// 或 https://)")
            sys.exit(1)

        print(f"🔖 正在抓取网页: {url}")

        # 判断是否需要使用浏览器
        use_browser = args.browser or self._is_high_protected(url)

        if use_browser:
            print("🌐 使用无头浏览器模式...")
            title, content, images = self._fetch_with_browser(url, args)
        else:
            print("📄 使用普通抓取模式...")
            title, content, images = self._fetch_simple(url)

        if not title:
            title = self._extract_title_from_url(url)

        # 生成摘要
        summary = content[:500] if content else ""
        if args.summary:
            summary = self._generate_summary(content, args.summary_key)

        # 显示预览
        print(f"\n✅ 抓取成功!")
        print(f"   标题: {title[:60]}...")
        if summary:
            print(f"   摘要: {summary[:100]}...")

        # 保存到 FlowUs
        print(f"\n💾 正在保存到 FlowUs...")

        db_id = args.database or self.config.webclip_database_id
        result = self.client.webclip(url, title, summary, db_id)

        if result.success:
            page_id = result.data.get("id", "") if isinstance(result.data, dict) else ""
            print(f"✅ 保存成功!")
            print(f"   页面ID: {page_id}")
        else:
            print(f"❌ 保存失败: {result.error}")
            sys.exit(1)

    def _is_high_protected(self, url: str) -> bool:
        """判断是否为高反爬站点"""
        protected_domains = [
            "zhihu.com",
            "xiaohongshu.com",
            "douban.com",
            "mp.weixin.qq.com",
            "weibo.com"
        ]
        domain = urlparse(url).netloc.lower()
        return any(p in domain for p in protected_domains)

    def _fetch_simple(self, url: str) -> Tuple[str, str, list]:
        """简单网页抓取（使用 trafilatura 或 requests"""
        try:
            # 尝试使用 trafilatura（最佳正文提取）
            try:
                import trafilatura

                result = trafilatura.extract(
                    trafilatura.fetch_url(url),
                    include_images=True,
                    include_tables=True
                )

                if result:
                    # 解析标题
                    title_match = re.search(r'<title>([^<]+)</title>', result)
                    title = title_match.group(1) if title_match else ""

                    # 提取正文（移除 XML 标签）
                    content = re.sub(r'<[^>]+>', '', result)

                    return title, content.strip(), []

            except ImportError:
                pass

            # 降级方案：使用 requests + BeautifulSoup
            import requests
            from bs4 import BeautifulSoup

            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8"
            }

            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            # 提取标题
            title = ""
            if soup.title:
                title = soup.title.string or ""
            title_tag = soup.find("meta", attrs={"property": "og:title"})
            if title_tag and title_tag.get("content"):
                title = title_tag["content"]

            # 提取正文
            # 移除脚本和样式
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()

            # 获取正文
            content = ""
            article = soup.find("article") or soup.find("main") or soup.find("div", class_=re.compile("content|article|post"))
            if article:
                content = article.get_text(separator="\n", strip=True)
            else:
                body = soup.find("body")
                if body:
                    content = body.get_text(separator="\n", strip=True)

            # 限制长度
            content = content[:10000]

            return title, content.strip(), []

        except Exception as e:
            logger.error(f"简单抓取失败: {e}")
            return "", f"抓取失败: {str(e)}", []

    def _fetch_with_browser(self, url: str, args: argparse.Namespace) -> Tuple[str, str, list]:
        """使用无头浏览器抓取（支持高反爬站点）"""
        try:
            # 优先尝试 Playwright
            try:
                from playwright.sync_api import sync_playwright

                with sync_playwright() as p:
                    browser = p.chromium.launch(
                        headless=self.config.browser_headless,
                        args=[
                            "--disable-blink-features=AutomationControlled",
                            "--disable-dev-shm-usage"
                        ]
                    )

                    context = browser.new_context(
                        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                        viewport={"width": 1920, "height": 1080}
                    )

                    page = context.new_page()

                    # 注入脚本来规避检测
                    page.add_init_script("""
                        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                        Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
                    """)

                    page.goto(url, wait_until="networkidle", timeout=self.config.browser_timeout * 1000)

                    # 等待内容加载
                    page.wait_for_timeout(2000)

                    # 获取标题
                    title = page.title()

                    # 获取正文内容
                    content = page.evaluate("""
                        () => {
                            // 获取主要内容区域
                            const selectors = [
                                'article', 'main', '[role="main"]',
                                '.article', '.post', '.content',
                                '#article', '#content', '#main'
                            ];

                            for (const sel of selectors) {
                                const el = document.querySelector(sel);
                                if (el && el.innerText.length > 200) {
                                    return el.innerText;
                                }
                            }

                            // 回退到 body
                            return document.body.innerText;
                        }
                    """)

                    browser.close()

                    return title, content.strip()[:10000], []

            except ImportError:
                pass

            # 降级方案：尝试 cloudscraper
            try:
                import cloudscraper

                scraper = cloudscraper.create_scraper(
                    browser={
                        "browser": "chrome",
                        "platform": "windows",
                        "mobile": False
                    }
                )

                response = scraper.get(url)
                response.raise_for_status()

                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.text, "html.parser")

                title = soup.title.string if soup.title else ""

                # 提取正文
                for tag in soup(["script", "style", "nav"]):
                    tag.decompose()

                article = soup.find("article") or soup.find("main")
                content = article.get_text(strip=True) if article else ""

                return title, content[:10000], []

            except ImportError:
                pass

            return "", "无法抓取：未安装 playwright 或 cloudscraper", []

        except Exception as e:
            logger.error(f"浏览器抓取失败: {e}")
            return "", f"浏览器抓取失败: {str(e)}", []

    def _extract_title_from_url(self, url: str) -> str:
        """从 URL 提取标题"""
        parsed = urlparse(url)
        path = parsed.path.strip("/")

        if path:
            # 使用路径最后部分作为标题
            title = path.split("/")[-1]
            # 移除文件扩展名
            title = re.sub(r"\.(html?|php|asp)$", "", title, flags=re.IGNORECASE)
            # 替换连字符
            title = title.replace("-", " ").replace("_", " ")
            return title.title()

        return parsed.netloc

    def _generate_summary(self, content: str, use_ai: str = "") -> str:
        """生成摘要"""
        if not content:
            return ""

        # AI 摘要
        if use_ai or self.config.openai_api_key:
            return self._ai_summary(content, use_ai)

        # 纯规则摘要
        return self._rule_based_summary(content)

    def _ai_summary(self, content: str, model: str = "") -> str:
        """AI 智能摘要"""
        try:
            import requests

            api_key = self.config.openai_api_key
            base_url = self.config.openai_base_url
            model = model or self.config.openai_model

            if not api_key:
                return self._rule_based_summary(content)

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }

            # 限制内容长度
            truncated = content[:4000]

            prompt = f"""请用中文精简总结以下网页内容，保留核心信息，100字以内：

{truncated}"""

            data = {
                "model": model,
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 300
            }

            response = requests.post(
                f"{base_url}/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )

            response.raise_for_status()
            result = response.json()

            return result["choices"][0]["message"]["content"].strip()

        except Exception as e:
            logger.error(f"AI 摘要失败: {e}")
            return self._rule_based_summary(content)

    def _rule_based_summary(self, content: str) -> str:
        """基于规则的摘要（无 AI 时使用）"""
        if not content:
            return ""

        # 清理内容
        lines = content.split("\n")
        cleaned = []

        for line in lines:
            line = line.strip()
            # 跳过空行、短行、广告、导航
            if not line:
                continue
            if len(line) < 20:
                continue
            # 跳过明显的广告/导航
            skip_patterns = ["登录", "注册", "关注", "分享", "评论", "广告", "导航"]
            if any(p in line for p in skip_patterns):
                continue
            cleaned.append(line)

        # 取前几段
        summary = "\n".join(cleaned[:5])

        # 截断到合适长度
        if len(summary) > 500:
            summary = summary[:500] + "..."

        return summary

    def _list_clips(self, args: argparse.Namespace):
        """列出已收藏的网页"""
        print("📚 已收藏的网页:")

        db_id = args.database or self.config.webclip_database_id

        if db_id:
            result = self.client.query_database(db_id, page_size=args.limit)
            if result.success:
                pages = result.data.get("results", []) if isinstance(result.data, dict) else []
                for i, page in enumerate(pages, 1):
                    print(f"   {i}. {page.get('title', '无标题')}")
        else:
            result = self.client.search(query="网页剪藏", page_size=args.limit)
            if result.success:
                pages = result.data.get("results", []) if isinstance(result.data, dict) else []
                for i, page in enumerate(pages, 1):
                    props = page.get("properties", {})
                    title = props.get("title", {}).get("title", [{}])[0].get("text", {}).get("content", "无标题")
                    print(f"   {i}. {title}")


def create_parser() -> argparse.ArgumentParser:
    """创建网页剪藏命令解析器"""
    parser = argparse.ArgumentParser(
        prog="fweb",
        description="🔖 息流网页剪藏 - 全网网页一键捕获"
    )

    parser.add_argument(
        "url",
        nargs="?",
        help="要剪藏的网页 URL"
    )

    parser.add_argument(
        "-b", "--browser",
        action="store_true",
        help="使用无头浏览器渲染抓取（推荐用于知乎等高反爬站点）"
    )

    parser.add_argument(
        "-s", "--summary",
        action="store_true",
        help="生成智能摘要"
    )

    parser.add_argument(
        "-k", "--summary-key",
        type=str,
        default="",
        help="指定 AI 模型进行摘要 (如 openai/gpt-4)"
    )

    parser.add_argument(
        "-d", "--database",
        type=str,
        help="数据库 ID"
    )

    parser.add_argument(
        "-l", "--list",
        action="store_true",
        help="列出已收藏的网页"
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

    if len(sys.argv) == 1:
        parser.print_help()
        print("\n📌 示例:")
        print("   fweb https://example.com                  # 普通抓取")
        print("   fweb https://zhihu.com -b                 # 浏览器模式抓取知乎")
        print("   fweb https://article.com -s               # 生成智能摘要")
        print("   fweb --list -n 20                          # 查看最近20条收藏")
        sys.exit(0)

    tool = FWeb()
    tool.run(args)


if __name__ == "__main__":
    main()