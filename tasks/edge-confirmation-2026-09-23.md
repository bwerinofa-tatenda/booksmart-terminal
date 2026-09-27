# Edge confirmation: the fifteen candidates on sessions round two never saw

Work-order item 5, round three, and the gate D597 set. Round two
(`tasks/state-expectancy-results.md`) returned answer B: fifteen condition-rules passed discovery
and none passed the holdout, so they were fixed as candidates to be scored on later sessions only.
This round scores exactly those fifteen, at the geometry discovery chose, on sessions
starting 2026-09-24. An edge is declared at two fixed looks only, against a bar that holds the chance of
any false edge across all fifteen candidates and both looks to 5%.

That bar is stricter than the one D597 named. D597 said a candidate becomes an edge when it passes
round two's holdout rule on the new sessions. Scored weekly, that rule would find a false edge more
often than not (Premises rows 9 and 10), so the first edge it produced would most likely be noise.
D597 was my recommendation and stays mine under D298; this plan replaces its rule, and the D597 row
says so.

A **measurement and nothing else.** No code reaches the signal path. The script is investigation
code and runs under the ruling of 2026-09-23 on it, with no separate go.

## CONTRACT

**FROZEN:** 2026-09-23

**Deliverables**

1. `scripts/confirm_state_candidates.py`, read-only, importing round two's scorer from
   `scripts/score_state_expectancy.py`. It writes to no database, bridge, or container. Round two's
   script is not edited.
2. `CANDIDATES`, the fifteen below as constants in the script, equal to the rows of
   `tasks/state-expectancy-cells.csv` at `e381b1c9` with `half` `D` and `selected` `True`.
3. The report printed to stdout: the complete session dates used; an interim table over them with no
   verdict; for each look reached, a look table with the bar and a verdict per candidate, and a
   summary line counting the edges.
4. `tests/test_confirm_state_candidates.py` over the pure functions, touching no database, under
   30 s.
5. `tasks/edge-confirmation-results.md`, one dated section per database run, carrying the commit the
   script ran from and the output verbatim; at a look, also the reading.
6. At each look, the D597 row and DE-76 in `docs/work-inventory.md` carry the verdict; an edge also
   gets an entry in `docs/market-dynamics-ledger.md`.

**Definitions, which are the pre-registration**

- **Candidates.** Each is a condition `(specialist, state, bias class, product)`, a side rule, and
  a geometry `(s, k, H)`. `*` is round two's pooled product.

  | # | specialist | state | bias class | product | rule | s | k | H |
  |---|---|---|---|---|---|---|---|---|
  | 1 | ALL | ALL | ALL | * | MOMENTUM | 0.67 | 2 | 60 |
  | 2 | ALL | ALL | ALL | GC | MOMENTUM | 0.67 | 2 | 240 |
  | 3 | ALL | ALL | ALL | NQ | MOMENTUM | 0.67 | 1 | 60 |
  | 4 | cumulative_delta | BALANCED | neutral | * | MOMENTUM | 0.67 | 2 | 60 |
  | 5 | cumulative_delta | BALANCED | neutral | ES | MOMENTUM | 0.67 | 1 | 60 |
  | 6 | cumulative_delta | BALANCED | neutral | GC | MOMENTUM | 0.67 | 2 | 240 |
  | 7 | cumulative_delta | BALANCED | neutral | NQ | MOMENTUM | 0.67 | 1 | 60 |
  | 8 | large_trades | TWO_SIDED | neutral | * | MOMENTUM | 0.67 | 2 | 60 |
  | 9 | large_trades | TWO_SIDED | neutral | NQ | MOMENTUM | 0.67 | 0.5 | 240 |
  | 10 | liquidity | BREAKOUT | neutral | * | MOMENTUM | 0.67 | 3 | 60 |
  | 11 | liquidity | BREAKOUT | neutral | NQ | MOMENTUM | 0.67 | 1 | 240 |
  | 12 | liquidity | TWO_SIDED | neutral | NQ | MOMENTUM | 0.67 | 1 | 60 |
  | 13 | options | BALANCE | neutral | ES | MOMENTUM | 0.67 | 3 | 60 |
  | 14 | svi | DRIFT_LONG | directional | * | FADE | 0.67 | 3 | 60 |
  | 15 | svi | NEUTRAL | neutral | * | MOMENTUM | 0.67 | 2 | 60 |

- **Population.** Round two's, unchanged: `FINDINGS_SQL` with `since` set to
  `2026-09-23T22:00:00+00:00`, passed through round two's `findings_from`. That instant is the first
  minute of session 2026-09-24 under round two's `session_date`. Session 2026-09-23 is left out whole,
  because round two's holdout scored part of it.
