# Un-blind the delta divergence gate

Work-order items 2 and 4, planned as one piece of work by operator ruling 2026-09-22. Item 2 is
"test a continuation call against price before it is sent". Item 4's delta and SVI halves are the
same defect seen from the other side, so they are here; item 4's `volume_profile` half stays with
the peer session's sprint.

Sources: `docs/signal-review/2026-09-20/past-week-diagnosis.md:109-126` for the work order,
`tasks/signal-diagnosis-2026-09-20.md` for the diagnosis, `tasks/operator-rulings.md` under
2026-09-22 for the five decisions, and `tasks/signal-diagnosis-2026-09-20/divergence-replay.md`
for the measurement that gates all of it.

## CONTRACT

**FROZEN:** 2026-09-22

**Deliverables**

1. `classify_cumulative_delta` stops reading its verdicts out of a rendered prompt line. It calls
   `axis_r_verdict` directly, the way `_has_below_floor_timeframe` next to it already does.
2. A timeframe below its delta floor may contribute a divergence and nothing else. It may not
   produce `TRENDING`, `REWARDED` or `UNREWARDED`, and it may not carry a bias.
3. The divergence read covers 5m, 10m, 15m, 30m, and 1h. 4h and 8h are excluded.
4. The below-floor divergence is published as its own input, not as the leg's `state`. The `state`
   enum, `_COUNTER_STATES` and the B1 collapse keep exactly the behaviour they have today.
5. A continuation that trips the new divergence still emits. It drops one conviction step and
   widens its plan. It is never blocked and its side is never flipped.
6. The SVI residual is measured before it is changed: why `ESZ6:CME` still reports `stale_clock` on
   38% of panels after the repoint, when NQ is at 13% and GC at 10%.

**Checks that decide done**

- `PYTHONPATH=src python -m pytest tests -q` passes and `python -m ruff check --no-cache src
  scripts tests` is clean, both shown.
- Every behaviour change has its failing test committed first, on its own, then the code that turns
  it green. Each new guard is mutated, the mutant is killed, and the mutation is applied at the seam
  the caller observes rather than at the line the test names.
- A prefactor that moves code touches no test file. If it forces an edit to an assertion, that is a
  change detector and it is reported.
- Re-running `tasks/signal-diagnosis-2026-09-20/divergence_replay.sql` after the change, over the
  same window, the continuation panels that report a divergence move from 2 of 31 toward the 16 the
  replay predicts.
- **The continuation count does not fall.** This is the standing instruction and it is the single
  number that decides whether the item shipped or misfired. Measured as `CONTINUATION_UP` plus
  `CONTINUATION_DOWN` panels per day, over a full week after the change, against the 31 of the week
  to 09-22.

**Anti-goals**

- Do not change `REWARD_DELTA_FLOOR`, `REWARD_RETURNS_FLOOR_POINTS` or
  `PromptBuilder._format_reward_check`. The floor is correct for the prompt, which has a budget.
  The defect is that a budget filter became a truth filter, not that the budget is wrong.
- Do not block a continuation on a divergence, and do not flip its side. Flipping is ruled against
  in `docs/mech-dimension-feasibility.md` section 3.
- Do not widen `_COUNTER_STATES` or change what `DIVERGENT` means as a state.
- Do not touch `volume_profile`. It belongs to the peer session's sprint.
- Do not add a timeframe weight. None exists, and inventing one is the deviation
  `_majority_delta_bias` already documents at `ai/mech_dimensions.py:278-290`.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| The mech delta classifier reads its verdicts by parsing `PromptBuilder._format_reward_check`'s rendered output | mechanism | `ai/mech_dimensions.py:246-256` | 2026-09-22 |
