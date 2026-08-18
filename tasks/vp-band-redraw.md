# The profile band redraw

STATUS: green and pinned for R1 to R9. The review agent is next.
LAST UPDATED: 2026-08-18, at the mutation commit.

DONE (committed, newest first, each line with its sha):

- Eight mutations, seven killed on the first pass and one SURVIVED: moving the ground paint
  after `if (bars.length === 0) return []`. Nothing in `ChartEngine.test.ts` or in
  `draw.test.ts` could see it, and what it does live is reserve 105 px of chrome on the wide
  arm and then paint nothing into it, which reads as a hole in the frame rather than as an
  empty band. Closed with "paints the reserved column even when no bin is in range", written
  against the mutation, confirmed red under it and green without it. The other seven: the
  `Math.min` containment clamp (1 test), the `tags` gate (1), the ground on both arms (2
  across both files), the `va` colour branch (1), the `if (l.va) return` gutter exclusion (3),
  `fellBack` on the substituting branches (2) and `observe` allocating on no change (1).
  Sha in the next update.

- The green for R1 to R9, all nine at once, because they are one picture and the type
  removals cross every consumer in a single edit. `profileBand.ts` to the overlay bar
  (`PROFILE_W`, `BAR_FILL`, the `Math.min` containment clamp, the ground before the empty
  guard); `types.ts`, `compose.ts`, `keyLevels.ts`, `overlaySettings.ts`, `OverlayPopover.tsx`
  and `levelsOverlay.ts` carrying `grey`, `deltaGrey` and `mark` out and `tags` in; the new
  runtime store `store/vpFallback.ts` and `useOverlayData.ts` reporting `fellBack` off every
  substituting branch; `.ov-note` in `chart.css`. The engine block of `ChartEngine.test.ts`
  is rewritten rather than patched: ruling 1 anchors the volume bar and its delta tip to the
  SAME right edge, so the helper that split them on that edge would have returned every bar
  as a volume bar, and the split is now read off the tone, which rulings 2 and 8 between them
  made total. Full frontend suite 1510 passed, `npx tsc -b` clean, eslint clean. Sha in the
  next update.
- The red for R3, R5, R6, R7 and R8 across the three files the same change breaks:
  `draw.test.ts` (the trio's line hue, the tag ink, the `bg3` backing, the unconditional
  gutter exclusion, the new `tags` toggle), `bands.test.ts` (the `VOL_W + DELTA_W` tiling
  assertion and its import, both gone with the sub-bands) and `keyLevels.test.ts` (the two
  marker tests rewritten to the bare names that survive). 5 failed, 39 passed in
  `draw.test.ts`. Sha in the next update.
- `09be52b` the red for R1 to R4 in `profileBand.test.ts`, committed alone: 7 failed,
  6 passed of 13.
- `c2bb457` this spec and D269.

NEXT: **RUNNING, dispatched 2026-08-18 right after `f344b9e`: `opus-phase-reviewer` on the
whole item.** Phase reviewer rather than the council because this is frontend drawing code
with no live emission path in it, and it closes one item rather than a plan.

- Report path: `docs/vp-band-redraw-review.md`, un-ignored at `.gitignore:195`.
- Commit it is reading: **`f344b9e`**. Its line citations resolve against that revision, so
  use `git show f344b9e:<path>` rather than the working copy if this has moved on.
- Diff it was given: `git diff 09be52b~1...HEAD -- frontend tasks/vp-band-redraw.md`, which is
  the five commits `09be52b`, `9d21759`, `6653952`, `6e0f4be`, `f344b9e`.
- Scope: the containment clamp on the live path, whether the sign is recoverable in every
  state now that colour is its only carrier, the `vpGrey` removal (whose justification this
  spec itself flags as a reading rather than a ruling) and the unmigrated local-storage keys,
  D265 at every substituting branch, both arms against `bands.ts`, test quality including a
  ninth unmutated guard, and `trace-to-request` reported as its own axis.
- Whether it left anything behind: `ls docs/vp-band-redraw-review.md`.

