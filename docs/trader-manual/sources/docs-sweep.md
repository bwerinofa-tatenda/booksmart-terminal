# Docs corpus sweep

**Date:** 2026-08-04
**Purpose:** find everything in the repo that carries trading doctrine, so the manual is built
from what we already know rather than from what I happen to remember.

## Coverage, stated honestly

| | Count |
|---|---|
| Markdown files in the corpus | **267** |
| Selected as candidates and **read in full** | **72** |
| Kept | **56** |
| Rejected after reading | **16** |
| **Screened out mechanically and never read** | **195** |

**Those 195 files were not read by anything.** They were excluded by a keyword filter, not by
judgement. The list is preserved at `scratchpad/screened-out.txt`, ranked, so it can be
re-entered cheaply if a chapter comes up short. This is stated plainly because a sweep that
quietly caps its own coverage reads as "we looked at everything" when it did not.

## Method, and why it changed

The first attempt used a cheap model to triage all 267 files. **It failed and was discarded.**
It classified from filenames without opening the files: its own opening line was *"Let me
generate the final lists using pattern analysis combined with the samples I've read"*: and its
totals did not match its own lists. It rejected `dm-20-killzone-scheduler.md` (which turned out
to hold the killzone DST conversion table, the single most important timing artefact we have)
and `signal-lab-research-sprint.md` (which holds the measured value-area results).

It was caught because the design audits the **reject** list rather than the keep list. A wrongly
kept file costs one wasted read; a wrongly rejected file disappears silently. That asymmetry is
worth designing around and it paid for itself immediately.

The replacement is mechanical where mechanism is reliable and a real read where judgement is
needed:

1. **Score every file** by density of doctrine vocabulary (`score-corpus.ps1`): deterministic,
   no model.
2. **Select by union**, not by rank: `Distinct >= 15 OR PerKB >= 3.0`. Ranking by breadth alone
   buried narrow-topic doctrine: `dm-20-killzone-scheduler.md` matched only 5 distinct terms
   but had the second-highest density on the entire corpus. Breadth catches surveys; density
   catches specialists. Either qualifies.
3. **Read the 72 survivors in full**, in six parallel batches, each verdict requiring a
   **verbatim quote with a line number**.
4. **Audit the quotes.** Six were spot-checked by grep against the source files. All six matched
   exactly. One line number was off by three; quote text was reliable throughout, so line
   numbers should be treated as approximate and quotes as trustworthy.

## What the sweep found

**Primary doctrine sources**: these can be drawn on directly:

- `docs/directional_frameworks_orderbook.md`: seven directional frameworks (order-flow
  imbalance, absorption/exhaustion, footprint, liquidity vacuum, iceberg detection, lead-lag,
  toxic flow), each with its own limitations section. Zero implementation content.
- `docs/specialists/` (10 files): absorption, volume profile, cumulative delta, SVI,
  liquidity, options, buy/sell programs, large trades, plus the index and the cross-indicator
  matrix. Each carries an evidence pack with academic citations and an enumerated list of
  failure modes. This is the strongest material in the repo.
- `docs/Practical Applications.md`: already close to a draft chapter set.
- `docs/documentation/user-guide/ug-05-indicator-interpretation.md`: near-final manual text,
  including a one-minute pre-trade checklist.
- `docs/archive/opus_rewrite_prompt.md` and `docs/archive/IMPLEMENTATION_PLAN.md`: both embed the former
  `trader_expert` persona, which is a full Context/Positioning/Confirmation treatment. **The CPC
  framework already exists in this repo in longer form than in the Notion pages.**

**Measured results**: the rarest and most valuable category, because almost everything else is
assertion:

- `docs/value-area-trigger-spec.md` and `docs/signal-lab-research-sprint.md`: fading a
  value-area excursion beats going with it on all three products (GC +15.0, ES +8.2, NQ +3.4),
  and a 10-minute delta thrust is *negatively* predictive.

  **Correction, 2026-08-11. Both results have since been overturned by our own work, and this
  bullet is left only as a record of what the sweep found on 2026-08-04.** C-021 demoted the
  value-area result the same week: the two arms are the same firings scored from opposite sides,
  so against a coin flip the effect is +7.5 / +3.9 / +1.7, and two of the three intervals cover
  50%. C-087 then measured the fade against a matched random entry on the same day and got +5.4
  points, interval minus 3.8 to +14.5. C-088 showed the one surviving cell moves by 18 points
  when the value area is drawn four different ways. C-022 demoted the delta-thrust result on the
  same grounds: every interval covers 50%. **Do not carry either number forward.**
- `docs/work-inventory.md:1249–1282`. GC's average stop distance (4.29 pts) was **smaller than
  the median 5-minute range** (4.70 pts), so all 115 invalidated June signals were stopped out
  by ordinary oscillation, median 12.7 minutes. Confidence tiers MEDIUM and LOW are
  statistically indistinguishable on invalidation rate. This is the most important
  risk-management finding in the repo and it goes straight into the manual.

**Recurring doctrine that appears independently in many files**: a good sign it is real
house doctrine rather than one document's opinion:

- The **flow-collinearity rule**: SVI, cumulative delta and buy/sell programs are transforms of
  one signed-volume series and must count as **one** confirmation, never three. Stated
  independently in `specialists/_index.md`, `specialists/_cross_indicator_matrix.md`,
  `signal_model_quality_report.md` and `signal-pipeline-design-council-2026-06-30.md`.
- **Divergence is a risk flag, not an entry.** Stated as "the #1 trap" in
  `specialists/cumulative-delta.md` and repeated in `specialists/svi.md`.
- **Absorption HELD vs BROKEN** as the reversal/continuation discriminator, with refill ratio
  separating real absorption from fake.

**Rejected (16)**: all implementation-only: ETL quarantine dumps, WebSocket contracts, contract
roll logistics, scheduler registries, threshold-tuning guides, the frontend build plan and the
bug register. Each rejection carries a verbatim quote in the batch outputs.

## Known limits of this sweep

- 195 files were never opened. See above.
- The corpus is markdown under the repo only. Docstrings and comments in `src/` were not swept,
  and the specialist prompt files are the place where doctrine most often hides in code.
- Reads were done at Sonnet tier. That is appropriate for extraction and for "does this file
  contain doctrine", and the mandatory-quote rule makes the output checkable. **No evidence
  classification was performed by these agents**: that is reserved, and happens against the
  claims register.
