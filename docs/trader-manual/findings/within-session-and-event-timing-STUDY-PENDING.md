# Operator challenge to the timing study: within-session structure and event anchors

**Raised:** operator, 2026-08-04, mid-session.
**Status:** partially answered from existing data; the measurement is **PENDING** (Docker engine
wedged, DB unreachable: see §5).

---

## 1. The challenge, in the operator's terms

Three distinct points, which need separating because they do not all land the same way.

1. **Within-session vs across-session normalisation.** Every session. Sydney, Asia, London,
   New York: has its own volume profile: pockets inside that session where the asset is most
   active and where moves start and end. Measuring every window against the *all-day* average
   answers a different question from measuring it against *its own session's* average.

2. **Moves are arranged around times within a session**, so the within-session peak is
   structurally meaningful even when the session is quiet in absolute terms.

3. **Not all high-volume times are session-anchored.** COMEX open for gold; options settlement;
   index rebalancing. These are *scheduled events* on the clock, and a session model will not
   locate them.

---

## 2. What lands, and what it corrects

### Point 3 lands hardest, and it improves the model

The existing study already contains the evidence for it, and I did not read it that way.

Every one of the largest concentrations measured is an **event**, not a session:

| Window | Measured | What it actually is |
|---|---|---|
| ES/NQ 09:30 ET | 6.55× / 7.16× vol | cash equity open |
| ES 16:00 ET | 5.90× vol, only 1.55× range | **closing auction. MOC / index rebalancing** |
| GC 08:30 ET | 1.94× vs ES 0.64× | US macro release |
| GC 13:30 ET | 1.69× | COMEX floor close / settlement |

