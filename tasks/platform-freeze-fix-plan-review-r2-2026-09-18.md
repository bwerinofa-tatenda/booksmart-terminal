# Platform freeze fix plan - review round 2 (leg F5, FINAL round)

```
STATUS: complete
LAST UPDATED: All nine findings written (J1-J9) and the review closed. Scope (a) disposition rows,
  (b) new text, (c) renumbering consistency, (d) "Read this first", (e) phase A commands all walked.
  Eight of the plan's claimed test outcomes reproduced in a scratch worktree; both pre-commit gates
  scored over every step; production re-measured. Scratch worktree removed, `git worktree list` back
  to 12 with the other session's five prunable entries intact. The shared tree carries exactly one
  new file, this report.
TOOLS: Bash PASS (side-effect file `bashprobe-f5r2-9x4k.txt` read back BY CONTENT + `git rev-parse
  HEAD` -> impossible-empty). PowerShell PASS. Both used; every psql and container read went through
  PowerShell. Worktrees at start: 12; at close: 12.
LEGS: opus (this leg): complete. codex: N/A - single leg by instruction, no council this round.
CONFIRMED: J1 (major), J2 (major), J3 (major), J4 (minor), J5 (blocker), J6 (major), J7 (major),
  J8 (minor), J9 (minor)
OUTSTANDING: nothing.
```

Subject: `tasks/platform-freeze-fix-plan-2026-09-18.md` at commit `86ccacb7`.

**Verdict: FIX-FIRST.** One blocker, five majors, three minors. Nothing in the plan's engineering is
wrong in a way that would ship a bad roll; every defect below is in an instruction, a claim, or a
verification command. That is the class a final gate exists for, because each one passed its own
phase review.

## The revision, and a caution about it

`HEAD` moved under me during this review, from `86ccacb7` to `c34a7e33`, five commits from the other
session on this working tree. **No file the plan touches moved.**

```
$ git diff --name-only 86ccacb7..c34a7e33
docs/work-inventory.md
tasks/operator-rulings.md
tasks/signal-week-38-replay/{README.md,all-signals.html,metrics.py,sim_week.py,slot-signals.html}
tasks/tracker-intra-second-2026-09-18.md
```

The plan's own anchor table names HEAD `4db12dfb`. `git diff --name-only 4db12dfb..c34a7e33` is the
same set plus `tasks/platform-freeze-2026-09-18.md` and the plan itself, so the anchor table is still
true and the instrument still reproduces at today's HEAD. All line citations below are against
`86ccacb7` as instructed.

## Instruments

### The plan's own, re-run

```
PYTHONPATH=src python tasks/platform-freeze-find-count.py
...
rows=42
not_resolved=0        (exit 0)
```

Reproduced at `86ccacb7` and again at `c34a7e33`. All 42 rows read `1`; all 42 print an `eol` column.

### A stronger one of mine: sequential application

The plan's instrument counts every FIND against **pristine HEAD**. An implementer applies the steps
**in order**, so a FIND broken by an earlier REPLACE in the same file would still print `1`. Three
files carry FIND blocks from two different steps (`active_instrument.py` B4+B6,
`contract_calendar.py` B2+C2, `protocol.ts` D3+D4), so this was worth testing rather than reasoning
about.

I wrote a parser that pairs each FIND fence with its REPLACE fence and applies all 42 in document
order to a worktree at `86ccacb7`, re-reading the file from disk each time:

```
ok   A1 find@957 -> repl@968 tests/test_compose_rollout_flags.py (CRLF)
... 42 lines, every one ok ...
applied_bad=0
```

**CORRECT.** No FIND depends on an earlier REPLACE, and every block is CRLF in a fresh worktree,
which is exactly what Gate 0 warns.

### A third one: the two pre-commit gates, scored per step

`scripts/hooks/pre-commit` runs `scripts/comment_budget.py` and `scripts/test_hygiene.py`. The plan
measures them for A1 and reasons about them for C2, and nowhere else. Both expose pure functions over
`(source, added_lines)`, so I applied each step in turn and scored the resulting diff with the real
instruments rather than by reading:

