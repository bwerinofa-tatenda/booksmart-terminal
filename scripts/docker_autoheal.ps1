param(
    [switch]$DryRun,
    [int]$Probes = 3,
    [int]$ProbeIntervalSec = 20,
    [int]$CooldownMinutes = 30,
    [string]$LogPath,
    [string]$StatePath
)

# -----------------------------------------------------------------------------
# Host-side auto-heal for the recurring Docker Desktop / WSL engine wedge on this
# 16 GB host (#134, ruled D129). The engine's API stops answering (HTTP 500 on the
# named pipe, or a hang) while the containers themselves keep running: the CONTROL
# plane dies and the data plane does not. Recovery is `wsl --shutdown`, after which
# Docker Desktop rebuilds the VM and every container auto-resumes.
#
# Why this runs on the HOST and not in a container. `booksmart-watchdog-1` looks
# like it should own this and cannot: it is a DB heartbeat dead-man switch that
# polls `system_metrics` and alerts on staleness, with no docker socket and no host
# access. It runs INSIDE the thing that wedges and detects THROUGH TimescaleDB, so
# a wedge takes out both the detector and its detection channel. Detection has to
# come from outside Docker entirely, which is why this is a Scheduled Task.
#
# FIRING POLICY: any time the market week is open, RTH included (operator ruling
# D129, option 2 of 4). A wedge during RTH is recovered immediately rather than
# waited out, accepting that `wsl --shutdown` drops live ingest for the ~60-90 s
# the stack takes to come back. That trade was made deliberately - do NOT add an
# RTH guard without a new ruling.
#
# D247 is the only narrowing that policy carries, and it IS the new ruling the
# line above demands rather than a reading of D129: between Friday 21:00Z and
# Sunday 21:00Z there is no tape to protect, so the recovery is declined and
# nothing else about the run changes. See MARKET-WEEK below.
#
# Four guards keep it from firing when it should not:
#   * CONFIRMATION - $Probes consecutive failures $ProbeIntervalSec apart. A single
#     failed probe is not a wedge; a manual `docker compose` restart or a deploy
#     produces transient errors, and firing into one would be worse than the wedge.
#   * DESKTOP-DOWN - if the `Docker Desktop` process is absent the engine is down
#     because somebody stopped it. Reviving it would override that intent, so the
#     script logs and exits. Only "Desktop running, API unresponsive" is a wedge.
#   * MARKET-WEEK - no recovery between Friday 21:00Z and Sunday 21:00Z (D247).
#     The predicate lives in `market_window.ps1`, which carries the reasoning for
#     both edges and for why a calendar weekend is the wrong window on a UTC+2
#     host. Note what this guard does NOT stop: the run still probes, still
#     writes its run-start record, and `lastHealthyUtc` still carries the last
#     good probe, so a weekend outage is still datable to the minute afterwards.
#     Only `wsl --shutdown` is refused.
#   * COOLDOWN - no second recovery within $CooldownMinutes. If `wsl --shutdown`
#     did not fix it, doing it again every 5 minutes turns one outage into a
#     restart loop that never lets Postgres finish WAL replay.
#
# Ordering inside the recovery is load-bearing:
#   1. `wsl --shutdown` (this stops ALL WSL distros, not just docker-desktop).
#   2. Poll for the engine. Docker Desktop normally rebuilds the VM unprompted -
#      measured at 14 s on 2026-07-28 - so relaunching it is an ESCALATION after a
#      grace period, not the first move.
#   3. HTTP check, then restart caddy only if it fails. After `wsl --shutdown` the
#      Windows host port-proxy for published ports goes stale: caddy serves fine
#      inside the VM while https://localhost returns an empty reply, and `docker ps`
#      cannot see it. The HTTP probe is the ONLY step that catches that failure
#      mode, and checking before restarting records whether it really does recur
#      every time - which nobody currently knows.
#
# The log is half the point. There is no measurement anywhere of how often this
# wedges or how long it lasts, and that number is the input every other durable fix
# (.wslconfig cap, pgdata off the 9p bind mount, more RAM) needs to be argued from.
# `lastHealthyUtc` in the state file dates the last good probe, so `downSeconds` on
# a wedge-detected record is a real outage duration, not a guess.
#
# `lastRunStartedUtc` answers a different question and the two are not
# interchangeable: it dates the last time this script STARTED, written before any
# probing, so a run that dies mid-flight still leaves a trace. Read them as a pair:
#   both fresh                      - healthy, working as designed
#   run fresh, healthy stale        - the engine is down and the script is fine
#   both stale                      - the TASK is not running; look at the scheduler
# Without the first field the last two are indistinguishable, and on 2026-08-10 that
# cost about 45 minutes and two wrong conclusions during a live wedge.
#
# Both fields are ALSO in the append-only log now, on a `run-start` record written
# once per run. The state file answers those three questions only while the wedge is
# still happening, because both of its fields are single-valued and every run
# overwrites them; the log answers them afterwards. That is the difference between
# diagnosing wedge #32 at the time and being unable to diagnose it at all an hour
# later, which is where 2026-08-14 ended up.
#
# Plain PowerShell 5.1, matching scripts\pg_backup.ps1: no `$ErrorActionPreference
# = 'Stop'` (a native command's stderr would throw NativeCommandError even on a
# clean exit); every external call is checked explicitly instead. Child processes
# run through Invoke-Timed so a HUNG docker CLI - the wedge's other presentation -
# cannot hang the Scheduled Task with it.
#
# Scheduled-task registration (operator step - run once; no elevation needed,
# `wsl --shutdown` and starting Docker Desktop both work as the logged-in user).
# The repo path contains spaces, so the -File argument is wrapped in doubled inner
# quotes ("") else Task Scheduler would pass "C:\Users\Tatenda" as the script path:
#   schtasks /Create /SC MINUTE /MO 5 /TN BookSmartDockerAutoHeal ^
#     /TR "powershell -NoProfile -ExecutionPolicy Bypass -File ""C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\scripts\docker_autoheal.ps1"""
# Task Scheduler's default multiple-instance policy is IgnoreNew, so a slow run
# (up to ~$Probes * $ProbeIntervalSec plus recovery) will not overlap the next tick.
#
# Dry run first, always - it takes the same decision and logs the same records
# without touching WSL:
#   powershell -NoProfile -File scripts\docker_autoheal.ps1 -DryRun
#
# Exit codes: 0 healthy / recovered / deliberately skipped, 1 recovery failed,
# 2 wedge detected but suppressed by cooldown.
# -----------------------------------------------------------------------------

