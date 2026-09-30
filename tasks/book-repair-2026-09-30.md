# Repair the order book after a queue overflow evicts book updates

```
STATUS: PLANNING. The planner is running.
LAST UPDATED: 2026-09-30T06:53:52Z, at the dispatch.
DONE: `docs/nq-rth-divergence-2026-09-30.md` (`a34b4fe9`, `30f63037`), the diagnosis this repairs.
NEXT: the planner is RUNNING: `opus-planner` (Opus 5.5 high), reading main at the commit that adds this file. Scope: the report's "Proposed fix", Part 1 (mark the book unseeded when `_enqueue_event` evicts a book event, and make the reseed re-armable mid-session, gated on the queue draining, with backoff). Part 2, stopping the overflow, is out of scope. It writes the plan below this STATUS block, in this file. Check: `git diff --stat -- tasks/book-repair-2026-09-30.md`. Then dispatch the implementer (`opus-implementer-high`, model overridden to Sonnet) on a brief in a worktree, then gates, then one deploy carrying this and D620.
DECIDED: operator go in words 2026-09-30 (`tasks/operator-rulings.md`), my recommendation (D298). Plan on `opus-planner`; implement on Sonnet at high for this task only; no review step, by the operator's ruling. The deploy carries D620 (the drop-dim renderer change, green on main) as well.
OPEN: what the plan decides on the three risks the estimate named: the trade and quote gap while a reseed cycles the market-data stream, blank NQ columns while the queue still overflows, and head-of-line blocking of `rithmic.command` by repeated requests.
```
