param([string]$LogDir = 'C:\booksmart-logs')

# One-shot deploy driver for the 23:00 Scheduled Task (2026-10-08). It runs
# scripts/deploy.ps1 unchanged, plus the deploy-notes BEFORE checks an
# unattended run cannot skip. Output appends to a log: the task runs hidden.

$ErrorActionPreference = 'Continue'
$repo = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repo
if (-not (Test-Path -LiteralPath $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}
$log = Join-Path $LogDir ("deploy-{0}.log" -f (Get-Date -Format 'yyyy-MM-dd-HHmm'))
function Log([string]$line) { Add-Content -LiteralPath $log -Value $line -Encoding utf8 }

Log ("=== scheduled deploy start {0} ===" -f (Get-Date -Format o))
Log ("commit: {0}" -f (git rev-parse HEAD))
Log ("tracked-dirty: {0}" -f ((git status --porcelain --untracked-files=no) -join ' | '))

# docs/deploy-notes.md BEFORE: the resolver is intermittent, a failure it
# causes reads like the memory failure, and any FAIL means do not build.
Clear-DnsClientCache
$dnsBad = @()
foreach ($n in 'registry.npmjs.org','auth.docker.io','production.cloudflare.docker.com','github.com') {
    $ok = 'FAIL'
    try { Resolve-DnsName $n -ErrorAction Stop | Out-Null; $ok = 'OK' } catch {}
    Log "dns: $n -> $ok"
    if ($ok -eq 'FAIL') { $dnsBad += $n }
}
if ($dnsBad.Count -gt 0) {
    Log ("ABORT: DNS FAIL on {0}; nothing touched, remedy is the operator's (deploy-notes BEFORE)." -f ($dnsBad -join ', '))
    exit 3
}

# A -dirty build ships uncommitted code from every path the images copy
# (deploy-notes BEFORE). Dirt on a build path is in-flight work; the notes'
# cheap fix is to wait. Own untracked self excluded: no commit, no abort.
$buildPaths = 'src','scripts','services/rithmic-bridge','config','skills','frontend','alembic','pyproject.toml','Dockerfile','docker-compose.yml','deploy'
$shipRisk = @(git status --porcelain --untracked-files=all -- $buildPaths |
    Where-Object { $_ -notmatch 'deploy_scheduled\.ps1$' })
if ($shipRisk.Count -gt 0) {
    Log 'ABORT: uncommitted code on a build path; wait for the other session to commit (deploy-notes BEFORE):'
    Log ($shipRisk -join ' | ')
    exit 4
}

# CADDY_DOMAIN must come from the shell (Assert-CaddyDomain); take the live
# value off the running caddy edge rather than hardcoding it.
$dom = 'localhost'
$line = (docker inspect booksmart-caddy-1 | ConvertFrom-Json).Config.Env |
    Where-Object { $_ -like 'CADDY_DOMAIN=*' } | Select-Object -First 1
if ($line) { $dom = $line.Substring('CADDY_DOMAIN='.Length) }
$env:CADDY_DOMAIN = $dom
Log "CADDY_DOMAIN=$dom (read off booksmart-caddy-1; fallback localhost)"

$os = Get-CimInstance Win32_OperatingSystem
Log ("memory pre-build: phys free {0:N0}/{1:N0} MB, commit free {2:N0}/{3:N0} MB" -f ($os.FreePhysicalMemory/1KB), ($os.TotalVisibleMemorySize/1KB), ($os.FreeVirtualMemory/1KB), ($os.TotalVirtualMemorySize/1KB))

Log '--- deploy.ps1 begins ---'
cmd /c "powershell -NoProfile -ExecutionPolicy Bypass -File ""$repo\scripts\deploy.ps1"" -Force >> ""$log"" 2>&1"
$rc = $LASTEXITCODE
Log ('--- deploy.ps1 ended with exit code {0} at {1} ---' -f $rc, (Get-Date -Format o))
exit $rc
