# UOA enablement — mechanical build sheet (5 commits)

**For the implementer (Opus 4.8 high).** Repo: `C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal`,
branch `symbol-agnostic` (verified at `a9bcf7e`). This sheet de-golds the ES/NQ CME options-on-futures
UOA tap (council findings B1a/B1b/B1c/B1d + new E1/E2 exchange-scoped wildcards), adds equity expiry
resolution for seeder replay (B3), stamps recorder options rows from the active spec (B2), lands the
C/D minors, then flips `features.uoa: true` for ES/NQ (`mode: observe` UNCHANGED — every outbound
Telegram send still chokes; persistence continues by design). Every design decision is already made —
including the operator decisions of 2026-07-11 (Q1: DRAFT expiry rules as specified below; Q2: single
15:00 America/Chicago walltime for ALL ES/NQ option families, flagged in comments; Q3: E1+E2 in, GC
grammar-hardening deferred). **Do not redesign anything. Apply the edits below verbatim, in order.**

## Global invariants (read before Commit 1)

1. **Edit protocol.** Every edit gives an `OLD:` block that must match the file **byte-exactly**
   (whitespace included) and a `NEW:` block that replaces it. Line numbers in headings are
   orientation only — match on the OLD text. If an OLD block is not found exactly once,
   **STOP-ON-GAP**: do not improvise; report the file + edit ID.
2. **Test rule.** ALWAYS `PYTHONPATH=src python -m pytest …` from the repo root (editable install
   points at a sibling repo; PYTHONPATH=src overrides it). The full suite is **NOT green**
   (~135 pre-existing failures — `tasks/baseline-tests.txt`); every gate means "zero NET-NEW
   failures vs the pre-flight set", never "all green".
3. **GC byte-identity.** Every de-gold is default-preserving: new kwargs default to `None` → GC
   objects; the wildcard narrowing to `*.COMEX` delivers the byte-identical stream GC receives
   today (the bridge only publishes COMEX prints for GC); recorder underlying GC == 'GC' (env
   default); D-items are log/comment-only. The GC pins named in each commit's gate
   (`tests/options/test_expiry_walltime.py`, `tests/options/test_nats_options_status.py`,
   `tests/test_nats_options_feed_sprint.py`, `tests/test_config_golden_snapshot.py`,
   `tests/ai/test_wp4_prompt_byte_identity.py`) must not change status. **STOP if any golden /
   byte-identity test changes status.**
4. **It is SATURDAY 2026-07-11 — market CLOSED.** No live discovery/probe/NATS/DB is possible or
   permitted. All gates are OFFLINE (unit/integration + failure-set diff). The empirical
   soak-lock (diff computed vs real discovery expirations), the live discovery audit, and every
   other live check are **Monday OPERATOR steps** documented in Commit 5 — they are NOT code
   gates and you must not attempt them.
5. **Zero bridge changes.** `services/rithmic-bridge` is deliberately untouched (the two-lane
   `list_options` contract already serves ES/NQ). If any edit seems to require a bridge change,
   **STOP-ON-GAP**.
