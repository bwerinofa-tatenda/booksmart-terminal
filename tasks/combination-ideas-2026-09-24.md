# Signal combination ideas: a catalog (2026-09-24)

## STATUS

- **STATUS:** in progress. Ideas and research only; nothing is built, screened or deployed. The
  2026-09-24 ruling *"no build we stop at planning for now"* holds.
- **LAST UPDATED:** 2026-09-24
- **DONE:**
  - This file and the register entry in `tasks/operator-rulings.md` (commit pending in this turn).
- **NEXT:** three research legs are running in the background, dispatched 2026-09-24 from HEAD
  `e6e2e378`. Each writes its own report and keeps its own STATUS at the top of it. Web research
  only; none of them edits anything but its report.

  | Leg | Report | Scope |
  |---|---|---|
  | R-A | `tasks/combination-ideas-2026-09-24/research-orderflow.md` | Auction theory, order flow and footprint practitioners, academic order-flow work, and the AuclairsDad four-algo sequence |
  | R-B | `tasks/combination-ideas-2026-09-24/research-options.md` | Dealer gamma, walls, pinning, vanna and charm, 0DTE, and gold options |
  | R-C | `tasks/combination-ideas-2026-09-24/research-timing.md` | Intraday momentum and reversal, opening range, calendar and event windows, gold fixes, intermarket |

  Check whether a leg left anything: `ls tasks/combination-ideas-2026-09-24/`. While they run, I
  write my own ideas into section 3 from the state sheet and the market dynamics ledger. When all
  three are back, I merge them into section 4 and grade them.
- **DECIDED:**
  - The operator's four-step logic is the frame: group states by polarity, two agreeing states make
    conviction, context says what the market has already done, and a trigger fires the entry.
  - The ideas are mine first (the operator's stated preference); practitioner and academic sources
    are graded and used to check and extend them, never taken on trust.
  - The catalog is not a test list. A test list is a short selection from it, pre-registered, with
    every variant counted, under the rules on the Specialist State Sheet.
- **OPEN:**
  - Which ideas go to a first screen, and on which products. That selection is text a human reads,
    so it comes back to the operator.

## 1. The request

Operator, 2026-09-24, verbatim in `tasks/operator-rulings.md`. The combinations follow a simple
logic that I can generate: group similar states (bullish, bearish, neutral), two states that agree
make conviction, conviction is put into context (timing, the previous move, options), then wait for
a trigger. Delta can be read from 5m to 30m. The list should be exhaustive, may draw on practitioner
research, and must be careful with sources, because much of what is shared online is misleading. The
AuclairsDad four-algo sequence is an example to consider.
