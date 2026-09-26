"""Tests for expiry-filter bucket analytics (Phase 3 of the weekly-options sprint).

Covers ``OptionsEngine._bucket_dte`` / ``_compute_buckets`` and the
``bucket_metrics`` SQLite persistence path, including the guarded ALTER that
backfills the column on a pre-existing database file. All DTE math injects an
explicit ``now`` so the suite never depends on the real current date.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
from booksmart.websocket.serializers import serialize_options_ladder

# Fixed reference instant: noon on the synthetic 0DTE expiry day.
NOW = datetime(2026, 6, 4, 12, 0, tzinfo=timezone.utc)


class _GreeksFeed:
    """Minimal feed stub: declares provider greeks so engine math uses the
    explicit per-quote gamma as-is (no client-side enrichment), keeping the
    bucket arithmetic fully deterministic."""

    def provides_greeks(self) -> bool:
        return True


def _quote(
    symbol: str,
    strike: float,
    expiration: datetime,
    option_type: OptionType,
    *,
    is_weekly: bool,
    gamma: float = 0.01,
    volume: int = 100,
    open_interest: int = 200,
) -> OptionQuote:
    return OptionQuote(
        symbol=symbol,
        underlying="GCQ6",
        strike=strike,
        expiration=expiration,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=volume,
        open_interest=open_interest,
        timestamp=NOW,
        gamma=gamma,
        is_weekly=is_weekly,
    )


def _mixed_chain() -> OptionsChainSnapshot:
    """Chain spanning 0DTE/1DTE weeklies plus a far-dated monthly.

    - 0DTE weekly (expires NOW's date): one call + one put
    - 1DTE weekly (expires NOW + 1 day): one call
    - monthly (expires NOW + 21 days): one call
    """
    exp_0dte = datetime(2026, 6, 4, 18, 0, tzinfo=timezone.utc)
    exp_1dte = datetime(2026, 6, 5, 18, 0, tzinfo=timezone.utc)
    exp_monthly = datetime(2026, 6, 25, 18, 0, tzinfo=timezone.utc)
    quotes = [
        _quote("G1RM6 C3300", 3300.0, exp_0dte, OptionType.CALL, is_weekly=True),
        _quote("G1RM6 P3200", 3200.0, exp_0dte, OptionType.PUT, is_weekly=True),
        _quote("G1WN6 C3350", 3350.0, exp_1dte, OptionType.CALL, is_weekly=True, gamma=0.02),
        _quote("OGM6 C3400", 3400.0, exp_monthly, OptionType.CALL, is_weekly=False, gamma=0.03),
    ]
    return OptionsChainSnapshot(
        underlying="GCQ6",
        spot_price=3300.0,
        quotes=quotes,
        timestamp=NOW,
        provider="rithmic",
    )


def _engine() -> OptionsEngine:
    return OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))


def _strip_timestamp(snapshot: dict) -> dict:
    """Drop the volatile ``timestamp`` (a fresh ``datetime.now`` ISO string set on
    every ``_calculate_from_chain`` call) so two computations compare equal."""
    return {k: v for k, v in snapshot.items() if k != "timestamp"}


# ── _bucket_dte (calendar-date semantics, injected now) ──────────────────────


def test_bucket_dte_evening_of_expiry_day_is_zero():
    engine = _engine()
    expiry = datetime(2026, 6, 4, 18, 30, tzinfo=timezone.utc)
    # Late-evening reference on the same calendar date must still read 0DTE.
    evening = datetime(2026, 6, 4, 23, 45, tzinfo=timezone.utc)
    assert engine._bucket_dte(expiry, evening) == 0


def test_bucket_dte_tomorrow_is_one():
    engine = _engine()
    expiry = datetime(2026, 6, 5, 0, 1, tzinfo=timezone.utc)
    assert engine._bucket_dte(expiry, NOW) == 1


def test_bucket_dte_expired_is_negative():
    engine = _engine()
    expiry = datetime(2026, 6, 3, 18, 0, tzinfo=timezone.utc)
    assert engine._bucket_dte(expiry, NOW) == -1


# ── all-bucket equality regression guard ─────────────────────────────────────


def test_all_bucket_equals_standalone_chain_result():
    """The "all" bucket must be byte-identical to running the existing stateless
    ``_calculate_from_chain`` + ``_compute_hedging_pressure`` over the full chain.

    Both calls MUST inject the same ``now=NOW`` reference instant: ``_calculate_from_chain``
    uses ``now`` for the DTE gate, which selects the per-DTE weight rule (volume-preferred
    for DTE<=1, OI-strict for DTE>=2). A stale default (``now=None`` falls back to the real
    wall-clock) would shift DTE buckets and change GEX — exactly the divergence this guard
    exists to catch. Injecting NOW keeps the two paths deterministic and comparable.
    """
    engine = _engine()
    chain = _mixed_chain()

    standalone_snapshot = engine._calculate_from_chain(chain, now=NOW)
    standalone_hedging = engine._compute_hedging_pressure(standalone_snapshot)

    buckets = engine._compute_buckets(chain, NOW)
    all_bucket = buckets["all"]

    assert _strip_timestamp(all_bucket["snapshot"]) == _strip_timestamp(standalone_snapshot)
    # Hedging carries no volatile timestamp — full dict equality.
    assert all_bucket["hedging"] == standalone_hedging
    assert all_bucket["quote_count"] == len(chain.quotes)


# ── 0dte subset math on a synthetic mixed chain ──────────────────────────────


def test_0dte_bucket_matches_subset_calculation():
    engine = _engine()
    chain = _mixed_chain()

    zero_dte_quotes = [q for q in chain.quotes if engine._bucket_dte(q.expiration, NOW) == 0]
    subset_chain = OptionsChainSnapshot(
        underlying=chain.underlying,
        spot_price=chain.spot_price,
        quotes=zero_dte_quotes,
        timestamp=chain.timestamp,
        provider=chain.provider,
    )
    expected_snapshot = engine._calculate_from_chain(subset_chain, now=NOW)

    buckets = engine._compute_buckets(chain, NOW)
    assert "0dte" in buckets
    assert buckets["0dte"]["quote_count"] == 2
    assert _strip_timestamp(buckets["0dte"]["snapshot"]) == _strip_timestamp(expected_snapshot)
    # The 0DTE subset is strictly smaller than "all", so its total GEX differs.
    assert buckets["0dte"]["snapshot"]["total_gex"] != buckets["all"]["snapshot"]["total_gex"]


def test_weekly_and_monthly_buckets_split_on_is_weekly():
    engine = _engine()
    chain = _mixed_chain()

    buckets = engine._compute_buckets(chain, NOW)
    # Three weekly quotes (two 0DTE + one 1DTE), one monthly.
    assert buckets["weekly"]["quote_count"] == 3
    assert buckets["monthly"]["quote_count"] == 1
    assert buckets["1dte"]["quote_count"] == 1



def test_empty_buckets_keys_absent():
    """A chain with only a far-dated monthly yields no 0dte/1dte/weekly keys."""
    engine = _engine()
    exp_monthly = datetime(2026, 6, 25, 18, 0, tzinfo=timezone.utc)
    chain = OptionsChainSnapshot(
        underlying="GCQ6",
        spot_price=3300.0,
        quotes=[_quote("OGM6 C3400", 3400.0, exp_monthly, OptionType.CALL, is_weekly=False)],
        timestamp=NOW,
        provider="rithmic",
    )

    buckets = engine._compute_buckets(chain, NOW)
    assert "0dte" not in buckets
    assert "1dte" not in buckets
    assert "weekly" not in buckets
    assert "monthly" in buckets
    assert "all" in buckets


# ── bucket_metrics persistence round-trip ────────────────────────────────────


async def test_bucket_metrics_roundtrip(bd_session):
    from booksmart.options.repository import OptionsRepository

    engine = _engine()
    chain = _mixed_chain()
    buckets = engine._compute_buckets(chain, NOW)

    repo = OptionsRepository()
    snapshot_data = {
        "symbol": "GC",
        "provider": "rithmic",
        "fetched_at": NOW,
        "total_gex": 1234.0,
        "zero_gamma": None,
        "call_wall_strike": 3300.0,
        "call_wall_gex": 50.0,
        "put_wall_strike": 3200.0,
        "put_wall_gex": 40.0,
        "pc_ratio": 1.0,
        "bucket_metrics": buckets,
    }
    await repo.insert_snapshot_with_strikes(
        snapshot_data=snapshot_data, quotes=chain.quotes, spot_price=chain.spot_price
    )

    recent = await repo.get_recent_snapshots("GC", limit=1)
    assert len(recent) == 1
    stored = recent[0]["bucket_metrics"]
    assert stored is not None
    assert set(stored) == set(buckets)
    assert stored["0dte"]["quote_count"] == 2
    assert stored["all"]["quote_count"] == len(chain.quotes)


async def test_bucket_metrics_none_when_absent(bd_session):
    from booksmart.options.repository import OptionsRepository

    repo = OptionsRepository()
    chain = _mixed_chain()
    # No bucket_metrics key in snapshot_data -> column persists as NULL.
    await repo.insert_snapshot_with_strikes(
        snapshot_data={
            "symbol": "GC",
            "provider": "rithmic",
            "fetched_at": NOW,
            "total_gex": 0.0,
        },
        quotes=chain.quotes,
        spot_price=chain.spot_price,
    )
    recent = await repo.get_recent_snapshots("GC", limit=1)
    assert recent[0]["bucket_metrics"] is None


# ── websocket/event contract untouched ───────────────────────────────────────


def test_hedging_pressure_serializer_has_no_buckets():
    """The buckets live only on the engine dict / SQLite — never on the
    HedgingPressureUpdate event, so the websocket serializer output is unchanged."""
    from booksmart.core.types import HedgingDirection, HedgingPressureUpdate, HedgingRegime
    from booksmart.websocket.serializers import serialize

    event = HedgingPressureUpdate(
        symbol="GCQ6",
        timestamp=NOW,
        score=0.5,
        direction=HedgingDirection.BULLISH,
        regime=HedgingRegime.MOMENTUM,
    )
    result = serialize(event)
    assert "buckets" not in result
    assert set(result) == {
        "eventType",
        "score",
        "direction",
        "regime",
        "regime_intensity",
        "call_wall_strike",
        "put_wall_strike",
        "narrative",
        "timestamp",
    }


# ── the "all" view is the top-level pass, not a second one (#68) ─────────────


def test_all_bucket_reuses_precomputed_snapshot():
    """Given the top-level snapshot, the "all" view must not recompute it.

    The ``all`` predicate is ``lambda q: True``, so on the live path it re-ran
    ``_calculate_from_chain`` over the same enriched quotes the top-level pass had
    just processed, including the zero-gamma profile. On ES that second pass was
    about 156s of the poll's measured 290s of bucket time, for a snapshot that is
    the one already in hand.

    Counting calls rather than timing them: the assertion is that ``all`` is absent
    from the recomputed set, which is the actual claim. The four other views ARE
    genuine subsets and must still be computed, so the count is pinned at both ends
    -- a change that skipped ``0dte`` to look faster fails here.
    """
    engine = _engine()
    chain = _mixed_chain()

    precomputed = engine._calculate_from_chain(chain, now=NOW)

    computed_for: list[int] = []
    real = engine._calculate_from_chain

    def _counting(subset_chain, now=None, **kwargs):
        computed_for.append(len(subset_chain.quotes))
        return real(subset_chain, now=now, **kwargs)

    engine._calculate_from_chain = _counting
    buckets = engine._compute_buckets(chain, NOW, all_snapshot=precomputed)

    # Four subsets recomputed (0dte, 1dte, weekly, monthly); the full-chain view is
    # not among them. Full-chain length appearing here is the duplicate returning.
    assert len(chain.quotes) not in computed_for
    assert len(computed_for) == len(buckets) - 1

    # And the value handed back is the one that was passed in, not a copy that
    # merely compares equal -- identity is what proves nothing recomputed it.
    assert buckets["all"]["snapshot"] is precomputed


_OI_SHIFT = (
    {"G1RM6 C3300": ("C", 520), "G1RM6 P3200": ("P", 480)},
    {"G1RM6 C3300": ("C", 500), "G1RM6 P3200": ("P", 500)},
)


def test_all_bucket_hedging_carries_the_composite_oi_shift():
    """The `all` view on the wire carries the composite's own oi_shift term.

    `all` admits every quote, so it IS the chain the composite describes, and
    the composite is what public.hedging_pressure stores. Recomputing it here
    without the OI pair made the two disagree on score and sometimes on
    direction while claiming to describe one book (D-A2.1).
    """
    engine = _engine()
    chain = _mixed_chain()
    snapshot = engine._calculate_from_chain(chain, now=NOW)
    composite = engine._compute_hedging_pressure(snapshot, _OI_SHIFT)

    # Positive control: the fixture really does move the term, so the
    # comparison below cannot pass by both sides being 0.0.
    assert composite["oi_shift_score"] == 0.3799
    assert composite["score"] == 0.182

    buckets = engine._compute_buckets(
        chain, NOW, all_snapshot=snapshot, all_hedging=composite
    )
    composite["buckets"] = buckets

    payload = serialize_options_ladder(
        hedging=composite, snapshot=snapshot, symbol="GC", timestamp=NOW
    )
    wire = payload["buckets"]["all"]["hedging"]
    assert wire["components"]["oi_shift_score"] == composite["oi_shift_score"], (
        f"OPTIONS_LADDER bucket 'all' publishes oi_shift_score="
        f"{wire['components'].get('oi_shift_score')!r} while the composite "
        f"persisted to public.hedging_pressure carries "
        f"{composite['oi_shift_score']!r}"
    )
    assert wire["score"] == composite["score"], (
        f"OPTIONS_LADDER bucket 'all' publishes score={wire['score']!r} while "
        f"the composite carries {composite['score']!r}"
    )

    persisted = engine._build_snapshot_data("rithmic", snapshot, buckets, NOW, "live")
    try:
        json.dumps(persisted["bucket_metrics"], default=str)
    except ValueError as exc:
        raise AssertionError(
            f"bucket_metrics will not serialize, so the snapshot row cannot "
            f"persist: {exc}. The `all` bucket must hold a COPY of the "
            f"composite, because the pipeline then sets composite['buckets']"
        ) from exc


def test_pipeline_hands_the_composite_to_the_all_bucket():
    """The PIPELINE supplies it, not just the helper given the argument.

    The test above pins `_compute_buckets` once it is handed `all_hedging`;
    this one runs the real `_run_pipeline_blocking` and asserts on the same
    two seams, so deleting the keyword at the call site is caught (D-A2.1).
    """
    engine = _engine()
    chain = _mixed_chain()
    snapshot, hedging, _ms, _brk, _deltas, snapshot_data, _quotes = (
        engine._run_pipeline_blocking(chain, NOW, oi_shift=_OI_SHIFT)
    )

    assert hedging["oi_shift_score"] == 0.3799

    payload = serialize_options_ladder(
        hedging=hedging, snapshot=snapshot, symbol="GC", timestamp=NOW
    )
    wire = payload["buckets"]["all"]["hedging"]
    assert wire["components"]["oi_shift_score"] == hedging["oi_shift_score"], (
        f"OPTIONS_LADDER bucket 'all' publishes oi_shift_score="
        f"{wire['components'].get('oi_shift_score')!r} while the composite the "
        f"pipeline persists carries {hedging['oi_shift_score']!r}"
    )
    persisted = snapshot_data["bucket_metrics"]["all"]["hedging"]
    assert persisted["oi_shift_score"] == hedging["oi_shift_score"], (
        f"bucket_metrics 'all' persists oi_shift_score="
        f"{persisted.get('oi_shift_score')!r} while the composite row carries "
        f"{hedging['oi_shift_score']!r}"
    )


def test_all_bucket_still_computed_when_not_supplied():
    """Without a precomputed snapshot the old path stands, unchanged.

    ``_compute_buckets`` is called on its own by the bucket-metrics tests and by
    any caller that has no top-level pass in hand. The reuse is an optimisation
    available to ``_run_pipeline_blocking``, never a requirement, so the default
    argument must leave the five-view behaviour exactly as it was.
    """
    engine = _engine()
    chain = _mixed_chain()

    computed_for: list[int] = []
    real = engine._calculate_from_chain

    def _counting(subset_chain, now=None, **kwargs):
        computed_for.append(len(subset_chain.quotes))
        return real(subset_chain, now=now, **kwargs)

    engine._calculate_from_chain = _counting
    buckets = engine._compute_buckets(chain, NOW)

    assert len(chain.quotes) in computed_for
    assert len(computed_for) == len(buckets)
