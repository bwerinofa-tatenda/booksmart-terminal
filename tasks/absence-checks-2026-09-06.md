# Checks against reading an absence as a fault, 2026-09-06

Operator instruction, 2026-09-06: *"those errors you made are repeatable, I want to make sure they
are not repeated, put checks in practice to avoid them"*.

## STATUS

**STATUS:** COMPLETE, pending the operator reading it.
**LAST UPDATED:** 2026-09-06, after the doctrine edits.
**DONE:**
- `f0790c35` the spec and the red tests, five failing.
- `5100ee8c` a second red test, for the defect the instrument's own first live run exposed: it
  reported today at 0.0% coverage because it was predicting a Sunday reopen that had not happened.
- `69b8d6a9` `scripts/tape_coverage.py` green. Seven mutants applied, seven killed. Full suite
  7,699 passed 1 skipped, `ruff --no-cache` clean.
- The four doctrine edits, section 3.2, in `AGENTS.md`, `~/.claude/skills/diagnose/SKILL.md` and
  `tasks/lessons.md`.
**NEXT:** nothing on this task. The operator's two decisions on `tasks/signal-options-2026-09-06.md`
are what unblocks the next piece of work, and building there is paused on their instruction.
**DECIDED:** section 3. Also: the live-write threshold is pinned as a RANGE rather than a value,
because any figure between one minute and half an hour is equally correct, so asserting the exact
constant would be a change detector.
**OPEN:**
- Whether the five skills move into the repo. The `diagnose` edit here landed in an UNVERSIONED file
  at `~/.claude/skills/`, so it is invisible to review and lost on a machine change. The binding
  half is duplicated into `AGENTS.md`, which is the mitigation, not the fix. Standing question from
  the signal task and not this one's to settle.
- Why the `source` label flips at persist time, carried over from the diagnosis. It wants a weekday
  probe of the heal's trigger rate.

**File claim:** this session owns `scripts/tape_coverage.py` and `tests/scripts/test_tape_coverage.py`.
The peer session owns `scripts/score_directives.py` and `tests/scripts/test_score_directives.py` for
DE-59; different files, same directory.

## 1. The two errors, and the single shape under them

Both are recorded in `docs/signal-review/2026-09-06/diagnosis-bar-source.md`.

| # | what I said | what was true |
|---|---|---|
| 1 | live bar persistence stopped 17 days ago, so every tape measurement since is contaminated | the tape is complete; a heal rewrites the `source` label of a bar the live path already delivered |
| 2 | zero bars written in the last 6 hours | it is Sunday and the market is shut |

**The shape: a true query result read as a finding, with no statement of what the healthy case would
return.** Both queries were correct. Both conclusions were false. In both, the healthy case produces
exactly the observation I read as a fault, which is the one thing that makes an absence unreadable
on its own.

## 2. Why the rules that already exist did not fire

This matters more than the errors, because four rules covered this and none of them caught it.

| rule | why it missed |
|---|---|
| `diagnose` Phase 0, grep the symptom | **The skill never fired.** Every trigger in its `description` is reactive: *"the user reports something failing"*, *"asks why a number looks off"*. I discovered both symptoms myself while running verification queries, so nothing matched and I never invoked it |
| `diagnose` Phase 3, the control | Phrased comparatively, *"does the healthy case also have the alleged cause?"*. That catches a wrong cause when a healthy comparator is already in hand. It does not catch an **absence**, where the comparator has to be constructed before it exists |
| "A zero from the graph is never evidence of absence" (`CLAUDE.md`) | **The rule was already right and was scoped to one instrument.** It is written about graphify. I was reading SQL. Nothing generalised it |
| the premise table, shipped `38b34f53` | It fired and passed the claim. See below |

**The premise table's miss is the sharpest of the four.** `adjudication.md` §1 carried this row:

> `| minute_bars has no source='live' row after 2026-08-19 | Fable | confirmed, and it is an incident | §4 |`

The claim column holds an observation. The verdict column holds that observation **plus an
inference**, "and it is an incident". The evidence column points at prose. So a row cleared my own
verification standard while carrying a conclusion no command had tested. Two claims in one row means
the label covers the weaker one.

