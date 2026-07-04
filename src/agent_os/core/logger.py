"""结构化日志模块。

职责：
    配置 structlog 与标准日志，支持控制台与文件双输出，
    统一输出 JSON 结构化日志便于后续观测。

作者：Agent OS Team
日期：2026-07-04
"""

import logging
import sys
from pathlib import Path

import structlog

from agent_os.config import get_settings


def _ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def configure_logging(
    level: str | None = None,
    log_dir: Path | None = None,
) -> None:
    """配置全局日志。

    Args:
        level: 日志级别，默认从 Settings 读取。
        log_dir: 日志文件目录，默认从 Settings 读取。
    """
    settings = get_settings()
    level = (level or settings.log_level).upper()
    log_dir = _ensure_dir(log_dir or settings.log_dir)

    # 标准库日志配置：控制台输出到 stderr，避免污染 CLI 的 stdout
    log_file = log_dir / "agent_os.log"
    logging.basicConfig(
        format="%(message)s",
        level=getattr(logging, level),
        handlers=[
            logging.StreamHandler(sys.stderr),
            logging.FileHandler(log_file, encoding="utf-8"),
        ],
    )

    # structlog 配置
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.stdlib.ExtraAdder(),
            structlog.processors.JSONRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """获取结构化日志记录器。"""
    return structlog.get_logger(name)
