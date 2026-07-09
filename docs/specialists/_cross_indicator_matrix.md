# Cross-Indicator Matrix — who feeds whom

> Phase-3 cross-specialist deliverable. **Reciprocal who-consumes-whom matrix** across all eight
> BookSmart specialists, derived from each spec's §2(b) cross-indicator input table. Each ROW is a
> consuming specialist; each marked COLUMN is a source suite whose field(s) that row admits as an
> earned, decision-changing input. Every cross-input **enriches the quality / durability /
> exhaustion-risk of the consumer's own single-dimension read — none is a confluence vote** (the brain
> still casts the six-dimension vote). The matrix's main job is to surface **non-reciprocal links** and,
> above all, **flow-trio double-count risk** (SVI / Delta / Program = ONE collinear vote).
>
> Source of truth: the eight `docs/specialists/*.md` §2(b) tables. Runtime caveat: the
> `scripts/specialist_scenarios.py` eval harness currently feeds only own-suite fields for
> svi / cumulative_delta / buysell_program / liquidity and **zero cross-indicator fields** — so this
> matrix is the *designed target* contract, not an eval-exercised wiring. Specs degrade to
> own-fields-only when a cross-input is absent.

---

## Legend

- Columns are the six dimensions' suites plus the two sub-dimension specialists and the price/returns
  substrate:
  - **SVI**, **DLT** = Cumulative Delta, **PRG** = Buy/Sell Program *(these three = Dimension 1 FLOW, ONE vote)*
  - **LIQ** = Liquidity (book/heatmap/targets/level-reaction, Dim 2)
  - **ABS** = Absorption-at-levels (Dim 3)
  - **OPT** = Options/GEX/Hedging/UOA (Dim 4)
  - **LGT** = Large Trades (Dim 5)
  - **VP** = Volume Profile (Dim 6)
  - **BAR** = bar-returns / price substrate (not a specialist; the axis-R / price-chain feed)
- Cell marks: **✓** = consumed; **·** = not consumed; **(g)** = GAP / target-only (named in the spec
  but not in the eval harness / not yet wired); **(c)** = collinearity-GUARD input (admitted *only* so
  the consumer does not double-count its own flow sibling — never used as agreement).

---

## The matrix (row consumes column)

| Consumer ↓ \ Source → | SVI | DLT | PRG | LIQ | ABS | OPT | LGT | VP | BAR |
|---|---|---|---|---|---|---|---|---|---|
| **SVI** (Dim 1)            | —   | ✓(reward lane) | · | ✓ | ✓ | · | ✓ | · | · |
| **Cumulative Delta** (Dim 1) | ✓(c) | — | ✓(c) | · | ✓ | · | · | ✓ | ✓ |
| **Buy/Sell Program** (Dim 1) | ✓ | ✓ | — | ✓ | ✓ | ✓ | · | · | · |
| **Liquidity** (Dim 2)     | ·(excl) | ✓ | · | — | ✓ | (g) | · | ·(intra) | ✓(via DLT) |
| **Absorption** (Dim 3)    | (g) | (g) | · | ✓ | — | · | · | (g) | · |
| **Options** (Dim 4)       | ✓ | ✓ | ✓ | ✓ | ✓ | — | ✓ | ✓ | ✓(via DLT) |
| **Large Trades** (Dim 5)  | ✓ | ✓(tape baseline) | · | ✓ | ✓ | · | — | · | · |
| **Volume Profile** (Dim 6) | (via DLT input) | ✓(flow-quality) | · | ✓(price last-resort) | ✓ | ✓ | ✓ | — | ✓(price chain) |

*Notes on specific cells:*
- **SVI ✓ DLT** is the **reward lane ONLY** (delta sign + `reward_check`), explicitly *not* flow-direction
  agreement — the trio rule is honored.
- **Cumulative Delta ✓(c) SVI** and **✓(c) PRG** are **collinearity guards**: admitted so Delta *avoids*
  treating its flow siblings as independent confirmation. `flow_regime` / `program_regime` are read as
  internal-flow-divergence / LOW-tier-invalidation co-anchors, never as agreement.
- **Liquidity ·(excl) SVI**: SVI deliberately excluded to keep the flow trio from collapsing; Liquidity
  takes its flow facet (signed volume + `reward_check`) through **DLT only**.
- **Liquidity ·(intra) VP**: VP is fused *inside* the liquidity suite (`sources`/`confluence`/`traded_volume`
  on the ~1.5-vote shared grid), not re-ingested as a cross-input.
- **VP (via DLT input) SVI**: VP admits the SVI-native `lead_corr_k` lead facet, but **only routed through
  its single Delta-fronted flow-quality input (#2)** — it does NOT admit SVI as a second flow leg (see
  the flow-trio section).
- **(g)** cells (Absorption ← SVI/DLT/VP; Liquidity ← OPT) are spec-named GAPs / down-ranked candidates,
  not active wires.

---

## Reciprocity ledger

