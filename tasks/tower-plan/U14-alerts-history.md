# U14: P6, the `monitoring_alerts` history domain (two commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U14-alerts-history.md`.

**What and why.** The monitoring service writes one row to `public.monitoring_alerts` for every
alert it sends (U13). Tower's MONITOR page will list those rows, so this unit makes the table a
history domain: `get_history` with `domain: "monitoring_alerts"` returns the six fields the writer
stores, oldest first. The column `at`, when the rule fired, is the cursor and ships under the name
`ts`. The writer stamps its product's root (`GC`), so the page matches the root exactly: with no
`instrument` in the request it is the process's own product, and with one it is the product named.
It makes two commits:

1. **R (red):** the contract lists the domain; the Python contract test gets a fixture row; a new
   test file pins the store, the fields and values, the order and the cut, and the product keying.
   Five Python tests and one frontend contract test fail.
2. **G (green):** the normalizer and the domain entry in `history_api.py`; the kit names the
   domain; the kit's mock builds its rows.

Every change is given below as exact text. Change no other line of these files, and change no other
file: `frontend/contract/ws_contract.json`, `tests/websocket/test_frontend_contract.py`,
`tests/websocket/test_history_monitoring_alerts.py` (new), `src/booksmart/websocket/history_api.py`,
`frontend/packages/kit/src/types/history.ts`, `frontend/packages/kit/src/services/mock/fixtures/events.ts`,
`frontend/packages/kit/src/services/mock/history.ts`.

---

## Step R (red): the contract and the tests expect the domain

#### R.1 EDIT `frontend/contract/ws_contract.json`

```find
    "ledger_gate_decisions": ["ts", "instrument", "side", "emit", "enabled", "conviction", "raw_conviction", "threshold", "conviction_met", "confirmation_is_new", "fresh_type", "fresh_age_s", "decay_half_life_s", "freshness_window_s", "reason"]
```

```replace
    "ledger_gate_decisions": ["ts", "instrument", "side", "emit", "enabled", "conviction", "raw_conviction", "threshold", "conviction_met", "confirmation_is_new", "fresh_type", "fresh_age_s", "decay_half_life_s", "freshness_window_s", "reason"],
    "monitoring_alerts": ["ts", "instrument", "severity", "rule", "value", "message"]
```

#### R.2 EDIT `tests/websocket/test_frontend_contract.py`

```find
    LiquidityRegimeModel,
    SessionCVDModel,
```

```replace
    LiquidityRegimeModel,
    MonitoringAlertModel,
    SessionCVDModel,
```

#### R.3 EDIT `tests/websocket/test_frontend_contract.py`

```find
            reason="conviction 0.52 confirmed by LOADING_AGGRESSIVE",
        ),
    }


def test_every_contract_history_domain_is_registered() -> None:
```

```replace
            reason="conviction 0.52 confirmed by LOADING_AGGRESSIVE",
        ),
        "monitoring_alerts": MonitoringAlertModel(
            at=TS, instrument="GC", severity="CRITICAL", rule="bridge.feed_age_seconds",
            value=187.3, message="FEED LAGGING: data is 187s behind the market.",
        ),
    }


def test_every_contract_history_domain_is_registered() -> None:
```

#### R.4 CREATE `tests/websocket/test_history_monitoring_alerts.py`

