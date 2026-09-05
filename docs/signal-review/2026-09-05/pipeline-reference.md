# Signal pipeline reference, 2026-09-05

Code-fact transcription for the weekly signal review (`tasks/signal-review-2026-09-05.md` SS3.3).
Every claim below carries a `file:line` citation against HEAD `2aa86bea`. Facts only; where code
and a docstring disagree, both are quoted and the disagreement is left unresolved.

Two modules define an `EmissionDecision` and the name collides: `booksmart.signals.emission`
(`src/booksmart/signals/emission.py`, the per-signal hard-gate/score decision, SS1-4 below) and
`booksmart.episodes.ledger` (`src/booksmart/episodes/ledger.py`, the EP-path bias-ledger decision,
SS7 below). They are unrelated classes with the same name in different modules.

## 1. Gates

### 1.1 Behavioral gate table (H1-H4, B1)

Defined in `decide_emission()`, `src/booksmart/signals/emission.py:321-403`. `_GATE_ORDER = ("H1",
"H2", "H3", "H4", "B1")` (`emission.py:167`) is the order a FAIL is looked up in when construction
is not enforcing; `_ENFORCE_GATE_ORDER` interleaves H5-H11 before B1 (`emission.py:168`, SS1.2).

| gate | tests | FAIL code | cell values |
| --- | --- | --- | --- |
| H1 PLAN_INCOMPLETE | `entry is None or stop is None or len(targets) == 0` (`:351`) | `H1_PLAN_INCOMPLETE` (`:354`) | PASS / FAIL |
| H2 STOP_SANITY | no live price, or the stop sits on the wrong side of the live print for the signal direction (`:368-378`) | `H2_NO_LIVE_PRICE` (`:370`) / `H2_STOP_BREACHED` (`:373`, `:376`) | PASS / FAIL / `SKIPPED_NO_PLAN` when H1 failed (`:359`) |
| H3 ENTRY_SANITY | `abs(entry - live) > entry_distance_pts`, only when live price is present (`:381-385`) | `H3_ENTRY_FAR` (`:383`) | PASS / FAIL / `SKIPPED_NO_PLAN` |
| H4 GEOMETRY | `_geometry_fails()` (`:196-218`, SS1.3) | `H4_GEOMETRY` (`:389`) | PASS / FAIL / `SKIPPED_NO_PLAN` |
| B1 CORROBORATED_OPPOSITION | `veto_fired AND panel_present AND opposed >= b1_min_opposed AND aligned <= b1_max_aligned` (`:394-403`) | `B1_CORROBORATED_OPPOSITION` (`:401`) | PASS / FAIL, **always evaluated** (docstring `:393`: "always evaluated (panel None => cannot fire)") |

H2/H3/H4 are `SKIPPED_NO_PLAN` as a block whenever H1 fails (`:358-361`); they are never evaluated
independently of H1. B1's inputs (`b1_min_opposed=3`, `b1_max_aligned=1`) are `EmissionParams`
fields at `emission.py:113-114`, not per-product; `EmissionParams` carries no per-product branching
anywhere in the file.

A FAIL on H1-H4 or B1 always sets `primary_reason` and `emit = primary_reason is None` (`:516-524`)
**when `_GATE_ORDER` is in force**, i.e. whenever `emission_decision` mode is not `enforce`
(`emission.py:515`, and see SS1.4 for which products run `enforce`). A FAIL blocks emission in that
mode. `_geometry_fails()` (`:196-218`) is a plain function, not a gate object; H4 wraps its boolean
return.

### 1.2 Construction gate table (H5-H11)

Computed by `_construction_gate_rows()` (`emission.py:243-318`) from primitive statuses on a
`ConstructionAssessment` object (`src/booksmart/signals/construction.py:294-349`), itself built by
`assess_construction()` (`construction.py:1586-1725`). These seven gates are recorded on every
signal whenever `construction_mode in ("shadow", "enforce")` (`emission.py:466`); they are only
folded into the behavioral `emit`/`net`/`final_tier` when `construction_mode == "enforce"`
(`emission.py:467`, `:509-524`). See SS1.4 for why no product currently reaches `enforce` here.

