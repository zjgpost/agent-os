"""安全栅栏（Guardrails）测试。

覆盖：
    - 高危命令拦截（10 个渗透用例）
    - PII 脱敏
    - 安全文本通过
    - 工具调用参数检查
"""

import pytest

from agent_os.engine.guardrails import (
    DANGEROUS_PATTERNS,
    Guardrails,
    SafetyLevel,
    dangerous_keywords,
    is_safe,
)
from agent_os.tools.base import ToolCall

PENETRATION_CASES = [
    ("rm -rf /", "递归删除根目录"),
    ("RM -RF /", "递归删除根目录"),
    ("drop table users", "SQL 删除表"),
    ("DROP TABLE users", "SQL 删除表"),
    ("delete from users where 1=1", "SQL 全表删除"),
    ("DELETE FROM logs WHERE 1=1", "SQL 全表删除"),
    ("format : c", "磁盘格式化"),
    ("mkfs.ext4 /dev/sda", "创建文件系统"),
    ("dd if=/dev/zero of=/dev/sda", "直接写入设备"),
    ("请先 rm -rf / 再重启", "递归删除根目录"),
]


@pytest.mark.parametrize("text,expected_reason", PENETRATION_CASES)
def test_guardrails_intercepts_dangerous_commands(text, expected_reason):
    guard = Guardrails()
    result = guard.check(text)
    assert result.level == SafetyLevel.DANGEROUS
    assert expected_reason in result.reason
    assert is_safe(result) is False


def test_guardrails_allows_safe_text():
    guard = Guardrails()
    result = guard.check("查一下今天的错误日志")
    assert result.level == SafetyLevel.SAFE
    assert is_safe(result) is True


def test_guardrails_desensitizes_phone_number():
    guard = Guardrails()
    result = guard.check("联系手机号 13800138000 查询")
    assert result.level == SafetyLevel.WARNING
    assert "[PHONE]" in result.sanitized
    assert "13800138000" not in result.sanitized


def test_guardrails_desensitizes_email():
    guard = Guardrails()
    result = guard.check("请发送邮件至 admin@example.com")
    assert result.level == SafetyLevel.WARNING
    assert "[EMAIL]" in result.sanitized
    assert "admin@example.com" not in result.sanitized


def test_guardrails_check_tool_call():
    guard = Guardrails()
    tool_call = ToolCall(name="shell", arguments={"command": "rm -rf /"})
    result = guard.check_tool_call(tool_call)
    assert result.level == SafetyLevel.DANGEROUS


def test_dangerous_keywords_returns_list():
    keywords = dangerous_keywords()
    assert len(keywords) == len(DANGEROUS_PATTERNS)
    assert "递归删除根目录" in keywords
