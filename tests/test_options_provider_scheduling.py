"""Tests for the options provider default, the pipeline throttle, and model renames.

Covers:
1. Default provider → RITHMIC (config.py + factory.py)
2. 30-minute pipeline throttle in OptionsEngine.run_stream()
3. AISignalModel → SignalModel rename (models.py + types.py)
4. PsychologyLogModel removal
5. SignalGenerated comment update
"""

import importlib.util
import logging
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

from booksmart.config import OptionsProvider, load_options_config
from booksmart.core.event_bus import EventBus
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType

# ── Helpers ──────────────────────────────────────────────────────────────────

CONFIG_ENV_VARS = [
    "OPTIONS_PROVIDER",
    "OIC_EMAIL",
    "OPTIONS_OIC_EMAIL",
    "OIC_PASSWORD",
    "OPTIONS_OIC_PASSWORD",
    "OIC_BEARER_TOKEN",
    "OPTIONS_BEARER_TOKEN",
    "IVOL_BEARER_TOKEN",
    "RITHMIC_USER",
    "RITHMIC_PASSWORD",
]


def _clear_env(monkeypatch):
    for var in CONFIG_ENV_VARS:
        monkeypatch.delenv(var, raising=False)


def _make_chain(provider: str = "rithmic") -> OptionsChainSnapshot:
    """Create a minimal valid OptionsChainSnapshot for testing."""
    now = datetime.now(timezone.utc)
    quote = OptionQuote(
        symbol="OGJ6C3000",
        underlying="GC",
        strike=3000.0,
        expiration=datetime(2026, 6, 25, tzinfo=timezone.utc),
        option_type=OptionType.CALL,
        bid=50.0,
        ask=51.0,
        volume=100,
        open_interest=500,
        timestamp=now,
        delta=0.5,
        gamma=0.01,
        iv=0.25,
    )
    return OptionsChainSnapshot(
        underlying="GC",
        spot_price=3000.0,
        quotes=[quote],
        timestamp=now,
        provider=provider,
    )


def _make_streaming_feed():
    """Create a mock streaming feed."""
    feed = MagicMock()
    feed.is_streaming.return_value = True
    feed.provides_greeks.return_value = True
    return feed


def _make_polling_feed():
    """Create a mock non-streaming (OIC) feed."""
    feed = MagicMock()
    feed.is_streaming.return_value = False
    feed.provides_greeks.return_value = True
    return feed


# ── 0. Boot compatibility guard (D217) ───────────────────────────────────────


class TestArmCompatibilityGuard:
    """`_resolve_options_provider` is the boot guard that decides which
    OPTIONS_PROVIDER values a product's options arm will accept.

    Until 2026-08-13 the rithmic arm accepted ``"oic"``, which meant GC (whose
    arm IS rithmic) could be pointed at the retired iVolatility feed by one env
    line, against credentials that were still live in `.env.prod`. That made
    GC's options analytics run off a GLD ETF proxy. OIC is removed, so the arm
    must now REJECT it rather than resolve it.
    """

    def test_rithmic_arm_rejects_oic(self):
        from booksmart.main import _resolve_options_provider

        with pytest.raises(ValueError, match="incompatible with the active"):
            _resolve_options_provider("rithmic", "oic", "GC")

    def test_cboe_arm_rejects_oic(self):
        from booksmart.main import _resolve_options_provider

        with pytest.raises(ValueError, match="incompatible with the active"):
            _resolve_options_provider("cboe", "oic", "NQ")

    def test_rithmic_arm_still_accepts_rithmic(self):
        from booksmart.main import _resolve_options_provider

        assert _resolve_options_provider("rithmic", "rithmic", "GC") == "rithmic"

    def test_cboe_arm_still_accepts_cboe(self):
        from booksmart.main import _resolve_options_provider

        assert _resolve_options_provider("cboe", "cboe", "ES") == "cboe"

    def test_unset_env_falls_back_to_the_arm(self):
        from booksmart.main import _resolve_options_provider

        assert _resolve_options_provider("cboe", "", "ES") == "cboe"
        assert _resolve_options_provider("rithmic", "", "GC") == "rithmic"

    def test_cross_arm_value_is_still_rejected(self):
        """The guard's original purpose must survive the OIC removal."""
        from booksmart.main import _resolve_options_provider

        with pytest.raises(ValueError, match="incompatible with the active"):
            _resolve_options_provider("cboe", "rithmic", "NQ")


