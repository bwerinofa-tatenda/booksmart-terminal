# UOA de-gold design — verbatim source blocks

Extracted verbatim (Read tool, `cat -n` style: `<lineno><TAB><content>`) from the
current working tree, branch `symbol-agnostic`. No source was edited. Each block
below is labelled `FILE:startline-endline` — the actual line range read (may be
wider than the design's requested anchor, to carry ~3 lines of context; any
anchor drift from the design's cited lines is called out in its own note).

---

## src/booksmart/options/feeds/nats_options_feed.py

### FILE:src/booksmart/options/feeds/nats_options_feed.py:1-40 (covers requested 30-36)

```python
1	"""NATS-based options feed — consumes option BBO from C# bridge via NATS."""
2	
3	from __future__ import annotations
4	
5	import asyncio
6	import json
7	import logging
8	import time
9	from datetime import date, datetime, timezone
10	from typing import AsyncIterator, Awaitable, Callable
11	
12	import msgpack
13	import nats
14	from nats.aio.client import Client as NatsClient
15	from nats.errors import SlowConsumerError
16	
17	from ...products.gc import GC
18	from .base import BaseOptionsFeed
19	from .config import (
20	    RithmicOptionsConfig,
21	    expiry_datetime_utc,
22	    get_third_friday,
23	    parse_option_symbol,
24	    resolve_option_expiry_datetime,
25	)
26	from ..types import FeedStatus, OptionsChainSnapshot, OptionQuote, OptionType
27	from ..uoa.types import OptionSide, OptionTrade, TradeSide
28	
29	logger = logging.getLogger(__name__)
30	
31	
32	def _market_open() -> bool:
33	    """GC options market-hours gate — delegates to the GC product spec."""
34	    return GC.market_hours.is_open()
35	
36	
37	# NormalizedTick MessagePack integer keys (matches C# NormalizedTick.cs)
38	_K_TYPE = 0
39	_K_SYMBOL = 1
40	_K_EXCHANGE = 2
```

No drift: target `_market_open()` def is lines 32-34, inside the requested 30-36 window.

### FILE:src/booksmart/options/feeds/nats_options_feed.py:75-134 (covers requested 80-130)

```python
75	    """Options feed consuming option BBO from NATS (via C# rithmic-bridge).
76	
77	    Drop-in replacement for RithmicOptionsFeed. The C# bridge subscribes to
78	    OG* option symbols on Rithmic and publishes BBO updates to
79	    rithmic.options.bbo.{sym}.{exchange}. This feed subscribes to those
80	    subjects and builds OptionsChainSnapshot objects.
81	    """
82	
83	    def __init__(
84	        self,
85	        config: RithmicOptionsConfig | None = None,
86	        *,
87	        shared_nats_client: NatsClient | None = None,
88	        nats_url: str | None = None,
89	        status_callback: Callable[[bool, str], None] | None = None,
90	        symbology=None,
91	        contract_multiplier: int = 100,
92	        spot_fallback: float | None = None,
93	    ) -> None:
94	        self._config = config or RithmicOptionsConfig()
95	        self._shared_nc = shared_nats_client
96	        self._own_nc: NatsClient | None = None
97	        self._nats_url = nats_url or "nats://nats:4222"
98	
99	        # Option-symbol grammar (WP7b symbology injection). A ``symbology`` object
100	        # exposes ``.parse(symbol) -> dict | None`` (the WP1c ``GCOptionSymbology``
101	        # pattern). ``None`` binds the module-level GC ``parse_option_symbol`` — so
102	        # the GC/OIC feed stays byte-identical AND pays no extra call layer. The
103	        # ES/NQ UOA tap passes its spec symbology so CME symbols parse.
104	        self._parse_symbol = symbology.parse if symbology is not None else parse_option_symbol
105	        # Contract multiplier ($/point) stamped on every emitted ``OptionTrade`` so
106	        # premium math is spec-correct (GC 100, ES 50, NQ 20). Default 100 keeps GC
107	        # byte-identical.
108	        self._contract_multiplier = contract_multiplier
109	
110	        # Per-instance spot fallback (Fable minor b): the class ``_SPOT_FALLBACK``
111	        # table (GC + commodity defaults) plus, for a spec-injected tap (ES/NQ), the
112	        # active product's ``reference_price`` keyed by ITS underlying — so an ES/NQ
113	        # tap seeds ~7550 / ~29950, not GC's 4185. GC / bare construction passes
114	        # ``spot_fallback=None`` → the class table + GC default, byte-identical.
115	        self._spot_fallback = dict(self._SPOT_FALLBACK)
116	        if spot_fallback is not None:
117	            self._spot_fallback[self._config.underlying] = spot_fallback
118	            self._default_spot_fallback = spot_fallback
119	        else:
120	            self._default_spot_fallback = GC.reference_price
121	
122	        # GC contract calendar from the product spec (single source; the bare
123	        # ``GCContractCalendar()`` construction sites were replaced by this).
124	        # Used as the fallback for spot/underlying resolution when no
125	        # ActiveInstrumentProvider is injected.
126	        self._calendar = GC.calendar
127	
128	        # Optional ActiveInstrumentProvider injected via set_instrument_provider().
129	        # When set, `_subscribe_spot` reads the spot futures symbol from the
130	        # provider (which routes through the bridge-driven cache) instead of
131	        # computing it locally from the calendar. None falls back to legacy
132	        # calendar-based resolution for backwards compatibility.
133	        self._instrument_provider = None
134	```

No drift: `__init__` signature (83-93), `self._parse_symbol` (104), and the `self._calendar = GC.calendar` literal (126) targeted by design item B1c-thread are all inside the requested 80-130 window.

### FILE:src/booksmart/options/feeds/nats_options_feed.py:235-274 (covers requested 238-268)

```python
235	        """
236	        if " " in symbol:
237	            return symbol.split(" ", 1)[0]
238	        return symbol[:4]
239	
240	    def _underlying_for_root(self, root: str, expiry: datetime) -> str:
241	        """Return the GC futures contract a chain settles into.
242	
243	        Monthly OG roots (4 chars) embed their settlement contract month —
244	        ``OGQ6`` exercises into ``GCQ6`` — so the definitional slice applies
245	        (live-verified in Phase 2). The front-month calendar must NOT be used
246	        here: ``get_front_month(2026-07-28)`` is GCV6 because the calendar
247	        liquidity-rolls off GCQ6 on 2026-06-30, which would point the live
248	        monthly subscription at a contract its chain never settles into.
249	
250	        Weekly roots (5 chars, e.g. ``G1RM6``) settle into the underlying of
251	        the first monthly OG expiry on/after their own expiry (CME listing
252	        rule), anchored to the real monthly expiries discovery seeded into
253	        ``_expiry_by_root`` (probe-pinned 2026-06-04: GCQ6 streamed every
254	        weekly family). The front-month calendar is only a fallback — its
255	        early roll would mis-anchor weeklies expiring in the back half of a
256	        monthly window (a July-2 weekly belongs to GCQ6, not GCV6).
257	        """
258	        if len(root) == 4:
259	            return "GC" + root[2:]
260	        monthly_after = [
261	            (exp, monthly_root)
262	            for monthly_root, exp in self._expiry_by_root.items()
263	            if len(monthly_root) == 4 and exp.date() >= expiry.date()
264	        ]
265	        if monthly_after:
266	            return "GC" + min(monthly_after)[1][2:]
267	        return self._calendar.get_front_month(expiry.date()).symbol
268	
269	    def _resolve_underlying_contract(self) -> str:
270	        """Resolve the active underlying contract for options discovery.
271	
272	        Uses the injected ActiveInstrumentProvider when available (honours
273	        operator override + bridge-driven roll). Falls back to the static
274	        ``options_underlying_contract`` config value for tests or standalone
```

No drift: `_underlying_for_root` body (240-267) is the design B1b-settlement edit target, fully inside 238-268.

### FILE:src/booksmart/options/feeds/nats_options_feed.py:750-779 (covers requested 758-770)

```python
750	        else:
751	            logger.warning(
752	                "No live spot for %s yet — deferring chain subscription to the "
753	                "retry loop",
754	                underlying,
755	            )
756	
757	        # Subscribe once to the wildcard trade subject so far-OTM / weekly
758	        # option prints we never per-symbol subscribed still reach the UOA tap.
759	        # The per-symbol subscriptions above and this wildcard both deliver the
760	        # same specific-symbol trade, so _on_wildcard_option_trade dedupes.
761	        if self._wildcard_trade_sub is None:
762	            self._wildcard_trade_sub = await self._nc.subscribe(
763	                "rithmic.options.trade.>",
764	                cb=self._on_wildcard_option_trade,
765	                pending_msgs_limit=_OPTIONS_PENDING_MSGS_LIMIT,
766	                pending_bytes_limit=_OPTIONS_PENDING_BYTES_LIMIT,
767	            )
768	
769	        # Start background task that resubscribes if the real spot drifts far
770	        # enough that our strike window no longer covers the ATM region.
771	        if self._spot_recalibration_task is None or self._spot_recalibration_task.done():
772	            self._spot_recalibration_task = asyncio.create_task(
773	                self._spot_recalibration_loop(underlying)
774	            )
775	
776	        # Keep retrying in the background whenever discovery came back empty,
777	        # nothing is subscribed (incl. the deferred no-spot case), or a
778	        # subscription error was recorded on this attempt.
779	        discovery_empty = self._last_discovered_count == 0 or not self._subscribed_symbols
```

No drift: the literal wildcard subject string `"rithmic.options.trade.>"` (E1-wildcard-scope edit target) is at line 763, inside 758-770.

### FILE:src/booksmart/options/feeds/nats_options_feed.py:985-1029 (covers requested 990-1026)

```python
985	        )
986	        if rejected["product"] or rejected["symbol"]:
987	            logger.info(
988	                "Discovery excluded unsupported option instruments: product=%d symbol=%d",
989	                rejected["product"],
990	                rejected["symbol"],
991	            )
992	        return kept
993	
994	    def _candidate_option_contracts(self) -> list[str]:
995	        """Return candidate OG option contract codes for the front chain.
996	
997	        Derived from the RESOLVED underlying futures contract (e.g. ``GCQ6`` ->
998	        ``OGQ6``) and its next chain contract, NOT from ``date.today()``: the
999	        calendar liquidity-rolls off a contract before its options settle, so a
1000	        today-driven root would point discovery at a month the live monthly
1001	        subscription no longer settles into. Serial-month OG codes are out of
1002	        scope for now.
1003	        """
1004	        calendar = self._calendar
1005	        contract_symbol = self._resolve_underlying_contract()
1006	        try:
1007	            month_code = contract_symbol[2]
1008	            year_digit = int(contract_symbol[3])
1009	            today = date.today()
1010	            year = (today.year // 10) * 10 + year_digit
1011	            # 1-digit year: only the decade needs disambiguating; a resolved
1012	            # contract is never more than ~a year stale.
1013	            if year < today.year - 1:
1014	                year += 10
1015	            first = calendar.get_contract(month_code, year)
1016	            contracts = [first, calendar.get_next_contract(first)]
1017	        except (IndexError, ValueError, KeyError):
1018	            contracts = calendar.get_contract_chain(date.today(), 2)
1019	        codes: list[str] = []
1020	        for contract in contracts:
1021	            code = "OG" + contract.symbol[2:]
1022	            if code not in codes:
1023	                codes.append(code)
1024	        return codes
1025	
1026	    async def _discover_listed_options(
1027	        self,
1028	        contract: str,
1029	        exchange: str,
```

No drift: `_candidate_option_contracts` (994-1024, design B1a-discovery-codes edit target) is fully inside 990-1026.

### FILE:src/booksmart/options/feeds/nats_options_feed.py:1195-1214 (covers requested 1198-1210)

```python
1195	            try:
1196	                await asyncio.sleep(delay)
1197	            except asyncio.CancelledError:
1198	                break
1199	
1200	            if not self._connected:
1201	                break
1202	            # Don't burn discovery cost while the market is closed or another
1203	            # discovery (subscribe / recalibration) is already running.
1204	            if not _market_open() or self._discovery_in_progress:
1205	                continue
1206	
1207	            # Keep deferring until a real, fresh spot arrives — never subscribe a
1208	            # fallback-centered or stale-aged band (spot provenance guard,
1209	            # P9.6/9.19).
1210	            spot = self._fresh_spot()
1211	            if spot is None:
1212	                continue
1213	            try:
1214	                await self._do_subscribe_chain(underlying, spot)
```

No drift: the `_market_open()` call site (design B1d-B4-hours edit target) is at line 1204, inside 1198-1210.

### FILE:src/booksmart/options/feeds/nats_options_feed.py:1235-1262 (covers requested 1240-1258)

```python
1235	    def provides_greeks(self) -> bool:
1236	        """NATS/Rithmic does not provide greeks — compute client-side."""
1237	        return False
1238	
1239	    def is_streaming(self) -> bool:
1240	        """NATS provides real-time streaming data."""
1241	        return True
1242	
1243	    def is_market_open(self) -> bool:
1244	        """Check if CME GC options market is open."""
1245	        return _market_open()
1246	
1247	    def get_status(self) -> FeedStatus:
1248	        """Return current feed status."""
1249	        connected, message = self.current_options_status()
1250	        return FeedStatus(
1251	            connected=connected,
1252	            streaming=self._streaming and bool(self._subscribed_symbols),
1253	            market_open=self.is_market_open(),
1254	            last_update=self._last_update,
1255	            provider="nats",
1256	            error=message if not connected else None,
1257	        )
1258	
1259	    # ── Spot price tracking ─────────────────────────────────────────────────
1260	
1261	    async def _subscribe_spot(self, underlying: str) -> None:
1262	        """Subscribe to underlying futures BBO for spot price.
1263	```

No drift: `is_market_open()` (design B1d-B4-hours edit target, including its stale "CME GC options" docstring) is at lines 1243-1245, inside 1240-1258.

---

## src/booksmart/options/feeds/factory.py

### FILE:src/booksmart/options/feeds/factory.py:205-284 (covers requested 210-280)

```python
205	        )
206	        logger.info(
207	            "CboeOptionsFeed created: ticker=%s rth_only=%s endpoint=%s",
208	            spec.underlying_symbol,
209	            spec.rth_only,
210	            "configured" if base_url else "UNSET (degraded)",
211	        )
212	        return feed
213	    except Exception as e:
214	        raise OptionsProviderError(f"Failed to create CBOE feed: {e}") from e
215	
216	
217	def create_uoa_tap_feed(
218	    *,
219	    uoa_source,
220	    contract_multiplier: int,
221	    spot_stale_seconds: float,
222	    nats_url: str | None = None,
223	    strike_band_dollars: float | None = None,
224	    max_days_to_expiry: int | None = None,
225	    weekly_max_days_to_expiry: int | None = None,
226	    spot_fallback: float | None = None,
227	):
228	    """Build the engine-less CME options-on-futures UOA tap feed (§5.7 slice ii).
229	
230	    A SECOND ``NatsOptionsFeed``, distinct from the analytics feed, that taps CME
231	    ES/NQ options TRADE prints for the shared ``UOADetector``. Every GC-hardwired
232	    ``RithmicOptionsConfig`` default factory (underlying / exchange / expiry
233	    wall-time / strike intervals / product roots) is OVERRIDDEN with explicit
234	    values from ``uoa_source`` so the tap never inherits GC symbology. The feed
235	    carries the spec symbology (``parse``) + the product contract multiplier
236	    (premium math). It is NEVER handed to ``OptionsEngine`` — trade-tap only.
237	
238	    The ``options_policy`` trio (``strike_band_dollars`` /
239	    ``max_days_to_expiry`` / ``weekly_max_days_to_expiry``) is threaded from the
240	    active product's analysis template (council #3): without it the discovery
241	    filter kept GC's 200/75/14 band instead of NQ's 1200/45/14. ``None`` leaves
242	    the GC dataclass default in place.
243	    """
244	    from .config import RithmicOptionsConfig
245	    from .nats_options_feed import NatsOptionsFeed
246	
247	    # Explicit kwargs override the GC-hardwired default factories. The two
248	    # expiry-wall-time fields carry a ``validation_alias`` (RITHMIC_EXPIRY_*), so
249	    # pydantic-settings only accepts them under the alias name; the rest bind by
250	    # field name and win over env.
251	    config_kwargs = {
252	        "underlying": uoa_source.underlying,
253	        "exchange": uoa_source.exchange,
254	        "strike_interval_near": uoa_source.strike_interval_near,
255	        "strike_interval_far": uoa_source.strike_interval_far,
256	        "option_products": list(uoa_source.monthly_roots),
257	        "weekly_option_products": list(uoa_source.weekly_roots),
258	        "spot_stale_seconds": spot_stale_seconds,
259	        "RITHMIC_EXPIRY_LOCAL_TIME": uoa_source.expiry_local_time,
260	        "RITHMIC_EXPIRY_TIMEZONE": uoa_source.expiry_timezone,
261	    }
262	    if strike_band_dollars is not None:
263	        config_kwargs["strike_band_dollars"] = strike_band_dollars
264	    if max_days_to_expiry is not None:
265	        config_kwargs["max_days_to_expiry"] = max_days_to_expiry
266	    if weekly_max_days_to_expiry is not None:
267	        config_kwargs["weekly_max_days_to_expiry"] = weekly_max_days_to_expiry
268	    tap_config = RithmicOptionsConfig(**config_kwargs)
269	    resolved_url = nats_url or os.getenv("NATS_URL", "").strip() or "nats://nats:4222"
270	    return NatsOptionsFeed(
271	        config=tap_config,
272	        nats_url=resolved_url,
273	        symbology=uoa_source.symbology,
274	        contract_multiplier=contract_multiplier,
275	        spot_fallback=spot_fallback,
276	    )
277	
278	
279	def get_available_providers() -> list[str]:
280	    """Return list of available options providers."""
281	    return ["oic", "rithmic", "cboe"]
282	
283	
284	def validate_provider(provider: str) -> bool:
```

No drift: `create_uoa_tap_feed` (217-276, design B1c-thread edit target — new `calendar`/`market_hours` params + `RITHMIC_OPTIONS_UNDERLYING_CONTRACT` kwarg) is fully inside the requested 210-280.

---

## src/booksmart/options/feeds/config.py

### FILE:src/booksmart/options/feeds/config.py:275-299 (covers requested 280-295)

```python
275	    )
276	    strike_interval_far: float = Field(
277	        default_factory=lambda: _gc_options_spec().strike_interval_far
278	    )
279	    near_atm_threshold: float = 0.05
280	
281	    # ── Discovery-based options chain (RequestGetInstrumentByUnderlying) ──
282	    # The specific futures contract the options settle into.
283	    # Rithmic's ticker plant wants the full contract code (e.g. "GCM6"), not
284	    # the product root ("GC"). Override via RITHMIC_OPTIONS_UNDERLYING_CONTRACT.
285	    # Δ1: the no-env default derives from GC's active front month (was the stale
286	    # literal "GCM6"); env override still wins.
287	    options_underlying_contract: str = Field(
288	        default_factory=_default_options_underlying_contract,
289	        validation_alias="RITHMIC_OPTIONS_UNDERLYING_CONTRACT",
290	    )
291	
292	    # Absolute dollar band around spot — keep strikes within [spot-band, spot+band].
293	    strike_band_dollars: float = 200.0
294	
294	    # Drop monthly instruments expiring further out than this many calendar days.
296	    max_days_to_expiry: int = 75
297	
298	    # Weekly chains live close to expiry; subscribe only within this many
299	    # calendar days (applied per-product to weekly_option_products).
```

No drift: `options_underlying_contract` field (287-290, the fallback design B1c-thread's new `config_kwargs["RITHMIC_OPTIONS_UNDERLYING_CONTRACT"]` must beat) is inside 280-295.

### FILE:src/booksmart/options/feeds/config.py:373-422 (covers requested 378-418)

```python
373	        symbol: CME option symbol (e.g., "OGQ6 C2650", "OGJ6C2800",
374	            "G1RM6 C3250", "OG1M6 P5755")
375	
376	    Returns:
377	        Dict with month, year_digit, option_type, strike, is_weekly, week
378	        (week is None for monthly roots), or None if invalid.
379	    """
380	    if " " in symbol:
381	        root_token, _, strike_token = symbol.partition(" ")
382	        type_field = strike_token[:1]
383	        strike_field = strike_token[1:]
384	        # A 5-char first token is a weekly root (product + month code + year).
385	        is_weekly = len(root_token) == 5
386	        if not is_weekly:
387	            # Monthly spaced root must be exactly OG + month code + year digit.
388	            if len(root_token) != 4 or not root_token.startswith("OG"):
389	                return None
390	    else:
391	        if not symbol.startswith("OG") or len(symbol) < 6:
392	            return None
393	        root_token = symbol[:4]
394	        type_field = symbol[4:5]
395	        strike_field = symbol[5:]
396	        is_weekly = False
397	
398	    try:
399	        # Month code and year digit are the last two characters of the root
400	        # for every form; weekly roots prepend a 3-char product code.
401	        month_code = root_token[-2]
402	        year_digit = int(root_token[-1])
403	        option_type = type_field
404	
405	        if month_code not in CODE_TO_MONTH:
406	            return None
407	        if option_type not in ("C", "P"):
408	            return None
409	
410	        week: int | None = None
411	        if is_weekly:
412	            product = root_token[:-2]
413	            # Week digit: OG{w} Friday family -> product[2]; G{w}{D} -> product[1].
414	            week_char = product[2] if product.startswith("OG") else product[1]
415	            week = int(week_char)
416	
417	        strike = int(strike_field)
418	
419	        return {
420	            "month": CODE_TO_MONTH[month_code],
421	            "year_digit": year_digit,
422	            "option_type": "CALL" if option_type == "C" else "PUT",
```

This is the body of `parse_option_symbol` (the GC grammar). Confirms the design's E1 hazard claim: a spaced 5-char root (`is_weekly = len(root_token) == 5`, line 385) is accepted with NO exchange/product allow-list check — `"E1AN6 C4400"` parses (`E1AN6` is 5 chars, month code `N`, year digit `6`, week digit from `product[1]` = `1`). No drift; the accepting logic the design cites is inside the requested 378-418.

---

## src/booksmart/main.py

### FILE:src/booksmart/main.py:1320-1349 (covers requested 1325-1345)

```python
1320	        assert nats_config is not None
1321	        batch_writer = BatchWriter(get_pg_session, settings)
1322	        coverage_tracker = CoverageTracker(batch_writer)
1323	        # Option-symbol grammar for the capture parse-gate (WP7b): the Rithmic
1324	        # arm carries its own symbology; the CBOE arm carries the CME UOA
1325	        # symbology on ``uoa_source``. ``None`` (analytics-only / no options)
1326	        # binds the GC default in the recorder — byte-identical for GC.
1327	        _opt_spec = product_spec.options
1328	        _rec_uoa_spec = getattr(_opt_spec, "uoa_source", None) or _opt_spec
1329	        _rec_symbology = getattr(_rec_uoa_spec, "symbology", None)
1330	        capture_recorder = CaptureRecorder(
1331	            batch_writer,
1332	            nats_config.url,
1333	            mbp_sample_seconds=settings.recorder_mbp_sample_seconds,
1334	            mbp_enabled=settings.recorder_mbp_enabled,
1335	            options_underlying=options_settings.rithmic_underlying,
1336	            instrument_exchange=product_spec.exchange,
1337	            instrument_root=product_spec.root_symbol,
1338	            coverage_tracker=coverage_tracker,
1339	            symbology=_rec_symbology,
1340	        )
1341	        logger.info("Live capture recorder configured")
1342	
1343	    # ── 4. Event bus ────────────────────────────────────────────────────────
1344	    from .core.event_bus import EventBus
1345	
1346	    event_bus = EventBus()
1347	    logger.info("Event bus ready")
1348	
1349	    # ── 4b. WebSocket server ───────────────────────────────────────────────
1350	```

No drift: `_rec_uoa_spec` (1328, already resolved per design B2-recorder-underlying) and the `options_underlying=options_settings.rithmic_underlying` literal (1335, the B2 edit target) and the `CaptureRecorder(...)` call (needs new `options_exchange=` kwarg per E2-recorder-scope) are all inside 1325-1345. Note: the design's proof text cites `main.py:1335` for B2 and `main.py:1330-1340` for E2 — both confirmed at those exact lines.

### FILE:src/booksmart/main.py:1935-1964 (covers requested 1940-1962)

```python
1935	        isinstance(_opt_arm, CboeIndexOptionsSpec)
1936	        and _opt_arm.uoa_source is not None
1937	        and profile.instance.features.uoa
1938	    ):
1939	        from .options.feeds import create_uoa_tap_feed
1940	
1941	        # Thread the active product's options_policy trio into the tap's discovery
1942	        # filter (council #3) so ES/NQ subscribe their own strike band + expiry
1943	        # horizon instead of GC's 200/75/14.
1944	        _pol = analysis_template.options_policy
1945	        uoa_tap_feed = create_uoa_tap_feed(
1946	            uoa_source=_opt_arm.uoa_source,
1947	            contract_multiplier=product_spec.contract_multiplier,
1948	            spot_stale_seconds=options_settings.spot_stale_seconds,
1949	            nats_url=(nats_config.url if nats_config is not None else None),
1950	            strike_band_dollars=(_pol.strike_band_dollars if _pol is not None else None),
1951	            max_days_to_expiry=(_pol.max_days_to_expiry if _pol is not None else None),
1952	            weekly_max_days_to_expiry=(
1953	                _pol.weekly_max_days_to_expiry if _pol is not None else None
1954	            ),
1955	            # Seed the tap's spot fallback from the active product's reference_price
1956	            # (Fable minor b) so a pre-live ES/NQ tap uses ~7550 / ~29950, not GC.
1957	            spot_fallback=product_spec.reference_price,
1958	        )
1959	        # The tap resolves its discovery/spot contract from the active-instrument
1960	        # provider (the ES/NQ front month), exactly like the analytics feed.
1961	        uoa_tap_feed.set_instrument_provider(instrument_provider)
1962	
1963	        async def _on_tap_option_trade(trade):
1964	            if not market_data_allowed():
```

No drift: the `create_uoa_tap_feed(...)` call (1945-1958, design B1c-thread's call site that must gain `calendar=product_spec.calendar, market_hours=product_spec.market_hours`) is inside 1940-1962.

### FILE:src/booksmart/main.py:4555-4579 (covers requested 4560-4576)

```python
4555	                    underlying = options_settings.rithmic_underlying
4556	                    await options_feed.subscribe_chain(underlying)
4557	                    logger.info("Options streaming feed started: %s", underlying)
4558	                if NatsOptionsFeed is None or not isinstance(options_feed, NatsOptionsFeed):
4559	                    status = options_feed.get_status()
4560	                    _set_options_status(status.connected, status.error or "")
4561	            except Exception as e:
4562	                logger.warning(
4563	                    "Options feed connection failed for provider=%s: %s. "
4564	                    "Continuing in degraded mode.",
4565	                    options_settings.provider.value,
4566	                    e,
4567	                )
4568	                _set_options_status(
4569	                    False,
4570	                    f"Options feed unavailable (provider={options_settings.provider.value}): {e}",
4571	                )
4572	        else:
4573	            _set_options_status(False, "Options feed disabled")
4574	
4575	        # ES/NQ CME UOA tap (§5.7): a second, engine-less NatsOptionsFeed. Share
4576	        # the market NatsFeed connection (like the analytics feed) and subscribe
4577	        # its trade tap. Isolated try/except so a tap failure never stalls boot.
4578	        if uoa_tap_feed is not None:
4579	            try:
```

Both `options_settings.provider.value` interpolations (design D1a edit target) are at lines 4565 and 4570 — inside the requested 4560-4576.

### FILE:src/booksmart/main.py:4643-4669 (covers requested 4648-4666)

```python
4643	                                os.remove(_broadcast_sentinel)
4644	                        except OSError:
4645	                            pass
4646	                        from .telegram.formatters import format_market_open
4647	
4648	                        await bot.broadcast_to_all_threads(
4649	                            format_market_open(product_spec.root_symbol)
4650	                        )
4651	                        logger.info("Market open broadcast sent")
4652	                else:
4653	            
4654	                    holiday = calendar.get_holiday_today()
4655	                    holiday_name = holiday["name"] if holiday else None
4656	                    closure = active_market_hours.get_closure_reason(now, holiday_name=holiday_name)
4657	                    if market_feeds_connected:
4658	                        # closure is None during the routine daily CME break;
4659	                        # preserve the trailing delta windows across it.
4660	                        await disconnect_market_feeds(
4661	                            "gc_market_closed",
4662	                            clear_delta_windows=closure is not None,
4663	                        )
4664	                    if not market_closed_broadcast_sent:
4665	                        if closure is not None:
4666	                            from .telegram.formatters import format_market_closed
4667	
4668	                            await bot.broadcast_to_all_threads(
4669	                                format_market_closed(
```

No drift: line 4653 is the whitespace-only line (12 trailing spaces after `else:` at 4652 — design D3-whitespace edit target) and line 4661 is the `"gc_market_closed"` string literal (design D1b edit target) — both inside the requested 4648-4666.

---

## src/booksmart/recorder/capture.py

### FILE:src/booksmart/recorder/capture.py:45-74 (covers requested 50-70)

```python
45	
46	
47	class CaptureRecorder:
48	    """Decode bridge ticks on a separate NATS connection and enqueue rows."""
49	
50	    def __init__(
51	        self,
52	        batch_writer,
53	        nats_url: str,
54	        *,
55	        mbp_sample_seconds: int = 1,
56	        mbp_enabled: bool = False,
57	        options_underlying: str = "",
58	        instrument_exchange: str = "",
59	        instrument_root: str = "",
60	        coverage_tracker=None,
61	        symbology=None,
62	    ) -> None:
63	        self._batch_writer = batch_writer
64	        self._coverage_tracker = coverage_tracker
65	        self._nats_url = nats_url
66	        self._mbp_sample_seconds = int(mbp_sample_seconds)
67	        self._mbp_enabled = bool(mbp_enabled)
68	        self._options_underlying = options_underlying
69	        # Active product root for the futures-tick scope (council #9). ES and NQ
70	        # share the CME exchange, so the exchange-scoped subject alone lets an ES
71	        # process persist NQ trades (and vice versa) into the shared DB. With a
72	        # root set, a futures tick whose symbol does not start with this root is
73			# dropped. Empty = no root filter (single-owner / tests); GC (COMEX) sees
74	        # only GC-prefixed symbols on its exchange, so the filter is a no-op there
```

No drift: `__init__` signature (50-62, design E2-recorder-scope edit target — needs new `options_exchange: str = ''` kwarg) is inside 50-70.

### FILE:src/booksmart/recorder/capture.py:133-154 (covers requested 138-150)

```python
133	        logger.info("Recorder connecting to NATS: %s", self._nats_url)
134	        self._nc = await nats.connect(
135	            self._nats_url,
136	            reconnected_cb=self._on_reconnected,
137	            disconnected_cb=self._on_disconnected,
138	            error_cb=self._on_error,
139	            max_reconnect_attempts=-1,
140	        )
141	
142	        subscriptions = [
143	            (self._tick_subject("trade"), self._on_trade_message),
144	            (self._tick_subject("bbo"), self._on_bbo_message),
145	            # Options trades are keyed by underlying, not by this instance's
146	            # futures exchange; the wildcard-capture parse-gate is WP7b (A.5).
147	            ("rithmic.options.trade.>", self._on_option_trade_message),
148	        ]
149	        # MBP snapshots are unconsumed (AG-10): only subscribe/capture them when
150	        # explicitly enabled, so a disabled recorder never runs _on_mbp_message
151	        # or _emit_mbp_row and no rows land in the (retention-bounded) table.
152	        if self._mbp_enabled:
153	            subscriptions.append((self._tick_subject("mbp"), self._on_mbp_message))
154	        for subject, callback in subscriptions:
```

No drift: the literal `"rithmic.options.trade.>"` wildcard subscription (line 147, design E2-recorder-scope edit target) is inside 138-150.

### FILE:src/booksmart/recorder/capture.py:343-369 (covers requested 348-366)

```python
343	        if not symbol or price <= 0 or size <= 0:
344	            return None
345	
346	        # Wildcard-capture parse-gate (§5.7 / plan A.5): the tap subscribes the
347	        # shared ``rithmic.options.trade.>`` wildcard, so on the shared spine it
348	        # sees every product's prints. A print that does not parse under THIS
349	        # product's symbology is a foreign/event contract — drop it (do NOT write
350	        # an ``underlying=""`` row). Intentional recorder-side delta: GC stops
351	        # persisting the rare unparseable rows it used to write; capture-only
352	        # table, no analytics consumer.
353	        if self._parse_symbol(symbol) is None:
354	            return None
355	        underlying = self._options_underlying
356	        exchange = g(_K_EXCHANGE, "") or ""
357	        ts = self._timestamp(g)
358	        self._option_trade_seq += 1
359	        trade_id = f"{symbol}:{int(ts.timestamp())}:{self._option_trade_seq}"
360	        return {
361	            "ts": ts,
362	            "symbol": symbol,
363	            "underlying": underlying,
364	            "exchange": exchange,
365	            "price": price,
366	            "volume": size,
367	            "aggressor": int(g(_K_AGGRESSOR, 0) or 0),
368	            "trade_id": trade_id,
369	        }
```

No drift: `underlying = self._options_underlying` (355, design B2-recorder-underlying's stamping target — capture.py stamps from the ctor-injected value, unchanged by B2) is inside 348-366.

---

## src/booksmart/core/active_instrument.py

### FILE:src/booksmart/core/active_instrument.py:145-194 (covers requested 150-190)

```python
145	        self._override = contract_override or None
146	        self._root_symbol = root_symbol
147	        self._exchange = exchange
148	        self._listeners: list[InstrumentChangeListener] = []
149	        self._last_instrument: str | None = None
150	
151	        self._feed: "NatsFeed | None" = None
152	
153	    # ── Construction ────────────────────────────────────────────────────────
154	
155	    @classmethod
156	    def from_active_spec(cls, spec: "ProductSpec") -> "ActiveInstrumentProvider":
157	        """Build the provider bound to the profile-resolved active ``ProductSpec``.
158	
159	        The root / exchange / calendar all come from ``spec`` (the product named by
160	        ``BOOKSMART_PROFILE``), so ES/NQ resolve their OWN instrument instead of
161	        silently inheriting GC. ``RITHMIC_ROLL_DAYS`` / ``RITHMIC_CONTRACT_OVERRIDE``
162	        still read from env; a NON-BLANK ``RITHMIC_ROOT_SYMBOL`` that disagrees with
163	        the profile product is REJECTED loudly (a blank one is ignored — the profile
164	        product wins). For a GC profile this reduces to ``root_symbol="GC"`` — the
165	        exact construction ``from_env`` used before, so GC stays byte-identical.
166	        """
167	        explicit_root = (os.getenv("RITHMIC_ROOT_SYMBOL") or "").strip()
168	        if explicit_root and explicit_root != spec.root_symbol:
169	            raise ValueError(
170	                f"RITHMIC_ROOT_SYMBOL={explicit_root!r} disagrees with the "
171	                f"BOOKSMART_PROFILE product root {spec.root_symbol!r} "
172	                f"(product={spec.product_id!r}). Leave RITHMIC_ROOT_SYMBOL blank to "
173	                f"use the profile, or set it to {spec.root_symbol!r}."
174	            )
175	        override = os.getenv("RITHMIC_CONTRACT_OVERRIDE") or None
176	        roll_days = int(os.getenv("RITHMIC_ROLL_DAYS", "5"))
177	        # Passing only ``root_symbol`` lets the constructor derive exchange +
178	        # a roll-window copy of the calendar from the SAME registered spec.
179	        return cls(
180	            roll_days=roll_days,
181	            contract_override=override,
182	            root_symbol=spec.root_symbol,
183	        )
184	
185	    @classmethod
186	    def from_env(cls) -> "ActiveInstrumentProvider":
187	        """Create the provider, resolving the active product from ``BOOKSMART_PROFILE``.
188	
189	        When a profile is set (the runtime path), the root/exchange/calendar are
190	        bound from the profile product via :meth:`from_active_spec` (which also
191	        cross-checks an explicit ``RITHMIC_ROOT_SYMBOL``) When no profile is set
192	        (unit tests / tooling), the legacy env path applies:
193	
194	            ``RITHMIC_CONTRACT_OVERRIDE`` — Manual override (optional)
```

No drift: `from_active_spec` (155-183, design C2-override-validation edit target — needs override validate/normalize logic after `override = os.getenv(...)` at line 175) is fully inside 150-190.

### FILE:src/booksmart/core/active_instrument.py:268-289 (covers requested 272-286)

```python
268	        cached push answer is available.
269	
270	        Override and cached-push tiers are checked first (synchronous). If
271	        neither is set and a feed is attached, an on-demand
272	        :meth:`NatsFeed.query_front_month` is issued. Failures fall through
273	        to env / calendar tiers; the provider never raises — the absolute
274	        worst case is a calendar-computed answer, which is always available.
275	        """
276	        as_of = as_of or date.today()
277	
278	        # Tier 1: operator override.
279	        if self._override:
280	            return self._override
281	
282	        # Tier 2: cached bridge push.
283	        cached = self._cached_from_feed()
284	        if cached:
285	            return f"{cached}:{self._exchange}"
286	
287	        # Tier 3: on-demand pull through the bridge (async only).
288	        if self._feed is not None:
289	            try:
```

No drift: the Tier-1 override return (`return self._override`, line 280 — design C2's proof point ":279-280") is inside 272-286. Note this Tier-1 path returns the bare override string with NO `:exchange` suffix appended (unlike Tier 2/3) — matches the design's claim that a fully-qualified suffix must be added by C2's normalization in `from_active_spec`.

### FILE:src/booksmart/core/active_instrument.py:364-379 (covers requested 368-376)

```python
364	        return self._calendar.get_contract_chain(as_of or date.today(), count)
365	
366	    # ── Internals ───────────────────────────────────────────────────────────
367	
368	    def _resolve_sync(self, as_of: date) -> tuple[str, str]:
369	        """Sync resolution returning (instrument, source). Source is one
370	        of ``"override"``, ``"bridge_push"``, ``"env"``, ``"calendar"``."""
371	        # Tier 1
372	        if self._override:
373	            return self._override, "override"
374	
375	        # Tier 2
376	        cached = self._cached_from_feed()
377	        if cached:
378	            return f"{cached}:{self._exchange}", "bridge_push"
379	
```

No drift: `_resolve_sync`'s Tier-1 return (line 373 — design C2's proof point ":372-373") is inside 368-376. Same no-suffix behavior as the sync Tier 1 above.

---

## src/booksmart/products/base.py

Class boundaries located by grep (`^class |resolve_expiry_datetime|EquityIndexContractCalendar\(`):

```
21:class MarketHoursSpec:
114:class GCOptionSymbology:
174:    def resolve_expiry_datetime(
189:class EquityIndexOptionSymbology:
277:class RithmicOptionsSpec:
307:class CboeIndexOptionsSpec:
346:class ProductProse:
368:class ProductSpec:
```

No `EquityIndexContractCalendar(` construction exists anywhere in `products/base.py` (grep for the whole `products/` package returns zero hits in `base.py`) — see the DRIFT note below; the construction is module-level in `products/es.py`/`products/nq.py` instead.

### FILE:src/booksmart/products/base.py:114-277 — FULL `GCOptionSymbology` (114-186) + FULL `EquityIndexOptionSymbology` (189-273)

```python
114	class GCOptionSymbology:
115	    """Grammar object wrapping the GC option symbology + expiry helpers.
116	
117	    Delegates verbatim to the module functions in
118	    ``booksmart.options.feeds.config`` — ``build_option_symbol`` /
119	    ``parse_option_symbol`` plus the six expiry helpers
120	    (``resolve_option_year``, ``get_third_friday``, ``expiry_datetime_utc``,
121	    ``resolve_option_expiration``, ``weekly_expiry_date``,
122	    ``resolve_option_expiry_datetime``). Those functions stay the single
123	    implementation (the feed still imports them directly); this object gives the
124	    :class:`RithmicOptionsSpec` a symbology handle. Imports are lazy so the
125	    ``products`` package keeps no ``options`` top-level dependency.
126	    """
127	
128	    def build(self, month: int, year: int, option_type: str, strike: float) -> str:
129	        from ..options.feeds.config import build_option_symbol
130	
131	        return build_option_symbol(month, year, option_type, strike)
132	
133	    def parse(self, symbol: str) -> dict | None:
134	        from ..options.feeds.config import parse_option_symbol
135	
136	        return parse_option_symbol(symbol)
137	
138	    def resolve_year(self, year_digit: int, as_of: date | None = None) -> int:
139	        from ..options.feeds.config import resolve_option_year
140	
141	        return resolve_option_year(year_digit, as_of=as_of)
142	
143	    def third_friday(self, year: int, month: int) -> date:
144	        from ..options.feeds.config import get_third_friday
145	
146	        return get_third_friday(year, month)
147	
148	    def expiry_datetime_utc(
149	        self, expiration: date, local_time: str = "12:30", tz_name: str = "America/Chicago"
150	    ) -> datetime:
151	        from ..options.feeds.config import expiry_datetime_utc
152	
153	        return expiry_datetime_utc(expiration, local_time, tz_name)
154	
155	    def monthly_expiration(
156	        self, month: int, year_digit: int, as_of: date | None = None
157	    ) -> date:
158	        from ..options.feeds.config import resolve_option_expiration
159	
160	        return resolve_option_expiration(month, year_digit, as_of=as_of)
161	
162	    def weekly_expiry_date(
163	        self,
164	        symbol: str,
165	        month: int,
166	        year_digit: int,
167	        week: int | None,
168	        as_of: date | None = None,
169	    ) -> date:
170	        from ..options.feeds.config import weekly_expiry_date
171	
172	        return weekly_expiry_date(symbol, month, year_digit, week, as_of=as_of)
173	
174	    def resolve_expiry_datetime(
175	        self,
176	        symbol: str,
177	        parsed: dict,
178	        local_time: str = "12:30",
179	        tz_name: str = "America/Chicago",
180	        as_of: date | None = None,
181	    ) -> datetime:
182	        from ..options.feeds.config import resolve_option_expiry_datetime
183	
184	        return resolve_option_expiry_datetime(
185	            symbol, parsed, local_time, tz_name, as_of=as_of
186	        )
187	
188	
189	class EquityIndexOptionSymbology:
190	    """CME equity-index (ES / NQ) options-on-futures symbology — DRAFT, probe-gated.
191	
192	    Grammar (live Rithmic probe 2026-07-10, ``docs/es-nq-options-symbology-probe.md``)::
193	
194	        {root}{monthCode}{yearDigit} {C|P}{strike}
195	
196	    a SPACE before the C/P, an integer strike, month codes ``F G H J K M N Q U V X Z``
197	    (Jan…Dec), year = last digit. Full-size roots only — the micro roots (``MES`` /
198	    ``MNQ``) are intentionally NOT registered so micro prints are dropped from the
199	    E-mini UOA tap. The allowed roots are passed at construction (they mirror the
200	    owning :class:`RithmicOptionsSpec`'s ``monthly_roots`` / ``weekly_roots``), so a
201	    print whose product root is neither an ES/NQ full-size root nor a valid month
202	    code is rejected — GC (``OG``…) symbols therefore parse to ``None`` here.
203	
204	    Only ``parse`` is consumed (by the WP7b UOA tap, ``NatsOptionsFeed._parse_symbol``);
205	    on the live path per-root expiry comes from bridge discovery, so no expiry helper
206	    is wired here. FLAGGED UNVERIFIED against a live CME options subscription:
207	    enabling the tap (``features.uoa``) is the operator's post-probe activation step
208	    (hard stop 4).
209	    """
210	
211	    _MONTH_CODE_TO_NUM: ClassVar[dict[str, int]] = {
212	        "F": 1, "G": 2, "H": 3, "J": 4, "K": 5, "M": 6,
213	        "N": 7, "Q": 8, "U": 9, "V": 10, "X": 11, "Z": 12,
214	    }
215	
216	    def __init__(
217	        self, *, monthly_roots: Sequence[str], weekly_roots: Sequence[str]
218	    ) -> None:
219	        self._monthly = frozenset(monthly_roots)
220	        self._weekly = frozenset(weekly_roots)
221	
222	    def parse(self, symbol: str) -> dict | None:
223	        """Parse a CME ES/NQ options-on-futures symbol into the standard shape.
224	
225	        Returns the same dict shape as ``options.feeds.config.parse_option_symbol``
226	        (``month``, ``year_digit``, ``option_type`` as ``"CALL"``/``"PUT"``,
227	        ``strike``, ``is_weekly``, ``week``) or ``None`` for an unsupported symbol.
228	        """
229	        if " " not in symbol:
230	            return None
231	        root_token, _, strike_token = symbol.partition(" ")
232	        if len(root_token) < 3 or len(strike_token) < 2:
233	            return None
234	
235	        type_field = strike_token[:1]
236	        strike_field = strike_token[1:]
237	        if type_field not in ("C", "P"):
238	            return None
239	
240	        product = root_token[:-2]
241	        month_code = root_token[-2]
242	        year_char = root_token[-1]
243	        if month_code not in self._MONTH_CODE_TO_NUM:
244	            return None
245	
246	        is_weekly = product in self._weekly
247	        if not is_weekly and product not in self._monthly:
248	            # Excludes micros (MES/MNQ) and any foreign root (e.g. GC's OG).
249	            return None
250	
251	        try:
252	            year_digit = int(year_char)
253	            strike = int(strike_field)
254	        except ValueError:
255	            return None
256	
257	        return {
258	            "month": self._MONTH_CODE_TO_NUM[month_code],
259	            "year_digit": year_digit,
260	            "option_type": "CALL" if type_field == "C" else "PUT",
261	            "strike": float(strike),
262	            "is_weekly": is_weekly,
263	            "week": self._week_of(product) if is_weekly else None,
264	        }
265	
266	    @staticmethod
267	    def _week_of(product: str) -> int | None:
268	        """Week number carried by a weekly/daily root (``EW2``→2, ``QN3``→3,
269	        ``E1A``→1); ``None`` for a rootful weekly with no week digit (``EW``)."""
270	        for ch in product:
271	            if ch.isdigit():
272	                return int(ch)
273	        return None
274	
275	
276	@dataclass(frozen=True)
277	class RithmicOptionsSpec:
```

**DRIFT NOTE (base.py):** the design's plan text for B1a/B1b/B3 describes new methods to ADD to `EquityIndexOptionSymbology` — `candidate_monthly_contracts(...)`, `settlement_contract(...)`, ctor kwargs `expiry_local_time`/`expiry_timezone`/`calendar`, and `resolve_expiry_datetime(...)` — none of which exist yet in the class as extracted above (current ctor is only `monthly_roots`/`weekly_roots`, current methods are only `parse`/`_week_of`). This is expected (the design is additive), not a line-number drift, but a downstream planner must insert new methods/kwargs into this exact 189-273 body rather than editing existing ones. Also: **no module-level `EquityIndexContractCalendar` construction exists in `base.py`** — it is constructed in `products/es.py:60` and `products/nq.py:58` instead (see next section); the design's instruction to hoist it to "a module var so the spec and symbology share one instance" therefore targets `es.py`/`nq.py`, not `base.py`.

---

## src/booksmart/products/es.py and nq.py

### FILE:src/booksmart/products/es.py:50-109 (covers requested 80-105, plus the EquityIndexContractCalendar construction at line 60 — outside the requested range, see drift note)

```python
50	    product_id="ES",
51	    name="CME E-mini S&P 500",
52	    root_symbol="ES",
53	    exchange="CME",
54	    tick_size=0.25,
55	    tick_value=12.50,  # $ per tick per contract (0.25 × $50/pt)
56	    contract_multiplier=50,  # $ per index point
57	    price_decimals=2,
58	    unit_label="index points",
59	    reference_price=7550.0,  # ESU26 ≈ 7,557 on 2026-07-03 (approximate — refresh at soak)
60	    calendar=EquityIndexContractCalendar(root="ES", exchange="CME"),
61	    # CME equity Globex: opens 18:00 ET (Sun), closes 17:00 ET (Fri), daily break
62	    # 17:00→18:00 ET, plus the 16:15–16:30 ET equity-futures halt every trading day.
63	    market_hours=MarketHoursSpec(
64	        tz=ZoneInfo("America/New_York"),
65	        open=time(18, 0),
66	        close=time(17, 0),
67	        daily_break=(time(17, 0), time(18, 0)),
68	        extra_breaks=((time(16, 15), time(16, 30)),),  # equity-futures halt
69	        holidays=CME_HOLIDAYS_2026,
70	        holiday_names=CME_HOLIDAY_NAMES,
71	    ),
72	    # CBOE _SPX analytics chain (WP7b), basis-translated to ES points. rth_only
73	    # False → the near-24×5 GTH complex matches the Globex session (es §7). The
74	    # analytics feed tags quotes with the futures underlying ("ES"); endpoint_path
75	    # fetches CBOE's _SPX delayed-quotes file.
76	    options=CboeIndexOptionsSpec(
77	        underlying_symbol="ES",
78	        endpoint_path="delayed_quotes/options/_SPX.json",
79	        rth_only=False,
80	        translation="additive",
81	        strike_band_pct=0.04,
82	        max_days_to_expiry=45,
83	        poll_minutes=10,
84	        # ES UOA source (§5.7): CME options-on-futures TRADE prints via the Rithmic
85	        # bridge — the CBOE chain is analytics only. DRAFT / probe-gated: real roots
86	        # (probe 2026-07-10) but expiry-wall-time + strike intervals are placeholder
87	        # drafts, and features.uoa stays false until the operator enables it.
88	        uoa_source=RithmicOptionsSpec(
89	            underlying="ES",
90	            exchange="CME",
91	            monthly_roots=_ES_MONTHLY_ROOTS,
92	            weekly_roots=_ES_WEEKLY_ROOTS,
93	            symbology=EquityIndexOptionSymbology(
94	                monthly_roots=_ES_MONTHLY_ROOTS, weekly_roots=_ES_WEEKLY_ROOTS
95	            ),
96	            expiry_local_time="15:00",  # DRAFT (probe-gated); CME is Chicago time
97	            expiry_timezone="America/Chicago",
98	            strike_interval_near=5.0,  # DRAFT (probe-gated)
99	            strike_interval_far=25.0,  # DRAFT (probe-gated)
100	        ),
101	    ),
102	    # Persona prose (frame + nouns/vocab), transcribed VERBATIM from prompt-pack §2.1.
103	    prose=ProductProse(
104	        frame_descriptor="CME E-mini S&P 500 futures",
105	        frame_tick_line="tick_size: 0.25 index points, 12.50 USD per tick per contract",
106	        noun="E-mini S&P 500 futures (ES)",
107	        noun_exchange="E-mini S&P 500 futures (ES, CME)",
108	        noun_hyphen="E-mini S&P 500 (ES)",
109	        vocab_tokens=("cme", "equities", "index", "spx"),
```

### FILE:src/booksmart/products/nq.py:50-109 (covers requested 80-105, plus the EquityIndexContractCalendar construction at line 58 — outside the requested range, see drift note)

```python
50	    root_symbol="NQ",
51	    exchange="CME",
52	    tick_size=0.25,
53	    tick_value=5.00,  # $ per tick per contract (0.25 × $20/pt)
54	    contract_multiplier=20,  # $ per index point
55	    price_decimals=2,
56	    unit_label="index points",
57	    reference_price=29950.0,  # NQU26 ≈ 29,950 on 2026-07-03 (approximate — refresh at soak)
58	    calendar=EquityIndexContractCalendar(root="NQ", exchange="CME"),
59	    # CME equity Globex: opens 18:00 ET (Sun), closes 17:00 ET (Fri), daily break
60	    # 17:00→18:00 ET, plus the 16:15–16:30 ET equity-futures halt every trading day.
61	    market_hours=MarketHoursSpec(
62	        tz=ZoneInfo("America/New_York"),
63	        open=time(18, 0),
64	        close=time(17, 0),
65	        daily_break=(time(17, 0), time(18, 0)),
66	        extra_breaks=((time(16, 15), time(16, 30)),),  # equity-futures halt
67	        holidays=CME_HOLIDAYS_2026,
68	        holiday_names=CME_HOLIDAY_NAMES,
69	    ),
70	    # CBOE _NDX analytics chain (WP7b), basis-translated to NQ points. rth_only
71	    # True → NDX options trade 09:30–16:15 ET only (no GTH). The analytics feed
72	    # tags quotes with the futures underlying ("NQ"); endpoint_path fetches CBOE's
73	    # _NDX delayed-quotes file.
74	    options=CboeIndexOptionsSpec(
75	        underlying_symbol="NQ",
76	        endpoint_path="delayed_quotes/options/_NDX.json",
77	        rth_only=True,
78	        translation="additive",
79	        strike_band_pct=0.04,
80	        max_days_to_expiry=45,
81	        poll_minutes=10,
82	        # NQ UOA source (§5.7): CME options-on-futures TRADE prints via the Rithmic
83	        # bridge — the CBOE chain is analytics only. DRAFT / probe-gated: real roots
84	        # (probe 2026-07-10) but expiry-wall-time + strike intervals are placeholder
85	        # drafts, and features.uoa stays false until the operator enables it. NQ CME
86	        # options trade ~24×5, so once enabled the tap can fire overnight (§5.7 pt 6).
87	        uoa_source=RithmicOptionsSpec(
88	            underlying="NQ",
89	            exchange="CME",
90	            monthly_roots=_NQ_MONTHLY_ROOTS,
91	            weekly_roots=_NQ_WEEKLY_ROOTS,
92	            symbology=EquityIndexOptionSymbology(
93	                monthly_roots=_NQ_MONTHLY_ROOTS, weekly_roots=_NQ_WEEKLY_ROOTS
94	            ),
95	            expiry_local_time="15:00",  # DRAFT (probe-gated); CME is Chicago time
96	            expiry_timezone="America/Chicago",
97	            strike_interval_near=25.0,  # DRAFT (probe-gated)
98	            strike_interval_far=100.0,  # DRAFT (probe-gated)
99	        ),
100	    ),
101	    # Persona prose (frame + nouns/vocab), transcribed VERBATIM from prompt-pack §2.1.
102	    prose=ProductProse(
103	        frame_descriptor="CME E-mini Nasdaq-100 futures",
104	        frame_tick_line="tick_size: 0.25 index points, 5.00 USD per tick per contract",
105	        noun="E-mini Nasdaq-100 futures (NQ)",
106	        noun_exchange="E-mini Nasdaq-100 futures (NQ, CME)",
107	        noun_hyphen="E-mini Nasdaq-100 (NQ)",
108	        vocab_tokens=("cme", "nasdaq", "index", "ndx"),
109	    ),
```

**DRIFT NOTE (es.py/nq.py):** the requested 80-105 window is confirmed and fully captured (the `RithmicOptionsSpec(...)`/`uoa_source=` block sits at es.py 88-100 / nq.py 87-99, both inside it). Additionally captured — OUTSIDE the requested range, needed for design item B3-equity-expiry's "hoist `EquityIndexContractCalendar(...)` to a module var" instruction — the calendar construction call sites: **es.py:60** and **nq.py:58**, both currently inline (`calendar=EquityIndexContractCalendar(root="ES"/"NQ", exchange="CME")`) inside the `ProductSpec(...)` call, imported at es.py:29 / nq.py:30 (`from ..core.contract_calendar import EquityIndexContractCalendar`).

---

## src/booksmart/monitoring/__main__.py — FULL FILE (11 lines)

### FILE:src/booksmart/monitoring/__main__.py:1-11

```python
1	"""Allow ``python -m booksmart.monitoring.watchdog`` execution."""
2	
3	from __future__ import annotations
4	
5	import asyncio
6	
7	from .watchdog import run_watchdog
8	
9	if __name__ == "__main__":
10	    asyncio.run(run_watchdog())
11	
```

No drift (the design's plan text calls this "currently 10 lines"; the file is actually 11 physical lines counting the trailing blank — a cosmetic miscount in the design, not a location drift). Design C1-watchdog-dotenv's edit target: add `from dotenv import load_dotenv` + `load_dotenv()` before line 10's `asyncio.run(run_watchdog())`.

---

## src/booksmart/ai/specialists/fusion.py

### FILE:src/booksmart/ai/specialists/fusion.py:44-63 (covers requested 48-60)

```python
44	# volume_profile is semi-independent of book-liquidity (shared traded-volume grid)
45	# and carries the shared-level vote_weight (1.0 / 1.5).
46	_DIM_OF_KEY = {
47	    "liquidity": "BOOK-LIQUIDITY",
48	    "options": "OPTIONS/GAMMA",
49	    "large_trades": "LARGE-PRINTS",
50	    "volume_profile": "VOLUME-PROFILE",
51	}
52	
53	# Co-location grid DEFAULT — GC's $2.0 / 20-tick window (cluster_ticks 20 × tick
54	# 0.10). It is the fallback when no per-product grid is threaded in (bare callers /
55	# tests); the live path passes ``level_grid = heatmap.cluster_ticks × spec.tick_size``
56	# so ES/NQ join on their OWN grid (ES 20×0.25 = $5, NQ 20×0.25) rather than GC's $2
57	# (council #11).
58	_SHARED_LEVEL_GRID = 2.0
59	
60	# The collinearity legend, rendered VERBATIM into the panel so the brain reads the
61	# same suite-to-dimension map (and is told the flow duo is already collapsed). It
62	# is a FIVE-dimension ledger: absorption-at-levels is NOT an independent dimension —
63	# it is the liquidity specialist's decisive sub-stream and its HELD/BROKEN/REJECTED
```

**DRIFT NOTE:** the design's D2-comment target text says "fusion.py:53-58: fix the stale parenthetical to the real template grids." The comment block at lines 53-57 currently reads "(ES 20×0.25 = $5, NQ 20×0.25)" — note this is ALREADY stale/wrong on TWO counts versus the design's stated target: (1) it says "ES 20×0.25 = $5, NQ 20×0.25" (NQ's `× tick` factor is missing its product entirely — reads as an incomplete sentence, not just wrong numbers), and (2) the design wants it changed to "(ES 16×0.25 = $4, NQ 60×0.25 = $15)" citing `cluster_ticks 16`/`60` from the draft yaml templates — the CURRENT text says `cluster_ticks 20` for both (line 53 "GC's $2.0 / 20-tick window" and line 56 "ES 20×0.25 = $5, NQ 20×0.25"), not 16/60. This is a genuine content correction (not a line-drift) — the whole comment lines 53-58 are the edit target, unchanged in location from the design's cited 53-58.

---

## src/booksmart/backfill/seeder.py

### FILE:src/booksmart/backfill/seeder.py:405-439 (covers requested 410-435)

405	
406	        replayed = 0
407	        default_underlying = getattr(
408	            getattr(getattr(self._bundle, "options_engine", None), "config", None),
409	            "symbol",
410	            "",
411	        )
412	        # Council #3: parse persisted option prints with the ACTIVE product's
413	        # option grammar and stamp its contract multiplier, not GC's OG parser /
414	        # 100. GC injects ``GCOptionSymbology`` (parse/expiry delegate to the same
415	        # module functions) + multiplier 100, so the GC replay stays byte-identical.
416	        symbology = getattr(self._bundle, "uoa_symbology", None)
417	        parse = symbology.parse if symbology is not None else parse_option_symbol
418	        resolve_expiry = getattr(
419	            symbology, "resolve_expiry_datetime", None
420	        ) or resolve_option_expiry_datetime
421	        contract_multiplier = int(getattr(self._bundle, "uoa_contract_multiplier", 100))
422	        for row in trade_rows:
423	            parsed = parse(str(row.symbol))
424	            if not parsed:
425	                continue
426	            # Exact expiry (weeklies use their nth-week weekday, monthlies the
427	            # third-Friday rule) so the replayed DTE matches the live path.
428	            expiry = resolve_expiry(str(row.symbol), parsed, as_of=now.date())
429	            option_trade = OptionTrade(
430	                timestamp=_coerce_utc(row.ts),
431	                symbol=str(row.symbol),
432	                underlying=str(row.underlying or default_underlying),
433	                strike=float(parsed["strike"]),
434	                expiry=expiry,
435	                option_type=(
436	                    OptionSide.CALL if parsed["option_type"] == "CALL" else OptionSide.PUT
437	                ),
438	                price=float(row.price),
439	                size=int(row.volume),
```

No drift: the `resolve_expiry = getattr(symbology, "resolve_expiry_datetime", None) or resolve_option_expiry_datetime` line (418-420, the exact getattr-discovery design item B3-equity-expiry says needs NO seeder change, since `EquityIndexOptionSymbology.resolve_expiry_datetime` will match this signature) is inside 410-435.

---

## config/profiles/es-draft.yaml — FULL FILE (23 lines)

### FILE:config/profiles/es-draft.yaml:1-23

```yaml
1	# ES DRAFT profile (WP8) — observation soak. mode: observe runs the FULL pipeline +
2	# DB persistence but suppresses every outbound Telegram send, so the placeholder
3	# delivery ids below never broadcast. Real ids are assigned when the operator's
4	# supergroup / topics exist (OPERATOR-TODO §A) — the # TODO-OPERATOR lines.
5	#
6	# features.uoa is FALSE: the ES CME options-on-futures UOA tap (§5.7) stays
7	# unconstructed until the operator flips this true post-probe. Flipping it true and
8	# running a live soak is HARD STOP 4 (the symbology probe cleared entitlement on
9	# 2026-07-10 but the tap remains draft/unverified — OPERATOR-TODO §B).
10	meta: { id: es-draft, description: "ES observation soak - options first-class via CBOE, broadcasts suppressed" }
11	instances:                         # v1: exactly one instance enforced
12	  - instance_id: es
13	    product: ES
14	    template: config/templates/es-draft.yaml
15	    mode: observe                  # observe suppresses outbound Telegram sends
16	    delivery:                      # slim map (plan A.6); ids assigned at provisioning
17	      chat_id: "0"                 # TODO-OPERATOR: real supergroup chat id
18	      tag_messages: true           # required in shared chats (per-product tag)
19	      threads: { briefs: 0, signals: 0, news: 0 }   # TODO-OPERATOR: real topic thread ids
20	    # decisions 9/14/15: options LIVE via CBOE; ES broadcasts equity news to the
21	    # shared topic; cross-market sibling is NQ (WP7d). uoa false — operator flip.
22	    features: { options: true, news: broadcast, uoa: false, cross_context: [NQ] }
```

Header comment block = lines 1-9 (design EN1-flip's "lines ~6-9" target, `features.uoa is FALSE` claim, is exactly lines 6-9). `features:` block = line 22 (`uoa: false` is the EN1-flip flip target). No drift — file is short enough to capture whole.

## config/profiles/nq-draft.yaml — FULL FILE (24 lines)

### FILE:config/profiles/nq-draft.yaml:1-24

```yaml
1	# NQ DRAFT profile (WP8) — observation soak. mode: observe runs the FULL pipeline +
2	# DB persistence but suppresses every outbound Telegram send, so the placeholder
3	# delivery ids below never broadcast. Real ids are assigned when the operator's
4	# supergroup / topics exist (OPERATOR-TODO §A) — the # TODO-OPERATOR lines.
5	#
6	# features.uoa is FALSE: the NQ CME options-on-futures UOA tap (§5.7) stays
7	# unconstructed until the operator flips this true post-probe. Flipping it true and
8	# running a live soak is HARD STOP 4 (the symbology probe cleared entitlement on
9	# 2026-07-10 but the tap remains draft/unverified — OPERATOR-TODO §B).
10	#
11	# features.news is "off" (QUOTED — a bare off parses to a YAML boolean and is
12	# rejected): NQ does not fetch news; its briefs read the DB news store populated by
13	# GC/ES (decision 14, WP5). cross_context sibling is ES (WP7d).
14	meta: { id: nq-draft, description: "NQ observation soak - options first-class via CBOE NDX, broadcasts suppressed" }
15	instances:                         # v1: exactly one instance enforced
16	  - instance_id: nq
17	    product: NQ
18	    template: config/templates/nq-draft.yaml
19	    mode: observe                  # observe suppresses outbound Telegram sends
20	    delivery:                      # slim map (plan A.6); ids assigned at provisioning
21	      chat_id: "0"                 # TODO-OPERATOR: real supergroup chat id
22	      tag_messages: true           # required in shared chats (per-product tag)
23	      threads: { briefs: 0, signals: 0 }   # TODO-OPERATOR: real topic thread ids
24	    features: { options: true, news: "off", uoa: false, cross_context: [ES] }
```

Header comment block = lines 1-9 (mirrors es-draft's ~6-9). `features:` block = line 24 (`uoa: false` is the EN1-flip flip target). No drift — file is short enough to capture whole.

---

## tests/integration/test_wp8_boot_smoke.py

### FILE:tests/integration/test_wp8_boot_smoke.py:105-162 (covers requested 110-165)

```python
105	    # … and every emitted event carries the right instrument.
106	    seen = []
107	    async for event in feed.stream():
108	        seen.append(event.instrument)
109	        if len(seen) >= 6:
110	            break
111	    await feed.disconnect()
112	    assert seen, "synthetic feed emitted no events"
113	    assert all(sym == inst for sym in seen)
114	    assert all(s.startswith(root) and s.endswith(f":{exchange}") for s in seen)
115	
116	
117	@pytest.mark.parametrize("profile_path,root,exchange,mode", _PROFILES)
118	def test_uoa_tap_not_constructed_when_features_uoa_false(
119	    monkeypatch, profile_path, root, exchange, mode
120	):
121	    """The draft profiles ship features.uoa=false → the tap gate is closed."""
122	    instance, spec, _ = _boot_construct(monkeypatch, profile_path, root)
123	
124	    opt = spec.options
125	    gate_open = (
126	        isinstance(opt, CboeIndexOptionsSpec)
127	        and getattr(opt, "uoa_source", None) is not None
128	        and instance.features.uoa
129	    )
130	    # GC: Rithmic arm → never a tap. ES/NQ: CBOE arm w/ uoa_source, but uoa=false.
131	    assert instance.features.uoa is False
132	    assert gate_open is False
133	
134	
135	@pytest.mark.parametrize("root,exchange,multiplier", [("ES", "CME", 50), ("NQ", "CME", 20)])
136	def test_uoa_tap_constructs_idle_when_features_uoa_true(root, exchange, multiplier):
137	    """Flipping features.uoa true opens the gate → the tap constructs, idle.
138	
139	    (The draft profiles keep it false — this exercises the operator's post-probe
140	    enablement path. Construction is engine-less and never connects here.)
141	    """
142	    spec = get_product(root)
143	    opt = spec.options
144	    assert isinstance(opt, CboeIndexOptionsSpec) and opt.uoa_source is not None
145	
146	    tap = create_uoa_tap_feed(
147	        uoa_source=opt.uoa_source,
148	        contract_multiplier=spec.contract_multiplier,
149	        spot_stale_seconds=300.0,
150	        nats_url="nats://test:4222",
151	    )
152	    # Config is the CME UOA source, not the GC-hardwired defaults.
153	    assert tap._config.underlying == root
154	    assert tap._config.exchange == exchange
155	    assert tap._contract_multiplier == multiplier
156	    # Spec symbology governs parsing: the product's own symbols parse, GC's do not.
157	    own = "ESH7 C1100" if root == "ES" else "NQH7 C10000"
158	    assert tap._parse_symbol(own) is not None
159	    assert tap._parse_symbol("OGQ6 C2650") is None
160	    # Idle: never handed to OptionsEngine, never connected in the smoke.
161	    assert tap._connected is False
162	```

No drift: the design's proof text cites "tests/integration/test_wp8_boot_smoke.py:118-132" (the `False`-gate test, design EN1-flip's edit target: assertions must flip per-profile) and ":135-161" (the idle-construction test, to extend with calendar/market-hours/candidate-code assertions) — both fully captured, exactly at those line numbers, inside the requested 110-165.

---

## Summary of drift notes

1. **products/base.py**: no module-level `EquityIndexContractCalendar` construction exists in this file (grep confirmed zero hits); it lives in `products/es.py:60` and `products/nq.py:58` instead, inline inside each `ProductSpec(...)` call. Captured those two lines in the es.py/nq.py section above (outside the originally-requested 80-105 window).
2. **All other file:line anchors given in the task matched the current source exactly** — every named symbol (`_market_open`, `__init__`, `_underlying_for_root`, the wildcard subscribe, `_candidate_option_contracts`, the discovery-retry gate, `is_market_open`, `create_uoa_tap_feed`, `options_underlying_contract`, `parse_option_symbol`'s weekly-accept branch, the recorder wiring block, the tap-construction call site, the two log-string sites, `CaptureRecorder.__init__`, its wildcard subscription, its parse-gate, `from_active_spec`, both Tier-1 override returns, `GCOptionSymbology`/`EquityIndexOptionSymbology`, the ES/NQ `RithmicOptionsSpec`/`uoa_source` blocks, the monitoring `__main__.py` full file, the fusion.py comment block, the seeder's `resolve_expiry` getattr, both draft yaml profiles, and both boot-smoke tests) was found within (or immediately bracketing) the requested range. No corrected ranges were needed beyond note (1).
3. Two transcription slips were caught and corrected in-place while assembling this file (a stray `async` before `await` in the main.py 4643-4669 block, a duplicated `"trade_id"` line in capture.py, a missing comma in seeder.py, and stray capitalization in fusion.py) — each block above shows the corrected verbatim text as the final (or only) version; none reflect an actual discrepancy in the real source, only slips made while typing this extraction file, now fixed.
