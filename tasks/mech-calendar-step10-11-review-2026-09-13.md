STATUS: PRIORITY 2 DONE, NOT CLEAN (one major, C3). RUN 4 DIED on HTTP 429 after its last write at 2026-09-13T15:11:17Z. Priorities 3 to 6 are a separate later leg (run 5), not yet dispatched.
LAST UPDATED: 2026-09-13T19:11Z by c5, the dispatcher: run 4's death recorded and priority 2 adjudicated in `tasks/mech-calendar-plan-2026-09-08.md` DECIDED (xxxii) to (xxxvi); below the LEGS line only the Mutant M1 heading changed, to sentence case for Vale. Before that, run 4 probe P3 recorded (R1 to R6 refuted, measured where marked; one more C3 instance on the DST Sunday); verdict unchanged, `Priority 2 verdict: NOT CLEAN`; mutant M1 text written, NOT yet applied
TOOLS (run 4): Bash is DEAD in this leg. Probe: `echo probe-r4q7z3 > <scratchpad>/bashprobe-r4q7z3.txt; echo probe-r4q7z3; git rev-parse HEAD` returned empty stdout (impossible for `echo` plus `rev-parse`), and PowerShell `Test-Path` on the uniquely named file returned `False`. PowerShell works: `git rev-parse HEAD` returned `cc34eceabf531911a797e87f98b7216d036b887c` and `Get-Date -Format o` returned `2026-09-13T16:10:23+02:00` (14:10:23Z). Read/Write/Grep/Glob work. Every probe and mutant in run 4 goes through PowerShell.
TOOLS (run 3): Bash is DEAD in this leg. Probe: `echo probe-r3-q7k2m9 > <scratchpad>/bashprobe-r3-q7k2m9.txt; echo probe-r3-stdout-x4v8; git rev-parse HEAD` returned empty stdout (impossible for `echo` plus `rev-parse`), and PowerShell `Test-Path` on the uniquely named file returned ABSENT. PowerShell works: `Write-Output ps-probe-r3-h5n1` came back and `git rev-parse HEAD` returned `44cb9179c01a197911e9a1b4b174b237d9db5e9c`. Read/Write/Grep/Glob work. Every gate and every mutant in run 3 goes through PowerShell.
TOOLS (run 2, kept as written): Bash is DEAD in this leg too, re-probed twice. Run 2 first probe: `echo probe-q7k3m9-opus-r2 > <scratchpad>/bashprobe-q7k3m9-r2.txt; git rev-parse HEAD` returned empty stdout (impossible for rev-parse) and PowerShell `Test-Path` on the uniquely named file returned ABSENT. Re-probes after the context resumed: `bashprobe-r2b-5h8w.txt` ABSENT with empty rev-parse, then `bashprobe-r2c-9q4t.txt` ABSENT with empty rev-parse. So nothing executes through Bash. PowerShell works: `git rev-parse HEAD` returned `95d4be72...` at start and `24ec0cda...` later (other sessions committed tasks files; the subject stays `0de67d95`). Read/Write/Grep/Glob work. Every gate and every mutant in this run goes through PowerShell.
LEGS: opus run 2 (single strong leg at max, D252 shape): died on HTTP 429 at about 06:06Z after priority 1, report committed at `44cb9179`. opus run 3 (single strong leg at max, D252 shape): died on HTTP 429 after 10:21Z; it wrote no priority 2 section to this report, and left unread scratch probes in `scratchpad/r3/` (p2probe*.py and their outputs), which run 4 treats as material rather than evidence. opus run 4 (single strong leg at max, D252 shape): died on HTTP 429 after its last write at 15:11:17Z, with the priority 2 verdict and probe P3 written and mutant M1 never applied. codex: not dispatched by brief (Codex gone since 2026-09-12). fable: not dispatched by brief (operator asked before any fable leg).
CHECKED (run 3): (1) `scratchpad/r3/verify_trees.py` hashes every file as a git blob, raw and CRLF-to-LF, against `git ls-tree -r <commit> -- src tests config skills pyproject.toml`. `tree_0de67d95` against `0de67d95`: 690 tracked, 690 same, 0 diff, 0 missing, 1 extra (`tests/ai/test_zz_p1_probe.py`, run 2's probe). `tree_50253eaa` against `50253eaa`: 686 same, 0 diff, 0 missing, 1 extra (the same probe file). `wt-step10` against `0de67d95`: 690 same, 0 diff, 0 missing, 0 extra, so worktree line numbers equal `0de67d95` lines. (2) `git diff 50253eaa 0de67d95` for src and tests saved as `scratchpad/r3/range-src.diff` and `range-tests.diff` and read.
CHECKED (run 2, kept as written): (1) scratch worktree `wt-step10` HEAD `cabc93f9`, porcelain empty at start and again after the resume; all 14 subject files (src + tests in the range) blob-hash SAME as `0de67d95`, the 15 files that differ are docs/tasks/AGENTS.md/two deleted scripts only, so worktree line numbers equal `0de67d95` lines. (2) `git diff 50253eaa..0de67d95` read in full. (3) plan steps 10, 11, 3.10, 3.11, DECIDED (v) and (ix) read at `0de67d95`. (4) step 8-9 review F1/F2 and `deploy-live-gap.md` read. (5) priority 1, section below.
CHECKED (run 4): blob hashes of `expiration_ledger.py`, `mech_inputs.py`, `mech_directive.py`, `cboe_feed.py`, `tests/ai/test_mech_inputs.py`, `orchestrator.py` and `main.py` are SAME across `tree_0de67d95`, `wt-step10` and `git show 0de67d95:<path>`; `wt-step10` HEAD `cabc93f9`, porcelain count 0 at 14:15Z and again at 15:05Z. Priority 1 section verified verbatim after the run 4 rewrite: `r4/p1_verbatim_check.py r4/report-cc34ecea.md <this file>` printed `IDENTICAL`, 40 lines each, SHA256 `631f0fc4...a3b4dbd` for both. Probes P1, P2 and P3 (below).
CONFIRMED: C3 major (driven P1 and P3c; identical at `50253eaa`, P2). C4 minor (driven P1; identical at `50253eaa`, P2). C1 minor (driven P1 and P3c; introduced by the rev89 gate, P2 diff `:159-160`). C2 as behaviour (driven P1; changed by the range, P2); whether it is a false fact is an open question.
REFUTED: R1 (measured, P3a), R2 (measured for every live representation, P3b), R3 (measured, P3c), R4 (behaviour measured P3b, unreachability analytic), R5 (behaviour measured P3a, unreachability analytic), R6 (behaviour measured P3a, unreachability analytic).
OUTSTANDING: (1) run M1 from PowerShell: `$sp="C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\7b595b82-5d5f-47f2-a56f-85fd75723529\scratchpad"; $env:PYTHONPATH=""; python -u $sp\r4\p2r4_fixmutant.py $sp\wt-step10 $sp\tree_0de67d95 $sp\r4`, then record it, including the porcelain count it prints after the restore. (2) set STATUS to `priority 2 complete, run 4` and stop. Priorities 3 to 6 belong to a separate later leg.

# Review: mech-calendar steps 10 and 11 plus the rev89 fixes, range 50253eaa..0de67d95 (run 2, continued by run 3)

Subject: ten commits on `main`, `b18031ce` to `0de67d95`. Every line is cited against `0de67d95`
through `git show 0de67d95:<path>`.
Plan: `tasks/mech-calendar-plan-2026-09-08.md` at `0de67d95`, steps 10 (line 3101) and 11 (line 3352),
DECIDED at line 564.
Shape: single strong leg at max. No Codex leg and no Fable leg, by the brief.

Verdict: pending.

## Priority 1: flag-off live path

### Enumeration (analytic: grep plus reading at `0de67d95`)

- `BriefGenerationResult(` is constructed at `ai/orchestrator.py:865` (fallback chain success),
  `:993` (pending macro fallback, provider `""`), `:1410` (the micro result inside `generate_signal`,
  provider `"mech"`, which is not a brief result and is never passed to `directive_producer`) and
  `:2257` (the mech branch). `dataclasses.replace(reply, ...)` at `:2406` is the narrative result,
  flag on only.
- `directive` is written at `:2266` (mech result) and `:2407` (narrative result) and nowhere else.
  Its only reader is `directive_producer` (`:327-329`), called once, at `:2840`.
- No provider is registered under the name `"mech"` (`main.py:3162-3180`: claude, deepseek, grok,
  gemini, openrouter, alibaba). So with the flag off, the old rule's `provider == "mech"` held exactly
  for the mech branch result, which is exactly where `directive is not None` holds now.
- A repair keeps provider and directive and sets `directive_repaired`, so both rules give `llm`.
- On the live signal path `generate_signal(macro_brief_override=...)` sets `macro_result = None`
  (`:1318-1320`), so `signal["macro_provider"]` does not read a brief result there.

### Driven differential (measured)

Probe `scratchpad/p1/test_zz_p1_probe.py`, run unchanged in `git archive` extractions of both
endpoints (`tree_50253eaa`, `tree_0de67d95`), through `tests/ai/test_mech_directive_wiring.py`'s
harness. 10 passed, exit 0, in both trees. Scenarios: the specialist bias cycle in `mech`,
`mech_shadow`, `shadow` and `llm`; `mech` with a repair returning the same text and with one returning
brain text; `mech` with the directive build failing; the shadow cycle in `mech` and `mech_shadow`; and
every `GRID` case through `generate_brief_result(mech_override=...)`. Each dump holds the producer, the
snapshot text and parsed brief, the brief result fields, the persisted brief and mech rows, the shadow
canonical brief, and the old rule evaluated on this tree's own result.

`scratchpad/p1/jdiff.py` (structural, expands embedded JSON) over the two dump sets: zero differences
except `has_directive_field` (the new field exists) and `inputs_json.calendar_facts.as_of_et` (the
run's wall clock). Producer at both ends: `mech` (mech), `mech` (mech_shadow), `llm` (shadow), `llm`
(llm), `llm` (both repairs), `llm` (build failed). The old rule equals the producer in every scenario.

Limitation, stated at the claim: the harness ctx carries no options expiration ledger, so this probe
does not exercise the rev89 calendar paths. Priority 2 covers them. rev89 intends to change the digest
EXPIRY line and `inputs_json` when a ledger is present.

Result: no production-reachable flag-off difference found in producer, `mech_produced`'s input,
delivered brief text or persisted rows, outside the intended rev89 calendar change.

## Priority 2: the rev89 fixes as live-path code

PARTIAL (run 4): P1, P2 and P3 recorded, verdict written; mutant M1 (fix validation) still to run.

Priority 2 verdict: NOT CLEAN. One major (C3), no blocker. Single leg at max (D252 shape), no second council leg by the brief. P3 and M1 can add evidence to the list below but cannot make this clean, because C3 is measured on the engine path (P1) and at both range endpoints (P2).

### Ranked findings (lines at `0de67d95`)

1. **[major] C3: the BLOCK line is built from a ledger the stale gate has just rejected.**
   `src/booksmart/ai/mech_inputs.py:293` builds `largest` with no staleness check, directly after
   `:285-292` withholds every front fact of the same ledger; it renders at
   `src/booksmart/ai/mech_directive.py:1184-1189` and is bound for the narrative at
   `src/booksmart/ai/narrative.py:61-62` (flag off by default).
   - Breaking input (measured, P1): GC chain with OGV6 2026-09-24 (settles 17:30Z), OG4V6 2026-09-25
     and OGX6 2026-10-27; ledger polled 2026-09-23T23:30Z; brief at 2026-09-24T00:00Z renders
     `EXPIRY: front block unknown (front_context_stale)` and
     `BLOCK: largest listed block 2026-09-24, 57 percent of open interest in blocks expiring after today`
     (`r4/p2r4_probe-0de67d95.txt:125-126`). It names the block that terminates today as the largest
     one expiring after today; the ledger polled at 00:05Z says `2026-10-27, 79 percent` (`:137`).
   - Second input (measured, P1 S5): ordinary weekday, ledger 2026-09-15T23:30Z with a weekly
     expiring 2026-09-16; brief 2026-09-16T00:00Z renders `56 percent` where the fresh ledger renders
     `60 percent` (`:181`, `:191`).
   - Third input (measured, P1 S4d): pipeline stalled after the 2026-09-23T23:30Z ledger; briefs at
     2026-09-24T15:00Z and 2026-09-25T15:00Z both render `largest listed block 2026-09-24, 57 percent`
     (`:161`, `:167`), a block that terminated 2026-09-24T17:30Z.
   - Fourth input (measured at the facts level, P3c): DST Sunday, GC ledger polled 2026-03-08T22:30Z
     with a weekly expiring 2026-03-09 and the J termination block 2026-03-26; at 2026-03-09T00:00Z and
     at 17:31Z `_calendar_facts` returns the front as `front_context_stale` and `largest`
     `('2026-03-26', 0.893)`, where the ledger polled at 00:05Z gives `1.0`
     (`r4/p2r4_dst_naive-0de67d95.txt:56-58`).
   - Reach (analytic): GC only, because `matches_rule` holds only on a GC OG termination date. It hits
     the 00:00Z hourly brief on each GC trading evening whose last 30-minute pipeline run fell before
     00:00Z (`options/engine.py:1258-1263`, cron at minute 0 in `main.py:30`), and every brief
     during a stall.
   - Range (measured, P2): every BLOCK line is identical at `50253eaa`, so the range neither
     introduced nor worsened it. The one addition is step 11's narrative binding of the same stale
     values (P2 diff `:162`), flag off. The rev89 fix left the line by recorded call (plan line 17),
     and that call's reason ("a share, not a date") is refuted: the line prints a date, and the
     share's denominator moves with the date (S5).
   - Why major and not blocker: in `ai/`, `mech_directive.py:1184` is the only reader of `largest`
     (Grep), so it drives no rule and no signal. It is a false fact in the delivered brief text.
   - Smallest fix: M1, two lines after `:293`:
     `if front_reason == _FRONT_STALE:` / `largest, largest_reason = None, _FRONT_STALE`.
     Pin it with a test asserting that `_calendar_facts` on a ledger polled the previous UTC day
     returns `largest is None` with reason `front_context_stale`, and that `_calendar_section` omits
     BLOCK. Validation: M1 below (pending).

2. **[minor] C4: `settled` is decided at poll time and never re-checked at brief time.**
   `src/booksmart/ai/mech_inputs.py:309` passes the poll's settle time through, while the only
   `settled` rule is `src/booksmart/options/expiration_ledger.py:367`, evaluated against the poll's `now`.
   - Breaking input (measured, P1 S4c): GC ledger polled 2026-09-24T17:15Z (front 2026-09-24,
     settles 17:30Z), read by the 18:00Z brief, renders `EXPIRY: front block 2026-09-24 (0 DTE)
     settles 17:30 UTC; ...; volume-weighted gamma 12960000.00 times its norm (provisional)`
     (`r4/p2r4_probe-0de67d95.txt:153`), for a block that settled 30 minutes earlier.
   - Reach (analytic): needs no pipeline run between the settle (17:30Z CDT, 18:30Z CST) and the
     next brief, so a missed or late run such as a non-live spot (`options/engine.py:1348-1357`).
   - Range (measured, P2): identical at `50253eaa` (diff `:182`), so pre-existing.
   - Smallest fix: in `_calendar_facts`, when `front_settles_utc` is not None and
     `now >= front_settles_utc`, set the gamma ratio to None with reason `settled`, which is the rule
     at `expiration_ledger.py:367` applied at read time.

3. **[minor] C1: the GC 00:00Z brief withholds a front block that is still true.**
   `src/booksmart/ai/mech_inputs.py:286`.
   - Breaking input (measured, P1 S4a and S4b): GC ledger polled 2026-09-23T23:30Z, read at
     2026-09-24T00:00Z, renders `EXPIRY: front block unknown (front_context_stale)` (`:125`); the ledger
     polled at 00:05Z renders `front block 2026-09-24 (0 DTE) settles 17:30 UTC` (`:136`). At
     `50253eaa` the 00:00Z brief carried that true line (P2 diff `:159-160`), so the range introduced
     this loss. Same shape on both DST Sundays (P3c `:56`, `:61`).
   - Not higher: it conforms to design `:75`, DECIDED (h) and the pinned test
     `tests/ai/test_mech_inputs.py:359-376`; it renders an honest unknown and never a false fact; it
     costs one brief a day; and the same withhold is what removes the ES `-1 DTE` line
     (P1 S3b; P2 diff `:131-132`), so the UTC-date gate is right for CBOE.
   - Smallest fix: none needed. If the line is wanted (analytic, not probed): re-admit only the front
     date, DTE and settle time of a stale ledger when its settle time is known and later than `now`,
     keeping the ratios withheld. That holds for GC and never for CBOE, whose settle time is unknown.

### Open question

- **C2: a settled CBOE 0DTE front reads as live after 16:00 ET.** `src/booksmart/options/expiration_ledger.py:67-73`
  (midnight stamps dropped, so a CBOE block carries no settle time) with `:367` (`settled` needs one).
  - Input (measured, P1 S1, S2, S3a): NQ ledger polled 2026-09-10T20:25Z (16:25 ET), briefs at
    22:00Z and 23:00Z render `front block 2026-09-10 (0 DTE) settlement time unknown; ...;
    volume-weighted gamma ... times its norm (provisional)` for a block that settled at 16:00 ET.
  - Range (measured, P2 diff `:20-21`, `:28-29`, `:36-37`, `:44-45`, `:82-83`, `:89-90`, `:111-112`,
    `:124-125`, `:144-145`): at `50253eaa` the same briefs said `settles 00:00 UTC; ...;
    volume-weighted gamma unknown (settled)`. That settle time was false, and (analytic, from the
    midnight stamp and `:367`) `settled` held from 00:00Z on the expiry date, so it was also false for
    that whole cash session. The range fixed the cash session and the time, and turned the gamma
    clause after 16:00 ET from `settled` into a provisional ratio.
  - Why open: it is a false fact only if CBOE's delayed payload still lists the same-day expiry with a
    positive bid after 16:00 ET (`options/feeds/cboe_feed.py:249-274` keeps DTE 0 by the payload's ET
    date and drops `bid <= 0`). Not measured: this leg has no post-close payload capture, and the
    brief bars database reads. Ceiling if reachable: minor.
  - Smallest fix if reachable (analytic): in `_calendar_facts`, when `front_settles_utc` is None,
    `front_dte == 0`, `index_close` (`mech_inputs.py:268-272`) is not None and `et.time() >= index_close`,
    withhold the gamma ratio with reason `settled`.

### Refuted

- R1, H2.6 (a real settle carries a midnight stamp and is dropped). **Measured, P3a.**
  `expiry_datetime_utc` (`options/feeds/config.py:96-106`) gives aware UTC 18:30Z on 2026-03-06 (CST),
  17:30Z on 2026-03-09 (CDT, the day after spring forward), 17:30Z on 2026-10-30 (CDT), 18:30Z on
  2026-11-02 (CST, the day after fall back), 17:30Z on the J termination 2026-03-26 and 18:30Z on the
  Z termination 2026-11-24, and `_Totals.add` keeps every one (`r4/p2r4_dst_naive-0de67d95.txt:6-11`).
  Dropped, as intended: CBOE's midnight UTC, a replay date-only ISO value and a bare `date` (`:13`, `:14`, `:17`).
- R2, naive against aware `as_of` at `mech_inputs.py:286`. **Measured, P3b.** For the ledger polled
  2026-09-23T23:30Z, the live aware value, its JSONB `str()` form, an ISO `Z` string, the same instant
  at `+02:00` and the same instant as ET all give the same answer: fresh at 23:45Z, stale at 00:00Z
  and 01:00Z (`:22-36`). A naive value is read in the host's local zone: `as_of` 2026-09-24 01:00
  read at 01:30Z is fresh when aware and `front_context_stale` when naive on this UTC+2 host (`:50-51`).
  No live source produces a naive `as_of` (analytic: the aware engine clock at `expiration_ledger.py:386`,
  and `str()` keeps `+00:00`).
- R3, DST at the gate. **Measured, P3c.** On spring forward (ledger 2026-03-08T22:30Z) and fall back
  (ledger 2026-11-01T23:30Z) the gate is fresh before 00:00Z, stale at 00:00Z and on the next
  afternoon, and a ledger polled at 00:05Z is fresh with the right settle instant (17:30Z and 18:30Z)
  (`:54-63`). It compares UTC dates, which DST does not move.
- R4, a missing or unparseable `as_of` fails open. **Behaviour measured, P3b:** both skip the gate, so
  the 23:30Z ledger renders `front=2026-09-24 dte=0` at 00:00Z and 01:00Z (`:44-48`). **Unreachable
  (analytic):** the only production ledger goes through `derive_front_context`
  (`options/engine.py:612-614`), which always sets `front.as_of` (`expiration_ledger.py:376-388`).
- R5, a non-UTC aware settle printed as UTC (`mech_directive.py:1155` formats `%H:%M` with no
  conversion). **Behaviour measured, P3a:** a replay ISO value `2026-09-24T12:30:00-05:00` passes
  `_Totals.add` unconverted (`:15`), so it would print as `12:30 UTC`. **Unreachable (analytic):** the
  live GC stamps are UTC (`:6-11`), CBOE stamps are dropped, and only the replay feed parses offsets.
- R6, found by P3: a block mixing a naive and an aware settle raises
  `TypeError: can't compare offset-naive and offset-aware datetimes` at `expiration_ledger.py:71`
  (`:18`). **Unreachable (analytic):** a feed builds every quote's expiry the same way.

Not covered by this leg: DST was attacked in the two rev89 functions only. The baseline's clock
matching by UTC seconds of day (`options/repository.py:378-396`) was not probed.

Cull so far: 10 raw (H2.1, H2.2, H2.6, C3, C4, naive `as_of`, DST, missing `as_of`, non-UTC settle
render, mixed naive and aware settles) -> 3 verified (C3 major, C4 minor, C1 minor, where C1 is H2.1)
-> 6 refuted (R1 to R6) -> 1 open (C2, which is H2.2).

### Code read at `0de67d95` (analytic: `git show 0de67d95:<path>` plus Grep)

- `options/expiration_ledger.py:51` `_MIDNIGHT = time(0)`; `_Totals.add` (`:60-73`) keeps
  `settles_utc` only when `quote.expiration` is a `datetime` whose `.time()` is not midnight. The
  comparison reads the wall time of whatever tzinfo the datetime carries (not UTC-normalised).
  `derive_front_context` (`:321-388`) sets `settles_utc = max(front block settles)`,
  `gamma_ratio_unavailable_reason = SETTLED` when `now >= settles_utc` (`:367`), and `as_of=now` (`:386`).
  `_build_block` withholds a block's OI when `expiration <= evaluation_date` (`:257`), and
  `_select_largest` ranks only blocks carrying OI (`:273-293`), so `largest` and its share are
  evaluated against the ledger's own date. `_matches_rule` answers True only on a GC OG termination
  date (`:296-309`), so the BLOCK line is effectively GC-only.
- `ai/mech_inputs.py:264` `today = now.astimezone(timezone.utc).date()`; `:285-292` withholds every
  front fact under `front_context_stale` when `as_of`'s UTC date differs from `today`; `:293` builds
  `largest` from the same ledger with no staleness gate; `:308` `front_dte = (front_expiration - today).days`.
- `ai/mech_directive.py:1150-1178` `_expiry_line`; `:1181-1189` `_calendar_section` renders
  `BLOCK: largest listed block <date>, <pct> percent of open interest in blocks expiring after today`
  whenever `largest` is set and `matches_rule`.
- Live feed of these facts: `ctx["options"]` is the in-memory `_latest_snapshot`
  (`ai/context_engine.py:227-231`, no age check). CBOE (ES, NQ) quotes carry a midnight-UTC expiry
  (`options/feeds/cboe_feed.py:330-335`). GC (Rithmic) quotes carry `expiry_datetime_utc(date,
  "12:30", "America/Chicago")` (`options/feeds/nats_options_feed.py:1320-1323`, `:1550-1566`;
  `products/gc.py:82-83`), and `_evict_expired_quotes` drops a GC quote at its exact expiry instant
  (`nats_options_feed.py:1371-1378`). `_available_expirations` (the midnight third-Friday list) is
  assigned at `:216` and `:1928` and read nowhere, so it never reaches a quote. Engine clock is aware
  UTC (`options/engine.py:1343`); brief clock is aware UTC (`ai/orchestrator.py:2626`, `:2948`).
- Stream pipeline: `_pipeline_due` is elapsed-since-last-run >= 30 min (`options/engine.py:1258-1263`),
  so its phase is not aligned to the hour; a non-live spot skips the pipeline and leaves
  `_latest_snapshot` as it was (`:1348-1357`); `_latest_snapshot` is replaced only at `:1400`.
- Schedules: hourly brief cron at minute 0 of every hour (`main.py:30`, `:5036-5041`), session-open
  brief at 22:00Z and 23:00Z (`main.py:5042-5047`). NQ polls only inside `is_poll_window_open`
  (`cboe_feed.py:184-191`, wrapped at `main.py:4267-4308`).
- The codebase's own "session day" is the UTC date: the baseline picks one snapshot per
  `fetched_at.date()` clock-matched by UTC seconds of day (`options/repository.py:378-396`, `:427`),
  and plan DECIDED (h) (plan line 564 at `0de67d95`) counts `front_dte` from now's UTC date. The test
  `tests/ai/test_mech_inputs.py:359-376` pins a 22:00Z brief on the poll's UTC date as
  `same_session` (not stale).
- Recorded call (plan line 17 at `0de67d95`, status log of the rev89 fixes): "The BLOCK line's share
  is left as evaluated at poll time when the front is stale; it is a share, not a date, and the
  reviewer scoped F2 to the front facts."
- The CALENDAR FACTS section reaches the delivered brief text (`ai/orchestrator.py:2238`, digest plus
  directive block) and the step 8-9 review's F5 records it as part of the micro signal prompt.
- Added in run 4 after P1: `largest` has one reader in `ai/`, `mech_directive.py:1184` (Grep for
  `\.largest` over `mech_directive`, `mech_inputs`, `narrative`, `orchestrator`); the only production
  ledger build is `options/engine.py:612-614` (`ledger_payload(derive_front_context(build_expiration_ledger(...)))`).

### Probe P1 (measured): run 3's engine-path probe, re-run by run 4

- Script: `scratchpad/r4/p2r4_probe.py`, a byte copy of `scratchpad/r3/p2probe.py` (SHA256
  `C3426E81...0C814BD39` for both). It builds chains through the real `CboeOptionsFeed._snapshot_from_payload`
  (ES, NQ) or `OptionQuote`s with `expiry_datetime_utc` and the eviction rule (GC), runs
  `OptionsEngine._calculate_from_chain`, then `build_synth_inputs` and `synthesize_directive`.
- Command (PowerShell, cwd `tree_0de67d95`): `$env:PYTHONPATH="<scratchpad>\tree_0de67d95\src";
  python -u <scratchpad>\r4\p2r4_probe.py <scratchpad>\tree_0de67d95 > <scratchpad>\r4\p2r4_probe-0de67d95.txt 2>&1`.
  Exit 0, 192 lines; output line 1 shows `booksmart` imported from `tree_0de67d95\src`.
- Deciding lines (`r4/p2r4_probe-0de67d95.txt`):
  - S4a, GC across OGV6 termination (2026-09-24, CDT). Ledger polled 2026-09-23T23:30Z (`:114-115`):
    front 2026-09-24 OG, `settles_utc=2026-09-24 17:30:00+00:00`, largest 2026-09-24, share 0.568,
    `matches_rule=True`. Brief 2026-09-24T00:00Z off that ledger (`:125-126`):
    `EXPIRY: front block unknown (front_context_stale)` and
    `BLOCK: largest listed block 2026-09-24, 57 percent of open interest in blocks expiring after today`.
    Fresh ledger at 00:05Z the same UTC date (`:132`, `:136-137`): `EXPIRY: front block 2026-09-24 (0 DTE)
    settles 17:30 UTC; ...` and `BLOCK: largest listed block 2026-10-27, 79 percent ...`.
  - S5, GC ordinary weekday, weekly G3W expiring 2026-09-16. Stale 00:00Z brief (`:181`):
    `BLOCK: largest listed block 2026-09-24, 56 percent ...`; fresh 00:05Z (`:191`): `60 percent`.
  - S4d, GC pipeline stopped after the 2026-09-23T23:30Z ledger. Briefs 2026-09-24T15:00Z (`:161`)
    and 2026-09-25T15:00Z (`:167`) both render `BLOCK: largest listed block 2026-09-24, 57 percent of
    open interest in blocks expiring after today`, a block that terminated 2026-09-24T17:30Z.
  - S3b, ES ledger 2026-09-10T23:45Z whose front is 2026-09-10 (`:86`): the 00:00Z brief withholds it
    (`:96`), which prevents a `-1 DTE` line. S4a (`:125`) against S4b (`:136`): for GC the 00:00Z brief
    withholds a front block, DTE and settle time that the fresh ledger five minutes later repeats.
  - S1 (NQ, EDT) briefs at 22:00Z and 23:00Z (18:00 and 19:00 ET) off the 20:25Z poll (`:24`, `:30`),
    S2 (NQ, EST) at 23:00Z (`:64`) and S3a (ES) at 22:00Z (`:81`) render the settled 0DTE block as
    `front block <poll date> (0 DTE) settlement time unknown; traded volume ...; volume-weighted gamma
    ... (provisional)`. The synthetic legs carry `bid 10.0`; whether a real CBOE payload keeps a
    positive bid on a leg after its 16:00 ET settlement is not measured.
  - S4c, GC ledger polled 2026-09-24T17:15Z (`:140-143`, settles 17:30Z, `gamma_reason=None`), read at
    18:00Z (`:150-154`): `EXPIRY: front block 2026-09-24 (0 DTE) settles 17:30 UTC; ...; volume-weighted
    gamma 12960000.00 times its norm (provisional)`.
- Verdicts: **C3 confirmed** (the stale gate leaves BLOCK rendering from the aged ledger; the named
  block and the share disagree with the fresh ledger on the same UTC date, and during a stall it names
  a block that has already terminated). **C1 confirmed as behaviour** (GC loses a true EXPIRY line in
  the 00:00Z brief; for ES the same withhold is the correct one). **C2 confirmed as behaviour, not yet
  as a false fact**: under the codebase's UTC session day the line is arithmetically consistent, and it
  turns on the unmeasured CBOE post-settlement bid. **C4 confirmed** (S4c: a settled block's gamma
  reads provisional when the brief follows the settle but the ledger does not).
- Recorded call challenged with evidence: plan line 17's reason, "it is a share, not a date", is
  contradicted by `mech_directive.py:1187` (the line prints `largest.expiration`, a date) and by S5
  (the share's denominator is "blocks expiring after today", so it moves when the date does).

### Mutant M1 (fix candidate for C3), text written before application

File `wt-step10/src/booksmart/ai/mech_inputs.py` (byte-identical to `0de67d95`), line 293.

Old (one line, exact bytes, 4-space indent):

```
    largest, largest_reason = (None, ledger_reason) if ledger_reason else _largest(ledger)
```

New (the same line followed by two added lines, same line ending):

```
    largest, largest_reason = (None, ledger_reason) if ledger_reason else _largest(ledger)
    if front_reason == _FRONT_STALE:
        largest, largest_reason = None, _FRONT_STALE
```

Restore: write the original bytes back in a `finally`, compare SHA256 with the pre-mutant hash, then
`git -C wt-step10 status --porcelain` must print nothing.

### Probe P2 (measured): the same script at the range's base, to separate the range from what it inherited

- Command (PowerShell): `$env:PYTHONPATH="<scratchpad>\tree_50253eaa\src"; cmd /c "python -u
  <scratchpad>\r4\p2r4_probe.py <scratchpad>\tree_50253eaa > <scratchpad>\r4\p2r4_probe-50253eaa.txt 2>&1"`.
  Tree `tree_50253eaa`. Python exit 0, 169 lines; line 1 shows `booksmart` imported from
  `tree_50253eaa\src`. The PowerShell call as a whole reported exit 1, from a chained
  `git -C tree_50253eaa rev-parse HEAD` in an extraction that is not a repository; the python step
  returned 0.
- Diff: `git diff --no-index r4/p2r4_probe-50253eaa.txt r4/p2r4_probe-0de67d95.txt`, saved as
  `r4/p2r4_probe-diff-50253eaa-0de67d95.txt` (224 lines).
- Deciding lines (diff file):
  - C3: every BLOCK line is unchanged context: `:153` and `:161` (S4a 23:30Z and stale 00:00Z, both
    `2026-09-24, 57 percent`), `:169` (S4b fresh, `2026-10-27, 79 percent`), `:192` and `:200` (S4d
    stall), `:215` (S5 stale, 56 percent), `:223` (S5 fresh, 60 percent). Step 11 adds the bound
    values line; for the stale S4a brief it is `'largest_block_expiration': '2026-09-24',
    'largest_block_oi_share': '0.57'` (`:162`).
  - The rev89 gate: at `50253eaa` the stale briefs rendered `(-1 DTE)` fronts, NQ S1 `:52`, `:60`,
    `:68`, S2 `:96`, ES S3b `:131`, and GC S4d at 2026-09-25T15:00Z `front block 2026-09-24 (-1 DTE)
    settles 17:30 UTC` (`:198`); each is `EXPIRY: front block unknown (front_context_stale)` at
    `0de67d95`. The same gate removed a TRUE line at GC S4a 00:00Z: `front block 2026-09-24 (0 DTE)
    settles 17:30 UTC` (`:159`) became `front block unknown (front_context_stale)` (`:160`).
  - The `_Totals.add` midnight rule: every same-date CBOE line changed from `settles 00:00 UTC; ...;
    volume-weighted gamma unknown (settled)` to `settlement time unknown; ...; volume-weighted gamma
    <x> times its norm (provisional)` (`:20-21`, `:28-29`, `:36-37`, `:44-45`, `:82-83`, `:89-90`,
    `:111-112`, `:124-125`, `:144-145`).
  - C4: S4c's 18:00Z line `front block 2026-09-24 (0 DTE) settles 17:30 UTC; ...; (provisional)` is
    unchanged context (`:182`).
- Verdicts: **C3 pre-existing** (identical at both endpoints; the range adds only the flag-off
  narrative binding). **C4 pre-existing.** **C1 introduced by the range**, by design. **C2 changed by
  the range**: the cash-session gamma and the false `00:00 UTC` settle time are fixed, and the
  post-16:00 ET gamma clause moved from `settled` to a provisional ratio.

### Probe P3 (measured): DST settle stamps, the midnight test, naive against aware `as_of`

- Script: `scratchpad/r4/p2r4_dst_naive.py <tree>`, self-contained (it imports only from the tree
  and writes nothing). P3a feeds `expiry_datetime_utc` stamps and other representations through
  `_Totals.add`; P3b replaces `front.as_of` on a real GC ledger built by
  `OptionsEngine._calculate_from_chain` and calls `_calendar_facts`; P3c builds GC ledgers on both
  2026 DST Sundays.
- Command (PowerShell): `$sp="<scratchpad>"; $env:PYTHONPATH="$sp\tree_0de67d95\src"; cmd /c "python -u
  $sp\r4\p2r4_dst_naive.py $sp\tree_0de67d95 > $sp\r4\p2r4_dst_naive-0de67d95.txt 2>&1"`. Tree
  `tree_0de67d95`. Python exit 0, 63 lines. Line 1 shows `booksmart` imported from
  `tree_0de67d95\src`; line 2 `python 3.12.10 | TZ env: None | host local offset: 2:00:00`.
- Deciding lines (`r4/p2r4_dst_naive-0de67d95.txt`): P3a `:6-11` (GC stamps 18:30Z CST and 17:30Z
  CDT, never midnight, all kept), `:13-17` (CBOE midnight, replay date-only and a bare date dropped; a
  CT-offset replay value and the JSONB `str()` form kept), `:18` (mixed naive and aware raises
  `TypeError`); P3b `:22-36` (five aware representations agree), `:37-42` (naive 23:30 agrees only
  because 21:30Z is the same UTC date), `:44-48` (unparseable and absent skip the gate), `:50-51`
  (naive 01:00 is stale where aware is fresh); P3c `:54-63` (identical gate behaviour on both DST
  Sundays; `largest` 0.893 stale against 1.0 fresh on each).
- Verdicts: R1, R2 and R3 **refuted, measured**. R4, R5 and R6 **refuted as unreachable**: the
  behaviour is measured, and the reason no live input reaches it is analytic. **C3 confirmed again**
  on the spring-forward Sunday (`:56-58`). **C1 confirmed again** on both DST Sundays (`:56`, `:61`).