## 3. What gets built, and why each is the cheapest thing that works

The repo already records that another prose rule will not fix this class: *"four separate rules
already said 'check before you assert' and the failure recurred anyway, so what was added is a hole
a second reader can see"*. So the first check is mechanical and the doctrine is kept narrow.

### 3.1 `scripts/tape_coverage.py`, the instrument

One command that prints, per instrument per day, the **expected** open minutes beside the **actual**
bar count, plus the write-lag discriminator that separates a bar recorded live from a bar
backfilled. It answers both errors in one output:

- error 2 dies because zero actual against zero expected is a closed market, printed as such;
- error 1 dies because the write-lag column says how many rows were written within three minutes of
  the minute they cover, which is a property of the row's timing and not of its `source` label.

**Precision, measured, so the instrument is worth trusting.** Per product per day: 1,440 minutes
less the 60-minute daily break gives GC 1,380, and ES and NQ lose a further 15 to their afternoon
break, so 1,365 each. Expected across the three is **4,110**. Measured on 08-31 to 09-03 it is
**4,111 to 4,112**. Sunday 08-30 measured **360**, and 120 minutes times three is exactly 360, with
22:00Z being 18:00 ET. So the model tracks the tape to about 0.05% and a real outage is not
confusable with a scheduled closure.

**It uses the canonical calendar rather than a second copy.** `products.MarketHoursSpec.is_open`
(`products/base.py:50`) already carries the holidays, the daily break and the per-product extra
breaks. Re-deriving the schedule in SQL would be a second implementation of the thing most likely to
be wrong.

**It shells out to the documented psql path** (`docker compose --env-file .env.prod -p booksmart
exec -T timescaledb psql`), which AGENTS.md blesses and which does not render or print `.env.prod`.
No credential is read by the script.

### 3.2 Four doctrine edits, each closing one row of section 2

1. **`diagnose`'s trigger includes a symptom you discover yourself**, and Phase 0 matters *more*
   there, not less: when there is no reporter, there is nobody who might already know.
2. **An absence is not a finding**, generalised off the graphify rule that already says it. Before
   an absence is reported as a fault, state what the healthy case returns for that same query.
3. **One row, one claim, one label.** An inference drawn from a measurement is a separate claim and
   cannot inherit the measurement's label.
4. **An incident claim carries its own refuting query and that query's result, in the same
   message.** This is the "hole a second reader can see" applied to the chat window, where no second
   reader exists. Both errors die instantly under it: *were any post-08-19 history rows written in
   real time?* and *was the market open in those six hours?*

## 4. Premises

| claim | label | evidence | date |
|---|---|---|---|
| `MarketHoursSpec.is_open` is the canonical schedule and carries holidays, daily break and extra breaks | mechanism | `src/booksmart/products/base.py:50-76`, read this run | 2026-09-06 |
| `core.market_hours.is_market_open` is a deprecated shim onto it | mechanism | `src/booksmart/core/market_hours.py:44-57`, read this run | 2026-09-06 |
| Full weekday tape is 4,111 to 4,112 bars across 3 instruments | measured | per-day census over `public.minute_bars`, 08-31 to 09-03 | 2026-09-06 |
| Sunday 08-30 is 360 bars, the reopen being 22:00Z | measured | same census | 2026-09-06 |
| 99.1% of `history` rows since 08-20 were written within 3 minutes of their minute | measured | `docs/signal-review/2026-09-06/diagnosis-bar-source.md` control query | 2026-09-06 |
| `scripts/` is in the running image, so a script can also run container-side | measured | AGENTS.md records `ls -d /app/scripts` returning 91 entries, confirmed by two sessions | 2026-08-25 |
| The `diagnose` skill's triggers are all reactive | mechanism | `~/.claude/skills/diagnose/SKILL.md:3`, read this run | 2026-09-06 |
| The premise table passed a row carrying an untested inference | observed | `docs/signal-review/2026-09-06/adjudication.md` §1 as committed at `d616e6f5` | 2026-09-06 |
