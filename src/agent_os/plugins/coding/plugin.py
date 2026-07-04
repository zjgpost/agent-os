"""Coding 插件。

职责：
    研发运维插件，提供故障诊断与代码修复技能。

作者：Agent OS Team
日期：2026-07-04
"""

from pathlib import Path

from agent_os.plugins.base import BasePlugin


class CodingPlugin(BasePlugin):
    """研发运维插件。"""

    name = "coding"
    version = "1.0.0"
    description = "研发运维智能体插件，支持故障诊断与代码修复。"

    def __init__(self, plugin_dir: Path | None = None) -> None:
        super().__init__(plugin_dir)
        # manifest 由 loader 在加载时填充
