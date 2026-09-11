"""NQ — the CME E-mini Nasdaq-100 Futures ProductSpec (WP8, draft).

Instrument facts transcribed from ``docs/nq-calibration-plan.md`` §2:
``tick_size=0.25``, ``tick_value=5.00`` (0.25 × $20/pt), ``contract_multiplier=20``,
``price_decimals=2``, ``unit_label="index points"``, ``reference_price=29300.0``
(NQU6 29294.25 on 2026-08-20, the soak-start refresh this draft flagged, D317;
the seeded 29950.0 was the 2026-07-03 approximation).

``calendar`` is the quarterly H/M/U/Z third-Friday :class:`EquityIndexContractCalendar`
(cash-settled). ``market_hours`` is the CME equity Globex session plus the 16:15–16:30
ET equity-futures halt via ``extra_breaks``. ``options`` is the CBOE ``_NDX`` analytics
chain (:class:`CboeIndexOptionsSpec`, ``rth_only=True`` — NDX options trade RTH only),
carrying the CME options-on-futures **UOA source** (§5.7). NOTE the hours split
(§5.7 point 6): the NDX analytics map is RTH-gated, but CME NQ options TRADE prints
run ~24×5, so UOA may fire overnight — the RTH freeze applies to the map only.
``prose`` is transcribed verbatim from prompt-pack §2.1 (staged artifacts).

The UOA ``uoa_source`` (roots + symbology) began as DRAFT / probe-gated: the NQ
option root families and Rithmic spaced-symbol grammar were live-probed on
2026-07-10 (``docs/es-nq-options-symbology-probe.md``, entitlement CONFIRMED).
**The tap is now LIVE.** ``nq-draft.yaml`` sets ``features.uoa: true`` and all
three of ``main.py``'s gate conditions resolve true in the running container
(measured 2026-08-14). This paragraph used to say the tap "stays DISABLED
(``features.uoa: false``)"; that was wrong against the committed profile, and it
hid unpruned ``_symbol_states`` growth on this product. The expiry-wall-time and
strike-interval fields below remain placeholder drafts the operator finalizes at
enablement (hard stop 4). See OPERATOR-TODO §B.
"""

from __future__ import annotations

from datetime import time
from zoneinfo import ZoneInfo

from ..core.contract_calendar import EquityIndexContractCalendar
from .base import (
    CboeIndexOptionsSpec,
    EquityIndexOptionSymbology,
    MarketHoursSpec,
    ProductProse,
    ProductSpec,
    RithmicOptionsSpec,
)
from .cme_holidays import CME_HOLIDAY_NAMES, CME_HOLIDAYS_2026

# NQ full-size CME option roots (probe 2026-07-10, micros MNQ excluded):
# ``NQ`` standard monthly; ``QN1``–``QN4`` Friday weeklies (no separate NQ dailies
# surfaced in the probe).
_NQ_MONTHLY_ROOTS: tuple[str, ...] = ("NQ",)
_NQ_WEEKLY_ROOTS: tuple[str, ...] = ("QN1", "QN2", "QN3", "QN4")

# One shared calendar instance (B3): the ProductSpec and the option symbology
# must agree on expiry math — hoisted from the inline ProductSpec construction.
_NQ_CALENDAR = EquityIndexContractCalendar(root="NQ", exchange="CME")

