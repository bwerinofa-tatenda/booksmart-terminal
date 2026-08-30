# Bias-surface L4 fix-list review (stage 5, §8.4 items 1-8)

```
STATUS: complete
LAST UPDATED: final - verdict, cull, findings, refuted list, item trace and open questions all on disk; STATUS flipped as the last edit
TOOLS: Bash tool is DEAD this run - `echo` returns no output and a redirect probe creates no file; RE-PROBED twice (once after compaction) and still dead. NO git show, NO vitest, NO tsc, NO mutation passes are possible. Read/Grep/Glob work. All runtime claims below are ANALYTIC (traced by reading), not executed. Commit ordering reconstructed from .git/logs/HEAD (plaintext reflog).
CHECKED: plan §8.4 items 1-8 (full); reflog ordering of all 14 commits; drift from 2a76d420 (one tasks-only commit); useOverlayData.ts (full); pins.ts (full); hoveredMark.ts; useMarkerInfo.ts (fix + hover publisher); markerCardContent.ts + test (full); axes.ts:185-215; signalCard.ts; store/signals.ts:58-59; overlays/data.ts BiasPinLive; useOverlayData.test.ts (full); draw.test.ts (spy model, F2/F3/F4 arms, capsule-row arm); ChartEngine.ts PAD_B/TIME_CHIP_ROW/chip draw; ChartEngine.test.ts O3 arms (both); useMarkerInfo.test.tsx F1 arms (both)
CONFIRMED: red-before-green for F1/F2/F5/O3/F6 (reflog); items 1-8 all implemented per plan with their arms present; findings 1-2 below verified; 4 candidates refuted
OUTSTANDING: nothing - report complete
```

Reviewed commit: `2a76d420`. Scope: the fourteen commits F1, F2, F3+F4, F5, O3, F6, F7 listed in the dispatch. Peer news-mark work explicitly out of scope.

## Verdict

**Ship.** Stage 5 is fit to close on this evidence, with two minor findings handed back and one mechanical caveat: this review could execute nothing (dead Bash), so the caller should run `npx vitest run` and `npx tsc -b` once from `frontend/` before closing, to restore the mechanical footing this review normally provides. No escalation: the change is frontend chart rendering, not the live trading or emission path, not irreversible, and this is a stage close, not a plan close.

**Cull: 7 raw -> 2 verified, 4 refuted, 1 left open.**

## Ground established

- **Commit order (reflog lines 3342-3387):** F1 red `6987647e` -> green `152b9b81` (61s); F2 red `7c506c3f` -> green `2d16f86c` (175s); F5 red `7208273f` -> green `6410b8c6` (334s) -> test refactor `f9a25b32`; spy `f3415cb6`; O3 red `51e1154d` -> green `6feff573` (569s) -> second arm `526a155e`; F6 red `67354332` -> green `a0ba6c69` (83s); F7 `655d8fe2`; close `2a76d420`. Red precedes green for every behaviour-changing pair. `f3415cb6` (F3+F4) is a single test-side commit, which matches the plan's own shape for items 3-4: the defect was in the TEST MODEL (the spy modelled neither clip nor lineWidth, so no arm could see those restores removed), so there is no production behaviour change to demand a red commit. `655d8fe2` (F7) is a type-level removal whose gate is `tsc -b`, per the plan's own statement.
- **Drift:** working tree HEAD is `d2169b80`, one commit past `2a76d420`, subject "tasks(bias): log the stage 5 review dispatch" (tasks file only). The working tree's `frontend/src` is therefore read AS the reviewed revision. Residual risk: uncommitted edits from the peer session cannot be ruled out with git dead; the peer's lane is Python docstring trims, so the exposure is low.

## Findings (verified)

1. **[minor] `frontend/src/features/chart/useOverlayData.ts:494-496`: stale forward-looking comment.** The bias redraw-key comment reads "a bias mark's drawn surface grows across L3 to L5, so a key naming today's fields is one that goes stale under the next layer". L5 was dropped by D471 (plan §10 item 2) before this code shipped. The comment's premise is dead, and it is exactly the class of prose the comment ruling (2026-08-26) and F7's own plan text target. One-line fix: state that the key names all seven `BiasPinLive` fields so a field addition forces a key decision, and drop the L3-to-L5 clause. ANALYTIC (read, not executed - no runtime component).

