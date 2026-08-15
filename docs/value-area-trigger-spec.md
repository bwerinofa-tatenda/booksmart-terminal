# VALUE-AREA FADE TRIGGER — design spec

**Opened 2026-07-29.** Design spec for a new mechanical candidate source in
`src/booksmart/signals/construction.py`. Split out of `docs/signal-lab-research-sprint.md` (WP5-d)
because that document holds **research** and this is **build design**; WP5 is the evidence, this is
the proposal. ~~Nothing here is implemented.~~

⚠️ **Corrected 2026-08-15: step 1 IS implemented.** `_VALUE_EXCURSION_FADE` is at
`src/booksmart/signals/construction.py:46`, built at `:703` and `:709` and wired at `:899-900`. All
of Q1 to Q8 are closed. **What is genuinely open is everything downstream of the code**: the A1 to A7
acceptance criteria at `:241-247` are unmet and unmeasured, the §2.2 two-conditioner sweep has not
run, no value of k, m or the unit has been ruled in §7.4, and rollout steps 2 to 4 at `:266-272` are
what take it out of shadow. **All four block on the same thing**, and it is not code:
`AI_VALUE_REJECT_ENABLED` is unset on ES and NQ, so the fire data the criteria are written against
cannot accumulate. Two other documents wait on the same flag; see `docs/signal-lab-research-sprint.md`
R6.

**Reading rules are the sprint doc's.** Every claim is `MEASURED` (observed, with the method),
`READ` (established from source, file:line) or `UNVERIFIED` (reasoned, not checked). Design
proposals carry no marker and are proposals — several are deliberately left open in §6 for the
operator to rule on, and must not be closed by assumption.

---

## §0 — What this rests on, and what it does *not* claim

`MEASURED` (WP5-d) **Fading a value-area excursion beats going with it, on all three products.**
Paired comparison — identical firing times, opposite sides, so fire rate cancels exactly and the
fire-rate-matched-null objection cannot be raised: NQ 51.7 vs 48.3 (**+3.4**), ES 53.9 vs 45.7
(**+8.2**), GC 57.5 vs 42.5 (**+15.0**).

**Three things this is not, stated up front so the spec is not oversold:**

1. It is **not** a coverage result. `T3_value_fade` caught 7/18 NQ (null 7.4), 8/15 ES (null 9.8),
   6/17 GC (null 8.0) — at or *below* its null on all three. The trigger does not find the
   operator's marks. What survives is only the **directional** claim: *given* that you fire on this
   condition, the fade side is the right side more often than the break side.
2. `edge` is a weak measure by construction — forward favourable excursion > adverse excursion over
   4h, ignoring magnitude and stop placement. **~53% is not by itself a tradeable edge.**
3. It is **not** a fix for the missing signal volume on its own. It is a fix for volume floor (b) —
   WP5-a measured **0 candidates in 2,688 slots on all three products**, so the mechanical path can
   currently propose nothing whatsoever. This spec's first success criterion is that the menu stops
   being empty (§4 A5); edge comes after.

`MEASURED` (WP5-a, `READ` for the code path) **The reason the menu is empty is architectural, not a
threshold.** `_collect_candidates` (`construction.py:557`, called from `_build_construction_menu:1281`)
reads **two** ctx keys — `level_reaction` (→ `last_confirmation` / `tracked[*].last_scenario`) and
`absorption_at_levels` (`:637-686`). Every other surface in the context (the magnet catalogue, void
geometry, COB blocks, stop-hunt keys) is built and used **only** as furniture for stops and targets;
none of them can *start* a candidate. That is what this spec changes, and it is why the insertion
point in §3 does not depend on `level_reaction` at all.

**Correction, 2026-07-30 (council review).** This paragraph previously said "exactly one ctx key",
which contradicted §3.1's own insertion instruction ("after the existing `level_reaction` and
`absorption_at_levels` blocks"). The absorption path is real and is tier-free, but it is **also
dry, and measurably so**: `level_outcome` is `UNKNOWN` on 100% of stored rows (35 GC / 5 ES / 9 NQ),
so `construction.py:641` rejects every row at the first gate, and absorption rows appear in under
4% of slots at all. It is not an alternative to this spec — see sprint doc WP5-a link 1a.

---

## §1 — What it triggers on

**Condition (raw).** Price is trading outside the volume-area boundary; the proposal is the **fade
back toward value**.

| price relative to value | excursion | proposed side |
|---|---|---|
| `price > value_area_high` | above value | **SHORT** (fade down into value) |
| `price < value_area_low` | below value | **LONG** (fade up into value) |
| inside `[VAL, VAH]` | — | no candidate |

