# Bias surface, gate 1: council consolidation

Reviewed revision: `147573f6`. Consolidated at `6c3e5c5a`.
Legs: `docs/bias-surface-gate-1-opus.md` (Opus 5, max) and `docs/bias-surface-gate-1-codex.md`
(Codex `gpt-5.6-sol`, xhigh). Both launched in one message, so blindness is a property of the
harness rather than of discipline. Both returned **fix-first**.

## The load-bearing caveat, stated first

**Neither leg executed a single command.** The Opus leg's Bash tool did not run for the whole
leg, seven probes including one with the sandbox off. The Codex leg ran read-only and lost
Vitest to six workers dying on `mkdir EPERM`, so it substituted an in-memory TypeScript host
over `git archive` (445 root files, 0 diagnostics) and says so.

So every kill claim, every equivalence claim and every "the test only proves X" in either
report arrived **analytic**. This document is the record of checking them mechanically in the
main thread. Where a finding below carries a VERIFIED line, that check is mine and it ran here.

## Baseline

Measured at HEAD. The peer session committed during the gate (`c57c2a56`, `36565d28`), which cleared the two
`draw.test.ts > news marks` failures standing when the legs were dispatched.

| gate | result |
|---|---|
| `npx tsc -b` (from `frontend/`) | exit 0 |
| `npx vitest run src/features/chart src/features/intel` | 69 files, **1159 passed, 0 failed** |

A clean baseline is what makes the mutation below unambiguous.

## Drift check against the reviewed revision

`147573f6..HEAD` touches 10 frontend files. The peer's `pins.ts` edits are confined to
`drawNewsPins`, which begins at `:418`, so every finding cited below at `:122`, `:350` and
`:367` keeps its line number. `useOverlayData.ts` and `hitIndex.ts` do not appear in the
diff at all. **No finding was invalidated by the drift.**

## Findings

Ranked by severity, then by whether both legs found it independently.

### 1. Same-bar news and bias: paint order and hit order disagree [both] [major]

`frontend/src/features/chart/overlays/pins.ts:122`, `frontend/src/features/chart/overlays/hitIndex.ts`

The draw-order comment at `pins.ts:122-127` rules that "news goes under and bias draws over
it". Hit testing does not implement that rule. `pickHit` selects the **nearest centre** among
all covering marks and lets paint order break only an exact tie.

VERIFIED, by arithmetic over the constants:

- news top is `H - padB + BIAS_ROW.offset - NEWS_RISE` = `H - padB - 1`, centre
  `+ NEWS_H / 2` = **`H - padB + 6.5`**
- bias top is `H - padB + BIAS_ROW.offset` = `H - padB + 1`, centre `+ BIAS_H / 2` =
  **`H - padB + 7.5`**

The two centres are 1px apart and the glyph regions overlap over rows 1..14, an 11x13px
region since `NEWS_W` 11 sits inside `BIAS_W` 18. Every point above the midpoint
`H - padB + 7` is nearer the news centre, so roughly **6 of the capsule's 13 rows open the
hidden news card while showing a bias capsule**. Both hit radii are generous enough to cover
the region: bias `circumradius('capsule', 6.5)` is about 11.1, news
`circumradius('tablet', 7.5)` is about 9.3.

The existing arm at `draw.test.ts:1101-1125` asserts only which shape drew last, so it cannot
see this.

**Fix direction:** give the two marks non-overlapping geometry, or make a same-bar pair one
collision group with a single hit target. Test both the rendered bounds and the hit result at
several points on an exact-bar pair, not just the paint order.

### 2. The D474 ordinary-signal fail-open fabricates a LONG, and nothing pins it [both] [major]

`frontend/src/features/chart/useOverlayData.ts:252`

`dir: s.signalType === 'SHORT' ? 'S' : 'B'` is two-way where `biasSide` immediately above is
three-way, so any unknown side draws as a **long**. The tolerant parser at
`signalCard.ts:44-52` admits a missing or arbitrary string, so an unknown side is reachable
from the wire.

VERIFIED by mutation, run here:

| step | change | result |
|---|---|---|
| baseline | none | 1159 passed |
| mutant | `s.signalType === 'LONG' ? 'B' : 'S'` (differs only for unknown) | **1159 passed, SURVIVED** |
| positive control | `dir: 'S' as const` | **1 failed**, `leaves an ordinary signal on the signal surface` |

