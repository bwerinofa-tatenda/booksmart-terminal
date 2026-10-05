# Leg L2k report

STATUS: complete; B1 to B8 committed, B9 is this report
LAST UPDATED: 2026-10-05T07:24:56Z
DONE:
- B1 `f4d7abd5` test(vp): pin the bar tier to runs at the live gates (5 failed, 43 passed)
- B2 `1a89c21d` fix(vp): gate the bar tier's runs and its agreement (48 passed)
- B3 `c912b135` refactor(vp): hand the bar re-score its cells by kind (48 passed)
- B4 `d882031c` test(vp): pin the bar re-score to its own contract (2 failed, 48 passed)
- B5 `452a6b7d` fix(vp): race each bar session on its own contract (50 passed)
- B6 `6c1990ce` refactor(vp): build the signal rows in one helper (50 passed)
- B7 `db269994` test(vp): pin that every signal near a WAIT is listed (1 failed, 50 passed)
- B8 `3eb0138e` fix(vp): list every signal near a WAIT (51 passed)
- B9 this report, `tasks(vp): report leg L2k`
NEXT: none for this leg; the dispatching session runs the phases
OPEN: see the end of this file

Base `0fb09101b4d4bbc5b12d7560e8b7a7841857e8a8` confirmed by `git rev-parse HEAD`; the
script test file read `44 passed` there.

## Red runs

B1, `5 failed, 43 passed`, ruff `All checks passed!`. The failures are the replaced key test
(minute 6 key still present), the split-volume test, both agreement tests
(`NotImplementedError` from `_agreement`), and the coverage test:

    assert [('2026-09-10', '3')] == [('2026-09-10', 'GCZ6', '2')]

B4, `2 failed, 48 passed`, both `NotImplementedError` (`_session_races`, `_kind_cells`),
ruff clean.

B7, `1 failed, 50 passed`, ruff clean:

    assert 200 == 201

## Green runs

B2 `48 passed`, B3 `48 passed`, B5 `50 passed`, B6 `50 passed`, B8 (final) `51 passed in 3.30s`.
Ruff `All checks passed!` at each green and prefactor commit; `--help` exit 0 at B2, B5, B8.

## Decided

- `_coverage` builds one `TapeMinute` per bar row, with a single print carrying the bar's
  volume, and hands the groups to `_busiest_by_day`. The replay's bar sessions spread a bar's
  volume over its tick grid but keep its total, so the day's contract is the one the replay keeps.
  It doesn't need the tick, so the signature stays `_coverage(bars)`.
- `_session_races` collects every bars entry whose `_bare` name matches the session's, so
  `GCZ6` and `GCZ6:COMEX` entries would be pooled as one contract. It pairs sessions and judged
  lists with `zip(..., strict=True)`, which ruff asked for and which holds because the replay
  gives one judged list per session.
- `_phase_bar` keeps printing `CROSS_CHECK_LINE` under the "Re-score from" paragraph, as leg
  L2j left it; `_rescore` still returns the table alone.
- B3's test-helper edit is two lines (`by_kind = dict.fromkeys(...)` and the call), where the
  brief says one; ruff's C420 refused the comprehension, so both sites use `dict.fromkeys`.
- The commit messages carry no attribution line, as the brief and the commit-msg hook require,
  though the session's attribution reminder asks for one.

## Not run

Full suite, other test files, and every phase of the script (the brief forbids them).

## OPEN

- The brief's line references (for example "line 424", "line 1415") are against `3b514c8d`; I
  found each site by its text.
- The script's lines over 100 columns that predate this leg are unchanged.
