# Deploy batch 2026-09-01 - adversarial review (Codex leg)

Subject: `tasks/deploy-batch-2026-09-01.md` at commit `7b21df8f`.
Model: Codex `gpt-5.6-sol`, effort `xhigh`. Job `task-mti8flez-g6mc0z`, session
`01a05b76-12e1-78b1-804e-2d1a99e0b6bd`, duration 22m 7s.

## Provenance of this file, which is itself a finding

**This report is NOT in the reviewing leg's own hand. The leg could not write it.** It was
dispatched without `--write`, deliberately, because the brief said read-only and findings-not-
edits. Codex read that as covering its own report file too, tried `apply_patch` at the end of a
22-minute review, and was refused with `writing is blocked by read-only sandbox; rejected by user
approval settings`. Its findings therefore existed only inside the job's stored result, reachable
only through `/codex:result task-mti8flez-g6mc0z`.

The body below is transcribed verbatim from that result by the caller. Nothing is added,
reordered or summarised; the section headings are the leg's own.

Two lessons, and the second is the one that generalises:

1. **A read-only dispatch must still carve out the report path**, or the leg cannot leave the
   artifact the dispatch exists to produce. Next council: pass `--write` scoped to
   `docs/<subject>-<gate>.md`, or state in the brief that the report comes back in the result
   payload and the caller persists it.
2. **A review that returns findings and cannot record them is one interruption away from being
   lost**, which is the failure the tracked-report rule in `AGENTS.md` was written for. It nearly
   read as a leg that produced nothing: the completion summary's first line is an apology about a
   sandbox, and the verdict sits below it.

**And the blindness is asymmetric, which is what makes the two legs worth running.** This leg was
denied Docker entirely: no runtime state, no logs, no mounts, no container creation times, no
Telegram topics, no Task Scheduler. It reviewed the TREE. The Opus leg reviewed the RUNNING
SYSTEM, and its two blockers are both runtime facts this leg could not have reached. Neither leg
alone covers the manifest.

---

## Verdict: REJECT

## Principal blockers

- Commit `b89b8471` changes the bind-mounted `deploy/Caddyfile`. `deploy.ps1` force-recreates
  Caddy, so this change deploys in the window but is absent from the manifest and rollback plan.
- The 261 frontend commits are counted but have no commit-by-commit manifest rows. Completeness
  cannot be reconciled as it can for the 28 Python commits.
- Stack-wide rollback restores images and usually the SPA, but not the four live config changes or
  Caddyfile. Emissions, the ES 1500 threshold, and the new HSTS configuration remain active after
  rollback.
- Section 5 adds `monitoring_critical` but never deliberately restarts the three products or
  verifies post-arm routing. Activation is deferred to unpredictable future restarts.
- Section 4 is not binary or reliably checkable. Notably:
  - `emission_check` records `threshold`, not `thr`, and only appears when a ledger decision is
    processed.
  - News tablets are absent by default because master `pins` is false, despite `pinsGear.news`
    being true.
  - Several criteria are conditional or undefined: "normal," "storm," "roughly two thirds," "if
    one occurs," and "at some point."
  - Caddy failure remains advisory, so `deploy.ps1` can exit 0 without a green edge.

## Additional findings

- The all-path count is 581, not 568.
- The frontend migration attribution is wrong: `0d1e628d` is omitted, while `b4990e48` and
  `568d875f` are test-only commits.
- `97858543` enables persistent options discovery retries but cannot guarantee that an options
  CRITICAL clears.
- The historical-levels rollover diagnosis is correct. However, adding `now` to `refresh` would
  change production code and is not a test-only fix.

## Confirmed correct

- The Dockerfile-derived image set contains 28 commits, with exactly 28 manifest rows and no
  missing or extra SHAs.
- The frontend count is 261 and the migration count is zero.
- The four config commits and thresholds 0.36/0.88/0.32 are correct.
- ES changes from 4000 to 1500.
- Heatmap defaults off, COB on, bias pins off, `pinsGear.news` on, master pins off, and overlay
  revision 3.
- Unknown thread categories raise through strict `_parse_threads`, and `monitoring_critical` is
  currently absent from all profiles.
- The historical-levels test fails exactly as diagnosed on September 1.

## What this leg could not check

Docker runtime state, logs, mounts, container creation times, Telegram topics, and Task Scheduler.
Access was denied for all of them.

**Read that list against the Opus leg's blockers before scoring this one.** Both of that leg's
blockers turn on container `StartedAt` times and live log lines, so every claim in this report
about what "fires at the recreate" inherits the manifest's own premise and was not independently
tested here.
