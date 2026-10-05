# Delta profile scale: the tip is drawn at 12x on all products (D630)

```
STATUS: ORDERED BY THE OPERATOR AT 2026-10-05T07:16:36Z ("i want 12x implement it"). ON `main` AND PUSHED (red `15c79f30`, green `ab8520fa`). EVERY GATE OF STEP 3 PASSED (DONE). IT IS NOT DEPLOYED: THE DEPLOY AND THE LOOK ARE WHAT IS LEFT (NEXT).
LAST UPDATED: 2026-10-05T07:46:00Z (pasted), by the dispatching session, after the merge and the push. Before that 07:38:57Z (pasted), with the whole run started, and 07:31:51Z (pasted), at the dispatch.
DONE:
- The measurement behind the options (P4) and the options page, a private artifact named "Delta Profile Scale", published at 07:13:44Z: https://claude.ai/artifact/Pksqi6MT5TLpYptwTwKej8
- The operator's pick of 12, recorded in `tasks/operator-rulings.md` (2026-10-05, "the delta profile is drawn at 12x") with my readings.
- D630, the decision row (`6609ccdc`). That commit also carried another session's uncommitted edit to the D627 row of the same file, because the file was committed whole. The text is as that session wrote it, and that session was told at once.
- The plan and the brief (`7f84347a`). The ruling's entry is in `dab51fa6`, the commit of another session, which took it with an entry of its own; `7f84347a` corrects one stamp in it.
- The branch `delta-scale-12`, cut at 07:31Z in the worktree `D:\bs-worktrees\bs-heatmap-look` from `7f84347a1f9739e7c0f65c058d9e513df6b2256b`, status clean, the brief present in it, and `vitest\package.json` resolving through the junction. The deploy guard printed 0.
- The implementer (`sonnet-implementer-high`, dispatched at 07:32Z on the brief, back at 07:36Z) left two commits on `delta-scale-12`, and its report is `tasks/delta-profile-scale-report-2026-10-05.md`.
  - Red `873eb78b`: `profileBand.test.ts` only. 2 failed and 33 passed of 35, on the two assertions the brief names (4.725 against 18.9, and 23.625 against 94.5).
  - Green `761086f7`: `profileBand.ts` only. The constant is the one changed line that isn't a comment. 35 passed, with `draw.test.ts` at 99 and `ChartEngine.test.ts` at 152, as at the baseline.
  - I read both diffs against the brief. The code has no deviation, and the comments are true at 12 and cite D630.
- The caller's gates in the worktree at `761086f7`, 07:37Z to 07:38Z, with the deploy guard at 0:
  - `npm run -s check:no-legacy-client` is clean.
  - The mutant of S5 (`* DELTA_SCALE` taken out of `deltaW`): 2 failed and 33 passed. The case of S1 fails on "expected 1.575 to be close to 18.9", and the saturation case fails too. Reverted with `git checkout`, status clean, HEAD still `761086f7`.
  - `npx tsc -p tsconfig.app.json --noEmit` and `npx tsc -p tsconfig.node.json --noEmit` both exit 0.
- The whole frontend run in the worktree at `761086f7`, `npx vitest run --maxWorkers=2 --minWorkers=1`, 07:38:40Z to 07:44:46Z: `Test Files 185 passed (185)`, `Tests 2525 passed (2525)`, exit 0. The branch was cut before the news card's four tests (D631), which is why it isn't 2,529.
- The merge (step 4): the two commits cherry-picked onto `main` at `22371c71`, in order, as red `15c79f30` and green `ab8520fa`. `git diff --stat HEAD delta-scale-12` on the two files printed nothing. In the main tree at `ab8520fa`: the three test files of P8 passed 286 (35, 99, and 152), and `npx tsc -b --force` exit 0. Pushed with the full sha; `origin/main` read `ab8520fa` at 07:46:00Z. The range was those two commits, two files, and the secret scan of its added lines found nothing.
- S1 to S6 are yes. For S6 the whole run is the branch's; `main` holds one more change in another file (D631), which had its own whole run (185 files, 2,529 tests, by its session).
- D630's state cell carries the shas and the gates.
NEXT: NO AGENT AND NO JOB OF THIS SESSION IS RUNNING. Step 5 is left: the deploy in the CME daily break, 21:00Z to 22:00Z on 2026-10-05, and the look (S7). It is one deploy with D628, so its preconditions and its order are item 1 of NEXT in `tasks/heatmap-look-plan-2026-10-04.md`. After it, in the logged-in tab on `/es/chart`, `/gc/chart`, and `/nq/chart`: most rows of the band show a tip that can be seen without zooming the screenshot. Then the deploy's stamps go here and in D630's row.
DECIDED:
- The value, 12, is the operator's pick. I recommended 8 on the options page.
- DS1 to DS7 in `## Decisions` are mine.
- Review need check (2026-10-05, mine): no plan review and no code review. The change is one constant. The four test cases named in the brief show its whole behaviour, the caller runs the whole frontend suite and one mutant, and undoing it is one revert. A reviewer would have nothing to read that the tests don't already decide.
- The implementer works in the worktree of the heatmap look, `D:\bs-worktrees\bs-heatmap-look`, on a new branch. That worktree is clean, its branch `heatmap-look-a` is merged, and its `node_modules` junction is already in place, so a second worktree would cost a checkout for nothing.
OPEN:
- Nothing for the operator.
```

## CONTRACT

**FROZEN:** 2026-10-05

Goal: the delta tip on the chart's volume profile is visible on ES, GC, and NQ (the operator's
words: "the delta profile needs to show more").

Deliverables:

1. `DELTA_SCALE` in `frontend/src/features/chart/engine/profileBand.ts` is 12, for every product.
2. `profileBand.test.ts` pins 12: the ratio, the clamp at one twelfth, and a shared fixture whose
   rows lean less than one twelfth.
3. Every comment in the two files that states the scale, the clamp's threshold, or the share of
   saturated rows is true at 12 and cites D630.
4. The change deploys with D628 in the CME daily break of 2026-10-05, and the caller then looks at
   the band on the three products.

Checks that decide done (each is yes or no):

- S1. For a row under the clamp, the tip's width divided by `|delta| * perContract` is 12. Pinned by
  the case "draws the delta coincident inside the volume bar, from the same edge".
- S2. A row that leans exactly one twelfth draws a tip as long as its bar, and a row that leans
  0.075 draws a tip 0.90 of its bar. Pinned by the saturation case.
- S3. Both delta rows of the shared fixture lean less than one twelfth, and the case of S1 asserts
  that each tip is shorter than its bar.
- S4. The red commit changes only `profileBand.test.ts` and fails S1 and S2 while the constant is 3.
  The green commit changes only `profileBand.ts`.
- S5. With `* DELTA_SCALE` taken out of `deltaW`, the case of S1 fails (the caller's one mutant).
- S6. The whole frontend suite passes, `npx tsc -b --force` exits 0, and
  `npm run check:no-legacy-client` is clean.
- S7. After the deploy, on each of ES, GC, and NQ, most rows of the band show a tip that can be seen
  without zooming the screenshot.

Anti-goals:

- No scale per product, and no setting for the scale.
- No floor on the tip. A balanced row still draws none.
- No change to the band's width, its colours, its alpha, its row fill, or the re-bin rule.
- No change to VD3: the tip is scaled by the profile's volume maximum, never by its own.
- No file changes outside the two named, and nothing in the backend.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | The tip's length is set by one constant, `DELTA_SCALE = 3`, declared once and used once, in `deltaW`. | measured | `Grep DELTA_SCALE frontend/src/features/chart/engine/profileBand.ts` at `303d3412`: the declaration at line 99 and the use at line 296; the other six hits are comments. | 2026-10-05 |
| P2 | Four cases of `profileBand.test.ts` hold a number that depends on the scale: the shared fixture `BINS` (lines 41 to 45), the thin-tail case (lines 115 and 136 to 141), the ratio case (lines 187 to 200), and the saturation case (lines 274 to 298). | measured | `Read` of those lines at `303d3412`. | 2026-10-05 |
| P3 | The file's baseline is 35 tests, all passing. | measured | `npx vitest run src/features/chart/engine/profileBand.test.ts` in the main tree at 07:20Z: `Tests 35 passed (35)`, exit 0. | 2026-10-05 |
| P4 | At 3 a typical tip is 1.4 px (ES), 3.2 px (GC) and 2.3 px (NQ). At 12 it is 4.9, 10.7 and 7.8 px, and 20.5%, 34.3% and 29.1% of rows draw fully coloured. | measured | The query and its output are under "The measurement" below. | 2026-10-05 |
| P5 | At 12 the shared fixture's two delta rows would both sit on the clamp, so the assertions that each tip is shorter than its bar would fail. | mechanism | The rows lean 2/10 and 5/30, which are 0.20 and 0.167, and the clamp binds at 1/12, which is 0.083 (`deltaW`, line 296). Not run. | 2026-10-05 |
| P6 | At 12 the thin-tail case's tip would reach its floored bar, so `expect(delta[0].w).toBeLessThan(floor)` would fail. | mechanism | The bin is `volume: 0.2, delta: -0.1` against a maximum of 30. The tip is 0.1 * 3.15 * 12, which is 3.78 px, clamped to the bar's 2.1 px floor. Not run. | 2026-10-05 |
| P7 | `frontend/DESIGN.md` doesn't state the scale, so no design text changes. | measured | `Grep -i "DELTA_SCALE\|delta tip\|delta profile\|3x\|D342" frontend/DESIGN.md` returned no match. The same pattern returns 13 lines on `profileBand.ts`, so the pattern does find the subject where it is written. | 2026-10-05 |
| P8 | The band's layout and draw functions are used by `ChartEngine.ts`, and tested in `profileBand.test.ts`, `ChartEngine.test.ts` and `overlays/draw.test.ts`. | measured | `Grep "profileBandLayout\|drawProfileBand\|from '.*profileBand'" frontend/src`: six files, those four and `engine/types.ts`. | 2026-10-05 |
| P9 | No other session's branch changes the two files. | measured | At about 07:14Z, `git status` showed neither file changed, and no local branch had a commit on either file ahead of `main`. The two task files of the volume profile session's running legs (`tasks/vp-l2-review-fix-brief-2026-10-05.md`, `tasks/vp-upgrade-implementation-2026-09-22.md`) don't name `profileBand`; five older volume profile task files do, 30 times. | 2026-10-05 |
| P10 | On the live chart the tips are slivers on most rows of ES and NQ, and visible on a minority of GC's rows. | observed | Screenshots of the logged-in tab on `/gc/chart`, `/es/chart` and `/nq/chart`, 07:12Z to 07:14Z. | 2026-10-05 |
| P11 | The comment budget gate doesn't score TypeScript. | measured | `scripts/comment_budget.py` line 215 reads the diff of `*.py` only. | 2026-10-05 |

### The measurement

Read-only, on the stored daily profiles. The bar and the tip are computed the way `profileBand.ts`
computes `volW` and `deltaW`, in a 105 px band. Run with `-v from=2026-09-04` through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -tA -f -`.

