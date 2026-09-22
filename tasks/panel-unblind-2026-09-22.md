# Item 4, un-blind the panel: the mechanism, and the options

**This is a design document, not a plan.** It exists because the operator asked what the options
are. Nothing here is decided, nothing is implemented, and no worktree is cut. Item 4 is scoped in
`docs/signal-review/2026-09-20/past-week-diagnosis.md:116` as *plan*, and a plan cannot be written
until the calls below are taken.

```
STATUS: OPTIONS DRAFTED. No decision taken, no plan written, nothing implemented.
LAST UPDATED: 2026-09-22, session, at first write.
DONE: the mechanism of all four defects measured and cited below, two of them re-verified by hand.
NEXT: the operator picks from the options in the "Options" section. On those picks, this becomes a
  plan with a CONTRACT block. No code before an explicit go.
DECIDED: nothing yet.
OPEN: A, B-iii, C and D below.
```

## What the diagnosis said, and what is actually true

The work order's line reads: *"Un-blind the panel: `volume_profile` never votes, delta rarely does,
and SVI goes `stale_clock` without reporting a fault"*. All three are true. Measured 2026-09-22, the
shape is worse than that line suggests in one place and better in another.

**Worse:** the panel has only **four** vote slots in total, and one of them is the whole of flow. So
`volume_profile` not voting is not a fifth dimension missing, it is the panel being built with three
non-flow dimensions from the start.

**Better:** half of the delta defect is already inside item 2's contract, so item 4 is smaller than
it looks.

## The mechanism, with the deciding lines

### D. The panel is four votes, every weight is 1.0

`src/booksmart/ai/specialists/fusion.py:28` and `:33-37` are the entire electorate.

```python
_FLOW_LEGS = ("svi", "cumulative_delta")   # two transforms, ONE vote

_DIM_OF_KEY = {
    "liquidity": "BOOK-LIQUIDITY",
    "options": "OPTIONS/GAMMA",
    "large_trades": "LARGE-PRINTS",
}
```

`fusion.py:379-390` tallies them, `:366-368` sets `weight = 1.0` unconditionally, and
`dimensions_aligned` is `floor(max(long_score, short_score))`. So conviction is a count out of four,
and the weighting machinery is vestigial: `fuse_shared_level` still computes 1.5 for a co-located
volume-profile and liquidity pair, and `fusion.py:311-314` says in its own comment that this is *an
observable, not a weight*. It is persisted and rendered and never reaches `side_tally`.

With flow voided (defect C) the panel is a count out of **three**. That is the diagnosis's *"the side
is set by two or three votes"*, and it is arithmetic rather than bad luck.

### A. `volume_profile` cannot vote, for two independent reasons

`classify_volume_profile` has **no non-DEFER return path at all**. Every call returns `_defer(...)`
with `degraded=True` and `bias="NEUTRAL"`:

```python
# mech_dimensions.py:979-983
if all(vp.get(field) is None for field in _DEVELOPING_VA_FIELDS):
    return _defer("volume_profile", "developing_va_disabled")
# The window is live. The states are computable but no rule is implemented
# here - say THAT, rather than blaming a flag that is evidently on.
return _defer("volume_profile", "developing_va_unimplemented")
```

⚠️ **This is not a flag and not a warm-up.** `developing_va_enabled` is `true` in
`config/templates/gc-default.yaml:66-74` and in the dataclass default, and both places carry a
comment saying the flag does not change the mech directive. The only live `failure_class` is
`developing_va_unimplemented`, whose prose is *"No mechanical rule is implemented for volume profile
yet"*. **The rule was never written.**

Because of that, A4 removed the key from `_DIM_OF_KEY` (the comment at `fusion.py:30-32` says so),
so even a healthy verdict would now be computed and discarded. Both blocks have to lift together;
lifting either alone changes nothing.

Its state vocabulary already exists: `{CONTINUATION, REVERSAL, BALANCE}` at
`specialists/contract.py:103`, with `BALANCE` as the DEFER state at `:117`. ⚠️ **So a DEFER and a
genuine balance read are the same string**, separable only by `degraded`.

`VALUE_REJECT` is not a route in. It lives in the bias-tracker and level-reaction path and is a
trigger token, not a panel verdict.

### B. `cumulative_delta` abstains through three stacked gates

- **(i) The floor drops timeframes before the classifier sees them.** `prompt_builder.py:2036-2038`
  skips any verdict that is `None`, `below_floor`, or `FLAT`. The floors are module globals in
  `indicators/delta/reward.py:34-37`, GC running 200 at 5m to 1600 at 8h, mirrored in
  `config/templates/gc-default.yaml:136-138` and rewritten per product by
  `configure_reward_floors`.
- **(ii) `DIVERGENT` is hard-coded to NEUTRAL.** `mech_dimensions.py:352-358`. The one state that
  compares flow against price response abstains by construction.
- **(iii) A tie returns NEUTRAL.** `mech_dimensions.py:300-306`, a majority sign vote across
  timeframes with no tie-break.

✅ **(i) and (ii) are already inside item 2's contract** (`tasks/divergence-gate-2026-09-22.md`):
deliverable 1 has `classify_cumulative_delta` call `axis_r_verdict` directly instead of parsing the
renderer's output, and deliverable 4 publishes the below-floor divergence as its own input rather
than as the leg's `state`. **Only (iii) is left for item 4**, and it is small.

