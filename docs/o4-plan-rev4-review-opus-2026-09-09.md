# O4 re-emission split plan - review round 4

**SINGLE LEG review at Opus 5 (1M context), max effort. This is NOT a council verdict.**
Rev 1 and rev 2 each went to a council. Rev 3 went to a two-leg round whose second leg died on a
provider limit. This round is one leg. Do not read it later as a council result.

```
STATUS: complete
LAST UPDATED: EVERYTHING. All three axes complete and written; cull stated; verdict
              given. This `complete` is the last edit of the run, made after the
              verdict was already on disk.
TOOLS: Bash is DEAD on this host, confirmed twice (D484 three-part preflight).
       (1) side-effect probe -> Bash wrote "probe-o4rev4-9f2a-kx71" to a uniquely
           named scratchpad file; PowerShell reports ABSENT. Nothing ran.
       (2) impossible-empty stdout -> Bash `git rev-parse HEAD` returned EMPTY.
           PowerShell answered bc40ad7518d33b87ee82dfc6f9dae7bbf6c72028.
       (3) re-probed after the context break with a fresh unique token
           ("probe-o4rev4-resume-7k3q9"): ABSENT again, `git rev-parse HEAD` empty
           again. Both halves fail, so this is the total no-op mode.
       ALL commands in this report were run through PowerShell 5.1. Files read with
       `Read`, searched with `Grep`/`Select-String`. No claim here rests on Bash.
       The `Edit` tool is also DISABLED for this session, so this file was built with
       `Add-Content` and spliced with `Set-Content`.
SUBJECT: tasks/o4-reemission-split-plan.md at 72c95950 (5,205 lines by
         (Get-Content).Count on the extracted revision)
HEAD AT DISPATCH: bc40ad75. Verified by `git diff 72c95950 bc40ad75 -- <plan>` that
         bc40ad75 changes ONLY the STATUS block (2 hunks, 13 lines). No other commit
         touched the plan file mid-review.
LINE MAPPING: working copy line W >= 593 maps to subject line W+1. All citations are
         against 72c95950, taken from an extracted copy of that revision.
REPORT PATH: `git check-ignore -q docs/o4-plan-rev4-review-opus-2026-09-09.md` exits 1
         (= NOT ignored), and .gitignore:121 un-ignores it by name.
AXIS 1 (blind cold read):      COMPLETE. Steps 0-13 incl. 10b, plus 5 and the working
         notes. Findings A1-1 (+ addendum), A1-2, A1-3, A1-4 written BEFORE leg A's
         rev-3 report was opened.
AXIS 2 (closure audit F1-F10): COMPLETE. 9 CLOSED, 0 NOT CLOSED, 1 CLOSED WRONG in
         part (F3's third sub-claim = A1-3). Both rev-3 blockers closed and both
         re-verified by RUNNING, not by reading the diff.
AXIS 3 (0.8 / RB1-RB7 / s2):   COMPLETE. RB1, RB2, RB3, RB7 fixes RUN verbatim and all
         four work; RB5 and RB6 confirmed (RB6 against a real CSV); RB4 by reading,
         `docker compose cp` being on the deny list. Finding A1-5.
CONFIRMED: A1-1, A1-1 addendum, A1-2, A1-3 (MAJOR), A1-4, A1-5
REFUTED:   13 - R-1 .. R-13, eleven of them killed by running a command
CULL:      19 raw -> 6 verified, 13 refuted
VERDICT:   REJECT. 1 major, 5 minors, 0 blockers. A pass is no blocker AND no major,
           so A1-3 alone forces it. SINGLE LEG at Opus 5 max. NOT a council.
OUTSTANDING: nothing.
```

---

## What I verified by RUNNING, before any finding

Every line below is a plan claim I re-measured myself in PowerShell. They are listed
because a review that only reports defects hides how much of the plan held up, and
because a later round should not re-run them.

