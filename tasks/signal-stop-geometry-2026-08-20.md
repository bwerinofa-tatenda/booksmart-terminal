# Why emitted signals get stopped out - diagnosis

**STATUS:** ROOT CAUSE ESTABLISHED, AND THE FIX IS NOW APPLIED IN THE REPO,
NOT DEPLOYED. The operator released bin 2 on 2026-08-20 ("continue to
implement"), so the recommended option 1 below is built as F1. It ships with F2
and F3a in one deploy.

**LAST UPDATED:** 2026-08-20 22:25Z

**DONE:** measurement (this file), then the fix. Red test alone at **984cad5**
(4 failed, 35 passed), implementation in `signals/geometry.py` and
`ai/orchestrator.py`. Full suite 6120 passed / 27 skipped, ruff clean, six
mutations applied and all six killed. Recorded as **D324**.

**NEXT:** F2, per `tasks/fix-plan-2026-08-20.md`. Nothing further is owed here.

⚠️ **One number in this file was calibrated on a PROXY and the production value
differs.** The ATR figures below come from 15-minute bucket ranges I computed
over stored bars, because at the time I believed `atr_points` was not persisted.
It is (`orchestrator.py:4316`). Against the real persisted ATR, 9 of the 11
signals that carried one had a stop under the floor, and **16 of the 27 carried
no ATR at all**, so the floor fails open on 59% of signals. That limit is F6 in
the fix plan. The proxy-based calibration of k=0.5 still stands; what changes is
the claimed coverage.

**OPEN:** none here. The directional bias named in the first version of this
block is now diagnosed in `tasks/direction-bias-2026-08-20.md`.

---

## The operator's three reports, and all three are correct

1. *"the emitted signals have gotten their stop hit, most times"* - **measured at
   74.1%**, worse than "most".
2. *"the 2 latest gold signals were actually great long signals but they emitted
   as short"* - correct, and gold ran +91 points against them.
3. *"sometimes it's a good signal but the timing is off, like the most recent nq
   and es signals"* - correct, and this is the largest single finding: **half of
   all stop-outs reached T3 afterwards anyway.**

T1 is excluded as a measure at the operator's instruction. Everything below scores
against **T3**.

## The headline numbers

Reconstructed from `public.minute_bars`, 27 signals over 10 days, walking each
signal forward from `generated_at` to whichever came first, stop or T3.

| outcome | n | share |
|---|---|---|
| STOPPED | 20 | 74.1% |
| T3 WIN | 7 | 25.9% |

| instrument | STOPPED | T3 WIN |
|---|---|---|
| GCZ6:COMEX | 9 | 2 |
| NQU6:CME | 9 | 5 |
| ESU6:CME | 2 | 0 |

**Time from emission to stop:**

| <=1 min | 1-5 min | 5-30 min | >30 min | median |
|---|---|---|---|---|
| 6 | 5 | 6 | 7 | **7.0 min** |

Eleven of twenty stop-outs happen inside five minutes of the signal being
emitted. That is not a market call going wrong. That is a stop sitting inside the
noise.

## The finding that reframes it: the direction was often right

**Ten of the twenty stopped signals reached T3 later anyway**, within the same
8-hour window. The trade was correct and the stop was too tight to survive the
wait. This is the operator's "timing is off" report, measured.

The clearest case is the NQ LONG cluster of 2026-08-19. Five signals in 50
minutes, every one stopped within 1 to 4 minutes, every one reaching T3 around
12:30Z, roughly two and a half hours later:

| signal | emitted | stop dist | stopped at | T3 reached |
|---|---|---|---|---|
| 190826LON1 | 09:10 | 5.75 | 09:14 | 12:36 |
| 190826LON2 | 09:30 | **2.00** | 09:32 | 12:33 |
| 190826LON3 | 09:40 | 4.25 | 09:41 | 12:33 |
| 190826LON4 | 09:50 | 10.50 | 09:51 | 12:33 |
| 190826LON5 | 10:00 | 4.75 | 10:01 | 12:28 |

The stop that would actually have survived to T3, against the stop used:

| signal | side | stop used | stop needed | too tight by |
|---|---|---|---|---|
| 190826LON2 | NQ LONG | 2.00 | 64.25 | **32.1x** |
| 190826LON1 | NQ LONG | 5.75 | 93.00 | 16.2x |
| 190826LON3 | NQ LONG | 4.25 | 66.50 | 15.6x |
| 180826ASIA1 | ES SHORT | 0.50 | 6.50 | 13.0x |
| 190826LON5 | NQ LONG | 4.75 | 47.00 | 9.9x |
| 190826LON4 | NQ LONG | 10.50 | 52.75 | 5.0x |
| 180826NY1 | NQ LONG | 9.50 | 41.75 | 4.4x |
| 140826ASIA2 | GC SHORT | 3.60 | 8.00 | 2.2x |
| 180826ASIA3 | NQ SHORT | 30.00 | 60.50 | 2.0x |
| 180826ASIA2 | ES SHORT | 6.00 | 6.00 | 1.0x |

## Root cause: the stop selection prefers the tightest structural level, with a floor of one tick

`src/booksmart/signals/geometry.py`. Three lines do it.

- **`:397`** - structural stop candidates are sorted by `abs(entry - stop)`,
  **nearest to entry first**.
- **`:488-491`** - selection takes the **first** candidate whose `risk_ticks`
  fits under the tier cap. The cap is a maximum, and the list is nearest-first,
  so this actively chooses the **tightest** stop available.
- **`:479`** - the only lower bound is `risk_ticks < 1.0`, meaning **one tick**.
  A stop one tick from entry is a legal, preferred output.

Nothing in that path compares the stop distance to the instrument's volatility.
`ATR_STOP_MULTIPLE = 1.5` exists at `:74` but `_stop_candidates` documents ATR at
`:371` as *"Last resort only"*, reached only when no structural level exists at
all. So the ATR never acts as a floor; it acts as a fallback.

The function's own docstring at `:452-456` names this exact hazard:

> The cap is still never satisfied by widening a stop, and never by tightening
> one inside the structure it is anchored to: a 5-tick GC stop invented to fit
> the cap sits inside a single minute bar's average range and would be a
> guaranteed loss, which is worse than either alternative.

That guard covers a stop **invented** to fit the cap. It does not cover structure
genuinely being that close, which is the case that fires in production and
arrives at the identical "guaranteed loss" the docstring describes.

### The mechanism, visible in the data

The stop is pinned to a structural level while the entry chases price. Four
consecutive NQ signals carry the **same stop price** at different entries:

| signal | entry | stop | distance |
|---|---|---|---|
| 190826LON2 | 29571.00 | 29569.0 | **2.00** |
| 190826LON3 | 29573.25 | 29569.0 | 4.25 |
| 190826LON4 | 29559.50 | 29549.0 | 10.50 |
| 190826LON5 | 29553.75 | 29549.0 | 4.75 |

When entry drifts close to the anchor, the distance collapses. Every one of these
is `stop_source: structure`, `recipe_status: H5_NO_RECIPE`, so priority 1 was
empty and priority 2 took it.

### Against the noise floor

Median 1-minute bar range over the same 10 days, against what the stops were:

| instrument | median 1-min range | avg stop distance | stop in minute-bars | stops inside one bar |
|---|---|---|---|---|
| GCZ6 | 1.60 | 4.89 | 3.06 | 1 of 11 |
| NQU6 | 7.25 | 18.00 | 2.48 | 5 of 14 |
| ESU6 | 1.00 | 3.25 | 3.25 | 1 of 2 |

`190826LON2`'s 2.00-point NQ stop is **0.28 of a single minute bar**. The most
recent gold signal, `200826NY1`, used a 0.80 stop against a 1.60 median bar and
was stopped **60 seconds** after emission.

### The control, and it holds but not absolutely

Does the healthy case also have the alleged cause?

| outcome | n | avg stop in minute-bars | stops under 2 bars |
|---|---|---|---|
| STOPPED | 20 | 2.52 | **10 of 20** |
| T3 WIN | 7 | 3.49 | 2 of 7 |

Winners carry stops about 40% wider in noise units, and tight stops are five
times as concentrated among the losses. The separation is real and in the
predicted direction. **It is not total**: two winners had tight stops and one
loser had a 7-bar stop, so stop width is the dominant measured factor and not the
only one. The directional bias in OPEN is the other.

### The second-order effect that hides it

`_target_prices` at `:409-427` builds the ladder as R-multiples of the actual
stop distance, floored at `min_t1_ticks`. When the stop collapses, R collapses
with it, and the advertised reward-to-risk inflates. `200826NY1` reports T3 at
5.75R on a 0.80 stop. The trade must travel 4.60 on gold while surviving 0.80.
The ratio is arithmetic and the probability is near zero. **A collapsing stop
does not only cause noise-outs, it makes the signal card read better as it gets
worse.**

## Ruled out, each by a command

- **The GC options darkness is not the cause.** This is the cleanest control
  available. The stop-outs run through 08-18 and 08-19, while GC options were
  healthy and fetching normally; GC options only went dark at 13:26Z on 08-20.
  Nine of the twenty stop-outs are on NQ and two on ES, both of which take
  options from CBOE over HTTP and never touch the Rithmic path that failed. The
  defect is fully present with the options feed healthy, on instruments that do
  not use it. See `tasks/gc-options-dark-2026-08-20.md` for that separate fault.
- **The LLM specialist leg is not the cause.** Off by design since 2026-08-05
  (`docker-compose.yml:18`, `:93`, `:145`), unchanged for 15 days, so it cannot
  be what changed. Every signal here is `ai_provider: mech`.
- **Not a data-quality artifact.** Outcomes were reconstructed from
  `public.minute_bars` pooling both the `live` and `history` writers, so a touch
  recorded by either is counted. That is conservative in the direction of
  detecting fewer stop-outs, not more.

## The fix, unapplied

This is bin 2. The change would alter the stop a trader acts on, which makes it a
product decision rather than a coding one, and it sits on the live emission path.

1. **Floor the stop at a volatility multiple.** Reject any candidate closer than
   roughly 1.0 to 1.5 ATR, falling through to the next structural level and then
   to the existing ATR stop. This is the smallest change that matches the
   docstring's stated intent at `:452-456`, and it is the recommended one. It
   costs some signals: on this sample it would have suppressed or widened 10 of
   27.
2. **Reverse the preference order.** Take the widest structural stop under the
   cap rather than the tightest. Cheaper to write, but it fights the cap, and the
   cap is already documented as a proximity quantum rather than a risk budget.
3. **Do nothing to geometry and raise the tier cap.** Does not help. The cap is a
   maximum; these stops are far below it and are never touched by it.

**Recommended: option 1**, with the floor expressed in ATR rather than ticks so
it travels across products, and with a red test first that pins
`190826LON2`'s 2.00-point NQ stop as unemittable.

✅ **BUILT 2026-08-20 as F1, at `ATR_STOP_FLOOR_MULTIPLE = 0.5` rather than the
"roughly 1.0 to 1.5" this section proposed.** That range was written before any
ATR was measured, and measurement refuted it: live stops run 0.57-0.76 ATR, so a
floor at 1.0 refuses essentially every structural stop and retires structural
stops as a category instead of flooring them. By outcome the two populations
separate at 0.42 (stopped) against 0.75 (T3 win), and 0.5 sits between them.
Full reasoning in **D324**.

**This recommendation is mine, not the operator's.** If it is taken and turns out
wrong, it was wrong when I wrote it.