- **Complete sessions.** The distinct `session_date` values of the kept findings that are on or
  after 2026-09-24 and earlier than `session_date(now)`, sorted, and at most the first 32. A finding
  in any other session is dropped before scoring and counted as `outside the scored sessions`.
- **Scoring.** Round two's `score_population`, `cells_from` and `cell_stats`, unchanged, so the
  entry, the side rules, the geometry, the cost, the control, and the clustered standard error are
  exactly as round two's CONTRACT defines them. Only each candidate's own cell is read.
- **Looks.** At 16 and at 32 complete sessions. Look `L` reads the first `L` complete sessions, so
  re-running a look later gives the same answer.
- **Edge bar.** `scipy.stats.t.isf(0.05 / 30, sessions - 1)`, where `sessions` is the candidate
  cell's own session count. 30 is fifteen candidates times two looks, so by Bonferroni the chance of
  any false edge across the round is at most 5%.
- **Edge.** At a look: eligible under round two's rule (`n >= 30` and at least 5 sessions),
  `E_net > 0`, `E_net - E_ctrl > 0` unless the bias class is `ALL`, and `z0 >=` the edge bar.
  Eligibility is checked first, so the bar is never computed for fewer than 5 sessions.
- **Interim.** The same statistics over every complete session. The table carries no verdict, and
  its header says so. An interim number is not a result.
- **After look 2.** Candidates with no edge at look 2 are retired. A further search is a new round
  with a fresh discovery.

**Checks that decide done**

- `PYTHONPATH=src python -m pytest tests -q` passes and `python -m ruff check --no-cache src
  scripts tests` is clean, both shown.
- The failing test is committed on its own before the script.
- Six mutants, each applied at the seam, run, killed by the named test and reverted: complete
  sessions keeping the session in progress; complete sessions keeping 2026-09-23; the edge bar
  dividing by 15 rather than 30; the edge rule without its control condition; a look reading the
  last `L` sessions rather than the first; the edge rule without eligibility.
- `CANDIDATES` equals the fifteen CSV rows at `e381b1c9`, by the command in step 4.
- `git diff --stat` over the change shows nothing under `src/`, `config/`, `skills/`, `frontend/`,
  `services/`, `alembic/` or `deploy/`, and no change to `scripts/score_state_expectancy.py`.
- A run from `main` prints its complete sessions, which are zero until session 2026-09-24 closes, and
  exits 0. Its output opens `tasks/edge-confirmation-results.md`.

**Anti-goals**

- Do not change the product: no clamp, no vote, no template, no gate.
- Do not edit round two's script or reimplement its scorer.
- No new candidate, no geometry re-selection, and no table of any other geometry.
- No verdict outside the two looks, no third look, and no extension past 32 sessions.
- Do not move the bar, the looks, the candidates or the population after the first database run. A
  change after that is a new round with its own plan.
