"""Averaged true range for mechanical price geometry (Phase 3 / D3).

The retired ``_fill_mechanical_trade_plan`` placeholder called
``ladder["15m"]["range_points"]`` an "ATR". It was neither averaged nor a true
range — one window's high-low travel. These tests pin the two properties that
distinguish the replacement from it:

* **true** range — ``max(h-l, |h-prev_close|, |l-prev_close|)``, so a bucket
  that gaps away from the previous close scores its gap, and
* **averaged** — over ``ATR_PERIOD`` buckets, returning ``None`` rather than a
  partial average when the history is short.

Every expected value is computed in the test from the bar data by hand, never
from a module constant, so the constants stay falsifiable.
"""

from __future__ import annotations

from dataclasses import dataclass

from booksmart.signals.geometry import (
    ATR_BUCKET_MINUTES,
    ATR_MIN_BUCKET_BARS,
    ATR_PERIOD,
    RangeBar,
    aggregate_minute_bars,
    atr_from_minute_bars,
    average_true_range,
)

BUCKET = 15 * 60


@dataclass(frozen=True)
class _MinuteBar:
    epoch: int
    high: float
    low: float
    close: float


def _minute_bars(
    specs: list[tuple[float, float, float]],
    *,
    first_bucket_start: int = 0,
    bars_per_bucket: int = 15,
) -> list[_MinuteBar]:
    """Expand ``(high, low, close)`` bucket specs into opening-edge minute bars.

    A minute bar is keyed at the minute it covers, so the bucket starting at ``s``
    holds the bars keyed ``s`` through ``s + 14*60`` and is itself labelled ``s``.
    The extremes go on the bucket's first minute and the close on its last, so the
    aggregate of each bucket is exactly its spec.
    """
    out: list[_MinuteBar] = []
    for index, (high, low, close) in enumerate(specs):
        start = first_bucket_start + index * BUCKET
        for minute in range(bars_per_bucket):
            epoch = start + minute * 60
            if minute == 0:
                out.append(_MinuteBar(epoch, high, low, (high + low) / 2))
            elif minute == bars_per_bucket - 1:
                out.append(_MinuteBar(epoch, close, close, close))
            else:
                mid = (high + low) / 2
                out.append(_MinuteBar(epoch, mid, mid, mid))
    return out


def _flat_specs(count: int, *, high: float, low: float, close: float):
    return [(high, low, close)] * count


# ---------------------------------------------------------------------------
# aggregation


def test_minute_bars_fold_into_opening_edge_buckets():
    bars = _minute_bars([(10.0, 9.0, 9.5), (11.0, 10.0, 10.5)])
    buckets = aggregate_minute_bars(
        bars, bucket_seconds=BUCKET, min_bucket_bars=1, now_epoch=2 * BUCKET
    )
    assert [b.epoch for b in buckets] == [0, BUCKET]
    assert [(b.high, b.low, b.close) for b in buckets] == [
        (10.0, 9.0, 9.5),
        (11.0, 10.0, 10.5),
    ]


def test_an_open_bucket_is_excluded():
    """A bucket whose span has not fully elapsed is in progress.

    Its range is only as wide as the minutes elapsed so far, which would drag
    the average down. ``now_epoch`` one second before the second bucket closes
    must leave exactly one bucket.
    """
    bars = _minute_bars([(10.0, 9.0, 9.5), (11.0, 10.0, 10.5)])
    buckets = aggregate_minute_bars(
        bars, bucket_seconds=BUCKET, min_bucket_bars=1, now_epoch=2 * BUCKET - 1
    )
    assert [b.epoch for b in buckets] == [0]


def test_a_bucket_below_the_coverage_floor_is_dropped():
    bars = _minute_bars(
        [(10.0, 9.0, 9.5)], bars_per_bucket=ATR_MIN_BUCKET_BARS - 1
    )
    assert (
        aggregate_minute_bars(
            bars,
            bucket_seconds=BUCKET,
            min_bucket_bars=ATR_MIN_BUCKET_BARS,
            now_epoch=BUCKET,
        )
        == []
    )
    # One more minute bar and the same bucket is accepted — the floor is the
    # only thing that rejected it.
    bars = _minute_bars([(10.0, 9.0, 9.5)], bars_per_bucket=ATR_MIN_BUCKET_BARS)
    assert len(
        aggregate_minute_bars(
            bars,
            bucket_seconds=BUCKET,
            min_bucket_bars=ATR_MIN_BUCKET_BARS,
            now_epoch=BUCKET,
        )
    ) == 1


# ---------------------------------------------------------------------------
# true range


def test_true_range_uses_the_prior_close_not_the_bars_own_span():
    """The discriminating case: a bucket that gaps away from the prior close.

    Bucket 1 closes at 100.0. Bucket 2 spans 100.5-101.0 — a high-low of 0.5,
    but a true range of |101.0 - 100.0| = 1.0. A high-low "ATR" would report
    0.5. 1.0 is not the bar span, not the gap alone, and not any module
    constant.
    """
    bars = [
        RangeBar(epoch=BUCKET, high=100.0, low=99.0, close=100.0),
        RangeBar(epoch=2 * BUCKET, high=101.0, low=100.5, close=100.8),
    ]
    assert average_true_range(bars, period=1) == 1.0
    # ... and the span it is NOT.
    assert bars[1].high - bars[1].low == 0.5


