"""Tests for the one-minute bar repository.

The repository targets async PostgreSQL and uses a PostgreSQL-specific
``INSERT ... ON CONFLICT`` upsert, so there is no live engine here.  Instead a
capturing fake session/factory records every executed statement, letting us
assert the chunking math, the conflict target, the ``set_`` coverage, and the
``Bar``->row conversion without a database.  The read paths are verified to
degrade (broken factory -> ``[]`` / ``None``) rather than raise.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

import pytest

from booksmart.feeds.bars.repository import BarRepository, MinuteBarModel, _bar_to_row
from booksmart.feeds.bars.series import SOURCE_HISTORY, SOURCE_LIVE, Bar

# These tests are about chunking, ordering, the conflict target and graceful
# degradation, none of which are provenance-sensitive, and the capturing fakes
# below ignore the WHERE clause anyway. So every read here asks for both tapes.
# The filter's own behaviour is pinned in ``test_bar_repository_sources.py``
# against a real engine.
_BOTH = (SOURCE_LIVE, SOURCE_HISTORY)


def _make_bars(count: int, *, base_epoch: int = 1_700_000_000) -> list[Bar]:
    return [
        Bar(
            epoch=base_epoch + i * 60,
            open=2000.0 + i,
            high=2001.0 + i,
            low=1999.0 + i,
            close=2000.5 + i,
            volume=100 + i,
            bid_volume=40 + i,
            ask_volume=60 + i,
            num_trades=10 + i,
            source=SOURCE_LIVE,
        )
        for i in range(count)
    ]


class _CapturingResult:
    def __init__(self, rows):
        self._rows = list(rows)

    def scalars(self):
        return self

    def all(self):
        return list(self._rows)

    def scalar_one_or_none(self):
        return self._rows[0] if self._rows else None


class _CapturingSession:
    """Records executed statements; returns canned rows for SELECTs."""

    def __init__(self, executed: list, *, select_rows=None):
        self._executed = executed
        self._select_rows = list(select_rows) if select_rows is not None else []

    async def execute(self, stmt):
        self._executed.append(stmt)
        return _CapturingResult(self._select_rows)


def _make_factory(executed: list, *, select_rows=None):
    @asynccontextmanager
    async def _factory():
        yield _CapturingSession(executed, select_rows=select_rows)

    return _factory


def _make_boom_factory():
    @asynccontextmanager
    async def _factory():
        raise RuntimeError("postgres unavailable")
        yield  # pragma: no cover — never reached

    return _factory


def test_constructor_requires_session_or_factory():
    with pytest.raises(ValueError):
        BarRepository()


async def test_upsert_many_chunks_by_chunk_size():
    executed: list = []
    repo = BarRepository(session_factory=_make_factory(executed))

    submitted = await repo.upsert_many(
        _make_bars(2500),
        instrument="GCQ6",
        exchange="COMEX",
        source="rithmic",
        chunk_size=1000,
    )

    assert submitted == 2500
    # 2500 rows / 1000 per chunk -> 3 execute() calls.
    assert len(executed) == 3


async def test_upsert_many_empty_is_noop():
    executed: list = []
    repo = BarRepository(session_factory=_make_factory(executed))

    submitted = await repo.upsert_many(
        [], instrument="GCQ6", exchange="COMEX", source="rithmic"
    )

    assert submitted == 0
    assert executed == []


async def test_upsert_many_conflict_targets_timestamp_instrument():
    executed: list = []
    repo = BarRepository(session_factory=_make_factory(executed))

    await repo.upsert_many(
        _make_bars(3),
        instrument="GCQ6",
        exchange="COMEX",
        source="rithmic",
    )

    stmt = executed[0]
    # on_conflict_do_update records its index_elements on the ON CONFLICT clause.
    conflict = stmt._post_values_clause
    target_cols = [
        c.name if hasattr(c, "name") else c for c in conflict.inferred_target_elements
    ]
    assert target_cols == ["timestamp", "instrument"]


async def test_upsert_many_set_covers_ohlc_volumes_and_source():
    executed: list = []
    repo = BarRepository(session_factory=_make_factory(executed))

    await repo.upsert_many(
        _make_bars(1),
        instrument="GCQ6",
        exchange="COMEX",
        source="rithmic",
    )

    stmt = executed[0]
    update_cols = {
        key.name if hasattr(key, "name") else key
        for key, _value in stmt._post_values_clause.update_values_to_set
    }
    expected = {
        "exchange",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "bid_volume",
        "ask_volume",
        "num_trades",
        "source",
    }
    assert expected <= update_cols
    # The primary-key columns must never be in the conflict update set.
    assert "timestamp" not in update_cols
    assert "instrument" not in update_cols


def test_bar_to_row_threads_identifiers_and_converts_epoch():
    from datetime import datetime, timezone

    bar = _make_bars(1, base_epoch=1_700_000_000)[0]
    row = _bar_to_row(bar, instrument="GCQ6", exchange="COMEX", source="rithmic")

    assert row["timestamp"] == datetime.fromtimestamp(1_700_000_000, tz=timezone.utc)
    assert row["timestamp"].tzinfo is not None
    assert row["instrument"] == "GCQ6"
    assert row["exchange"] == "COMEX"
    assert row["source"] == "rithmic"
    assert row["open"] == pytest.approx(bar.open)
    assert row["high"] == pytest.approx(bar.high)
    assert row["low"] == pytest.approx(bar.low)
    assert row["close"] == pytest.approx(bar.close)
    assert row["volume"] == bar.volume
    assert row["bid_volume"] == bar.bid_volume
    assert row["ask_volume"] == bar.ask_volume
    assert row["num_trades"] == bar.num_trades


async def test_upsert_many_swallows_errors_returns_zero():
    repo = BarRepository(session_factory=_make_boom_factory())

    submitted = await repo.upsert_many(
        _make_bars(5),
        instrument="GCQ6",
        exchange="COMEX",
        source="rithmic",
    )

    assert submitted == 0


async def test_load_range_returns_bars_in_order():
    from datetime import datetime, timezone

    base = 1_700_000_000
    rows = [
        MinuteBarModel(
            timestamp=datetime.fromtimestamp(base + i * 60, tz=timezone.utc),
            instrument="GCQ6",
            exchange="COMEX",
            open=2000.0 + i,
            high=2001.0 + i,
            low=1999.0 + i,
            close=2000.5 + i,
            volume=100 + i,
            bid_volume=40 + i,
            ask_volume=60 + i,
            num_trades=10 + i,
            source="rithmic",
        )
        for i in range(2)
    ]
    executed: list = []
    repo = BarRepository(session_factory=_make_factory(executed, select_rows=rows))

    bars = await repo.load_range("GCQ6", base, base + 600, sources=_BOTH)

    assert [b.epoch for b in bars] == [base, base + 60]
    assert bars[0].open == pytest.approx(2000.0)
    assert bars[1].close == pytest.approx(2001.5)
    assert isinstance(bars[0], Bar)
    # The first (and only) executed statement is the SELECT.
    assert len(executed) == 1


async def test_load_range_swallows_errors_returns_empty():
    repo = BarRepository(session_factory=_make_boom_factory())

    bars = await repo.load_range("GCQ6", 0, 1_000_000, sources=_BOTH)

    assert bars == []


async def test_load_before_reverses_desc_rows_to_ascending():
    from datetime import datetime, timezone

    base = 1_700_000_000
    # The count query returns newest-first (ORDER BY timestamp DESC LIMIT n);
    # load_before must reverse to ascending.
    rows = [
        MinuteBarModel(
            timestamp=datetime.fromtimestamp(base + i * 60, tz=timezone.utc),
            instrument="GCQ6",
            exchange="COMEX",
            open=2000.0 + i,
            high=2001.0 + i,
            low=1999.0 + i,
            close=2000.5 + i,
            volume=100 + i,
            bid_volume=40 + i,
            ask_volume=60 + i,
            num_trades=10 + i,
            source="rithmic",
        )
        for i in (2, 1, 0)  # DESC as the DB would return it
    ]
    executed: list = []
    repo = BarRepository(session_factory=_make_factory(executed, select_rows=rows))

    bars = await repo.load_before("GCQ6", base + 600, 3, sources=_BOTH)

    assert [b.epoch for b in bars] == [base, base + 60, base + 120]
    assert isinstance(bars[0], Bar)
    assert len(executed) == 1


async def test_load_before_swallows_errors_returns_empty():
    repo = BarRepository(session_factory=_make_boom_factory())

    bars = await repo.load_before("GCQ6", 1_000_000, 1500, sources=_BOTH)

    assert bars == []


async def test_latest_epoch_returns_open_epoch():
    from datetime import datetime, timezone

    epoch = 1_700_000_000
    rows = [datetime.fromtimestamp(epoch, tz=timezone.utc)]
    executed: list = []
    repo = BarRepository(session_factory=_make_factory(executed, select_rows=rows))

    assert await repo.latest_epoch("GCQ6", sources=_BOTH) == epoch


async def test_latest_epoch_returns_none_when_empty():
    executed: list = []
    repo = BarRepository(session_factory=_make_factory(executed, select_rows=[]))

    assert await repo.latest_epoch("GCQ6", sources=_BOTH) is None


async def test_latest_epoch_swallows_errors_returns_none():
    repo = BarRepository(session_factory=_make_boom_factory())

    assert await repo.latest_epoch("GCQ6", sources=_BOTH) is None


# ── load_front_month_range: volume-resolved front-month per window ─────────────


def _row(instrument: str, epoch: int, *, volume: int, high: float, low: float):
    from datetime import datetime, timezone

    return MinuteBarModel(
        timestamp=datetime.fromtimestamp(epoch, tz=timezone.utc),
        instrument=instrument,
        exchange="COMEX",
        open=(high + low) / 2,
        high=high,
        low=low,
        close=(high + low) / 2,
        volume=volume,
        bid_volume=volume // 2,
        ask_volume=volume - volume // 2,
        num_trades=10,
        source="rithmic",
    )


class _VolumeAwareSession:
    """Resolves the max-summed-volume instrument like ``load_front_month_range``.

    Holds the full row set and answers ``load_front_month_range``'s two queries:
    the first (front-month pick, GROUP BY + ORDER BY SUM(volume)) returns the
    winning instrument name as a scalar; the second (bars for that instrument)
    returns its rows ascending. Honours the ``LIKE root%`` filter and the
    [start, end] epoch bounds so root/window filtering is exercised.
    """

    def __init__(self, rows, *, root: str, start_epoch: int, end_epoch: int):
        from datetime import datetime, timezone

        self._start = datetime.fromtimestamp(start_epoch, tz=timezone.utc)
        self._end = datetime.fromtimestamp(end_epoch, tz=timezone.utc)
        self._root = root
        self._in_window = [
            r
            for r in rows
            if r.instrument.startswith(root) and self._start <= r.timestamp <= self._end
        ]
        # Winning instrument = max summed in-window volume.
        sums: dict[str, int] = {}
        for r in self._in_window:
            sums[r.instrument] = sums.get(r.instrument, 0) + int(r.volume)
        self._winner = max(sums, key=sums.get) if sums else None

    async def execute(self, stmt):
        # The factory opens a fresh session per query, so disambiguate by the
        # statement itself (not call order): the front-month pick GROUP BYs.
        if "GROUP BY" in str(stmt).upper():
            return _CapturingResult([self._winner] if self._winner else [])
        # Bars for the winning instrument, ascending.
        bars = sorted(
            (r for r in self._in_window if r.instrument == self._winner),
            key=lambda r: r.timestamp,
        )
        return _CapturingResult(bars)


def _make_volume_factory(rows, *, root, start_epoch, end_epoch):
    @asynccontextmanager
    async def _factory():
        yield _VolumeAwareSession(
            rows, root=root, start_epoch=start_epoch, end_epoch=end_epoch
        )

    return _factory


async def test_front_month_range_returns_max_volume_instrument():
    base = 1_700_000_000
    rows = [
        _row("GCM6", base, volume=500, high=3450.0, low=3400.0),
        _row("GCM6", base + 60, volume=500, high=3460.0, low=3410.0),
        _row("GCQ6", base, volume=10, high=9999.0, low=1.0),
    ]
    repo = BarRepository(
        session_factory=_make_volume_factory(
            rows, root="GC", start_epoch=base, end_epoch=base + 600
        )
    )
    bars = await repo.load_front_month_range("GC", base, base + 600, sources=_BOTH)
    # GCM6 dominates volume -> its bars only (GCQ6's 9999/1 never appears).
    assert [b.high for b in bars] == [3450.0, 3460.0]
    assert max(b.high for b in bars) == 3460.0
    assert min(b.low for b in bars) == 3400.0


async def test_front_month_range_flips_to_other_contract_when_volume_flips():
    base = 1_700_000_000
    rows = [
        _row("GCM6", base, volume=10, high=3450.0, low=3400.0),
        _row("GCQ6", base, volume=500, high=3470.0, low=3420.0),
        _row("GCQ6", base + 60, volume=500, high=3480.0, low=3430.0),
    ]
    repo = BarRepository(
        session_factory=_make_volume_factory(
            rows, root="GC", start_epoch=base, end_epoch=base + 600
        )
    )
    bars = await repo.load_front_month_range("GC", base, base + 600, sources=_BOTH)
    # GCQ6 now dominates -> its bars only.
    assert [b.high for b in bars] == [3470.0, 3480.0]
    assert min(b.low for b in bars) == 3420.0


async def test_front_month_range_empty_window_returns_empty():
    base = 1_700_000_000
    rows = [_row("GCM6", base, volume=500, high=3450.0, low=3400.0)]
    repo = BarRepository(
        session_factory=_make_volume_factory(
            rows, root="GC", start_epoch=base + 10_000, end_epoch=base + 20_000
        )
    )
    bars = await repo.load_front_month_range(
        "GC", base + 10_000, base + 20_000, sources=_BOTH
    )
    assert bars == []


async def test_front_month_range_root_filter_excludes_non_gold():
    base = 1_700_000_000
    rows = [
        _row("GCM6", base, volume=100, high=3450.0, low=3400.0),
        # A non-GC contract with overwhelming volume must be excluded by LIKE 'GC%'.
        _row("ESZ6", base, volume=99_999, high=5800.0, low=5700.0),
    ]
    repo = BarRepository(
        session_factory=_make_volume_factory(
            rows, root="GC", start_epoch=base, end_epoch=base + 600
        )
    )
    bars = await repo.load_front_month_range("GC", base, base + 600, sources=_BOTH)
    assert [b.high for b in bars] == [3450.0]
    # The ES contract's range never leaks in despite its higher volume.
    assert all(b.high < 5000.0 for b in bars)


async def test_front_month_range_swallows_errors_returns_empty():
    repo = BarRepository(session_factory=_make_boom_factory())

    bars = await repo.load_front_month_range("GC", 0, 1_000_000, sources=_BOTH)

    assert bars == []


async def test_resolve_front_month_instrument_returns_max_volume_instrument():
    base = 1_700_000_000
    rows = [
        _row("GCM6", base, volume=500, high=3450.0, low=3400.0),
        _row("GCM6", base + 60, volume=500, high=3460.0, low=3410.0),
        _row("GCQ6", base, volume=10, high=9999.0, low=1.0),
    ]
    repo = BarRepository(
        session_factory=_make_volume_factory(
            rows, root="GC", start_epoch=base, end_epoch=base + 600
        )
    )

    instrument = await repo.resolve_front_month_instrument(
        "GC", base, base + 600, sources=_BOTH
    )

    assert instrument == "GCM6"


async def test_resolve_front_month_instrument_returns_none_when_empty():
    base = 1_700_000_000
    rows = [_row("GCM6", base, volume=500, high=3450.0, low=3400.0)]
    repo = BarRepository(
        session_factory=_make_volume_factory(
            rows, root="GC", start_epoch=base + 10_000, end_epoch=base + 20_000
        )
    )

    instrument = await repo.resolve_front_month_instrument(
        "GC",
        base + 10_000,
        base + 20_000,
        sources=_BOTH,
    )

    assert instrument is None


async def test_resolve_front_month_instrument_swallows_errors_returns_none():
    repo = BarRepository(session_factory=_make_boom_factory())

    instrument = await repo.resolve_front_month_instrument(
        "GC", 0, 1_000_000, sources=_BOTH
    )

    assert instrument is None
