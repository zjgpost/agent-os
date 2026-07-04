"""Docs 插件。

职责：
    文档生成插件，提供 docstring、README 与代码摘要生成技能。

作者：Agent OS Team
日期：2026-07-05
"""

from pathlib import Path

from agent_os.plugins.base import BasePlugin


class DocsPlugin(BasePlugin):
    """文档生成插件。"""

    name = "docs"
    version = "1.0.0"
    description = "文档生成插件，支持生成 docstring、README 与代码摘要。"

    def __init__(self, plugin_dir: Path | None = None) -> None:
        super().__init__(plugin_dir)
