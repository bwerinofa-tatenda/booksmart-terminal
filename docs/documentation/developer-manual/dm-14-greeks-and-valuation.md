# Section 14 — Greeks and Valuation

This section covers the options analytics stack: how BookSmart computes Black-Scholes greeks from raw market data, how those greeks feed into Gamma Exposure (GEX) calculations, and how everything lands in SQLite through the options repository. Three files own this domain entirely:

- `src/booksmart/options/greeks.py` — `GreeksCalculator`, the BS implementation
- `src/booksmart/options/repository.py` — `OptionsRepository`, persistence layer
- `src/booksmart/options/models.py` — SQLAlchemy ORM models for three tables

---

## 14.1 `greeks.py` — Black-Scholes Implementation for GC (Risk-Free Rate, Strike Range)

### Overview

`GreeksCalculator` is a self-contained, client-side Black-Scholes engine. Its existence is conditional: the module docstring is explicit that it is used *only* when `feed.provides_greeks() == False`, which is currently the case for `NatsOptionsFeed` (`provides_greeks()` returns `False`). Feeds that already supply greeks (e.g., a broker API that returns delta/gamma natively) bypass this class entirely.

The class exposes three public calculation methods — `calculate_iv`, `calculate_delta`, and `calculate_gamma` — plus a convenience method `enrich_quote` that does the full pipeline in one call and returns an immutable, updated `OptionQuote` via `dataclasses.replace`.

### Constructor Parameters

```python
GreeksCalculator(
    spot_price: float,
    risk_free_rate: float = 0.05,   # hardcoded default: 5%
    dividend_yield: float = 0.0,    # GC pays no dividend — correct for gold futures
    max_iterations: int = 100,
    tolerance: float = 1e-6,
)
```

The **5% risk-free rate default** is the most load-bearing assumption in the entire module. It is not fetched from a live source (e.g., Fed Funds rate, SOFR, or a T-bill yield). As of mid-2025, real rates are in a range where 5% is a reasonable approximation, but if rates move materially the caller must pass the correct value explicitly — there is no auto-refresh mechanism.

The **`dividend_yield` default of 0.0** reflects the GC (Gold Continuous futures) use case: futures have no cash dividend. If this calculator were ever reused for equity options, failing to set `dividend_yield` would produce incorrect delta values for dividend-paying stocks.

### The IV Solver: Newton-Raphson with Brenner-Subrahmanyam Seed

Implied volatility inversion is the core hard problem. `_solve_iv` implements Newton-Raphson iteration, starting from an initial guess produced by `_initial_iv_guess`, which uses the **Brenner-Subrahmanyam approximation**:

```
σ ≈ (price / spot_price) × √(2π) / √T
```

This formula assumes the option is near at-the-money. For deep ITM or deep OTM options the seed is poor, increasing iteration count and raising the probability of hitting the `max_iterations = 100` cap without convergence. When the solver fails to converge, `_solve_iv` returns `None`, and `enrich_quote` short-circuits — returning the quote unchanged with all greeks still `None`.

The vega floor at `1e-12` is a stability guard: if vega is effectively zero (very short-dated, extreme moneyness), the Newton step `diff / vega` would blow up. The solver detects this and returns `None` unless the BS price already matches the market price within `tolerance`. The sigma clamp `[0.0001, 10.0]` prevents the solver from wandering into negative or astronomically large volatility space between iterations.

### Delta and Gamma Implementation

Both are standard BS with dividend yield (`_delta`, `_gamma`). A few implementation details worth noting:

- **Delta at expiry boundary**: When `sigma <= 0` or `time_to_expiry <= 0`, `_delta` falls back to intrinsic delta — `1.0` for in-the-money calls, `0.0` for out-of-the-money calls, `-1.0`/`0.0` for puts. This is the correct limiting behavior.
- **Dividend discounting**: Both delta and gamma apply `math.exp(-dividend_yield * time_to_expiry)` to the continuous dividend discount. With `dividend_yield = 0.0` this collapses to `1.0` — no-op for GC.
- **Gamma sign**: Gamma is always positive for both calls and puts. This is correct and the code comment on `_gamma` confirms it.
- **`scipy.stats.norm`**: Both `norm.cdf` (for delta) and `norm.pdf` (for gamma) are imported from SciPy. This is a hard dependency on SciPy; pure-stdlib replacement is non-trivial.

### The `enrich_quote` Method

