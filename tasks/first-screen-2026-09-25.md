# First edge screen: F1, F4, A4 and A5 (plan, revision 1)

```
STATUS: complete (2026-09-27): answer C of P15, no cell passed discovery and the holdout stays unspent
LAST UPDATED: 2026-09-27, 6.9's records committed and the task closed; 05:20Z, discovery committed (answer C: nothing passed) and the holdout refused as unspent; before that 2026-09-26, R1's branch prepared and its leg dispatched; 20:08:24Z, review round 1 planned (R1 planner): on disk the CONTRACT with the D601 AMENDED line, Premises 1-86, Decision 18's note, Phase R1 (steps R1.1 to R1.5, above Risks), Phase 6 updated for R1, Risks R1-R19, Working notes 1-64; before that 2026-09-26, review round 1 adjudicated and its fix planning dispatched; the mutation run stopped for memory at 54 of 89; 18:10Z, the go recorded and the CONTRACT frozen; before that 2026-09-25T21:27:45Z, prose check passed (vale_changed.py: 0 on changed lines) and extraction re-checked on the final text (row 75) (second leg); on disk: CONTRACT (unfrozen), Premises 1-75, Decisions 1-24, Steps preamble, Rules 1-6, Phases 1-6 with the helper files, Risks and escalation (R1-R17), Working notes 1-52
TOOLS: PowerShell answered `git rev-parse HEAD` = b5e366f6c6a7ab5141853b2a8e59faee6d42de55 at 2026-09-25T16:30Z, 0eba24bb8aead90fc2bdd22b4c2daa4a5dfead89 at 16:58Z, 27acda261b502510dba7ba37e9f4b392d977a281 at 17:08Z, dd915095ade6e2f0055e5af1a6cb0d19976a52f8 at 17:32Z and 6671fc1f13508df8435f2eb6db27666ba8eb2bf3 at 17:51Z, 18:11Z, 18:47:56Z, 19:08:53Z and 19:23:15Z. Bash returned empty for the same command and is not trusted this run. Second planner leg (after the first died on a session limit): PowerShell answered 67081e5aeedb860fb7780cb42785c8506aa80c84 at 20:35Z, 20:41:01Z, 20:55:16Z, 21:16:41Z, 21:22:32Z, 21:25:03Z and 21:25:57Z; Bash not used. R1 planner (2026-09-26): Bash returned empty for `git rev-parse HEAD` and is not trusted this run; PowerShell answered f1a8468253b50390d5caec65f51e9c8caece654a at 19:04:11Z and 19:13:25Z (worktree at 15412d9597280316f19956ce55e09f3326ec10d2), then c1745755c1af229b238d393a97e6286c49ad82ed, 7f37326225baa70cf05121d3a1d9de11175103e3 and 3df6b77f995101958d5c5d00300b0547d37bf74d before 20:08Z.
DONE: `67081e5a` partial plan; `a04532e9` plan finished; the go (register, 2026-09-26), the plan review waived and the CONTRACT frozen, `543a32df`; 6.0 items 1 to 3 (2026-09-26, not commits): `cline --version` printed `3.0.64`, exit 0; worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen` on branch `first-screen` from `543a32df`, hooksPath `scripts/hooks`; the extractor's blob and the three helpers' lines all equal 6.0 item 3's
6.0 item 4 BASELINE (rerun at the operator's word after Claude Code stopped the first run for low host memory): `8408 passed, 1 skipped, 26 deselected, 242 warnings in 460.65s`, exit 0, 471 s wall, worktree at `543a32df`
PHASE 1 (branch `first-screen`): `c0281a0d` test, `400ec39a` feat; 6.1 item 5 passed: one file each, blobs `c78160c5` and `e4f39a00` equal the plan's, `git status --porcelain --untracked-files=no` empty, `15 passed in 0.78s`
PHASE 2: `b888812b` test, `38b76472` feat; 6.1 item 5 passed: one file each, blobs `0180db4c` and `4da8fb81` equal the plan's, status empty, `30 passed in 1.32s`; the leg reported no departure
PHASE 3: `1b357c49` test, `f2cb8e3e` feat; 6.1 item 5 passed: one file each, blobs `50032405` and `68b3af9c` equal the plan's, status empty, `18 passed in 4.19s`; no departure
PHASE 4: `36f4078f` test, `9b5de810` feat; 6.1 item 5 passed: one file each, blobs `9c207667` and `78e25447` equal the plan's, status empty, `24 passed in 3.73s`; no departure
PHASE 5: `930755e7` test, `15412d95` feat; 6.1 item 5 passed: one file each, blobs `ed5830b0` and `d36fad37` equal the plan's, status empty, `37 passed in 13.90s`; the five test files together `124 passed in 18.34s`; no departure
6.2 FIRST RUN: stopped by Claude Code for low host memory (2,481 MB free of 16,075 afterwards) after 54 of 89 mutants, all 54 KILLED, no SURVIVED, NOT APPLIED or ERROR (`<scratchpad>\first-screen-mutants.log`); it left the mutant "drop `and tc >= bar`" in `scripts/first_screen.py`, restored by 6.2's recovery, the file's hash now `d36fad37` again and the status empty; it reruns in full only at the operator's word
6.3 REVIEW ROUND 1: `85a6f73c` report `docs/first-screen-code-review.md`: 0 blocker, 2 major (the tests can't see the wiring, 15 reviewer mutants survived; the P14 `CODE` guard misses the imported modules), 3 minor (`tc` omits the control pool's shared error, analytic; discovery exits read the first holdout session's bars; taste on three asserts); worktree left clean. Adjudicated into `tasks/first-screen-review-fixes-r1.md`
R1 PLANNING (opus-planner, 2026-09-26, finished): `a6c04d00` opened, `5742bb83` `tc` simulation (note 55, no P11 amendment), `507a65cf` decisions (notes 56 to 59), `dc5db1eb` mutant runs (notes 60 to 63), `7f373262` Phase R1 (heading "Phase R1: review fixes", above `## Risks and escalation`) with the five revised blocks, the 117-entry mutants block, Phase 6's R1 counts and Premises 76 to 86; `3df6b77f` the D601 row in `docs/work-inventory.md`; the commit carrying this line adds the CONTRACT's D601 AMENDED line, Decision 18's note and Risks R18 and R19. Step outputs are the formal replay's (`<scratchpad>\fsv\r1\tree`, commits `b3ba0d1d` to `25ebf664`). New blobs: arms test `ad30919d`, features test `c7366378`, scoring test `57265b30`, stats test `aaf203c9`, `scripts/first_screen.py` `250a190c`, mutants `575355fc`. Counts: data 15, features 31, arms 29, scoring 27, stats 53, 155 in all; mutants 117; brief R1 227 lines, 20 command blocks
R1 BRANCH PREP (2026-09-26): `de5953e8` merges `main` (at `ea56d2c8`) into `first-screen`; it brought only `tasks/` and `docs/` files, so 6.0's baseline of 8408 still stands; 6.0 item 3 again: extractor `447dffa4`, brief `99e8ce6a`, mutate `abac564e`, mutants `575355fc` (35323 bytes), all as the plan names; `python first_screen_brief.py R1` printed `227 lines, 20 command blocks`, then the one-command-per-call line added under its title (231 lines)
R1 LEG REFUSED (2026-09-26T20:13Z): Cline exited 1 at once with `Daily free model limit reached ... Try again in 22h 4m` (about 2026-09-27T18:17Z); no commit, the worktree clean at `de5953e8`. No fallback route is ruled, so the route is the operator's: wait for the reset, or name another.
R1 ROUTE (operator ruling 2026-09-26, "use Space Bunny from opencode zen", register entry of that date): `opencode/space-bunny-free` at `--variant max`.
R1 LEG, SPACE BUNNY (dispatched 23:04Z as `opencode run --dir <wt> -m opencode/space-bunny-free --variant max --auto "<one-line prompt>"`, log `<scratchpad>\first-screen-leg-R1.log`): R1.1 `39749cc7`, R1.2 `f69b8e7f`, R1.3 `15eacde1`, R1.4 `23c36a91` (red `10 failed, 43 passed`, the ten named tests), each one file with the expected changed line, and the four blobs `ad30919d`, `c7366378`, `57265b30`, `aaf203c9` in HEAD's tree. Then Claude Code's memory reaper stopped the leg and its watcher at about 23:06Z with the session idle: R1.5's `scripts/first_screen.py` is written (blob `250a190c`, 20075 bytes, as expected) and NOT verified or committed. No opencode process is left. The count of opencode `level=ERROR` limit, credit or funds lines went from 693 to 694, and the new line is opencode's title helper (`agent=title`, `gpt-5.4-nano`) on funds, not a refusal of Space Bunny; a refusal check must filter to `modelID=space-bunny-free`.
R1 DONE: R1.5 re-dispatched alone on Space Bunny in a FOREGROUND call (operator ruling 2026-09-26, "go"; log `<scratchpad>\first-screen-leg-R1-5.log`), exit 0: `932e87ea fix(screen): close the guard and look-ahead gaps`, one file, 29 insertions and 7 deletions, blob `250a190c`. All five R1 blobs in HEAD's tree as the plan names, tracked status empty, the five test files `155 passed in 9.53s`, ruff clean over the six files.
6.2 DONE (operator ruling 2026-09-26, "yes if you recommend it"): in four foreground parts of 30, 30, 30 and 27 made by `<scratchpad>\split_mutants.py` from `first_screen_mutants.json` (`575355fc`; same 117 names in the same order), each `python first_screen_mutate.py <scratchpad>\mutparts\mutants-part<n>.json .` from `$wt` after a free-memory check (3,202 to 3,702 MB free). Each part ended `killed <n> of <n>; worktree clean` and exited 0, in 101, 153, 238 and 198 s: **117 of 117 killed**, no SURVIVED, NOT APPLIED or ERROR line. Logs `<scratchpad>\first-screen-mutants-part1.log` to `part4.log`.
6.4 DONE: `git diff --stat 543a32df HEAD -- tests ":!tests/scripts/test_first_screen_*"` printed nothing; the suite in `$wt` as a FOREGROUND call ended `8563 passed, 1 skipped, 26 deselected, 242 warnings in 296.32s`, exit 0, no `FAILED` or `ERROR` line (baseline 8408 plus 155; log `<scratchpad>\first-screen-suite.log`); ruff over `src scripts tests` `All checks passed!`.
6.5 DONE: `git diff --cached --name-only` printed nothing; `bff7dee8 merge(screen): bring in the first edge screen` (10 files, 2895 insertions); on `main` ruff `All checks passed!` and the five test files `155 passed in 9.46s`; helpers removed, worktree status empty, `git branch -d first-screen` (was `932e87ea`). `git worktree remove` unregistered the worktree but couldn't delete its empty directory, because the phase-1 Cline hub (pid 21744, `--cwd` the worktree, listening on 25463 with no connection and no other Cline process up) held it; I stopped the hub and the directory went.
DATABASE: `docker start booksmart-timescaledb-1` at about 23:37Z (operator ruling 2026-09-26, "yes"; the database alone), `pg_isready` accepting at once. The container's clock read `StartedAt 2026-09-27T05:13:48Z` against the host's 23:37Z, so the Docker VM's clock is skewed; the screen's windows are fixed timestamps, not `now()`.
6.6 DONE on `main`: (1) **H0 = `c8b13de927ac63ee92183c9abd45aec3193f36e1`**. (2) The fingerprint returned P2's three rows exactly: ES 107724 `06d6ff193a41648440e6c0c4d59c5fd4`, GC 201456 `3b4c9c56ea93e9c981e078003d8c61a6`, NQ 106381 `812728b9ec4110291c6cb97d4f1273c8`. (3) `python scripts/first_screen.py --half holdout` printed `refused: discovery uncommitted (P14)`, exit 1; the CODE status line printed nothing. (4) 3,478 MB free, CPU 31%. Between the merge `bff7dee8` and H0 the other session's batch merge `464fc1bb` changed one CODE path, `scripts/replay_ledger.py` (`cfdc3e34`: a `transitions` column in `EPISODES_SQL`, `parse_transitions`, one `EpisodeEvent` field). The screen imports only `PSQL` and `parse_stamp` from it, and both are unchanged; no other module the screen imports changed, and the five test files still give `155 passed` at H0. So discovery runs at H0 as the code the screen was built and mutated against.
6.7 DONE: discovery ran once in the FOREGROUND at `08307cb3` (only `tasks/` changed since H0), exit 0 in 41 s, log `<scratchpad>\first-screen-discovery.log`; `9bc7fa1e tasks(screen): record the first screen's discovery` (results file and the 121-line CSV). Eligible cells 25, **cells passed 0**, permutation tests 9, **passed 0** (lowest p 0.10585, A4 GC). The second run printed `refused: discovery spent (P14)`, exit 1.
6.8 DONE (2026-09-27T05:18Z): the fingerprint again returned P2's three rows exactly (ES 107724 `06d6ff19...`, GC 201456 `3b4c9c56...`, NQ 106381 `812728b9...`); `--half holdout` printed `refused: nothing passed (P14)`, exit 1, and wrote nothing. **Answer C** of P15; no cell meets F (`t0 <= -bar` among eligible cells) and no permutation test meets D. The holdout stays unspent.
6.9 DONE: `48f72024 docs(screen): record the first screen's result`, ledger entry 8.72 (answer C, each arm's `ALL` cell per product, the permutation p values, the runs, the F4 target-reached count, the smallest edge the screen could see) and the "Result, 2026-09-27" pointer in `docs/strategy-library.md` section 2; no library status changed. `vale_changed.py`: 0 on changed lines.
NEXT: none. The database (`booksmart-timescaledb-1`) was started for this screen, which no longer needs it; whether it stays up is the operator's. PUSH waits: at 2026-09-27T05:25Z `origin/main` was `0e66a474` and 101 commits sat above it, most of them other sessions' (among them `src/` work such as `74e1d575` and the batch merge `464fc1bb`), so under the 2026-09-23 ruling this screen's commits go up only after theirs are on `origin/main`, in the pinned-sha form.
DECIDED: arms F1, F4, A4, A5 are fixed inputs (operator ruling 2026-09-25, my recommendation taken, D298); admission rule and the measured split (Working notes 16, 20); everything in the CONTRACT's P1 to P15; Decisions 1 to 24; review need check: a code review before discovery (Decision 17); no tests for the unreached lines, which go to the reviewer as a list (row 70); no holiday handling (row 74); the risks and escalations R1 to R17; phase 1's leg departed once and is accepted, not reset (2026-09-26): it sent `git add` and `git commit` in one call, the commit hit `index.lock`, and the leg checked the lock was gone, HEAD unmoved and only its file staged, then ran the commit alone; a reset and re-dispatch under 6.1 item 7 would rebuild the same two blobs, so it buys nothing; this counts as the one allowed departure, so the next goes to the operator, and each later brief carries a one-command-per-call line under its title; a leg leaves a `cline.exe --pathname /hub` server behind (pid 21744 from phase 1), which is not a running leg; the code review runs while the mutation rerun waits for the operator, since it reads the committed range and both lead to the same fix round (6.3); review round 1: findings 1, 2 and 4 fixed, 3 measured first and amended only if the null simulation shows `tc` materially anti-conservative, 5 not taken (`tasks/first-screen-review-fixes-r1.md`); the fix round is one phase, so `opus-planner` at high; R1 planned as one phase: finding 3 needs no P11 amendment (rows 76 to 79), `CODE` widened to eleven entries (note 56), the holdout gate diffs from the discovery's own head and 6.7's manual diff is dropped (note 57), P7 checked at run time (note 58), the discovery half cut at the first holdout session's start (note 59), the CONTRACT amended under D601 for P8, P15 E and the `Dnnn` anti-goal
OPEN: (1) every library status is the operator's (Decision 18, 6.9): F1, F4, A4 and A5 still read **selected**; the ledger entry's and the library pointer's wording is mine (ruling 2026-09-26). Items (2) to (4) below were answered during the build (phases 1 to 5 ran on Cline; its refusal exits at once, R1 LEG REFUSED; each measurement was retaken at its step) and are kept as written: (2) the Cline route has run no leg for this plan and which shell a leg gets is unknown: `cline --version` at 6.0 item 1 proves only that it starts, and phase 1 is its first real test (R7); (3) how Cline behaves on a refused or throttled model call is not measured (6.1 item 8, R10), noted by the operator; the `cline-free` tier's terms were accepted by the operator ("all good", R11); (4) the measurements that expire are taken again at their steps, not carried: the suite baseline in the worktree (6.0 item 4, row 68), the fingerprint (6.6 and 6.8, row 72), and free memory and CPU (6.6 item 4, 6.1 item 1)
```

## CONTRACT

**FROZEN:** 2026-09-26

**AMENDED:** D601 review round 1: P8 gains the discovery cut at the first holdout session's start, P15 E gains the P7 check, and the anti-goal on `Dnnn` rows names D601 as its one exception.

### Deliverables

1. `scripts/first_screen_data.py`: pulls one product's minute bars read-only, recomputes the
   admitted sessions by P4, and stops the run when they differ from the frozen lists of P5.
2. `scripts/first_screen_features.py`: the session grid, the rolling 15 and 60-minute delta,
   return and range, the trailing slot norms, 5 and 15-minute candles with the V1 shape rule, the
   reference levels, the 1h trend label and the mirror of a session.
3. `scripts/first_screen_arms.py`: the four detectors of P7, each run on a session and on its mirror.
4. `scripts/first_screen_scoring.py`: entry, geometry, forward window, race, cost, one trade at a
   time, and the paired controls of P8 to P10.
5. `scripts/first_screen.py`: cells, the bar, the pass rule, the permutation test, runs, the report,
   the CSV, the two refusal guards, and the command line (`--half discovery|holdout`).
6. Five test files, `tests/scripts/test_first_screen_{data,features,arms,scoring,stats}.py`, every
   test small: no database, no subprocess, no sleep, no wall clock.
7. `tasks/first-screen-results.md` holding a `## Discovery` section, and
   `tasks/first-screen-cells-discovery.csv`, both committed before any holdout command runs.
8. When at least one discovery cell passes: a `## Holdout` section appended to the same results
   file, and `tasks/first-screen-cells-holdout.csv`. When none passes, one line in the results file
   recording that the holdout stays unspent.
9. One entry in `docs/market-dynamics-ledger.md`, and one line in `docs/strategy-library.md`
   section 2 pointing at the results file. No status in the library changes; that is the operator's.

### Pre-registration

Every number below is fixed before any trade is scored. A change after the first discovery run is
an AMENDED line with its reason, and a change that follows a result is not allowed at all.

**P1. Products and dates.** GC trading dates 2026-04-01 to 2026-09-24; ES and NQ trading dates
2026-06-01 to 2026-09-24. The end date is **2026-09-24**.

**P2. Pull.** Every contract whose name starts with the product code, `timestamp` from 18:00 New
York time on the day before the product's first date (GC `2026-03-31T22:00:00Z`, ES and NQ
`2026-05-31T22:00:00Z`) to **`2026-09-25T01:00:00Z` exclusive** (PULL_END), and
**`created_at <= 2026-09-25T16:00:00Z`** (DATA_AS_OF). Rows written after DATA_AS_OF are not read.
An upsert rewrites a row's values without moving its `created_at`, so the pull also carries a
fingerprint, measured 2026-09-25 18:46Z with the query of step 6.6: GC 201,456 rows,
`3b4c9c56ea93e9c981e078003d8c61a6`; ES 107,724 rows, `06d6ff193a41648440e6c0c4d59c5fd4`; NQ
106,381 rows, `812728b9ec4110291c6cb97d4f1273c8`.

**P3. Definitions.**
- Trading date of a bar: the New York wall time plus 6 hours, as a date. Session minute `m`: minutes
  since 18:00 New York time on the calendar day before the trading date, 0 to 1379. Slot: `m // 30`,
  0 to 45. Bars are start-labelled (migration 0037).
- A session is one admitted trading date on its front contract: `bars[m]` is that contract's bar
  starting at minute `m`, or missing.
- `delta = bid_volume - ask_volume` (buy-aggressor minus sell-aggressor volume).
- Rolling values for width `W` in {15, 60}, at minute `m >= W - 1`, defined only when `bars[m]` and
  `bars[m - W + 1]` both exist: `D_W(m)` = sum of delta over the present bars of `[m - W + 1, m]`;
  `R_W(m) = close(m) - open(m - W + 1)`; `RNG_W(m)` = highest high minus lowest low over the present
  bars.
- Norms of session `k` (its position in the product's admitted list, `k >= 20`): for each metric
  `|D15|`, `|D60|`, `|R60|` and `RNG60`, and each slot `s`, the defined values at every minute of slot
  `s` in sessions `k - 20` to `k - 1`, and never session `k` itself. The median is the nearest-rank
  50th percentile and p90 the nearest-rank 90th: `sorted[ceil(q * n) - 1]`, computed in integers.
  A norm with fewer than 20 values is undefined, and a test that needs it fails.
- Candles of width 5 or 15 start at a session minute that is a multiple of the width, and exist when
  they hold at least one bar: open of the first present bar, close of the last, extremes, and summed
  volume and delta. A candle starting at `s` closes at `s + width`, which is its trigger end.
- Candle shape: the V1 rule table of `tasks/candlestick-specialist-plan.md:207-218`, in its order,
  with its thresholds (defended wick 0.50, close high 0.67, close low 0.33, small body 0.25, strong
  body 0.60, pushed-back wick 0.33). Flow relative to a side: FLAT when volume <= 0 or
  `|delta| / volume < 0.02`; otherwise WITH when the sign of delta is the side's and AGAINST when
  it is not.
- References as of minute `t0`, a list of levels: the session VWAP over bars with `m < t0`, from
  the typical price `(high + low + close) / 3` weighted by volume; the high and the low of the
  previous admitted session when it is on the same contract; the overnight high and low (bars with
  `m < 930`) when `t0 >= 930`; the initial-balance high and low (`930 <= m < 990`) when `t0 >= 990`.
  930 and 990 are 09:30 and 10:30 New York time, read from `MarketHoursSpec.cash_session`.
- 1h trend at minute `m`: LONG when `R60(m) > 0`, `D60(m) > 0`, `|R60(m)| >=` median `|R60|` and
  `|D60(m)| >=` median `|D60|` of slot `m // 30`; SHORT with both signs negative and the same size
  tests; otherwise none.
- Mirror: every detector is written for one side and run a second time on the session with every
  price negated (high and low swap) and every delta negated. A firing on the mirror has the other
  side, and its stop and target levels are negated back. So each arm is exactly symmetric.

**P4. Admission.** A trading date in P1 is admitted when all three hold, computed from the P2 pull:
the front contract (the contract with the most summed volume on that date) has no run of more than
**15** consecutive grid minutes without a bar, where the grid runs from 18:00 New York time the day
before to 16:59 on the date, less 16:15 to 16:29 for ES and NQ (a run continues across those
skipped minutes); the front contract's volume is at least **0.50** times the median front volume
over every date of the product's window that has bars; and, for ES and NQ, the date is not in
2026-09-14 to 2026-09-18 (the U6 expiry week).

**P5. Frozen admitted lists** (measured 2026-09-25, Working note 20). Each item is `MMDD:` and the
contract suffix. The run stops if P4 recomputed from the pull differs by one date or one contract.

```
GC (115): 0401:M6 0402:M6 0406:M6 0407:M6 0408:M6 0409:M6 0410:M6 0413:M6 0414:M6 0415:M6
0416:M6 0420:M6 0421:M6 0422:M6 0423:M6 0424:M6 0427:M6 0428:M6 0429:M6 0430:M6 0501:M6 0504:M6
0505:M6 0506:M6 0507:M6 0508:M6 0511:M6 0512:M6 0513:M6 0514:M6 0515:M6 0518:M6 0519:M6 0520:M6
0521:M6 0522:M6 0526:M6 0527:Q6 0528:Q6 0529:Q6 0601:Q6 0602:Q6 0603:Q6 0604:Q6 0605:Q6 0608:Q6
0609:Q6 0610:Q6 0611:Q6 0612:Q6 0615:Q6 0616:Q6 0617:Q6 0618:Q6 0622:Q6 0623:Q6 0624:Q6 0625:Q6
0626:Q6 0629:Q6 0630:Q6 0701:Q6 0702:Q6 0706:Q6 0707:Q6 0708:Q6 0709:Q6 0710:Q6 0715:Q6 0716:Q6
0717:Q6 0720:Q6 0721:Q6 0722:Q6 0723:Q6 0724:Q6 0727:Q6 0728:Q6 0803:Z6 0804:Z6 0805:Z6 0806:Z6
0807:Z6 0810:Z6 0811:Z6 0812:Z6 0813:Z6 0814:Z6 0817:Z6 0818:Z6 0819:Z6 0820:Z6 0821:Z6 0824:Z6
0825:Z6 0826:Z6 0827:Z6 0828:Z6 0831:Z6 0901:Z6 0902:Z6 0903:Z6 0904:Z6 0909:Z6 0910:Z6 0911:Z6
0914:Z6 0915:Z6 0916:Z6 0917:Z6 0918:Z6 0921:Z6 0922:Z6 0923:Z6 0924:Z6

ES (61): 0615:U6 0616:U6 0617:U6 0618:U6 0622:U6 0623:U6 0624:U6 0625:U6 0626:U6 0629:U6 0630:U6
0701:U6 0702:U6 0706:U6 0707:U6 0708:U6 0709:U6 0710:U6 0713:U6 0714:U6 0720:U6 0721:U6 0722:U6
0723:U6 0724:U6 0727:U6 0728:U6 0729:U6 0730:U6 0803:U6 0804:U6 0805:U6 0806:U6 0807:U6 0810:U6
0811:U6 0812:U6 0813:U6 0814:U6 0817:U6 0818:U6 0819:U6 0820:U6 0821:U6 0824:U6 0825:U6 0826:U6
0827:U6 0828:U6 0831:U6 0901:U6 0902:U6 0903:U6 0904:U6 0909:U6 0910:U6 0911:U6 0921:Z6 0922:Z6
0923:Z6 0924:Z6

NQ (62): the ES list with 0731:U6 added between 0730:U6 and 0803:U6.
```

**P6. Split.** The first **20** admitted sessions are warm-up: they feed norms and are never scored.
Of the rest, the last `floor(n / 3)` are the holdout and the others are discovery.

| product | admitted | warm-up | discovery | holdout | last warm-up | first discovery | last discovery | **first holdout** |
|---|---|---|---|---|---|---|---|---|
| GC | 115 | 20 | 64 | 31 | 04-30 | 05-01 | 08-10 | **2026-08-11** |
| ES | 61 | 20 | 28 | 13 | 07-14 | 07-20 | 08-27 | **2026-08-28** |
| NQ | 62 | 20 | 28 | 14 | 07-14 | 07-20 | 08-26 | **2026-08-27** |

**P7. Detectors.** `tick`: GC 0.10, ES and NQ 0.25. `T3`: GC 9.0, ES 7.5, NQ 56.25. Each firing
carries a side, a trigger end (session minute), a stop level, a target level or "2 R", and a key.
Written for the first side named; the other side is the mirror (P3).
- **F1, extension, pause, turn** (SHORT after an up extension). `x` is a minute with `x >= 240`
  whose high is strictly above every high in `[x - 120, x)`. The origin `O` is the lowest low in
  `[x - 240, x - 120]`, at its earliest minute `o`, and no low in `(o, x]` is below it. Extension:
  `high(x) - O >= 3.0 * sigma`, where sigma is the population standard deviation of `close(m) -
  close(m - 1)` over the minutes `m` in `(x - 240, x]` with both bars present, times `sqrt(60)`.
  Paid less: with `mid = (o + x) // 2` and `bars[mid]` present, `D1` = delta over `(o, mid]`,
  `D2` over `(mid, x]`, `P1 = close(mid) - O`, `P2 = high(x) - close(mid)`; it needs `D1 > 0`,
  `D2 > 0` and `P2 * D1 < P1 * D2`. Pause, read at `x + 60`: `RNG60 <` its slot's median, and
  either `|D60| <=` its slot's median or `D60 * R60 <= 0`. Trigger: the first 15-minute candle
  starting in `[x + 61, x + 105]` whose shape is `SELLERS_IN_CONTROL` with flow WITH the short.
  Cancelled when any bar in `(x, s + 15)` has a high above `high(x)`. Stop level `high(x) + tick`;
  target `O`; key `x`.
- **F4, post-flow give-back** (SHORT after an up flow episode). An episode starts at `b` when
  `D15(b) >` its slot's p90 `|D15|` and `R15(b) > 0`. It ends at the first later minute `e` where
  `D15` is defined and either `D15(e) <= 0` or `D15(e) <` its slot's median `|D15|`; no end in the
  session, no firing. `X` = highest high over `[b, e - 1]`; `origin = open(b - 14)`; `M = X -
  origin`. Trigger: the first 5-minute candle starting at `s` in `[e + 15, e + 55]` whose high is
  below the high of the 5-minute candle starting at `s - 5`, both candles existing. Cancelled when
  a new episode starts in `[e, s + 5)`. Stop level: highest high over `[b, s + 5)` plus a tick;
  target `X - M / 3`; key `b`. Scanning resumes at `e`.
- **A4, the paid-against candle** (LONG on a buyer candle). A 15-minute candle at `s` whose shape is
  `BUYERS_IN_CONTROL` or `BUYERS_DEFENDED_LOW` and whose flow is AGAINST the long, with a reference
  `L` as of `t0 = s` such that `L < close` and `|low - L| <= 0.25 * T3`. Stop level `low - tick`;
  target 2 R; key `s`.
- **A5, absorbed counter-dip in a 1h trend** (LONG in an up trend). A 5-minute candle at `s` (the
  re-initiation) with delta above zero and close above open, whose preceding 5-minute candle has
  delta below zero. `p` is the minute of the highest high in `[s - 60, s)`, the earliest on a tie,
  with `5 <= s - p <= 30`. The 1h trend at `p` is LONG. The pullback delta, over the bars of
  `(p, s)`, is below zero and its size is at least the median `|D15|` of slot `s // 30`. `PL` is the
  lowest low over `(p, s + 5)`, and a reference `L` as of `t0 = p + 1` has `L <` the candle's close
  and `|PL - L| <= 0.25 * T3`. One firing per `p`. Stop level `PL - tick`; target 2 R; key `p`.

**P8. Geometry and scoring.** Entry: the first bar of the session's contract whose session minute
is in `[trigger_end, trigger_end + 5]`, at its open; none, dropped as `no entry bar`. `risk =
sign * (entry - stop_level)`, sign +1 for LONG; `risk <= 0` is dropped as `stop through`. Stop
distance `d = max(risk, 2/3 * T3)`. Target distance: `2 * d` for 2 R; for a level,
`sign * (level - entry)`, and a value `<= 0` is dropped as `target reached`. Window: the bars of the
entry's contract stamped in `[entry, entry + 240 minutes)`, the entry bar included, cut before the first run of more than
15 open minutes (`MarketHoursSpec.is_open`) without a bar, the run to the window's end included; a
cut window, or one ending after PULL_END, is incomplete. Race: `score_constructed` with one target.
`HIT_BEFORE_STOP` scores `target distance / d`; `STOP_FIRST` and `AMBIGUOUS` score -1; `NEITHER`
scores `sign * (last close - entry) / d`; `UNSCORABLE` is dropped as `unscorable`. Net R = gross R
minus `2 * tick / d`. Exit time: the target touch, the stop touch, or the last bar's stamp. A
discovery run reads no bar stamped at or after the first holdout session's start (18:00 New York
time on the day before its trading date): those bars are removed before any session, norm or
window is built, so a window reaching that point is cut there by the rule above and is incomplete.

**P9. Controls.** For a trade entered at slot `s` in a session of one half: the pool is every bar
in slot `s` of every other session of the same half and product, sorted by date and minute; for A5
only bars whose 1h trend at the previous minute is the trade's side. Draw **20** without
replacement with `random.Random(f"{arm}|{product}|{entry_at.isoformat()}")`. Each draw enters at
its bar's open with the trade's side, stop distance and target distance in points, and is scored by
P8. The control R is the mean net R of the scorable draws; a trade with none is dropped as
`no control`.

**P10. One trade at a time.** Per arm and product, firings in order of entry time; a trade is taken
only when its entry time is after the exit time of the previous taken trade of that arm and product,
either side. A dropped firing blocks nothing. Controls are drawn after this filter.

**P11. Cells and the pass rule.** Per arm and product, 10 cells: `ALL`; four clock buckets by the
entry minute (`overnight` below 930, `cash_open` 930 to 989, `midday` 990 to 1259, `close` from
1260); and the five weekdays of the trading date. `N = 4 arms x 3 products x 10 cells + 12
permutation tests = 132`. Per cell: `n`, sessions `G`, win rate, mean gross, net and control R;
`t0` = mean net over its session-clustered SE; `tc` = mean of `net - control` over its clustered SE;
each SE carries the factor `sqrt(G / (G - 1))`. Eligible: `n >= 30` and `G >= 5`. Bar:
`scipy.stats.t.isf(0.05 / 132, G - 1)`. **Pass: eligible, mean net > 0, mean net > mean control,
`t0 >= bar` and `tc >= bar`.** Chance expectation: (eligible cells + permutation tests run) times
`0.05 / 132`.

**P12. Timing across slots.** Per arm and product, on the discovery trades of the `ALL` cell and
only when that cell is eligible: `S = sum over slots of n_s * (mean_s - mean)^2` of net R by entry
slot; **19,999** permutations of net R within each session date, from
`numpy.random.default_rng(20260925)` created fresh for each test; `p = (1 + count(S_perm >= S - 1e-12)) / 20,000`.
Pass: `p <= 0.05 / 132`. After a pass, every slot with **at least 30** trades is listed with `n`,
`G`, mean net R and `t0` as a candidate for the next discovery round; a slot under 30 trades is
reported with its count only, as not tested. No slot passes in this screen.

**P13. Runs.** Per arm and product, the discovery sessions with trades in date order, each a win
when its mean net R is above zero: the number of runs, the longest winning and losing runs, and the
Wald-Wolfowitz z. Reported, never a verdict.

**P14. Holdout.** Runs once, after the discovery results file and CSV are committed, on the holdout
sessions only, and scores only the cells that passed discovery: with `m` passed cells, the bar is
`t.isf(0.05 / m, G - 1)` and the pass rule is P11's. No permutation test and no new cell in the
holdout. With `m = 0` the holdout is not run and stays unspent.

**P15. Answers written before the run.**
- **A. A cell passes discovery and holdout:** it is recorded as confirmed for that arm, product
  and cell, with its numbers, in the ledger. Integration is a later plan and the operator's call.
- **B. A cell passes discovery and fails the holdout:** recorded as not confirmed. The arm is not
  screened again on these sessions.
- **C. No cell passes discovery:** the holdout stays unspent and is available to a later round;
  the mean net R and `t0` of each arm's `ALL` cell, per product, are recorded as the finding.
- **D. A permutation test passes:** the listed slots are candidates for the next discovery round,
  never a finding of this one.
- **E. A guard stops the run** (the admitted lists differ, a fingerprint differs from P2, P7's tick
  or T3 differ from the live values, or the holdout refuses with `code changed`): nothing is scored, and the plan is amended through review
  before anything reruns. The other refusals are the guards doing their job, and the session
  follows what they say.
- **F. A cell with `t0 <= -bar`:** recorded only. The reverse trade was not pre-registered, so it is
  a candidate for a later round and not a finding.

### Checks that decide done

1. `PYTHONPATH=src python -m pytest tests/scripts/test_first_screen_data.py tests/scripts/test_first_screen_features.py tests/scripts/test_first_screen_arms.py tests/scripts/test_first_screen_scoring.py tests/scripts/test_first_screen_stats.py -q`
   passes with the counts named in Steps, and each file's red commit precedes its module's commit
   in `git log`.
2. `PYTHONPATH=src python -m pytest tests -q` passes, with the new tests added to the baseline, and
   `python -m ruff check --no-cache src scripts tests` is clean.
3. Every mutant of the Steps' mutation table is killed by the test it names, and the tree is clean
   after the reverts.
4. The code review of the five scripts and five test files ends with no open blocker.
5. `tasks/first-screen-results.md` and `tasks/first-screen-cells-discovery.csv` are committed, and
   no holdout output exists in any commit before that one.
6. The holdout has run once on the passed cells, or the results file says it stays unspent.
7. The ledger entry and the library pointer are committed.

### Anti-goals

- No change under `src/`, `config/`, `skills/`, `alembic/`, `frontend/`, `services/`, `deploy/`,
  or any compose file; no `.env` read or write.
- No database write: every statement is a `COPY (SELECT ...)`.
- No threshold, window, cell or rule chosen, moved or added after a number exists; no second
  discovery pass on these sessions; no re-slicing of the holdout.
- No reading of svi, specialist findings, signals or any LLM output: bars only.
- No new package, and no change to round two's scripts or to the census.
- No `Dnnn` row: the screen changes no system behaviour. D601 is the one exception, and carries
  only this block's amendment.
- No status change in `docs/strategy-library.md`.

## Premises

Rows 1 to 46 were checked by the first planner leg and rows 47 to 75 by the second, each on the
date in its last column; where the second leg's runs contradicted an earlier row, the row is
annotated and a Working note says what replaced it (row 42, note 42). Rows 30 to 37 are reasons
for NOT doing a piece of work, and so are rows 70, 74, and 79. Rows 76 to 86 were checked by the
review round 1 planner run.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 1 | `minute_bars` is start-labelled: ES and NQ hold 0 bars from 17:00 to 17:59 New York time, with bars at 16:59 and 18:00 | measured | psql per-minute counts; `alembic_version` = 0047, after 0037 (Working note 13) | 2026-09-25 |
| 2 | `timestamp` and `created_at` are `timestamp with time zone`, prices `numeric`, volumes `bigint`, and the database `TimeZone` is `UTC` | measured | psql `information_schema.columns` and `show timezone` (note 31) | 2026-09-25 |
| 3 | `bid_volume - ask_volume` is buy-aggressor minus sell-aggressor volume in every product, month and writer | measured | corr with `close - open` from 0.12 to 0.66, never negative (note 15) | 2026-09-25 |
| 4 | ES and NQ trading dates 06-01 to 06-12 carry only the thin U6 tape; ESM6 and NQM6 were never stored | measured | per-date volume by contract (note 10) | 2026-09-25 |
| 5 | GC has no stored front contract for trading dates 07-29 to 07-31 | measured | per-date volume by contract (note 11) | 2026-09-25 |
| 6 | P4 admits GC 115, ES 61, NQ 62 dates, exactly the P5 lists | measured | psql admission query, output in Working note 20 | 2026-09-25 |
| 7 | The P6 split: discovery GC 64, ES 28, NQ 28; holdout GC 31, ES 13, NQ 14; first holdout dates 08-11, 08-28, 08-27 | measured | the same query (note 20) | 2026-09-25 |
| 8 | Median front volume: ES 1,196,658 over 83 dates, GC 118,303 over 126, NQ 487,171 over 83 | measured | psql `percentile_cont(0.5)` (note 16) | 2026-09-25 |
| 9 | The pull holds no null price, no null bid or ask volume, no bar with volume <= 0, no bar with an inconsistent high or low | measured | psql counts over the full pull (note 21) | 2026-09-25 |
| 10 | No row in the pull window was written after DATA_AS_OF | measured | psql count of `created_at > '2026-09-25 16:00+00'` = 0 at 17:18Z (note 30); true only at that time | 2026-09-25 |
| 11 | The GC pull through P2 is 201,456 rows of three contracts, 15.4 million characters, fetched in 2.9 s | measured | inline python run of the P2 `COPY` (no file written) | 2026-09-25 |
| 12 | Parsed into slotted frozen dataclasses, the GC pull holds 68.7 MB, 93.8 MB at peak | measured | the same run, `tracemalloc` | 2026-09-25 |
| 13 | The host had 2,041 MB of free physical memory of 16,075 | measured | note 18; expires, so the session checks again before the run | 2026-09-25 |
| 14 | `score_constructed` returns `target_hit_at` and `stop_hit_at` beside the verdicts | mechanism | `src/booksmart/research/signal_outcomes.py:51-58`, `:196-206` | 2026-09-25 |
| 15 | `_race_target` scores a touch on an incomplete window and returns `UNSCORABLE` only when nothing was touched | mechanism | `signal_outcomes.py:113-133` | 2026-09-25 |
| 16 | `score_constructed` reads only `.at`, `.high` and `.low` of a bar | mechanism | `signal_outcomes.py:88-95`, `:98-110`, `:158-159`, `:191` | 2026-09-25 |
| 17 | `cell_stats` builds `z0` and `zc` from a session-clustered SE with no `G / (G - 1)` factor | mechanism | `scripts/score_state_expectancy.py:261-292` | 2026-09-25 |
| 18 | `sqrt(G / (G - 1))` is 1.118 at 5 sessions, 1.041 at 13, 1.018 at 28, 1.008 at 64 | measured | python | 2026-09-25 |
| 19 | `t.isf(0.05 / 132, df)` is 3.796 at 27, 3.540 at 63, 4.476 at 12, 4.371 at 13, 9.256 at 4 | measured | python, scipy 1.17.0 | 2026-09-25 |
| 20 | T3 is GC 9.0, ES 7.5, NQ 56.25 points; the tick is GC 0.1, ES and NQ 0.25 | measured | python `t3_distance(p)` and `LOCKED_PRODUCT_PARAMS[p]["tick"]` | 2026-09-25 |
| 21 | GC, ES and NQ trade 18:00 to 17:00 New York time with a 17:00 to 18:00 break; ES and NQ add a 16:15 to 16:30 halt; the cash session is 09:30 to 16:00 for all three | mechanism | `src/booksmart/products/gc.py:55-63`, `es.py:72-80`, `nq.py:70-78` | 2026-09-25 |
| 22 | `is_open` is closed on a holiday's whole New York date, Saturday, Friday from 17:00, Sunday before 18:00, the daily break and each extra break | mechanism | `src/booksmart/products/base.py:52-78` | 2026-09-25 |
| 23 | The candle vocabulary is not built in `src/` | measured | Grep `classify_candle\|BUYERS_DEFENDED_LOW` over `src/`: 0 matches; control Grep `def score_constructed` over `src/`: 1 | 2026-09-25 |
| 24 | The V1 rules, their order and their thresholds | mechanism | `tasks/candlestick-specialist-plan.md:207-218` and `:855-881` | 2026-09-25 |
| 25 | V2's `flow_state` compares delta with the candle's open-to-close direction, so a red hammer with buying delta reads `FLOW_AGAINST` there | mechanism | `candlestick-specialist-plan.md:884-892`; A4 text `tasks/combination-ideas-2026-09-24.md:353-358` | 2026-09-25 |
| 26 | A test under `tests/scripts/` can import `scripts.<module>` | mechanism | `pyproject.toml:60` (`pythonpath = ["."]`); `tests/test_state_expectancy.py:7-8` | 2026-09-25 |
| 27 | No `first_screen` file exists yet | measured | Glob `**/*first_screen*`: none; control Glob `scripts/score_state_expectancy.py`: 1 | 2026-09-25 |
| 28 | `replay_ledger.PSQL` is the compose `exec` argument list, and its `query` builds a list of dicts | mechanism | `scripts/replay_ledger.py:40-43`, `:66-83` | 2026-09-25 |
| 29 | `table(rows: list[list[str]], headers: list[str]) -> str` renders a markdown table | mechanism | `scripts/score_episode_outcomes.py:268` | 2026-09-25 |
| 30 | Not reusing the census's slot test: it weights slots equally, floors slots at 10 rows and runs 10,000 permutations, and importing it loads the stop-run detector | mechanism | `scripts/failed_auction_census.py:28-47`, `:61-63`, `:607-643` (note 28) | 2026-09-25 |
| 31 | Not chunking the pull: the largest product parses to 93.8 MB at peak against 2,041 MB free | measured | rows 12 and 13; the session repeats the free-memory check | 2026-09-25 |
| 32 | Not drawing more than 20 controls: with draws independent of the trade, 20 draws raise the paired difference's SE by at most `sqrt(1 + 1/20)` = 1.0247 over an unlimited control. **Review round 1** (finding 3) questioned the independence, since controls share one pool; rows 76 to 79 measure the pass rate with the shared pool modelled, and the 20 draws stand | measured | python; the independence is an assumption the pool's other-session rule supports | 2026-09-25 |
| 33 | Not running fewer permutations: at 19,999 a pass at `0.05 / 132` allows up to 6 exceedances (10,000 allows 2), and 19,999 permutations of 1,000 trades take 2.6 s (3,000 trades: 8.6 s) | measured | python timing of the P12 loop with numpy 2.2.5 | 2026-09-25 |
| 34 | Not writing a race function: row 14's stamps give the exit time P10 needs | mechanism | row 14 | 2026-09-25 |
| 35 | Not using `_open_minutes_covered` for window completeness: it fails a window on one missing open minute | mechanism | `src/booksmart/research/episode_outcomes.py:188-207` | 2026-09-25 |
| 36 | Not changing `src/`: every function the screen needs from `src/` exists with the needed signature | mechanism | rows 14, 16, 20, 21, 22; `products/registry.py:22-30` | 2026-09-25 |
| 37 | Not excluding the ES and NQ halt bars: history-era dates carry bars in 16:16 to 16:29 and live dates from 08-13 do not; those 14 minutes sit in slot 44 (16:00 to 16:29) and reach only values read in slots 44 and 45 | measured | per-minute counts (note 14) | 2026-09-25 |
| 38 | HEAD is `27acda26`, and since `0eba24bb` only `docs/work-inventory.md` changed | measured | `git rev-parse HEAD`; `git diff --stat 0eba24bb 27acda26` | 2026-09-25 |
| 39 | Baselines: `tests/test_state_expectancy.py` 56 passed, `tests/test_signal_outcomes.py` 7 passed; the suite collects 8,409 of 8,435 tests | measured | pytest (note 25) | 2026-09-25 |
| 40 | Ruff 0.15.10 reports I001 on `from scripts.first_screen_data import X` placed after a `booksmart` import while that module does not exist, and passes the same block with `scripts.score_state_expectancy`, which does | measured | two stdin runs of `ruff check --stdin-filename tests/scripts/test_first_screen_data.py -` (note 35) | 2026-09-25 |
| 41 | The pre-commit hook runs ruff on the staged Python files | mechanism | `scripts/hooks/pre-commit:75` | 2026-09-25 |
| 42 | Every code block of Phase 1 passes ruff, the comment budget and the hygiene gate, and its tests run 14 passed in 1.3 s (4.3 s wall); without the module, the test file ends `1 error` on `ModuleNotFoundError`. **Superseded in part** (second leg, Working note 42): the Phase 1 test file now holds 15 tests, and the replay ran `15 passed` (row 52) | measured | the scratch validator (note 36) | 2026-09-25 |
| 43 | Phases 2 and 3 pass the same gates: 30 passed and 18 passed; each of 20 scratch mutants of the features and detectors is killed by the test named for it | measured | the scratch validator and mutation runner (note 37) | 2026-09-25 |
| 44 | With the host CPU at 100%, `tests/scripts/test_failed_auction_census.py` took 17.3 s of wall time for 3.1 s of tests (5 s wall when the host was idle earlier the same day) | measured | `Measure-Command` around the pytest run; `Win32_Processor.LoadPercentage` = 100 | 2026-09-25 |
| 45 | Phase 4 passes the same gates: 24 passed in 1.95 s (4.8 s wall, host CPU 33%); without the module the file ends `1 error in`; each of 17 scratch mutants of the scoring is killed by the test named for it | measured | the scratch validator and mutation runner (note 39) | 2026-09-25 |
| 46 | Importing `scripts.score_state_expectancy` takes 2.7 s, most of it scipy, and its `COST_TICKS`, `MIN_ROWS` and `MIN_SESSIONS` are 2, 30 and 5 | measured | `python -c` with `time.perf_counter` around the import, `PYTHONPATH=src;.` | 2026-09-25 |

Rows 47 onward were checked by the second planner leg, from 20:35Z, at HEAD `67081e5a`. "The replay" is
the session scratchpad's `fsv/simulate.py`: it builds a scratch git repo from `git archive HEAD`
with the plan as a tracked CRLF file, sets `core.hooksPath` to the real `scripts/hooks`, and runs
every command line of steps 1.1 to 5.2 as written. It ran from 20:40:20Z; its output is
`fsv/sim_run4.out.txt`.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 47 | In the replay, each step's pytest command took 2.8 to 14.1 s of wall time, with the host CPU reading 33% to 97% at each step's start; the longest was step 5.2 (37 tests, 8.8 to 9.4 s of tests, 12.3 to 14.1 s of wall) | measured | `time.perf_counter` around each subprocess, `fsv/sim_run4.out.txt:9-257` | 2026-09-25 |
| 48 | In the replay, every other command of the steps took 0.1 to 2.8 s: the extractor 0.1 to 0.4 s, ruff 0.1 to 0.5 s, `git add` 0.1 to 0.3 s, and `git commit` through both hooks 1.2 to 2.8 s | measured | the same output | 2026-09-25 |
| 49 | From a checkout's root with no `PYTHONPATH`, `import booksmart` loads `C:\Users\Tatenda Bwerinofa\Projects\booksmart\src\booksmart\__init__.py`, the sibling repo; with `src` first on the path it loads the checkout's own `src` | measured | `fsv/redcheck.py`: `python -c "import booksmart; print(booksmart.__file__)"` in a clone of the replay, then the same with `sys.path[:0] = ['src', '.']` | 2026-09-25 |
| 50 | A probe test asserting that `booksmart` loads from the checkout's `src` passes under `python -m pytest -o "pythonpath=src ." <file>` in cmd, PowerShell and bash (1 passed each), and fails without the `-o` (1 failed) | measured | `fsv/simulate.py where`, `fsv/sim_run4.out.txt:2-5` | 2026-09-25 |
| 51 | The helpers extract as 6.0 item 3 names: the extractor's blob is `447dffa417cd1978466f1749ec4be7c6c64202ad`, and it writes `first_screen_brief.py` (1504 bytes, `99e8ce6a…`), `first_screen_mutate.py` (3052, `abac564e…`) and `first_screen_mutants.json` (26852, `238ec061…`). **Superseded for R1**: the mutants file is now 35323 bytes, `575355fc…` (row 80); the other three are unchanged | measured | `git hash-object --no-filters first_screen_extract.py` and the three extractor runs, in the replay's repo after step 5.2 | 2026-09-25 |
| 52 | In the replay, each step printed what it names: the ten extractor lines with their ids; `1 error in` for each red run and 15, 30, 18, 24 and 37 passed for the green ones; for each commit `[first-screen <id>] <message>`, ` 1 file changed, <n> insertions(+)` with the step's `<n>`, and ` create mode 100644 <file>`; each committed blob equals the extractor's id; the five test files together gave `124 passed in 12.74s` (17.6 s wall). **Superseded for R1**: rows 80 to 82 and 86 give the four test files' and the module's new ids and counts | measured | `fsv/sim_run4.out.txt:6-295`, including `git rev-parse <commit>:<file>` for each of the ten commits | 2026-09-25 |
| 53 | With the host CPU at 97% at the step's start, step 4.1's pytest command took 4.1 to 7.9 s of wall time | measured | `fsv/sim_run4.out.txt:165-179` | 2026-09-25 |
| 54 | Step 6.2's command, run in the replay's tree after step 5.2 with the helpers extracted from this plan, printed 89 `KILLED` lines and `killed 89 of 89; worktree clean`, exited 0, and took 672.8 s of wall time (20:47:14.91Z to 20:58:27.72Z, host CPU 40% at the start and 48% at 20:55:44Z). **Superseded for R1**: the table holds 117 mutants; the 28 added and the 17 R1 touched were run (row 84), the full 117 were not | measured | `fsv/mutate_run4.out.txt` (90 lines, no line other than `KILLED` and the summary), `fsv/mutate_run4.time.txt` | 2026-09-25 |
| 55 | In a clone of the replay's tree with no results file, `python scripts/first_screen.py --half holdout` prints `refused: discovery uncommitted (P14)` and exits 1 | measured | `fsv/guards.py`, case A, run 20:59:07Z with Docker off `PATH` | 2026-09-25 |
| 56 | The same command line refuses, exit 1 each time: discovery on an uncommitted change to a screen script, `refused: code uncommitted (P14)`; discovery with the cells file on disk, `refused: discovery spent (P14)`; holdout with the cells file uncommitted, `refused: discovery uncommitted (P14)`; holdout after a commit touching a screen script, `refused: code changed (P14)`; holdout when no discovery cell passed, `refused: nothing passed (P14)`; holdout with the holdout cells file on disk, `refused: holdout spent (P14)`. With discovery committed and one passed cell, the gate lets holdout through (it then failed at the pull, Docker being off `PATH`) | measured | `fsv/guards.py`, cases B to G | 2026-09-25 |
| 57 | On the real pull, the screen's own functions (`pull_sql`, `parse_bars`, `admitted_sessions`, `check_admitted`, `score_sessions` on the discovery half) took 5.0, 2.1 and 2.2 s to pull and admit GC, ES and NQ, 24.9, 13.2 and 10.1 s to score their discovery sessions, 57.5 s in all, with a peak working set of 264 MB; `check_admitted` passed for all three, so P4 recomputed in Python equals P5 | measured | `fsv/blind2.py` on the replay's code (clone `fsv/redcheck`, commit `6ed7b97`), 21:05:03Z to 21:06:03Z, host 2,058 MB free and CPU 28% at the start; `fsv/blind2.out.txt:1-7`. It prints no count, no R and no cell, and never scores the holdout (Working note 45) | 2026-09-25 |
| 58 | Driven end to end on synthetic bars (database calls, admission and the pass rule replaced, everything else real), `main` writes the results file and a discovery cells file of 121 lines (a header and 120 cells: four arms, three products, ten cells), names a family of 132; after the discovery commit the holdout exits 0 and appends its section, and after step 6.8's path-scoped commit a second holdout prints `refused: holdout spent (P14)` and a second discovery `refused: discovery spent (P14)` | measured | `fsv/e2e.py e2e4` (20:59:55Z to 21:00:09Z) on a fresh clone of the replay's tree, then step 6.8's `git add` and `git commit --only` lines and both refusals in that clone | 2026-09-25 |
| 59 | `docs/market-dynamics-ledger.md` and `docs/strategy-library.md` are tracked despite `docs/*` (`.gitignore:93`), through `.gitignore:162` and `.gitignore:563` | measured | `git check-ignore -v --no-index --non-matching` on both paths prints `.gitignore:162:!docs/market-dynamics-ledger.md` and `.gitignore:563:!docs/strategy-library.md`; the lines Read | 2026-09-25 |
| 60 | `docs/first-screen-plan-review.md` and `docs/first-screen-code-review.md` are tracked through `.gitignore:225` (`!docs/*-review.md`); `tasks/first-screen-results.md`, both cells files, the five scripts and the five test files match no ignore rule | measured | the same command: `.gitignore:225:!docs/*-review.md` for the review path, `::` for the others | 2026-09-25 |
| 61 | `core.hooksPath` is `scripts/hooks`, set in this repo's `.git/config`, and a worktree of this repo reads the same value | measured | `git config --show-origin core.hooksPath` prints `file:.git/config scripts/hooks`; in the existing worktree `booksmart-candles`, `git config --show-origin --get core.hooksPath` prints `file:C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/.git/config scripts/hooks` | 2026-09-25 |
| 62 | `core.autocrlf` is `true` on this host; the system git config and the global one each set it | measured | `git config --show-origin --get-all core.autocrlf`: `C:/Program Files/Git/etc/gitconfig true` and `C:/Users/Tatenda Bwerinofa/.gitconfig true`; the replay's `git add` printed the LF-to-CRLF warning (`fsv/sim_run4.out.txt:28`) | 2026-09-25 |
| 63 | The five test files together leave these lines of the five modules unreached (line numbers of the files as the blocks extract them): `first_screen.py` 181 (a dropped firing counted), 465-466 (the slot table printed for a passed permutation test) and 493-548 (`git_lines`, `holdout_gate`, `main`); `first_screen_data.py` 135-146 (`run_psql`); `first_screen_arms.py` 103, 112, 123, 138, 178 and 223 (early exits of `_sigma`, `_paid_less`, `_paused`, `_f1_trigger`, `_f4_trigger` and `_a5`); `first_screen_features.py` 227 (`_extremes` of an empty grid); `first_screen_scoring.py` 179 and 184 (`score_firing` returning a geometry drop reason or `unscorable`). **After R1**, `holdout_gate` is reached by the stats tests through a fake `git_lines` (Working note 62); `git_lines` and `main` stay unreached, and line numbers of `first_screen.py` shift with R1's edits; coverage was not rerun | measured | pytest-cov 7.0.0 over the five test files in `fsv/redcheck` at `6ed7b97`: `124 passed in 30.44s`, `fsv/cov.out.txt:37-41` | 2026-09-25 |
| 64 | Git refuses `git merge --no-ff` while the index holds a staged change, even in a file the merged branch never touches: exit 2, `error: Your local changes to the following files would be overwritten by merge`, HEAD unchanged and the change still staged; once that change is committed the same merge goes through | measured | `fsv/probes2.py`, scratch repo `mergeprobe2`, `fsv/probes2.out.txt:1-9` | 2026-09-25 |
| 65 | With `core.hooksPath` pointing at this repo's hooks: a worktree reads the plan from its own branch until `merge main` brings the revised plan in; both of step 6.3's and 6.5's merge messages pass the commit-msg hook; the hook does run on a merge (a subject ending in a period is refused, exit 1, HEAD unchanged, and git leaves the merge in progress with `Not committing merge`); `git worktree remove` refuses while an untracked helper sits in the worktree and succeeds once it is gone, and `git branch -d` then deletes the merged branch. The `scripts/__pycache__/` the hooks write counts as untracked unless `.gitignore` covers it: a first run of the probe built without the repo's `.gitignore` had its remove refused after the helper was gone, with `git status --porcelain --ignored` listing only `?? scripts/__pycache__/`, which this repo's `.gitignore:2` (`__pycache__/`) covers | measured | `fsv/probes2.py` (scratch repo `fixprobe2` built from `git archive HEAD scripts .gitignore`), `fsv/probes2.out.txt:10-38`; `fsv/mergehook.py`, `fsv/mergehook.out.txt:1-14`; the first run at 21:01:26Z and its status line, and `git check-ignore -v --no-index` on `tests/scripts/__pycache__/x.pyc` printing `.gitignore:2:__pycache__/` | 2026-09-25 |
| 66 | At each of the five red commits of the replay, the step's test file ends `1 error in` on `ModuleNotFoundError: No module named 'scripts.<that phase's module>'`, and on nothing else | measured | `fsv/redcheck.py`, `fsv/redcheck.out.txt:4-18` | 2026-09-25 |
| 67 | In the replay each pytest and ruff line printed the same output in cmd, PowerShell and bash apart from the timings; a pytest run ending `1 error in` exited 2 in cmd and bash and 1 in PowerShell; the extractor, `git add` and `git commit` lines ran in cmd for phases 1 and 4, PowerShell for 2 and 5, and bash for 3 | measured | `fsv/sim_run4.out.txt:6-266` | 2026-09-25 |
| 68 | At `67081e5a`, in a `git archive` extraction with `PYTHONPATH=src`, `python -m pytest tests -q -p no:cacheprovider` ended `8408 passed, 1 skipped, 26 deselected, 242 warnings in 274.28s (0:04:34)`, exit 0, no `FAILED` or `ERROR` line, in 283.8 s of wall time (host CPU 34% and 2,446 MB free at the start) | measured | `fsv/suite.out.txt` (146 lines), `fsv/suite.time.txt`: 21:14:47.74Z to 21:19:31.55Z | 2026-09-25 |
| 69 | Row 57's discovery pass, run again under coverage, reaches row 63's `first_screen.py` 181, `first_screen_arms.py` 112, 123, 138 and 178, and `first_screen_scoring.py` 179 on the real pull and exits 0; it leaves `first_screen_arms.py` 103 and 223, `first_screen_features.py` 227 and `first_screen_scoring.py` 184 unreached, and by construction calls neither `run_psql` nor `main` | measured | `python -m coverage run` of `fsv/blind2.py`, 21:09:06Z to 21:13:15Z (P4 matched P5 again for all three), `fsv/blindcov.out.txt:8-16` | 2026-09-25 |
| 70 | Not adding tests for row 63's lines in this revision: each is a `return None`, `return False`, `continue` or `return []` that makes a detector yield nothing at that minute (arms 103, 112, 123, 138, 178 and 223; features 227), a drop reason that `first_screen.py:180-181` counts into the results table's `dropped` column (scoring 179 and 184), or rendering (465-466); none computes a scored trade's entry, stop, target, or outcome. Arms 138 and 178 are the ordinary "no trigger in the window" exits, not a missing-data case. Review round 1 added tests elsewhere (fix brief decisions 1 to 4) and none for these lines; the reason stands. R1 leaves the arms, features and scoring modules unchanged; the cited `first_screen.py` lines shift with R1's edits to that file | mechanism | the extracted files: `scripts/first_screen_arms.py:96-104`, `:107-117`, `:120-129`, `:132-138`, `:172-178`, `:212-223`; `scripts/first_screen_features.py:224-228`; `scripts/first_screen_scoring.py:169-184`; `scripts/first_screen.py:174-185`, `:460-466` | 2026-09-25 |
| 71 | In a `git archive 67081e5a` extraction, `tests/scripts/test_failed_auction_census.py` ran `66 passed in 1.82s` in 5.0 s of wall time (host CPU 67%) and `tests/test_state_expectancy.py` `56 passed in 2.35s` in 4.7 s (CPU 49%) | measured | `python -m pytest -o "pythonpath=src ." <file> -q -p no:cacheprovider` in `fsv/suite`, between 21:13:15Z and 21:14:47Z | 2026-09-25 |
| 72 | At 21:17:08Z step 6.6's fingerprint query returned exactly P2's three rows: ES 107,724 `06d6ff193a41648440e6c0c4d59c5fd4`, GC 201,456 `3b4c9c56ea93e9c981e078003d8c61a6`, NQ 106,381 `812728b9ec4110291c6cb97d4f1273c8`. True only at that time | measured | the query as step 6.6 writes it, through the read-only compose `exec` from the repo root | 2026-09-25 |
| 73 | The stored tape holds bars on the New York dates `is_open` closes whole or leaves open wrongly: 2026-07-03 (in the holiday table) 779 to 780 bars per product from 00:00 to 12:59; 2026-06-19 (Juneteenth, not in the table) 780 per product from 00:00 to 12:59; 2026-05-25 GC 2,321 bars over its contracts from 00:00 to 23:59, ES 231 and NQ 193; 2026-09-07 149 to 150 per product from 00:00 to 02:29; 2026-04-03 ES 49 and NQ 6 | measured | psql count, first and last New York time per product on those five dates, `created_at <= DATA_AS_OF`, 21:18Z | 2026-09-25 |
| 74 | Not adding holiday handling to the screen: `_hole` is its only reader of `is_open`; no holiday of `CME_HOLIDAYS_2026` inside P1 (04-03, 05-25, 07-03, 09-07) is an admitted trading date; the only admitted session with minutes on a holiday's New York date is GC 05-26, whose minutes 0 to 359 fall on 05-25, and P4 admitted it, so no run of more than 15 missing minutes lies there for `_hole` to miss; a forward window of 240 minutes from an admitted session ends by 20:59 on that session's own New York date | mechanism | the extracted `scripts/first_screen_scoring.py:25`, `:117-135` (Grep for `is_open` over the five modules: that line only); `src/booksmart/products/cme_holidays.py:12-22`; P5 (Grep for `0403:`, `0525:`, `0703:` and `0907:` in this plan: 0 matches; `0526:M6` in GC's list; no `0908:`) | 2026-09-25 |
| 75 | This plan, as finished by the second leg and copied with CRLF line endings, extracts all ten product files and all four helpers byte for byte equal to the replay's copies (so with the ids of rows 51 and 52), and `first_screen_brief.py N` then prints 110 lines for phases 1 to 4 and 112 for phase 5, each with 8 command blocks, no `python` fence and no `File:` line | measured | `fsv/ids3.py` at 21:24Z, comparing against `fsv/sim`: 14 lines ending `equals sim`, then `first-screen-brief-phaseN.md 110 lines, 8 command blocks` for N 1 to 4 and `112 lines` for 5. **Superseded for R1** by rows 80 and 85 | 2026-09-25 |

Rows 76 onward were checked by the review round 1 planner run on 2026-09-26. "The R1 replay" is
the session scratchpad's `fsv/r1/tree`: a clone of the worktree's branch `first-screen` at
`15412d95`, `core.hooksPath` set to `scripts/hooks`, with a stand-in commit of this plan's blocks
(`74be41a2`), then every command line of steps R1.1 to R1.5 as written, in PowerShell. Where a
row below supersedes an earlier one, the earlier row carries a note saying so.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 76 | Under P11's null, over a grid of 120 configurations (sessions G, trades per session, session effect, pool fraction, variance), 2,399,983 eligible draws, `tc` passed the bar at 0.60 times the nominal rate pooled over the 96 configurations with a session effect and 1.14 times over the 24 without | measured | `fsv/r1/simulate_tc.py grid`, output `fsv/r1/grid.out.txt` (120 lines), pooled by a `python -c` sum of `pass` over `eligible` per group (Working note 55) | 2026-09-26 |
| 77 | The worst grid configuration (G 64, K 8, n 30, f 0.2, va 0.3), rerun at 400,000 draws, passed `tc` at 1.52 times nominal; with no pool term 1.90 times; with no session effect 1.57 times; `t0` in the same draws at 2.12 times | measured | `fsv/r1/simulate_tc.py large`, `fsv/r1/large.out.txt:2`, `:4`, `:6` | 2026-09-26 |
| 78 | In the same 400,000 draws, a cell passing both `t0` and `tc` (P11's pass rule) occurred 158 times, 1.04 times nominal | measured | `fsv/r1/joint.out.txt:2` (`joint=158`) | 2026-09-26 |
| 79 | Not amending P11 for finding 3: a cell passes only when `t0` and `tc` both reach the bar, so the false-pass rate a cell faces is the joint rate of row 78 (1.04 times nominal at the worst configuration), not the `tc` rate of row 77 | mechanism | `passes` at `scripts/first_screen.py:243-250` as step R1.5 extracts it (`t0 >= bar and tc >= bar`); the rates are rows 77 and 78 | 2026-09-26 |
| 80 | This plan's blocks extract, from an LF copy and from a CRLF copy alike: `tests/scripts/test_first_screen_arms.py` 10154 bytes `ad30919dc3fed75a5d15dfaa6972eb64d8cd0892`; `tests/scripts/test_first_screen_features.py` 8122 `c7366378d72b200483cd2518b406ac99eab80245`; `tests/scripts/test_first_screen_scoring.py` 9386 `57265b30e3bc8da8ce1721b15358f6c5c67fdcb4`; `tests/scripts/test_first_screen_stats.py` 14939 `aaf203c9694fc812b3bf331238cefe023c17f9cd`; `scripts/first_screen.py` 20075 `250a190c9d3c9259b72b4bf2c24c20a300fb63fb`; `first_screen_mutants.json` 35323 `575355fcaee9c711281dd2a1287bb57ec4f64b71` (117 entries). The brief writer, the mutation runner and the extractor are unchanged | measured | `python first_screen_extract.py <path>` in the R1 replay and in `fsv/r1/briefdir` (CRLF copy); `git rev-parse <commit>:<path>` for each R1 commit equals the printed id | 2026-09-26 |
| 81 | In the R1 replay, R1.1 to R1.3 each printed `N passed` on their file (arms 29, features 31, scoring 27), R1.4 printed `10 failed, 43 passed` naming the ten tests the Phase R1 section lists, and R1.5 printed `53 passed`; ruff printed `All checks passed!` at every step | measured | the replay's captured output per step | 2026-09-26 |
| 82 | Each R1 commit passed both hooks and printed ` 1 file changed`: R1.1 `98 insertions(+), 3 deletions(-)`; R1.2 `5 insertions(+)`; R1.3 `20 insertions(+)`; R1.4 `116 insertions(+)`; R1.5 `29 insertions(+), 7 deletions(-)`; no `create mode` line; each `git add` printed the LF-to-CRLF warning | measured | the replay's commits `b3ba0d1d`, `c8f038d0`, `30eee92c`, `711d4f21`, `25ebf664` and their printed lines | 2026-09-26 |
| 83 | Each R1 step's pytest command took 2.6 to 9.8 s of wall time: R1.1 4.7 s, R1.2 2.6 s, R1.3 4.4 s, R1.4 9.8 s, R1.5 9.0 s, each inside Cline's 30 s cap | measured | `Measure-Command` around each pytest line in the replay | 2026-09-26 |
| 84 | The 28 new mutants were each killed by the test named for them (`killed 28 of 28; worktree clean`, 163 s), and the 17 earlier mutants whose file or killing test R1 changed were each killed again (`killed 17 of 17; worktree clean`, 89 s) | measured | `python first_screen_mutate.py` on `fsv/r1/r1_mutants.json` and `fsv/r1/rerun_mutants.json` at a draft commit of the five files, `fsv/r1/r1_mutants.out.txt:1-29`, `fsv/r1/rerun_mutants.out.txt:1-18` | 2026-09-26 |
| 85 | With this plan copied with CRLF line endings, `python first_screen_brief.py R1` prints `first-screen-brief-phaseR1.md 227 lines, 20 command blocks`, and `python first_screen_brief.py 5` still prints `112 lines, 8 command blocks` | measured | the two runs in `fsv/r1/briefdir` after Working note 64's fix | 2026-09-26 |
| 86 | After R1, the five test files run 15, 31, 29, 27 and 53 passed, 155 in all (124 before) | measured | one pytest run per file in the R1 replay at `25ebf664`; the total is their sum, the files having been run one at a time for host memory | 2026-09-26 |

## Decisions

Each with its reason and what it rejected. The phase count is **6**: phases 1 to 5 for the
implementer, phase 6 for the session.

1. **Five modules, one concern each, importing what exists.** Data, features, arms, scoring, and
   statistics with the command line, in that dependency order. Reused by import:
   `score_constructed` (row 14), round two's `CellRow`, `cell_stats`, `eligible`, `COST_TICKS`,
   `MIN_ROWS` and `MIN_SESSIONS`, `replay_ledger.PSQL`, `score_episode_outcomes.table`,
   `get_product`, `t3_distance` and `LOCKED_PRODUCT_PARAMS`. Rejected: extending
   `score_state_expectancy.py`, whose unit is a specialist finding with a T3-multiple stop, so a
   structural-stop screen would be a second mode inside it; importing the census (row 30); one
   large script, which the implementer can't take in one read and which mixes five test surfaces.
2. **The admitted lists are recomputed and compared, and late rows are filtered.** P4 runs in
   Python over the pull and must reproduce P5 exactly, which checks the Python grid against the
   SQL one that measured it. Rejected: trusting P5 alone (nothing would check that the scoring
   reads the sessions that were measured); refusing to run on late rows (Working note 30).
3. **Each detector is written once and run on the mirrored session.** Rejected: hand-writing both
   sides of four arms, which doubles the code and hides a sign slip on the side a test doesn't
   cover. Mirror symmetry is exact (note 32).
4. **Norms come from the 20 previous admitted sessions, per slot, at nearest rank in integers.**
   The session being scored never feeds its own norms, and every session scored has 20 before it
   because the first 20 are warm-up. Rejected: norms including the current session (look-ahead);
   interpolated percentiles (a second convention with no gain).
5. **A rolling value needs both of its end bars.** Rejected: carrying the last close over a missing
   minute, which invents a bar.
6. **A4 reads flow against the long, not V2's `FLOW_AGAINST`** (row 25). Rejected: V2 as written,
   under which a red hammer with buying delta fires, the opposite of A4's mechanism.
7. **A window is cut before its first run of more than 15 open minutes without a bar.** The same 15
   minutes as admission. Rejected: `_open_minutes_covered` (row 35); wall-clock completeness,
   which reads a scheduled halt as a hole (D567).
8. **Geometry follows catalog 2.6 and round two's scoring.** Stop beyond the structure, floored at
   2/3 T3; AMBIGUOUS scores -1; a timeout is marked to its last close; cost is 2 ticks. Rejected:
   scoring AMBIGUOUS as zero or dropping it, both of which favour the trade.
9. **Entry is the open of the first bar in the 5 minutes after the trigger closes.** Rejected: the
   exact next minute only, which drops a trade for one missing bar; the trigger bar's close, which
   no one can fill after the trigger has closed.
10. **The forward window stays on the entry's contract and crosses the daily break.** Rejected:
    stitching to the next front contract, which would score the roll's price gap as a move.
11. **The control is a random entry in the same slot of another session of the same half.** For A5
    the pool keeps only bars whose 1h trend at the previous minute is the trade's side, which is
    the library's "the 1h trend filter alone" (`docs/strategy-library.md:81`). Rejected: a
    same-session control, which shares the session's direction with the trade; the catalog's
    same-minute momentum control for A5, which where momentum agrees with the trade is the same
    trade and differs by zero; more than 20 draws (row 32).
12. **One trade at a time per arm and product, either side.** Rejected: overlapping trades, which
    add rows without adding independent outcomes and inflate `n` beyond what clustering corrects.
13. **The pass rule needs both `t0` and `tc` over the bar, with the CR1 factor.** Rejected: net
    alone, which passes a market drift the control also earns; the difference alone, which passes
    a trade that loses less than a losing control; round two's SE without the factor (row 18).
14. **The slot statistic weights each slot by its count; 19,999 permutations.** Rejected: the
    census's unweighted form (row 30); 10,000 permutations (row 33).
15. **The holdout scores only the cells that passed, with Bonferroni over their number.** Rejected:
    all 132 again, which spends the holdout's power on cells discovery already failed.
16. **The guards are pure functions with small tests.** `check_admitted`, `discovery_refusal` and
    `holdout_refusal` take values, never a database or a subprocess, so the mutation routine can
    kill them without infrastructure.
17. **Review need check (DECIDED): a code review is needed** before the discovery run, by
    `opus-code-reviewer`, scoped to the five scripts, the five test files, and the functions they
    import (row 14, row 17, row 28). The reason: the holdout can be spent once, and a look-ahead
    defect found after it is spent can't be undone. The plan review (`opus-plan-reviewer`) comes
    first, before the CONTRACT is dated.
18. **Records.** A ledger entry and a one-line library pointer; no `Dnnn`, because nothing in the
    running system changes. The library's statuses are the operator's. (Review round 1: D601
    exists only because D564's gate needs a number on the CONTRACT's `**AMENDED:**` line; it
    records the amendment, not a system change.)
19. **Memory: one product at a time, no chunking** (row 31).
20. **Each test file loads the module under test with `importlib.import_module("scripts.<name>")`**,
    never a `from scripts.<name> import` line. Ruff sorts an import of a module that does not exist
    yet into the third-party group, so a red commit written the ordinary way fails the pre-commit
    hook with I001, and `ruff --fix` would then move it to a place that fails once the module exists
    (row 40). `import_module` registers the module under its canonical name, so `monkeypatch` on it
    reaches the code the other modules call. Rejected: `importlib.util.spec_from_file_location`,
    the other scripts tests' shape, which here would load a second copy beside the
    `scripts.first_screen_data` that the next module imports, so a patched constant would miss;
    committing test and module together, which erases the red commit.
21. **The implementer copies every file out of this plan and never types code.** Each file comes
    out of its `File:` block through `first_screen_extract.py`, which prints the blob id the step
    names (Rule 2), so a changed byte is a visible stop before anything is committed, and the
    committed blob equals the id (row 52). The four helpers stay untracked in the worktree's root
    and are removed before the worktree is (step 6.5): they serve this task's build and nothing
    after it. Rejected: code pasted into the brief, which would add each phase's 423 to 842 lines
    of code (the insertion counts of row 52) to a brief a leg reads by line range, and give it a
    place to retype a line; a leg typing code from a description, which is the judgement this
    route is weakest at; committing the helpers under `scripts/`, where they would need tests of
    their own and stay in the repo after the task.
22. **Every implementer command is one line that runs unchanged in cmd, PowerShell and bash, and
    points pytest at the worktree with `-o "pythonpath=src ."`.** Which shell a Cline leg runs
    is not fixed here, and the three spell an environment variable three ways (`PYTHONPATH=src
    python ...` is bash only, `$env:PYTHONPATH = "src"` PowerShell only, `set PYTHONPATH=src`
    cmd only), while the `-o` form works in all three (row 50). Without it, `booksmart` loads from
    the sibling repo (row 49), so the tests would pass or fail against code this branch never
    changed. Rejected: an environment variable in any one shell's syntax; relying on
    `pyproject.toml`'s `pythonpath = ["."]` alone (row 26), which puts the root on the path but
    not `src`.
23. **The leg runs only what fits in 30 seconds inside the worktree; the session runs the rest.**
    The leg extracts, runs one test file, runs ruff on two files, stages one file, and commits
    (rows 47 and 48). The session runs the suite, the mutation routine (89 test-file runs in one
    command, step 6.2), the review, the merge, and both screen runs, which need `.env.prod` and so
    run only from `main` (step 6.5; the file is never copied). A leg starts only while the host
    CPU reads below 90%, because the cap measures wall time and a saturated host stretched a
    3.1-second test file to 17.3 seconds (row 44). Rejected: splitting the suite or the mutation
    table into pieces under 30 seconds for a leg, which adds a list to keep in step with the
    tests and gives a leg work whose failure needs judgement to read; running the screen from the
    worktree, which would need `.env.prod` copied into it.
24. **A mutant is killed only when a failed test's name contains its killer, and an error is never
    a kill.** A mutant that stops a test file from importing fails every test in it, so a rule
    that counted any failure would score it as killed while no named test checked the behaviour
    it broke. Two mutants once read as errors because another process was writing the same tree
    (Working note 40); under a count-any-failure rule they would
    have read as kills. So `first_screen_mutate.py` reports `KILLED`, `SURVIVED`, `ERROR` or
    `NOT APPLIED`, exits 0 only when all are killed, and refuses to start on a dirty tree.
    Rejected: counting a nonzero pytest exit as a kill; removing a surviving mutant from the table
    instead of strengthening the test (step 6.2).

## Steps

Phases 1 to 5 are for the implementer, one Cline leg per phase, in order. Phase 6 is the session's.
A phase is dispatched only after the session has run the previous phase's checks itself and seen
the outputs written here (step 6.1), and only while the host CPU load reads below 90%
(`(Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average`).

### Rules for every implementer phase

1. Work only in the worktree the session names, on branch `first-screen`.
2. Never type or edit code. Every file comes out of `python first_screen_extract.py <path>`, which
   copies that file's block out of the plan byte for byte and prints one line,
   `<path> <bytes> bytes blob <id>`. When that line differs from the one the step expects, stop
   and report it. Do not change a test to make it pass, and do not edit code to fix a failure.
   When any command prints something other than what the step expects, stop and report the whole
   output.
3. Each line of a command block is one command. Run each on its own, from the worktree root, in
   whichever shell you have. Every pytest and ruff line printed the same output in cmd, PowerShell
   and bash; each extractor, `git add` and `git commit` line was run in one of the three, and each
   shell ran them for at least one phase (Premises rows 52 and 67). A pytest run that ends in an
   error exits 2 in cmd and bash and 1 in PowerShell, so read the printed output, never the exit
   code. `-o "pythonpath=src ."` makes pytest import `booksmart` from this worktree's `src`;
   without it Python imports the copy in the sibling repo (rows 49 and 50), so never drop it and
   never replace it with an environment variable. Every command must finish inside 30 seconds,
   because Cline kills a command at 30,000 ms. In a replay of these steps a pytest command took
   2.8 to 14.1 seconds of wall time (row 47), and 4.1 to 7.9 seconds with the host CPU at 97%
   (row 53); every other command took under 3 seconds (row 48). On a saturated host a test file of
   3.1 seconds once took 17.3 seconds (row 44). If a command is killed at the cap, stop and
   report it; do not retry it and do not split it. The session runs it outside the leg (step 6.1).
   Never run the whole suite, never run ruff over a whole directory, and never run anything that
   reaches the database or Docker.
4. Stage only the file the step names, with `git add <file>`, then commit with `git commit -m` and
   the message given, exactly, with no attribution line. `git add` may print
   `warning: in the working copy of '<file>', LF will be replaced by CRLF the next time Git touches
   it`; that is expected on this host (rows 52 and 62). The hooks check the staged file (encoding,
   the frozen contract, ruff, the comment budget and test hygiene) and then the message. A commit that
   went through prints a line `[first-screen <short id>] <the message>`, then
   ` 1 file changed, <n> insertions(+)` with the `<n>` the step names, then
   ` create mode 100644 <file>` (row 52). If a hook refuses, stop and report its output. Never use
   `--no-verify`, never amend, and never stage any other file.
5. Baselines, measured 2026-09-25: `tests/scripts/test_failed_auction_census.py` runs 66 tests in
   5 seconds of wall time with the host CPU at 67% and 17 seconds on a saturated host, and
   `tests/test_state_expectancy.py` runs 56 in 4.7 seconds (Premises rows 44 and 71). The five
   new test files exist nowhere yet (Premises row 27). Each red step's expected output is
   `1 error in`, never a count of failures, because the test file can't import a module that
   doesn't exist yet.
6. Leave the untracked helper files in the worktree root (`first_screen_extract.py`,
   `first_screen_brief.py`, `first_screen_mutate.py`, `first_screen_mutants.json` and this brief)
   where they are: never stage, edit, run or delete them, apart from running the extractor.

### Phase 1: data

**Step 1.1 (red).** Write `tests/scripts/test_first_screen_data.py` from its block below:

```text
python first_screen_extract.py tests/scripts/test_first_screen_data.py
```

Expected: `tests/scripts/test_first_screen_data.py 5881 bytes blob c78160c59bd512be284a1fb5e7cb63f74381d8d4`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_data.py -q -p no:cacheprovider
```

Expected: the run stops at collection with `ModuleNotFoundError: No module named
'scripts.first_screen_data'` and ends with `1 error in`. Then:

```text
python -m ruff check --no-cache tests/scripts/test_first_screen_data.py
```

Expected: `All checks passed!`. Commit:

```text
git add tests/scripts/test_first_screen_data.py
git commit -m "test(screen): pin the first screen's pull and admission"
```

Expected: `1 file changed, 151 insertions(+)` under the `[first-screen ...]` line.

File: `tests/scripts/test_first_screen_data.py`

```python
"""The first screen's pull, admission and split (tasks/first-screen-2026-09-25.md, P2 to P6).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort (Decision 20).
"""

from __future__ import annotations

import importlib
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from booksmart.products.registry import get_product

data = importlib.import_module("scripts.first_screen_data")

ET = ZoneInfo("America/New_York")
UTC = timezone.utc


def _day_bars(day, instrument, volume, missing=()):
    start = datetime.combine(day - timedelta(days=1), time(18, 0), tzinfo=ET).astimezone(UTC)
    skipped = set(missing)
    return [
        data.MinuteBar(
            start + timedelta(minutes=m), instrument, 100.0, 100.25, 99.75, 100.0, volume, 0.0
        )
        for m in data.grid_minutes(get_product("ES").market_hours)
        if m not in skipped
    ]


def test_frozen_lists_hold_the_measured_counts():
    counts = {product: len(data.frozen_admitted(product)) for product in ("GC", "ES", "NQ")}
    assert counts == {"GC": 115, "ES": 61, "NQ": 62}


def test_nq_list_is_the_es_list_plus_july_31():
    es = {(day, contract[2:]) for day, contract in data.frozen_admitted("ES")}
    nq = {(day, contract[2:]) for day, contract in data.frozen_admitted("NQ")}
    assert nq - es == {(date(2026, 7, 31), "U6")}
    assert es - nq == set()


@pytest.mark.parametrize(
    ("product", "discovery", "holdout", "first_discovery", "first_holdout"),
    [
        ("GC", 64, 31, date(2026, 5, 1), date(2026, 8, 11)),
        ("ES", 28, 13, date(2026, 7, 20), date(2026, 8, 28)),
        ("NQ", 28, 14, date(2026, 7, 20), date(2026, 8, 27)),
    ],
)
def test_split_matches_p6(product, discovery, holdout, first_discovery, first_holdout):
    split = data.split_sessions([day for day, _ in data.frozen_admitted(product)])
    assert (len(split.warmup), len(split.discovery), len(split.holdout)) == (20, discovery, holdout)
    assert (split.discovery[0], split.holdout[0]) == (first_discovery, first_holdout)
    assert split.holdout[-1] == date(2026, 9, 24)


def test_half_days_keeps_the_halves_apart():
    split = data.split_sessions([day for day, _ in data.frozen_admitted("GC")])
    assert data.half_days(split, "discovery") == split.discovery
    assert data.half_days(split, "holdout") == split.holdout
    assert set(split.discovery) & set(split.holdout) == set()
    with pytest.raises(ValueError, match="half"):
        data.half_days(split, "both")


def test_pull_reads_only_rows_written_by_data_as_of():
    sql = data.pull_sql("GC")
    assert sql.startswith("COPY (SELECT ")
    assert f"created_at <= '{data.DATA_AS_OF.isoformat()}'" in sql
    assert f"timestamp < '{data.PULL_END.isoformat()}'" in sql
    assert "timestamp >= '2026-03-31T22:00:00+00:00'" in sql
    assert "left(instrument, 2) = 'GC'" in sql


def test_es_pull_starts_at_the_session_before_june_1():
    assert "timestamp >= '2026-05-31T22:00:00+00:00'" in data.pull_sql("ES")


def test_trading_date_and_session_minute():
    stamps = [
        datetime(2026, 4, 1, 22, 0, tzinfo=UTC),
        datetime(2026, 4, 2, 13, 30, tzinfo=UTC),
        datetime(2026, 4, 2, 20, 59, tzinfo=UTC),
    ]
    assert [data.trading_date(at, ET) for at in stamps] == [date(2026, 4, 2)] * 3
    assert [data.session_minute(at, ET) for at in stamps] == [0, 930, 1379]


def test_parse_bars_reads_delta_as_bid_minus_ask():
    (bar,) = data.parse_bars("2026-04-01 22:00:00+00,GCM6,100.5,101.0,100.0,100.8,120,70,50\n")
    assert bar.at == datetime(2026, 4, 1, 22, 0, tzinfo=UTC)
    assert (bar.instrument, bar.open, bar.high, bar.low, bar.close) == (
        "GCM6", 100.5, 101.0, 100.0, 100.8
    )
    assert (bar.volume, bar.delta) == (120.0, 20.0)


def test_es_grid_skips_the_halt_and_a_hole_runs_across_it():
    grid = data.grid_minutes(get_product("ES").market_hours)
    assert len(grid) == 1365
    assert [m in grid for m in (1334, 1335, 1349, 1350)] == [True, False, False, True]
    present = set(grid) - set(range(1330, 1335)) - set(range(1350, 1360))
    assert data.longest_hole(present, grid) == 15


def test_gc_grid_is_the_whole_session():
    assert data.grid_minutes(get_product("GC").market_hours) == list(range(1380))


def test_admission_applies_the_hole_the_volume_and_the_expiry_week():
    full, hole_15, hole_16 = date(2026, 7, 20), date(2026, 7, 21), date(2026, 7, 22)
    thin, expiry = date(2026, 7, 23), date(2026, 9, 15)
    bars = (
        _day_bars(full, "ESU6", 10.0)
        + _day_bars(full, "ESZ6", 1.0)
        + _day_bars(hole_15, "ESU6", 10.0, missing=range(600, 615))
        + _day_bars(hole_16, "ESU6", 10.0, missing=range(600, 616))
        + _day_bars(thin, "ESU6", 4.0)
        + _day_bars(expiry, "ESU6", 10.0)
    )
    assert data.admitted_sessions(bars, "ES") == [(full, "ESU6"), (hole_15, "ESU6")]


def test_check_admitted_stops_on_one_changed_date_or_contract():
    frozen = data.frozen_admitted("GC")
    assert data.check_admitted("GC", frozen) is None
    with pytest.raises(SystemExit, match="2026-09-24"):
        data.check_admitted("GC", frozen[:-1])
    with pytest.raises(SystemExit, match="GCQ6"):
        data.check_admitted("GC", [*frozen[:-1], (date(2026, 9, 24), "GCQ6")])


def test_session_bars_keep_the_contract_from_the_evening_before():
    day, following = date(2026, 7, 21), date(2026, 7, 22)
    bars = (
        _day_bars(day, "ESU6", 10.0)
        + _day_bars(day, "ESZ6", 1.0)
        + _day_bars(following, "ESU6", 10.0)
    )
    grouped = data.session_bars(bars, [(day, "ESU6")], ET)
    assert list(grouped) == [(day, "ESU6")]
    kept = grouped[(day, "ESU6")]
    assert len(kept) == 1365
    assert (kept[0].at, kept[-1].at) == (
        datetime(2026, 7, 20, 22, 0, tzinfo=UTC),
        datetime(2026, 7, 21, 20, 59, tzinfo=UTC),
    )
```

**Step 1.2 (green).** Write `scripts/first_screen_data.py` from its block below:

```text
python first_screen_extract.py scripts/first_screen_data.py
```

Expected: `scripts/first_screen_data.py 10613 bytes blob e4f39a00e3022d5f63c6286db5feb99b4db8caef`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_data.py -q -p no:cacheprovider
```

Expected: `15 passed`. Then:

```text
python -m ruff check --no-cache scripts/first_screen_data.py tests/scripts/test_first_screen_data.py
```

Expected: `All checks passed!`. Commit:

```text
git add scripts/first_screen_data.py
git commit -m "feat(screen): pull and admit the first screen's sessions"
```

Expected: `1 file changed, 272 insertions(+)` under the `[first-screen ...]` line.

File: `scripts/first_screen_data.py`

```python
"""Pull one product's minute bars and fix the sessions the first edge screen scores. Reads only.

The rules are P2, P4, P5 and P6 of the CONTRACT in ``tasks/first-screen-2026-09-25.md``.
The only statement sent to the database is a ``COPY (SELECT ...)``.
"""

from __future__ import annotations

import csv
import statistics
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product  # noqa: E402
from scripts.replay_ledger import PSQL, parse_stamp  # noqa: E402

PRODUCTS = ("GC", "ES", "NQ")
WINDOW_START = {"GC": date(2026, 4, 1), "ES": date(2026, 6, 1), "NQ": date(2026, 6, 1)}
END_DATE = date(2026, 9, 24)
PULL_END = datetime(2026, 9, 25, 1, 0, tzinfo=timezone.utc)
DATA_AS_OF = datetime(2026, 9, 25, 16, 0, tzinfo=timezone.utc)
MAX_HOLE = 15
MIN_VOLUME_SHARE = 0.50
EXPIRY_WEEK = {
    "ES": (date(2026, 9, 14), date(2026, 9, 18)),
    "NQ": (date(2026, 9, 14), date(2026, 9, 18)),
}
WARMUP = 20
SESSION_MINUTES = 1380
SESSION_OPEN = 18 * 60
SESSION_SHIFT = timedelta(hours=6)

FROZEN_ADMITTED = {
    "GC": """
        0401:M6 0402:M6 0406:M6 0407:M6 0408:M6 0409:M6 0410:M6 0413:M6 0414:M6 0415:M6
        0416:M6 0420:M6 0421:M6 0422:M6 0423:M6 0424:M6 0427:M6 0428:M6 0429:M6 0430:M6
        0501:M6 0504:M6 0505:M6 0506:M6 0507:M6 0508:M6 0511:M6 0512:M6 0513:M6 0514:M6
        0515:M6 0518:M6 0519:M6 0520:M6 0521:M6 0522:M6 0526:M6 0527:Q6 0528:Q6 0529:Q6
        0601:Q6 0602:Q6 0603:Q6 0604:Q6 0605:Q6 0608:Q6 0609:Q6 0610:Q6 0611:Q6 0612:Q6
        0615:Q6 0616:Q6 0617:Q6 0618:Q6 0622:Q6 0623:Q6 0624:Q6 0625:Q6 0626:Q6 0629:Q6
        0630:Q6 0701:Q6 0702:Q6 0706:Q6 0707:Q6 0708:Q6 0709:Q6 0710:Q6 0715:Q6 0716:Q6
        0717:Q6 0720:Q6 0721:Q6 0722:Q6 0723:Q6 0724:Q6 0727:Q6 0728:Q6 0803:Z6 0804:Z6
        0805:Z6 0806:Z6 0807:Z6 0810:Z6 0811:Z6 0812:Z6 0813:Z6 0814:Z6 0817:Z6 0818:Z6
        0819:Z6 0820:Z6 0821:Z6 0824:Z6 0825:Z6 0826:Z6 0827:Z6 0828:Z6 0831:Z6 0901:Z6
        0902:Z6 0903:Z6 0904:Z6 0909:Z6 0910:Z6 0911:Z6 0914:Z6 0915:Z6 0916:Z6 0917:Z6
        0918:Z6 0921:Z6 0922:Z6 0923:Z6 0924:Z6
    """,
    "ES": """
        0615:U6 0616:U6 0617:U6 0618:U6 0622:U6 0623:U6 0624:U6 0625:U6 0626:U6 0629:U6
        0630:U6 0701:U6 0702:U6 0706:U6 0707:U6 0708:U6 0709:U6 0710:U6 0713:U6 0714:U6
        0720:U6 0721:U6 0722:U6 0723:U6 0724:U6 0727:U6 0728:U6 0729:U6 0730:U6 0803:U6
        0804:U6 0805:U6 0806:U6 0807:U6 0810:U6 0811:U6 0812:U6 0813:U6 0814:U6 0817:U6
        0818:U6 0819:U6 0820:U6 0821:U6 0824:U6 0825:U6 0826:U6 0827:U6 0828:U6 0831:U6
        0901:U6 0902:U6 0903:U6 0904:U6 0909:U6 0910:U6 0911:U6 0921:Z6 0922:Z6 0923:Z6
        0924:Z6
    """,
    "NQ": """
        0615:U6 0616:U6 0617:U6 0618:U6 0622:U6 0623:U6 0624:U6 0625:U6 0626:U6 0629:U6
        0630:U6 0701:U6 0702:U6 0706:U6 0707:U6 0708:U6 0709:U6 0710:U6 0713:U6 0714:U6
        0720:U6 0721:U6 0722:U6 0723:U6 0724:U6 0727:U6 0728:U6 0729:U6 0730:U6 0731:U6
        0803:U6 0804:U6 0805:U6 0806:U6 0807:U6 0810:U6 0811:U6 0812:U6 0813:U6 0814:U6
        0817:U6 0818:U6 0819:U6 0820:U6 0821:U6 0824:U6 0825:U6 0826:U6 0827:U6 0828:U6
        0831:U6 0901:U6 0902:U6 0903:U6 0904:U6 0909:U6 0910:U6 0911:U6 0921:Z6 0922:Z6
        0923:Z6 0924:Z6
    """,
}


@dataclass(frozen=True, slots=True)
class MinuteBar:
    """One stored minute, start-labelled. ``delta`` is bid volume minus ask volume."""

    at: datetime
    instrument: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    delta: float


@dataclass(frozen=True)
class Split:
    warmup: tuple[date, ...]
    discovery: tuple[date, ...]
    holdout: tuple[date, ...]


def clock_minute(clock: time) -> int:
    """The session minute of a New York wall-clock time: 18:00 is 0, 16:59 is 1379."""
    return (clock.hour * 60 + clock.minute - SESSION_OPEN) % 1440


def session_minute(at: datetime, tz: ZoneInfo) -> int:
    return clock_minute(at.astimezone(tz).time())


def trading_date(at: datetime, tz: ZoneInfo) -> date:
    """New York wall time plus six hours, as a date."""
    return (at.astimezone(tz) + SESSION_SHIFT).date()


def session_start(day: date, tz: ZoneInfo) -> datetime:
    """18:00 New York time on the calendar day before ``day``, in UTC."""
    opened = datetime.combine(day - timedelta(days=1), time(18, 0), tzinfo=tz)
    return opened.astimezone(timezone.utc)


def pull_sql(product: str) -> str:
    start = session_start(WINDOW_START[product], get_product(product).market_hours.tz)
    return (
        "COPY (SELECT timestamp, instrument, open, high, low, close, volume, bid_volume, "
        "ask_volume FROM public.minute_bars "
        f"WHERE left(instrument, 2) = '{product}' "
        f"AND timestamp >= '{start.isoformat()}' "
        f"AND timestamp < '{PULL_END.isoformat()}' "
        f"AND created_at <= '{DATA_AS_OF.isoformat()}' "
        "ORDER BY instrument, timestamp) TO STDOUT WITH CSV"
    )


def run_psql(sql: str) -> str:
    """Run one statement through the database container and return its standard output."""
    result = subprocess.run(
        [*PSQL, "-c", sql],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"psql failed ({result.returncode}):\n{result.stderr}")
    return result.stdout


def parse_bars(text: str) -> list[MinuteBar]:
    """The pull's CSV rows: stamp, instrument, open, high, low, close, volume, bid, ask."""
    bars = []
    for at, instrument, first, high, low, close, volume, bid, ask in csv.reader(
        text.splitlines()
    ):
        bars.append(
            MinuteBar(
                parse_stamp(at),
                instrument,
                float(first),
                float(high),
                float(low),
                float(close),
                float(volume),
                float(bid) - float(ask),
            )
        )
    return bars


def grid_minutes(hours: MarketHoursSpec) -> list[int]:
    """Session minutes 0 to 1379 less the product's extra breaks (P4)."""
    skipped: set[int] = set()
    for start, end in hours.extra_breaks:
        skipped.update(range(clock_minute(start), clock_minute(end)))
    return [minute for minute in range(SESSION_MINUTES) if minute not in skipped]


def longest_hole(present: set[int], grid: list[int]) -> int:
    """The longest run of consecutive grid minutes with no bar."""
    longest = run = 0
    for minute in grid:
        run = 0 if minute in present else run + 1
        longest = max(longest, run)
    return longest


def front_by_date(bars: list[MinuteBar], tz: ZoneInfo) -> dict[date, tuple[str, float]]:
    """Each trading date's contract with the most volume; a tie goes to the later name."""
    volume: dict[tuple[date, str], float] = defaultdict(float)
    for bar in bars:
        volume[(trading_date(bar.at, tz), bar.instrument)] += bar.volume
    front: dict[date, tuple[str, float]] = {}
    for (day, instrument), total in sorted(volume.items()):
        if day not in front or total >= front[day][1]:
            front[day] = (instrument, total)
    return front


def admitted_sessions(bars: list[MinuteBar], product: str) -> list[tuple[date, str]]:
    """The trading dates P4 admits, each with its front contract, in date order."""
    hours = get_product(product).market_hours
    front = {
        day: pick
        for day, pick in front_by_date(bars, hours.tz).items()
        if WINDOW_START[product] <= day <= END_DATE
    }
    median = statistics.median(total for _, total in front.values())
    present: dict[date, set[int]] = defaultdict(set)
    for bar in bars:
        day = trading_date(bar.at, hours.tz)
        if day in front and bar.instrument == front[day][0]:
            present[day].add(session_minute(bar.at, hours.tz))
    grid = grid_minutes(hours)
    week = EXPIRY_WEEK.get(product)
    admitted = []
    for day, (instrument, total) in sorted(front.items()):
        if week is not None and week[0] <= day <= week[1]:
            continue
        if total < MIN_VOLUME_SHARE * median:
            continue
        if longest_hole(present[day], grid) > MAX_HOLE:
            continue
        admitted.append((day, instrument))
    return admitted


def frozen_admitted(product: str) -> list[tuple[date, str]]:
    """The P5 list of ``product``, as (trading date, contract) pairs."""
    admitted = []
    for item in FROZEN_ADMITTED[product].split():
        month_day, suffix = item.split(":")
        day = date(2026, int(month_day[:2]), int(month_day[2:]))
        admitted.append((day, product + suffix))
    return admitted


def check_admitted(product: str, computed: list[tuple[date, str]]) -> None:
    """Stop the run when the recomputed sessions differ from P5 by one date or one contract."""
    frozen = frozen_admitted(product)
    if computed == frozen:
        return
    added = [f"{day.isoformat()}:{name}" for day, name in sorted(set(computed) - set(frozen))]
    lost = [f"{day.isoformat()}:{name}" for day, name in sorted(set(frozen) - set(computed))]
    raise SystemExit(f"{product}: admitted sessions differ from P5; not in P5 {added}, missing {lost}")


def split_sessions(days: list[date]) -> Split:
    """The first 20 days warm up; of the rest, the last third is the holdout (P6)."""
    scored = days[WARMUP:]
    cut = len(scored) - len(scored) // 3
    return Split(tuple(days[:WARMUP]), tuple(scored[:cut]), tuple(scored[cut:]))


def half_days(split: Split, half: str) -> tuple[date, ...]:
    if half == "discovery":
        return split.discovery
    if half == "holdout":
        return split.holdout
    raise ValueError(f"half must be discovery or holdout, got {half!r}")


def session_bars(
    bars: list[MinuteBar], admitted: list[tuple[date, str]], tz: ZoneInfo
) -> dict[tuple[date, str], list[MinuteBar]]:
    """The bars of each admitted session: its front contract, on its trading date."""
    wanted = set(admitted)
    grouped: dict[tuple[date, str], list[MinuteBar]] = {key: [] for key in admitted}
    for bar in bars:
        key = (trading_date(bar.at, tz), bar.instrument)
        if key in wanted:
            grouped[key].append(bar)
    return grouped
```

### Phase 2: features

**Step 2.1 (red).** Write `tests/scripts/test_first_screen_features.py` from its block below:

```text
python first_screen_extract.py tests/scripts/test_first_screen_features.py
```

Expected: `tests/scripts/test_first_screen_features.py 7880 bytes blob 0180db4cbb4e92f25573d37e965d81b7075bb8bd`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_features.py -q -p no:cacheprovider
```

Expected: the run stops at collection with `ModuleNotFoundError: No module named
'scripts.first_screen_features'` and ends with `1 error in`. Then:

```text
python -m ruff check --no-cache tests/scripts/test_first_screen_features.py
```

Expected: `All checks passed!`. Commit:

```text
git add tests/scripts/test_first_screen_features.py
git commit -m "test(screen): pin the first screen's session features"
```

Expected: `1 file changed, 191 insertions(+)` under the `[first-screen ...]` line.

File: `tests/scripts/test_first_screen_features.py`

```python
"""The first screen's session features (tasks/first-screen-2026-09-25.md, P3).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort (Decision 20).
"""

from __future__ import annotations

import importlib
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from booksmart.products.registry import get_product
from scripts.first_screen_data import MinuteBar

features = importlib.import_module("scripts.first_screen_features")

ET = ZoneInfo("America/New_York")
START = datetime(2026, 7, 19, 22, 0, tzinfo=timezone.utc)
SWAPPED = {"BUYERS": "SELLERS", "SELLERS": "BUYERS", "LOW": "HIGH", "HIGH": "LOW"}


def _bar(minute, o, h, lo, c, volume=1.0, delta=0.0):
    return MinuteBar(START + timedelta(minutes=minute), "GCZ6", o, h, lo, c, volume, delta)


def _session(bars_by_minute, contract="GCZ6"):
    grid = [None] * 1380
    for minute, bar in bars_by_minute.items():
        grid[minute] = bar
    return features.Session(date(2026, 7, 20), contract, START, tuple(grid))


def _slot_values(value):
    return {metric: [[value] for _ in range(46)] for metric in features.METRICS}


def _other_side(state):
    return "_".join(SWAPPED.get(word, word) for word in state.split("_"))


def _trend_inputs(ret, delta):
    empty = [None] * 1380
    r60, d60 = list(empty), list(empty)
    r60[45], d60[45] = ret, delta
    median = {"d15": [None] * 46, "d60": [100.0] * 46, "r60": [1.0] * 46, "rng60": [None] * 46}
    return features.Features(empty, empty, d60, r60, empty), features.Norms(median, median)


def test_build_session_places_bars_by_minute_and_leaves_out_the_break():
    bars = [_bar(m, 1.0, 1.0, 1.0, 1.0) for m in (0, 5, 1379, 1410)]
    session = features.build_session(date(2026, 7, 20), "GCZ6", bars, ET)
    assert (session.start, len(session.bars)) == (START, 1380)
    assert [m for m, bar in enumerate(session.bars) if bar is not None] == [0, 5, 1379]


def test_rolling_values_need_both_end_bars():
    grid = [None] * 30
    for m in range(23):
        if m != 7:
            grid[m] = _bar(m, float(m), m + 1.0, m - 1.0, m + 0.5, delta=1.0)
    delta, ret, rng = features.rolling(grid, 15)
    assert (delta[14], ret[14], rng[14]) == (14.0, 14.5, 16.0)
    assert delta[22] == 15.0
    assert [delta[m] for m in (13, 21, 23)] == [None, None, None]


def test_mirror_negates_prices_swaps_the_extremes_and_negates_delta():
    session = _session({3: _bar(3, 100.0, 101.0, 99.0, 100.5, volume=7.0, delta=4.0)})
    flipped = features.mirror(session)
    bar = flipped.bars[3]
    assert (bar.open, bar.high, bar.low, bar.close) == (-100.0, -99.0, -101.0, -100.5)
    assert (bar.volume, bar.delta, bar.at) == (7.0, -4.0, START + timedelta(minutes=3))
    assert flipped.bars[4] is None


def test_nearest_rank_is_integer_and_needs_twenty_values():
    values = [float(v) for v in range(20, 0, -1)]
    assert (features.nearest_rank(values, 50), features.nearest_rank(values, 90)) == (10.0, 18.0)
    assert features.nearest_rank(values[:19], 50) is None


def test_norms_come_from_the_twenty_sessions_before_k():
    history = [_slot_values(float(i + 1)) for i in range(21)]
    norms = features.norms_for(features.prior_window(history, 20))
    for metric in features.METRICS:
        assert (norms.median[metric][0], norms.p90[metric][45]) == (10.0, 18.0)
    with pytest.raises(ValueError, match="fewer than 20"):
        features.prior_window(history, 19)


def test_slot_values_hold_absolute_defined_values_by_slot():
    series = [None] * 1380
    series[0], series[29], series[31] = -3.0, 2.0, 5.0
    empty = [None] * 1380
    grouped = features.slot_values(features.Features(series, empty, empty, empty, empty))
    assert (grouped["d15"][0], grouped["d15"][1], grouped["d60"][0]) == ([3.0, 2.0], [5.0], [])


def test_candle_aggregates_the_present_bars():
    grid = [None] * 20
    grid[5] = _bar(5, 10.0, 12.0, 9.0, 11.0, volume=3.0, delta=2.0)
    grid[7] = _bar(7, 11.0, 13.0, 10.0, 12.5, volume=4.0, delta=-5.0)
    assert features.candle(grid, 5, 5) == features.Candle(5, 10.0, 13.0, 9.0, 12.5, 7.0, -3.0)
    assert (features.candle(grid, 10, 5), features.candle(grid, -5, 5)) == (None, None)


@pytest.mark.parametrize(
    ("ohlc", "state"),
    [
        ((100.0, 100.0, 100.0, 100.0), "NO_CONTROL"),
        ((100.6, 101.0, 99.0, 100.9), "BUYERS_DEFENDED_LOW"),
        ((99.4, 101.0, 99.0, 99.1), "SELLERS_DEFENDED_HIGH"),
        ((100.0, 101.0, 99.0, 100.2), "NO_CONTROL"),
        ((100.0, 101.0, 99.0, 100.0), "NO_CONTROL"),
        ((99.1, 101.0, 99.0, 100.9), "BUYERS_IN_CONTROL"),
        ((99.0, 101.0, 99.0, 100.0), "BUYERS_PUSHED_BACK"),
        ((99.6, 101.0, 99.0, 100.4), "BUYERS_LEAN"),
        ((100.9, 101.0, 99.0, 99.1), "SELLERS_IN_CONTROL"),
        ((101.0, 101.0, 99.0, 100.0), "SELLERS_PUSHED_BACK"),
        ((100.4, 101.0, 99.0, 99.6), "SELLERS_LEAN"),
    ],
)
def test_shape_follows_v1_and_the_mirror_reads_the_other_side(ohlc, state):
    o, h, lo, c = ohlc
    assert features.shape(features.Candle(0, o, h, lo, c, 1.0, 0.0)) == state
    assert features.shape(features.Candle(0, -o, -lo, -h, -c, 1.0, 0.0)) == _other_side(state)


def test_flow_reads_delta_against_the_side_not_the_colour():
    red = features.Candle(0, 101.0, 101.0, 99.0, 99.5, 100.0, 10.0)
    assert (features.flow(red, "LONG"), features.flow(red, "SHORT")) == ("WITH", "AGAINST")
    thin = features.Candle(0, 101.0, 101.0, 99.0, 99.5, 100.0, 1.0)
    empty = features.Candle(0, 101.0, 101.0, 99.0, 99.5, 0.0, 0.0)
    assert (features.flow(thin, "LONG"), features.flow(empty, "SHORT")) == ("FLAT", "FLAT")


def test_vwap_reads_only_bars_before_t0():
    bars = {m: _bar(m, 100.0, 100.0, 100.0, 100.0) for m in range(10)}
    bars[10] = _bar(10, 200.0, 200.0, 200.0, 200.0, volume=10.0)
    assert features.references(_session(bars), None, 10, 930) == [100.0]


def test_vwap_weights_the_typical_price_by_volume():
    bars = {0: _bar(0, 100.0, 106.0, 100.0, 100.0), 1: _bar(1, 99.0, 99.0, 99.0, 99.0, volume=3.0)}
    assert features.references(_session(bars), None, 2, 930) == [pytest.approx(99.75)]


def test_overnight_and_ib_levels_appear_once_they_are_known():
    bars = {m: _bar(m, 100.0, 100.0, 100.0, 100.0) for m in range(1100)}
    bars[100] = _bar(100, 100.0, 105.0, 100.0, 100.0)
    bars[200] = _bar(200, 100.0, 100.0, 95.0, 100.0)
    bars[950] = _bar(950, 100.0, 107.0, 100.0, 100.0)
    bars[960] = _bar(960, 100.0, 100.0, 98.0, 100.0)
    session = _session(bars)
    levels = {t0: features.references(session, None, t0, 930) for t0 in (929, 930, 989, 990)}
    assert [len(levels[t0]) for t0 in (929, 930, 989, 990)] == [1, 3, 3, 5]
    assert levels[990][1:] == [105.0, 95.0, 107.0, 98.0]
    assert levels[990][0] == pytest.approx(100.0, abs=0.01)


def test_prior_extremes_count_only_on_the_same_contract():
    today = _session({m: _bar(m, 100.0, 100.0, 100.0, 100.0) for m in range(10)})
    prior = {0: _bar(0, 100.0, 120.0, 100.0, 100.0), 5: _bar(5, 100.0, 100.0, 80.0, 100.0)}
    same, other = _session(prior), _session(prior, contract="GCQ6")
    assert features.references(today, same, 10, 930) == [100.0, 120.0, 80.0]
    assert features.references(today, other, 10, 930) == [100.0]


@pytest.mark.parametrize(
    ("ret", "delta", "side"),
    [
        (1.0, 100.0, "LONG"),
        (-2.0, -150.0, "SHORT"),
        (0.9, 100.0, None),
        (1.0, 99.0, None),
        (1.0, -100.0, None),
        (None, 100.0, None),
    ],
)
def test_trend_side_needs_both_signs_and_both_sizes(ret, delta, side):
    feats, norms = _trend_inputs(ret, delta)
    assert features.trend_side(feats, norms, 45) == side


def test_trend_side_is_none_before_the_session_and_without_a_norm():
    feats, norms = _trend_inputs(1.0, 100.0)
    assert features.trend_side(feats, norms, -1) is None
    norms.median["r60"][1] = None
    assert features.trend_side(feats, norms, 45) is None


def test_cash_open_is_minute_930_for_every_product():
    minutes = [features.cash_open_minute(get_product(p).market_hours) for p in ("GC", "ES", "NQ")]
    assert minutes == [930, 930, 930]
```

**Step 2.2 (green).** Write `scripts/first_screen_features.py` from its block below:

```text
python first_screen_extract.py scripts/first_screen_features.py
```

Expected: `scripts/first_screen_features.py 8899 bytes blob 4da8fb814c7e999082214c0c458b4bb3279e22a5`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_features.py -q -p no:cacheprovider
```

Expected: `30 passed`. Then:

```text
python -m ruff check --no-cache scripts/first_screen_features.py tests/scripts/test_first_screen_features.py
```

Expected: `All checks passed!`. Commit:

```text
git add scripts/first_screen_features.py
git commit -m "feat(screen): compute the first screen's session features"
```

Expected: `1 file changed, 263 insertions(+)` under the `[first-screen ...]` line.

File: `scripts/first_screen_features.py`

```python
"""Per-session features of the first edge screen: rolling flow, slot norms, candles and levels.

The definitions are P3 of the CONTRACT in ``tasks/first-screen-2026-09-25.md``. A value stamped
at minute ``m`` reads no bar after ``m``, and a level known at ``t0`` reads no bar at or after it.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime
from zoneinfo import ZoneInfo

from booksmart.products.base import MarketHoursSpec
from scripts.first_screen_data import (
    SESSION_MINUTES,
    MinuteBar,
    clock_minute,
    session_minute,
    session_start,
)

SLOT_MINUTES = 30
SLOTS = SESSION_MINUTES // SLOT_MINUTES
NORM_SESSIONS = 20
MIN_NORM_VALUES = 20
METRICS = ("d15", "d60", "r60", "rng60")
IB_MINUTES = 60
DEFENDED_WICK = 0.50
CLOSE_HIGH = 0.67
CLOSE_LOW = 0.33
SMALL_BODY = 0.25
STRONG_BODY = 0.60
PUSHBACK_WICK = 0.33
FLOW_FLAT_SHARE = 0.02

Grid = Sequence[MinuteBar | None]
Series = list[float | None]
SlotValues = dict[str, list[list[float]]]


@dataclass(frozen=True)
class Session:
    """One admitted trading date on its front contract; ``bars[m]`` is minute ``m`` or None."""

    day: date
    contract: str
    start: datetime
    bars: tuple[MinuteBar | None, ...]


@dataclass(frozen=True)
class Features:
    d15: Series
    r15: Series
    d60: Series
    r60: Series
    rng60: Series


@dataclass(frozen=True)
class Norms:
    """Per metric, one value per slot: the nearest-rank median and p90, or None."""

    median: dict[str, Series]
    p90: dict[str, Series]


@dataclass(frozen=True)
class Candle:
    start: int
    open: float
    high: float
    low: float
    close: float
    volume: float
    delta: float


def build_session(day: date, contract: str, bars: list[MinuteBar], tz: ZoneInfo) -> Session:
    """Place each bar at its session minute; a bar in the daily break is left out."""
    grid: list[MinuteBar | None] = [None] * SESSION_MINUTES
    for bar in bars:
        minute = session_minute(bar.at, tz)
        if minute < SESSION_MINUTES:
            grid[minute] = bar
    return Session(day, contract, session_start(day, tz), tuple(grid))


def _mirror_bar(bar: MinuteBar) -> MinuteBar:
    return replace(
        bar, open=-bar.open, high=-bar.low, low=-bar.high, close=-bar.close, delta=-bar.delta
    )


def mirror(session: Session) -> Session:
    """Every price negated, high and low swapped, every delta negated (P3)."""
    return replace(
        session, bars=tuple(None if bar is None else _mirror_bar(bar) for bar in session.bars)
    )


def rolling(bars: Grid, width: int) -> tuple[Series, Series, Series]:
    """``D_W``, ``R_W`` and ``RNG_W`` at each minute; None unless both end bars exist."""
    delta: Series = [None] * len(bars)
    ret: Series = [None] * len(bars)
    rng: Series = [None] * len(bars)
    for minute in range(width - 1, len(bars)):
        first, last = bars[minute - width + 1], bars[minute]
        if first is None or last is None:
            continue
        present = [bar for bar in bars[minute - width + 1 : minute + 1] if bar is not None]
        delta[minute] = sum(bar.delta for bar in present)
        ret[minute] = last.close - first.open
        rng[minute] = max(bar.high for bar in present) - min(bar.low for bar in present)
    return delta, ret, rng


def features_of(session: Session) -> Features:
    d15, r15, _ = rolling(session.bars, 15)
    d60, r60, rng60 = rolling(session.bars, 60)
    return Features(d15, r15, d60, r60, rng60)


def slot_values(feats: Features) -> SlotValues:
    """The absolute defined values of each norm metric, grouped by slot."""
    grouped: SlotValues = {}
    for metric in METRICS:
        slots: list[list[float]] = [[] for _ in range(SLOTS)]
        for minute, value in enumerate(getattr(feats, metric)):
            if value is not None:
                slots[minute // SLOT_MINUTES].append(abs(value))
        grouped[metric] = slots
    return grouped


def nearest_rank(values: list[float], pct: int) -> float | None:
    """``sorted[ceil(pct * n / 100) - 1]`` in integer arithmetic; None under 20 values."""
    if len(values) < MIN_NORM_VALUES:
        return None
    return sorted(values)[(pct * len(values) + 99) // 100 - 1]


def prior_window(history: list[SlotValues], k: int) -> list[SlotValues]:
    """The slot values of the 20 sessions before position ``k``, never ``k`` itself (P3)."""
    if k < NORM_SESSIONS:
        raise ValueError(f"session {k} has fewer than {NORM_SESSIONS} sessions before it")
    return history[k - NORM_SESSIONS : k]


def norms_for(window: list[SlotValues]) -> Norms:
    median: dict[str, Series] = {}
    p90: dict[str, Series] = {}
    for metric in METRICS:
        pooled = [
            [value for values in window for value in values[metric][slot]] for slot in range(SLOTS)
        ]
        median[metric] = [nearest_rank(values, 50) for values in pooled]
        p90[metric] = [nearest_rank(values, 90) for values in pooled]
    return Norms(median, p90)


def candle(bars: Grid, start: int, width: int) -> Candle | None:
    """The candle of minutes ``[start, start + width)``; None when it holds no bar."""
    if start < 0:
        return None
    present = [bar for bar in bars[start : start + width] if bar is not None]
    if not present:
        return None
    return Candle(
        start,
        present[0].open,
        max(bar.high for bar in present),
        min(bar.low for bar in present),
        present[-1].close,
        sum(bar.volume for bar in present),
        sum(bar.delta for bar in present),
    )


def shape(c: Candle) -> str:
    """The V1 state of a candle, rules in their order (``candlestick-specialist-plan.md:207``)."""
    full = c.high - c.low
    if full <= 0:
        return "NO_CONTROL"
    top, bottom = max(c.open, c.close), min(c.open, c.close)
    body = (top - bottom) / full
    upper = (c.high - top) / full
    lower = (bottom - c.low) / full
    location = (c.close - c.low) / full
    if lower >= DEFENDED_WICK and location >= CLOSE_HIGH:
        return "BUYERS_DEFENDED_LOW"
    if upper >= DEFENDED_WICK and location <= CLOSE_LOW:
        return "SELLERS_DEFENDED_HIGH"
    if body <= SMALL_BODY or c.close == c.open:
        return "NO_CONTROL"
    if c.close > c.open:
        if body >= STRONG_BODY and location >= CLOSE_HIGH:
            return "BUYERS_IN_CONTROL"
        if upper >= PUSHBACK_WICK:
            return "BUYERS_PUSHED_BACK"
        return "BUYERS_LEAN"
    if body >= STRONG_BODY and location <= CLOSE_LOW:
        return "SELLERS_IN_CONTROL"
    if lower >= PUSHBACK_WICK:
        return "SELLERS_PUSHED_BACK"
    return "SELLERS_LEAN"


def flow(c: Candle, side: str) -> str:
    """FLAT, WITH or AGAINST: the candle's delta read against ``side``, not its colour (P3)."""
    if c.volume <= 0 or abs(c.delta) / c.volume < FLOW_FLAT_SHARE:
        return "FLAT"
    if (c.delta > 0) == (side == "LONG"):
        return "WITH"
    return "AGAINST"


def cash_open_minute(hours: MarketHoursSpec) -> int:
    """The session minute of the cash open: 930 for 09:30 New York time."""
    return clock_minute(hours.cash_session[0])


def _extremes(bars: Grid) -> list[float]:
    present = [bar for bar in bars if bar is not None]
    if not present:
        return []
    return [max(bar.high for bar in present), min(bar.low for bar in present)]


def references(session: Session, prior: Session | None, t0: int, cash_open: int) -> list[float]:
    """The levels known at minute ``t0`` (P3): VWAP, then prior, overnight and IB extremes."""
    levels: list[float] = []
    before = [bar for bar in session.bars[:t0] if bar is not None]
    volume = sum(bar.volume for bar in before)
    if volume > 0:
        weighted = sum((bar.high + bar.low + bar.close) / 3 * bar.volume for bar in before)
        levels.append(weighted / volume)
    if prior is not None and prior.contract == session.contract:
        levels += _extremes(prior.bars)
    if t0 >= cash_open:
        levels += _extremes(session.bars[:cash_open])
    if t0 >= cash_open + IB_MINUTES:
        levels += _extremes(session.bars[cash_open : cash_open + IB_MINUTES])
    return levels


def trend_side(feats: Features, norms: Norms, minute: int) -> str | None:
    """The 1h trend at ``minute`` (P3): LONG, SHORT, or None when either test fails."""
    if minute < 0:
        return None
    ret, delta = feats.r60[minute], feats.d60[minute]
    slot = minute // SLOT_MINUTES
    ret_norm, delta_norm = norms.median["r60"][slot], norms.median["d60"][slot]
    if ret is None or delta is None or ret_norm is None or delta_norm is None:
        return None
    if abs(ret) < ret_norm or abs(delta) < delta_norm:
        return None
    if ret > 0 and delta > 0:
        return "LONG"
    if ret < 0 and delta < 0:
        return "SHORT"
    return None
```

### Phase 3: detectors

**Step 3.1 (red).** Write `tests/scripts/test_first_screen_arms.py` from its block below:

```text
python first_screen_extract.py tests/scripts/test_first_screen_arms.py
```

Expected: `tests/scripts/test_first_screen_arms.py 6584 bytes blob 50032405efbb7dac0be28215ca229b2e5fdd8e5f`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_arms.py -q -p no:cacheprovider
```

Expected: the run stops at collection with `ModuleNotFoundError: No module named
'scripts.first_screen_arms'` and ends with `1 error in`. Then:

```text
python -m ruff check --no-cache tests/scripts/test_first_screen_arms.py
```

Expected: `All checks passed!`. Commit:

```text
git add tests/scripts/test_first_screen_arms.py
git commit -m "test(screen): pin the first screen's four detectors"
```

Expected: `1 file changed, 179 insertions(+)` under the `[first-screen ...]` line.

File: `tests/scripts/test_first_screen_arms.py`

```python
"""The first screen's four detectors on synthetic sessions (tasks/first-screen-2026-09-25.md, P7).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort (Decision 20).
"""

from __future__ import annotations

import importlib
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone

import pytest

from scripts.first_screen_data import MinuteBar
from scripts.first_screen_features import Norms, Session, features_of

arms = importlib.import_module("scripts.first_screen_arms")

START = datetime(2026, 7, 19, 22, 0, tzinfo=timezone.utc)


def _bar(minute, o, h, lo, c, volume=1.0, delta=0.0):
    return MinuteBar(START + timedelta(minutes=minute), "GCZ6", o, h, lo, c, volume, delta)


def _flat(minutes, price, volume=1.0):
    return {m: _bar(m, price, price, price, price, volume) for m in minutes}


def _norms(d15=50.0, d60=100.0, r60=1.0, rng60=1.0, p90_d15=100.0):
    median = {"d15": [d15] * 46, "d60": [d60] * 46, "r60": [r60] * 46, "rng60": [rng60] * 46}
    p90 = {"d15": [p90_d15] * 46, "d60": [None] * 46, "r60": [None] * 46, "rng60": [None] * 46}
    return Norms(median, p90)


def _session(day, bars_by_minute):
    grid = [None] * 1380
    for minute, bar in bars_by_minute.items():
        grid[minute] = bar
    return Session(day, "GCZ6", START, tuple(grid))


def _ctx(bars_by_minute, norms, prior=None):
    session = _session(date(2026, 7, 20), bars_by_minute)
    before = None if prior is None else _session(date(2026, 7, 17), prior)
    return arms.Context(session, features_of(session), norms, before, 930, 0.1, 9.0)


def _flip(bars_by_minute):
    """The session turned over about 100: its mirror, lifted back to positive prices."""
    return {
        m: replace(
            bar,
            open=200.0 - bar.open,
            high=200.0 - bar.low,
            low=200.0 - bar.high,
            close=200.0 - bar.close,
            delta=-bar.delta,
        )
        for m, bar in bars_by_minute.items()
    }


def _spoil(bars_by_minute, start):
    spoiled = dict(bars_by_minute)
    for m in range(start, min(start + 60, 1380)):
        spoiled[m] = _bar(m, 100.0, 200.0, 0.0, 100.0, 1000.0, 1000.0)
    return spoiled


def _f1_bars():
    bars = _flat(range(480), 101.0)
    bars[480] = _bar(480, 101.0, 101.0, 99.5, 100.0)
    for m in range(481, 601):
        close = 100.0 + 0.1 * (m - 480)
        delta = 10.0 if m <= 540 else 20.0
        bars[m] = _bar(m, close - 0.1, close, close - 0.1, close, 20.0, delta)
    bars.update(_flat(range(601, 675), 111.5))
    bars[675] = _bar(675, 111.5, 111.6, 109.5, 109.6, 100.0, -50.0)
    return bars


def _f4_bars():
    bars = _flat(range(600), 100.0)
    for m in range(600, 610):
        o = 100.0 + 0.5 * (m - 600)
        bars[m] = _bar(m, o, o + 0.5, o, o + 0.5, 20.0, 20.0)
    bars.update(_flat(range(610, 651), 105.0))
    bars[635] = _bar(635, 105.0, 105.2, 105.0, 105.0)
    bars[646] = _bar(646, 105.0, 105.25, 105.0, 105.0)
    return bars


def _a4_bars(o=100.0, h=102.0, lo=99.9, c=101.9, delta=-10.0, flat=100.0):
    bars = _flat(range(990), flat)
    bars[990] = _bar(990, o, h, lo, c, 100.0, delta)
    return bars


def _a5_bars():
    bars = _flat(range(900), 100.0, volume=10.0)
    for m in range(900, 960):
        o = 100.0 + 0.1 * (m - 900)
        bars[m] = _bar(m, o, o + 0.1, o, o + 0.1, 20.0, 10.0)
    for m in range(960, 970):
        o = 105.9 - 0.1 * (m - 960)
        bars[m] = _bar(m, o, o, o - 0.1, o - 0.1, 20.0, -20.0)
    for m in range(970, 975):
        o = 105.0 + 0.1 * (m - 970)
        bars[m] = _bar(m, o, o + 0.1, o, o + 0.1, 20.0, 10.0)
    return bars


def test_f1_fires_short_after_a_paid_less_extension_and_a_pause():
    firings = arms.detect_f1(_ctx(_f1_bars(), _norms()))
    assert [(f.arm, f.side, f.trigger_end, f.key) for f in firings] == [("F1", "SHORT", 690, 600)]
    assert (firings[0].stop_level, firings[0].target) == pytest.approx((112.1, 99.5))


def test_f1_needs_the_extension(monkeypatch):
    monkeypatch.setattr(arms, "F1_K", 40.0)
    assert arms.detect_f1(_ctx(_f1_bars(), _norms())) == []


def test_f1_needs_the_second_half_to_pay_less():
    bars = _f1_bars()
    for m in range(481, 601):
        bars[m] = replace(bars[m], delta=20.0 if m <= 540 else 10.0)
    assert arms.detect_f1(_ctx(bars, _norms())) == []


def test_f1_needs_the_pause():
    bars = _f1_bars()
    bars[630] = _bar(630, 111.5, 111.9, 110.4, 111.5)
    assert arms.detect_f1(_ctx(bars, _norms())) == []


def test_f1_needs_sellers_hitting_bids_on_the_trigger_candle():
    bars = _f1_bars()
    bars[675] = replace(bars[675], delta=50.0)
    assert arms.detect_f1(_ctx(bars, _norms())) == []


def test_f1_is_cancelled_by_a_higher_high_before_the_trigger_closes():
    bars = _f1_bars()
    bars[665] = _bar(665, 111.5, 112.5, 111.5, 111.5)
    assert arms.detect_f1(_ctx(bars, _norms())) == []


def test_f4_fires_short_on_the_first_lower_high_after_the_flow_ends():
    firings = arms.detect_f4(_ctx(_f4_bars(), _norms(d15=20.0)))
    assert [(f.arm, f.side, f.trigger_end, f.key) for f in firings] == [("F4", "SHORT", 645, 605)]
    assert (firings[0].stop_level, firings[0].target) == pytest.approx((105.3, 105.0 - 5.0 / 3))


def test_f4_ends_the_episode_when_the_flow_falls_below_its_median():
    bars = _f4_bars()
    for m in range(610, 651):
        bars[m] = replace(bars[m], delta=1.0)
    firings = arms.detect_f4(_ctx(bars, _norms(d15=20.0)))
    assert [(f.side, f.trigger_end, f.key) for f in firings] == [("SHORT", 645, 605)]


def test_f4_is_cancelled_by_a_new_episode_before_the_trigger_closes():
    bars = _f4_bars()
    for m in range(640, 645):
        bars[m] = _bar(m, 105.1, 105.1, 105.1, 105.1, 30.0, 30.0)
    assert arms.detect_f4(_ctx(bars, _norms(d15=20.0))) == []


def test_a4_fires_long_on_a_buyer_candle_paid_against_at_a_level():
    firings = arms.detect_a4(_ctx(_a4_bars(), _norms()))
    assert [(f.side, f.trigger_end, f.key, f.target) for f in firings] == [("LONG", 1005, 990, None)]
    assert firings[0].stop_level == pytest.approx(99.8)


def test_a4_mirror_fires_short_on_a_seller_candle_paid_against():
    bars = _a4_bars(o=100.0, h=100.1, lo=98.0, c=98.1, delta=10.0)
    firings = arms.detect_a4(_ctx(bars, _norms()))
    assert [(f.side, f.trigger_end, f.key) for f in firings] == [("SHORT", 1005, 990)]
    assert firings[0].stop_level == pytest.approx(100.2)


def test_a4_fires_on_a_defended_low():
    firings = arms.detect_a4(_ctx(_a4_bars(o=101.6, h=102.0, lo=100.0, c=101.9), _norms()))
    assert [(f.side, f.trigger_end, f.key) for f in firings] == [("LONG", 1005, 990)]
    assert firings[0].stop_level == pytest.approx(99.9)


@pytest.mark.parametrize(("delta", "flat"), [(10.0, 100.0), (-10.0, 97.0)])
def test_a4_needs_flow_against_and_a_level_within_reach(delta, flat):
    assert arms.detect_a4(_ctx(_a4_bars(delta=delta, flat=flat), _norms())) == []


@pytest.mark.parametrize(
    ("candle", "prior_price", "side", "stop"),
    [
        ((100.0, 102.0, 99.9, 101.9, -10.0), 99.0, "LONG", 99.8),
        ((100.0, 100.1, 98.0, 98.1, 10.0), 101.0, "SHORT", 100.2),
    ],
)
def test_a4_reaches_the_prior_sessions_extremes_on_both_sides(candle, prior_price, side, stop):
    o, h, lo, c, delta = candle
    bars = _a4_bars(o=o, h=h, lo=lo, c=c, delta=delta, flat=97.0 if side == "LONG" else 103.0)
    firings = arms.detect_a4(_ctx(bars, _norms(), prior=_flat(range(10), prior_price)))
    assert [(f.side, f.trigger_end, f.key) for f in firings] == [(side, 1005, 990)]
    assert firings[0].stop_level == pytest.approx(stop)
    assert arms.detect_a4(_ctx(bars, _norms())) == []


def test_a5_fires_long_on_an_absorbed_dip_in_an_up_hour():
    firings = arms.detect_a5(_ctx(_a5_bars(), _norms()))
    assert [(f.side, f.trigger_end, f.key, f.target) for f in firings] == [("LONG", 975, 959, None)]
    assert firings[0].stop_level == pytest.approx(104.8)


@pytest.mark.parametrize("norm_values", [{"r60": 7.0}, {"d15": 250.0}])
def test_a5_needs_the_trend_and_a_pullback_of_size(norm_values):
    assert arms.detect_a5(_ctx(_a5_bars(), _norms(**norm_values))) == []


def test_a5_reads_the_trend_at_the_pullback_high():
    firings = arms.detect_a5(_ctx(_a5_bars(), _norms(r60=5.0)))
    assert [(f.side, f.trigger_end, f.key) for f in firings] == [("LONG", 975, 959)]


def test_a5_fires_once_per_pullback_high():
    bars = _a5_bars()
    for m in range(975, 980):
        o = 105.4 - 0.1 * (m - 975)
        bars[m] = _bar(m, o, o, o - 0.1, o - 0.1, 20.0, -20.0)
    for m in range(980, 985):
        o = 104.9 + 0.1 * (m - 980)
        bars[m] = _bar(m, o, o + 0.1, o, o + 0.1, 20.0, 10.0)
    firings = arms.detect_a5(_ctx(bars, _norms()))
    assert [(f.trigger_end, f.key) for f in firings] == [(975, 959)]


@pytest.mark.parametrize(
    ("arm", "make_bars", "norm_values"),
    [
        ("F1", _f1_bars, {}),
        ("F4", _f4_bars, {"d15": 20.0}),
        ("A4", _a4_bars, {}),
        ("A5", _a5_bars, {}),
    ],
)
def test_a_firing_survives_any_change_from_its_trigger_end(arm, make_bars, norm_values):
    detect = arms.DETECTORS[arm]
    (firing,) = detect(_ctx(make_bars(), _norms(**norm_values)))
    spoiled = _spoil(make_bars(), firing.trigger_end)
    assert firing in detect(_ctx(spoiled, _norms(**norm_values)))


@pytest.mark.parametrize(
    ("arm", "make_bars", "norm_values"),
    [
        ("F1", _f1_bars, {}),
        ("F4", _f4_bars, {"d15": 20.0}),
        ("A4", _a4_bars, {}),
        ("A5", _a5_bars, {}),
    ],
)
def test_the_flipped_session_fires_the_other_side_at_the_flipped_levels(
    arm, make_bars, norm_values
):
    detect = arms.DETECTORS[arm]
    (firing,) = detect(_ctx(make_bars(), _norms(**norm_values)))
    (flipped,) = detect(_ctx(_flip(make_bars()), _norms(**norm_values)))
    side = {"LONG": "SHORT", "SHORT": "LONG"}[firing.side]
    assert (flipped.side, flipped.trigger_end, flipped.key) == (side, firing.trigger_end, firing.key)
    assert flipped.stop_level == pytest.approx(200.0 - firing.stop_level)
    target = None if firing.target is None else pytest.approx(200.0 - firing.target)
    assert flipped.target == target
```

**Step 3.2 (green).** Write `scripts/first_screen_arms.py` from its block below:

```text
python first_screen_extract.py scripts/first_screen_arms.py
```

Expected: `scripts/first_screen_arms.py 9198 bytes blob 68b3af9c682b9e0383d23804461f9372f399535e`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_arms.py -q -p no:cacheprovider
```

Expected: `18 passed`. Then:

```text
python -m ruff check --no-cache scripts/first_screen_arms.py tests/scripts/test_first_screen_arms.py
```

Expected: `All checks passed!`. Commit:

```text
git add scripts/first_screen_arms.py
git commit -m "feat(screen): detect the first screen's four arms"
```

Expected: `1 file changed, 266 insertions(+)` under the `[first-screen ...]` line.

File: `scripts/first_screen_arms.py`

```python
"""The four detectors of the first edge screen (P7 of ``tasks/first-screen-2026-09-25.md``).

Each detector is written for one side and run again on the mirrored session, so both sides are the
same rule (P3). A firing reads no bar at or after its trigger end.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace

from scripts.first_screen_data import MinuteBar
from scripts.first_screen_features import (
    SLOT_MINUTES,
    Features,
    Grid,
    Norms,
    Session,
    candle,
    features_of,
    flow,
    mirror,
    references,
    shape,
    trend_side,
)

F1_K = 3.0
LEVEL_REACH_T3 = 0.25
A4_SHAPES = ("BUYERS_IN_CONTROL", "BUYERS_DEFENDED_LOW")
OTHER = {"LONG": "SHORT", "SHORT": "LONG"}


@dataclass(frozen=True)
class Firing:
    """One trigger; ``target`` is a price level, or None for 2 R."""

    arm: str
    side: str
    trigger_end: int
    stop_level: float
    target: float | None
    key: int


@dataclass(frozen=True)
class Context:
    """Everything a detector may read for one session."""

    session: Session
    features: Features
    norms: Norms
    prior: Session | None
    cash_open: int
    tick: float
    t3: float


def mirrored(ctx: Context) -> Context:
    session = mirror(ctx.session)
    prior = None if ctx.prior is None else mirror(ctx.prior)
    return replace(ctx, session=session, features=features_of(session), prior=prior)


def _present(bars: Grid, start: int, end: int) -> list[tuple[int, MinuteBar]]:
    """The present bars of minutes ``[start, end)``, clipped to the session."""
    return [(m, bars[m]) for m in range(max(start, 0), min(end, len(bars))) if bars[m] is not None]


def _median(ctx: Context, metric: str, minute: int) -> float | None:
    return ctx.norms.median[metric][minute // SLOT_MINUTES]


def _near_level(ctx: Context, t0: int, low: float, close: float) -> bool:
    """A reference known at ``t0``, below ``close`` and within 0.25 T3 of ``low`` (P7)."""
    return any(
        level < close and abs(low - level) <= LEVEL_REACH_T3 * ctx.t3
        for level in references(ctx.session, ctx.prior, t0, ctx.cash_open)
    )


def _f1_origin(bars: Grid, x: int) -> int | None:
    """The minute of the lowest low of ``[x - 240, x - 120]`` when nothing after it goes lower."""
    lows = _present(bars, x - 240, x - 119)
    if not lows:
        return None
    o, origin = min(lows, key=lambda item: (item[1].low, item[0]))
    if any(bar.low < origin.low for _, bar in _present(bars, o + 1, x + 1)):
        return None
    return o


def _sigma(bars: Grid, x: int) -> float | None:
    """The hourly standard deviation of one-minute close changes over ``(x - 240, x]``."""
    changes = [
        bars[m].close - bars[m - 1].close
        for m in range(x - 239, x + 1)
        if bars[m] is not None and bars[m - 1] is not None
    ]
    if len(changes) < 2:
        return None
    return statistics.pstdev(changes) * math.sqrt(60)


def _paid_less(bars: Grid, o: int, x: int) -> bool:
    """The second half of the move bought with more delta per point than the first (P7)."""
    mid = (o + x) // 2
    middle = bars[mid]
    if middle is None:
        return False
    first = sum(bar.delta for _, bar in _present(bars, o + 1, mid + 1))
    second = sum(bar.delta for _, bar in _present(bars, mid + 1, x + 1))
    gained = middle.close - bars[o].low
    rest = bars[x].high - middle.close
    return first > 0 and second > 0 and rest * first < gained * second


def _paused(ctx: Context, minute: int) -> bool:
    """A narrow hour whose delta is small or disagrees with its move, read at ``minute``."""
    if minute >= len(ctx.session.bars):
        return False
    feats = ctx.features
    rng, delta, ret = feats.rng60[minute], feats.d60[minute], feats.r60[minute]
    rng_norm, delta_norm = _median(ctx, "rng60", minute), _median(ctx, "d60", minute)
    if rng is None or delta is None or ret is None or rng_norm is None or delta_norm is None:
        return False
    return rng < rng_norm and (abs(delta) <= delta_norm or delta * ret <= 0)


def _f1_trigger(bars: Grid, x: int) -> int | None:
    """The first 15-minute candle in ``[x + 61, x + 105]`` held by sellers who also hit bids."""
    for s in range((x + 61 + 14) // 15 * 15, x + 106, 15):
        c = candle(bars, s, 15)
        if c is not None and shape(c) == "SELLERS_IN_CONTROL" and flow(c, "SHORT") == "WITH":
            return s
    return None


def _f1(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
    for x in range(240, len(bars)):
        top = bars[x]
        if top is None or any(bar.high >= top.high for _, bar in _present(bars, x - 120, x)):
            continue
        o = _f1_origin(bars, x)
        if o is None:
            continue
        sigma = _sigma(bars, x)
        if sigma is None or top.high - bars[o].low < F1_K * sigma:
            continue
        if not _paid_less(bars, o, x) or not _paused(ctx, x + 60):
            continue
        s = _f1_trigger(bars, x)
        if s is None or any(bar.high > top.high for _, bar in _present(bars, x + 1, s + 15)):
            continue
        yield Firing("F1", "SHORT", s + 15, top.high + ctx.tick, bars[o].low, x)


def _f4_starts(ctx: Context, m: int) -> bool:
    d15, r15 = ctx.features.d15[m], ctx.features.r15[m]
    p90 = ctx.norms.p90["d15"][m // SLOT_MINUTES]
    return d15 is not None and r15 is not None and p90 is not None and d15 > p90 and r15 > 0


def _f4_ends(ctx: Context, m: int) -> bool:
    d15, median = ctx.features.d15[m], _median(ctx, "d15", m)
    return d15 is not None and (d15 <= 0 or (median is not None and d15 < median))


def _f4_trigger(bars: Grid, e: int) -> int | None:
    """The first 5-minute candle in ``[e + 15, e + 55]`` whose high is below the one before it."""
    for s in range((e + 15 + 4) // 5 * 5, e + 56, 5):
        now, before = candle(bars, s, 5), candle(bars, s - 5, 5)
        if now is not None and before is not None and now.high < before.high:
            return s
    return None


def _f4(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
    m = 0
    while m < len(bars):
        if not _f4_starts(ctx, m):
            m += 1
            continue
        b = m
        e = next((n for n in range(b + 1, len(bars)) if _f4_ends(ctx, n)), None)
        if e is None:
            return
        m = e
        s = _f4_trigger(bars, e)
        if s is None or any(_f4_starts(ctx, n) for n in range(e, min(s + 5, len(bars)))):
            continue
        top = max(bar.high for _, bar in _present(bars, b, e))
        move = top - bars[b - 14].open
        stop = max(bar.high for _, bar in _present(bars, b, s + 5))
        yield Firing("F4", "SHORT", s + 5, stop + ctx.tick, top - move / 3, b)


def _a4(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
    for s in range(0, len(bars), 15):
        c = candle(bars, s, 15)
        if c is None or shape(c) not in A4_SHAPES or flow(c, "LONG") != "AGAINST":
            continue
        if _near_level(ctx, s, c.low, c.close):
            yield Firing("A4", "LONG", s + 15, c.low - ctx.tick, None, s)


def _a5(ctx: Context) -> Iterator[Firing]:
    bars = ctx.session.bars
    fired: set[int] = set()
    for s in range(5, len(bars), 5):
        now, before = candle(bars, s, 5), candle(bars, s - 5, 5)
        if now is None or before is None:
            continue
        if not (now.delta > 0 and now.close > now.open and before.delta < 0):
            continue
        highs = _present(bars, s - 60, s)
        if not highs:
            continue
        p, _ = max(highs, key=lambda item: item[1].high)
        if not (5 <= s - p <= 30) or p in fired:
            continue
        if trend_side(ctx.features, ctx.norms, p) != "LONG":
            continue
        pullback = sum(bar.delta for _, bar in _present(bars, p + 1, s))
        size = _median(ctx, "d15", s)
        if size is None or pullback >= 0 or abs(pullback) < size:
            continue
        low = min(bar.low for _, bar in _present(bars, p + 1, s + 5))
        if _near_level(ctx, p + 1, low, now.close):
            fired.add(p)
            yield Firing("A5", "LONG", s + 5, low - ctx.tick, None, p)


def _both_sides(core: Callable[[Context], Iterator[Firing]], ctx: Context) -> list[Firing]:
    """``core`` on the session and on its mirror, the mirror's side and levels turned back."""
    firings = list(core(ctx))
    for firing in core(mirrored(ctx)):
        target = None if firing.target is None else -firing.target
        firings.append(
            replace(firing, side=OTHER[firing.side], stop_level=-firing.stop_level, target=target)
        )
    return sorted(firings, key=lambda f: (f.trigger_end, f.side, f.key))


def detect_f1(ctx: Context) -> list[Firing]:
    return _both_sides(_f1, ctx)


def detect_f4(ctx: Context) -> list[Firing]:
    return _both_sides(_f4, ctx)


def detect_a4(ctx: Context) -> list[Firing]:
    return _both_sides(_a4, ctx)


def detect_a5(ctx: Context) -> list[Firing]:
    return _both_sides(_a5, ctx)


DETECTORS = {"F1": detect_f1, "F4": detect_f4, "A4": detect_a4, "A5": detect_a5}
```

### Phase 4: scoring

**Step 4.1 (red).** Write `tests/scripts/test_first_screen_scoring.py` from its block below:

```text
python first_screen_extract.py tests/scripts/test_first_screen_scoring.py
```

Expected: `tests/scripts/test_first_screen_scoring.py 8606 bytes blob 9c2076670a44f029a74d95d19714b1a603885111`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_scoring.py -q -p no:cacheprovider
```

Expected: the run stops at collection with `ModuleNotFoundError: No module named
'scripts.first_screen_scoring'` and ends with `1 error in`. Then:

```text
python -m ruff check --no-cache tests/scripts/test_first_screen_scoring.py
```

Expected: `All checks passed!`. Commit:

```text
git add tests/scripts/test_first_screen_scoring.py
git commit -m "test(screen): pin the first screen's scoring and controls"
```

Expected: `1 file changed, 218 insertions(+)` under the `[first-screen ...]` line.

File: `tests/scripts/test_first_screen_scoring.py`

```python
"""The first screen's entry, race, overlap rule and controls (tasks/first-screen-2026-09-25.md).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort (Decision 20).
"""

from __future__ import annotations

import importlib
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone

import pytest

from booksmart.products.registry import get_product
from scripts.first_screen_arms import Context, Firing
from scripts.first_screen_data import PULL_END, MinuteBar
from scripts.first_screen_features import Features, Norms, Session, features_of

scoring = importlib.import_module("scripts.first_screen_scoring")

HOURS = get_product("GC").market_hours
OPEN = datetime(2026, 7, 20, 13, 30, tzinfo=timezone.utc)
START = datetime(2026, 7, 19, 22, 0, tzinfo=timezone.utc)
X_DAY, Y_DAY = date(2026, 7, 20), date(2026, 7, 21)
FLAT = (100.0, 100.5, 99.5, 100.0)
DRIFT = (100.0, 100.5, 99.5, 100.5)


def _bar(at, o=100.0, h=100.0, lo=100.0, c=100.0, instrument="GCZ6"):
    return MinuteBar(at, instrument, o, h, lo, c, 1.0, 0.0)


def _tape(start, minutes, missing=()):
    skipped = set(missing)
    bars = [_bar(start + timedelta(minutes=m)) for m in range(minutes) if m not in skipped]
    return scoring.tapes_of(bars)["GCZ6"]


def _window(*prices):
    return [_bar(OPEN + timedelta(minutes=m), *ohlc) for m, ohlc in enumerate(prices)]


def _session(bars_by_minute):
    grid = [None] * 1380
    for minute, bar in bars_by_minute.items():
        grid[minute] = bar
    return Session(X_DAY, "GCZ6", START, tuple(grid))


def _flat_session(missing=()):
    skipped = set(missing)
    bars = {m: _bar(START + timedelta(minutes=m)) for m in range(1380) if m not in skipped}
    return _session(bars)


def _context(session, features=None, norms=None):
    if features is None:
        features = features_of(session)
    return Context(session, features, norms, None, 930, 0.1, 9.0)


def _session_tapes(session):
    return scoring.tapes_of([bar for bar in session.bars if bar is not None])


def _trade(entry_minute, exit_minute, side="LONG", arm="A4"):
    return scoring.Trade(
        arm=arm,
        product="GC",
        day=X_DAY,
        side=side,
        key=0,
        entry_at=START + timedelta(minutes=840 + entry_minute),
        minute=840 + entry_minute,
        d=1.0,
        reach=2.0,
        kind="TIMEOUT",
        gross=0.0,
        net=0.0,
        exit_at=START + timedelta(minutes=840 + exit_minute),
    )


def _race_tape(instrument, low, high):
    bars = [
        _bar(OPEN + timedelta(minutes=m), 100.0, high, low, 100.0, instrument) for m in range(40)
    ]
    return scoring.tapes_of(bars)[instrument]


def _candidates(day, contract, trend=None):
    return [scoring.Candidate(day, 840 + i, contract, i, trend) for i in range(20)]


TAPES = {"UP": _race_tape("UP", 100.0, 103.0), "DN": _race_tape("DN", 98.5, 100.0)}


def test_geometry_floors_the_stop_at_two_thirds_of_t3():
    assert scoring.geometry("LONG", 100.0, 99.8, None, 9.0) == pytest.approx((6.0, 12.0))
    assert scoring.geometry("SHORT", 111.5, 112.1, 99.5, 9.0) == pytest.approx((6.0, 12.0))
    assert scoring.geometry("LONG", 100.0, 90.0, None, 9.0) == pytest.approx((10.0, 20.0))


def test_geometry_drops_a_stop_through_and_a_target_already_reached():
    assert scoring.geometry("LONG", 99.8, 99.8, None, 9.0) == "stop through"
    assert scoring.geometry("SHORT", 112.2, 112.1, None, 9.0) == "stop through"
    assert scoring.geometry("SHORT", 99.4, 112.1, 99.5, 9.0) == "target reached"


@pytest.mark.parametrize(("missing", "length", "complete"), [(16, 100, False), (15, 225, True)])
def test_window_is_cut_before_more_than_fifteen_open_minutes_without_a_bar(
    missing, length, complete
):
    tape = _tape(OPEN, 240, missing=range(100, 100 + missing))
    window, is_complete = scoring.forward_window(tape, 0, HOURS)
    assert (len(window), is_complete) == (length, complete)


@pytest.mark.parametrize(
    ("minutes", "length", "complete"), [(224, 224, False), (225, 225, True), (300, 240, True)]
)
def test_window_holds_240_minutes_and_is_incomplete_when_its_tape_stops_early(
    minutes, length, complete
):
    window, is_complete = scoring.forward_window(_tape(OPEN, minutes), 0, HOURS)
    assert (len(window), is_complete) == (length, complete)


def test_window_crosses_the_daily_break_on_the_same_contract():
    tape = _tape(datetime(2026, 7, 20, 20, 0, tzinfo=timezone.utc), 240, missing=range(60, 120))
    window, complete = scoring.forward_window(tape, 0, HOURS)
    assert (len(window), complete) == (180, True)


def test_window_ending_after_the_pull_end_is_incomplete():
    late = _tape(PULL_END - timedelta(minutes=100), 240)
    on_time = _tape(PULL_END - timedelta(minutes=240), 240)
    assert scoring.forward_window(late, 0, HOURS)[1] is False
    assert scoring.forward_window(on_time, 0, HOURS)[1] is True


@pytest.mark.parametrize(
    ("side", "prices", "kind", "gross", "exit_minute"),
    [
        ("LONG", [FLAT, (100.0, 102.0, 99.5, 101.0)], "TARGET", 2.0, 1),
        ("LONG", [FLAT, (100.0, 100.5, 99.0, 99.5)], "STOP", -1.0, 1),
        ("LONG", [(100.0, 102.0, 99.0, 100.0)], "AMBIGUOUS", -1.0, 0),
        ("LONG", [FLAT, DRIFT], "TIMEOUT", 0.5, 1),
        ("SHORT", [FLAT, DRIFT], "TIMEOUT", -0.5, 1),
    ],
)
def test_bracket_scores_each_way_a_race_can_end(side, prices, kind, gross, exit_minute):
    outcome = scoring.bracket(side, 100.0, 1.0, 2.0, _window(*prices), True)
    assert (outcome.kind, outcome.exit_at) == (kind, OPEN + timedelta(minutes=exit_minute))
    assert outcome.gross == pytest.approx(gross)


@pytest.mark.parametrize(
    ("reach", "touch", "kind", "gross"),
    [
        (3.0, (100.0, 103.5, 99.5, 101.0), "TARGET", 3.0),
        (3.0, (100.0, 100.5, 98.5, 99.5), "STOP", -1.0),
    ],
)
def test_bracket_exits_at_the_touch_and_scores_a_level_at_its_reach(reach, touch, kind, gross):
    outcome = scoring.bracket("LONG", 100.0, 1.0, reach, _window(FLAT, touch, FLAT), True)
    assert (outcome.kind, outcome.exit_at) == (kind, OPEN + timedelta(minutes=1))
    assert outcome.gross == pytest.approx(gross)


def test_bracket_is_unscorable_when_an_incomplete_window_touched_nothing():
    assert scoring.bracket("LONG", 100.0, 1.0, 2.0, _window(FLAT), False) is None


def test_net_r_charges_two_ticks_over_the_stop_distance():
    assert scoring.net_r(2.0, 0.1, 6.0) == pytest.approx(59 / 30)


def test_entry_is_the_open_of_the_first_bar_within_five_minutes_of_the_trigger():
    session = _flat_session(missing=(600, 601))
    firing = Firing("A4", "LONG", 600, 99.0, None, 585)
    trade = scoring.score_firing(firing, _context(session), _session_tapes(session), HOURS, "GC")
    assert (trade.minute, trade.entry_at) == (602, START + timedelta(minutes=602))
    assert trade.kind == "TIMEOUT"
    assert (trade.d, trade.reach, trade.net) == pytest.approx((6.0, 12.0, -1 / 30))


@pytest.mark.parametrize("trigger_end", [600, 1380])
def test_a_firing_with_no_bar_in_its_entry_minutes_is_dropped(trigger_end):
    session = _flat_session(missing=range(600, 606))
    firing = Firing("A4", "LONG", trigger_end, 99.0, None, 585)
    dropped = scoring.score_firing(firing, _context(session), _session_tapes(session), HOURS, "GC")
    assert dropped == "no entry bar"


def test_one_trade_at_a_time_across_both_sides():
    first, blocked, later = _trade(0, 30), _trade(30, 60, side="SHORT"), _trade(31, 50)
    assert scoring.take_non_overlapping([later, blocked, first]) == [first, later]


def test_pool_reads_the_trend_at_the_minute_before_each_bar():
    bars = {m: _bar(START + timedelta(minutes=m)) for m in (99, 100, 101)}
    series = [None] * 1380
    series[100] = 1.0
    features = Features(series, series, series, series, series)
    norms = Norms({"r60": [0.0] * 46, "d60": [0.0] * 46}, {})
    tapes = scoring.tapes_of(list(bars.values()))
    pool = scoring.build_pool([_context(_session(bars), features, norms)], tapes)
    assert [(c.minute, c.trend) for c in pool[3]] == [(99, None), (100, None), (101, "LONG")]
    assert [tapes["GCZ6"].bars[c.index] for c in pool[3]] == list(bars.values())


def test_control_is_drawn_only_from_other_sessions():
    pool = {28: _candidates(X_DAY, "UP") + _candidates(Y_DAY, "DN")}
    assert scoring.control_r(_trade(0, 30), pool, TAPES, HOURS, 0.1) == pytest.approx(-1.2)


def test_control_races_the_trades_own_target_distance():
    pool = {28: _candidates(Y_DAY, "UP")}
    trade = replace(_trade(0, 30), reach=2.5)
    assert scoring.control_r(trade, pool, TAPES, HOURS, 0.1) == pytest.approx(2.3)


def test_a5_control_keeps_only_bars_whose_trend_is_the_trades_side():
    pool = {28: _candidates(Y_DAY, "UP", trend="LONG") + _candidates(Y_DAY, "DN", trend="SHORT")}
    a5 = scoring.control_r(_trade(0, 30, arm="A5"), pool, TAPES, HOURS, 0.1)
    a4 = scoring.control_r(_trade(0, 30), pool, TAPES, HOURS, 0.1)
    assert a5 == pytest.approx(1.8)
    assert a4 < a5


def test_a_trade_without_a_scorable_control_is_dropped():
    trades = [_trade(0, 30)]
    none_left = scoring.with_controls(trades, {28: _candidates(X_DAY, "UP")}, TAPES, HOURS, 0.1)
    assert none_left == ([], 1)
    kept, dropped = scoring.with_controls(trades, {28: _candidates(Y_DAY, "DN")}, TAPES, HOURS, 0.1)
    assert (len(kept), dropped) == (1, 0)
    assert kept[0].control == pytest.approx(-1.2)
```

**Step 4.2 (green).** Write `scripts/first_screen_scoring.py` from its block below:

```text
python first_screen_extract.py scripts/first_screen_scoring.py
```

Expected: `scripts/first_screen_scoring.py 8843 bytes blob 78e2544708266bc63828a6edcf62b2c4e4b7bfad`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_scoring.py -q -p no:cacheprovider
```

Expected: `24 passed`. Then:

```text
python -m ruff check --no-cache scripts/first_screen_scoring.py tests/scripts/test_first_screen_scoring.py
```

Expected: `All checks passed!`. Commit:

```text
git add scripts/first_screen_scoring.py
git commit -m "feat(screen): score the first screen's trades and controls"
```

Expected: `1 file changed, 255 insertions(+)` under the `[first-screen ...]` line.

File: `scripts/first_screen_scoring.py`

```python
"""Entry, geometry, the forward race, one trade at a time and the paired controls.

The rules are P8 to P10 of the CONTRACT in ``tasks/first-screen-2026-09-25.md``. Every price here
is a real price: a firing found on the mirrored session has already been turned back.
"""

from __future__ import annotations

import random
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from statistics import fmean
from typing import NamedTuple

from booksmart.products.base import MarketHoursSpec
from booksmart.research.signal_outcomes import TargetVerdict, score_constructed
from scripts.first_screen_arms import Context, Firing
from scripts.first_screen_data import MAX_HOLE, PULL_END, SESSION_MINUTES, MinuteBar
from scripts.first_screen_features import SLOT_MINUTES, Session, trend_side
from scripts.score_state_expectancy import COST_TICKS

MINUTE = timedelta(minutes=1)
HORIZON = timedelta(minutes=240)
ENTRY_SLACK = 5
STOP_FLOOR_T3 = 2 / 3
TARGET_R = 2.0
CONTROL_DRAWS = 20


@dataclass(frozen=True)
class Tape:
    """One contract's bars in time order, with their stamps for bisection."""

    bars: list[MinuteBar]
    stamps: list[datetime]


class Outcome(NamedTuple):
    kind: str
    gross: float
    exit_at: datetime


@dataclass(frozen=True)
class Trade:
    arm: str
    product: str
    day: date
    side: str
    key: int
    entry_at: datetime
    minute: int
    d: float
    reach: float
    kind: str
    gross: float
    net: float
    exit_at: datetime
    control: float | None = None

    @property
    def slot(self) -> int:
        return self.minute // SLOT_MINUTES


@dataclass(frozen=True, slots=True)
class Candidate:
    """One bar a control may enter at, with the 1h trend at the minute before it."""

    day: date
    minute: int
    contract: str
    index: int
    trend: str | None


Pool = dict[int, list[Candidate]]


def tapes_of(bars: list[MinuteBar]) -> dict[str, Tape]:
    grouped: dict[str, list[MinuteBar]] = defaultdict(list)
    for bar in bars:
        grouped[bar.instrument].append(bar)
    tapes = {}
    for name, series in grouped.items():
        series.sort(key=lambda bar: bar.at)
        tapes[name] = Tape(series, [bar.at for bar in series])
    return tapes


def entry_bar(session: Session, trigger_end: int) -> tuple[int, MinuteBar] | None:
    """The first bar of ``[trigger_end, trigger_end + 5]`` inside the session (P8)."""
    for minute in range(trigger_end, min(trigger_end + ENTRY_SLACK + 1, SESSION_MINUTES)):
        bar = session.bars[minute]
        if bar is not None:
            return minute, bar
    return None


def geometry(
    side: str, entry: float, stop_level: float, target: float | None, t3: float
) -> tuple[float, float] | str:
    """The stop and target distances in points, or the reason the firing is dropped (P8)."""
    sign = 1.0 if side == "LONG" else -1.0
    risk = sign * (entry - stop_level)
    if risk <= 0:
        return "stop through"
    d = max(risk, STOP_FLOOR_T3 * t3)
    reach = TARGET_R * d if target is None else sign * (target - entry)
    if reach <= 0:
        return "target reached"
    return d, reach


def _hole(last: datetime, following: datetime, hours: MarketHoursSpec) -> bool:
    """More than 15 open minutes with no bar strictly between ``last`` and ``following``."""
    missing = (following - last) // MINUTE - 1
    if missing <= MAX_HOLE:
        return False
    return sum(hours.is_open(last + k * MINUTE) for k in range(1, missing + 1)) > MAX_HOLE


def forward_window(
    tape: Tape, index: int, hours: MarketHoursSpec
) -> tuple[list[MinuteBar], bool]:
    """The bars of ``[entry, entry + 240 minutes)`` before the first hole, and completeness."""
    end = tape.stamps[index] + HORIZON
    window = [tape.bars[index]]
    for bar in tape.bars[index + 1 : bisect_left(tape.stamps, end, lo=index)]:
        if _hole(window[-1].at, bar.at, hours):
            return window, False
        window.append(bar)
    return window, end <= PULL_END and not _hole(window[-1].at, end, hours)


def bracket(
    side: str, entry: float, d: float, reach: float, window: list[MinuteBar], complete: bool
) -> Outcome | None:
    """Race the stop ``d`` away against the target ``reach`` away; None when unscorable."""
    sign = 1.0 if side == "LONG" else -1.0
    stop, target = entry - sign * d, entry + sign * reach
    score = score_constructed(side, entry, stop, [target], window, window_complete=complete)
    verdict = score.targets[0]
    if verdict is TargetVerdict.UNSCORABLE:
        return None
    if verdict is TargetVerdict.HIT_BEFORE_STOP:
        return Outcome("TARGET", reach / d, score.target_hit_at[0])
    if verdict is TargetVerdict.NEITHER:
        return Outcome("TIMEOUT", sign * (window[-1].close - entry) / d, window[-1].at)
    kind = "STOP" if verdict is TargetVerdict.STOP_FIRST else "AMBIGUOUS"
    return Outcome(kind, -1.0, score.stop_hit_at)


def net_r(gross: float, tick: float, d: float) -> float:
    """Gross R less a round trip of two ticks over the stop distance."""
    return gross - COST_TICKS * tick / d


def race(
    tape: Tape, index: int, side: str, d: float, reach: float, hours: MarketHoursSpec
) -> Outcome | None:
    """A bracket entered at the open of ``tape.bars[index]``."""
    window, complete = forward_window(tape, index, hours)
    return bracket(side, tape.bars[index].open, d, reach, window, complete)


def score_firing(
    firing: Firing, ctx: Context, tapes: dict[str, Tape], hours: MarketHoursSpec, product: str
) -> Trade | str:
    """One firing scored by P8, or the reason it was dropped."""
    found = entry_bar(ctx.session, firing.trigger_end)
    if found is None:
        return "no entry bar"
    minute, bar = found
    sized = geometry(firing.side, bar.open, firing.stop_level, firing.target, ctx.t3)
    if isinstance(sized, str):
        return sized
    d, reach = sized
    tape = tapes[ctx.session.contract]
    outcome = race(tape, bisect_left(tape.stamps, bar.at), firing.side, d, reach, hours)
    if outcome is None:
        return "unscorable"
    return Trade(
        arm=firing.arm,
        product=product,
        day=ctx.session.day,
        side=firing.side,
        key=firing.key,
        entry_at=bar.at,
        minute=minute,
        d=d,
        reach=reach,
        kind=outcome.kind,
        gross=outcome.gross,
        net=net_r(outcome.gross, ctx.tick, d),
        exit_at=outcome.exit_at,
    )


def take_non_overlapping(trades: list[Trade]) -> list[Trade]:
    """P10: in entry order, a trade is taken only after the last taken trade has exited."""
    taken: list[Trade] = []
    for trade in sorted(trades, key=lambda t: (t.entry_at, t.side, t.key)):
        if not taken or trade.entry_at > taken[-1].exit_at:
            taken.append(trade)
    return taken


def build_pool(contexts: list[Context], tapes: dict[str, Tape]) -> Pool:
    """Every bar of the given sessions by slot, in date and minute order (P9)."""
    pool: Pool = defaultdict(list)
    for ctx in sorted(contexts, key=lambda c: c.session.day):
        session = ctx.session
        stamps = tapes[session.contract].stamps
        for minute, bar in enumerate(session.bars):
            if bar is None:
                continue
            trend = trend_side(ctx.features, ctx.norms, minute - 1)
            index = bisect_left(stamps, bar.at)
            pool[minute // SLOT_MINUTES].append(
                Candidate(session.day, minute, session.contract, index, trend)
            )
    return pool


def control_r(
    trade: Trade, pool: Pool, tapes: dict[str, Tape], hours: MarketHoursSpec, tick: float
) -> float | None:
    """The mean net R of up to 20 entries in the trade's slot of other sessions (P9)."""
    candidates = [
        c
        for c in pool.get(trade.slot, [])
        if c.day != trade.day and (trade.arm != "A5" or c.trend == trade.side)
    ]
    rng = random.Random(f"{trade.arm}|{trade.product}|{trade.entry_at.isoformat()}")
    nets = []
    for c in rng.sample(candidates, min(CONTROL_DRAWS, len(candidates))):
        outcome = race(tapes[c.contract], c.index, trade.side, trade.d, trade.reach, hours)
        if outcome is not None:
            nets.append(net_r(outcome.gross, tick, trade.d))
    return fmean(nets) if nets else None


def with_controls(
    trades: list[Trade], pool: Pool, tapes: dict[str, Tape], hours: MarketHoursSpec, tick: float
) -> tuple[list[Trade], int]:
    """Each trade with its control R, and the count dropped as ``no control``."""
    kept = []
    for trade in trades:
        control = control_r(trade, pool, tapes, hours, tick)
        if control is not None:
            kept.append(replace(trade, control=control))
    return kept, len(trades) - len(kept)
```

### Phase 5: statistics, report and command line

**Step 5.1 (red).** Write `tests/scripts/test_first_screen_stats.py` from its block below:

```text
python first_screen_extract.py tests/scripts/test_first_screen_stats.py
```

Expected: `tests/scripts/test_first_screen_stats.py 10199 bytes blob ed5830b0de8b7810e7b96ab8813de94d9bd28dcd`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_stats.py -q -p no:cacheprovider
```

Expected: the run stops at collection with `ModuleNotFoundError: No module named
'scripts.first_screen'` and ends with `1 error in`. Then:

```text
python -m ruff check --no-cache tests/scripts/test_first_screen_stats.py
```

Expected: `All checks passed!`. Commit:

```text
git add tests/scripts/test_first_screen_stats.py
git commit -m "test(screen): pin the first screen's statistics and guards"
```

Expected: `1 file changed, 294 insertions(+)` under the `[first-screen ...]` line.

File: `tests/scripts/test_first_screen_stats.py`

```python
"""The first screen's cells, pass rule, timing test, runs, guards and report (P11 to P14).

The rules are the CONTRACT in ``tasks/first-screen-2026-09-25.md``. The module is loaded with
``importlib`` so the red commit passes ruff's import sort (Decision 20).
"""

from __future__ import annotations

import csv
import importlib
import io
from dataclasses import replace
from datetime import date, datetime, time, timedelta, timezone

import numpy as np
import pytest

from booksmart.products.registry import get_product
from scripts.first_screen_arms import Firing
from scripts.first_screen_data import MinuteBar, session_start
from scripts.first_screen_scoring import Trade
from scripts.score_state_expectancy import CellStats

fs = importlib.import_module("scripts.first_screen")

TZ = get_product("GC").market_hours.tz
KEY = ("A4", "GC", "ALL")


def _weekdays(start, count):
    days, day = [], start
    while len(days) < count:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


DAYS = _weekdays(date(2026, 6, 1), 26)
ADMITTED = [(day, "GCQ6") for day in DAYS]
RAN_AT, SHIPPED = "a" * 40, "b" * 40
IMPORTED = (
    "scripts/score_state_expectancy.py",
    "scripts/replay_ledger.py",
    "src/booksmart/research/signal_outcomes.py",
    "src/booksmart/research/episode_outcomes.py",
    "src/booksmart/signals/construction.py",
    "src/booksmart/products/base.py",
)


def _flat_bars(day, minutes, delta=0.0):
    start = session_start(day, TZ)
    return [
        MinuteBar(start + timedelta(minutes=m), "GCQ6", 100.0, 100.0, 100.0, 100.0, 10.0, delta)
        for m in minutes
    ]


# Session k's |D15| in slot 30 is 15 * (k + 1), so its median over sessions k - 20 to k - 1 is
# 15 * (k - 10): 16 values a session, and the nearest rank 160 of 320 falls in the tenth session.
LEAN = [bar for k, day in enumerate(DAYS) for bar in _flat_bars(day, range(900, 930), k + 1.0)]


def _trade(day, net, control=0.0, minute=950):
    at = datetime.combine(day, time(14, 0), tzinfo=timezone.utc)
    return Trade(
        arm="A4",
        product="GC",
        day=day,
        side="LONG",
        key=0,
        entry_at=at,
        minute=minute,
        d=6.0,
        reach=12.0,
        kind="TIMEOUT",
        gross=net,
        net=net,
        exit_at=at,
        control=control,
    )


def _stats(n=30, sessions=5, e_net=0.5, e_ctrl=0.1):
    return CellStats(
        n=n,
        sessions=sessions,
        win_rate=0.5,
        avg_win=None,
        avg_loss=None,
        e_gross=e_net,
        e_net=e_net,
        e_ctrl=e_ctrl,
        z0=0.0,
        zc=0.0,
        ambiguous=0,
    )


def _session_bars(day):
    start = session_start(day, TZ)
    bars = []
    for m in range(900, 1380):
        price = 100.0 if m < 990 else 101.9
        values = (price, price, price, price, 10.0, 0.0)
        if m == 990:
            values = (100.0, 102.0, 99.9, 101.9, 100.0, -10.0)
        bars.append(MinuteBar(start + timedelta(minutes=m), "GCQ6", *values))
    return bars


@pytest.fixture(scope="module")
def synthetic():
    bars = [bar for day in DAYS for bar in _session_bars(day)]
    admitted = [(day, "GCQ6") for day in DAYS]
    return {half: fs.score_sessions("GC", bars, admitted, half) for half in ("discovery", "holdout")}


def test_the_family_is_132_and_each_arm_has_ten_cells():
    assert (fs.FAMILY, len(fs.CELLS)) == (132, 10)


def test_the_holdout_family_is_the_number_of_passed_cells():
    assert fs.family_of(None) == 132
    assert fs.family_of({KEY, ("A5", "ES", "Mon")}) == 2


def test_bucket_edges_follow_p11():
    minutes = (0, 929, 930, 989, 990, 1259, 1260, 1379)
    assert [fs.bucket(m) for m in minutes] == [
        "overnight",
        "overnight",
        "cash_open",
        "cash_open",
        "midday",
        "midday",
        "close",
        "close",
    ]


def test_a_trade_counts_in_all_its_bucket_and_its_trading_weekday():
    evening = datetime(2026, 6, 4, 23, 40, tzinfo=timezone.utc)
    trade = replace(_trade(date(2026, 6, 5), 0.0, minute=100), entry_at=evening)
    assert fs.cells_of(trade) == ("ALL", "overnight", "Fri")


def test_the_bar_is_bonferroni_over_the_family():
    bars = [fs.pass_bar(sessions, 132) for sessions in (5, 28, 64)]
    assert bars == pytest.approx([9.256, 3.796, 3.540], abs=1e-3)


@pytest.mark.parametrize(
    ("changes", "t0", "tc", "expected"),
    [
        ({}, 4.0, 4.0, True),
        ({}, 4.0, 3.9, False),
        ({}, 3.9, 4.0, False),
        ({"e_net": -0.1, "e_ctrl": -0.5}, 4.0, 4.0, False),
        ({"e_ctrl": 0.6}, 4.0, 4.0, False),
        ({"n": 29}, 4.0, 4.0, False),
        ({"sessions": 4}, 4.0, 4.0, False),
    ],
)
def test_a_cell_passes_only_when_every_clause_holds(changes, t0, tc, expected):
    assert fs.passes(_stats(**changes), t0, tc, 4.0) is expected


@pytest.mark.parametrize(("spread", "expected"), [(0.25, False), (0.125, True)])
def test_the_cr1_factor_decides_a_cell_just_over_the_bar(spread, expected):
    means = [1.0, 1.0 + spread, 1.0 - spread, 1.0 + spread, 1.0 - spread]
    trades = [_trade(DAYS[g], mean) for g, mean in enumerate(means) for _ in range(6)]
    result = fs.cell_result("A4", "GC", "ALL", trades, fs.FAMILY)
    assert result.passed is expected
    assert result.bar == pytest.approx(9.256, abs=1e-3)


def test_the_slot_statistic_weights_each_slot_by_its_count():
    values = np.array([1.0, 1.0, 1.0, -3.0])
    assert fs.slot_statistic(values, np.array([0, 0, 0, 1])) == pytest.approx(12.0)


def test_the_permutation_p_is_one_when_each_session_trades_in_one_slot():
    values = np.array([1.0, -1.0, 0.8, -0.6, 0.5, 0.2])
    slots = np.array([0, 1, 0, 1, 2, 2])
    sessions = np.array([1, 2, 1, 2, 3, 3])
    assert fs.permutation_p(values, slots, sessions) == 1.0


def test_a_slot_test_passes_at_the_permutation_floor():
    trades = [_trade(DAYS[0], 1.0, minute=5)] * 15 + [_trade(DAYS[0], -1.0, minute=35)] * 15
    result = fs.slot_test("A4", "GC", trades, fs.FAMILY)
    assert result.n == 30
    assert result.p == pytest.approx(1 / 20_000)
    assert result.passed is True


def test_a_slot_test_fails_between_the_bonferroni_level_and_five_percent():
    pairs = ((1.0, 5), (-1.0, 35))
    trades = [_trade(DAYS[g], net, minute=m) for g in range(10) for net, m in pairs]
    result = fs.slot_test("A4", "GC", trades, fs.FAMILY)
    assert 0.05 / 132 < result.p < 0.05
    assert result.passed is False


def test_slots_under_30_trades_are_reported_and_not_tested():
    trades = [_trade(DAYS[g % 5], 0.1 * g, minute=5) for g in range(30)]
    trades += [_trade(DAYS[g % 5], 0.0, minute=35) for g in range(29)]
    rows = fs.slot_rows(trades)
    assert [(row[0], row[1], row[-1]) for row in rows] == [
        ("0", "30", "candidate"),
        ("1", "29", "not tested"),
    ]


def test_runs_count_the_runs_the_streaks_and_z():
    result = fs.runs_summary([True, True, False, False, False, True])
    counts = (result.sessions, result.wins, result.runs, result.longest_win, result.longest_loss)
    assert counts == (6, 3, 3, 2, 3)
    assert result.z == pytest.approx(-0.9129, abs=1e-4)


@pytest.mark.parametrize("wins", [[], [True, True], [True, False]])
def test_runs_have_no_z_without_a_variance(wins):
    assert fs.runs_summary(wins).z is None


def test_a_session_wins_when_its_mean_net_r_is_above_zero():
    trades = [
        _trade(DAYS[1], 0.5),
        _trade(DAYS[0], -0.1),
        _trade(DAYS[1], -0.2),
        _trade(DAYS[2], 0.0),
    ]
    assert fs.session_wins(trades) == [False, True, False]


def test_the_chance_expectation_counts_eligible_cells_and_tests_run():
    assert fs.chance_expectation(40, 5, 132) == pytest.approx(0.0170455, abs=1e-6)


@pytest.mark.parametrize(
    ("done", "dirty", "expected"),
    [
        (True, [], "discovery spent"),
        (False, [" M scripts/first_screen.py"], "code uncommitted"),
        (False, [], None),
    ],
)
def test_discovery_refuses_a_second_pass_and_uncommitted_code(done, dirty, expected):
    assert fs.discovery_refusal(done, dirty) == expected


@pytest.mark.parametrize(
    ("committed", "changed", "done", "passed", "expected"),
    [
        (False, [], False, {KEY}, "discovery uncommitted"),
        (True, ["scripts/first_screen_arms.py"], False, {KEY}, "code changed"),
        (True, [], True, {KEY}, "holdout spent"),
        (True, [], False, set(), "nothing passed"),
        (True, [], False, {KEY}, None),
    ],
)
def test_the_holdout_runs_once_on_committed_discovery_results(
    committed, changed, done, passed, expected
):
    assert fs.holdout_refusal(committed, changed, done, passed) == expected


def _under(files, specs):
    return [f for f in files if any(f == spec or f.startswith(spec + "/") for spec in specs)]


def _gate(monkeypatch, tmp_path, tracked=2, dirty=(), since_run=(), since_csv=(), spent=False):
    """``holdout_gate`` on a fake git: the discovery ran at RAN_AT and its CSV was committed at
    SHIPPED; ``since_run`` and ``since_csv`` are the files changed from each to HEAD."""
    tasks = tmp_path / "tasks"
    tasks.mkdir()
    results = f"# Results\n\n## Discovery\n\nCode at `{RAN_AT}`, bars written by then.\n"
    (tasks / "first-screen-results.md").write_text(results, encoding="utf-8")
    passed = fs.CellResult("A4", "GC", "ALL", _stats(), 4.0, 4.0, 3.9, True)
    cells = fs.cells_csv("discovery", [passed])
    (tasks / "first-screen-cells-discovery.csv").write_text(cells, encoding="utf-8")
    if spent:
        (tasks / "first-screen-cells-holdout.csv").write_text(cells, encoding="utf-8")

    def git_lines(*args):
        specs = args[args.index("--") + 1 :]
        if args[0] == "ls-files":
            return list(specs[:tracked])
        if args[0] == "status":
            return [f" M {f}" for f in _under(dirty, specs)]
        if args[0] == "log":
            return [SHIPPED]
        return _under({RAN_AT: since_run, SHIPPED: since_csv}[args[2]], specs)

    monkeypatch.setattr(fs, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(fs, "git_lines", git_lines)
    return fs.holdout_gate()


@pytest.mark.parametrize(
    ("state", "expected", "passed"),
    [
        ({}, None, {KEY}),
        ({"tracked": 1}, "discovery uncommitted", set()),
        ({"dirty": ["tasks/first-screen-results.md"]}, "discovery uncommitted", set()),
        ({"dirty": ["scripts/first_screen_arms.py"]}, "code changed", {KEY}),
        ({"spent": True}, "holdout spent", {KEY}),
    ],
)
def test_the_holdout_gate_reads_git_and_the_committed_csv(
    monkeypatch, tmp_path, state, expected, passed
):
    assert _gate(monkeypatch, tmp_path, **state) == (expected, passed)


def test_the_holdout_refuses_code_committed_after_the_discovery_ran(monkeypatch, tmp_path):
    changed = ["scripts/first_screen_arms.py"]
    assert _gate(monkeypatch, tmp_path, since_run=changed)[0] == "code changed"


@pytest.mark.parametrize("path", IMPORTED)
def test_the_holdout_refuses_a_change_to_code_the_screen_calls(monkeypatch, tmp_path, path):
    refusal, _ = _gate(monkeypatch, tmp_path, since_run=[path], since_csv=[path])
    assert refusal == "code changed", path


def test_passed_cells_reads_back_what_the_csv_wrote():
    passed = fs.CellResult("A4", "GC", "ALL", _stats(), 4.0, 4.0, 3.9, True)
    failed = fs.CellResult("A5", "GC", "ALL", _stats(), 1.0, 1.0, 3.9, False)
    empty = fs.CellResult("F1", "ES", "Mon", None, 0.0, 0.0, None, False)
    assert fs.passed_cells(fs.cells_csv("discovery", [passed, failed, empty])) == {KEY}


def test_each_half_trades_only_its_own_sessions(synthetic):
    discovery, holdout = synthetic["discovery"], synthetic["holdout"]
    assert [t.day for t in discovery.trades["A4"]] == DAYS[20:24]
    assert [t.day for t in holdout.trades["A4"]] == DAYS[24:]
    assert {t.day for arm in fs.ARMS for t in discovery.trades[arm]} <= set(DAYS[20:24])
    assert {t.day for arm in fs.ARMS for t in holdout.trades[arm]} <= set(DAYS[24:])
    assert [t.minute for t in discovery.trades["A4"]] == [1005] * 4
    assert all(t.control is not None for t in discovery.trades["A4"] + holdout.trades["A4"])
    assert (discovery.sessions, holdout.sessions) == (4, 2)


def test_discovery_reports_every_cell_and_the_holdout_only_the_passed_ones(synthetic):
    section, text = fs.screen("discovery", [synthetic["discovery"]], None, "abc1234")
    rows = list(csv.DictReader(io.StringIO(text)))
    assert section.startswith("## Discovery\n")
    assert len(rows) == 40
    assert [r["n"] for r in rows if (r["arm"], r["cell"]) == ("A4", "ALL")] == ["4"]
    assert fs.passed_cells(text) == set()
    section, text = fs.screen("holdout", [synthetic["holdout"]], {KEY}, "abc1234")
    rows = list(csv.DictReader(io.StringIO(text)))
    assert section.startswith("## Holdout\n")
    assert [(r["arm"], r["product"], r["cell"], r["n"]) for r in rows] == [("A4", "GC", "ALL", "2")]


def test_permutation_tests_run_in_discovery_on_eligible_all_cells_only(synthetic, monkeypatch):
    tested = []
    real = fs.slot_test

    def recording(arm, product, trades, family):
        tested.append((arm, product, len(trades)))
        return real(arm, product, trades, family)

    monkeypatch.setattr(fs, "slot_test", recording)
    fs.screen("discovery", [synthetic["discovery"]], None, "abc1234")
    assert tested == []
    monkeypatch.setattr(fs, "eligible", lambda stats: True)
    fs.screen("discovery", [synthetic["discovery"]], None, "abc1234")
    assert tested == [("A4", "GC", 4)]
    tested.clear()
    fs.screen("holdout", [synthetic["holdout"]], {KEY}, "abc1234")
    assert tested == []


def test_each_detector_sees_the_session_before_and_norms_of_the_twenty_before(monkeypatch):
    seen = []

    def spy(ctx):
        seen.append((ctx.session.day, ctx.prior.day, ctx.norms.median["d15"][30]))
        return []

    monkeypatch.setattr(fs, "DETECTORS", {"A4": spy})
    fs.score_sessions("GC", LEAN, ADMITTED, "discovery")
    assert seen == [(DAYS[k], DAYS[k - 1], 15.0 * (k - 10)) for k in range(20, 24)]


def test_a_discovery_window_ends_where_the_holdout_begins(monkeypatch):
    def late(ctx):
        return [Firing("A4", "LONG", 1300, 90.0, None, 1285)] if ctx.session.day == DAYS[23] else []

    bars = LEAN + _flat_bars(DAYS[23], range(1300, 1380)) + _flat_bars(DAYS[24], range(200))
    monkeypatch.setattr(fs, "DETECTORS", {"A4": late})
    drops = fs.score_sessions("GC", bars, ADMITTED, "discovery").drops["A4"]
    assert (drops["unscorable"], drops["no control"]) == (1, 0)


def test_p7_holds_the_live_tick_and_t3_of_each_product():
    live = [fs.check_p7(product) for product in ("GC", "ES", "NQ")]
    assert live == [(0.1, 9.0), (0.25, 7.5), (0.25, 56.25)]


def test_a_run_stops_when_t3_differs_from_p7(monkeypatch):
    monkeypatch.setattr(fs, "t3_distance", lambda product: 9.5)
    with pytest.raises(SystemExit, match="GC: tick and T3"):
        fs.score_sessions("GC", LEAN, ADMITTED, "discovery")
```

**Step 5.2 (green).** Write `scripts/first_screen.py` from its block below:

```text
python first_screen_extract.py scripts/first_screen.py
```

Expected: `scripts/first_screen.py 19205 bytes blob d36fad37e98de33973ac351ea3c0cb8d553b7f5c`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_stats.py -q -p no:cacheprovider
```

Expected: `37 passed`. Then:

```text
python -m ruff check --no-cache scripts/first_screen.py tests/scripts/test_first_screen_stats.py
```

Expected: `All checks passed!`. Commit:

```text
git add scripts/first_screen.py
git commit -m "feat(screen): report the first screen's cells and guards"
```

Expected: `1 file changed, 548 insertions(+)` under the `[first-screen ...]` line.

Do not run `scripts/first_screen.py` itself: it reaches the database, which is the session's (Phase 6).

File: `scripts/first_screen.py`

```python
"""The first edge screen: score F1, F4, A4 and A5 on one half and write the results. Reads only.

Every rule is the CONTRACT in ``tasks/first-screen-2026-09-25.md``. Run from the host, on
``main``, the discovery half first; the holdout refuses until the discovery outputs are committed:

    python scripts/first_screen.py --half discovery
    python scripts/first_screen.py --half holdout
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from math import sqrt
from pathlib import Path
from statistics import fmean

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

import numpy as np  # noqa: E402
from scipy.stats import t as student_t  # noqa: E402

from booksmart.products.registry import get_product  # noqa: E402
from booksmart.research.episode_outcomes import t3_distance  # noqa: E402
from booksmart.signals.construction import LOCKED_PRODUCT_PARAMS  # noqa: E402
from scripts.first_screen_arms import DETECTORS, Context  # noqa: E402
from scripts.first_screen_data import (  # noqa: E402
    DATA_AS_OF,
    PRODUCTS,
    MinuteBar,
    admitted_sessions,
    check_admitted,
    half_days,
    parse_bars,
    pull_sql,
    run_psql,
    session_bars,
    session_start,
    split_sessions,
)
from scripts.first_screen_features import (  # noqa: E402
    SLOTS,
    build_session,
    cash_open_minute,
    features_of,
    norms_for,
    prior_window,
    slot_values,
)
from scripts.first_screen_scoring import (  # noqa: E402
    Trade,
    build_pool,
    score_firing,
    take_non_overlapping,
    tapes_of,
    with_controls,
)
from scripts.score_episode_outcomes import table  # noqa: E402
from scripts.score_state_expectancy import CellRow, CellStats, cell_stats, eligible  # noqa: E402

ARMS = tuple(DETECTORS)
BUCKETS = ("overnight", "cash_open", "midday", "close")
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri")
CELLS = ("ALL", *BUCKETS, *WEEKDAYS)
CASH_OPEN = 930
MIDDAY_START = 990
CLOSE_START = 1260
FAMILY = len(ARMS) * len(PRODUCTS) * (len(CELLS) + 1)
ALPHA = 0.05
PERMUTATIONS = 19_999
SEED = 20260925
MIN_SLOT_ROWS = 30
HALVES = ("discovery", "holdout")
RESULTS = "tasks/first-screen-results.md"
CELLS_CSV = {half: f"tasks/first-screen-cells-{half}.csv" for half in HALVES}
CODE = (
    *(f"scripts/first_screen{name}.py" for name in ("", "_data", "_features", "_arms", "_scoring")),
    "scripts/score_state_expectancy.py",
    "scripts/replay_ledger.py",
    "src/booksmart/research/signal_outcomes.py",
    "src/booksmart/research/episode_outcomes.py",
    "src/booksmart/signals/construction.py",
    "src/booksmart/products",
)
RAN_AT = re.compile(r"^Code at `([0-9a-f]{40})`", re.MULTILINE)
P7 = {"GC": (0.1, 9.0), "ES": (0.25, 7.5), "NQ": (0.25, 56.25)}
CSV_FIELDS = (
    "half", "arm", "product", "cell", "n", "sessions", "win_rate", "e_gross", "e_net", "e_ctrl",
    "t0", "tc", "bar", "eligible", "passed",
)
CELL_HEADERS = [
    "arm", "product", "cell", "n", "G", "win", "E gross", "E net", "E ctrl", "t0", "tc", "bar",
    "pass",
]
TEST_HEADERS = ["arm", "product", "n", "p", "pass"]
SLOT_HEADERS = ["slot", "n", "G", "E net", "t0", "read"]
RUNS_HEADERS = ["arm", "product", "sessions", "wins", "runs", "longest win", "longest loss", "z"]
TITLE = (
    "# First edge screen results\n\n"
    "Written by `scripts/first_screen.py`; every rule is the CONTRACT in "
    "`tasks/first-screen-2026-09-25.md`.\n\n"
)

CellKey = tuple[str, str, str]


@dataclass(frozen=True)
class ProductRun:
    product: str
    sessions: int
    trades: dict[str, list[Trade]]
    drops: dict[str, Counter[str]]


@dataclass(frozen=True)
class CellResult:
    arm: str
    product: str
    cell: str
    stats: CellStats | None
    t0: float
    tc: float
    bar: float | None
    passed: bool


@dataclass(frozen=True)
class SlotTest:
    arm: str
    product: str
    n: int
    p: float
    passed: bool
    trades: list[Trade]


@dataclass(frozen=True)
class Runs:
    sessions: int
    wins: int
    runs: int
    longest_win: int
    longest_loss: int
    z: float | None


def check_p7(product: str) -> tuple[float, float]:
    """The live tick and T3, or a stop when either differs from P7's (P15 E)."""
    live = (LOCKED_PRODUCT_PARAMS[product]["tick"], t3_distance(product))
    if live != P7[product]:
        raise SystemExit(f"{product}: tick and T3 {live} differ from P7's {P7[product]}")
    return live


def score_sessions(
    product: str, bars: list[MinuteBar], admitted: list[tuple[date, str]], half: str
) -> ProductRun:
    """Every arm's trades on one half of ``admitted``, each with its control (P6 to P10)."""
    tick, t3 = check_p7(product)
    hours = get_product(product).market_hours
    split = split_sessions([day for day, _ in admitted])
    days = set(half_days(split, half))
    if half == "discovery":
        cut = session_start(split.holdout[0], hours.tz)
        bars = [bar for bar in bars if bar.at < cut]
    grouped = session_bars(bars, admitted, hours.tz)
    sessions = [build_session(day, name, grouped[(day, name)], hours.tz) for day, name in admitted]
    features = [features_of(session) for session in sessions]
    history = [slot_values(feats) for feats in features]
    contexts = [
        Context(
            sessions[k],
            features[k],
            norms_for(prior_window(history, k)),
            sessions[k - 1],
            cash_open_minute(hours),
            tick,
            t3,
        )
        for k in range(len(sessions))
        if sessions[k].day in days
    ]
    tapes = tapes_of(bars)
    pool = build_pool(contexts, tapes)
    trades: dict[str, list[Trade]] = {}
    drops: dict[str, Counter[str]] = {}
    for arm, detect in DETECTORS.items():
        dropped: Counter[str] = Counter()
        scored = []
        for ctx in contexts:
            for firing in detect(ctx):
                result = score_firing(firing, ctx, tapes, hours, product)
                if isinstance(result, str):
                    dropped[result] += 1
                else:
                    scored.append(result)
        taken = take_non_overlapping(scored)
        dropped["overlap"] = len(scored) - len(taken)
        trades[arm], dropped["no control"] = with_controls(taken, pool, tapes, hours, tick)
        drops[arm] = dropped
    return ProductRun(product, len(days), trades, drops)


def bucket(minute: int) -> str:
    """P11's clock bucket of an entry minute."""
    if minute < CASH_OPEN:
        return "overnight"
    if minute < MIDDAY_START:
        return "cash_open"
    if minute < CLOSE_START:
        return "midday"
    return "close"


def cells_of(trade: Trade) -> tuple[str, str, str]:
    return ("ALL", bucket(trade.minute), WEEKDAYS[trade.day.weekday()])


def family_of(only: set[CellKey] | None) -> int:
    """The Bonferroni family: 132 in discovery, the passed cells' count in the holdout (P14)."""
    return FAMILY if only is None else len(only)


def cr1(z: float, sessions: int) -> float:
    """Round two's clustered z with its SE scaled by ``sqrt(G / (G - 1))`` (P11)."""
    return z * sqrt((sessions - 1) / sessions)


def pass_bar(sessions: int, family: int) -> float:
    """The one-sided Bonferroni bar ``t.isf(0.05 / family, G - 1)`` (P11, P14)."""
    return float(student_t.isf(ALPHA / family, sessions - 1))


def passes(stats: CellStats, t0: float, tc: float, bar: float) -> bool:
    """P11's pass rule."""
    return (
        eligible(stats)
        and stats.e_net > 0
        and stats.e_net > stats.e_ctrl
        and t0 >= bar
        and tc >= bar
    )


def _rows(trades: list[Trade]) -> list[CellRow]:
    return [CellRow(t.day, t.kind, t.gross, t.net, t.control) for t in trades]


def cell_result(
    arm: str, product: str, cell: str, trades: list[Trade], family: int
) -> CellResult:
    if not trades:
        return CellResult(arm, product, cell, None, 0.0, 0.0, None, False)
    stats = cell_stats(_rows(trades))
    t0, tc = cr1(stats.z0, stats.sessions), cr1(stats.zc, stats.sessions)
    if not eligible(stats):
        return CellResult(arm, product, cell, stats, t0, tc, None, False)
    bar = pass_bar(stats.sessions, family)
    return CellResult(arm, product, cell, stats, t0, tc, bar, passes(stats, t0, tc, bar))


def product_cells(
    run: ProductRun, family: int, only: set[CellKey] | None = None
) -> list[CellResult]:
    """Each arm's ten cells (P11), or in the holdout only the cells in ``only`` (P14)."""
    results = []
    for arm in ARMS:
        grouped: dict[str, list[Trade]] = defaultdict(list)
        for trade in run.trades[arm]:
            for cell in cells_of(trade):
                grouped[cell].append(trade)
        for cell in CELLS:
            if only is None or (arm, run.product, cell) in only:
                results.append(cell_result(arm, run.product, cell, grouped[cell], family))
    return results


def slot_statistic(values: np.ndarray, slots: np.ndarray) -> float:
    """``sum over slots of n_s * (mean_s - mean) ** 2`` (P12)."""
    counts = np.bincount(slots, minlength=SLOTS)
    sums = np.bincount(slots, weights=values, minlength=SLOTS)
    held = counts > 0
    means = sums[held] / counts[held]
    return float(np.sum(counts[held] * (means - values.mean()) ** 2))


def permutation_p(values: np.ndarray, slots: np.ndarray, sessions: np.ndarray) -> float:
    """P12's p: net R shuffled within each session date, 19,999 times, from a fresh generator."""
    order = np.argsort(sessions, kind="stable")
    values, slots, sessions = values[order], slots[order], sessions[order]
    observed = slot_statistic(values, slots)
    rng = np.random.default_rng(SEED)
    reached = 0
    for _ in range(PERMUTATIONS):
        shuffled = values[np.lexsort((rng.random(len(values)), sessions))]
        if slot_statistic(shuffled, slots) >= observed - 1e-12:
            reached += 1
    return (1 + reached) / (PERMUTATIONS + 1)


def slot_test(arm: str, product: str, trades: list[Trade], family: int) -> SlotTest:
    values = np.array([t.net for t in trades])
    slots = np.array([t.slot for t in trades])
    sessions = np.array([t.day.toordinal() for t in trades])
    p = permutation_p(values, slots, sessions)
    return SlotTest(arm, product, len(trades), p, p <= ALPHA / family, trades)


def slot_rows(trades: list[Trade]) -> list[list[str]]:
    """After a pass, each slot: its count, and G, mean net R and t0 from 30 trades up (P12)."""
    grouped: dict[int, list[Trade]] = defaultdict(list)
    for trade in trades:
        grouped[trade.slot].append(trade)
    rows = []
    for slot, members in sorted(grouped.items()):
        if len(members) < MIN_SLOT_ROWS:
            rows.append([str(slot), str(len(members)), "-", "-", "-", "not tested"])
            continue
        stats = cell_stats(_rows(members))
        t0 = cr1(stats.z0, stats.sessions)
        rows.append(
            [str(slot), str(stats.n), str(stats.sessions), _num(stats.e_net), _num(t0, 2), "candidate"]
        )
    return rows


def session_wins(trades: list[Trade]) -> list[bool]:
    """Each session with trades, in date order: True when its mean net R is above zero (P13)."""
    by_day: dict[date, list[float]] = defaultdict(list)
    for trade in trades:
        by_day[trade.day].append(trade.net)
    return [fmean(by_day[day]) > 0 for day in sorted(by_day)]


def runs_summary(wins: list[bool]) -> Runs:
    """Wald-Wolfowitz runs of a win and loss sequence; ``z`` is None when its variance is zero."""
    n, n1 = len(wins), sum(wins)
    n2 = n - n1
    runs = longest_win = longest_loss = streak = 0
    for i, win in enumerate(wins):
        streak = streak + 1 if i and win == wins[i - 1] else 1
        if streak == 1:
            runs += 1
        if win:
            longest_win = max(longest_win, streak)
        else:
            longest_loss = max(longest_loss, streak)
    variance = 2 * n1 * n2 * (2 * n1 * n2 - n) / (n * n * (n - 1)) if n1 and n2 else 0.0
    z = (runs - 2 * n1 * n2 / n - 1) / sqrt(variance) if variance > 0 else None
    return Runs(n, n1, runs, longest_win, longest_loss, z)


def chance_expectation(eligible_cells: int, tests_run: int, family: int) -> float:
    """False passes expected by chance alone at the Bonferroni level (P11)."""
    return (eligible_cells + tests_run) * ALPHA / family


def discovery_refusal(discovery_done: bool, dirty: list[str]) -> str | None:
    """Why the discovery half may not be scored now, or None."""
    if discovery_done:
        return "discovery spent"
    if dirty:
        return "code uncommitted"
    return None


def holdout_refusal(
    committed: bool, changed: list[str], holdout_done: bool, passed: set[CellKey]
) -> str | None:
    """Why the holdout may not be scored now, or None (P14)."""
    if not committed:
        return "discovery uncommitted"
    if changed:
        return "code changed"
    if holdout_done:
        return "holdout spent"
    if not passed:
        return "nothing passed"
    return None


def _num(value: float | None, places: int = 3) -> str:
    return "-" if value is None else f"{value:.{places}f}"


def _yes(flag: bool) -> str:
    return "yes" if flag else "no"


def cells_csv(half: str, results: list[CellResult]) -> str:
    """One row per cell, with every number the pass rule read."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(CSV_FIELDS)
    for r in results:
        s = r.stats
        numbers = [None] * 6 if s is None else [s.win_rate, s.e_gross, s.e_net, s.e_ctrl, r.t0, r.tc]
        writer.writerow(
            [half, r.arm, r.product, r.cell, 0 if s is None else s.n, 0 if s is None else s.sessions]
            + [_num(value, 6) for value in numbers]
            + [_num(r.bar, 6), _yes(s is not None and eligible(s)), _yes(r.passed)]
        )
    return out.getvalue()


def passed_cells(text: str) -> set[CellKey]:
    return {
        (row["arm"], row["product"], row["cell"])
        for row in csv.DictReader(io.StringIO(text))
        if row["passed"] == "yes"
    }


def _cell_row(r: CellResult) -> list[str]:
    s = r.stats
    if s is None:
        return [r.arm, r.product, r.cell, "0", "0", *["-"] * 7, "no"]
    return [
        r.arm,
        r.product,
        r.cell,
        str(s.n),
        str(s.sessions),
        _num(s.win_rate, 2),
        _num(s.e_gross),
        _num(s.e_net),
        _num(s.e_ctrl),
        _num(r.t0, 2),
        _num(r.tc, 2),
        _num(r.bar, 2),
        _yes(r.passed),
    ]


def _drops(counter: Counter[str]) -> str:
    return ", ".join(f"{why} {count}" for why, count in sorted(counter.items()) if count) or "none"


def _runs_row(product: str, arm: str, trades: list[Trade]) -> list[str]:
    r = runs_summary(session_wins(trades))
    counts = (r.sessions, r.wins, r.runs, r.longest_win, r.longest_loss)
    return [arm, product, *(str(count) for count in counts), _num(r.z, 2)]


def render_section(
    half: str,
    head: str,
    family: int,
    runs: list[ProductRun],
    results: list[CellResult],
    tests: list[SlotTest],
) -> str:
    """The results file's section for one half (deliverables 7 and 8)."""
    eligible_cells = sum(r.stats is not None and eligible(r.stats) for r in results)
    passed = sum(r.passed for r in results)
    expected = chance_expectation(eligible_cells, len(tests), family)
    trades = [
        [run.product, str(run.sessions), arm, str(len(run.trades[arm])), _drops(run.drops[arm])]
        for run in runs
        for arm in ARMS
    ]
    lines = [
        f"## {half.capitalize()}",
        "",
        f"Code at `{head}`, bars written by {DATA_AS_OF.isoformat()}, family {family}, level "
        f"{ALPHA / family:.6f}. Eligible cells {eligible_cells}, permutation tests {len(tests)}, "
        f"cells passed {passed}, false passes expected by chance {expected:.3f}.",
        "",
        table(trades, ["product", "sessions", "arm", "trades", "dropped"]),
        "",
        table([_cell_row(r) for r in results], CELL_HEADERS),
    ]
    if half == "discovery":
        test_rows = [[t.arm, t.product, str(t.n), f"{t.p:.5f}", _yes(t.passed)] for t in tests]
        lines += ["", table(test_rows, TEST_HEADERS)]
        for test in tests:
            if test.passed:
                slots = table(slot_rows(test.trades), SLOT_HEADERS)
                lines += ["", f"Slots of {test.arm} on {test.product}:", "", slots]
        runs_rows = [_runs_row(run.product, arm, run.trades[arm]) for run in runs for arm in ARMS]
        lines += ["", table(runs_rows, RUNS_HEADERS)]
        if not passed:
            lines += ["", "No cell passed discovery, so the holdout stays unspent (P14)."]
    return "\n".join(lines) + "\n"


def screen(
    half: str, runs: list[ProductRun], only: set[CellKey] | None, head: str
) -> tuple[str, str]:
    """The results section and the cell CSV of one half."""
    family = family_of(only)
    results = [result for run in runs for result in product_cells(run, family, only)]
    tests = []
    if half == "discovery":
        by_product = {run.product: run for run in runs}
        tests = [
            slot_test(r.arm, r.product, by_product[r.product].trades[r.arm], family)
            for r in results
            if r.cell == "ALL" and r.stats is not None and eligible(r.stats)
        ]
    return render_section(half, head, family, runs, results, tests), cells_csv(half, results)


def git_lines(*args: str) -> list[str]:
    """The output lines of one read-only git command."""
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return result.stdout.splitlines()


def holdout_gate() -> tuple[str | None, set[CellKey]]:
    """The holdout's refusal: code changed since the head the discovery ran at, from git (P14)."""
    outputs = [RESULTS, CELLS_CSV["discovery"]]
    tracked = git_lines("ls-files", "--", *outputs)
    committed = len(tracked) == len(outputs) and not git_lines("status", "--porcelain", "--", *outputs)
    changed = git_lines("status", "--porcelain", "--", *CODE)
    passed: set[CellKey] = set()
    if committed:
        ran_at = RAN_AT.search((ROOT_DIR / RESULTS).read_text(encoding="utf-8"))[1]
        changed += git_lines("diff", "--name-only", ran_at, "HEAD", "--", *CODE)
        passed = passed_cells((ROOT_DIR / CELLS_CSV["discovery"]).read_text(encoding="utf-8"))
    holdout_done = (ROOT_DIR / CELLS_CSV["holdout"]).exists()
    return holdout_refusal(committed, changed, holdout_done, passed), passed


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Score the first edge screen on one half.")
    parser.add_argument("--half", choices=HALVES, required=True)
    half = parser.parse_args(argv).half
    only: set[CellKey] | None = None
    if half == "discovery":
        done = (ROOT_DIR / CELLS_CSV["discovery"]).exists()
        refusal = discovery_refusal(done, git_lines("status", "--porcelain", "--", *CODE))
    else:
        refusal, only = holdout_gate()
    if refusal is not None:
        raise SystemExit(f"refused: {refusal} (P14)")
    runs = []
    for product in PRODUCTS:
        bars = parse_bars(run_psql(pull_sql(product)))
        admitted = admitted_sessions(bars, product)
        check_admitted(product, admitted)
        runs.append(score_sessions(product, bars, admitted, half))
    section, cells = screen(half, runs, only, git_lines("rev-parse", "HEAD")[0])
    results = ROOT_DIR / RESULTS
    section = "\n" + section if results.exists() else TITLE + section
    with results.open("a", encoding="utf-8", newline="\n") as out:
        out.write(section)
    (ROOT_DIR / CELLS_CSV[half]).write_text(cells, encoding="utf-8", newline="\n")
    print(section)


if __name__ == "__main__":
    main()
```

### Phase 6: the session's steps

Every step here is the dispatching session's, never an implementer's. The commands are for the
PowerShell tool and write every path out in full, apart from `<scratchpad>`, which the session
replaces with its scratchpad directory. In the prose and in an inline command, `$wt` stands for
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen`; write it out in full too, because
PowerShell keeps no variable between calls. Four helper files, whose blocks close this phase, sit untracked
in the worktree's root and never reach a commit: the extractor, the brief writer, the mutation
runner and the mutation table.

**6.0 (session, once).** Nothing below starts until all four of these hold, each recorded in
STATUS:

- the operator has said to build, in words (an approved plan, a review or a taken recommendation
  is not a go);
- the plan review: waived by the operator on 2026-09-26 (`tasks/operator-rulings.md`), so this
  condition holds; the code review of 6.3 is a different gate and stays;
- the CONTRACT's FROZEN line carries a date;
- this plan is committed on `main` and unchanged since, because the worktree's extractor reads it
  from the branch: `git status --porcelain -- tasks/first-screen-2026-09-25.md` prints nothing.

Then, in order:

1. Probe the implementer, as `tasks/lessons.md:10440` asks before a session's first dispatch:

   ```text
   cline --version
   ```

   It prints a version and exits 0. Anything else stops the task here and goes to the operator:
   the route has not run a leg yet (OPEN).
2. Create the worktree from `main` and check that it carries the hooks:

   ```text
   git worktree add "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen" -b first-screen main
   git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen" config --get core.hooksPath
   ```

   The second prints `scripts/hooks` (row 61).
3. Write `first_screen_extract.py` into `$wt` from its block below with the Write tool, and check
   it; then let it write the other three helpers:

   ```text
   git hash-object --no-filters "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen\first_screen_extract.py"
   Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen"; python first_screen_extract.py first_screen_brief.py; python first_screen_extract.py first_screen_mutate.py; python first_screen_extract.py first_screen_mutants.json
   ```

   The first prints `447dffa417cd1978466f1749ec4be7c6c64202ad`; any other id means the Write tool
   changed the text (a line ending or a character), so write it again. The second prints these
   three lines (row 51):

   ```text
   first_screen_brief.py 1504 bytes blob 99e8ce6a08bb4af2b459bbdc9a99a45b9de06637
   first_screen_mutate.py 3052 bytes blob abac564e12fe1ecec723c5f951ee5ae6dd879fe1
   first_screen_mutants.json 35323 bytes blob 575355fcaee9c711281dd2a1287bb57ec4f64b71
   ```

   Review round 1 added 28 mutants to the table's block (117 in all, row 80), which supersedes
   the table's first form, `first_screen_mutants.json 26852 bytes blob
   238ec061c41cf07cbd5e470b8c9e73b9e79971a0` (89 mutants, the one 6.0 wrote on 2026-09-26). The
   other three lines are unchanged.

4. Measure the suite's baseline in the worktree, in the background (about five minutes: at
   `67081e5a` it ended `8408 passed, 1 skipped, 26 deselected, 242 warnings in 274.28s`, row 68;
   the counts differ when `main` has moved since):

   ```text
   Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen"; $env:PYTHONPATH = "src"; python -m pytest tests -q -p no:cacheprovider > "<scratchpad>\first-screen-baseline.log"
   ```

   Write its last line into STATUS as the baseline: its passed, skipped and deselected counts. A
   failure or an error in it is a STOP condition (a test already failing before the changes):
   report it to the operator and wait.

**6.1 (session, once per phase `N`, from 1 to 5 in order).**

1. The previous phase passed its checks (item 5), no other leg is running, and the host CPU reads
   below 90%.
2. Write the brief:

   ```text
   Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen"; python first_screen_brief.py N
   ```

   It prints `first-screen-brief-phaseN.md <lines> lines, 8 command blocks`, with the line
   count of the table in item 5.
3. Before the dispatch, write it into STATUS's NEXT: the leg's log
   `<scratchpad>\first-screen-leg-N.log`, the commit it starts from (`git -C $wt rev-parse HEAD`),
   its scope (phase N, steps N.1 and N.2 only), and the check that shows what it left behind
   (`git -C $wt log --format="%h %s" -3`).
4. Dispatch the leg in the background, with no double quote inside the prompt:

   ```text
   Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen"; cline -c "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen" -m cline-free/deepseek-v4.1-flash --thinking xhigh --auto-approve true "Read first-screen-brief-phaseN.md in this directory and carry out every step in it in order, exactly as written, then stop." > "<scratchpad>\first-screen-leg-N.log"
   ```

5. When the leg exits, check its work from the session, each line in `$wt`:

   ```text
   git log --format="%h %s" -3
   git show --name-only --format= HEAD~1
   git show --name-only --format= HEAD
   git rev-parse HEAD~1:<the phase's test file> HEAD:<the phase's module>
   git status --porcelain --untracked-files=no
   python -m pytest -o "pythonpath=src ." <the phase's test file> -q -p no:cacheprovider
   ```

   The first shows the phase's two messages on top, the test's below the module's. The second and
   third each name one file, the test file and then the module. The fourth prints the two blob ids
   the phase's steps name. The fifth prints nothing. The last prints the phase's count:

   | N | test file | module | brief lines | passed |
   |---|---|---|---|---|
   | 1 | `tests/scripts/test_first_screen_data.py` | `scripts/first_screen_data.py` | 110 | 15 |
   | 2 | `tests/scripts/test_first_screen_features.py` | `scripts/first_screen_features.py` | 110 | 30 |
   | 3 | `tests/scripts/test_first_screen_arms.py` | `scripts/first_screen_arms.py` | 110 | 18 |
   | 4 | `tests/scripts/test_first_screen_scoring.py` | `scripts/first_screen_scoring.py` | 110 | 24 |
   | 5 | `tests/scripts/test_first_screen_stats.py` | `scripts/first_screen.py` | 112 | 37 |

   The brief lines are row 75's; any later edit to the Rules or to a phase's prose moves them, so
   the planner measures them again after it.

   After phase 5, the five test files run together give `124 passed` (row 52). Then write the
   two commits into STATUS's DONE.

   **Phase R1 (6.3) differs.** Item 2 prints `first-screen-brief-phaseR1.md 227 lines, 20
   command blocks` (row 85); item 3's scope is steps R1.1 to R1.5 and its check
   `git -C $wt log --format="%h %s" -6`. The leg makes five commits, so item 5's checks are these,
   each in `$wt`:

   ```text
   git log --format="%h %s" -6
   git show --name-only --format= HEAD~4 HEAD~3 HEAD~2 HEAD~1 HEAD
   git rev-parse HEAD~4:tests/scripts/test_first_screen_arms.py HEAD~3:tests/scripts/test_first_screen_features.py HEAD~2:tests/scripts/test_first_screen_scoring.py HEAD~1:tests/scripts/test_first_screen_stats.py HEAD:scripts/first_screen.py
   git status --porcelain --untracked-files=no
   python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_data.py tests/scripts/test_first_screen_features.py tests/scripts/test_first_screen_arms.py tests/scripts/test_first_screen_scoring.py tests/scripts/test_first_screen_stats.py -q -p no:cacheprovider
   ```

   The first shows the five R1 messages, R1.5's on top, over 6.3's merge commit. The second names
   one file per commit, in the order of the third. The third prints `ad30919d…`, `c7366378…`,
   `57265b30…`, `aaf203c9…` and `250a190c…`, the ids R1's steps name in full. The fourth prints
   nothing. The last prints `155 passed`, the sum of the per-file runs 15, 31, 29, 27, and 53
   (row 86; the planner ran the files one at a time, so this joint run is its first). Then write the five
   commits into STATUS's DONE.
6. When the leg reports a command killed at the 30-second cap, run that command from the session.
   If its output is what the step expects, add one line under the brief's title with the Edit
   tool, naming the steps already committed and the step to start from, and dispatch again (items
   3 to 5).
7. Any other difference, in the leg's log or in item 5, stops the phase. Put the branch back to the
   commit recorded in item 3 (`git -C $wt reset --hard <that commit>`; the branch holds this task's
   work and nothing else), then read the log. When this plan is at fault (a block, an id, a count
   or a command is wrong), the planner revises the plan before anything reruns. When the leg
   departed from its brief, dispatch it once more; a second departure goes to the operator.
8. A leg that has written nothing to its log for 15 minutes: read the log and the process list
   before reading it as slow. How Cline behaves on a refused or throttled call has not been
   measured (OPEN).

**6.2 (session): the mutation routine.** After phase 5's checks, with no leg running and nothing
else writing to `$wt` (a concurrent writer once made two mutants read as errors, Working note 40):

```text
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen"; python first_screen_mutate.py first_screen_mutants.json . > "<scratchpad>\first-screen-mutants.log"
```

Run it in the background; the replay's run of the first 89 took 672.8 s with the host CPU at 40%
to 48% (row 54), and R1's 28 new mutants took 163 s in the planner's scratch clone (row 84), so
allow about 20 minutes. Its last line reads `killed 117 of 117; worktree clean` (before review
round 1, `killed 89 of 89`), and it exits 0. A `SURVIVED`, `NOT APPLIED` or `ERROR` line stops the task and goes back to the planner:
a surviving mutant is a test to strengthen in this plan's blocks, never a mutant to delete.

A run that is stopped before its last line leaves the mutant it was testing in the file, because
the runner puts each file back in a `finally` that a killed process never reaches (Working note
41), and the next run then refuses the dirty tree. The runner starts only on a clean tree, so that
one change is the mutant and nothing else. Recover before anything else in `$wt`:
`git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen" diff --stat` names the one
changed file, and `git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen" checkout -- <that file>`
restores it; then run the whole table again.

**6.3 (session): the code review** (Decision 17). Dispatch `opus-code-reviewer` on
`main..first-screen` in `$wt`, scoped to the five scripts, the five test files and the functions
they import (Premises rows 14, 16, 17, 28, 29 and 46), and name for it the lines no test reaches
and which of them the real pull reaches (rows 63 and 69; row 70 is why they reach the reviewer as a
list rather than as tests written in this revision). Write the dispatch into STATUS (the report path
`docs/first-screen-code-review.md`, the commit it reads, the scope, and
`Test-Path docs/first-screen-code-review.md` as the check), and write the report to that path
before the next action. The findings become one fix brief. Each fix is made first to this plan's
blocks, by the planner, with its new blob ids, counts and mutants, and then goes to a leg as a red
commit and a green commit, like phases 1 to 5. The planner edits each file's block where it stands,
notes the ids it supersedes, and writes the fix's steps as a section of their own,
`### Phase R<round>: review fixes`, which `python first_screen_brief.py R<round>` turns into the
brief. The leg's extractor reads the plan from the branch, so once the revised plan is committed on
`main`, bring it into the branch and write the helpers again before the fix leg (row 65):

```text
git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen" merge main -m "merge(screen): bring the revised plan into the branch"
```

Then run 6.0 item 3's two commands, expecting the ids the revised plan gives. For round 1, write
the brief with `python first_screen_brief.py R1` and run 6.1 items 3 to 8 once for phase R1, with
the R1 checks that 6.1 item 5 names. After any fix, 6.2 runs again in full. From review
round three, a finding that isn't a blocker becomes a `docs/work-inventory.md` row with a trigger
(D564); a blocker still blocks.

**6.4 (session): the suite in the worktree**, in the background:

```text
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen"; $env:PYTHONPATH = "src"; python -m pytest tests -q -p no:cacheprovider > "<scratchpad>\first-screen-suite.log"
Set-Location "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen"; python -m ruff check --no-cache src scripts tests
```

The suite's last line names no failed and no error. Its passed count is 6.0's baseline with 155
more (124 before review round 1), plus whatever tests 6.3's merge of `main` brought in, with the
same skipped and deselected counts apart from those: when
`git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen" diff --stat 543a32df HEAD -- tests ":!tests/scripts/test_first_screen_*"`
prints nothing, the merge brought no test and the count is exactly the baseline plus 155. Ruff
prints `All checks passed!`.

**6.5 (session): merge into `main`.** Git refuses a merge while the index holds a staged change,
even one in a file the branch doesn't touch (row 64), and another session shares `main`. So first,
in the main tree:

```text
git diff --cached --name-only
```

It must print nothing. When it lists files, they are the other session's: wait for them to be
committed, and never unstage them. Then:

```text
git merge --no-ff first-screen -m "merge(screen): bring in the first edge screen"
python -m ruff check --no-cache src scripts tests
$env:PYTHONPATH = "src"; python -m pytest tests/scripts/test_first_screen_data.py tests/scripts/test_first_screen_features.py tests/scripts/test_first_screen_arms.py tests/scripts/test_first_screen_scoring.py tests/scripts/test_first_screen_stats.py -q
```

Ruff prints `All checks passed!` and the tests `155 passed` (`124 passed` before review round 1).
When the merge line prints an error
instead, or the commit-msg hook refuses the message, git can leave the merge in progress in the
shared tree (row 65): run `git merge --abort`, check that `git status --porcelain
--untracked-files=no` lists only the other session's files, and stop. Then take the helpers out
of the worktree and remove it:

```text
Remove-Item "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen\first_screen_*.py", "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen\first_screen_mutants.json", "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen\first-screen-brief-phase*.md"
git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen" status --porcelain
git worktree remove "C:\Users\Tatenda Bwerinofa\Projects\booksmart-first-screen"
git branch -d first-screen
```

The status line prints nothing; `git worktree remove` refuses a worktree holding any untracked
file that `.gitignore` does not cover (row 65), so a line there names a file to read before it is
deleted, never a reason for `--force`.

The runs below are made from `main`, never from the worktree: `run_psql` runs `docker compose` with
`--env-file .env.prod` from the tree the script sits in (row 28), and only `main` holds that file.

**6.6 (session): before the discovery run**, on `main`:

1. Write `git rev-parse HEAD` into STATUS as `H0`.
2. The fingerprint query returns exactly P2's three rows (GC, ES and NQ, with their row counts and
   md5 values). A difference is answer E of P15: stop, and nothing is scored.

   ```text
   docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -c "select left(instrument, 2) as product, count(*) as n_rows, md5(string_agg(concat_ws(',', timestamp, instrument, open, high, low, close, volume, bid_volume, ask_volume), ';' order by instrument, timestamp)) as fingerprint from public.minute_bars where timestamp < '2026-09-25T01:00:00+00:00' and created_at <= '2026-09-25T16:00:00+00:00' and ((left(instrument, 2) = 'GC' and timestamp >= '2026-03-31T22:00:00+00:00') or (left(instrument, 2) in ('ES', 'NQ') and timestamp >= '2026-05-31T22:00:00+00:00')) group by 1 order by 1;"
   ```

3. The holdout gate refuses before discovery, and the code is committed:

   ```text
   python scripts/first_screen.py --half holdout
   git status --porcelain -- scripts/first_screen.py scripts/first_screen_data.py scripts/first_screen_features.py scripts/first_screen_arms.py scripts/first_screen_scoring.py scripts/score_state_expectancy.py scripts/replay_ledger.py src/booksmart/research/signal_outcomes.py src/booksmart/research/episode_outcomes.py src/booksmart/signals/construction.py src/booksmart/products
   ```

   The first prints `refused: discovery uncommitted (P14)` and exits 1 (row 55); the second prints
   nothing. Its paths are `CODE`'s eleven entries as review round 1 widened them (Working note
   56); before the round it named the five screen scripts only.
4. The host has at least 1,000 MB free and its CPU reads below 90%:

   ```text
   [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1KB)
   ```

**6.7 (session): discovery, once.** In the background:

```text
cmd /c "python scripts/first_screen.py --half discovery > <scratchpad>\first-screen-discovery.log 2>&1"
```

Expect about two minutes: in row 57's timing run the three pulls with their admission took 9.3 s
and the three products' discovery scoring 48.2 s, and up to 12 permutation tests add a few seconds
each (row 33). It exits 0 and writes `tasks/first-screen-results.md` and
`tasks/first-screen-cells-discovery.csv`, which holds 121 lines: the header and 120 cells (row
58). A stop inside the run (the admitted lists differ,
or a traceback) writes nothing and is answer E. Commit both files at once, path-scoped:

```text
git add tasks/first-screen-results.md tasks/first-screen-cells-discovery.csv
git commit --only -m "tasks(screen): record the first screen's discovery" -- tasks/first-screen-results.md tasks/first-screen-cells-discovery.csv
```

Then check that discovery can't run twice:

```text
python scripts/first_screen.py --half discovery
```

It prints `refused: discovery spent (P14)`. Write the commit into STATUS's DONE. (Before review
round 1 this step also ran `git diff --name-only <H0> HEAD` over the five scripts; the holdout
gate now diffs from the head the discovery wrote into the results file, over all of `CODE`, so
the manual diff is dropped: Working note 57.)

