# V9 review (VAH / POC / VAL tags inside the band)

```
STATUS: complete
LAST UPDATED: all six findings written, the refuted list written, the verdict written.
CHECKED: docs/vp-dp-phase-b-v7-v8-review.md in full; docs/vp-dp-sprint-plan.md:520-622 (V7/V8/V9
         items, the RULED blockquote and the delivery blockquote); tasks/vp-dp-phase-b.md in full;
         frontend .../engine/profileBand.ts in full; .../engine/levelsOverlay.ts in full;
         .../engine/restingBand.ts in full; .../engine/bands.ts in full; .../engine/tokens.ts in
         full; .../engine/profileBand.test.ts:190-227; .../overlays/compose.ts in full;
         .../overlays/keyLevels.ts in full; .../overlays/vpProfile.ts in full;
         .../overlays/draw.test.ts in full; .../useOverlayData.ts:90-148 and :176-258;
         .../overlays/hydrate.ts VP parse; ChartEngine.ts:895-1000, :1030-1080, :1095-1152,
         :1230-1284; ChartEngine.test.ts:675-729; docs/gutter-contention.html:355-383, :1140-1164
         and the token block :16-28; src/booksmart greps for the DECIDED row's backend citations;
         greps for vpMarker/APPROX/PARTIAL, vpBinWidth, vpBand, measureText, textBaseline, FS_MAP,
         font strings, --heat-*/--plot-ink/--plot-2, em dash and double hyphen.
CLEAN (checked and found nothing wrong): composeVpBand's null contract; the tag/chip price
         identity; the layout half of the tags (already pinned by profileBand.test.ts:203-219);
         measureText cost and precedent; the `+3` baseline; textBaseline leakage; C.bg as the
         backing colour; horizontal fit of the tag at every FS step; no em dash, no prose double
         hyphen and no emoji in any line V9 added; the DECIDED row on backend immutability, whose
         four citations all resolve; no unrequested scope in the diff.
CONFIRMED: 6 findings. 3 major, 3 minor. Verdict NEEDS-FIXES.
OUTSTANDING: nothing unreviewed. What is UNVERIFIED rather than unreviewed is every mechanical
             gate, because the Bash tool did not work at all in this session; see the limitation
             section. Re-run vitest, tsc, eslint and the golden gate before closing on this
             report.
```

Subject: adversarial review of V9 of the VP/DP sprint, commits `a25e1d5` (red, first half),
`d6f10e7` (red, second half), `b5b5497` (green). Line citations are against `b5b5497`.

**Verdict: NEEDS-FIXES.** Three majors, so it is not a PASS under D252's definition. None of the
three is a crash or a test failure; all three are behaviour that is visibly wrong or silently lost
on paths a user reaches with one control, and all three are unrecorded.

**Cull: 21 raw candidates → 6 verified, 15 refuted.** The refuted list is at the end, including the
three things the caller asked me to attack that I could not break.

---

## Environment limitation, stated up front

**The `Bash` tool is non-functional in this session and I could not run a single command.** Every
invocation returns exit code 0 with no output and no side effect: `echo hello` returns nothing, a
redirect to a file leaves no file on disk (checked with `Glob`), and the background-task channel
reports "completed (exit code 0)" for the same no-op. Retried six times across the run, including
after an hour of other work and through `cmd /c`.

- **Not run:** `npx vitest run src/features/chart/`, `npx tsc -b --noEmit`, `npm run headless:golden`,
  `npx eslint`, any mutation, and `git diff` / `git show`.
- **Consequence:** the implementer's reported 1494 passing, tsc clean, golden OK and four
  pre-existing eslint errors are **unverified by me**. Every mutation result below is reasoned from
  the source, not measured, and is labelled as such. This review is weaker evidence than the V7/V8
  one, which ran 15 real mutations. Re-run the gates before treating the verdict as settled; a
  re-dispatch in a session with a working shell is the honest way to get the mutation half.