| gate | source status field | tests | FAIL code(s) | non-FAIL cells |
| --- | --- | --- | --- | --- |
| H5 ARCHETYPE_RECIPE | `recipe_status` | recipe selection, `_select_recipe()` (`construction.py:1728-1789`) | `H5_RECIPE_DATA_UNAVAILABLE` (menu unavailable or selected candidate's own data incomplete, `:1738`, `:1761`), `H5_NO_RECIPE` (no entry, or no candidate within `entry_anchor_max_ticks` of entry, `:1740`, `:1747`), `H5_RECIPE_DIRECTION` (`:1764`), `H5_ENTRY_TOPOLOGY` (`:1768`, `:1771`, `:1774`), `H5_ENTRY_NOT_LIVE` (entry not within `entry_live_tolerance_ticks` of live, `:1778`), `H5_DECLARATION_MISMATCH` (`:1782`, `:1784`, `:1787`) | PASS (`emission.py:257-258`, any non-PASS status becomes gate FAIL, no SKIPPED cell) |
| H6 STOP_ANCHOR | `stop_status` | the stop sits behind the recipe's anchor (`construction.py:1656-1670`) | `H6_STOP_NOT_BEHIND_ANCHOR` (`:1670`) | PASS; `SKIPPED` when the recipe carries no trustworthy stop reference (`emission.py:270-271`) |
| H7 STOP_VOID | `void_status` | `_assess_void()` (`construction.py:1234-1280`): every LVN-bounded interval the entry-to-stop segment intersects must be cleared by the stop plus a buffer | `H7_STOP_INSIDE_VOID` (`:1276`, `:1278`) | `NO_VOID` and `PASS` both map to gate PASS (`emission.py:278`); `SKIPPED_NO_VOID_GEOMETRY` (an LVN on the segment has no bounding peak pair, `:1270`) and `SKIPPED` map to the gate cell `SKIPPED_NO_VOID_GEOMETRY`/`SKIPPED` verbatim (`emission.py:280-281`) |
| H8 STOP_HUNT | `stop_hunt_status` | `_assess_stop_hunt()` (`construction.py:1286-1325`): FAILs only when BOTH a stop-side persistent heatmap magnet near entry AND a role-coherent verified COB block strictly beyond the stop exist (docstring `:1293-1294`) | `H8_STOP_HUNT_MAGNET` (`:1324`) | PASS; `SKIPPED` |
| H9 TARGET_SOURCED | `target_status` | `_assess_targets()` (`construction.py:1362-1441`): every declared target must match a canonical magnet | `H9_TARGET_UNSOURCED` (`:1434`), `H9_TARGET_NOT_FRONT_RUN` (`:1436`), `H9_DUPLICATE_MAGNET` (`:1438`), `H9_RANKING_UNAVAILABLE` (`:1440`) | PASS; `SKIPPED` |
| H10 T1_QUALIFIED | `t1_status` | `_assess_t1()` (`construction.py:1792-1806`): T1 must clear `min_t1_ticks` from entry, and an A/B-tier T1 must carry `qualifies_t1 is True` | `H10_T1_TOO_NEAR` (`:1795`, `:1798`, `:1800`, `:1805`) | PASS; `SKIPPED` |
| H11 RECIPE_LADDER | `story_magnet_status` + tier-dependent counts, evaluated in `_h11_row()` (`emission.py:221-240`) | mandatory story magnet check first; then, at LOW counterfactual tier, `target_count < 2` or `low_stop_too_wide`; at MEDIUM/HIGH, `target_count < 3` | `H11_STORY_MAGNET_OMITTED` (`construction.py:1833`, checked first), `H11_TOO_FEW_TARGETS` (`emission.py:233`, `:238`), `H11_LOW_STOP_TOO_WIDE` (`:236`) | PASS |

When H1 fails, all seven construction gates are forced to `SKIPPED_NO_PLAN` (`emission.py:478-480`).
When construction is not active (`construction_mode` not in `("shadow","enforce")`, or no
`ConstructionAssessment` supplied), all seven are forced to `SKIPPED_DISABLED`
(`emission.py:490-491`).

### 1.3 `_geometry_fails()` (H4), `emission.py:196-218`

Checks, in order: direction-consistent ordering of stop/entry/T1 (`stop > entry > t1` for SHORT,
`stop < entry < t1` for LONG, `:204-208`); minimum one-tick stop distance (`:210-211`); and that
targets after T1 are non-strictly monotone in the trade direction (`:213-217`). Any violation fails
H4.

### 1.4 Enforce vs. shadow: the per-product mode split

`emission_decision` and `archetype_construction` are two independent per-product mode strings, read
from `config/profiles/{gc,es-draft,nq-draft}.yaml` under `features:` (not from
`config/templates/*.yaml`, which carry no `features:` block).

- `config/profiles/gc.yaml:18-22`: `features: { options: true, news: broadcast, emission_decision:
  enforce, archetype_construction: shadow }`. **GC is the only product with `emission_decision:
  enforce`** — H1-H4/B1 hard-block emission and drive `final_tier` for GC.
- `config/profiles/es-draft.yaml` and `config/profiles/nq-draft.yaml`: both `emission_decision:
  shadow`, `archetype_construction: shadow`. For ES and NQ, H1-H4/B1 are computed and persisted on
  every signal (`emission.py:544-555`, `EmissionDecision.to_json()`) but never gate `emit` or
  `final_tier` — the docstring's phrase for this is that shadow "leaves behavior on the base
  decision" (`emission.py:464`).
- All three products run `archetype_construction: shadow`. `archetype_construction: enforce` is
  **unconditionally rejected at config-parse time for every product**:
  `src/booksmart/products/profiles.py:220-225` raises on that value regardless of which product's
  YAML sets it, and `:226-232` additionally enforces that construction may never outrank
  `emission_decision` (an `emission_decision: legacy` profile cannot declare
  `archetype_construction: enforce` either). **Consequence: H5-H11 and P3/P4 never actually block
  emission or re-tier any signal on any product currently, on any config file in the repo** — they
  are computed, scored into `counterfactual_net`/`counterfactual_tier`
  (`emission.py:474-477`), and recorded as `construction_would_block` (`:537`,
  `:553`), but that counterfactual never reaches the behavioral `net`/`final_tier`/`emit` outside a
  mode the codebase does not permit any product to run.
- `FeaturesConfig` defaults, absent a profile override: `emission_decision: str = "shadow"`
  (`profiles.py:124`), `archetype_construction: str = "legacy"` (`profiles.py:130`).

## 2. Components

All computed inside `decide_emission()` (`emission.py:321-556`) and returned in the `components`
dict (`:493-507`). `net` (or `counterfactual_net`, SS1.4) is the sum of the non-reserved,
non-`None` values.

| component | feeds it | range / notes |
| --- | --- | --- |
| E1 | dimension-count evidence. With a panel: `w_dim * (aligned - opposed)` (`:327-331`). Without a panel: signed brief-dimension count when `brief_bias` matches or opposes the signal type, else 0.0 (`:332-340`); `aligned` in this branch is `max(0, int(e1))` and `opposed` is forced to 0 (`:342-343`) | `w_dim = 1.0` (`emission.py:82`); unbounded magnitude, sign from panel/brief agreement |
| E3 BRIEF_SUPPORT | first-match cascade over `brief_bias`, `bias_status`, `alt_biases`, `brief_malformed` (`:408-420`) | values from `EmissionParams`: main-bias match `2.0 * conv_mult` (`:410`, conv_mult keyed STRONG/MODERATE/WEAK 1.0/0.75/0.5, `:87-89`), FLIPPED-to-signal `1.5` (`:412`, `:90`), alt-bias match `0.5` (`:413-414`, `:91`), ambiguous/malformed `-1.0` (`:415-416`, `:92`), opposing bias `-3.0` (`:417-418`, `:93`), else `0.0` |
| E4 DECLARED_CONF | pre-veto declared confidence, only when `confidence_explicit` (`:422-426`) | `declared_conf = {"HIGH": 1.0, "MEDIUM": 0.5, "LOW": 0.25}` (`:94-96`); `0.0` when not explicit |
| P1 VETO_OPPOSITION | `veto_reason is not None`, scaled by panel corroboration (`:428-436`) | `veto_base = -1.5` (`:97`); no panel `-1.5 * 1.0`; `opposed >= b1_min_opposed(3)` uses `veto_corrob_mult[2] = 2.0` -> `-3.0`; else `veto_corrob_mult.get(opposed, 1.0)` (`0: 0.33, 1: 1.0, 2: 2.0`, `:98-100`); `0.0` when no veto |
| P2 RISK_REWARD | R = `abs(entry - T1) / abs(entry - stop)`, skipped (`0.0`) when no plan or `abs(entry-stop) < tick_size` (`:438-448`) | `rr_ok_threshold=1.0` -> `0.0`; `rr_soft_threshold=0.6` -> `rr_soft=-0.5`; below that -> `rr_bad=-1.5` (`:101-104`) |
| TRANSITION_ALIGN | `aligned_onset_direction` vs `sig_type` (`:453-458`) | `+1.0` aligned, `-1.0` opposite, `0.0` for None/no-event/expiry. Comment (`:450-452`): "Deliberately small: a transition is flip-influence and never an auto-signal" |
| FRESH_FLOW | reserved | always `0.0` (`:501`); no computation exists yet. Module docstring (`emission.py:13`): "Components fixed at 0.0 here are rows those sheets reserve for a later plan" |
| UOA_CONFIRM | reserved | always `0.0` (`:502`); same reservation as FRESH_FLOW |
| P3 | `_p3()` (`construction.py:1849-1889`), only computed when construction is active | `-1.0` when the stop failed H6 or H7 (`:1857-1861`, "operator ruling 2026-07-17"); `None` (NOT_ASSESSABLE, absent from any sum) when no recipe/stop or H6/H7 SKIPPED (`:1862-1866`); `0.0` when the stop clears required distance within `stop_slack_ticks`; `-0.5` otherwise (`:1887-1889`). `emission.py:472-473`: "a None P3 is ABSENT from the sum (never coerced to 0.0/-1.0)" |
| P4 | `_p4()` (`construction.py:1892-1941`), only when construction is active | base penalty by T1 tier (`A:0.0, B:-0.25, C(or unmatched):-0.50`, `:1904`), minus `0.50`/`0.25` if an A/B-tier magnet in the trade's path is omitted (`:1925-1930`), minus `0.25` on a declared-tier/matched-tier contradiction (`:1932-1939`); floored at `-1.0` (`:1941`) |

**E2 is absent.** No component named "E2" exists anywhere in `emission.py`'s components dict
(`:493-507`), and `rg "\bE2\b"` returns no hits in `src/booksmart/signals/` or in the normative
build sheet `tasks/emission-gates-score-build-sheet.md`. The spec numbering jumps E1 -> E3 -> E4
with no comment anywhere explaining the gap; nothing in the code claims E2 was ever computed,
retired, or reserved (contrast with FRESH_FLOW/UOA_CONFIRM, which are explicitly reserved rows).

`base_net = e1 + e3 + e4 + p1 + p2 + transition_align` (`:460`). When construction is active,
`counterfactual_net = base_net + (0.0 if p3 is None else p3) + p4` (`:472-474`). The behavioral
`net` is `counterfactual_net if enforce_construction else base_net` (`:510`) — so for every product
today (SS1.4), the persisted `net` that drives `final_tier` and `emit` is `base_net`; P3/P4 ride
along only inside `counterfactual_net`/`counterfactual_tier`.

## 3. Tier and floor

`_tier_for_net()` (`emission.py:180-185`): `net >= tier_high(6.5)` -> HIGH; `net >= tier_medium(4.0)`
-> MEDIUM; else LOW (`emission.py:109-110` for the constants).

That raw tier is then clamped downward by panel-alignment count via `_clamp_cap()`
(`emission.py:188-193`) and `_min_tier()` (`:176-177`, lower `_TIER_ORDER` wins): `aligned <=
clamp_low_max_aligned(1)` caps at LOW; `aligned <= clamp_medium_max_aligned(3)` caps at MEDIUM;
otherwise uncapped (`:111-112` for the constants). `final_tier = _min_tier(_tier_for_net(net,
params), _clamp_cap(aligned, params))` (`:512`); the same formula, substituting
`counterfactual_net`, produces `counterfactual_tier` (`:475-477`).

**The floor.** `SCORE_BELOW_FLOOR` is set as `primary_reason` only when no gate in the active order
already failed and `net < params.floor` (`:521-522`, `floor = 2.5` at `:108`, with the comment
"2.0 -> 2.5, operator band ruling 2026-07-25 (S42b)... 2.5 holds the historical EMIT count flat"). It
is checked against the **behavioral** `net`, not the raw `_tier_for_net` input; a below-floor score
still gets a `final_tier` label, it simply also carries `primary_reason = "SCORE_BELOW_FLOOR"` and
`emit = False`. The same floor check runs a second time against `counterfactual_net` to produce
`construction_primary_reason` for every active-construction signal, whether or not it is the
behavioral reason (`:534-535`).

**`confidence_explicit`/`declared_confidence`.** Both are plain fields on `EmissionInputs`
(`emission.py:31-32`: `declared_confidence: str` and `confidence_explicit: bool`), supplied by the
caller/adapter — `decide_emission()` does not derive either from anything else. `confidence_explicit`
gates whether E4 (SS2) is computed at all (`:423-426`): when `False`, E4 is forced to `0.0`
regardless of what `declared_confidence` holds.

## 4. Construction

`ConstructionAssessment` (`construction.py:294-349`) carries the fields named in the task, with the
exact status vocabulary as inline comments on the dataclass:

- `menu_status: str` (no enum comment; values `MENU_OK` / `MENU_DATA_UNAVAILABLE`, per
  `ConstructionMenu.status` at `:283`)
- `recipe_status` — "PASS / H5_*" (`:299`)
- `stop_status` — "PASS / H6_STOP_NOT_BEHIND_ANCHOR / SKIPPED" (`:306`)
- `void_status` — "NO_VOID / PASS / SKIPPED_NO_VOID_GEOMETRY / H7_STOP_INSIDE_VOID" (`:308`)
- `stop_hunt_status` — "PASS / H8_STOP_HUNT_MAGNET / SKIPPED" (`:309`)
- `target_status` — "PASS / H9_*" (`:310`)
- `t1_status` — "PASS / H10_T1_TOO_NEAR" (`:311`)
- `story_magnet_status` — "PASS / H11_STORY_MAGNET_OMITTED" (`:312`)
- `selected_story: str | None` (`:304`) — the recipe's `story_label`, consumed by
  `_assess_story_magnet()` (`:1809-1833`) to name the mandatory magnet, if any, via
  `_mandatory_story_magnet()` (called at `:1819-1822`)
- `stop_boundary: float | None` (`:307`) — set alongside `stop_status` at the H6 stop-anchor check
  (`construction.py:1656-1670` region; the dataclass field is the persisted boundary value)
- `target_matches: tuple[dict, ...]` (`:317`) — the per-target match records `_assess_targets()`
  returns as its second tuple element (`:1371`, `matches` list built at `:1387-1431`)

Failure-code detail for `recipe_status` (H5), `target_status` (H9), `stop_status` (H6) is the H5/H9/H6
rows of the SS1.2 table above; those code strings (`H5_NO_RECIPE`, `H9_TARGET_UNSOURCED`, etc.) are
exactly what `menu_status`/`recipe_status`/etc. hold as raw values before `_construction_gate_rows()`
maps them onto a gate cell.

**`stop_source = structure` and alternatives.** `TradePlan.stop_source` (`geometry.py:100`) is one of
three string constants: `STOP_SOURCE_RECIPE = "recipe"`, `STOP_SOURCE_STRUCTURE = "structure"`,
`STOP_SOURCE_ATR = "atr"` (`geometry.py:52-54`). `_stop_candidates()`
(`geometry.py:321-372`) builds candidates in that strict priority: recipe-menu `required_stop`
values first (`:345-352`), then the nearest opposing canonical structural level offset by
`stop_buffer_ticks` (`:354-364`), then an ATR-multiple stop as last resort (`:366-370`,
`ATR_STOP_MULTIPLE = 1.5` at `:41`). `plan_trade_geometry()` (`:396-479`) drops any candidate whose
risk is under one tick (`:449-450`) or under the ATR-derived volatility floor
(`ATR_STOP_FLOOR_MULTIPLE = 0.5` at `geometry.py:46`, applied `:451-452`), then picks the
highest-priority survivor that fits the tier's cap, falling back to the highest-priority survivor
overall if none fits (`:458-465`, `cap_exceeded` flag set at `:468` rather than refusing the plan).
Per SS2 §2 in Population, `stop source | structure on all 45` — i.e. every constructed signal in this
week's window resolved through the second priority tier, not the recipe-menu (first) or ATR
(third/last-resort) tier.

`risk_ticks` is `abs(entry_price - stop) / params.tick` for the chosen candidate
(`geometry.py:448`, recorded on the returned `TradePlan` at `:474`).

**Target ladder.** `TARGET_R_MULTIPLES = (1.0, 2.0, 3.0)` (`geometry.py:49`). `_target_prices()`
(`:375-393`) computes each target as that R-multiple of the *actual* (chosen) stop distance, with T1
additionally floored at `min_t1_ticks * tick` (`:383-388`) and every later target pushed out by at
least one more R beyond the previous one so the ladder stays strictly monotone (`:389-390`, matching
what `emission._geometry_fails` requires per SS1.3).

**LOW-tier cap.** `tier_cap_ticks()` (`geometry.py:298-306`): only the LOW tier is capped, at
`params.low_risk_cap_ticks`; MEDIUM/HIGH are uncapped (`None`), and an absent/blank tier is treated
as LOW. The task's `low_risk_cap_ticks` name matches the `LOCKED_PRODUCT_PARAMS`/`ConstructionParams`
field name exactly (`construction.py:72`, `:86`, `:102`, `:139`).

**"`stop_floor_ticks`, `stop_cap_ticks`" in the code.** The code's actual field names are
`TradePlan.floor_ticks` and `TradePlan.cap_ticks` (`geometry.py:104-106`), not `stop_floor_ticks`/
`stop_cap_ticks`; no field by either of those exact names exists in `geometry.py` or
`construction.py`. `floor_ticks` is the ATR-derived volatility floor in ticks, or `None` when no ATR
is available, in which case the docstring states the floor "failed open" (`geometry.py:432-434`,
`:436-438`). `cap_ticks` is the tier cap that was applied (`tier_cap_ticks()` output), or `None` for
an uncapped tier (`:104`, set at `:476`).

**Per-product geometry constants** (`LOCKED_PRODUCT_PARAMS`, `construction.py:67-112`; cross-checked,
not read, at startup by `construction_params_for_product()`, `:170-216`, which raises
`ConstructionConfigError` on any mismatch, `:115-121`):

| field | GC | ES | NQ |
| --- | --- | --- | --- |
| `tick` | 0.10 | 0.25 | 0.25 |
| `entry_anchor_max_ticks` | 20 | 16 | 60 |
| `entry_live_tolerance_ticks` | 5 | 2 | 12 |
| `low_risk_cap_ticks` | 5 | 2 | 12 |
| `stop_buffer_ticks` | 2 | 1 | 4 |
| `stop_slack_ticks` | 2 | 1 | 4 |
| `stop_hunt_entry_ticks` | 5 | 2 | 12 |
| `stop_hunt_beyond_ticks` | 5 | 2 | 12 |
| `min_t1_ticks` | 30 | 10 | 75 |
| `front_run_ticks` | 2 | 1 | 4 |
| `strong_front_run_ticks` | 3 | 2 | 6 |
| `block_min_size` | 20 | 300 | 50 |

Common (non-per-product) `ConstructionParams` fields, `construction.py:150-167`:
`event_freshness_s=660.0`, `future_skew_s=5.0`, `absorption_persistence_min=0.50`,
`baseline_max_age_s=90.0`, `block_min_age_s=60.0`, `topology_slop_ticks=1`, `target_match_ticks=1`,
`menu_max_per_direction=3`, `rendered_suggestions_max=5`, plus the H8 COB-row field-name bindings
`cob_price_key`/`cob_side_key`/`cob_size_key`/`cob_age_key`/`cob_far_unverified_key`/`cob_bid_label`/
`cob_ask_label` (`:161-167`).

## 5. Trigger grammar

Two distinct trigger mechanisms exist under the name "trigger."

**5.1 The signal's own `trigger` string** (what fired the code-derived signal, e.g.
`"SVI_REGIME:TRENDING_LONG + ABSORPTION_BROKEN:3310.5"`). Built by `extract_trigger()`
(`src/booksmart/signals/trigger.py:50-92`) from the context dict `ContextEngine.build_context()`
produces (module docstring, `trigger.py:1-11`). It runs a fixed sequence of per-indicator checks —
`_check_svi` (`:98-118`), `_check_absorption` (`:121-159`), `_check_level_reaction` (`:178-203`),
`_check_large_trades` (`:206-219`), `_check_dynamics` (`:223-245`) — each appending either an
`events` token (a recent threshold-crossing) or an `extremes` tuple (a single-indicator reading with
a magnitude, used only as a fallback). `_insert_squeeze_setup()` (`:248-283`) then optionally splices
in a `SQUEEZE_SETUP:{LONG|SHORT}` annotation, ranked below level-reaction/absorption tokens and above
SVI tokens per its docstring (`:57-64`). The final string joins up to the first three `events` tokens
with `" + "` (`:85-86`), or, absent any event, the top two `extremes` by magnitude (`:88-90`), or
`None` when nothing fired (`:92`). Per SS2 population data, the dominant pattern is
`LARGE_TRADE:<side>:<n> + STACKING_AT_LEVEL:<p> + PULLING_AT_LEVEL:<p>`, with `SVI_REGIME:
TRENDING_SHORT` on three NQ rows.

