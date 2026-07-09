# Attempt Counter

**Status:** shipped

**Status notes:** Implemented in `src/booksmart/signals/attempts.py` with persistence in the booksmart-data (Postgres) store via `SignalAttemptModel`. The `signal_attempts` table is created by Alembic migration `0014_booksmart_data_schema.py`.

## Problem

`@c:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\ai\orchestrator.py:354-489` produces three logical outcomes per call:

- `EMITTED` (signal saved + broadcast)
- `NO_SIGNAL` (parser returned `signal_type=NO_SIGNAL` or model said so)
- `VETOED` (orchestrator's `_veto_signal` rejected)
- `PIPELINE_ERROR` (exception caught, returns None)

All four currently land as **plain-text log lines** (`logger.info("AI analysis: NO SIGNAL for %s", ...)` and friends). There is no structured store, so we cannot answer: *what fraction of in-killzone attempts emit a signal? which gate fails most often? what's the veto kill rate of MEDIUM signals?*

## Scope

Add a structured per-attempt persistence layer that captures every orchestrator call along with its outcome and contextual metadata. Expose summaries through a Telegram command and a daily monitoring digest.

## Contract

Schema (proposed Alembic migration `0005_add_signal_attempts.py`):

```sql
CREATE TABLE signal_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,                       -- ISO-8601 UTC
    instrument TEXT NOT NULL,
    killzone TEXT,                                  -- null if outside killzone
    killzone_slot_number INTEGER,
    outcome TEXT NOT NULL,                          -- EMITTED|NO_SIGNAL|VETOED|PIPELINE_ERROR
    signal_id INTEGER,                              -- FK to signals.id when EMITTED
    confidence TEXT,                                -- LOW|MEDIUM|HIGH|null
    failed_gate TEXT,                               -- e.g. "GATE_4b" or "GATE_3" — null unless NO_SIGNAL
    veto_reason TEXT,                               -- null unless VETOED
    error_class TEXT,                               -- null unless PIPELINE_ERROR
    macro_provider TEXT,
    macro_model TEXT,
    micro_provider TEXT,
    micro_model TEXT,
    latency_ms INTEGER
);
CREATE INDEX ix_signal_attempts_created_at ON signal_attempts(created_at);
CREATE INDEX ix_signal_attempts_outcome ON signal_attempts(outcome);
CREATE INDEX ix_signal_attempts_failed_gate ON signal_attempts(failed_gate);
```

## Files touched

- New: `alembic/versions/0005_add_signal_attempts.py`
- New: `src/booksmart/signals/attempts.py` — `SignalAttemptRepo`, `record_attempt(...)`, `summarize(...)`
- Modified: `src/booksmart/ai/orchestrator.py` — record attempt in each of the four exit paths in `generate_signal`
- Modified: `src/booksmart/telegram/bot.py` — add `/signal_stats` command (range = last 24h / 7d / 14d), with optional `--killzone NAME` filter
- New: `src/booksmart/monitoring/signal_attempts_digest.py` — daily digest publisher
- Modified: `src/booksmart/main.py` — schedule daily digest at a fixed UTC time

## Tests

- `tests/test_signal_attempts_repo.py` — repo CRUD round-trip, summary aggregation, time-range filtering
- `tests/ai/test_orchestrator_attempts.py` — orchestrator writes one attempt row per `generate_signal` call, with correct outcome for each of the four exit paths
- `tests/test_telegram_signal_stats.py` — `/signal_stats` returns formatted summary with the four outcomes and the top three failed gates

## Definition of Done

1. Every call to `orchestrator.generate_signal()` writes exactly one row to `signal_attempts`.
2. Calling `/signal_stats 7d` in Telegram returns a 4-line block (EMITTED / NO_SIGNAL / VETOED / PIPELINE_ERROR) plus a top-3 gate histogram.
3. Daily digest fires once per day during a sensible UTC window and posts to the monitoring thread.
4. Ruff clean; targeted tests pass; integration smoke run shows attempts captured during one live killzone.

## Dependencies

- Soft dependency on `gate_attribution` for the `failed_gate` column to be useful — until that contract ships, `failed_gate` is best-effort parsed from free-text. Counter is still useful without it (the four outcome buckets are deterministic).

## Status notes

Shipped. See `src/booksmart/signals/attempts.py` for persistence layer,
`src/booksmart/monitoring/signal_attempts_digest.py` for daily digest,
and `tests/test_signal_attempts_repo.py` for repo tests.

## Inspection tools

Two host-only, read-only CLIs live alongside this README:

- `inspect_attempts.py` — outcome / gate / veto / error histograms over
  `signal_attempts`, per-killzone breakdown, and a recent-attempts tail.
  Use this as the standing answer to *"what's the emission rate looking
  like this week?"*. Flags: `--db`, `--days`, `--limit`, `--instrument`.
- `inspect_attempts_context.py` — decompresses `context_payload` blobs
  via `booksmart.signals.attempts.decompress_context` and tabulates
  `signal_horizon` / `window_fill_pct` per indicator. Use this to verify
  the horizon contract that GATE 2 / GATE 3 in
  `skills/trader_expert.md` rely on. Default invocation walks the last
  10 NO_SIGNAL attempts whose `failed_gate` mentions GATE_2 or GATE_3.
  `--check` exits non-zero if any of the four core indicators (delta,
  svi, program, absorption) failed to expose `signal_horizon` in any
  sampled attempt — wire it into a post-deploy gate.

Both default to `D:/booksmart-data/options.db`; pass `--db` for another
path. Both require `pip install -e .[dev]` so `booksmart.signals.attempts`
can be imported.

Examples:

```bash
python signal_lab/tier_1_measure/attempt_counter/inspect_attempts.py
python signal_lab/tier_1_measure/attempt_counter/inspect_attempts.py --days 1 --limit 5
python signal_lab/tier_1_measure/attempt_counter/inspect_attempts_context.py
python signal_lab/tier_1_measure/attempt_counter/inspect_attempts_context.py --outcome ALL --days 1
python signal_lab/tier_1_measure/attempt_counter/inspect_attempts_context.py --check
```
