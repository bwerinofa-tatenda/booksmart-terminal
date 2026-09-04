# COB follow-ups - council leg A (Opus)

> **ACTION FOR THE CALLER, BEFORE ANYTHING ELSE.** This file is **gitignored and
> therefore untracked**, so it does not survive a clean and is invisible to review.
> Measured: `git check-ignore -v docs/cob-followups-council-opus.md` returns
> `.gitignore:84  docs/*`, and `git status --porcelain` on it returns nothing.
> `.gitignore` carries **196** `!docs/...` un-ignore lines, including one for every
> prior council report on this subject (`:359`, `:373-374`, `:378-380`), and **none
> for this file**. Add `!docs/cob-followups-council-opus.md` and commit it with the
> report. I did not do it myself: this leg is read-only with respect to the
> repository and `Write` was used for this report and nothing else.

```
STATUS: complete
LAST UPDATED: blind leg written in full - verdict, 8 verified findings, 6 refuted,
       answers to A-E, and the command log. Nothing outstanding for this leg.
TOOLS: Bash WORKS (side-effect probe: wrote scratchpad/bashprobe.txt, read back
       through PowerShell, content matched). PowerShell WORKS (side-effect probe:
       wrote scratchpad/psprobe.txt, read back through Bash, content matched).
       Both shells execute. Both were used: pytest, ruff, git, docker, psql and a
       throwaway python driver all returned real output. No dead-tool caveat
       applies to this run. Every claim below is labelled MEASURED or ANALYTIC at
       the claim itself.
LEGS: opus (this file): blind review WRITTEN IN FULL, before any sight of leg B.
      codex: dispatched by the CALLER, not by this agent. This agent is ONE LEG
      and carries no Agent tool; consolidation is the caller's job. If the caller
      appends the codex leg here, it goes in raw and under its own heading.
CONFIRMED: F1 F2 F3 F4 F5 F6 F7 F8 (8 verified). Refuted and kept: R1 R2 R3 R4
      R5 R6 (6). Raw 14 -> 8 verified, 6 refuted.
OUTSTANDING: nothing for this leg. Four things I could not settle are listed
      under "What I could not settle" and are NOT mixed into the findings.
```

Subject: commits `08f9e2cc` (red) and `9ef9ef74` (green) on `main`; retrospective
review of `51e5f6ee` (C4); and the unwritten item 2 proposal in
`tasks/cob-regime-followups-2026-09-02.md`.

Revision under review: `9ef9ef7467d46aea84c5422ba488858b9a71ecc1`.

---

## Verdict

**NEEDS-FIXES.** The two-key change is correct in isolation, the wire is genuinely
untouched, no consumer breaks, and question D's measurement survives the bias it was
attacked on. What it is missing is that the new ISO field is the wrong *shape* for the
only reader it was added for: it hands the liquidity specialist an **exchange-clock
instant** to subtract from a **server-wall-clock** stamp (F1), and it lands under a name
that already means something else, at a different scale, inside the same dict (F2). Both
are cheap now and expensive after the deploy, because the key is un-deployed today.

This is **one leg of a two-model council**. Leg B (Codex `gpt-5.6-sol`, `xhigh`) is the
caller's dispatch and its result is not in this file. Read this as one half.

**Cull: 14 raw findings -> 8 verified, 6 refuted.** The refuted six are kept below with
the reason, not deleted.

---

## Findings

Ranked. Each carries MEASURED (I ran a command and read its output) or ANALYTIC (I
reasoned it from code I read).

### F1 [MAJOR] The ISO dwell is on the exchange clock; the stamp the model subtracts it from is on the server wall clock

*Blocker-grade the moment item 2's prose tells the model to compute a dwell from these
two stamps, which is exactly what item 2 is for.*

**Claim.** `regime_since_iso` exists so the liquidity specialist can read the dwell.
The only other instant in that specialist's block is `ctx["timestamp"]`, and the two are
on different clocks, so the subtraction the field was added to enable is wrong by the
feed lag, always in the direction of **overstating** how long a regime has held.

**Evidence (MEASURED by reading both ends of the chain; every hop confirmed):**

- `src/booksmart/indicators/liquidity/dynamics.py:744` - `self._regime_since = timestamp`
- `:205` - `self._detect_regime(timestamp, instrument)`, called from `on_frame`
- `:161` - `on_frame(..., timestamp: datetime, ...)`
- `src/booksmart/indicators/liquidity/heatmap.py:211` then `:256` - the single production
  call site passes `timestamp = bbo.timestamp`. `grep -rn "on_frame" src/ scripts/`
  returns the definition plus exactly one call site.
- `src/booksmart/feeds/nats_feed.py:1242` - `ts = datetime.fromtimestamp(ssboe + usecs / 1_000_000, tz=timezone.utc)`.
  That is the **Rithmic exchange clock**. `:1244` falls back to `datetime.now(timezone.utc)`
  when the exchange stamp is absent, so the same field is on **either** clock depending
  on the message.
- `src/booksmart/ai/context_engine.py:125-127` - `now = datetime.now(timezone.utc)` /
  `"timestamp": now.isoformat()`. **Server wall clock.**
