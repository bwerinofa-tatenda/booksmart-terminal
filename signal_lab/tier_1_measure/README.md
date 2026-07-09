# Tier 1 — Measure

**Purpose:** Make signal-pipeline behaviour observable before changing anything. Every Phase 3 tuning decision is gated by data from this tier.

## Items

| Item | Why | Effort |
|---|---|---|
| `attempt_counter/` | Today every NO_SIGNAL and VETO is logged as plain text. We need structured per-attempt rows so we can compute emission rate / veto kill rate / gate histogram. | M |
| `gate_attribution/` | When the model says NO_SIGNAL, the *reason* is in free-form prose. We need a structured token (`NO SIGNAL: GATE_<N>(_b)? — <reason>`) so the counter can histogram the failing gate. | S |
| `replay_harness/` | Run the LLM signal stage offline against persisted `raw_response` context dumps. Lets us A/B compare skill versions on a fixed corpus without touching live. | M |

## How the items relate

`attempt_counter` is the data sink. `gate_attribution` is a contract on the model's output so the counter can extract structured `reason` codes. `replay_harness` is an offline driver that reuses the same instrumentation in counter+attribution to produce relative comparisons.

```
                 ┌─────────────────────┐
                 │  trader_expert.md   │
                 │  (gate attribution  │
                 │   contract)         │
                 └──────────┬──────────┘
                            │ emits structured NO_SIGNAL: GATE_<N> ...
                            ▼
┌──────────────┐    ┌─────────────────────┐    ┌──────────────────┐
│  Live runtime │──▶│  attempt_counter    │◀──│  replay_harness   │
│  (killzone    │   │  (SQLite-backed     │    │  (offline driver │
│   loop)       │   │   structured rows)  │    │   on historical  │
└──────────────┘    └──────────┬──────────┘    │   raw_response)  │
                               │                └──────────────────┘
                               ▼
                    ┌─────────────────────┐
                    │  /signal_stats      │
                    │  Telegram command + │
                    │  daily digest       │
                    └─────────────────────┘
```

## Acceptance criteria for the tier

- A 7-day live capture produces a JSON / CSV summary with: total attempts, EMITTED count, NO_SIGNAL count, VETOED count, PIPELINE_ERROR count, gate histogram, per-killzone breakdown.
- The same harness can be run offline against the last 14 days of `signals.raw_response` and produces a comparable summary.
- No production behaviour change: emission rate over the measurement window is statistically indistinguishable from pre-instrumentation.

## Where the code lives

- Production code:
  - `src/booksmart/signals/attempts.py` (counter persistence)
  - `src/booksmart/ai/orchestrator.py` (gate attribution parser)
  - `src/booksmart/telegram/bot.py` (signal_stats command with killzone filter)
  - `src/booksmart/monitoring/signal_attempts_digest.py` (daily digest)
  - `src/booksmart/main.py` (digest cron job at 00:10 UTC)
- Production tests:
  - `tests/test_signal_attempts_repo.py`
  - `tests/ai/test_orchestrator_attempts.py`
  - `tests/ai/test_no_signal_attribution_parse.py`
  - `tests/test_telegram_signal_stats.py`
  - `tests/test_signal_attempts_digest.py`
- Offline driver: `signal_lab/tier_1_measure/replay_harness/` (loaders, runner, report, CLI)
- Replay tests: `tests/test_replay_loader.py`, `tests/test_replay_runner.py`, `tests/test_replay_report.py`
- Run reports: `signal_lab/tier_1_measure/results/` (gitignored)
