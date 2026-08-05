# VALUE-AREA FADE TRIGGER — build sheet (sprint 1: spec §5 step 1 only)

**Cut 2026-07-30**, after the operator took all open rulings wholesale (sprint doc L12).
**Design authority: `docs/value-area-trigger-spec.md` — this sheet adds sequencing, verification
and one design closure (D1); it restates no design.** Two laws, inherited from the fxdesk pattern:

1. **The spec is the sole design authority.** Where this sheet and the spec disagree, the spec wins
   and the disagreement is a bug in this sheet — say so, don't improvise.
2. **Stop on gap.** Anything the spec leaves unspecified that the build needs is surfaced, not
   closed by assumption. One known gap is pre-closed here as D1; a second one found mid-build stops
   the build.

**Scope.** Land the value-area fade candidate source with the **raw condition only** (spec §1), in
shadow, on all three products, and measure A5. That is all.

**OUT of scope** (each has an owner or a queue position — see "Next sheets"):
conditioners (§2, sheet S2, after the offline sweep); any stop/target change — §3.2's
`required_stop` / `target_suggestions` **STAND** as structure-based for v1 (R9/Q8 rulings);
exploratory placement (R9(b), sheet S3); doctrine/tick-cap edits (R8, sheet S4); anything on GC
beyond the shadow row it already gets; all veto work (R7 held); anything in
`orchestrator.py`/`config.py` (owned by the `51ce0ab` mechanization sprint — see cross-session
guard).

---

## Rulings binding this build (2026-07-30, recorded in spec §6 and sprint L12)

| ruling | binding effect here |
|---|---|
| Q1 | `anchor_price` **and** `stop_reference` = the excursion extreme (poke low for LONG, poke high for SHORT) |
| Q2 (b) | candidate `timestamp` = excursion **onset**, not `now` — mechanism is D1 below |
| Q3 + Q4 | reuse `RECIPE_VP_EDGE`; serialize `origin` into `ConstructionAssessment.to_json()` (additive key) |
| Q6 | **settled** VA fields only; fail closed (no candidate) on any null |
| Q7 | no conditioners in this build; selection rule lives with sheet S2 |
| A6 | `tier=None`, no tier gate on this path |
| R9/Q8 | no ATR, no placement change, nothing into GC or doctrine from this build |

