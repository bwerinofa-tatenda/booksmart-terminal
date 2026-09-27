# Package B, steps B1 to B7: the leg's report

**STOPPED at B3, verify row 6.** B1 and B2 are committed. B3's four source files are
written and correct in substance, but one of B3's own verify commands exits non-zero
where the plan says it passes, and the missing piece is an edit to an `assert` in a
test file that no step of the plan authorises. B4 to B7 were not started.

**Working tree at the time of writing.** HEAD is `7c20ce9c`. Four files are modified
and uncommitted, which is B3's whole content:

```
 M scripts/specialist_scenarios.py
 M src/booksmart/ai/mech_dimensions.py
 M src/booksmart/ai/specialists/contract.py
 M src/booksmart/ai/specialists/registry.py
```

Nothing under `skills/` left this worktree, no `BRIEF-*.md` file was touched, no
`.env` was written, and no database, docker or `npx` command was run.

## The shell check

```
$PSVersionTable.PSVersion.Major
5
```

`git rev-parse --short HEAD` printed `a8bcaa01`, `git rev-parse --abbrev-ref HEAD`
printed `candles-specialist`, and `git status --short` listed only the three untracked
briefs. Both preconditions passed, so the leg proceeded.

## The commits

```
$ git log --oneline a8bcaa01..HEAD
7c20ce9c test(candles): pin the seventh specialist
34847d79 feat(candles): add the candles specialist prompt
```

B3 has no commit. Its verify table did not pass, so it was not committed as green.

## B1, the prompt file

Files: `skills/specialists/candles.md`, created from the fenced body of section V6.

| command | result |
|---|---|
| `python -c "import pathlib; t = pathlib.Path('skills/specialists/candles.md').read_text(encoding='utf-8'); print(len(t.splitlines()), 'SPECIALIST: candles' in t, '{{' in t, t.isascii(), t.endswith('\n'))"` | `113 True False True True` |
| `python -m pytest -o pythonpath=src tests/ai/test_skill_dimension_ledger.py -q -p no:cacheprovider` | `26 passed in 3.17s` |

**This differs from the plan, and the difference is the plan's, not the copy's.** The
step says the first command prints `102 True False True True`. It prints `113`. The four
booleans are right, and the first line and last line of the file are the ones the step
names. The line count is the only thing that differs, and 113 is what an exact copy of
V6 is:

- The body of V6's fence, measured at this HEAD, is 113 lines (plan lines 264 to 376).
- It was 113 lines at every one of the eight commits on this branch that touched the
  plan: `f09675dc`, `d799ac6a`, `45ed564c`, `1a91e3bc`, `dcfdc893`, `38deca11`,
  `aae69237`, `973c41cf`. The `102` claim is present at each of them too, so this is
  not drift from a later edit. The plan's two halves disagree with each other, and
  neither has moved.
- The committed blob was compared against that block line for line: 113 lines, byte for
  byte equal, LF only, one trailing newline, no CRLF. The working copy equals the blob.

I did not drop or reword anything to reach 102. The step says to fix the copy and never
the number, and there was no copy error to fix. The plan's own note at line 1372 says
that a count which differs while the command exits 0 is reported and the leg continues,
so the leg continued. `skills/specialists/candles.md` is inert on the live mount
whatever its length, because the deployed image's roster has six keys (P61, P63).

## B2, the red

Every command below was run on its own. The plan requires this state to fail.

