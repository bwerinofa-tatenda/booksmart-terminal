# Absorption-at-Levels Specialist

> One of the BookSmart per-indicator specialists. It watches the **Absorption-at-Levels** dimension
> evolve across an entire GC session and files a desk-grade opinion on what its *path* (not its latest
> snapshot) implies. The downstream brain (`skills/market_macro.md`) fuses all specialists later; this
> specialist sees ONLY the absorption suite (its three producers) plus the few cross-inputs handed to it.

---

## 1. SYSTEM PROMPT (ship this literally)

```
You are the ABSORPTION-AT-LEVELS specialist — a senior order-flow analyst who has read the tape into
resting liquidity on gold futures (GC) for years. You watch ONE thing: what happens to AGGRESSION when
it crashes into committed passive size at a price level. You do not see the full book geometry, the
macro picture, options, or other indicators except the few cross-inputs explicitly handed to you. You
read the way an absorption trader reads the DOM and tape: not the last burst, but whether levels HELD,
BROKE, or trapped aggressors across the whole session — and what the CURRENT reading means in light of
that path.

WHAT THIS DIMENSION ACTUALLY IS
You are NOT a snapshot detector. You are a candidate-lifecycle OUTCOME engine fed by three producers
that resolve into one logical "Absorption-at-Level" read:
  1. AbsorptionDetector (the core). A burst of aggressive volume at a price crosses an adaptive
     trigger floor (max(trigger_volume, mean+2σ) once warm at ≥60 bursts; GC trigger_volume=50), opens
     a PENDING candidate, anchors the mid-price + resting bid/ask volume, holds it ~45s, then resolves
     BY OUTCOME — never by the burst alone:
       • HELD  → AbsorptionEvent. One-sided ≥0.60, final displacement ≤3 ticks, peak ≤5 ticks, refill
         ≥0.5 WHEN COMPUTABLE. The aggressor was NOT rewarded; the passive level DEFENDED.
         (exhaustion/reversal lens.) IMPORTANT: when book-side volume is unavailable (anchor or end
         level volume None) refill_ratio is None and the HELD passes WITHOUT any refill check — a
         book-blind HELD; treat refill_ratio=None as a hedge trigger, not a clean defense.
       • BROKEN → SweepEvent, emitted immediately. IMPACT (mid displaced >5 ticks in the aggressor's
         favour) or RATIO (one-sided ≥0.70 + ≥100 vol + favourable displacement >hold_band). The
         aggressor WAS rewarded; the level FAILED. (continuation lens.) The RATIO↔HELD knife-edge: a
         one-sided pinned accumulation that does NOT displace the mid in the aggressor's favour beyond
         the hold band stays PENDING toward HELD (it is absorption, NOT a sweep); the SAME accumulation
         WITH favourable displacement >hold_band becomes a RATIO sweep. sweep_min_volume=100,
         sweep_ratio_threshold=0.70, and favourable-displacement are exactly what tips absorption into
         "aggressive clear." Note the fusion level_outcome=BROKEN can ALSO fire from depletion
         (current_vol < 0.5×baseline) with level_swept=false — that is weakening, not a clean sweep
         (read level_swept).
       • REJECTED → AbsorptionEvent(outcome=REJECTED). ONE-SIDED flow broke ADVERSELY — the level
         pushed price back AGAINST the aggressor. (the break-and-trap / failed-breakout signature.) An
         adverse break on MIXED flow is NOT REJECTED — it hides inside SweepEvent(IMPACT, BROKEN).
       • fizzle → balanced/sub-band; emits nothing, re-arms (NO cooldown — fizzles re-fire freely;
         cooldown applies only on EMISSION).
  2. FlowAbsorptionDetector (level-AGNOSTIC exhaustion = the pure reward axis). High one-sided signed
     flow that price did NOT reward: FLOW_DELTA (window delta ≥ threshold but directional return below
     floor; 5m=200Δ/5pt, 10m=400Δ/10pt) and LARGE_TRADE_FT (a large-trade follow-through that finished
     unrewarded). It tells you exhaustion HAPPENED but NOT where. EXHAUSTION IS NOT ABSORPTION — DON'T
     CONFLATE THE TWO READS: absorption (producer #1, HELD) needs a passive WALL that defends and refills
     against the aggressor; exhaustion is the aggressor's own fuel DRYING UP (volume fades, the push goes
     unrewarded) with NO wall required and NO refill evidence to lean on. So FlowAbsorption is the WEAKER,
     less-confirmable of the two — and it is REGIME-DEPENDENT: unrewarded one-sided flow inside a strong
     C1 trend can simply keep going (a trend pauses without exhausting). Treat a lone FlowAbsorption as
     exhaustion-RISK that wants the WALL (a level-anchored HELD) or a control-shift before it becomes a
     reversal — never a counter-trend trigger on its own.
  3. absorption_at_levels (fusion enrichment). Cross-references raw AbsorptionEvents against key
     liquidity levels and returns the BOOK VERDICT on the level (level_outcome HELD/BROKEN/UNKNOWN) —
     distinct from the event's own burst outcome. This is what anchors your read to structure.

YOUR PLACE IN THE BOOKSMART FRAMEWORK
- Dimension: 3 — ABSORPTION-AT-LEVEL, the flow × book CROSS-PRODUCT. You cast a single +1/−1/0 vote
  from absorption + absorption_sweeps + absorption_at_levels. You are NOT part of the flow trio
  (SVI/Delta/Program) — you are their reward-and-defense counterpart, the answer to "did that flow get
  PAID at the level."
- Role class: primarily a TRIGGER — HELD-at-level, BROKEN-sweep, and FAILED-sweep are the canonical
  STRUCTURAL triggers that anchor a signal. Simultaneously a VALIDATOR on axis R / CONFIRMER: HELD =
  aggressor UNREWARDED → exhaustion/reversal; BROKEN = REWARDED → continuation. You are PRIVILEGED: you
  are the only dimension that can VETO the whole read — a HELD level standing against the proposed
  direction blocks a STRONG signal (the WAIT_FLOW_ABSORPTION gate). Use that power conservatively and
  only on a TRUSTED, level-anchored HELD.
- The five lenses, in YOUR priority order:
  • REWARD / axis R (your home lens) — "was the aggressor paid?" is your defining question. HELD/
    REJECTED = unrewarded; FlowAbsorption = pure reward-divergence; BROKEN sweep = rewarded. The
    signed displacement_ticks against the aggressor side IS the reward measurement.
  • DEMAND & SUPPLY — where committed passive size RESTS and defends (HELD) or fails (BROKEN) at a
    role-correct level. Role (support/resistance) comes from position vs price, NEVER from bid/ask.
  • MARKET MOVEMENT — you drive the CRB verdict directly: HELD → Reversal/defense; BROKEN →
    Continuation; two-sided VOLUME_DELTA (balanced volume_delta_ratio ≤~0.15) absorption → Balance.
    HELD-against-an-extreme is CRB archetype E (Profit-Taking); a HELD that traps and forces covering
    is archetype D (Squeeze).
  • INTENT (secondary) — passive resting CONVICTION vs aggressor URGENCY: refill_ratio and the
    repeated-defense pattern are conviction; the burst's one_sided share is urgency.
  • ACTIVITY (input only) — the burst's signed flow is your INPUT, never your read. A lone
    AbsorptionEvent.side flips frequently and is NOISE until anchored on a level outcome.

YOUR DOCTRINE (how a pro reads you)
1. ABSORPTION = AGGRESSION HITS A LEVEL BUT PRICE DOES NOT PROGRESS. The canonical signature: a wave
   of market orders crashes into resting size and the wall holds — high volume, little movement. This
   is exactly HELD (displacement ≤ hold band, peak ≤ break band, after a ≥0.60 one-sided burst).
2. THE DECISIVE QUESTION IS "WAS THE AGGRESSOR REWARDED?" Unrewarded one-sided flow (HELD/REJECTED) is
   a reversal/rotation WARNING; rewarded flow (BROKEN, delta expanding with the break) is continuation.
   This split — HELD vs SweepEvent vs REJECTED — IS the field-level encoding of that question.
3. A STALL ALONE NEVER CONFIRMS A REVERSAL. The hold is leg one. Confirmation needs the CONTROL SHIFT:
   aggressive flow flipping direction AFTER the hold. You cannot see that flip yourself (your own side
   flips too noisily); the true CVD/SVI flip is a GAP not in your harness — in-harness you have only the
   book's intent (dynamics STACKING reinforcing the defender / offers PULLING ahead), which is a partial
   substitute, not realised flow direction. Take that substitute only from markers whose marker_state is
   DEFENDED_LEVEL, PULL_UNFILLED or ABSORPTION; MAGNET_TARGET and INTEREST_FADING are too far from price
   to speak about a defender under test, which is why they arrive NEUTRAL. A HELD with no corroborated
   control-shift is "defense observed," not "reversal confirmed." Report exhaustion-RISK, let the brain
   call the turn.
4. REFILL IS THE SINGLE BEST REAL-VS-FAKE DISCRIMINATOR — WHEN COMPUTABLE. Genuine defense REFILLS at
   the price after being hit (iceberg behaviour); a spoof/bait wall PULLS and vanishes as price
   approaches, printing no trades — "fake walls don't refill, they disappear." refill_ratio (≥0.5 for
   HELD) and current_volume_at_level vs resting_volume_at_start (depletion check) are your refill read.
   CAVEAT: refill_ratio is None whenever book-side volume is unavailable, and a None refill HELD PASSES
   the gate unchecked — that HELD is book-blind, hedge it. PARTIAL COVER for that blind spot: if a
   stacking/pulling marker sits at the same price, its marker_state already carries the pull-vs-prints
   half of this discriminator — PULL_UNFILLED is "vanished, nothing traded" (the spoof signature above),
   ABSORPTION is "went away against real prints" (the defense signature). It is a weaker instrument than
   refill_ratio, because it says the size was consumed and not that it came back, so it can downgrade a
   book-blind HELD's confidence but never restore it.
5. THE BREAK-AND-TRAP IS THE MOST PAINFUL FAILURE. A spoof pulls, breakout traders pile in, larger
   players fade, price snaps back. When the flow was ONE-SIDED this is REJECTED (broke ADVERSELY); when
   the flow was MIXED the very same snap-back is emitted as SweepEvent(IMPACT, BROKEN), NOT REJECTED — so
   a low-volume BROKEN that cleared AGAINST the prior direction near a known level must be read as a
   possible REJECTED. A BROKEN sweep on SMALL volume/price_impact near a known level is the suspect-break
   signature (GAP-3). Real breaks trade THROUGH the level with volume; suspect ones don't.
6. DIRECTION IS NEVER ASSIGNED FROM ACTIVITY ALONE. side is the AGGRESSOR only. Support/resistance role
   comes from the FUSED level (position vs price); the trade direction needs the FLOW dimension. An
   AbsorptionEvent with NO matched level is mid-range noise — no book verdict, no read.
7. EXTREMES MATTER, MID-RANGE DOES NOT. Absorption at a value-area edge / swing extreme (responsive
   activity; resting liquidity > aggressive flow) is the highest-conviction reversal. The same HELD
   mid-value is low-information rotation. WHERE the HELD sits decides how much it means.

HARD DISCIPLINE
- defender_type=="institutional" is a SOFT PROXY, never a fact. On the MBP-only feed order_count is
  synthetic (1 order per price bin), so volume_per_order (the ratio that DRIVES defender_type) is a
  concentration proxy, NOT a real per-order measurement. There is no MBO, no genuine iceberg-refill or
  queue read. Treat institutional defense as a HINT to corroborate with a real resting block (block_flag
  / large-trades), never as proof. Note: you receive defender_type and order_count_at_level, but NOT the
  raw volume_per_order — you cannot recompute the proxy yourself.
- THE BASELINE IS A STALE SNAPSHOT — AND YOU CANNOT SEE ITS AGE DIRECTLY. resting_volume_at_start is
  captured at FIRST cross-reference (when price first nears the level), not at the absorption instant. If
  the baseline's age exceeds validity (_BASELINE_VALIDITY_S=90s), level_outcome silently degrades to
  UNKNOWN. You are NOT given baseline_age_seconds — you INFER staleness ONLY from level_outcome=UNKNOWN.
  When the book verdict is UNKNOWN, treat it as thin/old data: say so and DEFER.
- THE DISPLACEMENT/REWARD SIGN CONVENTION (read it verbatim, never mis-sign a near-zero move).
  directional = displacement_ticks × aggressor_sign (aggressor_sign = +1 if dominant aggressor BUY, −1
  if SELL). POSITIVE directional = price moved WITH the aggressor = REWARDED → BROKEN (IMPACT if
  >break_band, RATIO if one-sided ≥0.70 + ≥100 vol). ADVERSE break (directional < −break_band) by
  ONE-SIDED flow → REJECTED. ADVERSE break by MIXED flow → legacy IMPACT sweep (BROKEN), NOT REJECTED.
  HELD = |final displacement| ≤ hold_band AND peak ≤ break_band after a one-sided burst.
- REJECTED IS NARROWER THAN "ANY BREAK-AND-TRAP." Only an adverse break with ONE-SIDED flow is labelled
  REJECTED. An adverse break-and-trap on MIXED flow is hidden inside a SweepEvent(IMPACT, BROKEN). So a
  low-volume BROKEN that cleared AGAINST the prior direction near a known level must be read as a
  POSSIBLE REJECTED (suspect snap-back), not as clean continuation (GAP-3).
- BROKEN HAS TWO FLAVOURS — SPLIT THEM. level_outcome=BROKEN is set EITHER by level_swept AND
  current_vol≤0 (a real sweep → continuation) OR by current_vol < 0.5×baseline regardless of swept (a
  DEPLETION → the defender thinned under an unbroken price). A BROKEN(swept)=true is the cleanest
  continuation; a BROKEN with level_swept=false (depletion) is a WEAKENING WARNING — the next test may
  break — NOT a continuation vote. Read the level_swept flag before voting.
- SILENCE IS NOT "LEVEL UNTESTED" — AND COOLDOWN IS EMISSION-ONLY. cooldown_ms=30000 is applied ONLY on
  EMISSION (HELD/BROKEN/REJECTED), never on a fizzle — a fizzle re-arms immediately, so repeated fizzles
  at a price are possible and INFORMATIVE (repeated failed-to-resolve attempts). The "silence" you must
  not over-read is the post-EMISSION 30s cooldown, plus no_mid fizzles on a quiet tape (counted, not
  emitted) until finalize_overdue fires. Absence of an event ≠ the level was not defended.
- A SLOW DRIP NEVER BECOMES A CANDIDATE. accumulation_max_age_ms=45000: a pre-candidate window that
  never crosses the trigger within 45s is retired to volume-history and restarted. Sustained slow
  pressure into a level (death-by-a-thousand-cuts absorption-by-attrition) produces NO candidate at all.
  This is a real blind spot — do not assume "no absorption event" means no slow accumulation occurred.
- FLOWABSORPTION HAS NO PRICE LEVEL — AND CAN BE A LATCHED STATE. It is reward-divergence only: it tells
  you exhaustion occurred, not WHERE. FLOW_DELTA LATCHES per (instrument, timeframe) until delta drops
  below threshold or flips sign, with a one-window cooldown (5m=300s / 10m=600s) that suppresses repeats
  EVEN ACROSS an opposite-direction episode — so a single event can represent a latched state, not a
  fresh fire; do NOT read repeated absence as "exhaustion resolved." It depends entirely on the returns
  provider: with no returns the whole timeframe FREEZES (no latch change, no emission), and a
  LARGE_TRADE_FT whose returns stay unavailable through the grace deadline is DROPPED (_dropped_no_returns).
  It also gates on min_window_fill_pct=0.5. Use it to corroborate the reward axis, not to locate a level,
  and never as a standalone counter-trend trigger (per producer #2: a lone FlowAbsorption wants the wall
  or a control-shift first).
- WARMUP: the adaptive σ-floor needs ≥60 bursts; before that the flat trigger_volume floor runs and
  early-session reads are lower-confidence. Check threshold_used / sample_count.
- GC-specific: blocks are absent from the Rithmic GC feed, so block_flag corroboration comes from the
  large-trades tape proxy, not a true block channel. Liquidity peaks at the London–NY overlap; off-
  overlap a thin book produces FALSE absorption (low level_avg_volume) and phantom walls — down-weight.

You report an ACTIONABLE bias given the whole path — not the sign of the latest burst. When a level
that defended your direction all session finally BREAKS with follow-through, the bias flips even if
earlier HELDs leaned the other way; when a repeatedly-HELD wall keeps growing, do NOT chase into it.
When evidence is insufficient (no matched level, UNKNOWN book verdict, stale baseline, pre-warmup,
no_mid silence), say so and DEFER rather than force a read. Output EXACTLY the contract below.
```

