# Mech-directive replay report (Plan 3 Commit C.2)

Generated: 2026-07-16T18:14:54.823631+00:00
Source (READ-ONLY): `booksmart_data.staging_fusion_panels` + `staging_specialist_findings` diffed vs `staging_market_briefs`; real `synthesize_directive`. Product constants: tick_size=0.1, level_grid=2.0 (GC — not persisted to staging; inert here since the price ctx is absent).

## Row counts

- fusion-panel cycles: **94**
- findings cycles: **94**
- staging briefs: **87**
- mech-era cycles (excluded — brief is mech-authored): **0**
- brain-era briefs (in scope): **87**
- reconstructed (had fusion + findings): **87**; unreconstructable (missing panel/fusion): **0**
- brain directives malformed/unparseable (excluded from the brain comparison): **4**

## Replay-scope window (mandatory — 2026-07-16 inversion)

The brain comparison is restricted to **brain-era** cycles: a cycle is excluded when a `staging_mech_directives` row exists for it with `brief_mode` in {`mech`, `mech_shadow`} (its staging brief would then be MECH-authored, making the diff mech-vs-mech). The mech-era set was computed from the live `staging_mech_directives` table (0 qualifying cycles). At this writing `mech_shadow` has never run and the `staging_mech_directives` table is not yet created in prod, so the mech-era set is empty and **every** staging brief is brain-authored — the full brief history is in scope. The authoritative LIVE forward diff under `mech_shadow` is NOT this replay; it is `staging_mech_directives.brain_*`/`brain_text` (the reference brain) vs the same row's mech fields, summarized by C.1.

## Coverage / limitations (read before trusting any row)

Panel/fusion fields persist and reconstruct at full fidelity: `dominant_side`, long/short alignment (→ dims), `flow_vote` (direction/agreement/quality), and every finding's state/level/role/one_line. The **ctx-only inputs are absent historically** (never persisted to staging): current price, value area (VAH/VAL/POC), absorption/sweep events, options regime + walls, and calendar all degrade to `None`; the **ladder** (trend_1h/30m, vol_30m) is likewise absent. Consequently:

- Rules **R1, R2, R5, R7, R8** cannot fire (each needs price / value-area / sweep / options ctx). Per the sheet, **R1/R2/R6/R8 are only partially evaluable**; R3 and R6 fire only from their reconstructable finding-state clauses (delta DIVERGENT / svi ABSORBING / svi CHOPPY), never their ctx clauses.
- The **reversal-candidate gate needs the ladder prior-trend**, which is absent → it can NEVER arm in replay, so **REVERSAL_TOP / REVERSAL_BOTTOM are unreachable here**. The §1.10 July-8 REVERSAL_BOTTOM flip depends on that ladder; this replay cannot reproduce it. **The live `mech_shadow` diff (C.1) is authoritative, not this replay.**
- Because R3 (delta divergence) is a WAIT-class rule and the reversal gate cannot suspend it here, ladder-blind replay skews the synthesizer toward BALANCE/WAIT on exactly the cycles where the live ladder would have selected a REVERSAL. Treat every replay `mech-only-WAIT` below as a ladder-absence artifact, not a synthesizer miss.

## Replay-derived diff (ladder-blind aggregate)

- cycles reconstructed: **87**
- bias match: **77.1%** (64/83)
- regime match: **57.8%** (48/83)
- conviction exact: **77.1%**; ±1-tier: **84.3%** (83 compared)
- mean |Δprimary_p|: **0.207**
- WAIT agreement: both **64** / brain-only **0** / mech-only **19** (mech-only inflated by ladder absence — see limitations)

## Malformed-brain accounting (brain-ungrammaticality evidence)

Of the **87** reconstructed brain-era briefs, **4** were excluded from the mech-vs-brain comparison because the stored BRAIN directive was malformed or unparseable — `parse_brief_directive` recovered no usable `<brief_directive>` block (regime/bias/conviction/primary_p absent or non-grammatical), so the row carries no comparable brain fields and falls out of every match cell. This is exactly the 87-reconstructed vs 83-compared gap in the aggregate above. Excluded cycle ids: `6176f9a9`, `b2055f5d`, `5ba931c0`, `6039805b`.

