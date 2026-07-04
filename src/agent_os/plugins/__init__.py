"""插件系统。"""

from agent_os.plugins.base import BasePlugin, PluginManifest, Skill, SkillConfig
from agent_os.plugins.loader import PluginLoader

__all__ = [
    "BasePlugin",
    "PluginLoader",
    "PluginManifest",
    "Skill",
    "SkillConfig",
]
