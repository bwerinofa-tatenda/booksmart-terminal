"""Score what the ledger EMITS for follow-through, under detector regimes. READ-ONLY.

``replay_ledger.py`` reports conviction and the per-verdict race; this scores
the gate's own output. It drives one real ``BiasLedger`` per instrument on the
product's shipped template, keeps every evaluation that would emit, and scores
those instants with ``score_episode_followthrough``'s range, MFE and MAE
against the same +/-60 min local control. A regime rewrites the event stream
before the ledger sees it, or overrides a positive weight, so the ledger's
arithmetic is never reimplemented: ``ba_off`` and ``la_off`` never file that
type, ``ba_flip`` files BREAK_ACCEPT on the opposite side (``ba_flip_promoted``
only its PROMOTED rows), ``la_half`` halves LOADING_AGGRESSIVE's weight.
``d581_a`` and ``d581_b`` are D581's options (a) and (b), the fade on with
BREAK_ACCEPT filing on and off; a ``_fix`` suffix also files FLOW_ABSORPTION
and a held LEVEL_RESOLUTION on the opposite side. Run from the host:

    python scripts/score_ledger_output.py --horizons 15,60
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean
from typing import Callable

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

from booksmart.config import load_episodes_config  # noqa: E402
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict  # noqa: E402
from booksmart.episodes.ledger import BiasLedger, LedgerConfig  # noqa: E402
from booksmart.products.templates import load_template, template_path_by_product  # noqa: E402
from booksmart.research.episode_outcomes import Bar, forward_window, t3_distance  # noqa: E402
from scripts.replay_ledger import (  # noqa: E402
    Anchor,
    cycles,
    load_bars,
    load_events,
    product_of,
)
from scripts.score_episode_followthrough import (  # noqa: E402
    Control,
    Scored,
    control_samples,
    excursions,
    local_mean,
    z_score,
)
from scripts.score_episode_followthrough import emit as print_groups  # noqa: E402
from scripts.score_episode_outcomes import Episode  # noqa: E402

Transform = Callable[[EpisodeEvent], EpisodeEvent | None]


def _flip(event: EpisodeEvent) -> EpisodeEvent:
    return replace(event, side="SHORT" if event.side == "LONG" else "LONG")


def _drop(*types: str) -> Transform:
    return lambda event: None if event.episode_type in types else event


def _flip_break_accept(event: EpisodeEvent) -> EpisodeEvent:
    return _flip(event) if event.episode_type == "BREAK_ACCEPT" else event


def _flip_promoted_break_accept(event: EpisodeEvent) -> EpisodeEvent:
    promoted = event.verdict is EpisodeVerdict.PROMOTED
    return _flip(event) if event.episode_type == "BREAK_ACCEPT" and promoted else event


def _flip_break_accept_drop_loading(event: EpisodeEvent) -> EpisodeEvent | None:
    return None if event.episode_type == "LOADING_AGGRESSIVE" else _flip_break_accept(event)


def _fix_filing(event: EpisodeEvent) -> EpisodeEvent:
    held = bool(event.transitions) and event.transitions[-1][0] == "RESOLVED_HOLD"
    if event.episode_type == "FLOW_ABSORPTION" or (
        event.episode_type == "LEVEL_RESOLUTION" and held
    ):
        return _flip(event)
    return event


LA_HALF = {"weight_loading_aggressive": 0.04}
FADE_ON = {"fade_promoted_break_accept": True}
FADE_ON_FILING_OFF = {**FADE_ON, "file_break_accept": False}

REGIMES: dict[str, tuple[Transform, dict[str, float]]] = {
    "shipped": (lambda event: event, {}),
    "ba_off": (_drop("BREAK_ACCEPT"), {}),
    "ba_flip": (_flip_break_accept, {}),
    "ba_flip_promoted": (_flip_promoted_break_accept, {}),
    "la_off": (_drop("LOADING_AGGRESSIVE"), {}),
    "la_half": (lambda event: event, LA_HALF),
    "ba_flip_la_off": (_flip_break_accept_drop_loading, {}),
    "ba_flip_la_half": (_flip_break_accept, LA_HALF),
    "d581_a": (lambda event: event, FADE_ON),
    "d581_a_fix": (_fix_filing, FADE_ON),
    "d581_b": (lambda event: event, FADE_ON_FILING_OFF),
    "d581_b_fix": (_fix_filing, FADE_ON_FILING_OFF),
}


def shipped_configs() -> dict[str, LedgerConfig]:
    """Each profile's template with the fade off and filing on: not the live config (D585)."""
    # Fade off and filing on: each regime keeps the definition it was scored
    # under, ba_flip_promoted stands for the live fade (D565), and ba_off stays
    # the only arm that removes the type (D585).
    return {
        product: replace(
            load_episodes_config(load_template(path)),
            fade_promoted_break_accept=False,
            file_break_accept=True,
        )
        for product, path in template_path_by_product().items()
    }


def overridden(configs: dict[str, LedgerConfig], overrides: dict[str, float]):
    return {product: replace(config, **overrides) for product, config in configs.items()}