6. **Commit style.** Clean human commit messages exactly as given. NO `Co-Authored-By`, NO
   AI-attribution footers (user's global instruction).
7. **Ruff.** `PYTHONPATH=src python -m ruff check src/booksmart` currently reports exactly one
   pre-existing `F841` (see `tasks/baseline-ruff.txt`). Any NEW violation introduced by your edit
   must be fixed before committing.

## Step 0 — pre-flight (before any edit)

```bash
cd "/c/Users/Tatenda Bwerinofa/Projects/booksmart-terminal"
git rev-parse --abbrev-ref HEAD        # MUST print: symbol-agnostic  (else STOP)
git status --porcelain | grep -v '^??' # MUST print nothing (tracked tree clean; else STOP)
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 \
  | grep -E '^(FAILED|ERROR) ' | awk '{print $1, $2}' | sort -u > /tmp/uoa-preflight.txt
comm -13 <(sort -u tasks/baseline-tests.txt) /tmp/uoa-preflight.txt
```

The `comm` output is the pre-existing drift vs the recorded baseline. Expected: empty. If
non-empty, record the lines in your final summary; **/tmp/uoa-preflight.txt is the EFFECTIVE
baseline for every gate below.** STOP-ON-GAP only if the drift touches any file this sheet edits
(`tests/options/`, `tests/test_nats_options_feed_sprint.py`, `tests/test_wp10_fix_b_esnq.py`,
`tests/test_active_instrument_routing.py`, `tests/integration/test_wp8_boot_smoke.py`,
`tests/test_monitoring*`).

**Full-suite diff gate (run at EVERY commit, N = commit number):**

```bash
PYTHONPATH=src python -m pytest tests -q --tb=no --continue-on-collection-errors 2>&1 \
  | grep -E '^(FAILED|ERROR) ' | awk '{print $1, $2}' | sort -u > /tmp/uoa-commitN.txt
comm -13 /tmp/uoa-preflight.txt /tmp/uoa-commitN.txt   # MUST print NOTHING
```

(Disappearing failures are fine; `comm -13` shows only net-new. Any net-new line ⇒ STOP, fix or
revert before committing.)

---

# Commit 1 — De-gold the CME UOA tap: product calendar/hours/discovery/settlement + exchange-scoped wildcard

Items: B1c-thread, B1a-discovery-codes, B1b-settlement, B1d-B4-hours, E1-wildcard-scope + tests.

## E1.1 `src/booksmart/products/base.py` — add discovery + settlement strategy methods

Append to `EquityIndexOptionSymbology`, directly after `_week_of` (the class currently ends there).

OLD:
```python
    @staticmethod
    def _week_of(product: str) -> int | None:
        """Week number carried by a weekly/daily root (``EW2``→2, ``QN3``→3,
        ``E1A``→1); ``None`` for a rootful weekly with no week digit (``EW``)."""
        for ch in product:
            if ch.isdigit():
                return int(ch)
        return None
```

NEW:
```python
    @staticmethod
    def _week_of(product: str) -> int | None:
        """Week number carried by a weekly/daily root (``EW2``→2, ``QN3``→3,
        ``E1A``→1); ``None`` for a rootful weekly with no week digit (``EW``)."""
        for ch in product:
            if ch.isdigit():
                return int(ch)
        return None

    # Reverse month map for code emission (explicit literal — no comprehension
    # over the ClassVar inside the class body).
    _NUM_TO_MONTH_CODE: ClassVar[dict[int, str]] = {
        1: "F", 2: "G", 3: "H", 4: "J", 5: "K", 6: "M",
        7: "N", 8: "Q", 9: "U", 10: "V", 11: "X", 12: "Z",
    }

    def candidate_monthly_contracts(self, calendar, today: date) -> list[str]:
        """Monthly option codes to seed bridge discovery (council B1a de-gold).

        For each monthly root: the FIRST TWO calendar months whose
        holiday-adjusted third Friday (``calendar.calculate_expiry`` — walks
        back off holidays, Juneteenth-correct) is on/after ``today`` — the
        equity mirror of GC's [resolved, next] OG pair. ES/NQ monthlies list
        SERIAL + quarterly months, so codes come from the option-expiry walk,
        NOT the quarterly futures chain (a naive root+contract-month emission
        would emit ESU6/ESZ6 and skip the serials ESN6/ESQ6). Discovered via
        ``getattr`` by ``NatsOptionsFeed._candidate_option_contracts``; GC's
        symbology has no such method, so the GC feed keeps its OG derivation.
        """
        codes: list[str] = []
        for root in sorted(self._monthly):
            year, month, found = today.year, today.month, 0
            while found < 2:
                month_code = self._NUM_TO_MONTH_CODE[month]
                if calendar.calculate_expiry(month_code, year) >= today:
                    codes.append(f"{root}{month_code}{year % 10}")
                    found += 1
                month += 1
                if month > 12:
                    month, year = 1, year + 1
        return codes

    def settlement_contract(self, root: str, expiry: datetime, calendar) -> str:
        """The futures contract an option chain settles into (council B1b).

        Monthly roots settle into the first quarterly future expiring ON/after
        the option — inclusive ``>=`` via ``get_front_month(expiry - 1 day)``
        (equity FND == expiry, and ``get_front_month`` keeps a contract while
        ``as_of < FND``): the quarterly ESU6 option settles the SAME-day-expiring
        ESU6 future; serials like ESN6 land on the next quarterly (no July
        future exists). Weekly/daily/EOM roots settle STRICTLY after —
        ``get_front_month(expiry)`` skips a future expiring the same date
        (EW3U6, 2026-09-18 → ESZ6; EWU6, 2026-09-30 → ESZ6). DRAFT expiry-week
        rule (operator decision 2026-07-11): soak-validated at market open — a
        root family that never streams means this family's rule must flip
        (OPERATOR-TODO §B). Discovered via ``getattr`` by
        ``NatsOptionsFeed._underlying_for_root``; GC keeps its OG embed logic.
        """
        product = root[:-2]
        if product in self._monthly:
            return calendar.get_front_month(expiry.date() - timedelta(days=1)).symbol
        return calendar.get_front_month(expiry.date()).symbol
```

(`date`, `datetime`, `timedelta`, `ClassVar` are already imported at the top of `base.py` — add
no imports.)

## E1.2 `src/booksmart/options/feeds/nats_options_feed.py` — delete the module-level GC hours gate (B1d)

OLD:
```python
logger = logging.getLogger(__name__)


def _market_open() -> bool:
    """GC options market-hours gate — delegates to the GC product spec."""
    return GC.market_hours.is_open()


# NormalizedTick MessagePack integer keys (matches C# NormalizedTick.cs)
```

NEW:
```python
logger = logging.getLogger(__name__)


# NormalizedTick MessagePack integer keys (matches C# NormalizedTick.cs)
```

## E1.3 `src/booksmart/options/feeds/nats_options_feed.py` — `__init__` gains `calendar` / `market_hours` (B1c)

OLD:
```python
    def __init__(
        self,
        config: RithmicOptionsConfig | None = None,
        *,
        shared_nats_client: NatsClient | None = None,
        nats_url: str | None = None,
        status_callback: Callable[[bool, str], None] | None = None,
        symbology=None,
        contract_multiplier: int = 100,
        spot_fallback: float | None = None,
    ) -> None:
```

NEW:
```python
    def __init__(
        self,
        config: RithmicOptionsConfig | None = None,
        *,
        shared_nats_client: NatsClient | None = None,
        nats_url: str | None = None,
        status_callback: Callable[[bool, str], None] | None = None,
        symbology=None,
        contract_multiplier: int = 100,
        spot_fallback: float | None = None,
        calendar=None,
        market_hours=None,
    ) -> None:
```

## E1.4 `src/booksmart/options/feeds/nats_options_feed.py` — keep the whole symbology object (B1c)

OLD:
```python
        # Option-symbol grammar (WP7b symbology injection). A ``symbology`` object
        # exposes ``.parse(symbol) -> dict | None`` (the WP1c ``GCOptionSymbology``
        # pattern). ``None`` binds the module-level GC ``parse_option_symbol`` — so
        # the GC/OIC feed stays byte-identical AND pays no extra call layer. The
        # ES/NQ UOA tap passes its spec symbology so CME symbols parse.
        self._parse_symbol = symbology.parse if symbology is not None else parse_option_symbol
```

NEW:
```python
        # Option-symbol grammar (WP7b symbology injection). A ``symbology`` object
        # exposes ``.parse(symbol) -> dict | None`` (the WP1c ``GCOptionSymbology``
        # pattern). ``None`` binds the module-level GC ``parse_option_symbol`` — so
        # the GC/OIC feed stays byte-identical AND pays no extra call layer. The
        # ES/NQ UOA tap passes its spec symbology so CME symbols parse.
        # The whole object is also kept for B1a/B1b strategy discovery
        # (``candidate_monthly_contracts`` / ``settlement_contract`` via getattr);
        # ``None`` and GC symbology objects lack those methods → GC code paths.
        self._symbology = symbology
        self._parse_symbol = symbology.parse if symbology is not None else parse_option_symbol
```

## E1.5 `src/booksmart/options/feeds/nats_options_feed.py` — parameterize calendar + market hours (B1c/B1d)

OLD:
```python
        # GC contract calendar from the product spec (single source; the bare
        # ``GCContractCalendar()`` construction sites were replaced by this).
        # Used as the fallback for spot/underlying resolution when no
        # ActiveInstrumentProvider is injected.
        self._calendar = GC.calendar
```

NEW:
```python
        # Product contract calendar (B1c de-gold): threaded from the ACTIVE
        # ProductSpec by ``create_uoa_tap_feed``; ``None`` (GC / bare
        # construction) binds GC's calendar — byte-identical. Feeds the
        # discovery seed codes (B1a), settlement resolution (B1b) and the
        # spot/underlying fallback when no ActiveInstrumentProvider is injected.
        self._calendar = calendar if calendar is not None else GC.calendar
        # Product market hours (B1d de-gold): gates the discovery retry loop and
        # ``is_market_open()`` / FeedStatus, so an ES/NQ tap honors the
        # 16:15–16:30 ET equity halt + CME-equity holidays instead of GC's
        # COMEX hours. ``None`` binds GC hours — byte-identical.
        self._market_hours = market_hours if market_hours is not None else GC.market_hours
```

## E1.6 `src/booksmart/options/feeds/nats_options_feed.py` — `_underlying_for_root` strategy hook (B1b)

OLD:
```python
        if len(root) == 4:
            return "GC" + root[2:]
        monthly_after = [
```

NEW:
```python
        fn = getattr(self._symbology, "settlement_contract", None)
        if fn is not None:
            # Equity-index path (B1b): monthly options settle into the first
            # quarterly future expiring ON/after the option (inclusive); weekly/
            # daily/EOM strictly AFTER (equity FND == expiry). GC keeps the OG
            # embed / discovery-anchored logic below. NOTE: never read the
            # discovery payload's per-instrument ``underlying`` — the bridge
            # computes it as 'GC'+root[2:] (informational-only).
            return fn(root, expiry, self._calendar)
        if len(root) == 4:
            return "GC" + root[2:]
        monthly_after = [
```

## E1.7 `src/booksmart/options/feeds/nats_options_feed.py` — exchange-scoped wildcard helper (E1)

Insert a new method between `_underlying_for_root` and `_resolve_underlying_contract`.

OLD:
```python
        if monthly_after:
            return "GC" + min(monthly_after)[1][2:]
        return self._calendar.get_front_month(expiry.date()).symbol

    def _resolve_underlying_contract(self) -> str:
```

NEW:
```python
        if monthly_after:
            return "GC" + min(monthly_after)[1][2:]
        return self._calendar.get_front_month(expiry.date()).symbol

    def _wildcard_trade_subject(self) -> str:
        """Exchange-scoped wildcard for the UOA trade tap (E1).

        The bridge always publishes 5 tokens
        (``rithmic.options.trade.{token}.{exchange}`` — NatsPublisher.cs), so
        pinning the exchange token keeps GC's delivered stream byte-identical
        today (only COMEX prints exist) while preventing cross-exchange
        ingestion on the shared spine: GC's grammar ACCEPTS ES daily roots
        ('E1AN6 C4400' parses as a GC week-1 weekly), so an unscoped ``.>``
        would let a live GC process ingest CME prints into GC UOA the moment
        the bridge publishes ES/NQ options. ES↔NQ (both CME) cross-talk is
        dropped by each product's mutually-non-parsing symbology at unpack-CPU
        cost only.
        """
        return f"rithmic.options.trade.*.{self._config.exchange}"

    def _resolve_underlying_contract(self) -> str:
```

## E1.8 `src/booksmart/options/feeds/nats_options_feed.py` — use the scoped subject (E1)

OLD:
```python
        if self._wildcard_trade_sub is None:
            self._wildcard_trade_sub = await self._nc.subscribe(
                "rithmic.options.trade.>",
                cb=self._on_wildcard_option_trade,
                pending_msgs_limit=_OPTIONS_PENDING_MSGS_LIMIT,
                pending_bytes_limit=_OPTIONS_PENDING_BYTES_LIMIT,
            )
```

NEW:
```python
        if self._wildcard_trade_sub is None:
            self._wildcard_trade_sub = await self._nc.subscribe(
                self._wildcard_trade_subject(),
                cb=self._on_wildcard_option_trade,
                pending_msgs_limit=_OPTIONS_PENDING_MSGS_LIMIT,
                pending_bytes_limit=_OPTIONS_PENDING_BYTES_LIMIT,
            )
```

## E1.9 `src/booksmart/options/feeds/nats_options_feed.py` — `_candidate_option_contracts` strategy hook (B1a)

OLD:
```python
    def _candidate_option_contracts(self) -> list[str]:
        """Return candidate OG option contract codes for the front chain.

        Derived from the RESOLVED underlying futures contract (e.g. ``GCQ6`` ->
        ``OGQ6``) and its next chain contract, NOT from ``date.today()``: the
        calendar liquidity-rolls off a contract before its options settle, so a
        today-driven root would point discovery at a month the live monthly
        subscription no longer settles into. Serial-month OG codes are out of
        scope for now.
        """
        calendar = self._calendar
        contract_symbol = self._resolve_underlying_contract()
```

NEW:
```python
    def _candidate_option_contracts(self) -> list[str]:
        """Return candidate monthly option contract codes for the front chain.

        Equity-index path (B1a): the spec symbology emits the codes from its
        option-expiry walk (serial + quarterly — see
        ``EquityIndexOptionSymbology.candidate_monthly_contracts``), never the
        OG/GC contract-chain derivation below.

        GC path: derived from the RESOLVED underlying futures contract (e.g.
        ``GCQ6`` -> ``OGQ6``) and its next chain contract, NOT from
        ``date.today()``: the calendar liquidity-rolls off a contract before its
        options settle, so a today-driven root would point discovery at a month
        the live monthly subscription no longer settles into. Serial-month OG
        codes are out of scope for now.
        """
        fn = getattr(self._symbology, "candidate_monthly_contracts", None)
        if fn is not None:
            return fn(self._calendar, date.today())
        calendar = self._calendar
        contract_symbol = self._resolve_underlying_contract()
```

## E1.10 `src/booksmart/options/feeds/nats_options_feed.py` — retry gate reads instance hours (B1d)

OLD:
```python
            if not _market_open() or self._discovery_in_progress:
```

NEW:
```python
            if not self._market_hours.is_open() or self._discovery_in_progress:
```

## E1.11 `src/booksmart/options/feeds/nats_options_feed.py` — `is_market_open` reads instance hours (B1d)

OLD:
```python
    def is_market_open(self) -> bool:
        """Check if CME GC options market is open."""
        return _market_open()
```

NEW:
```python
    def is_market_open(self) -> bool:
        """Check if this feed's options market is open (instance market hours)."""
        return self._market_hours.is_open()
```

## E1.12 `src/booksmart/options/feeds/factory.py` — import `date`

OLD:
```python
import logging
import os
from typing import TYPE_CHECKING
```

NEW:
```python
import logging
import os
from datetime import date
from typing import TYPE_CHECKING
```

## E1.13 `src/booksmart/options/feeds/factory.py` — `create_uoa_tap_feed` signature + docstring

OLD:
```python
def create_uoa_tap_feed(
    *,
    uoa_source,
    contract_multiplier: int,
    spot_stale_seconds: float,
    nats_url: str | None = None,
    strike_band_dollars: float | None = None,
    max_days_to_expiry: int | None = None,
    weekly_max_days_to_expiry: int | None = None,
    spot_fallback: float | None = None,
):
```

NEW:
```python
def create_uoa_tap_feed(
    *,
    uoa_source,
    contract_multiplier: int,
    spot_stale_seconds: float,
    nats_url: str | None = None,
    strike_band_dollars: float | None = None,
    max_days_to_expiry: int | None = None,
    weekly_max_days_to_expiry: int | None = None,
    spot_fallback: float | None = None,
    calendar=None,
    market_hours=None,
):
```

## E1.14 `src/booksmart/options/feeds/factory.py` — docstring paragraph (B1c/B1d)

OLD:
```python
    The ``options_policy`` trio (``strike_band_dollars`` /
    ``max_days_to_expiry`` / ``weekly_max_days_to_expiry``) is threaded from the
    active product's analysis template (council #3): without it the discovery
    filter kept GC's 200/75/14 band instead of NQ's 1200/45/14. ``None`` leaves
    the GC dataclass default in place.
    """
```

NEW:
```python
    The ``options_policy`` trio (``strike_band_dollars`` /
    ``max_days_to_expiry`` / ``weekly_max_days_to_expiry``) is threaded from the
    active product's analysis template (council #3): without it the discovery
    filter kept GC's 200/75/14 band instead of NQ's 1200/45/14. ``None`` leaves
    the GC dataclass default in place.

    ``calendar`` / ``market_hours`` (council B1c/B1d): the ACTIVE product's
    contract calendar + market hours, threaded into the feed so discovery seed
    codes, settlement resolution, the discovery-retry gate and FeedStatus are
    product-true. ``calendar`` also pins the discovery-fallback contract
    (``RITHMIC_OPTIONS_UNDERLYING_CONTRACT`` alias, init beats env) to the
    product front month so a provider failure can never resolve a GOLD
    contract. ``None`` (bare/test construction) keeps the GC defaults —
    byte-identical.
    """
```

## E1.15 `src/booksmart/options/feeds/factory.py` — fallback contract + pass-through (B1c)

OLD:
```python
    if strike_band_dollars is not None:
        config_kwargs["strike_band_dollars"] = strike_band_dollars
    if max_days_to_expiry is not None:
        config_kwargs["max_days_to_expiry"] = max_days_to_expiry
    if weekly_max_days_to_expiry is not None:
        config_kwargs["weekly_max_days_to_expiry"] = weekly_max_days_to_expiry
    tap_config = RithmicOptionsConfig(**config_kwargs)
    resolved_url = nats_url or os.getenv("NATS_URL", "").strip() or "nats://nats:4222"
    return NatsOptionsFeed(
        config=tap_config,
        nats_url=resolved_url,
        symbology=uoa_source.symbology,
        contract_multiplier=contract_multiplier,
        spot_fallback=spot_fallback,
    )
```

NEW:
```python
    if strike_band_dollars is not None:
        config_kwargs["strike_band_dollars"] = strike_band_dollars
    if max_days_to_expiry is not None:
        config_kwargs["max_days_to_expiry"] = max_days_to_expiry
    if weekly_max_days_to_expiry is not None:
        config_kwargs["weekly_max_days_to_expiry"] = weekly_max_days_to_expiry
    if calendar is not None:
        # B1c: bind the discovery-fallback contract to the ACTIVE product's
        # front month under the field's validation_alias (init kwargs beat
        # env), so ``_resolve_underlying_contract``'s provider-failure fallback
        # can never resolve a GOLD contract.
        config_kwargs["RITHMIC_OPTIONS_UNDERLYING_CONTRACT"] = calendar.get_front_month(
            date.today()
        ).symbol
    tap_config = RithmicOptionsConfig(**config_kwargs)
    resolved_url = nats_url or os.getenv("NATS_URL", "").strip() or "nats://nats:4222"
    return NatsOptionsFeed(
        config=tap_config,
        nats_url=resolved_url,
        symbology=uoa_source.symbology,
        contract_multiplier=contract_multiplier,
        spot_fallback=spot_fallback,
        calendar=calendar,
        market_hours=market_hours,
    )
```

## E1.16 `src/booksmart/main.py` — thread calendar + hours into the tap (B1c)

OLD:
```python
        uoa_tap_feed = create_uoa_tap_feed(
            uoa_source=_opt_arm.uoa_source,
            contract_multiplier=product_spec.contract_multiplier,
            spot_stale_seconds=options_settings.spot_stale_seconds,
            nats_url=(nats_config.url if nats_config is not None else None),
            strike_band_dollars=(_pol.strike_band_dollars if _pol is not None else None),
            max_days_to_expiry=(_pol.max_days_to_expiry if _pol is not None else None),
            weekly_max_days_to_expiry=(
                _pol.weekly_max_days_to_expiry if _pol is not None else None
            ),
            # Seed the tap's spot fallback from the active product's reference_price
            # (Fable minor b) so a pre-live ES/NQ tap uses ~7550 / ~29950, not GC.
            spot_fallback=product_spec.reference_price,
        )
```

NEW:
```python
        uoa_tap_feed = create_uoa_tap_feed(
            uoa_source=_opt_arm.uoa_source,
            contract_multiplier=product_spec.contract_multiplier,
            spot_stale_seconds=options_settings.spot_stale_seconds,
            nats_url=(nats_config.url if nats_config is not None else None),
            strike_band_dollars=(_pol.strike_band_dollars if _pol is not None else None),
            max_days_to_expiry=(_pol.max_days_to_expiry if _pol is not None else None),
            weekly_max_days_to_expiry=(
                _pol.weekly_max_days_to_expiry if _pol is not None else None
            ),
            # Seed the tap's spot fallback from the active product's reference_price
            # (Fable minor b) so a pre-live ES/NQ tap uses ~7550 / ~29950, not GC.
            spot_fallback=product_spec.reference_price,
            # De-gold (council B1c/B1d): the tap runs on the ACTIVE product's
            # contract calendar + market hours, not the GC defaults baked into
            # NatsOptionsFeed for bare construction.
            calendar=product_spec.calendar,
            market_hours=product_spec.market_hours,
        )
```

## E1.17 `tests/test_nats_options_feed_sprint.py` — import `SimpleNamespace`

OLD:
```python
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock
```

NEW:
```python
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
```

## E1.18 `tests/test_nats_options_feed_sprint.py` — fix monkeypatch site 1 (B1d)

(The module-level `_market_open` no longer exists; the gate now reads the instance
`_market_hours`. This is the FIRST of three identical-shape replacements — they live in three
different tests, apply each exactly once.)

OLD:
```python
        monkeypatch.setattr(feed_mod.asyncio, "sleep", fake_sleep)
        monkeypatch.setattr(feed_mod, "_market_open", lambda: True)

        calls = {"n": 0}

        async def fake_subscribe(underlying, spot):
            calls["n"] += 1
            if calls["n"] < 3:
```

NEW:
```python
        monkeypatch.setattr(feed_mod.asyncio, "sleep", fake_sleep)
        feed._market_hours = SimpleNamespace(is_open=lambda: True)

        calls = {"n": 0}

        async def fake_subscribe(underlying, spot):
            calls["n"] += 1
            if calls["n"] < 3:
```

## E1.19 `tests/test_nats_options_feed_sprint.py` — fix monkeypatch site 2 (B1d)

OLD:
```python
        monkeypatch.setattr(feed_mod.asyncio, "sleep", fake_sleep)
        monkeypatch.setattr(feed_mod, "_market_open", lambda: False)
```

NEW:
```python
        monkeypatch.setattr(feed_mod.asyncio, "sleep", fake_sleep)
        feed._market_hours = SimpleNamespace(is_open=lambda: False)
```

## E1.20 `tests/test_nats_options_feed_sprint.py` — fix monkeypatch site 3 (B1d)

OLD:
```python
        monkeypatch.setattr(feed_mod.asyncio, "sleep", fake_sleep)
        monkeypatch.setattr(feed_mod, "_market_open", lambda: True)

        calls = {"n": 0}

        async def fake_subscribe(underlying, spot):
            calls["n"] += 1

        monkeypatch.setattr(feed, "_do_subscribe_chain", fake_subscribe)
        # A spot arrived but aged past the staleness window before the retry ran.
```

NEW:
```python
        monkeypatch.setattr(feed_mod.asyncio, "sleep", fake_sleep)
        feed._market_hours = SimpleNamespace(is_open=lambda: True)

        calls = {"n": 0}

        async def fake_subscribe(underlying, spot):
            calls["n"] += 1

        monkeypatch.setattr(feed, "_do_subscribe_chain", fake_subscribe)
        # A spot arrived but aged past the staleness window before the retry ran.
```

## E1.20b `tests/test_nats_options_feed_sprint.py` — wildcard-subject assertion follows E1.8 scoping

The bare/GC feed's wildcard subscribe subject is now `rithmic.options.trade.*.COMEX` (E1.8, GC
exchange = COMEX); this pre-existing test hard-asserts the old `.>` literal, so it must follow the
scoping (consistent with the new `test_wildcard_subject_is_exchange_scoped` below). GC's delivered
stream is byte-identical (only COMEX prints exist) — only the subscribe subject narrows.