- `src/booksmart/ai/specialists/runtime.py:700` - `ts = ctx.get("timestamp") or ""`, and
  `:706` stamps the evolution block with it.
- `src/booksmart/ai/specialists/runtime.py:701-705` - the whole `heatmap_dynamics` dict is
  `repr()`-ed into `<field name="heatmap_dynamics">`, so `regime_since_iso` arrives verbatim
  beside that `ts`.

So the block the model reads is, in shape:

```
<evolution key="liquidity" ts="<SERVER WALL CLOCK>" ...>
  <field name="heatmap_dynamics">{... 'regime_since_iso': '<EXCHANGE CLOCK>', ...}</field>
</evolution>
```

**Failure scenario, with inputs and wrong output.** Feed lag L. A regime flips at exchange
time `T`. The chip and the model both see `regime_since_iso = T`. The model's `ts` is
`T + d + L` where `d` is the true elapsed time. It computes `ts - regime_since_iso = d + L`.
With `L` small (the normal case) this is immaterial. This repo has a recorded measurement
of `L` reaching **1,440 to 2,791 s** across 2026-08-24..28, with the note that
`last_tick_age` reads ~0 during those episodes (memory: *Feed lateness is a path-loss
ceiling*; I am **citing** that, I did not re-measure it this session). At L = 2,400 s a
regime that has held for **2 minutes** is presented to the model as having held for
**42 minutes**. That is the input most likely to turn a fresh, unstable book read into a
"durable, established regime" in the specialist's finding, and the specialist's finding
feeds the panel that feeds the signal prompt.

**Why this lands on the change under review and not only on C4.** C4 put the *epoch* in
the payload, and the plan's own argument is that a bare float with no unit is the one
field a model cannot read - so the wrong subtraction was there but not usable. Item 1
makes it usable. It converts a latent defect into an available one, and item 2 is
scheduled to instruct the model to use it.

**Fix.** Publish a **duration**, not an instant, computed server-side on one clock:

```python
"regime_dwell_seconds": (
    round((self._last_frame_timestamp - self._regime_since).total_seconds(), 1)
    if self._regime_since is not None and self._last_frame_timestamp is not None
    else None
),
```

Both endpoints are then the feed clock (`_last_frame_timestamp` is set at
`dynamics.py:166` from the same `timestamp`). This removes the subtraction rather than
correcting it, and it is the same shape the same payload already ships for blocks
(`websocket/serializers.py:815`, `"age_s": block.age_s`), so it is not a new pattern.

D490 §3.3's objection - a server-computed age jumps in 10 s steps - was about the **chip**,
which animates on a 10 s broadcast. The specialist has no animation and runs on its own
cycle. Item 1's own argument is that one dict serves two readers with different needs;
applied one step further, the chip wants the epoch and the model wants a duration.
Keep `regime_since` for the chip, drop or keep `regime_since_iso` as you like, and give
the model `regime_dwell_seconds`.

### F2 [MAJOR] `window_seconds` collides by name, inside one dict, with a key that means something else at a ~60x different scale

**Claim.** `heatmap_dynamics` now contains two different `window_seconds`: the new
top-level one (regime deque span, **feed clock**) and the pre-existing per-marker one
(marker flush window, **host monotonic**). Both are repr'd into one string for the model.

**Evidence (MEASURED - I drove a real `LiquidityMarker` to a transition and a flush in a
throwaway driver and printed both):**

```
TOP-LEVEL KEYS: ['active_pulling', 'active_stacking', 'ask_total', 'bid_total',
 'near_ask', 'near_bid', 'near_resting_depth_ratio', 'regime', 'regime_confidence',
 'regime_shift_basis', 'regime_shift_ticks', 'regime_since', 'regime_since_iso',
 'resting_depth_ratio', 'signal_horizon', 'window_seconds']
top window_seconds  = 95.0   (regime deque span, FEED clock)
active_stacking[0] window_seconds = 60.0   (flush window, HOST monotonic)
```

- `src/booksmart/indicators/liquidity/dynamics.py:503` - the marker entry dict's
  `"window_seconds": window_seconds`, computed at `:196` as
  `round(now_mono - self._window_start_mono, 2)`, host monotonic, and it fires at
  `comparison_window_seconds`, whose default is **60.0**
  (`src/booksmart/indicators/liquidity/config.py:74`).
- `dynamics.py:737` - the new top-level value, `round(last_ts - first_ts, 2)` over the
  regime deque, on the feed clock.
- Those entries reach the summary through `active_stacking` / `active_pulling`
  (`dynamics.py:852-853`), so both live in one dict.
- `src/booksmart/ai/specialists/runtime.py:701-705` - the dict is repr'd whole, so the
  model sees `'window_seconds': 3421.7` and `'window_seconds': 60.02` in one string.
- `src/booksmart/ai/prompt_builder.py:450` teaches `window_seconds` as a durability field
  in the signal prompt, so the token already carries a trained meaning at the ~60 s scale.

**Magnitude in production (MEASURED, from `public.liquidity_regimes` on the live DB).**
Differencing `sample_count` across consecutive rows and projecting to the 12,000-frame
deque gives a median saturated span of **3,535 s (GCZ6)**, and an independent
episode-level bracket over 58 complete GCZ6 fills gives **3,726 to 5,209 s**. So the
top-level key will read roughly **3,400 to 7,800 s** in production against the
per-marker key's **~60 s**: the same name, ~60x apart, in one payload.

