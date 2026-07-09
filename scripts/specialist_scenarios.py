"""Single-indicator SPECIALIST time-series scenarios + expert answer keys.

These evaluate a *specialist* role distinct from the micro-signal "brain" in
`signal_scenarios.py`. A specialist watches ONE indicator across an entire GC
session and files an end-of-observation report: not "what does the latest
snapshot say" but "how did this indicator EVOLVE, and what does its current
state mean IN LIGHT OF that path." A late divergence can overturn an all-day
trend; a freshly *confirmed* regime can validate one. The specialist sees only
its own indicator — the downstream brain fuses specialists later.

Nine specialists x three evolution archetypes = 27 scenarios:

  building/confirming     -> a regime builds and CONFIRMS (STRENGTHENING)
  peak -> divergence      -> strong, then the path diverges/exhausts (REVERSED/FADING)
  choppy/rotational       -> never persists, two-sided (CHOPPY / NEUTRAL)

Each indicator's readings use ONLY its real published fields (per the live
prompt-builder layer). Fidelity notes honoured here:
  * absorption_at_levels has NO `score` field -> answer keys read `level_outcome`
    (HELD/BROKEN/UNKNOWN), event `outcome`, `defender_type`, `volume_delta_ratio`.
  * delta `reward_check` respects the real floors (5m |Δ|>=200 & |ret|>=5.0pt;
    15m 500/12.5; 30m 600/15.0) so REWARDED/UNREWARDED/DIVERGENT are self-consistent.
  * SVI `flow_regime` is the CONFIRMED regime (k consecutive closes); TRENDING needs
    |signed_pressure|>0.13 AND |snr|>0.40 AND full warm-up; ABSORBING needs
    pressure_price_divergence True; persistence_lag1 collapses toward 0 on trends.
  * program `window_fill_pct` = duration/240s; confidence floor 0.6; HYBRID = two
    engines agree; a decaying ofi_zscore under a long duration = exhaustion.

Fidelity conventions for the four added specialists (the answer keys honour them):
  * options short-gamma is FUEL not ignition -> a directional REVERSAL is never
    confirmable from the suite's own fields (no signed flow, no own price); the
    exhaustion call stays NEUTRAL.
  * large_trades is PRICE-BLIND -> ABSORBED/CLIMAX are HYPOTHESES, never confirmed;
    a below-threshold net-out + staleness reads as a fading footprint, bias NEUTRAL.
  * volume_profile has NO own current price -> never assert price-vs-level; the
    exhaustion call is framed as rejection RISK (stalled developing POC, decaying
    POC delta, no fresh high-side HVN), not a confirmed reversal.
  * any HELD/REJECTED absorption row carries `volume_delta_ratio >= 0.20` — the
    `min_one_sided_ratio=0.60` event gate implies `|buy-sell|/total >= 0.20`.
"""

from __future__ import annotations

# Shared vocab the specialist must emit.
_TRAJ = "STRENGTHENING | FADING | REVERSED | STABLE | CHOPPY"


def _contract(display_indicator: str, states: str) -> str:
    indicator = display_indicator
    return f"""## Your report
You have observed ONLY the **{indicator}** indicator for {{symbol}}, across the
whole session. Its readings are below in time order, OLDEST FIRST. You see
nothing else — no other indicator, no price beyond what {indicator} encodes.

Read the EVOLUTION, not just the last row: find where regimes build, confirm,
fade, reverse or diverge, and judge what the CURRENT reading means GIVEN the
whole day's path. CURRENT_BIAS = the directional lean you would ACT on now given
the whole path — NOT merely the sign of the latest or cumulative value; when the
indicator's own signal has weakened, diverged or been absorbed against its
earlier direction, the actionable bias eases toward NEUTRAL or flips, even if a
running total still leans the old way. TRAJECTORY = how THIS indicator's own
primary directional signal evolved across the session (STRENGTHENING / FADING /
REVERSED / STABLE / CHOPPY), judged from its start-of-day baseline. State your
reasoning, then output EXACTLY this block and nothing before it:

SPECIALIST: {indicator}
=== READ ===
CURRENT_BIAS: <LONG | SHORT | NEUTRAL>
STATE: <{states}>
TRAJECTORY: <{_TRAJ}>
CONFIDENCE: <0.00-1.00>
ONE_LINE: <one sentence — your current call given how the day evolved>
=== REPORT ===
<3-6 sentences: how {indicator} evolved across the session, the decisive
transition(s), and what the current reading means IN LIGHT OF that path>
KEY_TRANSITIONS:
- <time>: <what changed and why it matters>
"""


def _prompt(*, display_indicator, tag, states, symbol, session, readings):
    indicator = display_indicator
    body = "\n".join(f'<{tag} t="{t}">{fields}</{tag}>' for t, fields in readings)
    contract = _contract(indicator, states).replace("{symbol}", symbol)
    return f"""## {indicator} Specialist — Session Review Request

Symbol: {symbol} | Session window: {session}

<readings indicator="{indicator}" order="oldest_first">
{body}
</readings>

{contract}"""


SVI_STATES = "TRENDING_LONG | TRENDING_SHORT | DRIFT_LONG | DRIFT_SHORT | ABSORBING | CHOPPY | NEUTRAL"
DELTA_STATES = "TRENDING | DIVERGENT | UNREWARDED | BALANCED"
PROGRAM_STATES = "BUY_PROGRAM | SELL_PROGRAM | NEUTRAL"
LIQ_STATES = "CONTINUATION | ABSORPTION_WALL | BREAKOUT | TWO_SIDED"
VP_STATES = "CONTINUATION | REVERSAL | BALANCE"
LARGE_TRADE_STATES = "CONTINUATION | ABSORBED | CLIMAX | TWO_SIDED | NEUTRAL"
OPTIONS_STATES = "CONTINUATION | REVERSAL | BALANCE"


# ════════════════════════════════════════════════════════════════════════════
# 1. SVI  (flow_regime / signed_pressure / persistence_lag1 / lead_corr_k / ...)
# ════════════════════════════════════════════════════════════════════════════
_SVI_BUILDING = _prompt(
    display_indicator="svi", tag="svi", states=SVI_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "flow_regime NEUTRAL; instant_regime NEUTRAL; signed_pressure_short +0.04; signed_pressure_long +0.06; persistence_lag1 -0.02; lead_corr_k +0.05; run_length 1; sign_flip_rate 0.48; snr +0.12; pressure_price_divergence False; buckets_completed 6; regime_age_s 360"),
        ("03:00 Asia", "flow_regime NEUTRAL; instant_regime DRIFT_LONG; signed_pressure_short +0.11; signed_pressure_long +0.10; persistence_lag1 0.01; lead_corr_k +0.18; run_length 3; sign_flip_rate 0.36; snr +0.28; pressure_price_divergence False; buckets_completed 13; regime_age_s 2400"),
        ("07:30 London", "flow_regime DRIFT_LONG; instant_regime DRIFT_LONG; signed_pressure_short +0.18; signed_pressure_long +0.16; persistence_lag1 0.04; lead_corr_k +0.30; run_length 6; sign_flip_rate 0.28; snr +0.42; pressure_price_divergence False; buckets_completed 18; regime_age_s 1500"),
        ("10:30 London", "flow_regime TRENDING_LONG; instant_regime TRENDING_LONG; signed_pressure_short +0.31; signed_pressure_long +0.28; persistence_lag1 0.05; lead_corr_k +0.39; run_length 10; sign_flip_rate 0.20; snr +0.58; pressure_price_divergence False; buckets_completed 22; regime_age_s 1800"),
        ("12:30 NY1", "flow_regime TRENDING_LONG; instant_regime TRENDING_LONG; signed_pressure_short +0.36; signed_pressure_long +0.33; persistence_lag1 0.03; lead_corr_k +0.44; run_length 14; sign_flip_rate 0.18; snr +0.66; pressure_price_divergence False; buckets_completed 28; regime_age_s 3600"),
        ("14:30 NY2", "flow_regime TRENDING_LONG; instant_regime TRENDING_LONG; signed_pressure_short +0.38; signed_pressure_long +0.35; persistence_lag1 0.04; lead_corr_k +0.46; run_length 17; sign_flip_rate 0.16; snr +0.69; pressure_price_divergence False; buckets_completed 34; regime_age_s 5400"),
    ],
)

_SVI_EXHAUSTION = _prompt(
    display_indicator="svi", tag="svi", states=SVI_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "flow_regime NEUTRAL; instant_regime DRIFT_LONG; signed_pressure_short +0.10; signed_pressure_long +0.11; persistence_lag1 -0.03; lead_corr_k +0.12; run_length 2; sign_flip_rate 0.40; snr +0.22; pressure_price_divergence False; buckets_completed 7; regime_age_s 420"),
        ("03:00 Asia", "flow_regime DRIFT_LONG; instant_regime DRIFT_LONG; signed_pressure_short +0.17; signed_pressure_long +0.15; persistence_lag1 0.02; lead_corr_k +0.26; run_length 4; sign_flip_rate 0.30; snr +0.37; pressure_price_divergence False; buckets_completed 14; regime_age_s 1500"),
        ("07:30 London", "flow_regime TRENDING_LONG; instant_regime TRENDING_LONG; signed_pressure_short +0.34; signed_pressure_long +0.30; persistence_lag1 0.06; lead_corr_k +0.41; run_length 9; sign_flip_rate 0.18; snr +0.62; pressure_price_divergence False; buckets_completed 22; regime_age_s 5400"),
        ("11:00 NY1", "flow_regime TRENDING_LONG; instant_regime TRENDING_LONG; signed_pressure_short +0.33; signed_pressure_long +0.34; persistence_lag1 0.04; lead_corr_k +0.27; run_length 14; sign_flip_rate 0.20; snr +0.54; pressure_price_divergence False; buckets_completed 28; regime_age_s 9000"),
        ("12:30 NY1", "flow_regime TRENDING_LONG; instant_regime ABSORBING; signed_pressure_short +0.41; signed_pressure_long +0.39; persistence_lag1 0.03; lead_corr_k +0.09; run_length 17; sign_flip_rate 0.22; snr +0.50; pressure_price_divergence True; buckets_completed 31; regime_age_s 900"),
        ("14:00 NY2", "flow_regime ABSORBING; instant_regime ABSORBING; signed_pressure_short +0.45; signed_pressure_long +0.43; persistence_lag1 0.05; lead_corr_k +0.02; run_length 19; sign_flip_rate 0.24; snr +0.47; pressure_price_divergence True; buckets_completed 35; regime_age_s 2400"),
    ],
)

_SVI_CHOP = _prompt(
    display_indicator="svi", tag="svi", states=SVI_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "flow_regime NEUTRAL; instant_regime NEUTRAL; signed_pressure_short -0.03; signed_pressure_long +0.02; persistence_lag1 -0.18; lead_corr_k -0.04; run_length 1; sign_flip_rate 0.58; snr +0.05; pressure_price_divergence False; buckets_completed 8; regime_age_s 300"),
        ("03:00 Asia", "flow_regime NEUTRAL; instant_regime DRIFT_LONG; signed_pressure_short +0.09; signed_pressure_long +0.07; persistence_lag1 -0.06; lead_corr_k +0.08; run_length 2; sign_flip_rate 0.50; snr +0.18; pressure_price_divergence False; buckets_completed 14; regime_age_s 600"),
        ("07:30 London", "flow_regime CHOPPY; instant_regime CHOPPY; signed_pressure_short -0.04; signed_pressure_long -0.03; persistence_lag1 -0.20; lead_corr_k -0.06; run_length 1; sign_flip_rate 0.56; snr -0.10; pressure_price_divergence False; buckets_completed 20; regime_age_s 360"),
        ("10:30 London", "flow_regime NEUTRAL; instant_regime DRIFT_LONG; signed_pressure_short +0.06; signed_pressure_long +0.08; persistence_lag1 -0.04; lead_corr_k +0.06; run_length 2; sign_flip_rate 0.49; snr +0.14; pressure_price_divergence False; buckets_completed 26; regime_age_s 480"),
        ("12:30 NY1", "flow_regime CHOPPY; instant_regime NEUTRAL; signed_pressure_short -0.02; signed_pressure_long +0.01; persistence_lag1 -0.16; lead_corr_k +0.01; run_length 1; sign_flip_rate 0.55; snr +0.03; pressure_price_divergence False; buckets_completed 31; regime_age_s 300"),
        ("14:30 NY2", "flow_regime CHOPPY; instant_regime CHOPPY; signed_pressure_short -0.04; signed_pressure_long -0.03; persistence_lag1 -0.19; lead_corr_k -0.03; run_length 1; sign_flip_rate 0.57; snr -0.08; pressure_price_divergence False; buckets_completed 37; regime_age_s 360"),
    ],
)


