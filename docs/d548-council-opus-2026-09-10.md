# D548 final gate - Opus leg (single leg)

```
STATUS: complete
LAST UPDATED: F5 CONFIRMED by an applied mutant plus a positive control at the
              same expression. F8 and F9 added and measured. R8 refuted.
              ruff clean. Cull, verdict and "what I verified" written. This is
              the final state of the file; nothing is outstanding.
TOOLS: Bash ALIVE, both halves of the D484 preflight pass. Half 1 (did it run):
       Bash wrote scratchpad/probe-k7q2m9x4.txt containing "d548-probe-k7q2m9x4",
       a token minted this turn; PowerShell read the CONTENT back and it matched.
       Half 2 (can I read stdout): `git rev-parse HEAD` and `wc -l AGENTS.md`
       both returned, both impossible-empty. PowerShell works. Production psql
       works (`docker compose --env-file .env.prod -p booksmart exec -T
       timescaledb psql`), so live rows are measured rather than reasoned.
       NOTE: the `Edit` tool is DISABLED this session and a quoted Bash heredoc
       append to this file failed to parse, so the report is rewritten whole
       with `Write` at each checkpoint.
       TRAP HIT ONCE, recorded: `... | tail -8` reports the TAIL's exit code, so
       a pytest run Interrupted by 18 collection errors came back "exited with
       code 0". Read the text, never the code, through a pipe.
       TRAP HIT TWICE: a PowerShell here-string carrying a python `r"..."` path
       lost its quotes and the script died on a SyntaxError while the pytest run
       after it printed "16 passed", which reads as a surviving mutant. The
       mutation had not been applied. Applied through a Bash heredoc instead,
       and the occurrence count was printed before the write.
LEGS: opus: COMPLETE (this file)
      codex: FAILED - not launched. ChatGPT account usage limit
      ("You've hit your usage limit ... try again at 3:44 AM"). This gate is a
      SINGLE STRONG LEG at max effort, NOT a council. Weight accordingly.
CONFIRMED: F1 (MAJOR), F2 (MINOR), F3 (MINOR), F4 (MINOR), F5 (MINOR),
           F6 (MINOR), F7 (MINOR), F8 (MINOR), F9 (MINOR).
REFUTED:   R1 float boundary, R2 targets[0] IndexError, R3 snapshot size,
           R4 fixture widening lost the floored coverage, R5 NaN, R6 adapter
           fail-open via _geometry_params, R7 Gate 0's shadow expectation,
           R8 the gate rejecting a non-floored ladder.
SOUND:     S1-S8.
OUTSTANDING: nothing.
```

Subject: **D548** - a bound T1 floor becomes a geometry rejection
(`H4_RISK_UNDER_MIN_T1`) on the LIVE SIGNAL EMISSION PATH, plus `achieved_r`
labelling and D545 rejected-cohort geometry recording.

Revision under review: five code-bearing commits `4db1a4e6`, `a7225054`,
`75633a46`, `f0f24a5a`, `c6b9eef3`, plus `scripts/sql/d548_forward_gates.sql`
added at `046272ed`.

**Revision note, re-measured after HEAD moved.** `main` is now `a5153704`, nine
commits past `c6b9eef3`, but `git diff --stat c6b9eef3 HEAD -- src/ tests/
scripts/` names only `scripts/sql/d548_forward_gates.sql` and `git status
--porcelain -- src/ tests/ scripts/` is empty. So the working copy is
byte-identical to `c6b9eef3` for every reviewed code path and every `path:line`
below resolves at `c6b9eef3`. The other nine commits belong to the two other
sessions sharing this tree and are out of scope.

Note for whoever files this: `docs/` is gitignored, so this file needs a
`!docs/d548-council-opus-2026-09-10.md` line in `.gitignore` to be tracked.

---

## Findings

### F1 [MAJOR - downgraded from BLOCKER, see the cull note] the enforce re-tier re-plans the geometry and never re-decides, so a cap-serving re-plan emits exactly the ladder D548 rejects

`src/booksmart/ai/orchestrator.py:1632-1664` (`c6b9eef3`).

**The mechanism, read from source.** In enforce mode, once `decide_emission`
returns `emit=True`, the orchestrator overwrites the tier with the code-owned
one and re-runs the geometry:

```python
prior_tier = str(signal.get("confidence") or "LOW").upper()
signal["confidence"] = emission_decision.final_tier
signal["confidence_explicit"] = True
if emission_decision.final_tier != prior_tier and not (
    self._apply_mechanical_geometry(signal, ctx)
):
    signal["failed_gate"] = _NO_MECHANICAL_STOP_GATE
    ...
    return None
```

The only gated outcome is `_apply_mechanical_geometry` returning `False`,
meaning **no stop at all**. When it returns `True` it has written a new
`stop_loss` and a new `targets` ladder (`:3787`, `:3792-3808`), and
`decide_emission` is never called again. H4 ran against the pre-re-tier geometry
and is not re-evaluated. Confirmed by census: `_apply_mechanical_geometry` has
five call sites (`:1485`, `:1640`, `:3593`, `:3636`, plus its definition at
`:3729`), and only `:1640` runs after the decision. `:1485` is the veto
downgrade and is explicitly `self._emission_mode != "enforce"` (`:1472`), so in
enforce the downgrade is deliberately routed through the decision instead.

