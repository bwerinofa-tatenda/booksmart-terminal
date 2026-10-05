# L2g report: leave the queue overflow spans out of parity (D626)

STATUS: complete, four commits made
LAST UPDATED: 2026-10-05T00:47:21Z
DONE:
- c3a7c1c8 refactor(replay): score parity in a pure function (14 passed, ruff clean, no test file touched)
- d46e613b test(replay): pin the overflow exclusion on parity (3 failed, 14 passed)
- ab158be9 feat(replay): leave overflow spans out of parity (17 passed)
- the report commit, the one after ab158be9 (`git log --oneline -1`)
NEXT: nothing in this leg; the caller runs the full gates and the parity phase
OPEN: see the section below

Brief: `tasks/vp-overflow-exclusion-brief-2026-10-05.md` in the main tree. Base
`05924ddebf442cf3a2bc361fe308e9a140e17591` confirmed by `git rev-parse HEAD`.

## Red run (commit 2)

```text
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_overflow_spans_run_from_a_rise_to_a_process_start_or_the_cme_day_end
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_outside_spans_drops_a_key_from_the_span_start_up_to_its_end
FAILED tests/scripts/test_replay_value_area_acceptance.py::test_judged_parity_drops_overflow_keys_from_stored_and_replayed
3 failed, 14 passed in 0.94s
```

Each failure's `E` line is `NotImplementedError` (three of three). Ruff: `All checks passed!`.

## Green run (commit 3)

```text
.................                                                        [100%]
17 passed in 0.60s
All checks passed!
```

`python scripts/replay_value_area_acceptance.py --help` exits 0 (read from `$LASTEXITCODE`, with no
pipe after it).

## Prefactor (commit 1)

`@(git diff --name-only HEAD -- tests).Count` printed 0 before the commit; 14 passed, ruff clean.

## Decided without the brief

- The brief's text for the phase paragraph ends "The mark is 0.900 for every product." I wrote it
  from `PARITY_MARK` (`{PARITY_MARK:.3f}`), so the sentence follows the constant and renders as
  0.900.
- I added a docstring paragraph to `overflow_spans` and `judged_parity` (inside the 15-line cap) to
  carry the why the brief gives in prose.
- The report line "universe kept K of U (X)" prints `n/a` for X when U is 0, as the brief says; the
  code guards the division with `if raw.inside`.

## OPEN

- The wiring in `_parity_product` and `_phase_parity` (the two report lines, the printed line, the
  paragraph) is not exercised by a test. The brief forbids running a phase and names no test for it.
  It is checked only by reading the code, by ruff and by `--help`. The first real parity run is the
  check; a mistake there would show as a crash or a wrong count in `parity.md`.
- Ruff passes with the long `_drop_row(...)` lines in the test as the brief wrote them.
