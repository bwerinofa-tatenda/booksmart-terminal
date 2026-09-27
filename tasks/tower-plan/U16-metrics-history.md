# U16: P6, the `system_metrics` history domain (two commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U16-metrics-history.md`.

**What and why.** The monitoring service stores every gauge it watches in `public.system_metrics`,
one row per gauge per collection cycle, every 30 s, and all the gauges of one cycle share that
cycle's stamp. Tower's MONITOR page will draw one gauge over time, so this unit makes the table a
history domain that serves ONE series a page: `get_history` with `domain: "system_metrics"` needs
`params.component` and `params.metric_name` (for example `bridge` and `heartbeat_rtt_ms`), refuses
a request that lacks either, and returns that series' readings, oldest first. The column `time` is
the cursor and ships under the name `ts`. The writer stamps its product's root (`GC`), so with no
`instrument` in the request the page is the process's own product, and with one it is the product
named. It makes two commits:

1. **R (red):** the contract lists the domain; the Python contract test gets a fixture row; a new
   test file pins the store, the two required parameters, one series with the cut on `time`, and
   the product keying. Python tests and one frontend contract test fail.
2. **G (green):** the normalizer, the domain entry, the parameter check and the filter in
   `history_api.py`; the kit names the domain; the kit's mock builds nine series.

Every change is given below as exact text. Change no other line of these files, and change no other
file: `frontend/contract/ws_contract.json`, `tests/websocket/test_frontend_contract.py`,
`tests/websocket/test_history_system_metrics.py` (new), `src/booksmart/websocket/history_api.py`,
`frontend/packages/kit/src/types/history.ts`, `frontend/packages/kit/src/services/mock/history.ts`.

---

## Step R (red): the contract and the tests expect the domain

#### R.1 EDIT `frontend/contract/ws_contract.json`

```find
    "monitoring_alerts": ["ts", "instrument", "severity", "rule", "value", "message"]
```

```replace
    "monitoring_alerts": ["ts", "instrument", "severity", "rule", "value", "message"],
    "system_metrics": ["ts", "instrument", "component", "metric_name", "value"]
```

#### R.2 EDIT `tests/websocket/test_frontend_contract.py`

```find
    SweepEventModel,
    TradeModel,
```

```replace
    SweepEventModel,
    SystemMetricModel,
    TradeModel,
```

#### R.3 EDIT `tests/websocket/test_frontend_contract.py`

```find
            value=187.3, message="FEED LAGGING: data is 187s behind the market.",
        ),
    }


def test_every_contract_history_domain_is_registered() -> None:
```

```replace
            value=187.3, message="FEED LAGGING: data is 187s behind the market.",
        ),
        "system_metrics": SystemMetricModel(
            time=TS, component="bridge", metric_name="heartbeat_rtt_ms", instrument="GC",
            value=238.5, labels={},
        ),
    }


def test_every_contract_history_domain_is_registered() -> None:
```

#### R.4 CREATE `tests/websocket/test_history_system_metrics.py`