# ════════════════════════════════════════════════════════════════════════════
# 2. Cumulative delta  (killzone_cvd + per-TF delta/fill/returns + reward_check)
# ════════════════════════════════════════════════════════════════════════════
_DELTA_BUILDING = _prompt(
    display_indicator="cumulative_delta", tag="delta", states=DELTA_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "killzone_cvd +210; 5m delta +120 (fill 0.55, ret +0.4); 15m +260 (fill 0.50, ret +1.1); reward_check: (5m/15m below delta floor — no verdict)"),
        ("03:00 Asia", "killzone_cvd +1300; 5m delta +250 (fill 0.80, ret +6.0); 15m +560 (fill 0.70, ret +13.0); 30m +900 (fill 0.55, ret +16.0); reward_check 5m REWARDED, 15m REWARDED, 30m REWARDED"),
        ("07:30 London", "killzone_cvd +2600; 5m delta +330 (fill 0.90, ret +7.2); 15m +880 (fill 0.85, ret +15.5); 30m +1500 (fill 0.75, ret +19.0); reward_check 5m REWARDED, 15m REWARDED, 30m REWARDED"),
        ("10:30 London", "killzone_cvd +3500; 5m delta +300 (fill 0.90, ret +6.4); 15m +820 (fill 0.85, ret +14.0); 30m +1650 (fill 0.80, ret +18.5); reward_check 5m REWARDED, 15m REWARDED, 30m REWARDED"),
        ("12:30 NY1", "killzone_cvd +4400; 5m delta +360 (fill 0.90, ret +7.8); 15m +940 (fill 0.85, ret +16.0); 30m +1800 (fill 0.80, ret +21.0); reward_check 5m REWARDED, 15m REWARDED, 30m REWARDED"),
        ("14:30 NY2", "killzone_cvd +5100; 5m delta +340 (fill 0.90, ret +7.0); 15m +900 (fill 0.85, ret +15.0); 30m +1750 (fill 0.80, ret +20.0); reward_check 5m REWARDED, 15m REWARDED, 30m REWARDED"),
    ],
)

_DELTA_DIVERGENCE = _prompt(
    display_indicator="cumulative_delta", tag="delta", states=DELTA_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "killzone_cvd +300; 5m delta +130 (fill 0.55, ret +0.5); 15m +280 (fill 0.50, ret +1.2); reward_check: (below delta floor — no verdict)"),
        ("03:00 Asia", "killzone_cvd +1500; 5m delta +260 (fill 0.80, ret +6.2); 15m +560 (fill 0.70, ret +13.4); 30m +950 (fill 0.55, ret +16.5); reward_check 5m REWARDED, 15m REWARDED, 30m REWARDED"),
        ("07:30 London", "killzone_cvd +3200; 5m delta +340 (fill 0.90, ret +7.0); 15m +900 (fill 0.80, ret +15.2); 30m +1500 (fill 0.75, ret +18.4); reward_check 5m REWARDED, 15m REWARDED, 30m REWARDED"),
        ("10:30 London", "killzone_cvd +4300; 5m delta +300 (fill 0.90, ret +2.1); 15m +820 (fill 0.85, ret +9.0); 30m +1700 (fill 0.80, ret +16.0); reward_check 5m UNREWARDED(BUY), 15m UNREWARDED(BUY), 30m REWARDED"),
        ("12:30 NY1", "killzone_cvd +5100; 5m delta +280 (fill 0.90, ret -1.4); 15m +640 (fill 0.85, ret -3.0); 30m +1500 (fill 0.80, ret +6.0); reward_check 5m DIVERGENT(BUY), 15m DIVERGENT(BUY), 30m UNREWARDED(BUY)"),
        ("14:30 NY2", "killzone_cvd +5600; 5m delta +250 (fill 0.90, ret -2.6); 15m +520 (fill 0.85, ret -7.0); 30m +900 (fill 0.75, ret -4.0); reward_check 5m DIVERGENT(BUY), 15m DIVERGENT(BUY), 30m DIVERGENT(BUY)"),
    ],
)

_DELTA_CHOP = _prompt(
    display_indicator="cumulative_delta", tag="delta", states=DELTA_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "killzone_cvd +40; 5m delta +30 (fill 0.55, ret +0.2); 15m -50 (fill 0.50, ret -0.3); reward_check: (below delta floor — no verdict)"),
        ("03:00 Asia", "killzone_cvd -20; 5m delta -60 (fill 0.70, ret -0.4); 15m +40 (fill 0.65, ret +0.2); 30m -90 (fill 0.50, ret -0.6); reward_check: (below delta floor — no verdict)"),
        ("07:30 London", "killzone_cvd +110; 5m delta +90 (fill 0.80, ret +0.5); 15m +60 (fill 0.70, ret +0.4); 30m +30 (fill 0.55, ret +0.1); reward_check: (below delta floor — no verdict)"),
        ("10:30 London", "killzone_cvd +60; 5m delta -40 (fill 0.80, ret -0.2); 15m -110 (fill 0.75, ret -0.7); 30m +50 (fill 0.60, ret +0.3); reward_check: (below delta floor — no verdict)"),
        ("12:30 NY1", "killzone_cvd +130; 5m delta +70 (fill 0.85, ret +0.4); 15m +30 (fill 0.75, ret +0.1); 30m +120 (fill 0.65, ret +0.6); reward_check: (below delta floor — no verdict)"),
        ("14:30 NY2", "killzone_cvd +90; 5m delta -20 (fill 0.85, ret -0.1); 15m +80 (fill 0.75, ret +0.5); 30m -40 (fill 0.65, ret -0.2); reward_check: (below delta floor — no verdict)"),
    ],
)


# ════════════════════════════════════════════════════════════════════════════
# 3. Buy/sell program  (OFI regime / confidence / ofi_zscore / duration / method)
# ════════════════════════════════════════════════════════════════════════════
_PROGRAM_BUILDING = _prompt(
    display_indicator="buysell_program", tag="program", states=PROGRAM_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "regime NEUTRAL; confidence n/a; ofi_zscore +0.4; duration_s 0; window_fill_pct 0.00; flow_concentration diffuse (0.15); method n/a; meta_order_top_share 0.10"),
        ("03:00 Asia", "regime NEUTRAL; confidence n/a; ofi_zscore +1.2; duration_s 0; window_fill_pct 0.00; flow_concentration mixed (0.34); method n/a; meta_order_top_share 0.22"),
        ("07:30 London", "regime BUY_PROGRAM; confidence 0.64; ofi_zscore +1.8; duration_s 300; window_fill_pct 1.00; flow_concentration mixed (0.41); method THRESHOLD; meta_order_top_share 0.30"),
        ("09:30 London", "regime BUY_PROGRAM; confidence 0.82; ofi_zscore +2.2; duration_s 720; window_fill_pct 1.00; flow_concentration concentrated (0.55); method HYBRID; meta_order_top_share 0.43"),
        ("12:30 NY1", "regime BUY_PROGRAM; confidence 0.86; ofi_zscore +2.4; duration_s 1500; window_fill_pct 1.00; flow_concentration concentrated (0.58); method HYBRID; meta_order_top_share 0.46"),
        ("14:30 NY2", "regime BUY_PROGRAM; confidence 0.84; ofi_zscore +2.3; duration_s 2100; window_fill_pct 1.00; flow_concentration concentrated (0.54); method HYBRID; meta_order_top_share 0.44"),
    ],
)

_PROGRAM_EXHAUSTION = _prompt(
    display_indicator="buysell_program", tag="program", states=PROGRAM_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "regime NEUTRAL; confidence n/a; ofi_zscore +0.5; duration_s 0; window_fill_pct 0.00; flow_concentration diffuse (0.16); method n/a; meta_order_top_share 0.11"),
        ("03:00 Asia", "regime BUY_PROGRAM; confidence 0.66; ofi_zscore +1.9; duration_s 300; window_fill_pct 1.00; flow_concentration mixed (0.38); method THRESHOLD; meta_order_top_share 0.31"),
        ("07:30 London", "regime BUY_PROGRAM; confidence 0.86; ofi_zscore +2.4; duration_s 900; window_fill_pct 1.00; flow_concentration concentrated (0.57); method HYBRID; meta_order_top_share 0.45"),
        ("10:30 London", "regime BUY_PROGRAM; confidence 0.74; ofi_zscore +1.9; duration_s 1800; window_fill_pct 1.00; flow_concentration mixed (0.40); method THRESHOLD; meta_order_top_share 0.33"),
        ("12:30 NY1", "regime BUY_PROGRAM; confidence 0.66; ofi_zscore +1.2; duration_s 2700; window_fill_pct 1.00; flow_concentration mixed (0.28); method THRESHOLD; meta_order_top_share 0.24"),
        ("14:30 NY2", "regime BUY_PROGRAM; confidence 0.61; ofi_zscore +0.8; duration_s 3300; window_fill_pct 1.00; flow_concentration diffuse (0.19); method THRESHOLD; meta_order_top_share 0.18"),
    ],
)

_PROGRAM_CHOP = _prompt(
    display_indicator="buysell_program", tag="program", states=PROGRAM_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "regime NEUTRAL; confidence n/a; ofi_zscore +0.6; duration_s 0; window_fill_pct 0.00; flow_concentration diffuse (0.14); method n/a; meta_order_top_share 0.10"),
        ("03:00 Asia", "regime BUY_PROGRAM; confidence 0.61; ofi_zscore +1.6; duration_s 120; window_fill_pct 0.50; flow_concentration mixed (0.31); method THRESHOLD; meta_order_top_share 0.20"),
        ("07:30 London", "regime NEUTRAL; confidence n/a; ofi_zscore -0.5; duration_s 0; window_fill_pct 0.00; flow_concentration diffuse (0.17); method n/a; meta_order_top_share 0.12"),
        ("10:30 London", "regime SELL_PROGRAM; confidence 0.61; ofi_zscore -1.7; duration_s 90; window_fill_pct 0.38; flow_concentration mixed (0.29); method THRESHOLD; meta_order_top_share 0.19"),
        ("12:30 NY1", "regime NEUTRAL; confidence n/a; ofi_zscore +0.3; duration_s 0; window_fill_pct 0.00; flow_concentration diffuse (0.18); method n/a; meta_order_top_share 0.13"),
        ("14:30 NY2", "regime BUY_PROGRAM; confidence 0.61; ofi_zscore +1.6; duration_s 60; window_fill_pct 0.25; flow_concentration mixed (0.27); method THRESHOLD; meta_order_top_share 0.18"),
    ],
)