| plan claim | where | my measurement | verdict |
|---|---|---|---|
| 46 PowerShell blocks in the file | s0.8 | own extractor over `git show 72c95950:...`, `powershell_blocks = 46`, no unterminated fence | HOLDS |
| block identities b01..b46 | s0.8 | my independent extraction numbers them in the same order and b01/b41/b44/b46 land on the same sites | HOLDS |
| s2 has 104 P-rows, contiguous 1..104, no duplicates | s2 close | body bounded by `^## 2\. Premises` .. `^## Appendix`, `-Encoding UTF8`: `P rows = 104 max = 104 distinct = 104 missing = (none) duplicate = (none)` | HOLDS |
| s2 has 16 R-rows, max 16 | s2 close | same probe: `R rows = 16 max = 16 distinct = 16`, none missing, none duplicated | HOLDS |
| P90 `main.py:5670` is the loop's `save_signal` import | s2.2 | `Select-String`: `5670: from .signals.repository import save_signal as _save_signal` | HOLDS |
| P28 `_low_tier_broadcast_suppressed` at `main.py:805` | s2.2 | `805: def _low_tier_broadcast_suppressed(signal: dict, broadcast_low: bool) -> bool:` | HOLDS |
| P29 `_signal_update_broadcast_suppressed` at `main.py:822` | s2.2 | `822: def _signal_update_broadcast_suppressed(event, broadcast_low: bool) -> bool:` | HOLDS |
| P25/O4-1 delivery block starts `main.py:5799` | s2.2 | `5799: signal["specialist_live"] = True` | HOLDS |
| P30 `on_signal_update` at `main.py:5041` | s2.2 | `5041: async def on_signal_update(event: SignalUpdated):` | HOLDS |
| P32 `_persist_signal_event` at `main.py:1597` | s2.2 | `1597: async def _persist_signal_event(event: SignalUpdated):` | HOLDS |
| P22 `async def main()` at `main.py:2088` | s2.2 | `2088: async def main() -> None:` | HOLDS |
| P1 `_active_signals[signal["id"]] = signal` at `orchestrator.py:1765` | s2.1 | exact line, exact number | HOLDS |
| P13 `get_active_signals` at `orchestrator.py:3933` | s2.1 | `3933: def get_active_signals(self) -> list[dict]:` | HOLDS |
| P12 `_MECH_POSITION_OPEN_GATE` at `orchestrator.py:215` | s2.1 | `215: _MECH_POSITION_OPEN_GATE = "MECH_POSITION_OPEN"` | HOLDS |
| P36/P37/P38 `_PASSTHROUGH_KEYS` at `serializers.py:386`, applied `:429`, `:555` | s2.3 | exactly three hits at 386, 429, 555 | HOLDS |
| P50 `get_latest_signal` at `repository.py:118` | s2.4 | `118: async def get_latest_signal(...)` | HOLDS |
| step 4b "the import block is not edited" (7 names already imported) | step 4b | `repository.py:8` datetime+timezone, `:11` select, `:13` bd_degraded/bd_ready/get_bd_session, `:20` StagingMechDirectiveModel. All seven present | HOLDS |
| P101 six tests at `:11 :17 :22 :27 :32 :37` | s2.7 | `Select-String '^def test_'` returns exactly those six names at exactly those lines | HOLDS |
| P102 SimpleNamespace at `:28 :33`, third at `:39` is the panel test | s2.7 | `SimpleNamespace(` at 28, 33, 39; 39 is `snapshot = SimpleNamespace(` | HOLDS |
| P102 `_low_tier_broadcast_suppressed` never gets a SimpleNamespace | s2.7 | its three call sites are `:14 :19 :24`, all plain dicts | HOLDS |
| P103 the file is 45 lines | s2.7 | `(Get-Content).Count` = 45 | HOLDS |
| P75 both `_signal_update_broadcast_suppressed` arms pass `broadcast_low=False` | s2.7 | `:29` and `:34`, both `broadcast_low=False`, and they are the only two | HOLDS |
| P33 two `SignalUpdated` subscribers, `main.py:1660` and `:5107` | s2.2 | AST over `main.py`: 35 `.subscribe(` calls total, exactly 2 name `SignalUpdated`, at 1660 (`_persist_signal_event`) and 5107 (`on_signal_update`) | HOLDS |
| T7 passes at step 2 "by design" | step 2 | ran T7's exact assertion: `sorted(handlers) == ['_persist_signal_event','on_signal_update']` is True; `_persist_signal_event` body does not contain `_signal_update_broadcast_suppressed` | HOLDS |
| T5 passes at step 2 "by design" | step 2 | ran it: `inspect.getsource(AIOrchestrator.generate_signal)` is 600 lines and contains neither `reemission` nor `directive_run_start` | HOLDS |
| step 2's third tripwire is `found 0` before step 1 | step 2 | AST: `_persist_and_deliver_live_signal` calls = 0 | HOLDS |
| F8's fixed allocator returns `d_mentions = 571`, `highest_existing = 549` | STATUS / b33 | ran the block VERBATIM: `d_mentions = 571`, `highest_existing = 549` | HOLDS |
| the allocator's `\*\*D(\d+)\*\*` regex does not under-report | step 10 | control: 17 D-numbers appear unbolded-only in that file and the HIGHEST is **D220**, far under 549, so the bold-only regex still finds the true maximum. `D550` appears nowhere in `docs/` or `tasks/` except the plan's own note | HOLDS |
| step 8's REWRITTEN SQL compiles at all | step 8a | extracted L3883-3948 verbatim to `lag-new.sql`, ran it read-only through `psql -v ON_ERROR_STOP=1`: **exit 0, 193 lines**, header carries `seconds_since_flip,rule_class,rule_suppressed`. The `m` alias collision between the outer LATERAL alias and the inner `marked m` is legal | HOLDS |
| step 8's verify block, run verbatim over the two REAL csvs | step 8c | `rows_before = 192`, `rows_after = 192`, `shared_ids = 192`, `added_ids = 0`, `run_start_changed = 0`, `has_seconds_since_flip = True`, `has_rule_class = True`, `rule_class_present = 0`, `falsifier_band_rows = 0` | HOLDS |
| STOP S6 ("`run_start` must not move") | step 8c | `run_start_changed = 0` of 192 on live data | HOLDS |
| success criterion 3's falsifier is not vacuous | step 8c | `falsifier_band_rows = 0` measured on a csv that ACTUALLY HAS the column, which is the thing RB6 fixed. Before the fix the same zero was produced by an absent column | HOLDS |
| the new SQL is not a no-op (my own adversarial check, not the plan's) | step 8a | `mins_since_flip_changed = 3 of 192` (id=399 9.8->9.7, id=464 9.4->8.9, id=465 28.7->28.6), so it genuinely measures from a different instant while still leaving `run_start_changed = 0` | HOLDS |
| P67 max lag under the 660 s boundary is 602.403 | s2.5 | `max_under_660 = 602.403227` from the live run | HOLDS |
| P69 the band `[603.0, 792.286)` is empty | s2.5 | `min_at_or_over_660 = 792.285601`, `in_603_660 = 0` | HOLDS |
| P86's cohort share (71/176 = 40.3%) | s2.5 | independent re-measure on today's 192 rows: `first_under_603 = 77`, 77/192 = **40.1%** | HOLDS |
| s0.7's commit-message gate (b01) | s0.7 | ran b01 verbatim over the plan's eight messages: `messages checked: 8   failed: 0` (L2414, 2534, 2973, 3086, 3604, 3765, 4177, 4278) | HOLDS |
| step 8b's locate returns three hits at `:866 :867 :872` | step 8b | exactly those three lines | HOLDS |
| b29 is 5 hits as s0.8 records | s0.8 | 5 | HOLDS |
| b30 is 4 hits as s0.8 records | s0.8 | **3**, at the three lines the row itself lists. See the A1-1 addendum | FAILS |
| RB7 / step 11a runs verbatim, and `[datetime]::Parse` eats docker's 9-digit fraction | step 11a | `env_prod_written = 2026-09-08T20:02:37.3419004Z`, `container_created = 2026-09-07T06:29:11.7738412Z`, `container_started = 2026-09-09T15:55:29.274691251Z`, `image_created = 2026-09-07T06:28:59.158852348Z`, `env_prod_is_older_than_container = False` | HOLDS |
| step 11a's conclusion that the cheap discriminator does NOT clear the stack | step 11a | it is the `False` above: the write time is LATER than every container's create time, so D340's shortcut cannot settle it and the full comparison is required, exactly as the plan says | HOLDS |
| `grep` and `sed` are absent from PATH (rev 4's correction of the rev-3 redaction block) | step 11a | `Get-Command grep,sed` -> NOT FOUND for both; `docker` and `vale` resolve | HOLDS |
| P98's "12 ms" and "12 seconds" after the image build | s2.6 | all three product containers created between **11.7 ms** and **12.6 s** after the image `Created` stamp | HOLDS |
| s5.4's prose `StartedAt` value | s5.4 | drifted: prose says `10:29:09Z`, actual is `15:55:29Z` (an hour before the plan's own commit). Direction and conclusion unaffected, so this is noise rather than a finding | DRIFTED |
| step 7a's arm block prints one node id per line in definition order | step 7a | ran verbatim on `tests/test_broadcast_gates.py`: `arm 1` .. `arm 6`, one per line, definition order | HOLDS |

---

## Findings

### A1-1. MINOR (RAN). s0.8's per-block table mis-sites four of its 46 rows, and one of the four carries a wrong explanation of RB5

**Subject:** s0.8 per-block record, rows `b08`, `b09`, `b12`, `b14` (subject L1022, L1023, L1026, L1028).

**Evidence.** I extracted every ` ```powershell ` fence from `git show 72c95950:tasks/o4-reemission-split-plan.md` and, for each, walked back to its nearest enclosing `##`/`###` heading mechanically rather than by eye. Result:

| block | s0.8 says the site is | the enclosing heading actually is | block's first command |
|---|---|---|---|
| b08 | "step 1b" | **Step 2: tripwires T5 and T7** (`**Verify:**`) | `pytest tests/test_specialist_live_runtime.py` |
| b09 | "step 2 locate" | **Step 3. Red A** | `Select-String tests\signals\test_emission_wiring.py` |
| b12 | "step 2 verify" | **Step 3. Red A** (`Command 1, the two files whose imports do not resolve yet`) | `pytest tests/signals/test_reemission.py tests/signals/test_reemission_repository.py` |
| b14 | "step 3 locate" | **Step 4: green A, the plumbing** | `Select-String repository.py "async def get_latest_signal"` |

The other 42 rows resolve correctly.

**Why it is wrong rather than cosmetic, and this is the half that matters.** Two of the four rows carry an *explanation* that is false because of the mis-siting, not just a label:

- `b08`'s note reads "`tests/test_specialist_live_runtime.py` already exists; **step 1b adds to it**". Step 1b adds nothing to any test file - it replaces a block in `main.py`. The step that appends to that file is **step 2** (and step 5e for T9). Step 1 is the prefactor and its own heading says "**Touches no test file**", so this row contradicts the step heading it names.
- `b12`'s note reads "exit 4, `no tests ran`. RB5. Correct: **step 2 creates those files**". Step 2 creates no file at all; it appends three functions to an existing one. The files that do not exist at that point, `tests/signals/test_reemission.py` and `tests/signals/test_reemission_repository.py`, are created by **step 3** (3a and 3b). The exit-4 result is right; the reason given for it names the wrong step.

**The knock-on, and it is why this is worth a row rather than a shrug.** `RB5`'s own "where" cell reads "**steps 2, 3 and 5**". Step 2's verify is `b08`, which returned `36 passed` at **exit 0**, so step 2 never exhibited RB5 at all. The three blocks that actually returned exit 4 are `b12` and `b13` (both step 3's verify) and `b21` (step 5's verify). So `RB5`'s site list is wrong in one of three entries and silently omits that step 3 produced it twice. A later round auditing "did RB5 get applied everywhere it fires" would look at step 2, find nothing to fix, and have no way to tell whether that is a closure or an omission.

**Refutation attempted.** If the s0.8 labels meant "the step whose text most recently preceded the block" rather than "the enclosing step", `b08` would still be wrong: the nearest preceding bold label to `b08` is step 2's own `**Verify:**`, and step 1b's text ends 230 subject lines earlier. If they meant "the step the block tests the effect of", `b12` would still be wrong: it runs two files step 3 writes, not step 2. Neither reading rescues any of the four.

**What the implementer does wrong.** Nothing directly - s0.8 opens with "Read this section as a RECORD of what rev 4 did, **not as an instruction to you**", and I confirmed no step body cites a `bNN` id (`Select-String 'b0[0-9]|b[1-4][0-9]'` over the step bodies returns only the s0.8 table itself). This costs the next reviewer, which is exactly the grading rev 4 itself gave F5 for the same class of index error.

**Fix.** Relabel `b08` -> step 2 verify, `b09` -> step 3 locate, `b12` -> step 3 verify command 1, `b13` -> step 3 verify command 2, `b14` -> step 4 locate; and correct `RB5`'s "where" cell from "steps 2, 3 and 5" to "step 3 (both verify commands) and step 5".

---

### A1-2. MINOR (READ, refutation RAN). s3's preamble states a premise range that excludes the premise s3 itself cites

**Subject:** subject L1449, s3 opening paragraph.

**The text.** "Premise references in this section are **s2 numbers** (**P1 to P103**, R1 to R16)".

**Why it is wrong.** s2 runs to **P104**, which rev 4 added, and s3 cites it twice: O4-13 at subject L2031 ("the one production call site discards that return (**P104**)") and step 1a at L2232. So the section's own stated range excludes a premise the section quotes. A second instance sits at L193, the rev 1 adjudication map, which describes the current s2 as "now **P1 to P103** and R1 to R16".

**The refuting query, and its result.** If the range statement were merely a historical sentence nobody updated, the file would carry no *current* claim to the contrary. It does: `Select-String 'P1 to P10\d|P1-P10\d'` over the subject returns five range statements, of which **three say 104** (L505, L523, L1338) and **two say 103** (L193, L1449). The three that say 104 include s2's own closing line, `**s2 ends here. P1 to P104 and R1 to R16 above are the premises this plan rests on.**` So the file disagrees with itself, and the correct value is the one I measured independently above (104 rows, max 104).

**What the implementer does wrong.** Very little on its own. The risk is the one AGENTS.md names for this repo specifically: rev 4's own STATUS block warns that "a closure audit enumerating from this paragraph would have scored A24 unaddressed", which is this exact failure one revision earlier. An implementer told at step 1a to check P104 and then told by s3's preamble that s3's premises stop at P103 has a contradiction with no resolution rule, and s0.4 rule 7 ("no step contains a decision") does not cover a contradiction between two pieces of prose.

**Fix.** Two edits, `P1 to P103` -> `P1 to P104` at L1449 and L193. Prefer removing the range from L1449 entirely and pointing at s2's own closing line, since that is the only place the count is measured and it is the one that already moved correctly twice.


### A1-3. MAJOR (RAN). Step 7a's arm-numbering rule resolves T4's two arm citations to the WRONG tests, and its own count check fires a false STOP on T4

**Subject:** step 7a (subject L3794-3813), against O4-13's mutant table rows `M9` and `M9b`
(L2098, L2099) and its test-table row for `T4` (L2067).

**The rule as written.** Step 7a: "O4-13's `killed by` column names arms (`T0 arm 3`, `T3 arm 1`),
and an arm is the **nth test function in definition order** in the file that O4-13's test table
gives for that `T`." It then gives the mechanical procedure and its measured output:

```powershell
$env:PYTHONPATH="src"; $i=0
python -m pytest <the file from the T table> --collect-only -q |
  Where-Object { $_ -match '::' } | ForEach-Object { $i++; Write-Output ("arm " + $i + " = " + $_) }
```

**RAN, verbatim, against `tests/test_broadcast_gates.py`:**

```
arm 1 = tests/test_broadcast_gates.py::test_low_reversal_signal_not_suppressed
arm 2 = tests/test_broadcast_gates.py::test_low_non_reversal_signal_suppressed
arm 3 = tests/test_broadcast_gates.py::test_low_signal_passes_when_flag_on
arm 4 = tests/test_broadcast_gates.py::test_reversed_update_not_suppressed
arm 5 = tests/test_broadcast_gates.py::test_low_target_hit_update_suppressed
arm 6 = tests/test_broadcast_gates.py::test_panel_block_with_age_appends_age_line
```

Step 5a appends T4's five new arms **below** `test_panel_block_with_age_appends_age_line` at `:37`
("Append the five new arms below it"), so after step 5 the same command prints **arm 1 to arm 11**,
with the five new arms at positions 7 to 11.

**The defect, in two parts.**

**(a) `M9`'s killer resolves to a test that cannot see the mutant.** `M9` is "`_signal_update_broadcast_suppressed` ignores `tracked_signal`", killed by "**T4 arm 1**". T4's file is `tests/test_broadcast_gates.py`, so arm 1 is `test_low_reversal_signal_not_suppressed`. RAN: that test calls `_low_tier_broadcast_suppressed`, not `_signal_update_broadcast_suppressed` at all. Its three sibling `_low_tier_...` call sites are `:14 :19 :24` and the two `_signal_update_...` sites are `:29 :34` (P75, which I verified independently). So under M9 it **passes**, and step 7b's table reads `1 passed` at exit 0 as "SURVIVING MUTANT. STOP (S5). Report it with the output; **do not weaken the mutant**". The implementer halts a correct implementation and hands back a mutant that is in fact killed.

**(b) `M9b`'s killer resolves to a different test from the one its own row names.** `M9b` says "**T4 arm 3**, `test_the_low_broadcast_flag_does_not_release_a_withheld_signal`". Arm 3 by step 7a's rule is `test_low_signal_passes_when_flag_on`. The named test is the **third of the five new arms**, which is arm **9** in the file. The row therefore contains its own contradiction, and it is the only reason the intended semantics is recoverable at all.

**The intended semantics, established from the plan itself rather than guessed.** For every OTHER `T`, "arm n" is the nth function in definition order in the file, because every other `T` cited by number is a NEW file whose functions are written in the T-table's own listed order. I checked all of them by reading step 3's written-out code:

| T | file | new or extend | functions, in written order | matches the T table's list? |
|---|---|---|---|---|
| T0 | `tests/signals/test_reemission_repository.py` | new | 9, at subject L2623, 2629, 2637, 2645, 2653, 2662, 2666, 2672, 2683 | yes, all nine in the same order |
| T2 | `tests/signals/test_reemission.py` | new | 5, at L2561, 2569, 2574, 2580, 2584 | yes |
| T3 | `tests/test_live_delivery.py` | new | 6, at L3243-3303 | yes |
| T8 | `tests/websocket/test_reemission_keys.py` | new | 3, at L2836, 2845, 2854 | yes |
| **T4** | **`tests/test_broadcast_gates.py`** | **extend** | **6 existing + 5 new = 11** | **no. "five arms" counts only the new ones** |

The plan confirms the T0 mapping in its own prose at L1668-1669 ("arm 1 (`test_a_lone_directive_starts_its_own_run`) and arm 5 (`test_another_instruments_directives_are_invisible`)"), which is definition order. So the rule is right for four of the five and wrong for the fifth, and step 7a's two worked examples, `T0 arm 3` and `T3 arm 1`, are both drawn from the cases where it works.

**(c) The count check in the same block fires a false STOP before any of that.** Step 7a: "if the count of arms printed does not match what O4-13's table expects for that `T`, **STOP (S5)**. You are about to mutate against a test file that is not the one the mutant was written for". O4-13 expects "**five arms**" for T4. The command prints **11**. So the first thing the implementer does for T4 is trip an S5 whose stated meaning ("this is not the right file") is false.

**Refutation attempted, and what survives.** Three readings were tried against the text.
1. *"arm n means the nth NEW arm"* would fix M9 and M9b, but it contradicts step 7a's own definition and would then break T0/T2/T3/T8, where nothing is new-versus-old. It also cannot be recovered from the mechanical command, which cannot know which arms are new.
2. *"the count check is satisfied because 6 + 5 = 11"* requires the implementer to add the extend's existing-test count, which the instruction does not say and which is available only for T4 (the table happens to name "all six existing tests untouched"). Even granting it, (a) and (b) still stand.
3. *"the failure is silent"* is REFUTED, and this is why the grade is major and not blocker. I traced both wrong-arm runs: arm 1 under M9 passes and arm 3 under M9b passes, so both report as SURVIVING, which is a loud S5, not a false kill. There is no path here that certifies an unkilled mutant as killed.

**What the implementer would actually do wrong.** A `muse-spark-1.3` implementer at `xhigh` follows step 7a literally, because step 7a is written as a mechanical procedure with a measured example and an explicit "do not count by eye". It reaches T4, gets 11 against an expected 5, and stops; or it rationalises the count, runs arm 1 for M9, sees `1 passed`, and stops on a surviving mutant. Either way the mutation pass dies at a plan that is otherwise correct, and step 7's S5 forbids it from adjusting anything. The one escape is noticing that M9b's row names a test that is not arm 3, which is an inference this plan elsewhere refuses to rely on.

**Fix.** One sentence and two cells.
- In step 7a, after the definition, add: "**For an EXTEND, `arm n` counts only the arms this plan adds**, so T4's arm 1 is the first of the five new arms and arm 3 is the third; the six pre-existing tests are not numbered. The count check compares the printed total against the T table's arm count **plus** the file's pre-existing tests."
- Better still, and consistent with what the plan already does for `M8b`, `M11` and `M9b`: replace `M9`'s "T4 arm 1" with the test NAME, `test_a_withheld_signals_target_ping_is_withheld_too`, and `M9b`'s "T4 arm 3" with the name it already carries and nothing else. That removes the numbering from the only place it is ambiguous, and the plan's own step 7a already says "two rows already carry a test NAME rather than an arm ... use the name directly; it is unambiguous and needs no numbering."

---
### A1-4. MINOR (RAN). The plan's coverage-and-status statement is filed inside the rollback route, because a heading is missing

**Subject:** L4842-4852, which is the last block of `#### Route 2: revert the rule and redeploy`.

**Evidence, mechanical rather than by eye.** I listed every `^#{2,4} ` heading from L4541 to the end
of the file:

```
4542: ## 5. Risks and escalation
4544: ### 5.1 Escalation: this runs at `xhigh`
4563: ### 5.2 Hard stops
4574: ### 5.3 Risks that do not stop the work, named so nobody re-derives them
4624: ### 5.4 Rollback, and the thing about it that surprises people
4666: #### Route 1: turn the flag off
4780: #### Route 2: revert the rule and redeploy
4854: ## Working notes
```

There is no heading between 4780 and 4854. So the paragraph beginning "**Two claims, and rev 2 ran
them together as one**" and the two bullets under it, **Coverage** ("every load-bearing claim in this
plan has a row in s2, including R1 to R16") and **Status** ("as of rev 3 the council's nine blockers
and ten majors are answered in the fourteen ordered items of the rev-2 adjudication"), sit under
"Route 2: revert the rule and redeploy", directly after route 2's "How long it takes" paragraph.

**Why it is wrong.** Neither bullet is about rolling back. They are the plan's own statement of
premise-table completeness and review status, which is a `5.5`-shaped section. Two costs, and the
second is the one that bites:

- A reader asking "is the premise table complete, and are any blockers open" has no path to this
  text. It is not in s0, not in s2, not in the STATUS block, and not under any heading that names it.
  This review had to find it by enumerating headings.
- An implementer or operator reading Route 2 during an incident, which is the one register where
  nobody reads sideways, hits a paragraph about rev-2 adjudication items between "how long the
  rebuild takes" and the end of the document.

**Refutation attempted.** If the paragraph were a rollback caveat phrased oddly, it would mention the
rollback. It does not: `Select-String` over L4842-4852 for `revert|rollback|route|deploy` returns
nothing. And the plan's own s5.2 sets the precedent that a section which belongs elsewhere is moved
rather than left in place ("There is one stop list and it is s0.6. Read it there").

**What the implementer does wrong.** Nothing at the keyboard. The cost is to the next review, which
is the same cost A1-1 carries, and the reviewer this plan is written to be checked by is the one
reader who must be able to find "every load-bearing claim has a row in s2".

**Fix.** Insert `### 5.5 Coverage and status` before L4842. One line.

---

### A1-1 addendum. MINOR (RAN). A fifth s0.8 row is wrong, and it disagrees with the step body it records

`b30` reads "step 8 locate | **4 hits**, `:866`, `:867`, `:872`". The row states four and lists three.
RAN, verbatim:

```powershell
@(Select-String -Path scripts\reemission_split.py -Pattern "lag: dict\[int, float\] = \{\}|if args.lag_path:|print\(report\(").Count
# b30_hits = 3
#   866: lag: dict[int, float] = {}
#   867: if args.lag_path:
#   872: print(report(pool, args.since, args.scores, lag))
```

Three, at exactly the three line numbers the row lists. The **step body is right** and the s0.8
record is wrong: step 8b says "Expect **three** hits, at `:866`, `:867` and `:872`", and then
"**Replace all seven lines from the first hit through the third inclusive**". So the harm is confined
to s0.8 again, but it is the same class as A1-1 and it lands on the one row whose count the step body
uses to define the edit's extent. Control run in the same call: `b29` really is 5 hits, as its row
says.

**Fix.** `b30`: "3 hits".

---

## Candidates I refuted by running them

Both of these looked like defects on the page and are not. They are recorded because the cull is
part of the deliverable, and because a later round should not spend the same commands on them.

**R-1. Whether `docker compose logs` output carries a timestamp at all.** Two places depend on it:
step 12's `newest_line` check, and s5.4 route 1 check 4, which says to "read the timestamps printed
under the count". If the lines were bare text the plan would be telling the implementer to read
something that is not there. RAN: `docker compose -p booksmart logs --tail 6 booksmart` returns
structlog JSON with a `"timestamp"` field on **every** line, and docker emits oldest first, so the
plan's `$log[-1]` really is the newest line. REFUTED.

**R-2. Whether `[bool]@(...).Count` binds the cast to the array rather than to `.Count`.** If it
bound to the array, a zero-length match would still be `$true` and s5.4 route 1 check 4 would pass
vacuously, which is the exact shape of a false-clean gate. RAN the two arms: `one_match = True`,
`zero_match = False`. PowerShell applies the cast after the property access here, so the check
discriminates. REFUTED.

---

# Axis 2: closure audit of the rev-3 review's F1-F10

Opened `docs/o4-plan-rev3-review-opus-2026-09-09.md` only after every axis-1 finding above was on
disk. Its citations resolve against `08dd02c4`, which I extracted separately so that a rev-3 line
number could be checked without reading it through the rev-4 file.

Grades are CLOSED / NOT CLOSED / CLOSED WRONG. **A grade is never taken from rev 4's own checklist
at L246-330**, which is the trap the rev-3 leg itself named in its F5: rev 3's changelog mislabelled
four items and a closure audit enumerating from the changelog would have scored them off the wrong
evidence. Every row below was established against the plan body, and eight of the ten were
re-established by running something.

| # | sev in rev 3 | grade | how I established it |
|---|---|---|---|
| F1 | MINOR | **CLOSED, and closed harder than asked** | RAN `Select-String 'nothing added\|by construction'`. The false sentence is gone; rev 4 adds **P104** (L1300), a mechanism row that states the extraction is *not* byte-identical, names the two `return`s, the `-> str` and the two docstring lines, and cites the call site that discards the value. L2031 withdraws "behaviour-preserving by construction" in the step itself and L2038 replaces it with a measurement. It also adds the one thing rev 3 only implied: ⛔ **"Do not read the difference between step 1a's text and `main.py` as STOP S7"**, which was the actual harm |
| F2 | MINOR | **CLOSED** | L3590-3596 now reads "`<n>` covers **all six** existing `test_broadcast_gates.py` tests, **the sixth `tests/test_live_delivery.py` arm** (the control...)", and gives the arithmetic `5 + 5 + 1 + 1 + 1 = 13`. Both omissions rev 3 named are in. It also names rev 3's own wording as the thing being corrected |
| F3 | **MAJOR** | **CLOSED on two of its three sub-claims, CLOSED WRONG on the third** | See the paragraph below. The `PYTHONPATH` half and the missing-command half are fixed, and better than asked. The arm-resolution half is fixed **with a rule that resolves T4's citations to the wrong tests**, which is my A1-3 |
| F4 | MINOR | **CLOSED** | L2933 now states the conflict outright: "The reproduction is THREE files and step 3 is FOUR, and the table below says three for that reason", and L2940 names rev 3's row label as the thing corrected |
| F5 | MINOR | **CLOSED** | RAN the label census over L116-129. A21 line-cited, A22 as "the two halves of one item", A23 T1's size marker, **A24 present** ("in place of 'copy the current call shape'"), A26 W2.2's pre-commit row, A30 step 8's loader. That is exactly the mapping rev 3's F5 said was correct, including un-swapping A26/A30 and restoring the missing A24 |
| F6 | MINOR | **CLOSED** | RAN the same `sub.?second` census rev 3 used. Five hits, and **L4968 (the W2.5 cell) is no longer one of them as an assertion**: the cell now carries P100's two-sends-two-round-trips bound plus an explicit withdrawal. Every surviving hit is the plan quoting the phrase to retract it |
| F7 | **MAJOR** | **CLOSED, and it found a second instance rev 3 missed** | RAN step 11b's verify block verbatim (b37): three labelled lines with `Created` and `running`, then `suppress_env_lines = 0`. Both halves fixed - the `foreach` over three containers, and the labelled `@( ).Count`. L4430 adds the ⛔ that a blank line is a FAILURE. **And rev 4's own block run found the identical defect a second time** at §5.4 route 1 check 4 (its RB2), which rev 3's F7 did not reach; that copy is now `suppress_env_lines` plus `suppress_is_false` at L4725-4728 |
| F8 | **BLOCKER** | **CLOSED, verified by running** | RAN rev 4's replacement block verbatim: `d_mentions = 571`, `highest_existing = 549`. I also ran the control that the fix needs and rev 4 does not state: the bold-only `\*\*D(\d+)\*\*` regex could in principle under-report, so I measured every D-number that appears **only** unbolded in that file - there are 17 and the highest is **D220**, far below 549, so the maximum is not hidden from the regex. `D550` appears nowhere in `docs/` or `tasks/` except the plan's own note |
| F9 | **BLOCKER** | **CLOSED, verified by running** | RAN L2346 verbatim in PowerShell 5.1: `defs 0 calls 0`, **exit 0**. The quote classes are swapped as rev 3 prescribed. Rev 4 also pins the fix against being undone: L2366 is a ⛔ "Do not swap them back", with the misleading `SyntaxError` reproduced in place and the sentence "Read that error before you act on it, because it is designed to mislead you" |
| F10 | MINOR | **CLOSED** | The `grep \| sed` block is gone from the ` ```powershell ` fence. L4679-4681 is PowerShell-native, keeps the `-replace '=.*'` redaction, and adds a `flag_lines` count so the pass is not silence. RAN the host control again: `grep` and `sed` both NOT FOUND, `docker` resolves. The plan's four surviving `grep` lines (L1466, L1698, L1835, L1952) are all in ` ```bash ` fences and are §3 evidence pointers, not steps |

**Score: 9 CLOSED, 0 NOT CLOSED, 1 CLOSED WRONG in part (F3).** Both rev-3 blockers are closed and
both were re-verified by running, not by reading the diff.

### F3 in detail, because the grade is split

Rev 3's F3 had three sub-claims. Rev 4 answers all three and gets two right:

1. **No pasteable command, breaking §0.4 rule 6.** CLOSED. Step 7 is now 7a/7b/7c with three
   pasteable blocks and an expected output for each, including `dirty_files = 0` after the revert.
2. **The gate is satisfied by the missing-`PYTHONPATH` failure mode.** CLOSED, and closed better
   than rev 3 asked. `$env:PYTHONPATH="src"` is inline on the pytest command with a ⛔ saying it is
   "the whole of this step's correctness", and L3832-3838 gives a four-row exit-code table that
   separates a kill (exit 1) from a collection error (exit 2) from a missing file (**exit 4**) from a
   dead shell (blank). The exit-4 row is rev 4's own RB5, found by running the plan's blocks, and
   rev 3 did not know about it: `no tests ran` is the friendliest-looking output in the table and it
   means nothing was measured.
3. **The killer identifiers are not runnable.** CLOSED WRONG. Rev 4's answer is a mechanical rule -
   "an arm is the **nth test function in definition order** in the file that O4-13's test table gives
   for that `T`" (L3795-3796) - plus a `--collect-only` block that numbers them. The rule is correct
   for T0, T2, T3 and T8, which are new files whose written order matches the T table. **It is wrong
   for T4**, which is the only `extend` in the plan and the only one cited by arm number, because
   step 5a appends the five new arms **below** the six that already exist. That is finding A1-3, and
   it is why this review's verdict is REJECT rather than ACCEPT.

---

# Axis 3 close, and the last findings

## What else I verified by RUNNING, in axis 2 and axis 3

| plan claim | where | my measurement | verdict |
|---|---|---|---|
| RB1's fix, step 4e, run verbatim | step 4e / b15 | `check_ignore_exit = 1`, `ignore_rules = 0`, `tracked_by_git = 1`. The good case, and now readable. The bare form really is silent: `git check-ignore -v` on that path prints nothing at exit 1 | HOLDS |
| RB2's fix, §5.4 route 1 check 4 env half, run verbatim | §5.4 | `suppress_env_lines = 0`, `suppress_is_false = False`. Both lines print, so silence can only be the shell | HOLDS |
| RB3's fix, §5.4 route 1 check 4 log half, run verbatim | §5.4 | `log_lines_read = 400`, `first_loop_log_lines = 0`. The impossible-empty control works: 400 is not confusable with a dead pipe | HOLDS |
| F7's fix, step 11b verify, run verbatim | step 11b / b37 | three labelled lines, all `running`, created `2026-09-07T06:29:11.77Z` to `.78Z`; then `suppress_env_lines = 0` | HOLDS |
| F9's fix, step 1 AST verify, run verbatim | step 1 / L2346 | `defs 0 calls 0` at **exit 0**, which is the correct pre-step-1 answer. Rev 3's single-quoted form died at exit 1 on a `SyntaxError` | HOLDS |
| O4-13's "eleven tests" | O4-13 | counted the T table: T0 T2 T3 T1 T1b T4 T5 T6 T7 T8 T9 = **11** | HOLDS |
| O4-13's "seventeen mutants" | O4-13 | counted the mutant table: M1 M1b M2 M3 M3b M4 M4b M4c M5 M6 M7 M8 M8b M9 M9b M10 M11 = **17** | HOLDS |
| the four `new` T files do not exist yet | O4-13 | `Test-Path` on all four returns False; the four `extend` files all exist, with 27 / 6 / 20 / 4 tests | HOLDS |
| step 1b's "the 29 lines from `signal["specialist_live"] = True` through ..." | step 1b | `main.py:5799` IS that line, `:5827` IS `await bot.broadcast_signal(signal)`, `5827-5799+1 = 29`, and `:5828` is `except Exception:` so the boundary is real | HOLDS |
| `docs/golden-config-provenance.md` is un-ignored and tracked | step 4e | `.gitignore:86` is `!docs/golden-config-provenance.md`; `git ls-files` returns the path at exit 0 | HOLDS |

---

### A1-3, refined. One of its two arm citations is rescued by step 7a's own name clause, and I am narrowing the finding rather than deleting it

A1-3 as written says both of T4's arm citations resolve wrong. Re-checked against step 7a whole, and
**M9b is rescued and M9 is not.** The finding stands, at the same severity, on a narrower base.

L3811-3813 of step 7a reads: *"Two rows already carry a test NAME rather than an arm (`M9b` and `M11`,
plus `M8b`'s `T9` and `M8`'s `T1b`...). Use the name directly; it is unambiguous and needs no
numbering."* M9b's row (L2099) does carry
`test_the_low_broadcast_flag_does_not_release_a_withheld_signal`, so an implementer following 7a runs
the right test. What survives for M9b is that the row states **two identifiers that disagree** - "T4
arm 3" and a name that is not arm 3 under 7a's rule - which is a contradiction visible on the page,
in the row that pins the ordering property R10 was retracted for.