```file
"""P6: the ``system_metrics`` history domain (TD9 item 3).

The monitoring service stores every gauge once a collection cycle, all at the cycle's
one stamp (``core.models.SystemMetricModel``). The domain serves one series a page:
``params.component`` and ``params.metric_name`` are both required, and the rows are that
pair's readings, oldest first, with ``labels`` left off the wire.

The stamp ships as ``ts`` and carries ``time``, which is also the cursor. Keying is
``product``: the writer stamps its product's root (``GC``), so the default page is the
process's own product and an explicit root reads another product's gauges.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import (
    UserSettingModel,  # noqa: F401 — ensure model registered for create_all
)
from booksmart.core.models import SystemMetricModel
from booksmart.websocket.history_api import DOMAINS, BadRequestError, HistoryApi

BASE = datetime(2026, 9, 25, 14, 0, 0, tzinfo=timezone.utc)
BEFORE = int((BASE + timedelta(hours=1)).timestamp())
SERIES = {"component": "bridge", "metric_name": "connected"}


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


def _metric(time, value, **overrides) -> SystemMetricModel:
    return SystemMetricModel(
        **{"instrument": "GC", **SERIES, "time": time, "value": value, **overrides}
    )


def _stamp(row) -> datetime:
    return datetime.fromisoformat(row["ts"]).replace(tzinfo=timezone.utc)


def test_domain_reads_the_pg_store() -> None:
    # The fixture gives both factories one engine, so no page can tell the stores apart.
    # The table is in ``public``, which in production only the pg factory reaches.
    assert "system_metrics" in DOMAINS, "system_metrics is not a history domain"
    assert DOMAINS["system_metrics"].store == "pg"


@pytest.mark.parametrize(
    ("params", "code"),
    [
        ({}, "component_required"),
        ({"metric_name": "heartbeat_rtt_ms"}, "component_required"),
        ({"component": "bridge"}, "metric_name_required"),
        ({"component": "", "metric_name": "heartbeat_rtt_ms"}, "component_required"),
    ],
)
async def test_a_request_without_both_series_params_is_refused(params, code) -> None:
    # No store: the refusal comes before any read.
    api = HistoryApi()
    with pytest.raises(BadRequestError, match=f"^{code}$"):
        await api.get_history({"domain": "system_metrics", "before": BEFORE, "params": params})


async def test_one_series_oldest_first_and_the_cut_on_time(store) -> None:
    bd, api = store
    await _add(
        bd,
        _metric(BASE + timedelta(seconds=30), 0.0),
        _metric(BASE, 1.0),
        _metric(BASE + timedelta(hours=2), 1.0),
        _metric(BASE, 0.0, component="feed"),
        _metric(BASE, 238.5, metric_name="heartbeat_rtt_ms"),
    )
    out = await api.get_history(
        {"domain": "system_metrics", "before": BEFORE, "instrument": "GC", "params": SERIES}
    )
    rows = out["rows"]
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["system_metrics"])
    assert [set(row) for row in rows] == [fields, fields]
    assert [_stamp(row) for row in rows] == [BASE, BASE + timedelta(seconds=30)]
    assert [(row["component"], row["metric_name"], row["value"]) for row in rows] == [
        ("bridge", "connected", 1.0),
        ("bridge", "connected", 0.0),
    ]


async def test_own_root_by_default_and_an_explicit_root_reads_another(store, monkeypatch) -> None:
    """With no explicit instrument the page is the process's own product, matched exactly;
    an explicit root reads another product's gauges from the shared table."""
    bd, api = store
    await _add(
        bd,
        _metric(BASE, 1.0),
        _metric(BASE + timedelta(seconds=30), 1.0, instrument="ES"),
        _metric(BASE + timedelta(seconds=60), 1.0, instrument="NQ"),
    )
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))
    default = await api.get_history(
        {"domain": "system_metrics", "before": BEFORE, "params": SERIES}
    )
    assert default["instrument"] == "GC"
    assert [row["instrument"] for row in default["rows"]] == ["GC"]
    explicit = await api.get_history(
        {"domain": "system_metrics", "before": BEFORE, "instrument": "ES", "params": SERIES}
    )
    assert explicit["instrument"] == "ES"
    assert [row["instrument"] for row in explicit["rows"]] == ["ES"]
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U16-metrics-history.md R`
   - Expect: `OP R.1 EDIT frontend/contract/ws_contract.json`, `OP R.2 EDIT
     tests/websocket/test_frontend_contract.py`, `OP R.3 EDIT
     tests/websocket/test_frontend_contract.py`, `OP R.4 CREATE
     tests/websocket/test_history_system_metrics.py`, then `APPLY R ok ops=4
     files-written=3 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_history_system_metrics.py tests/websocket/test_frontend_contract.py --tb=line`
   - This is the red run. Expect exactly nine `FAILED` lines:
     - `FAILED tests/websocket/test_history_system_metrics.py::test_domain_reads_the_pg_store`
     - `FAILED tests/websocket/test_history_system_metrics.py::test_a_request_without_both_series_params_is_refused[params0-component_required]`
     - `FAILED tests/websocket/test_history_system_metrics.py::test_a_request_without_both_series_params_is_refused[params1-component_required]`
     - `FAILED tests/websocket/test_history_system_metrics.py::test_a_request_without_both_series_params_is_refused[params2-metric_name_required]`
     - `FAILED tests/websocket/test_history_system_metrics.py::test_a_request_without_both_series_params_is_refused[params3-component_required]`
     - `FAILED tests/websocket/test_history_system_metrics.py::test_one_series_oldest_first_and_the_cut_on_time`
     - `FAILED tests/websocket/test_history_system_metrics.py::test_own_root_by_default_and_an_explicit_root_reads_another`
     - `FAILED tests/websocket/test_frontend_contract.py::test_every_contract_history_domain_is_registered`
     - `FAILED tests/websocket/test_frontend_contract.py::test_every_history_normalizer_emits_contract_fields[system_metrics]`

     Then `9 failed, 69 passed, 2 warnings in <t>s` and `CHECK pytest exit=1`. Measured at 4,688
     ms. The messages, in the `E` lines above the summary, are the proof that R is red for the
     stated reason:
     - the first: `AssertionError: system_metrics is not a history domain`;
     - the next four, one block each: `booksmart.websocket.history_api.BadRequestError:
       unknown_domain`, then `During handling of the above exception, another exception
       occurred:`, then `AssertionError:` with the two lines `- unknown_domain` and `+
       component_required` (the third block `+ metric_name_required`): the request was refused,
       but as an unknown domain, not for the missing parameter;
     - the next two, one each: `booksmart.websocket.history_api.BadRequestError: unknown_domain`;
     - the eighth: `Extra items in the left set:` followed by `'system_metrics'` (the contract
       lists a domain the backend doesn't register);
     - the ninth: `KeyError: 'system_metrics'`.

     Any other failure, a different message, or an `error` is a STOP.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect one failed test, `× contract enumerations match ws_contract.json > history domains
     equal the contract history keys`, with `expected Set{ 'delta', 'session_cvd', …(30) } to
     deeply equal Set{ 'delta', 'session_cvd', …(31) }` and the diff line `-   "system_metrics",`
     (the kit doesn't name the domain yet), then `Tests  1 failed | 75 passed (76)` and `CHECK
     vitest exit=1`. Measured at 2,746 ms. Any other failure is a STOP.
4. `node tasks/tower-plan/check.mjs ruff tests/websocket/test_history_system_metrics.py tests/websocket/test_frontend_contract.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U16-metrics-history.md R`
   - Expect: `STAGED M	frontend/contract/ws_contract.json`, `STAGED M
     tests/websocket/test_frontend_contract.py` and `STAGED A
     tests/websocket/test_history_system_metrics.py`; the commit hook's `All checks passed!`;
     git's own `[<branch> <sha>] test(history): ...` summary with `3 files changed, 144
     insertions(+), 1 deletion(-)` and `create mode 100644
     tests/websocket/test_history_system_metrics.py`; then `COMMIT R ok sha=<sha> files=3`.

#### R COMMIT

```message
test(history): pin the system metrics domain

TD9 item 3 puts the monitoring service's stored gauges on the wire as
a history domain that serves one series a page. The contract lists
the five fields a reading carries, with the stamp time shipped as ts;
the Python contract test gets a fixture row; and a new test pins the
pg store, the refusal of a request that doesn't name both component
and metric_name, one series in order with the cut on time, and the
product keying. Red: no domain named system_metrics exists on either
side of the socket.

Step R of U16 in tasks/tower-plan.md.
```

---

## Step G (green): the domain, the kit's name for it, and the mock

#### G.1 EDIT `src/booksmart/websocket/history_api.py`

```find
    SweepEventModel,
    TradeModel,
```

```replace
    SweepEventModel,
    SystemMetricModel,
    TradeModel,
```

#### G.2 EDIT `src/booksmart/websocket/history_api.py`

```find
        "message": row.message,
    }


def normalize_market_brief_summary(row: MarketBriefModel) -> dict:
```

```replace
        "message": row.message,
    }


