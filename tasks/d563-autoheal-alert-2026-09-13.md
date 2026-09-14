# D563 alerting half: the host watchdog says when production is down

The host-side autoheal detects a down stack correctly and tells nobody (D563,
`docs/work-inventory.md:591`). This plan adds the alerting half: a Telegram page when Docker has not
answered for longer than a threshold, once per outage, and one notice when it answers again. The
recovery half, whether anything may start Docker Desktop, is the operator's and is not in this plan.

## STATUS

**STATUS:** PINNED by the operator, 2026-09-14 about 15:35Z: "lets put a pin in d563 we can come back
to it another time" (`tasks/operator-rulings.md`, "2026-09-14, D563's alerting plan is pinned until
the operator brings it back"). No trigger: NEXT below runs only when the operator raises D563 again.
Before that it was PARKED under the usage close-out. The plan review has no verdict after three
legs. Nothing under `scripts/` has changed.
**LAST UPDATED:** 2026-09-14 15:41:21Z, pasted from `Get-Date`: pinned. Earlier, 10:13:54Z: the third leg died and the plan is
parked. Why parked rather than finished: checkpoint 3 leans REJECT on two blockers, so the cycle
left (review, fixes, re-review, implementation, suite, landing) is about four to five hours, which
does not fit before the close-out's 13:00Z stop. Earlier, 06:45:31Z: the third dispatch logged.
The 00:06Z leg reached a recorded checkpoint 3 (verification measurements, draft findings F1 to
F14, leaning REJECT on F1 and F2) and died before its final report. The 19:30Z leg before it had
died on a session usage limit (429) with a 19-line skeleton.
**DONE:**
- Operator go-ahead to draft this plan and measure its premises now, with the edit after the
  redeploy: `tasks/operator-rulings.md:6238`, "2026-09-13, three pieces of work start while the
  deploy waits", `6054162c`.
- Premises measured (§Premises), 2026-09-13 between 14:04Z and 14:22Z.
- Plan committed `65673b1a`. Review priority 2 landed (`b537121a`) and the redeploy went out
  (`4063a247`, FREEZE OFF sent), so the plan review's wait is over.
- Drift check at 19:28Z: `git log cef5bf6e..HEAD` over `scripts/docker_autoheal.ps1`, its tests,
  `scripts/market_window.ps1`, `config/profiles`, `docker-compose.yml`, `watchdog.py` and `bot.py`
  returns nothing, so every line anchor in §Premises and §2 still holds.
- Drift check at 2026-09-14 00:06Z: `git log 920f5267..HEAD` over the same paths plus
  `run_hidden.vbs` and this file returns nothing.
- Third dispatch logged in `3aeabc67`, whose commit message is WRONG: it reads `docs(inventory):
  record the reboot that left production down`, a stale message file reused by mistake. The commit
  changes only this file's STATUS. It is pushed, so it stays rather than being force-rewritten.
- Drift check just before the third dispatch (typed as 06:48Z, which ran fast): `git log 28b7f72d..HEAD` over the same paths plus
  `scripts/docker_autoheal.Tests.ps1`, `scripts/autoheal_alert.ps1`,
  `scripts/autoheal_alert.Tests.ps1` and `scripts/pg_backup.ps1` returns nothing.
**NEXT:** when a session has usage for the whole cycle, dispatch a FRESH `opus-reviewer` leg at max
with the scope below. Its leads are checkpoint 3, now tracked in
`docs/d563-autoheal-alert-plan-review.md` (`63084198`), to re-verify rather than adopt; checkpoint
3's line numbers are against `28b7f72d`. Re-run the drift check below first. Don't resume any of
the three agent ids.
- **Third leg, DEAD:** agent `a2009bb010cfbeb50`, dispatched 06:40:15Z, wrote a skeleton at
  06:40:53Z and died on the session limit that reset at 10:00Z (HTTP 429, request
  `req_011Cf2tajdnXq6KhEGVVDyCg`). Its record is the report's header. What follows is how it was
  dispatched, kept as the template for the fresh leg.
- Dispatched as: one `opus-reviewer` leg at max (Opus 5 only; the Codex leg is retired), in the
  background from the session that wrote this plan.