OLD:
```python
        wildcard_calls = [
            c for c in nc.subscribe.call_args_list
            if c.args and c.args[0] == "rithmic.options.trade.>"
        ]
```

NEW:
```python
        wildcard_calls = [
            c for c in nc.subscribe.call_args_list
            if c.args and c.args[0] == "rithmic.options.trade.*.COMEX"
        ]
```

## E1.21 `tests/options/test_uoa_tap_wiring.py` — extend imports

OLD:
```python
from __future__ import annotations

import msgpack

from booksmart.config import OptionsProvider
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.feeds import CboeOptionsFeed, create_uoa_tap_feed
from booksmart.options.feeds.config import parse_option_symbol
from booksmart.options.feeds.nats_options_feed import (
    _K_OPEN_INTEREST,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    _K_TYPE,
    _TICK_TRADE,
)
from booksmart.products.base import CboeIndexOptionsSpec, RithmicOptionsSpec
```

NEW:
```python
from __future__ import annotations

import json
from datetime import date, datetime, timezone
from types import SimpleNamespace

import msgpack

from booksmart.config import OptionsProvider
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.feeds import CboeOptionsFeed, create_uoa_tap_feed
from booksmart.options.feeds import nats_options_feed as feed_mod
from booksmart.options.feeds.config import RithmicOptionsConfig, parse_option_symbol
from booksmart.options.feeds.nats_options_feed import (
    _K_OPEN_INTEREST,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    _K_TYPE,
    _TICK_TRADE,
    NatsOptionsFeed,
)
from booksmart.products import get_product
from booksmart.products.base import CboeIndexOptionsSpec, RithmicOptionsSpec
from booksmart.products.gc import GC
```

## E1.22 `tests/options/test_uoa_tap_wiring.py` — append the Commit-1 proof tests

Append the following at the very END of the file (after
`test_cboe_feed_never_receives_uoa_adapter`), verbatim:

```python


# ── De-gold (council B): calendar/hours threading + discovery + settlement ──


def _es_tap():
    """Tap wired exactly as main.py wires it: spec uoa_source + spec calendar/hours."""
    spec = get_product("ES")
    return spec, create_uoa_tap_feed(
        uoa_source=spec.options.uoa_source,
        contract_multiplier=spec.contract_multiplier,
        spot_stale_seconds=300.0,
        nats_url="nats://test:4222",
        calendar=spec.calendar,
        market_hours=spec.market_hours,
    )


def test_tap_threads_product_calendar_and_market_hours():
    spec, tap = _es_tap()
    assert tap._calendar is spec.calendar
    assert tap._market_hours is spec.market_hours
    assert tap._symbology is spec.options.uoa_source.symbology
    # The provider-failure discovery fallback can never resolve a GOLD contract.
    assert tap._config.options_underlying_contract.startswith("ES")


def test_bare_feed_keeps_gc_calendar_hours_and_contract():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    assert feed._calendar is GC.calendar
    assert feed._market_hours is GC.market_hours
    assert feed._config.options_underlying_contract.startswith("GC")


class _FrozenDate(date):
    @classmethod
    def today(cls):
        return date(2026, 7, 11)


def test_es_candidate_codes_from_symbology_frozen_date(monkeypatch):
    _, tap = _es_tap()
    monkeypatch.setattr(feed_mod, "date", _FrozenDate)
    assert tap._candidate_option_contracts() == ["ESN6", "ESQ6"]


def test_gc_candidate_codes_unchanged_og_pair():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    codes = feed._candidate_option_contracts()
    assert len(codes) == 2
    assert all(c.startswith("OG") for c in codes)


def test_symbology_candidate_codes_frozen_dates():
    es = get_product("ES")
    sym = es.options.uoa_source.symbology
    cal = es.calendar
    # Serial-aware walk: July (N) + August (Q), never the quarterly-chain U/Z.
    assert sym.candidate_monthly_contracts(cal, date(2026, 7, 11)) == ["ESN6", "ESQ6"]
    assert sym.candidate_monthly_contracts(cal, date(2026, 7, 18)) == ["ESQ6", "ESU6"]
    # Juneteenth boundary: ESM6 expires 2026-06-18 (holiday walk-back off 06-19),
    # so it is still a candidate ON 06-18 and gone on 06-19.
    assert sym.candidate_monthly_contracts(cal, date(2026, 6, 18)) == ["ESM6", "ESN6"]
    assert sym.candidate_monthly_contracts(cal, date(2026, 6, 19)) == ["ESN6", "ESQ6"]
    nq = get_product("NQ")
    codes = nq.options.uoa_source.symbology.candidate_monthly_contracts(
        nq.calendar, date(2026, 7, 11)
    )
    assert codes == ["NQN6", "NQQ6"]
    assert not any(c.startswith("OG") for c in codes)


def test_settlement_contract_mappings():
    es = get_product("ES")
    sym = es.options.uoa_source.symbology
    cal = es.calendar
    utc = timezone.utc
    # Serial monthly → next quarterly (no July future exists).
    assert (
        sym.settlement_contract("ESN6", datetime(2026, 7, 17, 20, 0, tzinfo=utc), cal)
        == "ESU6"
    )
    # Quarterly monthly settles the SAME-day-expiring future (inclusive >=).
    assert (
        sym.settlement_contract("ESU6", datetime(2026, 9, 18, 20, 0, tzinfo=utc), cal)
        == "ESU6"
    )
    # Weeklies/dailies/EOM settle STRICTLY after (equity FND == expiry).
    assert (
        sym.settlement_contract("EW2N6", datetime(2026, 7, 10, 20, 0, tzinfo=utc), cal)
        == "ESU6"
    )
    assert (
        sym.settlement_contract("EWU6", datetime(2026, 9, 30, 20, 0, tzinfo=utc), cal)
        == "ESZ6"
    )
    assert (
        sym.settlement_contract("EW3U6", datetime(2026, 9, 18, 20, 0, tzinfo=utc), cal)
        == "ESZ6"
    )
    assert (
        sym.settlement_contract("E1AN6", datetime(2026, 7, 6, 20, 0, tzinfo=utc), cal)
        == "ESU6"
    )
    nq = get_product("NQ")
    assert (
        nq.options.uoa_source.symbology.settlement_contract(
            "QN2N6", datetime(2026, 7, 10, 20, 0, tzinfo=utc), nq.calendar
        )
        == "NQU6"
    )


def test_feed_underlying_for_root_dispatches_to_symbology():
    _, tap = _es_tap()
    assert (
        tap._underlying_for_root("EW2N6", datetime(2026, 7, 10, 20, 0, tzinfo=timezone.utc))
        == "ESU6"
    )


def test_gc_underlying_for_root_unchanged():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    # Monthly OG embed slice.
    assert (
        feed._underlying_for_root("OGQ6", datetime(2026, 8, 25, 17, 30, tzinfo=timezone.utc))
        == "GCQ6"
    )
    # Weekly anchored to the discovery-seeded monthly expiry.
    feed._expiry_by_root = {"OGQ6": datetime(2026, 7, 28, 17, 30, tzinfo=timezone.utc)}
    assert (
        feed._underlying_for_root("G1RM6", datetime(2026, 7, 2, 17, 30, tzinfo=timezone.utc))
        == "GCQ6"
    )


class _FakeNC:
    def __init__(self):
        self.published = []
        self.is_connected = True

    async def publish(self, subject, data):
        self.published.append((subject, data))


async def test_resubscribe_emits_es_underlying_never_gc():
    _, tap = _es_tap()
    tap._own_nc = _FakeNC()  # _nc is a read-only @property; inject via _own_nc
    tap._subscribed_symbols = {"EW2N6 C10100"}
    tap._expiry_by_root = {"EW2N6": datetime(2026, 7, 10, 20, 0, tzinfo=timezone.utc)}
    sent = await tap.resubscribe_after_bridge_restart()
    assert sent == 1
    subject, payload = tap._nc.published[0]
    assert subject == "rithmic.command"
    cmd = json.loads(payload.decode())
    assert cmd["action"] == "subscribe_options_underlying"
    assert cmd["underlying"] == "ESU6"
    assert cmd["exchange"] == "CME"
    assert not cmd["underlying"].startswith("GC")


# ── E1: exchange-scoped wildcard trade subject ────────────────────────────────


def _subject_matches(pattern: str, subject: str) -> bool:
    """Minimal NATS subject matcher: '*' = exactly one token, '>' = the rest."""
    pt, st = pattern.split("."), subject.split(".")
    for i, tok in enumerate(pt):
        if tok == ">":
            return len(st) >= i + 1
        if i >= len(st):
            return False
        if tok != "*" and tok != st[i]:
            return False
    return len(st) == len(pt)


def test_wildcard_subject_is_exchange_scoped():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    assert feed._wildcard_trade_subject() == "rithmic.options.trade.*.COMEX"
    _, tap = _es_tap()
    assert tap._wildcard_trade_subject() == "rithmic.options.trade.*.CME"


def test_gc_grammar_accepts_es_daily_root_but_scoping_excludes_it():
    # The hazard E1 closes: GC's grammar PARSES an ES daily print as a GC weekly…
    parsed = parse_option_symbol("E1AN6 C4400")
    assert parsed is not None
    assert parsed["is_weekly"] is True
    assert parsed["week"] == 1
    # …but the scoped subject no longer delivers CME prints to a COMEX process.
    cme_print = "rithmic.options.trade.E1AN6_C4400.CME"
    comex_print = "rithmic.options.trade.OGQ6_C2650.COMEX"
    assert _subject_matches("rithmic.options.trade.>", cme_print)  # old wildcard: exposed
    assert not _subject_matches("rithmic.options.trade.*.COMEX", cme_print)  # E1: excluded
    assert _subject_matches("rithmic.options.trade.*.COMEX", comex_print)  # GC stream identical


# ── B1d: product market-hours gate ───────────────────────────────────────────


def test_es_halt_vs_gc_hours_frozen_clock():
    es = get_product("ES")
    # Wednesday 2026-07-08 16:20 ET (20:20 UTC, EDT): inside the 16:15–16:30
    # CME equity-futures halt → ES closed while GC (COMEX) is open.
    at_halt = datetime(2026, 7, 8, 20, 20, tzinfo=timezone.utc)
    assert es.market_hours.is_open(at_halt) is False
    assert GC.market_hours.is_open(at_halt) is True
    # Saturday: both closed.
    saturday = datetime(2026, 7, 11, 15, 0, tzinfo=timezone.utc)
    assert es.market_hours.is_open(saturday) is False
    assert GC.market_hours.is_open(saturday) is False


def test_feed_is_market_open_delegates_to_instance_hours():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    feed._market_hours = SimpleNamespace(is_open=lambda: False)
    assert feed.is_market_open() is False
    assert feed.get_status().market_open is False
    feed._market_hours = SimpleNamespace(is_open=lambda: True)
    assert feed.is_market_open() is True
```

## Commit 1 gate

```bash
# 1. Targeted set — must be FULLY green (all files baseline-green before this work):
PYTHONPATH=src python -m pytest tests/options/test_uoa_tap_wiring.py \
  tests/test_nats_options_feed_sprint.py tests/options/test_expiry_walltime.py \
  tests/options/test_nats_options_status.py tests/integration/test_wp8_boot_smoke.py \
  tests/test_wp10_fix_b_esnq.py -q

# 2. Grep proofs (PRECISE — the broad forms match legit substrings; use these exact forms):
grep -rn "def _market_open" src/booksmart/options/       # MUST print nothing (free function deleted; `is_market_open` method is fine)
grep -n "_market_open" tests/test_nats_options_feed_sprint.py   # MUST print nothing (3 monkeypatches replaced)
grep -n '"rithmic.options.trade.>"' src/booksmart/options/feeds/nats_options_feed.py  # MUST print nothing (the DOUBLE-QUOTED subscribe literal is scoped; a descriptive comment may still mention the pattern — that is fine)

# 3. Full-suite diff gate (Step 0 template, N=1): comm output MUST be empty.

git add -A
git commit -m "De-gold the CME UOA tap: product calendar/hours/discovery/settlement + exchange-scoped wildcard"
```

