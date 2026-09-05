# Signal council, 2026-09-05

The two-model council the operator ruled for the weekly signal review (`tasks/operator-rulings.md`,
2026-09-05, later): Codex `gpt-6-astra` at xhigh and Fable 5.1 at xhigh, blind to each other, on the
ten options of `docs/signal-review/2026-09-05/diagnosis.md` §5 and on the operator's signal
lifecycle proposal. Two measurements run first so the council argues from numbers.

## STATUS

**STATUS:** COMPLETE. Both legs reported, the synthesis is written in §5, and the verdicts are with
the operator.
**LAST UPDATED:** 2026-09-05 21:23Z, after writing §5.
**DONE:**
- This file opened. Operator go-ahead verbatim: *"go ahead with the council, docker restarted"*.
- §2.2 measured: `MECH_POSITION_OPEN` declined 89 attempts in the window, so the gate fires and
  the 23 repeats passed it because the live record held no open position at the time.
- Both council legs dispatched, concurrently and blind, per §4.
- Reversal measurement delivered: `docs/signal-review/2026-09-05/reversal.md` and
  `scripts/score_week_reversal.py`, `5cc485b2`. Its agent died on a session limit with a final edit
  uncommitted; I verified that edit, ran ruff and 186 tests, and committed it.
- Fable leg delivered `docs/signal-review/2026-09-05/council-fable.md`, 18 raw findings, 13 verified,
  5 refuted, with seven measurements of its own.
- Codex leg delivered `docs/signal-review/2026-09-05/council-codex.md`, 17 examined, 12 retained,
  5 refuted, with Docker denied so its deployment claims are labelled analytic.
- Four cross-leg disagreements settled by my own measurement, in §5.1.
- §5 written: merged verdicts on the ten options, the lifecycle, and five corrections to the
  diagnosis.
**NEXT:** nothing is running. The council is closed and every option now carries a verdict and an
order. What the operator picks from §5.2 opens a new task file; do not implement anything from here
without that.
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

Both reports are on disk and neither leg saw the other:
`docs/signal-review/2026-09-05/council-fable.md` (Fable 5.1 xhigh, 18 raw findings, 13 verified, 5
refuted) and `council-codex.md` (`gpt-6-astra` xhigh, 17 examined, 12 retained, 5 refuted).

**The legs had different instruments, which is why they found different things.** Fable reached the
database and ran seven measurements of its own, including the predecessor state of all 23 repeats and
the `placement_path` coverage. Codex was denied the Docker API (`permission denied ... npipe:////./
pipe/docker_engine`), so it re-derived numbers from the saved artifacts instead, and it labelled every
deployment claim analytic. That is the better outcome than two legs running the same checks: Fable
went deep on the code and the live record, Codex went deep on the arithmetic, and the three errors
below came from the arithmetic.

### 5.1 What I verified myself, because the legs disagreed or the number changes a decision

| Check | Result | Consequence |
| --- | --- | --- |
| ATR horizon | `geometry.py:29-33` is `ATR_PERIOD = 14` over `ATR_BUCKET_MINUTES = 15`, and the comment says "~3.5h of lookback" | Codex is right. The diagnosis calls the stored ATR hourly, so O6's whole framing compares a stop against the wrong horizon. |
| Class F count | `scores.json` `disagreements` holds **19 records across 9 unique signal ids** (426, 478, 479, 480, 482, 485, 486, 487, and 488), split 7 T1 fields, 7 T2, and 5 T3 | Codex is right, Fable repeated the diagnosis's figure, and so did my report to the operator. Class F is 9 signals of 45, not 19. |
| Lag exclusion | Of the ten lagged signals, **8 reached a target before the stop** and 2 stopped. Excluding them leaves **15 of 35, 42.9%**, against 23 of 45, 51.1% | Codex is right and the diagnosis's "the rate is unchanged" is false. The week's headline hit rate is carried by its most lag-contaminated rows. |
| O7, the trend column | `inputs_json` **already exists** on `booksmart_data.staging_mech_directives`, is NULL on every row until 2026-09-04, and carries `trend_1h` on all 12 rows it is populated for, first at `2026-09-04 17:49:29` | Both legs were half right. Do not add a column. The writer shipped on 09-04, mid-window, so the work is to confirm coverage holds and wait for history. |

### 5.2 Merged verdicts on the ten options

