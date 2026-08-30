# Bias surface gate, layers 3 and 4

```
STATUS: in progress
LAST UPDATED: skeleton created by the caller before dispatch, 2026-08-29. Nothing reviewed yet.
LEGS: opus: pending / codex: pending
      codex run 1: raw output will be written to
      scratchpad/codex-leg-raw.txt and appended here verbatim by the caller
CONFIRMED: none
OUTSTANDING: everything. Both legs are about to be launched concurrently.
```

## Scope

Final adversarial gate over **L3 and L4** of `tasks/bias-surface-plan-2026-08-28.md`, run as a
two-model council: Opus 5 at max and Codex `gpt-5.6-sol` at xhigh, launched concurrently by the
caller so blindness is a property of the harness rather than of either leg's discipline.

- **Review revision:** `3552048a`. `frontend/src/features/chart` is byte-identical between
  `3552048a` and HEAD, measured before dispatch, so the working copy is the review revision for
  every file in scope.
- **L3, eight commits:** `935a0a30`, `695924eb`, `d87af4fc`, `96075950`, `4a3dfdd2`, `894d6b13`,
  `b1721010`, `bbfa10ec`.
- **L4, six commits:** `96a5675c`, `bd937dfe`, `0a8dddf7`, `8b13ab2f`, `d758e6f1`, `3552048a`.
- **Diff:** 1,742 lines over 17 files, `git diff '935a0a30^..3552048a' -- frontend/src/features/chart`.
- **Out of scope:** `frontend/src/features/heatmap` and `src/booksmart/**`, both changed by the
  peer session on this shared working tree since the review revision. L5 is dropped by operator
  ruling (D471) and is not built.

## Gates measured before dispatch

| gate | result |
|---|---|
| `cd frontend && npx tsc -b` | exit 0, no output |
| `cd frontend && npx vitest run src/features/chart` | 45 files, 853 tests, all passed, exit 0 |
| L4 close, chart + intel + store | 79 files, 1,204 tests, all passed |
| L3 mutation pass | 15 mutants, 14 killed, 1 equivalent (**M1 survived**) |
| L4 mutation pass | 13 mutants, 12 killed, 1 equivalent (**N13 survived**) |

## Environment note handed to both legs

The main thread's **Bash tool is dead in this session**, measured twice on commands that cannot
return empty. Two earlier legs on this plan ran with a dead Bash and neither said so until the
end of its report. Both legs were instructed to probe Bash as their first action and to declare
the result in their first line.

---

## Opus leg, blind

_pending_

---

## Codex leg, raw output verbatim

_pending_

---

## Caller verification and consolidated findings

_pending_