**Failure scenario.** The specialist is asked to weigh how durable the book evidence is.
It reads `window_seconds` in the dict it was handed. Which one it reads decides whether
it thinks the regime read covers a minute or an hour. Nothing in the payload
disambiguates them, and the nesting is the only cue.

**Fix.** Rename the new key `regime_window_seconds`, which is also what its five siblings
are called (`regime`, `regime_confidence`, `regime_shift_ticks`, `regime_shift_basis`,
`regime_since`, `regime_since_iso`). One line in `dynamics.py`, one line in each of the
two new test arms, one line in the plan. **The key is un-deployed today** (see F3), so
this costs nothing now; after the deploy it costs a prompt-version invalidation and the
item 2 prose has to be rewritten.

### F3 [MAJOR] The next deploy changes six things in the model's liquidity payload, not two, and flips two research columns' meaning with no recorded boundary

**Claim.** The plan sizes item 2 as documenting the two new fields. Against what is
actually running, the delta is five new keys plus one field that stops being a constant.
Separately, `public.liquidity_regimes` gets a mid-column meaning change on two columns.

**Evidence (MEASURED):**

- `docker image inspect booksmart-booksmart --format '{{.Created}}'` ->
  **`2026-09-01T21:14:34.12369914Z`**. All four product images (`booksmart`, `-es`, `-nq`,
  `watchdog`) share that build. `docker inspect booksmart-booksmart-1` ->
  created `2026-09-01T21:14:46Z`, started `2026-09-01T21:15:03Z`.
- Dockerfile-derived path set (`alembic alembic.ini config pyproject.toml scripts skills src`)
  since that image: **20 commits**, including the entire COB batch - `7738a156`,
  `51e5f6ee`, `253d2345`, `1f98ae63`, `56e3dafb`, `9ef9ef74`.
- `git show 7738a156^:src/booksmart/indicators/liquidity/dynamics.py` - the **deployed**
  `get_summary()` at `:786-794` returns **11 keys** and hardcodes
  `"signal_horizon": SignalHorizon.STRUCTURAL.value`. HEAD returns **16** (printed above).
- `git show 7738a156^:...` at `:705-709` - the deployed window is the **nominal**:
  `trend_shift_lookback_frames * frame_interval_ms / 1000` = **1200.0**. That is the plan's
  own mutant **F4**, running in production right now.
- Live DB, all four instruments, 8,444 rows from 2026-06-15 to 2026-09-03:

  | instrument | rows | distinct window_seconds | value | horizons |
  |---|---|---|---|---|
  | ESU6 | 2081 | 1 | 1200.00 | SESSION |
  | GCQ6 | 1376 | 1 | 1200.00 | SESSION |
  | GCZ6 | 1475 | 1 | 1200.00 | SESSION |
  | NQU6 | 3512 | 1 | 1200.00 | SESSION |

**Consequences, both concrete.**

1. **Item 2 is scoped to the wrong delta.** The model's owned payload goes from
   `{regime, regime_confidence, signal_horizon=STRUCTURAL(const), 6 imbalance keys,
   active_stacking, active_pulling}` to that plus `regime_shift_ticks`,
   `regime_shift_basis`, `regime_since`, `regime_since_iso`, `window_seconds`, with
   `signal_horizon` turning from a constant into a computed value. Prose that documents
   two fields leaves four undocumented and leaves the model's prior belief about
   `signal_horizon` (a constant it has seen as STRUCTURAL on every cycle) silently
   falsified.
2. **Two columns change meaning mid-column with no boundary recorded.**
   `liquidity_regimes.window_seconds` goes from the constant 1200.00 to a measured span
   (~880 s at the 3,000-frame floor, 3,400-7,800 s saturated), and `signal_horizon`
   goes from the constant SESSION to a **mixture** of SESSION (early fill) and STRUCTURAL
   (saturated, the majority). This repo has a recorded incident of exactly this shape -
   *sample_count changed meaning mid-column* - and its lesson was that the boundary was
   the deploy, not a commit.

**Fix.** Two cheap things, both before the deploy. Record the boundary: a `Dnnn` row (or
a `docs/market-dynamics-ledger.md` entry) naming the deploy timestamp and both columns,
so a later reader of `liquidity_regimes` can split the series. And re-scope item 2's prose
to the **deployed-to-HEAD** delta rather than to the two keys this commit added; the right
input for that is `git show 7738a156^:...get_summary` against HEAD, not the plan's item
list.

### F4 [MAJOR, against C4 `51e5f6ee`] The chip's dwell mixes the exchange clock with the browser wall clock

Same root cause as F1, different consumer, different owner, different fix. Both need
doing; neither fixes the other.

**Evidence (MEASURED by reading both ends):**

- `src/booksmart/websocket/serializers.py:841` - `"since": dynamics.get("regime_since")`,
  i.e. `self._regime_since.timestamp()`, the **exchange clock** (chain in F1).
