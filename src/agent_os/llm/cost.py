"""LLM 成本估算。

职责：
    根据输入/输出 token 数与模型单价估算单次调用成本。

作者：Agent OS Team
日期：2026-07-04
"""

from dataclasses import dataclass


@dataclass
class CostEstimate:
    """成本估算结果。"""

    input_tokens: int
    output_tokens: int
    input_cost_usd: float
    output_cost_usd: float
    total_cost_usd: float


# 每百万 token 单价（USD）
MODEL_PRICING: dict[str, tuple[float, float]] = {
    "claude-3-5-sonnet-20240620": (3.0, 15.0),
    "claude-3-5-sonnet": (3.0, 15.0),
    "claude-3-opus-20240229": (15.0, 75.0),
    "claude-3-haiku-20240307": (0.25, 1.25),
    "demo": (0.0, 0.0),
}


def estimate_cost(
    input_tokens: int,
    output_tokens: int,
    model: str = "claude-3-5-sonnet",
) -> CostEstimate:
    """估算一次 LLM 调用的成本。"""
    input_price, output_price = MODEL_PRICING.get(model, (3.0, 15.0))
    input_cost = input_tokens * input_price / 1_000_000
    output_cost = output_tokens * output_price / 1_000_000
    return CostEstimate(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        input_cost_usd=input_cost,
        output_cost_usd=output_cost,
        total_cost_usd=input_cost + output_cost,
    )


def format_cost(cost_usd: float) -> str:
    """格式化成本显示。"""
    if cost_usd < 0.0001:
        return f"${cost_usd:.8f}"
    return f"${cost_usd:.6f}"
