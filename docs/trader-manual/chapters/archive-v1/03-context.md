> # ⚠ SUPERSEDED FIRST DRAFT — DO NOT TRADE FROM THIS FILE
>
> This is the **first draft** of the trader manual, kept only as a record of what was believed
> before it was measured. **Parts of it are wrong in ways that could cost money** — the timing
> advice, the killzone windows and the dead-time verdict were all overturned by later measurement.
>
> **The current manual is `docs/trader-manual/chapters/`.** What changed and why is in
> `chapters/archive-v1/README.md`.

---

# Part 3 — Context: what kind of day is this

Context is the first CPC pillar and it does one job: **it tells you which trades are available
today, and which ones to refuse.** It does not give you an entry. A trader who skips it will take
a technically correct fade in the middle of a trend and be right about the setup and wrong about
the day.

Everything in this chapter is read **before** the session, on timeframes above the trade. That is
deliberate — this is the "describe high, decide low" half of the manual's governing rule, and it
is the half that gets skipped.

---

## 3.1 Two axes, not one

The most useful framing available is that the market has **two independent measurements**, and the
information lives in the disagreement between them.

- **Displacement** — how far price actually travelled over a window, signed.
  States: `BALANCED` / `DRIFT_UP` / `DRIFT_DOWN` / `TRENDING_UP` / `TRENDING_DOWN`.
- **Range** — how far price moved *at all* over that window, high minus low, unsigned.
  States: `QUIET` / `ELEVATED` / `EXPANDED`.

Range is always at least as large as displacement, by construction. So the two only ever fail to
agree in one direction — big range, small travel — and **that gap is the signal**:

| | `QUIET` range | `ELEVATED` range | `EXPANDED` range |
|---|---|---|---|
| **`BALANCED`** price | Dead. Stand aside. | Two-sided rotation — the fade environment. | **Churn / coiling.** Wicks without travel: both sides swinging, neither winning. |
| **`DRIFT`** price | Slow grind. Low conviction either way. | Ordinary trending session. | Violent trend with heavy retracement — hard to hold. |
| **`TRENDING`** price | ~~Efficient trend, little opposition. The easiest thing to hold.~~ **CANNOT OCCUR — see below.** | Healthy trend. | **Climax risk.** Maximum travel *and* maximum thrash — often the end, not the middle. |

> **`QUIET` + `TRENDING` is structurally unreachable, and the first draft recommended it.** Range
> is at least as large as displacement *by construction* (`vol_regime.py:11–12`), and the
> `elevated` range rung sits at or below the `trend` displacement rung at every window ≤ 30m on all
> three products. A window with enough signed travel to read `TRENDING` cannot simultaneously have
> little enough total travel to read `QUIET`. The chapter called that cell "the easiest thing to
> hold" and sent you looking for a state the classifier cannot emit. If you think you are seeing
> it, you are reading the axes over two different windows.

**Where this grid actually comes from.** `ASSERTED` (C-046). Two cells — churn and climax risk —
are the classifier's own docstring. **The other seven are this manual's invention** and have no
source at all; one of them was the impossible cell above. Neither classifier has ever labelled a
live bar (both default disabled), so no cell of this grid has an outcome measure, a frequency, or
a single observation behind it. Use the two axes; treat the nine cells as a way of organising what
you see, not as a lookup table.

Two cells matter most, and both are named in the system's own design notes:

- **`EXPANDED` range + `BALANCED` price = churn.** Enormous movement, nothing achieved. Every
  breakout fails. This is the environment where a trend-following trader is repeatedly stopped out
  while being directionally right, and it is the environment in which the value-area fade is at
  its best.
- **`EXPANDED` range + `TRENDING` price = climax risk.** The temptation is to read this as the
  strongest possible trend confirmation. It is at least as often exhaustion — the last, most
  violent leg. Treat a position taken here as being on a shorter clock than usual.

### Before you rely on this

**The two regime classifiers default to disabled in code** (`price_regime_enabled` and
`vol_regime_enabled`, both `False` at `config.py:306,312`), and no product template sets them. Whether
an environment variable turns them on in your containers **could not be verified** — the Docker
engine was down when this chapter was written.

**Check before you rely on the labels appearing on a surface.** The framework above is worth using
regardless, because you can read both axes off a chart by eye: displacement is open-to-close, range
is high-to-low. The 2×2 is the useful part; the automated labels are a convenience.

