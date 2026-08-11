# CPC source assessment

**Date:** 2026-08-04
**Scope:** the three Notion exports (Context / Positioning / Confirmation) supplied for the trader instruction manual.
**Status:** provenance assessment only. **No claim in these sources has been evidence-classified yet**: that step is gated and happens against the claims register.

Normalized copies live in `sources/cpc/` (one file per Notion page, plus `cpc-consolidated.md`).
Original zips remain untouched under `docs/Resources for the instruction manual/Notion docs/`.

---

## 1. What is actually there

Three top-level pages, fifteen leaf subpages, three images. **The three top-level pages contain no prose at all**: they are link indexes. All content lives in the leaves.

| Pillar | Leaf page | Bytes | Substance |
|---|---|---|---|
| Context | Daily Candle Analysis | 3,683 | **Substantial.** Operator's own voice, candle-by-candle walkthrough |
| Context | 4H Close analysis | 327 | Thin, but carries the multi-timeframe drill-down rule |
| Context | S&R analysis | 8,055 | Third-party material: see §4 |
| Context | Weekly Context | 21,862 | **Substantial**, but see §3 |
| Positioning | HVNs | 122 | One line |
| Positioning | Acceptance | 77 | One line |
| Positioning | Rejection | 68 | One line |
| Positioning | Large volume trades | 161 | Two questions |
| Positioning | Delta | 140 | Three questions |
| Confirmation | Timing | 1,780 | A volatility-window table: see §5 |
| Confirmation | Momentum + Delta | 119 | One line |
| Confirmation | Momentum + Delta Divergence | 94 | One line |
| Confirmation | Momentum + Large Volume | 182 | One line **plus two numeric thresholds** |
| Confirmation | Imbalance | 79 | One line |
| Confirmation | Best | 42 | Five words: see §2 |

Total prose across all three pillars is roughly 36KB, and 30KB of that is two Context documents. **Positioning and Confirmation are, in substance, unwritten**: eleven pages averaging under 200 bytes.

That is not the same as empty. The pages are *compressed*, not blank: each is a real definition or a real question, and the set of page titles is itself a statement of what the operator considers the pillars. Treat them as an interview outline rather than a draft.

---

## 2. The framework already maps onto the system

Nearly every Positioning and Confirmation page names something BookSmart computes:

| CPC page | BookSmart surface |
|---|---|
| HVNs | volume-profile specialist (HVN/LVN, POC) |
| Acceptance / Rejection | value-area logic (`VALUE_ACCEPT`, `VALUE_REJECT`) |
| Large volume trades | large-trade tracker |
| Delta | cumulative-delta specialist |
| Momentum + Delta Divergence | absorption |
| Imbalance | signed volume imbalance (SVI) |
| Timing | killzones / session windows |

This is the most useful structural fact in the whole ingest: the manual can be organised on CPC without inventing a mapping, because the system is substantially an implementation of the framework. Two known gaps to carry forward. `VALUE_REJECT` is currently unproducible in all three containers (the enable flag is unset), and the specialists are dark under the mechanical switch-off. Both must be stated wherever the manual describes those surfaces.

**Correction, 2026-08-11: the instruction in the last sentence is void, and the two platform states are undated.** Under the operator's platform ruling, the risk and trader manuals point at the platform and never describe it; that detail belongs to the BookSmart user manual. No chapter may carry either statement, so no chapter depends on whether they still hold. Neither was re-measured, because a probe whose result cannot change any manual text is not worth running. Read both as platform facts recorded on 2026-08-04, not as current state. The organising claim in the first sentence is also superseded: `PLAN-v2-restructure.md` §2 demoted CPC from the spine of the manual to one chapter inside it. See `staleness-audit-2026-08-11.md` §6.

**The `Best` page is the highest-value 42 bytes in the export.** It reads, in full: *"Momentum + Large Volume + Delta"*. That is the operator's A+ confluence stated as a formula, and it should anchor the scenario-card hierarchy.

`Momentum + Large Volume` also carries the only hard numbers the operator wrote himself: for XAU, large volume is 1000+ on a 5-minute candle and big volume is 500+. These are directly checkable against our own bars and are a natural first entry in the claims register.

---

## 3. Weekly Context is AI-authored, and its numbers are not measurements

`04-context-weekly.md` is the single largest source document and reads as confident, well-organised doctrine covering the weekly rhythm, failed auctions, month- and quarter-end flows, news resets, holiday weeks and session volume.

It contains a tell. Section 6 opens:

> *"Note: You mentioned not using volume profile, so this section covers how volume concepts interact with your weekly pattern for context only-not as a trading requirement."*

That is a model addressing the operator. The document is LLM-authored or LLM-assisted from the operator's description of his own pattern.

**Correction, 2026-08-11: the premise inside the quoted note is false, and the inference drawn from it is not.** The operator ruled that he does use volume profile, throughout, including in the code; the note was true when the page was written and is not true now. The tell still works, because the sentence is still a model addressing him, so this section's conclusion that the page is model-authored stands and so do the three measured verdicts below it. What the correction does reach is the ranking the document builds on the premise: §6 is framed as context only, its closing subsection is headed "Practical Application (Without Trading Volume Profile)", and the priority hierarchy at `04-context-weekly.md:511-519` puts volume confirmation last of seven. None of that ranking may be transcribed into a chapter. The content under it survives, including the only definition of the value area anywhere in this source set. See `staleness-audit-2026-08-11.md` §1.

