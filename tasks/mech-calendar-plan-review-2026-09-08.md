# Plan review: `tasks/mech-calendar-plan-2026-09-08.md` at `7f4f7466`

```
STATUS: complete
LAST UPDATED: 2026-09-08, final edit: status flipped to complete after the last finding was saved
TOOLS: Bash executes and returns stdout (side-effect file landed, `wc -l` returned 1022, `git rev-parse` returned 7f4f7466). PowerShell works. Both shells used: Bash for git/grep and the background pytest run, PowerShell for psql through the sanctioned docker exec path and for confirmation.
CHECKED: the plan in full (991 lines), adjudication.md in full, design-fable.md Q2/Q3 tables, AGENTS.md; all 33 premise rows against the tree; step 1 blast radius by running the full suite with the delegation monkeypatched; the engine pass 1/pass 2, `_build_snapshot_data`, repository insert and read paths; `SynthInputs`/`MechDirective`/`_build_digest`; the orchestrator override block and provenance derivation; live GC strike listing per expiration; GC `oi_coverage` on 2026-09-08 and on ordinary days.
CONFIRMED: 9 blockers, 10 majors, 10 minors below. 6 candidates refuted and kept.
OUTSTANDING: nothing. P30 (the 120 s timeout) was not re-run and is recorded as unverified.
```

Plan line numbers below are against `7f4f7466` (`git show 7f4f7466:tasks/mech-calendar-plan-2026-09-08.md`). Source line numbers are against the working tree at the same commit.

## Verdict

**REJECT.** The plan is right about its spine, its anti-goals, and its honesty about the 0.20 threshold, but an implementer following it faithfully ships a ledger with no baseline, no volume ratio, no `settles_utc` and no `largest` block, then reaches step 8 and cannot render any of the three fact lines from step 7's fields; the headline the whole task exists to deliver (3.4: "volume ratio is the headline") has no step, no field and no success criterion. Around that hole: step 1's blast radius is measured at 5 tests in 4 files, not 2 assertions in 1; step 2's test 2 cannot pass under step 2's own anti-goal; step 3 exposes the 0DTE OI share it forbids; step 8's `GC FRIDAY` warning forbids the line's own trigger; step 10 names no mechanism an implementer could build; and success criteria 4 and 5 are false by construction. What must change is listed at the end.

## Cull

35 raw, 29 verified (9 blocker, 10 major, 10 minor), 6 refuted. Refuted items stay in their own section with the reason.

## The four points the caller asked about, answered first

| point | answer |
|---|---|
| Step 1 breaks exactly two assertions in one file | **False, measured.** With the plan's own delegation applied via a pytest plugin (no tree edit), the full suite returns `5 failed, 7777 passed, 1 skipped, 26 deselected`. The five: `tests/options/test_equity_expiry_resolution.py::test_gc_resolver_unchanged` (`:97-111`), `tests/options/test_expiry_walltime.py::test_resolve_expiry_fallback_carries_walltime_for_unknown_root` (`:61-70`), `tests/options/test_gc_monthly_candidates.py::test_og_termination_is_not_the_futures_last_trade_date` (`:65-80`), `tests/options/test_rithmic_feed.py::TestMonthlyOptionPolicy::test_resolve_option_expiration_uses_third_friday` (`:211-214`) and `::test_adv_fetcher_uses_shared_monthly_parser` (`:216-220`, fails with `{'expiration': date(2026, 3, 26)} != {'expiration': date(2026, 4, 17)}`). Four files, five tests. Blocker B1. |
| Step 6's 0.20 is honest or hand-waving | **Honest about the number, hand-waving about everything around it.** The constant it mirrors gates a different population (the DTE>=2 structural subset at `engine.py:492-497`, not overall coverage), so "one number" is two quantities sharing a literal; the quantity the ledger is to compare against it is undefined; and the recalibration trigger names a diagnosis no task owns, whose premise (a defect) is not supported once the 14:00 UTC recovery is in the record. Blocker B6, major M8. |
| Step 10 test 6's positive-control argument | **Right conclusion, wrong reasoning, and it is in the plan's own text.** "Mutation will never touch it" is contradicted three lines up, where mutant 3 is "reject interpretation (6 fails)". Tests 2, 4 and 7 are also accepting arms, so test 6 is not "the only thing standing". Keep the test; fix the note. Minor m9. But none of the seven tests can be written until step 10 defines what the validator takes as input. Blocker B7. |
| Step 8's `GC FRIDAY` warning is sufficient | **No, and it points the wrong way.** The design's `GC FRIDAY` fires on "`weekday` is Friday and `session` is NEW_YORK before 14:00 ET" (`design-fable.md:131`); it is an activity prior, not a termination line. The plan's "never from `weekday() == 4`" forbids the line's own trigger, its test 5 and mutation test a monthly classifier no step builds, and its fallback "or from the listing size (P28: 160 against 32)" is refuted by measurement: the near-week dailies carry the same 80 strikes per side as the monthlies. Blocker B5. |

## BLOCKERS

### B1. Step 1 understates its blast radius, and its own verify line is unsatisfiable (`:368-387`)

