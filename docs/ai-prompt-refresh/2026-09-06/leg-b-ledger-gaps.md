# Leg B: market-dynamics ledger 8.1 to 8.46 against the 15 skill files

**Scope.** Every entry of `docs/market-dynamics-ledger.md` section 8, judged against
`skills/{gc,es,nq}/{market_macro,trader_expert,options_flow}.md` and `skills/specialists/*.md`.
**Commit:** `76d6847e`. Every `file:line` here is against that revision; resolve one with
`git show 76d6847e:<path>`, not the working copy, because another session is appending to the ledger.
**Read-only.** This file is the leg's only write. No skill file, config, source file or test was
touched, and the proposed sentences in section 2 are proposals, not edits.

**Three questions per entry, in order.** (1) Prompt-relevant: would the finding change what the model
should conclude from data it is *shown*? (2) Taught, partly, or gap. (3) If not taught, a proposed
sentence in the target file's register, carrying the ledger entry's evidence label.

**Method note on fork parity.** The three product forks are near-copies (spec section 1). Rather than
read two large diffs, every verdict below was established by grepping across all of `skills/`, so a
"gap" verdict means the vocabulary is absent from all fifteen files, not only from the GC fork. Where
a line number differs between forks it is given for GC and the ES/NQ offset is noted.

---

## 1. All 46 entries

Ledger line numbers are the entry heading at `76d6847e`.