$ErrorActionPreference = 'Continue'

$LogDir = "C:\booksmart-logs"
if (-not $LogPath)   { $LogPath   = Join-Path $LogDir "docker-autoheal.jsonl" }
if (-not $StatePath) { $StatePath = Join-Path $LogDir "docker-autoheal-state.json" }
foreach ($d in @((Split-Path -Parent $LogPath), (Split-Path -Parent $StatePath))) {
    if ($d -and -not (Test-Path -LiteralPath $d)) {
        New-Item -ItemType Directory -Path $d -Force | Out-Null
    }
}

$CADDY = "booksmart-caddy-1"
$HEALTH_URL = "https://localhost/"

# Defines Test-MarketClosed and nothing else, so this has no side effects.
. (Join-Path $PSScriptRoot 'market_window.ps1')

# Stamped once, at the top, and written by every Save-State. Deliberately the time
# the run BEGAN rather than the time the file was written: the failure this records
# is a run that never reaches its end.
$RunStartedUtc = [datetime]::UtcNow

function Get-UtcStamp { return (Get-Date).ToUniversalTime().ToString("o") }

function Write-Event {
    param([string]$Name, [hashtable]$Data)
    # elapsedSeconds is stamped here rather than passed by each caller, so a record
    # added later cannot be added without it. It measures from $RunStartedUtc, which
    # means any two records from one run give the cost of the work between them.
    # `probeSeconds` could only ever answer that for the probe loop, and the run that
    # detected wedge #32 spent 337 s reaching `wedge-detected` with probeSeconds at
    # 144: 193 s that no record accounts for.
    $rec = [ordered]@{
        ts             = (Get-UtcStamp)
        event          = $Name
        elapsedSeconds = [int]([datetime]::UtcNow - $RunStartedUtc).TotalSeconds
    }
    if ($Data) { foreach ($k in ($Data.Keys | Sort-Object)) { $rec[$k] = $Data[$k] } }
    $line = ($rec | ConvertTo-Json -Compress -Depth 4)
    Add-Content -LiteralPath $LogPath -Value $line -Encoding utf8
    Write-Host $line
}

