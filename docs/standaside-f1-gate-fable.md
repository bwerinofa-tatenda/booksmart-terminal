# Stand-aside fix F1: final adversarial gate, Fable leg

```
STATUS: complete
LAST UPDATED: verdict written; full suite reproduced 5787 passed / 27 skipped; scratch worktree removed
LEGS: fable (this file): blind review COMPLETE
      opus: parallel leg dispatched by the caller, never read by this leg; consolidation is the caller's job
CONFIRMED: MAJOR-1, MINOR-1..3, Q1 clean, Q4 no-coverage-loss, Q5 no-gap (one mutant run live), red-first verified by execution, suite green
OUTSTANDING: nothing
```

**Dispatch shape:** model `claude-fable-5` (Fable standing in for Codex per operator ruling 2026-08-16), effort max, read-only, one leg of a two-leg parallel council, blind to the Opus leg by construction.

**Scope:** exactly two commits on `main`:
- `1b9e293` test(fusion): pin the healthy-flat-leg abstention (red tests, committed alone, tests/ai/test_fusion_flow_collapse.py +68 only)
- `694dda7` feat(fusion): let a healthy flat leg abstain from the flow vote (fusion.py + 3 test files)

The review ran against `694dda7`. Main advanced to `dd49994` during the review; `git diff --stat 694dda7 dd49994 -- src/ tests/ skills/ config/` is empty (docs/tasks/frontend commits only), so every citation below holds against the current tree as well.

---

## Q1: shape enumeration over {svi, cumulative_delta} x {LONG, SHORT, NEUTRAL, degraded, absent}

Derived from fusion.py 226-292 at 694dda7. Gate order: (1) svi absent-or-degraded => WARMING :230-231; (2) present_legs empty => WARMING :240-241 (dead code, nuance n3); (3) any present leg degraded => INCONCLUSIVE :246-247 (degraded CVD); (4) COHERENT arm :267-269; (5) INTERNAL_DISAGREE :271-272; (6) EMERGING :287-290 (`emerging_enabled` and len(non_zero)==1 and no EXHAUSTION); (7) INCONCLUSIVE :292.

With flags at the production values (both False, see "Flag wiring"):

| svi | cvd | result | changed by F1? |
|---|---|---|---|
| absent or degraded | anything | WARMING 0 | no |
| L healthy | absent | COHERENT +1 | no (pre-F1 same) |
| L healthy | degraded | INCONCLUSIVE 0 | no |
| L healthy | L | COHERENT +1 | no |
| L healthy | S | INTERNAL_DISAGREE 0 | no |
| L healthy | N healthy | COHERENT +1 | YES (was INCONCLUSIVE) |
| N healthy | absent | INCONCLUSIVE 0 | no |
| N healthy | degraded | INCONCLUSIVE 0 | no |
| N healthy | L | COHERENT +1 | YES (was INCONCLUSIVE; the old `first = present_signs[0]` could not express this order) |
| N healthy | N | INCONCLUSIVE 0 | no |
| S rows mirror L rows | | | |

Both flags on: every len(non_zero)==1 COHERENT row above demotes to EMERGING vote 0 (`lone_leading_leg` :264-266), or INCONCLUSIVE under EXHAUSTION. Two agreeing directional legs stay COHERENT under every flag setting (len(non_zero)==2 defeats the demotion), matching the docstring claim :223-224.

**No unintended admission in the two-leg space.** Every item on the dispatch's intended-unchanged list (degraded CVD, WARMING, INTERNAL_DISAGREE, all-flat, both-flags demotion) checks out.

Third-leg forward look: if a third leg rejoins `_FLOW_LEGS`, the new arm reads 2-same + 1-NEUTRAL as COHERENT where pre-F1 code read it INCONCLUSIVE (partial majority). That is the ruled doctrine ("none opposing") applied to three legs; the comment block :274-286 re-derives only the two-leg case, so the next leg addition must re-read it. Noted, not a defect today.

Nuances, none a defect of this change:
- n1: "treated exactly like an ABSENT leg" holds for the CVD leg only. An absent SVI is WARMING via :230-231 while a healthy-NEUTRAL SVI lets CVD carry COHERENT. Pre-existing, intended (flow only past SVI warm-up); the doctrine sentence overstates the symmetry.
- n2: EMERGING is now reachable ONLY with both flags on (see MINOR-3).
- n3: :240-241 is dead code (the svi gate guarantees present_legs non-empty). Pre-existing; mention only.

