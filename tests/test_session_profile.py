"""SessionProfile loader, delivery guards, and launch profile coverage.

``config/profiles/gc.yaml`` parses to a single-instance ``SessionProfile`` (v1
enforces exactly one); unknown keys, a two-instance list and a bare-off news
boolean are hard errors. **Δ4**: an unset ``BOOKSMART_PROFILE`` errors loudly,
naming the var and the profiles dir. Whitelist env-override scope and
suppression are covered at both the loader and the bot choke point.

The **GAP-1** guard rejects a ``mode: live`` instance whose ``chat_id`` is unset,
empty, ``"0"`` or ``0``, while the same shape under ``observe`` loads and the GC
parity profile loads with zero-valued THREAD ids, so those stay legal. The golden
gate resolves the GC profile to configs byte-equal to the WP0 fixture, proving the
indirection adds no drift; ES/NQ are live rather than ``observe``, so advisories
reach Signals with the other eleven categories suppressed as on GC.
"""

from __future__ import annotations

import dataclasses
import json
import os
from pathlib import Path

import pytest

from booksmart.products.profiles import (
    DELIVERY_CATEGORIES,
    PROFILES_DIR,
    ProfileError,
    load_profile,
    load_profile_from_env,
    resolve_delivery_threads,
    resolve_path,
)

_REPO_ROOT = Path(__file__).parent.parent
_GC_PROFILE = _REPO_ROOT / "config" / "profiles" / "gc.yaml"
_FIXTURE = Path(__file__).parent / "fixtures" / "golden_config_gc.json"

_SCRUB_PREFIXES = (
    "TELEGRAM_", "RITHMIC_", "OPTIONS_", "BOOKSMART_",
    "BARS_", "AI_", "CBOE_", "NATS_", "WS_AUTH_", "LARGE_TRADE_", "HEATMAP_",
    "ABSORPTION_", "SVI_", "VOLUME_PROFILE_", "ANTHROPIC_", "DEEPSEEK_",
    "GROK_", "GEMINI_", "OPENROUTER_", "ALIBABA_", "DASHSCOPE_",
)


def _scrub_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in list(os.environ):
        if key.startswith(_SCRUB_PREFIXES):
            monkeypatch.delenv(key, raising=False)


def _norm(cfg) -> dict:
    return json.loads(json.dumps(dataclasses.asdict(cfg)))


def _write(tmp_path: Path, body: str) -> Path:
    p = tmp_path / "profile.yaml"
    p.write_text(body, encoding="utf-8")
    return p


_ES_LIVE = """\
meta: { id: es }
instances:
  - instance_id: es
    product: ES
    template: config/templates/gc-default.yaml
    mode: live
    delivery:
      chat_id: "0"
      threads: { briefs: 0, signals: 0 }
    features: { options: true, news: broadcast }
"""

_ES_OBSERVE = """\
meta: { id: es }
instances:
  - instance_id: es
    product: ES
    template: config/templates/gc-default.yaml
    mode: observe
    delivery:
      chat_id: "0"
      tag_messages: true
      threads: { briefs: 0, signals: 0, news: 0 }
    features: { options: true, news: broadcast, cross_context: [NQ] }
"""


# ── GC parity profile ─────────────────────────────────────────────────────────


def test_gc_profile_single_instance_and_shape():
    prof = load_profile(_GC_PROFILE)
    assert len(prof.instances) == 1
    inst = prof.instance
    assert inst.product == "GC"
    assert inst.mode == "live"
    assert inst.template == "config/templates/gc-default.yaml"
    assert inst.delivery.chat_id == "-1004419477368"
    assert inst.delivery.tag_messages is True
    assert inst.delivery.threads == {
        "briefs": 12,
        "signals": 14,
        "news": 6,
        "monitoring": 1,
        "monitoring_critical": 24088,
    }
    assert inst.features.options is True
    assert inst.features.news == "broadcast"
    assert inst.features.emission_decision == "enforce"
    assert inst.features.archetype_construction == "shadow"


# ── GAP-1 guard (3 required cases) ────────────────────────────────────────────


def test_guard_gc_shaped_live_loads():
    """GC-shaped live profile with the slim topic map loads."""
    prof = load_profile(_GC_PROFILE)
    assert prof.instance.mode == "live"


def test_guard_es_draft_shaped_live_errors(tmp_path):
    """A live instance with chat_id "0" fails the GAP-1 guard."""
    with pytest.raises(ProfileError, match="mode: live but delivery.chat_id"):
        load_profile(_write(tmp_path, _ES_LIVE))


