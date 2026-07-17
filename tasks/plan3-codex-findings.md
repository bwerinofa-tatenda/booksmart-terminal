1. **F1 â€” MAJOR â€” [orchestrator.py:2062](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/ai/orchestrator.py:2062>)** â€” Squeeze carry is read from the wrong orchestratorâ€™s tracker. The builder executes `sw_dir, _sw_minutes = self._current_squeeze_watch()` on `specialist_shadow_orchestrator`, while [main.py:2974](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/main.py:2974>) builds there but installs the snapshot into the separate production `orchestrator` at line 3014; live signals then run on that production instance at line 4678. Because each orchestrator owns an independent `BiasStatusTracker`, the next synthesis cannot see the standing production squeeze watch. Carry can incorrectly disappear, and `archetype_d` can fail to suspend R2/R4, changing the canonical directive.

2. **F2 â€” MAJOR â€” [replay_mech_directive.py:195](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/scripts/replay_mech_directive.py:195>)** â€” Replay fails open from brain-only history into mech-vs-mech comparisons. It defines mech era only from successfully persisted rowsâ€”`if r["brief_mode"] in ("mech", "mech_shadow")`â€”then treats every other staging brief as brain era: `brain_era_cycles = [c for c in maps["briefs"] if c not in maps["mech_era"]]`. A missing table is explicitly converted to `mech_rows = []`. Meanwhile, [orchestrator.py:2300](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/ai/orchestrator.py:2300>) saves the canonical mech brief before the independent best-effort diff-row write at line 2350. If that table or write is unavailable, a mech-authored brief is misclassified as brain-authoredâ€”the exact spurious comparison the amendment forbids.

3. **F3 â€” MINOR â€” [replay_mech_directive.py:408](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/scripts/replay_mech_directive.py:408>)** â€” The generated replay report contains rollout claims that become false after relaunch. After dynamically printing the mech-era count, it unconditionally states: `mech_shadow has never run`, the table `is not yet created in prod`, and `every staging brief is brain-authored`. At the required five-session checkpoint, that narrative can contradict both the database and the reportâ€™s own count.

4. **F4 â€” MAJOR â€” [mech_directive.py:413](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/ai/mech_directive.py:413>)** â€” R5â€™s equidistant-wall behavior is an unauthorized design decision. The code admits this directly: `Equidistant-wall tie rule (implementer-chosen â€” the sheet is silent)` and resolves the tie to call wall with `nearer = "put" if ... < ... else "call"`. This asymmetrically downgrades SHORT but not LONG at the midpoint and violates the sheetâ€™s zero-implementer-decisions/STOP-ON-GAP rule. The test at `test_mech_directive.py:826` then locks in that unsupported choice.

5. **F5 â€” MINOR â€” [mech_directive.py:41](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/ai/mech_directive.py:41>)** â€” KEY EVIDENCE is not ordered by absolute fusion vote weight as Â§1.8 requires. `_EVIDENCE_ORDER` is fixed, and lines 859â€“864 take its first five findings. During a co-located VP/book case, fusion gives volume profile weight 1.5 and liquidity 0.0, yet the digest can include liquidity first and omit volume profile. The same block also admits `"FLOW-SVI" / "FLOW-DELTA" are implementer-chosen labels ... pending a planning-session blessing`.

6. **F6 â€” MINOR â€” [mech_inputs.py:77](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/ai/mech_inputs.py:77>)** â€” The adapter does not bind the locked `value_reject_active` input. It records `"value_reject_active": "CONST False"` and passes `value_reject_active=False` at line 251, while acknowledging that the actual flag is orchestrator-owned and absent from the adapter. B.1 requires STOP-ON-GAP for a concept without a source binding. This is inert in v1 because no `VALUE_REJECT` token is emitted, but remains a sheet deviation.

7. **F7 â€” MINOR â€” [repository.py:1033](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/signals/repository.py:1033>)** â€” C.1 requires reference-health rates, but monitoring exposes only counts: `"mech_shadow_rows"`, `"reference_failures"`, and `"brain_malformed"`. The digest likewise prints `failures {â€¦}, brain-malformed {â€¦}` at [specialist_findings_digest.py:88](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/src/booksmart/monitoring/specialist_findings_digest.py:88>) without failure or malformed rates.

8. **F8 â€” MINOR â€” [test_mech_directive_cutover.py:511](<C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/tests/ai/test_mech_directive_cutover.py:511>)** â€” The failed-mech-build one-brain-call regression is pinned only for `_build_specialist_bias_cycle` via `_run_bias_cycle`. The shadow-cycle tests cover successful `mech_shadow` routing and reference failure, but never force the mech build to return `None`; they also lack `llm`, `shadow`, and `mech` routing vectors for `generate_specialist_shadow_cycle`. The duplicated second-cycle branch is therefore incompletely protected.

Clean â€” D.1â€™s override is the first operation in the `try`, returns before context/UOA/squeeze/cross-context/prompt/cache work, and stamps zero tokens/provider `mech`.

Clean â€” Mode routing and the canonical-leak binding rule are correctly implemented in both cycle methods; main broadcasts the untouched canonical `brief_result`.

Clean â€” One-brain-call economy and reference-call failure isolation are correct in implementation, including the failed-build skip.

Clean â€” Staging schema, effective-mode persistence, mech-mode NULL brain fields, match flags, and single post-reference save sites are correct.

Clean â€” Match-cell scoping, atomic summary publication, malformed-brain accounting, non-WAIT bias cell, and rule histogram scoping are correct.

Clean â€” The July-8 N=3/p=0.70 vector, D.3(a2) returned-result guard, and D.3(f) UOA-counting vector are present.

Clean â€” Legacy `llm`/`shadow` routing and raw-hourly/WebSocket/cache-warm brain-only behavior remain unchanged.

No fixes applied, no files modified. Tests were not rerun because the requested no-write constraint also excludes pytest cache and temporary writes.

NEEDS-FIXES