## Flag wiring and production state

- `config.py:358` `flow_emerging_enabled = False` (env `AI_FLOW_EMERGING_ENABLED`); `config.py:365` `flow_emerging_counts_lone_leg = False` (env `AI_FLOW_EMERGING_COUNTS_LONE_LEG`).
- Threaded `main.py:3202-3203` -> `orchestrator.py:520-521, 682-683` -> the only two `fuse_panel` call sites, `orchestrator.py:2975-2978` (live_bias cycle) and `:3340-3343` (staging-only shadow harness, entered only with an attached specialist_runtime, :3238-3240).
- `grep -c "AI_FLOW_EMERGING" .env.prod` = 0 (exit 1; file exists), no compose injection. **Production runs both flags at the False defaults**, so the flags-off column above is the live behavior and the F1 fix binds live.

## Q2/Q3: the downstream trace, everything that reads the flow vote

- `mech_inputs.py:332-338` passes `flow_vote.agreement/direction/quality` through verbatim; `flow_quality` is CARRIED, UNREAD (:74-79). No leg-count assumption.
- `mech_directive.py`: COHERENT is read in exactly four places. `:427-428` arms `flow_long`/`flow_short`, which R1 (:469-494) and R2 (:496-528) predicate on, so the change also ARMS the two highest-priority WAIT vetoes on the flipped panels (they could never fire on an INCONCLUSIVE panel); `:539` R4 reads INTERNAL_DISAGREE only; `:699` primary_p +0.05 on COHERENT; `:824, :831` the continuation doors. **The continuation doors additionally require `svi_state in {TRENDING_*, DRIFT_*}` in the flow direction, so a CVD-carried lone vote (svi NEUTRAL) cannot open CONTINUATION**; it can at most reach COILING/BALANCE. Only the svi-directional spelling opens a directional regime.
- Conviction ladder `mech_directive.py:671-679`: n=1 => WEAK, n=2 => MODERATE, n>=3 => STRONG. The flipped flow vote adds exactly 1.0 to one side of `fuse_panel`'s tally (fusion.py:393-399), so it can cross any single tier boundary: WAIT->WEAK (flow alone), WEAK->MODERATE, MODERATE->STRONG, and n>=4 adds the +0.05 p bonus (:701).
- Signal producer: `_build_mech_candidate` (orchestrator.py:3969, "No LLM") maps WEAK->LOW, MODERATE->MEDIUM, STRONG->HIGH (:3967, :4056). It is the live producer: it is the only assignment site of the MECH_WAIT gate (:288, :4058), and the operator's stand-aside measurement ("every signal attempt declined MECH_WAIT") can only come from this path. Fallback: `:1650-1685`, whenever the directive in hand is NOT mech-produced (e.g. a failed mech build falls back to the brain per :3028-3030), the live path runs `build_signal_prompt` - the trader_expert LLM - WITH the rendered panel injected (prompt_builder.py:364-434, panel addendum :1010-1024 "the SOLE votable ledger").
- Repository: `save_staging_fusion_panel` persists the 4-key blob + `advisory` merged in only for EMERGING (repository.py:656-670). No leg data, no leg-count assumption. `reconstruct_emerging_ab_outcomes` (:718-) touches only EMERGING rows; with production flags off no EMERGING row is ever written, and under both flags (the only state that writes them) the demotion guarantees any COHERENT row still means >=2 directional legs, so the A/B follow-through semantics stay internally consistent. **Initial concern refuted.** Caveat kept as an observation: a history MIXING flag states (EMERGING rows from a both-flags period resolved by a flags-off single-leg COHERENT row) would overstate follow-through; reachable only across a future flag flip.
- Frontend: display-only. `CycleTimeline.tsx:64-65` keys opacity on COHERENT and `degraded` styling on INTERNAL_DISAGREE; FusionStrip renders the blob. No consumer assumes "COHERENT implies both legs directional".
- Render path: `render_panel_block` (fusion.py:417-492) renders agreement plus BOTH raw legs in `<flow_detail>`, so a prompt reader SEES svi LONG / cvd NEUTRAL BALANCED under a COHERENT +1 header. That is what makes MAJOR-1 bite.

### Q3 plain answer on activation risk

