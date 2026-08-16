from __future__ import annotations

import re
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

from booksmart.backfill.orchestrator import Gap
from booksmart.main import (
    _coverage_audit_window,
    prune_plain_tables,
    reconcile_retention_policies,
    run_data_coverage_audit,
)
from scripts import backfill_minute_bars


class _FakeBackfill:
    def __init__(
        self,
        *,
        fillable_gaps: list[Gap],
        coverage_by_type: dict[str, list[tuple[datetime, datetime]]],
    ) -> None:
        self._fillable_gaps = fillable_gaps
        self._coverage_by_type = coverage_by_type
        self.compute_calls: list[datetime] = []
        self.fill_calls: list[list[Gap]] = []

    async def compute_gaps(self, now: datetime) -> list[Gap]:
        self.compute_calls.append(now)
        return list(self._fillable_gaps)

    async def fill(self, gaps: list[Gap]):
        self.fill_calls.append(list(gaps))
        return SimpleNamespace()

    async def _resolve_symbol_exchange(self) -> tuple[str, str]:
        return ("GCQ6", "COMEX")

    async def _load_coverage_intervals(
        self,
        *,
        data_type: str,
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
    ) -> list[tuple[datetime, datetime]]:
        assert instrument == "GCQ6"
        return list(self._coverage_by_type.get(data_type, []))


class _FakeMappingResult:
    def __init__(self, row: dict | None) -> None:
        self._row = row

    def one_or_none(self) -> dict | None:
        return self._row


class _FakeResult:
    def __init__(self, row: dict | None) -> None:
        self._row = row

    def mappings(self) -> _FakeMappingResult:
        return _FakeMappingResult(self._row)


class _FakeSession:
    def __init__(self, rows_by_table: dict[str, dict | None]) -> None:
        self._rows_by_table = rows_by_table
        self.calls: list[str] = []

    async def execute(self, statement):
        sql = str(statement)
        self.calls.append(sql)
        if "FROM timescaledb_information.jobs" not in sql:
            return _FakeResult(None)

        match = re.search(r"hypertable_name = '([^']+)'", sql)
        assert match is not None
        table_name = match.group(1)
        return _FakeResult(self._rows_by_table.get(table_name))


def _session_factory(fake_session: _FakeSession):
    @asynccontextmanager
    async def _factory():
        yield fake_session

    return _factory


def test_coverage_audit_window_tracks_reopen_boundary_across_dst() -> None:
    assert _coverage_audit_window(
        datetime(2026, 6, 16, 2, 0, tzinfo=timezone.utc)
    ) == (
        datetime(2026, 6, 14, 22, 0, tzinfo=timezone.utc),
        datetime(2026, 6, 15, 22, 0, tzinfo=timezone.utc),
    )
    assert _coverage_audit_window(
        datetime(2026, 12, 2, 2, 0, tzinfo=timezone.utc)
    ) == (
        datetime(2026, 11, 30, 23, 0, tzinfo=timezone.utc),
        datetime(2026, 12, 1, 23, 0, tzinfo=timezone.utc),
    )


async def test_coverage_audit_fills_fillable_and_warns_for_unfillable_gaps() -> None:
    audit_now = datetime(2026, 6, 16, 2, 0, tzinfo=timezone.utc)
    window_start, window_end = _coverage_audit_window(audit_now)
    bbo_gap_start = window_start + timedelta(hours=12)
    bbo_gap_end = bbo_gap_start + timedelta(minutes=12)
    mbp_gap_start = window_start + timedelta(hours=15)
    mbp_gap_end = mbp_gap_start + timedelta(minutes=8)
    fillable_start = window_start + timedelta(hours=13)
    fillable_end = fillable_start + timedelta(minutes=6)

    backfill = _FakeBackfill(
        fillable_gaps=[
            Gap("minute_bar", "GCQ6", "COMEX", fillable_start, fillable_end),
            Gap("trade", "GCQ6", "COMEX", fillable_start, fillable_end),
        ],
        coverage_by_type={
            "bbo": [
                (window_start, bbo_gap_start),
                (bbo_gap_end, window_end - timedelta(hours=1)),
            ],
            "mbp": [
                (window_start, mbp_gap_start),
                (mbp_gap_end, window_end - timedelta(hours=1)),
            ],
        },
    )
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()

    await run_data_coverage_audit(backfill, bot, now=audit_now)

    assert backfill.compute_calls == [window_end]
    assert backfill.fill_calls == [
        [
            Gap("minute_bar", "GCQ6", "COMEX", fillable_start, fillable_end),
            Gap("trade", "GCQ6", "COMEX", fillable_start, fillable_end),
        ]
    ]
    bot.broadcast_monitoring.assert_called_once()
    warning = bot.broadcast_monitoring.call_args[0][0]
    assert "WARNING" in warning
    assert "bbo=1 gap(s) >5m" in warning
    assert "mbp=1 gap(s) >5m" in warning