> ⚠ **Not executable as a rule — you must supply the window and the thresholds yourself.** Neither
> is printed anywhere in this manual, and the classifiers that hold them have never labelled a live
> bar. "Balanced," "elevated" and "expanded" are therefore **your judgement calls**, and the
> checklist items that read the regime (Part 7, A3–A5) are prompts to look, not gates that pass or
> fail.
>
> **Fix the window before the session and keep it fixed** — the same discipline §8.1 demands of the
> stop lookback, and for the same reason: a state read over a window chosen after the fact will
> agree with whatever you already wanted to do. And note the §3.1 warning above — reading the two
> axes over *different* windows is what manufactures the impossible cell.

---

## 3.2 The previous daily candle

This is the richest material in your own notes — sixteen worked examples — and it is the operator's
own voice throughout. `OBSERVED`, not tested: it is compressed screen-time, and it has never been
measured. It deserves to be, and Part 3's largest outstanding gap is that nobody has.

What follows is that material formalised into archetypes, so it can be applied consistently and
eventually tested.

> **The compression is not the operator's.** The sixteen examples are `OBSERVED`; **reducing them
> to six named shapes is a modelling step that nobody has checked** (C-047), and it does not
> inherit the operator's authority. It got one of the six backwards on the first pass — archetype
> A, corrected below — which is exactly the failure mode to expect when prose examples are
> compressed into a taxonomy. When an archetype and the source disagree, the source wins.

### The four reading principles

Before the shapes, the rules that generate them. These matter more than the taxonomy.

1. **Read the candle inside the trend, never alone.** The same shape means opposite things after a
   sustained down move and at all-time highs. Your notes say this first, and every example obeys it.
2. **The wick records who lost control, and where.** A candle is not a pattern; it is a report of a
   fight. The wick is the ground one side took and could not hold.
3. **Small body after sustained pressure means absorption.** When a market that has been moving
   hard suddenly produces a small candle, size is being absorbed rather than exhausted. At an
   extreme, this is the reversal tell.
4. **The losers become fuel.** Your own phrase, from a strong bearish day with buying at the lows:
   the bulls *"became entry liquidity for the bears."* Whoever is trapped must eventually trade in
   the direction that is hurting them.

### The archetypes

| # | Shape | Reading | What to expect next session |
|---|---|---|---|
| **A** | **Reversal candle after a strong opposite candle** — the *reversal* side takes control, the prior-trend side pushes back into a wick, the reversal side closes in control | Potential trend exhaustion, but the prior-trend side is demonstrably still present | Counter-pressure **in the prior trend's direction** (a bounce, if the reversal candle was bearish). *If that counter-pressure fails, price runs in the **reversal candle's** direction, and that is the large move.* |
| **B** | **Strong directional close, minimal wick** | The winning side took control and kept it | Continuation |
| **C** | **Small-bodied candle after sustained one-way pressure** | Absorption — the aggressor's orders are being taken by the other side. At an extreme of the move, the aggressor is exhausted. | Reversal favoured; stronger pressure the other way |
| **D** | **Successive candles where the wick grows as a proportion** | The other side is stepping in progressively — this is C developing over days | Reversal probability rising. Not yet a trade; a warning that the trend's clock is running down. |
| **E** | **Strong move into all-time highs / untested territory** | No structure above. Nothing to lean on. | Profit-taking session likely. Your own note: **"tricky place to trade."** |
| **F** | **Contested candle — both sides visibly showed up, neither closed decisively** | Genuine two-sided auction at a level that matters | **A decision day.** Do not predict it; wait and let it resolve, then trade the resolution. |

### How to use this

Archetype **F** is the most valuable and the least intuitive, because it produces no trade. When
the previous day was genuinely contested, the correct output of your Context read is *"today
decides, and I am not front-running it."* Your own note on such a day says it plainly: if the
sellers take control it becomes a reversal, and if the bulls hold, price consolidates or pushes on.
That sentence has no trade in it, and writing it down honestly is what stops you inventing one.

Archetype **A** carries the manual's most important asymmetry, and it is worth stating separately
because it is easy to read as merely bearish or merely bullish — **and because the first draft of
this manual stated it backwards.** The corrected form, in the operator's own terms:

> A reversal candle says the trend is tiring **and** that the prior-trend side is still there. The
> next session usually opens with **counter-pressure in the prior trend's direction** — a bounce.
> **If that bounce fails, price runs the way the reversal candle closed, and that is the larger
> move.**

**Worked, because the direction is the whole point.** A bearish reversal candle after a strong
bullish candle, in a bull trend. The operator: *"if bulls fail to take control of the next session
the move down will be massive. this points to some bullish movement the next day against bearish
strength."* So: expect a bullish attempt; if the bulls fail, **short** the resumption of the
reversal candle's move. The bounce is what fails; the reversal is what runs.

**The error to avoid, which is what the first draft taught.** Read "the original move resumes" as
*the prior trend resumes* and you wait for the bounce to fail and then **buy** — into the move the
operator calls massive to the downside, at the exact moment its fuel arrives. Same candle, same
wait, opposite side.

So archetype A does not give you a direction on its own. It gives you a **decision point with an
asymmetric payoff** — and the payoff is asymmetric toward the reversal candle's side.

---

## 3.3 The four-hour close, and how to read it

Your method, verbatim in intent: read the four-hour close for consolidated momentum, then
**highlight the four-hour period and drop to the 15-minute chart to see how the candle was
constructed.**

This is the manual's governing doctrine stated in your own words before the manual existed, and
it is worth making explicit why it works:

- **The four-hour candle tells you the outcome.** Who won.
- **The fifteen-minute construction tells you the cost.** Whether the winner ground it out against
  continuous opposition, or took it in one impulse and then sat still, or spent three hours going
  nowhere and did it all in the last thirty minutes.

Those three constructions produce an identical four-hour candle and demand different trades. A
four-hour up-close built from one impulse plus three hours of drift is a very different proposition
from one built by continuous accumulation.

**Why 15 minutes and not 5.** Because the decision runs at 30 minutes to hours. The 15-minute
chart is fine enough to show construction and coarse enough not to tempt you into acting on
individual bars. Dropping to 1-minute to "see it better" is how a context read turns into an
entry, on the wrong clock, forty minutes early.

**What to look for, in order:**

1. **Where in the candle did the volume go?** Volume at the extreme is different from volume at
   the close.
2. **Was there a wick, and when was it made?** An early wick that was reclaimed is a failed probe;
   a late wick is the current fight.
3. **Did it trend or gap?** A four-hour move made of one 15-minute impulse is a repricing event,
   not a trend, and the level it left behind is thin.

---

## 3.4 The week

This is the part of your source material that fared worst under measurement, and the manual is
going to be blunt about it because two of the claims had already propagated into system
documentation.

### What was killed

**Session share of daily volume — `WRONG`.** The source states Asian 15–20%, London 40–45%, New
York 35–40%. Measured, coverage-corrected, on our own bars:

| | Asia | London | New York | **Sydney** |
|---|---|---|---|---|
| ES | 7.3% | **9.7%** | **80.4%** | 2.5% |
| NQ | 14.3% | 12.3% | 68.0% | 5.5% |
| GC | 22.7% | 24.7% | 45.2% | 7.5% |

*(The first draft printed this table without the Sydney column, so its rows summed to 97.4 / 94.6 /
92.6 rather than 100. The system's session model has **four** sessions, not three —
`killzones/scheduler.py:133–136` — and Sydney is where the missing percentage went.)*

London is nowhere near 40–45% on any product. **New York owns the day**, overwhelmingly so on ES.
The claimed split is an **FX convention** — roughly true for spot currency — imported unmodified
and applied to US index futures and COMEX gold. Delete it from your thinking.

Note what the correct numbers do say: **gold is the genuinely global instrument** of the three,
with about **55%** of its business outside New York — and note that a third of that "outside New
York" business is **Sydney and Asia, not London**. ES is effectively a New York product. That
difference should change how you treat overnight levels on each, and it is the reason the
"gold does half its business outside New York" line only works once Sydney is counted in.

**Friday ATR at 60–80% of Wednesday's — `NOT SUPPORTED`.** Measured, daily range indexed to each
product's weekly mean: ES Friday 101 against Wednesday 110 (**92%**), GC 89 against 109 (**82%**).
Friday is mildly quieter. It is not dramatically quieter, and sizing down hard on a Friday on the
strength of that claim would be sizing on a number that is not there.