- `frontend/src/features/flow/modules/CobModule.tsx:22` -
  `const s = Math.max(0, Math.floor(Date.now() / 1000) - sinceEpoch);` - the **browser
  wall clock**.
- `src/booksmart/main.py:5616` - the payload's own `ts` is
  `timestamp=datetime.now(timezone.utc)`, the **server** wall clock, so it is not a valid
  substitute reference either; it fixes browser skew and leaves the feed lag.

**Failure scenario.** Identical arithmetic to F1: the chip overstates every dwell by the
feed lag, and additionally by whatever the user's own machine clock is out by.
`Math.max(0, ...)` clamps the opposite error to `0s`, so a client clock running fast
silently reports a brand-new regime for every regime.

**Attribution, stated honestly.** `CobModule.tsx:76-78` (`fmtAge`, for marker ages) has
the identical pattern and **predates C4**, so C4 followed the house style rather than
inventing the defect. What C4 did was extend the pattern to the one field where the
number is the whole content of the badge clause.

**Fix.** Put the feed clock on the wire and subtract on it. The cheapest correct version
is to add the newest frame's feed timestamp to the snapshot (`_last_frame_timestamp` is
already held at `dynamics.py:166`) and have `fmtDwell` take it as its reference instead of
`Date.now()`. That keeps D490 §3.3's "absolute epoch, client subtracts" design intact. It
will require updating `CobModule.test.tsx`, which freezes `Date.now()` around three
boundary arms - that edit is correct, because the behaviour genuinely changes.

### F5 [MINOR] The mutation matrix omits the one mutant family the ISO field exists for, and the arm's kill of one member of it is host-dependent

**Claim.** F1-F6 cover the shape families (wrong type, missing guard, falsy sentinel,
nominal-vs-measured, key removed, reset). They do not cover the **timezone** family,
which is the family the field's whole purpose turns on and the family question B is
about. The arms do kill it - but the kill of the `astimezone()` member is an accident of
this host being UTC+2.

**Evidence (MEASURED, run this session):**

```
host local offset: 2:00:00
F7 .replace(tzinfo=None) killed by == t0.isoformat()?   True
F8 .astimezone() on THIS host killed?                   True
F8 .astimezone() where local IS utc  killed?            False
  -> sample: 2026-09-04T00:02:42.592466+00:00 | 2026-09-04T02:02:42.592466+02:00
```

`tests/test_liquidity_indicator.py:90-91` - `_now()` returns
`datetime.now(timezone.utc)`, so `t0.isoformat()` carries `+00:00` and the exact-equality
assertion at `:1702` does pin the offset. That is why F7 dies. F8 dies only because the
two strings differ, and where local time **is** UTC they are the same instant and the same
string, so the mutant is equivalent and survives.

**Failure scenario.** The suite is run inside the container (`docker compose exec
booksmart python -m pytest`, a documented command shape here) or in any UTC environment.
A `regime_since_iso` implementation that converts away from UTC then passes. The repo
already has a guard written specifically because this host is UTC+2
(`tests/integration/test_replay.py:293+`, D490 F10), so the concern is live rather than
theoretical.

**Fix.** One line, host-independent, in the ISO arm:
`assert summary["regime_since_iso"].endswith("+00:00")`. And add F7/F8 to §6's matrix so
the kill is demonstrated rather than inferred.

### F6 [MINOR] The summary's `signal_horizon` has no code consumer at all, and now contradicts the doctrine `_strip_horizon_label` states in its own docstring

**Claim.** Item 6(a) kept `signal_horizon` on the argument that "the horizon is what the
ladder acts on". Nothing in `src/` reads it from this dict. Its only reader is the model,
and for that reader the codebase's stated doctrine is that the label is withheld once the
raw window is present - which is the state this commit just created.

**Evidence (MEASURED).** `grep -rn '\["signal_horizon"\]\|get("signal_horizon")\|signal_horizon='
src/ --include=*.py` returns **13 hits, every one of them a WRITE** (constructing an event
or a row): `core/models.py:472`, `absorption/detector.py:504,650`,
`absorption/flow_absorption.py:151,233`, `large_trades/tracker.py:226`,
`liquidity/dynamics.py:540,569,765`, `liquidity/heatmap.py:305,339`,
`liquidity/level_reaction.py:1061`, `svi/tracker.py:270`. There is no read.
The ladder acts on the **event**'s horizon, persisted at `core/models.py:472`.

`src/booksmart/ai/prompt_builder.py:222-234`, verbatim: *"The signal model infers
durability from the raw window/fill/recency fields, not from a pre-stamped time-scale
category, so the label is withheld from the rendered signal prompt."* Applied at `:1052`,
`:1178`, `:1194`. The commit message correctly says it does not reach the COB path and
correctly explains why it was not stripped **before** (no raw window existed). It does not
address why it should not be stripped **now**.

**Note, and it narrows this to MINOR.** The signal prompt's own dynamics render
(`prompt_builder.py:1540-1558`) reads only `resting_depth_ratio`,
`near_resting_depth_ratio` and the stacking/pulling lists, so neither the top-level
`signal_horizon` nor the new `window_seconds` reaches the signal prompt at all. Both reach
the model **only** through the liquidity specialist's repr'd evolution block. That also
scopes F2's blast radius.