- Report: `docs/d563-autoheal-alert-plan-review.md`, tracked since `63084198`. A fresh leg writes
  its own report there under the header that records all three legs, keeping checkpoint 3 below
  it until its own findings supersede it. `.gitignore:225` (`!docs/*-review.md`) already
  un-ignores it; the dispatching session commits it when the leg returns.
- Reads: this file at the HEAD of its dispatch. The third leg read `cc8d81ac`, and every cited
  source was unchanged since `920f5267`, where the first leg read it. Tell the fresh leg to re-run
  whatever a blocker or major from the checkpoint rests on, F1's Pester probe at minimum.
- Scope: the whole plan (CONTRACT, Premises, §1 to §5) as a plan gate before implementation:
  premises re-measured, decisions attacked, test and mutant sufficiency, implementer ambiguity.
  Read-only; no send to Telegram, no `.env.prod` read, no edit to `scripts/`.
- Liveness: `Test-Path docs\d563-autoheal-alert-plan-review.md`.
- After it returns: blockers fixed in this file, then CONTRACT `**FROZEN:**`, then §3 step 1.
**DECIDED:** §2. Each one is a coding decision taken on my recommendation under D563's split, where
alerting is mine and recovery is the operator's.
**OPEN:**
- **A host that reboots and isn't signed in gets no page, and nothing in this plan can fix that.**
  The task's principal is `LogonType Interactive` and `AutoAdminLogon` is `0`, so the task doesn't
  run until someone signs in. That is what happened on 2026-09-08: restarts at 22:59Z and 23:03Z,
  then no autoheal run until 04:59Z, during an open Globex session (`tasks/stack-down-2026-09-09.md`
  already records this). With this plan, that outage would have paged at 04:59Z, six hours late.
  Covering it needs either the task to run without a sign-in, or an external dead-man switch that
  pages when the host stops checking in. Both are the operator's: the first changes a scheduled
  task's principal, the second adds an outside service.
- **One live test page needs the operator's yes.** A send to topic 24088 is a message on the
  operator's behalf. Without it, verification stops at `getMe`, which proves the token and the TLS
  path and posts nothing (CONTRACT check 7).
- **The page wording is text the operator reads.** §2.9 proposes it; the operator may amend it
  without re-opening anything else.
- **Finding outside the contract:** the in-container dead-man alert goes to the `monitoring` topic,
  not `monitoring_critical` (`src/booksmart/monitoring/watchdog.py:144-145`), although it only fires
  when the stack is already down. Grep of `tasks/` and `docs/` for it returns nothing. It becomes a
  `docs/work-inventory.md` row when this plan's `Dnnn` row is written, with the trigger "the next
  change to `watchdog.py`".

## CONTRACT

Not frozen. It freezes with a `**FROZEN:**` date when the plan review passes.

**Deliverables**

1. `scripts/autoheal_alert.ps1`, new. Functions only, no side effects on dot-sourcing, the same shape
   as `scripts/market_window.ps1`: `Get-AlertAction`, `Read-EnvFileValue`, `Get-CriticalThreadId`,
   `Send-TelegramText`, `Invoke-AlertStep`.
2. `scripts/docker_autoheal.ps1` wired to it: three new parameters, one new state field, one
   `Invoke-AlertStep` call in the down path and one in the healthy branch.
3. `scripts/autoheal_alert.Tests.ps1`, new, Pester 3.4: boundary tests of the decision, the dry-run
   and persistence rules through `Invoke-AlertStep`, the send's request shape against a mocked
   `Invoke-RestMethod`, the token-leak test, and AST wiring guards over `docker_autoheal.ps1`.
4. A `Dnnn` row in `docs/work-inventory.md` citing D563, with the ruled-out alternatives in §2.12.
5. The change landed live on `main` under the D248 procedure, and the next scheduled tick verified.

**Checks that decide done**

1. `powershell -NoProfile -Command "Invoke-Pester scripts\autoheal_alert.Tests.ps1 -EnableExit"` exits 0.
2. `powershell -NoProfile -Command "Invoke-Pester scripts\docker_autoheal.Tests.ps1 -EnableExit"` exits 0.
3. Every mutant in §5 applied, killed by a named test in the new file, and reverted.
4. `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`
   pass, output shown. No Python changes, so this is the repo's standing gate and nothing more.
5. After landing: `Get-ScheduledTask BookSmartDockerAutoHeal` reads `Ready`, the first tick after the
   re-enable writes a `run-start` record and `LastTaskResult` is `0`.
