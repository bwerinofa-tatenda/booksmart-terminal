# Package PC report: the vote, the deny and the replay

Worktree: `candles-specialist`. Base: `9c637a91`. Steps: PC1 to PC6.

**Outcome: stopped inside PC5, after the edits landed and before the commit.** PC1 to PC4 ran
exactly as the plan writes them, and every one of their twelve verifies matched its written output
character for character, so those four commits are in the branch. PC5's edits landed, its pytest
verify is the red state the step names, and its ruff verify is not: the sidecar's
`test_candle_replay.py.txt` writes `from scripts.candle_replay import ...` into the same import
block as the two `booksmart` lines, which is what ruff accepts where the file sits under `tasks/`
and not what it accepts at `tests/`. The brief makes any ruff finding, `I001` included, a STOP, so
I did not fix it, did not run `--fix`, and did not commit PC5. PC6 never ran, `scripts/candle_replay.py`
was not run, and no S step was started. The full output is in "Verifies" and the one unapplied change
is in "What differed".

## Preflight

```
$PSVersionTable.PSVersion.Major   ->  5
git rev-parse --short HEAD        ->  9c637a91
git branch --show-current         ->  candles-specialist
git status --short                ->  ?? BRIEF-A.md
                                     ?? BRIEF-A5.md
                                     ?? BRIEF-B-resume.md
                                     ?? BRIEF-B.md
                                     ?? BRIEF-PC.md
                                     ?? BRIEF-S2-pin.md
```

The shell probe printed `5`, so the brief's first gate did not fire and I ran the second. HEAD is
the sha the brief names, the branch is the one the brief names, and the only untracked files were
the six briefs, so the preconditions held and I started.

## Commits

`git log --oneline 9c637a91..HEAD`:

```
9adeaa17 feat(signals): deny a signal a strong 15m candle opposes
295d475a test(signals): pin the gate a strong 15m candle opposes
bd365845 feat(candles): count the closed 30m lean as a fifth dimension
2817b581 test(candles): pin the candles vote as a fifth dimension
```

Four commits, one per completed step, each over exactly the paths the brief lists for that step, each
with the sidecar's `msg-PCn.txt`. `git status --short` after each of them listed only the untracked
briefs, checked every time. The pre-commit hook printed `All checks passed!` on all four. PC5 and
PC6 have no commit.

`git status --short` at the end of this leg:

```
?? BRIEF-A.md
?? BRIEF-A5.md
?? BRIEF-B-resume.md
?? BRIEF-B.md
?? BRIEF-PC.md
?? BRIEF-S2-pin.md
?? tests/test_candle_replay.py
```

`tests/test_candle_replay.py` is the PC5 red test, uncommitted and otherwise untouched. No tracked
file was modified outside the four commits, nothing was stashed, `--no-verify` was not used, and no
`BRIEF-*.md` file was touched.

## Verifies

