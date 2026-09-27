# U10: P4, the `ledger_gate_decisions` history domain (two commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U10-ledger-history.md`.

**What and why.** The emission gate writes one row to `public.ledger_gate_decisions` for every
evaluation, whatever it decided. Tower's CASE page will show that record, so this unit makes it a
history domain: `get_history` with `domain: "ledger_gate_decisions"` returns the fifteen fields the
ledger stores, oldest first. The decision's exchange stamp, the column `at`, is the cursor and
ships under the name `ts`. The page matches the process's own product root as a prefix (`GC%`),
because the ledger stamps the bare contract (`GCZ6`). It makes two commits:

1. **R (red):** the contract lists the domain; the Python contract test gets a fixture row; a new
   test file pins the store, the fields and values, the cursor and the prefix. Six Python tests and
   one frontend contract test fail.
2. **G (green):** the normalizer and the domain entry in `history_api.py`; the kit names the
   domain; the kit's mock builds its rows.

Every change is given below as exact text. Change no other line of these files, and change no other
file: `frontend/contract/ws_contract.json`, `tests/websocket/test_frontend_contract.py`,
`tests/websocket/test_history_ledger_gate_decisions.py` (new), `src/booksmart/websocket/history_api.py`,
`frontend/packages/kit/src/types/history.ts`, `frontend/packages/kit/src/services/mock/fixtures/events.ts`,
`frontend/packages/kit/src/services/mock/history.ts`.

---

## Step R (red): the contract and the tests expect the domain

#### R.1 EDIT `frontend/contract/ws_contract.json`

```find
    "pattern_episodes": ["ts", "instrument", "episode_type", "side", "level_price", "verdict", "opened_at", "duration_seconds", "session_bucket", "instant_regime", "confirmed_regime", "transitions"]
```

```replace
    "pattern_episodes": ["ts", "instrument", "episode_type", "side", "level_price", "verdict", "opened_at", "duration_seconds", "session_bucket", "instant_regime", "confirmed_regime", "transitions"],
    "ledger_gate_decisions": ["ts", "instrument", "side", "emit", "enabled", "conviction", "raw_conviction", "threshold", "conviction_met", "confirmation_is_new", "fresh_type", "fresh_age_s", "decay_half_life_s", "freshness_window_s", "reason"]
```

#### R.2 EDIT `tests/websocket/test_frontend_contract.py`

```find
    EpisodeLogModel,
    HedgingPressureModel,
```

```replace
    EpisodeLogModel,
    GateDecisionLogModel,
    HedgingPressureModel,
```

#### R.3 EDIT `tests/websocket/test_frontend_contract.py`

```find
            priors={"reclaim_window_minutes": 5},
        ),
    }


def test_every_contract_history_domain_is_registered() -> None:
```

```replace
            priors={"reclaim_window_minutes": 5},
        ),
        "ledger_gate_decisions": GateDecisionLogModel(
            at=TS, instrument="GCZ6", side="LONG", emit=True, enabled=True,
            conviction=0.52, raw_conviction=0.52, threshold=0.36, conviction_met=True,
            confirmation_is_new=True, fresh_type="LOADING_AGGRESSIVE", fresh_age_s=120.0,
            decay_half_life_s=3600.0, freshness_window_s=900.0,
            reason="conviction 0.52 confirmed by LOADING_AGGRESSIVE",
        ),
    }


def test_every_contract_history_domain_is_registered() -> None:
```

#### R.4 CREATE `tests/websocket/test_history_ledger_gate_decisions.py`