```file
"""P6: the ``monitoring_alerts`` history domain (TD9 item 3).

One row per monitoring alert the service sent (``core.models.MonitoringAlertModel``,
queued by ``MonitoringService._record_alert``). The domain sends the six fields the
writer stores and nothing else, so Tower's MONITOR page shows the text the rule wrote.

The stamp ships as ``ts`` and carries ``at``, when the rule fired, which is also the
cursor. Keying is ``product``: the writer stamps its product's root (``GC``), so the
default page is the process's own product, matched exactly, and an explicit root reads
another product's alerts from the one table the three products share.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import (
    UserSettingModel,  # noqa: F401 — ensure model registered for create_all
)
from booksmart.core.models import MonitoringAlertModel
from booksmart.websocket.history_api import DOMAINS, HistoryApi

BASE = datetime(2026, 9, 25, 14, 0, 0, tzinfo=timezone.utc)
BEFORE = int((BASE + timedelta(hours=1)).timestamp())

# A CRITICAL with a reading, in the text the feed-age rule renders for 187.3 s.
_CRITICAL = {
    "instrument": "GC",
    "severity": "CRITICAL",
    "rule": "bridge.feed_age_seconds",
    "value": 187.3,
    "message": (
        "FEED LAGGING: data is 187s behind the market. Ticks are still arriving, so the "
        "link is fine and the bridge cannot keep up. Check its CPU and the option-chain "
        "subscriptions."
    ),
}


@pytest.fixture
async def store():
    """In-memory store with every table, and a HistoryApi whose pg and bd factories are
    the one engine."""
    from booksmart.core import booksmart_data as bd
    from booksmart.core import (
        booksmart_data_models,  # noqa: F401
        models,  # noqa: F401
    )
    from booksmart.core.database import Base

    await bd.init_booksmart_data("sqlite+aiosqlite://")
    engine = bd.get_bd_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    api = HistoryApi(pg_session_factory=bd.get_bd_session, bd_session_factory=bd.get_bd_session)
    try:
        yield bd, api
    finally:
        await bd.close_booksmart_data()


async def _add(bd, *rows) -> None:
    async with bd.get_bd_session() as session:
        for row in rows:
            session.add(row)


def _row(at, **overrides) -> MonitoringAlertModel:
    return MonitoringAlertModel(**{**_CRITICAL, "at": at, **overrides})


def _stamp(row) -> datetime:
    return datetime.fromisoformat(row["ts"]).replace(tzinfo=timezone.utc)


def test_domain_reads_the_pg_store() -> None:
    # The fixture gives both factories one engine, so no page can tell the stores apart.
    # The table is in ``public``, which in production only the pg factory reaches.
    assert "monitoring_alerts" in DOMAINS, "monitoring_alerts is not a history domain"
    assert DOMAINS["monitoring_alerts"].store == "pg"


async def test_fields_values_order_and_the_cut_on_at(store) -> None:
    bd, api = store
    reset = {
        "severity": "INFO",
        "rule": "indicator.reset",
        "value": None,
        "message": "Indicator state reset (daily)",
    }
    await _add(
        bd,
        _row(BASE + timedelta(minutes=15), **reset),
        _row(BASE),
        _row(BASE + timedelta(hours=2)),
    )
    out = await api.get_history(
        {"domain": "monitoring_alerts", "before": BEFORE, "instrument": "GC"}
    )
    rows = out["rows"]
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["monitoring_alerts"])
    assert [set(row) for row in rows] == [fields, fields]
    assert [_stamp(row) for row in rows] == [BASE, BASE + timedelta(minutes=15)]
    assert {key: rows[0][key] for key in _CRITICAL} == _CRITICAL
    assert {key: rows[1][key] for key in reset} == reset


async def test_own_root_by_default_and_an_explicit_root_reads_another(store, monkeypatch) -> None:
    """With no explicit instrument the page is the process's own product, matched exactly;
    an explicit root reads another product's alerts from the shared table."""
    bd, api = store
    await _add(
        bd,
        _row(BASE),
        _row(BASE + timedelta(minutes=5), instrument="ES"),
        _row(BASE + timedelta(minutes=10), instrument="NQ"),
    )
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))
    default = await api.get_history({"domain": "monitoring_alerts", "before": BEFORE})
    assert default["instrument"] == "GC"
    assert [row["instrument"] for row in default["rows"]] == ["GC"]
    explicit = await api.get_history(
        {"domain": "monitoring_alerts", "before": BEFORE, "instrument": "ES"}
    )
    assert explicit["instrument"] == "ES"
    assert [row["instrument"] for row in explicit["rows"]] == ["ES"]
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U14-alerts-history.md R`
   - Expect: `OP R.1 EDIT frontend/contract/ws_contract.json`, `OP R.2 EDIT
     tests/websocket/test_frontend_contract.py`, `OP R.3 EDIT
     tests/websocket/test_frontend_contract.py`, `OP R.4 CREATE
     tests/websocket/test_history_monitoring_alerts.py`, then `APPLY R ok ops=4
     files-written=3 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_history_monitoring_alerts.py tests/websocket/test_frontend_contract.py --tb=line`
   - This is the red run. Expect exactly five `FAILED` lines:
     - `FAILED tests/websocket/test_history_monitoring_alerts.py::test_domain_reads_the_pg_store`
     - `FAILED tests/websocket/test_history_monitoring_alerts.py::test_fields_values_order_and_the_cut_on_at`
     - `FAILED tests/websocket/test_history_monitoring_alerts.py::test_own_root_by_default_and_an_explicit_root_reads_another`
     - `FAILED tests/websocket/test_frontend_contract.py::test_every_contract_history_domain_is_registered`
     - `FAILED tests/websocket/test_frontend_contract.py::test_every_history_normalizer_emits_contract_fields[monitoring_alerts]`

     Then `5 failed, 67 passed, 2 warnings in <t>s` and `CHECK pytest exit=1`. Measured at 9,456
     ms. The messages, in the `E` lines above the summary, are the proof that R is red for the
     stated reason:
     - the first: `AssertionError: monitoring_alerts is not a history domain`;
     - the next two, one each: `booksmart.websocket.history_api.BadRequestError: unknown_domain`;
     - the fourth: `Extra items in the left set:` followed by `'monitoring_alerts'` (the contract
       lists a domain the backend doesn't register);
     - the fifth: `KeyError: 'monitoring_alerts'`.

     Any other failure, a different message, or an `error` is a STOP.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect one failed test, `× contract enumerations match ws_contract.json > history domains
     equal the contract history keys`, with `expected Set{ 'delta', 'session_cvd', …(29) } to
     deeply equal Set{ 'delta', 'session_cvd', …(30) }` and the diff line `-   "monitoring_alerts",`
     (the kit doesn't name the domain yet), then `Tests  1 failed | 73 passed (74)` and `CHECK
     vitest exit=1`. Measured at 5,576 ms. Any other failure is a STOP.
4. `node tasks/tower-plan/check.mjs ruff tests/websocket/test_history_monitoring_alerts.py tests/websocket/test_frontend_contract.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U14-alerts-history.md R`
   - Expect: `STAGED M	frontend/contract/ws_contract.json`, `STAGED M
     tests/websocket/test_frontend_contract.py` and `STAGED A
     tests/websocket/test_history_monitoring_alerts.py`; the commit hook's `All checks passed!`;
     git's own `[<branch> <sha>] test(history): ...` summary with `3 files changed, 138
     insertions(+), 1 deletion(-)` and `create mode 100644
     tests/websocket/test_history_monitoring_alerts.py`; then `COMMIT R ok sha=<sha> files=3`.

#### R COMMIT

```message
test(history): pin the monitoring alerts domain

TD9 item 3 puts the monitoring service's stored alerts on the wire as
a history domain. The contract lists the six fields the writer
stores, with the stamp at shipped as ts; the Python contract test
gets a fixture row; and a new test pins the pg store, the fields and
their values, the order and the cut on at, and the product keying: the
process's own root by default and another product's on request. Red:
no domain named monitoring_alerts exists on either side of the socket.

Step R of U14 in tasks/tower-plan.md.
```

---

## Step G (green): the domain, the kit's name for it, and the mock

#### G.1 EDIT `src/booksmart/websocket/history_api.py`

```find
    LiquidityRegimeModel,
    SessionCVDModel,
```

```replace
    LiquidityRegimeModel,
    MonitoringAlertModel,
    SessionCVDModel,
```

#### G.2 EDIT `src/booksmart/websocket/history_api.py`

```find
        "reason": row.reason,
    }


def normalize_market_brief_summary(row: MarketBriefModel) -> dict:
```

```replace
        "reason": row.reason,
    }


