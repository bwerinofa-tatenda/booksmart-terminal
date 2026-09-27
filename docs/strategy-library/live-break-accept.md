# `live-break-accept`. The `BREAK_ACCEPT` episode signal

**Status:** live. **Track:** review. **Prior:** none; the index gives a live row no prior.
**Products:** ES, GC, and NQ. **Data, from:** episodes, since 08-25 (index section 1).
**Timeframes:** one-minute closes, within 30 minutes of the break.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

Price leaves the settled value area and closes outside it for two minutes on enough volume: the
break is "accepted". The episode is promoted for the side of the break. From 2026-09-14 the
platform faded it: a promoted break added its weight to the opposite side's case, and a signal named
BREAK_ACCEPT went out on that opposite side when the case was strong enough and the break was its
freshest support. From 2026-09-23 the break filed nothing (D581); the code now files it again
(D602). The signal carries a side and a level, and no entry, stop, or target
(*mechanism*, `break_accept.py`, `ledger.py`, `episode_emission.py`; D565).

## Why it should work

- The detector's premise is auction theory: a close outside value on volume is acceptance, and
  accepted price continues (*convention*, catalog C1's sketch; `break_accept.py`).
- Against it: two closes and 150 contracts were borrowed from the level-reaction monitor and never
  fitted. The median promoted episode lasts 59 s on ES, 71 s on NQ, and 88 s on GC, and the median
  ES volume outside is 823 against a floor of 150, so "two closes outside a 70% value area is a
  poke" (*measured*, ledger 8.60).
- The volume floor sums every contract in a minute that closed beyond the edge, including those
  printed inside, and the practitioner states no threshold (15 of 3,022 sentences) and makes the
  call within about 5 to 10 minutes (*measured*, ledger 8.66). Catalog C1 says "the shipped rule
  counts volume the way 8.66 says is wrong".
- For the fade: the catalog groups the trapped side of a failed break as positioning (catalog 2.2),
  and B1 trades the failed break.

## Definition

Every item is *mechanism*, read from the code at the commit above.

- **Acceptance:** consecutive one-minute closes outside the settled value area (70% of volume), with
  the volume of those minutes summed. The shipped floors are 2 closes and 150 contracts on all three
  products; the ES template's `acceptance_min_volume: 1250` sits in the liquidity section and
  doesn't reach this tracker (ledger 8.60). A close back inside ends the run, and a run that wasn't
  accepted publishes REJECTED.
- **Open:** a run that starts outside an edge opens the episode at that edge. Above is LONG, below
  is SHORT.
- **Verdict:** acceptance on the same side is PROMOTED; REJECTED is INVALIDATED; no acceptance
  within 1,800 seconds is EXPIRED; a contract roll is INVALIDATED. The daily reset resolves only
  this type.

**The acceptance prior conflicts.** The detector's docstring says the prior is "three to five
closes"; the code and its config use two, and Tower and ledger 8.60 describe the shipped rule as
two closes. Both are cited.

**How an episode becomes a signal.** The weight is 0.10. With the fade on, a PROMOTED break files
+0.10 on the opposite case; an INVALIDATED one takes 0.05 off its own side; an EXPIRED one files
nothing. The case decays with a half-life of 3,600 seconds. A signal needs emission enabled (it is
on all three templates), the case at or above the threshold (GC 0.36, ES 0.40, NQ 0.32), and a
positive contribution under 900 seconds old with no newer negative one, not yet spent. At most three
go out per product per killzone. Its confidence is LOW, and it stays out of the target and stop
lifecycle.

**Production has run three filing rules in the index's window** (*measured* where marked):

1. Filed for the break's own side, until D565's fade reached the image built 2026-09-14 16:34Z
   (D581's row).
2. Faded, from then to 2026-09-23 09:48:25Z.
3. Not filed at all from 09:48:25Z (D581, arm (b), *measured*, Tower 2.1), so no signal after that
   can be confirmed by a break.

The code at `bba31395` files it again by default (D602, 2026-09-26), live at the next image
rebuild; a template may still turn it off (D582). Whether that rebuild has happened is not in the
sources read.

### Parameters a screen must still fix

- The acceptance floors: closes, volume, and whether the volume counts only contracts beyond the
  edge (D582's screen and floor replay, `tasks/vp-specialist-upgrade-2026-09-21.md`).
- A stricter 3 or 5-close rule can't be replayed from stored rows; the Tower replay defines its own
  from minute bars (Tower).
- The deadline: 1,800 seconds against the practitioner's 5 to 10 minutes (ledger 8.66).

## How it would be measured

- **Track, review:** the weekly signal review judges live signals (D506; index section 1).
- **Control:** none named for the live family. The ledger's replays score with-side excursion at 60
  minutes against a local control of plus or minus 60 minutes, in T3 units.
- **Data:** episodes since 08-25; the family's signals since 09-01 are ES 16, GC 15, NQ 10 (index
  section 3), across the three filing rules above.
- **Test count:** no source places the live family in a screen's family (catalog X3). The catalog's
  verdict keeps C1 as B1's control; the index's revision 3 moves B1's control to the plain failed
  break and keeps C1 as the Tower replay's other direction. Both are cited.

## Evidence so far

- As an episode, promoted rows: 60-minute T3 hit rate 45.5%, 7.2 points under its control (n 585),
  worse on both sides (SHORT -6.5, LONG -8.3) (*measured*, ledger 8.60). It fades on every product,
  regime, and session: d_mfe -0.21, d_mae +0.20 T3 at 60 minutes on 586 rows (*measured*, ledger
  8.61).
- **With its side.** Catalog C1 gives "-0.41 T3 at 60 minutes (z -5.8, ledger 8.67)", which pairs
  two of 8.67's rows. Ledger 8.67's figures are for all ledger emits under a fade-off replay: -0.41 (z -5.1, n 453) over
  08-25 to 09-12, and -0.42 (z -5.8, n 506) over 08-25 to 09-22. The emits a break confirmed scored
  -0.50 (z -3.4, n 106) (*measured*, ledger 8.62, 8.67). Both readings are cited.
- **Faded.** The 132 break-confirmed emits that only the filing arm produces scored +0.41 T3 (z
  +3.4); flipping only promoted rows gave +0.41 (z +2.9, n 103). Ledger 8.62 says the flipped figure
  is "largely `shipped`'s -0.50 read from the other side, not independent evidence" (*measured* and
  *mechanism*, ledger 8.62, 8.68).
- Not filing it at all: -0.30 T3 (z -3.0, n 288), against -0.01 (z -0.1, n 530) with the faded
  break filing (*measured*, ledger 8.68). All of these are at the gate, before the cap, over one
  window, with no holdout (*not measured and it matters*).

## Related entries

- **C1:** the accepted break traded with its side; contradicted, kept as B1's control.
- **B1:** the failed break at a named reference, the Tower replay's lead direction.
- **B2:** the faded break confirmed by a second family, queued for forward confirmation.
- **Tower "Breakout or breakdown":** screen both directions, led by the failed break.

## What would move it

- The forward test ledger 8.67 names and hasn't run: the scorer over rows resolved after a filing
  change ships.
- D582's screen: acceptance followed by continuation more often than rejection, against the same
  product and hour; if it shows no spread, D582 says delete.

## Sources

- `src/booksmart/episodes/detectors/break_accept.py:41`, `:54-63`, `:97-199`.
- `src/booksmart/indicators/volume_profile/config.py:15-34`;
  `src/booksmart/indicators/volume_profile/acceptance.py:30-223`.
- `src/booksmart/episodes/runner.py:228-273`; `src/booksmart/episodes/ledger.py:73-99`,
  `:346-354`, `:428-510`, `:543-558`; `src/booksmart/episodes/episode_emission.py:50-126`.
- `config/templates/gc-default.yaml:152-155`, `es-draft.yaml:70`, `:184-187`,
  `nq-draft.yaml:192-195`.
- `docs/work-inventory.md:601` (D602), `:621` (D582), `:622` (D581).
- `docs/strategy-library.md:48`, `:159`, `:200`, `:377`, `:427`.
- `tasks/tower-autodesk-2026-09-23.md:222`, `:226-227`, `:300`.
- `tasks/combination-ideas-2026-09-24.md:101-107`, `:465-475` (C1), `:777`.
- `docs/market-dynamics-ledger.md`: 8.60 at `:7667`, 8.61 at `:7726`, 8.62 at `:7774`, 8.66 at
  `:7930`, 8.67 at `:7971`, 8.68 at `:8049`.
