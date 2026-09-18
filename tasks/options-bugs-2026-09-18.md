# Options page defects, operator report 2026-09-18

## STATUS

- **STATUS:** diagnosis leg dispatched, nothing fixed yet
- **LAST UPDATED:** 2026-09-18T15:28:50Z (`[DateTime]::UtcNow`, pasted)
- **DONE:** nothing committed beyond this file
- **NEXT:** leg 1 is RUNNING. Agent `general-purpose` on Opus, read-only diagnosis of all seven
  items below, reading commit `5341dcb1`. Report path:
  `tasks/options-bugs-2026-09-18-diagnosis.md`. Check whether it left anything:
  `ls tasks/options-bugs-2026-09-18-diagnosis.md`. If the leg died, re-dispatch with the prompt
  "Read tasks/options-bugs-2026-09-18.md, execute its BRIEF, and resume from the report's STATUS
  block". When the report is complete: adjudicate it here on the main loop, then write the fix
  plan (CONTRACT block, Premises table) and dispatch fixes to GLM 5.3 Flash via Cline per
  `AGENTS.md`.
- **DECIDED:** one leg at a time (ruling 2026-09-07). Fable session orchestrates only (ruling
  2026-09-04). Diagnosis on Opus, not Sonnet, because it is root-cause work. No fix is applied by
  the diagnosis leg. The operator works the platform's defects sequentially, and options is first.
- **OPEN:** which of the seven are defects, calibration, or by design. Item 8 below is mine, not
  the operator's, and is unconfirmed.

## The report, operator's words 2026-09-18

Applies to all three products (GC, ES, NQ); the screenshot was GC.

1. The only UOA event types seen are SPIKE and BLOCK. There are more types. Recalibrate, or a bug?
2. Net GEX at the top of the screen barely changes. How often is it updated?
3. 1DTE on a Friday must show next Monday's expiry.
4. P/C at the top is always 1.
5. Zero gamma in the GEX ladder and at the top are different.
6. The options tape has been dark for a long time today. Why?
7. Why does the 0DTE GEX regime show 0 today?

## Facts read off the screenshot

- Header clock read `17:25:17`, `18 September 2026 · NY`. Measured in the same minute:
  `[DateTime]::UtcNow` returned `2026-09-18T15:28:50Z`, which is 11:28 ET, a Friday, mid-RTH. So
  the header shows host local time (UTC+2) under an `NY` label. **Item 8, candidate, unconfirmed.**
- Options header strip: `NET GEX +140608.1k`, `ZERO-Γ 4359.1`, `P/C 1.00`, `UOA·8H 0`,
  `SNAP AGE 19m`, `KZ NEW_YORK`. GC last 4392.4.
- GEX ladder, tab ALL: rows 4500, 4450, 4425, 4405, 4400, 4380, 4375, 4300, 4280, 4250, which are
  not contiguous strikes. CALL WALL 4500, PUT WALL 4250. The ZERO-Γ dotted line is drawn on the
  4380 row while the header says 4359.1. Footer: `NET GEX +140608.1k`, `GROSS 334896.1k`,
  `P/C 1.00`, `OI COV 100%`, `GEX BASIS oi`, `BASIS` blank.
- UOA panel: `LAST 100`, split 52/42/6, every row MEDIUM, types only SPIKE and BLOCK. Sample rows:
  `SPIKE 20/0 (0.0×) $200`, `SPIKE 13/1 (281.0×) $2K`, `BLOCK 29/3.1k (0.2×) $102K`,
  `BLOCK 20/0 (0.0×) $118K`. Newest row `23:00:01`; if that is host local time it is Thursday
  17:00 ET, which would match `UOA·8H 0` and item 6.
- 0DTE FOCUS panel: strikes 4575 to 4245, bars only on puts at 4575, 4570, 4550 (spot is 4392),
  `P/C 1.00`, `NEUTRAL MOMENTUM Γ 1.00`, `GEX REGIME -1.00`, and WALL GRAVITY, ZERO GAMMA,
  PC TREND, OI SHIFT all `+0.00`.
- Hedging composite (ALL DTE): GEX REGIME +0.42, WALL GRAVITY -0.14, ZERO GAMMA +0.38,
  PC TREND +0.00, OI SHIFT +0.00.

## BRIEF (leg 1, diagnosis, read-only)

You are diagnosing seven operator-reported defects on the OPTIONS page of the BookSmart dashboard.
`AGENTS.md` is loaded for you; its premise traps bind, and these matter most here: the DB command
and the three-schema trap (ask `information_schema` which schema owns a table), container execs
from PowerShell and never the Bash tool, `docker logs --tail 200` first and check the newest
stamp, never open or render `.env.prod` (no `docker compose config`), `PYTHONPATH=src`, and the
host clock being UTC+2. GC options come from Rithmic through the bridge; ES and NQ come from the
delayed CBOE feed, and NQ is `rth_only=True`.

**Toolset preflight first (D484, three parts):** a uniquely named side-effect file in your
scratchpad whose CONTENT you read back, an impossible-empty stdout check (`git rev-parse HEAD`),
and re-probe after any empty return. If Bash fails either half, use PowerShell for everything.