- **Revision pinning:** `git` was unavailable, so I read `.git/HEAD` (`refs/heads/main`),
  `.git/refs/heads/main` (`9f529de`) and `.git/logs/HEAD`, which show the order
  `a25e1d5 -> d6f10e7 -> b5b5497 -> 9f529de "tasks(vp-dp): close v9 and log the review dispatch"`.
  `9f529de` is records-only by its subject, so the three code files should be byte-identical to
  `b5b5497` in the working copy I read. I could not prove that, and a parallel session shares this
  tree.

---

## Findings

### [major] `ChartEngine.ts:1062-1063` with `profileBand.ts:264-275`: the dashed level line is stroked AFTER the tag, so it runs straight through the name, and the backing punches no hole at all

The study puts the tag **over** the line: `.ptag { z-index: 2 }` (`docs/gutter-contention.html:368`)
against `.pline { z-index: 1 }` (`:380`). That z-order is the whole content of the study's comment
at `:373-374`, "no border: the backing alone lifts the name off the bar, and it punches the hole the
dashed line needs to stay readable underneath it". An opaque tag on top interrupts the line for the
tag's width, which is what a hole is.

The implementation has the opposite order, and it is forced by VD12:

- `ChartEngine.ts:1060-1063` draws `drawProfileBand(dc)` first and `drawLevelLines(dc)` second, with
  the comment "the band goes BEFORE the level lines, so the dashed VAH/POC/VAL stay visible across
  it (F12b rev 4)". That is correct and required for the **bars**.
- The tags are drawn inside `drawProfileBand`, at `:264-275`, so they are painted before the lines
  too.
- The tag's y is `px2y(price)` (`profileBand.ts:192`) and the line's y is `px2y(l.px)` for the same
  price (`levelsOverlay.ts:66`, `hline`). They are the same pixel, exactly.
- The line reaches the tag on both arms. `x1 = bnd.profileX1` for a `va` line
  (`levelsOverlay.ts:95`); on the wide arm that is the band's right edge, which is the same `right`
  the tag is offset from (`profileBand.ts:226`, `:186`); on the narrow arm both collapse onto
  `plotW` (`bands.ts:84`). The tag spans `right - 60` to about `right - 37`, well inside the line.

So the trio's dashed lines are painted **through the vertical centre of their own tags**, at alpha
0.95 for POC and 0.55 for the two edges, in `C.bull`/`C.bear` (`levelsOverlay.ts:83`). A 1 px dashed
rule through the x-height of a 9 px name reads as a strikethrough.

Two consequences beyond the look:

1. `profileBand.ts:256-258` states the reason the tag has no outline: "the backing alone lifts the
   name off the bar AND punches the hole the dashed level line needs to stay readable underneath it,
   which an outline would close again." In this build the backing punches nothing, because the line
   is applied on top of it. The justification for omitting the border does not hold against the code
   it is attached to.
2. The z-order is a **third** study value that was not carried, and unlike the two that were
   (tracking and radius) it is recorded nowhere. `tasks/vp-dp-phase-b.md:160-167` names exactly two
   omissions and then lists what was carried, ending "the y being the line's own y, the pane
   background as the backing, and no border". The reader is told the rest is the study's. It is not.

