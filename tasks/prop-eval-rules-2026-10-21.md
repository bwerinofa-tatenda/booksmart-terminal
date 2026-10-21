# Funded-account evaluation rules for an automated F1 or F3, 25K and 50K

Operator, 2026-10-21: *"ok lets focus on f1 and f3 for now. here's the next task, I want these algos
to be able to pass funded account evals, so research what the evals conditions are for 25/50k
accounts with the top 3 firms that offer automated trading for futures trading"*.

Researched 2026-10-21 from the firms' help centers where they could be fetched, and from
third-party pages where they couldn't (marked). Prop-firm rules change monthly; re-check the
firm's page before buying.

## Which three firms

"Top" is read as the largest firms that allow a fully automated strategy on both the evaluation
and the funded stage.

| Firm | Size signal | Automation, eval / funded | Source |
|---|---|---|---|
| Topstep | $1.4B+ paid, the largest (self-reported) | yes / yes (Express Funded); **no on Live Funded** | help center, TopstepX API Access, 2026-09-17 |
| Tradeify | $250M+ paid (self-reported) | yes / yes, with conditions | help center, Guidelines for Traders |
| MyFundedFutures | 17,000+ Trustpilot reviews at 4.9; not on the payout leaderboard | yes / yes | help center, Fair Play, 2026-08-24 |

Excluded: **Apex** (the second largest) bans automated trading on all accounts, evaluations
included, since September 2026 (prop-memo, proplens; third-party). **Lucid** is the next candidate
($150M+), but sources conflict on whether it allows bots. Take Profit Trader, Top One Futures,
E8, The5ers and Funded Futures Family ban it.

## Automation conditions

| Condition | Topstep | Tradeify | MyFundedFutures |
|---|---|---|---|
| Where the bot runs | **your personal device only**; VPS, VPN and remote servers banned, suspension or removal | your own PC; they may ask for **a live video of you enabling the code** | not stated |
| How orders get in | TopstepX (ProjectX) API, $29/month ($14.50 with code `topstep`) | platform not stated on the policy page; aggregators list Tradovate, Rithmic, NinjaTrader, TradingView (third-party) | aggregators list Tradovate, NinjaTrader, TradingView and others, no Rithmic (third-party) |
| Ownership | you own it, Topstep doesn't support it | **sole owner, provable; no one else has access** | "tailored to [your] own specific settings" |
| Exclusivity | none stated | **may not be used at another firm** | none stated |
| HFT | banned | banned | banned |
| Other | no exploiting sim fills | funded only: over 50% of trades and of profit from holds over 10 s, or no payout | no exploiting sim fills; live accounts follow CME rules |
| News | no rule found for Combine or XFA | "no rules against" news | **funded stage: flat 2 min before to 2 min after FOMC, FOMC minutes, NFP, CPI**; evaluations unrestricted |

## Account rules, 25K and 50K

Topstep sells no 25K. MyFundedFutures' "Rapid" is its broadest plan; "Rapid EOD" is the
end-of-day variant. Tradeify sells "Growth" and "Select".

### Evaluation

| | Topstep 50K | Tradeify Growth 25K / 50K | Tradeify Select 25K / 50K | MFFU Rapid 25K / 50K | MFFU Rapid EOD 50K |
|---|---|---|---|---|---|
| Profit target | $3,000 | $1,500 / $3,000 | $1,500 / $3,000 | $1,500 / $3,000 | $3,000 |
| Max loss | $2,000, EOD trailing, locks at start balance | $1,000 / $2,000, EOD trailing, breach intraday | $1,000 / $2,000, EOD trailing, locks at start + $100 | $1,000 / $2,000, EOD | $2,000, EOD |
| Daily loss limit | $1,000, optional (pause, not a fail) | $600 / $1,250 soft (pause) | none | none | none |
| Max size | 5 minis / 50 micros | 1 mini (10 micros) / 4 minis (40) | 1 / 10 and 4 / 40 | 3 / 30 and 5 / 50 | 3 / 30 |
| Consistency | best day under 55% of target | none | 40% of total profit | 50% | 30% |
| Min days | 2 in practice | 1 | not stated | 2 | 4 |
| Price | $49/month + $149 activation, or $95/month with no activation | $99 / $145 one-time (third-party) | $109 / $165 one-time | $145 / $209 (third-party, 2026-09-15) | not found |

### Funded stage

| | Topstep XFA 50K | Tradeify | MFFU Rapid 50K | MFFU Rapid EOD 50K |
|---|---|---|---|---|
| Max loss | $2,000 EOD trailing from a $0 start, locks at $0 when the balance reaches $2,000 | Select: $2,000 EOD trailing, locks at +$100 when the balance reaches +$2,100 | **$2,000 intraday trailing from the equity high**, locks at $100 | $2,000 EOD trailing, locks at $100 |
| Daily loss limit | optional $1,000 | Flex none; Daily $1,000 | none | none |
| Payout gate | Standard: 5 winning days of $150+, up to 50% of balance, cap $2,000; or 3 traded days at 40% consistency, cap $3,000; the MLL goes to $0 after each payout | Select Flex: 5 winning days of $150+, up to 50% of profit, cap $2,500; Select Daily: $2,100 buffer, $1,000 DLL; 10-second rule | $2,100 buffer first; daily, min $500 | $2,100 buffer first; daily |
| Split | 90/10 | 90/10 | 90/10 | 90/10 |
| Size | scaling plan by balance | 20 micros, 30 at +$1,500, 40 at +$2,000 | 5 / 50 (live: 3 minis) | 3 / 30 |

