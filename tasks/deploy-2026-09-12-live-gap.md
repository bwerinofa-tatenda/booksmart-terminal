# What the 2026-09-12 deploy left live

STATUS: HOLD RELEASED, landing with c4, deploy-safety recheck in progress.
LAST UPDATED: 2026-09-13T05:17Z.
DONE: deploy `4bff57c6`, image `2026-09-12T19:14:21Z`; D563 at `625076c0`; this note `d67fc1ed`.
NEXT: c4 was messaged at 05:17Z to land `mech-calendar-rev89-fixes` on `main` and reply with the new
sha and any mutation pass in flight. The branch-independent safety checks run now. Once `main` moves,
run the Dockerfile-derived `git log --since=<image Created> -- <paths>` count, the alembic range, and
`PYTHONPATH=src python -m pytest tests -q` plus `python -m ruff check --no-cache src scripts tests`.
DECIDED: the operator released the bias-ledger-accumulator hold on 2026-09-13 and c4 lands the branch
(`tasks/operator-rulings.md`, last section). This session still lands nothing of c4's. The ruling
orders a safety recheck, not a deploy.
OPEN: the exposure window below is labelled mechanism, not measured. Whether to redeploy is the
operator's call once the recheck is reported. Steps 10 and 11 are unreviewed per their own plan
(`tasks/mech-calendar-plan-2026-09-08.md`, STATUS), and c4 had cherry-picked past the three calendar
commits by 05:20Z, so a fix-only deploy needs a revert. Recommendation (mine, D298): review steps 10
and 11 before the deploy, which the 22:00Z reopen leaves time for.

## Deploy-safety recheck, 2026-09-13

| Check | Label | Result |
|---|---|---|
| Host memory | measured | 3,717 MB free physical, 11,818 MB free virtual, 05:17Z |
| DNS, six build hosts | measured | all OK after `Clear-DnsClientCache` |
| `.env.prod` staged | measured | written 2026-09-08T20:02Z, every `env_file` container created 2026-09-12 19:14Z; nothing staged |
| Infra recreate | measured | overlay `config --hash` equals the running label for `timescaledb` and `nats` |
| Uncommitted in shipped paths and mounts | measured | none; whole-tree porcelain count 17 as the control |
| Shipped-path commits since the image, before landing | measured | `a2d014e6` only, a script and docs |
| Bridge, frontend, deploy, compose since the image | measured | none |
| New flag | measured | `AI_NARRATIVE_ENABLED` defaults false, unset in `.env.prod`, the compose files and all three running containers |
| Flag-off live-path change | mechanism | only `directive_producer`, which reads `result.directive is not None` in place of `provider == "mech"`; the one brief constructor stamping `provider="mech"` (`orchestrator.py:2259` at `cabc93f9`) now carries the directive, and the value gates `mech_produced` at `:1394` |
| Market | observed | closed until the Sunday 22:00Z reopen, so a deploy before then costs no tape |
| Calendar steps 0 to 9 | measured | already in `4bff57c6` (`b2f90122`, `b0fe5b41` are ancestors), contrary to the plan's "nothing is deployed" |
| After landing | pending | shipped-path count, alembic range, full pytest and ruff `--no-cache` on the landed `main` |

## The defect

Two false facts on ES and NQ, both rendered by `_expiry_line` in `src/booksmart/ai/mech_directive.py`
(`:1148-1176` in the deployed image) as:

```
EXPIRY: front block {front_expiration} ({front_dte} DTE) settles {front_settles_utc:%H:%M} UTC; {volume}; {gamma}
```

1. **A settle of 00:00 UTC that is not a settle.** A CBOE expiry arrives as midnight UTC, which is the
   parse's encoding of a date. The ledger takes it as the settle instant. Per `5c0f6439`'s message
   (not re-measured here), GC is unaffected because its quotes carry the 17:30 UTC walltime.
2. **A stale front block with a negative DTE.** The front context carries its poll time. When that
   falls on an earlier UTC date than the brief, the front facts are counted forward instead of withheld.
   NQ polls RTH only and ES pauses over the weekend, so both carry a Thursday or Friday ledger into the
   next session.

The function's own docstring states the rule both break: every None fact reads as unknown with its
reason, never as a number.

**The surface is an LLM input, not display text.** `market_briefs.content` carries no `EXPIRY` or
`settle` string in any of 263 briefs over 5 days (ES 88, GC 87, NQ 88). The line is rendered by
`mech_directive.py`, whose output is the directive handed to the specialist prompt.

## Evidence

| Claim | Label | Command | Result |
|---|---|---|---|
| The fix is not in the deployed commit | measured | `git merge-base --is-ancestor mech-calendar-rev89-fixes 4bff57c6` | exit 1; the owner is still committing to the branch (5 ahead of `main` at 2026-09-13 01:03 +0200, newest `2e908bd4`) |
| The fix is not in the running container | measured | `docker exec booksmart-booksmart-es-1` count of `front_context_stale` and `no_front_expiration` in `/app/src/booksmart/ai/mech_inputs.py` | 0 and 1; the 1 is the positive control |
| The midnight guard is not in the running container | measured | same, `_MIDNIGHT` in `/app/src/booksmart/options/expiration_ledger.py` | 0 |
| No brief carries an EXPIRY or settle string | measured | `booksmart_data.market_briefs`, `content ilike '%EXPIRY%' or '%settle%'`, 5 days | 0 rows of 263 |
| The fact lines render in the mech directive | measured | grep of `/app/src` for the `CalendarFacts` front fields | `ai/mech_directive.py`, `ai/mech_inputs.py`, `options/repository.py`, `options/engine.py` |
| Zero briefs since Friday's close is healthy | observed | last `generated_at` per product; DB clock | 2026-09-11 21:03Z for all three; DB reads 2026-09-12 19:29Z, a Saturday |
| First exposure is the first ES/NQ directive after the Sunday 18:00 ET reopen, until a fresh poll lands | mechanism | reasoning in `5c0f6439`'s message; not run | refuted if a post-reopen directive shows a non-negative DTE and a non-midnight settle before a fresh poll |

## The fix

`5c0f6439 fix(calendar): withhold a midnight settle and a stale front`, red at `e6a64252`, on
`mech-calendar-rev89-fixes`. It touches `src/booksmart/ai/mech_inputs.py` and
`src/booksmart/options/expiration_ledger.py`. Owner: booksmart-terminal-c4, which reports it to the
operator. It reaches production only through the next `scripts/deploy.ps1`, because `src/` is inside
the Dockerfile-derived set and is not a live mount.
