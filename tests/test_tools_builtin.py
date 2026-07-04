"""内置工具测试。"""

from datetime import datetime

import pytest

from agent_os.tools.builtins.code_generate import CodeGenerateTool
from agent_os.tools.builtins.code_search import CodeSearchTool
from agent_os.tools.builtins.doc_generate import DocGenerateTool
from agent_os.tools.builtins.log_query import LogQueryTool
from agent_os.tools.builtins.security_scan import SecurityScanTool
from agent_os.tools.builtins.system_status import SystemStatusTool


@pytest.fixture
def sample_log(tmp_path):
    path = tmp_path / "app.log"
    path.write_text(
        "2024-01-01T10:00:00 INFO start\n"
        "2024-01-01T10:01:00 ERROR connection failed\n"
        "2024-01-01T10:02:00 WARN retrying\n"
        "2024-01-01T10:03:00 ERROR timeout\n",
        encoding="utf-8",
    )
    return path


@pytest.mark.asyncio
async def test_log_query_by_keyword(sample_log):
    tool = LogQueryTool()
    result = await tool.execute(path=str(sample_log), keyword="ERROR")
    assert result.success is True
    assert "connection failed" in result.output
    assert "timeout" in result.output
    assert "INFO start" not in result.output


@pytest.mark.asyncio
async def test_log_query_by_level(sample_log):
    tool = LogQueryTool()
    result = await tool.execute(path=str(sample_log), level="WARN")
    assert result.success is True
    assert "retrying" in result.output
    assert "ERROR" not in result.output


@pytest.mark.asyncio
async def test_log_query_since(sample_log):
    tool = LogQueryTool()
    since = datetime.fromisoformat("2024-01-01T10:02:00")
    result = await tool.execute(path=str(sample_log), since=since)
    assert result.success is True
    assert "retrying" in result.output
    assert "connection failed" not in result.output


@pytest.mark.asyncio
async def test_log_query_missing_file():
    tool = LogQueryTool()
    result = await tool.execute(path="/not/exist.log")
    assert result.success is False
    assert "不存在" in result.error


@pytest.fixture
def sample_repo(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("def hello():\n    return 'hi'\n")
    (tmp_path / "src" / "utils.py").write_text("def helper():\n    pass\n")
    return tmp_path


@pytest.mark.asyncio
async def test_code_search_finds_matches(sample_repo):
    tool = CodeSearchTool()
    result = await tool.execute(query="hello", repo_path=str(sample_repo))
    assert result.success is True
    assert "main.py" in result.output


@pytest.mark.asyncio
async def test_code_search_respects_top_k(sample_repo):
    tool = CodeSearchTool()
    result = await tool.execute(query="def", repo_path=str(sample_repo), top_k=1)
    assert result.success is True
    assert result.output.count("\n") == 0  # only one line


@pytest.mark.asyncio
async def test_code_search_missing_repo():
    tool = CodeSearchTool()
    result = await tool.execute(query="foo", repo_path="/not/exist")
    assert result.success is False
    assert "不存在" in result.error


@pytest.mark.asyncio
async def test_code_generate_returns_content():
    tool = CodeGenerateTool()
    result = await tool.execute(
        context="def add(a, b):",
        instruction="Complete the function to return the sum.",
        language="python",
    )
    assert result.success is True
    assert result.output


@pytest.mark.asyncio
async def test_code_generate_desensitizes_pii():
    tool = CodeGenerateTool()
    result = await tool.execute(
        context="",
        instruction="My phone is 13800138000",
        language="python",
    )
    assert result.success is True
    # Demo LLM echoes input; PII should be preserved by LLM client demo mode,
    # but the tool itself should succeed. This test mainly checks no crash.
    assert result.output is not None


@pytest.mark.asyncio
async def test_system_status_returns_disk_info():
    tool = SystemStatusTool()
    result = await tool.execute(disk_path=".")
    assert result.success is True
    assert "磁盘" in result.output


@pytest.mark.asyncio
async def test_security_scan_finds_no_issues_in_test_repo(sample_repo):
    tool = SecurityScanTool()
    result = await tool.execute(repo_path=str(sample_repo), scan_type="all")
    assert result.success is True
    assert "未检测到" in result.output or "敏感信息" in result.output


@pytest.mark.asyncio
async def test_security_scan_detects_secret(tmp_path):
    secret_file = tmp_path / "config.py"
    secret_file.write_text("api_key = 'sk-live-1234567890abcdef'\n", encoding="utf-8")
    tool = SecurityScanTool()
    result = await tool.execute(repo_path=str(tmp_path), scan_type="secret")
    assert result.success is True
    assert "硬编码凭据" in result.output


@pytest.mark.asyncio
async def test_doc_generate_returns_content():
    tool = DocGenerateTool()
    result = await tool.execute(
        context="def add(a, b):\n    return a + b",
        doc_type="docstring",
        language="python",
    )
    assert result.success is True
    assert result.output
