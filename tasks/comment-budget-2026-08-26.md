# Comment budget: standard, gate, cleanup

**STATUS** APPROVED, implementing. Steps 1 to 3 of 4 done, gate live. Wave 1 is
committed and verified. Wave 2 is started: `mech_dimensions.py`,
`monitoring/service.py`, `ai/orchestrator.py`, `news/calendar.py`, `main.py`,
`ai/specialists/fusion.py`, `config.py`, `websocket/server.py`,
`tests/ai/test_fusion_flow_collapse.py`, `heatmap/sampler.py`,
`websocket/history_api.py`, `feeds/nats_feed.py`, `signals/repository.py`,
`signals/emission.py`, `signals/construction.py`, `ai/mech_directive.py`,
`options/engine.py`, the six-file `scripts/` probe cluster,
`ai/context_engine.py`, `tests/signals/test_value_area_fade_candidates.py`,
`options/feeds/nats_options_feed.py`, `ai/prompt_builder.py`,
`signals/geometry.py`, `backfill/orchestrator.py` and
`tests/test_es_nq_products.py` are finished,
each at zero over-budget regions in both halves, and the three gate defects
found along the way are fixed (D432 the Vale crash, the share floor reading the
NET, D437 the BOM); the rest is not. ⚠️ **Re-derive the whole-tree pair rather than
differencing it**, because the other session is committing to the same tree:
after `main.py` the file count went UP by two while the line count fell by 197.
**LAST UPDATED** 2026-08-27
**DONE**
- `c7cdda21` measurement and this plan
- `608839dc` D429 allocated in `docs/work-inventory.md` (D428 was taken by the
  other session mid-task, so the number here moved from 428 to 429)
- `02e16fd1` the standard, in `AGENTS.md` Conventions, `docs/style-guide.md`
  tier D, `tasks/operator-rulings.md` and `tasks/lessons.md`, plus the
  `~/.claude` memory `feedback-comments-are-not-the-decision-log.md` and its
  `MEMORY.md` line
- `7d3a20cf` the gate's test, committed RED on its own
- `b2be6645` the gate: `scripts/comment_budget.py` plus one line in
  `scripts/hooks/pre-commit`. 14 mutants, none surviving. Full suite 6,998
  passed / 27 skipped, ruff `--no-cache` clean
- `da22b90e` the share cap corrected from 30% to 50% across all five documents
  that carried it
- `463fdc23` / `7be6a61e` / `b806b334` wave 1, committed path-scoped as src (37
  files, 115 lines), scripts (18, 107) and tests (76, 394). 616 deletions, 0
  insertions. Every file's non-comment token stream is byte-identical to HEAD,
  full suite 6,998 passed / 27 skipped which matches the baseline exactly, ruff
  `--no-cache` clean. The `inspect.getsource` risk did not materialise
- `4200154f` wave 2's first site: both golden-hash changelogs moved verbatim
  into `docs/prompt-hash-provenance.md` (438 lines out of two test files,
  4,936 words with none missing), leaving a 3-line and a 2-line pointer
- `f406bcd4` the 167-line module docstring of
  `tests/test_config_golden_snapshot.py` moved to
  `docs/golden-config-provenance.md`, leaving 9 lines. The doc's header states
  the rule the docstring carried: a move is APPENDED there, never rewritten
- `0e9bee66` **D431** plus the `AGENTS.md` correction it produced. Following
  rule 4's clause (a citation has to resolve before a comment collapses to it)
  measured five duplicate `Dnnn` allocations, of which three are genuine
  collisions on different content, and 24 sprint-only numbers. No number is
  renumbered; `AGENTS.md` now names all three rather than two
- `d566f9af` / `d7b400d2` the share floor reads the NET. The gate refused the
  cleanup it exists to drive, because a wave-2 commit deletes 110 comment lines
  and adds 14 as a pointer, which is 100% comment by the added side alone. Red
  first, then the fix plus `removed_lines_by_file`. Six mutants, all killed
- `4fd9e839` the 125-line `_collect_value_edge_candidates` docstring in
  `signals/construction.py` moved to `tasks/va-trigger-state-2026-08-05.md`,
  leaving 15 lines. First wave-2 site to pass the gate on its own
- `34260540` this log, through `4fd9e839`
- `d2f1dcfb` five src sites collapsed to their citations. 242 lines out, 56
  in: `regime_transitions.py` (84-line docstring, build sheet 1.1 to 1.4),
  `mech_dimensions.py` (58, D332), `monitoring/service.py` (26 against a
  five-line alarm dict per D351, plus 28 that are D5 to D7 of the 154 task),
  `heatmap/sampler.py` (24, F1 and N4) and `delta/price_regime.py` (24, D118).
  ⚠️ **Four citations resolved as they stood and one did not**, which is the
  clause working as intended: D351 carries the raw lag numbers but not the
  derivation of 180s, nor why the rule is CRITICAL, nor why `sustain` is 0, so
  those were written into `tasks/feed-lag-2026-08-21.md` in the same commit.
  Token stream byte-identical on all five bar one docstring STRING each; full
  suite 7,004 passed / 27 skipped, which is the 6,998 baseline plus this
  session's six new gate tests
- `6c83a2ce` this log, through `d2f1dcfb`, plus the `getsource` warning below
- `1e457a12` eight sites across six test and probe files. 247 lines out, 119
  in. `test_svi_pressure_calibration.py` (84-line docstring: D234 and D245 with
  the measurement in `docs/session-2026-08-14-open-items.md` 15, D378 measured
  in `tasks/step2-d377-d378-2026-08-24.md`, shares in the ledger 2.16 and 3.12),
  `probe_column_stream.py` (51, heatmap-poc-plan G10/M2/S3), `probe_gateway_rtt`
  (49, D305), `sweep_regime_anchors.py` (38, D118 and D140),
  `test_delta_feed_gap.py` (42: D113 and ledger 2.26) and
  `tests/ai/test_context_engine_excursion_onset.py` (four docstrings and four
  blocks, D267, D268 and `tasks/va-trigger-state-2026-08-05.md`).
  🔑 **Three things a collapse must keep in the file, learned here:** the
  invocation a script is run by, a warning whose whole job is to fire at the
  moment of misuse (`probe_gateway_rtt`'s do-not-reorder, which cost 35.1 hours
  of tape when it was ignored), and any phrase the RECORD quotes back, since
  `docs/work-inventory.md` quotes this probe's own "presents no credential and
  logs in to nothing". Rewording that would have broken the record, not the
  code. ⚠️ **Two stale facts fell out of rule 4's clause and are fixed in the
  same commit**: the ES headroom note read 0.05 to 0.065 and ES has been 0.031
  since D378, and `tasks/feed-dark-2026-08-20.md` cited
  `docs/work-inventory.md:1971`, which has drifted, so it now names the row
- `cbb21ba1` / `3d17b7bb` **D432**, the forward-only Vale gate crashing on its
  own output. Every input `scripts/vale_changed.py` reads is decoded
  `errors="replace"` and the output was left at the cp1252 default, so
  `print(alert)` raised `UnicodeEncodeError` **only when the gate had a finding
  to report on a line the repo is ruled to contain**. Red first, then one `emit`
  helper at the two sites carrying external text. Six mutants, all killed.
  ⚠️ **The stderr mutant survived the first pass and was a real gap, not an
  equivalent mutant**: the fix reached both sites and only one had an arm, so a
  later revert of the other half would have been silent. Ruled out, measured on
  a throwaway heading: Vale's own stdout is valid UTF-8
- `4dba392c` the note that a LEGACY document being un-ignored is indistinguishable
  from one written today, so the gate reports the whole file once. Measured here:
  103 alerts across the two mech-sprint records, **none on a line this change
  wrote**. They fire on the commit that first tracks the file and never again, so
  the note is the fix rather than a mechanism
- `de62bfbb` `ai/mech_dimensions.py` finished: 16 over-budget regions to zero,
  **303 lines net out**, token stream identical bar 11 docstring STRINGs.
  ⚠️ **The module docstring carried a FALSE claim**, that nothing in `src/` calls
  the module, which `orchestrator.py` refutes at two call sites while
  `mech_inputs.py` imports it and `AI_MECH_DIMENSIONS_ENABLED` is true in all
  three containers. 🔑 **Rule 4's clause bound four times and each record was
  written first, in the same commit**: the `cumulative_delta` tie-break, which
  `docs/mech-dimension-feasibility.md` still called "not yet ruled"; the
  liquidity STATE precedence; the two guards `classify_options` ships; and the
  `large_trades` DEFER/NEUTRAL split, which **contradicted that document's own
  ABSORBED row**. Both cited records are un-ignored in the same commit, since a
  citation into an untracked file resolves on this machine only.
  🔑 **Two misuse warnings were MOVED rather than deleted**, to `_mech_finding`
  and `_event_ts`, on the rule that a warning belongs where the mistake would be
  made. ⚠️ **One figure was DROPPED instead of recorded**: the liquidity block
  claimed the producer emits a direction for "roughly 60%" of markers where it
  used to emit one for 100%, `tasks/f16-five-state-2026-08-13.md` does not carry
  it, and it was not measured here. Collapsing a comment onto a record is not a
  licence to write an unmeasured number into the record
- `b23aa7b8` `monitoring/service.py` finished: **38 over-budget regions to zero,
  206 lines over budget gone, the file from 1,520 lines to 1,309**. Token stream
  byte-identical, 5,052 tokens with 0 differing, and no docstring was touched so
  the check needed no allowance. Ruff `--no-cache` clean, `comment_budget`
  clean, `vale_changed` 0 on changed lines, 342 passed on the monitoring
  selection. 🔑 **The 23 marker-carrying chunks the scanner names are not the
  whole file**: it holds 38 over-budget regions, and leaving the 15 unmarked
  ones at 4 to 8 lines beside collapsed 3-line neighbours reads as an unfinished
  pass, so the file was taken to zero rather than to the wave-2 subset. That is
  why the wave-2 total falls by 23 chunks and the no-marker pool by 23 as well.
  ⚠️ **Rule 4's clause bound once and the gap was a DISTRIBUTION, not a fact**:
  `docs/session-2026-08-14-open-items.md` section 21a carried the heartbeat gap
  median, p95, and max but not the 21.4 s minimum, the 30 s nominal cadence, or
  the WARNING-not-CRITICAL reasoning, so all three were written there first, in
  the same commit. 🔑 **Every other citation resolved as it stood, and checking
  that is cheap when done in one pass**: one script mapped each measured figure
  in the file to the row that owns it, which settled D102, D141, D313, D422,
  D427, D428, S22, S24, S39, `#156` and `tasks/todo.md` defect 2 in a single
  command. ⚠️ **One belief carried in from the previous turn was wrong and the
  same pass caught it**: `614 s`, the mean zero-run span, was recorded as absent
  from every record and is in fact in D422's own row. Grep the record before
  writing to it
- `43a3510b` `ai/orchestrator.py` BLOCK comments finished: **120 over-budget
  chunks to zero blocks, 744 lines out against 502 in**, the 16 docstrings left
  for the next commit. Token stream identical at 16,431 tokens with one
  differing STRING, the `SlotBudgetExhausted` docstring rewritten in the same
  pass. Full suite 7,006 passed / 27 skipped, ruff `--no-cache` clean,
  `comment_budget` clean, `vale_changed` 0 on changed lines.
  🔑 **Rule 4's clause bound three times and every record was written first**:
  `docs/slot-budget-calibration.md` is new and carries the whole S09 derivation
  verbatim out of five constants, because measured percentiles do not fit in
  code and do not fit in a decision-log cell either; Council #5 and Council #2
  were appended to the mech log so `MECH_BIAS_INVALID` and `MECH_POSITION_OPEN`
  resolve; and D23 gained the warning that with no override the provenance stamp
  is `None` as a FACT rather than as a safe default, since both `mech_override`
  call sites pass `cache=False`.
  ⚠️ **The separator trap cost eight re-trims in this file alone**: a
  `# ── section ──` line counts as line 1 of its block, so a capped block has
  only TWO prose lines, and a blank line does not end a block because only a line
  of CODE does. Rescan after every batch rather than trusting the edit.
- `cd2711d6` `ai/orchestrator.py` DOCSTRINGS finished, which takes **the worst
  file in the tree to zero over-budget regions**: 16 docstrings, 290 lines out
  against 159 in. Nothing needed a new home, because a docstring is API
  documentation rather than a record: what came out was restatement of the code
  below it, the history of a reading later corrected, and reasoning already
  written down elsewhere. Two collapse onto `docs/slot-budget-calibration.md`,
  the record the previous commit wrote. Token stream identical at 16,431 tokens
  with exactly the 16 STRING tokens differing, full suite 7,006 passed / 27
  skipped, ruff `--no-cache` clean, `vale_changed` clean.
- `news/calendar.py` finished: **165 lines over across 14 regions to zero**,
  233 out against 64 in. Token stream identical at 6,980 tokens with exactly the
  4 rewritten docstrings differing, ruff and `comment_budget` clean.
  🔑 **Rule 4's clause bound THREE times, and all three records were absent
  rather than merely thin.** S41 posed the question the 46-line `COUNTRIES`
  block answered and did not carry the answer, so its row now holds the ruling
  (non-USD events carry the SAME CAUTION weight, and the premise that the mech
  news gate was "tuned against a US-only stream" is refuted: the gate is
  `minutes_until <= 60 and name is not None` and never reads `impact`). S05's
  row recorded the `Tentative` to concrete twin as closed and held nothing on
  the **concrete to concrete** revision that still mints a second row. D46 still
  read "left untouched" for the dead `_fetch_ff_xml` re-fetch, which has since
  been removed with **no record anywhere in the tree**, along with the
  consequence neither it nor S05 held: the broadcaster's page scrape is now the
  only writer of a non-null `actual` in the system.
  ⚠️ **A table-row append reflows the WHOLE row, so `vale_changed` scores every
  character of it as added.** Three rows raised 15 legacy alerts, all of them in
  columns the append never reaches (measured: the S05 addition starts at column
  3627, its alerts run to 3334). They were cleared in the rows being rewritten
  rather than swept, and **Vale rate-limits alerts per rule per line**, so it
  reported 6 of 11 dashes on one row: fix every hit the file itself shows, not
  the ones Vale listed, or the gate stays red across iterations.
