# Item 4, un-blind the panel

Work order, `docs/signal-review/2026-09-20/past-week-diagnosis.md:116`: *"Un-blind the panel:
`volume_profile` never votes, delta rarely does, and SVI goes `stale_clock` without reporting a
fault"*, scoped there as **plan**.

The options survey that preceded this plan is kept below, under "The decision record", because the
options this plan rejects are as load-bearing as the one it takes.

## CONTRACT

**FROZEN:** 2026-09-22

**Deliverables.**

1. `fuse_flow_vote` reports the CAUSE of a voided flow vote: `agreement="STALE_CLOCK"` when the SVI
   finding's `failure_class` is `stale_clock`, and `"WARMING"` otherwise. `direction` stays
   `"NEUTRAL"` and `vote` stays `0` in both cases.
2. `_FLOW_DOCTRINE` goes to 3, because deliverable 1 narrows what a persisted `"WARMING"` means.
3. A stale clock and a cumulative-delta tie each emit one greppable log line at the site where the
   vote is lost.
4. `summarize_staging_specialist_findings` returns `degraded_by_failure_class`, and the 24h digest
   renders one line from it.
5. The three in-code vocabulary lists that enumerate `agreement` gain the new member.

**Checks that decide done.**

- `PYTHONPATH=src python -m pytest tests/ai/test_fusion_flow_collapse.py tests/ai/test_specialist_degrade.py tests/ai/test_specialist_digest.py tests/ai/test_mech_directive.py -q` passes.
- `PYTHONPATH=src python -m pytest tests -q` passes, run by the dispatching session, not the implementer.
- `python -m ruff check --no-cache src tests` passes.
- Every red test in the steps below was committed on its own and failed for the stated reason first.
- A mutation pass per `pin-the-defect`, mutating at the seam, with every mutant applied, killed, and
  reverted.

**Anti-goals.** None of these is in scope, and doing one is a contract breach rather than initiative.

- No change to `direction`, `vote`, `dimensions_aligned`, `alignment_score`, or any `side_tally`
  arithmetic. This plan cannot move the emission count in either direction, and that is the point.
- No change to any `mech_directive` rule. No new comparison against `flow_agreement`.
- No mech rule for `volume_profile`, and no re-add of `volume_profile` to `_DIM_OF_KEY`.
- No tie-break for `cumulative_delta`. The tie is counted, not resolved.
- No deletion of `DimVote.weight`, `fuse_shared_level`, or `shared_level_weight`.
- No edit under `skills/` or `config/`. Both are live bind mounts and an edit there is a deploy.
- No edit to `tasks/divergence-gate-2026-09-22.md`, which is item 2 and is frozen.

## Premises

