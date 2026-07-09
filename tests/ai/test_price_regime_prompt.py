"""Phase A — PRICE-REGIME prompt rendering (the `<delta>` stack line + JSON shape).

Verifies the displacement-axis stack line renders once between Returns and Timeframes
when >=1 window carries a price_regime, that price_regime is stripped and the 12h/24h
returns-only rows are excluded from the per-window JSON dump, and that a context with
no price_regime renders no stack line (byte-identical to pre-sprint).
"""

from __future__ import annotations

from booksmart.ai.prompt_builder import PromptBuilder

_STACK_LABEL = "Price regime (displacement axis; distinct from SVI flow_regime):"


def _ctx(timeframes: dict) -> dict:
    return {
        "_freshness_meta": {},
        "instrument": "GCM6",
        "delta": {"session_cvd": 100, "last_price": 2000.0, "timeframes": timeframes},
    }


_PLAIN_TFS = {
    "5m": {"delta": 200, "returns_points": 6.0, "returns_pct": 0.2,
           "window_fill_pct": 0.9, "window_seconds": 300},
}

_REGIME_TFS = {
    "5m": {"delta": 200, "returns_points": 6.0, "returns_pct": 0.2,
           "window_fill_pct": 0.9, "window_seconds": 300},
    "30m": {"delta": 800, "returns_points": 25.0, "returns_pct": 1.0,
            "window_fill_pct": 1.0, "window_seconds": 1800, "price_regime": "DRIFT_UP"},
    "12h": {"returns_points": 90.0, "returns_pct": 3.6, "window_seconds": 43200,
            "price_regime": "TRENDING_UP"},
}


def _delta_block(user: str) -> str:
    start = user.index("<delta")
    return user[start:user.index("</delta>", start)]


def test_no_stack_line_when_no_price_regime():
    pb = PromptBuilder()
    _, user = pb.build_signal_prompt(_ctx(_PLAIN_TFS), macro_brief="Macro.")
    assert _STACK_LABEL not in user


def test_stack_line_rendered_once_between_returns_and_timeframes():
    pb = PromptBuilder()
    _, user = pb.build_signal_prompt(_ctx(_REGIME_TFS), macro_brief="Macro.")
    assert user.count(_STACK_LABEL) == 1
    i_ret = user.index("- Returns:")
    i_stack = user.index("- " + _STACK_LABEL)
    i_tf = user.index("- Timeframes:")
    assert i_ret < i_stack < i_tf
    # Only tagged windows appear; the untagged 5m is excluded from the stack.
    stack = user[i_stack:i_tf]
    assert "30m=DRIFT_UP" in stack
    assert "12h=TRENDING_UP" in stack
    assert "5m=" not in stack


def test_timeframes_json_strips_regime_and_excludes_returns_only_rows():
    pb = PromptBuilder()
    _, user = pb.build_signal_prompt(_ctx(_REGIME_TFS), macro_brief="Macro.")
    i_tf = user.index("- Timeframes:")
    tf_block = user[i_tf:user.index("</delta>", i_tf)]
    # price_regime never leaks into the raw per-window JSON.
    assert "price_regime" not in tf_block
    # The 12h returns-only row is NOT a JSON key (it lives only in Returns + stack).
    assert '"12h"' not in tf_block
    # Full rows ARE dumped.
    assert '"5m"' in tf_block
    assert '"30m"' in tf_block
    # But 12h/24h DO surface in the Returns line (returns-only visibility).
    assert "12h:" in user[user.index("- Returns:"):i_tf]


def test_returns_only_na_row_still_omitted_from_json_but_shown_na():
    # A cold 24h returns-only row (returns None, regime None) must render n/a in
    # Returns, be excluded from the JSON, and add nothing to the stack.
    tfs = {
        "5m": {"delta": 200, "returns_points": 6.0, "returns_pct": 0.2,
               "window_fill_pct": 0.9, "window_seconds": 300},
        "24h": {"returns_points": None, "returns_pct": None, "window_seconds": 86400,
                "price_regime": None},
    }
    pb = PromptBuilder()
    _, user = pb.build_signal_prompt(_ctx(tfs), macro_brief="Macro.")
    # No window is tagged → no stack line at all.
    assert _STACK_LABEL not in user
    assert "24h: n/a" in user
    tf_block = _delta_block(user)
    assert '"24h"' not in tf_block


def test_brief_prompt_also_renders_stack_line():
    # The stack surfaces to macro too (shared _format_context_sections).
    pb = PromptBuilder()
    _, user = pb.build_brief_prompt(_ctx(_REGIME_TFS))
    assert user.count(_STACK_LABEL) == 1
    assert "30m=DRIFT_UP" in user