# ── 1. Default Provider Tests ────────────────────────────────────────────────


class TestDefaultProviderRithmic:
    def test_options_config_defaults_to_rithmic(self, monkeypatch):
        """OPTIONS_PROVIDER defaults to 'rithmic' when not set."""
        _clear_env(monkeypatch)
        config = load_options_config()
        assert config.provider == OptionsProvider.RITHMIC

    def test_options_config_explicit_oic_still_works(self, monkeypatch):
        """OPTIONS_PROVIDER=oic still selects OIC."""
        _clear_env(monkeypatch)
        monkeypatch.setenv("OPTIONS_PROVIDER", "oic")
        config = load_options_config()
        assert config.provider == OptionsProvider.OIC

    def test_options_config_explicit_rithmic(self, monkeypatch):
        """OPTIONS_PROVIDER=rithmic explicitly selects Rithmic."""
        _clear_env(monkeypatch)
        monkeypatch.setenv("OPTIONS_PROVIDER", "rithmic")
        config = load_options_config()
        assert config.provider == OptionsProvider.RITHMIC


@pytest.mark.skipif(
    not importlib.util.find_spec("msgpack"),
    reason="msgpack not installed (NATS deps optional locally)",
)
class TestFactoryDefaultFallback:
    def test_factory_defaults_to_rithmic_when_no_env(self, monkeypatch):
        """Factory falls back to 'rithmic' when OPTIONS_PROVIDER is not set."""
        _clear_env(monkeypatch)
        monkeypatch.setenv("RITHMIC_USER", "test@test.com")
        monkeypatch.setenv("RITHMIC_PASSWORD", "testpass")

        from booksmart.options.feeds.factory import create_options_feed

        feed = create_options_feed(config=load_options_config())
        assert feed is not None

    def test_factory_explicit_oic_creates_oic_feed(self, monkeypatch):
        """Factory with provider='oic' creates OIC feed when credentials exist."""
        _clear_env(monkeypatch)
        monkeypatch.setenv("OIC_BEARER_TOKEN", "test-token")

        from booksmart.options.feeds.factory import create_options_feed

        feed = create_options_feed(provider="oic", config=load_options_config())
        from booksmart.options.feeds.oic_feed import OICOptionsFeed

        assert isinstance(feed, OICOptionsFeed)

    def test_factory_fallback_string_is_rithmic(self, monkeypatch):
        """Verify the fallback string in the factory is 'rithmic'."""
        import inspect

        import booksmart.options.feeds.factory as factory_mod

        source = inspect.getsource(factory_mod.create_options_feed)
        assert 'or "rithmic"' in source


# ── 2. Pipeline Throttle Tests ───────────────────────────────────────────────