NQ = ProductSpec(
    product_id="NQ",
    name="CME E-mini Nasdaq-100",
    root_symbol="NQ",
    exchange="CME",
    tick_size=0.25,
    tick_value=5.00,  # $ per tick per contract (0.25 × $20/pt)
    contract_multiplier=20,  # $ per index point
    price_decimals=2,
    unit_label="index points",
    reference_price=29300.0,  # D317: NQU6 29294.25 on 2026-08-20 (soak-start refresh)
    calendar=_NQ_CALENDAR,
    # CME equity Globex: opens 18:00 ET (Sun), closes 17:00 ET (Fri), daily break
    # 17:00→18:00 ET, plus the 16:15–16:30 ET equity-futures halt every trading day.
    market_hours=MarketHoursSpec(
        tz=ZoneInfo("America/New_York"),
        open=time(18, 0),
        close=time(17, 0),
        daily_break=(time(17, 0), time(18, 0)),
        extra_breaks=((time(16, 15), time(16, 30)),),  # equity-futures halt
        holidays=CME_HOLIDAYS_2026,
        holiday_names=CME_HOLIDAY_NAMES,
        cash_session=(time(9, 30), time(16, 0)),
    ),
    # CBOE _NDX analytics chain (WP7b), basis-translated to NQ points. rth_only
    # True → NDX options trade 09:30–16:15 ET only (no GTH). The analytics feed
    # tags quotes with the futures underlying ("NQ"); endpoint_path fetches CBOE's
    # _NDX delayed-quotes file.
    options=CboeIndexOptionsSpec(
        underlying_symbol="NQ",
        endpoint_path="delayed_quotes/options/_NDX.json",
        rth_only=True,
        translation="additive",
        strike_band_pct=0.04,
        max_days_to_expiry=45,
        poll_minutes=10,
        # NQ UOA source (§5.7): CME options-on-futures TRADE prints via the Rithmic
        # bridge — the CBOE chain is analytics only. DRAFT / probe-gated: real roots
        # (probe 2026-07-10) but expiry-wall-time + strike intervals are placeholder
        # drafts, and features.uoa stays false until the operator enables it. NQ CME
        # options trade ~24×5, so once enabled the tap can fire overnight (§5.7 pt 6).
        uoa_source=RithmicOptionsSpec(
            underlying="NQ",
            exchange="CME",
            monthly_roots=_NQ_MONTHLY_ROOTS,
            weekly_roots=_NQ_WEEKLY_ROOTS,
            symbology=EquityIndexOptionSymbology(
                monthly_roots=_NQ_MONTHLY_ROOTS,
                weekly_roots=_NQ_WEEKLY_ROOTS,
                calendar=_NQ_CALENDAR,
                expiry_local_time="15:00",
                expiry_timezone="America/Chicago",
            ),
            # OPERATOR-TODO (Q2, 2026-07-11): a SINGLE 15:00 CT walltime serves
            # ALL NQ option families. AM-settled monthlies (~8:30 CT SOQ) are
            # mis-timed ~6.5h in REPLAYED sub-day DTE only (live tap expiry
            # comes from bridge discovery) — future per-family split if needed.
            expiry_local_time="15:00",  # DRAFT (probe-gated); CME is Chicago time
            expiry_timezone="America/Chicago",
            strike_interval_near=25.0,  # DRAFT (probe-gated)
            strike_interval_far=100.0,  # DRAFT (probe-gated)
        ),
    ),
    # Persona prose (frame + nouns/vocab), transcribed VERBATIM from prompt-pack §2.1.
    prose=ProductProse(
        frame_descriptor="CME E-mini Nasdaq-100 futures",
        frame_tick_line="tick_size: 0.25 index points, 5.00 USD per tick per contract",
        noun="E-mini Nasdaq-100 futures (NQ)",
        noun_exchange="E-mini Nasdaq-100 futures (NQ, CME)",
        noun_hyphen="E-mini Nasdaq-100 (NQ)",
        vocab_tokens=("cme", "nasdaq", "index", "ndx"),
    ),
    # Emission-decision H3 entry-distance gate (Plan 1): 5m drift rung
    # (nq_regime_cdf.json / da10c4f seed ladder). The "re-anchor in lockstep with
    # the template rungs" instruction that stood here was NOT followed by the
    # #129/D118 re-seed (5m drift 70.0 -> 35.0): halving a live emission gate is
    # not a side effect a display calibration gets to have. Needs its own control.
    emission_entry_distance_pts=70.0,
    # W5/D514: NQ thins out at the edges of the band the way gold does, so it
    # widens with gold. ES joined both under D553.
    heatmap_band_rows=2048,
    # D557 D1, and the only product with a quantum above 1. At 0.25 per tick
    # 2,048 one-tick rows reach 1.73% of price, which is small for how far this
    # contract moves; four ticks per row reach four times that for no more bytes.
    heatmap_price_per_row=4,
)