```
A1   tests/test_compose_rollout_flags.py      +43   comment=3   share=7%
A2   docker-compose.yml                       +18   (not .py: the diff is scoped to *.py, so neither gate scores it)
B1   tests/test_contract_calendar.py          +38   comment=10  share=26%
B2   src/booksmart/core/contract_calendar.py  +14   comment=7   share=50%
B3   tests/test_active_instrument_routing.py  +38   comment=8   share=21%
B4   src/booksmart/core/active_instrument.py  +7    comment=3   share=43%
B4   src/booksmart/main.py                    +4    comment=0   share=0%
B5   tests/test_monitoring.py                 +147  comment=39  share=27%
B6   src/booksmart/core/active_instrument.py  +16   comment=6   share=38%
B6   src/booksmart/monitoring/service.py      +76   comment=17  share=22%
C1   tests/test_roll_gate.py                  +111  comment=41  share=37%
C1   tests/test_contract_state.py             +18   comment=7   share=39%
C2   src/booksmart/core/contract_state.py     +10   comment=5   share=50%
C2   src/booksmart/core/contract_calendar.py  +9    comment=5   share=56%
C2   src/booksmart/core/roll_gate.py          +54   comment=10  share=19%
D2   src/booksmart/websocket/server.py        +28   comment=11  share=39%
D3/D4/D6  the five frontend files             (not .py)

gate_problems=0
```

**CORRECT, and it was worth checking.** Two rows print a share over the 50% cap (B2 at 50%, C2's
calendar at 56%) and neither is refused, because `over_share` applies the 10-line floor to the net
first. Aggregated per commit, which is how the gate actually scores, every step is under: B4 27%,
B6 25%, C1 37%, C2 27%. No comment block exceeds 3 added lines, no docstring exceeds 15, and
`test_hygiene` returns nothing on any of the four test files. A2's nine-line YAML comment block is
not scored at all, because `comment_budget.findings` scopes its diff to `*.py` at `:215`.

## Findings

Six of the nine are operator-facing or implementer-facing text rather than engineering. That is the
shape I would expect after two rounds on the engineering.

### J5 [blocker] Phase A's final verification command filters on `source = 'live'`, which a nightly heal rewrites. Its healthy case returns exactly the observation that reads as a failed restore. Plan line 1246.

This is the command that decides whether Monday's restore worked.

```powershell
# Sunday after 22:00Z, or Monday.
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select instrument, source, count(*), max(timestamp) from public.minute_bars where instrument in ('ESZ6','NQZ6') and source = 'live' group by 1,2;"
```

`minute_bars.source` is **which writer ran**, and a heal rewrites it. Measured from PowerShell today,
2026-09-19, against the plan's own W11 figures measured 2026-09-18:

| instrument | source | rows, plan 09-18 | rows, today | last bar, plan 09-18 | last bar, today |
|---|---|---|---|---|---|
| ESU6 | live | 21051 | **20827** | 2026-09-18 13:28 | **2026-08-19 20:30** |
| NQU6 | live | 18221 | **18000** | 2026-09-18 13:28 | **2026-09-07 06:29** |
| GCZ6 | live | 10335 | **10220** | 2026-09-18 20:58 | **2026-08-13 18:26** |

```
 instrument | source  | rows  |       first_bar        |        last_bar
------------+---------+-------+------------------------+------------------------
 ESU6       | history | 97235 | 2026-02-12 19:58:00+00 | 2026-09-18 13:29:00+00
 ESU6       | live    | 20827 | 2026-07-19 22:00:00+00 | 2026-08-19 20:30:00+00
 GCZ6       | history | 36813 | 2026-08-02 22:00:00+00 | 2026-09-18 20:59:00+00
 GCZ6       | live    | 10220 | 2026-08-03 05:22:00+00 | 2026-08-13 18:26:00+00
 NQU6       | history | 98051 | 2026-02-13 13:32:00+00 | 2026-09-18 13:29:00+00
 NQU6       | live    | 18000 | 2026-07-19 22:00:00+00 | 2026-09-07 06:29:00+00
```

The arithmetic pins the mechanism rather than leaving it as a theory. ESU6 lost exactly **224** live
rows and NQU6 exactly **221**, and those are exactly W13's counts for the outage morning
(`ESU6 | live | 06:42:00Z -> 13:30:00Z | 224`, `NQU6 | live | 06:42:00Z -> 13:30:00Z | 221`, plan
`:452-453`). So the heal relabelled **the previous day's** live rows to `history`, on all three
instruments, inside one day.

**The control is what makes this a blocker rather than a curiosity, and GC supplies it.** GC is up and
healthy: it wrote bars to `2026-09-18 20:59:00+00`, the final minute of Friday's session. Its last
row labelled `source='live'` is **2026-08-13**, thirty-seven days old. So the query shape the plan
prescribes, run against a product that is working perfectly, returns a month-old answer. Run against
`ESZ6`/`NQZ6` after a successful recreate and an overnight heal, it returns **nothing at all** - and
an empty result there is indistinguishable from "the recreate failed and ES and NQ are still dark",
which is the one thing the runbook exists to detect. Plan `:1236-1238` says missing history rows are
explicitly *not* a rollback trigger, which leaves missing live rows reading as one. The failure
direction is a rollback of a correct fix on the morning the operator needs to trade.

