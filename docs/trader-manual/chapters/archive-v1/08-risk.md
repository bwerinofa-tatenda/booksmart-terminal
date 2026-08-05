> # ⚠ SUPERSEDED FIRST DRAFT — DO NOT TRADE FROM THIS FILE
>
> This is the **first draft** of the trader manual, kept only as a record of what was believed
> before it was measured. **Parts of it are wrong in ways that could cost money** — the timing
> advice, the killzone windows and the dead-time verdict were all overturned by later measurement.
>
> **The current manual is `docs/trader-manual/chapters/`.** What changed and why is in
> `chapters/archive-v1/README.md`.

---

# Part 8 — Risk

This chapter exists because of a measurement, not a principle.

In June, on GC, **115 of 115 invalidated signals were closed by ordinary market oscillation
rather than by the thesis failing** — median time to stop, 12.7 minutes. The cause was not bad
signals. The average stop distance was **4.29 points against a median 5-minute range of 4.70
points** — note that this compares a *mean* to a *median*, so the two are not strictly like for
like; the gap is wide enough that the conclusion survives, but do not quote the 0.41-point
difference as though it were precise. The stops were placed *inside the noise band*. They were not
stops; they were a tax (C-023).

Everything below follows from that.

---

## 8.1 The stop must sit outside the noise

> **Measure the recent range on your entry timeframe. Place the stop beyond it. If that distance
> makes the risk-to-reward unacceptable, skip the trade — never shrink the stop to make the
> geometry work.**

This is the manual's one non-negotiable rule, and it is the one most likely to feel wrong in the
moment, because shrinking the stop is what makes a marginal trade *look* acceptable. What it
actually does is convert a trade with poor reward into a trade with poor reward and a near-certain
exit. You do not improve a bad setup by making it easier to lose.

Two consequences worth stating plainly:

**A stop inside the noise band measures the noise, not your thesis.** If you are stopped out in
under fifteen minutes on a trade whose thesis timeframe is 30 minutes to several hours, the market
has not disagreed with you yet — it has not had time to. You paid to find out nothing.

**This also corrupts your record.** Any win rate you compute under too-tight stops is measuring
your stop placement, not your edge. The June figure of 115 out of 115 looks like a catastrophic
signal problem; it was a geometry problem wearing a signal problem's clothes. Be careful about
concluding a setup "doesn't work" if you never gave it room to.

### How much room

We do not have an optimal number, and this manual will not invent one.

The value-area study ran a placement grid to find one and **it failed**: one cell survived out of
180, against **2.81 expected to survive by chance alone.** The "winner" was noise. The direction
of that edge is measured; its geometry is not.

So the rule is a rule about the market rather than a number:

- Take the recent range on your entry timeframe — the last several bars, or the session's
  developing range if you are entering on a level.
- The stop goes **beyond** it, on the far side of the structure that would invalidate you.

> ⚠ **"The last several bars" is not executable as written, and you must pin it yourself.** On a
> 5-minute entry timeframe, "several" can legitimately mean 3 bars or 20 — a **3× to 5×**
> difference in the resulting stop, which is larger than the entire effect this chapter exists to
> correct. Two traders following this rule honestly will place very different stops, and one of
> them will be back inside the noise band.
>
> **Choose a number before the session, write it down, and keep it fixed across trades** — the
> point of a pre-committed lookback is that it cannot be quietly shrunk when a setup is marginal,
> which is the exact failure this section exists to prevent. This manual does not tell you which
> number: the one study that tried to find it failed (above — 1 survivor of 180 against 2.81
> expected by chance), and inventing one here would be exactly the promote-the-next-best-number
> error that study warns against.

- In the cash open, remember that the noise band is roughly **three times** its usual width
  (C-032: the 09:30 minute runs 3.01× normal range on ES, 3.59× on NQ). A stop sized for a
  typical bar is not a stop in that window.
- Overnight in ES and NQ, range stays near normal while volume falls to about a fifth (C-035).
  The noise band does *not* narrow just because the market got quiet — it is the same size with
  less liquidity behind it.
- **Add the spread and expected slippage to the stop distance**, on both legs: you enter worse
  than the price you clicked, and a stop that fills on a fast move fills worse still. A stop
  computed to sit exactly on the noise band's edge on the chart sits *inside* it in the account.

---

## 8.2 Invalidation is not the stop

The stop is where the position exits. **Invalidation is where the reason for the trade stops
being true** — and it is often earlier, and often at a price that was never reached.

Every scenario card in Part 6 carries both, separately, on purpose. A fade of a value-area
excursion is invalidated the moment price starts *building* value at the new level, because that
was migration rather than an excursion. You may see that before your stop is touched. When you
do, leave. You are not "still in the trade with room" — you are in a different trade, one you did
not choose.