def normalize_monitoring_alert_history(row: MonitoringAlertModel) -> dict:
    """monitoring_alerts row -> one monitoring alert that fired (TD9 item 3).

    The six fields ``MonitoringService._record_alert`` stores. The stamp ships as ``ts``
    and carries ``at``, when the rule fired, as ``ledger_gate_decisions`` ships its own.
    ``id`` is the table's sequence, given at the flush, so a live frame couldn't carry it.
    """
    return {
        "ts": _iso(row.at),
        "instrument": row.instrument,
        "severity": row.severity,
        "rule": row.rule,
        "value": _f(row.value),
        "message": row.message,
    }


def normalize_market_brief_summary(row: MarketBriefModel) -> dict:
```

#### G.3 EDIT `src/booksmart/websocket/history_api.py`

```find
        normalize_gate_decision_history,
        keying="optional",
        product_stamped=True,
    ),
}
```

```replace
        normalize_gate_decision_history,
        keying="optional",
        product_stamped=True,
    ),
    # P6 alert domain (TD9 item 3): the monitoring service's stored alerts, a core.models
    # table, so the ``pg`` store. Cursor ``at``; the writer stamps the product root, so
    # ``product`` keying matches it exactly, as ``market_briefs`` does.
    "monitoring_alerts": _DomainSpec(
        MonitoringAlertModel,
        "at",
        "pg",
        normalize_monitoring_alert_history,
        keying="product",
    ),
}
```

#### G.4 EDIT `frontend/packages/kit/src/types/history.ts`

```find
  'ledger_gate_decisions',
] as const;
```

```replace
  'ledger_gate_decisions',
  // P6 alert domain (public.monitoring_alerts; keyed on the product root). Its
  // stamp `at` ships as `ts`, like ledger_gate_decisions.
  'monitoring_alerts',
] as const;
```

#### G.5 EDIT `frontend/packages/kit/src/services/mock/fixtures/events.ts`

```find
/* -- NEWS_STATE (the news store's window) ---------------------------------- */
```

```replace
/* -- MONITORING_ALERT (TD9 item 3) ----------------------------------------- */

