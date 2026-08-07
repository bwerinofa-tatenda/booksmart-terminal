# Trader manual: resume state

> ## ⚠ v2 IS IN PROGRESS: read `PLAN-v2-restructure.md` first
>
> The operator reframed the whole effort on 2026-08-04: every source he supplied is **direction, not
> instruction**, CPC is "just a framework" and must not be the spine, the reader is a trader whose
> English is a third language, and **no chapter may reference code**. Everything below this block
> describes **v1** and is retained for history.
>
> **v2 chapter set is COMPLETE: all eleven, and it is now `chapters/` itself.** The `v2-` prefix
> was dropped and the first draft moved to `chapters/archive-v1/` (see `archive-v1-NOTE.md` for the
> seven things that changed). `README.md` was rewritten to match. Part 0 how to read, 1 how
> price moves, 2 reading the state, 3 where you are in time, 4 who is in the market, 5 markers and
> what they mean when, 6 building a trade idea, 7 worked scenarios, 8 getting in/managing/getting
> out, 9 risk and survival, 10 using the terminal. **The first draft is archived, not deleted.**
>
> **New measurements this session:**
> - `findings/noise-band-by-timeframe-2026-08-04.md` (C-053): the stop floor, at the timeframe the
>   trade lives on.
> - `findings/opportunity-by-hour-2026-08-04.md`: overturns v1's dead-time verdict; opportunity is
>   range, not volume.
> - `findings/forward-paths-baseline-2026-08-04.md`: **`research.forward_paths` (214,462 rows) now
>   exists in the production DB, in its own `research` schema, safe to drop.** Random-entry baseline
>   at 1R: **40-43% win**, first-touch resolved. That is the bar every Part 7 scenario must beat.
>
> **Claims registered 2026-08-04:** C-053 (noise band), **C-054** (opportunity by hour. The claim
> that overturns v1's dead-time verdict), **C-055** (the random-entry baseline; closes the register's
> "no outcome measure exists" gap), **C-056** (the overnight R advantage, deliberately
> `MEASURED. NOT ESTABLISHED` because it is gross of costs).
>
> **ALL FOUR RUNNABLE STUDIES ARE DONE (2026-08-04, after the operator ran `wsl --shutdown`).**
> Claims **C-057 to C-061** registered. Parts 3, 5 and 8 updated in place.
> 1. ~~Markers vs the baseline~~ **DONE. NULL** (C-058). Pre-registered first. Gold +2.6/+2.9pp
>    against a cluster-robust ±10.7/±9.5. **The deciding fact was clustering**: 347 gold events span
>    **23 days**, 311 of 346 consecutive pairs inside one 3h window. The pre-registered power table
>    was optimistic by 2× because it used raw event counts. ES/NQ lost 82-89% and 41-56% of events
>    to the complete-window filter and could never have answered.
> 2. ~~Partial-at-1R vs all-out~~ **DONE** (C-059). Difference **−0.006R ± 0.004**: and **scaling
>    out RAISES variance in every cell**, which corrects §8.7's stated rationale.
> 3. ~~Overnight into New York~~ **DONE. NULL** (C-061). All three inside their bands once the
>    period's drift is accounted for. The chance baseline is 51.9/49.3/51.6%, **not 50%**.
> 4. ~~Costs~~ **CLOSED BY OPERATOR RULING** (C-057): assume zero, **no fill history exists**, so
>    slippage is permanently unmeasurable backwards. Replaced by **quoted spread by hour** (C-060),
>    which **rescued C-056 from its main objection**: the overnight advantage costs only ~1/20th of
>    itself to access. The surviving objection is **size, not spread**: ES top-of-book depth falls
>    44 → 9 contracts overnight.
>
> ---
>
> ## 2026-08-05: CPC interview done, journal mined, framework mining applied
>
> **The CPC interview is COMPLETE**, all three blocks. Two rulings were made and are now doctrine:
> **context outputs a state, not a direction** (Part 6.2), and **there are two level types, thick and
> thin**, with one test to tell them apart. New source doc:
> `sources/cpc/cpc-vs-formalized-frameworks.md`.
>
> **The operator's Notion trade journal was mined.** 26 markdown files read in full, 18 of 201
> screenshots read. Result: `sources/operator-trade-journal-extract.md`. It leads with the decision
> procedure and the emotional record, per the operator's own correction, and **platform and tool
> references in the journal are explicitly historical and carry no weight** (his instruction: the
> journal predates BookSmart).
>
> **Framework mining pass done and APPLIED.** `sources/cpc/framework-mining.md` lists 14 borrows
> against 7 named gaps. Nine chapters were edited. The largest:
> - **Part 2.5 is new**, on what a range actually is. This was the operator's self-identified worst
>   read. Sections renumbered: old 2.5 to 2.10 are now 2.6 to 2.11.
> - **Part 5 now opens with effort against result** as one question with four markers as its cases,
>   and **5.12 is new** (clean versus unfinished endings). Old 5.12 and 5.13 are now 5.13 and 5.14.
> - **Part 6** gained the state-not-direction ruling, the three positioning horizons, the futures
>   before options ordering, a concrete confirmation standard, the two lists, and a **stated
>   disagreement with a named source** on whether the trigger matters.
> - **Part 8.9 gained a day-type condition on the time exit.** This is a safety change: the rule as
>   written is expensive on a trending day.
> - Parts 1, 3, 4, 7, 9 took smaller additions. Parts 0 and 10 unchanged.
>
> **All em dashes are now cleared from `chapters/` AND from the working docs** (this file,
> `PLAN-v2-restructure.md`, `README.md`, `STRUCTURE.md`, `claims-register.md`, `findings/`,
> `reviews/`), swept 2026-08-05. Roughly 400 instances. The sweep was scripted with a paired-dash
> to parentheses rule and a single-dash to colon or full stop rule, then spot-checked; if a sentence
> anywhere reads oddly, that is where to look.
>
> **Two files were deliberately left alone**: `sources/cpc/03-context-sr-analysis.md` and
> `04-context-weekly.md` are **verbatim Notion exports**. Editing punctuation inside a source
> transcription corrupts provenance, which costs more than the rule buys. Everything authored here,
> including the other `sources/` documents, is swept.
>
> ---
>
> ## 2026-08-05: THE v2 REVIEW GATE IS RUN AND APPLIED
>
> `reviews/v2-eleven-chapter-review-2026-08-05.md`. Seven reviewers in fresh context, none on a
> chapter it wrote, plus a **two-model council** on the one live-safety change. **Twenty-one findings
> applied across all eleven chapters, the register, and two findings documents.**
>
> **The most valuable single result was the council's, and it reframed the problem rather than
> answering it.** The Part 8.9 day-type exception fails **even when the day-type read is correct**,
> because it fires on a population enriched for being on the wrong side of the trend: the condition
> was day-scoped and the action position-blind. A stricter classifier could not have fixed it. It is
> now scoped to the position, applies only when the trade is in profit, and swaps the clock for a
> stop rather than authorising a hold.
>
> **Nine of the twenty-one findings landed on material written in the pass immediately before this
> one.** That is a result about the briefs: each reviewer was given the strongest form of the
> objection, including against the author, instead of a neutral prompt.
>
> **The register failure is the structural one.** Nineteen claims had entered the manual without
> entering the register, in the second consecutive pass where that happened. **C-062 to C-080** close
> it and name the three layers that were invisible: the borrowed frameworks with their sources, the
> operator's journal (**gold, 5m, 13 days**, now stated wherever it is used), and the doctrine the v2
> rewrite itself invented.
>
> **Corrections that reached source documents, not just chapters:** the forward-paths table title
> claimed 90th percentiles and prints medians (three figures in Part 8.6 rested on that and are
> gone); the scale-out variance argument was a non-sequitur in the chapter, in the finding **and** in
> C-059.
>
> **New gaps this review opened, cheapest first:** ES/NQ realised correlation (a risk rule depends on
> it and it has never been measured); the gamma-flip level's reliability; and the fact that **no
> volume threshold exists for any product**, which is wider than the ES/NQ gap previously logged.
>
> **New studies this pass generated**, in priority order, each one query against existing data:
> 1. ~~**Day type conditioning.**~~ **RUN 2026-08-05, see C-081.** It did not return a measured
>    horizon, so 8.9 stands unchanged and the operator's replacement trigger has not fired. Filed as
>    EXPLORATORY and underpowered on purpose. What it did settle: the day-type condition adds nothing
>    once the position is checked, and holding past three hours shows no measurable gain in any cell.
> 2. Range duration against the size of the move that follows, against the measured noise band.
> 3. Options condition against realised range and rotation count.
> 4. Pre-session imbalance against first-hour direction.
> 5. Clean versus unfinished session extremes, and what price does on the return. **Overlaps the
>    thick versus thin marker split already queued**, so run them together.
>
> Studies 1 and 5 also close the conditioning hole that made C-058 inconclusive.
>
> **Still outstanding:**
> 5. ~~The CPC interview~~ **DONE 2026-08-05.**
> 6. The terminal screen tour (Part 10), against the live interface once it settles.
> 7. ~~**A review gate on the complete v2 set.**~~ **RUN AND APPLIED 2026-08-05**, see above.
>    **The highest-value remaining item is now the day-type conditioning study (item 1 of the five),
>    because it is the one that would let Part 8.9 rest on a measurement instead of on a reframing.**
> 8. ~~**Git:** the manual is untracked.~~ **DONE.** `.gitignore:78` negates `docs/trader-manual/`
>    and the manual is committed.
> 9. Re-test gold's overnight *reversal* lean (−10.3pp against chance) with more days.
> 10. **178 journal screenshots still unread**, and the "diminishing returns" judgement recorded here
>     was WRONG. Five were read on 2026-08-05 and they produced three things the text pass could not:
>     **six trading days that have no text at all** (1, 2, 3, 6, 7, 9 October, which are also the days
>     carrying executed trades with entry and exit marks rather than trades declined), **per-trade
>     size**, which is the quantity the volume study says it cannot measure (C-084: threshold 20
>     contracts on gold, notable trades 80 to 190), and **C-083**, the contract-roll contamination,
>     found by comparing his gold bar volumes against our own published table. Finish the pass.
> 11. ~~**The em dash sweep of the working docs**~~ **DONE 2026-08-05.**
> 12. ~~**Two decisions waiting on the operator**~~ **BOTH SETTLED 2026-08-05:**
>     - **Part 6.6, the two lists: the GATE wins.** An objection you cannot answer means no trade, and
>       Part 9 sizes every trade that passes identically. The recorded half-size practice stays
>       visible in C-073 and in the chapter's evidence section so the departure is deliberate rather
>       than silent.
>     - **Part 8.9's three hours STANDS**, with its provenance stated in the text, and is replaced
>       when the day-type study returns a measured horizon.
> 13. ~~**THE LARGEST OPEN ITEM: C-083, the contract-roll contamination.**~~ **PARTLY CLOSED
>     2026-08-05, and the correction itself needed correcting. See the block below.** The stop floors
>     and Part 3.3 are rebuilt and committed. **The largest open item is now the C-055 / C-056
>     excursion rebuild.**
> 14. **A data-integrity oddity in C-024, noticed and not chased:** the HIGH tier is written as
>     "31.6% (13/6)", where the fraction cannot produce the percentage. The MEDIUM/LOW figures the
>     manual actually relies on are unaffected, but the HIGH row should be re-read from
>     `work-inventory.md:1268-1270` before it is ever quoted.
>
> **Research tables now in the `research` schema, safe to drop:** `forward_paths` (214,462),
> `ft_sample` (22,668), `ft_exit` (22,668), `marker_trades` (835).
>
> **Query gotcha worth keeping:** `percentile_cont` does **not** finish on `bbo_quotes` (2.5 GB
> hypertable on the 9p bind mount): two attempts killed at 5 and 10 minutes. The same question as a
> hash aggregate (`avg`, `count FILTER`) returns in **9.6 seconds**.
>
> ---
>
> ## 2026-08-05 (later): the stop floors and Part 3.3 rebuilt, and C-083's own arithmetic corrected
>
> `findings/stop-floors-rebuilt-2026-08-05.md`. Commits **`b04d549`** (floors) and **`9ba0d43`**
> (Part 3.3), both path-scoped to `docs/trader-manual/`.
>
> **The history plant cannot give the missing months back, and that question is now closed.**
> `ESM6`, `NQM6`, `GCJ6`, `GCG6` all return `rp_code 7`, reference data not available, in about
> 0.2 seconds, while a live `ESU6` control returned 9,850 bars through the identical code path. So
> research depth is capped at **the life of the contract now trading**, and truncating a study to
> front month makes its sample **smaller, not better**. The only defence is to back-fill a contract
> **before** it expires. ESU6 and NQU6 expire around 2026-09-18.
>
> **The verdict on the floors: they were not wrong, they were imprecise, and nobody said so.**
> Rebuilt on front-month bars with the completeness gate the published method uses, and with a
> session-clustered bootstrap band:
>
> | | session | published | rebuilt | 95% band | days |
> |---|---|---|---|---|---|
> | ES | New York | 17.75 | **15.50** | 13.25 to 18.25 | 31 |
> | ES | outside | 9.00 | **8.50** | 7.75 to 9.50 | 37 |
> | GC | New York | 11.80 | **11.60** | 10.50 to 13.20 | 31 |
> | GC | outside | 11.30 | **11.10** | 10.30 to 12.10 | 41 |
> | NQ | New York | 119.50 | **100.25** | 88.25 to 122.75 | 32 |
> | NQ | outside | 65.00 | **63.50** | 57.75 to 69.12 | 40 |
>
> **All six published floors sit inside the rebuilt bands, so not one was refuted.** The defect was
> printing "119.50" off 31 trading days. Every floor in the manual now carries a band and an
> instruction to round up rather than down.
>
> **The correction recorded in item 13 above was itself wrong**, and that is the transferable part.
> Its front-month floors (ES 14.75, NQ 97.00) were computed **without the completeness gate**, so it
> claimed the published numbers were 20% and 23% too wide when the faithful answer is 13% and 16%
> with the old values still inside the band. A correction filed in the same session as its discovery
> got its own arithmetic wrong and read as more alarming than the truth. **Reproducing the old method
> first** is what caught it: on pooled data it returned 17.63 / 11.80 / 11.30 / 119.00 / 64.75
> against the published figures, proving the deltas were attributable to the front-month filter
> alone.
>
> **Three things the rebuild found that the contamination pass had missed:**
> - **`GCM6` is a perfectly good front month from 2026-03-23 to 05-26 and every gold study was
>   throwing it away.** Gold's usable history is 18.7 weeks, not 8. GCQ6 took front on **05-27**, not
>   the 06-04 first recorded.
> - **Gold's floor is not a constant**: 30m New York by month runs 25.60 (Mar), 14.70, 12.05, 12.55,
>   10.10 (Jul). Pooling all 18.7 weeks gives 13.20, which is not a better number but an older one,
>   so all three products use a **matched 8-week window**.
> - The published "slightly super-diffusive short end" **was the contamination**. Front-month scaling
>   sits on the square root of time cleanly.
>
> **The front-month map now lives in the database**: `research.front_month` plus the
> `research.fm_bars` view. Join it, do not re-derive a window.
>
> **Also fixed, and it was already false before any of this:** Part 3.5 claimed gold's hour-to-hour
> spread was bigger than either index product's. On the manual's own published table it was the
> smallest (GC 3.30 against ES 3.52 and NQ 3.83). The paragraph now argues the point that is actually
> true and actually useful: gold's two **session** averages are nearly identical, so they give no
> warning that its **hours** differ threefold.
>
> **Now the largest open item: C-055 and C-056.** Both carry do-not-quote banners in the register.
> C-056 is arithmetic on the floors, and substituting only the new ones moves it from
> ES 0.86R / GC 0.92R / NQ 0.83R to roughly **0.98 / 0.93 / 0.99**, which nearly erases the shortfall
> the claim exists to describe. The rebuild needs `research.forward_paths` rebuilt on front-month
> bars, which **shrinks ES and NQ and roughly doubles gold**.
>
> **Still contaminated and un-re-measured:** C-023, C-036, C-058, C-059, C-081. And **C-057**
> (`README.md:72`, "Gold responds to 08:30 ET releases at 1.94× while ES manages 0.64×") was measured
> on the same bars, is not re-measured, and is not yet flagged.


