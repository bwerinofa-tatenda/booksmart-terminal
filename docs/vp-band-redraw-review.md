# VP/DP profile band redraw - adversarial review

```
STATUS: in progress
LAST UPDATED: axis 6 (test quality) largely done; the ninth unmutated guard is found and written up as F1,
              plus five test-quality minors and one message-accuracy minor. Axes 1, 3, 4, 5 already closed.
CHECKED: tasks/vp-band-redraw.md; tasks/operator-rulings.md:640-749; docs/gutter-contention.html:345-390 and :1100-1180;
         tasks/vp-dp-phase-b.md:250-365; engine/profileBand.ts (whole); engine/bands.ts (whole);
         engine/levelsOverlay.ts (whole); engine/types.ts:140-200; engine/tokens.ts;
         overlays/vpProfile.ts (whole); overlays/hydrate.ts (whole); overlays/keyLevels.ts (whole);
         overlays/compose.ts:70-121; useOverlayData.ts (whole); store/vpFallback.ts (whole);
         store/overlaySettings.ts (whole); OverlayPopover.tsx:200-240;
         engine/profileBand.test.ts (whole, 15 cases); engine/ChartEngine.test.ts:1498-1906 (the rewritten VP/DP
         block); overlays/draw.test.ts:982-1128 (the V9 tag block); useOverlayData.test.ts (whole, 10 cases);
         OverlayPopover.test.tsx:40-165 (the VP/DP and D265 cases);
         src/booksmart/indicators/volume_profile/tracker.py (the _add_volume / _price_buckets invariant)
CONFIRMED: F1 major (the vol-before-delta push order is load-bearing, documented as load-bearing, and pinned by
           no test in any of the three files); M1 (bands.ts:40 stale 65/40 docstring); M2 (overlaySettings.ts:210-213
           "dropped on the first read" is false for a v2 localStorage blob); M3 (tag backing bg3 on the in-plot arm
           contradicts R5's own reasoning and the study); M4 (profileBand.test.ts:223 pins a guard it never reaches);
           M5 (the row-height floor at profileBand.ts:357 is unpinned); M6 (the `volume > 0` half of the visible
           filter is unpinned); M7 (`toned()` filters the whole op log and collides with the session shading);
           M8 (the D265 notice text describes a branch that is close to unreachable and not the one that fires)
OUTSTANDING: axis 2 (sign carrier) - the near-zero / sub-pixel tip case is analysed but not yet written up, and no
             print-stylesheet check has been done; remaining test files bands.test.ts, keyLevels.test.ts,
             compose.test.ts, vpFallback.test.ts, overlaySettings.test.ts; chart.css `.ov-note`;
             axis 7 (the three trace-to-request lists); the Cull and Verdict sections.
             Next: write up axis 2's sub-pixel tip case, then read bands.test.ts and keyLevels.test.ts.
```

Subject: VP/DP profile band redraw, commits `09be52b`, `9d21759`, `6653952`, `6e0f4be`, `f344b9e`.
Line citations resolve against `f344b9e`.

## Shape and tooling

Single leg (Opus 5, xhigh). **No shell.** The `Bash` tool returns "completed with no output"
for every command including a bare `echo hello`, with and without `dangerouslyDisableSandbox`,
and shelling to `powershell.exe -NoProfile -Command` returns the same. A redirect to a scratchpad
file produced no file. So in this run:

- **Could not run:** `git diff`, `git log`, `npx vitest`, `npx tsc -b`, `npx eslint`. Every
  mechanical gate the brief offered is unavailable.
- **Could run:** `Read`, `Grep`, `Glob` only.

Consequence, stated plainly: this review is **static**. Findings are read off the working tree,
which I could not prove is identical to `f344b9e` (the git status snapshot at session start
predates these five commits and lists no modification under `frontend/src/features/chart` or
`frontend/src/store`, so the chart files are presumed to be at HEAD, unverified). Every finding
below says whether it rests on reading alone.

**In particular, F1 below is a mutation finding that I could not execute.** It is argued from the
three test files' selectors rather than from a run. The argument is mechanical and I have quoted
every selector it turns on, but the honest label is "reasoned, not executed", and one `npx vitest`
run with the two `bars.push` calls swapped settles it in thirty seconds.

