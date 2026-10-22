# A Master Pattern 15m-expansion bias, three months on CFD proxies

Operator, 2026-10-22: *"I want to borrow a concept from another project: masterpattern. for the bias
I want you to use 15 minute expansio, the rest of the rules stay the same(so now you're not using
30m bias). test this for 3 months for a start. in that project, take xau as a proxy for gc and us100
as a proxy for nq"*

## STATUS

- **STATUS:** done. No edge over 66 sessions: Part A +0.040 ATR (t 0.65), F1 -17.6R, F2 -27.1R,
  F3 -9.9R. The Part A 30m-slot test passes (p 0.003); that is a candidate for a new holdout, not
  a result. Numbers in `results.md`; market fact in `docs/market-dynamics-ledger.md` 8.82.
- **LAST UPDATED:** 2026-10-22
- **DONE:** plan, script and results committed together (this commit).
- **NEXT:** none. A re-run is `python tasks/mp-expansion-bias-2026-10-22/mp_bias.py --out tasks/mp-expansion-bias-2026-10-22/results.md`
  from the repo root with `$env:PYTHONPATH="scripts;src;tasks/bias-backtest-optimise-2026-10-21;tasks/candle-bias-2026-10-22"`.
- **DECIDED:**
  - "The rest of the rules" means the candle test's steps 2 to 4 (`tasks/candle-bias-2026-10-22.md`)
    and its F1 to F3 framing, unchanged. Step 1, the 30m candle's lean, is replaced by the direction
    of the latest Master Pattern expansion on M15.
  - The bias is the direction of the expansion line in force: the latest expansion emitted at or
    before the mark, box break or swing break, withdrawn ones included, because a later withdrawal
    is not known at the mark.
  - Marks are every 15m close (the bias timeframe), `generated_at = mark + 120 s`; the 15m veto and
    the room check read the 15m candle that just closed.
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