6. After that tick, the real state file carries `alertedForHealthyUtc` as `null`, and the log holds no
   `alert` record for a healthy tick.
7. `getMe` through `Read-EnvFileValue` and the real `.env.prod` returns `ok: true`, printing only that
   boolean.

**Anti-goals**

- No change to what any existing branch decides or to any exit code. The Desktop-down skip stays a
  skip; nothing starts Docker Desktop.
- No change to the scheduled task: principal, trigger, and launcher stay as they are.
- The token never reaches the log, the state file, host output, an error record, or a process command
  line. So no `curl.exe` send, whose arguments any process listing shows.
- No change to any Python file, including `watchdog.py`.
- The implementer never opens `.env.prod`. Tests use a temporary fake file.

## Premises

Measured on 2026-09-13. `scripts/docker_autoheal.ps1` last changed in `4fe0dabd` and is unchanged at
HEAD `cef5bf6e`.

| # | Claim | Label | Evidence |
|---|---|---|---|
| 1 | The script has no alert channel of any kind | measured | `Select-String -Path scripts\docker_autoheal.ps1 -Pattern 'telegram\|Invoke-RestMethod\|Invoke-WebRequest\|webhook\|notify\|Send-'` returns 0 hits |
| 2 | Every run whose probe fails computes `$downSeconds` before any branch can exit | measured | `docker_autoheal.ps1:307-308`; the exits after it are `:312`, `:327`, `:333`, `:347`, `:386`, `:425`, `:435` (`Select-String -Pattern '^\s*exit '`); the only earlier exits are `:182` (no docker CLI) and `:304` (healthy) |
| 3 | `lastHealthyUtc` doesn't advance while the engine is down | measured | `Save-State` is called at `:250`, `:303`, `:385`, `:417`; only `:303` (healthy branch) and `:417` (successful recovery) pass `-Healthy ([datetime]::UtcNow)` |
| 4 | So one `lastHealthyUtc` value names one outage, including an outage broken up by runs that exit some other way | mechanism | follows from row 3; the 2026-08-15 incident in row 6 is four down stretches that all carry `2026-08-15T09:09:54.6748791Z` |
| 5 | The stored `lastHealthyUtc` string survives the script's parse and re-serialization unchanged, so string equality is a sound outage comparison | measured | `:222` parses with `[datetime]::Parse(...).ToUniversalTime()` and `:239` writes `.ToString("o")`; `$x=[datetime]::UtcNow.ToString('o'); [datetime]::Parse($x).ToUniversalTime().ToString('o') -eq $x` returns `True` |
| 6 | The log holds 8 distinct Desktop-down outages since 2026-08-15. None lasted between 25 and 49 minutes: two lasted 15 and 25 minutes; six lasted 49 or more | measured | appendix command A at 14:21Z over `C:\booksmart-logs\docker-autoheal.jsonl` (8,927 lines, 8,094 runs): 11 down stretches, the first four one incident (row 4) ending at 1625; the others 49, 25, 95, 1140, 380, 15, 745 |
| 7 | The task doesn't run while nobody is signed in | measured | `(Get-ScheduledTask BookSmartDockerAutoHeal).Principal.LogonType` is `Interactive`; `AutoAdminLogon` is `0` under `HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon` |
| 8 | On 2026-09-08 the host restarted and the task then didn't run for six hours | measured | no `run-start` between 22:54Z and 04:59Z in the log; System log 1074 at 22:59Z and 23:03Z, 6006 and 6005 at 23:01Z and 23:03Z (`Get-WinEvent -FilterHashtable @{LogName='System'; Id=1074,6005,6006,6008}`) |
| 9 | Windows PowerShell 5.1 on this host completes TLS with `api.telegram.org` | measured | `Invoke-WebRequest https://api.telegram.org/bot0/getMe -UseBasicParsing` returns HTTP 404 from Telegram (a dummy token, so no message and no secret); `SecurityProtocol` is `SystemDefault`; PowerShell 5.1.26100.9444 |
| 10 | `.env.prod` has exactly one `GC_TELEGRAM_BOT_TOKEN` line, unquoted and without `$`, and a `TELEGRAM_GROUP_ID` line | measured | redacted `Select-String`: `139: GC_TELEGRAM_BOT_TOKEN=<redacted>`, `147: TELEGRAM_GROUP_ID=<redacted>`; pattern counts for a quote after `=` 0, for `$` on that line 0, for the key 1 |
| 11 | The in-container watchdog pages with the GC bot token | measured | `docker-compose.yml:261` sets `TELEGRAM_BOT_TOKEN` from `GC_TELEGRAM_BOT_TOKEN` for `watchdog` |
| 12 | The critical monitoring topic is 24088 in every profile, and the monitoring topic is 1 | measured | `config/profiles/{gc,es-draft,nq-draft}.yaml:18` read `monitoring_critical: 24088`; `:17` reads `monitoring: 1` |
| 13 | The bot falls back to the monitoring topic when the critical one is unset, rather than suppressing | mechanism | `src/booksmart/telegram/bot.py:685-688` |
| 14 | Thread 1 is sent with no `message_thread_id` | mechanism | `src/booksmart/monitoring/watchdog.py:144-145` |
| 15 | The script is live from the tree every five minutes, so landing it is a deploy | measured | task action is `wscript.exe //B //Nologo ...\run_hidden.vbs ...\docker_autoheal.ps1`, trigger repetition `PT5M`; state `Ready`, `LastTaskResult 0` |
| 16 | A commit under `scripts/` changes what an image build ships | measured | `Dockerfile:27` is `COPY scripts/ scripts/` |
| 17 | Pester 3.4.0 is on this host and its `Invoke-Pester` takes `-EnableExit` | measured | `Get-Module -ListAvailable Pester`; `(Get-Command Invoke-Pester).Parameters.ContainsKey('EnableExit')` returns `True` |
| 18 | The host's last boot time is readable from a limited user session | measured | `(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime()` returns `2026-09-12T06:54:02.5553430Z`, which matches the boot in row 6's 745-minute outage |
| 19 | No test can drive the down branches deterministically, so wiring is pinned by source order | mechanism | `scripts/market_window.ps1:6-11` states it, and the existing guard `docker_autoheal.Tests.ps1:293-327` does it for the market gate |

