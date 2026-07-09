from datetime import datetime, timezone

from booksmart.ai.prompt_builder import PromptBuilder


def _ts(seconds_ago: float = 0) -> str:
    return datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc).isoformat()


def _base_context() -> dict:
    return {
        "timestamp": "2026-05-15T09:00:00Z",
        "session": "US",
    }


def test_large_trade_section_renders_when_alerts_present():
    builder = PromptBuilder()
    context = _base_context() | {
        "large_trades": {
            "threshold_contracts": 20,
            "recent_alerts": [
                {
                    "instrument": "GCM6",
                    "alert_timestamp": _ts(),
                    "threshold_contracts": 20,
                    "trade_volume": 25,
                    "side": "BUY",
                    "price": 3350.5,
                    "trade_id": "t1",
                    "signal_horizon": "SESSION",
                    "meta_order_volume": 180,
                    "meta_order_prints": 4,
                    "meta_order_duration_seconds": 12.0,
                    "meta_order_concentration": 0.72,
                },
            ],
            "last_alert_age_seconds": 45.0,
            "signal_horizon": "SESSION",
            "active_followthrough_windows": [
                {
                    "stage": "1m",
                    "side": "BUY",
                    "volume_total": 120,
                    "opposite_volume_total": 40,
                    "net_volume": 80,
                    "threshold": 100,
                    "window_end": "2026-05-15T09:01:00+00:00",
                },
            ],
            "recent_followthroughs": [
                {
                    "stage": "1m",
                    "side": "BUY",
                    "volume_total": 145,
                    "opposite_volume_total": 20,
                    "net_volume": 125,
                    "threshold": 100,
                    "triggered_at": "2026-05-15T09:00:45+00:00",
                },
            ],
        },
        "_freshness_meta": {
            "large_trades": {
                "freshness": "live",
                "source": "large_trade_tracker",
                "coverage_complete": True,
            },
        },
    }

    _, user = builder.build_signal_prompt(context, macro_brief="Macro brief.")

    assert '<large_trades freshness="live"' in user
    assert "threshold=\"20\"" in user
    assert "Threshold: single trade >= 20 contracts" in user
    assert "Recent alerts: 1" in user
    assert "single-print execution evidence" in user
    assert "Active follow-through windows: 1" in user
    assert "Recent follow-through alerts: 1" in user
    # Headlines show NET (matches the firing criterion) with opposite as context.
    assert "active 1m BUY net 80x/100x (vs 40x opp)" in user
    assert "follow-through 1m BUY net 125x > 100x (vs 20x opp)" in user
    # F3: meta-order label renders for a multi-print sample with a real HHI.
    assert "meta-order 180x/4 prints over 12s HHI 0.72" in user


def test_meta_order_label_gated_on_two_prints():
    builder = PromptBuilder()
    context = _base_context() | {
        "large_trades": {
            "threshold_contracts": 20,
            "recent_alerts": [
                {
                    "instrument": "GCM6",
                    "alert_timestamp": _ts(),
                    "side": "BUY",
                    "trade_volume": 30,
                    "price": 3350.5,
                    "meta_order_volume": 30,
                    "meta_order_prints": 1,
                    "meta_order_duration_seconds": 0.0,
                    "meta_order_concentration": 0.0,
                },
            ],
            "last_alert_age_seconds": 45.0,
        },
    }

    _, user = builder.build_signal_prompt(context, macro_brief="Macro brief.")

    # D3a: a lone-print sample never renders the meta-order label.
    assert "meta-order" not in user


def test_meta_order_below_floor_hhi_renders_n_a():
    builder = PromptBuilder()
    context = _base_context() | {
        "large_trades": {
            "threshold_contracts": 20,
            "recent_alerts": [
                {
                    "instrument": "GCM6",
                    "alert_timestamp": _ts(),
                    "side": "BUY",
                    "trade_volume": 30,
                    "price": 3350.5,
                    "meta_order_volume": 45,
                    "meta_order_prints": 3,
                    "meta_order_duration_seconds": 8.0,
                    "meta_order_concentration": 0.0,
                },
            ],
            "last_alert_age_seconds": 45.0,
        },
    }

    _, user = builder.build_signal_prompt(context, macro_brief="Macro brief.")

    # D3b: a below-floor 0.0 sample is shown as n/a, never as diffuse 0.00.
    assert "meta-order 45x/3 prints over 8s HHI n/a" in user
    assert "HHI 0.00" not in user


def test_large_trade_section_omitted_when_no_alerts():
    builder = PromptBuilder()
    context = _base_context() | {
        "large_trades": {
            "threshold_contracts": 20,
            "recent_alerts": [],
            "last_alert_age_seconds": None,
        },
    }

    _, user = builder.build_signal_prompt(context, macro_brief="Macro brief.")

    assert "<large_trades" not in user


def test_recent_large_trade_alert_surfaces_in_decision_relevance():
    builder = PromptBuilder()
    context = _base_context() | {
        "large_trades": {
            "threshold_contracts": 20,
            "recent_alerts": [
                {
                    "side": "SELL",
                    "trade_volume": 30,
                    "price": 3350.5,
                    "alert_timestamp": _ts(),
                },
            ],
            "last_alert_age_seconds": 60.0,
        },
    }

    _, user = builder.build_signal_prompt(context, macro_brief="Macro brief.")

    assert "Large trade alert" in user
    assert "single-print execution evidence" in user


def test_recent_large_trade_followthrough_surfaces_in_decision_relevance():
    builder = PromptBuilder()
    context = _base_context() | {
        "large_trades": {
            "threshold_contracts": 20,
            "recent_alerts": [
                {
                    "side": "SELL",
                    "trade_volume": 30,
                    "price": 3350.5,
                    "alert_timestamp": _ts(),
                },
            ],
            "last_alert_age_seconds": 60.0,
            "recent_followthroughs": [
                {
                    "stage": "5m",
                    "side": "SELL",
                    "volume_total": 550,
                    "threshold": 500,
                },
            ],
        },
    }

    _, user = builder.build_signal_prompt(context, macro_brief="Macro brief.")

    assert "Large trade follow-through" in user
    assert "sustained same-side execution" in user
