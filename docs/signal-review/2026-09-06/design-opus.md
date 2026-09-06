# Design leg, O1 O2 O7 — Opus 5

```
STATUS: complete
LAST UPDATED: every section is on disk: working notes W1-W16, the Q1/Q2/Q3 answers, the
              ordering section, the premises table P1-P63, the four disagreements D-1 to D-4,
              and "what would change my answer". Nothing is outstanding.
TOOLS: This leg was launched with NO execution tool. The function list handed to it is
       Glob, Grep, Read, Write, Edit, WebFetch, WebSearch and nothing else. There is no
       Bash tool and no PowerShell tool to probe, so the brief's side-effect probe could
       not be run: there is nothing to run it with. Consequence, stated up front because
       it bounds everything below: I CANNOT query the database, cannot run pytest, cannot
       run git. Every claim here is therefore either `mechanism` (a file:line I opened
       with Read in this run) or `measured (Grep)` (a ripgrep count over the tree, which
       the Grep tool does execute) or `analytic` (reasoning over those). The brief's own
       measured DB facts are taken as the caller's, per its "settled against the caller's
       measurement" clause, and are labelled as such rather than restated as mine.
DECIDED: Q1, Q2 and Q3, all three written out in full below, plus the ordering. Repair the ATR first (per-true-range
         gap skipping, lookback widened by exactly one maintenance break), attribute the
         residual nulls to a four-value reason stored beside `atr_points`, then gate at the
         GEOMETRY on the `STALE` reason alone. Reject A, D and E-as-written. Overnight is
         repaired, not gated.
         Q2: terminal == a non-empty ladder with no unhit target, evaluated in
         `check_signal_levels` after the target loop, writing the already-declared and
         never-written `SignalStatus.CLOSED`. NOT record-only: it stops a false STOP_HIT
         reaching Telegram and stops corrupting `signal_events`, which is the instrument
         every future review of this system is judged with, AND stops the dashboard flipping a
         completed winner to INVALIDATED days later (W16, a late find: the frontend already
         computes the identical predicate as a workaround and loses it to the stale stop).
         Q3: `trend_1h` does NOT enter the score, as input, gate or tiebreak. It enters
         `EmissionInputs` and `_SNAPSHOT_FIELDS` as a recorded, zero-weight field (raw
         label plus `trend_30m`, so `pt` is reconstructible), riding `decision_json` with
         no migration. Order: O2, then the recording halves, then O1.
OPEN: Nothing in the report is unwritten. Three OPEN items in the DESIGN, all of them
      stated in place and none of which blocks a decision:
      (1) The cause of the DAYTIME null population. My arithmetic (W3, P15, P16) says one
          dropped 15-minute bucket blinds the ATR for 3.75 hours and that about one lost
          bucket per product per day reproduces the caller's measured ~20%. I have no shell
          and could not test it. Q1-D3 is the instrument that settles it, and Q1's repair is
          correct under both branches, so this does not block.
      (2) Whether the residual post-repair nulls are dominated by STALE. Unknowable before
          Q1-D3 ships; it is what sizes Q1-D4's gate and it is why the gate is a separate
          decision rather than shipped alongside the repair.
      (3) CLOSED, not open. It was "does the frontend carry a status whitelist that CLOSED
          would break". Checked rather than deferred: it does not (P63), and the check turned
          up the strongest single piece of evidence for Q2 (W16, P61, P62) - the dashboard
          already computes the identical predicate as a workaround, and loses it to the
          stale stop.
      Not open, recorded so it is not reopened: ES and NQ are NOT running GC's price_regime
      thresholds (P44), which I raised as a hypothesis and refuted.
```

## Working notes

- TOOLS probe: no Bash, no PowerShell in the tool list. Not a dead shell; an absent one.
  Recorded above. Investigation proceeds by Read/Grep only.

### W1. The ATR provider is LIVE TAPE ONLY, and that is the whole of Q1

`main.py:2451-2455` constructs the single production ATR provider as
`MinuteBarATR(bar_series, sources=(SOURCE_LIVE,), staleness_s=bars_cfg.staleness_seconds)`,
with the comment at `:2447-2448` saying so in words: "LIVE TAPE ONLY (#153)". `SOURCE_LIVE`
is the string `"live"` (`feeds/bars/series.py:25`). **mechanism**

The healed history-replay bars are written with `source=SOURCE_HISTORY` (`feeds/bars/feed.py:322`),
so **the gap-heal can never repair the ATR's view**. It repairs the series for every other
consumer and is invisible to this one. **mechanism**

### W2. `MinuteBarATR.atr_points` has FOUR distinct internal causes for `None` and returns one

Read at `geometry.py:260-292`:

1. `:265` `latest is None` — the series is empty.
2. `:276-277` `if not bars: return None` — no bar in the 4.25 h window carries `source == "live"`.
3. `:281-282` staleness — `now - (bars[-1].epoch + 60) > 180.0`; the 180 is
   `BarsSettings.staleness_seconds` (`feeds/bars/config.py:13`).
4. `:283-289` `atr_from_minute_bars` returns `None`, itself two sub-causes:
   `_trailing_contiguous` returned `[]` (`:217-219`), or the mean was non-finite/non-positive
   (`:196-197`).

All four collapse to a bare `None` at the boundary, and nothing above sees which. Q1's option B
asks whether a signal separating the two populations exists. **It exists, inside this function,
and is discarded three lines later.** **mechanism**

### W3. The arithmetic that explains the overnight block, exactly

- `ATR_PERIOD = 14`, `ATR_BUCKET_MINUTES = 15`, `ATR_MIN_BUCKET_BARS = 12` (`geometry.py:32-37`). **mechanism**
- `atr_from_minute_bars` asks `_trailing_contiguous(..., count=period + 1)` = **15** buckets
  (`geometry.py:217`), and `_trailing_contiguous` requires the newest 15 present buckets to be
  adjacent at 900 s (`geometry.py:169-172`). 15 x 15 min = **225 min = 3.75 h of unbroken
  closed buckets**, not the 3.5 h the brief's table says. **mechanism + analytic**
- The fetch span is `(period + 3) * step` = 17 x 900 = 15,300 s = **4.25 h** (`geometry.py:270`). **mechanism**
- A bucket needs >= 12 of its 15 minute bars or it is dropped entirely
  (`geometry.py:144-145`), and `BarSeries.bars_between` returns only the bars that exist, with
  no gap fill (`feeds/bars/series.py:119-128`). **mechanism**

**Consequence, analytic:** the CME break is 60 min with no live prints. During it, cause 3
(staleness) fires after 180 s. When the tape reopens, the first CLOSED bucket is the one starting
at the reopen; 15 contiguous closed buckets are not available until **3.75 h after the reopen**.
If the break sits in hour 21 UTC, as the brief's measurement of hour 21 having no attempts
implies, the first instant an ATR can exist is about **01:45 UTC**. The brief's measured
591 null of 612 across hours 22 to 01 is 96.6%; the arithmetic predicts nulls for 225 of the
240 wall-clock minutes in that block, 93.8%. **The overnight population is fully explained by
the contiguity requirement and needs no other cause.**

**Second consequence, analytic, and this is the one that reaches the daytime population:** a
single dropped bucket blinds the ATR for **3.75 hours**, because the drop stays inside the
"newest 15 present buckets" window until 15 newer buckets exist. One thin or missing bucket per
day is therefore worth about 3.75/24 = 15.6% of the day. The brief's measured daytime rate of
"near 20% on each of the three products" is the arithmetic signature of roughly one lost bucket
per product per day. It does not require a second mechanism.

### W4. `signal_attempts.atr_points` is a SECOND, independent read

`orchestrator.py:2059` stamps the column with its own `self._atr_points()` call inside
`_record_attempt_safely`; `orchestrator.py:3762` makes a different call for the geometry, and
`:3785-3787` writes that one onto the signal payload as `signal["atr_points"]`. Two provider
reads, separated by the whole signal cycle. **mechanism**

So the column the brief measured is the availability of an ATR **at attempt-recording time**,
and it is not proof that the geometry lacked one. The two agree whenever the cause is the
3.75 h contiguity window (which does not change inside one cycle) and can disagree whenever the
cause is staleness (cause 3), which can flip on a single arriving bar.

### W5. The stored comment on the column asserts something the brief's measurement refutes

