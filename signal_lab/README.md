# Signal Lab

Signal Lab is the research, instrumentation, and experimentation surface for the BookSmart signal-generation pipeline. Its job is to make signal-pipeline behaviour **observable, measurable, and tunable** so that changes to skills / orchestrator / gates can be validated against real signal emission rate and quality before they ship.

## Why Signal Lab exists

The signal pipeline today is a multi-stage AND-chain (~12 gates across `skills/trader_expert.md` and `src/booksmart/ai/orchestrator.py`), with `signal_veto_enabled=True` by default and several `"uncertainty → NO_SIGNAL"` defaults. Joint-pass probability is structurally low.

We need a controlled space to:

1. **Measure** the actual emission rate, NO_SIGNAL gate distribution, and veto kill rate **before** tuning anything.
2. **Tune** stringency surgically (skill softening, veto alignment, LOW-tier activation, target sourcing).
3. **Replay** changes against historical context dumps to verify the directional impact of each change.
4. **Regress** so that future tightening of any one gate cannot silently halve emission rate without a test failing.

## Folder map

| Folder | Purpose |
|---|---|
| `tier_1_measure/` | Instrumentation: structured signal-attempt counter, NO_SIGNAL gate-attribution contract, offline replay harness. Measure first, tune second. |
| `tier_2_veto_audit/` | Audit and align the orchestrator veto pass against the skill's GATE 3 / GATE 4b / GATE 5 / GATE 8 semantics. Address the veto↔skill redundancy that quietly kills MEDIUM signals. |
| `tier_3_skill_softening/` | Surgical edits to `skills/trader_expert.md`: demote `uncertainty → NO_SIGNAL` defaults, activate the LOW tier the parser already supports, loosen GATE 3 MEDIUM and GATE 6 target sourcing. |
| `tier_4_macro_audit/` | Audit the macro→micro confidence handoff. Loosen GATE 1 when macro returns MEDIUM / NEUTRAL so the strict macro probability construction doesn't silently lock out the entire MEDIUM micro tier. |
| `tier_5_discipline/` | Continuous emission-rate regression tests so the system can never silently tighten itself again. |
| `IMPLEMENTATION_PLAN.md` | Master phased plan with definition-of-done, dependencies, owner notes, and risk register. Single source of truth for status. |

## Where the actual code lives

Signal Lab is the **planning, instrumentation, design, and reporting** surface. Production code goes in its canonical place:

- **Production code** (signal-attempt counter, gate-attribution parsing, LOW-tier emit) → `src/booksmart/...`
- **Production tests** → `tests/...`
- **Offline tooling and replay scripts** (host-only, not container) → inside the relevant Signal Lab item folder
- **Designs, README specs, results** → inside the relevant Signal Lab item folder
- **Run artifacts** (CSVs, charts, reports from runs) → `<item>/results/` (gitignored by `signal_lab/.gitignore`)

## Conventions

- **One folder per concrete deliverable.** Every folder has a `README.md`.
- **Spec shape** for each item README: **Problem → Scope → Files touched → Tests → Definition of Done → Status**.
- **Status** is tracked at the top of each item README (`Status: not_started | spec_complete | in_progress | shipped | archived`) and rolled up in `IMPLEMENTATION_PLAN.md`.
- **Results** go under `<item>/results/` and are gitignored unless the user explicitly allow-lists a report.
- **No production behavior is added by Signal Lab folders themselves.** Every implementation lands in `src/booksmart/` or `tests/`, then is documented and tracked here.

## Docker copy caveat

Per `AGENTS.md`, the BookSmart Dockerfile copies `src/`, `alembic/`, `skills/`, but **not** `scripts/` or arbitrary repo-root folders. Signal Lab won't be copied into the image either. Offline tooling here is designed to run **from the host** against persisted SQLite (`D:/booksmart-data/`) and host log files, not inside the running container.

## WAL sidecar / live-DB caveat

`options.db` runs in WAL mode (`PRAGMA journal_mode=WAL`), so recent commits live in the `options.db-wal` / `options.db-shm` sidecar files until a checkpoint folds them in. Two consequences for host-side access:

- **Copying the DB:** a plain copy of `options.db` while the stack is up loses any un-checkpointed commits. Copy the `-wal` and `-shm` sidecars alongside it, or stop the container (clean shutdown checkpoints) before copying.
- **Reading the live file:** host tools must open it **read-only** (`?mode=ro&uri=true`) so they never take a write lock or convert the journal mode of the file the container owns. `loaders.py` and `scripts/eval_macro_briefs.py` already do this; follow the same pattern for any new host tool.

## Recommended starting point

`tier_1_measure/replay_harness/README.md` — run an offline replay against the last 7–14 days of saved `signals.raw_response` data **before** changing any skill or orchestrator behaviour. The empirical numbers tell us which downstream tier to invest in:

- If model emits NO_SIGNAL too often → **Tier 3** (skill softening)
- If model emits MEDIUM but veto kills it → **Tier 2** (veto alignment)
- If model is correctly cautious; setups are genuinely rare → **stop, no change needed**

Without that measurement, every fix is a guess.

## Status

See `IMPLEMENTATION_PLAN.md` for the live phase status.
