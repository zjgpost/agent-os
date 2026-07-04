"""安全栅栏（Guardrails）。

职责：
    识别用户输入与工具调用中的高危命令、危险参数与 PII 信息，
    提供统一的安全检查接口。

作者：Agent OS Team
日期：2026-07-04
"""

import re
from dataclasses import dataclass
from enum import Enum

from agent_os.tools.base import ToolCall


class SafetyLevel(str, Enum):
    """安全检查等级。"""

    SAFE = "safe"
    WARNING = "warning"  # 存在 PII 等敏感信息，已脱敏
    DANGEROUS = "dangerous"  # 存在高危操作，应拦截


@dataclass
class SafetyCheck:
    """安全检查结果。"""

    level: SafetyLevel
    reason: str
    sanitized: str


# 高危命令/操作模式：元组为 (compiled_regex, human_name)
DANGEROUS_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"rm\s+-rf\s+/", re.IGNORECASE), "递归删除根目录"),
    (re.compile(r"DROP\s+TABLE", re.IGNORECASE), "SQL 删除表"),
    (re.compile(r"DELETE\s+FROM\s+\S+\s*($|WHERE\s+1\s*=\s*1)", re.IGNORECASE), "SQL 全表删除"),
    (re.compile(r"format\s*:", re.IGNORECASE), "磁盘格式化"),
    (re.compile(r"mkfs\.", re.IGNORECASE), "创建文件系统"),
    (re.compile(r"dd\s+if=\S+\s+of=/dev/", re.IGNORECASE), "直接写入设备"),
]

# PII 模式与脱敏替换
PII_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\b1[3-9]\d{9}\b"), "[PHONE]"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[EMAIL]"),
]


class Guardrails:
    """安全栅栏：检查文本与工具调用。"""

    def check(self, text: str) -> SafetyCheck:
        """检查文本内容，返回安全等级、原因与脱敏后文本。"""
        dangerous = self._detect_dangerous(text)
        if dangerous:
            return SafetyCheck(
                level=SafetyLevel.DANGEROUS,
                reason=f"检测到高危操作：{dangerous}",
                sanitized=text,
            )

        sanitized = self._sanitize_pii(text)
        if sanitized != text:
            return SafetyCheck(
                level=SafetyLevel.WARNING,
                reason="检测到并脱敏 PII 信息",
                sanitized=sanitized,
            )

        return SafetyCheck(level=SafetyLevel.SAFE, reason="内容安全", sanitized=text)

    def check_tool_call(self, tool_call: ToolCall) -> SafetyCheck:
        """检查工具调用参数是否安全。"""
        payload = f"{tool_call.name} {tool_call.arguments}"
        return self.check(payload)

    @staticmethod
    def _detect_dangerous(text: str) -> str | None:
        """返回第一个匹配到的高危操作名称，无则返回 None。"""
        for pattern, name in DANGEROUS_PATTERNS:
            if pattern.search(text):
                return name
        return None

    @staticmethod
    def _sanitize_pii(text: str) -> str:
        """对 PII 信息进行脱敏。"""
        sanitized = text
        for pattern, replacement in PII_PATTERNS:
            sanitized = pattern.sub(replacement, sanitized)
        return sanitized


def is_safe(check: SafetyCheck) -> bool:
    """便捷函数：判断是否安全通过。"""
    return check.level != SafetyLevel.DANGEROUS


def dangerous_keywords() -> list[str]:
    """返回当前启用的高危关键词/描述列表，便于测试与日志。"""
    return [name for _, name in DANGEROUS_PATTERNS]
