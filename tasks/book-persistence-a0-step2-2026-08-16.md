# A0 step 2, the migration-harness baseline observation

**Taken 2026-08-16 by the main loop, at `4afddfc`.** This is schedule row 1's second step, deferred
out of `wf_d06d6a1c-9d2` when `docker info` could not reach the daemon at dispatch, and picked up
here once Docker Desktop answered `29.6.1`.

It is in its own file rather than in `tasks/book-persistence-baselines-2026-08-16.md` for one reason
only: that file belongs to the baseline agent inside `wf_d06d6a1c-9d2`, which was still running when
this was written. **Merge it in when that run reports**, and merge both into the persistence plan's
working notes when the gate 10 freeze lifts.

## The command, and its whole output

```
$env:PYTHONPATH = 'src'; powershell -File scripts/test_migrations_timescale.ps1
```

```
OK (a): all 9 expected 0013/0014 hypertables present
OK (b): compression + retention policy jobs present
OK (c): all 21 booksmart_data tables present
OK (d): 0015 data_coverage natural key + uoa_events identity present
OK (e): 0016 firehose retention + mbp 14d + trades/minute_bars 14d compression + session_cvd NULLable columns + window_cvd rename present
OK (f): 0017 approved disposals applied (legacy public tables dropped, hedging_pressure.snapshot_id dropped, oi_shift_score kept)
OK (g): 0018 killzone columns + indexes dropped from booksmart_data
OK (h): 0019 program_detections dropped from public
OK (i): 0020 instrument keying + news_items + retention (bbo/mbp 90d, delta 120d, trades 730d)
OK (j): 0021 user_settings present
Alembic head should be 0022
At C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\scripts\test_migrations_timescale.ps1:219 char:36
+ ...  if ($revision[0] -ne '0022') { throw "Alembic head should be 0022" }
EXIT=1
```

## Verdict: the plan's prediction is confirmed, to the line

A0 step 2's verify reads *"it throws `Alembic head should be 0022` at `Assert-0022Applied`
(`:217-219`), because the repository head is `0034_svi_composition_buy_pct`"*. All three halves hold:

| Predicted | Measured |
|---|---|
| throws `Alembic head should be 0022` | that exact string |
| at `Assert-0022Applied`, `:217-219` | `:219 char:36` |
| repository head is `0034_svi_composition_buy_pct` | confirmed twice over: `alembic/versions/` ends at `0034_svi_composition_buy_pct.py`, and the `down_revision` chain runs unbranched `0025 → 0034` |

**Not repaired, on the plan's own instruction:** *"Do not repair it here; the repair is A3 step 5's,
written out in full there."* A3 step 5 is schedule row 7h, which is in the CONTESTED half and waits
on gate 10. The exact line that threw, `:218-219`, is what part 3 of the O2 change deletes. So this
is a known and fully designed fix sitting behind a gate, not a new defect.

## What this did NOT establish, and it is the load-bearing half

⚠️ **The run died BEFORE `Assert-0022Applied`'s object assertions, so 0022's objects were never
checked at head.** The revision literal is the first statement in that function (`:218-219`) and the
object assertions follow it (`:220-235`). Ten assertions passed, and they carry migrations 0013
through 0021; **0022 is where it stopped, not the last thing it verified**.

That matters because part 3 of the O2 change rests on exactly this claim: *"0022's tables, columns,
indexes and identity generation are all still true at head `0034`, and it was only the revision
literal that made a true assertion fail."* This run is consistent with that claim and is **not
evidence for it**. Deleting `:218-219` on the strength of this observation alone would be deleting a
guard on the assumption that what it guards is fine.

**So row 7h's verify has to cover it**, and it should be read as a requirement rather than as a
nice-to-have: after the literal comes out, `Assert-0022Applied` must be seen to run its object
assertions **through to the end** and pass, not merely to stop throwing. A harness that goes green
because its first assertion was removed is the same defect in the other direction.

Two smaller things the run could not reach, for the same reason:

- The `downgrade $revertTo` leg (option 1, A-D34) never executed, so the plan's claim that a naive
  `downgrade -1` repair moves the failure from `:219` to `:243` stays unverified here as well. That
  claim is gate 4's blocker B5 and is already recorded; nothing about this run disturbs it.
- The idempotency leg, the second `upgrade head` after the downgrade, never ran either.

## Two facts worth keeping

- **The harness is otherwise healthy.** It pulled and started the pinned
  `timescale/timescaledb:2.26.1-pg16`, ran `alembic upgrade head` clean against it, verified ten
  groups of objects and tore the container down. The stale literal is the only thing wrong with it,
  which is what makes the one-line diagnosis credible.
- **`PYTHONPATH=src` was set for the run.** The harness itself does not set it; it picks `$py` from
  `venv\Scripts\python.exe` if that exists and falls back to bare `python` (`:27-28`). On this host
  the editable install points at the sibling repo `Projects/booksmart`, so a bare interpreter is a
  live risk to any alembic step here. It did not bite this run. Whoever does row 7h should decide
  whether the harness ought to set it itself rather than depend on the caller remembering.