One row, one claim, one label. Evidence is a command or a `file:line`, never a citation to a
document that reasoned about it, except where the document's own text IS the claim.

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | The panel has four vote slots: flow, plus three non-flow dimensions | mechanism | `src/booksmart/ai/specialists/fusion.py:28` and `:33-37` | 2026-09-22 |
| P2 | `fuse_flow_vote` maps every degraded SVI to `agreement="WARMING"` whatever the cause | mechanism | `src/booksmart/ai/specialists/fusion.py:229-231` | 2026-09-22 |
| P3 | `failure_class` ALREADY separates `stale_clock` from `warmup` on the persisted finding, on both classification paths | mechanism | `src/booksmart/ai/specialists/runtime.py:574-578`, `src/booksmart/ai/mech_dimensions.py:223-232` | 2026-09-22 |
| P4 | The separation in P3 was made for this exact reason, and the reason is recorded in the code | observed | `src/booksmart/ai/specialists/runtime.py:561-566`, "they both used to emit `warmup`, which made them indistinguishable in `staging_specialist_findings`", and the same comment goes on to say the effect of changing either could never be evaluated after the fact | 2026-09-22 |
| P5 | No `mech_directive` rule reads `flow_agreement == "WARMING"`; all seven comparisons test `COHERENT` or `INTERNAL_DISAGREE` | measured | `Grep 'flow_agreement\s*(==\|!=\|in )' src/` returned 7 hits: `mech_directive.py:454`, `:455`, `:495`, `:587`, `:759`, `:888`, `:896` | 2026-09-22 |
| P6 | Therefore deliverable 1 changes no directive outcome and cannot move the emission count | mechanism | P5, plus the contract holding `vote` and `direction` fixed. This is an inference and is NOT measured | 2026-09-22 |
| P7 | The frontend parser passes `agreement` through as a bare string with no closed-set check | mechanism | `frontend/src/features/intel/specialists/specialistCycle.ts:192`, `agreement: str(obj.agreement)` | 2026-09-22 |
| P8 | `_FLOW_DOCTRINE` is the persisted-meaning version and its own comment names this trigger | observed | `src/booksmart/signals/repository.py:676-679`, "bump when a change alters what a persisted `agreement` value MEANS" | 2026-09-22 |
| P9 | The 24h digest aggregates `degraded_by_key` only and never reads `failure_class` | mechanism | `src/booksmart/monitoring/specialist_findings_digest.py:70-73`, fed by `signals/repository.py:1139-1146` | 2026-09-22 |
| P10 | Three Python tests assert `agreement == "WARMING"` | measured | `Grep '"WARMING"' tests/` returned `test_fusion_flow_collapse.py:114`, `:265`, `test_specialist_degrade.py:173` | 2026-09-22 |
| P11 | The cumulative-delta tie returns NEUTRAL from a majority sign vote with no tie-break | mechanism | `src/booksmart/ai/mech_dimensions.py:300-306` | 2026-09-22 |
| P12 | Delta gates (i) the reward floor and (ii) the hard-coded DIVERGENT NEUTRAL are inside item 2's frozen contract | observed | `tasks/divergence-gate-2026-09-22.md`, deliverables 1 and 4; the document's text is the claim | 2026-09-22 |
| P13 | `classify_volume_profile` has no non-DEFER return path | mechanism | `src/booksmart/ai/mech_dimensions.py:979-983` | 2026-09-22 |
| P14 | `DimVote.weight` is NOT vestigial: it is multiplied into `side_tally` and rendered into the prompt the model reads | measured | `src/booksmart/ai/specialists/fusion.py:385` (`side_tally[dv.vote] += dv.weight`) and `:456-457` (`vote_weight="%.1f"` in the `<dim>` row) | 2026-09-22 |
| P15 | `fusion.py` has no module logger today | measured | `Grep '^logger\|getLogger\|structlog' src/booksmart/ai/specialists/fusion.py` returned no matches | 2026-09-22 |
| P16 | `mech_dimensions.py` defines `_logger` at `:999`, below the tie site at `:300` | measured | `Grep '^logger\|getLogger' src/booksmart/ai/mech_dimensions.py` returned one hit at `:999` | 2026-09-22 |

⚠️ **P16 is not a defect and must not be "fixed".** Module-level names resolve at call time, so a
function defined at line 300 referring to `_logger` at line 999 works. Moving either is out of scope.

## STATUS

```
STATUS: IN PROGRESS. The go came on 2026-09-26 (tasks/operator-rulings.md, "go to implement the
  priority list", row 7 of tasks/priority-order-2026-09-25.md). Contract frozen 2026-09-22.
LAST UPDATED: 2026-09-26 23:31Z, at the merge into the batch branch.
DONE: the mechanism of all four defects measured with pasted deciding lines (below); the options
  survey; the operator's ratification of C1-first; the consumer census for a new `agreement` member
  (P5, P7, P10); the correction of the D-section premise (P14).
  Steps 1 to 7 on branch panel-unblind (worktree C:\Users\Tatenda Bwerinofa\Projects\booksmart-panel-unblind),
  committed by the Cline leg (DeepSeek V4.1 Flash, dispatched about 20:00:32Z, last commit
  20:08:12Z): a6804101 step 1 red, b1b940e5 step 2 green, 82129c27 step 3 doctrine 3, a137f289
  step 4 red, db009c22 step 5 green, ba82843e step 6a red, 3bc0da0c step 6b green, 78142d29 step 7.
  The session re-ran the five step files at 78142d29: 98 passed, ruff clean.
  Step 8: all four mutants killed on 78142d29, each by exactly the test it names, every file restored
  to its committed bytes (the table under step 8).
NEXT: panel-unblind is merged into the integration branch batch-0927 (52b81eb1) with feed-lag
  (row 2); ledger-filing (row 1) follows. Step 7's `cd frontend; npx tsc -b`, the full suite,
  `ruff --no-cache`, the batch review and the deploy are logged in tasks/deploy-batch-2026-09-27.md.
DECIDED: C1 taken, as the operator ratified on 2026-09-22 (D298: the recommendation stays mine).
  B-iii resolved to B1, count the tie and do not break it. D2 DECLINED rather than deferred, on
  P14, which refutes the premise the option was offered on. A and C2 wait for this plan's numbers.
  At dispatch (2026-09-26) the brief adds two things the contract needs and the steps leave out.
  Step 1's two arms also check the stale-clock log line (deliverable 3; no mutant covered it). And
  step 6a adds a direct test of _majority_delta_bias({}, []), because no classifier input reaches
  the empty case: a driving timeframe always carries a nonzero delta (mech_dimensions.py:295-298,
  :360-375), so step 8's mutant 3 can only be killed at the helper.
OPEN: nothing in this plan. A (should volume_profile vote) and C2 (let a healthy CVD vote alone)
  are open questions for a later task, gated on a week of the counts this plan installs.
```

