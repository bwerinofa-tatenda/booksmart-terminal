# Adversarial doctrine review: 2026-08-04

> **This review was run against the FIRST DRAFT**, whose chapters are now in
> `chapters/archive-v1/`. **Every "Part N" below means the old Part N**: old Part 2 was Timing, old
> Part 4 was Positioning, old Part 6 was Scenarios. The current manual renumbered everything.
>
> Its findings were applied to the first draft and **carried forward into the current chapters**,
> including all five corrections that could have cost money. **The current chapter set has not been
> reviewed.** That review is still outstanding.

**Five reviewers, fresh context, Opus 5 `xhigh`, split so no reviewer graded a chapter whose
reasoning it depended on.** All five reported. ~95 findings, 14 blocks-trading.

Every finding marked **VERIFIED** was re-checked against the code or source in the consolidating
session, with the command recorded. Claims not independently re-checked are **REPORTED**. Two
reviewer claims were **REFUTED**: §6.

---

## 0. The headline

**The manual has no TESTED directional edge. It never did.** Its anchor claim: the value-area edge
fade, C-021, the basis of Card 1 and the sentence "the only card where both the signature and the
direction have been measured": does not survive its own source's caveat. Neither does the delta
thrust (C-022) that the manual treats as the interesting counterweight.

What survives measurement is **timing** (Part 2), **risk geometry** (C-023), and a set of **killed**
claims. Those are real and they are worth the manual. But the spine has to be rebuilt around them
rather than around a directional edge that is not there.

---

## 1. Why the anchor claim collapses

*Reviewers 2, 3 and 4 converged on this independently, by three different routes.* **VERIFIED.**

### 1a. The effect size is double-counted

`signal-lab-research-sprint.md:330-361`. `T3_value_fade` and `T3_value_break` are the **same firings**
(294 GC / 451 ES / 408 NQ) scored from opposite sides. Their edges sum to 100.0 / 99.6 / 100.0: they
are complementary by construction. So "GC +15.0, ES +8.2, NQ +3.4 percentage points" is each number
minus its own complement. The effect above chance is **half of each**: +7.5 / +3.9 / +1.7.

### 1b. Two of three fail the manual's own significance test

| | edge | nominal N | 2SE | interval |
|---|---|---|---|---|
| GC | 57.5% | 294 | ±5.83 | [51.7, 63.3]: excludes 50, barely |
| ES | 53.9% | 451 | ±4.71 | [49.2, 58.6]: **includes 50** |
| NQ | 51.7% | 408 | ±4.95 | [46.8, 56.6]: **includes 50** |