# Run a child process under a hard wall-clock timeout. The wedge presents EITHER as
# a fast non-zero exit (HTTP 500 from the engine) OR as a hang, and a plain call
# would inherit the hang - so stdout/stderr are drained asynchronously (a
# synchronous read before WaitForExit can deadlock on a full pipe buffer) and the
# process is killed if it overruns.
function Invoke-Timed {
    param([string]$FilePath, [string[]]$ArgList, [int]$TimeoutSec)
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $FilePath
    $psi.Arguments = ($ArgList -join ' ')
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true
    $p = New-Object System.Diagnostics.Process
    $p.StartInfo = $psi
    $null = $p.Start()
    $outTask = $p.StandardOutput.ReadToEndAsync()
    $errTask = $p.StandardError.ReadToEndAsync()
    if (-not $p.WaitForExit($TimeoutSec * 1000)) {
        try { $p.Kill() } catch { }
        return @{ timedOut = $true; exit = -1; out = ""; err = "" }
    }
    return @{ timedOut = $false; exit = $p.ExitCode; out = $outTask.Result; err = $errTask.Result }
}

$dockerExe = (Get-Command docker -ErrorAction SilentlyContinue).Source
if (-not $dockerExe) {
    Write-Event 'abort' @{ reason = "docker CLI not on PATH" }
    exit 1
}
$curlExe = (Get-Command curl.exe -ErrorAction SilentlyContinue).Source

# 'ok' | 'error' | 'timeout'. `docker ps -q` is the cheapest call that actually
# round-trips the engine API - `docker version` answers from the client alone.
function Get-EngineState {
    param([int]$TimeoutSec = 20)
    $r = Invoke-Timed -FilePath $dockerExe -ArgList @('ps', '-q') -TimeoutSec $TimeoutSec
    if ($r.timedOut) { return 'timeout' }
    if ($r.exit -eq 0) { return 'ok' }
    return 'error'
}

function Test-DesktopRunning {
    $p = Get-Process -Name 'Docker Desktop' -ErrorAction SilentlyContinue
    return ($null -ne $p)
}

# HTTP 000 means curl never got a response - the stale-port-proxy signature.
function Get-HealthCode {
    if (-not $curlExe) { return $null }
    $r = Invoke-Timed -FilePath $curlExe -ArgList @('-sk', '-o', 'NUL', '-w', '%{http_code}', '--max-time', '10', $HEALTH_URL) -TimeoutSec 20
    if ($r.timedOut) { return "000" }
    return $r.out.Trim()
}