## The decisions, and the two that reverse something

**C1 is the whole of the plan, and it is smaller than the options document assumed.** P3 and P4 are
the discovery: the split between a stale clock and a warm-up **already exists** on the persisted
finding, on both classification paths, and `runtime.py:561-566` says in the code why it was made.
What this plan does is carry that existing split through the two places that throw it away: the
panel, which flattens it to one string, and the digest, which never reads it.

That makes the change additive rather than novel, and it gives it a precedent inside the repo whose
stated reason is the reason here: *the effect of changing either could never be evaluated after the
fact.*

**B-iii resolves to B1, leave the tie at NEUTRAL.** This reverses the direction the options table
leaned. A tie in the majority sign vote is a genuinely split read, and breaking it by the shortest
timeframe or by summed magnitude manufactures a vote out of a coin, which adds noise carrying the
authority of a vote. What this plan does instead is **count** the tie, so the frequency is known.

- The refuting query, per the rule that a reason for not doing work is a load-bearing claim: the
  count this plan installs, showing the tie firing often enough that the abstention is a material
  loss of votes. If it is rare, B1 was free; if it is common, B2 and B3 get re-argued with a number.

**D2 is DECLINED, not deferred, and this reverses a call taken earlier in the session.** The earlier
call was to defer it with a row in the deferred-evaluations table. P14 refutes the premise it rested
on. `DimVote.weight` is not unused: it is multiplied into `side_tally` at `fusion.py:385`, and
`fusion.py:456-457` renders `vote_weight="%.1f"` into the `<dim>` row of the panel block the model
reads. Deleting it is a **prompt change on the LLM path**, not a no-op cleanup, so it does not belong
in a plan whose contract forbids behaviour change. There is no evaluation to gate on, so there is no
deferred-evaluation row either; there is a corrected finding, recorded here and in the D-section
below.

**A waits.** Whether `volume_profile` should vote turns on how often three votes is really two, which
is exactly what deliverable 4 measures. Taking it now also collides with the candlestick sprint's V8
wording, which counts CANDLES as the fifth vote.

**C2 waits.** Letting a healthy `cumulative_delta` vote alone when SVI is degraded recovers a vote in
exactly the window this plan measures, and its risk, that CVD alone is noise, cannot be sized until
the frequency is known. Taking C2 before C1 has run is the shape of change that reads as obviously
right before the data arrives.

**C3 is rejected outright.** Suppressing a signal on a stale clock lowers the emission count, which
the standing constraint forbids. Recorded as rejected rather than passed over in silence.

## Implementation steps

Written for a weak implementer. Every command is file-scoped and finishes well under 30 seconds,
because Cline kills a `run_commands` call at 30,000 ms. The whole-suite run and the ruff sweep belong
to the dispatching session.

Set `$env:PYTHONPATH="src"` in PowerShell, or prefix `PYTHONPATH=src` in bash, on every pytest call.
Without it the editable install resolves `booksmart` to a different repository.

### Step 0: no prefactor, and the reason

No prefactor commit. D497's prefactor is the instrument for the resilience axis, and it applies when
code has to MOVE before new behaviour fits. Nothing moves here: deliverable 1 adds a branch inside an
existing `if`, and deliverable 4 adds a key to a dict already being built in an existing loop. A
prefactor with nothing to restructure measures nothing.

### Step 1: red, the stale clock reports its own cause

Read `tests/ai/test_fusion_flow_collapse.py` first, in full. It already has a WARMING arm at `:114`
and another at `:265`. **Reuse whatever finding builder those arms use. Do not invent a new one.**