/**
 * The eight alert kinds the monitoring service sent in the measured hours, each with
 * its rule, severity and text as `monitoring/service.py` renders them: six threshold
 * rules with a reading from their measured range, the reconnect-rate WARNING, and the
 * INFO indicator reset, which carries no reading. SHARED by the `monitoring_alerts`
 * history domain and the live frame so the two never drift.
 */
interface AlertCase {
  rule: string;
  severity: 'CRITICAL' | 'WARNING' | 'INFO';
  draw: (rng: Rng) => { value: number | null; message: string };
}

/** A threshold rule's reading between `lo` and `hi`, quoted whole as its template quotes it. */
function reading(
  lo: number,
  hi: number,
  decimals: number,
  text: (quoted: string) => string,
): AlertCase['draw'] {
  return (rng) => {
    const value = roundTo(randFloat(rng, lo, hi), decimals);
    return { value, message: text(value.toFixed(0)) };
  };
}

export const ALERT_CASES: readonly AlertCase[] = [
  {
    rule: 'bridge.heartbeat_rtt_ms',
    severity: 'WARNING',
    draw: reading(5073, 21971, 1, (v) => `Bridge heartbeat RTT high: ${v}ms`),
  },
  {
    rule: 'bridge.feed_age_seconds.warning',
    severity: 'WARNING',
    draw: reading(68, 137, 1, (v) =>
      `Feed running ${v}s late and holding. Ticks still arrive; prices are going stale. Under the 180s critical line.`),
  },
  {
    rule: 'bridge.feed_age_seconds',
    severity: 'CRITICAL',
    draw: reading(187, 224, 1, (v) =>
      `FEED LAGGING: data is ${v}s behind the market. Ticks are still arriving, so the link is fine and the bridge cannot keep up. Check its CPU and the option-chain subscriptions.`),
  },
  {
    rule: 'event_loop.lag_ms',
    severity: 'WARNING',
    draw: reading(2554, 7379, 1, (v) => `Event-loop lag sustained: ${v}ms`),
  },
  {
    rule: 'recorder.write_errors',
    severity: 'CRITICAL',
    draw: reading(5, 5, 0, (v) =>
      `Recorder write failing: ${v} flush errors total. Rows are being produced and not stored. Check DB health and the recorder queue before the queue cap turns this into ingest loss.`),
  },
  {
    rule: 'recorder.ingest_loss_rows',
    severity: 'CRITICAL',
    draw: reading(2325, 2325, 0, (v) =>
      `INGEST LOSS: ${v} rows dropped before commit. data_coverage force-closed, so the gap is recorded rather than hidden. Backfill repairs minute bars only: a lost TRADE range is NOT repairable once live rows survive anywhere near it. Check DB health / recorder queue.`),
  },
  {
    rule: 'feed.reconnect_rate',
    severity: 'WARNING',
    draw: (rng) => ({
      value: 2,
      message: `Feed reconnecting repeatedly: 2 reconnects in 30 min (total ${randInt(rng, 2, 6)})`,
    }),
  },
  {
    rule: 'indicator.reset',
    severity: 'INFO',
    draw: (rng) => ({
      value: null,
      message: `Indicator state reset (${pick(rng, ['reconnect', 'roll', 'daily'] as const)})`,
    }),
  },
];

