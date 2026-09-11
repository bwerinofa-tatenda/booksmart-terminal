"""GC — the COMEX Gold Futures ProductSpec.

Instrument facts transcribed from current code:
- ``contract_multiplier=100`` — ``options/gex.py:13`` / ``options/engine.py`` literal.
- ``tick_size=0.10`` — ``signals/bias_tracker.py`` ``_TICK_SIZE``.
- ``reference_price=4585.0`` is the options spot fallback (``_SPOT_FALLBACK["GC"]``)
  and the synthetic-feed base. WP8 Δ3 refreshed the stale ``3400.0`` (~23% low) to
  the 2026-07-03 settle of ``4185.0``; D317 refreshed that to the 2026-08-20 tape at
  soak start, because 4185.0 had gone 8.7% low against a measured GCZ6 4584.40.
  What that costs is the SNAPSHOT, not the subscription: ``_build_snapshot``
  (``nats_options_feed.py:1706``) labels the spot ``"fallback"`` and ships it, so
  every options analytic prices against it while no fresh BBO exists. The strike
  band is unaffected, because ``_fresh_spot()`` returns ``None`` for a fallback and
  the retry loop refuses to subscribe a fallback-centred band on purpose (P9.6 /
  9.19, ``:1255-1258``). Spec field, EXCLUDED from the golden config fixture.

``market_hours`` (WP1b) encodes ``COMEX_GOLD_HOURS`` (18:00→17:00 ET, daily
break 17:00→18:00, no extra breaks, CME holidays). ``options`` (WP1c) carries the
GC Rithmic symbology + strike/expiry facts (verbatim from
``options/feeds/config.py``). ``prose`` (WP4) is left at its ``None`` default.
"""

from __future__ import annotations

from datetime import time
from zoneinfo import ZoneInfo

from ..core.contract_calendar import GCContractCalendar
from .base import (
    GCOptionSymbology,
    MarketHoursSpec,
    ProductProse,
    ProductSpec,
    RithmicOptionsSpec,
)
from .cme_holidays import CME_HOLIDAY_NAMES, CME_HOLIDAYS_2026

GC = ProductSpec(
    product_id="GC",
    name="COMEX Gold Futures",
    root_symbol="GC",
    exchange="COMEX",
    tick_size=0.10,
    tick_value=10.0,  # $ per tick per contract (tick_size * multiplier)
    contract_multiplier=100,  # oz per contract
    price_decimals=1,
    unit_label="USD per oz",
    reference_price=4585.0,  # D317: GCZ6 4584.40 on 2026-08-20; was stale 4185.0
    # even months G/J/M/Q/V/Z; expiry = 3rd-to-last business day of prior month;
    # FND = last business day of M-2.
    calendar=GCContractCalendar(),
    # COMEX Gold: opens 18:00 ET (Sun), closes 17:00 ET (Fri), daily maintenance
    # break 17:00→18:00 ET Mon–Thu, dark Saturday. Byte-identical to the old
    # ``COMEX_GOLD_HOURS`` GC helpers.
    market_hours=MarketHoursSpec(
        tz=ZoneInfo("America/New_York"),
        open=time(18, 0),
        close=time(17, 0),
        daily_break=(time(17, 0), time(18, 0)),
        extra_breaks=(),
        holidays=CME_HOLIDAYS_2026,
        holiday_names=CME_HOLIDAY_NAMES,
        cash_session=(time(9, 30), time(16, 0)),
    ),
    # GC options facts, transcribed verbatim from ``options/feeds/config.py``:
    # monthly OG root; the 25 live-probed weekly product codes (2026-06-04);
    # 12:30 America/Chicago termination wall time; near/far strike intervals.
    # Feeds the spec-derived defaults on ``OptionsConfig`` /
    # ``RithmicOptionsConfig`` (env still wins).
    options=RithmicOptionsSpec(
        underlying="GC",
        exchange="COMEX",
        monthly_roots=("OG",),
        weekly_roots=(
            "OG1", "OG2", "OG3", "OG4", "OG5",
            "G1M", "G2M", "G3M", "G4M", "G5M",
            "G1T", "G2T", "G3T", "G4T", "G5T",
            "G1W", "G2W", "G3W", "G4W", "G5W",
            "G1R", "G2R", "G3R", "G4R", "G5R",
        ),
        symbology=GCOptionSymbology(),
        expiry_local_time="12:30",
        expiry_timezone="America/Chicago",
        strike_interval_near=10.0,
        strike_interval_far=50.0,
    ),
    # Persona prose (WP1d frame + WP4 nouns/vocab), transcribed VERBATIM from the
    # prompt pack §2.1 so every parameterized code-side persona render stays
    # byte-identical to today's GC text (golden hashes + WP4 byte-identity gate).
    prose=ProductProse(
        frame_descriptor="COMEX gold futures",
        frame_tick_line="tick_size: 0.10 USD per oz, 10 USD per tick per contract",
        noun="gold futures (GC)",
        noun_exchange="gold futures (GC, COMEX)",
        noun_hyphen="gold-futures (GC)",
        vocab_tokens=("comex", "gold"),
    ),
    # Emission-decision H3 entry-distance gate (Plan 1). Seeded from the 5m drift
    # rung (gc_regime_cdf.json); ES/NQ carry their own da10c4f-seeded values.
    # DELIBERATELY NOT re-anchored by the #129/D118 ladder re-seed: that moved 5m
    # drift 10.0 -> 5.0, and following it would halve a LIVE EMISSION gate as a
    # side effect of a display calibration. Which signals may emit is its own
    # ruling with its own control; this value stays until that runs.
    emission_entry_distance_pts=10.0,
    # W5/D514: gold rests size well outside the mid plus or minus 512 ticks a
    # 1,024-row band gave it, so the band doubles. ES joined it under D553.
    heatmap_band_rows=2048,
)