def test_true_range_uses_the_low_side_gap_too():
    bars = [
        RangeBar(epoch=BUCKET, high=100.0, low=99.0, close=100.0),
        RangeBar(epoch=2 * BUCKET, high=98.5, low=98.0, close=98.2),
    ]
    # |98.0 - 100.0| = 2.0 dominates both the 0.5 span and the 1.5 high-gap.
    assert average_true_range(bars, period=1) == 2.0


def test_the_average_is_over_the_period_not_the_whole_series():
    """A stale wide bar outside the window must not enter the mean.

    Sixteen buckets: the oldest is enormous, the rest are 0.4 wide with no gap.
    ATR(14) reads buckets 2..16 and must be exactly 0.4 — the outlier is
    excluded by the period alone.
    """
    specs = [(200.0, 100.0, 100.2)] + _flat_specs(
        ATR_PERIOD + 1, high=100.4, low=100.0, close=100.2
    )
    bars = [
        RangeBar(epoch=(i + 1) * BUCKET, high=h, low=lo, close=c)
        for i, (h, lo, c) in enumerate(specs)
    ]
    atr = average_true_range(bars, period=ATR_PERIOD)
    assert atr is not None
    assert round(atr, 10) == 0.4


def test_short_history_returns_none_not_a_partial_average():
    """A freshly rolled contract must yield ``None``, never a stub average.

    ``period`` bars give only ``period - 1`` true ranges; averaging them would
    silently under-sample. One more bar and the same data produces a number, so
    the ``None`` is the length rule and nothing else.
    """
    specs = _flat_specs(ATR_PERIOD, high=100.4, low=100.0, close=100.2)
    bars = [
        RangeBar(epoch=(i + 1) * BUCKET, high=h, low=lo, close=c)
        for i, (h, lo, c) in enumerate(specs)
    ]
    assert average_true_range(bars, period=ATR_PERIOD) is None
    bars.append(RangeBar(epoch=(ATR_PERIOD + 1) * BUCKET, high=100.4, low=100.0, close=100.2))
    atr = average_true_range(bars, period=ATR_PERIOD)
    assert atr is not None
    assert round(atr, 10) == 0.4


def test_a_zero_range_series_is_none_rather_than_zero():
    bars = [
        RangeBar(epoch=(i + 1) * BUCKET, high=100.0, low=100.0, close=100.0)
        for i in range(ATR_PERIOD + 1)
    ]
    assert average_true_range(bars, period=ATR_PERIOD) is None


# ---------------------------------------------------------------------------
# end to end over minute bars


def test_atr_from_minute_bars_end_to_end():
    """0.6-wide buckets closing at their midpoint, no gaps: ATR is 0.6.

    0.6 is not the period, not the bucket size, not the stop multiple.
    """
    specs = _flat_specs(ATR_PERIOD + 1, high=100.6, low=100.0, close=100.3)
    bars = _minute_bars(specs)
    now = (ATR_PERIOD + 1) * BUCKET
    atr = atr_from_minute_bars(bars, now_epoch=now)
    assert atr is not None
    assert round(atr, 10) == 0.6


def test_a_session_gap_yields_none_rather_than_a_gap_inflated_atr():
    """A break in the bucket run must not be papered over.

    The same data with one bucket's minutes removed leaves a hole; the trailing
    run is then shorter than ``ATR_PERIOD + 1`` and the answer is ``None``. With
    the hole filled the identical call returns a number, so the ``None`` is the
    contiguity rule.
    """
    specs = _flat_specs(ATR_PERIOD + 2, high=100.6, low=100.0, close=100.3)
    bars = _minute_bars(specs)
    now = (ATR_PERIOD + 2) * BUCKET
    assert atr_from_minute_bars(bars, now_epoch=now) is not None

    hole_end = 3 * BUCKET
    gapped = [b for b in bars if not (hole_end - BUCKET < b.epoch <= hole_end)]
    assert atr_from_minute_bars(gapped, now_epoch=now) is None


def test_no_bars_at_all_is_none():
    assert atr_from_minute_bars([], now_epoch=10 * BUCKET) is None


def test_the_shipped_lookback_is_fourteen_fifteen_minute_buckets():
    """The one place the constants themselves are the subject.

    Every other test above derives its fixture from ``ATR_PERIOD`` on purpose —
    they pin the windowing RULE, so the period stays a tunable rather than a
    value baked into the suite. That leaves the shipped choice unguarded, so it
    is asserted once, here: 14 periods over 15-minute buckets = 3.5 hours of
    lookback, which is the figure the module docstring and the sprint plan both
    quote. Changing it must be a deliberate edit, not a drive-by.
    """
    assert ATR_PERIOD == 14
    assert ATR_BUCKET_MINUTES == 15
    assert ATR_PERIOD * ATR_BUCKET_MINUTES / 60 == 3.5