A link is **reciprocal** when both specs name each other as a genuine consumer (even if asymmetric in
which *facet* travels each way). Non-reciprocal links are flagged; most are correct one-way
map/context/substrate feeds, but each is stated so no silent asymmetry hides.

| Pair | A→B | B→A | Verdict |
|---|---|---|---|
| **SVI ↔ Absorption** | SVI consumes ABS HELD/BROKEN to trust/falsify its `ABSORBING` | ABS wants SVI=ABSORBING to confirm informed defender (named, GAP-wired) | **Reciprocal** (ABS side is a GAP/target). |
| **SVI ↔ Delta** | SVI consumes DLT reward lane | DLT consumes SVI `flow_regime` as collinearity guard | **Reciprocal but COLLINEAR** — reciprocity is satisfied at the brain's ONE-flow-vote level; neither admits the other's *direction* as agreement. |
| **SVI ↔ Large Trades** | SVI consumes LGT one-sidedness flag | LGT consumes SVI `flow_regime`/4b exhaustion gate | **Reciprocal** (different facets: size-quality ↔ regime-quality). |
| **Delta ↔ Absorption** | DLT consumes ABS `level_outcome` | ABS wants DLT's absorbed-flow / the post-HELD delta-flip (named; flip is GAP-2) | **Reciprocal** (delta-flip leg is a GAP). |
| **Delta ↔ Volume Profile** | DLT consumes VP developing POC/VA for location | VP consumes DLT flow-quality + price | **Reciprocal** (location ↔ reward/lead). |
| **Delta ↔ Program** | DLT consumes PRG `program_regime` as guard | PRG consumes DLT `reward_check` | **Reciprocal but COLLINEAR** — guard ↔ reward, no direction agreement. |
| **Program ↔ SVI** | PRG consumes SVI divergence + `lead_corr_k` | SVI does not name PRG (deliberately excluded — third collinear leg) | **Asymmetric by design.** PRG takes only SVI's *orthogonal* transforms (divergence/lead), never its direction; SVI excludes PRG to avoid the trio collapse. Collinearity-safe (see flow-trio section). |
| **Program ↔ Absorption** | PRG consumes ABS `level_outcome`+role (veto) | ABS excludes PRG (collinear third flow leg) | **Asymmetric by design** — ABS treats a third flow series as confluence-counting, so it declines PRG; PRG still earns ABS's level verdict. Safe. |
| **Program ↔ Liquidity** | PRG consumes LIQ heatmap level + regime/depth | LIQ excludes PRG (its only candidate field — a reward verdict — does not exist in the OFI suite) | **Asymmetric, correct.** LIQ's reward comes from DLT `reward_check`, not OFI. |
| **Program ↔ Options** | PRG consumes OPT hedging regime+wall | OPT consumes PRG `regime` as the initiation gate | **Reciprocal** (environment-persistence ↔ initiation-present). |
| **Liquidity ↔ Absorption** | LIQ consumes ABS detector's own `flow_absorption`/`volume_delta_ratio` | ABS consumes LIQ heatmap_regime/dynamics/persistence/targets (the C-inputs that drive it) | **Reciprocal** — but note LIQ's *internal* `level_outcome` is computed inside the liquidity suite (`_cross_reference_absorption`), distinct from the absorption *detector's* external signal. |
| **Liquidity ↔ Delta** | LIQ consumes DLT signed-volume-at-level + `reward_check` | DLT consumes nothing back from LIQ directly (gets VP levels, not LIQ) | **Asymmetric.** LIQ feeds its targets/S1-S3 verdicts back to the FLOW dimension generally; the clean two-spec reciprocal is LIQ↔DLT on reward. Acceptable. |
| **Options ↔ Volume Profile** | OPT consumes VP value-node coincidence at a wall (confidence-only) | VP consumes OPT hedging regime (regime gate) | **Reciprocal** (both confidence/regime modifiers; OPT flags Phase-3 reciprocity-confirm). |
| **Options ↔ Absorption / Liquidity / Delta / SVL / LGT** | OPT consumes each (HELD/BROKEN, sweep event, returns, lead, block_flag) | mostly one-way into OPT | **One-way map/context** — OPT is an AMPLIFY/DAMPEN dimension pulling many confirmers; correct that it is a net consumer. |
| **Large Trades ↔ Liquidity** | LGT consumes LIQ levels to locate the print | LIQ level-reaction benefits from knowing a large print hit a level | **Reciprocal** (proposed; not all code-wired). |
| **Large Trades ↔ Absorption** | LGT consumes ABS `level_outcome` (its highest-value direction-resolver) | ABS would value a BROKEN(swept) block as failed-defense (offered back, lighter) | **Reciprocal but ASYMMETRIC** — and **explicitly proposed, NOT code-wired** (the absorption detector runs on raw `TradeEvent`, not `LargeTradeAlert`). |

