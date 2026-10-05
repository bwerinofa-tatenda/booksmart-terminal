# Intel redesign, part 2: the redesign

Part 1, taking signals out of the terminal, belongs to session `booksmart-terminal-e3`; its log is
`tasks/intel-redesign-2026-10-04.md`. This file is the log of part 2, carried by session
`booksmart-terminal-dd`.

## STATUS

- **STATUS:** the first mockup is published and shown to the operator. The work waits for the
  operator's reaction to it. No plan is written and no product code exists. Part 1 is merged into
  `main` at `c3786f9a` (D627) and isn't deployed; its record is
  `tasks/intel-redesign-2026-10-04.md`.
- **LAST UPDATED:** 2026-10-05T02:37:16Z (pasted), session `booksmart-terminal-dd`, after part 1's
  merge. Before that, 2026-10-05T01:22:08Z, when the commit that files the mockup reached
  `origin/main`.
- **DONE:**
  - `8f95adc9`: the mockup's source, `docs/intel-redesign-mockup.html`, with the `.gitignore` line
    that tracks it. It is published as a private artifact,
    <https://claude.ai/artifact/Ks43Rb6CuCepVj55ie73vc>, at version 2. The section "How the mockup
    was checked" has the measurements.
  - `8f95adc9`: the operator's request is in the register (`tasks/operator-rulings.md`,
    2026-10-05, "the intel redesign is carried in its own session, and it opens with a mockup"),
    and `tasks/priority-order-2026-09-25.md` names this session for part 2.
  - `8f95adc9` is on `origin/main`. It went up with a peer session's push of `2ca37e3b`
    (measured 2026-10-05: `git ls-remote origin refs/heads/main` returns `2ca37e3b`, and
    `git merge-base --is-ancestor 8f95adc9 origin/main` exits 0).
  - The facts of this file are checked against the tree after part 1's merge, in the commit that
    carries this line. None of the cited files changed, fact F9 is now read off the tree, and no
    design choice or open question changes.
- **NEXT:** wait for the operator's reaction to the mockup, and record it in the register in the
  turn it is given. A change to the mockup is an edit of `docs/intel-redesign-mockup.html`, a run
  of the check below, and a publish of that same path with the artifact's URL, which keeps the
  link. Nothing else starts. A plan needs the design settled first, and product code under
  `frontend/` or `src/` needs a go in words (ruling 2026-09-22). A plan for part 2 starts from
  `main` after `c3786f9a`; the frontend's gate results on that tree are in part 1's log, in the
  table of gates at `e5975cd9`.