**Updated:** 2026-08-05, after the stop floors and the Part 3.3 hourly table were rebuilt on
front-month data. The operator runs concurrent sessions on one working tree, so commit path-scoped
to `docs/trader-manual/` only.

---

## Complete

All ten chapters exist. `README.md` is the index.

| Artifact | Notes |
|---|---|
| `chapters/archive-v1/00`-`09` | All ten drafted. **Written directly in the main thread**, not by agents: the `manual-author` agents died on the session limit. **These are the first-draft files, now archived and banner-marked.** |
| `claims-register.md` | **80 claims (C-001…C-080)**, format spec, classes assigned. The gate. C-021/C-022 demoted; C-042-C-052 added by the first review; **C-062-C-080 added by the second**, covering the borrowed frameworks, the operator journal layer and the v2 rewrite's own doctrine. |
| `reviews/doctrine-review-2026-08-04.md` | The first adversarial review, five reviewers consolidated. **Applied in full: see below.** |
| `reviews/v2-eleven-chapter-review-2026-08-05.md` | **The v2 review gate.** Seven reviewers plus a two-model council. 21 findings, all applied. Records what was deliberately **not** applied. |
| `findings/timing-study-2026-08-04.md` | Measured: 143d ES, 141d NQ, 127d GC, three controls, the nulls. |
| `findings/timing-provenance.md` | Killzone forensics. §7 carries a struck recommendation: see below. |
| `findings/within-session-and-event-timing-STUDY-PENDING.md` | The operator's 2026-08-04 challenge, what it corrects, the pre-registered study. |
| `sources/cpc/` + `cpc-assessment.md` + `docs-sweep.md` | Unchanged from the first pass. |

