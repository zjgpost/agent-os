"""意图识别模块。

职责：
    将用户自然语言输入识别为结构化意图（领域、意图类型、置信度、实体）。
    优先使用 LLM few-shot 提示；无 API Key 时回退到规则分类器，
    确保测试与演示不依赖外部服务。

作者：Agent OS Team
日期：2026-07-04
"""

import json
import re
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

from agent_os.config import get_settings
from agent_os.core.logger import get_logger
from agent_os.llm import LLMClient

logger = get_logger(__name__)


class IntentType(str, Enum):
    """支持的意图类型。"""

    LOG_QUERY = "log_query"           # 查询日志
    CODE_SEARCH = "code_search"       # 搜索代码
    DIAGNOSE = "diagnose"            # 故障诊断
    CODE_FIX = "code_fix"            # 代码修复
    SYSTEM_STATUS = "system_status"  # 系统状态
    SECURITY_SCAN = "security_scan"  # 安全扫描
    DOC_GENERATE = "doc_generate"    # 文档生成
    GENERAL = "general"              # 通用对话


class Intent(BaseModel):
    """结构化意图结果。"""

    domain: str = Field(default="coding", description="领域")
    intent: IntentType = Field(..., description="意图类型")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="置信度")
    entities: dict[str, Any] = Field(default_factory=dict, description="提取的实体")


INTENT_CLASSIFICATION_PROMPT = """You are an intent classifier for an R&D operations assistant.
Classify the user's message into exactly one of these intents:
- log_query: querying logs (e.g., error logs, recent logs, filter logs)
- code_search: searching code (e.g., find function, locate code, search repo)
- diagnose: diagnosing failures (e.g., analyze errors, root cause, why is it failing)
- code_fix: fixing or refactoring code (e.g., fix bug, refactor, generate patch)
- system_status: checking system resources (e.g., CPU, memory, disk usage)
- security_scan: security audit (e.g., scan vulnerabilities, check secrets)
- doc_generate: generating documentation (e.g., write docstring, update README)
- general: general conversation or unrelated

Respond ONLY with a JSON object in this exact format:
{
  "intent": "one_of_the_above",
  "confidence": 0.95,
  "entities": {}
}

Examples:
User: 查一下今天的错误日志
{"intent": "log_query", "confidence": 0.95, "entities": {"time": "today"}}

User: 帮我找用户登录失败的代码
{"intent": "code_search", "confidence": 0.9, "entities": {"topic": "user login failure"}}

User: 最近1小时500错误激增，分析原因
{"intent": "diagnose", "confidence": 0.95, "entities": {"status_code": 500, "time": "1 hour"}}

User: 帮我重构这段冗余的数据库查询代码
{"intent": "code_fix", "confidence": 0.9, "entities": {"task": "refactor database query"}}

User: 查看服务器 CPU 和内存
{"intent": "system_status", "confidence": 0.95, "entities": {}}

User: 扫描仓库敏感信息
{"intent": "security_scan", "confidence": 0.95, "entities": {"scan_type": "secret"}}

User: 给这段代码生成 docstring
{"intent": "doc_generate", "confidence": 0.95, "entities": {"doc_type": "docstring"}}

User: hello
{"intent": "general", "confidence": 1.0, "entities": {}}
"""


