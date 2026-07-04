"""Security 插件。

职责：
    安全审计插件，提供依赖漏洞与敏感信息泄露扫描技能。

作者：Agent OS Team
日期：2026-07-05
"""

from pathlib import Path

from agent_os.plugins.base import BasePlugin


class SecurityPlugin(BasePlugin):
    """安全审计插件。"""

    name = "security"
    version = "1.0.0"
    description = "安全审计插件，支持依赖漏洞与敏感信息泄露扫描。"

    def __init__(self, plugin_dir: Path | None = None) -> None:
        super().__init__(plugin_dir)