Add ONE test with two arms:

- Arrange an SVI finding that is `degraded=True` with `failure_class="stale_clock"`, plus a healthy
  `cumulative_delta` leg. Assert `fv.agreement == "STALE_CLOCK"`, and assert `fv.vote == 0` and
  `fv.direction == "NEUTRAL"` in the same test, because the contract's whole claim is that the cause
  is reported and the behaviour does not move.
- Arrange an SVI finding that is `degraded=True` with `failure_class="warmup"`. Assert
  `fv.agreement == "WARMING"` still.

Name it for what it pins, not for the code it touches: something of the shape
`test_stale_clock_reports_its_own_cause_and_a_warmup_still_says_warming`.

**Commit this alone**, so the red state is in git history.

Verify it is red for the stated reason:

```
PYTHONPATH=src python -m pytest tests/ai/test_fusion_flow_collapse.py -q -k stale_clock
```

Expect a failure reading `AssertionError: assert 'WARMING' == 'STALE_CLOCK'` on the first arm. A
failure of any other shape, an import error or a collection error, means the arrange is wrong. Fix
the arrange and re-run before going on. **Do not proceed while the second arm is also failing**: it
asserts today's behaviour and must be green from the start.

### Step 2: green, the cause branch

Two edits in `src/booksmart/ai/specialists/fusion.py`.

**2a.** Add a module logger. `fusion.py` has none today (P15). Put it with the other module-level
definitions, matching the shape `mech_dimensions.py:999` uses:

```python
_logger = logging.getLogger(__name__)
```

and add `import logging` to the stdlib import group, sorted. Ruff's `I001` will tell you if the
group is wrong.

**2b.** Replace exactly these three lines, at `fusion.py:229-231`:

```python
    # Warming SVI (code-owned degraded state) ⇒ no flow vote, regardless of legs.
    if svi is None or svi.degraded:
        return FlowVote(direction="NEUTRAL", vote=0, agreement="WARMING", quality=quality)
```

with:

```python
    # Degraded SVI (code-owned) voids the flow vote regardless of legs. The CAUSE is
    # reported: a stale clock is a feed fault, a warm-up clears itself (runtime.py:561).
    if svi is None or svi.degraded:
        stale = svi is not None and svi.failure_class == "stale_clock"
        if stale:
            _logger.info("panel.flow_blind_stale_clock quality=%s", quality)
        return FlowVote(
            direction="NEUTRAL",
            vote=0,
            agreement="STALE_CLOCK" if stale else "WARMING",
            quality=quality,
        )
```

Three things about that block, each of which a plausible "improvement" would break.

- The comment is two lines, inside the three-line block cap, so it needs no `# budget:` pragma.
- `svi is not None and` is not redundant. The `if` is reached when `svi` is None OR degraded, so
  `svi.failure_class` would raise on the None arm.
- `_logger.info` uses `%s` placeholders, never an f-string. The project convention is a stable,
  greppable leading token and lazy formatting.

Verify:

```
PYTHONPATH=src python -m pytest tests/ai/test_fusion_flow_collapse.py tests/ai/test_specialist_degrade.py -q
```

Both arms of the new test pass, and nothing else in those two files regresses.

⚠️ **P10 says three existing tests assert `"WARMING"`. Read what each one ARRANGES before touching
it.** An arm that arranges a warm-up must keep asserting `"WARMING"` and is evidence the change is
correctly scoped. An arm that arranges a stale clock moves to `"STALE_CLOCK"`. Blanket-editing all
three to the new string would delete the guard this plan exists to add.

### Step 3: the doctrine version

In `src/booksmart/signals/repository.py`, change `_FLOW_DOCTRINE = 2` to `3` and extend its comment
with one line naming what changed:

```python
# 3 = STALE_CLOCK split out of WARMING, so a WARMING row after this is a warm-up only.
```

**No test pins the integer.** A test asserting `_FLOW_DOCTRINE == 3` is a change detector: it mirrors
the constant, it can never disagree with the code it was copied from, and it fails on every future
bump that is correct. The guard that matters is that the serializer carries the new string, which
step 1's test already reaches through `fuse_flow_vote`.

Verify nothing that reads the payload regressed:

```
PYTHONPATH=src python -m pytest tests/ai/test_specialist_shadow_lineage.py -q
```

