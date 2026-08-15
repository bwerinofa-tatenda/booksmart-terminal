# UI polish sprint, opened 2026-08-06

Operator-reported, screenshot-driven work on three running surfaces: the chart control bar, the
section summary strip, and the Intel signal card. Described by the operator as "more cosmetic (but
not necessarily simple)", and that qualifier is carried by the evidence below: two of the five items
need a new API or a new field, not a stylesheet edit.

Item namespace is **`U`**, so it cannot collide with the `T` namespace of
`docs/tape-svi-sprint-2026-08-06.md` or the `#nnn` sequence a concurrent session extends. Decisions
continue the work-inventory log at **D173**.

⛔ **SPRINT COMPLETE. All five items shipped 2026-08-10 and 2026-08-11**, recorded in
`docs/work-inventory.md` under Phase 11. Corrected 2026-08-15: the header below was true on the day
it was written and has read as a live backlog ever since. Only U1 self-corrected in place, at `:35`,
which is why the other four kept looking open. Read this document as the record of what was measured
and ruled, not as a work list.

~~**Nothing here is implemented.** This document is the record of what was measured, what was ruled,
and what is still unknown. Every item is filed, none is patched.~~ The first sentence is superseded;
the second and third still describe what the document is for.

**Relationship to Phase 10.** No dependency in either direction. None of these items is
volume-anchored, so **T1 does not gate any of them**. They can run in any gap.

---

## Rulings taken before filing

The operator was asked three questions on 2026-08-06 and ruled all three. Recorded here because two
of them chose the more expensive option, and a later reader will otherwise assume the cheap one.

| # | Question | Ruling |
|---|---|---|
| R1 | The card's model tag names the brief LLM, not the decider. Label the existing tags, add a decision-source field, or leave it? | **Add a decision-source field.** (The more expensive of the three; see U5.) |
| R2 | Is the new chart bar always visible with only the live button changing state, or does the whole bar appear conditionally? | **Always visible, only the live button changes state.** |
| R3 | The strip dot: keep the pulse, or match the TopBar exactly and drop it? | **Keep the pulse, with the TopBar design.** |

---

## U1. Chart bottom control bar

⚠️ **CORRECTED 2026-08-13, after the operator saw it built.** "A single control bar" was
transcribed literally into a single bordered container with 1px gaps, which renders as one
segmented pill. The intent was **five individual buttons** sharing a row and a purpose, not a
joined control. The chrome now sits on each button and the gap is 7px; the buttons were also
enlarged (0.875rem glyphs in a 32px minimum box, from 0.625rem in 24px). Read "bar" below as
"row", never as "container". The row keeps `role="group"`: that is a statement about what the
controls have in common, and it was never what made them look joined.

**Asked for.** A single control bar at the bottom of the chart replacing today's live button.
Reading right to left as the operator specified: the live button (icon only, no text), then two
scroll buttons, then two zoom buttons. So left to right the row is `-  +  <  >  ↻` (the zoom glyphs
as the code writes them today, `ChartToolbar.tsx:95-100`). The zoom pair
is **removed from the top toolbar** in the same change.

**What exists today.**

| Piece | Location | State |
|---|---|---|
| Live control | `ChartPage.tsx:89-91`, styled `chart.css:162-185` | `#jumplive`, reading `⟲ LIVE`. `position:absolute; left:50%; bottom:36px; display:none`, revealed by an `.on` class the engine sets through `attachAffordances` (`ChartPage.tsx:73-77`). |
| Zoom pair | `ChartToolbar.tsx:94-101` | A **hand-rolled** `<div className="seg tf">`, not the `Seg` component. Calls `controller.zoomBy(1)` and `zoomBy(-1)`. |
| Scroll pair | does not exist | New. |

**Three things make this not a restyle.**

1. **There is no pan API.** `ChartController` exposes `zoomBy(dir)`, `jumpToLive()`,
   `scrollToTs(tsEpoch)` and `flashAt(tsEpoch)`. There is no step-pan, and `grep` over
   `features/chart/engine/` returns no `panBy` or `scrollBy` either. The `<` `>` buttons need a new
   controller and engine method. Note `docs/frontend-v2-sprint-plan.md:258` **locks** the naming of
   `scrollToTs`/`flashAt` verbatim and forbids aliases, so a new method should be named in that same
   register rather than invented freely.

