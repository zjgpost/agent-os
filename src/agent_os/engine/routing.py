"""领域路由模块。

职责：
    根据识别出的意图加载对应的领域配置与技能入口，
    将高层意图映射到具体的处理图与工具集合。

作者：Agent OS Team
日期：2026-07-04
"""

from dataclasses import dataclass
from typing import Any

from agent_os.engine.intent import Intent, IntentType


@dataclass
class DomainConfig:
    """领域配置。"""

    domain: str
    skill: str
    entry_node: str
    default_tools: list[str]
    prompt: str


# 支持 coding、ops、security、docs 领域
_DOMAIN_ROUTING_TABLE: dict[IntentType, DomainConfig] = {
    IntentType.LOG_QUERY: DomainConfig(
        domain="coding",
        skill="log_query",
        entry_node="collect_info",
        default_tools=["log_query"],
        prompt="你是一名研发运维助手，擅长从日志中定位问题。",
    ),
    IntentType.CODE_SEARCH: DomainConfig(
        domain="coding",
        skill="code_search",
        entry_node="collect_info",
        default_tools=["code_search"],
        prompt="你是一名研发运维助手，擅长在代码库中检索相关代码。",
    ),
    IntentType.DIAGNOSE: DomainConfig(
        domain="coding",
        skill="diagnose",
        entry_node="collect_info",
        default_tools=["log_query", "code_search"],
        prompt="你是一名研发运维助手，擅长故障诊断与根因分析。",
    ),
    IntentType.CODE_FIX: DomainConfig(
        domain="coding",
        skill="code_fix",
        entry_node="locate_code",
        default_tools=["code_search", "code_generate"],
        prompt="你是一名研发运维助手，擅长代码修复与重构。",
    ),
    IntentType.SYSTEM_STATUS: DomainConfig(
        domain="ops",
        skill="system_status",
        entry_node="collect_info",
        default_tools=["system_status"],
        prompt="你是一名系统运维助手，擅长监控系统资源状态。",
    ),
    IntentType.SECURITY_SCAN: DomainConfig(
        domain="security",
        skill="security_scan",
        entry_node="collect_info",
        default_tools=["security_scan"],
        prompt="你是一名安全工程师，擅长依赖漏洞与敏感信息扫描。",
    ),
    IntentType.DOC_GENERATE: DomainConfig(
        domain="docs",
        skill="doc_generate",
        entry_node="collect_info",
        default_tools=["doc_generate"],
        prompt="你是一名技术写作者，擅长生成清晰简洁的开发者文档。",
    ),
    IntentType.GENERAL: DomainConfig(
        domain="coding",
        skill="general",
        entry_node="respond",
        default_tools=[],
        prompt="你是一名研发运维助手，回答用户的一般性问题。",
    ),
}


def get_domain_config(intent: Intent) -> DomainConfig:
    """根据意图返回领域配置。"""
    return _DOMAIN_ROUTING_TABLE.get(
        intent.intent,
        _DOMAIN_ROUTING_TABLE[IntentType.GENERAL],
    )


def list_supported_domains() -> list[dict[str, Any]]:
    """返回支持的领域与意图列表（供调试与文档使用）。"""
    return [
        {
            "intent": intent.value,
            "domain": config.domain,
            "skill": config.skill,
            "entry_node": config.entry_node,
            "tools": config.default_tools,
        }
        for intent, config in _DOMAIN_ROUTING_TABLE.items()
    ]
