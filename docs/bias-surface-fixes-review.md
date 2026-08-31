# Bias-surface §8.1 stage-5 FIXES review

Reviewed commit: `5d9a3c5d` (HEAD of main at dispatch). Date: 2026-08-31.
Reviewer: xhigh adversarial fixes reviewer (stage 5).

```
STATUS: complete
LAST UPDATED: full report on disk — verdict table (10 rows), 2 findings, 7 refuted candidates, test-quality and cross-fix sections, ranked next steps, verdict. This flip is the final edit.
TOOLS: Bash tool is DEAD for this whole leg — `echo hello` returns empty AND a redirect-to-file probe created no file, so commands do not execute at all. No git show, no vitest, no tsc, no mutation replay, no git status refresh. Read, Grep, Glob all WORK. Consequence: EVERY claim in this review is ANALYTIC — reconstructed from the working tree (which the dispatch-time git status says equals HEAD for every in-scope file; only heatmap engine files, news/calendar.py, work-inventory.md and news-mark-plan.md were peer-modified), the gate doc, the plan STATUS record, the D479 row, and the test arms read in full. Red/green commit splits, suite results and mutation kills were NOT re-executed here; where I judge them, the judgment is from reading the arms against the code.
CHECKED (all clean unless a finding below says otherwise):
  docs/bias-surface-gate-1.md (findings 1-5, minors table, fix list, adjudication)
  tasks/bias-surface-plan-2026-08-28.md STATUS writes 42-44, §10.4/§10.5
  docs/work-inventory.md:507 (D479 row) — one finding
  frontend/src/features/chart/overlays/pins.ts (bandHitY, biasGroups cluster, compareCodesNewestFirst, all stroke-width sites, newsGroups)
  frontend/src/features/chart/overlays/hitIndex.ts (pickHit tie rule, CIRCUMRADIUS)
  frontend/src/features/chart/useOverlayData.ts (pinSide, deriveSignalPins, syncSignals bKey, probe comment)
  frontend/src/features/intel/signalCard.ts + frontend/src/store/signals.ts (F-G5 residue: none)
  frontend/src/features/chart/engine/ChartEngine.ts (sameMark :120-124, samePublished :801-806, crosshair width :1453)
  frontend/src/features/chart/overlays/draw.test.ts (contract arms :28-38, minor-6 arm :704, tether width arm :893, G3 arms :2143/:2155, G4 arms :2168/:2182/:2197, G1 arms :2331/:2342, news arms :2250-2285)
  frontend/src/features/chart/engine/ChartEngine.test.ts (minor-7 arm :568-587, minor-8 arms :2608/:2628/:2661)
  frontend/src/features/chart/useOverlayData.test.ts (G2 arms :252-266 + controls)
  frontend/src/features/chart/overlays/data.ts (BiasPinLive = 7 fields, BiasGroup/NewsGroup)
  frontend/src/features/chart/overlays/largeTrades.ts (:101 pushes the ring row by reference — sameMark's non-array path is sound)
  frontend/src/features/intel/SignalBoard.tsx sideOf (:60-64 — semantically identical to pinSide)
  src/booksmart/signals/signal_code.py (session abbreviations all-alphabetic, so trailingSeq grabs exactly the sequence)
CONFIRMED: finding 1 (adjacent-bar hit inversion, major), finding 2 (D479 transposition, minor). Cull: 9 raw -> 2 verified, 6 refuted, 1 demoted to next steps.
OUTSTANDING: nothing.
```

## Toolset caveat, stated once and binding on every line below

The Bash tool did not execute a single command this leg (probe: `echo hello` empty; a
redirect-to-file probe created no file). So: no diff was read with `git show`, no test was run,
no mutant was applied. Everything below is analytic, traced against the working copy of each
file (equal to HEAD `5d9a3c5d` per the dispatch-time git status for every in-scope file) and
against the test arms read in full. The suite-green and mutation-kill claims in the plan and
D479 are judged for internal consistency against what the code and arms can express — every one
checked is consistent — but none was re-executed.

