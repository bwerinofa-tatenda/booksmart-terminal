"""ES — the CME E-mini S&P 500 Futures ProductSpec (WP8, draft).

Instrument facts transcribed from ``docs/es-calibration-plan.md`` §2:
``tick_size=0.25``, ``tick_value=12.50`` (0.25 × $50/pt), ``contract_multiplier=50``,
``price_decimals=2``, ``unit_label="index points"``, ``reference_price=7675.0``
(ESU6 7674.00 on 2026-08-20, the soak-start refresh this draft flagged, D317;
the seeded 7550.0 was the 2026-07-03 approximation).

``calendar`` is the quarterly H/M/U/Z third-Friday :class:`EquityIndexContractCalendar`
(cash-settled). ``market_hours`` is the CME equity Globex session (18:00→17:00 ET,
daily break 17:00→18:00) plus the 16:15–16:30 ET equity-futures halt via
``extra_breaks``. ``options`` is the CBOE ``_SPX`` analytics chain
(:class:`CboeIndexOptionsSpec`, ``rth_only=False`` — near-24×5 GTH), carrying the
CME options-on-futures **UOA source** (§5.7). ``prose`` is transcribed verbatim
from prompt-pack §2.1 (staged artifacts).

The UOA ``uoa_source`` (roots + symbology) began as DRAFT / probe-gated: the ES
option root families and Rithmic spaced-symbol grammar were live-probed on
2026-07-10 (``docs/es-nq-options-symbology-probe.md``, entitlement CONFIRMED).
**The tap is now LIVE.** ``es-draft.yaml`` sets ``features.uoa: true`` and all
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

# ES full-size CME option roots (probe 2026-07-10, micros MES excluded):
# ``ES`` standard monthly; ``EW`` end-of-month; ``EW1``–``EW4`` Friday weeklies;
# ``E{week}{day}`` dailies where day A=Mon B=Tue C=Wed D=Thu (Fri = the EW# weekly).
_ES_DAILY_ROOTS: tuple[str, ...] = tuple(
    f"E{week}{day}" for week in range(1, 6) for day in "ABCD"
)
_ES_MONTHLY_ROOTS: tuple[str, ...] = ("ES",)
_ES_WEEKLY_ROOTS: tuple[str, ...] = ("EW", "EW1", "EW2", "EW3", "EW4") + _ES_DAILY_ROOTS

# One shared calendar instance (B3): the ProductSpec and the option symbology
# must agree on expiry math — hoisted from the inline ProductSpec construction.
_ES_CALENDAR = EquityIndexContractCalendar(root="ES", exchange="CME")

ES = ProductSpec(
    product_id="ES",
    name="CME E-mini S&P 500",
    root_symbol="ES",
    exchange="CME",
    tick_size=0.25,
    tick_value=12.50,  # $ per tick per contract (0.25 × $50/pt)
    contract_multiplier=50,  # $ per index point
    price_decimals=2,
    unit_label="index points",
    reference_price=7675.0,  # D317: ESU6 7674.00 on 2026-08-20 (soak-start refresh)
    calendar=_ES_CALENDAR,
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
    # CBOE _SPX analytics chain (WP7b), basis-translated to ES points. rth_only
    # False → the near-24×5 GTH complex matches the Globex session (es §7). The
    # analytics feed tags quotes with the futures underlying ("ES"); endpoint_path
    # fetches CBOE's _SPX delayed-quotes file.
    options=CboeIndexOptionsSpec(
        underlying_symbol="ES",
        endpoint_path="delayed_quotes/options/_SPX.json",
        rth_only=False,
        translation="additive",
        strike_band_pct=0.04,
        max_days_to_expiry=45,
        poll_minutes=10,
        # ES UOA source (§5.7): CME options-on-futures TRADE prints via the Rithmic
        # bridge — the CBOE chain is analytics only. DRAFT / probe-gated: real roots
        # (probe 2026-07-10) but expiry-wall-time + strike intervals are placeholder
        # drafts, and features.uoa stays false until the operator enables it.
        uoa_source=RithmicOptionsSpec(
            underlying="ES",
            exchange="CME",
            monthly_roots=_ES_MONTHLY_ROOTS,
            weekly_roots=_ES_WEEKLY_ROOTS,
            symbology=EquityIndexOptionSymbology(
                monthly_roots=_ES_MONTHLY_ROOTS,
                weekly_roots=_ES_WEEKLY_ROOTS,
                calendar=_ES_CALENDAR,
                expiry_local_time="15:00",
                expiry_timezone="America/Chicago",
            ),
            # OPERATOR-TODO (Q2, 2026-07-11): a SINGLE 15:00 CT walltime serves
            # ALL ES option families. AM-settled monthlies (~8:30 CT SOQ) are
            # mis-timed ~6.5h in REPLAYED sub-day DTE only (live tap expiry
            # comes from bridge discovery) — future per-family split if needed.
            expiry_local_time="15:00",  # DRAFT (probe-gated); CME is Chicago time
            expiry_timezone="America/Chicago",
            strike_interval_near=5.0,  # DRAFT (probe-gated)
            strike_interval_far=25.0,  # DRAFT (probe-gated)
        ),
    ),
    # Persona prose (frame + nouns/vocab), transcribed VERBATIM from prompt-pack §2.1.
    prose=ProductProse(
        frame_descriptor="CME E-mini S&P 500 futures",
        frame_tick_line="tick_size: 0.25 index points, 12.50 USD per tick per contract",
        noun="E-mini S&P 500 futures (ES)",
        noun_exchange="E-mini S&P 500 futures (ES, CME)",
        noun_hyphen="E-mini S&P 500 (ES)",
        vocab_tokens=("cme", "equities", "index", "spx"),
    ),
    # Emission-decision H3 entry-distance gate (Plan 1): 5m drift rung
    # (es_regime_cdf.json / da10c4f seed ladder). The "re-anchor in lockstep with
    # the template rungs" instruction that stood here was NOT followed by the
    # #129/D118 re-seed (5m drift 10.0 -> 5.0): halving a live emission gate is
    # not a side effect a display calibration gets to have. Needs its own control.
    emission_entry_distance_pts=10.0,
    # D553 reverses W5/D514's narrow ES band. Both of its reasons were refuted:
    # the client ring allocates at BAND_ROWS regardless, and the frame is sparse
    # so row_count costs no wire bytes. Coverage goes 97.9% to 100%.
    heatmap_band_rows=2048,
)