```sql
with b as (
  select left(s.instrument, 2) as product, s.instrument, s.date,
         (e->>'volume')::numeric as vol,
         abs((e->>'buy_volume')::numeric - (e->>'sell_volume')::numeric) as ad
  from public.volume_profile_snapshots s, jsonb_array_elements(s.price_buckets) e
  where s.date >= :'from'
), m as (
  select instrument, date, max(vol) as maxvol from b group by 1, 2
), r as (
  select b.product, b.vol, b.ad, b.ad / b.vol as ratio,
         greatest(2.1, 94.5 * b.vol / m.maxvol) as bar,
         94.5 * b.ad / m.maxvol as tip1
  from b join m using (instrument, date)
  where b.vol > 0
), k as (
  select unnest(array[3, 5, 8, 12]) as k
)
select r.product, k.k, count(*) as bins,
       round(percentile_cont(0.5) within group (order by r.ratio)::numeric, 3) as med_ratio,
       round(100.0 * avg((r.tip1 * k.k >= r.bar)::int), 1) as pct_saturated,
       round(percentile_cont(0.5) within group (order by least(r.bar, r.tip1 * k.k))::numeric, 1) as med_tip_px,
       round(100.0 * avg((least(r.bar, r.tip1 * k.k) < 2)::int), 1) as pct_tip_under_2px,
       round(100.0 * sum(r.vol * (r.tip1 * k.k >= r.bar)::int) / sum(r.vol), 1) as pct_volume_saturated
from r cross join k
group by r.product, k.k
order by r.product, k.k;
```

