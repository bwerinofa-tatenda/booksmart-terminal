# E2g. The expiry pin on gold

**Status:** idea. **Track:** edge, as E2. **Prior:** Medium (catalog 4.2, "GC medium").
**Products:** GC. **Data, from:** options 06-15, as E2. **Timeframes:** expiry day, after 12:00
ET, as E2.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

E2's pin, on gold only. On the day a monthly gold option (OG) terminates, price near the strike with
the largest open interest is pulled toward it in the last hours before termination. A move away
from the strike in that window is faded, back toward it. Gold is the product where the pin has a
structural reason: COMEX gold options are American and exercise into GC futures, the same structure
in which the pin was measured (R-B S8; catalog 4.2). What changes against E2 is the product and a
control: serial-month expiries separate the pin from the futures roll (library section 5).

## Why it should work

- Golez and Jackwerth found the pin in S&P 500 futures on days when options on those futures
  expired: settlement within $0.375 of a strike on about 21.3% of expiries against 15% expected
  (grade A on S&P futures options, R-B S8). For gold it is a transfer of mechanism, graded C; no
  gold pinning study exists that R-B could find (R-B S8, section 3).
- Physical exercise into futures is the one structural reason to expect pinning on GC that doesn't
  apply to our ES input, and it is untested for gold (R-B section 3).
- Index volatility is lower on days with expiring options (Adams, Fontaine and Ornthanalai 2024,
  grade A, R-B S9).
- On our tape, gold option expiry days are quieter (*observed*, R-B S9). R-C reads this as agreeing
  in sign with the pinning mechanism (R-C E19, E23).
- The roll may explain the same quiet. For even-month contracts the option terminates a few days
  before GC first notice day, inside the futures roll window, so "quieter" may be the roll and not
  the options (*mechanism*, an inference, R-B S9 and section 3).

## Definition

- **Day:** a monthly OG termination: four business days before the end of the month before the
  contract month, moved to the prior business day if that is a Friday or the day before an exchange
  holiday, so never a Friday (CME rule read through a search summary, R-B S9; R-C E19). The GC
  calendar in the code implements this rule, and its docstring records that it reproduces the two
  monthly chains the system has ingested, OGQ6 on 2026-07-28 and OGV6 on 2026-09-24 (*mechanism*,
  `contract_calendar.py`). R-B S9 hadn't confirmed that we hold such a calendar.
- **Positioning and location:** within one T3 of the largest open-interest strike (catalog 3.6).
- **Defence:** moves away from the strike fail (catalog 3.6).
- **Side:** toward the strike. R-B S8 invalidates on liquidity `BREAKOUT` or svi `TRENDING`.
- **Stop, entry and time limit:** the catalog defaults (catalog 2.6).

**Three points on which the sources give different answers.**

- **The window.** The sketch says after 12:00 ET (catalog 3.6). R-B S8 says the last hour before
  option termination, with at least half the effect in the last 30 minutes. GC's options terminate
  at 12:30 Chicago, which is the 13:30 ET close of gold's day session (catalog 2.6, `gc.py`).
- **The strike.** The sketch says within one T3 of the largest open-interest strike. R-B S8 says
  within one strike interval of the nearest large strike, ideally approaching from below, where
  the pin was stronger (14.71% against 6.62%).
- **The gamma condition.** The sketch requires long gamma (catalog 3.6). GC's regime has no measured
  dealer side, so it neither vetoes nor directs a GC trade (catalog X8), and R-B says to use GC's
  options field only for its calendar and strike grid, and let the flow specialists carry the
  trade (R-B section 3). R-B S8 also traces the pin to individuals reselling or exercising, not to
  dealer gamma.

### Parameters a screen must still fix

- **The window** and **the strike rule**, as above.
- **The readings:** R-B S8 names volume_profile `BALANCE` around the strike and svi `CHOPPY` or
  `NEUTRAL`; the sketch names only failed moves away from the strike.
- **How "largest open interest" is read:** the engine weights an expiry within a day by volume where
  volume is positive, else by open interest (catalog 4.5, finding 3).
- **Monthly only, or weeklies too:** weekly gold options exist (R-B section 3); S9 names the monthly.
- **The target:** the strike itself or 2 R (catalog 2.6).

## How it would be measured

- **Track, edge:** net expectancy after costs against a control, every variant counted (library
  section 1).
- **Control:** serial-month expiries, with no roll nearby, against even-month expiries (R-B S9,
  section 3; library section 5). A pin that shows only on even months is the roll.
- **Data:** options, starting 2026-06-15 (library section 1). One monthly termination falls in each
  month (*mechanism*, the rule above), so the sample is a handful of days; its size is *not
  measured and it matters*.
- **Roll hygiene:** `minute_bars` holds one contract per product, and roll week contaminates any
  pool that spans it (R-C E19; catalog 2.6).
- **Test count:** window, strike and reading variants, times serial and even months (catalog X3).

## Evidence so far

- The *observed* quieter expiry days, above, and no measurement. No screen has scored E2g (library
  section 11).

## Related entries

- **E2:** the parent; its ES and NQ half is dropped.
- **CAL-4** (rank 16), its expiry half folded in. For GC the relevant part is the code note:
  `CalendarFacts` already carries `front_expiration`, `front_dte` and `next_monthly_termination_dte`
  (flag register), and the code builds `next_monthly_termination_dte` from the product calendar's
  option expiry rule (*mechanism*, `mech_inputs.py`). The trader's own expiry examples are equity
  events.
- **G5:** gold's own day session, 08:20 to 13:30 ET, whose close is the termination time.
- **R-C E19:** an OG expiry day is also a context flag for other ideas: expect a lower range, so
  shrink any extension threshold.

## What would move it

- A pull toward the strike on serial-month terminations, where no roll is near, beyond the control
  after costs.
- A measured dealer side for gold, which would decide whether a gamma condition belongs in the rule
  (catalog X8).

## Sources

- `tasks/combination-ideas-2026-09-24.md:209-222` (2.6), `:549-556` (E2), `:786` (verdict), `:840`,
  `:871`, `:876`, `:920-936`.
- `tasks/combination-ideas-2026-09-24/research-options.md:158-171` (S8), `:173-186` (S9),
  `:289-311`.
- `tasks/combination-ideas-2026-09-24/research-timing.md:226-231` (E19), `:257-262` (E23).
- `docs/trader-corpus-specialist-flags-2026-09.md:642-652` (CAL-4).
- `docs/strategy-library.md:42-55`, `:223`, `:246`, `:281` (row), `:422-430`.
- `src/booksmart/core/contract_calendar.py:547-564`; `src/booksmart/ai/mech_inputs.py:235-248`,
  `:279`, `:340`.
