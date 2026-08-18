# VP/DP band redraw - review axes 2 and 7

```
STATUS: complete
LAST UPDATED: everything below is on disk. Axis 2 (three findings, four refuted), axis 7 (three lists,
              six findings, three refuted), the cull, the verdict and the what-I-could-not-check list.
COMMIT READ: 64727fe (pinned by the brief). Working-tree reads are presumed equal to 64727fe and that
             presumption is UNVERIFIED, because `git` cannot be run in this session (see below).
             NOTE a discrepancy the caller should resolve: `tasks/vp-band-redraw.md:99` says the commit
             this reviewer reads is `5a6ac72`, while the brief pinned `64727fe`. The last commit either
             document names as carrying frontend work is `d832788`, so both are presumably later
             doc-only commits and the frontend citations below resolve against either. I could not
             check.
AXES IN SCOPE: 2 (is the sign recoverable in every state) and 7 (trace-to-request). Axes 1, 3, 4, 5, 6
               were closed by the prior run and are NOT re-reviewed.
CHECKED (and clean where not named in a finding):
  docs/vp-band-redraw-review.md (whole); engine/profileBand.ts (whole); engine/bands.ts (whole);
  engine/tokens.ts (whole); engine/profileBand.test.ts (whole, 15 cases);
  engine/ChartEngine.test.ts:1630-1920 (the VP/DP block); ChartEngine.ts:1020-1150 (draw order and the
  candle pass); ChartEngine.ts:217 (the data-updown MutationObserver); engine/levelsOverlay.ts:84-128
  and :272-280; overlays/vpProfile.ts (whole); overlays/compose.ts:60-120; overlays/keyLevels.ts:94-103;
  useOverlayData.ts:110-160 and :250-260, :660-670; store/vpFallback.ts (whole);
  store/overlaySettings.ts:44-52, :133, :205-225; OverlayPopover.tsx:190-250;
  theme/tokens.css (whole); theme/base.css; store/theme.ts:40-52;
  the five artifacts the prior run never opened: engine/bands.test.ts (whole, CLEAN),
  store/vpFallback.test.ts (whole, CLEAN), overlays/compose.test.ts (the vpBand gate block, CLEAN),
  overlays/keyLevels.test.ts (the POC/VAH/VAL and marker blocks, CLEAN),
  features/chart/chart.css:200-220 and :325-340 (`.ov-note`, CLEAN);
  overlays/draw.test.ts:1030-1130 (the D273 tag pair, CLEAN and correctly pinned);
  tasks/operator-rulings.md:630-760; tasks/vp-band-redraw.md (whole);
  tasks/vp-dp-phase-b.md:250-364; docs/vp-dp-sprint-plan.md:288-315;
  docs/gutter-contention.html:345-390 and :1100-1175;
  docs/work-inventory.md rows D265, D266, D267, D268, D269, D270, D271, D273;
  greps: `\bsign\b`, `@media print|forced-colors|prefers-contrast`, `APPROX|PARTIAL`,
  `useVpFellBack|useVpFallbackStore`, `mark|vpGrey|vpDeltaGrey|vpTags|l\.va|vpBand`, all over frontend/src.
CONFIRMED: axis 2 - A2-1, A2-2, A2-3 (all minor).
           axis 7 - MISSING A7-M1 (major), A7-M2, A7-M3 (minor); UNASKED A7-U1, A7-U2 (minor);
                    MISREAD A7-X1 (minor, judgement call).
REFUTED: 4 on axis 2, 3 on axis 7. Listed in full under each axis; none deleted.
OUTSTANDING: nothing I set out to do. NOT DONE and not doable here: every mechanical gate, because the
             shell is dead. `npx vitest`, `npx tsc -b`, `npx eslint` and `git diff` were all attempted
             and all returned nothing.
```

## Shape and tooling

Single leg (Opus 5, xhigh).

**The `Bash` tool is DEAD in this session, exactly as it was for the prior reviewer.** Probed six
ways before concluding, including twice at the very end:

1. `echo hello-bash-works` - "(Bash completed with no output)".
2. `pwd; echo "A"; ls | head -3` with `dangerouslyDisableSandbox: true` - same.
3. `node --version` - same.
4. A side-effect probe, `git rev-parse HEAD > <scratchpad>/head.txt 2>&1; echo done`, then a `Read`
   of that path: **the file does not exist**. So the commands are not merely losing their stdout;
   they are not executing at all.
5. `cd frontend && npx vitest run src/features/chart src/store` at a 300 s timeout, at the end of the
   run - same empty return.
6. A second side-effect probe, a `sed -i` against this very report file, followed by a `Grep` of the
   line it targets: **unchanged**. Confirms 4 on a second file and a second binary.

Consequence, stated plainly and up front because the brief was explicit that this run should settle
things by running them: **this review is static, the same as the one it is continuing.** Every
mechanical gate the brief named is unavailable:

- **Could not run:** `git diff 09be52b~1...HEAD`, `git show 64727fe:<path>`, `git log`,
  `npx vitest run src/features/chart src/store`, `npx tsc -b`, `npx eslint src --max-warnings 0`,
  and any scratch render of the boundary state.
- **Could run:** `Read`, `Grep`, `Glob`.