**Weekday volume percentages — `CONFOUNDED`, no verdict.** The claimed table is contradicted by
measurement, but the measurement is not trustworthy either: backfill coverage itself varies by
weekday, and Friday pairs the *lowest* coverage with the *highest* volume-per-bar, which is the
exact signature of a selection artefact. **Neither the original claim nor my contradicting numbers
may be used.** Settling it needs complete minute bars.

That last one is worth sitting with. It would have been easy to publish the contradicting numbers
and look rigorous. They are as unreliable as what they replace.

### What survives

**The weekly rhythm — `ASSERTED`, mixed provenance.** Monday sets up; Tuesday's London session
either reverses or continues Friday's trend; Wednesday's New York session tends to set the week's
high or low; Thursday is the last high-liquidity session; Friday is profit-taking and cooldown.

The document this came from was model-written, but the pattern being transcribed is **yours**. It
has not been tested. Treat it as a prior about where in the week to expect the extreme, not as a
schedule.

**The news reset rule — `ASSERTED`, structurally important.** After a major scheduled release, the
week effectively restarts from that point: the release day behaves like a Monday and the following
day like a Tuesday.

If this is true it matters more than the rhythm itself, because it converts a fixed calendar into a
rule with a reset. It is untested and expensive to test — it needs the news calendar joined to
bars. Worth confirming from your own screen-time before relying on it.

---

## 3.5 Liquidity grab or failed auction

One distinction from the source material earns its place, because the two look similar and demand
opposite responses.

| | **Liquidity grab** | **Failed auction** |
|---|---|---|
| Duration | Quick — 15 to 30 minutes at most | Develops over hours |
| Character | Aggressive, one-sided | Two-sided trade throughout |
| Volume | Spikes, then reverses sharply | Sustained, without resolution |
| **Your response** | **Fade it** | **Stand aside** |

`ASSERTED` — model-authored, and the only place in the corpus that separates these. The
distinction is decision-relevant enough to include, and it needs your confirmation that it matches
what you actually see.

The tell is duration, and it maps onto §3.1: a liquidity grab is `EXPANDED` range resolving
quickly; a failed auction is `EXPANDED` range with `BALANCED` price that keeps going. **If it is
still unresolved after thirty minutes, it was not a grab**, and whatever you were going to fade is
now a churn environment where every entry gets punished.

---

## 3.6 Three things to unlearn

Because they are in documents you still have open.

1. **"London does 40–45% of the day's volume."** Wrong on all three products. It is 9.7% on ES.
2. **"Friday runs 60–80% of Wednesday's range."** Not supported. It is 92% on ES.
3. **"Plan your highest-conviction trades around NY2."** This propagated into the user guide from
   a killzone weighting whose stated justification — that NY2 is the first fifty minutes after the
   US cash open — is wrong by about **two hours right now and three in winter**. NY2 is
   **07:40–08:30 EDT** (06:40–07:30 EST) and measures **0.37×** on ES. See Part 2 §2.6, which also
   corrects every other killzone ET label in this manual: they were all written at the winter
   offset.

---

## What this chapter does not tell you

- **The candle taxonomy is unmeasured, and the taxonomy itself is a model on top of the notes.**
  Sixteen worked examples is a rich basis for a hypothesis and no basis at all for a hit rate.
  Nothing here says how often archetype C actually reverses. Formalising and testing it is the
  largest open piece of work in this manual (C-047).
- **The 3×3 grid is seven-ninths invention.** Two cells come from the classifier's docstring; the
  rest were written here, one of them describing a state that cannot occur (C-046).
- **Regime-transition events do exist — they are switched OFF.** The first draft said they "do not
  exist in the system," which is a different and weaker claim. The detector is built
  (`signals/regime_transitions.py`), it is wired into the minute loop (`main.py:5845`), and it has
  a frontend event type; `regime_transition_enabled` defaults to `False` (`config.py:320`) and the
  loop therefore never calls it. **"Absent" and "disabled" call for different responses** — a
  disabled feature can be turned on, and if it is turned on you will start seeing advisories this
  manual has never described. Re-check the flag rather than assuming the surface is empty.
- **The weekly material is almost entirely untested**, and the parts that were tested mostly died.