The control is what makes the survivor meaningful rather than vacuous: the line is executed by
the suite, and the mutant still survives, so no arm supplies an unknown side on the ordinary
signal path. The comment at `:249-251` is currently the only thing holding the asymmetry.

**Codex contributed a third option neither D474 nor the Opus leg considered.** D474 weighed a
fabricated LONG only against dropping the pin, and concluded that dropping it removes a call a
trader may hold. But `SignalBoard.tsx:60-63` already renders an unknown side **neutrally**. So
the priced call can be kept while the direction stays honest.

**Fix direction:** one three-way resolver serving both surfaces, with an unknown side drawing
a neutral glyph rather than a direction. Add the unknown-side arm that is missing.

### 3. The same-second tie-break leads with the older emission [codex] [major]

`frontend/src/features/chart/overlays/pins.ts:367`

```
g.sort((a, b) => b.ts - a.ts || (a.code < b.code ? -1 : a.code > b.code ? 1 : 0));
```

The primary key is `b.ts - a.ts`, newest first. The tie-break is `a.code` ascending, which is
oldest first. **The two halves of one comparator disagree about direction.**

VERIFIED against the Python producer, which is the half the Codex leg could only assert:

- `src/booksmart/signals/signal_code.py:58-60` builds `f"{ddmmyy}{session}{seq}"`
- `src/booksmart/signals/episode_emission.py:170-177` passes `issued + 1`

So codes rise with issue order, and ascending code order puts `...NY1` ahead of `...NY2`. The
group lead controls side, colour, conviction, tether level and the card, so this is a wrong
answer rather than a cosmetic one.

This **contradicts my own stage-5 F2 fix**, which bought determinism and did not notice it had
bought it in the wrong direction. The arm at `draw.test.ts:2048-2059` uses synthetic `A`/`B`
codes and expects `A`, so it pins the determinism and is blind to the semantics.

A latent second defect sits on the same line: the comparison is lexicographic, so `NY10` sorts
before `NY2` once a session issues ten emissions.

**Fix direction:** sort equal timestamps by descending numeric sequence, or carry an explicit
sequence field rather than parsing the code. Rewrite the arm with real `EP...1` / `EP...2`
codes and require `...2` to lead.

### 4. Grouping by bar index does not prevent screen-space collision [codex] [major]

`frontend/src/features/chart/overlays/pins.ts:350`, `frontend/src/features/chart/engine/axes.ts:69`

Marks are grouped only when their **bar indices are identical**. Capsules are a fixed 18px
wide, while bar centres are `((i + 0.5) / slots) * plotW` apart, that is `plotW / slots`.

VERIFIED by arithmetic: the spacing is a function of zoom, and nothing couples it to the mark
width. `plotFrame.test.ts:99-101` has `slots` 14 over a 526px plot, which is 37.6px of spacing
and safe. `ChartEngine.ts:827` notes roughly 860 visible slots at the 1M range, which is under
1px of spacing against an 18px mark. The existing control at `draw.test.ts:749-753`
deliberately places different-bar centres 10px apart, an 8px overlap, and asserts only that two
capsules exist.

**Fix direction:** cluster in projected screen space rather than by bar index, and either
allocate lanes or displace colliding capsules. Add arms at 10px and at sub-18px spacing that
assert both marks stay visible and independently reachable.

### 5. L5 cleanup stopped one layer short [codex] [minor]

`frontend/src/features/intel/signalCard.ts:75-76`, `frontend/src/store/signals.ts:58-59`

VERIFIED by grep across `frontend/src`: `episodeType` and `confirmingAt` are parsed onto every
`SignalCard` and stored, and **every reader is a test** (`signalReducer.test.ts:32-33`,
`useOverlayData.test.ts:182-197`). The order-flow tablet parses raw `episode_type` itself at
`tapeEvent.ts:251`, so it does not consume these normalized fields. `confirmingAt` is still
commented as "the join key into pattern_episodes", which is the deep link dropped by D471.

**Fix direction:** remove both from `SignalCard`, its parser, and the fixtures. If exhaustive
wire validation is wanted, validate at the boundary without storing an unread field.

### 6 to 11. Opus minors, carried unverified [opus] [minor]

Recorded here so they are not lost, none of them independently confirmed by the Codex leg and
none of them mechanically checked at the time this was written.

