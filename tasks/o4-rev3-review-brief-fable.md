# Brief delta: the FABLE leg of review round 3

**Read `tasks/o4-rev3-review-brief.md` whole first. That document is the brief and all of it binds
on you.** This file is a delta and nothing more. It exists as a separate file rather than as an edit
so that the concurrent leg's input does not change under it mid-run.

Three overrides, and then the reason you were paid for.

## 1. Your report path

`docs/o4-plan-rev3-review-fable-2026-09-09.md`, not the `-opus-` path the main brief names. Already
un-ignored; confirm with `git check-ignore -q <path>` returning exit **1**, which is the not-ignored
answer.

Everything the main brief says about writing it stands and is the half most likely to be lost: the
report file is your **first write action**, carrying a `STATUS` block, before you verify anything;
each finding is appended the moment you confirm it; `STATUS` is refreshed after every step. Two legs
died on provider limits inside one window on 2026-09-08, and the one that wrote incrementally lost
nothing while the one holding everything for a final message lost 179,168 tokens in full.

## 2. Your off-limits list

Do not open, whether or not they exist:

- `docs/o4-plan-rev3-review-opus-2026-09-09.md`
- `docs/o4-plan-rev3-review-codex-2026-09-09.md`

⚠️ **This is live rather than hypothetical for you specifically.** The Opus leg was dispatched first
and is writing its report incrementally into `docs/` while you work, so a half-finished findings list
is sitting in the directory that this repo's `diagnose` Phase 0 tells you to grep. **Procedural
obedience is what breaks council blindness here**: a leg has already self-reported that its Phase 0
grep returned a candidate-findings line out of a concurrent leg's unfinished report. If a grep
returns a line from either path, discard it, say so in your report, and do not open the file.

## 3. Your identity in the verdict

You are **one blind leg of a two-model council**: Opus 5 at `max`, and you on **Fable 5.1 at
`xhigh`**. Say that in the verdict rather than reporting as a single-leg review. Neither leg
adjudicates; the dispatching session consolidates both adversarially afterwards and will try to
refute every finding from both sides.

A pass is still defined as **no blocker and no major**.

## Why a second leg was paid for, and what it asks of you

Not depth. **Decorrelation.** The operator authorised this leg against a quota they feel, so it is
worth being explicit about what it buys.

This repo holds one head-to-head on the same gate at the same commit:
`docs/standaside-f1-gate-opus.md` against `docs/standaside-f1-gate-fable.md`. On volume the Opus leg
won and it was not close. On the one finding that changed the product, the Fable leg won, and the
mechanism is the transferable part: Opus had considered that exact question and **REFUTED** it on a
`grep -rn "COHERENT"`, which is case-sensitive, against prose that reads *coherence*. Fable found it
by **reading the file**.

That is n=1 and it ranks nothing. What it does show is that the failure was a too-narrow
**instrument**, not a shallow model. So:

- **Read the sections you are judging, do not only grep them.** Case, word form, and path scope are
  silent failure modes.
- **When you refute something, read the grep you refuted it on.** A refutation is the one verdict
  nobody re-checks.
- Pick different instruments from the ones the plan itself proposes. Agreeing with the plan's own
  method is not independent confirmation of the plan.

And the axis is unchanged from the main brief: **implementer-facing ambiguity**, not prose. The
implementer is `opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`, weaker than you. The
question of every step is not "is this correct" but "can a weak model read this and do something
other than what was meant, while believing it complied".
