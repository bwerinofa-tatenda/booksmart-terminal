# SIGNAL LAB — research sprint

**Opened 2026-07-29** on operator instruction, to hold the signal-quality work that has been
accumulating as side-findings of unrelated tasks. `work-inventory.md` remains the single source of
truth for *planned build work*; this document holds **research** — the questions that must be
answered before anyone can say what to build.

The distinction matters because most of what follows is not a defect. It is the system behaving as
configured, in ways nobody chose deliberately, on the path that produces the signals a trader acts
on. A bug register cannot hold that. Each work package below states the **decision a trader makes**
that the finding bears on; anything that cannot be tied to one does not belong here.

**Reading rules.** Every claim is marked `MEASURED` (observed live, with the command), `READ`
(established from source, file:line) or `UNVERIFIED` (reasoned, not checked). Do not promote an
`UNVERIFIED` line by citing it elsewhere. Where a prior record contradicts a measurement here, the
measurement wins and the stale record is named so it can be corrected.

---

## Standing operational fact — established 2026-07-29, applies to every WP below

`MEASURED` **`./config:/app/config` is a bind mount** (`docker-compose.yml:38,72` and the NQ service).
Therefore:

* **Config and template changes go live on a container restart. They do NOT need a deploy.**
* **Code changes do.** The running image is `d48dd96`; HEAD is 27 commits ahead of it.

This single fact resolves an apparent contradiction that would otherwise have cost a re-rooting: the
regime ladder from `cfee48a` is live *right now* despite `cfee48a` being one of the 27 undeployed
commits. Anyone reasoning about "what is running" must split the question in two.

---

## WP1 — The LLM substrate is running on one leg, and nobody would know

**Trader decision it bears on:** whether to trust the bias the specialist panel prints, and whether
an absent signal means "no setup" or "the model never answered".

`MEASURED` 2026-07-29, 14h of container logs across all three products.

| finding | evidence |
|---|---|
| DeepSeek returns HTTP 402 continuously, and has for at least 14h | 941 / 932 / 918 `Insufficient Balance` lines on GC / ES / NQ; **zero** successful DeepSeek completions |
| 100% of LLM output is fallback output | GC: 150 successes, 150 tagged `generated via fallback`. Nothing succeeds on a primary. |
| The **specialist panel** has exactly **one** reachable leg out of six | `load_ai_config()` inside the running GC container returns `specialist: primary=deepseek-v4-flash, fallbacks=[nvidia/nemotron-3-super-120b-a12b:free@openrouter]` — **one** configured fallback. The chain the orchestrator actually walks is `[deepseek/v4-flash ×3, openrouter/nemotron-3-super:free, deepseek/v4-pro, deepseek/chat]`: positions 5–6 come from `PROVIDER_ALT_MODELS["deepseek"]` (`orchestrator.py:449`) and share the dead account. |
| That one leg is measurably failing | 17 / 15 / 17 specialist DEFERs in 14h. 15 of GC's had a measured failure on the free leg — `ResourceExhausted: Worker local total request limit reached (82/32)`, and `[Errno -5] No address associated with hostname` which took out four specialists in the same second. |
| The panel is the **sole** production bias source | `config.py:266-269`, verbatim: the sole bias source for both macro and micro. |
| It is the **thinnest** chain of any role | Same probe, all four roles: **specialist 1** working leg, brief 2, veto 2, micro 3. `.env.example:216` ships **two** for the specialist — production is worse than the shipped example on the role that hurts most. |
| Signal generation burns 5 of 8 attempts on certain failures | 10 / 10 / 9 `Signal generation failed` in 14h. One GC failure: `SlotBudgetExhausted('abandoned after 6/8 attempts: slot LLM budget exhausted (15.0s left of the slot, floor 15s)')` — the dead primaries ate the budget S09 reserved for the working legs. |

**The role-chain probe**, since three separate sessions have now reconstructed this from logs and one
of them got it wrong. It resolves the *running* config, prints model slugs only, and touches no key:

```powershell
docker exec booksmart-booksmart-1 python -c "from booksmart.config import load_ai_config as f; c=f(); [print(f'{r:10s} primary={p:22s} fallbacks={q}') for r,p,q in [('specialist',c.specialist_model,c.specialist_fallback_models),('brief',c.brief_model,c.brief_fallback_models),('veto',c.veto_model,c.veto_fallback_models),('micro',c.micro_model,c.micro_fallback_models)]]"
```

Result 2026-07-29 (GC):

```
specialist primary=deepseek-v4-flash      fallbacks=nemotron-3-super:free@openrouter
brief      primary=deepseek-v4-pro        fallbacks=nemotron-3-ultra:free@openrouter, nemotron-3-super:free@openrouter
veto       primary=qwen3.7-plus           fallbacks=qwen3.7-plus@alibaba, nemotron-3-super:free@openrouter
micro      primary=deepseek-v4-pro        fallbacks=qwen3.7-plus@alibaba, nemotron-3-ultra:free@openrouter, nemotron-3-super:free@openrouter
```

### WP1-a — The misattribution trap (read this before diagnosing anything LLM-shaped)

`READ` `orchestrator.py:765-776` appends configured fallbacks **before** the legacy
`PROVIDER_ALT_MODELS` DeepSeek alternates. A chain that actually died on the **OpenRouter** leg
therefore still logs `Last error: RuntimeError('deepseek API request failed (402)')`.

Every one of the 15 measured GC DEFER lines misattributes its own cause. Any future analysis that
counts `402` in logs and concludes "DeepSeek is the problem" will be counting this artifact. The
real cause in those 15 cases was OpenRouter rate-limiting.

### WP1-b — Spend is structurally unobservable

`READ` `OpenRouterProvider` requests `payload["usage"] = {"include": True}` (`providers.py:496`) and
then reads only token counts, discarding the returned cost. `AIResponse` (`providers.py:161-172`)
has **no cost field**. So "the briefs are free" is inferred from the `:free` substring in a model
slug, never measured — and in the same window the system served 49 signal generations on **paid**
`alibaba/qwen3.7-plus`.

**Open question:** what does a day actually cost? No command in the system can currently answer it.
That is itself the finding.

### WP1-c — Latent exposure if the env overrides were lost

`READ` The committed defaults are materially worse than what is running. `brief_fallback_models = ""`
(`config.py:224`) and `veto_fallback_models = ""` (`config.py:232`) are **empty**; `CROSS_PROVIDER_FALLBACK`
(`orchestrator.py:454-456`) has no `"deepseek"` key at all. On defaults alone the brief chain would
exhaust (dark) and the veto would fail closed. Everything holding this up is env.

### WP1 — corrected records

`MEASURED` **The veto does not touch DeepSeek.** Primary and first fallback are both
`qwen3.7-plus` (the fallback provider-pinned to Alibaba), free nemotron behind them;
`VETO_UNAVAILABLE` occurred **0 times** in 14h across all three products, and ES's `Veto pass` lines
name `alibaba/qwen3.7-plus`.

Two records now read as stale — **work-inventory D44** and the `veto-fails-closed-2026-07-26` memory,
both of which record `AI_VETO_MODEL=deepseek-v4-flash`. Neither was wrong when written: D44's fix
*prepended* qwen to the **fallback** list and deliberately left the primary alone. The **primary has
since been changed too**, to `qwen3.7-plus`. I did not make that change and cannot date it; the
measurement only establishes where it stands now. The practical consequence is what matters: the veto
is the one role with **no DeepSeek leg at all**, so it is the one role a top-up would not improve —
and the records currently imply the opposite.

`MEASURED` **D10 is already satisfied — close it.** It asked for `qwen3.7-plus@alibaba` as **micro's
FIRST fallback with nemotron behind it**; the running config is exactly that. Note this is a
*different* role from the veto correction above, and conflating the two is easy — the same model slug
appears in three of the four chains for three different reasons. D10 is about micro because micro
writes the signal text.

---

## WP2 — NQ never emits signals

**Trader decision:** whether NQ silence is information about the market or information about the
system. Today it is not possible to tell, which makes NQ unusable as a decision input.

`MEASURED` **Update 2026-07-30: the premise has a dent.** NQ emitted its **first two** signals on
07-29 NY (attempt rows 8116/8119, both SHORT, both LLM-vetoed-and-emitted). They postdate the query
that measured "NQ = 0 EMITTED" by hours, and both resolved as wins on every placement cell in the
WP6 grid. Two emissions do not close WP2 — but any investigation now starts from "almost never",
not "never", and those two rows are the discriminating specimens: `decision_json` is populated on
both.

