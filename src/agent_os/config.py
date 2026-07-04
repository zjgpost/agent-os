"""全局配置模块。

职责：
    通过 Pydantic Settings 管理所有环境变量与配置文件，
    提供类型安全、默认值和统一访问入口。

作者：Agent OS Team
日期：2026-07-04
"""

from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Agent OS 全局配置。"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # 应用基础配置
    app_name: str = Field(default="Agent OS", description="应用名称")
    app_version: str = Field(default="0.1.0", description="应用版本")
    debug: bool = Field(default=False, description="调试模式")
    log_level: str = Field(default="INFO", description="日志级别")

    # 路径配置
    project_root: Path = Field(
        default=Path(__file__).resolve().parents[3],
        description="项目根目录",
    )
    data_dir: Path = Field(default=Path("data"), description="数据目录")
    log_dir: Path = Field(default=Path("data/logs"), description="日志目录")
    checkpoint_dir: Path = Field(
        default=Path("data/checkpoints"),
        description="LangGraph checkpoint 目录",
    )
    plugin_dir: Path = Field(default=Path("plugins"), description="插件目录")

    # LLM 配置
    anthropic_api_key: str | None = Field(
        default=None,
        description="Anthropic API Key",
    )
    llm_model: str = Field(
        default="claude-3-5-sonnet-20240620",
        description="默认 LLM 模型",
    )
    llm_temperature: float = Field(
        default=0.1,
        ge=0.0,
        le=2.0,
        description="LLM 温度参数",
    )
    llm_max_tokens: int = Field(
        default=4096,
        ge=1,
        description="LLM 最大输出 token 数",
    )

    # 向量数据库配置（可选）
    vector_store: str = Field(
        default="keyword",
        description="向量存储类型：keyword / pgvector",
    )
    pgvector_host: str = Field(default="localhost", description="Pgvector 主机")
    pgvector_port: int = Field(default=5432, description="Pgvector 端口")
    pgvector_user: str = Field(default="agent_os", description="Pgvector 用户")
    pgvector_password: str = Field(default="agent_os", description="Pgvector 密码")
    pgvector_database: str = Field(default="agent_os", description="Pgvector 数据库")

    # 安全与成本配置
    max_retries: int = Field(default=3, description="LLM 调用最大重试次数")
    enable_guardrails: bool = Field(default=True, description="是否启用安全栅栏")
    daily_cost_limit: float = Field(
        default=10.0,
        description="每日成本上限（美元）",
    )

    @field_validator("log_level")
    @classmethod
    def _validate_log_level(cls, value: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        upper = value.upper()
        if upper not in allowed:
            raise ValueError(f"log_level must be one of {allowed}, got {value}")
        return upper

    @field_validator("project_root", "data_dir", "log_dir", "checkpoint_dir", "plugin_dir")
    @classmethod
    def _resolve_path(cls, value: Path) -> Path:
        return value.expanduser().resolve() if value else value


_SETTINGS: Settings | None = None


def get_settings() -> Settings:
    """返回全局 Settings 单例。"""
    global _SETTINGS
    if _SETTINGS is None:
        _SETTINGS = Settings()
    return _SETTINGS
