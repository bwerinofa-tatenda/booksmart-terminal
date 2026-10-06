# Review brief: the sampler's tier fold (D638)

Review one commit range for correctness and test strength. Read-only on the product.

## Where

- Worktree: `D:\bs-worktrees\bs-nq-sampler`, branch `nq-sampler-fold`.
- Range: `d53ac95c..ad37de55` (four commits).
- Plan and frozen contract: `tasks/nq-headroom-2026-10-06.md` on `main` (the worktree's copy is
  the same at `d53ac95c`).
- Decision row: D638 in `docs/work-inventory.md` on `main`.

## Scope

- `src/booksmart/heatmap/sampler.py`: `_TierState` (`add`, `hand_up`, `absorb`),
  `ColumnSampler._accumulate`, `_closes`, `_roll`, and `_resolve_mid`.
- `tests/heatmap/test_sampler_tier_fold.py` (new) and the tier tests in
  `tests/heatmap/test_sampler.py` (not edited).
- Direct callers: `ColumnSampler.sample` and `run`, and `_start_heatmap_sampler` in
  `src/booksmart/main.py`. Nothing else.

## The claim to attack

Every row the sampler emits, and every live frame, is byte for byte what the old code emitted,
at any cadence that divides 1,000 ms, with gaps, and through a store failure on tier 0. The one
difference the plan accepts is in an upper tier's own store failure (plan, "The tier fold", last
paragraph).

Look hardest at:

1. The order of work for one sample, and whether any sequence of samples and failures hands a
   tier 0 bucket up twice, or not at all.
2. `hand_up` copies references, not values. Is there a path where the tier above reads them
   after tier 0 changed them?
3. A second that tier 0 moved past whose bucket in an upper tier is older or newer than that
   tier's open bucket.
4. `direct`: is there a sample that reaches an upper tier twice, or never?
5. Whether the new tests would fail for the stated reason, and what no test pins.

## What was already run

- `PYTHONPATH=src python -m pytest tests/heatmap -q`: 193 passed on `ad37de55`.
- The new tests pass on the old sampler (`PYTHONPATH` set to the `src` of `main`).
- 25 mutants, 24 killed; the survivor (reset keeps the handed-up mark) changes cost and not
  output.
- A differential run of 72 random scenarios, old against new, with the same digest.

## Commands you may run

File-scoped only. The full suite stays with the dispatching session.

```
cd D:\bs-worktrees\bs-nq-sampler
$env:PYTHONPATH="src"; python -m pytest tests/heatmap/test_sampler.py tests/heatmap/test_sampler_tier_fold.py -q -p no:cacheprovider
git diff d53ac95c..ad37de55 -- src/booksmart/heatmap/sampler.py
git show d53ac95c:src/booksmart/heatmap/sampler.py
```

Don't edit a tracked file in the worktree. If you mutate the sampler to test a finding, restore
it and confirm with `git status --short`.

## Report

Write it to `D:\bs-worktrees\bs-nq-sampler\review-report.md` (untracked there; the dispatching
session files it). Findings ranked blocker, major, minor, each with the file and line, the
failing sequence of samples, and what the old code did for the same sequence.
