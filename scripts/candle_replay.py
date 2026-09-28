"""Replay the candles vote and the H12 deny over the stored signals since 2026-09-01.

Read-only. Runs inside the booksmart container, where ``DATABASE_URL`` is set,
and prints a markdown report on stdout. Each signal reads the payload the live
reader would have held at its ``generated_at``, built by the live loader and
builder and read by the gate's own 15m reader, so the replay and the gate agree.
The 30m vote is read at the live panel the signal used, which is when it is counted.
"""

from __future__ import annotations

import asyncio
import math
import os
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import text

from booksmart.ai.mech_dimensions import _CANDLES_STALE_SECONDS, classify_candles
from booksmart.ai.orchestrator import _candles_15m_state
from booksmart.ai.specialists.fusion import FusionPanel
from booksmart.core.database import close_postgres, get_pg_session, init_postgres
from booksmart.feeds.bars.repository import BarRepository
from booksmart.indicators.candles.model import lean_of
from booksmart.indicators.candles.reader import (
    LIVE_TRADING_DATES,
    SETTLE_SECONDS,
    Day,
    build_payload,
    load_days,
)
from booksmart.indicators.liquidity.historical_levels import _product_root
from booksmart.products.registry import get_product_for_symbol
from booksmart.signals.emission import _H12_OPPOSING, _TIER_ORDER, EmissionParams, _clamp_cap
from booksmart.signals.signal_code import not_episode_code_sql

SINCE = datetime(2026, 9, 1, tzinfo=timezone.utc)
DESCRIPTIVE_TIMEFRAMES = ("1h", "4h", "daily")
_SIDE_LEAN = {"LONG": "UP", "SHORT": "DOWN"}
_OTHER = {"LONG": "SHORT", "SHORT": "LONG"}
_PARAMS = EmissionParams()
_POPULATION = (
    "The population is emitted signals only: a candidate the vote would have lifted past "
    "`MECH_WAIT` or a gate is not in it, and a signal it would have closed to WAIT is "
    "scored as emitted."
)

_SIGNALS_SQL = f"""
select s.signal_code, s.instrument, s.signal_type, s.generated_at,
       a.decision_json::jsonb -> 'inputs' ->> 'panel_aligned' as panel_aligned,
       p.generated_at as panel_at, p.long_alignment_score as long_score,
       p.short_alignment_score as short_score
from booksmart_data.signals s
left join lateral (
    select decision_json
    from booksmart_data.signal_attempts a
    where a.signal_id = s.signal_code
      and split_part(a.instrument, ':', 1) = split_part(s.instrument, ':', 1)
      and a.outcome = 'EMITTED'
      and a.decision_json is not null
    order by abs(extract(epoch from (a.created_at - s.generated_at)))
    limit 1
) a on true
left join lateral (
    select generated_at, long_alignment_score, short_alignment_score
    from booksmart_data.staging_fusion_panels p
    where split_part(p.instrument, ':', 1) = split_part(s.instrument, ':', 1)
      and p.cycle_mode = 'live_bias'
      -- a panel from the same cycle as the signal was written after its decision
      and p.generated_at <= s.generated_at - interval '5 seconds'
    order by p.generated_at desc
    limit 1
) p on true
where s.generated_at >= :since
  and s.signal_type in ('LONG', 'SHORT')
  and {not_episode_code_sql("s.signal_code")}
order by s.generated_at
"""

_EVENTS_SQL = """
select signal_id, instrument, update_type, target_index
from booksmart_data.signal_events
where ts >= :since
"""


def outcome_of(events: list[tuple[str, int | None]]) -> str | None:
    """right on a TARGET_HIT at index 1 or later, wrong on a STOP_HIT, else None."""
    if any(kind == "TARGET_HIT" and index is not None and index >= 1 for kind, index in events):
        return "right"
    if any(kind == "STOP_HIT" for kind, _ in events):
        return "wrong"
    return None


def payload_at(days: list[Day], epoch: int) -> dict:
    """The payload the live reader held at epoch: twelve dates, settled candles only."""
    opened = sorted((d for d in days if d.start_epoch <= epoch), key=lambda d: d.start_epoch)
    return build_payload(opened[-LIVE_TRADING_DATES:], epoch - SETTLE_SECONDS)


def _at(epoch: int) -> datetime:
    return datetime.fromtimestamp(epoch, timezone.utc)