**Price source.** `_resolve_live_reference(ctx, params)` (`construction.py:434`) — already computed
in `_build_construction_menu:1265` and passed into `_collect_candidates` as `live_reference`, where
the current body does not use it. Use that value; do not re-derive a price, or the trigger and the
rest of the menu can disagree about where the market is.

**ctx fields, verified present.** `READ` `ctx["volume_profile"]` is populated at
`context_engine.py:114` from the VP tracker state (`indicators/volume_profile/tracker.py:240-259`),
and `_build_catalogue` (`construction.py:781-815`) already reads most of it:

| field | used for |
|---|---|
| `value_area_high` / `value_area_low` | the boundary — the trigger itself |
| `poc` | the fade's natural destination and the mandated story magnet (§3.2) |
| `poc_volume`, `poc_delta`, `total_volume`, `value_area_pct` | candidate conditioners / confidence scalar |
| `session_high`, `session_low` | excursion context; already catalogue magnets |
| `high_volume_nodes[]` | targets, and void-geometry peaks (`_void_geometry:1000`) |

**Present but observed null — must be presence-checked before being relied on.** `MEASURED`
`developing_value_area_low`, `developing_value_area_high`, `developing_poc` and
`developing_coverage_minutes` exist in the VP state dict and were **null in the sampled slot**. How
often they are populated across the window is **not measured**. If the design uses the developing
value area (see §6 Q6), it must **fail closed** — no candidate — on a null, never fall back to the
settled value area, or both the fire rate and the meaning of the trigger change silently.

---

## §2 — The central problem: fire rate

`MEASURED` **The raw condition fires in 36.8% (GC) – 42.7% (NQ) – 47.9% (ES) of slots.** At that
rate coverage is meaningless — a condition true in half of all slots will "catch" almost anything —
and it cannot clear a fire-rate-matched null, which is exactly what WP5-c measured.

**So the real work of this spec is conditioning, not triggering.** Target: cut the fire rate by
roughly an order of magnitude while preserving the paired fade margin from §0.

**Target band: 3–5% of slots per product.** At 3–5% of the 2,688 replayed slots that is ~80–135
proposals over ten days across the three products — roughly 5–8× the 17 signals actually emitted in
the same window, so it moves volume floor (b) materially even before any edge is established, while
staying at ~2–5 proposals per product per day rather than a firehose.

### §2.1 — Conditioning candidates

None of these is asserted to work. Each is listed with what would establish it.

| # | conditioner | source | how it is tested |
|---|---|---|---|
| **C1** | **Excursion depth** beyond the boundary — in ticks, and/or as a fraction of value-area width `(VAH − VAL)` | `volume_profile` + live reference | Sweep the threshold over a grid; at each point record (fire rate, coverage, null, edge) **and** the paired fade-vs-break margin. Depth qualifies only if the margin **holds or widens** as fire rate falls. If the margin decays under tightening, depth is not the conditioner. The width-fraction form is product-neutral; the tick form needs the same per-product p75 self-calibration WP5-c used. |
| **C2** | **Dwell time** outside value | consecutive slots with the condition true | Direction of the filter is **open**: does the edge live in a fresh poke (short dwell — fade the wick) or in an excursion that failed to gain acceptance (long dwell — fade exhaustion)? Bucket firings by dwell (1 slot / 2–3 / 4+) and report edge per bucket **before** choosing a sign. Note the harness resolves slots only (~10 min cadence); sub-slot dwell is not measurable from `context_payload`. |
| **C3** | **Delta divergence at the edge** — 5m/10m imbalance *opposing* the excursion | `ctx["delta"].timeframes[…]` → `imbalance`, `delta_rate` (`indicators/delta/tracker.py:386-398`) | Strongest prior of the seven, because it is WP5-d result 2 restated as a filter: 10m delta thrust was **negatively** predictive on all three products (43.9 / 45.5 / 46.9), so requiring delta to oppose the excursion is the same measured finding. Must be tested **paired** — same firing times, opposing-delta subset vs aligned-delta subset — so the null argument does not apply to it either. |
| **C4** | **`heatmap_regime` state** | `ctx["heatmap_regime"]` (`context_engine.py:125`; `regime` + `regime_confidence`, read at `prompt_builder.py:1478-1479`) | Hypothesis: a fade works in a rotational/balancing regime and fails in a trending one. Report edge conditioned on each label; require a stated minimum N per label before reading anything into a cell. |
| **C5** | **Boundary confluence** — does the VA boundary coincide (within `target_match_ticks × tick`) with a ranked A/B magnet or a verified COB block? | `heatmap_targets_ranked` via `_build_catalogue:749-779`; `ctx["cob_blocks"]` via `_cob_blocks:1323` | Split firings by confluence present/absent. **Check first:** WP5-a measured `heatmap_key_levels.tier = None` throughout (NQ 17,128 / ES 9,407 / GC 19,259 rows). Whether `heatmap_targets_ranked` carries usable tiers over the same window is **not measured**. If it does not, C5 is untestable on this data and that is the finding. |
| **C6** | **Session** | `ctx["session"]` (`context_engine.py:200`; ASIA / SYDNEY / LONDON / NEW_YORK, `killzones/scheduler.py:152`) | Edge by session. Treat as a **screening** variable only on this sample: 10 days × 4 sessions × 3 products divides a few hundred firings very thin, and a per-session filter adopted on this N would be fitted. |
| **C7** | **Distance from POC** | `volume_profile.poc` + live reference | Same sweep protocol as C1. Directly determines whether `_mandatory_story_magnet`'s VP_EDGE branch (`construction.py:943-955`) will mandate the POC as a target, since that branch requires the POC to clear `min_t1_ticks`. |

