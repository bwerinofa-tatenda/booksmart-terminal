param([string]$RunId)

# -----------------------------------------------------------------------------
# Tests for scripts\docker_autoheal.ps1 (#134, D129).
#
# The thing under test runs `wsl --shutdown` against the live stack, so the tests
# must never let it reach that line. Two things make that safe:
#   * a FAKE `docker` prepended to PATH - a .cmd that exits non-zero - so the
#     wedge branch is reached without any real wedge; and
#   * `-DryRun` on every wedge case, which returns before the recovery block.
# There is deliberately no test that exercises the real recovery: the only honest
# way to test it is a real wedge, and manufacturing one costs a live outage.
#
# Every case gets a FRESH directory. An earlier version of this harness reused one
# directory per case, so log.jsonl and T5's counter file survived between runs;
# assertions then read events from a PREVIOUS run and mutants looked killed by
# contamination rather than by the mutation. Hence $RunId.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\test_docker_autoheal.ps1
#
# Exit 0 = all passed. Requires Docker Desktop to be RUNNING (T1 probes the real
# engine, and the desktop-down guard would otherwise short-circuit every case).
# -----------------------------------------------------------------------------

$ErrorActionPreference = 'Continue'
$script = Join-Path $PSScriptRoot 'docker_autoheal.ps1'
if (-not $RunId) { $RunId = [guid]::NewGuid().ToString('N').Substring(0, 8) }
$base = Join-Path $env:TEMP "booksmart-autoheal-tests\$RunId"
$enc = New-Object System.Text.UTF8Encoding($false)
$pass = 0; $fail = 0

function Check($name, $cond, $detail) {
  if ($cond) { $script:pass++; Write-Output ("  PASS  {0}" -f $name) }
  else { $script:fail++; Write-Output ("  FAIL  {0}  -> {1}" -f $name, $detail) }
}

function NewCase($n) {
  $d = Join-Path $base $n
  New-Item -ItemType Directory -Path (Join-Path $d 'bin') -Force | Out-Null
  return $d
}

function FakeDocker($dir, $body) {
  [System.IO.File]::WriteAllText((Join-Path $dir 'bin\docker.cmd'), $body, $enc)
}

function RunCase($dir, $extraArgs) {
  $saved = $env:PATH
  $env:PATH = (Join-Path $dir 'bin') + ';' + $saved
  try {
    $a = @('-NoProfile','-File',$script,'-LogPath',(Join-Path $dir 'log.jsonl'),'-StatePath',(Join-Path $dir 'state.json')) + $extraArgs
    & powershell @a | Out-Null
    return $LASTEXITCODE
  } finally { $env:PATH = $saved }
}

function LogEvents($dir) {
  $f = Join-Path $dir 'log.jsonl'
  if (-not (Test-Path $f)) { return @() }
  return @(Get-Content $f | Where-Object { $_.Trim() } | ForEach-Object { ($_ | ConvertFrom-Json).event })
}

Write-Output "=== T1: engine healthy (real docker) -> no action, no log noise, state written ==="
$d1 = NewCase 't1'
$e1 = RunCase $d1 @('-DryRun','-Probes','1')
$s1 = $null; if (Test-Path (Join-Path $d1 'state.json')) { $s1 = Get-Content (Join-Path $d1 'state.json') -Raw | ConvertFrom-Json }
Check 'exit 0' ($e1 -eq 0) "got $e1"
Check 'no log lines (healthy is deliberately unlogged)' ((LogEvents $d1).Count -eq 0) ("events: " + ((LogEvents $d1) -join ','))
Check 'state file written' ($null -ne $s1) 'missing'
Check 'lastHealthyUtc set (a non-nullable Save-State param silently skips this write)' ($null -ne $s1 -and $s1.lastHealthyUtc) 'null'
Check 'lastRunStartedUtc set on the healthy path too' ($null -ne $s1 -and $s1.lastRunStartedUtc) 'null'

Write-Output "=== T2: engine wedged + DryRun -> wedge-detected, dry-run, wsl NEVER touched ==="
$d2 = NewCase 't2'
FakeDocker $d2 "@echo off`r`nexit /b 1`r`n"
$e2 = RunCase $d2 @('-DryRun','-Probes','2','-ProbeIntervalSec','1')
$ev2 = LogEvents $d2
Check 'exit 0' ($e2 -eq 0) "got $e2"
Check 'logged wedge-detected' ($ev2 -contains 'wedge-detected') ($ev2 -join ',')
Check 'logged dry-run' ($ev2 -contains 'dry-run') ($ev2 -join ',')
Check 'did NOT log wsl-shutdown' (-not ($ev2 -contains 'wsl-shutdown')) ($ev2 -join ',')