Field-by-field contract: **spec §3.2 verbatim** — including the named landmines (direction set
directly, never via `_direction_from_role`; new scenario literal `"VALUE_EXCURSION_FADE"`, never
`VALUE_REJECT_CONFIRMED`; `source_tags` `("val",)`/`("vah",)`; `confidence` a scalar, for v1 the
spec's own example: excursion depth as a fraction of VA width, clamped [0,1] — not a constant).

---

## D1 — the one design closure this sheet adds (ratified by the operator approving this sheet)

**Gap:** Q2 is ruled as semantics ("first slot at which the excursion condition became true") but
§3.2's `timestamp` row names no mechanism, `ctx["volume_profile"]` carries no onset field, and
§3.1's purity contract forbids computing one inside the module.

**Closure:** a **producer-side onset stamp**, the same pattern the operator ratified for Q8(b):
`context_engine` — which already owns the VP dict it publishes at `context_engine.py:114` and is
already stateful — tracks, per product, when the live price crossed outside `[VAL, VAH]` and writes
`excursion_started_at` (ISO ts) into the published `volume_profile` dict. Set on crossing out,
carried while outside, cleared on re-entry. The construction source reads it as `timestamp`; age
via `_parse_age_seconds` must satisfy `_fresh` (−5s…660s), so **candidates propose only within
~11 min of onset**.

- **Fail closed:** field absent or null → no candidate. This also covers every pre-deploy
  historical slot in replay, and any producer gap, with no special-casing.
- **Restart/null semantics (pre-closed 2026-08-03, autonomous):** onset state is in-memory,
  per product. On startup with no prior state and price already outside → stamp at first
  observation (the alternative starves the trigger for hours after every restart; worst case is
  one ≤11-min stale-freshness window, in shadow). VAH/VAL null → publish `None` and mark state
  unknown (Q6-consistent). A settled-VA move that flips price from inside to outside without
  price movement IS an onset — the condition became true. The key is **always present** in the
  dict (`None` when no active excursion), so the purity pin is simply "dict minus the key is
  byte-identical".
- **Additive only:** the producer change may add the key and touch nothing else in the dict. A test
  pins that every pre-existing `volume_profile` field is byte-identical with the change in place.
- **Parity check (REVIEW ITEM, stop-on-gap):** the onset must be computed against the **same price
  the construction module reads** (`_resolve_live_reference`, `construction.py:434`). If
  `context_engine`'s live price at the publish site is a different quantity, the trigger and its
  freshness can disagree about where the market is — verify parity before implementing; if they
  differ, STOP and surface it (do not pick a side silently).
- **Parity RESULT + D1 AMENDMENT (2026-08-03, ruled autonomously, recorded not silent):** the
  check ran (Opus xhigh, read-only) and FAILED at the named site — at `:114` the ctx holds only
  `delta` (`:103`); `large_trades` (`:117`) and `heatmap_key_levels` (`:122`) publish *after* the
  VP dict, so a producer literally at `:114` sees 1 of `_resolve_live_reference`'s 3 legs.
  **Ruling: prescription P2** — the producer runs AFTER the heatmap block (`:126-128`) and BEFORE
  `_compute_freshness_meta` (`:210`), and **mutates** `context["volume_profile"]["excursion_started_at"]`;
  the `:113-114` publish block is NOT moved (moving it would reorder the persisted
  `context_payload` JSON keys — not additive). Price = exact 2-leg replica of construction legs
  1–2 (`_as_float` semantics + `> 0`: `delta.last_price`, then `large_trades.last_seen_trade_price`),
  read from the frozen ctx dict — never re-call trackers (`await`s interleave;
  `large_trades.get_state` mutates). **Known, accepted divergence:** leg 3 (heatmap
  reconstruction) is `params.tick`-dependent and unobtainable in-file — full parity (P1) needs
  `ConstructionParams` plumbed through `main.py`, a third file, this sheet's own STOP condition —
  **P1 DEFERRED**; revisit only if A5 shows material loss. The divergence is one-sided
  conservative: in dark-tick windows (real on ES/NQ soak, ~68–74% uptime) the producer
  withholds/freezes the stamp → missed or earlier-expiring candidates, never fresher-than-true
  ones. A5's origin split measures the cost. *Correction (2026-08-03, measured in the phase-A
  review): "never fresher-than-true" is REFUTED — the divergence is two-sided. The ruled
  restart/null semantics ("stamp at first observation") mean a dark-tape recovery or a
  VA-null→restore cycle re-stamps an old excursion as fresh; on ES/NQ the fresher-than-true side
  is the common one. Faithful to the rulings, not a code defect — but A5 onset ages must be read
  knowing it.*
- **Price-unknown branch (the second gap, surfaced by the check — D1's semantics had no branch
  for it):** both legs unusable + settled VA valid → **CARRY** state unchanged (never stamp,
  never clear, publish the carried value) — producer-None means "construction may still hold a
  leg-3 price", not "no price". Distinct from VA-null (→ publish `None`, state unknown, per the
  restart bullet). State keyed by `build_context`'s `instrument` argument. The stamp is an ISO
  **str** — `_parse_age_seconds` (`construction.py:377-380`) rejects non-str → silent zero
  candidates in-process while replay looks fine.
- **Side-aware onset (D1 AMENDMENT 2026-08-03, review-forced, applied under sheet law 1 — the
  spec wins):** D1's original "set on crossing out, carried while outside, cleared on re-entry"
  was side-blind, and the spec overrules it: §1's condition table is per side (`price > VAH` ⇒
  SHORT, `price < VAL` ⇒ LONG) and Q2(b) defines `timestamp` as the first slot **that condition**
  became true. Measured on the side-blind build (real `build_context`, 10-min sampling): inside
  12:10 → above VAH 12:20 (stamp 12:20) → below VAL 12:30 still published 12:20, so the LONG
  onset read 900s > 660s ⇒ `_fresh` False ⇒ the entire opposite-side candidate class silently
  dark — the exact empty-menu symptom this sprint exists to remove. Ruling: state is
  `(side, stamp)`, side ∈ {"above","below"}; re-stamp when the observed side differs; publish
  only the stamp (ctx value stays ISO str | None). "Carried while outside" means carried while
  outside **on the same side**; a VAH→VAL flip with no observed inside sample IS a new onset.
  Consequence: each flip legitimately refreshes the 660s clock, and flips are cheapest across
  the razor-thin post-`reset_session` VA (~2 bins from one seeded bar) — read A5's origin split
  with that in mind.