The result, on the 21 trading days 2026-09-04 to 2026-10-02 (ES 1,497 rows, GC 1,896, NQ 1,790;
median lean 0.041, 0.056 and 0.049). Each cell reads ES / GC / NQ.

| Scale | Typical tip, px | Tips under 2 px, % | Rows fully coloured, % | Volume in those rows, % |
|---|---|---|---|---|
| 3 | 1.4 / 3.2 / 2.3 | 60.9 / 35.8 / 45.0 | 1.3 / 2.2 / 2.9 | 0.0 / 0.4 / 0.2 |
| 5 | 2.3 / 5.2 / 3.7 | 45.0 / 23.3 / 30.5 | 4.9 / 7.1 / 7.9 | 0.5 / 2.0 / 0.8 |
| 8 | 3.5 / 7.9 / 5.7 | 32.3 / 15.8 / 20.1 | 11.8 / 19.3 / 16.7 | 1.7 / 7.7 / 3.0 |
| 12 | 4.9 / 10.7 / 7.8 | 23.2 / 10.7 / 14.0 | 20.5 / 34.3 / 29.1 | 5.2 / 19.9 / 8.9 |

Predicted before the run: the saturated share at 3 would sit near the 3.4% to 5.8% that D342
measured in August. It came out at 1.3% to 2.9%, the same order on a different period.