## 1. What the change does

On a run whose probe fails, once `lastHealthyUtc` is at least the threshold old, the script sends one
page and records which outage it paged for. Later runs in the same outage send nothing. On the first
healthy run after an outage it paged for, it sends one recovery notice and clears the record.
Nothing about what the script decides to do with the engine changes.

## 2. Decisions

1. **Where the calls sit.** The down call goes immediately after `docker_autoheal.ps1:308`, before
   the Desktop-down `if` at `:310`. Every failing run passes there (premise 2), so one call covers
   the Desktop-down skip, the market-closed skip, the cooldown skip, and the wedge path. The healthy
   call goes in the healthy branch, before `Save-State` at `:303`.
2. **Outage identity is the stored `lastHealthyUtc` string.** The state read at `:218-224` keeps it
   raw in `$lastHealthyRaw`, the way `:213-217` already keeps `lastRunStartedUtc` raw, and reads the
   new field `alertedForHealthyUtc` into `$alertedForHealthy` (a string or `$null`). Premise 5 makes
   the string stable across runs; premise 4 makes it name one outage. `Save-State` writes
   `alertedForHealthyUtc = $alertedForHealthy`, read from script scope as it already reads
   `$RunStartedUtc`, so none of its four call sites changes and none can drop the field.
3. **`Get-AlertAction` is pure** and returns `down`, `recovered` or `none` from: `-Healthy` (bool),
   `-DownSeconds` (nullable int), `-ThresholdSeconds` (int), `-LastHealthyUtc` (string or null) and
   `-AlertedForHealthyUtc` (string or null). Rules, in order:
   - Healthy and `AlertedForHealthyUtc` not null: `recovered`.
   - Healthy otherwise: `none`.
   - Not healthy and `DownSeconds` null: `none`. There is no last healthy probe to date the outage
     from: the first run ever, or a state file that failed to parse, which the script already logs
     as `state-unreadable`.
   - Not healthy, `DownSeconds -ge ThresholdSeconds`, and `AlertedForHealthyUtc -ne LastHealthyUtc`:
     `down`.
   - Otherwise: `none`.