- **Clock-skew note (accepted, unmeasured):** the stamp uses ctx-build `now` (`:95`); freshness
  is judged against a second clock read at `orchestrator.py:2089` after the intervening `await`s
  — the gap spends part of the 660s budget; small under `mech`.
- **Honest expectation:** onset-freshness will cut the raw 36.8–47.9% fire rate by an **unmeasured**
  amount. Do not promise §2's 3–5% band from this build — that is sheet S2's job. The offline sweep
  can measure the onset effect from stored slot *sequences* (consecutive-slot condition), so S2 is
  not blocked on forward data.

---

## Phase 0 — preflight (no code)

- **P0.1 — R6 flip** (ops, **operator-timed**). Add `AI_VALUE_REJECT_ENABLED=true` to the ES
  and NQ service environments — via the compose `environment:` blocks, **never by opening
  `.env.prod`** (project law). Then:
  `docker compose up -d --force-recreate booksmart-es booksmart-nq`
  (a plain restart is a silent no-op — container env is fixed at creation), then verify:
  `docker inspect <c> --format '{{range .Config.Env}}{{println .}}{{end}}' | sed 's/=.*/=<redacted>/' | grep AI_VALUE_REJECT`.
  Verified 2026-07-30: the producer chain is mechanical end-to-end (`config.py:346` →
  `level_reaction.py:609` → `trigger.py:42`), so this works under the no-LLM regime. GC untouched.
  Attribution vs the new source is clean by construction: R6 revives `VALUE_REJECT_CONFIRMED` /
  `origin="last_confirmation"`; this build adds `VALUE_EXCURSION_FADE` / `origin="volume_profile"`
  — scenario and origin both reach telemetry (Q4). So P0.1 may run before, during, or after the
  build. **DECIDED 2026-08-03 (autonomous, reversible): bundled with the Phase 4 deploy window** —
  one container disturbance instead of two; deploys are operator-timed.
