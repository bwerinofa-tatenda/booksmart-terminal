"""Shared types: enums, dataclasses, and event definitions used across the system."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

# ── Core Enums ──────────────────────────────────────────────────────────────


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class AIProvider(str, Enum):
    CLAUDE = "claude"
    GROK = "grok"
    GEMINI = "gemini"
    OPENROUTER = "openrouter"


class ConnectionState(str, Enum):
    DISCONNECTED = "DISCONNECTED"
    CONNECTING = "CONNECTING"
    AUTHENTICATING = "AUTHENTICATING"
    CONNECTED = "CONNECTED"
    SUBSCRIBING = "SUBSCRIBING"
    STREAMING = "STREAMING"
    RECONNECTING = "RECONNECTING"
    BACKOFF = "BACKOFF"
    FATAL = "FATAL"


class DetectionMethod(str, Enum):
    THRESHOLD = "THRESHOLD"
    BOCPD = "BOCPD"
    HYBRID = "HYBRID"
    CUMULATIVE = "CUMULATIVE"
    MANUAL = "MANUAL"
    AUTO = "AUTO"


class SignalStatus(str, Enum):
    ACTIVE = "ACTIVE"
    CONFIRMED = "CONFIRMED"
    INVALIDATED = "INVALIDATED"
    CLOSED = "CLOSED"


class UpdateType(str, Enum):
    CONFIRMATION = "CONFIRMATION"
    INVALIDATION = "INVALIDATION"
    TARGET_HIT = "TARGET_HIT"
    STOP_HIT = "STOP_HIT"


class HedgingDirection(str, Enum):
    STRONG_BULLISH = "STRONG_BULLISH"
    BULLISH = "BULLISH"
    NEUTRAL = "NEUTRAL"
    BEARISH = "BEARISH"
    STRONG_BEARISH = "STRONG_BEARISH"


class HedgingRegime(str, Enum):
    MEAN_REVERSION = "MEAN_REVERSION"
    MOMENTUM = "MOMENTUM"


class HolidayType(str, Enum):
    CLOSED = "CLOSED"
    EARLY_CLOSE = "EARLY_CLOSE"
    LOW_LIQUIDITY = "LOW_LIQUIDITY"


class SignalHorizon(str, Enum):
    """Effective observation horizon of an indicator event.

    Downstream consumers (Telegram formatters, context engine, AI prompts)
    use this to weight evidence: TACTICAL events are sub-1-minute reads
    (noise-prone); SESSION events span 1-30 minutes (the meat of intraday
    flow); STRUCTURAL events reflect 30-minute-plus observations (regime
    shifts, key levels, persistent programs).
    """

    TACTICAL = "TACTICAL"
    SESSION = "SESSION"
    STRUCTURAL = "STRUCTURAL"


def classify_horizon(window_seconds: float) -> SignalHorizon:
    """Categorise a window length (in seconds) into a `SignalHorizon`.

    Bounds:
        - < 60s (1 min)               → TACTICAL
        - 60s..1800s (1..30 min)      → SESSION
        - > 1800s                     → STRUCTURAL
    """
    if window_seconds < 60:
        return SignalHorizon.TACTICAL
    if window_seconds <= 1800:
        return SignalHorizon.SESSION
    return SignalHorizon.STRUCTURAL



@dataclass(frozen=True)
class Instrument:
    symbol: str  # e.g., "GCM5" (Gold June 2025)
    exchange: str  # e.g., "COMEX"
    tick_size: float  # e.g., 0.10 for gold
    tick_value: float  # e.g., 10.0 for gold ($10 per tick)
    multiplier: int  # e.g., 100 (oz per contract)


# Pre-defined instruments
GOLD = Instrument(
    symbol="GCM5",
    exchange="COMEX",
    tick_size=0.10,
    tick_value=10.0,
    multiplier=100,
)

ES = Instrument(symbol="ESM5", exchange="CME", tick_size=0.25, tick_value=12.50, multiplier=50)

NQ = Instrument(symbol="NQM5", exchange="CME", tick_size=0.25, tick_value=5.00, multiplier=20)


# ── Market Data Events ──────────────────────────────────────────────────────


@dataclass
class TradeEvent:
    """A single executed trade."""

    instrument: str
    exchange_timestamp: datetime
    price: float
    volume: int
    side: Side
    trade_id: str = ""


@dataclass
class OrderBookEvent:
    """An individual MBO order book update."""

    instrument: str
    timestamp: datetime
    order_id: str
    action: str  # ADD, MODIFY, DELETE
    side: str  # BUY, SELL
    price: float
    size: int


@dataclass
class BBOEvent:
    """Best Bid/Offer update."""

    instrument: str
    timestamp: datetime
    bid: float
    bid_size: int
    ask: float
    ask_size: int


@dataclass
class OrderBookSnapshot:
    """Aggregated order book MBP update.

    Emitted by feeds that provide Market-By-Price data rather than
    order-level (MBO) updates. Payload can represent a full image,
    grouped delta batch, or control update (e.g., clear/no-book).
    """

    instrument: str
    timestamp: datetime
    bids: list[tuple[float, int]]  # [(price, size), ...] sorted best-first
    asks: list[tuple[float, int]]  # [(price, size), ...] sorted best-first
    update_type: int = 0  # Rithmic OrderBook.UpdateType (0 = unspecified)


# ── Order Book Data Types ───────────────────────────────────────────────────


@dataclass
class Order:
    order_id: str
    price: float
    size: int
    side: str
    sequence: int
    timestamp: datetime


@dataclass
class AggregatedLevel:
    price: float
    side: str
    total_size: int
    order_count: int


@dataclass
class BBO:
    bid: float
    bid_size: int
    ask: float
    ask_size: int
    timestamp: datetime


# ── Indicator Events ────────────────────────────────────────────────────────


@dataclass
class AbsorptionEvent:
    """Emitted when absorption is detected at a price level."""

    instrument: str
    timestamp: datetime
    price_level: float
    volume: int
    side: Side
    time_window_ms: int
    aggressor_trades: int
    first_trade_time: datetime
    last_trade_time: datetime
    detection_method: str
    threshold_used: int | None = None
    price_impact: float | None = None
    # Horizon metadata — downstream consumers weight evidence by these.
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    window_seconds: float = 60.0  # default 1-minute accumulation window
    sample_count: int = 0  # aggressor_trades when emitted
    age_seconds: float = 0.0
    window_fill_pct: float = 1.0
    volume_delta_ratio: float | None = None
    measurement_windows_minutes: tuple[int, ...] = field(default_factory=tuple)
    outcome: str = "HELD"
    displacement_ticks: float = 0.0
    confirmation_window_s: float = 0.0
    one_sided: bool = False
    refill_ratio: float | None = None
    aggressor_side: Side = Side.BUY
    absorbing_side: Side | None = None
    peak_displacement_ticks: float = 0.0
    # Base rate for this level: one-sided bursts that died here earlier in the
    # session without emitting anything, counted before this event. Lets a
    # reader weight the outcome against the level's own silent history, which
    # is the half no event stream shows.
    prior_fizzles_at_level: int = 0


@dataclass
class SweepEvent:
    """Emitted when aggressive flow overwhelms passive orders at a price level."""

    instrument: str
    timestamp: datetime
    price_level: float
    volume: int
    side: Side
    time_window_ms: int
    aggressor_trades: int
    first_trade_time: datetime
    last_trade_time: datetime
    detection_method: str  # "IMPACT" or "RATIO"
    price_impact: float | None = None
    volume_delta_ratio: float = 0.0
    threshold_used: int | None = None
    displacement_ticks: float = 0.0
    outcome: str = "BROKEN"
    one_sided: bool = True
    confirmation_window_s: float = 0.0


@dataclass
class FlowAbsorptionEvent:
    """High one-sided flow that was not rewarded by price (directional return < floor)."""

    instrument: str
    timestamp: datetime
    detection_method: str  # "FLOW_DELTA" | "LARGE_TRADE_FT"
    timeframe: str  # "5m" | "10m"
    window_seconds: int  # 300 | 600
    side: Side  # aggressor side
    returns_points: float
    directional_return_points: float
    returns_floor_points: float
    delta: int | None = None  # signed window delta (FLOW_DELTA only)
    delta_threshold: int = 0  # FLOW_DELTA: delta floor; LARGE_TRADE_FT: FT volume threshold
    ft_volume_total: int | None = None
    originating_trade_id: str | None = None
    signal_horizon: SignalHorizon = SignalHorizon.SESSION


@dataclass
class DeltaUpdate:
    """Emitted every second with current delta state across all timeframes.

    NOTE: ``session_cvd`` holds the CVD for the current 4-session window
    (ASIA / SYDNEY / LONDON / NEW_YORK), reset on each session boundary. The DB
    column it is persisted to was renamed to ``window_cvd`` in migration 0016.

    ``killzone_cvd`` / ``full_session_cvd`` are the frontend-v2 explicit CVD
    fields (plan §4.3, additive/defaulted). ``killzone_cvd`` is the current
    4-session (killzone) window CVD (= the legacy ``session_cvd`` value);
    ``full_session_cvd`` is the running trading-day total that survives killzone
    boundaries and resets once per day at the SYDNEY open. The legacy
    ``session_cvd`` wire field is untouched (byte-identical for the old client).
    """

    instrument: str
    timestamp: datetime
    timeframes: dict[str, dict[str, Any]] = field(default_factory=dict)
    session_cvd: int = 0
    killzone_cvd: int = 0
    full_session_cvd: int = 0


# ── Connection / Feed Events ───────────────────────────────────────────────


@dataclass
class ConnectionStateChanged:
    old_state: ConnectionState
    new_state: ConnectionState
    timestamp: datetime


@dataclass
class FeedDisconnected:
    reason: str
    timestamp: datetime


@dataclass
class FeedReconnected:
    warm_up_until: datetime
    timestamp: datetime


@dataclass
class FeedAlert:
    message: str
    severity: str = "warning"  # "info", "warning", "error", "critical"
    timestamp: datetime | None = None


# ── Options / Hedging Events ────────────────────────────────────────────────


@dataclass
class OptionsUpdate:
    """Emitted after each options snapshot is fetched and processed."""

    symbol: str
    timestamp: datetime
    snapshot_id: int | None = None


@dataclass
class HedgingPressureUpdate:
    """Emitted after hedging pressure is computed."""

    symbol: str
    timestamp: datetime
    score: float
    direction: HedgingDirection
    regime: HedgingRegime
    regime_intensity: float = 0.0
    call_wall_strike: float = 0.0
    put_wall_strike: float = 0.0
    narrative: str = ""
    gex_regime_score: float = 0.0
    wall_gravity: float = 0.0
    zero_gamma_score: float = 0.0
    pc_trend_score: float | None = 0.0
    oi_shift_score: float = 0.0


# ── Market Holiday Events ───────────────────────────────────────────────────


@dataclass
class MarketHolidayEvent:
    """Emitted for each market holiday to be displayed on the chart."""

    date: str  # "YYYY-MM-DD"
    name: str  # e.g., "Good Friday"
    type: str  # e.g., "CLOSED", "EARLY_CLOSE", "LOW_LIQUIDITY"
    reason: str  # e.g., "US markets closed for Good Friday"
    exchange: str = ""  # Optional exchange identifier


# ── Calendar Events ─────────────────────────────────────────────────────────


@dataclass
class CalendarEvent:
    event_name: str
    country: str
    impact: int
    event_time: datetime | None = None
    minutes_until: int = 0


# ── Contract Roll Events ─────────────────────────────────────────────────────


@dataclass
class ContractRollEvent:
    """Emitted when the feed rolls from one futures contract to the next."""

    old_instrument: str  # e.g., "GCJ6:COMEX"
    new_instrument: str  # e.g., "GCM6:COMEX"
    timestamp: datetime
    days_before_expiry: int = 0


# ── Signal Events ───────────────────────────────────────────────────────────


@dataclass
class LiquidityKeyLevelEvent:
    """Emitted when a persistent liquidity zone is identified or disappears."""

    instrument: str
    timestamp: datetime
    price_zone: float
    zone_width_ticks: int
    avg_volume: int
    role: str  # "support" / "resistance" / "unknown"
    event_type: str  # "NEW_LEVEL" / "LEVEL_REMOVED" / "LEVEL_STRENGTHENED"
    persistence_pct: float
    distance_ticks: int
    bucket_start: float | None = None
    bucket_end: float | None = None
    signal_horizon: SignalHorizon = SignalHorizon.STRUCTURAL
    window_seconds: float = 3600.0
    sample_count: int = 0


@dataclass
class LiquidityMarkerEvent:
    """Emitted per price level at the end of each observation window.

    Aggregates sub-comparison events within the window to produce a single
    event per active price level. ``dominant`` indicates whether stacking or
    pulling sub-events were more frequent; ``order_count`` is the number of
    individual sub-events observed.
    """

    instrument: str
    timestamp: datetime
    price_level: float
    event_type: str  # "STACKING" / "PULLING" (same as dominant)
    side: str  # "BUY" (below mid) / "SELL" (above mid) — derived from price position
    volume_delta: int
    volume_before: int
    volume_after: int
    at_key_level: bool
    mid_price: float | None = None
    """The mid ``side`` was derived from, so the label can be re-derived later.

    Optional to match the nullable column added by migration 0030, and because
    rows written before that column existed can never have it. In this table
    NULL already means "the mid at that moment is unrecoverable", so an absent
    value carries the same meaning here as it does in the database.
    """
    order_count: int = 0
    stacking_count: int = 0
    pulling_count: int = 0
    dominant: str = "STACKING"
    implication: str = ""  # "BULLISH" / "BEARISH" / "NEUTRAL" — see marker_state
    bucket_start: float | None = None
    bucket_end: float | None = None
    mbo_add_count: int = 0
    mbo_delete_count: int = 0
    mbo_modify_count: int = 0
    size_bucket: str = "MEDIUM"
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    window_seconds: float = 60.0
    # There is deliberately no sample_count here. It counted MBO events, which
    # F14 stopped delivering to this book, and repointing it onto the level
    # changes only duplicated order_count. The persisted column stays, so its
    # NULL on every new row is what tells the two schemes apart in a query.
    trade_count: int = 0
    """Prints at this price inside the window, snapped to the tick grid.

    F16 splits PULLING-near on this: a level that went away with trades against
    it was consumed, one that went away with none was cancelled, and the two
    carry opposite directions. Zero is a real reading, not "unknown".
    """
    traded_volume: int = 0
    """Contracts traded at this price inside the window.

    Carried alongside the count because absorption is a size question: a count
    alone cannot tell one lot from a five-hundred-lot sweep.
    """
    marker_state: str = ""
    """F16's five-state reading: which of the five this event is.

    One of MAGNET_TARGET, DEFENDED_LEVEL, INTEREST_FADING, PULL_UNFILLED,
    ABSORPTION (``indicators/liquidity/dynamics.py``). It sits beside
    ``implication`` rather than replacing it because neither recovers the other.
    Two states publish NEUTRAL and they are different events: a far stack names a
    target at its own price, a far pull carries nothing. A consumer reading only
    ``implication`` cannot tell those apart.

    Empty means the four-way sign flip wrote this event, which is also what a
    NULL column means on a row written before the mapping shipped.
    """
    distance_ticks: int | None = None
    """Ticks from the mid to this level, the near/far input to the state.

    Persisted because the near/far cut is unrecoverable once the mid has moved:
    the mid a marker was judged against is not the mid at read time.

    It is half of what a stored row needs, not the whole of it. Recomputing the
    state also needs the threshold this was compared against, which is
    ``near_max_ticks`` below.
    """
    near_max_ticks: int | None = None
    """The threshold ``distance_ticks`` was tested against, from live config.

    The two together are what make a stored row re-labelable, and the threshold
    is the half that is easy to assume and wrong to assume. It is per-product
    config, ES 32 / NQ 250 / GC 100, on a bind mount, so it differs between
    products inside one query and moves on a container restart with no code
    change. A reader that applies today's config to an older row silently
    re-labels it.

    ``None`` means the event predates the field and its cut is not recoverable.
    """


@dataclass
class ValueAreaAcceptanceEvent:
    """Price left the value area and STAYED, on the Q-VP.1 prior.

    Acceptance is consecutive closes outside the edge plus volume built, and
    both halves are required. One close is a poke however much size goes through
    it, and two quiet closes are a drift rather than a decision.

    Not to be confused with the excursion state the context engine publishes.
    ``excursion_started_at`` / ``excursion_extreme`` / ``excursion_side`` exist
    so construction's ``VALUE_EXCURSION_FADE`` can fade the move on the premise
    that price is coming back. This event is the opposite reading of the same
    geometry, so a consumer that treated them as interchangeable would trade the
    wrong way round.

    ``min_closes`` and ``min_volume`` are the prior that was in force when this
    fired, carried on the event rather than looked up later. The numbers shipped
    with the design are stated priors, not measurements, and DE-7 fits them from
    replay; a fitted parameter cannot be back-tested against a log that only
    recorded the events the old parameter produced.

    The reaction machine keeps its own 120 s / 150-contract acceptance gate for
    the S1-S6 patterns. VP.1 rules that gate is not unified away by this one.
    """

    instrument: str
    timestamp: datetime
    side: str  # "above" (past VAH) / "below" (past VAL)
    edge_price: float
    close_price: float
    consecutive_closes: int
    volume_outside: int
    value_area_low: float
    value_area_high: float
    min_closes: int = 0
    min_volume: int = 0
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    window_seconds: float = 60.0


@dataclass
class ValueAreaExcursionEvent:
    """The two ends of a value-area excursion that ValueAreaAcceptanceEvent
    cannot express: the run STARTED, and the run ended without being accepted.

    Acceptance is the middle of a three-part lifecycle and it was the only part
    published. That is enough to alert on and not enough to measure: a base rate
    needs the denominator, so P3's BREAK_ACCEPT episode has to know when an
    excursion began and when one died, not only when one succeeded.

    The alternative was to let the episode detector re-derive both from the trade
    tape, which would have put the VP.1 geometry in two places. DE-7 fits one
    parameter set from replay, and it cannot do that against two producers that
    are free to disagree, so the tracker that owns the prior owns all three
    events.

    ``kind`` is STARTED or REJECTED, and REJECTED means the run ended WITHOUT
    reaching the prior. A run that was accepted and later comes back inside
    publishes nothing here, because calling that a rejection would make the word
    mean two opposite things in one column. Its end is a decay question, which is
    the ledger's (P4).

    ``edge_price`` is the edge the run ANCHORED to when it started, not the edge
    as it stands now. The value area moves minute to minute, so the anchor is the
    only price both events can agree on, and it is what the episode records as
    its level.

    ``value_area_low`` / ``value_area_high`` are nullable for one real case: the
    profile can fall below its participation floor mid-run and publish no
    boundary at all, which ends the run. There is no honest number to put there,
    and inventing the last known pair would be a measurement the tape never made.
    """

    instrument: str
    timestamp: datetime
    kind: str  # "STARTED" / "REJECTED"
    side: str  # "above" (past VAH) / "below" (past VAL)
    edge_price: float
    close_price: float
    closes: int
    volume_outside: int
    value_area_low: float | None = None
    value_area_high: float | None = None
    min_closes: int = 0
    min_volume: int = 0
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    window_seconds: float = 60.0


@dataclass
class LiquidityStateTransitionEvent:
    """Emitted when a level's F16 marker state CHANGES, and only then.

    ``LiquidityMarkerEvent.marker_state`` says what a level is right now, which
    is a level a consumer has to poll. This says when the reading changed, which
    is the half that is tradeable: DEFENDED_LEVEL to ABSORPTION is a defence that
    started getting eaten, and MAGNET_TARGET to DEFENDED_LEVEL is a far target
    price walked up to and found defended. Neither is recoverable from a single
    marker, so without this every consumer keeps its own per-price history and
    they drift apart.

    Deliberately a separate event rather than a flag on the marker. The two have
    different rates by design: markers arrive on every flush a level is active
    in, transitions only on the flushes where the label moved, and collapsing
    them would put a consumer that wants the change back to filtering a stream
    where the overwhelming majority of events are repeats.

    Shaped after ``LevelReactionEvent``, which pairs ``state`` with
    ``previous_state`` for the same reason one layer up.
    """

    instrument: str
    timestamp: datetime
    price_level: float
    state: str
    previous_state: str
    implication: str = ""
    previous_implication: str = ""
    """Carried so a consumer learns the direction flipped without re-running the
    classifier. Two states publish NEUTRAL for different reasons, so the state
    pair alone does not give it."""
    dominant: str = "STACKING"
    distance_ticks: int | None = None
    near_max_ticks: int | None = None
    mid_price: float | None = None
    """The geometry the new state was decided by, the same three fields
    migrations 0030, 0032 and 0033 added to the marker row and for the same
    reason: the near/far cut is unrecoverable once the mid has moved, so a stored
    transition is only re-labelable if it carries the mid and the cut it was
    judged against. DE-6 then re-labelled 4,917 stored rows at a second, tighter
    threshold without replaying a tape, which is the whole point of keeping
    them."""
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    window_seconds: float = 60.0


@dataclass
class LiquidityRefillEvent:
    """A level that keeps absorbing without going anywhere (D358).

    Separate from ``LiquidityMarkerEvent`` rather than a sixth ``marker_state``,
    because the two answer different questions over one sampler: the marker says
    which way the book is leaning, this says whether someone is hiding size. The
    marker path cannot carry it in any case, since its flush gates on net book
    change and a refilling level nets to about zero by construction.

    Emitted three times per episode: ``OPEN`` on the first qualifying window,
    ``EXTEND`` on each further one, and ``END`` with an ``end_reason``. The time
    series is what calibration consumes, so all three are published.
    """

    instrument: str
    timestamp: datetime
    price_level: float
    side: str
    """"BUY" (a bid, below the mid at open) / "SELL". Fixed when the episode
    opens and never re-derived: a passive buyer stays a passive buyer when price
    trades down through them, which is exactly when the defence is being tested.
    """
    phase: str  # "OPEN" / "EXTEND" / "END"
    refill_windows: int = 0
    consumed_total: int = 0
    """Contracts absorbed across every qualifying window of the episode."""
    consumed_window: int = 0
    display_size: int = 0
    """What the level showed. The ratio of the two is the iceberg question."""
    replenishment_ratio: float = 0.0
    max_replenishment_ratio: float = 0.0
    book_oscillation: bool = False
    """Whether the size visibly dipped and recovered inside the window.

    Confidence, never a gate. A refill faster than the sub-comparison cadence
    restores the size between two samples and so shows no oscillation at all,
    while the trade counters still catch it. Gating on this would blind the
    sensor to the fastest and most mechanical refills.
    """
    stacking_count: int = 0
    pulling_count: int = 0
    modal_clip_share: float = 0.0
    """Share of prints at this level carrying the single most common size.

    An iceberg's display quantity is constant, so its prints cluster at one
    size. This reads the trade stream, independent of the book measurement
    beside it, so the two corroborate rather than restate each other.
    """
    mode_size: int = 0
    distinct_sizes: int = 0
    distance_ticks: int = 0
    at_key_level: bool = False
    mid_price: float | None = None
    duration_seconds: float = 0.0
    end_reason: str = ""
    """Empty unless ``phase`` is END. One of CONSUMED_THROUGH (overwhelmed, the
    strongest break confirmation), PULLED (withdrawn untouched), PRICE_LEFT (the
    defence worked) or FADED (nothing decisive). How an episode ends is the
    trade, so it ships from the first commit.
    """
    near_max_ticks: int | None = None
    window_seconds: float = 60.0


@dataclass
class LiquidityRegimeEvent:
    """Emitted when liquidity regime shifts (range <-> trend <-> breakout).

    NOTE: ``bid_imbalance_ratio`` and ``near_imbalance_ratio`` retain their
    historical names for DB schema compatibility (the ``liquidity_regimes``
    table column is named ``bid_imbalance_ratio``). The values they carry
    are the *resting-depth* ratios computed in ``LiquidityMarker``.
    """

    instrument: str
    timestamp: datetime
    regime: str  # "RANGE" / "UPTREND" / "DOWNTREND" / "BREAKOUT_IMMINENT" / "TRANSITIONAL"
    previous_regime: str
    bid_imbalance_ratio: float
    near_imbalance_ratio: float
    confidence: float
    # Required, not defaulted: the window is MEASURED per evaluation (D490),
    # so no constant here can be right. The pair that used to sit here read
    # 600.0 and STRUCTURAL off a comment stale in both of its numbers.
    signal_horizon: SignalHorizon
    window_seconds: float
    sample_count: int = 0
    window_fill_pct: float = 1.0


@dataclass
class AbsorptionAtLevelEvent:
    """Emitted when absorption is detected at a key liquidity level."""

    instrument: str
    timestamp: datetime
    price_level: float
    absorption_volume: int
    liquidity_volume: int
    level_role: str  # "support" / "resistance"
    outcome: str  # "HELD" / "BROKEN"
    side: str


@dataclass
class LevelReactionEvent:
    """Emitted on every state transition of the level-reaction monitor.

    Classifies what the book is telling us when price reaches a high-resting-
    order level (S1 rejection / S2 break / S3 trap / S4 balance / S5 grind /
    S6 phantom). ``state``/``previous_state`` carry the state-machine labels;
    ``scenario`` is set to the terminal S* name on terminal transitions and is
    None otherwise. ``evidence`` is a compact dict of the discriminator readings
    that drove the transition.
    """

    instrument: str
    timestamp: datetime
    price: float
    role: str  # "support" / "resistance"
    state: str
    previous_state: str
    tier: str
    scenario: str | None = None
    confidence: float = 0.0
    block_size: int = 0
    block_age_s: float | None = None
    distance_ticks: int = 0
    evidence: dict = field(default_factory=dict)
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    window_seconds: float = 120.0
    # Reaction provenance (historical hi/lo calibration). Populated only when the
    # tracked level carried hi/lo source tags; None for ordinary structure levels.
    source_tags: list[str] | None = None
    horizon: str | None = None  # session|daily|weekly|monthly
    level_age_days: float | None = None


# ── Signal Events ────────────────────────────────────────────────────────────


@dataclass
class SignalGenerated:
    signal_id: str
    instrument: str
    signal_type: str  # LONG / SHORT
    timestamp: datetime
    full_signal: dict | None = None  # Complete SignalModel data for WebSocket delivery


@dataclass
class SignalUpdated:
    signal_id: str
    update_type: str  # CONFIRMATION / INVALIDATION / TARGET_HIT / STOP_HIT
    timestamp: datetime
    target_index: int | None = None
    instrument: str | None = None
    signal_type: str | None = None  # LONG / SHORT
    confidence: str | None = None  # HIGH / MEDIUM / LOW — for LOW-broadcast gating


@dataclass
class OutlookRunCompleted:
    id: int | None
    frame: str
    trigger: str
    status: str
    timestamp: datetime


@dataclass
class SpecialistCycleStored:
    cycle_id: str
    cycle_mode: str
    timestamp: datetime


@dataclass
class SignalModel:
    """Full signal with entry, targets, stop, and reasoning."""

    signal_id: str
    instrument: str
    signal_type: str  # LONG / SHORT
    timestamp: datetime
    entry_price: float
    targets: list[dict]  # [{label, price, hit}]
    stop_loss: float
    status: str  # ACTIVE / CONFIRMED / INVALIDATED / CLOSED
    bias_reasoning: str
    ai_provider: str
    ai_model: str


@dataclass
class MarketBriefEvent:
    """AI-generated market brief content."""

    content: str
    timestamp: datetime
    brief_id: int | None = None
    is_weekly: bool = False


@dataclass
class SVIUpdate:
    instrument: str
    timestamp: datetime
    bucket_volume: int
    buckets_completed: int
    bucket_duration_seconds: float
    signed_imbalance: float
    signed_pressure_short: float
    signed_pressure_long: float
    signed_pressure_ema: float | None
    cum_signed_volume: int
    persistence_lag1: float
    persistence_lag_k: list[float]
    run_length: int
    sign_flip_rate: float
    imbalance_dispersion: float
    lead_corr_k: float
    pressure_price_divergence: bool
    # ``flow_regime`` is the CONFIRMED regime (stable: a pending label must hold
    # for k consecutive bucket closes before it is published). ``instant_regime``
    # is the raw per-bucket classification before confirmation.
    flow_regime: str
    # Horizon metadata. SVI is volume-clocked: ``window_seconds`` carries the
    # time required to fill ``long_window`` buckets at the current cadence and is
    # NO LONGER the horizon basis. ``signal_horizon`` now reflects the confirmed
    # regime's age (``classify_horizon(regime_age_seconds)``). Defaults to 0
    # (warming up); set by SVITracker when known.
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    window_seconds: float = 0.0
    sample_count: int = 0
    window_fill_pct: float = 0.0
    snr: float = 0.0
    instant_regime: str = ""
    regime_age_seconds: float = 0.0
    # Share of the last three CLOSED buckets' volume that was buying, 0..1. The
    # bucket still filling contributes nothing. ``None`` until one has closed:
    # 0.0 and 0.5 are both real readings, so neither can stand in for "no data
    # yet". Defaulted so history rows predating the column deserialize.
    composition_buy_pct: float | None = None


@dataclass
class SVIAlert:
    """Emitted when the CONFIRMED flow regime transitions.

    The tracker runs a confirmation machine: a pending regime must hold for k
    consecutive bucket closes (k smaller when it escalates rank) before the
    confirmed regime changes and an alert fires. ``signal_horizon`` is the
    confirmed regime's age at confirmation time
    (``classify_horizon(regime_age_seconds)``), so a long-held regime alerts as
    STRUCTURAL; a freshly confirmed one as TACTICAL/SESSION. A 120 s cooldown is
    a backstop that suppresses only non-escalating alerts (state always
    updates, so ``previous_regime`` is always truthful). ``window_seconds`` is
    the long-window span and no longer drives the horizon.
    """

    instrument: str
    timestamp: datetime
    flow_regime: str
    previous_regime: str
    signed_pressure_short: float
    persistence_lag1: float
    message: str
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    window_seconds: float = 0.0
    regime_age_seconds: float = 0.0


@dataclass
class RegimeTransition:
    """Emitted when a CONFIRMED price/vol regime label changes (Plan 2).

    The detector (signals/regime_transitions.py) runs a streak machine: a fresh
    label differing from the confirmed one must hold ``confirmed_minutes``
    consecutive evaluated minutes before the confirmed label moves and this
    event publishes. ``kind`` is a total function over every distinct ordered
    label pair (ONSET | REVERSAL | ESCALATION | FADE | FLAP_RESOLVE for PRICE;
    VOL_SHIFT for VOL). ``direction`` is derived from the NEW label
    (``*_UP`` -> LONG, ``*_DOWN`` -> SHORT) for ONSET/REVERSAL only.
    ``conjunction`` carries the C1/C3/C4 actionability record + grade for
    PRICE ONSET/REVERSAL events; None otherwise. A per-edge cooldown mutes
    identical re-publications (state always moves; only the event is muted),
    with ESCALATION and vol-escalation edges exempt.

    ``held_minutes`` is how long ``previous_label`` was the confirmed label
    before this transition. It is carried on the EVENT rather than derived
    downstream because it cannot be recovered from the persisted rows: the
    cooldown mutes re-publications while still advancing the confirmed label,
    so consecutive rows for an (axis, window) are NOT necessarily consecutive
    labels. None means the previous label's start is genuinely unknown — it was
    seeded at boot or after a NO-READ gap rather than observed beginning.
    """

    instrument: str
    timestamp: datetime
    axis: str
    window: str
    previous_label: str
    new_label: str
    magnitude: float | None
    vol_regime: str | None
    window_fill_pct: float | None
    confirmed_minutes: int
    kind: str
    direction: str | None
    conjunction: dict | None
    message: str
    held_minutes: float | None = None