# -- state --------------------------------------------------------------------
$lastHealthy = $null
$lastRecovery = $null
$recoveryCount = 0
# Kept as the raw string rather than parsed. It is only ever echoed into the
# run-start record, and echoing it verbatim is what makes one run's
# previousRunStartedUtc compare equal to the previous run's runStartedUtc without
# depending on a format round-trip.
$previousRunStarted = $null
if (Test-Path -LiteralPath $StatePath) {
    try {
        $s = Get-Content -LiteralPath $StatePath -Raw | ConvertFrom-Json
        if ($s.lastRunStartedUtc) { $previousRunStarted = [string]$s.lastRunStartedUtc }
        if ($s.lastHealthyUtc) { $lastHealthy = [datetime]::Parse($s.lastHealthyUtc).ToUniversalTime() }
        if ($s.lastRecoveryUtc) { $lastRecovery = [datetime]::Parse($s.lastRecoveryUtc).ToUniversalTime() }
        if ($s.recoveryCount) { $recoveryCount = [int]$s.recoveryCount }
    } catch {
        # A corrupt state file must not stop a recovery - it only costs the
        # downSeconds figure on this one record.
        Write-Event 'state-unreadable' @{ path = $StatePath }
    }
}

# Nullable, not [datetime]: on the first ever run - and on every healthy run before
# the first recovery - one of these IS null, and a plain [datetime] parameter
# rejects it, which silently skips the write and leaves downSeconds null forever.
function Save-State {
    param([Nullable[datetime]]$Healthy, [Nullable[datetime]]$Recovery, [int]$Count)
    $o = [ordered]@{
        lastRunStartedUtc = $RunStartedUtc.ToString("o")
        lastHealthyUtc    = $(if ($Healthy) { $Healthy.ToString("o") } else { $null })
        lastRecoveryUtc   = $(if ($Recovery) { $Recovery.ToString("o") } else { $null })
        recoveryCount     = $Count
    }
    Set-Content -LiteralPath $StatePath -Value ($o | ConvertTo-Json) -Encoding utf8
}

# Before the first probe, not after the last one. Every exit below this line is
# already recorded somewhere - a log record, or lastHealthyUtc - and the case none
# of them cover is the run that never reaches an exit at all. Writing it here also
# clears a state file that failed to parse above.
Save-State -Healthy $lastHealthy -Recovery $lastRecovery -Count $recoveryCount

# Emitted on EVERY run, healthy or not, and this reverses the earlier decision that
# healthy runs write nothing. That decision was right about the cost - 288 lines a
# day at a 5-minute cadence - and wrong about what it bought. Wedge #32 could not be
# closed at all: the log held zero lines across 55 minutes of demonstrable outage,
# and the one field that separates "the engine is down and the script is fine" from
# "the task is not running" lived in a single-value state file that the next run
# overwrote. So the diagnosis only ever worked WHILE the wedge was still happening.
#
# previousRunStartedUtc is what makes the series readable after the fact. Two
# consecutive run-start records more than one interval apart mean Task Scheduler
# refused a launch under its IgnoreNew policy (0x800710E0), which is a thing that
# had to be inferred by comparing schtasks output against the state file at the
# time, and now simply reads off the log.
#
# It must go here: after Save-State, so a crash between the two still leaves the
# state file consistent, and before the probe loop, so a run that dies inside the
# loop has already said it started.
Write-Event 'run-start' @{
    runStartedUtc         = $RunStartedUtc.ToString("o")
    previousRunStartedUtc = $previousRunStarted
    lastHealthyUtc        = $(if ($lastHealthy) { $lastHealthy.ToString("o") } else { $null })
    probes                = $Probes
    probeIntervalSec      = $ProbeIntervalSec
    dryRun                = [bool]$DryRun
}

# -- probe --------------------------------------------------------------------
$seen = @()
$probeSw = [System.Diagnostics.Stopwatch]::StartNew()
for ($i = 1; $i -le $Probes; $i++) {
    $st = Get-EngineState
    $seen += $st
    if ($st -eq 'ok') { break }
    if ($i -lt $Probes) { Start-Sleep -Seconds $ProbeIntervalSec }
}
$probeSw.Stop()