### §2.2 — Combination discipline

Combining conditioners is where fire rate gets bought back cheaply and where overfitting starts.
`MEASURED` The warning is in WP5-c's `T5_T1andT4` row: at 2.0–2.6% fire rate its edge swung
38.1% / 47.4% / 58.3% across the three products — the fire rate looks right and the result is noise.

Therefore: **at most two conditioners in the first shadow build**, chosen from single-variable
results, with thresholds re-derived per product from that product's own distribution (the p75
self-calibration method), never hand-picked. Which two is **§6 Q7** and is not decidable before the
sweep runs.

---

## §3 — How it plugs in

### §3.1 — Insertion point

A new private helper — `_collect_value_edge_candidates(...)` — called from `_collect_candidates`
(`construction.py:557`) after the existing `level_reaction` and `absorption_at_levels` blocks,
appending to the same `out` list and sharing the same `seen` dedupe set.

Why there: `_collect_candidates` is the only place a `MachineRecipeCandidate` is constructed;
`_build_construction_menu` already resolves `live_reference` (1265) and builds the `catalogue` (1269)
before calling it; and the module's purity contract (module docstring, lines 20-26 — no
orchestrator/main/config imports, no I/O, no DB, no clock reads, no caller-dict mutation) is
satisfied by a source that reads `ctx["volume_profile"]` and nothing else.

**Threading note.** `_collect_candidates` does **not** receive `peaks` / `lvns` / `stop_hunt_keys` /
`cob_blocks` — those are computed in `_build_construction_menu:1266-1268` and attached to the menu
afterwards. A conditioner needing COB confluence (C5) or void geometry must either have them threaded
into `_collect_candidates` (changes a signature the tests call) or recompute them from ctx via
`_void_geometry` (1000) / `_cob_blocks` (1323) (cheap, pure, duplicated work). Pick one deliberately.

### §3.2 — `MachineRecipeCandidate` fields the new source must populate

Definition at `construction.py:230-264`; `_finalize_candidate` (695-728) fills several for free.