Every pytest run used the brief's override form, `python -m pytest -o pythonpath=src <files> -q
-p no:cacheprovider`, and `PYTHONPATH` was never set. Every ruff run was
`python -m ruff check --no-cache <files>` on the files the step names. Each step below quotes the
plan's expected output and the output I got.

### PC1. RED

`python tasks/candlestick-legs/pc/edits.py VOTE_TEST TE PROV`

```
VOTE_TEST: wrote ['tests/ai/test_candles_vote.py']
TE: 19 edits applied to 5 files
PROV: 2 edits applied to 1 files
```

Three lines, exactly as the step writes them. No `COUNT` mismatch, exit 0.

Verify, the red state. Expected `19 failed, 166 passed`:

```
19 failed, 166 passed in 8.87s
```

The failures split across the six files as the step predicts, and by the same six counts:
`tests/ai/test_candles_vote.py` 6, `tests/ai/test_skill_dimension_ledger.py` 1,
`tests/ai/test_fusion_alignment.py` 2, `tests/test_prompt_builder_render_fields.py` 2,
`tests/ai/test_prod_orchestrator_unchanged.py` 3, `tests/ai/test_wp4_prompt_byte_identity.py` 5.
The error lines the step names are the ones raised: `KeyError: 'CANDLES'` on three vote arms,
`assert 0.0 == 1.0` on the LONG arm, `assert 4 == 5` on the ledger arm, and the two
`_ADDENDUM_FIVE` arms on `assert 'There are FIVE votable dimensions' in ...`.

Ruff on the six test files. Expected `All checks passed!`:

```
All checks passed!
```

Commit: `2817b581`, 7 files changed, 148 insertions(+), 23 deletions(-), `tests/ai/test_candles_vote.py`
created. The seventh path is `docs/prompt-hash-provenance.md`, which PC1's own text carries in the
red commit, and it is the only non-test file in the six steps.

One coherence check worth recording, because it is evidence rather than a restatement. Each re-pinned
golden constant in the red state differs from the render by exactly what PC2 goes on to add: the five
specialist pins by 9 characters each (for example `cumulative_delta` rendered 8646 against a pin of
8655), `BRIEF_SYS` by 121, `SIGNAL_SYS` by 69. So the re-pins and PC2's text agree exactly rather
than approximately, which is what PC2's `185 passed` then confirmed. The svi pin was not among them
and did not move, which is the step's own check that the edits reached only the files they name.

### PC2. GREEN

`python tasks/candlestick-legs/pc/edits.py PC2`

```
PC2: 76 edits applied to 17 files
```

Verify, the PC1 command. Expected `185 passed`:

```
185 passed in 6.23s
```

Then one file per command, as the step writes them:

```
tests/ai/test_fusion_flow_collapse.py    30 passed in 2.63s
tests/test_key_levels_fusion.py          48 passed in 0.27s
tests/test_wp10_fix_c_esnq.py            17 passed in 2.33s
tests/ai/test_mech_directive_wiring.py   48 passed in 6.26s
```

All four match the step's counts.

Ruff on the three `.py` files. Expected `All checks passed!`:

```
All checks passed!
```

Commit: `bd365845`, 17 files changed, 89 insertions(+), 81 deletions(-).

### PC3. RED

`python tasks/candlestick-legs/pc/edits.py GATE_TEST`

```
GATE_TEST: wrote ['tests/signals/test_emission_candles_gate.py', 'tests/signals/test_emission_wiring.py']
```

The step records that the group refuses and writes nothing if the wiring file already holds
`_candles_ctx`. It did not refuse.

Verify, the red state. Expected `13 failed`:

```
13 failed in 2.82s
```

Eleven of them are the `TypeError` the step names, and the other two are the wiring arms:

```
E   TypeError: EmissionInputs.__init__() got an unexpected keyword argument 'candles_15m_state'   (11, counted)
E   AssertionError: assert {'ai_model': 'deepseek-v4-pro', ...} is None                          (enforce arm)
E   KeyError: 'H12'                                                                             (stale arm)
```

I counted the `TypeError` lines over the same run rather than reading them off the summary, because
the step names the count as eleven and the summary only prints the fourteen test ids.

Ruff on the two files. Expected `All checks passed!`:

```
All checks passed!
```

Commit: `295d475a`, 2 files changed, 189 insertions(+), `tests/signals/test_emission_candles_gate.py`
created.

### PC4. GREEN

`python tasks/candlestick-legs/pc/edits.py PC4`

```
PC4: 8 edits applied to 2 files
```

Verify, the step's five test files. Expected `109 passed`:

```
109 passed in 4.86s
```

Ruff on the two source files. Expected `All checks passed!`:

```
All checks passed!
```

Commit: `9adeaa17`, 2 files changed, 31 insertions(+), 2 deletions(-).

### PC5. RED. STOPPED

`python tasks/candlestick-legs/pc/edits.py REPLAY_TEST`

```
REPLAY_TEST: wrote ['tests/test_candle_replay.py']
```

Verify, the red state. Expected `1 error` on `ModuleNotFoundError`:

```
ImportError while importing test module 'tests/test_candle_replay.py'.
tests\test_candle_replay.py:7: in <module>
    from scripts.candle_replay import cap_raised, denies, outcome_of, payload_at, vote_of
E   ModuleNotFoundError: No module named 'scripts.candle_replay'
=========================== short test summary info ===========================
ERROR tests/test_candle_replay.py
!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.48s
```

That is the red state the step names.

Ruff on the file. Expected `All checks passed!`, got `I001`:

```
I001 [*] Import block is un-sorted or un-formatted
 --> tests\test_candle_replay.py:3:1
  |