### Step 4: red, the digest breaks out the failure class

`tests/ai/test_specialist_digest.py` is the file. Read it first and reuse its fixtures.

Add ONE test: with two degraded `svi` findings in the window, one `failure_class="stale_clock"` and
one `failure_class="warmup"`, `build_digest_text` renders a line naming both classes with a count of
1 each. Assert on the two `class:count` substrings, not on the whole rendered block. The digest text
is prose and prose changes; asserting the whole string is the change-detector shape D497 rates at
negative value.

**Commit alone.** Verify:

```
PYTHONPATH=src python -m pytest tests/ai/test_specialist_digest.py -q -k failure_class
```

### Step 5: green, `degraded_by_failure_class`

**5a.** In `src/booksmart/signals/repository.py`, inside
`summarize_staging_specialist_findings`:

- Add `"degraded_by_failure_class": {}` to the `out` dict at `:1102-1114`, next to `"degraded_by_key"`.
- Add `by_class: dict[str, int] = {}` beside `by_key` at `:1129`.
- Inside the `if f.degraded:` arm at `:1140-1142`, add one line incrementing
  `by_class[f.failure_class or "unlabelled"]`.
- Assign `out["degraded_by_failure_class"] = by_class` beside `:1146`.

It rides the loop that is already running, so it costs no extra query. Use `.get(k, 0) + 1`, matching
the line above it, rather than importing `Counter`.

**5b.** In `src/booksmart/monitoring/specialist_findings_digest.py`, after the `degraded by key`
block at `:70-73`, add the mirror:

```python
    by_class = summary.get("degraded_by_failure_class") or {}
    if by_class:
        classes = ", ".join(f"{k}:{v}" for k, v in sorted(by_class.items()))
        lines.append(f"  degraded by cause: {classes}")
```

Render only when non-empty, matching the block above it. A "0 causes" line every day is noise that
would hide the day it matters.

Verify:

```
PYTHONPATH=src python -m pytest tests/ai/test_specialist_digest.py -q
```

### Step 6: red then green, count the delta tie

**6a, red.** In the test file covering `mech_dimensions`, add a test that a tie emits the log line.
Arrange two driving timeframes with opposite non-zero deltas, so `longs == shorts == 1`, call the
majority-sign helper, and assert with `caplog` that one record carries `panel.delta_tie`. Assert the
return is still `"NEUTRAL"` in the same test: the contract forbids a tie-break, and the test is what
holds that.

Commit alone. It fails with zero matching records.

**6b, green.** In `src/booksmart/ai/mech_dimensions.py`, at the tie return at `:306`, replace:

```python
    return "NEUTRAL"
```

with:

```python
    if signs:
        _logger.info("panel.delta_tie longs=%d shorts=%d", longs, shorts)
    return "NEUTRAL"
```

The `if signs:` guard is load-bearing and is not defensive padding: with no driving timeframe at all,
`longs` and `shorts` are both 0 and the function returns NEUTRAL for a reason that is absence, not a
tie. Logging that case would make the count useless by flooding it with the empty case.

⚠️ `_logger` is defined at `:999`, below this function (P16). That is correct Python and is not to be
"fixed" by moving the definition.

Verify with the file-scoped run for whichever test file you added to.

### Step 7: the vocabulary lists

Three edits, no test, verified by grep. These are the strings a human reads when deciding what a
value means, and leaving one stale is how the next session concludes the split does not exist.

1. `src/booksmart/ai/specialists/fusion.py:125`, the `FlowVote` docstring's `agreement` set.
2. `src/booksmart/ai/mech_directive.py:310`, the trailing comment enumerating the same set.
3. `frontend/src/services/mock/history.ts:211`, the `FLOW_AGREEMENTS` mock array, so generated mock
   data stays representative of the wire.

⚠️ **Do NOT touch `skills/specialists/svi.md` or the three `skills/*/trader_expert.md` files.** Their
WARMING prose is about the warm-up case, which this change leaves exactly as it was, so it is still
correct. `skills/` is also a live bind mount: an edit there is inside the running containers the
instant the tool returns, with no build and no restart in front of it.

Verify the Python side compiles and the frontend type-checks:

```
PYTHONPATH=src python -c "import booksmart.ai.specialists.fusion, booksmart.ai.mech_directive"
```

```
cd frontend; npx tsc -b
```

