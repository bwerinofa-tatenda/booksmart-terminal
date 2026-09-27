# Rithmic history depth: recheck, 2026-09-27

**STATUS:** measured; waiting on the operator. Ruled 16:40Z: no paid data; history comes from
  Rithmic, and if that is absolutely insufficient the operator may email Rithmic on Monday
  2026-09-28 (register, "history comes from Rithmic only"). The namesake depth probe ran at 16:46Z
  on the operator's go: Rithmic serves 458 gold front-month sessions with the split, 2018 to 2022
  (last section). The bridge was restarted and logged in at 16:49:08Z
**LAST UPDATED:** 2026-09-27T16:49:43Z
**DONE:** task opened `97005170`; probe results recorded below (committed with this update).
**NEXT:**
- Sonnet research leg dispatched 2026-09-27T05:53Z (general-purpose, model sonnet, background).
  - Report path: `tasks/historical-data-research-2026-09-27.md`.
  - Reading the repo at `1e0ab4ce`.
  - Scope: public documentation and vendor pages only. What Rithmic's history plant serves (depth,
    expired contracts, retention, per-system differences), and priced alternatives for years of
    GC, ES and NQ minute or tick data with aggressor side. No repo edits except its report, no
    `.env`, no database, no Rithmic login, no docker.
  - Check: `ls tasks/historical-data-research-2026-09-27.md`.
- Research leg returned 06:10Z; report committed with its verification below. Waiting on the
  operator for the live-system test (see "Research leg, and what I verified from it").
- The 06:02Z background wait died with the session. The login failures are Rithmic's weekly Sunday
  maintenance (section at the bottom), which ended between 10:27Z and 12:47Z on earlier Sundays.
  After it ends and before 22:00Z, rerun the depth probe command in that section. Check that
  logins are back first: `docker logs --since 2026-09-27T09:00:00Z booksmart-rithmic-bridge-1 2>&1
  | grep session_stable_backoff_reset`.
