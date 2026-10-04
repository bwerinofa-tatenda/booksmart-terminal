# Per-minute probe for a cash open: host counters, single-thread speed, per-thread
# CPU, container CPU and guest CPU pressure. It reads only.
# Plan and outcome table: tasks/queue-overflow-diagnosis-2026-10-04.md, 5.1 and 5.2.
#
# Start at 13:25Z; 80 rounds end near 14:45Z, later when the host is starved:
#   powershell -File tasks\queue-overflow-diagnosis-2026-10-04\open-probe.ps1
param(
    [int]$Iterations = 80,
    [string]$Label = [DateTime]::UtcNow.ToString("yyyy-MM-dd")
)

# Relative paths on purpose: cmd redirection breaks on the space in the repo's path.
$here = "tasks\queue-overflow-diagnosis-2026-10-04"
Set-Location (Split-Path (Split-Path $PSScriptRoot))
$out = "$here\open-$Label"
New-Item -ItemType Directory -Force $out | Out-Null

$counters = '\System\Processor Queue Length', '\Processor(_Total)\% Processor Time',
            '\Memory\Available MBytes', '\Memory\Pages/sec', '\Memory\Page Reads/sec'
$exec = "docker compose --env-file .env.prod -p booksmart exec -T"
$inv = [Globalization.CultureInfo]::InvariantCulture

foreach ($i in 1..$Iterations) {
    $t = [DateTime]::UtcNow.ToString("HHmmss")
    (Get-Counter -Counter $counters -SampleInterval 2 -MaxSamples 3).CounterSamples |
        ForEach-Object { "{0} {1}" -f $_.Path, $_.CookedValue.ToString("F1", $inv) } |
        Out-File -Encoding ascii "$out\host-$t.txt"
    foreach ($svc in "booksmart-nq", "booksmart-es", "booksmart") {
        cmd /c "$exec $svc python -B - < $here\calib.py > $out\calib-$svc-$t.txt 2>&1"
        cmd /c "$exec $svc python -B - 10 < $here\procprobe.py > $out\probe-$svc-$t.txt 2>&1"
    }
    cmd /c "docker stats --no-stream > $out\stats-$t.txt 2>&1"
    cmd /c "$exec booksmart-nq cat /proc/pressure/cpu > $out\psi-$t.txt 2>&1"
    Start-Sleep -Seconds 10
}
"done: $Iterations rounds in $out"
