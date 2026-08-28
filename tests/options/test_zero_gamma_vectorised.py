"""``_zero_gamma_profile`` vectorised: same crossing, at a cost the CBOE arm can pay.

WHY this file exists. The profile was a pure-Python comprehension over levels x
contribs calling scalar ``scipy.stats.norm.pdf`` per element. On GC that is 201
levels over a few hundred strikes and nobody noticed. On the CBOE arm it is 300
levels over ~4,900 strikes, run three times per poll, and the poll's own
``options.pipeline_timing`` measured it at 156s of GEX time against a 447s total
on ES. It holds the GIL for those minutes, so the NATS read path starves and the
tape is shed. See tasks/todo.md "#68".

WHAT is pinned here, and what deliberately is not:

- **Equivalence.** The crossing must match a scalar reference implementing the
  arithmetic exactly as it stood before the change. The crossing is the whole
  observable: a UNIFORM positive factor on the profile (``multiplier``, the 0.01)
  cannot move a sign change, so it is unobservable by construction and no test can
  or should pin it. Everything that is observable is per-element -- the put sign,
  the ``level**2``, the per-quote weight, the d1 -- and every one of those moves
  the crossing.
- **Cost.** A complexity guard, in the spirit of ``test_full_pipeline_under_2s``,
  NOT a latency SLA. Measured before the change at 60,152ms for this exact book;
  the threshold is 2000ms, so it fails on any return to per-element Python.
"""

from __future__ import annotations

import math
import time
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.gex import strike_gex
from booksmart.options.greeks import MIN_TIME_TO_EXPIRY_YEARS, GreeksCalculator, b76_gamma
from booksmart.options.types import OptionQuote, OptionType
from booksmart.products.base import CboeIndexOptionsSpec

NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
SPOT = 5000.0
ES_MULTIPLIER = 50


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _cboe_engine() -> OptionsEngine:
    """ES-shaped engine: the 300-level 0.5x-1.5x grid, which is the expensive one."""
    return OptionsEngine(
        feed=_GreeksFeed(),
        config=OptionsEngineConfig(symbol="ES"),
        options_spec=CboeIndexOptionsSpec(
            underlying_symbol="ES",
            endpoint_path="delayed_quotes/options/_SPX.json",
            rth_only=False,
            profile_range=0.50,
        ),
    )


def _quote(strike: float, is_call: bool, *, iv: float, expiration: datetime) -> OptionQuote:
    return OptionQuote(
        symbol=f"X{'C' if is_call else 'P'}{int(strike)}",
        underlying="ES",
        strike=strike,
        expiration=expiration,
        option_type=OptionType.CALL if is_call else OptionType.PUT,
        bid=10.0,
        ask=11.0,
        volume=0,
        open_interest=0,
        timestamp=NOW,
        gamma=0.01,
        iv=iv,
    )


def _scalar_reference(
    weighted_records: list[tuple], spot: float, multiplier: int, n: int, grid_range: float
) -> float | None:
    """The pre-vectorisation arithmetic, transcribed, as the equivalence oracle.

    Deliberately a verbatim copy rather than a call into the engine: it has to keep
    describing the OLD behaviour after the production code stops implementing it,
    which is the only way this test can tell the two apart.
    """
    calc = GreeksCalculator(spot_price=spot)
    contribs: list[tuple] = []
    for q, weight in weighted_records:
        if q.iv is None or q.iv <= 0 or weight <= 0:
            continue
        t = max(calc._time_to_expiry(q.expiration, q.timestamp), MIN_TIME_TO_EXPIRY_YEARS)
        if t <= 0:
            continue
        contribs.append((q.strike, t, q.iv, weight, q.is_call))

    if not contribs:
        return None

    lo = spot * (1.0 - grid_range)
    hi = spot * (1.0 + grid_range)
    step = (hi - lo) / (n - 1)
    levels = [lo + step * i for i in range(n)]

    profile = [
        sum(
            strike_gex(
                b76_gamma(level, strike, t, iv),
                weight,
                level,
                multiplier=multiplier,
                is_call=is_call,
            )
            for strike, t, iv, weight, is_call in contribs
        )
        for level in levels
    ]

    crossings: list[float] = []
    for i in range(1, n):
        prev, cur = profile[i - 1], profile[i]
        if prev == 0.0:
            crossings.append(levels[i - 1])
        elif prev * cur < 0:
            crossings.append(levels[i - 1] + step * abs(prev) / (abs(prev) + abs(cur)))
    if profile[-1] == 0.0:
        crossings.append(levels[-1])

    if not crossings:
        return None
    return min(crossings, key=lambda x: abs(x - spot))


