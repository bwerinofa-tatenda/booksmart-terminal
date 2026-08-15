# Implementation plan — `OWN_PAYLOAD_KEYS` (full specialist own-payload + cache-digest fix)

**Status:** ✅ **IMPLEMENTED.** Corrected 2026-08-15. ~~ready for implementation.~~ `OWN_PAYLOAD_KEYS` is at `src/booksmart/ai/specialists/registry.py:265` with its invariants at `:355-361`, wired through `runtime.py:53, 635, 643, 701`, and both prompt swaps are applied. **Two items from this plan are still genuinely open**: the cache-thrash measurement at `:186-192`, which needs one query against production `system_metrics` and nothing else, and delivering the options UOA plus calendar payload at `:68-72` and `:293`, which is unstarted and unblocked. **Reviewer:** GPT-5.5 @ xhigh (adversarial review after implementation).
**Branch:** `specialist-runtime`. **Owner of this plan:** Opus (audit/council). **Mode for implementer:** surgical; tests green before/after.

---

## 0. Why this exists (the bug + the design gap)

`src/booksmart/ai/specialists/__init__.py` imports **and** re-exports `OWN_PAYLOAD_KEYS`
(`__init__.py:39`, `:53`) from `registry.py`, **but `registry.py` never defines it**. As committed at
HEAD this makes the whole `booksmart.ai.specialists` package raise:

```
ImportError: cannot import name 'OWN_PAYLOAD_KEYS' from 'booksmart.ai.specialists.registry'
```

That import is reached from `main.py:1711`, `main.py:1726`, and `orchestrator.py:1224` — i.e. the moment
both `signal_shadow_enabled` and `specialist_enabled` are true (the "go live" path), startup/the
specialist cycle crashes. It is currently masked only because those flags are off (specialists dark).
Introduced by commit `2af5cc9` ("Address specialist-runtime review nits"); never backed by a definition.

`OWN_PAYLOAD_KEYS` was evidently meant to be the **multi-key own-payload map** — the plural of the
existing single-key `OWN_INPUT`. Building it (rather than deleting the dead export) fixes three things:

1. **Payload completeness.** The runtime renders only the single `OWN_INPUT` slice into each
   specialist prompt (`runtime.py:526`, `:551-553`). For `liquidity` and `options` the suite is spread
   across *many* ctx keys, so those two prompts ask for data they never receive → hallucination
   (audit findings #2 / #3). The richer map delivers the whole suite.
2. **Cache-staleness (the dangerous one).** The on-change cache hashes only the single `OWN_INPUT`
   slice into `_state_digest` (`runtime.py:528-536`, consumed at `:372-387`). So a `liquidity` finding
   is reused as long as `heatmap_key_levels` is unchanged **even if `heatmap_dynamics`,
   `level_reaction`, or absorption shifted** → a stale read can ride through a real book event.
   Hashing the full payload invalidates correctly. (Cross-inputs are already in the cache key —
   `runtime.py:372,477-491` — only own-state is under-hashed.)
3. **Separation of concerns.** `OWN_INPUT` is the cheap **no-call gate** ("is the primary signal
   present? else DEFER without an LLM call" — `adapters.py:505-516`, `registry.py:258-262`).
   `OWN_PAYLOAD_KEYS` is the **render + digest** set. Conflating them is why the gate key became the
   entire payload.

**This plan implements the full fix (define + wire). It also resolves the ImportError** (defining the
symbol makes the existing import valid). If you only need an emergency unbreak, the fallback is to
delete `OWN_PAYLOAD_KEYS` from `__init__.py:39` and `:53` — but do NOT do both; this plan supersedes it.

---

## 1. Design

- `OWN_INPUT[key] -> str` : unchanged. Stays the single **gate** key. The no-call DEFER in
  `assemble_cross_inputs` / `_own_input_present` keeps reading `OWN_INPUT` only.
- `OWN_PAYLOAD_KEYS[key] -> tuple[str, ...]` : **new**. The full ordered set of ctx keys rendered into
  the specialist's evolution block and hashed into the cache digest. **Invariant:** `OWN_INPUT[key]`
  must be a member of `OWN_PAYLOAD_KEYS[key]` (the gate key is always part of the payload).
- For the 5 consolidated specialists (`svi`, `cumulative_delta`, `buysell_program`, `volume_profile`,
  `large_trades`) the suite already lives in one ctx dict, so `OWN_PAYLOAD_KEYS[key] == (OWN_INPUT[key],)`
  — no behavioural change. **The map only diverges for `liquidity` and `options`.**
- `flow_analyst` stays special-cased: its own state is the injected `FlowAnalystStateAdapter` render
  under `_FA_STATE_CTX_KEY`, not a ctx slice. Leave it on the single injected key.

### ctx-key availability (verified against `context_engine.py`)

| Specialist | OWN_PAYLOAD_KEYS (proposed) | All keys in ctx today? |
|---|---|---|
| liquidity | `heatmap_key_levels`, `heatmap_targets`, `heatmap_dynamics`, `heatmap_removed_levels`, `cob_blocks`, `level_reaction`, `absorption_sweeps`, `absorption_at_levels` | **Yes** — all set in `context_engine.py:85,104-115,127,151` |
| options | `hedging_pressure`, `options`, `options_0dte` | **Yes** — `context_engine.py:168` + the hedging/options dicts |
| (other 6) | `(OWN_INPUT[key],)` | Yes |

> **Out of scope here (dependent follow-up):** the `options` prompt also wants **UOA** and the macro
> **`<calendar>`** block. Those are **not ctx keys** (`_uoa_summary` / `calendar` are not populated by
> `context_engine`; UOA reaches the macro brief as a separate `uoa_summary_text` param). Delivering
> them is the separate "deliver options UOA + calendar" task in `tasks/todo.md`. **Do not invent ctx
> keys for them in this plan.** The options prompt guard therefore keeps its UOA/calendar caveat (see §4).

> **Implementer: verify each proposed key name against `context_engine.py` before finalising the dict.**
> Use the exact key strings `context_engine` writes. If a key is conditionally absent, that is fine —
> the render/digest code below tolerates missing keys (renders nothing for them).

---

## 2. Code changes

### 2.1 `src/booksmart/ai/specialists/registry.py` — define the map

Add immediately AFTER the existing `OWN_INPUT` dict (after `registry.py:272`):

```python
# Each key's FULL own-payload — the ordered ctx keys rendered into the evolution
# block AND hashed into the on-change cache digest. OWN_INPUT (above) stays the
# single no-call GATE key; this is the render+digest set. Invariant enforced in
# assert_matrix_consistency: OWN_INPUT[key] is always a member of OWN_PAYLOAD_KEYS[key].
# For consolidated suites the tuple is just (OWN_INPUT[key],); it only widens for
# liquidity and options, whose suites span multiple ctx keys.
OWN_PAYLOAD_KEYS: dict[str, tuple[str, ...]] = {
    "svi": ("svi",),
    "cumulative_delta": ("delta",),
    "buysell_program": ("program",),
    "liquidity": (
        "heatmap_key_levels",
        "heatmap_targets",
        "heatmap_dynamics",
        "heatmap_removed_levels",
        "cob_blocks",
        "level_reaction",
        "absorption_sweeps",
        "absorption_at_levels",
    ),
    "volume_profile": ("volume_profile",),
    "large_trades": ("large_trades",),
    "options": ("hedging_pressure", "options", "options_0dte"),
    "flow_analyst": ("FlowAnalystStateAdapter",),
}
```

Then extend `assert_matrix_consistency()` (`registry.py:311`) with, at the end of the function:

```python
    # OWN_PAYLOAD_KEYS covers every specialist, is non-empty, and always contains
    # the OWN_INPUT gate key (so a state change in the gate field still invalidates).
    assert set(OWN_PAYLOAD_KEYS) == set(SPECIALISTS), (
        "OWN_PAYLOAD_KEYS must cover exactly the SPECIALISTS roster"
    )
    for key, payload in OWN_PAYLOAD_KEYS.items():
        assert payload, f"{key}: OWN_PAYLOAD_KEYS is empty"
        assert OWN_INPUT[key] in payload, (
            f"{key}: OWN_INPUT gate key {OWN_INPUT[key]!r} must be in OWN_PAYLOAD_KEYS"
        )
```

### 2.2 `src/booksmart/ai/specialists/runtime.py` — render + digest the full payload

Import the new map (extend the existing import at `runtime.py:49`):

```python
from booksmart.ai.specialists.registry import (
    OWN_INPUT,
    OWN_PAYLOAD_KEYS,
    # ... existing imports ...
)
```

Replace `_own_slice` / `_state_digest` / `_render_evolution_block` (`runtime.py:512-553`) with:

```python
    @staticmethod
    def _own_payload(key: str, ctx: dict) -> dict:
        """The key's FULL own-suite payload: an ordered {ctx_key: value} dict over
        OWN_PAYLOAD_KEYS[key]. flow_analyst's state is the injected adapter render
        (not a ctx slice). Missing keys render as None (the gate already DEFERs when
        the OWN_INPUT primary is absent, so a partial suite is expected and safe)."""
        if key == "flow_analyst":
            return {_FA_STATE_CTX_KEY: ctx.get(_FA_STATE_CTX_KEY)}
        payload_keys = OWN_PAYLOAD_KEYS.get(key) or (OWN_INPUT.get(key, key),)
        return {k: ctx.get(k) for k in payload_keys}

    @staticmethod
    def _state_digest(key: str, ctx: dict) -> str:
        """Wall-clock-FREE projection of the key's FULL own payload (cache substrate).

        Hashes EVERY OWN_PAYLOAD_KEYS field (not just the OWN_INPUT gate key), so a
        change in any meaningful own field — e.g. liquidity heatmap_dynamics or
        level_reaction — invalidates the cache. Excludes the timestamp so a stable
        payload reuses across cycles.
        """
        return repr(SpecialistRuntime._own_payload(key, ctx))

    @staticmethod
    def _render_evolution_block(key: str, ctx: dict) -> str:
        """Render the key's OWN evolution snapshot for this cycle (prompt trail).

        Each payload field is rendered as a labelled <field name="..."> so the model
        can address fields by name instead of parsing one opaque repr() blob.
        """
        ts = ctx.get("timestamp") or ""
        stamp = SpecialistRuntime._freshness_stamp(key, ctx)
        payload = SpecialistRuntime._own_payload(key, ctx)
        fields = "\n".join(
            f'  <field name="{name}">{value!r}</field>' for name, value in payload.items()
        )
        return f'<evolution key="{key}" ts="{ts}"{stamp}>\n{fields}\n</evolution>'
```

**Do not change** `_own_input_present` (`adapters.py:505-516`) or `assemble_cross_inputs`'s no-call
path — the gate stays on `OWN_INPUT`. **Do not change** `_cache_key` (`runtime.py:477-491`); it already
folds `own_state` + cross-inputs.

> **Cache-thrash note (call this out in the PR).** Widening the digest to `liquidity`'s high-churn
> fields (`heatmap_dynamics`, `level_reaction`) can raise the LLM call rate (more invalidations). The
> `refresh_seconds` TTL still bounds calls (`runtime.py:380`), and the panel is concurrency-capped, so
> worst case is one recompute per refresh window. **After rollout, measure the specialist call/cache-hit
> gauges for `liquidity`.** If it thrashes, the mitigation is a *quantised projection* in `_own_payload`
> for the high-churn keys (e.g. round prices to the $2 grid, drop volatile sub-fields) — design that
> only if the data says it's needed; do not pre-optimise.

### 2.3 `__init__.py`
No change — it already imports/exports `OWN_PAYLOAD_KEYS`. Defining it in §2.1 resolves the ImportError.

---

## 3. Tests (add/extend; run in Docker)

1. **Import resolves:** `python -c "import booksmart.ai.specialists"` — no ImportError.
2. **New** `tests/ai/test_specialist_payload_keys.py`:
   - `assert_matrix_consistency()` passes (covers the new invariants).
   - `OWN_INPUT[key] in OWN_PAYLOAD_KEYS[key]` for all keys.
   - **Cache-staleness regression:** build a `ctx` with a stable `heatmap_key_levels` but a *changed*
     `heatmap_dynamics`; assert `SpecialistRuntime._state_digest("liquidity", ctx_a) !=
     _state_digest("liquidity", ctx_b)`. (Pre-fix this would be equal — that is the bug.)
   - **Render:** `_render_evolution_block("liquidity", ctx)` contains
     `<field name="heatmap_dynamics">` and `<field name="level_reaction">`.
   - **Consolidated unchanged:** `_own_payload("svi", ctx)` has exactly one key (`svi`).
3. Re-run existing: `tests/ai/test_specialist_prompts.py tests/ai/test_specialist_contract.py
   tests/ai/test_specialist_assembler.py tests/ai/test_specialist_panel.py
   tests/ai/test_specialist_runtime_guard.py`.
4. `python -m ruff check src/booksmart/ai/specialists/registry.py src/booksmart/ai/specialists/runtime.py`.

---

## 4. Prompt updates — VERBATIM (apply ONLY after §2 is live so prompt matches delivery)

The current prompts carry a "PAYLOAD REALITY" guard that says the rich fields are **not** delivered.
Once §2 delivers them, swap the guard. **Apply these exact replacements.**

### 4.1 `skills/specialists/liquidity.md`

**FIND THIS EXACT BLOCK and REPLACE IT:**

```
PAYLOAD REALITY — READ BEFORE APPLYING THE DOCTRINE ABOVE
Your delivered payload is: (own) the heatmap KEY LEVELS only; (cross-inputs) a cumulative-delta
signed-volume + reward_check read, and an absorption HELD/BROKEN read. You do NOT currently
receive `liquidity_markers` (active stacking/pulling), tiered `liquidity_targets`,
`heatmap_dynamics`, `heatmap_removed_levels` / phantom-pull flags, COB blocks, `persistence_8h`,
or the `level_reaction` S1/S2/S3 lifecycle. Do NOT fabricate stacking/pulling, phantom-pull,
tiered-target, or terminal rejection/break narratives you were not given. Lean on the key levels +
delta-reward + absorption you DO have; when a doctrine input above is absent from your payload,
treat it as unavailable and DEFER/hedge rather than invent the missing book dynamics.
```

**WITH THIS EXACT BLOCK:**

```
PAYLOAD REALITY — WHAT YOUR EVOLUTION BLOCK DELIVERS
Your own-state payload delivers, each as a labelled <field>: `heatmap_key_levels`,
`heatmap_targets` (tiered targets), `heatmap_dynamics` (active stacking vs pulling),
`heatmap_removed_levels` (`pulled` = vanished/phantom vs `swept` = consumed by prints),
`cob_blocks`, `level_reaction` (the TRACKING→APPROACH→TEST→S1/S2/S3 lifecycle), and the absorption
events (`absorption_sweeps`, `absorption_at_levels`). Cross-inputs add the cumulative-delta
signed-volume + reward_check and the absorption HELD/BROKEN verdict. Read the doctrine above against
these fields directly. A field that is empty/missing for a given cycle (e.g. no `level_reaction`
yet, empty `heatmap_removed_levels`) means that event has NOT occurred — read absence as "not yet,"
and still DEFER/hedge when the decisive inputs are genuinely absent rather than inventing them.
```

> Implementer: if `context_engine` exposes stacking/pulling under a different key than
> `heatmap_dynamics`, use that exact name here and in `OWN_PAYLOAD_KEYS`. Keep `<field>` names
> identical between the dict and this block.

### 4.2 `skills/specialists/options.md`

**FIND THIS EXACT BLOCK and REPLACE IT:**

```
PAYLOAD REALITY — READ BEFORE APPLYING THE DOCTRINE ABOVE
Your delivered payload is the `hedging_pressure` composite (net dealer gamma / regime, the call &
put walls, zero-gamma, and the data-quality fields `oi_coverage` / `gex_basis`) plus the runtime's
cross-inputs. You do NOT currently receive the UOA stream, the macro `<calendar>` block, or the
per-expiry buckets (0dte / 1dte / weekly / monthly). Therefore:
- Do NOT assert UOA commitment, severity, or directional conviction, and do NOT apply the ~30% UOA
  weight — UOA is not in your payload. Read the gamma / hedging structure only and renormalise.
- Do NOT time DEFERs off specific calendar events (`impact` / `minutes_until`); if event risk
  matters, name it as an UNSEEN risk, never as a read off data you were not given.
- Do NOT cite a 0dte-vs-all split unless those buckets are actually present; otherwise read the
  composite hedging structure only.
When a doctrine input above is absent from your payload, treat it as unavailable and DEFER/hedge.
```

**WITH THIS EXACT BLOCK:**

```
PAYLOAD REALITY — WHAT YOUR EVOLUTION BLOCK DELIVERS
Your own-state payload delivers, each as a labelled <field>: `hedging_pressure` (net dealer gamma /
regime, call & put walls, zero-gamma, `oi_coverage` / `gex_basis`), the broader `options` structure,
and the `options_0dte` bucket. Read the 0DTE bucket for the intraday-dominant read and the broader
structure for context, per the doctrine above. You still do NOT receive the UOA stream or the macro
`<calendar>` block. Therefore:
- Do NOT assert UOA commitment, severity, or directional conviction, and do NOT apply the ~30% UOA
  weight — UOA is not in your payload; renormalise onto GEX structure + hedging.
- Do NOT time DEFERs off specific calendar events (`impact` / `minutes_until`); if event risk
  matters, name it as an UNSEEN risk, never as a read off data you were not given.
When a doctrine input above is absent from your payload, treat it as unavailable and DEFER/hedge.
```

> The UOA/calendar caveat stays until the separate "deliver options UOA + calendar" task lands. When
> it does, that task replaces this block again to drop the UOA/calendar caveat.

---

## 5. Sequencing & rollout
1. §2 (define map + wire runtime) → run §3 tests.
2. §4 prompt swaps (only after §2 verified) → re-run `test_specialist_prompts.py`.
3. Specialists are flag-gated; the prod macro/signal path passes `specialist_panel=""` and is
   byte-identical, so this ships dark. No prod behavioural risk until `specialist_enabled` is set.
4. Hand the diff to **GPT-5.5 @ xhigh** for adversarial review (focus: cache-thrash, digest
   correctness, prompt/field-name parity, no prod path touched).

## 6. Done-when
- `import booksmart.ai.specialists` succeeds; `assert_matrix_consistency()` passes.
- Cache-staleness regression test proves a non-gate payload change invalidates the digest.
- `liquidity` / `options` evolution blocks render the full labelled field set; prompts match.
- Full Docker pytest + touched-file ruff green.
