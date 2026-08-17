# Chart gutter G15/G16 adversarial review

```
STATUS: complete
LAST UPDATED: report finished. Every finding, refutation and gate output below is on
              disk; the review worktree is removed and the main tree carries no edit of
              mine except this file and one `.gitignore` negation line.
CULL: 15 raw -> 6 verified (2 major, 4 minor) -> 5 refuted -> 4 open questions
CHECKED: `git diff 6ec1194~1 7e257ce` and `git show de3488b` in full, plus the per-commit
         file lists (7e257ce touches 2 files, de3488b 4; the other session's 5a3e92b is
         cleanly separable);
         `restingBand.ts`, `restingBand.test.ts`, `keyLevels.ts`, `bands.ts`, the G6 and
         gutter-culling blocks of `ChartEngine.test.ts`, `gen-golden-fixture.mjs`
         `levelsFor`, the `levels.kl` and `expected.gutter` blocks of
         `mockup-golden.json`, `chart.css`'s `.lvl .d` rule, `FS_MAP`;
         repo-wide grep for `textRight`, `RestingBandLayout`, `textX`, `VALUE EDGE`,
         `RESTING`, `CONFLUENCE`, `vpMarker`, `APPROX|PARTIAL`, and a Python-side grep
         for any server composition of these descriptors;
         a live probe dumping every `fillText` from the G6 draw (bands, x, textAlign);
         a live probe of three COB blocks merging into one level, with and without the
         dedup guard;
         a 15-mutant round over `restingBand.ts` and `keyLevels.ts`;
         `6ec1194` re-run and confirmed red for the stated reason;
         eslint error counts at all four commits in the chain
CONFIRMED: 2 major, 4 minor, all with a pasted command behind them.
OUTSTANDING: nothing I intended to check is unchecked. Not run: the Playwright harnesses
             (`headless:golden`, `headless:g8`), which need a browser download; the unit
             golden gate inside `ChartEngine.test.ts` covers the same fixture and is green.
             The main working tree's other pending edits (`optionsHistory.test.tsx`,
             `lastSession.test.ts`, `must.ts`) belong to the second session and were not
             touched; `frontend/package-lock.json` shows modified with an empty content
             diff, which is line endings only.
```

Subject: the two commits `7e257ce` (anchor each resting size to its own bar, red half
`6ec1194`) and `de3488b` (shorten the two composed level descriptors), against the
operator rulings of 2026-08-17.

Scope: exactly those two commits. G1 to G14 gated at `8f372d9` and are out of scope.

**Verdict: NEEDS-FIXES.** The shipped behaviour is correct on every path I could
construct. Both majors are missing guards, one test each. Escalation to the max-effort
final gate is NOT warranted: 36 changed lines across two frontend modules, nothing
irreversible, nothing on the trading or emission path, and the plan's earlier items were
gated separately.

---

## Baseline and gates, all run

```
$ npx vitest run  (whole frontend suite, at de3488b in a detached worktree)
 Test Files  134 passed (134)
      Tests  1483 passed (1483)

$ npx tsc -b --noEmit        -> rc 0, silent
$ npx vite build             -> built in 1.74s, index-Dc0-S2Gz.js 696.38 kB
                                (G14 recorded 696.42 kB; the 40-byte shrink is the
                                 22 characters of deleted string literal)
$ node scripts/gen-golden-fixture.mjs
  golden fixture written: 150 bars, view 60/90, 3 gutter chips, 2 session bands
$ git diff --numstat frontend/src/test/fixtures/mockup-golden.json
  (no output: zero content diff, line endings only)
$ node scripts/run-knip.mjs  -> 1 file / 17 exports / 6 types, unchanged, none in a
                                file these commits touched
```

ESLint, counted per commit in the chain (`eslint . -f json`, summed `errorCount`):

```
e619cdc  total_errors=19  chart_files={'ChartEngine.test.ts': 4}
6ec1194  total_errors=19  chart_files={'ChartEngine.test.ts': 4}
7e257ce  total_errors=20  chart_files={'ChartEngine.test.ts': 5}
de3488b  total_errors=19  chart_files={'ChartEngine.test.ts': 4}
```