4. **`Invoke-AlertStep` does the rest and has no side effect except the send.** It takes the
   `Get-AlertAction` inputs plus `-DryRun`, `-EnvPath`, `-ProfilePath`, `-DesktopRunning` (bool) and
   `-BootUtc` (nullable datetime), and returns a hashtable `@{ alertedForHealthyUtc = <string or
   null>; record = <hashtable or null> }`. The script assigns the first to `$alertedForHealthy` and,
   when `record` is not null, calls `Write-Event 'alert' $record`. Returning the record rather than
   logging it keeps `Write-Event` out of the module, so the tests need no stub for it.
5. **Persistence.** `alertedForHealthyUtc` changes only after Telegram accepts the send: to
   `LastHealthyUtc` on `down`, to `$null` on `recovered`. A failed send returns it unchanged, so the
   next tick tries again. A send that succeeds where the state write then fails pages twice, which is
   the safe direction.
   - In the down path the run-start `Save-State` at `:250` has already run, so after the call the
     script calls `Save-State -Healthy $lastHealthy -Recovery $lastRecovery -Count $recoveryCount`
     once more, the same arguments as `:250`.
   - In the healthy branch, `:303` persists it.
   - A recovery notice that failed and is retried runs after `:303` has moved `lastHealthyUtc`, so
     the notice dates the outage from `AlertedForHealthyUtc`, never from `$lastHealthy`.
   - If a new outage starts before a failed recovery notice gets through, the new outage's page
     replaces it. That notice is lost, and the page that replaces it says more.
6. **`-DryRun` neither sends nor persists.** `Invoke-AlertStep` returns the record with `sent =
   $false`, `dryRun = $true`, and `alertedForHealthyUtc` unchanged. A dry run against the real state
   file would otherwise mark an outage as paged without paging anyone.
7. **Threshold: 30 minutes, as `-AlertThresholdMinutes 30`.** The eight measured outages split into
   two that lasted 15 and 25 minutes and six that lasted 49 or more (premise 6). At 30, all six page
   and neither short one does. Eight is a small set, so this is a calibration and the parameter is
   how it moves. A page arrives at most one five-minute tick after the threshold.