- No table that mixes sessions before 2026-09-24 with later ones.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| 1 | Round two's selected discovery rows at `e381b1c9` are exactly the fifteen in Definitions | measured | `git show e381b1c9:tasks/state-expectancy-cells.csv`, filtered to `half == "D"` and `selected == "True"`, printed in the table's order | 2026-09-23 |
| 2 | Round two's holdout included session 2026-09-23 | measured | its printed session lists, `tasks/state-expectancy-results.md:84-85`, which are the run's own stdout | 2026-09-23 |
| 3 | `session_date` adds 2 h, so 2026-09-23T22:00Z is the first minute of session 2026-09-24 | mechanism | `scripts/score_state_expectancy.py:227-229` | 2026-09-23 |
| 4 | Every specialist finding since 2026-09-01 has provider `mech` and model `mech-dimensions-v1`: 6,522 rows, the latest at 09:00Z today | measured | `select provider, model, min(generated_at), max(generated_at), count(*) from booksmart_data.staging_specialist_findings where generated_at >= '2026-09-01' group by 1,2` | 2026-09-23 |
| 5 | So states are classified by code alone, in `classify_panel_findings`, and the brief-model switch of D596 does not move them | mechanism | `src/booksmart/ai/orchestrator.py:2576-2579` and `:2676-2678`; row 4 | 2026-09-23 |
| 6 | All three products file findings on their December contracts: 84 to 110 non-degraded per session on each of ESZ6, GCZ6 and NQZ6 in sessions 2026-09-21 and 2026-09-22, and none on a September contract after session 2026-09-21 | measured | `select instrument, (generated_at + interval '2 hours')::date, count(*), sum(case when degraded then 0 else 1 end) from booksmart_data.staging_specialist_findings where generated_at >= '2026-09-19' group by 1,2` | 2026-09-23 |
| 7 | Every one of the 16 trading weekdays in 2026-09-01 through 2026-09-23 carried a session in round two | measured | row 2's session lists; Labor Day is the one weekday absent | 2026-09-23 |
| 8 | At round two's holdout, the candidates' clustered SE over 6 to 8 sessions ran 0.065 to 0.186 R, read as `E_net / z0` | measured | the H rows of the CSV at `e381b1c9` with `selected == "True"` | 2026-09-23 |
| 9 | Fifteen independent null candidates under round two's uncorrected holdout rule give at least one false pass with probability 0.60 at 15 degrees of freedom, and 0.67 at 7 | mechanism | `1 - (1 - t.sf(1.65, df))**15`, with `t.sf(1.65, 15) = 0.0599` and `t.sf(1.65, 7) = 0.0715` | 2026-09-23 |
| 10 | The candidates are correlated, since 14 of 15 are MOMENTUM on subsets of the same panel times, so row 9 overstates the false-edge rate and Bonferroni is conservative | mechanism | the Definitions table | 2026-09-23 |
| 11 | If SE falls with the square root of the session count, the true edge at which a pass is a coin flip is 0.15 to 0.40 R, median 0.22, at look 1, and 0.10 to 0.26 R, median 0.14, at look 2 | mechanism | row 8 scaled; `t.isf(0.05/30, 15) = 3.484`, `t.isf(0.05/30, 31) = 3.180` | 2026-09-23 |
| 12 | One look at 32 sessions alone would reach 0.09 to 0.24 R, median 0.13, so the early look costs about a tenth of look 2's reach | mechanism | row 8 scaled; `t.isf(0.05/15, 31) = 2.908` | 2026-09-23 |
| 13 | If every weekday carries a session, the 16th complete session is 2026-10-15 and the 32nd is 2026-11-06, which puts the looks at the weekly reviews of 2026-10-17 and 2026-11-07. A dark day moves both later | mechanism | calendar count starting 2026-09-24, on row 7's rate; not measured, because it is in the future | 2026-09-23 |
| 14 | Daylight time ends 2026-11-01. `MarketHoursSpec` works in a `ZoneInfo`, so window completeness follows the change; after it, `session_date`'s fixed 2 h puts a finding in the 22:00Z hour on the next date, which is still one cluster per trading day | mechanism | `src/booksmart/products/base.py:15` and `:30`; `scripts/score_state_expectancy.py:227-229` | 2026-09-23 |
| 15 | No candidate contract rolls inside the window: ESZ6 and NQZ6 expire on 2026-12-18, and GCZ6's first notice day is at the end of November | mechanism | exchange contract calendars; not measured here | 2026-09-23 |
| 16 | Round two's script exposes what this one imports: `findings_from`, `score_population`, `cells_from`, `cell_stats`, `eligible`, `session_date`, `BAR_LEAD`, `_cond_cells`, `_stat_cells`, `COND_HEADERS` and `STAT_HEADERS` | measured | `scripts/score_state_expectancy.py:241`, `:423`, `:473`, `:274`, `:295`, `:227`, `:64`, `:541`, `:523` and `:515-516` | 2026-09-23 |
| 17 | The database run happens from `main`, because `query` runs psql through compose with `--env-file .env.prod` | measured | `scripts/replay_ledger.py:40-43` and `:66-83` | 2026-09-23 |
| 18 | A refused Go call hangs with no output, and the latest DeepSeek V4.1 Flash call, at 08:10:10Z today, logged a stream error with `Go usage limit exceeded` beside it | measured | `Select-String` over `~/.local/share/opencode/log/opencode.log`, 127 refusals in the file | 2026-09-23 |

**Reasons for not doing work, held to the same bar.**

- *No Holm step-down.* It differs from Bonferroni only when two or more candidates sit near the bar,
  and the question is whether any one passes. Label: mechanism.
- *No correction for the correlation in row 10*, such as a max-statistic permutation test. It would
  win back some of Bonferroni's conservatism at the cost of a resampling harness and a second place
  for the test to be wrong. The cost of declining is row 11's reach being somewhat worse than it
  needs to be. Label: a decision.
- *No third look and no extension.* Each extra look divides the 5% again. Label: mechanism.
- *No CSV output.* The results file holds the stdout, and fifteen rows need no second format.
  Label: a decision.
- *No review.* Under the review policy of 2026-09-23 this is outside a sprint and quick. It is
  read-only, reaches nothing running, and its output is free to re-run; the six mutants pin the ways
  it could lie. Label: a decision, recorded in DECIDED.