- `19bb3edd` `src/booksmart/main.py` finished: **317 lines over across 88
  regions to zero**, 619 out against 290 in, the file from 6,975 lines to 6,646.
  Token stream identical at 26,256 tokens with exactly the 7 rewritten
  docstrings differing, ruff `--no-cache` clean, `comment_budget` clean,
  `vale_changed` 0 on changed lines, full suite **7,007 passed / 27 skipped**.
  ⚠️ **That is the 7,006 baseline plus ONE, and the extra test is not mine**:
  the other session landed 15 commits during the 9m38s run, so re-read the
  baseline from `git log` before treating a drift of one as a finding.
  🔑 **Rule 4's clause bound twice and both records were written first.** The
  SVI reconnect block held the only copy of a 48-hour measurement, so
  `docs/market-dynamics-ledger.md` **8.25** now carries it: an index-product
  overnight tape closes one to two SVI volume buckets an hour, `warm_up_buckets`
  is 20 by config default with no template override, and SVI was degraded on
  55.9% of specialist slots with zero-degraded panels running ES 4.2% / NQ 8.7%
  / GC 23.8%. S09's row gained the 600 s discard simulation with its
  2,024/498/22.9% coverage decomposition, and the derivation of
  `_MAX_REPORTED_MISSED_SLOTS = 12`.
  ⚠️ **`council #N` is a citation form that mostly resolves NOWHERE, and it is
  the next file's problem as much as this one's.** Measured across the whole of
  `src/`: 13 distinct numbers are cited 32 times, and only #2, #4 and #5 appear
  in any record, the first two of those only because `43a3510b` wrote them.
  Council #1's comment was collapsed onto `docs/mech-sprint-decision-log.md`
  §10, which carries the finding without the number. The other ten cites in this
  file are provenance tags on self-contained statements, so nothing collapsed
  onto them and the clause did not bind, but the next wave-2 file that tries to
  collapse onto a `council #N` has to write the record first.
  🔑 **The one that nearly went in wrong**: the SVI block said
  `_compute_freshness_meta` "needs 20 closed buckets", which the memory
  `svi-warmup-gate-hardcoded-20` records as REFUTED, so the ledger entry states
  it as config-driven with a default of 20 rather than as a hardcode.
- `5a6174d4` `ai/specialists/fusion.py` finished: **143 lines over across 12
  regions to zero**, 209 out against 61 in, the file from 725 lines to 578.
  Token stream identical at 2,017 tokens with exactly the 5 rewritten docstrings
  differing, each verified to sit at a docstring position rather than counted;
  ruff `--no-cache` clean, `comment_budget` clean, `vale_changed` 0 on changed
  lines, full suite **7,017 passed / 27 skipped**.
  🔑 **Rule 4's clause bound once.** **D435** is written in the same commit and
  closes gate-2 finding **A5-2** as well, which had asked for exactly this row on
  the grounds that a flag a decision deliberately put there can only be removed by
  changing the decision first, and M1 removed one. The flag pair's production
  state is MEASURED rather than read off the defaults: `docker inspect` matches
  no `EMERGING` name in any of the three product containers.
  ⚠️ **The REASON recorded for it here was wrong and is corrected in D435 by the
  `config.py` commit below.** This entry said `DECISION-7 (P3)` "resolves NOWHERE",
  and it resolves: `docs/archive/signal-pipeline-anticipatory-sprint-plan.md:44`
  is decision 7 verbatim. The grep behind the claim was scoped `docs/*.md
  tasks/*.md`, **and a shell glob does not recurse**, so it never entered
  `docs/archive/`, which holds the whole P3 decision list. The row still earns its
  place on the A5-2 close and on the rollback-hatch ruling; what changed is that
  the defect is a DURABILITY one, since all three files it resolves into were
  untracked and now are not.
  ⚠️ **`council #N` does not resolve even in the raw council transcript, which
  finishes the previous commit's finding.** `tasks/gpt-council-raw.txt` is
  tracked and 22,409 lines long, and every `council #11` hit in it is an ECHO of
  the code comment inside captured grep output, with no numbered-finding index
  anywhere in the file. So the cite in the grid-default block was DROPPED rather
  than collapsed onto; nothing collapsed onto it, because the statement it tagged
  is a mechanical fact about `level_grid` threading that the code carries alone.
  ⚠️ **The full suite failed once mid-pass and it was NOT this change**:
  `test_the_episode_layer_imports_no_delivery_path` parses
  `src/booksmart/episodes/**/*.py` **from disk at test time**, and the other
  session created an untracked `episodes/emission.py` during the run and removed
  it afterwards. The run before it died in collection on the same file, on the
  other side of the same race. 🔑 **On a shared tree, read a failing test's
  SCOPE against the files you touched before treating the failure as yours**, and
  note that a test whose subject is the disk pulls in the other session's
  UNTRACKED files, which no `git status` on your own change will show.
- `cc8041a4` `config.py` finished: **128 lines over across 30 regions to zero**,
  225 out against 95 in, the file from 961 lines to 830. Token stream identical
  at 2,776 tokens with exactly ONE differing STRING, the
  `_validate_mech_combination` docstring, verified at a docstring position on
  both sides; ruff `--no-cache` clean, `comment_budget` clean, `vale_changed` 0
  on changed lines, full suite **7,023 passed / 27 skipped**.
  🔑 **Rule 4's clause bound in the direction it exists for: it sent me back to
  a claim I had committed and refuted it.** D435's `DECISION-7 (P3)` "resolves
  NOWHERE" is struck in `docs/work-inventory.md` and corrected there. The
  surviving defect is DURABILITY: only 14 of the 132 files in `docs/archive/`
  carried a `.gitignore` negation, so three citations the live bias path depends
  on resolved on this working tree and on no clone. The three are now tracked in
  the same commit.
  ⚠️ **A shell glob does not recurse, and it fails as a confident zero.**
  `grep -n "Decision 7" docs/*.md tasks/*.md` never entered `docs/archive/`,
  which is where the whole P3 decision list lives. Use `grep -rn` before any
  negative reaches a record.
- `2756396b` / `5c1824ee` **D437**, the gate blind to a UTF-8 BOM. `ast.parse`
  raises on `\ufeff` and the gate swallowed it in two places with two different
  consequences: `violations()` returned a false REFUSAL, `commentary()` returned
  0, which is a false CLEAN on the ratio arm and silent by construction. Red
  first, then a one-line `removeprefix` in `regions()`. Both controls run.
  🔑 **The fix sits in `regions()` rather than at the two decode sites, and the
  m4 mutant is why.** Stripping only for `ast.parse` still fails: a BOM shifts
  the first comment's column by one, so `_comments`'s `own_line` test sees
  `'\ufeff'`, which `str.strip` does not treat as whitespace, and files line 1
  as a TRAILING comment. `tokenize` itself tolerates the mark, so that half
  fails by returning a block one line short with no error anywhere.
  ⚠️ **A literal BOM was written into three files while fixing this** and each
  needed a byte-level repair asserting the count before and after and printing
  the CRLF/LF totals. A literal BOM is invisible in review, and any tool that
  normalises encodings would have silently unpinned the tests. Write the escape.
- `0fcb1c73` `websocket/server.py` finished: **123 lines over across 34 regions
  to zero**, 251 out against 116 in, the file from 1,753 lines to 1,618. Token
  stream identical at 7,044 tokens with exactly the 3 rewritten docstrings
  differing, each verified at a docstring position on both sides; ruff
  `--no-cache` clean, `comment_budget` clean, full suite **7,033 passed / 27
  skipped**.
  🔑 **Rule 4's clause did not bind. Every citation resolved as it stood, into a
  tracked document**, which is what the survey predicted and is the first wave-2
  file where that held.
  ⚠️ **The survey still had the citation list wrong, and what it missed is the
  one citation this pass then nearly corrupted.** It counted `S43` three times
  and missed a single `S3`; mid-collapse I renumbered that `S3` to `S43` while
  shortening the sentence around it, then caught it and reverted. Both resolve,
  to DIFFERENT documents: `S3` is `docs/heatmap-poc-plan.md:845`, `S43` is
  `docs/bug-register-2026-07-24.md:868`. A citation is not mine to renumber
  while editing the sentence that carries it.
  🔑 **So every collapse from here runs a citation MULTISET diff of HEAD against
  the working tree, case-insensitively.** It is one command, it needs no survey
  to be right first, and it would have caught the renumber without my noticing.
  On this file it is identical bar one `D23`, the duplicate inside the
  corrected-reading paragraph that rule 5 takes out of a docstring; what that
  paragraph corrected is kept. Case matters: a first pass matched only lowercase
  `council` and read 1 against 2, when both sides carry four.
  ⚠️ **`vale_changed` on a Python-only commit is VACUOUS, so every "0 on changed
  lines" recorded above for one of those is worth nothing.** `.vale.ini` has
  sections for `*.md` and four `docs/` subtrees and none for `*.py`, so no style
  binds. The control: bare Vale on the whole 1,618-line file, which would list
  every legacy alert if any rule applied at all, also returns nothing. That is
  tier D working exactly as `docs/style-guide.md` designed it and not a defect,
  but it is not a gate either and must stop being reported as one.
- `499af109` `tests/ai/test_fusion_flow_collapse.py` finished: **13 over-budget
  regions to zero, 115 lines over budget gone, the file from 584 lines to 473**,
  44 insertions against 155 deletions. Token stream identical at 1,887 tokens
  with the two docstrings masked, ruff `--no-cache` clean, `comment_budget`
  clean, full suite 7,037 passed / 27 skipped. `.gitignore` un-ignores
  `docs/archive/signal-pipeline-go-live-implementation-plan.md` and the file is
  added in the same commit, 1,420 lines, because it is the only home of
  `go-live DP3` and that citation resolved on this working tree and on no clone.
  ⚠️ **One MEASURED CLAIM in the file was false and is dropped rather than
  moved.** The F1 header read "1 COHERENT panel in 411 (0.24 %), rising to 40
  (9.7 %) on replay under this doctrine", and no such replay was ever run.
  `docs/standaside-f1-gate-fable.md:149` says "no per-product live_bias slice
  matches 411 rows", that the replay set was therefore some subset it could not
  reconstruct, and that "the ledger confirms the direction and magnitude, not
  the exact numbers"; `docs/standaside-f1-gate-opus.md:605` says "I did not
  replay the 411 stored panels myself". **The doctrine is sound and only the arithmetic was
  invented**, which is why the fix is to cite the replay and carry no number.
  The replay that WAS run is `docs/standaside-f1-m2-replay-2026-08-17.md`, over
  639 mech panels: COHERENT 4 old / 81 under F1 / 78 under F1 with B1, and
  `dimensions_aligned >= 2` 36 (5.6%) / 63 (9.9%) / 60 (9.4%).
  ⚠️ **I nearly overclaimed that in the commit message and caught it against the
  source.** I had written that the two figures "conflate two different
  statistics", reasoning that 9.7% resembles the replay's 9.9%
  `dimensions_aligned` rate while 0.24% resembles a COHERENT rate. But 1/411 and
  40/411 are internally consistent, so it was an inference dressed as a
  measurement, inside a commit message documenting exactly that failure.
  🔑 **The citation multiset diff earned itself on its first outing.** Its only
  unexplained drop was `R3`, which the collapse had left resolving through no
  record at all: the R3 suspension a lone counter-state vote buys is **D258**,
  and the B1 header was rewritten to cite it inside the same 3-line cap. The one
  drop left is `A1-6`, which **D259** names in its own opening line, so it
  resolves in one hop by design.
  ⚠️ **Two full-suite runs were burned on the OTHER session's red-before-green
  commits**, `28985b2a` (reverted by `a53dda74`) after an earlier one the same
  session. The second failure named a test that no longer existed, so `pytest`
  could not even collect it. **The fix is to bracket the run**: print
  `git rev-parse --short HEAD` before and after, so a straddle is a fact in the
  output rather than something reconstructed afterwards. The clean run straddled
  too, `389f5690` to `324af324`, which is harmless in the passing direction.