**Fix.** Either strip the label from the specialist's `heatmap_dynamics` payload the way
the signal prompt strips it from its siblings, or record in item 2's decision text that
the COB row is a deliberate exception and why. What should not survive is the current
justification, which the grep refutes.

### F7 [MINOR] The skill teaches "absent means it did not occur", and both new fields use `None` to mean "not yet measured"

**Evidence.** `skills/specialists/liquidity.md:394-396` - *"A field that is empty/missing
for a given cycle ... means that event has NOT occurred - read absence as 'not yet'."*
The two new fields are `None` in the cold state and after `reset_session()`
(`dynamics.py:805-810`), and `reset_session` runs on gap and reconnect - one recorded soak
window had **299 reconnects** (cited in the arm docstring at
`tests/test_liquidity_indicator.py:2058-2064`), so cold-state minutes are common, not an
end-of-day rarity.

**Partial self-refutation, which is why this is MINOR.** `repr(None)` is the string
`'None'`, so the key is **present with an explicit null** in the evolution block rather
than absent. The `:394-396` rule says "empty/missing", and whether `None` reads as empty
is a judgement the model makes. So this is a real ambiguity rather than a certain
misreading.

**Fix.** Item 2's prose (operator's call, per the brief) should say what `None` means for
these two specifically: "no evaluation has run yet in this session", not "the regime has
not changed". One clause.

### F8 [MINOR, note rather than defect] Reusing `_drive_one_transition` took the exact-monotonic-call-count coupling from 3 arms to 5

**Evidence (MEASURED).** `tests/test_liquidity_indicator.py:1922-1925` patches
`time.monotonic` with `side_effect=[i * 5.0 for i in range(20)]` - exactly 20 values for
20 frames. `src/booksmart/indicators/liquidity/dynamics.py:165` is the only
`time.monotonic()` call in `on_frame`, which is why it works, and the suite is green
(7465 passed). Any refactor that adds a second monotonic call raises `StopIteration` and
breaks all five arms in that class at once.

**Explicitly not a change-detector finding.** D497 reads "forces a test edit" as an edit
to an **ASSERT**; an arrange edit is not evidence, and this arrange can be rewritten by
extending the list, so it is not even the stronger exception. The reuse was the right call
and the plan's instruction to reuse was correct. Recorded so the count is known.

---

## Refuted (kept, with the reason)

**R1. "The new key will thrash the specialist's on-change cache."** I expected
`window_seconds` to change on every 5 s evaluation and so defeat the cache. **Refuted:**
`dynamics.py:630-641` shows `_last_imbalance` already carries `bid_total`, `ask_total`,
`near_bid`, `near_ask` - raw depth sums recomputed on **every frame**
(`dynamics.py:202`) - and those are spread into the summary at `:851`. The liquidity
digest therefore already changes essentially every cycle, so the new key cannot increase
the miss rate. The commit message's "one cycle, once" **overstates** the cost rather than
understating it.

**R2. "No arm pins that the ISO carries a UTC offset."** **Refuted by reading the helper:**
`_now()` is `datetime.now(timezone.utc)` (`tests/test_liquidity_indicator.py:90-91`), so
`t0.isoformat()` ends `+00:00` and exact equality pins the offset. Only the `astimezone()`
sub-case survives, and only where local time is UTC - which is F5, a narrower claim.

**R3. "Some consumer of `get_summary()` breaks on the new keys."** **Refuted, exhaustively.**
`grep -rn "heatmap_dynamics" src/ --include=*.py` returns seven sites plus the registry:
`context_engine.py:154` and `:201`, `mech_dimensions.py:595`, `prompt_builder.py:1540`,
`registry.py:272`, `bias_tracker.py:678`, `trigger.py:228`. Every one picks by name. The
only key-set-adjacent operation is `mech_dimensions.py:602`,
`if not (key_levels or dynamics or at_levels or sweeps): return None`, a truthiness test on
a dict that `get_summary()` already returned non-empty. Frontend: `guards.ts:365-374`
picks five names, and `grep -rn "\.strict()\|passthrough()\|catchall" frontend/src` returns
**nothing**, so no validator rejects unknown keys.

**R4. "The chip renders a 56-year dwell when the epoch is absent."** The arm docstring at
`tests/test_liquidity_indicator.py:1707` names this hazard. **Refuted for the frontend:**
`CobModule.tsx:49` is `if (regime.since !== null)` and `guards.ts:372` is
`finiteNumber(v.since)`, so a null is dropped from the badge rather than rendered. The
hazard is a property of the **producer** (emitting `0.0` instead of `None`), which is what
the arm actually guards, and the arm is right to guard it.

**R5. "The dict's shape is pinned by a persisted contract that is now wrong."**
**Refuted, three ways.** The AI context **is** persisted -
`signals/attempts.py:180` -> `_compress_context` at `:72-85` is
`gzip.compress(json.dumps(ctx, default=str))` into `signal_attempts.context_payload` -
but it has no key whitelist, no schema and no truncation, so extra keys are additive.
`LiquidityDynamicsModel` / `liquidity_dynamics` is fed by the marker flush path, not by
`get_summary()`. The specialist cache is an in-process dict
(`ai/specialists/runtime.py:222`) with `cache_key` appearing nowhere outside that module
except an unrelated history cache, so nothing persists a digest and a shape change is a
**miss, never a corruption** - the plan's claim is correct. `tests/fixtures/` holds no
golden of this dict; the six `signal_horizon` hits in `flow_absorption_tape.json` are on
absorption episode events (`.episodes[i].event.signal_horizon`), a different producer.