def normalize_system_metric_history(row: SystemMetricModel) -> dict:
    """system_metrics row -> one reading of one monitoring gauge (TD9 item 3).

    The stamp ships as ``ts`` and carries ``time``, the collection cycle's. ``labels``
    stays off the wire: two key families set it, and each repeats the key's table name.
    """
    return {
        "ts": _iso(row.time),
        "instrument": row.instrument,
        "component": row.component,
        "metric_name": row.metric_name,
        "value": _f(row.value),
    }


def normalize_market_brief_summary(row: MarketBriefModel) -> dict:
```

#### G.3 EDIT `src/booksmart/websocket/history_api.py`

```find
        normalize_monitoring_alert_history,
        keying="product",
    ),
}
```

```replace
        normalize_monitoring_alert_history,
        keying="product",
    ),
    # P6 metrics domain (TD9 item 3): the monitoring service's gauges, a core.models table,
    # so the ``pg`` store. Cursor ``time``; the writer stamps the product root, so
    # ``product`` keying matches it exactly. One series a page, see ``get_history``.
    "system_metrics": _DomainSpec(
        SystemMetricModel,
        "time",
        "pg",
        normalize_system_metric_history,
        keying="product",
    ),
}
```

#### G.4 EDIT `src/booksmart/websocket/history_api.py`

```find
            if _trades_min_volume(msg) is None:
                raise BadRequestError("min_volume_required")