2. **The buttons must page history, and that is not automatic.** `useChartHistory` pages older bars
   only on a *genuine leftward scroll away from the live edge*, and explicitly not at the live edge
   (`useChartHistory.test.tsx:224`, `:243`). A pan driven by a button has to emit through the same
   range-change path the drag does, or holding `<` will walk to the left boundary and simply stop
   instead of loading more.

3. **It supersedes a locked plan item, and R2 makes that explicit.**
   `docs/frontend-v2-sprint-plan.md:434` specifies the floating chip as "shown only while the
   visible right edge is off the newest bar", transcribed from the mockup. R2 rules the bar is
   always visible with only the live button changing state, which is a different behaviour, not a
   different position. The plan text should be amended rather than left to contradict the product.

**Second call site, low priority.** `GoldenChartPage.tsx:71-75` carries a duplicate `#jumplive`. It
is **DEV only** (`router.tsx:18`, gated on `import.meta.env.DEV`), so it never ships, but it will
drift if only one copy is changed.

**Not established.** Whether "scroll" means a fixed bar count, a fraction of the visible window, or
a held-repeat. Not asked, and it changes the API shape. Decide at build time.

**Effort: M.**

---

## U2. Cursor buttons are off-centre when selected

**Asked for.** "the crosshair and pointer buttons are not aligned properly when they are selected".

**The obvious answer is wrong, and the control killed it.** The tempting story is "icon-only `Seg`
buttons are misaligned". `ChartDrawTools.tsx:24-30` uses **the same `Seg` component with the same
12px lucide icons**, and it looks correct in the operator's screenshot. If the story were true, both
groups would be wrong. It is refuted.

**What actually differs.** The draw tools had nothing armed, so no button was painting a box. The
cursor group had one selected. `Seg.css:2` gives `.seg button` padding and a font size but **no
`display:flex`**, so an SVG label is an inline replaced element sitting on the text baseline inside a
line box sized for text. The offset exists in both groups and is invisible until
`Seg.css:3` paints `background` plus `inset 0 0 0 1px var(--line)` on `[aria-pressed="true"]`, which
is exactly the operator's "when they are selected".

**Blast radius, and the reason this is not a one-line fix.** `.seg` is a **P0 shared component**
(`chart.css:4` names it as one). Centring `.seg button` reaches every segmented control in the
product, including the all-text ones (timeframe, CANDLES/LINE). Those must be checked for movement.
Separately, **two groups are hand-rolled `<div className="seg tf">` rather than the component**
(`ChartToolbar.tsx:94`, `ChartDrawTools.tsx:52`), so a change made in `Seg.tsx` would miss them while
a change made in `Seg.css` would catch them. That asymmetry decides where the fix goes.

**Effort: S.**

---

## U3. The strip LIVE dot

**Asked for.** Two things: it "should look the same as the one on the top", and it should be
"aligned to the centre of the text not the bottom as it is now". R3 rules that the pulse survives.

**Appearance, measured from the stylesheets.**

| | TopBar | Summary strip |
|---|---|---|
| Source | `shell.css:60` `.stat-dot` | `SummaryStrip.css:4` `.live .dot` |
| Size | 7px | 6px |
| Glow ring | `0 0 0 3px` at 18% bull | none |
| Pulse | none | 2s, `SummaryStrip.css:8`, gated on `prefers-reduced-motion` |

So "look the same" means 7px plus the ring, and R3 keeps the 2s pulse on top of it. **Watch the
interaction:** the pulse animates `opacity` on the element, and `box-shadow` is part of the element,
so the ring will pulse too. That may be the desired result or may read as heavy. It is a look, not a
correctness question, so decide it on screen.

**Consistency note, not a request.** `.live .dot.down` (`SummaryStrip.css:5`) **already** carries the
ring. Once the base green gains one, the two states differ only in colour, which is more consistent
than today, not less. `.idle` has no ring in either file and should keep none.

**Centring is a HYPOTHESIS, not a measurement.** `.live` is already
`display:inline-flex; align-items:center` (`SummaryStrip.css:3`), so the dot is *geometrically*
centred already. The leading explanation for it still reading low is that the label is all-caps
mono, whose glyphs occupy baseline to cap height, while the line box also contains descender space
below the baseline. That puts the line box centre below the optical centre of the text, so a
correctly centred dot looks low. **This was derived from the CSS and has not been confirmed in a
browser.** Confirm it before writing a fix, or the fix is a nudge chosen by eye against an unknown
cause.

