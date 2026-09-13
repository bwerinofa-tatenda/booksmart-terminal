# Dossier extraction report, 2026-09-13 review

DOSSIER leg for `tasks/signal-review-2026-09-13.md` §6 (dispatched 19:40Z, row 1). Mechanical
extraction only: no scoring, no judgement about whether a signal was good. Reads the task file
at commit `2033067e`; code facts below cite `a9698f44`, the commit the week's image was built
from, per that table's own note.

## 1. The run

Command, from the repo root in PowerShell:

```powershell
$env:PYTHONPATH='src'; $env:PYTHONIOENCODING='utf-8'
python scripts\signal_review_dossiers.py --since 2026-09-07T06:28:59Z --out docs\signal-review\2026-09-13\dossiers
```

| measure | value |
| --- | --- |
| Exit code | 0 |
| Files written | 49 (`docs/signal-review/2026-09-13/dossiers/*.json`, ids 490 to 538) |
| Expected | 49 (34 constructed, 15 EP) - met |
| Wall time | 2.85 s |

The script's own stderr summary on this run:

```
wrote 49 dossiers to docs\signal-review\2026-09-13\dossiers
{'null_attempt': 15, 'null_directive': 0, 'null_fusion_panel': 0, 'null_findings': 0,
 'empty_episodes': 9, 'empty_ledger_gates': 30, 'empty_events': 15}
```

The docstring still reads 2026-09-05, per the task brief; ignored. `docs/signal-review/2026-09-13/dossier-index.md`
was built separately by a throwaway script in the scratchpad directory (not committed, not under the repo),
reading each JSON with `encoding="utf-8"` and never loading a whole dossier into a chat turn: key layout was
learned from one `Read` at `limit: 120` on `dossiers/490.json`, plus targeted `Grep` on `emission_decision`,
`join_notes`, `specialist_key`, `flow_vote`, `dominant_side` and `fusion_panel: route=` across the set.

## 2. Join routes and empty-join counts, all 49 dossiers

Tallied from each dossier's own `join_notes` array (`signal_review_dossiers.py`'s stated shape, matching the
09-05 report's §1: `payload.specialist_panel_id`, `directive.panel_id`, `payload.specialist_cycle_id`,
latest-before fallback).

### Fusion-panel route

```
payload.specialist_panel_id  34   (all 34 constructed signals)
directive.panel_id           15   (all 15 EP emissions)
payload.specialist_cycle_id   0
latest panel before at        0
```

Every constructed payload carries `specialist_panel_id`; every EP payload falls through to the
directive's `panel_id`, the same split the 09-05 report found. Neither the cycle-id route nor the
latest-before fallback fired on this window.

### Empty joins

| join | dossiers with none | ids |
| --- | --- | --- |
| Empty directive | 0 | (none) |
| Empty (unresolved) fusion panel | 0 | (none) |
| No attempt row | 15 | 497, 498, 499, 510, 511, 512, 524, 530, 531, 533, 534, 535, 536, 537, 538 |
| No lifecycle events | 15 | 497, 498, 499, 510, 511, 512, 524, 530, 531, 533, 534, 535, 536, 537, 538 |

Both empty sets are exactly the 15 EP emissions and no others: every EP `join_notes` line reads
`"attempt: none (EP emissions carry no attempt row)"` and `"events: 0 row(s) via (signal_code, instrument)"`,
and no constructed dossier has either empty. `signal_attempts` and `signal_events` are both scoped to
constructed signal codes; EP codes (`EP...`) never appear in either table. Confirmed by direct grep over
the 49 JSON files, not by trusting the script's own counts alone (its printed `null_attempt: 15` and
`empty_events: 15` agree with the file-level check).

`null_findings: 0` (every dossier resolved its 6 specialist findings once its panel resolved), and
`empty_episodes: 9` / `empty_ledger_gates: 30` are windowed-association counts (`pattern_episodes` in
`[-60m, +5m]`, `ledger_gate_decisions` in `[-10m, +1m]`), not join failures, so they are not part of the
"no lifecycle events" count above; they are reported here only because the script surfaced them.