class TestPipelineThrottle:
    def test_engine_has_throttle_constants(self):
        """OptionsEngine defines correct throttle intervals."""
        assert OptionsEngine.PIPELINE_INTERVAL_SEC == 30 * 60

    def test_engine_init_has_throttle_state(self):
        """OptionsEngine.__init__ initialises throttle timestamps to None."""
        engine = OptionsEngine()
        assert engine._last_pipeline_run is None

    def test_pipeline_due_first_run(self):
        """Pipeline is due on the very first iteration (no previous run)."""
        engine = OptionsEngine()
        now = datetime.now(timezone.utc)
        assert engine._pipeline_due(now) is True

    def test_pipeline_due_after_30_minutes(self):
        """Pipeline is due after 30 minutes have elapsed."""
        engine = OptionsEngine()
        engine._last_pipeline_run = datetime.now(timezone.utc) - timedelta(minutes=31)
        now = datetime.now(timezone.utc)
        assert engine._pipeline_due(now) is True

    def test_pipeline_not_due_within_30_minutes(self):
        """Pipeline is NOT due when <30 minutes have elapsed."""
        engine = OptionsEngine()
        engine._last_pipeline_run = datetime.now(timezone.utc) - timedelta(minutes=10)
        now = datetime.now(timezone.utc)
        assert engine._pipeline_due(now) is False

    @pytest.mark.asyncio
    async def test_run_stream_runs_pipeline_on_first_snapshot(self):
        """First snapshot from stream triggers full pipeline."""
        chain = _make_chain()
        feed = _make_streaming_feed()

        async def _single_chain():
            yield chain

        feed.stream.return_value = _single_chain()

        engine = OptionsEngine(feed=feed, config=OptionsEngineConfig(symbol="GC"))
        # Patch the heavy methods
        engine._calculate_from_chain = MagicMock(return_value={"total_gex": 1.0})
        engine._compute_hedging_pressure = MagicMock(
            return_value={
                "score": 0.5,
                "direction": "BULLISH",
                "regime": "MOMENTUM",
                "regime_intensity": 0.8,
                "call_wall_strike": 3100.0,
                "put_wall_strike": 2900.0,
                "narrative": "test",
            }
        )

        await engine.run_stream()

        # The top-level "all" snapshot is computed from the full chain; the
        # expiry-filter buckets then re-run _calculate_from_chain per non-empty
        # bucket (here monthly + all for a single monthly quote), so a single
        # pipeline pass calls it more than once. The pipeline threads the
        # reference instant through as a second positional/keyword arg, and the
        # worker-thread offload hands the pipeline a shallow-copied chain
        # snapshot, so match the first positional argument by VALUE.
        assert any(
            call.args and call.args[0] == chain
            for call in engine._calculate_from_chain.call_args_list
        )
        assert engine._compute_hedging_pressure.called
        assert engine._last_pipeline_run is not None

    @pytest.mark.asyncio
    async def test_run_stream_throttles_second_snapshot(self):
        """Second snapshot arriving within 30 min does NOT trigger full pipeline."""
        chain1 = _make_chain()
        chain2 = _make_chain()
        feed = _make_streaming_feed()

        async def _two_chains():
            yield chain1
            yield chain2

        feed.stream.return_value = _two_chains()

        engine = OptionsEngine(feed=feed, config=OptionsEngineConfig(symbol="GC"))

        # Populate the enriched-quote stash the buckets now reuse (P9.17
        # single-enrichment): without it the reused chain would be empty.
        def _fake_calc(chain, now=None, **kwargs):
            engine._last_calc_quotes = list(chain.quotes)
            engine._last_calc_deltas = {
                q.symbol: q.delta for q in chain.quotes if q.delta is not None
            }
            return {"total_gex": 1.0}

        engine._calculate_from_chain = MagicMock(side_effect=_fake_calc)
        engine._compute_hedging_pressure = MagicMock(
            return_value={
                "score": 0.5,
                "direction": "NEUTRAL",
                "regime": "MEAN_REVERSION",
            }
        )

        await engine.run_stream()

        # Pipeline runs only on the first snapshot. Each run computes the
        # top-level "all" snapshot plus one _calculate_from_chain per non-empty
        # expiry bucket (monthly + all for a single monthly quote) = 3 calls; a
        # second pipeline run would double that, so 3 proves the throttle held.
        assert engine._calculate_from_chain.call_count == 3
        # But latest_chain is updated to the second snapshot
        assert engine._latest_chain is chain2

    @pytest.mark.asyncio
    async def test_run_stream_updates_latest_chain_even_when_throttled(self):
        """_latest_chain is always updated even when pipeline is throttled."""
        chains = [_make_chain() for _ in range(3)]
        feed = _make_streaming_feed()

        async def _multi_chains():
            for c in chains:
                yield c

        feed.stream.return_value = _multi_chains()

        engine = OptionsEngine(feed=feed, config=OptionsEngineConfig(symbol="GC"))
        engine._calculate_from_chain = MagicMock(return_value={"total_gex": 0.0})
        engine._compute_hedging_pressure = MagicMock(
            return_value={
                "score": 0.0,
                "direction": "NEUTRAL",
                "regime": "MEAN_REVERSION",
            }
        )

        await engine.run_stream()

        assert engine._latest_chain is chains[-1]

    @pytest.mark.asyncio
    async def test_run_stream_emits_hedging_pressure_only_on_pipeline(self):
        """HedgingPressureUpdate is emitted only during full pipeline runs."""
        chain1 = _make_chain()
        chain2 = _make_chain()
        feed = _make_streaming_feed()
        event_bus = EventBus()
        published_events = []
        original_publish = event_bus.publish

        async def _capture(event):
            published_events.append(event)
            await original_publish(event)

        event_bus.publish = _capture

        async def _two_chains():
            yield chain1
            yield chain2

        feed.stream.return_value = _two_chains()

        engine = OptionsEngine(
            feed=feed,
            config=OptionsEngineConfig(symbol="GC"),
            event_bus=event_bus,
        )
        engine._calculate_from_chain = MagicMock(return_value={"total_gex": 1.0})
        engine._compute_hedging_pressure = MagicMock(
            return_value={
                "score": 0.5,
                "direction": "BULLISH",
                "regime": "MOMENTUM",
                "regime_intensity": 0.8,
                "call_wall_strike": 3100.0,
                "put_wall_strike": 2900.0,
                "narrative": "test",
            }
        )

        await engine.run_stream()

        from booksmart.core.types import HedgingPressureUpdate

        hp_events = [e for e in published_events if isinstance(e, HedgingPressureUpdate)]
        # Only 1 HP event (from the first/pipeline snapshot)
        assert len(hp_events) == 1

    @pytest.mark.asyncio
    async def test_run_stream_skips_non_streaming_feed(self):
        """run_stream returns immediately for non-streaming feeds."""
        feed = _make_polling_feed()
        engine = OptionsEngine(feed=feed)
        await engine.run_stream()
        feed.stream.assert_not_called()

    @pytest.mark.asyncio
    async def test_run_stream_logs_pipeline_timing_split(self, caplog):
        """Every pipeline run logs options.pipeline_timing with all stage fields."""
        chain = _make_chain()
        feed = _make_streaming_feed()

        async def _single_chain():
            yield chain

        feed.stream.return_value = _single_chain()

        repository = MagicMock()
        repository.insert_snapshot_with_strikes = AsyncMock(return_value=1)

        engine = OptionsEngine(
            feed=feed,
            config=OptionsEngineConfig(symbol="GC"),
            repository=repository,
        )
        engine._calculate_from_chain = MagicMock(return_value={"total_gex": 1.0})
        engine._compute_hedging_pressure = MagicMock(
            return_value={
                "score": 0.5,
                "direction": "BULLISH",
                "regime": "MOMENTUM",
            }
        )

        with caplog.at_level(logging.INFO, logger="booksmart.options.engine"):
            await engine.run_stream()

        timing_lines = [m for m in caplog.messages if m.startswith("options.pipeline_timing:")]
        assert len(timing_lines) == 1
        line = timing_lines[0]
        for field in (
            "gex_ms=",
            "hedging_ms=",
            "buckets_ms=",
            "total_ms=",
            "strikes=1",
        ):
            assert field in line
        repository.insert_snapshot_with_strikes.assert_awaited_once()