```

```replace
            if _trades_min_volume(msg) is None:
                raise BadRequestError("min_volume_required")

        if domain_name == "system_metrics":
            # One series a page: every gauge of a cycle shares its stamp, so a page without
            # the pair would be whole cycles of every metric, and its limit would count none.
            params = msg.get("params") or {}
            if not params.get("component"):
                raise BadRequestError("component_required")
            if not params.get("metric_name"):
                raise BadRequestError("metric_name_required")
```

#### G.5 EDIT `src/booksmart/websocket/history_api.py`

```find
            filters.append(model.volume >= _trades_min_volume(msg))
            filters.append(model.source == "live")
```

```replace
            filters.append(model.volume >= _trades_min_volume(msg))
            filters.append(model.source == "live")
        if domain_name == "system_metrics":
            # get_history refused a request without both, so both are present here.
            filters.append(model.component == str(params["component"]))
            filters.append(model.metric_name == str(params["metric_name"]))
```

#### G.6 EDIT `frontend/packages/kit/src/types/history.ts`

```find
  // stamp `at` ships as `ts`, like ledger_gate_decisions.
  'monitoring_alerts',
] as const;
```

```replace
  // stamp `at` ships as `ts`, like ledger_gate_decisions.
  'monitoring_alerts',
  // P6 metrics domain (public.system_metrics; keyed on the product root). One series a
  // page, named by params.component and params.metric_name; its stamp `time` ships as `ts`.
  'system_metrics',
] as const;
```

#### G.7 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  // The alert's stamp `at`, shipped as `ts` like the ledger's.
  monitoring_alerts: 'ts',
};
```

```replace
  // The alert's stamp `at`, shipped as `ts` like the ledger's.
  monitoring_alerts: 'ts',
  // The collection cycle's stamp `time`, shipped as `ts` like the alert's.
  system_metrics: 'ts',
};
```

#### G.8 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  'ledger_gate_decisions',
  'monitoring_alerts',
]);
```

```replace
  'ledger_gate_decisions',
  'monitoring_alerts',
  'system_metrics',
]);
```

#### G.9 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
const ALERT_STEP = 1_800;
```

```replace
const ALERT_STEP = 1_800;

/** The monitoring service stores every gauge once a cycle, a cycle every 30 s, all at the
 *  cycle's one stamp, so the series steps 30 s and its 240 cursors span two hours. */
const METRIC_STEP = 30;

/** Nine of the service's gauges, each drawn between `lo` and `hi`: on its rule's healthy
 *  side, except memory and pgdata headroom, which cross their WARNING lines (1,500 MB and
 *  21 days in `monitoring/service.py`) so a page drawn on the mock shows both states. */
const MOCK_METRICS: readonly { component: string; metric_name: string; lo: number; hi: number }[] = [
  { component: 'bridge', metric_name: 'connected', lo: 1, hi: 1 },
  { component: 'bridge', metric_name: 'heartbeat_rtt_ms', lo: 25, hi: 320 },
  { component: 'bridge', metric_name: 'feed_age_seconds', lo: 0.2, hi: 4 },
  { component: 'db', metric_name: 'pgdata_days_to_full', lo: 18, hi: 40 },
  { component: 'db', metric_name: 'tape_dark_against_peers', lo: 0, hi: 0 },
  { component: 'options', metric_name: 'connected', lo: 1, hi: 1 },
  { component: 'recorder', metric_name: 'ingest_loss_rows', lo: 0, hi: 0 },
  { component: 'event_loop', metric_name: 'lag_ms', lo: 5, hi: 60 },
  { component: 'process', metric_name: 'memory_mb', lo: 1050, hi: 1650 },
];
```

