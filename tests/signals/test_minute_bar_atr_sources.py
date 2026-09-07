"""``MinuteBarATR`` must state which tape it wants (#153, half B).

The bar series is fed from two tapes. Live template-250 frames arrive minute by
minute; history replay heals a tail gap by upserting replayed bars straight into
the same in-memory series (``feeds/bars/feed.py:293-306``), before any database
write. So the ATR that sets a live stop can be computed over a mixture of the
two, and until now it had no way to tell them apart: ``Bar`` carried no
provenance, and ``source`` existed only as a column on the stored row.

Measured in production on 2026-08-10 at one instant, through these same
production functions:

    product   total   live   history   ATR(all)   ATR(live only)
    ESU6        331    331         0       4.23             4.23
    GCZ6        330    330         0       8.95             8.95
    NQU6        333    138       195      41.77             None

ES and GC are the control: pure live, and the two views agree exactly. NQ is the
defect, live in production at the time of measurement. The mechanism is
**sufficiency, not value shift** — 138 live bars are short of the ``period + 1``
buckets the function requires, so the healed bars are not distorting the number,
they are the reason a number exists at all. These tests pin that mechanism
rather than a magnitude.

Tape names are written as literals here, never imported from the module under
test, so the module's own constants stay falsifiable — the same rule
``test_geometry_atr.py`` states for the ATR constants.
"""

from __future__ import annotations

import pytest

from booksmart.feeds.bars.series import Bar, BarSeries
from booksmart.signals.geometry import ATR_PERIOD, ATR_REASONS, MinuteBarATR

BUCKET_SECONDS = 15 * 60
BARS_PER_BUCKET = 15
# Aligned to a bucket boundary so every generated bucket is whole.
NOW = 1_699_999_200

# One short of ``ATR_PERIOD + 1``, so a tape holding only this many buckets
# cannot produce an ATR on its own however clean it is.
SHORT_OF_PERIOD = ATR_PERIOD - 4

# How far behind ``now`` the stale-tape test puts the live tape. One bucket:
# comfortably past a 180s staleness threshold, and small enough that the tape
# still holds more than ``ATR_PERIOD + 1`` whole buckets inside the lookback
# window. See that test's docstring for why the size matters.
STALE_BY = BUCKET_SECONDS


def _bucket(end_epoch: int, *, source: str, high: float, low: float, close: float) -> list[Bar]:
    """One whole 15-minute bucket of minute bars carrying ``source``.

    ``end_epoch`` is the instant the bucket ENDS, which is a wall clock rather
    than a label: minute bars are keyed at the minute they OPEN, so the bucket
    ending at ``e`` holds the bars keyed ``e - 900`` through ``e - 60`` and the
    aggregation labels it ``e - 900``. Keying the last bar at ``e`` itself would
    push it into the NEXT grid bucket and leave this one 14 bars wide.

    The extremes sit on the bucket's first minute and the close on its last, so
    the aggregate of the bucket is exactly ``(high, low, close)``.
    """
    out: list[Bar] = []
    for minute in range(BARS_PER_BUCKET):
        epoch = end_epoch - BUCKET_SECONDS + minute * 60
        if minute == 0:
            price = (high + low) / 2
            bar_high, bar_low, bar_close = high, low, price
        elif minute == BARS_PER_BUCKET - 1:
            bar_high = bar_low = bar_close = close
        else:
            mid = (high + low) / 2
            bar_high = bar_low = bar_close = mid
        out.append(
            Bar(
                epoch=epoch,
                open=bar_close,
                high=bar_high,
                low=bar_low,
                close=bar_close,
                volume=100,
                bid_volume=40,
                ask_volume=60,
                num_trades=10,
                source=source,
            )
        )
    return out


def _series(sources: list[str], *, newest_end: int = NOW) -> BarSeries:
    """A series of ``len(sources)`` contiguous buckets, oldest first.

    Each bucket's range widens slightly with its index so the true ranges are
    not all identical and an averaged result is not trivially degenerate.
    """
    series = BarSeries(maxlen=10_000)
    count = len(sources)
    for index, source in enumerate(sources):
        end = newest_end - (count - 1 - index) * BUCKET_SECONDS
        base = 2000.0 + index
        for bar in _bucket(
            end, source=source, high=base + 3 + index * 0.1, low=base - 3, close=base
        ):
            series.upsert(bar)
    return series