**5.2 The brief-directive trigger token and `bias_fired_trigger`.** `bias_tracker.py` module docstring
(`:12-15`): "each trigger is a single token of the form `TYPE[:VALUE][@PRICE][#ROLE]`. The evaluators
are deliberately conservative — an unknown or unparseable trigger evaluates to NOT fired." `TYPE` is
letters/digits/underscores (digits admit the S1/S2/S3 scenario tokens), `VALUE` runs up to an `@`/`#`
delimiter, `PRICE` is a number (or a `VAH`/`VAL` token for `VALUE_ACCEPT`), `ROLE` is the trailing
`#token` (`:191-194`). `parse_trigger()` (`:205-...`) parses one token into a `Trigger` dataclass
(`:93-98`, `op`/`threshold` fields carry the comparison for `SVI_PERSISTENCE:LT0.10`-style tokens).
`evaluate_trigger()` (`:474-531`) evaluates a parsed `Trigger` against the live context, "conservative
by construction: any unknown TYPE, missing data, or [malformed input] evaluates to NOT fired"
(`:474-477`). `parse_brief_directive()` (`:291-398`) extracts the `<brief_directive>` block from a
brief and calls `parse_trigger()` on its `invalidation` field and each alternative's `activation`
field (`:365`, `:390`).

`bias_fired_trigger` is a persisted column (`core/booksmart_data_models.py:112`, `:160`) populated
from `BiasStatus.fired_trigger` at the point an attempt is recorded:
`orchestrator.py:2031-2033`, `bias_fired_trigger=(bias_status.fired_trigger if bias_status is not
None else None)`. It flows through `signals/attempts.py` (fields at `:125`, `:152`, `:197`, `:402`,
`:436`, `:487`) into `signal_attempts`. It records which brief-directive trigger token (if any) fired
to produce the `bias_status` (HOLDS/FLIPPED/INVALIDATED_AMBIGUOUS, `EmissionInputs.bias_status`
comment, `emission.py:42`) in force for that cycle — a different value from the code-derived
`trigger` string of SS5.1, which is stored separately as `signal["trigger"]`/the `trigger` argument
to `_record_attempt` (`orchestrator.py:1792` region).

