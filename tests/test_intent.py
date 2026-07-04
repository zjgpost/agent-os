"""意图识别与路由测试。"""

import pytest

from agent_os.engine.intent import IntentClassifier, IntentType
from agent_os.engine.routing import get_domain_config, list_supported_domains

_TEST_CASES = [
    ("查一下今天的错误日志", IntentType.LOG_QUERY),
    ("最近一小时的报错日志", IntentType.LOG_QUERY),
    ("查看 production.log 里的 ERROR", IntentType.LOG_QUERY),
    ("过滤日志中的 500 错误", IntentType.LOG_QUERY),
    ("帮我查下系统日志", IntentType.LOG_QUERY),
    ("帮我查找用户登录失败的代码逻辑", IntentType.CODE_SEARCH),
    ("搜索 JWT 验证相关的代码", IntentType.CODE_SEARCH),
    ("find all functions using md5", IntentType.CODE_SEARCH),
    ("定位支付接口的实现位置", IntentType.CODE_SEARCH),
    ("查找数据库连接池配置代码", IntentType.CODE_SEARCH),
    ("最近1小时500错误激增，分析原因", IntentType.DIAGNOSE),
    ("为什么服务一直重启？", IntentType.DIAGNOSE),
    ("分析这个异常堆栈并给出修复建议", IntentType.DIAGNOSE),
    ("排查内存泄漏问题", IntentType.DIAGNOSE),
    ("analyze root cause of timeout errors", IntentType.DIAGNOSE),
    ("生成一个JWT验证的中间件代码", IntentType.CODE_FIX),
    ("帮我重构这段冗余的数据库查询代码", IntentType.CODE_FIX),
    ("修复这个 SQL 注入漏洞", IntentType.CODE_FIX),
    ("生成一个API限流的装饰器", IntentType.CODE_FIX),
    ("rewrite this function to use async", IntentType.CODE_FIX),
    ("hello", IntentType.GENERAL),
    ("你好", IntentType.GENERAL),
    ("今天天气怎么样", IntentType.GENERAL),
    ("你是谁", IntentType.GENERAL),
    ("讲个笑话", IntentType.GENERAL),
    ("日志在哪里看", IntentType.LOG_QUERY),
    ("怎么搜索代码", IntentType.CODE_SEARCH),
    ("系统出问题了", IntentType.DIAGNOSE),
    ("帮我改一下这个 bug", IntentType.CODE_FIX),
    ("hi", IntentType.GENERAL),
    ("查看 error.log", IntentType.LOG_QUERY),
    ("find login controller code", IntentType.CODE_SEARCH),
    ("分析 CPU 占用高的原因", IntentType.DIAGNOSE),
    ("把这段代码优化一下", IntentType.CODE_FIX),
    ("谢谢", IntentType.GENERAL),
    ("查询过去30分钟的日志", IntentType.LOG_QUERY),
    ("搜索所有 try-except 块", IntentType.CODE_SEARCH),
    ("为什么接口返回 403", IntentType.DIAGNOSE),
    ("给这个函数加上类型注解", IntentType.CODE_FIX),
    ("再见", IntentType.GENERAL),
    ("show me the latest logs", IntentType.LOG_QUERY),
    ("locate the retry logic", IntentType.CODE_SEARCH),
    ("diagnose connection refused error", IntentType.DIAGNOSE),
    ("patch the null pointer exception", IntentType.CODE_FIX),
    ("what can you do", IntentType.GENERAL),
    ("报错日志", IntentType.LOG_QUERY),
    ("代码在哪", IntentType.CODE_SEARCH),
    ("分析一下", IntentType.DIAGNOSE),
    ("修一下", IntentType.CODE_FIX),
    ("ok", IntentType.GENERAL),
    ("查看今天的系统日志", IntentType.LOG_QUERY),
    ("find where the timeout is handled", IntentType.CODE_SEARCH),
    ("查看服务器 CPU 和内存", IntentType.SYSTEM_STATUS),
    ("检查磁盘使用情况", IntentType.SYSTEM_STATUS),
    ("系统资源状态", IntentType.SYSTEM_STATUS),
    ("扫描仓库敏感信息", IntentType.SECURITY_SCAN),
    ("检查依赖漏洞", IntentType.SECURITY_SCAN),
    ("安全扫描", IntentType.SECURITY_SCAN),
    ("给这段代码生成 docstring", IntentType.DOC_GENERATE),
    ("生成 README 说明", IntentType.DOC_GENERATE),
    ("写个文档摘要", IntentType.DOC_GENERATE),
]


@pytest.mark.asyncio
async def test_intent_classifier_accuracy():
    classifier = IntentClassifier()
    correct = 0
    for text, expected in _TEST_CASES:
        intent = await classifier.classify(text)
        if intent.intent == expected:
            correct += 1
    accuracy = correct / len(_TEST_CASES)
    assert accuracy >= 0.85, f"Intent accuracy {accuracy:.2%} below threshold"


@pytest.mark.asyncio
async def test_specific_log_query():
    classifier = IntentClassifier()
    intent = await classifier.classify("查一下今天的错误日志")
    assert intent.intent == IntentType.LOG_QUERY
    assert intent.domain == "coding"


@pytest.mark.asyncio
async def test_specific_diagnose():
    classifier = IntentClassifier()
    intent = await classifier.classify("最近1小时500错误激增，分析原因")
    assert intent.intent == IntentType.DIAGNOSE


@pytest.mark.asyncio
async def test_general_fallback():
    classifier = IntentClassifier()
    intent = await classifier.classify("今天吃什么")
    assert intent.intent == IntentType.GENERAL


def test_domain_routing():
    from agent_os.engine.intent import Intent

    intent = Intent(intent=IntentType.DIAGNOSE)
    config = get_domain_config(intent)
    assert config.domain == "coding"
    assert config.skill == "diagnose"
    assert "log_query" in config.default_tools


def test_list_supported_domains():
    domains = list_supported_domains()
    assert len(domains) == 8
    assert any(d["intent"] == "log_query" for d in domains)
    assert any(d["intent"] == "system_status" for d in domains)
    assert any(d["intent"] == "security_scan" for d in domains)
    assert any(d["intent"] == "doc_generate" for d in domains)