**Write the report incrementally.** Your FIRST write is
`tasks/options-bugs-2026-09-18-diagnosis.md` with a STATUS block (items done, item in progress,
next command). Append each item's finding the moment it is confirmed and refresh STATUS after
each. Your final message is a courtesy; the file is the deliverable. If your context is getting
heavy, finish the current item, update STATUS and return; a follow-up leg resumes from the file.

**Hard limits.** Read-only. No edit under `src/`, `config/`, `skills/`, `frontend/`, `scripts/`
or `deploy/`. No restart, recreate, deploy or build. SELECT-only SQL. Do not fix anything; the fix
is planned and dispatched separately. Do not spawn subagents.

**Method.** Follow the `diagnose` skill for each item: Phase 0 is one grep over `tasks/` and
`docs/` for the symptom's own identifier, Phase 1 is a command run and its output pasted before
any theory, then ranked falsifiable hypotheses and a control. An absence is not a finding: for any
"nothing arrived" claim, state what the healthy case returns for the same query
(`PYTHONPATH=src python scripts/tape_coverage.py --days 7` exists for bar presence; options need
their own control, e.g. the same query over a day the operator did not complain about). Label
every claim **measured**, **mechanism** or **observed**. Check each item on all three products,
not only GC. Read the "Facts read off the screenshot" section above before starting.

**Order (time-sensitive first):**

- **Item 6, options tape dark.** Identify which frontend panel is the "options tape" and its
  full data path (feed, detector, NATS or event bus, persistence, WebSocket message, component).
  Measure today's flow per product against the previous three trading days: rows per hour in the
  relevant tables, newest row per product, the options feed's own log events, and the bridge's
  options subscription state for GC. Find when it stopped and why. Note that GC weekly roots roll
  and that a Friday is where an expiry-root or subscription refresh defect would show.
- **Item 7, 0DTE GEX regime.** Trace the 0DTE FOCUS composite from computation to render. Why is
  GEX REGIME -1.00 with every other component 0.00, why do only far-OTM-looking put strikes carry
  bars with spot at 4392, and what does the 0DTE bucket contain today (which expiry, how many
  strikes, OI present or zero)? Same-day expiries carry prior-day OI, and `GEX BASIS oi` is
  displayed, so test whether an OI-basis calculation on a fresh or expiring chain yields zero.
- **Item 2, net GEX cadence.** Where net GEX is computed, on what trigger or interval, per
  product; the measured cadence and the count of distinct values over the last 24 h from whatever
  is persisted; how the header receives it (push or poll, which message). Say whether "barely
  changes" is cadence, an OI basis that only moves once a day, a stale snapshot (`SNAP AGE 19m`),
  or a defect.
- **Item 4, P/C always 1.00.** Trace the header and footer P/C to its source field. Measure its
  stored history per product. Find why it is 1.00: a default or fallback, a ratio of two equal or
  empty things, a clamp, or a formatter. PC TREND and OI SHIFT both reading +0.00 in both
  composites is probably the same cause; confirm or refute.
- **Item 5, zero gamma mismatch.** Trace both the header ZERO-Γ value and the ladder's ZERO-Γ
  marker. Different computation, different DTE bucket, different snapshot, or a rendering defect
  where the marker snaps to a row in a non-contiguous strike list (4359.1 is nearer the 4375 row
  than the 4380 row it is drawn on)?
- **Item 1, UOA types.** Enumerate every UOA alert type the code defines and each one's trigger
  condition and thresholds, per product config. Count alerts by type and product over the last 14
  days. For each type that never fires, decide between: threshold out of reach of the live
  distribution (measure how close the data comes), a dead or unreachable code path, or a missing
  input (for example a type needing trade-level prints, sweeps or OI change that the delayed CBOE
  chain or the Rithmic BBO stream cannot supply). Also judge whether the displayed ratios are sane:
  `20/0 (0.0×)` and `13/1 (281.0×)` suggest volume over a zero or near-zero OI, and every row being
  MEDIUM suggests the severity ladder is not discriminating either.
- **Item 3, 1DTE on Friday.** Find where DTE is computed and bucketed, backend and frontend.
  Calendar days or trading days? What does the 1DTE tab contain on a Friday now? The requirement:
  on a Friday, 1DTE shows the next Monday expiry, meaning the next trading-day expiry, so check
  whether `products.MarketHoursSpec` or an existing exchange calendar already gives the holiday
  handling (next Monday a holiday means Tuesday). State every site that would need to change,
  including the UOA `DTE` filter chips (`0`, `≤1`, `≤7`, `>7`) and the `0d`/`1d`/`7d` row labels.
- **Item 8, candidate.** The header clock shows host local time labelled `NY`. Confirm or refute
  in one look at the component; if the UOA row times are also local rather than NY, say so.

**Report shape, per item:** the symptom; a verdict of defect, calibration, by design, or data;
root cause with `file:line` and the identifier; evidence as command plus pasted output; hypotheses
ruled out and how; the control; which products it applies to; the exact proposed change; and the
red test that would pin it, with the assertion that must fail, written at the seam the user
observes. Where a fix is a decision about what the trader should see rather than a coding call,
say so and give the options.