| field | value | note |
|---|---|---|
| `recipe_id` | `RECIPE_VP_EDGE` (recommended — §3.3) | |
| `scenario` | a **new** literal, e.g. `"VALUE_EXCURSION_FADE"` | Must **not** reuse `VALUE_REJECT_CONFIRMED`. `scenario` is the only per-origin discriminator that reaches telemetry: `ConstructionAssessment.to_json()` (325-350) serialises `selected_scenario` and does **not** serialise `origin`. |
| `direction` | `SHORT` above VAH, `LONG` below VAL | Set **directly**. Do not route through `_direction_from_role` (511) — it understands only `support` / `resistance` and returns `None` otherwise, which silently drops the candidate. |
| `anchor_price` | **open — §6 Q1** | Drives `_select_recipe`'s grid-reach and topology checks (1496-1529). This is the single most consequential open field. |
| `timestamp` | **open — §6 Q2** | |
| `age_seconds` | `_parse_age_seconds(ts, now)` (377); must satisfy `_fresh` (395): `−future_skew_s ≤ age ≤ event_freshness_s`, i.e. `−5s … 660s` (158-159) | |
| `confidence` | a scalar the conditioners produce (e.g. normalized excursion depth) | **Not a constant.** A constant makes the confidence column dead weight in shadow telemetry, which is the one thing shadow is for. |
| `role` | `""` | Unused once `direction` is set directly. |
| `tier` | `None` | Deliberate — see §4 A6. |
| `source_tags` | `("val",)` for a LONG, `("vah",)` for a SHORT | **Load-bearing.** `_story_label` (483) maps these through `_VALUE_EDGE_TAGS` (67) to `story_label="VALUE_EDGE"`, which is what makes `_mandatory_story_magnet` treat the POC correctly. |
| `break_extreme_price` | `None` | S3-only field. |
| `stop_reference` | the **excursion extreme** beyond the boundary | So `required_stop` lands beyond the poke, not beyond the boundary. |
| `required_stop` | `_away(direction, stop_reference, stop_buffer_ticks, tick)` | Computed by `_finalize_candidate:702-705`; do not compute by hand. **STANDS FOR v1.** §7.2 proposes `max(structure, k×ATR)` instead, but that proposal is now doubly unbuilt: **§7.4 ruled no k** (1 survivor of 180 vs 2.81 expected by chance), and even with a k it is **blocked on §6 Q8** — `_finalize_candidate` computes bare structure + a fixed tick buffer, **no ATR exists in its inputs** (`ConstructionParams` carries tick/grid/min-t1/front-run/block-size only), and §3.1's purity contract (no I/O, no DB) forecloses computing a lookback ATR inside the module. Note what this means: v1 ships the structure-based stop **that WP6 measured as the loss mechanism**. That is a deliberate hold, not an endorsement — the replacement is not yet supported by evidence, and shipping an unsupported number into the enforce product is the worse of the two errors. |
| `story_label` | `"VALUE_EDGE"`, **derived** | Let `_story_label` derive it so the ranked-row fallback (490-508) still applies. |
| `priority` | from `_RECIPE_PRIORITY` | **Landmine.** `_finalize_candidate:723` is a bare `_RECIPE_PRIORITY[recipe_id]` lookup. A recipe id absent from that dict (53-60) raises `KeyError`, which the totality guard at `build_construction_menu:1253-1257` swallows into `MENU_DATA_UNAVAILABLE` plus a **DEBUG-level** log — i.e. it fails silently into exactly the empty-menu symptom this spec exists to remove. |
| `origin` | `"volume_profile"` | New literal; existing values are `last_confirmation` / `tracked` / `absorption`. |
| `target_suggestions` | `_menu_suggestions` (973) | **STANDS FOR v1.** §7.2 proposes t1 = nearest magnet at ≥ m×ATR in place of `_menu_suggestions`' nearest-magnet behaviour; same two blockers as `required_stop` — **§7.4 ruled no m**, and the vol unit is not available on this code path (§6 Q8). |
| `data_unavailable` | `False` | The `True` path is S3-specific (§1.5 of the construction plan). |

**Stops and targets need no new machinery** — every surface already exists and is currently unused
as a trigger, which is WP5-a link 1 restated:

* **Targets** — `_build_catalogue` (744): ranked heatmap rows (749-779), VP structure magnets
  (781-815: POC, VAH/VAL, developing, session high/low, HVNs, prior-day, naked POCs) and fresh
  options walls (817-825). `_usable_magnets` (876) direction-filters strictly beyond entry and
  dedupes within a tick; `_menu_suggestions` (973) takes the nearest five and forces the mandatory
  story magnet into slot five.
* **Stop geometry** — `_void_geometry` (1000) peaks/LVNs feed H7 (`_assess_void`, 1033);
  `_stop_hunt_keys` (1310) and `_cob_blocks` (1323) feed H8 (`_assess_stop_hunt`, 1082).

`UNVERIFIED` **Interaction worth measuring, not assuming:** `_assess_t1` (1547-1555) fails
`H10_T1_TOO_NEAR` when the first target is nearer than `min_t1_ticks` (GC 30 / ES 10 / NQ 75 ticks —
`LOCKED_PRODUCT_PARAMS`, 77-120). A shallow excursion's first target — the boundary itself — sits
inside that floor. So the H10 floor may already be supplying a large part of the fire-rate reduction
that C1 is meant to supply, and the two would be double-counted. Measure H10's standalone effect on
the firing set before tuning a depth threshold on top of it.

### §3.3 — Widen `VP_EDGE`, or add a sibling recipe? — recommendation

**First, the finding that reframes the question.** `READ` `_reaction_recipe`'s `VP_EDGE` branch
(549-553 — `VALUE_REJECT_CONFIRMED` scenario, a `vah`/`val` source tag, `conf ≥ 0.60`) is **not**
what blocks it. That branch is reachable only from `_add_reaction` (569), which is driven by
`level_reaction` scenarios — and `MEASURED` (WP5-a) the `VALUE_REJECT_CONFIRMED` scenario occurred
**zero** times in the window. Widening the qualifier changes nothing, because the qualifier is not
the binding constraint; the scenario's absence is.

`READ` **A strong candidate explanation for that absence, not measured live:**
`VALUE_REJECT_CONFIRMED` is producible only where `_is_value_level` is true, and that is
`self._value_reject_enabled and self._level_has_value_tag(lvl)` (`level_reaction.py:345-352`).
`value_reject_enabled` defaults **False** (`config.py:338`, env `AI_VALUE_REJECT_ENABLED`). When
emitted at all it carries `confidence=0.6` exactly (`level_reaction.py:609-616`) — precisely on the
`≥ 0.60` bar. **Probe before designing around it** — prints one boolean, touches no key, opens no env
file, run on each container:

```powershell
docker exec booksmart-booksmart-1 python -c "from booksmart.config import load_ai_config as f; print('value_reject_enabled=', f().value_reject_enabled)"
```

**Recommendation: reuse the `RECIPE_VP_EDGE` id on a new, independent candidate source, with a new
`scenario` literal.** Reasons:

1. `_RECIPE_PRIORITY` (53-60) already ranks it at 3 and `_REVERSAL_RECIPES` (64) already contains it —
   no edits to two frozen vocabulary structures other recipes read.
2. `_mandatory_story_magnet`'s VP_EDGE branch (943-955) already mandates the first in-path POC that
   clears `min_t1_ticks` as a target. That is exactly the target discipline a fade back into value
   wants, and it was written for this recipe. A sibling id would fall through to `return None` at
   964 and mandate nothing — a **silent** loss of target discipline rather than an obvious error.
3. The telemetry cost is containable: `scenario` and `origin` both distinguish the two sources on the
   candidate, and `scenario` reaches `to_json()` as `selected_scenario`.

**Against, honestly:** `selected_recipe_id` alone stops identifying the source, so any reader grouping
on it conflates the two. `READ` `emission.py` contains **no** reference to any recipe id (only two
comment mentions of `RECIPE_LADDER`, at 281 and 372), so nothing in the decision path is affected
today — but a dashboard or query keyed on `selected_recipe_id` would be.

If the operator prefers unambiguous telemetry over reuse, the sibling is small and mechanical: add
the id to `_RECIPE_PRIORITY` **and** `_REVERSAL_RECIPES`, and add a branch to
`_mandatory_story_magnet` mirroring 943-955. **§6 Q3.**

---

## §4 — Acceptance criteria before it may leave shadow

| # | bar |
|---|---|
| **A5** | **Menu non-emptiness first.** Candidate count > 0 in a material fraction of slots, with `MENU_OK`, on **all three** products. WP5-a's 0/2,688 is the baseline, so this is a floor no one can argue about — and until it is met nothing else in this table is measurable. |
| **A1** | **Beats its fire-rate-matched null on all three products, not one.** Same construction as WP5-c: identical firing times, sides shuffled, ≥20 draws. Margin required: coverage ≥ null + **1.5×** the across-draw standard deviation of the null, **per product**, and strictly positive on all three. The null's sd was **not measured** in the WP5-c run (only the means are recorded), so it must be captured on the re-run. |
| **A2** | **Fire rate ≤ 5% of slots per product**, target band 3–5%, down from the raw 36.8–47.9%. |
| **A3** | **The paired fade-vs-break margin survives the conditioning.** Re-run the paired comparison on the *conditioned* firing set: still positive on all three, and not materially below the unconditioned +3.4 / +8.2 / +15.0. A conditioner that lifts coverage while eroding the paired margin has selected slots, not edge. |
| **A4** | **Re-run through the same machine-local replay harness** (`replay_marks.py` / `drive.py` / `window.py` / `expect.py`), inside each product's own container, against the same `signal_attempts.context_payload` window — **and** reported against marks collected after this spec was written, because the 50 in hand have now informed the design. |
| **A6** | **No tier gate on the new path.** The candidate carries `tier=None` by design. If a tier condition is proposed, WP5-a applies directly and must be answered first: `heatmap_key_levels.tier` was `None` throughout the window; all 141 confirmations were tier **B**; tier A, where it exists, never coincided with a confirmation; and **ES produced zero tier-A tracked levels in ten days**, so any tier gate is an automatic ES blackout. |
| **A7** | Passing A1–A6 buys **shadow-to-enforce candidacy, not a live trade** — `edge` is weak by construction (§0). Enforce additionally requires the §3.5 checkpoint that `profiles.py:217-224` already blocks on. |

---

## §5 — Rollout

**Shadow first, on the staging that already exists.** `READ` `features.archetype_construction`
accepts `legacy` / `shadow` / `enforce` (`profiles.py:76`); `enforce` is hard-rejected at profile
load pre-checkpoint (`profiles.py:217-224`) and may never outrank `features.emission_decision`
(`profiles.py:226-230`). All three products already sit on `shadow`, so no new switch is needed — the
staging is enforced by config validation.