/** The five non-cursor wire fields of one stored alert: the product's root, then the case's. */
export function alertFields(product: ProductId, alert: AlertCase, rng: Rng): Record<string, unknown> {
  return {
    instrument: facts(product).root_symbol,
    severity: alert.severity,
    rule: alert.rule,
    ...alert.draw(rng),
  };
}

/* -- NEWS_STATE (the news store's window) ---------------------------------- */
```

#### G.6 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
import {
  EPISODE_SHAPES,
```

```replace
import {
  ALERT_CASES,
  alertFields,
  EPISODE_SHAPES,
```

#### G.7 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  ledger_gate_decisions: 'ts',
};
```

```replace
  ledger_gate_decisions: 'ts',
  // The alert's stamp `at`, shipped as `ts` like the ledger's.
  monitoring_alerts: 'ts',
};
```

#### G.8 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  'pattern_episodes',
  'ledger_gate_decisions',
]);
```

```replace
  'pattern_episodes',
  'ledger_gate_decisions',
  'monitoring_alerts',
]);
```

#### G.9 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
const LEDGER_STEP = 1_800;
```

```replace
const LEDGER_STEP = 1_800;

/** Each product sent 16 to 20 alerts in the ten measured hours, 38 to 48 a day, so the
 *  series steps 30 minutes and its 240 rows span five days. */
const ALERT_STEP = 1_800;
```

#### G.10 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  ledger_gate_decisions: LEDGER_STEP,
};
```

```replace
  ledger_gate_decisions: LEDGER_STEP,
  monitoring_alerts: ALERT_STEP,
};
```

#### G.11 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
    return { ts, ...ledgerFields(p, gate, rng, ts) };
  },
};
```

```replace
    return { ts, ...ledgerFields(p, gate, rng, ts) };
  },
  // One stored alert per cursor, cycling ALERT_CASES by cursor index, so any eight
  // consecutive rows show every alert kind and all three severities.
  monitoring_alerts: (p, rng, ts) => {
    const alert = ALERT_CASES[Math.round((HISTORY_ANCHOR_S - ts) / ALERT_STEP) % ALERT_CASES.length];
    return { ts, ...alertFields(p, alert, rng) };
  },
};
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U14-alerts-history.md G`
   - Expect eleven `OP` lines, in order: `OP G.1 EDIT src/booksmart/websocket/history_api.py`
     through `OP G.3 EDIT src/booksmart/websocket/history_api.py`, then `OP G.4 EDIT
     frontend/packages/kit/src/types/history.ts`, `OP G.5 EDIT
     frontend/packages/kit/src/services/mock/fixtures/events.ts`, then `OP G.6 EDIT
     frontend/packages/kit/src/services/mock/history.ts` through `OP G.11 EDIT
     frontend/packages/kit/src/services/mock/history.ts`. Then `APPLY G ok ops=11 files-written=4
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_history_monitoring_alerts.py tests/websocket/test_frontend_contract.py --tb=line`
   - Expect no `FAILED` line, then `72 passed, 2 warnings in <t>s` and `CHECK pytest exit=0`.
     Measured at 6,395 ms.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect `Test Files  1 passed (1)` and `Tests  75 passed (75)`, then `CHECK vitest exit=0`.
     Measured at 4,473 ms. The one test more than at R is the mock's row-key check for the new
     domain.
4. `node tasks/tower-plan/check.mjs ruff src/booksmart/websocket/history_api.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
5. `node tasks/tower-plan/check.mjs eslint packages/kit/src/types/history.ts packages/kit/src/services/mock/fixtures/events.ts packages/kit/src/services/mock/history.ts`
   - Expect nothing but `CHECK eslint exit=0`.
6. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U14-alerts-history.md G`
   - Expect: `STAGED M	frontend/packages/kit/src/services/mock/fixtures/events.ts`, `STAGED M
     frontend/packages/kit/src/services/mock/history.ts`, `STAGED M
     frontend/packages/kit/src/types/history.ts` and `STAGED M
     src/booksmart/websocket/history_api.py`; the commit hook's `All checks passed!`; git's own
     `[<branch> <sha>] feat(history): ...` summary with `4 files changed, 138 insertions(+)`; then
     `COMMIT G ok sha=<sha> files=4`.

#### G COMMIT

```message
feat(history): serve the stored monitoring alerts

The monitoring_alerts domain reads public.monitoring_alerts through
the pg store, pages on the stamp at, ships it as ts, and matches the
product root exactly, since the writer stamps the root: the process's
own product by default, another product's when a request names it. It
sends the six fields the writer stores. The kit names the domain, and
its mock builds the rows from a shared alertFields that cycles the
eight alert kinds the service sent in the measured hours.

Step G of U14 in tasks/tower-plan.md.
```

---

## Orchestrator gates

These are the orchestrator's, not the implementer's. `<path>` is U14's worktree, `<base>` the sha it
was cut from (U13's last commit on `tower/integration`), and `<R>` and `<G>` the unit's two commits.
Times are the dry run's on scratch (`tasks/tower-plan.md`, W147 and W148). Each gate ran 1.7 to 9.5
times as long as U11's same gate (knip 35,070 ms against 3,672), so a time here is a record of one
slow run, not a limit.

**Before dispatch:**

1. U14 has no gate of its own (unit map). It chains on U13, so `tower/integration` holds U13's three
   commits: `git log --oneline -3 tower/integration` prints `<G> feat(monitoring): store each
   monitoring alert that fires`, `<R> test(monitoring): pin one stored row per monitoring alert`
   and `<P> refactor(monitoring): thread alert details through to the send`, in that order.
2. **The protocol's steps 1 and 2, the warm-up included, in its uncapped form (PD102).** U12 and
   U13 skipped both because they ran no frontend command; U14 runs vitest and eslint, so it can't.
   On scratch a first attempt went in with no warm-up, and its vitest and eslint checks printed
   `TIMEOUT` at about 25.5 s. In the replay's fresh worktree the capped warm-up timed out on both
   passes (four `TIMEOUT` lines at 25,465 to 25,493 ms), which the old step 2 reads as a stop; one
   uncapped run of each then took 21,991 and 3,926 ms, and the capped pair passed at once (4,255
   and 2,497 ms), after which every command of the brief ran under 10 s. Python needs no warm-up:
   in the replay, with 0 `__pycache__` under `src` and `tests`, R's pytest printed the five
   failures in 9,362 ms.
3. The protocol's step 3, the dispatch.

**After the report** (protocol step 4 first):

4. `git -C <path> log --oneline <base>..HEAD` prints two lines: `<G> feat(history): serve the
   stored monitoring alerts` and `<R> test(history): pin the monitoring alerts domain`.
5. **R holds the tests and the contract, G the code and the mock.** `git -C <path> show
   --name-only --format= <R>` prints exactly `frontend/contract/ws_contract.json`,
   `tests/websocket/test_frontend_contract.py` and
   `tests/websocket/test_history_monitoring_alerts.py`; the same for `<G>` prints exactly
   `frontend/packages/kit/src/services/mock/fixtures/events.ts`,
   `frontend/packages/kit/src/services/mock/history.ts`,
   `frontend/packages/kit/src/types/history.ts` and `src/booksmart/websocket/history_api.py`.
6. **Seven paths change, and none is Markdown.** These print `7`, then nothing, then one path (the
   control, which shows the pathspec reads the range):
   ```powershell
   @(git -C <path> diff --name-only <base>..HEAD).Count
   git -C <path> diff --name-only <base>..HEAD -- '*.md'
   git -C <path> diff --name-only <base>..HEAD -- '*.json'
   ```
   The third prints `frontend/contract/ws_contract.json`. So there is no Vale comparison for this
   unit (PD101).
7. **R was red for the stated reason**: the report's output for Run step R, command 2, shows the
   five `FAILED` lines and `5 failed, 67 passed` with the messages that command names, and command 3
   shows `Tests  1 failed | 73 passed (74)` with the `history domains equal the contract history
   keys` title. A different count or message goes back to the planner.
8. **G added lines only.** `git -C <path> diff --numstat <R> <G>` prints `91 0`, `16 0`, `3 0`
   and `28 0` against `fixtures/events.ts`, `history.ts`, `types/history.ts` and
   `history_api.py`. A nonzero second column means an existing line moved, and every existing mock
   row could with it (PR149); that goes back to the planner.
9. From `<path>`: `PYTHONPATH=src python -m pytest tests -q` ends `8457 passed, 2 skipped, 26
   deselected` (586,004 ms on the loaded host; U13's run was 8453, and U14 adds the new file's three
   tests and the contract guard's `monitoring_alerts` case), and `python -m ruff check --no-cache
   src scripts tests` prints `All checks passed!` (450 ms). The count is scratch's. On
   `tower/integration` it is the plan's protocol step 5 (PD123): no `failed` or `error`, and
   `passed` the last recorded run's plus 4.
10. From `<path>/frontend`: `node node_modules/typescript/bin/tsc -b` exits 0 (43,797 ms).
11. **The title report.** `node node_modules/vitest/vitest.mjs run --project terminal --project kit
    --reporter=json --outputFile=<absolute path>\titles-u14-tk.json` exits 0 (174,833 ms). Then,
    from `<path>`, `node tasks/tower-plan/titles.mjs <absolute path>\titles-u11-tk.json <absolute
    path>\titles-u14-tk.json`, where the first file is the report U11's gate 13 wrote (U12 and U13
    changed no frontend file and ran no frontend gate, PR259), **exits 1** (it does on any
    difference) and prints exactly two lines (201 ms):
    ```text
    ADDED every mock history domain matches the contract row keys (exact) monitoring_alerts
    TITLES before=2484 after=2485 missing=0 added=1 duplicates-before=0 duplicates-after=0 not-passed-before=0 not-passed-after=0 DIFFERENT
    ```
12. `node node_modules/vitest/vitest.mjs run --project tower` prints `Test Files  24 passed (24)`
    and `Tests  230 passed (230)` (45,241 ms).
13. `node node_modules/eslint/bin/eslint.js .` exits 1 with `8 problems (8 errors, 0 warnings)`,
    its output equal line for line to U11's gate 15 (56,315 ms): `Compare-Object (Get-Content
    <U11's file>) (Get-Content <this file>)` prints nothing.
14. `node scripts/run-knip.mjs` exits 1 with W20's sets, its output equal line for line to U11's
    gate 16 (35,070 ms): the same `Compare-Object` prints nothing. U14 touches no file knip lists.
15. `node scripts/headless-tower.mjs`: last line `TOWER HEADLESS passed=85 failed=0
    console-errors=0`, exit 0 (38,714 ms). Tower loads the kit's mock `fixtures/events.ts`, which G
    changed, so this is the check that every Tower page still draws on it.

**At batch 2's deploy** (U12's gates 14 and 15 first: the table must exist before the domain can
read it):

16. After `scripts/deploy.ps1` has recreated the products, from the main tree in PowerShell:
    ```powershell
    docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.websocket.history_api import DOMAINS as d; s = d['monitoring_alerts']; print(s.ts_attr, s.store, s.keying, s.product_stamped)"
    ```
    prints `at pg product False`. Before the deploy the same import ends `KeyError:
    'monitoring_alerts'`, so the printed line is the new image's. Both ends were measured without
    touching a running container: the import against the image built at 2026-09-25T16:34:55Z, in a
    throwaway `docker run --rm --entrypoint python booksmart-booksmart -c "..."`, ended with the
    `KeyError` in 3,886 ms, and the same import on scratch at U14's G printed `at pg product False`.
17. Batch 2's `Dnnn` row for P6 (protocol, batch end) names U14's change: `get_history` serves a
    `monitoring_alerts` domain, the monitoring alerts each product stored with their six fields,
    stamped by when the rule fired, the process's own product by default and another product's on
    request.