The 16:00 ES anomaly (the day's highest volume at half the movement per unit volume) is
*explained* by the operator's point. It is rebalancing and market-on-close crossing, which is
exactly the kind of event where enormous size transfers at a price deliberately held still. I
described that anomaly correctly and named the cause loosely; "session" was never the right frame
for it.

**Consequence: the correct model is scheduled events, with sessions as background.** Sessions
describe *who is awake*. Events describe *why size is crossing right now*. The manual should be
organised on the second.

### Point 1 lands, and my chapter conflates two questions

chapter 2 §2.6 says every London and Asia killzone is "dead time" for ES and NQ at 0.17–0.52×. That
number is correct and it is an **absolute participation** measure. It does **not** establish that
there is no structure inside those sessions, and the chapter reads as though it does.

The existing killzone table already shows within-session structure, which I presented only as
across-day ratios:

| | best zone | worst zone | within-session spread |
|---|---|---|---|
| ES London | 0.32 | 0.17 | **1.9×** |
| ES Asia | 0.23 | 0.19 | 1.2× |
| GC London | 0.85 | 0.54 | **1.6×** |
| GC Asia | 0.78 | 0.63 | 1.2× |

So London on ES does have roughly a 2:1 internal spread. That is real structure and the chapter
does not mention it. **Caveat that keeps this honest:** killzones do not tile the session, so
these are the spread *between sampled windows*, not the session's true peak-to-trough. The real
number needs the pending measurement.

For **GC the point is much stronger**, and this is already measured: gold's session shares are
Asia 22.7% / London 24.7% / NY 45.2%. Gold genuinely trades around the clock. Within-session
structure for gold is not a marginal refinement: it is close to half the instrument's business,
and the current chapter under-serves it.

### Point 2 is where I would push back, and only partially

Within-session structure tells you **where the moves are arranged**. It does not tell you the
**cost of participating**. Those come apart precisely when a session is quiet in absolute terms:
the London peak on ES is still 0.32× of a normal bar, so you get the session's best structure at
a third of the day's depth. The move is real; the fill is not.

This is the manual's own governing doctrine applied to the clock rather than the chart:

> **Describe within the session. Decide on absolute liquidity.**

Which means the correction is *not* "London is tradeable after all." It is:

- **Describe** with within-session normalisation: that is how a move's anatomy is arranged, and
  a London move is genuine context for what New York then does.
- **Decide** on absolute participation: because the stop, the spread and the fill are paid in
  absolute terms, and a 0.32× book does not care that it is London's best half-hour.

For GC, where absolute participation outside New York is 0.54–0.85× rather than 0.17–0.32×, both
readings point the same way and the trade is genuinely available. **For ES and NQ they diverge,
and execution wins.** That is a per-product answer, which is consistent with C-034.

---

## 3. What must be measured (pending)

### Study A: within-session concentration

Normalise each window against **its own session's** mean rather than the all-day mean, in 30-minute
buckets, per instrument. Report both ratios side by side so the divergence in §2 is visible rather
than argued.

Sessions in ET: ASIA 19:00–03:00, LONDON 03:00–08:00, NY 08:00–17:00, SYDNEY 18:00–19:00,
HALT 17:00–18:00 excluded. Same controls as the main study: `source='history'` only, bars
end-labelled (subtract one minute), per-bar normalisation.

The query is written and ready to run; it failed only on the engine outage.

**Pre-registered expectation, stated before running so it cannot be fitted afterwards:** GC will
show a meaningful within-session peak in London and Asia. ES and NQ will show a within-session
peak whose *absolute* level remains below 0.6×. If ES's London peak exceeds 1.0× on the all-day
scale, my "dead time" verdict is wrong and chapter 2 §2.6 needs rewriting, not annotating.

### Study B: event anchors

| Event | Clock | N available | Verdict on feasibility |
|---|---|---|---|
| COMEX open | 08:20 ET (GC) | ~127 days | **Measurable now** |
| COMEX settlement | 13:30 ET (GC) | ~127 days | **Measurable now**. 1.69× already seen at 30-min resolution; needs minute resolution |
| Closing auction | 16:00 ET (ES/NQ) | ~143 days | **Already measured** (5.90×). Reclassify as event, not session |
| Macro release | 08:30 ET | ~143 days | Partly measured; needs the calendar joined to separate release days from non-release days |
| Monthly opex | 3rd Friday | **~6** | **Not settleable.** Six observations cannot separate a real effect from noise. |
| Quarter-end rebalance | 4 dates | **~2** | **Not settleable.** |
| Month-end rebalance | ~6 | **~6** | **Not settleable.** |

**This is the part I would challenge on cost, not on principle.** Options settlement and
rebalancing are almost certainly real effects: they are mechanical, not statistical. But with
five to six months of history there are about six monthly expiries, and six observations will
produce a confident-looking number that means nothing. Compare the placement-grid failure already
on the record: one survivor out of 180 cells against 2.81 expected by chance.

The honest handling is to put opex and rebalancing dates in the manual as **known calendar
hazards to be aware of and stand aside for**, sourced from the exchange calendar rather than from
our data, and marked `ASSERTED`: not to manufacture a measured-looking multiplier from six days.

---

## 4. What changes in the manual

- **chapter 2 §2.6** gets a precise caveat: the "dead time" figure is absolute participation, and
  within-session structure is a separate, currently unmeasured question. It does not get retracted,
  because the execution argument stands on its own.
- **chapter 2 gains an events section.** Scheduled events, not sessions, are the organising frame for
  the biggest concentrations, and the data already supports this.
- **GC's chapter treatment changes most.** Gold does close to half its business outside New York;
  within-session structure matters there in a way it does not for the index futures.
- **Opex and rebalance dates** enter as calendar hazards, marked `ASSERTED`, not as measured
  windows.

---

## 5. Why this is not measured yet

The Docker engine is wedged: `500 Internal Server Error` from the Desktop Linux engine on every
call, with 1.9 GB free of 16 GB on the host. This is the previously diagnosed recurring failure
(Windows-side memory pressure, not VM OOM). Recovery is `wsl --shutdown`, which has worked twice
before and lets the containers auto-resume.

**Not run unilaterally**, because it takes the live GC enforcement process down for a couple of
minutes and there is a second session working on this tree. One word from the operator and both
studies run. Study A is a single query, Study B's measurable rows are three more.

After any such restart, note the known follow-on: caddy's host port-proxy goes stale and needs
`docker restart booksmart-caddy-1`.