```file
"""P4: the ``ledger_gate_decisions`` history domain (TD9 item 2).

One row per emission-gate evaluation, whatever it decided
(``core.models.GateDecisionLogModel``). The domain sends the fifteen fields
``gate_decision_to_row_dict`` stores and nothing else, so Tower reads the ledger's
own verdict and never recomputes it (F39 of tasks/tower-design-2026-09-11.md).

The stamp ships as ``ts`` and carries ``at``, the exchange time of the decision,
which is also the cursor; ``created_at`` is the writer's flush time. Keying is
``optional`` with ``product_stamped``: the ledger stamps the bare contract
(``GCZ6``), so the default page matches the process's own root as a prefix.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import (
    UserSettingModel,  # noqa: F401 — ensure model registered for create_all
)
from booksmart.core.models import GateDecisionLogModel
from booksmart.websocket.history_api import DOMAINS, HistoryApi

BASE = datetime(2026, 9, 25, 14, 0, 0, tzinfo=timezone.utc)
BEFORE = int((BASE + timedelta(hours=1)).timestamp())

# An emitting decision: all three limbs of ``emit`` passed.
_EMITTED = {
    "instrument": "GCZ6",
    "side": "LONG",
    "emit": True,
    "enabled": True,
    "conviction": 0.52,
    "raw_conviction": 0.52,
    "threshold": 0.36,
    "conviction_met": True,
    "confirmation_is_new": True,
    "fresh_type": "LOADING_AGGRESSIVE",
    "fresh_age_s": 120.0,
    "decay_half_life_s": 3600.0,
    "freshness_window_s": 900.0,
    "reason": "conviction 0.52 confirmed by LOADING_AGGRESSIVE",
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


def _row(at, **overrides) -> GateDecisionLogModel:
    fields = {**_EMITTED, "at": at, "created_at": at + timedelta(seconds=30), **overrides}
    return GateDecisionLogModel(**fields)


def _stamp(row) -> datetime:
    return datetime.fromisoformat(row["ts"]).replace(tzinfo=timezone.utc)


def test_domain_reads_the_pg_store() -> None:
    # The fixture gives both factories one engine, so no page can tell the stores apart.
    # The table is in ``public``, which in production only the pg factory reaches.
    assert "ledger_gate_decisions" in DOMAINS, "ledger_gate_decisions is not a history domain"
    assert DOMAINS["ledger_gate_decisions"].store == "pg"


async def test_fields_values_and_ascending(store) -> None:
    bd, api = store
    refused = {
        "side": "SHORT",
        "emit": False,
        "conviction": 0.0,
        "raw_conviction": -0.04,
        "conviction_met": False,
        "confirmation_is_new": False,
        "fresh_type": None,
        "fresh_age_s": None,
        "reason": "conviction 0.00 below 0.36",
    }
    await _add(bd, _row(BASE + timedelta(minutes=15), **refused), _row(BASE))
    out = await api.get_history({"domain": "ledger_gate_decisions", "before": BEFORE})
    rows = out["rows"]
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["ledger_gate_decisions"])
    assert [set(row) for row in rows] == [fields, fields]
    assert [_stamp(row) for row in rows] == [BASE, BASE + timedelta(minutes=15)]
    assert {key: rows[0][key] for key in _EMITTED} == _EMITTED
    assert {key: rows[1][key] for key in refused} == refused


async def test_stamp_is_at_not_created_at_under_the_name_ts(store) -> None:
    """``at`` is when the gate decided and ``created_at`` when the writer flushed, later by
    the batch interval. The page is cut on ``at`` and stamps each row with it, as ``ts``."""
    bd, api = store
    await _add(bd, _row(BASE, created_at=BASE + timedelta(hours=2)))
    before = int((BASE + timedelta(minutes=1)).timestamp())
    out = await api.get_history({"domain": "ledger_gate_decisions", "before": before})
    assert [_stamp(row) for row in out["rows"]] == [BASE]


async def test_product_root_prefix_spans_a_roll_and_skips_siblings(store, monkeypatch) -> None:
    """With no explicit instrument the page matches the process's own root as a prefix:
    both of a root's contracts, and never a sibling product's."""
    bd, api = store
    await _add(
        bd,
        _row(BASE, instrument="GCZ6"),
        _row(BASE + timedelta(minutes=5), instrument="GCG7"),
        _row(BASE + timedelta(minutes=10), instrument="ESZ6"),
    )
    monkeypatch.setattr(HistoryApi, "_active_root", staticmethod(lambda: "GC"))
    default = await api.get_history({"domain": "ledger_gate_decisions", "before": BEFORE})
    assert [row["instrument"] for row in default["rows"]] == ["GCZ6", "GCG7"]
    explicit = await api.get_history(
        {"domain": "ledger_gate_decisions", "before": BEFORE, "instrument": "ES"}
    )
    assert [row["instrument"] for row in explicit["rows"]] == ["ESZ6"]
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U10-ledger-history.md R`
   - Expect: `OP R.1 EDIT frontend/contract/ws_contract.json`, `OP R.2 EDIT
     tests/websocket/test_frontend_contract.py`, `OP R.3 EDIT
     tests/websocket/test_frontend_contract.py`, `OP R.4 CREATE
     tests/websocket/test_history_ledger_gate_decisions.py`, then `APPLY R ok ops=4
     files-written=3 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_history_ledger_gate_decisions.py tests/websocket/test_frontend_contract.py --tb=line`
   - This is the red run. Expect exactly six `FAILED` lines:
     - `FAILED tests/websocket/test_history_ledger_gate_decisions.py::test_domain_reads_the_pg_store`
     - `FAILED tests/websocket/test_history_ledger_gate_decisions.py::test_fields_values_and_ascending`
     - `FAILED tests/websocket/test_history_ledger_gate_decisions.py::test_stamp_is_at_not_created_at_under_the_name_ts`
     - `FAILED tests/websocket/test_history_ledger_gate_decisions.py::test_product_root_prefix_spans_a_roll_and_skips_siblings`
     - `FAILED tests/websocket/test_frontend_contract.py::test_every_contract_history_domain_is_registered`
     - `FAILED tests/websocket/test_frontend_contract.py::test_every_history_normalizer_emits_contract_fields[ledger_gate_decisions]`

     Then `6 failed, 65 passed, 2 warnings in <t>s` and `CHECK pytest exit=1`. Measured at 3,240
     ms. The messages, in the `E` lines above the summary, are the proof that R is red for the
     stated reason:
     - the first: `AssertionError: ledger_gate_decisions is not a history domain`;
     - the next three, one each: `booksmart.websocket.history_api.BadRequestError: unknown_domain`;
     - the fifth: `Extra items in the left set:` followed by `'ledger_gate_decisions'` (the
       contract lists a domain the backend doesn't register);
     - the sixth: `KeyError: 'ledger_gate_decisions'`.

     Any other failure, a different message, or an `error` is a STOP.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect one failed test, `× contract enumerations match ws_contract.json > history domains
     equal the contract history keys`, with `expected Set{ 'delta', 'session_cvd', …(28) } to
     deeply equal Set{ 'delta', 'session_cvd', …(29) }` and the diff line `-   "ledger_gate_decisions",`
     (the kit doesn't name the domain yet), then `Tests  1 failed | 71 passed (72)` and `CHECK
     vitest exit=1`. Measured at 2,458 ms. Any other failure is a STOP.
4. `node tasks/tower-plan/check.mjs ruff tests/websocket/test_history_ledger_gate_decisions.py tests/websocket/test_frontend_contract.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U10-ledger-history.md R`
   - Expect: `STAGED M	frontend/contract/ws_contract.json`, `STAGED M
     tests/websocket/test_frontend_contract.py` and `STAGED A
     tests/websocket/test_history_ledger_gate_decisions.py`; the commit hook's `All checks passed!`;
     git's own `[<branch> <sha>] test(history): ...` summary with `3 files changed, 154
     insertions(+), 1 deletion(-)` and `create mode 100644
     tests/websocket/test_history_ledger_gate_decisions.py`; then `COMMIT R ok sha=<sha> files=3`.

#### R COMMIT

```message
test(history): pin the ledger gate decisions domain

TD9 item 2 puts the emission gate's shadow record on the wire as a
history domain. The contract lists the fifteen fields the ledger
stores, with the exchange stamp at shipped as ts; the Python contract
test gets a fixture row; and a new test pins the pg store, the fields
and their values, the cursor on at rather than created_at, and the
product-root prefix that spans a roll. Red: no domain named
ledger_gate_decisions exists on either side of the socket.

Step R of U10 in tasks/tower-plan.md.
```

---

## Step G (green): the domain, the kit's name for it, and the mock

#### G.1 EDIT `src/booksmart/websocket/history_api.py`

```find
    EpisodeLogModel,
    HedgingPressureModel,
```

```replace
    EpisodeLogModel,
    GateDecisionLogModel,
    HedgingPressureModel,
```

#### G.2 EDIT `src/booksmart/websocket/history_api.py`

```find
        "transitions": row.transitions,
    }


def normalize_market_brief_summary(row: MarketBriefModel) -> dict:
```

```replace
        "transitions": row.transitions,
    }