*Suggested fix:* split the tag pass out of `drawProfileBand` and run it after `drawLevelLines`, so
the band keeps VD12's order for its bars while the names sit above the lines as the study draws
them. `drawProfileBand` already computes `tags` from a pure layout function, so this is an exported
`drawProfileTags(dc)` called from `ChartEngine.ts` at `:1064`, plus one ordering assertion (the
V9 spy records `rectFills` and `texts` in separate arrays, so it needs a single ordered op log the
way `ChartEngine.test.ts:1608`'s `Op[]` already does). If the operator would rather keep the
strikethrough, that is a visual judgement and theirs, but then it needs recording and the
"punches the hole" sentence has to go.

### [major] `levelsOverlay.ts:264-268` with `profileBand.ts:269-274`: the band tag is the bare name, so the APPROX / PARTIAL / SESSION provenance marker is silently destroyed whenever the band is composed

The chip V9 deletes does not only carry `+RESTING` and `· NAKED`. It also carries the value-area
profile's **provenance marker**, and that marker has no other surface anywhere in the product.

Trace, all read:

- `useOverlayData.ts:111-148` `resolveVp` returns `marker` = `'APPROX'` (client-computed over a
  non-SESSION lookback), `'PARTIAL'` (the window reaches before the loaded buffer), `'SESSION'`
  (the requested lookback held no loaded bars, so the SESSION profile is shown *instead of* the one
  the gear asks for), or `null` (SESSION selected).
- `useOverlayData.ts:243-256` passes it as `vpMarker` into `composeLevels` on the live path
  (`:253`), and again at `:639`.
- `keyLevels.ts:103` builds ` · <marker>` and `:113-115` appends it to the POC, VAH and VAL
  descriptors and to nothing else. The descriptor is `POC · APPROX`, not `POC`.
- That descriptor reaches the user through exactly one path: `levelsOverlay.ts:267`
  `pushGutter({ px, cls, d })`. `ChartEngine.test.ts:713-728` asserts the chip renders
  `VAH · APPROX`, so this is shipped behaviour with a test of its own.
- `profileBand.ts:97` types the tag as the literal union `'VAH' | 'POC' | 'VAL'` and `:273` draws
  `t.text`. There is no marker in the band, and `composeVpBand` (`compose.ts:106-124`) is never
  given one.

The two states are reachable together. `composeVpBand(vp, data.vpBinWidth, gear)` takes the
**resolved** `vp` (`compose.ts:40`, `:92`), which is the client-computed profile, and
`data.vpBinWidth` is the backend-derived grid step, unchanged by the lookback, so it is non-null on
exactly the runs where `computeClientVp` succeeded (`useOverlayData.ts:143` returns null without
it). With the default `vpProfileBand` on and any lookback other than SESSION, the band composes, the
chips are excluded, and the marker is gone.

Why it is not cosmetic:

1. The `SESSION` marker is the strongest case. The gear says 4H, the profile drawn is the session
   profile, and the chip suffix was the only thing saying so.
   `useOverlayData.ts:138-141`'s own comment states the requirement it satisfies: "MARK it so a
   stale-window fallback isn't passed off as the requested lookback". On the band-on path it is now
   passed off as the requested lookback.
2. `vpProfile.ts:15` records the same contract for APPROX: "APPROX because bar-range spreading has
   no per-trade detail, labelled honestly at the call site". V9 removes the label and keeps the
   approximation, from the only three levels the marker was ever attached to.
3. The V9 RULED blockquote (`docs/vp-dp-sprint-plan.md:585-604`) enumerates the cost of dropping the
   chip, in the sentence "What that costs, stated so nobody rediscovers it as a bug", and names two
   annotations. So does the DECIDED row (`tasks/vp-dp-phase-b.md:135-144`). Neither names this one,
   so the operator ruled on an incomplete enumeration.
4. Nothing fails. `ChartEngine.test.ts:713` sets its levels directly with no `vpBand`, so it still
   passes; no V9 case drives a marker; no golden fixture carries `vpBand` or `va` (checked: zero
   matches for either across `frontend/**/*.json`).

*Suggested fix, smallest form that keeps the ruling intact:* carry the marker onto `VpBandSpec`
(`composeLevels` has `input.vpMarker` in scope at `:92`) and either append it to the tag text or
print it once on the POC row in `C.low`. If the operator would rather accept the loss, that is a
decision whose product is what a human reads and it goes back to them; either way the RULED
blockquote's cost list needs a third entry, because it currently says the cost is two annotations
and it is three.

### [major] `profileBand.ts:269-274`: the three tags have no collision handling, so the move silently drops an operator-ordered mechanism the chips have and that has its own test

`ChartEngine.renderGutter` (`ChartEngine.ts:1237-1275`) is a "single deterministic forward pass,
operator order D2 2026-07-18": it sorts chips by price, enforces `SEP = 24` px between placed chips
(`:1254`, `:1260`), and culls a chip that would overflow the pane rather than stacking it at the
edge (`:1261-1262`). `ChartEngine.test.ts:683-700` exists for that behaviour.

The V9 tag loop has none of it. `t.y` is the raw `px2y(price)` (`profileBand.ts:192`), every tag
starts at the same `t.x` (`:186`), and each backing is an opaque `C.bg` rect. Two tags whose prices
are within `tagH` of each other in pixels overprint completely, last drawn wins, and the reader sees
`VAL` where three names should be.

Reachability, as arithmetic rather than assertion. `tagH = fs + 2` where `fs = FS - 0.5`, so 11 px
at the default `FS = 9.5` (`types.ts:310`). `px2y` maps the candles-fit `[lo, hi]` onto
`[H - padB, padT]` (`ChartEngine.ts:951-954`), so on a 600 px pane 11 px is about 2 percent of the
visible price range. A GC value area of about $8 therefore collapses all three tags into one blob
once the visible range passes roughly $200, which is an ordinary zoom-out and is exactly what the
24H and 72H lookbacks in the same gear are for. Today, at that zoom, the chips still read, because
`SEP` pushes them apart.

Two smaller losses in the same lines:

- The chips are clamped to `[16, H - padB - 10]` and culled outside it. A tag at `price === hi` is
  centred on `padT`, so its backing runs `tagH / 2` above the plot into the top pad, and the same
  below at `lo`. About 5.5 px at the default text step, cosmetic, but it is a clamp that existed and
  no longer applies to these three.
- The comment at `:254` says the tags are "drawn after everything else so each backing covers the
  bars it labels", which is right, and nothing pins it. Moving the block above the bar loop passes
  all four V9 cases.

Nothing in the plan item, the RULED blockquote, the delivery blockquote or the DECIDED rows mentions
tag-to-tag collision. Compare `restingBand.ts:28-35`, which spends eight lines recording its own
much narrower overlap consequence and ends "Recorded here so it is read as a known consequence and
not rediscovered as a defect". That is this repo's own standard for this exact situation and V9 does
not meet it.

*Suggested fix:* reuse the gutter's rule inside the band. Sort the three tags by `y` and drop, not
stack, any whose `y` is within `tagH` of the previously kept one, keeping POC first so the level the
trio exists for survives. That is four lines in `profileBandLayout`, where `tags` is already built
and already tested (`profileBand.test.ts:203-219`), and it is testable without touching the draw
pass. If the operator would rather accept the overlap it is theirs to accept, with the
`restingBand.ts`-style paragraph.

### [minor] `profileBand.ts:260-261`, `draw.test.ts:1013-1015` and `docs/vp-dp-sprint-plan.md:616`: the stated reason for the tag colours is false about the code beside it, and the mapping is attributed to the wrong authority

`profileBand.ts:260-261`:

> POC takes the accent and the other two the mid ink, which is the same pair their lines
> already stroke in.

They do not. `levelsOverlay.ts:83` resolves the colour of **every** `kl` line, trio included, as
`l.cls === 'res' ? C.bear : C.bull`. The trio's lines stroke green or red and never `C.acc` or
`C.mid`. What differs between POC and the two edges on the line side is the *alpha*, 0.95 against
0.55 (`levelsOverlay.ts:121`), not the colour.

The test comment repeats it and adds a second wrong detail:

> POC is the level the trio exists for, so it takes the same accent the heat scale peaks at, and
> VAH and VAL take the ink the plain level lines already stroke in.

The study's heat scale peaks at `--heat-hi: #FFD469` (`docs/gutter-contention.html:18`); POC is
`--heat-mid: #E0912B` (`:17`, `:1152`), the middle of it.

And the delivery blockquote (`docs/vp-dp-sprint-plan.md:616`) says the split is "`C.acc` for POC,
`C.mid` for VAH and VAL, per the study at `docs/gutter-contention.html:1150-1153`". The study at
those lines says `--heat-mid` and `--plot-ink`. `--plot-ink: #C9D2E0` (`:27`) is the study's PRIMARY
ink, whose translation here is `C.ink` (`tokens.ts:31`), not `C.mid` (`--ink-mid`, `tokens.ts:32`).
The mapping the implementation uses is correct, but it comes from **VD13's table**
(`docs/vp-dp-sprint-plan.md:637`, "VAH / VAL tags | `C.mid`"), a ruling that departs from the study
on purpose because `--heat-*` is not in `ChartTokens` (`:626`). Attributing it to the study hides the
ruling and sends a later reader to the wrong authority.

The colours themselves are right. This is three wrong justifications for one right choice, in a repo
whose standing rule is that a claim needs a command behind it.

*Fix:* say the tags take VD13's pair and that the LINES carry the class colour with the POC/edge
distinction in alpha; drop "the heat scale peaks at" and "the plain level lines already stroke in"
from the test comment; cite VD13 rather than the study in the plan, noting that `--plot-ink` was
translated down to `C.mid` by that ruling.

### [minor] `draw.test.ts:960-1026`: the backing case is load-bearing for the colour and the count and vacuous for the geometry, which is what "solid backing" means

The spy at `:967` is `fillRect() { rectFills.push(ctx.fillStyle); }`. It discards all four
coordinates. So case 3, "paints a solid backing under each name", is satisfied by three `fillRect`
calls that paint **nothing**: width 0, height 0, or off-canvas all pass. The sibling spy in the same
file at `:830` records `{x, y, w, h}`, so the file already carries the pattern that would fix it and
the new spy chose not to use it.

What survives, reasoned against each of the four cases (not measured; the shell was dead):

| mutation | result |
| --- | --- |
| `x.fillRect(t.x, t.y - tagH / 2, 0, 0)` | **survives all four** |
| `t.y - tagH / 2` to `t.y` (backing no longer centred) | **survives all four** |
| `+ TAG_PAD_X * 2` dropped from the width | **survives all four** |
| `t.y + 3` to `t.y` or `t.y + 30` (baseline) | **survives all four** |
| `x.font` weight 650 to 400, or `fs` to `FS + 10` | **survives all four** |
| tag block moved above the bar loop (bars cover the names) | **survives all four** |
| backing `fillRect` moved after `fillText` (backing covers the names) | **survives all four** |

Three of the tag's four ruled properties are pinned. The fourth, that the backing is a rect of the
name's own size centred on the level, is not, and it is the one that carries the ruling's whole
rationale. The four kills the implementer reports are all real and I could reproduce each of them on
paper (see the refuted list), so this is hardening rather than a hole today.

One related note on the red evidence: `a25e1d5` carries two cases and the log
(`tasks/vp-dp-phase-b.md:37-38`) reports one failure. The second case in that commit, "keeps all
three chips with the band off", was necessarily **green on arrival**, because at that revision
`levelsOverlay.ts` had no exclusion at all. That is legitimate for a guard whose job is that
behaviour does not change, and mutation `M-a` is what makes it load-bearing, but the DONE row reads
as if both cases were red.

*Fix:* record the four coordinates in the spy and assert one backing's rect against the tag's own
`x` and `y` and a width derived from the stub `measureText` (`t.length * 5 + 8`); and note in the
log which of `a25e1d5`'s two cases was red.

### [minor] `levelsOverlay.ts:266`: the shipped condition is truthiness, not the spec's `!== null`, and that departure is unrecorded while the identical situation in V8 was recorded

The spec is explicit twice: `docs/vp-dp-sprint-plan.md:610` "Exclude only when `vpBand !== null`",
and `:602` repeats it. The code is `if (l.va && levels.vpBand) return;`.

**The code is right and the spec's literal form is a defect**, for the same reason V8's
`W - gut + bandWidth` was. `LevelsData.vpBand` is typed `VpBandSpec | null | undefined`
(`types.ts:168`), and `undefined` is a real state: `draw.test.ts:893-906` constructs it deliberately
and asserts `toBeUndefined()`, and no golden fixture carries the field at all (zero matches for
`vpBand` across `frontend/**/*.json`). `undefined !== null` is **true**, so the literal spec form
would exclude the trio's chips in every one of those states, with no band drawn to name them, which
is precisely the failure the warning at `:610` exists to prevent. Truthiness gets it right, and
there is no falsy `VpBandSpec`, so the two forms agree on every other value.

What is missing is the record, and this is a repeat: the V7/V8 review's finding 4 was exactly this
shape for V8, and the response was a struck line in the plan plus a DECIDED row. Here the delivery
blockquote at `:620` discusses `vpBand !== null` at length ("stronger than it looks", the
`composeVpBand` null contract) without saying the code does not use it, so a reader of `:610` plus
`:620` finishes believing the shipped condition is `!== null`.

A second, smaller record slip on the same subject: the plan at `:603` and the DECIDED row at
`tasks/vp-dp-phase-b.md:144` both cite the early return as `engine/profileBand.ts:232`. After
`b5b5497` it is at `:243`, because V9 added eleven lines above it. The plan's copy predates the
change and can stay; the DECIDED row was written for V9 and should point at the line V9 left.

*Fix:* one DECIDED row and a struck or annotated `:610`: the condition is truthiness, because the
field is optional and `undefined` is the state the golden route and the compose tests actually
carry, where `!== null` would strip the names with no band to replace them.

---

## Refuted (15)

Recorded so a later run does not re-derive them. The first three are the ones the caller asked me to
attack, and "I could not break it" is the answer to those.

1. **`if (l.va && levels.vpBand)` is right on truthiness.** No producible falsy-but-not-null value
   exists: the only producer is `composeVpBand` (`compose.ts:92`), which returns a `VpBandSpec`
   object or `null` and never an empty spec (`:106-124`, and `compose.test.ts:64`, `:68`, `:73`,
   `:87` pin the four null paths). The remaining inhabitant of the type is `undefined`, on which the
   truthiness form is CORRECT and the spec's literal form is wrong. See finding 6, which is about the
   record and not the behaviour. `l.va` is one of three non-empty string literals, so it is never
   accidentally falsy.
2. **Truthy-but-draws-no-tag does not lose a name.** The claim `bars.length === 0` is equivalent to
   an empty tag list holds, and I verified the harder half the implementer did not state. Forward:
   `profileBandLayout` returns at `:139` with `tags` empty whenever `visible.length === 0`, and when
   `visible.length > 0` every visible bin pushes a volume bar at `:160`, so `bars.length >= 1`. So
   `bars.length === 0` implies `tags.length === 0`. The dangerous direction is bars drawn with a tag
   missing while the chip is excluded, and that cannot happen either: `poc`, `vah` and `val` are
   **bin prices**, returned as `bins[i].price` by `computePocValueArea` (`vpProfile.ts:243`) on the
   client path and by the mirrored backend analytics on the SESSION path, and every bin carries
   volume greater than zero (`vpProfile.ts:212-213` only creates a bin with positive volume; the
   backend `_price_buckets` writes only bins that have volume). So a trio price inside `[lo, hi]`
   implies its own bin is inside `[lo, hi]` with volume, which makes `visible` non-empty. The tag
   and the chip use the same `dc.lo`/`dc.hi` and the same inclusive `>= lo && <= hi`, and the same
   number for the price (`pushVa` at `keyLevels.ts:113-115` passes `vp.poc` verbatim, with no
   rounding, and `composeVpBand` passes the same field). The one residual gap is malformed wire
   data: `parseVpBins` (`vpProfile.ts:120-133`) drops a bucket with a non-numeric field while
   `hydrate.ts:260` takes `poc` from a separate wire field, so a dropped POC bucket would break the
   identity. That needs a malformed payload and is not a defect in V9.
3. **`rectFills.filter(f => f === '#000000')` cannot be met by a bar fill.** The fixture's `mix`
   (`draw.test.ts:125`) is `(hex, a) => \`rgba(${hex},${a})\``, so every bar fill and the zero rule
   are `rgba(...)` strings and can never equal a bare hex. The same holds in production: `mix`
   (`tokens.ts:18-24`) returns `rgba(...)` on every path, including the non-hex fallback
   `rgba(136,136,136,a)`. The count of 3 is therefore exactly the three tag backings, and the
   assertion is load-bearing for the backing's presence and colour. It is NOT load-bearing for its
   geometry, which is finding 5 and a different point.
4. **`measureText` per tag per frame is not a cost, and there is precedent.**
   `ChartEngine.ts:1018` already calls `x.measureText(axisStampSample())` once per frame to compute
   the time-axis label step, with the font set first for the same reason. V9 adds three more calls
   on three short literals. `restingBand.ts` is the cited draw-shape precedent and it right-aligns
   instead of measuring, but the save/font/textAlign/loop/restore shape V9 uses is
   `restingBand.ts:175-185` verbatim.
5. **`t.y + 3` is the house idiom, not a novel magic number, and it does not drift dangerously.**
   `ChartEngine.ts:998` uses `y + 3` at the full `FS`, `restingBand.ts:183` uses
   `bar.y + bar.h / 2 + 3` at `FS - 1`, `levelsOverlay.ts:249` uses `y + 3` at `FS - 1`, and
   `ChartEngine.ts:1143` uses `cy + 4` at `FS + 1`. Across the whole `FS_MAP`
   (`types.ts:310`, xs 7.5 to xl 12.5) the ideal half-cap-height for Consolas is 2.25 px to 3.86 px,
   so `+3` is under 1 px off at either extreme and the text never leaves its `fs + 2` box. Using
   `textBaseline = 'middle'` would be exact and would delete the constant, which is a real
   simplification, but it is a whole-engine change and §3 puts it out of V9's blast radius.
6. **No `textBaseline` leak.** The only assignment in the tree is `ChartEngine.ts:908`, inside the
   MARKET CLOSED block's own `save()`/`restore()` pair at `:905`/`:916`.
7. **`C.bg` is the right translation of the study's `--plot-2` backing.** The study gives the band
   and the tag the same background (`gutter-contention.html:359`, `:375`), so the tag's backing IS
   the band's background. Here the band paints no background of its own and the canvas is
   `clearRect`ed each frame (`ChartEngine.ts:889`), so the band's background is the page's `--bg0`,
   which is what `C.bg` reads (`tokens.ts:29`). `--plot-2` does not exist in `frontend/src`.
8. **The tag fits horizontally at every text step.** `tagX = right - 60` (`profileBand.ts:186`,
   `VOL_W = 65`, `TAG_INSET = 5`); the widest tag is three Consolas glyphs at `fs` plus 8 px of
   padding, about 23 px at `m` and about 28 px at `xl`, against 60 px of room. It overlaps the bars
   by design, which is the RULED blockquote's own point.
9. **Nothing else in the draw pass paints over the band.** The price-row grid stops at `b.plotW`
   (`ChartEngine.ts:994`), the current-price line at `W - gut` (`:1129`), the last-price chip is in
   the axis band (`:1139`), the candles are `i2x`-confined, `drawLargeTrades` and the registered
   overlays are `i2x`-confined, and `drawRestingBand` is right of the axis. The only thing that
   reaches the tag is the trio's own line, which is finding 1.
10. **`ov.kl` gating is consistent.** `drawProfileBand` bails on `!ov.kl` (`profileBand.ts:222`) and
    the chip push is inside `if (ov.kl)` (`levelsOverlay.ts:264`), so the master toggle cannot
    produce a state with neither the tag nor the chip. `ChartEngine.ts:389` also ands `ov.kl` into
    the band-reservation boolean.
11. **A gear split does not lose a name.** `va` lines exist only under `gear.showStructural`
    (`keyLevels.ts:99-115`) and the band only under `gear.vpProfileBand` (`compose.ts:111`). With
    structural off there are no `va` lines to lose; with the band off the chips stay, which is
    case 4.
12. **The COB merge and the naked pass cannot drag a non-trio name out with the chip.** `pushValid`
    (`keyLevels.ts:292-307`) never dedups, so PDH at the POC's price is its own draft with its own
    chip; the COB merge (`:196-210`) and the naked pass (`:214-216`) only append to `.d` on the
    draft they matched; `:220-229` maps drafts one-to-one onto lines. Excluding a `va` line removes
    that line's chip and no other.
13. **No em dash, no prose double hyphen and no emoji in anything V9 added.** The V9 test block
    (`draw.test.ts:942-1033`) has zero em dashes, and its describe uses a colon rather than the em
    dash every neighbouring describe uses, which is the V7/V8 minor applied. In `profileBand.ts` the
    V9 regions (`:67-73`, `:254-275`) are clean; the only `--` in the file is `:294`, inside `row()`,
    which V9 did not touch, and `:27`'s `--heat-*` is a CSS variable name. `levelsOverlay.ts:97`'s
    `--` is in the pre-existing heatline comment. Both fall under §3 mention-do-not-delete.
14. **The DECIDED row on backend immutability is accurate.** All four citations resolve:
    `ai/prompt_builder.py:1779` reads `volume_profile["naked_prior_pocs"]`,
    `signals/construction.py:74` is `_POC_SOURCES` and `:1049` iterates `naked_prior_pocs`, and
    `websocket/serializers.py:672` documents the `evidence["path"] = "naked"` stamp. The claim that
    the chart's `· NAKED` is display-only string concatenation holds: `composeKeyLevels`'s output
    goes to `controller.setLevels` and nowhere else.
15. **No unrequested scope, and nothing the item asked for is missing.** The diff is the tag draw
    block, two padding constants, one condition, two comments and four test cases. The spec's second
    red test ("with `vpProfileBand` off, all three are still pushed") is satisfied as a composition
    of `draw.test.ts:1028` (band null keeps the chips) and `compose.test.ts:64`
    (`vpProfileBand: false` composes to null) rather than as one end-to-end case, which is a
    reasonable unit split and not a gap. The plan's line that the gutter "then holds only GEX HI,
    PDH, PDL and SESSION LOW" is the study figure's contents, not a requirement, and the real gutter
    correctly keeps HOD, LOD, WKH, WKL, the PD trio and the liquidity chips.

---

## Open questions

- **Whether the strikethrough in finding 1 and the overlap in finding 3 are acceptable** is a
  judgement about what a trader sees, and by the standing rule that is the operator's. What is NOT
  theirs is that neither was recorded, and finding 1 additionally leaves a code comment asserting a
  behaviour the code does not have.
- **The V7/V8 review's open question is now sharper and still unanswered.** VAH and VAL stroke at
  0.55 over value-area bars V7 raised to full alpha, and V9 now puts an opaque `C.mid` name on the
  same row. Whether the trio reads at all on a wide pane cannot be settled headlessly and needs a
  human looking at one.

---

## What I verified, and how

**Nothing mechanically.** The shell was dead for the whole session, so this row is honest about
being empty: no vitest run, no tsc, no eslint, no golden frame, no mutation, no `git show`. Every
mutation table above is reasoned from source and is labelled as such.

What I did instead, and what it is worth: I read every file in the change and every file it depends
on end to end (the CHECKED block lists them), traced the four claimed mutations by hand against each
of the four cases and reproduced all four kills on paper, traced the marker and the price identity
through compose, keyLevels, useOverlayData and hydrate to the wire, and checked the draw order and
the z-order against the study's own CSS. The three majors are all established by reading a call
order and a data path rather than by running anything, which is the kind of finding that survives
the missing shell; the mutation-survival table in finding 5 is the part that most needs re-running.

**Before closing on this report, run:** `cd frontend; npx vitest run src/features/chart/`,
`npx tsc -b --noEmit`, `npm run headless:golden`, `npx eslint src/features/chart/engine/
src/features/chart/overlays/`, and confirm `git status --short frontend/src/features/chart/` is
empty. I could not, and I changed no source file.