| That renderer drops every timeframe whose `abs(delta)` is below its floor | mechanism | `ai/prompt_builder.py:2016-2045`, the `v.below_floor` continue | 2026-09-22 |
| `below_floor` is explicitly not a reason to withhold a verdict | mechanism | `indicators/delta/reward.py:78-83` docstring | 2026-09-22 |
| Over the 31 continuation panels, 47 of 217 timeframe verdicts clear the delta floor and 170 do not | measured | `tasks/signal-diagnosis-2026-09-20/divergence_replay.sql` | 2026-09-22 |
| All 217 timeframe rows were evaluable; none was lost to missing delta, anchor, coverage, staleness, or span | measured | same script, third result set, all zero | 2026-09-22 |
| With the floor off and the set at 5m to 1h, 16 of 31 continuation panels report a divergence, against 2 today | measured | same script, first result set | 2026-09-22 |
| 1h flags two panels that no shorter timeframe flags | measured | same script: 14 at 5m to 30m, 16 at 5m to 1h | 2026-09-22 |
| The replay disagrees with the control on 2 of 31 panels, so its counts carry about 6.5% error | measured | same script, fourth result set | 2026-09-22 |
| `window_fill_pct` is persisted nowhere, so the replay assumes it passes and its counts are upper bounds | observed | column absent from `public.delta_metrics`; `axis_r_verdict` gates on it at `reward.py:104-106` | 2026-09-22 |
| Zero of the window's 18 DIVERGENT panels reached `flow_agreement = COHERENT` | measured | `staging_mech_directives`, delta state crossed with `flow_agreement`, 426 panels | 2026-09-22 |
| `CONTINUATION_UP` requires `flow_agreement == "COHERENT"` and reads `not r3_raw` only after it, in the same conjunction | mechanism | `ai/mech_directive.py:885-893` | 2026-09-22 |
| A `cumulative_delta` DIVERGENT finding always carries bias NEUTRAL | mechanism | `ai/mech_dimensions.py:351-358`, the third positional argument | 2026-09-22 |
| `_counter_state_blocks` returns True for a counter-state leg whose bias sign is 0, and DIVERGENT is `cumulative_delta`'s counter-state | mechanism | `ai/specialists/fusion.py:75-78`, `:107-111` | 2026-09-22 |
| Therefore a DIVERGENT delta leg removes the panel from the continuation branch before R3 is read | mechanism | the three rows above taken together; not separately measured | 2026-09-22 |
| Therefore relaxing R3 alone would still lose 14 to 21 of the 31 continuations | mechanism | the row above and the 18-panel row; not separately measured | 2026-09-22 |
| A conviction downgrade already exists as a rule modifier and R3 can copy its shape | mechanism | the R5 and R7 maps at `ai/mech_directive.py:741-754` | 2026-09-22 |
| SVI is degraded on 212 of 426 panels: `stale_clock` 198, `warmup` 14 | measured | `staging_mech_directives`, `findings.svi.failure_class` | 2026-09-22 |
| The repoint cut `stale_clock` from 76% and 79% on the U6 contracts to 38% on ES, 13% on NQ, 10% on GC | measured | same query split by instrument and by 2026-09-21 | 2026-09-22 |
| ABSORBING fired on 1 of 426 panels | measured | same query | 2026-09-22 |
| Calling `axis_r_verdict` directly keeps the product-scoped floors, because it reads `REWARD_DELTA_FLOOR` at call time and `configure_reward_floors` rebinds that dict per product | mechanism | `indicators/delta/reward.py:13-18` and `:100`; the same reasoning at `ai/mech_dimensions.py:238` | 2026-09-22 |
| The four test files the steps verify against are `tests/indicators/test_delta_reward.py`, `tests/ai/test_mech_dimensions_cumulative_delta.py`, `tests/ai/test_mech_inputs.py` and `tests/ai/test_mech_directive.py` | measured | `Get-ChildItem -Recurse tests -Filter *.py` matched against the names the steps used | 2026-09-22 |
| All four are green at HEAD and the slowest takes 16.4 s of wall clock, inside Cline's 30 s kill | measured | each run as `PYTHONPATH=src python -m pytest <file> -q`, timed: 6.4 s, 12.7 s, 15.0 s, 16.4 s | 2026-09-22 |
| R5's shape is three sites: the directive text, the conviction map, and a `p -= 0.05` it shares with R7 | mechanism | `ai/mech_directive.py:684-685`, `:741-747`, `:763-764` | 2026-09-22 |
| A new `SynthInputs` field takes four edits, not one | mechanism | the precedent's four sites: `ai/mech_directive.py:322`; `ai/mech_inputs.py:105`, `:446-448`, `:529` | 2026-09-22 |
| `mech_directive.py` carries no plan-width parameter, so a wider plan is the downstream consequence of a lower conviction tier rather than a value this change sets | observed | every `conviction` hit in the file is the map, `base_p` at `:757`, the label at `:1066` and the guard at `:1070`; no width term among them | 2026-09-22 |

Two claims deliberately absent, because neither is measurable before the change ships. Whether the
divergence read improves the win rate, and whether the emission count holds. Both are in the
checks above as forward tests, and the second one is the go or no-go.