---

## Findings

### [major] F1. `frontend/src/features/chart/engine/profileBand.ts:160-191`, drawn at `:262`

**The ninth guard the brief asked for. The volume-then-delta push order is the mechanism the whole
redraw rests on, the module says so twice, and no test in the change can tell it from its reverse.**

The module states the dependency at `:88-91`:

    /** `vol` is the whole bar, `delta` the coloured tip drawn coincident inside it. They
     *  share a row's `y` and `h` exactly, and the delta is always pushed second, so the
     *  draw order below is what makes the tip visible over the remainder. */

and again at the draw loop, `:261`:

    // In array order, which puts each row's delta tip after the volume bar it sits inside.

So the guard is `bars.push({... kind: 'vol' ...})` at `:160` preceding `bars.push({... kind:
'delta' ...})` at `:182`. Swap those two statements and:

- **`profileBand.test.ts`** never sees it. Every case reads through `volBars` / `deltaBars`
  (`:46-47`), which are `bars.filter((b) => b.kind === ...)`. A filter preserves relative order
  *within* each kind and discards the interleaving between them, which is the only thing the
  mutation changes. The coincidence case at `:85-102` compares `delta[1]` to `vol[1]` by value.
- **`ChartEngine.test.ts`** never sees it. The two cases that pair a tip with its bar
  (`:1725` and `:1840`) both build `new Map(volBars(ops).map((b) => [b.y, b]))` and look the tip
  up by `y`. A Map keyed on the row is order-blind by construction.
- The one ordering assertion in the block, `:1763-1771`, is band-before-*lines*:
  `ops.indexOf(volBars(ops)[0]) < ops.findIndex((o) => o.op === 'dash')`. Under the mutation the
  first row's delta rect moves ahead of its volume rect, but both are still ahead of the first
  `dash`, so this stays green.
- **`draw.test.ts`** cannot see it at all: both of its band fixtures are `delta: 0`
  (`:1021` and `:1100`), so no delta rect is ever pushed there.

**What the mutation does live**, which is why this is a major and not a minor. Both rects are
painted with `mix(C[bar.tone], (bar.strong ? 1 : 0.34) * alpha)`, and on the reserved (wide) arm
`alpha` is `1` (`:235`), which `ChartEngine.test.ts:1833-1834` pins. So an in-value-area row paints
its grey volume bar at **full opacity**. Reversed, that opaque grey is painted *after* the tip and
covers it completely: the delta profile disappears for the entire value area, which is precisely
the rows a trader looks at, on precisely the arm the operator reserved 105 px for. Outside the
value area (alpha 0.34) and on the in-plot arm (0.6) it degrades to a muddied tip rather than a
missing one, so the failure is not even uniform enough to be noticed as "the delta is gone".

The spec's DONE block enumerates eight mutations and closes the one survivor. This is a ninth
guard that was never enumerated, and it is the load-bearing one for R1. `tasks/vp-band-redraw.md:3`
says "green and pinned for R1 to R9"; on this reading R1's central mechanism is green but not
pinned.

**Fix**, one assertion, in `ChartEngine.test.ts` where the op log already carries order:

    const ops = drawWith(BAND);
    for (const d of deltaBars(ops)) {
      const vol = volBars(ops).find((v) => v.y === d.y)!;
      expect(ops.indexOf(vol)).toBeLessThan(ops.indexOf(d));
    }

`profileBand.test.ts` can pin the same thing more cheaply at the layout seam, since `bars` is
returned as an array: assert that for each row the `vol` index is below the `delta` index. Either
kills it. Reasoned from the selectors, not executed (no shell).

### [minor] M1. `frontend/src/features/chart/engine/bands.ts:40`

    *  `profileBand.ts` splits it into a 65 px volume half and a 40 px delta half, which are
    *  offsets from the band's right edge and not shares of its width.