def normalize_gate_decision_history(row: GateDecisionLogModel) -> dict:
    """ledger_gate_decisions row -> one emission-gate decision (TD9 item 2).

    The fifteen fields ``gate_decision_to_row_dict`` stores, so Tower reads the ledger's
    own verdict and never recomputes it. The stamp ships as ``ts`` and carries ``at``, the
    exchange time of the decision: the kit's ``lib/historyRow.ts`` coerces ``ts`` from ISO
    whatever the cursor field, and so does the live frame's ``normalizeFrame``. ``id`` and
    ``created_at`` are the writer's, not the decision's.
    """
    return {
        "ts": _iso(row.at),
        "instrument": row.instrument,
        "side": row.side,
        "emit": row.emit,
        "enabled": row.enabled,
        "conviction": _f(row.conviction),
        "raw_conviction": _f(row.raw_conviction),
        "threshold": _f(row.threshold),
        "conviction_met": row.conviction_met,
        "confirmation_is_new": row.confirmation_is_new,
        "fresh_type": row.fresh_type,
        "fresh_age_s": _f(row.fresh_age_s),
        "decay_half_life_s": _f(row.decay_half_life_s),
        "freshness_window_s": _f(row.freshness_window_s),
        "reason": row.reason,
    }


def normalize_market_brief_summary(row: MarketBriefModel) -> dict:
```

#### G.3 EDIT `src/booksmart/websocket/history_api.py`

```find
        normalize_pattern_episode_history,
        keying="optional",
        product_stamped=True,
    ),
}
```

```replace
        normalize_pattern_episode_history,
        keying="optional",
        product_stamped=True,
    ),
    # P4 gate-decision domain (TD9 item 2): the emission gate's shadow ledger, a core.models
    # table, so the ``pg`` store. Cursor ``at`` (indexed); bare-contract stamp, as above.
    "ledger_gate_decisions": _DomainSpec(
        GateDecisionLogModel,
        "at",
        "pg",
        normalize_gate_decision_history,
        keying="optional",
        product_stamped=True,
    ),
}
```

#### G.4 EDIT `frontend/packages/kit/src/types/history.ts`

```find
  'pattern_episodes',
] as const;
```

```replace
  'pattern_episodes',
  // P4 gate-decision domain (public.ledger_gate_decisions; product-stamped). Its
  // stamp `at` ships as `ts`, like pattern_episodes.
  'ledger_gate_decisions',
] as const;
```

#### G.5 EDIT `frontend/packages/kit/src/services/mock/fixtures/events.ts`

```find
/* -- NEWS_STATE (the news store's window) ---------------------------------- */
```

```replace
/* -- LEDGER (TD9 item 2) --------------------------------------------------- */

