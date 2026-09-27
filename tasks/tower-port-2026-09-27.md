# Tower port: U01 to U16 from the scratch repo, then U17

## STATUS

- **STATUS:** STARTED 2026-09-27 on the operator's go in words (`tasks/operator-rulings.md`,
  "Tower keeps the planner's scratch builds and implements through U17"). Tower pauses after U17.
- **LAST UPDATED:** 2026-09-27T06:00Z, session 338c365c: this log written; no worktree yet.
- **DONE:** nothing ported yet.
- **NEXT:** from PowerShell in the main tree:
  `git worktree add "C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower" -b tower/integration HEAD`,
  then `git -C <that worktree> fetch <towerdry> run3-u16:refs/towerdry/run3-u16`, then cherry-pick
  batch 1's commits (below) in order with `-x`.
- **DECIDED (mine, D298):**
  - The unit commits are cherry-picked one by one, so each red and green commit keeps its own
    history; the scratch-only commits are left out (list below).
  - Nothing merges into `main` until the operator's word on the deploy. Main is what the priority
    session builds its deploys from today, so a merge would ship Tower in someone else's deploy.
  - TO13's batches stand: an `opus-code-reviewer` review at high over U01 to U06, and one over U07
    to U17, both on `tower/integration`.
  - U08's freeze check reads batch 1's tip on `tower/integration` in place of batch 1 on `main`
    (the plan's departure 16 assumed batch 1 had landed).
  - The deploy-time gates of each brief (the image import checks, U13's row check) run at the
    deploy, not in the port.
- **OPEN:** none.

## Source

- Scratch repo: `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\338c365c-1e28-4faf-81b6-8627f94d7006\scratchpad\towerdry`
  (`<towerdry>` above), branch `run3-u16` at `3af8896`.
- Its `frontend/` at the base `4d88e9b` is tree `8d833c5f`, equal to `main` at `a04532e9`; its
  `src/`, `tests/`, `alembic/`, `deploy/`, `config/` and `skills/` at `3a80ccd` equal `a04532e9`'s
  tree for tree (measured 2026-09-27 with `git rev-parse <commit>:<path>` in both repos). So every
  unit was built on `a04532e9`.
- Main changed 35 files under the product paths from `a04532e9` to `28a8ae34`. The units touch 514
  files, and 4 of them are in both sets: `frontend/src/services/mock/history.ts` (a rename in the
  units), `src/booksmart/episodes/ledger.py`, `src/booksmart/main.py` and
  `tests/episodes/test_episode_runner.py`. These are where conflicts can occur.

## Commits

Left out (scratch only): `4d88e9b` base, `e779816` heatmap fixtures, `8514802`, `aea0ee5`,
`0c905fd`, `fe01372`, `859bfa0` plan tools and brief drafts, and `a0386aa`, `3a80ccd` (the
imports of `a04532e9`).

Batch 1, U01 to U06, in order: `85ab051 888d615 20211c0 75beb1e` (U01, U02), `b63ffcf b251a06
7cb1eaf 3685294 c8019d9 b1b52d3 dcae094` (U03), `a075eba ffd05a5 454841c d53f009 61fd7f6` (U04),
`8759a0a 6d196a2 fb594e3 321ccd7 be3a108` (U05), `7d2d09d 14dac96` (U06).

Batch 2, U07 to U16: `8a37d67 abc7f3f` (U07), `705c8b1 24ee3d7 908da3b` (U08), `6822e5a 321cb00`
(U09), `bdeb93c f86a7f9` (U10), `a6315b8 0f599fd 56fd822` (U11), `bc7776f 0e99fde` (U12),
`956c1f8 a2d005e c30bc86` (U13), `b1c1922 5d920c4` (U14), `d118979 e69f727 d53e099` (U15),
`2da447e 3af8896` (U16). Then U17, built in the worktree.

## Checks, per batch

- `$env:PYTHONPATH="src"; python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`.
- In `frontend/`: `npx tsc -b` and `npx vitest run`. Never a bare `npm run build`.
- Each brief's file-scoped gates where main's changes could reach them (the four files above).
