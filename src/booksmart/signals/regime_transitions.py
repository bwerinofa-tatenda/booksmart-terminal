"""Regime-transition detector (Plan 2, tasks/regime-transitions-build-sheet.md).

Pure, injection-only: constructed with read callables and an event bus; never
imports DeltaTracker/SVITracker (Commit B binds the real methods). Evaluated
once per closed minute by main.py's ``regime_transition_loop``. No LLM, no DB,
no Telegram in here — it only publishes ``RegimeTransition`` events.

Locked design (verbatim from the sheet — do not redesign):

Monitored (window, axis) set — exactly these windows/axes, a module constant:

    | axis  | windows       | confirmed label domain                                    |
    |-------|---------------|-----------------------------------------------------------|
    | PRICE | 15m, 30m, 1h  | BALANCED, DRIFT_UP, DRIFT_DOWN, TRENDING_UP, TRENDING_DOWN |
    | VOL   | 30m, 1h       | QUIET, ELEVATED, EXPANDED                                  |

The table whitelists only axes/windows; it is NOT an edge whitelist. Every
confirmed previous->new label change within a monitored axis/window updates
detector state and produces a RegimeTransition with a total ``kind``. The
send matrix (Commit C) alone decides which persisted events become advisories.

Streak machine (per (axis, window); K = confirm_minutes, default 3):
  - current confirmed label L; fresh label F.
  - F == L -> clear pending.
  - F != L: if pending.label == F -> pending.streak += 1; else pending = (F, 1).
  - pending.streak >= K -> CONFIRMED transition L->F: publish event (subject to
    cooldown), set confirmed label = F, clear pending.

Hard NO-READ predicate per window: ``price_regime is None OR vol_regime is
None`` -> neither axis advances or resets its streak; ``last_no_read``
recorded. ``window_fill_pct`` is observability-only — NEVER a gate.

Startup / gaps: on first evaluation (or after >= 2*K consecutive NO-READ
minutes for a window) confirmed labels SEED from the fresh read without
emitting events.

PRICE ``kind`` — total over all 20 distinct ordered pairs (intensity
BALANCED=0, DRIFT=1, TRENDING=2; direction from ``_UP``/``_DOWN``):

    | previous->new PRICE relation                          | kind         |
    |-------------------------------------------------------|--------------|
    | new is BALANCED, previous is DRIFT_*                  | FLAP_RESOLVE |
    | new is BALANCED, previous is TRENDING_*               | FADE         |
    | BALANCED->DRIFT_* or BALANCED->TRENDING_*             | ONSET        |
    | same direction DRIFT_x->TRENDING_x                    | ESCALATION   |
    | same direction TRENDING_x->DRIFT_x                    | FADE         |
    | opposite direction, either intensity (8 ordered pairs)| REVERSAL     |

Every VOL label change is VOL_SHIFT. For ONSET/REVERSAL, ``direction`` derives
from the NEW label (``*_UP``->LONG, ``*_DOWN``->SHORT); other kinds None.

Cooldown: per (axis, window, previous_label->new_label) key, suppress an
identical re-publication for ``cooldown_seconds`` (default 600). ESCALATION
and QUIET->ELEVATED / ELEVATED->EXPANDED are EXEMPT (strictly-more-information,
mirroring SVI's non-escalating-only cooldown). Suppressed confirmations still
update the confirmed label.

``held_minutes`` (added 2026-07-27, D92 — an addition to the sheet, not a
redesign of it): how long ``previous_label`` was confirmed before this
transition. Tracked here, in ``_label_started``, because it CANNOT be recovered
from the persisted rows — the line above is exactly why. A suppressed
confirmation moves the label without writing a row, so consecutive rows for an
(axis, window) are not consecutive labels, and a hold derived by differencing
their timestamps would silently span every muted change in between. ``None``
where the previous label was SEEDED (boot or gap recovery) rather than observed
beginning, since a seed genuinely does not know when the label started.

Conjunction gate (PRICE kind in {ONSET, REVERSAL} only), recorded verbatim
into ``event.conjunction``:

    | check   | predicate                                                      |
    |---------|----------------------------------------------------------------|
    | C1_VOL  | same-window vol label in {ELEVATED, EXPANDED}                  |
    | C3_FLOW | NEW dir UP: flow_regime in {TRENDING_LONG, DRIFT_LONG};        |
    |         | NEW dir DOWN mirrors {TRENDING_SHORT, DRIFT_SHORT};            |
    |         | ``await svi_getter()`` None / missing flow_regime = fail       |
    | C4_BRIEF| snapshot_getter() non-None AND (parsed_brief.bias == NEW dir   |
    |         | OR any Alt.bias == NEW dir)                                    |

    grade: ALIGNED = C1 AND C3 AND C4; WATCH = C1 AND exactly one of C3, C4;
    MUTE = NOT C1, or (C1 and neither C3 nor C4).

(There is no C2 — the K-minute confirmation IS the survival check.)
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Awaitable, Callable

from booksmart.core.event_bus import EventBus
from booksmart.core.types import RegimeTransition

logger = logging.getLogger(__name__)

# Monitored (axis, window) pairs — design constants, not config.
MONITORED_PRICE_WINDOWS: tuple[str, ...] = ("15m", "30m", "1h")
MONITORED_VOL_WINDOWS: tuple[str, ...] = ("30m", "1h")
MONITORED_WINDOWS: tuple[str, ...] = ("15m", "30m", "1h")

PRICE_LABELS: tuple[str, ...] = (
    "BALANCED",
    "DRIFT_UP",
    "DRIFT_DOWN",
    "TRENDING_UP",
    "TRENDING_DOWN",
)
VOL_LABELS: tuple[str, ...] = ("QUIET", "ELEVATED", "EXPANDED")

# Vol edges exempt from the cooldown (strictly-more-information escalations).
_VOL_ESCALATION_EDGES = {("QUIET", "ELEVATED"), ("ELEVATED", "EXPANDED")}

_FLOW_MATCH = {
    "LONG": ("TRENDING_LONG", "DRIFT_LONG"),
    "SHORT": ("TRENDING_SHORT", "DRIFT_SHORT"),
}


def _price_direction(label: str) -> str | None:
    if label.endswith("_UP"):
        return "UP"
    if label.endswith("_DOWN"):
        return "DOWN"
    return None


def _signal_direction(label: str) -> str | None:
    """NEW-label direction mapping: *_UP -> LONG, *_DOWN -> SHORT."""
    d = _price_direction(label)
    if d == "UP":
        return "LONG"
    if d == "DOWN":
        return "SHORT"
    return None


def _intensity(label: str) -> int:
    if label == "BALANCED":
        return 0
    if label.startswith("DRIFT"):
        return 1
    return 2


def price_kind(previous_label: str, new_label: str) -> str:
    """Total kind map over every distinct ordered PRICE label pair (20)."""
    if new_label == "BALANCED":
        return "FLAP_RESOLVE" if previous_label.startswith("DRIFT") else "FADE"
    if previous_label == "BALANCED":
        return "ONSET"
    prev_dir = _price_direction(previous_label)
    new_dir = _price_direction(new_label)
    if prev_dir != new_dir:
        return "REVERSAL"
    # Same direction, different intensity.
    if _intensity(previous_label) < _intensity(new_label):
        return "ESCALATION"
    return "FADE"


class _Pending:
    __slots__ = ("label", "streak")

    def __init__(self, label: str) -> None:
        self.label = label
        self.streak = 1


class RegimeTransitionDetector:
    """Streak-confirmed, conjunction-graded regime-transition detector."""

    def __init__(
        self,
        *,
        ladder_getter: Callable[[], dict],
        svi_getter: Callable[[], Awaitable[dict | None]],
        snapshot_getter: Callable[[], Any | None],
        event_bus: EventBus,
        instrument: str,
        confirm_minutes: int = 3,
        cooldown_seconds: int = 600,
    ) -> None:
        self._ladder_getter = ladder_getter
        self._svi_getter = svi_getter
        self._snapshot_getter = snapshot_getter
        self._event_bus = event_bus
        self._instrument = instrument
        self._confirm_minutes = max(1, int(confirm_minutes))
        self._cooldown_seconds = int(cooldown_seconds)

        # State keyed (axis, window).
        self._confirmed: dict[tuple[str, str], str] = {}
        # When the CURRENT confirmed label began. None = seeded, so its true
        # start is unknown. This is the only place that knows: the cooldown
        # suppresses events but not label movement, so the persisted rows are a
        # record of PUBLISHED transitions, not of every label change, and a hold
        # time derived from them would silently span suppressed ones.
        self._label_started: dict[tuple[str, str], datetime | None] = {}
        # When the CURRENT label was SEEDED, for the pairs whose start is
        # unknown. Not a substitute for ``_label_started`` — it dates the
        # OBSERVATION, not the regime — but it is a sound LOWER BOUND: the
        # label has been in force at least since we started watching. A
        # restart-blind "—" throws that away and reads the same as a pair the
        # detector cannot speak about at all. Cleared on the first real
        # confirmation, which replaces the bound with the true start.
        self._label_seeded_at: dict[tuple[str, str], datetime | None] = {}
        self._pending: dict[tuple[str, str], _Pending] = {}
        # Per-window consecutive NO-READ counter (predicate spans both axes).
        self._no_read_streak: dict[str, int] = dict.fromkeys(MONITORED_WINDOWS, 0)
        self.last_no_read: datetime | None = None
        # Cooldown bookkeeping: (axis, window, prev, new) -> last publish time.
        self._last_published: dict[tuple[str, str, str, str], datetime] = {}

    async def evaluate_minute(self, now: datetime) -> list[RegimeTransition]:
        """Evaluate one closed minute; publish and return confirmed events."""
        try:
            ladder = self._ladder_getter() or {}
        except Exception:
            logger.exception("regime-transitions: ladder read failed")
            # An exception-manifested outage is the same outage as an
            # all-None ladder read: accrue NO-READ minutes so a >= 2K outage
            # still triggers the gap reseed instead of publishing gap
            # artifacts on recovery (council fix, 2026-07-16).
            for window in MONITORED_WINDOWS:
                self._no_read_streak[window] += 1
            self.last_no_read = now
            return []

        published: list[RegimeTransition] = []
        for window in MONITORED_WINDOWS:
            row = ladder.get(window) or {}
            price_label = row.get("price_regime")
            vol_label = row.get("vol_regime")

            # Hard NO-READ predicate: neither axis advances nor resets.
            if price_label is None or vol_label is None:
                self._no_read_streak[window] += 1
                self.last_no_read = now
                continue

            reseed = self._no_read_streak[window] >= 2 * self._confirm_minutes
            self._no_read_streak[window] = 0

            axis_reads: list[tuple[str, str]] = [("PRICE", str(price_label))]
            if window in MONITORED_VOL_WINDOWS:
                axis_reads.append(("VOL", str(vol_label)))

            for axis, fresh in axis_reads:
                key = (axis, window)
                confirmed = self._confirmed.get(key)
                if confirmed is None or reseed:
                    # Boot / gap-recovery seeding: no event. The label was
                    # already in force when we started looking, so its start is
                    # unknown — None, not `now`, which would understate the
                    # first hold on every boot and after every outage.
                    self._confirmed[key] = fresh
                    self._label_started[key] = None
                    self._label_seeded_at[key] = now
                    self._pending.pop(key, None)
                    continue
                if fresh == confirmed:
                    self._pending.pop(key, None)
                    continue
                pending = self._pending.get(key)
                if pending is None or pending.label != fresh:
                    # Fresh pending seeds at streak 1 and falls through to the
                    # same `streak >= K` predicate, so K=1 confirms on THIS
                    # evaluation (council finding 6) — K=3 behavior unchanged.
                    pending = _Pending(fresh)
                    self._pending[key] = pending
                else:
                    pending.streak += 1
                if pending.streak < self._confirm_minutes:
                    continue

                # CONFIRMED transition confirmed -> fresh.
                self._pending.pop(key, None)
                # Both of these move ABOVE the cooldown gate, deliberately and
                # for the same reason the confirmed label does: a suppressed
                # event is still a real label change. If the start only advanced
                # on PUBLISHED transitions, the next published hold would span
                # every muted one in between and read as a single long regime.
                started = self._label_started.get(key)
                held_minutes = (
                    (now - started).total_seconds() / 60.0
                    if started is not None
                    else None
                )
                self._confirmed[key] = fresh
                self._label_started[key] = now
                self._label_seeded_at[key] = None
                event = await self._build_event(
                    now=now,
                    axis=axis,
                    window=window,
                    previous_label=confirmed,
                    new_label=fresh,
                    row=row,
                    vol_label=str(vol_label),
                    held_minutes=held_minutes,
                )
                if self._cooldown_allows(event, now):
                    self._last_published[
                        (axis, window, confirmed, fresh)
                    ] = now
                    # EventBus.publish is async (see _emit_delta_update's
                    # `await self.event_bus.publish(...)` precedent) — an
                    # un-awaited call discards the coroutine and no subscriber
                    # ever runs (council blocker, 2026-07-16).
                    await self._event_bus.publish(event)
                    published.append(event)
        return published

    def confirmed_anchors(self) -> list[dict[str, Any]]:
        """The CONFIRMED label per monitored pair, and when it began (#109).

        This is the only honest source for "how long has the current regime
        held". The persisted rows are a record of PUBLISHED transitions, so a
        hold differenced from them spans every cooldown-suppressed change in
        between — and in the even-length flap A->B->A, with both edges muted,
        the ladder returns to A and the difference silently counts the flap as
        one continuous regime. ``_label_started`` does not, because it is
        assigned ABOVE the cooldown gate on every confirmation (see
        ``evaluate_minute``), so it already holds the LAST entry into A.

        ``confirmed_label`` is emitted alongside the stamp deliberately, and
        consumers must gate on it. It is NOT the same thing as the ladder's
        label: the ladder shows a fresh reading immediately, while this only
        moves after K consecutive minutes, so during a pending streak the two
        legitimately disagree and the stamp belongs to the OLD label. A
        consumer that renders the stamp against the ladder's label without
        checking would report the incoming regime as having held for the
        outgoing one's lifetime.

        ``label_started`` is ``None`` where the label was SEEDED — at boot or
        after a NO-READ gap recovery — because a seed genuinely does not know
        when the label began. Never substitute the seed time FOR it, which
        would understate every hold after a restart.

        ``label_seeded_at`` carries that seed time separately, as what it
        actually is: a LOWER BOUND, present only while ``label_started`` is
        None. The label has been in force at least that long, and after a
        restart on a quiet 1h rung that is the difference between "≥3h" and a
        "—" indistinguishable from a pair the detector cannot speak about.
        Consumers must render it as a bound, never as the hold.

        Pairs with no confirmed label yet are OMITTED rather than emitted with
        nulls, so "the detector has not looked yet" and "the detector looked
        and cannot say" stay distinguishable.
        """
        anchors: list[dict[str, Any]] = []
        for axis, windows in (
            ("PRICE", MONITORED_PRICE_WINDOWS),
            ("VOL", MONITORED_VOL_WINDOWS),
        ):
            for window in windows:
                key = (axis, window)
                confirmed = self._confirmed.get(key)
                if confirmed is None:
                    continue
                started = self._label_started.get(key)
                seeded = self._label_seeded_at.get(key)
                anchors.append(
                    {
                        "axis": axis,
                        "window": window,
                        "confirmed_label": confirmed,
                        "label_started": started.isoformat() if started else None,
                        "label_seeded_at": seeded.isoformat() if seeded else None,
                    }
                )
        return anchors

    # ------------------------------------------------------------------
    # internals

    def _cooldown_allows(self, event: RegimeTransition, now: datetime) -> bool:
        if event.kind == "ESCALATION":
            return True
        if event.axis == "VOL" and (
            event.previous_label,
            event.new_label,
        ) in _VOL_ESCALATION_EDGES:
            return True
        key = (event.axis, event.window, event.previous_label, event.new_label)
        last = self._last_published.get(key)
        if last is None:
            return True
        return (now - last).total_seconds() >= self._cooldown_seconds

    async def _build_event(
        self,
        *,
        now: datetime,
        axis: str,
        window: str,
        previous_label: str,
        new_label: str,
        row: dict,
        vol_label: str,
        held_minutes: float | None = None,
    ) -> RegimeTransition:
        if axis == "PRICE":
            kind = price_kind(previous_label, new_label)
            magnitude = row.get("returns_points")
            event_vol = vol_label
        else:
            kind = "VOL_SHIFT"
            magnitude = row.get("range_points")
            event_vol = None

        direction: str | None = None
        conjunction: dict | None = None
        if axis == "PRICE" and kind in ("ONSET", "REVERSAL"):
            direction = _signal_direction(new_label)
            conjunction = await self._compute_conjunction(direction, vol_label)

        message = (
            f"{axis} {window} {previous_label} -> {new_label} ({kind}"
            + (f", {direction}" if direction else "")
            + (f", grade {conjunction['grade']}" if conjunction else "")
            + ")"
        )
        fill = row.get("window_fill_pct")
        return RegimeTransition(
            instrument=self._instrument,
            timestamp=now,
            axis=axis,
            window=window,
            previous_label=previous_label,
            new_label=new_label,
            magnitude=magnitude if isinstance(magnitude, (int, float)) else None,
            vol_regime=event_vol,
            window_fill_pct=fill if isinstance(fill, (int, float)) else None,
            confirmed_minutes=self._confirm_minutes,
            kind=kind,
            direction=direction,
            conjunction=conjunction,
            message=message,
            held_minutes=held_minutes,
        )

    async def _compute_conjunction(
        self, direction: str | None, vol_label: str
    ) -> dict:
        c1 = vol_label in ("ELEVATED", "EXPANDED")

        c3 = False
        try:
            svi_state = await self._svi_getter()
        except Exception:
            logger.warning("regime-transitions: SVI read failed", exc_info=True)
            svi_state = None
        if isinstance(svi_state, dict) and direction in _FLOW_MATCH:
            c3 = svi_state.get("flow_regime") in _FLOW_MATCH[direction]

        c4 = False
        try:
            snapshot = self._snapshot_getter()
        except Exception:
            logger.warning(
                "regime-transitions: snapshot read failed", exc_info=True
            )
            snapshot = None
        if snapshot is not None and direction is not None:
            parsed = getattr(snapshot, "parsed_brief", None)
            if parsed is not None:
                if getattr(parsed, "bias", None) == direction:
                    c4 = True
                else:
                    for alt in getattr(parsed, "alternatives", None) or []:
                        if getattr(alt, "bias", None) == direction:
                            c4 = True
                            break

        if c1 and c3 and c4:
            grade = "ALIGNED"
        elif c1 and (c3 != c4):
            grade = "WATCH"
        else:
            grade = "MUTE"
        return {"C1_VOL": c1, "C3_FLOW": c3, "C4_BRIEF": c4, "grade": grade}