def _series_with_missing(present: list[int], *, newest_end: int = NOW) -> BarSeries:
    """Live buckets at the given slot offsets back from ``newest_end``.

    Slot 0 ends at ``newest_end``; a slot absent from ``present`` is a hole.
    """
    series = BarSeries(maxlen=10_000)
    for slot in present:
        base = 2000.0 + slot
        for bar in _bucket(
            newest_end - slot * BUCKET_SECONDS,
            source="live",
            high=base + 3 + slot * 0.1,
            low=base - 3,
            close=base,
        ):
            series.upsert(bar)
    return series


def test_sources_is_required_so_every_caller_states_its_tape():
    """No default: a caller that does not say which tape it wants cannot build one.

    The item is explicit that the right tape differs per consumer, so inheriting
    a blanket policy is the bug, not the convenience.

    The series is built OUTSIDE the raises block on purpose. Built inside, a
    ``TypeError`` from the bar construction itself would satisfy the assertion
    and the test would pass while proving nothing about the argument.
    """
    series = _series(["live"])

    with pytest.raises(TypeError):
        MinuteBarATR(series)


def test_bar_source_is_required_so_no_construction_site_inherits_a_tape():
    """``Bar`` must refuse to be built without its provenance.

    The filter above can only be as good as the label, and a default would put
    every future construction site on one blanket policy without anyone choosing
    it. That is the same defect one layer down, and it is the one that would be
    hardest to see: bars would simply arrive tagged with whatever the default is.

    The positive control runs first and from the same kwargs, so the ``TypeError``
    below can only be about the missing field and not about the rest of the call.
    """
    fields = {
        "epoch": NOW,
        "open": 2000.0,
        "high": 2001.0,
        "low": 1999.0,
        "close": 2000.5,
        "volume": 100,
        "bid_volume": 40,
        "ask_volume": 60,
        "num_trades": 10,
    }

    assert Bar(**fields, source="live").source == "live"

    with pytest.raises(TypeError):
        Bar(**fields)


def test_healed_bars_are_excluded_from_a_live_only_atr():
    """The production NQ case: healed bars are what push the series over the bar.

    The live tape alone holds fewer than ``ATR_PERIOD + 1`` buckets, so a
    live-only ATR must refuse. Pooling the healed buckets in produces a number,
    and that number is reached only by counting replayed history as live tape.
    """
    sources = ["history"] * (ATR_PERIOD + 1) + ["live"] * SHORT_OF_PERIOD
    series = _series(sources)

    live_only = MinuteBarATR(series, sources=("live",)).atr_points(now_epoch=NOW)
    pooled = MinuteBarATR(series, sources=("live", "history")).atr_points(now_epoch=NOW)

    assert live_only is None
    assert pooled is not None and pooled > 0


def test_pure_live_series_is_unaffected_by_filtering():
    """The ES/GC control: with no healed bars present, the filter changes nothing.

    Built from the same producer as the defect case with only its tape labels
    changed, so a filter that quietly dropped good bars would fail here.
    """
    series = _series(["live"] * (ATR_PERIOD + 4))

    live_only = MinuteBarATR(series, sources=("live",)).atr_points(now_epoch=NOW)
    pooled = MinuteBarATR(series, sources=("live", "history")).atr_points(now_epoch=NOW)

    assert live_only is not None
    assert live_only == pooled


