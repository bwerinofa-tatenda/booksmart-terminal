# Options page fixes, package B (2026-09-19)

## STATUS

- **STATUS:** implemented and verified (priority row 5), on branch `options-fixes` at `3a42646f`
  on top of package A, not yet in `main`. The CONTRACT is FROZEN 2026-09-27. S1 to S18 are done,
  and every check is green. It waits for the batch 2 integration branch, the review, and the
  operator's go in words for the deploy
- **LAST UPDATED:** 2026-09-27T09:50:16Z, at S18's close. Before that, 09:33:59Z at the full
  suite's re-run, 09:27:05Z at its first run, 06:39:54Z at the S17 close, and 06:28:07Z at the
  S17 harness start
- **DONE (S18, the close, 2026-09-27, the session):**
  - The full suite's re-run at `69520ad6`, 09:33:59Z to 09:38:14Z: `8454 passed, 1 skipped, 26
    deselected, 242 warnings in 248.74s`, `EXIT=0`
  - `3a42646f` corrects `_calculate_dte`'s docstring in `options/uoa/detector.py` to trading
    days: B1 pointed the method at `trading_dte` and left "Calendar days", the name-versus-body
    mismatch D-B1d deleted `calendar_dte` to avoid. `tests/options/test_uoa_detector.py` `70
    passed`, ruff clean
  - The bridge's xUnit in the SDK container at `3a42646f` (`scratchpad\ob-xunit.out`, 09:41:24Z
    to 09:42:16Z, 2,974 MB available against the 1,800 floor): `Passed! - Failed: 0, Passed:
    276, Skipped: 0, Total: 276`, `EXIT=0`
  - The pre-deploy `ADD COLUMN` probe (`## Risks and escalation` item 4), 09:42:45Z, with
    `set local lock_timeout = '5s'` added so it can't queue behind a writer: `BEGIN`, `SET`,
    `ALTER TABLE`, `ROLLBACK`, and no `probe%` column left. The live head is `0047`
  - `4ab3be94` in `main` writes the rows: S8p's is D604, now carrying its measured
    `SKEW_SHIFT` count, **0**; D607 is D-B8d's stopgap (owner B8, trigger measured at 156,559 rows
    today); DE-78 is B1 with B5, DE-79 the holiday horizon, DE-80 the dead `snapshot_adapter`
    DTE. DE-81 is package A's D-A1.10
  - The 38 untracked `oa-*`, `ob-*` and `options-*` files in the worktree root are removed, with
    the bridge's `bin/` and `obj/` from the xUnit run; `git status` there prints nothing