/**
 * The three limbs of one emission-gate decision (`episodes/ledger.py`
 * `emission_check`), as the five combinations the ledger stores: refused on
 * conviction without and with a fresh episode, an emit, conviction met with nothing
 * fresh, and a confirmation that has already armed its side. `emit` and `reason` are
 * derived from the limbs, as the ledger derives them. SHARED by the
 * `ledger_gate_decisions` history domain and the live frame so the two never drift.
 */
interface LedgerCase {
  met: boolean;
  fresh: string | null;
  isNew: boolean;
}

export const LEDGER_CASES: readonly LedgerCase[] = [
  { met: false, fresh: null, isNew: false },
  { met: false, fresh: 'LOADING_AGGRESSIVE', isNew: true },
  { met: true, fresh: 'BREAK_ACCEPT', isNew: true },
  { met: true, fresh: null, isNew: false },
  { met: true, fresh: 'LOADING_AGGRESSIVE', isNew: false },
];

// The stored threshold per product; every stored row carries the same two priors.
const LEDGER_THRESHOLDS: Record<ProductId, number> = { gc: 0.36, es: 0.4, nq: 0.32 };
const DECAY_HALF_LIFE_S = 3600;
const FRESHNESS_WINDOW_S = 900;

/** `EmissionDecision.reason`, bar "emission disabled", which no stored row carries. */
function ledgerReason(
  gate: LedgerCase,
  side: string,
  conviction: number,
  threshold: number,
  freshAtS: number,
): string {
  if (!gate.met) return `conviction ${conviction.toFixed(2)} below ${threshold.toFixed(2)}`;
  if (gate.fresh === null) return `no confirming episode within ${FRESHNESS_WINDOW_S}s`;
  if (gate.isNew) return `conviction ${conviction.toFixed(2)} confirmed by ${gate.fresh}`;
  // The ledger quotes the confirmation's stamp in Python's isoformat.
  const freshAt = new Date(freshAtS * 1000).toISOString().replace('.000Z', '+00:00');
  return `${gate.fresh} at ${freshAt} has already armed ${side}`;
}

