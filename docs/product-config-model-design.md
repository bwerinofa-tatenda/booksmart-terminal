# Product Config Model — Specs, Templates, Profiles (Design)

**Status:** IMPLEMENTED (symbol-agnostic sprint, 2026-07-10) — the ProductSpec / AnalysisTemplate / SessionProfile triad is live in `src/booksmart/products/`. GC ships as the byte-identical parity default; ES/NQ ship as `mode: observe` drafts. See `tasks/reconciled-plan.md` for the as-built reconciliation and per-WP deltas.
**Date:** 2026-06-10
**Scope:** Configuration model only. Deliberately **runtime-agnostic** — it does not pick between
container-per-product and multi-product-in-one-process. It defines the config layer both need.

**Related documents:**

| Doc | Date | What it covers | Relationship |
|---|---|---|---|
| `docs/archive/multiple-symbols-implementation-sprint-plan.md` | 2026-05-12 | Pattern 3: N containers, one product each (MS-0…MS-7) | This doc subsumes its *configuration* concerns; its runtime/ops phases (bridge safety, compose layout, volumes) remain valid |
| `docs/archive/multi-symbol-in-one-process-assessment.md` | 2026-05-13 | Pattern 2 feasibility: blockers, effort (~9–12 days) | This doc is the "config triad" first step that assessment's §5 sketched as `ProductSpec` |
| `docs/booksmart-nats-resilience-sprint-plan.md` (approved, unimplemented) | 2026-06-10 | NATS slow-consumer fixes; root cause = sync options pipeline blocking the event loop 20 s+ | Hard prerequisite for the one-process runtime; independent of this doc |

---

## 1. Executive summary

| Question | Answer |
|---|---|
| What is this? | A three-layer configuration model — **ProductSpec / AnalysisTemplate / SessionProfile** — modelled on how MetaTrader (symbol specs / `.tpl` templates / profiles) and Sierra Chart (Global Symbol Settings / Study Collections / Chartbooks) run different settings for different symbols concurrently. |
| Why now? | BookSmart was always meant to be multi-symbol/multi-asset. Today the "GC profile" is smeared across hardcodes in ~10 modules, env vars, dataclass presets, and prose skill files. Whatever runtime shape multi-symbol takes, this layer must exist first — and it can be built in behavior-neutral increments while GC prod keeps running unchanged. |
| What it is **not** | Not a runtime decision (Pattern 2 vs 3), not a sprint plan (one should follow from this), not a calibration of any new product. |
| Core principle | **Spec = facts about the instrument** (no two traders can disagree). **Template = analysis policy** (tunables a trader could reasonably set differently). **Profile = what runs this session** (bindings + delivery + mode). |
| End state | `main.py` builds instances from `(ProductSpec, AnalysisTemplate)` pairs listed in a profile file. Zero grep-able `"GC"` / `"OG"` / `is_gc_market_open` literals outside `products/gc.py`. Onboarding a new product = write one spec module + one template file + one profile entry + calibrate. |

---

## 2. The model at a glance

```
┌────────────────────────────────────────────────────────────────────────┐
│ SessionProfile            "what runs this session"        (deployment) │
│   entries:                                                             │
│     - instance "gc"   → product GC  + template gc-default  + delivery  │
│     - instance "es"   → product ES  + template es-draft    + delivery  │
│       mode: live | observe                                            │
├────────────────────────────────────────────────────────────────────────┤
│ AnalysisTemplate          "how to analyse it"                  (user)  │
│   indicator thresholds · killzone schedule · options policy bands ·    │
│   UOA calibration · AI skill set + brief title · signal gates          │
├────────────────────────────────────────────────────────────────────────┤
│ ProductSpec               "facts about the instrument"     (platform)  │
│   root symbol · exchange · tick size/value · contract calendar ·       │
│   market hours + holidays · options symbology grammar + roots ·        │
│   expiry walltime rule                                                 │
└────────────────────────────────────────────────────────────────────────┘
```

Charting-platform equivalents, for intuition:

| Layer | MetaTrader | Sierra Chart | BookSmart (this design) |
|---|---|---|---|
| Symbol facts | broker symbol properties | Global Symbol Settings | `ProductSpec` (code registry) |
| Settings bundle | `.tpl` template | Study Collection | `AnalysisTemplate` (YAML file) |
| Live workspace | profile | Chartbook | `SessionProfile` (YAML file) |
| Instance | chart | chart | pipeline instance `(product, template)` |

**The litmus test** for where a value belongs: *could two reasonable traders disagree about it?*
Tick size, delivery months, expiry walltime → no → spec. Absorption trigger volume, killzone
times, GEX strike band → yes → template. Which products run and where alerts go → profile.

---

## 3. Layer 1 — ProductSpec

### 3.1 Shape

Typed Python, not YAML. Specs are facts *with behavior attached* — calendar arithmetic, option
symbol parse/build grammar, market-hours logic. That is code, and it wants tests, not config
parsing. One module per product under a new `src/booksmart/products/` package, registered in a
`ProductRegistry` keyed by `product_id`.

```python
@dataclass(frozen=True)
class ProductSpec:
    product_id: str                      # "GC"
    name: str                            # "COMEX Gold Futures"
    root_symbol: str                     # "GC"
    exchange: str                        # "COMEX"
    tick_size: float                     # 0.10
    tick_value: float                    # 10.00 ($ per tick per contract)
    price_decimals: int                  # 1
    contract_calendar: ContractCalendar  # delivery months, roll rule
    market_hours: MarketHoursSpec        # session times, holiday calendar, maintenance windows
    options: OptionsSpec | None          # None = product has no options support
    nats: NatsKeys                       # derived subject keys (symbol/exchange segments)

@dataclass(frozen=True)
class OptionsSpec:
    monthly_roots: tuple[str, ...]       # ("OG",)
    weekly_roots: tuple[str, ...]        # ("OG1".."OG5", "G{w}M/T/W/R")
    symbology: OptionSymbology           # parse/build grammar (today's OG-hardcoded functions)
    expiry_local_time: str               # "12:30"
    expiry_timezone: str                 # "America/Chicago"
    strike_interval_near: float          # 10.0
    strike_interval_far: float           # 50.0
    underlying_contract_resolver: ...    # front-month → discovery contract ("GCM6")
```

### 3.2 Where each spec field is hardcoded today

This table is the demolition list. Every row becomes a lookup on the instance's spec.

| Spec field | Current location | Notes |
|---|---|---|
| Contract calendar (G/J/M/Q/V/Z, even months) | `core/contract_calendar.py:39-70` `GCContractCalendar` | `ActiveInstrumentProvider.__init__` hard-instantiates it (`core/active_instrument.py:125`) even though `root_symbol` is already a parameter — passing `root_symbol="ES"` today silently yields a GC calendar |
| Market hours + 2026 holidays | `core/market_hours.py:10-50` (`COMEX_GOLD_HOURS`, `CME_HOLIDAYS_2026`, `is_gc_market_open`) | 6 production call sites: `main.py`, `monitoring/service.py`, `monitoring/watchdog.py`, `killzones/scheduler.py`, `options/feeds/nats_options_feed.py`. The widest-coupled GC-ism in the codebase. Holiday list is also a *maintenance* liability (2026-only) independent of multi-symbol |
| Options roots, monthly + weekly | `options/feeds/config.py:21-56` | The weekly grammar (OG1–5, G{w}M/T/W/R) was live-probed for GC; other products have entirely different weekly families |
| Option symbology grammar | `options/feeds/config.py:222-320` (`build_option_symbol`, `parse_option_symbol`) | Hardcodes the `OG` prefix and GC root-token lengths; must become a per-product grammar object |
| Expiry walltime rule | `options/feeds/config.py:173-176` (12:30 America/Chicago) | Already env-overridable — promote to spec |
| Discovery underlying contract | `options/feeds/config.py:187-190` (`"GCM6"` default) | Should be *derived* from the instance's front month, not configured |
| Strike intervals 10/50 | `options/feeds/config.py:179-181` | Chain-structure fact, not policy |
| Spot fallback price | `options/feeds/nats_options_feed.py` (`_SPOT_FALLBACK = {"GC": 3400.0}`) | Per May assessment; becomes spec field or goes away |
| Default instrument fallbacks | `indicators/liquidity/heatmap.py:60-63` (`"GCM5"` + `for_gold()`), `indicators/delta/tracker.py:273` (`or "GC"`) | Silent gold fallbacks — should become *required* constructor args, not defaults |
| Root symbol / exchange env defaults | `core/active_instrument.py:143-152` (`RITHMIC_ROOT_SYMBOL` default `"GC"`, exchange `"COMEX"`) | Mechanism survives; defaults come from the profile entry instead |
| Module-level provider singleton | `core/active_instrument.py:458-466` | One-per-process assumption; becomes one provider per instance (the feed callback at `:338-341` already filters by `(sym, exch)` and its comment anticipates multi-product) |
| Formatter/brief literals | `telegram/formatters.py` GC defaults, `bot.py` `"GOLD MARKET BRIEF"` | Per May assessment; title moves to template, symbol comes from instance |