## Verdict table

| item | commits | verdict | reason |
|---|---|---|---|
| F-G5 (L5 residue) | `6cab7afc` | CLOSES | `episodeType`/`confirmingAt` gone from `signalCard.ts`, `store/signals.ts` and every fixture; only survivors are the orderflow tablet's own raw parse (deliberately out of scope per gate finding 5) and the SignalBoard WIRE fixture's `confirming_at` (deliberate: backend still sends it). |
| F-G3 (same-second tie) | red `6817400d`, green `0a3df830` | CLOSES | `pins.ts:406` ties on `compareCodesNewestFirst`: trailing digit run, numeric, descending, whole-code descending fallback — agrees with `b.ts - a.ts` instead of opposing it, and NY10 > NY2. Arms use real `EP...1`/`EP...2` codes, both arrival orders, and a NY10-vs-NY2 arm that separates numeric from flipped-lexicographic. Producer premise verified: `signal_code.py` session abbreviations are all-alphabetic, so the digit run is exactly the sequence. |
| F-G1 (same-bar hit inversion) | red `14e2c445`, green `904e1063` | CLOSES | Both band marks push `bandHitY` (`pins.ts:65-67`, pushes at `:357` and `:542`), so the whole same-bar overlap is an exact tie, and `pickHit`'s `<=` (`hitIndex.ts:92`) hands the tie to the later entry = bias, which is what the paint shows. Arm probes 4 points down the overlap plus a separate-bar control. The MECHANISM survives one bar over — finding 1. |
| F-G4 (screen-space clustering) | red `2cd0405b`, green `9bdb2811` | CLOSES | `biasGroups` (`pins.ts:392-401`) merges bar-groups whose anchors sit closer than `BIAS_CLUSTER_PX` = `BIAS_W`, measured from the ANCHOR (anti-chaining), keeping the leftmost bar. Arms: separation at 20px, merge at 10px, three-bar anti-chain. The claimed chaining mutant is killed by exactly the anti-chain arm and nothing else — verified by tracing the mutant through all three arms. |
| F-G2 (D474 fail-open) | red `d5089bbd`, green `08c861cf` | CLOSES | `pinSide` (`useOverlayData.ts:212-216`) is one three-way resolver hoisted above the routing branch (`:233-234`); unknown side skips BOTH surfaces. The council's surviving mutant (`'LONG' ? 'B' : 'S'`) now dies at `useOverlayData.test.ts:257`, and the SHORT/LONG positive controls pin the other direction. Departure from the fix list (skip, not neutral) is SOUND and properly routed — see below. |
| Minors 10+11 (stale comments) | `a572890f` | CLOSES | `useOverlayData.ts:103` now says "blanks throughout" (no fresh number to go stale); the chart.css/PAD_B comment restated as a relationship pointing at the contract test. Verified against `data.ts:136-150`: `BiasPinLive` has seven fields, so the council's "eight" was wrong as filed. But the D479 ROW transposes this — finding 2. |
| Minor 7 (crosshair stroke width) | red `891da53f`, green `2de54a33` | CLOSES | `ChartEngine.ts:1453` sets `x.lineWidth = 1` in the crosshair block; the leak source is real (pins.ts leaves 1 or 1.5 unrestored at `:317/:349/:447`, and the flash ring and price line are save/restored so they cannot mask it). The arm (`ChartEngine.test.ts:568-587`) registers an overlay that ONLY sets width 1.5 and reads the width the stroke committed — pinned at the mechanism, not the implementation. |
| Minor 6 (stroke-width coverage arm) | `4408404b` | CLOSES | No code change was needed: all three capsule stroke sites already set their own width (tether `:317`, outline `:349`, chevron 1.5 at `:447`; the terminus `:325` is pinned by its own arm at `draw.test.ts:893`). The arm arrives at width 1.5 and asserts `[1, 1, 1.5]`, so dropping any one site is analytically fatal to it. |
| Minor 8 (publish guard vs rebuilt group) | red `aeb10d3a`, green `21bc4cfb` | CLOSES | `sameMark` (`ChartEngine.ts:120-124`) adds one level of element identity behind the reference test — exactly the level the groups are built at (`biasGroups`/`newsGroups` rebuild arrays per frame around store-stable members). The three arms match the D479 narrative: hold-still, same-length restate + append-at-end (the hydrate prefix case), and single-row replacement for the non-array path. `largeTrades.ts:101` pushes the ring row by reference, so the non-array reference path is sound for every other mark. |
| Minor 9 (circumradius duplication) | `746f6b19` | CLOSES | Duplication kept, four dimensions exported, contract arms (`draw.test.ts:28-38`) derive each ratio from `BIAS_W/H` and `NEWS_W/H` — re-proportioning either mark now fails loudly. The rejected inversion is rightly rejected: `pins.ts` imports `hitIndex.ts`, so the index cannot import the dimensions without a cycle, and a third constants module is indirection for four numbers. |

