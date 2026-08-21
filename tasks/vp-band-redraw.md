# The profile band redraw

STATUS: **COMPLETE AND GATED.** R1 to R9 built, green and pinned, and **all seven review
        axes have now run across two passes with every finding applied**. Pass one closed
        axes 1, 3, 4, 5 and 6 with one major and eight minors, all applied (`84fc855`,
        `71f2c9d`, `d832788`). Pass two closed axes 2 and 7 with one major and seven minors,
        all applied (`836185d`, `cfc77e4`), as D274 and D275. No blocker was ever raised, no
        finding is outstanding, and a PASS is defined as no blocker and no major (D252).
        550 pass in chart and store, tsc and eslint silent.
        ⚠️ **BOTH reviewers ran with a DEAD shell**, so every finding in both reports is a
        `Read` and `Grep` argument and neither ran a mechanical gate. That is not left as
        the reviewers' caveat: the four checks pass two listed as "could not check" are all
        settled below, by running them.
LAST UPDATED: 2026-08-18, at the close of the axes 2 and 7 findings.

**The four things pass two could not check, and how each was settled.**

1. **The suite, `tsc` and `eslint`.** Run: 550 pass in `src/features/chart src/store`,
   `npx tsc -b` exit 0, `npx eslint src --max-warnings 0` exit 0.
2. **The `5a6ac72` against `64727fe` discrepancy**, which was my error in this file's own
   NEXT block. `git diff --stat 5a6ac72 64727fe` is `.gitignore` plus this file, 2 files
   changed. **Both are doc-only, so no frontend citation in either report moves**, and the
   reviewer's own guess that this was the case is confirmed rather than assumed.
3. **The axis 7 completeness gap**, which was the real one: with no `git diff` the reviewer
   could not enumerate hunks, so it worked the request side completely and the diff side
   only over the files this spec names as touched, and said so. Closed by running the diff.
   `git diff --stat 09be52b~1...HEAD -- frontend` is **22 files**, and four of them appear
   nowhere in the reviewer's CHECKED list: `engine/types.ts`, `overlays/hydrate.ts`,
   `store/overlaySettings.test.ts` and `OverlayPopover.test.tsx`. All four read, and all
   four trace: `types.ts` is `grey`/`deltaGrey`/`mark` out and `tags` in, which is R2, R6
   and R8 verbatim; the two test files are the same three rulings plus D265's fallback
   notice; and `hydrate.ts` is **not this item at all**, it is `77c9b06`, a comment-only
   correction belonging to the bin-granularity item, which falls inside the range only
   because the range starts at `09be52b~1`. **No unaccounted hunk.**
4. **A2-3's mutation argument**, that flipping `sign` fails a test while changing no pixel.
   Moot rather than run: D274 deleted the field and both assertions.

DONE (committed, newest first, each line with its sha):

- `cfc77e4` the axes 2 and 7 minors. `ProfileBandRect.sign` deleted with its two
  assertions (A2-3/A7-U1): VD4's carrier, orphaned by ruling 1 removing the zero rule that
  read it, and ruling 12's withdrawal of the crosshair readout closes the one reading under
  which it was a hook rather than dead. A2-1 and A2-2 narrowed in both places, and ruling 12
  is what makes the narrowed form say *permanent* rather than *until the next item*: colour
  is the sign's only carrier, `data-updown="cb"` is the whole accessibility answer, and it
  is off by default. A7-U2's unreachable divide guard KEPT with the prior decision written
  at it, after two reviews raised the same branch. A7-M3's orphan comment reworded, and the
  plan sentence that sent the gutter row fill onto both arms corrected in place.
- `836185d` D274's two geometry calls, the review's only major and its one misread. The
  volume bar takes the study's 2 % floor from the same expression the 0.9 came from; the
  TIP deliberately takes none, because ruling 1 draws it at `|delta|` and a floor there
  reads a balanced row as a lean. `ROW_FILL` becomes per arm at the study's own 0.66 and
  0.74, and `POC_ROW_FILL` stays one number because its rule outranks the gutter rule on
  specificity. **The engine case moving 0.74 to 0.66 IS the finding**, not a consequence of
  it: that pane is the in-plot arm, proved independently by its alpha, so the old
  expectation had encoded the gutter value on the arm the study exempts. Five mutations,
  five kills, and the pre-change expression is caught ONLY by the two new assertions, which
  is why an arm constant needs a case on each side.
- `1c004c8` the red for both, committed alone: 2 failed, 16 passed. 0.63 px against the
  2.1 px floor, and 4.92 against 4.28 on the arm.
- `76e0dcc` D274 and D275 in `docs/work-inventory.md`, allocated and committed alone.
- `36fed17` the axes 2 and 7 report and the call on each of its eight findings, written
  down before any of them was applied so the close is a check against a committed list.