I am not claiming it fails in every case: run during Monday's session, the same day's rows are still
labelled `live` and the check works. The defect is that the operator cannot tell which case they are
in, and the command's own comment offers "Sunday after 22:00Z, **or Monday**", which puts the natural
path - recreate Saturday, check Monday morning - squarely in the failure window.

This is the trap `AGENTS.md` names by worked example: *"live bar persistence stopped 17 days ago,
where a heal had rewritten the `source` label of bars the live path had already delivered"*, and its
rule that an incident claim carries the query that would refute it. The plan mentions no heal
anywhere; `grep -ni "heal\|relabel"` over the plan returns only the word "healthy".

**Fix.** Drop the label and read the timing instead. `public.minute_bars` carries `created_at`
(measured from `information_schema.columns` today, 13 columns), and it survives the relabel:

```
 instrument | source  | rows | written_live |        last_bar
------------+---------+------+--------------+------------------------
 ESU6       | history |  576 |          347 | 2026-09-18 13:29:00+00
 GCZ6       | history | 1260 |         1117 | 2026-09-18 20:59:00+00
 NQU6       | history |  537 |          317 | 2026-09-18 13:29:00+00
```

Every 2026-09-18 row now reads `history`, and 347 / 317 / 1117 of them were written within three
minutes of the minute they cover. That is a property of the row's TIMING, which is what
`scripts/tape_coverage.py` already uses and what refuted the last false outage here. Replace `:1246`
with:

```powershell
# Sunday after 22:00Z, or Monday. `source` is the writer's label and a heal rewrites it,
# so this reads the write TIMING instead.
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select instrument, count(*) as rows, count(*) filter (where created_at - timestamp < interval '3 minutes') as written_live, max(timestamp) as last_bar from public.minute_bars where instrument in ('ESZ6','NQZ6') and timestamp > now() - interval '2 hours' group by 1 order by 1;"
```

**Two other places rest on the same premise and no longer reproduce, and both are in the operator's
line of sight.**

- The Premises row at `:661`: `| ES and NQ have written no live minute bar since 2026-09-18T13:28Z |
  measured | W11 query over public.minute_bars | 2026-09-18 |`. Re-running that query today answers
  2026-08-19 for ESU6, which reads as a far worse fault and is not one. Add the discriminator to the
  row, or re-label it **observed** with the date and the note that the label decays.
- "Read this first" at `:165`: "the last live minute bar for either is `13:28Z`". Same. Since W13's
  `06:42Z -> 13:30:00Z` window is unaffected (it is a count over a stated window, not a `source`
  filter run later), the cheapest correction is to cite W13 rather than W11 here.

### J1 [major] B6's verify command exceeds Cline's 30,000 ms kill. Plan lines 861, 2092, 2891.

The plan states twice that no implementer command runs past 30 s:

- `:861` "No command below runs longer than 30 s; anything that does is named as the dispatching
  session's job."
- `:2891` "`npx tsc -b` at 20.7 s is the longest implementer command in this plan and it is inside
  budget by 9 s".

B6's verify (`:2092`) is longer than both. Measured in the scratch worktree with the whole plan
applied, four runs:

```
run0: wall_s=30.9  157 passed in 24.86s     <== over the 30,000 ms kill
run1: wall_s=29.9  157 passed in 24.06s
run2: wall_s=21.9  157 passed in 17.29s
run3: wall_s=26.4  157 passed in 21.19s
```

The driver is `tests/test_monitoring.py` on its own:

```
split1: A wall=26.4 [tests/test_monitoring.py -q -> 20.94s] | B wall=7.3 [other two -> 2.45s]
split2: A wall=26.2 [tests/test_monitoring.py -q -> 20.86s] | B wall=11.5 [other two -> 3.85s]
```

Baseline control, same three files at `86ccacb7` with nothing applied: `16.9 / 15.1 / 26.0 s`. So the
file was already slow and B5's eight new arms plus H14's third file push it over.

