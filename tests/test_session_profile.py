"""WP3 — SessionProfile loader, GAP-1 guard, and GC delivery byte-parity.

Proven here:

1. **Loader + schema:** ``config/profiles/gc.yaml`` parses to a single-instance
   ``SessionProfile`` (v1 enforces exactly one); the 15-thread whitelist, chat id,
   mode, and features are correct; unknown keys / a two-instance list / a bare-off
   news boolean are hard errors.
2. **GAP-1 live-delivery guard:** a ``mode: live`` instance whose ``chat_id`` is
   unset/empty/``"0"``/``0`` errors; the same shape under ``mode: observe`` loads;
   the GC parity profile (live, real chat id, zero-valued THREAD ids) loads —
   proving zero-valued thread ids stay legal.
3. **Δ4:** ``BOOKSMART_PROFILE`` unset → a loud error naming the var + profiles dir.
4. **Golden equality gate:** resolving the GC profile and loading its selected
   template yields merge-factory configs byte-equal to the WP0 fixture (i.e. the
   profile indirection introduces no config drift), and the profile delivery map
   equals today's ``TelegramConfig`` thread ids (delivery byte-parity).
5. **Whitelist env-override scope + suppression** (loader + bot choke point).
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
    "TELEGRAM_", "RITHMIC_", "OPTIONS_", "OIC_", "IVOL_", "BOOKSMART_",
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
    assert inst.delivery.chat_id == "-1003872663727"
    assert len(inst.delivery.threads) == 15
    assert "buysell" not in inst.delivery.threads
    # Zero-valued THREAD ids are legal on a live profile.
    assert inst.delivery.threads["hedging_0dte"] == 0
    assert inst.delivery.threads["signals_staging"] == 0
    assert inst.features.options is True
    assert inst.features.news == "broadcast"


# ── GAP-1 guard (3 required cases) ────────────────────────────────────────────


def test_guard_gc_shaped_live_loads():
    """GC-shaped live profile (real chat id, zero-valued thread ids) loads."""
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


def test_resolve_delivery_full_whitelist_matches_profile(monkeypatch):
    _scrub_env(monkeypatch)
    inst = load_profile(_GC_PROFILE).instance
    resolved = resolve_delivery_threads(inst.delivery)
    assert set(resolved) == set(DELIVERY_CATEGORIES)
    assert all(v is not None for v in resolved.values())
    assert all(resolved[c] == inst.delivery.threads[c] for c in DELIVERY_CATEGORIES)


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


def test_env_override_honors_alias(monkeypatch):
    _scrub_env(monkeypatch)
    inst = load_profile(_GC_PROFILE).instance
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


def test_profile_delivery_map_matches_telegram_config_defaults(monkeypatch, tmp_path):
    """The GC profile's 15 thread ids + chat id equal today's TelegramConfig
    defaults — GC Telegram delivery is byte-identical under the profile."""
    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)
    from booksmart.config import TelegramConfig

    tg = TelegramConfig()
    inst = load_profile(_GC_PROFILE).instance
    assert inst.delivery.chat_id == tg.group_id
    threads = inst.delivery.threads
    assert threads["liquidity"] == tg.liquidity_thread_id
    assert threads["key_levels"] == tg.key_levels_thread_id
    assert threads["svi"] == tg.svi_thread_id
    assert threads["signals"] == tg.signals_thread_id
    assert threads["delta"] == tg.delta_thread_id
    assert threads["liquidity_marker"] == tg.liquidity_marker_thread_id
    assert threads["hedging"] == tg.hedging_thread_id
    assert threads["hedging_0dte"] == tg.hedging_0dte_thread_id
    assert threads["signals_staging"] == tg.signals_staging_thread_id
    assert threads["large_trades"] == tg.large_trades_thread_id
    assert threads["absorption"] == tg.absorption_thread_id
    assert threads["monitoring"] == tg.monitoring_thread_id
    assert threads["uoa"] == tg.uoa_thread_id
    assert threads["briefs"] == tg.briefs_thread_id
    assert threads["news"] == tg.news_thread_id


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