#### G.10 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
// cursor) — the real table writes one row PER specialist PER cycle.
type RowBuilder = (
```

```replace
// cursor) — the real table writes one row PER specialist PER cycle. `system_metrics`
// is the other exception: it returns every gauge a collection cycle stores.
type RowBuilder = (
```

#### G.11 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  monitoring_alerts: ALERT_STEP,
};
```

```replace
  monitoring_alerts: ALERT_STEP,
  system_metrics: METRIC_STEP,
};
```

#### G.12 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
    return { ts, ...alertFields(p, alert, rng) };
  },
};
```

```replace
    return { ts, ...alertFields(p, alert, rng) };
  },
  // Every gauge of a cycle at the cycle's one cursor, stamped with the product's root,
  // as the service stores them.
  system_metrics: (p, rng, ts) =>
    MOCK_METRICS.map((metric) => ({
      ts,
      instrument: MOCK_PRODUCT_FACTS[p].root_symbol,
      component: metric.component,
      metric_name: metric.metric_name,
      value: roundTo(randFloat(rng, metric.lo, metric.hi), 1),
    })),
};
```

#### G.13 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
    const outcome = params.outcome;
    rows = rows.filter((r) => r.outcome === outcome);
  }
```

```replace
    const outcome = params.outcome;
    rows = rows.filter((r) => r.outcome === outcome);
  }
  // system_metrics serves one series when a request names both halves of it. The backend
  // refuses a request without them; the mock returns all nine, since the contract test
  // asks every domain with no params.
  if (domain === 'system_metrics' && typeof params.component === 'string' && typeof params.metric_name === 'string') {
    const component = params.component;
    const metricName = params.metric_name;
    rows = rows.filter((r) => r.component === component && r.metric_name === metricName);
  }
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U16-metrics-history.md G`
   - Expect thirteen `OP` lines, in order: `OP G.1 EDIT src/booksmart/websocket/history_api.py`
     through `OP G.5 EDIT src/booksmart/websocket/history_api.py`, then `OP G.6 EDIT
     frontend/packages/kit/src/types/history.ts`, then `OP G.7 EDIT
     frontend/packages/kit/src/services/mock/history.ts` through `OP G.13 EDIT
     frontend/packages/kit/src/services/mock/history.ts`. Then `APPLY G ok ops=13 files-written=3
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_history_system_metrics.py tests/websocket/test_frontend_contract.py --tb=line`
   - Expect no `FAILED` line, then `78 passed, 2 warnings in <t>s` and `CHECK pytest exit=0`.
     Measured at 3,528 ms.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect `Test Files  1 passed (1)` and `Tests  77 passed (77)`, then `CHECK vitest exit=0`.
     Measured at 2,842 ms. The one test more than at R is the mock's row-key check for the new
     domain.
4. `node tasks/tower-plan/check.mjs ruff src/booksmart/websocket/history_api.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
5. `node tasks/tower-plan/check.mjs eslint packages/kit/src/types/history.ts packages/kit/src/services/mock/history.ts`
   - Expect nothing but `CHECK eslint exit=0`.
6. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U16-metrics-history.md G`
   - Expect: `STAGED M	frontend/packages/kit/src/services/mock/history.ts`, `STAGED M
     frontend/packages/kit/src/types/history.ts` and `STAGED M
     src/booksmart/websocket/history_api.py`; the commit hook's `All checks passed!`; git's own
     `[<branch> <sha>] feat(history): ...` summary with `3 files changed, 85 insertions(+), 1
     deletion(-)`; then `COMMIT G ok sha=<sha> files=3`.

