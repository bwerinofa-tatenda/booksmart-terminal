# The slot LLM budget and its calibration

The five constants at the top of `src/booksmart/ai/orchestrator.py` that bound how
much of a signal slot the LLM stages may consume. This document is their derivation.
It was moved here verbatim from the comments that carried it, under the comment
budget adopted 2026-08-26 (D429), because five constants of measured calibration do
not fit in the code and do not fit in a decision-log table cell either.

The defect itself is **S09** in `docs/bug-register-2026-07-24.md`. That row carries
the diagnosis. This carries the numbers the fix was set on.

**A move is APPENDED here, never rewritten.** If a constant is retuned, add the new
derivation below the old one and say what it supersedes. Nothing here is edited in
place, because the code that cites it is citing what was measured, not what is
currently believed.

## The failure

One `generate_signal` call runs up to THREE fallback chains: the cold-start macro
brief, the micro, and the veto. Each retries a provider list with no shared clock.

On **2026-07-20** the 6-entry micro chain hit the providers' own 120 s httpx timeout
six times in a row. **39 attempts landed at 720.0 to 720.3 s**, which is exactly
6 x 120 s, on a **600 s slot**. A cycle that outlives its slot eats the following
slot's turn, and the loop's cursor wind-forward then discards that boundary without
a trace.

The fix is one deadline for the WHOLE call, shared by every chain inside it.

## Where the deadline lives, and why

`_LLM_SLOT_DEADLINE` is a `ContextVar`, not an instance attribute, so the deadline is
scoped to the asyncio task that set it. A task started from inside a budgeted call
inherits a COPY of the context, and anything running on another task, or on this
orchestrator outside `generate_signal`, reads the `None` default and stays unbounded.

**The hourly specialist brief is NOT such a caller.** It runs on
`specialist_shadow_orchestrator`, a DIFFERENT instance that is never handed
`signal_interval_seconds` and so carries a `None` budget regardless. The `ContextVar`
is belt-and-braces for any future in-process caller, not the load-bearing isolation
for the brief.

## `_LLM_SLOT_BUDGET_FRACTION` = 0.8

The fraction of the configured slot interval the LLM stages may consume. At the
production 600 s interval this is **480 s**.

Measured over the 2026-07-21 to 2026-07-24 window, **n = 1,254 rows**: max **394.9 s**,
p99 **246.0 s** for all rows and **182.8 s** for LLM-bearing rows.

⚠️ **The "p99 327.6 s" that used to sit in the code comment does not reproduce on any
slicing of that window.** It is not carried forward.

480 s is therefore above the worst working cycle, while leaving at least 20% of the
slot for the non-LLM tail (parse, emission decision, persistence, broadcast) and for
the next slot to start on time. Across the whole **6,668-row** attempt history only
**6** productive cycles ever exceeded 480 s, and **4** of those exceeded 600 s too,
so they were already stealing the next slot.

Because the budget is strictly below the interval, a loop that has fallen behind
CATCHES UP by `(1 - fraction) x interval` every cycle instead of drifting further.

## `_CHAIN_MIN_ATTEMPT_SECONDS` = 15.0

A fail-fast floor. An attempt with less than this left cannot finish, so starting it
only guarantees a mid-flight cancellation with a `CancelledError` in place of a
diagnosable reason.

⚠️ **The reading this replaced was wrong.** The 8 fastest rows in `signal_attempts`
are all NO_SIGNAL, which is ONE LLM call because the veto is skipped for NO_SIGNAL,
so the old "8.5 s for TWO LLM calls" figure was measuring a single call. The fastest
genuine two-chain row is **42.75 s** (EMITTED minimum, n = 278) and the fastest single
call is **7.1 s**.

15 s remains the right floor either way. It is the conservative "a single call could
still land" threshold.

## The two reserves COMPOSE rather than double-count

Two things must survive a slow chain, and the budget is spent under two rules:

- the **VETO reserve** is subtracted from the deadline the macro and micro chains see,
  so budget still remains when the veto is reached. It is a tail reserve, applied
  once, across chains.
- the **per-ATTEMPT cap** bounds a single provider call inside ONE chain, so one hung
  attempt cannot consume that chain's whole allowance and delete its fallbacks. It is
  an intra-chain cap, applied per attempt.

### `_VETO_RESERVE_SECONDS` = 120.0