**M9 has no such rescue.** Its row (L2098) is `| M9 | _signal_update_broadcast_suppressed ignores tracked_signal | T4 arm 1 |`
and there is no name in it. Under 7a's rule, arm 1 of `tests/test_broadcast_gates.py` is
`test_low_reversal_signal_not_suppressed` at `:11`, which calls `_low_tier_broadcast_suppressed` and
cannot observe M9's mutant at all. **The irony is one row above:** M8's row (L2096) exists to retract
rev 2's "T4 arm 1" precisely because *"every T4 arm passes a `tracked_signal` dict it built itself, so
the accessor is never called and the mutant is invisible to that whole file"*. Rev 4 audited "T4 arm
1" once and left the other one.

**And the count check is untouched by any of this.** L3806-3807 is ⛔ *"If the count of arms printed
does not match what O4-13's table expects for that `T`, STOP (S5)."* T4's row says five arms; after
step 5a appends five below the six that exist, `--collect-only` prints **11**. RAN it against the file
as it stands today: `arm 1` to `arm 6`. Five plus six is eleven, not five.

**Severity unchanged: MAJOR.** Both branches are loud rather than silent - a false S5 on the count, or
a false SURVIVING report on M9 - so this never manufactures a false kill. It is MAJOR because step 7's
entire product is the seventeen-row mutation record §0 requires, because T4 carries the gate that
decides what a trader receives, and because resolving "arm 1" against a contradicting rule is a
decision inside a step, which §0.4 rule 7 forbids by name.

