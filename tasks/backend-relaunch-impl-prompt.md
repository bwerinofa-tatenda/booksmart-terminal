# Codex implementation brief — backend relaunch sprint

Execute the build sheet at `tasks/backend-relaunch-build-sheet.md` EXACTLY, including the
"Orchestrator amendments" section at the bottom (A1 — news `fetch` must be fetch-only —
is part of Commit B's scope). The sheet was produced by an xhigh planning pass and
fact-checked; its `file:line` citations are trustworthy, but follow CONTENT, not line
numbers, where your own edits shift them. The sheet's self-corrections stand (e.g.
attempt writers live in `src/booksmart/signals/attempts.py`, not `signals/repository.py`).

## What to produce (working-tree edits only — NO git commits)
1. **Commit-A file set:** `alembic/versions/0022_runtime_persistence_schema.py` (full
   content is in the sheet), `tests/test_migration_0022.py` (conventions from
   `tests/test_migration_0020.py` / `tests/test_migration_0013.py`), and the
   `scripts/test_migrations_timescale.ps1` updates (sheet Commit A section + Contradiction
   9: the harness is stale at 0020 — bring head assertions to 0022, rollback target 0021,
   add the table/column/index/identity assertions listed).
2. **Commit-B file set:** the three profile YAMLs (full content in the sheet),
   `docker-compose.yml` (full service blocks in the sheet), `.env.example` edits (sheet),
   the profile-test updates (sheet "Profile tests" list), and amendment A1: minimal,
   profile-driven change so `features.news: fetch` never registers/executes the news
   broadcast path (`src/booksmart/main.py` — the sheet cites the two sites), `broadcast`
   and `off` unchanged, plus a targeted test proving fetch registers no broadcast job
   while broadcast does.

## Hard rules
- NEVER read or modify `.env.prod` or any `.env*` file except `.env.example`.
- NEVER run `docker compose` with `--env-file .env.prod` (it renders secrets). For compose
  syntax validation use dummy values via shell env, e.g.
  `$env:GC_TELEGRAM_BOT_TOKEN='x'; $env:ES_TELEGRAM_BOT_TOKEN='x'; $env:NQ_TELEGRAM_BOT_TOKEN='x'; docker compose config --quiet`.
- Do NOT run `scripts/test_migrations_timescale.ps1` (needs Docker + minutes; the
  orchestrator runs it at the gate phase). Edit it only.
- Do NOT git-commit, stage, revert, or clean anything. The working tree contains many
  unrelated modified/untracked files — leave every file you were not told to change
  untouched.
- Match existing style; surgical diffs; no features beyond the sheet + A1.

## Gates to run yourself before finishing (report outputs)
- `PYTHONPATH=src` is MANDATORY for every pytest run (stale editable install otherwise):
  - Commit A list: `python -m pytest tests/test_migration_0022.py tests/test_migration_0020.py tests/test_migration_0013.py tests/ai/test_mech_directive_diff.py tests/signals/test_regime_transition_loop.py tests/signals/test_emission_wiring.py tests/signals/test_construction_wiring.py -q`
  - Commit B list: `python -m pytest tests/test_session_profile.py tests/test_es_nq_products.py tests/integration/test_wp8_boot_smoke.py tests/options/test_cboe_feed.py tests/options/test_options_spec_wp1c.py -q` plus your new A1 test target.
- `python -m ruff check` over the files you touched.
- The dummy-env compose syntax check above.
The global suite baseline is NOT green — only these targeted lists must be green. If a
targeted test fails for a PRE-existing reason unrelated to your change, report it; do not
chase unrelated failures.

## Final report (stdout)
Files changed (paths); per-gate pass/fail with counts; any deviation from the sheet with
one-line justification; anything not completed and why.