Not a guess. Three independent readings put it at 120 s:

1. It is exactly the wall clock the providers that configure one already allow
   themselves: `httpx.AsyncClient(timeout=120.0)` in the Grok, DeepSeek, OpenRouter
   and Alibaba paths. So a veto attempt is never started with less time than the
   provider itself may take.
2. It is about **3.9x the veto's MEASURED marginal cost** on the live instrument.
   GCQ6 directional rows, where the veto ran, sit **31.2 s** above NO_SIGNAL rows,
   where it was skipped, at p50 (**61.1 s** against **29.9 s**), and **31.1 s** above
   them at p90 (**119.5 s** against **88.4 s**).
3. Every one of the **65 VETOED rows** completed its ENTIRE pipeline, macro plus micro
   plus veto, inside **103.5 s**.

Cost of the reserve: macro and micro get **360 s** at the production cadence, and only
**5 of 278** EMITTED rows and **25 of 4,561** NO_SIGNAL rows in the whole 6,688-row
history ever ran longer than that in TOTAL, veto and non-LLM tail included.

### `_VETO_RESERVE_MAX_FRACTION` = 0.25

The reserve is never more than this share of the budget, so a short configured cadence,
or a test running on a 1 s interval, cannot hand the entire budget to the veto and
starve the micro chain that produces the signal. At the production 600 s interval the
two rules coincide exactly: `0.25 x 480 s = 120 s`.

### `_CHAIN_ATTEMPT_CAP_SECONDS` = 150.0

The greedy "this attempt may use everything that is left" split deletes the fallback
chain outright: one hung attempt eats the budget and no second provider is ever tried.

150 s sits **25% ABOVE** the 120 s the timeout-configuring providers allow themselves,
so a merely slow but healthy provider always trips its OWN timeout first and this cap
never truncates it. It exists for the providers that configure **no wall clock at
all**, `ClaudeProvider` (`anthropic.AsyncAnthropic`) and `GeminiProvider`
(`genai.Client`), both reachable through `PROVIDER_ALT_MODELS` and
`CROSS_PROVIDER_FALLBACK`, and for a server that dribbles bytes forever without
tripping httpx's per-phase timeout.

## `SlotBudgetExhausted` is a distinct class on purpose

`record_attempt` persists `type(exc).__name__` in `error_class`, so a budget-abandoned
slot is queryable on its own (`where error_class = 'SlotBudgetExhausted'`) instead of
hiding among the generic `RuntimeError` chain exhaustions. There were **678** of those
in the 5 days to 2026-07-24, and **1,761 of the 6,688 rows** overall, against which the
ONLY other populated class is `NO_CURRENT_SPECIALIST_BIAS` (**20**).

`error_class` has been populated for as long as the table has existed. `error_message`
only landed at `0d5a3e4` and is still NULL in ALL 6,688 live rows, because every one of
them predates that deploy, so the class is the trace with a proven write path.

It subclasses `RuntimeError`, which leaves every existing `except Exception` and
`except RuntimeError` unchanged.

## `VETO_UNAVAILABLE`: the veto failing closed

`_veto_signal` returns `None` for PASS and a reason string for VETO, so a swallowed
exception used to return `None` and become INDISTINGUISHABLE from a clean PASS:
`veto_reason` NULL in the attempt row, `veto_fired` False in `decide_emission`, the P1
penalty (-0.5 to -3.0, scaled by corroboration) silently absent, and the B1 hard block
unable to fire.

**On the enforce path that flips real GATED decisions to EMITTED.** Run end to end
against the real `decide_emission` with a budget-starved veto, the SAME cycle produced
`EMITTED / emit=true / P1 0.0 / veto_reason NULL` before and
`GATED / emit=false / P1 -0.495 / veto_reason 'VETO_UNAVAILABLE'` after.

The third return value keeps the `str | None` signature, so no caller or test churn,
while making "the veto did not run" a distinct, greppable state. It is a plain string
so it flows unchanged into the `veto_reason` COLUMN as a durable marker and into
`EmissionInputs.veto_reason`, where `veto_fired = inputs.veto_reason is not None` makes
P1 and B1 behave as if the veto had fired.

The score penalty alone is not a guarantee, so the enforce path additionally hard-blocks
on `_VETO_UNAVAILABLE_GATE`. See `generate_signal`.