- **DONE (S18, the full suite's first run, 2026-09-27):** at `eb10f5af`, `1 failed, 8453 passed,
  1 skipped, 26 deselected` in 219 s. The failure was
  `test_indicator_event_persistence_uses_single_batch_writer_path`: S16l adds `session_volume` to
  the `uoa_events` row and the test's expected row lacked the key. The plan's S16 checks never
  run that file. Control: the test passes on `main` at `97c18838`. `69520ad6` gives the UOA
  fixture `session_volume=400` with `open_interest=160` (the 2.5 ratio still holds) and expects
  both; the file `9 passed`, ruff clean. Mutants on `core/models.py`'s row write
  (`scratchpad\ob_persist_mutants.py`): P1 `None`, P2 `event.volume`, P3 `event.open_interest`,
  each `1 failed`; restored by SHA-256, tree clean
- **DONE (S18 so far, 2026-09-27, the session, in the worktree):** at `820e0ee5`, C1 `41 passed`,
  C2 `19`, C3 `15`, C4 `33`, C5 `116`, C8 `93`, C11 `102 passed, 2 warnings`, C9 `All checks
  passed!`, C10 `rows=116`, `not_resolved=0`, exit 0; C6 `68 passed`. **C7 was red**: `tsc -b`
  exit 2 on two TS2322 errors, `gex.test.ts(7,3)` (`unavailable_reason` missing from the
  `bucket()` helper) and `OptionsModules.test.tsx(21,3)` (`netGexPrev` and `prevTs` missing from
  `source()`). Root cause: B3 and B6 made those fields required as the plan's REPLACE text says
  (lines 1876 and 3131), and no step edits either helper; the plan never names `gex.test.ts`.
  Not pre-existing, because the fields exist only on this branch. `eb10f5af` adds the three
  fields as `null`; nothing under those tests tells `null` from a missing field (`composeGex`
  never reads it, `ZeroDteModule.tsx:60` reads `?? null`, and only `OptionsPage` reads
  `netGexPrev`). After it: C7 exit 0 with no output, the five options and chart files `79
  passed`, and the whole `npx vitest run` `200` files, `2708 passed`, in 126 s
- **DONE (S17, 2026-09-27, the session):** `scratchpad\ob-mutants.out` at `eb525496`: M1 to M29
  and M5b killed, each by its named test, except **M13**, which failed only the D-B7b arm. The
  D-B7c arm was vacuous: `set_status_callback` publishes the current status at registration, so
  `assert published != []` passed whatever the snapshot did (mechanism). `820e0ee5` rewrites the
  arm to arrange a subscribed feed waiting for its first quote, assert registration reports that,
  and assert the snapshot leaves `(True, "")`; `89 passed`, ruff clean. Re-run at `820e0ee5`
  (`scratchpad\ob-mutants-m13.out`): M13 `2 failed` (D-B7b and D-B7c arms), and the new
  **M13b** (`if self._awaiting_first_quote and not is_snapshot:`, the gate alone) fails only the
  D-B7c arm, `1 failed, 136 passed`. Baselines `137`, `167`, `23`, `57` passed; tree clean after
- **DONE (implementation, 2026-09-27):**
  - Leg 2 (Space Bunny, Zen, max), dispatched about 05:34Z, committed S8q and S9 to S15:
    `48b42147` S8q1, `a09ec22a` S8q2, `69ed05b2` S8q3, `324fbc81` S9, `45f03203` S10, `26844544`
    S11, `2ff437e9` S12, `acdecfe3` S13, `d8e8a1e5` S14, `7d2b761f` S15. The pre-commit hook
    refused S16, because `scripts/comment_budget.py` scored the new migration's docstring at 16
    lines against a cap of 15, and the leg stopped as its brief said. The session joined two
    docstring lines of `alembic/versions/0048_uoa_events_session_volume.py` into one, re-ran the
    step's tests (`5 passed`) and ruff (clean), and committed `eb525496` S16. Log
    `scratchpad\ob-leg2.log`
  - Leg 1 (Space Bunny, Zen, max), dispatched 01:47:56Z, committed all eight steps: `ab105392`
    S1, `340c7c66` S2, `41ebb245` S3, `35e26fa1` S4, `e32aaa47` S5, `b9872649` S6, `a4bc6dc0` S7,
    `78398e71` S8, tree clean. Its last command, `tests/options -q`, printed `2 failed, 621 passed`
    (P95); the log was last written 02:07:57Z. The harness then killed the leg's shell for low
    memory, before the leg's after-S8 vitest run and its report, and it was not restarted
  - S8q written into this file (after S8p; P91 to P95, P92b; M23 to M29). Measured in the scratch
    worktree `C:\Users\Tatenda Bwerinofa\Projects\bs-pcred` at `78398e71`: red `3 failed, 19
    passed` on the three `TypeError`s; green `231 passed` on the five-file line and `626 passed`
    on `tests/options`; ruff clean; M23 to M29 killed. Each of the 14 FINDs matches once at
    `78398e71` (`scratchpad\ob_s8q_findcount.py`: `rows=14 not_once=0`), and applying the 14
    pairs reproduces the tested files byte for byte (`scratchpad\ob_s8q_apply_compare.py`:
    `differ=0`)
  - The full suite on `bs-pcred` (S1 to S8 plus S8q), 02:20:06Z to 02:25:34Z: `8433 passed, 1
    skipped, 26 deselected`, 0 failed, against package A's `8417 passed`. No leg 1 regression
    outside `tests/options`
  - Leg 1's red commits re-run alone in `bs-pcred`: S1 `4 failed, 1 passed` and `1 failed, 8
    passed`; S3 `2 failed, 1 passed` and vitest `2 failed | 37 passed`; S5 `2 failed` on
    `KeyError: 'unavailable_reason'`; S7 `2 failed` and vitest `2 failed | 18 passed`. Each fails
    for the reason its step states. Two differ in shape only: S3's splitter test compares the
    whole row, so it reads as an array diff whose one changed field is `"null"` against `"n/a"`;
    S7's vitest has two failures where the plan predicted one, because the history mock and the
    live event builder both still emit `UNUSUAL_RATIO`, and the leg's edit matches S7b exactly.
    After S8, vitest over `src/types/guards.test.ts src/features/options`: `89 passed`
  - Leg 2's files are in the worktree root, untracked: `options-b-step-s8q.md`, a verbatim copy of
    S8q written by `scratchpad\ob_s8q_stepfile.py` from this file at `fa1d7e0c`
    (`identical=True`), whose 14 FINDs still match once at `78398e71`; `ob-msg-s8q1.txt` to
    `ob-msg-s8q3.txt`, each passing `commit_msg_check.py`; and the brief, now carrying S8q first.
    `bs-pcred` is removed, its `node_modules` junction first (`298` entries in the real
    `node_modules` before and after)
  - Gate 0 in the worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-options-fixes` at
    `1f898b90`: `rows=116`, `not_resolved=0`, exit 0. Because that instrument scores `412d7e88`, the
    same 116 blocks were also scored against the branch's working tree
    (`scratchpad\ob_find_count_head.py`): every one matches exactly once, the three AFTER-A rows
    included, and S8o's needle reads `es=1 gc=1 nq=1`
  - S0: `1` and `1`
  - P68 and P69 re-measured, because the image was rebuilt: `booksmart-booksmart` is now
    `2026-09-25T16:34:55Z`. Read from inside that image (`docker run --rm --network none
    --entrypoint sh booksmart-booksmart`), `calibration.py:88-94` still indexes `sd["max_dte"]`,
    `sd["max_delta"]` and `sd["min_contracts"]` by name, and `products/templates.py:160` still types
    `short_dated: dict[str, float] | None`. Both files are unchanged from the image's `main`
    revision to `1f898b90`, so the deployed image ignores the three new template keys
  - `0048` is free: no `alembic/versions/0048*` on any ref or in any worktree
  - baselines at `1f898b90`: package A's full suite `8417 passed`; `tests/options` `610 passed` in
    9.19 s; vitest warmed (5 s), the five options files `86 passed`. Package A added six tests to
    `test_rithmic_feed.py` (86, where the plan counted 80) and two to `test_gex_buckets.py` (14, not
    12), so S13's first verify is `2 failed, 87 passed`, S14's first is `93 passed`, and S17's M5b
    is `1 failed, 22 passed`. No other verify file moved since `412d7e88`
- **LAST UPDATED (plan, before implementation):** review round 1 applied in full, down to the disposition table. Counted on disk
  now: `## CONTRACT` (**8 deliverables**, **11 checks**, **9 anti-goals**, `**FROZEN:**` left
  undated), `## Read this first` (**8 operator-facing choices**), `## The 173-row burst`,
  `## Premises` **P1 to P90**, `## Decisions` (D-B1a to D-B7f, then D-B8a to D-B8g), the steps
  (which carry no `##` heading of their own: conventions, Gate 0, S0, the **eight** red/green
  pairs **S1 to S16**, the mutation pass **S17** with 23 mutant rows, and the close **S18**),
  `## Risks and escalation` (four high-risk surfaces, four exposures, five hard stops),
  `## Working notes`, and `## Review round 1, disposition`, one row per K finding. **4,666 lines.**
  `tasks/options-fixes-b-find-count.py` is unchanged by this leg, is ruff clean, and Gate 0
  quotes its re-measured output: `rows=116`, `not_resolved=0`, exit 0. Gate 0's three warning
  notes (base-not-HEAD, the two LF targets, S8o applying to three files) stand as written.
- **TOOLS (leg 9, 2026-09-20):** Bash and PowerShell both answered the D484 three-part probe at
  leg 9 start. Side-effect files read back by CONTENT against tokens minted that turn
  (`psprobe-leg9-k7q2.txt` -> `probe-ps-leg9-20260920-k7q2`,
  `bashprobe-leg9-m4x8.txt` -> `probe-bash-leg9-20260920-m4x8`); the impossible-empty read-back
  `git rev-parse HEAD` returned `a696b6d88f5f2c4cd79763aab85aa350ea9e4345` on both shells;
  `git worktree list` counted **7** (leg 8 pruned four dead entries; the brief records 7 as the
  number to hold). Every count and measurement in this leg is taken in PowerShell, because Bash
  has lost stdout on this host after passing its own probe. **Re-probed after a compaction**, the
  same day: PowerShell wrote and read back `leg9-resume-069b1919a2` by CONTENT from a uniquely
  named file, `git rev-parse HEAD` returned the same sha, and `git worktree list` still counted
  **7**.
  *Leg 7's entry, kept because it records what the FIND counts were taken against:* both shells
  probed on 2026-09-19 at `412d7e88`; a mid-run re-probe returned `643c5ebc`, two `tasks/`-only
  commits later, touching no file any FIND block names. Keep reading and scoring against
  `412d7e88`.
- **DECIDED:** the 173-row burst is a **defect**, and it is subscription snapshots of last trades
  persisted as prints (P1 to P13); it becomes deliverable B7. The deliverables, the checks and the
  anti-goals are in `## CONTRACT`. The operator-facing choices are in `## Read this first`.
  Review round 1 (`tasks/options-fixes-b-review-2026-09-20.md`, 1 blocker, 3 majors, 8 minors) was
  adjudicated in `tasks/options-bugs-2026-09-18.md` "Adjudication of leg 8": K1 to K8 and K10 to
  K12 accepted, K9 rejected. Those rulings are settled and are not re-argued here, and what each
  one changed is the table in `## Review round 1, disposition`, which is where the per-finding
  record moved when this block was rewritten. **K9's conditional fired**, so S13b's assert moved to
  the public `fetch_chain` seam (P70 to P72). **K12 came back as deliverable B8**, whose red,
  green, 27 FIND blocks and eight mutants were all applied and measured in a scratch copy of
  `412d7e88` on 2026-09-20 rather than predicted. **2026-09-25: the eight choices in
  `## Read this first` stand as written**, D-B5b/c's severity ladder on absolute dollars included;
  the operator went with my recommendations (D298, `tasks/operator-rulings.md`). That isn't a go.
- **NEXT:** nothing in this file. The branch goes into the batch 2 integration branch with rows 3,
  4 and 6, as `tasks/priority-order-2026-09-25.md` states; the review and the deploy are that
  batch's. After the deploy, two reads belong to this package: the `is_snapshot` counter read in
  `## Risks and escalation` (OPEN 1), and the deploy time written into
  `tasks/options-reversal-2026-09-24.md`'s STATUS (DOWNSTREAM). Leg 1's log, for the record:
  `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\ob-leg1.log`
- **DECIDED (implementation, 2026-09-27, mine):** S8q is a B2 defect the plan's census missed
  (P94), fixed inside this task. `n/a` is the sentinel, because the prompt builder and the card
  already print it for an absent OI coverage, zero gamma, and zero delta; the page's em dash is
  unchanged. S8q runs before S9, because S10's `tests/options` verify is red without S8q1. It goes
  to the leg like every other step, and S18's B2 row carries it: it never reached production, so
  it gets no row of its own.
- **DECIDED (implementation, 2026-09-27, mine):** S8p's work-inventory row and S18's four rows are
  written by the session in `main`, not by a leg on the branch: the branch's copy of
  `docs/work-inventory.md` predates D603, and the allocator rule reads the highest number from
  `main`'s copy. S17, the mutation pass, is the session's, as in package A. The session dated
  `**FROZEN:**`.
- **DECIDED (implementation, 2026-09-27, mine):** the session made S16's docstring fix and
  committed S16 itself rather than re-dispatching. The leg stopped on the hook's refusal as its
  brief said, and the fix joins two lines of a docstring, which changes no behaviour.
- **NEXT (plan, before implementation):** nothing in this file is left to write. The plan is ready to dispatch, and the
  dispatching session owns the four things no step may run: the whole-suite
  `PYTHONPATH=src python -m pytest tests -q`, `cd frontend; npx tsc -b` (C7), the dotnet SDK
  container for B7's bridge edits, and the pre-deploy `ADD COLUMN` probe in
  `## Risks and escalation` item 4. It also runs one warm-up `npx vitest run` before dispatching,
  per `## Conventions`, and checks each step's commands against Cline's 30 s cap (`AGENTS.md`,
  model routing). On a go in words, the dispatching session dates `**FROZEN:**` before the first
  implementation commit. Until 2026-09-25 this read "The operator dates `**FROZEN:**`".
- **OPEN:** four items, and none of them blocks writing the code.
  (1) Whether Rithmic populates `is_snapshot` cannot be observed until the bridge forwards it. B7
  is written so a flag that is never true leaves behaviour unchanged, and `## Risks and escalation`
  carries both branches of the post-deploy counter read.
  (2) Whether `ADD COLUMN` succeeds against the compressed `uoa_events` chunks **today**. P83 is a
  precedent from `0015`, not a measurement of the current chunks; the probe, and the hard stop if
  it errors, are in `## Risks and escalation` item 4. **Closed 2026-09-27T09:42:45Z**: the probe
  returned `ALTER TABLE` and rolled back (DONE, S18).
  (3) P68 and P69 expire on a rebuild. If `docker image inspect booksmart-booksmart --format
  '{{.Created}}'` no longer returns `2026-09-14T16:34:44Z` when package B lands, re-run the
  container-side read before the first `config/` or `skills/` edit. **Closed 2026-09-27**: it
  returned `2026-09-25T16:34:55Z`, the read was re-run against that image, and it holds (DONE).
  **Re-measured the same day after the batch 1 rebuild**: the image now reads
  `2026-09-27T05:26:38Z`, and inside it `calibration.py:91-93` still indexes the three keys by
  name and `products/templates.py:160` still types `short_dated: dict[str, float] | None`, so the
  deployed image still ignores the new template keys.
  (4) **B8 is new in this plan and no reviewer has read it.** Review stops at two rounds and this
  was round 1, whose blocker the reviewer verified itself, so B8 is covered by the per-phase review
  at implementation rather than by a round 2. The handover says so.
- **DOWNSTREAM (2026-09-24):** the GEX weight change moves `total_gex`, the regime, and the walls on
  all three products. `tasks/options-reversal-2026-09-24.md` Phase 2 restarts its session count at
  this package's deploy, so record the deploy time in that file's STATUS.

## CONTRACT

**FROZEN:** 2026-09-27

### Deliverables

1. **B1 — DTE counts trading days, on one definition.** A new
   `src/booksmart/options/trading_dte.py` counts business days off the CME holiday table the repo
   already has. `OptionsEngine._bucket_dte` and the UOA detector's DTE both delegate to it, so the
   `0dte`/`1dte` buckets, the UOA `dte` field, the `0 / <=1 / <=7 / >7` chips and the `0d`/`1d`/`7d`
   row labels all move together. On a Friday, 1 DTE is Monday's expiry.
2. **B2 — P/C is absent, not 1.00, when call volume is zero.** `pc_ratio` leaves the engine as
   `None`, the page renders the dash it already uses elsewhere, and the PC TREND component reads
   `n/a` instead of `+0.00`.
3. **B3 — the 0DTE surface never rests on structurally stale open interest.** A DTE<=0 quote is
   weighted by volume alone and never borrows OI. When the whole `0dte` bucket has zero volume the
   bucket is published unavailable carrying the expiration ledger's own reason string, and
   0DTE FOCUS renders that reason instead of gauges built on nothing.
4. **B4 — `SKEW_SHIFT`, its wire name `UNUSUAL_RATIO`, and `ACCUMULATION` are deleted end to end**
   (detector types, summary and provider labels, snapshot adapter, serializer map, frontend
   vocabulary, mocks, tests, the three `skills/*/options_flow.md` sentences), with a
   `docs/work-inventory.md` row recording the IV-surface build that would revive the type.
5. **B5 — `SHORT_DATED_OTM` severity spreads over four levels on premium**, with per-product cut
   points in each product template, plus the rolling-premium conviction bump `check_block_trade`
   already applies.
6. **B6 — NET GEX shows the change since the previous snapshot** beside the value, at the unchanged
   30-minute cadence.
7. **B7 — a Rithmic subscription snapshot is no longer stored or emitted as a print.** The bridge
   forwards the vendor's `is_snapshot` flag on a new highest MessagePack key; a flagged frame
   updates the cached quote's `last` and is not written to `public.options_trades`, does not bump
   session volume, and is not handed to the UOA detector. A counter makes the flag's real
   population measurable after deploy.
8. **B8 — the volume/OI ratio is absent, not `0.00`, when open interest is zero, and the row names
   the volume it divides.** The three UOA detector sites that compute `vol_oi_ratio` emit `None`
   instead of `0.0` when `open_interest` is 0; the serializer, the persisted row and the history
   normalizer carry the null; and the feed renders the em dash it already uses for a missing ratio
   (`UoaFeed.tsx:44`). The event gains `session_volume`, the number the ratio actually divides, on
   the wire and in `public.uoa_events`, so a row reads `13 lot · 281/1 (281.0×)` instead of
   implying that 13 over 1 is 281. One Alembic migration, `0048`, adds the one nullable column.

### Checks that decide done

Each one is file-scoped. Every Python check finishes well inside the implementer's 30 s command
kill; **C6 does so only on a warm frontend cache**, which `## Conventions` makes the dispatching
session's job, and **C7 is not the implementer's to run at all** (S18a, P60 to P63).

| # | check | passing output |
|---|---|---|
| C1 | `PYTHONPATH=src python -m pytest tests/options/test_trading_dte.py tests/options/test_phase9_options_batch.py tests/options/test_gex_buckets.py -q` | no failures |
| C2 | `PYTHONPATH=src python -m pytest tests/options/test_hedging_composite.py tests/options/test_oi_coverage.py -q` | no failures |
| C3 | `PYTHONPATH=src python -m pytest tests/options/test_gex_weight_basis.py tests/options/test_engine_expiration_ledger.py -q` | no failures |
| C4 | `PYTHONPATH=src python -m pytest tests/options/test_uoa_live_path.py tests/e2e/test_uoa_contract.py -q` | no failures |
| C5 | `PYTHONPATH=src python -m pytest tests/options/test_uoa_detector.py tests/options/test_uoa_signals.py tests/test_config_golden_snapshot.py -q` | no failures |
| C6 | `cd frontend; npx vitest run src/features/options/optionsLogic.test.ts src/features/options/OptionsModules.test.tsx src/features/options/OptionsPage.test.tsx src/features/options/optionsHistory.test.tsx` | no failures |
| C7 | `cd frontend; npx tsc -b` | exit 0, no output |
| C8 | `PYTHONPATH=src python -m pytest tests/options/test_rithmic_feed.py tests/test_recorder_options_parse_gate.py -q` | no failures |
| C9 | `python -m ruff check --no-cache src scripts tests` | `All checks passed!` |
| C10 | `python tasks/options-fixes-b-find-count.py` | every FIND row `1`, every `eol` column as recorded |
| C11 | `PYTHONPATH=src python -m pytest tests/options/test_uoa_ratio_undefined.py tests/test_migration_0048_schema.py tests/websocket/test_frontend_contract.py tests/websocket/test_history_api.py -q` | no failures |

`PYTHONPATH=src python -m pytest tests -q` and a full `npx vitest run` belong to the session that
dispatches the implementer, never to a step in this plan.

### Anti-goals

- Anything in `tasks/options-fixes-a-2026-09-18.md`. Package A lands first and this plan's FIND text
  for `serializers.py` and `tests/e2e/test_uoa_contract.py` is package A's REPLACE text, not HEAD.
- Anything in `tasks/platform-freeze-fix-plan-2026-09-18.md`.
- A new holiday calendar. B1 reads `products/cme_holidays.py`, which already exists.
- Building the IV surface. B4 deletes the type and records the build as a row.
- A shorter GEX pipeline interval. B6 keeps 30 minutes.
- Any change to `BaseFeed` or `BaseOptionsFeed`.
- Any Alembic migration **beyond B8's `0048`**, which adds one nullable `session_volume` column to
  `public.uoa_events`. B7 still skips a snapshot row rather than adding a column to store it, and no
  other deliverable here touches a schema. The carve-out is narrow on purpose: the number the ratio
  divides is on no wire and in no column today (P77), and every alternative to storing it was
  measured and rejected in D-B8c.
- Any Rithmic path in Python. B7's only new wire field crosses the existing bridge.
- Re-doing item 4b (the `oi_shift` term), which the adjudication put in package A.

## Read this first

Eight fixes. B7 is the one that reaches the C# bridge and B8 is the one that adds a database
column; the other six are small. Read these before the steps.

**Package A must land first.** Two of B4's FIND blocks are text package A writes. Step S0 is a gate
that refuses to start if it has not.

The closed-time range-preset work is a separate plan: `tasks/range-presets-market-time-2026-09-21.md`. It shares three files with this package (`guards.ts`, `guards.test.ts` and the mock events fixture), in hunks disjoint from this package's.

**Eight choices are mine, and they are about what you see on the page. Each is one word to
overrule.** They are marked **operator-facing** in `## Decisions`. Three of the eight came out of
the round 1 review: D-B5b/c because it reverses an axis you ratified, D-B1h because it moves NET
GEX every Friday, and D-B8a because it changes the middle number of every UOA row.

- **D-B2a.** When GC has puts trading and no calls, P/C reads `—` (the em dash the rest of the page
  uses for a missing number) and the PC TREND gauge is replaced by a text row reading `n/a`. The
  composite hedging score is unchanged, because a P/C of 1.00 already contributed exactly 0.00.
- **D-B3a.** When a 0DTE chain has no volume at all, 0DTE FOCUS shows the empty state
  `no 0DTE activity yet today` with the description
  `open interest at or past expiry is structurally stale, and nothing has traded`. The raw reason
  string the engine publishes is the ledger's own
  `open_interest_structurally_stale_at_or_past_expiry`; the sentence above is the human form.
- **D-B5a.** The four `SHORT_DATED_OTM` levels, from each product's own measured 30-day premium
  distribution: GC LOW below $5,000, MEDIUM from $5,000, HIGH from $25,000, EXTREME from $75,000;
  ES 200 / 1,500 / 7,500; NQ 150 / 1,800 / 6,000. Today 19,786 of 19,794 events over 30 days carry
  the same severity, so almost any spread is an improvement; these put roughly half of events at
  LOW, four in ten at MEDIUM, one in ten at HIGH and one in a hundred at EXTREME.
- **D-B5b/c (operator-facing). The ladder is absolute dollars, not the ratio you ruled.** Your
  ruling put severity on premium relative to each product's own rolling premium distribution.
  Measuring that baseline refuted it: it is cold for 60% to 71% of short-dated symbol-days (P33),
  so a ladder built on it would sit in its warm-up path most of the time, which is the two-level
  defect B5 exists to fix. The ratio is kept as a one-tier conviction bump where the baseline is
  warm, exactly as `check_block_trade` uses it. One word overrules this and B5 goes back to the
  ratio.
- **D-B6a.** NET GEX renders as the value with a delta beside it, `+1.2M  Δ +180k`, and the delta's
  tooltip names the previous snapshot's time. No delta chip renders until two snapshots exist.
  ⚠️ **One correction to that sketch, made when the step was written and flagged here because it is
  the operator-facing half.** Both numbers go through the page's existing compact formatter
  (`fmtDeltaCompact`, `frontend/src/products/format.ts:23-29`), which has a `k` bucket and no `M`
  bucket, so what actually renders is `+1200.0k  Δ +180.0k`. Adding an `M` bucket would change the
  NET GEX value's own format on every chip and table that shares the formatter, which is a wider
  change than B6 asked for; if you want `M`, say so and it becomes its own deliverable.
- **D-B4a.** `UNUSUAL_RATIO` goes with `SKEW_SHIFT`. It is `SKEW_SHIFT`'s frontend label and
  nothing else produces it, so keeping it would leave exactly the defect `ACCUMULATION` is being
  deleted for.
- **D-B1h (operator-facing). NET GEX and the hedging gauges move on Fridays once DTE counts
  sessions.** The GEX weight rule prefers volume over open interest at 1 DTE or less, and it reads
  the same definition B1 changes, so from a Friday a Monday expiry stops being weighted by open
  interest and starts being weighted by volume. That is what the ruling asks for, since a weekend
  is not two days of decay, but it moves a number you trade on, on all three products, once a
  week. One word keeps the weight rule on calendar days while the chips and row labels move.
- **D-B8a (operator-facing). Every UOA row changes shape, and on ES and NQ every row loses its
  ratio.** Today the row reads `{volume}/{open_interest} ({volume_oi_ratio}×)`, which reads as one
  division and is not one: on a `BLOCK_TRADE` or a `SHORT_DATED_OTM` the first number is the single
  print and the ratio divides the whole session's volume. A real row from `public.uoa_events`
  measured today (P73) renders `13/1 (281.0×)`, because the print was 13 lots, open interest was 1,
  and the session had done 281. After B8 it reads **`13 lot · 281/1 (281.0×)`**: print size on its
  own, then the pair that actually divides. When open interest is 0 the ratio is not 0, it is
  undefined, so the row reads **`20 lot · 20/0 (—)`** with the em dash the page already uses for a
  missing number. On a `VOLUME_SPIKE` the print size *is* the session volume, so that row reads the
  same number twice, `281 lot · 281/1 (281.0×)`; that is truthful rather than redundant, because
  the event is about the session total.
  **What you will see on the page.** Open interest is 0 on **100%** of ES and NQ events and on
  **35.9%** of GC's over 14 days (P74), so ES and NQ show the dash on every row from the moment
  this ships, and so do a third of GC's. That is not a regression: it is the `0.0×` those rows
  already showed, stated honestly. Rows written before the deploy have no stored session volume and
  cannot get one, so the middle number is a dash until the 365-day retention window turns the table
  over (P78): a legacy row reads `13 lot · —/1 (281.0×)` where open interest was positive and
  `20 lot · —/0 (—)` where it was 0. The zero-OI half is repaired on read, so the missing ratio is
  the same dash on old and new rows from day one; only the session volume is unrecoverable. One
  word overrules this and the row keeps its current three numbers.

**One thing cannot be measured from here, and B7 turns on it.** Rithmic declares
`is_snapshot` on the trade proto, and the bridge has never read it. Whether Rithmic actually sets
it on these frames is only observable once the bridge forwards it. B7 is written so that if the
flag is never true the diff is inert and the system behaves exactly as it does today. P19 carries
the query that settles it after deploy, and `## Risks and escalation` carries what to do if the
counter reads zero.

**B7 touches the C# bridge and the live options emission path.** It is the last of the seven
original deliverables, committed on its own, and the `.NET` SDK is not installed on this host, so
its build runs through the SDK container. See the Risks section before starting it. **B8, which
review finding K12 added, is sequenced after it** and shares none of its surfaces: B8 is Python,
SQL and TypeScript, it touches no `.cs` file, and it is placed last only because it arrived last.
Neither ordering is load-bearing, since the two edit disjoint files; what is load-bearing is that
each stays on its own commit.

## The 173-row burst (the brief's measure-first question)

**Answer: yes. Rithmic subscription snapshots of each symbol's last trade are published by the
bridge as ordinary prints, written to `public.options_trades`, and handed to the UOA detector and
to the chain quote cache. The burst the GC restart produced was 184 rows, not 173: the previous
leg's window started at 19:04:00Z and missed 11 rows the same burst had back-stamped into the
preceding 47 minutes. Those 11 are the proof.**

The chain, all of it read this run:

1. `services/rithmic-bridge/src/Proto/last_trade.proto:30` declares
   `optional bool is_snapshot = 110121;`. The vendor marks the frame.
2. No `.cs` file in `services/rithmic-bridge/src` references `IsSnapshot`. A grep for
   `IsSnapshot|is_snapshot|HasIsSnapshot` over that tree returns three hits and all three are
   `.proto` files (`last_trade.proto:30`, `best_bid_offer.proto:23`, `open_interest.proto:14`).
3. `MessageRouter.HandleTrade` (`services/rithmic-bridge/src/Rithmic/MessageRouter.cs:152-233`)
   gates only on `presence_bits`, price and size, then publishes. `NormalizedTick` carries no
   snapshot field, so the flag never crosses to Python.
4. `recorder/capture.py:327-338` and `:443-476` write every such frame into
   `public.options_trades`, stamping `ts` from the vendor's `ssboe`/`usecs`
   (`capture.py:509-515`).
5. `options/feeds/nats_options_feed.py:1655-1732` treats it as a live print: it rebuilds the
   cached `OptionQuote` with `last=price` and a bumped `volume` (`:1690-1713`), clears the
   first-quote gate (`:1719-1721`), and forwards the trade to `_trade_callback` (`:1727-1732`),
   which is the UOA detector.

**Why the 19:04Z burst looked impossible, and what resolves it.** The bridge issued its twelve
`subscribe_options_by_underlying` commands at 19:04:34.49Z, *after* almost every stamp in the
burst. The stamps are not arrival times. They are the vendor's `ssboe` for the ORIGINAL trade,
back-stamped, and the frames all arrived in one flood once the subscription settled. The eleven
rows below are stamped 18:17:52Z to 19:03:58Z, inside the dark window, one row per symbol, all
deep out of the money at 0.1 to 0.9 dollars, all whole-second:

```
 2026-09-18 18:17:52+00 | OGV6 P3700 | 0.1 | 5
 2026-09-18 18:51:44+00 | OGV6 C5205 | 0.1 | 1
 2026-09-18 18:56:09+00 | OGV6 C5250 | 0.1 | 1
 2026-09-18 18:59:46+00 | OGV6 C5150 | 0.1 | 5
 2026-09-18 19:01:13+00 | OGV6 C5000 | 0.2 | 1
 2026-09-18 19:03:21+00 | OGV6 C4800 | 0.8 | 6
 2026-09-18 19:03:28+00 | OGV6 C4875 | 0.4 | 1
 2026-09-18 19:03:40+00 | OGV6 C4720 | 0.8 | 1
 2026-09-18 19:03:43+00 | OGV6 P4025 | 0.9 | 1
 2026-09-18 19:03:51+00 | OGV6 C4750 | 0.9 | 10
 2026-09-18 19:03:58+00 | OGV6 P3965 | 0.5 | 1
```

A row cannot be inserted before it exists. The previous leg measured at 19:04:00Z that the newest
GC row in the table was `2026-09-18 06:35:14Z` and that there were none after it. These eleven sit
between those two facts, so they were written after 19:04:00Z carrying stamps up to 46 minutes
older than their own insert.

**The control, and it is the cleanest number in this file.** In the same twenty minutes,
19:00Z to 19:20Z on 2026-09-18:

| product | rows | symbols | whole-second `ts` |
|---|---|---|---|
| ES | 1769 | 367 | **0** |
| NQ | 229 | 107 | **0** |
| GC | 184 | 181 | **180** |

ES and NQ had no subscribe event in that window and produced no whole-second stamp at all. So the
whole-second stamp is not a property of the vendor, of the exchange, or of the hour. It is the
property of a frame that carries `ssboe` and no `usecs`, and on this platform those arrive in a
flood at a subscribe.

## Premises

One claim per row. A reason for NOT doing work is a row too.

| claim | label | evidence | when |
|---|---|---|---|
| P1 The 2026-09-18 19:04Z GC burst is 173 rows, 173 distinct symbols, 18 distinct `ts` values, **all 173 whole-second**, 19:04:03Z to 19:04:34Z, volume 537 | measured | `psql -c "select count(*), count(distinct symbol), count(distinct ts), count(*) filter (where extract(microseconds from ts)::int % 1000000 = 0), min(ts), max(ts), sum(volume) from public.options_trades where underlying like 'GC%' and ts >= '2026-09-18 19:04:00+00' and ts < '2026-09-18 19:05:00+00'"` -> `173 | 173 | 18 | 173 | 19:04:03 | 19:04:34 | 537` | 2026-09-19 |
| P2 Eleven more GC rows, one per symbol, all whole-second, are stamped 18:17:52Z to 19:03:58Z, inside the dark window | measured | `psql -c "select ts, symbol, price, volume from public.options_trades where underlying='GC' and ts > '2026-09-18 06:35:14.486736+00' and ts < '2026-09-18 19:04:00+00' order by ts"` -> the 11 rows quoted above | 2026-09-19 |
| P3 The bridge issued every GC option subscribe of that restart at 19:04:34.49Z, after all but 87 of the burst stamps | measured | `docker compose -p booksmart logs --since 2026-09-18T19:03:00Z --until 2026-09-18T19:06:00Z rithmic-bridge`, 12 `rithmic.subscribe_options_by_underlying` events, first `19:04:34.4906180Z`, last `19:04:34.4929973Z`; `rithmic.discovery_published` `19:04:34.4259819Z` | 2026-09-19 |
| P4 (inference from P1+P2+P3, NOT measured) Those 184 rows are subscription snapshots of each symbol's last trade, back-stamped to the original trade time | observed | one row per symbol, whole-second stamps, spread over 47 minutes of a window in which the store took nothing, all delivered after a subscribe. No live-flow mechanism produces one print per symbol across a whole chain and nothing else | 2026-09-19 |
| P5 In 19:00Z-19:20Z on 2026-09-18, ES wrote 1769 rows over 367 symbols with **zero** whole-second stamps and NQ 229 over 107 with **zero**, against GC's 184 with 180 | measured | `psql -c "select underlying, count(*), count(distinct symbol), count(*) filter (where extract(microseconds from ts)::int % 1000000=0), min(ts), max(ts) from public.options_trades where ts >= '2026-09-18 19:00:00+00' and ts < '2026-09-18 19:20:00+00' group by 1"` | 2026-09-19 |
| P6 `is_snapshot` is declared on three bridge protos and referenced by no `.cs` file | mechanism | `last_trade.proto:30`, `best_bid_offer.proto:23`, `open_interest.proto:14`; Grep `IsSnapshot\|is_snapshot\|HasIsSnapshot` over `services/rithmic-bridge/src` returns those three lines only | 2026-09-19 |
| P7 A snapshot frame reaches the UOA detector and the chain quote cache by the same call path as a live print | mechanism | `nats_options_feed.py:1690-1713` rebuilds the quote with `last=price` and a bumped `volume`; `:1719-1721` clears `_awaiting_first_quote`; `:1727-1732` awaits `self._trade_callback(trade)` | 2026-09-19 |
| P8 A snapshot frame is written to `public.options_trades` with the vendor's back-stamp as `ts` | mechanism | `recorder/capture.py:327-338` -> `_options_trade_row` `:443-476` -> `_timestamp` `:509-515`, `ts = datetime.fromtimestamp(ssboe + usecs/1_000_000)` when `ssboe` is set | 2026-09-19 |
| P9 Whole-second stamps are 37.4% of GC, 17.3% of ES and 41.8% of NQ `options_trades` rows over 30 days | measured | `psql -c "select underlying, (extract(microseconds from ts)::int % 1000000 = 0), count(*), count(distinct symbol), min(ts), max(ts) from public.options_trades where ts >= now() - interval '30 days' group by 1,2"` -> GC 55806 t / 93473 f, ES 239394 / 1146694, NQ 61765 / 86033 | 2026-09-19 |
| P10 UOA events built from a zero-`usecs` frame are 28.8% of GC, 21.6% of ES and 36.9% of NQ over 30 days | measured | `psql -c "select underlying, count(*), count(*) filter (where source_trade_id like '%:0'), min(ts), max(ts) from public.uoa_events where ts >= now() - interval '30 days' group by 1"` -> GC 1087/3779, ES 9817/45549, NQ 2193/5938 | 2026-09-19 |
| P11 The 19:04Z burst itself produced zero UOA events | measured | `psql -c "select ts, symbol, signal_type, severity, volume, open_interest, premium, source_trade_id from public.uoa_events where underlying='GC' and ts >= '2026-09-18 19:04:00+00' and ts < '2026-09-18 19:06:00+00'"` -> `(0 rows)` | 2026-09-19 |
| P12 `NormalizedTick` is a positionally keyed MessagePack array and the repo already appends new keys at the top for exactly this reason | mechanism | `services/rithmic-bridge/src/Models/NormalizedTick.cs:109` `[Key(24)] OpenInterest`, `:125` `[Key(25)] ConnectionGeneration` with `:120-124` recording that a decoder predating the field ignores the extra element; `feeds/nats_feed.py:70-94` reads keys 0 to 23 positionally through the bounds-checked `_tick_getter` | 2026-09-19 |
| P13 Nothing in `src` READS `public.options_trades`; every mention writes it, sizes it, or sets its retention | measured | `Select-String -Pattern 'options_trades' -SimpleMatch` over every `.py` under `src` returns 12 lines in 9 files: `recorder/capture.py:333` writes the row, `recorder/batch_writer.py:90`, `:123` and `:136` register it for that write, `recorder/coverage.py:29` maps the same write key to a coverage type, `core/models.py:573` is the `__tablename__`, `monitoring/service.py:312` sizes it, `main.py:1201` with `config.py:476` and `:479` set retention, and two are comments. `Select-String -Pattern 'from\s+(public\.)?options_trades'` over the same set returns **0**. ⚠️ Corrected by review finding K5: the row read "`backfill/seeder.py` also names it", and `Select-String -Path src\booksmart\backfill\seeder.py -Pattern 'options_trade' -SimpleMatch` returns **0** | 2026-09-20 |
| **B1** ||||
| P14 Both DTE helpers are the same calendar-date diff, in two files | mechanism | `engine.py:1049-1059` `_bucket_dte` returns `(expiration.date() - ref.date()).days`; `uoa/detector.py:29-39` `calendar_dte` returns `(expiry.date() - ref.date()).days` and its docstring names the engine helper | 2026-09-19 |
| P15 The engine's GEX weight rule reads the same `_bucket_dte`, so B1 moves the weight rule too | mechanism | `engine.py:512` `dte = self._bucket_dte(q.expiration, ref_now)`; `:548-551` branches on `dte <= self.DTE_VOLUME_PREFERRED_MAX`; `:79` `DTE_VOLUME_PREFERRED_MAX: int = 1` | 2026-09-19 |
| P16 The frontend never computes DTE. It filters and renders the wire value, so B1 plans no frontend change | mechanism | `features/options/optionsLogic.ts:156-168` `dteInBucket(dte, bucket)` compares the number it is given; `UoaFeed.tsx:43-64` renders `` `${row.dte}d` ``; `parseUoaRow` reads `dte` off the row | 2026-09-19 |
| P17 One holiday table serves all three products | mechanism | `products/cme_holidays.py` exports `CME_HOLIDAYS_2026` and `CME_HOLIDAY_NAMES`; imported by `products/gc.py:36`, `products/es.py:43`, `products/nq.py:44`; consumed as `MarketHoursSpec.holidays` (`products/base.py:39-40`) | 2026-09-19 |
| P18 That table is concrete 2026 dates only, so a 2027 holiday would count as a trading day | mechanism | `products/base.py:34-39` records that the table is concrete 2026 dates and that "a multi-year run must extend it" | 2026-09-19 |
| P19 `tests/options/test_phase9_options_batch.py:222-228` pins the calendar semantics and asserts the two helpers agree | mechanism | `:30` imports `calendar_dte`; `:224` `assert calendar_dte(exp, NOW) == 2` for `exp = 2026-06-06` (a Saturday); `:225` asserts equality with `OptionsEngine._bucket_dte` | 2026-09-19 |
| P43 The three existing `_bucket_dte` tests stay green under trading-day counting, so B1 rewrites no assertion in that file | mechanism | `tests/options/test_gex_buckets.py:95-112`: expiry and reference on the same date (0), `NOW` 2026-06-04 against 2026-06-05 (+1), and against 2026-06-03 (-1). `python -c "datetime.date(2026,6,x).strftime('%A')"` gives Wednesday, Thursday, Friday, so no weekend and no holiday falls inside any of the three spans and each count is identical on both bases | 2026-09-19 |
| P49 `calendar_dte` has exactly one caller in `src/` and one test importer, so B1's delegation has a two-line blast radius | mechanism | Grep `calendar_dte` over `*.py`: `uoa/detector.py:29` (the def) and `:704` (`return calendar_dte(expiry)`), `engine.py:1056` in a comment, `tests/options/test_phase9_options_batch.py:30` `:222` `:224` `:225` `:228` | 2026-09-19 |
| **B2** ||||
| P20 `pc_ratio` is 1.0 exactly when call volume is zero, at two sites | mechanism | `engine.py:596-598` `pc_ratio = total_put_volume / total_call_volume if total_call_volume > 0 else 1.0`; `engine.py:442` `"pc_ratio": 1.0` in the no-quotes early return | 2026-09-19 |
| P21 A `pc_ratio` of 1.0 contributes exactly 0.0 to the composite, so B2 moves no score | mechanism | `engine.py:937` `pc_trend_score = (1.0 - pc_ratio) / (1.0 + pc_ratio)`, which is 0.0 at `pc_ratio == 1.0`; the composite weights it `0.25 *` at `:948` | 2026-09-19 |
| P22 A null component already renders as a text row rather than a gauge, so B2's frontend change is the row's text | mechanism | `optionsLogic.ts:53-58` routes `finiteNumber(...) === null` to `rows.push({key, label, text: String(components[key])})`; `ComponentGauges.tsx:24` splits and `:38-47` renders those rows | 2026-09-19 |
| **B3** ||||
| P23 DTE<=1 already prefers volume, but borrows OI whenever that quote's volume is zero | mechanism | `engine.py:548-549` `if dte <= self.DTE_VOLUME_PREFERRED_MAX: weight = volume if volume > 0 else oi` | 2026-09-19 |
| P24 The ledger's staleness rule is exactly DTE<=0, so B3 needs no ledger plumbing to know when OI is withheld | mechanism | `expiration_ledger.py:256-258` `stale = expiration <= evaluation_date` and `withheld_reason = OPEN_INTEREST_WITHHELD_REASON if stale else oi_reason`; the constant is `:29` | 2026-09-19 |
| P25 The `0dte` bucket runs its own full-chain pass, and the DTE>=2 volume valve is vacuous there, so its `gex_basis` reads a nominal `"oi"` | mechanism | `engine.py:1102-1117` builds `subset_chain` and calls `_calculate_from_chain`; `:533-539` computes `fallback` from `structural_avail_total`, which is zero when no quote has DTE>=2, giving `gex_basis = "oi"` | 2026-09-19 |
| **B4** ||||
| P26 The `SKEW_SHIFT` consumer census in `src/` is seven lines in six files | mechanism | `uoa/types.py:16`, `uoa/summary.py:308`, `uoa/signal_provider.py:263`, `uoa/snapshot_adapter.py:13` and `:347`, `websocket/serializers.py:599` and `:605`. Grep `SKEW_SHIFT` over `src/booksmart` returns exactly those | 2026-09-19 |
| P27 `check_skew_shift` and `record_skew_snapshot` no longer exist, so B4 deletes no detector method | mechanism | Grep `skew\|Skew\|SKEW` over `src/booksmart` returns no `def` in `uoa/detector.py`; the only detector hit is the class docstring at `:95` | 2026-09-19 |
| P28 `UNUSUAL_RATIO` is `SKEW_SHIFT`'s only producer-side source, and its remaining uses are mocks and their assertions | mechanism | `serializers.py:605` `"SKEW_SHIFT": "UNUSUAL_RATIO"`; `services/mock/history.ts:549` and `services/mock/fixtures/events.ts:479` pick it from a literal tuple; asserted at `optionsHistory.test.tsx:82`, `:92`, `:101`, `:132`; named at `frontend/scripts/headless-p8.mjs:96` and `services/mock/fixtures/degraded.ts:71` | 2026-09-19 |
| P29 `SkewThresholds` and `UOAConfig.skew` are NOT deleted, because the golden config fixture is write-once and the repo already keeps a dead field for that reason | mechanism | `tests/test_config_golden_snapshot.py:1-9` ("write-once", "seven authorized moves are in docs/golden-config-provenance.md") and `:245-249` ("do NOT regenerate the fixture"); `tests/fixtures/golden_config_gc.json:80-83` carries the `skew` block; `src/booksmart/indicators/liquidity/config.py:57` keeps a field with the comment "Retained because golden_config_gc.json is write-once" | 2026-09-19 |
| P50 A `skills/` edit that adds no `{{token}}` and removes no file is safe in both deploy directions, which is what makes S8o's live-mount edit prose rather than a deploy | mechanism | `ai/prompt_builder.py:313-322` substitutes `{{token}}` and raises `ValueError("unresolved skill token(s) ...")` on a leftover; `:314` returns the content untouched when the file carries no `{{`; the other two failure modes are a missing path (`:361`) and an empty substitution (`:367`) | 2026-09-19 |
| P51 S8o's FIND text occurs exactly once in each of the three product `options_flow.md` files, so the one row the instrument prints stands for three edits | measured | Needle read out of this plan's own fence (retyping it through a shell corrupts it; see Working notes), counted against `git show 412d7e88:<path>`: `skills/es/options_flow.md base= 1`, `skills/gc/options_flow.md base= 1`, `skills/nq/options_flow.md base= 1` | 2026-09-19 |
| P30 No product template carries a `uoa.skew` key, so that config is an inert dataclass default and deleting it would buy nothing | mechanism | Grep `short_dated\|block_premium_usd\|volume_adv_multipliers` over `config/templates` returns `gc-default.yaml:98-100`, `es-draft.yaml:108-110`, `nq-draft.yaml:108-110` and no `skew` line in any of the three | 2026-09-19 |
| **B5** ||||
| P31 Over 30 days the two-level ladder is effectively one-valued: 19,786 of 19,794 `SHORT_DATED_OTM` events share a severity | measured | `psql -c "select underlying, severity, count(*) from public.uoa_events where signal_type='SHORT_DATED_OTM' and ts >= now() - interval '30 days' group by 1,2 order by 1,2"` -> ES MEDIUM 17288, GC HIGH 8, GC MEDIUM 1649, NQ MEDIUM 1249 | 2026-09-19 |
| P32 The three products' `SHORT_DATED_OTM` premium distributions differ by about 30x, so one shared ladder cannot serve them | measured | `psql -c "select underlying, count(*) n, percentile_cont(0.50) ..., percentile_cont(0.75) ..., percentile_cont(0.90) ..., percentile_cont(0.99) within group (order by premium), max(premium) from public.uoa_events where signal_type='SHORT_DATED_OTM' and ts >= now() - interval '30 days' group by 1"` -> ES n=17288 p50 173 p75 573 p90 1500 p99 7500 max 29990; GC n=1657 p50 5520 p75 13720 p90 27360 p99 74709 max 209300; NQ n=1249 p50 150 p75 650 p90 1840 p99 6095 max 32000 | 2026-09-19 |
| P33 A ratio to the rolling premium baseline is NOT the primary axis, because that baseline is cold for most short-dated events | measured | For each `(symbol, date)` carrying a `SHORT_DATED_OTM` event in 30 days, count distinct prior `public.options_trades` dates inside the helper's own 5-day window: warm (>=3 days) on 181 of 636 GC symbol-days (28.5%), 891 of 3014 ES (29.6%), 143 of 364 NQ (39.3%) | 2026-09-19 |
| P34 The rolling premium baseline exists, is persisted, needs 3 distinct days in a 5-day window, floors at $5,000, and is already used as a one-tier conviction bump | mechanism | `uoa/adv_fetcher.py:198-212` `_rolling_premium_adv`, `:116` `ROLLING_WINDOW_DAYS = 5`, `:26-28` `_PREMIUM_ADV_FLOOR = 5000.0`, `:503-530` `export_state`/`restore_state`; used at `uoa/detector.py:456-461` | 2026-09-19 |
| P35 The detector is constructed with that fetcher on the live path | mechanism | `src/booksmart/main.py:2971` `uoa_detector = UOADetector(config=_uoa_config, adv_fetcher=adv_fetcher)` | 2026-09-19 |
| P36 A new `uoa.short_dated` template key is safe in both deploy directions | mechanism | `products/templates.py:160` types `short_dated` as an opaque `dict[str, float] \| None`, so an older image ignores an unknown key; `uoa/calibration.py:88-94` indexes `sd["max_dte"]` directly, so the new reads must use `.get(...)` with the dataclass default for a newer image against an older template | 2026-09-19 |
| P37 `VOLUME_SPIKE`'s four levels are four config multipliers plus a one-tier bump, which is the shape B5 mirrors | mechanism | `uoa/config.py:24-27` four multipliers; `uoa/detector.py:648-658` `_classify_volume_severity`; `:401-402` the OI bump through `_bump_severity` (`:61-64`, clamped at EXTREME by `_SEVERITY_ORDER` `:57`) | 2026-09-19 |
| **B6** ||||
| P38 The page already reads the options snapshot history and takes the newest row, so B6 changes the row COUNT and needs no backend change | mechanism | `features/options/useOptionsHistory.ts:140` `fetchRows(ds, product, 'options_snapshots', 1)`, `:143` `newest = rows[rows.length - 1]`, `:148` `netGex` from `total_gex_weighted`, `:108`/`:119` declare the field on `OptionsSource`; `OptionsPage.tsx:48` renders `headerBucket.net_gex` else `source.netGex` | 2026-09-19 |
| P39 The 30-minute cadence B6 keeps is a constant, not a schedule | mechanism | `options/engine.py:53` `PIPELINE_INTERVAL_SEC: int = 30 * 60` | 2026-09-19 |
| P44 `fetchRows` sends `{domain, limit}` and nothing else, and the rows it returns are normalised ascending, so `rows[length - 2]` is the second-newest snapshot | mechanism | `useOptionsHistory.ts:44-52` builds `ds.request(product, 'get_history', { domain, limit })`; `:142-143` `normalizeHistoryRows(raw, 'ts')` then `rows[rows.length - 1] // ascending` | 2026-09-19 |
| P45 `fmtDeltaCompact` has a `k` bucket and no `M` bucket, so 1.2M renders `+1200.0k` | mechanism | `products/format.ts:23-29`: `if (a >= 1000) return sign + (a / 1000).toFixed(1) + 'k'` and no larger branch | 2026-09-19 |
| P46 The test harness's history reply may be a function of the request params, which is what lets a test pin the limit rather than the row count | mechanism | `test/shellHarness.tsx:12` `export type ReplyFn = (params: Record<string, unknown> \| undefined) => unknown`; `:56-58` `setHistoryReply(domain, value: unknown \| ReplyFn)`; `:62-66` calls it with `params` when it is a function | 2026-09-19 |
| P47 `.muted` is a global class, so B6 adds no CSS | mechanism | `theme/base.css:33` `.muted{color:var(--ink-mid)}` | 2026-09-19 |
| **B7** ||||
| P48 The bridge's publisher is a concrete class with no interface, and the router's existing trade tests assert only that routing does not throw, so B7 adds no xUnit test | mechanism | `services/rithmic-bridge/src/Rithmic/MessageRouter.cs:19` `private NatsPublisher? _publisher;`; `tests/BookSmart.Tests/MessageRouterTests.cs:37-51` `Route_Trade_DoesNotThrow` and `:415-428` `Route_Trade_WithoutPublisher_DoesNotThrow` are the only trade cases and neither observes a published tick | 2026-09-19 |
| **Package A ordering** ||||
| P40 Package A's step text and its own prose disagree about `ACCUMULATION`, so B4's FIND must allow both | mechanism | `tasks/options-fixes-a-2026-09-18.md:620-621` decides `{"BLOCK", "SPIKE", "UNUSUAL_RATIO", "OTM"}` while its S8 REPLACE at `:2743` writes `{"BLOCK", "SPIKE", "OTM", "UNUSUAL_RATIO", "ACCUMULATION"}` | 2026-09-19 |
| P41 Package A's S6 does not touch `_bucket_dte` or the bucket predicates, so B1 does not collide with it | mechanism | A's S6a-S6d target `_compute_buckets`' signature, the `all_snapshot` docstring paragraph (`engine.py:1083-1088`), the bucket assembly (`:1118-1122`) and the call site (`tasks/options-fixes-a-2026-09-18.md:2498-2589`); B1 targets `:1049-1059`, `:512` and `:548-551` | 2026-09-19 |
| P42 B3 DOES collide with package A at the bucket assembly, so its FIND there is A's REPLACE text | mechanism | A's S6c FIND is today's `engine.py:1118-1122`; its REPLACE (`tasks/options-fixes-a-2026-09-18.md:2556-2566`) is the `if name == "all" and all_hedging is not None:` form, and that is the text B3 finds | 2026-09-19 |
| **Review round 1, the leg 9 fixes** ||||
| P52 Without S13c the S13 verify is a COLLECTION ERROR, not the failure S13 claims | measured | `git archive 412d7e88 src tests pyproject.toml` into a scratch dir, the three test-file edits applied and the constant withheld, then `$env:PYTHONPATH="src"; python -m pytest tests/test_recorder_options_parse_gate.py -q` -> `ImportError: cannot import name '_K_IS_SNAPSHOT' from 'booksmart.feeds.nats_feed'`, `1 error in 0.91s` | 2026-09-20 |
| P53 With S13c applied first, the same three edits give exactly `1 failed, 3 passed` for the stated reason | measured | Same scratch copy, S13c to S13f applied in order (each search block matched exactly once), same command -> `assert [('options_tr...C2650', ...})] == []` at `test_recorder_options_parse_gate.py:120`, `1 failed, 3 passed in 2.23s` | 2026-09-20 |
| P54 Every expiry in `tests/options/test_gex_weight_basis.py` is one of two constants, read against a Friday `NOW` | measured | `Select-String -Path tests\options\test_gex_weight_basis.py -Pattern 'datetime\('` -> `NOW = datetime(2026, 6, 5, 12, 0, ...)`, `EXP_DTE0 = datetime(2026, 6, 5, 18, 0, ...)`, `EXP_DTE20 = datetime(2026, 6, 25, 18, 0, ...)`; the same file holds 18 `_quote(` calls and the symbol census returns `EXP_DTE0 x5` plus `EXP_DTE20 x13` = 18; `date(2026,6,5).weekday()` = `4` | 2026-09-20 |
| P55 Those two expiries read 0 and 14 trading days from that `NOW`, against 0 and 20 calendar days | measured | `python -c` walking day by day over the nine dates of `CME_HOLIDAYS_2026` (June holds none) -> `2026-06-25 from 2026-06-05 = 14`, `2026-06-08 from 2026-06-05 = 1`, `2026-06-05 from 2026-06-05 = 0` | 2026-09-20 |
| P56 So no arm in that file can separate the two bases: 0 and 0 are both `dte <= 1`, and 14 and 20 are both `dte >= 2` | mechanism | The weight path holds exactly two DTE predicates, `engine.py:548` (`dte <= self.DTE_VOLUME_PREFERRED_MAX`, the constant `= 1` at `:79`) and the valve's `if dte >= 2:` at `:526`; both read the one `dte` assigned at `:512` | 2026-09-20 |
| P57 S1b's arm is red at BASE for the reason S1b states | measured | Scratch copy of `git archive 412d7e88 src tests pyproject.toml`, S1b applied (anchor matched once), `$env:PYTHONPATH="src"; python -m pytest tests/options/test_gex_weight_basis.py -q` -> `assert 8000000.0 == 4000000.0 +- 4` at `test_gex_weight_basis.py:144`, `1 failed, 8 passed in 3.34s` | 2026-09-20 |
| P58 After B1's green the whole weight suite passes, the new arm included | measured | Same scratch copy with S2a, S2b and S2c applied, same command -> `9 passed in 1.56s` | 2026-09-20 |
| P59 Reverting the GEX path's own DTE read to the calendar diff, with `_bucket_dte` left delegating, fails that arm and nothing else | measured | Same scratch copy, `engine.py:512` replaced by `dte = (q.expiration.date() - ref_now.date()).days` (1 occurrence), `$env:PYTHONPATH="src"; python -m pytest tests/options/test_gex_weight_basis.py tests/options/test_gex_buckets.py -q` -> `FAILED tests/options/test_gex_weight_basis.py::test_friday_read_of_monday_expiry_prefers_volume`, `1 failed, 20 passed in 2.42s` | 2026-09-20 |
| P60 C6 returns in 7.7 s on this host with the frontend caches as they stand, so it fits the 30 s kill with room | measured | `Measure-Command` around `npx vitest run` over C6's four files, run from `frontend/` -> `C6 elapsed = 7.7 s`, `Test Files 4 passed (4)`, `Tests 63 passed (63)`, vitest's own `Duration 4.77s`; `frontend/node_modules/.vite` was present beforehand, last written 2026-09-18T16:29:42Z | 2026-09-20 |
| P61 `npx tsc -b` returns in 12.2 s at exit 0 against the incremental build info as it stands, and writes nothing tracked | measured | `Measure-Command` around `npx tsc -b` from `frontend/` -> `tsc -b elapsed = 12.2 s, exit=0`, no output; `git status --porcelain frontend` returned 0 lines both before and after; `tsconfig.app.json:3` and `tsconfig.node.json:3` put the build info under `./node_modules/.tmp/` and both set `"noEmit": true` | 2026-09-20 |
| P62 On a cold tree C6 took 38.1 s, over the kill, and `npx tsc -b` 28.4 s | observed | Held on the 1 measured: `Measure-Command` runs recorded by the round 1 review leg on this host (`tasks/options-fixes-b-review-2026-09-20.md:140-148`), giving 38.1 s cold against 5.8 s warm for C6 and 28.4 s against 14.6 s for `tsc -b`. **This leg did not reproduce it**, because forcing the cold state means clearing `frontend/node_modules/.vite` in a working tree two sessions share, which this leg is not permitted to write to. The convention below is written so the figure does not have to be right | 2026-09-20 |
| P63 Whatever costs the cold run, it is keyed on `frontend/node_modules/.vite`, and this project sets no override | mechanism | `frontend/node_modules/vite/dist/node/chunks/node.js:35681-35684` resolves `cacheDir` to `<pkgDir>/node_modules/.vite` unless `config.cacheDir` is set, and `frontend/vite.config.ts` mentions `cacheDir` zero times. What sits there now is vitest's `results.json`, not a dependency pre-bundle: the only entry is `.vite/vitest/da39a3ee…/results.json`, the hash being SHA-1 of the empty string | 2026-09-20 |
| P64 `UOASnapshotAdapter`, and so its own DTE helper, is reachable from nothing in `src` | measured | `Select-String -Pattern 'UOASnapshotAdapter' -SimpleMatch` over every `.py` under `src` returns 4 lines and not one is a construction: `snapshot_adapter.py:52` defines the class, `engine.py:37` imports it for the annotation, `engine.py:94` is the `uoa_adapter: "UOASnapshotAdapter \| None" = None` default, and `main.py:2911` is a comment. The `uoa_adapter` census returns 8 lines with no keyword argument at any call site, both uses guarded by `if self.uoa_adapter` at `engine.py:284` and `:1471`, and `options/feeds/cboe_feed.py:10` states the feed is never handed one | 2026-09-20 |
| P65 `public.options_trades` carries ES and NQ in volume, so B7 reaches all three products | measured | `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select underlying, count(*), count(distinct symbol), min(ts), max(ts) from public.options_trades where ts >= now() - interval '7 days' group by 1"` -> ES 363379 rows / 5082 symbols, NQ 23605 / 1152, GC 15297 / 1172, all three running to `2026-09-18 20:59`, which is the Friday close ahead of this weekend. The ES roots are CME weeklies: `E3DU6` 69314, `E3BU6` 55935, `EW3U6` 53409, `ESU6` 28867 | 2026-09-20 |
| P66 That happens because every product process taps one shared wildcard | mechanism | `recorder/capture.py:143` returns `"rithmic.options.trade.>"` when no exchange is pinned, and `:453-461` records that the tap "sees every product's prints" and drops what does not parse under this product's symbology | 2026-09-20 |
| P67 S0's rewritten probes print `0` and `0` on the working tree today, so the gate is still red and package A has not landed | measured | `(Select-String -Path src/booksmart/options/engine.py -Pattern 'all_hedging is not None' -SimpleMatch \| Measure-Object).Count` -> `0`; the same over `src/booksmart/websocket/serializers.py` for `"SHORT_DATED_OTM": "OTM"` -> `0`; today's text is `serializers.py:604` `"SHORT_DATED_OTM": "SPIKE",`, which is what package A rewrites | 2026-09-20 |
| P68 The image running today is `booksmart-booksmart` created `2026-09-14T16:34:44Z`, and the process that reads the two live mounts last started `2026-09-19T05:08:48Z` | measured | `docker image inspect booksmart-booksmart --format '{{.Created}}'` -> `2026-09-14T16:34:44.858863488Z`; `docker inspect booksmart-booksmart-1 --format '{{.Created}}\|{{.State.StartedAt}}'` -> `2026-09-14T16:34:57.204781014Z\|2026-09-19T05:08:48.198133737Z` | 2026-09-20 |
| P69 That DEPLOYED image reads `uoa.short_dated` by explicit key, so the three new template keys are ignored by it rather than raising `TypeError` | measured | Read from INSIDE `booksmart-booksmart-1`, not from the repo: `docker compose --env-file .env.prod -p booksmart exec -T booksmart sh -c "grep -n '' /app/src/booksmart/options/uoa/calibration.py \| sed -n '85,96p'"` -> `88: sd = uoa.short_dated`, `89: if sd:`, `90: kwargs["short_dated"] = ShortDatedThresholds(`, `91: max_dte=int(sd["max_dte"]),`, `92: max_delta=float(sd["max_delta"]),`, `93: min_contracts=int(sd["min_contracts"]),`, `94: )`. Explicit indexing, not `ShortDatedThresholds(**sd)` | 2026-09-20 |
| P70 A cached option quote IS reachable through a public seam, so S13b's volume claim does not need a private assert | mechanism | `options/feeds/nats_options_feed.py:773-787` `fetch_chain` returns `_build_snapshot(underlying)` and guards on two instance flags only: `:775` `if not self._connected` and `:779` `if not self._streaming` (which otherwise subscribes and sleeps 0.5 s). `:1879-1886` builds the snapshot from `quotes=list(self._quotes.values())`, and `options/types.py:29,36,39` give `OptionQuote` its `symbol`, `volume` and `last`. Both flags are set in `__init__` at `:149-150`, so a test arranges them directly, which is the shape `tests/options/test_rithmic_feed.py:338-343` `_make_connected_feed` already uses | 2026-09-20 |
| P71 S13's first verify is `2 failed, 81 passed`, and the seam assert fails on the volume line | measured | Scratch copy of `412d7e88` with S13a and the reworked S13b applied, each block matching once: `$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py -q` -> `2 failed, 81 passed in 1.30s`, failing on `assert captured == []` and on `assert quote.volume == 100` / `AssertionError: assert 130 == 100` at `test_rithmic_feed.py:790` | 2026-09-20 |
| P72 The same seam assert passes once the B7 branch lands, so the arm is sensitive and not merely red | measured | Same copy, then S14c to S14g applied: `python -m pytest tests/options/test_rithmic_feed.py -q` -> `83 passed in 0.88s`. Adding S13c to S13f and S14h to S14j: the two-file C8 command -> `87 passed in 1.55s`, and `tests/test_recorder.py tests/test_recorder_contract_scope.py tests/options/test_uoa_live_path.py` -> `71 passed in 4.87s` | 2026-09-20 |
| **Deliverable B8, the ratio that is not a ratio** ||||
| P73 A real stored row reproduces the operator's example exactly: print 13, open interest 1, ratio 281 | measured | `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A -F '\|' -c "select underlying, signal_type, volume, open_interest, volume_oi_ratio, (volume_oi_ratio*open_interest)::numeric(12,1) implied_session from public.uoa_events where ts > now() - interval '14 days' and open_interest > 0 order by volume_oi_ratio desc limit 3;"` -> `GC\|SHORT_DATED_OTM\|13\|1\|281.0000\|281.0`, then `GC\|SHORT_DATED_OTM\|17\|1\|267.0000\|267.0` and `GC\|BLOCK_TRADE\|15\|1\|240.0000\|240.0` | 2026-09-20 |
| P74 Open interest is 0 on 100.0% of ES and NQ UOA events and 35.9% of GC's over 14 days | measured | Same exec, `select underlying, count(*) n, count(*) filter (where coalesce(open_interest,0)=0) oi_zero, count(*) filter (where coalesce(volume_oi_ratio,0)=0) ratio_zero from public.uoa_events where ts > now() - interval '14 days' group by underlying order by underlying;` -> `ES\|23591\|23591\|23591`, `GC\|1082\|388\|388`, `NQ\|2968\|2968\|2968`. So 26,947 of 27,641 events, 97.5% | 2026-09-20 |
| P75 A stored ratio of zero and a zero open interest are the same population, exactly, in all three products | measured | The `oi_zero` and `ratio_zero` columns of the query in P74 are equal on every row: 23591/23591, 388/388, 2968/2968 | 2026-09-20 |
| P76 That is because the three detector sites write the literal `0.0` when open interest is not positive, so a stored zero is an undefined division and never a measured ratio of zero | mechanism | `uoa/detector.py:395-397` `state.session_volume / state.open_interest if state.open_interest > 0 else 0.0`; `:475-479` and `:543-547` both initialise `vol_oi_ratio = 0.0` and only assign inside `if state.open_interest > 0:` | 2026-09-20 |
| P77 Where open interest IS positive the three rendered numbers still do not divide: 527 of GC's 694 such events disagree | measured | Same exec, `select count(*) oi_pos, count(*) filter (where abs(volume_oi_ratio - volume::numeric/open_interest) > 0.01) disagree from public.uoa_events where ts > now() - interval '14 days' and underlying='GC' and open_interest > 0;` -> `694\|527` | 2026-09-20 |
| P78 Every UOA event stored in the last 14 days carries a `source_trade_id`, in all nine product x signal-type groups | measured | Same exec, `select underlying, signal_type, count(*) n, count(*) filter (where source_trade_id is null) no_trade_id from public.uoa_events where ts > now() - interval '14 days' group by underlying, signal_type order by 1,2;` -> nine rows, `no_trade_id` = `0` on every one; ES 715/11625/11251, GC 246/627/209, NQ 69/767/2132 | 2026-09-20 |
| P79 So every stored event came through the three trade-path sites and none through the snapshot adapter, which is why B8 fixing three sites covers the whole population | mechanism | `source_trade_id` is assigned in exactly one place, `uoa/detector.py:346-347`, inside `process_trade`'s loop over the three `check_*` results; `uoa/snapshot_adapter.py:259-277` constructs its `UOAEvent` with no `source_trade_id` argument, so an adapter-made event would store NULL. P64 already records that nothing constructs the adapter | 2026-09-20 |
| P80 The number the ratio divides is on no wire and in no column today | mechanism | `websocket/serializers.py:661-663` sends `volume`, `open_interest` and `volume_oi_ratio` and nothing else of the kind; `core/models.py:656-677` `UOAEventModel` declares 18 columns and no session volume; `websocket/history_api.py:555-557` normalizes the same three names | 2026-09-20 |
| P81 The page already renders the em dash for a null ratio, so B8 adds no new sentinel and no new render path | mechanism | `frontend/src/features/options/UoaFeed.tsx:44` `const ratio = row.volumeOiRatio === null ? EMDASH : ...`; `optionsLogic.ts:95` types `volumeOiRatio: number \| null` and `:118` parses it with `finiteNumber`, which returns null for a missing or non-finite value | 2026-09-20 |
| P82 `public.uoa_events` is a compressed hypertable of 153,430 rows on TimescaleDB 2.26.1, with 13 of its 15 chunks compressed | measured | Same exec, `select extversion from pg_extension where extname='timescaledb';` -> `2.26.1`; `select count(*) total, count(*) filter (where is_compressed) compressed from timescaledb_information.chunks where hypertable_name='uoa_events';` -> `15\|13`; `select count(*) from public.uoa_events;` -> `153430`; `timescaledb_information.hypertables` gives `public\|uoa_events\|t` | 2026-09-20 |
| P83 A nullable column has been added to this exact table before, after compression was enabled on it, in the form `0048` copies | mechanism | `alembic/versions/0013_data_repository.py:377` `_enable_compression("uoa_events", "underlying", "7 days")`; `alembic/versions/0015_coverage_natural_key_uoa_identity.py:61` `op.add_column("uoa_events", sa.Column("source_trade_id", sa.Text(), nullable=True))`, with no `schema=` kwarg because the model resolves to the default schema | 2026-09-20 |
| P84 `UOAEventModel.__table__.schema` is `None` and the table lives in `public`, so `0048` passes no `schema=` kwarg | measured | `$env:PYTHONPATH="src"; python -c "from booksmart.core.models import UOAEventModel as M; print('tablename=', M.__tablename__, 'schema=', repr(M.__table__.schema))"` -> `tablename= uoa_events schema= None`; the catalog read in P82 returns `public\|uoa_events` | 2026-09-20 |
| P85 Retention on `uoa_events` is 365 days, so a row written before B8 ages out rather than needing a backfill | mechanism | `alembic/versions/0013_data_repository.py:378` `_add_retention("uoa_events", "365 days")` | 2026-09-20 |
| P86 The alembic head is `0047` in the tree and in the running database, so `0048` is the next number | measured | `alembic/versions/0047_narrative_shadow_envelope.py:22-23` `revision = "0047"`, `down_revision = "0046"`, and no `0048_*` file exists; same exec, `select version_num from public.alembic_version;` -> `0047` | 2026-09-20 |
| P87 Making `volume_oi_ratio` nullable breaks no existing test, because every test writes a non-zero value and only two assert on it | measured | `Grep 'volume_oi_ratio' over tests/` returns 40 lines; 26 are `volume_oi_ratio=<non-zero>` constructor arguments, the only serialized-value assertions are `tests/e2e/test_uoa_contract.py:63` `== 0.5` and `:300` `== 0.33`, and the remaining hits are the config key `volume_oi_ratio_threshold`, the two wire-name lists and a specialist forbidden-word list | 2026-09-20 |
| P88 Adding a column to `uoa_events` does not break the model-column test, which checks a subset | mechanism | `tests/test_migration_0013.py:96-99` `actual = set(model.__table__.columns.keys()); missing = cols - actual; assert not missing`, so an extra column is invisible to it; the `uoa_events` spec is at `:57-60` | 2026-09-20 |
| P89 A stored zero-OI row cannot have its session volume reconstructed, which is why D-B8c stores it rather than deriving it | mechanism | The only relation between the stored columns is `session_volume = volume_oi_ratio * open_interest` (`detector.py:395-397`), and where `open_interest` is 0 both factors are 0, so the product is 0 for every possible session volume. P74 puts that population at 97.5% of 14 days of events | 2026-09-20 |
| P90 A failed `0048` stops the deploy with production untouched, because the migration gate runs before `up -d` and from a one-shot container | mechanism | `scripts/deploy.ps1:572-573` runs `docker compose ... run --rm --no-deps booksmart alembic upgrade head`, `:574-578` exits 1 on a non-zero code printing "The live app is UNTOUCHED (still on the previous image)", and `up -d` is at `:585`, after that gate. AGENTS.md cites this block as `:477-559`, which has drifted; anchor on the `Migration gate:` string | 2026-09-20 |
| **S8q, B2's text readers (found in implementation, after S8)** ||||
| P91 After S4, three text readers crash on an absent P/C, and each raises `TypeError: unsupported format string passed to NoneType.__format__` | measured | Scratch worktree `bs-pcred` at `78398e71` with S8q's three new tests: `python -m pytest -o "pythonpath=src ." tests/options/test_pc_ratio_unavailable.py tests/options/test_options_audit_phase1.py -q -p no:cacheprovider` -> `3 failed, 19 passed`, raising at `src\booksmart\ai\prompt_builder.py:1794`, `:1825` and `src\booksmart\telegram\formatters.py:834` | 2026-09-27 |
| P92 The Telegram reader receives None because both hedging events copy the key with a default that only covers a missing key | mechanism | `options/engine.py:262` and `:1477` pass `pc_trend_score=hedging.get("pc_trend_score", 0.0)` into `HedgingPressureUpdate`, and `telegram/formatters.py:892` does the same for the 0DTE card; S4's `engine.py:1009` stores the key as `None`, so `.get` returns `None`. `main.py:5628` formats the "all" card in a loop whose `except Exception` logs and retries every 30 s, so the card would stop posting for as long as no call has traded | 2026-09-27 |
| P92b The prompt crash reaches every AI prompt, because all five builders render the options and hedging blocks through the one method | mechanism | `ai/prompt_builder.py` calls `_format_context_sections` from `build_signal_prompt` (`:394`), `build_brief_prompt` (`:504`), `build_daily_brief_prompt` (`:599`), `build_weekly_brief_prompt` (`:658`) and `build_confirmation_prompt` (`:715`), and `ai/context_engine.py:229-231` fills `context["options"]` and `context["hedging_pressure"]` from the engine's latest snapshot and hedging dict | 2026-09-27 |
| P93 No other reader in `src/` formats either value | measured | `Grep 'pc_ratio\|pc_trend_score\|pc_trend'` over `src/` at `78398e71` returns 24 lines. The only format specs are the three in P91 and `engine.py:991`, which S4 guards. The rest pass the value through: `websocket/serializers.py:983`, `history_api.py:493` (`_f`, which maps None to None at `:104-105`), `options/repository.py:124` and `:196` into `pc_ratio = Column(Float, nullable=True)` (`core/booksmart_data_models.py:435`), and `core/models.py:953` into `pc_trend_score NUMERIC(5, 4)` with no `NOT NULL` (`alembic/versions/0005_add_core_postgres_tables.py:354`) | 2026-09-27 |
| P94 The plan's census missed them because P20 to P22 and D-B2a to D-B2c trace the value to the engine and the frontend, and not to the Python formatters | mechanism | Lines 333 to 335 and 467 to 479 of this file name `engine.py`, `guards.ts` and the page modules, and no `ai/` or `telegram/` path | 2026-09-27 |
| P95 Two existing tests still assert the P/C that S4 removed, so `tests/options` is red at `78398e71` | measured | Leg 1's last command, `tests/options -q`, printed `2 failed, 621 passed`: `test_options_audit_phase1.py::TestCallsOnlyChainA3A4::test_no_calls_gives_neutral_pc_ratio` (`== pytest.approx(1.0)`) and `::TestSpotGuard::test_non_positive_spot_safe_dict` (`== 1.0`). With S8q applied in `bs-pcred`: `tests/options` -> `626 passed in 13.11s` | 2026-09-27 |

## Decisions

Each row names what was rejected and why. **operator-facing** marks a choice about what the trader
sees; everything else is a coding decision taken here.

### B1, trading-day DTE

- **D-B1a. One helper in a new module, `src/booksmart/options/trading_dte.py`, and both existing
  helpers delegate to it.** The concern (a market calendar arithmetic) is new, so it gets its own
  module rather than another branch inside the engine. *Rejected:* leaving two implementations in
  sync by docstring, which is how they drifted into one shared defect (P14).
- **D-B1b. `trading_dte` counts business days strictly after `now.date()` up to and including
  `expiry.date()`, with the sign flipped when the expiry is in the past.** Same-day is 0, so the
  whole expiry day stays 0DTE, which is the property `_bucket_dte`'s docstring exists to preserve.
  Friday to Monday is 1. *Rejected:* counting from the expiry backward, which puts the boundary on
  the wrong day and would move 0DTE.
- **D-B1c. The holiday set is read directly from `products/cme_holidays.CME_HOLIDAYS_2026`.** All
  three products import that one table (P17) and all three are CME, so one set is correct for every
  caller. *Rejected:* threading the product's `MarketHoursSpec` through `OptionsEngine` and
  `UOADetector`. It touches two constructors, the `main.py` wiring and every test that builds
  either, for an argument that would carry the same value at all three call sites.
- **D-B1d. `calendar_dte` is deleted and `uoa/detector.py` imports `trading_dte`.** Keeping the old
  name would leave a function whose name says calendar and whose body counts trading days.
  *Rejected:* an alias, which is the accumulation the design principles forbid.
  **`snapshot_adapter._calculate_dte` is knowingly left in place**, added by K7. It is a third
  semantics and it will disagree with `trading_dte` if that path is ever revived, but it is
  reachable from nothing today (P64), so changing it is a behaviour change to dead code with no
  test that can observe it, and deleting it is deleting implemented logic that is not this
  package's. This is a decision NOT to do work: its evidence is P64, and its trigger is the
  `docs/work-inventory.md` row in `## Risks and escalation`.
- **D-B1e. No frontend change.** The chips and the row labels render the wire `dte` and never
  recompute it (P16), so the one backend definition moves all three surfaces, which is exactly what
  the ruling asks for. This is a decision NOT to do work: its evidence is P16.
- **D-B1f. The empty-bucket omission at `engine.py:1100-1101` stays.** With the definition fixed,
  a Friday's `1dte` predicate matches Monday's expiry and the bucket is no longer empty, so the
  omission is not what was hiding it. The absent `0dte` key is a contract consumers rely on
  (`engine.py:1077-1078`). Evidence for not doing the work: P14 plus that docstring.
- **D-B1g. `tests/options/test_phase9_options_batch.py:224` changes from `== 2` to `== 1`, and that
  edit is not change-detector evidence.** `exp = 2026-06-06` is a Saturday, so the assertion is
  correctly objecting to a deliberate behaviour change (P19). D497 asks that this be separated
  explicitly, and it is separated here: the prefactor rule does not apply, because nothing is being
  restructured behaviour-preservingly.
- **D-B1h (operator-facing). The GEX weight basis moves with the definition, and that is
  intended.** The weight rule is `dte <= 1 -> prefer volume` (`engine.py:512`, `:548-551`) and it
  reads the same `_bucket_dte` (P15). So from Friday, a Monday expiry counts as 1 trading day
  rather than 3 calendar days and its quotes become volume-preferred. NET GEX and the hedging
  gauges will move on Fridays on all three products. This is the ruling's intent, a weekend is not
  two days of decay, but it is a visible change to a number you trade on, so it is yours to
  overrule. Added by review finding K4, which also found that nothing pinned it: all 18 quotes in
  `tests/options/test_gex_weight_basis.py` use a Friday `NOW` with either a same-day or a
  twenty-calendar-day expiry (P54), and 0 and 14 sessions sit on the same side of the file's only
  threshold as 0 and 20 calendar days (P55, P56), so not one existing arm can tell the two bases
  apart. S1b adds the arm that can, and S17's M5b is its mutant.

### B2, P/C when there are no calls

- **D-B2a (operator-facing). `pc_ratio` becomes `None` and the page shows the em dash; the PC TREND
  gauge becomes a text row reading `n/a`.** A ratio of 1.00 is a claim of balance that was never
  measured. *Rejected:* `0.0`, which reads as "all puts" and is worse; and a separate
  `pc_ratio_available` boolean, which is a second field for something `None` already says.
- **D-B2b. The composite hedging score is unchanged.** `pc_trend_score` still contributes 0.0 when
  P/C is unavailable, because that is precisely what 1.00 contributed (P21). Making the component
  unavailable while re-weighting the remaining three would change the score for every snapshot
  where GC has no call volume, which is 193 of 382 in the diagnosis window, and the rulings do not
  ask for that. This is a decision NOT to do work; its evidence is P21.
- **D-B2c. The frontend change is one expression in `splitComponents`.** A null component already
  falls through to a text row (P22); today that row reads `null`. *Rejected:* special-casing
  `pc_trend_score` in `ComponentGauges`, which would hardcode a component list the file's own
  docstring forbids.

### B3, the 0DTE surface

- **D-B3a (operator-facing). A DTE<=0 quote is weighted by volume alone, and a `0dte` bucket with
  no volume at all is published unavailable with the ledger's reason.** The expiration ledger
  already refuses to report OI at or past expiry (P24); the GEX weight rule does not, and borrows
  it back whenever a quote's volume is zero (P23). The two must agree. *Rejected:* keeping the OI
  borrow and only changing the display, which leaves a confident gauge computed from a number the
  system has already declared unusable.
- **D-B3b. The staleness test is `dte <= 0`, not a ledger lookup.** The ledger's own rule IS
  `expiration <= evaluation_date` (P24), so the two are the same predicate and threading a ledger
  into `_calculate_from_chain` would buy a second source for one comparison.
- **D-B3c. Unavailability is carried as a string key on the bucket, not as an absent bucket.**
  An absent `0dte` key already means "no 0DTE expiration today" (`engine.py:1077-1078`) and
  overloading it would make the two cases indistinguishable, which is the defect the module's own
  docstring at `ZeroDteModule.tsx:7-13` was written to avoid.
- **D-B3d. 1DTE is left alone.** The ledger withholds OI at or past expiry only, so a 1DTE
  expiry's OI is not structurally stale and the existing `volume if volume > 0 else oi` rule stays
  correct there. A decision not to widen: evidence is P24.

### B4, deleting the unreachable types

- **D-B4a (operator-facing). `UNUSUAL_RATIO` is deleted with `SKEW_SHIFT`.** It is that type's
  frontend label and has no other producer (P28). Keeping it would leave a frontend token nothing
  can emit, which is `ACCUMULATION`'s defect exactly. *Rejected:* keeping it as a reserved name for
  the future IV-surface work, which is what the work-inventory row is for.
- **D-B4b. `SkewThresholds` and `UOAConfig.skew` stay.** The golden config fixture is write-once
  with an append-only provenance document, and this repo already keeps a dead field for that reason
  (P29). No template sets the key, so it is an inert default that costs nothing (P30). This is a
  decision NOT to do work and it is deliberate scope exclusion, not an oversight.
- **D-B4c. `docs/` is out of scope except the `docs/work-inventory.md` row.** `docs/` is gitignored
  and the operator froze `docs/documentation/` on 2026-08-21. `docs/specialists/options.md:189` and
  `:514` still name the type; the work-inventory row says so rather than sweeping them.
- **D-B4d. The three `skills/*/options_flow.md` sentences ARE in scope, and the edit is safe in
  both deploy directions.** They name a type that will not exist. The edit adds no `{{token}}` and
  removes none, so a container running either image renders the file fine; the only effect is prose
  a model reads. It is still a live bind mount, so it is its own step with its own check.
- **D-B4e. B4's two FIND blocks that package A rewrites carry both variants.** Package A's prose
  and its own step text disagree about `ACCUMULATION` (P40), so the step gives FIND-A and FIND-B
  and says which to try first.

### B5, a real severity ladder

- **D-B5a (operator-facing). Four levels on absolute premium, with three cut points per product,
  placed in each product template under `uoa.short_dated`.** GC 5,000 / 25,000 / 75,000; ES 200 /
  1,500 / 7,500; NQ 150 / 1,800 / 6,000, drawn from each product's own measured p50 / p90 / p99
  (P32). Below the lowest cut point is LOW. Nothing is suppressed: the detector's gate stays DTE,
  delta and contract count, so the four levels only spread events that already fire.
- **D-B5b (operator-facing). The ratio to the rolling premium baseline is NOT the primary axis.**
  It is cold for 60%
  to 71% of short-dated symbol-days (P33), so a ladder built on it would fall through to its
  warm-up behaviour most of the time, and the warm-up behaviour is today's two-level defect. This
  is the D480 shape caught before it shipped: the assumption that the baseline is usually available
  was the load-bearing claim, and measuring it refuted it.
  ⚠️ **This overrules the axis the operator ratified** (decision 7 of the adjudication of leg 1),
  so it is the operator's call and not the planner's, and it is surfaced as the D-B5b/c bullet in
  `## Read this first`. Marked operator-facing by review finding K3: the reasoning is sound and the
  measurement reproduced, but the product of the decision is the severity word the trader reads on
  every short-dated alert.
- **D-B5c (operator-facing). The rolling baseline is kept as a one-tier conviction bump, exactly as
  `check_block_trade` uses it.** That honours the ruling's "relative to the product's own rolling
  premium distribution" where the data supports it, costs four lines, mirrors a sibling function
  line for line (P34, P37), and is inert when the baseline is cold. Warm-up behaviour is therefore
  fully specified: below three recorded days the bump does not apply and the absolute ladder alone
  decides. *Rejected:* a new runtime percentile store, which needs its own state, its own
  persistence and its own warm-up, for a distribution the templates can carry as three numbers.
- **D-B5d. `build_uoa_config` reads the new keys with `.get(...)` and the dataclass defaults.**
  A newer image must tolerate an older template (P36). The existing three keys keep their direct
  indexing; only the new ones are optional, so this adds no behaviour for the old fields.
- **D-B5e. The golden config fixture gains three keys under `uoa.short_dated`, as an authorized
  move appended to `docs/golden-config-provenance.md`.** That is the documented procedure the
  fixture's own test names (P29). *Rejected:* excluding `ShortDatedThresholds` from the snapshot,
  which would silently shrink a regression guard.
- **D-B5f. The dataclass defaults for the three new fields are GC's numbers.** `config.py`'s
  defaults are generic, but `build_uoa_config(None)` returns `CALIBRATED_UOA_CONFIG`, which is GC's
  (`uoa/calibration.py:71-72`), so a profile with no template still gets a working ladder.

### B6, the NET GEX delta

- **D-B6a (operator-facing). The delta is computed on the client from the options snapshot history
  the page already fetches, and renders beside the value.** No backend change, no new wire field
  (P38). *Rejected:* emitting `net_gex_delta` from the engine, which means a repository read per
  pipeline run, a serializer field and a migration-free but wider surface, for a subtraction the
  browser already has both operands for.
- **D-B6b. The delta is the displayed NET GEX minus the second-newest persisted snapshot's
  `total_gex_weighted`.** When the live bucket and the newest persisted row are the same snapshot
  the two readings coincide; when the live bucket is newer the delta spans slightly more than one
  interval, which is still "since the previous snapshot". *Rejected:* newest-persisted minus
  second-newest, which would show a delta that does not belong to the number printed beside it.
- **D-B6c. No delta renders until two snapshots exist.** A zero would read as "unchanged", which is
  a claim. This is the same rule as D-B2a one surface over.

### B7, snapshots are not prints

- **D-B7a. The flag crosses on a new highest MessagePack key, `[Key(26)] IsSnapshot`.** That is the
  repo's own established pattern, and `NormalizedTick.cs:120-124` records why it is backward
  compatible (P12). *Rejected:* a new NATS subject, which doubles the subscription surface for one
  boolean; and inferring the flag in Python from a whole-second `ts`, which is a heuristic with a
  measured 17% to 42% base rate (P9) and would silently drop real prints.
- **D-B7b. A flagged frame updates the cached quote's `last` and nothing else.** It does not bump
  session volume, is not written to `public.options_trades`, and is not passed to
  `_trade_callback`. The price is real information; the volume and the event are not, because the
  trade already happened and was already counted.
- **D-B7c. The first-quote gate is still cleared by a flagged frame.** A snapshot IS the last
  known price, so refusing to clear the gate would keep a symbol artificially dark after a
  resubscribe.
- **D-B7d. A snapshot row is skipped, not stored with a flag.** *Rejected:* an `is_snapshot` column
  on `public.options_trades`, which is an Alembic migration on a live hypertable, is an anti-goal
  here, and the column would be written and never read: no code in `src` selects from that table,
  measured rather than taken from the recorder's own comment (P13, corrected by K5).
- **D-B7e. The change is inert if the vendor never sets the flag.** Every new branch is behind
  `if is_snapshot:`, and the bridge writes `false` when the field is absent, so the worst case is
  the behaviour that ships today. That is what makes B7 safe to sequence last rather than gate on
  an operator decision.
- **D-B7f. A counter makes the open question answerable.** The feed logs a structured event on
  every skipped frame with the symbol and the reason, so one query after deploy settles whether
  Rithmic populates the flag. The escalation if it reads zero is in `## Risks and escalation`; the
  heuristic fallback is named there and is deliberately NOT built now.

### B8, the ratio that is not a ratio

- **D-B8a (operator-facing). The row reads `13 lot · 281/1 (281.0×)`, and `20 lot · 20/0 (—)` when
  open interest is zero.** The full statement of what changes on the page, including what ES and NQ
  look like afterwards, is in `## Read this first`. It is the operator's own ruling on adjudication
  item 1c and is not re-argued here.
- **D-B8b. `None` is the absent ratio, not `0.0` and not `-1`.** `volume_oi_ratio` becomes
  `float | None` on `UOAEvent`, the serializer passes the null through instead of calling `round`
  on it, and the page renders the em dash it already has for exactly this case (P81). That is the
  same sentinel shape as B2 one surface over, which is the point: two different absences on one
  page should not read as two different things. The OI conviction bump at `detector.py:401` grows
  an `is not None` guard, which preserves today's behaviour exactly, because `0.0 > 2.0` was
  already false.
- **D-B8c. `session_volume` is STORED, in one new nullable column, rather than derived.** The number
  the ratio divides is on no wire and in no column (P80), and it cannot be recovered from a stored
  row where open interest is 0, which is 97.5% of them (P89, P74). So the alternatives are not
  cheaper versions of this, they are all lossy. *Rejected, each with the reason:*
  - **Send it live only and leave history without it.** The UOA feed's seed alone is 250 rows
    (`UoaFeed.tsx:13`), so the rows a trader actually looks at are overwhelmingly history rows, and
    they would dash the middle number indefinitely rather than for one retention window.
  - **Reconstruct it in the history normalizer as `ratio * open_interest`.** Impossible for the
    zero-OI population (P89), and lossy above it, because the stored ratio is `Numeric(12, 4)`.
  - **Reuse the existing `volume` column by redefining it as session volume.** That is a column
    changing meaning mid-history with nothing in the row to say which era it belongs to, which is
    the exact defect recorded for `liquidity_dynamics.sample_count`. Refused.
  - **`UPDATE` the stored rows to repair them.** An irreversible rewrite of 153,430 production rows
    (P82) to answer a rendering question, and it cannot produce the missing number anyway (P89).
- **D-B8d. The read side repairs the legacy zero-OI ratio, and that branch has a removal trigger.**
  `normalize_uoa_history` returns `None` for the ratio when the stored `open_interest` is 0 or
  NULL, so from the day B8 ships every zero-OI row reads the same dash whether it was written
  before or after. Without it the same fact renders two ways side by side in one feed for up to a
  year (P85). It is a stopgap, so it is recorded as one rather than left to look permanent:
  **owner** is whoever closes B8, **trigger** is
  `select count(*) from public.uoa_events where open_interest = 0 and volume_oi_ratio is not null`
  returning 0, and the `docs/work-inventory.md` row carrying both goes in with this package's close.
- **D-B8e. `session_volume` is appended to the `UOAEvent` dataclass with a default of `None`,
  never inserted.** `UOAEvent` is a `slots=True` dataclass with 26 construction sites under `tests`
  alone (P87); appending a defaulted field cannot shift a positional argument, while
  inserting one silently can. The `float | None` widening of `volume_oi_ratio` is in place, because
  it changes no field's position.
- **D-B8f. The migration follows `0047`'s form, not `0045`'s.** `op.add_column` with the schema
  handled the way the model resolves it (P84), because that is the head's own shape and it has a
  small, DB-free test template in `tests/test_migration_0047_schema.py` that pins the table name,
  the schema, the nullability and the revision chain. *Rejected:* `0045`'s raw
  `ALTER TABLE ... ADD COLUMN IF NOT EXISTS`, whose idempotence buys nothing for a column no other
  path creates.
- **D-B8g. The three detector sites are the whole population, so the snapshot adapter is left
  alone.** Every stored event in 14 days carries a `source_trade_id` (P78), which only the trade
  path sets (P79), and nothing constructs the adapter (P64). `snapshot_adapter.py:245` keeps its
  `else 0.0` and joins `:321` as a dormant second definition in the same unreachable file, under
  the `uoa_adapter` trigger K7 already put in `## Risks and escalation`. Fixing it would mean
  testing a path no product runs.

**Conventions, and they bind every step below.**

- **Red commit, then green commit.** The failing test is committed on its own, first, so the red
  state is in git history. Each red step quotes the failure you must see. A different failure means
  the tree has moved: STOP and say so.
- **Every FIND block matches exactly once** in the file named in the paragraph immediately above it.
  Gate 0 proves that before you edit anything. Three blocks are marked **AFTER-A** and match zero
  times at `412d7e88` on purpose: their text is what package A's plan writes, so they exist only
  once package A has landed.
- **Line endings.** The source files here are CRLF and this plan is LF. Gate 0's `eol` column names
  what each target actually holds. Match the file, never the plan.
- **Command budget.** Every Python command below is file-scoped and returns in well under 20 s,
  because the implementer's harness kills a command at 30,000 ms. The whole-suite
  `PYTHONPATH=src python -m pytest tests -q`, a project-wide `npx tsc -b`, the dotnet SDK container
  and any deploy belong to the dispatching session, not to a step.
- **The first frontend command of a session is the expensive one, and it belongs to the
  dispatching session.** Before dispatching, that session runs
  `cd frontend; npx vitest run src/features/options/optionsLogic.test.ts` once. Warm, C6's four
  files return in 7.7 s and `npx tsc -b` in 12.2 s (P60, P61), both well inside the kill; cold,
  C6 has been measured at 38.1 s, which is over it (P62). **So if a frontend command here comes
  back as `Command failed: Command timed out after 30000ms`, read it as a cold start and not as a
  failing check**: report it and stop, rather than re-running it or treating the deliverable as
  broken. The cost is keyed on `frontend/node_modules/.vite` (P63). Whichever frontend command
  runs first pays it, so it lands either on the first frontend verify in the steps or, for an
  implementer who leaves the frontend until last, on C6 itself while the contract is being
  checked, which is the worst place for it.
- **PowerShell 5.1** has no `&&` and no `||`. Chain with `;` and `if ($?) { }`. Set the path once
  per shell with `$env:PYTHONPATH="src"`.
- Frontend commands run from `frontend/`. **Never `npm run build`**: it writes straight into the
  live caddy mount.
- Commit subjects follow the repo's house style: lowercase after the `type(scope):` prefix, 72
  characters, no trailing period, no em dash.

---

#### Gate 0. Prove the anchors and read the line endings

```
python tasks/options-fixes-b-find-count.py
```

Expected last two lines:

```
rows=116
not_resolved=0
```

and exit 0. That is the output measured on 2026-09-20, after review round 1. **It read `rows=87` on
2026-09-19 and both numbers are correct for the plan as it stood.** Of the 29 new blocks, **27 are
B8's** S15 and S16 (counted off the instrument's own rows: 27 carry an `S15`/`S16` label and 89 do
not), and the other two came from K1's rewrite of the history steps. Every row's `base`
column reads `1`, except three rows (S6d, S8f, S8g) which read `A:1` because their text is package
A's REPLACE text and lives in package A's plan rather than at the base commit.