**Why the re-plan can move the stop.** `geometry.tier_cap_ticks:364-372` caps
only LOW; MEDIUM and HIGH are uncapped. `plan_trade_geometry:524-531` then walks
the candidate list for the first entry inside the cap:

```python
chosen = None
if cap is not None:
    chosen = next((item for item in viable if item[3] <= cap + _EPS), None)
if chosen is None:
    chosen = viable[0]
```

Candidates are recipe-then-structure-then-ATR, ascending within each group
(`_stop_candidates:409-438`), so a cap can select a **tighter, lower-priority**
stop than the uncapped pass. GC's `low_risk_cap_ticks` is 5 against a
`min_t1_ticks` of 30 (`construction.py:72,77`), so **any stop that serves the
LOW cap is under the min-T1 floor by arithmetic**: a served cap is a floored
ladder, always.

**Measured at module level, real modules, no mocks**
(`<scratchpad>/retier_probe.py`, `PYTHONPATH=src python`):

```
GC tick 0.1 min_t1_ticks 30 low_risk_cap_ticks 5
tier=MEDIUM stop=4458.1 source=recipe    risk_ticks=40.0 cap=None cap_exceeded=False
          targets=(4466.1, 4470.1, 4474.1)  H4=PASS emit=True  final_tier=HIGH
tier=LOW    stop=4461.7 source=structure risk_ticks=4.0  cap=5    cap_exceeded=False
          targets=(4465.1, 4465.5, 4465.9)  H4=FAIL primary=H4_RISK_UNDER_MIN_T1
```

Same entry, same candidate set, one recipe stop 40 ticks out and one structural
level giving a 4-tick stop, `atr_points=None`. The MEDIUM plan passes H4; the
LOW re-plan is the textbook D548 ladder, three rungs 4 ticks apart sitting 30
ticks from entry, every rung labelled `mechanical NR`. In the orchestrator the
second row never gets its H4 decision.

**What I could NOT reproduce, stated as such.** An end-to-end orchestrator
driver (`<scratchpad>/orch_probe2.py`, a real `AIOrchestrator` in enforce mode
with the wiring-test stub pattern) returned `RESULT: signal was GATED (None)`
rather than an emission. The reason is instructive and it is what forced the
severity down: with **no recipe candidate in ctx**, `viable[0]` is already the
tightest structural stop, so the uncapped first pass picks the same tight stop
the cap would, H4 fails on the FIRST decision, and the signal is correctly
gated. F1 needs a recipe candidate ranked ahead of a tight structural one, and
`_recipe_stops:3706-3727` sources those from `build_construction_menu`, which
this probe's ctx cannot produce. So F1 stands on the module probe plus the
source reading, not on an end-to-end demonstration.

**The live base rate, measured, and it refutes BLOCKER severity.** Production,
`booksmart_data.signals`, all 81 GC rows carrying an `emission_decision`:

| population | GC |
|---|---|
| emitted with a decision | 81 (73 GCZ6 + 8 GCQ6) |
| `final_tier` differs from `declared_confidence` (re-plan fired) | 21 |
| of those, re-tier **to LOW** (the only cap-moving direction) | 6 |
| of those 6, `stop_cap_exceeded` | **6 of 6 true** - the cap was NOT served, so `viable[0]` was re-chosen and the stop did not move |
| re-tiered **and** ended under the 30-tick floor | **0** |

So on 81 GC emissions the hole has never opened. The reason is structural and
worth writing down, because it is also the reason the plan's own OPEN item
measures zero: for a 5-tick GC stop to be *viable* at all the volatility floor
has to be open, since `floor_ticks = 0.5 * atr / 0.1 = 5 * atr` means a 5-tick
candidate survives only when ATR <= 1.0 point or is absent. F1 needs four things
at once - ATR absent or tiny, a recipe candidate wider than 5 ticks ranked
first, a structural candidate inside 5 ticks, and a to-LOW re-tier. The
marginals are each real (sub-5-tick GC stops do emit: 3.0 and 5.0 ticks on
09-09 and 08-21) but the conjunction is roughly 0.3% of GC emissions.

🔑 **Why it still needs fixing rather than filing.** The plan's own OPEN block
says the cap-versus-floor conflict "bites the day the stop-selection path starts
honouring the LOW cap, which is D552's subject, and D552 must not be closed
without reading this row first". F1 is the **inverse** of that item on the same
trigger: the day D552 makes the LOW cap bind, the OPEN item's population becomes
non-empty, and every one of those signals that arrives through a re-tier is
emitted rather than suppressed - silently, with `"H4": "PASS"` on its own record.
D552's forward gate is written on the assumption that the floor gate covers every
cap-serving stop. It does not.