`PROFILE_W`'s own docstring still describes the arrangement R1 deleted. `VOL_W`, `DELTA_W`,
`DELTA_HALF_MAX` and `zeroRuleX` are gone from `profileBand.ts`; the module now uses the whole 105
for one bar (`profileBand.ts:152`, `BAR_FILL * PROFILE_W`). This is the exact "nothing still assumes
65 or 40" check the brief asked for, and it is the one surviving 65/40 in `frontend/src` outside the
plan documents (grep for `65 px` / `DELTA_W` returns nothing else in `src`). Global rule 6 says a
superseded path is deleted in the same change; a comment describing it is the same defect one level
down, and this one is load-bearing as documentation because it is the exported constant's contract.
**Fix:** replace the two sentences with the one-bar description already in `profileBand.ts:5-16`.
Verified by reading only.

### [minor] M2. `frontend/src/store/overlaySettings.ts:210-213`

    // A persisted gear carrying the retired `vpGrey` or `vpDeltaGrey` needs no migration
    // and gets none: this function rebuilds the gear field by field from a literal set,
    // so an unlisted key is dropped on the first read rather than surviving in the
    // stored object.

The second half is false for the path that matters. `withOverlayDefaults` is reached from
localStorage only through `migrateOverlaySettings`, which is wired as zustand persist's `migrate`
(`:319`), and `migrate` runs only when the persisted blob's version differs from `options.version`.
`version` is `2` (`:318`) and is unchanged by this diff, so an existing user's blob is already at 2,
`migrate` does not fire, and the default shallow `merge` installs the stored `byProduct` verbatim -
`vpGrey` and `vpDeltaGrey` included, permanently, because every later `setGear` writes the whole
gear object back.

**This is a documentation defect and not a behaviour one, and the distinction is the finding.** The
same non-firing migration also means `vpTags` is `undefined` for every existing user, and that IS
handled: `compose.ts:118` reads `gear.vpTags ?? true` and `OverlayPopover.tsx:232` reads
`s.keyLevelsGear.vpTags ?? true`, so the tags default on exactly as R8 requires, and
`OverlayPopover.test.tsx:110-129` pins that state explicitly with the same reasoning written out.
Confirmed by grep over every `vpTags` / `vpProfileBand` read site; there are only those two plus the
tests. **Fix:** either say "dropped by the settings-sync coercion and by any future version bump; a
v2 localStorage blob keeps the dead keys, which nothing reads", or bump `version` to 3 so the
migration actually runs. The comment as written would let a later reader assume a cleanup that never
happens. Verified by reading only (no shell to exercise zustand).

### [minor] M3. `frontend/src/features/chart/engine/profileBand.ts:330`

    x.fillStyle = C.bg3;
    x.fillRect(t.x, t.y - tagH / 2, x.measureText(t.text).width + TAG_PAD_X * 2, tagH);

The tag backing is `bg3` on **both** arms, while the band's ground is `bg3` on the reserved arm only
(`:243-246`). R5's own reasoning for the split is that on the in-plot arm the band "sits over the
candles and a ground would hide them" - which is equally true of a `bg3` box behind a name, just
smaller. The study is stronger than that: `profileBand()` guards the whole tag block with
`if (!overlay && m.VAH !== undefined)` (`docs/gutter-contention.html:1150`), so the overlay variant
draws **no** `.ptag` at all and `--plot-2` never lands over the plot in the design of record. The
implementation draws tags on both arms (pre-existing, V9) and this change swaps their backing from
`C.bg` (`#0A0B0D` dark, the canvas colour, so it read as a hole) to `bg3` (`#1A1E24`), which is a
visible lighter box floating over the candles on every narrow-arm layout.
**Fix:** `x.fillStyle = dc.bands.profileInline ? C.bg : C.bg3;`, which keeps the study's colour where
the study uses it and keeps the old, invisible backing where the study has no tag to specify one.
It is one expression and the arm flag is already in `dc`. Verified by reading only.

