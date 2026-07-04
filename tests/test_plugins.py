"""插件系统测试。"""

from pathlib import Path

import pytest

from agent_os.plugins.coding.plugin import CodingPlugin
from agent_os.plugins.docs.plugin import DocsPlugin
from agent_os.plugins.loader import PluginLoader
from agent_os.plugins.ops.plugin import OpsPlugin
from agent_os.plugins.security.plugin import SecurityPlugin
from agent_os.tools.base import ToolCall
from agent_os.tools.registry import ToolRegistry


@pytest.fixture
def tmp_plugin(tmp_path):
    """创建一个临时插件目录。"""
    plugin_dir = tmp_path / "demo"
    plugin_dir.mkdir()
    (plugin_dir / "manifest.yaml").write_text(
        "plugin:\n"
        "  name: demo\n"
        "  version: 0.2.0\n"
        "  description: A demo plugin\n"
        "skills:\n"
        "  - name: greet\n"
        "    description: Say hello\n"
        "    tools: [log_query]\n"
        "    prompt: prompts/greet.txt\n",
        encoding="utf-8",
    )
    prompts_dir = plugin_dir / "prompts"
    prompts_dir.mkdir()
    (prompts_dir / "greet.txt").write_text("Hello prompt", encoding="utf-8")
    return plugin_dir


def test_load_manifest(tmp_plugin):
    loader = PluginLoader(tmp_plugin.parent)
    manifest = loader.load_manifest(tmp_plugin / "manifest.yaml")
    assert manifest.name == "demo"
    assert manifest.version == "0.2.0"
    assert len(manifest.skills) == 1
    assert manifest.skills[0].name == "greet"


def test_load_plugin(tmp_plugin):
    loader = PluginLoader(tmp_plugin.parent)
    plugin = loader.load_plugin(tmp_plugin)
    assert plugin.name == "demo"
    assert len(plugin.get_skills()) == 1
    skill = plugin.get_skill("greet")
    assert skill is not None
    assert skill.system_prompt == "Hello prompt"
    assert skill.tools == ["log_query"]


def test_load_all(tmp_path, tmp_plugin):
    loader = PluginLoader(tmp_plugin.parent)
    plugins = loader.load_all()
    assert len(plugins) == 1
    assert plugins[0].name == "demo"


def test_coding_plugin_loads():
    coding_dir = Path(__file__).parents[1] / "src" / "agent_os" / "plugins" / "coding"
    loader = PluginLoader(coding_dir.parent)
    plugin = loader.load_plugin(coding_dir, CodingPlugin)
    assert plugin.name == "coding"
    skills = {s.name for s in plugin.get_skills()}
    assert skills == {"diagnose", "code_fix"}


def test_ops_plugin_loads():
    ops_dir = Path(__file__).parents[1] / "src" / "agent_os" / "plugins" / "ops"
    loader = PluginLoader(ops_dir.parent)
    plugin = loader.load_plugin(ops_dir, OpsPlugin)
    assert plugin.name == "ops"
    skills = {s.name for s in plugin.get_skills()}
    assert skills == {"system_status"}


def test_security_plugin_loads():
    security_dir = Path(__file__).parents[1] / "src" / "agent_os" / "plugins" / "security"
    loader = PluginLoader(security_dir.parent)
    plugin = loader.load_plugin(security_dir, SecurityPlugin)
    assert plugin.name == "security"
    skills = {s.name for s in plugin.get_skills()}
    assert skills == {"security_scan"}


def test_docs_plugin_loads():
    docs_dir = Path(__file__).parents[1] / "src" / "agent_os" / "plugins" / "docs"
    loader = PluginLoader(docs_dir.parent)
    plugin = loader.load_plugin(docs_dir, DocsPlugin)
    assert plugin.name == "docs"
    skills = {s.name for s in plugin.get_skills()}
    assert skills == {"doc_generate"}


def test_plugin_register_tools(tmp_plugin):
    from agent_os.tools.builtins.log_query import LogQueryTool

    loader = PluginLoader(tmp_plugin.parent)
    plugin = loader.load_plugin(tmp_plugin)
    # Simulate plugin providing a tool
    plugin.get_tools = lambda: [LogQueryTool()]

    registry = ToolRegistry()
    loader.register_tools(registry)
    assert "log_query" in registry


@pytest.mark.asyncio
async def test_coding_end_to_end_workflow(tmp_path):
    """端到端：发现 500 错误 -> 日志查询 -> 代码搜索 -> 生成修复建议。"""
    from agent_os.tools.builtins.code_generate import CodeGenerateTool
    from agent_os.tools.builtins.code_search import CodeSearchTool
    from agent_os.tools.builtins.log_query import LogQueryTool
    from agent_os.tools.executor import ToolExecutor

    # 准备环境
    log_path = tmp_path / "app.log"
    log_path.write_text(
        "2024-01-01T10:00:00 ERROR 500 Internal Server Error in /api/users\n",
        encoding="utf-8",
    )
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    (src_dir / "users.py").write_text(
        "def get_users():\n    raise RuntimeError('db connection lost')\n",
        encoding="utf-8",
    )

    # 构造注册中心与执行器
    registry = ToolRegistry()
    registry.register(LogQueryTool())
    registry.register(CodeSearchTool())
    registry.register(CodeGenerateTool())
    executor = ToolExecutor(registry)

    # 1. 查询日志
    log_result = await executor.execute(
        ToolCall(name="log_query", arguments={"path": str(log_path), "level": "ERROR"})
    )
    assert log_result.success is True
    assert "500" in log_result.output

    # 2. 定位代码
    search_result = await executor.execute(
        ToolCall(name="code_search", arguments={"query": "get_users", "repo_path": str(tmp_path)})
    )
    assert search_result.success is True
    assert "users.py" in search_result.output

    # 3. 生成修复建议
    generate_result = await executor.execute(
        ToolCall(
            name="code_generate",
            arguments={
                "context": search_result.output,
                "instruction": "Fix the get_users function to handle db connection lost gracefully.",
                "language": "python",
            },
        )
    )
    assert generate_result.success is True
    assert generate_result.output