What one directional leg now unlocks end to end, worst case: svi TRENDING_LONG healthy + cvd NEUTRAL healthy + nothing else aligned => COHERENT +1, dominant LONG, n=1, conviction WEAK, regime CONTINUATION_UP if and only if no R1/R2/R3/R6/R7/R8 wait-class rule fires, primary_p 0.45, mech candidate tier LOW, then the unchanged stop-geometry / emission / veto / LOW-broadcast gates. Pre-F1 the same panel was INCONCLUSIVE => n=0 => WAIT => MECH_WAIT, no candidate. So yes: **a signal can now emit at LOW tier off ONE directional specialist leg with the other flat.** Three bounds make this the sanctioned outcome rather than an accident: (1) it is precisely the operator's 2026-08-17 ruling and the fix's stated purpose; (2) the doctrine's own tier table has always defined WEAK as "1 dim only (e.g. flow alone)" (skills/gc/market_macro.md:117), a tier that was unreachable for both-legs-present panels under the old veto; (3) the continuation door still demands a directional SVI state, and R1/R2 vetoes become NEWLY armable on exactly these panels, so the change adds stand-down paths as well as stand-up ones. The un-sanctioned residue is MAJOR-1 and MINOR-2.

---

## BLOCKERS

None found.

## MAJORS

### MAJOR-1: the model-facing flow contract now contradicts the panel, and no skill was updated
`skills/gc/trader_expert.md:62` (identically es:62, nq:62) defines the lone-directional-leg shape as "**neither disagreement** (the legs are not fighting) **nor coherence** (they do not yet all agree)" and says the panel renders it `agreement="EMERGING" advisory="true" vote="+0"`. `:65` orders "Do not promote it to a confirmed Flow vote however clean the leading leg looks; flow has not cohered", and `:66` "Alone it is a WAIT". After 694dda7 the panel labels that exact shape `agreement="COHERENT" vote="+1"`, counts it in `dimensions_aligned`, and renders the two legs underneath (`<flow_detail>`: svi LONG, cvd NEUTRAL BALANCED), while the same prompt also carries "the panel is the SOLE votable ledger" (prompt_builder.py:1010-1024, trader_expert.md:69). The two instructions are contradictory on exactly the panels F1 flips.

