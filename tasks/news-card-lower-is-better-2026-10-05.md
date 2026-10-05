# News card: a release where lower is better reads the other way

```
STATUS: DONE ON MAIN, NOT DEPLOYED. The change is two commits on `main`, every check of the contract passed, and the decision row is D632. This session runs no deploy. The operator's go is "3 things: 1. fix that", in `tasks/operator-rulings.md` (2026-10-05, the entry "a release where lower is better reads the other way").
LAST UPDATED: 2026-10-05T08:06:24Z, by the dispatching session (`booksmart-terminal-0d`), after the merge.
DONE:
- The ruling entry, and the read of the card's surprise rule, its tests and the stored releases; the Premises below.
- `63efc8d8`: D632 opened in `docs/work-inventory.md`.
- `f38bef2c`: the ruling entry, this plan and the brief.
- The worktree `D:\bs-worktrees\bs-news-lower` on the new branch `news-lower-is-better`, cut from `f38bef2c`, with `frontend\node_modules` a junction to the main tree's.
- `d7ab0593`: the dispatch of the implementer leg, `sonnet-implementer-high` on the brief, reading `f38bef2c`. It returned two commits, and its report is `tasks/news-card-lower-is-better-report-2026-10-05.md`. The branch was rebased onto `main` once before the merge, across commits under `tasks/` and `docs/` only, so the report's shas map to these: red `1d4a0eb0` is `ace79991`, green `6f6f7f44` is `03ba3e80`.
- `ace79991` red (4 failed, 69 passed, each on the assert the brief names), `03ba3e80` green (73 passed). `main` was fast-forwarded to `03ba3e80`.
- The contract's checks, run by this session at `03ba3e80` in the worktree: the card's test file 73 passed; `npx tsc -p tsconfig.app.json --noEmit` exit 0; ESLint on the two files exit 0; the whole `npx vitest run` 185 files and 2,532 tests passed; `git diff --stat` over the branch names the two files. I read the whole diff against the brief.
- D632 in `docs/work-inventory.md` carries the commits and the gates.
NEXT: nothing for this session after the push and the removal of the worktree `D:\bs-worktrees\bs-news-lower` and its branch. The card changes on the served page at the next `scripts/deploy.ps1`. Session `booksmart-terminal-e0` planned one from `main` for the CME daily break of 2026-10-05, 21:00Z to 22:00Z, and closed at about 11:14Z without running it (updated 2026-10-05T13:11:21Z, pasted). Whether a session runs that deploy is in NEXT item 4 of `tasks/heatmap-and-large-trades-2026-10-04.md`; the change ships with the next deploy from any session. To hold it, revert before that deploy, newest first: D634 (`2bc63abb 3a6c89d9`) sits on top of it now, then `03ba3e80 ace79991`.
DECIDED:
- The design decisions M1 to M6 in `## Decisions` (mine). The operator ruled the behaviour; which releases count, and where the rule lives, are my decisions.
- This plan was written by the dispatching session on Opus 5.5, not by a planner leg: the one function and its tests were already read in this session for D631, and the plan is two steps.
- Review need check: no review leg. The change is one branch in a pure function that maps two readings to a span of text, with no I/O and no state; the red and green pair shows the whole behaviour; one revert undoes it. The dispatching session reads the diff against the brief and runs the gates.
- The mutation routine doesn't run: the card is not on the signal path, risk and sizing, or data integrity, so the committed red and green pair is the bar.
- No prefactor commit. No code has to move before the new behaviour fits: the direction is a new argument with a default, and the name rule is a new function.
- No deploy by this session. The card changes on the served page at the next `scripts/deploy.ps1`. Session `booksmart-terminal-e0` runs one from `main` in the CME daily break of 2026-10-05, 21:00Z to 22:00Z; nothing heavy runs here from 20:55Z until e0 says its deploy ended.
OPEN:
- Closed 2026-10-05T10:52:53Z. Inflation, price and rate releases kept reading a print above forecast as `beat` in green (M6), and the operator was told in one line. The operator's answer is "fix it everywhere the fix applies" (`tasks/operator-rulings.md`, 2026-10-05). The work is D634, in `tasks/news-card-lower-is-better-all-2026-10-05.md`, under its own contract; this plan's contract stays as frozen.
```

## CONTRACT

**FROZEN:** 2026-10-05

Deliverables.

1. On a news card, for a release whose name holds `Unemployment` or `Claimant Count`, the surprise
   row reads a print above the forecast as `missed fc by` and its size, with the `bear` tone, and a
   print below the forecast as `beat fc by` and its size, with the `bull` tone. This holds for the
   lead and for every release after it.
2. Every other release reads as it does today. `in line with fc` reads as it does today on every
   release, with no tone.

The checks that decide done.

- The red commit, alone, fails exactly the 4 tests the brief names in `markerCardContent.test.ts`,
  each on the assert it names, and 69 pass.
- After the green commit, `npx vitest run src/features/chart/markerCardContent.test.ts` reports
  73 passed.
- At the tip, `npx tsc -p tsconfig.app.json --noEmit` exits 0, ESLint on the two files exits 0, and
  the whole `npx vitest run` shows no failure.
- `git diff --stat` over the branch names two files: `markerCardContent.ts` and its test.

Anti-goals.

- No change to the wording or the colour of any row. Rulings 15 and 16 of `tasks/news-mark-plan.md`
  stand.
- No change to how an inflation, price, rate, growth or payrolls release reads, or any other release
  the name rule doesn't match.
- No backend change: no column, no wire field, no migration, and no change to the ingest.
- No change to the mark on the time axis, which stays uncoloured (rulings 1 and 2), or to which
  release leads a card.
- No deploy by this session.

## Premises

Read on `4e04f540` on 2026-10-05. The two card files last changed in `3a4bd483`.

| # | Claim | Label | Evidence |
| --- | --- | --- | --- |
| Q1 | One function builds the surprise span, `parseRelease(actual, forecast)`, and it reads a positive difference as the beat whatever the release is. | measured | `frontend/src/features/chart/markerCardContent.ts:51-66` |
| Q2 | `parseRelease` has one caller in the product, `releaseRows`, and the tests call it directly with two arguments. | measured | Grep for `parseRelease\(` over `frontend/src`, `src`, `skills` and `config`: `markerCardContent.ts:138`, and `markerCardContent.test.ts:728-754` |
| Q3 | The words `beat fc`, `missed fc` and `in line with fc` are written in no other product file, so no prompt, brief, or Telegram message carries this reading. | measured | Grep for those three strings over the same four trees: `markerCardContent.ts` and its test only |
| Q4 | `releaseRows` holds the release's name when it calls `parseRelease`: its argument is a `NewsPinLive`, whose `name` is the event name. | measured | `markerCardContent.ts:124-143`; `overlays/data.ts:127-142` |
| Q5 | The stored row carries no direction. The `payload` keys of an economic row are `actual`, `country`, `event_date`, `event_name`, `event_time`, `forecast`, `impact`, `previous` and `url`, and all 79 economic rows come from `forexfactory_xml`. | measured | `select distinct jsonb_object_keys(payload) from booksmart_data.news_items where kind='econ_event'` and `select source, count(*) ... group by 1`, run 2026-10-05T07:50Z |
| Q6 | Three stored release names hold `unemployment` or `claimant`: Unemployment Rate (USD), Unemployment Claims (USD) and Claimant Count Change (GBP). | measured | `select title, country, event_time, actual, forecast, previous from booksmart_data.news_items where kind='econ_event' and (title ilike '%unemployment%' or title ilike '%claimant%')`, 6 rows, run 2026-10-05T07:50Z |
| Q7 | The stored prints of those names: Unemployment Rate 4.1% against 4.2% (2026-08-07), 4.1% against 4.1% (2026-09-04) and 4.2% against 4.1% (2026-10-02); Claimant Count Change 27.8K against 8.3K (2026-09-15); Unemployment Claims is due 2026-10-08 with a forecast of 200K. | measured | The query of Q6 |
| Q8 | The feed can store a name that isn't stored yet: it admits every High release of its countries and every Medium release of the chart's Medium countries. | measured | `src/booksmart/news/calendar.py:368-372` |
| Q9 | `markerCardContent.test.ts` holds 70 tests and all pass. | measured | `npx vitest run src/features/chart/markerCardContent.test.ts` at `4e04f540`, 2026-10-05T07:55:06Z, with both files clean in the tree |
| Q10 | One test asserts the old reading for a matching name: `prints every release's numbers and surprise whichever one leads` expects `beat fc by 0.1pp` for Unemployment Rate at 4.2% against 4.1%. No other test under `frontend/src` reads the surprise of a matching name. | measured | `markerCardContent.test.ts:652-677`; Grep for `Unemployment`, `Claimant` and `obless` over `frontend/src` finds that test and one name in `overlays/draw.test.ts:537`, which builds a mark and no card |
| Q11 | The same test pins a name that holds `Employment` and not `Unemployment`: Non-Farm Employment Change at 29K against 89K reads `missed fc by 60K`. | measured | `markerCardContent.test.ts:660-671` |
| Q12 | The red tests run although one of them passes `parseRelease` a third argument it doesn't declare yet: vitest strips the types and doesn't check them, and JavaScript ignores an extra argument. | mechanism | Not run in this session; the red step's count is the check, and the brief stops the leg if it differs |

## Decisions

The operator ruled the behaviour: where lower is better, the row reads the other way. These are mine.

- **M1, the card decides, from the name.** The stored row and the wire carry no direction (Q5), and
  nothing but the card writes this reading (Q3). Rejected: a direction column filled at ingest. That
  is a migration, a wire field and a server deploy for a fact the name already carries, and nothing
  on the server would read it.
- **M2, a rule on the name, not a list of three.** A release counts when its name holds
  `unemployment` or `claimant count`, whatever the letter case. That covers the three names stored
  (Q6) and the rest of the family, such as an unemployment change, which the feed can store without
  notice (Q8). Rejected: an exact list of the three names. A new or renamed release of the family
  would read the old way with no failure anywhere, which is the fault being fixed. The rule doesn't
  catch Non-Farm Employment Change, and a test already pins that (Q11).
- **M3, `parseRelease` takes the direction as a third argument.** It defaults to the reading of
  today, so the two-argument tests stay as they are. The function keeps to two readings and a
  direction; a separate module-private function reads the name, and `releaseRows` joins the two.
  Rejected: passing the name into `parseRelease`, which would put the name rule inside the
  arithmetic and inside its direct tests.
- **M4, the words and colours don't change.** `beat fc by`, `missed fc by` and `in line with fc`,
  green for a beat and red for a miss (rulings 15 and 16). Only the side that is the beat changes.
  A print equal to its forecast reads `in line with fc` with no tone, as today.
- **M5, two commits, red then green.** No code has to move first, so there is no prefactor.
- **M6, inflation, prices and rates are out.** A CPI print above its forecast still reads `beat` in
  green. The operator's "that" was the unemployment line, and whether a higher inflation print is
  the better number depends on who reads it. This goes to the operator as one line.

## Steps

The brief, `tasks/news-card-lower-is-better-brief-2026-10-05.md`, carries the detail. Two commits on
the branch `news-lower-is-better`, in this order.

1. **Red.** In `markerCardContent.test.ts`, change one expected row of the test that Q10 names, and
   add three tests: a print above forecast is the miss, a print below it is the beat, and
   `parseRelease` takes the side from its caller. Verify: 4 failed and 69 passed, each failure on
   the assert the brief names.
2. **Green.** In `markerCardContent.ts`, `parseRelease` takes the direction, a new module-private
   function reads it from a release's name, and `releaseRows` passes it. Verify: 73 passed.

Then, by the dispatching session, in the worktree: the type check, ESLint on the two files, the
whole vitest run, and the read of the diff. Then the branch goes onto `main` and is pushed, D632
gets its commits, and e0 is told what landed.

## Risks

- `main` moves while the leg runs. The branch is brought up to `main` before the gates, so the gates
  read the tree that lands.
- The whole vitest run takes about four minutes on this host and it is short of memory. It runs well
  before 20:55Z, when e0's deploy window starts.