⚠️ **The readiness pass of 2026-09-22 checked every anchor above against the code rather than
accepting it, added the last six rows, and split the old fusion row into the four rows at 74 to 77.
Three of its findings are corrections, and each one would have cost the implementer a step.** The
`fusion.py` anchor named a path that does not exist: the file is `ai/specialists/fusion.py` and the
constant opens at `:75`. All four test files the steps named were absent from the tree, so every
step's verification command would have failed at collection before running anything. And the
`SynthInputs` precedent is four sites rather than the one the step cited, so an implementer
following it literally would have hit a `TypeError` on the constructor.

Everything else held. The anchors at `mech_dimensions.py:246-256` and `:278-290`,
`prompt_builder.py:2016-2045`, `reward.py:78-83` and `:104-106`, `mech_directive.py:885-893` and
`:741-754`, and `mech_inputs.py:529` are all exact.

## STATUS

**STATUS:** IMPLEMENTED on branch `divergence-gate`, priority row 8. Steps 1 to 8 are done. Not on
`main` and not deployed: `src/` needs the rebuild in `scripts/deploy.ps1`.
**LAST UPDATED:** 2026-09-27T13:10Z, at the close.
**DONE:**
- Steps 1 to 6, one Space Bunny leg, branch `divergence-gate` at `d3c3eae5`: `6f30be32` guard,
  `dd4f2393` prefactor (no test file touched), `77f99a00` red, `3a78d6c9` green, `c48d42dc` red,
  `d3c3eae5` green.
- Step 8.1: both reds fail for their stated reason in a detached worktree. `77f99a00` gives 5 failed,
  45 passed, each `AttributeError: 'SynthInputs' object has no attribute
  'delta_divergent_timeframes'`; `c48d42dc` gives 2 failed, 156 passed, the two R3b arms, confirmed
  under `--tb=short`.
- Step 8.2: all six mutants killed at the caller's seam and reverted, tree clean after: below-floor
  out of the comprehension 9 failed, `1h` out 2, `4h` in 1, floor inside `divergent_timeframes` 3,
  downgrade map deleted 2, regime condition dropped 1.
- Step 8.3 on `d3c3eae5`: 8594 passed, 1 skipped, 26 deselected; ruff clean.
- Step 8.4 and 8.5: `tasks/signal-diagnosis-2026-09-20/divergence-replay.md`, the re-run and the
  emission floor. The same window reproduces 16 of 31; the open window flags 34 of 60. R3b would
  have stopped 0 of 22 continuation emits in the week to 09-22 and 1 of 36 to the 09-25 close.
- Step 7: the finding under Step 7. No SVI defect.
- Step 8.6: D610 carries the shas and both measurements.
- The go to implement: "continue to work down the list" (2026-09-27, `tasks/operator-rulings.md`),
  read as the go for each row in list order. That reading is mine, under D298, and this is row 8.
- Worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-divergence`, branch `divergence-gate`,
  cut from `main` at `592bb0c4`.
- Baselines at `592bb0c4`, each file on its own, every one green and none over 10 s:
  `tests/ai/test_mech_dimensions_cumulative_delta.py` 37, `tests/ai/test_mech_inputs.py` 45,
  `tests/ai/test_mech_directive.py` 155, `tests/ai/test_mech_directive_wiring.py` 48,
  `tests/ai/test_mech_directive_flow_seam.py` 11, `tests/indicators/test_delta_reward.py` 27.
- D610 allocated in `docs/work-inventory.md` for this row's coding decisions, commit `471594b7`.
- Ruling recorded, `tasks/operator-rulings.md`, commit `c2ea7f57`.
- Replay written and run: `tasks/signal-diagnosis-2026-09-20/divergence_replay.sql`, report at
  `tasks/signal-diagnosis-2026-09-20/divergence-replay.md`.
- Open question 3 from the ruling is settled by that replay: **1h is in.** It contributes two
  panels no shorter window flags, and unlike 4h and 8h it is not covered by the prohibition at
  `skills/specialists/cumulative_delta.md:85`, which is about delta surviving a session boundary.
  This was a coding decision and it was mine to take. It is the item most worth revisiting once a
  week of forward data exists.
- The fusion collapse was found while checking the premise, and it changes the shape of the fix.
  Deliverable 4 exists because of it.
- Readiness pass, 2026-09-22, by the second session on this tree. Every anchor in the Premises
  table and the Steps was checked against the code rather than accepted. Three were wrong and are
  corrected: the `fusion.py` path, all four test-file paths, and the one-site reading of the
  `SynthInputs` precedent. The contract is frozen unchanged; everything learned sits below it.
**NEXT:** Merge `divergence-gate` into the next deploy batch, whose review covers it, and put the
deploy question to the operator with the floor count (1 of 36) and the R3b note's wording. Nothing
here ships before a go in words.
**DECIDED:**
- The five decisions of 2026-09-22, recorded in full in `tasks/operator-rulings.md`. In short: a
  below-floor timeframe may say DIVERGENT and nothing else; a fired divergence keeps the emission
  at lower conviction rather than blocking it; the read covers the short end; the SVI leg joins
  this item; items 2 and 4 are one piece of work.
- 1h is in, see DONE.
- The new divergence gets its own input rather than a new state, so B1's calibration is untouched.
  `SynthInputs.svi_pressure_price_divergence` is the existing precedent for exactly this shape.
- **Deliverable 3's window restriction applies to the NEW below-floor divergence only. The existing
  above-floor DIVERGENT state keeps reading every timeframe it reads today.** Both readings fit the
  contract's words, they produce different shipped behaviour, and an implementer would otherwise
  pick one by coin flip. Narrowing the state path would silently remove DIVERGENT findings that
  4h and 8h raise today, which changes which panels B1 collapses; anti-goal 3 forbids changing what
  DIVERGENT means as a state, and deliverable 4 says the state keeps exactly today's behaviour.
  The `cumulative_delta.md:84-86` prohibition that justifies excluding 4h and 8h is about reading a
  post-boundary gap as a divergence, which is the new read's job and not the state's. Coding
  decision, taken in the readiness pass.
- **The new conviction modifier copies two of R5's three sites and not the third.** It appends its
  own `fired` line and it applies the same one-tier downgrade map, but it does **not** join the
  `p -= 0.05` at `:763-764`. Deliverable 5 names two effects, a conviction step and a wider plan;
  primary_p is a calibrated number and moving it is a third effect nobody asked for. Coding
  decision, taken in the readiness pass, and the cheapest one to reverse if the operator wants R5's
  shape copied whole.
- **The Steps were restructured on 2026-09-27, before the dispatch** (coding decisions, mine,
  recorded in D610). Three reasons, each checked against the code at `592bb0c4`:
  1. The old step 2 could not go red. The renderer already drops every below-floor row, so "a
     payload of below-floor rows never yields TRENDING" passes at HEAD, and the swap in the old
     step 3 is behaviour-preserving. That swap is a prefactor, so it now goes first, as a guard
     that passes at HEAD, then the prefactor with no test file touched.
  2. The old step 5 asked for a `fired` line naming which timeframes disagreed, and a `bool` field
     can't carry names. The field is `delta_divergent_timeframes: tuple[str, ...] = ()`, a tuple
     because `SynthInputs` is frozen and its other sequences are tuples, and in window order
     (`5m, 1h`), which reads better in the digest than `sorted`'s `1h, 5m`.
  3. `divergent_timeframes` lands in the same commit as its first caller, so no step adds a
     function nothing calls.
- **The rule is named R3b** and fires on `CONTINUATION_UP` and `CONTINUATION_DOWN` only. A reversal
  already reads against the trend, and deliverable 5 names continuations. Its note must never
  contain the word `WAIT`: `scripts/probe_a2_reachability.sql` reads `rules_fired NOT LIKE
  '%WAIT%'` as "reached regime selection".
- **The prefactor also deletes `import re` and `from booksmart.ai import prompt_builder`** from
  `mech_dimensions.py`, orphans the swap makes (grep at `592bb0c4`: the regex and `_reward_verdicts`
  were their only users).
**OPEN:**
- Whether 80% is reachable at the current ladder at all. Unchanged, and it belongs to the work
  order rather than to this plan.
- **The emission floor, measured, and it goes to the operator with the deploy.** A tier down also
  lowers the emission score in `signals/emission.py`: `conv_mult` and `declared_conf` together cost
  1.0 from STRONG to MODERATE and 0.75 from MODERATE to WEAK, against a floor of 2.5. On the stored
  record R3b would have stopped 0 of 22 continuation emits in the week to 09-22 and 1 of 36 to the
  09-25 close (attempt 23520, GC LONG, 2026-09-23T08:10Z, MODERATE at net 3.0). The ruling says a
  divergence keeps the emission; one in 36 doesn't.
- **The R3b note is text a trader reads** (the digest's KEY EVIDENCE renders it as `[CONFLICT
  R3b]`), so its wording goes to the operator: `delta and price disagree on 5m, 1h — downgrade one
  tier`, modelled on R5's.

## Steps

Revised 2026-09-27 before the dispatch; the reasons are in DECIDED. Steps 1 to 6 are the leg's,
one commit each. Steps 7 and 8 belong to the dispatching session.

Every command handed to the leg finishes inside 120 seconds, opencode's cap, and each file set
below runs in 10 s or less. The whole-suite run and the lint belong to the dispatching session.
In the worktree, run pytest only as `python -m pytest -o "pythonpath=src ." <files> -q -p
no:cacheprovider` with `PYTHONPATH` unset: the editable install resolves `booksmart` to the sibling
repo, and the `-o` form puts this tree first.

The code blocks below are at their real indentation in the file, so copy them as written. Every
find text appears once in its file at `592bb0c4`.

| Set | Files | At `592bb0c4` |
|---|---|---|
| `CD` | `tests/ai/test_mech_dimensions_cumulative_delta.py` | 37 passed |
| `MI` | `tests/ai/test_mech_inputs.py` | 45 passed |
| `MD` | `tests/ai/test_mech_directive.py` | 155 passed |
| `SEAM` | `tests/ai/test_mech_directive_wiring.py tests/ai/test_mech_directive_flow_seam.py tests/indicators/test_delta_reward.py` | 86 passed |

### Step 1: guard, a test that passes now

`tests/ai/test_mech_dimensions_cumulative_delta.py` only. Find this line:

```python
# ── the per-TF layer resolves through the production renderer ────────────────
```

Replace it with this block, which ends with the same line:

```python
# ── a below-floor row sets no state (D610) ───────────────────────────────────