Where the legs agree the verdict is theirs. Where they differ I say which reading I took and why.

| Option | Merged verdict | The disagreement, and how it resolves |
| --- | --- | --- |
| O1 stale tape | **TAKE NOW** for the ATR half. The feed-age gate is new plumbing, so it ships behind a shadow week. | Agreed. Both legs independently found that the ATR test measures the **bar** stream while class A lag is on the **trade** stream, so "the pipeline already computes the fact it needs" is wrong and this is two jobs, not one. |
| O2 terminal at T3 | **TAKE NOW** the terminal status. The whole-second sampling half is **not** as written. | Both measured that the throttle keeps the **first** print of each exchange second, not the last, so the option's own sentence is wrong. Fable proved a terminal status frees no position (the selector already excludes a full ladder); Codex added that only 5 of the 9 invalidated T3 winners have clean events, so this branch repairs five rows, not nine. |
| O3 collapse the score | **REJECT as written.** If the score is simplified it keeps **E1** and drops E3 and E4, and it is a behaviour change that needs evaluating, not a prefactor. | The diagnosis proposed keeping E3 and deleting E1. Both legs refuted it from the same code: E3 and E4 are functions of the conviction word, which is itself a function of the aligned count, while E1 is the only term carrying `opposed`. Codex executed the decision function and got MEDIUM at net 4.0 falling to LOW at net 3.0 on one opposed dimension, so the collapse moves tiers. |
| O4 first emission waits | **MEASURE FIRST**, on the 130 mech rows since 08-14, scored on the tape, with the decision rule fixed in advance. | Agreed, and Fable supplied the population: the "157 pairs since 07-08" mixes 36 rows produced by two retired LLM paths with 130 mech rows. Codex independently said not to assume the old pairs share the current producer. |
| O5 ES and NQ shadow | **KEEP SHADOW.** Stop describing the floor as a gate on those two products. | Agreed on substance. Fable orders it after O3 because the renumbered floor is what the decision is about; Codex calls it take-now because the decision is only to stop over-claiming. I took Fable's order, since the two are the same act at different times. |
| O6 stop and target horizon | **REJECT as framed. MEASURE FIRST** the stop side on the tape. | Agreed, and the ATR check above is why: the option reasons about an hourly ATR that does not exist. Fable adds that `t3_distance` is a per-product constant rather than a horizon, and that the ATR ladder already scored worse on SHORT. |
| O7 trend input | **TAKE NOW**, and the work is smaller than either leg thought: confirm the writer that shipped on 09-04 keeps filling `inputs_json`, then let it accumulate. No new column. | Fable measured no dedicated column and said persist one. Codex found the serialiser and the storing repository and said do not duplicate. My query settles it: the column exists, it was empty for the whole review window, and it started filling on the last day. |
| O8 EP dedup | **MEASURE FIRST**, then take the level-and-side dedup. | Fable said take it now; Codex said measure first, and Codex is right for a reason Fable did not name: the session budget is three emissions, so suppressing a duplicate **frees budget** and changes which later emissions exist. Filtering the 31 rows we already have cannot see that. The replay has to run over the ledger's evaluations. |
| O9 construction gates | **Delete nothing yet.** Run the reachability audit first; at most the inert gate rows go afterwards. | Fable would drop the H5 to H11 rows now but proved the surrounding machinery must stay, because `_recipe_stops` feeds live stops and the same flag gates the path observer. Codex refused the binary outright, since an empty eligible set has three possible causes and deleting the assessment destroys the evidence for judging its own checkpoint. I took Codex's order and Fable's boundary. |
| O10 fourth rung | **MEASURE FIRST** with a profit-and-loss ladder, after O6, and fix two couplings before any rung exists. | Both found the metric is monotone in rungs added, so 11.35 R is a ceiling with no cost side. Codex then priced it: under an equal-allocation policy the extended ladder gains 1.39 R across all 45 rows and **loses 0.87 R once the single row 443 is removed**. Fable found the couplings: `zip(..., strict=False)` drops a fourth target silently, and extending `TARGET_R_MULTIPLES` moves the research T3 distance that O6 rests on. |

**Order.** O1, then O2, then O3 with O9's audit, then O5, with O7 in parallel because it is one
confirmation. Then O8's replay, then O4, then O6, and O10 last. Both legs produced this shape
independently, with Codex putting O3(a) and O9 outside the order entirely and Fable placing them
inside it in reduced form.