def denies(side: str, payload: dict, epoch: int) -> bool:
    """Whether H12 stops this side, read the way the orchestrator reads the payload."""
    state = _candles_15m_state({"candles": payload}, _at(epoch))
    return state is not None and state == _H12_OPPOSING.get(side)


def vote_of(side: str, payload: dict, epoch: int) -> str:
    """with, against or none: the candles vote relative to the signal's side."""
    finding = classify_candles({"candles": payload}, None, _at(epoch))
    if finding is None or finding.degraded or finding.bias not in _SIDE_LEAN:
        return "none"
    return "with" if finding.bias == side else "against"


def lean_split(side: str, payload: dict, timeframe: str, epoch: int) -> str:
    """The same split for one descriptive timeframe's closed-candle lean."""
    if not payload or epoch - payload["as_of_epoch"] > _CANDLES_STALE_SECONDS:
        return "none"
    cell = payload["timeframes"].get(timeframe)
    lean = lean_of(cell["state"]) if cell else "NONE"
    if lean == "NONE":
        return "none"
    return "with" if lean == _SIDE_LEAN[side] else "against"


def aligned_for(side: str, long_score: float, short_score: float) -> int:
    """The panel_aligned the orchestrator reads for side from a panel's two scores."""
    top = max(long_score, short_score)
    panel = FusionPanel(
        flow_vote=None,
        dim_votes={},
        alignment_score=top,
        dimensions_aligned=math.floor(top),
        long_alignment_score=long_score,
        short_alignment_score=short_score,
        panel_id="",
    )
    return panel.dimensions_for_bias(side)


def cap_move(side: str, long_score: float, short_score: float, vote: str) -> str:
    """raised, lowered or same: the tier clamp with the vote counted, against without it."""
    if vote not in ("with", "against"):
        return "same"
    voted = side if vote == "with" else _OTHER[side]
    after_long = long_score + (1.0 if voted == "LONG" else 0.0)
    after_short = short_score + (1.0 if voted == "SHORT" else 0.0)
    before = _TIER_ORDER[_clamp_cap(aligned_for(side, long_score, short_score), _PARAMS)]
    after = _TIER_ORDER[_clamp_cap(aligned_for(side, after_long, after_short), _PARAMS)]
    if after > before:
        return "raised"
    return "lowered" if after < before else "same"


@dataclass(frozen=True)
class Scored:
    product: str
    outcome: str | None
    has_payload: bool
    denied: bool
    vote: str
    leans: dict[str, str]
    cap: str | None
    control: bool | None


def _counts(group: list[Scored]) -> tuple[int, int, int]:
    right = sum(1 for s in group if s.outcome == "right")
    wrong = sum(1 for s in group if s.outcome == "wrong")
    return len(group), right, wrong


def _row(label: str, group: list[Scored]) -> str:
    n, right, wrong = _counts(group)
    done = right + wrong
    share = f"{right / done:.0%}" if done else "n/a"
    return f"| {label} | {n} | {right} | {wrong} | {share} |"


def _gap_in_standard_errors(with_: list[Scored], against: list[Scored]) -> str:
    """How far the against group's right share sits below the with group's, in SE."""
    shares = []
    for group in (with_, against):
        _, right, wrong = _counts(group)
        if right + wrong == 0:
            return "n/a"
        shares.append((right / (right + wrong), right + wrong))
    (p1, n1), (p2, n2) = shares
    se = math.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    return "n/a" if se == 0 else f"{(p1 - p2) / se:.2f}"


