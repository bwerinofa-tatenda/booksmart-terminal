# Add a "Bias" page to Half-Hour Chime

Paste everything below this line into the builder.

---

You are adding one page, **Bias**, to the existing Windows desktop app at
`C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime` (Python 3.11+, tkinter, standard library only,
no third-party packages). The backend below is finished and tested: **copy its files exactly as
written**. Your job is everything else: design the page and its layout so it looks like part of
the app you already built, wire it to the backend, and keep everything that exists working. The
behaviour the page must have is listed under "The page: behaviour you must implement"; how it
looks is your call.

## What the page does

The trader types `Bias ES`, `Bias NQ` or `Bias GC` (any letter case) and presses Enter or a button.
The app reads the live market data that BookSmart stores in its database, turns it into a numbered
list of facts, and asks an AI model for a **permission**:

- **LONG**: look for longs only.
- **SHORT**: look for shorts only.
- **NONE**: stand aside.

It comes with a **confidence** (LOW, MEDIUM or HIGH), a short **summary**, the **reasons** for and
against (each one cites the fact IDs it rests on), and **what would change it**. This is decision
support: the trader makes every entry decision, and the answer never contains entries, stops,
targets or sizes.

## How the backend works (for your understanding; don't change it)

1. **Data** (`bias/data.py`). Every read goes through
   `docker exec -i booksmart-timescaledb-1 psql ... --csv` with the session forced read-only
   (`PGOPTIONS=-c default_transaction_read_only=on`). No password, no network port, nothing written.
   It needs Docker Desktop running with BookSmart's stack up.
2. **Facts** (`bias/facts.py`) come from four channels plus levels, all computed fresh on each
   request:
   - **Candles** from one-minute bars, anchored on the 18:00 New York trading-day open: the last
     closed 15m, the last two closed 30m, the last closed 1h and 4h, each classified into one of
     nine states (for example `SELLERS_IN_CONTROL`, `BUYERS_DEFENDED_LOW`) with a flow state, plus
     the 4h-to-30m relation and the forming 30m candle. `bias/candles.py` is an exact port of the
     rules BookSmart's live candle specialist uses. A candle counts only once it has been closed
     for 150 seconds and holds at least half its minutes.
   - **Cumulative delta**: session delta since 18:00, and the last 60, 30 and 15 minutes, each set
     against the price change over the same window.
   - **Book**: the latest resting-liquidity snapshot (BookSmart writes one about every 10 minutes;
     older than 15 minutes is treated as absent): the zone price sits in, the three nearest zones
     above and below, and the resting size within one noise unit (T3) above against below.
   - **Large prints** in the last 60 and 15 minutes by side, and the five largest, with prints of
     one order split across fills grouped together.
   - **Levels**: the session's high and low, the prior trading day's high, low and close, the prior
     cash session, the overnight range and today's cash open, each with its distance in points and
     in T3.
   Each fact gets an ID (S status, C candles, F flow, B book, P prints, L levels) and a lean tag
   (UP, DOWN or NONE) computed by fixed rules, not by the model.
3. **Stale data stops the request.** If the newest bar is more than 10 minutes old (the market is
   closed, it is the daily break, or the feed is down) the page says so and no model is called.