@pytest.mark.parametrize(
    ("sign", "scale"),
    [(1, 1.5), (-1, 1.5), (1, 0.5)],
    ids=["rewarded", "divergent", "unrewarded"],
)
def test_below_floor_rows_alone_read_balanced_whatever_their_verdict(sign, scale):
    ctx = _ctx({
        name: _tf(_floor(name) * 0.5, sign * _returns_floor(name) * scale)
        for name in ("5m", "1h")
    })
    f = classify_cumulative_delta(ctx, None, NOW)
    got = (f.state, f.bias, f.degraded)
    assert got == ("BALANCED", "NEUTRAL", False), f"below-floor rows set {got}"


@pytest.mark.parametrize("sign", [1, -1], ids=["unrewarded", "divergent"])
def test_below_floor_rows_cannot_outvote_an_above_floor_verdict(sign):
    ctx = _ctx({
        "5m": _tf(_floor("5m") + 100, _returns_floor("5m") + 1),
        "10m": _tf(_floor("10m") * 0.5, sign * (_returns_floor("10m") - 1)),
        "15m": _tf(_floor("15m") * 0.5, sign * (_returns_floor("15m") - 1)),
    })
    f = classify_cumulative_delta(ctx, None, NOW)
    got = (f.state, f.bias)
    assert got == ("TRENDING", "LONG"), f"two below-floor rows outvoted 5m: {got}"


# ── the per-TF layer resolves through the production renderer ────────────────
```

Expect `CD` 42 passed. These pass at HEAD because the renderer already drops below-floor rows; they
exist to hold Step 2 to the same behaviour, and Step 8's first mutant proves they can fail. Commit
message: `dg-msg-1.txt`.

### Step 2: prefactor, read the verdicts without the renderer

`src/booksmart/ai/mech_dimensions.py` only. Touch no test file.

2a. Find:

```python
    verdicts = _reward_verdicts(timeframes)
```

Replace it with:

```python
    verdicts = {
        name: v.verdict
        for name, tf in timeframes.items()
        if isinstance(tf, dict)
        and (v := axis_r_verdict(name, tf)) is not None
        and not v.below_floor
        and v.verdict != "FLAT"
    }
```

Those four conditions are the renderer's own (`ai/prompt_builder.py:2033-2038` at `592bb0c4`), in
the same order, over the same iteration, so the result is the same dict.

2b. Delete this block and the two blank lines after it, so `def _has_below_floor_timeframe` follows
the `# ── cumulative_delta` comment after two blank lines:

```python
_REWARD_VERDICT_RE = re.compile(
    r"(\S+?)=(REWARDED|UNREWARDED|DIVERGENT)(?:\((BUY|SELL)\))?"
)


def _reward_verdicts(timeframes: dict) -> dict[str, str]:
    """``{timeframe: REWARDED|UNREWARDED|DIVERGENT}`` via the production renderer.

    Parses ``PromptBuilder._format_reward_check``'s own output. Going through the
    renderer — rather than re-implementing its predicate — is what keeps the
    classifier on the product-scoped floors and immune to a floor-table change.
    """
    line = prompt_builder.PromptBuilder._format_reward_check(timeframes)
    if not line:
        return {}
    return {m.group(1): m.group(2) for m in _REWARD_VERDICT_RE.finditer(line)}
```