This matters because the document states many **specific, authoritative-sounding numbers**, none of which carry a source:

- Friday ATR is 60–80% of Wednesday's
- Daily volume by weekday: Mon 80–90%, Tue 110–120%, Wed 100–110%, Thu 90–100%, Fri 70–85% of normal
- Session share of daily volume: Asian 15–20%, London 40–45%, NY 35–40%
- Month-end rebalancing $5–20bn; quarter-end $50–200bn
- Holiday-period volume at 40–60% of normal

These are exactly the class of plausible-but-unsourced figure that a manual must not launder into fact. **They are also, without exception, measurable from our own minute bars.** That converts a liability into the cheapest study in the programme: the same machinery that runs the timing study can test every weekday and session-share claim above, on our own three symbols, and either promote them or kill them.

Until measured, nothing from this document may appear in the manual without its class shown.

The document's *structural* claims. Tuesday London reverses Monday, Wednesday NY sets the week's extreme, Thursday is the last high-liquidity session, news resets the weekly clock: are the operator's own pattern and are testable too, though at higher cost.

**Also note:** this file already existed in the repo as `docs/feature docs/Weekly Context - another important context document.md`. Verified identical (347 lines, same content). It is one source, not two.

---

## 4. S&R analysis is third-party retail content

`03-context-sr-analysis.md` is not the operator's writing. It is copied from forexbee.co: the images are hotlinked to `forexbee.co/wp-content/uploads/`, and the body links out to that site repeatedly. Content is generic support/resistance plus reversal candlestick patterns (engulfing, pinbar, morning/evening star, tweezers).

Two consequences:

1. **It is the odd one out in sophistication.** Weekly Context and Daily Candle Analysis reason in order flow and auction terms; this document reasons in retail chart patterns. Letting it shape doctrine would pull the manual down a level.
2. **The images will rot.** They are external hotlinks with no local copy.

Recommendation: keep it in the register as a source of record, but do not let it drive any chapter. If candlestick-pattern material belongs in the manual at all, it should be rewritten from the operator's own reading: which `01-context-daily-candle.md` already demonstrates he can do far better.

---

## 5. The Timing table conflicts with the killzones

`21-confirmation-timing.md` opens with: *"This is the most important pillar of confirmation everything else is secondary"*. Corroborating timing as a first-class pillar. It then gives eleven volatility windows in SAST (= CAT = UTC+2).

**These are not the killzone windows.** Comparing against `src/booksmart/killzones/killzones.pine` (14 zones, also CAT):

- The table's **09:00–09:40 window, rated HIGHEST**, falls in the gap between LON2 (ends 08:30) and LON3 (starts 09:40). No killzone covers it.
- The table's 11:00–11:30 matches LON4 exactly.
- The table's 13:00–14:30 "NY Open" spans NY1 + NY2 as one block; the killzones split it with a ten-minute hole.
- The table's 15:30–16:00 "London Fix" only partially overlaps NY4 (15:50–16:20).

So we hold two overlapping but materially different eyeballed timing systems, neither dated, neither DST-aware.

**Evidence on which DST regime the Timing table was written in.** Three independent anchors point to US summer (EDT) / UK summer (BST):

| Table row | Anchor | Summer (CAT) | Winter (CAT) |
|---|---|---|---|
| 13:00–14:30 "pre-US data positioning" | US data 08:30 ET | ends 14:30 ✓ | 15:30 ✗ |
| 14:30–15:00 "COMEX open" | COMEX pit 08:20 ET | 14:20 ✓ | 15:20 ✗ |
| 15:30–16:00 "London Fix" | 15:00 London fix | 16:00 ✓ | 17:00 ✗ |

The operator recalls the **killzones** being eyeballed in the winter regime. If both recollections hold, the two systems were recorded a season apart, which would explain part (though demonstrably not all) of the disagreement. The 09:00–09:40 gap is not a DST artefact.

**Do not reconcile these by hand.** Both are eyeball estimates; the timing study supersedes both. Until it runs, the manual states windows with their provenance and does not present either set as measured.

**Update, same day: the mechanism is now known, and it is worse than a season's drift.** The
docs sweep established from code that the killzone windows are anchored to **US Eastern**, not
to CAT: `killzones.pine` is pinned to a fixed UTC+2 with no DST handling, so its boxes are
correct only in the northern winter and are **one hour late right now**. The per-zone system is
also dead in the backend. `KILLZONES` and `KZ_MULTIPLIERS` exist nowhere in `src/`. Three
documents state the same window on three incompatible clocks, and the developer manual's
rationale for the most heavily weighted window is wrong by about three hours.

Full forensics in **`findings/timing-provenance.md`**. The conclusion above is unchanged and
now better supported: neither timing system may enter the manual as fact.

---

## 6. What this changes about the plan

1. **CPC modernization is an interview, not an edit.** Eleven of fifteen leaf pages are one-liners. There is no draft to correct; the knowledge is in the operator's head and the page titles are the question list. Budget accordingly: this is the operator's time, not drafting time.
2. **Weekly Context needs a measurement pass before it can be used**, and that pass is cheap. Promote it up the study queue: weekday and session volume shares are a same-afternoon job against our own bars.
3. **The timing study now has two rival hypotheses to test**, not one. That is better, not worse: the killzones and the Timing table make different predictions about the 09:00–09:40 window and about where the NY peak sits.
4. **Positioning and Confirmation content must be sourced from the system's own doctrine docs** (the specialist documents) plus the interview, since the Notion pages cannot carry those chapters alone.