**Why this is not covered by the plan's own "the seconds are not the check" preamble.** That preamble
is about pass counts versus wall time as *evidence*. The 30,000 ms kill is a hard gate on wall time
itself, and the plan's own H11 note (`:1613`) says what the implementer then sees: `Command failed:
Command timed out after 30000ms`, which "says nothing about the code". This is H11's defect
re-introduced by H14's fix, in the same way the plan's own note 1 in the disposition table found
H11's defect re-introduced in vitest.

**Fix.** Split `:2092` and move the full-file `tests/test_monitoring.py` run to the dispatching
session, as the CONTRACT check already is:

```
PYTHONPATH=src python -m pytest tests/test_monitoring.py -q -k "contract or disagreement or expiry_page or days_out"
PYTHONPATH=src python -m pytest tests/test_active_instrument_routing.py tests/integration/test_monitoring_thresholds.py -q
```

The `-k` form is B5's own red command and measured 6.6 s and 6.9 s here. Then correct `:2891` to
name the true longest implementer command, and add the whole-file `tests/test_monitoring.py` run to
the CONTRACT's dispatching-session check (it is already in that 13-file list, so this costs nothing).

### J2 [major] The disposition table's Q3 row says the plan left the contract check quiet. It does not, and DF10 forbade that. Plan line 3899.

Row Q3 reads:

> Left as the plan had it, quiet rather than loud. It is a design call the reviewer did not grade,
> and changing it would widen phase B past its contract

That is false in three ways at once, and it contradicts a binding ruling.

- DF10 (`tasks/platform-freeze-2026-09-18.md:285`) rules: "**A contract check that throws must be
  visible**: `_collect_contract_metric` narrows its `except` and, on failure, fails loud on the
  monitoring topic. The planner picks the mechanism (a sentinel the `lt` rule catches, or a second
  gauge) and pins it with a red test."
- The plan **obeys** DF10 in full. `:2055` narrows to
  `except (RuntimeError, AttributeError, KeyError, ValueError)`; `:2058` sets
  `contract.metric_failed` to 1.0; `:1953-1966` adds a CRITICAL `_THRESHOLDS` rule on that key;
  `:1753` and `:1769` are the two red tests; DP14 (`:835`) records the choice of the second gauge
  over a sentinel; `:2085-2087` gives the reason.
- So the row describes the **rejected** design as shipped, and attributes it to a reviewer's
  ungraded open question rather than to the ruling that overruled it.

Reproduced red, both arms, at `86ccacb7` with B1-B5 applied:

```
FAILED tests/test_monitoring.py::TestMonitoringService::test_a_contract_check_that_throws_is_loud
FAILED tests/test_monitoring.py::TestMonitoringService::test_a_failed_contract_check_pages_at_critical
7 failed, 1 passed, 106 deselected in 6.91s
```

**Why it matters rather than being a typo.** The disposition table is the artifact a round-3 reader,
the operator, or a later session uses to decide what was settled. A reader who trusts this row
concludes the plan disobeyed DF10 and either re-opens a settled ruling or "fixes" the plan back to
the quiet form, which is the one DF10 refused.

**Fix.** Replace the Q3 answer cell with: "DF10 overruled it. `_collect_contract_metric` narrows its
`except` to four types and publishes a second gauge `contract.metric_failed`, with a CRITICAL rule
and two red arms in B5 (`test_a_contract_check_that_throws_is_loud`,
`test_a_failed_contract_check_pages_at_critical`). The mechanism choice is DP14."

### J3 [major] The one source edit in phase B that is NOT a FIND/REPLACE is the one the two DF8 arms need, and neither the instrument nor the stated red output can see it missing. Plan lines 1788-1794.

Every other edit in the plan is a FIND fence and a REPLACE fence. B5's import is prose plus a bare
fence with no FIND token:

> The test module needs these names in scope: `ActiveInstrumentProvider`, `patch`, `datetime`,
> `timezone` and `timedelta`. Add what is missing beside the existing imports rather than rewriting
> an existing import line:
> ```python
> from booksmart.core.active_instrument import ActiveInstrumentProvider
> ```

Three instruments are blind to it, which is why this is a finding rather than a note.

1. **The plan's own instrument does not count it.** `FIND = re.compile(r"(?<![\w-])FIND(?![\w-])")`
   is matched against the preceding paragraph, and this paragraph carries no FIND, so the block is
   skipped. `rows=42` excludes it and `not_resolved=0` says nothing about it. The CONTRACT's check
   "Every FIND block in this plan matches its target exactly once" therefore does not reach it.
2. **The stated red output is identical with and without it.** Measured both ways at `86ccacb7`:

```
WITHOUT the import:  7 failed, 1 passed, 106 deselected in 6.64s
WITH    the import:  7 failed, 1 passed, 106 deselected in 6.91s
```

   The plan's expected red (`:1807`) is `7 failed, 1 passed, 106 deselected`. Without the import the
   two DF8 arms fail on `NameError: name 'ActiveInstrumentProvider' is not defined` instead of
   `KeyError: 'contract.push_disagreement'`, and the count does not move. The plan's own per-arm
   list at `:1818-1820` names the KeyError, but a weak implementer reading the summary line first
   sees a match.
3. **It surfaces at B6 as a puzzling failure, one commit later.** Measured with the whole plan
   applied and the import omitted:

```
E       NameError: name 'ActiveInstrumentProvider' is not defined
tests\test_monitoring.py:382: NameError
FAILED tests/test_monitoring.py::TestMonitoringService::test_a_push_disagreement_is_visible_while_a_pin_is_set
FAILED tests/test_monitoring.py::TestMonitoringService::test_the_disagreement_clears_when_the_bridge_agrees_again
2 failed, 340 passed in 36.45s
```

   That is the **CONTRACT's own 13-file check failing**, and the two tests that fail are exactly the
   two that pin DF8 (H13's fix). An implementer facing a NameError at a green step, having been told
   the red step passed with the expected count, has three wrong repairs available and one right one.

**Fix.** Make it a FIND/REPLACE pair like A1's first pair, so the instrument counts it and the
implementer applies it mechanically. `tests/test_monitoring.py` at `86ccacb7` has
`from booksmart.monitoring.registry import MetricPoint, MetricsRegistry` exactly once at `:16`:

```
FIND (exactly once at HEAD) in `tests/test_monitoring.py`:
    import pytest
    from fakes.monitoring_db import monitoring_db
    from sqlalchemy.exc import PendingRollbackError

    from booksmart.monitoring.registry import MetricPoint, MetricsRegistry