---

## Outstanding, in priority order

0. ~~**The STE sweep: queued, not started.**~~ **DECLINED 2026-08-07, after a measured sample.**
   Operator ruling 2026-08-07 adopted ASD-STE100 Simplified Technical English as the house standard
   for every project. `PLAN-v2-restructure.md` §4 carries the ruling, the five house deviations and
   the measured gap. The `write-ste` skill carries the 53 rules, both dictionaries and
   `ste_check.py`.

   **The retrofit does not happen.** `ste-tense-sample-2026-08-07.md` rewrote 25 real complex tenses
   as tense-only changes. The result moved 565 words to 547, which is -3.19 percent. The operator
   read the sample and judged the existing prose already human-readable and clear. **The twelve
   chapters stand as written.**

   **The exemption covers the twelve chapters only.** A later ruling the same day put all open work
   under STE. That sweep covers this document, `PLAN-v2-restructure.md`, `STRUCTURE.md` and the
   manual `README.md`, because we still act on them. A chapter that we rewrite for another reason
   becomes compliant then. The rule that governs any such rewrite is this: simplify the sentence,
   never the claim. A hedge that reports real uncertainty is content, and the manual's value rests
   on saying plainly what nobody measured.

   **The measured gap, kept as a record rather than a workload.** Screened 2026-08-07: 1309 items.
   458 possible passives (some permitted by rule 3.6), 392 complex tenses (about 5 percent false
   positives, so near 373 real), 375 sentences over 25 words, 47 paragraphs over six sentences, 20
   phrasal verbs, 17 semicolons, and zero dash violations. Reproduce with:
   `python ~/.claude/skills/write-ste/references/ste_check.py --summary chapters/0*.md chapters/1*.md`