**R6. "Item 5's rejection of B1 is fatally biased by drawing only from unsaturated
episodes."** This was the strongest attack available and **it does not survive.** See
question D below - the bias is real, its direction is toward *overstating* the frame rate,
and correcting for it moves the answer further from B1, not closer.

---

## Answers to A-E

### A. Consumer breakage - SETTLED, MEASURED

Nothing breaks. Full enumeration and evidence in R3 and R5. Specifically as asked:

- **`serializers.py:841` picks `regime_since` by name - CONFIRMED.** The `regime` block
  picks exactly five names (`:835-841`) and the payload is byte-identical for a given
  state. Nothing new reaches the chip.
- **`runtime.py:620-633` takes the whole dict into prompt and digest - CONFIRMED.**
  `_own_payload` is `{field: ctx.get(field) for field in payload_keys}` with no filtering;
  `_state_digest` (`:654-658`) joins `f"{field}={value!r}"`; `_render_evolution_block`
  (`:703-705`) emits `f'<field name="{field}">{value!r}</field>'`.
- **Is the digest persisted anywhere a shape change corrupts rather than misses? NO.**
  The cache is `self._cache: dict[str, tuple[str, Finding, float]]` at `:222`, in-process,
  rebuilt on every restart. The consequence is a miss and nothing worse. It is in fact
  *less* than one cycle of cost, per R1.
- **Any schema, validator, golden fixture, TypeScript interface, DB column set or
  persisted contract that pins the key set? NO.** R5.

### B. The timezone premise - SETTLED, MEASURED

**No naive datetime can reach `_regime_since` from production code.** `on_frame` has
exactly one call site. All five `BBOEvent(` constructions in `src/` are tz-aware:
`nats_feed.py:1242` / `:1244`; `rithmic/mbo_handler.py:61-62`, `:158-159`, `:252`;
`synthetic_feed.py:121`, `:308`; and `replay_feed.py:203` coerces explicitly -
`return ts if ts.tzinfo is not None else ts.replace(tzinfo=timezone.utc)`.
`grep -rn "utcnow()" src/` returns nothing.

**The sharper answer than "every path is aware":** the ISO is computed from the *same
attribute* as the epoch, so it cannot disagree with it. Where awareness is **manufactured**
- the replay path, which asserts that a naive recording is UTC - both fields inherit the
same assumption together, and D490 F10's guard
(`tests/integration/test_replay.py:293+`) already covers it. The ISO adds **no new**
timezone risk to the epoch's.

**What it does add** is F1: the ISO is the first field in the payload that invites a
*cross-clock* subtraction. Awareness was the wrong thing to worry about; the clock the
aware stamp is on is the right thing.

### C. The tests, on both axes - SETTLED, with one gap

**Sensitivity.** F1-F6 kill what they claim. Three checks I made beyond reading:
`_drive_one_transition` yields exactly 19 frames spanning 90.0 s at the single evaluation
(`regime_check_interval_seconds=90.0` against `_last_regime_check_mono=0.0` fires once, at
`i=18`), so F4's nominal mutant would publish `20 * 100 / 1000 = 2.0` and the arm's
`== 90.0` kills it - the equivalence risk §6 flagged is genuinely absent. Coverage of the
transition-scoping mutant comes transitively: both fields read `self._regime_since`, so
any mutant on the attribute is killed by the pre-existing epoch arms at `:1630` and
`:1651`, and the ISO arm only needs to cover the **rendering** of it. It covers three of
the four rendering families. **The gap is the timezone family - F5.**

**`== 90.0` is safe, not brittle (MEASURED by construction).** `feed_ts` values are float
epochs near 1.8e9 where the ulp is ~2.4e-7, so `last_ts - first_ts` is 90.0 +/- ~5e-7 and
`round(x, 2)` at `dynamics.py:737` absorbs it exactly. The arm's own comment defends this
and is right; a tolerance here could only hide a systematic offset.

**Resilience - none of the four is a change detector.** All four assert through
`get_summary()`, the seam every consumer reads. No arm reads a `_private` attribute.
The private arranges (`_detect_regime`, `_inject_regime_frames`) are exactly what D497
permits, and `_drive_one_transition` is better still because it drives the public
`on_frame`. The one restated constant (`== 90.0`) is paired with
`== emitted[-1].window_seconds`, which carries the actual claim (two published surfaces
agree about one window) and survives any move of `classify_horizon`'s boundaries.

**Is reusing `_drive_one_transition` a sound arrange? Yes**, and it was the right call -
a second arrange would have been a second thing to keep in sync. F8 records the one cost.

### D. Item 5 - SETTLED, MEASURED, and the rejection of B1 survives the attack

