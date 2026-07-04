"""Ops 插件。

职责：
    系统运维插件，提供系统状态检查技能。

作者：Agent OS Team
日期：2026-07-05
"""

from pathlib import Path

from agent_os.plugins.base import BasePlugin


class OpsPlugin(BasePlugin):
    """系统运维插件。"""

    name = "ops"
    version = "1.0.0"
    description = "系统运维插件，支持查看 CPU、内存、磁盘等系统资源状态。"

    def __init__(self, plugin_dir: Path | None = None) -> None:
        super().__init__(plugin_dir)