- **DECIDED:**
  - This session carries part 2, and a mockup comes before anything else (operator, 2026-10-05).
  - The vision, which the operator calls rough ideas (operator, 2026-10-05): the SPECS page of the
    Tower mockup, everything below the pictured section; a split of about 70 to 30, where the 30
    is like the bias section of the half-hour chime application, on both its 4H and its 30-minute
    frame; "Hourly cycles" named "Cycles" and switchable between 4H, 1H, and 30 minutes. The
    operator relies on me for much of the design.
  - The volume profile card is not in the redesign (operator, 2026-10-05: "the volume profile
    card is being removed"). The backend specialist leaves the roster through a plan of the volume
    profile session (`tasks/vp-go-live-2026-10-04.md`), not through this one.
  - Every design choice in the section "Design choices in the mockup" is mine (D298). The operator
    has ruled on none of them. The mockup is a proposal until the operator accepts it, and it is
    not a visual contract before that.
  - No review is needed for the mockup (rule of 2026-09-23): it is one HTML file under `docs/`
    with sample data, it reaches no running system, and a publish of the earlier file undoes it.
- **OPEN:** the seven questions in the section "Open questions for the operator". Q1 and Q2 decide
  how much backend work the redesign carries, so a plan can't be sized before they are answered.

## The request

The operator, verbatim, at 2026-10-05T00:29:16Z, as the first message of this session:

<!-- vale off -->
> we are going to do the intel redesign here(I started it in the other session and it may have important info), My vision is this: the booksmart tower mockup specs page, everthing from below this section: [Image #1], but I also want the page split maybe a 70/30 split, the 30 will be like the bias section of this application: "C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime" both the 4H and the 30minute. I also want the "hourly cycles" to just be called cycles, i want it switchable between 4H, 1H and 30 minutes. these are just rough ideas but I will rely on you for a lot of the design, fyi the volume profile card is being removed. I want you to create a mockup first and show me
<!-- vale on -->

`[Image #1]` is `docs/Screenshots/Screenshot 2026-10-04 220410.png`. It shows the SPECS page of
the published Tower mockup (`docs/tower-mockup.html`) from the page head down to the end of the
"Regime transitions" table. Below that table, the Tower page has the specialist cards, "Dimensions
and fusion" (line 587 of the Tower file), and "Hourly cycles" (line 608).

## What the mockup shows

The page wears the terminal's own shell: the top bar with the three product tiles, and the rail
with INTEL active. A banner marks all data as sample data and holds one control that exists only on
the mockup: it switches the specialists between today's hourly run and a run on every 30-minute
close, so both answers to Q1 can be looked at.

| Area | Content | Source of the idea |
|---|---|---|
| Strip | INTEL, tabs SPECIALISTS and BRIEFS, a stepper through the closes, a LIVE pill, the killzone chip | The terminal's Intel strip; the stepper replaces Tower's cycle and range panel |
| Left, about 70% | Five specialist cards: `svi`, `cumulative_delta`, `liquidity`, `large_trades`, `options`. Each has its state, its vote, its confidence, and one sentence | Tower's SPECS page, less the `volume_profile` card |
| Left | A wide candles card: the summary state, the vote, and one cell per frame (15m, 30m, 1h, 4h, 1d), with the 15m cell marked as the one H12 reads and the 30m and 4h cells marked as the ones the state is made of | Tower's SPECS page |
| Left | "Dimensions and fusion": the five votable dimensions, the fused answer, the shared level, the call counts, and the evidence line of D595 | Tower's SPECS page |
| Left | "Cycles": a grid of 24 columns, one per candle close of the chosen frame (4H, 1H, or 30m), newest on the right. Rows: the six specialists, then fusion, bias 4H, and bias 30m | Tower's "Hourly cycles", renamed and made switchable as the operator asked |
| Right, about 30% | BIAS: a card for the 4H frame over a card for the 30m frame. Each has the permission (Longs only, Shorts only, or Stand aside), the confidence, how long it has held, a summary, what would change it, and a fold with the reasons and the numbered facts | The bias section of the half-hour chime application |

Behaviour on the mockup:

- A click on a column or a cell selects that close. The cards, the fusion panel, and both bias
  cards then show that close, and a chip in the strip says which close is on view. Escape or the
  LIVE pill returns to the newest close.
- The frame switch changes the time scale and never the data. A read from one run that stays in
  force over several columns is drawn as one wide cell.
- A fact chip on a bias card marks the specialist card that reads the same channel while the
  pointer is on it, and opens the reasoning at that fact on a click.
- NOTES in the top bar hides the four dashed design notes, so the page can be seen as the trader
  would see it.
- Below 1080 px the two sides stack, with the bias first. Below 720 px the rail hides.

The sample story at the newest close, Monday 2026-10-05 at 10:37 New York:

| Item | Hourly run (today) | Run on every 30m close (planned) |
|---|---|---|
| Close on view | 10:00 | 10:30 |
| `svi` | TRENDING_LONG, long | DRIFT_LONG, long |
| `cumulative_delta` | TRENDING, long | DIVERGENT, neutral |
| `liquidity` | ABSORPTION_WALL, long | ABSORPTION_WALL, long |
| `large_trades` | TWO_SIDED, neutral | TWO_SIDED, neutral |
| `options` | BALANCE, neutral, from cache | BALANCE, neutral, from cache |
| candles | BUYERS_HOLD_BOTH, votes up, H12 refuses a short | PAUSE_UNDER_BUYERS, no vote, H12 refuses nothing |
| Flow fold | COHERENT, long | INCONCLUSIVE, no vote |
| Fusion | long, 3 dimensions to 0 | none, 1 dimension to 0 |
| Bias 4H | Longs only, MEDIUM | Longs only, MEDIUM |
| Bias 30m | Stand aside, LOW | Stand aside, LOW |

The two columns make the point of Q1. With the hourly run, the left side at 10:37 still shows the
10:00 read and says long, while the 30m bias on the right has already turned to stand aside.

## Design choices in the mockup

All of these are mine (D298).

1. The pictured block is left out: the page head, the cycle and range panel, and the "Regime
   transitions" table. Stepping through closes lives in the strip and in the grid. A narrower
   reading of "this section" would keep the table.
2. The page wears the terminal's shell and not Tower's, because Intel stays in the terminal
   (ruling 2026-10-04).
3. SPECIALISTS is drawn as Intel's first tab, with BRIEFS beside it. Part 1 leaves Intel as a
   strip over the briefs reader, with the specialists on a detail route (fact F9), so this choice
   moves the briefs reader one tab away. The terminal's strip has two tabs today, INTEL and
   SPECIALISTS, in that order; the mockup swaps the order and names the briefs tab BRIEFS.
4. The two bias frames are stacked, 4H over 30m, and not tabbed, so the two permissions are read
   together. The column stays in view while the left side scrolls.
5. In "Cycles", a column is a candle close of the chosen frame on the New York clock, and the last
   column is the newest close. The 4H closes are the half-hour chime application's: 02:00, 06:00,
   10:00, 14:00, 17:00, and 22:00.
6. Under the grid's dividing line, the fusion row is the one the terminal's timeline has today, and
   the two bias rows are new. The terminal's DIRECTIVE and MECH rows are left out as signal-side
   rows.
7. `svi` and `cumulative_delta` are two cards and two rows, as on Tower's page. The terminal folds
   them into one FLOW card and one FLOW row today (fact F5). The fold is shown in "Dimensions and
   fusion".
8. Left out of the page: summary chips in the strip, a run-now button, the turn notifications of
   the half-hour chime application, and Tower's link back to the terminal.
9. The fused answer on the mockup is a stand-in: the flow pair folds by the product's rule (fact
   F8), and the answer is a plain count of the dimensions that agree. The product's weights aren't
   modelled. A design note on the page says so.

## Facts the mockup rests on

Code lines are cited at `2b87efa9`, except fact F9's. The files cited from this repo didn't change
between that commit and `e2809159`, which is after part 1's merge at `c3786f9a`:
`git diff --name-only 2b87efa9..e2809159` over the cited paths prints only this mockup's own file,
and the same command over `frontend` prints 84 files.

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| F1 | The hourly brief runs once an hour, at minute 0, on every hour of the day | measured | `src/booksmart/main.py:30` (`_HOURLY_MARKET_BRIEF_CRON_HOURS = "0-23"`) and lines 5199 to 5204 (the `hourly_market_brief` cron, `minute=0`) | 2026-10-05 |
| F2 | That run is what refreshes the specialist reads: a job checks every 5 minutes, and when the live specialist bias isn't current it runs the hourly brief again | mechanism | `src/booksmart/main.py:31` and lines 5217 to 5250 (`_periodic_live_bias_catch_up` calls `generate_hourly_brief`) | 2026-10-05 |
| F3 | The half-hour chime application closes 30m candles at every :00 and :30, and 4h candles at 02:00, 06:00, 10:00, 14:00, 17:00, and 22:00 New York. A candle counts as closed 150 s after its end | measured | `Projects/halfhour-chime/halfhour_chime/alerts.py`, lines 14 to 25 (`CLOSES`, `SETTLE_SECONDS`), in that repo's working copy | 2026-10-05 |
| F4 | Its three answers are "Longs only", "Shorts only", and "Stand aside" | measured | same file, line 30 (`HEADLINES`) | 2026-10-05 |
| F5 | It computes the bias inside the desktop application: its own fact sheet, and a model call to DeepSeek V4.1 Flash through opencode Go with its own key. Nothing under `src/` in this repo refers to it | measured | `halfhour_chime/bias/models.py:21-22` (`OPENCODE_URL`, `API_KEY_ENV`), `tests/test_bias_models.py:6-8`; `Grep -i "halfhour\|half-hour chime\|Watcher"` over `src/` returns 0 lines | 2026-10-05 |
| F6 | The terminal's specialists page has one FLOW card that folds `svi` and `cumulative_delta`, four more cards (BOOK-LIQUIDITY, VOLUME-PROFILE, LARGE-PRINTS, OPTIONS/GAMMA), and no candles card or row. Its fusion strip already counts CANDLES as a dimension | measured | `frontend/src/features/intel/specialists/specialistCycle.ts:22-44`, `FusionStrip.tsx:14-17`; `Grep -i candles` under `frontend/src/features/intel` returns one line in `FusionStrip.tsx` and one in its test | 2026-10-05 |
| F7 | The terminal's timeline has the rows FLOW, LIQ, VP, PRINTS, and OPTIONS, then FUSION and DIRECTIVE, and a MECH row under DIRECTIVE | measured | `specialistCycle.ts:38-44`, `CycleTimeline.tsx:127-132` | 2026-10-05 |
| F8 | The flow fold's words are COHERENT, INTERNAL_DISAGREE, and INCONCLUSIVE (with WARMING, STALE_CLOCK, and EMERGING for cases the mockup doesn't draw). A healthy neutral leg abstains, opposed legs disagree, and a DIVERGENT delta blocks the vote. The mechanical classifier gives DIVERGENT a neutral bias | measured | `src/booksmart/ai/specialists/fusion.py:79-82`, `96-121`, `124-134`, `259-288`; `src/booksmart/ai/mech_dimensions.py:348-355` | 2026-10-05 |
| F9 | Part 1 leaves Intel as a summary strip over the briefs reader at full width, and leaves the specialists page untouched as a detail route | measured | At `e2809159`, after the merge at `c3786f9a`: `frontend/src/features/intel/IntelPage.tsx:40-49` (the strip holds the INTEL and SPECIALISTS tabs, the LATEST BRIEF chip, and the killzone chip, over `BriefsReader`); `frontend/src/app/DetailRoute.tsx:24` (the specialists page, at `/{product}/intel/specialists`); `git diff --name-only 2b87efa9..e2809159 -- frontend/src/features/intel/specialists` prints nothing over that directory's 16 files. Before the merge, this row was read off the plan's text and labelled observed | 2026-10-05 |
| F10 | Every state name on the mockup exists in the backend's vocabulary | measured | A script over the mockup's quoted upper-case names of four letters or more against `ai/specialists/contract.py`, `ai/specialists/fusion.py`, and `indicators/candles/*.py`: 32 of 40 found. The 8 others are labels and not states: ABSTAIN, BUYERS, DEFER, FLOW, HIGH, LIVE, MEDIUM, STATE | 2026-10-05 |
| F11 | The evidence line on the fusion panel is the one the Tower mockup carries | observed | `docs/tower-mockup.html:602`. The numbers are D595's and aren't measured again here | 2026-10-05 |

