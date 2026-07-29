---
name: pin-the-defect
description: What makes a test worth keeping, and the mutation check that proves it. Use when writing or reviewing tests, fixing a bug test-first, working red-green-refactor, or judging whether a green suite actually demonstrates anything.
---

# Pin the defect

**A green test is only evidence that the test and the code agree.** Both of the tests that failed this
project were written *from the implementation*, inherited its mistake, and then defended that mistake
through review — one asserted a hold of `3m` computed from the same constant the code used, the other
resolved its fixture through the wrong config file. Each was green, reviewed, and wrong.

So the bar is not "the test passes". The bar is: **change the behaviour and this test is what fails.**

Anti-pattern vocabulary adapted from Matt Pocock's `tdd`; the mutation check is ours and is the part
his does not have.

## Agree the seams first

A **seam** is the public boundary you observe behaviour at. Tests live at seams, never against
internals.

Before writing tests for new work, name the seams you intend to test and put them to the operator. You
cannot test everything, and agreeing the seams up front is how the effort lands on the live emission
path and the complex logic instead of spreading evenly over everything.

## Anti-patterns

- **Tautological** — the assertion recomputes the expected value the way the code does: asserting
  against the same constant the implementation reads, a hand-derived snapshot, a helper shared with
  production. It passes by construction and can never disagree with the code. **Expected values come
  from an independent source: a literal you worked out by hand, the spec, a known-good capture.**
  Where a constant is involved, pin that the constant is *not* the value under test — assert `7.5`
  because that is the answer, not because it is what `THRESHOLD` happens to hold.
- **Resolved off the production path** — the test reaches its fixture, config, or symbol by a route the
  running system does not use. ES and NQ resolve `{es,nq}-draft.yaml` at runtime while the
  `-default.yaml` files serve the prompt builder; a test that reads the wrong one passes against a file
  production never opens. **Resolve through the same call the process makes.**
- **Implementation-coupled** — mocks internal collaborators, reaches private state, or verifies through
  a side channel such as querying the database instead of using the interface. The tell: it breaks on a
  refactor when behaviour has not changed.
- **Horizontal slicing** — all the tests first, then all the implementation. Bulk tests verify
  *imagined* behaviour and commit to a structure before you understand the code. Work in vertical
  slices: one test, one implementation, repeat, each slice responding to what the last one taught.

## The mutation check

Applies to every test that guards something that matters, and to every regression test.

1. Break the behaviour the test claims to guard — invert the comparison, drop the guard clause,
   reinstate the bug you just fixed, return the neighbouring value.
2. Run the suite.
3. **The test you wrote must be the one that fails**, and the failure must name the symptom.
4. Revert the mutation and confirm green again.

A mutation that nothing catches means the guard is not load-bearing: the test is decorative, and the
honest options are to sharpen it or delete it. A mutation caught only by a *different* test means you
pinned something other than what you meant to.

Mutate one thing at a time — a mutation that trips five tests tells you nothing about which one is the
guard.

## The loop

- **Red before green.** Write the failing test first, watch it fail for the stated reason, then write
  only enough code to pass it. A test that has never been red has never been shown to be capable of
  failing.
- **One slice per cycle.** One seam, one test, one minimal implementation.
- **Refactoring is a separate pass**, after green — not part of the cycle.

## Completion criterion

The work is done when, for each behaviour you claimed to pin: the test failed before the fix, passes
after it, and a mutation of that specific behaviour was applied, killed by that specific test, and
reverted. State the mutations you ran and what each killed. "Suite green" on its own does not
demonstrate a guard exists.
