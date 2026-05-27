"""
息流工具箱 - FlowUs API 客户端
封装所有 FlowUs REST API 操作
"""

import requests
import json
import logging
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass

from .config import Config

logger = logging.getLogger(__name__)


@dataclass
class FlowUsResponse:
    """FlowUs API 响应封装"""
    success: bool
    data: Any = None
    error: str = ""
    status_code: int = 0


class FlowUsClient:
    """FlowUs API 客户端"""

    def __init__(self, token: str = "", base_url: str = "https://api.flowus.cn/v1"):
        """
        初始化 FlowUs 客户端

        Args:
            token: FlowUs 机器人 Token
            base_url: API 基础 URL
        """
        self.token = token or Config().flowus_token
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "User-Agent": "FlowUs-Toolkit/1.0"
        })

    def _request(self, method: str, endpoint: str, **kwargs) -> FlowUsResponse:
        """发送 API 请求"""
        url = f"{self.base_url}{endpoint}"

        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()

            return FlowUsResponse(
                success=True,
                data=response.json(),
                status_code=response.status_code
            )
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP {e.response.status_code}: {e.response.text}"
            logger.error(error_msg)
            return FlowUsResponse(success=False, error=error_msg, status_code=e.response.status_code)
        except requests.exceptions.RequestException as e:
            error_msg = f"请求失败: {str(e)}"
            logger.error(error_msg)
            return FlowUsResponse(success=False, error=error_msg)
        except json.JSONDecodeError:
            error_msg = "响应 JSON 解析失败"
            logger.error(error_msg)
            return FlowUsResponse(success=False, error=error_msg)

    # ========== 页面操作 ==========

    def create_page(
        self,
        title: str,
        content: str = "",
        parent_page_id: str = "",
        parent_database_id: str = "",
        icon: str = "📝"
    ) -> FlowUsResponse:
        """
        创建新页面

        Args:
            title: 页面标题
            content: 页面正文内容（支持 Markdown）
            parent_page_id: 父页面 ID
            parent_database_id: 数据库 ID（创建记录）
            icon: 页面图标 Emoji

        Returns:
            FlowUsResponse
        """
        data = {
            "properties": {
                "title": {
                    "type": "title",
                    "title": [{"type": "text", "text": {"content": title}}]
                }
            }
        }

        # 设置父级
        if parent_database_id:
            data["parent"] = {"database_id": parent_database_id}
        elif parent_page_id:
            data["parent"] = {"page_id": parent_page_id}

        # 设置图标
        if icon:
            data["icon"] = {"type": "emoji", "emoji": icon}

        # 添加内容
        if content:
            data["children"] = self._parse_markdown_to_blocks(content)

        return self._request("POST", "/v1/pages", json=data)

    def get_page(self, page_id: str) -> FlowUsResponse:
        """获取页面信息"""
        return self._request("GET", f"/v1/pages/{page_id}")

    def update_page(self, page_id: str, title: str = "", icon: str = "") -> FlowUsResponse:
        """更新页面"""
        data = {}

        if title:
            data["properties"] = {
                "title": {
                    "type": "title",
                    "title": [{"type": "text", "text": {"content": title}}]
                }
            }

        if icon:
            data["icon"] = {"type": "emoji", "emoji": icon}

        if not data:
            return FlowUsResponse(success=False, error="没有要更新的内容")

        return self._request("PATCH", f"/v1/pages/{page_id}", json=data)

    def delete_page(self, page_id: str) -> FlowUsResponse:
        """删除页面（移至回收站）"""
        return self._request("DELETE", f"/v1/pages/{page_id}")

    # ========== 块操作 ==========

    def append_block_children(
        self,
        block_id: str,
        content: str,
        block_type: str = "paragraph"
    ) -> FlowUsResponse:
        """
        添加子块（页面内容）

        Args:
            block_id: 父块 ID（页面 ID）
            content: 内容文本
            block_type: 块类型 (paragraph, heading_1/2/3, bulleted_list_item, etc.)

        Returns:
            FlowUsResponse
        """
        blocks = self._parse_markdown_to_blocks(content, block_type)
        data = {"children": blocks}

        return self._request("POST", f"/v1/blocks/{block_id}/children", json=data)

    def update_block(self, block_id: str, content: str, block_type: str = "paragraph") -> FlowUsResponse:
        """更新块内容"""
        block_data = self._create_block(block_type, content)
        return self._request("PATCH", f"/v1/blocks/{block_id}", json=block_data)

    # ========== 数据库操作 ==========

    def create_database(
        self,
        title: str,
        parent_page_id: str = "",
        properties: Dict = None
    ) -> FlowUsResponse:
        """创建数据库（多维表）"""
        data = {
            "properties": properties or self._get_default_properties()
        }

        if parent_page_id:
            data["parent"] = {"page_id": parent_page_id}

        if title:
            data["title"] = [{"type": "text", "text": {"content": title}}]

        return self._request("POST", "/v1/databases", json=data)

    def query_database(
        self,
        database_id: str,
        filter: Dict = None,
        sorts: List = None,
        page_size: int = 100,
        start_cursor: str = ""
    ) -> FlowUsResponse:
        """查询数据库记录"""
        data = {"page_size": page_size}

        if filter:
            data["filter"] = filter
        if sorts:
            data["sorts"] = sorts
        if start_cursor:
            data["start_cursor"] = start_cursor

        return self._request("POST", f"/v1/databases/{database_id}/query", json=data)

    def create_database_page(
        self,
        database_id: str,
        properties: Dict[str, Any]
    ) -> FlowUsResponse:
        """在数据库中创建记录"""
        data = {
            "parent": {"database_id": database_id},
            "properties": properties
        }

        return self._request("POST", "/v1/pages", json=data)

    # ========== 搜索操作 ==========

    def search(
        self,
        query: str = "",
        page_size: int = 10,
        start_cursor: str = ""
    ) -> FlowUsResponse:
        """搜索页面"""
        data = {"query": query, "page_size": page_size}

        if start_cursor:
            data["start_cursor"] = start_cursor

        return self._request("POST", "/v1/search", json=data)

    # ========== 辅助方法 ==========

    def _parse_markdown_to_blocks(self, content: str, default_type: str = "paragraph") -> List[Dict]:
        """将 Markdown 内容解析为 FlowUs 块结构"""
        blocks = []
        lines = content.split("\n")

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # 检测标题
            if line.startswith("### "):
                blocks.append(self._create_block("heading_3", line[4:]))
            elif line.startswith("## "):
                blocks.append(self._create_block("heading_2", line[3:]))
            elif line.startswith("# "):
                blocks.append(self._create_block("heading_1", line[2:]))
            # 检测列表
            elif line.startswith("- ") or line.startswith("* "):
                blocks.append(self._create_block("bulleted_list_item", line[2:]))
            # 检测数字列表
            elif line[0].isdigit() and ". " in line[:5]:
                parts = line.split(". ", 1)
                if len(parts) == 2 and parts[0].isdigit():
                    blocks.append(self._create_block("numbered_list_item", parts[1]))
            # 检测待办
            elif line.startswith("- [ ] ") or line.startswith("- [x] "):
                checked = line.startswith("- [x]")
                text = line[6:] if checked else line[6:]
                block = self._create_block("to_do", text)
                block["to_do"]["checked"] = checked
                blocks.append(block)
            # 默认段落
            else:
                blocks.append(self._create_block(default_type, line))

        return blocks

    def _create_block(self, block_type: str, content: str) -> Dict:
        """创建单个块"""
        block = {"type": block_type}

        # 根据类型设置内容
        if block_type == "paragraph":
            block["paragraph"] = self._rich_text(content)
        elif block_type.startswith("heading"):
            block[block_type] = self._rich_text(content)
        elif block_type == "bulleted_list_item":
            block["bulleted_list_item"] = self._rich_text(content)
        elif block_type == "numbered_list_item":
            block["numbered_list_item"] = self._rich_text(content)
        elif block_type == "to_do":
            block["to_do"] = {"rich_text": self._rich_text(content), "checked": False}
        elif block_type == "quote":
            block["quote"] = self._rich_text(content)
        elif block_type == "code":
            block["code"] = {"rich_text": self._rich_text(content), "language": "plain text"}
        elif block_type == "callout":
            block["callout"] = {"rich_text": self._rich_text(content), "icon": {"type": "emoji", "emoji": "💡"}}

        return block

    def _rich_text(self, content: str) -> Dict:
        """创建富文本结构"""
        return {
            "rich_text": [
                {
                    "type": "text",
                    "text": {"content": content},
                    "annotations": {
                        "bold": False,
                        "italic": False,
                        "strikethrough": False,
                        "underline": False,
                        "code": False,
                        "color": "default"
                    },
                    "plain_text": content,
                    "href": None
                }
            ]
        }

    def _get_default_properties(self) -> Dict:
        """获取默认数据库属性"""
        return {
            "Name": {"name": "名称", "type": "title"},
            "Status": {
                "name": "状态",
                "type": "select",
                "select": {
                    "options": [
                        {"name": "待处理", "color": "gray"},
                        {"name": "进行中", "color": "yellow"},
                        {"name": "已完成", "color": "green"}
                    ]
                }
            },
            "Tags": {"name": "标签", "type": "multi_select", "multi_select": {"options": []}},
            "Created": {"name": "创建时间", "type": "date", "date": {}}
        }

    # ========== 便捷方法 ==========

    def quick_note(self, content: str, title: str = "", target_page: str = "") -> FlowUsResponse:
        """
        快速记录（单行速记）

        Args:
            content: 速记内容
            title: 页面标题（可选，默认使用时间戳）
            target_page: 目标页面 ID（追加内容到该页面）

        Returns:
            FlowUsResponse
        """
        import datetime

        if not title:
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
            title = f"速记 {now}"

        # 如果指定了目标页面，追加内容
        if target_page:
            result = self.append_block_children(target_page, content)
            if result.success:
                result.data = {"page_id": target_page, "title": title}
            return result

        # 否则创建新页面
        return self.create_page(title=title, content=content, icon="📝")

    def add_todo(
        self,
        content: str,
        due_date: str = "",
        database_id: str = ""
    ) -> FlowUsResponse:
        """添加待办事项"""
        # 如果有数据库 ID，添加到数据库
        if database_id:
            now_str = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
            properties = {
                "Name": {
                    "type": "title",
                    "title": [{"type": "text", "text": {"content": content}}]
                },
                "Status": {"type": "select", "select": {"name": "待处理"}},
                "Created": {"type": "date", "date": {"start": now_str, "end": None}}
            }

            if due_date:
                properties["Due Date"] = {"type": "date", "date": {"start": due_date, "end": None}}

            return self.create_database_page(database_id, properties)

        # 否则创建为页面
        checkbox = "☐ " if not due_date else "☐ "
        content_with_date = f"{checkbox}{content}" + (f" ⏰ {due_date}" if due_date else "")
        return self.create_page(title="待办", content=content_with_date, icon="📋")

    def webclip(
        self,
        url: str,
        title: str = "",
        summary: str = "",
        database_id: str = ""
    ) -> FlowUsResponse:
        """
        网页剪藏

        Args:
            url: 网页 URL
            title: 标题
            summary: 摘要
            database_id: 数据库 ID

        Returns:
            FlowUsResponse
        """
        import datetime

        content = f"""# {title or '网页剪藏'}

**来源**: {url}

---

{summary or '暂无摘要'}

---

> 原始网页: {url}
> 收藏时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

        # 如果有数据库 ID，添加到数据库
        if database_id:
            now_str = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
            properties = {
                "Name": {
                    "type": "title",
                    "title": [{"type": "text", "text": {"content": title or '网页剪藏'}}]
                },
                "URL": {"type": "url", "url": url},
                "Summary": {"type": "rich_text", "rich_text": [{"type": "text", "text": {"content": summary or ""}}]},
                "Created": {"type": "date", "date": {"start": now_str, "end": None}}
            }

            result = self.create_database_page(database_id, properties)
            if result.success:
                # 添加内容
                page_id = result.data.get("id", "")
                if page_id:
                    self.append_block_children(page_id, summary or "网页剪藏内容")
            return result

        # 否则创建为页面
        return self.create_page(title=title or f"剪藏: {url[:50]}...", content=content, icon="🔖")


# 导入 datetime（用于 quick_note 和 add_todo）
import datetime