def render(scored: list[Scored], headers: list[str]) -> str:
    out = ["# Candle replay", "", *headers, "", _POPULATION, ""]
    products = sorted({s.product for s in scored})
    for name, group in [*((p, [s for s in scored if s.product == p]) for p in products),
                        ("Pooled", scored)]:
        kept = [s for s in group if not s.denied]
        out += [f"## {name}", "", "| group | signals | right | wrong | right share of resolved |",
                "|---|---|---|---|---|", _row("all", group),
                _row("with a candle payload", [s for s in group if s.has_payload]),
                _row("H12 denies", [s for s in group if s.denied]), _row("H12 keeps", kept)]
        for split in ("with", "against", "none"):
            members = [s for s in group if s.vote == split]
            out.append(_row(f"30m vote at the panel: {split}", members))
        out.append(_row("no panel before the signal", [s for s in group if s.vote == "no panel"]))
        for timeframe in DESCRIPTIVE_TIMEFRAMES:
            for split in ("with", "against", "none"):
                members = [s for s in group if s.leans[timeframe] == split]
                out.append(_row(f"{timeframe} lean {split}", members))
        panelled = [s for s in group if s.cap is not None]
        moves = {m: sum(1 for s in panelled if s.cap == m) for m in ("raised", "lowered")}
        checked = [s for s in panelled if s.control is not None]
        matched = sum(1 for s in checked if s.control)
        gap = _gap_in_standard_errors(
            [s for s in group if s.leans["4h"] == "with"],
            [s for s in group if s.leans["4h"] == "against"],
        )
        out += ["", f"- H12 denies {len(group) - len(kept)} of {len(group)}; "
                f"{len(kept)} would have been emitted.",
                f"- The 30m vote, read at the panel each signal used, raises the tier clamp on "
                f"{moves['raised']} and lowers it on {moves['lowered']} of {len(panelled)} "
                f"signals with a panel ({len(group) - len(panelled)} without one). The stored "
                f"`panel_aligned` matches the panel's own count on {matched} of the "
                f"{len(checked)} that carry one. "
                "E1, P1 and B1 also read the counts and are not replayed.",
                f"- 4h with minus 4h against, right share, in binomial standard errors: {gap}.",
                ""]
    return "\n".join(out)


async def _load(since: datetime):
    await init_postgres(os.environ["DATABASE_URL"])
    try:
        async with get_pg_session() as session:
            await session.execute(text("set transaction read only"))
            signals = (await session.execute(text(_SIGNALS_SQL), {"since": since})).mappings().all()
            events = (await session.execute(text(_EVENTS_SQL), {"since": since})).mappings().all()
        repo = BarRepository(session_factory=get_pg_session)
        by_root: dict[str, list] = defaultdict(list)
        for row in signals:
            by_root[_product_root(row["instrument"])].append(row)
        days = {}
        for root, rows in by_root.items():
            newest = max(r["generated_at"] for r in rows)
            n_dates = (newest - since).days + LIVE_TRADING_DATES + 2
            hours = get_product_for_symbol(rows[0]["instrument"]).market_hours
            days[root] = await load_days(repo, root, newest, n_dates, hours)
    finally:
        await close_postgres()
    return signals, events, days


def _panel_read(row, side: str, days: list[Day]) -> tuple[str, str | None, bool | None]:
    """The vote at the panel the signal used, the clamp move it makes, and the control."""
    if row["panel_at"] is None or row["long_score"] is None or row["short_score"] is None:
        return "no panel", None, None
    long_score, short_score = float(row["long_score"]), float(row["short_score"])
    at = int(row["panel_at"].timestamp())
    vote = vote_of(side, payload_at(days, at), at)
    stored = row["panel_aligned"]
    control = None if stored is None else int(stored) == aligned_for(side, long_score, short_score)
    return vote, cap_move(side, long_score, short_score, vote), control


def score(signals, events, days) -> tuple[list[Scored], list[str]]:
    by_key: dict[tuple[str, str], list[tuple[str, int | None]]] = defaultdict(list)
    for e in events:
        by_key[(e["signal_id"], e["instrument"])].append((e["update_type"], e["target_index"]))
    scored = []
    for row in signals:
        root = _product_root(row["instrument"])
        epoch = int(row["generated_at"].timestamp())
        payload = payload_at(days[root], epoch)
        side = row["signal_type"]
        vote, cap, control = _panel_read(row, side, days[root])
        scored.append(Scored(
            product=root,
            outcome=outcome_of(by_key[(row["signal_code"], row["instrument"])]),
            has_payload=bool(payload),
            denied=denies(side, payload, epoch),
            vote=vote,
            leans={tf: lean_split(side, payload, tf, epoch) for tf in DESCRIPTIVE_TIMEFRAMES},
            cap=cap,
            control=control,
        ))
    headers = []
    for root, loaded in sorted(days.items()):
        rows = [r for r in signals if _product_root(r["instrument"]) == root]
        headers.append(
            f"- {root}: {len(rows)} signals, {rows[0]['generated_at']:%Y-%m-%d %H:%MZ} to "
            f"{rows[-1]['generated_at']:%Y-%m-%d %H:%MZ}; {len(loaded)} trading dates and "
            f"{sum(len(d.bars) for d in loaded)} one-minute bars loaded."
        )
    return scored, headers


def main() -> None:
    signals, events, days = asyncio.run(_load(SINCE))
    scored, headers = score(signals, events, days)
    print(render(scored, headers))


if __name__ == "__main__":
    main()
