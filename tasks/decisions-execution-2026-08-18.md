# Executing the 2026-08-18 decision sheet

> **STATUS: IN PROGRESS.**
> **LAST UPDATED:** 2026-08-18, pre-flight measured, nothing changed yet.
>
> **DONE**
> - Nothing yet. This block is written before the first production action, not after.
>
> **NEXT**
> - Step 1: append `AI_VALUE_REJECT_ENABLED=true` to `.env.prod`, targeted, without echoing
>   the file. Verify with a redacted grep.
> - Then steps 2 to 5 in section 3 below, in that order, in ONE interruption window.
>
> **DECIDED**
> - **Decision 1, the product deploy, is STOPPED and is not attempted.** See section 2. It is
>   the only recommendation on the sheet I am not carrying out, and the reason is a fact that
>   appeared in the tree after the sheet was written.
> - Decisions 6 and 7 are vendor-portal actions with no local half left. They stay the
>   operator's by necessity, not by rule.
> - The autoheal scheduled task is disabled for the window and re-enabled in a `finally`,
>   because it restarts containers every 5 minutes and would race a deliberate recreate.
>
> **OPEN**
> - Decision 1 stays open until the other session commits or reverts its working-tree changes.

---

## 1. What the operator authorised

"continue with the recommendations, lets finish this", 2026-08-18, against the seven
recommendations in `docs/decisions-open-2026-08-18.md`.

| # | Recommendation | Disposition |
|---|---|---|
| 1 | Deploy T24 Layer 1, bundled | 🛑 **STOPPED**, section 2 |
| 2 | Apply `AI_VALUE_REJECT_ENABLED` | executing |
| 3 | Soak window, yes with a start date | recorded, section 4 |
| 4 | D-G, authorise C2 | executing |
| 5 | C1 step 4, the bridge deploy | executing |
| 6 | D-E, rotate at iVolatility | operator, no local half remains |
| 7 | `.env.prod` disclosure, rotate the subset | operator, vendor portals |

## 2. Why decision 1 is stopped, measured rather than judged

The decision sheet said, and it was true when written, that a deploy would ship exactly the
T24 fix plus four chart commits with no migration pending. **That is no longer true.** Measured
immediately before acting:

```
git status --porcelain
 M src/booksmart/core/active_instrument.py
 M src/booksmart/core/models.py
 M tests/test_contract_state.py
?? alembic/versions/0036_active_contract_state.py
?? src/booksmart/core/contract_state.py
```

`scripts/deploy.ps1` builds the image from the **working tree** and then migrates from that
freshly built image. So a deploy right now would:

1. **Apply an untracked migration to the production database.**
   `0036_active_contract_state.py` is not in git. Once applied it bumps alembic's head, and if
   the session that wrote it then edits or renames the file, the database and the repository
   diverge with no way back short of a hand-written down-migration.
2. **Ship another session's mid-flight work.** `ActiveContractModel`, three new provider
   properties and a new `contract_state.py` module that nothing imports yet, committed against
   a deliberately RED test (`5f262dc`, "pin the boot seed order, red").

Neither is mine to take on their behalf, and the first is irreversible in the way that matters.

**What unblocks it, and it is one condition:** the other session commits or reverts
`src/booksmart/core/`, `alembic/versions/0036_active_contract_state.py` and
`tests/test_contract_state.py`. Then re-run the pre-flight and deploy. The T24 change itself is
committed, pushed and unaffected by the wait.

**Nothing else on the sheet depends on the deploy.** Decisions 2, 4 and 5 touch the env file,
the bridge image and the live Rithmic session, none of which is built from the dirty paths.

## 3. The order of operations, and why it is this order

One interruption window, because each restart costs 2 to 6 RTH minutes of tape through the
one-session history-plant limit.

1. **Disable `BookSmartDockerAutoHeal`.** It fires every 5 minutes and restarts containers; a
   deliberate recreate inside its window is a race.
2. **Append the flag to `.env.prod`.** No effect until a recreate.
3. **Build the bridge image** (`docker compose build rithmic-bridge`). Nothing live changes.
4. **Recreate, in one window:** `rithmic-bridge` first so tick flow resumes before the
   consumers come back, then the three product containers with `--force-recreate --no-build`,
   which picks up the flag and deliberately does NOT rebuild the product image from the dirty
   tree.
5. **Verify** before the probe: bridge `connected=true`, tick flow on all three products, the
   flag present in all three containers, no crash loop.
6. **Run C2** (`python scripts/probe_book_reseed.py`), which is decision 4 and is the only step
   that publishes a new command to the production Rithmic session.
7. **Re-enable the autoheal task**, in a `finally`, whether or not any step above failed.

## 4. Decision 3, the soak window

Recorded rather than executed, because it is a block of operator time rather than a command.
The standing recommendation was yes with a stated start date, and the sheet's refinement was to
start it after a few days of repaired tape. **That refinement is void: the repair is not
deployed and cannot be until decision 1 unblocks.** So the start date is a consequence of the
deploy, not of the calendar, and the honest form of the ruling is: yes, starting on the first
full session after T24 Layer 1 is live.