**Concrete failure scenario.** GC, enforce, LLM declares MEDIUM. `ctx` carries a
construction-menu candidate whose `required_stop` is 40 ticks out and a
structural level 4 ticks out. ATR unavailable. H4 passes on the 40-tick stop, the
panel is thin so the code-owned tier is LOW, `_apply_mechanical_geometry` re-runs,
picks the 4-tick structural stop to serve the 5-tick cap, and the trader's phone
gets T1/T2/T3 at 3.0/3.4/3.8 points labelled `mechanical 1R/2R/3R`. The row
records `failed_gate = NULL`, `outcome = EMITTED`, and an `emission_decision`
carrying `"H4": "PASS"`.

**What I would change.** Re-run `decide_emission` after a re-tier that moved the
geometry, or at minimum re-run `_geometry_fails` against the new
entry/stop/targets and gate on the same reason code. The full re-decision is the
more honest fix, because the re-plan also moves P2's R:R and re-stamping closes
F2 for free. Either way the red test needs **two** structural levels straddling
the cap plus a recipe stop outside it; one level cannot express the shape, which
is exactly why the existing re-tier test does not.

### F2 [MINOR - downgraded from MAJOR] the new snapshot geometry is stamped before the re-plan, so an emitted row can record a plan it does not have

`orchestrator.py:1578-1579` against `:1640`, and `emission.py:59-79`.

`signal["emission_decision"] = emission_decision.to_json()` is stamped at
`:1579`, **before** the enforce branch re-runs `_apply_mechanical_geometry` at
`:1640`. Until D548 this was harmless: `snapshot_inputs` deliberately carried no
geometry. D548 adds `entry`, `stop` and `targets` to `_SNAPSHOT_FIELDS`, so the
snapshot now asserts a geometry and on any re-plan that moves the stop it
asserts the wrong one, silently.

Downgraded to MINOR on two measurements. First, it shares F1's trigger, and the
re-plan changed the stop in **0 of 21** observed GC re-tiers. Second, and this
is the one that matters, **D545's actual purpose is untouched**: D545 wants the
geometry of a *rejected* attempt, and on the gated path the snapshot is stamped
after the decision and before any re-plan, so it is correct there. What can go
stale is only the snapshot on an *emitted* row, where the signal row already
carries the real geometry beside it. Fixed for free by re-deciding per F1.

### F3 [MINOR, measured] the comment justifying the re-plan is factually false, and the condition is broader than its own reason

`orchestrator.py:1636-1638`: *"The code-owned tier can only LOWER the declared
one, pulling the risk cap under an already-placed stop, so geometry is
re-derived."*

Both halves fail against production.

- **It does not only lower.** `booksmart_data.signals`, GCZ6 2026-08-25 02:10:
  `declared_confidence = LOW`, `emission_decision.final_tier = MEDIUM`. A re-tier
  **up** happened, and it re-ran the geometry.
- **Most re-plans move no cap at all.** 7 of the 13 GCZ6 re-tiers are
  HIGH -> MEDIUM, and `tier_cap_ticks` returns `None` for both, so the cap is
  identical on either side and the whole re-plan is a no-op by design. The three
  GCQ6 HIGH -> LOW rows and the LOW -> MEDIUM row are the only cap-moving ones
  besides the six to-LOW rows.

This is a pre-existing comment rather than D548's, but it is load-bearing *now*,
because D548's gate correctness depends on reasoning about this branch and the
comment tells the next reader the branch is safe in a direction it is not.
**Change:** gate on `tier_cap_ticks(final, params) != tier_cap_ticks(prior,
params)` rather than on the tier strings, and correct the sentence. That also
removes 7 of 13 pointless re-derivations, each of which re-reads a live ATR and
rebuilds a construction menu off `datetime.now()`, so each is an opportunity for
drift with no upside.

### F4 [MINOR] the forward-gate SQL uses a different definition of "floored" from the gate it is gating

`scripts/sql/d548_forward_gates.sql:49` (Gate 1) and `:103` (Gate 2) both
classify a signal as floored with `t1_r > 1.05`, that is, T1 more than 1.05R
from entry. The **gate** fires on `risk < min_t1_ticks * tick`
(`emission.py:225`). The two are not the same set. Because
`_target_prices` sets `T1 = max(1R, floor)`, `t1_r = floor / risk` whenever the
floor binds, so `t1_r > 1.05` misses every signal whose risk sits in
`[floor / 1.05, floor)` - on GC that is 28.58 to 30.00 ticks, on NQ 71.4 to 75.

Gate 3 at `:133-134` does it the other way and uses the gate's own predicate
(`risk_ticks < 30`), so the three gates in one file disagree about what they are
counting. Gate 1 and Gate 2 therefore under-report the cohort the deploy will
actually suppress, and Gate 1's is the number that feeds D544's recomputed null.

**Measured exposure today: nil.** Running both predicates side by side over the
post-2026-09-01 window returned `missed_by_sql = 0` on all three products, so no
live row currently sits in the blind band. The defect is that the file cannot be
trusted to keep returning the same answer as the gate, not that it is wrong on
today's rows.