2. **[minor] `frontend/src/features/chart/useOverlayData.ts:249`: the ordinary signal path still maps unknown `signalType` to `'B'` (fail-open), sixteen lines below the F6 fix, with nothing at the site recording the asymmetry as deliberate.** `deriveSignalPins` resolves the bias side three ways and skips unknown (`biasSide`, :208-212, :232-233), while the plain signal pin keeps `dir: s.signalType === 'SHORT' ? 'S' : 'B'`. `signalCard.ts` admits arbitrary strings for `signal_type`, so a malformed card renders as a BUY arrow at a price. **Arguing the caller's other side, as asked:** (a) the trader-risk ranking is inverted - a signal pin reads as a trade call at a price, a bias capsule reads as context, so the surface F6 left fail-open is the more dangerous one; (b) item 5's own precedent widened F5 to the whole file precisely because two conventions in one file mislead the next reader, and two side-resolutions in one function are a tighter version of the same smell; (c) the repo's autonomous-bug-fix ruling makes the neighbour's fix a coding call that was already in reach. Against that: §8.4 item 6 names only the bias surface, the :249 behaviour predates the plan, and changing a rendered trade-signal surface un-asked inside a fix list is its own scope hazard - so leaving it was defensible, but leaving it UNMARKED is not. Suggested fix: route :249 through `biasSide` with an explicit recorded default, or a one-line comment citing the scope decision, plus a follow-up item. Not plan drift; verified as a real fail-open path by reading `signalCard.ts` (`signalType: str(raw.signal_type) ?? ''`). ANALYTIC.

## Refuted