- A background watcher on the bridge, started for that check, was reaped by Claude Code for low
  host memory. At 10:19Z the bridge was still refused with `rp_code 13`. The operator ruled no
  watcher while the maintenance window lasts ("if the maintanance window isnt over whats the point
  of the check?", register, "the tuner's mutation check and suite rerun"): check the bridge once,
  after 12:47Z, then probe. Overtaken: the history plant came back first and the probe ran at
  11:04Z (section at the bottom).
- **Paused, 14:01Z.** Nothing runs on this task without the operator's go. On a go, the next step is
  the maintenance recheck in the last section: once the bridge's ticker plant has logged in on a
  Sunday, or on any weekday, rerun `<scratchpad>\namesake_probe.py` for the `GCZ2` and `GCZ6`
  2016 rows only, one login per request, user line redacted. The script is scratch and may be gone;
  it is `scripts/probe_history_depth.py`'s `run_replay` with `time_bar_req` and `tick_bar_req`.
- **Bridge stopped for the operator's R|Trader Pro test, 15:58:44Z** (`docker stop
  booksmart-rithmic-bridge-1`, exit 143), so the operator can log in and open an expired contract
  (OPEN item 1). The bridge had logged in cleanly at 15:56Z, so the maintenance was over. Its restart
  policy is `unless-stopped` and the autoheal task restarts only the engine and caddy, so nothing
  brings it back on its own. **Start it before Globex opens at 22:00Z, or tape is lost:**
  `docker start booksmart-rithmic-bridge-1`, then check `rithmic.connected` in its log.
- **Operator's R|Trader Pro result, reported by 16:19Z** (observed): "History not showing on the
  charts function of rtrader, the account shows rithmic paper trading". Missing control: whether a
  live contract (`GCZ6`) shows history on the same chart. If it doesn't either, the test says
  nothing about expired contracts.
- What is stored now, measured from `public.minute_bars` by 16:19Z: GC 2026-03-04 to 2026-09-25
  (`GCM6`, `GCQ6`, `GCZ6`), ES and NQ 2026-02-12 to 2026-09-25, about 150 weekdays each, with the
  bid and ask split on 89 to 100% of bars. The gap the research needs filled is the front month
  before that, with the split, because the arms read delta (`scripts/first_screen_arms.py:127, 139,
  235`).
- **Is Rithmic enough?** The edge process needs 1,369 to 3,604 pooled trades per setup for 80% power
  at +0.1 R, and projects F4 1,771, A4 873 and A5 659 by 2027-09-24 on forward sessions alone
  (`tasks/edge-process-2026-09-27.md`, "Batch 1's expected gate", another session's projection).
  Unseen history would shorten that wait. What the namesakes add turns on two unmeasured facts:
  the year the split starts (absent November 2016, present November 2019), and how much of each
  namesake contract's front-month life is served. The December contract is gold's front month from
  about August to late November (`GCZ6` is stored from 2026-08-02, `GCQ6` to 2026-08-03), so if the
  split starts in 2019 the December namesakes alone could add about 250 sessions (2019 to 2021);
  the June namesakes add more only if `GCM9` to `GCM1` are listed, which isn't measured. As a
  projection, 250 gold sessions could matter for F4 but don't close A4's or A5's gap, which need
  about four to five times their projected trades. The probe that settles it: minute bars for each gold namesake across
  its whole front-month life, with the bid and ask sums per session, run while the bridge is down
  and on a go.
- **Probe run 16:46Z on the operator's go; bridge restarted.** 458 sessions with the split (last
  section). `docker start booksmart-rithmic-bridge-1` at 16:49Z; `rithmic.login_response rp_code 0`
  and `rithmic.connected` at 16:49:08Z. Next is the operator's: the Monday email, and a go for a
  loading plan if the 458 sessions are to be used.
**DECIDED:**
- The operator named the subscription: Rithmic ("the historical plant should have that data check
  again").
- Probe now, while Globex is closed until 22:00Z: the probe's login evicts the bridge's live-bar
  history session (one session per login), which costs no bars with the market shut and heals on
  its own (`rithmic.live_bar_session_stable_backoff_reset`).
**OPEN:** whether to email Rithmic on Monday for what the namesakes can't reach (gold's February,
  April and August contracts from 2019, everything from July 2022, and ES and NQ before February
  2026), which is the operator's call. Loading the 458 sessions is a separate plan and needs a go,
  because those symbols trade live again from 2028 and `minute_bars` keys on the symbol. The two
  maintenance-tail results are settled outside the window: `GCZ2` is `rp_code 7` and 2016 has no
  split.

## What was already measured

- `GCM6` and `GCJ6` returned `rp_code 7` "reference data not available" from the history plant in
  early July 2026 (`docs/archive/booksmart-data-phase0-measurements.md`, backfill table).
- `ESM6`, `NQM6`, `GCJ6` and `GCG6` returned the same on 2026-08-05, in about 0.2 s each, while the
  live `ESU6` returned 9,850 bars through the same code path (memory
  `expired-contracts-deleted-from-plant`).

## Probe, 2026-09-27

Two `scripts/backfill_minute_bars.py --dry-run` runs at `97005170`, 05:53:40Z (CME, `--months 1
--chunk-days 14`) and 05:54:04Z (COMEX, `--months 2 --chunk-days 30`). Gateway
`rprotocol-nyc.rithmic.com`, system `Rithmic Paper Trading`.

| Symbol | Exchange | State on 2026-09-27 | Answer | Time |
| --- | --- | --- | --- | --- |
| `ESU6` | CME | expired 2026-09-18, 9 days | `rp_code 7` "reference data not available" | 0.3 s |
| `NQU6` | CME | expired 2026-09-18, 9 days | `rp_code 7` | 0.3 s |
| `GCQ6` | COMEX | expired 2026-08-27, 31 days | `rp_code 7` | 0.3 s |
| `ESU26` | CME | expired, two-digit year | `rp_code 7` | 0.3 s |
| `ESZ26` | CME | live, two-digit year (format control) | `rp_code 7` | 0.3 s |
| `ESZ6` | CME | live (control) | 18,650 bars, 2026-08-27 to 2026-09-25 | 7.2 s |
| `GCZ6` | COMEX | live (control) | 20,000 bars from 2026-07-28 | 3.8 s |

Readings:

- **measured**: every expired contract asked for returns `rp_code 7` in 0.3 s, and the live
  control through the same code path and login returns bars. This repeats the July and August
  result on two more expiries, one of them only 9 days old.
- **measured**: the two-digit year is not a form the plant accepts, since it refuses the live
  `ESZ26` too. The `ESU26` refusal therefore says nothing about the contract.
- **observed**: the retention after expiry is under 9 days on this system.
- **measured, a side finding**: a single time-bar replay returns at most 10,000 bars. Three
  windows that span more than 10,000 minutes returned exactly 10,000 (`ESZ6` 2026-09-10 to
  09-24; `GCZ6` 07-28 to 08-27 and 08-27 to 09-26, the second ending at 2026-09-07 14:32Z), which
  confirms the cap `HistoryPlantClient.cs` marks as suspected (`HistoryReplayCapSecondary`). The
  default `--chunk-days 7` stays under it (7 x 1,380 = 9,660).
- **not tested, and it matters**: every probe so far ran on `Rithmic Paper Trading`. Whether a
  live system (`Rithmic 01`) or a paid history tier keeps expired contracts needs other credentials
  or Rithmic's own answer; the research leg covers the documentation side.

Cost to the running bridge: each probe login evicted the live-bar session (`live_bar_forced_logout`
at 05:53:42, 05:53:48 and 05:54:05Z), and it logged back in within 5 s each time (05:54:10Z last).
`rithmic.live_bar_session_stable_backoff_reset` followed at 05:55:10Z, so the bridge is recovered.
The market is closed, so no bars were lost.

## What the R|Protocol 0.89 docs say

Source: `docs/RProtocolAPI.0.89.0.0/0.89.0.0/` (the reference guide PDF, its text dump
`doc/rg_dump.txt`, the `proto/` files and `samples/`), read 2026-09-27. The guide is 20 pages,
mostly a template table and login and market-data examples.

- **Nothing about expired contracts, retention, or depth by system.** No proto field, template,
  release note or change-log entry mentions expiry, a history horizon, or an archive request
  (grep for `expir`, `histor`, `retention`, `archive` over the whole folder, run 06:35Z; my first
  grep of `Release.Notes` and `change_log` used a glob that matched no file, so it proved nothing).
  "history" there is order and fill history only; `expiration_date` appears only on the live
  instrument-by-underlying lookups.
- **The history-plant templates** are time-bar replay (202: second, minute, daily and weekly bars,
  with `bid_volume` and `ask_volume`), tick-bar replay (206: tick, range and volume bars, also with
  `bid_volume` and `ask_volume`, so a 1-tick bar is one trade with its aggressor side), volume
  profile minute bars (208), and resume bars (210). Every replay request is keyed by `symbol` and
  `exchange` alone, so an expired contract can only be asked for by its own symbol, which is what
  the probes did.
- **Truncation, stated in the guide** (`rg_dump.txt:1888`, section 4): "if the number of returned
  bars is a round number (such as 10000), then it is possible that the request was truncated. One
  can request the missing bars by shifting the time period of the original request". This matches
  the 10,000-bar cap measured above.
- **Paging, which the guide doesn't explain and the release notes do:** a replay request carries
  `resume_bars` (153642), its response carries `request_key` (132758), and `RequestResumeBars`
  (210) takes that `request_key`. `Release.Notes:253` says clients "can use this request to pull
  the next chunks of bar data that were left out (due to the max allowed limit per chunk)".
  Neither `HistoryPlantClient.cs` nor `scripts/backfill_minute_bars.py` uses it; both shift the
  window instead, as the guide says.
- `samples/samples.py/SampleBar.py:411` replays tick bars for 2020-07-20, but the symbol comes from
  the command line, so it shows the request shape and nothing about how deep the plant goes.

## Research leg, and what I verified from it

The Sonnet leg's report is `tasks/historical-data-research-2026-09-27.md`. I re-read the claims a
decision rests on, 2026-09-27 06:10Z to 06:25Z:

| Claim | Verified how | Result |
| --- | --- | --- |
| Rithmic history starts at each contract's creation, expired contracts included | Optimus Futures moderator, 2019-11-11, page read directly | **vendor-stated**: "the data provided by Rithmic starts from the creation date of each corresponding contract" and "For regular futures contracts, their historical data extends to the creation date of the contract" |
| Rithmic tick data back to December 2011, 40 GB per user per week | Search-engine summaries attributing it to rithmic.com and AMP's FAQ; rithmic.com renders only in a browser and never finished loading in Chrome, AMP returns 403 | **unread**: repeated across summaries, not read on a page |
| Sierra Chart Denali: CME tick data from 2011, 1-minute from June 2008, bid and ask trade volume "100% accurate" for CME | Sierra Chart's Denali page, read directly | **documented**; the aggressor split reaches back only as far as the tick data, so 2011 |
| Denali needs an Integrated package | Sierra Chart's packages page | **documented**: package 10 $36, 11 $46, 12 $56 a month, plus a CME exchange fee of $2 to $145 a month |
| Sierra's `.scid` files carry `BidVolume` and `AskVolume` and can be read outside Sierra | Sierra Chart's intraday file format page | **documented**: the record is DateTime, Open, High, Low, Close, NumTrades, TotalVolume, BidVolume, AskVolume, "so that you can read the data in other programs" |
| Databento Standard $199 a month gives 12 months of trades; more history is pay-as-you-go | Databento pricing page | **documented**: OHLCV 16+ years on every plan, trades and TBBO last 12 months on Standard, 16+ years on Plus ($1,750 a month, annual); $125 free credit for 6 months; the per-GB rate is behind the calculator |

Readings:

- **observed, and it contradicts our measurement**: Rithmic's resellers say the plant serves an
  expired contract back to its creation. Our R|Protocol probes on `Rithmic Paper Trading` get
  `rp_code 7` for every expired contract. **The leading explanation is the system**: the reseller
  statements come from live brokerage customers, and every probe we ran used the paper system. Not
  tested, and it matters.
- **The discriminating test is the operator's**, since it needs their subscription's login:
  open a chart of an expired contract (`ESU6` or `GCQ6`) in R|Trader Pro or any Rithmic platform
  on that login and see whether history loads; or say which Rithmic system the subscription runs
  on, so a probe can be pointed at it.
- **vendor-stated**: Rithmic warns that heavy history requests can suspend a login's history-plant
  access (Jigsaw blog, quoted in the report). Five years of minute bars for three products is far
  below 40 GB, but a tick-level pull is not.
- If Rithmic's live system also refuses expired contracts, Sierra Chart Denali is the cheapest
  documented route: $36 to $46 a month for tick data from 2011 with the aggressor split, in a file
  format whose bid and ask volume columns map straight onto `minute_bars`.

## Depth probe of live contracts, 06:00Z: failed on Rithmic's Sunday maintenance

`scripts/probe_history_depth.py --symbol GCZ6 --exchange COMEX --extra-symbols GCZ7,GCZ8
--lookback-hours 4 --skip-live` at 06:00:05Z: every request ended `ConnectionClosedError: no close
frame received or sent`. **Not caused by the probe**: the bridge's ticker-plant connection
(`rithmic.reconnecting reason=connection_lost`) and its live-bar connection both lost their sockets
at 06:00:04Z, one second before the probe started, with "The remote party closed the WebSocket
connection without completing the close handshake". A history-plant login can't close a
ticker-plant socket, so the gateway `rprotocol-nyc.rithmic.com` was dropping connections from
06:00:04Z.

**Cause, measured 09:10Z: Rithmic's weekly Sunday maintenance, not a fault.** From 07:41Z the
gateway stopped closing the sockets and answered every bridge login with `rp_code 13, permission
denied` (bridge log, `rithmic.login_response`); the system list kept loading. The bridge's
`connected` metric in `system_metrics` shows the same window on every Sunday on record: down from
06:00:45Z to 10:27Z on 09-06, from 06:00:21Z to 11:03Z on 09-13, and until 12:47Z on 09-20 (the
stack came up at 08:04Z that day). Ruled out: the probes of 05:53Z to 06:00Z (the window opens at
06:00Z on Sundays when nothing probed), and a credential change at the 05:26Z bridge recreate (the
bridge logged in after it, last at 05:54:10Z). `RITHMIC_MAINTENANCE_WINDOWS` doesn't list this
window; with the market shut it costs no tape.

## Depth probe rerun, and the namesake finding, 11:04Z to 11:07Z

The bridge's history session logged in at 11:02:47Z and logged `live_bar_session_stable_backoff_reset`
at 11:03:47Z; the ticker plant still answered `rp_code 13` at 11:03:29Z. Then the depth probe
command above at 11:04:06Z, user line redacted, exit 0. Its WEEKLY request and its last-5-minutes
tick request got `rp_code 13` at login, so the maintenance was still ending.

- **measured**: `GCZ6` minute bars back to 2015-01-05 at $1,209.60, `GCZ7` to 2015-01-14 at $1,261.50,
  `GCZ8` to 2015-05-26 at $1,233.00; 2015-01-01 is the probe's own start bound (`EPOCH_2015`).
- **mechanism**: those can't be the 2026 to 2028 contracts, which COMEX lists at most 72 months
  ahead. They are the 2016 to 2018 contracts that used the same single-digit symbol.

A scratch script reusing the probe's request code (`<scratchpad>\namesake_probe.py`, read-only, one
login per request, two runs, 11:05:53Z to 11:06:07Z and 11:06:51Z to 11:07:17Z) then asked:

| Request | Answer |
| --- | --- |
| `GCZ6` minute, 2016-11-01 | 1,365 bars, $1,276.60 to $1,292.80, volume 183,677, bid and ask volume 0 |
| `ESZ6` minute, 2016-11-01 | 1,364 bars, 2,091.25 to 2,129.50, volume 2,252,900, bid and ask volume 0 |
| `GCZ6` minute, 2026-09-24 (control) | 1,380 bars, $4,279.40 to $4,337.90, bid 67,975, ask 69,903 |
| `GCZ6` minute, 2014-06-02 to 06-07 | 2 bars at about $1,263 |
| `GCZ6` ticks, 2016-11-01 14:00 to 14:05 | 3,306 trades, bid and ask volume 0 |
| `ESZ6` ticks, 2016-11-01 14:30 to 14:32 | 4,033 trades, bid and ask volume 0 |
| `GCZ6` ticks, 2026-09-24 14:00 to 14:05 (control) | 1,055 trades, bid 575, ask 548 |
| `GCZ9` minute, 2019-11-01 | 1,259 bars, $1,505.90 to $1,517.30, bid 173,572, ask 172,172 |
| `GCZ0` minute, 2020-11-02 | 1,380 bars, $1,873.80 to $1,897.10, bid 75,450, ask 75,605 |
| `GCZ1` minute, 2021-11-01 | 1,380 bars, $1,781.40 to $1,797.20, bid 61,943, ask 65,810 |
| `GCZ2` minute, 2022-11-01 | `rp_code 7` "reference data not available" |

Readings:

- **measured**: the plant keeps expired contracts. It serves one only while its single-digit
  symbol is listed again, ten years later, so `GCZ6` today returns December 2016 gold as front
  month. The price levels match each year's gold and S&P.
- **mechanism**: `rp_code 7` for `GCQ6`, `ESU6` and the rest is the symbol lookup failing for a
  symbol that isn't listed now, not deleted data. This replaces "retention after expiry is under 9
  days" above.
- **measured**: the aggressor split (bid and ask volume) is absent in November 2016, in minute bars
  and in ticks, and present from at least November 2019.
- **observed**: what this reaches is patchy: for gold, the contracts ten years before each listed
  symbol (December 2016 to 2021 through `GCZ6` to `GCZ1`, and likewise the listed June and other
  months), each whole life, but front month only part of each year: about August to late November
  for a December contract, going by `GCZ6` in our own 2026 bars (corrected 16:40Z from "a month or
  two"). ES and NQ list about a year ahead, so their namesakes are 2016 and 2017 only; 2016 has no
  aggressor split, and 2017 isn't measured.
- **not measured and it matters**: the June and other listed gold months, and when in 2017 to 2019
  the aggressor split starts.

## Which results the weekly maintenance could have touched, 14:01Z

The operator asked whether the maintenance explains the missing history. The probes of 11:04Z to
11:07Z ran in its tail: the history plant took logins from 11:02:47Z, but the ticker plant still
refused at 11:03:29Z, and the probe's own WEEKLY and last-5-minutes tick requests were refused at
login.

| Result | Taken | Can the maintenance explain it? |
| --- | --- | --- |
| `rp_code 7` for `GCQ6`, `ESU6`, `NQU6` | 05:53:40Z and 05:54:04Z | No. Before the window opened at 06:00Z |
| `rp_code 7` for `ESM6`, `NQM6`, `GCJ6`, `GCG6` | 2026-08-05, a Wednesday | No |
| WEEKLY bars, last-5-minutes ticks | 11:04Z | Yes. Both were login refusals, `rp_code 13` |
| Bars for 2016, 2019 to 2021, and 2026 | 11:04Z to 11:07Z | No. A plant that is down returns nothing; it can't return each year's own prices |
| `GCZ2` `rp_code 7` | 11:06Z to 11:07Z | Possibly. The login succeeded and the symbol lookup failed, which isn't the maintenance's refusal, but reference data could still have been loading |
| Bid and ask volume 0 in 2016 | 11:05Z to 11:07Z | Unlikely. The same runs returned the split for 2019 to 2021 and for the 2026 control |

- **mechanism**: the two exposed results are the `GCZ2` miss and the 2016 split. Neither is relied
  on until the recheck in NEXT repeats them outside the window.

## Namesake depth, 16:46Z: 458 gold sessions with the split

On the operator's go ("run the probe"). The bridge was stopped and Globex was shut.
`<scratchpad>\namesake_depth.py`, read-only, 16:46:24Z to 16:48:22Z: for each gold contract month G,
J, M, Q and Z of 2016 to 2022, one request for hourly bars (minute type, period 60) across the
month's front window, from the 25th of its first month to the 25th of its last (G Nov to Jan, J Jan
to Mar, M Mar to May, Q May to Jul, Z Jul to Nov). A session is an ET date
shifted 6 hours with at least 10 hourly bars; it carries the split when bid plus ask volume is at
least 90% of volume. Control: `GCZ6` 2026-07-25 to 09-26 gave 45 sessions, 42 with the split.

| Year | Reachable (sessions) | With the split | Refused, `rp_code 7` |
| --- | --- | --- | --- |
| 2016 | Z 89 | 0 | G, J, M, Q |
| 2017 | G 41, J 43, M 42, Q 43, Z 89 | 0 | none |
| 2018 | G 41, J 42, M 43, Q 43, Z 88 | Z 43 | none |
| 2019 | M 44, Z 87 | M 42, Z 85 | G, J, Q |
| 2020 | M 42, Z 87 | M 40, Z 84 | G, J, Q |
| 2021 | M 42, Z 88 | M 40, Z 85 | G, J, Q |
| 2022 | M 42 | M 39 | G, J, Q, Z |

Readings:

- **measured**: 458 front-month gold sessions carry the split: `GCZ8` from about the middle of its
  window, then the June and December windows of 2019 to 2021, and June 2022. The median session
  volume runs 139,765 to 330,835 contracts, so these are front-month sessions.
- **measured**: the split starts in the second half of 2018. No 2016 or 2017 session carries it, and
  no 2018 session before the December window does.
- **measured, outside the maintenance window**: `GCZ2` is refused with `rp_code 7`, and 2016 carries
  no split. That settles the two maintenance-tail results above.
- **mechanism**: what is reachable follows the listing: every 2027 and 2028 month is listed now, and
  from 2029 only June and December are, so 2019 to 2022 reach June and December alone.
- **observed**: the sessions come in two patches a year: late March to late May, and late July
  to late November, at gold prices far below today's: $1,505 to $1,897 on the 2019 to 2021 days
  measured at 11:05Z, against about $4,300 now.