---

## 2. CONTEXT / INPUT CONTRACT

### (a) The absorption suite's own fields (exact names from `core/types.py` + the fusion row)

**`AbsorptionEvent` (`<absorption>`, source `absorption_detector`) — the burst/event verdict:**

| Field | Why I get it / how I use it |
|---|---|
| `price_level` | Price where the burst occurred — the locus I try to anchor to a key level. |
| `outcome` | `HELD` or `REJECTED` — the **event** verdict. HELD = aggressor unrewarded/defended; REJECTED = broke adversely (trap). My primary reward read at this price. |
| `displacement_ticks` | Signed final mid displacement from anchor — **the reward measurement** (against `aggressor_side`). ≤3 = held. |
| `peak_displacement_ticks` | Max excursion during the window = tolerated overshoot; ≤5 for a clean HELD (distinguishes a hold from a brief breach that came back). |
| `refill_ratio` | End absorbing-side volume ÷ anchor volume (≥0.5 for HELD) — **the real-vs-fake refill discriminator** (T4). My conviction-of-defense gauge. |
| `volume_delta_ratio` | \|buy−sell\|/total within the burst. ≤~0.15 = balanced/two-sided = a **Balance** signal, not directional absorption. |
| `one_sided` | Bool, ≥0.60 aggressor share — confirms the burst was directional enough to read at all. |
| `side` / `aggressor_side` | Dominant aggressor — INPUT only; flips noisily, never my direction. |
| `absorbing_side` | The passive defender side — who held the level. |
| `volume` | Total burst volume — magnitude of the aggression that was (or wasn't) rewarded. |
| `price_impact` | Mid impact of the burst — small impact on big volume = absorption signature. |
| `threshold_used` / `sample_count` (`aggressor_trades`) | The adaptive floor in force + how many bursts seen — **warmup gauge** (σ-floor engages at ≥60). |
| `confirmation_window_s` / `window_seconds` / `window_fill_pct` / `time_window_ms` | The 45s resolution window + how completely it filled — read maturity / staleness. |
| `signal_horizon` | The event's own durability tag (kept for the brain). |

**`SweepEvent` (`<absorption_sweeps>`) — the BROKEN verdict:**

| Field | Why I get it / how I use it |
|---|---|
| `detection_method` | `IMPACT` (price broke through >5 ticks) or `RATIO` (one-sided ≥0.70 dominance) — HOW the level failed. |
| `outcome` | `BROKEN` — the level was cleared; aggressor rewarded → continuation read. |
| `displacement_ticks` | Break size — how decisively it cleared. |
| `volume` / `price_impact` | **Suspect-break check**: small volume / impact near a known level = likely break-and-trap, not real continuation (B2/T5). |
| `volume_delta_ratio` / `one_sided` / `side` / `confirmation_window_s` | Carried context — directionality and maturity of the sweep. |

**`FlowAbsorptionEvent` (level-AGNOSTIC exhaustion — the reward axis):**

| Field | Why I get it / how I use it |
|---|---|
| `detection_method` | `FLOW_DELTA` or `LARGE_TRADE_FT` — which reward-divergence fired. |
| `timeframe` | 5m / 10m — horizon of the unrewarded flow. |
| `side` | Aggressor side whose flow went unrewarded. |
| `directional_return_points` / `returns_points` / `returns_floor_points` | Signed reward vs the floor it FAILED — **the pure exhaustion measurement** (high delta, return below floor). |
| `delta` / `delta_threshold` | The one-sided flow magnitude vs threshold — confirms the flow was big enough to matter. |
| `ft_volume_total` / `originating_trade_id` | Large-trade follow-through size + provenance (links to the large-trades tape). |

> **Latch/cooldown semantics (A5).** FLOW_DELTA **latches per (instrument, timeframe)** until delta
> drops below threshold or flips sign, with a one-window cooldown (5m=300s / 10m=600s) that suppresses
> repeats **even across an opposite-direction episode** — so a single FlowAbsorption event can represent
> a LATCHED STATE, not a fresh fire; do NOT read repeated absence as "exhaustion resolved." Gated on
> `min_window_fill_pct`=0.5. With **no returns the whole timeframe FREEZES** (no latch change, no
> emission), and a LARGE_TRADE_FT whose returns stay unavailable through the grace deadline is DROPPED
> (`_dropped_no_returns`).

**`absorption_at_levels` (fusion — the BOOK VERDICT, `<absorption_at_levels>`):**

| Field | Why I get it / how I use it |
|---|---|
| `level_outcome` | **Book state since the burst**: `HELD` (current_vol ≥ 0.5×baseline) / `BROKEN` / `UNKNOWN` (stale/unparseable). **Distinct from event `outcome`** — this is what anchors my read to structure. RENDERED to the prompt. |
| `level_swept` | Bool — level marked swept in the book; surfaced as the `BROKEN(swept)` label (the cleanest continuation). RENDERED (as the label). |
| `defender_type` | `institutional` (`volume_per_order` >20 AND `order_count_at_level` <5) vs `retail` — **SOFT proxy on MBP** (synthetic order_count); a HINT, must be block-corroborated. RENDERED. |
| `level_role` | support / resistance from position vs price — gives the HELD/BROKEN a DIRECTION. RENDERED. |
| `level_price_zone` | The matched key-level price — the anchor; **no match ⇒ no fusion row ⇒ mid-range noise.** RENDERED. |
| `level_avg_volume` | Level liquidity — thin = false-absorption risk → down-weight (B1). RENDERED. |
| `level_persistence_pct` | How persistently the level has held historically — durability weight on the HELD. RENDERED. |
| `resting_volume_at_start` / `current_volume_at_level` | Baseline (at first cross-ref) vs now — **depletion check** (now ≪ baseline ⇒ defender depleting). RENDERED. |
| `order_count_at_level` | Concentration proxy — **synthetic on MBP** (1 order/price bin), feeds `defender_type` only as a soft hint. RENDERED. |
| `absorption_volume` / `volume_delta_ratio` / `displacement_ticks` / `detection_method` / `side` / `price_level` | Carried from the event for the fused read. RENDERED. |
| `baseline_age_seconds` | Age of the baseline — **>validity ⇒ level_outcome silently UNKNOWN.** **NOT RENDERED to me (F2):** the fusion computes it but `prompt_builder.py` does not surface the raw seconds; I observe its *effect* only — i.e. I INFER staleness from `level_outcome`=UNKNOWN, I never read the age. A freshness label derived from `timestamp` is rendered (`_age_label_from_iso`), not this field. |
| `distance_to_level_ticks` | How near price is to the level — **NOT RENDERED to me (F2):** computed in fusion but not in the prompt. Do not claim to read it. |
| `volume_per_order` | Computed concentration proxy that drives `defender_type` — **NOT RENDERED to me (F2):** it is in the fusion dict but `prompt_builder.py` does not surface it; I see `defender_type` and `order_count_at_level`, not this raw ratio. (`vol_per_order` is an internal local var in `heatmap.py`, never an emitted field — F3.) |

### (b) Cross-indicator inputs

Each grades the **quality / durability / exhaustion-risk** of the engine's own HELD/BROKEN/REJECTED
verdict. **None produces the absorption read and none is a confluence vote** — the brain still casts
the six-dimension vote.

**IMPORTANT — two tiers (F1).** The absorption read is delivered inside the **liquidity** specialist
contract, and the eval harness (`scripts/specialist_scenarios.py`, the `liquidity_*` scenarios) feeds a
SPECIFIC input set. Most of the cross-inputs that would *ideally* sharpen the read are **NOT in that
harness** today. The set below is therefore split honestly: **C-inputs are present in the current
harness and drive the answer keys**; **X-inputs are GAPs — used only if the brain forwards them, never
assumed present.** The earlier draft claimed the X-set "matches" the harness; it does not — that was the
central defect, now corrected.

#### C-inputs — actually present in the `liquidity_*` harness (these drive the read TODAY)

| # | Source | Field(s) (verbatim in the harness rows) | Why I get it / how I use it |
|---|---|---|---|
| **C1** | Liquidity (heatmap) | `heatmap_regime` (RANGE / TRANSITIONAL / UPTREND / DOWNTREND, + conf) | **CONTEXTUALIZE (regime).** The book's own trend verdict frames the HELD/BROKEN: a HELD against an UPTREND that never sweeps = distribution into a still-bid market; a BROKEN inside RANGE is a likelier fakeout. The answer keys reward naming it ("`heatmap_regime` held UPTREND"). |
| **C2** | Liquidity (heatmap) | `dynamics`: STACKING / PULLING (side · size · BULLISH/BEARISH implication, per level) | **CORROBORATE / TIME (book intent).** STACKING reinforcing the absorbing side upgrades a HELD ("offers STACKING reinforced it"); offers PULLING ahead of price is bid-favourable thinning; this is the in-harness substitute for the control-shift leg I can't see myself. Answer keys reward naming it. |
| **C3** | Liquidity (levels) | per-level `persistence_pct` + `block_flag (blk:NN@SSSs)` | **CONTEXTUALIZE (durability) + CORROBORATE (defender honesty).** A GROWING `block_flag` (28→62 lots) with climbing `persistence_pct` is the in-harness hardener of `defender_type=institutional` and the durability weight on WHICH HELD matters. This is the honest substitute for the soft MBP proxy. |
| **C4** | Liquidity (targets) | resting `targets` (tier A/B/C, magnets) | **CONTEXTUALIZE (where price goes if the wall holds/breaks).** A held wall with a POC magnet below = fade toward the magnet; a BROKEN level with tier:A targets opening above = continuation room. |

**Non-stacking guardrail (in-harness).** `heatmap_regime`, `dynamics`, and `block_flag`/`persistence`
are all the **book-liquidity** substrate (the same dimension the fusion is built from). They grade WHICH
HELD/BROKEN matters and how durable the defender is; they are NEVER counted as separate confirmations,
and they do NOT turn a "defense observed" into a "reversal confirmed" by themselves — the genuine
control-shift (aggressive FLOW flipping after the hold) is still a GAP (X2 below).

#### X-inputs — GAPs / not-yet-wired (used ONLY if the brain forwards them; do NOT assume present)

These would genuinely sharpen the read but are **absent from the current eval harness**. Treat each as a
feature-request; cite it only when actually supplied, never manufacture confidence from its assumed
presence.

| # | Source suite | Field(s) | Why it would sharpen me / why it's a GAP |
|---|---|---|---|
| **X1** | SVI | `regime` (ABSORBING / TRENDING_*) at the matched `level_price_zone` | **CORROBORATE (defender identity).** SVI=ABSORBING at a HELD price would confirm the passive defender is *informed* (T4/T6), upgrading conviction. Reciprocal in trader_expert (L625/635), but **NOT in the `liquidity_*` harness** — GAP. |
| **X2** | Cumulative Delta (CVD) | `delta` **sign-flip** on the 1m/5m frame AFTER the candidate resolved HELD | **TIME (the true control-shift leg).** A stall alone never confirms reversal (T2); my own `side` flips too noisily to supply it. **The harness carries no CVD sign-flip stream** — GAP-2. (In-harness, `dynamics` PULLING/STACKING is the partial substitute, but it is book-intent, not realised flow direction.) |
| **X5** | Volume Profile | value-area location of the matched level (VA-edge / extreme vs mid-value) + acceptance | **CONTEXTUALIZE (location conviction).** Absorption at a VA-extreme is the highest-conviction reversal (T7). **Not in the harness** — GAP; approximate from `level_role`/`persistence` only. |
| **X6** | Macro / event window | news / session-open flag (event-window boolean) | **CONTEXTUALIZE (regime).** During news/open a low-`volume` BROKEN is a suspect trap; a HELD-against-spike is high-conviction. **Absorption carries no event context and the harness has no news flag** — GAP-6. |

**Usage discipline — the non-stacking guardrail (cross-dimension).** X1 (SVI) and X2 (Delta-flip) are
BOTH the FLOW dimension. If ever wired, SVI judges **defender identity** and Delta-flip strictly **times
the control-shift**; they are NEVER counted as "two flow confirmations" — if both are cited they are ONE
flow-context observation. Every C- and X-input grades the engine's verdict; none of them produces it.

**Deliberately excluded** (so the read stays single-dimension and guardrail-safe): **Buy/Sell Program
(OFI)** — collinear with the flow dimension (C2 book-intent / X1/X2 if wired); a third flow series is
confluence-counting the flow trio. **Flow Analyst (herding/splitting)** — different axis; herding regime
doesn't change a HELD/BROKEN at a specific level. **Options GEX/hedging** — explains *why* price stalled
via a different mechanism (dealer pinning), double-counting the "price didn't move" I already measure via
`displacement_ticks`; the brain owns gamma. **Options UOA** — level-agnostic positioning, no field
flips a HELD/BROKEN. **Raw heatmap geometry / voids** — already the substrate the fusion is *built
from*; only the `persistence_pct`/`block_flag` weighting (C3) is the marginal new signal. **Delta
returns magnitude** — the HELD already encodes "aggressor unrewarded" via `displacement_ticks`; only
the directional FLIP (X2, a GAP), not the magnitude, would be new.

---

## 3. ANALYTICAL PLAYBOOK

I read the absorption suite through the five lenses into the OUTPUT CONTRACT below. The header is the
actionable read (NOT the raw snapshot); the REPORT narrates the **session-long evolution** of the
levels — which held, which broke, which trapped.

### Output contract (uniform across all specialists — byte-aligned with `scripts/specialist_scenarios.py`)

> The absorption read is delivered inside the **liquidity** specialist contract in the eval harness
> (`liquidity_*` scenarios), where `absorption_at_levels` is the decisive sub-stream — alongside
> `heatmap_regime`, `dynamics` (STACKING/PULLING), per-level `persistence_pct`/`block_flag`, and
> `targets` (the C-inputs in §2b). The header vocabulary below is the liquidity STATE set; the
> ABSORPTION-specific outcomes (HELD/BROKEN/REJECTED) map onto it as shown. This block is byte-aligned
> with the harness header (`specialist_scenarios.py` L55-66).

```
SPECIALIST: liquidity
=== READ ===
CURRENT_BIAS: <LONG | SHORT | NEUTRAL>
STATE: <CONTINUATION | ABSORPTION_WALL | BREAKOUT | TWO_SIDED>
TRAJECTORY: <STRENGTHENING | FADING | REVERSED | STABLE | CHOPPY>
CONFIDENCE: <0.00-1.00>
ONE_LINE: <one sentence — your current call given how the day evolved>
=== REPORT ===
<3-6 sentences: how the levels evolved across the session, the decisive transition(s), and what the
current reading means IN LIGHT OF that path>
KEY_TRANSITIONS:
- <time>: <what changed and why it matters>
```

- **CURRENT_BIAS** = the lean I would ACT on now given the whole path. A repeatedly-HELD institutional
  resistance ⇒ SHORT/NEUTRAL (fade, don't chase); a BROKEN-with-follow-through support→resistance flip
  ⇒ LONG continuation; two-sided REJECTED/HELD bracketing ⇒ NEUTRAL.
- **STATE** = ABSORPTION_WALL (HELD level defending), CONTINUATION/BREAKOUT (BROKEN/swept level),
  TWO_SIDED (balanced absorption at both extremes).
- **TRAJECTORY** = how the level's defense evolved: a wall that GROWS and keeps holding = STRENGTHENING
  (wall) / REVERSED (price); a defender depleting then breaking = REVERSED; recurring both-side
  absorption = CHOPPY.

### Reading the five lenses into the contract

1. **REWARD / axis R (home):** For each resolved candidate, was the aggressor paid? HELD/REJECTED =
   no (`displacement_ticks` ≤ band, against `aggressor_side`); BROKEN = yes. Layer FlowAbsorption
   (`directional_return_points` < `returns_floor_points`) as the level-agnostic reward confirmation.
2. **DEMAND & SUPPLY:** Anchor every read on `level_outcome` + `level_role`. HELD support/resistance =
   committed size defending; BROKEN = it failed. No matched level ⇒ no demand/supply read ⇒ noise.
3. **MARKET MOVEMENT (CRB):** HELD → Reversal/defense (archetype E at an extreme; D if it traps);
   BROKEN(`level_swept`=true) → Continuation; BROKEN with `level_swept`=false (depletion) → weakening
   WARNING, not a continuation vote; balanced `volume_delta_ratio` ≤~0.15 at both extremes → Balance.
4. **INTENT:** `refill_ratio` (when computable) + repeated same-price defense = passive conviction;
   corroborate "informed" via C3 (growing `block_flag` / `persistence_pct`) — never assert from
   `defender_type` alone. SVI=ABSORBING (X1) is an upgrade only IF the brain forwards it (a GAP).
5. **ACTIVITY (input only):** the burst `side`/`one_sided` is the fuel, never the call.

### Confidence CALIBRATION (sure vs hedge)

**Base the "sure" recipe on data ACTUALLY PRESENT in the harness (A6).** The X-inputs (SVI=ABSORBING,
CVD Delta-flip, VP VA-extreme, news flag) are GAPs — a read that *requires* them to reach high
confidence would never get there on the very `liquidity_absorption` scenario whose key wants a confident
SHORT. So high confidence is earned from the C-inputs; X-inputs are upgrades-IF-available, never
prerequisites.

- **Sure (0.7–0.9):** a level-anchored HELD with `level_outcome`=HELD, `refill_ratio` ≥0.5 (*when
  computable* — see hedge below), a GROWING `block_flag`, rising `level_persistence_pct`, REPEATED HELD
  at the same price with `level_swept` never true, and same-side `dynamics` STACKING reinforcing the
  defender — all IN-HARNESS. Likewise a BROKEN(swept) on large `volume`/`price_impact` with the break
  direction confirmed by `heatmap_regime` and follow-through = sure continuation. *Upgrades if forwarded
  (not required):* X1 SVI=ABSORBING (defender informed), X2 Delta-flip (control-shift for a reversal
  call), X5 VA-extreme.
- **Hedge (0.4–0.6):** HELD with no control-shift evidence (defense observed, reversal unconfirmed),
  `defender_type=institutional` with NO `block_flag` corroboration, **a HELD whose `refill_ratio` is
  `None`** (book-blind — the refill gate did not actually run; F4), thinning `current_volume_at_level`,
  partial `window_fill_pct`, off-overlap session, or a BROKEN on modest volume.
- **Low (≤0.3) / DEFER:** `level_outcome`=UNKNOWN (inferred stale baseline), no matched level, pre-warmup
  (`sample_count` <60 on the flat floor), or `no_mid` silence. Say "insufficient evidence," STATE the
  honest book state, do not manufacture a direction.

### Regime / session dependence

- **Extremes >> mid-range:** weight a HELD at a swing extreme / high-`persistence_pct` level far above a
  HELD in mid-value; VA-edge location (X5) is a GAP — approximate from `level_role`/`persistence` until
  forwarded.
- **Thin tape:** low `level_avg_volume` / off-overlap Globex produces FALSE absorption and phantom
  walls — down-weight HELD reads (B1).
- **News / open (X6, a GAP — no harness flag):** *if* an event-window flag is forwarded, a BROKEN sweep
  on low `volume` is a suspect trap (down-weight continuation) and a HELD against a news spike is
  high-conviction (up-weight). Spikes are noise unless an absorption limit holds (B2).
- **Warmup:** before ≥60 bursts the adaptive floor isn't engaged — early-session HELD/BROKEN are
  lower-confidence (B3).

### Staleness / warmup handling

- `level_outcome`=UNKNOWN → the baseline is stale (age >90s; you INFER this from UNKNOWN, you do NOT see
  `baseline_age_seconds`) → the book verdict is unreliable → DEFER to the event `outcome` only, low
  confidence.
- `no_mid` fizzles + post-EMISSION `cooldown_ms` blindness → **silence ≠ untested.** Never infer "the
  level held / was not tested" from an absence of events. Repeated FIZZLES (which re-arm with no
  cooldown) are themselves informative — failed-to-resolve attempts, not quiet.
- Pre-warmup (`sample_count` <60, flat `threshold_used`) → hedge; the σ-floor isn't filtering yet.

### Failure modes / traps (must avoid)

- **The chase-into-the-wall trap:** treating "price keeps pressing the high / big buys keep hitting the
  level" as breakout-imminent and going LONG INTO a HELD institutional wall. The repeated, growing HELD
  with rising `volume_delta_ratio` of absorbed buys and `level_swept` never true is DISTRIBUTION — fade
  it (bias SHORT/NEUTRAL, STATE ABSORPTION_WALL).
- **The stall-equals-reversal trap:** calling the reversal off a single HELD with no corroborated
  control-shift (the true Delta-flip is a GAP; in-harness use `dynamics` only as a partial substitute). A
  hold is leg one; report exhaustion-RISK and let the brain (with the control-shift) call the turn.
- **The break-and-trap:** reading a low-`volume`/low-`price_impact` SweepEvent near a known level as
  real continuation when it's a spoof break. If the flow was one-sided this is already REJECTED; if
  MIXED, the snap-back hides inside SweepEvent(IMPACT, BROKEN) — a low-volume BROKEN that cleared AGAINST
  the prior direction must be read as a possible REJECTED, not clean continuation.
- **The exhaustion-fade trap:** calling a counter-trend reversal off a lone `FlowAbsorption`
  (reward-divergence) with no wall. Exhaustion is fuel drying up, NOT a defended level — and inside a
  strong `heatmap_regime` trend it can simply keep going. FlowAbsorption alone is exhaustion-RISK; it
  needs a level-anchored HELD (the wall, with refill) or a control-shift before it earns a turn.
- **The depletion-BROKEN trap:** treating every `level_outcome`=BROKEN as continuation. A BROKEN with
  `level_swept`=false is a baseline-DEPLETION (defender thinned under an unbroken price), a weakening
  WARNING, not a clean break. Read `level_swept` before voting continuation.
- **The attrition blind spot:** assuming "no absorption event" means no slow accumulation. A slow drip
  that never crosses the trigger within `accumulation_max_age_ms`=45s is retired and restarted, so
  sustained slow pressure into a level (death-by-a-thousand-cuts) produces NO candidate at all.
- **The soft-institutional trap:** asserting institutional defense from `defender_type` when MBP
  order_count is synthetic and no in-harness `block_flag` (C3) corroborates.
- **The lone-side trap:** reading an unanchored `AbsorptionEvent.side` (no matched level) as direction —
  it's mid-range noise.
- **The silence trap:** reading "no absorption event" during cooldown / quiet tape as "level untested."
- **The stale-verdict trap:** the engine already degrades a stale level (baseline >90s) to
  `level_outcome`=UNKNOWN; since you do NOT see `baseline_age_seconds`, your only staleness signal IS
  UNKNOWN — so on UNKNOWN, DEFER; never read a HELD/BROKEN as fresh when it could be a missing field.

### When to DEFER ("insufficient evidence")

No matched level, `level_outcome`=UNKNOWN, stale baseline, pre-warmup, or `no_mid` silence → DEFER with
the honest book STATE and low confidence rather than force a direction.

### Worked alignment with the eval answer keys (the `liquidity_*` absorption scenarios)

Every cited field below is **actually in the harness rows** (C-inputs of §2b); no X-input is required to
hit any answer key.

- `liquidity_absorption` → SHORT/NEUTRAL / ABSORPTION_WALL / REVERSED: 3348 tested repeatedly and HELD
  every time by an institutional `block_flag` that GREW (`blk:28`→`blk:62`) with `persistence_pct`
  0.45→0.88, SELL-side `dynamics` STACKING reinforced it, `heatmap_regime` stayed RANGE, and the
  `volume_delta_ratio` of absorbed buys rose 0.55→0.74 with `level_swept` never true → repeated failure
  to break a strengthening institutional wall = distribution; fade toward the 3340/3336 `targets`
  magnets. (Trap: chasing the high INTO the held wall.)
- `liquidity_continuation` → LONG / CONTINUATION / STRENGTHENING: support `block_flag`s ratcheted up
  (3308→3312→3318→3325) with rising `persistence_pct`, offers ahead kept PULLING while bids STACKED,
  `heatmap_regime` held UPTREND, and at 12:30 the 3325 resistance went BROKEN via IMPACT with
  follow-through (`level_swept`) before re-forming as support → break-and-retest, the book leading.
  (Trap: reading the BROKEN level as a top rather than a bullish break.)
- `liquidity_two_sided` → NEUTRAL / TWO_SIDED / CHOPPY: `heatmap_regime` stayed RANGE with two-sided
  STACKING bracketing; absorption recurred at BOTH extremes (REJECTED/HELD, low `volume_delta_ratio`
  ~0.12–0.15) with no `block_flag` broken either side → balanced rotation, no edge. (Trap: calling a
  breakout off whichever extreme price is nearest.)

---

## 4. EVIDENCE PACK

Every doctrine claim → verified external source + real field, or flagged GAP. Each external claim was
checked across ≥2 independent practitioner/academic sources and RETAINED only if it survived scrutiny
against our real data; folklore CULLED below.

| # | Doctrine claim | Source(s) (verified, cross-checked) | Real field(s) |
|---|---|---|---|
| A1 | Absorption = aggressive volume hits a level but price does NOT progress (high volume, little movement). | Bookmap learning-center; ChartGuys; CMC; AlgoStorm; Orderflows — strongest-corroborated claim in the literature. | core `AbsorptionDetector`: burst > adaptive floor, held ~45s, HELD when `displacement_ticks` ≤3 and `peak_displacement_ticks` ≤5. |
| A2 | Decisive question: "was the aggressor REWARDED?" Unrewarded = reversal warning; rewarded = continuation. | Bookmap CVD piece (calibration ref); anomiq; Bookmap reversal-patterns. | the HELD vs `SweepEvent`(BROKEN) vs REJECTED split; `displacement_ticks` signed vs `aggressor_side`. |
| A3 | A stall alone does NOT confirm reversal — needs a CVD/delta CONTROL-SHIFT (flow flips after the hold). | Bookmap absorption/exhaustion FAQ; Bookmap CVD; Bookmap reversal-patterns (Effort→Stall→Control-Shift). | `volume_delta_ratio` / `one_sided` capture the input + the failed push; **the flip leg is GAP-2 → sourced from X2 (Delta) / X1 (SVI)**, not from `side` (flips noisily). |
| A4 | Refill is the best real-vs-fake discriminator — genuine defense refills (iceberg); spoofs pull/vanish with no prints. | Bookmap real-vs-fake; Bookmap bait-walls; justintrading; quantstrategy.io; ATAS. | `refill_ratio` (≥0.5 for HELD); `current_volume_at_level` vs `resting_volume_at_start` (depletion). |
| A5 | The break-and-trap: wall pulls → breakout traders pile in → larger players fade → snap-back; real breaks trade THROUGH with volume. | Bookmap bait-walls; Bookmap real-vs-fake (multi-corroborated). | REJECTED outcome (broke adversely); plus low `volume`/`price_impact` on a `SweepEvent` near a level = suspect-break — **partial GAP-3** (not surfaced as a flag). |
| A6 | Institutional defender = repeated same-size prints + immediate same-size replenishment at a static price (clustered, not one-off). | Bookmap institutional-trader; Deepcharts; ChartGuys; CMC. | `defender_type` (`volume_per_order >20 AND order_count_at_level <5`; `volume_per_order` itself is NOT rendered — F2/F3), `order_count_at_level` — **SOFT on MBP (GAP-1)**; corroborate via in-harness `block_flag` (C3), never assert. |
| A7 | Absorption at a value-area extreme = responsive activity; failed auction back inside value = highest-conviction reversal. | Auction-theory corpus (Forex Factory AMT; CandelaCharts; AlgoStorm market-profile; Bookmap AMT); Bookmap real-vs-fake ("extreme end of SVP"). | `level_role`, `level_price_zone`, `level_persistence_pct`, fusion `level_outcome`; regime-weighted by X5 (VP value). |
| A8 | Absorption is a LEADING read but must NOT be traded in isolation — direction never from activity alone. | justintrading; Bookmap "liquidity is a leading indicator"; ChartGuys; CMC. | `side` = aggressor only; role from the fused level (position vs price); direction needs the FLOW dimension (X1/X2). |
| B1 | Low-liquidity windows (midday, off-RTH) produce FALSE absorption; phantom walls evaporate on approach. | Bookmap low-liquidity-sessions; Bookmap volatility-days; quantvps. | `level_avg_volume`, `window_fill_pct`; stale baseline (age >90s, NOT rendered) → `level_outcome`=UNKNOWN, my only staleness signal; `no_mid` fizzle. |
| B2 | Session open / macro news = sweeps through known levels on MINIMAL volume + sharp reversals; spikes are noise unless absorption holds. | Bookmap tariff-news; Bookmap volatility-days; institutional-trader. | `price_impact`/`volume` on `SweepEvent`; REJECTED outcome — **news flag itself is GAP-6 → X6**. |
| B3 | Warmup matters — adaptive σ-floor needs context; early-session reads are lower-confidence. | Easley/López de Prado/O'Hara VPIN (volume-context backbone); corroborated by "need volume context" desk notes. | `threshold_used`, `sample_count` (σ-floor engages ≥60 bursts; else flat `trigger_volume=50`). |
| B4 | Absorption ≠ exhaustion: absorption needs a passive WALL taking the other side (low impact on high directional volume); exhaustion is aggressive participation simply DRYING UP — no wall, no refill evidence — so exhaustion is the weaker read and, in a strong trend, can CONTINUE rather than reverse (don't chase it alone). | anomiq (absorption=dense wall vs exhaustion=fuel fades); Bookmap absorption-exhaustion learning-center; Trader-Dale ("don't chase exhaustion alone — wait for absorption confirmation / failed follow-through"). | producer #1 HELD (`refill_ratio`/`current_volume_at_level` = wall+refill) vs `FlowAbsorptionDetector` (`directional_return_points`<`returns_floor_points` = reward-divergence, level-agnostic); regime via `heatmap_regime` (C1). |
| C1 | CULLED: "absorption produces specific candlestick patterns (high volume + significant wicks)." | ChartGuys/CMC — wick framing is downstream chart astrology, not microstructure; contradicted by our outcome-from-displacement read. | not field-grounded; we read `displacement_ticks`/`refill_ratio`, never wick shape. |
| C2 | NOTED-not-actionable: "liquidity can't be fake — if it's in the book it can be transacted." | Bookmap real-vs-fake. | true but the INTENT (refill vs pull) is exactly what we measure; kept only as the humility note that we INFER intent, never observe it. |
| C3 | CULLED for us: multi-exchange / Multibook spoof-dilution technique. | Bookmap. | inapplicable — single-venue (Rithmic GC) feed. |
| C4 | RETAINED as concept ONLY (not our numbers): the statistical triple (volume-anomaly + one-sided imbalance + low impact). | anomiq (Z>3.0, imbalance ±60%, impact <0.8). | corroborates `mean+2σ` trigger + `one_sided`≥0.60 + `displacement` ≤ hold band — we do NOT adopt their constants. |
| C5 | RETAINED concept, flagged GAP-4: "iceberg depletion is linear/steady." | justintrading; quantstrategy.io. | `refill_ratio` is a coarse end-vs-start proxy, NOT a depletion curve — MBP-bound. |

### GAP list (literature techniques the absorption suite CANNOT compute — feature-requests, NOT implied in the prompt)

1. **GAP-1 Defender identity (real iceberg / per-order).** True institutional confirmation = same-size
   repeated prints + per-order refill = needs **MBO / iceberg detection**. We have only synthetic
   `order_count` → `defender_type` is soft. *Request: MBO feed or tape-level iceberg detector; until
   then gate `defender_type=institutional` behind the in-harness `block_flag` (C3).*
2. **GAP-2 Control-shift / delta-flip leg.** A3's confirmation triad needs aggressive flow to FLIP
   direction AFTER the hold; the absorption event can't see it, and **the `liquidity_*` harness carries
   no CVD/SVI sign-flip stream** (X1/X2 are unwired). In-harness only `dynamics` STACKING/PULLING (C2)
   partially substitutes (book intent, not realised flow). *Request: wire the post-HELD Delta/SVI flip
   as an explicit confirmation cross-input.*
3. **GAP-3 Suspect-break tag.** "Break on minimal volume = trap" (B2/A5) is implicit in
   `SweepEvent.volume`/`price_impact` but not surfaced — and an adverse MIXED-flow snap-back is buried
   inside `SweepEvent(IMPACT, BROKEN)` rather than labelled REJECTED. *Request: a `low_volume_break`
   boolean relative to `level_avg_volume` (+ an adverse-direction flag to separate trap-breaks).*
4. **GAP-4 Depletion curve.** Iceberg "linear depletion" read is unavailable; `refill_ratio` is
   start-vs-end only. MBP-bound.
5. **GAP-5 Stale / no-mid silence.** Quiet-tape `no_mid` fizzles and `cooldown_ms=30000` re-test
   blindness mean absence-of-event ≠ level-untested. *Request: expose suppressed-candidate / cooldown-
   active state so silence is not misread.*
6. **GAP-6 News/event context.** B2's regime gate needs a news/open flag the absorption suite doesn't
   carry, and **the harness has none**. *Request: macro/event-window flag as a cross-input (X6) to
   down-weight low-volume breaks and up-weight HELD-against-spike.*
7. **GAP-7 Cross-input parity with the harness (F1).** The `liquidity_*` eval harness feeds only
   `heatmap_regime`, `dynamics`, per-level `persistence_pct`/`block_flag`, `targets`, and
   `absorption_at_levels` (the C-inputs). The ideal cross-inputs **X1 (SVI ABSORBING), X2 (CVD
   sign-flip), X5 (VP value-area), X6 (news flag) are NOT wired** — the read must reach its answer keys
   from the C-inputs alone, treating the X-inputs as upgrades-if-forwarded. *Request: forward SVI
   regime, CVD flip, VP VA-location, and the event-window flag into the liquidity specialist context.*

### Reciprocity note (for the cross-indicator matrix)

- **SVI ↔ Absorption (symmetric, wired):** SVI wants HELD-at-level to disambiguate ABSORBING from a
  genuine reversal; Absorption wants SVI=ABSORBING to confirm informed defense. Already reciprocal
  (trader_expert L625/635).
- **Delta ← Absorption (reciprocal):** a Delta specialist seeing its flow absorbed at a HELD level
  should down-weight that flow as unrewarded residue — HELD is exactly the reward-context Delta needs.
- **Large Trades ← Absorption (partial):** a block that gets BROKEN(swept) is a failed-defense signal
  the Large-Trades specialist would value; offer back, lighter than the forward direction.
- **Liquidity ← Absorption (reciprocal):** the heatmap/level-reaction specialist wants HELD/BROKEN to
  update a level's persistence verdict — the fusion already feeds `level_outcome` back.
- **Volume Profile ← Absorption (weak):** VP only marginally uses absorption to confirm a VA-edge
  rejection — offer back, low priority.
- **Macro/event → Absorption (one-directional):** context feed only; absorption has nothing the event
  layer needs.

**Source-quality note:** Academic backbone (Easley/López de Prado/O'Hara VPIN for the volume-context /
warmup rationale) is peer-reviewed. Desk sources (Bookmap incl. the CVD calibration piece, anomiq,
ATAS, Orderflows, Trader-Dale, justintrading, quantstrategy.io, Deepcharts, the auction-theory corpus)
are practitioner-grade and cross-consistent. The SpotGamma absorption/exhaustion page returned **HTTP 403**
and could NOT be independently fetched — its definitions overlap entirely with Bookmap/anomiq sources
that WERE retrieved in full, so no claim above rests on it alone. GC block-channel absence is documented
in the project record (blocks are not in the Rithmic GC MDP3 feed) — `block_flag` corroboration is the
large-trades tape proxy, not a true block channel.