- `d832788` D273: the review's last two minors, M3 and M8, which D271 had held for the
  operator. Ruling 11 hands that class back for the absence, so both are applied as
  recommended rather than waiting. M3 makes the tag backing per arm, `C.bg` in the plot and
  `C.bg3` in the reserved band: the backing exists to punch the hole the dashed line reads
  through, so it matches whatever sits behind the name, and on the reserved arm that ground
  IS `bg3`, which is D269 followed literally. In the plot there is no ground, because the
  study sets its overlay variant transparent, so the same colour was a lighter chip over the
  candles. M8 rewords the D265 fallback notice off the branch that cannot fire and onto a
  sentence true on all four. **Both are colour and copy, so both are exempt from red before
  green**; the arm conditional is pinned anyway by a PAIR of cases, because neither alone is
  load-bearing. The new reserved-arm case separates the band ground from the tag backings by
  WIDTH rather than by colour, since on that arm both are `bg3`. Two mutations, two kills,
  and each mutant is killed by a different case, which is the pair working. 548 pass in
  chart and store, tsc and eslint silent.
- `aaa0d3f` D273 in `docs/work-inventory.md`, allocated and committed alone ahead of the
  edits that cite it.
- `139c0e6` D270 and D271 in `docs/work-inventory.md`, committed alone so the numbers stop
  being claimable by the other session.
- `71f2c9d` the review's minors, six of eight. M1 the exported constant's stale 65/40
  docstring, the last one left in `src` outside the plans. M2 a comment that promised a
  cleanup which does not happen: the field-by-field rebuild does drop a retired key, but it
  is reached from localStorage only through persist's `migrate`, which fires only on a
  version change, and the version is unchanged; the dead keys survive and are inert because
  nothing reads them, which is also why `vpTags` has to default at its read sites. M4 a case
  named for the divide guard that returns thirteen lines above it. M5 and M6 two unpinned
  guards, one case each and both mutated: the one-pixel row floor, which binds below a
  2.70 px bin extent and without which the densest rows draw at `h <= 0` and vanish, and the
  zero-volume clause, which is also what makes the divide guard unreachable. M7 the tone
  filter read the whole canvas op log, and the session shading is `mix(C.mid, 0.045)`, an
  identical triple to a `mid` volume bar once `rgbOf` discards the alpha; the alpha now joins
  the filter. Not the x extent, because a bar drawn outside the band must fail an assertion
  rather than leave the set. Two mutations, two kills. Suite 1515, tsc clean.
- `84fc855` the review's F1, which is its only major and the ninth guard this spec's own
  mutation list never enumerated. The volume bar is pushed and painted before the tip inside
  it, the module states that dependency twice, and nothing could tell that order from its
  reverse: both helpers preserve order within a kind and discard the interleaving between
  them, and the two cases that pair a tip with its bar look it up in a Map keyed on the row.
  **Confirmed by running the mutation the reviewer could not run**: with the delta drawn
  first, all 137 tests in the three files passed. Live it is not cosmetic, because both
  rects are opaque on the reserved arm, so the tip is hidden rather than blended and the
  delta profile disappears for every row in the value area. Two guards for two seams, the
  layout array and the op log; both mutants killed (1 failed and 2 failed).
- `b3c9843` the review report itself, plus `docs/vp-hydrate-stale-session-review.md`, which
  had been sitting on disk with NO negation line at all and was invisible to git. That is the
  loss the write-it-first rule exists to prevent and it had already happened; raised rather
  than carried.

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