**State plainly what makes this different from the shadow that is already running.** Today shadow
diffs the LLM against an **always-empty** menu (WP5-a). The `construction.divergence` line
(`orchestrator.py:1760-1776`) can therefore only ever report `cf_reason=H5_NO_RECIPE` — which is
exactly what ES's two logged instances say. **Shadow becomes informative the moment the menu is
non-empty, and not before.** A5 is the gate that switches the existing shadow apparatus on; every
H5–H11 statistic gathered before that point is a statistic about nothing.

Order:

1. Land the source with the **raw condition only**, in shadow. Measure live fire rate and menu
   non-emptiness. This alone validates the plumbing against WP5-a and satisfies A5.
2. Add the ≤2 conditioners chosen by the offline sweep (§2.2).
3. Re-run the harness (A4).
4. Take A1–A6 to the operator.

**Deploy note.** This is **code**, so it needs a deploy — not a container restart. See the standing
operational fact at the top of `docs/signal-lab-research-sprint.md`.

---

## §6 — Open questions (operator rules; do not close by assumption)

| # | question | why it cannot be settled here |
|---|---|---|
| **Q1** | **~~What is `anchor_price`?~~ CLOSED — RULED 2026-07-30: the excursion extreme** (poke low for a LONG, poke high for a SHORT). | `READ` `_select_recipe` (1483) filters `\|entry − anchor\| ≤ entry_anchor_max_ticks × tick` (GC 20 / ES 16 / NQ 60) and then applies a topology rule (1524-1529): LONG needs `entry ≥ anchor − 1 tick`, SHORT needs `entry ≤ anchor + 1 tick`. A fade sits on the far side of the boundary from its target, so **anchor = the VA boundary fails `H5_ENTRY_TOPOLOGY` for any excursion deeper than one tick** — that anchor cannot work without changing the topology rule. **anchor = the excursion extreme** (the low of the poke for a LONG) satisfies it naturally and matches the module's reversal semantics. That is the recommendation, but it redefines "anchor" for this recipe relative to VP_EDGE's original reading, and the topology rule is live emission-path logic. |
| **Q2** | **~~What timestamp, and what does freshness mean for a state?~~ CLOSED — RULED 2026-07-30: (b), onset-as-event.** | `_fresh` (395) requires `−5s ≤ age ≤ 660s`, but a value-area excursion is a **state**, not an event. Options: (a) the VP snapshot's own timestamp — **not verified** to exist in the payload; (b) the first slot at which the excursion condition became true — turns state into an event and makes C2 dwell fall out for free; (c) `now`, which makes `_fresh` vacuous for this source. (c) is the tempting one and the worst — it removes the only staleness guard on the path. **(b) is the recommendation.** RULING NOTE: (b) is ruled as *semantics*; §3.2's `timestamp` row names no *mechanism*, and under §3.1's purity contract the onset cannot be computed inside the module — the build sheet carries the recommended mechanism (producer-side onset stamp on ctx, the ruled Q8(b) pattern; **fail closed — no candidate — when absent**, which also covers pre-deploy replay slots) as its **D1**, ratified by approving the sheet. |
| **Q3** | **~~Reuse `RECIPE_VP_EDGE`, or add a sibling id?~~ CLOSED — RULED 2026-07-30: reuse**, as a package with Q4 (origin is the discriminator that makes reuse telemetry-safe). Side-benefit: reuse dodges §3.2's `_RECIPE_PRIORITY` KeyError landmine outright. | §3.3 recommends reuse and states the telemetry cost. The alternative is small and mechanical; the trade is target discipline (943-955) against unambiguous grouping on `selected_recipe_id`. |
| **Q4** | **~~Should `origin` be serialized into `ConstructionAssessment.to_json()` (325-350)?~~ CLOSED — RULED 2026-07-30: yes** (additive key; consumers must tolerate absence on historical rows). | It is the clean per-source discriminator and is currently not published. One line — but it changes a serialized shape that shadow telemetry and any downstream consumer read. |
| **Q5** | **~~Is `AI_VALUE_REJECT_ENABLED` on in production?~~ CLOSED — measured OFF, 2026-07-30.** | `MEASURED` `docker inspect` (env names redacted) shows the variable set in **zero** of the three product containers, so `value_reject_enabled` falls to its dataclass default `False` (`config.py:338`), and it is genuinely wired (`main.py:1937`, `:2606`, `:2755`). `VALUE_REJECT_CONFIRMED` is therefore **unproducible in production today** — this fully explains WP5-a link 4, and it means the tier-free recipe on the only volume-carrying candidate input is dark for want of one env var (the two `absorption_at_levels` recipes are also tier-free but that input is itself dry — §0 correction). What remains open is only the *ruling*: enable it on the observe products (ES/NQ) to see whether the scenario confirms at ≥0.60 at all, or go straight to this spec's new source. The two are not exclusive. |
| **Q6** | **~~Settled value area, or developing?~~ CLOSED — RULED 2026-07-30: settled for v1**; the developing-field population-rate measurement rides along in the conditioner sweep, and the ruling is revisited with that data. Fail closed on nulls regardless. | The developing VA arguably tracks the right boundary for an intraday fade, but `developing_value_area_low/high`, `developing_poc` and `developing_coverage_minutes` were **observed null in the sampled slot**, and their population rate across the window is **not measured**. That measurement should precede the ruling. If developing is chosen, the design must fail closed on nulls (§1). |
| **Q7** | **~~Which two conditioners?~~ CLOSED — RULED 2026-07-30 as a *rule*, not a pick**: top ≤2 from the single-variable offline sweep, thresholds self-calibrated per product (p75 method), subject to A3 (the paired margin must survive conditioning). Nobody — operator included — picks by intuition. | Seven candidates in §2.1; the first shadow build carries at most two, chosen from the single-variable sweep. Not decidable before the sweep runs — recorded so nobody picks by intuition. |
| **Q8** | **~~Where does production get the vol unit?~~ CLOSED — RULED 2026-07-30: (b), publish an ATR onto ctx from the component that owns bars.** ~~`BLOCKS §7.`~~ No longer blocking: §7.4 ruled no cell, §3.2's stop/target rows STAND for v1, so the producer activates with sprint R9(b) (its own build sheet), not this build — and that build must subsume `51ce0ab`'s `_fill_mechanical_trade_plan` placeholder (`orchestrator.py:3697`) rather than add a second ATR source of truth. | Raised by the council review 2026-07-30, and it blocks the entire placement recommendation from being buildable. §7 mandates `stop = max(structure, k×ATR)` and `t1 = nearest magnet ≥ m×ATR`, but **ATR does not exist anywhere on this code path**: `_finalize_candidate:702-705` computes bare structure + a fixed tick buffer, `ConstructionParams` carries no vol field, and the module's purity contract (no I/O, no DB — §3.1) forbids computing a 4h-lookback ATR in place. The replay computed ATR from `minute_bars` *outside* the module, which production cannot do here. Options, none free: (a) add a vol field to `ConstructionParams` and plumb it from whoever builds the params (one new dependency, and the builder must have bar history); (b) publish an ATR onto `ctx` from the component that already owns bars, and read it like any other ctx surface (most consistent with the module's design, needs a producer-side change); (c) approximate the unit from a surface already on `ctx` (e.g. a regime/vol classifier output) and accept that it is not the quantity the grid measured. **A builder must not pick silently** — until this is ruled, §3.2's stop/target rows are un-implementable as amended, and a build that follows them un-amended ships the WP6 pathology the amendment exists to remove. |