Write-Output "=== T3: cooldown suppresses a second recovery -> exit 2, no wedge action ==="
$d3 = NewCase 't3'
FakeDocker $d3 "@echo off`r`nexit /b 1`r`n"
$recent = ([datetime]::UtcNow.AddMinutes(-5)).ToString('o')
[System.IO.File]::WriteAllText((Join-Path $d3 'state.json'), (@{ lastHealthyUtc=$recent; lastRecoveryUtc=$recent; recoveryCount=1 } | ConvertTo-Json), $enc)
$e3 = RunCase $d3 @('-DryRun','-Probes','2','-ProbeIntervalSec','1','-CooldownMinutes','30')
$ev3 = LogEvents $d3
Check 'exit 2' ($e3 -eq 2) "got $e3"
Check 'logged skipped' ($ev3 -contains 'skipped') ($ev3 -join ',')
Check 'did NOT reach wedge-detected' (-not ($ev3 -contains 'wedge-detected')) ($ev3 -join ',')

Write-Output "=== T4: cooldown EXPIRED -> the guard is not a permanent mute ==="
$d4 = NewCase 't4'
FakeDocker $d4 "@echo off`r`nexit /b 1`r`n"
$old = ([datetime]::UtcNow.AddMinutes(-90)).ToString('o')
[System.IO.File]::WriteAllText((Join-Path $d4 'state.json'), (@{ lastHealthyUtc=$old; lastRecoveryUtc=$old; recoveryCount=1 } | ConvertTo-Json), $enc)
$e4 = RunCase $d4 @('-DryRun','-Probes','2','-ProbeIntervalSec','1','-CooldownMinutes','30')
$ev4 = LogEvents $d4
Check 'exit 0' ($e4 -eq 0) "got $e4"
Check 'reached wedge-detected' ($ev4 -contains 'wedge-detected') ($ev4 -join ',')
Check 'not skipped' (-not ($ev4 -contains 'skipped')) ($ev4 -join ',')

Write-Output "=== T5: one healthy probe among N short-circuits (a blip is not a wedge) ==="
$d5 = NewCase 't5'
$body = "@echo off`r`nset n=0`r`nif exist ""%~dp0c.txt"" set /p n=<""%~dp0c.txt""`r`nset /a n=n+1`r`n>""%~dp0c.txt"" echo %n%`r`nif ""%n%""==""1"" exit /b 1`r`nexit /b 0`r`n"
FakeDocker $d5 $body
$e5 = RunCase $d5 @('-DryRun','-Probes','3','-ProbeIntervalSec','1')
$ev5 = LogEvents $d5
Check 'exit 0' ($e5 -eq 0) "got $e5"
Check 'NO wedge declared after a single failed probe' (-not ($ev5 -contains 'wedge-detected')) ($ev5 -join ',')

Write-Output "=== T6: downSeconds is a real outage duration, not null ==="
$d6 = NewCase 't6'
FakeDocker $d6 "@echo off`r`nexit /b 1`r`n"
$then = ([datetime]::UtcNow.AddMinutes(-12)).ToString('o')
[System.IO.File]::WriteAllText((Join-Path $d6 'state.json'), (@{ lastHealthyUtc=$then; lastRecoveryUtc=$null; recoveryCount=0 } | ConvertTo-Json), $enc)
$e6 = RunCase $d6 @('-DryRun','-Probes','2','-ProbeIntervalSec','1')
$rec6 = @(Get-Content (Join-Path $d6 'log.jsonl') | Where-Object { $_.Trim() } | ForEach-Object { $_ | ConvertFrom-Json } | Where-Object { $_.event -eq 'wedge-detected' })
$ds = $null; if ($rec6.Count) { $ds = $rec6[0].downSeconds }
Check 'downSeconds present' ($null -ne $ds) 'null'
Check 'downSeconds ~720s (12 min)' ($null -ne $ds -and $ds -ge 700 -and $ds -le 760) "got $ds"