`core/booksmart_data_models.py:130-135`: "Recorded here rather than only on emitted signals
because emission is itself conditional on the ATR, so the emitted rows over-represent the
instants where it was present." **mechanism (the text)**. Emission is **not** conditional on the
ATR: `plan_trade_geometry` fails the volatility floor **open** when `atr_points` is None
(`geometry.py:432-438`, and the docstring at `:411-414` says the floor "changes WHICH stop is
chosen and never whether one is"). `EmissionInputs` carries no ATR field at all
(`signals/emission.py:26-53`). The premise in that comment is wrong today.

### W6. `trend_1h` is already load bearing in the DIRECTIVE, in five places

`mech_inputs.py:346` reads it from `ladder['1h']['price_regime']`. In `synthesize_directive`:

- `:420-425` `pt` = `trend_1h` if it is one of `_TREND_LABELS`
  (`DRIFT_UP`/`TRENDING_UP`/`DRIFT_DOWN`/`TRENDING_DOWN`, `:24`), else `trend_30m`, else None.
  **So it already has a defined fallback and a defined absent case.**
- `:427-429` `pt_opposes`, feeding `reversal_candidate` at `:448-453`.
- `:620` and `:641` `reversal_candidate` SUSPENDS the R3 and R8 WAIT rules.
- `:601-603` `r8_trend_carries` suspends R8 on its own.
- `:822-847` `_select_regime` picks `REVERSAL_TOP`/`REVERSAL_BOTTOM` on it and gates
  `CONTINUATION_UP`/`CONTINUATION_DOWN` on `pt not in _TREND_DOWN` / `_TREND_UP`.
- `:968-971` sets the squeeze-watch direction.

**mechanism**, all six. Q3's framing that the synthesizer "consumes it" understates it: `trend_1h`
is the single most connected scalar in the WAIT/regime cascade.

### W7. `EmissionInputs.brief_*` comes from the LLM's parsed brief, not from the directive

`orchestrator.py:1935-1944` fills `brief_bias`, `brief_conviction`, `brief_dimensions_aligned`,
`brief_malformed` and `alt_biases` from `parsed_brief`. **mechanism**. The directive is an input
to the prompt that produces that brief, so `trend_1h` already reaches E3 through the model, by a
path that is real but not deterministic.

### W8. A geometry decline binds on all three products; an emission gate binds only on GC

`_apply_mechanical_geometry` returning `False` sets `signal_type = "NO_SIGNAL"` and
`failed_gate = NO_MECHANICAL_STOP` at four call sites: `orchestrator.py:3577-3582` (the mech
producer), `:3620-3628` (the LLM parser), `:1476-1486` and `:1631-1634` (the two re-plans after a
tier change). None of them consults `self._emission_mode`. **mechanism**

By contrast the emission decision is advisory on ES and NQ. Verified in this run against the
profiles rather than taken from the review: `config/profiles/gc.yaml:22` is
`emission_decision: enforce`, `config/profiles/es-draft.yaml:25` and
`config/profiles/nq-draft.yaml:25` are both `emission_decision: shadow`. **mechanism.** So the
placement of any ATR gate decides whether it reaches two thirds of the products.

Same grep, incidentally: all three profiles carry `archetype_construction: shadow`
(`gc.yaml:23`, `es-draft.yaml:26`, `nq-draft.yaml:26`). **mechanism.** Consistent with the
brief's settled item 4 that the construction observer has accumulated no evidence.

### W9. `trend_1h` and the ATR do NOT share an availability mechanism

`BarReturnsProvider` is constructed with no `sources` argument (`main.py:2434-2439`) and filters
by none (`feeds/bars/returns.py:36-67` reads `latest()`, `coverage()` and `bar_at_or_after()`,
all unfiltered), so it sees the POOLED series including healed history bars. The ATR sees live
only (W1). **mechanism**

Its `None` conditions are also much weaker: latest bar within 180 s, 1 h coverage >= 0.25, an
anchor at or after `floor - 3600`, and a measured span >= 0.75 * 3600 = 2700 s (`returns.py:43-64`,
defaults at `feeds/bars/config.py:13-15`). **mechanism**. Analytic consequence: after a 22:00 UTC
reopen `trend_1h` returns about 45 minutes later, against the ATR's 3.75 hours.

### W10. `price_regime` has FIVE values and the directive conflates two of them

`classify_price_regime` returns `BALANCED`, `DRIFT_UP`, `DRIFT_DOWN`, `TRENDING_UP`,
`TRENDING_DOWN`, or `None` when returns are unavailable
(`indicators/delta/price_regime.py:34-61`). `_TREND_LABELS` is the four directional ones only
(`mech_directive.py:24`), so `BALANCED` falls through the `pt` derivation exactly as `None` does
and both end at `pt = None` when `trend_30m` is also flat (`:420-425`). **mechanism.** The
directive therefore cannot tell "measured flat" from "not measurable".

Ruled OUT, and worth recording so it is not re-raised: I expected the GC-calibrated point
thresholds to be running on ES and NQ, which would have made `trend_1h` near-useless on NQ. They
are not. All three templates set their own ladder, re-measured on their own tape under D289:
`config/templates/gc-default.yaml:113-121`, `es-draft.yaml:122-130`, `nq-draft.yaml:129-137`.
**mechanism**

### W11. The prod attempts row cannot be joined to the directive snapshot

`SignalAttemptModel` has no `cycle_id` and no `panel_id`
(`core/booksmart_data_models.py:101-143`); `StagingSignalAttemptModel` has both
(`:151-186`); `StagingMechDirectiveModel` is keyed on `cycle_id` / `panel_id` / `instrument` and
carries no signal id (`:298-335`). **mechanism**. So `inputs_json.trend_1h` can be joined to a
PROD emission decision only by instrument and time proximity.

`decision_json` is on the prod attempts row and is populated in both `shadow` and `enforce`
(`:127-129`), so anything placed in `_SNAPSHOT_FIELDS` lands on the same row as the outcome with
no migration.

### W12. A stale STOP_HIT is a Telegram message, not only a record

`check_signal_levels` publishes `SignalUpdated(update_type="STOP_HIT")`
(`orchestrator.py:3968-3977`); `main.py:5102` subscribes `on_signal_update`, which calls
`bot.broadcast_signal_update(event)` at `:5044` behind only a market-hours check and the LOW-tier
suppression at `:5042`. A second subscriber, `_persist_signal_event` (`main.py:1597`, subscribed
`:1660`), writes the row that `signals/outcomes.py` computes hit statistics from. **mechanism**

### W13. `SignalStatus.CLOSED` already exists and nothing writes it

`core/types.py:46-50` declares `ACTIVE`, `CONFIRMED`, `INVALIDATED`, `CLOSED`. A grep for the
literal `"CLOSED"` across `src/` returns only that declaration, the unrelated `SessionState`
member at `:74`, and market-holiday `type == "CLOSED"` uses in `news/calendar.py` and
`ai/context_engine.py`. **measured (Grep over `src/`)**. No signal is ever set to `CLOSED`.

### W14. Both existing "closed position" tests are the same predicate, written twice

`_select_active_position` requires `any(... not t.get("hit") ...)`
(`orchestrator.py:1132-1142`), and `_invalidate_opposing_active_signals` skips a prior whose
ladder has no unhit target, with a comment saying a completed trade must not be relabelled
(`:1195-1202`). **mechanism.** Both confirm the brief's settled item 2: a terminal status frees
no position, because "no unhit target" already means closed at both selection sites.

`load_active_signals` drops any payload whose `status != "ACTIVE"` (`signals/repository.py:203`,
and the staging mirror at `:505`). **mechanism**

### W15. The "stale feed" premise is written into the code in TWO places, and both are wrong

Already recorded at W5: `core/booksmart_data_models.py:130-135` says emission "is itself
conditional on the ATR", which `geometry.py:432-438` refutes — the floor fails open and emission
never sees the ATR at all.

A second one, found late: `research/signal_capture.py:286-288`, the docstring of
`atr_candidates`, says "Eight of the 45 rows in the review window carry a null `atr_points`
**because the feed was stale**". **mechanism.** That is the O1 premise the brief retired,
transcribed into a module docstring as settled fact. Neither site is load-bearing on behaviour —
`atr_candidates` correctly returns `()` on a null whatever the cause — but both will be read by
the next agent as evidence. Worth naming in the plan, since the comment rule (D429) sends the
record to the record and this is the opposite: a superseded diagnosis living in `src/`.

### W16. The FRONTEND already implements my Q2 predicate, as a workaround, and says so

Found while checking whether a new status value would break a consumer. It does not, and what is
there instead is much more interesting.

`frontend/src/store/signals.ts:107-109`:

```ts
function allTargetsHit(signal: SignalCard): boolean {
  return signal.targets.length > 0 && signal.targets.every((t) => t.hit);
}
```

**mechanism.** That is Q2-D1 character for character: non-empty ladder, every target hit. It is
consumed by `derivedStatus` at `:116-119`, whose own comment at `:113-114` names the backend
defect in words — "the backend can persist status=ACTIVE after marking all targets hit".

Three things follow, and the second is a live product defect.

1. My predicate is not merely *consistent* with this codebase's conventions. It is the **third**
   existing instance of it (P28, P29 are the other two), and this third one was written
   specifically to work around the backend not applying it. Q2 is moving a workaround back to
   where the fact is known.
2. **The workaround does not hold.** `derivedStatus:117` tests `INVALIDATED` **first** and
   returns early. So today a completed ladder displays HIT until the stale stop fires days later,
   at which point the wire status becomes INVALIDATED and the dashboard **flips a finished winner
   to INVALIDATED**, overriding its own `allTargetsHit` guard. **mechanism**, from `:117-119`
   read against `orchestrator.py:3945-3977`. That is the same defect as the false Telegram
   STOP_HIT (W12), on a second surface.
3. **`CLOSED` needs no frontend change and surfaces nowhere.** `SignalStatus` is an open union,
   `'ACTIVE' | 'WAITING' | 'HIT' | 'INVALIDATED' | string` at `:18`, so no type breaks; and after
   Q2 a completed ladder reaches `:118`, where `allTargetsHit` is true, and returns `'HIT'` before
   the fallthrough at `:119` could ever return `'CLOSED'`. **mechanism.** So the display is
   unchanged and becomes *stable*, because the later flip to INVALIDATED can no longer happen.

---

# 1. Answers

## Q1. What the system should do when the ATR is unavailable

### Decision

**C, then B, with the gate placed at the geometry and keyed on the REASON rather than on the
nullness. Reject A, D, and E as written.** Three parts, in this order:

**Q1-D1. Repair the contiguity rule.** Replace the whole-window contiguity test with a
per-true-range gap skip: walk the aggregated buckets, form one true range per adjacent PAIR, and
count a pair only when `cur.epoch - prev.epoch == step`; take the newest `period` qualifying true
ranges and return `None` when fewer than `period` exist. Delete `_trailing_contiguous`, which is
then dead (replace, do not accumulate).

**Q1-D2. Widen the lookback by exactly one maintenance break**, to
`(period + 3) * step + MAINTENANCE_BREAK_SECONDS` with `MAINTENANCE_BREAK_SECONDS = 3600`. The
invariant this buys is provable and is the reason for the exact number: the largest gap the
average can bridge is `span - (period + 1) * step = 2 * step + B` = 90 minutes of missing
buckets. That is comfortably above the 60-minute CME break and far below a weekend (about 49
hours) or a holiday, so the weekend keeps returning `None` without a calendar, a market-hours
import, or a special case. The ATR module stays pure.

One consequence to state rather than discover: the existing `+ 3` is the design's own tolerance
for missing buckets — 17 slots against a 15-bucket requirement (`geometry.py:270` read against
`:217`), so 16 true ranges are available where 14 are needed. Across the break, `+ B` leaves 17
present slots in two runs, which is 15 true ranges. **So the post-break window tolerates one
further lost bucket where the daytime window tolerates two.** That is deliberate: restoring the
full slack would mean an ATR whose oldest input is over 5.5 hours old, which is a worse trade
than a slightly tighter tolerance for the four hours after a reopen.

**Q1-D3. Return the reason, and store it.** `MinuteBarATR` reports which of its conditions fired,
in a closed vocabulary of four: `NO_SERIES`, `NO_LIVE_BARS`, `STALE`, `THIN`. One nullable text
column on `booksmart_data.signal_attempts` beside `atr_points`, stamped at the same point
(`orchestrator.py:2059`), mirrored on `staging_signal_attempts` exactly as `atr_points` already
is; plus the same string on the signal payload beside `stop_floor_ticks`. NULL reason with a
non-null `atr_points` and a non-null reason with a null `atr_points` are the only two legal
combinations.

**Q1-D4. Then, and only then, gate — on `STALE` alone, at the geometry.** `plan_trade_geometry`
returns `None` when the reason is `STALE`, so `_apply_mechanical_geometry` declines and the
signal becomes `NO_SIGNAL` with its own gate label (a new one beside `NO_MECHANICAL_STOP`, per
the existing convention at `orchestrator.py:198-209` of keeping decline classes distinct). It
does NOT gate on `THIN`, `NO_LIVE_BARS` or `NO_SERIES`, which are cold-start and holiday states
and mean "I do not know the volatility", not "the price I am about to quote is not the price".

**Q1-D5. The overnight population specifically: nothing. It should not be gated and it should not
lose volume.** After D1 and D2 it has an ATR, carried over the break from the pre-break session,
and its stops acquire the 0.5 ATR floor they lack today. Overnight is not stale, was never
stale, and the 35 of 36 overnight signals in the caller's measurement are not evidence of a feed
problem.

### Reasoning

The frame in the option's title is wrong, and the measurement is not the only reason. Reading
`MinuteBarATR.atr_points` (W2) shows the function distinguishes four conditions internally and
throws the distinction away at the return. "Stale tape" is one of the four, and it is the only one
that means what the option's title says. So "fail closed on a stale tape" was never implementable
as written, because at the only place the decision could be taken, staleness is not observable.
That is the whole of Q1-B's question, "does such a signal exist, and where": it exists, at
`geometry.py:262-289`, and it is discarded three lines later.

The overnight block then falls out of the code without needing the database. 15 contiguous closed
buckets is 3.75 hours; the fetch window is 4.25 hours; the CME break is one hour with no live
prints. A reopen at 22:00 UTC therefore cannot produce an ATR before 01:45 UTC. The caller's
measured hour-by-hour table reads 100 / 100 / 100 / 87 / 8 for hours 22, 23, 00, 01, 02, against
the 100 / 100 / 100 / 75 / 0 that this arithmetic predicts. That is not a correlation; it is the
same number derived two ways.

The daytime block then needs no second mechanism either, and this is the part I would defend
hardest. `aggregate_minute_bars` drops any 15-minute bucket carrying fewer than 12 minute bars
(`geometry.py:144-145`), and a dropped bucket stays inside the "newest 15 present buckets" window
until 15 newer buckets exist — that is **3.75 hours of null ATR from one lost bucket**. One lost
bucket per product per day is 15.6% of the day. The caller measured "near 20% on each of the
three products". The daytime population is the arithmetic signature of about one lost bucket a
day, and the two clean days at 1.2% are two days that lost none. I cannot confirm this without a
shell and I am not claiming it as measured. What matters for the design is that **the repair is
correct under both branches of that OPEN**: if the daytime cause is lost buckets, gap-skipping
absorbs it, because 21 buckets of span yield up to 20 true ranges against a requirement of 14, so
six lost buckets are tolerated instead of one being fatal; if the daytime cause is staleness, the
repair does not touch it and Q1-D4's gate correctly fires on it. **And Q1-D3 produces the
measurement that closes the OPEN**, which nothing else on the table does.

The gate goes at the geometry rather than at emission for a reason that is not stylistic. ES and
NQ run the emission decision in `shadow`, so an emission gate is inert on two of three products
and would have changed nothing on 23 of the week's 27 ES and NQ signals. `_apply_mechanical_geometry`
reads no mode (W8). Placing the gate there is the only placement that binds everywhere.

Sequencing matters more than usual here: the gate is unaffordable before the repair and cheap
after it. Before: 42.4% of emissions and 35 of 36 overnight signals, for a condition that is
mostly the ATR's own definition. After: the residual nulls, which is the honest size of the
staleness problem and is a number nobody has yet.

### Cost, stated honestly

1. **Overnight stops get wider, not just floored.** For the first hours after the reopen the
   average is dominated by pre-break RTH true ranges, and the overnight session is quieter than
   RTH. So the 0.5 ATR floor will drop tight recipe and structure candidates that are in fact
   appropriate for an overnight tape, and more overnight plans will fall back to the 1.5 ATR stop.
   Volume is preserved (the ATR candidate always clears its own floor, `geometry.py:411-414`), but
   risk per contract rises overnight and the LOW-tier cap will be exceeded more often. The cap is
   recorded rather than enforced (D447), so this costs risk and not signals, and the risk manual's
   sizing rule binds on it. **This is the real price of the repair and it must be in the plan.**
   It decays: within 3.75 hours of the reopen the average is purely post-break.
2. **A schema migration on the live path** for the reason column, plus its staging mirror.
3. **The gate costs the lag episodes.** On the caller's week that is 8 of 45 constructed rows.
   Five of the eight are tape winners and none of the five was tradeable at the printed entry, so
   the count lost is smaller than it looks.
4. **A bar-stream staleness gate is a proxy for a trade-stream problem, and buys less than it
   looks.** The class A lag was measured on `bridge.feed_age_seconds` while
   `feed.last_tick_age_seconds` read 0.1 to 0.5 s. The two streams come from one bridge and lagged
   together on 09-04, but nothing forces that. The brief puts the trade-stream half out of scope,
   correctly; the consequence is that Q1-D4 is a partial guard and should be described as one.

### What I rejected, and why

- **A, gate emission on a null ATR.** It is the option as originally written and it is the one
  the measurement kills. It deletes about two fifths of emissions and nearly all overnight
  signals to address a condition that is, on the arithmetic above, mostly the ATR's own contiguity
  rule. It also fails on placement: written at the emission decision it is inert on ES and NQ.
- **D, degrade with a marker.** Rejected on both halves. The fallback basis it asks for is what
  ships today — a recipe or structure stop with the floor failed open — and that is precisely what
  produced the 18-tick GC stops against a 28-to-70-tick floor, and the two dead-on-arrival rows.
  A marker on a bad stop does not make it a good stop. And there is no consumer that would act on
  the marker: nothing downstream of `plan_trade_geometry` branches on stop provenance today.
- **E, gate the geometry consumers and let the signal emit.** Rejected because it describes the
  status quo. The ATR's only consumers inside the plan are the floor and the fallback candidate,
  and withholding both is exactly what `geometry.py:432-438` already does. I have adopted E's
  LOCATION (the geometry) and rejected its content.
- **B on its own, without C.** Attributing the null is necessary and is Q1-D3, but attribution
  alone leaves the overnight block unfixed: those attempts are correctly attributed to `THIN`,
  correctly not gated, and still ship unfloored stops every night. B is the gate's enabler, not
  the fix.
- **Making the ATR read the pooled series instead of live-only.** This is the obvious cheap
  alternative to C and I reject it. `main.py:2447-2448` and the `MinuteBarATR` docstring record
  that live-only was a deliberate choice (#153) because this is the one consumer whose output
  reaches a live stop, and the staleness check at `geometry.py:278-282` exists specifically so a
  heal writing at `now` cannot certify a stale live tape. Pooling would silently reinstate that.
  It would also fix the overnight block for the wrong reason, by using replayed history as if it
  were live tape.
- **Lowering `ATR_MIN_BUCKET_BARS` from 12.** Cheap and tempting, and it addresses the daytime
  population if lost buckets are the cause. Rejected because the 12 is calibrated (measured over
  3 days of live tape, `geometry.py:34-37`) and because it does nothing at all for the overnight
  block, which is the one that decides the volume answer.
- **Logging the reason instead of storing it.** Rejected. The population that has to be
  characterised is every attempt, including non-directional outcomes; container logs on this host
  return stale captures past a few hundred lines and cannot be joined to an outcome.

---

## Q2. What "terminal at T3" is, as a predicate

### Decision

**Q2-D1. The predicate.** A signal is terminal when its target ladder is non-empty and no target
in it remains unhit:

> `targets` is a non-empty list **and** every element of it has a truthy `hit` flag.

Nothing else. Not "index 2 is hit", not "T3 is hit", not a price comparison, not a count.

**Q2-D2. The data it is evaluated on** is the in-memory `_active_signals` payload's own `targets`
list — the same mutable dicts the target loop has just written `hit = True` into. Not a re-derived
price test, not the persisted row, not `signal_events`.

**Q2-D3. The point in the lifecycle** is inside `check_signal_levels`, in the same pass, after the
target loop has finished updating every rung and before the mutation is persisted. Specifically:
after the loop that flips `hit` and publishes `TARGET_HIT`, and before
`_persist_signal_mutation`, so the terminal status and the hit that caused it land in one write
rather than two. It is evaluated on every pass, not only on the pass that sets the last rung, so a
signal rehydrated or mutated into a fully-hit ladder by any path also terminates.

**Q2-D4. The status written is `SignalStatus.CLOSED`**, which already exists at
`core/types.py:49` and which nothing in `src/` currently writes. No new enum member, no new
`UpdateType`, no new event. The pass that terminates a signal has already published its
`TARGET_HIT`; a second event carrying "and that was the last one" is derivable from the payload
and is not worth an event type that every consumer would have to learn.

**Q2-D5. A terminal signal stops being evaluated.** The loop's existing `status != "ACTIVE"` skip
(`orchestrator.py:3944-3945`) then excludes it on the next pass at no cost, and
`load_active_signals` excludes it from rehydration at `repository.py:203`, both by machinery that
already exists.

### Reasoning

**On the predicate's shape.** "Terminal at T3" names the ladder's last rung, and keying on the
last rung is wrong for a reason visible in the code rather than in taste. The ladder is
`TARGET_R_MULTIPLES = (1.0, 2.0, 3.0)` today (`geometry.py:49`), but
`_clamp_targets_to_blocks` and the minimum-T1 floor both move rungs, and the review's own capture
work races ladders of other lengths. A predicate keyed on `index == 2` silently stops working the
first time a ladder is two rungs or four. "No unhit target" is length-agnostic and is already
the codebase's own way of asking this question, twice: `_select_active_position` requires
`any(not t.get("hit"))` to consider a signal live (`orchestrator.py:1132-1142`), and
`_invalidate_opposing_active_signals` skips a prior on the same test (`:1195-1202`). So Q2 is not
introducing a concept. It is applying an existing convention at the third site, which is the one
place it was never applied — and that is exactly why the disagreement between "the selector thinks
this is closed" and "the level checker thinks this is ACTIVE" exists at all.

**On what changes, which is the part the brief asks to be honest about.** The brief's settled
finding is right that a terminal status **frees no position**: the selector already excludes a
full ladder, so the position slot was never held. If that were the whole story the answer would be
"record only". It is not, and this is where I part company with the framing.

`check_signal_levels` evaluates the stop **before** the targets and `continue`s on a stop touch
(`orchestrator.py:3945-3977`). A signal whose ladder completed on Monday is still ACTIVE, so it
is still stop-checked on Tuesday; when price eventually trades back through a stop that is now
far behind the market, that pass sets `status = "INVALIDATED"` and publishes
`SignalUpdated(update_type="STOP_HIT")`. Two subscribers act on that:

1. `main.py:5044` calls `bot.broadcast_signal_update(event)`, gated only by market hours and the
   LOW-tier suppression at `:5042`. **mechanism.** So a trade that paid its full ladder sends the
   trader a stop message, hours or days later, on a position they closed at T3. That is a
   product defect on the phone, not a record defect.
2. `_persist_signal_event` (`main.py:1597`, subscribed `:1660`) writes a `signal_events` row.
   That is the table the outcome arithmetic reads, so the corruption is in the instrument that
   every future review of this system uses.

That second consequence is the one that decides it for me. The 2026-09-05 review measured 9 of
14 T3 payers carrying `status=INVALIDATED`, and the caller's own correction found only 5 of the 9
have clean events. The review had to reconstruct outcomes from bars because the status column
could not be trusted. **Terminality is the fix for the measuring instrument**, and every future
option on this list is judged with that instrument. That is why I would do it first rather than
third.

**There is a third consequence, found late and on a surface I went to for a different reason
(W16), and it is the strongest evidence in this whole answer.** The dashboard already computes
this exact predicate — `signal.targets.length > 0 && signal.targets.every((t) => t.hit)` at
`frontend/src/store/signals.ts:107-109` — as a **workaround**, with a comment at `:113-114`
naming the backend defect: "the backend can persist status=ACTIVE after marking all targets hit".
**mechanism.** And the workaround loses, because `derivedStatus:117` tests `INVALIDATED` first
and returns early: a completed ladder shows HIT until the stale stop fires, then the dashboard
**flips a finished winner to INVALIDATED**. So this is not record-only on the second surface
either. Two independent consumers have each been patched or corrupted by the same missing
predicate, which is the signature of a fact that belongs upstream of both.

It also settles the only sequencing worry I had: `SignalStatus` is an open union at `:18`
(`... | string`), so `CLOSED` breaks no type, and a completed ladder never reaches the fallthrough
at `:119` because `:118` returns `'HIT'` on `allTargetsHit` first. **The frontend needs no change
and its display becomes stable rather than different.**

**On cost of being wrong in each direction.** A false terminal (marking closed something still
live) would stop stop-checking a real position, which is a safety-relevant error. The predicate
cannot produce one: it requires every rung already flipped by the same loop on real touches, and
the flip is the existing hit convention. A false non-terminal is what ships today. So the
asymmetry favours acting.

### Cost

1. **Small and bounded.** One predicate, one status assignment, in one function. No migration:
   `status` is an existing text field, `CLOSED` an existing enum member.
2. **`CLOSED` starts appearing in surfaces that pass status through.** The Telegram formatter
   renders `Status: <value>` for any non-ACTIVE status (`telegram/formatters.py:604-606`), and the
   WebSocket serializer passes any status string through (`websocket/serializers.py:522-534`).
   **mechanism.** Both are correct behaviour; both are a visible product change on a live path.
   **Checked rather than assumed: the dashboard is unaffected** (W16) — its `SignalStatus` is an
   open union and its `derivedStatus` returns `'HIT'` for a completed ladder before any
   fallthrough could surface `'CLOSED'`. The Telegram line is the only place a trader would see
   the new word, and only on a signal card re-rendered after completion.
3. **The historical rows are not repaired by it.** Signals already sitting at INVALIDATED with a
   completed ladder stay that way. Forward-only. A backfill is a separate decision and I would
   not take it here: the review already has the bar-derived outcomes it needs, and rewriting
   historical status rows destroys the evidence that this defect existed.
4. **One behaviour genuinely stops:** a stop-out is no longer published for a completed trade.
   That is the point, but it does mean the `signal_events` series changes shape from the day it
   ships, so any analysis spanning the boundary must be split at it.

### What I rejected, and why

- **"Terminal at T3" keyed on the last index or on the T3 price.** Rejected per Q2-D1: the ladder
  length is not a constant and the rung prices are moved by two shipped mechanisms, so an
  index-keyed or price-keyed predicate is wrong the first time either fires.
- **A new `SignalStatus.COMPLETED` / `TERMINAL` member.** Rejected. `CLOSED` is declared, unused,
  and means exactly this. Adding a synonym next to an unused member is accumulation.
- **A new `UpdateType.LADDER_COMPLETE` event.** Rejected as unearned: no consumer needs it that
  cannot read the payload, and every event type is a new branch in the bot and the serializer.
- **Evaluating terminality at persistence time, or in a separate sweep.** Rejected. A sweep is a
  second concern with its own scheduling and its own failure mode, and it would let a stop check
  run against a completed ladder in the window between. The predicate is free at the site that
  already holds the data.
- **Suppressing the stale STOP_HIT at the broadcast site instead** (that is, leaving status alone
  and teaching the bot not to send). Rejected: it fixes the phone and leaves `signal_events`
  corrupted, which is the half that matters more, and it puts trade-lifecycle knowledge in the
  delivery layer.
- **Doing nothing, on the settled finding that no position is freed.** Rejected on the evidence
  above: it is not record-only, and even the record half is load-bearing because the record is the
  instrument.

---

## Q3. Where `trend_1h` enters the emission score

### Decision

**Q3-D1. Nowhere. Not as an input, not as a gate, not as a tiebreak, and not with any weight.**
The emission score is unchanged. This is the one of the three where my answer is "do not do the
thing as asked", and I want it recorded as a minority-capable position rather than a hedge.

**Q3-D2. It enters `EmissionInputs` as a RECORDED field carrying zero weight**, added to
`_SNAPSHOT_FIELDS` so it rides `decision_json` onto the prod attempts row. `evaluate_emission`
never reads it. No migration, no new column, per the brief's settled item 3.

**Q3-D3. Record the raw five-valued label, plus `trend_30m`, not the derived `pt`.**
`price_regime` returns `BALANCED`, `DRIFT_UP`, `DRIFT_DOWN`, `TRENDING_UP`, `TRENDING_DOWN` or
`None`; `_TREND_LABELS` is the four directional ones, so `BALANCED` and `None` both collapse to
`pt = None` in the directive (W10). Storing `pt` would therefore destroy, at the moment of
recording, precisely the distinction any later calibration needs — measured-flat against
not-measurable. Storing both raw labels makes `pt` exactly reconstructible and keeps the
distinction.

**Q3-D4. Absence is recorded as null and costs nothing**, because the field carries no weight.
That property is the reason this shape is safe and the gate shape is not: a gate has to decide
what an absent trend means, and there is no defensible answer to that today.

**Q3-D5. It does NOT interact with Q1**, and the brief's suspicion that it might is the one place
I would push back on the question itself. The two unavailability problems look alike and share no
mechanism (W9). The ATR reads live-sourced bars only and needs 15 contiguous closed 15-minute
buckets; `BarReturnsProvider` reads the pooled series with no source filter and needs a 180 s
recency, 0.25 coverage and a 2,700 s span. Analytic consequence: after a 22:00 UTC reopen,
`trend_1h` is available in roughly 45 minutes while the ATR is not available for 3.75 hours. They
are null on overlapping but different populations, and a design that treats "unavailable" as one
condition will get the overnight block wrong twice.

### Reasoning

**The decisive fact is that `trend_1h` already reaches the emission score, twice, by two paths
that are not recorded.** It is the most connected scalar in the directive cascade: `pt` derives
from it first (`mech_directive.py:420-425`), `pt_opposes` is built on `pt` (`:427-429`),
`reversal_candidate` on both (`:448-453`), R3 suspends on it (`:620`), R8 both suspends and
carries on it (`:601-603`, `:641`), `_select_regime` consults it (`:822-847`), and the
squeeze-watch branch reads it (`:968-971`). **mechanism.** That directive is what produces the
mechanical signal whose gates and tier the emission decision then scores; and the same directive
is an input to the prompt that produces the parsed brief, from which `brief_bias`,
`brief_conviction`, `brief_dimensions_aligned` and `alt_biases` are read at
`orchestrator.py:1935-1944`. **mechanism.** So E3's brief-derived terms already carry `trend_1h`
through the model, non-deterministically, and the gates already carry it deterministically.

Adding an explicit additive term makes it three counts of one fact, with a total weight nobody
can state. That is not a stylistic objection: `E1 + E3 + E4 + P1 + P2 + TRANSITION_ALIGN` is a
sum of components assumed to carry separate evidence (`emission.py:460`), and a term correlated
with two of the others by construction breaks the assumption the floor at 2.5 and the bands at
4.0 and 6.5 were set under.

**The weight cannot be derived, and this is the second decisive point.** The brief asks for the
weight and how it was derived "given there is little out-of-sample history". The honest answer is
that there is not *little* history for this — there is **none**, in the sense that matters.
`trend_1h` appears on no attempt row today (settled item 3), so no join exists anywhere between
the trend label at decision time and the outcome of that decision. Any number I wrote here would
be invented and then shipped onto the live emission path of GC, which is the one product running
`enforce`. Compare the only precedent in the file: `TRANSITION_ALIGN` is ±1.0 and its own comment
says it is "deliberately small" because it "rides on top of E1 and E3, which carry the real
evidence weight" (`emission.py:450-458`) — that is a judgement made *relative to components that
were themselves set against outcomes*. There is no such anchor for `trend_1h`.

**So the useful move is to build the anchor, which is Q3-D2, and it is cheap.** A recorded field
with zero weight puts the label on the same row as the outcome, which is the exact join that
cannot be had any other way: prod `signal_attempts` carries no `cycle_id` and no `panel_id`
(`core/booksmart_data_models.py:101-143`), while `staging_mech_directives` is keyed on
`cycle_id`/`panel_id`/`instrument` and carries no signal id (`:298-335`), so the directive
snapshot can be joined to a prod emission decision only by instrument and time proximity.
**mechanism.** `decision_json` is populated on the prod row in both `shadow` and `enforce`
(`:127-129`), so recording covers all three products immediately, including the two whose
emission decision is advisory.

**This is the same instrument-first move as Q1-D3 and Q2**, and it is why I would not do the
score half at all rather than doing a weak version of it. Three of the review's open questions
reduce to "the row does not carry the field the question is about". Fixing that is the work with
the highest ratio of future answers to present risk, and it carries no risk at all here.

### Cost

1. **Two nullable strings on `decision_json` per attempt.** No migration, no new column, no
   behaviour change, no change to any score.
2. **The question is deferred, not answered**, by however long it takes for a population to
   accumulate. That is the real cost and it should be stated plainly to the operator: this
   answer says the score does not change now and may change later on evidence.
3. **A small risk of the field being read as authoritative before it is calibrated.** Worth one
   line at the definition saying it is recorded and unweighted, per the comment rule, since a
   field in `EmissionInputs` that nothing reads looks like a defect to the next reader.

### What I rejected, and why

- **`trend_1h` as an additive score component with a small weight (±0.5, ±1.0).** The most
  tempting option and the one I expect the other leg to take. Rejected because the number is
  invented, because the term is correlated with E3 and with the gates by construction, and
  because it would ship to GC in `enforce` with no way to measure whether it helped. If the
  operator wants movement now rather than later, this is the option to argue about, and my
  position is that it should be tried in `shadow` on ES and NQ first with the score recorded both
  ways — which is a thing the recording decision makes possible and nothing else does.
- **`trend_1h` as a hard gate (suppress a signal opposing the 1 h trend).** Rejected on
  mechanism: that rule already exists, twice, as `pt_opposes` feeding `reversal_candidate` and as
  the R3 and R8 suspensions. A second copy in a second module is a duplicate rule whose two
  copies will diverge, and its population is not independent of the first copy's, so it would
  fire hardest exactly where the directive had already acted.
- **`trend_1h` as a tiebreak at the 4.0 and 6.5 band edges.** Rejected. A tiebreak is a gate with
  a smaller domain, so it inherits the double-count, and it adds a discontinuity at the band edge
  that is harder to reason about than an additive term. There is also no measured basis for
  deciding which side of 4.0 a trend-aligned signal belongs on.
- **A dedicated `trend_1h` column on `signal_attempts`.** Rejected: `_SNAPSHOT_FIELDS` reaches
  the same row with no migration, and the brief's settled item 3 already rules it out. (Note the
  deliberate asymmetry with Q1-D3, which *does* take a column: that one must be stamped at
  attempt-recording time for every attempt including the non-directional ones, and must not be
  co-sampled with the emission decision, or the population it exists to characterise is biased by
  the very selection it is measuring.)
- **Joining `staging_mech_directives.inputs_json` instead of recording.** Rejected on the missing
  key above, and because staging is a separate write path that is not guaranteed populated for
  every prod attempt.
- **The council's original "confirm coverage and wait for history".** Rejected, and the brief is
  right to have superseded it: waiting accumulates nothing while nothing is recording. Q3-D2 is
  what turns waiting into accumulating.

---

## Which of the three should be done, and in what order

**All three, but O7 only in its recording half, and the order should be reversed from the
council's.**

**O2 first.** It is the smallest, it touches one function, it has no migration, and it repairs
the measuring instrument that the other two are judged with. Shipping O1 before it means
measuring O1's effect with a `signal_events` series known to carry false stop-outs.

**O7's recording half second**, alongside Q1-D3's reason column — they are the same kind of
change (put the field on the row) and land naturally together.

**O1 third**, because it is the only one of the three that changes stops on a live path, it needs
a migration, and its gate is unaffordable until the repair has shrunk the null population and the
reason column has sized what is left. Its own internal order is fixed and must not be taken
apart: repair, then attribute, then gate, with the gate a separate decision taken on the
attribution data rather than shipped blind alongside it.

**O7's score half should not be done at all right now**, per Q3-D1.

---

# 2. Premises

Every factual claim the answers above lean on, with its label and the evidence behind it. The
labels are the brief's, plus `analytic` for reasoning it explicitly permits where a tool is
absent. **This leg had no shell** (see TOOLS), so no row here is `measured` in the
run-a-command-against-the-database sense except where it says `measured (Grep)`, which is a
ripgrep the Grep tool did execute. Rows labelled `caller` are the brief's own measurements,
taken under its "settled against the caller's measurement" clause and not restated as mine.

## 2.1 The ATR path

| # | claim | label | evidence |
| --- | --- | --- | --- |
| P1 | The production ATR provider reads LIVE-sourced bars only | mechanism | `main.py:2451-2455` constructs `MinuteBarATR(bar_series, sources=(SOURCE_LIVE,), staleness_s=...)`; the comment at `:2446-2448` states the intent, "LIVE TAPE ONLY (#153)" |
| P2 | Gap-healed bars are written with `SOURCE_HISTORY`, so a heal can never repair the ATR | mechanism | `feeds/bars/feed.py:322` writes the healed bar with `SOURCE_HISTORY`; `feeds/bars/series.py` defines `SOURCE_LIVE = "live"`, `SOURCE_HISTORY = "history"` |
| P3 | `MinuteBarATR.atr_points` distinguishes four `None` conditions internally and returns a bare `None` for all four | mechanism | `geometry.py:265` empty series; `:276-277` no live bar in window; `:281-282` staleness; `:283-289` `atr_from_minute_bars` returned `None` |
| P4 | The staleness test is `now - (newest.epoch + 60) > staleness_s`, default 180 s | mechanism | `geometry.py:278-282`; `feeds/bars/config.py:13` `staleness_seconds: float = 180.0`, env-overridable under the `BARS_` prefix (`:20`) |
| P5 | The ATR needs 15 buckets **contiguous** at 15 minutes, inside a 4.25 h fetch span | mechanism | `geometry.py:217` `count=period + 1`; `:158-173` `_trailing_contiguous`; `:270` `span = (period + 3) * step` |
| P6 | `ATR_PERIOD = 14`, `ATR_BUCKET_MINUTES = 15`, `ATR_MIN_BUCKET_BARS = 12`, `ATR_STOP_MULTIPLE = 1.5`, `ATR_STOP_FLOOR_MULTIPLE = 0.5` | mechanism | `geometry.py:29-49` |
| P7 | A 15-minute bucket holding fewer than 12 minute bars is dropped from the series entirely | mechanism | `geometry.py:144-145` |
| P8 | The stop floor FAILS OPEN on an absent ATR: emission is not gated on it and the pre-floor stop stands | mechanism | `geometry.py:432-438`, and the docstring at `:411-414`, "changes WHICH stop is chosen and never whether one is" |
| P9 | `_trailing_contiguous` exists specifically to keep a session gap out of the average | mechanism | `geometry.py:158-173`, its own docstring names the daily break and the weekend |
| P10 | The stored comment claiming "emission is itself conditional on the ATR" is false | mechanism | `core/booksmart_data_models.py:130-135` makes the claim; P8 refutes it |
| P11 | A second module records the retired "stale feed" premise as settled fact | mechanism | `research/signal_capture.py:286-288`, "because the feed was stale" |
| P12 | 15 contiguous closed 15-minute buckets is 3.75 hours, not "about 3.5" | analytic | arithmetic on P5 and P6: `(14 + 1) * 15 min` |
| P13 | After a 22:00 UTC reopen the earliest possible ATR is about 01:45 UTC | analytic | P12 plus a 21:00-22:00 UTC break with no live prints |
| P14 | The contiguity rule alone predicts about 225 of 240 null wall-clock minutes over hours 22-01 (93.8%), against the caller's measured 96.6% | analytic | P13; predicted per-hour 100/100/100/75/0 for hours 22, 23, 00, 01, 02 against the caller's measured 100.0/100.0/100.0/87.0/8.0 |
| P15 | One dropped bucket blinds the ATR for 3.75 hours, because the hole stays inside the newest-15 window until 15 newer buckets exist | analytic | P5 and P7 |
| P16 | About one lost bucket per product per day would produce roughly 15.6% daytime nulls | analytic | P15 as a fraction of 24 h; offered as the arithmetic signature of the caller's measured "near 20%", NOT as a measurement |
| P17 | Under gap-skipping with `span = (period + 3) * step + 3600`, the largest bridgeable hole is 90 minutes of missing buckets, and the post-break window tolerates one further lost bucket where the daytime window tolerates two | analytic | `span - (period + 1) * step = 315 - 225 = 90`; slot counting on P5, P6 |
| P18 | A weekend gap is far outside that bound | analytic | Friday close to Sunday reopen is about 49 hours against a 90-minute bound |
| P19 | `atr_points` is stamped onto the attempts row by a SECOND, independent provider read, separate from the geometry's | mechanism | `orchestrator.py:2056-2059` calls `self._atr_points()` inside `_record_attempt_safely`; the geometry's own read is at `:3755-3794` via `plan.atr_points` |
| P20 | `signal_attempts.atr_points` and `staging_signal_attempts.atr_points` both exist today | mechanism | `core/booksmart_data_models.py:136` and `:185` |

## 2.2 Where a gate would bind

| # | claim | label | evidence |
| --- | --- | --- | --- |
| P21 | GC runs `emission_decision: enforce`; ES and NQ run `shadow` | mechanism | `config/profiles/gc.yaml:22`, `es-draft.yaml:25`, `nq-draft.yaml:25` |
| P22 | All three products run `archetype_construction: shadow` | mechanism | `config/profiles/gc.yaml:23`, `es-draft.yaml:26`, `nq-draft.yaml:26` |
| P23 | A geometry decline sets `signal_type = "NO_SIGNAL"` with a gate label, at four call sites, none of which consults the emission mode | mechanism | `orchestrator.py:3577-3582`, `:3620-3628`, `:1476-1486`, `:1631-1634` |
| P24 | Decline classes are kept as distinct named gate labels | mechanism | `orchestrator.py:198-209` |
| P25 | Therefore a gate at the geometry binds on all three products and a gate at the emission decision binds only on GC | analytic | P21 with P23 |

## 2.3 The signal lifecycle

| # | claim | label | evidence |
| --- | --- | --- | --- |
| P26 | `check_signal_levels` tests the stop first and `continue`s, then runs the target loop; nothing sets a terminal status when the ladder completes | mechanism | `orchestrator.py:3915-4017`, stop branch `:3945-3977` |
| P27 | The loop already skips any signal whose status is not ACTIVE | mechanism | `orchestrator.py:3944-3945` |
| P28 | `_select_active_position` requires at least one unhit target, so a full ladder already frees the slot | mechanism | `orchestrator.py:1132-1142` |
| P29 | `_invalidate_opposing_active_signals` applies the same "no unhit target" exclusion, with a comment that a completed trade must not be relabelled | mechanism | `orchestrator.py:1195-1202` |
| P30 | A STOP_HIT event reaches Telegram, not only the database | mechanism | `main.py:5102` subscribes `on_signal_update`; `:5036-5044` calls `bot.broadcast_signal_update(event)` behind a market-hours check and the LOW-tier suppression at `:5042` |
| P31 | The same event writes a `signal_events` row, which is what outcome arithmetic reads | mechanism | `main.py:1597` `_persist_signal_event`, subscribed at `:1660` |
| P32 | `SignalStatus.CLOSED` is declared and nothing in `src/` ever writes it | mechanism + measured (Grep) | declared `core/types.py:46-50`; a Grep for `"CLOSED"` across `src/` returns only that declaration, the unrelated `SessionState` member at `:74`, and market-holiday `type == "CLOSED"` uses in `news/calendar.py` and `ai/context_engine.py` |
| P33 | Rehydration drops any payload whose status is not ACTIVE | mechanism | `signals/repository.py:203`, staging mirror `:505` |
| P34 | A non-ACTIVE status becomes visible to the trader and to the dashboard | mechanism | `telegram/formatters.py:604-606` renders `Status: <value>` for any non-ACTIVE status; `websocket/serializers.py:522-534` passes any status string through |
| P35 | The shipped ladder is three rungs at 1R, 2R, 3R | mechanism | `geometry.py:49` `TARGET_R_MULTIPLES = (1.0, 2.0, 3.0)` |
| P35a | Rung prices are moved off their nominal multiple after construction, by a T1 minimum-distance floor in `_target_prices` and by `_clamp_targets_to_blocks` snapping a rung onto a heatmap block | **second-hand**, not verified at source | asserted in the module docstring of `research/signal_capture.py:11-15`; I read that docstring, not the two functions it names. Q2-D1 does not depend on it: P28 and P29 carry the argument for a length-agnostic predicate on their own |
| P61 | The dashboard already computes the Q2-D1 predicate exactly, as a workaround, and its comment names the backend defect | mechanism | `frontend/src/store/signals.ts:107-109` `targets.length > 0 && targets.every((t) => t.hit)`; comment at `:113-114`, "the backend can persist status=ACTIVE after marking all targets hit" |
| P62 | That workaround loses to a later stale stop, so the dashboard flips a completed winner to INVALIDATED | mechanism | `frontend/src/store/signals.ts:117` returns `'INVALIDATED'` before the `allTargetsHit` test at `:118`, against the stop branch at `orchestrator.py:3945-3977` |
| P63 | Writing `CLOSED` requires no frontend change and surfaces nowhere in the dashboard | mechanism | `frontend/src/store/signals.ts:18` types `SignalStatus` as an open union ending `| string`; `:118` returns `'HIT'` on `allTargetsHit` before the fallthrough at `:119` |

## 2.4 `trend_1h` and the emission score

| # | claim | label | evidence |
| --- | --- | --- | --- |
| P36 | `EmissionInputs` carries no `trend_1h` and no ATR field | mechanism | `emission.py:26-53` |
| P37 | `_SNAPSHOT_FIELDS` is 12 names and is what reaches `decision_json` | mechanism | `emission.py:59-72` |
| P38 | The score is `E1 + E3 + E4 + P1 + P2 + TRANSITION_ALIGN`, floor 2.5, bands 4.0 and 6.5 | mechanism | `emission.py:460` and the `EmissionParams` defaults |
| P39 | `TRANSITION_ALIGN` is ±1.0 and is documented as deliberately small because it rides on E1 and E3, "which carry the real evidence weight" | mechanism | `emission.py:450-458` |
| P40 | `brief_bias`, `brief_conviction`, `brief_dimensions_aligned`, `brief_malformed` and `alt_biases` are read from the parsed LLM brief, not from the directive | mechanism | `orchestrator.py:1935-1944` |
| P41 | `trend_1h` is load-bearing at seven places in the directive cascade | mechanism | `mech_inputs.py:346` supplies it; `mech_directive.py:420-425` `pt`, `:427-429` `pt_opposes`, `:448-453` `reversal_candidate`, `:620` R3 suspension, `:601-603` and `:641` R8, `:822-847` `_select_regime`, `:968-971` squeeze watch |
| P42 | `_TREND_LABELS` is the four directional labels only, so `BALANCED` and `None` both collapse to `pt = None` | mechanism | `mech_directive.py:24` with `:420-425` |
| P43 | `classify_price_regime` returns five labels or `None` | mechanism | `indicators/delta/price_regime.py:34-61` |
| P44 | All three products configure their own `price_regime` thresholds; ES and NQ are NOT running GC's | mechanism | `config/templates/gc-default.yaml:113-121`, `es-draft.yaml:122-130`, `nq-draft.yaml:129-137` |
| P45 | `BarReturnsProvider` reads the POOLED series with no source filter | mechanism | constructed without `sources` at `main.py:2434-2439`; `feeds/bars/returns.py:36-67` uses `latest()`, `coverage()`, `bar_at_or_after()` unfiltered |
| P46 | Its guards are a 180 s recency, coverage >= 0.25 and a measured span >= 0.75 of the window, so a 1 h window needs 2,700 s of span | mechanism | `feeds/bars/returns.py:43-64`; `feeds/bars/config.py:13-15` (`staleness_seconds` 180.0, `min_coverage` 0.25, `returns_span_floor` 0.75) |
| P47 | `trend_1h` and the ATR therefore have different availability mechanisms and different post-reopen recovery times, roughly 45 minutes against 3.75 hours | analytic | P1 and P5 against P45 and P46 |
| P48 | Prod `signal_attempts` carries no `cycle_id` or `panel_id`, and `staging_mech_directives` carries no signal id, so the directive snapshot cannot be joined to a prod emission decision except by instrument and time | mechanism | `core/booksmart_data_models.py:101-143`, `:151-186`, `:298-335` |
| P49 | `decision_json` is written on the prod attempts row in both `shadow` and `enforce` | mechanism | `core/booksmart_data_models.py:127-129` |

## 2.5 Taken from the caller, not measured by me

Every row here is from the brief or from `tasks/signal-options-2026-09-06.md` §3, which the brief
names as its working. I had no database access. These are the caller's `measured` and `observed`
rows and I have neither reproduced nor challenged them except where §3 below says so.

| # | claim | label |
| --- | --- | --- |
| P50 | 1,203 of 3,659 attempts since migration 0041 carry no `atr_points`, 32.9% | caller, measured |
| P51 | Hours 22 through 01 UTC: 591 null of 612. Hour 21 has no attempts, being the CME break | caller, measured |
| P52 | The per-hour null rate runs 100.0 / 100.0 / 100.0 / 87.0 / 8.0 for hours 22, 23, 00, 01, 02 | caller, measured |
| P53 | Daytime hours 02 through 20 run near 20% null on each of the three products | caller, measured |
| P54 | Two consecutive days sit at 1.2% while every other day runs 20.6 to 36.3, on a flat denominator | caller, measured |
| P55 | 64 of the window's 151 emitted signals (42.4%) came from an attempt with no ATR, and 35 of the 36 overnight signals did | caller, measured |
| P56 | Null-ATR attempts emit at a slightly higher rate than attempts with an ATR, in both windows | caller, observed |
| P57 | 8 of the 45 constructed rows in the review window carry a null `atr_points` and a null `stop_floor_ticks` | caller, measured |
| P58 | GC's floor ran 28 to 70 ticks where present, against 18-tick stops where absent, and the two dead-on-arrival rows are the two 18-tick rows | caller, measured |
| P59 | 9 of the 14 T3 payers carry `status = INVALIDATED`, and only 5 of those 9 have clean events | caller, measured |
| P60 | The class A lag was measured on `bridge.feed_age_seconds` while `feed.last_tick_age_seconds` read 0.1 to 0.5 s, so the bar-stream and trade-stream problems are distinct | caller, measured |

---

# 3. Disagreements with the brief

Four, of which two are load-bearing on the answers above. I have taken every one of the caller's
database measurements as settled; what I dispute in two places is an **inference** drawn from
them, and in two places a **number read off the code**, which the brief explicitly invited me to
check.

## D-1. "The two clean days rule out a purely structural explanation" — disagree, and this one changes Q1

The brief's premise section says the daytime cause is OPEN and that "the two clean days rule out
a purely structural explanation for it". They do not. They rule out a **time-invariant** one.

The mechanism at P15 is structural and data-dependent at the same time: `aggregate_minute_bars`
drops any 15-minute bucket holding fewer than 12 minute bars (P7), and one dropped bucket then
blinds the ATR for 3.75 hours because the hole sits inside the newest-15 window until 15 newer
buckets exist. Whether a bucket is dropped on a given day depends on whether the minute-bar
stream lost three minutes in a quarter hour that day. **A day that loses no bucket is clean under
exactly this structural rule.** So two clean days on a flat denominator are not evidence against
the structural explanation; they are what it predicts on a good pair of days.

This matters because the brief's inference points at a second, unknown cause and therefore at a
gate; the correct inference points at the contiguity window and therefore at a repair. It is the
single place where I would most want the operator to see the two legs disagree, if the other leg
took the brief's reading.

I am not claiming the daytime cause is settled. P16 is `analytic` and stays OPEN. What I am
claiming is that the argument offered for keeping it open is not valid, and that the repair is
correct under both branches (Q1 reasoning).

## D-2. "A terminal status frees no position" — the fact is right, the implication is not, and this changes Q2

The fact is correct and I confirmed it independently: `_select_active_position` requires an unhit
target (P28) and `_invalidate_opposing_active_signals` applies the same exclusion (P29). No
position is freed.

The brief then invites the answer "it changes only the record", and that is where I part company.
A signal left ACTIVE with a completed ladder is still stop-checked on every pass (P26, P27), and
the stop branch publishes `SignalUpdated(update_type="STOP_HIT")`, which reaches
`bot.broadcast_signal_update` (P30) and `_persist_signal_event` (P31). So the two consequences
are a **stop message on the trader's phone for a trade that paid its full ladder**, and a
**corrupted `signal_events` series**, which is the instrument every review of this system is
computed from. Neither is a record-keeping nicety.

The caller's own correction supplies the corroboration: 9 of 14 T3 payers sit at INVALIDATED and
only 5 have clean events (P59). The review had to rebuild outcomes from bars because this column
could not be trusted.

**And a third consequence I did not expect to find** (W16): the dashboard already computes this
predicate as a workaround (P61) and its comment names the backend defect, but the workaround is
overridden by the later stale stop (P62), so **the dashboard flips a completed winner to
INVALIDATED days after the fact**. Three surfaces are affected, not one, and one of them has
already been patched around. "Record only" is not a defensible reading of that.

## D-3. "The horizon is about 3.5 hours" — it is 3.75, and the row runs two different numbers together

The brief labelled this row "mechanism, verify it yourself", so this is the verification.

`geometry.py:217` asks `_trailing_contiguous` for `count = period + 1` = **15** buckets, and
`:270` fetches `span = (period + 3) * step` = **17** buckets' worth of minutes. Those are two
different quantities and the row states the second while describing the first. The contiguous
requirement is 15 x 15 min = **3.75 hours**; the fetch window is 4.25 hours; the tolerance
between them is 2 missing buckets.

The 15 minutes matters more than it sounds. The whole overnight argument is a boundary
prediction, and 3.75 puts the first possible ATR after a 22:00 UTC reopen at 01:45, which is what
makes the caller's measured hour-01 figure of 87.0% null a match (a 75% prediction against a
100/100/100 wall in the three hours before it) rather than a rough agreement. At 3.5 hours the
boundary would be 01:30 and the prediction for hour 01 would be 50%.