**Change:** express floored as `abs(entry-stop) < min_t1_ticks * tick` in all
three, joining the per-product tick and floor rather than hardcoding `0.10` at
`:121`. The 1.05 tolerance was presumably guarding float noise; R1 below shows
there is none to guard.

### F5 [MINOR, CONFIRMED by an applied mutant] `achieved_r` drops its `abs()` unpinned on SHORT

`orchestrator.py:3798-3802` (`c6b9eef3`):

```python
"achieved_r": (
    round(abs(price - signal["entry_price"]) / risk, 2) if risk > 0 else None
),
```

**The mutant, applied and run.** `src/` plus `config/` and `skills/` copied to
`<scratchpad>/mut1`, the `abs()` removed from the numerator so the expression
reads `round((price - signal["entry_price"]) / risk, 2)`, and the whole suite
run against it with `PYTHONPATH=<mut1>/src`:

```
clean tree : 7829 passed, 1 skipped, 26 deselected in 262.34s
mut1 (M8)  : 7829 passed, 1 skipped, 26 deselected in 246.37s   <- SURVIVED
```

**Proof the mutant was the code under test**, because a surviving mutant is
otherwise indistinguishable from a harness defect:

```
MODULE: <scratchpad>\mut1\src\booksmart\ai\orchestrator.py
ACHIEVED_R LINE: ['round((price - signal["entry_price"]) / risk, 2)']
tests/ai/test_mechanical_geometry.py tests/signals/test_emission_decision.py
tests/signals/test_emission_wiring.py tests/signals/test_construction_wiring.py
  -> 106 passed in 3.82s
```

**Positive control at the identical expression**, so the harness is shown able to
kill something there. Replacing the same expression with `None` fails 2 of 16:

```
FAILED test_a_floored_target_records_the_multiple_it_actually_achieved
  assert [None, None, None] == [6.0, 7.0, 8.0]
FAILED test_a_clean_ladder_records_the_multiple_its_label_claims
  assert [None, None, None] == [1.0, 2.0, 3.0]
```

So the suite reaches the line and asserts on it, and still cannot see the sign.
The reason is the census: `achieved_r` is asserted in exactly two places in the
whole suite, `tests/ai/test_mechanical_geometry.py:334` and `:347`, and both
drive `_LONG_BODY`. There is no SHORT arm anywhere, so every SHORT rung would
report a negative multiple (`-6.0` where the truth is `6.0`) with nothing to
object. The seven-mutant pass explicitly covered "the abs" on
`emission._geometry_fails` and "achieved_r echoing its own label", and closed the
SHORT hole on the *gate*; it did not close it on the *label*, which is the other
half of D548 (a) and lives in a different module.

This is a test-strength finding, not a live defect: the shipped code has the
`abs()` and is correct. It is the D497 axis-1 gap at the seam, and the cheap fix
is a third arm in `tests/ai/test_mechanical_geometry.py` driving a SHORT body
through the same helper and asserting `[1.0, 2.0, 3.0]`.

*Recorded rather than discarded: the first attempt (`b17cylpwn`) was INVALID -
18 collection errors from `no session profile declares ...`, because copying
`src/` alone breaks profile discovery. The valid rerun is `buh5ic5ze`.*

### F6 [MINOR] the gate's `tick` and the ladder's `tick` come from two different tables, so "cannot disagree by construction" is stronger than what is built

The plan's DECIDED block says the gate "uses the identical expression
`_target_prices` uses inside its `max()`, so the two cannot disagree by
construction". The *expression* is identical. The *operands* are not sourced
identically:

- the ladder uses `params.tick` and `params.min_t1_ticks`, both off the
  `ConstructionParams` that `_geometry_params()` returned
  (`geometry.py:449`, `orchestrator.py:3752`);
- the gate uses `tick_size=product.tick_size` from the **ProductSpec** and
  `min_t1_ticks` from `ConstructionParams` (`orchestrator.py:1972-1978`).

So the gate multiplies a `ConstructionParams` field by a `ProductSpec` field.
`construction_params_for_product:194` validates the two ticks agree, but
`locked_construction_params:1512-1526` - the fallback `_geometry_params()` takes
when construction is not wired - validates nothing. Measured today,
`params.tick == spec.tick_size` for GC, ES and NQ, so the live exposure is nil;
what is wrong is the claim, and a claim of "by construction" is what stops the
next reader adding the check.
**Change:** read `tick_size` from the same `ConstructionParams` object the ladder
used, which makes the sentence true rather than lucky.

### F7 [MINOR] H4 now outranks B1 and H5-H11 in the recorded reason, changing the composition of the gated cohort

`emission.py:174-175`. `primary_reason` walks `_GATE_ORDER = ("H1","H2","H3",
"H4","B1")` and `construction_primary_reason` walks `_ENFORCE_GATE_ORDER`, which
interleaves H5-H11 **after** H4. Both return the first FAIL. Until now this was
inert for H4, because P7 measures `H4_GEOMETRY` as having fired 0 times in
18,938 attempts. D548 gives H4 its first real population, so from the deploy
onward any attempt failing both H4 and B1 records `H4_RISK_UNDER_MIN_T1` where it
would previously have recorded the B1 reason, and the same for every construction
reason in the counterfactual.