**Status: NOT INVESTIGATED — deliberately.** Operator observation 2026-07-29, deferred by explicit
instruction to be done properly alongside other missed opportunities the operator has been
collecting. **Do not start this in isolation.**

Recorded now only so the starting context is not lost. Candidate directions, none checked:

* ES and NQ run `mode=observe`, GC runs `mode=live` (`MEASURED`, WP4). Establish first whether NQ
  *generates* signals and drops them, or never generates. These are different problems and the
  logs distinguish them.
* NQ carries the NATS consumer overflow (`#68` fix 2, held) and its own warm-up gating. A
  warm-up-gated specialist produces no signal to emit — that would be an upstream cause, not a
  signal-path one.
* ES emits (3 `Veto pass` lines in 14h, all `alibaba/qwen3.7-plus`) while NQ shows none. Whatever
  separates ES from NQ is the discriminator, and it is *within* the observe cohort — so `mode`
  alone cannot be the explanation.

---

## WP3 — Regime ladder: the short end, by design, will not discriminate

**Trader decision:** whether a 5m BALANCED/QUIET reading is a statement about the market or the
ladder's floor. If the bottom bucket holds ~97% of observations, the reading carries almost no
information and should not be weighted as if it did.

`MEASURED` 2026-07-29, recomputed from `minute_bars` over 120 days (GC 91,919 / ES 65,665 /
NQ 63,978 bars), replicating the provider semantics exactly.