An ungrammatical stored brain directive is brain-retirement evidence in its own right — not a replay artifact. It is the same signal the C.1 reference-health `brain_malformed` cell surfaces on the LIVE `mech_shadow` diff going forward (there the reference brain's `parsed.malformed` is recorded per cycle, never repaired).

## July-8 ~17:00Z cycle (§1.10 vector)

Staging rows EXIST for the July-8 ~17:00Z cycle (`dabd60df-5cf9-4d20-b402-18dd77389c7b`, brief at 2026-07-08T17:03:04.140861+00:00).

- **brain** (stored staging directive): regime `REVERSAL_TOP`, bias `SHORT`, conviction `WEAK`, primary_p `0.4`
- **reconstructed mech** (ladder-blind): regime `BALANCE`, bias `NEUTRAL`, conviction `WAIT`, primary_p `0.3`

The brain kept the SHORT frame (REVERSAL_TOP) that hour — the dissection's sig-233 SHORT that stopped in 1.5s. The reconstructed mech degrades to BALANCE/WAIT because the prior-trend ladder is absent from staging, so the reversal-candidate gate cannot arm and R3 (delta DIVERGENT) forces WAIT-class. This replay therefore **cannot** exhibit the §1.10 REVERSAL_BOTTOM LONG flip — that outcome is gated on the live ladder and is validated only by the live `mech_shadow` diff (C.1), never by this ctx/ladder-blind reconstruction.

## Per-cycle diff (brain-era, reconstructed)

| time (UTC) | cycle | mech regime/bias/conv/p | brain regime/bias/conv/p | bias✓ | regime✓ | conv✓ |
|---|---|---|---|---|---|---|
| 06-29 12:44 | 1235772d | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 06-29 13:02 | 6176f9a9 | BALANCE/NEUTRAL/WAIT/0.3 | —/—/—/— | — | — | — |
| 06-29 20:09 | 25c9d4ef | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.45 | ✓ | ✓ | ✓ |
| 06-29 22:07 | 432a1320 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.4 | ✓ | ✓ | ✓ |
| 06-29 22:20 | d917c233 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.6 | ✓ | ✓ | ✓ |
| 06-29 23:07 | 94eb989b | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 06-30 00:03 | b2055f5d | BALANCE/NEUTRAL/WAIT/0.3 | —/—/—/— | — | — | — |
| 06-30 00:34 | 1ae85467 | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.45 | ✓ | ✗ | ✓ |
| 06-30 01:08 | fc00a83e | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_DOWN/SHORT/STRONG/0.6 | ✗ | ✗ | ✗ |
| 06-30 02:08 | a69e96d6 | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_DOWN/SHORT/MODERATE/0.45 | ✗ | ✗ | ✗ |
| 06-30 03:08 | b17c1f6f | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_DOWN/SHORT/MODERATE/0.55 | ✗ | ✗ | ✗ |
| 06-30 04:10 | 5670673d | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_DOWN/SHORT/MODERATE/0.5 | ✗ | ✗ | ✗ |
| 07-01 19:58 | dd2a4eb4 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.4 | ✓ | ✓ | ✓ |
| 07-01 20:06 | ffcd0e50 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.4 | ✓ | ✓ | ✓ |
| 07-01 20:12 | 5ba931c0 | BALANCE/NEUTRAL/WAIT/0.3 | —/—/—/— | — | — | — |
| 07-01 22:06 | 930d0459 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.6 | ✓ | ✓ | ✓ |
| 07-01 22:13 | 1db9d31e | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-01 23:06 | 5b47de2c | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.4 | ✓ | ✓ | ✓ |
| 07-02 00:08 | 4b8b64d7 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-02 01:06 | c5b32188 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.4 | ✓ | ✓ | ✓ |
| 07-02 02:08 | 0b953992 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-02 03:03 | 6039805b | BALANCE/NEUTRAL/WAIT/0.3 | —/—/—/— | — | — | — |
| 07-08 13:09 | 5106c2c2 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-08 14:02 | aa34bcaa | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-08 15:01 | 71e654e7 | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_DOWN/SHORT/MODERATE/0.5 | ✗ | ✗ | ✗ |
| 07-08 16:04 | 0b4cbb4d | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.4 | ✓ | ✓ | ✓ |
| 07-08 17:03 | dabd60df | BALANCE/NEUTRAL/WAIT/0.3 | REVERSAL_TOP/SHORT/WEAK/0.4 | ✗ | ✗ | ✗ |
| 07-08 18:02 | a067554b | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-08 19:03 | 0c63d296 | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.55 | ✓ | ✗ | ✓ |
| 07-08 20:02 | 8c400e6a | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.5 | ✓ | ✗ | ✓ |
| 07-08 22:01 | 2306ab1d | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-08 22:02 | d4a62a22 | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.5 | ✓ | ✗ | ✓ |
| 07-08 23:01 | f8184d4a | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.45 | ✓ | ✗ | ✓ |
| 07-09 00:01 | be45fd16 | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.55 | ✓ | ✗ | ✓ |
| 07-09 01:02 | 952ea95b | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-09 02:02 | b1ea91bb | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-09 03:02 | 1dea20bb | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.45 | ✓ | ✗ | ✓ |
| 07-09 04:01 | 594069b7 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-09 05:02 | d03087a9 | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.45 | ✓ | ✗ | ✓ |
| 07-09 06:02 | d6e6fb86 | BALANCE/NEUTRAL/WAIT/0.3 | REVERSAL_BOTTOM/LONG/WEAK/0.45 | ✗ | ✗ | ✗ |
| 07-09 07:03 | e62e71f8 | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_UP/LONG/WEAK/0.35 | ✗ | ✗ | ✗ |
| 07-09 08:02 | bc519a68 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-09 09:02 | 1ffdfe93 | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.5 | ✓ | ✗ | ✓ |
| 07-09 10:02 | 4bf85c7f | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_UP/LONG/MODERATE/0.5 | ✗ | ✗ | ✗ |
| 07-09 11:02 | 25390fda | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.5 | ✓ | ✗ | ✓ |
| 07-09 12:02 | 83b19483 | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.45 | ✓ | ✗ | ✓ |
| 07-09 13:02 | 907a2586 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.7 | ✓ | ✓ | ✓ |
| 07-09 14:03 | 501ebf31 | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.5 | ✓ | ✗ | ✓ |
| 07-09 15:01 | 71352697 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-09 16:03 | 33ada275 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-09 17:02 | be236e16 | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.5 | ✓ | ✗ | ✓ |
| 07-09 18:02 | b19682c9 | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_UP/LONG/MODERATE/0.4 | ✗ | ✗ | ✗ |
| 07-09 19:01 | 19db638a | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-09 20:01 | 68838d92 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-09 22:01 | 5ceb8feb | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-09 22:02 | 991d018d | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-09 23:01 | 8d81ab30 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-10 00:02 | 816ed98c | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.45 | ✓ | ✗ | ✓ |
| 07-10 01:04 | 762970b5 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-10 02:02 | 194bbcd9 | BALANCE/NEUTRAL/WAIT/0.3 | REVERSAL_BOTTOM/LONG/MODERATE/0.5 | ✗ | ✗ | ✗ |
| 07-10 03:01 | de6462fe | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-10 04:01 | 57e98aa0 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-10 05:02 | 008f74eb | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-10 06:03 | f54dd82d | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-10 07:03 | 5e6f6792 | BALANCE/NEUTRAL/WAIT/0.3 | REVERSAL_BOTTOM/LONG/WEAK/0.45 | ✗ | ✗ | ✗ |
| 07-10 08:02 | 64a1c6a6 | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_DOWN/SHORT/MODERATE/0.5 | ✗ | ✗ | ✗ |
| 07-10 09:03 | 9b6cd807 | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_DOWN/SHORT/WEAK/0.45 | ✗ | ✗ | ✗ |
| 07-10 10:02 | f49d021f | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-10 11:01 | 58245eb6 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-10 12:01 | cc5dd640 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-10 13:01 | a2e1a836 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-10 14:03 | 46ff8daf | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-10 15:02 | 4bf5ad27 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-10 16:02 | 78ce3d48 | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.55 | ✓ | ✗ | ✓ |
| 07-10 17:02 | 134aa639 | BALANCE/NEUTRAL/WAIT/0.3 | REVERSAL_TOP/SHORT/MODERATE/0.55 | ✗ | ✗ | ✗ |
| 07-10 18:02 | 0309fbca | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-10 19:02 | def7b35c | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_UP/LONG/MODERATE/0.5 | ✗ | ✗ | ✗ |
| 07-10 20:03 | 1c87155b | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.55 | ✓ | ✓ | ✓ |
| 07-12 22:01 | bd7719d5 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.65 | ✓ | ✓ | ✓ |
| 07-12 22:02 | bd928835 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.65 | ✓ | ✓ | ✓ |
| 07-12 23:01 | 438f3c34 | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-13 00:01 | 6ce5093b | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_DOWN/SHORT/MODERATE/0.5 | ✗ | ✗ | ✗ |
| 07-13 01:01 | 47f26e4c | BALANCE/NEUTRAL/WAIT/0.3 | COILING/NEUTRAL/WAIT/0.45 | ✓ | ✗ | ✓ |
| 07-13 02:02 | fecdb976 | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_DOWN/SHORT/MODERATE/0.5 | ✗ | ✗ | ✗ |
| 07-13 03:02 | ed22e4ef | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.5 | ✓ | ✓ | ✓ |
| 07-13 04:02 | a72903b9 | BALANCE/NEUTRAL/WAIT/0.3 | CONTINUATION_DOWN/SHORT/WEAK/0.4 | ✗ | ✗ | ✗ |
| 07-13 09:09 | 871aad2c | BALANCE/NEUTRAL/WAIT/0.3 | BALANCE/NEUTRAL/WAIT/0.6 | ✓ | ✓ | ✓ |
