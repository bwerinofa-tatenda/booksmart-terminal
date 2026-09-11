"""The per-expiration options ledger, computed as a pure function.

The ledger is written to a JSONB column through ``json.dumps(obj, default=str)``,
so a ``date`` degrades to its ISO string on the way out and never comes back as a
``date``. That degradation is one-way and silent: a reader comparing a read-back
value to a ``date`` gets ``False`` with no error.

``largest.oi_share`` is computed over the DTE>=1 open-interest total, not the
all-block total. Open interest on a block that has already expired or expires
today is structurally stale, so it is withheld rather than zeroed and is absent
from both the output and the arithmetic.
"""

from __future__ import annotations

import dataclasses
import re
import statistics
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time

from ..core.contract_calendar import NUM_TO_MONTH_CODE, GCContractCalendar

LEDGER_SCHEMA_VERSION = 2

UNIT_LABEL = "contracts.v1"

OPEN_INTEREST_WITHHELD_REASON = "open_interest_structurally_stale_at_or_past_expiry"

# Starts at the engine valve's value, gating a different population (mech-calendar plan 3.9).
LEDGER_OI_AVAILABILITY_THRESHOLD = 0.20
OI_COVERAGE_BELOW_THRESHOLD_PREFIX = "open_interest_coverage_below_threshold_"
OI_COVERAGE_NOT_MEASURED = "open_interest_coverage_not_measured"

# Below this many comparable sessions a ratio describes the pool, not the day.
BASELINE_MIN_SESSIONS = 12

BASELINE_NOT_LOADED = "baseline_not_loaded"
BASELINE_BELOW_FLOOR_PREFIX = "baseline_sessions_below_floor_"
BASELINE_MEDIAN_NOT_POSITIVE = "baseline_median_not_positive"
CHAIN_VOLUME_ZERO = "chain_volume_zero"
FRONT_VOLUME_ZERO = "front_volume_zero"
SETTLED = "settled"
GAMMA_MEDIAN_NOT_POSITIVE = "gamma_median_not_positive"

_CBOE_SYMBOL = re.compile(r"^([A-Za-z]+)\d{6}[CP]\d+$")
_GC_TOKEN = re.compile(r"^([A-Za-z0-9]+)[A-Za-z]\d$")

_GC_CALENDAR = GCContractCalendar()
_MIDNIGHT = time(0)


@dataclass
class _Totals:
    """Mutable per-block accumulator. Internal, and never part of the payload."""

    volume: int = 0
    open_interest: int = 0
    abs_gex_vol: float = 0.0
    settles_utc: datetime | None = None

    def add(self, quote: "LedgerQuote") -> None:
        self.volume += quote.volume
        self.open_interest += quote.open_interest
        self.abs_gex_vol += abs(quote.gex_vol or 0.0)
        # A midnight stamp is the CBOE parse's date-only expiry, not a settle time.
        if (
            isinstance(quote.expiration, datetime)
            and quote.expiration.time() != _MIDNIGHT
            and (self.settles_utc is None or quote.expiration > self.settles_utc)
        ):
            self.settles_utc = quote.expiration


@dataclass(frozen=True)
class LedgerQuote:
    """One enriched option quote, shaped like the options engine's pass 1 record."""

    expiration: date | datetime
    root: str | None
    is_call: bool
    strike: float
    gamma: float | None
    open_interest: int
    volume: int
    gex_vol: float | None = None


@dataclass(frozen=True)
class ExpirationBlock:
    """One (expiration date, root) block. It carries no open-interest share."""

    expiration_date: date
    root: str | None
    total_volume: int
    volume_share: float | None
    total_open_interest: int | None
    open_interest_withheld_reason: str | None
    settles_utc: datetime | None
    abs_gex_vol: float
    unit: str


@dataclass(frozen=True)
class LargestBlock:
    """The DTE>=1 block holding the most open interest, and that block's share."""

    expiration_date: date
    root: str | None
    total_open_interest: int
    oi_share: float | None
    matches_rule: bool
    unit: str


@dataclass(frozen=True)
class BaselineSession:
    """One prior session's front-expiration totals, at the same DTE as today."""

    session_day: date
    front_volume: int
    front_abs_gex_vol: float


@dataclass(frozen=True)
class FrontContext:
    """Today's front expiration read against the baseline pool.

    Every ratio is None-or-a-number with its own reason string, because the
    reason is what the prose layer says when there is no number to say.
    """

    settles_utc: datetime | None
    volume_ratio: float | None
    rank: int | None
    abs_gex_vol_ratio: float | None
    gamma_ratio_unavailable_reason: str | None
    baseline_sessions: int
    baseline_unavailable_reason: str | None
    as_of: datetime