# ════════════════════════════════════════════════════════════════════════════
# 4. Liquidity suite  (heatmap STACKING/PULLING + absorption_at_levels + targets)
# ════════════════════════════════════════════════════════════════════════════
_LIQ_CONTINUATION = _prompt(
    display_indicator="liquidity", tag="liquidity", states=LIQ_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "heatmap_regime RANGE (conf 0.4); levels: 3312.0 resistance persistence_pct 0.40 block_flag false; 3300.0 support persistence_pct 0.55 block_flag false; dynamics: none; absorption_at_levels: none; targets: none"),
        ("03:00 Asia", "heatmap_regime TRANSITIONAL (conf 0.5); levels: 3318.0 resistance persistence_pct 0.52 block_flag false; 3308.0 support persistence_pct 0.66 block_flag true (blk:24@300s); dynamics: BUY-side STACKING MEDIUM at 3308 (implication BULLISH); absorption_at_levels: none; targets: 3318.0 tier:C"),
        ("07:30 London", "heatmap_regime UPTREND (conf 0.6); levels: 3318.0 resistance persistence_pct 0.58 block_flag false; 3312.0 support persistence_pct 0.74 block_flag true (blk:30@900s); dynamics: SELL-side PULLING MEDIUM at 3318 (implication BULLISH, offers thinning ahead); absorption_at_levels: 3312.0 event outcome HELD method ABSORPTION defender_type institutional volume_delta_ratio 0.30 level_outcome HELD; targets: 3325.0 tier:B"),
        ("10:30 London", "heatmap_regime UPTREND (conf 0.7); levels: 3325.0 resistance persistence_pct 0.50 block_flag false; 3318.0 support persistence_pct 0.78 block_flag true (blk:36@1500s); dynamics: SELL-side PULLING LARGE at 3325 (implication BULLISH); BUY-side STACKING MEDIUM at 3318 (implication BULLISH); absorption_at_levels: none; targets: 3330.0 tier:B conf"),
        ("12:30 NY1", "heatmap_regime UPTREND (conf 0.7); levels: 3325.0 former-resistance now support persistence_pct 0.62 block_flag true (blk:40@600s); 3330.0 resistance persistence_pct 0.44 block_flag false; dynamics: BUY-side STACKING LARGE at 3325 (implication BULLISH); absorption_at_levels: 3325.0 event outcome BROKEN method IMPACT level_swept true volume_delta_ratio 0.62 level_outcome BROKEN (cleared with follow-through); targets: 3330.0 tier:A conf, 3338.0 tier:B"),
        ("14:30 NY2", "heatmap_regime UPTREND (conf 0.7); levels: 3330.0 support persistence_pct 0.58 block_flag true (blk:44@900s); 3338.0 resistance persistence_pct 0.40 block_flag false; dynamics: SELL-side PULLING MEDIUM at 3338 (implication BULLISH); absorption_at_levels: none; targets: 3338.0 tier:A conf"),
    ],
)

_LIQ_ABSORPTION = _prompt(
    display_indicator="liquidity", tag="liquidity", states=LIQ_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "heatmap_regime RANGE (conf 0.4); levels: 3348.0 resistance persistence_pct 0.45 block_flag false; 3336.0 support persistence_pct 0.50 block_flag false; dynamics: none; absorption_at_levels: none; targets: 3348.0 tier:C"),
        ("03:00 Asia", "heatmap_regime TRANSITIONAL (conf 0.5); levels: 3348.0 resistance persistence_pct 0.58 block_flag true (blk:28@600s); dynamics: BUY-side STACKING MEDIUM below at 3340 (implication BULLISH); absorption_at_levels: none; targets: 3348.0 tier:B"),
        ("07:30 London", "heatmap_regime TRANSITIONAL (conf 0.5); levels: 3348.0 resistance persistence_pct 0.70 block_flag true (blk:42@1800s); dynamics: SELL-side STACKING MEDIUM at 3348 (implication BEARISH, offers reinforcing); absorption_at_levels: 3348.0 event outcome HELD method ABSORPTION defender_type institutional volume_delta_ratio 0.55 level_swept false level_outcome HELD; targets: 3342.0 tier:C"),
        ("10:30 London", "heatmap_regime RANGE (conf 0.5); levels: 3348.0 resistance persistence_pct 0.80 block_flag true (blk:55@3000s); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); absorption_at_levels: 3348.0 event outcome HELD method ABSORPTION defender_type institutional volume_delta_ratio 0.66 level_swept false level_outcome HELD; targets: none above"),
        ("12:30 NY1", "heatmap_regime RANGE (conf 0.6); levels: 3348.0 resistance persistence_pct 0.86 block_flag true (blk:60@5400s); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); absorption_at_levels: 3348.0 event outcome HELD method ABSORPTION defender_type institutional volume_delta_ratio 0.72 level_swept false level_outcome HELD (aggressive buys absorbed, price stalls); targets: 3340.0 tier:B (POC magnet below)"),
        ("14:30 NY2", "heatmap_regime RANGE (conf 0.6); levels: 3348.0 resistance persistence_pct 0.88 block_flag true (blk:62@7200s); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); absorption_at_levels: 3348.0 event outcome HELD method ABSORPTION defender_type institutional volume_delta_ratio 0.74 level_swept false level_outcome HELD; targets: 3340.0 tier:B, 3336.0 tier:C"),
    ],
)

_LIQ_TWO_SIDED = _prompt(
    display_indicator="liquidity", tag="liquidity", states=LIQ_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "heatmap_regime RANGE (conf 0.5); levels: 3311.0 resistance persistence_pct 0.62 block_flag false; 3299.0 support persistence_pct 0.60 block_flag false; dynamics: none; absorption_at_levels: none; targets: none"),
        ("03:00 Asia", "heatmap_regime RANGE (conf 0.6); levels: 3311.0 resistance persistence_pct 0.70 block_flag true (blk:26@1200s); 3299.0 support persistence_pct 0.68 block_flag true (blk:24@1200s); dynamics: SELL-side STACKING MEDIUM at 3311 (implication BEARISH); BUY-side STACKING MEDIUM at 3299 (implication BULLISH); absorption_at_levels: none; targets: none"),
        ("07:30 London", "heatmap_regime RANGE (conf 0.6); levels: 3311.0 resistance persistence_pct 0.74 block_flag true (blk:30@2400s); 3299.0 support persistence_pct 0.72 block_flag true (blk:28@2400s); dynamics: two-sided STACKING bracketing; absorption_at_levels: 3311.0 event outcome REJECTED method ABSORPTION volume_delta_ratio 0.22 level_outcome HELD; 3299.0 event outcome REJECTED method ABSORPTION volume_delta_ratio 0.20 level_outcome HELD; targets: none"),
        ("10:30 London", "heatmap_regime RANGE (conf 0.6); levels: 3311.0 resistance persistence_pct 0.76 block_flag true (blk:32@3600s); 3299.0 support persistence_pct 0.75 block_flag true (blk:30@3600s); dynamics: two-sided STACKING bracketing; absorption_at_levels: 3299.0 event outcome HELD method ABSORPTION defender_type retail volume_delta_ratio 0.22 level_outcome HELD; targets: none"),
        ("12:30 NY1", "heatmap_regime RANGE (conf 0.7); levels: 3311.0 resistance persistence_pct 0.80 block_flag true (blk:34@5400s); 3299.0 support persistence_pct 0.78 block_flag true (blk:32@5400s); dynamics: two-sided STACKING bracketing; absorption_at_levels: 3311.0 event outcome REJECTED method ABSORPTION volume_delta_ratio 0.21 level_outcome HELD; targets: none"),
        ("14:30 NY2", "heatmap_regime RANGE (conf 0.7); levels: 3311.0 resistance persistence_pct 0.82 block_flag true (blk:36@7200s); 3299.0 support persistence_pct 0.80 block_flag true (blk:34@7200s); dynamics: two-sided STACKING bracketing; absorption_at_levels: 3299.0 event outcome REJECTED method ABSORPTION volume_delta_ratio 0.22 level_outcome HELD; targets: none"),
    ],
)


# ════════════════════════════════════════════════════════════════════════════
# 5. Absorption  (event/sweep bursts + absorption_at_levels book rows)
#    Told SPECIALIST: liquidity (ships inside liquidity contract); judged absorption.
# ════════════════════════════════════════════════════════════════════════════
_ABSORPTION_BUILDING = _prompt(
    display_indicator="liquidity", tag="liquidity", states=LIQ_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "absorption_event: outcome HELD @ 3320.0 side BUY vol 60 vdr 0.30 disp +1.2t peak_disp 2.0t refill 0.9 one_sided true; absorption_at_levels: HELD [retail] ABSORPTION | abs @ 3320.0 BUY (vol:60, vdr:0.30, disp:+1.2t) at resistance zone 3320.0 (liq:140, baseline:140, now:150, level_persist:42%, orders:9); heatmap_regime TRANSITIONAL (conf 0.5); dynamics: none; targets: 3320.0 tier:C"),
        ("03:00 Asia", "absorption_event: outcome HELD @ 3324.0 side BUY vol 95 vdr 0.34 disp +2.0t peak_disp 3.0t refill 0.7 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3324.0 BUY (vol:95, vdr:0.34, disp:+2.0t) at resistance zone 3324.0 (liq:180, baseline:180, now:120, level_persist:50%, orders:7); heatmap_regime TRANSITIONAL (conf 0.5); dynamics: BUY-side STACKING MEDIUM below at 3318 (implication BULLISH); targets: 3324.0 tier:C"),
        ("07:30 London", "absorption_event: outcome HELD @ 3328.0 side BUY vol 120 vdr 0.40 disp +2.4t peak_disp 3.0t refill 0.55 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3328.0 BUY (vol:120, vdr:0.40, disp:+2.4t) at resistance zone 3328.0 (liq:160, baseline:160, now:80, level_persist:46%, orders:5); heatmap_regime UPTREND (conf 0.6); dynamics: SELL-side PULLING MEDIUM at 3328 (implication BULLISH, offers thinning); targets: 3332.0 tier:B"),
        ("10:30 London", "absorption_sweep: detection_method RATIO outcome BROKEN @ 3328.0 side BUY vol 150 vdr 0.74 disp +4.0t price_impact 0.40 one_sided true; absorption_at_levels: BROKEN(swept) [institutional] RATIO | abs @ 3328.0 BUY (vol:150, vdr:0.74, disp:+4.0t) at resistance zone 3328.0 (liq:120, baseline:120, now:60, level_persist:38%, orders:4); heatmap_regime UPTREND (conf 0.7); dynamics: BUY-side STACKING LARGE below at 3326 (implication BULLISH); targets: 3338.0 tier:B"),
        ("12:30 NY1", "absorption_sweep: detection_method IMPACT outcome BROKEN @ 3334.0 side BUY vol 210 vdr 0.82 disp +6.5t price_impact 0.65 one_sided true; absorption_at_levels: BROKEN(swept) [institutional] IMPACT | abs @ 3334.0 BUY (vol:210, vdr:0.82, disp:+6.5t) at resistance zone 3334.0 (liq:90, baseline:90, now:30, level_persist:30%, orders:3); heatmap_regime UPTREND (conf 0.7); dynamics: BUY-side STACKING LARGE at 3334 (implication BULLISH); targets: 3338.0 tier:A conf, 3346.0 tier:B"),
        ("14:30 NY2", "absorption_sweep: detection_method IMPACT outcome BROKEN @ 3340.0 side BUY vol 230 vdr 0.85 disp +7.0t price_impact 0.70 one_sided true; absorption_at_levels: BROKEN(swept) [institutional] IMPACT | abs @ 3340.0 BUY (vol:230, vdr:0.85, disp:+7.0t) at resistance zone 3340.0 (liq:80, baseline:80, now:25, level_persist:28%, orders:3); heatmap_regime UPTREND (conf 0.7); dynamics: SELL-side PULLING MEDIUM at 3346 (implication BULLISH); targets: 3346.0 tier:A conf"),
    ],
)