def _full_retention_settings(**overrides) -> SimpleNamespace:
    base = {
        "retention_trades_days": 730,
        "retention_bbo_days": 14,
        "retention_mbp_days": 14,
        "retention_heatmap_days": 7,
        "retention_options_trades_days": 730,
        "retention_indicator_events_days": 365,
        "retention_delta_metrics_days": 30,
        "retention_session_cvd_days": 30,
        "retention_svi_metrics_days": 30,
        "retention_options_strike_days": 90,
    }
    base.update(overrides)
    return SimpleNamespace(**base)


def _all_policies_match_rows() -> dict[str, dict | None]:
    return {
        "trades": {"job_id": 1001, "retention_days": 730.0},
        "bbo_quotes": {"job_id": 1002, "retention_days": 14.0},
        "mbp_snapshots": {"job_id": 1003, "retention_days": 14.0},
        "heatmap_columns": {"job_id": 1013, "retention_days": 7.0},
        "options_trades": {"job_id": 1004, "retention_days": 730.0},
        "large_trade_alerts": {"job_id": 1005, "retention_days": 365.0},
        "large_trade_followthroughs": {"job_id": 1006, "retention_days": 365.0},
        "svi_alerts": {"job_id": 1007, "retention_days": 365.0},
        "uoa_events": {"job_id": 1008, "retention_days": 365.0},
        "delta_metrics": {"job_id": 1009, "retention_days": 30.0},
        "session_cvd": {"job_id": 1010, "retention_days": 30.0},
        "svi_metrics": {"job_id": 1011, "retention_days": 30.0},
        "options_strike_data": {"job_id": 1012, "retention_days": 90.0},
    }


async def test_retention_reconcile_updates_changed_and_missing_policies() -> None:
    settings = _full_retention_settings(retention_trades_days=400)
    rows = _all_policies_match_rows()
    rows["trades"] = {"job_id": 1001, "retention_days": 730.0}  # differs -> 400
    rows["options_trades"] = None  # missing -> add
    rows["svi_alerts"] = {"job_id": 1006, "retention_days": 300.0}  # differs -> 365
    rows["delta_metrics"] = None  # new firehose target, missing -> add 30
    session = _FakeSession(rows)

    changed = await reconcile_retention_policies(_session_factory(session), settings)

    assert changed == ["trades", "options_trades", "svi_alerts", "delta_metrics"]
    assert any("remove_retention_policy('trades'" in sql for sql in session.calls)
    assert any(
        "add_retention_policy('trades', drop_after => INTERVAL '400 days')" in sql
        for sql in session.calls
    )
    assert not any("remove_retention_policy('options_trades'" in sql for sql in session.calls)
    assert any(
        "add_retention_policy('options_trades', drop_after => INTERVAL '730 days')" in sql
        for sql in session.calls
    )
    assert any("remove_retention_policy('svi_alerts'" in sql for sql in session.calls)
    assert any(
        "add_retention_policy('svi_alerts', drop_after => INTERVAL '365 days')" in sql
        for sql in session.calls
    )
    # New firehose target added (public schema, bare name).
    assert any(
        "add_retention_policy('delta_metrics', drop_after => INTERVAL '30 days')" in sql
        for sql in session.calls
    )