⚠️ **The counts are taken at `412d7e88`, not at HEAD**, because that is the revision every FIND
block was read against. `main` had already moved two `tasks/`-only commits past it when this plan
was written, and no file any block names is touched by either.

**If any row reads `0` or `NOFILE`, STOP.** Some file has moved since `412d7e88` and the FIND text
has to be re-derived against the current file. Do not guess at a near match.

⚠️ **Two targets are LF and the rest are CRLF**, which is exactly why the column exists:
`frontend/src/features/options/modules/ZeroDteModule.tsx` and
`tests/test_recorder_options_parse_gate.py` are LF; everything else the plan edits is CRLF. An
editor that writes LF into a CRLF file produces a diff that touches every line.

⚠️ **S8o is applied to three files and the instrument scores one.** The FIND text is identical in
`skills/es/options_flow.md`, `skills/gc/options_flow.md` and `skills/nq/options_flow.md`, and the
row you see is the `nq` copy, because the target is resolved from the last path named. Apply all
three. Measured 2026-09-19 with the needle read out of this plan's own fence rather than retyped,
which is the only form that survives the shell: `es=1 gc=1 nq=1` at `412d7e88` (P49).

---

#### S0. Confirm package A has landed

Package B applies on top of package A. Three of its search blocks are package A's REPLACE text.