**6.8 (session): the holdout, once, only after 6.7's commit.** The fingerprint query of 6.6 again
returns P2's rows; a difference is answer E. Then, in the background:

```text
cmd /c "python scripts/first_screen.py --half holdout > <scratchpad>\first-screen-holdout.log 2>&1"
```

- When no discovery cell passed, the log ends `refused: nothing passed (P14)` and nothing is
  written: the discovery section already says the holdout stays unspent (deliverable 8). Go to 6.9
  with answer C.
- Otherwise the run exits 0, appends a `## Holdout` section to the results file and writes
  `tasks/first-screen-cells-holdout.csv`, a header and one line per passed cell. Commit:

  ```text
  git add tasks/first-screen-cells-holdout.csv
  git commit --only -m "tasks(screen): record the first screen's holdout" -- tasks/first-screen-results.md tasks/first-screen-cells-holdout.csv
  python scripts/first_screen.py --half holdout
  ```

  The last prints `refused: holdout spent (P14)`. Write the commit into STATUS's DONE.

**6.9 (session): the records.**

1. `docs/market-dynamics-ledger.md` (tracked through `.gitignore:162`): one entry naming which of
   P15's answers applied, with the numbers the results file gives for each arm's `ALL` cell per
   product (`n`, `G`, mean net R, `t0`, `tc`, the bar), each passed cell's holdout numbers, the
   permutation tests' `p`, and the runs, labelled measured, with the results commit.