### C. A stale SVI clock voids the whole flow vote, silently

`stale_clock` is set when the volume clock's freshness meta is not `"live"`: bucket duration or
last-update age past `_SVI_STALL_SECONDS = 1800` (`context_engine.py:31`, `:596-606`). It makes SVI
a degraded DEFER. Then:

```python
# fusion.py:229-231
# Warming SVI (code-owned degraded state) => no flow vote, regardless of legs.
if svi is None or svi.degraded:
    return FlowVote(direction="NEUTRAL", vote=0, agreement="WARMING", quality=quality)
```

🔑 **Three separate problems in those three lines, and the second is the one that costs votes.**

1. It short-circuits **before the legs are examined**, so a healthy `cumulative_delta` loses its
   vote too. The panel drops from four to three over a fault in one leg of one dimension.
2. The reported `agreement` is the string `"WARMING"` **whatever the cause**. A stale clock, which
   is a feed fault, is indistinguishable downstream from a warm-up, which is normal and self-
   clearing.
3. **Nothing logs, alerts, or counts it.** The only durable trace is the `failure_class` column
   (`signals/repository.py:658`). The 24h digest aggregates `degraded_by_key` only
   (`monitoring/specialist_findings_digest.py:70-73`), never `failure_class`, so `stale_clock` and
   `warmup` are one number there and no threshold raises anything.

So the fault is invisible by three independent routes at once, and the diagnosis's *"without
reporting a fault"* is exact.

## Options

### A: should `volume_profile` vote?

| | Option | What it costs | What it buys |
|---|---|---|---|
| **A1** | Write the mech rule, re-add the key to `_DIM_OF_KEY` | A real design question: which developing-VA readings mean CONTINUATION and which mean REVERSAL. That is a doctrine call, not a coding one, and it needs its own evidence | A fourth non-flow vote, and the panel stops being three-wide |
| **A2** | Decide it never votes, and delete the dead path | One commit. The DEFER branch, the `fuse_shared_level` observable and the prose caveats all go | Honesty. The register stops carrying a dimension that cannot contribute |
| **A3** | Leave the code alone, report the gap once rather than per signal | Nearly nothing | Stops `developing_va_unimplemented` reading as a per-signal failure when it is a known unbuilt feature |

⚠️ **A1 collides with the candlestick sprint.** That plan adds CANDLES as a **fifth** vote, and its
V8 explicitly rewrites every prose file that says Volume Profile is *"never a fifth vote"* to say
*"never a sixth vote"*. Picking A1 means both land and the ledger goes to six. Picking A2 means the
candles wording is final as written.

### B-iii: the delta tie

| | Option | What it costs | What it buys |
|---|---|---|---|
| **B1** | Leave the tie at NEUTRAL | Nothing | Nothing. An honest abstention on a genuinely split read |
| **B2** | Break the tie by the shortest timeframe | Small | A vote where there is now none, on the timeframe closest to the entry. Same argument the candles plan makes for the 30m lean |
| **B3** | Break the tie by summed magnitude rather than by sign count | Small, plus a decision about which magnitude | Weights a strong disagreement over a weak one |

### C: the stale clock

| | Option | What it costs | What it buys |
|---|---|---|---|
| **C1** | Report the cause: split `STALE_CLOCK` from `WARMING`, log it, break it out in the digest | Small, and it changes **no** panel behaviour | ⭐ The measurement that tells you how often the panel is actually blind, and why. Nothing else answers that today |
| **C2** | Let a healthy `cumulative_delta` vote alone when SVI is degraded | Behaviour change on the live path. Needs the red test and a mutation pass | Recovers the flow vote in exactly the window it is currently lost. Risk: SVI is the stronger leg, and CVD alone may be noise. That risk is measurable only after C1 |
| **C3** | Treat a stale clock as a feed fault and suppress the signal | Behaviour change, and it **lowers the emission count** | Stops emitting on a knowingly blind panel |

⛔ **C3 conflicts with the standing constraint** that the win rate rises without the emission count
falling. It is listed to be rejected explicitly rather than silently.

### D: the vestigial weighting

| | Option | What it costs | What it buys |
|---|---|---|---|
| **D1** | Leave it. Every weight stays 1.0 | Nothing | Nothing |
| **D2** | Delete the unused weight machinery | One commit, and `fuse_shared_level` stays as the observable it already declares itself to be | A tally that reads as what it is, a count |
| **D3** | Make weights real, per dimension | A calibration with no data behind it today | Nothing yet. It is DE-76's question wearing a different hat |

## The recommendation, and it is mine

**Take C1 first and alone.** It is the only option here that produces a measurement, it changes no
behaviour, it cannot lower the emission count, and every other call on this page gets easier once it
has run for a week. Specifically: A1 versus A2 turns on how often three votes is really two, and C2's
risk is unquantifiable until the frequency of a stale clock is known.

**Then B-iii and D2 as cleanup**, on whichever answers the operator gives.

**A and C2 wait for C1's numbers.** Neither is urgent, and both are the kind of change that reads as
obviously right before the data arrives.

⚠️ **The attribution, per D298:** if the operator takes this order it stays mine, and what was
verified before offering it is that each item's blocking relationship holds. C1 is genuinely
independent of A, B and D; C2 genuinely depends on C1; A1 genuinely collides with the candles V8
wording and A2 genuinely does not.