**Already multi-product and untouched by this design:** the C# bridge (additive
`symbol:exchange` subscription sets, per-pair front-month push), NATS subject scheme
(`rithmic.{kind}.{symbol}.{exchange}`), event dataclasses (`instrument` field), most TimescaleDB
hypertables (instrument-keyed).

---

## 4. Layer 2 — AnalysisTemplate

### 4.1 What goes in it

Everything a trader tunes. Today this lives in **two planes that the template layer must
reconcile**:

1. **Code presets** — `for_gold()/for_es()/for_nq()` classmethods on the indicator config
   dataclasses (`absorption`, `buysell_program`, `svi`, `liquidity` have all three;
   `large_trades`, `volume_profile` are gold-only). The ES/NQ presets are dead code today.
2. **Flat env overrides** — `load_*_config()` in `src/booksmart/config.py:279-462` merges
   None-able `BaseSettings` (prefixes `LARGE_TRADE_`, `HEATMAP_`, `ABSORPTION_`, `BUYSELL_`,
   `SVI_`, `VOLUME_PROFILE_`) over the `for_gold()` defaults.

Plus tunables that live elsewhere today:

| Template section | Current location | Examples |
|---|---|---|
| Indicator configs (7) | `indicators/*/config.py` presets + env merge | absorption trigger volume, buysell z-score/gates, SVI bucket volume + regime thresholds, heatmap marker threshold, large-trade 20-contract single print, VP value-area % |
| UOA calibration | `options/uoa/calibration.py:34-50` (`CALIBRATED_UOA_CONFIG` — explicitly "edit this file to recalibrate") + `GC_OPTIONS_ADV_SEED_PER_STRIKE` env | ADV multiples 2/5/10/20, block premium $100k/$2M, short-dated ≤2 DTE \|δ\|≤0.30 min 10 lots |
| Options chain policy | `options/feeds/config.py:193-200` | `strike_band_dollars` 200, `max_days_to_expiry` 75, `weekly_max_days_to_expiry` 14 |
| Hedging/GEX policy | hedging config (d5546d9) | DTE-conditioned weighting, wall scores 40/30/30, ladder, snapshot cadence (10 m killzone / 1 h outside) |
| Killzone schedule | `killzones/scheduler.py:46-58` (`KILLZONES` dict, UTC+2 source TZ) | ASIA1/2, LONDON, NY1–6 windows; brief `lead_seconds` |
| AI skill set + brief title | `skills/market_macro.md`, `skills/trader_expert.md`, `skills/options_flow.md` (repo root, gold prose, loaded verbatim by `ai/prompt_builder.py`) + `"GOLD MARKET BRIEF"` in `bot.py` | See §4.4 |
| Signal gates | program gate 0.6, brief refresh/bias policy | Tier thresholds, confirmation cycles |

### 4.2 Storage: YAML files, loaded into the existing dataclasses

Templates are pure parameters — data, not code. One file per template under `config/templates/`
(e.g. `gc-default.yaml`, `es-draft.yaml`). The loader hydrates the *existing* typed dataclasses;
pydantic/dataclass validation stays exactly where it is. The `for_gold()` presets become the
*content* of `gc-default.yaml`; the classmethods survive the transition as fallback defaults,
then get deprecated.