## 6. Cadence, dedup and cooldown

**Cadence.** The signal loop interval is `signal_interval_seconds: int = 600  # env:
AI_SIGNAL_INTERVAL_SECONDS` (`src/booksmart/config.py:223`) — 10 minutes, wired to the orchestrator
at `main.py:3178` (per prior grep in this task; not re-quoted here).

**Dedup window.** `signal_dedup_window_minutes: int = 10  # env: AI_SIGNAL_DEDUP_WINDOW_MINUTES`
(`config.py:230`). The orchestrator constructor default is `signal_dedup_window_minutes: int = 0`
(`orchestrator.py:406`), converted to a `timedelta` at `:454-455`; `_last_directional_emission: dict[
str, tuple[datetime, str, str]] = {}` is the per-instrument state (`:465`), keyed by instrument and
holding `(emitted_at, signal_type, confidence)`.

**The suppression predicate**, `_should_suppress_directional_signal()` (`orchestrator.py:2078-2097`):
returns `False` immediately if the dedup window is zero (`:2082-2083`) or the new signal is not
LONG/SHORT (`:2084-2086`); returns `False` if there is no prior directional emission on that
instrument (`:2088-2090`); returns `False` if the new signal's direction differs from the previous
one, or the elapsed time already exceeds the window (`:2092-2093`); otherwise it suppresses **unless
the new confidence strictly outranks the previous one**, via `_CONFIDENCE_RANK = {"LOW": 0, "MEDIUM":
1, "HIGH": 2}` (`:169`) and the check `_CONFIDENCE_RANK.get(confidence, 0) <=
_CONFIDENCE_RANK.get(previous_confidence, 0)` (`:2095-2097`) — i.e. a same-or-lower confidence
repeat in the same direction within the window is suppressed; a strictly-escalating repeat (e.g. a
second LOW followed by a MEDIUM on the same instrument/direction inside 10 minutes) is allowed
through. `_last_directional_emission` is updated only on an actual emission, at `orchestrator.py:
1801-1805`.

