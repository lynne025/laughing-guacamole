"""
息流工具箱 - 配置管理模块
管理环境变量和全局配置
"""

import os
import json
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass, field


@dataclass
class Config:
    """息流工具箱配置类"""

    # FlowUs API 配置
    flowus_token: str = ""
    flowus_api_base: str = "https://api.flowus.cn/v1"

    # 目标页面配置
    default_page_id: str = ""  # 默认存储页面ID
    notes_database_id: str = ""  # 速记数据库ID
    webclip_database_id: str = ""  # 网页剪藏数据库ID
    todo_database_id: str = ""  # 待办事项数据库ID

    # AI 摘要配置
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-3.5-turbo"

    # 定时任务配置
    scheduler_enabled: bool = False
    scheduler_interval: int = 3600  # 秒

    # 网页抓取配置
    browser_headless: bool = True
    browser_timeout: int = 30

    # 日志配置
    log_level: str = "INFO"
    log_file: str = ""

    def __post_init__(self):
        """自动从环境变量加载配置"""
        self._load_from_env()

    def _load_from_env(self):
        """从环境变量加载配置"""
        self.flowus_token = os.getenv("FLOWUS_TOKEN", self.flowus_token)
        self.flowus_api_base = os.getenv("FLOWUS_API_BASE", self.flowus_api_base)
        self.default_page_id = os.getenv("FLOWUS_DEFAULT_PAGE_ID", self.default_page_id)
        self.notes_database_id = os.getenv("FLOWUS_NOTES_DATABASE_ID", self.notes_database_id)
        self.webclip_database_id = os.getenv("FLOWUS_WEBCLIP_DATABASE_ID", self.webclip_database_id)
        self.todo_database_id = os.getenv("FLOWUS_TODO_DATABASE_ID", self.todo_database_id)

        self.openai_api_key = os.getenv("OPENAI_API_KEY", self.openai_api_key)
        self.openai_base_url = os.getenv("OPENAI_BASE_URL", self.openai_base_url)
        self.openai_model = os.getenv("OPENAI_MODEL", self.openai_model)

        self.scheduler_enabled = os.getenv("SCHEDULER_ENABLED", "").lower() == "true"
        self.scheduler_interval = int(os.getenv("SCHEDULER_INTERVAL", str(self.scheduler_interval)))

        self.browser_headless = os.getenv("BROWSER_HEADLESS", "true").lower() != "false"
        self.browser_timeout = int(os.getenv("BROWSER_TIMEOUT", str(self.browser_timeout)))

        self.log_level = os.getenv("LOG_LEVEL", self.log_level)
        self.log_file = os.getenv("LOG_FILE", self.log_file)

    @classmethod
    def from_env_file(cls, env_file: str = ".env") -> "Config":
        """从 .env 文件加载配置"""
        config = cls()
        env_path = Path(env_file)

        if env_path.exists():
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, value = line.split("=", 1)
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        os.environ[key] = value
            config._load_from_env()

        return config

    def validate(self) -> bool:
        """验证配置完整性"""
        if not self.flowus_token:
            print("❌ 错误: 未设置 FLOWUS_TOKEN 环境变量")
            print("   请在 .env 文件中设置: FLOWUS_TOKEN=你的机器人Token")
            return False
        return True

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典（隐藏敏感信息）"""
        return {
            "flowus_api_base": self.flowus_api_base,
            "default_page_id": self.default_page_id[:8] + "..." if self.default_page_id else "",
            "notes_database_id": self.notes_database_id[:8] + "..." if self.notes_database_id else "",
            "webclip_database_id": self.webclip_database_id[:8] + "..." if self.webclip_database_id else "",
            "todo_database_id": self.todo_database_id[:8] + "..." if self.todo_database_id else "",
            "openai_api_key": "***" + self.openai_api_key[-4:] if self.openai_api_key else "",
            "scheduler_enabled": self.scheduler_enabled,
            "log_level": self.log_level,
        }

    def __repr__(self) -> str:
        return f"Config({self.to_dict()})"


# 全局配置实例
config = Config()