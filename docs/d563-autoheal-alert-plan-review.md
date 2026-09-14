# D563 autoheal alert: plan review (no finished leg; the best checkpoint is kept here)

```
STATUS: NOT FINISHED. Three legs ran and none wrote a verdict. Parked 2026-09-14 under the
        operator's usage close-out (tasks/usage-close-2026-09-14.md).
LEGS:   1. 2026-09-13 19:30Z: died on a session usage limit (HTTP 429) with a 19-line skeleton.
        2. 2026-09-14 00:06Z: reached checkpoint 3 (below), then died before its final report.
        3. 2026-09-14 06:40:15Z (agent a2009bb010cfbeb50): wrote a skeleton at 06:40:53Z, found Bash
           dead and PowerShell working, investigated nothing on disk, and died on the session limit
           that reset at 10:00Z (HTTP 429, request req_011Cf2tajdnXq6KhEGVVDyCg).
NEXT:   a fresh opus-reviewer leg reads the plan at its then-current commit, with checkpoint 3 as
        leads to re-verify, not as settled findings. Its line numbers are against 28b7f72d.
```

Checkpoint 3 below is copied unchanged from the second leg's report, which the third leg overwrote.
The copy was taken to this session's scratchpad before the third dispatch.

---

# D563 autoheal alert: plan review

```
STATUS: in progress
LAST UPDATED: checkpoint 3, verification measurements complete and recorded below; final report
      (fix texts against re-read plan lines, cull, premises table) not yet written
TOOLS: PowerShell works (git rev-parse HEAD returned a155fec7...; git diff --stat 28b7f72d over
       every cited source is empty, so working-tree line numbers equal 28b7f72d's).
       Bash is DEAD this session: a call chaining `echo probe-q7k2m9x`, a redirect into
       scratchpad/bashprobe-q7k2m9x.txt and `git rev-parse HEAD` returned EMPTY, and PowerShell
       Test-Path on that unique file returned False. Every command runs in PowerShell; files are
       read with Read and searched with Grep.
LEGS: opus: blind review written (draft findings F1-F14 below, verification results recorded)
      codex: not dispatched (retired 2026-09-12; single-model review by the caller's composition)
CONFIRMED: F1 (measured, Pester probe), F4 (measured, Kind trap), F9 (measured, replay), F10 parts
      (measured: native exit in try continues; absent key reads as null; cherry-pick has no
      pathspec), F11 command half (measured parse error), F13, F14 (measured, log)
OUTSTANDING: re-read plan text for exact fix wording; final report; STATUS complete last
```

**Plan reviewed:** `tasks/d563-autoheal-alert-2026-09-13.md` at `28b7f72d`.
**Verdict:** pending (leaning REJECT on F1 and F2).

## Verification results recorded at checkpoint 3 (all PowerShell 5.1 on this host)

- Pester 3.4.0 probe `scratchpad/probe/probe.Tests.ps1`: 3 of 3 passed in 1.58 s (2.81 s wall).
  (a) `Mock Invoke-RestMethod` reached a dot-sourced function inside an `&`-invoked child script,
  `Assert-MockCalled -Times 1 -Exactly` passed. (b) A scratch copy of `docker_autoheal.ps1` with a
  marker `Write-Event 'marker-after-308'` inserted after `:308` (and `wsl.exe`/`Start-Process`
  neutralised), run with `bin\docker.cmd` (`@exit /b 1`) first on PATH, `-DryRun -Probes 1
  -ProbeIntervalSec 0`, temp state with lastHealthyUtc 40 min old and lastRecoveryUtc now: marker
  written, then `skipped:cooldown`, exit 2, 198 ms. (c) Same plus `Mock Get-Process
  -ParameterFilter { $Name -contains 'Docker Desktop' }`: marker, then the Desktop-down skip, exit 0,
  114 ms. Premise 19 is false.
- Kind trap: `[datetime]::Parse('2026-09-12T06:39:44.1453751Z')` is Kind Local, 08:39:44 local;
  a UTC boot compared against it naively returns False where the UTC compare returns True; naive
  minutes to 19:04:44Z are 625 against the correct 745. A `[datetime]` bound to a `[string]`
  parameter stringifies as `09/12/2026 06:39:44`.
- `$PSScriptRoot` works in a param default under `-File` and `&`; an unparenthesised
  `Join-Path $PSScriptRoot '..\.env.prod'` as a default is a parse error ("Missing expression
  after '='").
- `cmd /c exit 3` inside `try` continues (`continued after exit code 3`), no catch.
- `('{"lastHealthyUtc":"x"}' | ConvertFrom-Json).alertedForHealthyUtc` is `$null` (True).
- `git cherry-pick -h` usage carries no pathspec.
- Log: 0 `state-unreadable` records ever; 0 non-canonical lastHealthyUtc strings; Desktop-down
  skip elapsedSeconds n=660, min 41, max 120, avg 42; wedge probeSeconds 100 to 255; appendix A
  re-run identical (8218 runs, 9051 lines, 2.99 s).
- CIM `LastBootUpTime` 2026-09-12T06:54:02.5553430Z, 133 ms cold, 103 ms warm.
- Replay of the plan's rules over the log (`scratchpad/simulate2.ps1`, 1800 s): 14 sends, 7 down and
  7 recovered; 4 of the 7 down pages fall in the D247 closed window; one (2026-08-17) came from a
  62-minute probing gap on a wedge the script itself recovered in 55 s.

## Draft findings (blind leg)

F1 blocker premise 19 false. F2 blocker once-per-outage and one-recovery unpinned in the glue.
F3 major script-side dry-run guard rejection fails. F4 major Kind trap in restart clause and
recovered duration. F5 major missing Invoke-AlertStep arms. F6 major chat id source unverified.
F7 major default paths unexercised. F8 major unbounded calls. F9 major calibration Desktop-down
only. F10 major landing step. F11 to F14 minor.

Refuted so far: Disable does not drain (moot); corrupt state silences pages (0 records); cherry-pick
skips pre-commit (moot); `$PSScriptRoot` empty in param defaults (measured false); member
enumeration pollution (speculative).