## Red-first, verified mechanically

`6ec1194` is test-only (one file). Checked out in a detached worktree and run:

```
 x restingBandLayout > right-aligns each printed size against its own bar, not against a fixed column
   -> expected undefined to be 924 // Object.is equality
 src/features/chart/engine/restingBand.test.ts:181:43
 Test Files  1 failed (1)
      Tests  1 failed | 11 passed (12)
```

924 is `BAND.x0 + TEXT_W` = 900 + 24, so the red state is exactly the ruled anchor
missing. Red is in git history on its own commit, for the stated reason.

## Mutation round (mine, 15 mutants, adversarial to the implementer's 3)

Run at `de3488b` in a detached worktree with `node_modules` junctioned in, against
`restingBand.test.ts` + `ChartEngine.test.ts` + `draw.test.ts` for geometry, and
`keyLevels.test.ts` + `ChartEngine.test.ts` + `draw.test.ts` for the descriptors.

```
baseline: GREEN
SURVIVED  R1 textAlign flips to left, so every number paints over its own bar
SURVIVED  R2 the all-zero fallback becomes a full-length bar
KILLED    R3 MAX_BAR 58 -> 60 (breaks the 24+4+58+4 = 90 sum)
KILLED    R4 TEXT_W 24 -> 26 (breaks the same sum from the other side)
KILLED    R5 TEXT_GAP 4 -> 6
KILLED    R6 RIGHT_INSET 4 -> 6
KILLED    R7 anchor reverts to the fixed column (the ruled misread)
KILLED    R8 the draw pass paints at the bar's own x
KILLED    R9 the draw pass paints at the bar's RIGHT edge
KILLED    R10 MIN_BAR floor removed, so a tiny bar vanishes and its number slides right
SURVIVED  K1 the +RESTING dedup guard is dropped
SURVIVED  K2 the needle stops matching, which is the guard dropped by another route
KILLED    K3 VAH reverts to the mockup teaching text
KILLED    K4 the merge suffix reverts to the long form
KILLED    K5 VAH loses the APPROX/PARTIAL marker entirely
restore baseline: GREEN
```

Method note, because it nearly produced a false clean sheet. The first run of this driver
reported `baseline: RED` and every mutant "KILLED". The cause was the 8.3 short path
`C:\Users\TATEND~1\...` as vitest's cwd, under which vite resolves nothing and the run
exits 1 with "no tests". Without the baseline line in the driver, that run would have read
as 15 of 15 killed. The table above is the long-path rerun.

---

## Findings

### [major] `frontend/src/features/chart/overlays/keyLevels.ts:195` - the `+RESTING` dedup guard is a line this commit changed and no test kills it

`if (!best.d.includes('+RESTING')) best.d += ' +RESTING';`. Mutants K1 (drop the guard)
and K2 (make the needle unmatchable) both survive the whole suite. No spec puts two COB
blocks inside epsilon of the same draft: `keyLevels.test.ts:162` uses one block, `:183`
uses one block that deliberately finds no draft.

Reachable, and not a corner case. `eps = max(0, epsilonTicks) * tickSize` is 3 ticks, 0.30
on GC, and two large resting blocks a tick or two apart is the ordinary shape of a book
cluster. I ran it rather than argued it. Three blocks at 2650.05, 2650.15 and 2649.90
against a POC at 2650, `epsilonTicks: 3`, `tickSize: 0.1`:

```
guard present:  POC DESC = "POC +RESTING"                        merged = 3
guard removed:  POC DESC = "POC +RESTING +RESTING +RESTING"      merged = 3
```

30 characters, which is the same length as the pre-shortening worst case this very commit
exists to remove. The guard is the only thing between the descriptor change and its own
regression, and it is untested.

Fix: one case in the D9 describe block, two blocks inside epsilon of POC, asserting
`descOf(lines, 'POC')?.d` is exactly `'POC +RESTING'` and `mergedCobPrices.size` is 2.