if ($seen -contains 'ok') {
    # A healthy run writes no OUTCOME record - there is nothing to say beyond the
    # run-start line above, and a second line per tick would double the cost for
    # nothing. lastHealthyUtc still advances only here, and it is the last good
    # PROBE rather than the last run, which is why it cannot stand in for
    # lastRunStartedUtc: an earlier version of this comment claimed it carried the
    # same information, and that is what made a dying run indistinguishable from a
    # healthy one.
    #
    # This comment used to say healthy runs were deliberately unlogged ENTIRELY, on
    # the 288-lines-a-day argument. That was the right cost and the wrong trade, and
    # wedge #32 is what settled it: 55 minutes of demonstrable outage against zero
    # log lines, unclosable afterwards. One compact line per tick is about 30 KB a
    # day, and grep separates the wedge records from it in one pass.
    Save-State -Healthy ([datetime]::UtcNow) -Recovery $lastRecovery -Count $recoveryCount
    exit 0
}

$downSeconds = $null
if ($lastHealthy) { $downSeconds = [int]([datetime]::UtcNow - $lastHealthy).TotalSeconds }

if (-not (Test-DesktopRunning)) {
    Write-Event 'skipped' @{ reason = "Docker Desktop is not running - treating as deliberately stopped, not a wedge"; probes = ($seen -join ',') }
    exit 0
}

# D247, and it sits HERE rather than at the top of the run on purpose. The run
# has already probed, already written run-start, and already advanced
# lastHealthyUtc on every healthy tick, so declining the recovery costs the
# record nothing: a weekend outage is still dated to the minute. Pausing the run
# instead would have saved one `docker ps` every 5 minutes and erased the only
# evidence that dates the 2026-08-15 09:09:54Z stop.
#
# Below the DESKTOP-DOWN branch because that one's diagnosis is the more
# specific of the two: "somebody stopped Docker Desktop" is a better record than
# "market closed", and a stopped Desktop is not a wedge in any week.
if (Test-MarketClosed -UtcNow ([datetime]::UtcNow)) {
    Write-Event 'skipped' @{ reason = "market closed"; downSeconds = $downSeconds; probes = ($seen -join ',') }
    exit 2
}

if ($lastRecovery -and ([datetime]::UtcNow - $lastRecovery).TotalMinutes -lt $CooldownMinutes) {
    $mins = [math]::Round(([datetime]::UtcNow - $lastRecovery).TotalMinutes, 1)
    Write-Event 'skipped' @{ reason = "cooldown"; minutesSinceLastRecovery = $mins; cooldownMinutes = $CooldownMinutes; probes = ($seen -join ',') }
    exit 2
}

# probeSeconds is here to settle an open question, not for completeness. By design
# the loop costs $Probes * 20 s of timeout plus ($Probes - 1) * $ProbeIntervalSec of
# sleep, so ~100 s at the defaults, and a harness against a blackholed engine
# measured exactly that. Against a REAL wedge on 2026-08-10 the run took 404 s from
# the scheduler launching it to this line, and the log records nothing that says
# whether the loop overran its own bounds or the time went somewhere after it. The
# wedge recurs every few hours, so one number on this record settles it.
Write-Event 'wedge-detected' @{ probes = ($seen -join ','); probeSeconds = [int]$probeSw.Elapsed.TotalSeconds; downSeconds = $downSeconds; dryRun = [bool]$DryRun }

if ($DryRun) {
    Write-Event 'dry-run' @{ wouldDo = "wsl --shutdown; wait for engine; escalate to launching Docker Desktop; HTTP check; restart $CADDY only if it fails" }
    exit 0
}

# -- recover ------------------------------------------------------------------
$sw = [System.Diagnostics.Stopwatch]::StartNew()

$r = Invoke-Timed -FilePath "wsl.exe" -ArgList @('--shutdown') -TimeoutSec 120
Write-Event 'wsl-shutdown' @{ exit = $r.exit; timedOut = $r.timedOut }

