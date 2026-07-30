# Signals + specialists without an LLM — what shipped, what didn't, where the risk is

**Commit `51ce0ab`, 2026-07-30.** Operator ruling: signals and specialists must work with no
LLM; switch it off now with no replacement; a later sprint mechanizes the lot. Tests and
verification were **explicitly waived** to get the deploy moving. This file is the record of
that trade.

---

## What changed (3 things, 2 files)

| # | Change | File |
|---|---|---|
| 1 | `brief_mode` default `"shadow"` → `"mech"` | `config.py` |
| 2 | New `AI_SPECIALIST_ENABLED`, default `False`, gating both specialist cycle builders | `config.py`, `ai/orchestrator.py` |
| 3 | New `_fill_mechanical_trade_plan` — ATR stop + targets | `ai/orchestrator.py` |

**Why 3 was necessary.** The trade plan has only ever come from LLM prose. `_extract_trade_plan`
regex-scrapes `Entry Zone:` / `Stop Loss:` / `T<n>:` lines, and `signal["stop_loss"]` has exactly
one writer in the entire tree: `stop_match.group(1)`. `mech_directive.py` synthesizes **no** price
geometry — zero matches for `stop`, `target` or `atr`. So 1 and 2 alone would have emitted
directional LONG/SHORT signals with `stop_loss=None` and `targets=[]`. A signal with no risk
defined is worse than no signal.

**The geometry.** Stop = **1.5×** the live 15-minute range. Targets rise with the target number at
**1.5× / 3.0× / 4.5×**, which lands them on 1R / 2R / 3R against that stop. One set of multiples
for all three products, because the range input is already per-product.

**What "15m ATR" actually is here.** `ladder["15m"]["range_points"]` (`tracker.py:414`) — **one**
window's high-low travel, *not* an average of them. No averaged ATR exists anywhere in this
codebase; the `[ATR x0.836]`-style tags in the templates are the author's arithmetic in comments,
not code. The single-window range is the deliberate placeholder. A real ATR is the sprint's job.

**The safety property.** It only ever fills a field that is still empty. When the brain is on and
did emit a plan, every branch is skipped and the LLM path is byte-unchanged. Any missing input —
no instrument, no ladder, no `15m` row, no price — leaves the signal exactly as parsed. It cannot
raise into the signal path.

---

## What I verified

- Both files compile; `load_ai_config()` reads `brief_mode=mech`, `specialist_enabled=False`.
- The filler exercised by binding the real method to a stub: LONG at 2000 with a 10-point range →
  stop 1985, targets 2015 / 2030 / 2045. SHORT mirrors it. **LLM-supplied values survive
  untouched.** An empty ladder leaves `None` / `[]`.

## What I did NOT do

- **No unit tests. No mutation checks. No full-suite run.** Waived by the operator. The suite is
  4621 tests and was green at `aef12cd`.
- **No runtime check that any of this is reachable in the live process.** See risk 1 — this is the
  one that matters.

---

## Risks, worst first

### 1. The ATR filler may never run — it could ship completely inert

I verified the filler works when called. I did **not** verify that `brief_mode="mech"` still routes
through `_parse_signal_response`, which is the only place it is wired in (`orchestrator.py:3602`,
single call site at `:1601`). If mech mode builds the brief by a path that doesn't reach that
method, the stop is never filled and signals go out with `stop_loss=None`.

This is exactly the failure that nearly shipped in #120 — a value moved in a file the runtime never
reads. **Check this first, in the running container, before trusting any of it:**

```bash
docker exec booksmart-timescaledb-1 psql -U booksmart -d booksmart -tAc \
  "SELECT product, signal_type, stop_loss, jsonb_array_length(COALESCE(targets,'[]'::jsonb))
   FROM booksmart_data.signals
   WHERE signal_type IN ('LONG','SHORT') AND created_at > now() - interval '6 hours'
   ORDER BY created_at DESC LIMIT 10;"
```

A directional row with `stop_loss` NULL ⇒ **the filler is not reachable; treat the switch as
broken and set `AI_BRIEF_MODE=shadow` to restore the brain.** (Column/table names here are
unverified — I did not query the DB. Adjust to the real schema.)

### 2. Two unverified key guesses inside the filler

- `context.get("instrument")` — the key exists in this file (`:1094`) but I did **not** confirm it
  is populated in the `ctx` passed at `:1601`.
- The entry-price fallback tries `"price"`, `"last_price"`, `"current_price"` **in that order and
  they are guesses.** I never confirmed any of them is the real key.

Either miss makes the filler a silent no-op, which is failure mode 1 by another route. Both are
cheap to settle with one log line or one debugger stop.

### 3. Specialists: the gate may be a no-op in prod, or may starve the live signal loop

`_build_specialist_bias_cycle` already returns early when `_specialist_runtime is None`, and a
comment at `:1138` says that condition **means this is the prod orchestrator**. If that is still
true, prod specialists were already dark and my gate changes nothing there. But `:1147-1152` says
the sole live prod signal loop is `specialist_live_signal_loop`, calling `generate_signal` **with a
`macro_brief_override` that is the fused specialist directive** — and notes the surrounding gate
"predates the specialist-always-on promotion". Those two comments cannot both be current.

So one of these is true and I do not know which:
- specialists were already off in prod → the gate is inert, no impact; or
- specialists feed the live loop → the loop now gets **no directive**, and how `generate_signal`
  behaves with `macro_brief_override=None` is unexamined.

**Resolve this before the next signal window.** It is the difference between a no-op and silently
changing the live emission path.

### 4. The suite will almost certainly go red

Any test asserting `brief_mode == "shadow"`, or exercising a specialist cycle end-to-end, now
fails. That is expected from a default flip, not evidence of a new defect — but it means **the next
session cannot use suite-green as a baseline** until these are triaged. Per the standing note, a
red suite is normally *yours*; this is the documented exception.

### 5. ATR targets ignore the level menu entirely

`construction.py` assesses targets against the heatmap menu — H9 duplicate-magnet, T1 distance, P4.
Mechanical targets are pure arithmetic off the entry and know nothing about magnets or blocks, so
they will land wherever. Two consequences: construction gates may reject them at a rate nobody has
measured, and `_clamp_targets_to_blocks` will now be clamping placeholder prices. Unmeasured, not
necessarily wrong.

### 6. mech mode's own evidence is thin

The mech-vs-brain divergence check has been running against an effectively empty menu, so
`construction.divergence` fired about twice in ten days. Do not read that quiet history as mech
mode having been validated — it hasn't been. It is the switch the plan built, not a switch the
evidence endorsed.

---

## To reverse

Either half independently, no code change:

```
AI_BRIEF_MODE=shadow          # brain back on the canonical signal path
AI_SPECIALIST_ENABLED=true    # specialist lane back on
```

Both resolve at container **create**, so a recreate is required, not a restart.