REPLACE with:
    import pytest
    from fakes.monitoring_db import monitoring_db
    from sqlalchemy.exc import PendingRollbackError

    from booksmart.core.active_instrument import ActiveInstrumentProvider
    from booksmart.monitoring.registry import MetricPoint, MetricsRegistry
```

`patch`, `datetime`, `timezone` and `timedelta` are already imported at `:8` and `:10`, so the prose
sentence can then say "nothing else is missing" rather than "add what is missing", which is a
judgement the implementer should not be making. That would take the instrument to `rows=43`.

### J6 [major] "Read this first" tells the operator to allocate one `Dnnn` and "nothing else". A3 requires two, and the second is the one DF7 mandates. Plan lines 159 and 1249.

The phase A row of the summary table (`:159`) ends:

> Decide whether to recreate over the weekend. Allocate one `Dnnn` for the stopgap at apply time.
> **Nothing else.**

A3's Record section (`:1249-1263`) says:

> **Record.** Allocate **TWO** `Dnnn` rows in `docs/work-inventory.md` at the moment of applying [...]
> The second row is the one DF7 requires, and it is about **gold, which this plan does not fix**.
> [...] Its trigger date is **2026-11-13**.

The CONTRACT's anti-goals say the same thing a third time at `:144-147`: "Whoever applies phase A
writes the `docs/work-inventory.md` row with a trigger date of **2026-11-13** (DF7)."

**Why this is major rather than an inconsistency to note.** Scope (d) of this review is whether an
operator who reads only "Read this first" makes the right call on phase A. That operator allocates
one row and stops, because the section explicitly closes the list. The row they skip is the only
durable record that gold has no roll and that B6's CRITICAL is its backstop - the exact gap that
caused this outage on ES and NQ, transplanted onto GC with a 2026-11-13 fuse. It is also a binding
ruling (DF7) dropped silently, and the "Read this first" section is the last thing anyone reads
before acting.

**Fix.** `:159` becomes: "Decide whether to recreate over the weekend. Allocate **two** `Dnnn` rows
at apply time: the ES and NQ stopgap, and the DF7 gold row with its 2026-11-13 trigger (A3, Record).
Nothing else."

### J7 [major] CONTRACT deliverable 10 names two fields the steps never produce, and one of them does not exist on the server side. Plan lines 107-108.

Deliverable 10:

> The WebSocket server logs every disconnect once, with close code, reason, `wasClean`, connection
> duration, and frames sent.

What D2 actually ships, read out of the worktree after applying D2's three pairs:

```python
        logger.info(
            "ws.client_disconnected addr=%s code=%s reason=%s held_s=%.1f",
            client_addr,
            getattr(websocket, "close_code", None),
            getattr(websocket, "close_reason", ""),
            held_seconds,
        )
