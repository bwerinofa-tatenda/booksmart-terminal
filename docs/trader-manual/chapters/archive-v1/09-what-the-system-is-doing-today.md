> # ⚠ SUPERSEDED FIRST DRAFT — DO NOT TRADE FROM THIS FILE
>
> This is the **first draft** of the trader manual, kept only as a record of what was believed
> before it was measured. **Parts of it are wrong in ways that could cost money** — the timing
> advice, the killzone windows and the dead-time verdict were all overturned by later measurement.
>
> **The current manual is `docs/trader-manual/chapters/`.** What changed and why is in
> `chapters/archive-v1/README.md`.

---

# Part 9 — What the system is actually doing today

**Revised 2026-08-04.** Every statement here was checked **by reading the code**, not recalled.

The first draft also claimed the running containers had been inspected. That claim has been
withdrawn: the container checks were run with stderr suppressed, and a suppressed error on a
wedged Docker engine produces empty output that is indistinguishable from "no override is set."
**An empty result from those commands is not evidence** — see §9.4, which has been corrected.

Re-verify before relying on any of it; the system is mid-transition and this chapter has a short
shelf life.

This is not an appendix. A trader acting on a surface that is not currently producing is trading
on nothing, and several surfaces described elsewhere in this manual — and in the older
documentation you may still have open — are dark right now.

---

## 9.1 The LLM is **in** the signal path — the first draft had this backwards

This was the manual's most consequential error and it is corrected here first.

`brief_mode` defaults to `"mech"` (`src/booksmart/config.py:393`), and the first draft concluded
from that setting alone that signals are generated mechanically with no model involved. **The
setting does not reach the signal path.** `brief_mode`'s occurrences in the orchestrator run from
line 1047 to line 2490 with nothing in between, while `generate_signal` spans 1401 to 2000 — the
whole of signal generation sits inside that gap, unguarded.

What actually happens:

- `orchestrator.py:1581` calls `_generate_text_with_fallback(..., generation_type="Signal")`
  **unconditionally**. There is no `brief_mode` check on it.
- Its raw output is parsed at `:1601` and the model's prose is assigned straight into the signal:
  `signal["bias_reasoning"] = text` (`:3626`).
- A **model veto is on by default** (`config.py:243`, `signal_veto_enabled: bool = True`).

So a model writes the reasoning you read, and a model can suppress a signal before you ever see it.

*What this changes for you:* **do not read signal prose as a readout of measured state.** It is
generated text. When it names a level, a reason or a bias, that is the model's phrasing of the
inputs, not a field looked up in the database — and the model can be confidently wrong in fluent
language. Verify anything load-bearing against the indicator itself. Equally, **a signal that
never arrived may have been vetoed rather than never triggered**; silence is not evidence that
nothing happened.

This also means the "mechanical" label is doing less work than it sounds like. What `mech` mode
removed is the **specialist commentary** (below). It did not remove the model.

---

## 9.1a The two things that are off

### The AI specialists are dark

`specialist_enabled` defaults to `False` (`config.py:278`). The first draft added "and no container
sets `AI_SPECIALIST_ENABLED`" — **that half is withdrawn**, for the reason in the header: the
container check produced empty output from a command whose failure was suppressed. The `config.py`
default is verified; the deployed state is not.

*What this changes for you:* the specialist doctrine in this manual is still correct — it
describes real market behaviour and it is the best-sourced material we have. But the *specialist
commentary* is not appearing on your surfaces. You are reading the underlying indicators
yourself. Everywhere this manual says "the system shows you X," check that X is one of the
indicators rather than one of the specialist write-ups.

> **And it is worse than losing the commentary.** The live loop reads
> `get_live_specialist_bias()` and **`continue`s before signal generation** (`main.py:5044-5062`).
> With the specialists off there is no bias, so every slot skips and **nothing emits on any
> product** — a total emission blackout, not a downgrade to templated text. That matches the
> observed silence: no signals of any type across all three products since 2026-07-30.
>
> **So if your screen has been quiet, that is the reason — not the market.** A working-tree change
> re-enabling the specialists exists but is not confirmed deployed, and the Docker engine was
> returning 500s when this was written, so **the current runtime state is genuinely unknown.**
> Check §9.4 before concluding anything from an absence of signals.

### `VALUE_REJECT` cannot fire

`value_reject_enabled` defaults to `False` (`config.py:346`). The trigger is unproducible on the
default. (The first draft also asserted no container sets `AI_VALUE_REJECT_ENABLED`; that rested on
the same unreliable check and is withdrawn — see the header.)

*What this changes for you:* value-area rejection is the entry condition for Card 1, and **you must
read rejection off the volume profile yourself.** Do not wait for a `VALUE_REJECT` event — it will
never arrive. Downstream, the recipe that depends on it cannot fire either.

Two further points the first draft missed:

- It called Card 1 "the manual's strongest measured edge." **That is no longer true** — C-021 was
  demoted to `MEASURED — NOT ESTABLISHED` on 2026-08-04 (Part 4 §4.4). The manual holds no
  established directional edge.
- `VALUE_ACCEPT`, which *is* producible, **is not the complement of `VALUE_REJECT` and is not an
  acceptance detector.** It fires on price being outside the value area — which is Card 1's *entry*
  condition, not its invalidation (C-051, Part 4 §4.3). Reading it as "value has accepted here"
  inverts the trade. **The system has no acceptance test and no rejection test at all.**

---

## 9.2 The killzone boxes on your chart

The **per-zone slot machinery** — `KILLZONES`, `KZ_MULTIPLIERS` — no longer exists in the backend,
and the only surviving definition of the fourteen windows is the Pine script on your chart, whose
header cites a Python symbol that has been deleted.

