# Deploy batch 2026-09-27: priority rows 1, 2 and 7

```
STATUS: deploying. The operator said to bring the stack up at about 05:15Z (`tasks/operator-rulings.md`, 2026-09-27)
LAST UPDATED: 2026-09-27T05:27Z, at the deploy's dispatch. Pre-deploy checks at 05:23:35Z, HEAD `b03f741c`: `git status --porcelain --untracked-files=all` over the Dockerfile's paths (`alembic alembic.ini config Dockerfile pyproject.toml scripts skills src`), `services/rithmic-bridge`, the SPA source, the compose files and `deploy` printed nothing, so the image equals a clean checkout and `-Force` only passes the peers' dirty `docs/` and `tasks/` files; `.env.prod` last written 2026-09-23T08:11:50Z, before all five env_file containers were created (2026-09-25T16:35Z), so nothing is staged; DNS resolved all five hosts; 3,502 MB free, commit 21.4 of 41.2 GB; `CADDY_DOMAIN=localhost` read off the edge container; `up -d --dry-run timescaledb nats` said timescaledb `Running` and nats `Starting`, so neither is recreated. What ships since the images of 2026-09-25T16:34:55Z: the batch and the first screen's scripts, no alembic file, no bridge file, no frontend source. Before that, 2026-09-27T00:54:20Z. The gates on merged main at `464fc1bb`, run 00:25:12Z to 00:31:05Z: `8581 passed, 1 skipped, 26 deselected, 242 warnings in 344.47s`, pytest exit 0; ruff `All checks passed!`, exit 0. Before that, 00:25:23Z, the merge: `464fc1bb merge(batch): bring rows 1, 2 and 7 into main`; `git diff --stat ede1fbe4 HEAD -- src frontend/src config skills alembic services deploy Dockerfile` printed nothing, so main's product code is the reviewed tree. Before that, 00:17:10Z: the review returned
DONE: branch `batch-0927` in worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-batch`, cut from main at `0000d48b`. `ded7854c` merges `feed-lag` at `2d7b580a` (row 2: D592 and D594, 6 files). `52b81eb1` merges `panel-unblind` at `78142d29` (row 7, 9 files). `ede1fbe4` merges `ledger-filing` at `34057ebe` (row 1's P1 and P2, 9 files). The three file sets are disjoint; the batch diff against `0000d48b` is 24 files, 568 insertions and 83 deletions. Gates at `ede1fbe4`, run 00:04:25Z to 00:10:17Z: `npx tsc -b` exit 0; `8426 passed, 1 skipped, 26 deselected, 242 warnings in 322.76s`; ruff `All checks passed!`. Review (`opus-code-reviewer`, returned 00:12:18Z): `docs/deploy-batch-2026-09-27-review.md`, verdict SHIP, no blocker, no major, one minor (R7-1). Merged into main at `464fc1bb` (main's 19 files and the batch's 24 share none, so the merge was clean)
NEXT: read the deploy. It runs in the background as `<scratchpad>\run_deploy_batch1.ps1` (which sets `CADDY_DOMAIN=localhost` and runs `.\scripts\deploy.ps1 -Force` from main), dispatched about 05:27Z at the HEAD this line is committed in; log `<scratchpad>\deploy-batch1.log`, exit code `<scratchpad>\deploy-batch1.rc`. Scope: the whole stack, rows 1 (P1 and P2), 2 and 7. `Test-Path <scratchpad>\deploy-batch1.rc` says whether it finished, and the log's last lines say how. Then the two step 5s in DECIDED
DECIDED: one integration branch, so the review reads one range and main takes product code only after the review (reviews at critical points, 2026-09-23). After the deploy: D594 step 5 (`RECORDER_BBO_SIZE_SAMPLE_MS: "1000"` in the compose `environment:` of the three products, then the recreate its plan gives) and D592 step 5 (the census in each product, then one recreate and the bridge log check for `unsubscribe_options_symbols`). Row 1's P3 joins only if Step 1.5's replay prints `P3 GATE: IN`. R7-1 doesn't block the deploy: the new token reaches no mechanical vote (the brain reads it beside `vote="+0"`), and the narrative already prints this field's raw codes (`INTERNAL_DISAGREE`, `WARMING`) through `narrative.py:65`, so STALE_CLOCK is one more code of the same kind, not a new class of leak
OPEN: (1) Closed 2026-09-27 at about 05:15Z: the operator said to bring the stack up. (2) Row 1's P3 needs the database for its replay; the database is up, and P3 joins the second batch on `P3 GATE: IN`. (3) R7-1's wording is the operator's: the prompt line below, the narrative mapping, both or neither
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