- **Claim:** "Then fix the two assertions this breaks. P6. In `tests/options/test_gc_monthly_candidates.py` ..." and "no other test in `tests/options` changed state".
- **Measured:** five tests in four files fail under the delegation (list in the table above). Three of the four files are not in step 1's **Files** list (`:318-321` names `test_rithmic_feed.py` and `test_gc_monthly_candidates.py` only). The plan's own 0.1 B2 line (`:38`) and adjudication 3.6 both say "four pinned assertions in three files"; step 1 contradicts the spine it inherits.
- **Failure scenario:** the implementer follows `:368-376`, runs `:384`, sees four unexpected failures in `tests/options`, and either files a STOP ("a test was already failing", it was not) or rewrites four tests they were told not to expect, with no guidance on which expected values are right (`test_equity_expiry_resolution.py:110` pins a *datetime* with a 17:30 walltime; `test_expiry_walltime.py:69` pins via `expiry_datetime_utc`; both need the OG date substituted, not just a date swap).
- **Also:** the new red test at `:329-333` is added to `test_rithmic_feed.py` beside `test_resolve_option_expiration_uses_third_friday`, a test whose name asserts the opposite behaviour. That test must be renamed and its value corrected in the same green commit, and the plan does not say so.
- **Fix:** list all five tests with their corrected expected values (OGJ6 2026-03-26, OGM6 2026-05-26 with the same walltime the test already wraps, OGV6 2026-09-24), rename `test_resolve_option_expiration_uses_third_friday`, add the two missing files to **Files**, and change the verify line to "exactly these five tests change state and nothing else in the suite does". Extend 3.13 to cover all five edits.

### B2. Step 2 test 2 cannot pass under step 2's own anti-goal, and the semantics map has no reachable input (`:424-463`)