_RULE_PATTERNS: list[tuple[IntentType, dict[str, int]]] = [
    (
        IntentType.LOG_QUERY,
        {"日志": 2, "log": 2, "logs": 2, "报错": 2, "error": 2, "errors": 2, "查询": 1, "查": 1, "查看": 1, "过滤": 1, "filter": 1},
    ),
    (
        IntentType.CODE_SEARCH,
        {"代码": 1, "找": 2, "查找": 2, "搜索": 2, "定位": 2, "locate": 2, "search": 2, "find": 2, "function": 2, "functions": 2, "在哪": 2, "位置": 2},
    ),
    (
        IntentType.DIAGNOSE,
        {"分析": 2, "原因": 2, "为什么": 2, "故障": 2, "问题": 1, "diagnose": 3, "diagnosis": 3, "analyze": 2, "analysis": 2, "root cause": 3, "排查": 2, "出错": 1, "失败": 1, "异常": 1},
    ),
    (
        IntentType.CODE_FIX,
        {"修复": 2, "重构": 3, "生成": 2, "fix": 2, "fixing": 2, "refactor": 2, "patch": 2, "rewrite": 3, "rewriting": 3, "改": 2, "优化": 2, "加": 1, "建议": 1, "修": 2},
    ),
    (
        IntentType.SYSTEM_STATUS,
        {
            "cpu": 2, "内存": 2, "磁盘": 2, "状态": 1, "system": 1, "status": 2,
            "memory": 2, "disk": 2, "load": 1, "使用率": 2, "资源": 1,
        },
    ),
    (
        IntentType.SECURITY_SCAN,
        {
            "安全": 2, "扫描": 2, "漏洞": 2, "secret": 2, "凭据": 2, "密码": 2,
            "security": 2, "scan": 2, "vulnerability": 2, "leak": 2, "敏感": 2,
        },
    ),
    (
        IntentType.DOC_GENERATE,
        {
            "文档": 2, "docstring": 3, "注释": 2, "readme": 3, "说明": 1,
            "documentation": 2, "document": 2, "生成文档": 3,
        },
    ),
]


class IntentClassifier:
    """意图分类器。"""

    def __init__(self, llm_client: LLMClient | None = None) -> None:
        self.llm = llm_client or LLMClient()
        self.settings = get_settings()

    @staticmethod
    def _keyword_matches(text: str, lowered: str, keyword: str) -> bool:
        """判断关键词是否命中（英文使用单词边界，中文使用子串）。"""
        if keyword.isascii():
            return bool(re.search(rf"\b{re.escape(keyword)}\b", lowered))
        return keyword in text

    def _rule_classify(self, text: str) -> Intent:
        """基于关键词的规则分类器（降级方案）。"""
        lowered = text.lower()
        scores: dict[IntentType, int] = dict.fromkeys(IntentType, 0)
        for intent, keywords in _RULE_PATTERNS:
            for keyword, weight in keywords.items():
                if self._keyword_matches(text, lowered, keyword):
                    scores[intent] += weight

        if not any(scores.values()):
            return Intent(intent=IntentType.GENERAL, confidence=1.0)

        best = max(scores, key=scores.get)  # type: ignore[arg-type]
        return Intent(intent=best, confidence=0.7)

    @staticmethod
    def _extract_json(text: str) -> str | None:
        """从 LLM 输出中提取 JSON 片段。"""
        # 优先匹配 ```json ... ``` 代码块
        code_block = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
        if code_block:
            return code_block.group(1)
        # 否则匹配第一个 {...}
        brace = re.search(r"(\{.*?\})", text, re.DOTALL)
        return brace.group(1) if brace else None

    async def classify(self, text: str) -> Intent:
        """对输入文本进行意图分类。"""
        if not self.settings.anthropic_api_key:
            logger.debug("intent_rule_classification", text=text)
            return self._rule_classify(text)

        messages = [
            {"role": "system", "content": INTENT_CLASSIFICATION_PROMPT},
            {"role": "user", "content": text},
        ]
        try:
            response = await self.llm.chat(messages)
            json_str = self._extract_json(response.content)
            if json_str:
                data = json.loads(json_str)
                intent = IntentType(data.get("intent", "general"))
                confidence = float(data.get("confidence", 0.8))
                entities = data.get("entities", {})
                return Intent(intent=intent, confidence=confidence, entities=entities)
        except Exception as exc:
            logger.warning("intent_llm_failed", error=str(exc), text=text)

        return self._rule_classify(text)


def classify_intent(text: str) -> Intent:
    """同步便捷函数（自动创建分类器）。"""
    import asyncio
    return asyncio.run(IntentClassifier().classify(text))