**The operator's instinct was right, and the fix has already shipped.** Under the ladder live until
2026-07-28T18:56Z, the 5m rung read BALANCED **96.1–96.9%** and QUIET **97.2–97.9%** of the time —
roughly one look in thirty showed anything else. `cfee48a` (#129) re-seeded onto a tapered anchor
schedule and **narrowed** the bottom buckets by ~12pp at 5m on both axes across all three products.
It went live on the container restart at 18:56Z (see the bind-mount note above).

The new ladder was verified live, not assumed: post-restart transitions bracket the **new**
thresholds and exclude the old ones on all 10 monitored rung/axis pairs — e.g. `GC PRICE 15m`
brackets `6.40 … 8.20` around the new `7.5` and excludes the old `10.0`, while every pre-restart
minimum-to-leave sits exactly on the old value.

**The residual research question, which is a design ruling and not a bug.** Even post-fix, 5m remains
BALANCED ~84% and QUIET ~86–88% — five looks in six. That is deliberate: #129 anchors drift/elevated
at p85@5m tapering to p63@24h, and a flat percentile was **measured and rejected** (it tripled
published transitions for no gain in label persistence and made the cross-horizon read tautological).

So the open question is not "are the thresholds wrong" but: **should the short-end anchor of the
taper alone move (p85@5m → ~p70), putting 5m near 70% BALANCED while preserving the monotone taper
that makes "15m drifting while 8h trends" meaningful?** That trades short-end sensitivity against
false transitions. It needs a ruling and a measurement of the resulting transition rate, not a
config edit.

Ruled out with checks, so nobody re-derives them: units/scale mismatch (seeding and live computation
use the identical definition; independent recomputation reproduces the calibrator's own frequencies
to <0.5pp); different window or aggregation; stale seeds (re-seeded from 120d ending 2026-07-28); a
genuinely quiet sample; and a bottom-bucket default — the classifiers return `None`, never
BALANCED/QUIET, on missing input (`price_regime.py:71-75`, `vol_regime.py:61-65`), nulls pass
through uncoerced (`serializers.py:798-800`), and `window_fill_pct` is observability-only, never a
gate (`regime_transitions.py:31`).

**Also found:** `scripts/{gc,es,nq}_regime_cdf.json` are **stale pre-#129 artifacts** recording the
OLD rungs. They read like current calibration and are not. Either regenerate or delete them.

**Also found:** regime labels are **not logged at all** — 0 hits for `BALANCED`/`QUIET`/`price_regime`
across 24h of all three containers. The only observable is the `regime_transitions` table, which
covers just the three detector-monitored rungs (15m/30m/1h). The other six rungs of the ladder are
unobservable after the fact. Any future study of ladder behaviour needs this fixed first.

---

## WP4 — ES/NQ deliver nothing to Telegram, and the switch is all-or-nothing

**Trader decision:** whether the shadow products can be watched at all without opening the terminal.

`MEASURED` 2026-07-29. Full root cause and the three options are on task **#137**; summarised here
because it constrains WP2.

ES and NQ **generate** their briefs successfully and then drop them at the send choke point:
`bot.py:316-317` is `if self.mode == "observe": return False`, the first statement in
`_send_to_topic`. GC is `mode=live`, ES and NQ are `mode=observe` (each container's own startup log,
`main.py:1660`). ES logs **zero** Telegram errors — nothing is attempted over the network.

`READ` The constraint: **`instance.mode` has exactly one consumer in all of `src/`** — `main.py:2814`,
into the bot. It gates nothing else. Emission is gated separately by `features.emission_decision`
(`main.py:2598-2599`). So flipping ES/NQ to `live` switches on **all** their outbound Telegram —
briefs *and* shadow signals — while changing no decision logic. "Briefs but not signals" is not
expressible in config today; it needs per-category suppression, and the thread-id whitelist at
`bot.py:318-320` is the natural seam since a `None` category is already dropped independently of mode.

---

## WP5 — Operator's missed-opportunity set: the binding constraint is proposal volume, not selection

**Trader decision it bears on:** whether an absent signal at a setup the operator can see on the
chart means *the system looked and declined* or *nothing in the system was ever able to speak*.
Until that is settled a silent terminal cannot be read in either direction — and the answer decides
where the next unit of effort goes, because the two readings point at opposite fixes.

The reason for holding the marks together rather than diagnosing one at a time still stands, and is
now demonstrated rather than asserted: a single missed setup has too many candidate causes (warm-up
gate, LLM chain exhaustion, veto downgrade, emission mode, threshold floor — every one live in this
document). The *set*, replayed against the same window's stored context, discriminates between them
in a way one instance never can.

**Method.** `MEASURED` 2026-07-29. 50 operator marks on TradingView screenshots (GC 17 / ES 15 /
NQ 18, chart timezone UTC+2) over 2026-07-20 → 2026-07-29. Two offline replays were built and run
against the **real stored live context** — `signal_attempts.context_payload`, gzip'd JSON, 100%
coverage over the window — each executed **inside its own product's container**, so the locked
construction params resolve to that product rather than to GC defaults. The harness is the
**machine-local replay harness** (`replay_marks.py` / `drive.py` / `window.py` / `expect.py`); it is
deliberately not in the repo, so everything it produced that matters is transcribed below.

### WP5-a — Replay 1: the mechanical proposer offered nothing, in every slot, on every product

2,688 slots (GC 797 / ES 939 / NQ 952) driven through production's own modules —
`build_construction_menu` → `assess_construction` → `decide_emission`, no LLM in the loop, every
offered `MachineRecipeCandidate` turned into a proposal entered at the live reference.

**Result: 0 candidates in all 2,688 slots, all three products. 0 of 50 marks.**

Cause chain, every link measured or read:

| # | link | evidence |
|---|---|---|
| 1 | The menu has **two** inputs, and both are dry | `READ` `_collect_candidates` (`construction.py:557`, called from `_build_construction_menu:1281`) reads **`level_reaction`** (→ `last_confirmation`, `tracked[*].last_scenario`) and **`absorption_at_levels`** (`:637-686`, which builds `RECIPE_ABSORPTION_HELD/BROKEN` with `tier=None`, i.e. tier-free). Nothing else can create a candidate — void peaks, COB blocks, the 11–27-entry magnet catalogue and the 14–24 stop-hunt keys are all present and serve **only** as furniture for stops and targets. **The absorption source was missed in this document's first draft** (which claimed one input) and was found by the council review; it is measured in link 1a. |
| 1a | The absorption input dies at its **first** gate | `MEASURED` 2026-07-30 (`absorb.py`, gate-by-gate over every stored slot). `level_outcome` is **`UNKNOWN` on 100% of rows** (35 GC / 5 ES / 9 NQ) — never `HELD` or `BROKEN` — so `construction.py:641` rejects every row before persistence, baseline-age or freshness is consulted. It also could not have been a volume lever even if resolved: absorption rows appear in only **34 of 861** GC slots, **4 of 1002** ES, **9 of 1015** NQ. Both candidate sources are therefore accounted for, not just one. |
| 2 | That input is empty | `MEASURED` `last_scenario` is null on **18,073 of 18,081** tracked rows (GC 10,673 / NQ 4,880 / ES 2,520). Every row reads `state=TRACKING`, `confidence=0.0`, `test_count=0`, evidence fields all zero. On NQ the tracked levels sit **322–397 ticks** from price — it tracks levels the tape never visits. |
| 3 | Confirmations do occur, and are all the wrong tier | `MEASURED` 141 confirmations in ten days (NQ 74, GC 49, ES 18). **Every single one carries `tier="B"`.** `_reaction_recipe` (`construction.py:520`) requires `tier == "A"` for S1 (conf ≥ 0.80), S2 (conf ≥ 0.75 plus `evidence.path` ∈ {`eaten`,`pulled`}) and S3 (conf ≥ 0.85). 100% are rejected **before** the freshness or direction checks are reached. |
| 4 | The tier-free recipe on the `level_reaction` path never qualifies | `MEASURED` `RECIPE_VP_EDGE` — needs a `VALUE_REJECT_CONFIRMED` scenario, a `vah`/`val` source tag and conf ≥ 0.60 (`construction.py:549-553`) — fired **zero** times in the window. It is not the *only* tier-free recipe (the two absorption recipes also pass `tier=None`); it is the only tier-free recipe reachable from the input that carries volume. |
| 5 | The tier field is unpopulated on the key-level surface | `MEASURED` `heatmap_key_levels` rows carry `tier=None` throughout (NQ 17,128 / ES 9,407 / GC 19,259 rows). |
| 6 | Tier A *does* exist — never where it is needed | `MEASURED` among tracked rows: NQ 311 of 4,889, GC 2,813 of 10,722, **ES 0 of 2,523**. It simply never coincides with a confirmation. ES never produces a tier-A level at all. |

`MEASURED` **Control — production, not the replay.** `booksmart-booksmart-es-1` logged
`construction.divergence … cf_reason=H5_NO_RECIPE` **twice** — the only two occasions an ES signal
reached emission with construction in shadow. Production sees the same empty menu the replay
reproduces, so this is not a harness artifact.

`MEASURED` **Counterfactual — the tier gate is not the fix.** Neutralising it (force `tier="A"`,
leave the confidence and `path` bars intact) yields **NQ 1 candidate, GC 1, ES 0** across all 2,688
slots — and both were blocked anyway (`H2_STOP_BREACHED`, `H4_GEOMETRY`). Marks covered: still
**0/50**. The remaining rejections are **freshness**: `event_freshness_s = 660s`
(`construction.py:158`) against a ~10-minute slot cadence, with `last_confirmation` sticky across
slots so it ages out. Anyone tempted to "just relax the tier gate" should read this row first.

**Consequence, stated plainly:** `archetype_construction=shadow` has been diffing the LLM against an
**always-empty** menu since relaunch. The shadow comparison is vacuous and gates H5–H11 have never
had anything to bite on. Confidence drawn from "shadow has run clean" is confidence in nothing.

### WP5-b — Replay 2: 0 caught, against 0.92 expected from emitting at random

Question: *was a correct-side trade available at any still-capturable moment?* For each mark the
move is the larger of the up/down excursion over a **4h** horizon; `t_ext` is the time of that
extreme; `full = |extreme − price(mark)|`. A proposal at slot time `t` counts as a catch iff
`mark ≤ t ≤ t_ext` **and** `|extreme − price(t)| ≥ 0.5 × full` — it may be late, but at least half
the move must still lie ahead.

`MEASURED` The capture windows this produces are generous, not tight: median **102m** (NQ) / **97m**
(ES) / **81m** (GC), being 13.4% / 11.7% / 9.6% of the clock.

| | NQ | ES | GC | total |
|---|---|---|---|---|
| **REAL live pipeline** | 0/18 | 0/15 | 0/17 | **0/50** |
| **MECH construction menu** | 0/18 | 0/15 | 0/17 | **0/50** |
| CEILING (oracle side, any slot) | 16/18 | 14/15 | 12/17 | 42/50 |
| signals actually emitted, 10 days | 0 | 11 | 6 | 17 |
| marks a **RANDOM** emitter of that count would catch | 0.00 | 0.63 | 0.29 | **0.92** |

**The interpretation that matters.** The pipeline caught 0. Scattering its own 17 emissions at
random times, ignoring every input, would have caught ~0.9. **This is a volume floor.** But state
the limit precisely, because the first draft overreached here (council review): at this volume,
**0 caught is statistically indistinguishable from random emission** — P(0 | mean 0.92) ≈ 0.40 —
so the measurement neither convicts nor acquits selection quality; it makes selection quality
*unmeasurable* at 17 emissions. The stronger sentence the draft carried ("cannot intersect 50
moves regardless of how good each one is") is false: the CEILING shows slots existed inside 42
marks' capture windows, so a perfect selector spending the same 17 emissions on chosen slots could
have caught up to ~17. Volume is the binding constraint on *evidence*, not a proof that selection
is fine. NQ's 0 is structural: it emitted nothing at all in the window, so no selection logic of
any quality could have changed its row.

The ceiling of 42/50 says the remaining **8 marks have no replayable stored slot anywhere inside
their capture window** (GC worst, 5 of 17) — that is the precise claim, because the harness reads
`signal_attempts.context_payload` and can only see slots that were *recorded*. `UNVERIFIED` The
draft attributed the gap to slot-loop downtime; downtime (WP5-e) is the leading explanation but it
is not the only one that produces a missing payload, and no check was run to separate "the loop was
down" from "the loop ran but the row was not stored or not replayable". Either way those 8 are
unreachable **in replay**; whether they were unreachable *in production* is the part that is
unestablished.

**What this settles for WP2, and what it does not.** It settles that NQ's silence in this window is
not the specialist declining a proposal on merit: the mechanical path had nothing to propose either,
in all 952 NQ slots. It does **not** settle WP2's actual discriminator — generate-and-drop versus
never-generate — and the per-product split of the WP5-e status counts is **not measured**. The
record that would settle it is the one that is empty (`decision_json`, WP5-e).

### WP5-c — Replay 2, trigger search: a negative result, and it is a real one

This is the "is there logic we can add" arm. Six deliberately **lazy** triggers were built using only
ctx surfaces that are populated at ~every mark — `heatmap_regime`, `heatmap_dynamics.active_pulling`,
`volume_profile` value area, and 5m/10m delta. Thresholds were **self-calibrated to each product's
own p75** rather than hand-picked, so nothing here is fitted to the marks. Each trigger was scored
against a **fire-rate-matched null**: identical firing times, sides shuffled, averaged over 20 draws.
`edge` = share of firings where forward favourable excursion exceeded adverse excursion over 4h.

`MEASURED` **NQ** (`imb_p75=0.155`, `dr_p75=15.9`; ceiling 16):

| trigger | caught | null | fires | fire rate | edge |
|---|---|---|---|---|---|
| T1_regime_pressure | 7/18 | 6.5 | 107 | 11.2% | 53.3% |
| T2_pull_at_key | 14/18 | 13.2 | 571 | 59.8% | 50.3% |
| T3_value_fade | 7/18 | 7.4 | 408 | 42.7% | 51.7% |
| T3_value_break | 6/18 | 7.4 | 408 | 42.7% | 48.3% |
| T4_delta_thrust | 8/18 | 9.1 | 187 | 19.6% | 43.9% |
| T5_T1andT4 | 5/18 | 3.5 | 24 | 2.5% | 58.3% |

`MEASURED` **ES** (`imb_p75=0.138`, `dr_p75=33.9`; ceiling 14):

| trigger | caught | null | fires | fire rate | edge |
|---|---|---|---|---|---|
| T1_regime_pressure | 5/15 | 3.2 | 96 | 10.2% | 54.2% |
| T2_pull_at_key | 0/15 | 0.8 | 56 | 5.9% | 57.1% |
| T3_value_fade | 8/15 | 9.8 | 451 | 47.9% | 53.9% |
| T3_value_break | 7/15 | 9.8 | 451 | 47.9% | 45.7% |
| T4_delta_thrust | 8/15 | 5.8 | 145 | 15.4% | 45.5% |
| T5_T1andT4 | 2/15 | 1.1 | 19 | 2.0% | 47.4% |

`MEASURED` **GC** (`imb_p75=0.253`, `dr_p75=6.3`; ceiling 12):

| trigger | caught | null | fires | fire rate | edge |
|---|---|---|---|---|---|
| T1_regime_pressure | 3/17 | 3.4 | 108 | 13.5% | 50.9% |
| T2_pull_at_key | 11/17 | 11.3 | 691 | 86.4% | 45.9% |
| T3_value_fade | 6/17 | 8.0 | 294 | 36.8% | 57.5% |
| T3_value_break | 7/17 | 8.0 | 294 | 36.8% | 42.5% |
| T4_delta_thrust | 6/17 | 5.8 | 143 | 17.9% | 46.9% |
| T5_T1andT4 | 1/17 | 1.4 | 21 | 2.6% | 38.1% |

**Verdict: no trigger beat its own fire-rate-matched null on more than one product.** T2_pull_at_key
looks best on the raw catch count — 14/18 on NQ — but its null is 13.2, it fires in 60–86% of all
slots, and on GC (11 against a null of 11.3) it is *below* chance. **Coverage was bought entirely
with fire rate.** That is the negative result, and it should be recorded as a result — stated at the
strength the null supports: **none of the cheap, obvious triggers demonstrated robust
outperformance**, which is weaker than "they do not work". Two limits force the hedge. (i) The null
draws each slot's side afresh with `rng.choice` rather than shuffling the trigger's own side
sequence, so it randomises the *side-count* as well as the placement — a side-count-preserving
shuffle is the tighter control and was not run. (ii) Only the null's **mean over 20 draws** is
reported, with no dispersion, so a gap of 0.3 marks against a null of 11.3 has no error bar attached
and is not distinguishable from draw noise. Re-proposing one of these triggers later without a null
is still a regression; claiming they are dead is more than the measurement bought.

### WP5-d — Two results that survive the null, because the null does not apply to them

Both are **paired comparisons**: identical firing times, opposite sides. Fire rate cancels out
exactly, so the "bought with fire rate" objection cannot be raised against either.

1. `MEASURED` **Fading the value-area excursion beats going with it, on all three products.**
   NQ 51.7 vs 48.3 (**+3.4**), ES 53.9 vs 45.7 (**+8.2**), GC 57.5 vs 42.5 (**+15.0**).
2. `MEASURED` **10m delta thrust is negatively predictive on all three** (43.9 / 45.5 / 46.9).
   Chasing it puts you on the wrong side consistently — the *opposite* of the intuitive momentum
   rule, and worth knowing before anyone builds one.

**Caveat that travels with both.** `edge` is *forward favourable excursion > adverse excursion over
4h*. It is parameter-free, which is why it is trustworthy as a sign test, and weak, because it
ignores magnitude and stop placement. **~53% is not by itself a tradeable edge.** Result 1 is the
input to the design spec below; it is not a licence to trade the raw condition.

**Design spec:** result 1 is specced in **`docs/value-area-trigger-spec.md`** — kept out of this
document because that is build design, and this document holds research. Its central problem is
stated there and repeated here so it is not lost: the raw fade condition fires in **36.8–47.9%** of
slots, which is far too often for coverage to mean anything.

### WP5-e — Supporting facts from the earlier WP5 pass

`MEASURED` Same window, counted independently of the two replays (the per-product split of these
status counts is **not measured**, and the totals do not reconcile slot-for-slot with the 2,688
replayed slots):

* **1,880 `NO_SIGNAL` / 774 `PIPELINE_ERROR` / 17 `EMITTED` / 5 `GATED`** — 2,676 rows total. So
  `NO_SIGNAL` is **70.3% of all slots**, or **98.8% of the 1,902 that reached an outcome at all**.
  An earlier draft quoted "~97%", which is neither figure. The distinction matters because the
  774 `PIPELINE_ERROR` rows are *failures, not declines* (WP1), so the denominator you choose is
  the difference between "the model usually says no" and "the model usually never answers".
* `UNVERIFIED` **Attributing the 1,880 to the LLM's judgement is an assumption, not a
  measurement.** `decision_json` is empty on every one of them (next bullet), so nothing
  distinguishes a model that considered the slot and declined from one that was never reached, or
  from a pre-LLM gate returning early. Every use of "the LLM declined" in this document inherits
  that caveat.
* **`decision_json` is empty on all 1,880 `NO_SIGNAL` rows** — there is no record anywhere of why it
  declined. This is the single most expensive gap in the set: it is what makes WP2 undecidable and
  what makes "the model declined" indistinguishable from "the model never answered" (WP1).
* Fusion panel cadence **median 59.9 min** against a **10-minute** slot loop.
* Specialist degradation: **svi 71.7%, options 50.3%, liquidity 38.4%**.
* Slot loop **down 73–97h per product** — which is where the 8 unreachable marks in WP5-b come from.

### WP5 — what it lands on

**The binding constraint is how often anything can propose at all, not how well proposals are
discriminated.** Three independent, separately measured volume floors:

| | floor | measured at |
|---|---|---|
| (a) | `NO_SIGNAL` on **98.8% of slots that reached an outcome** (70.3% of all rows), with no recorded reason — and `UNVERIFIED` whether that is the LLM declining or never answering | WP5-e |
| (b) | the mechanical path can propose **nothing whatsoever** | WP5-a |
| (c) | the slot loop was down for **8 of the 50** marks | WP5-b / WP5-e |

Only **(b)** is fixable without depending on the LLM's willingness to speak. That makes it the first
lever, and it is the one the design spec addresses. (a) is downstream of WP1 and of the empty
`decision_json`; (c) is an uptime problem and does not belong in a signal-quality fix.

---

## WP6 — The signals that did emit: placement destroyed them

**Trader decision it bears on:** whether to act on an emitted signal's stop and target as shipped.
Today the answer is no — the numbers attached to the direction are noise, so a trader following the
stop as printed inherits a loss mechanism that is independent of whether the direction was any
good. (Direction quality itself is **unmeasured** at this volume; see the table row.)

`MEASURED` 2026-07-30. Anatomy of the **16 analysable emissions** since 07-20 (ES 10, GC 6), of
which 15 resolved and **1 is still open**; the 17th emission is excluded because `anat.py` drops
rows whose payload lacks entry/stop/targets, not because it is open. Each resolved bar-by-bar over
a 4h horizon, distances normalised by ATR = mean 1-minute high−low over the prior 4h.

| pathology | measured |
|---|---|
| No placement unit exists | Stop distances span **0.2 → 12 ATR**; t1 distances span **0.1 → 29 ATR**. ES shipped stops of **0.50 / 0.75 / 0.75 pts** (0.2–0.4 ATR) — inside a single minute's average range. |
| Premature invalidation | **11 of 16 stopped** (4 reached t1, 1 still open). **5 of the 11 flip to TARGET on a 2× stop alone**, and a 6th stops being a loss: the book goes **4-11-1 → 9-5-2**. ES 07-20: MFE **44.5 pts** on the correct side, killed by a 10.25-pt stop. |
| Targets mis-scaled in **both** directions | **4 of 16** captured ≤20% of the available MFE (**2%**, 4%, 15%, 20% — t1 = 2.00 pts against 44.5 available). But **5 of 16** had t1 **beyond** the entire 4h MFE, i.e. unreachable. ES is the too-close failure (MFE exceeded t1 distance in **10 of 10**); GC is the too-far failure (**only 2 of 6**). One rule will not fix both — this is the strongest single argument for a vol unit rather than a tuned constant. |
| Entries late | 6 of 10 ES entries behind live at emission, two badly (**+8.25 / +10.75 pts** already gone; both stopped). 4 were limit-style beyond live — one **20.75 pts** away, whose "win" assumes a fill that may never have happened. |
| Direction quality is **unmeasured**, not established | Direction-right (MFE > MAE) is 60% pooled on vetoed and 67% on clean (WP7-b) — but that is 16/26, **p ≈ 0.16 against a coin**. It is *consistent with* a direction edge and does not demonstrate one. (The draft asserted "direction carried information"; corrected in council review. Comparing a direction metric to a placement win rate cannot rescue the claim — they are different quantities.) What WP6 does establish is the negative: **placement was destructive given whatever directions were emitted**, which is what the re-placement flip below measures and does not depend on direction quality at all. |

**Note on one metric's limits, since it would otherwise mislead.** The harness reports
`capture = min(1, t1_distance / MFE)`, which saturates at 100% both when a target captured all of the
move *and* when the target was never reachable. The two tails above are reported separately for that
reason; a median of the saturated metric is meaningless and is deliberately not quoted.

**The doctrine mandates the failure mode.** `READ` `skills/*/trader_expert.md:177` requires a
*"tight"* trigger-invalidation stop — and the cap is **per product, not shared**, which an earlier
draft of this section got wrong in both directions (it quoted a single "≤5-tick" rule and "1.25 pts
on ES", and omitted NQ entirely):

| product | cap at `:177` | in points | mean ATR(1m) | cap ÷ ATR | noise ÷ cap |
|---|---|---|---|---|---|
| ES | ≤2 ticks | **0.50** | 2.28 | 0.22× | **4.6×** |
| GC | ≤5 ticks | 0.50 | 1.64 | 0.30× | 3.3× |
| NQ | ≤12 ticks | 3.00 | 15.34 | 0.20× | 5.1× |

ES is the *tightest* of the three, not the median case, and its true cap is 0.50 pts — well under
the 1.25 the draft claimed. The correction makes the finding stronger, not weaker: **every product's
cap sits at 0.20–0.30 × its own 1-minute ATR**, i.e. one minute of ordinary noise is 3.3–5.1× the
whole permitted stop, and the defect is uniform rather than an ES quirk. The tight-stop rule is
coherent for its native context (a human at the tape: entry at the trigger, noise smaller than the
stop, re-entry free) and every one of those three premises is measured false here (entries up to
11 pts late; noise 3.3–5.1× the cap; a 10-min slot loop cannot re-enter). One LLM veto even fired
because a stop was too **wide** ("20-30 ticks … violating the ≤5 ticks cap") — the checklist is
optimizing the thing that killed 11 of 16 trades. The repair that
keeps the rule's selection intent: still require a named invalidation structure, floor the distance
at k×ATR, and **skip the trade** if that kills R:R — never shrink the stop to make geometry pass.

### WP6-a — The placement grid: the first thing in either replay with a positive margin on all three products

`MEASURED` Stop = k×ATR / target = m×ATR over the raw value-area-fade firing set (n = 472 ES /
325 GC / 430 NQ), expectancy in R, against an **exact both-sides null** (same slots, both directions
averaged — fire rate cancels by construction, so the WP5-c objection cannot be raised):

| margin over null | ES | GC | NQ |
|---|---|---|---|
| k2 m4 | **+0.18** | **+0.16** | **+0.15** |
| k4 m4 | **+0.14** | **+0.17** | **+0.12** |
| k1 m8 | +0.22 | +0.30 | +0.34 |

The margin is positive in **every m ≥ 2 column on all three products**, and monotone in m along the
k ≤ 2 rows (flat within rounding at k=4, m≥4 — ES +0.14→+0.12, GC +0.17→+0.16, so the draft's
"monotone everywhere" was too strong). The seductive k1m8
corner is refused deliberately: its **null** is also strongly positive (+0.20 to +0.28; a
tight-stop/far-target lottery pays on random sides in a volatile tape), so the honest read prefers
**k∈{2,4}, m=4** (win rate 40–58%). Details and the placement consequences for the trigger spec are
in `docs/value-area-trigger-spec.md` §7.

`MEASURED` **The real 16 re-placed** (same times, sides and entries — only stop/target changed):
ES goes **4-6 shipped → 7-3 at k4m4 (+0.40R)** and 9-1 at k8m4; GC goes **0-for-5 → 4-2 (+0.33R)**
at k4m4. Placement alone flips the shipped book from losing to winning.

**Caveats — and one of them is load-bearing enough to restate the headline.** `MEASURED` margins
here carry **no dispersion**: the events are ~10 min apart against 4h/8h horizons (~24× window
overlap) and cluster into a few dozen distinct excursion episodes, so the *effective* n per product
is in the tens, not the hundreds, which puts a +0.18 margin at roughly 1σ. ES and NQ are
near-duplicate equity-index tapes, so "all three products" is closer to **two** independent sign
observations (p ≈ ¼ on sign alone). The honest reading of this table is therefore **a consistently
positive margin at ~1σ, not an established exceedance** — spec A1 imposes a null+1.5σ bar on the
future run that this run was never held to. Also: OPEN-exclusion flatters high-m cells (quantified
in WP6-b pass 2, and retired by MTM scoring); no costs are modelled; the conservative
ambiguous-bar=LOSS rule penalises small k, and the tight-stop columns survive it anyway. n=16 for
the re-placement, so the 5-flip result is suggestive, not proof; 2× was a probe, not a proposed
multiplier.

### WP6-b — The unit-timeframe sweep: which ATR is the right ruler?

**Trader decision it bears on:** the operator expects most trades to hold **30 minutes to hours**
and questioned whether a 1-minute vol unit fits that (2026-07-30). The unit timeframe was therefore
made a **searched axis**, not a convention: tf ∈ {1, 5, 10, 15, 30, 60}m, ATR(tf) = mean rolling
tf-bar high−low over the same 240-bar lookback (window width is the only thing that varies between
units), k ∈ {0.5…6} × m ∈ {1…8}, horizon extended to **8h**, identical event set for every unit
(n = 470 ES / 326 GC / 428 NQ). The pass-1 regression block reproduced WP6-a's 4h/1m numbers to
**±0.02 at the k1m8 corner** (GC +0.32 vs +0.30, NQ +0.32 vs +0.34 — the event sets differ by one
row and both are 2dp-rounded) and ±0.01 elsewhere. `MEASURED`, three passes, 2026-07-30.

**Pass 1 — the naive selector got gamed, and the failure is worth recording.** Each unit's best
cell chosen by first-half margin-over-null landed on the tight-stop corner of the 1m unit: stops of
0.5–1 × ATR(1m) (≈ 5 ticks ES / 8 ticks GC / 31 ticks NQ) with median time-to-resolution **≤ 1–4
minutes** — an ~90%-instant-loss lottery whose occasional 12–16R winner keeps margin-over-null
positive (GC H1 **+0.94**). Zero modelled costs flatter exactly these cells most. Margin-over-null
alone does not exclude the corner — §7.3's refusal rule needs a companion: **eligibility requires
the cell's median hold to clear the intended holding band** (and the stop to clear a cost floor).

**Pass 2 — margin and raw R diverge at coarse cells.** On the 14-cell holding-band shortlist,
split-half scoring showed every coarse-unit (≥15m) cell's edge concentrated in H2 (≈07-25→30):
H1 ≈ 0.00 to −0.30 on ES/NQ, H2 +0.4 to +0.8. Worse, raw resolved-only expectancy contradicts
margin at coarse cells — ES 15m k2m8 posts **+0.26 margin while losing −0.24R raw** — because 8h
truncation makes high-m nulls deeply negative (the OPEN-exclusion artifact of WP6-a's caveat,
now quantified). A cell can beat its null and still lose money.

**Pass 3 — mark-to-market, and pass 3b — the horizon guard that broke the verdict.** OPENs scored
at their 8h-end close instead of excluded; null treated identically. Pass 3 as first written had a
defect the council found: `mtm.py` scored every unresolved event at `seg[-1].close` **without
checking that 8h of bars existed after it**, so events inside 8h of the corpus end got a
partial-horizon close labelled as a full one — and every such event is in H2 by construction.
`mtm2.py` re-runs the shortlist with the guard (`complete = last_bar ≥ t + 8h`) and prints both.
`MEASURED` 2026-07-30.

The contamination is small in magnitude — **18/335 GC, 21/479 ES, 16/431 NQ truncated events
(3.7–5.4%), drift ≤ 0.05R on every cell** — and it does not overturn any full-sample number. But
the margins being screened on were smaller than the bug, so it **flipped three NQ H1 signs** and
with them the survivor set:

| STRICT NQ H1 | before guard | after guard |
|---|---|---|
| 5m k3m6 | +0.03 | **−0.02** |
| 5m k2m6 | +0.05 | −0.01 |
| 10m k2m4 | +0.02 | −0.04 |

**After the fix exactly one cell of 14 is raw-positive in both halves on all three products
(1m k3m6: GC +0.01/+0.28, ES +0.16/+0.58, NQ +0.07/+0.43) — and GC's H1 of +0.01 is
indistinguishable from zero.** Under the null (each of the 6 product×half signs a fair coin) a
180-cell search expects **180/2⁶ ≈ 2.81** cells to pass by chance. **One passed.** The screen
therefore selected *fewer* cells than chance predicts: it carries no evidence, and a criterion
whose winners reshuffle on ±0.03R was never a selector. **There is no cell to recommend from this
grid.** Both the "1m k3m6 is the only survivor" claim and its correction to "1m and 5m both
survive" were artifacts — the first of the missing horizon guard, the second of reading a knife-edge
sign test as a ranking.

**What the corrected grid does show is a period effect, not a placement result.** Across the
shortlist, **H2 is positive in 3/3 products for 13 of 14 cells, while H1 is positive in only 1/3
for every cell at 10m and coarser** (`mtm2_*.out`). The 14 cells are not 14 independent tests —
they are one H2 drift measurement divided by 14 different stop sizes, which is why they move
together and why "cells agreeing" is not corroboration. It also explains the survivor
mechanically: at coarse units H1 is systematically negative, so the only cell that *can* pass a
both-halves screen is the finest one. **1m did not win on merit; it won because it is the only
unit that resolves fast enough to average across both regimes.**

Consequences for the operator's question:

- **The optimal unit is not determined by this corpus.** H1 and H2 disagree systematically at every
  unit ≥5m. Until that split is explained (regime) or outlived (corpus length), no unit ranking
  from this data is trustworthy — including the 1m one this document previously endorsed.
- **The 30min–hours band is not ruled out.** It is *unmeasured*. Every in-band cell is positive
  full-sample on all three products (41/42 cells across the shortlist are, the sole exception being
  ES 15m k1m8 at −0.03) and negative-H1 at coarse units. Those two facts are consistent both with a
  real in-band edge masked by one weak period and with no edge at all; this corpus cannot separate
  them.
- **The regime-conditioned study is back to being the precondition**, not a follow-on, and now for
  the whole ≥5m range rather than ≥15m. The vol-regime classifier already exists; the binding
  constraint is corpus length, which grows daily.
- GC's 15m k1m8 (+0.56 STRICT, +0.39/+0.73, 76m hold) is still the largest cell measured anywhere
  and still does not transport (ES −0.03, NQ +0.10, both H1-negative). It is a single cell out of
  180 in the one product that is `enforce`; treat it as a hypothesis for the regime study, not a
  placement candidate.
- **The selection was never out-of-sample.** The 14-cell shortlist was drawn from pass-1's
  full-sample tables — both halves included — then split-half printed, so H2 participated in
  choosing what the halves "confirm". With ~2.81 chance survivors expected and 1 observed, that
  caveat is no longer a hedge on a positive result; it is the result.

**Method rulings from this sweep, binding on the A-series** (these survive — they are what caught
the errors above): MTM-at-horizon is the scoring standard, and it **requires an explicit
full-horizon guard with truncated events censored and counted**; resolved-only raw and
margin-over-null are both reported but neither is sufficient; best-cell selection requires the
median-hold eligibility guard; any quoted margin must survive the split-half print; and **a
both-halves sign screen must be reported against its chance-survivor expectation** before any cell
is called a survivor. Raw outputs: `unitgrid_*.out`, `shortcell_*.out`, `mtm_*.out`,
`mtm2_*.out` (session scratchpad).

---

## WP7 — The veto: the content has value, the plumbing is wrong

**Trader decision it bears on:** whether a vetoed-but-emitted signal should be traded at all, and
whether signal flow may ever be hostage to one model's availability.

### WP7-a — What the veto actually is

`READ` The veto has no rulebook of its own — it audits the micro's doctrine,
`skills/*/trader_expert.md` (GATE 4/4b/5 are the "CRB conflict rules", `:255,349`; the tight-stop
requirement, `:177,198` — **a different cap per product**: ES ≤2 ticks, GC ≤5, NQ ≤12, see WP6). `MEASURED` It acted on **31 of 3,265** attempts since 07-01 (~0.95%);
**27 of the 31 were EMITTED anyway** (downgrade-only), 4 GATED. It fails **closed** with **no
fallback chain that survives its primary's account** (the DeepSeek-402 incident left one leg) — so
the component that decides ~1% of attempts can dark the whole emission path.

### WP7-b — The vetoes were right

`MEASURED` Shipped placement, 4h resolver, all emitted signals since 07-01 with usable payloads:

| group | n | W–L–O | win% | direction right |
|---|---|---|---|---|
| vetoed-but-emitted | 20 | 6–14–0 | **30%** | 60% |
| clean emitted | 6 | 4–1–1 | **80%** | 67% |

Signals the LLM flagged lost at **more than twice** the rate of unflagged, direction quality is
nearly identical between the groups (so what the veto reads is *trade quality*, not direction), and
the sign is consistent on both products that have data.

**How much weight this carries — stated properly, because the draft overstated it (council
review).** 6–14 against 4–1 is **one-sided Fisher p ≈ 0.064**: suggestive, not significant at
conventional thresholds. And the two arms are **not like-for-like** — the clean group is mostly
pre-relaunch GC (**all six** post-relaunch GC emissions carried a veto, so "clean" barely exists
there now), so period and product mix are confounded with veto status. The correct reading is
*"there is a signal here worth chasing, and it has not been established."* The corollary is
therefore conditional: **if** the discrimination is real, it is currently thrown away at the trade
level (downgrade-only changes the tier, not the trade) — which is what R7 asks you to rule on. The
prerequisite is reproducing it on post-relaunch, same-period data.

### WP7-c — Every veto reason decomposes into a computable check

`MEASURED` All 31 reason texts pulled and categorised. Every category maps to arithmetic on surfaces
the ctx already carries: stop-tightness caps (pure arithmetic), dimension counting (the panel counts
that already feed E1), GEX-vs-direction (`hedging_pressure.direction` — carried per-slot, e.g.
`STRONG_BEARISH`), cross-timeframe delta divergence (sign comparisons on `delta.timeframes`), and
CRB 0.4 outside-value conflicts (`volume_profile` checks). Five rules (R_TIGHT, R_DIM, R_GEX,
R_DDIV, R_OUTVAL) were implemented in the harness and run over all 31 vetoed attempts, alongside
**today's `decide_emission` re-run clean with the veto stripped**:

| | GC (21) | ES (8) | NQ (2) | total |
|---|---|---|---|---|
| today's mech gates block on their own | 4 | 6 | 2 | 12/21¹ |
| ≥1 mechanized rule fires | 21 | 7 | 2 | **30/31** |
| covered by neither | 0 | 1² | 0 | 1 |

¹ 12 of the **21 evaluable** rows; the other 10 of 31 (mostly pre-relaunch GC) had no
reconstructable entry/stop — gates n/a, rules still evaluated. (The draft printed 12/29, which no
split of 31 yields; corrected in council review.) ² The one "miss" is that unreconstructable row,
not a genuine escape. ES's gates block
6 of 8 unaided, **four via `H2_STOP_BREACHED`** — the stop already breached at decision time, which
is WP6's late-entry pathology fossilised in the gate log.

**The caveat that keeps 30/31 honest — and it is heavier than the draft admitted:** `overlap.py`
computes coverage as `rules_fire = bool(fired)`, i.e. **"any of the five rules fired on this row",
never "the rule that fired is the one matching the veto's stated reason."** So 30/31 is *any-rule*
coverage, and it does not show the mechanized rules reproduce the veto's reasoning — only that on
rows the veto disliked, at least one rule also objects, for possibly unrelated causes. Combined with
R_DDIV firing on 20 of 31 and the rules' false-positive rate on **non**-vetoed attempts being **not
measured**, a rule that fires everywhere covers everything (WP5-c's lesson). **Retracted: an earlier
draft concluded "mechanizability is established."** It is not — what is established is that the
vetoed population is not disjoint from the rules' firing population, which is a much weaker claim
and is consistent with zero reason-level agreement. Reason-matched coverage is unmeasured;
**calibration and reason-matching are both remaining work**, and the acceptance bar is now sharper than "fires on vetoed rows": the
calibrated rules should **reproduce WP7-b's discrimination** before the LLM leg is retired — with
the standing qualification that WP7-b is itself p ≈ 0.064 and period-confounded, so the *target*
must be established on post-relaunch data before it can serve as a gate. A retirement bar aimed at
a noise target would churn forever.

### WP7 — what it lands on

Invert the plumbing, keep the content: the five rules go into `decide_emission` as always-on shadow
rows under the same discipline as everything else; the LLM veto flips to **fail-open advisory,
downgrade-only when present**; retirement is decided on whether the calibrated rules reproduce
WP7-b. What the veto's information should *do* — re-tier, block, or size — is an operator ruling
(R7).

**The residual risk of fail-open, which the draft did not state (council review).** Fail-open means
that during an LLM outage, signals reach **GC live emission with no trade-quality screen at all** —
and WP7-b's whole argument is that the population the veto flags wins at 30%. The five mechanized
rules do not compensate: as **shadow** rows they block nothing until calibrated. This document
applies a "GC is enforce, so that is a live-path change" standard to placement in WP6-b; the same
standard applies here and the draft did not apply it. Fail-open is still the right direction —
WP1 shows the substrate is one OpenRouter spike from unavailable, and a signal pipeline that
silently stops on an LLM outage is worse — but it should either be **sequenced after the rules are
live and calibrated**, or taken knowingly as an R9-class live-path decision. The recommendation
stands; the "unconditionally, the same day" framing does not.

---

## Decisions needed from the operator

**ALL RULINGS TAKEN 2026-07-30** — the operator adopted every recommendation wholesale ("take all
recommendations"). Each row now carries its ruling; the original rationale is kept as the record.
R3 / R4 / R5, closed after `975d340`, are struck on operator confirmation. Two preflight checks were
run *before* recording (results in the rulings and in L12): the `VALUE_REJECT` producer chain is
mechanical end-to-end, and the veto is reachable under `brief_mode=mech`.

| # | question | why it cannot be decided without you |
|---|---|---|
| R1 | Top up DeepSeek, or commit to the free substrate and harden it? | **RULED 2026-07-30: commit to free, no top-up.** Post-`51ce0ab` the specialist lane (the DeepSeek-heavy consumer) is off; the remaining LLM legs on the signal path are the **micro and the veto** (`orchestrator.py:1595`, `:1627` — both verified still live under `mech`, see L12), and both are scheduled for mechanization by the declared follow-on sprint. Funding a paid model for legs scheduled for removal is spend against the ruling's direction. *(Original rationale, kept for the record: a top-up fixes the DEFERs and the slot-budget kills at once; committing to free instead is legitimate but then the specialist needs a second leg regardless. Cost data does not exist, WP1-b.)* |
| R2 | Add a second non-DeepSeek leg to the specialist chain? | **RULED 2026-07-30: closed as moot.** `AI_SPECIALIST_ENABLED` defaults `False` (`51ce0ab`); both cycle builders return `None` at `orchestrator.py:2607`/`:2917`, so there is no specialist chain to add a leg to. Revisit only if the lane is ever re-lit. *(Original rationale: one env entry, `.env.example` ships two, Alibaba configured and working.)* |
| ~~R3~~ | ~~Move the taper's short-end anchor (p85@5m → ~p70)?~~ | **STRUCK 2026-07-30** — closed after `975d340`, operator confirmed. |
| ~~R4~~ | ~~#137 — leave ES/NQ silent, flip to live, or build per-category suppression?~~ | **STRUCK 2026-07-30** — closed after `975d340`, operator confirmed. |
| ~~R5~~ | ~~Regenerate or delete the stale `*_regime_cdf.json` files?~~ | **STRUCK 2026-07-30** — closed after `975d340`, operator confirmed. |
| R6 | Enable `AI_VALUE_REJECT_ENABLED` on the observe products (ES/NQ)? | **RULED 2026-07-30: yes, with the two preconditions below — execution operator-timed via the build sheet's Phase 0 (not run this session: another session owns the running containers' state).** Precondition (2), LLM-dependence, was **checked and cleared**: the producer chain is mechanical end-to-end — `config.py:346` → `main.py` wiring → `level_reaction.py:609` emits `VALUE_REJECT_CONFIRMED` → `trigger.py:42` maps it; the only LLM touchpoints (`prompt_builder.py:551-554` detector fact, `mech_inputs.py:82` CONST) are consumers, so the flip works under the no-LLM regime. Precondition (1): one env var — but **a plain `docker restart` will not pick it up**: container env is fixed at creation, so activation is `docker compose up -d --force-recreate booksmart-es booksmart-nq` followed by an in-container check that the var is actually present (redacted `docker inspect … | sed 's/=.*/=<redacted>/'`) before any behaviour is attributed to the flag. An earlier draft said "container restart", which would have produced a silent no-op and an inverted conclusion. It is the cheapest route to a non-empty menu — the flag darkens the tier-free recipe on the *only* candidate input that carries volume (spec Q5, closed: measured OFF in all three containers) — and observe mode means no live-trade consequence. GC left alone is the conservative variant. The alternative second input, `absorption_at_levels`, was measured and is **not** a cheaper lever: its `level_outcome` is `UNKNOWN` on 100% of rows and it appears in under 4% of slots (link 1a). |
| R7 | The veto's information: what should a veto *do* — re-tier (today), block, or size down? And should fail-open be sequenced behind calibrated rules? | **RULED 2026-07-30: keep re-tier (no promotion to block on ~1.5σ confounded evidence); keep fail-closed; fail-open only behind calibrated *and reason-matched* mech rules (the 30/31 any-rule retraction stands).** The reachability check ran: the veto is **alive under `brief_mode=mech`** — its gate is `signal_veto_enabled` + LONG/SHORT only (`orchestrator.py:1627`), independent of `brief_mode` — so R7 is not mooted by `51ce0ab`, and under a total LLM outage GC directional emission gates on `VETO_UNAVAILABLE` **by this ruling's design**. *(Original rationale:)* WP7-b: vetoed signals win 30% against 80% clean, **but p ≈ 0.064 with period/product confounded** — a lead worth chasing, not an established discriminator, so "block" would be acting on ~1.5σ. Whatever the strength, re-tiering discards it at the trade level, which is a design choice nobody made deliberately. Blocking also reverses the volume-floor direction of this whole document, so it interacts with R1/R2. Second part: fail-open removes GC's only quality screen during an outage while the mechanized replacements are still shadow — see "the residual risk of fail-open" in WP7. Both parts are posture judgements, not calculations. |
| R8 | Put the doctrine's tight-stop caps on trial? | **RULED 2026-07-30: on trial, but trial ≠ edit — the three caps stay untouched until forward evidence (R9(b)'s exploratory run and/or the regime study) supplies a supported k for the `max(structure, k×ATR)` repair.** Then it is three deliberate edits in three files. *(Original rationale:)* WP6: each product's cap at `trader_expert.md:177` sits at 0.20–0.30 × its own ATR(1m) — ES ≤2 ticks (0.50 pts), GC ≤5 (0.50), NQ ≤12 (3.00) — so one minute of noise is 3.3–5.1× the permitted stop; 5 of 11 stop-outs flip to wins at 2×; one veto enforced the cap in the tightening direction. Note the caps are **three separate numbers in three files**, so this is three edits, not one, and ES is the tightest rather than the typical case. Changing doctrine text changes what the micro writes and what the veto enforces — that is an edit to the shared rulebook, which has been deliberately untouched since the mech switch (Plan 3 scope line). |
| R9 | Given that the grid cannot pick a vol unit, **what gates v1 placement?** | **RULED 2026-07-30: option (b)** — 1m k3m6 as an *explicitly exploratory* default on ES/NQ only (both shadow; nothing live moves), GC untouched, nothing into doctrine, the number a placeholder to be re-derived from forward data. Sequenced as its own build sheet **after** the value-area source lands: it needs Q8(b)'s ctx ATR producer, and must subsume `51ce0ab`'s `_fill_mechanical_trade_plan` placeholder (`orchestrator.py:3697` — live 15m *range*, not an averaged ATR; constants 1.5 / (1.5, 3.0, 4.5); reachability under `mech` itself unverified per `docs/no-llm-switchoff-2026-07-30.md`) rather than become a second ATR source of truth. *(Original rationale:)* WP6-b pass 3b: with the horizon guard applied, **1 of 180 cells** passes the both-halves screen against **2.81 expected by chance** — the screen selected nothing, and the earlier "1m k3m6" and "1m or 5m" answers were both artifacts (see WP6-b for which artifact each was). What is left is a period effect: H2 positive 3/3 products on 13 of 14 shortlist cells, H1 positive only 1/3 at units ≥10m. So the unit question is **unanswerable on this corpus**, and your 30min–hours band is **unmeasured, not excluded**. Options: (a) **do not ship code-owned placement in v1** — ship the trigger with today's structure-based stop and run the regime-conditioned study first (the study is now a precondition, not a follow-on); (b) ship 1m k3m6 anyway as an explicitly *exploratory* default on ES/NQ only (both in `observe`/`shadow`, so nothing live moves) and let forward data adjudicate, GC untouched; (c) ship nothing and wait for corpus length alone to resolve H1/H2. **My recommendation is (b)**: it is the only option that generates the out-of-sample evidence the grid could not, and its blast radius is two shadow products. Under (b) the number is a placeholder to be re-derived, and must not be written into GC or into doctrine. |

---

## Decision log — this document

| id | decision | evidence | reversible? |
|---|---|---|---|
| **L1** | Signal-quality research is split out of `work-inventory.md` into this document; the inventory keeps a single pointer line. | Operator instruction 2026-07-29. The inventory is a build queue; these are open questions, and mixing them made both harder to read. | Yes — merge back by inlining. |
| **L2** | WP2 (NQ emits no signals) is recorded but **not investigated**, on explicit operator instruction, to be worked with WP5. | Operator instruction 2026-07-29. Also independently sound: WP5 explains why a set diagnoses better than an instance. | Yes. |
| **L3** | The regime-threshold question is ruled **(a) thresholds genuinely too wide — already fixed and live**, not a bug in the classifier. | 120d recomputation + live bracketing of all 10 monitored rung/axis pairs post-restart; five alternative explanations each individually ruled out with a check. | It is a measurement; it reverses only on contrary evidence. |
| **L4** | D44 and the `veto-fails-closed-2026-07-26` memory are marked **superseded, not wrong** (the veto *primary* has since moved off DeepSeek to `qwen3.7-plus`); **D10 is closed as already-satisfied**. | Role-chain probe above; 0 `VETO_UNAVAILABLE` in 14h; ES `Veto pass` lines name `alibaba/qwen3.7-plus`; micro's first fallback is `qwen3.7-plus@alibaba`, verbatim what D10 asked for. Provenance of the primary change is unknown and is recorded as unknown rather than guessed. | Yes. |
| **L5** | Every chain claim in WP1 is sourced to the **role-chain probe**, not to log inference. | Logs misattribute the failing leg by construction (WP1-a), so a chain reconstructed from a `Last error:` line is unreliable — that is how the veto came to be recorded as DeepSeek-primary in the first place. | It is a method, not a decision. |
| **L6** | WP5 is ruled **a proposal-volume constraint, not a selection-quality one**, and the mechanical construction path (floor (b)) is named the first lever. | 0 candidates in 2,688 replayed slots reproduced in production (`cf_reason=H5_NO_RECIPE`); 0/50 caught against 0.92 expected from random emission of the same 17 signals; the tier-gate counterfactual still yields 0/50. Floors (a) and (c) are real but are not reachable from the signal path. | It is a measurement; the *lever choice* reverses if the operator prefers to spend on (a) or (c) first. |
| **L7** | The six lazy triggers are recorded as a **negative result** and the value-area fade is specced in a **separate file** (`docs/value-area-trigger-spec.md`), not inline. | Every trigger's coverage was bought with fire rate and none beat its own fire-rate-matched null on more than one product — recording that prevents one being re-proposed later without a null. The spec is build design and this document is research; a ~200-line spec would also swamp WPs that run 20–50 lines. | Yes — inline the spec if the split proves annoying. |
| **L8** | WP6 is ruled **a placement-unit problem, not a direction problem**, and vol-normalised placement (stop k×ATR floor, target m×ATR minimum, skip-not-shrink) is named the design direction; spec §3.2 amended (§7) so vol distance constrains and magnets refine. | 16 resolved emissions: stops 0.2–12 ATR with no unit; 11/16 stopped, 5 flip at 2×; re-placement flips ES 4-6 → 7-3 and GC 0-5 → 4-2 at k4m4; the fade+placement grid beats an exact both-sides null on all three products in every m ≥ 2 column. | Yes — it is a design direction pending the A-series re-run, not a shipped change. |
| **L9** | The LLM veto is ruled **plausibly informative but mis-plumbed**: fail-open advisory is the right direction but is **no longer recommended "unconditionally, the same day"** — it is an enforce-path change and should be sequenced behind calibrated rules or taken as such (R7). The five mechanized rules enter as shadow rows; retirement is gated on reproducing WP7-b's discrimination, **not** on rule coverage — and the discrimination must itself be established on post-relaunch data before it can serve as a gate. | WP7-b (30% vs 80%, sign consistent on both products with data, **but p ≈ 0.064 and period-confounded**); WP7-c (30/31 coverage, but R_DDIV fired on 20/31 and the false-positive rate is unmeasured — coverage alone is the WP5-c trap). An earlier in-session lean toward quick retirement was **reversed by the WP7-b measurement**; the council review then **corrected the reversal's strength** (a p≈0.06 confounded contrast is a lead, not a strong discriminator) and **caught the unstated fail-open risk**. Both corrections are recorded rather than folded in silently, because the swing direction matters. | Yes — R7 owns what the veto's output does and the fail-open sequencing; this row owns only the reading of the evidence. |
| **L10** | NQ's WP2 premise is downgraded from "never emits" to "almost never", on two measured emissions 07-29 NY; WP2 remains deliberately uninvestigated. | Attempt rows 8116/8119, both with populated `decision_json` — the first NQ specimens that can answer generate-and-drop vs never-generate when WP2 is opened. | It is a measurement. |
| **L11** | **No placement cell is ruled for v1.** The grid selected 1 survivor of 180 against 2.81 expected by chance, so it establishes nothing about k, m, or the unit; the unit question goes back to the operator as R9 with "measure first" recommended. What the sweep *did* establish is **five method rules** binding on the A-series: MTM-at-horizon scoring **with a full-horizon guard**, the median-hold eligibility guard, split-half survival for any quoted margin, chance-survivor expectation reported alongside any sign screen, and the finding that shortlist cells are not independent tests. The **regime-conditioned study is a precondition** for placement across the whole ≥5m range. | WP6-b, three-and-a-half passes on the identical event set: the naive OOS selector was gamed by the ≤4-min lottery corner; margin and raw R diverged at coarse cells (ES 15m k2m8: +0.26 margin, −0.24R raw); MTM appeared to leave two survivors; the horizon guard cut that to one, below chance. | Yes — **twice, both mine, both caught by review.** (1) The first draft claimed 1m k3m6 was the sole survivor and deferred the whole 30min–hours band on that basis; I had read the shortlist for a unique winner instead of enumerating all survivors, and `mtm_*.out:6` showed 5m k3m6 tied. (2) The correction was then itself wrong: `mtm.py` was scoring truncated horizons as full ones, and with the guard applied 5m k3m6's NQ H1 goes +0.03 → −0.02. The lesson is not "count the survivors" but **do not run a sign screen whose decision margin is smaller than your harness's known error, and check it against chance before believing any survivor.** |
| **L12** | **All open rulings taken wholesale by the operator, 2026-07-30** — R1 free-substrate / R2 moot / R6 yes-with-procedure / R7 hold-both-postures / R8 trial-not-edit / R9(b) exploratory; spec Q1 excursion-extreme / Q2(b) onset-as-event / Q3 reuse + Q4 serialize-origin as a package / Q6 settled-fail-closed / Q7 rule-not-pick / Q8(b) deferred-to-R9(b). R3/R4/R5 struck. First sprint scoped to **spec §5 step 1 only**; build sheet cut at `tasks/value-area-trigger-build-sheet.md`, which also carries the one design closure the spec left open (Q2(b)'s *mechanism* — §3.2's `timestamp` row specifies none) as its D1, recommended as a producer-side onset stamp on the Q8(b) pattern, ratified by approving the sheet. | Two preflight checks run before recording, both `READ`/`MEASURED` this session: (1) the `VALUE_REJECT` producer chain is mechanical end-to-end (`level_reaction.py:609` → `trigger.py:42`; LLM appears only on consumer surfaces), so R6 is live under the no-LLM regime; (2) the veto is reachable under `brief_mode=mech` (`orchestrator.py:1627` gates on `signal_veto_enabled` + direction only). | Yes — check (2) corrected this session's own chat framing of R1, which said LLM demand "collapses to at most the veto leg": false — the **micro** (`orchestrator.py:1595`) is also still an LLM call under `51ce0ab`; the switch-off killed the specialist cycles and made the directive synthesizer canonical, but the signal writer and veto remain LLM legs until the declared mechanization sprint lands. Recorded rather than silently fixed. |