This is the identical test the register uses to **kill** C-036 ("both intervals include 50% … the
manual may **not** say the open is a trap").

### 1c. And the third fails once the source's own effective-N caveat is applied

`signal-lab-research-sprint.md:509-513`, `MEASURED`, stated in bold as *"load-bearing enough to
restate the headline"*:

> "the events are ~10 min apart against 4h/8h horizons (~24× window overlap) and cluster into a few
> dozen distinct excursion episodes, so the *effective* n per product is **in the tens, not the
> hundreds**… ES and NQ are near-duplicate equity-index tapes, so 'all three products' is closer to
> **two** independent sign observations."

At an effective n in the tens, 2SE is roughly **±18pp**, not ±5.8. **GC's 57.5% ± 18 includes 50.**

*Scope note, stated because it is an inference and not a quotation:* the caveat is written about the
neighbouring WP6-a placement table (n = 472/325/430), not about T3 literally. It transfers because
both are built on ~10-minute slots with 4-hour forward windows on the same three tapes: the
overlap arithmetic is identical. Treat that transfer as the reason, not as the source's own words.

### 1d. Three further defects on the same claim

- The source's explicit warning is nowhere in the manual: *"~53% is not by itself a tradeable edge …
  it is not a licence to trade the raw condition"* (`:387-390`), repeated in
  `value-area-trigger-spec.md:22-31`.
- **`edge` was measured with no stop**. MFE > MAE at any point over 4h. Ch08 then wraps it in a
  mandatory stop rule. Imposing a stop on this condition is untested and can invert it.
- The measured horizon is **4 hours**; the manual's trade horizon is 30 min – 3 h and the card never
  states either. Coverage is at or below its null on all three (7/18, 8/15, 6/17 vs nulls 7.4, 9.8,
  8.0). *"The trigger does not find the operator's marks."*

**C-022 (delta thrust) fails identically**: NQ 43.9% (N=187, ±7.3), ES 45.5% (N=145, ±8.3), GC 46.9%
(N=143, ±8.4): every interval includes 50, before the same effective-N correction. And it has the
same paired construction, with a **larger** gap than the value-area fade on two products (NQ +12.2 vs
+3.4, ES +9.0 vs +8.2). The manual bills one as its strongest edge and the other as a problem to
explain away.

---

## 2. Errors that would cost money on the next trade

### E1. Every killzone ET label is the WINTER conversion. The NY windows are an hour early right now. **VERIFIED**

`killzones.pine:58`. `KZ_TZ = "Etc/GMT-2"`, fixed UTC+2, no DST. NY4 = `15:50–16:20 CAT` (`:35`) =
13:50–14:20 UTC = **09:50–10:20 EDT**. The manual prints 08:50–09:20 ET, the EST conversion. Today is
EDT.

The measurement settles it decisively:

| | manual's label (EST) | true label (EDT) |
|---|---|---|
| constituent 15m buckets | 08:30 = **0.64**, 09:15 = **0.79** | 09:45 = **2.92**, 10:00 = **2.97** |
| mean | 0.72 | **2.945** |
| NY4's graded value | 2.95× | **2.95×** |

`02-timing.md:184` calls NY4 "the genuinely good one" and sends the trader to a **0.64–0.79× dead
zone**. Downstream: the open "hole" is NY3→NY4 not NY4→NY5; NY2 is wrong by ~2h in summer not 3;
C-027 and C-029.

### E2. The LLM is IN the signal path. Part 9 says it is out. **VERIFIED**

`brief_mode` gates the brief/directive only: its occurrences run 1047 → 2490 with nothing between,
and `generate_signal` spans 1401 → 2000.

- `orchestrator.py:1581`. `_generate_text_with_fallback(..., generation_type="Signal")`, unconditional.
- `:1601` → `_parse_signal_response` → `:3626` `signal["bias_reasoning"] = text`. **Card prose is raw
  model output.**
- `config.py:243`. `Signal_veto_enabled: bool = True`. There is a model veto, on by default.

Part 9 tells the trader to discount model judgement that is present, in the one chapter the manual
instructs them to trust for live state.

### E3. Signals carry a stop with no measured basis that passes the manual's own R test by construction. **VERIFIED**

`_fill_mechanical_trade_plan` (`:3707`) ← `:3623` `_parse_signal_response` ← `:1601`. Downstream of
the LLM call E2 shows always runs. Guard `if signal.get("stop_loss") is None` (`:3749`); stop =
`1.5 × atr` (`:3750`, `_ATR_STOP_MULTIPLE` `:3704`); `atr` = `ladder["15m"]["range_points"]`. **One
15-minute window** (`:3722`); targets `1.5 / 3.0 / 4.5 × atr` (`:3705`).

**T1 = 1.5 × atr and stop = 1.5 × atr, so R = 1.000 exactly.** Any signal carrying the placeholder
auto-passes §8.4's `R ≥ 1` check, so passing tells the trader nothing. The manual says "assume every
signal reaches you without a stop"; the real hazard is the inverse.

### E4. `VALUE_ACCEPT` is not an acceptance detector, and reading it as one inverts Card 1. **VERIFIED**

`bias_tracker.py:606-625`. `_eval_value_accept` returns `price > value_area_high` (ABOVE) or
`price < value_area_low` (BELOW). No time, no volume, no shelf. It is not a detector at all: it is a
directive activation **token** (`mech_directive.py:909-938`, own comment: "documentary alias"), and
`mech_inputs.py:80-82` records that the synthesizer never emits a `VALUE_REJECT` token.

Card 1's *entry* is a fade of price outside value. Card 1's *invalidation* is acceptance outside
value. `VALUE_ACCEPT:ABOVE@VAH` fires on **exactly the entry condition**. Same observable, opposite
meanings.

### E5: §3.2 archetype A states the direction backwards. **REPORTED**

`03-context.md:84, 102-104`. "If the counter-move fails the next session, **the original move
resumes**." The operator's source (`sources/cpc/01-context-daily-candle.md:9`): after a bearish
reversal candle in a bull trend, *"if bulls fail to take control of the next session the move down
will be massive."* The counter-move is the **bulls** (prior-trend direction); its failure runs the
**reversal candle's** direction. "The original move resumes" inverts it. A trader waits for the
bounce to fail and buys the resumption, into the move the operator says is massive to the downside.

---

## 3. The framework contradicts the running code

**VERIFIED.** `src/booksmart/ai/specialists/fusion.py:46-84`:

- **FIVE dimensions, not six.** `_DIM_OF_KEY` has four keys + flow. The code's own comment:
  *"absorption-at-levels is NOT an independent dimension … Presenting it as a sixth votable row would
  invite the brain to double-count a dimension the code cannot represent."* §1.5 prints it as an
  independent row and §5.7 tells the reader to add it as a fresh vote.
- **The flow collapse is a duo.** Legend: `1. FLOW (collinear -> ONE vote): delta + svi`.
  `grep program|buysell fusion.py` → zero hits.
- **The third leg is not a signed-volume transform.** `buysell-program.md:22-26`: OFI is *"book
  pressure … ***not* executed aggression**. You are NOT the Cumulative Delta specialist; you do not
  read CVD."* §1.5's stated *reason* for the collinearity rule is wrong, and its proposed
  falsification test would likely return a low correlation and be read as **killing** a correct rule
  : licensing the triple-count.
- **§5.7's vote table counts two dimensions that do not exist** (`price/displacement`,
  `participation`). Under the framework the manual claims to apply, the A+ setup is **N = 1 (Flow)
  observed on one bar**, not 3.

