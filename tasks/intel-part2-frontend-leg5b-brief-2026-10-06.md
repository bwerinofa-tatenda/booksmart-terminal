# Brief: Intel redesign part 2, frontend leg 5b (the rest of plan step 6.8)

This brief comes first. The brief of leg 5, loaded after it, still holds for everything that
this one doesn't change: the rules for edits, commits, commands, code, and the report.

## What happened

Leg 5 committed steps 6.6a, 6.6b, and 6.7. It then made most of the edits of step 6.8 and ended
before the commit, when the provider refused one request. Nothing is wrong with that work. **You
finish step 6.8 and commit it. You don't redo anything, and you don't undo anything.**

## The state you start from

Measured at 2026-10-06T11:16:24Z. Your first two commands check it. Stop and report if either
prints something else.

```
git -C D:\bs-worktrees\bs-intel-part2 log --oneline -3
git -C D:\bs-worktrees\bs-intel-part2 status --porcelain
```

- HEAD is `c9a05360` (step 6.7), over `9e4eef89` and `23f99f53`.
- `status --porcelain` prints eight modified files and nothing else:

  ```
   M frontend/contract/ws_contract.json
   M frontend/src/services/datasource/MockDataSource.ts
   M frontend/src/services/mock/fixtures/events.ts
   M frontend/src/services/mock/history.ts
   M frontend/src/services/mock/orchestrator.ts
   M frontend/src/services/ws/topics.ts
   M frontend/src/types/events.ts
   M frontend/src/types/history.ts
  ```

**Those eight files hold work that exists nowhere else.** Never run `git checkout`, `git
restore`, `git stash`, `git reset`, or `git clean`, and never rewrite one of them whole.

## What is left, measured by the caller

1. `services/datasource/MockDataSource.ts`: four things of the plan's row are still there.
   `listBriefs`, `getBrief` with its doc comment, `FIVE_SECTION_BRIEF_MD`, and `WEEKLY_BRIEF_MD`.
   Remove each as its own edit. The type check names the first two today:

   ```
   src/services/datasource/MockDataSource.ts(262,11): error TS6133: 'listBriefs' is declared but its value is never read.
   src/services/datasource/MockDataSource.ts(280,11): error TS6133: 'getBrief' is declared but its value is never read.
   ```

   After the four are gone, run the type check. If it names an import of that file with no
   reader, remove that name from the import. The plan expects `pick`, `randInt`, `seededStream`
   and `numOrDefault` to keep a reader each; if one doesn't, say so in the report.
2. `services/ws/latestFrameCache.ts`: the comment near line 20 still lists `MARKET_BRIEF` among
   its streams. Take that one name out of the list. No code changes.
3. The count check of the plan's lines 3929 to 3930 prints `7` today: six lines of
   `MockDataSource.ts` and the one of `latestFrameCache.ts`. After the two items above it must
   print `0`.

## Then check the whole step, and commit it

The earlier leg didn't report on step 6.8, so its edits are checked by you, not assumed.

1. Read the plan's table for step 6.8 (lines 3901 to 3912 of
   `tasks/intel-redesign-part2-plan-2026-10-05.md`), and read
   `git -C D:\bs-worktrees\bs-intel-part2 diff` for each of the eight files beside its row. A
   row that isn't fully done is finished now. A change that no row names is a finding: write it
   in the report and leave it.
2. Check "What stays, although it sits beside what goes" in the brief of leg 5 against the same
   diff. A removed line that is on that list is a finding: stop and report.
3. Run the five verifies of step 6.8, the type check, and `npx eslint` over the `.ts` files of
   the step. The predicted outputs are in the brief of leg 5, in the table "What each step's
   verify prints".
4. `git -C D:\bs-worktrees\bs-intel-part2 status --porcelain` must list the eight files and
   `frontend/src/services/ws/latestFrameCache.ts`, nine in all, and no other.
5. Commit those nine paths with the subject `refactor(services): stop declaring the brief`.
6. Run `npx vitest run src/services` once, with a timeout of 300,000 ms, and
   `npx vitest run src/features/intel src/app`, with the same timeout.

## The report

Add to `D:\bs-worktrees\intel-part2-leg5-report.md`; don't rewrite what it holds. Add the row
for step 6.8, the result of each check above, and the sections that the brief of leg 5 asks for
at the end (names that lost their last reader, differences from the plan, claims not run,
ambiguities, and the final `status` and `log --oneline ec01c1da..HEAD`). Print the report as
your last message.
