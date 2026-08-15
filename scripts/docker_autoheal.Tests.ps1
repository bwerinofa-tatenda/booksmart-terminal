# Pester 3.4 (the version shipped with Windows PowerShell 5.1 on this host, so no
# install step). Run from the repo root:
#
#   powershell -NoProfile -Command "Invoke-Pester scripts\docker_autoheal.Tests.ps1"
#
# These are the first tests over docker_autoheal.ps1 and they cover one thing: the
# append-only log has to answer "was this task running, and when" after the fact.
# Wedge #32 could not be closed because it could not
# (docs/autoheal-detection-latency-2026-08-14.md). A healthy run wrote nothing, and
# the field that would have disambiguated lived in a single-value state file the next
# run overwrote.
#
# The seam is the script's own -DryRun / -LogPath / -StatePath parameters, so these
# drive the real script end to end. -DryRun never reaches `wsl --shutdown`, so a
# wedged engine costs the probe loop and nothing else. Every assertion below is on a
# record written BEFORE any probing, which is what makes them deterministic
# regardless of what the engine is doing while they run.

$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$script:AutohealScript = Join-Path $here "docker_autoheal.ps1"
# Dot-sourced inside each It rather than here, so a missing file is a failing
# test rather than a test file that will not load.
$script:MarketWindowScript = Join-Path $here "market_window.ps1"

function New-TempPaths {
    $dir = Join-Path ([System.IO.Path]::GetTempPath()) ("autoheal-test-" + [guid]::NewGuid().ToString("N"))
    New-Item -ItemType Directory -Path $dir -Force | Out-Null
    return @{ Dir = $dir; Log = (Join-Path $dir "log.jsonl"); State = (Join-Path $dir "state.json") }
}

function Invoke-Autoheal {
    param([hashtable]$Paths)
    & $script:AutohealScript -DryRun -LogPath $Paths.Log -StatePath $Paths.State | Out-Null
}

function Get-Records {
    param([hashtable]$Paths, [string]$Event)
    if (-not (Test-Path -LiteralPath $Paths.Log)) { return @() }
    $out = @()
    foreach ($line in (Get-Content -LiteralPath $Paths.Log -Encoding UTF8)) {
        if (-not $line.Trim()) { continue }
        $rec = $line | ConvertFrom-Json
        if ((-not $Event) -or ($rec.event -eq $Event)) { $out += $rec }
    }
    return $out
}

Describe "docker_autoheal run-start record" {

    It "writes a run-start record on every run, including a healthy one" {
        # The whole point. Healthy runs were deliberately unlogged, so a 55-minute
        # silence was indistinguishable from a task that never fired.
        $p = New-TempPaths
        try {
            Invoke-Autoheal -Paths $p
            $records = @(Get-Records -Paths $p -Event 'run-start')
            $records.Count | Should Be 1
        }
        finally { Remove-Item -LiteralPath $p.Dir -Recurse -Force -ErrorAction SilentlyContinue }
    }

    It "carries the previous run's start, so consecutive records reconstruct the launch history" {
        # This is what turns "the task was not running" from an inference into a
        # record. Two consecutive run-starts more than one interval apart mean
        # Task Scheduler refused a launch (IgnoreNew, 0x800710E0), and the log now
        # says so on its own without schtasks or the state file.
        $p = New-TempPaths
        try {
            Invoke-Autoheal -Paths $p
            Invoke-Autoheal -Paths $p
            $records = @(Get-Records -Paths $p -Event 'run-start')
            $records.Count | Should Be 2
            $records[0].previousRunStartedUtc | Should BeNullOrEmpty
            $records[1].previousRunStartedUtc | Should Be $records[0].runStartedUtc
        }
        finally { Remove-Item -LiteralPath $p.Dir -Recurse -Force -ErrorAction SilentlyContinue }
    }

    It "reports its own run-start time rather than the moment the line was written" {
        # ts and runStartedUtc are different clocks on purpose: ts dates the write,
        # runStartedUtc dates the launch. Only the second one can be compared against
        # the scheduler, and only it survives into the NEXT record as
        # previousRunStartedUtc, so a record that reported the write time would make
        # the chain in the test above drift by the length of each run.
        $p = New-TempPaths
        try {
            Invoke-Autoheal -Paths $p
            $rec = @(Get-Records -Paths $p -Event 'run-start')[0]
            $rec.runStartedUtc | Should Not BeNullOrEmpty
            ([datetime]::Parse($rec.runStartedUtc)) -le ([datetime]::Parse($rec.ts)) | Should Be $true
        }
        finally { Remove-Item -LiteralPath $p.Dir -Recurse -Force -ErrorAction SilentlyContinue }
    }

    It "carries the last healthy probe, so the gap is readable without the state file" {
        # downSeconds only appears on a wedge record. On a healthy run the distance
        # to the last good probe is the number that says whether this task has been
        # doing its job, and it lived only in a file the next run overwrote.
        $p = New-TempPaths
        try {
            Invoke-Autoheal -Paths $p
            Invoke-Autoheal -Paths $p
            $records = @(Get-Records -Paths $p -Event 'run-start')
            # First run has no history at all; the second sees whatever the first left.
            $records[0].PSObject.Properties.Name -contains 'lastHealthyUtc' | Should Be $true
            $records[1].PSObject.Properties.Name -contains 'lastHealthyUtc' | Should Be $true
        }
        finally { Remove-Item -LiteralPath $p.Dir -Recurse -Force -ErrorAction SilentlyContinue }
    }
}

