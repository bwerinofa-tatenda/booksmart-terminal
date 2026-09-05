# Signal council, 2026-09-05

The two-model council the operator ruled for the weekly signal review (`tasks/operator-rulings.md`,
2026-09-05, later): Codex `gpt-6-astra` at xhigh and Fable 5.1 at xhigh, blind to each other, on the
ten options of `docs/signal-review/2026-09-05/diagnosis.md` §5 and on the operator's signal
lifecycle proposal. Two measurements run first so the council argues from numbers.

## STATUS

**STATUS:** IN PROGRESS, phase 2 (the council sits). Three agents running: the reversal measurement
and both council legs.
**LAST UPDATED:** 2026-09-05 15:31Z, after dispatching both council legs.
**DONE:**
- This file opened. Operator go-ahead verbatim: *"go ahead with the council, docker restarted"*.
- §2.2 measured: `MECH_POSITION_OPEN` declined 89 attempts in the window, so the gate fires and
  the 23 repeats passed it because the live record held no open position at the time.
- Both council legs dispatched, concurrently and blind, per §4.
**NEXT:** three agents are RUNNING and none of their output is on disk in final form yet.
1. Reversal measurement (Opus, `general-purpose`), report
   `docs/signal-review/2026-09-05/reversal-report.md`, page `reversal.md`, scope §2.1, tree at
   dispatch `052bceab` and its own first commit `b7568b32`. Check with
   `ls docs/signal-review/2026-09-05/reversal*`.
2. Fable leg (`fable-plan-reviewer`, Fable 5.1 xhigh), report
   `docs/signal-review/2026-09-05/council-fable.md`, scope §3, tree at dispatch `b7568b32`.
3. Codex leg (`gpt-6-astra` xhigh, `codex exec` directly, background shell `bmtarjwgi`, on the third
   attempt: the first died on an old CLI and the second wedged in the companion, see §4), stdout
   captured to
   the scratchpad file `codex-out.txt` and copied to `docs/signal-review/2026-09-05/council-codex.md`
   when it exits, scope §3, tree at dispatch `b7568b32`.
Then read both council reports, synthesise in §5, commit, and report to the operator.
**CLOCK:** the `15:50Z` and `15:52Z` stamps in §2.2 and in the earlier status block are wrong and
sit in the future of events that followed them. `[DateTime]::UtcNow` answered `15:29Z` when the
council legs went out, twenty minutes after §2.2 claims to have been measured and eleven minutes
after the reversal leg claims to have been dispatched. The host runs two hours ahead of UTC. I did
not establish which wrong step produced them, so read them as ordering only. Every stamp from the
dispatch log onward is a real `UtcNow` read.
**DECIDED:**
- The Fable leg runs as `.claude/agents/fable-plan-reviewer.md` (Fable 5.1, xhigh, read-only,
  writes its report as it goes). The options set plus the proposal is the "plan" it reviews, and §3
  adds the three parts it must answer.
- The Codex leg runs through the companion CLI with `--model gpt-6-astra --effort xhigh` as
  separate argv tokens, per the flags-in-string trap in `.claude/agents/opus-reviewer.md`. The model
  id is verified in `~/.codex/models_cache.json`.
- Both legs write to disk before I read either; neither sees the other's report. I synthesise in
  §5 of this file after both are on disk, per the gate-report rule.
**OPEN:**
- Whether the reversal measurement supports the operator's claim that stopped signals landed where
  the opposite trade was good. Not measured until the leg reports.

## 1. What the operator asked, verbatim