```

Three of the five fields. `wasClean` and frames sent are absent, and the D1 test that pins the record
asserts `records[0].args == (ADDR, code, reason, 12.0)`, so it pins their absence.

Measured, because the difference between the two missing fields matters for the fix:

```
$ python -c "import websockets; print(websockets.__version__)"
14.2
$ python -c "from websockets.legacy.protocol import WebSocketCommonProtocol as P; print('wasClean' in dir(P))"
False
$ grep -n "wasClean\|frames_sent\|messages_sent\|sent_count" src/booksmart/websocket/server.py
(no output)
```

- **`wasClean` is a browser concept.** It is `CloseEvent.wasClean`, and the plan knows this: it is
  deliverable **11**'s subject, it is in `protocol.ts` at `:3208`, and the D3 vitest arms assert on
  it at `:3124-3136`. There is no such attribute on the server protocol in websockets 14.2. So
  deliverable 10 asks the server for a field that cannot exist there, and an implementer who takes
  the deliverable literally will invent one.
- **Frames sent is real and simply not built.** `server.py` keeps no per-client sent counter. Worse
  for anyone adding one later: D2 calls `_log_disconnect` **after** `self._forget_client(websocket)`
  in the `finally`, so a per-client counter would already have been dropped by the time the record
  is written.

**Why now and not as a work-inventory row.** `## CONTRACT` is what decides done, and once it carries
a real `**FROZEN:** <date>` the only way to change it is a `**AMENDED:** Dnnn` line, per D564. The
block today carries the literal `**FROZEN:** YYYY-MM-DD`, which `contract_freeze.FROZEN`
(`\d{4}-\d{2}-\d{2}`) does not match, so the block is not frozen yet and this is free to correct.
`:3740-3743` says the placeholder is deliberate and that the operator dates it before the first
implementation commit - **CORRECT, and it is the reason this has to be fixed in the same pass.**

**Fix.** Deliverable 10 becomes: "The WebSocket server logs every disconnect once, with close code,
reason and connection duration, from the `finally` arm so that a clean close is recorded too." If
frames sent is genuinely wanted, it is a second deliverable with its own step, and that step has to
read the counter before `_forget_client`.

### J4 [minor] Stale round-1 deliverable number survives the renumbering. Plan line 751.

```
1. **Whether the browser's main thread actually stalls on the replay burst.** Blocks the replay
   bound, which this plan deliberately does not contain. Deliverable 13 is the measurement.
```

Deliverable 13 is `scripts/ws_churn_sampler.ps1` (the **host** sampler, step D7). The browser
main-thread stall is deliverable **12**, the `longtask` PerformanceObserver (steps D5/D6, plan
`:3315` and `:3397`). 13 was the correct number in the round-1 plan, where C4's deliverable sat
ahead of phase D and shifted everything by one; DF6 deleted it and this reference did not move.

Checked every other deliverable citation in the file: `:736` (7), `:792` (7), `:1145` (7), `:1226`
(5), `:754` (9, correctly scoped to "the round-1 plan"), `:3882` (9, a disposition row quoting the
round-1 finding). All six resolve correctly. This is the only one.

**Fix.** `Deliverable 13` -> `Deliverable 12` at `:751`.

### J8 [minor] The CONTRACT's own split of its 13-file check is off by one. Plan lines 117-118.

> Thirteen files: the five the plan edits, and the eight that already assert on these surfaces and
> must not regress (H14).

