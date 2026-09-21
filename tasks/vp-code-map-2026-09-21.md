# Volume profile data-flow map

This is the report of a read-only `Explore` agent, dispatched 2026-09-21 for phase 5 of
`tasks/vp-specialist-upgrade-2026-09-21.md`. It read the tree at `9ef274c9`, so resolve a citation
with `git show 9ef274c9:<path>` and not by opening the working copy. The main thread wrote this
file from the agent's hand-back, with the wording unchanged apart from style-gate fixes. Each
claim below is a hypothesis unless the last section, "Verified by the main thread", lists it as
opened in the source.

All paths are relative to the repo root.

## 1. Production: `src/booksmart/indicators/volume_profile/`

`VolumeProfileTracker.get_state()` (`tracker.py:331-391`) is the single live output. `snapshot()`
(`tracker.py:393-414`) is the persisted subset.

| Field | Computed? | Where |
|---|---|---|
| POC price, volume, delta | yes | `analytics.py:22 compute_poc`; emitted `tracker.py:368-370` |
| VAH and VAL (70%, expanding from the POC) | yes | `analytics.py:38 compute_value_area`; `tracker.py:371-372` |
| `value_area_pct` | yes (config echo) | `tracker.py:373` |
| Developing VAL, VAH, POC plus `developing_coverage_minutes` | yes: rolling 120 min of 30 min slices, floor 30 min | `tracker.py:522-539`, routed `:427-461`, emitted `:374-377` |
| HVN list (price, volume, delta, buy, sell) | yes: local peaks, prominence at least 0.25 of the POC, de-clustered | `analytics.py:85 compute_hvns`, `_node_dict:290`; `tracker.py:386` |
| LVN list (price, volume) | yes: valleys between accepted peaks, at most 0.40 of the smaller peak | `analytics.py:137 compute_lvns`; `tracker.py:387` |
| `price_buckets` per bin {price, volume, buy_volume, sell_volume} | yes | `tracker.py:295-317`, emitted `:388` |
| `session_high`, `session_low` | yes | `tracker.py:151-154`, emitted `:378-379` |
| `total_volume`, `coverage_start`, `coverage_end` | yes | `tracker.py:333, 380-385` |
| `prior_day` {date, poc, VAH, VAL, session_high, session_low} | yes, from the database | `tracker.py:261-278`; `repository.py:77 get_latest` |
| `naked_prior_pocs` [{price, date, age_days}] | yes: prior POCs untouched by later persisted ranges, max 3, live-filtered | `analytics.py:187 compute_naked_pocs`; `tracker.py:280-293, 595-608` |
| `instrument` | yes | `tracker.py:366` |
| Single prints, poor high or low, excess, spike base, profile shape or distribution, initial balance, overnight high and low, gaps, weekly or monthly or multi-day composite, virgin POC | **absent, not even named** | see Absences |

**Participation floor.** Below `min_occupied_bins` the POC, VA, HVN, and LVN are nulled;
`price_buckets`, the extremes and `total_volume` still ship (`tracker.py:359-363`, comment
`:353-358`).

**Session and timeframe.** One profile only: the CME daily session, reset at 21:00 UTC (DST) or
22:00 UTC (`main.py:4593-4594 expected_hour = 21 if is_dst else 22`, reset at `main.py:4620`),
plus a contract-roll reset at `main.py:2748`. The developing profile persists across the daily
reset by design (`tracker.py:224-243`). There is no RTH-only profile, no overnight-only profile,
and no weekly or composite profile.

**Bin size.** `cluster_ticks` times the heatmap `tick_size` (`tracker.py:95-129`). GC 10 ticks is
$1.00, ES 4 ticks is 1.00 pt, NQ 20 ticks is 5.00 pts.

**`acceptance.py`** decides value-area *acceptance* from minute closes. It counts consecutive
1-minute closes outside one settled VA edge plus the volume printed in those minutes
(`acceptance.py:121-168`). Inputs: the `TradeEvent` stream (price, volume, exchange_timestamp) and
a callable returning the settled `(VAL, VAH)` including the participation floor
(`tracker.py:319-329`). It emits `ValueAreaAcceptanceEvent` when closes reach
`acceptance_min_closes` (2) **and** the volume outside reaches `acceptance_min_volume` (150)
(`acceptance.py:162-168`), and `ValueAreaExcursionEvent` of kind STARTED or REJECTED (`:170-195`).
A session reset drops a run silently (`:98-107`).

## 2. The mech dimension

