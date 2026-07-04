"""消息模型定义。

职责：
    定义用户消息、助手消息、工具消息等基础通信模型，
    为 LangGraph 状态机和 CLI 提供统一的数据结构。

作者：Agent OS Team
日期：2026-07-04
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Role(str, Enum):
    """消息发送者角色。"""

    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"
    TOOL = "tool"


class Message(BaseModel):
    """基础消息模型。"""

    role: Role = Field(..., description="消息角色")
    content: str = Field(..., description="消息内容")
    metadata: dict[str, Any] = Field(default_factory=dict, description="附加元数据")
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="消息创建时间（UTC）",
    )


class UserMessage(Message):
    """用户输入消息。"""

    role: Role = Role.USER


class AgentMessage(Message):
    """助手回复消息。"""

    role: Role = Role.AGENT


class SystemMessage(Message):
    """系统提示消息。"""

    role: Role = Role.SYSTEM


class ToolMessage(Message):
    """工具执行结果消息。"""

    role: Role = Role.TOOL
    tool_name: str | None = Field(default=None, description="工具名称")
    tool_call_id: str | None = Field(default=None, description="工具调用ID")