Not a defect - the ordering is deliberate and D548 did not change it. It is a
telemetry discontinuity that the forward gates should expect, and it is worth one
line in D548's row, because the next person reading a drop in B1 or in H11
reasons will look for a behaviour change and there is none.

### F8 [MINOR, measured] the row's own shadow-cohort ratio is one revision stale, and the stale figure is the acceptance criterion of the deploy's cheapest forward gate

`docs/work-inventory.md:576` (working copy; `docs/` is gitignored so there is no
revision to cite) and `scripts/sql/d548_forward_gates.sql:141-150` at `046272ed`.

The row's mechanism column reads, verbatim:

> about 18 of every 75 attempts record an H4 FAIL inside `decision_json` while 4
> of them actually suppress ... The shadow products therefore hand the gate a
> validation cohort **4.5x** the size of the enforced one

Its own evidence column, later in the same row, reads "75 post-sprint non-`EP`
signals rather than 70, and 22 floored rather than 18 (ES 1 of 16, GC 4 of 20,
NQ 17 of 39)". The two halves of one row disagree.

**Measured independently, not read off the row.** Post-2026-09-01, non-`EP`,
entry and stop and T1 present, floored defined as the gate's own predicate
`abs(entry - stop) < min_t1_ticks * tick` with the floors read from
`construction.py:77,91,107` (GC 30 ticks * 0.10 = 3.00, ES 10 * 0.25 = 2.50,
NQ 75 * 0.25 = 18.75):

```
 sym  | total | floored
------+-------+---------
 ESU6 |    16 |       1
 GCZ6 |    20 |       4
 NQU6 |    39 |      17
 TOTAL|    75 |      22
```

So the shadow cohort is **22 to GC's 4, which is 5.5x, not 4.5x**. The 18 and the
4.5 are the same stale generation (18/4 = 4.5); the corrected count gives
22/4 = 5.5.

**Why this is more than a typo.** `scripts/sql/d548_forward_gates.sql:144-145`
carries the stale figure as the pass criterion of Gate 0, the query the row calls
"the cheap one to run first after the deploy": *"the second column is expected to
run about 4.5x the first"*. Gate 0 is the first evidence that the gate fires at
all, and it is graded against a number that is 20% low. An observed 5.5 would be
read as the shadow products over-recording, or the enforced product
under-suppressing, and both readings are wrong.

**One clause of the row is NOT wrong and should not be "fixed".** The earlier
sentence, "THIS CLAUSE READ *reduces emission on 18 of 70* FOR ONE REVISION AND
THAT OVERSTATES THE BLAST RADIUS BY 4.5x", is arithmetically correct: it compares
the superseded claim (18) to the true GC suppression (4). Only the forward
shadow-cohort ratio is stale.

**Second defect in the same query, and it is forward-facing.** Gate 0's first
column is named `gated_on_gc` but its predicate is
`failed_gate like '%H4_RISK_UNDER_MIN_T1%'` with **no product filter**. It is
GC-only today purely because GC is the only product in enforce
(`config/profiles/gc.yaml:22` against `es-draft.yaml:25` and `nq-draft.yaml:25`).
The day either shadow product flips to enforce, that column silently starts
counting it, the ratio collapses toward 1.0, and the natural reading is "the
shadow products stopped recording", which would be false. `signal_attempts` has
an `instrument text` column (checked against `information_schema.columns`), so
the fix is one predicate: `filter (where failed_gate like '%H4_RISK_UNDER_MIN_T1%'
and instrument like 'GC%')`.

**Change:** correct the row's mechanism clause to 22 and 5.5x, correct the SQL
comment to match, and add the instrument filter to the column that claims one.

### F9 [MINOR, measured] the `achieved_r` half of D548 reaches no reader at all, in this repo, on any surface

`orchestrator.py:3788-3802` (`c6b9eef3`), against `telegram/formatters.py:507-521`
and `frontend/src/store/signals.ts:20-24`.

D548 option (a) exists so that "the payload has to say which, because the two
numbers are the difference between a plan and a lottery" (the test's own
docstring). The field is written. Nothing reads it.

**Census, whole repo, one grep for `achieved_r`:** five files, of which exactly
two are code - `src/booksmart/ai/orchestrator.py`, which writes it, and
`tests/ai/test_mechanical_geometry.py`, which asserts it. The other three are
this report, `docs/work-inventory.md` and `tasks/d548-floor-rejection-2026-09-10.md`.
There is no consumer.

**The two surfaces a trader actually sees, checked individually:**

- **Telegram.** The signal card renders its ladder through `_format_targets`
  (`formatters.py:507-521`), called once, from `:596`. It reads `target["price"]`
  and `target["label"]`, and nothing else. Mechanical targets carry
  `price`, `hit`, `source` and `achieved_r` and **no `label`**
  (`orchestrator.py:3793-3803`), so the card falls through to `f"T{index}"`. The
  trader's phone shows `T1 / T2 / T3` and three prices.