```yaml
# config/templates/gc-default.yaml  (illustrative, values = today's for_gold + calibration.py)
meta: { id: gc-default, product: GC, calibrated: 2026-06-04, status: production }
absorption:   { trigger_volume: ..., hold_band_ticks: ..., ... }
buysell:      { zscore_threshold: ..., confidence_gate: 0.6, ... }
svi:          { bucket_volume: ..., regime_pressure_threshold: ..., ... }
liquidity:    { marker_threshold: ..., bucket_width_dollars: 2.00, ... }
large_trades: { threshold_contracts: 20, followthrough: {...} }
volume_profile: { value_area_pct: ..., max_hvns: ... }
uoa:
  volume_adv_multipliers: [2, 5, 10, 20]          # already normalized (portable)
  block_premium_usd: { min: 100000, extreme: 2000000 }
  short_dated: { max_dte: 2, max_delta: 0.30, min_contracts: 10 }
  adv_seed_per_strike: 500
options_policy: { strike_band_dollars: 200, max_dte: 75, weekly_max_dte: 14 }
hedging:      { snapshot_cadence: {killzone: 10m, outside: 1h}, ... }
killzones:
  source_tz: "+02:00"
  windows: { ASIA1: ["00:00","00:40"], ASIA2: ["01:30","02:50"], LONDON: [...], NY1: [...] }
ai:
  skills: { macro: skills/gc/market_macro.md, trader: skills/gc/trader_expert.md, options: skills/gc/options_flow.md }
  brief_title: "GOLD MARKET BRIEF"
```