Its report is committed BEFORE anything is done about it. Then the crosshair volume and delta
readout (D266).

Verification command for anything that follows:

    cd frontend
    npx vitest run src/features/chart src/store    # 543 pass
    npx tsc -b ; npx eslint src --max-warnings 0   # both silent

**The council on D268 has reported and it is NEEDS-FIXES**, four majors, no blocker. That work
is Python and does not touch these files, so the two still do not collide, but the deploy hold
now stands on the majors rather than on the wait. See `tasks/vp-bin-granularity.md` NEXT.

---

## What this is

The band the chart draws today is the 65/40 two-sub-band arrangement of `docs/vp-dp-sprint-plan.md`
section 4.3, with a zero rule at the delta sub-band's centre. The operator ruled that arrangement
away on 2026-08-17 and refined the ruling on 2026-08-18. Nothing was built at the time, because the
instruction of 2026-08-17 was to pause before implementing; ruling 10 of 2026-08-18 released that
pause.

**Six rulings land together, on purpose.** `tasks/vp-dp-phase-b.md` NEXT says it in those words:
they are one picture, and splitting them ships intermediate states nobody asked to see. Rulings 1,
2, 3, 4, 6 and 8 are in scope. Ruling 5 shipped as its own item (`tasks/vp-bin-granularity.md`,
D267 and D268). Ruling 7 is scheduled with the heatmap sprint and is not built here.

Source of record, in the order to read them:

- `tasks/operator-rulings.md:661-700` (rulings 1 to 7) and `:703-739` (rulings 8 and 9).
- `docs/vp-dp-sprint-plan.md:296-314`, the ruled box after VD4.
- `tasks/vp-dp-phase-b.md:257-356`, which carries the six measured divergences from the study.
- `docs/gutter-contention.html:353-382` and `:1105-1173`, the layout study itself. This is the
  screenshot ruling 3 says to follow, so it is the design of record for the band's geometry, tags,
  opacities and ground.

---

## The nine items

**R1. One bar per row, right-anchored, the delta drawn coincident inside it.** Ruling 1. The bar's
full length is the unsigned volume total. The delta profile is drawn over it at `|delta|`, from the
same right edge, leaving a coloured tip against the axis with the grey volume remainder continuing
left. No delta sub-band and no zero rule, so `DELTA_W`, `DELTA_HALF_MAX` and `zeroRuleX` all go and
the volume bar gets the whole 105 px.

The delta is clamped to the volume bar's own width. That is not defensive coding for an impossible
payload; it is what "drawn coincident inside it" means, and a delta longer than its bar would not be
an overlay. The producer's own invariant makes the clamp inert in practice: `parseVpBins` takes
`volume` from the wire rather than from `buy + sell` precisely so an unclassified print is not drawn
short (`vpProfile.ts:110-113`), so `|buy - sell| <= buy + sell <= volume` holds in the right
direction on the live path, and `computeClientVp` sums the two sides itself.

**R2. The colourway, with no greyscale option.** Rulings 2 and 8. The volume remainder is grey
always: `mid`, and `ink` on the POC row, which is what `vpGrey` used to select. The delta segment
takes `bull` for positive and `bear` for negative. `vpGrey` and `vpDeltaGrey` are deleted from the
gear, from `VpBandSpec`, from `withOverlayDefaults` and from the popover. C3 is withdrawn, so the
band has one appearance.

**R3. The trio's lines and tags follow the study.** Ruling 3. VAH and VAL stroke in `C.ink`
(`--plot-ink`), POC in `C.acc` (`--heat-mid`). The `0.55` and `0.95` stay where they are, on the
LINE only. The tags take the same colours at full strength, which moves VAH and VAL off `C.mid`.
VD13's deliberate support-against-resistance colouring of the trio is withdrawn with it.

**R4. The tags return to `left + 5`.** Ruling 3, and it falls out of R1: with the volume sub-band
grown to the full 105, `right - PROFILE_W + TAG_INSET` is `band.x + 5` by arithmetic, so the tag-x
expression does not change and the constant it reads does.

