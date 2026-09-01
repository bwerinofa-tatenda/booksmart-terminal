# Monitoring criticals - implementation report

Implementer report for `tasks/monitoring-criticals-2026-08-31.md` §5 to §8. Written
2026-09-01. Opus 5 at effort `high`, per the operator instruction of the same day. **No pause
was needed: nothing in this scope met the `xhigh` escalation bar**, exactly as the plan's
effort checkpoint predicted.

## Verdict

**Complete and green.** All of §5 landed in one green commit, both gates pass, ten mutants
were applied and all ten killed, and the two decision rows are allocated. Nothing in §5 was
found wrong on contact with the tree; the two corrections below are to the plan's own record of
the RED state, not to its design.

## Commits

| sha | what |
| --- | --- |
| `a4663b2e` | red: 19 tests across 4 files, committed alone (pre-existing, plan's own) |
| `cb59b34c` | plan correction: the red count is 16, not 19 (three vacuous passes named) |
| `e64e849a` | plan correction: "chat" always meant the topic; the misreading was mine |
| `90d20640` | red: the three bot arms re-pointed at the topic design, still failing |
| `f9344157` | green: all of §5 |
| `90dc7ff6` | D485 and D486 allocated |

## Gates

```
PYTHONPATH=src python -m pytest tests -q
7196 passed, 27 skipped in 586.69s

python -m ruff check --no-cache src scripts tests
All checks passed!
```

Targeted run over the four touched test files before the full suite: 250 passed. The
`PYTHONPATH=src` is load-bearing (the editable install points at the sibling repo) and the
`--no-cache` is load-bearing (the cache is keyed on mtime and returns a stale clean).

## Mutation battery

Nine mutants were designed in §7 and **ten were applied**, because mutant 8 crosses two files
and had to be split. All ten were killed. The tree was checked byte-identical between every
one (`git status --porcelain -- src tests` empty), and every restore was an `Edit`, never a
`git checkout --`.

| # | mutation | kills |
| --- | --- | --- |
| 1 | rule `value` 60 -> 30 | 2 |
| 2 | `sustain` 120 -> 0 | 3 |
| 3 | `"ceiling"` key removed | 2 |
| 4 | `state_key` -> bare `key` | **5** |
| 5 | market-closed warning pop removed | 1 |
| 6 | `broadcast_monitoring` routing inverted | 2 |
| 7 | options reason append removed | 1 |
| 8a | instrument dropped at the service call site | 1 |
| 8b | instrument header branch removed in the formatter | 1 |
| 9 | critical fallback removed | 1 |

**Mutant 4 is the finding.** Five arms die on one line, which is the measure of how much the
per-rule `state_key` carries: without it the CRITICAL's not-violated branch pops the WARNING's
arm clock on every sample above 180s, and the shared 600s cooldown gags whichever rule fires
second. A tier added without it would have looked correct in every single-rule test and been
silent in production.

**Mutant 8 had to be split, and running it whole would have certified half a guard.** The
product tag crosses `monitoring/service.py` (the call site that resolves the active product)
and `telegram/formatters.py` (the header branch that renders it). Dropping it at the call site
kills only `test_alert_header_names_the_active_product`; dropping the formatter branch kills
only `test_format_monitoring_alert_names_the_product_when_given`. Either half alone leaves the
other unpinned.

## Corrections to the plan (record, not design)

1. **The red count was 19 and measured 16.** The three that passed
   (`test_a_transient_spike_stays_silent`, `test_the_floor_is_exclusive`,
   `test_the_status_cadence_baseline_stays_silent`) are no-false-fire arms and passed
   **vacuously**: with no WARNING rule in the tree nothing could fire wrongly, so their green
   carried no evidence at all. Corrected in the plan at `cb59b34c` before implementation
   started. Mutant 2 is what converted the transient-spike arm into a real guard, so the
   correction was worth making rather than cosmetic.
2. **"Chat" always meant the topic.** The separate-chat design in the plan's first revision was
   my misreading of the operator's word, not a change of requirement on their side. Corrected
   at `e64e849a` so the record attributes the misreading correctly, and the three bot arms were
   re-pointed in their own still-red commit rather than folded into the green one.

## Nothing else moved

No file outside §5's list was touched. The peer session's uncommitted
`frontend/src/features/chart/engine/ChartEngine.test.ts` was left alone; every commit here is
path-scoped.

## What is owed, and by whom

Neither item is the implementer's, and both are in the plan's §9.

1. **The deploy.** `src/` is baked into the image, so none of this reaches production without a
   rebuild and recreate. ⚠️ **AMENDED 2026-09-01: it rides the ONE BATCHED WINDOW and ships
   from THIS session, which reverses D480's routing.** Off-RTH, with the `.env.prod`
   staged-deploy check (D340/D305) run first over the containers whose service declares
   `env_file`. Manifest and acceptance criteria: `tasks/deploy-batch-2026-09-01.md`.
2. **The profile YAML, strictly after that image is live.** `monitoring_critical: 24088` under
   `delivery.threads` in `config/profiles/{gc,es-draft,nq-draft}.yaml`. `_parse_delivery` is
   strict, `config/` is a live bind mount and a watchdog restarts processes, so the other order
   crash-loops all three products on their next process start. Until both halves land,
   CRITICALs keep flowing to the monitoring topic through the fallback, which is the designed
   ship state rather than a degraded one.