def test_guard_es_draft_shaped_observe_loads(tmp_path):
    """The same chat_id "0" shape under mode: observe loads fine."""
    prof = load_profile(_write(tmp_path, _ES_OBSERVE))
    assert prof.instance.mode == "observe"
    assert prof.instance.delivery.chat_id == "0"


def test_guard_live_int_zero_chat_id_errors(tmp_path):
    """A YAML int 0 chat_id (not just "0") also trips the guard when live."""
    body = _ES_LIVE.replace('chat_id: "0"', "chat_id: 0")
    with pytest.raises(ProfileError, match="mode: live but delivery.chat_id"):
        load_profile(_write(tmp_path, body))


# ── Δ4 — BOOKSMART_PROFILE required ───────────────────────────────────────────


def test_unset_profile_env_raises_documented_error(monkeypatch):
    monkeypatch.delenv("BOOKSMART_PROFILE", raising=False)
    with pytest.raises(ProfileError) as exc:
        load_profile_from_env()
    msg = str(exc.value)
    assert "BOOKSMART_PROFILE is not set" in msg
    assert "config/profiles/gc.yaml" in msg
    assert str(PROFILES_DIR) in msg


def test_set_profile_env_loads(monkeypatch):
    monkeypatch.setenv("BOOKSMART_PROFILE", "config/profiles/gc.yaml")
    prof = load_profile_from_env()
    assert prof.instance.product == "GC"


# ── Loader validation ─────────────────────────────────────────────────────────


def test_two_instances_rejected(tmp_path):
    body = (
        "meta: { id: x }\ninstances:\n"
        '  - { instance_id: a, product: GC, template: t, mode: observe, '
        'delivery: { chat_id: "0", threads: {} } }\n'
        '  - { instance_id: b, product: GC, template: t, mode: observe, '
        'delivery: { chat_id: "0", threads: {} } }\n'
    )
    with pytest.raises(ProfileError, match="exactly\\s+one instance"):
        load_profile(_write(tmp_path, body))


def test_news_bare_off_boolean_rejected(tmp_path):
    body = (
        "meta: { id: x }\ninstances:\n"
        "  - { instance_id: a, product: NQ, template: t, mode: observe, "
        'delivery: { chat_id: "0", threads: {} }, features: { news: off } }\n'
    )
    with pytest.raises(ProfileError, match="features.news must be one of"):
        load_profile(_write(tmp_path, body))


def test_news_quoted_off_ok_and_invalid_rejected(tmp_path):
    ok = (
        "meta: { id: x }\ninstances:\n"
        "  - { instance_id: a, product: NQ, template: t, mode: observe, "
        'delivery: { chat_id: "0", threads: {} }, features: { news: "off" } }\n'
    )
    assert load_profile(_write(tmp_path, ok)).instance.features.news == "off"

    bad = ok.replace('news: "off"', 'news: "sometimes"')
    with pytest.raises(ProfileError, match="features.news must be one of"):
        load_profile(_write(tmp_path, bad))


def test_unknown_thread_category_rejected(tmp_path):
    body = (
        "meta: { id: x }\ninstances:\n"
        "  - { instance_id: a, product: GC, template: t, mode: observe, "
        'delivery: { chat_id: "0", threads: { bogus: 1 } } }\n'
    )
    with pytest.raises(ProfileError, match="unknown delivery thread"):
        load_profile(_write(tmp_path, body))


def test_unknown_feature_key_rejected(tmp_path):
    body = (
        "meta: { id: x }\ninstances:\n"
        "  - { instance_id: a, product: GC, template: t, mode: observe, "
        'delivery: { chat_id: "0", threads: {} }, features: { bogus: true } }\n'
    )
    with pytest.raises(ProfileError, match="unknown key.*features"):
        load_profile(_write(tmp_path, body))


# ── Delivery whitelist + env-override scope ───────────────────────────────────


def test_resolve_delivery_slim_whitelist_suppresses_omitted(monkeypatch):
    _scrub_env(monkeypatch)
    inst = load_profile(_GC_PROFILE).instance
    resolved = resolve_delivery_threads(inst.delivery)
    assert set(resolved) == set(DELIVERY_CATEGORIES)
    assert {
        category: resolved[category]
        for category in inst.delivery.threads
    } == inst.delivery.threads
    assert all(
        resolved[category] is None
        for category in DELIVERY_CATEGORIES
        if category not in inst.delivery.threads
    )