@dataclass(frozen=True)
class ExpirationLedger:
    """The per-expiration ledger. ``blocks`` is a sequence, never a mapping.

    A block is identified by ``(expiration_date, root)``, so the front block
    needs both: a weekly landing on a monthly's day gives one date two blocks.
    The front block is the earliest expiration, and among blocks sharing it the
    alphabetically first root, with an unrooted block ahead of any named one.
    """

    blocks: tuple[ExpirationBlock, ...]
    front_expiration: date | None
    front_root: str | None
    largest: LargestBlock | None
    open_interest_unavailable_reason: str | None
    front: FrontContext | None
    version: int


def extract_option_root(symbol: str) -> str | None:
    """Return the product root for a GC or CBOE option symbol, or None.

    The CBOE grammar is tried first because it is fully anchored. The GC rule
    applied to a CBOE symbol yields a plausible root no product has, which
    mislabels silently instead of falling through.
    """
    cboe = _CBOE_SYMBOL.match(symbol)
    if cboe:
        return cboe.group(1)
    token = symbol.split(" ", 1)[0] if " " in symbol else symbol[:4]
    gc = _GC_TOKEN.match(token)
    if gc:
        return gc.group(1)
    return None


def ledger_payload(ledger: ExpirationLedger) -> dict:
    """Return the ledger in the shape the JSONB column takes.

    The write path is ``json.dumps(obj, default=str)``, which swallows a
    dataclass and stores its repr as a JSON string with no error, so every
    writer goes through here rather than through the dataclass.
    """
    return dataclasses.asdict(ledger)


def _as_date(value: date | datetime) -> date:
    """Narrow a datetime to its calendar date.

    A datetime is a date by subclassing, so nothing static rejects one and
    every options feed supplies one. A block is a day, not an instant.
    """
    return value.date() if isinstance(value, datetime) else value


def build_expiration_ledger(
    quotes: Iterable[LedgerQuote],
    *,
    evaluation_date: date | datetime,
    oi_coverage: float | None,
) -> ExpirationLedger:
    """Build the per-expiration ledger from enriched quotes. Pure, and no I/O.

    Args:
        quotes: Enriched option quotes, each already carrying its root.
        evaluation_date: The session date. A block expiring on or before it
            withholds open interest and cannot be the ``largest`` block.
        oi_coverage: The engine's open-interest coverage of the chain, or None
            when it was not measured. Below the threshold, or None, every block
            withholds its open interest and no block is the ``largest``.
    """
    evaluation_day = _as_date(evaluation_date)
    oi_reason = _open_interest_unavailable_reason(oi_coverage)
    totals: dict[tuple[date, str | None], _Totals] = {}
    for quote in quotes:
        key = (_as_date(quote.expiration), quote.root)
        totals.setdefault(key, _Totals()).add(quote)

    total_volume = sum(acc.volume for acc in totals.values())
    blocks = tuple(
        _build_block(expiration, root, acc, total_volume, evaluation_day, oi_reason)
        for (expiration, root), acc in sorted(
            totals.items(), key=lambda item: (item[0][0], item[0][1] or "")
        )
    )
    return ExpirationLedger(
        blocks=blocks,
        front_expiration=blocks[0].expiration_date if blocks else None,
        front_root=blocks[0].root if blocks else None,
        largest=_select_largest(blocks),
        open_interest_unavailable_reason=oi_reason,
        front=None,
        version=LEDGER_SCHEMA_VERSION,
    )


def _open_interest_unavailable_reason(oi_coverage: float | None) -> str | None:
    if oi_coverage is None:
        return OI_COVERAGE_NOT_MEASURED
    if oi_coverage < LEDGER_OI_AVAILABILITY_THRESHOLD:
        return f"{OI_COVERAGE_BELOW_THRESHOLD_PREFIX}{oi_coverage:.4f}"
    return None


def _build_block(
    expiration: date,
    root: str | None,
    totals: _Totals,
    total_volume: int,
    evaluation_date: date,
    oi_reason: str | None,
) -> ExpirationBlock:
    # Staleness holds whatever the coverage, so it names the block first.
    stale = expiration <= evaluation_date
    withheld_reason = OPEN_INTEREST_WITHHELD_REASON if stale else oi_reason
    volume = totals.volume
    return ExpirationBlock(
        expiration_date=expiration,
        root=root,
        total_volume=volume,
        volume_share=volume / total_volume if volume else None,
        total_open_interest=None if withheld_reason else totals.open_interest,
        open_interest_withheld_reason=withheld_reason,
        settles_utc=totals.settles_utc,
        abs_gex_vol=totals.abs_gex_vol,
        unit=UNIT_LABEL,
    )