```powershell
(Select-String -Path src/booksmart/options/engine.py -Pattern 'all_hedging is not None' -SimpleMatch | Measure-Object).Count
(Select-String -Path src/booksmart/websocket/serializers.py -Pattern '"SHORT_DATED_OTM": "OTM"' -SimpleMatch | Measure-Object).Count
```

**Expected: `1` from each.** A blank line from either is a dead shell, not a missing package A.
Re-run it in the other shell before concluding anything.

⚠️ **The count is what makes this gate readable, and it was added by review finding K10.** The
bare `Select-String` these two lines replace printed the matching line on success and **nothing**
on failure, which is the worst shape a check can have on this host: a shell that accepts a command
and executes nothing returns exactly what "package A has not landed" returns, and `Select-String`
exits 0 either way, so there is no exit code to read. `Measure-Object` has to print a number, so
an empty answer can only mean the shell.

If either prints `0`, package A is not in the tree. **STOP and report it.** Do not implement
package A yourself, and do not rewrite package B's FIND blocks to match the pre-A text: the two
plans have a frozen contract each and reconciling them is the dispatching session's call.

---

### B1 - DTE counts trading days

Five call sites compute a days-to-expiry today and three of them must change. The fourth,
`engine.py:814` (`days = max((q.expiration.date() - now.date()).days, 0)`), feeds the
Black-Scholes time-to-expiry in years and **stays calendar**, because option decay is calendar
time. Touching it is an anti-goal (AG3).

⚠️ **The fifth is dormant and stays dormant: `options/uoa/snapshot_adapter.py:321`**, added to
this census by review finding K7. `_calculate_dte` there is a third semantics again, `max(0,
(expiry - now).days)`, which floors a timedelta rather than subtracting dates and clamps a past
expiry to 0, and it feeds `dte=` on the events that adapter builds (`:238`). It is unreachable
today: `UOASnapshotAdapter` is constructed nowhere in `src`, `OptionsEngine.uoa_adapter` defaults
to `None` (`engine.py:94`, `:110`) and nothing passes it, both consumers are behind
`if self.uoa_adapter` (`:284`, `:1471`), and `main.py:2910-2911` records the live path as
superseding it (P64). Leave it alone here and see D-B1d.

#### S1 - B1 red: pin the trading-day count on the three seams that display it

**S1a.** Create `tests/options/test_trading_dte.py`:

```python
"""DTE is a session count, not a calendar diff, on every seam that displays it.

Friday's read of a Monday expiry is 1 DTE. The three seams are the engine's
bucket filter (the dashboard's DTE chips), the UOA detector (the 0d/1d/7d row
labels) and the history API's persisted strike rows.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.options.engine import OptionsEngine
from booksmart.websocket.history_api import HistoryApi

# 2026-06-04 Thu, 06-05 Fri, 06-08 Mon. 2026-11-26 is Thanksgiving (CME closed).
THU = datetime(2026, 6, 4, 12, 0, tzinfo=timezone.utc)
FRI = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
MON = datetime(2026, 6, 8, 12, 0, tzinfo=timezone.utc)


def test_monday_expiry_read_on_friday_is_one() -> None:
    assert OptionsEngine._bucket_dte(MON.replace(hour=18), FRI) == 1


def test_holiday_is_not_a_session() -> None:
    wed = datetime(2026, 11, 25, 12, 0, tzinfo=timezone.utc)
    fri_after_thanksgiving = datetime(2026, 11, 27, 18, 0, tzinfo=timezone.utc)
    assert OptionsEngine._bucket_dte(fri_after_thanksgiving, wed) == 1


def test_expiry_day_stays_zero_all_day() -> None:
    evening = datetime(2026, 6, 5, 22, 0, tzinfo=timezone.utc)
    assert OptionsEngine._bucket_dte(FRI.replace(hour=18), evening) == 0


def test_past_expiry_keeps_its_sign_and_counts_sessions() -> None:
    assert OptionsEngine._bucket_dte(THU.replace(hour=18), MON) == -2


def test_history_strike_dte_counts_sessions() -> None:
    assert HistoryApi._strike_dte("2026-06-08T18:00:00+00:00", FRI) == 1
```

**S1b.** B1 also moves the GEX weight basis (D-B1h), and no arm in the weight suite spans a
weekend, so add the one that does. In `tests/options/test_gex_weight_basis.py`, FIND:

```python
    expected = strike_gex(GAMMA, 200, SPOT, multiplier=100, is_call=True)
    assert expected == pytest.approx(8_000_000.0)
    assert snap["total_gex"] == pytest.approx(expected)
    assert snap["gex_basis"] == "oi"
```

REPLACE:

```python
    expected = strike_gex(GAMMA, 200, SPOT, multiplier=100, is_call=True)
    assert expected == pytest.approx(8_000_000.0)
    assert snap["total_gex"] == pytest.approx(expected)
    assert snap["gex_basis"] == "oi"


def test_friday_read_of_monday_expiry_prefers_volume():
    """A Monday expiry read on Friday is 1 session, so volume is the weight (B1).

    NOW is Friday 2026-06-05 and the expiry is Monday 2026-06-08: three calendar
    days, one session. OI=200/vol=100 therefore weights by volume (100), giving
    strike_gex(0.01, 100, 2000) == 4_000_000. Under the calendar diff the same
    quote reads DTE3, takes the OI-strict branch at weight 200, and doubles to
    8_000_000. This is the only arm in the file that spans a weekend.
    """
    exp_mon = datetime(2026, 6, 8, 18, 0, tzinfo=timezone.utc)
    snap = _engine()._calculate_from_chain(
        _chain([_quote(2000.0, exp_mon, OptionType.CALL, open_interest=200, volume=100)]),
        now=NOW,
    )
    expected = strike_gex(GAMMA, 100, SPOT, multiplier=100, is_call=True)
    assert expected == pytest.approx(4_000_000.0)
    assert snap["total_gex"] == pytest.approx(expected)
```

⚠️ **The anchor is the only four-line assert group in that file carrying `GAMMA, 200` and
`8_000_000.0`, so it matches once; Gate 0 proves it.** `datetime` and `timezone` are already
imported at `tests/options/test_gex_weight_basis.py:29`, so this needs no import edit, and the
expiry is a local rather than a module constant so no other arm's reading changes.

⚠️ **`gex_basis` is deliberately not asserted here.** It reads `"oi"` on both bases - one
DTE>=2 quote with OI leaves the valve unfired, and one DTE<=1 quote leaves it vacuous - so it
cannot separate them. `total_gex` is the seam the trader observes and it is what moves.

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_trading_dte.py -q
```

**Expected: `4 failed, 1 passed`.** The four failures read `assert 3 == 1`, `assert 2 == 1`,
`assert -4 == -2` and `assert 3 == 1`. `test_expiry_day_stays_zero_all_day` passes today and must
keep passing: it is the invariant the calendar diff already gets right.

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_gex_weight_basis.py -q
```

**Expected: `1 failed, 8 passed`.** Measured on 2026-09-20 in a scratch copy of `412d7e88` with
S1b applied, the anchor matching exactly once (P57):

```
E       assert 8000000.0 == 4000000.0 +- 4
E         Obtained: 8000000.0
E         Expected: 4000000.0 +- 4
tests\options\test_gex_weight_basis.py:144: AssertionError
FAILED tests/options/test_gex_weight_basis.py::test_friday_read_of_monday_expiry_prefers_volume
1 failed, 8 passed in 3.34s
```

**Commit the tests alone:** `test(options): pin trading-day dte on the three seams`

#### S2 - B1 green: one helper, three delegations

**S2a.** Create `src/booksmart/options/trading_dte.py`:

```python
"""Trading-day days-to-expiry, shared by the engine, the UOA detector and history.

DTE counts sessions rather than calendar days, so a Friday read of a Monday
expiry is 1. Weekends and the CME holiday table are skipped. A past expiry
keeps its negative sign and is counted the same way.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from ..products.cme_holidays import CME_HOLIDAYS_2026

_HOLIDAYS = frozenset(CME_HOLIDAYS_2026)


def _is_session(day: date) -> bool:
    return day.weekday() < 5 and day not in _HOLIDAYS


def trading_dte(expiration: datetime, now: datetime | None = None) -> int:
    """Sessions from ``now`` to ``expiration``, counting the expiry day itself."""
    ref = (now or datetime.now(timezone.utc)).date()
    target = expiration.date()
    if target == ref:
        return 0
    step = timedelta(days=1 if target > ref else -1)
    day, count = ref, 0
    while day != target:
        day += step
        if _is_session(day):
            count += 1
    return count if target > ref else -count
```

**S2b.** In `src/booksmart/options/engine.py`, FIND:

```python
from .greeks import MIN_TIME_TO_EXPIRY_YEARS
from .types import OptionQuote, OptionsChainSnapshot
```

REPLACE:

```python
from .greeks import MIN_TIME_TO_EXPIRY_YEARS
from .trading_dte import trading_dte
from .types import OptionQuote, OptionsChainSnapshot
```

**S2c.** In `src/booksmart/options/engine.py`, FIND:

```python
    @staticmethod
    def _bucket_dte(expiration: datetime, now: datetime | None = None) -> int:
        """Calendar-date days-to-expiry for bucket filtering.

        Uses a calendar-date diff (``expiration.date() - now.date()``) rather than
        ``timedelta.days`` flooring so an option keeps DTE==0 for the whole expiry
        day regardless of intraday time — matching the discovery filter's DTE math.
        The uoa ``calendar_dte`` helper shares this exact calendar-diff logic.
        """
        ref = now or datetime.now(timezone.utc)
        return (expiration.date() - ref.date()).days
```

REPLACE:

```python
    @staticmethod
    def _bucket_dte(expiration: datetime, now: datetime | None = None) -> int:
        """Trading-day days-to-expiry for bucket filtering.

        Sessions, not calendar days: a Friday read of a Monday expiry is 1, and an
        option keeps DTE==0 for the whole expiry day whatever the intraday time.
        The uoa detector and the history API delegate to the same helper.
        """
        return trading_dte(expiration, now)
```

⚠️ **The dash in the FIND's third docstring line is whatever the file holds.** Gate 0 counts this
block; if it reports 0, copy the four docstring lines out of the file rather than out of this plan
and re-run. Everything else in the block is ASCII.

**S2d.** In `src/booksmart/options/uoa/detector.py`, FIND:

```python
from .config import DEFAULT_UOA_CONFIG, UOAConfig
```

REPLACE:

```python
from ..trading_dte import trading_dte
from .config import DEFAULT_UOA_CONFIG, UOAConfig
```

**S2e.** In `src/booksmart/options/uoa/detector.py`, delete the local helper. The FIND carries the
`logger` line above it so the REPLACE never leaves a blank-line count to judge. FIND:

```python
logger = logging.getLogger(__name__)


def calendar_dte(expiry: datetime, now: datetime | None = None) -> int:
    """Calendar-date days-to-expiry (``expiry.date() - now.date()``).

    Matches the engine's ``_bucket_dte`` date-diff so an option keeps DTE==0 for
    the whole expiry day regardless of intraday time, instead of the old
    ``timedelta.days`` intraday floor. Naive expiries are assumed UTC.
    """
    ref = now or datetime.now(timezone.utc)
    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)
    return (expiry.date() - ref.date()).days
```

REPLACE:

```python
logger = logging.getLogger(__name__)
```

`calendar_dte` has exactly two readers, `detector.py:704` (S2f) and
`tests/options/test_phase9_options_batch.py:30` (S2i), and both are rewritten in this step, so
nothing is left importing it (P49).

**S2f.** In `src/booksmart/options/uoa/detector.py`, FIND:

```python
        return calendar_dte(expiry)
```

REPLACE:

```python
        return trading_dte(expiry)
```

**S2g.** In `src/booksmart/websocket/history_api.py`, FIND:

```python
        """Calendar-date DTE of a persisted strike row (mirrors ``_bucket_dte``)."""
        if not expiration or fetched_at is None:
            return None
        try:
            expiry = datetime.fromisoformat(str(expiration))
        except ValueError:
            return None
        return (expiry.date() - fetched_at.date()).days
```

REPLACE:

```python
        """Trading-day DTE of a persisted strike row (mirrors ``_bucket_dte``)."""
        if not expiration or fetched_at is None:
            return None
        try:
            expiry = datetime.fromisoformat(str(expiration))
        except ValueError:
            return None
        return trading_dte(expiry, fetched_at)
```

**S2h.** In `src/booksmart/websocket/history_api.py`, add the import. The file imports nothing from
`booksmart.options` today, so the new line sorts between `feeds` and `websocket`. FIND:

```python
from booksmart.feeds.bars.series import SOURCE_HISTORY, SOURCE_LIVE
from booksmart.websocket.serializers import (
```

REPLACE:

```python
from booksmart.feeds.bars.series import SOURCE_HISTORY, SOURCE_LIVE
from booksmart.options.trading_dte import trading_dte
from booksmart.websocket.serializers import (
```

**S2i.** The existing engine/detector agreement test names a helper that no longer exists. In
`tests/options/test_phase9_options_batch.py`, FIND:

```python
from booksmart.options.uoa.detector import UOADetector, calendar_dte
```

REPLACE:

```python
from booksmart.options.trading_dte import trading_dte
from booksmart.options.uoa.detector import UOADetector
```

**S2j.** In `tests/options/test_phase9_options_batch.py`, FIND:

```python
def test_calendar_dte_matches_bucket_dte() -> None:
    exp = datetime(2026, 6, 6, 2, 0, tzinfo=timezone.utc)
    assert calendar_dte(exp, NOW) == 2
    assert calendar_dte(exp, NOW) == OptionsEngine._bucket_dte(exp, NOW)
    # Whole expiry day stays DTE 0 regardless of intraday time.
    same_day = datetime(2026, 6, 4, 20, 0, tzinfo=timezone.utc)
    assert calendar_dte(same_day, NOW) == 0
```

REPLACE:

```python
def test_trading_dte_matches_bucket_dte() -> None:
    # 2026-06-06 is a Saturday, so the session count is Friday's 1, not 2.
    exp = datetime(2026, 6, 6, 2, 0, tzinfo=timezone.utc)
    assert trading_dte(exp, NOW) == 1
    assert trading_dte(exp, NOW) == OptionsEngine._bucket_dte(exp, NOW)
    # Whole expiry day stays DTE 0 regardless of intraday time.
    same_day = datetime(2026, 6, 4, 20, 0, tzinfo=timezone.utc)
    assert trading_dte(same_day, NOW) == 0
```

**S2k.** One comment in the bucket suite now states the wrong semantics. In
`tests/options/test_gex_buckets.py`, FIND:

```python
# ── _bucket_dte (calendar-date semantics, injected now) ──────────────────────
```

REPLACE:

```python
# ── _bucket_dte (trading-day semantics, injected now) ───────────────────────
```

**S2l.** The weight suite's header comment states the old semantics and one of its two readings
changes. In `tests/options/test_gex_weight_basis.py`, FIND:

```python
# Fixed reference instant. DTE is a calendar-date diff, so expirations on 2026-06-05
# read DTE0 and expirations on 2026-06-25 read DTE20 regardless of intraday time.
```

REPLACE:

```python
# Fixed reference instant, a Friday. DTE counts sessions, so 2026-06-05 reads DTE0,
# 2026-06-08 reads DTE1 and 2026-06-25 reads DTE14 regardless of intraday time.
```

⚠️ **Leave the constant named `EXP_DTE20`.** It reads 14 sessions after this change, measured
(P55), but the name is used by thirteen quotes in the file and the only threshold the file tests
is DTE<=1 against DTE>=2, which 14 and 20 are on the same side of (P56). Renaming it edits every
one of those arms to change no behaviour, which is a change detector's worth of churn for a
label; the comment two lines above it now carries the true reading.

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_trading_dte.py tests/options/test_gex_buckets.py tests/options/test_gex_weight_basis.py tests/options/test_phase9_options_batch.py -q
```

**Expected: all pass, 0 failed.** The three pre-existing `_bucket_dte` tests in
`test_gex_buckets.py` stay green because `NOW` is a Thursday and their expiries are the same
Thursday, the Friday and the Wednesday before, all of which have the same session count and
calendar count (P43). The eight pre-existing arms in `test_gex_weight_basis.py` stay green for
the reason S2l gives, and S1b's ninth arm turns green here: measured on its own,
`9 passed in 1.56s` (P58).

```powershell
python -m ruff check --no-cache src/booksmart/options/trading_dte.py src/booksmart/options/engine.py src/booksmart/options/uoa/detector.py src/booksmart/websocket/history_api.py tests/options/test_trading_dte.py
```

**Expected: `All checks passed!`**

**Commit:** `fix(options): count dte in sessions, not calendar days`

---

### B2 - P/C is unavailable, not 1.00, when no call traded

#### S3 - B2 red: pin the absent value on the engine, the guard and the gauge

**S3a.** Create `tests/options/test_pc_ratio_unavailable.py`:

```python
"""P/C is absent, not 1.00, when nothing traded on the call side.

A put-only chain today publishes pc_ratio 1.0, which the page renders as a
confident neutral reading of a number that was never measured.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType

NOW = datetime(2026, 6, 4, 12, 0, tzinfo=timezone.utc)
EXP = datetime(2026, 6, 25, 18, 0, tzinfo=timezone.utc)


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _put_only_chain() -> OptionsChainSnapshot:
    put = OptionQuote(
        symbol="OGM6 P3200",
        underlying="GC",
        strike=3200.0,
        expiration=EXP,
        option_type=OptionType.PUT,
        bid=10.0,
        ask=11.0,
        volume=400,
        open_interest=900,
        timestamp=NOW,
        gamma=0.01,
        iv=0.20,
    )
    return OptionsChainSnapshot(
        underlying="GC", spot_price=3300.0, quotes=[put], timestamp=NOW, provider="test"
    )


def _snapshot() -> dict:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    return engine._calculate_from_chain(_put_only_chain(), now=NOW)


def test_pc_ratio_is_none_when_no_call_traded() -> None:
    snap = _snapshot()
    assert snap["total_call_volume"] == 0
    assert snap["pc_ratio"] is None


def test_pc_trend_component_is_absent_not_zero() -> None:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    hedging = engine._compute_hedging_pressure(_snapshot())
    assert hedging["pc_trend_score"] is None
    assert "P/C ratio: unavailable" in hedging["narrative"]


def test_composite_score_is_unchanged_by_the_absent_component() -> None:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    snap = _snapshot()
    absent = engine._compute_hedging_pressure(snap)
    neutral = engine._compute_hedging_pressure({**snap, "pc_ratio": 1.0})
    assert absent["score"] == neutral["score"]
```

**S3b.** The bucket guard currently rejects the whole payload when `pc_ratio` is null, so the
page would lose the GEX ladder entirely. In `frontend/src/types/guards.test.ts`, FIND:

```ts
  it('parseLadderBuckets — a zero-gamma status outside the set fails closed', () => {
```

REPLACE:

```ts
  it('parseLadderBucket — a null pc_ratio is kept, not rejected', () => {
    const noCalls = { ...validBuckets, all: { ...allBucket, pc_ratio: null } };
    expect(parseLadderBuckets(noCalls)?.all).not.toBeUndefined();
    expect(parseLadderBuckets(noCalls)?.all?.pc_ratio).toBeNull();
  });

  it('parseLadderBuckets — a zero-gamma status outside the set fails closed', () => {
```

**S3c.** The gauge splitter renders a null component as the literal string `null`. In
`frontend/src/features/options/optionsLogic.test.ts`, FIND:

```ts
  it('clamps out-of-range signed values into the gauge domain', () => {
```

REPLACE:

```ts
  it('renders a null component as an n/a row, never the string "null"', () => {
    const { gauges, rows } = splitComponents({ wall_gravity: 0.4, pc_trend_score: null });
    expect(gauges.map((g) => g.key)).toEqual(['wall_gravity']);
    expect(rows).toEqual([{ key: 'pc_trend_score', label: 'PC TREND', text: 'n/a' }]);
  });

  it('clamps out-of-range signed values into the gauge domain', () => {
```

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_pc_ratio_unavailable.py -q
```

**Expected: `2 failed, 1 passed`,** reading `assert 1.0 is None` and `assert 0.0 is None`. The
third test passes today and must still pass after S4: it is the guard on D-B2a's claim that the
composite does not move.

```powershell
cd frontend; npx vitest run src/types/guards.test.ts src/features/options/optionsLogic.test.ts
```

**Expected: 2 failed.** The guard test fails on `expected undefined not to be undefined`, because
`parseLadderBucket` returns null for the whole bucket; the splitter test fails on
`expected 'null' to be 'n/a'`.

**Commit the tests alone:** `test(options): pin p/c as absent when no call traded`

#### S4 - B2 green: publish `None` and render the em dash

**S4a.** In `src/booksmart/options/engine.py`, the no-quotes early return. FIND:

```python
                "zero_gamma_status": "bad_spot",
                "pc_ratio": 1.0,
```

REPLACE:

```python
                "zero_gamma_status": "bad_spot",
                "pc_ratio": None,
```

**S4b.** In `src/booksmart/options/engine.py`, FIND:

```python
        # When call volume is zero, P/C is undefined; use 1.0 (neutral) rather than a
        # directional value.
        pc_ratio = total_put_volume / total_call_volume if total_call_volume > 0 else 1.0
```

REPLACE:

```python
        # When call volume is zero, P/C is undefined and is published absent, not
        # neutral: 1.0 reads as a measured balance that nothing measured (D-B2a).
        pc_ratio = total_put_volume / total_call_volume if total_call_volume > 0 else None
```

**S4c.** In `src/booksmart/options/engine.py`, FIND:

```python
        pc_ratio = snapshot.get("pc_ratio", 1.0)
```

REPLACE:

```python
        pc_ratio = snapshot.get("pc_ratio")
```

**S4d.** In `src/booksmart/options/engine.py`, FIND:

```python
        # 3. Symmetric P/C trend: (1-pc)/(1+pc). pc=1 -> 0, pc=0 -> +1, pc=2 -> -1/3.
        pc_trend_score = (1.0 - pc_ratio) / (1.0 + pc_ratio) if pc_ratio >= 0 else 0.0
        pc_trend_score = min(max(pc_trend_score, -1.0), 1.0)
```

REPLACE:

```python
        # 3. Symmetric P/C trend: (1-pc)/(1+pc). pc=1 -> 0, pc=0 -> +1, pc=2 -> -1/3.
        # None means no call traded, so the component is absent rather than zero.
        if pc_ratio is None:
            pc_trend_score: float | None = None
        else:
            raw = (1.0 - pc_ratio) / (1.0 + pc_ratio) if pc_ratio >= 0 else 0.0
            pc_trend_score = min(max(raw, -1.0), 1.0)
```

**S4e.** In `src/booksmart/options/engine.py`, FIND:

```python
            + 0.25 * pc_trend_score
```

REPLACE:

```python
            + 0.25 * (pc_trend_score or 0.0)
```

An absent component contributes exactly what a P/C of 1.00 contributed, which is 0.0, so the
composite is unchanged by construction. That is what the third test in S3a pins.

**S4f.** In `src/booksmart/options/engine.py`, FIND:

```python
        narrative = (
            f"{regime} regime ({gex_phrase}, "
            f"intensity {regime_intensity:.2f}); {wall_phrase}. "
            f"P/C ratio: {pc_ratio:.2f}."
        )
```

REPLACE:

```python
        pc_phrase = "unavailable (no call volume)" if pc_ratio is None else f"{pc_ratio:.2f}"
        narrative = (
            f"{regime} regime ({gex_phrase}, "
            f"intensity {regime_intensity:.2f}); {wall_phrase}. "
            f"P/C ratio: {pc_phrase}."
        )
```

**S4g.** In `src/booksmart/options/engine.py`, FIND:

```python
            "pc_trend_score": round(pc_trend_score, 6),
```

REPLACE:

```python
            "pc_trend_score": None if pc_trend_score is None else round(pc_trend_score, 6),
```

**S4h.** In `frontend/src/types/events.ts`, FIND:

```ts
  zero_gamma_status: ZeroGammaStatus | null;
  pc_ratio: number;
```

REPLACE:

```ts
  zero_gamma_status: ZeroGammaStatus | null;
  pc_ratio: number | null;
```

**S4i.** In `frontend/src/types/guards.ts`, FIND:

```ts
  if (net_gex === null || gross_gex === null || pc_ratio === null || hedging === null) {
```

REPLACE:

```ts
  // pc_ratio is nullable from B2: absent means no call traded, not a bad payload.
  if (net_gex === null || gross_gex === null || hedging === null) {
```

**S4j.** In `frontend/src/features/options/OptionsPage.tsx`, FIND:

```tsx
  const pcRatio = headerBucket
    ? headerBucket.pc_ratio.toFixed(2)
    : source.pcRatio !== null
      ? source.pcRatio.toFixed(2)
      : EMDASH;
```

REPLACE:

```tsx
  const pcRatio = headerBucket
    ? (headerBucket.pc_ratio?.toFixed(2) ?? EMDASH)
    : source.pcRatio !== null
      ? source.pcRatio.toFixed(2)
      : EMDASH;
```

**S4k.** In `frontend/src/features/options/modules/GexLadderModule.tsx`, FIND:

```tsx
    ['P/C', bucket ? bucket.pc_ratio.toFixed(2) : EMDASH],
```

REPLACE:

```tsx
    ['P/C', bucket?.pc_ratio?.toFixed(2) ?? EMDASH],
```

**S4l.** In `frontend/src/features/options/modules/ZeroDteModule.tsx`, FIND:

```tsx
              <b className="num">{bucket.pc_ratio.toFixed(2)}</b>
```

REPLACE:

```tsx
              <b className="num">{bucket.pc_ratio?.toFixed(2) ?? EMDASH}</b>
```

⚠️ `EMDASH` must be in scope in `ZeroDteModule.tsx`. If it is not imported there, add it to the
existing import from the same module `GexLadderModule.tsx` imports it from; do not define a second
constant and do not paste a literal dash.

**S4m.** In `frontend/src/features/options/optionsLogic.ts`, FIND:

```ts
    if (v === null) {
      rows.push({ key, label, text: String(components[key]) });
      continue;
    }
```

REPLACE:

```ts
    if (v === null) {
      // An absent component reads n/a; String(null) printed the word "null".
      const raw = components[key];
      rows.push({ key, label, text: raw === null ? 'n/a' : String(raw) });
      continue;
    }
```

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_pc_ratio_unavailable.py tests/options/test_gex_buckets.py -q
```

**Expected: all pass.**

```powershell
cd frontend; npx vitest run src/types/guards.test.ts src/features/options/optionsLogic.test.ts src/features/options/OptionsPage.test.tsx src/features/options/OptionsModules.test.tsx
```

**Expected: all pass.**

```powershell
python -m ruff check --no-cache src/booksmart/options/engine.py tests/options/test_pc_ratio_unavailable.py
```

**Expected: `All checks passed!`**

**Commit:** `fix(options): publish p/c as absent when no call traded`

---

### B3 - 0DTE FOCUS runs on volume, and says why when there is none

#### S5 - B3 red: pin the volume-only basis and the unavailable bucket

Create `tests/options/test_zero_dte_unavailable.py`:

```python
"""A 0DTE bucket with no volume is published unavailable, not OI-weighted.

At or past expiry the expiration ledger withholds open interest as
structurally stale, so borrowing it to weight a 0DTE surface invents a
reading nothing measured. The bucket carries the ledger's own reason instead.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.expiration_ledger import OPEN_INTEREST_WITHHELD_REASON
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType

NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
EXP_0DTE = datetime(2026, 6, 5, 18, 0, tzinfo=timezone.utc)


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _quote(option_type: OptionType, *, volume: int) -> OptionQuote:
    return OptionQuote(
        symbol=f"G1R6 {'C' if option_type is OptionType.CALL else 'P'}2000",
        underlying="GC",
        strike=2000.0,
        expiration=EXP_0DTE,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=volume,
        open_interest=200,
        timestamp=NOW,
        gamma=0.01,
        iv=0.20,
    )


def _zero_dte_bucket(volume: int) -> dict:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    chain = OptionsChainSnapshot(
        underlying="GC",
        spot_price=2000.0,
        quotes=[
            _quote(OptionType.CALL, volume=volume),
            _quote(OptionType.PUT, volume=volume),
        ],
        timestamp=NOW,
        provider="test",
    )
    return engine._compute_buckets(chain, now=NOW)["0dte"]


def test_untraded_0dte_is_unavailable_not_oi_weighted() -> None:
    bucket = _zero_dte_bucket(0)
    assert bucket["unavailable_reason"] == OPEN_INTEREST_WITHHELD_REASON
    assert bucket["snapshot"]["total_gex"] == pytest.approx(0.0)


def test_traded_0dte_is_available() -> None:
    bucket = _zero_dte_bucket(50)
    assert bucket["unavailable_reason"] is None
    assert bucket["snapshot"]["gross_gex"] > 0.0
```

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_zero_dte_unavailable.py -q
```

**Expected: `2 failed`.** Both fail with `KeyError: 'unavailable_reason'`. The first would also
fail on `total_gex`, which is 8,000,000 today because the untraded 0DTE quotes borrow their OI.

**Commit the test alone:** `test(options): pin the untraded 0dte bucket as unavailable`

#### S6 - B3 green: volume-only at expiry, and a reason on the bucket

**S6a.** In `src/booksmart/options/engine.py`, FIND:

```python
from .expiration_ledger import (
    LedgerQuote,
```

REPLACE:

```python
from .expiration_ledger import (
    OPEN_INTEREST_WITHHELD_REASON,
    LedgerQuote,
```

If ruff reports `I001` on this file afterwards, run
`python -m ruff check --no-cache --fix src/booksmart/options/engine.py` and keep whatever order it
writes. Do not reorder by hand.

