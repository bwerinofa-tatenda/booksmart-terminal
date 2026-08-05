# Where the killzone times actually come from, and what is wrong with them

**Date:** 2026-08-04
**Status:** verified against code and documents. Every claim below has a command behind it.
**Why this exists:** timing is the manual's central pillar. The operator's own Confirmation
notes open with *"This is the most important pillar of confirmation everything else is
secondary."* Before the manual can teach a single session window it has to establish which
clock those windows are on. They are not on one clock. They are on four.

---

## 1. The short version

- The per-zone killzone system **no longer exists in the backend**. `KILLZONES` and
  `KZ_MULTIPLIERS` appear nowhere in `src/` except inside comments in the Pine script.
- `killzones.pine` is now the **only** surviving definition of the 14 windows, and its header
  says it mirrors a symbol that has been deleted.
- The Pine script is **fixed to UTC+2 with no DST handling**, but the windows were designed to
  track **US Eastern**. So the boxes on the chart are correct in the northern winter and
  **one hour late right now** (August = US DST).
- Three separate documents state the same window in three mutually incompatible ways, and the
  developer manual's stated design rationale for the most heavily weighted window is wrong by
  about three hours.
- **The US cash equity open falls in a hole between two killzones**: which is precisely the
  moment the operator has flagged as a trap.

---

## 2. What is actually live

`src/booksmart/killzones/scheduler.py` retains only:

| Surviving | What it is |
|---|---|
| `KILLZONE_SOURCE_TZ = timezone(timedelta(hours=2))` (line 18) | the source schedule is UTC+2 |
| `_SESSION_GROUP_SPANS`. ASIA 00:00–04:40, LON 06:30–11:30, NY 13:00–21:40 | three broad envelopes, UTC+2 source-time, kept byte-for-byte for liquidity-heatmap calibration |
| `KillzoneScheduler.get_current_session()` (line 125) | a **different**, four-session model on a **different clock** |
| `_is_dst_active()` | US Eastern DST, still driving open-hour logic elsewhere |

The live four-session model (lines 133–136) is stated in **UTC**, not UTC+2:

```
SYDNEY    21:00–00:00 UTC
ASIA      00:00–07:00 UTC
LONDON    07:00–13:00 UTC
NEW_YORK  13:00–21:00 UTC
```

So one file carries two session systems on two clocks: `_SESSION_GROUP_SPANS` in UTC+2 and
`get_current_session()` in UTC, with overlapping names and different boundaries. `ASIA` means
00:00–04:40 in one and 00:00–07:00 in the other.

**Verification:** `grep -n "KILLZONES|KZ_MULTIPLIERS|get_current_killzone" src/` returns two
hits, both comment lines inside `killzones.pine`. Nothing in Python.

---

## 3. The windows are anchored to US Eastern, not to CAT

`dm-20-killzone-scheduler.md` lines 49–53 give a three-column conversion table:

| Zone | source-time | UTC (standard) | UTC (DST) |
|---|---|---|---|
| LON2 | 07:40–08:30 | 05:40–06:30 | 04:40–05:30 |
| NY2 | 13:40–14:30 | 11:40–12:30 | 10:40–11:30 |

The DST column is an hour **earlier in UTC**. That is only coherent if the schedule is pinned
to US Eastern: NY2 is 06:40–07:30 ET in both regimes. The DST rule is `_is_dst_active()`, which
computes **US** Eastern DST: not European.

This is the load-bearing fact for the whole manual: **the killzones are an ET schedule wearing
CAT clothing.** They were written down in the operator's local time during a northern winter,
when CAT and the ET-anchored schedule happen to coincide.

Converting the Pine windows to ET:

| Zone | source (CAT-winter) | ET |
|---|---|---|
| NY1 | 13:00–13:30 | 06:00–06:30 |
| NY2 | 13:40–14:30 | 06:40–07:30 |
| NY3 | 14:40–15:30 | 07:40–08:30 |
| NY4 | 15:50–16:20 | 08:50–09:20 |
| NY5 | 16:40–17:30 | 09:40–10:30 |
| NY6 | 18:40–19:30 | 11:40–12:30 |
| NY7 | 21:20–21:40 | 14:20–14:40 |

Read in ET the set suddenly makes sense: **NY3 brackets the 08:30 ET macro data release** and
NY4 runs up to the equity open. That is a coherent design. It was simply recorded on the wrong
clock label.

---

## 4. The equity open is in a gap

NY4 ends **09:20 ET**. NY5 begins **09:40 ET**. The US cash equity open is **09:30 ET**.

There is a twenty-minute hole centred exactly on the open, and no killzone covers it.

On the trader's actual chart (where the Pine boxes are frozen to CAT and do not shift) this
reads differently by season:

| | 09:30 ET open in CAT | Where it lands on the Pine chart |
|---|---|---|
| Winter (EST) | 16:30 | in the NY4/NY5 gap |
| Summer (EDT): **now** | 15:30 | at the closing edge of NY3 (14:40–15:30) |

Either way, **no killzone is centred on the equity open**. This connects directly to the
operator's stated concern that the first minutes of the NY equity open act as a trap before the
real trade: the current timing system has nothing to say about that moment, in either season,
and in summer it mislabels the run-up to the open as the 08:30-data window.

---

## 5. Four documents, four incompatible statements

Every one of these was verified by grep at the line cited.

| Source | Says | Verdict |
|---|---|---|
| `killzones.pine:33` | `NY2 13:40–14:30 (CAT)`, evaluated in `Etc/GMT-2` = UTC+2, **no DST** | numbers right, **fixed to the wrong clock**. One hour late in summer |
| `dm-20-killzone-scheduler.md:53` | NY2 `13:40–14:30` source-time, with a correct DST table | **correct**. The only source that gets the clock right |
| `ug-03-header-bar.md:32` | "NY2 (13:40–14:30 **UTC**)" | **wrong**. Those are source-time (UTC+2) numbers labelled UTC, a two-hour error |
| `ai evaluation prompts/prompt.md:50` | "Primary killzones: LON2 (08:40-09:25 **UTC**) and NY2 (14:40-15:30 **UTC**)" | **wrong twice**. `14:40–15:30` is NY**3**'s source-time window, relabelled NY2 and called UTC |

`prompt.md` is the LLM specialist system prompt. Wrong session times were being fed to the
model as ground truth.

---

## 6. The 1.5× rationale is attached to the wrong window

`dm-20-killzone-scheduler.md:185` gives NY2 the highest significance multiplier, `1.5`, and
line 193 explains why:

> "NY2 (source-time 13:40–14:30) carries the highest multiplier at `1.5`. This corresponds to
> the first 50 minutes after the US cash equity open: the period of maximum futures
> participation and directional commitment."

NY2 is **06:40–07:30 ET**. The cash equity open is 09:30 ET. The stated rationale is wrong by
roughly three hours. NY2 is a pre-market window, not a post-open one.

The window that *is* "the first 50 minutes after the US cash equity open" is **NY5**
(09:40–10:30 ET), and `dm-20:181–185` weights NY5 **down** as a thin tail session.

So the most heavily weighted killzone in the system was weighted on a justification that
belongs to a different window: and the window the justification describes was penalised.
Since `KZ_MULTIPLIERS` is now dead code this is not a live scoring bug, but it is a live
**doctrine** bug: it is the reasoning the operator would otherwise inherit, and it has already
propagated into the user guide's "plan your highest-conviction trades around NY2."

---

## 7. What this does to the plan

1. **~~No session window enters the manual as fact until the timing study runs.~~ The study has
   now run**: `timing-study-2026-08-04.md`. It graded all fourteen killzones against six months
   of our own bars and found the significance multipliers inverted: NY2, weighted highest at
   1.5×, measures 0.37× on ES. The manual takes its windows from the measurement, and the three
   rival eyeballed systems become historical context rather than instruction.

2. **State every window in exchange-local time, with the CAT translation as a courtesy.** The
   whole failure above is one root cause: windows recorded in the operator's local clock, which
   has no DST, describing events on clocks that do. This retroactively justifies the drafting
   rule already in force: *anchor times to the exchange, not to CAT.*

3. **The equity-open gap is a manual chapter, not a footnote.** The operator independently
   identified the open as a trap; the timing system has a hole there. That is a question the
   study should answer directly: what actually happens in 09:25–09:45 ET on ES and NQ.

4. **~~The Pine script needs re-anchoring.~~ CORRECTED 2026-08-04: do not re-anchor it.**
   This recommendation was written before the timing study ran and the measurement overturned it.
   Grading both readings against six months of bars: the ET-anchored reading puts **ASIA1 at
   0.01× concentration: entirely inside the CME maintenance halt**, which is absurd for a
   "killzone" and is strong evidence the schedule was designed in CAT and that the backend's
   US-DST re-anchoring was itself the bug. The fixed-CAT reading the Pine draws is closer to the
   original intent.

   But the more important result is that **the choice barely matters, because both readings are
   poor**. Under either one, only three or four of fourteen zones select volume at all, and for
   ES and NQ every London and Asia zone is dead time (0.17–0.52×). Re-anchoring would move a
   grid that is misplaced to a different wrong place. **Replace the windows with the measured
   ones instead**: see `timing-study-2026-08-04.md`.

5. **`prompt.md`'s session times should be corrected or the file retired** if it still feeds any
   prompt path. The specialists are dark under the mechanical switch-off, so this is not
   presently reaching production, but it must not be reactivated as-is.