### [major] `frontend/src/features/chart/engine/restingBand.ts:168` - `x.textAlign = 'right'` is not pinned, and it is half of the anchor this commit exists to move

`textX` is a RIGHT edge. It only means "the number sits 4px left of its own bar" because
the draw pass sets `textAlign = 'right'` one line above the `fillText`. Mutant R1 flips it
to `'left'` and the whole suite stays green. Under R1 every number starts at `textX` and
runs rightwards straight across its own bar, which is a worse render than the misread
`7e257ce` was written to correct, and nothing sees it.

The implementer's round was 3 mutants, all on the `textX` expression and the `fillText`
call (`mutate_textx.py` in the session scratchpad), and the log at
`tasks/chart-gutter-redesign.md:143` records "3/3 killed". That count is true and
incomplete: the position assertions added at `ChartEngine.test.ts:1853-1855` record `x`
only, while the recorder they read (`ChartEngine.test.ts:129-132`) already captures
`fillStyle` and `font`.

Fix is one token plus one line: add `align: String(ctx.textAlign)` to the `calls` push, and
assert it on one of the three sizes. Measured live, the resting-size calls are the only
`textAlign: 'right'` calls on that canvas, so the assertion is unambiguous.

### [minor] `frontend/src/features/chart/engine/restingBand.ts:138` - the `visibleMax === 0` fallback is unpinned

`const len = max > 0 ? (l.size / max) * MAX_BAR : MIN_BAR;`. Mutant R2 changes the else
branch to `MAX_BAR` and survives. The branch is reached whenever every visible level
carries size 0, and since this commit it decides `textX` as well as `w`: under R2 every
number would jump 55px left onto the price-axis boundary instead of sitting at the right
of the band.

The behaviour as written is correct. What is missing is a case, and the spec that looks
like it covers this does not: `restingBand.test.ts:126-142` includes a `size: 0` level but
its fixture also has a 100,000 level, so `max > 0` and all three bars take the true branch.

Fix: `restingBandLayout(input({ cob: [{ px: 2650, size: 0 }, { px: 2640, size: 0 }] }))`,
asserting `w === MIN_BAR` and `textX === BAND.x1 - 4 - MIN_BAR - 4` on both.

### [minor] `frontend/src/features/chart/engine/ChartEngine.test.ts:1853-1854` - the two new position assertions restate the implementation's own arithmetic, and they were written after the code

`expect(at('400')).toBeCloseTo(b.restX1 - 4 - 58 - 4, 9)` is `right - w - TEXT_GAP` with
the numbers substituted. The red commit `6ec1194` touched only `restingBand.test.ts`; these
two lines arrived in the green commit `7e257ce`, added because a draw-pass mutant survived
the first round. That is mutation-driven strengthening rather than red-first, and this
repo's rule is explicit that mutation does not substitute for red-first precisely because
it cannot tell a test written against the requirement from one written against the
implementation.

Mitigating, and why this is minor rather than major: the requirement-derived assertion does
exist and was red-first, at `restingBand.test.ts:185`
(`bars[0].textX === BAND.x0 + TEXT_W`, the ruled 90px sum rather than the formula), and
R8/R9 confirm the ChartEngine pair is load-bearing on the wiring. No action beyond noting
that the wiring guard's provenance is weaker than the layout guard's.

### [minor] `7e257ce` shipped one new eslint error, and `de3488b` cleaned it inside a commit whose message and scope are about copy

Measured above: `ChartEngine.test.ts` goes 4 -> 5 -> 4 across the two commits. The new one
was `const at = (t: string) => calls.find((c) => c.t === t)!.x;`, a
`@typescript-eslint/no-non-null-assertion`, which `de3488b` rewrote to `?.x ?? Number.NaN`.

Two separate things, both small. `tasks/chart-gutter-redesign.md:143` claims 7e257ce was
"eslint clean on the touched files", which is false; the file it touched was the file that
regressed. And `de3488b`'s commit message describes a two-string copy change and says
nothing about carrying a lint fix for the previous commit, so the diff contains a hunk the
message does not account for.