**The claim in the brief is confirmed.** `src/booksmart/ai/mech_dimensions.py:953 def
classify_volume_profile(ctx, ladder=None, now=None)`:

```
979:    if all(vp.get(field) is None for field in _DEVELOPING_VA_FIELDS):
980:        return _defer("volume_profile", "developing_va_disabled")
983:    return _defer("volume_profile", "developing_va_unimplemented")
```

There is no non-DEFER return. Inputs: `ctx["volume_profile"]` only; it returns `None` if that key
is absent (`:975-978`). `ladder` and `now` are documented as unused (`:972`).
`_DEVELOPING_VA_FIELDS` is the three developing keys (`:946-950`). Since the templates ship
`developing_va_enabled: true`, the live reason is `developing_va_unimplemented` (reason text at
`:67`). The defer state for the key is `BALANCE` (`specialists/contract.py:117`).

**`mech_inputs.py`** gathers exactly three VP fields: `vah`, `val`, `poc` from
`ctx['volume_profile']` (KEYMAP `:102-104`; extraction `:441-444`). Nothing developing, no HVN or
LVN, no naked POC. `value_reject_active` is hard-coded `False` (`:119`, `:535`).

## 3. The specialist prompt: `skills/specialists/volume_profile.md`

The doctrine is about 10 lines. It is a Dalton auction-theory MAP, explicitly **not a votable
dimension** (`:9-20`). It must never present a value level as independent confirmation of a book
level, because both derive from traded volume on different grids (`:14-20`). Role class MAP first,
TRIGGER second: POC magnet, VA bracket, HVN shelves, LVN gaps, naked prior POCs as GATE-6 targets
(`:22-31`). It fires only on VALUE ACCEPTANCE or VALUE REJECTION (`:25-28`). It owns the
DEMAND/SUPPLY and MARKET MOVEMENT lenses, weakly ACTIVITY through per-bin delta, and is forbidden
INTENT and REWARD (`:33-47`). It maps CONTINUATION, REVERSAL, and BALANCE (`:49-54`). It may only
contribute a structural tell to exhaustion archetypes (`:55-60`). The one unbreakable doctrine is
to read bias off the **developing** VA, never the session VA (`:62-69`). It emits a fixed OUTPUT
CONTRACT with CURRENT_BIAS, STATE, TRAJECTORY, CONFIDENCE, PRIMARY_LEVEL, PRIMARY_LEVEL_ROLE,
ONE_LINE, REPORT, and KEY_TRANSITIONS (`:97-113`).

Tokens: `{{vp_product}}` (`:2`) and `{{vp_grid}}` (`:16`), filled per product at
`prompt_builder.py:167-170` (GC), `:186-188` (ES).