## 3. Mount edits inside the window

The task's OPEN item: `config/` and `skills/` are live bind mounts, read once per process and cached, so
a change there takes effect independently of the image. The week's image was built from `a9698f44` at
`2026-09-07T06:28:59Z`.

### 3a. Committed changes to `config/` or `skills/` in the window

```
cmd /c "git log --format=%h|%cI|%s --since=2026-09-07T06:28:59Z --until=2026-09-11T20:50:00Z -- config skills 2>&1"
```

This form is rejected by `cmd.exe` on this host: the unescaped `|` in the format string is parsed as a
shell pipe, not passed to git (`'%cI' is not recognized as an internal or external command`). Re-run as
a plain PowerShell call, which needs no `cmd` wrapper here since a successful `git log` writes nothing to
stderr:

```powershell
git log --format="%h|%cI|%s" --since=2026-09-07T06:28:59Z --until=2026-09-11T20:50:00Z -- config skills
```

**Result: no commits.** Zero output. Sanity-checked three ways: (1) the same command with a wider net,
`--since=2026-09-07T00:00:00Z --until=2026-09-12T00:00:00Z`, also returns nothing; (2) `git log -3` on
the whole repo returns the expected recent commits (`2033067e`, `920f5267`, `1d305ca6`), so the tool
itself is not the intermittent no-op; (3) `git log -3 -- config skills` with no date bound finds the most
recent touch to either path at `563760be`, `2026-09-06T01:37:52+02:00` (`2026-09-05T23:37:52Z`), which is
**before** the window start (`2026-09-07T06:28:59Z`). So no commit touched `config/` or `skills/` between
the image build and the last measured attempt (`2026-09-11T20:50:00Z`), and there is no per-commit file
list to label (step 3a's second half is vacuous for this window).

`git status --porcelain -- config skills` at the time of this report is also empty: no uncommitted change
sits in either mount right now.

### 3b. Measured process starts in the window

**Host boots**, `Get-WinEvent` on `System`, ids 6005/6006/1074, `StartTime=2026-09-07` `EndTime=2026-09-12`
(host-local, UTC+2; converted below):

| local time | UTC | id | event |
| --- | --- | --- | --- |
| 2026-09-09 00:59:10 | 2026-09-08 22:59:10Z | 1074 | restart initiated, MoUsoCoreWorker.exe, "Service pack (Planned)" |
| 2026-09-09 01:01:14 | 2026-09-08 23:01:14Z | 6006 | Event log service stopped |
| 2026-09-09 01:01:54 | 2026-09-08 23:01:54Z | 6005 | Event log service started (boot 1) |
| 2026-09-09 01:03:26 | 2026-09-08 23:03:26Z | 1074 | restart initiated, TrustedInstaller.exe, "Operating System: Upgrade (Planned)" |
| 2026-09-09 01:03:26 | 2026-09-08 23:03:26Z | 6006 | Event log service stopped |
| 2026-09-09 01:03:48 | 2026-09-08 23:03:48Z | 6005 | Event log service started (boot 2) |
| 2026-09-09 17:48:06 | 2026-09-09 15:48:06Z | 6005 | Event log service started (boot 3, no matching 1074 in the queried range) |

Boots 1 and 2 are the Windows Update double-reboot that opens `tasks/stack-down-2026-09-09.md`: the host
went down starting `2026-09-08T22:54:45Z` (autoheal's last-healthy mark) and the scheduled autoheal task
did not tick again until `2026-09-09T04:59:46Z`, so the "Upgrade (Planned)" reboot held the machine down
for roughly six hours, well past the two Event Log restarts logged above. That file records the recovery
as measured, not inferred, from the event log and the autoheal state file; cited here, not re-derived.

**`docker-autoheal.jsonl`**, filtered to the window and to events other than the routine `run-start`
probe tick (1,235 `run-start` rows in-window, excluded):

| ts (UTC) | event | reason |
| --- | --- | --- |
| 2026-09-09T05:00:30.51Z | skipped | Docker Desktop is not running, treating as deliberately stopped, not a wedge |
| 2026-09-09T05:05:26.84Z | skipped | Docker Desktop is not running, treating as deliberately stopped, not a wedge |
| 2026-09-09T05:10:26.92Z | skipped | Docker Desktop is not running, treating as deliberately stopped, not a wedge |
| 2026-09-09T10:27:07.84Z | wedge-detected | (none) |
| 2026-09-09T10:28:47.74Z | wsl-shutdown | (none) |
| 2026-09-09T10:29:36.52Z | desktop-relaunched | (none) |
| 2026-09-09T10:31:01.11Z | caddy-restarted | (none) |
| 2026-09-09T10:31:09.29Z | recovered | (none) |
| 2026-09-09T15:50:25.63Z | skipped | Docker Desktop is not running, treating as deliberately stopped, not a wedge |

The three `skipped` rows at 05:00-05:10Z are the tail of the `stack-down-2026-09-09.md` outage; that
file records the operator manually starting Docker Desktop at `05:12:50Z` and the product containers
**starting** (not being recreated: `.Created` unchanged, `.State.StartedAt` = `2026-09-09T05:13:10Z`) -
a process start for every product service, so any live-mounted `config/`/`skills/` text is re-read at
that moment. This is cited from that file's own measurement, not re-derived here.

The `wedge-detected` through `recovered` sequence at 10:27-10:31Z is a second, separate incident: the
autoheal task's own WSL-shutdown-and-relaunch recovery path, ending in a caddy restart. `desktop-relaunched`
means Docker Desktop itself restarted, which restarts the WSL2 VM and every container in it - a second
process start for the whole stack in this window, four and a half hours after the first.

The lone `skipped` at 15:50:25Z lines up with host boot 3 (15:48:06Z, two minutes earlier) but has no
paired `1074` restart-initiated event in the queried range and no matching `recovered` row: routine
`run-start` probes resume at 15:54:44Z, four minutes later, with no visible gap in the probe cadence
otherwise. This is measured as a single missed probe tick, not confirmed as a full container restart;
labeled inferred below.

`tasks/stack-down-2026-09-09.md` is cited above for the first incident's recovery detail; it does not
cover the 10:27-10:31Z or 15:48-15:54Z incidents, which are new to this report.

### 3c. Mount commits against process starts

| mount commit | UTC time | signal-path files | first measured process start after it | measured/inferred |
| --- | --- | --- | --- | --- |
| (none) | - | - | - | - |

No commit touched `config/` or `skills/` inside the window (3a), so there is nothing to join to a
process start; the table above is empty by construction, not by omission. For completeness, the three
process-start episodes measured in the window regardless of any commit are: (1) `2026-09-09T05:13:10Z`,
all five product containers started, measured from `.State.StartedAt` per `stack-down-2026-09-09.md`;
(2) `~2026-09-09T10:29-10:31Z`, Docker Desktop and WSL2 relaunched (`desktop-relaunched`, `caddy-restarted`,
`recovered`), measured from `docker-autoheal.jsonl`; (3) `~2026-09-09T15:48-15:54Z`, a single missed
probe tick coincident with a host boot, inferred rather than measured as a full restart, since no
`recovered`/`desktop-relaunched` pair confirms it. A restart at any of these three moments would have
picked up any `config/`/`skills/` edit that had landed (committed or not) before that moment; since none
landed, none of the three carried a mount change.

**A commit with no restart after it inside the window is not evidence the edit was inert.** A restart
the autoheal log or the event log does not capture (for example, a single container restarted by a
health-check-triggered Docker restart policy rather than a full Desktop relaunch) is possible and would
not appear in either source above. This window has no such commit to worry about, but the caveat holds
generally.

### Limit

Uncommitted edits to `config/` or `skills/` cannot be measured by any of the above: git history, by
definition, only sees what was committed. `git status --porcelain -- config skills` at the time of this
report shows no pending change in either path, but that is a snapshot at report time, not a statement
about any moment inside the window itself, when another session could have made and then reverted or
since-committed an edit outside this leg's visibility.