1. ~~**Adversarial doctrine review: not run.**~~ **RUN and APPLIED 2026-08-04.** Five reviewers in
   fresh context; findings consolidated in `reviews/doctrine-review-2026-08-04.md` and applied
   across every chapter, the register, `README.md` and `STRUCTURE.md`. Headline outcome: **the
   manual holds no established directional edge**. C-021 and C-022 were demoted to
   `MEASURED. NOT ESTABLISHED`, and five errors that could have cost money were corrected
   (killzone ET labels an hour early; the LLM **is** in the signal path; an unmarked placeholder
   stop; `VALUE_ACCEPT` is not an acceptance detector; archetype A's direction was inverted).

   **Follow-on work the review created, in priority order:**
   - Re-test the two demoted claims with a non-paired construction and an effective-N correction.
   - The take-profit research sprint (**no target in the manual has ever been measured**, C-052).
   - Item 3 below, which the review made more urgent rather than less.

2. **The within-session / event study: designed and blocked.** Docker engine wedged (500s, host
   at 1.9 GB free of 16 GB). Recovery is `wsl --shutdown`, which takes the live GC enforcement
   process down for a couple of minutes: **not run unilaterally.** Afterwards, `docker restart
   booksmart-caddy-1` (the host port-proxy goes stale). Then two queries:
   - **Study A**: within-session concentration, pre-registered in the findings doc.
   - **Study B**: event anchors: GC 08:20 ET COMEX open, GC 13:30 ET settlement, minute
     resolution.

3. **Re-verify two container-env checks.** Both were attempted with `2>/dev/null` while the engine
   was returning 500s, so an empty result is indistinguishable from a swallowed error:
   - `DEVELOPING_VA`: affects C-037 and Part 4 §4.2
   - `PRICE_REGIME` / `VOL_REGIME`: affects Part 3 §3.1
   Re-run **without** `2>/dev/null`. File evidence for both is solid. Only the env override is open.

4. **Verify whether the mechanical stop placeholder has ever executed on live data.** Highest-value
   check in the repo. Part 8 §8.6 and Part 9 §9.3 have been **rewritten to be safe under both
   branches**: the first draft's "assume no stop arrives" was safe against the wrong hazard, since
   a stop can arrive that the trader did not choose and **carries no marker that it is a
   placeholder**. Neither section teaches the current constants: the multiples and the window
   length are being replaced, and the operator confirms the present stop multiple was eyeballed.

5. **CPC interview.** Positioning and Confirmation cannot be fully sourced from Notion: eleven
   pages are under 200 bytes. The page titles are the question list. Needs the operator, not an
   agent.

6. **Derive ES/NQ volume thresholds.** Gold's 1000+/500+ on a 5m bar is the only one that exists.
   Cheap: bar-volume distribution, find where 500/1000 sit for GC, take matching percentiles.

7. **Test the daily candle taxonomy.** Sixteen worked examples, zero measurement. Largest open
   piece of work. Part 3 §3.2 formalises it into six archetypes so it *can* be tested.

Then the three later documents: user manual, risk management manual, business plan.

---

## Things the operator should know

1. **The killzone boxes are wrong, and the fix is not what I first said.** I initially recommended
   re-anchoring the Pine script to exchange time. The measurement overturned that (ET-anchored puts
   ASIA1 entirely inside the CME halt). Both readings are poor: only 3-4 of 14 zones select volume
   at all. **Replace the windows with the measured ones rather than re-anchoring the old ones.**

2. **The significance multipliers were inverted.** NY2 carries the system's highest weight (1.5×)
   and measures **0.37× on ES**. Its stated justification is wrong by ~3 hours and propagated into
   the user guide as "plan your highest-conviction trades around NY2."

3. **Three claims died, one is unmeasurable.** London 40-45% of volume is **WRONG** (9.7% on ES -
   an FX convention applied to index futures). Friday ATR 60-80% is **not supported** (92% ES).
   Weekday volume is **confounded** and cannot be settled without complete bars.

4. **The open-trap question is deliberately left open.** ES 58.4%, NQ 55.7%, both intervals include
   50%. Needs ~4× the data. **Separately SETTLED 2026-08-04:** the 20-minute killzone gap over the
   09:30 ET open was **an artefact of eyeballing**, not a deliberate avoidance of the open. The
   operator confirms, "much like the rest of the old killzone times." It is a defect to fix, not
   doctrine to preserve, and there is now no reason to retain any part of the fourteen-window set:
   every zone shares that provenance.

5. **The operator's 2026-08-04 challenge landed and changed the chapter.** Within-session
   normalisation is a genuinely different question from all-day normalisation, and the "dead time"
   verdict conflated them. Resolution adopted: **describe within the session, decide on absolute
   liquidity**: they diverge for ES/NQ and agree for GC. Separately, the event framing
   (COMEX open, settlement, rebalancing) is a **better model than sessions** and the existing data
   already supports it: every large concentration measured is an event. Part 2 §2.7 is new.

6. **Opex and rebalancing are deliberately not measured.** ~6 monthly expiries in the sample. Six
   observations would produce a confident-looking multiplier that means nothing. They enter as
   calendar hazards marked ASSERTED, sourced from the exchange calendar.

---

## Data facts worth not rediscovering

- `minute_bars` via `docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart`.
- Columns are `timestamp` / `instrument`, **not** symbol/bucket_start.
- **Bars are END-labelled**: a bar stamped `m` covers clock minute `m−1`. Verified against the
  18:00 ET session resume (first bar present is 18:01). This invalidated a first pass at the
  reversal test.
- **History coverage is only 24-45% of clock minutes and rises with activity.** Any metric
  normalised by clock duration is biased. Normalise per present bar.
- Use `source='history'` only. Live bars carry the ES/NQ tick-feed outages, which are
  clock-correlated and would manufacture fake time-of-day structure.
- Timezone control: the CME halt (17:00-18:00 ET) must show as a volume hole. It does. Re-run after
  any change to clock handling.
- **Never use `2>/dev/null` on a `docker inspect` verification.** It cost a claim's provenance this
  session: an empty grep and a dead engine look identical.