# Docker Desktop normally rebuilds the VM on its own; launching it is the
# escalation if it has not by $graceSec.
$graceSec = 120
$escalated = $false
$engine = 'error'
while ($sw.Elapsed.TotalSeconds -lt 420) {
    Start-Sleep -Seconds 10
    $engine = Get-EngineState -TimeoutSec 15
    if ($engine -eq 'ok') { break }
    if (-not $escalated -and $sw.Elapsed.TotalSeconds -gt $graceSec) {
        $escalated = $true
        $exe = "$env:ProgramFiles\Docker\Docker\Docker Desktop.exe"
        if (Test-Path -LiteralPath $exe) {
            Start-Process -FilePath $exe | Out-Null
            Write-Event 'desktop-relaunched' @{ afterSeconds = [int]$sw.Elapsed.TotalSeconds }
        } else {
            Write-Event 'desktop-relaunch-failed' @{ reason = "not found"; path = $exe }
        }
    }
}

if ($engine -ne 'ok') {
    # engineWaitSeconds, not elapsedSeconds: $sw starts at the top of the recovery
    # phase, so this is a different clock from the one Write-Event stamps, and the
    # two are 144 s apart on a measured wedge. Reusing the name let the caller's
    # value silently replace the stamped one on the single record a post-mortem
    # reads. `recovered` and `recovery-partial` already use `totalSeconds` off the
    # same stopwatch, so this also brings the three into one vocabulary.
    Write-Event 'recovery-failed' @{ reason = "engine API did not return"; engineWaitSeconds = [int]$sw.Elapsed.TotalSeconds; escalated = $escalated }
    Save-State -Healthy $lastHealthy -Recovery ([datetime]::UtcNow) -Count ($recoveryCount + 1)
    exit 1
}

$engineBackSeconds = [int]$sw.Elapsed.TotalSeconds

# Containers restart asynchronously after the engine answers; Postgres also needs
# to finish WAL replay. Wait for the count to settle rather than probing caddy
# through a stack that is still coming up.
$running = 0
$wait = [System.Diagnostics.Stopwatch]::StartNew()
while ($wait.Elapsed.TotalSeconds -lt 180) {
    $c = Invoke-Timed -FilePath $dockerExe -ArgList @('ps', '-q') -TimeoutSec 20
    if (-not $c.timedOut -and $c.exit -eq 0) {
        $running = (($c.out -split "`n") | Where-Object { $_.Trim() }).Count
        if ($running -ge 8) { break }
    }
    Start-Sleep -Seconds 10
}

$code = Get-HealthCode
$caddyRestarted = $false
if ($code -ne "200") {
    # The documented stale host port-proxy. Restarting caddy re-publishes its
    # ports and rebuilds the proxy entry.
    $caddyRestarted = $true
    $rc = Invoke-Timed -FilePath $dockerExe -ArgList @('restart', $CADDY) -TimeoutSec 90
    Write-Event 'caddy-restarted' @{ trigger = "http $code"; exit = $rc.exit; timedOut = $rc.timedOut }
    Start-Sleep -Seconds 8
    $code = Get-HealthCode
}

Save-State -Healthy ([datetime]::UtcNow) -Recovery ([datetime]::UtcNow) -Count ($recoveryCount + 1)

if ($code -eq "200") {
    Write-Event 'recovered' @{
        totalSeconds = [int]$sw.Elapsed.TotalSeconds; engineBackSeconds = $engineBackSeconds
        containersRunning = $running; caddyRestarted = $caddyRestarted
        escalated = $escalated; downSeconds = $downSeconds; recoveryCount = ($recoveryCount + 1)
    }
    exit 0
}

# Engine and containers are back but the stack is not serving. Not a silent
# success: this is the state a human has to look at.
Write-Event 'recovery-partial' @{
    reason = "engine and containers up but $HEALTH_URL returned $code"
    totalSeconds = [int]$sw.Elapsed.TotalSeconds; containersRunning = $running
    caddyRestarted = $caddyRestarted; healthCheckAvailable = [bool]$curlExe
}
exit 1