✅ **All six are now closed, 2026-08-31, each verified against the code before it was acted on.**
Three were real defects rather than the tidying the table reads as, and the two the table called
stale were stale in a way that made the finding itself wrong: the count was seven and not eight,
and the padding is 29 at a different line rather than 26 at the cited one.

| site | finding | outcome |
|---|---|---|
| `pins.ts:332` | capsule outline width is unpinned by any arm | CONFIRMED as a coverage gap, not a defect: the code already sets its own width at all three stroke sites. Arm added, 3 mutants. `4408404b` |
| `pins.ts:387-389` | `lineWidth` leaks out of the pass into the crosshair | CONFIRMED as a real defect, at the READING end: the crosshair sets no width, so it drew at 1 or 1.5 by what was in view. `891da53f` red, `2de54a33` green, 3 mutants |
| `ChartEngine.ts:787-794` | the marker card's DOM is rebuilt every frame | CONFIRMED and the largest of the six. Both band marks push a group their draw function rebuilds each frame, so the reference test never matched under a resting pointer. `aeb10d3a` red, `21bc4cfb` green, 4 mutants, two of which bought a stronger control |
| `hitIndex.ts:40` | geometry constants duplicated from `pins.ts` | CONFIRMED, and left duplicated on purpose: the index cannot import them without a cycle. Contract arms make the drift loud instead. `746f6b19`, 3 mutants |
| `useOverlayData.ts:101-103` | comment still says "eight blanks", stale | CONFIRMED stale, and the count is seven. `a572890f` |
| `chart.css:214-221` | comment still describes the O3 padding, stale | CONFIRMED stale in both halves: 29 rather than 26, and at `:58` rather than `:48`. Restated as a relationship pointing at the contract test, so a fresh number cannot go stale the same way. `a572890f` |

## Adjudication

**Both equivalence claims from L3 and L4 survive.** The Codex leg raised each as a candidate
finding and then refuted its own candidate, which is the strongest form the claim can take
short of execution:

- the L3 entry-price mutant is equivalent, because emissions branch on `episodeEmission`
  before `entryPrice` is read (`useOverlayData.ts:231-245`)
- the L4 N13 mutant is equivalent, because `markerShown` is set before the hit is published,
  so the armed-tool clear publishes `null`, re-enters `show` and clears hover
  (`ChartEngine.ts:772-782,812-820`)

**No disagreement between the legs needed adjudication.** The two legs overlap on findings 1
and 2 and are otherwise disjoint, which is the intended shape: the Opus leg went wide on
composition defects and returned 22 raw culled to 8, the Codex leg went deep on semantics and
returned 12 raw culled to 5. Neither leg contradicted the other on any point.

**The one thing I would not have found alone is finding 3**, and it refutes work I shipped.

## Fix list

Ordered for implementation. Every item lands in `frontend/`, so the gates are `npx tsc -b` and
`npx vitest run` from `frontend/`, plus `python scripts/vale_changed.py` on touched prose.

| # | site | fix | red test | mutation |
|---|---|---|---|---|
| F-G1 | `pins.ts` + `hitIndex.ts` | same-bar news and bias become one collision group, or stop overlapping | hit result at 4 points down an exact-bar pair, not paint order | move the news centre 1px and require the arm to fail |
| F-G2 | `useOverlayData.ts:252` | one three-way resolver; unknown side draws neutral | ordinary signal with an unknown `signalType` | the surviving mutant above must now be killed |
| F-G3 | `pins.ts:367` | descending numeric sequence for equal timestamps | real `EP...1` / `EP...2`, require `...2` to lead | flip the comparator sign |
| F-G4 | `pins.ts:350` | cluster in screen space, then lane or displace | arms at 10px and sub-18px spacing | widen the collision threshold to 0 |
| F-G5 | `signalCard.ts` + `store/signals.ts` | delete `episodeType` and `confirmingAt` | existing suite must stay green after the fixtures drop them | none, it is a deletion |

F-G6 to F-G11 are the Opus minors above, taken only if they survive a look during F-G1 to
F-G5, since four of the six sit in files those fixes already open.

## What is not measured

- Live incidence of same-second emissions, and of exact-bar news and bias co-occurrence. The
  behaviour is deterministic and now understood; the frequency is unknown, so the severity
  ranking above is by consequence rather than by expected rate.
- The Opus leg's six minors, which no leg and no run has confirmed.