def replay_regime(
    events: list[EpisodeEvent], transform: Transform, configs: dict[str, LedgerConfig]
) -> list[Anchor]:
    """``replay_ledger.replay`` with a per-product config and a rewritten stream.

    A dropped event still evaluates its side, which keeps the anchor cadence of
    the shipped regime. An evaluation with nothing newly filed cannot emit, so
    the emit set is not inflated by it.
    """
    ledgers: dict[str, BiasLedger] = {}
    anchors: list[Anchor] = []
    for instrument, at, group in cycles(events):
        ledger = ledgers.get(instrument)
        if ledger is None:
            config = configs[product_of(instrument)]
            ledger = ledgers[instrument] = BiasLedger(instrument, config)
        touched: list[str] = []
        for event in group:
            seen = transform(event)
            if seen is not None:
                ledger.observe(seen)
            side = event.side if seen is None else ledger.filing_side(seen)
            if side not in touched:
                touched.append(side)
        for side in touched:
            decision = ledger.emission_check(side, at, enabled=True)
            fresh = decision.fresh_confirmation
            anchors.append(
                Anchor(
                    instrument=instrument,
                    side=side,
                    at=at,
                    conviction=decision.conviction,
                    raw_conviction=decision.raw_conviction,
                    emit=decision.emit,
                    conviction_met=decision.conviction_met,
                    fresh_type=fresh.episode_type if fresh is not None else None,
                )
            )
    return anchors


def score_anchors(
    anchors: list[Anchor],
    bars: dict[str, list[Bar]],
    stamps: dict[str, list[datetime]],
    control: Control,
    horizon: timedelta,
    neighbourhood: timedelta,
) -> list[Scored]:
    scored: list[Scored] = []
    for anchor in anchors:
        series = bars.get(anchor.instrument)
        if not series:
            continue
        reference, window, complete = forward_window(
            series, stamps[anchor.instrument], anchor.at, horizon
        )
        if reference is None or not complete:
            continue
        episode = Episode(
            id=0,
            episode_type=anchor.fresh_type or "NONE",
            instrument=anchor.instrument,
            side=anchor.side,
            verdict="PROMOTED",
            resolved_at=anchor.at,
            session_bucket="",
            confirmed_regime=None,
        )
        local = local_mean(control, episode, neighbourhood)
        if local is None:
            continue
        own = excursions(anchor.side, reference, window, t3_distance(anchor.instrument))
        scored.append(Scored(episode, own, local))
    return scored


def with_side(scored: list[Scored]) -> str:
    """The decision statistic: mean of (d_mfe - d_mae) and its z, per row."""
    deltas = [(s.own.mfe - s.local.mfe) - (s.own.mae - s.local.mae) for s in scored]
    return f"{fmean(deltas):+.2f} T3 (z {z_score(deltas):+.1f}) on {len(deltas)}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizons", default="15,60")
    parser.add_argument("--control-window-minutes", type=int, default=60)
    parser.add_argument("--min-rows", type=int, default=5)
    parser.add_argument("--since", help="resolved_at lower bound, ISO date")
    args = parser.parse_args()
    neighbourhood = timedelta(minutes=args.control_window_minutes)

    configs = shipped_configs()
    events = load_events(args.since)
    bars = load_bars(args.since)
    stamps = {inst: [b.at for b in series] for inst, series in bars.items()}
    print(
        "thresholds: "
        + ", ".join(f"{p} {c.conviction_threshold:g}" for p, c in configs.items())
        + f"; half-life {configs['GC'].decay_half_life_s:g}s; units are T3 distances"
    )
    print("emit = conviction met AND a fresh unspent confirmation; the session cap is downstream")
    print("each regime runs the D565 fade off and BREAK_ACCEPT filing on (D585) unless it")
    print("overrides one; the d581_* arms set both, and ba_flip_promoted reproduces the fade")
    by_regime = {
        name: replay_regime(events, transform, overridden(configs, overrides))
        for name, (transform, overrides) in REGIMES.items()
    }
    for name, anchors in by_regime.items():
        met = sum(a.conviction_met for a in anchors)
        emits = sum(a.emit for a in anchors)
        print(f"{name:16} anchors {len(anchors)}, conviction met {met}, emit {emits}")

    for minutes in (int(m) for m in args.horizons.split(",")):
        horizon = timedelta(minutes=minutes)
        control = control_samples(bars, horizon)
        for name, anchors in by_regime.items():
            emits = [a for a in anchors if a.emit]
            scored = score_anchors(emits, bars, stamps, control, horizon, neighbourhood)
            print(f"\n# {name}, horizon {minutes} min: {len(scored)} of {len(emits)} emits scored")
            if not scored:
                continue
            by_break_accept = [s for s in scored if s.episode.episode_type == "BREAK_ACCEPT"]
            print(f"with-side, all emits: {with_side(scored)}")
            for product in sorted({product_of(s.episode.instrument) for s in scored}):
                subset = [s for s in scored if product_of(s.episode.instrument) == product]
                print(f"with-side, {product}: {with_side(subset)}")
            if by_break_accept:
                print(f"with-side, BREAK_ACCEPT-confirmed: {with_side(by_break_accept)}")
            print_groups("## all emits", scored, lambda e: ("ALL",), ["set"], 1)
            print_groups(
                "## by product and side",
                scored,
                lambda e: (product_of(e.instrument), e.side),
                ["product", "side"],
                args.min_rows,
            )
            print_groups(
                "## by confirming type",
                scored,
                lambda e: (e.episode_type,),
                ["confirmed by"],
                args.min_rows,
            )


if __name__ == "__main__":
    main()