Reachability: dormant on the primary signal path (mech candidate, no LLM), **live on the standing fallback**: orchestrator.py:1650-1685 falls through to `build_signal_prompt` + panel whenever the directive in hand is not mech-produced, which :3028-3030 makes the designed behavior of every failed mech build; also every mech_shadow reference brief and the shadow harness. The brain-side prose (skills/*/market_macro.md:35, :96) is ambiguous about a NEUTRAL leg rather than contradictory, but a brain re-count that disagrees now burns the one directive repair (validate_directive) on every flipped fallback panel.

Fix: update the "Collapsing the Flow vote" and "The EMERGING flow lean" sections of all three trader_expert.md files (and the one ambiguous market_macro sentence) to F1 doctrine, landing with the code deploy. skills/ is a live bind mount: the edit is prose-only (no `{{token}}`), so it is safe against the running image, but it deploys instantly to every new process and must not drift behind the code. The prose rewrite is model-facing doctrine text, so its wording is the operator's call, not an implementer's.

Why MAJOR and not blocker: no state corruption, primary path unaffected, and the likely LLM failure mode is conservative confusion; but it is a live-reachable contradiction on the trading prompt of all three products, created by this change and fixable only outside it.

## MINORS

### MINOR-1: the FlowVote class docstring in the changed file still states the pre-F1 contract
fusion.py:104-110 (untouched by 694dda7, 80 lines above the rewritten function docstring): "EMERGING ... flag-gated ... EXACTLY ONE leading directional leg while at least one OTHER PRESENT leg is NEUTRAL", and "A LONE present directional leg whose siblings are ABSENT is COHERENT (all present legs agree), never EMERGING, so flipping the flag never changes what counts". Post-F1: EMERGING requires BOTH flags, covers the absent-sibling spelling too, and the parenthetical "(all present legs agree)" is the deleted doctrine. The class docstring and the function docstring in the same module now disagree.

### MINOR-2: an EXHAUSTED lone lean now counts on the default path, and the shape is unpinned
Flags off, svi LONG `state=ABSORBING` + cvd NEUTRAL healthy: `_flow_quality` labels EXHAUSTION (:303-304) but the COHERENT arm carries no quality check (:267-269), so this panel is COHERENT +1 where pre-F1 it was INCONCLUSIVE. The exhaustion suppression exists only inside the EMERGING branch (:288), i.e. only under both flags. Internally consistent (the absent-sibling spelling always counted while exhausted; quality is a label, never a vote) but the counting-while-exhausted population grows by the same factor as COHERENT overall, and ABSORBING is the very state the reversal gate (mech_directive.py:437) and R3 (:533) read as reversal risk. On the mech path R3 makes such a panel wait-class unless it is a reversal candidate, so the directive is guarded; the exposure is the LLM fallback and any future consumer trusting COHERENT alone. No test pins the flags-off ABSORBING+NEUTRAL shape in either direction (see Q4). One sentence in the ruling plus one test closes this.

### MINOR-3: the render flag alone is now inert, and EMERGING becomes unreachable without the count flag
Post-F1 no two-leg shape reaches EMERGING under `emerging_enabled` alone (a lone leg is COHERENT at :267 before the EMERGING branch can see it). The advisory render, the persisted `advisory: true` marker (repository.py:668-669) and the EMERGING breadcrumb log (:704-710) now all require BOTH flags; enabling `AI_FLOW_EMERGING_ENABLED` alone yields nothing, silently. Documented in the new function docstring (:218-221) and pinned by tests, so deliberate, but the flag's own config comment (config.py:349-358) still describes the render-alone behavior and should move with it.

## Q4: are the six updated tests weaker than what they replaced?

No coverage was lost; one new-semantics area is left unpinned (recorded in MINOR-2).

Deleted (2), both genuinely superseded, each with a pointer comment left at the old site:
- `test_emerging_flag_off_leading_leg_stays_inconclusive` asserted the exact veto F1 repeals (flags-off L+N => INCONCLUSIVE/0/NEUTRAL). Its shape and flag state are re-pinned by `test_healthy_flat_sibling_abstains_so_the_lone_directional_leg_counts` with the new doctrine plus a direction assertion. Strictly replaced.
- `test_present_neutral_sibling_renders_emerging_under_render_flag` asserted flags-off INCONCLUSIVE + render-only EMERGING for L+N. Replaced by `test_present_flat_sibling_matches_absent_sibling_under_both_flags`: render-only => COHERENT +1 (new doctrine) AND both-flags => EMERGING 0 (coverage this shape never had), asserting symmetry with the absent-sibling matrix. Strictly more.

Updated (6):
- `test_all_present_legs_flat_is_inconclusive_with_no_flags` (was `test_neutral_present_leg_is_inconclusive_not_active_disagreement`): the old L+N spelling moved to the F1 section; the surviving INCONCLUSIVE shape (N+N) is now pinned with agreement AND direction. The only assertion dropped is the repealed veto itself.
- `test_emerging_leading_leg_becomes_emerging_advisory_under_both_flags`, `test_emerging_short_direction_tracks_the_leading_leg_sign`, `test_emerging_suppressed_when_svi_absorbing_exhaustion`: now pass both flags, the only post-F1 route to their branch; assertions unchanged. The exhaustion test's flags-OFF sibling behavior (ABSORBING lone lean counts) is pinned nowhere: the one gap, see MINOR-2.
- `test_emerging_does_not_move_dimensions_aligned`: re-aimed from "two zeros are equal" to the exact counted-vs-advisory gap (dimensions 4 vs 3, per-side scores asserted). Strictly stronger; this is the test that pins the alignment-tally consequence the dispatch's Q2 asks about.
- `test_render_marks_emerging_advisory_only_when_emerging`, `test_both_fuse_panel_calls_produce_emerging_identically`: flag updates only, assertion strength unchanged.
- test_fusion_emerging_logging.py (5 sites): add the count flag so the persistence/reconstruction tests still manufacture EMERGING rows; assertions unchanged. Coverage preserved.

## Q5: mutation coverage beyond the implementer's four

The four committed-code mutants (m1 restore old veto, m2 drop all-agree, m3 drop degraded arm, m4 drop demotion guard) leave these candidate mutants, each checked:
- Drop `lead != 0`: all-flat becomes COHERENT(direction "SHORT", vote 0). Killed by `test_all_present_legs_flat_is_inconclusive_with_no_flags` via its AGREEMENT assertion (the vote==0 assertion alone would pass the mutant; the agreement line is load-bearing).
- `and` -> `or` between the two flags in `lone_leading_leg`: killed twice (render-only arm of the symmetry red test asserts COHERENT; `test_count_flag_alone_is_inert`).
- `len(non_zero)==1` -> `len(present_signs)==1` in `lone_leading_leg`: killed by the both-flags arm of the symmetry red test.
- Drop the EXHAUSTION guard in EMERGING: killed by `test_emerging_suppressed_when_svi_absorbing_exhaustion`.
- **Half-revert `lead = present_signs[0]` while keeping the `non_zero` electorate: RUN, not just reasoned.** Applied in a scratch worktree at 694dda7: `1 failed, 21 passed`, the single kill being `test_abstention_holds_when_the_flat_leg_is_svi_and_delta_carries_direction`. Without that mirror-order red test this mutant survives the whole file; that test is the strongest single pin in the set.
- Equivalent mutants (no observable behavior change, correctly not worth running): `non_zero[0]` -> `non_zero[-1]`; `==1` -> `<=1` in `lone_leading_leg`.

No branch without a killing test found. Unasserted invariants: quality pass-through on the new COHERENT (trivial), and the MINOR-2 shape.

## Observations (not defects)

- R1/R2, the two highest-priority WAIT vetoes, only predicate on a COHERENT flow, so F1 also makes them newly armable on the flipped panels; the change is not monotonically activating.
- F1 flips the failure mode of a MISLABELED healthy-NEUTRAL finding (degraded=False when the leg actually had no read) from fail-closed (vetoed the panel) to fail-open (sibling carries). The protection is the degraded-bit contract (a parse failure becomes a degraded DEFER, mech_directive.py:184-188), which is unchanged; recorded because F1 raises the stakes on that bit.
- A/B reconstruction cross-flag-flip caveat (Q2 trace).
- Dead branch fusion.py:240-241 (pre-existing).
- The svi-absent vs svi-flat asymmetry (n1) makes the ruling's "exactly like an absent leg" sentence half-true by product; one clarifying line wherever the ruling is recorded.

## What I verified (commands run)

- `git show --stat 1b9e293 / 694dda7`: red commit is tests-only (+68, one file), precedes the implementation; no drift on the reviewed files between 694dda7 and current main (`dd49994`).
- **Red state executed, not assumed**: scratch worktree at 1b9e293, `PYTHONPATH=src python -m pytest tests/ai/test_fusion_flow_collapse.py -q` => `3 failed, 21 passed`, the failures being exactly the three F1 tests.
- Targeted: all three touched test files at HEAD => `50 passed`. `python -m ruff check src scripts tests` => "All checks passed!".
- Mutation run (scratch worktree, reverted after, worktree removed): the half-revert mutant above, killed only by the mirror-order red test.
- Production flag state: `AI_FLOW_EMERGING*` absent from .env.prod and compose => defaults False/False bind.
- Live ledger (`docker compose ... psql`, booksmart_data.staging_fusion_panels, cycle_mode=live_bias): COHERENT is 5/237 rows on GCZ6, 6/449 ESU6, 4/450 NQU6; INCONCLUSIVE dominates the non-WARMING population (137/146 GCZ6). Confirms the stand-aside diagnosis direction and the order of magnitude of the fix's replay claim; the exact "411 panels / 1 COHERENT" subset is not reconstructible from aggregates (see open questions).
- **Full suite reproduced**: `PYTHONPATH=src python -m pytest tests -q` => `5787 passed, 27 skipped in 449.77s`, exit 0. Matches the implementer's claimed numbers exactly.
- Not checked, per the coordinator's instruction: whether `AI_SPECIALIST_ENABLED` is set in the running container (measured by the caller).

## Open questions

- The exact filter behind "411 stored panels / 1 COHERENT -> 40": no per-product live_bias slice matches 411 rows, so the replay set was some subset (window, product, or non-warming filter) I could not reconstruct; the ledger confirms the direction and magnitude, not the exact numbers. Low stakes.

## Verdict

**NEEDS-FIXES: 0 blockers, 1 major, 3 minors** (PASS is defined as no blocker and no major; MAJOR-1 stands).

The code change itself is correct against the ruled doctrine, red-first is real, the test set is strictly stronger than what it replaced, and the mutation set has no gap. What fails the gate is the composition: the model-facing flow contract in all three `trader_expert.md` files still teaches the repealed doctrine against the very panels this change flips, on a live-reachable prompt path. Fix is prose-only in `skills/` (operator wording), plus the three minors, none of which touch the shipped Python.

Raw-to-verified cull for this leg: 9 raw concerns -> 4 findings verified (1 major, 3 minors), 2 refuted (A/B reconstruction corruption; frontend leg-count assumption), 3 downgraded to observations (fail-open flip, R1/R2 arming, absent/flat asymmetry), 1 open question (replay subset).