Also **VERIFIED**: `signal-lab-research-sprint.md:252`. `Level_outcome` is **UNKNOWN on 100% of
rows** (35 GC / 5 ES / 9 NQ), and absorption rows appear in 34/861 GC, 4/1002 ES, 9/1015 NQ slots.
§5.5's HELD/BROKEN table cannot be resolved from the system at all.

---

## 4. Verified corrections of fact

| # | Where | Manual says | Code/source says |
|---|---|---|---|
| 1 | §4.2 whole section | "the value area you are looking at is **the wrong one**" | **Inverted.** The measured trigger reads `value_area_high`/`value_area_low`: the **session** VA (`value-area-trigger-spec.md:70-83`); the developing fields "were null in the sampled slot". C-021 was measured **on** the live surface. Switching to the developing VA is the *untested* change. The wire event carries no `developing_*` field, so flipping the flag would not put it on screen. |
| 2 | §4.1 `04-positioning.md:16` | POC is "a magnet. The default first target." | `volume-profile.md:297-301` TRAP-1, "the #1 documented failure": *"'POC is always a magnet' is **CULLED folklore**. I retain only the balance-conditional form."* On a trend day the POC migrates away. |
| 3 | §4.1 `:19` | LVN is "a bad place to put a target" | `volume-profile.md:342` T5: *"LVN = fast-traverse gap … (**target**, not a fade level)."* Direct inversion of the cited doctrine. |
| 4 | §3.1 `03-context.md:31` | `QUIET` + `TRENDING` = "the easiest thing to hold" | **Structurally unreachable.** Range ≥ \|displacement\| by construction (`vol_regime.py:11-12`), and `elevated ≤ trend` at every window ≤ 30m on all three products. The chapter recommends a cell that cannot occur. |
| 5 | §8.4 `08-risk.md:93-96` | "the emission gate applies an R threshold; **R ≥ 1 passes**" | R is score component **P2** in a signed sum; `r >= rr_ok_threshold` → `p2 = 0.0`. The *absence of a penalty* (`emission.py:499-508`). Hard gates are H1–H4 and B1 only. **Sub-1R signals emit.** Floor moved 2.0 → **2.5** (`:156`). |
| 6 | §8.3 `08-risk.md:87` | HIGH "was not part of that comparison" | It was: **HIGH 31.6%** invalidated (13/6) vs MEDIUM 77.9% (23/81), LOW 80.4% (9/37). `Work-inventory.md:1268-1270`. ~46pp gap, ~4 SE. The chapter withholds the one tier result that survives. |
| 7 | Card 9 `06-scenarios.md:388` | "ES **or NQ** at 16:00 ET. The largest volume bar of the day." | False for NQ: 16:00 = **3.34×** vs 09:30 = **3.67×**. Every body number (5.90, 1.55, 0.63) is ES-only, unlabelled. |
| 8 | §9.2 `09-...:52` | "`KILLZONES` appears **nowhere** in `src/`" | It appears at `killzones.pine:4` and `:116`. The chapter dropped its source's exception clause, then hands the reader a grep that returns hits and says "if it returns nothing, the default stands." |
| 9 | §2.6 / §9.2 | Pine boxes "sit an hour away from the events they were drawn for" | `findings/timing-provenance.md:170-176`, headed **"CORRECTED. Do not re-anchor it"**, retracted this. The manual repeats its source's withdrawn claim. (Compatible with E1: the CAT *design* was intentional; the manual's *ET labels* used winter offsets.) |
| 10 | §4.5 `04-positioning.md:166-180` | clusterer "5 seconds and **0.20**", "**50**-contract floor" | GC-only. ES = 0.50 / **400**, NQ = 1.00 / **150**. Trap 3 says the 0.00 floor bites "in thin Asian hours": on ES the floor is **8×** larger and bites well into normal hours. |
| 11 | §4.5 whole section | "Lead with the cluster, not the individual print" | `meta_order_*` reaches **no trader surface**: repo-wide grep across `frontend/src/**/*.{ts,tsx}` returns no files. The wire event carries price/volume/side/threshold/trade_id only. The section's whole thesis rests on a field the trader cannot see. |
| 12 | §5.3 | delta thrust is "the tail of the distribution", "extreme" | It is **p75**: top quartile, firing in 19.6/15.4/17.9% of slots. One bar in six. A trader who supplies p95 keeps initiating across p75–p95, exactly where the negative was measured. The source hands over `dr_p75` = NQ 15.9 / ES 33.9 / GC 6.3; the manual prints none. |
| 13 | §3.7 `03-context.md:245` | "No regime-transition events exist in the system" | The detector exists (`signals/regime_transitions.py`), is wired (`main.py:5845`), has a frontend event type, and is **switched off** (`config.py:320`). "Does not exist" and "is disabled" are different claims. |
| 14 | §3.4 `03-context.md:157-160` | session-share table | Drops the **SYDNEY** row (ES 2.5 / NQ 5.5 / GC 7.5), so columns sum to 97.4 / 94.6 / 92.6. "Gold does half its business outside New York" is only right because Sydney is silently included. |
| 15 | ch01 §1.5 / ch05 §5.1 | close delivers "half the movement per unit of volume" | Against a normal bar 16:00 ET is 1.55/5.90 = **0.26×**. A quarter. "Half" is true only vs the *open*. |
| 16 | Part 9 header | "checked … **and inspecting the running containers**" | Parts 3 and 4 say the same day that the container check was impossible (engine down); C-037 records the `2>/dev/null` failure. Part 9 claims a verification the rest of the manual says did not happen. |

