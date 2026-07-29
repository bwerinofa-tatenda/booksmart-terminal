---
name: trace-to-request
description: Review a diff against what was actually asked for — what is missing, what nobody asked for, and what implements a different reading of the request. The second review axis, run separately from defect review. Use before declaring work done, before committing a body of work, or when asked whether a change matches the request.
---

# Trace to request

Adapted from the Spec axis of Matt Pocock's `code-review`.

This is **not** the defect review. `opus-phase-reviewer` and the `opus-reviewer` council ask *is this
code correct and well-made*. This asks a question they do not: **does every changed line trace to
something that was asked for, and does everything asked for appear?**

The two axes are kept apart because each masks the other. Code can be correct, idiomatic, fully tested
and implement the wrong thing; code can do exactly what was asked and be badly built. A single reviewer
holding both questions reliably reports the one with more to say.

## 1. Pin the diff and the request

**The diff.** Establish the fixed point the operator names — a commit, `main`, `HEAD~3`. Confirm it
resolves and the diff is non-empty before reviewing anything. Use three-dot (`git diff <point>...HEAD`)
so the comparison is against the merge-base, and list the commits.

**The request.** Gather it from where requests actually live on this project, in this order:

1. The operator's own words in this conversation — the primary source, and usually terse. Quote them.
2. The task description (`TaskGet`) and any `#nnn` referenced in the commits.
3. The `docs/work-inventory.md` line item, its `## ▶ EXECUTION ORDER` entry, and the decision-log rows
   that ruled it.
4. A sprint document under `docs/` that owns the surface.

If no request exists in any of these, say so and stop — a Spec review against an inferred spec grades
the work against your own assumptions and will pass anything.

## 2. Read the diff against it

Produce three lists. Quote the request line and the hunk for each finding.

- **Missing** — asked for, and absent or partial. Include the halves of a two-part request where only
  one part shipped, and anything the request implied that the diff silently drops.
- **Unasked** — present in the diff, and nobody asked for it. Refactors of adjacent code, improved
  comments, renamed variables, extra configurability, defensive handling for cases that cannot occur,
  abstractions with one caller. Orphan cleanup that the change itself created is asked-for; tidying
  that the change did not create is not.
- **Misread** — present and complete, but implements a *different reading* of the request. This is the
  one worth slowing down for: the operator's requests here are compact ("next to the cvd on the left"),
  so a plausible wrong reading produces work that looks finished and reviews clean. Where a request had
  more than one honest reading, name them and say which one shipped.

## 3. Report

Report the three lists under their own headings, findings first, and do **not** merge them with the
defect review or rank across the two axes. That reranking is what the separation exists to prevent.

Close with the count per list, and state plainly whether the diff, as it stands, delivers what was
asked. Where a finding is a judgement call rather than a clear miss, label it as one.

## Completion criterion

Every hunk in the diff is accounted for — traced to a quoted line of the request, or reported as
**Unasked**. Every distinct thing the request asked for is accounted for — found in the diff, or
reported as **Missing**. An unreviewed hunk is not a pass.

Prefer running this in a fresh context. The author's context holds the reasons each line seemed
justified while it was being written, and those reasons are exactly what a scope-creep review has to
be blind to.
