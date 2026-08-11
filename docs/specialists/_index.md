# Specialists Roster — _index.md

> The BookSmart per-indicator specialist layer: one desk-grade AI analyst per indicator suite, each
> reading ONE dimension's session-long *evolution* (not a snapshot) and filing a uniform,
> brain-consumable finding. The downstream brain (`skills/market_macro.md`) fuses the eight into the
> six-dimension Continuation / Reversal / Balance (CRB) vote. Each specialist enriches the
> quality/durability/exhaustion-risk of its OWN read with a minimal earned cross-input set — never a
> confluence vote.
>
> Companion: [`_cross_indicator_matrix.md`](./_cross_indicator_matrix.md) (who feeds whom + flow-trio
> double-count audit). Authoring prompt: [`../specialist-research-prompt.md`](../specialist-research-prompt.md).
> Output contract + validated model (nemotron-3-super-120b): `scripts/specialist_scenarios.py` +
> `docs/archive/specialist_model_quality_report.md`.

---

## Uniform output contract (every specialist emits this header)

```
SPECIALIST: <name>
=== READ ===
CURRENT_BIAS: <LONG | SHORT | NEUTRAL>      # actionable lean given the PATH, not the raw snapshot
STATE: <per-specialist enum>                # the specialist's own CRB/regime vocabulary
TRAJECTORY: <STRENGTHENING | FADING | REVERSED | STABLE | CHOPPY>
CONFIDENCE: <0.00-1.00>
ONE_LINE: <one sentence — current call given how the day evolved>
=== REPORT ===
<3-6 sentences narrating the session-long EVOLUTION through the specialist's home lenses>
KEY_TRANSITIONS:
- <time>: <what changed and why it matters>
```

`CURRENT_BIAS`, `TRAJECTORY`, `CONFIDENCE`, `ONE_LINE`, `REPORT`, `KEY_TRANSITIONS` are **identical
across all eight**. Only `STATE` carries a per-specialist enum (its own dimension's CRB mapping). The
brain consumes the header identically regardless of specialist.

---

## Roster

| Specialist | Dim | Role class | One-line mandate | STATE enum | File |
|---|---|---|---|---|---|
| **SVI** (Signed Volume Imbalance) | 1 — FLOW | Trigger (2° Validator/axis-R) | Read signed aggressive flow on a volume clock — is pressure building, confirming, fading, absorbed, or chopping, and does flow LEAD price or lag it? | `TRENDING_LONG / TRENDING_SHORT / DRIFT_LONG / DRIFT_SHORT / ABSORBING / CHOPPY / NEUTRAL` | [svi.md](./svi.md) |
| **Cumulative Delta** (CVD) | 1 — FLOW | Confirmer + Validator (axis-R); Trigger at LOW only | Judge net aggressor flow across windows + killzone CVD — were the aggressors PAID (REWARDED / UNREWARDED / DIVERGENT)? | `TRENDING / DIVERGENT / UNREWARDED / BALANCED` | [cumulative-delta.md](./cumulative-delta.md) |
| **Buy/Sell Program** (OFI) | 1 — FLOW | Trigger (weakest flow leg — never anchors alone) | Is a coordinated institutional order-flow campaign running now (book-pressure OFI + meta-order concentration), and which side? | `BUY_PROGRAM / SELL_PROGRAM / NEUTRAL` | [buysell-program.md](./buysell-program.md) |
| **Liquidity** (book/heatmap/targets/level-reaction) | 2 — BOOK-LIQUIDITY | Map (1°) + Trigger + Confirmer + Tiebreaker | Locate where committed resting size rests/defends, whether it's real or fake, and whether it HOLDS / BREAKS / TRAPS / PHANTOMS on the touch. | `CONTINUATION / ABSORPTION_WALL / BREAKOUT / TWO_SIDED` | [liquidity.md](./liquidity.md) |
| **Absorption-at-levels** | 3 — ABSORPTION-AT-LEVEL | Trigger + Validator (axis-R); can VETO | What happens to aggression when it hits committed passive size — did the level HOLD (unrewarded/reversal), BREAK (rewarded/continuation), or REJECT (trap)? | *(liquidity contract)* `CONTINUATION / ABSORPTION_WALL / BREAKOUT / TWO_SIDED` | [absorption.md](./absorption.md) |
| **Volume Profile** (POC/VA/HVN/LVN/naked POC) | 6 — VOLUME-PROFILE | Map (1°) + Trigger (acceptance/rejection) | Where committed transacted volume built value, and whether price ACCEPTS or REJECTS a new area (developing-VA doctrine). | `CONTINUATION / REVERSAL / BALANCE` | [volume-profile.md](./volume-profile.md) |
| **Large Trades** | 5 — LARGE-PRINTS | Confirmer (1°) + Trigger-with-follow-through + Inversion feeder | Read the aggressor-signed print tape — lead with the meta-order CLUSTER (stealth hides in slices), treat a lone print as footprint, did the aggression CONTINUE or net out? | `CONTINUATION / ABSORBED / CLIMAX / TWO_SIDED / NEUTRAL` | [large-trades.md](./large-trades.md) |
| **Options** (GEX / Hedging / UOA) | 4 — OPTIONS/GAMMA | Map (1°) + Confirmer (AMPLIFY/DAMPEN) | Where dealer delta-hedging will pin/push/accelerate price (gamma regime + walls + zero-gamma) and what committed premium (UOA) reveals — reinforces or opposes a flow read. | `CONTINUATION / REVERSAL / BALANCE` | [options.md](./options.md) |

---

## The six dimensions

1. **FLOW** (ONE collinear vote): **SVI + Cumulative Delta + Buy/Sell Program**. The single most
   dangerous error in the stack is counting any two of these as independent confirmation — see the
   matrix's flow-trio audit.
2. **BOOK-LIQUIDITY**: Liquidity.
3. **ABSORPTION-AT-LEVEL** (flow × book cross-product): Absorption.
4. **OPTIONS/GAMMA**: Options.
5. **LARGE-PRINTS**: Large Trades.
6. **VOLUME-PROFILE**: Volume Profile (semi-independent of Book-Liquidity — shared $2.0/20-tick grid →
   ~1.5 votes when co-located, never 2).

---

## Status / eval coverage (read before shipping)

The eval harness (`scripts/specialist_scenarios.py`) currently ships scenarios + answer keys for **only
four** specialists — **svi, cumulative_delta, buysell_program, liquidity** (the last also drives the
absorption read via the `liquidity_*` scenarios). The remaining contracts are template-conformant but
**not yet eval-validated**:

- **Volume Profile** — no `volume_profile` scenario (GAP-7 in its spec).
- **Large Trades** — no `large_trades` specialist in the harness (GAP-10); output contract PROPOSED.
- **Options** — no options scenario / no `INDICATOR_OF["options_*"]` entry (GAP-11).

All cross-indicator sets are the *designed target* contract: the harness feeds only own-suite fields
today, so every specialist degrades gracefully to own-fields-only and flags the missing cross-read
rather than assuming it.