Counted against the step bodies rather than the sentence. The plan edits **six** of the thirteen:
`test_compose_rollout_flags.py` (A1), `test_contract_calendar.py` (B1),
`test_active_instrument_routing.py` (B3), `test_monitoring.py` (B5), and **both**
`test_roll_gate.py` and `test_contract_state.py` (C1, which gained the second file as H10's fix).
Seven are pure regression guards. The plan states the same six elsewhere and correctly: the anchor
table at `:3812-3813` prints C1 twice, once per file, and the H10 disposition row at `:3889` says
"C1 gained a second FIND/REPLACE pair, the seed-stamp arm in `tests/test_contract_state.py`".

Harmless today, and worth one word because it sits inside the block that D564 freezes: after the
freeze, correcting "five" to "six" needs an `**AMENDED:** Dnnn` line.

**Fix.** "the six the plan edits, and the seven that already assert on these surfaces".

### J9 [minor] C3 step 2 cites the pre-phase-A line numbers for the edit it makes after phase A. Plan line 2736.

> **2. Arm the gate on ES and NQ.** In `docker-compose.yml`, `ROLL_GATE_ENABLED: "false"` at `:138`
> (ES) and `:239` (NQ) becomes `"true"`. GC's is already `"true"` at `:72`.

Those are the numbers at HEAD, and they are right at HEAD:

```
$ grep -n 'ROLL_GATE_ENABLED' docker-compose.yml
72:      ROLL_GATE_ENABLED: "true"
138:      ROLL_GATE_ENABLED: "false"
239:      ROLL_GATE_ENABLED: "false"
```

But C3 runs after phase A, which C3 step 3 states in the same breath ("Remove the phase A pins, in
the same edit"). A2 inserts ten lines into the ES block and eight into NQ's. Measured, with A2
applied to the worktree:

```
72:      ROLL_GATE_ENABLED: "true"
148:      ROLL_GATE_ENABLED: "false"
257:      ROLL_GATE_ENABLED: "false"
```

So the operator doing step 2 at `:138` lands on a comment line inside the pin block A2 added, and at
`:239` lands well short of NQ's flag. GC's `:72` is unaffected and correct. The identifier is given,
so this is recoverable by reading; it is a minor because step 2 and step 3 together are the one
combination the plan itself flags as "looks fixed and is not".

**Fix.** "`ROLL_GATE_ENABLED: "false"` in the `booksmart-es` service (`:138` before phase A, `:148`
after it) and in `booksmart-nq` (`:239` before, `:257` after)". Or drop the numbers and name the
services, which is what `AGENTS.md` prescribes for any citation that has to survive an edit.

## What I checked and found CORRECT

A clean check is what lets this close, so these are listed with what was run.

**Disposition rows: 21 of 21 walked, 19 hold.** J2 refutes Q3. H11's row holds for B4 but J1 shows
the same defect re-introduced at B6, so I grade H11 partially held.

| row | how I checked it | verdict |
|---|---|---|
| H1 | W5 carries both date sets; the escalation bullet `:3726-3735` gives the pair; a Premises row exists | holds (the row also credits "Read this first", which gives the mechanism and the two trigger dates but not the pair - not worth an edit) |
| H2 | `:1199` carries `-f docker-compose.yml -f deploy/docker-compose.caddy.yml`; verified against the running project's `com.docker.compose.project.config_files` label, which names both | holds |
| H3 | `grep -n 'C4'` over the plan: every one of the 11 hits frames C4 as deleted; phase C is C1/C2/C3 | holds |
| H4 | the `earlier = [b for ln, _, b in fences if ln < line_no]` filter is in the shipped instrument; the plant-and-remove table at `:3780-3788` demonstrates rather than asserts it | holds |
| H5 | C3 step 7's four-row date table, the explicit correction of the old sentence, and the RE-CUT rule at `:3729-3730` | holds |
| H6 | A3's check 4 reads `config`/`skills` newest mtime against `StartedAt`; re-ran it today and it passes (newest payload 2026-09-05, `StartedAt` 2026-09-18 on both) | holds |
| H7 | `eol` column present on all 42 rows; Gate 0 is at `:900-941` and its CRLF warning is confirmed by my own applier, which found every block CRLF in a fresh worktree | holds |
| H8 | reproduced A1 red, A2 green, C1 red (both commands), C2 green - see the table below | holds |
| H9 | `grep -n 'GCV6'`: 8 hits, every one a statement of why the plan does NOT roll onto it | holds |
| H10 | C1's second pair targets `tests/test_contract_state.py` (anchor row `:3813`); C2's `contract_state.py` change is present | holds |
| H11 | B4's verify is file-scoped | **partially** - see J1 |
| H12 | counted B5's arms: **8** distinct new test functions; counted B6's mutation table: **14** rows | holds |
| H13 | both DF8 arms present and reproduced red; no latch, the second arm asserts 0.0 | holds |
| H14 | `tests/integration/test_monitoring_thresholds.py` is in B6's verify | holds (and is half of J1's cause) |
| H15 | `Group-Object` at `:3591` and `:3623` | holds |
| H16 | `:2159` and `:805` both state one contract per run | holds |
| H17 | `grep -n '&&'` returns three hits, all prose describing the problem; 21 fences labelled `powershell`; 9 `Push-Location` | holds |
| Q1 | correctly left open; Gate 0 is the empirical answer | holds |
| Q2 | correctly recorded as a risk rather than closed | holds |
| Q3 | - | **refuted, J2** |
| Q4 | W19 verified by command: re-ran the enumeration, all production hits are comments, docstrings or mock data | holds |

**Claimed test outcomes reproduced: eight.** All in a scratch worktree at `86ccacb7`, applying the
plan's own FIND/REPLACE text rather than hand-typing.

| step | plan says | I measured |
|---|---|---|
| A1 red | `2 failed, 17 passed, 2 skipped` | same |
| A2 green | `21 passed` | same |
| B5 red | `7 failed, 1 passed, 106 deselected` | same |
| B6 green | `157 passed` | same (and J1 on its wall time) |
| C1 red, command 1 | `4 failed, 3 passed, 34 deselected` | same |
| C1 red, command 2 | `1 failed, 1 passed, 18 deselected` | same |
| C2 green | `88 passed` | same |
| D1 red | `4 failed`, `AttributeError: ... has no attribute '_log_disconnect'` | same, 2.76 s |
| D2 green | all pass, `All checks passed!` | `11 passed in 2.81s`, wall 9.8 s, ruff clean |

**Phase A's production commands, item by item (scope e).**