## STATUS

**STATUS:** PLANNED and frozen. The 2026-09-24 hold ("no build we stop at planning for now") is
lifted for this round's read-only script: on 2026-09-25 the operator went with my recommendation
(D298, `tasks/operator-rulings.md`), and no further go is needed. It waits on the implementer
route: opencode Go refused for funds, and the Cline route ruled the same day needs a first probe,
which is the operator's.
**LAST UPDATED:** 2026-09-25, hold lifted, third probe logged, NEXT moved to Cline.
**DONE:**
- The plan, this file, `d31bbc98`. Held from push while it sat on the narrative session's unpushed
  commits (operator ruling 2026-09-23); that session's push carried it, and `81a02654` followed.
- Go quota probe at 09:16:25Z: no answer in 150 s, and the log gained a refusal at 09:16:40Z
  (129 in the file). No opencode process left running.
- Second probe at 09:50:18Z: refused again at 09:50:30Z, 131 in the file.
- Third probe, 2026-09-25 16:56:06Z to 16:57:27Z: exited with `Error: Upstream request failed:
  Insufficient account funds`. The `Go usage limit exceeded` count stayed at 133, so a funds
  refusal doesn't show in that grep. No opencode process left running.
**NEXT:** the first Cline leg (`AGENTS.md`, model routing), once a probe answers. The Claude Code
classifier refused my probe on 2026-09-25, so the operator runs it:
`cline -c <scratch dir> -m cline-free/deepseek-v4.1-flash --thinking xhigh --auto-approve true
"Reply with the single word: ready"`. Then cut a worktree from `main`, which carries this file;
check that each command in `## Steps` 1 to 4 finishes inside Cline's 30 s cap; dispatch
`cline -c <worktree> -m cline-free/deepseek-v4.1-flash --thinking xhigh --auto-approve true "<one
line pointing at ## Steps of tasks/edge-confirmation-2026-09-23.md>"`; and log the dispatch here.
It has to land before the review of 2026-10-03. Lateness costs schedule, not data:
`minute_bars` and `staging_specialist_findings` carry no retention policy
(`timescaledb_information.jobs`, measured 2026-09-24, 14 policies, neither table among them) and no
delete path under `src/` (grep), so the counted sessions accrue without the script. The interim
table at the 2026-10-03 review and look 1 at 2026-10-17 both need it. The Go probe and dispatch
this line carried until 2026-09-25 are superseded by the Cline ruling.
**DECIDED:**
- A new script, not a mode in round two's, because round two's CONTRACT froze its constants and its
  script is that round's record.
- The bar is Bonferroni over 15 candidates and 2 looks, replacing D597's uncorrected holdout rule,
  on Premises rows 9 to 12.
- Two looks, at 16 and 32 sessions, rather than one at 32: an edge of about 0.2 R or more shows three
  weeks earlier, for about a tenth of look 2's reach.
- The candidates are constants in the script, not read from the CSV, because re-running round two's
  script with `--csv` would overwrite the CSV with new selections.
- Review need check: none needed. Read-only investigation code with its guards mutation-pinned,
  outside a sprint, per the review ruling of 2026-09-23.
- D581 (break-and-accept filing off) went live at the 2026-09-23 09:48:25Z recreate, per the Tower
  session. It needs no era split here: `break_accept` appears nowhere under `src/booksmart/ai/`, so
  no panel state a candidate scores reads it, and every counted session starts after it anyway.
- The Tower design's signal work was checked against the candidates on 2026-09-24 and changes
  nothing here. Its eras (D548, D573, D581 and O4, `tasks/tower-autodesk-2026-09-23.md:413`) all sit
  on emission, delivery or the live tracker, while this round scores every panel finding offline on
  `minute_bars`. Its `research.front_month` gap has no effect here: the scorer reads `minute_bars`
  by instrument (`scripts/replay_ledger.py:56-63`). Its daylight time dependency (`:435-437`) is
  refuted: the +2 h key splits no open stretch for any product between 10-12 and 11-21, and a +1 h
  key splits 14 per product, so both looks score on the same session key.
- One composition shift to read the verdicts against, not a change: the 09-22 repoint raised the
  usable SVI share on ES from 48% to 62% and on NQ from 60% to 90%, so the pooled SVI candidates
  (14 and 15) will draw relatively more ES and NQ rows than they did in discovery. Measured
  2026-09-24 on `staging_specialist_findings`, SVI rows since 09-01, split at 2026-09-22T12:00Z.