def _select_largest(blocks: tuple[ExpirationBlock, ...]) -> LargestBlock | None:
    """Rank only blocks carrying an open-interest total, which excludes 0DTE.

    ``blocks`` arrives sorted by (expiration, root) and max returns the first
    maximal element, so a tie goes to the earlier expiration and then to the
    alphabetically first root. That is the block sort's own tiebreak rather
    than a second copy of it.
    """
    candidates = [b for b in blocks if b.total_open_interest is not None]
    if not candidates:
        return None
    dte1_total = sum(b.total_open_interest for b in candidates)
    winner = max(candidates, key=lambda b: b.total_open_interest)
    return LargestBlock(
        expiration_date=winner.expiration_date,
        root=winner.root,
        total_open_interest=winner.total_open_interest,
        oi_share=winner.total_open_interest / dte1_total if dte1_total else None,
        matches_rule=_matches_rule(winner.expiration_date),
        unit=UNIT_LABEL,
    )


def _matches_rule(expiration: date) -> bool:
    """Whether this date is the published OG termination for its contract month.

    An OG option terminates in the month BEFORE its contract month, so the
    contract is one month on from the expiration, wrapping the year in December.
    A weekly lands on no contract's rule and answers False, which is the point.
    """
    month = expiration.month + 1
    year = expiration.year + 1 if month > 12 else expiration.year
    month = 1 if month > 12 else month
    try:
        return _GC_CALENDAR.calculate_option_expiry(NUM_TO_MONTH_CODE[month], year) == expiration
    except (KeyError, ValueError):
        return False


def front_expiration_date(
    expirations: Iterable[date | datetime], *, evaluation_date: date | datetime
) -> date | None:
    """The earliest expiration not already past, or None when there is none."""
    evaluation_day = _as_date(evaluation_date)
    future = [day for day in map(_as_date, expirations) if day >= evaluation_day]
    return min(future) if future else None


def derive_front_context(
    ledger: ExpirationLedger,
    *,
    baseline: Sequence[BaselineSession] | None,
    now: datetime,
) -> ExpirationLedger:
    """Attach today's front-expiration context to a built ledger. Pure, no I/O.

    Args:
        ledger: The ledger to read, returned unchanged when it has no front.
        baseline: Comparable prior sessions, or None when the read did not run.
        now: The reference instant, which decides whether the front has settled.
    """
    if ledger.front_expiration is None:
        return ledger

    front_blocks = [b for b in ledger.blocks if b.expiration_date == ledger.front_expiration]
    front_volume = sum(b.total_volume for b in front_blocks)
    chain_volume = sum(b.total_volume for b in ledger.blocks)
    front_abs_gex_vol = sum(b.abs_gex_vol for b in front_blocks)
    settles = [b.settles_utc for b in front_blocks if b.settles_utc is not None]
    settles_utc = max(settles) if settles else None

    sessions = list(baseline) if baseline is not None else []
    if baseline is None:
        pool_reason: str | None = BASELINE_NOT_LOADED
    elif len(sessions) < BASELINE_MIN_SESSIONS:
        pool_reason = f"{BASELINE_BELOW_FLOOR_PREFIX}{len(sessions)}"
    else:
        pool_reason = None

    median_volume = statistics.median([s.front_volume for s in sessions]) if sessions else 0.0
    volume_reason = pool_reason
    if volume_reason is None and median_volume <= 0:
        volume_reason = BASELINE_MEDIAN_NOT_POSITIVE
    if volume_reason is None:
        volume_reason = _dark_volume_reason(chain_volume, front_volume)
    volume_ratio = front_volume / median_volume if volume_reason is None else None
    rank = (
        1 + sum(1 for s in sessions if s.front_volume > front_volume)
        if volume_ratio is not None
        else None
    )

    median_gex = statistics.median([s.front_abs_gex_vol for s in sessions]) if sessions else 0.0
    gamma_reason = pool_reason
    if gamma_reason is None and settles_utc is not None and now >= settles_utc:
        gamma_reason = SETTLED
    if gamma_reason is None and median_gex <= 0:
        gamma_reason = GAMMA_MEDIAN_NOT_POSITIVE
    # The front's gamma exposure is volume-weighted, so no volume reads 0.0.
    if gamma_reason is None:
        gamma_reason = _dark_volume_reason(chain_volume, front_volume)
    gamma_ratio = front_abs_gex_vol / median_gex if gamma_reason is None else None

    return dataclasses.replace(
        ledger,
        front=FrontContext(
            settles_utc=settles_utc,
            volume_ratio=volume_ratio,
            rank=rank,
            abs_gex_vol_ratio=gamma_ratio,
            gamma_ratio_unavailable_reason=gamma_reason,
            baseline_sessions=len(sessions),
            baseline_unavailable_reason=volume_reason,
            as_of=now,
        ),
    )


def _dark_volume_reason(chain_volume: int, front_volume: int) -> str | None:
    """Name the chain before the front, since a dark chain darkens its front too."""
    if chain_volume <= 0:
        return CHAIN_VOLUME_ZERO
    if front_volume <= 0:
        return FRONT_VOLUME_ZERO
    return None