| command | last lines of output |
|---|---|
| `tests/ai/test_mech_candles.py` | exit 2. `E ImportError: cannot import name 'classify_candles' from 'booksmart.ai.mech_dimensions'`, `ERROR tests/ai/test_mech_candles.py`, `1 error in 4.07s` |
| `tests/ai/test_specialist_registry.py` | `FAILED test_exactly_seven_keys`, `FAILED test_each_prompt_emits_its_own_label_uniquely`, `2 failed, 6 passed in 7.71s` |
| `tests/ai/test_specialist_scenarios_coverage.py` | `FAILED test_roster_has_seven_keys_with_enum_and_defer_state`, `1 failed, 7 passed in 3.96s` |
| `tests/ai/test_specialist_contract.py` | `FAILED test_sample_covers_every_key`, `1 failed, 33 passed in 4.09s` |
| `tests/ai/test_mech_bias_cycle.py` | `5 failed, 3 passed in 4.85s`, the five named: `test_the_mech_panel_carries_all_seven_keys_on_an_empty_ctx`, `test_the_mech_panel_reports_zero_paid_calls`, `test_a_raising_ladder_read_degrades_to_an_empty_ladder`, `test_specialists_off_but_mech_on_builds_a_panel_without_the_llm`, `test_every_key_is_no_call_even_the_ones_that_answered` |
| `tests/ai/test_mech_directive_wiring.py` | `3 failed, 45 passed in 8.09s`, the three named: `test_the_dark_modes_measure_without_swapping[llm]`, `test_the_dark_modes_measure_without_swapping[shadow]`, `test_the_measurement_survives_a_quiet_log_level` |
| `tests/test_specialist_scenarios.py` | exit 2. `E ImportError: cannot import name 'CANDLES_STATES' from 'scripts.specialist_scenarios'`, `1 error in 4.61s` |
| `tests/ai/test_specialist_panel.py` | `25 passed in 4.96s`, exit 0 |
| `ruff check --no-cache` over the eight test files | `All checks passed!` |

Every failure is a count of 6 against 7, a missing `candles` key, or one of the two
named ImportErrors, and every failure is a test the plan names. The plan's note that
`test_the_swap_is_all_or_nothing` still passes held: it is not in the failure list.

The new file `tests/ai/test_mech_candles.py` was compared against the plan's block:
180 lines, byte for byte equal. Ruff reported no `I001`, so the `--fix` rule was not
needed.

## B3, the green, and where it stopped

All six parts were applied to the four named source files, then every command in the
step's table was run on its own.

| command | plan says | got |
|---|---|---|
| `tests/ai/test_mech_candles.py` | `36 passed` | `36 passed in 3.58s` |
| `tests/ai/test_specialist_registry.py` | `8 passed` | `8 passed in 7.61s` |
| `tests/ai/test_specialist_scenarios_coverage.py` | `9 passed` | `9 passed in 3.57s` |
| `tests/ai/test_specialist_contract.py` | `37 passed` | `37 passed in 3.71s` |
| `tests/ai/test_mech_bias_cycle.py` | `8 passed` | `8 passed in 3.31s` |
| `tests/ai/test_mech_directive_wiring.py` | `48 passed` | **`1 failed, 47 passed in 4.13s`** |
| `tests/test_specialist_scenarios.py` | `144 passed` | `144 passed in 3.50s` |
| `tests/ai/test_specialist_panel.py` | `26 passed` | `26 passed in 4.02s` |
| `tests/ai/test_specialist_prompts.py` | `27 passed` | `27 passed in 3.90s` |
| `tests/ai/test_specialist_assembler.py` | `37 passed` | `37 passed in 3.42s` |
| `tests/ai/test_mech_one_line.py` | `8 passed` | `8 passed in 3.39s` |
| `tests/ai/test_mech_evidence.py` | `38 passed` | `38 passed in 3.51s` |
| `tests/ai/test_skill_dimension_ledger.py` | `26 passed` | `26 passed in 2.01s` |
| `ruff check --no-cache` over the four source files | `All checks passed!` | `All checks passed!` |

Twelve of the thirteen rows match, including the `36 passed` row the plan calls exact
and binding. One does not.

### The full output of the row that differs