- **Claim:** test 2 "the day after Thanksgiving 2026 resolves `EARLY_CLOSE` with a non-`None` local time"; anti-goal "Do not change what dates the generator produces"; test 3 "a date the generator does not produce and the map does not name resolves `UNKNOWN`".
- **Verified:** `_get_us_holidays` (`contract_calendar.py:170-232`) produces 10 full-closure dates for 2026 and no early-close dates (2026-11-27 is not in the set). The map is keyed by NAME (`:442`) and names come from the generator (`:438`). So the day after Thanksgiving is a date the generator does not produce, which test 3 says resolves `UNKNOWN`, which makes test 2 fail. Tests 2 and 3 are mutually exclusive under the anti-goal.
- **Also unspecified:** where names come from at all (the generator computes dates by rule with no name attached; "gains names" means a name per rule, which is new code the step does not describe); the name scheme (`"Christmas Day"` vs `"christmas"`) that both the generator and the map must agree on; the early-close TIME, which adjudication §7 lists as unsourced and which differs by product (CME equity index 12:15 CT vs COMEX metals 12:30 CT on the same half day); and that a name-keyed table already exists at `products/cme_holidays.py:24` (`CME_HOLIDAY_NAMES: dict[date, str]`) and is bound on every product at `products/{gc,es,nq}.py` as `MarketHoursSpec.holiday_names`, so step 2 builds a second name table beside one nobody mentions.
- **Also wrong:** "update its two callers" (`:438`). Measured: one caller, `_is_business_day` at `:167`.
- **Failure scenario:** the implementer, forbidden from extending the generator and needing test 2 green, adds early-close dates to the semantics map keyed by date, which is exactly the shape 3.2/3.3 rejected, or hardcodes 2026-11-27 in the test and marks it xfail.
- **Fix:** decide and write down: (a) the generator produces full closures AND early closes, each with a canonical name, with the anti-goal narrowed to "do not change which full-closure dates it produces"; (b) the early-close time is a per-product fact carried on the product spec, not in the core map, or is `UNKNOWN` until sourced, in which case test 2 asserts `EARLY_CLOSE` with `None` time and a reason; (c) what happens to `CME_HOLIDAY_NAMES` (superseded and deleted, or the new map's source). Add a premise row for the existing name table.

### B3. The spine's ledger contents have no step, so step 8 has nothing to render (`:467-533`, `:680-728`, `:732-776`)

- **Claim (spine, `:32`, 3.4, 3.5):** 20-session clock-matched baseline, minimum 12 eligible, volume ratio is the headline, actual count shown, gamma ratio `None` past `front.settles_utc`. Design Q3 (`design-fable.md:129-131`): EXPIRY needs `front.volume_ratio`, `front.settles_utc`, rank r of N; BLOCK needs `largest` (DTE 1+ largest-OI block), `largest.oi_share`, `largest.matches_rule`; GC FRIDAY needs `weekday` and `session`.
- **What the steps build:** step 3's output (`:484-493`) is per-block totals and shares plus a front pointer; no baseline, no ratio, no `n_sessions`, no `rank`, no `settles_utc`, no `largest`, no `matches_rule`. Step 7's fields (`:704-706`) are front date, root, DTE, holiday semantics and cash close, "Nothing else". No step reads 20 prior sessions from the repository, which a pure function over the current chain (step 3's own framing) cannot do. `weekday` and `session` appear in no step.
- **Failure scenario:** step 8's implementer reads "three fact lines rendered from step 7's facts", finds step 7 carries none of the inputs the design's line templates need, and either invents the templates from the field they have (an EXPIRY line with a date and a DTE and no ratio, which is a different product) or reaches into the repository from the digest renderer. Success criteria 1.2 pass either way; nothing in 1.2 names the ratio.
- **Fix:** add a step between 5 and 7 (or split 3) that (a) defines the baseline read (which table, which clock-match tolerance, one snapshot per session, the 12-eligible rule, positive-median rule), (b) computes `volume_ratio`, `rank`, `n_sessions`, `settles_utc` per front, and `largest` with `matches_rule` against `calculate_option_expiry`, and (c) says where it runs (engine, since it needs the repository, or the snapshot writer). Add `weekday`, `session` and `next_monthly_termination_dte` to step 7's field list. Add a success criterion that a GC brief carries an EXPIRY line with a ratio and a count.

### B4. Step 3 exposes the 0DTE OI share it forbids, and test 5 cannot detect it (`:484-513`)

- **Claim:** every block carries "the block's share of total open interest across all blocks" (`:490`); "Never compute or expose the 0DTE open-interest share" (`:499`); test 5 asserts "the returned structure exposes no 0DTE OI share field at all" (`:512-513`).
- **Verified:** GC carries a same-day expiration on 92.9 percent of weekdays before 17:30 UTC (`options-history.md:601`), so the front block is the 0DTE block on most days, and its `oi_share` field IS the 0DTE OI share under a generic name. Test 5 as written looks for a field named for 0DTE, finds none, and passes; the mutant "expose the 0DTE OI share" is a no-op because it is already exposed. The spine's own contract (`design-fable.md:63-160`) avoids this: `front` carries no OI share by type, and OI share lives on `largest`, which is DTE 1+ by construction.
- **Also undefined:** the front tie rule. Test 1 builds two blocks with the same expiration and different roots; test 2 says front is "the earliest". Earliest of a tie is unspecified, and "earliest" after the front settles (past `settles_utc`, a field that does not exist here) is unspecified.
- **Fix:** match the spine's shape: `oi_share` is a field of `largest` only, computed over DTE >= 1 blocks; `front` carries volume fields and `settles_utc`, never an OI share; test 5 asserts `front` has no OI attribute and that `largest` is never the 0DTE block even when that block holds the most OI. State the tie rule (rank by expiration, then by root order, or refuse ties).

### B5. Step 8's `GC FRIDAY` warning is wrong-directional and its fallback is refuted (`:752-756`, `:766-767`, `:774-775`)

- **Claim:** "`GC FRIDAY` is a trap ... Never infer that a date is a monthly termination from its weekday ... Derive it from ... `calculate_option_expiry`, or from the listing size (P28: 160 strikes against 32), and never from `weekday() == 4`." Test 5 and the second mutant test a monthly classifier.
- **Verified:** the design's `GC FRIDAY` condition is "`weekday` is Friday and `session` is NEW_YORK before 14:00 ET" (`design-fable.md:131`, `:146`); it reports a measured activity prior about Fridays and has nothing to do with monthly termination. `weekday() == 4` is its trigger. The plan's warning forbids the trigger and redirects the line to a question (is today a monthly termination) that belongs to BLOCK's `matches_rule`.
- **Measured, listing size:** on the latest GC snapshot (2026-09-08 15:30 UTC) distinct strikes per expiration are **80** for 09-08, 09-09, 09-10, 09-11, 09-14 (the near-week dailies) and **80** for 09-24 and 10-27 (the monthlies), against **16** for 09-15 to 09-22. P28's "160 against 32" counts call and put rows and compares monthlies with far-week dailies only. Listing size does not separate a monthly from a near-week daily; 4.1 item 4 (`:952-954`) says exactly this and step 8 contradicts it.
- **Failure scenario:** the implementer builds an `is_monthly` classifier off strike count, it fires on every near-week daily, and BLOCK reports "monthly" on Monday for Tuesday's daily. Test 5 (feed a Thursday termination) passes.
- **Fix:** rewrite the warning: `GC FRIDAY` IS weekday-and-session gated by design; the monthly question is BLOCK's `matches_rule`, answered only by `calculate_option_expiry` (and `calculate_expiry` for quarterlies), never by listing size. Replace test 5 with `test_block_line_muted_when_largest_disagrees_with_the_rule` and `test_gc_friday_absent_outside_new_york_morning`. Correct P28's unit (rows, not strikes) and drop P29's listing-size clause.

### B6. Step 6's threshold compares an undefined quantity against a constant that gates a different population (`:645-655`, 3.9 `:232-239`)

- **Claim:** "When the ledger's overall open-interest coverage is below the threshold ..."; 0.20 "taken from the engine's existing `OI_COVERAGE_FALLBACK_THRESHOLD` so the codebase carries one number".
- **Verified:** `OI_COVERAGE_FALLBACK_THRESHOLD = 0.20` at `engine.py:70` is a class attribute applied at `:497` to `structural_oi_avail / structural_avail_total`, the DTE >= 2 subset (`:492-497`), not to the overall `oi_coverage` at `:584`. The two numbers answer different questions, so mirroring the literal does not give the codebase "one number". The ledger's "overall open-interest coverage" is not defined anywhere in the plan: by weight (the engine's rule, P13), by strike count, by block, over all quotes or classified quotes only. The engine already has `oi_coverage` in hand when step 5 calls the ledger; the plan does not say whether to pass it in or recompute it.
- **No premise row** carries the constant; 3.9 attributes it to P14, whose claim is the DTE weight rule. A load-bearing constant with no row is a blocker under the plan rule.
- **Failure scenario:** two implementers produce two gates: one recomputes coverage by strike count over every quote (0DTE included, where OI is structurally stale, so the gate fires on healthy mornings), the other passes the engine's weight-based figure through. Tests 1 to 3 pass for both.
- **Fix:** define the input as the engine's `oi_coverage` value passed into the ledger function (one computation, one basis), add the constant's row, and state in 3.9 that the engine constant gates the structural subset and the ledger gate gates overall coverage, sharing a starting value rather than a meaning.

### B7. Step 10 names no mechanism an implementer could build, and its tests are unwritable without one (`:832-887`)

- **Claim:** category 1 "the model never types a digit. Values are rendered by code and substituted into the prose by the code, bound to their subject"; category 2 "extract the claimed state and compare it to the directive"; category 4 "reject prose that declares a lean opposite to the directive's bias". Test 3 rejects "a correct number attached to the wrong thing".
- **What is missing:** the placeholder grammar the model writes (`{front_dte}`? `[[value:front_dte]]`?); what the substitution table is keyed by; what "bound to its subject" means operationally, since if the model writes placeholders and code substitutes them, test 3's failure mode needs a rule about which words may sit next to which placeholder, which is text analysis over prose; how a state claim is extracted from free prose with no lexicon given and no structured output required (the plan bans regex "as a suppression or validation mechanism" at `:131`, and category 1's digit check and category 2's extraction are both validation over prose); the lean lexicon for category 4; and the validator's input signature (prose, directive, bound-value table, what else) and output (accept/reject with reason).
- **Verified conflict:** 1.3 (`:131`) bans regex for validation; step 10 requires "Reject prose containing a numeral the code did not place", which is a scan over generated prose. Either 1.3 is overbroad or category 1 is unenforceable; the plan cannot mean both.
- **Failure scenario:** the implementer resolves the missing grammar by having the model return JSON (`{"state": "...", "lean": "...", "prose": "..."}`) and validates the JSON, which is the constrained-output shape 0.2 says was rejected for category 3 but not for 1 and 2; or resolves it by regex over prose. Both pass the seven tests, and the two are different products.
- **Fix:** specify the model's output contract (recommended: structured output with an enumerated `state` and `lean`, free `prose` carrying named placeholders only; the validator checks the enums against the directive, rejects any digit in `prose`, rejects any placeholder not in the bound table, and substitutes after acceptance). Narrow 1.3 to "no regex that edits or strips prose; a digit scan that rejects is validation and is allowed". Give the validator's signature.

### B8. Success criteria 4 and 5 are false by construction, criterion 6 is circular, and nothing in 1.2 gates the headline (`:113-124`, `:810-811`)

- **Criterion 5:** "A brief generated with the narrative flag off is byte-identical to the same brief at `df7beb31`." Step 8 adds three fact lines to the digest unconditionally (`:734-736`, `:745`), so after step 8 no brief is byte-identical to `df7beb31` with the flag off. Step 9 test 1 (`:810-811`) restates the same impossible claim as "byte-identical to today's output" and calls it "success criterion 5 and the regression guard for the whole task". The real anti-goal (the directive's fields do not move) is step 8 test 4, and criterion 5 should say that.
- **Criterion 4:** "`alembic upgrade head` reaches `0046`". Step 11 adds `0047` (`:896-901`). After step 11, head is `0047` and criterion 4 is false; step 11's own verify (`:930-932`) downgrades to `0046`, not `0045`.
- **Criterion 6:** "prose whose every numeral was rendered by code" is checked by the validator that step 10 builds, which is the thing under test.
- **Missing:** no criterion says a GC brief carries an EXPIRY line with a ratio and a count, or that BLOCK is muted when `matches_rule` is False, or that B3's `cash_session` exists. The task can close with the headline unbuilt.
- **Fix:** criterion 4 reads `0047` and round-trips `0045`; criterion 5 reads "with the flag off, `MechDirective`'s 16 fields other than `digest_text` are identical to `df7beb31` for the same inputs, and `digest_text` differs only by the three fact lines"; criterion 6 names an independent check (a fixture prose with a typed digit is rejected end to end through the orchestrator, not through the validator alone); add criteria for the EXPIRY ratio, the BLOCK mute, and B3.

### B9. The ledger never reaches the persisted row, and the round-trip test is green anyway (`:567-575`, `:599-616`)

- **Claim:** step 4 adds `expiration_ledger=snapshot_data.get("expiration_ledger") or None` to the repository insert; step 5 adds `"expiration_ledger":` to the engine's result dict at `"oi_coverage": oi_coverage,`.
- **Verified:** the repository's `snapshot_data` is built by `_build_snapshot_data` (`engine.py:311-340`), which projects named keys from the computed dict and is called at `:1243`. It does not pass unknown keys through, so the persisted row's `expiration_ledger` is NULL forever unless `_build_snapshot_data` is also edited, and neither step names it. Step 4's round-trip test writes a hand-built dict straight to the repository and passes. In-process, `self._latest_snapshot = snapshot` (`:203`, `:1327`) is the raw computed dict, so `ctx["options"]` (via `context_engine.py:229` and `mech_inputs.py:290`) would carry the ledger while the table never does. Deliverable A says "on the options snapshot row".
- **Also unspecified:** JSON serialisation of the ledger (frozen dataclass with `date` keys, `None` shares, floats) into a JSONB column; who calls `asdict`/`to_json`, and what the versioned envelope's top-level shape is (`{"schema_version": 1, "front": ..., "blocks": [...]}` or otherwise). Step 4's test cannot pin a shape the plan has not given.
- **Fix:** step 5 also adds `"expiration_ledger": snapshot.get("expiration_ledger")` to `_build_snapshot_data` and its red test asserts the ledger appears in the dict `_run_pipeline_blocking` returns as `snapshot_data`, not only in `snapshot`. State the serialised shape and the version key in step 3.

## MAJORS

### M1. Step 9 leaves provenance, prose placement and provider stamping to the implementer (`:800-806`)

`brief_producer` is derived at `orchestrator.py:2743-2747` from `brief_result.provider == "mech"`. Step 9 says "carry the directive forward explicitly" and names no field, no edit to `:2743-2747`, and no value for `provider`/`model` on the narrative result. It also does not say where the prose goes: `content = digest_text + "\n\n" + directive_block` today (`:2172-2205`); does narrative prose replace `digest_text`, precede it, or replace `content` wholesale with `directive_block` kept verbatim? The staging write at `:2393` reads the same result. Three different briefs satisfy step 9's five tests. **Fix:** name the field (`BriefResult.directive: MechDirective | None` or the existing artefact), state that `directive_block` is emitted verbatim after the prose, state `provider=<llm>` and `model=<llm>` with `brief_producer` read off the artefact, and edit `:2743-2747` in this step.

### M2. Step 9 ships an LLM branch with no validator in front of it, then step 10 builds the validator (`:779`, `:832`)

1.1 says each step ships independently green. Step 9 green and flag on routes unvalidated prose to the trader. Default-off saves production, but the order inverts the dependency. **Fix:** build the validator (step 10) first with a defined contract, then wire the branch (step 9) to call it; or make step 9's branch reject everything until step 10 lands and say so.

### M3. Step 11 omits the call site that populates the envelope (`:895-899`)

The staging row is written from `orchestrator.py:2393` through `signals/repository.py:930-990`. The envelope's contents (accepted/rejected, reason, provider failure, target declaration) are known only inside step 9's branch, so step 11 must edit the orchestrator; its **Files** list names the repository "or wherever the staging row is written" and not the orchestrator. Tests 2 and 3 (rejection and provider failure both write a row) cannot be written against the repository alone. **Fix:** add `ai/orchestrator.py` to step 11 and name the branch that assembles the envelope.

### M4. Step 7 contradicts itself on the close fields, and B3 is dropped (`:702-706`, `:714-715`, `:39`)

"Fields: ... and the cash-session close. Nothing else." Test 3 asserts "both exist" (cash close and index-options close) and mutation collapses "the two close fields into one". There is one close field in the list. Separately, 0.1 B3 (`:39`) is `cash_session` on `MarketHoursSpec` (09:30 to 16:00 ET) with `signal_capture.py` migrating to it; no step builds it, no deliverable letter covers it, and step 7's "cash-session close" reads it from nowhere. **Fix:** step 7's field list carries `cash_close_et` and `index_options_close_et` (the latter `None` for GC with a reason); add B3 as its own step before 7, or state that it is dropped and why.

### M5. Step 5's mutant is equivalent (`:625-626`)

"Move the ledger call inside the pass 1 loop so it sees partial records." If the call sits after `records.append` and reassigns each iteration, the last iteration computes over the complete list and the result is identical; the test cannot fail. **Fix:** mutate at the seam: drop the last record before the call, or key the ledger by expiration only, and assert the returned snapshot's front changes.

### M6. Root extraction is defined for one provider, and the key's date rule is missing (3.1 `:198-200`, `:602`)

"The root comes off the quote symbol." `_root_of` at `nats_options_feed.py:247` parses Rithmic symbols; CBOE quotes for ES/NQ carry `_SPX`/`_NDX`-style symbols and the plan does not say what their root is (`SPX`? `SPXW`? the translated future?). `OptionQuote.expiration` (`types.py:19-43`) is a `datetime` carrying a settlement walltime; the key is `(expiration_date, root)` and the `.date()` rule (UTC date, ET date) is unstated; 17:30 UTC settles are safe, but the rule still has to be written for the test to pin it. **Fix:** name the root function per provider, or key CBOE blocks by expiration alone with `root=None` and say so; state `.date()` on the UTC datetime.

### M7. Step 8 test 4 checks 7 of `MechDirective`'s 16 fields (`:745-747`, `:763-765`)

`MechDirective` (`mech_directive.py:308-331`) has `regime, bias, conviction, primary_p, dimensions_aligned, invalidation, squeeze_watch, alt1_bias, alt1_p, alt1_activation, alt2_bias, alt2_p, alt2_activation, rules_fired, digest_text, directive_block`. A fact line written into `directive_block` (the text the trader reads and `parse_brief_directive` parses) or into `alt1_activation` or `rules_fired` survives test 4 and R1's mitigation. **Fix:** test 4 compares every field except `digest_text`, and asserts `digest_text` differs only by the added lines.

### M8. P21 and 3.9 rest on a "defect" the record does not support, and the recalibration trigger has no owner (`:167`, `:232-239`, `:635-639`)

Measured this session: GC `oi_coverage` is 0.000 for every snapshot 04:00 to 13:30 UTC on 2026-09-08 and **0.988 at 14:00 UTC**; ordinary days show one zero at 22:00 UTC, outside P20's window (so P20 holds). A fault that self-heals at 14:00 UTC is not "a roll or a subscription fault [that] looks identical from here" (P21): those do not self-heal. P20's control population is ordinary weekdays; P17's population is the morning after a full-closure holiday, and no post-holiday morning exists in the coverage data (spans 07-08 to 09-08; 07-06 has no rows; 06-22 is NULL), so the healthy case for P17's own query is unknown, which is the absence rule (AGENTS.md) applied. `tasks/mech-calendar-opex-2026-09-07.md:541` already records the cash-open OI republish hypothesis for this exact symptom, and P21 does not list it (diagnose Phase 0). No diagnosis task exists, so "the close of the GC open-interest diagnosis" is a trigger nobody will fire. The gate (H) is still right on its own reasoning. **Fix:** P21 lists the republish hypothesis first and cites the 14:00 UTC recovery; the trigger becomes "the first measured post-holiday morning" (2026-11-27 or 2026-12-28), with a named owner; 4.1 item 3's `Dnnn` row carries it.

### M9. Flag names and settings location are unnamed, twice (`:793`, `:737-738`)

Step 9: "A new boolean, defaulting to `False`, on the existing settings object." Step 8: AM SETTLED "behind a flag defaulting to off". `AIConfig` (`config.py:296-375`) has env prefix `AI_`. Two implementers pick two names; step 8 test 2 and step 9 tests 1 and 2 cannot be written without them, and `.env.example` needs the line. **Fix:** name both (`AI_NARRATIVE_ENABLED`, `AI_AM_SETTLED_LINE_ENABLED`) and the field on `AIConfig`.

### M10. Step 7 test 4 conflates two independent absences (`:716-717`)

"A context with no ledger yields `None` facts." Holiday facts do not depend on the ledger; a missing ledger should null the expiration facts and leave the calendar facts populated, or the test pins the wrong degradation. **Fix:** test 4 asserts `front_expiration is None` with a reason and `holiday_semantics` still populated.

## MINORS

- **m1** P32 (`:178`): `contract_calendar.py:675` is `MONTH_CODE_TO_NUM[month_code]`, not `NUM_TO_MONTH_CODE`; two uses (`:337`, `:410`), not three. The conclusion (the map exists, use it) stands.
- **m2** P17/P18 (`:163-164`): "0 of 1,312 strikes" and "4,499 of 5,396" are per-snapshot row counts summed over the window, not strike counts; the ratio is right, the unit is not.
- **m3** P24 (`:170`): evidence says "read against the derivation" without citing it; it is `orchestrator.py:2743-2747`.
- **m4** Paths that do not exist: `tests/core/` (step 2 creates the directory; fine, but say so and note the directory default is small), `tests/options/test_options_repository.py`, `tests/options/test_options_engine.py`, `tests/ai/test_mech_inputs.py` ("or nearest" saves each, but three of four named anchors being absent is a pattern).
- **m5** 4.1 item 4 (`:951`): ledger entry **8.54 already exists** at `docs/market-dynamics-ledger.md:7052`, "A gold monthly option NEVER terminates on a Friday, and the modal day is Tuesday", committed `2a554af0`. Writing 8.54 again double-allocates the number; the item should read "confirm 8.54 covers P28/P29 or append 8.55".
- **m6** Step 2 (`:445-446`): `structlog` is imported directly in 6 modules; 88 use `logging.getLogger(__name__)` through `core/logging.py`. Say "the module logger convention with a stable event key", not `structlog` by name.
- **m7** Step 9 (`:819-820`): `tests/fakes/` holds `nats_client`, `ws_connection`, `monitoring_db`; there is no LLM or provider fake. The implementer writes one, and §12 then requires a contract test against the real provider interface, which the plan does not budget.
- **m8** Step 4 (`:568-570`): the `or None` idiom is at `repository.py:124`, nine lines below `:115`, not "two lines down". Trivial, but the anchor is what the implementer searches for.
- **m9** Step 10 test 6 note (`:883-886`): "mutation will never touch it" is contradicted by the plan's own mutant 3 (`:880`). The accepting arms are tests 2, 4, 6 and 7. The mutant that matters and is missing from the list is accept-everything, which tests 1, 3 and 5 kill. Rewrite the note; keep the test.
- **m10** 2.1's first bullet (`:183-187`) is right that the live path is unmeasured; note for the implementer that `products/base.py:241` (`monthly_expiration`) has **zero** callers in `src/` (grep `.monthly_expiration(` returns nothing), so of P9's three callers only `adv_fetcher.py:458` and `resolve_option_expiry_datetime` (`config.py:204`, reached from `nats_options_feed.py:1550-1566`'s fallback) can carry the corrected value anywhere.

## Refuted, with the reason

- **R1** "Step 1 also breaks `test_resolve_expiry_falls_back_to_heuristic`." Refuted: the test computes its expected value through the same function, and the measured run did not fail it (not among the five).
- **R2** "P20 is contradicted by a daily GC zero." Refuted: the daily zero is at 22:00 UTC, outside P20's 04:00-11:00 UTC window; P20 holds as stated.
- **R3** "The lazy import in step 1 risks a cycle." Refuted: `contract_calendar.py` imports stdlib only, so the delegation introduces no cycle in either direction; the lazy import is harmless and the warning at `:364-366` is over-cautious rather than wrong.
- **R4** "P9 is wrong." Refuted: three callers in `src/` is correct. The defect is step 1 using it to bound the test blast radius, which is B1, not the row.
- **R5** "Criterion 1's pass-count gate is unsatisfiable because five tests are rewritten." Refuted: rewriting keeps the count; the gate is satisfiable.
- **R6** "A flag on `mech` trips the P22 cross-validator." Refuted: the validator reads `brief_mode` only; a flag cannot reach it. 3.6 is correct and is one of the plan's best decisions.

## What the plan gets right

The spine is faithfully transcribed and closed to relitigation (0.1, 0.2). 3.6 (flag, not a fourth mode) is correct and the reason given is exactly right. 3.13's handling of the step 1 assert edit under `pin-the-defect` is correct. 3.11's category table and the correction behind it are the most important paragraph in the document and should survive any rewrite. The two-half shell preflight, `--no-cache`, red-then-green per step, the JSONB nullable constraint carried from `inputs_json`, the "re-run step 3's mutants after step 6" instruction (a guard added in front revives mutants), and 5.3's list of the six live paths are all right and need no edit. 0.3's finding that `opus-planner` has no shell is verified (`.claude/agents/opus-planner.md:6`). Premise rows P1 to P8, P10 to P16, P19, P22, P23, P25 to P27, P31 and P33 are correct as labelled.

## Open questions, neither confirmed nor refuted

- P30 (the 120 s timeout on a wide join) was not re-run; the bounded replacement is the one this review used.
- Whether the operator wants the early-close TIME sourced now (a CME notice per holiday) or carried as `UNKNOWN` until sourced; B2's fix needs that ruling and it is a product decision.
- Whether the baseline read (B3) belongs in the engine (it has the repository) or in a snapshot post-processor; a coding decision, but it changes which step the fix lands in.

## What I verified, and how

- Step 1 blast radius: pytest plugin monkeypatching `resolve_option_expiration` in `options.feeds.config` and `options.uoa.adv_fetcher` with the plan's exact delegation, full suite `PYTHONPATH=src python -m pytest tests -q -p patch_plugin -p no:cacheprovider -rf`: `5 failed, 7777 passed, 1 skipped, 26 deselected in 258.94s`, failing tests listed under B1.
- GC listing per expiration: psql on the latest GC snapshot (2026-09-08 15:30:34 UTC), `count(distinct strike)` grouped by expiration: 80 for 09-08 to 09-14 and for 09-24 and 10-27; 16 for 09-15 to 09-22.
- GC `oi_coverage` by snapshot on 2026-09-08 (zero 04:00 to 13:30 UTC, 0.988 at 14:00 UTC) and on ordinary days (one zero at 22:00 UTC); no post-holiday morning in the coverage data.
- Source anchors opened with `Read`: `engine.py:70`, `:296-340`, `:440-584`, `:1197-1253`; `repository.py:104-125`, `:201-204`; `mech_directive.py:245-283`, `:306-331`, `:978-1076`; `mech_inputs.py:280-360`; `orchestrator.py:2160-2209`, `:2736-2775`; `config.py:296-375`; `contract_calendar.py:155-232`, `:547-587`; `options/feeds/config.py:78-214`; `products/base.py:20-76`, `:232-251`; `products/cme_holidays.py`; `types.py:19-43`; `booksmart_data_models.py:286-337`, `:414-472`; the four pinned test files at the lines cited; `design-fable.md:63-160`; `options-history.md:601`; `opex-2026-09-07.md:462-541`.
- Greps: `resolve_option_expiration` (three `src/` callers), `_get_us_holidays(` (one caller), `.monthly_expiration(` (zero callers), `CME_HOLIDAY_NAMES|holiday_names`, `structlog` vs `logging.getLogger`, `8.54` in the ledger, `92.9` in the design docs, `tests/fakes/*`.
- Not checked: P30; the CBOE quote symbol format at runtime (M6 is analytic, traced against `_root_of` and `OptionQuote`); the exact early-close times per product (B2 reports them as unsourced, which is the finding).

## What must change for this to pass

1. Step 1: five tests in four files, with corrected values and the rename; verify line rewritten (B1).
2. Step 2: resolve the test 2 / test 3 / anti-goal contradiction; source or `UNKNOWN` the early-close time; decide the fate of `CME_HOLIDAY_NAMES`; fix the caller count (B2).
3. A new step for the baseline, `volume_ratio`, `rank`, `n_sessions`, `settles_utc`, `largest`, `matches_rule`, `weekday`, `session`; step 7 and step 8 rewritten to consume it; a success criterion for the EXPIRY ratio (B3).
4. Step 3: OI share on `largest` (DTE >= 1) only, never on `front`; tie rule; serialised shape and version key (B4, B9).
5. Step 8: `GC FRIDAY` described and tested as the weekday-and-session activity prior it is; monthly identification only by rule; listing-size clause removed; P28's unit corrected (B5).
6. Step 6: the gated quantity defined as the engine's `oi_coverage` passed in; premise row for the constant; 3.9 corrected on what the engine constant gates (B6).
7. Step 10: the model output contract, validator signature and lexicons written down; 1.3 narrowed so a rejecting digit scan is legal (B7).
8. 1.2: criterion 4 reads `0047`, criterion 5 restated as field identity plus digest delta, criterion 6 made independent, criteria added for EXPIRY, BLOCK mute and B3 (B8).
9. Steps 4 and 5: `_build_snapshot_data` edited and tested (B9).
10. Majors M1 to M10 folded in as the steps are rewritten; the order 10-then-9 (M2) and the orchestrator in step 11's files (M3) are the two that change the sequence.

## Interim log kept from the first pass (nothing deleted)

### Premise rows verified clean (command or file:line, this session)
P1 (alembic head 0045, `ls` + grep), P2 (`config.py:128-135`, executed: 2026-10-16), P3 (`contract_calendar.py:547-587`), P4 (docstring `:561-564`; executed Q->2026-07-28, V->2026-09-24), P5 (executed both), P6 (`test_gc_monthly_candidates.py:65-80`), P7 (signatures via `inspect`), P8 (`:210-214`), P9 (three src callers confirmed by grep), P10 (`:170-232`, returns `set`, 10 dates for 2026), P11 (`:158-159`, `:173`), P12 (`engine.py:458-490`), P13 (`:476-483`, `:542`), P14 (`:500-510`), P15 (model `:414-447` matches `information_schema` exactly), P16 (`information_schema`: no root column), P19, P20 (with the 22:00 UTC caveat under R2), P22 (`config.py:362-365`), P23 (`orchestrator.py:2172-2205`), P24 (derivation is at `orchestrator.py:2743-2747`, which the row does not cite), P25 (`:323-325`), P26, P27, P31 (`opus-planner.md:6`), P33 (`config.py:338`).

### Premise rows with a defect
- P32: `:675` is `MONTH_CODE_TO_NUM[month_code]`, not `NUM_TO_MONTH_CODE`. Two uses (`:337`, `:410`), not three. Minor (m1).
- P9 is true of `src/` and is used in step 1 as if it bounded the test blast radius. It does not (B1).
- P17/P18: units are rows per snapshot summed, not strikes (m2).
- P21: omits the republish hypothesis already in `opex-2026-09-07.md:541` and does not carry the 14:00 UTC recovery (M8).
- P28: "160 strikes" is 160 rows (80 strikes per side), and the near-week dailies carry the same count (B5).
- P29: the listing-size clause is refuted by the P28 re-measure (B5).
- Missing row: `OI_COVERAGE_FALLBACK_THRESHOLD = 0.20` at `engine.py:70`, applied at `:497` to the structural subset (B6).
- Missing row: `CME_HOLIDAY_NAMES` / `MarketHoursSpec.holiday_names` already exist (B2).

---

## Adjudication by the main session, 2026-09-08

**Verdict accepted in full: REJECT.** All 9 blockers, all 10 majors and all 10 minors are accepted.
All 6 refutations are accepted as refuted. Nothing in this report is overturned.

### Independently re-verified before accepting, because three findings carry most of the rework

I did not take these on the report's word. Each was opened here, in this session, after reading the
report and before accepting it.

| Finding | What I read | Verdict |
|---|---|---|
| **B9** ledger never reaches the row | `engine.py:311-340`. `_build_snapshot_data` is a **dict literal projecting 17 named keys**. An `expiration_ledger` key on the engine's result dict is dropped on the floor. | **Confirmed.** Worse than the report says in one respect: step 4's round-trip test writes a hand-built dict directly to the repository, so it stays green forever while the column is NULL in production. That is the contained-seam blindfold, and my own plan built it. |
| **B6** the 0.20 gates a different population | `engine.py:492-497`. The **code's own comment** reads `Safety valve (DTE>=2 structural subset only)`, and the ratio is `structural_oi_avail / structural_avail_total`, not the `oi_weight_total / all_weight_total` computed at `:542`. | **Confirmed.** My 3.9 claim that mirroring the literal gives the codebase "one number" conflated two quantities that share a value and answer different questions. |
| **B2** a second name table | `products/cme_holidays.py:24` defines `CME_HOLIDAY_NAMES: dict[date, str]`; `gc.py:62`, `es.py:79` and `nq.py:77` all bind it as `MarketHoursSpec.holiday_names`; `base.py:96` consumes it. | **Confirmed.** Step 2 would have built a second name-keyed holiday table beside a live one, which is a "replace, do not accumulate" violation as well as a missing premise row. |

### Two findings that converge with work done independently in this session

Worth recording because agreement reached from two directions is stronger than either leg alone, and
because both arrived after the reviewed commit.

- **B5's listing-size refutation** and **ledger entry 8.54** (`2a554af0`) reach the same correction
  from different data. The reviewer measured the live chain, finding near-week dailies carry the same
  80 strikes per side as the monthlies. 8.54 retired the same claim on the grounds that the 160-vs-32
  comparison confounds listing depth with contract type, because the 32-strike weeks are **far**
  weeks. Same conclusion, and it kills P29's listing-size clause twice over. Listing size is not a
  monthly discriminator; `calculate_option_expiry` is.
- **M8's recalibration point** is now better supported than when it was written. GC recovered at
  14:00 UTC, and the 30-day frequency splits into two populations: ten days carrying a single benign
  22:00 UTC snapshot at the CME settlement break, and two days (2026-08-21 Friday, 2026-09-08 Monday)
  carrying an extended morning block that self-heals near the US cash open. Recorded at `acef0a38`.
  This **strengthens** deliverable H rather than weakening it: the fault recurs and lasts hours, so
  the gate is needed; and on this sample a 0.20 threshold separates the two populations cleanly, with
  every ordinary weekday at 0.985 to 1.000 and both episodes at 0.000.

### Which findings cost the most, ranked by rework rather than by severity label

1. **B3** is the one that justifies the verdict on its own. The spine says the volume ratio is the
   headline; no step computes it, no field carries it, and no criterion gates it. An implementer
   following the plan faithfully reaches step 8 and cannot render the product. Everything else is a
   defect in a step; this is a missing step.
2. **B1**, because it is the only finding backed by running the whole suite (`5 failed, 7777 passed`)
   and it refutes a number I had written into two places from a grep of `src/` callers. A grep over
   `src/` cannot bound a **test** blast radius, and I used it as if it could.
3. **B7**, because step 10 is where the operator's own four-category ruling gets enforced, and the
   plan names no mechanism to enforce it with. The internal contradiction the reviewer found is real:
   1.3 bans regex for validation while category 1 requires a digit scan, which is validation.

### Decisions taken here, so revision 4 does not relitigate them

Under the operator's standing "I'll go with your recommendations for the decisions".

- **The early-close TIME is `UNKNOWN` with a reason, not sourced now** (B2's open question). Sourcing
  a per-holiday, per-product CME notice is a research task with its own evidence bar, and it is not
  on the path to the headline. `EARLY_CLOSE` with a null time and a stated reason is honest and
  shippable; a guessed 12:15 or 12:30 CT is a number the code would then render as fact, which is the
  exact failure category 1 exists to prevent. Recorded as a named follow-up, not as a blocker.
- **The baseline read lives in the engine, not in a snapshot post-processor** (open question 3). The
  engine already holds the repository handle and already computes `oi_coverage` in the same pass, so
  putting the baseline anywhere else means a second component acquiring the same dependency for the
  same row. It also keeps B9's fix to one place.
- **Step 10 ships before step 9**, per M2. A step that routes unvalidated prose is not "independently
  green" in any sense that matters, and default-off is a deployment property rather than a
  correctness one.
- **The model returns structured output**: an enumerated `state` and `lean`, plus free `prose`
  carrying named placeholders only. The validator checks the enums against the directive, rejects any
  digit in `prose`, rejects any placeholder absent from the bound table, and substitutes only after
  acceptance. This is the shape B7 recommends, and it is a coding decision. Note for revision 4 that
  0.2 rejected constrained output for **category 3** (interpretation), which this does not touch:
  the prose stays free, only the two enums and the placeholder set are constrained.

### Not accepted as work, and why

Nothing was rejected on its merits. Two items change shape rather than being actioned as written:

- **m5** is already done. Ledger 8.54 was written and committed this session, after the reviewed
  commit, which is why the reviewer found it present. 4.1 item 4 becomes "confirm 8.54 covers P28 and
  P29" rather than "write 8.54", and P28 and P29 are rewritten against it.
- **P30** was not re-run by the reviewer and stays **unverified**, not accepted. It is carried into
  revision 4 with that label rather than being quietly promoted.