async def test_retention_reconcile_schema_qualifies_booksmart_data_table() -> None:
    settings = _full_retention_settings()
    rows = _all_policies_match_rows()
    rows["options_strike_data"] = None  # missing -> add, schema-qualified
    session = _FakeSession(rows)

    changed = await reconcile_retention_policies(_session_factory(session), settings)

    assert changed == ["options_strike_data"]
    assert any(
        "hypertable_schema = 'booksmart_data'" in sql
        and "hypertable_name = 'options_strike_data'" in sql
        for sql in session.calls
    )
    assert any(
        "add_retention_policy('booksmart_data.options_strike_data', "
        "drop_after => INTERVAL '90 days')" in sql
        for sql in session.calls
    )


async def test_retention_reconcile_noops_when_policies_match() -> None:
    settings = _full_retention_settings()
    session = _FakeSession(_all_policies_match_rows())

    changed = await reconcile_retention_policies(_session_factory(session), settings)

    assert changed == []
    assert not any("remove_retention_policy(" in sql for sql in session.calls)
    assert not any("add_retention_policy(" in sql for sql in session.calls)


class _FakePruneResult:
    def __init__(self, rowcount: int) -> None:
        self.rowcount = rowcount


class _FakePruneSession:
    def __init__(self, rowcounts_by_substr: dict[str, list[int]] | None = None) -> None:
        self._map = rowcounts_by_substr or {}
        self.calls: list[str] = []

    async def execute(self, statement):
        sql = str(statement)
        self.calls.append(sql)
        for substr, queue in self._map.items():
            if substr in sql:
                if queue:
                    return _FakePruneResult(queue.pop(0))
                return _FakePruneResult(0)
        return _FakePruneResult(0)


def _prune_settings() -> SimpleNamespace:
    return SimpleNamespace(
        retention_indicator_events_days=365,
        retention_staging_days=90,
        retention_attempt_blob_days=180,
    )


async def test_prune_plain_tables_issues_expected_deletes() -> None:
    session = _FakePruneSession()

    counts = await prune_plain_tables(_session_factory(session), _prune_settings())

    # All rowcounts are 0 -> nothing recorded.
    assert counts == {}
    # Public indicator streams pruned at the indicator retention.
    assert any(
        "DELETE FROM public.absorption_events" in sql
        and "timestamp < now() - INTERVAL '365 days'" in sql
        for sql in session.calls
    )
    assert any("DELETE FROM public.hedging_pressure" in sql for sql in session.calls)
    # options_snapshots (non-hypertable) pruned at 365d on fetched_at.
    assert any(
        "DELETE FROM booksmart_data.options_snapshots" in sql
        and "fetched_at < now() - INTERVAL '365 days'" in sql
        for sql in session.calls
    )
    # Calibration corpora kept 730d.
    assert any(
        "DELETE FROM booksmart_data.signals" in sql
        and "generated_at < now() - INTERVAL '730 days'" in sql
        for sql in session.calls
    )
    # staging_* pruned at the staging retention.
    assert any(
        "DELETE FROM booksmart_data.staging_signals" in sql
        and "INTERVAL '90 days'" in sql
        for sql in session.calls
    )
    # signal_attempts: blob strip at 180d, then row delete at 365d.
    assert any(
        "UPDATE booksmart_data.signal_attempts" in sql
        and "context_payload = NULL" in sql
        and "created_at < now() - INTERVAL '180 days'" in sql
        for sql in session.calls
    )
    assert any(
        "DELETE FROM booksmart_data.signal_attempts" in sql
        and "created_at < now() - INTERVAL '365 days'" in sql
        for sql in session.calls
    )


async def test_prune_plain_tables_batches_until_drained() -> None:
    session = _FakePruneSession(
        {"DELETE FROM booksmart_data.flow_absorption_events": [10_000, 3]}
    )

    counts = await prune_plain_tables(_session_factory(session), _prune_settings())

    # 10000 (== batch limit, keep going) + 3 (< limit, stop) = 10003.
    assert counts["booksmart_data.flow_absorption_events"] == 10_003
    fae_calls = [
        sql
        for sql in session.calls
        if "DELETE FROM booksmart_data.flow_absorption_events" in sql
    ]
    assert len(fae_calls) == 2