**Precedence (preserves today's behavior exactly):**

```
flat env var  >  template file value  >  dataclass default
```

Flat env vars (`ABSORPTION_TRIGGER_VOLUME=...`) keep working and apply **globally to all
instances in the process**. They are *not* gaining a per-instance addressing scheme — per-instance
deltas belong in the profile (§5). This keeps the single-product deployment story untouched
(today's `.env` keeps doing what it does) and stays natural for container-per-product, where each
container has exactly one instance anyway.

### 4.3 Units and portability — the honest part

MT templates port across symbols because their parameters are unit-free (periods, percents).
BookSmart's are mostly *calibrations in absolute units*. Three classes, and the template format
should annotate which is which:

| Class | Examples | Porting story |
|---|---|---|
| **Portable as-is** | ADV multiples (UOA volume 2/5/10/20), ratios, z-scores, windows/periods, value-area % | Copy to a new template; review only |
| **Mechanically normalizable** | $2.00 liquidity width (= 20 GC ticks), hold/break bands already in ticks, strike band $ (≈ vol-scaled), premium tiers (dollars are cross-product comparable but liquidity-dependent) | Seed the new template via spec `tick_size` / ATR / ADV conversion, then review |
| **Genuinely behavioral — must re-tune** | 20-contract single print (large for GC, noise for ES), absorption trigger volumes, buysell z-thresholds + BOCPD priors (distribution-dependent), SVI bucket volume + regime thresholds, GEX bands, level-reaction tiers | Weeks of GC tuning do **not** transfer. Requires the observe-mode soak (§7) |

**Decision (D9):** do **not** re-express the GC template in normalized units — `gc-default.yaml`
is transcribed byte-equivalent from current production values (zero behavior risk). Normalization
is a *seeding tool for new templates only*.

### 4.4 Skills

The three skill files are gold prose ("you are a senior gold futures analyst…") loaded verbatim —
plus two gold-hardcoded fallback prompts inside `ai/prompt_builder.py` (per May assessment). Plan:

- Move to per-product directories: `skills/gc/*.md`, `skills/es/*.md`. The template's `ai.skills`
  block points at them.
- Light template substitution (`{{product_name}}`, `{{contract_label}}`) for the shared
  scaffolding; but macro knowledge genuinely differs per product (gold macro ≠ index macro ≠
  energy macro), so per-product files are the primary mechanism, not substitution.
- Brief title and formatter labels come from template/spec, killing the `bot.py`/`formatters.py`
  literals.

AI cost scales ~linearly with products (briefs per killzone per product, signal evaluations).
DeepSeek-only chain makes this tolerable; it is still a real number worth stating per added
product.

---

## 5. Layer 3 — SessionProfile

### 5.1 Shape

One YAML file = one deployable session. Selected by a single new env var `BOOKSMART_PROFILE`
(path). **No profile set → implicit single-GC profile assembled from today's env vars** — current
deployments run unchanged without touching compose.

```yaml
# config/profiles/prod.yaml (illustrative)
meta: { id: prod, description: "GC live + ES observation" }
instances:
  - instance_id: gc
    product: GC
    template: config/templates/gc-default.yaml
    mode: live                    # live | observe
    delivery:
      chat_id: "-1003872663727"
      threads:                    # today's 16 TelegramConfig ids become this map
        liquidity: 1037
        key_levels: 2350
        svi: 1035
        signals: 4
        buysell: 1033
        delta: 1041
        liquidity_marker: 11249
        hedging: 1046
        hedging_0dte: 54650
        large_trades: 1039
        absorption: 1050
        monitoring: 1
        uoa: 2
        briefs: 3
        news: 2353
    features: { options: true, news: broadcast }

  - instance_id: es
    product: ES
    template: config/templates/es-draft.yaml
    mode: observe                 # runs full pipeline, suppresses signal/alert broadcasts
    delivery: { chat_id: "-100XXXXXXXXXX", threads: { ... } }
    features: { options: true, news: broadcast }   # ES options first-class via CBOE (decision 9); news is an enum (decision 14)
```

### 5.2 Delivery (Telegram) model

- `TelegramConfig` (`config.py:173-217`: one token, one `group_id`, 16 flat thread ids) becomes:
  **one global bot token + per-instance `(chat_id, thread-map)`**. The existing ids are simply the
  GC instance's map.
- **Recommended topology (D6): one supergroup per product**, same topic layout in each, rather
  than N×16 topics in one group. Cleaner muting per market, and per-chat Telegram limits
  (~20 msg/min/group) isolate per product. The bot-global ~30 msg/s budget is shared regardless —
  see risk R4.
- Inbound runtime commands (e.g. the runtime-mutable `large_trade_min_size`) route by `chat_id` →
  instance, so "set threshold 25" in the ES group mutates only the ES instance. Today's
  `_is_matching_thread` single-group check generalizes to the configured chat set.
- The manual brief trigger file gains an optional instance token (`brief_now.txt` content names
  the instance; absent → sole/first instance) — same for any future runtime triggers.
- **Per-chat rate limiting (token bucket) is a hard prerequisite before any fan-out** — the
  telegram package currently has none (May assessment; still true).

### 5.3 Instance identity and modes

- An instance is `(product, template)` with an explicit `instance_id`. **v1 constraint: at most
  one instance per product** — DB rows stay keyed by instrument/contract symbol exactly as today.
  The `instance_id` field exists so a future "two GC instances with different templates"
  (MT lets you do this — two XAUUSD charts, different templates) doesn't need a schema rethink,
  but it is explicitly out of scope now.
- `mode: observe` is the onboarding mechanism (§7): the full pipeline runs (feed, indicators, DB
  persistence, optionally briefs to a staging chat) but signal/alert broadcasts are suppressed.
  Precedent: the iceberg dormant gates and the indicator-audit method. This is a profile concern,
  not a template concern — the same template can be observed in one session and live in another.

---

## 6. Consumption by either runtime

The triad is identical in both runtime shapes — that is the point of building it first:

| | Pattern 3 (container per product — current sprint plan) | Pattern 2 (N products, one process — May assessment) |
|---|---|---|
| Profile | Each container: `BOOKSMART_PROFILE=config/profiles/gc.yaml` (one entry) | One container: `profiles/all.yaml` (N entries) |
| `main.py` | Unchanged flow, builds 1 instance from the entry | Refactor to loop over entries → N pipeline instances (`dict[symbol, indicator]` fan-out in `process_feed()`) |
| Bridge | One shared bridge (single Rithmic login — never two), all containers' subscriptions additive | Same bridge, one client |
| Extra prerequisites | MS-1 bridge multi-client safety, MS-4 per-product volumes/SQLite, MS-5 compose layout | May assessment §3 blockers (orchestrator, `NatsFeed` per-symbol aggressor-inference state, options feed) **plus** NATS resilience phases A–C — a sync options pipeline that blocks the loop 20 s+ would freeze *all* products in one process |
| Failure isolation | Bulkheads — one product crash ≠ others | One process = shared fate |
| Cross-symbol context (correlation in briefs, shared macro view) | Not possible without a new aggregation service | Natural |

The config work removes *configuration* as a variable from that decision, leaving it a pure
runtime/ops tradeoff to make later, with the NATS work and live experience in hand.

---

## 7. Onboarding a new product (the real cost)

Plumbing is days; calibration is the long tail. The repeatable recipe this design enables:

1. **Spec** — write `products/<id>.py`: calendar (delivery months, roll rule), market hours +
   holidays, tick size/value, options grammar if supported (or `options: None`). Small, testable,
   one-time. (For ES: quarterly H/M/U/Z calendar, CME equity hours, ES/EW options grammar — note
   the weekly-family grammar will need the same live probing GC's did.)
2. **Template seed** — generate `<id>-draft.yaml` from `gc-default.yaml`: portable values copied,
   normalizable values converted via spec (ticks/ADV/ATR), behavioral values flagged
   `# UNCALIBRATED`. The dead `for_es()/for_nq()` presets are review input here, not trusted
   values.
3. **Observe soak** — profile entry with `mode: observe`, delivery to a staging chat. Collect the
   product's distributions (trade-size percentiles, depth shape, ADV per strike, SVI bucket fill
   rates) for 1–2 weeks of sessions.
4. **Calibrate** — set the behavioral thresholds from observed distributions; document in the
   template's `meta.calibrated` field (the `calibration.py` discipline, generalized).
5. **Go live** — flip `mode: live`. Go-live gate checklist: thresholds reviewed per section, skill
   files written, thread map created, econ-calendar relevance reviewed, AI cost accepted.

---

## 8. Migration sequence (behavior-neutral increments)

Each step ships independently, GC prod output identical after every step. **Step 0 makes
"identical" checkable.** Not a sprint plan — sizes are rough order only; a sprint plan should
follow once this design is agreed.

| Step | Content | Size | Neutrality check |
|---|---|---|---|
| 0 | **Golden config snapshot test**: serialize every loaded config object (indicators, UOA, options, telegram, killzones) for current GC and assert equality across all later steps | S | The test itself |
| 1 | **ProductSpec + registry**, GC only. Re-point: `GCContractCalendar` behind `spec.contract_calendar`; `is_gc_market_open` → `spec.market_hours.is_open()` (6 call sites); options roots/symbology/expiry-walltime → `spec.options`; spot fallback; kill the silent `"GCM5"`/`"GC"` defaults (make instrument required); formatter/title literals | M–L | Step 0 + full test suite |
| 2 | **`gc-default.yaml` template + loader**, precedence env > template > defaults. `for_gold()` content transcribed; ES/NQ presets exported as `*-draft.yaml` marked UNCALIBRATED; `calibration.py` values move in (file remains as re-export shim until callers migrate) | M | Step 0 |
| 3 | **Profile file + loader**, single GC entry; `TelegramConfig` ids become the entry's delivery map (env-var compatibility shim); no-profile fallback = implicit GC profile from env | M | Step 0 + live smoke |
| 4 | **Skills reorg** — `skills/gc/`, prompt-builder substitution, fallback prompts de-golded | S | Brief diff on staging |
| 5 | **DB keying gaps** — Alembic: `system_metrics` PK gains `instrument`; `market_briefs` gains `instrument` column. Verify-and-fix list: signals SQLite (`signals/repository.py`), bias-tracker state, econ-calendar state, `minute_bars` (believed keyed — confirm) | M | Migration tests |
| 6 | **Per-chat Telegram rate limiter** (token bucket) — required before any second chat exists | S–M | Unit + soak |

After step 6 the runtime decision (Pattern 2 vs 3) is unblocked and purely about ops/isolation.

---

## 9. Risks

| # | Risk | Mitigation |
|---|---|---|
| R1 | **Calibration debt masquerading as config** — a template file for ES full of GC-shaped numbers produces confidently wrong signals | `mode: observe` soak is mandatory; `# UNCALIBRATED` flags; go-live checklist (§7) |
| R2 | **Refactor regression on GC prod** — step 1 touches the most entrenched call sites (`is_gc_market_open` ×6) | Golden snapshot (step 0), full suite in Docker per repo norm, staged deploys |
| R3 | **Options chain scale** — one GC chain's discovery payload already needed the NATS 1 MiB → 8 MiB bump; N chains multiply discovery payloads, subscriptions, and BBO volume | Bridge pre-filter (shipped b0bfa6a) helps; keep per-product `features.options` toggles; revisit payload headroom before second options-enabled product |
| R4 | **Telegram bot-global throughput** — one token ≈ 30 msg/s globally; N products share it *even in the container-per-product runtime* (N processes, same token, no coordination) | Per-chat limiter (step 6); if N grows, either per-product bot tokens or a shared send-budget service |
| R5 | **Holiday/session data rot** — `CME_HOLIDAYS_2026` is a 2026-only list; multi-product multiplies the maintenance | Spec makes it per-product and visible; consider a yearly-update checklist item or exchange-calendar source later |
| R6 | **Killzone semantics don't transfer** — ASIA/LONDON/NY windows were tuned for gold's liquidity rhythm; index/energy products have different session character | Killzones are template fields (per product), not global constants; treat killzone windows as calibration, not copy-paste |
| R7 | **Econ-calendar/news relevance** — current Forex Factory scope (US/Japan/China + oil/geopolitics) is gold-shaped | Add per-template relevance tags when the second product arrives; `features.news` toggle in the meantime |
| R8 | **Shared Rithmic login** — exactly one bridge ever (prod/staging contention already a known constraint) | Unchanged by this design; all products multiplex one bridge; profile docs should state it |

---

## 10. Decisions taken / deferred

**Taken in this draft (overridable on review):**

- D1 Spec = typed Python registry (`src/booksmart/products/`), not YAML.
- D2 Template = YAML under `config/templates/`, hydrating existing dataclasses; precedence env > template > defaults.
- D3 Profile = YAML under `config/profiles/`, selected by `BOOKSMART_PROFILE`; absent → implicit GC profile (zero-touch back-compat).
- D4 Instance = `(product, template)` + `instance_id`; v1 = max one instance per product; DB keying unchanged.
- D5 No per-instance env addressing; flat env stays global; per-instance deltas live in the profile.
- D6 Telegram: supergroup per product (vs topic-multiplication in one group).
- D7 Killzones → template; market hours/holidays → spec.
- D8 Skills: per-product directories + light substitution; template points at the set.
- D9 GC template transcribed byte-equivalent (no unit normalization churn on GC); normalization is a seeding tool for new products only.
- D10 `mode: observe | live` per profile entry as the onboarding mechanism.

**Deferred (need owner input or later data):**

- Which second product first (ES? NQ? SI shares COMEX metals character; CL has the strongest
  options culture). Drives which spec/template gets written first and what "observe" data to
  collect.
- Supergroup-per-product confirmation (D6) — cosmetic but hard to reverse once threads accumulate
  history.
- Runtime shape (Pattern 2 vs 3) — deliberately out of scope; revisit after steps 0–6 with NATS
  resilience work landed.
- Per-product bot tokens (R4) — only if/when product count makes the shared budget visible.
- Weekly-options scope per new product (GC's weekly families took live probing; ES's EW
  symbology needs the same).

---

## 11. Glossary

| Term | Meaning here |
|---|---|
| **ProductSpec** | Immutable facts about an instrument family (GC, ES…): calendar, hours, tick, options grammar. Code, registry-loaded. |
| **AnalysisTemplate** | A named bundle of every analysis tunable, hydrating the existing config dataclasses. YAML, per product (portable fields could one day be shared). |
| **SessionProfile** | The set of instances to run: (product, template, delivery, mode, features). YAML, selected by `BOOKSMART_PROFILE`. |
| **Instance** | One running pipeline bound to one product via one template — the equivalent of a chart in MT/Sierra. |
| **observe mode** | Full pipeline, suppressed outbound signals/alerts; the calibration soak state for a new product. |
