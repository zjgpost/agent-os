"""消息模型测试。"""

from agent_os.models import AgentMessage, Message, Role, ToolMessage, UserMessage


def test_user_message():
    msg = UserMessage(content="hello")
    assert msg.role == Role.USER
    assert msg.content == "hello"


def test_agent_message():
    msg = AgentMessage(content="hi")
    assert msg.role == Role.AGENT


def test_tool_message_with_metadata():
    msg = ToolMessage(content="result", tool_name="log_query", tool_call_id="call_1")
    assert msg.tool_name == "log_query"
    assert msg.tool_call_id == "call_1"


def test_message_defaults():
    msg = Message(role=Role.USER, content="test")
    assert msg.metadata == {}
    assert msg.created_at is not None
