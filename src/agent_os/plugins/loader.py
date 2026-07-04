"""插件加载器。

职责：
    读取插件目录下的 manifest.yaml，实例化插件并注册其工具与技能。

作者：Agent OS Team
日期：2026-07-04
"""

from pathlib import Path

import yaml

from agent_os.plugins.base import BasePlugin, PluginManifest
from agent_os.tools.registry import ToolRegistry


class PluginLoader:
    """插件加载器：冷加载插件。"""

    def __init__(self, plugins_dir: Path | None = None) -> None:
        self.plugins_dir = plugins_dir or Path(__file__).parent
        self._plugins: list[BasePlugin] = []

    def load_manifest(self, manifest_path: Path) -> PluginManifest:
        """从 YAML 文件加载 manifest。"""
        raw = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("Manifest must be a YAML mapping")

        # 兼容根节点包含 plugin 元数据与独立 skills/config 的写法
        data = dict(raw)
        plugin_meta = data.pop("plugin", {})
        data.update(plugin_meta)
        manifest = PluginManifest.model_validate(data)
        return manifest

    def load_plugin(self, plugin_dir: Path, plugin_class: type[BasePlugin] | None = None) -> BasePlugin:
        """加载单个插件目录。"""
        manifest_path = plugin_dir / "manifest.yaml"
        manifest = self.load_manifest(manifest_path)

        if plugin_class is None:
            plugin_class = BasePlugin
        plugin = plugin_class(plugin_dir)
        plugin.manifest = manifest
        plugin.name = manifest.name
        plugin.version = manifest.version
        plugin.description = manifest.description
        self._plugins.append(plugin)
        return plugin

    def load_all(self) -> list[BasePlugin]:
        """自动发现并加载所有插件目录。"""
        for entry in self.plugins_dir.iterdir():
            if entry.is_dir() and (entry / "manifest.yaml").exists():
                self.load_plugin(entry)
        return self._plugins

    def register_tools(self, registry: ToolRegistry) -> None:
        """将所有插件的工具注册到注册中心。"""
        for plugin in self._plugins:
            for tool in plugin.get_tools():
                registry.register(tool)

    @property
    def plugins(self) -> list[BasePlugin]:
        """返回已加载插件列表。"""
        return self._plugins
