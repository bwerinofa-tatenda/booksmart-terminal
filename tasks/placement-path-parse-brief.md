# Dispatch brief: repair the placement-path entry-zone parse

```
STATUS: DISPATCHED 2026-09-07, on `fable-planner`, reading `5dc1f3b0`.
LAST UPDATED: 2026-09-07T19:41Z (host clock is UTC+2; this is [DateTime]::UtcNow).
WHY THIS FILE EXISTS: the brief is on disk so a dispatch costs one call rather
        than a re-derivation, which is worth having whether or not the context
        that wrote it survives.
        CORRECTED: this block claimed the harness would not load `fable-planner`
        until a session restart, because two attempts minutes apart returned
        "Agent type 'fable-planner' not found". That was WRONG. It registered
        later in the same session with no restart, and the dispatch ran. The
        watcher does pick up a new FILE in a directory it already watches; what
        AGENTS.md warns about is the DIRECTORY not existing at session start.
        This is the second time I have made this prediction and been refuted by
        the same mechanism; see `tasks/signal-options-2026-09-06.md` DECIDED,
        which already recorded the `fable-designer` case before I repeated it.
DISPATCH: Agent(subagent_type="fable-planner", description="Plan the
        placement-path parse repair", prompt=<the whole of "The brief" below>).
        If it ever comes back not found, WAIT AND RETRY rather than silently
        substituting opus-planner, because the effort differs: the model
        override wins over the definition's model and not over its `effort`.
DELIVERABLE: tasks/placement-path-parse-plan.md, written by the leg, committed
        by the caller. The leg commits nothing.
AFTER IT RETURNS: commit the plan path-scoped, then gate it. Both plan reviewers
        audit the Premises table and a load-bearing claim absent from it is a
        blocker.
```

## Why this task

O9 of the weekend signal review asked whether the placement path should be audited or deleted. The audit resolved to neither, because the eligible set it returns is empty and that empty set is a reading through a broken instrument rather than a real zero. Repairing the instrument is what makes O9 answerable at all.

`_reparse_entry_zone_bounds` matches `_ENTRY_RE` against `raw_response`. On a mech-produced signal `raw_response` carries a `<brief_directive>` block plus the five-section canonical brief, not the retired LLM trade-plan render the regex was written against, so the bounds come back `None` and the observer never arms.

## The brief

Copy everything below this line into the `prompt` argument.

---

Write the implementation plan for repairing the placement-path observer's entry-zone parse in BookSmart. Deliverable file: `tasks/placement-path-parse-plan.md`.

Read `AGENTS.md` at the repo root first. It is long and it binds you.

**The request.** The placement path is an observer that records where price went relative to a signal's entry zone. It never initialises on the live producer, because the parse it uses reads for a render that the live producer does not emit. `_reparse_entry_zone_bounds` matches `_ENTRY_RE` against `raw_response`. On a mech-produced signal, `raw_response` carries a `<brief_directive>` block plus the five-section canonical brief, not the retired LLM trade-plan render that `_ENTRY_RE` was written against. So the regex cannot match, the bounds come back `None`, and the observer never arms. **Plan the repair, not the deletion.**

**Anchors, measured 2026-09-07 by grep over `src/`.** Line numbers in this repo drift and AGENTS.md says to anchor on the identifier. These were true that day; re-verify each one you use.

- `src/booksmart/ai/orchestrator.py:193`, `_ENTRY_RE`
- `:223`, `def _reparse_entry_zone_bounds(text: str) -> tuple[float, float] | None`
- `:235`, `entry_matches = list(_ENTRY_RE.finditer(pre_region))`
- `:3663`, a **second** `_ENTRY_RE.finditer(pre_region)` at a different call site. Account for it. A repair that fixes one and not the other, or that fixes both when only one is broken, is a defect either way.
- `:4060`, `def _init_placement_path`
- `:4078`, `bounds = _reparse_entry_zone_bounds(raw_response or "")`
- `:1763`, `self._init_placement_path(signal, response_text, emitted_at, emission_price)`
- `src/booksmart/signals/bias_tracker.py:271` and `:291`, `parse_brief_directive`, the parser that already understands the mech payload
- `src/booksmart/ai/mech_directive.py:1080-1098`, where the `<brief_directive>` block is rendered