The log's own next entry (`:150-151`) does record the rewrite honestly, so the record
self-corrects one line later. Fix: correct the 7e257ce line in the log.

### [minor] `frontend/src/features/chart/engine/restingBand.ts:121-123` - `RestingBandLayout` is now a one-field wrapper with nothing to wrap

With `textRight` deleted, the exported interface is `{ bars: RestingBar[] }` and both call
sites are `const { bars } = restingBandLayout(...)`. Returning `RestingBar[]` directly
would delete the interface, the destructuring at both sites and one exported name, and read
the same. The counterweight is real and is why this is minor: it widens the diff past the
minimum the ruling needed, and `RestingBar` would have to be exported to name the return
type. Worth doing on the next change to this module rather than as its own commit.

---

## Refuted attacks (tried, and the code survives)

1. **"A bar at `MIN_BAR` pushes its number past `restX0` into the price-axis band."**
   Backwards. A short bar pushes its number RIGHT. `textX = x1 - 4 - w - 4`, so at
   `w = MIN_BAR = 3` the anchor is `x1 - 11`; the worst case is `w = MAX_BAR`, which is
   exactly `restX0 + 24`. The change therefore cannot make the axis bleed worse than the
   fixed column did: identical at the worst case, strictly better everywhere else.
   Measured live, bands `restX0 600 / restX1 690`, the three sizes painted at
   `400 -> 624`, `200 -> 653`, `100 -> 667.5`, all `textAlign: right`.
2. **"`at('100')` in the ChartEngine case can bind to a price-axis label."** No. The full
   `fillText` dump for that fixture shows the axis labels are `"90.00" ... "110.00"` at
   `x 532`, `textAlign left`, so `'100'` matches exactly one call, the resting size at
   `x 667.5`. The `?? Number.NaN` softening added by `de3488b` does not weaken it either,
   since `expect(NaN).toBeCloseTo(...)` fails.
3. **"The shortened `+RESTING` needle can now match something it should not."** It cannot.
   `+RESTING` is written by exactly one line in the codebase, the merge loop itself, and
   nothing else composes a descriptor containing `+`. Every other producible fragment is
   `POC`/`VAH`/`VAL`/`PD *`/`PDH`/`PDL`/`SESSION *`/`WEEKLY *`, a liquidity `NN% ... N`,
   ` . APPROX`, ` . PARTIAL` or ` . NAKED`. The naked pass runs after the merge pass, so it
   cannot poison the needle either. Dedup semantics are unchanged: old needle and new
   needle are each the appended suffix minus its leading space.
4. **"`RestingBandLayout.textRight` still has a reader somewhere."** It does not. Grep over
   `frontend/src` and `frontend/scripts` returns zero hits for `textRight`.
5. **"The golden fixture keeping the old strings leaves a test asserting a string
   production can never emit."** It does not, and I checked the whole path rather than the
   claim. `gen-golden-fixture.mjs:96-97` injects `d` as a literal into `levels.kl`;
   `composeKeyLevels` is never called; `expected.gutter[0].d` and `[1].d` are the same two
   literals coming back out of the renderer unchanged. So the golden gate asserts
   pass-through, not production. The two specs that DID inject the old literals as
   stand-ins for production were both realigned in the same commit
   (`ChartEngine.test.ts:713,720` to `VAH · APPROX`, `draw.test.ts:894,922` to `VAH`), and
   no other site in `frontend/src` carries either old string. Regenerating the fixture
   produces zero content diff, which I ran.

---

## Clean, verified

- **The 90px derivation holds and is pinned from both ends.** R3 (`MAX_BAR`), R4
  (`TEXT_W`), R5 (`TEXT_GAP`) and R6 (`RIGHT_INSET`) are all killed, so any change that
  stops the four summing to 90 fails a test rather than silently overlapping the bars. The
  full-length bar's anchor is `restX0 + TEXT_W` by arithmetic and by assertion.