## D-4. "'Unavailable' is the same shape of problem" (Q3's closing clause) — disagree

The brief asks whether `trend_1h`'s absence interacts with Q1's answer "since 'unavailable' is
the same shape of problem". It is not the same shape, and treating it as one would get the
overnight block wrong a second time.

The ATR reads live-sourced bars only and needs 15 contiguous closed 15-minute buckets (P1, P5).
`BarReturnsProvider` reads the pooled series with no source filter (P45) and needs only a 180 s
recency, 0.25 coverage and 2,700 s of span (P46). Analytic consequence: after a reopen,
`trend_1h` recovers in roughly 45 minutes and the ATR in 3.75 hours (P47). They are null on
overlapping but genuinely different populations, and healed history bars repair one and can never
repair the other (P2).

## Not disagreements, recorded so the adjudicator can see they were checked

- **Settled item 1** (O1 is two jobs, only the ATR half in scope): agreed, and I have carried the
  consequence into the cost list — a bar-stream staleness gate is a proxy for a trade-stream
  problem and should be described as a partial guard rather than as the fix for class A.
- **Settled item 3** (no new column for `trend_1h`): agreed and adopted. One line-number note per
  the repo's own "anchor on the identifier" rule: the brief cites `emission.py:56-72` for
  `_SNAPSHOT_FIELDS`; I read it at `:59-72`. Same symbol, no substantive difference.