Topstep's trading day runs 17:00 CT to 15:10 CT. No firm's flat-by time was found on the pages read.

## What this means for F1 and F3

From `scripts/bias_backtest.py`, `extend_probe.md` and
`tasks/prop-eval-strategy-2026-10-21/facts_probe.py` (09-21 to 10-21). Corrected the same day: the
first version said F1 and F3 risk $121 a trade and stop the day at $400, which are the C3/C4 and
account-limit settings, not F1's or F3's, and gave the drawdowns as loose lower bounds.

- **Size fits the caps.** F1 and F3 trade 2 micros an entry with a 1.5 ATR stop, so the first
  entry risks a median $111 on GC and $120 on NQ (p90 $171 to $190). The day stops per product after
  3 losses or -3R. Peak open micros across both products: 4 for F1, 7 for F3.
- **25K is too tight at this size.** The drawdown on exit equity was $1,210 for F1 and $1,763 for
  F3, both above a 25K account's $1,000; F3's is 88% of a 50K's $2,000. The firms breach on
  intraday equity, which is deeper than exit equity.
- **The target is reachable.** F1 made +$4,000 and F3 +$4,640 over the month, both above a
  $3,000 target at this size. Whether the best day stays under 30 to 55% of the profit is not
  measured.
- **MFFU's funded news window is met.** The backtest exits an open position 300 s before every
  high-impact USD event and enters nothing within 300 s of one (`NEWS_GUARD`); the calendar holds
  CPI, NFP and FOMC minutes for the period, but no USD event at all in the week of 09-21, so the
  guard is only as complete as the calendar.
- **No hold crosses a flat time.** No F1 or F3 trade was open at 16:10 ET or over a weekend, and
  one in about 250 closed inside its fill minute, so Tradeify's 10-second rule doesn't bind.
- **Tradeify's exclusivity** means the same bot can't also run at Topstep or MyFundedFutures.
- **Topstep's no-VPS rule** fits a bot run from this host; the automation stops at Live Funded.
- **No order path exists.** The bridge carries market data only (a grep for order placement finds a
  login proto and a connection test). Each firm needs its own route in: Topstep through the
  ProjectX API, the others through their platforms.

## Sources

- Topstep: [TopstepX API Access](https://help.topstep.com/en/articles/11187768-topstepx-api-access),
  [Trading Combine Parameters](https://help.topstep.com/en/articles/8284197-trading-combine-parameters),
  [Maximum Loss Limit](https://help.topstep.com/en/articles/8284204-what-is-the-maximum-loss-limit),
  [Express Funded Account Parameters](https://help.topstep.com/en/articles/8284215-express-funded-account-parameters),
  [Consistency](https://help.topstep.com/en/articles/8284208-consistency-at-topstep),
  [Daily Loss Limit](https://help.topstep.com/en/articles/10490293-daily-loss-limit-in-the-trading-combine-and-express-funded-account),
  [Pricing](https://help.topstep.com/en/articles/14289835-topstep-pricing-and-payment-questions),
  [Payout Policy](https://help.topstep.com/en/articles/8284233-topstep-payout-policy),
  [Commissions and Fees](https://help.topstep.com/en/articles/8284213-topstepx-commissions-and-fees)
- Tradeify: [Guidelines for Traders](https://intercom.help/tradeify/en/articles/10468318-guidelines-for-traders),
  [Growth Evaluation](https://intercom.help/tradeify/en/articles/10495915-growth-evaluation-accounts),
  [Select Evaluation](https://help.tradeify.co/en/articles/12853921-select-evaluation-accounts),
  [Pricing Reference](https://help.tradeify.co/en/articles/14369021-tradeify-pricing-reference),
  [Select payouts](https://intercom.help/tradeify/en/articles/12853966) (help.tradeify.co refuses
  automated fetches; the intercom.help mirror serves the same articles)
- MyFundedFutures: [Fair Play](https://help.myfundedfutures.com/en/articles/8444599-fair-play-and-prohibited-trading-practices),
  [News Trading Policy](https://help.myfundedfutures.com/en/articles/8230009-news-trading-policy),
  [Rapid 50K](https://help.myfundedfutures.com/en/articles/13134709-rapid-plan-50k-a-comprehensive-look),
  [Rapid 25K](https://help.myfundedfutures.com/en/articles/14116402-rapid-plan-25k-a-comprehensive-look),
  [Rapid EOD 50K](https://help.myfundedfutures.com/en/articles/16158363-rapid-eod-50k-a-comprehensive-look)
- Third-party: [prop-memo](https://prop-memo.com/en/articles/futures-prop-firms-ea-allowed-2026),
  [proplens](https://proplens.trading/prop-firms-that-allow-bots/),
  [payouts leaderboard](https://propfirmsfinder.com/payouts-leaderboard/),
  [proptradingvibes, MFFU account types](https://proptradingvibes.com/blog/myfundedfutures-account-types),
  [propfirmmap, MFFU vs Tradeify](https://propfirmmap.com/public/vs/myfundedfutures-vs-tradeify)