/** The 14 non-cursor wire fields of one gate decision taken at `atS` (epoch s). */
export function ledgerFields(
  product: ProductId,
  gate: LedgerCase,
  rng: Rng,
  atS: number,
): Record<string, unknown> {
  const threshold = LEDGER_THRESHOLDS[product];
  const side = pick(rng, ['LONG', 'SHORT'] as const);
  const [lo, hi] = gate.met ? [threshold, 0.88] : [0, threshold - 0.01];
  const conviction = roundTo(randFloat(rng, lo, hi), 2);
  const freshAgeS = gate.fresh === null ? null : randInt(rng, 0, 894);
  return {
    instrument: instrumentOf(product),
    side,
    emit: gate.met && gate.fresh !== null && gate.isNew,
    enabled: true,
    conviction,
    raw_conviction: conviction,
    threshold,
    conviction_met: gate.met,
    confirmation_is_new: gate.isNew,
    fresh_type: gate.fresh,
    fresh_age_s: freshAgeS,
    decay_half_life_s: DECAY_HALF_LIFE_S,
    freshness_window_s: FRESHNESS_WINDOW_S,
    reason: ledgerReason(gate, side, conviction, threshold, atS - (freshAgeS ?? 0)),
  };
}

/* -- NEWS_STATE (the news store's window) ---------------------------------- */
```

#### G.6 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  EPISODE_SHAPES,
  episodeFields,
  MARKER_STATES,
```

```replace
  EPISODE_SHAPES,
  episodeFields,
  LEDGER_CASES,
  ledgerFields,
  MARKER_STATES,
```

#### G.7 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  pattern_episodes: 'ts',
};
```

```replace
  pattern_episodes: 'ts',
  // The ledger's exchange stamp `at`, shipped as `ts` like pattern_episodes.
  ledger_gate_decisions: 'ts',
};
```

#### G.8 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  'regime_transitions',
  'pattern_episodes',
]);
```

```replace
  'regime_transitions',
  'pattern_episodes',
  'ledger_gate_decisions',
]);
```

#### G.9 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
const EPISODE_STEP = 900;
```

```replace
const EPISODE_STEP = 900;

/** GC's ledger stores about 45 gate decisions a day, one every 32 minutes, so the series
 *  steps 30 minutes and its 240 rows span five days. */
const LEDGER_STEP = 1_800;
```

#### G.10 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
  pattern_episodes: EPISODE_STEP,
};
```

```replace
  pattern_episodes: EPISODE_STEP,
  ledger_gate_decisions: LEDGER_STEP,
};
```

#### G.11 EDIT `frontend/packages/kit/src/services/mock/history.ts`

```find
    return { ts, ...episodeFields(p, shape, rng, ts) };
  },
};
```