*"another thing Ive notice is signals in succession that are the same side(long/short) that appear
one after the other, when it comes to analysis thats essentially the same signal but they show up
as different signals - lets consider a different appraoch: 1. One signal first, 2. then if a stop
hits we are evaluating for a re-entry or a signal in the opposite direction(a lot of those signals
actually came at a point that would have been a good trade in the opposite direction which is why
evaluation for an entry in the opposite direction should be an option), 3. if the entry is going
well we can consider adding to the position,(we can also consider adding afer a retracement) 4. if
its stalling we can consider re-evaluating strength and weakness of that signal 5. in the future we
can also consider partial exits if a signal is starting to show weakness after some TPs have hit(a
strong reversal case is building). Notes: 4 and 5 are purely ideas that are from a discretionary
perspective but is it possible to do this? for example, what are the rules for partial exits, and
for 3 how do we know if its a retracement or its a reversal. our system collects a lot of data that
should make these decisons possible but I want to know if its realistic in practice, can we do it at
a quality that can give signals that perform well? also since these decisions for the signal gen
evaluation are very important and require clear objectivity and honesty, where complex reasoning is
needed you will use a council, codex has a new model called gpt 6 astra xhigh and fable 5.1
xhigh(including the 10 options already given)"*

## 2. Measurements before the council sits

### 2.1 Reversal and re-entry after a stop (Opus leg)

For every constructed signal in the review window (`generated_at > 2026-09-01T21:15:03Z`) whose
stop was touched, two hypothetical trades are scored on `public.minute_bars` with the conventions of
`research/signal_outcomes.py` and `research/signal_capture.py`:

- **Opposite**: direction reversed, entry at the stop price at the stop bar, risk equal to the
  original risk distance, ladder 1R, 2R, 3R. A second variant puts the stop at the original entry
  price. Report both; do not pick one.
- **Re-entry**: same direction, armed after the stop bar, entered when price next trades back
  through the original entry. The stop and the ladder are the original ones. If price never returns inside the window,
  the row is NOT ENTERED and counted, never scored as a loss.

Two populations, reported separately: the 22 rows whose stop was touched before any target, and
every row whose stop was touched at all. The window and the stop-bar exclusion follow the scorer.
Output: `docs/signal-review/2026-09-05/reversal.md` (tables: counts of T1, T2, and T3 first, and of
stop first, sum and median of R, per product and per side, named rows) and `reversal-report.md` (commits,
gates, mutants, conventions decided). Instrument: `scripts/score_week_reversal.py` and a module
under `src/booksmart/research/`, red first, mutation pass at the seam.

### 2.2 Did the position-open gate see the repeats?

`orchestrator.py:206-209` defines `MECH_POSITION_OPEN`, "a live same-direction position already
exists". 23 of the 45 were repeats of a thesis already sent. One query over
`booksmart_data.signal_attempts` since the boundary: how many attempts were declined by that gate,
and whether any of the 23 repeats was emitted while an earlier same-side signal of the same product
was still open on the tape. Result goes here, then into §3 as an input.

**Measured 2026-09-05 15:50Z** over `booksmart_data.signal_attempts` with
`created_at > '2026-09-01T21:15:03Z'`, 1,235 attempts:

| outcome | failed_gate | count |
| --- | --- | --- |
| NO_SIGNAL | `MECH_WAIT` | 1,055 |
| NO_SIGNAL | `MECH_POSITION_OPEN` | 89 (ES 17, GC 31, NQ 41) |
| EMITTED | | 48 |
| NO_SIGNAL | `MECH_BIAS_INVALID` | 32 |
| SKIPPED | | 9 |
| GATED | `SCORE_BELOW_FLOOR` | 2 |

`suppressed_duplicate` is true on 3 rows (GC 1, NQ 2). So the gate exists and fires, 89 times in
the window. The 23 repeats were therefore emitted at moments when the pipeline held no open
same-side position, which on the live record means the earlier signal had reached a target or its
stop, had been invalidated, or had been forgotten on a recreate; class F says that record disagrees
with the tape on 19 of 45 rows. **Not measured here:** whether each repeat's predecessor was still
open on the tape at the repeat's `generated_at`; `scores.md` carries the stamps to read it off per
repeat. The 48 EMITTED against the review's 45 constructed rows is not reconciled; the review
window closed at 09-04 17:10Z and the query has no upper bound.

## 3. The council brief