8. **Channel.** Telegram `sendMessage` from the host with `Invoke-RestMethod -Method Post
   -TimeoutSec 15`, using `GC_TELEGRAM_BOT_TOKEN` (the watchdog's bot, premise 11) and
   `TELEGRAM_GROUP_ID`, both read from `.env.prod` by `Read-EnvFileValue`. The thread is
   `monitoring_critical` read from `config/profiles/gc.yaml` by `Get-CriticalThreadId`, falling back
   to `monitoring` when it is absent (premise 13), and `message_thread_id` is left out when the
   thread is 1 (premise 14). Plain text, no `parse_mode`, so nothing needs escaping. New parameters:
   `-EnvPath` (default `Join-Path $PSScriptRoot '..\.env.prod'`) and `-ProfilePath` (default
   `Join-Path $PSScriptRoot '..\config\profiles\gc.yaml'`).
   - `Read-EnvFileValue -Path -Key` returns the text after the first `=` on the first line that
     starts with `Key=`, trimmed, or `$null`. Comment lines and other keys are ignored. It does no
     unquoting and no `$$` collapse, because the one value it reads today has neither (premise 10);
     a later quoted value fails the send with a logged status, which is loud.
   - `Get-CriticalThreadId -Path` reads `^\s*monitoring_critical:\s*(\d+)`, then
     `^\s*monitoring:\s*(\d+)`, then returns 1.
   - A missing token or group id returns a record with `sent = $false` and `reason = 'token or group
     id missing'`, and never throws.
   - The script passes `-DesktopRunning (Test-DesktopRunning)` and `-BootUtc` from
     `(Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime()` (premise 18) inside a
     `try` that passes `$null` on failure. Nothing on the down path may throw before the existing
     branches run.
9. **Page wording, proposed, the operator's to amend.** Times in host local time, which is the
   operator's zone, with UTC beside them.
   - Down: `BookSmart host watchdog: Docker has not answered since 08:39 (06:39Z), 35 min. Docker
     Desktop running: no. Host restarted since then: yes, at 08:54 (06:54Z). Nothing on the host
     restarts Docker Desktop.` The last sentence appears only when Desktop isn't running. The restart
     clause compares `BootUtc` with `LastHealthyUtc`, the discriminator
     `tasks/stack-down-2026-09-09.md` names, and reads `unknown` when `BootUtc` is null.
   - Recovered: `BookSmart host watchdog: Docker is answering again. Down since 08:39 (06:39Z),
     745 min.`
10. **The record.** `kind` (`down` or `recovered`), `sent` (bool), `dryRun` (bool), `downSeconds`,
    `threadId`, and on a failed send `errorType` (the exception's type name) and `status` (the HTTP
    status code, or 0). Never the exception message, the URI, the token, or the request body. None of
    the fields `Write-Event` reserves (`docker_autoheal.Tests.ps1:155`).
11. **Why a new module.** Alerting is a separate concern from probing and recovering, and the file
    split is what makes its decisions testable at all (premise 19), as it did for the market window.
12. **Ruled out.**
    - Starting Docker Desktop when it is found stopped. That is the recovery half and the operator's;
      it would override a deliberate stop.
    - Sending with `curl.exe`. The token would sit on a process command line.
    - Paging from the in-container watchdog. It is down whenever Docker is, which is the case this
      exists for.
    - A new outage counter in the state file. `lastHealthyUtc` already identifies the outage.
    - Paging on every failing tick. The 745-minute outage on 2026-09-12 would have sent 143 pages.
    - Keeping the dry-run check in the script. The down path can't be driven by a test (premise 19),
      so a guard there could only be pinned by source order; inside `Invoke-AlertStep` a behaviour
      test pins it.

## 3. Order of work

Trigger: `DEPLOY FREEZE OFF` for tonight's redeploy, or the redeploy held to Monday, and cc's host
hold released. The plan review has passed and the CONTRACT carries its `**FROZEN:**` date.

1. Worktree `booksmart-d563-alert` from `main`. Everything up to step 5 happens there, never in the
   main tree, because the main tree's copy is live (premise 15).
2. Red: this session writes `scripts/autoheal_alert.Tests.ps1` and a stub `scripts/autoheal_alert.ps1`
   that defines each function to `throw 'not implemented'`. Run check 1, show it failing on the stubs
   and on the wiring guards, time it (it must finish under 30 s for step 3), and commit the tests and
   stub alone.
3. Green: Cline GLM per `AGENTS.md`, `cline -c <worktree> --thinking xhigh --auto-approve true
   "<brief>"`. The brief carries §2 in full, the exact insertion points (`:1-8` parameters,
   `:218-224` state read, `:237-242` `Save-State` body, `:303`, `:308`), the anti-goals, and one
   command, `Invoke-Pester scripts\autoheal_alert.Tests.ps1`. It carries no `.env.prod` path and no
   real token, and it tells the implementer not to open `.env.prod`.
4. This session runs checks 1 to 4 in the worktree and the §5 mutants. Review: one
   `opus-phase-reviewer` leg over the red-to-green range, report to
   `docs/d563-autoheal-alert-phase-review.md`. Fixes batched into one Cline brief.
5. Land, live, in one PowerShell call: `Disable-ScheduledTask -TaskName BookSmartDockerAutoHeal`,
   then in `try` cherry-pick the commits onto `main` path-scoped to the three files and run
   `docker_autoheal.ps1 -DryRun -LogPath <temp> -StatePath <temp>` once, and in `finally`
   `Enable-ScheduledTask`. Push.
6. Checks 5, 6, and 7. Then the live test page, only with the operator's yes.
7. The `Dnnn` row, this file's STATUS to CLOSED, and the work-inventory row for the watchdog topic.

## 4. Tests

In `scripts/autoheal_alert.Tests.ps1`. Each asserts through a return value or the mocked call's
parameters, never through a private variable and never on the page's full text.

- `Get-AlertAction`: threshold minus one second is `none` and exactly the threshold is `down`;
  `DownSeconds` null is `none`; an outage already paged is `none`; a new outage after a paged one
  (a different `LastHealthyUtc`) is `down`; healthy with a paged outage is `recovered`; healthy
  without one is `none`.
- `Invoke-AlertStep` with `Invoke-RestMethod` mocked and a temporary env file and profile:
  - `down`, send accepted: returns `alertedForHealthyUtc` equal to `LastHealthyUtc`.
  - `down`, mock throws: returns it unchanged, and the record has `sent = $false` and an `errorType`.
  - `recovered`, send accepted: returns `$null`.
  - `-DryRun`: the mock is called 0 times, and `alertedForHealthyUtc` comes back unchanged.
  - Token or group id missing from the env file: 0 calls, `sent = $false`, no throw.
  - Token leak: with the mock throwing an exception whose message contains the fake token, the
    returned record converted with `ConvertTo-Json -Depth 5` does not contain the fake token.
- `Read-EnvFileValue` over a temporary file: the key's value; `$null` for an absent key; a commented
  `#GC_TELEGRAM_BOT_TOKEN=` line is ignored; `XGC_TELEGRAM_BOT_TOKEN=` doesn't match; a value holding
  `=` keeps everything after the first one.
- `Get-CriticalThreadId` over a temporary YAML: 24088 when present, the `monitoring` value when
  absent, 1 when both are absent.
- `Send-TelegramText` with `Invoke-RestMethod` mocked: the URI ends `/sendMessage` and carries the
  fake token; the body carries `chat_id` and `text`; `message_thread_id` is present for 24088 and
  absent for 1.
- Wiring over `docker_autoheal.ps1`, by AST as in `docker_autoheal.Tests.ps1:293-327`, each anchor
  asserted non-empty first:
  - an `Invoke-AlertStep` call starts after the `$downSeconds` assignment that reads `$lastHealthy`
    and before the `if` statement whose condition calls `Test-DesktopRunning`;
  - an `Invoke-AlertStep` call starts before the healthy branch's `Save-State` call with
    `[datetime]::UtcNow`;
  - the hashtable in `Save-State`'s body has a key `alertedForHealthyUtc`.

## 5. Mutants

Each applied at the seam a reader of the page sees, killed by a named test, reverted.

1. `-ge` to `-gt` on the threshold.
2. The paged-outage comparison inverted.
3. `recovered` returning `alertedForHealthyUtc` unchanged instead of `$null`.
4. The `-DryRun` guard in `Invoke-AlertStep` removed.
5. A failed send returning `LastHealthyUtc` as if it had succeeded.
6. `message_thread_id` sent for thread 1.
7. The exception message written into the record.
8. The down-path `Invoke-AlertStep` call moved below the Desktop-down `exit 0`.

## Appendix: commands behind the premises

**A, outage durations.** Run in Windows PowerShell 5.1. It groups consecutive Desktop-down skips,
ends a group at the next run that exits any other way, and measures from the group's
`lastHealthyUtc` to that run.

```powershell
$lines = Get-Content -LiteralPath 'C:\booksmart-logs\docker-autoheal.jsonl'
$ev = $lines | ForEach-Object { try { $_ | ConvertFrom-Json } catch { $null } } | Where-Object { $_ }
$runs = @(); $cur = $null
foreach ($e in $ev) {
  if ($e.event -eq 'run-start') {
    if ($cur) { $runs += [pscustomobject]$cur }
    $cur = [ordered]@{ start = [datetime]::Parse($e.runStartedUtc).ToUniversalTime(); lh = $e.lastHealthyUtc; out = 'none' }
  } elseif ($cur -and $cur.out -eq 'none') { $cur.out = [string]$e.event + ':' + [string]$e.reason }
}
if ($cur) { $runs += [pscustomobject]$cur }
$eps = @(); $ep = $null
foreach ($r in $runs) {
  $down = $r.out -like 'skipped:Docker Desktop is not running*'
  if ($down -and -not $ep) { $ep = [ordered]@{ lh = $r.lh; last = $r.start; end = $null } }
  elseif ($down) { $ep.last = $r.start }
  elseif ($ep) { $ep.end = $r.start; $eps += [pscustomobject]$ep; $ep = $null }
}
if ($ep) { $eps += [pscustomobject]$ep }
foreach ($x in $eps) {
  $end = $x.last; if ($x.end) { $end = $x.end }
  if ($x.lh) { '{0} {1}' -f $x.lh, [int]($end - [datetime]::Parse($x.lh).ToUniversalTime()).TotalMinutes }
}
```

Output at 14:21Z, one line per down stretch: `2026-08-15T09:09:54.6748791Z` 20, 60, 115 and 1625;
`2026-08-17T19:50:32Z` 49; `2026-08-31T06:54:45Z` 25; `2026-09-05T13:44:44Z` 95;
`2026-09-06T10:24:44Z` 1140; `2026-09-08T22:54:45Z` 380; `2026-09-09T15:39:44Z` 15;
`2026-09-12T06:39:44Z` 745.