**R5. The band gets the study's ground, on the reserved arm only.** `.profile.gutter` is
`--plot-2` (`:359`) and the study's overlay variant sets `background: transparent` (`:1112`). That
maps onto `profileInline`: the reserved column paints a `bg3` ground, the in-plot arm paints none,
because there it sits over the candles. The tag backing moves from `C.bg` to `bg3` for the same
reason, which is the study's `.ptag { background: var(--plot-2) }`.

**R6. No provenance marker anywhere.** Ruling 4. `APPROX`, `PARTIAL` and `SESSION` all stop being
appended to the trio's labels. `VpBandSpec.mark` goes, `composeKeyLevels`'s ` · ${marker}` append
goes, and the two conditionals that read the marker go with it: `drawProfileBand`'s `spec.mark ? []`
and `levelsOverlay.ts`'s `!levels.vpBand.mark`.

**R7. POC, VAH and VAL leave the label gutter unconditionally.** Ruling 6. `levelsOverlay.ts:277`
becomes `if (l.va) return;`, with no reference to the band at all. The state where the trio is drawn
and named nowhere is reachable and accepted; it is recorded at
`docs/chart-gutter-redesign-plan.md:407` and it takes two deliberate settings to reach.

**R8. A hide toggle for the band's name tags.** Ruling 4's second half. A new
`keyLevelsGear.vpTags`, optional and defaulting to true for the same reason `vpProfileBand` is.
When it is off, `drawProfileBand` returns no tags.

**R9. The SESSION fallback moves to the lookback control.** D265. When the requested lookback holds
no loaded bars and the session profile is substituted, the popover's lookback select says so. Built
on the `overlayFloors` pattern: a runtime-only per-product zustand store written where `resolveVp`
runs and read by the popover. Not persisted, for the same reason a floor is not: it is a fact about
the current data, and a persisted one would outlive it.

`APPROX` and `PARTIAL` get no replacement surface. That is ruling 4 as given: the operator does not
want the client-computed provenance narrated. Only `SESSION` differs in kind, because it says the
window on screen is not the window that was asked for.

---

## Not in this item

- **The crosshair volume and delta readout.** D266 rules it in as its own item AFTER the redraw.
- **Ruling 7**, the liquidity levels leaving the label gutter. Scheduled with the heatmap sprint.
- **Ruling 9's per-row numbers.** D266 rules them out. The placement stays on record in
  `tasks/vp-dp-phase-b.md` because it is what a reversal would need.

---

DECIDED:

- **GD10's surviving half is withdrawn, and this is a call taken under ruling 11.**
  `docs/chart-gutter-redesign-plan.md` section 5.6 puts POC's filled-chip treatment on the band's
  name tag. Ruling 3 then said to follow the screenshot, and the screenshot's `.ptag` has one
  treatment for all three names (`:367-376`): coloured text, `--plot-2` backing, no fill and no
  border, with POC distinguished by its colour alone. The two cannot both hold. Ruling 3 is later
  and explicit, GD10's other half was already killed by ruling 6 the same day, and the contradiction
  GD10 existed to resolve is resolved by a stronger route: the register sentence about a filled chip
  taking a dash now has no object at all. Recorded as **D269**.
- **`--plot-2` maps to `bg3`, and that keeps VD13's "no new tokens".** `ChartTokens` already carries
  `bg3` (`tokens.ts:37`, `--bg3`), which is the app's one-step-up panel ground: `#1A1E24` against
  the `#0A0B0D` canvas in the dark theme, `#F1F1ED` against `#F4F4F1` in the light one. Part of
  D269.
- **The tag separation pass stays.** It is not in any ruling, and it is not a divergence from the
  study either: the study draws three tags at fixed mockup rows and never has two converge. On a
  live pane VAH and VAL do converge as the visible range grows, and without the pass one name is
  destroyed outright. Keeping it is the smaller change.
- **`VpBandSpec` keeps `binSize` and the `bins` array unchanged.** The redraw is a draw-side change;
  nothing about what the backend publishes moves. D267 and D268 already moved the grid itself.

OPEN:

- nothing.