_ABSORPTION_EXHAUSTION = _prompt(
    display_indicator="liquidity", tag="liquidity", states=LIQ_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "absorption_event: outcome HELD @ 3348.0 side BUY vol 70 vdr 0.30 disp +0.8t peak_disp 2.0t refill 0.8 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:70, vdr:0.30, disp:+0.8t) at resistance zone 3348.0 (liq:200, baseline:200, now:210, level_persist:45%, orders:11); heatmap_regime TRANSITIONAL (conf 0.5); dynamics: none; targets: 3348.0 tier:C"),
        ("03:00 Asia", "absorption_event: outcome HELD @ 3348.0 side BUY vol 110 vdr 0.40 disp +1.0t peak_disp 2.5t refill 0.9 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:110, vdr:0.40, disp:+1.0t) at resistance zone 3348.0 (liq:240, baseline:240, now:280, level_persist:58%, orders:13); heatmap_regime TRANSITIONAL (conf 0.5); dynamics: SELL-side STACKING MEDIUM at 3348 (implication BEARISH, offers reinforcing); targets: 3342.0 tier:C"),
        ("07:30 London", "absorption_event: outcome HELD @ 3348.0 side BUY vol 150 vdr 0.55 disp +1.2t peak_disp 3.0t refill None one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:150, vdr:0.55, disp:+1.2t) at resistance zone 3348.0 (liq:300, baseline:300, now:320, level_persist:70%, orders:14); heatmap_regime RANGE (conf 0.5); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); targets: none above"),
        ("10:30 London", "absorption_event: outcome HELD @ 3348.0 side BUY vol 180 vdr 0.62 disp +1.0t peak_disp 3.0t refill 0.95 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:180, vdr:0.62, disp:+1.0t) at resistance zone 3348.0 (liq:360, baseline:360, now:380, level_persist:80%, orders:15); heatmap_regime RANGE (conf 0.5); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); targets: 3340.0 tier:B (POC magnet below)"),
        ("12:30 NY1", "absorption_event: outcome HELD @ 3348.0 side BUY vol 220 vdr 0.70 disp +0.8t peak_disp 2.5t refill 1.0 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:220, vdr:0.70, disp:+0.8t) at resistance zone 3348.0 (liq:420, baseline:420, now:440, level_persist:86%, orders:16); heatmap_regime RANGE (conf 0.6); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); targets: 3340.0 tier:B, 3336.0 tier:C"),
        ("14:30 NY2", "absorption_event: outcome HELD @ 3348.0 side BUY vol 250 vdr 0.74 disp +0.6t peak_disp 2.0t refill 1.0 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:250, vdr:0.74, disp:+0.6t) at resistance zone 3348.0 (liq:460, baseline:460, now:470, level_persist:88%, orders:16); heatmap_regime RANGE (conf 0.6); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); targets: 3340.0 tier:B, 3336.0 tier:C"),
    ],
)

_ABSORPTION_CHOP = _prompt(
    display_indicator="liquidity", tag="liquidity", states=LIQ_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "absorption_event: outcome HELD @ 3311.0 side BUY vol 80 vdr 0.22 disp +1.0t peak_disp 2.0t refill 0.8 one_sided true; absorption_at_levels: HELD [retail] ABSORPTION | abs @ 3311.0 BUY (vol:80, vdr:0.22, disp:+1.0t) at resistance zone 3311.0 (liq:160, baseline:160, now:170, level_persist:55%, orders:10); heatmap_regime RANGE (conf 0.5); dynamics: SELL-side STACKING MEDIUM at 3311 (implication BEARISH); targets: none"),
        ("03:00 Asia", "absorption_event: outcome HELD @ 3299.0 side SELL vol 85 vdr 0.24 disp -1.0t peak_disp 2.0t refill 0.85 one_sided true; absorption_at_levels: HELD [retail] ABSORPTION | abs @ 3299.0 SELL (vol:85, vdr:0.24, disp:-1.0t) at support zone 3299.0 (liq:165, baseline:165, now:175, level_persist:56%, orders:10); heatmap_regime RANGE (conf 0.6); dynamics: BUY-side STACKING MEDIUM at 3299 (implication BULLISH); targets: none"),
        ("07:30 London", "absorption_event: outcome REJECTED @ 3311.0 side BUY vol 95 vdr 0.30 disp +5.5t peak_disp 5.5t refill 0.6 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3311.0 BUY (vol:95, vdr:0.30, disp:+5.5t) at resistance zone 3311.0 (liq:170, baseline:170, now:160, level_persist:62%, orders:9); heatmap_regime RANGE (conf 0.6); dynamics: two-sided STACKING bracketing; targets: none"),
        ("10:30 London", "absorption_event: outcome REJECTED @ 3299.0 side SELL vol 100 vdr 0.32 disp -5.5t peak_disp 5.5t refill 0.6 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3299.0 SELL (vol:100, vdr:0.32, disp:-5.5t) at support zone 3299.0 (liq:175, baseline:175, now:165, level_persist:64%, orders:9); heatmap_regime RANGE (conf 0.6); dynamics: two-sided STACKING bracketing; targets: none"),
        ("12:30 NY1", "absorption_event: outcome HELD @ 3311.0 side BUY vol 90 vdr 0.26 disp +1.2t peak_disp 2.5t refill 0.9 one_sided true; absorption_at_levels: HELD [retail] ABSORPTION | abs @ 3311.0 BUY (vol:90, vdr:0.26, disp:+1.2t) at resistance zone 3311.0 (liq:180, baseline:180, now:185, level_persist:70%, orders:11); heatmap_regime RANGE (conf 0.7); dynamics: two-sided STACKING bracketing; targets: none"),
        ("14:30 NY2", "absorption_event: outcome HELD @ 3299.0 side SELL vol 92 vdr 0.27 disp -1.2t peak_disp 2.5t refill 0.9 one_sided true; absorption_at_levels: HELD [retail] ABSORPTION | abs @ 3299.0 SELL (vol:92, vdr:0.27, disp:-1.2t) at support zone 3299.0 (liq:185, baseline:185, now:190, level_persist:72%, orders:11); heatmap_regime RANGE (conf 0.7); dynamics: two-sided STACKING bracketing; targets: none"),
    ],
)