1 |   """The candle replay's pure half: outcomes, the point-in-time payload, and the splits."""
2 |
3 | / from datetime import date, datetime, timezone
4 | |
5 | |   from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
6 | |   from booksmart.indicators.candles.reader import Day
7 | |   from scripts.candle_replay import cap_raised, denies, outcome_of, payload_at, vote_of
  | |_____________________________________________________________________________________^
8 |
help: Organize imports

Found 1 error.
[*] 1 fixable with the `--fix` option.
```

That is where the leg stopped. The file is untracked, so the pre-commit hook never saw it, which is
also why PC1 to PC4's four `All checks passed!` hook lines say nothing about this file.

I did not run `--fix`, did not edit the test, and did not commit. The brief rules that out twice
over: any ruff finding is a STOP here, and no file may be edited to make a verify pass.

## What differed

One thing, and it is in PC5. The plan's Package PC preamble explains the `.py.txt` suffix the four
new-file copies carry: it keeps the pre-commit hook's ruff off them where they sit, "because its
isort classes their imports differently under `tasks/`; they are linted where they land." Dry run 5
recorded ruff `All checks passed!` over the whole tree, so at that revision the classification at
`tests/` agreed with the classification at `tasks/`. Here it does not.

The landed file, `tests/test_candle_replay.py:3-7`:

```python
from datetime import date, datetime, timezone

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from booksmart.indicators.candles.reader import Day
from scripts.candle_replay import cap_raised, denies, outcome_of, payload_at, vote_of
```

Ruff wants `scripts` in its own block above the `booksmart` block:

```python
from datetime import date, datetime, timezone

from scripts.candle_replay import cap_raised, denies, outcome_of, payload_at, vote_of

from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from booksmart.indicators.candles.reader import Day
```

That is what `python -m ruff check --no-cache --select I --diff tests/test_candle_replay.py` prints.
I ran that one read-only command to put the exact change in this report, and it wrote nothing.

`pyproject.toml` sets no `known-first-party` for isort (`[tool.ruff.lint]` at line 89 selects `I`
and nothing else about import classification), so the split is ruff inferring `scripts` as
third-party from the `tests/` path while inferring it as first-party from the `tasks/` path. That is
the same sentence as the plan's own note, and it is the only difference between the two.

**The change, written out and unapplied.** The session's call, not mine, on which end it goes:

1. The sidecar, `tasks/candlestick-legs/pc/test_candle_replay.py.txt`, by moving its line 7 above the
   `booksmart` pair. This keeps the step's "copy the text exactly" property and the property that
   `edits.py` writes the exact bytes, and it fixes PC5 and PC6 at the source.
2. The landed file, by the same move. This is the one the brief forbids me from making here.

Option 1 also has to be checked against the one thing I could not check: PC6 has not run, so
`scripts/candle_replay.py` does not exist yet, and the import block of its own file
(`candle_replay.py.txt`) is unverified at its landing site in `scripts/` the same way. If
`candle_replay.py.txt` imports from `booksmart` and the standard library only, it will be clean; the
pre-commit hook runs on staged files, so PC6's commit will answer it either way.

Two smaller notes, neither of which stopped anything:

- `PC4`'s verify list and the plan's differ nowhere. The `ERROR ... Signal generation failed for
  GCM6` line the plan mentions as a captured log did not appear in my run at all, because I did not
  pass `-rA`. The plan says it is a captured log of a passing test, so its absence changes nothing.
- The plan's `## Steps` preamble tells an implementer to auto-fix `I001`. The brief overrides that
  for this leg, and the override is what stopped PC5. Recording it so the two documents are not read
  as agreeing.

## Not run

- PC6. `python tasks/candlestick-legs/pc/edits.py REPLAY` was never invoked, so
  `scripts/candle_replay.py` does not exist and no PC6 commit exists.
- `scripts/candle_replay.py`, the plan's PC7 item 3 and its 2026-09-27 smoke. Not run, and not
  runnable, since PC6 never landed.
- The whole test suite, `npx`, `npm`, `docker`, and anything that reads a database. The brief rules
  all of these out, and none was attempted.
- Every S step.
