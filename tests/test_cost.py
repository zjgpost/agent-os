"""LLM 成本估算测试。"""

from agent_os.llm.cost import estimate_cost, format_cost


def test_estimate_cost_sonnet():
    estimate = estimate_cost(input_tokens=1000, output_tokens=500)
    assert estimate.input_tokens == 1000
    assert estimate.output_tokens == 500
    assert estimate.input_cost_usd == 1000 * 3.0 / 1_000_000
    assert estimate.output_cost_usd == 500 * 15.0 / 1_000_000
    assert estimate.total_cost_usd == estimate.input_cost_usd + estimate.output_cost_usd


def test_estimate_cost_demo_is_free():
    estimate = estimate_cost(input_tokens=10000, output_tokens=10000, model="demo")
    assert estimate.total_cost_usd == 0.0


def test_estimate_cost_unknown_model_uses_default():
    estimate = estimate_cost(input_tokens=1000, output_tokens=500, model="unknown-model")
    assert estimate.total_cost_usd > 0


def test_format_cost():
    assert "0.004500" in format_cost(0.0045)
    assert "$" in format_cost(0.0045)
