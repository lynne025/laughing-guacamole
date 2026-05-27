"""
息流工具箱 (FlowUs Toolkit)
碎片化信息自动化归集工具，让 FlowUs 成为你的第二大脑
"""

__version__ = "1.0.0"
__author__ = "FlowUs Toolkit Team"
__license__ = "MIT"

from .core.flowus_client import FlowUsClient
from .core.config import Config

__all__ = ["FlowUsClient", "Config"]