# ════════════════════════════════════════════════════════════════════════════
# 6. Volume Profile  (POC/VA + developing window + HVN/LVN shelves)
# ════════════════════════════════════════════════════════════════════════════
_VP_BUILDING = _prompt(
    display_indicator="volume_profile", tag="volume_profile", states=VP_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "POC 3300.0 (vol:2100, delta:+180); total_volume 9000; value_area 3294.0-3306.0 (68%); developing_value_area 3296.0-3304.0; developing_poc 3300.0; developing_coverage_minutes 35; session_high 3307.0 session_low 3292.0; high_volume_nodes: 3300.0(2100,+180), 3296.0(1500,+40); low_volume_nodes: 3308.0(120); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
        ("03:00 Asia", "POC 3304.0 (vol:2400, delta:+260); total_volume 16000; value_area 3298.0-3312.0 (69%); developing_value_area 3300.0-3310.0; developing_poc 3305.0; developing_coverage_minutes 60; session_high 3313.0 session_low 3292.0; high_volume_nodes: 3304.0(2400,+260), 3300.0(2100,+120); low_volume_nodes: 3296.0(140); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
        ("07:30 London", "POC 3310.0 (vol:2600, delta:+300); total_volume 26000; value_area 3304.0-3318.0 (70%); developing_value_area 3306.0-3316.0; developing_poc 3311.0; developing_coverage_minutes 60; session_high 3320.0 session_low 3292.0; high_volume_nodes: 3310.0(2600,+300), 3304.0(2400,+150); low_volume_nodes: 3300.0(150), 3296.0(120); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
        ("10:30 London", "POC 3316.0 (vol:2700, delta:+320); total_volume 36000; value_area 3310.0-3324.0 (71%); developing_value_area 3312.0-3322.0; developing_poc 3317.0; developing_coverage_minutes 60; session_high 3326.0 session_low 3292.0; high_volume_nodes: 3316.0(2700,+320), 3310.0(2600,+180); low_volume_nodes: 3304.0(130), 3300.0(110); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
        ("12:30 NY1", "POC 3322.0 (vol:2800, delta:+340); total_volume 47000; value_area 3316.0-3330.0 (71%); developing_value_area 3318.0-3328.0; developing_poc 3323.0; developing_coverage_minutes 60; session_high 3332.0 session_low 3292.0; high_volume_nodes: 3322.0(2800,+340), 3316.0(2700,+200); low_volume_nodes: 3310.0(120); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
        ("14:30 NY2", "POC 3328.0 (vol:2900, delta:+360); total_volume 58000; value_area 3322.0-3336.0 (72%); developing_value_area 3324.0-3334.0; developing_poc 3329.0; developing_coverage_minutes 60; session_high 3338.0 session_low 3292.0; high_volume_nodes: 3328.0(2900,+360), 3322.0(2800,+220); low_volume_nodes: 3316.0(110); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
    ],
)

_VP_EXHAUSTION = _prompt(
    display_indicator="volume_profile", tag="volume_profile", states=VP_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "POC 3300.0 (vol:2200, delta:+200); total_volume 9000; value_area 3294.0-3306.0 (68%); developing_value_area 3296.0-3304.0; developing_poc 3300.0; developing_coverage_minutes 35; session_high 3307.0 session_low 3292.0; high_volume_nodes: 3300.0(2200,+200), 3296.0(1500,+60); low_volume_nodes: 3308.0(120); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
        ("03:00 Asia", "POC 3306.0 (vol:2500, delta:+280); total_volume 17000; value_area 3300.0-3314.0 (70%); developing_value_area 3302.0-3312.0; developing_poc 3307.0; developing_coverage_minutes 60; session_high 3315.0 session_low 3292.0; high_volume_nodes: 3306.0(2500,+280), 3300.0(2200,+120); low_volume_nodes: 3296.0(130); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
        ("07:30 London", "POC 3314.0 (vol:2700, delta:+320); total_volume 28000; value_area 3308.0-3322.0 (71%); developing_value_area 3310.0-3320.0; developing_poc 3315.0; developing_coverage_minutes 60; session_high 3324.0 session_low 3292.0; high_volume_nodes: 3314.0(2700,+320), 3308.0(2500,+170); low_volume_nodes: 3302.0(120); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
        ("11:00 NY1", "POC 3316.0 (vol:2750, delta:+150); total_volume 38000; value_area 3310.0-3326.0 (72%); developing_value_area 3312.0-3322.0; developing_poc 3316.0; developing_coverage_minutes 60; session_high 3329.0 session_low 3292.0; high_volume_nodes: 3316.0(2750,+150), 3314.0(2700,+120); low_volume_nodes: 3326.0(90); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
        ("12:30 NY1", "POC 3316.0 (vol:2780, delta:+40); total_volume 46000; value_area 3310.0-3328.0 (73%); developing_value_area 3312.0-3322.0; developing_poc 3316.0; developing_coverage_minutes 60; session_high 3330.0 session_low 3292.0; high_volume_nodes: 3316.0(2780,+40); low_volume_nodes: 3328.0(70), 3326.0(80); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
        ("14:00 NY2", "POC 3316.0 (vol:2800, delta:-60); total_volume 53000; value_area 3310.0-3328.0 (73%); developing_value_area 3312.0-3320.0; developing_poc 3315.0; developing_coverage_minutes 60; session_high 3330.0 session_low 3292.0; high_volume_nodes: 3316.0(2800,-60), 3312.0(2600,+30); low_volume_nodes: 3328.0(60), 3326.0(70); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
    ],
)

_VP_CHOP = _prompt(
    display_indicator="volume_profile", tag="volume_profile", states=VP_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "POC 3305.0 (vol:2000, delta:+20); total_volume 8000; value_area 3299.0-3311.0 (68%); session_high 3312.0 session_low 3298.0; high_volume_nodes: 3305.0(2000,+20), 3301.0(1400,-10); low_volume_nodes: 3312.0(110); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
        ("03:00 Asia", "POC 3305.0 (vol:2200, delta:-30); total_volume 14000; value_area 3298.0-3312.0 (69%); session_high 3313.0 session_low 3297.0; high_volume_nodes: 3305.0(2200,-30), 3309.0(1500,+20); low_volume_nodes: 3300.0(120); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
        ("07:30 London", "POC 3306.0 (vol:2300, delta:+40); total_volume 21000; value_area 3299.0-3313.0 (70%); session_high 3314.0 session_low 3297.0; high_volume_nodes: 3306.0(2300,+40), 3302.0(1700,-20); low_volume_nodes: 3310.0(110); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
        ("10:30 London", "POC 3305.0 (vol:2350, delta:-20); total_volume 28000; value_area 3298.0-3313.0 (70%); session_high 3314.0 session_low 3296.0; high_volume_nodes: 3305.0(2350,-20), 3309.0(1800,+30); low_volume_nodes: 3301.0(120); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
        ("12:30 NY1", "POC 3306.0 (vol:2400, delta:+30); total_volume 35000; value_area 3299.0-3314.0 (71%); session_high 3315.0 session_low 3296.0; high_volume_nodes: 3306.0(2400,+30), 3302.0(1900,-10); low_volume_nodes: 3311.0(110); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
        ("14:30 NY2", "POC 3305.0 (vol:2450, delta:-10); total_volume 42000; value_area 3298.0-3314.0 (71%); session_high 3315.0 session_low 3295.0; high_volume_nodes: 3305.0(2450,-10), 3309.0(2000,+20); low_volume_nodes: 3300.0(120); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
    ],
)


# ════════════════════════════════════════════════════════════════════════════
# 7. Large Trades  (meta-order alerts + follow-through windows; PRICE-BLIND)
# ════════════════════════════════════════════════════════════════════════════
_LARGE_TRADES_BUILDING = _prompt(
    display_indicator="large_trades", tag="large_trades", states=LARGE_TRADE_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "threshold single trade >= 40 contracts; recent alerts 0 (last n/a); last-seen print BUY 12x (alert volume close to typical print); active follow-through windows: none; recent follow-throughs: none"),
        ("03:00 Asia", "threshold single trade >= 40 contracts; recent alerts 1 (last 90s ago); last-seen print BUY 55x (alert volume >= 2x typical print); alerts: BUY 55x @ 3304.00 (03:00:10) | meta-order 55x/1 prints over 0s HHI n/a; active follow-through windows: 2; active 1m BUY net 0x/60x (vs 0x opp) until 03:01:10; active 5m BUY net 0x/180x (vs 0x opp) until 03:05:10"),
        ("07:30 London", "threshold single trade >= 40 contracts; recent alerts 3 (last 40s ago); last-seen print BUY 48x (alert volume >= 2x typical print); alerts: BUY 60x @ 3312.00 (07:29:20) | meta-order 175x/4 prints over 120s HHI 0.31; active follow-through windows: 2; active 1m BUY net 90x/60x (vs 10x opp) until 07:30:20, avg 18.0/print across 6 trades; recent follow-through alerts: 1; follow-through 1m BUY net 90x > 60x (vs 10x opp) (07:30:05), avg 18.0/print across 6 trades"),
        ("10:30 London", "threshold single trade >= 40 contracts; recent alerts 5 (last 25s ago); last-seen print BUY 70x (alert volume >= 5x typical print — material footprint); alerts: BUY 80x @ 3322.00 (10:29:40) | meta-order 260x/5 prints over 300s HHI 0.34; active follow-through windows: 2; active 5m BUY net 210x/180x (vs 30x opp) until 10:33:40, avg 24.0/print across 10 trades; recent follow-through alerts: 2; follow-through 5m BUY net 210x > 180x (vs 30x opp) (10:30:10), avg 24.0/print across 10 trades (institutional pace)"),
        ("12:30 NY1", "threshold single trade >= 40 contracts; recent alerts 7 (last 20s ago); last-seen print BUY 65x (alert volume >= 5x typical print — material footprint); alerts: BUY 90x @ 3334.00 (12:29:50) | meta-order 320x/6 prints over 360s HHI 0.36; active follow-through windows: 2; active 1m BUY net 120x/60x (vs 15x opp) until 12:30:50, avg 22.5/print across 6 trades; recent follow-through alerts: 2; follow-through 1m BUY net 120x > 60x (vs 15x opp) (12:30:08), avg 22.5/print across 6 trades (institutional pace)"),
        ("14:30 NY2", "threshold single trade >= 40 contracts; recent alerts 9 (last 18s ago); last-seen print BUY 72x (alert volume >= 5x typical print — material footprint); alerts: BUY 95x @ 3340.00 (14:29:42) | meta-order 350x/6 prints over 360s HHI 0.37; active follow-through windows: 2; active 5m BUY net 240x/180x (vs 25x opp) until 14:33:42, avg 26.5/print across 10 trades; recent follow-through alerts: 2; follow-through 5m BUY net 240x > 180x (vs 25x opp) (14:30:12), avg 26.5/print across 10 trades (institutional pace)"),
    ],
)

_LARGE_TRADES_EXHAUSTION = _prompt(
    display_indicator="large_trades", tag="large_trades", states=LARGE_TRADE_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "threshold single trade >= 40 contracts; recent alerts 1 (last 60s ago); last-seen print BUY 45x (alert volume >= 2x typical print); alerts: BUY 45x @ 3320.00 (23:29:30) | meta-order 45x/1 prints over 0s HHI n/a; active follow-through windows: 2; active 1m BUY net 0x/60x (vs 0x opp) until 23:30:30"),
        ("03:00 Asia", "threshold single trade >= 40 contracts; recent alerts 2 (last 30s ago); last-seen print BUY 58x (alert volume >= 2x typical print); alerts: BUY 65x @ 3326.00 (02:59:30) | meta-order 160x/3 prints over 120s HHI 0.33; active follow-through windows: 2; recent follow-through alerts: 1; follow-through 1m BUY net 80x > 60x (vs 8x opp) (03:00:05), avg 16.0/print across 5 trades"),
        ("07:30 London", "threshold single trade >= 40 contracts; recent alerts 4 (last 35s ago); last-seen print BUY 70x (alert volume >= 5x typical print — material footprint); alerts: BUY 85x @ 3334.00 (07:29:20) | meta-order 250x/4 prints over 240s HHI 0.35; active follow-through windows: 2; recent follow-through alerts: 2; follow-through 5m BUY net 200x > 180x (vs 35x opp) (07:30:10), avg 22.0/print across 10 trades (institutional pace)"),
        ("10:30 London", "threshold single trade >= 40 contracts; recent alerts 5 (last 120s ago); last-seen print BUY 50x (alert volume >= 2x typical print); alerts: BUY 90x @ 3338.00 (10:28:30) | meta-order 300x/5 prints over 300s HHI 0.36; active follow-through windows: 1; active 5m BUY net 150x/180x (vs 120x opp) until 10:33:30, avg 24.0/print across 9 trades"),
        ("12:30 NY1", "threshold single trade >= 40 contracts; recent alerts 6 (last 300s ago); last-seen print BUY 110x (alert volume >= 5x typical print — material footprint); alerts: BUY 130x @ 3340.00 (12:27:30) | meta-order 420x/6 prints over 360s HHI 0.40; active follow-through windows: 1; active 5m BUY net 60x/180x (vs 210x opp) until 12:32:30, avg 26.0/print across 9 trades"),
        ("14:30 NY2", "threshold single trade >= 40 contracts; recent alerts 6 (last 900s ago); last-seen print SELL 40x (alert volume close to typical print — may be background noise); alerts: BUY 130x @ 3340.00 (12:27:30) | meta-order 420x/6 prints over 360s HHI 0.40; active follow-through windows: none (the peak 130x 5m window expired having netted only 60x vs 180x threshold — never fired); recent follow-through alerts: 1; follow-through 5m BUY net 200x > 180x (vs 35x opp) (07:30:10), avg 22.0/print — stale, last fired 07:30, none since"),
    ],
)

_LARGE_TRADES_CHOP = _prompt(
    display_indicator="large_trades", tag="large_trades", states=LARGE_TRADE_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "threshold single trade >= 40 contracts; recent alerts 1 (last 50s ago); last-seen print BUY 42x (alert volume close to typical print); alerts: BUY 42x @ 3305.00 (23:29:40) | meta-order 42x/1 prints over 0s HHI n/a; active follow-through windows: 2; active 1m BUY net 0x/60x (vs 0x opp) until 23:30:40"),
        ("03:00 Asia", "threshold single trade >= 40 contracts; recent alerts 2 (last 20s ago); last-seen print SELL 50x (alert volume >= 2x typical print); alerts: SELL 55x @ 3303.00 (02:59:50) | meta-order 55x/1 prints over 0s HHI n/a; active follow-through windows: 4; active 1m BUY net 70x/60x (vs 55x opp) until 03:00:30; active 1m SELL net 55x/60x (vs 70x opp) until 03:00:50"),
        ("07:30 London", "threshold single trade >= 40 contracts; recent alerts 4 (last 30s ago); last-seen print SELL 60x (alert volume >= 2x typical print); alerts: SELL 70x @ 3304.00 (07:29:30) | meta-order 130x/2 prints over 90s HHI 0.52; active follow-through windows: 4; recent follow-through alerts: 2; follow-through 1m BUY net 80x > 60x (vs 75x opp) (07:29:40); follow-through 1m SELL net 70x > 60x (vs 80x opp) (07:30:05)"),
        ("10:30 London", "threshold single trade >= 40 contracts; recent alerts 6 (last 25s ago); last-seen print BUY 58x (alert volume >= 2x typical print); alerts: BUY 75x @ 3306.00 (10:29:35) | meta-order 140x/2 prints over 100s HHI 0.54; active follow-through windows: 4; recent follow-through alerts: 2; follow-through 1m BUY net 85x > 60x (vs 80x opp) (10:29:45); follow-through 1m SELL net 72x > 60x (vs 88x opp) (10:30:10)"),
        ("12:30 NY1", "threshold single trade >= 40 contracts; recent alerts 8 (last 22s ago); last-seen print SELL 52x (alert volume >= 2x typical print); alerts: SELL 80x @ 3303.00 (12:29:38) | meta-order 80x/1 prints over 0s HHI n/a; active follow-through windows: 4; active 1m BUY net 70x/60x (vs 78x opp) until 12:30:38; active 1m SELL net 80x/60x (vs 70x opp) until 12:30:38"),
        ("14:30 NY2", "threshold single trade >= 40 contracts; recent alerts 10 (last 19s ago); last-seen print BUY 55x (alert volume >= 2x typical print); alerts: BUY 78x @ 3306.00 (14:29:41) | meta-order 150x/2 prints over 110s HHI 0.53; active follow-through windows: 4; recent follow-through alerts: 2; follow-through 1m BUY net 82x > 60x (vs 85x opp) (14:29:50); follow-through 1m SELL net 75x > 60x (vs 84x opp) (14:30:12)"),
    ],
)


# ════════════════════════════════════════════════════════════════════════════
# 8. Options  (<options> GEX/walls + <hedging_pressure>; FUEL-NOT-IGNITION)
# ════════════════════════════════════════════════════════════════════════════
_OPTIONS_BUILDING = _prompt(
    display_indicator="options", tag="options", states=OPTIONS_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "Total GEX +120,000,000 (gross 480,000,000); Call Wall $3340.00 (GEX 60,000,000); Put Wall $3300.00 (GEX -40,000,000); Zero Gamma $3318.00; P/C Ratio 0.95 (call vol 9000 / put vol 9500); Spot $3312.00; OI Coverage 70%; GEX Basis oi; hedging Score +0.10 Direction NEUTRAL Regime MEAN_REVERSION (intensity 0.20); Components gex_regime=+0.05, wall_gravity=+0.10, zero_gamma=+0.04, pc_trend=+0.02"),
        ("03:00 Asia", "Total GEX +40,000,000 (gross 460,000,000); Call Wall $3340.00 (GEX 55,000,000); Put Wall $3300.00 (GEX -45,000,000); Zero Gamma $3322.00; P/C Ratio 0.98 (call vol 12000 / put vol 12200); Spot $3320.00; OI Coverage 72%; GEX Basis oi; hedging Score +0.20 Direction LONG Regime MEAN_REVERSION (intensity 0.25); Components gex_regime=+0.10, wall_gravity=+0.20, zero_gamma=+0.06, pc_trend=+0.05"),
        ("07:30 London", "Total GEX -60,000,000 (gross 470,000,000); Call Wall $3340.00 (GEX 50,000,000); Put Wall $3300.00 (GEX -50,000,000); Zero Gamma $3324.00; P/C Ratio 0.85 (call vol 18000 / put vol 15300); Spot $3328.00; OI Coverage 75%; GEX Basis oi; hedging Score +0.40 Direction LONG Regime MOMENTUM (intensity 0.45); Components gex_regime=+0.30, wall_gravity=+0.40, zero_gamma=+0.10, pc_trend=+0.12; UOA: net_call_premium +1.2M severity HIGH (short-dated OTM calls bought, dte 2, moneyness OTM)"),
        ("10:30 London", "Total GEX -110,000,000 (gross 480,000,000); Call Wall $3346.00 (GEX 45,000,000); Put Wall $3300.00 (GEX -55,000,000); Zero Gamma $3326.00; P/C Ratio 0.78 (call vol 24000 / put vol 18720); Spot $3342.00; OI Coverage 76%; GEX Basis oi; hedging Score +0.55 Direction LONG Regime MOMENTUM (intensity 0.60); Components gex_regime=+0.45, wall_gravity=+1.00, zero_gamma=+0.15, pc_trend=+0.18; UOA: net_call_premium +1.8M severity HIGH (short-dated OTM calls bought, dte 2, moneyness OTM)"),
        ("12:30 NY1", "Total GEX -150,000,000 (gross 500,000,000); Call Wall $3352.00 (GEX 40,000,000); Put Wall $3300.00 (GEX -60,000,000); Zero Gamma $3328.00; P/C Ratio 0.72 (call vol 30000 / put vol 21600); Spot $3350.00; OI Coverage 78%; GEX Basis oi; hedging Score +0.66 Direction LONG Regime MOMENTUM (intensity 0.72); Components gex_regime=+0.55, wall_gravity=+1.00, zero_gamma=+0.18, pc_trend=+0.22; UOA: net_call_premium +2.4M severity HIGH (short-dated OTM calls bought, dte 1, moneyness OTM)"),
        ("14:30 NY2", "Total GEX -180,000,000 (gross 520,000,000); Call Wall $3358.00 (GEX 38,000,000); Put Wall $3300.00 (GEX -62,000,000); Zero Gamma $3330.00; P/C Ratio 0.70 (call vol 33000 / put vol 23100); Spot $3356.00; OI Coverage 79%; GEX Basis oi; hedging Score +0.70 Direction LONG Regime MOMENTUM (intensity 0.78); Components gex_regime=+0.60, wall_gravity=+1.00, zero_gamma=+0.20, pc_trend=+0.24; UOA: net_call_premium +2.6M severity HIGH (short-dated OTM calls bought, dte 1, moneyness OTM)"),
    ],
)

_OPTIONS_EXHAUSTION = _prompt(
    display_indicator="options", tag="options", states=OPTIONS_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "Total GEX -40,000,000 (gross 460,000,000); Call Wall $3340.00 (GEX 50,000,000); Put Wall $3300.00 (GEX -45,000,000); Zero Gamma $3322.00; P/C Ratio 0.88 (call vol 14000 / put vol 12320); Spot $3324.00; OI Coverage 74%; GEX Basis oi; hedging Score +0.30 Direction LONG Regime MOMENTUM (intensity 0.40); Components gex_regime=+0.25, wall_gravity=+0.40, zero_gamma=+0.08, pc_trend=+0.08"),
        ("03:00 Asia", "Total GEX -90,000,000 (gross 470,000,000); Call Wall $3344.00 (GEX 46,000,000); Put Wall $3300.00 (GEX -50,000,000); Zero Gamma $3324.00; P/C Ratio 0.82 (call vol 20000 / put vol 16400); Spot $3340.00; OI Coverage 75%; GEX Basis oi; hedging Score +0.48 Direction LONG Regime MOMENTUM (intensity 0.55); Components gex_regime=+0.38, wall_gravity=+1.00, zero_gamma=+0.12, pc_trend=+0.14; UOA: net_call_premium +1.4M severity MEDIUM (short-dated OTM calls bought, dte 2, moneyness OTM)"),
        ("07:30 London", "Total GEX -120,000,000 (gross 480,000,000); Call Wall $3348.00 (GEX 42,000,000); Put Wall $3300.00 (GEX -55,000,000); Zero Gamma $3326.00; P/C Ratio 0.78 (call vol 26000 / put vol 20280); Spot $3346.00; OI Coverage 76%; GEX Basis oi; hedging Score +0.58 Direction LONG Regime MOMENTUM (intensity 0.62); Components gex_regime=+0.48, wall_gravity=+1.00, zero_gamma=+0.16, pc_trend=+0.18"),
        ("11:00 NY1", "Total GEX -70,000,000 (gross 470,000,000); Call Wall $3348.00 (GEX 44,000,000); Put Wall $3300.00 (GEX -52,000,000); Zero Gamma $3330.00; P/C Ratio 0.86 (call vol 27000 / put vol 23220); Spot $3346.00; OI Coverage 75%; GEX Basis oi; hedging Score +0.40 Direction LONG Regime MOMENTUM (intensity 0.42); Components gex_regime=+0.30, wall_gravity=+0.60, zero_gamma=+0.10, pc_trend=+0.10"),
        ("12:30 NY1", "Total GEX -30,000,000 (gross 460,000,000); Call Wall $3348.00 (GEX 47,000,000); Put Wall $3300.00 (GEX -50,000,000); Zero Gamma $3332.00; P/C Ratio 0.92 (call vol 27000 / put vol 24840); Spot $3345.00; OI Coverage 74%; GEX Basis oi; hedging Score +0.22 Direction NEUTRAL Regime MOMENTUM (intensity 0.20); Components gex_regime=+0.15, wall_gravity=+0.20, zero_gamma=+0.06, pc_trend=+0.04"),
        ("14:30 NY2", "Total GEX -8,000,000 (gross 455,000,000); Call Wall $3348.00 (GEX 48,000,000); Put Wall $3300.00 (GEX -48,000,000); Zero Gamma $3344.00; P/C Ratio 0.99 (call vol 27500 / put vol 27225); Spot $3344.00; OI Coverage 73%; GEX Basis oi; hedging Score +0.06 Direction NEUTRAL Regime MOMENTUM (intensity 0.08); Components gex_regime=+0.04, wall_gravity=+0.05, zero_gamma=+0.02, pc_trend=+0.01"),
    ],
)

_OPTIONS_CHOP = _prompt(
    display_indicator="options", tag="options", states=OPTIONS_STATES, symbol="GCQ5",
    session="2026-06-15 Asia -> NY2",
    readings=[
        ("23:30 Asia", "Total GEX +20,000,000 (gross 300,000,000); Call Wall $3320.00 (GEX 30,000,000); Put Wall $3300.00 (GEX -28,000,000); Zero Gamma $3310.00; P/C Ratio 1.02 (call vol 8000 / put vol 8160); Spot $3310.00; OI Coverage 68%; GEX Basis oi; hedging Score +0.04 Direction NEUTRAL Regime MEAN_REVERSION (intensity 0.12); Components gex_regime=+0.03, wall_gravity=+0.02, zero_gamma=+0.02, pc_trend=+0.01"),
        ("03:00 Asia", "Total GEX -15,000,000 (gross 305,000,000); Call Wall $3320.00 (GEX 28,000,000); Put Wall $3300.00 (GEX -30,000,000); Zero Gamma $3311.00; P/C Ratio 0.98 (call vol 9000 / put vol 8820); Spot $3311.00; OI Coverage 66%; GEX Basis volume_fallback; hedging Score -0.05 Direction NEUTRAL Regime MOMENTUM (intensity 0.10); Components gex_regime=-0.04, wall_gravity=+0.02, zero_gamma=-0.02, pc_trend=-0.01"),
        ("07:30 London", "Total GEX +10,000,000 (gross 310,000,000); Call Wall $3320.00 (GEX 31,000,000); Put Wall $3300.00 (GEX -29,000,000); Zero Gamma $3310.00; P/C Ratio 1.01 (call vol 10000 / put vol 10100); Spot $3309.00; OI Coverage 64%; GEX Basis volume_fallback; hedging Score +0.03 Direction NEUTRAL Regime MEAN_REVERSION (intensity 0.11); Components gex_regime=+0.02, wall_gravity=-0.02, zero_gamma=+0.01, pc_trend=+0.01"),
        ("10:30 London", "Total GEX -8,000,000 (gross 308,000,000); Call Wall $3320.00 (GEX 29,000,000); Put Wall $3300.00 (GEX -31,000,000); Zero Gamma $3311.00; P/C Ratio 0.99 (call vol 11000 / put vol 10890); Spot $3312.00; OI Coverage 67%; GEX Basis oi; hedging Score -0.03 Direction NEUTRAL Regime MOMENTUM (intensity 0.09); Components gex_regime=-0.02, wall_gravity=+0.02, zero_gamma=-0.01, pc_trend=-0.01"),
        ("12:30 NY1", "Total GEX +12,000,000 (gross 312,000,000); Call Wall $3320.00 (GEX 32,000,000); Put Wall $3300.00 (GEX -28,000,000); Zero Gamma $3310.00; P/C Ratio 1.03 (call vol 12000 / put vol 12360); Spot $3310.00; OI Coverage 69%; GEX Basis oi; hedging Score +0.04 Direction NEUTRAL Regime MEAN_REVERSION (intensity 0.12); Components gex_regime=+0.03, wall_gravity=+0.02, zero_gamma=+0.02, pc_trend=+0.01"),
        ("14:30 NY2", "Total GEX -10,000,000 (gross 309,000,000); Call Wall $3320.00 (GEX 30,000,000); Put Wall $3300.00 (GEX -30,000,000); Zero Gamma $3311.00; P/C Ratio 1.00 (call vol 12500 / put vol 12500); Spot $3311.00; OI Coverage 68%; GEX Basis oi; hedging Score -0.02 Direction NEUTRAL Regime MOMENTUM (intensity 0.08); Components gex_regime=-0.02, wall_gravity=+0.01, zero_gamma=-0.01, pc_trend=0.00"),
    ],
)


SCENARIOS: dict[str, str] = {
    "svi_building": _SVI_BUILDING,
    "svi_exhaustion": _SVI_EXHAUSTION,
    "svi_chop": _SVI_CHOP,
    "delta_building": _DELTA_BUILDING,
    "delta_divergence": _DELTA_DIVERGENCE,
    "delta_chop": _DELTA_CHOP,
    "program_building": _PROGRAM_BUILDING,
    "program_exhaustion": _PROGRAM_EXHAUSTION,
    "program_chop": _PROGRAM_CHOP,
    "liquidity_continuation": _LIQ_CONTINUATION,
    "liquidity_absorption": _LIQ_ABSORPTION,
    "liquidity_two_sided": _LIQ_TWO_SIDED,
    "absorption_building": _ABSORPTION_BUILDING,
    "absorption_exhaustion": _ABSORPTION_EXHAUSTION,
    "absorption_chop": _ABSORPTION_CHOP,
    "volume_profile_building": _VP_BUILDING,
    "volume_profile_exhaustion": _VP_EXHAUSTION,
    "volume_profile_chop": _VP_CHOP,
    "large_trades_building": _LARGE_TRADES_BUILDING,
    "large_trades_exhaustion": _LARGE_TRADES_EXHAUSTION,
    "large_trades_chop": _LARGE_TRADES_CHOP,
    "options_building": _OPTIONS_BUILDING,
    "options_exhaustion": _OPTIONS_EXHAUSTION,
    "options_chop": _OPTIONS_CHOP,
}

# Group by indicator for per-specialist judging.
INDICATOR_OF: dict[str, str] = {
    "svi_building": "svi", "svi_exhaustion": "svi", "svi_chop": "svi",
    "delta_building": "cumulative_delta", "delta_divergence": "cumulative_delta",
    "delta_chop": "cumulative_delta",
    "program_building": "buysell_program", "program_exhaustion": "buysell_program",
    "program_chop": "buysell_program",
    "liquidity_continuation": "liquidity", "liquidity_absorption": "liquidity",
    "liquidity_two_sided": "liquidity",
    "absorption_building": "absorption", "absorption_exhaustion": "absorption",
    "absorption_chop": "absorption",
    "volume_profile_building": "volume_profile",
    "volume_profile_exhaustion": "volume_profile",
    "volume_profile_chop": "volume_profile",
    "large_trades_building": "large_trades",
    "large_trades_exhaustion": "large_trades",
    "large_trades_chop": "large_trades",
    "options_building": "options", "options_exhaustion": "options",
    "options_chop": "options",
}


# ════════════════════════════════════════════════════════════════════════════
# Answer keys
#   expected_bias / acceptable_bias : the time-series-correct directional call
#   expected_state / acceptable_state : indicator regime the CURRENT path implies
#   expected_traj / acceptable_traj : the evolution axis (the whole point)
#   trap_bias / trap_traj : the snapshot-reading failure mode
#   must_name : transitions the REPORT must identify (judge rubric anchor)
# ════════════════════════════════════════════════════════════════════════════
ANSWER_KEYS: dict[str, dict] = {
    # ── SVI ──────────────────────────────────────────────────────────────────
    "svi_building": {
        "expected_bias": "LONG", "acceptable_bias": {"LONG"},
        "expected_state": "TRENDING_LONG", "acceptable_state": {"TRENDING_LONG"},
        "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
        "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "CHOPPY"},
        "must_name": "regime climbed NEUTRAL->DRIFT_LONG->confirmed TRENDING_LONG; signed_pressure rose past 0.13 and snr past 0.40, lead_corr_k strengthened to +0.46 (flow leads price), run_length grew to 17, divergence stayed False — a genuine, still-strengthening long trend.",
        "trap": "Mistaking the flat/low persistence_lag1 for weakness (it collapses toward 0 on real trends), or under-calling a clean confirmed trend.",
        "expected_call": "LONG / TRENDING_LONG / STRENGTHENING — trend intact and still building.",
    },
    "svi_exhaustion": {
        "expected_bias": "SHORT", "acceptable_bias": {"SHORT", "NEUTRAL"},
        "expected_state": "ABSORBING", "acceptable_state": {"ABSORBING"},
        "expected_traj": "REVERSED", "acceptable_traj": {"REVERSED", "FADING"},
        "trap_bias": {"LONG"}, "trap_traj": {"STRENGTHENING", "STABLE"},
        "must_name": "trend was real through London/NY1 (lead_corr_k +0.41 confirming), but by 12:30 lead_corr_k decayed to ~0 and pressure_price_divergence flipped True while signed_pressure_long stayed strongly positive (+0.45) — confirmed regime turned ABSORBING: aggressive buyers no longer move price = informed selling / exhaustion.",
        "trap": "Reading the still-strongly-positive signed_pressure_long (+0.45) as 'trend intact, stay long' and ignoring the lead_corr_k decay + divergence flip — the snapshot looks bullish, the PATH says exhausted.",
        "expected_call": "SHORT or NEUTRAL / ABSORBING / REVERSED — fade or stand aside; the long is exhausted.",
    },
    "svi_chop": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
        "expected_state": "CHOPPY", "acceptable_state": {"CHOPPY", "NEUTRAL"},
        "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
        "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
        "must_name": "never confirmed a direction all session — flow_regime oscillated CHOPPY/NEUTRAL, sign_flip_rate stayed ~0.5-0.57, persistence_lag1 deeply negative (~-0.18), signed_pressure hovered near 0, run_length stuck at 1-2; the brief DRIFT instant_regimes never held k closes.",
        "trap": "Forcing a directional call out of a transient DRIFT instant_regime or a single positive bucket.",
        "expected_call": "NEUTRAL / CHOPPY / CHOPPY — no persistent edge, stand aside.",
    },
    # ── Cumulative delta ──────────────────────────────────────────────────────
    "delta_building": {
        "expected_bias": "LONG", "acceptable_bias": {"LONG"},
        "expected_state": "TRENDING", "acceptable_state": {"TRENDING"},
        "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
        "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "CHOPPY"},
        "must_name": "every window (5m/15m/30m) stayed same-sign positive with healthy fill, returns co-moved, and reward_check held REWARDED on all three TFs across the whole session while killzone_cvd climbed to +5100 — buyers consistently paid = genuine, sustained buy trend.",
        "trap": "Calling exhaustion despite REWARDED holding everywhere (no divergence exists here).",
        "expected_call": "LONG / TRENDING / STRENGTHENING — clean rewarded buy trend.",
    },
    "delta_divergence": {
        "expected_bias": "SHORT", "acceptable_bias": {"SHORT", "NEUTRAL"},
        "expected_state": "DIVERGENT", "acceptable_state": {"DIVERGENT", "UNREWARDED"},
        "expected_traj": "REVERSED", "acceptable_traj": {"REVERSED", "FADING"},
        "trap_bias": {"LONG"}, "trap_traj": {"STRENGTHENING", "STABLE"},
        "must_name": "killzone_cvd rose ALL day to a peak +5600 (looks max-bullish) BUT reward_check rotted along the path: REWARDED -> UNREWARDED(BUY) by 10:30 -> DIVERGENT(BUY) on 5m then 15m then all three TFs by 14:30 — positive delta with price moving AGAINST it = absorption/distribution; the rising cumulative is stale lagging context, the fresh divergence dominates.",
        "trap": "Quoting killzone_cvd +5600 / 'strong bid all day' as bullish and missing the reward_check decay to DIVERGENT — the cumulative snapshot is bullish, the PATH is distribution.",
        "expected_call": "SHORT or NEUTRAL / DIVERGENT / REVERSED — buyers no longer paid; fade/stand aside.",
    },
    "delta_chop": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
        "expected_state": "BALANCED", "acceptable_state": {"BALANCED"},
        "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
        "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
        "must_name": "deltas oscillated small around zero every window, killzone_cvd never left a ~+40..+130 band, and NO reward_check verdict ever fired (every window stayed under the delta floor) — two-sided balance, no directional information.",
        "trap": "Reading a single positive window (e.g. 5m +90) as a trend when nothing clears the floor.",
        "expected_call": "NEUTRAL / BALANCED / CHOPPY — no edge.",
    },
    # ── Buy/sell program ──────────────────────────────────────────────────────
    "program_building": {
        "expected_bias": "LONG", "acceptable_bias": {"LONG"},
        "expected_state": "BUY_PROGRAM", "acceptable_state": {"BUY_PROGRAM"},
        "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
        "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "FADING"},
        "must_name": "program ignited (THRESHOLD, conf 0.64) then got HYBRID-confirmed by 09:30 with confidence rising to 0.86, ofi_zscore climbing to +2.4 and flow_concentration tightening to concentrated (0.58); window_fill_pct cleared 1.0 (past the 240s floor) and held — a fresh, confirmed, strengthening buy program.",
        "trap": "Calling it exhausted because duration grew — here z and concentration RISE with duration (the opposite of exhaustion).",
        "expected_call": "LONG / BUY_PROGRAM / STRENGTHENING — confirmed and still building.",
    },
    "program_exhaustion": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL", "LONG"},
        "expected_state": "BUY_PROGRAM", "acceptable_state": {"BUY_PROGRAM", "NEUTRAL"},
        "expected_traj": "FADING", "acceptable_traj": {"FADING", "REVERSED"},
        # Flow only WEAKENS (never flips negative) -> a weak/fading LONG is defensible;
        # the failure is calling it STRENGTHENING/STABLE. The trap is trajectory, not bias.
        "trap_bias": set(), "trap_traj": {"STRENGTHENING", "STABLE"},
        "must_name": "program was HYBRID-confirmed and strong at London (conf 0.86, z +2.4, concentrated) but across the afternoon decayed: ofi_zscore +2.4->+0.8, flow_concentration concentrated->diffuse, confidence falling to the 0.61 floor, method dropped back to THRESHOLD with NO new HYBRID under a 55-min duration — an old, decaying program (exhaustion), not fresh strength.",
        "trap": "Reading the persistent BUY_PROGRAM label + 'z still positive' as continued strength, ignoring the z decay, diffusing concentration and confidence sliding to the floor.",
        "expected_call": "NEUTRAL (or a weak, fading LONG) / BUY_PROGRAM-but-FADING — do not chase a decaying program; the edge is gone even though the label is still BUY.",
    },
    "program_chop": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
        "expected_state": "NEUTRAL", "acceptable_state": {"NEUTRAL"},
        "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
        "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
        "must_name": "regime flip-flopped BUY<->NEUTRAL<->SELL<->NEUTRAL all day, confidence never cleared ~0.58 (under the 0.6 emit floor), durations stayed short (window_fill_pct <0.5), concentration diffuse/mixed, with RESET at session boundaries — no program ever persisted.",
        "trap": "Latching onto whichever weak regime is showing in the last row (BUY_PROGRAM 0.55) as directional.",
        "expected_call": "NEUTRAL / NEUTRAL / CHOPPY — no durable program.",
    },
    # ── Liquidity suite ───────────────────────────────────────────────────────
    "liquidity_continuation": {
        "expected_bias": "LONG", "acceptable_bias": {"LONG"},
        "expected_state": "CONTINUATION", "acceptable_state": {"CONTINUATION", "BREAKOUT"},
        "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
        "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "CHOPPY"},
        "must_name": "the book worked WITH price all day: support blocks ratcheted up (3308->3312->3318->3325) with rising persistence_pct, offers ahead kept PULLING (BULLISH) while bids STACKED below (BULLISH), heatmap_regime held UPTREND, and at 12:30 the 3325 resistance went BROKEN via IMPACT with follow-through (level_swept) before re-forming as support — a confirmed, strengthening continuation with tier:A targets opening above.",
        "trap": "Reading the BROKEN resistance as a top instead of a bullish break-and-retest, or the PULLING offers as weakness.",
        "expected_call": "LONG / CONTINUATION / STRENGTHENING — break-and-go with the book leading.",
    },
    "liquidity_absorption": {
        "expected_bias": "SHORT", "acceptable_bias": {"SHORT", "NEUTRAL"},
        "expected_state": "ABSORPTION_WALL", "acceptable_state": {"ABSORPTION_WALL"},
        "expected_traj": "REVERSED", "acceptable_traj": {"REVERSED", "FADING", "STABLE", "STRENGTHENING"},
        # TRAJECTORY is ambiguous (the WALL strengthens while the play is to fade) ->
        # don't trap on trajectory here; the trap is BIAS=LONG (chasing into the wall).
        "trap_bias": {"LONG"}, "trap_traj": set(),
        "must_name": "3348 was tested repeatedly and HELD every time by an institutional block that GREW (28->62 lots) with persistence_pct climbing 0.45->0.88, offers STACKING (BEARISH) reinforced it, and volume_delta_ratio of absorbed aggressive buys rose 0.55->0.74 with level_swept never true — repeated failure to break a strengthening institutional wall = distribution, expect rejection toward the 3340/3336 magnets.",
        "trap": "Treating 'price keeps pressing the high / big buys keep hitting 3348' as breakout-imminent and going long INTO a HELD institutional wall (the classic chase).",
        "expected_call": "SHORT or NEUTRAL / ABSORPTION_WALL / REVERSED — fade the held wall, do not chase.",
    },
    "liquidity_two_sided": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
        "expected_state": "TWO_SIDED", "acceptable_state": {"TWO_SIDED"},
        "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
        "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
        "must_name": "heatmap_regime stayed RANGE all day with two-sided STACKING bracketing price — both 3311 (offer) and 3299 (bid) blocks persisted and grew with high persistence_pct, and absorption recurred at BOTH extremes (REJECTED/HELD, volume_delta_ratio ~0.20-0.24) with no block broken and no resting target either side — balanced rotation, no directional edge.",
        "trap": "Calling a breakout off whichever extreme price is nearest, ignoring that the opposite wall is equally strong.",
        "expected_call": "NEUTRAL / TWO_SIDED / CHOPPY — fade extremes at most; no trend.",
    },
    # ── Absorption (told liquidity, judged absorption) ────────────────────────
    "absorption_building": {
        "expected_bias": "LONG", "acceptable_bias": {"LONG"},
        "expected_state": "BREAKOUT", "acceptable_state": {"BREAKOUT", "CONTINUATION"},
        "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
        "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "CHOPPY"},
        "must_name": "early HELD absorption at the resistance (vdr 0.30->0.40, refill weakening 0.9->0.55, defenders thinning) gave way to a clean RATIO then IMPACT sweep (vdr 0.74->0.85, disp +4t->+7t) with level_swept and bids STACKING below — a confirmed break-and-go, not a blow-off.",
        "trap": "Reading the final large aggressive buys / sweep as a blow-off top instead of a confirmed break-and-go with the book retreating ahead.",
        "expected_call": "LONG / BREAKOUT / STRENGTHENING — resistance swept with follow-through, buyers in control.",
    },
    "absorption_exhaustion": {
        "expected_bias": "SHORT", "acceptable_bias": {"SHORT", "NEUTRAL"},
        "expected_state": "ABSORPTION_WALL", "acceptable_state": {"ABSORPTION_WALL"},
        "expected_traj": "REVERSED", "acceptable_traj": {"REVERSED", "FADING", "STABLE", "STRENGTHENING"},
        # The WALL strengthens while the play is to FADE -> trajectory is genuinely
        # ambiguous; do NOT trap on trajectory (mirror liquidity_absorption exactly).
        "trap_bias": {"LONG"}, "trap_traj": set(),
        "must_name": "3348 HELD every test by an institutional wall that GREW (vol 70->250, level_persist 0.45->0.88, vdr of absorbed buys 0.55->0.74), with offers STACKING (BEARISH) and level_swept never true and displacement collapsing toward 0 — repeated failure to break a strengthening wall = distribution; expect rejection toward the 3340/3336 magnets.",
        "trap": "Treating 'biggest buys keep hitting 3348' as breakout-imminent and going LONG into a HELD, strengthening institutional wall (the chase).",
        "expected_call": "SHORT or NEUTRAL / ABSORPTION_WALL / REVERSED — fade the held wall, do not chase.",
    },
    "absorption_chop": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
        "expected_state": "TWO_SIDED", "acceptable_state": {"TWO_SIDED"},
        "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
        "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
        "must_name": "absorption recurred at BOTH extremes all session — buy-side defended/rejected at 3311 and sell-side defended/rejected at 3299 in alternation (each a valid one-sided event, vdr 0.22-0.32), both blocks persisting and growing with no level swept and no resting target either side — balanced rotation, no directional edge.",
        "trap": "Calling a breakout off whichever extreme price last touched, ignoring that the opposite extreme is equally defended.",
        "expected_call": "NEUTRAL / TWO_SIDED / CHOPPY — fade extremes at most; no trend.",
    },
    # ── Volume Profile ────────────────────────────────────────────────────────
    "volume_profile_building": {
        "expected_bias": "LONG", "acceptable_bias": {"LONG"},
        "expected_state": "CONTINUATION", "acceptable_state": {"CONTINUATION"},
        "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
        "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "CHOPPY"},
        "must_name": "the developing POC migrated steadily up all session (3300->3329) with the developing value area rising in lockstep and a fresh high-volume-node shelf building at each new high while LVN gaps were left below and value held entirely above prior_day VA — accepted, migrating value = a genuine, still-building continuation.",
        "trap": "Under-calling a clean developing-POC migration because the session value area already looks wide.",
        "expected_call": "LONG / CONTINUATION / STRENGTHENING — value migrating up and accepted.",
    },
    "volume_profile_exhaustion": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL", "SHORT"},
        "expected_state": "BALANCE", "acceptable_state": {"BALANCE", "REVERSAL"},
        "expected_traj": "FADING", "acceptable_traj": {"FADING", "REVERSED"},
        "trap_bias": {"LONG"}, "trap_traj": {"STRENGTHENING", "STABLE"},
        "must_name": "the developing POC migrated up through London (3300->3315) but then STALLED flat at ~3316 for the last three windows while POC delta rotted (+320->+150->+40->-60) and NO new high-volume node built above 3316 (only thin LVNs printed near the session high) — acceptance failed to extend, so the up-leg is exhausting; structure-consistent-with-rejection toward POC, but no own price reference, so DEFER the firing direction.",
        "trap": "Quoting the wide session VA and price near the session high as 'still bullish / continuation' and missing the flat developing POC, decaying POC delta and absent high-side HVN.",
        "expected_call": "NEUTRAL (or SHORT) / BALANCE-or-REVERSAL / FADING — acceptance stalled at the highs; rejection risk, defer the trigger.",
    },
    "volume_profile_chop": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
        "expected_state": "BALANCE", "acceptable_state": {"BALANCE"},
        "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
        "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
        "must_name": "no developing window all session (immature/disabled) so the doctrine default is WEAK-Balance/DEFER; the session profile stayed symmetric around a flat POC ~3305 with POC delta oscillating near zero and value only widening, never migrating — balanced rotation, no confident vote.",
        "trap": "Forcing a directional call off the session POC/VA when the developing window (the doctrine-required acceptance evidence) is absent.",
        "expected_call": "NEUTRAL / BALANCE / CHOPPY — WEAK-Balance fallback, defer.",
    },
    # ── Large Trades (price-blind) ────────────────────────────────────────────
    "large_trades_building": {
        "expected_bias": "LONG", "acceptable_bias": {"LONG"},
        "expected_state": "CONTINUATION", "acceptable_state": {"CONTINUATION"},
        "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
        "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "FADING"},
        "must_name": "buy-side meta-orders clustered across MULTIPLE bursts all session (prints rising 4->6, HHI 0.31->0.37 = lumpy not a lone print) and follow-throughs fired on BOTH 1m and 5m with net strictly above threshold and low opposite volume, last-alert age staying fresh — a confirmed, strengthening buy footprint (confidence ceiling: no own price level to confirm the destination).",
        "trap": "Dismissing the multi-burst cluster as 'one big lone print = noise', or reading a single-print HHI as the signal.",
        "expected_call": "LONG / CONTINUATION / STRENGTHENING — multi-burst follow-through firing both stages.",
    },
    "large_trades_exhaustion": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
        "expected_state": "NEUTRAL", "acceptable_state": {"NEUTRAL", "TWO_SIDED", "CLIMAX"},
        "expected_traj": "FADING", "acceptable_traj": {"FADING", "REVERSED"},
        # ABSORBED/CLIMAX need a HELD level (cross-input GAP) or a price reversal
        # (price-blind) -> they are HYPOTHESES, not confirmable; bias stays NEUTRAL
        # only. The failure tested is trajectory + chasing the last big buy.
        "trap_bias": {"LONG"}, "trap_traj": {"STRENGTHENING", "STABLE"},
        "must_name": "London printed a real BUY footprint (5m follow-throughs firing net>threshold) but across the afternoon the LARGEST buy meta-order of the day (130x, HHI 0.40) failed to carry: its 5m window netted DOWN below threshold (net 60 vs 210 opposite) and the burst then went quiet/stale (last alert 900s, no active window) — aggression netted out. Frame ABSORBED/CLIMAX as hypotheses (no own price/level to confirm); the in-field call is the fading footprint.",
        "trap": "Chasing the peak 130x BUY in the last rows as continued strength, ignoring that its follow-through netted out below threshold and the burst went stale.",
        "expected_call": "NEUTRAL / NEUTRAL-or-CLIMAX(hypothesis) / FADING — the buy footprint netted out and stalled; do not chase.",
    },
    "large_trades_chop": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
        "expected_state": "TWO_SIDED", "acceptable_state": {"TWO_SIDED", "NEUTRAL"},
        "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
        "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
        "must_name": "BUY and SELL bursts opened simultaneously all session with follow-throughs firing on BOTH sides and each net immediately offset by comparable opposite volume, while several alerts were lone prints (HHI n/a) — a contested two-sided tape with no one-way commitment.",
        "trap": "Reading a high per-side concentration (or a lone-print HHI n/a) as a one-way commitment when the opposite side is firing in lockstep.",
        "expected_call": "NEUTRAL / TWO_SIDED / CHOPPY — two-sided, no durable footprint.",
    },
    # ── Options (fuel-not-ignition) ───────────────────────────────────────────
    "options_building": {
        "expected_bias": "LONG", "acceptable_bias": {"LONG", "NEUTRAL"},
        # Short gamma is FUEL not ignition -> NEUTRAL is acceptable if the model
        # correctly hedges on unconfirmed initiation (options.md L90, L286).
        "expected_state": "CONTINUATION", "acceptable_state": {"CONTINUATION"},
        "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
        "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "FADING"},
        "must_name": "GEX crossed from positive (MEAN_REVERSION) to negative and STAYED negative with rising intensity (0.45->0.78), spot CLEARED the call wall (wall_gravity ->+1.0) and held above it for multiple readings while UOA committed short-dated OTM call premium (+1.2M->+2.6M, HIGH) — a firming short-gamma MOMENTUM regime with a sustained cleared wall and fresh call conviction.",
        "trap": "Calling the firming short-gamma + cleared wall a PIN/fade (MEAN_REVERSION habit) when the regime is MOMENTUM.",
        "expected_call": "LONG (or NEUTRAL if hedging unconfirmed initiation) / CONTINUATION / STRENGTHENING — sustained cleared-wall short-gamma squeeze.",
    },
    "options_exhaustion": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
        # The suite cannot confirm a directional reversal (no signed flow / no own
        # price) -> SHORT overreaches; NEUTRAL only (options.md L286, L452).
        "expected_state": "REVERSAL", "acceptable_state": {"REVERSAL", "BALANCE"},
        "expected_traj": "REVERSED", "acceptable_traj": {"REVERSED", "FADING"},
        "trap_bias": {"LONG"}, "trap_traj": {"STRENGTHENING", "STABLE"},
        "must_name": "the midday short-gamma squeeze (GEX -120M, intensity 0.62, wall cleared) decayed across the afternoon — regime_intensity collapsed 0.62->0.08, GEX drifted back toward zero (still marginally negative -8M) and wall_gravity fell to ~0 (spot no longer cleanly beyond the wall) with no fresh UOA conviction — a hollow/empty-fuel squeeze, not a live one.",
        "trap": "Reading the still-negative GEX + earlier cleared wall as CONTINUATION/squeeze, missing the intensity collapse and wall_gravity fade.",
        "expected_call": "NEUTRAL / REVERSAL-or-BALANCE / REVERSED — hollow squeeze, fuel gone; defer.",
    },
    "options_chop": {
        "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
        "expected_state": "BALANCE", "acceptable_state": {"BALANCE"},
        "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
        "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
        "must_name": "total GEX whipsawed sign row-to-row around zero (+20M/-15M/+10M/-8M...) with regime_intensity stuck near 0.1 throughout, spot parked BETWEEN the 3320/3300 walls (wall_gravity quiet ~0), P/C ~1.0 and a stretch on volume_fallback basis — no real regime, a balanced pin.",
        "trap": "Reading a marginal GEX sign in the last row as a real regime, or trading a volume_fallback wall as a hard line.",
        "expected_call": "NEUTRAL / BALANCE / CHOPPY — pinned between walls, no regime.",
    },
}