- **Frontend.** `SignalTarget` is declared as `{ label: string; price: number |
  null; hit: boolean }` (`frontend/src/store/signals.ts:20-24`) and the card
  parser at `frontend/src/features/intel/signalCard.ts` maps to those three
  fields, so `achieved_r` is dropped at the parse boundary. A grep of
  `frontend/src` for `achieved_r`, `achievedR` and `.source` returns no target
  field.

So `achieved_r` reaches the persisted `payload` JSON and the WebSocket frame that
serializes the target dict verbatim, and stops there.

**The sharper half, and it cuts both ways.** The same check shows the *mislabel*
D548 (a) was written to correct is equally invisible: `source: "mechanical 1R"`
on a rung 6R away is not rendered on the Telegram card either, because
`_format_targets` never reads `source`. The problem statement's "every rung keeps
its `mechanical NR` label" is therefore a claim about the stored payload and the
WebSocket frame, not about what a trader reads. That is worth stating plainly
because the row itself carries "NOT MEASURED: how the Telegram card renders a
6-tick ladder" as an open item; this measures it. The answer is that the card
renders the six-tick ladder as three bare prices with no multiple attached, so it
is not *mislabelled* to the trader, it is *unlabelled*.

**And the field is near-constant for everything that still emits on GC.** Over
the same 75-signal window, restricted to the 53 that survive the new floor gate:

```
 sym  | survives_gate | t1 exactly 1.00R | t2 exactly 2.00R
------+---------------+------------------+------------------
 ESU6 |            15 |               14 |               11
 GCZ6 |            16 |               16 |               14
 NQU6 |            22 |               21 |               21
```

51 of 53 carry `achieved_r = 1.00` on T1 and 46 of 53 carry `2.00` on T2, which
is what `T1 = max(1R, floor)` predicts when the floor does not bind. I did not
chase the 2 and 7 residuals. The information content of `achieved_r` therefore
lives entirely in the floored cohort, which on GC is now suppressed and on ES and
NQ still emits in shadow - and that is exactly the population no surface renders.

**Change, and it is a judgement rather than a bug fix, so it belongs to the
operator:** either give `_format_targets` the multiple (one line, `label` or a
suffix on the price row, and the mislabel becomes visible *and* correct), or
record in D548's row that (a) is a database-and-wire field with no UI, so the
next reader does not assume the trader is being told. What should not stand is
the current state, where the row implies a labelling fix that no human can
observe.

---

## Refuted (raised, investigated, and killed)

**R1. A float boundary makes the gate reject a stop that is exactly at the
floor. REFUTED by measurement.** The worry was that `min_t1_ticks * tick` and
`abs(entry - stop)` disagree in the last bit, so a 30-tick GC stop is rejected
while its ladder is indistinguishable from an unfloored one. Probed over 8,000
entry/stop pairs per product, every 2-decimal price across a 400-point band in
both directions, `stop = round(entry -/+ floor, 2)`:

```
GC floor repr 3.0    exact-floor pairs rejected: 0 of 8000
ES floor repr 2.5    exact-floor pairs rejected: 0 of 8000
NQ floor repr 18.75  exact-floor pairs rejected: 0 of 8000
```

`30 * 0.10` is exactly `3.0` in IEEE double. **No epsilon is needed and the
plan's decision not to add one is correct**, now on a measurement rather than an
argument. `test_h4_passes_when_risk_is_exactly_the_floor` pins the `<`-vs-`<=`
half of the same boundary.

**R2. `_geometry_fails` indexes `targets[0]` at `emission.py:212` with no guard.
REFUTED.** `emission.py:366` computes `h1_fail = ... or len(inputs.targets) ==
0`, and H4 is evaluated only in the `else` at `:377-409`; an empty ladder gets
`SKIPPED_NO_PLAN` at `:376`. Same guard covers `inputs.targets[0]` at `:460`.

**R3. `_SNAPSHOT_FIELDS` gaining `targets` risks column size or leaking a dict.
REFUTED.** `EmissionInputs.targets` is `list[float]` (`emission.py:30`) and the
adapter owns the conversion (`orchestrator.py:1974`,
`targets=[t["price"] for t in signal["targets"]]`). `TARGET_R_MULTIPLES` is three
rungs, so the snapshot grows by three floats plus two, order 60 bytes, against a
`decision_json` already carrying the whole `gates`, `components` and
`construction` maps.

**R4. The three widened fixtures deleted the only end-to-end coverage of a
floored ladder. REFUTED, and the opposite is true.** `c6b9eef3` adds
`test_enforce_gates_a_floored_ladder_through_the_real_adapter`
(`tests/signals/test_emission_wiring.py:259-291`) which **keeps the old 3372.2
value locally**, on purpose, and its docstring says so. It asserts through the
real adapter that the row is `GATED` with `failed_gate ==
'H4_RISK_UNDER_MIN_T1'` and that the snapshot carries `entry` and `stop`. That
is the strongest test in the change.