**Stale claim inside the prompt.** `:71-82` states "The developing window is DISABLED by default
(`developing_va_enabled=False`" and continues. That is false today: `config.py:46 developing_va_enabled: bool
= True` and all three templates set `true`.

**Is it sent to an LLM?** `load_specialist_prompt` loads it (`ai/specialists/registry.py:69-84`,
line 84 `return _prompts()._load_skill(f"specialists/{key}")`), and the only use is
`ai/specialists/runtime.py:426 system = load_specialist_prompt(key)` inside `generate_panel`.
`generate_panel` is reached only when `specialists_enabled`:

- `orchestrator.py:2649 specialists_enabled = load_ai_config().specialist_enabled`
- `orchestrator.py:2666-2678`: `if specialists_enabled: panel = await
  self._specialist_runtime.generate_panel(...)` `else: panel = self._build_mech_panel(...)` and
  `panel_provider, panel_model = "mech", "mech-dimensions-v1"`
- `config.py:242 specialist_enabled: bool = False  # env: AI_SPECIALIST_ENABLED`
- `docker-compose.yml:18`, `:104`, `:165` all set `AI_SPECIALIST_ENABLED: "false"` on GC, ES, and NQ.

**Answer: on the in-repo configuration the prompt is NOT sent to an LLM. The volume_profile
specialist is answered mechanically by `classify_volume_profile`, which always DEFERs.** Caveat
from the agent: it did not read `.env.prod`, which could override; `docker-compose.yml` sets the
literal in the service `environment:` block, which wins over `env_file`.

## 4. Payload to the specialist

`OWN_PAYLOAD_KEYS["volume_profile"] = ("volume_profile",)`, one ctx key
(`ai/specialists/registry.py:279`); `OWN_INPUT["volume_profile"] = "volume_profile"` (`:246`).
`runtime.py:632-633` hands the whole `get_state()` dict through verbatim. **Correction to the
brief:** the tracker has no `get_summary`; that name belongs to `LiquidityMarker`
(`indicators/liquidity/dynamics.py:851`). A grep for `get_summary` over `src/` returns 5 hits, none
in the volume_profile package.

`adapters.py` exposes VP to *other* specialists. `_vp_levels` (`:132-155`) reads `developing_poc`,
`developing_value_area_low/high`, `poc`, `value_area_low/high`, `high_volume_nodes[].price`.
`VolumeProfileLevelAdapter` (`:540-550`) reads the three developing fields only. `_hvn_nearby`
(`:480-482`) tags book levels with `hvn_nearby`.

## 5. Downstream consumers

| Consumer | Reads VP? | Fields | Where |
|---|---|---|---|
| `fusion.py` | findings only, not ctx | `findings["volume_profile"]` into `fuse_shared_level`. **Observable only, zero weight** since A4 | `fusion.py:31`, `:357-360` |
| `mech_directive.py` | yes | `vah`, `val`, `poc` (via `mech_inputs`) in R6 chop (`:624-626`), R8 overextension (`:641-648`), and the KEY LEVELS digest (`:1101-1108`); R8 reads the `findings["volume_profile"]` state | `mech_directive.py:443, 448, 624, 645` |
| `dimension_ledger.py` | no VP data | explicitly excludes volume_profile from the tally | `dimension_ledger.py:13` |
| `specialists/runtime.py` | yes | whole `ctx["volume_profile"]` into the prompt and the cache digest (dead while the flag is off) | `runtime.py:632, 426` |
| Brief builders | via `prompt_builder` | full `<volume_profile>` block: POC with volume and delta, coverage span, total_volume, VA, **developing VA plus coverage minutes**, session range, HVNs (volume, delta, buy, sell), LVNs, prior_day, naked POCs | `prompt_builder.py:1621-1735`. `src/booksmart/briefs/` holds only storage and formatting: a grep for `volume_profile\|value_area\|poc` there returns 0 hits |
| Signals, construction | yes, heavily | `structural_levels` magnets from `poc, developing_poc, vah, val, developing_vah, developing_val, session_high/low, high_volume_nodes, prior_day(5), naked_prior_pocs` (`construction.py:982-1015, 1529`); void geometry from POC and HVN peaks and LVNs (`:1203-1216`); value-area excursion fade recipe from `value_area_high/low, coverage_start/end, excursion_started_at/extreme/side` (`:716-787`) | see Fields |
| `_recipe_stops` | yes, indirectly | `orchestrator.py:3854-3868` iterates `build_construction_menu(...).offered`, so every VP-origin candidate's `required_stop`; `structural_levels` also feeds `plan_trade_geometry` at `:3925-3926` | see Fields |
| VALUE_REJECT | yes, indirectly | `level_reaction.py:63, 66-67`: a tracked level tagged `vah` or `val` that rejects fires `VALUE_REJECT_CONFIRMED`; the tags come from `clustering._fuse_volume_profile`. Consumed at `bias_tracker.py:622-639`, `trigger.py:30`, `construction.py:547-550` | see Fields |
| `bias_tracker.py` | yes | `value_area_high` and `value_area_low` for `VALUE_ACCEPT` (`:612-619`) | see Fields |
| Liquidity key levels | yes | `_fuse_volume_profile` (`clustering.py:688-790`) folds `poc, vah, val, hvn, prior_poc/vah/val/high/low, session_high/low, naked_poc` plus `get_top_volume_bins(10)` into key-level `sources`; **no developing fields, no LVN** | see Fields |
| `telegram/formatters.py` | yes, only two fields | `low_volume_nodes` as "Thin zones"; `naked_prior_pocs` as "Untested POCs" (`:411-436`) | see Fields |
| WebSocket | partial | `serialize_volume_profile_state` (`serializers.py:748-787`) ships poc, poc_volume, poc_delta, vah, val, value_area_pct, session_high/low, hvns, price_buckets, prior_day. **It drops the developing fields, low_volume_nodes, naked_prior_pocs, the coverage fields, total_volume, and the excursion fields.** Broadcast every 30 s (`main.py:5725-5736`). History: `history_api.py:430-442` (persisted subset) | see Fields |
| Frontend | yes | `useStructureLive.parseVp` (`:108-120`): poc, poc_volume, poc_delta, vah, val, value_area_pct, session_high/low, hvns, prior_day into `VolumeProfileModule.tsx:58-107`. `useOverlayData.ts:555-589` into `VpLive` (poc, vah, val, sessionHigh/Low, priorDay, bins), then `overlays/keyLevels.ts` lines and `engine/profileBand.ts` bars. No frontend file reads the developing fields, LVNs, or naked POCs | see Fields |

`context_engine.py` adds three VP keys that the tracker does not produce: `excursion_started_at`,
`excursion_extreme`, `excursion_side` (`:400-452`, written `:450-452`).

## 6. Key levels and reference levels

**Exists:** `src/booksmart/indicators/liquidity/historical_levels.py`. `HistoricalLevelProvider`
rolls persisted 1-minute bars into four families of high and low reference levels: session-group
(`sghi`/`sglo`, ASIA/LON/NY), daily (`dhi`/`dlo`), weekly (`whi`/`wlo`), monthly (`mhi`/`mlo`)
(`:1-18`, `:43-53`, `_SESSION_GROUPS:57`). These fuse into key levels through
`clustering._fuse_volume_profile`'s `extra_candidates` (`clustering.py:760-763`) and render at
`prompt_builder.py:1411-1428` and in `telegram/formatters.py` (`_key_level_hilo_lines`). Config
`hilo_*` at `indicators/liquidity/config.py:66-70`, `config.py:625-629`.

**Prior-day** exists twice: VP `prior_day` (`tracker.py:261-278`) and daily `dhi`/`dlo`.

**Returns nothing** (see Absences): overnight session high and low as a named level, initial
balance, VWAP, halfback, single prints, poor high or low, excess, spike base, gap fill.

## 7. Config per product

| Key | gc-default | es-draft | nq-draft |
|---|---|---|---|
| `value_area_pct` | 0.70 | 0.70 | 0.70 |
| `max_hvns` | 9 | 9 | 9 |
| `hvn_prominence_pct` | 0.25 | 0.25 | 0.25 |
| `lvn_max_pct` | 0.40 | 0.40 | 0.40 |
| `naked_poc_lookback_sessions` | 10 | 10 | 10 |
| `developing_va_enabled` | true | true | true |
| `developing_window_minutes` | 120 | 120 | 120 |
| `developing_slice_minutes` | 30 | 30 | 30 |
| `developing_min_coverage_minutes` | 30 | 30 | 30 |
| **`cluster_ticks`** | **10** ($1.00) | **4** (1.00 pt) | **20** (5.00 pts) |
| **`min_occupied_bins`** | **16** | **20** | **18** |

Only `cluster_ticks` and `min_occupied_bins` differ. `acceptance_min_closes` (2) and
`acceptance_min_volume` (150) are **not in any template**; they are dataclass defaults only
(`config.py:33-34`).

## Absences, with the grep that showed each

Every line below is a grep the agent ran, case-insensitive, over `src/` unless stated. A zero from
a grep is a zero for that spelling only.

- `initial_balance`: 0 hits in `src/`. Also `initial_balance|initialBalance|\bib_high\b|\bib_low\b`
  over the whole repo: 0 hits.
- `overnight_high`: 0 hits in `src/`. `overnight_low`: 0 hits. The word `overnight` appears only in
  prose and comments: `prompt_builder.py:128-145`, `main.py:560`, `geometry.py:200`.
- `vwap`: 1 hit in `src/`, `ai/output_quality.py:70`, a vocabulary token in a degenerate-output
  word set. Nothing computes a VWAP.
- `halfback`: 0 hits repo-wide, searched with
  `initial_balance|...|halfback|single_print|poor_high|poor_low|spike_base|virgin_poc|tail_extension`
  over the repo. The only hit in that whole alternation was a test *name*,
  `tests/ai/test_specialist_assembler.py:526`.
- `single_print`: 0 hits in `src/` (same repo-wide grep).
- `poor_high`, `poor_low`: 0 hits in `src/`.
- `excess`: 0 hits in `src/`.
- `spike_base`: 0 hits in `src/`. The bare word `spike` appears in unrelated liquidity and options
  code.
- `virgin`: 0 hits in `src/`. The concept exists only under the name `naked` (`analytics.py:187`).
- `gap_fill`: 0 hits in `src/`.
- `weekly_profile`, `composite_profile`, `multi_day`: 0 hits each in `src/`. No profile is built
  over anything but the one CME daily session.
- `profile_shape`: 0 hits in `src/`. Also
  `profile_shape|double_distribution|p_shape|b_shape|trend_day|neutral_day|profile_type|tpo|market_profile`
  over `src/`: no hit is a VP shape classifier. All hits are unrelated `distribution` or `balanced`
  words in the delta, heatmap, and level_reaction modules.
- VP fields in the brief-storage module: `volume_profile|value_area|poc|vah|val|developing_` over
  `src/booksmart/briefs/` returns 1 hit, the docstring `__init__.py:1`. The briefs package holds no
  VP data.
- `get_summary` over `src/`: 5 hits, none in `src/booksmart/indicators/volume_profile/`. The
  tracker's public accessor is `get_state`.

## Verified by the main thread, 2026-09-21

The agent's claims above were hypotheses. These are the ones the gap analysis rests on, each
opened in the source by the main thread. "Confirmed" means the cited lines say what the map says.

| Claim | Where it was checked | Result |
| --- | --- | --- |
| `classify_volume_profile` returns a DEFER on every path | `src/booksmart/ai/mech_dimensions.py:944-983` | Confirmed. Two returns, `developing_va_disabled` and `developing_va_unimplemented`; the docstring names F8b as the unbuilt rule |
| The specialist prompt is loaded only on the LLM specialist path | `load_specialist_prompt` call sites, `ai/specialists/runtime.py:426` and `:617`; the gate at `ai/orchestrator.py:2649-2678` | Confirmed |
| That path is off in production | `docker inspect`, filtered to the three flag names, on all three product containers | Confirmed. `AI_SPECIALIST_ENABLED=false`, `AI_MECH_CANDIDATE_ENABLED=true`, `AI_MECH_DIMENSIONS_ENABLED=true` on GC, ES, and NQ |
| The mech directive reads three numbers from the profile | the `mech_inputs` key map | Confirmed. `vah`, `val`, and `poc`; `value_reject_active` is a constant `False` |
| The profile does not vote in fusion | the fusion leg list | Confirmed |
| The brief narrative sees three numbers from the profile | `src/booksmart/ai/narrative.py:1-60`, `_SNAPSHOT_VALUES` | Confirmed, and one addition: the same tuple carries `trend_1h`, `trend_30m`, and a `calendar_facts` block with a `session` and a `cash_close_et`, so a session notion already reaches the brief |
| One profile for each CME daily session, and nothing longer | the reset at `src/booksmart/main.py:4620` | Confirmed |
| The WebSocket serializer drops the developing fields, LVNs, naked POCs, coverage, and excursion fields | `src/booksmart/websocket/serializers.py:748` | Confirmed |
| The absences | the greps above, rerun in content mode | Confirmed. One false hit explained: `day_type` matches `holiday_type` in `orchestrator.py` and `context_engine.py`, and neither is day-type logic |

Two facts the map did not carry, measured the same day:

- `volume_profile_snapshots` stores the whole per-bin histogram. `src/booksmart/core/models.py:438-450`:
  primary key `(date, instrument)`, and `price_buckets` is JSONB. So a profile over several days
  can be built from stored rows, without replaying trades.
- How deep the stored data is, from one query over `public.volume_profile_snapshots` and
  `public.minute_bars`, grouped by `instrument`:

| Table | Instrument | First day | Last day | Days |
| --- | --- | --- | --- | --- |
| `volume_profile_snapshots` | GCQ6 | 2026-06-05 | 2026-08-03 | 26 |
| `volume_profile_snapshots` | GCZ6 | 2026-08-04 | 2026-09-18 | 32 |
| `volume_profile_snapshots` | ESU6 | 2026-07-20 | 2026-09-18 | 43 |
| `volume_profile_snapshots` | NQU6 | 2026-07-20 | 2026-09-18 | 42 |
| `volume_profile_snapshots` | ESZ6, NQZ6 | none | none | 0 |
| `minute_bars` | GCM6, GCQ6, GCZ6 | 2026-03-04 | 2026-09-21 | 78, 130, and 44 |
| `minute_bars` | ESU6 | 2026-02-12 | 2026-09-18 | 185 |
| `minute_bars` | NQU6 | 2026-02-13 | 2026-09-18 | 183 |
| `minute_bars` | ESZ6, NQZ6 | 2026-09-17 | 2026-09-21 | 4 each |

Both tables key on the contract, not on the product. ES and NQ were moved to the December
contract on 2026-09-21, so each starts with no stored profile and four days of bars. Anything
longer than one session has to decide how it joins contracts across a roll.