**STOP-IF (Commit 1):** any OLD block mismatch; any net-new failure vs `/tmp/uoa-preflight.txt`;
`tests/options/test_expiry_walltime.py` / `test_nats_options_status.py` /
`test_config_golden_snapshot.py` / `test_wp4_prompt_byte_identity.py` change status (GC
byte-identity); the frozen-date candidate/settlement asserts disagree with the calendar (would mean
`EquityIndexContractCalendar` semantics differ from this sheet's verified reading — report, do not
adjust expectations); anything requires touching `services/rithmic-bridge`.

---

# Commit 2 — Equity-index option expiry resolution for UOA replay

Item: B3-equity-expiry + tests. Live tap unaffected (its expiry comes from bridge discovery);
this fixes REPLAYED (seeder) DTE only. Date rules are the operator-approved DRAFTS (Q1);
walltime is a single 15:00 America/Chicago for ALL families (Q2 — flagged in comments).

## E2.1 `src/booksmart/products/base.py` — class docstring refresh

OLD:
```python
    Only ``parse`` is consumed (by the WP7b UOA tap, ``NatsOptionsFeed._parse_symbol``);
    on the live path per-root expiry comes from bridge discovery, so no expiry helper
    is wired here. FLAGGED UNVERIFIED against a live CME options subscription:
    enabling the tap (``features.uoa``) is the operator's post-probe activation step
    (hard stop 4).
    """
```

NEW:
```python
    The WP7b UOA tap consumes ``parse`` (``NatsOptionsFeed._parse_symbol``) plus the
    de-gold strategy methods (``candidate_monthly_contracts`` discovery seeds,
    ``settlement_contract`` chain settlement — both getattr-discovered by the tap);
    the backfill seeder getattr-discovers ``resolve_expiry_datetime`` for replayed
    DTE (on the live path per-root expiry still comes from bridge discovery). The
    date rules are the operator-approved DRAFTS (2026-07-11); the empirical
    soak-lock against a live discovery reply is a market-open operator step
    (OPERATOR-TODO §B, hard stop 4).
    """
```

## E2.2 `src/booksmart/products/base.py` — ctor gains calendar + walltime kwargs

OLD:
```python
    def __init__(
        self, *, monthly_roots: Sequence[str], weekly_roots: Sequence[str]
    ) -> None:
        self._monthly = frozenset(monthly_roots)
        self._weekly = frozenset(weekly_roots)
```

NEW:
```python
    def __init__(
        self,
        *,
        monthly_roots: Sequence[str],
        weekly_roots: Sequence[str],
        calendar: ContractCalendar | None = None,
        expiry_local_time: str = "15:00",
        expiry_timezone: str = "America/Chicago",
    ) -> None:
        self._monthly = frozenset(monthly_roots)
        self._weekly = frozenset(weekly_roots)
        # B3: expiry resolution needs the product calendar (holiday walk-backs)
        # and the spec walltime. ``None`` keeps parse-only construction legal
        # (bare tests); ``resolve_expiry_datetime`` raises loudly without it.
        self._calendar = calendar
        self._expiry_local_time = expiry_local_time
        self._expiry_timezone = expiry_timezone
```

## E2.3 `src/booksmart/products/base.py` — `resolve_expiry_datetime` + helpers

Append after `settlement_contract` (added in Commit 1 — its final lines are the OLD anchor).

OLD:
```python
        product = root[:-2]
        if product in self._monthly:
            return calendar.get_front_month(expiry.date() - timedelta(days=1)).symbol
        return calendar.get_front_month(expiry.date()).symbol
```

NEW:
```python
        product = root[:-2]
        if product in self._monthly:
            return calendar.get_front_month(expiry.date() - timedelta(days=1)).symbol
        return calendar.get_front_month(expiry.date()).symbol

    # Daily-family letter → weekday (Mon=0 … Thu=3); Friday families carry a
    # week digit instead of a letter and default to 4 below.
    _DAILY_WEEKDAY: ClassVar[dict[str, int]] = {"A": 0, "B": 1, "C": 2, "D": 3}

    @staticmethod
    def _last_day_of_month(year: int, month: int) -> date:
        if month == 12:
            return date(year, 12, 31)
        return date(year, month + 1, 1) - timedelta(days=1)

    def resolve_expiry_datetime(
        self,
        symbol: str,
        parsed: dict,
        local_time: str | None = None,
        tz_name: str | None = None,
        as_of: date | None = None,
    ) -> datetime:
        """Resolve a CME equity-index option's expiry instant (B3, replay path).

        Signature mirrors ``GCOptionSymbology.resolve_expiry_datetime`` so the
        backfill seeder's ``getattr`` discovery picks it up with NO seeder
        change. Date rules (operator-approved DRAFTS, 2026-07-11 — the
        empirical soak-lock vs a live discovery reply is a market-open operator
        step, OPERATOR-TODO §B):

        * monthly roots (``ES``/``NQ``)   -> 3rd Friday, holiday walk-back
          (``calculate_expiry`` — Juneteenth-correct, unlike GC's unadjusted
          ``get_third_friday``)
        * ``EW{n}`` / ``QN{n}`` weeklies  -> nth Friday of the month, walk back
          to the prior business day on holidays (2026-07-03 → 07-02)
        * ``EW`` / ``QN`` (week=None)     -> LAST business day of the month (EOM)
        * ``E{w}{A-D}`` dailies           -> nth occurrence of the letter's
          weekday (A=Mon … D=Thu; the letter is re-read from the symbol's root
          token because ``parsed`` does not carry it — the same trick as GC's
          ``_weekly_expiry_weekday``), walk back on holidays
        * year via the GC decade rule (``resolve_option_year``)

        OPERATOR-TODO (Q2 decision): a SINGLE 15:00 America/Chicago walltime
        serves ALL families. AM-settled monthlies (~8:30 CT SOQ) are mis-timed
        by ~6.5h in REPLAYED sub-day DTE only (the live tap takes expiry from
        bridge discovery) — future per-family walltime split if soak evidence
        demands it.
        """
        from ..options.feeds.config import expiry_datetime_utc, resolve_option_year

        cal = self._calendar
        if cal is None:
            raise ValueError(
                "EquityIndexOptionSymbology.resolve_expiry_datetime requires the "
                "product calendar — construct the symbology with calendar=..."
            )
        root_token = symbol.partition(" ")[0]
        product = root_token[:-2]
        month = int(parsed["month"])
        year = resolve_option_year(int(parsed["year_digit"]), as_of=as_of)

        if product in self._monthly:
            # Monthly: third Friday, holiday walk-back (Juneteenth-correct).
            exp_date = cal.calculate_expiry(self._NUM_TO_MONTH_CODE[month], year)
        else:
            week = parsed.get("week")
            if week is None:
                # EW/QN with no week digit: end-of-month — LAST business day.
                exp_date = self._last_day_of_month(year, month)
            else:
                weekday = self._DAILY_WEEKDAY.get(product[-1], 4)
                last = self._last_day_of_month(year, month)
                first_offset = (weekday - date(year, month, 1).weekday()) % 7
                day = 1 + first_offset + (int(week) - 1) * 7
                while day > last.day:
                    # Overflow (a 5th occurrence that does not exist) rolls
                    # back — mirrors GC's weekly_expiry_date.
                    day -= 7
                exp_date = date(year, month, day)
            while not cal._is_business_day(exp_date):
                # Holiday/weekend walk-back to the prior business day (e.g. the
                # observed 2026-07-03 Independence Day Friday → Thursday 07-02).
                exp_date -= timedelta(days=1)
        return expiry_datetime_utc(
            exp_date,
            local_time or self._expiry_local_time,
            tz_name or self._expiry_timezone,
        )
```

## E2.4 `src/booksmart/products/es.py` — hoist the calendar to a module var

OLD:
```python
_ES_DAILY_ROOTS: tuple[str, ...] = tuple(
    f"E{week}{day}" for week in range(1, 6) for day in "ABCD"
)
_ES_MONTHLY_ROOTS: tuple[str, ...] = ("ES",)
_ES_WEEKLY_ROOTS: tuple[str, ...] = ("EW", "EW1", "EW2", "EW3", "EW4") + _ES_DAILY_ROOTS
```

NEW:
```python
_ES_DAILY_ROOTS: tuple[str, ...] = tuple(
    f"E{week}{day}" for week in range(1, 6) for day in "ABCD"
)
_ES_MONTHLY_ROOTS: tuple[str, ...] = ("ES",)
_ES_WEEKLY_ROOTS: tuple[str, ...] = ("EW", "EW1", "EW2", "EW3", "EW4") + _ES_DAILY_ROOTS

# One shared calendar instance (B3): the ProductSpec and the option symbology
# must agree on expiry math — hoisted from the inline ProductSpec construction.
_ES_CALENDAR = EquityIndexContractCalendar(root="ES", exchange="CME")
```

## E2.5 `src/booksmart/products/es.py` — ProductSpec uses the shared instance

OLD:
```python
    calendar=EquityIndexContractCalendar(root="ES", exchange="CME"),
```

NEW:
```python
    calendar=_ES_CALENDAR,
```

## E2.6 `src/booksmart/products/es.py` — symbology gains calendar + walltime (Q2 flag)

OLD:
```python
            symbology=EquityIndexOptionSymbology(
                monthly_roots=_ES_MONTHLY_ROOTS, weekly_roots=_ES_WEEKLY_ROOTS
            ),
            expiry_local_time="15:00",  # DRAFT (probe-gated); CME is Chicago time
            expiry_timezone="America/Chicago",
```

NEW:
```python
            symbology=EquityIndexOptionSymbology(
                monthly_roots=_ES_MONTHLY_ROOTS,
                weekly_roots=_ES_WEEKLY_ROOTS,
                calendar=_ES_CALENDAR,
                expiry_local_time="15:00",
                expiry_timezone="America/Chicago",
            ),
            # OPERATOR-TODO (Q2, 2026-07-11): a SINGLE 15:00 CT walltime serves
            # ALL ES option families. AM-settled monthlies (~8:30 CT SOQ) are
            # mis-timed ~6.5h in REPLAYED sub-day DTE only (live tap expiry
            # comes from bridge discovery) — future per-family split if needed.
            expiry_local_time="15:00",  # DRAFT (probe-gated); CME is Chicago time
            expiry_timezone="America/Chicago",
```

## E2.7 `src/booksmart/products/nq.py` — hoist the calendar to a module var

OLD:
```python
_NQ_MONTHLY_ROOTS: tuple[str, ...] = ("NQ",)
_NQ_WEEKLY_ROOTS: tuple[str, ...] = ("QN1", "QN2", "QN3", "QN4")
```

NEW:
```python
_NQ_MONTHLY_ROOTS: tuple[str, ...] = ("NQ",)
_NQ_WEEKLY_ROOTS: tuple[str, ...] = ("QN1", "QN2", "QN3", "QN4")

# One shared calendar instance (B3): the ProductSpec and the option symbology
# must agree on expiry math — hoisted from the inline ProductSpec construction.
_NQ_CALENDAR = EquityIndexContractCalendar(root="NQ", exchange="CME")
```

## E2.8 `src/booksmart/products/nq.py` — ProductSpec uses the shared instance

OLD:
```python
    calendar=EquityIndexContractCalendar(root="NQ", exchange="CME"),
```

NEW:
```python
    calendar=_NQ_CALENDAR,
```

## E2.9 `src/booksmart/products/nq.py` — symbology gains calendar + walltime (Q2 flag)

OLD:
```python
            symbology=EquityIndexOptionSymbology(
                monthly_roots=_NQ_MONTHLY_ROOTS, weekly_roots=_NQ_WEEKLY_ROOTS
            ),
            expiry_local_time="15:00",  # DRAFT (probe-gated); CME is Chicago time
            expiry_timezone="America/Chicago",
```

NEW:
```python
            symbology=EquityIndexOptionSymbology(
                monthly_roots=_NQ_MONTHLY_ROOTS,
                weekly_roots=_NQ_WEEKLY_ROOTS,
                calendar=_NQ_CALENDAR,
                expiry_local_time="15:00",
                expiry_timezone="America/Chicago",
            ),
            # OPERATOR-TODO (Q2, 2026-07-11): a SINGLE 15:00 CT walltime serves
            # ALL NQ option families. AM-settled monthlies (~8:30 CT SOQ) are
            # mis-timed ~6.5h in REPLAYED sub-day DTE only (live tap expiry
            # comes from bridge discovery) — future per-family split if needed.
            expiry_local_time="15:00",  # DRAFT (probe-gated); CME is Chicago time
            expiry_timezone="America/Chicago",
```

## E2.10 NEW FILE `tests/options/test_equity_expiry_resolution.py`

Create with exactly this content:

```python
"""B3 — ES/NQ option expiry resolution for UOA seeder replay (DRAFT date rules).

Frozen-date proofs for ``EquityIndexOptionSymbology.resolve_expiry_datetime``:
monthly third-Friday with holiday walk-back (Juneteenth), EW{n}/QN{n} nth-Friday
weeklies, EW end-of-month (last business day), E{w}{A-D} dailies (A=Mon…D=Thu),
the GC decade year rule, and the single 15:00 America/Chicago walltime
(DST-aware: 20:00 UTC in July/CDT, 21:00 UTC in January/CST). GC's resolver is
pinned unchanged (12:30 CT, UNADJUSTED third Friday) in the same file.

The date rules are the operator-approved DRAFTS (2026-07-11): the empirical
soak-lock against a live discovery reply is a deferred market-open operator
step (OPERATOR-TODO §B) — these tests are the offline gate.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from booksmart.products import get_product
from booksmart.products.base import EquityIndexOptionSymbology, GCOptionSymbology

_AS_OF = date(2026, 7, 11)


def _resolve(product: str, symbol: str, as_of: date = _AS_OF) -> datetime:
    sym = get_product(product).options.uoa_source.symbology
    parsed = sym.parse(symbol)
    assert parsed is not None, f"{symbol} must parse under the {product} grammar"
    return sym.resolve_expiry_datetime(symbol, parsed, as_of=as_of)


def test_es_monthly_serial_third_friday():
    # July 2026 third Friday = 2026-07-17; 15:00 America/Chicago (CDT) = 20:00 UTC.
    assert _resolve("ES", "ESN6 C7500") == datetime(2026, 7, 17, 20, 0, tzinfo=timezone.utc)


def test_es_monthly_juneteenth_walk_back():
    # June 2026 third Friday = 06-19 = Juneteenth → prior business day 06-18.
    # (GC's unadjusted get_third_friday would say 06-19 — the equity resolver
    # must NOT inherit it.)
    assert _resolve("ES", "ESM6 C6000") == datetime(2026, 6, 18, 20, 0, tzinfo=timezone.utc)


def test_es_weekly_nth_friday():
    # EW2 = 2nd Friday of July 2026 = 07-10.
    assert _resolve("ES", "EW2N6 C10100") == datetime(2026, 7, 10, 20, 0, tzinfo=timezone.utc)


def test_es_weekly_holiday_walk_back():
    # 1st Friday of July 2026 = 07-03 = observed Independence Day → 07-02 (Thu).
    assert _resolve("ES", "EW1N6 C6300") == datetime(2026, 7, 2, 20, 0, tzinfo=timezone.utc)


def test_es_eom_last_business_day():
    # EW (no week digit) = end-of-month: last business day of July 2026 = 07-31 (Fri).
    assert _resolve("ES", "EWN6 C6300") == datetime(2026, 7, 31, 20, 0, tzinfo=timezone.utc)


def test_es_daily_first_monday():
    # E1A = week-1 Monday daily: 1st Monday of July 2026 = 07-06.
    assert _resolve("ES", "E1AN6 C4400") == datetime(2026, 7, 6, 20, 0, tzinfo=timezone.utc)


def test_nq_weekly_nth_friday():
    assert _resolve("NQ", "QN2N6 C20500") == datetime(2026, 7, 10, 20, 0, tzinfo=timezone.utc)


def test_january_walltime_is_cst():
    # ESF7 = January 2027 serial monthly: 3rd Friday 2027-01-15; 15:00 CST = 21:00 UTC.
    assert _resolve("ES", "ESF7 C7500") == datetime(2027, 1, 15, 21, 0, tzinfo=timezone.utc)


def test_decade_rule_keeps_recent_past_symbol_in_current_decade():
    # as_of 2026-07-11, year digit 6 → 2026 even though June already expired (a
    # replayed symbol is never more than months stale).
    assert _resolve("ES", "ESM6 C6000").year == 2026


def test_explicit_walltime_kwargs_override_ctor_defaults():
    sym = get_product("ES").options.uoa_source.symbology
    parsed = sym.parse("ESN6 C7500")
    resolved = sym.resolve_expiry_datetime(
        "ESN6 C7500", parsed, local_time="08:30", tz_name="America/Chicago", as_of=_AS_OF
    )
    assert resolved == datetime(2026, 7, 17, 13, 30, tzinfo=timezone.utc)


def test_bare_symbology_without_calendar_raises_loudly():
    sym = EquityIndexOptionSymbology(monthly_roots=("ES",), weekly_roots=("EW1",))
    parsed = sym.parse("ESN6 C7500")
    with pytest.raises(ValueError, match="calendar"):
        sym.resolve_expiry_datetime("ESN6 C7500", parsed, as_of=_AS_OF)


def test_gc_resolver_unchanged():
    # GC keeps 12:30 CT and the UNADJUSTED third Friday (2026-06-19 — Juneteenth
    # is NOT walked back on the GC path; byte-identity pin).
    gc = GCOptionSymbology()
    parsed = {
        "month": 6,
        "year_digit": 6,
        "option_type": "CALL",
        "strike": 2000.0,
        "is_weekly": False,
        "week": None,
    }
    resolved = gc.resolve_expiry_datetime("OGM6 C2000", parsed, as_of=date(2026, 6, 15))
    assert resolved == datetime(2026, 6, 19, 17, 30, tzinfo=timezone.utc)
```

## E2.11 `tests/test_wp10_fix_b_esnq.py` — seeder replay uses the equity resolver

Append at the very END of the file, verbatim:

```python


# ── B3 replay/seeder resolves ES/NQ expiry with the EQUITY rules ───────────────
async def test_seeder_replay_es_expiry_uses_equity_resolver():
    """A replayed ES print resolves expiry via the equity rules (3rd-Friday
    walk-back family, 15:00 CT), not GC's 12:30 CT monthly/weekly rules. The
    seeder's getattr discovery picks up EquityIndexOptionSymbology.
    resolve_expiry_datetime with NO seeder change (backfill/seeder.py)."""
    from types import SimpleNamespace

    from booksmart.backfill.seeder import ReplaySeeder
    from booksmart.options.uoa.adv_fetcher import ADVFetcher

    # Monday 2026-07-13 12:00 UTC — inside the CME session (the seeder's
    # session gate skips trade replay on a closed market).
    now = datetime(2026, 7, 13, 12, 0, tzinfo=timezone.utc)
    engine, factory = await _uoa_replay_factory()
    try:
        async with factory() as session:
            await session.execute(
                text(
                    "INSERT INTO options_trades "
                    "(ts, symbol, underlying, exchange, price, volume, aggressor, trade_id) "
                    "VALUES (:ts, :symbol, :underlying, :exchange, :price, :volume, :aggressor, :trade_id)"
                ),
                {
                    "ts": now - timedelta(hours=1),
                    "symbol": "ESN6 C7500",
                    "underlying": "ES",
                    "exchange": "CME",
                    "price": 10.0,
                    "volume": 30,
                    "aggressor": 1,
                    "trade_id": "t-es-1",
                },
            )

        es = get_product("ES")
        detector = _CapturingDetector()
        bundle = SimpleNamespace(
            adv_fetcher=ADVFetcher(seed_per_strike=500),
            uoa_detector=detector,
            options_engine=SimpleNamespace(config=SimpleNamespace(symbol="ES")),
            uoa_symbology=es.options.uoa_source.symbology,
            uoa_contract_multiplier=es.contract_multiplier,
        )
        seeder = ReplaySeeder(factory, bundle, SimpleNamespace())
        replayed = await seeder._seed_uoa(now)
    finally:
        await engine.dispose()

    assert replayed == 1
    trade = detector.trades[0]
    # Equity resolver: 2026-07-17 15:00 America/Chicago (CDT) == 20:00 UTC.
    # GC's resolver would have produced 17:30 UTC (12:30 CT).
    assert trade.expiry == datetime(2026, 7, 17, 20, 0, tzinfo=timezone.utc)
    assert trade.contract_multiplier == 50
```

## Commit 2 gate

```bash
PYTHONPATH=src python -m pytest tests/options/test_equity_expiry_resolution.py \
  tests/options/test_expiry_walltime.py tests/test_wp10_fix_b_esnq.py \
  tests/test_es_nq_products.py tests/options/test_uoa_tap_wiring.py -q   # fully green

# Full-suite diff gate (N=2): comm output MUST be empty.

git add -A
git commit -m "Equity-index option expiry resolution for UOA replay"
```

**STOP-IF (Commit 2):** any expected frozen-date value fails (report — do NOT bend the expected
values; they encode the approved DRAFT rules); `tests/test_es_nq_products.py` breaks (its bare
`EquityIndexOptionSymbology(monthly_roots=…, weekly_roots=…)` construction must keep working —
the new kwargs are keyword-only WITH defaults); `tests/options/test_expiry_walltime.py` (GC pins)
changes status; any seeder file edit appears necessary (B3 requires ZERO seeder changes — the
getattr at `backfill/seeder.py:418-420` discovers the new method by itself).

---

# Commit 3 — Recorder options rows: spec underlying + exchange-scoped capture

Items: B2-recorder-underlying, E2-recorder-scope + tests.

## E3.1 `src/booksmart/recorder/capture.py` — `__init__` gains `options_exchange`

OLD:
```python
    def __init__(
        self,
        batch_writer,
        nats_url: str,
        *,
        mbp_sample_seconds: int = 1,
        mbp_enabled: bool = False,
        options_underlying: str = "",
        instrument_exchange: str = "",
        instrument_root: str = "",
        coverage_tracker=None,
        symbology=None,
    ) -> None:
```

NEW:
```python
    def __init__(
        self,
        batch_writer,
        nats_url: str,
        *,
        mbp_sample_seconds: int = 1,
        mbp_enabled: bool = False,
        options_underlying: str = "",
        options_exchange: str = "",
        instrument_exchange: str = "",
        instrument_root: str = "",
        coverage_tracker=None,
        symbology=None,
    ) -> None:
```

## E3.2 `src/booksmart/recorder/capture.py` — store it

OLD:
```python
        self._options_underlying = options_underlying
```

NEW:
```python
        self._options_underlying = options_underlying
        # E2: exchange scope for the options-trade wildcard. With it set, the
        # capture subject pins the exchange token so a COMEX (GC) recorder never
        # persists CME prints its grammar happens to parse (GC's parser accepts
        # ES daily roots). Empty = the legacy full wildcard (bare construction /
        # tests) — byte-compatible.
        self._options_exchange = options_exchange
```

## E3.3 `src/booksmart/recorder/capture.py` — subject helper (mirrors `_tick_subject`)

OLD:
```python
        if self._instrument_exchange:
            return f"rithmic.{data_type}.*.{self._instrument_exchange}"
        return f"rithmic.{data_type}.>"
```

NEW:
```python
        if self._instrument_exchange:
            return f"rithmic.{data_type}.*.{self._instrument_exchange}"
        return f"rithmic.{data_type}.>"

    def _options_trade_subject(self) -> str:
        """NATS subject for the options-trade capture, scoped to the UOA exchange.

        With ``options_exchange`` set the symbol token is wildcarded but the
        exchange token is pinned (``rithmic.options.trade.*.{exchange}``);
        otherwise the legacy full wildcard (``rithmic.options.trade.>``) is
        kept (E2 exchange scoping — see __init__).
        """
        if self._options_exchange:
            return f"rithmic.options.trade.*.{self._options_exchange}"
        return "rithmic.options.trade.>"
```

## E3.4 `src/booksmart/recorder/capture.py` — use the scoped subject

OLD:
```python
        subscriptions = [
            (self._tick_subject("trade"), self._on_trade_message),
            (self._tick_subject("bbo"), self._on_bbo_message),
            # Options trades are keyed by underlying, not by this instance's
            # futures exchange; the wildcard-capture parse-gate is WP7b (A.5).
            ("rithmic.options.trade.>", self._on_option_trade_message),
        ]
```

NEW:
```python
        subscriptions = [
            (self._tick_subject("trade"), self._on_trade_message),
            (self._tick_subject("bbo"), self._on_bbo_message),
            # Options trades are keyed by underlying, not by this instance's
            # futures exchange; the wildcard-capture parse-gate is WP7b (A.5).
            # E2: scoped to the UOA source's exchange when configured (GC →
            # COMEX, ES/NQ → CME); blank keeps the legacy full wildcard.
            (self._options_trade_subject(), self._on_option_trade_message),
        ]
```

## E3.5 `src/booksmart/main.py` — recorder wiring stamps spec underlying + exchange (B2 + E2)

OLD:
```python
        capture_recorder = CaptureRecorder(
            batch_writer,
            nats_config.url,
            mbp_sample_seconds=settings.recorder_mbp_sample_seconds,
            mbp_enabled=settings.recorder_mbp_enabled,
            options_underlying=options_settings.rithmic_underlying,
            instrument_exchange=product_spec.exchange,
            instrument_root=product_spec.root_symbol,
            coverage_tracker=coverage_tracker,
            symbology=_rec_symbology,
        )
```

NEW:
```python
        capture_recorder = CaptureRecorder(
            batch_writer,
            nats_config.url,
            mbp_sample_seconds=settings.recorder_mbp_sample_seconds,
            mbp_enabled=settings.recorder_mbp_enabled,
            # B2: stamp options rows from the ACTIVE spec's UOA source (ES/NQ);
            # GC's spec underlying equals the env default — byte-identical. The
            # env setting stays the fallback for no-options products.
            options_underlying=(
                getattr(_rec_uoa_spec, "underlying", "") or options_settings.rithmic_underlying
            ),
            # E2: exchange-scope the recorder's options wildcard (GC → COMEX,
            # ES/NQ → CME); blank (no options spec) keeps the legacy wildcard.
            options_exchange=getattr(_rec_uoa_spec, "exchange", "") or "",
            instrument_exchange=product_spec.exchange,
            instrument_root=product_spec.root_symbol,
            coverage_tracker=coverage_tracker,
            symbology=_rec_symbology,
        )
```

## E3.6 `tests/test_wp10_fix_b_esnq.py` — recorder B2/E2 proofs

Append at the very END of the file (after the Commit-2 seeder test), verbatim:

```python


# ── B2/E2 recorder options rows: spec underlying + exchange-scoped capture ────
def _options_recorder(product: str):
    """Recorder wired exactly as main.py wires it (the B2/E2 resolution expression)."""
    from booksmart.recorder.capture import CaptureRecorder

    spec = get_product(product)
    _opt_spec = spec.options
    _rec_uoa_spec = getattr(_opt_spec, "uoa_source", None) or _opt_spec
    return CaptureRecorder(
        batch_writer=object(),
        nats_url="",
        options_underlying=(getattr(_rec_uoa_spec, "underlying", "") or ""),
        options_exchange=getattr(_rec_uoa_spec, "exchange", "") or "",
        instrument_exchange=spec.exchange,
        instrument_root=spec.root_symbol,
        symbology=getattr(_rec_uoa_spec, "symbology", None),
    )


def test_recorder_options_underlying_from_spec():
    assert _options_recorder("ES")._options_underlying == "ES"
    assert _options_recorder("NQ")._options_underlying == "NQ"
    # GC: spec underlying == today's env default → byte-identical rows.
    assert _options_recorder("GC")._options_underlying == "GC"


def test_recorder_options_subject_exchange_scoped():
    from booksmart.recorder.capture import CaptureRecorder

    assert _options_recorder("ES")._options_trade_subject() == "rithmic.options.trade.*.CME"
    assert _options_recorder("NQ")._options_trade_subject() == "rithmic.options.trade.*.CME"
    assert _options_recorder("GC")._options_trade_subject() == "rithmic.options.trade.*.COMEX"
    # Bare construction (tests/single-owner): legacy full wildcard, byte-compat.
    bare = CaptureRecorder(batch_writer=object(), nats_url="")
    assert bare._options_trade_subject() == "rithmic.options.trade.>"


def _option_trade_tick(symbol: str):
    from booksmart.feeds.nats_feed import (
        _K_EXCHANGE,
        _K_SSBOE,
        _K_SYMBOL,
        _K_TRADE_PRICE,
        _K_TRADE_SIZE,
        _K_TYPE,
        _TICK_TRADE,
    )

    return {
        _K_TYPE: _TICK_TRADE,
        _K_SYMBOL: symbol,
        _K_EXCHANGE: "CME",
        _K_TRADE_PRICE: 22.0,
        _K_TRADE_SIZE: 3,
        _K_SSBOE: 1_800_000_000,
    }


def test_gc_recorder_would_parse_es_daily_so_scoping_is_load_bearing():
    """E2 hazard documentation: the GC-grammar parse-gate PASSES an ES daily
    print ('E1AN6 C4400' parses as a GC week-1 weekly), so only the exchange-
    scoped subject keeps it out of a COMEX process's options_trades corpus."""
    gc_rec = _options_recorder("GC")
    row = gc_rec._options_trade_row(_option_trade_tick("E1AN6 C4400"))
    assert row is not None  # the parse-gate alone does NOT stop it…
    assert row["underlying"] == "GC"  # …and it would be stamped as a GC row.
    # The scoped subject is what excludes CME prints from a COMEX recorder.
    assert gc_rec._options_trade_subject() == "rithmic.options.trade.*.COMEX"
```

## Commit 3 gate

```bash
PYTHONPATH=src python -m pytest tests/test_wp10_fix_b_esnq.py -q     # fully green

# Grep proofs:
grep -n "options_underlying=options_settings.rithmic_underlying" src/booksmart/main.py  # nothing
grep -n '"rithmic.options.trade.>"' src/booksmart/recorder/capture.py | grep -v _options_trade_subject
#   → the ONLY remaining literal is inside _options_trade_subject's blank-fallback return.

# Full-suite diff gate (N=3): comm output MUST be empty.

git add -A
git commit -m "Recorder options rows: spec underlying + exchange-scoped capture"
```

**STOP-IF (Commit 3):** any net-new failure; the bare-recorder byte-compat assert fails
(`.>` fallback must survive for blank construction); existing recorder tests
(`test_recorder_drops_foreign_root_futures_tick`, `test_recorder_no_root_keeps_all_and_gc_is_byte_identical`)
change status.

---

# Commit 4 — Watchdog dotenv, contract-override validation, log/comment cleanups

Items: C1-watchdog-dotenv, C2-override-validation, D1-log-strings, D2-comment, D3-whitespace.

## E4.1 `src/booksmart/monitoring/__main__.py` — full-file replacement (C1)

Replace the ENTIRE file content with:

```python
"""Allow ``python -m booksmart.monitoring.watchdog`` execution."""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from .watchdog import run_watchdog

if __name__ == "__main__":
    # Mirror main.py's boot: resolve a .env-only BOOKSMART_PROFILE before the
    # watchdog reads it (load_profile_from_env raises without it).
    load_dotenv()
    asyncio.run(run_watchdog())
```

## E4.2 `src/booksmart/core/active_instrument.py` — validate + normalize the override (C2)

OLD:
```python
        override = os.getenv("RITHMIC_CONTRACT_OVERRIDE") or None
        roll_days = int(os.getenv("RITHMIC_ROLL_DAYS", "5"))
        # Passing only ``root_symbol`` lets the constructor derive exchange +
        # a roll-window copy of the calendar from the SAME registered spec.
        return cls(
            roll_days=roll_days,
            contract_override=override,
            root_symbol=spec.root_symbol,
        )
```

NEW:
```python
        override = os.getenv("RITHMIC_CONTRACT_OVERRIDE") or None
        if override:
            # C2: validate + normalize the override against the profile product.
            # A wrong-exchange or wrong-root override (a GCQ6 under an ES
            # profile is exchange-wrong by implication) is REJECTED loudly; a
            # suffix-less one is normalized to SYMBOL:EXCHANGE so the Tier-1
            # override return is always fully qualified and bar startup's
            # partition never reaches its hardcoded COMEX fallback. GC
            # outcome-identical: 'GCQ6' → 'GCQ6:COMEX' (what that fallback
            # produced anyway).
            sym, _, exch = override.partition(":")
            if exch and exch != spec.exchange:
                raise ValueError(
                    f"RITHMIC_CONTRACT_OVERRIDE={override!r} names exchange "
                    f"{exch!r} but the BOOKSMART_PROFILE product "
                    f"{spec.product_id!r} trades on {spec.exchange!r}."
                )
            if not sym.startswith(spec.root_symbol):
                raise ValueError(
                    f"RITHMIC_CONTRACT_OVERRIDE={override!r} does not match the "
                    f"BOOKSMART_PROFILE product root {spec.root_symbol!r} "
                    f"(product={spec.product_id!r})."
                )
            override = f"{sym}:{spec.exchange}"
        roll_days = int(os.getenv("RITHMIC_ROLL_DAYS", "5"))
        # Passing only ``root_symbol`` lets the constructor derive exchange +
        # a roll-window copy of the calendar from the SAME registered spec.
        return cls(
            roll_days=roll_days,
            contract_override=override,
            root_symbol=spec.root_symbol,
        )
```

## E4.3 `src/booksmart/main.py` — failure branch logs the EFFECTIVE provider (D1a)

OLD:
```python
            except Exception as e:
                logger.warning(
                    "Options feed connection failed for provider=%s: %s. "
                    "Continuing in degraded mode.",
                    options_settings.provider.value,
                    e,
                )
                _set_options_status(
                    False,
                    f"Options feed unavailable (provider={options_settings.provider.value}): {e}",
                )
```

NEW:
```python
            except Exception as e:
                logger.warning(
                    "Options feed connection failed for provider=%s: %s. "
                    "Continuing in degraded mode.",
                    effective_options_provider,
                    e,
                )
                _set_options_status(
                    False,
                    f"Options feed unavailable (provider={effective_options_provider}): {e}",
                )
```

(`effective_options_provider` is a plain string assigned earlier in `main()`;
`connect_market_feeds` is a nested closure, so it is in scope.)

## E4.4 `src/booksmart/main.py` — product-neutral disconnect reason (D1b)

OLD:
```python
                        await disconnect_market_feeds(
                            "gc_market_closed",
                            clear_delta_windows=closure is not None,
                        )
```

NEW:
```python
                        await disconnect_market_feeds(
                            "market_closed",
                            clear_delta_windows=closure is not None,
                        )
```

## E4.5 `src/booksmart/main.py` — delete the whitespace-only line (D3)

The line between `else:` and `holiday = …` is 12 spaces + newline. Delete it entirely.

OLD (the middle line consists of exactly 12 space characters):
```python
                else:
            
                    holiday = calendar.get_holiday_today()
```

NEW:
```python
                else:
                    holiday = calendar.get_holiday_today()
```

## E4.6 `src/booksmart/ai/specialists/fusion.py` — correct the grid comment (D2)

OLD:
```python
# Co-location grid DEFAULT — GC's $2.0 / 20-tick window (cluster_ticks 20 × tick
# 0.10). It is the fallback when no per-product grid is threaded in (bare callers /
# tests); the live path passes ``level_grid = heatmap.cluster_ticks × spec.tick_size``
# so ES/NQ join on their OWN grid (ES 20×0.25 = $5, NQ 20×0.25) rather than GC's $2
# (council #11).
```

NEW:
```python
# Co-location grid DEFAULT — GC's $2.0 / 20-tick window (cluster_ticks 20 × tick
# 0.10). It is the fallback when no per-product grid is threaded in (bare callers /
# tests); the live path passes ``level_grid = heatmap.cluster_ticks × spec.tick_size``
# so ES/NQ join on their OWN grid (ES 16×0.25 = $4, NQ 60×0.25 = $15) rather than
# GC's $2 (council #11).
```

(Grid facts verified: `config/templates/es-draft.yaml:52` `cluster_ticks: 16`,
`config/templates/nq-draft.yaml:52` `cluster_ticks: 60`. Comment-only —
`_SHARED_LEVEL_GRID = 2.0` is untouched.)

## E4.7 NEW FILE `tests/test_monitoring_main_dotenv.py` (C1 proof)

Create with exactly this content (deterministic, offline — no subprocess, no .env discovery
races; `runpy` executes the module exactly as `python -m` does):

```python
"""C1 — ``python -m booksmart.monitoring`` resolves a .env-only BOOKSMART_PROFILE.

The watchdog resolves its product from BOOKSMART_PROFILE (monitoring/watchdog.py);
without ``load_dotenv()`` in ``monitoring/__main__.py`` a .env-only profile raises
in ``load_profile_from_env`` before the loop starts. Pinned mechanically: executing
the module as ``__main__`` (runpy — what ``-m`` does) must call
``dotenv.load_dotenv`` BEFORE ``run_watchdog``.
"""

from __future__ import annotations

import runpy
import sys


def test_monitoring_main_calls_load_dotenv_before_run_watchdog(monkeypatch):
    import dotenv

    import booksmart.monitoring.watchdog as watchdog_mod

    calls: list[str] = []
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **k: calls.append("dotenv"))

    async def _fake_run_watchdog():
        calls.append("watchdog")

    monkeypatch.setattr(watchdog_mod, "run_watchdog", _fake_run_watchdog)
    # A stale cached __main__ would skip re-execution — drop it first.
    sys.modules.pop("booksmart.monitoring.__main__", None)

    runpy.run_module("booksmart.monitoring", run_name="__main__")

    assert calls == ["dotenv", "watchdog"]
```

## E4.8 `tests/test_active_instrument_routing.py` — import pytest

OLD:
```python
from __future__ import annotations

from datetime import date
from unittest.mock import patch


from booksmart.core.active_instrument import (
```

NEW:
```python
from __future__ import annotations

from datetime import date
from unittest.mock import patch

import pytest

from booksmart.core.active_instrument import (
```

## E4.9 `tests/test_active_instrument_routing.py` — C2 proof class

Append at the very END of the file, verbatim:

```python


class TestFromActiveSpecOverrideValidation:
    """C2 — RITHMIC_CONTRACT_OVERRIDE is validated + normalized per profile spec."""

    @staticmethod
    def _spec(product: str):
        from booksmart.products import get_product

        return get_product(product)

    def test_suffixless_es_override_normalizes_to_cme(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.setenv("RITHMIC_CONTRACT_OVERRIDE", "ESU6")
        provider = ActiveInstrumentProvider.from_active_spec(self._spec("ES"))
        assert provider.get_active_instrument() == "ESU6:CME"
        assert provider.get_info().is_override is True

    def test_wrong_exchange_suffix_rejected(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.setenv("RITHMIC_CONTRACT_OVERRIDE", "ESU6:COMEX")
        with pytest.raises(ValueError, match="COMEX"):
            ActiveInstrumentProvider.from_active_spec(self._spec("ES"))

    def test_foreign_root_rejected(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.setenv("RITHMIC_CONTRACT_OVERRIDE", "GCQ6")
        with pytest.raises(ValueError, match="GCQ6"):
            ActiveInstrumentProvider.from_active_spec(self._spec("ES"))

    def test_gc_suffixless_normalizes_to_comex(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.setenv("RITHMIC_CONTRACT_OVERRIDE", "GCQ8")
        provider = ActiveInstrumentProvider.from_active_spec(self._spec("GC"))
        assert provider.get_active_instrument() == "GCQ8:COMEX"

    def test_fully_qualified_passes_through(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.setenv("RITHMIC_CONTRACT_OVERRIDE", "ESU6:CME")
        provider = ActiveInstrumentProvider.from_active_spec(self._spec("ES"))
        assert provider.get_active_instrument() == "ESU6:CME"

    def test_no_override_unaffected(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.delenv("RITHMIC_CONTRACT_OVERRIDE", raising=False)
        provider = ActiveInstrumentProvider.from_active_spec(self._spec("GC"))
        assert provider.get_active_instrument(as_of=date(2026, 2, 1)) == "GCJ6:COMEX"
```

## Commit 4 gate