- **Settled item 3's framing**, "what cannot see it is the emission score", presupposes the score
  ought to see it. I reject the presupposition rather than the fact (Q3-D1). Flagging it here so
  it is not mistaken for a disagreement about mechanism, which it is not.
- **Settled item 4** (construction observer dead, live `_recipe_stops` half load-bearing):
  agreed, and independently corroborated by `archetype_construction: shadow` on all three
  profiles (P22).
- **The throttle keeps the first print of each exchange second**: I did not re-verify this and did
  not need to; nothing in my answers depends on it.

---

# 4. What would change my answer

One line per decision. Each names the single observation that would flip it.

| decision | what would change it |
| --- | --- |
| **Q1-D1** repair by gap-skipping | A measurement showing the residual daytime nulls are dominated by `STALE` rather than `THIN` — then the window is not the problem and repairing it buys little. Q1-D3 produces exactly this measurement, which is why it must ship before the gate. |
| **Q1-D2** widen by exactly one break | Evidence that the post-break tolerance of one lost bucket is too tight in practice, that is, a materially higher null rate in the four hours after a reopen than in the daytime once D1 has shipped. Then widen `MAINTENANCE_BREAK_SECONDS` toward 4,500 s, which restores the full two-bucket slack and still cannot bridge a weekend. |
| **Q1-D3** store the reason as a column | If a column on the live attempts path is refused, I would take it on the signal payload alone and accept that non-directional attempts go unmeasured — but that biases the population by the very selection it exists to characterise, so I would say so loudly rather than treat it as equivalent. |
| **Q1-D4** gate on `STALE` at the geometry | Two things, either alone. If the reason data shows `STALE` is rare enough to be immaterial, drop the gate and keep the attribution. If a trade-stream staleness signal becomes available at decision time, gate on that instead, because it is the real quantity and the bar stream is a proxy for it (P60). |
| **Q1-D5** do not gate the overnight block | Measured evidence that overnight signals underperform *after* the floor is applied. Today the overnight block is unfloored, so its record cannot answer this; the repair is what makes the question askable. |
| **Q2-D1** predicate is "no unhit target" | A ladder semantics I have not seen, where a rung can be legitimately skipped rather than hit — then "no unhit target" would never become true and the predicate would have to be "last rung hit or stop". I looked and found no such path, but I could not run the code. |
| **Q2-D3** evaluate inside `check_signal_levels` | If terminality needs to be visible to a consumer that runs before the level check on a given pass. I found none. |
| **Q2-D4** write `SignalStatus.CLOSED` | A downstream consumer with a closed status whitelist. I checked the three I could reach and none has one (P34, P63), so nothing currently on the table would change this. |
| **Q2 overall** do it at all | Evidence that the stale STOP_HIT is already suppressed somewhere between the event and the phone. `main.py:5042-5044` shows only a market-hours check and a LOW-tier suppression, so I do not believe it is, but a live check would settle it in one command. |
| **Q3-D1** keep it out of the score | A join between `trend_1h` at decision time and outcome, over a real population, showing a lift that survives controlling for the directive gates it already feeds (P41). That join does not exist today and Q3-D2 is what creates it. This is a "not yet", not a "never". |
| **Q3-D2** record it unweighted | If `decision_json` turns out not to be written on some attempt path I did not see, the field would have to be a column after all. `core/booksmart_data_models.py:127-129` says it is written in both modes. |
| **Q3-D3** store raw labels, not `pt` | Nothing. Storing the derived value destroys information for free; there is no version of this where `pt` alone is the better record. |
| **Q3-D5** no interaction with Q1 | If the returns provider were changed to read live-sourced bars only, the two would immediately share a mechanism and the answer would change. |
| **Ordering** O2, then the recording halves, then O1 | If the overnight stop quality is judged an active harm rather than a measurement gap, O1's repair moves first and O2 follows. The repair does not depend on O2; only the *judging* of it does. |