**Phase 0, before your first hypothesis.** Grep `tasks/` and `docs/` for the symptom's own identifiers: `_ENTRY_RE`, `_reparse_entry_zone_bounds`, `placement_path`, `placement path`. Known hits that already say something about this: `tasks/signal-options-2026-09-06.md` section 1 (the O9 audit that found this), `tasks/signal-council-2026-09-05.md`, `tasks/bias-surface-plan-2026-08-28.md`, `tasks/plan4-commit-review-log.md`, `tasks/archetype-construction-build-sheet.md`, `tasks/intel-app-design-2026-09-01.md`. A prior claim marked predicted or expected and never checked is a competing hypothesis with a head start.

**What you must settle, each as a locked decision.**

1. **What the entry zone actually is on a mech signal.** Does the mech payload carry entry bounds in a structured field already, so the right repair is to stop parsing prose at all? Or must something be parsed? Decide from the code and the data, not from the shape of the old regex.
2. **The second call site at `:3663`.** Same defect, different defect, or correct as written.
3. **Whether the two producers must both keep working.** The retired LLM producers wrote rows before 2026-08-14 and mech has written every constructed signal since. Decide whether the repaired path handles both or only mech, and give the reason a row in the premises table.
4. **Backfill.** Existing rows carry unparsed `raw_response`. In scope or not. A reason for not doing work is a load-bearing claim and gets a premises row on the same evidence bar as any claim supporting work.
5. **Whether this changes what a trader receives.** It should not; the placement path is an observer. If you find it reaches emission or delivery, say so loudly, because that makes the decision the operator's rather than an implementation detail.

**Constraints.**

- **This is a repair, not a deletion.** O9's audit-or-delete question cannot be answered until the instrument reads. Do not plan to remove the placement path.
- If your plan would delete substantial logic that is not ours, touch `BaseFeed` or `BaseOptionsFeed`, add a Rithmic path in Python, or write `.env`, that is a STOP condition. Stop and say so in the plan rather than planning through it.
- **Do not open `.env.prod` or `.env.staging`** with any tool, and never run a bare `docker compose config`. If a task seems to need those contents, it does not.
- **Three sessions share this working tree.** Write only `tasks/placement-path-parse-plan.md`. **Do not commit and do not stash.** The caller commits your file when you return. Touch no source, no test, no config, no migration.
- The live database is reachable and reading it is allowed: `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "..."` from **PowerShell**, not Bash, because Git Bash rewrites container-side paths. The database is `booksmart`. Schemas are split and are not guessable from a table's subject, so ask the catalog: `select table_schema, table_name from information_schema.tables where table_name = '<name>';`. Signals are in `booksmart_data`.
- **2026-09-07 was Labor Day** and the tape is near-empty for it by design. An absence measured over that date is not evidence of a fault.

**Gates the implementer must pass, and you name them in the plan.**

- `$env:PYTHONPATH="src"; python -m pytest tests -q`. `PYTHONPATH=src` is mandatory or you are testing a different tree.
- `python -m ruff check --no-cache src scripts tests`. Without `--no-cache` this reports clean on a tree that is not.
- `python scripts/vale_changed.py` for prose, never bare `vale`.
- **Red before green, as separate commits.** The failing test lands on its own so the red state is in git history. If code has to move before the new behaviour fits, that move is a prefactor commit touching no test file. Mark every step prefactor, red, or green.
- Every new test declares a size. Unmarked means small, and small means one process, memory and the source tree: no socket, no subprocess, no sleep, no database, no wall clock.
- No emoji anywhere in code, comments, docstrings, log messages, or test names.
- The comment budget is enforced by a pre-commit hook: comment blocks cap at 3 consecutive lines, docstrings at 15, and past 10 net added comment lines a diff's comment share caps at 50%.
- A `Dnnn` decision number is allocated in `docs/work-inventory.md` and nowhere else. Say in the plan that one is needed; do not allocate it yourself.

**Reading.** You are reading the tree at commit `022ad724` on `main` or later. Cite line numbers against the revision you actually read, and say which.

Return the plan in your answer as well as writing the file.