The first run of the script for F10 found two names that the product doesn't have, SPLIT and FLAT,
on the flow fold. The mockup also gave `cumulative_delta` the state UNREWARDED with a neutral vote
at the newest close, which the product's classifier doesn't produce for that story: a DIVERGENT
delta is the state that blocks the flow vote. Both are corrected in version 2.

## Open questions for the operator

| # | Question | What depends on it |
|---|---|---|
| Q1 | Do the specialists keep the hourly run, or do they run on every 30-minute close? | With the hourly run, a 30m column repeats the hourly read, and in the second half of each hour the left side is one 30m close behind the 30m bias. A run on every 30m close is new backend work. I haven't measured its cost (model calls, run time, the cache, the options chain's freshness), so I give no recommendation yet |
| Q2 | Where is the bias computed? | The right column needs a source in the BookSmart backend that doesn't exist (fact F5): the fact sheet, the model call with a route and a key, a store for each run, and a topic for the terminal. That is the largest piece of the redesign, and it is outside `frontend/` |
| Q3 | Does the briefs reader stay one tab away, as drawn? | The operator's vision doesn't mention it. Part 1 leaves it as Intel's main view |
| Q4 | Is the "Regime transitions" table out, with the rest of the pictured block? | Choice 1. The narrower reading keeps it |
| Q5 | Do the DIRECTIVE and MECH rows leave the grid? | Choice 6. They compare the specialists with the brief's directive, which part 1 treats as outside the signal removal (its row B3) |
| Q6 | Are the turn notifications and the run-now button of the half-hour chime application wanted in the terminal? | Choice 8. Both are left out |
| Q7 | What becomes of Tower? | It has been paused since 2026-09-28 at `fd70f529` on `tower/integration`. The redesign puts its SPECS page into the terminal |

The candles card and row are new frontend work whatever the answers are (fact F6).

## How the mockup was checked

The mockup is one file with no build. A harness in the session's scratchpad wraps it in a full
document, opens it in headless Chrome through `frontend/node_modules/playwright`, and prints what
it finds. The harness isn't kept; the numbers are from its last run, on the file at 55,470 bytes,
before the publish of version 2.

| Check | Result |
|---|---|
| Script errors and console errors, at every width below | 0 |
| Grid rows that don't add up to 24 columns (3 frames by 2 run cadences, 11 rows each) | 0 of 66 rows |
| Horizontal page scroll at 1440, 1281, 1280, 1081, 1080, 721, 720, 400, and 360 px | none |
| Flow fold over the 185 closes of the sample | COHERENT 119, INTERNAL_DISAGREE 34, INCONCLUSIVE 32; no close where the word and the vote disagree |
| Phone width: the grid opens at the newest columns, and keeps its place when a column is picked | yes, on version 1's run |

The artifact is private to the operator's account. To publish a change, pass the artifact's URL
with the same file path, and the link stays the same.
