# News card: the lower-is-better reading goes to inflation and policy rates

```
STATUS: ON MAIN AT `2bc63abb`, NOT DEPLOYED. Every check of the contract passed. The operator's go is "fix it everywhere the fix applies", in `tasks/operator-rulings.md` (2026-10-05, the entry "the lower-is-better reading goes to every release it applies to"). It is a go for the code and not for a deploy.
LAST UPDATED: 2026-10-05T11:42:48Z (pasted), by the dispatching session (`booksmart-terminal-0d`), after the merge. Before that, 11:32:41Z, at the dispatch.
DONE:
- The ruling entry, and the read of the name rule, its tests, the other surfaces, and the stored releases; the Premises below.
- `ed020810`: D634 is in `docs/work-inventory.md`. That commit is a peer session's ("mark D633 as merged into main"); it took my new row with its own edit to D633, because both sat uncommitted in the shared tree.
- `37d1adaa`: the ruling entry, this plan, and the brief.
- The worktree `D:\bs-worktrees\bs-news-lower-all` on the new branch `news-lower-is-better-all`, cut from `37d1adaa`, with `frontend\node_modules` a junction to the main tree's. All three are removed now.
- `4f1ecd02`: the dispatch of the implementer leg (`sonnet-implementer-high`, on `tasks/news-card-lower-is-better-all-brief-2026-10-05.md`, 11:32:41Z), logged here. It read `37d1adaa`, so a line its report cites resolves with `git show 37d1adaa:<path>`.
- The leg's three commits, on `main` since 2026-10-05T11:41:37Z by a fast-forward: fixture `8ea82f7d` (73 passed), red `3a6c89d9` (4 failed, 74 passed, each on the first case of its test), green `2bc63abb` (78 passed). The leg measured those counts at `3cd7b3f0`, `8e06615c`, and `eb2d89c6`. I rebased the branch twice onto `main`, across commits under `tasks/` only, and `git diff` shows the two files unchanged by it. Its mutant, a rule that takes any name holding `rate`, failed one test, the Capacity Utilization Rate one, and was reverted. Its report is `tasks/news-card-lower-is-better-all-report-2026-10-05.md`; I read the three diffs against the brief and they match it.
- My gates in the worktree at `4dad7d99`, the tip after the first rebase, whose two files are those of `2bc63abb`: the card's test file 78 passed, `npx tsc -p tsconfig.app.json --noEmit` exit 0, ESLint on the two files exit 0, and the whole `npx vitest run` 185 files and 2,537 tests passed (11:38:05Z to 11:41:05Z). `git diff --stat` over the branch named the two files.
- `2a4fc7ca`: D634's row carries the commits, the counts, and the revert command, and D632's row points at D634.
- The deploy handover names D634: `tasks/heatmap-and-large-trades-2026-10-04.md`, NEXT item 4.
NEXT: nothing in this plan. D634 reaches the served page at the next `scripts/deploy.ps1` from any session, which builds from `main`. After it, a news card reads a CPI print above its forecast as `missed fc by` in red. Reverting is `git revert 2bc63abb 3a6c89d9`, newest first.
DECIDED:
- The design decisions N1 to N8 in `## Decisions` (mine). The operator ruled that the reading goes everywhere it applies; which releases count, and how the tests change, are my decisions.
- This plan was written by the dispatching session on Opus 5.5, not by a planner leg: the function and its tests were read in this session for D631 and D632, and the plan is three steps.
- Review need check: no review leg. The change is the name rule of one pure function with no I/O and no state; the red and green pair shows the behaviour; one revert undoes it. The dispatching session reads the diff against the brief and runs the gates.
- The full mutation routine doesn't run: the card is not on the signal path, risk and sizing, or data integrity. One mutant runs, for the one test that is never red (N8).
- No prefactor commit, because no product code moves. The first commit renames a test fixture and is test support (N6).
- No deploy by this session. Nothing heavy runs here from 20:55Z until a deploying session says its deploy ended, or until 22:00Z.
OPEN:
- Nothing. The leg's report notes that `npx prettier --check` warns on the two files. Prettier is not a gate in this repo: `frontend/node_modules` holds no `prettier`, and neither `frontend/package.json`, the ESLint config, nor `scripts/hooks/` names it (read 2026-10-05). Nothing follows from the warning.
```

## CONTRACT

**FROZEN:** 2026-10-05

Deliverables.

1. On a news card, for a release whose name holds `inflation`, `CPI`, `PPI`, or `PCE`, or one of
   `funds rate`, `policy rate`, `bank rate`, and `refinancing rate`, in any letter case, the
   surprise row reads a print above the forecast as `missed fc by` and its size, with the `bear`
   tone, and a print below the forecast as `beat fc by` and its size, with the `bull` tone. This
   holds for the lead and for every release after it.
2. A release whose name holds `unemployment` or `claimant count` reads as D632 left it. Every other
   release reads a print above the forecast as the beat. `in line with fc` reads as it does today
   on every release, with no tone.

The checks that decide done.

- The first commit changes the test file only, changes no assert on a reading, and leaves
  `npx vitest run src/features/chart/markerCardContent.test.ts` at 73 passed.
- The red commit, alone, fails exactly the 4 tests the brief names, each on the assert it names,
  and 74 pass.
- After the green commit, the same command reports 78 passed.
- With the rule changed to take any name that holds `rate`, exactly one test fails, the one that
  reads Capacity Utilization Rate, and the change is reverted.
- At the tip, `npx tsc -p tsconfig.app.json --noEmit` exits 0, ESLint on the two files exits 0, and
  the whole `npx vitest run` shows no failure.
- `git diff --stat` over the branch names two files: `markerCardContent.ts` and its test.

Anti-goals.

- No change to the wording or the colour of any row. Rulings 15 and 16 of `tasks/news-mark-plan.md`
  stand.
- No change to how a growth, survey, payrolls, or earnings release reads, or to how an unemployment
  or claimant count release reads.
- No change to `parseRelease`, to the mark on the time axis, or to which release leads a card.
- No backend change: no column, no wire field, no migration, and no change to the ingest, the
  Telegram cards, or the prompts.
- No deploy by this session.

## Premises

Read on `ed0b145e` on 2026-10-05. The two card files last changed in `03ba3e80`.

| # | Claim | Label | Evidence |
| --- | --- | --- | --- |
| R1 | One function decides the direction from the release's name, `isLowerBetter`, and it takes a name that holds `unemployment` or `claimant count`. | measured | `frontend/src/features/chart/markerCardContent.ts:73-74` |
| R2 | `isLowerBetter` has one caller, `releaseRows`, and `parseRelease` already takes the direction as its third argument. | measured | Grep for `isLowerBetter` and `lowerIsBetter` over `frontend/src`: lines 55, 66, 74 and 146 of `markerCardContent.ts`, and no other file |
| R3 | The card is the only place in the product that words or colours a surprise. | measured | `grep -rl` for `beat fc`, `missed fc` and `in line with fc` over `frontend/src`, `src`, `skills` and `config` at `e032ddef`, 2026-10-05T11:22:26Z: `markerCardContent.ts` and its test |
| R4 | The Telegram macro card and the brief prompt print the forecast, the previous, and the actual as plain fields, with no reading. | measured | `_macro_event_card` in `src/booksmart/telegram/formatters.py:1314-1336`; `src/booksmart/ai/prompt_builder.py:1876-1895` |
| R5 | The store holds 39 release names. The rule of N2 reads 16 of them as lower-is-better, and 13 of the 16 are new. | measured | The query below, run 2026-10-05T11:29:47Z: `names 39`, `lower_new 16`, `newly_lower 13` |
| R6 | Eight stored prints have an actual and a forecast that both parse and differ, on a newly matched name. | measured | The same run: `prints_that_flip 8`. By name, from the run of 2026-10-05T11:20:41Z: CPI m/m 1, CPI y/y 1, Core CPI m/m 2, Core CPI y/y 1, Core PCE Price Index m/m 2, Core PPI m/m 1 |
| R7 | No stored print of a policy rate name parses and differs from its forecast. | measured | The run of 2026-10-05T11:20:41Z: 0 for BOJ Policy Rate, Federal Funds Rate, Main Refinancing Rate, Official Bank Rate, and MPC Official Bank Rate Votes |
| R8 | The feed stores the High releases of USD, EUR, GBP and JPY, and the Medium releases of USD. | measured | `src/booksmart/news/calendar.py:36`, `:39` and `:368-374` |
| R9 | `markerCardContent.test.ts` holds 73 tests and all pass. | measured | `npx vitest run src/features/chart/markerCardContent.test.ts` at `ed0b145e`, 2026-10-05T11:27:42Z, with both files clean in the tree |
| R10 | Five tests assert a default-side reading on a release named `Core CPI m/m` or `PPI m/m`, through the `econ` helper's default name or a borrowed name. | measured | `markerCardContent.test.ts:469-479` (the helper), `:540-545`, `:547-554`, `:563-568`, `:622-642` and `:644-650` |
| R11 | No test outside the card's own file asserts a reading. The other test files that name a CPI, PPI or PCE release build a mark and read no surprise row. | measured | R3's grep; Grep for the ten words outside `markerCardContent.test.ts` under `frontend/src`: `useMarkerInfo.test.tsx:55`, `engine/ChartEngine.test.ts:2824` and `:2843`, `overlays/draw.test.ts`, `useOverlayData.test.ts`, `useOverlayData.hydrate.test.tsx`, and the mock fixtures |
| R12 | Average Hourly Earnings m/m is pinned on the default side by a test that exists: 0.1% against 0.3% reads `missed fc by 0.2pp`. | measured | `markerCardContent.test.ts:652-677` |
| R13 | The counts of the three steps: 73 passed after the fixture is renamed; 4 failed and 74 passed at red; 78 passed at green; 1 failed and 77 passed under the mutant. | mechanism | Worked out by reading the tests and the rule, not run. The implementer's counts are the check, and the brief stops the leg when one differs |

The query of R5 and R6, run from PowerShell through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`:

```sql
select count(*) as names,
       count(*) filter (where lower_new) as lower_new,
       count(*) filter (where lower_new and not lower_d632) as newly_lower,
       sum(surprises) filter (where lower_new and not lower_d632) as prints_that_flip,
       string_agg(title, '; ' order by title) filter (where lower_new and not lower_d632)
from (
  select title,
         (title ~* '(unemployment|claimant count|inflation|cpi|ppi|pce|funds rate|policy rate|bank rate|refinancing rate)') as lower_new,
         (title ~* '(unemployment|claimant count)') as lower_d632,
         count(*) filter (where payload->>'actual' ~ '^[+-]?[0-9]+(\.[0-9]+)?(%|K|M|B|T)?$'
                            and payload->>'forecast' ~ '^[+-]?[0-9]+(\.[0-9]+)?(%|K|M|B|T)?$'
                            and payload->>'actual' <> payload->>'forecast') as surprises
  from booksmart_data.news_items
  where kind = 'econ_event'
  group by title
) t;
```

The 13 newly matched names: BOJ Policy Rate, CPI m/m, CPI y/y, Core CPI m/m, Core CPI y/y,
Core PCE Price Index m/m, Core PPI m/m, Federal Funds Rate, MPC Official Bank Rate Votes,
Main Refinancing Rate, Official Bank Rate, PPI m/m, and Prelim UoM Inflation Expectations.