Describe "docker_autoheal reserved log fields" {

    It "has no Write-Event call site passing a field Write-Event already stamps" {
        # Write-Event merges the caller's hashtable OVER the fields it stamps
        # itself, so a caller reusing one of those names wins silently.
        # `recovery-failed` did exactly that with elapsedSeconds, anchored to
        # the recovery stopwatch rather than to run start, which are 144 s apart
        # on a measured wedge. That is the one record a post-mortem reads.
        #
        # The guard is on the source rather than on behaviour because there is
        # no seam: reaching `recovery-failed` needs a real wedge plus a 420 s
        # engine wait. Parsed through the PowerShell AST, not by line matching,
        # so a call spread over several lines is checked like any other.
        $reserved = @('ts', 'event', 'elapsedSeconds')
        $tokens = $null
        $errors = $null
        $ast = [System.Management.Automation.Language.Parser]::ParseFile(
            $script:AutohealScript, [ref]$tokens, [ref]$errors)
        $calls = $ast.FindAll({
            param($n)
            $n -is [System.Management.Automation.Language.CommandAst] -and
            $n.GetCommandName() -eq 'Write-Event'
        }, $true)
        # A zero here would make the assertion below vacuous.
        $calls.Count -gt 0 | Should Be $true

        $offenders = @()
        foreach ($call in $calls) {
            $tables = $call.FindAll({
                param($n) $n -is [System.Management.Automation.Language.HashtableAst]
            }, $true)
            foreach ($table in $tables) {
                foreach ($pair in $table.KeyValuePairs) {
                    $key = $pair.Item1.Extent.Text.Trim("'", '"')
                    if ($reserved -contains $key) {
                        $offenders += "$key at line $($call.Extent.StartLineNumber)"
                    }
                }
            }
        }
        ($offenders -join '; ') | Should BeNullOrEmpty
    }
}