---

## §7 — Addendum 2026-07-30: the placement grid changes §3.2's stop/target sourcing

Written after the vol-placement grid run (sprint doc WP6, where the full tables live). Three results
bear directly on this spec and did not exist when §1–§6 were written.

**1. The fade + vol-placement combination showed a positive margin against its null on all three
products — the first thing in either replay to do so.** (Not "beat its null": margins here carry no
dispersion, the ~24× window overlap puts effective n in the tens, and ES/NQ are near-duplicate
tapes — so this is a consistent positive sign at ~1σ, and A1's null+1.5σ bar is the actual test.)
`MEASURED` Stop = k×ATR / target = m×ATR on the raw fade firing set
(n = 472 / 325 / 430), scored in R against an exact both-sides null (same slots, both directions
averaged — fire rate cancels by construction). Margin over null at the robust cells: k2m4
**+0.18 / +0.16 / +0.15** (ES/GC/NQ), k4m4 **+0.14 / +0.17 / +0.12**. The margin is positive in
every m ≥ 2 column on all three products, and monotone in m along the k ≤ 2 rows (flat within
rounding at k = 4, m ≥ 4 — the earlier "monotone everywhere" was too strong). ATR here is
the mean 1-minute high−low over the prior 4h.

**2. This weakens §3.2's reliance on catalogue magnets for placement — as a direction, not as a
buildable rule.** §3.2 sources `target_suggestions` from the existing magnet catalogue. The grid says
the *distance* (in vol units) carries the edge; whether the catalogue's nearest magnet respects that
distance is unmeasured. The proposed form is **vol distance is the constraint, magnets refine within
it** — t1 = nearest catalogue magnet at ≥ m×ATR rather than nearest magnet outright, and
stop = `max(structure, k×ATR)` rather than bare structure. Two things block it from being written
into §3.2 today: **no k or m survived §7.4**, and **the grid never measured this floored form** — it
measured exact barriers at ± k×ATR (see §7.4's last bullet). So this paragraph records a design
preference to be tested by the A-series, and **§3.2's stop/target sourcing stands unchanged for
v1.** The §0.5 rule (no stop for a `data_unavailable` candidate) is untouched either way.

**3. Do not take the k1m8 corner.** Its raw expectancy is highest (+0.47 to +0.62) but its null is
also strongly positive (+0.20 to +0.28) — a tight-stop/far-target lottery pays on random sides in a
volatile tape. The honest metric is margin over null, and it prefers k∈{2,4}, m=4. Any future
re-tuning that reports raw expectancy without the null re-commits WP5-c's error.

**4. The unit-timeframe sweep (2026-07-30) sets NO cell — it retires the question to a study.**
`MEASURED` — full tables and method in sprint doc WP6-b, including the two corrections this
paragraph has been through. The unit timeframe was swept (ATR over rolling 1/5/10/15/30/60-min
windows, same lookback, identical event set, 8h horizon, mark-to-market scoring of unresolved
trades). Verdict for this spec:

- **No k, m or unit is ruled. `§3.2 keeps its existing structure-based stop for v1.`** With the
  full-horizon guard applied (`mtm2.py`; the first MTM run scored truncated horizons as full ones)
  exactly **1 cell of 180** is raw-positive in both halves on all three products, against **180/2⁶
  ≈ 2.81 expected by chance**. The screen therefore selected *fewer* survivors than chance predicts
  and establishes nothing. Two earlier versions of this bullet — "1m k3m6 is the only survivor" and
  then "1m and 5m both survive" — were both artifacts and are retracted; result 2's provisional m=4
  is **not** superseded by a better number, it is simply also unsupported.
- **What the corrected grid shows is a period effect.** H2 is positive in 3/3 products on 13 of 14
  shortlist cells; H1 is positive in only 1/3 at every unit ≥10m. The shortlist cells are not
  independent tests — they are one H2 drift measurement divided by 14 stop sizes — so their
  agreement is not corroboration, and the lone survivor is the finest unit *mechanically* (only a
  fast-resolving cell can be positive in both halves when the coarse ones are H1-negative).
- **Consequence for the build:** the **regime-conditioned study is now a precondition** for
  code-owned placement across the whole ≥5m range, not a follow-on for ≥15m. Sprint R9 carries the
  operator's options; the recommendation there is to ship an explicitly *exploratory* default on the
  two `observe`/`shadow` products only and let forward data adjudicate. **Nothing goes into GC, and
  no number from this grid goes into doctrine.**
- **Four findings that guard future re-tuning:** (i) margin-over-null alone is gameable — the
  0.5–1×ATR(1m) corner resolves in ≤1–4 min as a ~90%-instant-loss lottery and still posts fat
  margins, so cell eligibility requires the median hold to clear the intended holding band; (ii)
  margin and raw R diverge at coarse cells (a cell can beat its null and lose money — ES 15m k2m8:
  +0.26 margin, −0.24R raw); MTM-at-horizon is the standard, **and it requires an explicit
  full-horizon guard with truncated events censored and counted** — without it 3.7–5.4% of events
  carried partial horizons, all in H2, which was enough to flip three NQ H1 signs at these margins;
  (iii) every coarse-unit cell's edge is second-half-only; (iv) **a both-halves sign screen must be
  reported against its chance-survivor expectation** before any cell is called a survivor.
- `UNVERIFIED — the grid does not test what §7.2 prescribes.` The replay placed **exact** barriers
  at entry ± k×ATR and ± m×ATR. §7.2 prescribes something different: `stop = max(structure, k×ATR)`
  and `t1 = nearest catalogue magnet at ≥ m×ATR`. Both are *floors*, so realised stops and targets
  would sit at or beyond the measured levels by an unmeasured amount that varies with whatever
  structure and magnets happen to be nearby. Even if a cell had survived, it would not have
  validated the §7.2 policy. Measuring the floored policy requires replaying with the catalogue in
  the loop (an A-series item), and until then §7.2's form is a design preference, not a result.

**Caveats, unchanged in kind from §0:** overlapping 4h windows (slots every ~10 min) mean n is not
independent trades; no transaction costs are modelled; the conservative ambiguous-bar=LOSS rule
penalises small k, which makes the tight-stop columns' survival more, not less, believable.
OPEN-exclusion flattering high-m cells is no longer a caveat but a measured artifact — §7.4's
guard-findings (ii) — and MTM scoring retires it. The A-series acceptance criteria absorb this
addendum as follows: the A4 re-run must score **placement cells, not just coverage**, under MTM with
the median-hold guard **and the full-horizon guard**, report each sign screen against its
chance-survivor expectation, and score the **floored** `max(structure, k×ATR)` policy rather than
exact barriers if §7.2 is ever to be adopted; A3's paired-margin check applies to the conditioned
*and* placed firing set.
