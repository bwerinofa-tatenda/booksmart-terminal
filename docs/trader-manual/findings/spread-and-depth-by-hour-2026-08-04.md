# What it costs to cross the spread, by hour: 2026-08-04

The operator ruled that costs are assumed zero and that **no fill history exists** (C-057), so
slippage can never be measured backwards. What replaces it is the **quoted spread**: the price you
pay to take what is offered, which is what a market order does, and the operator sends market orders
most of the time.

This is a **floor on cost, not slippage.** It ignores what happens when your order is larger than
what is showing. That limitation turns out to be the whole story.

**Source:** `bbo_quotes`, three-day window ending 2026-08-04, spreads expressed in ticks (ES/NQ 0.25,
GC 0.10). Aggregated without sorting, which is why it runs in ten seconds against a 2.5 GB table.

---

## The measurement

| | New York afternoon (13:00–15:00 ET) | overnight (19:00–21:00 ET) | change |
|---|---|---|---|
| **ES** spread | **1.02 ticks** (97% at one tick) | **1.18 ticks** (82% at one tick) | +16% |
| **ES** size at the touch | **44–49 contracts** | **9–11 contracts** | **−78%** |
| **NQ** spread | **2.28–2.55 ticks** | **5.7–6.5 ticks** | **+150%** |
| **NQ** size at the touch | 2–3 contracts | 2 contracts | flat |
| **GC** spread | **1.46–1.48 ticks** | **1.87–1.89 ticks** | +28% |
| **GC** size at the touch | 2 contracts | 2 contracts | flat |

**ES is a one-tick market almost all the time**, day or night. Its spread barely moves. **What
collapses is depth**: the size showing at the best price falls by about four fifths after the New
York close.

**NQ is not a one-tick market at all.** It averages between two and a half and five ticks wide, and
overnight it is two and a half times wider than in the afternoon. Only 2 to 7% of NQ quotes are a
single tick wide, against 92 to 98% on ES. Anyone carrying an intuition from ES to NQ is wrong by a
factor of several.

**Gold's numbers come from the middle of a contract roll and should be treated as rough.** The
figures above are the incoming front month, which had only started trading. The outgoing contract
measured 4.5 to 10 ticks wide, which is what a contract nobody wants any more looks like: and is
itself a useful warning about trading a contract through its roll.

---

## What this does to the overnight finding

C-056 said the typical three-hour favourable move exceeds the stop overnight and falls short of it
during the day: ES 1.22R against 0.86R, GC 1.04R against 0.92R, NQ 1.15R against 0.83R. It was filed
as **not established** specifically because costs might consume it.

Cost of crossing the spread on the way in and on the way out is roughly one full spread. Against the
stop that session requires:

| | day session | overnight | extra cost of trading overnight | the advantage |
|---|---|---|---|---|
| **ES** | 0.014R | 0.033R | **0.018R** | **0.36R** |
| **NQ** | 0.005R | 0.025R | **0.020R** | **0.32R** |
| **GC** | 0.013R | 0.017R | **0.004R** | **0.12R** |

**The spread does not consume the overnight advantage. It is not close.** The extra cost is roughly
one twentieth of the edge on ES and NQ, and one thirtieth on gold.

**This does not promote C-056 to established.** It removes one of the two objections. The other
objection is below, and it is the real one.

---

## The objection that survives, and it is about size, not spread

**ES shows 44 contracts at the best price in the afternoon and 9 overnight.**

The spread is what you pay for the *first* contract. Everything beyond what is showing walks up the
book to worse prices, and **this measurement says nothing about how much worse.** So:

- **If you trade one or two contracts, the numbers above are your real cost** and the overnight
  advantage is intact.
- **If you trade ten or twenty ES, the overnight book cannot fill you at the touch** and your actual
  cost is unmeasured and larger: possibly much larger.

**The constraint on trading the quiet hours is position size, not spread.** That is a different rule
from the one chapter 9 previously implied, and a more useful one, because it tells the trader what to
change rather than telling them to stay away.

**On NQ the depth is thin at every hour**: two contracts at the touch, day or night. NQ's cost
problem is the spread itself, and it is worst exactly when C-056 says the opportunity is best.

---

## One more thing this settles

The exit-rule study found half-off-at-1R and all-out-at-1R differ by **0.006R.**

Crossing the spread on ES in regular hours costs **0.014R.** **The cost of getting in and out is more
than twice the difference between the two exit rules.** That is the clearest possible statement of
why the exit rule is not where a trader should be spending effort.

---

## Limits

**This is quoted spread, not slippage.** No fill was ever compared with an intention, and per C-057
none ever can be on existing data.

**Three days, one week, one regime.** Spreads widen in events and around economic releases and this
window may contain none.

**The gold figures span a contract roll** and both contracts are unrepresentative: one abandoned, one
just born.

**Depth is measured only at the best price.** The size behind it, which is what decides the cost of
any order bigger than a couple of contracts, is not in this data.