def test_staleness_is_measured_on_the_requested_tape():
    """A fresh healed bar must not make a stale live tape look current.

    Staleness asks "is the tape I am about to compute over still arriving". If
    it reads the series' newest bar regardless of provenance, a heal that has
    just written a bar at ``now`` certifies a live tape whose own newest bar is
    an hour old, and the ATR is then computed from stale prices.

    ``STALE_BY`` is one bucket, not an hour, and the mutation pass is why. The
    lookback window is ``ATR_PERIOD + 3`` buckets wide, so pushing the live tape
    an hour back left only 13 whole buckets inside it against the 15 the average
    requires. ``None`` then came from insufficiency and the guard was never
    reached: the assertion below held with the guard mutated away. One bucket of
    lag is past a 180s threshold while still leaving 16 buckets in-window, so the
    guard is the only thing that can produce the ``None``.
    """
    # Live buckets, sufficient in number, but lagging ``now``.
    sources = ["live"] * (ATR_PERIOD + 4)
    series = _series(sources, newest_end=NOW - STALE_BY)
    # One healed bucket landing right at now.
    for bar in _bucket(NOW, source="history", high=2100.0, low=2094.0, close=2097.0):
        series.upsert(bar)

    stale_live = MinuteBarATR(series, sources=("live",), staleness_s=180.0)
    # The control. Same series, same tape, same window, one variable moved: a
    # threshold the lag clears. Without it a ``None`` caused by too few buckets
    # would satisfy the assertion below and the guard would again be untested.
    tolerant = MinuteBarATR(series, sources=("live",), staleness_s=STALE_BY * 2)

    assert stale_live.atr_points(now_epoch=NOW) is None
    assert tolerant.atr_points(now_epoch=NOW) is not None


def test_staleness_counts_the_minute_the_newest_bar_covers():
    """A bar keyed ``e`` reports tape through ``e + 60``, not through ``e``.

    So a tape whose newest LABEL is 960s behind ``now`` is only 900s behind the
    market, and a 900s threshold must admit it. Measuring the age from the label
    alone silently tightens every configured ``staleness_s`` by a minute, which
    on the shipped 180s setting means the ATR goes dark two minutes after the
    last bar rather than three.

    The live tape is one whole bucket behind, so it stays on the 900s grid and
    keeps more than ``ATR_PERIOD + 1`` whole buckets inside the lookback window —
    the ``None`` in the second arm can only come from the guard, which is the
    trap the sibling test above documents.
    """
    series = _series(["live"] * (ATR_PERIOD + 4), newest_end=NOW - STALE_BY)

    # Newest live bar is keyed NOW - 960 and covers through NOW - 900.
    at_threshold = MinuteBarATR(series, sources=("live",), staleness_s=900.0)
    just_past = MinuteBarATR(series, sources=("live",), staleness_s=899.0)

    assert at_threshold.atr_points(now_epoch=NOW) is not None
    assert just_past.atr_points(now_epoch=NOW) is None


def test_empty_sources_is_rejected_rather_than_silently_returning_nothing():
    """``sources=()`` asks for no tape at all, which can only ever be a caller bug.

    Without this it degrades to ``None`` forever, which reads exactly like a
    thin feed and would be diagnosed as one.
    """
    with pytest.raises(ValueError):
        MinuteBarATR(_series(["live"]), sources=())


# atr_reading: which fault produced the absent number (D520).


def test_an_empty_series_reports_no_series():
    """An empty series is a different fault from a tape with no matching bar.

    NO_SERIES says the feed has delivered nothing at all. NO_BARS below says it
    has delivered, but nothing from the tape this reader asked for, which is a
    filter result rather than a feed outage.
    """
    reading = MinuteBarATR(BarSeries(maxlen=10), sources=("live",)).atr_reading(now_epoch=NOW)

    assert reading.points is None
    assert reading.reason == "NO_SERIES"


def test_a_history_only_series_reports_no_bars_for_a_live_read():
    """The tape filter, not the feed, is what emptied the window.

    This is the NQ case of 2026-08-10 reduced to the healed bars alone: the
    series is full and a live-only reader still has nothing to average.
    """
    series = _series(["history"] * (ATR_PERIOD + 4))

    reading = MinuteBarATR(series, sources=("live",)).atr_reading(now_epoch=NOW)

    assert reading.points is None
    assert reading.reason == "NO_BARS"


def test_a_stale_live_tape_reports_stale_and_not_thin():
    """A lagging live tape reports STALE, and the control proves the guard ran.

    Same construction as ``test_staleness_is_measured_on_the_requested_tape``
    and for the reason its docstring gives: without the tolerant arm a ``None``
    caused by too few buckets satisfies the strict assertion, the guard is never
    reached, and the reason would read THIN.
    """
    series = _series(["live"] * (ATR_PERIOD + 4), newest_end=NOW - STALE_BY)
    for bar in _bucket(NOW, source="history", high=2100.0, low=2094.0, close=2097.0):
        series.upsert(bar)

    strict = MinuteBarATR(series, sources=("live",), staleness_s=180.0)
    tolerant = MinuteBarATR(series, sources=("live",), staleness_s=STALE_BY * 2)

    strict_reading = strict.atr_reading(now_epoch=NOW)
    tolerant_reading = tolerant.atr_reading(now_epoch=NOW)

    assert strict_reading.points is None
    assert strict_reading.reason == "STALE"
    assert tolerant_reading.points is not None
    assert tolerant_reading.reason is None


