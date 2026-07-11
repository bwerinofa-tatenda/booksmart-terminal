"""Phase 2 — VOL-REGIME prompt rendering (the `<delta>` vol stack line + JSON shape).

Verifies the range-axis stack line renders once directly after the price-regime line
(between it and Timeframes) when >=1 window carries a vol_regime, that vol_regime is
stripped from the per-window JSON while range_points stays (raw substrate), and that a
context with no vol_regime renders no vol line (byte-identical to pre-vol).
"""

from __future__ import annotations

from booksmart.ai.prompt_builder import PromptBuilder

_PRICE_LABEL = "Price regime (displacement axis; distinct from SVI flow_regime):"
_VOL_LABEL = "Vol regime (range axis: high-low travel, unsigned"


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

_VOL_TFS = {
    "5m": {"delta": 200, "returns_points": 6.0, "returns_pct": 0.2,
           "window_fill_pct": 0.9, "window_seconds": 300,
           "price_regime": "BALANCED", "range_points": 16.0, "vol_regime": "ELEVATED"},
    "30m": {"delta": 800, "returns_points": 25.0, "returns_pct": 1.0,
            "window_fill_pct": 1.0, "window_seconds": 1800,
            "price_regime": "DRIFT_UP", "range_points": 46.0, "vol_regime": "EXPANDED"},
    "12h": {"returns_points": 90.0, "returns_pct": 3.6, "window_seconds": 43200,
            "price_regime": "TRENDING_UP", "range_points": 200.0, "vol_regime": "EXPANDED"},
}


def _delta_block(user: str) -> str:
    start = user.index("<delta")
    return user[start:user.index("</delta>", start)]


def test_no_vol_line_when_no_vol_regime():
    pb = PromptBuilder()
    _, user = pb.build_signal_prompt(_ctx(_PLAIN_TFS), macro_brief="Macro.")
    assert _VOL_LABEL not in user


def test_vol_line_rendered_once_after_price_line_before_timeframes():
    pb = PromptBuilder()
    _, user = pb.build_signal_prompt(_ctx(_VOL_TFS), macro_brief="Macro.")
    assert user.count(_VOL_LABEL) == 1
    i_price = user.index("- " + _PRICE_LABEL)
    i_vol = user.index("- " + _VOL_LABEL)
    i_tf = user.index("- Timeframes:")
    assert i_price < i_vol < i_tf
    # Only vol-tagged windows appear on the vol stack.
    stack = user[i_vol:i_tf]
    assert "5m=ELEVATED" in stack
    assert "30m=EXPANDED" in stack
    assert "12h=EXPANDED" in stack


def test_json_strips_vol_regime_but_keeps_range_points():
    pb = PromptBuilder()
    _, user = pb.build_signal_prompt(_ctx(_VOL_TFS), macro_brief="Macro.")
    i_tf = user.index("- Timeframes:")
    tf_block = user[i_tf:user.index("</delta>", i_tf)]
    # vol_regime never leaks into the raw per-window JSON.
    assert "vol_regime" not in tf_block
    # range_points DOES stay — raw substrate parallel to returns_points.
    assert "range_points" in tf_block
    # Full rows are dumped; the 12h returns-only row is not a JSON key.
    assert '"5m"' in tf_block
    assert '"30m"' in tf_block
    assert '"12h"' not in tf_block


def test_brief_prompt_also_renders_vol_line():
    pb = PromptBuilder()
    _, user = pb.build_brief_prompt(_ctx(_VOL_TFS))
    assert user.count(_VOL_LABEL) == 1
    assert "30m=EXPANDED" in user