- **"O3's capsule side mirrors the chip's surviving mutant"** (a literal re-introduced at `pins.ts:279` would leave the collision arm green while the capsule renders over the chip). REFUTED: `draw.test.ts:625,662-663` pins the capsule's rendered top at y=375 (= fixture H 400 - padB 26 + `BIAS_ROW.offset` 1) off recorded path moves through a real `draw(dc)` pass, so both the literal-at-draw-site mutant and a `BIAS_ROW.offset` mutant fail there. The O3 triangle is closed on all three legs: constants disjoint (`ChartEngine.test.ts:3040-3048`), chip constant vs rendered frame (`:520-539`), capsule constant vs rendered path (`draw.test.ts:662-663`).
- **"F1's ownership guard wipes a sibling's identical hover"** (two same-product charts, same mark key: A unmounts, `getHoveredMark() === A.ownHover` matches B's live hover and clears it). REFUTED: `useMarkerInfo.ts:42-44` updates `ownHover` on EVERY publish including null, and the pointer leaving chart A publishes a null hit (`show(null)` -> `hover(null)`, and the arm at `useMarkerInfo.test.tsx:366` pins the clear-on-exit). Reaching the corner needs a swallowed pointer-leave, which the DOM does not produce; even then the cost is one cosmetic frame on the sibling, self-healing on its next pointer move.
- **"F5's third commit hides an arm that never bit"**: REFUTED - `markerCardContent.test.ts` documents surviving mutant F5-3 and the hoisted-stub fix in its own comment; the arm carries a self-control (`expect(HOST_CLOCK()).not.toBe(CLOCK)`) that fails on any host where the stub does not take, so the arm cannot go silently vacuous again.
- **"F7's narrowed redraw key can suppress a redraw that used to happen"** (the dispatch's named risk): REFUTED - the bias key at `useOverlayData.ts:497-509` joins all seven remaining `BiasPinLive` fields; the two removed fields have ZERO readers anywhere in `frontend/src` (grep `\.episodeType|\.confirmingAt`: no hits), are not drawn by `drawBiasPins` (reads side/code/levelPrice/conviction/ts only) and not carded by `markerCardContent.ts`, so no pixel could have depended on them. A change in either field alone previously forced a repaint of identical pixels; suppressing that is the fix working.

## §8.4 item-by-item trace (question 4)

| Item | Fix landed | Arm landed | Notes |
|---|---|---|---|
| 1 F1 hover singleton | `hoveredMark.ts`; guard `useMarkerInfo.ts:41-45,103` | unmount-clears `useMarkerInfo.test.tsx:400-411`; sibling-survives `:413-426` | Second arm honestly documents that it passes before the fix (pins the guard's shape). Clean. |
| 2 F2 sort tie-break | `pins.ts:362-368` | `draw.test.ts:2048-2060`, both input orders, through the drawn hit-index | Dropping the tie-break fails exactly the `[b,a]` order (stable sort). Clean. |
| 3 F3 clip modelling | spy models clip as documented replacement; production clip block `pins.ts:321-328` | `draw.test.ts:703-712`: depth 0 + fillClips `[false,true,false,true]` over two marks | Plan's arm text ("second capsule and everything after still draw") is covered: a dropped restore turns the pattern `[false,true,true,true]`. Equivalent, arguably stronger. |
| 4 F4 width modelling | spy width stack; terminus restore `pins.ts:303-312` | `draw.test.ts:846-858`: tick and tether width 1 under frame lineWidth 4 | Clean. |
| 5 F5 timezone, whole file | `markerCardContent.ts:24-28` `cardTs` -> `axisClockFormatter()` (`axes.ts:185-215`); no `fmtTs` import remains | hoisted TZ stub above imports; host-vs-pinned self-control; expected values from an independent Intl formatter | Does NOT repeat the O3 constants-only shape despite the UTC+2 host masking the bug at runtime. Clean. |
| 6 F6 fail-open side | `biasSide` `useOverlayData.ts:208-212`, skip `:232-233` | NEUTRAL dropped from BOTH surfaces, LONG positive control, exact-shape `toEqual` + `not.toHaveProperty('price')`, priceless control (`useOverlayData.test.ts:218-263`) | Bias half clean; unmarked fail-open neighbour at `:249` is finding 2. |
| 7 F7 dead fields | `BiasPinLive` seven fields (`overlays/data.ts:136-150`); producer `useOverlayData.ts:234-242`; key `:497-509`; six fixtures; parse kept `signalCard.ts:75-76` | exact-shape `toEqual` gates re-addition; `tsc -b` is the type gate | No mutant, per the plan's own statement; consistent. Stale comment above the key is finding 1. |
| 8 O3 band geometry | `PAD_B = 29` (`ChartEngine.ts:58`); `TIME_CHIP_ROW = {offset:14, height:15}` (`:69`); draw site reads the constant (`:1470-1474`) | collision arm `ChartEngine.test.ts:3040-3048` (disjoint AND inside `[0, PAD_B)`); frame arm `:520-539` reads the rendered `fillText` y and requires exactly one in-band HH:MM print | Frame arm exceeds the plan's text - it is the honest closure of the measured survivor (M5). Clean. |

**Missing vs §8.4: nothing found.** No item implemented to a different reading, no fix narrower than its text (F6's boundary is the item's own wording), no plan-named arm absent. Scope drift: none - every new export (`axisClockFormatter`, `BIAS_ROW`, `TIME_CHIP_ROW`, `hoveredMark.ts`) traces to its item. The full request axis (`trace-to-request` proper) belongs to its own dispatch per the review charter; what is answered here is the plan-conformance half the caller listed as question 4.

## Open questions

- **`pins.ts:332` (capsule outline `lineWidth = 1`) has no arm pinning it** that I could locate, and it is not in any claimed mutant set. A leaked frame width would draw the capsule outline at 4px. Cannot settle without a mutation run; not a §8.4 claim, so recorded here rather than as a finding.
- **The claimed green baseline (188 files / 2373 tests; `tsc -b` clean) is UNVERIFIED** - Bash was dead all run. Every kill-claim above is analytic tracing, not an executed mutation.
- **Uncommitted peer edits to `frontend/src`** cannot be ruled out with git dead (reflog says the peer lane is Python docstring trims; low exposure).

## What was verified, and how

Read/Grep only (Bash dead, probed three times). Verified by reading: all eight fixes at their cited lines; all claimed arms present and asserting through production paths (draw passes, hit-index, rendered fillText, mounted-hook effects) rather than over constants - the one place the plan's own history had that failure (O3) now carries the frame arm; red-before-green ordering for all five behaviour pairs from the reflog; F7's zero-reader claim by whole-tree grep. NOT verified: any test execution, typecheck, or mutation application.