## Decisions

The operator ruled that the reading goes to every release it applies to. These are mine.

- **N1, the card alone.** Nothing else in the product words or colours a surprise (R3, R4), so
  "everywhere" by surface is one function.
- **N2, the rule.** A release is lower-is-better when its name holds, in any letter case, one of
  ten: `unemployment` and `claimant count` (D632); `inflation`, `CPI`, `PPI`, and `PCE`; and
  `funds rate`, `policy rate`, `bank rate`, and `refinancing rate`. Each of the eight new ones has
  a stored name behind it (R5). The match is a plain "holds", as D632's is.
- **N3, what stays.** Growth, surveys, payrolls, and Average Hourly Earnings m/m read a print above
  the forecast as the beat. Earnings is the one I weighed: a higher print is higher wage inflation
  and also higher income, and it prints beside the payrolls number, so it stays on that side. A
  test already pins it there (R12).
- **N4, rejected words.** A bare `rate` would take Capacity Utilization Rate, where higher is the
  better number. A bare `price` can sit in the name of a house or a commodity price, where higher
  is the usual better reading; the stored price index is taken by `PCE`. A whole-word condition on
  the three-letter words adds a rule with nothing stored that needs it. A name outside the ten
  reads the default side until the rule is widened, and D634's gate covers that.
- **N5, the frame, and the reading I rejected.** After this change the card follows one frame: for
  unemployment, inflation, and the policy rate, the lower number is the better one. The rejected
  reading is that the message leaves inflation alone, because whether a higher inflation print is
  the better number depends on who reads it. A currency calendar reads a CPI above its forecast as
  good for the currency; that is my recollection, I didn't check it in this session, and nothing
  here rests on it. The message answers a line that named CPI, so I take it as covering inflation
  and rates.
- **N6, the tests' fixture is renamed first, in its own commit.** The default release of the news
  tests is `Core CPI m/m`, and two tests borrow `PPI m/m` (R10). They are tests of the default
  reading, the unit and the count, so the fixture becomes `Core Retail Sales m/m` and the borrowed
  name `Non-Farm Employment Change`. No assert on a reading changes in that commit. Rejected:
  turning the eight asserts round in place, which would make tests about the default reading into
  tests about inflation.
- **N7, three commits: fixture, red, green.** The red commit adds four tests that fail, two for
  each new family, and one that passes.
- **N8, one mutant for the test that is never red.** The test that keeps Capacity Utilization Rate
  on the default side passes before and after the change, so a green run says nothing about it.
  After the green commit the implementer changes the rule to take any name that holds `rate`, sees
  that test fail alone, and reverts.

## Steps

The brief, `tasks/news-card-lower-is-better-all-brief-2026-10-05.md`, carries the detail. Three
commits on the branch `news-lower-is-better-all`, in this order.

1. **Fixture.** The default release of `markerCardContent.test.ts` and the borrowed one get new
   names. Verify: 73 passed.
2. **Red.** Add five tests. Verify: 4 failed and 74 passed, each failure on the assert the brief
   names.
3. **Green.** In `markerCardContent.ts`, `isLowerBetter` takes the ten words of N2. Verify: 78
   passed. Then the mutant of N8, with no commit.

Then, by the dispatching session, in the worktree: the type check, ESLint on the two files, the
whole vitest run, and the read of the diff. Then the branch goes onto `main` and is pushed, and
D634 gets its commits.

## Risks

- `main` moves while the leg runs. The branch is brought up to `main` before the gates, so the
  gates read the tree that lands.
- The whole vitest run took about 130 seconds earlier today on a host short of memory. It runs well
  before 20:55Z.
- The session that was to deploy tonight has closed. The change ships with whichever deploy comes
  next from `main`, and D634 names the two commits to revert to hold it.