def _varied_book() -> list[tuple]:
    """A two-sided book whose every per-element term differs across contribs.

    Strike, IV, time to expiry, weight and side all vary, so a vectorised form that
    broadcast any one of them wrongly (a transposed axis, a reused scalar, a dropped
    per-quote weight) produces a different profile shape and a different crossing.
    Calls sit below spot and puts above, which is what makes the net cross once.
    """
    records: list[tuple] = []
    for i in range(24):
        strike = 4400.0 + i * 25.0
        records.append(
            (
                _quote(
                    strike,
                    True,
                    iv=0.12 + 0.004 * i,
                    expiration=NOW + timedelta(days=3 + i),
                ),
                100 + 7 * i,
            )
        )
    for i in range(24):
        strike = 5100.0 + i * 25.0
        records.append(
            (
                _quote(
                    strike,
                    False,
                    iv=0.30 - 0.005 * i,
                    expiration=NOW + timedelta(days=2 + 2 * i),
                ),
                140 + 11 * i,
            )
        )
    return records


def test_profile_matches_scalar_reference():
    """The vectorised profile returns the same crossing as the scalar arithmetic.

    Asserted at rel=1e-9, not exactly: the per-element values are identical (the
    same ``norm.pdf`` on the same d1) but numpy sums pairwise where Python summed
    left to right, so the per-level totals differ in the last bits and the
    interpolated crossing inherits that. 1e-9 is ~7 orders tighter than any error
    a real per-element mistake would produce, and ~7 looser than the summation
    noise it must tolerate.
    """
    engine = _cboe_engine()
    records = _varied_book()
    n, grid_range = engine._profile_grid()
    assert (n, grid_range) == (300, 0.50)  # the CBOE grid, not GC's 201/0.05

    expected = _scalar_reference(records, SPOT, ES_MULTIPLIER, n, grid_range)
    assert isinstance(expected, float)  # the book must actually cross, or this proves nothing

    actual, status = engine._zero_gamma_profile(records, SPOT, ES_MULTIPLIER)
    assert status == "ok"
    assert actual == pytest.approx(expected, rel=1e-9)


def test_one_sided_book_still_returns_none():
    """The None sentinel survives vectorisation: an all-call book never crosses.

    numpy makes it easy to return a 0.0 (an empty index array read as a level, a
    nan compared into a crossing) where the contract is None. Downstream renders a
    float as a real "$0.00 flip level", so this is the sentinel's guard on the new
    code path, not a duplicate of the scalar-era test.
    """
    engine = _cboe_engine()
    records = [
        (_quote(4800.0, True, iv=0.20, expiration=NOW + timedelta(days=10)), 500),
        (_quote(5200.0, True, iv=0.22, expiration=NOW + timedelta(days=10)), 500),
    ]
    result, status = engine._zero_gamma_profile(records, SPOT, ES_MULTIPLIER)
    assert result is None
    assert not isinstance(result, float)
    assert status == "one_sided"


def test_empty_contribs_returns_none():
    """Every quote filtered out (no IV, no weight) short-circuits before the grid.

    Pins the guard that stops numpy being handed a zero-column array, where the
    per-level sum is a legitimate 0.0 at every level and the crossing search would
    report a flip at the first level rather than None.
    """
    engine = _cboe_engine()
    records = [
        (_quote(4800.0, True, iv=0.0, expiration=NOW + timedelta(days=10)), 500),
        (_quote(5200.0, False, iv=0.22, expiration=NOW + timedelta(days=10)), 0),
    ]
    assert engine._zero_gamma_profile(records, SPOT, ES_MULTIPLIER) == (None, "no_contribs")


def test_cboe_scale_profile_is_not_quadratic_python():
    """300 levels x 2,000 contribs must not cost minutes.

    This is a COMPLEXITY guard, the same doctrine as test_full_pipeline_under_2s,
    not a latency SLA. It is the test that was red first: the scalar comprehension
    took 60,152ms for this exact book on the machine the suite runs on, because
    600,000 scalar scipy norm.pdf calls dominate everything else -- 100.3us each,
    which is also what reproduces production's measured gex_ms=156,576 over its
    ~1.47M calls. ES carries 2.5x this book and runs the profile three times per
    poll.

    2,000 contribs is a deliberate fraction of the ~4,900 ES carries: enough that a
    per-element implementation cannot pass, small enough that the red run is a
    minute rather than ten.
    """
    engine = _cboe_engine()
    expiration = NOW + timedelta(days=30)
    records = [
        (
            _quote(
                3000.0 + i * 2.0,
                i % 2 == 0,
                iv=0.15 + 0.0001 * (i % 200),
                expiration=expiration,
            ),
            100 + i,
        )
        for i in range(2000)
    ]

    start = time.perf_counter()
    result, _ = engine._zero_gamma_profile(records, SPOT, ES_MULTIPLIER)
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    # A book this size must produce a real level; a None here would mean the guard
    # above passed for the wrong reason (nothing computed) and the timing is moot.
    assert isinstance(result, float)
    assert not math.isnan(result)
    assert elapsed_ms < 2000.0, f"profile took {elapsed_ms:.0f}ms, expected <2000ms"
