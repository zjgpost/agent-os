"""LLM 客户端测试。"""

import pytest

from agent_os.llm import LLMClient


@pytest.mark.asyncio
async def test_demo_mode_hello():
    client = LLMClient(api_key=None, model="demo")
    response = await client.chat([{"role": "user", "content": "hello"}])
    assert "Hello! I'm Agent OS" in response.content
    assert response.model == "demo"


@pytest.mark.asyncio
async def test_demo_mode_unknown():
    client = LLMClient(api_key=None, model="demo")
    response = await client.chat([{"role": "user", "content": "random input"}])
    assert "demo mode" in response.content


@pytest.mark.asyncio
async def test_stream_demo_mode():
    client = LLMClient(api_key=None, model="demo")
    chunks = [chunk async for chunk in client.stream_chat([{"role": "user", "content": "hi"}])]
    assert any("Hello! I'm Agent OS" in chunk for chunk in chunks)