#### G COMMIT

```message
feat(history): serve one monitoring metric series

The system_metrics domain reads public.system_metrics through the pg
store, pages on the stamp time, ships it as ts, and matches the
product root exactly, since the writer stamps the root. A request
must name both params.component and params.metric_name, and gets
that one series: every gauge of a collection cycle shares its stamp,
so an unfiltered page would be whole cycles of every metric. labels
stays off the wire. The kit names the domain, and its mock builds
nine series, filtered to one when a request names both halves.

Step G of U16 in tasks/tower-plan.md.
```

---

## Orchestrator gates

These are the orchestrator's, not the implementer's. `<path>` is U16's worktree, `<base>` the sha it
was cut from (U15's last commit on `tower/integration`), and `<R>` and `<G>` the unit's two commits.
Times are the dry run's on scratch (`tasks/tower-plan.md`, W154 and W155); a time here is a record
of one run, not a limit.

**Before dispatch:**

1. U16 has no gate of its own (unit map). It chains on U15, so `tower/integration` holds U15's three
   commits: `git log --oneline -3 tower/integration` prints `<G> feat(ws): publish each monitoring
   alert to its own topic`, `<R> test(ws): pin the monitoring alert topic` and `<P>
   refactor(monitoring): build each fired alert as one object`, in that order.
2. **The protocol's steps 1 and 2, the warm-up included, in its uncapped form (PD102).** U16 runs
   vitest and eslint. On scratch the dry run followed an uncapped warm-up in the same tree (vitest
   `Tests  9 passed (9)` in 28,844 ms, eslint exit 0 with no output in 25,346 ms), and every
   command of the run then finished inside 5,000 ms. The replay from this text, in a fresh worktree
   with no `frontend/node_modules`, took `npm ci` 16,218 ms, the uncapped warm-up 32,831 ms (vitest,
   `Tests  9 passed (9)`) and 30,638 ms (eslint, exit 0), and the `check.mjs` confirmation 2,504 and
   1,602 ms (`CHECK vitest exit=0`, `CHECK eslint exit=0`); every command of the run then finished
   inside 5,600 ms (the longest, Run step R's pytest, 5,532 ms). Both warm-up passes are over the
   30,000 ms cap, which is why the warm-up is the orchestrator's.
3. The protocol's step 3, the dispatch.

**After the report** (protocol step 4 first):

4. `git -C <path> log --oneline <base>..HEAD` prints two lines: `<G> feat(history): serve one
   monitoring metric series` and `<R> test(history): pin the system metrics domain`.
5. **R holds the tests and the contract, G the code and the kit.** `git -C <path> show
   --name-only --format= <R>` prints exactly `frontend/contract/ws_contract.json`,
   `tests/websocket/test_frontend_contract.py` and
   `tests/websocket/test_history_system_metrics.py`; the same for `<G>` prints exactly
   `frontend/packages/kit/src/services/mock/history.ts`,
   `frontend/packages/kit/src/types/history.ts` and `src/booksmart/websocket/history_api.py`.
6. **Six paths change, and none is Markdown.** These print `6`, then nothing, then one path (the
   control, which shows the pathspec reads the range):
   ```powershell
   @(git -C <path> diff --name-only <base>..HEAD).Count
   git -C <path> diff --name-only <base>..HEAD -- '*.md'
   git -C <path> diff --name-only <base>..HEAD -- '*.json'
   ```
   The third prints `frontend/contract/ws_contract.json`. So there is no Vale comparison for this
   unit (PD124).
7. **R was red for the stated reason**: the report's output for Run step R, command 2, shows the
   nine `FAILED` lines and `9 failed, 69 passed` with the messages that command names, and command
   3 shows `Tests  1 failed | 75 passed (76)` with the `history domains equal the contract history
   keys` title. A different count or message goes back to the planner.
8. **G adds lines, and removes exactly one comment line.** `git -C <path> diff --numstat <R> <G>`
   prints `43 1`, `3 0` and `39 0` against `frontend/packages/kit/src/services/mock/history.ts`,
   `frontend/packages/kit/src/types/history.ts` and `src/booksmart/websocket/history_api.py`. The
   one removed line is G.10's: `git -C <path> diff -U0 <R> <G> --
   frontend/packages/kit/src/services/mock/history.ts` shows exactly one line starting with a
   single `-`, `-// cursor) — the real table writes one row PER specialist PER cycle.`, which G.10
   replaces with two comment lines. Each mock domain draws from its own seeded stream (PR149), so
   no other domain's rows move. Any other nonzero second column goes back to the planner.
9. From `<path>`: `PYTHONPATH=src python -m pytest tests -q` ends `8475 passed, 2 skipped, 26
   deselected, 242 warnings` (332,425 ms). `python -m ruff check --no-cache src scripts tests`
   prints `All checks passed!` (830 ms). The count is scratch's: U15's 8467 plus 8. On
   `tower/integration` it is the plan's protocol step 5 (PD123): no `failed` or `error`, and
   `passed` the last recorded run's plus 8 (the new file's seven items and the contract guard's
   `system_metrics` case).
10. From `<path>/frontend`: `node node_modules/typescript/bin/tsc -b` exits 0 (19,773 ms).
11. **The title report.** `node node_modules/vitest/vitest.mjs run --project terminal --project kit
    --reporter=json --outputFile=<absolute path>\titles-u16-tk.json` exits 0 (100,068 ms). Then,
    from `<path>`, `node tasks/tower-plan/titles.mjs <absolute path>\titles-u15-tk.json <absolute
    path>\titles-u16-tk.json`, where the first file is the report U15's gate 13 wrote, **exits 1**
    (it does on any difference) and prints exactly two lines (102 ms):
    ```text
    ADDED every mock history domain matches the contract row keys (exact) system_metrics
    TITLES before=2486 after=2487 missing=0 added=1 duplicates-before=0 duplicates-after=0 not-passed-before=0 not-passed-after=0 DIFFERENT
    ```
12. `node node_modules/vitest/vitest.mjs run --project tower` prints `Test Files  24 passed (24)`
    and `Tests  230 passed (230)` (20,308 ms).
13. `node node_modules/eslint/bin/eslint.js .` exits 1 with `8 problems (8 errors, 0 warnings)`,
    its output equal line for line to U15's gate 15 (26,669 ms): `Compare-Object (Get-Content
    <U15's file>) (Get-Content <this file>)` prints nothing.
14. `node scripts/run-knip.mjs` exits 1, its output equal line for line to U15's gate 16 (17,253
    ms): the same `Compare-Object` prints nothing. Knip lists no line of the two kit files G
    changes.