### 5.3 The lifecycle

Both legs answered the operator's five steps the same way, which is the strongest signal in the whole
council, since they had different instruments.

| Step | Merged verdict |
| --- | --- |
| 1. One signal first | **Already true, and the duplicates are not duplicates.** Fable measured the predecessor state of all 23 repeats: 18 followed a live stop, 5 followed a completed ladder, and **0 had an open predecessor**. The gate fires 89 times a week. What is missing is the label on the card, which is operator text. |
| 2. Re-entry or the opposite side after a stop | **Feasible after one measurement.** Re-entry already happens by accident, 12 real ones this week and 7 of 12 paid T1 first. Both counterfactuals pay on the same rows, which says the geometry rather than the direction did the work, and NQ's opposite trade has a median of minus 1.00 R. No stored directional source has shown skill at choosing between them. |
| 3. Add to a winner or after a retracement | **Feasible after the pullback table.** The trigger has to come from the tape, because the live observer is empty on all 175 mech rows. Both legs demand the addition be a new entry with its own stop, and both name the same failure: adding into what turns out to be the reversal doubles the loss on exactly the rows that reverse. |
| 4. Re-evaluate a stalling signal | **Observation now, rule not yet.** Detecting a stall is arithmetic. Re-evaluating strength needs a directional source, and every one measured is near null out of sample. |
| 5. Partial exits on weakness | **Not now.** The ladder is already the mechanical partial. A weakness partial is step 4 plus a position model, and there is no position or fill record anywhere: both journal tables hold 0 rows. |

**The sharpest thing either leg said about the operator's own claim, and it is Codex's.** Entering
the opposite trade **at the stop** does not test whether the opposite trade was good **when the
signal was sent**, which is what the operator actually observed. The reversal page measures the
first and the operator asked about the second. That measurement does not exist yet and it is one
more variant of the same script: enter the opposite plan at the original entry price, at the original
generation time. It goes into the O4 package.

**On the three direct questions**, the legs agree and the answer is not comfortable. Partial-exit
rules can be objective only as price-and-time rules that are scorable on `minute_bars`: bank at a
fixed R, a time stop, a give-back through a paid rung, or a regime flip. A retracement cannot be
told from a reversal in advance with what the system stores; what can be defined is the pullback in
R and in minutes, and the measurement to run is the probability of the next rung conditional on the
pullback bucket. If the buckets do not separate, the honest rule is the ladder as built. The whole
is realistic to **build** and there is no evidence yet that it would **perform**, because better
bookkeeping does not create directional skill.

### 5.4 Corrections to the diagnosis that are now measured

1. **Class F is 9 signals, not 19.** 19 field-level disagreements across 9 ids. Every rate with 19
   in the numerator over 45 is wrong, including the one in my report to the operator.
2. **The ATR is 3.5 hours, not one hour**, so O6 compares the stop against a horizon the code does
   not compute.
3. **Removing the lagged signals moves the hit rate from 51.1% to 42.9%**, so lag is not neutral to
   the week's headline number, it is holding it up.
4. **The 149.3 R "travel beyond the last target" includes a manufactured 1 R on every losing row**,
   because the subtraction credits a stopped signal with minus 1 R and then subtracts it from the
   favourable excursion. Codex measured 20 such rows. Signal 414 has 0.33 R of favourable travel and
   is reported as 1.33 R beyond.
5. **The 73% "best performing path" is 19 of 26 decided races in one week**, against a
   large-sample null in the ledger.

Corrections 1, 2, and 3 are mine, re-run against the artifacts. Corrections 4 and 5 are Codex's and
Fable's respectively, and I did not re-derive them.

### 5.5 What this council did not settle

- Codex could not reach the database, so its deployment claims are analytic. Fable's measurements
  cover the same ground for the review window.
- The reversal measurement died on a session limit after writing its page, so `reversal-report.md`
  is not closed out by its own author. I ran its gates and committed its last edit.
- Whether the fourth-rung structural set carries the option walls, and why `_reparse_entry_zone_bounds`
  never parses the mech render, are both open in Fable's report.
- The 48 EMITTED against 45 constructed rows is still unreconciled; the attempts query had no upper
  bound and the review window closed on 09-04 at 17:10Z.