**No silent non-reciprocal hazard found.** Every one-way link is an intentional map/context/substrate
feed or a status artifact (OPT a net-consumer amplify/dampen dimension), and every
asymmetric flow link is asymmetric *by the collinearity guardrail*, not by oversight.

---

## FLOW-TRIO DOUBLE-COUNT AUDIT (the central risk)

**The rule.** SVI, Cumulative Delta, and Buy/Sell Program are three transforms of ONE signed-volume
series → **ONE collinear FLOW vote**. The forbidden error is any specialist treating two or more of
{SVI, Delta, Program} as *independent confirmations* of the same direction. The matrix guards this
in three ways:

**1. Within the trio — no member counts a sibling as agreement.**
- **SVI** consumes Delta's **reward lane only** (sign + `reward_check`), never "Delta agrees → stronger."
  Excludes Program outright.
- **Delta** admits SVI `flow_regime` and Program `program_regime` **as collinearity GUARDS (c)** — used
  to phrase coherent-flow-vs-price and a LOW-tier invalidation co-anchor, *explicitly never as a vote*.
- **Program** takes only SVI's **orthogonal transforms** (`pressure_price_divergence`, `ABSORBING`,
  `lead_corr_k`) — divergence and lead, never SVI's direction. Excludes Delta-as-direction.
→ **No intra-trio double-count.**

**2. Outside the trio — every non-flow consumer admits at most ONE flow facet, fronted by ONE sibling.**
This is where the silent risk lives, and the matrix's sharpest finding sits here:

- **The `lead_corr_k` provenance hazard (caught + fixed).** `lead_corr_k` is an **SVI-native** field.
  Consumers must not pull it under a Delta label *and* pull a Delta divergence read *and* call them two
  independent flow legs.
  - **Volume Profile** previously attributed `lead_corr_k` to Cumulative Delta and justified excluding
    SVI by claiming "Delta alone carries the two facets I need (`lead_corr_k`, timeframe divergence)" —
    a **provenance error** that silently routed an SVI facet under Delta and risked reading it as a
    second flow leg. **FIXED** in this pass: VP's input #2 now states `lead_corr_k` is SVI-sourced and is
    taken as the trio's **single lead facet routed through one flow input**, never as a second flow
    confirmation. (This matches the liquidity spec, which already handled it correctly — see below.)
  - **Liquidity** is the model of correctness: it notes `lead_corr_k` is an SVI field, *deliberately does
    not rely on it*, and infers lead-vs-residue from signed volume timing instead — so the flow trio
    cannot collapse through it.
  - **Options** correctly attributes `lead_corr_k` to **SVI** (input #3) and takes Program (#1),
    Delta (#2) and SVI (#3) as **three DISTINCT questions** — initiation-present? / early-or-late? /
    still-leading? — and states in-line "NEVER their agreement as a vote tally." Collinearity-safe.
  - **Large Trades** correctly attributes `lead_corr_k` to **SVI** (under GATE-4b) and takes SVI as a
    quality/exhaustion gate + Delta tape as a size baseline, never OFI as a second confirmation.

- **Absorption** takes the flow dimension only through book-intent (`dynamics`) in-harness; its SVI and
  Delta-flip inputs are GAPs, and the spec states that *if* both are ever wired they are ONE flow-context
  observation, never two.

**3. The collinearity-guard cells `(c)` are the explicit antidote, not a leak.** Delta's SVI/Program
inputs are marked `(c)` precisely because they exist to *prevent* a double-count (so Delta can say "all
three lean together = ONE coherent exhaustion signal, not three votes"). Reading them as enrichment
would be the bug; the specs forbid it.

### Verdict
After the VP provenance fix, **no specialist treats two collinear flow series as independent
confirmation.** Every out-of-trio consumer admits exactly one flow facet through one fronting sibling
and labels it a quality/durability/exhaustion qualifier, not a vote. The one real hazard surfaced — VP
mis-sourcing `lead_corr_k` to Delta while excluding SVI — is corrected in `volume-profile.md` (input #2,
the EXCLUDED rationale, and the HIGH-confidence example).

---

## Double-counting of a shared LEVEL (secondary risk)

Beyond flow, the other collinearity is the **shared $2.0/20-tick grid** between Volume Profile and
Book-Liquidity (the brain counts ~1.5 votes, not 2, when a VP level sits on a book level). The matrix
confirms the specs handle it:
- **Liquidity** fuses VP *internally* (`sources`/`confluence`/`traded_volume`) and never re-ingests VP
  as a cross-input (the `·(intra)` cell).
- **Volume Profile** declines Liquidity's level set / targets and consumes only the heatmap
  price-reconstruction (last-resort leg of its price chain), explicitly to avoid the shared-grid
  double-count.
- **Options** admits only the VP/Absorption/Liquidity level that **coincides with its own wall strike**
  (confidence-only), never a generic key level elsewhere.
- **Large Trades** locates prints via `heatmap_key_levels` and **excludes VP** to avoid double-counting
  the shared traded-volume level.
→ No shared-level double-count.