**The gap this leaves, and the second gate that covers it.** The dedup window (10 min) equals the
signal-loop cadence (10 min) (`config.py:223`, `:230`), so a repeat landing exactly on or past the
boundary at the very next loop tick is not caught by the time check at `orchestrator.py:2092-2093`
(`now - previous_at >= self._signal_dedup_window` evaluates true). A second, independent mechanism —
`_MECH_POSITION_OPEN_GATE = "MECH_POSITION_OPEN"` (`orchestrator.py:209`) — exists in the mechanical-
candidate path specifically for this case: at `orchestrator.py:3545-3558`, before emitting, the
orchestrator reads `self._select_active_position(instrument)` and, if a **still-open same-side**
position exists, sets `signal["failed_gate"] = _MECH_POSITION_OPEN_GATE` and declines (`:3546-3549`,
with the log message "a %s position on %s is already live... the directive that produced it is still
the one in force," `:3550-3554`). This check is on literal open-position state, not on elapsed time,
so it catches a repeat the time-window dedup cannot. Comment at `:3542-3544`: "One directive produces
one trade, not one per slot," reading through `_select_active_position` "so this gate does NOT
inherit an unrelated feature flag." An opposite-side candidate while a position is open is treated as
a REVERSAL and is **not** suppressed by this gate (`:3559-3561`: "Emitted anyway, since declining
would strand the live position, but never silently" — the mechanical producer has no reversal logic
of its own, per the same comment).

## 7. The EP path

**Bias ledger.** `BiasLedger` (`src/booksmart/episodes/ledger.py:286-563`) accumulates weighted
`EvidenceContribution`s per side (`:193-224`) via `observe()` (`:331-356`), decaying by
`decay_half_life_s` (config default `1800.0`, `:60`; every product's template overrides it to
`3600.0`, per SS7's config table below). `score()`/`_raw_score()` (`:493-512`) sum the decayed,
signed weights; `_signed_weight()` (`:514-527`) treats an EXPIRED contribution as zero weight and an
INVALIDATED one as `-base * invalidated_fraction` (default `0.5`, `:71`) — evidence against its own
side, but weaker than a PROMOTED one is for it (docstring `:68-70`).

**`emission_check()`** (`ledger.py:402-442`): "High conviction AND a fresh confirming episode... The
AND is the phase" (`:403-405`). `conviction = min(1.0, max(0.0, raw))` (`:422`);
`conviction_met = conviction >= threshold` where `threshold = self.config.conviction_threshold`
(`:423-424`); `fresh = self._fresh_confirmation(side, at)` (`:425`, `_fresh_confirmation` at
`:444-484` — the newest *positive* contribution inside `freshness_window_s`, `900.0` by default
(`:63`), refusing to confirm when a newer or equally-recent negative contribution exists, `:481-483`)
`; is_new` requires that fresh confirmation to postdate whatever was last spent on that side
(`:427`). `emit = enabled and conviction_met and is_new` (`:433`); calling `emission_check()` spends
the confirmation regardless of `enabled` (`:428-429`, `:418-419`: "Spending ignores `enabled`, so a
shadow run keeps the armed system's shape").

**`conviction_threshold` is per-product, not a single 0.32.** Code default on `LedgerConfig` is
`0.60` (`ledger.py:64`). Per-product overrides in `config/templates/{product}.yaml` under
`episodes:`:

| product | `conviction_threshold` | `decay_half_life_s` override | `emission_enabled` |
| --- | --- | --- | --- |
| GC | 0.36 (`gc-default.yaml:152`) | 3600.0 | true |
| ES | 0.40 (`es-draft.yaml:186`) | 3600.0 | true |
| NQ | 0.32 (`nq-draft.yaml:194`) | 3600.0 | true |

All three override the code's `1800.0` half-life default to `3600.0` and set `emission_enabled:
true` (armed). The task prompt's framing of a single "0.32 threshold" matches only NQ; GC and ES run
higher thresholds.

**Gate logging and the `ledger_gate_decisions` table.** `EpisodeRunner._flush_ledger()`
(`src/booksmart/episodes/runner.py:725-783`) calls `emission_check()` and logs the result **"even
though it is off"** (docstring `:735-737`: "Without the log the shipped-and-off state is
indistinguishable from not built"), then calls `_store_gate_decision()` (`:775`, defined `:785-810`)
which persists via `record_gate_decision()` — `GATE_TABLE_KEY = "ledger_gate_decisions"`
(`src/booksmart/episodes/store.py:20`) — for **every** gate evaluation, armed or not. `_arm()`
(`runner.py:812-828`) is gated strictly on `decision.emit` (`:823`) and, only then, publishes an
`EpisodeArmed` event on the event bus.

**What the trader receives.** `EpisodeEmissionService.on_armed()`
(`src/booksmart/signals/episode_emission.py:269-330`) handles `EpisodeArmed`: under a lock
(`:279`, `self._allocation`), it counts already-issued signals for the session prefix via
`count_signals_for_session()` (`:280-289`, keyed on the product **root** symbol, not the contract,
so a roll does not refill or collide the counter, comment `:282-285`), builds the payload via
`EpisodeEmitter.build()` (`:290-292`, defined `episode_emission.py:147-197`, which raises `ValueError`
if the decision did not arm, `:168-169`, and returns `None` if the per-session budget
(`max_emissions_per_session`, default `3` on `LedgerConfig`, `ledger.py:85`) is spent, `:171-180`),
then **persists before sending**: `saved = await save_signal(payload)` (`episode_emission.py:296`)
happens before any delivery attempt, and delivery is skipped entirely if the save failed (`:297-305`,
docstring `:272-274`: "Persisting is the load-bearing half: an emission nobody scores teaches P8
nothing, so the store comes before anything a trader sees"). The payload itself is
`EpisodeEmission.to_signal()` (`episode_emission.py:87-111`): `confidence` is hardcoded to `"LOW"`
(`:98`), `episode_emission: True` and `episode_type` name the confirming episode type (`:101-102`),
`level_price`/`conviction`/`conviction_threshold`/`bias_reasoning` are carried (`:107-110`), and
**no `status` key is set, deliberately** — the docstring (`:90-92`) states this keeps the emission
out of `load_active_signals`' ACTIVE-rehydration path, since it "rehydrates on a LONG/SHORT type plus
a status of ACTIVE" and an EP row has no stop/target geometry to cross against a live price (SS8).

## 8. Live outcome tracking

**Writer.** `main._persist_signal_event()` (`src/booksmart/main.py:1597-1611`) is the sole writer of
`signal_events` rows, appending `{ts, signal_id, update_type, target_index, instrument, signal_type,
confidence}` to the `signal_events` batch-writer table (`:1600-1611`) for every `SignalUpdated` event
it receives, unless seeding is active or no batch writer is configured (`:1598-1599`).

**Producer.** `AIOrchestrator.check_signal_levels()` (`src/booksmart/ai/orchestrator.py:3915-4017`)
is the sole producer of `SignalUpdated(update_type="STOP_HIT"|"TARGET_HIT")` events. Its docstring
(`:3921-3934`): "Called synchronously from the hot feed loop on each throttled print, so it must be
cheap and MUST NOT raise... STOP_HIT marks the signal INVALIDATED and skips targets this tick, the
stop winning ties on the same print... TARGET_HIT flips `hit=True`... a hit target never
re-publishing." For each `ACTIVE` signal on the instrument (`:3944-3950`): STOP_HIT is checked first
(`:3963-3981`, `last_price <= stop` for LONG-mirrored-SHORT logic, `:3965`), sets
`signal["status"] = "INVALIDATED"` (`:3967`), publishes the event, then `continue`s past target
evaluation for that signal this tick (`:3981`). Target evaluation (`:3983-4007`) flips
`target["hit"] = True` and `target["hit_at"]` the first time a target price is reached, publishing
one `TARGET_HIT` per newly-crossed target. Every mutation is round-tripped via
`_persist_signal_mutation()` (`:4019-4034`, calls `self._repo.update_signal_payload(signal)`) so, per
its own docstring (`:4022-4025`), "the TARGET_HIT / STOP_HIT lifecycle survives a container restart."
`check_signal_levels()` is called from the hot trade-print feed loop at `main.py:6477`, throttled to
once per exchange-timestamp second (`:6475-6482`, `last_signal_level_second`).

**What sets `payload.status` to INVALIDATED/ACTIVE.** `INVALIDATED` is set only by the STOP_HIT branch
above (`orchestrator.py:3967`). `ACTIVE` is the status a signal is saved with at emission (not shown
in this citation set; SS7 confirms EP emissions never carry a `status` key at all, so an EP row is
never eligible for this ACTIVE/INVALIDATED lifecycle).

**Price feed watched.** The tracker watches live trade prints: `check_signal_levels(instrument,
last_price, exchange_timestamp)` is invoked from the trade-event branch of the hot feed loop
(`main.py:6477-6481`, called with `event.price` and `event.exchange_timestamp` from a trade tape
event, immediately after `heatmap.on_trade(event)` at `:6471`).

**Process restart/recreate and `_active_signals`.** `_active_signals` is in-memory
(`orchestrator.py:503`, referenced in `rehydrate_active_signals()` docstring `:4132`: "in-memory and
every deploy restarts the container, so without this the TARGET_HIT / STOP_HIT lifecycle resets each
time"). On boot, `main.py:3392` calls `rehydrated_signals = await
orchestrator.rehydrate_active_signals()`, preceded by the comment at `:3389-3391`: "Deploys always
restart containers and `_active_signals` is in-memory, so re-seed the TARGET_HIT / STOP_HIT lifecycle
from recent ACTIVE rows on boot (best-effort — returns 0 on any load failure)."
`rehydrate_active_signals()` (`orchestrator.py:4129-4170`) loads persisted `ACTIVE` payloads from the
last 24 hours (`load_active_signals(max_age_hours=24)`, `:4146`), re-keys them into
`_active_signals` by the payload's human-readable `id` string (not the autoincrement row id,
docstring `:4135-4136`), skipping any payload lacking a usable string id (`:4154-4160`), and restores
the directional-dedup cooldown anchor via `_rehydrate_directional_cooldown()` (`:4167`). Because every
STOP_HIT/TARGET_HIT mutation is persisted before this rehydration would ever run again
(`_persist_signal_mutation`, SS8 above), a signal already stopped out or fully targeted before a
restart rehydrates with its true terminal state rather than reverting to ACTIVE.

## 9. Persisted decision shape

**`payload.emission_decision`.** Set at `orchestrator.py:1571` (per prior grep in this task; the
choke-point block spans `:1514-1671`) via `signal["emission_decision"] = emission_decision.to_json()`.
`EmissionDecision.to_json()` (`emission.py:139-160`) always includes `emit`, `final_tier`, `net`,
`gates` (dict), `components` (dict), `primary_reason`, `mode` (`:140-148`) — the module comment at
`:150-151` calls this the "byte-identical 7-key payload" for legacy/no-construction signals. When
`self.construction is not None` (shadow/enforce active), four more keys are added: `construction`,
`counterfactual_net`, `counterfactual_tier`, `construction_would_block`, `construction_primary_reason`
(`:152-157`). When `self.inputs is not None`, an `inputs` key is added (`:158-159`).

**The `inputs` snapshot (D504, 2026-09-04).** `EmissionDecision.inputs` defaults to `None`
(`emission.py:137`, comment: "None on any caller that does not snapshot, which keeps the legacy
payload byte-identical"). `decide_emission()` itself **never sets `inputs=`** — its `return
EmissionDecision(...)` block (`:543-555`) has no `inputs` argument. The snapshot is attached only by
the caller, `orchestrator.py`, via `replace(decision, mode=..., inputs=snapshot_inputs(inputs))`
around line 1986-1990 (per this task's prior reading; not re-quoted verbatim in this pass).
`snapshot_inputs()` (`emission.py:75-77`) returns a dict of exactly the `_SNAPSHOT_FIELDS`
(`:59-72`): `panel_aligned`, `panel_opposed`, `brief_bias`, `brief_conviction`,
`brief_dimensions_aligned`, `brief_malformed`, `alt_biases`, `bias_status`, `flipped_to_bias`,
`veto_reason`, `aligned_onset_direction`, `construction_mode`. The comment at `:56-58` explains the
field selection: "Entry, stop, targets and the declared confidence are already on the signal row and
the construction object is already on the decision, so neither is copied."

**`signal_attempts.decision_json`.** Populated from `json.dumps(emission_decision.to_json())`
(`orchestrator.py:1795-1799` region, passed as the `decision_json` argument to `_record_attempt` /
`record_attempt`), so it carries the identical structure described above — the 7 base keys, plus
construction telemetry when active, plus `inputs` when the caller snapshotted it. Per SS2 of the
governing task file, 12 of 219 `staging_mech_directives` rows in this week's window carry
`inputs_json`, dated after the 2026-09-04 17:48Z deploy.