This is the primary external interface for the rest of the engine. It checks whether all three greeks are already populated (`delta`, `gamma`, `iv` all non-`None`) and returns the quote unchanged if so, avoiding redundant computation. The early-exit on `mid_price <= 0` is important — zero-bid quotes (common at chain edges) will not produce a valid IV and attempting to solve would generate misleading results.

`_time_to_expiry` converts the `expiration: datetime` on the quote to a fraction of a year using `365.25 * 24 * 3600` seconds. It floors at `0.0` and `enrich_quote` treats `<= 0` as non-computable, so expired but not-yet-removed contracts are silently skipped.

### Design Decision

Newton-Raphson was chosen over bisection search for speed. At 100+ strikes per chain fetch, bisection with its logarithmic convergence would be noticeably slower. N-R converges quadratically near the root, meaning most liquid, near-the-money options solve in 5–10 iterations. The Brenner-Subrahmanyam seed was chosen specifically because it performs well for ATM options — which are the most relevant for GEX analysis — even if it degrades at the extremes.

An alternative would have been using QuantLib or `py_vollib`, which provide production-hardened IV solvers. These were presumably rejected to avoid heavy C-extension dependencies on top of a codebase that already requires SciPy.

### Assumptions

- `spot_price` is set at instantiation and held fixed for the lifetime of the object. If the underlying moves significantly between when `GreeksCalculator` is constructed and when `enrich_quote` is called across a chain, all greeks are computed against a stale spot.
- The model is European-style Black-Scholes. GC options on futures are American-style. Early exercise premium is not modeled. This is a known approximation — for deep ITM options with significant time value, computed delta and IV will diverge from true American values.
- The model assumes log-normal returns (constant vol). It does not account for volatility smile or skew; IV is solved per-strike independently.

### Warnings & Constraints

- **Stale spot price**: `GreeksCalculator` is instantiated with a `spot_price` snapshot. If chain processing takes more than a few seconds during a fast market, early-chain strikes are computed against a different effective spot than late-chain strikes.
- **IV non-convergence at extremes**: Deep OTM options with tiny premiums (penny options) will frequently hit the 100-iteration cap and return `None`. These strikes will have no greeks and will contribute `0` gamma to GEX calculations — potentially understating true dealer exposure at the wings.
- **No vanna, vomma, charm**: Only delta, gamma, and IV are computed. There is no support for higher-order greeks, which limits advanced dealer hedging analysis.
- **`tolerance = 1e-6`** is tight. For very low-priced options (< $0.01), the tolerance may be too strict relative to the option price magnitude, forcing more iterations.

### Scalability

`GreeksCalculator` is purely in-memory and CPU-bound. At 10× data volume (e.g., 1,000+ strikes per chain), the bottleneck will be the per-strike IV solver loop. Each call to `_solve_iv` is O(iterations × cost-per-BS-eval). SciPy's `norm.cdf`/`norm.pdf` are vectorized at the C level but are being called one strike at a time here. Vectorizing the entire chain computation using NumPy arrays across all strikes simultaneously (passing `strike` as an array to `_d1`) would be the natural performance upgrade and would likely deliver a 5–10× speedup for large chains.

---

## 14.2 GEX (Gamma Exposure) Calculation — Dealer Hedging Pressure Derivation

### Overview

GEX (Gamma Exposure) is not computed in a standalone function — it is calculated inline within `OptionsRepository.insert_snapshot_with_strikes` and within the `insert_strike_data` call pathway. The formula applied is:

**For calls:**
```
gex_oi = gamma × open_interest × multiplier × spot_price × 0.01
gex_vol = gamma × volume     × multiplier × spot_price × 0.01
```

**For puts:**
```
gex_oi = -1 × gamma × open_interest × multiplier × spot_price × 0.01
gex_vol = -1 × gamma × volume       × multiplier × spot_price × 0.01
```

The sign convention — positive for calls, negative for puts — reflects the **dealer hedging assumption**: market makers are assumed to be net short options (they sold options to retail/institutional buyers). A short call position means the dealer is short gamma, so as spot rises they must buy the underlying to stay delta-neutral, and vice versa. Positive call GEX implies buying pressure on upward moves; negative put GEX implies selling pressure on downward moves. The `total_gex_oi` stored in `OptionsSnapshotModel` is the sum of these signed values across the full chain.

### The `0.01` Scaling Factor

The `0.01` term in the formula is the critical scaling constant that translates raw gamma (which is in "delta per dollar of spot move") into dollar GEX per contract. The breakdown:

```
GEX per strike = gamma × OI × multiplier × spot × 0.01
               = (Δ / $spot) × contracts × (oz/contract) × ($/oz) × 0.01
```