```replace
    return { ts, ...episodeFields(p, shape, rng, ts) };
  },
  // One gate decision per cursor, cycling LEDGER_CASES by cursor index, so any five
  // consecutive rows show both refusals on conviction, an emit, nothing fresh, and a
  // confirmation already spent.
  ledger_gate_decisions: (p, rng, ts) => {
    const gate = LEDGER_CASES[Math.round((HISTORY_ANCHOR_S - ts) / LEDGER_STEP) % LEDGER_CASES.length];
    return { ts, ...ledgerFields(p, gate, rng, ts) };
  },
};
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U10-ledger-history.md G`
   - Expect eleven `OP` lines, in order: `OP G.1 EDIT src/booksmart/websocket/history_api.py`
     through `OP G.3 EDIT src/booksmart/websocket/history_api.py`, then `OP G.4 EDIT
     frontend/packages/kit/src/types/history.ts`, `OP G.5 EDIT
     frontend/packages/kit/src/services/mock/fixtures/events.ts`, then `OP G.6 EDIT
     frontend/packages/kit/src/services/mock/history.ts` through `OP G.11 EDIT
     frontend/packages/kit/src/services/mock/history.ts`. Then `APPLY G ok ops=11 files-written=4
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_history_ledger_gate_decisions.py tests/websocket/test_frontend_contract.py --tb=line`
   - Expect no `FAILED` line, then `71 passed, 2 warnings in <t>s` and `CHECK pytest exit=0`.
     Measured at 3,103 ms.
3. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect `Test Files  1 passed (1)` and `Tests  73 passed (73)`, then `CHECK vitest exit=0`.
     Measured at 2,711 ms. The one test more than at R is the mock's row-key check for the new
     domain.
4. `node tasks/tower-plan/check.mjs ruff src/booksmart/websocket/history_api.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
5. `node tasks/tower-plan/check.mjs eslint packages/kit/src/types/history.ts packages/kit/src/services/mock/fixtures/events.ts packages/kit/src/services/mock/history.ts`
   - Expect nothing but `CHECK eslint exit=0`.
6. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U10-ledger-history.md G`
   - Expect: `STAGED M	frontend/packages/kit/src/services/mock/fixtures/events.ts`, `STAGED M
     frontend/packages/kit/src/services/mock/history.ts`, `STAGED M
     frontend/packages/kit/src/types/history.ts` and `STAGED M
     src/booksmart/websocket/history_api.py`; the commit hook's `All checks passed!`; git's own
     `[<branch> <sha>] feat(history): ...` summary with `4 files changed, 134 insertions(+)`; then
     `COMMIT G ok sha=<sha> files=4`.

#### G COMMIT

```message
feat(history): serve the ledger gate decisions

The ledger_gate_decisions domain reads public.ledger_gate_decisions
through the pg store, pages on the indexed exchange stamp at, ships
it as ts, and matches the process's own root as a prefix, since the
ledger stamps the bare contract. It sends the fifteen fields the
ledger stores and nothing a reader would have to recompute. The kit
names the domain, and its mock builds the rows from a shared
ledgerFields that cycles the five stored combinations of the gate's
three limbs.

Step G of U10 in tasks/tower-plan.md.
```

---

## Orchestrator gates