## Deliberate departures, judged on soundness

**F-G2 skips the unknown-side pin instead of drawing it neutral.** Sound. F6 already ruled the
same way for the capsule one stage earlier on the same ground (the glyph IS the direction, so
there is no neutral rendering to fall back to); the signal triangle is the same shape of
object; the card stays visible on the signal list where `SignalBoard.tsx:63` renders it
neutrally, so nothing is lost silently; and whether the chart should acquire a fourth glyph is
a mark a trader reads, which is the operator's, and is logged at §10.4 with a recommendation.
This is the correct application of the coding-call/human-text split, not scope drift.

**Minor 9 keeps the duplicated numbers.** Sound, per the verdict row above. The contract arm
buys the drift-loudness the inversion would have bought, at zero structural cost.

## Findings

Cull: 9 raw candidates -> 2 verified findings, 6 refuted, 1 demoted to next steps (listed
after the findings so the cull is auditable).

### 1. [major] The G1 hit inversion survives on ADJACENT bars at sub-capsule slot spacing

`frontend/src/features/chart/overlays/pins.ts:65-67` (bandHitY), `:540-547` (news push),
`:355-362` (bias push), against `hitIndex.ts:83-98` (pickHit). Analytic; not executed.

F-G1 equalises the two hit centres, which converts the overlap into an exact tie **only when
both marks share a bar**, because the centres still differ in x otherwise. F-G4's own
arithmetic establishes that at wide zoom a slot is about 1.4px against an 18px capsule, so a
news tablet and a bias capsule on *neighbouring* bars overlap almost totally — and there the
council's mechanism ("pickHit selects the nearest centre and lets paint order break only an
exact tie") comes straight back:

- **Inputs/state:** bias emission on bar b, econ release on bar b+1, slot spacing 1.4px (1M
  range per `ChartEngine.ts:827`'s ~860 visible slots). Capsule drawn at `i2x(b)` spans
  ±9px; tablet at `i2x(b+1)` spans [x_b-4.1, x_b+6.9] — fully covered except its 2px rise.
  Hit entries: bias at (x_b, bandHitY), news at (x_b+1.4, bandHitY).
- **Wrong outcome:** every pointer position more than 0.7px right of the capsule's centre and
  inside the tablet's cover disc (`hitRadius(9.30)` = 12.3px) is strictly nearer the news
  centre, so roughly the right half of a fully visible capsule opens the card of a release
  the trader cannot see. That is the identical wrong outcome the council ranked major for the
  same-bar case, produced by the same code path, one bar over.

This is **not a regression** — the pre-fix code was equally wrong here — and it is not the
§10.5 item (that is same-bar *visibility*, a design call). It is the coding half of G1 (the
plan's own G1a category, "the hit centres, was a coding call and is fixed") closed at exact-bar
granularity while G4 simultaneously proved exact-bar granularity is not the collision domain.
Indicts the F-G1/F-G4 pair (`904e1063` + `9bdb2811`) as jointly incomplete rather than either
alone. Suggested fix: extend the band collision group across kinds — any band-mark hit entries
whose anchors sit within overlap distance share one centre (or one entry) and resolve on paint
order, which is the "one collision group" option the gate's fix list already named for F-G1.
Note the interplay: all three §10.5 design shapes (offset, stack, merge) would moot this, so
stage 6 should either take the cheap coding fix now under the already-ruled paint-order
principle, or sequence it behind the §10.5 ruling — not leave it unowned between the two.

### 2. [minor] The D479 row transposes the minor-10 refutation, contradicting the code, the gate doc and the plan

`docs/work-inventory.md:507` (the D479 row), indicting `ad30ee73`.

The row reads: "the review said seven fields where there are eight". The truth is the reverse:
`BiasPinLive` has **seven** fields (`data.ts:136-150`: ts, code, side, conviction, threshold,
levelPrice, reasoning), the stale comment said eight, and both the gate doc ("the count was
seven and not eight", `docs/bias-surface-gate-1.md:170`) and the plan's forty-fourth write
("`BiasPinLive` has seven fields and not eight") record it correctly. A future reader resolving
the discrepancy through the allocator file — which is where the `Dnnn` rule sends them first —
gets the inverted fact. Suggested fix: one-line correction to the row ("said eight fields where
there are seven"), kept alongside the original per this repo's correction style.

### Refuted candidates (the other seven, with the refutation each died on)

1. **Capsule circumradius overstates the drawn shape** — `CIRCUMRADIUS.capsule` treats the
   stadium as an 18x13 rectangle (`hypot(9, 6.5)/6.5` ≈ 1.70) where the drawn stadium's true
   extreme is `run + r` = 9. REFUTED as a finding: deliberate and pinned — section 4.2 asks
   for a 28px target and `draw.test.ts:2117-2118` asserts `hitRadius(hitR) * 2` ≈ 28.2. The
   error direction is a slightly larger halo, which is the intended affordance.
2. **The `>=` boundary of `BIAS_CLUSTER_PX` is unpinned** — a `>` mutant differs only at
   exactly 18.0px anchor spacing, which the 10px-slot harness cannot construct and which is
   measure-zero on a continuous slot width. Equivalent-in-practice; no claim in the STATUS
   record asserts this mutant was run.
3. **Same-second tie across a session boundary compares different counters** — `...LON9` vs
   `...NY1` in one second would lead with LON9. REFUTED as negligible: a handful of emissions
   per session makes a same-second pair already rare, and one straddling the session flip in
   that second is vanishingly so; the implementation matches the ruled fix direction verbatim.
4. **News card anchor moved 1px down** — F-G1 moves only the PUSHED centre; `placeCard` gaps
   off the drawn `r`. Cosmetic and recorded in the plan's forty-third write as intended.
5. **Two three-way resolvers (`sideOf`, `pinSide`) could drift** — REFUTED: semantically
   identical exact-match tests, cross-referenced in `pinSide`'s doc comment; consolidating
   would couple the board to a chart module for one rule.
6. **`sameMark` republishes when `syncSignals` rebuilds all pins on an unrelated store
   change** — every element is a fresh object, so a hovered card's DOM rewrites once per
   signal-store event. REFUTED as a defect: event-frequency, not frame-frequency, and it errs
   in the conservative direction (refresh rather than hold stale).
7. **`hitR` tie ring at the news rise (band offsets -1..0)** — pointing at the tablet's one
   visible sliver on a shared bar returns the bias card. REFUTED as a new finding: this is the
   recorded cost of the G1b routing, stated in §10.5 ("the picker returns the capsule").

## Test quality, judged by reading (pin-the-defect axis)

- **Red arms are pinned to mechanisms, not the implementation.** The G3 arms use real
  producer-shaped codes and both arrival orders; the NY10 arm's own comment says it was green
  before the fix by luck and exists to separate numeric from flipped-lexicographic — which is
  exactly the mutant the fix invites. The G1 arm asserts the PICK at four points, not paint
  order, closing the blindness the council named in the pre-existing arm. The G4 anti-chain
  arm distinguishes anchor-measured from neighbour-measured clustering, the one wrong
  implementation a reasonable person writes. The minor-7/minor-6 arms parameterise the
  inherited width, so an arm that "always starts at 1" cannot pass vacuously — the harness
  change (stamping each segment with the width its stroke committed) is what makes the
  assertion possible at all.
- **Every mutation claim in the STATUS record is consistent with what the code can express.**
  Traced each named mutant through the arms: F-G1's two mutants are killed by the exact
  disjoint arm sets the record names (`bandHitY - 1` by collision + news-y, the 1px shift by
  both absolute-row arms with the collision arm green); F-G3's `sa - sb` dies in both tie
  arms and the lexicographic flip in exactly the NY10 arm; F-G4's chaining mutant dies in the
  anti-chain arm and nothing else. None re-executed (dead Bash); none contradicted.
- **Minor 8's strengthened controls are real controls.** The same-length restate leg and the
  append-at-end leg (`ChartEngine.test.ts:2628-2658`) are precisely the two cases whose
  absence let the first-pass mutants survive per D479, and the append-at-end leg's premise
  (a hydrate delivers an older emission after a newer one against a newest-first group) is
  true of the code (`biasGroups`' own comment and the hydrate path).

## Cross-fix interactions checked

- **F-G1's `bandHitY` x F-G4's clustering:** the bias push uses the cluster anchor's x with
  the shared y; same-bar ties still resolve by paint order. Interaction is clean same-bar; the
  adjacent-bar residue is finding 1.
- **F-G3's tie-break x minor 8's prefix case:** a hydrate delivering an older same-second
  emission appends at the END of the newest-first group (lower sequence sorts later), which is
  exactly the length-check leg's case; the sort is total (whole-code fallback), so member
  order is deterministic across frames and `sameMark`'s element-identity comparison cannot
  flap. Clean.
- **F-G2's hoisted `pinSide` x every pin caller:** `deriveSignalPins` is the only producer of
  both chart surfaces; the board's `sideOf` is a separate render-side rule that agrees
  exactly. The routing key stays `episodeEmission` and the priceless-non-emission control arm
  pins it. Clean.
- **Minor 8's `sameMark` x every non-band pusher:** every other `pushHit` passes a
  store-stable row by reference (`largeTrades.ts:101`, event rings, band index per its own
  arm), so the one-level array comparison is exactly wide enough. Clean.

## Next steps for stage 6, ranked

1. **Own finding 1** (adjacent-bar news/bias hit inversion): either extend the band collision
   group across kinds under the already-ruled paint-order principle (coding call, available
   now), or explicitly sequence it behind the §10.5 ruling whose three shapes all moot it.
   The failure mode to avoid is it sitting unowned between a closed fix list and an open
   design item.
2. **Correct the D479 row's transposed clause** (finding 2) — one line, alongside the
   original.
3. **Route the news-side analogue of G4 to the news-mark session:** `newsGroups` still groups
   by bar only, so two tablets on adjacent 1.4px bars draw over each other and the ×N badge
   undercounts. Same class as G4, but the news surface is D476-D478's task and its plan may
   already carry it — flag, do not implement from this plan.
4. (Low value) If a fixture with continuous slot width ever exists, an arm ON the 18.0px
   boundary would pin `>=`; today the `>` mutant is equivalent-in-practice and not worth a
   harness change.

## Open questions

- Suite-green (45 files / 936 passed per D479; 1159 at the council baseline) and all 13+
  mutation kills are taken from the record, not re-run — the dead Bash tool made every
  mechanical gate unavailable to this leg. Nothing read contradicts them.
- Working tree == HEAD for in-scope files rests on the dispatch-time git status snapshot; a
  peer commit landing mid-review would be invisible to me.

## Verdict

**Ship.** 10 of 10 scope items CLOSE the mechanism their finding names; the two verified
findings are a follow-on gap the fixes jointly expose (not a regression, and half-owned by an
open operator item) and a one-line record error. No escalation trigger: frontend-only,
reversible per-sha, no live path, and the whole-plan close is stage 6's, not this leg's.