```bash
PYTHONPATH=src python -m pytest tests/test_active_instrument_routing.py \
  tests/test_active_instrument_bridge.py tests/test_monitoring_main_dotenv.py -q  # fully green

# Grep proofs (D-items):
grep -n "options_settings.provider.value" src/booksmart/main.py       # MUST print nothing
grep -rn --include='*.py' "gc_market_closed" src/                     # MUST print nothing
grep -n '^[[:space:]]\{1,\}$' src/booksmart/main.py                   # MUST print nothing
PYTHONPATH=src python -m compileall -q src/booksmart/main.py src/booksmart/ai/specialists/fusion.py  # exit 0

# Full-suite diff gate (N=4): comm output MUST be empty.

git add -A
git commit -m "Watchdog dotenv, contract-override validation, log/comment cleanups"
```

**STOP-IF (Commit 4):** any net-new failure; the legacy `from_env` no-profile path or the direct
`ActiveInstrumentProvider(contract_override=…)` constructions start failing (C2 must touch ONLY
`from_active_spec`); the fusion.py diff is anything other than comment lines.

---

# Commit 5 — Enable features.uoa for ES/NQ observe soaks

Items: EN1-flip + boot-smoke update + EN2-docs, ONE commit so the shipped profiles and the smoke
asserting them never diverge. `mode: observe` is NOT touched anywhere.

## E5.1 `config/profiles/es-draft.yaml` — header block

OLD:
```yaml
#
# features.uoa is FALSE: the ES CME options-on-futures UOA tap (§5.7) stays
# unconstructed until the operator flips this true post-probe. Flipping it true and
# running a live soak is HARD STOP 4 (the symbology probe cleared entitlement on
# 2026-07-10 but the tap remains draft/unverified — OPERATOR-TODO §B).
```

NEW:
```yaml
#
# features.uoa is TRUE (2026-07-11, observe soak): the ES CME options-on-futures UOA
# tap (§5.7) constructs + runs live discovery, and mode: observe still chokes every
# outbound Telegram send — persistence only. The de-gold set landed first
# (OPERATOR-TODO §H, all items resolved); the operator's market-open discovery-audit
# + soak checklist is HARD STOP 4 (OPERATOR-TODO §B).
```

## E5.2 `config/profiles/es-draft.yaml` — flip + comment

OLD:
```yaml
    # decisions 9/14/15: options LIVE via CBOE; ES broadcasts equity news to the
    # shared topic; cross-market sibling is NQ (WP7d). uoa false — operator flip.
    features: { options: true, news: broadcast, uoa: false, cross_context: [NQ] }
```

NEW:
```yaml
    # decisions 9/14/15: options LIVE via CBOE; ES broadcasts equity news to the
    # shared topic; cross-market sibling is NQ (WP7d). uoa true — observe soak.
    features: { options: true, news: broadcast, uoa: true, cross_context: [NQ] }
```

## E5.3 `config/profiles/nq-draft.yaml` — header block

OLD:
```yaml
#
# features.uoa is FALSE: the NQ CME options-on-futures UOA tap (§5.7) stays
# unconstructed until the operator flips this true post-probe. Flipping it true and
# running a live soak is HARD STOP 4 (the symbology probe cleared entitlement on
# 2026-07-10 but the tap remains draft/unverified — OPERATOR-TODO §B).
```

NEW:
```yaml
#
# features.uoa is TRUE (2026-07-11, observe soak): the NQ CME options-on-futures UOA
# tap (§5.7) constructs + runs live discovery, and mode: observe still chokes every
# outbound Telegram send — persistence only. The de-gold set landed first
# (OPERATOR-TODO §H, all items resolved); the operator's market-open discovery-audit
# + soak checklist is HARD STOP 4 (OPERATOR-TODO §B).
```

## E5.4 `config/profiles/nq-draft.yaml` — flip

OLD:
```yaml
    features: { options: true, news: "off", uoa: false, cross_context: [ES] }
```

NEW:
```yaml
    features: { options: true, news: "off", uoa: true, cross_context: [ES] }
```

## E5.5 `tests/integration/test_wp8_boot_smoke.py` — gate test flips per profile

Replace the WHOLE gate-test function.

OLD:
```python
@pytest.mark.parametrize("profile_path,root,exchange,mode", _PROFILES)
def test_uoa_tap_not_constructed_when_features_uoa_false(
    monkeypatch, profile_path, root, exchange, mode
):
    """The draft profiles ship features.uoa=false → the tap gate is closed."""
    instance, spec, _ = _boot_construct(monkeypatch, profile_path, root)

    opt = spec.options
    gate_open = (
        isinstance(opt, CboeIndexOptionsSpec)
        and getattr(opt, "uoa_source", None) is not None
        and instance.features.uoa
    )
    # GC: Rithmic arm → never a tap. ES/NQ: CBOE arm w/ uoa_source, but uoa=false.
    assert instance.features.uoa is False
    assert gate_open is False
```

NEW:
```python
@pytest.mark.parametrize("profile_path,root,exchange,mode", _PROFILES)
def test_uoa_tap_gate_matches_shipped_profiles(
    monkeypatch, profile_path, root, exchange, mode
):
    """es-draft/nq-draft ship features.uoa=true (observe soak — sends still
    choke at the bot); gc.yaml has no uoa key (default False) AND its Rithmic
    arm fails the CBOE isinstance gate, so GC never constructs a tap."""
    instance, spec, _ = _boot_construct(monkeypatch, profile_path, root)

    opt = spec.options
    gate_open = (
        isinstance(opt, CboeIndexOptionsSpec)
        and getattr(opt, "uoa_source", None) is not None
        and instance.features.uoa
    )
    expected = root in ("ES", "NQ")
    assert instance.features.uoa is expected
    assert gate_open is expected
```

## E5.6 `tests/integration/test_wp8_boot_smoke.py` — extend the constructs-idle test

Replace the WHOLE function.

OLD:
```python
@pytest.mark.parametrize("root,exchange,multiplier", [("ES", "CME", 50), ("NQ", "CME", 20)])
def test_uoa_tap_constructs_idle_when_features_uoa_true(root, exchange, multiplier):
    """Flipping features.uoa true opens the gate → the tap constructs, idle.

    (The draft profiles keep it false — this exercises the operator's post-probe
    enablement path. Construction is engine-less and never connects here.)
    """
    spec = get_product(root)
    opt = spec.options
    assert isinstance(opt, CboeIndexOptionsSpec) and opt.uoa_source is not None

    tap = create_uoa_tap_feed(
        uoa_source=opt.uoa_source,
        contract_multiplier=spec.contract_multiplier,
        spot_stale_seconds=300.0,
        nats_url="nats://test:4222",
    )
    # Config is the CME UOA source, not the GC-hardwired defaults.
    assert tap._config.underlying == root
    assert tap._config.exchange == exchange
    assert tap._contract_multiplier == multiplier
    # Spec symbology governs parsing: the product's own symbols parse, GC's do not.
    own = "ESH7 C1100" if root == "ES" else "NQH7 C10000"
    assert tap._parse_symbol(own) is not None
    assert tap._parse_symbol("OGQ6 C2650") is None
    # Idle: never handed to OptionsEngine, never connected in the smoke.
    assert tap._connected is False
```

NEW:
```python
@pytest.mark.parametrize("root,exchange,multiplier", [("ES", "CME", 50), ("NQ", "CME", 20)])
def test_uoa_tap_constructs_idle_when_features_uoa_true(root, exchange, multiplier):
    """The shipped profiles now open the gate (features.uoa=true, observe) —
    the tap constructs engine-less and idle; nothing connects in the smoke."""
    spec = get_product(root)
    opt = spec.options
    assert isinstance(opt, CboeIndexOptionsSpec) and opt.uoa_source is not None

    tap = create_uoa_tap_feed(
        uoa_source=opt.uoa_source,
        contract_multiplier=spec.contract_multiplier,
        spot_stale_seconds=300.0,
        nats_url="nats://test:4222",
        calendar=spec.calendar,
        market_hours=spec.market_hours,
    )
    # Config is the CME UOA source, not the GC-hardwired defaults.
    assert tap._config.underlying == root
    assert tap._config.exchange == exchange
    assert tap._contract_multiplier == multiplier
    # Spec symbology governs parsing: the product's own symbols parse, GC's do not.
    own = "ESH7 C1100" if root == "ES" else "NQH7 C10000"
    assert tap._parse_symbol(own) is not None
    assert tap._parse_symbol("OGQ6 C2650") is None
    # De-gold (B1a/B1c/B1d): product calendar + market hours are threaded, the
    # discovery-fallback contract is the product front month, and the discovery
    # seed codes come from the spec symbology — never OG/GOLD.
    assert tap._calendar is spec.calendar
    assert tap._market_hours is spec.market_hours
    assert tap._config.options_underlying_contract.startswith(root)
    codes = tap._candidate_option_contracts()
    assert codes and all(c.startswith(root) for c in codes)
    assert not any(c.startswith("OG") for c in codes)
    # Idle: never handed to OptionsEngine, never connected in the smoke.
    assert tap._connected is False
```

## E5.7 `tasks/OPERATOR-TODO.md` — §B ratified-bullet refresh (EN2)

OLD:
```markdown
- **ES/NQ UOA calibration — RATIFIED (no longer pending).** The premium ladders (ES $100K/$2M,
  NQ $150K/$3M), ADV seeds (ES 500 / NQ 50), and dimension weights (45/35/20) carried in the ES/NQ
  templates + `docs/{es,nq}-calibration-plan.md` §7/§9 are RATIFIED values, not placeholders. The
  **2026-07-10 live probe CONFIRMED** CME ES/NQ options entitlement + symbology
  (`docs/es-nq-options-symbology-probe.md`). What remains for you: flip `features.uoa` + run the live
  soak (**HARD STOP 4**), after clearing the **§H residual UOA-enablement set** (the WP10 council review
  found the tap discovery seed root is only ONE of ≥6 GC pins on the tap path — see §H, corrected). **WP10
  (the council fix phase) resolved the runtime-config side**: the UOA runtime
  (detector config, ADV seed, options-policy trio) + `CobConfig` now build from the template, and the
  backfill-seeder premium multiplier is now stamped from the active `ProductSpec` (§H updated).
```

NEW:
```markdown
- **ES/NQ UOA calibration — RATIFIED (no longer pending).** The premium ladders (ES $100K/$2M,
  NQ $150K/$3M), ADV seeds (ES 500 / NQ 50), and dimension weights (45/35/20) carried in the ES/NQ
  templates + `docs/{es,nq}-calibration-plan.md` §7/§9 are RATIFIED values, not placeholders. The
  **2026-07-10 live probe CONFIRMED** CME ES/NQ options entitlement + symbology
  (`docs/es-nq-options-symbology-probe.md`). **2026-07-11: the §H residual UOA-enablement set is
  CLEARED code-side and `features.uoa` is FLIPPED TRUE in both draft profiles (`mode: observe`
  unchanged — zero sends; it was Saturday/market-closed at flip time, so only OFFLINE gates ran:
  unit/integration tests + full-suite failure-set diff).** What remains for you is the LIVE soak
  validation (**HARD STOP 4**, a market-open step): the soak checklist in the next bullet, plus
  the **E1/E2 DEPLOY RULE** in §C. **WP10 resolved the runtime-config side earlier** (detector
  config, ADV seed, options-policy trio, `CobConfig`, seeder premium multiplier).
```

## E5.8 `tasks/OPERATOR-TODO.md` — §B draft-bullet → soak-validation checklist (EN2 + Q1/Q2)

OLD:
```markdown
- **WP8 ES/NQ UOA source is DRAFT / probe-gated (`features.uoa: false`).** `products/es.py` / `nq.py`
  carry a real CME options-on-futures UOA source (roots + spaced-symbol grammar from the confirmed
  2026-07-10 probe, `docs/es-nq-options-symbology-probe.md`; micros MES/MNQ excluded). But the
  **expiry wall-time (`15:00 America/Chicago`) and strike-interval fields are placeholder drafts** —
  finalize them when you enable the tap. `features.uoa` is **false** in both draft profiles; flipping
  it true + running a live soak is **HARD STOP 4**. Before enabling, also clear the **§H residual
  UOA-enablement set** (the WP10 council review found ≥6 GC pins on the tap path, not one — see §H,
  corrected; the backfill-seeder premium multiplier was resolved in WP10 FIX-B #3; the UOA/cob template
  sections are now wired).
```