For GC (gold futures), `multiplier = 100` oz per contract. The `0.01` factor converts a 1-dollar spot move to a 1% move, giving GEX in units of dollar-delta per 1% move in the underlying. This is the conventional GEX unit used in equity options (where 100 shares/contract × 0.01 = 1). The codebase applies the same convention to gold futures, which is a deliberate analogy — not a mathematically exact equivalence — between equity option GEX and futures option GEX.

### Zero Gamma, Call Wall, and Put Wall

`OptionsSnapshotModel` stores `zero_gamma_strike`, `call_wall_strike`, and `put_wall_strike`. These are computed upstream (not in this module) and passed in via `snapshot_data`. The zero-gamma strike is the spot level where aggregate dealer GEX flips sign — below it, dealers are net short gamma (trend-amplifying); above it, net long gamma (mean-reverting). The call and put walls are the strikes with the highest absolute positive and negative GEX respectively.

### Top-5 GEX Computation

Inside `insert_snapshot_with_strikes`, the per-quote GEX list is built, sorted by `abs(gex)` descending, and the top 5 strikes are extracted and JSON-serialized into `top_5_gex` on the snapshot. This is computed **during the write transaction**, not at read time, which means it is a snapshot of the chain at the moment of insertion. If gamma or OI values change between chain fetches, the stored `top_5_gex` reflects only the state at write time — it is not recomputed on query.

### The `multiplier` Parameter

`insert_snapshot_with_strikes` accepts `multiplier: int = 100`. The default comment says "for gold" which is accurate (GC = 100 troy oz per contract). This parameter is the single hook for adapting GEX to other instruments. If the codebase ever adds equity options (where multiplier is also 100 but for shares, not ounces), the formula remains numerically identical but the economic interpretation differs. There is no instrument-type guard on this path.

### Design Decision

Embedding the GEX formula in the repository's write path (rather than in a dedicated analytics engine or a separate `gex.py` module) collapses two concerns: persistence and calculation. The advantage is that a single call to `insert_snapshot_with_strikes` does everything atomically. The disadvantage is that GEX cannot be recomputed from stored greeks without re-running through the repository write path — there is no `recompute_gex(snapshot_id)` method. If the GEX formula changes (e.g., a different sign convention or a delta-adjusted variant), you must either re-fetch the chain or write a migration.

An alternative design — computing GEX in the engine layer and passing the results as pre-computed values into the repository — would make the repository a pure persistence layer. That separation would also make unit testing easier: you'd test GEX logic without needing a database.

### Assumptions

- Dealers are net short options on every strike (standard market microstructure assumption, valid for liquid markets, questionable for illiquid expiries).
- `gamma` from `OptionQuote` is the per-dollar gamma (i.e., the BS gamma from `GreeksCalculator._gamma`). If a feed supplies gamma in a different unit (e.g., per-tick rather than per-dollar), the GEX formula will produce wrong results silently.
- `open_interest` and `volume` are integers on `OptionQuote`. Missing values (`None`) are handled with `or 0` fallbacks, meaning missing OI = 0 contribution to GEX.
- `spot_price` passed to `insert_snapshot_with_strikes` must match the `spot_price` used when greeks were computed. If they differ, GEX and stored greeks are internally inconsistent.

### Warnings & Constraints

- **GEX formula is inline and not unit-tested independently**: Because GEX is calculated inside repository methods, a formula bug is hard to catch without integration tests that write to a live database.
- **`vol_change_20m` and `oi_change_1d` are not computed in `insert_snapshot_with_strikes`**: These fields exist on `OptionsStrikeDataModel` but are left `None` in the primary write path. They appear to be computed externally and passed via `insert_strike_data`. If `insert_snapshot_with_strikes` is the sole write path being used, those change columns will always be null.
- **Top-5 is computed per-insert, not per-query**: A re-sort at query time would be more flexible but would require keeping all per-strike GEX values loaded in memory.

### Scalability

GEX computation is O(N) in number of quotes. At 10× volume (10,000 strikes), the Python loop in `insert_snapshot_with_strikes` becomes measurable. The entire computation is within a single `get_sqlite_session()` context, so the database transaction stays open for the full loop duration. With very large chains this increases lock contention on the SQLite file. The fix is to batch `session.add` calls into chunks, or switch to `session.bulk_save_objects`.

---

## 14.3 Options Repository (`repository.py`) — SQLite Schema and Persistence

### Overview