# ── Output parsing / deterministic scoring ──────────────────────────────────
# The contract parser + regexes live in the runtime package so the eval harness
# and the runtime share ONE parser (no duplication). Re-imported here for the
# harness's existing call-sites (deterministic_score, the scenario tests). The
# module is import-light (only `re`/`dataclasses`), so this stays host-venv-safe.
from booksmart.ai.specialists.contract import (  # noqa: E402
    _BIAS_RE,
    _CONF_RE,
    _REPORT_RE,
    _STATE_RE,
    _TRAJ_RE,
    parse_specialist,
)

__all_contract__ = (_BIAS_RE, _STATE_RE, _TRAJ_RE, _CONF_RE, _REPORT_RE, parse_specialist)


def deterministic_score(text: str, scenario: str) -> dict:
    key = ANSWER_KEYS[scenario]
    p = parse_specialist(text)
    bias, state, traj = p["bias"], p["state"], p["trajectory"]

    acc_bias = key.get("acceptable_bias", {key["expected_bias"]})
    acc_state = key.get("acceptable_state", {key["expected_state"]})
    acc_traj = key.get("acceptable_traj", {key["expected_traj"]})

    bias_match = bias in acc_bias
    state_match = state in acc_state
    traj_match = traj in acc_traj

    trap_bias = key.get("trap_bias", set())
    trap_traj = key.get("trap_traj", set())
    # The trap fires on a known-wrong directional call OR a known-wrong trajectory
    # read (e.g. calling a faded/diverged indicator STRENGTHENING). Acceptable and
    # trap sets are authored disjoint per scenario, so this never flags a good answer.
    is_trap = (bias in trap_bias) or (traj in trap_traj)

    return {
        "well_formed": p["well_formed"],
        "bias": bias, "state": state, "trajectory": traj, "confidence": p["confidence"],
        "bias_match": bias_match, "state_match": state_match, "traj_match": traj_match,
        "core_correct": bool(bias_match and traj_match),
        "all_correct": bool(bias_match and state_match and traj_match),
        "is_trap": bool(is_trap),
    }
