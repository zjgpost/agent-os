"""插件框架基类与模型。

职责：
    定义插件、技能、提示词与 manifest 的数据结构，
    为插件加载器提供统一接口。

作者：Agent OS Team
日期：2026-07-04
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol

from pydantic import BaseModel, Field

from agent_os.tools.base import BaseTool


class SkillConfig(BaseModel):
    """技能配置。"""

    name: str = Field(..., description="技能名称")
    description: str = Field(default="", description="技能描述")
    tools: list[str] = Field(default_factory=list, description="技能可用工具")
    prompt: str | None = Field(default=None, description="系统提示词文件路径")


class PluginManifest(BaseModel):
    """插件 manifest 模型。"""

    name: str = Field(..., description="插件名称")
    version: str = Field(default="0.1.0", description="插件版本")
    description: str = Field(default="", description="插件描述")
    skills: list[SkillConfig] = Field(default_factory=list, description="技能列表")
    config: dict[str, Any] = Field(default_factory=dict, description="插件配置")


@dataclass
class Skill:
    """运行时技能对象。"""

    name: str
    description: str
    tools: list[str] = field(default_factory=list)
    system_prompt: str = ""


class Plugin(Protocol):
    """插件协议。"""

    name: str
    version: str
    description: str
    manifest: PluginManifest

    def get_tools(self) -> list[BaseTool]:
        """返回插件提供的工具实例列表。"""
        ...

    def get_skills(self) -> list[Skill]:
        """返回插件提供的技能列表。"""
        ...


class BasePlugin:
    """插件基类，提供默认实现。"""

    name: str = ""
    version: str = "0.1.0"
    description: str = ""
    manifest: PluginManifest = PluginManifest(name="base")

    def __init__(self, plugin_dir: Path | None = None) -> None:
        self.plugin_dir = plugin_dir or Path(__file__).parent
        self._skills: list[Skill] | None = None

    def get_tools(self) -> list[BaseTool]:
        """子类可覆盖以提供额外工具。"""
        return []

    def get_skills(self) -> list[Skill]:
        """根据 manifest 加载技能与提示词。"""
        if self._skills is not None:
            return self._skills

        self._skills = []
        for cfg in self.manifest.skills:
            prompt = ""
            if cfg.prompt:
                prompt_path = self.plugin_dir / cfg.prompt
                if prompt_path.exists():
                    prompt = prompt_path.read_text(encoding="utf-8")
            self._skills.append(
                Skill(
                    name=cfg.name,
                    description=cfg.description,
                    tools=cfg.tools,
                    system_prompt=prompt,
                )
            )
        return self._skills

    def get_skill(self, name: str) -> Skill | None:
        """按名称获取技能。"""
        for skill in self.get_skills():
            if skill.name == name:
                return skill
        return None