---

## 5. Structural gaps: absent from the manual entirely

Zero occurrences across `chapters/` of **slippage**, **halt**, **outage**, **disconnect**, **front month**.

- **No feed-outage policy** on a system measured at **68–74% tick-feed uptime**, 299 reconnects
  (`rithmic-gateway-incident-report-2026-07-27.md:182`). Every card's invalidation is a screen
  observation needing a live feed. §8.6 says "place your own stop" without saying whether it is
  resting at the broker or mental. A ~1-in-3 event has no rule.
- **No CME halt / gap rule.** The daily maintenance break is **17:00–18:00 ET**
  (`killzones/scheduler.py:138`; the timing study uses it as its timezone control at
  `findings/timing-study-2026-08-04.md:15`). Card 2's horizon is 1–4h, so a late-afternoon entry runs
  into it; Card 9 puts the trader at 16:00 ET by name, an hour ahead of it. No stop is honoured while
  the market is closed and the 18:00 reopen can gap through it.

  > **Erratum, 2026-08-04.** This bullet originally read "16:00–17:00 ET". The equity *cash* close,
  > not the futures halt. Caught by the correction agent against three in-repo sources, one of them
  > this manual's own findings file. It was a money-losing error inside the section listing
  > money-losing errors, and it is recorded rather than quietly fixed, on the same principle the
  > register applies to killed claims.