Never run `npm run build` on this tree. Vite's default `outDir` is `frontend/dist`, which is
bind-mounted into the running caddy container and served to the public TLS edge.

### Step 8: the mutation pass

Per `pin-the-defect`, mutate at the SEAM the reader observes, not at the line the test names. Four
mutants, each applied, run, killed, and reverted:

1. `"STALE_CLOCK" if stale else "WARMING"` becomes a bare `"WARMING"`. Step 1 arm one must fail.
2. `stale = ...` compares against `"warmup"` instead of `"stale_clock"`. Both arms of step 1 must fail.
3. The `if signs:` guard in step 6b is deleted. A test arranging no driving timeframe must fail on an
   unexpected `panel.delta_tie` record. **If nothing fails, that test does not exist yet: write it.**
4. `by_class[f.failure_class or "unlabelled"]` becomes `by_class[f.specialist_key]`. Step 4 must fail.

⚠️ A surviving mutant is not automatically a missing test. Prove the mutant actually RAN before
concluding anything: the line-ending traps in this repo have produced a survivor that was never
applied at all.

**Result, 2026-09-26 23:16Z on `78142d29`.** One run per mutant over six files
(`test_fusion_flow_collapse`, `test_specialist_degrade`, `test_specialist_shadow_lineage`,
`test_specialist_digest`, `test_mech_dimensions_cumulative_delta`, `test_mech_directive`), baseline
253 passed. Each mutant's regex matched exactly once, the file's SHA-256 changed before the run and
matched the committed bytes after it. Step 1's two arms sit in one function, where pytest reports
only the first failing assert, so a probe under the same mutant read each arm's `agreement` directly
from the worktree's `fusion.py`.

| Mutant | Failed (of 253) | Probe: warm-up arm, stale arm |
|---|---|---|
| 1. bare `"WARMING"` | `test_stale_clock_reports_its_own_cause_and_a_warmup_still_says_warming` only | WARMING, WARMING: arm one fails, the warm-up arm holds |
| 2. compare against `"warmup"` | the same test only | STALE_CLOCK, WARMING: both arms fail |
| 3. `if signs:` guard deleted | `test_no_driving_timeframe_logs_no_delta_tie` only | |
| 4. count by `f.specialist_key` | `test_digest_counts_degraded_findings_by_failure_class` only | |

Mutant 4 was applied at `repository.py:1146`, `cause = f.failure_class or "unlabelled"`, which feeds
`by_class[cause]`. The key expression is the one this step names; the implementation split it onto its
own line. The runner is `panel_mutants.py` in the dispatching session's scratchpad,
`C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\`.

## The mechanism, with the deciding lines

Measured 2026-09-22. The work order's three claims are all true, and the shape is worse than the line
suggests in one place and better in another.

**Worse:** the panel has only **four** vote slots in total, and one of them is the whole of flow. So
`volume_profile` not voting is not a fifth dimension missing, it is the panel being built with three
non-flow dimensions from the start.

**Better:** half of the delta defect is already inside item 2's contract, so item 4 is smaller than
it looks, and the stale-clock split already exists one level down.

### D: the panel is four votes, and every weight is 1.0

`src/booksmart/ai/specialists/fusion.py:28` and `:33-37` are the entire electorate.

```python
_FLOW_LEGS = ("svi", "cumulative_delta")   # two transforms, ONE vote

_DIM_OF_KEY = {
    "liquidity": "BOOK-LIQUIDITY",
    "options": "OPTIONS/GAMMA",
    "large_trades": "LARGE-PRINTS",
}
```

`fusion.py:379-390` tallies them, `:368` sets `weight = 1.0` unconditionally, and
`dimensions_aligned` is `floor(max(long_score, short_score))`. So conviction is a count out of four.

⚠️ **CORRECTED 2026-09-22, and it is why D2 is declined rather than deferred.** This section said the
weighting machinery was "vestigial" and that it "never reaches `side_tally`". That is true of
`shared_level_weight`, the `fuse_shared_level` observable, whose own comment at `fusion.py:311-314`
says it is an observable and not a weight. It is **false of `DimVote.weight`**, which is multiplied
into the tally at `fusion.py:385` and rendered as `vote_weight="%.1f"` into the `<dim>` row the model
reads at `:456-457`. Deleting it is a prompt change, not a cleanup. The measurement is P14.

With flow voided by defect C the panel is a count out of **three**. That is the diagnosis's *"the side
is set by two or three votes"*, and it is arithmetic rather than bad luck.

### A: `volume_profile` cannot vote, for two independent reasons

`classify_volume_profile` has **no non-DEFER return path at all**. Every call returns `_defer(...)`
with `degraded=True` and `bias="NEUTRAL"`:

```python
# mech_dimensions.py:979-983
if all(vp.get(field) is None for field in _DEVELOPING_VA_FIELDS):
    return _defer("volume_profile", "developing_va_disabled")