### [minor] M4. `frontend/src/features/chart/engine/profileBand.test.ts:223-227`

    it('returns an empty band rather than dividing by a zero maximum', () => {
      const { bars, tags } = profileBandLayout(input({ bins: [] }));

The name claims the `maxVolume > 0 ?` guard at `profileBand.ts:152`; the fixture never reaches it.
`bins: []` makes `visible` empty at `:136` and the function returns at `:139`, thirteen lines above
the guard. So the case pins the empty-input early return (which is worth pinning) under a name that
says it pins something else, and the guard at `:152` is covered by no test at all.

The guard is in fact unreachable by construction, and `:149-151` says so in as many words: `visible`
is non-empty and every member has `volume > 0`, so `maxVolume` cannot be zero. That makes the finding
smaller than it looks - deleting the guard changes no behaviour today - but it makes the test name
actively misleading, because it tells the next reader a defensive branch is pinned when nothing
exercises it and nothing can. **Fix:** rename to what it does (`returns an empty band when no bin is
in the profile at all`), and either drop the `maxVolume > 0` guard as unreachable or leave it with
the comment it already has and stop implying a test covers it. Verified by reading only.

### [minor] M5. `frontend/src/features/chart/engine/profileBand.ts:357`

    const h = Math.min(Math.max(1, extent * (isPoc ? POC_ROW_FILL : ROW_FILL) - 1), band.h);

Three clamps in one expression. The `Math.min(..., band.h)` upper bound is pinned, deliberately and
well, by `'keeps every bar inside the band when a row is taller than the band itself'` (`:189-202`),
which even records the inversion it prevents. The `Math.max(1, ...)` **lower** bound is pinned by
nothing: every fixture in both files uses an 8 px or larger row extent, so the floor never binds.

It binds live. `extent * 0.74 - 1 < 1` for `extent < 2.70` px, and `extent` is one bin's price span
in pixels, which on a full-session profile at a zoomed-out vertical range is routinely below three
pixels. Remove the floor and those rows draw at `h <= 0`; canvas paints nothing for a zero-or-negative
height, so the densest part of the profile silently stops rendering while the sparse rows stay. That
is the same class of failure as the ground mutation the implementers did close: invisible to the
suite, visible to a trader. **Fix:** one case with a fixture whose `binSize` maps to about 2 px of
extent, asserting `h >= 1` for every bar. Verified by reading only.

### [minor] M6. `frontend/src/features/chart/engine/profileBand.ts:136`

    const visible = bins.filter((b) => b.volume > 0 && inRange(b.price));

The `inRange` half is pinned three ways (`:176-187`, plus the cull-versus-scale case at `:165-174`).
The `b.volume > 0` half is pinned by nothing: no fixture in `profileBand.test.ts`,
`ChartEngine.test.ts` or `draw.test.ts` contains a zero-volume bin. Delete that clause and the suite
stays green.

What it costs live is small but real, and it is not nothing: a zero-volume bin draws a zero-width
volume rect, and, if its `delta` is non-zero, a zero-width delta rect too. More importantly the
clause is also what makes the `maxVolume > 0` guard at `:152` unreachable (see M4), so removing it
un-pins a second thing. **Fix:** add `{ price: 2648, volume: 0, delta: 0 }` to `BINS` and assert
`volBars(bars)` is still 3. One line of fixture, one assertion. Verified by reading only.

### [minor] M7. `frontend/src/features/chart/engine/ChartEngine.test.ts:1654-1657`

    const toned = (ops: Op[], tones: readonly string[]) =>
      ops.filter((o): o is Rect => o.op === 'fillRect' && tones.includes(rgbOf(o.fill)));
    const volBars = (ops: Op[]) => toned(ops, [RGB.mid, RGB.ink]);

The tone-based split is sound as a *split* - rulings 2 and 8 do make the four tones total, and the
docstring at `:1639-1651` reasons it correctly. The defect is the *scope*: it filters the whole
canvas op log, not the band's ops, so any other rect painted in a band tone joins the set.

There is already one. `ChartEngine.ts:966-967` paints the session shading as
`x.fillStyle = mix(C.mid, 0.045)`, which yields the identical rgb triple to a `mid` volume bar;
`rgbOf` reads only the triple and discards the alpha. Today this is harmless because `orderedEngine`
never calls `setSessions`, so no shading rect exists in these fixtures - and the wide-arm cases go
further and set `sess: false` explicitly (`:1792`, `:1825`, `:1880`) for a related reason recorded at
`:1785-1786`. So the helper is safe by an accident of fixture setup that two of the seven cases know
about and the other five do not. `expect(bars).toHaveLength(3)` is the assertion that breaks first,
and it will break as a mysterious count, not as a legible failure. **Fix:** intersect the filter with
the band's x extent, which every case already has to hand
(`o.x >= b.profileX0 - 1e-9 && o.x + o.w <= b.profileX1 + 1e-9`), or filter on `alphaOf(o.fill)` being
one of the four band alphas. Verified by reading only.

### [minor] M8. `frontend/src/features/chart/OverlayPopover.tsx:220`, against `useOverlayData.ts:150-157`

    No loaded bars in this window; showing the session profile.

The notice names one cause, and it is close to the one cause that cannot happen.

`resolveVp` substitutes on four branches. Its own docstring widens the *rule* deliberately - one rule
decides it, and a non-SESSION lookback that hands back `data.vp` has substituted whatever made it
substitute - and `useOverlayData.test.ts` pins all four. The user-facing string was not widened with
it, and it asserts the narrowest of the four. Worse, that branch is the least reachable one: with the
newest-bar anchor, `since = newest - N`, so the newest bar passes `b.time >= since` for every fixed
lookback and `windowBars.length === 0` requires an empty buffer outright. The test file says so itself
at `:33-34` ("with the newest-bar anchor a fixed window is empty ONLY when the buffer is empty").

The branch that will actually fire in the field is `computeClientVp(...) === null`, whose dominant
cause is `data.vpBinWidth === null` - the bars are loaded, only the grid step has not arrived. A
trader who has bars on screen and reads "no loaded bars in this window" will read the notice as a
bug in the notice.

This is a wording change, so under the standing rule it is the operator's call rather than mine, and
I am naming it rather than prescribing text. A neutral form that is true on all four branches would
be something like "showing the session profile; this window could not be built". **Fix:** operator
picks the sentence; the code change is the string literal alone. Verified by reading only.

---

## Refuted

- **The `Math.min` containment clamp is not hiding a live data defect.** `profileBand.ts:180`. Both
  producers make `|delta| <= volume` an identity rather than a hope: `parseVpBins` takes `volume`
  off the wire and `delta` as `buy - sell` (`vpProfile.ts:126-130`), and the wire's three fields come
  from `_BinAccumulator`, whose `_add_volume` increments `total_volume` and exactly one side on the
  same call (`src/booksmart/indicators/volume_profile/tracker.py:350-356`), with `_price_buckets`
  publishing all three from that one accumulator (`:239-261`) to both the live frame and the stored
  snapshot. `computeClientVp` sums the two sides itself (`vpProfile.ts:175`). The snapshot path
  through `hydrate.ts:329` uses the same `parseVpBins`. So the clamp cannot fire on any path in the
  tree, and R1's claim that it is semantic rather than defensive stands.
- **No non-SESSION branch of `resolveVp` hands back `data.vp` without `substituted()`.**
  `useOverlayData.ts:130-158`. Four early returns, all `substituted()`; the one remaining return
  carries a non-null client profile. A `VpLookback` value that were somehow outside
  `VP_LOOKBACK_SECONDS` degrades safely: `newest - undefined` is `NaN`, `b.time >= NaN` is false for
  every bar, so `windowBars` is empty and the `:153` guard sends it to `substituted()` too.
- **`fellBack` is not a lie when `data.vp === null`.** `substituted()` returns
  `fellBack: data.vp !== null`, so a lookback that found no bars AND has no session profile to
  substitute reports `false`, which matches the pane: nothing is drawn, so nothing was substituted.
- **The two removed keys do not break an existing user's gear.** See M2 above; `?? true` at both
  read sites carries it, and `OverlayPopover.test.tsx:110-129` pins the undefined-gear state directly.
- **The notice does not go stale.** `observe(product, fellBack)` is called on every composition
  (`useOverlayData.ts:255`) and again from the settings effect (`:664`), so a window that fills in
  clears the flag on the next recompose; and the store is runtime-only, so a reload starts at false.
  `OverlayPopover.test.tsx:158-163` pins the per-product keying.
- **A syntax error in `draw.test.ts` around `:1029` / `:1064`.** Raised from a `Grep -C 3` capture
  that rendered `/**` as `\**` and `//` as `\ `. Reading the file directly shows correct comment
  syntax. Refuted as a Grep output-escaping artifact, not a defect.