These are the orchestrator's, not the implementer's. `<path>` is U10's worktree and `<base>` the
sha it was cut from (U09's last commit on `tower/integration`). Times are the dry run's on scratch
(`tasks/tower-plan.md`, W135 and W136).

**Before dispatch:**

1. U10 has no gate of its own (unit map). It chains on U09, so `tower/integration` holds U09's two
   commits: `git log --oneline -2 tower/integration` prints `<G> feat(history): send the mech
   directive hypotheses` and `<R> test(history): pin the mech directive hypothesis columns`, in
   that order.
2. The protocol's steps 1 and 2 (worktree, `npm ci`, the warm-up). Python needs no warm-up: R's
   two-file pytest took 3,707 ms in a fresh worktree with no bytecode under `src/` or `tests/`.
3. The protocol's step 3, the dispatch.

**After the report** (protocol step 4 first):

4. `git -C <path> log --oneline <base>..HEAD` prints two lines: `<G> feat(history): serve the
   ledger gate decisions` and `<R> test(history): pin the ledger gate decisions domain`.
5. **R holds the tests and the contract, G the code and the mock.** `git -C <path> show
   --name-only --format= <R>` prints exactly `frontend/contract/ws_contract.json`,
   `tests/websocket/test_frontend_contract.py` and
   `tests/websocket/test_history_ledger_gate_decisions.py`; the same for `<G>` prints exactly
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
   unit (PD68).
7. **R was red for the stated reason**: the report's output for Run step R, command 2, shows the
   six `FAILED` lines and `6 failed, 65 passed` with the messages that command names, and command 3
   shows `Tests  1 failed | 71 passed (72)` with the `history domains equal the contract history
   keys` title. A different count or message goes back to the planner.
8. **G added lines only.** `git -C <path> diff --numstat <R> <G>` prints `75 0`, `17 0`, `3 0`
   and `39 0` against `events.ts`, `history.ts`, `types/history.ts` and `history_api.py`. A
   nonzero second column means an existing line moved, and every existing mock row could with it
   (PR149); that goes back to the planner.
9. From `<path>`: `PYTHONPATH=src python -m pytest tests -q` ends `8429 passed, 2 skipped, 26
   deselected` (258,324 ms; U09's run was 8424, and U10 adds four tests and the contract guard's
   `ledger_gate_decisions` case), and `python -m ruff check --no-cache src scripts tests` prints
   `All checks passed!` (438 ms). The count is scratch's. On `tower/integration` it is the plan's
   protocol step 5 (PD123): no `failed` or `error`, and `passed` the last recorded run's plus 5.
10. From `<path>/frontend`: `node node_modules/typescript/bin/tsc -b` exits 0 (13,350 ms).
11. **The title report.** `node node_modules/vitest/vitest.mjs run --project terminal --project kit
    --reporter=json --outputFile=<absolute path>\titles-u10-tk.json` exits 0 (100,875 ms). Then,
    from `<path>`, `node tasks/tower-plan/titles.mjs <absolute path>\titles-u09-tk.json <absolute
    path>\titles-u10-tk.json`, where the first file is the report U09's gate 10 wrote, **exits 1**
    (it does on any difference) and prints exactly two lines (152 ms):
    ```text
    ADDED every mock history domain matches the contract row keys (exact) ledger_gate_decisions
    TITLES before=2482 after=2483 missing=0 added=1 duplicates-before=0 duplicates-after=0 not-passed-before=0 not-passed-after=0 DIFFERENT
    ```
    If U09's report is gone, compare with U08's instead: U09's was identical to it, so the two
    lines are the same.
12. `node node_modules/vitest/vitest.mjs run --project tower` prints `Test Files  24 passed (24)`
    and `Tests  230 passed (230)` (20,999 ms).
13. `node node_modules/eslint/bin/eslint.js .` exits 1 with `8 problems (8 errors, 0 warnings)`,
    its output equal line for line to U09's gate 12 (19,080 ms).
14. `node scripts/run-knip.mjs` exits 1 with W20's sets, its output equal line for line to U08's
    (4,066 ms).
15. `node scripts/headless-tower.mjs`: last line `TOWER HEADLESS passed=85 failed=0
    console-errors=0`, exit 0 (22,789 ms). Tower loads the kit's mock `fixtures/events.ts`, which G
    changed, so this is the check that every Tower page still draws on it.

**At batch 2's deploy:**

16. After `scripts/deploy.ps1` has recreated the products, from the main tree in PowerShell:
    ```powershell
    docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.websocket.history_api import DOMAINS as d; s = d['ledger_gate_decisions']; print(s.ts_attr, s.store, s.keying, s.product_stamped)"
    ```
    prints `at pg optional True`. Before the deploy the same import ends `KeyError:
    'ledger_gate_decisions'`, so the printed line is the new image's. Both ends were measured
    without touching a running container: the import against the image built at
    2026-09-25T16:34:55Z, in a throwaway `docker run --rm --entrypoint python booksmart-booksmart
    -c "..."`, printed the `KeyError` in 4,807 ms, and the same import on scratch at `f86a7f9`
    printed `at pg optional True`.
17. Batch 2's `Dnnn` row for P4 (protocol, batch end) names U10's change: `get_history` serves a
    `ledger_gate_decisions` domain, the emission gate's decisions with their fifteen stored
    fields, stamped by the decision's exchange time.