NEXT: **NOTHING ON THIS ITEM. IT IS CLOSED.** The crosshair volume and delta readout that used
to stand here was WITHDRAWN by operator ruling 12 of 2026-08-18 (*"btw theres no need for the
crosshair volume and delta readout, we can drop this"*), never built, and its spec is a tombstone
at `tasks/vp-crosshair-readout.md`. **So this item was the last of tier 3**, and the next command
is tier 4's, from `tasks/book-persistence-plan.md`'s own STATUS.

⚠️ **One thing to carry out of here rather than leave buried in a closed item.** The withdrawal
reached A2-1 and A2-2 and changed how they were fixed. Both findings' proposed wording pointed at
the readout as the coming second carrier for the delta sign, on the argument that a printed signed
number is legible in all four states where the colour is not. With it gone, **colour is the sign's
only carrier permanently, and `data-updown="cb"` is the whole of the colour-vision answer while
being off by default** (`store/theme.ts:45`). The default `classic` palette is the one this repo's
own `tokens.css:211-213` measures as separating at .050 to .070 under deuteranopia against .302 to
.351 for `cb`. That is a live product fact rather than a finding, it is written at
`profileBand.ts`'s docstring where a reader will meet it, and it is the thing to revisit if the
operator ever asks why a trader could not read the lean.

**The axes 2 and 7 review LANDED and is a REAL verdict, not a partial: NEEDS-FIXES, one major
and seven minors, no blocker.** Report at `docs/vp-band-redraw-review-axes-2-7.md`, un-ignored
at `.gitignore:196`, written by `opus-phase-reviewer` against **`64727fe`**, so its citations
resolve with `git show 64727fe:<path>` if this tree has moved on. It read the whole of
`profileBand.ts`, `bands.ts`, `tokens.css` and `profileBand.test.ts`, plus all five artifacts
the dead review never opened, and reports all five clean.

⚠️ **Two things about it a later reader has to know.** Its own STATUS block flags a
discrepancy: this file said the reviewer read `5a6ac72` when the brief pinned `64727fe`, which
is my error and is corrected here. Both are doc-only commits later than the last frontend
commit `d832788`, so every citation resolves against either and nothing in the report moves.
And **its shell was dead the same way the first reviewer's was**: six probes, two of them
side-effect probes proving commands do not execute at all, so `git diff`, `vitest`, `tsc` and
`eslint` all returned empty and every finding is a `Read` and `Grep` argument. The one real
limitation that creates is on axis 7, which it states rather than papers over: without
`git diff` it cannot enumerate hunks, so it worked the request side completely and the diff
side only over the files this spec names as touched.

**The findings and the call on each:**

| id | severity | call |
| --- | --- | --- |
| A7-M1 | major | APPLIED. The study's `Math.max(2, ...)` minimum bar width was not carried. |
| A7-X1 | minor | APPLIED, and it is the study's own per-arm rule, not a new picture. |
| A2-1 | minor | APPLIED. Two absolute sentences narrowed to what their premise supports. |
| A2-2 | minor | Closed BY A2-1; the reviewer's own fix for it is that narrowing. |
| A2-3 / A7-U1 | minor | APPLIED. `sign` deleted; it is not D266's hook. |
| A7-M3 | minor | APPLIED. The orphan comment reworded. |
| A7-M2 | minor | APPLIED as a decision row, D275. |
| A7-U2 | minor | KEPT deliberately, and the reason written at the branch so a third reviewer does not raise it a third time. |

**The review DIED PARTWAY and this is the state it left, written out because the agent cannot
be resumed and a later reader must not read its report as a verdict.** `opus-phase-reviewer`
was dispatched right after `f344b9e` and terminated on the monthly spend limit, the same
failure that killed gate 9 on the implementation-order plan. It flushed its findings first,
so the report at `docs/vp-band-redraw-review.md` is real work and not a stub, and its own
STATUS block says exactly how far it got.

- Report path: `docs/vp-band-redraw-review.md`, committed at `b3c9843`, un-ignored at
  `.gitignore:195`.
- Commit it read: **`f344b9e`**. Its line citations resolve against that revision, so use
  `git show f344b9e:<path>` rather than the working copy, which has moved four commits on.
- Diff it was given: `git diff 09be52b~1...HEAD -- frontend tasks/vp-band-redraw.md`.
- **Closed axes: 1, 3, 4, 5, 6.** One major (F1) and eight minors.
- **NEVER RUN: axis 2** (whether the sign is recoverable in every state now that colour is its
  only carrier; the near-zero and sub-pixel tip case is analysed in its notes but unwritten,
  and no print-stylesheet check was done) **and axis 7** (`trace-to-request`, the three
  missing/unasked/misread lists). Four test files were also unread: `bands.test.ts`,
  `keyLevels.test.ts`, `compose.test.ts`, `vpFallback.test.ts`, plus `chart.css`.
- It ran with a DEAD `Bash` tool, so every finding is a `Read` and `Grep` argument. F1 in
  particular was reasoned rather than executed; I executed it and it holds.

**So R1 to R9 are complete and applied, and the ITEM is unreviewed on two axes.** Re-running
those two is cheap and needs no fresh context on the rest: hand a new reviewer the same diff
and scope it to axis 2 and axis 7 alone, with `docs/vp-band-redraw-review.md` attached so it
does not repeat the six closed axes.

Verification command for anything that follows:

    cd frontend
    npx vitest run src/features/chart src/store    # 548 pass at d832788
    npx tsc -b ; npx eslint src --max-warnings 0   # both silent

**The D268 bin-granularity item is CLOSED and deployed** at `95180b6-dirty`, all four council
majors and all three Fable minors applied and verified in the running containers. That work is
Python and never touched these files, so the two never collided, and the deploy hold it carried
is gone. See `tasks/vp-bin-granularity.md`.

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
~~`docs/chart-gutter-redesign-plan.md:407`~~ `docs/chart-gutter-redesign-plan.md:413` at `0de3030`
and it takes two deliberate settings to reach. (Repointed 2026-08-21 by D338. It was `:407` and
exact at `6e0f4be`; the plan has grown since, so this is drift and the pin is what stops it
recurring.)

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