- The timing ruling of 2026-09-24 (`tasks/operator-rulings.md:8281`) does not re-slice this round.
  The CONTRACT froze the 15 × 2 family before it, and splitting each candidate by time bucket after
  the freeze would widen the family without a correction. A timing candidate goes to the next
  discovery round, with its buckets named in that plan before any number exists.
**OPEN:**
- Whether any candidate clears the bar at look 1 (2026-10-17) or look 2 (2026-11-07).

## Steps

The implementer runs steps 1 to 4 in the worktree. The dispatching session runs step 5 and the
full-suite gates, because Cline stops any command its leg starts at 30 s (120 s under opencode,
the route this plan was written for).

1. **Red.** Write `tests/test_confirm_state_candidates.py` against the interface below, and commit it
   alone. Every test fails with `ModuleNotFoundError` for `scripts.confirm_state_candidates`.
2. **Green.** Write `scripts/confirm_state_candidates.py` to that interface and commit it.
3. **Mutants.** Apply each of the six in Checks at the seam, run the test file, confirm the named
   test fails, and revert. Report each as mutant, command, failing test.
4. **Candidate check.** Run this from the worktree and confirm it prints `True`:

   ```
   python -c "import csv,io,subprocess,sys; sys.path[:0]=['src','.']; from scripts.confirm_state_candidates import CANDIDATES; t=subprocess.run(['git','show','e381b1c9:tasks/state-expectancy-cells.csv'],capture_output=True,text=True,encoding='utf-8').stdout; want=[((r['specialist'],r['state'],r['bias'],r['product']),r['rule'],float(r['s']),float(r['k']),int(r['H'])) for r in csv.DictReader(io.StringIO(t)) if r['half']=='D' and r['selected']=='True']; got=[(c,r,g.stop_t3,g.k,g.horizon_min) for c,r,g in CANDIDATES]; print(sorted(want)==sorted(got))"
   ```

5. **Session.** Merge to `main`, run both gates, run the script from `main`, and write its output as
   the first section of `tasks/edge-confirmation-results.md`.

**Interface.** Constants and functions, with imports from `scripts.score_state_expectancy`:

```python
SINCE = "2026-09-23T22:00:00+00:00"
FIRST_SESSION = date(2026, 9, 24)
LOOKS = (16, 32)
FAMILY_ALPHA = 0.05
CANDIDATES: tuple[tuple[Condition, str, Geometry], ...]  # the fifteen, in the table's order

def complete_sessions(dates: Iterable[date], now: datetime) -> list[date]:
    """Sorted distinct dates from FIRST_SESSION on, before session_date(now), at most LOOKS[-1]."""

def look_labels(sessions: list[date], look: int) -> dict[date, str]:
    """"C" for the first ``look`` sessions and "X" for the rest."""

def edge_bar(sessions: int) -> float:
    """student_t.isf(FAMILY_ALPHA / (len(CANDIDATES) * len(LOOKS)), sessions - 1)."""

def edge_pass(stats: CellStats, *, baseline: bool) -> bool:
    """eligible, then E_net > 0, then E_net - E_ctrl > 0 unless baseline, then z0 >= edge_bar."""

def candidate_stats(scored: list[Scored], labels: dict[date, str]) -> list[CellStats | None]:
    """cell_stats of each candidate's ("C", condition, rule, geometry) cell, None when empty."""
```

`main()` queries with `SINCE`, applies `findings_from`, takes `complete_sessions` of the kept
findings' `session_date` with `now = datetime.now(timezone.utc)`, drops findings outside them, and
prints the sessions. With none it prints `no complete session yet` and returns. Otherwise it loads
bars from `SINCE` minus `BAR_LEAD`, scores with `score_population`, prints the interim table with
every session labelled `C`, then for each look in `LOOKS` that `len(sessions)` reaches, prints the
look table with a `bar` column and an `EDGE` or `no` verdict, and a summary line. Tables use round
two's `table`, `_cond_cells`, `_stat_cells`, `COND_HEADERS` and `STAT_HEADERS`.

**Tests, one or more per behaviour, each asserting through a return value:**

- `complete_sessions` drops dates before 2026-09-24, drops the session `now` falls in and any later
  one, sorts, removes duplicates, and caps at 32 by keeping the earliest.
- `look_labels` marks the first `look` sessions `C` and the rest `X`.
- `edge_bar(16)` equals `t.isf(0.05 / 30, 15)`.
- `edge_pass` is false for an ineligible cell even with a huge `z0`, false when `E_net - E_ctrl <= 0`
  unless `baseline`, true for `baseline` with the same numbers, and turns true exactly as `z0`
  crosses `edge_bar(sessions)`.
- `candidate_stats` returns `None` for a candidate with no rows and ignores rows labelled `X`.