2. `docs/strategy-library.md` section 2 (tracked through `.gitignore:563`): one line pointing at
   `tasks/first-screen-results.md` and its commit. No status changes; they are the operator's.
3. Check the prose and commit the two files path-scoped:

   ```text
   python scripts/vale_changed.py
   git commit --only -m "docs(screen): record the first screen's result" -- docs/market-dynamics-ledger.md docs/strategy-library.md
   ```

   Vale reports no alert on the added lines.
4. This plan's STATUS: every commit in DONE, and `STATUS: complete`.

#### The helper files

File: `first_screen_extract.py`

```python
"""Write one file of the first screen from its block in the plan, byte for byte (plan rule 2)."""

import hashlib
import re
import sys
from pathlib import Path

PLAN = Path("tasks/first-screen-2026-09-25.md")
name = sys.argv[1]
text = PLAN.read_text(encoding="utf-8")
pattern = rf"^File: `{re.escape(name)}`\n\n```\w*\n(.*?)^```$"
(block,) = re.findall(pattern, text, re.S | re.M)
data = block.encode("utf-8")
Path(name).write_bytes(data)
blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
print(f"{name} {len(data)} bytes blob {blob}")
```

File: `first_screen_brief.py`

```python
"""Write the implementer's brief for one phase of the first screen (plan step 6.1).

Usage: python first_screen_brief.py <phase>
The brief holds the plan's rules and that phase's steps. Each code block is left out, because
first_screen_extract.py copies it from the plan.
"""

import re
import sys
from pathlib import Path

PLAN = Path("tasks/first-screen-2026-09-25.md")
INTRO = """# First edge screen, phase {n}: the implementer's brief

This directory is a git worktree on branch `first-screen`. Carry out every step below in order,
exactly as written, then stop. Where a step says "from its block below", the block is in the plan
`tasks/first-screen-2026-09-25.md`, not in this brief: the `python first_screen_extract.py` line
of that step copies it. Do not open the plan and do not type any code.

"""


def section(text, heading):
    start = text.index(heading)
    ends = [i for i in (text.find("\n### ", start + 1), text.find("\n## ", start + 1)) if i != -1]
    return text[start:min(ends)].rstrip("\n") + "\n"


phase = sys.argv[1]
text = PLAN.read_text(encoding="utf-8")
body = section(text, f"### Phase {phase}:")
body = re.sub(r"^File: `[^`]+`\n\n```\w*\n.*?^```\n", "", body, flags=re.S | re.M)
brief = INTRO.format(n=phase) + section(text, "### Rules for every implementer phase") + "\n" + body
out = Path(f"first-screen-brief-phase{phase}.md")
out.write_text(brief, encoding="utf-8", newline="\n")
print(f"{out} {len(brief.splitlines())} lines, {brief.count('```text')} command blocks")
```

File: `first_screen_mutate.py`

```python
"""Run the first screen's mutation table in a committed worktree (plan step 6.2).

Usage: python first_screen_mutate.py <mutants.json> <worktree>

Each mutant replaces one exact text, found exactly once, runs the test file it names, and puts
the file's original bytes back before the next mutant. A mutant is KILLED only when a failed
test's name contains its killer. A mutant that stops the test file from importing is an ERROR,
never a kill. Exit status 0 means every mutant was killed and the worktree is clean.
"""

import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ElementTree
from pathlib import Path


def dirty(tree):
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=no"],
        cwd=tree, capture_output=True, text=True, check=True,
    )
    return status.stdout.strip()