`OptionsRepository` is a stateless service class (no `__init__`, no stored state) that wraps all SQLite access for the options analytics subsystem. It operates on three tables defined in `models.py`, using SQLAlchemy ORM sessions obtained from `get_sqlite_session()` — a context manager defined in `src/booksmart/core/database.py` that handles session lifecycle and commit/rollback.

The class docstring explicitly states it is an **optional dependency**: `OptionsEngine` can run without it. This means feeds and analytics remain functional even if the database is unavailable or not yet initialized.

### The Three SQLite Tables

#### `options_snapshots` (`OptionsSnapshotModel`)

The top-level aggregate table. One row per chain fetch. Stores:

| Column | Type | Notes |
|---|---|---|
| `id` | `Integer PK` | Auto-increment |
| `symbol` | `Text` | e.g., `"GC"` |
| `provider` | `Text` | Feed provider name |
| `fetched_at` | `DateTime(timezone=True)` | Timezone-aware fetch timestamp |
| `spot_price` | `Float` | Spot at fetch time |
| `total_gex_oi` | `Float` | Aggregate signed GEX (OI-weighted) |
| `total_gex_vol` | `Float` | Nullable — not always populated |
| `zero_gamma_strike` | `Float` | Nullable |
| `call_wall_strike` / `put_wall_strike` | `Float` | Nullable |
| `call_wall_gex` / `put_wall_gex` | `Float` | Nullable |
| `pc_ratio` | `Float` | Put/call OI ratio |
| `top_5_gex` | `Text` | JSON-serialized list of `{strike, gex}` |

A composite index `idx_options_snapshots_symbol_time` on `(symbol, fetched_at)` covers the dominant query pattern: time-descending lookups per symbol used by `get_recent_snapshots`.

#### `options_strike_data` (`OptionsStrikeDataModel`)

Child table, one row per strike per snapshot. Foreign key to `options_snapshots.id` with `ON DELETE CASCADE` — deleting a snapshot removes its strikes automatically. Stores the full per-strike state including greeks, OI, volume, both GEX variants, and change columns. Index on `snapshot_id` alone (`idx_options_strike_data_snapshot`), which is sufficient since the only query pattern is `WHERE snapshot_id = ?`.

**Notable schema point**: `expiration` is stored as `Text`, not `DateTime`. The value comes from `q.expiration.isoformat()` in `insert_snapshot_with_strikes`. This means expiration sorting is lexicographic, which works correctly for ISO 8601 strings (`YYYY-MM-DDTHH:MM:SS`) but would break for any other format.

#### `options_daily_reference` (`OptionsDailyReferenceModel`)

The EOD baseline table for daily change tracking. One row per `(date, symbol, strike, expiration)` — enforced by the `UniqueConstraint` named `uq_daily_ref`. Stores:

- `eod_call_oi` / `eod_put_oi`: End-of-day OI from the prior session (baseline for `oi_change_1d`)
- `first_fetch_call_volume` / `first_fetch_put_volume`: Volume at first fetch of the current session (baseline for `vol_change_20m`)

`date` is `Text` in `YYYY-MM-DD` format, not a `Date` column. This is consistent with SQLite's affinity system but means date arithmetic in SQL requires `strftime`.

### Key Repository Methods

#### `insert_snapshot_with_strikes`

The primary write path. Wraps snapshot creation and all strike inserts in **a single transaction** via one `get_sqlite_session()` context. The snapshot is flushed (not committed) first with `session.flush()` to obtain the auto-generated `snapshot_id`, which is then used as the FK for all child `OptionsStrikeDataModel` records. If any individual strike write fails, the entire transaction rolls back — snapshot and strike data are never partially committed.

```python
# GEX computed inline before the FK child records are created:
gex_oi = gamma * oi * multiplier * spot_price * 0.01   # calls
gex_oi = -1 * gamma * oi * multiplier * spot_price * 0.01  # puts
```

Note that this method re-computes GEX on write — it does not trust pre-computed `gex_oi`/`gex_vol` values if they were already set on the `OptionQuote`.

#### `upsert_daily_reference`

Uses SQLite's `INSERT OR ... ON CONFLICT DO UPDATE` via SQLAlchemy's `sqlite_insert(...).on_conflict_do_update(...)`. The conflict target is the four-column unique index `(date, symbol, strike, expiration)`. On conflict, only `eod_call_oi`, `eod_put_oi`, and `updated_at` are updated — **`first_fetch_call_volume` and `first_fetch_put_volume` are intentionally preserved**. This is the mechanism that locks in the day's opening volume even as subsequent fetches update OI.