# The window is live. The states are computable but no rule is implemented
# here - say THAT, rather than blaming a flag that is evidently on.
return _defer("volume_profile", "developing_va_unimplemented")
```

⚠️ **This is not a flag and not a warm-up.** `developing_va_enabled` is `true` in
`config/templates/gc-default.yaml:66-74` and in the dataclass default, and both places carry a
comment saying the flag does not change the mech directive. The only live `failure_class` is
`developing_va_unimplemented`, whose prose is *"No mechanical rule is implemented for volume profile
yet"*. **The rule was never written.**

Because of that, A4 removed the key from `_DIM_OF_KEY` (the comment at `fusion.py:30-32` says so), so
even a healthy verdict would now be computed and discarded. Both blocks have to lift together;
lifting either alone changes nothing.

Its state vocabulary already exists: `{CONTINUATION, REVERSAL, BALANCE}` at
`specialists/contract.py:103`, with `BALANCE` as the DEFER state at `:117`. ⚠️ **So a DEFER and a
genuine balance read are the same string**, separable only by `degraded`.

`VALUE_REJECT` is not a route in. It lives in the bias-tracker and level-reaction path and is a
trigger token, not a panel verdict.

### B: `cumulative_delta` abstains through three stacked gates

- **(i) The floor drops timeframes before the classifier sees them.** `prompt_builder.py:2036-2038`
  skips any verdict that is `None`, `below_floor`, or `FLAT`. The floors are module globals in
  `indicators/delta/reward.py:34-37`, GC running 200 at 5m to 1600 at 8h, mirrored in
  `config/templates/gc-default.yaml:136-138` and rewritten per product by `configure_reward_floors`.
- **(ii) `DIVERGENT` is hard-coded to NEUTRAL.** `mech_dimensions.py:352-358`. The one state that
  compares flow against price response abstains by construction.
- **(iii) A tie returns NEUTRAL.** `mech_dimensions.py:300-306`, a majority sign vote across
  timeframes with no tie-break.

✅ **(i) and (ii) are already inside item 2's contract** (`tasks/divergence-gate-2026-09-22.md`):
deliverable 1 has `classify_cumulative_delta` call `axis_r_verdict` directly instead of parsing the
renderer's output, and deliverable 4 publishes the below-floor divergence as its own input rather
than as the leg's `state`. **Only (iii) is left for item 4**, and this plan counts it rather than
breaking it.

### C: a stale SVI clock voids the whole flow vote, silently

`stale_clock` is set when the volume clock's freshness meta is not `"live"`: bucket duration or
last-update age past `_SVI_STALL_SECONDS = 1800` (`context_engine.py:31`, `:596-606`). It makes SVI a
degraded DEFER on both paths, `mech_dimensions.py:223-225` and `runtime.py:576-578`. Then:

```python
# fusion.py:229-231
# Warming SVI (code-owned degraded state) ⇒ no flow vote, regardless of legs.
if svi is None or svi.degraded:
    return FlowVote(direction="NEUTRAL", vote=0, agreement="WARMING", quality=quality)