```
$ python -m pytest -o pythonpath=src tests/ai/test_mech_directive_wiring.py -q -p no:cacheprovider
....................F...........................                         [100%]
=================================== FAILURES ===================================
_______________ test_parity_scores_state_and_degraded_as_a_pair _______________

caplog = <_pytest.logging.LogCaptureFixture object at 0x000001CD61DAA870>

    def test_parity_scores_state_and_degraded_as_a_pair(caplog):
        """Same STATE + different ``degraded`` counts as a DISAGREEMENT, not a match.

        Every key's DEFER state is also a legitimate computed state, so scoring
        ``state`` alone manufactures agreement between "I measured balance" and
        "I could not answer".
        """
        panel = _fixed_panel()
        mech = mech_dimensions.classify_all(_VP_ONLY_CTX, {}, datetime.now(timezone.utc))

        assert panel.findings["volume_profile"].state == mech["volume_profile"].state

        parity = mech_inputs.compare_findings(dict(panel.findings), mech)
        with caplog.at_level("INFO", logger="booksmart.ai.mech_inputs"):
            mech_inputs.log_findings_parity(parity)

        line = next(r.getMessage() for r in caplog.records if "mech-findings parity" in r.getMessage())
        # 0/6: volume_profile disagrees on ``degraded`` despite the identical STATE,
        # and the other five are present-vs-absent.
>       assert "parity 0/6" in line
E       AssertionError: assert 'parity 0/6' in 'mech-findings parity 0/7 (llm|mech, * = degraded): svi=ABSORBING|- X  cumulative_delta=BALANCED|- X  liquidity=ABSORPTION_WALL|- X  volume_profile=BALANCE|BALANCE* X  large_trades=ABSORBED|- X  options=BALANCE|- X  candles=BUYERS_HOLD_BOTH|- X'

tests\ai\test_mech_directive_wiring.py:779: AssertionError
=============================== short test summary info ===========================
FAILED tests/ai/test_mech_directive_wiring.py::test_parity_scores_state_and_degraded_as_a_pair
1 failed, 47 passed in 4.13s
exit=1
```

### Root cause

`mech_inputs.compare_findings` takes its total from the classifier registry, so the
`candles` key that B3 Part 3 added to `CLASSIFIERS` moved the rendered parity total
from `0/6` to `0/7` (P23). The test at `tests/ai/test_mech_directive_wiring.py:779`
pins that total as a substring of the log line rather than comparing `parity.total`, so
it moves with the roster. The other two parity assertions in the same file, which the
plan does name, compare `parity.total` and did move to 7 in B2.

The plan's Part 6 lists exactly three edits in this file, and this is not one of them.
It names the prose at lines 687 and 810 as a dated record to leave alone (OPEN item
O8), so the plan read this file and did not miss the whole thing. What it did not
account for is the pair at lines 777 and 779: a comment reading `# 0/6:` and the
`assert` beneath it. Those are the only two remaining sixes in the file that are not the
two prose sites the plan already ruled on, and only the `assert` fails.

### The exact change, reported not applied

At `tests/ai/test_mech_directive_wiring.py:779`:

```
    assert "parity 0/6" in line
```

becomes

```
    assert "parity 0/7" in line
```

and the comment at line 777 above it, `# 0/6: volume_profile disagrees on
``degraded`` despite the identical STATE,`, would read `# 0/7:`.

I did not apply it. It is an edit to an `assert` in a test file, no step of the plan
authorises it, and both the brief and the plan's own `## Steps` rules forbid editing an
assert to make a verify pass. The test that pins it is
`tests/ai/test_mech_directive_wiring.py::test_parity_scores_state_and_degraded_as_a_pair`.
This is a decision the session owns: it is a change to a test assertion the plan did
not enumerate.

## What else was checked

- The inserted `classify_candles` block in `src/booksmart/ai/mech_dimensions.py` was
  compared against the plan's replacement text: 77 lines, byte for byte equal.
- The two blocks of `scripts/specialist_scenarios.py`, the scenario tape and the answer
  key, were inserted verbatim from the plan rather than retyped, then compared against
  it: 15 lines and 9 lines, each byte for byte equal. `git diff --numstat` on that file
  reads `27 0`, so the insert added lines and moved nothing else, and the file's CRLF
  endings are intact.
- `src/booksmart/indicators/candles/model.py`, which B3 Part 3's new import needs, is
  present in this worktree, so Package A's leg is in this branch.

## Not done

- B4, B5, B6 and B7, and Package PC. The brief stops the leg at B8, and the B3 blocker
  is reached first.
- Nothing was written to the progress log of any task file, because the brief commits
  this report alone and the session owns the plan's STATUS.
