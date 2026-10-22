# A Master Pattern 15m-expansion bias, three months on CFD proxies

Operator, 2026-10-22: *"I want to borrow a concept from another project: masterpattern. for the bias
I want you to use 15 minute expansio, the rest of the rules stay the same(so now you're not using
30m bias). test this for 3 months for a start. in that project, take xau as a proxy for gc and us100
as a proxy for nq"*

## STATUS

- **STATUS:** rev 2 done. No edge over 66 sessions. Line live: Part A +0.058 ATR (t 1.24), F1
  +25.6R (t 1.01), F2 -26.0R, F3 +41.5R (t 1.25); the latest-expansion reading is within a few R of
  it, because the line is live at 97% of marks. The Part A 30m-slot test passes (p 0.0002), a
  candidate for a new holdout only. Numbers in `results.md`; ledger 8.83 (8.82 is rev 1).
- **LAST UPDATED:** 2026-10-22
- **DONE:** rev 1 `07ce6a11` (with the candle filters, superseded); rev 2 plan, script and results
  (this commit).
- **NEXT:** none. A re-run is `python tasks/mp-expansion-bias-2026-10-22/mp_bias.py --out tasks/mp-expansion-bias-2026-10-22/results.md`
  from the repo root with `$env:PYTHONPATH="scripts;src;tasks/bias-backtest-optimise-2026-10-21;tasks/candle-bias-2026-10-22"`.
- **DECIDED:**
  - **Rev 2 (operator correction, 2026-10-22):** *"by expansion i meant epansion wih a liquidity line
    above reads as bearish bias. no when i said the rest i meant entry rules, sl, tp. can you run the
    test again"*. Rev 1 (commit 07ce6a11) wrongly kept the candle rule's 4h, 15m and room filters;
    rev 2 drops them. "The rest" is the entry, stop and targets of F1 to F3, run as defined (Asia C1,
    London K1, US off).
  - The bias is the latest expansion's liquidity side: line above SHORT, below LONG (`replicate.py`
    puts an up break's line below and a down break's above, so this is the break direction). Two
    readings of "with a liquidity line" are reported side by side: **line live**, the side only
    while the line is drawn and untouched (`replicate.py`'s own touch rule, the expansion bar
    included), NONE otherwise; and **latest expansion**, the side until the next expansion.
  - Withdrawn expansions count, because a later withdrawal is not known at the mark.
  - Marks are every 15m close, `generated_at = mark + 120 s`.
  - The proxies are traded with the futures' specs (GC micro and NQ micro point values, $0.50 a
    side): the question is the bias, not the CFD's costs.
  - Three months: sessions 2026-07-21 to 2026-10-20, the last complete session in the proxy files.
- **OPEN:** the longer test (the proxy files go back to 2018-10-22), if the operator wants it. The
  timing candidate (Part A by 30m slot, p 0.003) needs its own held-out window before it means anything.

## CONTRACT

Not frozen.

1. A script that runs Master Pattern (`MasterPattern/research/replicate.py`, imported unchanged) on
   XAUUSD and US100 M15, builds the bias at every 15m close, and runs Part A and F1 to F3 through
   `scripts/bias_backtest.py` on the proxies' M1 bars.
2. The same timing views as the candle test: buckets, weekday, the slot permutation test, R by week.

Done when `results.md` holds both and every number in the reply comes from it.

Anti-goals: no tuning after a number is seen; no change to the MasterPattern project; no product code.

## Premises

| # | Claim | Label | Evidence | Date |
|---|---|---|---|---|
| P1 | The proxy files hold M1 and M15 bars for XAUUSD and US100 to 2026-10-21 19:2x server time | measured | `tail -1` of `MasterPattern/market data/{XAUUSD,US100}/*_M1.csv`, `*_M15.csv` | 2026-10-22 |
| P2 | Proxy times are broker server time | mechanism | `MasterPattern/research/download_market_data.py:17` "Times are the broker's server time" | 2026-10-22 |
| P3 | Server time is UTC+3 over the window; the proxies track the futures at r 0.997 to 0.999 on 15m returns | measured | 15m return correlation at offsets 0 to 4 h against GCQ6 (07-22), GCZ6, NQU6 (08-12), NQZ6 (10-06): +3 h wins every time, next best 0.10 | 2026-10-22 |
| P4 | An expansion on bar i is known at the close of bar i | mechanism | `MasterPattern/research/mp_common.py:8`; `replicate.py:171` emits during bar i | 2026-10-22 |
| P5 | The engine uses only a run's side and times | mechanism | `scripts/bias_backtest.py` `Run`, `bias_periods` | 2026-10-22 |
| P6 | The USD high-impact calendar covers July on | measured | `news_items` by month, `tasks/candle-bias-2026-10-22.md` P4 | 2026-10-22 |
