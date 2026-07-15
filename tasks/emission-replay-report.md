# Emission-decision replay report (Plan 1, Commit C)

Generated: 2026-07-15T20:08:34.040880+00:00
Source (READ-ONLY): booksmart_data.signals + signal_attempts + public.minute_bars
Total signals rows: 243  |  LONG/SHORT candidates replayed: 243  |  skipped (non-directional): 0
Live-price proxy available: 208  |  no proxy (H2/H3 not evaluable): 35

## Limitations (MANDATORY — read first)

- **Historical E1/E3/E4 are APPROXIMATE.** These rows predate the emission-decision instrumentation; the reconstruction below runs the pure module over what is recoverable, not over the live inputs the decision would see in production.
- **Brief IS reconstructed; the live fusion PANEL is not.** The signal payload carries the canonical brief (`macro_brief`) with its `<brief_directive>`, so `parse_brief_directive` recovers bias / conviction / dimensions_aligned — feeding E3 AND the E1 **panel-None fallback** (E1 is a signed function of the brief's dimensions_aligned when no fusion panel exists — the historical case). What is NOT recoverable is the live per-direction FUSION panel (`panel_aligned` / `panel_opposed` stay None), so B1 (corroborated opposition) can never fire and the panel-fed E1 path is not exercised — E1 here is the brief-dims proxy, an UNDER-estimate of the panel-fed live E1. Rows with no parseable directive fall back to E1 = E3 = 0.0.
- **Declared confidence == stored confidence.** The historical veto mutated `confidence` BEFORE persistence, so E4 reads the post-veto tier (not the pre-veto declared tier E4 is specified to read). `declared_confidence` on all historical rows is NULL — the pre-veto stamp (Commit B) only exists going forward.
- **H2/H3 require a live-price proxy** (nearest `minute_bars` close <= `generated_at`, within 90s, exchange suffix stripped). Rows with no proxy are marked NO_PRICE_PROXY; the pure module scores them as an H2 `H2_NO_LIVE_PRICE` block (distinct from a breached stop), so they are a feed-availability artifact, not a substantive rejection.
- **Authoritative 60m outcomes DO exist, but coverage is sparse.** `booksmart_data.signal_events` provides timestamped TARGET_HIT / STOP_HIT results; 9 of 243 replayed signals have a first outcome event within 60 minutes of emission (only signals from the 2026-07-08 event-logging era onward carry them). The decision × 60m-outcome cross-tab below is computed over exactly those rows — a real, if small, sample.
- **The authoritative calibration is the live shadow soak, not this replay.** This report is pre-flip evidence for the operator checkpoint only; the weights (§1.3/§1.4) are never tuned from it.

## Summary

### Would-block count by primary reason

| primary_reason | count |
|---|---|
| H1_PLAN_INCOMPLETE | 98 |
| (emits — no block) | 79 |
| SCORE_BELOW_FLOOR | 44 |
| H2_STOP_BREACHED | 9 |
| H3_ENTRY_FAR | 7 |
| H2_NO_LIVE_PRICE  _(no live-price proxy; H2/H3 not evaluable)_ | 4 |
| H4_GEOMETRY | 2 |

### Tier distribution (tier-if-emitted)

| tier | all candidates | would-EMIT only |
|---|---|---|
| HIGH | 0 | 0 |
| MEDIUM | 23 | 18 |
| LOW | 220 | 61 |

### Decision × 60m outcome (from `signal_events`, §C.1 — where outcomes exist)

| replay decision | TARGET_HIT | STOP_HIT | (with outcome) |
|---|---|---|---|
| EMIT | 2 | 0 | 2 |
| BLOCK | 2 | 5 | 7 |

_Read: of the signals with an authoritative 60m outcome, how the gate's EMIT/BLOCK call lines up with TARGET_HIT vs STOP_HIT. The canonical sig 233 (BLOCK / H2_STOP_BREACHED) STOP_HIT 1.5s after emission — direct evidence the gate blocked a losing trade. Tier is uniformly LOW-to-MEDIUM here because live fusion-panel E1 is not reconstructable (see Limitations); the outcome axis is authoritative, the tier axis is the brief-dims under-estimate._

## Canonical July-8 regression rows

### Signal 232 (080726NY1, SHORT, 2026-07-08 15:33:00.492647+00:00)

- entry=None  stop=None  targets=[]
- declared_confidence='LOW'  confidence_explicit=True  (historical declared == stored; veto pre-mutated)
- reconstructed brief: bias='SHORT'  conviction='MODERATE'  dims_aligned=2  (from payload macro_brief; feeds E1 panel-None fallback + E3)
- live-price proxy: 4033.9000 @ 2026-07-08 15:33:00+00:00
- 60m outcome (signal_events): none within 60m
- bias_status='HOLDS'  veto_fired=True
- gates: H1=FAIL H2=SKIPPED_NO_PLAN H3=SKIPPED_NO_PLAN H4=SKIPPED_NO_PLAN B1=PASS
- components: E1=+2.00 E3=+1.00 E4=+0.25 P1=-1.50 P2=+0.00  net=+1.75
- **REPLAY verdict: BLOCK  primary_reason=H1_PLAN_INCOMPLETE  tier-if-emitted=LOW**
- §1.7 EXPECTED: BLOCK  primary_reason=H1_PLAN_INCOMPLETE
- §1.7 note: SHORT, entry/stop/targets all None -> H1 fails (H2-H4 SKIPPED_NO_PLAN); BLOCK, primary H1_PLAN_INCOMPLETE. Must NOT emit.
- **MATCH: YES**

### Signal 233 (080726NY2, SHORT, 2026-07-08 17:12:45.201359+00:00)

- entry=4075.5  stop=4076.1  targets=[4072.0, 4064.2, 4062.2]
- declared_confidence='LOW'  confidence_explicit=True  (historical declared == stored; veto pre-mutated)
- reconstructed brief: bias='SHORT'  conviction='WEAK'  dims_aligned=2  (from payload macro_brief; feeds E1 panel-None fallback + E3)
- live-price proxy: 4076.3000 @ 2026-07-08 17:12:00+00:00
- 60m outcome (signal_events): STOP_HIT @ 2026-07-08 17:12:46.696851+00:00
- bias_status='HOLDS'  veto_fired=True
- gates: H1=PASS H2=FAIL H3=PASS H4=PASS B1=PASS
- components: E1=+2.00 E3=+1.00 E4=+0.25 P1=-1.50 P2=+0.00  net=+1.75
- **REPLAY verdict: BLOCK  primary_reason=H2_STOP_BREACHED  tier-if-emitted=LOW**
- §1.7 EXPECTED: BLOCK  primary_reason=H2_STOP_BREACHED
- §1.7 note: SHORT, entry 4075.5 / stop 4076.1 / targets [4072.0, 4064.2, 4062.2]; live proxy = GCQ6 close 4076.3 (<= generated_at, within 90s). SHORT stop 4076.1 <= live 4076.3 -> H2 fails -> BLOCK, primary H2_STOP_BREACHED. Must NOT emit.
- **MATCH: YES**

## STOP-IF check (§C.2)

Neither signal 232 nor signal 233 would EMIT — the §C.2 STOP-IF holds. Both BLOCK with the §1.7-expected primary reasons.
