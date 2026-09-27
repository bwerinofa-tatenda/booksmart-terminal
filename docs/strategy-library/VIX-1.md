# `VIX-1`. VIX as confirmation

**Status:** blocked: no VIX series (D577 deferred it). **Track:** flag. **Prior:** none given; rank 3
in Flags section 10.
**Products:** the corpus reads VIX against ES; NQ and GC need their own series (see Definition).
**Data, from:** none stored. **Timeframes:** none named; the rule reads a break and hold.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

Every plan the corpus trader writes names a pair of VIX levels beside the price levels. A break and
hold above a price level with VIX below its level confirms strength; a break and hold below with VIX
above its level confirms weakness. When price breaks and VIX doesn't follow, the trader reads it as a
warning of a reversal, and so as a trade setup. Once price and VIX agree, there is no fading. VIX-1
isn't a trade by itself: it is a condition on a break, which confirms the join or permits the fade.

## Why it should work

- The sources give practice, not a mechanism: the rule is the author's (*convention*, Flags VIX-1).
  Its role is confirmation of a level break, with non-cooperation read as a fade setup; it never
  sizes risk (*observed*, D577, from 398 post bodies).
- Against building it: D577 argues that delta, svi, absorption, and options flow already confirm or
  refuse a break from the traded instrument's own tape, while VIX is a 15-minute-delayed proxy one
  market removed (*mechanism*, D577's reasoning).
- The volume profile gap analysis puts the role on the traded instrument's own acceptance beyond a
  level (VP R6: time and volume beyond a reference confirm the break, a quick return inside doubts
  it), whose numbers are still to be fitted (*convention*, gap analysis section 9).

## Definition

- **The levels:** two daily VIX levels, which the author marks as support and resistance on the VIX
  chart itself. No post states how they are derived (*observed*, VP plan section 9), and the FAQ
  that might have said can't be fetched (*measured*, the same section).
- **Confirmation:** "break and hold above # with vix below # # would confirm strength" (908 posts)
  and the mirror for weakness (906 posts) (*convention*, Flags section 7).
- **Non-cooperation:** "a non cooperative vix may suggest possible reversals i e trade setups" (931
  posts). A divergence is read the same way: "note the VIX divergence on the lower low in ES"
  (*observed*, capture 2025-03-12).
- **The fade veto:** "There should be no fading once ES > 4117 and VIX < 17.80." (*observed*,
  capture 2023-04-28, quoted in DIR-4). DIR-4 fades a failed breakout only while VIX doesn't confirm
  it.
- **In the code:** no VIX anywhere; `rg -i vix src/` returns nothing (*measured*, D577).
- **The register's screen:** a VIX series first, then BOOK-1's break events split by VIX agreement.
  GC's proxy is its own question (Flags VIX-1).

**Which series, where the sources disagree.** D577 names the cheapest route as the change in
at-the-money implied volatility off the SPX and NDX chains the CBOE feed already pulls, and says NQ
would need VXN and GC would need GVZ, which is computed off GLD options, the proxy D217 removed on
purpose. The flag card summarises D577 as naming "CBOE at-the-money implied volatility, with a proxy
for GC from the Rithmic chain". D577's row as written names no Rithmic-chain proxy for GC. Per-strike
IV is stored, so an at-the-money series is measurable (catalog, I1). ES and NQ IV is delayed in the
event windows (library section 10, the R-B S11 row).

### Parameters a screen must still fix

- **The series:** VIX itself, or D577's at-the-money IV change off SPX and NDX. For NQ, VXN, or
  else NDX IV. For GC, either the Rithmic-chain proxy the card names or no series at all.
- **The levels:** the author's are hand-picked with no stated rule (D577), so a machine needs one,
  and no source gives it. D577's second reopen trigger is a derivable rule for them.
- **"Agreement":** the VIX level crossed, or VIX moving the confirming way; the sentences don't say.
- **"Hold":** VIX-1 doesn't define it. R6's acceptance numbers are the nearest, and still unfitted.
- **Delay:** VIX is 15 minutes late (D577), and the CBOE chains are delayed too.
- **Timing:** the buckets, named in the flag's plan before any number exists (Flags section 2).

## How it would be measured

- **Track, flag:** the three checks of the 2026-09-24 ruling. An outcome sets a parameter of the
  integration and never passes or fails the concept (library section 1; Flags section 2).
- **Data check:** it fails today; there is no series (*measured*, D577).
- **The split:** BOOK-1's break events with VIX agreeing against the same events without it
  (Flags VIX-1). The census's events start GC on 2026-04-01 and ES and NQ on 2026-06-01; an IV proxy
  can reach back only to the options tier's 2026-06-15 (library section 1).
- **Test count:** none added to an edge family. A timing cell that passes is a candidate that needs
  its own holdout (Flags section 2).

## Evidence so far

- **The corpus** (*measured*, Flags census): V-VIX in 835 captures (741 posts) and 506 text posts,
  plus 931 posts carrying a standing VIX sentence, 864 in the union. V-VIXCONF in 36 captures and
  155 posts; placed confirmation callouts by year, 2023 to 2026: 27, 5, 2, and 0, because the
  standing sentences carry the rule after 2023. The legend check puts 34 of V-VIXCONF's captures at
  a price and 2 in the key only.
- The volume profile doctrine counts the volatility index (G8) in 965 posts (gap analysis
  section 9). It counts on its own register's rules, so the two numbers differ by instrument, not by
  error.
- **On our tape:** nothing. Whether VIX agreement changes a break's outcome on ES, NQ, or GC is *not
  measured and it matters*.
- **D577's first reopen trigger**, break confirmation as a measured weakness, has two readings. The
  BOOK-1 census plan says its step 4 counts answer it (section 7). The gap analysis says R6 closes
  the trigger "on this footing without reopening the row" (section 9). The census verdict states no
  reading on D577 (census plan section 8), so which one holds is left open here.

## Related entries

- **BOOK-1 and B1:** the break events VIX-1 would split.
- **DIR-4:** fade only after the breakout fails, and never while VIX confirms it.
- **C1:** the break accepted, which VIX-1's confirmation would favour.
- **CROSS-1, H1 and H2:** the other cross-market read, ES against NQ.
- **I1:** the gamma flip, to be tested against at-the-money IV. Most of GEX's volatility information
  is already in VIX and ATM IV (R-B refutation 2, grade B).
- **CAL-4:** VIX expiry as event risk, a different use of VIX.
- **Tower:** lists VIX-1 as a context candidate that needs a VIX series first.

## What would move it

- A stored VIX or at-the-money IV series with a rule for the levels, which removes the data block.
- D577 reopening: a measured weakness in break confirmation that the existing dimensions don't
  cover, or a derivable rule for the two levels (D577).
- Then the split of BOOK-1's events by agreement, which would set a parameter, not a verdict.

## Sources

- `docs/trader-corpus-specialist-flags-2026-09.md:68-93` (section 2), `:218-221` (legend check),
  `:300-307` (standing rules), `:647` (CAL-4), `:684-702` (VIX-1), `:793-806` (DIR-4), `:983` (rank),
  `:1159-1160` (census rows).
- `docs/work-inventory.md:624` (D577).
- `tasks/vp-specialist-upgrade-2026-09-21.md:854-871` (section 9).
- `docs/vp-gap-analysis-2026-09.md:287-302` (section 9).
- `tasks/book1-screen-2026-09-24.md:137`, `:418-419`, `:421-480` (section 8).
- `tasks/combination-ideas-2026-09-24.md:801` (I1).
- `tasks/combination-ideas-2026-09-24/research-options.md:342` (refutation 2).
- `tasks/tower-autodesk-2026-09-23.md:336-338`.
- `docs/strategy-library.md:42-55`, `:338`, `:412`.