**S6b.** In `src/booksmart/options/engine.py`, FIND:

```python
            # Weight rule: DTE<=1 prefers volume (OI is structurally stale for the
            # front expiry); DTE>=2 is OI-strict and only borrows volume when the
            # structural valve fired.
            if dte <= self.DTE_VOLUME_PREFERRED_MAX:
                weight = volume if volume > 0 else oi
            else:
                weight = oi if oi > 0 else (volume if fallback else 0)
```

REPLACE:

```python
            # Weight rule: at or past expiry (DTE<=0) volume is the ONLY basis, because
            # the ledger withholds OI as structurally stale there (B3); DTE==1 prefers
            # volume and may still borrow OI; DTE>=2 is OI-strict unless the valve fired.
            if dte <= 0:
                weight = volume
            elif dte <= self.DTE_VOLUME_PREFERRED_MAX:
                weight = volume if volume > 0 else oi
            else:
                weight = oi if oi > 0 else (volume if fallback else 0)
```

The `dte <= 0` cut is the ledger's own rule, not a new threshold:
`expiration_ledger.py:256-258` is `stale = expiration <= evaluation_date` (P22).

**S6c.** In `src/booksmart/options/engine.py`, add the reason helper. FIND:

```python
    _ZERO_GAMMA_BUCKETS = frozenset({"all", "0dte"})
```

REPLACE:

```python
    _ZERO_GAMMA_BUCKETS = frozenset({"all", "0dte"})

    @staticmethod
    def _bucket_unavailable_reason(name: str, subset: list[OptionQuote]) -> str | None:
        """Why a bucket has no weighable basis, or None when it has one.

        At or past expiry the ledger withholds open interest as structurally
        stale, so a 0DTE bucket with no session volume has nothing to weight.
        """
        if name != "0dte" or any(q.volume > 0 for q in subset):
            return None
        return OPEN_INTEREST_WITHHELD_REASON
```

**S6d.** **AFTER-A.** This FIND is package A's S6c REPLACE text
(`tasks/options-fixes-a-2026-09-18.md:2556-2566`) and matches nothing at `412d7e88`. In
`src/booksmart/options/engine.py`, FIND:

```python
            buckets[name] = {
                "snapshot": snapshot,
                "hedging": hedging,
                "quote_count": len(subset),
            }
```

REPLACE:

```python
            buckets[name] = {
                "snapshot": snapshot,
                "hedging": hedging,
                "quote_count": len(subset),
                "unavailable_reason": self._bucket_unavailable_reason(name, subset),
            }
```

The block is indented twelve spaces inside the `for` body, which is what package A writes and what
the file holds at `engine.py:1118-1122` today (P42). `"hedging": hedging` rather than
`"hedging": self._compute_hedging_pressure(snapshot)` is the tell that package A has landed.

**S6e.** The docstring at the top of the same method still says an empty bucket is the only absent
case. In `src/booksmart/options/engine.py`, FIND:

```python
        monthly and all. An empty bucket is OMITTED, and the absent ``0dte`` key
        is the no-0DTE-expiration-today signal consumers rely on.
```

REPLACE:

```python
        monthly and all. An empty bucket is OMITTED, and the absent ``0dte`` key
        is the no-0DTE-expiration-today signal consumers rely on. A bucket that
        exists but has no weighable basis is PRESENT with ``unavailable_reason``.
```

**S6f.** In `src/booksmart/websocket/serializers.py`, FIND:

```python
            "hedging": _ladder_bucket_hedging(bucket.get("hedging") or {}),
        }
```

REPLACE:

```python
            "hedging": _ladder_bucket_hedging(bucket.get("hedging") or {}),
            "unavailable_reason": bucket.get("unavailable_reason"),
        }
```

**S6g.** In `frontend/src/types/events.ts`, FIND:

```ts
  ladder: readonly LadderRung[];
  hedging: LadderHedging;
}
```

REPLACE:

```ts
  ladder: readonly LadderRung[];
  hedging: LadderHedging;
  /** Non-null when the bucket has no weighable basis (B3); the page shows it. */
  unavailable_reason: string | null;
}
```

**S6h.** In `frontend/src/types/guards.ts`, FIND:

```ts
    pc_ratio,
    ladder: parseLadderRungs(v.ladder),
    hedging,
```

REPLACE:

```ts
    pc_ratio,
    ladder: parseLadderRungs(v.ladder),
    hedging,
    unavailable_reason:
      typeof v.unavailable_reason === 'string' ? v.unavailable_reason : null,
```

**S6i.** In `frontend/src/features/options/modules/ZeroDteModule.tsx`, FIND:

```tsx
/** Copy for an absent 0dte bucket — the reason differs by what the ladder IS. */
function emptyCopy(ts: number | null, past: boolean): { title: string; description: string } {
  if (ts === null) {
```

REPLACE:

```tsx
/** Copy for an absent or unweighable 0dte bucket — the reason differs by why. */
function emptyCopy(
  ts: number | null,
  past: boolean,
  reason: string | null,
): { title: string; description: string } {
  if (reason !== null) {
    return {
      title: 'no 0DTE activity yet today',
      description:
        'open interest at or past expiry is structurally stale, and nothing has traded',
    };
  }
  if (ts === null) {
```

**S6j.** In `frontend/src/features/options/modules/ZeroDteModule.tsx`, FIND:

```tsx
  const bucket = ladder.buckets?.['0dte'];
  const volumeWeighted = ladder.gexBasis !== null && VOLUME_BASIS.has(ladder.gexBasis);
  const past = ladder.ts !== null && isPastSession(ladder.ts);
  const empty = emptyCopy(ladder.ts, past);
```

REPLACE:

```tsx
  const bucket = ladder.buckets?.['0dte'];
  const unavailable = bucket?.unavailable_reason ?? null;
  const volumeWeighted = ladder.gexBasis !== null && VOLUME_BASIS.has(ladder.gexBasis);
  const past = ladder.ts !== null && isPastSession(ladder.ts);
  const empty = emptyCopy(ladder.ts, past, unavailable);
```

**S6k.** In `frontend/src/features/options/modules/ZeroDteModule.tsx`, FIND:

```tsx
      {bucket ? (
```

REPLACE:

```tsx
      {bucket && unavailable === null ? (
```

**S6l.** The shared bucket factory in the module tests needs the new field. In
`frontend/src/features/options/OptionsModules.test.tsx`, FIND:

```tsx
    ladder: [{ strike: 2660, gex: 30_000 }, { strike: 2640, gex: -20_000 }],
    hedging: hedging({ wall_gravity: 0.4, oi_shift_score: -0.3 }),
    ...o,
```

REPLACE:

```tsx
    ladder: [{ strike: 2660, gex: 30_000 }, { strike: 2640, gex: -20_000 }],
    hedging: hedging({ wall_gravity: 0.4, oi_shift_score: -0.3 }),
    unavailable_reason: null,
    ...o,
```

**S6m.** In `frontend/src/features/options/OptionsModules.test.tsx`, FIND:

```tsx
describe('ZeroDteModule', () => {
```

REPLACE:

```tsx
describe('ZeroDteModule', () => {
  it('an unweighable 0dte bucket shows the empty state, not a zeroed ladder', () => {
    const { container } = inRouter(
      <ZeroDteModule
        ladder={snap({
          '0dte': bucket({
            unavailable_reason: 'open_interest_structurally_stale_at_or_past_expiry',
          }),
        })}
        decimals={1}
      />,
    );
    expect(container.textContent).toContain('no 0DTE activity yet today');
    expect(container.textContent).not.toContain('P/C');
  });

```

**S6n.** The weight-rule suite pins the superseded behaviour and changes with the code, the same
way package A's S8b moves its contract guard in the green commit. In
`tests/options/test_gex_weight_basis.py`, FIND:

```python
- WEIGHT RULE (per quote, dte = engine._bucket_dte(q.expiration, NOW)):
    dte <= 1 -> weight = volume if volume > 0 else open_interest
                (volume preferred; OI is structurally stale for 0/1DTE)
```

REPLACE:

```python
- WEIGHT RULE (per quote, dte = engine._bucket_dte(q.expiration, NOW)):
    dte <= 0 -> weight = volume, full stop (OI is WITHHELD at/past expiry, B3)
    dte == 1 -> weight = volume if volume > 0 else open_interest
                (volume preferred; OI is structurally stale for 0/1DTE)
```

**S6o.** In `tests/options/test_gex_weight_basis.py`, FIND:

```python
def test_dte0_volume_zero_falls_back_to_oi():
    """DTE0 call OI=200/vol=0 -> volume preferred but zero, so weight = OI (200).

    total_gex == strike_gex(0.01, 200, 2000) == 200 * 40000 == 8_000_000.
    """
    snap = _engine()._calculate_from_chain(
        _chain([_quote(2000.0, EXP_DTE0, OptionType.CALL, open_interest=200, volume=0)]),
        now=NOW,
    )
    expected = strike_gex(GAMMA, 200, SPOT, multiplier=100, is_call=True)
    assert expected == pytest.approx(8_000_000.0)
    assert snap["total_gex"] == pytest.approx(expected)
    assert snap["gex_basis"] == "oi"
```

REPLACE:

```python
def test_dte0_volume_zero_never_borrows_oi():
    """DTE0 call OI=200/vol=0 -> weight 0: OI is withheld at expiry (B3).

    total_gex == 0, and the bucket carrying it is published unavailable with
    the ledger's reason rather than showing an OI-derived surface.
    """
    snap = _engine()._calculate_from_chain(
        _chain([_quote(2000.0, EXP_DTE0, OptionType.CALL, open_interest=200, volume=0)]),
        now=NOW,
    )
    assert snap["total_gex"] == pytest.approx(0.0)
    assert snap["gex_basis"] == "oi"
```

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_zero_dte_unavailable.py tests/options/test_gex_weight_basis.py tests/options/test_gex_buckets.py -q
```

**Expected: all pass.**

```powershell
cd frontend; npx vitest run src/types/guards.test.ts src/features/options/OptionsModules.test.tsx
```

**Expected: all pass.**

```powershell
python -m ruff check --no-cache src/booksmart/options/engine.py src/booksmart/websocket/serializers.py tests/options/test_zero_dte_unavailable.py tests/options/test_gex_weight_basis.py
```

**Expected: `All checks passed!`**

**Commit:** `fix(options): weight 0dte by volume and flag an untraded bucket`

---

### B4 - delete `SKEW_SHIFT`, `UNUSUAL_RATIO` and `ACCUMULATION`

`SKEW_SHIFT` cannot fire: nothing here builds an IV surface, and the adapter says so in its own
docstring. `UNUSUAL_RATIO` is its frontend label and has no other producer, so it inherits
(D-B4a). `ACCUMULATION` was never a backend value at all. `SkewThresholds` and `UOAConfig.skew`
**stay**, because `tests/fixtures/golden_config_gc.json` is write-once (D-B4b, P29, P30).

#### S7 - B4 red: pin the vocabulary that can actually be produced

**S7a.** Create `tests/options/test_uoa_vocabulary.py`:

```python
"""The emitted UOA vocabulary is exactly what a detector can produce.

SKEW_SHIFT needs an IV surface nothing in this repo builds, so it never
fires; UNUSUAL_RATIO is its frontend label and has no other producer.
ACCUMULATION was never a backend value at all.
"""

from __future__ import annotations

from booksmart.options.uoa.types import UOASignalType
from booksmart.websocket.serializers import _UOA_SIGNAL_TYPE_MAP


def test_signal_type_enum_has_only_reachable_members() -> None:
    assert {t.value for t in UOASignalType} == {
        "VOLUME_SPIKE",
        "BLOCK_TRADE",
        "SHORT_DATED_OTM",
    }


def test_wire_vocabulary_has_only_reachable_values() -> None:
    assert set(_UOA_SIGNAL_TYPE_MAP.values()) == {"SPIKE", "BLOCK", "OTM"}
```

**S7b.** The four history assertions name the vocabulary the mocks emit. In
`frontend/src/features/options/optionsHistory.test.tsx`, replace `UNUSUAL_RATIO` with `OTM` on
lines 79, 82, 92, 101 and 132. FIND, one at a time:

```tsx
  it('uoa history rows carry SPIKE/BLOCK/UNUSUAL_RATIO · BUY/SELL · string details', () => {
```

REPLACE:

```tsx
  it('uoa history rows carry SPIKE/BLOCK/OTM · BUY/SELL · string details', () => {
```

then replace each of the four occurrences of

```tsx
      expect(['SPIKE', 'BLOCK', 'UNUSUAL_RATIO']).toContain(
```

with

```tsx
      expect(['SPIKE', 'BLOCK', 'OTM']).toContain(
```

leaving the rest of each line, including the `// real UOA vocabulary` comment on line 132,
untouched. This is the one edit in the plan that is a repeated substitution rather than a unique
FIND; Gate 0 does not score it, and `npx vitest run` is the check.

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_uoa_vocabulary.py -q
```

**Expected: `2 failed`.** The first reads that the enum set also contains `'SKEW_SHIFT'`; the
second that the map values also contain `'UNUSUAL_RATIO'`.

```powershell
cd frontend; npx vitest run src/features/options/optionsHistory.test.tsx
```

**Expected: 1 failed**, reading `expected 'UNUSUAL_RATIO' to be one of [ 'SPIKE', 'BLOCK', 'OTM' ]`
or similar, because the mock generator still produces the retired value.

**Commit the tests alone:** `test(options): pin the reachable uoa vocabulary`

#### S8 - B4 green: remove it end to end

**S8a.** In `src/booksmart/options/uoa/types.py`, FIND:

```python
    SHORT_DATED_OTM = "SHORT_DATED_OTM"
    SKEW_SHIFT = "SKEW_SHIFT"
```

REPLACE:

```python
    SHORT_DATED_OTM = "SHORT_DATED_OTM"
```

**S8b.** In `src/booksmart/options/uoa/signal_provider.py`, FIND:

```python
            UOASignalType.SHORT_DATED_OTM: "Short-Dated OTM",
            UOASignalType.SKEW_SHIFT: "IV Skew Shift",
```

REPLACE:

```python
            UOASignalType.SHORT_DATED_OTM: "Short-Dated OTM",
```

**S8c.** In `src/booksmart/options/uoa/summary.py`, FIND:

```python
            UOASignalType.SHORT_DATED_OTM: "short-dated OTM",
            UOASignalType.SKEW_SHIFT: "skew shift",
```

REPLACE:

```python
            UOASignalType.SHORT_DATED_OTM: "short-dated OTM",
```

**S8d.** In `src/booksmart/options/uoa/snapshot_adapter.py`, FIND:

```python
- SHORT_DATED_OTM: Requires individual trade data
- SKEW_SHIFT: Requires IV surface data not available from BBO quotes
```

REPLACE:

```python
- SHORT_DATED_OTM: Requires individual trade data
```

**S8e.** In `src/booksmart/options/uoa/snapshot_adapter.py`, FIND:

```python
        return ["BLOCK_TRADE", "SHORT_DATED_OTM", "SKEW_SHIFT"]
```

REPLACE:

```python
        return ["BLOCK_TRADE", "SHORT_DATED_OTM"]
```

**S8f.** **AFTER-A.** This FIND is package A's S8a REPLACE text
(`tasks/options-fixes-a-2026-09-18.md:2713-2720`). In
`src/booksmart/websocket/serializers.py`, FIND:

```python
# Backend: VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM | SKEW_SHIFT
# Frontend: BLOCK | SPIKE | OTM | UNUSUAL_RATIO | ACCUMULATION
_UOA_SIGNAL_TYPE_MAP: dict[str, str] = {
    "VOLUME_SPIKE": "SPIKE",
    "BLOCK_TRADE": "BLOCK",
    "SHORT_DATED_OTM": "OTM",
    "SKEW_SHIFT": "UNUSUAL_RATIO",
}
```

REPLACE:

```python
# Backend: VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM
# Frontend: SPIKE | BLOCK | OTM
_UOA_SIGNAL_TYPE_MAP: dict[str, str] = {
    "VOLUME_SPIKE": "SPIKE",
    "BLOCK_TRADE": "BLOCK",
    "SHORT_DATED_OTM": "OTM",
}
```

**S8g.** **AFTER-A.** This FIND is package A's S8b REPLACE text
(`tasks/options-fixes-a-2026-09-18.md:2743`). In `tests/e2e/test_uoa_contract.py`, FIND:

```python
        valid_frontend = {"BLOCK", "SPIKE", "OTM", "UNUSUAL_RATIO", "ACCUMULATION"}
```

REPLACE:

```python
        valid_frontend = {"BLOCK", "SPIKE", "OTM"}
```

**S8h.** The adapter's unsupported list no longer names a signal type that exists. In
`tests/options/test_uoa_live_path.py`, FIND:

```python
        assert "VOLUME_SPIKE" in supported
        # SKEW_SHIFT is NOT supported (was incorrectly listed before)
        assert "SKEW_SHIFT" not in supported
        assert "SKEW_SHIFT" in unsupported
        assert "BLOCK_TRADE" in unsupported
```

REPLACE:

```python
        assert "VOLUME_SPIKE" in supported
        # SKEW_SHIFT is gone entirely (B4): it named a detector nothing can run.
        assert "SKEW_SHIFT" not in supported
        assert "SKEW_SHIFT" not in unsupported
        assert "BLOCK_TRADE" in unsupported
```

**S8i.** In `frontend/src/services/mock/fixtures/events.ts`, FIND:

```ts
  // Real wire enums (serialize_uoa_event): signal_type ∈ SPIKE/BLOCK/UNUSUAL_RATIO
```

REPLACE:

```ts
  // Real wire enums (serialize_uoa_event): signal_type ∈ SPIKE/BLOCK/OTM
```

**S8j.** In `frontend/src/services/mock/fixtures/events.ts`, FIND:

```ts
    signal_type: pick(rng, ['SPIKE', 'BLOCK', 'UNUSUAL_RATIO'] as const),
    volume: randInt(rng, 200, 8000),
    open_interest: randInt(rng, 100, 20000),
```

REPLACE:

```ts
    signal_type: pick(rng, ['SPIKE', 'BLOCK', 'OTM'] as const),
    volume: randInt(rng, 200, 8000),
    open_interest: randInt(rng, 100, 20000),
```

**S8k.** In `frontend/src/services/mock/history.ts`, FIND:

```ts
    // Real wire enums (normalize_uoa_history): signal_type ∈ SPIKE/BLOCK/UNUSUAL_RATIO
```

REPLACE:

```ts
    // Real wire enums (normalize_uoa_history): signal_type ∈ SPIKE/BLOCK/OTM
```

**S8l.** In `frontend/src/services/mock/history.ts`, FIND:

```ts
      signal_type: pick(rng, ['SPIKE', 'BLOCK', 'UNUSUAL_RATIO'] as const),
```

REPLACE:

```ts
      signal_type: pick(rng, ['SPIKE', 'BLOCK', 'OTM'] as const),
```

**S8m.** In `frontend/src/services/mock/fixtures/degraded.ts`, FIND:

```ts
 *  (the real vocabulary is SPIKE/BLOCK/UNUSUAL_RATIO; degraded emits exactly ['SPIKE']). */
```

REPLACE:

```ts
 *  (the real vocabulary is SPIKE/BLOCK/OTM; degraded emits exactly ['SPIKE']). */
```

**S8n.** In `frontend/scripts/headless-p8.mjs`, FIND:

```js
  check('UOA real signal_type vocabulary', /SPIKE|BLOCK|UNUSUAL_RATIO/.test(uoaText));
```

REPLACE:

```js
  check('UOA real signal_type vocabulary', /SPIKE|BLOCK|OTM/.test(uoaText));
```

**S8o.** The three product skills describe a detector that no longer exists. ⚠️ **`skills/` is a
live bind mount: these three edits are inside the running containers the instant the tool
returns.** They are prose only, they add no `{{token}}`, and they remove none, so the deployed
image renders them unchanged in either deploy direction (P50). In each of
`skills/es/options_flow.md`, `skills/gc/options_flow.md` and `skills/nq/options_flow.md`, FIND:

```
(DTE ≤ 2, |delta| ≤ 0.30, strike/spot fallback); `SKEW_SHIFT` still needs the quote path.
```

REPLACE:

```
(DTE ≤ 2, |delta| ≤ 0.30, strike/spot fallback).
```

The three lines are otherwise identical apart from the premium figure, so the FIND above is the
common substring and appears once per file. Gate 0 scores each file separately.

**S8p.** Record the decision and the work it defers. In `docs/work-inventory.md`, grep for the
highest `**Dnnn**`, take the next number, and append a row in that file's existing shape carrying:
the deletion of `SKEW_SHIFT`, `UNUSUAL_RATIO` and `ACCUMULATION`; the reason (no IV surface exists,
so the detector could never fire and its label could never be produced); that `SkewThresholds` and
`UOAConfig.skew` were **kept** because `tests/fixtures/golden_config_gc.json` is write-once; and
the trigger that would revive it, which is building an IV surface from the options quote stream.
Commit the append path-scoped, immediately, as the allocator rule requires.

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_uoa_vocabulary.py tests/options/test_uoa_live_path.py tests/options/test_phase9_options_batch.py -q
```

**Expected: all pass.**

```powershell
cd frontend; npx vitest run src/features/options/optionsHistory.test.tsx src/features/options/OptionsModules.test.tsx
```

**Expected: all pass.**

```powershell
python -m ruff check --no-cache src/booksmart/options/uoa tests/options/test_uoa_vocabulary.py
```

**Expected: `All checks passed!`**

**Commit:** `fix(options): delete the skew detector and its dead labels`

---

### B2 follow-on - the text readers of an absent P/C (S8q)

Found after S8 landed (P91 to P95). S4 made `pc_ratio` and `pc_trend_score` absent, and three Python
formatters still format them as numbers, so each raises on `None`. They now print `n/a`, the
sentinel the same two files already print for an absent OI coverage, zero gamma, and zero delta.
S8q runs before S9, because S10's `tests/options` verify stays red until S8q1 lands. Every FIND
below was counted against `78398e71` and appears exactly once in its file.

#### S8q1 - move two audit tests onto the absent P/C

In `tests/options/test_options_audit_phase1.py`, five edits.

FIND:

```python
- A3/A4: a calls-only / no-crossing chain yields zero_gamma is None and pc_ratio 1.0
  (no phantom bullish P/C, no spot fallback for zero gamma).
```

REPLACE:

```python
- A3/A4: a no-crossing chain yields zero_gamma None, and a chain with no call volume
  yields pc_ratio None (no phantom bullish P/C, no spot fallback for zero gamma).
```

FIND:

```python
    """A3: pc_ratio neutral (1.0) when no calls/puts to ratio; A4: zero_gamma None."""
```

REPLACE:

```python
    """A3: pc_ratio absent (None) when no call traded; A4: zero_gamma None."""
```

FIND:

```python
    def test_no_calls_gives_neutral_pc_ratio(self) -> None:
        """A4 sibling of A3: with zero call volume, pc_ratio is 1.0 (neutral)."""
        engine = _engine()
        # Hand-built snapshot path: spot guard returns pc_ratio 1.0 on bad spot,
```

REPLACE:

```python
    def test_no_calls_gives_absent_pc_ratio(self) -> None:
        """A4 sibling of A3: with zero call volume, pc_ratio is None (D-B2a)."""
        engine = _engine()
        # Hand-built snapshot path: spot guard returns pc_ratio None on bad spot,
```

FIND:

```python
        # A3: undefined P/C (no calls) -> neutral 1.0, never a directional value.
        assert snap["pc_ratio"] == pytest.approx(1.0)
```

REPLACE:

```python
        # D-B2a: undefined P/C (no calls) -> absent, never a directional value.
        assert snap["pc_ratio"] is None
```

FIND:

```python
        assert snap["zero_gamma"] is None
        assert snap["pc_ratio"] == 1.0
```

REPLACE:

```python
        assert snap["zero_gamma"] is None
        assert snap["pc_ratio"] is None
```

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_options_audit_phase1.py -q
```

**Expected: `16 passed`.**

**Commit:** `test(options): move two audit tests onto the absent p/c`

#### S8q2 - red: the three readers meet an absent P/C

In `tests/options/test_pc_ratio_unavailable.py`, two edits.

FIND:

```python
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
```

REPLACE:

```python
from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
from booksmart.telegram.formatters import format_hedging_pressure_0dte
```

FIND:

```python
    neutral = engine._compute_hedging_pressure({**snap, "pc_ratio": 1.0})
    assert absent["score"] == neutral["score"]
```

REPLACE:

```python
    neutral = engine._compute_hedging_pressure({**snap, "pc_ratio": 1.0})
    assert absent["score"] == neutral["score"]


def test_prompt_options_block_reads_na_for_absent_pc_ratio() -> None:
    out = PromptBuilder()._format_context_sections({"options": _snapshot()})
    assert "- P/C Ratio: n/a (" in out


def test_prompt_hedging_block_reads_na_for_absent_pc_trend() -> None:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    hedging = engine._compute_hedging_pressure(_snapshot())
    out = PromptBuilder()._format_context_sections({"hedging_pressure": hedging})
    assert "pc_trend=n/a" in out


def test_hedging_card_reads_na_for_absent_pc_trend() -> None:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    hedging = engine._compute_hedging_pressure(_snapshot())
    card = format_hedging_pressure_0dte({"snapshot": {}, "hedging": hedging}, "GC", NOW)
    assert "| pc n/a" in card.text
```

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_pc_ratio_unavailable.py -q
```

**Expected: `3 failed, 3 passed`**, the three new tests, each raising `TypeError: unsupported format
string passed to NoneType.__format__`: the options-block test at `prompt_builder.py:1794`, the
hedging-block test at `prompt_builder.py:1825`, and the card test at `formatters.py:834` (P91).

**Commit:** `test(options): pin the absent p/c in its text readers`

#### S8q3 - green: format an absent P/C as n/a

Six edits in three files.

In `src/booksmart/ai/prompt_builder.py`, FIND:

```python
            oi_coverage_str = f"{oi_coverage:.0%}" if oi_coverage is not None else "n/a"
            body = (
```

REPLACE:

```python
            oi_coverage_str = f"{oi_coverage:.0%}" if oi_coverage is not None else "n/a"
            pc_ratio = options.get("pc_ratio", 0)
            pc_ratio_str = f"{pc_ratio:.2f}" if pc_ratio is not None else "n/a"
            body = (
```

FIND:

```python
                f"- P/C Ratio: {options.get('pc_ratio', 0):.2f} "
```

REPLACE:

```python
                f"- P/C Ratio: {pc_ratio_str} "
```

FIND:

```python
            hpm = meta.get("hedging_pressure", {})
            body = (
```

REPLACE:

```python
            hpm = meta.get("hedging_pressure", {})
            pc_trend = hp.get("pc_trend_score", 0)
            pc_trend_str = f"{pc_trend:+.4f}" if pc_trend is not None else "n/a"
            body = (
```

FIND:

```python
                f"pc_trend={hp.get('pc_trend_score', 0):+.4f}\n"
```

REPLACE:

```python
                f"pc_trend={pc_trend_str}\n"
```

In `src/booksmart/telegram/formatters.py`, FIND:

```python
) -> TelegramMessage:
    lines = [
        bold(f"{title} - {event.symbol}"),
```

REPLACE:

```python
) -> TelegramMessage:
    pc_str = f"{event.pc_trend_score:+.2f}" if event.pc_trend_score is not None else "n/a"
    lines = [
        bold(f"{title} - {event.symbol}"),
```

FIND:

```python
            f"zg {event.zero_gamma_score:+.2f} | pc {event.pc_trend_score:+.2f}",
```

REPLACE:

```python
            f"zg {event.zero_gamma_score:+.2f} | pc {pc_str}",
```

In `src/booksmart/core/types.py`, FIND:

```python
    zero_gamma_score: float = 0.0
    pc_trend_score: float = 0.0
```

REPLACE:

```python
    zero_gamma_score: float = 0.0
    pc_trend_score: float | None = 0.0
```

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_pc_ratio_unavailable.py tests/options/test_options_audit_phase1.py tests/test_telegram_formatters.py tests/test_prompt_builder_render_fields.py tests/options/test_dealer_flow_engine.py -q
```

**Expected: 0 failed** (`231 passed`, measured in `bs-pcred`).

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options -q
```

**Expected: 0 failed** (`626 passed`, P95).

```powershell
python -m ruff check --no-cache src/booksmart/ai/prompt_builder.py src/booksmart/telegram/formatters.py src/booksmart/core/types.py tests/options/test_pc_ratio_unavailable.py tests/options/test_options_audit_phase1.py
```

**Expected: `All checks passed!`**

**Commit:** `fix(options): format an absent p/c as n/a`

---

### B5 - `SHORT_DATED_OTM` spreads over four severities

Today 19,786 of 19,794 events in 30 days carry one severity (P32). The ladder is absolute USD on
each product's own measured premium distribution (P33), not the rolling baseline, because that
baseline is warm for under a third of short-dated symbol-days (P34, D-B5b). The rolling baseline
stays as the one-tier conviction bump `check_block_trade` already applies (D-B5c).

#### S9 - B5 red: pin four levels on the four boundaries

Create `tests/options/test_short_dated_severity.py`:

```python
"""SHORT_DATED_OTM spreads over four severities on the product's premium scale.

Each arm sits exactly ON a cut point, so a moved threshold fails here rather
than passing on a value that was never near it. premium = price * size * 100.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from booksmart.options.uoa.config import UOAConfig
from booksmart.options.uoa.detector import UOADetector
from booksmart.options.uoa.types import OptionSide, OptionTrade, Severity

NOW = datetime.now(timezone.utc)


def _trade(price: float) -> OptionTrade:
    return OptionTrade(
        timestamp=NOW,
        symbol="OGZ6 C3000",
        underlying="GC",
        strike=3000.0,
        expiry=NOW,
        option_type=OptionSide.CALL,
        price=price,
        size=100,
        exchange="COMEX",
        delta=0.10,
    )


@pytest.mark.parametrize(
    ("price", "expected"),
    [
        (0.40, Severity.LOW),
        (0.50, Severity.MEDIUM),
        (2.50, Severity.HIGH),
        (7.50, Severity.EXTREME),
    ],
)
def test_short_dated_severity_ladder(price: float, expected: Severity) -> None:
    detector = UOADetector(UOAConfig())
    event = detector.check_short_dated_otm(_trade(price))
    assert event is not None
    assert event.severity is expected
```

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_short_dated_severity.py -q
```

**Expected: `3 failed, 1 passed`.** Every failure reads
`assert <Severity.MEDIUM: 'MEDIUM'> is <Severity.LOW: 'LOW'>` and the two other levels, because
today the only cut is the block detector's $100,000 minimum and no trade here reaches it. The
`0.50` arm passes by coincidence and stays green after S10 by design.

**Commit the test alone:** `test(options): pin four short-dated otm severities`

#### S10 - B5 green: three cut points per product, read from the template

**S10a.** In `src/booksmart/options/uoa/config.py`, FIND:

```python
        min_contracts: Minimum trade size for short-dated OTM detection (default 10)
    """
```

REPLACE:

```python
        min_contracts: Minimum trade size for short-dated OTM detection (default 10)
        medium_premium_usd: Premium at or above which severity is MEDIUM
        high_premium_usd: Premium at or above which severity is HIGH
        extreme_premium_usd: Premium at or above which severity is EXTREME
    """
```

**S10b.** In `src/booksmart/options/uoa/config.py`, FIND:

```python
    max_dte: int = 2
    max_delta: float = 0.30
    min_contracts: int = 10
```

REPLACE:

```python
    max_dte: int = 2
    max_delta: float = 0.30
    min_contracts: int = 10
    # GC's own measured 30-day premium distribution (D-B5a). ES and NQ trade far
    # smaller option premiums and override all three in their templates.
    medium_premium_usd: float = 5_000.0
    high_premium_usd: float = 25_000.0
    extreme_premium_usd: float = 75_000.0
```

**S10c.** In `src/booksmart/options/uoa/calibration.py`, FIND:

```python
        kwargs["short_dated"] = ShortDatedThresholds(
            max_dte=int(sd["max_dte"]),
            max_delta=float(sd["max_delta"]),
            min_contracts=int(sd["min_contracts"]),
        )
```

REPLACE:

```python
        defaults = ShortDatedThresholds()
        kwargs["short_dated"] = ShortDatedThresholds(
            max_dte=int(sd["max_dte"]),
            max_delta=float(sd["max_delta"]),
            min_contracts=int(sd["min_contracts"]),
            medium_premium_usd=float(
                sd.get("medium_premium_usd", defaults.medium_premium_usd)
            ),
            high_premium_usd=float(sd.get("high_premium_usd", defaults.high_premium_usd)),
            extreme_premium_usd=float(
                sd.get("extreme_premium_usd", defaults.extreme_premium_usd)
            ),
        )
```

`.get()` rather than `[]` is load-bearing for the deploy ordering: a template carrying the three
new keys loads unchanged on the currently deployed image, which reads only the three it knows, and
the new image loads unchanged against a template that has not been updated yet (D-B5e).

**S10d.** In `src/booksmart/options/uoa/detector.py`, FIND:

```python
        # Short-dated OTM is inherently higher risk
        if trade.premium >= self._config.block.min_premium_usd:
            severity = Severity.HIGH
        else:
            severity = Severity.MEDIUM
```

REPLACE:

```python
        # Four levels on the product's own premium scale, the way VOLUME_SPIKE
        # spreads over four (D-B5a). Absolute USD, not the rolling baseline, which
        # is warm for under a third of short-dated symbol-days (D-B5b).
        if trade.premium >= cfg.extreme_premium_usd:
            severity = Severity.EXTREME
        elif trade.premium >= cfg.high_premium_usd:
            severity = Severity.HIGH
        elif trade.premium >= cfg.medium_premium_usd:
            severity = Severity.MEDIUM
        else:
            severity = Severity.LOW

        # Rolling premium-ADV conviction, the single clamp block trades apply.
        if self._adv_fetcher is not None:
            premium_adv = self._adv_fetcher._rolling_premium_adv(trade.symbol)
            if premium_adv and premium_adv > 0 and trade.premium / premium_adv >= 5:
                severity = _bump_severity(severity)
```

`cfg` is already bound to `self._config.short_dated` at the top of the method
(`detector.py:512`), so no new local is introduced.

**S10e.** ⚠️ **`config/` is a live bind mount: this edit is inside the running containers the
instant the tool returns.** It is safe ahead of the image because `build_uoa_config` reads named
keys and ignores the rest (S10c). In `config/templates/gc-default.yaml`, FIND:

```yaml
  short_dated: { max_dte: 2, max_delta: 0.30, min_contracts: 10 }
```

REPLACE:

```yaml
  short_dated: { max_dte: 2, max_delta: 0.30, min_contracts: 10,
                 medium_premium_usd: 5000, high_premium_usd: 25000,
                 extreme_premium_usd: 75000 }
```

**S10f.** In `config/templates/es-draft.yaml`, FIND:

```yaml
  short_dated: { max_dte: 2, max_delta: 0.30, min_contracts: 10 }
```

REPLACE:

```yaml
  short_dated: { max_dte: 2, max_delta: 0.30, min_contracts: 10,
                 medium_premium_usd: 200, high_premium_usd: 1500,
                 extreme_premium_usd: 7500 }
```

**S10g.** In `config/templates/nq-draft.yaml`, FIND:

```yaml
  short_dated: { max_dte: 2, max_delta: 0.30, min_contracts: 10 }
```

REPLACE:

```yaml
  short_dated: { max_dte: 2, max_delta: 0.30, min_contracts: 10,
                 medium_premium_usd: 150, high_premium_usd: 1800,
                 extreme_premium_usd: 6000 }
```

**S10h.** The GC template and the dataclass defaults are pinned equal by a write-once fixture, so
the fixture moves with them. In `tests/fixtures/golden_config_gc.json`, FIND:

```json
    "short_dated": {
      "max_delta": 0.3,
      "max_dte": 2,
      "min_contracts": 10
    },
```

REPLACE:

```json
    "short_dated": {
      "extreme_premium_usd": 75000.0,
      "high_premium_usd": 25000.0,
      "max_delta": 0.3,
      "max_dte": 2,
      "medium_premium_usd": 5000.0,
      "min_contracts": 10
    },
```

**S10i.** A write-once fixture only moves through an appended authorized move. In
`docs/golden-config-provenance.md`, append a new numbered move in that file's existing shape,
naming: the three keys added to `uoa.short_dated`, the values, that they came from each product's
measured 30-day premium distribution under B5 / D-B5a, and the date. **Append; never rewrite an
existing move.**

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_short_dated_severity.py tests/test_config_golden_snapshot.py -q
```

**Expected: all pass.** If the golden snapshot fails, the fixture and the template disagree: read
the diff it prints and fix the side that is wrong. **Do not regenerate the fixture.**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options -q
```

**Expected: all pass.** This directory is the blast radius of B1 to B5 and runs well inside the
budget.

```powershell
python -m ruff check --no-cache src/booksmart/options/uoa tests/options/test_short_dated_severity.py
```

**Expected: `All checks passed!`**

**Commit:** `fix(options): spread short-dated otm over four severities`

#### S11 - B6 red: pin the delta and the silence before it

B6 is frontend-only (D-B6a). The seam the trader observes is the rendered NET GEX chip, so that is
where both arms assert, and neither reads a hook's internal state.

**S11a.** In `frontend/src/features/options/OptionsPage.test.tsx`, FIND:

```tsx
    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.getByText('+250.0k')).toBeInTheDocument(); // NET GEX = total_gex_weighted seed
    expect(strip.getByText('2646.0')).toBeInTheDocument(); // ZERO-Γ seed
    expect(strip.getByText('0.87')).toBeInTheDocument(); // P/C seed
    expect(strip.getByText('45s')).toBeInTheDocument(); // SNAP AGE from the seed ts, not "—"
  });
```

REPLACE:

```tsx
    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.getByText('+250.0k')).toBeInTheDocument(); // NET GEX = total_gex_weighted seed
    expect(strip.getByText('2646.0')).toBeInTheDocument(); // ZERO-Γ seed
    expect(strip.getByText('0.87')).toBeInTheDocument(); // P/C seed
    expect(strip.getByText('45s')).toBeInTheDocument(); // SNAP AGE from the seed ts, not "—"
  });

  // Two persisted snapshots, newest last, honouring `limit` the way the backend does: a
  // request for 1 returns the newest row alone, so the delta cannot be computed from it.
  function snapshotPairReply(prevTs: number, newestTs: number) {
    const rows = [
      { ts: prevTs, spot_price: 2647, total_gex_weighted: 120_000, zero_gamma: 2645, pc_ratio: 0.9, spot_source: 'future', provider: 'rithmic' },
      { ts: newestTs, spot_price: 2648.5, total_gex_weighted: 250_000, zero_gamma: 2646, pc_ratio: 0.87, spot_source: 'future', provider: 'rithmic' },
    ];
    return (p: Record<string, unknown> | undefined) => ({ rows: rows.slice(-Number(p?.limit ?? 1)) });
  }

  it('NET GEX carries the delta from the previous snapshot (B6)', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('options_snapshots', snapshotPairReply(nowS() - 345, nowS() - 45));
    const { container } = renderShell(<OptionsPage />, { ds, product });
    await flush();

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.getByText('Δ +130.0k')).toBeInTheDocument(); // 250_000 − 120_000
  });

  it('no delta renders until a second snapshot exists (B6)', async () => {
    const ds = createFakeDataSource();
    ds.setHistoryReply('options_snapshots', snapshotReply(nowS() - 45));
    const { container } = renderShell(<OptionsPage />, { ds, product });
    await flush();

    const strip = within(container.querySelector('.strip') as HTMLElement);
    expect(strip.queryByText(/^Δ/)).toBeNull();
  });