Every finding below says whether it rests on reading alone. Where a finding could be settled by a
run, the exact command is given so the caller can settle it in seconds. The colour arithmetic in A2-2
is hand-computed from the hex values in `theme/tokens.css` and is flagged as such.

**One consequence for axis 7 specifically, and it is a real limitation of this pass.**
`trace-to-request`'s completion criterion is "every hunk in the diff is accounted for". Without
`git diff` I cannot enumerate hunks. What I did instead: took the nine items R1 to R9 from
`tasks/vp-band-redraw.md` and the six operator rulings behind them, checked each against the tree,
and then read the whole of `profileBand.ts`, `bands.ts`, `vpFallback.ts` and the changed regions of
`compose.ts`, `keyLevels.ts`, `levelsOverlay.ts`, `useOverlayData.ts`, `overlaySettings.ts` and
`OverlayPopover.tsx` looking for anything no request line reaches. That covers the request side of
the criterion completely and the diff side only for the files the spec names as touched. **A hunk in
a file the spec does not name would be invisible to me.** Stated as a gap rather than papered over.

---

## Axis 2 - is the sign recoverable in every state?

### The state map, before the findings

Ruling 1 put both profiles on one right-anchored bar, so the delta has no geometric carrier. Ruling 2
made the volume remainder grey unconditionally, and ruling 8 deleted the greyscale option. What
remains is `tone: positive ? 'bull' : 'bear'` (`profileBand.ts:190`), resolved at draw time through
`mix(C[bar.tone], ...)` (`:263`). Nothing else in the drawn output varies with the sign: the tip's
`x`, `y`, `w` and `h` are all functions of `|delta|` and the row, and `drawProfileBand` reads only
`bar.tone` and `bar.strong`.

Answering the brief's four questions directly, with what the code does rather than what it intends:

- **Exactly-zero delta.** `profileBand.ts:173` is `if (bin.delta === 0) continue;`, so a zero-delta
  bin draws its grey volume bar and no tip at all. That is **distinguishable from "no data"**,
  because "no data" is not a zero-delta row: a bin with `volume <= 0` is culled at `:136` before it
  can reach the loop, and a bin whose price is off the visible range is culled by the same
  expression, so an absent row and a tipless row are two different pictures. This is pinned:
  `profileBand.test.ts:263-272` ('drops a bin that traded nothing, before it can reach the scale')
  asserts three volume bars and two delta bars from four bins.
- **Unknown lean.** There is no path that yields `volume > 0` with an unresolvable delta.
  `parseVpBins` **drops** a bucket missing or non-numeric on any of the four fields
  (`vpProfile.ts:129`), and `computeClientVp` derives `delta` as `acc.buy - acc.sell` from the same
  accumulator it derives `volume` from (`:175`). See the refuted list for the one shape that looked
  like a counter-example.
- **Sub-pixel tip.** No floor. `deltaW = Math.abs(bin.delta) * perContract` with
  `perContract = 0.9 * 105 / maxVolume`, so `deltaW < 1 px` whenever `|delta| / maxVolume < 1/94.5`,
  about 1.06 %. This contrasts with the ROW height, which does have a floor
  (`Math.max(1, extent * fill - 1)`, `:371`) that the prior review's M5 got a test for
  (`profileBand.test.ts:250-261`). The asymmetry is real. It is not, on the arithmetic, a defect on
  the TIP; see the refuted list. It **is** a defect on the BAR, and that is axis 7's A7-M1, which is
  where the concrete fix for this whole question lives.
- **Recoverable from anything other than the tone.** No. Position carries `|delta|` and not its
  sign; there is no axis, no zero rule, no label, and the crosshair readout is D266 and unbuilt.
  `ProfileBandRect.sign` exists but never reaches a pixel (A2-3).

### [minor] A2-1. `frontend/src/features/chart/engine/profileBand.ts:30-33`, and the same claim at `frontend/src/features/chart/engine/ChartEngine.test.ts:1755-1757`

**Both places assert that the sign is never unreadable, and both get there by a step that does not
follow. Four states exist in which the colour is present and the sign is not readable.**

`profileBand.ts:30-33`:

    Ruling 8 removed the greyscale option rather than choosing a carrier for it, so there is
    no state in which that colour can be erased, and `data-updown="cb"` re-tints both tokens
    at the theme level, so colour-vision accessibility never depended on the toggle either.

`ChartEngine.test.ts:1755-1757`:

    The sign is carried by the colour and by nothing else, which is what makes ruling 8
    load-bearing: with the greyscale option withdrawn there is no state in which the
    colour is absent, so there is no state in which the sign is unreadable.