**Blast radius.** One file, four pages: Flow, Tape, Options, Structure all render `SummaryStrip`.

**Effort: S**, plus one browser confirmation.

---

## U4. Drop the status badge in the INVALIDATED column

**Asked for.** "perhaps we can remove invalidated from the display(spilling over) since the card is
already in the invalidated column".

**It is provably redundant.** `SignalBoard.tsx:142-144` renders `shownStatus`, which comes from
`derivedStatus(signal)`. `SignalBoard.tsx:277-280` buckets the cards into columns using **that same
`derivedStatus`**. A card can therefore only ever appear in the column its badge names. Removing the
badge in the INVALIDATED column loses no information at all.

**Scope guard, deliberately not taken.** The **HIT** column is redundant on identical grounds and
was **not** asked for. Left alone. The ACTIVE+WAITING column must keep its badge: it is the one
column holding two distinct statuses, and there the badge is the only thing distinguishing them.

**Expect test churn.** `SignalBoard.test.tsx` asserts on status text.

**Effort: XS.**

---

## U5. Decision-source field on the signal card

**The question the operator asked.** "shouldnt the LLM model name in the card change to mech or
something else?"

**Answer, from the code.** `orchestrator.py:2027-2028` sets it unconditionally, with no mech branch
anywhere:

```python
signal["ai_provider"] = micro_result.provider
signal["ai_model"] = micro_result.model
```

`micro_result` is the trade-brief LLM call. The tag therefore truthfully names **who wrote the brief
prose** and says nothing about **who decided to emit**. It is not stale and not wrong. It answers a
different question than the one it appears to answer, which is why it misreads. Card render is
`SignalBoard.tsx:174-175`. The fields are typed at `core/types.py:593-594` and passed through
`serializers.py:382-383` and `:504-505`.

**Nothing in the payload records the decision source today.** So "change it to mech" is not a
relabel, it is a new field. **R1 rules: add one.**

**Step 1 is a check, not code, and it decides the whole shape.** The card already parses the
emission decision JSON (`SignalBoard.tsx:120-123`, `features/intel/decision.ts`) and already
surfaces `construction.selected_recipe_id` as a header chip (`:136-140`). **If the mech/LLM winner is
already inside that JSON, this needs no migration and no new column**: it is a parser addition plus a
chip. If it is not, it needs the source captured at emit time, a column, a migration, a serializer
change, a `store/signals.ts` change and the card. **This was not checked.** Checking it is the first
task of U5 and it is cheap.

**Two things that hold whichever way that check lands.**

- **Historical signals have no source.** Every signal written before the field exists reads absent.
  The card needs a defined absent state. It must not render an empty chip or guess "LLM".
- **The existing `RECIPE_*` chip is the nearest thing already shipping** and should be considered as
  the display home rather than adding a second chip beside it.

**Effort: S if the JSON already carries it, M if it needs a migration.** Not knowable until step 1.

---

## Traps

- **`.seg` exists twice as a pattern.** `Seg.tsx` is the component, but `ChartToolbar.tsx:94` and
  `ChartDrawTools.tsx:52` hand-roll `<div className="seg tf">` with raw buttons. A fix in the
  component misses them. A fix in `Seg.css` catches them. U1 and U2 both touch this.
- **`GoldenChartPage.tsx` duplicates the chart affordances** and is DEV-only (`router.tsx:18`). Easy
  to miss, harmless if missed, drifts if missed repeatedly.
- **`docs/` is gitignored.** This file needs its own `!docs/ui-polish-sprint-2026-08-06.md` line in
  `.gitignore` or it is invisible to git.
- **The frontend-v2 plan is a locked document that this sprint contradicts** at
  `frontend-v2-sprint-plan.md:434`. Amend it as part of U1 rather than leaving two sources of truth.

## What was deliberately not done

- **Nothing was run in a browser.** Every finding here comes from reading source and stylesheets
  against the operator's screenshots. The U3 centring cause is explicitly labelled a hypothesis for
  that reason, and the U2 cause is stated as confirmed only because the draw-tools control refuted
  the rival explanation from source alone.
- **The U5 emission-decision JSON was not inspected.** Named as step 1 rather than guessed at.
- **No code was touched.**