- **No slippage.** Every R at §8.4 is on quoted prices, in the two windows the manual recommends and
  separately measures as thin or fast.
- **No contract roll.** The working tree carries a manual `RITHMIC_CONTRACT_OVERRIDE: "GCZ6:COMEX"`
  repointed 2026-08-03 after GCQ6's tape died; ES/NQ hit the same exposure in September.
- **No daily-loss-limit slot in §A**, though §8.5 says set it "before the session" and D8 checks it.

**Unexecutable rules** (a gate whose own source says it is unquantified): "the last several bars"
(§8.1, the one non-negotiable rule, and it has two legal readings differing 3–5×); "delta at an
extreme" (C7/D4, Card 8 admits the boundary "is not quantified in this manual"); "acceptance/holds"
on Cards 2, 3, 4, 12, where invalidation and stop are the same observation; A3–A5 regime states with
no window and no thresholds printed anywhere.

---

## 6. Reviewer claims refuted

**R5's "Part 8 is the strongest chapter … the placeholder cannot be reached without an LLM signal
generation, which supports §9.3."** Self-contradictory. R5's own finding #1 proves the LLM signal
path runs unconditionally. The placeholder *is* reachable (E3); §9.3 is wrong, not supported.

**R2's mean-vs-median objection on `08-risk.md:7-8`** is technically right but is the *source's*
framing (`work-inventory.md:1250-1258`), not the chapter's error. Downgraded to a one-clause caveat.

---

## 7. Live-system state (not a manual finding)

**`docker-compose.yml` sets `AI_SPECIALIST_ENABLED: "true"` on all three services** (lines 14, 59,
96): an **uncommitted** working-tree change, +22 lines, dated today. Its comment says `51ce0ab`
darkened the specialist cycles and that no bias meant every slot skipped, nothing emitted on any
product since 2026-07-30 14:50Z. `main.py:5044-5062` confirms the mechanism: the live loop reads
`get_live_specialist_bias()` and `continue`s **before** signal generation. Specialists off is a total
emission blackout, not a loss of commentary.

**Not touched**: a concurrent session owns that file and this looks like a fix in progress. Runtime
state remains **unknown**: the Docker engine is still returning 500s.

Trap repeating: `docker ps … | head` returned **exit 0** with the engine dead. The 500 was visible
only because stderr was not suppressed.
