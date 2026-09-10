"""The ledger is computed by the engine AND survives into the persisted row.

Step 5 of ``tasks/mech-calendar-plan-2026-09-08.md``. Two seams, not one.
``_build_snapshot_data`` is a dict literal projecting named keys, so a key
present on the engine's result dict is dropped on its way to the repository
unless that literal names it too. Step 4's round-trip test hands a hand-built
dict straight to the repository and never walks this path, so nothing else in
the suite can see the gap.

The chain is ordered so its LAST quote is the only one on the front
expiration: dropping the final record then moves the front, which is the
mutation seam for the engine half.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.expiration_ledger import BaselineSession
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType

NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
FRONT = datetime(2026, 6, 19, 17, 30, tzinfo=timezone.utc)
BACK = datetime(2026, 7, 28, 17, 30, tzinfo=timezone.utc)


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _engine() -> OptionsEngine:
    return OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))


def _quote(
    symbol: str,
    strike: float,
    option_type: OptionType,
    expiration: datetime,
    *,
    open_interest: int,
    volume: int,
) -> OptionQuote:
    return OptionQuote(
        symbol=symbol,
        underlying="GC",
        strike=strike,
        expiration=expiration,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=volume,
        open_interest=open_interest,
        timestamp=NOW,
        gamma=0.01,
    )


def _chain() -> OptionsChainSnapshot:
    return OptionsChainSnapshot(
        underlying="GC",
        spot_price=2000.0,
        quotes=[
            _quote("OGN6 C2000", 2000.0, OptionType.CALL, BACK, open_interest=400, volume=10),
            _quote("OGN6 P1950", 1950.0, OptionType.PUT, BACK, open_interest=200, volume=10),
            _quote("OGM6 C2010", 2010.0, OptionType.CALL, FRONT, open_interest=300, volume=20),
        ],
        timestamp=NOW,
        provider="test",
    )


@pytest.mark.small
def test_the_engine_snapshot_carries_a_ledger_built_from_the_pass_1_records():
    snapshot = _engine()._calculate_from_chain(_chain(), now=NOW)

    ledger = snapshot["expiration_ledger"]
    assert ledger["front_expiration"] == date(2026, 6, 19)
    assert ledger["front_root"] == "OG", "the root comes from extract_option_root(q.symbol)"
    assert [b["expiration_date"] for b in ledger["blocks"]] == [
        date(2026, 6, 19),
        date(2026, 7, 28),
    ]
    front = ledger["blocks"][0]
    assert front["total_open_interest"] == 300
    assert front["total_volume"] == 20


@pytest.mark.small
def test_the_ledger_survives_the_projection_into_the_persisted_row():
    """``_build_snapshot_data`` names its keys, so an unnamed one never persists."""
    engine = _engine()
    snapshot = engine._calculate_from_chain(_chain(), now=NOW)

    row = engine._build_snapshot_data("test", snapshot, {}, NOW, "test")

    assert row["expiration_ledger"] == snapshot["expiration_ledger"]
    assert row["expiration_ledger"]["front_expiration"] == date(2026, 6, 19)


@pytest.mark.small
def test_a_chain_reporting_no_open_interest_publishes_no_largest_block():
    """The ledger has to receive the coverage the engine measured, not a constant."""
    chain = OptionsChainSnapshot(
        underlying="GC",
        spot_price=2000.0,
        quotes=[
            _quote("OGN6 C2000", 2000.0, OptionType.CALL, BACK, open_interest=0, volume=10),
            _quote("OGM6 C2010", 2010.0, OptionType.CALL, FRONT, open_interest=0, volume=20),
        ],
        timestamp=NOW,
        provider="test",
    )

    ledger = _engine()._calculate_from_chain(chain, now=NOW)["expiration_ledger"]

    assert ledger["largest"] is None
    assert ledger["open_interest_unavailable_reason"] == (
        "open_interest_coverage_below_threshold_0.0000"
    )


@pytest.mark.small
def test_a_chain_with_nothing_to_weight_reports_open_interest_as_not_measured():
    """An empty weight denominator is not an outage, so its reason must differ (D543)."""
    chain = OptionsChainSnapshot(
        underlying="GC",
        spot_price=2000.0,
        quotes=[
            _quote("OGN6 C2000", 2000.0, OptionType.CALL, BACK, open_interest=0, volume=0),
            _quote("OGM6 C2010", 2010.0, OptionType.CALL, FRONT, open_interest=0, volume=0),
        ],
        timestamp=NOW,
        provider="test",
    )

    ledger = _engine()._calculate_from_chain(chain, now=NOW)["expiration_ledger"]

    assert ledger["open_interest_unavailable_reason"] == "open_interest_coverage_not_measured"


class _RunFeed(_GreeksFeed):
    def __init__(self, chain: OptionsChainSnapshot) -> None:
        self._chain = chain

    async def fetch_chain(self, symbol: str) -> OptionsChainSnapshot:
        return self._chain


class _FakeRepository:
    """The baseline loader is a real async def, which is the whole point.

    A worker thread cannot await one, so a read moved off the loop returns an
    un-awaited coroutine rather than a pool.
    """

    def __init__(self, baseline: list[BaselineSession]) -> None:
        self._baseline = baseline
        self.baseline_calls: list[str] = []
        self.inserted: list[dict] = []

    async def get_oi_shift_inputs(self, spot: float, band: float = 100.0) -> None:
        return None

    async def get_front_volume_baseline(
        self, symbol: str, reference_time: datetime, front_dte: int, **kwargs
    ) -> list[BaselineSession]:
        self.baseline_calls.append(symbol)
        return list(self._baseline)

    async def insert_snapshot_with_strikes(
        self, snapshot_data: dict, quotes: list, spot_price: float, multiplier: int = 100
    ) -> int:
        self.inserted.append(snapshot_data)
        return 1


def _future_chain() -> OptionsChainSnapshot:
    """run() stamps its own reference instant, so the fixture dates off now."""
    now = datetime.now(timezone.utc)
    front = now + timedelta(days=10)
    back = now + timedelta(days=45)
    return OptionsChainSnapshot(
        underlying="GC",
        spot_price=2000.0,
        quotes=[
            _quote("OGN6 C2000", 2000.0, OptionType.CALL, back, open_interest=400, volume=10),
            _quote("OGN6 P1950", 1950.0, OptionType.PUT, back, open_interest=200, volume=10),
            _quote("OGM6 C2010", 2010.0, OptionType.CALL, front, open_interest=300, volume=20),
        ],
        timestamp=now,
        provider="test",
    )


def _baseline(front_volume: int = 10) -> list[BaselineSession]:
    return [
        BaselineSession(
            session_day=date(2026, 8, 3) + timedelta(days=index),
            front_volume=front_volume,
            front_abs_gex_vol=1.0,
        )
        for index in range(12)
    ]


@pytest.mark.small
async def test_the_baseline_is_read_loop_side_and_reaches_the_persisted_ledger():
    repo = _FakeRepository(_baseline())
    engine = OptionsEngine(
        feed=_RunFeed(_future_chain()),
        config=OptionsEngineConfig(symbol="GC"),
        repository=repo,
    )

    await engine.run()

    assert repo.baseline_calls == ["GC"]
    assert len(repo.inserted) == 1, "run() swallowed the cycle before it persisted"
    front = repo.inserted[0]["expiration_ledger"]["front"]
    assert front["baseline_sessions"] == 12
    assert front["baseline_unavailable_reason"] is None
    assert front["volume_ratio"] == pytest.approx(2.0)


@pytest.mark.small
async def test_the_pipeline_still_builds_the_ledger_with_no_repository():
    """Fail-open, the shape _load_oi_shift already has.

    No repository is the ordinary GC-without-persistence case, and it must
    cost the derived fields rather than the whole cycle.
    """
    engine = OptionsEngine(
        feed=_RunFeed(_future_chain()), config=OptionsEngineConfig(symbol="GC")
    )

    await engine.run()

    snapshot = await engine.get_latest_snapshot()
    assert snapshot is not None, "run() swallowed an exception and stored nothing"
    ledger = snapshot["expiration_ledger"]
    assert ledger["blocks"], "the ledger itself must survive a missing baseline"
    assert ledger["front"]["baseline_sessions"] == 0
    assert ledger["front"]["baseline_unavailable_reason"] == "baseline_not_loaded"
    assert ledger["front"]["gamma_ratio_unavailable_reason"] == "baseline_not_loaded"
    assert ledger["front"]["volume_ratio"] is None
    assert ledger["front"]["rank"] is None