def test_env_override_only_whitelisted_category(monkeypatch, tmp_path):
    """Env overrides a whitelist-present category; it can never resurrect an
    absent (suppressed → None) category."""
    _scrub_env(monkeypatch)
    body = (
        "meta: { id: x }\ninstances:\n"
        "  - { instance_id: es, product: ES, template: t, mode: observe, "
        'delivery: { chat_id: "0", threads: { briefs: 5 } } }\n'
    )
    inst = load_profile(_write(tmp_path, body)).instance
    monkeypatch.setenv("TELEGRAM_BRIEFS_THREAD_ID", "77")
    monkeypatch.setenv("TELEGRAM_SIGNALS_THREAD_ID", "88")  # signals not whitelisted
    resolved = resolve_delivery_threads(inst.delivery)
    assert resolved["briefs"] == 77          # whitelisted → env wins
    assert resolved["signals"] is None       # absent → suppressed, env cannot resurrect


def test_env_override_honors_alias(monkeypatch, tmp_path):
    _scrub_env(monkeypatch)
    body = (
        "meta: { id: x }\ninstances:\n"
        "  - { instance_id: gc, product: GC, template: t, mode: observe, "
        'delivery: { chat_id: "0", threads: { svi: 5 } } }\n'
    )
    inst = load_profile(_write(tmp_path, body)).instance
    monkeypatch.setenv("TELEGRAM_VPIN_THREAD_ID", "555")  # svi legacy alias
    resolved = resolve_delivery_threads(inst.delivery)
    assert resolved["svi"] == 555


# ── Golden equality: gc profile (→ template) ≡ WP0 fixture ─────────────────────


def test_profile_template_factories_byte_equal_fixture(monkeypatch, tmp_path):
    """Resolving the GC profile → its selected template → the merge factories is
    byte-equal to the WP0 golden fixture (no config drift via the profile)."""
    from booksmart.config import (
        load_absorption_config,
        load_concentration_config,
        load_flow_absorption_config,
        load_heatmap_config,
        load_large_trade_config,
        load_svi_config,
        load_volume_profile_config,
    )
    from booksmart.products.templates import load_template

    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)
    fixture = json.loads(_FIXTURE.read_text(encoding="utf-8"))

    inst = load_profile(_GC_PROFILE).instance
    tmpl = load_template(resolve_path(inst.template))

    # (profile+template) ≡ fixture
    assert _norm(load_large_trade_config(tmpl)) == fixture["load_large_trade_config"]
    assert _norm(load_heatmap_config(tmpl)) == fixture["load_heatmap_config"]
    assert _norm(load_absorption_config(tmpl)) == fixture["load_absorption_config"]
    assert _norm(load_svi_config(tmpl)) == fixture["load_svi_config"]
    assert _norm(load_volume_profile_config(tmpl)) == fixture["load_volume_profile_config"]
    assert _norm(load_flow_absorption_config(tmpl)) == fixture["flow_absorption_config_bare"]
    conc = load_concentration_config(tmpl, price_anchor="last", close_on_opposite=False)
    assert _norm(conc) == fixture["concentration_config_tracker_site_1"]

    # (profile, no template = dataclass defaults) ≡ fixture — transitive equality.
    assert _norm(load_large_trade_config()) == fixture["load_large_trade_config"]
    assert _norm(load_heatmap_config()) == fixture["load_heatmap_config"]


def test_profile_delivery_map_is_slim_launch_topology(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)
    inst = load_profile(_GC_PROFILE).instance
    assert inst.delivery.chat_id == "-1004419477368"
    assert inst.delivery.threads == {
        "briefs": 12,
        "signals": 14,
        "news": 6,
        "monitoring": 1,
        "monitoring_critical": 24088,
    }


# ── Recorder capture-subject scoping (byte-identical for GC/COMEX) ────────────


def test_recorder_scopes_tick_subjects_by_exchange():
    from booksmart.recorder.capture import CaptureRecorder

    scoped = CaptureRecorder(batch_writer=None, nats_url="x", instrument_exchange="COMEX")
    assert scoped._tick_subject("trade") == "rithmic.trade.*.COMEX"
    assert scoped._tick_subject("bbo") == "rithmic.bbo.*.COMEX"
    assert scoped._tick_subject("mbp") == "rithmic.mbp.*.COMEX"

    wildcard = CaptureRecorder(batch_writer=None, nats_url="x")
    assert wildcard._tick_subject("trade") == "rithmic.trade.>"