The premise ("the colour is never absent") is true and I am not disputing it. The conclusion ("the
sign is never unreadable") needs the extra step that a present colour is a legible one, and that is
where the four states live:

1. **The default up/down palette is the one this repo measures as the worst for CVD.**
   `store/theme.ts:45` initialises `updown: 'classic'`, which is `--bull:#35A26C` against
   `--bear:#E5484D` (`tokens.css:13-14`). `tokens.css:211-213` states the measurement in its own
   words: green/red "separates at only .050 to .070 under simulated deuteranopia against .302 to
   .351 here". So on stock settings a deuteranopic trader has no carrier for the sign at all.
   `data-updown="cb"` does fix it (`tokens.css:132`, blue/orange), it is correctly wired to the
   canvas (`ChartEngine.ts:217` observes `data-updown` and `readTokens()` re-reads per draw), and it
   is opt-in and off by default. The docstring's "never depended on the toggle" is true of the
   *greyscale* toggle it is discussing, and reads as "CVD is handled", which it is only after a
   setting is changed. **This is not a re-litigation of ruling 8** - the operator ruled the carrier
   and it stands. It is that the code tells the next reader the question is closed when the repo's
   own numbers say it is closed in one of two default states.
2. **Greyscale reproduction.** See A2-2; both tones land within a few luminance points of each other
   in every palette.
3. **Sub-pixel tip.** Bounded (see the refuted list), but it is a state where the colour is present
   in the model and paints essentially nothing.
4. **The in-plot arm outside the value area.** `alpha = INLINE_ALPHA * WEAK_ALPHA = 0.204` (`:235`,
   `:263`), and on that arm the band is painted at `ChartEngine.ts:1068`, **before** the candle pass
   at `:1077-1093`, so the candles paint over it (the module says so itself at `:207-210`, "the bars
   sit behind the candles"). Two things compound there. The tips are right-anchored to `b.plotW`,
   which is where the newest candles are; and the candles are painted in `C.bull` / `C.bear` at full
   opacity (`ChartEngine.ts:1082-1092`), the **same two tokens** the tips use. So the occluder and
   the occluded are one colour pair, and a tip narrower than about half a candle body is gone under
   it. This is a consequence of ruling 1 (right-anchored) plus VD12 (pre-price layer), both ruled,
   so it is not itself a defect. It is a fourth counter-example to the sentence.

**Severity minor, and deliberately so.** Nothing here asks for a code change: the carrier is the
operator's ruling, the CVD mode exists and is wired correctly, and the z-order is VD12. What is
wrong is that two documents in the change tell the next reader the question is answered. A reader
who wants to add a second carrier later - D266's crosshair readout is exactly that - will read
these two paragraphs and conclude there is nothing to carry.

**Fix.** Narrow both sentences to what the premise supports. Something of the shape "there is no
state in which the colour is *absent*; it can still be hard to read, and the states where it is are
the default green/red palette under deuteranopia (`tokens.css:211-213`), a sub-pixel tip, and the
in-plot arm's 0.204 alpha behind same-coloured candles" would be true and would leave the hook for
D266 visible. The `ChartEngine.test.ts` comment needs the same cut; it is the stronger of the two,
because a test comment asserting an absolute is what makes a later reader stop looking.

Verified by reading only. Every line quoted above is quoted verbatim; the draw-order claim is
`ChartEngine.ts:1068` against `:1077`.

### [minor] A2-2. `frontend/src/theme/tokens.css:13-14`, `:99-100`, `:132`, `:172-175`, `:214-215`, against `frontend/src/features/chart/engine/profileBand.ts:263`

**Greyscale reproduction collapses `bull` and `bear` into the same ink in every one of the up/down
palettes, and there is no print stylesheet and no forced-colours handling anywhere in `frontend/`.**
The brief asked me to report this plainly rather than assume it either way, so:

**No handling exists.** A grep across the whole of `frontend/` for `@media print`, `forced-colors`
and `prefers-contrast` returns **zero hits**. The only media queries in the tree are
`prefers-color-scheme` and `prefers-reduced-motion` (four sites, all animation). There is no
`print.css`, and the 25 CSS files under `frontend/src` contain no print block.

**The collapse, computed by hand from the hex values** (WCAG relative luminance, linearised sRGB;
flagged as hand arithmetic because there is no shell to run it):

| palette | bull | bear | Y(bull) | Y(bear) | ratio between them |
| --- | --- | --- | --- | --- | --- |
| house classic dark (the DEFAULT) | `#35A26C` | `#E5484D` | 0.277 | 0.218 | 1.22 |
| house cb dark | `#3D8FD9` | `#CC7A1C` | 0.256 | 0.268 | 1.04 |
| custom cb dark | `#028CFF` | `#FF6E00` | ~0.23 | ~0.30 | ~1.2 |
| house bluered dark | `#4965E3` | `#E5484D` (inherited) | ~0.19 | 0.218 | ~1.1 |

Anything under about 1.5 is not a distinction on paper. The accessibility mode is the **worst** of
them at 1.04, which is the counterintuitive part and the reason it is worth writing down: `cb`
separates the pair on the blue-yellow axis precisely by matching them on lightness, and lightness is
the only thing a greyscale device keeps. `tokens.css:150-156` records that both cb-dark values were
deliberately moved to sit closer in okL, so the collapse is a direct consequence of a tuning
decision that is correct for its own purpose.

**Two things this is NOT, so the severity is honest.** `forced-colors` (Windows high contrast) does
not reach this band at all: the band is canvas pixels, and forced-colors remaps CSS properties, not
bitmap content, so nothing there erases the tones; it also does not override CSS custom properties,
so `readTokens()` still returns the authored values. And a trading terminal is not a document that
gets printed, so the practical exposure is a screenshot pasted into a monochrome report rather than
a daily workflow.

**Fix.** Given the exposure, the honest fix is documentation and not code: strike the absolute in
A2-1 and let the sentence name greyscale as one of the states. If the operator ever wants print to
work, the cheap carrier is the one D266 is already building - a crosshair readout that prints the
signed number - and not a second visual channel in the band.

Verified by reading (`tokens.css` in full, `frontend/` grep) plus hand arithmetic. **The one command
that would settle the table**, if a shell comes back: a six-line Node script over the ten hex values
computing WCAG luminance. Nothing in my conclusion turns on rows 3 and 4, which are marked
approximate; rows 1 and 2 are the load-bearing ones and are computed in full.

### [minor] A2-3. `frontend/src/features/chart/engine/profileBand.ts:94-95`, `:167`, `:189`; asserted at `frontend/src/features/chart/engine/profileBand.test.ts:127` and `:132`

**`ProfileBandRect.sign` is written on every rect, asserted by a test, and read by no production
consumer. It is also exactly redundant with `tone`.** (Cross-listed as axis 7's A7-U1, where the
reason it exists at all belongs.)

A grep for `\bsign\b` across the whole of `frontend/src` returns, for this module, only the three
write sites and the two test assertions. `drawProfileBand` reads `bar.tone` and `bar.strong`
(`:263`) and nothing else; no other file imports `ProfileBandRect`.

The redundancy is exact, from the same boolean two lines apart:

    const positive = bin.delta > 0;
    ...
      sign: positive ? 1 : -1,
      tone: positive ? 'bull' : 'bear',

**The test half is the sharper part**, and it is a `pin-the-defect` point the prior review did not
reach. `profileBand.test.ts:127` is

    expect(deltaBars(bars).map((b) => b.sign)).toEqual([-1, 1]);

inside a case named 'carries the delta sign in the segment colour'. Mutate `sign: positive ? 1 : -1`
to `sign: positive ? -1 : 1` and that assertion fails - but **nothing a trader can see changes**,
because no drawn pixel depends on `sign`. A guard whose only failure mode is invisible to the
product is a guard on the test's own fixture. The line above it, `expect(...map(b => b.tone))
.toEqual(['bear', 'bull'])`, is the real guard and it is already there, which is why deleting the
two `sign` assertions costs the case nothing.

**Two readings, and I am naming both rather than picking silently.** (a) `sign` is dead and goes,
with its two assertions; (b) `sign` is deliberately kept as the hook D266's crosshair readout will
use to print the signed number. Reading (b) is defensible but it is not what the code says: the
field's own comment (`:94`) explains the `0` on volume bars and says nothing about a future
consumer, and D266 is the next item rather than a shipped one, so today it is speculative under the
simplicity rule.

**Fix.** Either delete `sign` from the interface, its three write sites and the two assertions at
`profileBand.test.ts:127` and `:132`; or keep it and write the D266 reason into `:94`. Do not leave
it as it stands.

Verified by reading and by grep (`\bsign\b` over `frontend/src`, 40 hits, none of them a production
read of this field). The mutation argument is reasoned, not executed; one
`npx vitest run src/features/chart/engine/profileBand.test.ts` with the ternary flipped settles it.

### Refuted on axis 2 (4)

- **"Exactly-zero delta is indistinguishable from missing delta data."** The shape that would make
  this true is a bin with `volume > 0` and `buy === sell === 0`, which `parseVpBins` explicitly
  contemplates: `vpProfile.ts:110-113` takes `volume` from the producer rather than summing the
  sides so that "volume with no resolvable aggressor would otherwise be drawn shorter than it is".
  That state is **unreachable**, because the producer makes `volume === buy + sell` an identity:
  `_add_volume` increments `total_volume` and exactly one side on the same call
  (`src/booksmart/indicators/volume_profile/tracker.py:350-356`, quoted in the prior review's
  refuted list), so `buy === sell === 0` implies `volume === 0`, which `profileBand.ts:136` culls.
  The client path computes `volume: acc.buy + acc.sell` outright (`vpProfile.ts:175`). Refuted.
- **"A sub-pixel delta TIP silently loses the sign on a legible row."** The arithmetic bounds it out
  of significance. `deltaW / volW === |delta| / volume` exactly, both sides carrying the same
  `perContract` factor. So `deltaW < 1 px` on a bar that is itself 3 px long requires
  `|delta| / volume < 1/3`; on the full-length POC bar (94.5 px) it requires `|delta| / volume <
  1.06 %`. The tip only disappears where the lean is genuinely small **or** where the bar holding it
  is already near-invisible, and the second case is the one A7-M1 is about, so it is reported there
  rather than here. Adding a `Math.max(1, deltaW)` floor would also break ruling 1's
  proportionality, since the operator ruled the tip is drawn "at `|delta|`". Refuted as a defect on
  the tip; it survives only as one of A2-1's four counter-examples to an absolute sentence.
- **"`forced-colors` erases the tones."** It does not reach canvas bitmap content and it does not
  override CSS custom properties, so `readTokens()` still returns the authored `--bull` / `--bear`.
  Refuted; only greyscale reproduction survives, as A2-2.
- **"`toned()` still collides with the session shading" (would have been a re-raise of the prior
  review's M7).** M7 is applied and applied correctly: `ChartEngine.test.ts:1670-1677` now intersects
  the tone filter with `BAND_ALPHAS = [1, 0.6, 0.34, 0.34 * 0.6]`, and the session shading is
  `mix(C.mid, 0.045)`, excluded. The four values are exactly the products of `STRONG_ALPHA` /
  `WEAK_ALPHA` with the two arm alphas, so no real band rect is excluded either, and the raw-hex
  candle fills (`ChartEngine.ts:1082`) cannot parse into a match. Refuted.

---

## Axis 7 - `trace-to-request`

**Request sources used, most authoritative first:** the operator's own words at
`tasks/operator-rulings.md:661-700` (rulings 1 to 7) and `:703-739` (rulings 8 and 9), plus rulings
10 and 11 at `:743-759`; the spec `tasks/vp-band-redraw.md` "The nine items"; the six measured
divergences at `tasks/vp-dp-phase-b.md:271-362`; the ruled box at `docs/vp-dp-sprint-plan.md:296-314`;
the layout study at `docs/gutter-contention.html:353-382` and `:1105-1173`, which ruling 3 makes the
design of record for the band's geometry, tags, opacities and ground; and decision rows D265, D266,
D269, D270, D271, D273 in `docs/work-inventory.md`.

**Per the brief, ruling 5 (`tasks/vp-bin-granularity.md`, D267/D268/D272) and ruling 7 (heatmap
sprint) are out of scope here and are not counted Missing.**

**All nine spec items are present.** R1 `profileBand.ts:154-192`; R2 `:168-170` and `:190` with the
gear keys gone from `overlaySettings.ts:44-52`; R3 `levelsOverlay.ts:90` and `:128` plus
`profileBand.ts:346`; R4 `profileBand.ts:57` and `:194`; R5 `profileBand.ts:243-246`; R6
`keyLevels.ts:98-102` with no `mark` surviving anywhere in `frontend/src`; R7 `levelsOverlay.ts:278`
is a bare `if (l.va) return;`; R8 `compose.ts:118` and `OverlayPopover.tsx:236-241`; R9
`store/vpFallback.ts` plus `OverlayPopover.tsx:225-229` and `chart.css:329`. The three lists below
are what does not trace.

### Missing (3)

#### [major] A7-M1. The study's minimum bar width is not carried, and it is not recorded as a divergence

**Request line**, `docs/gutter-contention.html:1129`, which is the exact line the implementation
cites as its source for `BAR_FILL`:

    bar.style.width = Math.max(2, Math.round(90 * m.VOL[i] / m.MAXVOL)) + "%";

**Hunk**, `frontend/src/features/chart/engine/profileBand.ts:49-50` and `:152`, `:159`:

    /** Longest bar, as a share of the band (study `:1129`). */
    const BAR_FILL = 0.9;
    ...
    const perContract = maxVolume > 0 ? (BAR_FILL * PROFILE_W) / maxVolume : 0;
    ...
    const volW = bin.volume * perContract;

**The 90 was carried and the `Math.max(2, ...)` was not.** One expression, one citation, half
shipped. And it is cited a second time, at `profileBand.ts:39-42`, in the sentence that enumerates
what came from the study: "The proportions (0.74 of the row, 0.88 for the POC row, 0.9 of the band,
the tag 5 px in from the band's left edge) are carried from the layout study
(`docs/gutter-contention.html:360`, `:365`, `:367`, `:1129`) as the study's values, not as rulings of
their own."

**Why this is Missing and not a style point: the item's own discipline is to record every
divergence, and it did so six times plus twice more.** `tasks/vp-dp-phase-b.md:279-289` is a table
headed "Six divergences, measured against the study's source", and `:262-269` records two further
`.ptag` values "deliberately NOT carried" with the reason for each, both also written at the
constants in `profileBand.ts:69-73`. The bar-width floor appears in neither list. So this is not a
recorded decision that I disagree with; it is a piece of the design of record that left no trace on
either side.

**What it costs live.** `deltaW` aside, the BAR itself is `volume * 0.9 * 105 / maxVolume`, so a bin
under about 1.06 % of the profile's maximum draws under one pixel of width. The row's height is
floored at 1 px (`:371`) but its width is not, so those rows render as a fractional-coverage sliver
and effectively vanish. The study's 2 % floor is 2.1 px on a 105 px band and keeps every non-empty
bin visible, which is what makes a profile read as a continuous silhouette rather than as a few
spikes.

**D268 has already made this worse and it is deployed.** `tasks/vp-band-redraw.md:142` records the
bin-granularity item as closed and deployed; D268 targets about 80 bars a session against a measured
16.8 (ES), 26.9 (NQ) and 38.4 (GC) before it. More bins over the same tape means each tail bin is a
smaller share of the peak, so the fraction of the profile falling under 1.06 % of `maxVolume` is
strictly larger now than it was when this code was written.

**And the same reasoning was already accepted on the other axis, in this same change.** The prior
review's M5 got a fix and a test precisely because "without it those rows come out at `h <= 0`,
canvas paints nothing for a non-positive height, and the busiest part of the band silently stops
rendering while the sparse rows above and below stay" (`profileBand.test.ts:250-261`). That is the
identical argument on the width, and the study wrote the floor down.

**The counter-argument, stated so the caller can downgrade this if they take it.** The study is DOM
and uses an integer percent, so `Math.round` alone would zero anything under 0.5 %, and `Math.max(2,
...)` could be read as a de-zero rather than as a design floor. Against that: 2 % is roughly three
times the de-zero threshold, which reads as deliberate headroom, and canvas has the same problem in
a softer form (a 0.2 px rect is a 20 %-coverage sliver, not nothing, but it is not a bar either). I
have called it a major on the strength of the uncarried-and-unrecorded half of a cited line plus the
live consequence; a reader who takes the artefact reading should still want the divergence written
down, which makes it a minor rather than nothing.

**Fix.** One expression, at `profileBand.ts:159`:

    const volW = Math.max(BAR_MIN, bin.volume * perContract);

with `const BAR_MIN = 0.02 * PROFILE_W;` beside `BAR_FILL` and the study citation on it, plus one
test case with a fixture whose smallest bin is well under 1 % of the maximum, asserting every
`volBars(bars)` width is `>= 2.1`. If instead the floor is deliberately not wanted, the change is
one sentence in `tasks/vp-dp-phase-b.md`'s not-carried list next to the tracking and the radius.
**Do not floor `deltaW` at the same time**: that would break ruling 1's proportionality, and the
refuted list above says why it is not needed.

Verified by reading only (`gutter-contention.html:1126-1131` and `profileBand.ts:49-52`, `:152-192`
read in full; the six-divergence table and the two-omission paragraph read in full). Not executed.

#### [minor] A7-M2. The `vpGrey` removal is a call the plan itself flags as an inference, and it is the one call on this item with no decision-log row

**Request line**, `docs/vp-dp-sprint-plan.md:314`, in the ruled box that closes VD4:

    Both C3 settings die, and only one of them dies by this ruling. `vpDeltaGrey` is removed
    because the operator removed it. `vpGrey` is removed as a consequence of the colourway
    ruled on 2026-08-17 ... That second half is a reading rather than a second ruling, and it
    is flagged here as one; if the operator wants an accent-coloured volume profile kept as an
    option, `vpGrey` survives and nothing else in this box changes.

and ruling 11, `tasks/operator-rulings.md:748`: *"where decisions are needed use your recommendations
and add to the decision log"*.

**Hunk**, `frontend/src/store/overlaySettings.ts:47-49`:

    *  and both are gone: `vpDeltaGrey` because operator ruling 8 of 2026-08-18 removed it,
    *  and `vpGrey` because ruling 2 made grey the volume profile's only appearance, which

**Both halves of ruling 11 apply and only one shipped.** A user-facing setting was deleted on a
reading the plan itself declines to call a ruling, and `docs/work-inventory.md` carries no row for
it. Every other call taken on this item under the same ruling did get one: D265 (where the SESSION
notice goes), D266 (no per-row numbers), D269 (GD10 withdrawn, `--plot-2` to `bg3`), D271 (two
findings held), D273 (both applied). The reversal condition IS recorded, at the sprint-plan line
quoted above, and under the project's "the register is an index, not a home" rule that is arguably
the right place for the substance. What is missing is the index entry, and the cost is concrete: a
reader working the D-list, which is how the other five calls on this item are discoverable, will not
find that a shipped option was removed on an inference.

**Judgement call on severity**, and I have kept it minor for that reason.

**Fix.** One `Dnnn` row citing `docs/vp-dp-sprint-plan.md:314` and carrying its reversal condition
verbatim. Allocate immediately before the edit per the project's allocation rule.

Verified by reading `docs/work-inventory.md` rows D265 to D273 (all nine read individually) and the
sprint-plan box in full.

#### [minor] A7-M3. An orphan the change created was left behind in a file the change touched

**Request line:** global rule 3, "Remove imports/variables/functions that YOUR changes made unused",
and R6, which deleted the three-valued provenance marker outright.

**Hunk**, `frontend/src/features/chart/useOverlayData.test.ts:111`:

    // Buffer reaches before the 4H window (older bar present) → APPROX, not PARTIAL/SESSION.

`resolveVp` no longer returns a marker; it returns `{ vp, fellBack, windowStart }`
(`useOverlayData.ts:127`), and `APPROX` / `PARTIAL` / `SESSION` exist nowhere in production as
labels. The comment describes the mechanism R6 deleted, on a case that now asserts `fellBack` is
false.

This is the same class as the prior review's M1 (`bands.ts:40`, the stale 65/40 docstring), which was
raised and applied at `71f2c9d`. That sweep found the one in `src` outside the plans; this one is in
a test file the change edited and it survived. `useOverlayData.ts:110` uses the same three words but
correctly, as history ("it replaces the APPROX / PARTIAL / SESSION marker string this..."), so it is
not the same finding.

**Fix.** Reword to what the case now checks, along the lines of "an older bar reaches before the 4H
window, so the client profile is computed and nothing is substituted".

Verified by grep (`APPROX|PARTIAL` over `frontend/src`, every hit inspected) and by reading
`useOverlayData.test.ts:95-135` and `useOverlayData.ts:110-160`.

### Unasked (2)

#### [minor] A7-U1. `ProfileBandRect.sign` is the superseded VD4 carrier, kept through the change that superseded it

**Hunk**, `frontend/src/features/chart/engine/profileBand.ts:94-95`, `:167`, `:189`:

    /** Delta lean. Volume bars are unsigned and carry 0 rather than a borrowed lean. */
    sign: -1 | 0 | 1;

**Nobody asked for it and nothing reads it.** The full evidence is A2-3 above; here is the part that
belongs on this axis rather than that one. Under VD4 the sign was structural - "carried by growth
direction about a zero rule" (`docs/vp-dp-sprint-plan.md:294`) - so a per-rect sign had a job:
it decided which way the bar grew from the rule. Ruling 1 deleted the zero rule, `x` became
`right - deltaW` on every rect, and the field lost its consumer in the same edit that removed it.
Global rule 6 and the project's Design Principles both name that case: "When you supersede a path,
delete the superseded one in the same change." `VOL_W`, `DELTA_W`, `DELTA_HALF_MAX` and `zeroRuleX`
were all deleted for exactly this reason (`bands.ts:38-47` records it); `sign` is the one member of
that set that survived.

**Fix.** As A2-3: delete it with its two test assertions, or write the D266 reason into `:94`.

#### [minor] A7-U2. Defensive handling for a case the module's own comment says cannot occur

**Hunk**, `frontend/src/features/chart/engine/profileBand.ts:149-152`:

    // Guarded rather than assumed: `visible` is non-empty and every member has volume > 0,
    // so this cannot be zero today, and a silent Infinity if that ever changes would put
    // every bar off-canvas with nothing raising.
    const perContract = maxVolume > 0 ? (BAR_FILL * PROFILE_W) / maxVolume : 0;

The skill names this class outright: "defensive handling for cases that cannot occur". The comment
proves the case cannot occur, and `profileBand.test.ts:239-248` says so a second time ("That guard
is unreachable by construction, for the reason written beside it, and no test can honestly claim it
while the volume filter below stands").

**Judgement call, and the argument against raising it is real**: the prior review's M4 offered
exactly two ways out, "either drop the `maxVolume > 0` guard as unreachable or leave it with the
comment it already has and stop implying a test covers it", and the implementers took the second and
did the renaming half properly. So a reviewer already blessed the outcome. I am recording it because
this axis is the one that counts unasked lines, not because I think the call was wrong; if the
caller wants one fewer branch, deleting it is safe and the `volume > 0` filter that makes it
unreachable is now pinned by `profileBand.test.ts:263-272`.

### Misread (1)

#### [minor, judgement call] A7-X1. The row fill is the study's GUTTER value applied on both arms, cited to the gutter rule

**Request line**, `tasks/vp-dp-phase-b.md:291`:

    The `0.34` outside the value area, the `0.74` and `0.88` row fills and the `1.0` inside are
    the study already and do not move.

**The study**, `docs/gutter-contention.html:357` and `:360`:

    .pbar { height: 66%; display: flex; }
    ...
    .profile.gutter .pbar { height: 74%; }

**Hunk**, `frontend/src/features/chart/engine/profileBand.ts:51-53` and `:371`:

    /** Bar height as a share of the row extent, and the taller POC row (study `:360`, `:365`). */
    const ROW_FILL = 0.74;
    ...
    const h = Math.min(Math.max(1, extent * (isPoc ? POC_ROW_FILL : ROW_FILL) - 1), band.h);

`row()` takes no arm flag, so 0.74 applies on both. In the study, 74 % is the **gutter-only**
override and the overlay variant, which is the in-plot arm, gets the base 66 % - `profileBand()` at
`:1107-1109` gives the overlay the classes `rows profile` and never `gutter`. The citation at `:51`
points at `:360`, which is the rule that does not apply to the arm the implementation also uses it
on.

**Two honest readings, and I am naming which shipped.** (a) 0.74 is a single ruled proportion for
the band, arm-independent, which is what `vp-dp-phase-b.md:291` says and what shipped. (b) The row
fill is per-arm like the ground (R5) and like the alpha (`INLINE_ALPHA`), both of which this same
change DID split per arm off the same study, so 66 % belongs on the in-plot arm.

**Why it is only a minor and labelled a judgement call.** The implementation followed its request
line exactly; if there is a misreading, it is one turn upstream in `vp-dp-phase-b.md:291`, not in the
diff. The visible cost is small: on the narrow arm the bars are about 11 % taller than the study
draws them, which reduces the gap between rows and makes the profile read slightly more solid.
Nothing about the sign or the quantity changes. Ruling 3's own scope is "the trio's tags and lines",
so no ruling is violated either way.

The same sentence also asserts "the `1.0` inside [is] the study already", and it is not: the study
composites the parent `.pbar { opacity: 1 }` for an in-value-area row with the child's `.85`
(`:1134`), so the study's reserved-arm bar is at 0.85 and not 1.0. That one IS recorded, at
`profileBand.ts:61-67`, which takes the `.5` against `.85` as a ratio and states the reserved arm
"takes them at full strength". So the constant is documented and only the plan sentence is loose,
which is why it is folded in here rather than raised on its own.

**Fix, if taken:** add an arm parameter to `row()` and use 0.66 when `profileInline`, plus one case
on each arm; or leave it and correct the citation at `:51` to say the gutter value is used on both
arms deliberately. The second is one line and closes the finding.

### Refuted on axis 7 (3)

- **"`APPROX` still reaches a user surface, so ruling 4's 'anywhere' is not met."** Grep over
  `frontend/src` returns every hit: two comments (`useOverlayData.ts:110` historical,
  `vpProfile.ts:15` about the computation, not a label), one docstring
  (`historyLevels.ts:4`), one stale test comment (A7-M3), and one test fixture
  (`ChartEngine.test.ts:731`) that hand-feeds `d: 'VAH · APPROX'` into a gutter chip to test chip
  rendering. No production code path constructs the string. `historyLevels.test.ts:43` pins the bare
  names. Refuted; only the stale comment survives, and it is A7-M3.
- **"`vpFallback.reset()` has no production caller, so it is unasked test scaffolding."** It matches
  the pattern the store says it follows: `store/overlayFloors.ts:30` and `:45` declare and implement
  the identical `reset` on the identical `byProduct` shape. An established pattern is not scope
  creep. Refuted.
- **"Drawing the name tags on the in-plot arm at all is unasked, since the study guards its whole
  tag block with `if (!overlay)`."** True of the study, but the tags on that arm are V9 and predate
  this diff; what this change touched is their backing colour, and that is D271 held and D273
  applied, with the reasoning written out at `profileBand.ts:330-343` and pinned by the pair of cases
  at `draw.test.ts:1063-1102`. In diff terms nothing new was added here. Refuted.

### Axis 7 counts and plain verdict

**Missing 3, Unasked 2, Misread 1.**

**The diff, as it stands, delivers what was asked, with one exception.** All nine spec items are
built and every one traces to a quoted operator line or to a decision row that cites one; the two
Unasked items are single fields rather than features, and the one Misread is a faithful
implementation of a plan sentence that itself reads the study loosely. The exception is A7-M1: a
line of the design of record that ruling 3 makes binding was cited, half-carried, and recorded in
neither of the two places this item uses to record exactly that. Two of the three Missing items
(A7-M2, A7-M3) are record-keeping rather than product.

---

## Verdict for axes 2 and 7

**NEEDS-FIXES.** One major (A7-M1) and five minors. A PASS is defined as no blocker and no major, so
this is not one, and the gap is narrow and cheap to close: A7-M1 is one expression plus one test
case, or one sentence if the floor is deliberately not wanted.

**No escalation is warranted.** Nothing here touches an irreversible operation or the live
trading/emission path; the change is frontend draw code behind a gear toggle, and the whole-plan
close is not in scope for this dispatch. `opus-reviewer` at max is not needed for these two axes.

**Cull: 13 raw candidates, 9 verified, 7 refuted.** (Some candidates split into more than one
finding, so the three numbers do not sum.) Refuted in full and kept above rather than dropped: 4 on
axis 2, 3 on axis 7.

**Findings, in one list, by severity:**

| id | severity | file:line | one line |
| --- | --- | --- | --- |
| A7-M1 | major | `frontend/src/features/chart/engine/profileBand.ts:49-50`, `:159` | the study's `Math.max(2, ...)` minimum bar width is not carried and not recorded as a divergence |
| A2-1 | minor | `frontend/src/features/chart/engine/profileBand.ts:30-33`, `ChartEngine.test.ts:1755-1757` | "no state in which the sign is unreadable" is a non-sequitur; four such states exist |
| A2-2 | minor | `frontend/src/theme/tokens.css:13-14`, `:132` | greyscale reproduction collapses bull and bear in every palette; no print or forced-colours handling exists |
| A2-3 / A7-U1 | minor | `frontend/src/features/chart/engine/profileBand.ts:94-95`, `profileBand.test.ts:127` | `sign` is the superseded VD4 carrier, read by no production code, and its test assertion pins nothing visible |
| A7-M2 | minor | `frontend/src/store/overlaySettings.ts:47-49` | the `vpGrey` removal is an inference the plan flags as one, and it is the only call on this item with no decision-log row |
| A7-M3 | minor | `frontend/src/features/chart/useOverlayData.test.ts:111` | a comment describing the marker mechanism R6 deleted |
| A7-U2 | minor | `frontend/src/features/chart/engine/profileBand.ts:152` | defensive branch for a case the comment beside it says cannot occur (judgement call) |
| A7-X1 | minor | `frontend/src/features/chart/engine/profileBand.ts:51-53` | the study's gutter-only 74 % row fill applied on both arms, cited to the gutter rule (judgement call) |

## What I verified, and what I could not

**Ran:** nothing. The shell is dead; six probes are documented above, two of them side-effect probes
that prove commands do not execute at all rather than merely losing their output.

**Read in full or in the cited region:** every file listed under CHECKED in the status block. The
five artifacts the prior run never opened were all read and all four test files come back **clean**;
`chart.css`'s `.ov-note` is clean and correctly reasoned.

**Could not check:**

- Whether the working tree equals `64727fe`, and the `5a6ac72` / `64727fe` discrepancy between the
  brief and `tasks/vp-band-redraw.md:99`.
- The suite, `tsc` and `eslint`. The spec claims 548 pass in `src/features/chart src/store` at
  `d832788` with tsc and eslint silent; I could not confirm it.
- Any hunk in a file `tasks/vp-band-redraw.md` does not name as touched. See the axis-7 note under
  "Shape and tooling".
- Every mutation argument in A2-3 and every rendering claim in A2-1's items 3 and 4. Reasoned from
  the code, not executed. A single `npx vitest` run settles A2-3; a browser at a width below 1100
  with a live profile settles A2-1 item 4.
