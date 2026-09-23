from datetime import datetime, timedelta, timezone

import pytest
from scripts.score_dimension_states import (
    observations_from,
    score_observations,
    state_rows,
)

from booksmart.research.episode_outcomes import Bar, t3_distance
from scripts.score_episode_followthrough import HEADERS

HORIZON = timedelta(minutes=15)
NEIGHBOURHOOD = timedelta(minutes=60)
START = datetime(2026, 9, 10, 12, 0, tzinfo=timezone.utc)
FINDING_AT = START + timedelta(hours=2)


def _flat_bars(count: int = 240) -> list[Bar]:
    return [Bar(START + timedelta(minutes=i), 100.5, 99.5, 100.0) for i in range(count)]


def _row(bias: str, **overrides: str) -> dict[str, str]:
    row = {
        "instrument": "GCZ6:COMEX",
        "specialist_key": "liquidity",
        "state": "BREAKOUT",
        "bias": bias,
        "degraded": "f",
        "generated_at": FINDING_AT.strftime("%Y-%m-%d %H:%M:%S+00"),
    }
    row.update(overrides)
    return row


def _score(rows: list[dict[str, str]], bars: list[Bar]):
    observations, _ = observations_from(rows)
    scored, _ = score_observations(observations, {"GCZ6": bars}, HORIZON, NEIGHBOURHOOD)
    return scored


def test_colon_instrument_scores_against_its_bare_bar_series():
    scored = _score([_row("LONG")], _flat_bars())
    assert len(scored) == 1, f"GCZ6:COMEX finding not scored on the GCZ6 series: {scored}"


def test_neutral_state_reports_range_only():
    scored = _score([_row("NEUTRAL"), _row("LONG")], _flat_bars())
    rows = state_rows(scored, lambda o: (o.state,), min_rows=1)
    cells = {row[1]: dict(zip(HEADERS, row[2:], strict=True)) for row in rows}
    assert cells["NEUTRAL"]["d_mfe"] == "", f"NEUTRAL row has a side column: {cells['NEUTRAL']}"
    assert cells["NEUTRAL"]["d_mae"] == "", f"NEUTRAL row has a side column: {cells['NEUTRAL']}"
    assert cells["directional"]["d_mfe"] != "", f"side column lost: {cells['directional']}"


def test_bar_at_the_finding_instant_is_not_its_outcome():
    bars = _flat_bars()
    spike = int((FINDING_AT - START) / timedelta(minutes=1))
    bars[spike] = Bar(bars[spike].at, 200.0, 0.0, 100.0)
    scored = _score([_row("LONG")], bars)
    assert len(scored) == 1, f"finding not scored: {scored}"
    expected = 1.0 / t3_distance("GCZ6")
    assert scored[0].own.range_ == pytest.approx(expected), (
        f"the bar at the finding's own instant leaked into its outcome: range "
        f"{scored[0].own.range_}, expected {expected}"
    )


def test_each_dropped_row_is_counted_by_reason():
    observations, dropped = observations_from(
        [_row("LONG", degraded="t"), _row("LONG", state=""), _row("UP")]
    )
    assert observations == []
    assert dropped == {"degraded": 1, "no state": 1, "unknown bias": 1}