Two corrections to how the first draft put this:

1. **The killzone module is not gone.** `src/booksmart/killzones/scheduler.py` still exists,
   carrying `KILLZONE_SOURCE_TZ`, a `KillzoneScheduler` and a **four-session** model. What was
   removed is the per-zone weighting table, not the subsystem. Saying "it does not exist in the
   backend at all" overstates it — and the grep in §9.4 does return hits (`killzones.pine:4` and
   `:116`), so an empty result would itself be the surprising outcome.
2. **The "boxes sit an hour away" claim is withdrawn.** That was written before the timing study
   ran, and the study overturned it (`findings/timing-provenance.md:170-176`). Graded against six
   months of bars, the US-Eastern reading puts **ASIA1 at 0.01× concentration — entirely inside the
   CME maintenance halt**, which is absurd for a killzone and is strong evidence the schedule was
   *designed* in CAT. The fixed-UTC+2 Pine is closer to the original intent than a re-anchored
   version would be. **Do not re-anchor it.**

Neither correction rescues the boxes, and that is the point: they are measurably poor windows
under **either** reading of the clock — see Part 2 §2.6.
Three or four of the fourteen select volume; the rest are dead time for ES and NQ, and the
highest-weighted window of the lot measures 0.37× on ES.

**Use the measured windows in Part 2 §2.2. Treat the boxes as decoration.**

---

## 9.3 A stop may arrive that you did not choose

The first draft told you to assume no stop arrives. **The hazard is the opposite**, and it is
worse in that direction.

Downstream of the model parse, a mechanical fill-in runs when the parsed plan left `stop_loss`
empty (`orchestrator.py:3707`, reached from `:3623` ← `:1601`). It derives a stop and a target
ladder from a **single short recent window**, by a fixed multiple, with no reference to the
structure you are trading. And:

> **Nothing on the wire marks it as a placeholder.** The targets are visibly a ladder; the stop is
> a bare price, indistinguishable from a considered one. **You cannot tell them apart.**

Three durable facts, deliberately stated without the constants — the multiples and the window
length in the code today are temporary and are being replaced as this is written:

- **The multiple has no basis.** The operator confirms the current stop multiple was **eyeballed**.
  That is operator-sourced fact, not an inference from the code.
- **The stop and T1 come from the same multiple of the same quantity, so R = 1.000 exactly** by
  construction. Any such signal auto-passes an "R ≥ 1" check, which means passing that check tells
  you **nothing**.
- **Whether this has ever executed on live data is UNKNOWN.** It may be inert.

Because the last point is unresolved, the rule has to be safe under both branches:

> **Place your own stop, from the noise band, before you enter — every time.** If one arrives with
> the signal, it neither replaces nor confirms yours.

Part 8 §8.1 tells you how to size it and §8.6 gives the full account.

---

## 9.4 How to re-check any of this yourself

None of the above requires reading a document. Each is one command:

```bash
# Are specialists on? Can VALUE_REJECT fire?
grep -n "specialist_enabled\|brief_mode\|value_reject_enabled" src/booksmart/config.py

# Does any container override those defaults? (redacted — never print env values)
# NOTE: no 2>/dev/null. If this errors, you must see the error.
docker inspect booksmart-booksmart-1 --format '{{range .Config.Env}}{{println .}}{{end}}' \
  | grep -iE "SPECIALIST|BRIEF_MODE|VALUE_REJECT" | sed 's/=.*/=<set>/'

# Does the per-zone killzone system still exist? (expect hits in killzones.pine, and
# note that src/booksmart/killzones/scheduler.py exists regardless)
grep -rn "KILLZONES\|KZ_MULTIPLIERS" src/
```

A default in `config.py` is only half the answer — a container can override it. Check both.

> **Empty output is not a passing result.** The first draft ended this section with "if the grep on
> the container returns nothing, the default stands." **That is wrong, and it is how this chapter
> came to assert the containers had been inspected when they had not.** Every check above has
> *empty* as its pass condition, which is exactly the shape that fails silently: a wedged Docker
> engine, a mistyped container name, or a suppressed error all produce the same empty output as a
> genuine "no override set."
>
> Before you believe an empty result, prove the command worked — run the `docker inspect` **without
> the grep** first and confirm it prints a list of environment variable names. **Never suppress
> stderr on a verification.** And note that `brief_mode` has been dropped from the first grep's
> purpose here: whatever it is set to, it does **not** gate the signal path (§9.1), so reading it
> answers a different question than the one you are asking.

---

## 9.5 Not verified in this pass

Listed so that absence is not mistaken for confirmation:

- **Which products are live versus observing.** The relaunch put GC on live enforcement with ES
  and NQ observing, but that was not re-checked here and may have moved.
- **Whether the mechanical stop placeholder has ever executed on live data.** This is the single
  highest-value check outstanding, and §9.3 is written to be safe whichever way it resolves.
- **Any container-level state.** The env checks in §9.4 were run with stderr suppressed and their
  empty results carry no information. Every "no container overrides it" statement in the first
  draft rested on them. Treat the `config.py` defaults as the only verified layer.
- **Whether the news pipeline is delivering** for each product.
- **Data feed health.** ES and NQ tick-feed uptime was previously measured at **68–74%**, with 299
  reconnects and multi-hour outages, and minute-bar backfill fills the history in afterwards so the
  gaps are invisible in hindsight. Not re-measured. **A dropped feed and a quiet market look
  identical on the chart** — this is an operational risk, not a data-quality footnote (Part 8 §8.7).
- **Which contract each product is pointed at.** GC ran four days dark on a stale front-month pin
  and was repointed on 2026-08-03. Near a roll, confirm the contract before trusting a level built
  on it.