- **The ruling itself is pinned.** R7 reverts the anchor to the fixed 24px column and dies.
- **Both shortened strings and the honest markers are load-bearing.** K3, K4, K5 killed.
- **No backend consumer.** `grep` over `src/` for `VALUE EDGE`, `+RESTING` and quoted `VAH`
  returns six hits, none of them a descriptor composition: a Telegram label map key
  (`formatters.py:244`), two magnet-kind strings in `signals/construction.py`, a comment in
  `bias_tracker.py` and a field extractor in `ai/output_quality.py`. The descriptors are
  composed client-side only, as claimed.
- **Overlong descriptors degrade rather than break.** `chart.css:122-127` gives `.lvl .d`
  `text-overflow: ellipsis`, so the remaining overflow truncates inside the chip.
- **Scope.** `7e257ce` touches 2 files, `de3488b` touches 4, all inside the two work items.
  The other session's `5a3e92b` sits between them and is cleanly separable (3 files, all
  under `docs/` and `tasks/`, none shared).

## Open questions

- **The shortening reduces the worst case but does not clear the 90px field, and the commit
  message does not say so.** Worst producible descriptor before: 49 characters
  (`VAH · VALUE EDGE · PARTIAL +RESTING · BLK · NAKED`). After: 30
  (`POC · PARTIAL +RESTING · NAKED`). The field was measured at 90px against an
  11-character ruling example, so 30 characters still overflows by roughly the same
  multiple that 31 did in the §5.3 measurement. `de3488b`'s message says the two rejected
  remedies fail "for a worst case that still would not fit" but never says the chosen one
  also does not. This is corrected outside my scope by `b448eb1`, which measures each
  string in a browser and reports two truncating cases, so the record is now honest; I
  raise it only because a reader of `de3488b` alone would take the opposite impression.
- **`b448eb1`'s production-string list, which is outside my scope, is not the worst case.**
  Its maximal stacks use `APPROX`; `PARTIAL` is one character longer and is equally
  producible (`useOverlayData.ts:147`). `SESSION HIGH +RESTING · NAKED`,
  `WEEKLY HIGH · NAKED` and a liquidity `100% · 12345 +RESTING · NAKED` are also producible
  and absent. None of these would flip a `fit: true` assertion, so it changes reported
  numbers rather than a gate. Flagging it for whoever owns that harness next.
- **The per-bar anchor introduces one collision the fixed column could not have, and
  nothing records it.** Under the old layout every number sat left of `restX0 + TEXT_W` and
  every bar started at or right of it (`restingBand.test.ts:105` asserts exactly that), so
  a number could never be painted over a bar. Now a short bar's number sits inside the
  horizontal span longer bars occupy: in the live fixture the `100` label spans about
  `x 650` to `667.5` while the `400` bar spans `628` to `686`. They only collide if the two
  levels are within roughly 7px of each other in y, which at the probe's 16.5px per price
  unit means levels under half a point apart, so it is a wide-range or dense-book case
  rather than the common one. This follows from the operator's ruling and is not a defect
  against it; what is missing is the note. The module docstring records the other accepted
  cost of this design (the relative scale meaning nothing across frames) in the same
  paragraph, so the omission stands out. Whether it is acceptable is a look, which makes it
  the operator's call rather than a coding one.
- **At the `xl` text step a four-character size overflows its 24px reserve by about 1.3px**
  (`FS_MAP.xl = 12.5`, font `11.5px Consolas`, advance about 6.3px). Pre-existing from G6,
  unchanged by this commit at the worst case, and already named in the module docstring
  (`:66-69`, "anything past that bleeds into the price axis rather than being clipped").
  Recorded so it is not rediscovered as new.

## Not run

- `npm run headless:golden` and `npm run headless:g8` need a Playwright browser download.
  The unit golden gate inside `ChartEngine.test.ts` exercises the same fixture and is green,
  and the fixture regenerates byte-identically, so the pass-through claim is covered; the
  computed-style half of G8 is not, and it is out of scope anyway.