def test_backfill_kind_flag_parses_and_dispatches_requests() -> None:
    for kind, expected_template, expected_field, expected_value, expected_response in (
        (
            "minute",
            backfill_minute_bars.TMPL_TIME_BAR_REPLAY,
            backfill_minute_bars.BAR_TYPE,
            backfill_minute_bars.BAR_TYPE_MINUTE,
            backfill_minute_bars.TMPL_TIME_BAR_REPLAY_RESP,
        ),
        (
            "daily",
            backfill_minute_bars.TMPL_TIME_BAR_REPLAY,
            backfill_minute_bars.BAR_TYPE,
            backfill_minute_bars.BAR_TYPE_DAILY,
            backfill_minute_bars.TMPL_TIME_BAR_REPLAY_RESP,
        ),
        (
            "volume_profile",
            backfill_minute_bars.TMPL_VOLUME_PROFILE_REPLAY,
            backfill_minute_bars.VP_BAR_TYPE_PERIOD,
            1,
            backfill_minute_bars.TMPL_VOLUME_PROFILE_REPLAY_RESP,
        ),
    ):
        args = backfill_minute_bars.parse_args(["--kind", kind, "--dry-run"])
        request, response_template_id = backfill_minute_bars.build_replay_request(
            "GCQ6",
            "COMEX",
            args.kind,
            100,
            200,
        )
        fields = backfill_minute_bars._decode_fields(request)

        assert args.kind == kind
        assert fields[backfill_minute_bars.TEMPLATE_ID][0] == expected_template
        assert fields[expected_field][0] == expected_value
        assert response_template_id == expected_response


# ── A3 step 3: the retention target list, by equality (gate 2 M13) ─────────


def test_retention_policy_targets_is_the_full_list_in_order() -> None:
    """A3 step 3. Thirteen rows, in order, each reading its own setting.

    Equality on the whole list, not membership. Rev 2's prescribed repair was to
    extend three existing exact-equality assertions to admit the new row, which
    pins the row only for as long as nobody removes it; an equality assertion
    owned by this phase is what makes a removal fail.

    Every day count is a distinct sentinel, so a row wired to the wrong setting
    fails here too. The real defaults cannot catch that: ``retention_bbo_days``
    and ``retention_mbp_days`` are both 90 today, so swapping them is invisible
    against production values. A SimpleNamespace also keeps this test off the
    ambient environment; ``Settings`` reads ``.env``, which is absent from this
    repo but need not be on a developer's machine.
    """
    from booksmart.main import _retention_policy_targets

    settings = SimpleNamespace(
        retention_trades_days=11,
        retention_bbo_days=12,
        retention_mbp_days=13,
        retention_options_trades_days=14,
        retention_indicator_events_days=15,
        retention_delta_metrics_days=16,
        retention_session_cvd_days=17,
        retention_svi_metrics_days=18,
        retention_options_strike_days=19,
        retention_heatmap_days=20,
    )

    assert _retention_policy_targets(settings) == [
        ("public", "trades", 11),
        ("public", "bbo_quotes", 12),
        ("public", "mbp_snapshots", 13),
        ("public", "heatmap_columns", 20),
        ("public", "options_trades", 14),
        ("public", "large_trade_alerts", 15),
        ("public", "large_trade_followthroughs", 15),
        ("public", "svi_alerts", 15),
        ("public", "uoa_events", 15),
        ("public", "delta_metrics", 16),
        ("public", "session_cvd", 17),
        ("public", "svi_metrics", 18),
        ("booksmart_data", "options_strike_data", 19),
    ]


def test_retention_heatmap_days_falls_back_to_seven() -> None:
    """A-D30's seven days, as the fallback the call site carries.

    Separate from the test above because that one supplies every setting and so
    cannot see this default at all. Seven days of tier 0 at 1 Hz is what the
    size ceiling in A3 step 4 is sized against; three would silently halve the
    window the frontend can ask for.
    """
    from booksmart.main import _retention_policy_targets

    rows = {
        name: days for _schema, name, days in _retention_policy_targets(SimpleNamespace())
    }
    assert rows["heatmap_columns"] == 7