Both legs receive this section and nothing else from me. Read it whole before opening any file.

### 3.1 Your task

Give the operator an objective, honest verdict on two things, and attack the diagnosis on the way.

**Part A. The ten options.** For each of O1 to O10 in `docs/signal-review/2026-09-05/diagnosis.md`
§5: a verdict from **TAKE NOW**, **TAKE AFTER <option or measurement>**, **MEASURE FIRST <name the
measurement and its decision rule>**, or **REJECT**; the evidence it rests on, cited as file and
line; the observation that would reverse your verdict; and the interactions with other options. Then
an ordering with the reason for each adjacency. Where the diagnosis's own recommendation is right,
one line saying so is enough.

**Part B. The lifecycle proposal** in §1 above. For each of the five steps: **feasible now**,
**feasible after <measurement>**, or **not feasible at a quality that performs**, with the reason.
Then answer the operator's three questions directly: what objective rules a partial exit could
follow, how a retracement is told from a reversal with the data this system stores, and whether the
whole is realistic in practice. Name the data that exists (tables, detectors) and the data that does
not. Name what a wrongly specified rule would do to the signal set, and the order in which the steps
should be built if at all.

**Part C. What the diagnosis missed or got wrong.** Its numbers are in `scores.md` and `capture.md`;
its premises about the code cite files and lines. Check the premises your Part A verdicts rest on.
A number computed on one population and applied to another, a one-week statistic read as a rate, a
mechanism asserted from memory: these are findings.

### 3.2 Inputs, with sizes, so you read the index and not the record

| File | Lines | Read it for |
| --- | --- | --- |
| `docs/signal-review/2026-09-05/diagnosis.md` | about 480 | The whole thing. Classes A to K, the class table, O1 to O10. |
| `docs/signal-review/2026-09-05/scores.md` | about 120 | The 45 outcomes and the splits. |
| `docs/signal-review/2026-09-05/capture.md` | about 200 | Beyond-T3 travel, the ladders, the clamp. |
| `docs/signal-review/2026-09-05/reversal.md` | when present | Opposite and re-entry after a stop (§2.1). If absent, say so and treat the operator's claim as unmeasured. |
| `docs/signal-review/2026-09-05/pipeline-reference.md` | about 250 | How the pipeline works today; only for the parts a verdict turns on. |
| `docs/signal-review/2026-09-05/per-emission.md` | about 60 | The 31 `EP` rows. |
| `docs/signal-review/2026-09-05/per-signal-{gc,es,nq}.md` | 18, 7, 20 blocks | Spot checks only; use `limit`. |
| `docs/signal-review/2026-09-05/prior-findings.md` | about 150 | What earlier sessions already found. |
| `docs/brief-brier-2026-09-04.md` §2 | 30 lines | The brief's own directional skill, -0.021. |
| `docs/market-dynamics-ledger.md` entries 8.36 to 8.45 | grep `^## 8.4` | The market facts the review recorded. |
| §2.2 of this file | 10 lines | Whether the position-open gate saw the repeats. |

Code the premises cite: `src/booksmart/ai/orchestrator.py` (`_MECH_POSITION_OPEN_GATE` near 206,
the same-direction dedup near 2081, `_clamp_targets_to_blocks` near 3822, `plan_trade_geometry`
call near 3755), `src/booksmart/signals/geometry.py` (`_target_prices` near 375),
`src/booksmart/ai/mech_directive.py` (`_build_digest` near 1030), `src/booksmart/config.py`
(`signal_dedup_window_minutes` near 230). Line numbers drift; anchor on the identifier.

### 3.3 Rules

- Read-only. Edit nothing under `src/`, `scripts/`, `tests/`, `config/`, `skills/`, `docs/` or
  `tasks/` except your own report file. Never open `.env.prod` or `.env.staging`, never run
  `docker compose config`.
