# Deploy batch 2026-09-27: priority rows 1, 2 and 7

```
STATUS: merged into main at `464fc1bb`; the gates on merged main are running; the deploy waits on the stack
LAST UPDATED: 2026-09-27T00:25:23Z, at the merge. `464fc1bb merge(batch): bring rows 1, 2 and 7 into main`; `git diff --stat ede1fbe4 HEAD -- src frontend/src config skills alembic services deploy Dockerfile` printed nothing, so main's product code is the reviewed tree. The full suite and ruff on main run in the background from 00:25:12Z: log `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\2a305b44-2ea8-4bb4-826c-8303ab40c892\scratchpad\main-suite-464fc1bb.log`; check its last line for the pytest summary. Before that, 00:17:10Z: the review returned
DONE: branch `batch-0927` in worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-batch`, cut from main at `0000d48b`. `ded7854c` merges `feed-lag` at `2d7b580a` (row 2: D592 and D594, 6 files). `52b81eb1` merges `panel-unblind` at `78142d29` (row 7, 9 files). `ede1fbe4` merges `ledger-filing` at `34057ebe` (row 1's P1 and P2, 9 files). The three file sets are disjoint; the batch diff against `0000d48b` is 24 files, 568 insertions and 83 deletions. Gates at `ede1fbe4`, run 00:04:25Z to 00:10:17Z: `npx tsc -b` exit 0; `8426 passed, 1 skipped, 26 deselected, 242 warnings in 322.76s`; ruff `All checks passed!`. Review (`opus-code-reviewer`, returned 00:12:18Z): `docs/deploy-batch-2026-09-27-review.md`, verdict SHIP, no blocker, no major, one minor (R7-1). Merged into main at `464fc1bb` (main's 19 files and the batch's 24 share none, so the merge was clean)
NEXT: read the last lines of the suite log above: the full suite and ruff on merged main, run because main's `first_screen` scripts and tests never ran beside the batch code. Then `scripts/deploy.ps1` once the stack is up, then the two step 5s in DECIDED
DECIDED: one integration branch, so the review reads one range and main takes product code only after the review (reviews at critical points, 2026-09-23). After the deploy: D594 step 5 (`RECORDER_BBO_SIZE_SAMPLE_MS: "1000"` in the compose `environment:` of the three products, then the recreate its plan gives) and D592 step 5 (the census in each product, then one recreate and the bridge log check for `unsubscribe_options_symbols`). Row 1's P3 joins only if Step 1.5's replay prints `P3 GATE: IN`. R7-1 doesn't block the deploy: the new token reaches no mechanical vote (the brain reads it beside `vote="+0"`), and the narrative already prints this field's raw codes (`INTERNAL_DISAGREE`, `WARMING`) through `narrative.py:65`, so STALE_CLOCK is one more code of the same kind, not a new class of leak
OPEN: (1) The deploy needs the stack, and the stack has been down since 2026-09-26T19:40:08Z (`docker ps` empty at 23:29:26Z); starting it is the operator's call. (2) Row 1's P3 needs the database for its replay, so it waits on (1) too. (3) R7-1's wording is the operator's: the prompt line below, the narrative mapping, both or neither
```

## What each row brings

| Row | Plan | Branch at merge | Takes effect on |
|---|---|---|---|
| 1 | `tasks/ledger-filing-2026-09-26.md` (D602) | `ledger-filing` at `34057ebe` | A rebuild |
| 2 | `tasks/plan-shutdown-feed-order-2026-09-22.md` (D592), `tasks/plan-bbo-sampling-2026-09-22.md` (D594) | `feed-lag` at `2d7b580a` | D592: a rebuild. D594: a rebuild, then the compose value and a recreate |
| 7 | `tasks/panel-unblind-2026-09-22.md` | `panel-unblind` at `78142d29` | A rebuild |

## R7-1, finished but unapplied

The wording is prompt and narrative text, so it's the operator's. Both options are ready.

- **(a) Prompt line.** In each of `skills/{es,gc,nq}/trader_expert.md`, after the bullet that ends "Otherwise Flow vote = 0 (never a vote, see the data-quality gates)." (lines 81 and 82 in all three), add:

  ```
  - `agreement="STALE_CLOCK"` on `<flow_vote>` means SVI's volume clock has stopped
    advancing, so its label is stale. Flow does not vote, the same as while SVI is warming.
  ```

  It's additive, so it's safe against the deployed image and the new one. It takes effect at each product's next process start (`skills/` is a live mount). No behaviour to pin.
- **(b) Narrative mapping.** Render the token as a phrase where `narrative.py` binds `flow_agreement`. The red test renders a narrative with `flow_agreement="STALE_CLOCK"` and asserts the literal is absent. Mapping only this code would leave `INTERNAL_DISAGREE` and `WARMING` raw beside it, so the consistent version maps every agreement code, which is a larger wording decision.