Not measured: the live chart's own rows. A stored profile is one day at the house bin. The chart
applies the same rule to its own lookback and merges rows by zoom, so the widths there differ
somewhat.

## Decisions

- **DS1.** The constant is 12 (the operator's pick).
- **DS2.** The shared fixture keeps its three volumes (10, 30 and 20), so every volume assertion in
  the file stands. Its two deltas become -0.5 and 2, which lean 5% and 6.7%. Those sit under the
  clamp and near the measured median lean (4% to 6%). The file already uses fractional contracts in
  its thin-tail case.
- **DS3.** The saturation case uses two bins of volume 120. Their deltas are 9 and 10. Ten is exactly one
  twelfth, and nine is 0.075, which draws 0.90 of the bar, so the case keeps its 0.90 assertion.
- **DS4.** The thin-tail case's first bin gets delta -0.01, so its tip is 0.378 px at 12 and the
  case still shows that a thin tip gets no floor.
- **DS5.** Comments are made true at 12 and cite D630. The measured numbers live in the D630 row and
  not in the code. A sentence that reports the August measurement as history stays.
- **DS6.** No prefactor. Red, then green.
- **DS7.** The full mutation routine doesn't apply: the chart's band isn't on the signal path, the
  sizing path or a data-integrity path. The caller runs one mutant because it costs seconds.

## Steps

1. Red: the test edits of the brief, committed alone. Expected: 2 failed and 33 passed of 35.
2. Green: the constant and the comments in `profileBand.ts`. Expected: 35 passed.
3. The caller's gates, in the worktree and then on `main`: the legacy check, the one mutant (S5),
   the two type checks, and the whole frontend run with two workers. All of it before 13:25Z or
   after 20:00Z.
4. Merge by cherry-pick onto `main`, push, and add the shas to D630.
5. The deploy in the daily break, with D628, and the look (S7).