**Fix, unchanged and cheap:** put the test name in M9's `killed by` cell as M9b already has, and drop
the arm number from M9b's. Step 7a's name clause then covers both, and T4 stops being cited by an
ordinal that its own file cannot produce.

---

### A1-5. MINOR (RAN). Step 11a tells its reader to re-run a comparison the plan gives no command for, and the one command that would do it in a line is never named

**The instruction.** L4400: ⚠️ *"Re-run the comparison at step 11 anyway rather than quoting this
table."* L4402: *"What the table saves you is the derivation, not the measurement."*

**The command does not exist in the plan.** RAN over all 5,205 lines:
`Select-String 'sha256|SHA256|fingerprint|Get-FileHash|Replace\(.\$\$|ConvertFrom-StringData'`
returns **zero** hits. What the plan gives instead is a four-clause English description at L4382-4384
("the name-and-fingerprint comparison D340 prescribes, over those five services only, with the
compose `$$` collapse applied and every hit cleared against the service's own `environment:` block"),
which is a pointer into AGENTS.md rather than something to paste. So the sentence at L4402 has it
the wrong way round for what is actually on the page: the table saves the **measurement**, and the
derivation is saved only as prose.

**Why the register matters.** The improvisation this invites is `docker compose config`, and the plan
names that command **nowhere**: `Select-String 'compose config'` over the plan returns zero. AGENTS.md
records that it inlines every `env_file` value and that a sweep of 940 session transcripts found
**two holding a complete production render**. It also records exactly why a ban like the plan's cannot
catch it - the plan's §0.5 line (L860) is *"Never open, read, copy or back up `.env.prod`"*, and
AGENTS.md's note on this says *"That rule forbids `Read`, `cat`, copies and `.bak` files: it is
written about commands that name the file. `docker compose config` names no file."* The plan
reproduces the known-insufficient wording and adds nothing.

⚠️ **Why this is MINOR and not MAJOR, and I graded it higher first and then refuted myself.** The
brief's axis is the weak implementer, and **step 11a is fenced off from it by two explicit ⛔s**:
L4289 is *"THE IMPLEMENTER STOPS HERE. Steps 0 to 10 are yours. Steps 11, 12 and 13 are NOT"*, and
step 11a's own header at L4336 is *"Not the implementer's step. Step 10b hands over first."* Its
reader is the orchestrating session (L735), which reads AGENTS.md directly and has the D340 bullet
in front of it. §0.4's ten rules are also written as *"the rules these steps are written to"* for the
implementer's steps, so calling this a rule-6 breach would be stretching the scope. What survives is
narrow and real: the plan's single uncommanded instruction sits on the deploy path and touches the
one file with a categorical STOP against it.

**Fix.** Either paste the comparison as a block the way every other verify in this plan is pasted, or
change L4400 to say plainly that the derivation is in AGENTS.md's D340 bullet and must be written
before it is run. Adding `docker compose config` to §0.5 by name costs one line and closes the gap
AGENTS.md says the current wording cannot.

---

### R-3. Refuted: the `Europe/Athens` value at L4393 is not a secrets-rule breach

Raised because L4376 says *"Names only, never values"* and L4393, seventeen lines later, prints
`JOURNAL_SERVER_TIMEZONE=Europe/Athens`, which is an `.env.prod` key's value in a tracked file.

**The refuting query and its result.** `git grep -F "Europe/Athens" -- ":(exclude).env*"` returns
**25 tracked hits** outside any env file, including `docs/work-inventory.md:564` (**D536**, the ruling
that set the zone), `scripts/ingest_journal.py:6` in the usage example, `src/booksmart/journal/config.py:29`
in a docstring, and twelve assertions in `tests/test_journal_ingest.py`. The value is a published
configuration decision with its own decision-log row and removal trigger, and the plan cites D536 at
the point of use. It is not a credential and it was not read out of `.env.prod` to write that line.
**REFUTED.**

---

## The rest of the cull: candidates raised against the live path and refuted

The plan changes what a trader receives, so I spent the last of the budget attacking the delivery
path rather than the prose. Everything here is a defect I went looking for and did not find. Each
row carries the query that killed it, because a refutation is the verdict nobody re-checks.

| id | the candidate | what refutes it | RAN / READ |
|---|---|---|---|
| R-4 | O4-7's new gate returns `True` **before** the REVERSED exemption, so a re-emission-suppressed signal loses its P5 invalidation ping - a behaviour the shipped docstring at `main.py:825-826` promises in the opposite direction ("REVERSED updates are EXEMPT ... must be delivered") | Deliberate, stated, and tested. Step 6b **replaces the docstring as well as the body**, and the new one (L1846-1853) says it outright: *"REVERSED is exempt from the LOW gate and NOT from the first-loop one: a reversal notice for a signal nobody received is as confusing as its target ping."* T4's **arm 2** pins it ("it suppresses REVERSED too"), so it cannot be lost silently. And L5127 records that REVERSED is unreachable in production today, 0 of 175 rows labelled, so today's exposure is nil | READ |
| R-5 | `datetime.fromisoformat(signal["timestamp"])` on a **naive** string would be read as host-local by `.astimezone(timezone.utc)`. This host runs UTC+2, so every signal would shift two hours against a 660-second boundary and the whole cohort would misclassify - and a test built on an aware datetime would never see it | `orchestrator.py:1705` is `signal["timestamp"] = datetime.now(timezone.utc).isoformat()`, and the only other construction site, `:3462`, is the same expression. The value is always aware UTC, so `.astimezone` is a no-op. The plan also handles the naive case **where it really occurs** - the SQLite `run_start` read - with `_as_utc` in O4-4, and L4609-4611 names the direction correctly: the medium tests raise while production stays fine | RAN |
| R-6 | Adding a third parameter to `_signal_update_broadcast_suppressed` silently changes behaviour at some other call site | It has exactly **one** live call site. `Select-String` over `main.py` returns the def at `:822` and one call at `:5047`, which is the site step 6d edits. The parameter is keyword-only **with a default**, so even a missed site is byte-identical to today | RAN |
| R-7 | `_mark_reemission` uses `datetime`, `timezone` and `logger` but its written text imports only two `.signals` symbols, so it would `NameError` at run time | `main.py:11` is `from datetime import date, datetime, time, timedelta, timezone`. The plan states this at L3664-3665 and it is correct | RAN |
| R-8 | Step 8a's rewritten SQL reuses the alias `m` for both the outer `LATERAL` and the inner `marked m`, which would be an ambiguous reference | It compiles and runs: exit 0, 193 lines, on the live database. The inner `m` is scoped to its own subquery | RAN |
| R-9 | The rewritten SQL might be a no-op dressed as a change, in which case step 8's `run_start_changed = 0` would prove nothing | `mins_since_flip_changed = 3 of 192` (ids 399, 464, 465). It genuinely measures from a different instant and still leaves `run_start_changed = 0`, which is exactly what O4-3 claims and is a much stronger result than either number alone | RAN |
| R-10 | §5.4 route 1 step 3 sets `$env:CADDY_DOMAIN` from a `Where-Object` that can return nothing, and an empty value would make compose abort mid-rollback | Ran lines 1-3 verbatim (line 4 is the recreate and is on the deny list): `CADDY_DOMAIN = localhost`, `is_empty = False`, matching §0.8's b41 record exactly. And an empty value is the **safe** direction anyway: P97's `${CADDY_DOMAIN:?...}` aborts the whole command rather than deploying a wrong domain | RAN |
| R-11 | F8's replacement allocator uses a **bolded** `\*\*D(\d+)\*\*` regex, so a higher D-number written without bold would be invisible and the collision would come back | 17 D-numbers appear unbolded-only in `docs/work-inventory.md` and the highest is **D220**, far under the 549 the regex finds. `D550` appears nowhere in `docs/` or `tasks/` except the plan's own note | RAN |
| R-12 | RB7's `[datetime]::Parse` would choke on docker's 9-fractional-digit `Created` stamp | It parses: `container_created = 2026-09-07T06:29:11.7738412Z` from `2026-09-07T06:29:11.773841207Z` | RAN |
| R-13 | P97's claim that `CADDY_DOMAIN` is deliberately absent from `.env.prod` | Names-only check: `@(Select-String -Path .env.prod -Pattern '^CADDY_DOMAIN=').Count` = **0**. And `env_file:` appears **5** times in `docker-compose.yml`, matching the plan's "five containers whose services declare `env_file`" | RAN |

---

# Cull, and the verdict

**Cull: 19 raw candidates -> 6 verified findings, 13 refuted.** Of the six verified, four were
established by running a command and two by reading against a measured control. Of the thirteen
refuted, eleven were killed by running something rather than by re-reading the plan.

| axis | raw | verified | refuted |
|---|---|---|---|
| axis 1, blind cold read of rev 4 | 11 | 5 (A1-1, A1-1 addendum, A1-2, A1-3, A1-4) | 6 |
| axis 2, closure audit of F1-F10 | 0 new | 0 new (the audit produces grades, not findings) | - |
| axis 3, §0.8 / RB1-RB7 / §2 re-measure | 8 | 1 (A1-5) | 7 |

**Axis 2's result is not a finding count, it is a scorecard: 9 CLOSED, 0 NOT CLOSED, 1 CLOSED WRONG
in part.** Both rev-3 blockers (F8, F9) are closed and both were re-verified by running, not by
reading the diff. F3's third sub-claim is the only thing rev 4 answered with a wrong fix, and its
wrongness is A1-3.

## Findings, by severity

| id | sev | RAN/READ | one line |
|---|---|---|---|
| **A1-3** | **MAJOR** | RAN | Step 7a's "nth test function in definition order" rule resolves **T4's** arm citations to the wrong tests, because T4 is the only `extend` cited by arm number and step 5a appends its five new arms below the six that already exist. M9's `T4 arm 1` becomes `test_low_reversal_signal_not_suppressed`, which calls the other gate entirely; and the count check compares 11 collected arms against the table's "five" and fires a false S5 |
| A1-1 | MINOR | RAN | §0.8's per-block table mis-sites four of its 46 rows (b08, b09, b12, b14), and the knock-on is that RB5's "where" cell names step 2, whose block actually returned `36 passed` at exit 0 |
| A1-1 addendum | MINOR | RAN | b30's row says "**4 hits**" and lists three; measured 3, and the step body says three |
| A1-2 | MINOR | READ + RAN | §3's preamble says premises run "P1 to P103" while §2 closes at P104 and §3 cites P104 twice. Five range statements exist; three say 104, two say 103 |
| A1-4 | MINOR | RAN | The plan's Coverage and Status bullets are filed under `#### Route 2: revert the rule and redeploy` because a `### 5.5` heading is missing. Established by enumerating every heading from L4541 to EOF |
| A1-5 | MINOR | RAN | Step 11a says "re-run the comparison" and the plan contains no command for it: zero hits for `sha256`, `Get-FileHash`, `fingerprint` or the `$$` collapse across 5,205 lines. Bounded to MINOR because step 11a is explicitly not the implementer's step |

## Verdict: REJECT

**One MAJOR, five MINOR, no blockers.** The dispatch's standard is that a pass is no blocker **and no
major**, so A1-3 alone forces this. Nothing else here would have.

⚠️ **This is a SINGLE-LEG review at Opus 5 (1M context), max effort. It is NOT a council verdict.**
Revision 1 and revision 2 each went to a two-model council. Revision 3 went to a two-leg round whose
second leg died on a provider limit. This round is one leg. Do not read this document's verdict as a
council result, and do not read "no blockers" as a stronger statement than one model can make.

### What is worth saying beyond the verdict

**Rev 4 is a large improvement and the REJECT is narrow.** Nine of rev 3's ten findings are closed,
both blockers among them, and three of the closures went further than the finding asked: F1 gained a
whole premise row (P104) plus the ⛔ against reading the reshape as STOP S7; F7's fix was applied at
step 11b and then found again by rev 4's own block run at a second site rev 3 never reached; F3's
`PYTHONPATH` half gained an exit-code table with a fourth row (exit 4, `no tests ran`) that nobody
knew about before rev 4 ran the blocks.

**The block run is the reason this revision is different, and it is also where the remaining defects
live.** Every one of RB1 to RB7 is a defect that reading could not find, and I re-ran five of them
and confirmed all five fixes work. The two things I found that rev 4's own run did not are both in
the class its run could not reach: §0.8's per-block table is a **record of** the run rather than
part of it, so nothing re-derives it (A1-1, five wrong rows of 46); and step 7a's arm rule was
written **after** the run and its one failing case needs test files that do not exist yet, so it
cannot be executed today at all (A1-3). A block run validates the blocks; it does not validate the
prose written about the blocks.

**A1-3 is cheap to fix and should not need another full round.** Put the test name in M9's `killed
by` cell the way M9b already has one, and drop M9b's arm number. Step 7a's existing name clause then
covers both, T4 stops being cited by an ordinal its own file cannot produce, and the count check
stops firing on a file that legitimately holds 11 tests. The other five are one-line corrections.

**What I could not check.** Three of the plan's 46 blocks are production actions on the deny list
(b41 line 4's `up -d --force-recreate`, b44 line 2's `git revert`, b46's `deploy.ps1`); I reviewed
those by reading and ran b41's first three lines only. Nothing in step 12 or step 13 can be checked
before the deploy, so their expected outputs are unverified by construction. And the seventeen
mutants cannot be applied against test files that do not exist yet, so A1-3's failure is traced
analytically through step 7a's rule and step 5a's append instruction rather than observed - the
`arm 1` to `arm 6` collection that anchors it **was** run, on the file as it stands today.
