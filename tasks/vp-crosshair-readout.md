# The crosshair volume and delta readout

STATUS: SPEC WRITTEN, NOT STARTED. Held deliberately, and the hold has a release condition
        rather than a date: `opus-phase-reviewer` is reading `frontend/` for axes 2 and 7 of
        the band redraw, against `64727fe`, and every file this item touches is inside its
        diff. Committing here while it reads gives it a torn read, which is
        indistinguishable from a defect. **Start when `docs/vp-band-redraw-review-axes-2-7.md`
        lands.**
LAST UPDATED: 2026-08-18, at the spec commit.

DONE (committed, newest first, each line with its sha):

- This spec. Nothing is built.

NEXT: wait on `ls docs/vp-band-redraw-review-axes-2-7.md`. When it lands, work the findings
      first, then step 1 below. Nothing is running that belongs to THIS item; the reviewer
      belongs to `tasks/vp-band-redraw.md` and its dispatch is logged there.

DECIDED: the six calls in "## The decisions" below, all taken here rather than deferred, on
      the standing instruction to use my own recommendation and record it. They get one
      `Dnnn` row between them at implementation, not six.

OPEN: nothing.

---

## What this is

**D266.** The band prints no per-row delta number; the number moves to the crosshair. That row
ruled the placement and left the surface unbuilt, and it is `tasks/vp-band-redraw.md`'s stated
next action.

The operator raised it as a question, *"im considering if we need the numbers?"*, and answered a
different one when they said *"I meant the numbers with the +/- signs on the left of the volume
profile"*. D266's answer to the question they asked is **yes, and not on the band**. What makes
that not a dodge is the reason a number is wanted at all, and it is worth restating because it
constrains the design: bars are normalised to the widest bin in view
(`perContract = BAR_FILL * PROFILE_W / maxVolume`, `profileBand.ts:152`), so **no length on the
band is an absolute quantity** and the same bar means different volumes on different days. A
number is the only way to recover the absolute, and it is a value read once, for one row.

Two facts kill it as a per-row label and both are measured rather than argued. The bar is
`ROW_FILL` 0.74 of the row (`profileBand.ts:52`), so at the gutter plan's 16 px row floor the bar
is about 10.8 px against 9 px house text. And D268 has since made the bins two to four times
finer on every product, so the rows are a fraction of that. The numbers would be legible exactly
while the bars were still wrong.

---

## The decisions

Six, each with the reason, because a spec that states only the outcome cannot be reviewed.

**1. The surface is a canvas chip on the crosshair, not a cell in the `#ohlc` strip.** The strip
is the obvious cheap answer: it already exists, it is already written imperatively with zero
React re-render (`ChartToolbar.tsx:62`, `writeOhlc` at `:140`), and adding two `<b>` cells is a
dozen lines. It is rejected because **the strip answers a different hover**. Every cell in it is
keyed to the hovered TIME BAR, `vb[hoverI]`, and falls back to the newest bar when nothing is
hovered (`ChartEngine.ts:1236`). A profile row is keyed to the hovered PRICE, `y2px(hoverY)`, and
has no sensible fallback. Two hover semantics in one strip is a readout that is wrong half the
time in a way nothing on screen explains.

**2. It sits immediately LEFT of the profile band's left edge, right-aligned so it grows into the
plot, vertically centred on the crosshair's horizontal line.** Three reasons, in the order they
bind. D266 protects the band's silhouette in those words, and a chip drawn inside the column
covers bars; the profile is read for its shape before it is read for anything else. The
horizontal crosshair line is already drawn to `W - gut` (`ChartEngine.ts:1198`), so the chip sits
on a line the eye is already following and needs no leader. And it is where the operator said
numbers belong, *"on the left of the volume profile"*; the ruling moved them off the rows, not to
the other side of the chart.

**3. Both arms, same rule, and the arm is read from `bands()` rather than derived.** The band's
left edge is `b.profileX0` on the reserved arm. On the in-plot arm there is no reserved column
and the bars anchor to `b.plotW` (`profileBand.ts:234`), so the chip's right edge is
`b.plotW - PROFILE_W`, which is the same edge the bars start from. Deriving either from `gut` is
the mistake F1 of the G1-G4 review already caught once.

**4. It draws NOTHING when the hovered price is in no bin.** Not a chip of dashes. The band
itself draws nothing at those prices, because `profileBandLayout` culls `volume > 0` and the
visible range (`:136`), so a chip appearing over empty tape would be the only thing on screen
claiming that price has a row. A readout that vanishes is reporting an absence correctly.

**5. Volume unsigned, delta signed and coloured, and the colour is the band's own carrier.** The
text is `VOL <n>` and `Δ <±n>`, the delta in `bull` or `bear` exactly as the tip is. This is
deliberately redundant with the tip rather than a second encoding: ruling 8 removed the greyscale
option so the tone can never be erased, and repeating it in a place that also carries the
magnitude is what makes the pair readable. The explicit `+` is not decoration; without it a
positive delta and an unsigned volume are typographically identical and the eye pairs them wrong.

**6. It follows the band's own toggles and adds none of its own.** `ov.kl` master, then
`levels.vpBand` present, exactly the two gates `drawProfileBand` takes (`:230`, `:232`). A third
toggle for a hover affordance nobody has asked to switch off is configurability §2 forbids.

---

## The build

Four steps, red first on the first two, and the red committed alone.

1. **`vpRowAt(bins, binSize, price)` in `profileBand.ts`, pure, exported.** Returns the `VpBin`
   whose row contains `price`, or `null`. The row is centred on `bin.price` and spans `binSize`
   (`:328-334` draws it that way), so containment is `Math.abs(bin.price - price) <= binSize / 2`.
   It lives in `profileBand.ts` because that module owns the row geometry and the two must not be
   able to disagree about where a row starts; it is pure because `profileBand.ts` is layout only,
   with no canvas and no DOM, which is what makes the ruled geometry testable at all.
   **Guards to pin, one case each:** a price inside a row returns that row; a price on the exact
   boundary between two rows resolves to one of them and only one, so hovering a boundary never
   flickers between two answers; a price in the gap where a bin was culled for zero volume returns
   null; a price outside the whole profile returns null.
2. **`drawProfileReadout` in `profileBand.ts`, next to `drawProfileTags`.** Takes the draw context
   and the hovered price, does the lookup, and draws the chip. Keeping it beside the other two
   draw halves is what stops `ChartEngine`'s crosshair block from growing a second copy of the
   band's geometry.
   **Guards to pin:** the chip's right edge equals the band's left edge on each arm, which is two
   cases and is the pair that makes the arm conditional load-bearing, the same shape D273 needed;
   the delta text carries its sign and its tone; nothing is drawn when the lookup returns null.
3. **One call from `ChartEngine.ts`'s crosshair block**, inside the existing
   `hoverY >= padT && hoverY <= H - padB` branch (`:1195`), which already computes `y2px(hoverY)`
   as `hp` for the price chip. Reuse `hp`; computing the price twice is how the chip and the
   crosshair come to disagree by a pixel.
4. **Allocate the `Dnnn`** in `docs/work-inventory.md` immediately before the edit that cites it,
   and record the six decisions above as one row.

## Verification

    cd frontend
    npx vitest run src/features/chart src/store    # 548 pass at d832788, plus the new cases
    npx tsc -b ; npx eslint src --max-warnings 0   # both silent

Plus `pin-the-defect` on every guard listed above: apply the mutation, confirm the named case is
what fails, revert, and report the count. A guard that no mutation can reach is dead code and is
removed rather than kept, which is what D272 did with its `max(radius, bin_size)` floor.