Describe "market window" {

    # Why the predicate is tested here and the GATE is tested by AST below.
    # Reaching the gate end to end needs a real wedge: the engine has to be
    # unresponsive AND Docker Desktop has to be running, or the run exits at the
    # desktop-down branch first. No dry run can manufacture that, and a test that
    # asserted on it would pass or fail according to what the engine happened to
    # be doing while it ran. Same split as the reserved-field guard above, and
    # the same reason: unit-test what has a seam, pin the wiring at the source.
    #
    # 2026-08-14 is a Friday, 08-15 a Saturday, 08-16 a Sunday, 08-17 a Monday.

    It "opens the window at the CME weekly close, not at midnight" {
        # The whole trap this guard exists to avoid. A calendar weekend starts at
        # local Saturday 00:00, which is 22:00Z Friday on this UTC+2 host, an hour
        # AFTER the market has already closed. The window is anchored to the
        # market, so the boundary is 21:00Z Friday and it is exact.
        . $script:MarketWindowScript
        Test-MarketClosed -UtcNow ([datetime]::new(2026, 8, 14, 20, 59, 59, [DateTimeKind]::Utc)) | Should Be $false
        Test-MarketClosed -UtcNow ([datetime]::new(2026, 8, 14, 21, 0, 0, [DateTimeKind]::Utc))   | Should Be $true
    }

    It "closes the window an hour before the session reopens" {
        # Globex reopens Sunday 22:00Z. Handing recovery back at exactly 22:00Z
        # would leave no margin on the one moment a memory-driven wedge is most
        # likely, which is first load after 49 idle hours. So the guard lifts at
        # 21:00Z and the hour of margin is deliberate, not rounding.
        . $script:MarketWindowScript
        Test-MarketClosed -UtcNow ([datetime]::new(2026, 8, 16, 20, 59, 59, [DateTimeKind]::Utc)) | Should Be $true
        Test-MarketClosed -UtcNow ([datetime]::new(2026, 8, 16, 21, 0, 0, [DateTimeKind]::Utc))   | Should Be $false
    }

    It "holds all of Saturday closed and the whole trading week open" {
        # Without the Saturday arm the two boundary tests above would still pass
        # with a predicate that only knew about Friday evening and Sunday, and
        # without the weekday arm they would pass with one that returned true
        # everywhere outside those two hours.
        . $script:MarketWindowScript
        foreach ($hour in 0, 12, 23) {
            Test-MarketClosed -UtcNow ([datetime]::new(2026, 8, 15, $hour, 0, 0, [DateTimeKind]::Utc)) | Should Be $true
        }
        foreach ($day in 17, 18, 19, 20) {
            Test-MarketClosed -UtcNow ([datetime]::new(2026, 8, $day, 3, 0, 0, [DateTimeKind]::Utc))  | Should Be $false
            Test-MarketClosed -UtcNow ([datetime]::new(2026, 8, $day, 21, 30, 0, [DateTimeKind]::Utc)) | Should Be $false
        }
    }
}

Describe "docker_autoheal market gate wiring" {

    It "consults the market window before it can reach wsl --shutdown" {
        # The predicate being correct is worth nothing if the gate sits after the
        # recovery, and no behaviour test can reach that ordering (see above). So
        # this asserts the source order: the Test-MarketClosed call has to come
        # before the only place `wsl.exe` is invoked. Both anchors are asserted
        # non-empty first, or deleting either one would make this vacuous.
        $tokens = $null
        $errors = $null
        $ast = [System.Management.Automation.Language.Parser]::ParseFile(
            $script:AutohealScript, [ref]$tokens, [ref]$errors)

        $gates = $ast.FindAll({
            param($n)
            $n -is [System.Management.Automation.Language.CommandAst] -and
            $n.GetCommandName() -eq 'Test-MarketClosed'
        }, $true)
        # Comments name `wsl --shutdown` several times; only the real invocation
        # is a string node, so parsing rather than matching is what makes this
        # anchor the executable line.
        $shutdowns = $ast.FindAll({
            param($n)
            $n -is [System.Management.Automation.Language.StringConstantExpressionAst] -and
            $n.Value -eq 'wsl.exe'
        }, $true)

        $gates.Count -gt 0     | Should Be $true
        $shutdowns.Count -gt 0 | Should Be $true

        $firstGate = ($gates | ForEach-Object { $_.Extent.StartLineNumber } | Measure-Object -Minimum).Minimum
        $firstShutdown = ($shutdowns | ForEach-Object { $_.Extent.StartLineNumber } | Measure-Object -Minimum).Minimum
        $firstGate -lt $firstShutdown | Should Be $true
    }
}

Describe "docker_autoheal elapsed accounting" {

    It "stamps elapsed-since-run-start on every record it writes" {
        # The open number. The run that started 16:09:30Z wrote wedge-detected at
        # 16:15:07Z, 337 s, of which probeSeconds accounted for 144. Where the other
        # 193 s sit decides whether a cooldown-suppressed run also overruns its
        # 5-minute tick, and that is the fact the firing-behaviour change waits on.
        # Every record carrying its own elapsed makes the gap readable between any
        # two lines rather than only at the one event that happened to be measured.
        $p = New-TempPaths
        try {
            Invoke-Autoheal -Paths $p
            $records = @(Get-Records -Paths $p)
            # Without this line the loop below iterates zero times on a healthy run
            # and the test passes whether or not the field exists.
            $records.Count -gt 0 | Should Be $true
            foreach ($rec in $records) {
                $rec.PSObject.Properties.Name -contains 'elapsedSeconds' | Should Be $true
            }
        }
        finally { Remove-Item -LiteralPath $p.Dir -Recurse -Force -ErrorAction SilentlyContinue }
    }
}