```

🔑 **Three separate problems in those three lines, and the second is what this plan fixes.**

1. It short-circuits **before the legs are examined**, so a healthy `cumulative_delta` loses its vote
   too. The panel drops from four to three over a fault in one leg of one dimension. That is C2, and
   it waits.
2. The reported `agreement` is the string `"WARMING"` **whatever the cause**. A stale clock, which is
   a feed fault, is indistinguishable downstream from a warm-up, which is normal and self-clearing.
3. **Nothing logs, alerts, or counts it.** The only durable trace is the `failure_class` column
   (`signals/repository.py:658`). The 24h digest aggregates `degraded_by_key` only
   (`monitoring/specialist_findings_digest.py:70-73`), never `failure_class`, so `stale_clock` and
   `warmup` are one number there and no threshold raises anything.

So the fault is invisible by three independent routes at once, and the diagnosis's *"without
reporting a fault"* is exact.

### One observation that is recorded and not acted on

`fusion.py:237-238` returns `"WARMING"` for an empty `present_legs`. That branch is unreachable: the
`if` at `:230` has already returned when `svi is None`, so a reached `:237` guarantees `"svi"` is in
`findings` and `present_legs` is non-empty. It is pre-existing dead code that this plan did not
create, so per the minimal-blast-radius rule it is mentioned and left alone.

## The decision record

These are the options as they were put to the operator before the ratification of 2026-09-22. They
are kept because a rejected option with its reason is what stops the next session re-opening it.

### A: should `volume_profile` vote?

| | Option | What it costs | What it buys |
|---|---|---|---|
| **A1** | Write the mech rule, re-add the key to `_DIM_OF_KEY` | A real design question: which developing-VA readings mean CONTINUATION and which mean REVERSAL. That is a doctrine call, not a coding one, and it needs its own evidence | A fourth non-flow vote, and the panel stops being three-wide |
| **A2** | Decide it never votes, and delete the dead path | One commit. The DEFER branch, the `fuse_shared_level` observable, and the prose caveats all go | Honesty. The register stops carrying a dimension that cannot contribute |
| **A3** | Leave the code alone, report the gap once rather than per signal | Nearly nothing | Stops `developing_va_unimplemented` reading as a per-signal failure when it is a known unbuilt feature |

⚠️ **A1 collides with the candlestick sprint.** That plan adds CANDLES as a **fifth** vote, and its V8
explicitly rewrites every prose file that says Volume Profile is *"never a fifth vote"* to say *"never
a sixth vote"*. Picking A1 means both land and the ledger goes to six. Picking A2 means the candles
wording is final as written.

**Outcome: deferred.** Gated on a week of deliverable 4's counts.

### B-iii: the delta tie

| | Option | What it costs | What it buys |
|---|---|---|---|
| **B1** | Leave the tie at NEUTRAL | Nothing | An honest abstention on a genuinely split read |
| **B2** | Break the tie by the shortest timeframe | Small | A vote where there is now none, on the timeframe closest to the entry. Same argument the candles plan makes for the 30m lean |
| **B3** | Break the tie by summed magnitude rather than by sign count | Small, plus a decision about which magnitude | Weights a strong disagreement over a weak one |

**Outcome: B1, plus a count.** Reasoning in "The decisions" above.

### C: the stale clock

| | Option | What it costs | What it buys |
|---|---|---|---|
| **C1** | Report the cause: split `STALE_CLOCK` from `WARMING`, log it, break it out in the digest | Small, and it changes **no** panel behaviour | ⭐ The measurement that tells you how often the panel is actually blind, and why. Nothing else answers that today |
| **C2** | Let a healthy `cumulative_delta` vote alone when SVI is degraded | Behaviour change on the live path. Needs the red test and a mutation pass | Recovers the flow vote in exactly the window it is currently lost. Risk: SVI is the stronger leg, and CVD alone may be noise. That risk is measurable only after C1 |
| **C3** | Treat a stale clock as a feed fault and suppress the signal | Behaviour change, and it **lowers the emission count** | Stops emitting on a knowingly blind panel |

⛔ **C3 conflicts with the standing constraint** that the win rate rises without the emission count
falling. It is listed to be rejected explicitly rather than silently.

**Outcome: C1 taken, C2 deferred, C3 rejected.**

### D: the weighting

| | Option | What it costs | What it buys |
|---|---|---|---|
| **D1** | Leave it. Every weight stays 1.0 | Nothing | Nothing |
| **D2** | Delete the unused weight machinery | ⚠️ The premise is refuted, see P14. It is a prompt change on the LLM path | A tally that reads as what it is, a count |
| **D3** | Make weights real, per dimension | A calibration with no data behind it today | Nothing yet. It is DE-76's question wearing a different hat |

**Outcome: D1 by default, D2 declined on P14, D3 out of scope.**

## Attribution

Per D298, the ordering in this plan is a recommendation this session made and the operator went with
on 2026-09-22. It stays this session's recommendation, not the operator's decision. What was verified
before offering it is that each item's blocking relationship actually holds: C1 is genuinely
independent of A, B, and D; C2 genuinely depends on C1; A1 genuinely collides with the candles V8
wording and A2 genuinely does not.