def run_tests(tree, test, report):
    env = dict(os.environ, PYTHONPATH=str(tree / "src"))
    report.unlink(missing_ok=True)
    subprocess.run(
        [sys.executable, "-m", "pytest", test, "-q", "-p", "no:cacheprovider", "--tb=no",
         f"--junit-xml={report}"],
        cwd=tree, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if not report.exists():
        return [], ["pytest wrote no report"]
    failed, errors = [], []
    for case in ElementTree.parse(report).getroot().iter("testcase"):
        if case.find("failure") is not None:
            failed.append(case.get("name"))
        elif case.find("error") is not None:
            errors.append(case.get("name"))
    return failed, errors


def mutate(tree, mutant, report):
    path = tree / mutant["file"]
    original = path.read_bytes()
    text = original.decode("utf-8")
    crlf = "\r\n" in text
    text = text.replace("\r\n", "\n")
    if text.count(mutant["find"]) != 1:
        return "NOT APPLIED", []
    changed = text.replace(mutant["find"], mutant["replace"])
    if crlf:
        changed = changed.replace("\n", "\r\n")
    path.write_bytes(changed.encode("utf-8"))
    try:
        failed, errors = run_tests(tree, mutant["test"], report)
    finally:
        path.write_bytes(original)
    if errors:
        return "ERROR", errors
    if any(mutant["killer"] in name for name in failed):
        return "KILLED", failed
    return "SURVIVED", failed


def main():
    mutants = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    tree = Path(sys.argv[2]).resolve()
    if dirty(tree):
        raise SystemExit("refused: the worktree has uncommitted changes")
    report = Path(tempfile.mkdtemp()) / "mutant.xml"
    killed = 0
    for mutant in mutants:
        verdict, names = mutate(tree, mutant, report)
        killed += verdict == "KILLED"
        print(f"{verdict}: {mutant['name']} (killer {mutant['killer']}); failed {names}", flush=True)
    left = dirty(tree)
    print(f"killed {killed} of {len(mutants)}; worktree {'DIRTY ' + left if left else 'clean'}")
    sys.exit(0 if killed == len(mutants) and not left else 1)


main()
```

The mutation table: each mutant names the file it changes, the exact text it finds once and its
replacement, the test file to run, and the test whose name must be among the failures. A killer
ending in `[` names a parametrized test by its id prefix.

File: `first_screen_mutants.json`

```json
[
{"name": "late rows read", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "        f\"AND created_at <= '{DATA_AS_OF.isoformat()}' \"\n", "replace": "", "killer": "test_pull_reads_only_rows_written_by_data_as_of"},
{"name": "pull past PULL_END", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "        f\"AND timestamp < '{PULL_END.isoformat()}' \"\n", "replace": "", "killer": "test_pull_reads_only_rows_written_by_data_as_of"},
{"name": "delta sign reversed", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "float(bid) - float(ask)", "replace": "float(ask) - float(bid)", "killer": "test_parse_bars_reads_delta_as_bid_minus_ask"},
{"name": "trading date without the shift", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "return (at.astimezone(tz) + SESSION_SHIFT).date()", "replace": "return at.astimezone(tz).date()", "killer": "test_trading_date_and_session_minute"},
{"name": "halt not skipped", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "        skipped.update(range(clock_minute(start), clock_minute(end)))\n", "replace": "        pass\n", "killer": "test_es_grid_skips_the_halt_and_a_hole_runs_across_it"},
{"name": "hole of 15 excluded", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "if longest_hole(present[day], grid) > MAX_HOLE:", "replace": "if longest_hole(present[day], grid) >= MAX_HOLE:", "killer": "test_admission_applies_the_hole_the_volume_and_the_expiry_week"},
{"name": "no hole test", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "        if longest_hole(present[day], grid) > MAX_HOLE:\n            continue\n", "replace": "", "killer": "test_admission_applies_the_hole_the_volume_and_the_expiry_week"},
{"name": "no volume share", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "        if total < MIN_VOLUME_SHARE * median:\n            continue\n", "replace": "", "killer": "test_admission_applies_the_hole_the_volume_and_the_expiry_week"},
{"name": "no expiry week", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "        if week is not None and week[0] <= day <= week[1]:\n            continue\n", "replace": "", "killer": "test_admission_applies_the_hole_the_volume_and_the_expiry_week"},
{"name": "front is the thinner contract", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "if day not in front or total >= front[day][1]:", "replace": "if day not in front or total <= front[day][1]:", "killer": "test_admission_applies_the_hole_the_volume_and_the_expiry_week"},
{"name": "warm-up scored", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "    scored = days[WARMUP:]\n", "replace": "    scored = days\n", "killer": "test_split_matches_p6"},
{"name": "holdout is the first third", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "return Split(tuple(days[:WARMUP]), tuple(scored[:cut]), tuple(scored[cut:]))", "replace": "return Split(tuple(days[:WARMUP]), tuple(scored[len(scored) - cut:]), tuple(scored[:len(scored) - cut]))", "killer": "test_split_matches_p6"},
{"name": "half_days returns discovery for anything", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "    if half == \"holdout\":\n        return split.holdout\n", "replace": "", "killer": "test_half_days_keeps_the_halves_apart"},
{"name": "check_admitted ignores the contract", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "    if computed == frozen:\n", "replace": "    if [d for d, _ in computed] == [d for d, _ in frozen]:\n", "killer": "test_check_admitted_stops_on_one_changed_date_or_contract"},
{"name": "check_admitted never stops", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "    raise SystemExit(f\"{product}: admitted sessions differ", "replace": "    return None and SystemExit(f\"{product}: admitted sessions differ", "killer": "test_check_admitted_stops_on_one_changed_date_or_contract"},
{"name": "session bars keyed by the New York calendar date", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "        key = (trading_date(bar.at, tz), bar.instrument)\n", "replace": "        key = (bar.at.astimezone(tz).date(), bar.instrument)\n", "killer": "test_session_bars_keep_the_contract_from_the_evening_before"},
{"name": "session bars of every contract", "file": "scripts/first_screen_data.py", "test": "tests/scripts/test_first_screen_data.py", "find": "        key = (trading_date(bar.at, tz), bar.instrument)\n", "replace": "        key = (trading_date(bar.at, tz), admitted[0][1])\n", "killer": "test_session_bars_keep_the_contract_from_the_evening_before"},
{"name": "f1 no extension", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "if sigma is None or top.high - bars[o].low < F1_K * sigma:", "replace": "if sigma is None:", "killer": "test_f1_needs_the_extension"},
{"name": "f1 no paid-less", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "if not _paid_less(bars, o, x) or not _paused(ctx, x + 60):", "replace": "if not _paused(ctx, x + 60):", "killer": "test_f1_needs_the_second_half_to_pay_less"},
{"name": "f1 no pause", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "if not _paid_less(bars, o, x) or not _paused(ctx, x + 60):", "replace": "if not _paid_less(bars, o, x):", "killer": "test_f1_needs_the_pause"},
{"name": "f1 no cancel", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "if s is None or any(bar.high > top.high for _, bar in _present(bars, x + 1, s + 15)):", "replace": "if s is None:", "killer": "test_f1_is_cancelled"},
{"name": "f1 cancel reads the entry minute", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "_present(bars, x + 1, s + 15)", "replace": "_present(bars, x + 1, s + 16)", "killer": "test_a_firing_survives_any_change_from_its_trigger_end[F1"},
{"name": "f4 no cancel", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "if s is None or any(_f4_starts(ctx, n) for n in range(e, min(s + 5, len(bars)))):", "replace": "if s is None:", "killer": "test_f4_is_cancelled"},
{"name": "M12 f4 stop over [b, s+10)", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "stop = max(bar.high for _, bar in _present(bars, b, s + 5))", "replace": "stop = max(bar.high for _, bar in _present(bars, b, s + 10))", "killer": "test_f4_fires_short"},
{"name": "a4 no flow", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "if c is None or shape(c) not in A4_SHAPES or flow(c, \"LONG\") != \"AGAINST\":", "replace": "if c is None or shape(c) not in A4_SHAPES:", "killer": "test_a4_needs_flow_against_and_a_level_within_reach[10.0"},
{"name": "a4 no level", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "        if _near_level(ctx, s, c.low, c.close):\n", "replace": "        if True:\n", "killer": "test_a4_needs_flow_against_and_a_level_within_reach[-10.0"},
{"name": "a5 no trend", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "if trend_side(ctx.features, ctx.norms, p) != \"LONG\":", "replace": "if False:", "killer": "test_a5_needs_the_trend_and_a_pullback_of_size[norm_values0"},
{"name": "a5 no pullback size", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "if size is None or pullback >= 0 or abs(pullback) < size:", "replace": "if size is None or pullback >= 0:", "killer": "test_a5_needs_the_trend_and_a_pullback_of_size[norm_values1"},
{"name": "a5 low reads the entry minute", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "low = min(bar.low for _, bar in _present(bars, p + 1, s + 5))", "replace": "low = min(bar.low for _, bar in _present(bars, p + 1, s + 6))", "killer": "test_a_firing_survives_any_change_from_its_trigger_end[A5"},
{"name": "f4 stop reads the entry minute", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "stop = max(bar.high for _, bar in _present(bars, b, s + 5))", "replace": "stop = max(bar.high for _, bar in _present(bars, b, s + 6))", "killer": "test_a_firing_survives_any_change_from_its_trigger_end[F4"},
{"name": "a4 candle reads past its close", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "        c = candle(bars, s, 15)\n        if c is None or shape(c)", "replace": "        c = candle(bars, s, 16)\n        if c is None or shape(c)", "killer": "test_a_firing_survives_any_change_from_its_trigger_end[A4"},
{"name": "mirror keeps the stop sign", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "stop_level=-firing.stop_level", "replace": "stop_level=firing.stop_level", "killer": "test_a4_mirror_fires_short"},
{"name": "M10 vwap reads t0", "file": "scripts/first_screen_features.py", "test": "tests/scripts/test_first_screen_features.py", "find": "before = [bar for bar in session.bars[:t0] if bar is not None]", "replace": "before = [bar for bar in session.bars[: t0 + 1] if bar is not None]", "killer": "test_vwap_reads_only_bars_before_t0"},
{"name": "M1 norms include k", "file": "scripts/first_screen_features.py", "test": "tests/scripts/test_first_screen_features.py", "find": "return history[k - NORM_SESSIONS : k]", "replace": "return history[k - NORM_SESSIONS + 1 : k + 1]", "killer": "test_norms_come_from_the_twenty_sessions_before_k"},
{"name": "rolling carries a missing first bar", "file": "scripts/first_screen_features.py", "test": "tests/scripts/test_first_screen_features.py", "find": "        if first is None or last is None:\n            continue\n", "replace": "        if last is None:\n            continue\n        first = first or last\n", "killer": "test_rolling_values_need_both_end_bars"},
{"name": "flow reads colour", "file": "scripts/first_screen_features.py", "test": "tests/scripts/test_first_screen_features.py", "find": "if (c.delta > 0) == (side == \"LONG\"):", "replace": "if (c.delta > 0) == (c.close > c.open):", "killer": "test_flow_reads_delta_against_the_side_not_the_colour"},
{"name": "trend ignores size", "file": "scripts/first_screen_features.py", "test": "tests/scripts/test_first_screen_features.py", "find": "    if abs(ret) < ret_norm or abs(delta) < delta_norm:\n        return None\n", "replace": "", "killer": "test_trend_side_needs_both_signs_and_both_sizes"},
{"name": "M3 control from the same session", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "if c.day != trade.day and (trade.arm", "replace": "if (trade.arm", "killer": "test_control_is_drawn_only_from_other_sessions"},
{"name": "M4 window not cut at a hole", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "        if _hole(window[-1].at, bar.at, hours):\n            return window, False\n", "replace": "", "killer": "test_window_is_cut_before_more_than_fifteen_open_minutes_without_a_bar[16"},
{"name": "M5 ambiguous scored zero", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "return Outcome(kind, -1.0, score.stop_hit_at)", "replace": "return Outcome(kind, -1.0 if kind == \"STOP\" else 0.0, score.stop_hit_at)", "killer": "test_bracket_scores_each_way_a_race_can_end[LONG-prices2"},
{"name": "M6 no cost", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "return gross - COST_TICKS * tick / d", "replace": "return gross", "killer": "test_net_r_charges_two_ticks_over_the_stop_distance"},
{"name": "M7 overlapping entry at the exit minute", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "trade.entry_at > taken[-1].exit_at", "replace": "trade.entry_at >= taken[-1].exit_at", "killer": "test_one_trade_at_a_time_across_both_sides"},
{"name": "M8 no stop floor", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "d = max(risk, STOP_FLOOR_T3 * t3)", "replace": "d = risk", "killer": "test_geometry_floors_the_stop_at_two_thirds_of_t3"},
{"name": "control trend read at the entry minute", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "trend_side(ctx.features, ctx.norms, minute - 1)", "replace": "trend_side(ctx.features, ctx.norms, minute)", "killer": "test_pool_reads_the_trend_at_the_minute_before_each_bar"},
{"name": "A5 control without the trend filter", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "(trade.arm != \"A5\" or c.trend == trade.side)", "replace": "True", "killer": "test_a5_control_keeps_only_bars_whose_trend_is_the_trades_side"},
{"name": "trend filter on every arm", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "(trade.arm != \"A5\" or c.trend == trade.side)", "replace": "c.trend == trade.side", "killer": "test_a5_control_keeps_only_bars_whose_trend_is_the_trades_side"},
{"name": "no tail hole", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "return window, end <= PULL_END and not _hole(window[-1].at, end, hours)", "replace": "return window, end <= PULL_END", "killer": "test_window_holds_240_minutes_and_is_incomplete_when_its_tape_stops_early[224"},
{"name": "no pull-end check", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "return window, end <= PULL_END and not _hole(window[-1].at, end, hours)", "replace": "return window, not _hole(window[-1].at, end, hours)", "killer": "test_window_ending_after_the_pull_end_is_incomplete"},
{"name": "window reads the bar at entry plus 240", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "bisect_left(tape.stamps, end, lo=index)", "replace": "bisect_left(tape.stamps, end + MINUTE, lo=index)", "killer": "test_window_holds_240_minutes_and_is_incomplete_when_its_tape_stops_early[300"},
{"name": "hole threshold at 15", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "    if missing <= MAX_HOLE:\n        return False\n    return sum(hours.is_open(last + k * MINUTE) for k in range(1, missing + 1)) > MAX_HOLE", "replace": "    if missing < MAX_HOLE:\n        return False\n    return sum(hours.is_open(last + k * MINUTE) for k in range(1, missing + 1)) >= MAX_HOLE", "killer": "test_window_is_cut_before_more_than_fifteen_open_minutes_without_a_bar[15"},
{"name": "hole counts closed minutes", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "return sum(hours.is_open(last + k * MINUTE) for k in range(1, missing + 1)) > MAX_HOLE", "replace": "return missing > MAX_HOLE", "killer": "test_window_crosses_the_daily_break_on_the_same_contract"},
{"name": "entry slack six", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "ENTRY_SLACK = 5", "replace": "ENTRY_SLACK = 6", "killer": "test_a_firing_with_no_bar_in_its_entry_minutes_is_dropped[600"},
{"name": "timeout sign ignored", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "return Outcome(\"TIMEOUT\", sign * (window[-1].close - entry) / d, window[-1].at)", "replace": "return Outcome(\"TIMEOUT\", (window[-1].close - entry) / d, window[-1].at)", "killer": "test_bracket_scores_each_way_a_race_can_end[SHORT"},
{"name": "no-control trade kept", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "        if control is not None:\n            kept.append(replace(trade, control=control))", "replace": "        kept.append(replace(trade, control=control))", "killer": "test_a_trade_without_a_scorable_control_is_dropped"},
{"name": "pass without tc", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "        and t0 >= bar\n        and tc >= bar\n", "replace": "        and t0 >= bar\n", "killer": "changes1-4.0-3.9-False"},
{"name": "pass without t0", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "        and t0 >= bar\n        and tc >= bar\n", "replace": "        and tc >= bar\n", "killer": "changes2-3.9-4.0-False"},
{"name": "pass without net above zero", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "        and stats.e_net > 0\n", "replace": "", "killer": "changes3-4.0-4.0-False"},
{"name": "pass without net above control", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "        and stats.e_net > stats.e_ctrl\n", "replace": "", "killer": "changes4-4.0-4.0-False"},
{"name": "pass without eligibility", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "        eligible(stats)\n        and stats.e_net > 0\n", "replace": "        stats.e_net > 0\n", "killer": "changes5-4.0-4.0-False"},
{"name": "CR1 factor omitted", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "return z * sqrt((sessions - 1) / sessions)", "replace": "return z", "killer": "test_the_cr1_factor_decides_a_cell_just_over_the_bar[0.25-False]"},
{"name": "bar without Bonferroni", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "student_t.isf(ALPHA / family, sessions - 1)", "replace": "student_t.isf(ALPHA, sessions - 1)", "killer": "test_the_bar_is_bonferroni_over_the_family"},
{"name": "holdout family 132", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "return FAMILY if only is None else len(only)", "replace": "return FAMILY", "killer": "test_the_holdout_family_is_the_number_of_passed_cells"},
{"name": "cash open bucket edge", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "if minute < CASH_OPEN:", "replace": "if minute <= CASH_OPEN:", "killer": "test_bucket_edges_follow_p11"},
{"name": "weekday of the entry's calendar date", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "WEEKDAYS[trade.day.weekday()]", "replace": "WEEKDAYS[trade.entry_at.weekday()]", "killer": "test_a_trade_counts_in_all_its_bucket_and_its_trading_weekday"},
{"name": "slot statistic unweighted", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "np.sum(counts[held] * (means - values.mean()) ** 2)", "replace": "np.sum((means - values.mean()) ** 2)", "killer": "test_the_slot_statistic_weights_each_slot_by_its_count"},
{"name": "permutation across sessions", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "shuffled = values[np.lexsort((rng.random(len(values)), sessions))]", "replace": "shuffled = values[rng.permutation(len(values))]", "killer": "test_the_permutation_p_is_one_when_each_session_trades_in_one_slot"},
{"name": "permutation without the sort by session", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    values, slots, sessions = values[order], slots[order], sessions[order]\n", "replace": "", "killer": "test_the_permutation_p_is_one_when_each_session_trades_in_one_slot"},
{"name": "p without the plus one", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "return (1 + reached) / (PERMUTATIONS + 1)", "replace": "return reached / PERMUTATIONS", "killer": "test_a_slot_test_passes_at_the_permutation_floor"},
{"name": "no shuffle", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "shuffled = values[np.lexsort((rng.random(len(values)), sessions))]", "replace": "shuffled = values", "killer": "test_a_slot_test_passes_at_the_permutation_floor"},
{"name": "slot pass level without Bonferroni", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "p <= ALPHA / family, trades)", "replace": "p <= ALPHA, trades)", "killer": "test_a_slot_test_fails_between_the_bonferroni_level_and_five_percent"},
{"name": "slot tested at 29 trades", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "if len(members) < MIN_SLOT_ROWS:", "replace": "if len(members) < MIN_SLOT_ROWS - 1:", "killer": "test_slots_under_30_trades_are_reported_and_not_tested"},
{"name": "slot untested at 30 trades", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "if len(members) < MIN_SLOT_ROWS:", "replace": "if len(members) <= MIN_SLOT_ROWS:", "killer": "test_slots_under_30_trades_are_reported_and_not_tested"},
{"name": "runs mean without the one", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "z = (runs - 2 * n1 * n2 / n - 1)", "replace": "z = (runs - 2 * n1 * n2 / n)", "killer": "test_runs_count_the_runs_the_streaks_and_z"},
{"name": "runs z without the variance guard", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "/ sqrt(variance) if variance > 0 else None", "replace": "/ sqrt(variance)", "killer": "test_runs_have_no_z_without_a_variance"},
{"name": "session wins at zero", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "fmean(by_day[day]) > 0", "replace": "fmean(by_day[day]) >= 0", "killer": "test_a_session_wins_when_its_mean_net_r_is_above_zero"},
{"name": "chance expectation without the tests", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "return (eligible_cells + tests_run) * ALPHA / family", "replace": "return eligible_cells * ALPHA / family", "killer": "test_the_chance_expectation_counts_eligible_cells_and_tests_run"},
{"name": "discovery twice", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    if discovery_done:\n        return \"discovery spent\"\n", "replace": "", "killer": "True-dirty0-discovery"},
{"name": "discovery on uncommitted code", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    if dirty:\n        return \"code uncommitted\"\n", "replace": "", "killer": "False-dirty1-code"},
{"name": "holdout before the discovery commit", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    if not committed:\n        return \"discovery uncommitted\"\n", "replace": "", "killer": "False-changed0-False-passed0-discovery"},
{"name": "holdout on changed code", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    if changed:\n        return \"code changed\"\n", "replace": "", "killer": "True-changed1-False-passed1-code"},
{"name": "holdout twice", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    if holdout_done:\n        return \"holdout spent\"\n", "replace": "", "killer": "True-changed2-True-passed2-holdout"},
{"name": "holdout with nothing passed", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    if not passed:\n        return \"nothing passed\"\n", "replace": "", "killer": "True-changed3-False-passed3-nothing"},
{"name": "M2 contexts from both halves", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "if sessions[k].day in days", "replace": "if k >= 20", "killer": "test_each_half_trades_only_its_own_sessions"},
{"name": "holdout scores every cell", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "if only is None or (arm, run.product, cell) in only:", "replace": "if True:", "killer": "test_discovery_reports_every_cell_and_the_holdout_only_the_passed_ones"},
{"name": "csv passed column reads eligibility", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "_yes(s is not None and eligible(s)), _yes(r.passed)]", "replace": "_yes(s is not None and eligible(s)), _yes(s is not None and eligible(s))]", "killer": "test_passed_cells_reads_back_what_the_csv_wrote"},
{"name": "trades kept without a control", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "trades[arm], dropped[\"no control\"] = with_controls(taken, pool, tapes, hours, tick)", "replace": "trades[arm], dropped[\"no control\"] = taken, 0", "killer": "test_each_half_trades_only_its_own_sessions"},
{"name": "holdout runs permutation tests", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    tests = []\n    if half == \"discovery\":\n", "replace": "    tests = []\n    if True:\n", "killer": "test_permutation_tests_run_in_discovery_on_eligible_all_cells_only"},
{"name": "permutation tests on every cell", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "if r.cell == \"ALL\" and r.stats is not None and eligible(r.stats)", "replace": "if r.stats is not None and eligible(r.stats)", "killer": "test_permutation_tests_run_in_discovery_on_eligible_all_cells_only"},
{"name": "permutation tests on ineligible cells", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "if r.cell == \"ALL\" and r.stats is not None and eligible(r.stats)", "replace": "if r.cell == \"ALL\" and r.stats is not None", "killer": "test_permutation_tests_run_in_discovery_on_eligible_all_cells_only"},
{"name": "prior is the session itself", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "            sessions[k - 1],\n", "replace": "            sessions[k],\n", "killer": "test_each_detector_sees_the_session_before_and_norms_of_the_twenty_before"},
{"name": "prior is None", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "            sessions[k - 1],\n", "replace": "            None,\n", "killer": "test_each_detector_sees_the_session_before_and_norms_of_the_twenty_before"},
{"name": "norms include session k at the call site", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "norms_for(prior_window(history, k))", "replace": "norms_for(prior_window(history, k + 1))", "killer": "test_each_detector_sees_the_session_before_and_norms_of_the_twenty_before"},
{"name": "level target scored at 2R", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "Outcome(\"TARGET\", reach / d, ", "replace": "Outcome(\"TARGET\", TARGET_R, ", "killer": "test_bracket_exits_at_the_touch_and_scores_a_level_at_its_reach[3.0-touch0"},
{"name": "target exit at the window end", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "reach / d, score.target_hit_at[0])", "replace": "reach / d, window[-1].at)", "killer": "test_bracket_exits_at_the_touch_and_scores_a_level_at_its_reach[3.0-touch0"},
{"name": "stop exit at the window end", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "return Outcome(kind, -1.0, score.stop_hit_at)", "replace": "return Outcome(kind, -1.0, window[-1].at)", "killer": "test_bracket_exits_at_the_touch_and_scores_a_level_at_its_reach[3.0-touch1"},
{"name": "control ignores the trade's reach", "file": "scripts/first_screen_scoring.py", "test": "tests/scripts/test_first_screen_scoring.py", "find": "trade.side, trade.d, trade.reach, hours)", "replace": "trade.side, trade.d, 2 * trade.d, hours)", "killer": "test_control_races_the_trades_own_target_distance"},
{"name": "mirror keeps the real prior", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "prior = None if ctx.prior is None else mirror(ctx.prior)", "replace": "prior = ctx.prior", "killer": "test_a4_reaches_the_prior_sessions_extremes_on_both_sides[candle1"},
{"name": "mirror keeps the real features", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "features=features_of(session), prior=prior", "replace": "prior=prior", "killer": "test_the_flipped_session_fires_the_other_side_at_the_flipped_levels[F4"},
{"name": "f1 trigger ignores the flow", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "shape(c) == \"SELLERS_IN_CONTROL\" and flow(c, \"SHORT\") == \"WITH\"", "replace": "shape(c) == \"SELLERS_IN_CONTROL\"", "killer": "test_f1_needs_sellers_hitting_bids_on_the_trigger_candle"},
{"name": "a4 drops the defended low", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "A4_SHAPES = (\"BUYERS_IN_CONTROL\", \"BUYERS_DEFENDED_LOW\")", "replace": "A4_SHAPES = (\"BUYERS_IN_CONTROL\",)", "killer": "test_a4_fires_on_a_defended_low"},
{"name": "a5 fires more than once per pullback high", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "if not (5 <= s - p <= 30) or p in fired:", "replace": "if not (5 <= s - p <= 30):", "killer": "test_a5_fires_once_per_pullback_high"},
{"name": "f4 end ignores the median", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "(d15 <= 0 or (median is not None and d15 < median))", "replace": "(d15 <= 0)", "killer": "test_f4_ends_the_episode_when_the_flow_falls_below_its_median"},
{"name": "a5 trend read at the trigger", "file": "scripts/first_screen_arms.py", "test": "tests/scripts/test_first_screen_arms.py", "find": "trend_side(ctx.features, ctx.norms, p) != \"LONG\"", "replace": "trend_side(ctx.features, ctx.norms, s - 1) != \"LONG\"", "killer": "test_a5_reads_the_trend_at_the_pullback_high"},
{"name": "vwap from the close", "file": "scripts/first_screen_features.py", "test": "tests/scripts/test_first_screen_features.py", "find": "sum((bar.high + bar.low + bar.close) / 3 * bar.volume for bar in before)", "replace": "sum(bar.close * bar.volume for bar in before)", "killer": "test_vwap_weights_the_typical_price_by_volume"},
{"name": "code list drops score_state_expectancy", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    \"scripts/score_state_expectancy.py\",\n", "replace": "", "killer": "calls[scripts/score_state_expectancy.py]"},
{"name": "code list drops replay_ledger", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    \"scripts/replay_ledger.py\",\n", "replace": "", "killer": "calls[scripts/replay_ledger.py]"},
{"name": "code list drops signal_outcomes", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    \"src/booksmart/research/signal_outcomes.py\",\n", "replace": "", "killer": "calls[src/booksmart/research/signal_outcomes.py]"},
{"name": "code list drops episode_outcomes", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    \"src/booksmart/research/episode_outcomes.py\",\n", "replace": "", "killer": "calls[src/booksmart/research/episode_outcomes.py]"},
{"name": "code list drops construction", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    \"src/booksmart/signals/construction.py\",\n", "replace": "", "killer": "calls[src/booksmart/signals/construction.py]"},
{"name": "code list drops products", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    \"src/booksmart/products\",\n", "replace": "", "killer": "calls[src/booksmart/products/base.py]"},
{"name": "holdout diffs from the csv commit", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "        ran_at = RAN_AT.search((ROOT_DIR / RESULTS).read_text(encoding=\"utf-8\"))[1]\n", "replace": "        (ran_at,) = git_lines(\"log\", \"-1\", \"--format=%H\", \"--\", CELLS_CSV[\"discovery\"])\n", "killer": "test_the_holdout_refuses_code_committed_after_the_discovery_ran"},
{"name": "gate ignores untracked outputs", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "committed = len(tracked) == len(outputs) and not", "replace": "committed = not", "killer": "test_the_holdout_gate_reads_git_and_the_committed_csv[state1"},
{"name": "gate ignores dirty outputs", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "committed = len(tracked) == len(outputs) and not git_lines(\"status\", \"--porcelain\", \"--\", *outputs)", "replace": "committed = len(tracked) == len(outputs)", "killer": "test_the_holdout_gate_reads_git_and_the_committed_csv[state2"},
{"name": "gate ignores dirty code", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    changed = git_lines(\"status\", \"--porcelain\", \"--\", *CODE)\n    passed", "replace": "    changed = []\n    passed", "killer": "test_the_holdout_gate_reads_git_and_the_committed_csv[state3"},
{"name": "p7 never stops", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    if live != P7[product]:\n", "replace": "    if False:\n", "killer": "test_a_run_stops_when_t3_differs_from_p7"},
{"name": "p7 not checked by the run", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "    tick, t3 = check_p7(product)\n", "replace": "    tick, t3 = LOCKED_PRODUCT_PARAMS[product][\"tick\"], t3_distance(product)\n", "killer": "test_a_run_stops_when_t3_differs_from_p7"},
{"name": "discovery reads holdout bars", "file": "scripts/first_screen.py", "test": "tests/scripts/test_first_screen_stats.py", "find": "        bars = [bar for bar in bars if bar.at < cut]\n", "replace": "", "killer": "test_a_discovery_window_ends_where_the_holdout_begins"}
]
```

### Phase R1: review fixes

This phase applies review round 1's fixes to the five files phases 2 to 5 wrote. Each file's block
is still where its phase put it, now in its revised form, and the extractor finds it by its path,
so every step below says "from its block in the plan". Rules 1 to 6 hold, with three differences,
because this phase changes files that already exist:

- **Commit output (rule 4).** Each commit prints the `[first-screen <short id>] <the message>` line
  and then the exact changed line the step names, for example
  ` 1 file changed, 98 insertions(+), 3 deletions(-)`. It prints no `create mode` line.
- **Steps R1.1 to R1.3 have no red state (rule 5).** Their tests pin behaviour the code already
  has, so the file passes as soon as it is written. The expected output is the count of passes the
  step names, not `1 error in`.
- **Step R1.4's red is a count of failures (rule 5).** The module it tests exists, so the run
  collects and ends with `10 failed, 43 passed in`, and the ten `FAILED` lines name exactly the
  tests the step lists.

In a replay of these steps on this host, each pytest command took 2.6 to 9.8 seconds of wall time
(Premises row 83). Five commits in all; after the last one, stop.

**Step R1.1 (test only).** Write `tests/scripts/test_first_screen_arms.py` from its block in the
plan:

```text
python first_screen_extract.py tests/scripts/test_first_screen_arms.py
```

Expected: `tests/scripts/test_first_screen_arms.py 10154 bytes blob ad30919dc3fed75a5d15dfaa6972eb64d8cd0892`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_arms.py -q -p no:cacheprovider
```

Expected: `29 passed`. Then:

```text
python -m ruff check --no-cache tests/scripts/test_first_screen_arms.py
```

Expected: `All checks passed!`. Commit:

```text
git add tests/scripts/test_first_screen_arms.py
git commit -m "test(screen): pin the detector clauses and the mirror"
```

Expected: ` 1 file changed, 98 insertions(+), 3 deletions(-)` under the `[first-screen ...]` line.

**Step R1.2 (test only).** Write `tests/scripts/test_first_screen_features.py` from its block in
the plan:

```text
python first_screen_extract.py tests/scripts/test_first_screen_features.py
```

Expected: `tests/scripts/test_first_screen_features.py 8122 bytes blob c7366378d72b200483cd2518b406ac99eab80245`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_features.py -q -p no:cacheprovider
```

Expected: `31 passed`. Then:

```text
python -m ruff check --no-cache tests/scripts/test_first_screen_features.py
```

Expected: `All checks passed!`. Commit:

```text
git add tests/scripts/test_first_screen_features.py
git commit -m "test(screen): pin vwap on the typical price"
```

Expected: ` 1 file changed, 5 insertions(+)` under the `[first-screen ...]` line.

**Step R1.3 (test only).** Write `tests/scripts/test_first_screen_scoring.py` from its block in
the plan:

```text
python first_screen_extract.py tests/scripts/test_first_screen_scoring.py
```

Expected: `tests/scripts/test_first_screen_scoring.py 9386 bytes blob 57265b30e3bc8da8ce1721b15358f6c5c67fdcb4`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_scoring.py -q -p no:cacheprovider
```

Expected: `27 passed`. Then:

```text
python -m ruff check --no-cache tests/scripts/test_first_screen_scoring.py
```

Expected: `All checks passed!`. Commit:

```text
git add tests/scripts/test_first_screen_scoring.py
git commit -m "test(screen): pin bracket level exits and control reach"
```

Expected: ` 1 file changed, 20 insertions(+)` under the `[first-screen ...]` line.

**Step R1.4 (red).** Write `tests/scripts/test_first_screen_stats.py` from its block in the plan:

```text
python first_screen_extract.py tests/scripts/test_first_screen_stats.py
```

Expected: `tests/scripts/test_first_screen_stats.py 14939 bytes blob aaf203c9694fc812b3bf331238cefe023c17f9cd`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_stats.py -q -p no:cacheprovider
```

Expected: the run ends with `10 failed, 43 passed in`, and the `FAILED` lines name these ten tests
and no other:

- `test_the_holdout_refuses_code_committed_after_the_discovery_ran`
- `test_the_holdout_refuses_a_change_to_code_the_screen_calls`, six times, once for each of
  `scripts/score_state_expectancy.py`, `scripts/replay_ledger.py`,
  `src/booksmart/research/signal_outcomes.py`, `src/booksmart/research/episode_outcomes.py`,
  `src/booksmart/signals/construction.py` and `src/booksmart/products/base.py`
- `test_a_discovery_window_ends_where_the_holdout_begins`
- `test_p7_holds_the_live_tick_and_t3_of_each_product`
- `test_a_run_stops_when_t3_differs_from_p7`

Then:

```text
python -m ruff check --no-cache tests/scripts/test_first_screen_stats.py
```

Expected: `All checks passed!`. Commit:

```text
git add tests/scripts/test_first_screen_stats.py
git commit -m "test(screen): pin the screen wiring and its guards"
```

Expected: ` 1 file changed, 116 insertions(+)` under the `[first-screen ...]` line.

**Step R1.5 (green).** Write `scripts/first_screen.py` from its block in the plan:

```text
python first_screen_extract.py scripts/first_screen.py
```

Expected: `scripts/first_screen.py 20075 bytes blob 250a190c9d3c9259b72b4bf2c24c20a300fb63fb`.
Verify:

```text
python -m pytest -o "pythonpath=src ." tests/scripts/test_first_screen_stats.py -q -p no:cacheprovider
```

Expected: `53 passed`. Then:

```text
python -m ruff check --no-cache scripts/first_screen.py tests/scripts/test_first_screen_stats.py
```

Expected: `All checks passed!`. Commit:

```text
git add scripts/first_screen.py
git commit -m "fix(screen): close the guard and look-ahead gaps"
```

Expected: ` 1 file changed, 29 insertions(+), 7 deletions(-)` under the `[first-screen ...]` line.

Do not run `scripts/first_screen.py` itself: it reaches the database, which is the session's
(Phase 6). Stop here.

## Risks and escalation

**High-risk surface: none of the four, and two irreversible research steps.** The screen never
touches the live trading or emission path, adds no migration, changes nothing concurrent in the
product, and writes no production data. It reads `public.minute_bars` with one `COPY (SELECT ...)
TO STDOUT` per product (the extracted `scripts/first_screen_data.py:120-130`) and the fingerprint
`select` (row 72), both sent through the compose `exec` of `replay_ledger.PSQL` (row 28), and
writes only `tasks/` and `docs/` files. What it does have is two steps that can't be undone:
discovery (6.7) and the holdout (6.8) each run once, and a result seen can't be unseen. The closer
review goes there: the code review before discovery (Decision 17), the P14 guards driven through
every refusal (rows 55, 56 and 58), the fingerprint before each run (row 72), and both runs made
from `main` at a recorded `H0`.

| # | risk | what it would do | mitigation in this plan | escalation |
|---|---|---|---|---|
| R1 | An upsert or a backfill rewrites a row inside P2's window after 18:46Z | the fingerprint differs, and the screen would score data the pre-registration never saw | step 6.6 and step 6.8 each run the fingerprint before anything is scored; P2 filters on `created_at`; the fingerprint still held at 21:17:08Z (row 72) | answer E of P15: nothing is scored, and the plan is amended through review before anything reruns |
| R2 | P4 recomputed in Python differs from P5 | `check_admitted` stops the 6.7 run before any file is written (`main` in the extracted `scripts/first_screen.py:532-543` pulls, checks and scores every product before its first write) | P4 matched P5 on the real pull twice, for all three products (rows 57 and 69) | answer E |
| R3 | Holiday sessions shorter than the table's whole-day closure | a hole the forward window should cut at could be read as closed time | measured no effect in this window (rows 73 and 74, Working note 50) | none needed here; a later round on another window checks again |
| R4 | Free memory falls under the run | a pull or the scoring fails part way | peak working set 264 MB on the real pull (row 57); one product at a time (Decision 19); 6.6's last item reads at least 1,000 MB immediately before 6.7, because free memory swung between 1,065 and 2,446 MB in ten minutes (Working note 48) | wait; never stop another session's processes |
| R5 | Selection on noise over 132 tests | a cell passes discovery by chance | Bonferroni at `0.05 / 132`, both `t0` and `tc` over the bar (Decision 13), the slot test as one question per arm and product (P12), and a holdout that scores only passed cells (Decision 15) | a discovery pass that fails the holdout is answer B: recorded as not confirmed, and the arm isn't screened again on these sessions |
| R6 | The holdout is small (GC 31, ES 13, NQ 14 sessions, row 7) | a real edge can fail it for lack of power | none inside this screen: P6 fixes the split before any number exists, and answer B records a failed cell as not confirmed | a later round on sessions after this window is a new plan |
| R7 | The Cline route has no measured leg in this plan, and its shell is not known | a leg may fail to start, run a different shell, or stall | 6.0 item 1 probes `cline --version`, which proves only that the binary starts (`tasks/lessons.md:4218`, "shape the probe like the work"), so phase 1's leg is the first test of the route itself; every command is one line that runs unchanged in cmd, PowerShell and bash (Decision 22, rows 50 and 67); a leg is told to read output, not exit codes (Rule 3) | a failed probe or a classifier refusal of the dispatch goes to the operator; no fallback route is ruled |
| R8 | Cline kills a command at 30,000 ms | a step's pytest line dies on a loaded host | the longest step command took 14.1 s (row 47); legs start only below 90% CPU (Decision 23); a killed command is run by the session, and the leg is dispatched again from the step the session names (6.1 item 6) | when the session's own run prints something other than the step expects, 6.1 item 7 applies |
| R9 | A leg departs from its brief: types code, edits a test, stages another file | a wrong byte reaches a commit | every file comes from the extractor and its blob id is checked before and after the commit (Rule 2, 6.1 item 5); the branch goes back to the recorded commit (6.1 item 7) | a second departure goes to the operator |
| R10 | How Cline behaves on a refused or throttled model call is not measured | a leg can sit silent | 6.1 item 8: after 15 silent minutes, read the log and the process list before reading it as slow | OPEN until a leg has run |
| R11 | The `cline-free` tier's retention and training terms are unknown (`AGENTS.md:42`) | the brief and the plan's code reach an upstream provider under unknown terms | the brief carries no secret: a leg never reads `.env.prod`, and the worktree holds no copy (Decision 23) | the route is the operator's ruling; nothing for the session to decide |
| R12 | Another session shares `main` | a staged change of theirs blocks the merge (row 64); a refused merge message leaves `main` mid-merge (row 65) | 6.5 checks `git diff --cached --name-only` first, never unstages another session's files, and backs a failed merge out with `git merge --abort`; results are committed with `git commit --only` and their paths (6.7, 6.8, row 58) | wait for the other session's commit |
| R13 | The plan changes on `main` while the worktree reads it from its branch | a leg extracts an old block | 6.3 merges `main` into the branch (row 65), writes the helpers again, and checks their ids | a helper id other than the revised plan's is a plan fault, which goes to the planner (6.1 item 7) |
| R14 | Something else writes to the worktree during the mutation run, or the run is killed | mutants read as errors (Working note 40), or one stays applied (note 41) | 6.2 runs with no leg running and nothing else writing to `$wt`; its recovery line restores the one changed file | a `SURVIVED`, `ERROR` or `NOT APPLIED` line goes to the planner |
| R15 | `main`, `git_lines` and `run_psql` have no unit test (row 63); `holdout_gate` has one since review round 1, through a fake `git_lines` (Working note 62), so git's own output is never exercised by a test | a defect there shows only on the real run | the scratch drivers ran every refusal (rows 55 and 56) and `main`'s write path (row 58), and the blind pass sent the pull through the same `PSQL` list to the real database (row 57); the reviewer gets the list (6.3, rows 69 and 70) | a review finding in them goes through the fix loop |
| R16 | A block, an id, a count or a command in this plan is wrong | a phase stops mid-way | 6.1 item 7: the branch goes back to the recorded commit and the planner revises this plan before anything reruns | the planner; the CONTRACT changes only through an `**AMENDED:**` line once frozen |
| R17 | The review's fix loop runs long | each round moves blob ids, counts and mutants, and 6.2 reruns in full, about 11 minutes before round 1 (row 54) and about 20 after it (6.2) | from round three a finding that isn't a blocker becomes a `docs/work-inventory.md` row with a trigger (D564) | a blocker still blocks |
| R18 | Review round 1 widened `CODE` to six more paths, two of them shared product code (`src/booksmart/signals/construction.py`, `src/booksmart/products`) that other sessions commit to | a commit to any of them on `main` between the discovery run and the holdout run makes the holdout refuse with `code changed (P14)`, and the discovery is already spent | 6.8 runs straight after 6.7's commit; 6.6 item 3 checks the same paths are clean before discovery | answer E: nothing is scored, and the operator decides whether the change touched anything the screen computes before the plan is amended through review |
| R19 | The live tick or T3 of a product moves away from P7's values | `check_p7` stops the run with `<product>: tick and T3 ... differ from P7's` before any file is written (step R1.5's module) | P7 matched the live values when this plan was checked (row 20), and the test pins the three pairs (step R1.4) | answer E |

**Hard stops, in one place:** answer E (R1, R2, R18, R19); a failing or erroring test in the 6.0 baseline (a
STOP condition); a mutant that isn't killed (R14); a failed `cline --version` or a refused dispatch
(R7); a leg's second departure (R9); and any code starting before the operator's go in words.

## Working notes

Established, each with where it was read (HEAD `b5e366f6`):

1. Library section 2 (`docs/strategy-library.md:76-141`): the four arms, controls (F1, F4, A4: a
   random entry in the same 30-minute slot; A5: the 1h trend filter alone), products (GC from
   04-01, ES and NQ from 06-01), revisions 1 (F4 bar form, `:90-101`), 2 (F1 bar form, `:102-106`),
   4 (GC from 04-01, `:116-119`), 6 (N = 132, `:123-130`). Catalog section 5's holdout, geometry and
   timing cells stand (`:132-134`).
2. Catalog 2.6 (`tasks/combination-ideas-2026-09-24.md:205-218`): entry is the open of the minute
   after the trigger closes; stop beyond the structural invalidation, floored at 2/3 T3; target 2 R
   or a named reference, one of them; 4 h limit; clock buckets overnight 18:00-09:29, cash open
   09:30-10:29, midday 10:30-14:59, close 15:00-17:00, and day of week.
3. Catalog section 5 (`:960-983`): 10 cells per arm and product = pooled + 4 clock buckets + 5
   weekdays; the 46-slot permutation test within session date; a slot under 30 rows reported not
   tested; runs across sessions reported; SEs clustered by session date; pass = n >= 30 over >= 5
   sessions, E_net > 0, E_net - E_ctrl > 0, t over the Bonferroni bar.
4. Detail blocks: A4 `:353-360`, A5 `:362-374`, F1 `:571-580`, J1 `:669-674`; F4 is `:826`; R-A 12
   `research-orderflow.md:218-230`, R-A 16 `:274-286`, R-A 17 `:288-300`.
5. Round two's harness (`scripts/score_state_expectancy.py`): `bracket_outcome` races ONE target
   via `score_constructed`, AMBIGUOUS scored -1, TIMEOUT marked to the last close, UNSCORABLE
   dropped (`:150-173`); `cost_r` is 2 ticks over the stop in points (`:176-179`); `clustered_se`,
   `z_stat`, `cell_stats`, `eligible` (`:261-296`); `session_date` adds 2 h to UTC (`:227-229`).
   Its `Geometry` is a T3-multiple stop, not a structural stop, so `trade_net` does not fit.
6. `Bar` (`src/booksmart/research/episode_outcomes.py:64-71`) carries only at, high, low, close.
   The screen needs open, volume, bid and ask volume, so it needs its own bar type.
   `forward_window` (`:210-238`) returns the close of the bar at or before `at` as the reference and
   the bars strictly after it, completeness on open minutes with `hours`.
7. `load_bars` (`scripts/replay_ledger.py:124-134`) selects only high, low, close and keys by
   instrument; `query` (`:66-83`) runs psql through compose with `--env-file .env.prod`.
8. The confirmation plan (`tasks/edge-confirmation-2026-09-23.md`) is frozen and on hold; its shape is
   Bonferroni over candidates times looks.
9. `public.minute_bars` columns (information_schema, 2026-09-25): timestamp, instrument, exchange,
   open, high, low, close, volume, bid_volume, ask_volume, num_trades, source, created_at. Contracts
   stored since 03-01: ESU6 03-02 to 09-18 13:29Z; ESZ6 from 09-17 23:26Z; GCM6 03-04 to 06-03;
   GCQ6 03-04 to 08-03; GCZ6 from 08-02 22:00Z; NQU6 03-01 to 09-18 13:29Z; NQZ6 from 09-17 23:26Z.
10. **Input premise found false: ES and NQ from 06-01 start on the back month.** Per trading date
    (ET + 6 h), ESU6 volume was 3,405 on 06-01, 14,277 on 06-05, 68,737 on 06-10, 211,675 on 06-11,
    390,961 on 06-12 and 923,610 on 06-15, then 1.1M to 1.7M. NQU6: 1,932 on 06-01, 11,058 on 06-10,
    31,334 on 06-11, 101,764 on 06-12, 338,019 on 06-15, then 480K to 710K. The June contracts
    (ESM6, NQM6) were never stored, so these dates carry only a thin back-month tape. Catalog 2.6's
    "every median cash session is complete from June" does not hold for 06-01 to about 06-12.
11. **GC has no stored front contract for trading dates 07-29 to 07-31.** GCM6 was front through
    05-26 (104K against GCQ6's 31K); GCQ6 took over on 05-27 (147K against 26K). GCQ6 then thinned:
    24,060 on 07-29 (1,299 bars), 4,514 on 07-30 (622 bars), 193 on 07-31 (45 bars). GCZ6's first
    full date is 08-03 (85,939). GCZ6 rows begin 08-02 22:00Z, which is the 08-03 trading date.
12. ES and NQ U6 die from 09-14 (ledger 8.64; round two excluded U6 from 09-14T00:00Z), and Z6
    begins 09-17 23:26Z, so trading date 09-18 is the first on Z6 and it is partial.
13. Bar labels: `alembic_version` = 0047, and migration 0037 rebuilt `minute_bars` start-labelled
    (timestamp - 60 s, archive `minute_bars_pre0037`). ES and NQ carry 0 bars in the 17:00-18:00 ET
    daily break, with bars at 16:59 and 18:00, which is what start labels predict (psql,
    2026-09-25).
14. ES and NQ history-era dates carry bars inside the CME 16:15-16:30 ET equity halt (14 bars at
    16:16-16:29, 1,380 bars a day, continuous prices, for example 06-16); some live days in
    07-22..08-12 do too, and from 08-13 days show 1,366 bars with a gap and a price jump. Not
    resolved and outside scope: the screen allows bars in closed minutes and the halt affects only
    the 16:00-16:30 slot.
15. Delta sign: corr(bid_volume - ask_volume, close - open) is positive in every product, month and
    writer, 0.12 to 0.66 (psql, 2026-09-25). So bid_volume is buy-aggressor volume in the history
    era too, and delta = bid_volume - ask_volume.
16. Admission rule (decided): a trading date (ET + 6 h) is admitted when its front contract (the
    stored contract with the most volume that date) has no run of missing open minutes longer than
    15 on the grid 18:00 ET of d-1 to 16:59 ET of d (16:15-16:29 excluded for ES and NQ), carries
    at least 0.50 x the product's median front volume, and, for ES and NQ, is not in 09-14..09-18
    (the U6 expiry week). Normal admitted days max at a 4-minute hole. Medians: ES 1,196,658 (83
    dates), GC 118,303 (126), NQ 487,171 (83).
17. Exclusions by that rule (hand-read from the per-date table, to be confirmed by one query):
    GC 11 (04-17 hole 36; 05-25 hole 150 and share 0.42; 06-19 hole 240; 07-03 240; 07-13 702;
    07-14; 07-29 share 0.20; 07-30; 07-31; 09-07; 09-08 hole 360), ES 22 (06-01..06-12, ten dates at
    share <= 0.33; 06-19; 07-03; 07-15; 07-17 hole 69; 07-31 hole 230; 09-07; 09-08;
    09-14..09-17; 09-18 hole 86), NQ 21 (as ES, but 07-31 admitted at hole 4). Admitted: GC 115,
    ES 61, NQ 62.
18. Pull size, GC from 03-31 22:00Z, ES and NQ from 06-14 22:00Z, to 09-25 02:00Z: GC 201,516 rows
    (about 23 MB on disk), ES 97,579 (about 11 MB), NQ 97,732 (about 12 MB). max(created_at) was
    09-25 02:01Z; one ES and one NQ row stamped before 09-24 21:00Z were written after 09-25 00:00Z.
    Host: 2,041 MB free physical of 16,075, 9,673 MB free virtual. So: one product at a time, parsed
    with `csv.reader` into tuples, not `query()`'s list of dicts.
19. Ruled out: the strict `_open_minutes_covered` (`episode_outcomes.py:188-207`) as the window
    completeness test, because every open minute must carry a bar and one missing minute drops the
    trade. Replaced by a longest-hole test at the same 15-minute bar as admission.
20. Note 17 confirmed by one query (psql, 2026-09-25, HEAD `0eba24bb`): admitted GC 115, ES 61,
    NQ 62; eligible after 20 warm-up sessions GC 95, ES 41, NQ 42; holdout = floor(eligible / 3) =
    GC 31, ES 13, NQ 14; discovery GC 64, ES 28, NQ 28. Last warm-up date GC 04-30, ES and NQ 07-14.
    First discovery date GC 05-01, ES and NQ 07-20. Last discovery date GC 08-10, ES 08-27, NQ 08-26.
    First holdout date GC 08-11, ES 08-28, NQ 08-27. Last holdout date 09-24 for all three. ES
    07-16 carries 0 bars of any contract, so it is absent rather than excluded (ES has 83 dates with
    bars in a window of 84 weekdays).
21. Full pull, GC from 03-31 22:00Z, ES and NQ from 05-31 22:00Z, to 09-25 01:00Z exclusive, every
    contract: GC 201,456 rows, ES 107,724, NQ 106,381; 0 null bid or ask volumes, 0 bars with volume
    <= 0, 0 null prices, 0 bars with an inconsistent high or low; max(created_at) 09-25 02:00:17Z
    (psql, 2026-09-25).
22. HEAD moved from `b5e366f6` to `0eba24bb` during planning; `git diff --stat` shows only four
    files under `tasks/` changed, none that this plan reads.
23. `score_constructed` (`src/booksmart/research/signal_outcomes.py:165-206`) returns
    `target_hit_at` and `stop_hit_at` as well as the verdicts, so the exit minute a one-trade-at-a-time
    rule needs is available without a new race function. `_race_target` (`:113-133`) scores a
    touch even on an incomplete window and returns UNSCORABLE only when nothing was touched; so the
    window handed to it must stop at the first long hole, or a stop hidden inside the hole would be
    scored as a later target.
24. The vocabulary's `flow_state` (`tasks/candlestick-specialist-plan.md:884-892`) reads the
    open-to-close direction, and `BUYERS_DEFENDED_LOW` (`:210`) carries no direction condition. So a
    red hammer with selling delta reads `FLOW_WITH` there, and a red hammer with buying delta reads
    `FLOW_AGAINST`, the opposite of A4's mechanism. A4 reads flow against the shape's lean (V3,
    `:230`) instead. The classifier is not in `src/` (grep for `classify_candle` over `src/` found
    nothing), so the screen ports the rule table.
25. Baselines, 2026-09-25: `tests/test_state_expectancy.py` 56 passed, `tests/test_signal_outcomes.py`
    7 passed; the whole suite collects 8,409 of 8,435 (26 deselected by the default `-m "not large"`).
26. Registry: `get_product(product_id)` (`src/booksmart/products/registry.py:22-30`) returns the spec
    and `.market_hours` carries `MarketHoursSpec`; GC, ES and NQ are registered (`:74-76`).
    `is_open` (`src/booksmart/products/base.py:52-78`) closes the whole ET date of a holiday, Friday
    from 17:00, Saturday, Sunday before 18:00, the daily break, and each `extra_breaks` range.
27. HEAD moved again, to `27acda26`; `git diff --stat 0eba24bb 27acda26` shows only
    `docs/work-inventory.md` (1 line), which this plan does not read.
28. The census (`scripts/failed_auction_census.py`, committed `1ee2c641`/`e49df7e3`, tests in
    `tests/scripts/test_failed_auction_census.py`) is **not** reused. Its `slot_test` (`:616-643`)
    uses the unweighted variance of slot means (`_slot_statistic`, `:607-613`), a 10-row slot floor
    (`FIRST_MIN_N`, `:61`) and 10,000 permutations (`:63`); its `bucket` (`:426-438`) has five
    buckets including `after_close`; its `load_bars` (`:695-710`) goes through `query`'s
    `csv.DictReader` (`:667-679`); and importing it loads the stop-run detector and
    `signal_capture` (`:28-47`). This screen's statistic weights each slot by its count, so a
    two-row slot cannot dominate it, which the unweighted form lets it do. The census's CR1 standard
    error (`clustered_mean`, `:566-580`, factor `g / (g - 1)`) is the one P11 adopts.
29. Round two's `clustered_se` (`scripts/score_state_expectancy.py:261-266`) has no `G / (G - 1)`
    factor, and `cell_stats` (`:274-292`) builds `z0` and `zc` from it. P11 reuses `cell_stats` and
    multiplies each z by `sqrt((G - 1) / G)`: the factor is 1.118 at 5 sessions, 1.041 at 13, 1.018
    at 28 and 1.008 at 64 (python, 2026-09-25), so leaving it out would pass a 5-session cell on a
    t 12% too large.
30. Changed from my working design before any of it was on disk: late rows are **filtered**
    (`created_at <= DATA_AS_OF` in the pull) rather than **refused**. A backfill landing after
    DATA_AS_OF then leaves the run reproducible instead of stopping it; the P5 recomputation still
    stops a run whose admitted sessions moved. Late rows in the pull window at 17:18Z: 0 (psql).
31. `minute_bars.timestamp` and `created_at` are `timestamp with time zone`, prices `numeric`,
    volumes `bigint`, and the database `TimeZone` is `UTC` (psql, 2026-09-25 17:18Z), so each stamp
    prints as `2026-04-01 22:00:00+00` and `datetime.fromisoformat` reads it as UTC.
32. Mirror symmetry of the V1 rules holds exactly in floating point: negating the prices swaps the
    upper and lower wick formulas term for term (`-low + min(o, c)` equals `min(o, c) - low` in IEEE
    arithmetic), and close location becomes `(high - close) / range`. No V1 rule can fire on both
    `DEFENDED` branches at once.
33. `score_constructed` reads only `.at`, `.high` and `.low` of a bar (`signal_outcomes.py:88-95`,
    `:98-110`, `:158-159`, `:191`), so the screen's own bar type, which carries those fields, is
    passed to it unchanged.
34. **The implementer route changed during planning** (coordinator correction, 2026-09-25; commit
    `7e19b7c2`): DeepSeek V4.1 Flash now runs through the Cline CLI, `cline -c <worktree> -m
    cline-free/deepseek-v4.1-flash --thinking xhigh --auto-approve true "<one-line prompt>"`, and
    Cline kills any command at **30,000 ms** (`AGENTS.md:32`, `:41`, read 2026-09-25 at HEAD
    `dd915095`). So every implementer command in Steps must finish inside 30 s; the full suite,
    the database pull and both runs are the session's. No leg has run on Cline yet. HEAD moved from
    `27acda26` to `dd915095`; `git diff --stat` shows agent definitions, `AGENTS.md`, and task and
    register files, none that this plan's code reads.
35. Ruff classifies an absent module as third-party (ruff 0.15.10, 2026-09-25): the same four-line
    import block passed with `scripts.score_state_expectancy` and failed I001 with
    `scripts.first_screen_data`. The pre-commit hook lints staged Python (`scripts/hooks/pre-commit:75`),
    so each red commit would be refused. Settled by Decision 20.
36. The code blocks are checked by a scratch validator outside the repo (the session's scratchpad,
    `fsv/validate.py`): it extracts every `File:` block, runs ruff through stdin under the file's
    repo path (with `known-first-party = ['scripts']`, which is what ruff infers once the module
    exists, row 40), runs `comment_budget.violations` and `test_hygiene.findings_for_source` on
    every line, and runs pytest on the extracted tree with the repo's `pyproject.toml`. HEAD moved to
    `6671fc1f`; since `dd915095` only `tasks/priority-order-2026-09-25.md` and
    `tasks/tower-design-2026-09-11.md` changed.
37. Scratch mutation of phases 2 and 3 (`fsv/mutate.py` with `fsv/arms_mutants.json`, 2026-09-25):
    20 mutants, each killed by the test named for it. F1: no extension, no paid-less, no pause, no
    cancel, cancel window reading the entry minute. F4: no cancel, the stop over `[b, s + 10)` (M12,
    killed by the base test and the spoil test), the stop reading the entry minute. A4: no flow, no
    level, the candle one minute wide of its close. A5: no trend, no pullback size, the low reading
    the entry minute. The mirror keeping the stop's sign. Features: M1, M10, a rolling value carried
    over a missing first bar, flow read against the candle's colour, the trend without its size
    tests. The A4 and A5 fixtures were changed from my earlier working design before any of it was on
    disk: the F1 origin low is 99.5, not 100, and the A5 pullback starts at 105.9, not 106.0, so no
    result rests on a floating-point tie.
38. Wall time is the risk to Cline's 30 s cap, not test time: at 100% host CPU the census test file
    took 17.3 s of wall for 3.1 s of tests. The pytest start-up (plugins and the `booksmart` import)
    is most of it. So the session dispatches a leg only when the host is not saturated, and a leg
    whose command is killed stops and reports rather than retrying.
39. Phase 4 scratch run (2026-09-25 18:24Z, HEAD `6671fc1f`): 24 passed in 1.95 s; red state
    `1 error in 1.30s`. Seventeen mutants (`fsv/scoring_mutants.json`), each killed by the test named
    for it: the control drawn from the trade's own session (M3), the window not cut at a hole (M4),
    AMBIGUOUS scored zero (M5), no cost (M6), a trade entering at the previous exit minute (M7), no
    stop floor (M8), the control's trend read at the entry minute, the A5 filter removed, the filter
    applied to every arm, no tail hole, no PULL_END check, the window reading the bar at entry plus
    240, the hole threshold moved to 15, the hole counting closed minutes, an entry slack of six,
    the timeout ignoring the side, and a trade kept with no control. Design points settled while
    writing it: `score_firing` takes the tapes by contract, so the forward window stays on the
    session's contract (Decision 10); `build_pool` takes only the contexts it is given, and the half
    is enforced once, where Phase 5 builds the contexts (so M2 is killed by Phase 5's smoke test);
    `_hole` returns early when fewer than 16 minutes are missing, which keeps `is_open` off the hot
    path, and the threshold mutant therefore moves both lines.

Notes 40 onward are the second planner leg's (from 20:35Z, HEAD `67081e5a`):

40. **A concurrent writer once made two mutants read as errors.** In the first leg's data-module
    mutation run (`fsv/data_mutants.out.txt:10` and `:14`, older harness `fsv/mutate.py`), the
    mutants "front is the thinner contract" (`>=` to `<=` in the front-contract choice) and
    "check_admitted ignores the contract" each ended `1 error in` with no test failed, and that
    harness scored them SURVIVED. Neither replacement changes the module's syntax or its imports,
    so the collection error did not come from the mutant text; the first leg's diagnosis was a
    scratch validator rewriting the same tree during the run, and the same log shows the load
    (one test run of 14.73 s where the others took 1.3 to 9.1 s). Run alone, both were killed by
    their named tests (the first leg's `fsv/data_rerun.json`; again in this leg's 89-mutant run,
    `fsv/mutate_run4.out.txt`). Two rules follow, both already in the plan: the runner reports a
    collection error as `ERROR`, never as a kill or a survival (Decision 24), and step 6.2 runs
    only while nothing else writes to the worktree.
41. **The 385.5 s that step 6.2 cited was a run of 86 mutants, and a killed run leaves a mutant
    in place.** The first leg's run `fsv/mutate_run.out.txt` ends `killed 86 of 86; worktree
    clean` and `exit 0 wall 385.5 s` (lines 87 and 88); the table now holds 89, so the figure was
    for a different table. Its run 3 (`fsv/mutate_run3.out.txt`, 66 lines, last written 19:42:42Z)
    was stopped from outside mid-table, and the runner's `finally` that restores each file's bytes
    does not run when the process is killed, so the mutant under test at that moment stayed in
    the replay's tree. The runner's own refusal of a dirty tree then stops the next run at the
    start, which is safe but needs the recovery line step 6.2 now carries. This leg's run of all
    89 is row 54.
42. **Premises row 42's `14 passed` is stale.** The replay printed `15 passed` for step 1.2 in all
    three shells (`fsv/sim_run4.out.txt:39`, `:42`, `:45`), and the first leg's own data-module
    mutation log already counts 15 tests (`1 failed, 14 passed`, `fsv/data_mutants.out.txt:1`), so
    the 14 came from an earlier version of the test file. Row 42 is annotated, not deleted; step
    6.1's table already said 15.
43. **Rule 3 claimed more than the replay ran, and cited timings nobody had re-measured.** It said
    every command line was run in cmd, PowerShell, and bash with the same result. The replay ran
    every pytest and ruff line in all three, but each extractor, `git add` and `git commit` line in
    one shell per phase (row 67): running a commit three times would make three commits. It also
    did not say that pytest's exit code differs by shell (2 against 1 for the same `1 error in`),
    which a leg reading exit codes would misread. Its "3.5 to 11.3 seconds" and "up to 44.8
    seconds at 100%" came from the first leg's earlier harness and are in no output this leg
    could find; they are replaced by the replay's 2.8 to 14.1 s (row 47), 4.1 to 7.9 s at 97%
    CPU (row 53), under 3 s for everything else (row 48), and row 44's 17.3 s on a saturated host.
    Rule 4's citation for the CRLF warning moved from row 61 (the hooks path) to rows 52 and 62.
44. **Two more figures replaced by this leg's measurements.** Step 6.7 said the pulls took 10.5 s and
    discovery scoring 50.1 s "in the timing run of row 57"; row 57 did not exist, and this leg's
    run gives 9.3 s and 48.2 s (57.5 s in all). Rule 5 said `tests/test_state_expectancy.py` runs
    in 10 seconds, which row 39 never measured; it ran in 4.7 s (row 71). Neither change moves a
    command near the 30-second cap.
45. **The blind timing pass scored the discovery half only, and read nothing.** `fsv/blind2.py`
    imports the replay's code (clone `fsv/redcheck` at `6ed7b97`), pulls each product through
    `replay_ledger.PSQL` from the repo root (the read-only compose `exec`), runs `check_admitted`,
    then `score_sessions(..., "discovery")`, deletes the result unread, and prints only times, the
    P4-against-P5 verdict and the peak working set. The first leg's `fsv/blind_runtime.py` also
    scored the holdout half blind; this leg did not, because the holdout is spent once and a timing
    has no need of it. Nothing in either pass can inform a cell, a threshold, or a rule. A second
    run of the same pass under coverage (row 69) printed the same verdicts.
46. **Step 6.5 gained two checks from the probes.** A merge commit runs the commit-msg hook, and a
    refused message leaves the merge in progress (row 65); on a `main` another session shares,
    that state must be backed out with `git merge --abort` before anything else, so 6.5 now says
    so. And `git worktree remove` refuses any untracked file the repo's `.gitignore` does not cover
    (row 65), so 6.5 now prints `git status --porcelain` in the worktree first, where a line names
    a file to read, never a reason for `--force`.
47. **What the tests don't reach is a list for the reviewer, not new tests in this revision.**
    Coverage of the five modules by their five test files is 87% to 99% (row 63). The unreached
    lines are early exits, drop reasons and rendering (row 70), and the real pull reaches six of
    them without an error (row 69). The global testing rule makes coverage a map rather than a
    gate, and a test written now would move every blob id, count, and brief line in phases it
    touches, ahead of a review that may ask for different ones. So step 6.3 hands the reviewer the
    list, and the review's fix loop writes any test it asks for, with its mutant.
48. **Free memory moves by a gigabyte within minutes on this host.** It read 2,058 MB at 21:04:57Z,
    1,065 MB at 21:06Z, 1,666 MB at 21:09Z and 2,446 MB at 21:14:47Z, with only this leg's scratch
    runs of at most 271 MB peak working set (264 MB in row 57's run, 271 MB in row 69's run under
    coverage, `fsv/blindcov.out.txt:2`) under its control. Step 6.6's check
    of at least 1,000 MB is its last item, run immediately before step 6.7 starts, and a reading
    taken earlier in the session does not stand in for it.
49. **Step 6.0's "the last full run took 268.56 s" had no run behind it in this plan.** It cited a
    document, at a different HEAD. This leg ran the suite at `67081e5a` in a `git archive`
    extraction (the worktree does not exist yet, and a worktree is the session's to create):
    `8408 passed, 1 skipped, 26 deselected` in 274.28 s (row 68), which also agrees with row 39's
    8,409 collected of 8,435. Step 6.0 now cites row 68 and says the counts move when `main` does.
50. **Holidays do not reach this window's scoring.** The holiday table closes whole New York dates,
    and CME's real holiday sessions are shorter than a day: bars run to 12:59 on 07-03 and on
    Juneteenth, which the table does not list (row 73). The screen reads `is_open` in one place,
    the forward window's hole test, and a 240-minute window from an admitted session never reaches
    a holiday's date except in GC 05-26's first six hours, which P4 already found free of holes
    (row 74). No handling is added; a later round on another window would check again.
51. **The brief line counts in step 6.1 moved from 105 and 107 to 110 and 112.** The brief writer
    copies the whole Rules section into every brief, and this leg rewrote Rules 3 to 5 (notes 43
    and 44) and wrapped two of their lines. Re-extracted from the finished plan, all fourteen files
    are unchanged byte for byte, so no blob id, insertion count or mutant moved (row 75). Any later
    edit to the Rules or to a phase's prose moves the counts again, which 6.1 now says.
52. **Risks and escalation is written, and each escalation is one the Steps already carry.** A
    first draft gave two escalations the Steps don't hold: "a second kill on the same command goes
    to the planner" and "an id that still differs goes to the planner". They now point at 6.1
    items 6 and 7, which do hold them, so the Risks table adds no rule of its own for a reader to
    find only there. Answer E's wording follows P15 (the plan is amended through review before
    anything reruns), and R2's claim that a stop inside the run writes nothing rests on `main`'s
    order in the extracted `scripts/first_screen.py:532-543`: every product is pulled, checked and
    scored before the first write.

#### Review round 1 (the R1 planner, 2026-09-26)

The code is `15412d95` on branch `first-screen`; the fix brief is
`tasks/first-screen-review-fixes-r1.md`, whose six decisions this run implements and doesn't
re-argue.

53. **Where R1 sits.** `first_screen_brief.py` cuts `### Phase <id>:` up to the next `\n### ` or
    `\n## `, and a `#### ` heading doesn't end the cut. So R1 is placed after the helper files'
    `####` blocks and immediately before `## Risks and escalation`, and holds no `### ` heading of
    its own. The files it changes keep one block each, where they stand in phases 1 to 5 and in the
    helper files, edited in place; the extractor refuses a path with two blocks.
54. **Finding 5 is not taken** (fix brief decision 5): asserting on the rendered permutation rows
    is no stronger under the testing rules than the recorded calls, and the review keeps the SQL
    substrings itself.
55. **Finding 3 measured: `tc` is not anti-conservative from the shared pool, so P11 stands and
    row 32's reasoning is corrected.** `<scratchpad>\fsv\r1\simulate_tc.py` simulates one arm and
    product under the null (every entry's net R is a session effect, a session-and-slot effect and
    noise; a trade is an entry in its cell's sessions; its control is the mean of 20 entries from
    the same slot of the half's other sessions, as P9 draws them), and computes `tc` exactly as the
    screen does (`cell_stats`'s clustered SE, `cr1`, `t.isf(0.05 / 132, Gc - 1)`, one-sided,
    eligible cells only). The grid: G 28 and 64, the cell's sessions all of the half or a fifth of
    it (a weekday cell), n 30, 100 and 300, 1 or 8 slots in play, and session and session-slot
    shares of the variance (0, 0), (0.1, 0.1), (0.3, 0), (0, 0.3) and (0.2, 0.2); 20,000 draws of
    a cell each, 2.4 million in all. Results (rows 76 to 79):
    - Pooled over the 96 configurations with a session effect, the rate at the bar is 0.60 times
      nominal; over the 24 with none, 1.14 times. The shared pool term pushes `tc` DOWN.
    - The mechanism, in algebra: a trade's difference carries `a_g * G / (G - 1) - S / (G - 1)`,
      where `S` sums the half's session effects, so the pool's error is anti-correlated with the
      trade's, and the clustered SE over-counts it by `G / (G - Gc)`. The review's `sqrt(2)` limit
      assumed the pool's sessions independent of the trades' sessions; under P9 they are the same
      half.
    - The worst configurations, rerun at 400,000 draws: G 64, a fifth of the sessions (Gc median
      12), n 30, 8 slots, session share 0.3: `tc` 1.52 times nominal, and 1.90 times with the
      pool's shared term replaced by independent draws (the same variance); with no session effect
      at all, 1.57 times. So the excess is the clustered SE's small-G tail with uneven clusters,
      present without any pool term, and `t0` shows it too (2.12 times in the same run).
    - The pass rule needs `t0` and `tc` both over the bar: in that run 158 of 400,000 draws passed
      both, 1.04 times nominal. `tc` alone governs only where random entries are themselves
      profitable, and there the worst measured is 1.52 times.
    - Materiality: I took "materially above" as more than twice nominal; that threshold was set in
      this run before the grid ran but was not written down before it, so a reader should weigh it
      as mine. The worst `tc` rate measured, 1.52 times at 400,000 draws, is under it, and an SE
      corrected for the pool term would move `tc` the wrong way for this excess, since the pool
      term is conservative. So no AMENDED line and no `Dnnn` for finding 3.
56. **`CODE` widened (decision 2).** The five screen scripts plus every module whose code the
    screen calls: `scripts/score_state_expectancy.py` (`cell_stats`, `clustered_se`, `eligible`,
    `COST_TICKS`), `scripts/replay_ledger.py` (`PSQL`, `parse_stamp` through
    `first_screen_data`), `src/booksmart/research/signal_outcomes.py`,
    `src/booksmart/research/episode_outcomes.py` (`t3_distance`),
    `src/booksmart/signals/construction.py` (`LOCKED_PRODUCT_PARAMS`), and the directory pathspec
    `src/booksmart/products` (`get_product`, `MarketHoursSpec`). Excluded, with the reason:
    `scripts/score_episode_outcomes.py` renders only, and the CSV P14 reads back is written without
    it; modules reached only transitively through an import whose code the screen never calls
    (episodes, killzones, config through `replay_ledger`, `score_dimension_states`) can't change a
    number the screen writes. A wider `CODE` makes a "code changed" refusal likelier from another
    session's edit on `main`; that is answer E (P15), not a defect, and is Risk R18.
57. **`holdout_gate` diffs from the discovery's own head.** The first `Code at \`<sha>\`` line of
    `RESULTS` is the head the discovery ran at; `render_section` writes it. Diffing from the last
    commit of the discovery CSV (the shipped code) let an edit committed between the discovery run
    and the CSV's commit through. With the head read from the results, 6.7's manual diff between
    the two heads is the same check the code now makes, so 6.7 drops it and keeps the rest.
58. **P7 is checked at run time (decision 2, answer E).** `check_p7(product)` compares the live
    `(LOCKED_PRODUCT_PARAMS[product]["tick"], t3_distance(product))` with the values P7 froze
    (GC 0.1 and 9.0, ES 0.25 and 7.5, NQ 0.25 and 56.25, the review's measured values) and raises
    `SystemExit` on a mismatch; `score_sessions` calls it first and uses what it returns. Exact
    float equality is right here: the frozen values are the live values' own floats, and any
    change to a parameter is the event to refuse.
59. **Finding 4: a discovery exit reads no holdout bar.** (Corrected in this run: the first
    wording cut only the tapes.) When the half is discovery, `score_sessions` drops every bar at or
    after `session_start(first holdout day)` before it groups sessions or builds tapes, so the
    holdout sessions are built empty (`session_bars` creates a key for each admitted session) and
    no feature, norm, context or tape reads a holdout bar; the holdout half reads to `PULL_END` as
    before. The cut is on all bars, not only the tapes, because with a tape-only cut the existing
    mutant "M2 contexts from both halves" builds holdout contexts on full bars against cut tapes,
    and the module fixture raises an `IndexError` instead of failing the killer (an ERROR, never a
    kill); with all bars cut it stays KILLED (note 63). `forward_window`'s existing hole
    rule then ends a window at the cut:
    a touch before it scores, and a window that reaches the cut untouched is incomplete and
    dropped as unscorable, like a window reaching `PULL_END`. Controls read the same tapes, so
    they obey the same cut. The rejected alternative, capping `end` inside `forward_window`,
    changes the scoring module and its phase 4 block for the same effect. This amends P8's exit
    rule (and P9's, which cites it) and adds the P7 mismatch to P15 E's guards, so the CONTRACT
    takes an `**AMENDED:**` line with a `Dnnn`, which supersedes the anti-goal "No `Dnnn` row"
    for this amendment only.
60. **The wiring test asserts on the detectors' input, through a spy.**
    `test_each_detector_sees_the_session_before_and_norms_of_the_twenty_before` replaces
    `DETECTORS` with a function that records, for each context, the session's day, the prior's day
    and one norm value (`median["d15"][30]`, which the fixture `LEAN` makes `15 * (k - 10)` for
    session `k`), and returns no firing. The context is the detectors' whole input, so the
    recorded call is the effect under test: mock only where the call is the effect. The review's
    fix paragraph asked for a session whose prior-session extreme is the only level in reach; that
    behaviour is A4's and is pinned in the arms file
    (`test_a4_reaches_the_prior_sessions_extremes_on_both_sides`, both sides), so the stats file
    pins only what `score_sessions` hands over. Rejected: a full A4 firing through
    `score_sessions` with a hand-built prior extreme, which pins the same three mutants but needs
    a 26-session tape shaped for A4, so a later change to A4's own rules would break a wiring test.
61. **The three test-only files have no red state.** The arms, features, and scoring additions pin
    behaviour the code at `15412d95` already has (the review's 15 surviving mutants), so they pass
    when committed; their evidence is the mutants they kill (fix brief decision 1). Rule 5's
    `1 error in` red expectation doesn't apply to them, and R1's preamble says so. The stats file
    is red against the old module (10 failed, 43 passed) and green after it (53 passed).
62. **`holdout_gate`'s test fakes `git_lines`, our own wrapper, never `subprocess`.** The fake
    answers `ls-files`, `status`, `log` and `diff` from the case's state, so the five
    characterization cases (clean pass, output untracked, output dirty, code dirty, holdout spent)
    pass on `15412d95`'s gate as well as the new one: they pin the `committed` computation before
    anything edits it (fix brief decision 2). The since-run case and the six imported-module cases
    fail on the old gate. Decision 6 of the fix brief (rows 63, 69 and 70: no test for the early
    exits or the rendering) needs nothing beyond this.
63. **Mutants, measured in the scratch clone at a draft commit of all five files.** The 28 new
    mutants (the review's 15 plus 13 on the new guards: each of the six added `CODE` entries, the
    diff base, the three `committed` and dirty-code reads of the gate, the P7 check and its call
    site, and the discovery cut), run one at a time by `first_screen_mutate.py`: `killed 28 of 28;
    worktree clean`, 163 s. The 17 existing mutants whose killing test changed (the 15 in
    `first_screen_arms.py`, whose `_ctx` helper was rewritten, plus "M2 contexts from both halves"
    and "trades kept without a control", which exercise the edited `score_sessions`): `killed 17
    of 17`, 89 s. No mutant was judged equivalent. "mirror keeps the real features" fails the flip
    test's F4 and A5 cases; its killer is the F4 case. Every other existing mutant targets a file
    and a killing test this round doesn't change.
64. **The brief writer cuts at the FIRST occurrence of its heading.** `first_screen_brief.py`'s
    `section` uses `text.index("### Phase R1:")`, so a mention of that literal anywhere above the
    heading (the STATUS block carried one, in a `Select-String` pattern) makes the brief a cut of
    the STATUS block: a replay printed `first-screen-brief-phaseR1.md 55 lines, 0 command blocks`.
    The STATUS lines now name the section without the literal, and 6.3 checks the brief's line
    and block counts before a leg reads it. The helper itself is unchanged, so its blob stays
    `99e8ce6a`.