15. `node scripts/headless-tower.mjs`: last line `TOWER HEADLESS passed=85 failed=0
    console-errors=0`, exit 0 (25,553 ms). Tower draws on the kit's mock, whose `history.ts` G
    changed.

**At batch 2's deploy:**

16. After `scripts/deploy.ps1` has recreated the products, from the main tree in PowerShell:
    ```powershell
    docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.websocket.history_api import DOMAINS as d; s = d['system_metrics']; print(s.ts_attr, s.store, s.keying, s.product_stamped)"
    ```
    prints `time pg product False`. Before the deploy the same import ends `KeyError:
    'system_metrics'`, so the printed line is the new image's. The import, saved as a script and
    piped into `python -` with `PYTHONPATH=src`, printed `time pg product False` on scratch at U16's
    G (1,103 ms). The `KeyError` end follows from `main`: the image in service was built at
    2026-09-25T16:34:55Z, `main`'s `history_api.py` was last changed on 2026-09-01, and it names
    neither `system_metrics` nor `SystemMetricModel` (W154). The table itself exists since
    migration 0002, so this domain waits for no migration.
17. Batch 2's `Dnnn` row for P6 (protocol, batch end) names U16's change: `get_history` serves a
    `system_metrics` domain, one monitoring gauge's stored readings a page, named by
    `params.component` and `params.metric_name` (a request without both is refused with
    `component_required` or `metric_name_required`), stamped by collection cycle, the process's own
    product by default and another product's on request. No page reads it until U17.
