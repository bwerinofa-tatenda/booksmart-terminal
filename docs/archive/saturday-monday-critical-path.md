# Saturday → Monday Critical Path

**Created:** 2026-05-16 (Saturday) · **Owner:** signal-pipeline audit follow-up
**Goal:** Be fully ready for Monday's first signal-loop iteration so that **every Phase 2 measurement attempt is captured** from minute one of Monday's first killzone.

## Why this exists

The May 2026 audit identified that the signal pipeline is structurally biased toward `NO_SIGNAL`. The audit recommended measurement before tuning. **Measurement requires `signal_attempts` to be live and capturing rows.** If the live data-collection pipeline is not deployed by Monday morning, every trading day of delay is a calendar week of decision delay (we need 5 consecutive days of clean data before Phase 2 conclusions are statistically reasonable).

**Critical correction:** the historical `signals` SQLite table contains only EMITTED signals. NO_SIGNAL / VETOED / PIPELINE_ERROR contexts are not persisted. So the replay harness (in `signal_lab/tier_1_measure/replay_harness/`) cannot answer the audit's central question against legacy data. We need the new `signal_attempts` table — *with* a `context_payload` column — populated from Monday onward to enable real replay.

## Hard-blocking critical path

These items **must be live and verified by Monday's first killzone**:

1. `signal_attempts` table — schema, repo, orchestrator hooks at all four exit paths, with `context_payload` (gzipped JSON) capturing the input context for every attempt.
2. Gate attribution contract — `trader_expert.md` requires a structured `NO SIGNAL: GATE_<N>(_b)? — <reason>` first-line on NO_SIGNAL output, with `_parse_signal_response` extracting the failed gate.
3. Synthetic-feed smoke test — verify all four orchestrator exit paths each write exactly one attempt row with the correct outcome and (where applicable) failed_gate.

## High-value Saturday additions

These are stretch goals that don't hard-block Monday but compound future leverage:

4. `/signal_stats` Telegram command — operator visibility into the four-outcome breakdown over a time window.
5. Daily digest task — automated visibility once Monday's data is flowing.
6. Replay harness scaffold — fixture-tested driver that runs against the new `signal_attempts` schema; actual real-data run waits for Tuesday onward.
7. Deterministic veto checker behind a feature flag (`AI_VETO_DETERMINISTIC=false` default) — code lands but behavior is unchanged.
8. Emission-rate regression test scaffold — corpus loader, baseline JSON shape, meta-tests; corpus stays empty until Monday's `signal_attempts` rows seed it.

## Deliberately NOT this weekend

- Tier 3 skill softening (4 items)
- Tier 4 GATE 1 macro-NEUTRAL edit
- Tier 2 veto criteria alignment prompt rewrite
- Veto A/B experiment (needs market open)

Each of these is gated on Phase 2 measurement data. Pre-shipping them is a guess and would compound with the other changes such that we couldn't attribute a metric move to any specific lever.

## File-by-file plan

### A. `signal_attempts` table (hard-blocking)

| File | Action |
|---|---|
| `src/booksmart/signals/attempts.py` | New file. `SignalAttemptModel` on `BriefsBase`. `SignalAttemptRepo` with `record(...)` and `summarize(...)`. gzip helpers for `context_payload`. |
| `src/booksmart/core/database.py::create_briefs_tables` | Import the new `attempts` module so `BriefsBase.metadata.create_all` picks up the table. |
| `src/booksmart/ai/orchestrator.py::generate_signal` | Record one attempt at each of the four exit paths (EMITTED, NO_SIGNAL, VETOED, PIPELINE_ERROR), passing the input `ctx`. |
| `tests/signals/test_attempts_repo.py` | New. CRUD round-trip, gzip integrity, summary aggregation, time-range filtering. |
| `tests/ai/test_orchestrator_attempts.py` | New. One row per exit path; outcome correctly classified; failed_gate populated when present. |

### B. Gate-attribution contract (hard-blocking)

| File | Action |
|---|---|
| `skills/trader_expert.md` | Add a "## NO_SIGNAL Output Contract" subsection under Output Format with the `NO SIGNAL: GATE_<N>(_b)? — <reason>` regex and ≥3 worked examples. |
| `src/booksmart/ai/orchestrator.py::_parse_signal_response` | Extract `failed_gate` from the first line when `signal_type == NO_SIGNAL`. |
| `tests/ai/test_micro_skill_contract.py` | Add assertion that the contract subsection is present. |
| `tests/ai/test_no_signal_attribution_parse.py` | New. Parse round-trips for valid + invalid examples; legacy free-form fallback. |

### C. Synthetic-feed smoke test (hard-blocking)