- **Both `-f` files.** Present at `:1199`. I confirmed from PowerShell that the running project was
  created from both, so dropping either is a recomposition and not a shorthand. CORRECT.
- **`--no-deps` and `--force-recreate`.** Both present, both correctly justified (`:1212-1215`).
  CORRECT.
- **The mount-ordering check.** Present and re-verified live today. CORRECT.
- **The `.env.prod` discriminator.** `:1161-1163` uses `(Get-Item .env.prod).LastWriteTimeUtc`
  against the two containers' `Created` - names only, no render, no `docker compose config`, and
  scoped to the two services that declare `env_file`. That is D340 applied correctly including the
  2026-08-27 correction. Re-ran it today: the file predates both containers, so nothing is staged.
  CORRECT.
- **Nothing rebuilds an image.** `:1155-1156` refuses `deploy.ps1` and says why. No `npm run build`
  anywhere in the plan (`grep` confirms). CORRECT.
- **The rollback.** `:1265-1268` reverts the two compose keys and re-runs the same recreate with both
  `-f` files, and the claim that nothing persisted changes is right: the override path
  short-circuits `seed_active_contract` before the store write. CORRECT.
- **The verification.** The boot-line check and the 90-second history check are both correctly
  shaped. The final live check is **J5**.

**Production state, re-measured read-only today (2026-09-19).** ES and NQ still carry no pin and
`ROLL_GATE_ENABLED: "false"`; `public.active_contract` still holds `ES -> ESU6:CME` and
`NQ -> NQU6:CME`, so `:183`'s "re-measured 2026-09-19, unchanged" is true; both containers were
restarted rather than recreated, which is consistent with the plan's account of why the pin has not
taken effect.

**Renumbering consistency (scope c).** Every step, deliverable, DP and premise reference resolves
except J4. No reference survives to a deleted C4, to a roll onto GCV6, or to removing GC's pin; the
three places that could have carried one (`:190-191`, `:2138-2141`, `:3726-3735`) all state the
opposite explicitly.

**Gate 0 (scope b).** Read at `:900-941`. It probes the dispatched tool's own CRLF handling with a
throwaway file, reads the bytes back, and names the abort. It is the right shape for DF9 and it is
the one gate whose answer cannot be inferred from this repo. CORRECT.

**The anchor check section (scope b).** Its three stated limitations are all true, and the third one
("the printed `target` column is what proves it, which is why the table is pasted whole") is the
correct defence. I re-ran the instrument at today's HEAD and it still prints `rows=42`,
`not_resolved=0`.

## Open questions

Neither confirmed nor refuted; not mixed in above.

1. **How often the heal runs, and whether Monday's session-day rows are relabelled before or after
   the operator would check.** I measured one relabel inside one day across three instruments, which
   is enough to establish the mechanism and enough to make J5's fix necessary. I did not find the
   scheduler entry, and I did not want to widen a read-only review into a hunt for it. The fix in J5
   is immune to the answer either way, which is why I did not chase it.
2. **Whether `created_at` is itself ever rewritten.** Today it is intact for the relabelled rows
   (347 of 576 ESU6 rows for 2026-09-18 read as written within three minutes of their own minute,
   while every one of those rows now says `source='history'`). One day's evidence.
3. **Whether the operator wants deliverable 10's "frames sent" at all**, or whether it was carried
   over from a draft. This decides whether J7's fix is a deletion or a new step, and it is a
   decision whose product is text the operator reads, so it is not mine to take.

## What must be fixed before an implementer sees the plan

These four reach the implementer or the operator as instructions, and each one produces a wrong
action rather than a wrong note.

1. **J5** - `:1246`, and the two premises that rest on the same label. Phase A can be applied this
   weekend, so this is the one with a deadline.
2. **J1** - `:2092`, `:861`, `:2891`. The implementer's command is killed and the message says
   nothing about the code.
3. **J3** - `:1788-1794`. A prose-only edit that three instruments cannot see, landing as a NameError
   one commit downstream.
4. **J6** - `:159`. Drops a binding ruling's deliverable from the section the operator actually
   reads.

Plus **J7** and **J8**, both inside `## CONTRACT`: free to fix now, and after the block carries a
real `FROZEN` date each needs an `**AMENDED:** Dnnn` line.

## What could become a `docs/work-inventory.md` row with a trigger

- **J4** (`Deliverable 13` -> `12`) and **J9** (C3's pre-phase-A line numbers). Both are one-line
  edits, so a row costs more than the fix; I list them here only because neither changes what anyone
  does.
- **J2** I would not defer, even though the disposition table is a record rather than an instruction.
  It states that a binding ruling was not followed when it was, and the table is what the next reader
  trusts.