def test_too_few_buckets_report_thin():
    """One bucket short of what the average needs, with nothing missing.

    THIN is the sufficiency fault: every bucket the tape holds is contiguous and
    current, there are simply not enough of them.
    """
    series = _series(["live"] * ATR_PERIOD)

    reading = MinuteBarATR(series, sources=("live",)).atr_reading(now_epoch=NOW)

    assert reading.points is None
    assert reading.reason == "THIN"


def test_a_hole_in_a_sufficient_window_reports_gap():
    """Enough buckets, but the newest run is broken, so the average is refused.

    Exactly ``ATR_PERIOD + 1`` buckets are present, which is the boundary the
    two reasons meet on: one fewer and the same series is honestly THIN, so a
    count comparison weakened from ``>=`` to ``>`` mislabels this case.
    """
    series = _series_with_missing([slot for slot in range(16) if slot != 5])

    reading = MinuteBarATR(series, sources=("live",)).atr_reading(now_epoch=NOW)

    assert reading.points is None
    assert reading.reason == "GAP"


def test_a_flat_series_reports_degenerate():
    """A tape that never moved averages to zero, which is not a stop distance.

    The window is complete, contiguous and current. What fails is the number, so
    the reason has to separate a read that could not run from one that ran and
    produced nothing usable.
    """
    series = BarSeries(maxlen=10_000)
    for slot in range(ATR_PERIOD + 1):
        for bar in _bucket(
            NOW - slot * BUCKET_SECONDS,
            source="live",
            high=2000.0,
            low=2000.0,
            close=2000.0,
        ):
            series.upsert(bar)

    reading = MinuteBarATR(series, sources=("live",)).atr_reading(now_epoch=NOW)

    assert reading.points is None
    assert reading.reason == "DEGENERATE"


class _WedgedSeries:
    """A series whose read raises, standing in for a torn or swapped buffer."""

    def latest(self):
        raise RuntimeError("series read failed")


def test_a_wedged_series_reports_error_and_does_not_raise():
    """The edge still never raises, and it says that it swallowed something.

    ERROR is the one reason that is about this module rather than about the
    tape, so a run of it in the record is a defect report and not a feed report.
    """
    atr = MinuteBarATR(_WedgedSeries(), sources=("live",))

    reading = atr.atr_reading(now_epoch=NOW)

    assert reading.points is None
    assert reading.reason == "ERROR"
    assert atr.atr_points(now_epoch=NOW) is None


def test_atr_points_returns_exactly_the_reading_points():
    """The old seam is the new one's ``points`` and nothing else.

    Three test doubles and every shipped caller still read ``atr_points``, and
    the orchestrator swallows whatever it raises, so a delegate returning the
    reason instead would take the ATR dark with no error anywhere.
    """
    healthy = MinuteBarATR(_series(["live"] * (ATR_PERIOD + 4)), sources=("live",))
    no_tape = MinuteBarATR(_series(["history"] * (ATR_PERIOD + 4)), sources=("live",))

    assert healthy.atr_points(now_epoch=NOW) is not None
    assert healthy.atr_points(now_epoch=NOW) == healthy.atr_reading(now_epoch=NOW).points
    assert no_tape.atr_points(now_epoch=NOW) is None
    assert no_tape.atr_points(now_epoch=NOW) == no_tape.atr_reading(now_epoch=NOW).points


def test_every_atr_reason_is_a_nonempty_string():
    """One home for the vocabulary, so a query over the persisted column reads.

    An empty or non-string member would persist as a value no query can name.
    The roster size is deliberately NOT pinned here: it would break on every
    reason added and pins nothing anyone observes. Two constants collapsing onto
    one string is caught where it is observable instead, since each of the nine
    literals is asserted at a behaviour seam somewhere in the suite.
    """
    assert all(isinstance(reason, str) and reason for reason in ATR_REASONS)