- Read files with the Read tool and search with Grep; not `cat`, `head`, `tail` or `sed -n`.
- Mechanical checks outrank judgment. Run whatever grep or query settles a premise and cite its
  output. Database reads go through
  `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "..."`
  from PowerShell; the signal tables are in schema `booksmart_data`, the bars in `public`.
- Label every claim **measured** (you ran it), **cited** (a file says it, with the line), or
  **analytic** (reasoned, not checked). Adversarially verify your own findings and state the cull.
- Write the report as you go, status block first, to the path the dispatcher names. Findings that
  exist only in your context die with it.
- Do not read the other leg's report. If you find `council-codex.md` or `council-fable.md` that is
  not yours, do not open it.
- No em dashes, no en dashes. Oxford commas in lists. Plain English for a reader whose English is a
  third language.

### 3.4 Report shape

```
STATUS: in progress | complete
LAST UPDATED: <what you had just finished>
TOOLS: <what works and what does not>
CHECKED: <files and premises you verified, including what came back clean>
CULL: <raw findings, verified, refuted>

## Part A. Options
| Option | Verdict | Evidence (file:line, measured/cited/analytic) | Reverses if | Interacts with |
Then the ordering, one line per adjacency.

## Part B. Lifecycle
| Step | Verdict | Objective rule, if any | Data that exists | Must be measured first | Risk if wrong |
Then the three direct answers, then the build order.

## Part C. The diagnosis
Findings as [severity] claim -> what is wrong -> evidence. Then the refuted list with reasons.
```

## 4. Dispatch log

| When (UTC) | Leg | Model, effort | Report path | Tree at | Scope |
| --- | --- | --- | --- | --- | --- |
| 2026-09-05 15:40Z (clock fast, see STATUS) | Reversal measurement | Opus, session effort | `docs/signal-review/2026-09-05/reversal-report.md`, `reversal.md` | `052bceab` | §2.1 |
| 2026-09-05 15:30Z | Council, Fable | Fable 5.1, xhigh, `fable-plan-reviewer` | `docs/signal-review/2026-09-05/council-fable.md` | `b7568b32` | §3 |
| 2026-09-05 15:30Z | Council, Codex | `gpt-6-astra`, xhigh, companion `task` | scratchpad `codex-out.txt`, copied to `docs/signal-review/2026-09-05/council-codex.md` | `b7568b32` | §3 |

**The first Codex dispatch failed and the failure is worth keeping.** The companion returned
`{"type":"invalid_request_error","message":"The 'gpt-6-astra' model requires a newer version of
Codex."}` at 15:30Z, exit 1, after about ten seconds. The installed CLI was `codex-cli 0.144.1` and
the current release is `0.153.4`. So `~/.codex/models_cache.json` listing a model is **not** evidence
the installed CLI can run it: the cache is fetched from the service and the binary is not. The fix
was `npm install -g @openai/codex@latest`, then stopping the running `codex app-server` process,
which npm cannot replace while it holds the old binary open and which the companion otherwise reuses.
Relaunched at 15:31:44Z as background shell `bd4tqx4re`.

**The second dispatch wedged, and the companion is the part that failed.** Launched 15:31:44Z, after
the upgrade, it printed `Starting Codex task thread.` and then nothing. Four minutes later its node
process was idle at 0.23 seconds of CPU and no `codex` process was alive at all, so the app-server it
needs never came up. A healthy run reaches `Thread ready` in seconds, which is what the first,
failing dispatch did. The control settles which half is broken: `codex exec --model gpt-6-astra -c
model_reasoning_effort=low --sandbox read-only` answered `ok` at exit 0 on `v0.153.4`, so the CLI,
the model, and the account all work and only the companion path is stuck. The leg therefore runs
through `codex exec` directly, which is the bypass the routing memory already documents for efforts
the companion rejects, with the prompt on stdin and `model_reasoning_effort=xhigh`. Third dispatch
15:35:20Z, background shell `bmtarjwgi`, confirmed by a live `codex` process burning CPU.

## 5. Synthesis

Written after both council reports are on disk. Empty until then.
