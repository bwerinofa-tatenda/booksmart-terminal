# Emission-decision replay report (Plan 1, Commit C)

Generated: 2026-07-15T16:33:48.075690+00:00
Source (READ-ONLY): booksmart_data.signals + signal_attempts + public.minute_bars
Total signals rows: 243  |  LONG/SHORT candidates replayed: 243  |  skipped (non-directional): 0
Live-price proxy available: 208  |  no proxy (H2/H3 not evaluable): 35

## Limitations (MANDATORY — read first)

- **Historical E1/E3/E4 are APPROXIMATE.** These rows predate the emission-decision instrumentation; the reconstruction below runs the pure module over what is recoverable, not over the live inputs the decision would see in production.
- **No per-direction fusion dims exist historically.** Every row uses the E1 **panel-None fallback**, and because no per-signal brief bias is reconstructable, the fallback yields E1 = 0.0 and E3 = 0.0 for every row. B1 (corroborated opposition) can NEVER fire in replay (panel absent). The panel-fed E1 axis — the primary, code-owned evidence axis — is therefore NOT exercised here.
- **Declared confidence == stored confidence.** The historical veto mutated `confidence` BEFORE persistence, so E4 reads the post-veto tier (not the pre-veto declared tier E4 is specified to read). `declared_confidence` on all historical rows is NULL — the pre-veto stamp (Commit B) only exists going forward.
- **H2/H3 require a live-price proxy** (nearest `minute_bars` close <= `generated_at`, within 90s, exchange suffix stripped). Rows with no proxy are marked NO_PRICE_PROXY; the pure module scores them as an H2 `H2_NO_LIVE_PRICE` block (distinct from a breached stop), so they are a feed-availability artifact, not a substantive rejection.
- **The lifecycle-status cross-tab is a PROXY.** The prod schema has no authoritative 60m trade outcome; payload `status` (ACTIVE/INVALIDATED) and target-hit flags are the only available signal-lifecycle proxies and are labelled as such.
- **The authoritative calibration is the live shadow soak, not this replay.** This report is pre-flip evidence for the operator checkpoint only; the weights (§1.3/§1.4) are never tuned from it.

## Summary

### Would-block count by primary reason

| primary_reason | count |
|---|---|
| SCORE_BELOW_FLOOR | 123 |
| H1_PLAN_INCOMPLETE | 98 |
| H2_STOP_BREACHED | 9 |
| H3_ENTRY_FAR | 7 |
| H2_NO_LIVE_PRICE  _(no live-price proxy; H2/H3 not evaluable)_ | 4 |
| H4_GEOMETRY | 2 |

### Tier distribution (tier-if-emitted)

| tier | all candidates | would-EMIT only |
|---|---|---|
| HIGH | 0 | 0 |
| MEDIUM | 0 | 0 |
| LOW | 243 | 0 |

### Decision vs lifecycle status (PROXY — no authoritative 60m outcome exists)

| replay decision | ACTIVE | INVALIDATED | total |
|---|---|---|---|
| EMIT | 0 | 0 | 0 |
| BLOCK | 122 | 121 | 243 |

_Read: whether a signal the gate would BLOCK was later INVALIDATED vs still ACTIVE — a directional (not authoritative) sanity read._

## Canonical July-8 regression rows

### Signal 232 (080726NY1, SHORT, 2026-07-08 15:33:00.492647+00:00)

- entry=None  stop=None  targets=[]
- declared_confidence='LOW'  confidence_explicit=True  (historical declared == stored; veto pre-mutated)
- live-price proxy: 4033.9000 @ 2026-07-08 15:33:00+00:00
- bias_status='HOLDS'  veto_fired=True
- gates: H1=FAIL H2=SKIPPED_NO_PLAN H3=SKIPPED_NO_PLAN H4=SKIPPED_NO_PLAN B1=PASS
- components: E1=+0.00 E3=+0.00 E4=+0.25 P1=-1.50 P2=+0.00  net=-1.25
- **REPLAY verdict: BLOCK  primary_reason=H1_PLAN_INCOMPLETE  tier-if-emitted=LOW**
- §1.7 EXPECTED: BLOCK  primary_reason=H1_PLAN_INCOMPLETE
- §1.7 note: SHORT, entry/stop/targets all None -> H1 fails (H2-H4 SKIPPED_NO_PLAN); BLOCK, primary H1_PLAN_INCOMPLETE. Must NOT emit.
- **MATCH: YES**

### Signal 233 (080726NY2, SHORT, 2026-07-08 17:12:45.201359+00:00)

- entry=4075.5  stop=4076.1  targets=[4072.0, 4064.2, 4062.2]
- declared_confidence='LOW'  confidence_explicit=True  (historical declared == stored; veto pre-mutated)
- live-price proxy: 4076.3000 @ 2026-07-08 17:12:00+00:00
- bias_status='HOLDS'  veto_fired=True
- gates: H1=PASS H2=FAIL H3=PASS H4=PASS B1=PASS
- components: E1=+0.00 E3=+0.00 E4=+0.25 P1=-1.50 P2=+0.00  net=-1.25
- **REPLAY verdict: BLOCK  primary_reason=H2_STOP_BREACHED  tier-if-emitted=LOW**
- §1.7 EXPECTED: BLOCK  primary_reason=H2_STOP_BREACHED
- §1.7 note: SHORT, entry 4075.5 / stop 4076.1 / targets [4072.0, 4064.2, 4062.2]; live proxy = GCQ6 close 4076.3 (<= generated_at, within 90s). SHORT stop 4076.1 <= live 4076.3 -> H2 fails -> BLOCK, primary H2_STOP_BREACHED. Must NOT emit.
- **MATCH: YES**

## STOP-IF check (§C.2)

Neither signal 232 nor signal 233 would EMIT — the §C.2 STOP-IF holds. Both BLOCK with the §1.7-expected primary reasons.