Conflating the two is what produces "I was right but got stopped out." Sometimes that complaint
is true and the fix is §8.1. Often it means the thesis died early, the trader kept the position
because the stop had not printed, and the stop then did the deciding.

---

## 8.3 Do not size on the confidence tier

**MEDIUM and LOW confidence are statistically indistinguishable on invalidation rate** (C-024).
There is no measured difference between them, so there is no basis for putting more size on a
MEDIUM than on a LOW.

Carry one caveat: this was measured under the too-tight stops of C-023, so it may be an artefact
of that geometry rather than a fact about the tiers. Either way it is not evidence *for* tier-based
sizing, and in the absence of evidence the safe default is to treat MEDIUM and LOW as the same
thing.

**HIGH was part of that comparison, and the first draft was wrong to say it was not.** The measured
invalidation rates were **HIGH 31.6%, MEDIUM 77.9%, LOW 80.4%** — HIGH sits about **46 percentage
points** below the other two, which is the opposite of an untested case: it is the one place in the
tier structure where a large difference *was* observed.

Three reasons that is still not a licence to size up on HIGH:

1. It carries the **same C-023 caveat** as the MEDIUM/LOW comparison, and more forcefully. Every
   one of these rates was measured under stops sitting inside the noise band. A tier that fires on
   calmer setups would show a lower invalidation rate for purely geometric reasons, with no
   information content at all.
2. **Invalidation rate is not profitability.** Not being stopped out is not the same as making
   money, and no outcome measure was attached to any tier.
3. The tier assignment itself passed through the parts of the system this manual has just spent
   nine chapters telling you not to trust as ground truth.

So: **the honest statement is that HIGH looks different and has not been shown to be better.**
Treat MEDIUM and LOW as one thing, and treat HIGH as a hypothesis you may reasonably prefer to be
in — not as a multiplier.

---

## 8.4 Minimum viable geometry

> **Correction, 2026-08-04. The emission gate does not apply a risk-to-reward threshold.** The
> first draft said "R ≥ 1 passes", and that sentence described a filter that does not exist.
>
> R is a **score component**, not a gate. It enters as penalty **P2** in a signed sum: when
> `r >= rr_ok_threshold` the code sets `p2 = 0.0` — that is *the absence of a penalty*, not a pass.
> A signal with poor R simply scores lower and can still clear the score floor on the strength of
> other components. **The hard gates are H1–H4 and B1 only, and none of them is about geometry.**
>
> The consequence for you: **sub-1R signals emit normally and will reach your screen.** Nothing
> upstream has checked the geometry of what you are looking at. (The score floor itself was also
> moved from 2.0 to **2.5**, which changes how many signals arrive but not what they are checked
> for.)

So the geometry test is **yours to run, every time**, and it is the one check in this manual that
nothing else performs:

1. Where does the stop have to be, given the noise? (§8.1 — this is fixed by the market)
2. Where is the first target? (structure — the opposite edge, the prior level, or the POC **in a
   balanced session only**)
3. Is (2) at least as far as (1), **after spread and slippage**?
4. If not — **skip.** Do not solve it by moving (1).

Most bad trades are eliminated at step 4, and the discipline is entirely in refusing to relitigate
step 1.

Two limits on what a pass at step 3 means. **No target in this manual has ever been measured**
(C-052) — step 2 is structural reasoning in every case, so the ratio you compute is only as good as
a judgement call about where price should go. And a signal that arrives carrying its own R of
exactly **1.000** has not passed this test; it has had a stop and a target derived from the same
formula, which makes the ratio a property of the arithmetic rather than of the trade (§8.6).

**Read a pass as "the geometry is not obviously against me." Never as a reason to take the trade.**

---

## 8.5 Position size and the daily limit

These are not measured — they are conventional, and they are marked as such (`ASSERTED`). They
are here because a manual for going live that omits them would be negligent, not because we have
evidence for particular numbers.

- **Risk a fixed fraction of the account per trade**, computed from the stop distance rather than
  from a fixed contract count. Because §8.1 fixes the stop by the market, size becomes the only
  free variable: wider stop, fewer contracts. A fixed lot size with a variable stop means your
  actual risk swings with volatility, which is the opposite of what you want — you would be
  largest exactly when the market is wildest.
- **Set a daily loss limit before the session and stop when it is hit.** The specific number is
  yours. The purpose is not to cap the arithmetic loss but to remove the decision from the person
  least able to make it well, which is you after three losers.
- **Cap concurrent risk across correlated products.** ES and NQ are not two independent trades —
  long ES and long NQ is one position in US equity beta with two tickets. Gold is genuinely
  separate.