| File | Action |
|---|---|
| `tests/ai/test_orchestrator_attempts.py` | Drive `generate_signal` four times with a stubbed LLM provider that returns each of the four outputs in turn; assert four rows with correct outcomes. |

### D. `/signal_stats` Telegram command (Saturday stretch)

| File | Action |
|---|---|
| `src/booksmart/telegram/bot.py` | Register `CommandHandler("signal_stats", self._handle_signal_stats)`. |
| `src/booksmart/telegram/formatters.py` | New `format_signal_stats(summary: dict) -> str` formatter. |
| `tests/test_telegram_signal_stats.py` | New. Render test for the formatted summary. |

### E. Daily digest (Saturday stretch — defer if time-pressed)

Defer to Sunday or Monday morning; not on the hard-blocking path.

## Definition of Done — Saturday

You're "Monday-ready" when **all of these are true**:

- [x] Plan written in `docs/archive/saturday-monday-critical-path.md` and allow-listed in `.gitignore`.
- [ ] `signal_attempts` table exists in SQLite via `create_briefs_tables()` round-trip.
- [ ] `record_attempt` persists each of the four outcome classes correctly with gzipped `context_payload`.
- [ ] Every orchestrator exit path writes exactly one attempt row.
- [ ] `failed_gate` is extracted from structured `NO SIGNAL: GATE_<N> — <reason>` first-line.
- [ ] `trader_expert.md` carries the NO_SIGNAL contract subsection with ≥3 worked examples.
- [ ] All targeted tests pass (`tests/signals/test_attempts_repo.py`, `tests/ai/test_orchestrator_attempts.py`, `tests/ai/test_no_signal_attribution_parse.py`, `tests/ai/test_micro_skill_contract.py`).
- [ ] `python -m ruff check src tests` is clean for the touched files.
- [ ] Status board in `signal_lab/IMPLEMENTATION_PLAN.md` updated.

## Stretch DoD (Saturday — nice to have)

- [ ] `/signal_stats` Telegram command live and rendering correctly.
- [ ] Replay harness scaffold (offline, fixture-tested) lands at `signal_lab/tier_1_measure/replay_harness/`.
- [ ] Deterministic veto checker behind `AI_VETO_DETERMINISTIC=false` flag (default off).
- [ ] Emission-rate regression test scaffold with empty corpus + meta-tests.

## Sunday (buffer)

- Resolve any issues from Saturday's smoke tests.
- Run `python -m ruff check src scripts tests` and the full `tests/ai` + `tests/signals` suites.
- Pre-deploy: confirm `BriefsBase.metadata.create_all` against a fresh SQLite snapshot creates the new table without collision.
- Rest.

## Monday — markets open

Operational, not coding:

- **Pre-killzone:** deploy. Tail logs for first `record_attempt` insert.
- **First killzone fires:** verify (manually via SQLite or via `/signal_stats 24h` if shipped) that one row landed with correct shape.
- **Throughout the day:** spot-check `failed_gate` values are landing as structured `GATE_<N>` rather than `GATE_UNKNOWN` (which would indicate the model is ignoring the contract).
- **End of day:** review the first day's outcome distribution and gate histogram. Flag anomalies.

## Tuesday onward

- The replay harness gets its first real run against Monday's `signal_attempts.context_payload` rows.
- After 5 trading days: write `signal_lab/tier_1_measure/results/phase_2_measurement.md`. Decide between Tier 2 / Tier 3 / Tier 4 levers based on the gate histogram.

## Risk register

| Risk | Mitigation |
|---|---|
| `BriefsBase.metadata.create_all` fails to create the new table on a populated SQLite | Test against a fresh `:memory:` SQLite in CI; document the migration step in the PR description. |
| Model ignores the gate-attribution contract on Monday | `failed_gate=GATE_UNKNOWN` is itself surfaceable in `/signal_stats`; alert if `> 30%` of NO_SIGNAL rows are GATE_UNKNOWN. |
| `context_payload` gzipped JSON balloons SQLite size | Each attempt is roughly 3–8KB compressed; ~1.6MB/week at 100 attempts/week. Add 30-day retention sweep as deferred follow-up; not critical for Saturday. |
| Adding the orchestrator hook reintroduces a perf regression | Hook is a single SQLite insert with gzip; budget < 5ms. Smoke-test with `time.perf_counter()` in the test if needed. |
| Operator sees attempts table but mistakes it for the live `signals` table | `/signal_stats` output explicitly labels it as "AI signal-pipeline attempts (raw)" vs the existing `signals` table which is "emitted signals only". |

## Status

Tracked here and in `signal_lab/IMPLEMENTATION_PLAN.md`. This doc is the single source of truth for the weekend's critical-path execution.