Write-Output "=== T7: a run that never sees a healthy probe still records that it RAN ==="
# The defect this pins cost roughly 45 minutes on 2026-08-10 and produced two
# wrong reports to the operator. Healthy runs are deliberately unlogged, and the
# wedge branch only logs after clearing three guards, so a run that dies part-way
# leaves NO log line and NO state change. From outside, "working", "dying every
# tick" and "not scheduled at all" then look identical. lastHealthyUtc cannot
# stand in for this: it dates the last healthy PROBE, and probe and run diverge
# exactly when something is wrong, which is the only time anyone reads the file.
$d7 = NewCase 't7'
FakeDocker $d7 "@echo off`r`nexit /b 1`r`n"
$was7 = ([datetime]::UtcNow.AddHours(-3)).ToString('o')
[System.IO.File]::WriteAllText((Join-Path $d7 'state.json'), (@{ lastHealthyUtc=$was7; lastRecoveryUtc=$null; recoveryCount=0 } | ConvertTo-Json), $enc)
$e7 = RunCase $d7 @('-DryRun','-Probes','2','-ProbeIntervalSec','1')
$s7 = Get-Content (Join-Path $d7 'state.json') -Raw | ConvertFrom-Json
$age7 = $null
if ($s7.lastRunStartedUtc) { $age7 = ([datetime]::UtcNow - [datetime]::Parse($s7.lastRunStartedUtc).ToUniversalTime()).TotalSeconds }
$drift7 = $null
if ($s7.lastHealthyUtc) { $drift7 = [math]::Abs(([datetime]::Parse($s7.lastHealthyUtc) - [datetime]::Parse($was7)).TotalSeconds) }
Check 'exit 0' ($e7 -eq 0) "got $e7"
Check 'lastRunStartedUtc written on the wedge path' ($null -ne $age7) 'absent'
Check 'lastRunStartedUtc is from THIS run' ($null -ne $age7 -and $age7 -ge 0 -and $age7 -lt 300) "age ${age7}s"
Check 'lastHealthyUtc NOT advanced (a run that ran is not a probe that passed)' ($null -ne $drift7 -and $drift7 -lt 1) ("got " + $s7.lastHealthyUtc)

Write-Output "=== T8: the record is written BEFORE probing, so a run that DIES is still visible ==="
# Writing it on the way out would satisfy T7 and fix nothing, because the runs
# that actually went missing never reached an exit. So: start the script, leave
# it long enough to be inside its first probe, kill it, and require that the
# state file already says the run began. The fake docker sleeps rather than
# exiting, which is also the wedge's other real presentation.
$d8 = NewCase 't8'
FakeDocker $d8 "@echo off`r`nping -n 40 127.0.0.1 >NUL`r`nexit /b 1`r`n"
$saved8 = $env:PATH
$env:PATH = (Join-Path $d8 'bin') + ';' + $saved8
try {
  # One string, not an array: PowerShell 5.1's Start-Process does not quote array
  # elements, and every path here contains a space.
  $arg8 = '-NoProfile -File "{0}" -LogPath "{1}" -StatePath "{2}" -DryRun -Probes 1' -f $script, (Join-Path $d8 'log.jsonl'), (Join-Path $d8 'state.json')
  $p8 = Start-Process -FilePath 'powershell.exe' -ArgumentList $arg8 -PassThru -WindowStyle Hidden
} finally { $env:PATH = $saved8 }
Start-Sleep -Seconds 8
$alive8 = -not $p8.HasExited
$s8 = $null; if (Test-Path (Join-Path $d8 'state.json')) { $s8 = Get-Content (Join-Path $d8 'state.json') -Raw | ConvertFrom-Json }
try { Stop-Process -Id $p8.Id -Force -ErrorAction SilentlyContinue } catch { }
Check 'still probing when sampled (otherwise this case proves nothing)' $alive8 'the script had already exited - raise the fake docker sleep'
Check 'lastRunStartedUtc already on disk mid-probe' ($null -ne $s8 -and $s8.lastRunStartedUtc) 'absent'

Write-Output "=== T9: wedge-detected carries how long the probing actually took ==="
# The lifetime log says detection routinely takes ~400 s against a design of ~100 s,
# and nothing recorded distinguishes "the probe loop overran its own 20 s bounds"
# from "the loop was fine and the time went somewhere after it". One number splits
# them, and the wedge recurs often enough that the next one can settle it.
# Three probes with a 4 s interval means two sleeps, so a correct elapsed reading
# lands near 8 s: far enough from 0, from 3 (a probe COUNT) and from the whole run
# that none of those can pass as it.
$d9 = NewCase 't9'
FakeDocker $d9 "@echo off`r`nexit /b 1`r`n"
$e9 = RunCase $d9 @('-DryRun','-Probes','3','-ProbeIntervalSec','4')
$rec9 = @(Get-Content (Join-Path $d9 'log.jsonl') | Where-Object { $_.Trim() } | ForEach-Object { $_ | ConvertFrom-Json } | Where-Object { $_.event -eq 'wedge-detected' })
$ps9 = $null; if ($rec9.Count) { $ps9 = $rec9[0].probeSeconds }
Check 'exit 0' ($e9 -eq 0) "got $e9"
Check 'probeSeconds present on wedge-detected' ($null -ne $ps9) 'absent'
Check 'probeSeconds is real elapsed time (~8s for 3 probes 4s apart)' ($null -ne $ps9 -and $ps9 -ge 7 -and $ps9 -le 20) "got $ps9"

Write-Output ""
Write-Output ("RESULT: {0} passed, {1} failed" -f $pass, $fail)
if ($fail -gt 0) { exit 1 }
exit 0