- `7594d531` `heatmap/sampler.py`, **21 over-budget regions and 113 lines over
  go to zero**, 588 lines to 475, 70 insertions against 183 deletions, and a
  NET of minus 105 comment lines. Every dropped rationale resolves into a tracked
  record and each was checked before the line was cut, not after: the interval
  guard's placement and its message wording are **D356** almost verbatim, the
  host suspend and the 2000 ms threshold are **D419**, the shutdown report's
  home in `run()`'s own `finally` is `tasks/heatmap-phase-2-2026-08-21.md:1956`
  under F6, and the tier isolation is re-review codex MAJOR 1.
  🔑 **The M5 block's measured 36.6% CPU figure is KEPT**, at one line plus the
  citation, because it resolves in full at
  `docs/heatmap-poc-phase-2-council-opus.md:362-363` and the block's second
  paragraph is at `:373`. That is the figure the truncated grep almost deleted.
  ⚠️ **`D305` is the only citation that leaves the file**, and it is one hop
  away rather than lost: D356's row carries it in the same sentence about the
  message naming the setting. The multiset diff is what surfaced it.
  ⚖️ **A `# budget:` pragma was drafted for the `_accumulate` try and then
  withdrawn.** The scope of that `try` is the fix, so its why is genuinely not
  local, but it does fit in three lines; taking the exemption on the first site
  that resists would erode the rule this task exists to install. Written twice
  and cut to three lines instead.
  📊 **Gates: ruff `--no-cache` clean, `comment_budget` clean, token stream
  identical to HEAD with one docstring allowed and confirmed at an AST docstring
  position (`run`), `tests/heatmap` 133 passed.** Full suite `1 failed, 7040
  passed, 27 skipped` in 677.63s, bracketed `b19d562b` to `5bc6715d`.
  ⚠️ **The one failure is NOT this change and it is a new member of D348's
  family**, `tests/ai/test_llm_slot_budget.py::test_a_budget_kill_on_the_last_chain_entry_is_still_classified`
  asserting `provider.calls == chain_length` and getting `4 == 5`. Untouched
  since 2026-08-04, passed under full-suite load 36 minutes earlier at 641.40s,
  passes in isolation at 22 passed, and the only tree difference is a
  comment-only collapse whose non-comment tokens are byte-identical. Appended to
  **D348**'s own row rather than filed separately, so the family stays in one
  place; the two members sit in different subsystems, which is the first
  evidence that the cause is the harness under load and not either path.