4. **Model** (`bias/models.py`). All three models go through OpenRouter, tried in order:
   Jev (`typesafe/jev-router`), then DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash`), then
   Muse Spark 1.3 Contributor (`meta/muse-spark-1.3-contributor`). A model that errors or times out
   (90 seconds) is skipped. A model whose answer fails validation gets one retry with the list of
   failures, then the next model is tried.
5. **Guardrails** (`bias/prompt.py`, `bias/validate.py`). The prompt tells the model to use only the
   facts, to copy every number exactly, and gives it guidance for weighing the channels and a
   confidence rubric. The validator then checks the answer mechanically and rejects it if:
   - it is not one JSON object with the right fields and values;
   - any number or clock time in its text is not in the facts (so it can't invent or compute one);
   - it cites a fact ID that doesn't exist;
   - a FOR reason cites no fact leaning the permission's way, or an AGAINST reason cites only facts
     leaning with it;
   - facts lean against the permission and no AGAINST reason says so;
   - it gives trade instructions (entry, stop, target, size).
6. **If every model fails**, the page still shows the facts and the list of attempts, so the trader
   can read the evidence directly.

## Files to add, exactly as written

Create the package `halfhour_chime/bias/` with the seven files at the end of this prompt, and the
two test files under `tests/`. Copy them character for character. Do not "improve" thresholds,
wording, the prompt text, the validator rules or the model order; those are the trader's to change.

## The page: behaviour you must implement

- **Where.** A new page named **Bias** in the existing window (for example a second tab beside the
  chime controls, or a page switcher; your design call). The chime page and every chime behaviour
  stay exactly as they are.
- **Input.** One text field and a button. Enter submits. Pass the text unchanged to
  `halfhour_chime.bias.service.run(text)`; it validates the text itself and returns an `error` for
  anything that isn't `Bias ES|NQ|GC`.
- **Threading.** `run()` blocks for between one second and a few minutes. Call it on a daemon
  thread. The worker must never touch a tkinter widget: it puts `("bias", result)` on the app's
  existing `self.events` queue, and `ChimeApp._pump` gets a new branch for `kind == "bias"` that
  renders the result. One request at a time: disable the button while one is running and show a
  working state with the seconds elapsed.
- **Rendering the result.** `run()` returns a dict:
  - `{"error": "..."}`: show the message only (market closed, unknown product, Docker not running).
  - `{"facts": str, "answer": None, "model": None, "attempts": [...]}`: every model failed. Say
    "No model gave a valid answer", list the attempts, and show the facts.
  - `{"facts": str, "answer": {...}, "model": "Jev", "attempts": [...]}`: show
    - the permission as the headline: LONG as "Longs only", SHORT as "Shorts only", NONE as
      "Stand aside";
    - the confidence;
    - the summary;
    - the reasons, FOR and AGAINST grouped apart, each with its cited fact IDs visible;
    - `would_change`, each with its fact IDs;
    - a footer with the model that answered and the facts' as-of time (the first line of `facts`);
    - a collapsible **Facts** panel with the full `facts` text, verbatim and selectable. Ideally,
      clicking or hovering a cited fact ID shows that fact's line.
  - Always show this line under the result: "Decision support only. Confidence measures how
    consistently the facts agree, not the chance of a winning trade."
- **Log.** Append one line per request to the existing event log, for example
  `bias ES: SHORT (LOW) via DeepSeek V4.1 Flash` or `bias ES: market closed`.
- **API key.** Read it only from the `OPENROUTER_API_KEY` environment variable, which `models.py`
  already does. Never store it in `settings.json`, never log it, never show it. If it is missing,
  the attempts list says so; the page should then also show:
  `setx OPENROUTER_API_KEY "sk-or-v1-..."`, then restart the app.
- **Remember** the last product requested in `settings.json` (add a setting with a default, the
  way the other settings are added), so the field is pre-filled next time.

## Keep everything else working

- The existing tests (117) and the two new test files must pass: `python -m pytest`.
- `python -m ruff check .` must stay clean.
- `python smoke_gui.py` must still build the window headlessly and exit 0; make it also build the
  Bias page.
- The new tests never call Docker or the network. Don't add tests that do.
- Update `README.md`: a short **Bias page** section (what it does, that it needs Docker with
  BookSmart running and `OPENROUTER_API_KEY` set) and the new files in the Files table.
- `build-exe.ps1`: make sure the PyInstaller build still picks up the new package.

## Manual check once built

With BookSmart running during market hours, type `Bias ES`: the facts appear, then a model's
answer within a few minutes. Outside market hours, the page shows the "market is closed" message
without calling any model. For a replay of a past moment during development:
`python -m halfhour_chime.bias.service "Bias ES" "2026-09-28 19:30:00+00"` (the time is UTC).

## The files

### `halfhour_chime/bias/__init__.py`

````python
"""On-request bias from BookSmart's stored tape: facts, model call, validation."""
````

### `halfhour_chime/bias/data.py`

````python
"""Read-only access to the BookSmart database from the host, through docker exec psql."""

from __future__ import annotations

import csv
import io
import subprocess

CONTAINER = "booksmart-timescaledb-1"
QUERY_TIMEOUT_S = 20


class DataError(RuntimeError):
    pass


def query(sql: str) -> list[dict[str, str]]:
    """Run one SQL script read-only and return the rows of its last statement."""
    cmd = [
        "docker", "exec", "-i",
        "-e", "PGOPTIONS=-c default_transaction_read_only=on",
        CONTAINER,
        "psql", "-U", "booksmart", "-d", "booksmart",
        "--csv", "-q", "-v", "ON_ERROR_STOP=1", "-f", "-",
    ]
    try:
        done = subprocess.run(
            cmd, input=sql, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=QUERY_TIMEOUT_S,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except FileNotFoundError as exc:
        raise DataError("docker is not on PATH") from exc
    except subprocess.TimeoutExpired as exc:
        raise DataError(f"query took longer than {QUERY_TIMEOUT_S} s") from exc
    if done.returncode != 0:
        raise DataError(done.stderr.strip() or f"psql exited {done.returncode}")
    return list(csv.DictReader(io.StringIO(done.stdout)))
````

### `halfhour_chime/bias/candles.py`

````python
"""Candle states, flow states and leans: a port of BookSmart's candle model.

Source of truth: booksmart-terminal src/booksmart/indicators/candles/model.py
(the live candles specialist). Thresholds and rule order are copied exactly.
"""

from __future__ import annotations

from dataclasses import dataclass

STRONG_BODY_SHARE = 0.60
SMALL_BODY_SHARE = 0.25
DEFENDED_WICK_SHARE = 0.50
PUSHBACK_WICK_SHARE = 0.33
CLOSE_HIGH_SHARE = 0.67
CLOSE_LOW_SHARE = 0.33
FLOW_FLAT_SHARE = 0.02
MIN_COVERAGE = 0.5
SIZE_LOOKBACK = 10

_UP = frozenset({"BUYERS_IN_CONTROL", "BUYERS_DEFENDED_LOW", "BUYERS_LEAN"})
_DOWN = frozenset({"SELLERS_IN_CONTROL", "SELLERS_DEFENDED_HIGH", "SELLERS_LEAN"})

RELATION = {
    ("UP", "UP"): ("BUYERS_HOLD_BOTH", "buyers hold both the 4h and the 30m candle"),
    ("DOWN", "DOWN"): ("SELLERS_HOLD_BOTH", "sellers hold both the 4h and the 30m candle"),
    ("UP", "DOWN"): ("CORRECTION_AGAINST_BUYERS", "a down 30m candle inside an up 4h candle"),
    ("DOWN", "UP"): ("CORRECTION_AGAINST_SELLERS", "an up 30m candle inside a down 4h candle"),
    ("UP", "NONE"): ("PAUSE_UNDER_BUYERS", "the 30m candle paused inside an up 4h candle"),
    ("DOWN", "NONE"): ("PAUSE_UNDER_SELLERS", "the 30m candle paused inside a down 4h candle"),
    ("NONE", "UP"): ("BUYERS_STEPPING_IN", "buyers took the 30m candle; the 4h has no side"),
    ("NONE", "DOWN"): ("SELLERS_STEPPING_IN", "sellers took the 30m candle; the 4h has no side"),
    ("NONE", "NONE"): ("NO_CONTROL", "neither the 4h nor the 30m candle has a side"),
}


@dataclass(frozen=True)
class Candle:
    start: str  # exchange-clock (New York) start, "YYYY-MM-DD HH:MM"
    end: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    delta: int  # buy aggressor minus sell aggressor
    bar_count: int
    expected_bars: int


@dataclass(frozen=True)
class Shape:
    body_share: float
    upper_wick_share: float
    lower_wick_share: float
    close_location: float
    direction: int


def shape_of(c: Candle) -> Shape | None:
    full = c.high - c.low
    if full <= 0:
        return None
    top, bottom = max(c.open, c.close), min(c.open, c.close)
    direction = 1 if c.close > c.open else -1 if c.close < c.open else 0
    return Shape(
        body_share=(top - bottom) / full,
        upper_wick_share=(c.high - top) / full,
        lower_wick_share=(bottom - c.low) / full,
        close_location=(c.close - c.low) / full,
        direction=direction,
    )


def classify(shape: Shape | None) -> str:
    """Rule order is load-bearing."""
    if shape is None:
        return "NO_CONTROL"
    if shape.lower_wick_share >= DEFENDED_WICK_SHARE and shape.close_location >= CLOSE_HIGH_SHARE:
        return "BUYERS_DEFENDED_LOW"
    if shape.upper_wick_share >= DEFENDED_WICK_SHARE and shape.close_location <= CLOSE_LOW_SHARE:
        return "SELLERS_DEFENDED_HIGH"
    if shape.body_share <= SMALL_BODY_SHARE or shape.direction == 0:
        return "NO_CONTROL"
    if shape.direction > 0:
        if shape.body_share >= STRONG_BODY_SHARE and shape.close_location >= CLOSE_HIGH_SHARE:
            return "BUYERS_IN_CONTROL"
        if shape.upper_wick_share >= PUSHBACK_WICK_SHARE:
            return "BUYERS_PUSHED_BACK"
        return "BUYERS_LEAN"
    if shape.body_share >= STRONG_BODY_SHARE and shape.close_location <= CLOSE_LOW_SHARE:
        return "SELLERS_IN_CONTROL"
    if shape.lower_wick_share >= PUSHBACK_WICK_SHARE:
        return "SELLERS_PUSHED_BACK"
    return "SELLERS_LEAN"


def flow_state(c: Candle, shape: Shape | None) -> str:
    if shape is None or shape.direction == 0 or c.volume <= 0:
        return "FLOW_FLAT"
    if abs(c.delta / c.volume) < FLOW_FLAT_SHARE:
        return "FLOW_FLAT"
    return "FLOW_WITH" if (c.delta > 0) == (shape.direction > 0) else "FLOW_AGAINST"


def lean_of(state: str) -> str:
    return "UP" if state in _UP else "DOWN" if state in _DOWN else "NONE"


def size_ratio(c: Candle, prior: list[Candle]) -> float | None:
    if len(prior) < SIZE_LOOKBACK:
        return None
    mean = sum(p.high - p.low for p in prior[-SIZE_LOOKBACK:]) / SIZE_LOOKBACK
    return (c.high - c.low) / mean if mean > 0 else None
````

### `halfhour_chime/bias/facts.py`

````python
"""Builds the numbered fact sheet the bias model reads. Deterministic; no model involved."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import candles as cm
from .data import query

PRODUCTS = {
    # tick, noise unit T3 (points), large-print threshold (contracts, informational),
    # cash session on the New York clock as minutes after midnight.
    "ES": {"tick": 0.25, "t3": 7.5, "cash": (9 * 60 + 30, 16 * 60), "decimals": 2},
    "NQ": {"tick": 0.25, "t3": 56.25, "cash": (9 * 60 + 30, 16 * 60), "decimals": 2},
    "GC": {"tick": 0.10, "t3": 9.0, "cash": (8 * 60 + 20, 13 * 60 + 30), "decimals": 1},
}

STALE_BAR_S = 600  # newest minute bar older than this: market closed or feed down, no model call
STALE_BOOK_S = 900  # book snapshot older than this: book facts are left out
SETTLE_S = 150  # a candle counts as closed this long after its end, so its last minute is written
BARS_LOOKBACK = "5 days"
PRINTS_WINDOW_MIN = 60
FLAT_FLOW_SHARE = 0.02  # same flat line as the candle model's FLOW_FLAT
BOOK_BALANCE_RATIO = 1.5
PRINTS_MIN_COUNT = 3
PRINTS_MIN_NET_SHARE = 0.20
NEAREST_ZONES = 3


class BiasUnavailable(RuntimeError):
    """The request can't be answered from live data; the message is shown to the trader."""


@dataclass
class Fact:
    id: str
    lean: str  # UP, DOWN or NONE (context)
    text: str


@dataclass
class FactSheet:
    product: str
    contract: str
    as_of_ny: str
    facts: list[Fact] = field(default_factory=list)

    def add(self, prefix: str, lean: str, text: str) -> None:
        n = sum(1 for f in self.facts if f.id[0] == prefix) + 1
        self.facts.append(Fact(f"{prefix}{n}", lean, text))

    def render(self) -> str:
        head = f"FACTS for {self.product} ({self.contract}) as of {self.as_of_ny} New York time"
        return "\n".join([head] + [f"{f.id} [lean {f.lean}] {f.text}" for f in self.facts])

    def ids(self) -> dict[str, str]:
        return {f.id: f.lean for f in self.facts}


# ---------- SQL (one statement per call; the helper returns the last result only) ----------

def _ref_sql(as_of: str | None) -> str:
    if as_of and not re.fullmatch(r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(:\d{2})?(\+00(:00)?|Z)?", as_of):
        raise BiasUnavailable(f"as_of must look like 2026-09-28 19:30:00+00, got {as_of!r}.")
    return f"timestamptz '{as_of}'" if as_of else "now()"


def _resolve_contract(product: str, ref: str) -> dict[str, str]:
    rows = query(f"""
        select instrument,
               extract(epoch from {ref})::bigint as ref_epoch,
               to_char({ref} at time zone 'America/New_York', 'YYYY-MM-DD HH24:MI') as ref_ny,
               (select extract(epoch from max(m2.timestamp))::bigint from minute_bars m2
                 where m2.instrument = f.instrument and m2.timestamp <= {ref} - interval '1 minute') as last_bar_epoch
        from (select instrument, sum(volume) v from minute_bars
              where timestamp > {ref} - interval '24 hours' and timestamp <= {ref}
                and instrument ~ '^{product}[FGHJKMNQUVXZ][0-9]$'
              group by instrument order by v desc limit 1) f
    """)
    if not rows:
        raise BiasUnavailable(f"No {product} minute bars in the 24 hours before the request.")
    return rows[0]


def _bars(contract: str, ref: str) -> list[dict[str, str]]:
    # sess_start: the 18:00 New York open of the trading day the bar belongs to.
    return query(f"""
        with b as (
          select timestamp, open, high, low, close, volume, bid_volume, ask_volume,
                 timestamp at time zone 'America/New_York' as ny
          from minute_bars
          where instrument = '{contract}' and timestamp <= {ref} - interval '1 minute'
            and timestamp > {ref} - interval '{BARS_LOOKBACK}')
        select extract(epoch from timestamp)::bigint as epoch,
               to_char(ny, 'YYYY-MM-DD HH24:MI') as ny,
               (extract(hour from ny) * 60 + extract(minute from ny))::int as ny_min,
               extract(epoch from ((date_trunc('day', ny - interval '18 hours') + interval '18 hours')
                   at time zone 'America/New_York'))::bigint as sess_start,
               extract(epoch from ((date_trunc('day', ny - interval '18 hours') + interval '41 hours')
                   at time zone 'America/New_York'))::bigint as sess_end,
               open, high, low, close, volume, bid_volume, ask_volume
        from b order by timestamp
    """)


def _book(contract: str, ref: str) -> list[dict[str, str]]:
    return query(f"""
        with t as (select max(timestamp) mx from liquidity_key_levels
                   where instrument = '{contract}' and event_type = 'SNAPSHOT' and timestamp <= {ref})
        select extract(epoch from k.timestamp)::bigint as epoch, k.role, k.price_zone,
               k.bucket_start, k.bucket_end, k.avg_volume, k.max_volume, k.persistence_pct, k.trend
        from liquidity_key_levels k, t
        where k.instrument = '{contract}' and k.event_type = 'SNAPSHOT'
          and k.timestamp > t.mx - interval '5 seconds' and k.timestamp <= t.mx
          and k.avg_volume > 0
        order by k.price_zone
    """)


def _prints(contract: str, ref: str) -> list[dict[str, str]]:
    return query(f"""
        select extract(epoch from ts)::bigint as epoch,
               to_char(ts at time zone 'America/New_York', 'HH24:MI') as ny_hm,
               side, trade_volume, price, threshold_contracts
        from large_trade_alerts
        where instrument = '{contract}' and ts <= {ref}
          and ts > {ref} - interval '{PRINTS_WINDOW_MIN} minutes'
        order by ts
    """)


# ---------- helpers ----------

@dataclass(frozen=True)
class Bar:
    epoch: int
    ny: str
    ny_min: int
    sess_start: int
    sess_end: int
    open: float
    high: float
    low: float
    close: float
    volume: int
    delta: int


def _to_bars(rows: list[dict[str, str]]) -> list[Bar]:
    return [
        Bar(int(r["epoch"]), r["ny"], int(r["ny_min"]), int(r["sess_start"]), int(r["sess_end"]),
            float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"]),
            int(r["volume"]), int(r["bid_volume"]) - int(r["ask_volume"]))  # bid = BUY aggressor (D578)
        for r in rows
    ]


def _px(x: float, d: int) -> str:
    return f"{x:.{d}f}"


def _signed(n: float, d: int = 0) -> str:
    return f"{n:+.{d}f}"


def _pct(part: float, whole: float) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "0.0%"


def _flow_lean(delta: int, volume: int) -> str:
    if volume <= 0 or abs(delta) / volume < FLAT_FLOW_SHARE:
        return "NONE"
    return "UP" if delta > 0 else "DOWN"


def _hm(epoch: int, bars_by_epoch: dict[int, Bar]) -> str:
    b = bars_by_epoch.get(epoch)
    return b.ny[11:] if b else "?"


def _add_minutes(hm: str, minutes: int) -> str:
    """'HH:MM' shifted by minutes on the New York clock."""
    t = (int(hm[:2]) * 60 + int(hm[3:5]) + minutes) % 1440
    return f"{t // 60:02d}:{t % 60:02d}"


def _candles(bars: list[Bar], timeframe: str, cutoff: int) -> list[tuple[cm.Candle, int, int]]:
    """Closed candles across every session in the window, oldest first, with their epochs."""
    step = {"15m": 900, "30m": 1800, "1h": 3600, "4h": 14400}[timeframe]
    by_bucket: dict[tuple[int, int], list[Bar]] = {}
    for b in bars:
        by_bucket.setdefault((b.sess_start, (b.epoch - b.sess_start) // step), []).append(b)
    out = []
    for (sess_start, idx), sel in sorted(by_bucket.items()):
        start = sess_start + idx * step
        end = min(start + step, sel[0].sess_end)
        if end > cutoff:
            continue
        expected = (end - start) // 60
        if len(sel) < cm.MIN_COVERAGE * expected:
            continue
        sel.sort(key=lambda b: b.epoch)
        start_ny = _add_minutes(sel[0].ny[11:], -((sel[0].epoch - start) // 60))
        out.append((cm.Candle(
            start=start_ny, end=_add_minutes(start_ny, (end - start) // 60),
            open=sel[0].open, high=max(b.high for b in sel), low=min(b.low for b in sel),
            close=sel[-1].close, volume=sum(b.volume for b in sel),
            delta=sum(b.delta for b in sel), bar_count=len(sel), expected_bars=expected,
        ), start, end))
    return out


def _window(bars: list[Bar], lo: int, hi: int) -> list[Bar]:
    return [b for b in bars if lo <= b.epoch < hi]


# ---------- the fact builder ----------

def build(product: str, as_of: str | None = None) -> FactSheet:
    """Every fact the model may use. `as_of` (an ISO UTC timestamp) replays a past moment."""
    product = product.upper()
    if product not in PRODUCTS:
        raise BiasUnavailable(f"Unknown product {product!r}. Use ES, NQ or GC.")
    spec = PRODUCTS[product]
    d, t3 = spec["decimals"], spec["t3"]
    ref = _ref_sql(as_of)

    meta = _resolve_contract(product, ref)
    contract, ref_epoch = meta["instrument"], int(meta["ref_epoch"])
    bar_age = ref_epoch - (int(meta["last_bar_epoch"]) + 60)  # a bar is stamped at its open
    if bar_age > STALE_BAR_S:
        raise BiasUnavailable(
            f"The newest {contract} minute bar is {bar_age // 60} minutes old. "
            "The market is closed or the feed is down, so there is no bias to give."
        )

    bars = _to_bars(_bars(contract, ref))
    last = bars[-1]
    price = last.close
    sess_start = last.sess_start
    session = [b for b in bars if b.sess_start == sess_start]
    prev_sessions = sorted({b.sess_start for b in bars if b.sess_start < sess_start})
    prior = [b for b in bars if prev_sessions and b.sess_start == prev_sessions[-1]]
    by_epoch = {b.epoch: b for b in bars}
    cash_lo, cash_hi = spec["cash"]
    phase = ("cash session" if cash_lo <= last.ny_min < cash_hi
             else "after the cash close" if cash_hi <= last.ny_min < 18 * 60
             else "overnight session")

    sheet = FactSheet(product, contract, meta["ref_ny"])
    dist = lambda level: f"{_signed(level - price, d)} points, {_signed((level - price) / t3, 2)} T3"  # noqa: E731

    # --- status ---
    sheet.add("S", "NONE",
              f"Price {_px(price, d)} (close of the minute bar that opened at {last.ny[11:]}, {bar_age} seconds "
              f"before the request). Phase: {phase}. One noise unit T3 = {t3} points for {product}.")

    # --- candles ---
    cutoff = ref_epoch - SETTLE_S
    c15, c30, c1h, c4h = (_candles(bars, tf, cutoff) for tf in ("15m", "30m", "1h", "4h"))

    def candle_fact(label: str, tf: str, series: list, i: int) -> str | None:
        if len(series) < -i:
            return None
        c, start, _ = series[i]
        prior_c = [x[0] for x in series[:i]]
        day = " (prior trading day)" if start < sess_start else ""
        shape = cm.shape_of(c)
        state = cm.classify(shape)
        flow = cm.flow_state(c, shape)
        ratio = cm.size_ratio(c, prior_c)
        size = f" Range {ratio:.1f}x the average of the 10 {tf} candles before it." if ratio else ""
        sheet.add("C", cm.lean_of(state),
                  f"{label} candle {c.start}-{c.end}{day}: {state}, {flow}. Open {_px(c.open, d)}, "
                  f"high {_px(c.high, d)}, low {_px(c.low, d)}, close {_px(c.close, d)}. "
                  f"Delta {_signed(c.delta)} of {c.volume} contracts ({_pct(c.delta, c.volume)}).{size}")
        return cm.lean_of(state)

    candle_fact("Last closed 15m", "15m", c15, -1)
    lean30 = candle_fact("Last closed 30m", "30m", c30, -1)
    candle_fact("Previous closed 30m", "30m", c30, -2)
    candle_fact("Last closed 1h", "1h", c1h, -1)
    lean4h = candle_fact("Last closed 4h", "4h", c4h, -1)
    if lean30 and lean4h:
        state, words = cm.RELATION[(lean4h, lean30)]
        sheet.add("C", "NONE", f"4h and 30m relation: {state}, {words}.")

    if c30:
        fstart = c30[-1][2] if c30[-1][2] > sess_start else sess_start
        forming = _window(session, fstart, ref_epoch + 60)
        if forming:
            fv, fd = sum(b.volume for b in forming), sum(b.delta for b in forming)
            sheet.add("C", "NONE",
                      f"Forming 30m candle since {_hm(forming[0].epoch, by_epoch)} "
                      f"({len(forming)} minutes, not closed): open {_px(forming[0].open, d)}, "
                      f"high {_px(max(b.high for b in forming), d)}, low {_px(min(b.low for b in forming), d)}, "
                      f"now {_px(price, d)}. Delta so far {_signed(fd)} of {fv} contracts.")

    # --- flow (cumulative delta) ---
    sv, sd = sum(b.volume for b in session), sum(b.delta for b in session)
    sheet.add("F", _flow_lean(sd, sv),
              f"Session cumulative delta since the 18:00 open: {_signed(sd)} of {sv} contracts "
              f"({_pct(sd, sv)}). Price moved {_signed(price - session[0].open, d)} points from the session "
              f"open {_px(session[0].open, d)}.")
    for minutes in (60, 30, 15):
        w = _window(bars, ref_epoch - minutes * 60 + 60, ref_epoch + 60)
        if not w:
            continue
        wv, wd = sum(b.volume for b in w), sum(b.delta for b in w)
        move = price - w[0].open
        lean = _flow_lean(wd, wv)
        if lean == "NONE":
            agree = "delta is flat"
        elif (move > 0) == (wd > 0) and move != 0:
            agree = "price moved with the delta"
        elif move == 0:
            agree = "price did not move"
        else:
            agree = "price moved against the delta"
        sheet.add("F", lean,
                  f"Last {minutes} minutes: delta {_signed(wd)} of {wv} contracts ({_pct(wd, wv)}), "
                  f"price {_signed(move, d)} points; {agree}.")

    # --- book ---
    book = _book(contract, ref)
    if not book:
        sheet.add("B", "NONE", "No resting-liquidity snapshot is stored for this contract. Book facts are absent.")
    else:
        age = ref_epoch - int(book[0]["epoch"])
        if age > STALE_BOOK_S:
            sheet.add("B", "NONE", f"The newest resting-liquidity snapshot is {age // 60} minutes old, "
                                   "too old to use. Book facts are absent.")
        else:
            sheet.add("B", "NONE", f"Resting-liquidity snapshot taken {age // 60} minutes before the request. "
                                   "Sizes are average resting contracts in each zone over the tracker's window; "
                                   "resting size can be pulled.")
            zones = [dict(z, mid=float(z["price_zone"]), lo=float(z["bucket_start"]),
                          hi=float(z["bucket_end"]), size=int(z["avg_volume"])) for z in book]
            above = sorted((z for z in zones if z["lo"] > price), key=lambda z: z["mid"])
            below = sorted((z for z in zones if z["hi"] < price), key=lambda z: -z["mid"])
            at = [z for z in zones if z["lo"] <= price <= z["hi"]]
            for z in at:
                sheet.add("B", "NONE", f"Price is inside a resting zone {_px(z['lo'], d)}-{_px(z['hi'], d)}: "
                                       f"{z['size']} contracts, persistence {_pct(float(z['persistence_pct']), 1)}, "
                                       f"{z['trend']}.")
            for label, group in (("above", above[:NEAREST_ZONES]), ("below", below[:NEAREST_ZONES])):
                for z in group:
                    sheet.add("B", "NONE",
                              f"Resting zone {label} price {_px(z['lo'], d)}-{_px(z['hi'], d)} "
                              f"(mid {_px(z['mid'], d)}; {dist(z['mid'])}): {z['size']} contracts, "
                              f"persistence {_pct(float(z['persistence_pct']), 1)}, {z['trend']}.")
            up_sz = sum(z["size"] for z in zones if price < z["mid"] <= price + t3)
            dn_sz = sum(z["size"] for z in zones if price - t3 <= z["mid"] < price)
            if up_sz and dn_sz and dn_sz / up_sz >= BOOK_BALANCE_RATIO:
                bal = "UP"
            elif up_sz and dn_sz and up_sz / dn_sz >= BOOK_BALANCE_RATIO:
                bal = "DOWN"
            elif dn_sz and not up_sz:
                bal = "UP"
            elif up_sz and not dn_sz:
                bal = "DOWN"
            else:
                bal = "NONE"
            sheet.add("B", bal,
                      f"Within one T3 of price: {dn_sz} resting contracts below (support) against {up_sz} above "
                      f"(resistance).")

    # --- large prints ---
    prints = _prints(contract, ref)
    thr = prints[0]["threshold_contracts"] if prints else "the product's"
    for minutes in (PRINTS_WINDOW_MIN, 15):
        sel = [p for p in prints if int(p["epoch"]) > ref_epoch - minutes * 60]
        bn = [p for p in sel if p["side"] == "BUY"]
        sn = [p for p in sel if p["side"] == "SELL"]
        bv, sv_ = sum(int(p["trade_volume"]) for p in bn), sum(int(p["trade_volume"]) for p in sn)
        net, tot = bv - sv_, bv + sv_
        lean = ("NONE" if len(sel) < PRINTS_MIN_COUNT or not tot or abs(net) / tot < PRINTS_MIN_NET_SHARE
                else "UP" if net > 0 else "DOWN")
        sheet.add("P", lean,
                  f"Large prints (single trades of {thr} contracts or more) in the last {minutes} minutes: "
                  f"{len(bn)} buyer-initiated for {bv} contracts, {len(sn)} seller-initiated for {sv_} contracts, "
                  f"net {_signed(net)}.")
    # One order split across fills shows as several prints in the same minute at the same price.
    clusters: dict[tuple[str, str, str], list[dict[str, str]]] = {}
    for p in prints:
        clusters.setdefault((p["ny_hm"], p["side"], p["price"]), []).append(p)
    ranked = sorted(clusters.values(), key=lambda g: -sum(int(p["trade_volume"]) for p in g))
    for g in ranked[:5]:
        p, n = g[0], len(g)
        pp, vol = float(p["price"]), sum(int(x["trade_volume"]) for x in g)
        ago = (ref_epoch - int(p["epoch"])) // 60
        who = "buyer" if p["side"] == "BUY" else "seller"
        what = f"{vol}-contract {who}-initiated print" if n == 1 else f"{n} {who}-initiated prints totalling {vol} contracts"
        sheet.add("P", "UP" if p["side"] == "BUY" else "DOWN",
                  f"{what} at {_px(pp, d)} at {p['ny_hm']} ({ago} minute{'' if ago == 1 else 's'} ago), "
                  f"{dist(pp)} from price.")

    # --- levels ---
    sh, sl = max(b.high for b in session), min(b.low for b in session)
    sheet.add("L", "NONE", f"Current session so far: high {_px(sh, d)} ({dist(sh)}), low {_px(sl, d)} ({dist(sl)}).")
    if prior:
        ph, pl = max(b.high for b in prior), min(b.low for b in prior)
        where = ("above the prior day's high" if price > ph else "below the prior day's low" if price < pl
                 else "inside the prior day's range")
        sheet.add("L", "NONE", f"Prior trading day: high {_px(ph, d)} ({dist(ph)}), low {_px(pl, d)} ({dist(pl)}), "
                               f"close {_px(prior[-1].close, d)}. Price is {where}.")
        pc = [b for b in prior if cash_lo <= b.ny_min < cash_hi]
        if pc:
            ch, cl = max(b.high for b in pc), min(b.low for b in pc)
            sheet.add("L", "NONE", f"Prior cash session ({cash_lo // 60:02d}:{cash_lo % 60:02d}-"
                                   f"{cash_hi // 60:02d}:{cash_hi % 60:02d}): high {_px(ch, d)} ({dist(ch)}), "
                                   f"low {_px(cl, d)} ({dist(cl)}).")
    on = [b for b in session if b.ny_min >= 18 * 60 or b.ny_min < cash_lo]
    if on and phase != "overnight session":
        oh, ol = max(b.high for b in on), min(b.low for b in on)
        sheet.add("L", "NONE", f"Overnight session: high {_px(oh, d)} ({dist(oh)}), low {_px(ol, d)} ({dist(ol)}).")
    cash_today = [b for b in session if cash_lo <= b.ny_min < cash_hi]
    if cash_today:
        sheet.add("L", "NONE", f"Today's cash open {_px(cash_today[0].open, d)} ({dist(cash_today[0].open)}).")
    return sheet


if __name__ == "__main__":
    import sys
    s = build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(s.render())
````

### `halfhour_chime/bias/prompt.py`

````python
"""The system prompt and the user message for the bias model."""

SYSTEM_PROMPT = """\
You are a bias assistant for a discretionary futures trader. The trader types "Bias <PRODUCT>" and
you answer with a PERMISSION: which side, if any, the trader may look for entries on right now,
with the reasons and a confidence level. The trader makes every entry decision. You never suggest
an entry, a stop, a target, a size or a time to act.

WHAT YOU MAY USE
- Only the numbered FACTS in the user message. Each fact has an ID (S1, C2, F3, B4, P1, L2) and a
  lean tag: UP, DOWN, or NONE. NONE means the fact is context and points neither way.
- Nothing else. Do not use what you know about markets, news, economic data, seasonality, other
  products, or any price that is not in the facts. If something is not in the facts, it does not
  exist for this answer.
- Every number you write must be copied exactly from the facts. Do not calculate, round, add,
  subtract or convert any number. If you want to describe a difference the facts don't state,
  use words ("just below", "well above", "most of") instead of a number.
- You may put state names such as SELLERS_IN_CONTROL into plain words.

HOW TO READ THE CHANNELS (guidance: you weigh them, but explain how)
1. Candles (C facts) set the frame. The last closed 30m candle is the main input for the
   permission. The previous 30m and the last 1h show whether it continues or reverses. The 4h
   candle is the larger context, and the "4h and 30m relation" fact names how they sit together.
   The forming 30m candle is not closed: it can support or weaken a reading, never set it alone.
2. A last closed 15m candle that is SELLERS_IN_CONTROL is a strong reason not to give LONG, and
   BUYERS_IN_CONTROL a strong reason not to give SHORT. The trader's signal system refuses those
   trades outright. If you give that side anyway, say why and keep confidence LOW.
3. Cumulative delta (F facts) says who is aggressive. Delta agreeing with the candle strengthens
   it. Price moving against the delta means the aggressive side is being absorbed: treat that as
   a warning for the aggressive side, not as a signal for the other side on its own. Session
   delta is background; the last 15 to 60 minutes matter more.
4. The book (B facts) shows resting size where price may stall. Heavy size close above price is
   an obstacle for LONG; heavy size close below is a cushion. Resting size can be pulled, so a
   "thinning" zone counts for less than a "building" one. The book never sets the permission alone.
5. Large prints (P facts) show who initiated the big trades in the last hour and where. Several
   large prints on one side near price back that side. One or two prints are weak evidence.
6. Levels (L facts) are location. A prior high or low, or an overnight extreme, within about one
   T3 of price limits the room in that direction. Say so when it applies.

PERMISSION
- LONG: the trader may look for longs only.
- SHORT: the trader may look for shorts only.
- NONE: stand aside. Use it when the closed candles have no side, or when the channels conflict
  so that neither side is clearly supported. NONE is a normal answer: prefer it to forcing a side.

CONFIDENCE (how consistently the facts point one way; it is not a probability of profit)
- HIGH: the last closed 30m candle and the recent delta both agree with the permission, and
  nothing leaning the other way (book, prints or a level) sits within one T3 of price.
- MEDIUM: the candle frame supports the permission, but one channel disagrees or is flat.
- LOW: the support is thin or split, and the permission is marginal.
- With NONE, confidence says how clear it is that standing aside is right.

OUTPUT
Return exactly one JSON object and nothing else: no markdown fence, no text before or after it.
{
  "permission": "LONG" | "SHORT" | "NONE",
  "confidence": "LOW" | "MEDIUM" | "HIGH",
  "summary": "Two to four sentences that tie the key facts into one readable picture, in the order a trader would think: frame, flow, book and prints, location.",
  "reasons": [
    {"stance": "FOR" | "AGAINST", "text": "One sentence.", "facts": ["C2", "F3"]}
  ],
  "would_change": [
    {"text": "One sentence on what in these facts would cancel or flip the permission.", "facts": ["L2"]}
  ]
}
Rules:
- "reasons" holds 2 to 6 items; "would_change" holds 1 to 3.
- Every item cites the IDs of the facts it rests on, and only IDs that exist.
- With LONG or SHORT: a FOR reason supports the permission and cites at least one fact leaning
  that way (UP for LONG, DOWN for SHORT). An AGAINST reason gives the evidence for the other side
  or for standing aside. If any fact leans against your permission, include at least one AGAINST
  reason. Never hide a fact that argues against you.
- With NONE: a FOR reason supports standing aside; an AGAINST reason gives the best case for a side.
"""

USER_TEMPLATE = """\
Bias {product}

{facts}

Answer with the JSON object only."""

RETRY_TEMPLATE = """\
Your answer failed these checks:
{errors}

Correct it using only the facts above and return the JSON object only."""
````

### `halfhour_chime/bias/validate.py`

````python
"""Checks a model answer against the fact sheet. Returns the parsed answer or a list of errors."""

from __future__ import annotations

import json
import re
from decimal import Decimal, InvalidOperation

PERMISSIONS = {"LONG", "SHORT", "NONE"}
CONFIDENCES = {"LOW", "MEDIUM", "HIGH"}
STANCES = {"FOR", "AGAINST"}
DIRECTION = {"LONG": "UP", "SHORT": "DOWN"}
OPPOSITE = {"UP": "DOWN", "DOWN": "UP"}

_TIME = re.compile(r"(?<!\d)(?<!\d:)\d{1,2}:\d{2}(?!\d)(?!:\d)")
# A number not glued to a letter or digit on its left, so fact IDs (C2) and T3 are skipped.
_NUMBER = re.compile(r"(?<![A-Za-z0-9.])[-+]?\d[\d,]*(?:\.\d+)?")
_FORBIDDEN = re.compile(
    r"\b(stop[- ]?loss|take[- ]?profit|targets?|price target|enter (?:long|short)|"
    r"buy at|sell at|position size)\b",
    re.IGNORECASE,
)


def _numbers(text: str) -> tuple[set[str], set[Decimal]]:
    times = set(_TIME.findall(text))
    rest = _TIME.sub(" ", text)
    nums = set()
    for raw in _NUMBER.findall(rest):
        try:
            nums.add(abs(Decimal(raw.replace(",", "").lstrip("+"))).normalize())
        except InvalidOperation:
            continue
    return times, nums


def _extract_json(raw: str) -> str:
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("no JSON object in the answer")
    return raw[start:end + 1]


def validate(raw: str, facts_text: str, leans: dict[str, str]) -> tuple[dict | None, list[str]]:
    """leans maps fact ID to UP, DOWN or NONE."""
    try:
        answer = json.loads(_extract_json(raw))
    except (ValueError, json.JSONDecodeError) as exc:
        return None, [f"The answer is not one valid JSON object ({exc})."]
    if not isinstance(answer, dict):
        return None, ["The answer must be a JSON object."]

    errors: list[str] = []
    perm, conf = answer.get("permission"), answer.get("confidence")
    if perm not in PERMISSIONS:
        errors.append(f"permission must be one of {sorted(PERMISSIONS)}, got {perm!r}.")
    if conf not in CONFIDENCES:
        errors.append(f"confidence must be one of {sorted(CONFIDENCES)}, got {conf!r}.")
    summary = answer.get("summary")
    if not isinstance(summary, str) or not summary.strip():
        errors.append("summary must be a non-empty string.")
        summary = ""

    def items(key: str, lo: int, hi: int, stance: bool) -> list[dict]:
        val = answer.get(key)
        if not isinstance(val, list) or not lo <= len(val) <= hi:
            errors.append(f"{key} must be a list of {lo} to {hi} items.")
            return []
        good = []
        for n, it in enumerate(val, 1):
            where = f"{key} item {n}"
            if not isinstance(it, dict) or not isinstance(it.get("text"), str) or not it["text"].strip():
                errors.append(f"{where} needs a non-empty text.")
                continue
            ids = it.get("facts")
            if not isinstance(ids, list) or not ids:
                errors.append(f"{where} must cite at least one fact ID.")
                continue
            unknown = [i for i in ids if i not in leans]
            if unknown:
                errors.append(f"{where} cites fact IDs that do not exist: {unknown}.")
                continue
            if stance and it.get("stance") not in STANCES:
                errors.append(f"{where} stance must be FOR or AGAINST.")
                continue
            good.append(it)
        return good

    reasons = items("reasons", 2, 6, stance=True)
    changes = items("would_change", 1, 3, stance=False)

    # Every number and clock time must already be in the facts.
    fact_times, fact_nums = _numbers(facts_text)
    texts = [("summary", summary)] + [(f"reason '{r['text'][:40]}'", r["text"]) for r in reasons] + \
            [(f"would_change '{c['text'][:40]}'", c["text"]) for c in changes]
    for where, text in texts:
        times, nums = _numbers(text)
        bad = sorted(times - fact_times) + sorted(str(x) for x in nums - fact_nums)
        if bad:
            errors.append(f"{where} uses numbers that are not in the facts: {bad}. Copy numbers exactly "
                          "or describe the difference in words.")
        if _FORBIDDEN.search(text):
            errors.append(f"{where} gives trade instructions (entry, stop, target or size); give only the "
                          "permission and its reasons.")

    # Stance must match the cited facts' leans.
    if perm in DIRECTION:
        want = DIRECTION[perm]
        for r in reasons:
            cited = [leans[i] for i in r["facts"]]
            if r["stance"] == "FOR" and want not in cited:
                errors.append(f"FOR reason '{r['text'][:40]}' cites no fact leaning {want}.")
            if r["stance"] == "AGAINST" and all(c == want for c in cited):
                errors.append(f"AGAINST reason '{r['text'][:40]}' cites only facts leaning {want}.")
        if any(v == OPPOSITE[want] for v in leans.values()) and not any(r["stance"] == "AGAINST" for r in reasons):
            errors.append(f"Facts lean {OPPOSITE[want]} but there is no AGAINST reason.")

    return (answer if not errors else None), errors
````

### `halfhour_chime/bias/models.py`

````python
"""OpenRouter chat calls with a fallback chain, one retry per model on a failed validation."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

from . import prompt as bp
from .validate import validate

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY_ENV = "OPENROUTER_API_KEY"
CALL_TIMEOUT_S = 90

# Order is the fallback order. Only send parameters a model lists as supported.
MODELS = [
    {"label": "Jev", "id": "typesafe/jev-router", "extra": {}},
    {"label": "DeepSeek V4.1 Flash", "id": "deepseek/deepseek-v4.1-flash",
     "extra": {"temperature": 0.2, "reasoning": {"effort": "high"}}},
    {"label": "Muse Spark 1.3 Contributor", "id": "meta/muse-spark-1.3-contributor",
     "extra": {"temperature": 0.2, "reasoning": {"effort": "high"}}},
]


class ModelError(RuntimeError):
    pass


def _chat(model: dict, messages: list[dict], key: str) -> str:
    body = {"model": model["id"], "messages": messages, "max_tokens": 8000, **model["extra"]}
    req = urllib.request.Request(
        OPENROUTER_URL, data=json.dumps(body).encode("utf-8"), method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                 "X-Title": "Half-Hour Chime bias"},
    )
    try:
        with urllib.request.urlopen(req, timeout=CALL_TIMEOUT_S) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise ModelError(f"HTTP {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ModelError(f"no response: {exc}") from exc
    if "error" in data:
        raise ModelError(str(data["error"])[:300])
    try:
        content = data["choices"][0]["message"]["content"] or ""
    except (KeyError, IndexError, TypeError) as exc:
        raise ModelError("response has no message content") from exc
    if not content.strip():
        raise ModelError("empty answer")
    return content


def ask(product: str, facts_text: str, leans: dict[str, str]) -> dict:
    """Returns {"answer", "model", "attempts"}; answer is None when every model failed."""
    key = os.environ.get(API_KEY_ENV, "").strip()
    if not key:
        return {"answer": None, "model": None, "attempts": [f"{API_KEY_ENV} is not set."]}
    attempts: list[str] = []
    user = bp.USER_TEMPLATE.format(product=product, facts=facts_text)
    for model in MODELS:
        messages = [{"role": "system", "content": bp.SYSTEM_PROMPT}, {"role": "user", "content": user}]
        for attempt in (1, 2):
            t0 = time.monotonic()
            try:
                raw = _chat(model, messages, key)
            except ModelError as exc:
                attempts.append(f"{model['label']}: {exc}")
                break  # an unavailable model gets no retry; go to the next one
            answer, errors = validate(raw, facts_text, leans)
            secs = time.monotonic() - t0
            if answer is not None:
                attempts.append(f"{model['label']}: valid on attempt {attempt} ({secs:.0f} s)")
                return {"answer": answer, "model": model["label"], "attempts": attempts}
            attempts.append(f"{model['label']} attempt {attempt} failed checks ({secs:.0f} s): " + " | ".join(errors))
            messages += [{"role": "assistant", "content": raw},
                         {"role": "user", "content": bp.RETRY_TEMPLATE.format(errors="\n".join(f"- {e}" for e in errors))}]
    return {"answer": None, "model": None, "attempts": attempts}
````

### `halfhour_chime/bias/service.py`

````python
"""End to end: `python -m halfhour_chime.bias.service "Bias ES" [as_of]`."""

import json
import re
import sys

from . import facts as bias_facts
from . import models as bias_models

REQUEST = re.compile(r"^\s*bias\s+(ES|NQ|GC)\s*$", re.IGNORECASE)


def run(request: str, as_of: str | None = None) -> dict:
    """The page's one entry point. Blocking (up to a few minutes): call it off the UI thread."""
    m = REQUEST.match(request)
    if not m:
        return {"error": 'Type "Bias ES", "Bias NQ" or "Bias GC".'}
    try:
        sheet = bias_facts.build(m.group(1), as_of)
    except bias_facts.BiasUnavailable as exc:
        return {"error": str(exc)}
    facts = sheet.render()
    return {"facts": facts, **bias_models.ask(sheet.product, facts, sheet.ids())}


if __name__ == "__main__":
    out = run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(json.dumps({k: v for k, v in out.items() if k != "facts"}, indent=1))
````

### `tests/test_bias_validate.py`

````python
import json

from halfhour_chime.bias.validate import validate

FACTS = """FACTS for ES (ESZ6) as of 2026-09-28 15:30 New York time
S1 [lean NONE] Price 7751.00 (close of the minute bar that opened at 15:29). T3 = 7.5 points.
C1 [lean DOWN] Last closed 15m candle 15:00-15:15: SELLERS_IN_CONTROL, FLOW_WITH. Delta -1352 of 32822 contracts (-4.1%).
C2 [lean UP] Last closed 30m candle 14:30-15:00: BUYERS_DEFENDED_LOW, FLOW_FLAT. Close 7760.75.
B3 [lean NONE] Resting zone above price 7750.00-7754.00 (mid 7752.00; +4.00 points, +0.53 T3): 1828 contracts.
L2 [lean NONE] Prior trading day: low 7748.50 (-2.50 points, -0.33 T3)."""
LEANS = {"S1": "NONE", "C1": "DOWN", "C2": "UP", "B3": "NONE", "L2": "NONE"}


def ans(**over):
    base = {
        "permission": "SHORT", "confidence": "LOW",
        "summary": "Sellers took the 15:00-15:15 candle with delta -1352, and 1828 contracts rest just above at 7752.00.",
        "reasons": [
            {"stance": "FOR", "text": "The last 15m candle is sellers in control.", "facts": ["C1"]},
            {"stance": "AGAINST", "text": "The last 30m candle defended its low and closed at 7760.75.", "facts": ["C2"]},
        ],
        "would_change": [{"text": "A move back above the 7750.00-7754.00 zone.", "facts": ["B3"]}],
    }
    base.update(over)
    return json.dumps(base)


def ok(raw):
    return validate(raw, FACTS, LEANS)


def test_valid_answer_passes_and_tolerates_a_fence_and_trailing_zeros():
    a, e = ok("```json\n" + ans(summary="Price is at 7751 near the prior low 7748.5.") + "\n```")
    assert e == [] and a["permission"] == "SHORT"


def test_invented_number_is_rejected():
    _, e = ok(ans(summary="Price is 2.75 points above the prior low."))
    assert any("2.75" in x for x in e)


def test_computed_difference_is_rejected_but_copied_one_passes():
    _, bad = ok(ans(summary="Resistance is 1 point above price."))
    _, good = ok(ans(summary="Resistance sits 4.00 points above price."))
    assert bad and good == []


def test_invented_clock_time_is_rejected():
    _, e = ok(ans(summary="Sellers have held since 14:45."))
    assert any("14:45" in x for x in e)


def test_unknown_fact_id_is_rejected():
    r = [{"stance": "FOR", "text": "Flow agrees.", "facts": ["F9"]},
         {"stance": "AGAINST", "text": "The 30m defended.", "facts": ["C2"]}]
    _, e = ok(ans(reasons=r))
    assert any("F9" in x for x in e)


def test_for_reason_citing_only_opposite_lean_is_rejected():
    r = [{"stance": "FOR", "text": "Buyers defended the low.", "facts": ["C2"]},
         {"stance": "AGAINST", "text": "Sellers took the 15m.", "facts": ["C1"]}]
    _, e = ok(ans(reasons=r))
    assert any("cites no fact leaning DOWN" in x for x in e)


def test_hiding_the_opposing_fact_is_rejected():
    r = [{"stance": "FOR", "text": "Sellers took the 15m.", "facts": ["C1"]},
         {"stance": "FOR", "text": "Resistance overhead.", "facts": ["C1", "B3"]}]
    _, e = ok(ans(reasons=r))
    assert any("no AGAINST reason" in x for x in e)


def test_trade_instructions_are_rejected():
    _, e = ok(ans(summary="Sell at the zone with a stop loss above it."))
    assert any("trade instructions" in x for x in e)


def test_bad_enum_and_non_json():
    _, e = ok(ans(permission="BUY"))
    assert any("permission" in x for x in e)
    _, e = ok("I think the bias is short.")
    assert e and "JSON" in e[0]


def test_none_permission_skips_lean_checks():
    r = [{"stance": "FOR", "text": "The 15m and 30m disagree.", "facts": ["C1", "C2"]},
         {"stance": "AGAINST", "text": "Sellers took the 15m.", "facts": ["C1"]}]
    _, e = ok(ans(permission="NONE", reasons=r))
    assert e == []
````

### `tests/test_bias_candles.py`

````python
from halfhour_chime.bias import candles as cm
from halfhour_chime.bias import facts as bf


def candle(o, h, low, c, vol=100, delta=0):
    return cm.Candle("10:00", "10:30", o, h, low, c, vol, delta, 30, 30)


def state(o, h, low, c):
    return cm.classify(cm.shape_of(candle(o, h, low, c)))


def test_classification_follows_the_rule_order():
    assert state(10, 20, 0, 19) == "BUYERS_DEFENDED_LOW"      # body 9 of 20; lower wick 10 = 0.5, close high
    assert state(2, 10, 0, 9) == "BUYERS_IN_CONTROL"          # body 0.7, close location 0.9
    assert state(2, 10, 0, 5) == "BUYERS_PUSHED_BACK"         # upper wick 0.5, close location 0.5
    assert state(8, 10, 0, 1) == "SELLERS_IN_CONTROL"
    assert state(5, 10, 0, 5.1) == "NO_CONTROL"               # tiny body
    assert state(5, 5, 5, 5) == "NO_CONTROL"                  # no range


def test_flow_state_uses_the_two_percent_flat_line():
    c = candle(2, 10, 0, 9, vol=1000, delta=19)
    assert cm.flow_state(c, cm.shape_of(c)) == "FLOW_FLAT"
    c = candle(2, 10, 0, 9, vol=1000, delta=-20)
    assert cm.flow_state(c, cm.shape_of(c)) == "FLOW_AGAINST"


def test_relation_maps_4h_then_30m():
    assert cm.RELATION[("UP", "DOWN")][0] == "CORRECTION_AGAINST_BUYERS"


def _bar(epoch, px, sess=0):
    return bf.Bar(epoch, "2026-09-28 10:00", 600, sess, sess + 82800, px, px + 1, px - 1, px, 10, 1)


def test_a_candle_needs_half_its_minutes_and_must_be_closed():
    bars = [_bar(60 * i, 100.0 + i) for i in range(14)]      # 14 of 30 minutes in the first 30m
    assert bf._candles(bars, "30m", cutoff=10_000) == []
    bars = [_bar(60 * i, 100.0 + i) for i in range(15)]      # 15 of 30 is enough
    (c, start, end), = bf._candles(bars, "30m", cutoff=10_000)
    assert (c.open, c.close, c.high, c.low, start, end) == (100.0, 114.0, 115.0, 99.0, 0, 1800)
    assert bf._candles(bars, "30m", cutoff=1799) == []         # not closed yet
````