2c. Delete the line `import re` and the line `from booksmart.ai import prompt_builder`. Nothing else
in the file uses either.

Expect `CD` 42, `MI` 45, `MD` 155 and `SEAM` 86 passed, and a search of the file for
`_reward_verdicts`, `_REWARD_VERDICT_RE` and `prompt_builder` finds nothing. Commit message:
`dg-msg-2.txt`.

### Step 3: red, the published input

`tests/ai/test_mech_inputs.py` only.

3a. Find `from booksmart.core import market_holidays` and replace it with:

```python
from booksmart.core import market_holidays
from booksmart.indicators.delta import reward
```

3b. Append at the end of the file, after two blank lines:

```python
@pytest.mark.small
@pytest.mark.parametrize(
    ("signs", "expected"),
    [
        ({"5m": -1}, ("5m",)),
        ({"1h": -1}, ("1h",)),
        ({"1h": -1, "5m": -1}, ("5m", "1h")),
        ({"4h": -1, "8h": -1}, ()),
        ({"5m": 1}, ()),
    ],
    ids=["5m", "1h", "window_order", "4h_8h_excluded", "same_sign"],
)
def test_a_below_floor_delta_divergence_is_published_in_window_order(
    signs: dict[str, int], expected: tuple[str, ...]
) -> None:
    timeframes = {
        name: {
            "delta": reward.REWARD_DELTA_FLOOR[name] * 0.5,
            "returns_points": sign * (reward.REWARD_RETURNS_FLOOR_POINTS[name] + 1),
            "window_fill_pct": 0.9,
        }
        for name, sign in signs.items()
    }
    inputs = _inputs({"delta": {"timeframes": timeframes}}, GC, _THURSDAY)
    got = inputs.delta_divergent_timeframes
    assert got == expected, f"rows {signs} published {got}"
```

Expect `MI` `5 failed, 45 passed`, every failure `AttributeError: 'SynthInputs' object has no
attribute 'delta_divergent_timeframes'` raised at the `got =` line. That is the stated reason: the
input doesn't exist yet. An import, fixture or collection error is not red. Commit message:
`dg-msg-3.txt`.

### Step 4: green, the published input

4a. `src/booksmart/indicators/delta/reward.py`. Find:

```python
    # Same sign below the returns floor, or exactly flat returns.
    return AxisR("UNREWARDED", side, below_floor)
```

Replace it with:

```python
    # Same sign below the returns floor, or exactly flat returns.
    return AxisR("UNREWARDED", side, below_floor)


def divergent_timeframes(timeframes: dict, windows: tuple[str, ...]) -> tuple[str, ...]:
    """The names in ``windows``, in that order, whose delta and price disagree.

    Reads the verdict and not the floor: a below-floor row is a small reading,
    not a false one (see ``AxisR``), so it can carry a divergence.
    """
    out = []
    for name in windows:
        tf = timeframes.get(name)
        if not isinstance(tf, dict):
            continue
        v = axis_r_verdict(name, tf)
        if v is not None and v.verdict == "DIVERGENT":
            out.append(name)
    return tuple(out)
```

It calls `axis_r_verdict` and never copies `REWARD_DELTA_FLOOR`: `configure_reward_floors`
rewrites that dict per product, and `reward.py:16-18` says why a copy freezes gold's floors.

4b. `src/booksmart/ai/mech_directive.py`. Find `    svi_pressure_price_divergence: bool = False`
and replace it with:

```python
    svi_pressure_price_divergence: bool = False
    delta_divergent_timeframes: tuple[str, ...] = ()
```

4c. `src/booksmart/ai/mech_inputs.py`, four edits.

The import. Find `from booksmart.core.market_hours import ET_TZ` and replace it with:

```python
from booksmart.core.market_hours import ET_TZ
from booksmart.indicators.delta.reward import divergent_timeframes
```

The provenance map. Find the `"svi_pressure_price_divergence"` line of `KEYMAP` and replace it with:

```python
    "svi_pressure_price_divergence": "ctx['svi']['pressure_price_divergence']",
    "delta_divergent_timeframes": "ctx['delta']['timeframes'] via reward.divergent_timeframes, 5m to 1h",
```

The windows. Find the end of `KEYMAP`:

```python
    "vol_30m": "ladder['30m']['vol_regime']",
}
```

and replace it with:

```python
    "vol_30m": "ladder['30m']['vol_regime']",
}

# 4h and 8h survive the daily CME reset, so a gap there is expected and not a
# divergence (skills/specialists/cumulative_delta.md:84-86, D610).
_DIVERGENCE_WINDOWS = ("5m", "10m", "15m", "30m", "1h")
```

The computation. Find `    svi_div = bool(svi.get("pressure_price_divergence"))` and replace it
with:

```python
    svi_div = bool(svi.get("pressure_price_divergence"))

    # ── ctx: below-floor delta divergence, 5m to 1h (D610) ──────────────────────
    delta_tfs = _section(ctx, "delta").get("timeframes")
    delta_divergent = divergent_timeframes(
        delta_tfs if isinstance(delta_tfs, dict) else {}, _DIVERGENCE_WINDOWS
    )
```

The kwarg. Find `        svi_pressure_price_divergence=svi_div,` and replace it with:

```python
        svi_pressure_price_divergence=svi_div,
        delta_divergent_timeframes=delta_divergent,
```

The leg's `state` doesn't change, so `_COUNTER_STATES` sees exactly what it sees today. Expect `MI`
50, `CD` 42, `MD` 155 and `SEAM` 86 passed. Commit message: `dg-msg-4.txt`.

### Step 5: red, the downgrade

`tests/ai/test_mech_directive.py` only. Find this line:

```python
# ── squeeze_watch: arm / carry / supersede / NONE ────────────────────────────
```

Replace it with this block, which ends with the same line:

```python
@pytest.mark.parametrize("case", [continuation_up, continuation_down], ids=["up", "down"])
def test_r3b_drops_a_continuation_one_tier_and_keeps_its_side(case):
    plain = synth(case(3))
    flagged = synth(replace(case(3), delta_divergent_timeframes=("5m", "1h")))
    assert plain.regime in {"CONTINUATION_UP", "CONTINUATION_DOWN"}
    assert plain.conviction == "STRONG"
    assert (flagged.regime, flagged.bias) == (plain.regime, plain.bias)
    assert flagged.conviction == "MODERATE", f"{flagged.regime} kept {flagged.conviction}"
    assert any(r.startswith("R3b ") for r in flagged.rules_fired), flagged.rules_fired


def test_r3b_leaves_a_reversal_alone():
    plain = synth(reversal_bottom())
    flagged = synth(replace(reversal_bottom(), delta_divergent_timeframes=("5m",)))
    assert plain.regime == "REVERSAL_BOTTOM"
    assert (flagged.regime, flagged.conviction) == (plain.regime, plain.conviction)
    assert not any(r.startswith("R3b") for r in flagged.rules_fired), flagged.rules_fired


# ── squeeze_watch: arm / carry / supersede / NONE ────────────────────────────
```

Expect `MD` `2 failed, 156 passed`: both arms of the first test fail on the `flagged.conviction ==
"MODERATE"` line, reading `STRONG`. The second test passes now; it is the declared control, and
Step 8's last mutant proves it can fail. Commit message: `dg-msg-5.txt`.

### Step 6: green, the downgrade

`src/booksmart/ai/mech_directive.py` only. Find:

```python
    if r7:
        conviction = {
            "STRONG": "WEAK",
            "MODERATE": "WEAK",
            "WEAK": "WEAK",
            "WAIT": "WAIT",
        }[conviction]
```

Replace it with:

```python
    if r7:
        conviction = {
            "STRONG": "WEAK",
            "MODERATE": "WEAK",
            "WEAK": "WEAK",
            "WAIT": "WAIT",
        }[conviction]

    # R3b (D610): keeps the continuation and its side, one tier down; stays out of p -= 0.05.
    if inputs.delta_divergent_timeframes and regime in {"CONTINUATION_UP", "CONTINUATION_DOWN"}:
        conviction = {
            "STRONG": "MODERATE",
            "MODERATE": "WEAK",
            "WEAK": "WEAK",
            "WAIT": "WAIT",
        }[conviction]
        tfs = ", ".join(inputs.delta_divergent_timeframes)
        fired.append(("R3b", f"delta and price disagree on {tfs} — downgrade one tier"))
```

It never joins `r3_raw`, which blocks the continuation, and there is no plan-width value to set: a
wider plan follows from the lower tier. Expect `MD` 158, `MI` 50, `CD` 42 and `SEAM` 86 passed.
Commit message: `dg-msg-6.txt`.

### Step 7: the SVI residual, measurement first