**R5. NaN or non-finite entry/stop slips past the floor check. REFUTED.**
`risk = abs(nan - nan)` is `nan` and every `<` against it is False, so the floor
alone would pass it - but `directional_ok` at `emission.py:213-216` is a chained
comparison against `t1`, which is False for any NaN, so the row returns
`H4_GEOMETRY` first. Non-finite prices are also dropped upstream by
`geometry._finite:380-384`.

**R6. `_geometry_params()` returning None makes the gate silently inert
(`min_t1_ticks` defaults to 0). REFUTED as reachable.** The adapter does fall
back to `0` (`orchestrator.py:1977-1978`), but the same `None` makes
`_apply_mechanical_geometry` clear the plan and return `False`
(`orchestrator.py:3753-3757`), so a signal with no params has no stop and no
targets and never reaches an emission decision with a geometry to gate. The
fail-open is real and is deliberately pinned by
`test_h4_floor_is_inert_when_the_product_declares_no_minimum`, plus the adapter
arm above kills the "orchestrator passes zero" mutant.

**R7. Gate 0's expectation that the shadow products' H4 FAILs show up in
`decision_json` is wrong, because `decision_json` is only written on GATED
attempts. REFUTED by measurement.** Since 2026-09-01, `decision_json` is
non-null on **every** EMITTED attempt: ESU6 18/18, GCZ6 22/22, NQU6 44/44, plus
2/2 on GCZ6's GATED rows. `orchestrator.py:1803` and `:1730` pass it on both
emitted paths. `h4_fail_recorded` is 0 everywhere, consistent with P7.

**R8. The gate keys on `risk` alone and never inspects T1, so a ladder whose T1
is legitimately 2R behind a deliberately tight stop is rejected on a rationale
that does not apply to it. REFUTED as unreachable.** Every LONG or SHORT signal
has its ladder overwritten by `_apply_mechanical_geometry` before it can reach a
decision: `orchestrator.py:3634-3644` on the parsed-LLM path and `:3593-3599` on
the mechanical-candidate path, and in both the failure branch rewrites the signal
to `NO_SIGNAL` rather than letting an LLM-authored ladder through. Since
`_target_prices` builds `T1 = max(1R, floor)`, "risk under the floor" and "T1
lifted off 1R" are the same set for every ladder that can reach H4. The gate
cannot reject a ladder that was not floored.

---

## Verified sound

**S1. The gate's `risk` is bit-identical to the `risk` the ladder was built
from.** `plan_trade_geometry` rounds entry at `geometry.py:495` and each
candidate stop at `:513`, then hands `_target_prices` exactly
`abs(entry_price - stop)` at `:537`. The orchestrator writes those same two
rounded numbers at `orchestrator.py:3786-3787` and the adapter reads them back
at `:1972-1973`. So `emission.py:219`'s `risk = abs(entry - stop)` is the same
float, not a re-derivation. (The `tick` half of the same claim is F6.)

**S2. `EmissionInputs.targets` is `list[float]`**, refuting the list-of-dicts
premise the brief carried. See R3.

**S3. Red-before-green is real and readable in history.** `75633a46` is six arms
committed alone, four failing on their own assertions rather than on an import
or a constructor (`'PASS' == 'FAIL'`, `KeyError: 'entry'`, `KeyError:
'achieved_r'` twice), and the message says explicitly which two were green
already and why they are mutation killers rather than red-first evidence. That
is the honest form.

**S4. The D497 resilience axis passes.** The prefactor `4db1a4e6`
(`_geometry_fails` returning `str | None` instead of a bool) touches
`src/booksmart/signals/emission.py` and the task file and **no path under
`tests/`**, so no assert moved and the seam is not a change detector. The
message also shows the mapping is total before offering the diff as evidence,
which is the clause AGENTS.md added after this repo's first prefactor got it
wrong.

**S5. The fixture-widening claim is TRUE**, verified by arithmetic rather than
taken from the commit message. Entry 3372.5, `value_area_low` 3372.2, GC
`stop_buffer_ticks` 2 and `tick` 0.10 give `stop = 3372.00` and a 5-tick risk
against a 30-tick floor, so all three fixtures were producing `T1 = max(0.5,
3.0) = 3.0`, a 6R T1 labelled 1R. They were "widening candidates rather than
casualties" exactly as claimed.

**S6.** The `targets[0]` guard - see R2.

**S7. The blast-radius correction reproduces independently.** Querying
`booksmart_data.signals` myself, GC emitted rows carrying a decision, by month:
July 8 (0 under floor, no `risk_ticks` recorded at all), August 53 (17 under),
September 20 (**4** under). The plan's "4 of 75, not 18 of 75" is right, and the
correction of D548's row from 18 to 4 is right. The 18 is the cross-product
count and 14 of those sit on ES and NQ, which are `shadow`. (The *other* number
in the same row, the 4.5x shadow ratio, is not right; that is F8.)