```

⚠️ **The helper is a function declaration inside the `describe` callback, so it hoists and may sit
after the test that does not use it.** Do not move the existing tests to accommodate it.

⚠️ **The second arm passes today, vacuously, because nothing renders a delta at all.** That is
expected and it is not a reason to drop it: it is the only guard on D-B6c, it becomes load-bearing
the moment S12 lands, and S17 carries the mutant that proves it (`netGexPrev` falling back to the
newest row makes it render `Δ +0` and the arm fails).

⚠️ **Why the reply is a function of `params` and not the fixed object the file's other tests use.**
`setHistoryReply` accepts either (`frontend/src/test/shellHarness.tsx:12`, `:56-66`), and a fixed
object would hand back both rows however many the hook asked for, so the test would pass with the
limit left at 1 and the delta would never appear against the real backend. The function is what
makes S12's limit change load-bearing (P46).

**Verify:**

```powershell
cd frontend; npx vitest run src/features/options/OptionsPage.test.tsx
```

**Expected: `Tests  1 failed | 5 passed (6)`.** The failure is
`TestingLibraryElementError: Unable to find an element with the text: Δ +130.0k` in
`NET GEX carries the delta from the previous snapshot (B6)`. If instead **2** fail, the second arm
is failing for an unrelated reason: read it before going on, because that arm is supposed to be
green both before and after.

**Commit:** `test(options): pin the net gex delta on the summary strip`

#### S12 - B6 green: read two snapshots and subtract

**S12a.** In `frontend/src/features/options/useOptionsHistory.ts`, the module docstring still says
one row. FIND:

```ts
 *  - `useOptionsSource`    → `options_snapshots` (limit 1): Health SOURCE/PROVIDER =
 *    the newest row's `spot_source` + `provider` ("—" when none — the live event has
 *    no spot_source field).
```

REPLACE:

```ts
 *  - `useOptionsSource`    → `options_snapshots` (limit 2): Health SOURCE/PROVIDER =
 *    the newest row's `spot_source` + `provider` ("—" when none — the live event has
 *    no spot_source field). The second row is the NET GEX delta's base (B6/D-B6b); it
 *    is the only reason the limit is 2 rather than 1.
```

**S12b.** In `frontend/src/features/options/useOptionsHistory.ts`, FIND:

```ts
export interface OptionsSource {
  spotSource: string | null;
  provider: string | null;
  /** Summary-strip / Health seeds for a closed-market cold start (no live ladder). */
  spot: number | null;
  netGex: number | null;
  zeroGamma: number | null;
  pcRatio: number | null;
  ts: number | null;
  status: HydrateStatus;
}

const EMPTY_OPTIONS_SOURCE: Omit<OptionsSource, 'status'> = {
  spotSource: null,
  provider: null,
  spot: null,
  netGex: null,
  zeroGamma: null,
  pcRatio: null,
  ts: null,
};
```

REPLACE:

```ts
export interface OptionsSource {
  spotSource: string | null;
  provider: string | null;
  /** Summary-strip / Health seeds for a closed-market cold start (no live ladder). */
  spot: number | null;
  netGex: number | null;
  zeroGamma: number | null;
  pcRatio: number | null;
  ts: number | null;
  /** Second-newest snapshot: the NET GEX delta's base and its tooltip time (B6). Both
   *  null until a second row exists, which is what keeps the delta unrendered. */
  netGexPrev: number | null;
  prevTs: number | null;
  status: HydrateStatus;
}

const EMPTY_OPTIONS_SOURCE: Omit<OptionsSource, 'status'> = {
  spotSource: null,
  provider: null,
  spot: null,
  netGex: null,
  zeroGamma: null,
  pcRatio: null,
  ts: null,
  netGexPrev: null,
  prevTs: null,
};
```

**S12c.** In `frontend/src/features/options/useOptionsHistory.ts`, FIND:

```ts
        const raw = await fetchRows(ds, product, 'options_snapshots', 1);
        if (aborted) return;
        const rows = normalizeHistoryRows(raw, 'ts'); // wire cursor = ts (DB fetched_at)
        const newest = rows.length > 0 ? rows[rows.length - 1] : null; // ascending
        setState({
          spotSource: newest ? str(newest.spot_source) : null,
          provider: newest ? str(newest.provider) : null,
          spot: newest ? finiteNumber(newest.spot_price) : null,
          netGex: newest ? finiteNumber(newest.total_gex_weighted) : null,
          zeroGamma: newest ? finiteNumber(newest.zero_gamma) : null,
          pcRatio: newest ? finiteNumber(newest.pc_ratio) : null,
          ts: newest ? finiteNumber(newest.ts) : null,
          status: 'done',
        });
```

REPLACE:

```ts
        const raw = await fetchRows(ds, product, 'options_snapshots', 2);
        if (aborted) return;
        const rows = normalizeHistoryRows(raw, 'ts'); // wire cursor = ts (DB fetched_at)
        const newest = rows.length > 0 ? rows[rows.length - 1] : null; // ascending
        const prev = rows.length > 1 ? rows[rows.length - 2] : null;
        setState({
          spotSource: newest ? str(newest.spot_source) : null,
          provider: newest ? str(newest.provider) : null,
          spot: newest ? finiteNumber(newest.spot_price) : null,
          netGex: newest ? finiteNumber(newest.total_gex_weighted) : null,
          zeroGamma: newest ? finiteNumber(newest.zero_gamma) : null,
          pcRatio: newest ? finiteNumber(newest.pc_ratio) : null,
          ts: newest ? finiteNumber(newest.ts) : null,
          netGexPrev: prev ? finiteNumber(prev.total_gex_weighted) : null,
          prevTs: prev ? finiteNumber(prev.ts) : null,
          status: 'done',
        });
```

**S12d.** In `frontend/src/features/options/OptionsPage.tsx`, FIND:

```tsx
  const headerBucket = live.ladder.buckets?.all;
  const netGex = headerBucket ? fmtDeltaCompact(headerBucket.net_gex) : fmtDeltaCompact(source.netGex);
```

REPLACE:

```tsx
  const headerBucket = live.ladder.buckets?.all;
  const netGexValue = headerBucket ? headerBucket.net_gex : source.netGex;
  const netGex = fmtDeltaCompact(netGexValue);
  // D-B6b: the delta is what is PRINTED minus the second-newest persisted snapshot, so the
  // two numbers in the chip always belong to each other.
  const netGexDelta =
    netGexValue !== null && source.netGexPrev !== null ? netGexValue - source.netGexPrev : null;
```

**S12e.** In `frontend/src/features/options/OptionsPage.tsx`, FIND:

```tsx
          <Chip k="NET GEX" goto="m-gex">
            {netGex}
          </Chip>
```

REPLACE:

```tsx
          <Chip k="NET GEX" goto="m-gex">
            {netGex}
            {netGexDelta === null ? null : (
              <span className="muted" title={`since ${fmtTs(source.prevTs)}`}>
                {` Δ ${fmtDeltaCompact(netGexDelta)}`}
              </span>
            )}
          </Chip>
```

⚠️ **The single template-literal child is deliberate.** Writing it as `{' '}Δ {value}` splits the
span into three JSX children whose whitespace the formatter is free to move, and the test matches
on the span's normalised text.

**S12f.** In `frontend/src/features/options/OptionsPage.tsx`, FIND:

```tsx
import { fmtDeltaCompact, fmtPrice } from '../../products/format';
```

REPLACE:

```tsx
import { fmtDeltaCompact, fmtPrice, fmtTs } from '../../products/format';
```

⚠️ **Do not add a CSS rule.** `.muted` is global, at `frontend/src/theme/base.css:33` (P47).
⚠️ **Do not add an `M` bucket to `fmtDeltaCompact`.** It is shared by every chip and table on the
dashboard; the rendered form is `+1200.0k  Δ +180.0k` and D-B6a in `## Read this first` says so.

**Verify:**

```powershell
cd frontend; npx vitest run src/features/options/OptionsPage.test.tsx src/features/options/optionsHistory.test.tsx
```

**Expected: all pass**, 6 in `OptionsPage.test.tsx`. The four pre-existing strip tests still pass
because each seeds one snapshot row, so no delta renders in any of them and the chip's text is
unchanged.

```powershell
cd frontend; npx vitest run src/features/options/OptionsModules.test.tsx src/features/options/optionsLogic.test.ts src/types/guards.test.ts
```

**Expected: all pass.** `HealthModule` takes the whole `OptionsSource`, so this is the check that
two added fields broke none of its fixtures.

**Commit:** `feat(options): show the net gex delta since the last snapshot`

#### S13 - B7 red: pin what a flagged frame must and must not do

⚠️ **Read `## Risks and escalation` before starting this step.** B7 is the only deliverable that
leaves Python and the frontend, and the C# half cannot be compiled or tested on this host.

⚠️ **B7 is not GC-only, and the rest of this plan reads as though it were.** Added by review
finding K11. Each product process taps the shared `rithmic.options.trade.>` wildcard, so
`public.options_trades` carries all three: over the seven days to the Friday close, ES wrote
363,379 rows across 5,082 symbols and NQ 23,605 across 1,152, against GC's 15,297 (P65, P66).
Those are CME option roots on the Rithmic tap, not the CBOE chains that drive ES and NQ options
analytics, so S13 and S14 stop ES and NQ snapshot rows too. The consequence is tape-only, because
nothing reads that table (P13), but ES is 90% of the rows the change touches.

Three claims, and the third is the one that stops an over-eager fix:

1. a flagged frame is not delivered as a print (no callback, no stored row);
2. it moves `last` and does not move session volume;
3. it still clears the first-quote gate.

**S13a.** In `tests/options/test_rithmic_feed.py`, the pack helper is fixed at 25 slots and key 26
would raise `IndexError`. FIND:

```python
    arr = [None] * 25
    for key, value in fields.items():
        arr[key] = value
    return msgpack.packb(arr, use_bin_type=True)
```

REPLACE:

```python
    arr = [None] * max(25, max(fields) + 1)
    for key, value in fields.items():
        arr[key] = value
    return msgpack.packb(arr, use_bin_type=True)
```

⚠️ **This is an arrange edit to a helper, not a behaviour change.** Every existing call passes keys
below 25 and still gets a 25-element array, which is what keeps the three existing handler tests
proving that a tick shorter than the flag still decodes.

**S13b.** In `tests/options/test_rithmic_feed.py`, FIND:

```python
    @pytest.mark.asyncio
    async def test_trade_sets_last_price(self):
        """The rebuilt quote carries the trade price as last."""
        feed = self._make_feed()
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 13.25, 6: 5, 8: 5}))
        )
        assert feed._quotes["OGQ6 C2650"].last == 13.25
```

REPLACE:

```python
    @pytest.mark.asyncio
    async def test_trade_sets_last_price(self):
        """The rebuilt quote carries the trade price as last."""
        feed = self._make_feed()
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 13.25, 6: 5, 8: 5}))
        )
        assert feed._quotes["OGQ6 C2650"].last == 13.25

    @pytest.mark.asyncio
    async def test_snapshot_frame_is_not_delivered_as_a_print(self):
        """A vendor snapshot restates a trade that already happened (B7/D-B7b)."""
        captured = []
        feed = self._make_feed()
        feed.set_trade_callback(lambda t: captured.append(t) or _noop())
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 30, 8: 500, 26: True}))
        )
        assert captured == []
        assert feed.snapshot_frames_skipped == 1

    @pytest.mark.asyncio
    async def test_snapshot_frame_moves_last_and_not_volume(self):
        """The price is real information; the size and the session volume are not."""
        feed = self._make_feed()
        feed._connected = True  # arrange: fetch_chain returns None when disconnected
        feed._streaming = True  # arrange: and subscribes, then sleeps, when not streaming
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 100, 8: 0}))
        )
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.9, 6: 30, 8: 0, 26: True}))
        )
        chain = await feed.fetch_chain("GC")
        quote = next(q for q in chain.quotes if q.symbol == "OGQ6 C2650")
        assert quote.volume == 100
        assert quote.last == 12.9

    @pytest.mark.asyncio
    async def test_snapshot_frame_still_clears_the_first_quote_gate(self):
        """D-B7c: a snapshot IS the last known price, so it must not leave a symbol dark."""
        feed = self._make_feed()
        feed._awaiting_first_quote = True  # arrange: the state a resubscribe leaves
        published = []
        feed.set_status_callback(lambda ok, reason: published.append(ok))
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 30, 8: 500, 26: True}))
        )
        assert published != []
```

⚠️ **The third test passes today and must still pass after S14.** It is the guard against the
shortcut fix, which is to return early on the flag before the gate block; nothing else catches
that, and S17 carries its mutant.

⚠️ **The third test reads the quote back through `fetch_chain`, and that is deliberate.** Review
finding K9. It carried `assert feed._quotes["OGQ6 C2650"].volume == 100` plus a `# hygiene:` pragma,
on the stated reason that a single cached quote has no public accessor. That reason was wrong:
`fetch_chain` returns the snapshot built from exactly those cached quotes and guards on two instance
flags and nothing else (P70), so the two assignments above are an ARRANGE, which is permitted, and
the claim is asserted at the seam the engine reads. **Do not "simplify" it back to `feed._quotes`**:
that is an assert on private state, `scripts/test_hygiene.py` refuses it on an added line, and a
pragma bought to quiet the gate buys a test that breaks when the cache is restructured.

⚠️ **Both arrange lines are load-bearing and neither is cosmetic.** Without `_connected`,
`fetch_chain` returns `None` and the test dies on `NoneType has no attribute quotes`; without
`_streaming` it calls `subscribe_chain` and then sleeps 0.5 s, which is a real wall-clock wait in a
test declared small. The three tests that were already in this class keep their `_quotes` asserts,
because the gate scores added lines only and rewriting them is not this package's work.

**S13c.** In `src/booksmart/feeds/nats_feed.py`, the key table has to name the flag before the
helper below can use the symbol. FIND:

```python
_K_MBP_UPDATE_TYPE = 23
```

REPLACE:

```python
_K_MBP_UPDATE_TYPE = 23
# 24 (open interest) and 25 (connection generation) are read by other modules; 26 is
# the vendor snapshot flag, appended as the highest key so a shorter tick decodes.
_K_IS_SNAPSHOT = 26
```

⚠️ **This line was S14c until review finding K1, and the order is the whole point.** S13e imports
`_K_IS_SNAPSHOT`, so with the constant still in the next commit the verify below is a collection
error (`ImportError: cannot import name '_K_IS_SNAPSHOT' from 'booksmart.feeds.nats_feed'`) and
not the failure this step claims. The conventions above tell you to STOP on a different failure,
which would cost the deliverable. Measured both ways in a scratch copy of `412d7e88` on
2026-09-20 (P52, P53).

⚠️ **One source line in a red commit is deliberate and red-before-green survives it.** A
module-level integer that nothing reads changes no behaviour, so the red commit still contains
only tests plus an inert constant, and the green commit still contains every branch that turns
the tests green.

**S13d.** In `tests/test_recorder_options_parse_gate.py`, FIND:

```python
def _option_trade_tick(symbol: str, exchange: str = "COMEX") -> bytes:
    tick = [0] * 25
    tick[_K_TYPE] = _TICK_TRADE
    tick[_K_SYMBOL] = symbol
    tick[_K_EXCHANGE] = exchange
    tick[_K_TRADE_PRICE] = 5.0
    tick[_K_TRADE_SIZE] = 10
    return msgpack.packb(tick, use_bin_type=True)
```

REPLACE:

```python
def _option_trade_tick(symbol: str, exchange: str = "COMEX") -> bytes:
    tick = [0] * 25
    tick[_K_TYPE] = _TICK_TRADE
    tick[_K_SYMBOL] = symbol
    tick[_K_EXCHANGE] = exchange
    tick[_K_TRADE_PRICE] = 5.0
    tick[_K_TRADE_SIZE] = 10
    return msgpack.packb(tick, use_bin_type=True)


def _option_snapshot_tick(symbol: str, exchange: str = "COMEX") -> bytes:
    """The same frame with the vendor's snapshot flag set (key 26)."""
    tick = [0] * 27
    tick[_K_TYPE] = _TICK_TRADE
    tick[_K_SYMBOL] = symbol
    tick[_K_EXCHANGE] = exchange
    tick[_K_TRADE_PRICE] = 5.0
    tick[_K_TRADE_SIZE] = 10
    tick[_K_IS_SNAPSHOT] = True
    return msgpack.packb(tick, use_bin_type=True)
```

**S13e.** In `tests/test_recorder_options_parse_gate.py`, the new helper needs the key. FIND:

```python
from booksmart.feeds.nats_feed import (
    _K_EXCHANGE,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    _K_TYPE,
    _TICK_TRADE,
)
```

REPLACE:

```python
from booksmart.feeds.nats_feed import (
    _K_EXCHANGE,
    _K_IS_SNAPSHOT,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    _K_TYPE,
    _TICK_TRADE,
)
```

**S13f.** In `tests/test_recorder_options_parse_gate.py`, FIND:

```python
    rows = [r for r in rec._batch_writer.rows if r[0] == "options_trades"]
    assert len(rows) == 1
    assert rows[0][1]["underlying"] == "ES"
    assert rows[0][1]["symbol"] == "ESH6 C5000"
```

REPLACE:

```python
    rows = [r for r in rec._batch_writer.rows if r[0] == "options_trades"]
    assert len(rows) == 1
    assert rows[0][1]["underlying"] == "ES"
    assert rows[0][1]["symbol"] == "ESH6 C5000"


async def test_a_snapshot_frame_is_not_stored_as_a_print():
    """B7: the burst of 2026-09-18 19:04Z was these frames reaching this writer."""
    writer = _FakeWriter()
    rec = CaptureRecorder(writer, "nats://test:4222", options_underlying="GC")
    await rec._on_option_trade_message(
        _Msg("rithmic.options.trade.OGQ6_C2650.COMEX", _option_snapshot_tick("OGQ6 C2650"))
    )
    assert [r for r in writer.rows if r[0] == "options_trades"] == []
    assert rec.snapshot_rows_skipped == 1
```

⚠️ **The writer is constructed in the test rather than read back off the recorder**, so this test
reads no private attribute at all. Do not "simplify" it to `_recorder()` plus `rec._batch_writer`;
that is the line the hygiene gate refuses.