**The plan's numbers replicate on the live DB.** Differencing `sample_count` across
consecutive `liquidity_regimes` rows, filtered to strictly increasing pairs below 12,000
with a 20-3600 s gap:

| instrument | pairs | median fps | projected span (s) | % that would read SESSION |
|---|---|---|---|---|
| GCZ6 | 183 | 3.395 | 3535 | 4.4 |
| GCQ6 | 112 | 2.947 | 4072 | 2.7 |
| ESU6 | 345 | 3.116 | 3851 | 9.9 |
| NQU6 | 323 | 5.308 | 2261 | 27.9 |

The plan states GCZ6 183 pairs / 3.39 fps and NQ 320 / 5.32 / 28.1%; my NQ run has three
more pairs from newer rows. `min(sample_count) = 3000` on all four instruments, which
independently confirms the `max(2, 12000//4)` floor at `dynamics.py:651`.

**The bias is real and I measured its direction.** The pairs are drawn only from
unsaturated stretches, because a saturated deque cannot show a rate - so this is
length-biased sampling over fill episodes, and it **over-samples fast fills**, which
saturate and leave the sample quickly, relative to slow fills that linger in it. That
biases the estimated frame rate **upward** and the projected span **downward**, which is
the direction that helps B1, not the plan.

**An independent, differently-biased estimator agrees anyway.** Bracketing at the
**episode** level - `(12000 - sc_min) / (t_first_saturated - t_first_unsaturated)` as the
low rate and the rate over the observed unsaturated stretch as the high rate - over
complete fills:

| instrument | complete fills | median span, low estimate (s) | median span, high estimate (s) |
|---|---|---|---|
| GCZ6 | 58 | 5209 | 3726 |
| GCQ6 | 28 | 7842 | 5879 |
| ESU6 | 55 | 4545 | 3369 |
| NQU6 | 88 | 3435 | 2524 |

Every one of the eight numbers is far above both the 1,200 s nominal and the 1,800 s
STRUCTURAL boundary. And B1's instability argument weakens under the less-biased
estimator: NQ's would-be-SESSION share falls from **27.9% per pair to 13.6% per fill**.

**The conclusion survives the bias comfortably.** Correcting for the sampling bias moves
the true span *up* and therefore further from the boundary B1's proposal sits on. The
nominal is wrong by a factor of ~3 to ~6.5 on every instrument, in the same direction, over
three months and four contracts.

**One thing that strengthens D and is worth carrying:** `sample_count` is computed
identically in the deployed image and at HEAD (`len(self._regime_frames)`), so the entire
substrate of this measurement is **unaffected** by the un-deployed batch. F3's
mid-column meaning change hits `window_seconds` and `signal_horizon`, not `sample_count`.
The measurement is clean across the deploy boundary; the columns it sits beside are not.

### E. Item 2's deploy ordering - SETTLED for the stated ordering, with two additions

**The stated ordering (skills edit LAST, after the deploy) is correct, and the reasoning
is right.** Measured: `docker inspect booksmart-booksmart-1` shows
`...\skills -> /app/skills` and `...\config -> /app/config` as bind mounts;
`skills/specialists/liquidity.md` has mtime **2026-08-22T03:11:16Z**, earlier than the
container start **2026-09-01T21:15:03Z**, so every running process holds the current text
cached and any edit lands on the next process start. Editing the skill **first** would put
prose describing five fields in front of an image whose `get_summary()` emits none of them
(F3), and `skills/specialists/liquidity.md:394-396` teaches the model that an absent field
means the event did not occur - so the model would be told to read absence as "not yet"
for fields that structurally cannot appear. That is the stated hazard and it is real.

**Addition 1 - the hazard the plan does not name, and it is the one that crash-loops.**
`src/booksmart/ai/prompt_builder.py:312-324` raises `ValueError("unresolved skill token(s) ...")`
on any `{{token}}` the builder cannot fill, and `load_specialist_prompt`
(`registry.py:68-84`) is `@lru_cache(maxsize=None)`, so the failure fires at the next
process start, not at the edit. `skills/specialists/liquidity.md` currently carries five
tokens (`:2` `{{liq_instrument}}`, `:42` `{{obi_note}}`, `:208` `{{vp_product}}`,
`:219` `{{aal_trigger}}`, `:373` `{{liq_feed_note}}`). If item 2's prose introduces a sixth
that the deployed image cannot resolve, all three product services fail on their next
restart, and a watchdog container runs here. This is the exact shape of the 2026-08-14
incident. Plain prose is safe; a new token is not, in **either** order.

**Addition 2 - the ordering constraint is stated one-directionally and the reverse is
unguarded.** The plan says the skill must not lead the image. It does not say the skill
must not survive a **rollback** of the image. `frontend/dist.rollback` aside, a
`deploy.ps1` rollback or a revert of the COB batch returns the image to an 11-key
`get_summary()` while `skills/` - a live mount, outside the image - keeps the new prose.
That is precisely the forbidden state, arrived at from the other direction, and nothing
gates it. Say so in item 2, with the revert of the skill named as part of any rollback
runbook.