**S8. All three `EmissionInputs` call sites are wired**, including the easy one
to miss: `scripts/replay_emission_decision.py:180-232` resolves
`spec = get_product_for_symbol(row["instrument"])` and then
`locked_construction_params(spec.product_id)`, and `product_id` is `GC`/`ES`/`NQ`,
which are the `LOCKED_PRODUCT_PARAMS` keys. Left on the inert default the replay
would have reported the gate as not firing on history where it would have, which
is the false-clean direction; it is not left on the default.

---

## Open questions

(neither confirmed nor refuted)

- Whether `_atr_reading()` can return a different value between the first plan
  and the re-plan inside one cycle. It is re-read at `orchestrator.py:3771` on
  every call, and a transition from a reading to `None` would open the
  volatility floor and let a tighter candidate rejoin `viable`, which is a
  second and cap-independent route into F1. The two calls are milliseconds
  apart, so I judge it negligible, but I did not measure the staleness window.
- Why 2 of 53 surviving ladders sit at a T1 that is not exactly 1.00R and 7 of
  53 at a T2 that is not exactly 2.00R (F9's table). Price rounding at two
  decimals accounts for some of it; I did not separate rounding from a genuine
  second producer.
- Whether F1's conjunction has ever fired on ES or NQ. I measured the base rate
  on GC only, because GC is the only product in `enforce` and therefore the only
  one where the hole has a consequence. The shadow products would show the same
  re-plan without the suppression, so the marginal is knowable and I did not
  take it.

---

## Cull

17 raw candidates investigated: **9 verified, 8 refuted.** Two of the nine
survivors were **downgraded on live measurement** rather than on argument - F1
from BLOCKER to MAJOR (0 of 81 GC emissions hit the conjunction) and F2 from
MAJOR to MINOR (D545's own purpose is unaffected). Eight further concerns were
checked and found **sound** (S1-S8) and are recorded so the next reader does not
re-open them.

Single leg. The Codex leg did not run, so there is no second finding set to
merge, no attribution column, and no disagreement to adjudicate. Every finding
above is `opus`, and the usual protection - that a second model catches what more
reasoning from the same model does not - is absent from this gate.

By severity: **0 blocker, 1 major, 8 minor.**

## What I verified, and what I could not

| check | result |
|---|---|
| `python -m pytest tests -q`, clean tree | 7829 passed, 1 skipped, 26 deselected in 262.34s |
| `python -m ruff check --no-cache src scripts tests` | `All checks passed!`, exit 0, with a companion `echo` proving the shell ran |
| M8 mutant (`abs()` dropped from `achieved_r`), full suite | 7829 passed - **survived** (F5) |
| positive control at the same expression (`-> None`) | 2 failed, 14 passed - harness reaches the line |
| module-level re-tier probe, real `geometry` + `emission` | reproduces the F1 shape: MEDIUM passes H4, LOW re-plan is a floored ladder |
| end-to-end orchestrator probe for F1 | **did not reproduce**; recorded in F1 with the reason |
| float boundary, 8,000 exact-floor pairs per product | 0 rejected on all three (R1) |
| live GC re-tier cohort, `booksmart_data.signals` | 81 with a decision, 21 re-tiered, 6 to LOW, 6 of 6 `stop_cap_exceeded`, 0 floored (F1) |
| floored cohort, post-2026-09-01, gate's own predicate | 22 of 75 (ES 1/16, GC 4/20, NQ 17/39) - 5.5x, not 4.5x (F8) |
| SQL `t1_r > 1.05` against the gate predicate | `missed_by_sql = 0` today on all three products (F4) |
| `params.tick` vs `spec.tick_size`, all three products | equal today (F6) |
| `decision_json` presence on EMITTED attempts | ESU6 18/18, GCZ6 22/22, NQU6 44/44 (R7) |
| `achieved_r` consumers, whole repo | 2 code files: the writer and its test. No reader (F9) |
| `_format_targets` call sites | one, `formatters.py:596`; reads `price` and `label` only (F9) |
| `signal_attempts` schema | has `instrument text`, so F8's fix is available |

Not checked: the frontend build and its vitest suite (no frontend file changed
in scope); the `dotnet` bridge (untouched); anything requiring the deploy, since
the change is not deployed and the reviewed commits are code-only. The
`_atr_reading` staleness window is in open questions rather than here because I
did not measure it.

---

## VERDICT: SOUND-WITH-FIXES - 0 blocker, 1 major, 8 minor. Single leg (Codex did not run); this gate carries no cross-model check.

D548 does what it says. The gate is correct at its boundary, rejects exactly the
floored set and nothing else, was written red-before-green with the red state
readable in history, and its blast-radius correction reproduces independently.
Shipping it leaves the live path strictly safer than not shipping it, so nothing
here is a reason to hold it.

The one thing that must not be carried forward silently is F1. It is in the same
function, on the same trigger as the plan's own OPEN item, and it points the
other way: the day D552 makes the LOW cap bind, a re-tiered signal is emitted
with `"H4": "PASS"` written on its own record. Fix it before D552 closes, and
write the re-tier arm with two structural levels straddling the cap, because one
level cannot express the shape.