- **Write the daily loss limit down before the session starts**, as a number, in the pre-session
  checklist (Part 7 §A). A limit chosen after the losses is not a limit, and it is the only
  stand-aside rule in this manual that does not depend on reading the market correctly.

The collinearity point above has a direct parallel in the confirmation framework: **SVI and
cumulative delta** are one signed-volume series and count as **one** confirmation, not two
(C-025 as corrected by C-048 — the order-flow leg is *not* the third member, so flow is a duo, and
there are **five** dimensions in total, not six). The same error in position sizing costs more than
it does in analysis.

---

## 8.6 A stop may arrive that you did not choose

The first draft told you to assume no stop arrives with the signal. **The hazard runs the other
way**, and it is worse in this direction.

A signal can reach you **carrying a stop, a target and a risk-to-reward figure** that were computed
mechanically — derived from a single short recent window, by a formula, with no reference to the
structure you are trading against. And the critical part:

> **It carries no marker saying it is a placeholder.** The targets elsewhere in this manual are at
> least labelled `ASSERTED`. This is not labelled at all. On the wire it looks exactly like a
> considered stop. **The trader cannot tell the two apart.**

Three things to hold, and note that none of them is a number:

1. **The shape of the derivation.** The geometry comes from a short recent volatility window and a
   fixed multiple of it. Whatever level, structure or invalidation you identified plays no part.
   If your stop and the wire's stop agree, that is a coincidence about volatility, not agreement
   about the trade.
2. **The multiple has no basis.** The operator states directly that the multiple currently in the
   code was **eyeballed** — chosen by eye, with no measurement behind it. That is operator-sourced
   fact, not an inference from the code.
3. **R = 1.000 exactly is the tell.** When stop and target come out of the same formula, their
   ratio is fixed by the arithmetic. A risk-to-reward of precisely 1.000 is not a trade that
   happens to have balanced geometry; it is a trade whose geometry was never assessed. Treat that
   number as a *warning label*, not as a passing grade.

**Deliberately, this section names no multiple, no target multiple and no window length.** Those
constants are being replaced. If you learn today's numbers you will be checking for the wrong ones
next month, and a stop that no longer matches the figure you memorised reads as "someone fixed it"
when it may just as easily be a different arbitrary number. **Recognise the shape, not the
constants.**

There is also an open question the manual cannot close: whether this geometry is reachable at all
under the current `mech` configuration is **UNKNOWN** (C-050). It may be inert and no stop may
arrive. **The rule below is safe under both branches**, which is why it is stated as an absolute:

> **Place your own stop, from the noise band, before you enter, every time.** If one arrives with
> the signal, it does not replace yours and it does not confirm yours. Read it, then ignore it.

---

## 8.7 Operational risk — the market is not your only counterparty

None of these is about being wrong. Each one can cost you a trade you read correctly.

**The feed can be down while the chart looks fine.** Measured tick-feed uptime on ES/NQ during
soak was **68–74%**, with 299 reconnects and multi-hour outages, and minute-bar backfill fills the
history in afterwards so the gap is invisible in hindsight. A flat delta, an untouched level and a
quiet tape are indistinguishable from a dead connection. **Check the connection before you
interpret quiet**, and never place or manage a trade on a chart you have not confirmed is live.

**The market halts daily, 17:00–18:00 ET.** You cannot exit, cannot manage and cannot be filled
during it, and the reopen can gap straight past a resting stop. Do not open a position whose
expected duration runs into it. If you are holding through, you are holding an unhedgeable gap.

**Slippage is not in any R in this chapter.** Every ratio here is computed on chart prices. Add
spread and expected slippage to the stop and subtract it from the target before you accept a
geometry test — and expect the gap to be widest exactly where the cards send you: the open at 3×
volatility, a macro release, a level breaking.

**Contracts roll.** Volume migrates to the next month while your levels, your profile and possibly
your feed stay pointed at the old one. This is not hypothetical here: GC ran **four days dark** on
a stale front-month pin and was repointed on 2026-08-03. Near a roll, confirm which contract you
are looking at before you trust a level built on it.

---

## 8.8 The whole chapter in seven lines

1. Measure the noise band on your entry timeframe — with a lookback you fixed *before* the session.
   The stop goes outside it, plus slippage.
2. If that kills the risk-to-reward, skip the trade. Never shrink the stop.
3. Invalidation is separate from the stop, and usually comes first. Act on it.
4. Size from the stop distance, not from a fixed lot.
5. Do not put extra size on MEDIUM over LOW; there is no measured difference. HIGH looks different
   and has not been shown to be better.
6. Run the geometry test yourself. **The emission gate does not** — sub-1R signals emit.
7. A stop may arrive that you did not choose, unmarked, with R = 1.000 by construction. Place your
   own regardless.