The dispatching session's. Why `ESZ6:CME` still reports `stale_clock` on 15 of 39 panels after the
repoint. `diagnose` binds: phase 0 is a grep for `stale_clock` across `tasks/` and `docs/`, phase 1
is one command with its output pasted, and the control is why NQ at 13% and GC at 10% do not have
the same cause. No change is made until that returns. If the residual is a property of ES's volume
rather than a defect, that is the finding and it is recorded rather than fixed.

**Finding, 2026-09-27: no SVI defect; ES's residual is its volume.** Every `stale_clock` panel from
the repoint (2026-09-20T21:00Z) to the 09-25 close, sorted into one cause each by
`svi_probe5.sql` (saved beside the replay as `tasks/signal-diagnosis-2026-09-20/svi_stale_causes.sql`):

| Product | Panels | Bridge feed late | Process freeze, 09-22 | Quiet tape | Stale |
|---|---|---|---|---|---|
| ES | 123 | 10 | 2 | 30 | 42 |
| NQ | 123 | 10 | 2 | 2 | 14 |
| GC | 126 | 10 | 2 | 0 | 12 |

- **Bridge feed late** is `bridge.feed_age_seconds` over 60 s in the two minutes before the panel,
  the same ten panels on every product. Six are the 22:00Z reopens of 09-21, 09-22 and 09-23 at
  about 3,600 s, which is the daily halt and correct. Four are on 09-24, at 19:00Z (4,185 s),
  20:00Z (7,115 s) and the 22:00Z reopen twice (12,943 s); the GC trade-id lag reached 44 minutes
  at 18:23Z that day. Late-feed panels are the subject of `tasks/feed-age-gate-2026-09-26.md`.
- **Process freeze** is the two 09-22 wedge windows, 09:0xZ and 11:2xZ, where the GC log has the
  heatmap grid 3,239.5 s and 3,813.1 s off the wall clock and scheduled jobs missed.
- **Quiet tape** on ES is 24 panels with less than one 4,000-lot bucket traded in the 30 minutes
  before, 5 whose last bucket took over 30 minutes to fill, and 1 at the Sunday open before the
  first bucket. ES's overnight median bucket takes 1,277 s, against NQ's 861 s on a 1,500-lot
  bucket and GC's 350 s on 400 lots, so ES is the product whose tail crosses the 1,800 s gate.

The gate reads `trade.exchange_timestamp`, so a late feed or a frozen process correctly reads
stale; every stale panel has a cause that isn't SVI. Ruled out for the 09-24 lateness: a
per-trade exception (no error lines in `booksmart.log.1`), an SVI tracker stall (it closed buckets
#585 at 19:03:20Z and #590 in memory), and aggressor loss. Recorded, not fixed, as the step says.
Whether ES's bucket size should change is a calibration question this plan doesn't own.

### Step 8: close

The dispatching session's.

1. Check each red commit fails for its stated reason: check out Step 3's and Step 5's commits in a
   detached worktree and run `MI` and `MD` there.
2. Mutation, at the seam the caller observes. Each mutant is applied, confirmed to fail the named
   test, and reverted:
   - drop `and not v.below_floor` from Step 2's comprehension: Step 1's tests fail;
   - drop `"1h"` from `_DIVERGENCE_WINDOWS`: Step 3's `1h` and `window_order` arms fail;
   - add `"4h"` to `_DIVERGENCE_WINDOWS`: the `4h_8h_excluded` arm fails;
   - require `not v.below_floor` inside `divergent_timeframes`: every non-empty Step 3 arm fails;
   - delete Step 6's downgrade map: Step 5's first test fails;
   - drop Step 6's regime condition: Step 5's second test fails.
3. The full suite (`PYTHONPATH=src python -m pytest tests -q`) and the lint
   (`python -m ruff check --no-cache src scripts tests`), both shown.
4. Re-run `tasks/signal-diagnosis-2026-09-20/divergence_replay.sql` and record the counts beside
   the old ones in `tasks/signal-diagnosis-2026-09-20/divergence-replay.md`.
5. The emission floor (OPEN): from the stored emission decisions of the week to 2026-09-22, count
   the continuation emissions whose score sits within the tier-down cost of the 2.5 floor, 1.0 for
   STRONG and 0.75 for MODERATE. Find the table through `information_schema`, never by assuming it.
   The count goes to the operator with the deploy question.
6. D610 gets the six shas. Its forward test is already in the row: the continuation count, one
   week after the deploy, against 31.

`src/` needs a rebuild, so none of this is live until `scripts/deploy.ps1` runs. The branch merges
into the next deploy batch, whose review covers it; say so in the close rather than reporting the
change as shipped.
