# Planner brief: optimisation cases C1 to C5 and a forward replay (2026-10-21)

```
STATUS: dispatched to opus-planner (high)
LAST UPDATED: 2026-10-21, brief written
DONE: brief written (this commit)
NEXT: opus-planner writes tasks/bias-backtest-cases3-plan-2026-10-21.md; check with
      ls tasks/bias-backtest-cases3-plan-2026-10-21.md
DECIDED: see "Decided before the plan" below
OPEN: none
```

## The request

The operator, 2026-10-21, after `tasks/bias-backtest-optimise-2026-10-21.md` and the doc
"Bias backtest: optimisation review": *"proceed with all steps"*. That is a go in words for:

1. a plan for five pre-named backtest cases on GC and NQ;
2. building them in `scripts/bias_backtest.py` and running them;
3. replaying the 30m bias for the sessions dated 2026-10-20 and later, GC and NQ only, so every case can be read
   on sessions none of them was chosen on.

Read `tasks/bias-backtest-optimise-2026-10-21.md` first: every measurement this brief leans on is
there, with the probe scripts beside it.

## Decided before the plan

- **Products: GC and NQ.** ES is dropped (operator, 2026-10-21, `tasks/operator-rulings.md`).
- **The daily limit stays 3 losses / -3R per product per CME session** in every case. No dynamic
  limit is built (no shape was given; keeping it was my recommendation).
- **Breakeven before TP1, a time stop, and a looser or per-phase limit are out.** They were
  measured negative in sections 2 and 3 of the optimise file.
- **The five cases**, each defined before any run:

| Case | Change from the base |
| --- | --- |
| C1 | None: the base case on GC and NQ |
| C2 | Add-ons allowed only after the first entry's TP1 has filled; an add never loosens an older entry's stop (the engine's `never_loosen`) |
| C3 | Structure stop: beyond the two 5m signal candles' extreme plus 1 tick, floor 8 ticks, cap 1.5 ATR; with constant dollar risk per position |
| C4 | C2 and C3 together |
| C5 | No-bias control: the same two-close trigger, taken on the side of the two candles' colour whatever the bias says, over the same marks; management and limit as in the base |

- **Reading:** each case pooled, by half (discovery to `REPLAY_DISCOVERY_LAST` 2026-10-02, holdout
  after), by time of day per the 2026-09-24 ruling (`AGENTS.md`, "Edge measurements carry a timing
  component"), and on the forward sessions (2026-10-20 and later) as a third, separate block. A case
  that beats C1 on the 21 sessions is a candidate; only the forward block can confirm it.
- **Portfolio metrics as on the dashboard** ($10,000 start): return, max drawdown, total R, trades,
  win rate, profit factor; plus R by half and the forward block. The results also go to the
  dashboard https://claude.ai/artifact/VJ8NfGvtqXwaK6bzusSho2; I do that, not the implementer.

## What the plan must lock

1. **C3's sizing rule:** the dollar risk target, how micros are rounded, the minimum size (TP1 and
   TP2 each close one micro today, so a position needs 2), and what happens when even the minimum
   risks more than the target (skip, or take it at the minimum). Make the target comparable with
   today's median 1R ($111 GC, $118 NQ at 2 micros) so returns compare. TP1 and TP2 stay in ATR,
   so in R they move when the stop moves: say so.
2. **C2's add sizing and what "after TP1" means in bars** (the add's fill after the TP1 fill's
   minute). Check DE-82 in `docs/work-inventory.md` for the add-sizing rules not run before.
3. **C5's definition in code terms:** which runs count (directional and NONE alike, or the marks
   only), the side, and what replaces the flip exit when there is no bias.
4. **How the engine reads the forward replay:** a second JSONL beside the first, or one file. The
   engine's reader is `read_runs` in `scripts/bias_backtest.py`.
5. **The replay script change:** `scripts/bias_replay.py` hard-codes `NEWEST = date(2026, 10, 19)`,
   `OLDEST = date(2026, 7, 20)`, `PRODUCTS = ("GC", "ES", "NQ")` and `DEFAULT_OUTPUT`. Make the
   date range and products arguments, keep today's defaults, write the forward run to its own file,
   and keep the peak-hour stop (`is_peak`) and the budget check. The launch line and the copy into
   `/tmp/replay` are in `tasks/bias-replay-impl-report-2026-10-19.md`; the launch is mine.
6. **The forward replay's budget cap** (the first night cost 7.86 USD for 2,819 rows on three
   products; state the per-session cost from that as a measured premise).
7. **Whether sessions before 2026-09-21 are usable as a further holdout.** The first replay started at
   10-19, walked backwards, and stopped at 09-21; `OLDEST` is 07-20. Measure, don't assume, whether the
   fact sheet's inputs exist for those sessions (tape coverage: `scripts/tape_coverage.py`). If
   they are usable, the plan carries it as a separate step gated on the operator's yes, because it
   spends more budget than the go covered.
8. **The frozen CONTRACT** in `tasks/bias-backtest-2026-10-19.md` was amended for D650 and D651
   (see its `**AMENDED:**` lines and `tasks/bias-backtest-cases2-plan-2026-10-20.md`, the model for
   a delta plan). Say whether this work amends it again, allocates a new `Dnnn`, or stands alone.

## Premises already measured (cite, do not re-derive)

| Claim | Label | Evidence | Date |
| --- | --- | --- | --- |
| Base GC + NQ: 243 trades, +32.8%, max DD 7.7%, +29.9R; first half +30.6R, second -0.7R | measured | `tasks/bias-backtest-optimise-2026-10-21/optimise_probe.md` section 0 | 2026-10-21 |
| Add legs after TP1: 29, +12.2R (+10.1 / +2.0); before TP1: 54, -5.6R | measured | same file, section 6 | 2026-10-21 |
| The two-candle structure stop is a median 0.88 of today's stop; 12 of 105 TP1 winners breach it first | measured | same file, section 2 | 2026-10-21 |
| Constant $121 risk a trade, fractional size: +36.2%, max DD 7.7% | measured | same file, section 7 | 2026-10-21 |
| The bias's own 60-min forward move was negative in both halves on both products | measured | `tasks/bias-backtest-optimise-2026-10-21/plateau_side_probe.md` | 2026-10-21 |
| `simulate` takes `adds`, `never_loosen`, `daily_limit`, `exit_on_flip`, `exit_on_none`, `blackouts` | mechanism | `scripts/bias_backtest.py`, `def simulate` | 2026-10-21 |

## Shape of the plan

The house shape (`.claude/agents/opus-planner.md`): STATUS, CONTRACT (not frozen by the planner),
Premises, Decisions, Steps with red tests and verification commands, Risks. No implementation code
in the plan (operator ruling 2026-10-05); the implementer is `sonnet-implementer-high`. Tests under
`tests/scripts/`; the engine's existing mutation pins stay green. Expected three phases (the
engine cases, the replay arguments, the report). If it needs four or more, stop with OPEN "needs
the xhigh tier".

**Anti-goals:** no change under `src/`, `config/` or `skills/`; no prompt change; no database
write; no dynamic loss limit; no re-tuning of the stop, the targets, or the limit numbers.