This is a meaningful business rule: intraday volume growth is tracked relative to the first fetch of the session, so the baseline must not be overwritten by later fetches.

#### `purge_old_data`

Deletes snapshots older than `days` (default 30) and daily reference rows older than `cutoff_date`. Snapshot deletion cascades to `options_strike_data` via the ORM relationship cascade setting. Daily reference deletion is a direct `DELETE WHERE date < cutoff_date` — no cascade needed since that table has no children.

**Warning**: `get_snapshot_count` uses `session.execute(stmt).scalars().all()` and then calls `len()` on the result list — it loads all matching rows into Python memory just to count them. For large tables this is inefficient and should use `SELECT COUNT(*)` via `func.count()`.

### Design Decision

SQLite was chosen over PostgreSQL for the options analytics store. The decision trades off concurrent write throughput for operational simplicity — SQLite requires no server process, no connection pool tuning, and the database is a single file. For a single-process trading application fetching options chains at human-scale intervals (every few minutes), SQLite's serialized write model is not a bottleneck.

SQLAlchemy ORM is used rather than raw SQL or a lighter wrapper. The ORM adds model-level cascade delete, relationship traversal, and the ability to swap to PostgreSQL later with minimal query changes. The trade-off is that individual row inserts in `insert_snapshot_with_strikes` generate one `INSERT` statement per strike rather than a single bulk `INSERT`. For chains with hundreds of strikes, this is measurably slower than a batched insert.

### Assumptions

- `get_sqlite_session()` handles commit on clean exit and rollback on exception. The repository does not call `session.commit()` explicitly — this is fully delegated to the context manager contract.
- The ORM `cascade="all, delete-orphan"` on `OptionsSnapshotModel.strikes` only fires when deletion goes through the ORM session. The `purge_old_data` method uses a bulk `DELETE` statement (`sqlalchemy.delete`), which bypasses ORM-level cascade. It relies instead on the database-level `ON DELETE CASCADE` defined on the FK (`ForeignKey("options_snapshots.id", ondelete="CASCADE")`). Both layers are present, but they operate independently.
- `top_5_gex` is serialized as JSON (`json.dumps`) on write and deserialized (`json.loads`) on read. No schema validation is applied to the JSON content — if the structure changes, old rows return stale structure silently.
- `symbol` is stored as free-form `Text` — no enum or foreign key constraint. Typos in symbol names will silently create isolated rows that never match query filters.

### Warnings & Constraints

- **No migration system is visible in this module**: Schema changes (adding columns, altering indexes) require manual SQLite migration or a `CREATE TABLE IF NOT EXISTS` re-run. Adding a new column to `OptionsStrikeDataModel` will not automatically alter existing databases.
- **`get_snapshot_count` is O(N) in memory**: See note above. Avoid calling this in hot paths.
- **`insert_strike_data` (the non-combined write path)**: This method takes raw `list[dict]` rather than `list[OptionQuote]`, with no type enforcement. Missing keys silently default to `0.0` or `""` via `.get()` fallbacks. A malformed dict passes through without error and lands bad data in the table.
- **JSON in `top_5_gex`**: Storing structured data as a JSON blob in a `Text` column sacrifices queryability. You cannot filter snapshots by `top_5_gex[0].strike` in SQL; you must load the blob into Python and parse it.
- **No read-through cache**: Every call to `get_recent_snapshots` or `get_strikes_by_snapshot` hits the database. At high polling rates this generates redundant I/O against SQLite.

### Scalability

At 10× data volume — say, 10 chain fetches per minute with 500 strikes each — the repository generates ~5,000 row inserts per minute against a SQLite file. SQLite handles this comfortably in write-ahead logging (WAL) mode, but the per-row ORM insert loop in `insert_snapshot_with_strikes` will be the bottleneck. The most impactful change would be replacing the per-row `session.add()` loop with `session.bulk_insert_mappings(OptionsStrikeDataModel, records)` or a raw `executemany`, which reduces Python-to-SQLite round trips by orders of magnitude.

`purge_old_data` should be called on a schedule to prevent unbounded table growth. At 10× volume, 30 days of retention means ~216,000 snapshot rows and potentially 100M+ strike rows. SQLite will degrade on large table scans at that scale; partitioning or rotating to a time-series store would be necessary.

---

*Source files: `src/booksmart/options/greeks.py`, `src/booksmart/options/repository.py`, `src/booksmart/options/models.py`*