- `a68c0082` `websocket/history_api.py`, **23 over-budget regions and 108 lines
  over go to zero**, 1,709 lines to 1,600, 102 insertions against 199 deletions.
  ✅ **The survey the retired NEXT called for is DONE and every citation
  resolved**, which is why nothing had to be invented: `S12` is
  `docs/bug-register-2026-07-24.md:775` and carries the whole staging block
  including `D26`'s NULLABLE ruling and the "a wrong product label is worse than
  an absent one" sentence verbatim, which migration `0025`'s own docstring
  repeats; `0026`'s docstring carries the backfill to ~91% and why the remainder
  stays NULL. `D-H3` is `docs/frontend-spec/historical-backfill-plan.md:43` and
  covers exactly the three keying modes that are non-obvious. `D383` is a
  `docs/work-inventory.md` row carrying the trades bounds, the 1,433 ms against
  52.8 ms, and the `backfill_vp` 5.06%/74.0%/4,330 tail in full. `D27` is
  `docs/frontend-v2-sprint-plan.md:427`; `#153` is `tasks/todo.md:1532`.
  🔑 **The structural find, and it is the reason this file collapsed so far: the
  four domain-registry blocks each restated ONE shared rule** (the writer stamps
  `instrument`, so `keying="optional"` plus `product_stamped` root-prefixes
  `GC%`, which spans a roll and never bleeds a sibling product on the shared
  `bd` DB). That rule was ALREADY written on `_DomainSpec.product_stamped`, so
  hoisting it there cost nothing and each domain kept only its own specific
  line. Prefer looking for the restated rule before shortening four blocks
  independently.
  ⚠️ **`P6 step 3` and `plan §5.5` resolve to NOTHING**, on unbounded greps of
  both `docs/` and `tasks/`. It is a PRE-EXISTING unresolvable citation, not one
  this change introduced, so it was left exactly as written per §3; flagged here
  because the next reader will otherwise spend the same search on it.
  🧾 **One measurement had no record and so was WRITTEN rather than dropped**,
  which is rule 4's clause firing for the first time in this task: the aggressor
  column carries only `1` and `2` over 1.6M rows in three days. It is now §2.7 of
  `tasks/trades-display-floor.md`, the spec that owns the domain, and it shipped
  in the same commit as the comment that used to hold it.
  ⚠️ **The blank-line counting trap bit once and is worth expecting**: the
  `# ── Domain registry ──` separator, a blank line, then three comment lines is
  ONE four-line block, because only a line of CODE ends a block. The gate caught
  it; a hand count would not have.
  📊 **Gates: ruff `--no-cache` clean across `src scripts tests`,
  `comment_budget` clean, `tests/websocket` 306 passed, `vale_changed` 0 on
  changed lines.** Token stream identical to HEAD with three strings allowed,
  each confirmed at an AST docstring position (`<module>`,
  `normalize_regime_transition_history`, `normalize_pattern_episode_history`),
  and the citation multiset diff has **zero** ids vanishing.
  ⚠️ **`ast.parse` needs `encoding='utf-8-sig'` on this file**, which has a BOM
  (D437's subject). With plain `utf-8` it dies on
  `SyntaxError: invalid non-printable character U+FEFF`, which reads as a broken
  file rather than as a broken probe.
  ✅ **Full suite GREEN: `7041 passed, 27 skipped in 750.10s`, `PYTEST_EXIT=0`.**
  Bracketed `a68c0082` to `bd469750`, so the tree moved under the run, and the
  two commits that landed are the other session's `frontend/` TypeScript plus
  `tasks/lessons.md`. Neither is on any path the Python suite reads, so the green
  is attributable to `a68c0082` and not to the drift.
  🔑 **D348's family did NOT recur on this run**, having failed on the previous
  one 12 minutes of suite earlier from the same working pattern. That is one more
  point for load-sensitivity over a deterministic defect, and it is also the
  reason the family cannot be diagnosed by re-running until it passes: a green
  run is not evidence, only a failed one carries information.
- `53b76cf9` `feeds/nats_feed.py`: **21 regions and 100 lines over go to zero**,
  1,491 lines to 1,391. Its citation survey had been done in the previous turn
  and every id held on inspection, so no record had to be written here.
  🔑 **D319 is the worked example of rule 4 paying off.** The eight-line block in
  `get_status()` restated the whole `#151` drop story, and that row already
  carries it in more detail than the comment did: the 0.00% steady-state loss,
  the 18.40% share that made `flagged_no_data` read as lost tape, and the
  options-resubscribe mechanism proved four-for-four against the bridge log. The
  comment is now one line and a number.
  🔑 **The bridge-restart detector is the one place a 3-line cap had to carry two
  separate facts**, and both survive: that the two terms are durations on THIS
  process's clock, so container skew cannot move the verdict, and that an
  uptime-drop check missed the 5h11m dark desk of 2026-08-12. Neither is
  derivable from the arithmetic on the line.
  📊 **Gates: ruff `--no-cache` clean across `src scripts tests`,
  `comment_budget` 0 regions, `-k "nats or feed"` 655 passed, `vale_changed` no
  changed Markdown lines.** Token stream identical to HEAD with one string
  allowed, confirmed at the `_feed_age_seconds` docstring position; citation
  multiset diff **zero** vanished, one added (`D351`).
- `9c075df1` `signals/repository.py`: **18 regions and 100 lines over go to
  zero**, 1,520 lines to 1,416. Seven of the 18 were docstrings, taken first, so
  one `--allow 7` run plus the AST position confirmation covered the whole of the
  risk; all seven differing strings sat at a docstring position.
  🔑 **The `doctrine` block found its record by grep, not by citation.** The
  comment said "closes council m6, 2026-08-17" and named no file; m6 is
  `docs/standaside-f1-gate-opus.md:422`, which is TRACKED and states the finding
  in full. The code now points at it. **A dated council reference with no path is
  a citation, so search for it before deciding a comment has no record.**
  🧾 **One measurement was KEPT rather than routed, and the reasoning is the
  precedent.** The specialist degradation spread, SVI usability **2.2% on ES
  against 57.9% on GC**, appears nowhere in `docs/` or `tasks/` and is the whole
  argument for scoping the digest per product. It stays inline as one line under
  rule 3, which allows exactly that for a calibrated figure, rather than becoming
  a `Dnnn` under rule 4. **Rule 4 fires on a RECORD transcribed inline; a single
  figure that sizes the decision on the line is rule 3's case.**
  📊 **Gates: ruff `--no-cache` clean across `src scripts tests`,
  `comment_budget` 0 regions, 1,560 passed and 3 skipped on
  `-k "signal or repository or staging or mech"`, citation multiset diff zero
  vanished.**

- `800d8f6d` `signals/emission.py`: **8 regions and 93 lines over go to zero**,
  619 lines to 526. **This file is the clearest case in the wave for rule 4, and
  it is worth reading as the template**, because almost everything over cap was a
  tracked record copied into the source.
  🔑 **The 60-line module docstring, 45 of the 93 on its own, was the gate table,
  the score components and the floor/tier values transcribed out of
  `tasks/emission-gates-score-build-sheet.md` §1.2 to §1.4** - which says in its
  own text that *the tables above govern*. So the copy was not even the
  authority. It now points at the sheet and keeps only the module contract, that
  it is pure and total and never raises.
  🔑 **A MODULE docstring is the one docstring the `Args`/`Returns` shape does not
  fit.** What it should carry is what the module is for and the facts a reader
  cannot get from the function names. Everything else in a long one is an
  overview that belongs in the plan that asked for the module, so check `tasks/`
  for that plan first; here there were two, and both were tracked.
  🔑 **Two more blocks, 28 and 13 lines, were the S42 register entry written out
  inline.** `docs/bug-register-2026-07-24.md` carries the conviction vocabulary,
  the `bias_tracker.py:337` pass-through that proves there is no translation
  layer, and the whole floor A/B over 248 signals (EMIT 82 to 106, 2.5 holds it
  flat at 83). Both comments become one line and a pointer.
  🧾 **What those blocks held that NO record carried was MOVED, not deleted**, to
  §1.3b of the build sheet, which is its own non-normative rationale section: why
  `conv_mult` omits WAIT, including the `fusion.py` weights lemma the argument
  rests on and the warning that one fractional dimension weight would break it,
  plus the note not to reach for `signal_attempts.confidence` as evidence about
  E4's input. **That is rule 4's second clause doing its job**: the cheap wrong
  move is to delete the knowledge to satisfy the budget.
  ⚠️ **The citation diff showed `S42` vanishing once and it was CORRECT.** The
  file carried it three times and now carries it twice. **A multiset diff is a
  prompt, not a verdict**: check whether the id survives elsewhere in the file
  before treating a drop as a lost citation.
  📊 **Gates: ruff `--no-cache` clean, `comment_budget` 0 regions, 405 passed on
  `-k "emission or construction or gate"`, token identity 1 differing STRING
  confirmed at the module docstring position, `vale_changed` clean on my lines**
  (one alert remained and it is in the other session's file).

- `c38fe51c` `signals/construction.py`: **17 regions and 87 lines over go to
  zero**, 2,027 lines to 1,939. The widest spread in the wave, 13 comment blocks
  and 3 docstrings, and most of it was `tasks/archetype-construction-build-sheet.md`
  transcribed inline: the recipe tables, the H5 to H9 gate wording and the §1.5
  stop contract. Each site now cites its section.
  🧾 **Two arguments had no record and were MOVED, per rule 4's second clause.**
  The P4 void scan runs from `entry_reference` rather than `stop_reference`, and
  the case for that rests on a producer invariant in `level_reaction.py:1040` and
  `:715-718` that nothing in `construction.py` validates; the proof, the earlier
  premise it refutes (*the added intervals sit inside the retrace*, which is false
  in general) and the -0.5 against 0.0 divergence the 2026-08-05 review built are
  now their own section in `tasks/va-trigger-state-2026-08-05.md`. The OPT.2
  route-1 constraints point at P1.3 of
  `tasks/signal-redesign-implementation-plan-2026-08-22.md`, which already carries
  them, so that one needed no write.
  ⚠️ **A separator line counts toward its block.** `# ── H6 stop anchor ──` and
  `# ── H7 void ──` are not headers to the parser: only a line of CODE ends a
  block, so each separator plus its three comment lines is one 4-line block. Both
  had to lose a line rather than the separator.
  ⚠️ **The citation diff showed `S3` falling 10 to 6 and it was CORRECT.** `S3` is
  a live recipe identifier here (`_S3`, `RECIPE_S3`), not a register id; what
  dropped was repeated prose mentions inside the collapsed P4 block, and the
  argument that used them is recorded seven times in the file it moved to. Same
  shape as the `S42` prompt on `emission.py`.
  📊 **Gates: ruff `--no-cache` clean, `comment_budget` 0 regions, 836 passed and
  3 skipped on `-k "construction or signal"`, `vale_changed` clean on my lines**
  (the one remaining alert is the other session's file). **Token identity 9,777
  tokens with 3 differing, all STRING**, each confirmed at an AST docstring
  position, and the 469 non-docstring string constants are identical as a
  multiset.

- `ac69a903` `ai/mech_directive.py`: **10 regions and 80 lines over go to zero**,
  1,163 lines to 1,083. The inverse shape of `construction.py`, few regions each
  large, and every one resolved onto an existing record: the two M3 blocks are
  notes 1, 2 and 4 of the M3 entry at `docs/work-inventory.md:1710-1734` written
  out verbatim, the F1 guard block is **D258** (which already carries the three
  rejected fix shapes and the both-halves-load-bearing paragraph), the R5 tie is
  `R5_TIE_RESOLUTION` in `tasks/mech-directive-build-sheet.md:130`, and R6 and R8
  are **F2/D326** and **F7/D332** of `tasks/fix-plan-2026-08-20.md`.
  🧾 **One argument had no record and was MOVED.** `_select_regime`'s continuation
  branch tests price NON-OPPOSITION while F7 requires AGREEMENT, so the two rules
  answer the same question in opposite directions and a later reader meets one of
  them as a bug. F2's section now records why - both are written so an ABSENT
  label leaves the pre-existing behaviour standing, and the two pre-existing
  behaviours are opposite - and states the rule it reduces to: an absent trend
  label must never be the reason a call is made or a veto is dropped.
  ⚠️ **The F-number namespace is PER PLAN FILE and it collides, which is the same
  defect as D431's duplicate `Dnnn` one level down.** `F1` is the stop volatility
  floor in `fix-plan-2026-08-20.md` and the flow-leg abstention in
  `standaside-fix-plan-2026-08-17.md`; `F2` is price-gets-a-vote in one and the
  continuation door in the other. **Both files touch this module**, so a bare
  F-number is not a citation here and every collapsed comment names its file.
  📊 **Gates: ruff `--no-cache` clean, `comment_budget` 0 regions, 741 passed on
  `-k "mech or directive or evidence or digest"`, `vale_changed` 0 on changed
  lines across 6 files.** Token identity 4,414 tokens with 1 differing STRING at
  the module docstring position, 401 non-docstring string constants identical,
  and the citation multiset only GAINS (D258, D326 twice, D332).
- `0e6ec981` `options/engine.py`, 27 regions and 77 lines over to zero, 1,495
  lines to 1,416. **The third shape in this wave and the one needing the least
  moving:** 20 of the 27 were four-line blocks one line over, each already
  carrying a real non-derivable why, so the work was tightening rather than
  routing. Three docstrings rewritten (zero-gamma flip 24 to 13, `_compute_buckets`
  23 to 15, `hydrate_latest` 25 to 15). ⚠️ **A record can explicitly ask a
  DOCSTRING to carry something, and that outranks rule 4's routing.**
  `tasks/todo.md:4266-4268` says the 80.7 MiB memory trade "is recorded in the
  method's own docstring so the next person to widen the grid sees that the
  arrays scale with the product of both dimensions", so the warning stayed and
  only the measurements were pointed at #68 step 2 (D232, D233). Two citations
  were checked and came back NEGATIVE: D226 and D237 do not carry the
  `_latest_snapshot`/`gex_ladder` argument, so it stayed inline. 📊 Gates: ruff
  `--no-cache` clean, `comment_budget` 0 regions, token identity with the three
  docstring STRINGs allowed and the non-docstring multiset identical,
  `vale_changed` clean, citation multiset checked, and the one drop
  (`6fc42e9` 1 to 0) was NOT accepted: it resolves through D86 and
  `tasks/todo.md:4211`, so the comment now names `D86, 6fc42e9`
- `a9fc68d8` this log, through `ac69a903`
- `91aa14cf` the six-file `scripts/` probe cluster: 405 lines over across
  nine regions to zero, 1,437 lines to 1,111. Eight module or method docstrings
  and one comment block, in `extract_break_accept_fixture.py`,
  `extract_flow_absorption_fixture.py`, `extract_level_resolution_fixture.py`,
  `report_dark_branches.py`, `replay_absorption_offline.py` and
  `probe_book_reseed.py`. 🔑 **The whole cluster is one shape: a probe script
  whose module docstring is the probe's write-up.** Four of the six already had
  a full record (`docs/p3-fixture-probe-value-flow.md`,
  `docs/p3-fixture-probe-loading.md`, `tasks/absorption-replay-harness.md`,
  `tasks/book-persistence-plan.md`) and were pure pointer swaps. Two were not,
  and both are rule 4's second clause:
  - **`extract_flow_absorption_fixture.py`'s `reference` field had no record,
    and the record it belongs in was WRONG about it.**
    `docs/p3-fixture-probe-value-flow.md` §5 said `public.trades` "was not
    queried at all, by either extraction script"; that script does query it, for
    the last stored print at or before the event, added after the document was
    written. New §3.7 records the buckets-are-a-selection-heuristic argument, the
    reference lookup and its 2026-08-25 measurement, and §5's bullet is corrected
    rather than left standing.
  - **`report_dark_branches.py`'s next-target table was cited FROM the record,
    not to it.** `docs/work-inventory.md`'s `D - dark branches` row ended "Named
    next targets are in that script's docstring", and
    `tasks/dark-branch-close-2026-08-20.md` cited the docstring for the
    assertions-come-from-the-spec argument. Both moved into the row and both
    inbound citations were re-pointed, so nothing dangles. ⚠️ **A record that
    delegates to a comment is the inverted form of this whole wave and is worth
    looking for**: it reads as a resolved citation and is the one case where
    collapsing the comment silently deletes the record's own content.
  📊 Gates: ruff `--no-cache` clean, `comment_budget` 0 regions across all six,
  token identity 5,436 tokens with the eight docstring STRINGs allowed and every
  file's non-docstring string multiset identical, `vale_changed` 0 on changed
  lines, 527 passed on `tests/scripts tests/episodes`. Citation multiset showed
  two drops and BOTH are regex false positives: `d5` 9 to 0 is the `fwd5`
  substring in `fwd5_directional`, and `#2` 5 to 4 is the prose "image #2".
- `df05eb74` **D445** plus the inbound citation it repairs. Allocated BEFORE
  the collapse below rather than with it, per the D241 allocator rule, so the
  append raced for seconds. It records the `_SVI_STALL_SECONDS` 600 to 1800
  calibration in the CYCLE unit the gate samples, and the age arm that makes
  the loosening safe: `bucket_duration` is the last CLOSED bucket, so alone it
  cannot see an in-progress stall, and 1800s without the age check is strictly
  worse on the stall axis than 600s was. ⚠️ **The second delegating record of
  this wave, and it confirms the pattern is not a one-off.**
  `docs/mech-dimension-feasibility.md:113` cited `context_engine.py:552-553` by
  line number for the 99.1%-warmup-gated figure, so the collapse would have
  deleted what that citation resolves to; the line now points at D445. 🔑 One
  tension is recorded **OPEN** rather than smoothed: D110 bounds GC's usable
  share at 36.1 to 38.7% because `_svi_defer_class` returns `warmup` before
  freshness is examined at all, while the cycle figures read 44.9% of GC cycles
  regaining a flow vote. Different windows, different populations, never
  reconciled. D107 and D110 were both checked first and neither carries the
  calibration: they measure what the DEPLOY would buy, in rows
- `de7652d8` `ai/context_engine.py`: **77 lines over across 10 regions to
  zero**, 783 lines to 706, which is the over count exactly since every region
  lands on its cap. Nine were pointer swaps (LIQ.3 to
  `tasks/signal-redesign-implementation-plan-2026-08-22.md`, T11 to
  `docs/tape-svi-sprint-2026-08-06.md`, T20 twice to D226, the
  `_stamp_value_excursion` docstring to
  `tasks/value-area-trigger-build-sheet.md` and
  `tasks/va-trigger-state-2026-08-05.md`); four short blocks carried no
  citation at all and were tightened in place, keeping the why and dropping the
  restatement. The tenth is the 36-line `_SVI_STALL_SECONDS` block that needed
  D445 written first. 📊 Gates: `comment_budget` 0 over, ruff `--no-cache`
  clean, token identity **3,420 tokens with exactly one differing and it is a
  STRING**, the AST check putting it at a docstring position with the
  non-docstring string multiset identical, `vale_changed` 0 on this file,
  **1,918 passed** on `tests/ai tests/signals`. The citation multiset GAINS
  `D226` and `D445` and drops nothing, and `T11`, `T20`, `LIQ.3`, `Q1` and `D1`
  all survive at their HEAD counts
- `7b4ee415` `tests/signals/test_value_area_fade_candidates.py`, **74 over
  across 13 regions to zero**, nine blocks and four docstrings, 55 insertions
  against 129 deletions. 🔑 **The whole file resolved to ONE record**,
  `tasks/va-trigger-state-2026-08-05.md`, and every measured claim was
  grep-confirmed there BEFORE the collapse rather than after: the 26 to 32%
  dark-tick share (`:424`, `:869`), the 5,195-passed empty sequence (`:983`),
  the six prints making a 1.00-wide value area (`:852`, `:1266`), the three
  prints 700s apart (`:887`, `:1277`), `entry_live_tolerance_ticks` ES 2 / GC 5
  / NQ 12 (`:574`), `stop_buffer_ticks` 1 / 2 / 4 (`:1005`), 5302.75 (`:607`),
  `cap_exceeded` (`:474`, `:610`, `:619`, `:681`), `session_high`/`session_low`
  being NOT that quantity (`:416`), §1.5 `_usable_magnets` (`:445`) and §1.7's
  void segment with ruling 2 (`:449`, `:485`). So it is a pure pointer swap and
  needed no record write, which is the FIRST file of the wave where the survey
  came back completely clean. ⚠️ **Rule 6 was weighed and NO test was renamed**,
  which is the judgement to reuse rather than the outcome: each block explains a
  FIXTURE choice or a spec section rather than what an arm pins, so a name
  cannot carry it, and D438 records two names in this suite cited as addresses
  in four documents. The mutation lines STAY in the docstrings that carry them:
  they instruct whoever next touches the test, which is exactly what rule 2
  keeps. ⚠️ **Caught before it shipped, and it is a global §3 defect not a style
  one**: my first draft rewrote the file's existing box-drawing `── banner ──`
  to `-- banner ----` and `§1.7` to `1.7`, which would have left the file
  internally inconsistent for no reason. Restore `─` runs and `§`
  before applying any bulk edit to a file that uses them. 📊 Gates: token
  identity **5,003 tokens, 4 differ, all STRING**, each at a docstring position
  with the non-docstring multiset identical; citation multiset unchanged both
  ways; the non-regex markers checked separately and every drop traced to prose
  I compressed whose content is in the record (Q1 24 to 21, §1.5 6 to 5, §1.7 3
  to 2, H5 11 to 9, H6 8 to 6; 5,195, 26-to-32, 5302.75, 5306.5 and
  `cap_exceeded` all unchanged); ruff `--no-cache` clean, `vale_changed` 0,
  **458 passed** on `tests/signals`
- `c6ffdd75` `options/feeds/nats_options_feed.py`, **71 over across 26 regions
  to zero**, 23 blocks and 3 docstrings, 1,955 lines to 1,882. Three
  measurements resolved to records that already hold them and became pointers:
  745,552 option BBO messages against 74 trades over 90s
  (`tasks/feed-lag-2026-08-21.md:293`), 140.7s of a 150s budget at the COMEX
  reopen (`tasks/fix-plan-2026-08-20.md:503`), and the ~4,000 discarded
  snapshots per product, which is **D236** and holds the per-product overflow
  counts and the GC control in a better form than the comment did.
  ⚠️ **THIRD delegating record of the wave, and the pattern is now confirmed
  rather than anecdotal**: `tasks/gc-options-dark-2026-08-20.md:170` has a
  source column naming `nats_options_feed.py:1132` for the 70 to 110s walk, so
  that figure KEEPS its line here instead of becoming a citation loop. Unlike
  the first two instances this one survives either way, because `:173`
  re-derives it independently, but the check is what showed that.
  🔑 **The marker sweep earned its keep here and it is the reusable half.** The
  citation multiset came back unchanged in both directions, which would have
  closed the file; the separate non-regex grep count showed `512*1024` and
  `Phase B` going to zero, which sent me to
  `docs/archive/nats-slow-consumer-sprint-plan.md`, whose Phase C item 2 is this
  exact decision (pending limits set so a paused consumer "drops visibly rather
  than implicitly"). The pending-buffer comment now carries the 500K-against-the
  -nats-py-default derivation and points there. **A regex-clean citation diff is
  not a clean survey.** The other drops all cleared: `WP1c` resolves in six
  places including a test file named for it, `B1a`/`B1b` lost only duplicate
  mentions inside the same regions, and `template 158` was a line-wrap artifact
  I reflowed. 📊 Gates: token identity **7,771 tokens, 3 differ, all STRING**,
  each at a docstring position with the non-docstring multiset identical; ruff
  `--no-cache` clean; `vale_changed` 0 on this file (its one alert is the other
  session's uncommitted `docs/signal-redesign-p7-phase.md`); **524 passed** on
  `tests/options`
- `34e931bf` + `c8845c31` `ai/prompt_builder.py`, **70 over across 16 regions to
  zero**, 13 blocks and 3 docstrings, 2,451 lines to 2,384, plus the guard the
  collapse required. Three pointer swaps, each verified in the record first:
  `block@114` is carried whole by `docs/prompt-pack.md` §1, whose items 2 to 5
  hold the substitution dict, the ProductProse "no other new fields" rule, the
  raise on an unresolved token and the WP4 byte-identity gate; `block@170` is
  **D272**, whose major 4 IS those nine renderings in a fuller form; and
  `docstring@1623` is `tasks/f16-five-state-2026-08-13.md`, which carries both of
  its claims (the two opposite NEUTRALs at `:222-225`, and `:289` "renders its
  traded size as `412trd`, and no other state does").
  🔑 **A DANGLING citation, which is a fourth failure mode the survey had not
  produced before and the opposite of the delegating record.** `block@114` cited
  `specialist-tokenization.md §1–§3`; that file exists **nowhere in the repo**,
  and the comment is its only occurrence in any file. A delegating record is a
  citation pointing INTO a comment, so collapsing deletes the content; a dangling
  citation points OUT of one at nothing, so it was never resolvable and carrying
  it forward would launder that. Dropped rather than kept, and the content it
  named is in the pack's §5.2 patch list anyway.
  ⚠️ **The two long `Args` docstrings restated the SAME byte-identity invariant
  once per optional argument, four times between them.** That is the shape rule 5
  is for: it is one contract over both builders, so it is stated once in a
  three-line block above them that also names what pins it. Google's `Args` form
  for seven arguments is 13 lines at one line each, which is why the cap is 15
  and why nothing else fits beside it.
  🐛 **The marker sweep turned up an unpinned invariant and it was FIXED rather
  than reported.** `DIMENSION_COUNT 1 -> 0` traced to the addendum comment
  asserting its count MUST equal `dimension_ledger.DIMENSION_COUNT`. Nothing
  enforced that: the addendum spells "There are FOUR votable dimensions" as prose
  in the SYSTEM prompt, which by the comment's own argument outranks the user
  message carrying the real ledger, and no test linked them. `34e931bf` is the
  guard. **Not red first and correctly so** - the two agree today, so there is no
  red state to record and no behaviour changes; it is pinned by mutation from
  both sides instead, `DIMENSION_COUNT` to 5 and the addendum to THREE, each
  applied, killed and reverted. The row count is asserted too, so the ledger
  cannot grow a fifth row against a constant of four. 📊 Gates: token identity
  **12,510 tokens, 3 differ, all STRING**, docstring positions and non-docstring
  multiset identical; citation multiset unchanged both ways; the other marker
  drops all cleared (`WP4` 5 to 3 and `0DTE` 8 to 7 lost only duplicate mentions
  inside the same regions, `ProductProse` is a negative design fact held by pack
  §1.3); ruff `--no-cache` clean, `vale_changed` 0 on this file, **1,461 passed**
  on `tests/ai`. ⚠️ `tests/ai/test_prompt_dimensions_directive.py` and
  `ai/dimension_ledger.py` are still over budget and that is NOT mine: both
  regions predate this work, confirmed against HEAD, and global §3 says leave
  adjacent code alone
- `40b8b25a` `signals/geometry.py`, **68 lines over across 9 regions to zero**,
  550 to 479 lines, and the first file of the wave on the LIVE EMISSION path.
  🔑 **Mode 4 is now the expensive case rather than the rare one, and this file
  is its worked example.** The stop-floor block resolved cleanly to **D324**,
  which carries all 27 reconstructed signals, both medians, and both safety
  properties in a fuller form than the comment did. The LOW tier cap resolved to
  **nothing**: the measurement behind preferred-rather-than-enforced lived in the
  module docstring and in the `a61d2d85` commit message, with no decision row and
  no plan section. And `tasks/va-trigger-state-2026-08-05.md:682` cited that
  docstring **by line range** as its own source, so it was mode 2 and mode 4 on
  the same region: collapsing it would have deleted the record rather than moved
  it, and the citation multiset diff shows neither. **D447** is written in the
  same commit with the 52-of-54 measurement, the units error, the two rejected
  alternatives and the mutation set; the docstring points at it and the
  delegating citation is repointed off the line range. ⚖️ **Two citations were
  checked and deliberately NOT collapsed**, which is the other half of the
  procedure: the 138-against-195-healed measurement stays in the class docstring
  because `tasks/step2-d377-d378-2026-08-24.md:430` delegates into it by name and
  that docstring was only one line over, and the Wilder-seed derivation with the
  144-of-145 bucket measurement stay as calibrated numbers under rule 3, since no
  document carries either and rule 3 allows the number plus a pointer. 📊 Gates:
  token identity **1,940 tokens, 4 differ, all STRING**, each at a docstring
  position with the non-docstring multiset identical; citation multiset gains
  `D324` and `D447` and loses nothing; every marker drop cleared against D447,
  D324 or `docs/live-bar-coverage-2026-08-14.md`; ruff `--no-cache` clean,
  `vale_changed` 0, **458 passed** on `tests/signals`. ⚠️ **The three failures in
  `tests/signals/test_episode_emission.py` are NOT mine**: that file carries 94
  uncommitted lines from the other session and fails on `KeyError:
  'confirming_at'`, a payload field this change does not touch
- `9a49119e` `backfill/orchestrator.py`, **63 lines over across 12 regions to
  zero**, 1,273 to 1,209 lines. **Mode 4 again, and predicted this time**: the
  `_HISTORY_SOURCE_CUTOVER` constant and the cutover paragraph on
  `reconcile_minute_bar_coverage` both described the source-aware gap detection
  that shipped in `1b6b7413`, and no document carried the measurement, only the
  commit message. **D449** is written in the same commit with the per-product
  session counts, the forward-only boundary, the rejected re-fetch and the
  mutation set; both sites now point at it. ⚖️ **The 24-line pre-fetch block was
  the one worth slowing down on.** Its history half resolved to **D231** for the
  contiguity ruling but its measurements did not: `73.9%` and the 159-of-160
  chunk skip live under **T24 Layer 1** in `docs/open-work-inventory-2026-08-15.md`
  and `docs/t24-t5-diagnosis-2026-08-14.md`, both tracked, so the pointer names
  T24 as well as D231. Pointing at D231 alone would have been mode 1 done
  carelessly: the citation resolves, and the numbers it was carrying do not.
  📊 Gates: token identity **5,351 tokens, 3 differ, all STRING**, each at a
  docstring position with the non-docstring multiset identical; citation
  multiset gains `D449` twice and `D231` twice and loses nothing; every marker
  drop cleared against D231 (`7 days`, `9.32`, `1.90`, `60.0`, `71.8`, `2,940`)
  or T24 (`73.9`, `159`, `LIMIT 1`); ruff `--no-cache` clean, `vale_changed` 0,
  **75 passed** across the four backfill test files. ⚠️ **`tests/backfill/` does
  not exist** and the retired NEXT below asked for it: the suite is
  `tests/test_backfill_orchestrator.py`, `tests/test_bar_open_edge.py`,
  `tests/test_coverage_audit.py` and `tests/test_replay_seeder.py`, all of which
  import through `booksmart.backfill.__init__`, which is why clobbering this one
  file took all four out at collection
- `dc0d331a` `tasks/lessons.md`: the scratch-tool overwrite that destroyed
  `backfill/orchestrator.py` mid-sweep. Not a budget step, but it happened
  inside one and the detection path is reusable: a concurrent full suite is a
  second reader of a tree being mutated, so its four collection errors were an
  artefact to void rather than a regression to triage
- `65e7f5fc` `tests/test_es_nq_products.py`, **59 lines over across 5 regions
  to zero**, 678 to 613 lines. Five test docstrings, no comment blocks, so this
  is the first file where rule 6 did the work: the four guard names already say
  what each pins, and what the docstrings owed was the reason a ratio is pinned
  rather than a value. 🔑 **A FIFTH citation failure mode, and it is the first
  one that makes the comment WRONG rather than merely long: a citation that
  resolves, to a record that has since withdrawn what the comment says.**
  `test_es_min_cluster_volume_shares_nqs_depth_ladder` argued that two
  independent methods converge on 45 and "agreeing to 1% is the evidence".
  **D315** measured that pair coming apart on 2026-08-20: the ES/NQ leg held at
  3.06 where the ES/GC L1-touch leg went 9.112 to 17.28, which would imply 86.
  D149 and D162 both still resolve, so modes 1 to 4 all pass it and so does the
  citation multiset diff. What caught it was reading the record rather than
  confirming it exists, which is the same discipline mode 4 needs and the reason
  that step cannot be skipped once a file looks clean. ⚖️ **Not a mode 2**: D315
  names the test by name but restates every figure itself, so the record is
  whole without the docstring. 📊 Gates: token identity **2,929 tokens, 5 differ,
  all STRING**, non-docstring multiset identical, so the five assertion messages
  that carry the operational half are untouched; citation multiset gains `D168`
  and `D315` and loses one of nine `D149` mentions; every marker drop cleared
  against D149, D162, D168, D315, `docs/es-calibration-plan.md` or
  `docs/market-dynamics-ledger.md`, except `16.7x` and `33.3x`, which are
  500/30 and 500/15 with both operands in the rows; ruff `--no-cache` clean,
  `vale_changed` no changed Markdown, **54 passed**. ✅ **Every line-number
  citation is gone** (`main.py:1915`, `config.py:561`, `config.py:618`,
  `dynamics.py:257`, `clustering.py:448`) and replaced by the identifier, per
  AGENTS.md on anchoring


**Wave 3 pivot, 2026-08-27.** Operator asked "sonnet at what effort?", then
switched the session to Sonnet 5 / medium and said "continue with phase A,
stop before phase B" — Wave 3 (docstrings over 15 lines, 369 of them) is
split into **Lane A** (no record marker, mechanical trim, this session /
Sonnet) and **Lane B** (record-bearing, judgement, stays on Opus/high). The
`tests/test_journal_ingest.py` NEXT above is Wave 2's queue and is paused,
not abandoned; resume it after Lane A closes out.

- `c3ae8d9f` five Lane A files: `probe_heatmap_weekend.py`,
  `ingest_journal.py`, `options/feeds/replay_feed.py`, `signals/bias_tracker.py`
  (two sites), `indicators/liquidity/grid.py`. 135 lines out, 47 in.
  ⚠️ **The lane classifier regex had two bugs**, both caught by hand-reading
  files before collapsing them, not by the script: `D\d{2,}`/`#\d{2,}`
  required two digits and missed `D8` (`tests/test_contract_state.py`,
  correctly escalated out of Lane A), and the marker set had no `study`/
  `section`/`F\d`/`.md`/`plan`/`register`/`ledger` terms, which let
  `probe_mbp_snapshot_depth.py` (cites "study section 35/38.2", F3) and
  `scripts/extract_loading_fixture.py` (186-episode census, 82% synthetic
  contamination, a 35-hour data hole, all uncited) through. Both escalated,
  neither collapsed. Regex widened in the scratch classifier only — no
  tracked file changed. **First commit attempt also undershot the gate on
  three of the five**: my own line-count check passed but the pre-commit
  hook's `comment_budget.py` (the actual gate) refused at 18/17/17 lines
  added against the 15 cap on `probe_heatmap_weekend.py`,
  `liquidity/grid.py` and `bias_tracker.py:856` — trimmed a second pass to
  clear it. Token identity, `docstr_check`, citation-multiset diff all clean;
  248 passed on the touched-module test slice.
- `86c84d11` eight more Lane A files: `ai/specialists/adapters.py:370`,
  `ai/specialists/runtime.py:1`, `scripts/probe_mbo_book.py:1`,
  `signals/product_scope.py:1`, `journal/parser.py:1`,
  `indicators/delta/tracker.py:630`, `indicators/absorption/detector.py:1`,
  `scripts/e2e_bridge_test.py:2`. All eight needed a second trim pass past my
  own visual count before `comment_budget.regions()` confirmed 15 or fewer —
  same undershoot as `c3ae8d9f`, now the standing discipline rather than a
  one-off: verify every trim against the region calculation, never the read.
  Excluded from this batch: `tests/episodes/test_loading.py` and
  `tests/episodes/test_episode_runner.py` (both carry a `2026-08-27` commit
  from the other session, i.e. today — LATE, not mine to touch). Token
  identity, `docstr_check`, citation-multiset diff all clean; 723 passed, 1
  skipped on the touched-module test slice.

⚠️ **The NEXT below this line, as first written, named
`tests/test_compose_rollout_flags.py:1` and `src/booksmart/core/types.py:587`
as the next candidates — both wrong.** They were stale entries from a
pre-regex-fix snapshot; after the classifier's two bugs were fixed (see
`c3ae8d9f`'s entry above), both dropped out of Lane A on re-scan.
Hand-reading `test_compose_rollout_flags.py` confirms why: it cites "A4 step
5", "C3 steps 12 and 13" and "opus F2", none of which the classifier caught
before the widen. Neither file was touched under either NEXT.

- `92c0a260` three more Lane A files off that list: `options/uoa/detector.py:92`
  (class docstring, boilerplate usage example collapsed to one sentence),
  `signals/trigger.py:1` (module docstring, priority-order list and three
  example outputs condensed to one paragraph with a single example),
  `options/uoa/types.py:53` (`UOAEvent` Attributes block, dropped to the
  three fields not obvious from name+type — `symbol`'s format, `delta`'s
  absolute-value convention, `volume_vs_adv`'s multiple). **Three other
  candidates from the same list were escalated, not collapsed**:
  `journal/ingest.py:1` (why step 3 duplicates step 5, why step 7 deletes —
  genuine uncited design reasoning), `core/contract_calendar.py:356` (the
  leading-zero symbol collision this raises on), `core/booksmart_data.py:1`
  (degraded-mode contract and the `schema_translate_map` test shim) — all
  three are judgement calls on what the docstring is the only record of, not
  mechanical restatement. Token identity, `docstr_check`, citation-multiset
  diff all clean; 344 passed, 1 skipped on the touched-module test slice.
  ⚠️ **These three files carry OTHER over-cap regions not in this batch**
  (`detector.py` has five more, `types.py` a second docstring at :153,
  `contract_calendar.py` two more at :556 and :666) — only the sites named
  in the NEXT list were touched; the rest will surface on the next re-scan.

- `0bb04afb` five more Lane A files: `signals/attempts.py:241` (summarize
  docstring, the return-shape JSON block condensed to a one-line key list),
  `scripts/reconnection_drill.py:2` and `scripts/rithmic_mbo_check.py:2`
  (script-header boilerplate: usage/env/exit-code lists condensed to
  prose), `core/active_instrument.py:1` (resolution-tier list and auto-roll
  wiring condensed, two trim passes needed to clear the cap),
  `scripts/probe_liquidity_cob.py:1` (diagnostic bullet list condensed to
  prose, usage block kept verbatim). Two more candidates from the same scan
  were escalated instead: `tests/test_session_profile.py:1` (docstring
  cites GAP-1/Δ4, both of which resolve elsewhere in `docs/`/`tasks/` —
  needs the citation read before a collapse, not a mechanical one) and
  `tests/scripts/test_complexity_tools_bom.py:1` (names two specific files
  with a real BOM defect and the two failure modes it causes — a measured
  finding, not restatement). `tests/episodes/test_break_accept.py` was also
  skipped, staying inside the episodes-directory exclusion though it carries
  no same-day commit itself. Token identity, `docstr_check`, citation-multiset
  diff all clean; 138 passed on the touched-module test slice (the three
  scripts carry no direct test coverage; ruff and identity checks stand in).

**NEXT** Continue Wave 3 Lane A. Re-derive the candidate list rather than
trust any count written here — read every file before trimming. **Read every
file before collapsing it** — the guard that caught D8 and the study-section
citations is manual reading, not the pre-filter; treat the list as
candidates, not a cleared queue. **Stop and escalate rather than process**
anything carrying a citation, a bare measured number, or genuine derivation
the docstring is the only record of — do not begin Lane B work under this
instruction.

- `e808bd2b` four more Lane A files: `options/uoa/types.py:86`
  (`OptionTrade` Attributes block dropped to the one non-obvious field,
  `contract_multiplier`), `tests/test_absorption_persistence.py:1` (the two
  test concerns and the closure-cannot-be-imported constraint condensed to
  one paragraph), `indicators/absorption/config.py:1` (the outcome ladder
  duplicated `detector.py`'s own docstring almost verbatim — replaced with a
  pointer at `.detector` instead of restating it, which is the delegating
  case going the RIGHT direction: the fuller copy already exists in code,
  not in a record, so pointing at it loses nothing), `scripts/
  backfill_minute_bars.py:2` (HISTORY_PLANT/operator-script header, two trim
  passes to clear the cap). Four more candidates from the same scan were
  escalated instead: `options/feeds/config.py:359` (non-obvious weekly vs
  monthly option-symbol root families), `news/store.py:185` (why
  `DO UPDATE` isn't used — a concurrency-arbitration constraint),
  `indicators/delta/tracker.py:189` (cites **DLT.3**, a real
  `tasks/signal-redesign-*` reference), `indicators/absorption/
  flow_absorption.py:1` (dense uncited threshold/state-machine detail, the
  sole record of the mechanism). Token identity, `docstr_check`,
  citation-multiset diff all clean; 503 passed, 1 skipped on the
  touched-module test slice.

- `d8e790f8` closed a stale claim: `scripts/ingest_journal.py:1` had been
  logged as trimmed to 15 lines in an earlier Lane A batch but was still 20
  on disk (the same visual-miscount failure mode as `absorption/detector.py`
  and `active_instrument.py` above). Re-trimmed the rest of the way to 15,
  verified against `comment_budget.regions()` rather than by eye this time.
  Token identity and citation diffs both empty; ruff clean.

- `35e0ca08` nine more Lane A files: `options/types.py:20` (`OptionQuote`
  Attributes cut to the four non-obvious fields), `scripts/
  verify_uoa_live.py:2` and `scripts/test_pipeline_routing.py:1`
  (script-header boilerplate condensed), `tests/test_bias_tracker_stateful.py:1`
  (module docstring duplicated `BiasStatusTracker`'s own class docstring
  almost verbatim — replaced with a pointer, the delegating-pointer-going-
  right-direction case again), `options/uoa/signal_provider.py:62`
  (responsibilities list and usage example collapsed to one sentence),
  `tests/integration/test_options_pipeline.py:1` (two duplicate lists
  collapsed to one), `websocket/depth_streamer.py:40` (wire-format example
  kept but reflowed), `signals/outcomes.py:51` (return-shape dict kept as
  prose, the non-obvious tier-averaging clause preserved), `options/feeds/
  config.py:335` (format string plus one example, Args/Returns dropped as
  fully derivable). Nine more candidates from the same scan were escalated
  instead: both `tests/websocket/test_heat_stream.py` sites (cite M1/M3/M4
  bug-narrative markers), `indicators/delta/tracker.py:76`
  (`window_fill_pct` semantics and the `now_epoch` default trap),
  `tests/test_roll_gate.py:439` (mutation-testing property reasoning),
  `tests/options/test_zero_gamma_profile.py:1` (cites "the WP shared
  contracts" plus a dense gamma-profile derivation),
  `ai/specialists/adapters.py:175` (cites "the review's false-confluence
  finding"), `indicators/delta/vol_regime.py:1` (three-axis orthogonality
  and calibration-methodology reasoning), `tests/test_specialist_live_runtime.py:373`
  and `tests/test_bias_tracker.py:1` (cite "the council found... twice
  already" / "CRB overhaul, Contracts 1/2/5"), `tests/ai/test_mech_candidate.py:84`
  (harness trap: swallowed exceptions vs NO_SIGNAL/veto interaction),
  `telegram/bot.py:311` (send-choke-point and per-call-site design
  rationale), `signals/bias_tracker.py:164` (`DirectionalWatch`'s
  None-as-armed-signal convention), `feeds/bars/repository.py:272`
  (volume-race contract selection and the two-query `sources` filtering
  trap), `feeds/bars/feed.py:1` (ssboe end-of-interval vs opening-edge
  timestamp convention), `ai/specialists/runtime.py:637` (bug-fix
  rationale for the multi-field state digest). Token identity,
  `docstr_check`, citation-multiset diff all clean; 428 passed, 2 skipped
  on the touched-module test slice.

- `1463f715` three more Lane A files: `scripts/probe_history_depth.py:2`
  (six-item Phase-0 check list condensed to one sentence), `tests/
  integration/test_uoa_pipeline.py:1` (the same duplicate-list pattern as
  `test_options_pipeline.py` above, collapsed to one sentence),
  `options/uoa/types.py:138` (`UOASummary` Attributes cut to the two
  non-obvious fields). Nine candidates from the same scan were escalated
  instead: `ai/specialists/contract.py:1` (cites "the 0.5 shared-level
  contract extension" and "fusion 1.5-weight math"),
  `tests/test_tape_persistence_guard.py:361` (false-alarm paging bug and
  an axis re-basing history), `tests/test_svi.py:1649` (mutation-property
  worked example), `tests/test_level_grid.py:1` (cites **LIQ.3**),
  `tests/ai/test_orchestrator_lifecycle.py:1` (cites "Phase C" plus
  stop-first-tie and publish_sync scheduling detail),
  `indicators/delta/reward.py:134` (why `delta_state` deliberately does
  not share a gate with `axis_r_verdict`),
  `ai/specialists/adapters.py:665` (cites "the double-report the review
  flagged"), `ai/providers.py:133` (DeepSeek's undocumented "none" 400
  and its max-mapping asymmetry vs OpenRouter — a measured API quirk with
  no other record). Token identity, `docstr_check`, citation-multiset diff
  all clean; 261 passed, 1 skipped on the touched-module test slice.

**Wave 3 Lane A is exhausted as of `62f6a7c4`.** Re-running `w3a_list2.py`
(excluding `tests/episodes/`) returns 32 candidates and every one of them was
already read and escalated to Lane B earlier in this session — the list has
had no untouched Lane A entry since the three-file batch above. Full
escalation roster, 24 files: `journal/ingest.py`, `core/contract_calendar.py`,
`core/booksmart_data.py`, `tests/ai/test_mech_dimensions_large_trades.py`,
`tests/test_session_profile.py`, `tests/scripts/test_complexity_tools_bom.py`,
`options/feeds/config.py`, `news/store.py`, `indicators/delta/tracker.py`
(both sites), `indicators/absorption/flow_absorption.py`, both
`tests/websocket/test_heat_stream.py` sites, `tests/test_roll_gate.py`,
`tests/options/test_zero_gamma_profile.py`, `indicators/delta/vol_regime.py`,
`ai/specialists/adapters.py` (both sites), `tests/test_specialist_live_runtime.py`,
`tests/test_bias_tracker.py`, `tests/ai/test_mech_candidate.py`,
`telegram/bot.py`, `signals/bias_tracker.py`, `feeds/bars/repository.py`,
`feeds/bars/feed.py`, `ai/specialists/runtime.py`, `ai/specialists/contract.py`,
`tests/test_tape_persistence_guard.py`, `tests/test_svi.py`,
`tests/test_level_grid.py`, `tests/ai/test_orchestrator_lifecycle.py`,
`indicators/delta/reward.py`, `ai/providers.py`. **These are queued for Wave
3 Lane B (Opus/high, judgement work), not touched under this instruction.**

**Retired NEXT, kept because the choice it offered was taken.** It read:
*"Wave 3 Lane A has no further work outside `tests/episodes/` ... The
remaining choices are: (a) start Wave 3 Lane B on the 24-file roster above,
which needs the operator's go-ahead ... or (b) resume Wave 2 (pointer swaps)
... Do not begin Lane B work without that go-ahead."* The operator switched
the session to Opus 5 (1M context) at `high` effort and said continue, which
is option (a). Wave 2 stays paused.

- ✅ **DONE `5d9d96d2` — Wave 3 Lane B, first batch, six files, +72/-116.**
  Every one carries genuine design reasoning or an external citation, so each
  is rewritten as tighter prose that keeps every claim rather than being
  collapsed to a pointer. That is the Lane B judgement rule: relocation to a
  register is for content that belongs in a register, and a docstring only a
  few lines over that documents a trap in the code below is not that.
  `journal/ingest.py` 24→15 (both bug-derived rationales kept: why the
  timezone check runs ahead of the symbol-map seed, and why deriving positions
  deletes as well as writes); `core/contract_calendar.py:356` 23→15, two
  passes, the first landing at 16 (kept the `as_of` ambiguity, the
  raise-rather-than-guess call, and the **leading-zero trap** where `int("06")`
  is 6 so `"GCZ06"` would resolve silently to the real December 2026
  contract); `core/booksmart_data.py` 23→15 (separate-engine rationale, the
  locked degraded mode, why the sqlite shims exist; dropped the explicit type
  list, which the shims below show); `tests/ai/test_mech_dimensions_large_trades.py`
  22→15; `tests/test_session_profile.py` 21→15 (GAP-1, Δ4, WP0 and the
  zero-valued-thread-id distinction all kept);
  `tests/scripts/test_complexity_tools_bom.py` 21→15.
  Two citation checks worth recording, both discriminations the five-mode list
  exists to force. The large-trades docstring's *"feasibility audit §6"* is
  **mode 1, resolved**: `docs/mech-dimension-feasibility.md` carries §6 at line
  341 and the exact amendment at line 400 (*"An unadjudicable print DEFERS,
  degraded, with its own `failure_class`"*), so the docstring now names the
  file rather than the phrase; and the delegating record this plan flags at
  that document's `:113` was read and is about svi/D445, **not** this test, so
  no mode-2 hazard. The BOM test is **mode 4 with a near miss**: D437
  (`docs/work-inventory.md:466`) covers the same root cause, `ast.parse`
  rejecting U+FEFF, and the same false-CLEAN-is-the-dangerous-direction
  insight, but in `scripts/comment_budget.py` and **not** in this tool pair, so
  citing it would have pointed at a record that does not hold the claim. The
  two tool-specific failure shapes stay in the docstring. Rule 4's
  write-the-record clause did not fire because nothing was being deleted.
  Gates: ruff `--no-cache` clean; 6× `token_identity --allow 1` all
  `1 differ, all STRING`; `LOST {} GAINED {}`; `docstr_check` ALL OK; 188
  passed on the four touched test files, 97 passed on the
  calendar/booksmart_data/contract_state/roll_gate slice.

⚠️ **The "24-file roster" above is NOT the Lane B scope, and this plan carried
that error into its own NEXT. Measured against `comment_budget.regions()` on
2026-08-29: the true Lane B set is 287 docstrings / 2,589 lines over.** The
roster is the *residue of the Lane A scanner*, and `w3a_list2.py:29` is why —
`if REC.search(body): continue` **discards every record-bearing docstring
before it can be listed**, since that scanner's whole job was to find the
mechanical ones. So the 24 files are the entries that looked mechanical to the
regex and turned out on reading not to be. They are a high-confidence subset of
Lane B, not its extent. The tell that something was missing was cheap and was
nearly skipped: a `regions()` check on `core/contract_calendar.py` returned
over-cap sites at `:548` (25 lines) and `:658` (17) that the Lane A scanner had
never printed. Full list at `scratchpad/w3b_list.txt` via `w3b_list.py`, which
is `w3a_list2.py` with the `REC` filter removed and `tests/episodes/` added to
the exclusions.

🔑 **And the shape of that 287 changes what Lane B should mean, so read it
before working the list.** The worst entries are not application code:
`alembic/versions/` supplies 24 of the top 60, headed by
`0037_minute_bars_opening_edge.py` at 69 lines over, and `scripts/probe_*.py`
supplies most of the rest. Both are append-only historical artifacts —
AGENTS.md protects the migration chain explicitly ("migrations accumulate by
design") — and the gate is forward-only and scores **added** lines, so neither
is ever re-scored by anything. Trimming them is churn on immutable records with
no gate benefit. That is a scope question whose answer is a plan a human reads,
so it goes to the operator rather than being settled here.

- ✅ **DONE `6c9d266d` — Wave 3 Lane B, second batch, five files, +80/-111**, and
  the citations are the substance. `indicators/delta/tracker.py:189` cited a bare
  `DLT.3`, which **resolves** as `Q-DLT.3` in
  `tasks/signal-redesign-answers-explained-2026-08-22.md:444` ("Firmness on the
  card, and over which window?"), so the docstring now carries the register's own
  `Q-` form and the identifier greps to exactly one row. Both
  `tests/websocket/test_heat_stream.py` sites cited bare `M1`, `M3` and `M4`, which
  **resolve** to `docs/heatmap-poc-phase-2-council-opus.md:220`, `:301` and `:329`,
  with closure recorded at `docs/heatmap-poc-phase-2-final-opus.md:98-101`. ⚠️ **But
  a bare `Mn` does not resolve on its own here: at least four review documents use
  an `Mn` namespace** (`heatmap-poc-plan.md`, `book-persistence-plan-council-2-review.md`,
  `absorption-sweep-council-2026-08-25.md`, `bias-surface-l2-review.md`), several
  with an `M1` about something else entirely. Both docstrings now name the file.
  Sizes: `options/feeds/config.py:345` 20→15 (the `Args` block went, since the three
  worked examples above it already carry the shape), `news/store.py:185` 20→15 (the
  `DO UPDATE` rowcount trap kept in full, because it is the reason the losing path
  is a second statement), `tracker.py:189` 20→15, `tracker.py:76` 19→15,
  `absorption/flow_absorption.py` 20→15, `test_heat_stream.py:103` 19→15 and `:284`
  18→15. Gates all clean; 820 passed, 2 skipped.

- ✅ **DONE `5e02ccf9` — Wave 3 Lane B, third batch, four files, +44/-57. First
  DANGLING citation of Wave 3, which is mode 3 of the five.**
  `tests/options/test_zero_gamma_profile.py` attributed its contract to *"per the WP
  shared contracts"*, and **nothing resolves it**: no WP plan, sprint document or
  work-inventory row carries a zero-gamma contract, and the three `shared contract`
  hits under `docs/` are a frontend plan, an archived rules pointer and a template.
  So the docstring's own text is the only record of what the profile builder
  guarantees. Every claim stays and only the pointer goes, replaced by what is true.
  18→15. 🔑 **The general lesson, and it is the one mode the multiset diff cannot
  see: a citation phrased as a category rather than an identifier ("the WP shared
  contracts", "the review", "the audit") is not checkable, so it reads as provenance
  while carrying none.** `cit.py` matched nothing here in either direction, because
  there is no identifier in the string at all. Also: `tests/test_roll_gate.py:439`
  18→14, `indicators/delta/vol_regime.py` 18→15, `ai/specialists/adapters.py:175`
  18→15. Gates clean; 814 passed.

**NEXT** Continue Wave 3 Lane B on the 24-file roster above, which is the read and
classified subset. Fifteen of it are now done; the next unstarted entry is
`tests/test_specialist_live_runtime.py:373`, then `tests/test_bias_tracker.py:1`,
`tests/ai/test_mech_candidate.py:84`, `telegram/bot.py:311`,
`signals/bias_tracker.py:164`, `feeds/bars/repository.py:272`, `feeds/bars/feed.py:1`,
`ai/specialists/runtime.py:637`, `ai/specialists/contract.py:1`,
`tests/test_tape_persistence_guard.py:361`, `tests/test_svi.py:1649`,
`tests/test_level_grid.py:1`, `tests/ai/test_orchestrator_lifecycle.py:1`,
`indicators/delta/reward.py:134`, `ai/specialists/adapters.py:665`,
`ai/providers.py:133`. ⛔ **Do NOT start on the wider 287 until the operator has
ruled on whether `alembic/versions/` and the one-off `scripts/probe_*.py` are in
scope**; the recommendation put to them is that both are out, on the forward-only
argument above. Re-derive the list with
`PYTHONPATH=scripts python scratchpad/w3b_list.py` rather than differencing.
`tests/episodes/` stays excluded (the other session's active ground; re-check it for
a same-day commit before touching anything there). Wave 2 (pointer swaps) is still
paused behind Wave 3.

🔑 **Two working notes for whoever resumes this, both of which cost real time today.**
First, **the docstring overhead is 3 lines, not 5**: a test or module docstring's
first line is part of its first paragraph, so the fixed cost is the blank lines plus
the closing `"""`, and budgeting for a separate summary line silently loses one
usable line per site. Second, **pre-compute the wrap** with
`textwrap.wrap(paragraph, width=94, break_on_hyphens=False)` in a throwaway
`python -c` before applying the `Edit`, then check with `comment_budget.regions()`
after. Five of today's sites landed at 16 on a first pass that had been counted by
eye. `break_on_hyphens=False` matters, since the default splits `back-compat` across
a line and mis-states the count.

**Backlog after `65e7f5fc`, re-derived rather than differenced: 379 files /
5,231 lines over** (excluding `docs/`, `tasks/`, `frontend/`, `graphify-out/`).
Wave 3 Lane A is a subset of this backlog, not additional to it.
Worst first, LATE pair omitted:
`alembic/versions/0037_minute_bars_opening_edge.py` 70/2,
`tests/heatmap/test_sampler.py` 65/14,
`episodes/detectors/stop_run_reclaim.py` 62/9, `indicators/delta/tracker.py`
61/14, `tests/heatmap/test_store_wiring.py`
57/11, `journal/positions.py` 56/1, `websocket/serializers.py` 54/12,
`scripts/extract_loading_fixture.py` 50/3,
`indicators/volume_profile/config.py` 49/4, `tests/test_journal_ingest.py`
48/20, `scripts/score_episode_outcomes.py` 48/5,
`ai/specialists/runtime.py` 47/12, `ai/specialists/registry.py` 46/8.

⚠️ **`journal/positions.py` is 56 over in ONE region and
`alembic/versions/0037_minute_bars_opening_edge.py` is 70 over in two, so
neither is a sweep**: a single 71-line docstring is one editorial judgement
about what the file is for, and the alembic pair sit in a migration, which is
the one place AGENTS.md says accumulates by design. Take them deliberately, not
in a batch with the rest. That is why the top of the list is skipped for
`signals/geometry.py`, which is a normal nine-region sweep.

**Five citation failure modes now, and the survey has to test for all five.**
(1) A resolved citation, the common case, collapse to a pointer. (2) A
**delegating record**, where a document points INTO the comment, so collapsing
deletes the record's own content: three found, `docs/work-inventory.md`'s dark
branches row, `docs/mech-dimension-feasibility.md:113`, and
`tasks/gc-options-dark-2026-08-20.md:170`. (3) A **dangling citation**, pointing
OUT at a file that does not exist: `specialist-tokenization.md`, found because
the marker grep showed it going to zero and a `find` returned nothing. (4) **No
record at all**, which is rule 4's second clause and means WRITE one first
(D445). (5) A **superseded citation**, which resolves to a record that has since
withdrawn what the comment says: found in `tests/test_es_nq_products.py`, where
a docstring argued a two-method convergence that **D315** had measured coming
apart six days earlier. 🔑 **Only mode 1 is visible in the citation multiset
diff.** Modes 2 to 5 all pass it. Modes 2 and 3 need the separate marker grep,
and modes 4 and 5 need the record READ rather than confirmed to exist. ⚠️ **Mode
5 is the only one that makes the comment wrong rather than merely long**, so it
is the one that has to be fixed even where the region is already inside budget.

**Retired NEXT, kept for the delegating-record hazard.** It read:
`options/engine.py`, 77 over across 27 regions. See its DONE entry for the two
negative citation checks, which are the reusable half.

**Retired NEXT, kept for the rule-4 hazard note, which held.** It read:
`signals/repository.py`, 100 over across 18 regions, whose only citation was
`S12`. ⚠️ **Read a near-empty citation survey as a rule-4 HAZARD rather than as
a convenience**: with no records to point at, a collapse either keeps the
content in three lines or WRITES a record, and the cheap wrong move is to delete
the knowledge instead. That is exactly what happened on the 2.2%/57.9% figure,
and the answer was to keep it inline.

⚠️ **A cp1252 crash will bite any inline probe over these files.** Printing a
region list that contains a box-drawing separator (`# -- ... --`, or the
`# ──` form `nats_feed.py` used) dies on
`'charmap' codec can't encode`. Write the probe's output with
`io.open(path, 'w', encoding='utf-8')` INSIDE the script; a shell `>` redirect
is cp1252 too and does not help.

**Retired NEXT, kept for the collision warning, which generalises.** It read:
`feeds/nats_feed.py`, 100 over across 21 regions. ⚠️ **`D1` at `:106` is NOT
`docs/work-inventory.md`'s D1 and this is the exact collision AGENTS.md warns
about.** The work-inventory D1 is the SVI clock threshold, 600s to 1800s, and
has nothing to do with MBP frames. The one meant there is
`docs/heatmap-architecture-decisions.md:1229`, a local namespace, whose row is
the empty-snapshot filter. `ddia-154`'s own `D1` to `D4` are a THIRD namespace.
**So cite the file and not the bare number.** Its `D4` is still open and was not
touched by the collapse: `6e5a747` added `_empty_mbp_discards` and exposed it in
neither `get_status()` nor `system_metrics`, so the question it was built to
answer is still unanswerable from production.

**Retired NEXT, kept because two of its three warnings generalise.** It read:
`heatmap/sampler.py`: **113 lines over across 21 regions** (20 blocks
and one 23-line docstring at `:243`), 588 lines. A 24-line collapse already
landed here in `d2f1dcfb`, so this is the rest of the file. The docstring means
the token-identity check needs `--allow 1` plus the AST docstring-position
confirmation, the way `499af109` ran it.

**Citation survey DONE, and every record it cites is TRACKED**, so unlike the
last file this one needs no `.gitignore` work: `A-Dnn` (497 mentions) is
`tasks/book-persistence-plan.md`; POC `Dnn` is `docs/heatmap-poc-plan.md`;
council `N`/`M`/`B` is `docs/heatmap-poc-phase-2-council-opus.md`; re-review `F`
is `docs/heatmap-poc-phase-2-rereview-opus.md`; `N4`'s live confirmation is
`tasks/heatmap-phase-2-2026-08-21.md`; and the single `D305` is a real
`docs/work-inventory.md` row. Rule 4's clause still binds on CONTENT: each row
has to say what the comment says before the comment collapses onto it.

⚠️ **The survey trap on this file: every decision citation is prefixed `A-D`,
not bare `Dnnn`.** A regex matching `\bD\d+\b` strips the `A-` and reports `D3`,
`D5`, `D25`, which then collide with a dozen unrelated local namespaces across
`docs/`. That is a survey artifact, not an unresolved citation. Match `A-D\d+`.

🔑 **The M5 block at `:220` carries a measured 36.6% CPU figure and it
RESOLVES**, at `docs/heatmap-poc-phase-2-council-opus.md:362-363` in full,
"5,712.6 ms of 15,624.2 ms, 36.6% of the sampler's CPU"; `:373` holds the
block's second paragraph too, the reason the mutant is not a licence to apply
the fix. So it collapses to one line plus `M5` with both halves surviving.
Blocks that look like they EARN their three lines, the shape `0fcb1c73` found:
`__init__`'s `interval_ms` guard (`:95`, 20 lines), whose "the message names the
SETTING and not this parameter" reasoning is a misuse warning sitting where the
mistake would be made, and `_RESYNC_DRIFT_MS` (`:172`), which is a calibration
line plus a pointer.

⚠️ **A false negative I produced surveying this file, and it is a new instrument
trap.** My first pass grepped for the 36.6% figure, took `| head -6`, saw six
unrelated hits and was one keystroke from recording "no record holds this, drop
the number". Results come back path-sorted and the owning document sorts after
`docs/archive/`, `docs/conditioner-sweep-report.md` and `docs/documentation/`,
so the truncation took exactly the hit that mattered. **Never truncate a search
whose output is going to become a NEGATIVE claim**: use `-c`, or `-l`, or no
limit. Had I acted on it, rule 4's clause would have deleted a measured figure
that had a record all along. Full record in `tasks/lessons.md`, 2026-08-27.

Then the rest of wave 2, the remaining chunks, worked
worst-first from `<scratch>/wave2_sites.json` (regenerate with
`<scratch>/wave2_scan.py`; the marker key in that JSON is `marks`, not
`markers`). ⚠️ **Read the scanner's own printed "wave 2 split", never a tally
you write yourself over the JSON.** Wave 2 is the chunks carrying a record
marker, so `marks` non-empty; the **1,018 chunks with no marker at all are wave
3 or wave 4** and must not be added in. Doing exactly that on 2026-08-26 turned
541 chunks into 1,559 and 4,420 lines into 8,119, which reads as the cleanup
having gone backwards. Two halves, and they cost very different amounts. The
cheap half is **137 chunks / 814 lines that already cite a `Dnnn`**: confirm the
row says
what the comment says, then collapse the comment to one line plus the citation.
The expensive half is **372 chunks / 3,168 lines that carry a record but cite
nothing**, where rule 4's clause binds and the record must be located or
WRITTEN first, in the same commit. One path-scoped commit per subsystem,
`python -m ruff check --no-cache src scripts tests`,
`python scripts/comment_budget.py` and `python scripts/vale_changed.py` each
time. The token-identity check still applies to any pure deletion; a docstring
move must allow exactly ONE differing token, because a docstring is a STRING
token where a comment is not; a comment that is rewritten rather than deleted is
covered by neither and needs the suite. ⚠️ **And `vale_changed` is NOT one of
the three gates on a Python-only commit; see the `0fcb1c73` entry.** It binds
`*.md` and four `docs/` subtrees and nothing else, so on a `.py` file it returns
0 whatever the file contains. Keep running it, because a wave-2 commit usually
carries a record edit too, and that half is real. Worst files by TOTAL over-budget lines, re-derived from the whole-tree scanner
after `fusion.py`, with the two finished ones struck through at zero:
~~`config.py` 128 across 30 regions~~, ~~`websocket/server.py`
123/34~~, `episodes/runner.py` 116/21,
~~`tests/ai/test_fusion_flow_collapse.py` 115/13~~,
~~`heatmap/sampler.py` 113/21~~, ~~`websocket/history_api.py` 108/23~~,
~~`feeds/nats_feed.py` 100/21~~, ~~`signals/repository.py` 100/18~~,
~~`signals/emission.py` 93/8~~, `tests/episodes/test_episode_runner.py` 91/17.
⚠️ **`episodes/runner.py` and `tests/episodes/test_episode_runner.py` are the
files the OTHER session is working in right now**, which is what produced this
pass's two false failures. Take them late, or check `git log` for their last
commit before starting one.

🔑 **What a survey is FOR, learned on `websocket/server.py` and worth carrying
into every one after it.** The survey's job is to find the citations that do not
resolve, so rule 4's clause can be paid before the collapse starts. It is not a
census, it will miss cites, and on that file it missed the single `S3` among
three `S43`. So do not let it stand in for the mechanical check: run the
case-insensitive citation multiset diff of HEAD against the working tree at the
END of every collapse, which catches both a dropped cite and a renumbered one
without needing the survey to have been right.

🔑 **Three blocks on that file were kept AT the 3-line cap rather than cut to a
one-line pointer, and that is the shape to look for.** A block earns its three
lines when each line is a why the guarded statement cannot carry: the heat
mailbox filter (which slot, on the way out, after validation and not before),
the one-slot newest-wins mailbox (why not a bounded deque), and the
`bool`-is-an-`int`-subclass rejection in `_mark_restored`. Collapsing one of
those onto its citation would have deleted the knowledge, which rule 4's clause
exists to prevent in the other direction too.
⚠️ **`ai/mech_dimensions.py` led this list at 257 and `monitoring/service.py`
at 181, and both are now ZERO**, which is what a file costs: between them five
records written, two warnings relocated, one false claim corrected, and one
unverifiable figure dropped. Budget the expensive half accordingly. Largest
single chunks left: `scripts/extract_break_accept_fixture.py:1` at 85,
`scripts/extract_flow_absorption_fixture.py:1` at 69,
`scripts/extract_level_resolution_fixture.py:1` at 68 and
`scripts/report_dark_branches.py:2` at 68, all four module docstrings carrying a
date and a measurement, so they are the shape `4200154f` and `f406bcd4` handled:
move the provenance to a `docs/` record and leave a pointer.
⚠️ **19 `inspect.getsource` call sites sit across 11 test files, and the token
identity check cannot see any of them.** Measured 2026-08-26. Four are
`ast.parse(getsource(main_module))` (`test_delta_feed_gap.py:351`,
`test_flow_absorption.py:740`, `test_specialist_live_runtime.py:362` and
`:733`) and are harmless, because `ast` drops comments. The other fifteen match
substrings against raw source text, so a deleted comment is inside their blast
radius. Targets, which is the list to check a site against before touching it:
`main.main` (six sites), `LiquidityHeatmap.get_absorption_at_levels` (two), the
`dynamics` and `mech_directive` modules whole, `create_options_feed`,
`SignalGenerated`, and `MonitoringService._load_tape_age_seconds` /
`_collect_db_metric`. 🔑 **The failure direction that matters is the silent
one.** Deleting a comment can only REMOVE text, so an `assert X in src` breaks
loudly, while an `assert X not in src` that was passing on the code starts
passing for a second reason and the guard quietly stops being load-bearing. Run
the suite on any comment edit to those targets, and re-read the assertion's
sense rather than trusting green.
**DECIDED** Operator went with all four of my recommendations, so per D298 they
are mine: (1) section 2 as drafted plus the write-the-record-if-absent clause,
(2) the caps, (3) wave 4 becomes on-touch and is not scheduled, (4) sweep waves
1 to 3. Order is standard, gate, waves 1 and 2, wave 3.
⚠️ **The share cap moved from 30% to 50% and the block rule changed, both after
the gate was built and both because the original numbers came from the wrong
instrument.** The 30% was calibrated on comment tokens with docstrings left out;
scored by the gate the same corpus has a 34.5% median and 30% refuses 16 of the
last 23 commits with Python changes. And the share was justified as covering the
blank-line evasion, which is better fixed at its root: only a line of CODE now
ends a comment block. Both corrections are mine, and both are in D429.
⚠️ **Wave 1 found two things the plan had wrong, both recorded here rather than
quietly absorbed.** There is no commented-out code to speak of: the detector
returned 26 candidates and all but two were prose that happens to parse, and
the two real ones (a quoted CPython excerpt in `ai/orchestrator.py`, protobuf
field labels in `scripts/rithmic_proof_of_life.py`) are legitimate. And a
deleted comment can leave a blank-line run that ruff rejects, which is why the
rebuild also drops one flanking blank when a deleted run had a blank line on
both sides. A first attempt collapsed blank runs file-wide instead and removed
2,039 lines, most of them pre-existing formatting nobody asked me to touch.
**OPEN** Auto mode is still firing its shell-reads-and-`sed`-edits directive at
the top of every turn, and the operator ratified turning it off. Nothing in a
session can clear it, so it is theirs to switch. `Read`/`Edit` are being used
regardless, on the 2026-08-13 ruling that the project instructions override a
default; the risk of the directive being followed by a session that does not
notice the conflict is the reason this stays open.

Operator, 2026-08-26: *"Your comments are far too long, you are explaining
research methodology and entire motivations in comments. This is not good
software engineering practice - I want this to change, its bloating our code and
giving us LOC we really dont need."*

---

## 1. What is actually there

`src` + `scripts` + `tests`, measured 2026-08-26.

| | lines | share of tree |
|---|---:|---:|
| Python lines | 252,665 | |
| comment tokens | 19,639 | 7.8% |
| docstring lines | 34,148 | 13.5% |
| **combined** | **53,787** | **21.3%** |

Oversized chunks, defined as a comment block of 4+ consecutive lines or a
docstring of 20+ lines: **1,432 chunks, 16,210 lines, 6.4% of the tree.**

Every one of those lines was authored in 2026-07 or 2026-08. The repo has no
pre-agent history, so all of it is mine. The trend the operator noticed is real
and is accelerating:

| ISO week | lines | share |
|---|---:|---:|
| W28 | 3,282 | 19.9% |
| W29 | 960 | 5.8% |
| W30 | 1,338 | 8.1% |
| W31 | 932 | 5.7% |
| W32 | 1,370 | 8.3% |
| W33 | 2,752 | 16.7% |
| W34 | 3,196 | 19.4% |
| W35 (3 days) | 2,648 | 16.1% |

W33 to W35 is 52% of the whole bulk in the last three weeks, and W35 is the
highest daily rate in the repo's history.

**Half of it is a record, not a comment.** 7,928 of the 16,210 lines (49%) carry
a `Dnnn`, a date, or a measurement word. That is the shape of the defect: the
content is a decision log, an incident narrative or a calibration derivation
that has a home already, transcribed inline instead of cited.

Worst offenders:

| lines | site | what it is |
|---:|---|---|
| 263 | `tests/ai/test_prod_orchestrator_unchanged.py:225` | append-only changelog for golden hashes |
| 175 | `tests/ai/test_wp4_prompt_byte_identity.py:42` | same shape |
| 125 | `signals/construction.py:709` `_collect_value_edge_candidates` | docstring carrying a full review history |
| 58 | `ai/mech_dimensions.py:1158` | |
| 26 | `monitoring/service.py:187` | 26 comment lines for a 5-line dict, citing D351 which already holds it |
| 986 | `ai/orchestrator.py` (file total) | worst file |
| 600 | `main.py` (file total) | |

---

## 2. The standard, to be written into `AGENTS.md` Conventions

**A comment says what the code cannot say about itself. It is not the place for
the record of how the code came to be.**

1. **Default is no comment.** Prefer a better name, a named constant, or an
   extracted function. If the comment restates the code, delete it.
2. **Comment the non-obvious why, in one or two lines.** A constraint that is
   not visible locally, an ordering that looks wrong and is not, a workaround
   for an external bug.
3. **A calibrated number gets one line and a pointer.**
   `# 180s: 2.15x the worst self-recovering spike (D351).` The derivation, the
   incident and the alternatives ruled out live in `docs/work-inventory.md`.
4. **The record goes to the record.** Incident narratives, measurement tables,
   review history, regeneration changelogs and dated provenance go to
   `docs/work-inventory.md` (`Dnnn`), `docs/market-dynamics-ledger.md` (market
   facts) or `tasks/lessons.md` (how to work). The comment cites the identifier
   and stops.
5. **Docstrings: one-line summary, then `Args` / `Returns` / `Raises` only
   where they are not obvious from the signature.** No essay, no history, no
   review log.
6. **In tests, the test name carries the intent.** A test needing a paragraph
   to explain what it pins needs a better name, or the paragraph belongs in the
   plan file that asked for it.
7. **Budgets, because a rule with no number is not enforceable:** a comment
   block caps at **3** consecutive lines, a docstring at **15**, and a diff's
   comment share at **50%** once it adds more than 10 comment lines NET of
   what it deletes, so shrinking a comment is never refused. Only a
   line of code ends a block, so blank lines buy nothing. Over any of the
   three, the site carries `# budget: <one-line reason>` so the exception is
   visible in review rather than silent.

Calibration for those two numbers, from the same measurement:

| cap | blocks over | excess lines | share of comment bulk |
|---:|---:|---:|---:|
| 2 | 1,921 (25.6%) | 6,772 | 38.9% |
| **3** | **1,164 (15.5%)** | **4,851** | **27.9%** |
| 4 | 755 (10.1%) | 3,687 | 21.2% |

| cap | docstrings over | excess lines | share of docstring bulk |
|---:|---:|---:|---:|
| 10 | 877 (14.3%) | 7,566 | 22.2% |
| **15** | **422 (6.9%)** | **4,214** | **12.3%** |
| 20 | 234 (3.8%) | 2,507 | 7.3% |

15 rather than 10 for docstrings because a Google-style docstring for a
five-argument function is legitimately 10 to 12 lines, and a cap that fights
correct `Args:` blocks trains people to reach for the pragma.

**Not governed by this:** `# type: ignore`, `# noqa`, pragmas, and licence
headers. Plans, decision logs and task specs under `docs/` and `tasks/` keep
prose as they are; this rule is about code files only, the same split the
no-emoji ruling of 2026-08-16 already draws.

---

## 3. The gate, so it holds without me remembering

`scripts/comment_budget.py`, called from the existing
`scripts/hooks/pre-commit` (already installed via `core.hooksPath`, no new
install step). Same shape and same precedent as `scripts/vale_changed.py`.

**It scores ADDED lines only.** A block fails when the staged diff adds more
than 3 comment lines to it; a docstring fails when the diff adds more than 15
docstring lines. Touching one line of a legacy 20-line block passes. This is the
same forward-only property that makes `vale_changed.py` return 3 alerts where
bare Vale returns 196, and it is what keeps the gate from blocking the other
session on this working tree.

No cache, for the reason the ruff `--no-cache` note in AGENTS.md gives: a
mtime-keyed cache turns a silent false clean into the default failure mode.

A standalone `--range <base>..<head>` mode for checking a branch or a PR.

---

## 4. The cleanup, in waves, ordered by risk

Committed one path-scoped commit per wave per subsystem, because two sessions
share this tree and a 333-file sweep would collide.

**Wave 1, pure deletion, zero risk.** Comments that restate the code,
commented-out code, and the 236 decorative rule lines (`# ─────`, `# =====`).
No content moves anywhere.

**Wave 2, pointer swaps, the biggest win.** The 7,928 lines carrying a `Dnnn`,
a date or a measurement marker. Per site: confirm the record exists in
`docs/work-inventory.md`, move it there first if it does not, then collapse the
comment to one line plus the citation. Loses no knowledge. The two test-file
changelogs (438 lines between them) go to `docs/prompt-hash-provenance.md`.

**Wave 3, docstrings.** The 422 docstrings over 15 lines, cut to summary plus
`Args`/`Returns`. Body content that is a record follows wave 2's route.

**Wave 4, the remaining 8,282 "plain" lines.** Judgement per site: a genuinely
non-obvious why gets kept and shortened; narrative gets deleted. This is the
slowest wave and the one worth deferring or dropping. **Operator call.**

**Excluded from every wave, do not touch:**
- anything a test asserts on (check before editing a comment near a golden hash)
- `# type: ignore`, `# noqa`, ruff and mypy pragmas
- the `[tool.ruff.lint]` comments in `pyproject.toml`, which are a decision
  record on a config file, not code
- comments a recorded decision or an operator ruling deliberately put there
- pre-existing code I did not write, per AGENTS.md design principles

---

## 5. Verification

- **Waves 1 and 2 are provably behaviour-preserving.** They touch comments
  only, never docstrings, so the tokenized non-comment token stream must be
  byte-identical before and after. That check runs per file and is cheap; a
  diff in it is a bug in the edit, not a judgement call.
- **Wave 3 changes docstrings**, so it gets `python -m pytest tests -q` and any
  doctest path, plus a grep for `__doc__` reads.
- **Every wave:** `python -m ruff check --no-cache src scripts tests`, and
  `git diff --stat` for the LOC actually removed.
- The gate is tested the way `pin-the-defect` requires: a fixture file with a
  4-line block and a 16-line docstring must fail it, and mutating each
  threshold must be what breaks the test.

---

## 6. What needs an answer before anything is written

1. Section 2's wording, since a standard is prose a human reads.
2. Thresholds 3 and 15, or different ones.
3. Wave 4: run it, defer it, or drop it.
4. Sweep the waves now, or apply them on-touch as files come up in other work.