# Section 3 was "Killzone-Aware UOA": a single test pinning that
# OptionsEngine.__init__ accepts a killzone_scheduler. The engine takes no
# scheduler of any kind now (engine.py:54) and nothing in the options package
# is time-aware, so the injection point has no successor to retarget onto.


# ── 3. SQLAlchemy Model Rename Tests ────────────────────────────────────────


class TestSignalModelRename:
    def test_ai_signal_model_no_longer_exists(self):
        """AISignalModel has been removed from core.models."""
        import booksmart.core.models as models_mod

        assert not hasattr(models_mod, "AISignalModel")

    def test_signal_model_dataclass_in_types(self):
        """types.SignalModel dataclass exists and has correct fields."""
        import dataclasses

        from booksmart.core.types import SignalModel

        field_names = {f.name for f in dataclasses.fields(SignalModel)}
        expected = {
            "signal_id",
            "instrument",
            "signal_type",
            "timestamp",
            "entry_price",
            "targets",
            "stop_loss",
            "status",
            "bias_reasoning",
            "ai_provider",
            "ai_model",
        }
        assert field_names == expected

    def test_ai_signal_model_dataclass_no_longer_exists(self):
        """types.AISignalModel dataclass has been removed."""
        import booksmart.core.types as types_mod

        assert not hasattr(types_mod, "AISignalModel")


# ── 4. PsychologyLogModel Removal ───────────────────────────────────────────


class TestPsychologyRemoval:
    def test_psychology_log_model_removed(self):
        """PsychologyLogModel no longer exists in core.models."""
        import booksmart.core.models as models_mod

        assert not hasattr(models_mod, "PsychologyLogModel")


# ── 5. SignalGenerated Comment Update ────────────────────────────────────────


class TestSignalGeneratedComment:
    def test_full_signal_field_docstring_says_signal_model(self):
        """SignalGenerated.full_signal comment references SignalModel, not AISignalModel."""
        import inspect

        from booksmart.core.types import SignalGenerated

        source = inspect.getsource(SignalGenerated)
        assert "SignalModel" in source
        assert "AISignalModel" not in source
