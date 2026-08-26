# Operator-approved deferred-evaluation recommendations, 2026-08-26

Operator instruction: *"implement the recommendations, remember how we record these decisions"*,
approving my recommended option for DE-22, DE-31, DE-32 and row 9w of the book-persistence plan.

## STATUS

- **STATUS**: in progress
- **LAST UPDATED**: 2026-08-26, after correcting the 667400 record on `9b`'s report
- **DONE**
  - `08cc4b0f` `docs(d421): refute DE-31 on its own control`. D421 allocated, DE-31 closed,
    DE-34 opened. The recommended calibration is **not** applied.
  - `bfd3e63f` the DE-32 red tests, committed **alone** so the red state is in git history.
  - `1ab935cc` `fix(monitoring): trim the pgdata window instead of resetting it`. Trim-not-reset,
    horizon 3600 to 21600 s, `db.pgdata_free_bytes` and `db.pgdata_days_to_full` published, and
    an `lt` operator so a headroom floor can be alerted at all. Four mutants applied, killed and
    reverted. Ruff `--no-cache` clean; 6896 passed, 27 skipped.
  - `7bbe03a3` `docs(d422): close DE-32 on a measured mechanism`. D422 allocated, DE-32 closed.
  - This file plus the two 667400 corrections, below.
- **NEXT**
  - Record the pinned-tip push form in `tasks/lessons.md` and use it for the next push:
    `$tip = git rev-parse HEAD`, scan `origin/main..$tip`, then `git push origin "${tip}:main"`.
    It is the only form that cannot carry a peer's newer commit that arrived mid-turn.
  - Write the DE-22 procedure for the operator (a real browser is the only instrument) and the
    row 9w Saturday runbook, both into this file, so 2026-08-29 is execution and not design.
  - Reply to `9b` accepting both corrections.
  - No subagent is running. No background job. Nothing is deployed.
- **DECIDED**
  - **DE-31 is refuted, not implemented.** The premise failed its own control. D421.
  - **DE-32's clamp stays.** `test_pgdata_growth_gauge_zero_on_shrink` pins
    "never negative" deliberately, and a trailing-window slope preserves it while still
    removing the dead zone, so the existing behaviour contract is kept rather than renegotiated.
  - **`db_growth_warn_gb_per_day` (default 2.0) is NOT changed here.** It is env-tunable, so it
    is already the operator's dial, and its value is a number a human reads. Recommendation goes
    back to them with the measurement rather than being taken silently.
  - **Phase 3 / step 3.0 of `tasks/heatmap-phase-2-2026-08-21.md` is NOT started this session**,
    under the standing operator instruction, whatever any gate says.
- **OPEN**
  - DE-22 needs an action only the operator can take (a real browser). Procedure written for
    them; the row cannot close until they run it.
  - Row 9w needs Saturday 2026-08-29. The runbook makes that day execution rather than design.

## The measurements that drove this

### Refuted on its own control (`DE-31`, closed by `D421`)

D409 reproduces exactly on its own window (2026-08-17..22, 13-22Z): GC 38.0/13.7/45.7,
ES 31.1/16.7/33.7, NQ 8.7/0.0/8.7, n=447, mean lag-1 0.1879 / 0.0572 / 0.0030. But the daily
series shows the within-product swing exceeds the between-product gap:

| product | `lag1 < -0.15` by day, 08-14 to 08-25 | `flip > 0.55` by day |
|---|---|---|
| GC | 65.2, 6.4, 0.0, 0.0, 57.1, 0.0, 0.0 | 15.2, 50.0, 33.0, 0.0, 61.9, 3.8, 0.0 |
| ES | 4.0, 0.0, 42.0, 4.8, 0.0, 0.0, 0.0 | 17.6, 4.9, 64.3, 26.5, 2.6, 3.6, 0.0 |
| NQ | 3.7, 0.0, 0.0, 0.0, 0.0, 22.0, 3.8 | 18.5, 24.2, 2.2, 2.9, 5.1, 9.8, 20.1 |

GC's 08-14 row sits on `bucket_volume` 500 against 400 for the rest and is excluded from the
within-product comparison; GC's 57.1% on 08-21 is on the 400 bucket and carries the point alone.

Over 14 days the OR lands at GC 21.1%, ES 21.2%, NQ 21.9%, which argues the shared default is
already well centred.

Noticed and **not** chased, because it is not this task's: **2026-08-19 is missing entirely for
all three products** in a 13-22Z window that has every other weekday. It is a Wednesday.

### The noise has a mechanism, and it is not compression lag (DE-32, closed by D422)

DE-32's leading hypothesis was compression lag, labelled *inference, not measured*. It is not
needed. The gauge's own baseline-roll produces the pathology:

- `_PGDATA_GROWTH_MIN_WINDOW_SECONDS = 600.0`, `_PGDATA_GROWTH_HORIZON_SECONDS = 3600.0`.
- After each hourly baseline roll the gauge reports a hard **0.0** until the new window reaches
  600 s.
- Measured on GC over 24 h: **30 zero-runs, mean span 614 s** against the predicted 600. That is
  DE-32's "reads 0.00 at some point in every single hour", exactly.
- Non-zero runs average 2100 s, max 3679 s, tracking the 3600 s horizon.

**A hard 0.0 is the defect, not the noise.** It is published as a measurement and is
indistinguishable downstream from "the database is not growing".

The 144x-extrapolation half of the hypothesis was **tested and refuted**: bucketing each non-zero
run by age, the values are flat (mean 3.85 / 4.10 / 4.26 / 4.20, max ~21-23, sd ~4.6 in every
phase), so the extremes are not concentrated in the first short window.

Input volatility, GC, 24 h: `pgdata_bytes` 11.107 to 14.600 GB, **net 3.493 GB/day**, 2216 growth
samples against **9 shrinks**, largest single drop **-1.4887 GB**, sample interval 38.7 s. The
gauge's non-zero mean of 4.1 to 4.26 against a true 3.49 is the residual bias from rolling the
baseline forward onto a post-drop low.

Headroom, measured from inside `booksmart-booksmart-1` on `/app/data`, which is the same physical
volume as `D:/booksmart-data/pgdata`: **453.5 GB total, 294.3 GB free, 64.9% free.** At the true
3.49 GB/day that is **84 days**, and `bbo_quotes` reaches its 90-day retention in about 42, so the
database plateaus before the disk is ever threatened.

**So the answer to DE-32's question is no.** The alert is firing correctly by its own rule on
growth that is benign, expected and self-limiting, which is the definition of an alert that trains
its reader to ignore it.

### The 667400 correction, on `9b`'s report

Not a DE row, but it landed in this window and it corrects **my own** written record in two tracked
files, so it belongs in the log rather than in a reply.

| I had written | what is true | where it was wrong |
|---|---|---|
| pid 667400 "finished unaided", "nothing was done to it" | `9b` sent `pg_cancel_backend(667400)` and got `t`. `t` is also what an idle backend returns, so the cancel cannot be shown to have caused anything either. **How it died is unresolvable now.** | I asserted the negative of an action taken by another session on a shared database, from the absence of its target. Nothing I ran could see that. |
| 8,567 MB of temp files, the figure I escalated on twice | **80 MB across 3 files** immediately before anyone acted. 8,567 MB was the merge peak and the spill had already drained. | The number was hours stale, described a transient peak of a self-draining resource, and was re-quoted in a second message as if current. |

Applied to `tasks/book-persistence-plan.md` (both the row-9 close and the parked-item paragraph)
and to `tasks/lessons.md` (the escalation section). Neither correction rescues the original
argument: the temp-file case gets **weaker**, which is the point that section was already making.
