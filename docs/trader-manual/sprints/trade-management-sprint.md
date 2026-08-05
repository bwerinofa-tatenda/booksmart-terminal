# Trade-management sprint: scope

**Opened 2026-08-04**, out of the doctrine review. The review established that the manual has no
measured directional edge; this sprint addresses the half of trading the manual barely covers at
all: what you do *after* you are in, and how wide the stop has to be for "after" to exist.

**Status: not started.** Blocked on the Docker engine (500s) for every measurement below.

---

## Why this is its own sprint

The correction pass demoted every target to `ASSERTED` and stated once, prominently, that no target
in the manual has ever been measured. That is honest but it is not useful. A trader who knows where
to get in and nothing about where to get out has half a method.

Four pillars, in dependency order. Pillars 1 and 2 are prerequisites for 3 and 4: the stop floor
sets the denominator of every R, so nothing about targets or scaling can be settled before it.

---

## Pillar 1: the stop floor is anchored to the wrong timeframe

**The defect.** Part 8 §8.1 derives the noise-band floor from C-023, whose comparison was computed
on **5-minute** bars. The manual's own governing rule is *"describe at the timeframe where the
phenomenon lives; decide at the timeframe where the trade lives"*: and trades live at 30 min – 3 h.
A stop is a decision surface. Anchoring it at 5m was taking the measurement's incidental timeframe
for the doctrine's timeframe, which is the exact error the doctrine exists to prevent.

**Four independent supports for moving to 30m, or 15m at minimum:**

1. **C-023 already reports the 15m figure and it is far worse.** 58.0% of individual 5m bars exceeded
   the entire stop distance; **91.6% of 15m bars** did. A 5m-anchored floor means roughly nine in ten
   15-minute bars can still take the position out.
2. **The 12.7-minute median time-to-stop is diagnostic.** Those signals died inside a single 15-minute
   bar. A thesis needing 30 min – 3 h never got to be right or wrong.
3. **The system's calibrated rungs are at 15m and 30m**: empirically-seeded 30d-CDF anchors. 5m is
   merely the finest rung.
4. **The code's own placeholder reached for `ladder["15m"]`**: an eyeballed choice (operator
   confirmed), but one that landed closer to right than the manual did.

**The one number we do not have.** C-023 gives the 5m *median range* (4.70 on GC), but only an
*exceedance rate* for 15m. Setting the floor properly needs **the median 15m and 30m range per
product**. That is one query, and it converts the floor from an argument into a measurement.

**Do not set the floor by argument.** Cheap, decisive, and currently blocked: that combination is
what makes it pillar 1.

### The consequence to state in advance

A 30m-anchored stop is materially wider, so at fixed risk it forces materially smaller size, and it
makes the unmeasured-target problem *more* binding: a wider stop needs a proportionally further
target to keep R viable. **Some cards may not survive it at any sane size.** If a setup cannot carry
a stop outside 30-minute noise and still reach a plausible target, it is not a trade at this horizon.
That is a finding, not a failure: but it must be reported as one rather than absorbed by quietly
loosening the floor.

---

## Pillar 2: no target in this manual has ever been measured

Not one. There is no measurement anywhere in the repo of where price goes after any of these
signatures. The targets that exist are structural reasoning: "the POC", "the other side of value",
"the level it took": and two of them were outright wrong until the correction pass:

- **POC as the default first target**: the house doctrine culls the unconditional form as
  *"CULLED folklore"*; on a trend day the POC migrates away from the position
  (`docs/specialists/volume-profile.md:297-301`).
- **LVN as "a bad place to put a target"**: inverted; the doctrine says an LVN *is* a target, a
  fast-traverse gap (`:342`).

Also fixed and worth remembering as the shape of the hazard: §8.4 claimed the emission gate applies
an `R ≥ 1` threshold. It does not (R is a scored penalty, sub-1R signals emit) and the system's own
placeholder set stop and first target to the same multiple, making **R = 1.000 by construction**, so
the geometry check passed on every signal that carried it and meant nothing.

---

## Pillar 3: loading and unloading the position

**Operator-added, 2026-08-04, and probably the largest of the four.** The manual currently says
*nothing* about scaling in or out. It gives an entry, a stop, a first target, and then silence: no
partial-profit rule, no trail rule, no guidance on what to do when T1 prints, and no time-based exit
except one checklist item that derives from no chapter.

For a 30 min – 3 h trade this is the decision made most often.

**Split it, because the two halves are not equally measurable.**

- **Unloading (scaling out) is a pure function of the forward path**: given a stop and a set of
  exit rules, every candidate rule can be evaluated on the same replay with no new data. Measure
  this first.
- **Loading (scaling in) changes the entry price and the stop**, so it cannot be evaluated until the
  floor from pillar 1 is fixed. It is genuinely second-order and should not be attempted before it.

---

## Pillar 4: a provenance inventory of the quantitative constants

Three eyeballed parameters have surfaced in this effort so far: the killzone windows, the gap over
the 09:30 open, and the ATR stop multiple. Each was discovered incidentally, and in each case the
discovery invalidated work built on top of it.

**We have no inventory of which constants are grounded and which are eyeballed.** That is a
provenance problem rather than a correctness problem, and it is cheap to fix by comparison with the
cost of finding out one at a time. Enumerate every numeric constant on the trade-plan and emission
paths and record, for each: its value, where it came from, and whether any measurement supports it.

*Note:* the ATR multiple, the target multiples and the 15-minute window currently in the code are
**temporary**: a mech session is replacing them. Inventory the replacements, not these.

---

## Measurement design: one dataset, four reads

**The trap to avoid is the one that killed the placement grid:** 180 cells searched, 1 survivor,
**2.81 expected by chance**. Searching a grid and promoting the winner manufactures findings.

**The design that avoids it:** build the forward-path dataset **once**, then every question below is
a *read* off it rather than a new search. Pre-register each question and its expected answer before
running anything.

Build: for each firing of each signature, the full forward path. MFE and MAE at 30 min, 1 h, 2 h,
3 h: on all three products, using `source='history'` bars only.

Then read:

| # | Question | Why it is safe to ask |
|---|---|---|
| Q1 | What is the **distribution** of favourable and adverse excursion at each horizon? | Descriptive. No selection, so no multiple-comparisons problem. Directly answers "where does price actually go": the question the manual has never asked. |
| Q2 | What is the **median 15m and 30m range** per product? | One query, sets the pillar-1 floor. Independent of any signature. |
| Q3 | With the stop at the Q2 floor, what share of firings reach **1R / 1.5R / 2R before being stopped**? | A single pre-registered ladder, not a search. This is the question that decides whether any card is tradeable. |
| Q4 | Does **partial at 1R and run the remainder** beat all-out at 1R? | Both are reads off the same paths; two named rules compared, not a scan. |

**Guardrails carried from the review:**
- Compute the chance expectation *before* reading any output.
- Error bars on **episodes**, not firings: the source's own caveat puts effective n "in the tens,
  not the hundreds" at 4h horizons, and ES/NQ are near-duplicate tapes.
- Bars are **END-labelled**; a bar stamped `m` covers clock minute `m−1`.
- History coverage is 24–45% of clock minutes and rises with activity: normalise per present bar,
  never per clock minute.
- If a question dies, report what is now **unmeasured** rather than promoting the next-best cell.

---

## Prerequisite

Everything here needs the database. The Docker engine has been returning 500s all day; recovery is
`wsl --shutdown`, which takes the live GC process down for a couple of minutes, then
`docker restart booksmart-caddy-1` for the stale host port-proxy. **Not run unilaterally**: a
concurrent session is working on this tree.
