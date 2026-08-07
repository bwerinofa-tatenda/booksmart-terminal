# Chapter 9. Operational risk

Chapter 06 reached a conclusion that this chapter has to answer.

**At 0.20 percent per trade the account does not die of attrition.** It takes thirty-one consecutive
losses to reach the floor, and that is the flat-rate figure. **Under chapter 07's actual rule the floor stays
untouched at any number of losses**, because each loss takes a fraction of what remains.

**So the account dies from one instant, one broken rule, or one operational failure.** Chapter 08
took the broken rule. This chapter takes the other two.

---

## 9.1 Why operational risk is the largest remaining risk here

A trading loss at the correct size is small and slow. An operational loss is neither.

Every failure in this chapter shares one property. **It moves equity without you trading**, and
chapter 01 established that equity is what the firm reads.

That is the whole reason the chapter exists. On a personal account these events cost money. On this
account they can cost the account.

---

## 9.2 The daily reset, and the hole around it

**Your daily limit resets at 00:00 platform time, which is UTC plus three.** In summer that is
**17:00 New York time**, which is also the CME maintenance break. In winter the same fixed offset
lands at **16:00 New York time**, an hour before the break.

**Check which your platform does, because some shift the offset seasonally to hold 17:00.** Write
the answer in your log and re-check it at each clock change. An hour of error here puts you in a
trade you believed was clear of the reset.

Three things happen at that moment and each one matters.

**The daily limit re-bases.** The firm computes a new day's allowance. Whatever you lost yesterday
stops constraining you. Whatever you lost today stands permanently against the static floor.

**The firm measures a position held across the reset against two days.** Its drawdown counted
against yesterday's limit until the reset. It counts against today's limit after it. One trade, two
daily budgets, and you only planned for one.

**You must check which number your firm uses as the day's opening base.** Sources give three
different answers. The day's opening balance, the higher of opening balance and opening equity, or
peak equity through the session.

The third one is much worse than the other two. **If the daily limit tracks peak equity, giving back
profit inside a day can breach the account.** You need no other losing trade.

**This manual does not know the answer for your account and will not guess.** Ask the firm in
writing and write the answer in your log. Chapter 11 puts it in the pre-launch check.

**The rule that follows:** desk rule 5. **No position may be open at the reset.** Not a rule about
when you enter. A rule about whether the trade you are about to take could still be alive then. The
trader manual's horizon runs to several hours, so a thirty-minute window before the reset does not
cover it.

---

## 9.3 Overnight, which nobody measured

Every measured figure in this manual is regular hours. Every one.

Two facts point the same way and neither is a measurement of overnight gold.

- The trader manual measured a much thinner book overnight on **ES**. It measured nothing on gold.
  **Thinner books fill worse**, so overnight overshoot past a stop is very likely worse than the
  regular-hours figures in chapter 06. **Nobody measured that, and the extension to gold is an
  inference.**
- Gold's overnight noise band barely shrinks, while ES and NQ roughly halve. So a stop sized on the
  regular-hours floor is about right for gold overnight and too wide for the index products. That is
  a measurement, and it is in chapter 03.

**Financing is the third overnight cost and it is different in kind.** It debits equity with no
price movement at all. A position held for several nights loses money while nothing happens. Check
whether your account is swap-free. If it is not, read the rate and treat it as a daily charge
against R.

**The rule that follows:** a trade held overnight is a trade whose risk you have not measured. This
manual cannot tell you not to take one. It can tell you that the numbers in chapters 03, 04 and 06
stop applying at the close.

---

## 9.4 Gaps

A stop does not work across a gap. It becomes a market order at the open.

Chapter 06's worst measured gold loss reached **4.05 stops**, inside regular hours. That is the
measured upper end of what one trade can take from you when price runs. **At 0.20 percent per trade,
4.05 stops is 0.81 percent of the account.** Survivable. At 2.50 percent it is 10.1 percent, which
is more than the whole floor.

**This is the same argument as chapter 04 and it is worth seeing twice.** Small size is what makes
an operational event survivable rather than terminal.

Two gap sources are predictable and one is not.

- **The weekend.** Known in advance. A Friday position that runs to Monday accepts a gap you cannot
  stop out of.
- **Scheduled news.** Known in advance. The trader manual covers the calendar.
- **Everything else.** Not known in advance, and the reason the size rule has to hold on ordinary
  days too.

---

## 9.5 What you control, and what you only pretend to control

| you control this | you do not control this |
|---|---|
| A resting stop order sitting at the broker | Whether your internet works |
| Position size | Whether the platform is up |
| Whether anything is open at the reset | Whether the fill is at your price |
| Whether anything is open over the weekend | Gaps |

**The single most important line in that table is the first one.**

A stop that exists only in your head is not a stop. It requires you to be awake, connected, and
calm. **A resting order at the broker survives your connection dropping.** On an equity-triggered
account that difference is not a convenience. It is the difference between a 1R loss and an unbounded
one.

---

## 9.6 Cost, which is the gap this manual cannot close

Chapter 02 stated it and chapter 04 restated it. Here is the operational form.

**Three costs move your equity and none of them are in any figure in this manual.**

- **Spread**, paid twice per trade.
- **Commission**, if your account charges it.
- **Financing**, charged per night.

Every table in chapters 04, 05 and 06 is **gross**. The trader manual rules cost at zero for
calculation, which was correct for its purpose. It is not correct for a barrier check, because cost
debits the exact number that breaches you.

**What to do.** Do not model it. Read your own contract specification, find the three numbers, and
treat every simulated figure in chapter 04 as slightly optimistic. **The direction is certain and
the size is not.** Nobody can measure your fills from historical data, and nobody ever will be able
to looking backwards.

---

## 9.7 The operational checklist

Before the session.

1. **Is a resting stop order possible on this instrument at this broker?** If not, size as though it
   is not, which means smaller.
2. **What time is the reset today?** Daylight saving moves it against New York twice a year.
3. **What is on the calendar?** Chapter 10 has the field.

Before each trade.

4. **Will this position still be open at the reset?** If yes, do not open it.
5. **Will this position still be open at the weekend?** If yes, you accept a gap.

After the session.

6. **Did anything move equity that was not a trade?** Financing, a fee, a correction. Write it down.
   It is the only way you will ever notice a slow drain.

---

## What is established and what is not

**External, corroborated, and still to verify against your own dashboard:** the reset time and the
daily-limit mechanics in 9.2. Two published summaries of the Pro plan say the base is the higher of
your opening balance and your opening equity, fixed at 00:00 platform time. **The firm's own pages
refused every automated read.** Chapter 11 section 11.8 carries the check.

**Measured, borrowed:** the 4.05-stop worst case in 9.4, and the overnight band comparison in 9.3.
Both are regular-hours gold and index measurements from chapters 03 and 06.

**Arithmetic:** the two figures in 9.4. 4.05 stops at 0.20 percent is 0.81 percent, and at 2.50
percent it is 10.1.

**An inference, not a measurement:** that overnight gold overshoot is worse. The thin-book
measurement is on ES. Section 9.3 says so in the sentence that makes the claim.

**Reasoned, carrying no numbers:** everything in 9.5 and 9.7.

**Not measured, and it matters most here:** your costs. This is the largest declared gap in either
manual, and it sits on the equity line that the firm reads.