NEW:
```markdown
- **WP8 ES/NQ UOA source — FLIPPED ON 2026-07-11 (observe). Your market-open soak checklist
  (HARD STOP 4).** `products/es.py` / `nq.py` carry the probe-confirmed CME options-on-futures UOA
  source (micros MES/MNQ excluded); the de-gold set (§H items 1–6 plus the NEW E1/E2
  exchange-scoped wildcards) landed and `features.uoa` is **true** in `es-draft.yaml` /
  `nq-draft.yaml` (`mode: observe` — every outbound send still chokes at `telegram/bot.py`;
  persistence runs, which IS the observe corpus). Offline gates passed; the following are YOUR
  validation steps at the first market-open session:
  1. **First-hour discovery audit.** Per product, the first discovery log shows
     `discovered>0 matched>0` with only ES*/EW*/E{w}{A-D}/QN*/NQ* roots; every
     `subscribe_options_underlying` carries an ES*/NQ* quarterly underlying; zero OG/GC symbols.
     Eyeball the `Discovery excluded unsupported option instruments: product=N` line — a large
     product-reject count on day one means the monthly_roots/product_code mapping needs a
     one-line correction.
  2. **Expiry-rule empirical lock (deferred from the Saturday flip — market was closed).** Capture
     ONE discovery reply per product and diff the bridge's real per-root expirations against the
     computed DRAFT rules (monthly = 3rd Friday w/ holiday walk-back; EW{n}/QN{n} = nth Friday;
     EW/QN = last business day; E{w}{A-D} = nth weekday, A=Mon…D=Thu) before trusting replayed
     DTE. Any mismatch → correct `EquityIndexOptionSymbology.resolve_expiry_datetime` + its tests
     (`tests/options/test_equity_expiry_resolution.py`) in the same commit.
  3. **Expiry-week settlement check (B1b DRAFT).** In the first quarterly expiry week (Sep 2026),
     confirm every discovered root family actually streams; a silent family ⇒ flip that family's
     inclusive/strict rule in `settlement_contract`.
  4. **Walltime flag (Q2 decision).** ALL ES/NQ families carry a single 15:00 America/Chicago
     expiry walltime; AM-settled monthlies (~8:30 CT SOQ) are mis-timed ~6.5h in REPLAYED sub-day
     DTE only (live-tap expiry comes from bridge discovery). Split `RithmicOptionsSpec` into
     per-family walltimes if soak evidence demands it. Strike-interval fields remain drafts to
     finalize during the soak.
  5. **DB spot-check.** New `options_trades` rows carry `underlying` ∈ {ES,NQ} + plausible CME
     expirations; `uoa_events`/`uoa_alerts` rows accrue with ZERO Telegram sends.
  6. **Load watch.** Bridge `ActiveOptionSubscriptionCount` + SlowConsumer logs in the first
     sessions; trim the `E*` daily roots in `es.py` (pre-authorized lever) if symbol count
     strains. Stagger ES/NQ process starts — discovery is serialized on the one shared bridge.
```

## E5.9 `tasks/OPERATOR-TODO.md` — §C deploy rule (EN2 + Q3, LOUD)

OLD:
```markdown
- Any **`mode: live` flip**, **GC relaunch**, or **launching a live-data ES/NQ observe soak**.
```

NEW:
```markdown
- Any **`mode: live` flip**, **GC relaunch**, or **launching a live-data ES/NQ observe soak**.
  - **DEPLOY RULE (E1/E2 — read before ANY relaunch):** once `features.uoa` is live on ES/NQ, NO
    process may join the shared NATS/bridge spine on a pre-E1/E2 image. In particular the future
    **GC relaunch MUST run the E1/E2-patched image** (exchange-scoped
    `rithmic.options.trade.*.{exchange}` wildcards in both the tap and the recorder): GC's option
    grammar ACCEPTS ES daily roots (`E1AN6 C4400` parses as a GC week-1 weekly), so an unpatched
    live GC process would ingest ES daily prints into GC UOA (GC broadcasts live!) and persist
    them as `underlying='GC'` options_trades rows the moment the bridge publishes CME options.
```

## E5.10 `tasks/OPERATOR-TODO.md` — §H residual-set bullet → RESOLVED ledger (EN2)

Replace the whole §H bullet (from `- **WP7b/WP10 — the ES/NQ UOA tap path carries MULTIPLE GC
hardwires` down to and including the `**Correction:** commit `c98f764`'s …` paragraph). After
committing Commits 1–4, run `git log --oneline -5` and substitute the four `<hashN>` placeholders
with the real short hashes (hash1 = Commit 1 "De-gold the CME UOA tap…", hash2 = Commit 2, hash3
= Commit 3, hash4 = Commit 4).

OLD:
```markdown
- **WP7b/WP10 — the ES/NQ UOA tap path carries MULTIPLE GC hardwires (BLOCKS live ES/NQ UOA — the residual
  code-side enablement set).** The WP10 council review corrected the earlier "SOLE remaining blocker" framing:
  the tap discovery seed root is only ONE of ≥6 GC pins on the ES/NQ UOA path. The tap CONSTRUCTS and idles
  correctly under synthetic mode (WP8 gate) — the config allow-lists (`option_products`/`weekly_option_products`)
  ARE spec-correct (ES/EW roots from `uoa_source`), and the symbology + multiplier + callback wiring are done —
  but the following GC pins must be de-golded **together** BEFORE `features.uoa` is flipped for a live ES/NQ tap.
  They were left untouched on purpose (outside WP7b's grep-anchor scope; touching the GC hot path risks
  byte-identity). Fold the whole set into the post-probe live-enablement change (hard stop 4):
  1. **Discovery seed codes** — `NatsOptionsFeed._candidate_option_contracts`
     (`options/feeds/nats_options_feed.py:994-1024`) builds `"OG" + contract.symbol[2:]` off `self._calendar`,
     so ES/NQ would send `OGU6`-style seeds instead of `ES`/`EW`. De-gold to the spec's monthly roots.
  2. **Underlying resolution** — `_underlying_for_root` (`:258-266`) returns `"GC" + root[2:]`.
  3. **Calendar** — `self._calendar = GC.calendar` (`:126`), the source feeding items 1 + 2.
  4. **Market-hours gate** — `_market_open()` (`:32-34`) returns `GC.market_hours.is_open()`; used by the
     discovery/recalibration gate (`:1204`) and the feed status (`:1245`), so the ES/NQ tap can report wrong
     status / retry during the 16:15–16:30 CME equity-futures halt.
  5. **Recorder options underlying (report B2)** — `main.py:1335` passes `options_settings.rithmic_underlying`
     (default GC / blank) into `CaptureRecorder`, which stamps it on every options row (`recorder/capture.py:355`);
     replay propagates it (`backfill/seeder.py`). Stamp from the active options/uoa spec instead
     (`_rec_uoa_spec` is already resolved at `main.py:1328`). Inert until the Rithmic options capture runs.
  6. **Seeder replay expiry (report B3)** — `backfill/seeder.py:419` falls back to GC monthly/weekly + 12:30 CT
     expiry rules for replayed ES/NQ prints (`EquityIndexOptionSymbology` has no `resolve_expiry_datetime`),
     yielding wrong DTE. Live-tap expiry comes from bridge discovery, so this bites replay only.

  **Correction:** commit `c98f764`'s "discovery roots from `uoa_source`" message describes ONLY the client-side
  discovery FILTER (the `option_products` allow-list), NOT the seed-code derivation in item 1 — the emitted
  seeds are still GC/OG. The `_market_open()` GC-pin (item 4) is contained today by main's product-hours
  supervisor; items 5–6 are inert until `features.uoa` runs the Rithmic options capture/replay.
```

NEW:
```markdown
- **WP7b/WP10 — ES/NQ UOA tap GC hardwires — ALL RESOLVED 2026-07-11 (the flip landed).** The ≥6
  GC pins the WP10 council review catalogued were de-golded together, plus TWO NEW cross-process
  fixes the council set missed (E1/E2), and `features.uoa` was flipped true for ES/NQ (observe).
  Per-item disposition (commits on `symbol-agnostic`):
  1. **Discovery seed codes — RESOLVED (`<hash1>`).** `EquityIndexOptionSymbology.
     candidate_monthly_contracts` (serial+quarterly option-expiry walk, first two months whose
     adjusted 3rd Friday ≥ today) feeds `_candidate_option_contracts` via getattr strategy
     discovery; GC keeps its OG pair derivation.
  2. **Underlying resolution — RESOLVED (`<hash1>`).** `settlement_contract` (monthly inclusive
     `>=` via `get_front_month(expiry-1d)`; weekly/daily/EOM strict `>` via
     `get_front_month(expiry)`) feeds `_underlying_for_root`; GC keeps the OG embed +
     discovery-anchored weekly logic. DRAFT expiry-week rule — soak item 3 in §B.
  3. **Calendar — RESOLVED (`<hash1>`).** `NatsOptionsFeed(calendar=…)` threaded from the
     ProductSpec by `create_uoa_tap_feed` (which also pins the discovery-fallback contract to the
     product front month); `None` → GC.calendar, byte-identical.
  4. **Market-hours gate — RESOLVED (`<hash1>`).** Module-level `_market_open()` deleted; the
     discovery-retry gate and `is_market_open()`/FeedStatus read the instance market hours (ES/NQ
     honor the 16:15–16:30 ET halt + CME-equity holidays); `None` → GC.market_hours.
  5. **Recorder options underlying — RESOLVED (`<hash3>`).** `main.py` stamps
     `options_underlying` from the active spec's UOA source (`_rec_uoa_spec.underlying`); GC ==
     env default, byte-identical rows.
  6. **Seeder replay expiry — RESOLVED (`<hash2>`).** `EquityIndexOptionSymbology.
     resolve_expiry_datetime` (DRAFT rules: 3rd-Friday walk-back monthlies, nth-Friday weeklies,
     EOM last business day, E{w}{A-D} dailies, single 15:00 CT walltime) is getattr-discovered by
     the seeder with zero seeder changes. DRAFT dates + walltime — soak items 2/4 in §B.
  - **NEW: E1 (`<hash1>`) / E2 (`<hash3>`) — exchange-scoped options wildcards.** The tap and the
    recorder subscribe `rithmic.options.trade.*.{exchange}` instead of `.>`: GC's grammar ACCEPTS
    ES daily roots (`E1AN6 C4400` parses as a GC week-1 weekly), so an unscoped live GC process
    would ingest CME prints into GC UOA + options_trades the moment ES/NQ publish. GC's delivered
    stream today is byte-identical (only COMEX prints exist). **See the §C DEPLOY RULE** — the GC
    relaunch image MUST carry E1/E2. Optional follow-up only (deferred — touches the GC hot
    path): harden `parse_option_symbol`'s weekly acceptance to the real OG1-5/G{1-5}{M,T,W,R}
    product set.
  - **Watchdog/override/log minors — RESOLVED (`<hash4>`).** `python -m booksmart.monitoring`
    loads `.env`; `RITHMIC_CONTRACT_OVERRIDE` is validated + normalized against the profile
    product (`SYMBOL:EXCHANGE`); the options-feed failure branch logs the EFFECTIVE provider;
    `gc_market_closed` → `market_closed`; the fusion.py grid comment reads the real template
    grids (ES 16×0.25=$4, NQ 60×0.25=$15).
```

## Commit 5 gate

```bash
PYTHONPATH=src python -m pytest tests/integration/test_wp8_boot_smoke.py \
  tests/options/test_uoa_tap_wiring.py tests/test_wp10_fix_b_esnq.py -q   # fully green

# Doc/profile grep proofs:
grep -rn "SOLE remaining blocker" tasks/OPERATOR-TODO.md          # MUST print nothing
grep -n "uoa: false" config/profiles/es-draft.yaml config/profiles/nq-draft.yaml  # MUST print nothing
grep -n "uoa" config/profiles/gc.yaml   # MUST show ONLY the delivery thread id line ("uoa: 2"), no features change
git diff HEAD~4 --stat -- services/rithmic-bridge   # MUST print nothing (zero bridge changes)

# Substitute <hash1>..<hash4> in tasks/OPERATOR-TODO.md with the real short hashes
# (git log --oneline -5) BEFORE committing.
grep -n "<hash" tasks/OPERATOR-TODO.md              # MUST print nothing

# Full-suite diff gate (N=5): comm output MUST be empty.

git add -A
git commit -m "Enable features.uoa for ES/NQ observe soaks"
```

**STOP-IF (Commit 5):** any net-new failure; `gc.yaml`'s features line changes (it must NOT gain
a uoa key); the boot smoke shows a GC tap gate opening; any `mode:` line changes in any profile
(observe/live must be byte-identical to before this sheet); any `<hashN>` placeholder survives.

Note: `docs/es-nq-options-symbology-probe.md`'s "features.uoa stays false" statement (~line 40)
is a historical probe record — leave it untouched.

---

## Epilogue (after Commit 5)

1. Re-run the Step-0 diff one final time against `/tmp/uoa-preflight.txt` — must be empty.
2. Per project instructions, run `graphify update .` to refresh the knowledge graph (AST-only).
3. Report: the 5 commit hashes, the pre-flight drift lines (if any), and confirmation that every
   gate grep printed nothing. The Monday operator steps live in `tasks/OPERATOR-TODO.md` §B
   (soak checklist) and §C (deploy rule) — do NOT attempt them.

### Known facts baked into this sheet (do not re-derive)

- `EquityIndexContractCalendar.get_front_month(d)` returns the first quarterly with
  `d < first_notice_date` and equity FND == expiry — hence monthly `get_front_month(expiry-1d)`
  is inclusive (ESU6 option → ESU6 future on 2026-09-18) and weekly `get_front_month(expiry)` is
  strict (EW3U6 2026-09-18 → ESZ6). Verified against `core/contract_calendar.py`.
- `calculate_expiry` walks the 3rd Friday back off `_is_business_day` (Juneteenth 2026-06-19 →
  06-18; observed Independence Day 2026-07-03 is also a holiday).
- `resolve_option_year(6, as_of=2026-07-11)` → 2026 (`year < reference.year` bumps a decade —
  2026 is not < 2026).
- 15:00 America/Chicago = 20:00 UTC in July (CDT), 21:00 UTC in January (CST);
  12:30 CT (GC) = 17:30 UTC in summer.
- `tests/test_nats_options_feed_sprint.py` DID monkeypatch the module-level `_market_open` at
  three sites (the design assumed none) — E1.17–E1.20 are the corrective edits; no other test or
  src file references it (`monitoring/service._market_open` is a different module, untouched).
- The recorder/`capture.py` `_options_trade_row` parse-gate PASSES `'E1AN6 C4400'` under GC's
  grammar — that is WHY E1/E2 exist; do not "fix" the grammar (deferred operator option).