**Does anything break even in the stated order? One thing, briefly and benignly.** Between
the deploy and the skill edit, the model receives five new fields with no doctrine for
them (F3), including the two whose meaning is genuinely non-obvious. That window is
however long the operator takes, and it is strictly better than the reverse. Keeping it
short is the whole mitigation.

---

## What I could NOT settle

Stated rather than inferred, per the brief.

1. **The live feed lag right now.** F1 and F4's *magnitude* rests on this repo's recorded
   measurement of 1,440-2,791 s peaks over 2026-08-24..28. I verified the clock-mixing
   **mechanism** by reading both ends of the wire (that part is measured); I did not take a
   live lag measurement this session. The mechanism is a defect at any lag; the severity
   scales with a number I am citing, not one I took.
2. **Whether item 2's prose will instruct the dwell subtraction.** It is unwritten, and it
   is the operator's to write. F1's escalation to blocker-grade is conditional on it.
3. **The specialist cache's real hit rate for the liquidity key in production.** R1 argues
   from the payload's contents that it is near zero; I did not read call/hit gauges from
   logs or `system_metrics` to confirm. This affects only the size of a cost claim, not any
   correctness conclusion.
4. **I applied no mutants.** This agent is read-only with respect to the codebase, so §6's
   matrix was verified by reading the arms and the arithmetic, plus one measured
   equivalence demonstration for the `astimezone()` mutant (F5). Where I say a mutant dies,
   that is ANALYTIC unless labelled otherwise. The plan reports all six applied and killed
   at C-F3 and I found nothing inconsistent with that.

---

## What I verified (commands run, and their results)

| # | Command | Result |
|---|---|---|
| 1 | Bash side-effect probe -> PowerShell read-back | file present, content matched: **Bash executes** |
| 2 | PowerShell side-effect probe -> Bash read-back | file present, content matched: **PowerShell executes** |
| 3 | `PYTHONPATH=src python -m pytest tests/test_liquidity_indicator.py -q` | **118 passed** |
| 4 | `PYTHONPATH=src python -m pytest tests -q` | **7465 passed, 1 skipped, 26 deselected**, exit 0, 198.95 s |
| 5 | `python -m ruff check --no-cache src scripts tests` | **All checks passed!** |
| 6 | `git show --stat 08f9e2cc` / `9ef9ef74` | red = 4 arms + plan; green = `dynamics.py`, **7 insertions, nothing else** |
| 7 | `grep -rn "on_frame" src/ scripts/` | definition + **one** production call site (`heatmap.py:256`) |
| 8 | `grep -rn "utcnow()" src/` | **nothing** |
| 9 | all 5 `BBOEvent(` sites read | all tz-aware UTC; `replay_feed.py:203` coerces explicitly |
| 10 | `grep -rn "heatmap_dynamics" src/ --include=*.py` | 7 sites + registry, **all pick by name** |
| 11 | `grep -rn '\["signal_horizon"\]\|get("signal_horizon")\|signal_horizon=' src/` | 13 hits, **all writes, zero reads** |
| 12 | `grep -rn "\.strict()\|passthrough()\|catchall" frontend/src` | **nothing**: no strict validator |
| 13 | throwaway `LiquidityMarker` driver, printed both key sets | **two `window_seconds` in one dict**, 95.0 vs 60.0 (F2) |
| 14 | `python` timezone-mutant demo | `astimezone()` killed at UTC+2, **survives where local is UTC** (F5) |
| 15 | `docker image inspect booksmart-booksmart --format '{{.Created}}'` | **2026-09-01T21:14:34Z**, all four product images |
| 16 | `docker inspect booksmart-booksmart-1 --format '{{.Created}}\|{{.State.StartedAt}}'` | created 21:14:46Z, started 21:15:03Z |
| 17 | `git log --since=<image> -- <Dockerfile-derived paths>` | **20 commits**, the whole COB batch un-deployed |
| 18 | `git show 7738a156^:.../dynamics.py` | deployed `get_summary()` = **11 keys**, hardcoded STRUCTURAL, **nominal 1200.0** window |
| 19 | psql: `liquidity_regimes` per-instrument census | 8,444 rows, **one distinct `window_seconds` (1200.00) and one horizon (SESSION)** on all four |
| 20 | psql: pair-level fps replication | plan's §1 numbers replicate (GCZ6 183 / 3.395 / 3535 / 4.4%) |
| 21 | psql: episode-level bracketed fill rates | independent estimator, every span far above 1800 s (D) |
| 22 | psql: `min(sample_count)` per instrument | **3000** on all four - the `12000//4` floor confirmed |
| 23 | `docker inspect ... {{range .Mounts}}` | `skills` and `config` are live bind mounts on the running container |
| 24 | `Get-Item skills/specialists/liquidity.md` mtime | 2026-08-22T03:11:16Z, **before** container start: current text is cached |
| 25 | `grep -on "{{[a-z_]*}}" skills/specialists/liquidity.md` | **5 tokens**, all resolving today (E, addition 1) |

**Not checked, and why:** I ran no deploy and no container-side exec of the changed code
(read-only gate, and the batch is un-deployed by design); I did not run the frontend suite
(`npx vitest run`), because F4's fix is a recommendation rather than an applied edit and a
bare `npm run build` is forbidden on this tree; and I read no `.env` file at any point.