⚠️ **The three existing tests in that file keep the 25-slot helper**, which is the arm proving a
tick that predates the flag still writes its row. That property is why D-B7e can claim the change
is inert when the vendor never sets the field, so do not migrate them to the new helper.

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py -q
```

**Expected: `2 failed, 81 passed`**, both failures new. Measured on 2026-09-20 in a scratch copy of
`412d7e88` with S13a and S13b applied, each search block matching exactly once (P71):

```
>       assert captured == []
E       AssertionError: assert [OptionTrade(...ltiplier=100)] == []
E         Left contains one more item: OptionTrade(timestamp=..., symbol='OGQ6 C26..., source_trade_id='OGQ6 C2650:0:0', contract_multiplier=100)
tests\options\test_rithmic_feed.py:773: AssertionError
>       assert quote.volume == 100
E       AssertionError: assert 130 == 100
E        +  where 130 = OptionQuote(symbol='OGQ6 C2650', ..., last=12.9, ...).volume
tests\options\test_rithmic_feed.py:790: AssertionError
2 failed, 81 passed in 1.30s
```

130 is 100 plus the snapshot's own size of 30, which is the double count B7 exists to stop.
`test_snapshot_frame_still_clears_the_first_quote_gate` passes, and so does everything that was
already there. If the first failure is instead
`AttributeError: 'NatsOptionsFeed' object has no attribute 'snapshot_frames_skipped'`, the callback
assertion above it has been dropped: put it back, because the counter is the weaker claim.

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/test_recorder_options_parse_gate.py -q
```

**Expected: `1 failed, 3 passed`.** Measured on 2026-09-20 in a scratch copy of `412d7e88` with
S13c to S13f applied in that order, each search block matching exactly once:

```
>       assert [r for r in writer.rows if r[0] == "options_trades"] == []
E       AssertionError: assert [('options_tr...C2650', ...})] == []
E         Left contains one more item: ('options_trades', {'aggressor': 0, 'exchange': 'COMEX', 'price': 5.0, 'symbol': 'OGQ6 C2650', ...})
tests\test_recorder_options_parse_gate.py:120: AssertionError
FAILED tests/test_recorder_options_parse_gate.py::test_a_snapshot_frame_is_not_stored_as_a_print
1 failed, 3 passed in 2.23s
```

⚠️ **If you instead see `ImportError: cannot import name '_K_IS_SNAPSHOT'` and `1 error`, S13c was
skipped.** Apply it and re-run; do not carry on into S14.

**Commit:** `test(options): pin snapshot frames as not prints`

#### S14 - B7 green: carry the flag, then act on it

The order matters: the bridge writes the field, the options feed's own key table names it, then the
two consumers branch on it. Nothing between those points changes behaviour on its own.
`src/booksmart/feeds/nats_feed.py`'s key table already names it, because S13c put it there so the
red step's import resolves (K1).

**S14a.** In `services/rithmic-bridge/src/Models/NormalizedTick.cs`, FIND:

```csharp
    [Key(25)]
    public uint ConnectionGeneration { get; set; }
}
```

REPLACE:

```csharp
    [Key(25)]
    public uint ConnectionGeneration { get; set; }

    /// <summary>
    /// True when the vendor marked this frame a subscription snapshot: a restatement
    /// of the last trade that already happened, not a new print. Appended as the
    /// highest key for the reason given on ConnectionGeneration above.
    /// </summary>
    [Key(26)]
    public bool IsSnapshot { get; set; }
}
```

**S14b.** In `services/rithmic-bridge/src/Rithmic/MessageRouter.cs`, FIND:

```csharp
                Aggressor = trade.HasAggressor
                    ? (byte)(trade.Aggressor == LastTrade.Types.TransactionType.Buy ? 1 : 2)
                    : (byte)0,
                TradeVolume = trade.HasVolume ? (ulong)trade.Volume : 0,
            };
```

REPLACE:

```csharp
                Aggressor = trade.HasAggressor
                    ? (byte)(trade.Aggressor == LastTrade.Types.TransactionType.Buy ? 1 : 2)
                    : (byte)0,
                TradeVolume = trade.HasVolume ? (ulong)trade.Volume : 0,
                IsSnapshot = trade.HasIsSnapshot && trade.IsSnapshot,
            };
```

⚠️ **`HasIsSnapshot` is the generated presence check for `optional bool is_snapshot = 110121;`
(`services/rithmic-bridge/src/Proto/last_trade.proto:30`), and the `Has` form is already how this
same object reads `Ssboe`, `Aggressor` and `Volume` two lines up.** An absent field therefore
serialises as `false`, which is D-B7e's whole safety argument.

⚠️ **Do not add an xUnit test for this and do not run any `dotnet` command.** `_publisher` is a
concrete `NatsPublisher?` (`MessageRouter.cs:19`) with no interface in front of it, so the
published tick cannot be observed from a test without refactoring the bridge; the existing trade
tests assert only that routing does not throw (P48). There is no .NET SDK on this host and the
container build is a dispatching-session command, far past the 30 s budget.

⚠️ **This edit ships only on a bridge image rebuild.** Until then every tick carries 26 elements
only after the rebuild, and a 25-element tick decodes to `False` on the Python side, so the two
halves may be deployed in either order.

**S14c.** In `src/booksmart/options/feeds/nats_options_feed.py`, FIND:

```python
_K_OPEN_INTEREST = 24
```

REPLACE:

```python
_K_OPEN_INTEREST = 24
_K_IS_SNAPSHOT = 26
```

⚠️ **Two key tables is the shape this repo already has**, and the recorder imports from
`nats_feed` while the options feed keeps its own list. Do not consolidate them here; that is a
refactor of a module B7 otherwise does not touch.

**S14d.** In `src/booksmart/options/feeds/nats_options_feed.py`, FIND:

```python
        self._update_queue: asyncio.Queue[OptionsChainSnapshot] = asyncio.Queue(maxsize=100)
        self._queue_overflow_drops = 0
```

REPLACE:

```python
        self._update_queue: asyncio.Queue[OptionsChainSnapshot] = asyncio.Queue(maxsize=100)
        self._queue_overflow_drops = 0
        self._snapshot_frames_skipped = 0
```

**S14e.** In `src/booksmart/options/feeds/nats_options_feed.py`, FIND:

```python
            # Rebuild the cached quote preserving bid/ask, updating last/volume.
            # Rithmic key 8 is cumulative session volume when present; otherwise
            # accumulate locally from trade sizes.
            prior = self._quotes.get(symbol)
            volume = trade_volume if trade_volume > 0 else ((prior.volume if prior else 0) + size)
```

REPLACE:

```python
            # Rebuild the cached quote preserving bid/ask, updating last/volume.
            # Rithmic key 8 is cumulative session volume when present; otherwise
            # accumulate locally from trade sizes.
            prior = self._quotes.get(symbol)
            is_snapshot = bool(g(_K_IS_SNAPSHOT, False))
            if is_snapshot:
                # A subscription snapshot restates a trade that already happened, so it
                # moves last and nothing else (D-B7b).
                volume = prior.volume if prior else 0
            else:
                volume = trade_volume if trade_volume > 0 else ((prior.volume if prior else 0) + size)
```

⚠️ **`volume` is the field B3's 0DTE basis reads**, so this branch is the one that decides whether
a resubscribe inflates the number the trader is shown. Do not fold it into the expression.

**S14f.** In `src/booksmart/options/feeds/nats_options_feed.py`, FIND:

```python
        except Exception as e:
            logger.debug("Failed to handle option trade: %s", e)
            return

        trade = self._build_option_trade(msg)
```

REPLACE:

```python
        except Exception as e:
            logger.debug("Failed to handle option trade: %s", e)
            return

        if is_snapshot:
            self._snapshot_frames_skipped += 1
            if self._snapshot_frames_skipped in (1, 100) or (
                self._snapshot_frames_skipped % 1000 == 0
            ):
                logger.info(
                    "Skipped option snapshot frame for %s (%d this process)",
                    symbol,
                    self._snapshot_frames_skipped,
                )
            return

        trade = self._build_option_trade(msg)
```

⚠️ **The `return` inside the `except` above is what makes `is_snapshot` safe to read here**: the
only way to reach this line is for the whole `try` body to have completed, so the name is always
bound. Do not move this block inside the `try`, where it would be skipped on the exception path
and would also defeat the gate-clearing test.

⚠️ **The log is rate-limited on purpose.** One burst measured 569 rows in a single minute (P4); a
line per frame is what turns a fix into an incident of its own.

**S14g.** In `src/booksmart/options/feeds/nats_options_feed.py`, FIND:

```python
    @property
    def queue_overflow_drops(self) -> int:
        """Number of snapshots dropped due to queue overflow."""
        return self._queue_overflow_drops
```

REPLACE:

```python
    @property
    def queue_overflow_drops(self) -> int:
        """Number of snapshots dropped due to queue overflow."""
        return self._queue_overflow_drops

    @property
    def snapshot_frames_skipped(self) -> int:
        """Vendor snapshot frames seen and not counted as prints (B7)."""
        return self._snapshot_frames_skipped
```

**S14h.** In `src/booksmart/recorder/capture.py`, FIND:

```python
    _K_EXCHANGE,
    _K_MBP_ASK_PRICES,
```

REPLACE:

```python
    _K_EXCHANGE,
    _K_IS_SNAPSHOT,
    _K_MBP_ASK_PRICES,
```

⚠️ **That position is the sorted one and it is not where you would paste by eye.** The block is
`from ..feeds.nats_feed import (` at `capture.py:15`, sorted, and ruff's `I001` fails the
pre-commit hook on it. `_K_IS_SNAPSHOT` sorts after `_K_EXCHANGE` and before `_K_MBP_ASK_PRICES`.

**S14i.** In `src/booksmart/recorder/capture.py`, FIND:

```python
        if self._parse_symbol(symbol) is None:
            return None
        underlying = self._options_underlying
```

REPLACE:

```python
        if self._parse_symbol(symbol) is None:
            return None
        # B7: a vendor snapshot restates a print that was already stored; storing it
        # again writes a duplicate trade at a whole-second timestamp.
        if bool(g(_K_IS_SNAPSHOT, False)):
            self.snapshot_rows_skipped += 1
            return None
        underlying = self._options_underlying
```

⚠️ **The guard sits AFTER the parse gate deliberately.** The recorder taps a shared wildcard and
sees every product's prints, so counting before the gate would count other products' snapshots and
the number would not answer the question it exists to answer.

**S14j.** In `src/booksmart/recorder/capture.py`, FIND:

```python
        self.started_at: datetime | None = None
        self.decode_errors = 0
```

REPLACE:

```python
        self.started_at: datetime | None = None
        self.decode_errors = 0
        self.snapshot_rows_skipped = 0
```

⚠️ **Public, like `decode_errors` beside it.** The test asserts it and there is no accessor layer
on this class; an underscore here would put the test on the wrong side of the hygiene gate.

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_rithmic_feed.py tests/test_recorder_options_parse_gate.py -q
```

**Expected: `87 passed`.** Measured on 2026-09-20 with S13a to S13f and S14c to S14j applied to a
scratch copy of `412d7e88`: `87 passed in 1.55s` (P72). The C# half is not on that path, so this
command is green before the bridge is rebuilt; what it proves is the Python side of the flag.

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/test_recorder.py tests/test_recorder_contract_scope.py tests/options/test_uoa_live_path.py -q
```

**Expected: `71 passed`**, measured the same way (P72). Those three are the blast radius of the row
builder and the trade handler.

```powershell
python -m ruff check --no-cache src/booksmart/recorder/capture.py src/booksmart/feeds/nats_feed.py src/booksmart/options/feeds/nats_options_feed.py tests/test_recorder_options_parse_gate.py tests/options/test_rithmic_feed.py
```

**Expected: `All checks passed!`**

**Commit:** `fix(options): stop storing vendor snapshots as option prints`

#### S15 - B8 red: pin the undefined ratio and the numbers that must divide

Eight arms, six of them red. Six assert on every seam a null has to survive - each of the three
detector sites that computes the ratio, the serialized wire payload, and the history row read back
out of Postgres - and two are controls that must be green on both sides of S16. A ninth arm sits in
the frontend suite, on the rendered row, which is the seam the trader actually observes.

**S15a.** Create `tests/options/test_uoa_ratio_undefined.py`:

```python
"""B8: a volume/OI ratio with no open interest is absent, not 0.0.

Open interest is 0 on every ES and NQ UOA event and on a third of GC's, where
volume / 0 is undefined and the row renders it as (0.0x). The row also shows one
print's size beside a ratio that divides the whole session's volume, so its three
numbers do not divide. Both are pinned here, on each of the three signal types
that compute the ratio.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.core.models import UOAEventModel
from booksmart.options.uoa import OptionSide, OptionTrade, UOADetector, UOAEvent, UOASignalType
from booksmart.websocket.history_api import normalize_uoa_history
from booksmart.websocket.serializers import serialize_uoa_event

_TS = datetime(2026, 7, 29, 13, 30, tzinfo=timezone.utc)


def _print(seq: int, size: int, price: float, days: int, delta: float) -> OptionTrade:
    return OptionTrade(
        timestamp=_TS,
        symbol="OGJ6C2800",
        underlying="GC",
        strike=2800.0,
        expiry=_TS + timedelta(days=days),
        option_type=OptionSide.CALL,
        price=price,
        size=size,
        exchange="COMEX",
        delta=delta,
        bid=price - 0.1,
        ask=price + 0.1,
        source_trade_id=f"OGJ6C2800:1785327430:{seq}",
    )


def _block_print(seq: int) -> OptionTrade:
    """One print that trips BLOCK_TRADE and nothing else.

    750,000 of premium (150.00 x 50 x 100) clears the block floor, the expiry is
    a year out so short-dated OTM cannot fire, and no ADV is seeded so the volume
    spike stays silent unless a test asks for one.
    """
    return _print(seq, size=50, price=150.0, days=365, delta=0.45)


def _short_dated_print(seq: int) -> OptionTrade:
    """Tomorrow's expiry, well out of the money, too small to be a block."""
    return _print(seq, size=30, price=0.60, days=1, delta=0.10)


def _one_event(detector: UOADetector, seq: int) -> UOAEvent:
    events = detector.process_trade(_block_print(seq))
    assert [e.signal_type for e in events] == [UOASignalType.BLOCK_TRADE]
    return events[0]


def test_a_zero_oi_event_reports_no_ratio():
    """Undefined is not zero, and the page already has an em dash for undefined."""
    event = _one_event(UOADetector(), seq=1)
    assert event.open_interest == 0
    assert event.volume_oi_ratio is None


def test_a_zero_oi_event_carries_the_volume_the_ratio_divides():
    """The row shows this print's size; the ratio divides the session's volume."""
    detector = UOADetector()
    _one_event(detector, seq=1)
    event = _one_event(detector, seq=2)
    assert event.volume == 50
    assert event.session_volume == 100


def test_a_volume_spike_with_no_open_interest_reports_no_ratio():
    """Site two of three, and the one signal where volume already IS the session's."""
    detector = UOADetector()
    detector.set_adv("OGJ6C2800", 10.0)
    events = detector.process_trade(_block_print(seq=1))
    spike = next(e for e in events if e.signal_type is UOASignalType.VOLUME_SPIKE)
    assert spike.volume_oi_ratio is None
    assert spike.volume == 50
    assert spike.session_volume == 50


def test_a_short_dated_otm_with_no_open_interest_reports_no_ratio():
    """Site three of three; the print is 30 and the session behind it is 60."""
    detector = UOADetector()
    for seq in (1, 2):
        detector.process_trade(_short_dated_print(seq))
    event = detector.check_short_dated_otm(_short_dated_print(3))
    assert event is not None
    assert event.signal_type is UOASignalType.SHORT_DATED_OTM
    assert event.volume_oi_ratio is None
    assert event.volume == 30
    assert event.session_volume == 60


def test_the_wire_sends_null_rather_than_rounding_it():
    """round(None, 2) raises, so the serializer has to branch rather than coerce."""
    detector = UOADetector()
    _one_event(detector, seq=1)
    wire = serialize_uoa_event(_one_event(detector, seq=2))
    assert wire["volume_oi_ratio"] is None
    assert wire["volume"] == 50
    assert wire["session_volume"] == 100


def test_open_interest_is_still_divided_when_there_is_some():
    """The control: 100 of session volume over 10 of OI is 10, not 5 and not a dash."""
    detector = UOADetector()
    detector.update_open_interest({"OGJ6C2800": 10})
    _one_event(detector, seq=1)
    event = _one_event(detector, seq=2)
    assert event.open_interest == 10
    assert event.volume_oi_ratio == 10.0
    assert serialize_uoa_event(event)["volume_oi_ratio"] == 10.0


def _legacy_row(open_interest: int, ratio: float) -> UOAEventModel:
    return UOAEventModel(
        ts=_TS,
        symbol="OGJ6C2800",
        underlying="GC",
        strike=2800.0,
        expiry=_TS,
        option_type="CALL",
        signal_type="BLOCK_TRADE",
        severity="HIGH",
        volume=13,
        open_interest=open_interest,
        volume_oi_ratio=ratio,
        volume_vs_adv=0.0,
        delta=0.5,
        premium=1000.0,
        trade_side="BUY",
        dte=7,
        moneyness="OTM",
        event_seq=0,
    )


def test_history_reads_a_stored_zero_oi_ratio_as_absent():
    """D-B8d: a row written before this fix carries a 0 that means undefined."""
    out = normalize_uoa_history(_legacy_row(open_interest=0, ratio=0.0))
    assert out["volume_oi_ratio"] is None
    assert out["session_volume"] is None


def test_history_leaves_a_real_ratio_alone():
    """The control on the read side."""
    out = normalize_uoa_history(_legacy_row(open_interest=10, ratio=5.0))
    assert out["volume_oi_ratio"] == 5.0
```

⚠️ **`test_a_zero_oi_event_carries_the_volume_the_ratio_divides` fires the detector twice on
purpose, and the second event is the one it reads.** One print makes `volume` and `session_volume`
the same number, which would pass against a `session_volume` that was wired to `trade.size` by
mistake. Two prints of 50 separate them: the print is 50 and the session is 100, and only the
second value can come from the state. `test_the_wire_sends_null_rather_than_rounding_it` does the
same for the same reason, and the short-dated arm does it with two prints of 30 against a session
of 60.

⚠️ **The volume-spike arm is the exception and asserts the same number twice, 50 and 50.** On a
VOLUME_SPIKE the event's `volume` already IS the session's volume (`detector.py:419`), so there is
nothing to separate; what the arm pins is that the spike's ratio is null like the other two. It
reaches the spike through `process_trade` with an ADV seeded, which emits a BLOCK_TRADE and a
VOLUME_SPIKE together, and picks the spike out of the returned list. A direct
`check_volume_spike(...)` call after `process_trade` returns `None`, because the spike latches per
symbol; do not rewrite the arm that way.

⚠️ **`_legacy_row` builds the ORM object directly and never touches a database.** `UOAEventModel` is
a declarative model, so constructing one is pure Python; `normalize_uoa_history` takes that object
and returns a dict. This arm is therefore small by the `tests/conftest.py` taxonomy, no fixture and
no `bd_session`.

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_uoa_ratio_undefined.py -q
```

**Expected: `6 failed, 2 passed`.** Measured against a clean `412d7e88` extract on 2026-09-20, which
returned `6 failed, 2 passed in 1.31s`. The six failures, in file order:

| test | failure |
|---|---|
| `test_a_zero_oi_event_reports_no_ratio` | `AssertionError: assert 0.0 is None` |
| `test_a_zero_oi_event_carries_the_volume_the_ratio_divides` | `AttributeError: 'UOAEvent' object has no attribute 'session_volume'` |
| `test_a_volume_spike_with_no_open_interest_reports_no_ratio` | `AssertionError: assert 0.0 is None` |
| `test_a_short_dated_otm_with_no_open_interest_reports_no_ratio` | `AssertionError: assert 0.0 is None` |
| `test_the_wire_sends_null_rather_than_rounding_it` | `AssertionError: assert 0.0 is None` |
| `test_history_reads_a_stored_zero_oi_ratio_as_absent` | `AssertionError: assert 0.0 is None` |

The two that pass are the controls and they must stay green through S16. If either of them fails
here, the tree has moved: STOP and say so. In particular
`test_open_interest_is_still_divided_when_there_is_some` passing at red is what proves the ratio
already divides SESSION volume rather than the print, so S16 is changing the zero case and nothing
else.

**S15b.** The frontend arm. In `frontend/src/features/options/OptionsModules.test.tsx`, FIND:

```tsx
  it('a severity chip filters the feed', () => {
```

REPLACE:

```tsx
  it('a row divides the numbers it shows, and dashes the ratio with no OI (B8)', () => {
    const b8: UoaRow[] = [
      { id: 'c', ts: 1_780_000_200, severity: 'HIGH', strikeDisplay: '2700', optionType: 'CALL', dte: 4, signalType: 'BLOCK', volume: 13, sessionVolume: 281, openInterest: 1, volumeOiRatio: 281, premium: 50_000, bias: 'BULLISH', moneyness: 'OTM' },
      { id: 'd', ts: 1_780_000_300, severity: 'LOW', strikeDisplay: '2750', optionType: 'PUT', dte: 4, signalType: 'BLOCK', volume: 20, sessionVolume: 20, openInterest: 0, volumeOiRatio: null, premium: 40_000, bias: 'BEARISH', moneyness: 'OTM' },
    ];
    const { container } = inRouter(<UoaFeed rows={b8} emptyTitle="none" />);
    const text = container.textContent ?? '';
    expect(text).toContain('13 lot · 281/1 (281.0×)');
    expect(text).toContain('20 lot · 20/0 (—)');
  });

  it('a severity chip filters the feed', () => {
```

⚠️ **`sessionVolume` is not on `UoaRow` yet, so TypeScript flags both literals at red, and vitest
runs them anyway.** vitest transforms through esbuild, which strips types without checking them, so
the arm executes and fails on the assertion rather than on the type. **Do not run `npx tsc -b`
between S15 and S16**; it is C7 and it belongs after the green, where it is the check that proves no
`UoaRow` literal was missed.

⚠️ **The three characters in those assertions are U+00B7 MIDDLE DOT, U+00D7 MULTIPLICATION SIGN and
U+2014 EM DASH.** `·`, `×`, `—`. Copy them; a hyphen or an `x` produces a failure that looks like
the feature is broken when the test is.

**Verify:**

```powershell
cd frontend; npx vitest run src/features/options/OptionsModules.test.tsx
```

**Expected: `Tests  1 failed | 25 passed (26)`.** Measured on 2026-09-20 in an isolated copy of the
working tree, which is byte-identical to `412d7e88` for every frontend file this plan touches. The
failure reads
`AssertionError: expected 'SEVHIGHLOWDTE0≤1≤7>7MNYOTM22:30:00HIG…' to contain '13 lot · 281/1 (281.0×)'`,
because the row renders `13/1 (281.0×)` today. If the *second* assertion is what fails instead, the
ratio is already null and only the format is wrong; read the file before going on.

**Commit the tests alone:** `test(options): pin the undefined vol/oi ratio and its parts`

#### S16 - B8 green: null the undefined ratio and carry the volume it divides

Thirteen Python edits, two new files, two contract edits and eight frontend edits. Every one of the
thirteen Python FIND blocks was applied to a clean `412d7e88` extract on 2026-09-20 and each matched
exactly once; so did all eleven frontend and contract edits.

**S16a.** In `src/booksmart/options/uoa/types.py`, widen the field. FIND:

```python
    volume: int
    open_interest: int
    volume_oi_ratio: float
```

REPLACE:

```python
    volume: int
    open_interest: int
    # None where open_interest is 0: volume over 0 is undefined, not zero (B8).
    volume_oi_ratio: float | None
```

**S16b.** Still in `src/booksmart/options/uoa/types.py`, append the new field at the END of
`UOAEvent`, after the last defaulted one (D-B8e). FIND:

```python
    source_trade_id: str | None = None
    event_seq: int = 0
```

REPLACE:

```python
    source_trade_id: str | None = None
    event_seq: int = 0
    # The volume volume_oi_ratio divides. On a block or short-dated event
    # `volume` is one print's size instead, so the two differ (B8).
    session_volume: int | None = None
```

**S16c.** In `src/booksmart/options/uoa/detector.py`, the VOLUME_SPIKE site. FIND:

```python
        vol_oi_ratio = (
            state.session_volume / state.open_interest if state.open_interest > 0 else 0.0
        )
```

REPLACE:

```python
        vol_oi_ratio: float | None = (
            state.session_volume / state.open_interest if state.open_interest > 0 else None
        )
```

**S16d.** Still in `src/booksmart/options/uoa/detector.py`, the comparison four lines below it, which
would raise `TypeError: '>' not supported between instances of 'NoneType' and 'float'` the moment
S16c lands. FIND:

```python
        if vol_oi_ratio > self._config.volume_oi_ratio_threshold:
```

REPLACE:

```python
        if vol_oi_ratio is not None and vol_oi_ratio > self._config.volume_oi_ratio_threshold:
```

⚠️ **This is the one edit in B8 that changes a conviction tier rather than a displayed number, and
it changes nothing today.** The branch bumps severity when the ratio clears
`volume_oi_ratio_threshold`. With no open interest the old code compared `0.0 > 2.0`, which was
already `False`, so `None` taking the same path preserves the behaviour exactly. `calibration.py:37`
records that the threshold is unused for a related reason. M15 is the mutant that pins it.

**S16e.** Still in `src/booksmart/options/uoa/detector.py`, the VOLUME_SPIKE constructor. FIND:

```python
            volume=state.session_volume,
            open_interest=state.open_interest,
```

REPLACE:

```python
            volume=state.session_volume,
            session_volume=state.session_volume,
            open_interest=state.open_interest,
```

⚠️ **Reading the same number twice is correct here and is not a copy-paste slip.** On a VOLUME_SPIKE
the event's `volume` IS the session's volume, so the row renders `281 lot · 281/1 (281.0×)`. On the
other two signal types `volume` is one print and the two differ. D-B8a.

**S16f.** Still in `src/booksmart/options/uoa/detector.py`, the BLOCK_TRADE site. There are two
textually identical blocks; this FIND takes the first by extending forward to the `return`, which
the other block does not have immediately after it. FIND:

```python
        vol_oi_ratio = 0.0
        volume_vs_adv = 0.0
        if state:
            if state.open_interest > 0:
                vol_oi_ratio = state.session_volume / state.open_interest
            if state.adv > 0:
                volume_vs_adv = state.session_volume / state.adv

        return UOAEvent(
```

REPLACE:

```python
        vol_oi_ratio: float | None = None
        volume_vs_adv = 0.0
        if state:
            if state.open_interest > 0:
                vol_oi_ratio = state.session_volume / state.open_interest
            if state.adv > 0:
                volume_vs_adv = state.session_volume / state.adv

        return UOAEvent(
```

⚠️ **`volume_vs_adv` keeps its `0.0` and that is deliberate.** B8 is about a ratio whose denominator
is zero. `volume_vs_adv` guards on `state.adv > 0` for a different reason - no ADV has been fetched
yet - and changing it would widen this deliverable past what K12 asked for. It is outside the
contract; if it deserves the same treatment it is a `docs/work-inventory.md` row.

**S16g.** Still in `src/booksmart/options/uoa/detector.py`, the BLOCK_TRADE constructor. FIND:

```python
            signal_type=UOASignalType.BLOCK_TRADE,
            volume=trade.size,
```

REPLACE:

```python
            signal_type=UOASignalType.BLOCK_TRADE,
            volume=trade.size,
            session_volume=state.session_volume if state else None,
```

**S16h.** Still in `src/booksmart/options/uoa/detector.py`, the SHORT_DATED_OTM site, which is the
second of the two identical blocks. This FIND anchors backward on the `state` lookup instead, which
is unique because the other occurrence is followed by a `dte = ...` line. FIND:

```python
        state = self._symbol_states.get(trade.symbol)

        vol_oi_ratio = 0.0
```

REPLACE:

```python
        state = self._symbol_states.get(trade.symbol)

        vol_oi_ratio: float | None = None
```

⚠️ **Apply S16f before S16h, or read the anchor carefully.** They are two ways of disambiguating the
same pair of blocks. Once S16f has run, the first block no longer contains `vol_oi_ratio = 0.0` at
all, so S16h's FIND is unique twice over; the backward anchor is what makes it unique even if the
order slips. Applied in this order on 2026-09-20, both matched exactly once.

**S16i.** Still in `src/booksmart/options/uoa/detector.py`, the SHORT_DATED_OTM constructor. FIND:

```python
            signal_type=UOASignalType.SHORT_DATED_OTM,
            volume=trade.size,
```

REPLACE:

```python
            signal_type=UOASignalType.SHORT_DATED_OTM,
            volume=trade.size,
            session_volume=state.session_volume if state else None,
```

**S16j.** In `src/booksmart/websocket/serializers.py`, the wire. FIND:

```python
        "volume": event.volume,
        "open_interest": event.open_interest,
        "volume_oi_ratio": round(event.volume_oi_ratio, 2),
```

REPLACE:

```python
        "volume": event.volume,
        "session_volume": event.session_volume,
        "open_interest": event.open_interest,
        "volume_oi_ratio": (
            None if event.volume_oi_ratio is None else round(event.volume_oi_ratio, 2)
        ),
```

⚠️ **`round(None, 2)` raises `TypeError`, so this branch is not optional and not cosmetic.** It is
the same shape B2 uses for its absent p/c ratio, which is the point of D-B8b: one sentinel for
absent across the options payload.

**S16k.** In `src/booksmart/core/models.py`, the persisted column. FIND:

```python
    volume = Column(Integer)
    open_interest = Column(Integer)
    volume_oi_ratio = Column(Numeric(12, 4))
```

REPLACE:

```python
    volume = Column(Integer)
    session_volume = Column(Integer)
    open_interest = Column(Integer)
    volume_oi_ratio = Column(Numeric(12, 4))
```

⚠️ **There is a second `session_volume` column in this file and it is a different table.**
`UOAAdvStateModel` (`uoa_adv_state`) declares `session_volume = Column(BigInteger)`, which is the
end-of-day roll-up the ADV fetcher writes and `backfill/seeder.py` and `recorder/batch_writer.py`
read. B8 touches none of them. The FIND above is anchored on `volume_oi_ratio`, which only
`UOAEventModel` has.

**S16l.** Still in `src/booksmart/core/models.py`, the row dict that writes it. FIND:

```python
        "volume": event.volume,
        "open_interest": event.open_interest,
        "volume_oi_ratio": event.volume_oi_ratio,
```

REPLACE:

```python
        "volume": event.volume,
        "session_volume": event.session_volume,
        "open_interest": event.open_interest,
        "volume_oi_ratio": event.volume_oi_ratio,
```

**S16m.** Create `alembic/versions/0048_uoa_events_session_volume.py`:

```python
"""Add uoa_events.session_volume, the volume volume_oi_ratio divides.

B8 of ``tasks/options-fixes-b-2026-09-19.md``, which holds why the row's three
numbers did not divide and why the ratio is null rather than 0 with no OI.

Nullable is not optional and no row can be backfilled: the only relation to the
stored columns is ``session_volume = volume_oi_ratio * open_interest``, and both
factors are 0 on the rows with no open interest, which is most of them. Safe to
apply ahead of the image that writes it, since an added nullable column is
invisible to code that never names it. ``uoa_events`` is in the default schema,
so there is no ``schema=`` kwarg here; 0015 added source_trade_id the same way.

Revision ID: 0048
Revises: 0047
Create Date: 2026-09-20
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0048"
down_revision: Union[str, None] = "0047"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("uoa_events", sa.Column("session_volume", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("uoa_events", "session_volume")
```

⚠️ **Confirm `0047` is still the head before you write `down_revision`.** Run
`python -c "import pathlib;print(sorted(p.name for p in pathlib.Path('alembic/versions').glob('00*.py'))[-3:])"`.
If a migration numbered above 0047 exists, this file chains onto that one instead and is renumbered
to match, and S16n's two assertions change with it. Package A adds no migration (P83), but a third
party might.

**S16n.** Create `tests/test_migration_0048_schema.py`:

```python
"""Migration 0048 must add its column where uoa_events actually lives.

The same guard as 0046's and 0047's, repeated rather than shared because the
defect is per-migration. The assertions read the model rather than the literal,
and they check the table name and the ``schema=`` kwarg apart, because a
``"booksmart_data.<table>"`` name with no kwarg survives a kwarg-only check and
fails at deploy, as 0030 did. This table resolves to the default schema, so what
the pair has to agree on here is that neither of them names one.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import patch

import sqlalchemy as sa

from booksmart.core.models import UOAEventModel

_MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0048_uoa_events_session_volume.py"
)

_COLUMNS = {"session_volume"}


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0048", _MIGRATION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_upgrade_adds_the_column_where_the_model_resolves():
    module = _load_migration()
    with patch.object(module.op, "add_column") as add_column:
        module.upgrade()

    assert len(add_column.call_args_list) == len(_COLUMNS)
    added = set()
    for call in add_column.call_args_list:
        assert call.args[0] == UOAEventModel.__tablename__
        assert call.kwargs.get("schema") == UOAEventModel.__table__.schema
        added.add(call.args[1].name)
    assert added == _COLUMNS


def test_downgrade_drops_the_column_from_the_same_schema():
    module = _load_migration()
    with patch.object(module.op, "drop_column") as drop_column:
        module.downgrade()

    assert len(drop_column.call_args_list) == len(_COLUMNS)
    dropped = set()
    for call in drop_column.call_args_list:
        assert call.args[0] == UOAEventModel.__tablename__
        assert call.kwargs.get("schema") == UOAEventModel.__table__.schema
        dropped.add(call.args[1])
    assert dropped == _COLUMNS


def test_the_model_declares_the_column():
    assert _COLUMNS <= set(UOAEventModel.__table__.columns.keys())


def test_the_column_is_a_nullable_integer_in_both_places():
    """Nullable because no row written before this migration can be backfilled."""
    module = _load_migration()
    with patch.object(module.op, "add_column") as add_column:
        module.upgrade()
    column = add_column.call_args_list[0].args[1]
    assert column.nullable
    assert isinstance(column.type, sa.Integer)

    model_column = UOAEventModel.__table__.columns["session_volume"]
    assert model_column.nullable
    assert isinstance(model_column.type, sa.Integer)


def test_it_chains_onto_the_current_head():
    module = _load_migration()
    # Alembic keys a migration on this variable, not on the filename.
    assert module.revision == "0048"
    assert module.down_revision == "0047"
```

**S16o.** In `src/booksmart/websocket/history_api.py`, the read side, including D-B8d's repair of the
legacy rows. FIND:

```python
        "volume": row.volume,
        "open_interest": row.open_interest,
        "volume_oi_ratio": round(_f(row.volume_oi_ratio) or 0.0, 2),
```

REPLACE:

```python
        "volume": row.volume,
        "session_volume": _i(row.session_volume),
        "open_interest": row.open_interest,
        # A row written before B8 stores 0 where open interest was 0, which meant
        # undefined rather than zero; read it back as absent (D-B8d).
        "volume_oi_ratio": (
            None
            if not row.open_interest or row.volume_oi_ratio is None
            else round(_f(row.volume_oi_ratio), 2)
        ),
```

⚠️ **`not row.open_interest` catches 0 and NULL in one test, which is what the stored population
needs.** P75 measured the zero-ratio rows and the zero-OI rows as exactly the same set in all three
products, so this branch repairs every one of them and touches nothing else. It has a removal
trigger in `## Risks and escalation`, per D-B8d.

**S16p.** In `frontend/contract/ws_contract.json`, the live event's key list. FIND:

```json
    "UOA": ["event_id", "timestamp", "symbol", "underlying", "strike", "strike_display", "expiry", "option_type", "signal_type", "volume", "open_interest",
```

REPLACE:

```json
    "UOA": ["event_id", "timestamp", "symbol", "underlying", "strike", "strike_display", "expiry", "option_type", "signal_type", "volume", "session_volume", "open_interest",
```

**S16q.** Still in `frontend/contract/ws_contract.json`, the history domain's key list, which is the
same 21 keys under a lowercase name. FIND:

```json
    "uoa": ["event_id", "timestamp", "symbol", "underlying", "strike", "strike_display", "expiry", "option_type", "signal_type", "volume", "open_interest",
```

REPLACE:

```json
    "uoa": ["event_id", "timestamp", "symbol", "underlying", "strike", "strike_display", "expiry", "option_type", "signal_type", "volume", "session_volume", "open_interest",
```

⚠️ **Both FIND blocks stop mid-array on purpose.** The two lines are identical apart from the key,
so the quoted key has to be inside the FIND, and the rest of each line is left alone rather than
retyped. Do not reformat either line; `tests/websocket/test_frontend_contract.py` reads this file
and `tests/websocket/test_history_api.py` reads it too.

**S16r.** In `frontend/src/types/events.ts`, the wire type. FIND:

```ts
  volume: number;
  open_interest: number;
  volume_oi_ratio: number;
```

REPLACE:

```ts
  volume: number;
  session_volume: number | null;
  open_interest: number;
  volume_oi_ratio: number | null;
```

**S16s.** In `frontend/src/features/options/optionsLogic.ts`, the row shape. FIND:

```ts
  volume: number | null;
  openInterest: number | null;
```

REPLACE:

```ts
  volume: number | null;
  sessionVolume: number | null;
  openInterest: number | null;
```

**S16t.** Still in `frontend/src/features/options/optionsLogic.ts`, the parser. FIND:

```ts
    volume: finiteNumber(ev.volume),
    openInterest: finiteNumber(ev.open_interest),
```

REPLACE:

```ts
    volume: finiteNumber(ev.volume),
    sessionVolume: finiteNumber(ev.session_volume),
    openInterest: finiteNumber(ev.open_interest),
```

⚠️ **Nothing changes for the null ratio on this side, and that is the measured reason D-B8b picked
`None`.** `volumeOiRatio` is already `number | null`, `finiteNumber` already returns null for a null,
and `UoaFeed.tsx:44` already renders the em dash for it. The wire type at S16r is the only
frontend file that had the ratio as non-nullable.

**S16u.** In `frontend/src/features/options/UoaFeed.tsx`, the rendered row. FIND:

```tsx
        {fmtCompact(row.volume)}/{fmtCompact(row.openInterest)} ({ratio})
```

REPLACE:

```tsx
        {fmtCompact(row.volume)} lot · {fmtCompact(row.sessionVolume)}/{fmtCompact(row.openInterest)} ({ratio})
```

⚠️ **Keep it on one line and do not let a formatter reflow it.** JSX collapses whitespace that
contains a newline, so splitting between two expressions silently deletes the space around the
middle dot and the assertion in S15b fails on a string that looks identical in the editor. The
separator is U+00B7. `fmtCompact(null)` already returns the em dash (`format.ts:40`), so a legacy
row with no stored session volume renders `13 lot · —/1 (281.0×)` with no extra branch.

**S16v.** Still in `frontend/src/features/options/UoaFeed.tsx`, the header comment that documents the
row, which is the file's own contract and is now wrong. FIND:

```tsx
 * signal_type · "{volume}/{open_interest} ({volume_oi_ratio}×)" · premium compact ·
```

REPLACE:

```tsx
 * signal_type · "{volume} lot · {session_volume}/{open_interest} ({volume_oi_ratio}×)" ·
 * premium compact ·
```

**S16w.** In `frontend/src/features/options/OptionsModules.test.tsx`, three `UoaRow` literals that no
longer satisfy the interface. Three separate FINDs. FIND:

```tsx
signalType: 'SPIKE', volume: 4000, openInterest: 12_000,
```

REPLACE:

```tsx
signalType: 'SPIKE', volume: 4000, sessionVolume: 4000, openInterest: 12_000,
```

FIND:

```tsx
signalType: 'BLOCK', volume: 800, openInterest: 5000,
```

REPLACE:

```tsx
signalType: 'BLOCK', volume: 800, sessionVolume: 800, openInterest: 5000,
```

FIND:

```tsx
      volume: 100,
      openInterest: 1000,
```

REPLACE:

```tsx
      volume: 100,
      sessionVolume: 100,
      openInterest: 1000,
```

**S16x.** In `frontend/src/features/options/optionsLogic.test.ts`, the fourth literal. FIND:

```ts
      dte: 3, signalType: 'SPIKE', volume: 1, openInterest: 1, volumeOiRatio: 1,
```

REPLACE:

```ts
      dte: 3, signalType: 'SPIKE', volume: 1, sessionVolume: 1, openInterest: 1,
      volumeOiRatio: 1,
```

**S16y.** The two mock generators, so the mock dashboard and the contract test see the new key. In
`frontend/src/services/mock/fixtures/events.ts`, FIND:

```ts
    volume: randInt(rng, 200, 8000),
    open_interest: randInt(rng, 100, 20000),
```

REPLACE:

```ts
    volume: randInt(rng, 200, 8000),
    session_volume: randInt(rng, 200, 8000),
    open_interest: randInt(rng, 100, 20000),
```

And in `frontend/src/services/mock/history.ts`, which is the same block at a deeper indent. FIND:

```ts
      volume: randInt(rng, 200, 8000),
      open_interest: randInt(rng, 100, 20000),
```

REPLACE:

```ts
      volume: randInt(rng, 200, 8000),
      session_volume: randInt(rng, 200, 8000),
      open_interest: randInt(rng, 100, 20000),
```

⚠️ **An independent draw is the right call here and is not laziness.** These generators already draw
`volume_oi_ratio` independently of `volume` and `open_interest`, so their rows have never divided;
making `session_volume` cohere with the others would mean rewriting three fields to fix a mock
nobody reads as data. If that is worth doing it is a `docs/work-inventory.md` row, not this
deliverable.

**Verify:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_uoa_ratio_undefined.py tests/test_migration_0048_schema.py tests/websocket/test_frontend_contract.py tests/websocket/test_history_api.py tests/options/test_uoa_detector.py -q
```

**Expected: `172 passed`.** Measured on 2026-09-20 at `172 passed in 3.95s` against the green tree.
`tests/options/test_uoa_detector.py` is in the list as the regression check: it is the existing
suite over the three sites S16c to S16i rewrite, and it passes unchanged.

```powershell
python -m ruff check --no-cache src/booksmart/options/uoa/types.py src/booksmart/options/uoa/detector.py src/booksmart/websocket/serializers.py src/booksmart/websocket/history_api.py src/booksmart/core/models.py alembic/versions/0048_uoa_events_session_volume.py tests/test_migration_0048_schema.py tests/options/test_uoa_ratio_undefined.py
```

**Expected: `All checks passed!`** Measured, same tree, same day.

```powershell
cd frontend; npx vitest run src/features/options/OptionsModules.test.tsx src/features/options/optionsLogic.test.ts src/features/options/optionsHistory.test.tsx src/types/guards.test.ts
```

**Expected: `Tests  83 passed (83)`.** Measured on 2026-09-20 in the isolated copy.

⚠️ **`npx tsc -b` is C7 and it is the check that proves this edit list is complete, but it is NOT
yours to run.** It took 11.1 s cold in the isolated copy on 2026-09-20 and exited 0, and the control
proves it is a real instrument: removing `sessionVolume` from the one literal in S16x alone returns
`error TS2741: Property 'sessionVolume' is missing ... but required in type 'UoaRow'` and exit 2. It
straddles the 30 s harness kill once the rest of this plan's frontend edits have invalidated the
build info (P61, P62), so report that you did not run it.

**Commit:** `fix(options): report an undefined vol/oi ratio as absent`

#### S17 - the mutation pass

One mutant per guard, and each one is aimed at the seam the trader observes rather than at the line
the test names. Apply the edit, run the command, confirm **that** test is what fails, revert with
`git checkout -- <file>`, and record the result in the commit body.

⚠️ **Revert before the next mutant.** Two live mutants at once can cancel each other, and a guard
added in front of another can revive a mutant that was killed earlier.

| # | file | mutate | must fail |
|---|---|---|---|
| M1 | `src/booksmart/options/trading_dte.py` | make the helper return the plain calendar difference (drop the weekend and holiday skip) | `tests/options/test_trading_dte.py` weekend arm |
| M2 | `src/booksmart/websocket/history_api.py` | revert `_strike_dte` to its own calendar subtraction | the history-seam arm in `tests/options/test_trading_dte.py` |
| M3 | `src/booksmart/options/engine.py` | `pc_ratio = ... else 1.0` again in `_calculate_from_chain` | `tests/options/test_pc_ratio_unavailable.py` |
| M4 | `frontend/src/types/guards.ts` | put `pc_ratio === null` back into the reject condition | `src/types/guards.test.ts` bucket arm |
| M5 | `src/booksmart/options/engine.py` | at DTE<=1, `weight = volume if volume > 0 else oi` again | `tests/options/test_gex_weight_basis.py` expiry arm |
| M5b | `src/booksmart/options/engine.py` | at `:512`, read the DTE inline again: `dte = (q.expiration.date() - ref_now.date()).days`, leaving `_bucket_dte` delegating to `trading_dte` | `tests/options/test_gex_weight_basis.py::test_friday_read_of_monday_expiry_prefers_volume`, and only that arm |
| M6 | `src/booksmart/options/engine.py` | make the unavailable-reason helper return `None` always | `tests/options/test_zero_dte_unavailable.py` |
| M7 | `src/booksmart/options/uoa/types.py` | add `SKEW_SHIFT = "SKEW_SHIFT"` back to the enum | `tests/options/test_uoa_vocabulary.py` |
| M8 | `src/booksmart/options/uoa/detector.py` | in the severity ladder, return `Severity.MEDIUM` for every premium | `tests/options/test_short_dated_severity.py`, three of four arms |
| M9 | `src/booksmart/options/uoa/detector.py` | read `cfg.high_premium_usd` as `cfg.extreme_premium_usd` | `tests/options/test_short_dated_severity.py` HIGH arm |
| M10 | `frontend/src/features/options/useOptionsHistory.ts` | `fetchRows(..., 'options_snapshots', 1)` again | `src/features/options/OptionsPage.test.tsx` delta arm |
| M11 | `frontend/src/features/options/useOptionsHistory.ts` | `const prev = rows.length > 0 ? rows[rows.length - 1] : null` | `src/features/options/OptionsPage.test.tsx` no-delta arm, which renders `Δ +0` |
| M12 | `src/booksmart/options/feeds/nats_options_feed.py` | in the `is_snapshot` branch, accumulate volume as the normal path does | `tests/options/test_rithmic_feed.py::test_snapshot_frame_moves_last_and_not_volume` |
| M13 | `src/booksmart/options/feeds/nats_options_feed.py` | move `if is_snapshot: return` to just after `is_snapshot` is read, inside the `try` | `tests/options/test_rithmic_feed.py::test_snapshot_frame_still_clears_the_first_quote_gate` |
| M14 | `src/booksmart/recorder/capture.py` | drop the `return None` and keep only the counter | `tests/test_recorder_options_parse_gate.py::test_a_snapshot_frame_is_not_stored_as_a_print` |
| M15 | `src/booksmart/options/uoa/detector.py` | at the VOLUME_SPIKE site, `else None` back to `else 0.0` | `test_uoa_ratio_undefined.py::test_a_volume_spike_with_no_open_interest_reports_no_ratio`, and only that arm |
| M16 | `src/booksmart/options/uoa/detector.py` | drop `vol_oi_ratio is not None and` from the threshold comparison | **ten tests**, the B8 spike arm plus nine in `test_uoa_detector.py`, all on `TypeError: '>' not supported between instances of 'NoneType' and 'float'` |
| M17 | `src/booksmart/options/uoa/detector.py` | at the BLOCK_TRADE site, `vol_oi_ratio: float \| None = None` back to `= 0.0` | `test_uoa_ratio_undefined.py`, the `reports_no_ratio` and `wire_sends_null` arms |
| M18 | `src/booksmart/options/uoa/detector.py` | at the SHORT_DATED_OTM site, the same `= None` back to `= 0.0` | `test_uoa_ratio_undefined.py::test_a_short_dated_otm_with_no_open_interest_reports_no_ratio`, and only that arm |
| M19 | `src/booksmart/options/uoa/detector.py` | in the BLOCK_TRADE constructor, `session_volume=trade.size` instead of reading the state | `test_uoa_ratio_undefined.py`, the `carries_the_volume` and `wire_sends_null` arms |
| M20 | `src/booksmart/websocket/serializers.py` | collapse the branch to `round(event.volume_oi_ratio or 0.0, 2)` | `test_uoa_ratio_undefined.py::test_the_wire_sends_null_rather_than_rounding_it` |
| M21 | `src/booksmart/websocket/history_api.py` | drop `not row.open_interest or` from the read-side repair | `test_uoa_ratio_undefined.py::test_history_reads_a_stored_zero_oi_ratio_as_absent` |
| M22 | `frontend/src/features/options/UoaFeed.tsx` | put the row span back to `{fmtCompact(row.volume)}/{fmtCompact(row.openInterest)} ({ratio})` | `src/features/options/OptionsModules.test.tsx` B8 arm, and only that arm |
| M23 | `src/booksmart/ai/prompt_builder.py` | `pc_ratio_str = f"{pc_ratio:.2f}"`, dropping the None branch | `test_pc_ratio_unavailable.py::test_prompt_options_block_reads_na_for_absent_pc_ratio`, and only that arm |
| M24 | `src/booksmart/ai/prompt_builder.py` | `pc_ratio_str = f"{pc_ratio or 0:.2f}"`, the silent zero | the same arm, and only that arm |
| M25 | `src/booksmart/ai/prompt_builder.py` | `pc_trend_str = f"{pc_trend:+.4f}"`, dropping the None branch | `test_pc_ratio_unavailable.py::test_prompt_hedging_block_reads_na_for_absent_pc_trend`, and only that arm |
| M26 | `src/booksmart/ai/prompt_builder.py` | `pc_trend_str = f"{pc_trend or 0:+.4f}"`, the silent zero | the same arm, and only that arm |
| M27 | `src/booksmart/telegram/formatters.py` | `pc_str = f"{event.pc_trend_score:+.2f}"`, dropping the None branch | `test_pc_ratio_unavailable.py::test_hedging_card_reads_na_for_absent_pc_trend`, and only that arm |
| M28 | `src/booksmart/telegram/formatters.py` | `pc_str = f"{event.pc_trend_score or 0:+.2f}"`, the silent zero | the same arm, and only that arm |
| M29 | `src/booksmart/options/engine.py` | in the non-positive-spot dict, `"pc_ratio": None,` back to `1.0` | `test_options_audit_phase1.py::TestSpotGuard::test_non_positive_spot_safe_dict`, and only that arm |

⚠️ **M23 to M29 were applied and run on 2026-09-27 and all seven were killed**, each by the arm named
above and by no other, over `tests/options/test_pc_ratio_unavailable.py` and
`tests/options/test_options_audit_phase1.py` (`1 failed, 21 passed` each; `22 passed` before and
after), in the scratch worktree `bs-pcred` at `78398e71` with S8q applied uncommitted
(`scratchpad\ob_pc_mutants.py`). The silent-zero rows exist because `or 0` is the plausible wrong
fix, as M20 explains; a crash only proves the branch exists.

⚠️ **M15 to M22 were applied and run on 2026-09-20, and all eight were killed**, against a clean
`412d7e88` extract carrying S16's edits and against an isolated copy of the frontend. The "must
fail" column above is what each one actually produced, not a prediction. Re-running them is still
the implementer's job, because the tree they land on is not the tree they were measured on: package
A lands first, and S1 to S14 land before S16.

⚠️ **M16 is the interesting one and its breadth is the finding, not a defect in the mutant.** The
`is not None` guard added in S16d looks like defensive noise, and removing it fails **nine tests
that have nothing to do with B8**, because every volume-spike test in `test_uoa_detector.py` runs
with no open interest and therefore with a null ratio. That is the proof the guard is load-bearing:
without it, S16c alone would break the existing suite. If M16 kills only the B8 arm on your tree,
something has seeded open interest into those tests and you should read why before going on.

⚠️ **M20 uses `or 0.0` rather than dropping the branch outright, because dropping it raises.**
`round(None, 2)` is a `TypeError`, which fails the arm for the wrong reason: a crash proves the
branch exists, not that the value reaches the wire as null. `or 0.0` is the plausible wrong fix a
reviewer would wave through, so it is the mutant worth killing.

**Commands.** Each is file-scoped and returns in seconds:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_trading_dte.py tests/options/test_pc_ratio_unavailable.py tests/options/test_options_audit_phase1.py tests/options/test_gex_weight_basis.py tests/options/test_zero_dte_unavailable.py tests/options/test_uoa_vocabulary.py tests/options/test_short_dated_severity.py tests/options/test_rithmic_feed.py tests/test_recorder_options_parse_gate.py -q
```

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_uoa_ratio_undefined.py tests/options/test_uoa_detector.py tests/websocket/test_history_api.py tests/websocket/test_frontend_contract.py -q
```

```powershell
cd frontend; npx vitest run src/types/guards.test.ts src/features/options/OptionsPage.test.tsx src/features/options/OptionsModules.test.tsx
```

⚠️ **M11 and M13 are the two that matter most, because each kills a test that was green before its
deliverable landed.** If either mutant survives, the corresponding arm is vacuous and the guard it
claims to be is not there. Say so in the report rather than moving on.

⚠️ **M5b is a separate row from M5 on purpose, and it mutates the call site rather than the
helper.** M5 restores the OI borrow at DTE<=1, which D-B3d leaves alone, so it does not touch
S1b's arm; and mutating `trading_dte` or `_bucket_dte` itself is M1's kill, which would be shared
with the helper's own suite and would prove nothing about the weight basis. M5b reverts only the
DTE the GEX path reads, which is the seam D-B1h is about, so the failure set names exactly what
S1b added. Run M5b on its own two files rather than on the combined command below, because the
count is the evidence:

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/options/test_gex_weight_basis.py tests/options/test_gex_buckets.py -q
```

**Expected: `1 failed, 20 passed`**, the failure being that one arm (P59). The other twenty arms
reading the same `dte` stay green, which is what makes the kill specific.

⚠️ **A surviving mutant is not automatically a missing test.** Prove the mutant actually ran
before concluding anything: a CRLF/LF mismatch in the edit, or an unsaved file, produces the same
green. Re-run the single test with `-q -x` after re-reading the mutated line.

**Commit:** nothing. The mutation pass changes no tracked file; its output goes in the report and
in S18's commit body.

#### S18 - close

**S18a.** Run the eleven checks in `## CONTRACT` exactly as written and paste each one's last line.
C1 to C5, C8, C9 and C11 are Python; C6 and C7 are the frontend; C10 is the instrument.

⚠️ **C7 (`npx tsc -b`) and the whole-suite `pytest tests -q` are NOT yours to run.** The suite is
far past the 30 s harness kill, and `tsc -b` straddles it: 12.2 s against build info that is
already up to date, 28.4 s cold (P61, P62), and this plan's frontend edits invalidate that build
info, so what you would actually pay is nearer the second number than the first. Report that you
did not run them and the dispatching session will.

**S18b.** Update this file's STATUS block: `DONE` carries each commit's sha, `NEXT` is empty, and
`OPEN` names anything a check left red.

**S18c.** Report, in this order: the per-deliverable red-then-green commit pair, the mutation table
with the killed/survived column filled in, the eleven checks' output, and anything you could not
run.

⚠️ **Do not deploy, restart or recreate anything, and do not run `scripts/deploy.ps1`.** The
ordering B7 needs is in `## Risks and escalation` and belongs to the dispatching session.

## Risks and escalation

⚠️ **This plan touches a high-risk surface, and four of them.**

1. **The live trading and emission path.** B7 changes what the options feed treats as a print. That
   feed drives the UOA detector, the 0DTE volume basis B3 introduces, and `public.options_trades`.
   A wrong branch here drops real prints rather than snapshots, which is silent: the tape simply
   holds fewer rows and every gauge downstream reads lower. M12 and M14 are the mutants that pin
   it, and the `is_snapshot` flag is `False` for every frame the vendor does not mark, so the
   blast radius is bounded by whether Rithmic sets the field at all.
2. **The C# bridge.** S14a and S14b are the only edits in this plan outside Python and the
   frontend. They cannot be compiled or tested on this host: `dotnet --list-sdks` returns empty at
   exit 0 and only the runtime is installed, so a build means
   `docker run --rm -v <repo>:/src -w /src/services/rithmic-bridge mcr.microsoft.com/dotnet/sdk:8.0 dotnet test`,
   which costs the same order of host memory as a deploy build. **Read `Memory\Available MBytes`
   first**; a build is what bounced the Docker engine mid-RTH on 2026-08-18.
3. **Two live bind mounts.** S10e to S10g edit `config/templates/{es,nq}-draft.yaml` and S8o edits
   three files under `skills/`. Both directories are bind-mounted into all three running product
   containers, so the edit is inside them the instant the tool returns, with no build and no
   restart in front of it, and both payloads are read once and cached, so a running process keeps
   the old text while the next process start gets the new one.
4. **A schema migration against a compressed hypertable.** Added by review finding K12, which
   brought B8 in. S16m writes `alembic/versions/0048_uoa_events_session_volume.py`, an
   `op.add_column` on `public.uoa_events`, and that table is a TimescaleDB hypertable of 153,430
   rows with 13 of its 15 chunks compressed (P82). The column is nullable with no default and no
   backfill, which is the cheapest shape a hypertable accepts, and the same table took a nullable
   column in that same shape **after** compression was enabled on it, in `0015` (P83). Retention
   ages the un-backfillable rows out in 365 days (P85), so nothing rewrites history.

   ⚠️ **What P83 does not establish, and it is the one claim to carry into the deploy: that
   `ADD COLUMN` succeeds against these chunks TODAY.** P83 is a precedent from a migration that ran
   against a smaller, differently compressed table on an older Timescale, so it is evidence that
   the shape is right and not evidence about the current chunks. The instrument is a DDL probe, and
   it takes production locks, so it is **not** the implementer's to run and no step in this plan
   runs it. **The dispatching session runs it once, against the live database, before the deploy
   that carries `0048`:**

   ```powershell
   docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
     psql -U booksmart -d booksmart -c `
     "begin; alter table public.uoa_events add column probe_0048 integer; rollback;"
   ```

   `ALTER TABLE ... ROLLBACK` is transactional in Postgres, so a success leaves nothing behind and
   a failure is the answer. **`ERROR` on that line is a hard stop**: it goes back to the operator,
   because the fallback is decompress-and-recompress on a live table and that is an operator
   decision, not a coding one. If the probe is skipped and `0048` fails at deploy time, the damage
   is still bounded: the migration gate runs from a one-shot container **before** `up -d`, so a
   failed migration aborts the deploy with the live app on the previous image and untouched (P90).

**Deploy ordering, and it is safe in both directions, measured rather than argued.** The template
edits add a new `uoa.short_dated` block that an older image ignores, because
`products/templates.py:160` types `short_dated` as an opaque `dict[str, float] | None` (P36); the
newer image reads the new keys through `.get(...)` with the dataclass default, so it works against
a template that has not been edited yet. The `skills/` edits add and remove no `{{token}}` (P50).
The bridge and the Python consumers are independent for the same reason: a 25-element tick decodes
the flag as `False`.

⚠️ **That argument was made from the repo, and the repo is ahead of the image, which is the one
case where reading the repo is not the instrument.** Review finding K6 ran the missing check on
2026-09-20. Inside the container that is running now, `calibration.py:88-94` indexes `sd["max_dte"]`,
`sd["max_delta"]` and `sd["min_contracts"]` by name rather than splatting the dict, so three extra
keys in a template are ignored by the deployed image instead of raising the
`TypeError: unexpected keyword argument` that is the failure shape of the 2026-08-14 incident
(P69). The image is `2026-09-14T16:34:44Z` and the process reading the mounts last started
`2026-09-19T05:08:48Z` (P68). **If `docker image inspect booksmart-booksmart --format
'{{.Created}}'` no longer returns that timestamp when B lands, re-run the container-side read in
P69 before the first `config/` or `skills/` edit.** A rebuild is exactly what would invalidate it,
and the row is dated so a stale answer is visible rather than silent.

**The open question, and what to do when it is answered.** Nothing on this host can observe whether
Rithmic sets `is_snapshot` on these frames, because the bridge has never read the field (P6). After
the bridge image ships, `snapshot_frames_skipped` and `snapshot_rows_skipped` answer it.

⚠️ **Read both counters PER PRODUCT, not once.** Added by review finding K11. The three product
processes each run their own feed and recorder against the shared wildcard, ES carrying 90% of the
rows (P65, P66), and they resubscribe on independent schedules. A zero on GC while ES is counting
means GC has not restarted yet, which is not the same answer as the vendor not setting the flag,
and one aggregate number cannot separate them.

- **Counter above zero:** B7 works. Confirm with the burst query in P19 over a window containing a
  resubscribe, and close the item.
- **Counter at zero after a week of uptime that includes at least one restart, AND a fresh burst in
  `public.options_trades`:** the vendor does not set the flag on this feed. **Escalate to the
  operator; do not ship the fallback.** The fallback is a heuristic on the burst's own shape, a
  whole-second `ts` together with one row per symbol, and it is deliberately not built: whole-second
  stamps run at a **17% to 42%** base rate on ordinary minutes (P9), so it would silently drop real
  prints, which is the failure this deliverable exists to prevent. That is a ruling, not a coding
  decision.

**Four exposures this package does not close, each a `docs/work-inventory.md` row rather than a
step.** Write all four rows in the same commit as this plan's close, per the rule that a record
cited but never written is the cheapest way to delete the knowledge.

- **`CME_HOLIDAYS_2026` is concrete 2026 dates only (P18).** From 2027-01-01 a holiday inside a DTE
  span counts as a trading day, so a count is overstated by at most one per holiday crossed. The
  trigger is the date, not a symptom, and B1 makes the table load-bearing for a number the trader
  reads.
- **A third DTE semantics survives in dead code (K7, P64).**
  `options/uoa/snapshot_adapter.py:321` floors a timedelta and clamps at 0, which agrees with
  neither the calendar diff nor `trading_dte`. Nothing constructs `UOASnapshotAdapter` today, so it
  is unreachable and B1 leaves it. **Trigger: anything that passes a `uoa_adapter` to
  `OptionsEngine`.** The moment that path is revived, UOA event `dte` values start disagreeing with
  every other surface, and the disagreement is a plausible-looking number rather than a crash.
- **B1 and B5 interact.** Trading-day counting narrows the `SHORT_DATED_OTM` window across a
  weekend: a Monday expiry seen on a Friday is 1, not 3. The cut points in D-B5a were measured on
  the calendar-counted population, so the mix shifts after B1 lands. The direction is fewer and more
  concentrated events, not different money, so the cut points stand; re-measure the distribution
  after 30 days and adjust in a separate change.
  🔀 **Corrected 2026-09-27 at S18, in `docs/work-inventory.md` DE-78:** the direction is more
  events, not fewer. `check_short_dated_otm` bounds DTE from above only (`dte > cfg.max_dte`),
  and a session count never exceeds the calendar count, so the Friday print on a Monday expiry
  is newly admitted rather than removed. The premium of the added prints is not measured, so
  "not different money" is open too; DE-78 carries the 30-day re-measure and its decision rule.
- **B8 leaves a repair branch on the read side, and it is a recorded stopgap (D-B8d).**
  `normalize_uoa_history` reads a stored `volume_oi_ratio` of 0 on a zero-OI row back as `None`, so
  rows written before B8 render the same dash as rows written after. **Owner:** whoever closes B8.
  **Trigger:**
  `select count(*) from public.uoa_events where open_interest = 0 and volume_oi_ratio is not null`
  returning 0, which retention reaches within 365 days of the deploy (P85). At that point delete the
  branch and the arm that pins it (`test_history_reads_a_stored_zero_oi_ratio_as_absent`). The row
  carries both, so the branch cannot quietly become permanent.

**Hard stops. Any of these pauses the work and goes back to the operator.**

- A test that was already failing before the first commit. Prove it against `412d7e88`, do not fix
  it inside this package.
- Any need to touch `BaseFeed` or `BaseOptionsFeed`. B7 does not: it edits a concrete feed's own
  handler and the recorder.
- Any need to write `.env.prod` or `.env.staging`. Nothing here reads a new environment variable.
- The golden config fixture disagreeing with the template after S10h. That is a write-once
  artifact; append an authorized move, never regenerate it.
- Package A not being on disk at Gate 0. S0 refuses to start, and that is the correct behaviour.

**Two working-tree facts that will bite.** Two sessions share this tree with no branches, so commit
path-scoped with `git commit --only -- <paths>` and never `git stash`. And once the operator dates
`**FROZEN:**`, `scripts/hooks/pre-commit` refuses any commit that changes the words of the
`## CONTRACT` block; what is learned later goes below the block or into `docs/work-inventory.md`.

## Working notes

- Leg 7 started 2026-09-19. Reading order: brief (`tasks/options-bugs-2026-09-18.md`
  "BRIEF (leg 7...)" at :224), "Adjudication of leg 1" at :461, STATUS entries on the
  2026-09-18 19:04Z GC restart at :78 and :87.
- **Ruled out, with the reason, so it is not re-proposed.** *The burst is normal market activity.*
  Refuted twice: ES and NQ took 1,998 prints in the same twenty minutes with zero whole-second
  stamps (P5), and eleven of the rows are stamped inside a window in which the store was measured
  empty (P2).
- **Ruled out.** *A burst row duplicates the symbol's previous stored print, so duplication is the
  discriminator.* It is not clean enough to build on. On GC 2026-09-11 15:24Z, 449 of 561 burst
  rows (80%) repeat the previous row's price and size, but the same test over non-burst minutes
  that day returns 68.5% of 8,076, because GC option prints are thin and repeat anyway. Measured
  2026-09-19. Use the whole-second stamp and the one-row-per-symbol shape instead.
- **Ruled out.** *Burst symbols are strikes that never otherwise trade.* Refuted: all 569 symbols
  of the 2026-09-11 15:24Z burst also printed inside the surrounding two hours. Measured
  2026-09-19. This does not weaken P4, because that window contains other bursts.
- Burst-shaped minutes, defined as at least 100 distinct symbols with at most 1.2 rows per symbol,
  hold 48.1% of GC's `options_trades` rows, 45.6% of NQ's and 20.6% of ES's over 14 days
  (54, 77 and 89 such minutes). Measured 2026-09-19. Treat the definition as a screen, not as the
  discriminator; the discriminator is the whole-second stamp.

## Review round 1, disposition

Report: `tasks/options-fixes-b-review-2026-09-20.md`, reviewing this plan at `7f52d156`. Verdict
FIX-FIRST, 1 blocker, 3 majors, 8 minors. The rulings are in `tasks/options-bugs-2026-09-18.md`,
"Adjudication of leg 8, package B plan review", and they are settled: this table records what was
applied, not whether to apply it. **Line numbers were re-derived after this leg's last content
edit**, so they are right for the file as it stands and wrong the moment anything above them
changes; anchor on the step, decision or premise identifier, which does not move.

**Review stops at two rounds (D564), and this was round 1.** K1's fix was verified by the reviewer
in its own report, so the close here is by command rather than by a second round. **B8 is new and
unreviewed as a plan**, which the handover says out loud; it is covered by the per-phase review at
implementation.

| id | severity | ruling | applied | where it landed |
|---|---|---|---|---|
| K1 | blocker | ACCEPT | yes | `_K_IS_SNAPSHOT = 26` moved into B7's red as **S13c** (`:2996`), old S13c/d/e renumbered S13d/e/f (`:3024`, `:3062`, `:3089`), **S14c deleted** and S14d-k renumbered S14c-j; the ordering note at `:3012` and the S14 pointer at `:3179` say why. Both directions re-proved in a scratch copy: P52 (collection error without it) and P53 (`1 failed, 3 passed` with it) at `:361-362` |
| K2 | major | ACCEPT | yes | CONTRACT budget sentence corrected; `## Conventions` gains the first-frontend-command bullet (`:658-668`); S18a's C7 note corrected; P60 to P63 at `:369-372` carry the warm timings measured here (C6 7.7 s, `tsc -b` 12.2 s), the cold pair as an **observed** row naming what this leg did not reproduce, and the `.vite` cache directory the cost is keyed on |
| K3 | major | ACCEPT | yes | The reviewer's sixth bullet is in `## Read this first` at `:169` verbatim in substance; **D-B5b** (`:519`) and **D-B5c** (`:530`) both marked operator-facing. The cut points stand, as ruled |
| K4 | major | ACCEPT | yes | **D-B1h** added operator-facing (`:444`) and surfaced in `## Read this first` (`:187`); S1b's Friday-`NOW`/Monday-expiry arm at `:807`; S2l corrects the weight suite's header comment (`:1120`); **M5b** in the mutation table (`:4378`); P54 to P59 at `:363-368` carry the census, the red, the green and the mutant kill |
| K5 | minor | ACCEPT | yes | **P13** (`:313`) is now a census of what reads `public.options_trades`, measured, replacing the path that did not exist; **D-B7d** (`:577`) cites it instead of the recorder's own comment |
| K6 | minor | ACCEPT, note only | yes | The deploy-ordering paragraph in `## Risks and escalation` (`:4535`) carries the reviewer's container-side read plus the trigger that retires it; **P68** and **P69** at `:377-378` |
| K7 | minor | ACCEPT, note only | yes | `snapshot_adapter.py:321` named in B1's census (`:426`, `:751`) as a dormant fourth DTE definition, **not changed**; it is the `uoa_adapter` exposure row in `## Risks and escalation` (`:4574`); **P64** at `:373` |
| K8 | minor | ACCEPT | yes | Folded into K2 by the ruling, and applied with it |
| K9 | minor | REJECT, one conditional | **conditional fired** | The ruling rejected the finding *unless* the leg found an assert on private state, and it is one. `fetch_chain` is a public seam reachable with two arrange assignments (**P70**, `:379`), so **S13b** (`:2910`) now reads the quote back through it. Red and green both measured, **P71** and **P72** (`:380-381`), and S13's and S14's verifies carry the numbers instead of predictions. The note at `:2982` records that the pragma went with it |
| K10 | minor | ACCEPT | yes | **S0** (`:718`) leads with probes that COUNT matches rather than printing them, so a dead shell is legible as `0` instead of as silence; the reason is spelled out at `:730` and **P67** (`:376`) records that both probes read `0` on the working tree today, which is the gate still correctly red |
| K11 | minor | ACCEPT | yes | B7's preamble at `:2874` and the Risks counter note at `:4550` both say B7 is not GC-only and that the post-deploy counters are read **per product**; **P65** and **P66** at `:374-375` carry the measured per-product row counts and the shared-wildcard mechanism |
| K12 | minor | ACCEPT, the adjudicator's own omission | yes, as **B8** | New deliverable 8 and check C11 in `## CONTRACT`, the migration anti-goal amended, **D-B8a** in `## Read this first` (`:193`), premises P73 to P90 (`:383-400`), decisions D-B8a to D-B8g (`:592-641`), steps **S15** red (`:3452`) and **S16** green (`:3712`), mutants **M15 to M22** (`:4388-4395`), the fourth high-risk surface (`:4497`) and D-B8d's removal trigger in the exposure list |

⚠️ **The two findings this table does not close on the reviewer's word, so they are visible rather
than buried.** K6's premise expires: it is a read of the image created `2026-09-14T16:34:44Z`, and a
rebuild before package B lands invalidates it, which is why P69 is dated and `## Risks and
escalation` carries the re-measure trigger. And K12's B8 carries one claim this leg could not
measure, `ADD COLUMN` succeeding against the compressed `uoa_events` chunks today; it is written up
as a pre-deploy probe owned by the dispatching session, in `## Risks and escalation` item 4.