- **P0.2 — baseline**: `PYTHONPATH=src python -m pytest` green before the first edit (baseline IS
  green as of 2026-07-28; a red suite is this build's problem, no pristine-main diffing).
- **P0.3 — anchor re-verification**: `construction.py` untouched since `eb20b40` (verified
  2026-07-30; `51ce0ab` touched only `orchestrator.py`/`config.py`). If anything lands on
  `construction.py` or `context_engine.py` between sheet approval and Phase 1, re-verify the spec's
  line anchors (`:557`, `:434`, `:325-350`, `:695-728`, `:943-955`, `:1253-1257`, `:1483`,
  `:1524-1529`) before coding. *2026-08-03 recheck (parity agent): `construction.py` still at
  `eb20b40`, anchors hold; `context_engine.py` HAS since taken `9719755`/`b83a56b` (SVI
  freshness) but `:114` re-verified exact.*

## Phase 1 — implementation (code)

Model routing (per the standing policy): implement at Opus **high**; **1a at xhigh** — it touches
`context_engine.py`, a live-path producer file, even though the change is additive-only.

- **1a — D1 producer**: `excursion_started_at` in `context_engine.py` per the D1 amendment
  (producer after `:128`, mutating the published VP dict; `:113-114` unmoved). Additive, never
  raises. Settled keys are the TOP-LEVEL `value_area_high`/`value_area_low` — not `developing_*`,
  not `prior_day`'s nested same-named keys.
- **1b — the source**: `_collect_value_edge_candidates(...)` in `construction.py`, called from
  `_collect_candidates` (`:557`) after the `level_reaction` and `absorption_at_levels` blocks,
  appending to the same `out` list, sharing the same `seen` dedupe (spec §3.1). Condition and price
  source per spec §1 — use the `live_reference` already passed in; do not re-derive a price. Fields
  per spec §3.2 + the rulings table above.
- **1c — Q4**: serialize `origin` in `ConstructionAssessment.to_json()` (`:325-350`). Additive key.
- **1d**: `graphify update .` (project rule after code changes).

## Phase 2 — tests (pin-the-defect discipline is MANDATORY — the skill is in-repo)

Assertions resolve through the **production path** (`build_construction_menu` →
`assess_construction`), not private helpers. Each pin names its mutation; run the mutation to prove
the guard is load-bearing before calling the test done.

| pin | asserts | mutation that must go red |
|---|---|---|
| topology (Q1) | a deeper-than-1-tick excursion yields a candidate that **passes** `H5_ENTRY_TOPOLOGY` with anchor = excursion extreme | anchor → VA boundary |
| freshness (Q2b) | onset > 660s → **no** candidate; produced candidate's `timestamp` == the ctx onset value | stamp `now` instead of onset |
| fail-closed (Q6/D1) | each of VAH null, VAL null, onset absent → no candidate, no exception, rest of menu unaffected | remove any one null-guard |
| direction (§3.2) | a pure VAH excursion with `role=""` yields a SHORT | route through `_direction_from_role` |
| producer purity (D1) | `volume_profile` minus the new key is byte-identical to the pre-change dict | any non-additive producer edit |
| serialization (Q4) | `to_json()` carries `origin`; a legacy payload without it still parses | drop the key |
| totality (§3.2 landmine) | the new source never converts the menu into `MENU_DATA_UNAVAILABLE` via the swallow at `:1253-1257` | raise inside the new source |
| side flip (D1 side-aware amendment) | above→below with no observed inside sample re-stamps; the produced candidate's `timestamp` is the flip slot | revert the re-stamp guard to `if prior is None` |
| carry-vs-clear (D1 price-unknown) | both price legs unusable → stamp carried unchanged (not cleared, not re-stamped) | turn the carry branch into a clear |
| leg-2 fallback (D1 P2) | `delta.last_price` unusable + `large_trades.last_seen_trade_price` valid → producer still stamps | drop leg 2 from the price replica |

Suite: `PYTHONPATH=src python -m pytest`, green, plus the frontend gates untouched (no frontend
surface in scope).

## Phase 3 — review

Per-phase adversarial review at **xhigh** (`opus-phase-reviewer`), phases 1a and 1b/1c separately.
Council (**max**) NOT required: blast radius is a shadow-only candidate source plus one additive
ctx key — unless review finds the parity check (D1) forcing changes beyond the two named files, in
which case STOP; that is a scope change, not a bigger review.

## Phase 4 — deploy + measure (measurement work, not code)

- Code needs a **deploy** (bind-mount covers config only; running image is `d48dd96`, already
  27+ commits behind — the deploy window is operator-timed).
- **A5 (the only gate this sprint):** candidate count > 0 with `MENU_OK` in a material fraction of
  slots, all three products, split by `origin`/`scenario` so the R6 lever and this source are read
  separately. Read route: `docker exec` + `signal_attempts.context_payload` replay seam
  (`replay_marks.py` pattern; container `/tmp` cycles — recopy). Report the measured fire rate
  beside it (expectation: below raw 36.8–47.9% because of onset-freshness; how far below is the
  measurement).
- A5 met → sheet S2 (conditioner sweep → §5 step 2 → A1–A4/A6). A5 not met → the finding is the
  deliverable; diagnose before adding anything.

## Rollback

Revert the commits + redeploy — no migration, no data op, no config schema change. Construction is
`shadow` on all three products and `enforce` is hard-rejected pre-checkpoint
(`profiles.py:217-224`); A7 still stands between any of this and a live trade. R6 rollback:
remove the env var + `--force-recreate`.

## Next sheets (queued, in order; none started)

- **S2** — conditioner sweep (offline, harness) → §5 step 2 (≤2 conditioners, Q7 rule) → A1–A4/A6.
- **S3** — R9(b) exploratory placement on ES/NQ + Q8(b) ctx-ATR producer; must **subsume**
  `_fill_mechanical_trade_plan` (`orchestrator.py:3697` — live 15m *range*, not an averaged ATR;
  constants 1.5 / (1.5, 3.0, 4.5); its own reachability under `mech` still unverified per
  `docs/no-llm-switchoff-2026-07-30.md`).
- **S4** — R8 doctrine tick-cap edits, three files, only after S3's forward evidence supplies a k.
- Regime-conditioned study: precondition for any non-exploratory placement (sprint WP6-b ruling).

## Cross-session guard

The `51ce0ab` mechanization sprint owns `orchestrator.py` / `config.py` / `mech_directive.py`
surfaces. This build owns `construction.py`, `context_engine.py`, their tests, and nothing else.
Shared working tree: commit **path-scoped** immediately per phase; never stage `.gitignore` or
`work-inventory.md` wholesale.
