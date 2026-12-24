"""Pricing table and dated-snapshot resolution (phase-5 follow-up).

The count-everything rule needs a served model to price to a non-null cost so its
spend lands on the budget. These cover the Sonnet family entry, the dated-snapshot
fallback, and that a truly unknown model still prices to None.
"""

from decimal import Decimal

import pytest

from app.pricing import cost_usd, price_for

# Sonnet 4.5 lists at $3/M in, $15/M out: 1000 + 1000 tokens = $0.018.
SONNET_COST = Decimal("0.018000")


def test_sonnet_4_5_has_a_real_price():
    assert cost_usd("claude-sonnet-4-5", 1000, 1000) == SONNET_COST


def test_dated_snapshot_resolves_to_family_price():
    dated = cost_usd("claude-sonnet-4-5-20250929", 1000, 1000)
    assert dated == cost_usd("claude-sonnet-4-5", 1000, 1000) == SONNET_COST


@pytest.mark.parametrize(
    "model",
    [
        "mistral-large",  # no provider, no date
        "claude-bogus-9-9",  # claude-shaped but not in the table
        "claude-bogus-9-9-20250101",  # dated, but the family is still unknown
    ],
)
def test_unknown_model_prices_to_none(model):
    assert cost_usd(model, 1000, 1000) is None


def test_existing_entries_unchanged():
    # Spot-check that adding the entry and the fallback did not move known prices.
    # Sonnet 5 lists at $2/M in, $10/M out: 1000 + 1000 tokens = $0.012.
    assert cost_usd("claude-sonnet-5", 1000, 1000) == Decimal("0.012000")
    assert cost_usd("claude-sonnet-4-5", 1000, 1000) == SONNET_COST
    assert cost_usd("claude-opus-4-8", 1000, 1000) == Decimal("0.030000")
    # An explicit dated entry still matches exactly (and its undated family agrees).
    assert cost_usd("claude-haiku-4-5-20251001", 1000, 1000) == cost_usd(
        "claude-haiku-4-5", 1000, 1000
    )


@pytest.mark.parametrize(
    "model, expected",
    [
        ("claude-opus-5-6", "0.024000"),  # $4 / $20
        ("claude-sonnet-5-6", "0.012000"),  # $2 / $10
        ("claude-fable-5-2", "0.048000"),  # $8 / $40
        ("claude-haiku-5-5", "0.000600"),  # $0.10 / $0.50
    ],
)
def test_current_models_are_priced(model, expected):
    assert cost_usd(model, 1000, 1000) == Decimal(expected)


@pytest.mark.parametrize("model", ["claude-haiku-5-5", "claude-haiku-5-5-20260101"])
def test_haiku_5_5_at_the_long_prompt_line_bills_the_normal_price(model):
    # Exactly 100,000 input tokens is not over the line: $0.10 / $0.50.
    assert cost_usd(model, 100_000, 1000) == Decimal("0.010500")


@pytest.mark.parametrize("model", ["claude-haiku-5-5", "claude-haiku-5-5-20260101"])
def test_haiku_5_5_over_the_long_prompt_line_bills_the_long_prompt_price(model):
    # Over 100,000 input tokens the whole call bills at $0.50 / $2.50.
    assert cost_usd(model, 200_000, 1000) == Decimal("0.102500")


def test_known_model_with_no_usage_is_none():
    assert cost_usd("claude-sonnet-4-5", None, None) is None


@pytest.mark.parametrize(
    "model",
    [
        "nvidia/nemotron-3-super-120b-a12b",  # NIM worker
        "gpt-5.6-terra",                   # OpenAI drafter
        "gemini-3.8-flash",                # Gemini checker rung
        "claude-sonnet-5",                 # Anthropic closer
    ],
)
def test_agent_ladder_models_are_priced(model):
    # Every rung of the four-provider ladder must resolve to a finite price so its
    # cost estimate is finite and the rung is not blocked.
    assert price_for(model) is not None