| entry | title (short) | one-line finding | relevant? | verdict | where taught (file:line) / grep that found nothing |
|---|---|---|---|---|---|
| 8.1 (`:4806`) | Loading to trap is resolved by an event | The flip from continuation-loading to trap is settled by a market event, not by elapsed time | yes | **taught** | `skills/gc/trader_expert.md:651-653` states the TRAP preconditions as events (absorption HELD against the prior trend, a FAILED sweep, a reclaim leaving the late cohort offside); no clock anywhere in archetype D |
| 8.2 (`:4824`) | Session CVD is day-anchored | A killzone reset erases the very carry the session CVD exists to hold; a near-zero killzone CVD beside a large 4h delta is expected right after a boundary | yes | **taught** | `skills/specialists/cumulative_delta.md:83-86`; `skills/gc/trader_expert.md:278`; `skills/gc/market_macro.md:860` |
| 8.3 (`:4837`) | A rejection outranks a hold | A REJECTED absorption is worth about twice a HELD as reversal evidence (surplus outranks sufficiency); the 2x is a prior, not a measurement | yes | **partly** | Taught in the specialist only: `skills/specialists/liquidity.md:237-239` defines REJECTED, `skills/gc/trader_expert.md:801-803` ranks S3 trap as the strongest reversal. `grep -n "REJECTED" skills/gc/` returns **nothing** in `market_macro.md`, `trader_expert.md` or `options_flow.md`; the relative weight is stated nowhere |
| 8.4 (`:4852`) | The absorption stream has no denominator | Fizzles never reach the AI, so every absorption probability the model forms is conditioned on the event having fired | yes | **partly** | `skills/specialists/liquidity.md:240` (fizzle re-arms, emits nothing) and `:352-356` ("SILENCE IS NOT 'LEVEL UNTESTED'"). Missing: that the events shown are a selected population. `grep -in "denominator\|base rate\|conditioned on" skills/` returns only `trader_expert.md:596` |
| 8.5 (`:4868`) | Concentration outranks size | A high-HHI burst beats one large print beats a diffuse burst at equal volume | yes | **taught** | `skills/specialists/large_trades.md:16-25` and `:54-62`; `skills/gc/market_macro.md:102`; `skills/gc/trader_expert.md:854` |
| 8.6 (`:4883`) | A level price will not reach carries location only | "Near" is calibrated as reachable inside about 30 minutes (the near cut sits within 4% of median half-hour travel on all three products) | yes | **partly** | The rule is taught qualitatively: `skills/gc/trader_expert.md:409`, `skills/specialists/liquidity.md:36`, `:136-142`, `:297`, `skills/gc/market_macro.md:100` (MAGNET_TARGET is NEUTRAL). `grep -in "30 min\|half-hour\|time to reach\|reachable" skills/` returns no time-to-reach anchor for "near" |
| 8.7 (`:4901`) | The session profile is the market's memory | Once a session is mature, the session-anchored profile matters more than the rolling 120-minute developing window | yes | **CONTRADICTED** | Live prose instructs the reverse: `skills/gc/trader_expert.md:120`, `skills/specialists/volume_profile.md:62-70`. See section 3 |
| 8.8 (`:4914`) | Value does not vote | A map should not vote; the volume profile is where price wants to trade, not whether it will hold | yes | **taught** | `skills/gc/market_macro.md:40`, `:103`; `skills/gc/trader_expert.md:49`, `:714-715`, `:861-868`; `skills/specialists/volume_profile.md:9-20`; the four-dimension paragraph in all six specialists |
| 8.9 (`:4926`) | An instrument accurate enough to warn is not accurate enough to encourage | The options regime call is the sign of one number; a mean-reversion regime should fade continuation conviction and a momentum regime should get **no mirror** that adds conviction back | yes | **CONTRADICTED** | Live prose amplifies on MOMENTUM in five places: `skills/gc/market_macro.md:101`, `:841`; `skills/gc/options_flow.md:9`, `:99`, `:200`. See section 3 |
| 8.10 (`:4938`) | GC's options field is structurally poorer | The GC chain is thin and slow-moving, and the dealer-flow enrichment (vanna, charm) exists only on the CBOE path, so GC never sees it | yes | **partly**, and the entry's own premise is stale | The weighting half is taught: `prompt_builder.py:175-177` renders GC `{{opt_root_note}}` as "GC SINGLE-ROOT (multiplier 100), materially less reliable than the SPX index literature these techniques come from", and `skills/es/market_macro.md:37` makes gamma first-class where `skills/gc/market_macro.md:37` does not. The vanna/charm half is a gap: `grep -in "vanna\|charm" skills/` returns **no matches**. Stale premise: the ledger says "monthly expiries only"; the prose says "OG monthlies + weeklies" at `market_macro.md:37`, `:859`, `trader_expert.md:1034`, `options_flow.md:78`, `:187`, and 8.28 measures 11 roots |
| 8.11 (`:4950`) | A campaign is repeated by definition | Two or more same-side bursts arm the loading ledger; one does not | yes (weakly) | **taught** | `skills/specialists/large_trades.md:16-21` ("your strongest evidence is a LUMPY, one-sided burst STRUCTURE ... across SEVERAL same-side bursts; your weakest is a single threshold-crossing print in isolation"); `skills/gc/trader_expert.md:851-852` |
| 8.12 (`:4962`) | The delta a window actually carries is small | Median absolute net delta per window is product-scaled (5m: GC 41 / ES 99 / NQ 65; 1h: 181 / 523 / 250), so a p95 reward floor is a rare-event gate that is silent by construction | yes | **gap** | `skills/gc/trader_expert.md:140-143` states `reward_check` three ways and `:143` names "returns below floor" with no calibration. `grep -in "median\|typical delta\|per-product median" skills/` returns only the "not one and a half" line at `trader_expert.md:868` and `volume_profile.md:17` |
| 8.13 / 8.13a / 8.13b (`:5000`) | The ATR needs fifteen contiguous live buckets | A restart leaves the stop blind for 3 h 45 min; the nightly break is two mechanisms in series | **no** | n.a. | Stop-geometry internals. The model is never shown the ATR and is told the opposite instruction anyway: `skills/gc/trader_expert.md:206` "Stop is the trigger anchor reversing, not an ATR multiple" |
| 8.14 (`:5123`) | Delta starts agreeing with price at about 1.5x the product's own median | GC 128 / ES 278 / NQ 180 over 30m, then the relationship stops improving; NQ 87.5%, GC 79.7%, ES only 66.0% in the 1x to 2x band, and ES needs 5x its own median | yes | **gap** | No per-product delta scale anywhere. `grep -in "median\|1\.5x\|per-product median" skills/` returns nothing of the kind; `skills/specialists/cumulative_delta.md:41-51` teaches the five lenses with no magnitude anchor |
| 8.15 (`:5197`) | The S&P reaches burst volume by ambient churn | Emitted ES "sweeps" are 19% one-sided at a median delta ratio of 0.10, against gold's 91% and 0.88 | yes | **gap** | The follow-through thresholds are per-product (`skills/gc/trader_expert.md:837` 100/500, es `:841` 800/4000, nq `:841` 300/1500) and the churn caveat is taught for follow-throughs only (`skills/specialists/large_trades.md:83`, `:116`). Nothing says the SWEEP label itself means something different on ES. `grep -in "one-sided share\|delta ratio\|ambient" skills/` returns no match |
| 8.16 (`:5223`) | Four in five absorption events resolve to nothing | 79.1% neither, 13.2% held, 7.6% aggressor through in five minutes; absorption beats continuation about 7 to 4 | yes | **gap** | `grep -in "resolve to nothing\|four in five\|base rate\|of the time" skills/` returns only `trader_expert.md:596` (breakout failure), `liquidity.md:240`, `:353-355`, `svi.md:93`. No base rate for absorption exists in the corpus, while `trader_expert.md:740` calls the axis "the most valuable" and `market_macro.md:100` calls a verdict at a level in play "decisive for this one vote" |
| 8.17 (`:5268`) | A hold against a large print in trend is rare | Rare enough that stored gold tape may hold no clean example | yes (weakly) | **gap** | Step B teaches the read (`skills/gc/trader_expert.md:838-844`) with no rarity qualifier; same grep as 8.16 |
| 8.18 (`:5289`) | Range is not excursion | Excursion is about 0.78 of range; the real active-minute factor is 1.17 to 1.29, not 2x | **no** | n.a. | A study-design correction for a research metric; nothing the model is shown |
| 8.19 (`:5323`) | No sweep or absorption class shows forward edge | 24 cells, largest \|z\| 2.31 against a Bonferroni 2.87; gold's one-sided sweeps 0.472 at five minutes. Does not license "worthless": a HELD asserts something about a LEVEL, not the next five minutes' close | yes | **gap** | Same grep as 8.16. `grep -in "coin flip\|no edge\|forward edge\|not predictive" skills/` returns **no matches** |
| 8.20 (`:5352`) | Bucket smoothing scales at exponent 0.28 | A bigger volume bucket buys much less smoothing than averaging predicts | **no** | n.a. | Indicator tuning; the model sees the output, not the bucket size choice |
| 8.21 (`:5383`) | The hour of the day is the variable | The chance of travelling a T3-scale distance in an hour swings 0.0% to 100.0% between adjacent clock hours; the session average describes no hour. Lag-1 persistence of signed pressure NQ 0.1879 / ES 0.0572 / GC 0.0030 | yes | **gap** | `grep -in "hour of day\|clock hour\|time of day\|by hour" skills/` returns **no matches**, against an ACTION WINDOW of "next 30-60 minutes" at `skills/gc/market_macro.md:304` |
| 8.22 (`:5466`) | The one-minute bar proxy is 28% low on ES | ES's break band therefore fires at p81, not p90 | **no** (see 8.15) | n.a. | Detector calibration. The prompt-relevant consequence, that an ES sweep label is a weaker claim, is carried by 8.15 |
| 8.23 (`:5518`) | A day of tape holds about 26 independent hours | About 100 hours are needed for a 10-point lift at 2 SE | **no** | n.a. | Study design for us, not a read the model makes |
| 8.24 (`:5563`) | Same-side episodes arrive at about 2.8 per hour | `E[score] = lambda * w * tau` predicts an equilibrium of 0.162 against a 0.60 threshold | **no** | n.a. | Bias-ledger threshold machinery, never rendered |
| 8.25 (`:5623`) | An index tracker starting cold is 10 to 20 hours from warm-up | Overnight index tape closes 1 to 2 SVI buckets an hour; SVI was degraded on 55.9% of specialist slots over 48 h (zero-degraded panels ES 4.2%, NQ 8.7%, GC 23.8%); ES/NQ take a daily 16:15-16:30 ET wipe COMEX metals do not | yes | **partly** | The 20-bucket gate is taught everywhere (`skills/specialists/svi.md:28-39`, `:162`; `skills/gc/market_macro.md:99`; `skills/gc/trader_expert.md:81`, `:290`) and the thin-overnight down-weight is in `{{svi_session_note}}` (`prompt_builder.py:134-149`). Missing: that WARMING_UP overnight on an index is a half-day condition, not a transient. `grep -n "warm_up_buckets\|WARMING_UP\|warming up" skills/` returns the gate and no horizon |
| 8.26 / 8.26a (`:5658`) | 0.60 is unreachable on GC and NQ | And every ES crossing is one 73-minute run on 2026-08-27 | **no** | n.a. | Bias-ledger threshold calibration |
| 8.27 (`:5774`) | The three products carry conviction on different scales | ES p90 is 1.9x GC's, max 2.4x; ES is the only one that bursts. A shared constant cannot mean the same thing on all three (acted on in D464) | yes | **partly** | The rule itself is taught once, for the SVI gate: `skills/specialists/svi.md:100-105` says the gate is per-product and not to carry a number over from another instrument. Per-product constants exist in the prose (LOW-tier stop cap 5 tick GC / 2 tick ES / 12 tick NQ at `trader_expert.md:191`; follow-through thresholds at `:837`). Missing: the same warning for conviction and tier language |
| 8.28 (`:5810`) | Quotes outnumber option trades by three orders of magnitude | GC's live chain is 11 expiration roots and 2,444 strikes; about 9,000 quotes/s against about 4 trades/s, so an options-flow doctrine built on "activity" must say which of the two it means | yes | **gap** | `grep -in "quote traffic\|quotes\|per second\|messages" skills/` returns **no matches**, against an `options_flow.md` built on activity and UOA |
| (unnumbered, `:6359`) | GC options off-RTH | Quotes stay dense while trades effectively stop; the firehose swings 28x inside forty minutes with no market event | yes | **gap** | Merged with 8.28. `skills/specialists/options.md:88-99` teaches the ~30-minute recompute and the "live" label trap but nothing about the quote/trade split by session |
| 8.29 (`:5833`) | A stop run that reclaims its level is not near-certain continuation | 17 rows in 102 active hours, now 5 promoted / 5 invalidated / 7 expired; gold 15 of 17, NQ never | yes | **gap** | `grep -n "STOP_RUN_RECLAIM\|stop run\|reclaim" skills/` finds "reclaim" only as a squeeze/trap precondition: `skills/gc/trader_expert.md:652`, `:655`, `:679`; `skills/gc/market_macro.md:163`, `:166`, `:190`. The doctrine treats a reclaim as evidence and never as a coin flip |
| 8.30 (`:5874`) | Four in five still resolve to nothing on a fourth reading | 85.0% expired on 80 rows, which is 12 usable events | yes | **gap** | Merged with 8.16 |
| 8.31 (`:5909`) | The conviction score does not order forward outcomes | It reads volatility, not direction (gold's top band 85.7% with and 85.7% against); Nasdaq inverts | yes | **gap** | `<bias_status>` is authoritative in the prose: `skills/gc/trader_expert.md:7`, `:306-313`, `:1044` ("a tactical trigger against a still-HOLDS structural bias is a WAIT"). `grep -in "conviction score\|does not order\|volatility not direction" skills/` returns no qualifier on how much weight the ledger's own conviction has earned |
| 8.32 (`:5980`) | Emission thresholds sit 8 to 16x above supply | 78% to 94% of sessions cannot emit at all | **no** | n.a. | Emission machinery, never rendered into a prompt |
| 8.33 (`:6043`) | The invalidation penalty is unearned | And EXPIRED is not information-free on gold (36% own-side, run p 0.058) | **no** | n.a. | Ledger scoring; the model is never shown an expired episode |
| 8.34 (`:6121`) | Supply normalisation collapses sides, not products | The S&P short side never failed to stack; Nasdaq detectors promote and the market goes the other way (43/107) | **no** | n.a. | Detector-population statistics. The NQ half is directionally the same warning as 8.31 and is carried there |
| 8.35 / 8.35E (`:6229`) | Three of four unread streams carry a direction and none predicts the tape | `liquidity_dynamics` 0.503, `uoa_alerts` 0.495, `absorption_events` 0.512; our own `signals` race at 0.352. §E: 157 resolved pairs, **44.6% reach a target first against a ~1R stop** | yes | **gap** | `grep -in "hit rate\|win rate\|success rate\|of the time\|historically" skills/` returns the single base rate in about 7,200 lines: `skills/gc/trader_expert.md:596-598` (es/nq `:599`) |
| 8.36 (`:6396`) | The mech brief's probabilities are five constants | `alt1_p = 0.6 x (0.95 - primary_p)`; on 627 of 762 rows the brief said stand aside at 0.30 while assigning 0.40 one line below. Measured "neither in 60 min" is ES 43.5% / GC 26.7% / NQ 51.5% against a printed 0.30-0.35 | yes | **gap** | `skills/gc/market_macro.md:336-350` is a mechanical construction (normalise to 0.95, round to 0.05, floor 0.05) with no reference to any realised frequency. `grep -in "overconfid\|Brier\|skill score\|too high\|calibrat" skills/` returns **no matches** |
| 8.37 (`:6460`) | The ladder orders outcomes correctly and states them too high | WEAK 0.250 / MODERATE 0.433, about 15 points above what is printed; overall skill -0.021; the named side reached first on 29.7% of 128 directional rows | yes | **gap** | Same grep as 8.36. `skills/gc/market_macro.md:111-120` maps `dimensions_aligned` to tiers with no realised rate beside any tier |
| 8.38 (`:6497`) | An hourly ATR cannot be computed on two thirds of the tape | And the third where it can is RTH by selection | **no** | n.a. | Same class as 8.13 |
| 8.39 (`:6518`) | Fixing every probability is worth about 4.5 Brier points | Published -0.022, ceiling +0.023, LOO -0.002; 8.37's directional half does not survive cross-validation; the stand-aside constant moves UP (NQ realises 0.427, ES 0.379) | bounds 8.36/8.37 | n.a. as its own change | Its convention ("quote the ceiling beside any score") binds our reporting, not the model. Its prompt-relevant content is the direction and the size limit on the 8.36/8.37 proposal, and it is folded into that proposal |
| 8.40 (`:6555`) | A late feed produces signals that are internally consistent and already dead | `bridge.feed_age_seconds` reached 3,451 s while `feed.last_tick_age_seconds` read 0.1-0.5 s; ten of 45 signals were sent inside those windows and the exchange was already through the stop on two. "The signal path has no notion of feed age at all" | yes | **gap** | `grep -in "feed age\|feed_age\|stale feed\|last_tick\|latency\|lateness" skills/` returns **no matches**, while `skills/gc/trader_expert.md:291` tells the model the code owns the freshness threshold and already applies it |
| 8.41 (`:6588`) | A T3 payer is recorded as INVALIDATED | Nothing terminal happens at T3, so 9 of the 14 best trades read invalidated | **no** | n.a. | Scoring convention on our side of the wall |
| 8.42 (`:6604`) | The emission score restates the conviction three times | So the tier is the conviction relabelled; LOW reached T1 first on 50%, MEDIUM 53% | **no** | n.a. | Emission scoring. The unread inputs it names (trigger side, feed age, stop distance, re-emission count) are a mech-side change, and two of them surface here as 8.40 and 8.43 |
| 8.43 (`:6630`) | Repeats outperformed originals | 23 of 45 signals were re-emissions of a thesis already sent, and repeats reached T1 first on 70% against 32%; 23 of 45 carried a large trade on the side OPPOSITE the signal | yes | **partly** | The opposite-side half is taught: `skills/gc/trader_expert.md:845-849` (Step D) forbids defaulting to stop-hunt and gives three reads. Missing: that it accompanies half of all signals, and that a repeated thesis is stronger rather than staler. `grep -in "re-emission\|repeat\|already sent" skills/` finds nothing on repetition value |
| 8.44 (`:6650`) | The constructed plan resolves inside one hour's noise | Stop at 0.65-0.80 of an hourly ATR with T1 the same distance the other way; median 24-hour MAE 6.2 R and MFE 6.7 R; T1 before stop on 51%. The directive carries no trend input (DE-55) | yes | **gap** | `grep -in "risk-reward\|reward:risk\|1:1\|R multiple\|ATR" skills/` returns only `trader_expert.md:191`, `:206-208`, `:374`, `:468`, `:920` and no risk-reward doctrine at all. Note the prose forbids an ATR-multiple stop at `:206` while the shipped geometry is exactly that |
| 8.45 (`:6676`) | The tape ran a median 5.8 R past T3 | 10 of 14 went 3 R or more past, and the brief had already named a reachable level past T3 on five of them; key-level candidates beyond entry were reached 41% of the time against ATR multiples 31% and prior-day levels 19% | yes | **partly** | `skills/gc/trader_expert.md:543-545` already says to EXTEND the ladder rather than truncate to three when qualified magnets remain. Missing: that the run past T3 is typically large, and that the brief's own KEY LEVELS outperform ATR-derived and prior-day rungs as the source |
| 8.46 (`:6725`) | The reference LLM call had no directional edge over mech | Held-out skill mech -0.050, brain -0.119; the brain's 3.5x resolution advantage was bin count (85 cells against 24). "Read `res` next to `cells` or not at all" | yes, to scope | n.a. for prose | Not a market fact a skill file can teach. It is the evidence behind the spec's OPEN 1 (`tasks/ai-prompt-refresh-2026-09-06.md:38-43`) and belongs in the operator's decision about what the LLM is brought back to author, not in a prompt |

**Counts.** 46 numbered entries plus one unnumbered. Prompt-relevant: **29** (28 numbered plus the
unnumbered GC-options entry; 8.39 counted as bounding another entry rather than on its own).
Not prompt-relevant: **17**. Verdicts among the relevant ones: **taught 5**, **partly 8**,
**gap 14**, **contradicted 2**.

---

## 2. Gaps ranked

Ranked by how much the finding would change the model's read of a field it is actually shown.
Every sentence below is a **PROPOSAL**. Do not write it into the skill file; it goes to the
operator with the rest of the change list, and any accepted edit needs the byte-identity re-pin
(`tests/ai/test_wp4_prompt_byte_identity.py`, procedure in `docs/prompt-hash-provenance.md`).

### G1. 8.40 — the model has no notion of feed age, and is told not to look

**Why first.** Every other gap costs conviction points. This one costs the whole read: the prompt
renders a coherent book, a coherent flow and a coherent level structure that describe a market
that has already moved. Ten of 45 signals in the measured window went out inside such a window and
two were already through their stop. The prose makes it worse than silent: `trader_expert.md:291`
tells the model the code owns the freshness threshold and has already applied it, which is exactly
the assurance the measurement refutes, because the number the code checks
(`feed.last_tick_age_seconds`) read 0.1-0.5 s while the bridge was 3,451 s behind.

*Target:* `skills/{gc,es,nq}/trader_expert.md`, in the Data-Quality and Feed-Path Gates block
beside `:286-295`; and one line in `skills/{gc,es,nq}/market_macro.md` beside `:99-103`.

> PROPOSAL (evidence label: *measured*, ledger 8.4x / 8.40). Freshness is not feed age. The tick-age
> field reports the age of the last tick that arrived, so it reads near zero while the whole stream
> is minutes or hours behind the exchange. Measured 2026-09-05: the bridge ran 3,451 seconds behind
> while tick age read 0.1 to 0.5 seconds, and ten signals were sent inside such windows with the
> exchange already through the stop on two of them. If a feed-age field is present and large, or if
> the price you are reasoning from cannot be reconciled with the levels around it, the read is not
> WEAK, it is void: emit `NO SIGNAL: FEED_LATE` rather than a low-conviction signal.

*Dependency.* The sentence names a field. If no feed-age field is rendered into the prompt, the
prose change is not enough on its own and the operator's item is a mech-side one; leg A-trader owns
what `mech_inputs.py` actually renders.

### G2. 8.16 + 8.30 + 8.19 — no base rate anywhere for the stream the prose calls decisive

**Why second.** `market_macro.md:100` makes an `absorption_at_levels` verdict "decisive for this one
vote" and `trader_expert.md:740` calls the axis "the most valuable ... it can veto a STRONG read".
The measurement says four in five of these events resolve to nothing within five minutes (79.1%
neither, 13.2% held, 7.6% through), confirmed on a fourth reading at 85.0% expired, and that no
sweep or absorption class shows forward directional edge distinguishable from a coin flip over 24
cells. The single base rate in the whole corpus is "about 80% of breakouts fail"
(`trader_expert.md:596-598`), which points the other way. 8.4 belongs here: the model only ever sees
events that fired, so it has no way to discover the denominator on its own.

*Target:* `skills/specialists/liquidity.md`, in the absorption-at-levels sub-stream near `:240`;
and `skills/{gc,es,nq}/trader_expert.md` in Framework 2 near `:740`.

> PROPOSAL (evidence label: *measured*, ledger 8.16, 8.19, 8.30, and *mechanism*, ledger 8.4). What
> an absorption event asserts is about the LEVEL, not about the next five minutes. Measured over
> the stored stream, about four in five flow-absorption events resolve to neither outcome inside
> five minutes, and no sweep or absorption class shows a forward directional edge separable from a
> coin flip. Two things follow. A HELD verdict is a reason to expect the level to matter, not a
> reason to expect a move, so it can veto a read and should not manufacture one. And you are shown
> only the events that fired: the level that quietly held and never triggered emits nothing, so the
> absence of an event says nothing about the level.

### G3. 8.36 + 8.37 (+ 8.39) — the probabilities are stated about 15 points too high, and the stand-aside number is the worst one

**Why third.** `market_macro.md:336-350` builds the probabilities mechanically and cites no realised
frequency. Measured: the conviction ladder ORDERS outcomes correctly (WEAK 0.250, MODERATE 0.433)
and states them about 15 points high; the named side reached first on 29.7% of 128 directional
rows; and the stand-aside constant is wrong in the opposite direction, with "neither in 60 minutes"
realising 43.5% on ES and 51.5% on NQ against a printed 0.30 to 0.35. 8.39 bounds the size of the
prize (about 4.5 Brier points, ceiling +0.023) and refutes the precision of 8.37's directional half
under cross-validation, so the sentence must carry the direction, not the number.

*Target:* `skills/{gc,es,nq}/market_macro.md`, Probability Construction, `:336-350`.

> PROPOSAL (evidence label: *measured*, ledger 8.36, 8.37, 8.39). The ladder from
> `dimensions_aligned` to conviction orders outcomes in the right sequence, but the probabilities it
> produced were consistently higher than the tape delivered, so bias `primary_p` down rather than up
> when the evidence is thin. The stand-aside probability errs the other way: on the index products,
> the hour ends without either scenario resolving materially more often than a printed 0.30
> suggests, so a genuine stand-aside deserves more weight, not a token allocation beneath a
> directional call.

### G4. 8.21 — the hour of the day is the variable, and the action window ignores it

`market_macro.md:304` sets an ACTION WINDOW of the next 30 to 60 minutes, and the brief's
probabilities are made against that window. Measured, the chance of travelling a T3-scale distance
inside an hour swings from 0.0% to 100.0% between adjacent clock hours, and the session average
describes no hour in it. Nothing in the corpus conditions on time of day.

*Target:* `skills/{gc,es,nq}/market_macro.md`, near `:304`.

> PROPOSAL (evidence label: *measured*, ledger 8.21). The hour decides how far price can travel.
> Measured across the session, the chance of covering a target-scale distance inside an hour ranges
> from near zero to near certain between adjacent clock hours, so the session average describes no
> hour in it. When the current hour is a quiet one, a target-scale move inside the action window is
> not a base case however aligned the dimensions are.

### G5. 8.29 — a reclaim is doctrine, and it is now a coin flip

`STOP_RUN_RECLAIM` reads 5 promoted, 5 invalidated, 7 expired, with gold carrying 15 of the 17 rows
and NQ none. The word "reclaim" appears in the prose only as a precondition that ARMS the trap and
squeeze archetypes (`trader_expert.md:652`, `:655`, `:679`; `market_macro.md:163`, `:166`, `:190`),
never with a failure rate.

*Target:* `skills/{gc,es,nq}/trader_expert.md`, archetype D preconditions near `:652`.

> PROPOSAL (evidence label: *measured*, ledger 8.29). A stop run that reclaims its level is a
> precondition, not a conclusion. Measured over its first weeks the pattern promoted and invalidated
> at about the same rate, and on the index products it has effectively never resolved, so it arms
> the archetype and still needs its confirming trigger before it carries conviction.

### G6. 8.28 + the unnumbered GC off-RTH entry — "activity" is ambiguous by three orders of magnitude

GC's live chain is 11 expiration roots and about 2,444 strikes; quote traffic runs about 9,000/s
against about 4 option trades/s, and off-RTH the quotes stay dense while the trades effectively
stop. `options_flow.md` reasons about activity and UOA throughout and never says which of the two
it means. `grep -in "quote traffic\|quotes\|per second" skills/` returns no matches.

*Target:* `skills/{gc,es,nq}/options_flow.md` near the freshness caveat at `:185-195`, and
`skills/specialists/options.md` near `:88-99`.

> PROPOSAL (evidence label: *measured*, ledger 8.28). Say which activity you mean. The chain
> publishes roughly three orders of magnitude more quote updates than option trades, and outside the
> cash session the quotes stay dense while the trades effectively stop. A busy surface is therefore
> not evidence that anyone traded: read positioning off open interest and off trades, and read the
> quote stream only as the map that positions them.

### G7. 8.44 — the plan is a 1:1 race inside one hour's noise

Measured, the constructed stop sits at 0.65 to 0.80 of an hourly ATR with T1 the same distance the
other way, and T1 came before the stop on 51%. The prose carries no risk-reward doctrine at all
(`grep -in "risk-reward\|R multiple"` returns only tick-cap and ATR-filter lines) and at `:206`
explicitly forbids an ATR-multiple stop, which is a second-order contradiction with the shipped
geometry worth naming to the operator even though it is a code fact rather than a prose one.

*Target:* `skills/{gc,es,nq}/trader_expert.md`, GATE 6 near `:530-545`.

> PROPOSAL (evidence label: *measured*, ledger 8.44). A first target the same distance from entry as
> the stop is a coin flip with costs. Measured, plans built that way reached T1 before the stop
> about half the time, which is not an edge. Place T1 at a level the tape has a reason to reach, and
> if the nearest such level is no further than the stop, the trigger is not worth taking.

### G8. 8.45 — the ladder stops short of where the tape goes

On the 14 signals that reached T3 the tape ran a median 5.8 R past it, 10 of 14 by 3 R or more, and
the brief had already named a reachable level beyond T3 on five of them. Key-level candidates beyond
entry on the signal side were reached 41% of the time against 31% for ATR multiples and 19% for
prior-day levels. `trader_expert.md:543-545` already says to extend rather than truncate, so this is
a strengthening, not a new rule, and it names the source that measured best.

*Target:* `skills/{gc,es,nq}/trader_expert.md`, GATE 6 LADDER at `:543-545`.

> PROPOSAL (evidence label: *measured*, ledger 8.45). When a trade works it usually runs well past
> T3, so place a rung there rather than closing the ladder at three. Measured, the levels the brief
> itself names were reached materially more often than volatility multiples or prior-day levels, so
> source the far rungs from the key-level list in the path, not from an ATR multiple.

### G9. 8.14 + 8.12 — delta has no scale in the prose

The model is asked whether flow is strong and is shown per-timeframe delta with no anchor for what
large means on this product. Measured, aggressor delta starts agreeing with price at about 1.5x the
product's own median 30-minute absolute delta (GC 128, ES 278, NQ 180) and then stops improving,
and ES needs about 5x its own median before the relationship holds. The window medians themselves
are small (5m: GC 41 / ES 99 / NQ 65).

*Target:* `skills/specialists/cumulative_delta.md` near `:41-51`, per-product via a new
`{{token}}` in `prompt_builder.py` rather than a hardcoded number, since 8.27 is the standing rule
against carrying a constant across products.

> PROPOSAL (evidence label: *measured*, ledger 8.12, 8.14). Delta only starts agreeing with price
> once it is well above what this product carries in a normal window, and the effect saturates
> rather than scaling: past roughly one and a half times the typical thirty-minute magnitude the
> agreement stops improving. Read a delta reading against this product's own normal, never against
> another instrument's, and treat a merely above-average reading as no evidence at all.

### G10. 8.31 — the standing bias is weighted as directional and is not

`<bias_status>` is the single most important discipline in the signal prompt (`trader_expert.md:7`,
`:1044`). Measured, the bias ledger's conviction score does not order forward outcomes: gold's top
band produced 85.7% with and 85.7% against, so the score reads volatility rather than direction,
and Nasdaq inverts.

*Target:* `skills/{gc,es,nq}/trader_expert.md` near `:306-313`.

> PROPOSAL (evidence label: *measured*, ledger 8.31). Treat the standing bias as a filter on what you
> may act on, not as evidence for the direction. Its conviction number tracked how much the market
> moved rather than which way it moved, so a high-conviction standing bias means expect activity, not
> expect this side.

### G11. 8.35E — the outcome record is a 44.6% first-leg rate

157 resolved pairs reach a target first against a roughly 1R stop 44.6% of the time, and three of
four unread stored streams show no forward edge while our own signals raced at 0.352. This is the
closest thing in the record to a house base rate.

*Target:* candidate for the historical-context block in
`skills/{gc,es,nq}/trader_expert.md:1027-1035`. **Weak recommendation.** The three record defects
named in 8.35E (`signal_code` colliding across products on 20% of rows, 13 signals recording
TARGET_HIT after STOP_HIT, `target_index` reaching 4 on a three-rung ladder) mean the 44.6% is not
yet a number to put in a prompt. Raise the defects; hold the sentence.

### G12. 8.15 + 8.17 — the sweep label means different things on different products

Emitted ES sweeps are 19% one-sided at a median delta ratio of 0.10 against gold's 91% and 0.88, so
on the index products the label frequently marks ambient churn reaching burst volume at one price.
8.22 explains the mechanism (the one-minute proxy is 28% low on ES, so the band fires at p81). 8.17
is the mirror: a level HOLDING against a large print in trend is rare enough that the co-occurrence
should not be treated as a routine read.

*Target:* `skills/{gc,es,nq}/trader_expert.md` Step B near `:838-844`, per-product.

> PROPOSAL (evidence label: *measured*, ledger 8.15, 8.22). A sweep label means a volume threshold
> was crossed at one price, not that one side did the crossing. On the index products most labelled
> sweeps are close to two-sided, so check the one-sidedness of the print before reading a sweep as
> aggression; on gold the label is usually what it looks like.

### G13. 8.3 — the rejection-over-hold ranking never reaches the brief or signal register

`grep -n "REJECTED" skills/gc/` returns nothing in the three product files. The verdict vocabulary
lives only in `liquidity.md`, so the brief and signal prose can name a HELD level and has no word
for the stronger case.

*Target:* `skills/{gc,es,nq}/trader_expert.md` near `:801-803` (S3 trap).

> PROPOSAL (evidence label: *convention*, ledger 8.3). A level that was broken and then rejected is
> stronger reversal evidence than a level that simply held: the hold shows demand was sufficient,
> the rejection shows it was in surplus. Weight a REJECTED verdict above a HELD one when both are in
> play.

### G14. 8.6, 8.25, 8.27, 8.43 — the calibration half of four otherwise-taught entries

Each is taught in substance and missing one measured anchor. Grouped because each is a clause, not
a paragraph, and none changes a read on its own.

- **8.6:** "near" means reachable inside about thirty minutes, which is what makes an unreachable
  level a location rather than a target. Target `skills/specialists/liquidity.md:136-142`.
- **8.25:** on an index product, a tracker that starts cold overnight is 10 to 20 hours from
  warm-up, so WARMING_UP is a structural overnight condition and not a transient to wait out.
  Target `skills/specialists/svi.md:28-39`.
- **8.27:** the per-product warning at `svi.md:100-105` should extend to conviction and tier
  language, since ES's p90 conviction is 1.9x GC's.
- **8.43:** a thesis re-emitted is not a stale thesis. Repeats reached T1 first on 70% against
  originals' 32%, and half of all signals carried a large print on the opposite side, which Step D
  already covers qualitatively at `:845-849`.

---

## 3. Contradictions

Ledger entries that refute a sentence the model is reading today. Both citations are against
`76d6847e`.

### C1. The options regime amplifies, and the ledger ruled it must not

| side | citation | text |
|---|---|---|
| ledger | `docs/market-dynamics-ledger.md:4930-4936` (8.9) | "The options regime call is literally the sign of one number, total gamma exposure. It is a climate reading with wide error bars, not a signal. The asymmetry ruled on follows directly: a mean-reversion regime fades continuation conviction, and a momentum regime gets NO mirror that adds conviction back." |
| prose | `skills/gc/market_macro.md:101` | "`regime==MEAN_REVERSION` (GEX>0) *dampens* conviction, `regime==MOMENTUM` (GEX<0) *amplifies*." |
| prose | `skills/gc/options_flow.md:9` | MOMENTUM is a "continuation tailwind. AMPLIFY." |
| prose | `skills/gc/options_flow.md:99` | "Options AGREES with flow -> amplify conviction one notch." |
| prose | `skills/gc/options_flow.md:200` | "MOMENTUM amplifies, MEAN_REVERSION dampens." |
| prose | `skills/gc/market_macro.md:841` | "GEX negative (MOMENTUM) -> trending / amplified moves (CONTINUATION tailwind)." |

Mirrored in the ES and NQ forks. This is the largest doctrinal disagreement found: the ledger's
ruling is that the instrument is accurate enough to warn and not accurate enough to encourage, and
five live sentences instruct the model to let it encourage. It is also the entry with the widest
blast radius on GC specifically, because 8.10 says GC's chain is the thinnest of the three and GC's
own `{{opt_root_note}}` already carries a reliability discount (`prompt_builder.py:175`) that the
amplify rule then spends.

**Operator decision, not mine:** either the prose loses the amplify half, or the ledger's asymmetry
is revisited. Both are doctrine.

### C2. Developing value area against session value area

| side | citation | text |
|---|---|---|
| ledger | `docs/market-dynamics-ledger.md:4901-4912` (8.7) | Once a session is mature, the session-anchored profile matters more than the rolling 120-minute developing window; the session profile is the market's memory of where value was built. |
| prose | `skills/gc/trader_expert.md:120` | "Read value off the **DEVELOPING** value area ... NOT the all-session VA. The session VA widens through the day and reads almost every intraday move as 'inside value', so it falsely manufactures Balance." |
| prose | `skills/specialists/volume_profile.md:62-69` | "THE ONE DOCTRINE YOU NEVER BREAK - Read your live bias off the DEVELOPING value area ... NEVER the all-session value area ... The session VA is CONTEXT only." |

The two are not reconcilable as written: one calls the session VA the memory, the other calls it
context only and names it as the source of a specific failure mode. Note the third fact that decides
how much this costs today: `skills/specialists/volume_profile.md:71-82` records that the developing
VA is DISABLED by default in production, so the WEAK-Balance session-VA fallback is the normal
regime. The prose's preferred instrument is the one that usually is not there.

### C3. Reverse direction: 8.10's own premise is stale against the prose

| side | citation | text |
|---|---|---|
| ledger | `docs/market-dynamics-ledger.md:4942` (8.10) | "The GC chain carries monthly expiries only and is thin, so its walls move slowly." |
| prose | `skills/gc/market_macro.md:37`, `:859`; `skills/gc/trader_expert.md:1034`; `skills/gc/options_flow.md:78`, `:187` | "OG monthlies **+ weeklies** via Rithmic/NATS", live since 2026-06-04 |
| ledger | `docs/market-dynamics-ledger.md:5810` (8.28) | 11 GC expiration roots streaming, about 2,444 strikes, measured 2026-08-31 |

Reported for completeness because the staleness runs the other way: the prose is right and the
ledger entry is out of date. 8.10's *conclusion* (weight GC's options dimension below ES and NQ)
survives on its other leg, which is the vanna/charm absence on the Rithmic path, and that leg is a
gap in the prose (G6's neighbour; `grep -in "vanna\|charm" skills/` returns no matches). The
ledger's premise should be corrected by whoever owns that entry.

---

## 4. Could not settle

1. **Whether a feed-age field is rendered into any prompt.** G1's proposed sentence names one. I
   established that no skill file mentions feed age
   (`grep -in "feed age\|feed_age\|stale feed\|last_tick\|latency"` over `skills/` returns no
   matches), which is enough for the gap verdict, but not whether `mech_inputs.py` or
   `context_engine.py` puts such a field in front of the model. Reading those is leg A-trader's
   scope and I stayed out of it. If nothing renders it, G1 is a code change with a prose change
   behind it, not a prose change.

2. **Whether the ledger entries have been superseded by another session's appends.** The spec warns
   the working tree is shared and the ledger is being appended to. Every citation here is against
   `76d6847e` and I did not re-read the working copy, so an entry amended today would not show up.

3. **The exact ES and NQ line numbers for every citation.** Fork parity for each verdict was
   established by grepping all of `skills/` rather than by reading two large diffs (the gc-to-es
   diff alone is 35.7 KB), on the token discipline the spec sets. Where the offset is known it is
   given (for example `trader_expert.md:868` GC against `:872` on ES and NQ, and the follow-through
   thresholds at `:837` GC against `:841`). Others are cited GC-only and will be a few lines off in
   the other forks.

4. **Whether 8.34's Nasdaq half is separable from 8.31.** Both say a promoted NQ read has gone the
   other way (43 of 107 in 8.34; the ledger conviction inverting on Nasdaq in 8.31). I judged them
   the same warning for prompt purposes and carried it under G10 rather than proposing two
   sentences, but they are measured on different populations and someone closer to the detector work
   may want them separated.

5. **8.46 has no prose home and I did not invent one.** It measures the reference LLM as having no
   directional edge over the mech synthesizer. That bears on what the LLM is brought back to author
   at all, which is the spec's OPEN 1 and the operator's call; it is not a fact about the market
   that a skill file can teach, so it is reported here and left there.