# ── Bot choke-point suppression (observe + whitelist) ─────────────────────────


async def test_bot_observe_mode_suppresses_sends():
    from unittest.mock import AsyncMock

    from booksmart.telegram.bot import BookSmartBot

    bot = BookSmartBot(token="t", group_id="-100", mode="observe", signals_thread_id=4)
    bot._bot = AsyncMock()
    assert await bot._send_to_topic(4, "hi") is False
    bot._bot.send_message.assert_not_awaited()


async def test_bot_none_thread_is_suppressed():
    from unittest.mock import AsyncMock

    from booksmart.telegram.bot import BookSmartBot

    bot = BookSmartBot(token="t", group_id="-100", mode="live", signals_thread_id=None)
    bot._bot = AsyncMock()
    assert await bot._send_to_topic(bot.signals_thread_id, "hi") is False
    bot._bot.send_message.assert_not_awaited()


# ── ES/NQ delivery: live mode, so the regime advisories reach Signals ─────────

_ES_PROFILE = _REPO_ROOT / "config" / "profiles" / "es-draft.yaml"
_NQ_PROFILE = _REPO_ROOT / "config" / "profiles" / "nq-draft.yaml"

# The map GC already runs. ES and NQ match it exactly, modulo their own topic
# ids, so the three products differ in routing only by which topics they own.
_DELIVERED = ("briefs", "signals", "news", "monitoring", "monitoring_critical")

# Every other canonical category. Listed rather than derived, so whitelisting
# one silently is a failing test rather than a silently widened profile.
_STILL_SUPPRESSED = (
    "svi",
    "delta",
    "liquidity",
    "hedging",
    "key_levels",
    "absorption",
    "uoa",
    "large_trades",
    "liquidity_marker",
    "hedging_0dte",
    "signals_staging",
)


def test_the_two_lists_cover_every_canonical_category():
    """The lists above are hand-written, so a new category joins neither by
    default and is asserted by nothing. That is how ``monitoring_critical``
    shipped unwhitelisted and left topic 24088 dark: every test below iterates
    a tuple it was missing from.
    """
    assert set(_DELIVERED) | set(_STILL_SUPPRESSED) == set(DELIVERY_CATEGORIES)


@pytest.mark.parametrize(
    ("profile_path", "product", "signals_thread", "briefs_thread"),
    [(_ES_PROFILE, "ES", 4, 2), (_NQ_PROFILE, "NQ", 10, 8)],
)
def test_es_nq_send_regime_advisories_to_signals_thread(
    monkeypatch, profile_path, product, signals_thread, briefs_thread
):
    """ES/NQ send at all, so REGIME WATCH, TREND CONFIRMED and VOL EXPANDED land.

    Those three advisories are built by ``format_regime_watch_advisory`` and
    handed to ``broadcast_signal_advisory``, which addresses ``signals`` - a
    category both profiles already whitelisted. So the only thing that ever
    suppressed them was ``mode: observe``, which drops every send that is not
    marked ``allow_in_observe`` at ``bot.py:328``. Only the three brief
    broadcasters carry that mark, which is why briefs arrived and these did not.

    The suppressed list is asserted too: it is what separates this fix from
    lifting the whitelist, which would have delivered the same three messages
    and roughly 590 a day of other traffic nobody asked for.
    """
    _scrub_env(monkeypatch)
    inst = load_profile(profile_path).instance
    assert inst.product == product
    assert inst.mode == "live", "observe drops every non-brief send at the choke point"

    resolved = resolve_delivery_threads(inst.delivery)
    assert resolved["signals"] == signals_thread, (
        f"{product} advisories address signals_thread_id; it resolves to "
        f"{resolved['signals']!r}, so the send is dropped for want of a thread"
    )
    assert resolved["briefs"] == briefs_thread
    assert all(resolved[c] is not None for c in _DELIVERED)
    for category in _STILL_SUPPRESSED:
        assert resolved[category] is None, (
            f"{product} {category} is outside the 2026-07-17 topology; it must "
            "stay suppressed rather than share the Signals topic"
        )
    assert resolved["news"] == 6
    assert resolved["monitoring"] == 1
    assert resolved["monitoring_critical"] == 24088, (
        f"{product} CRITICALs fall back to the monitoring topic while this is "
        f"None; it resolves to {resolved['monitoring_critical']!r}"
    )
