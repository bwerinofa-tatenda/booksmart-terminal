param(
    [string]$Project = "booksmart",
    [string]$EnvFile = ".env.prod"
)

# -----------------------------------------------------------------------------
# Nightly logical backup of the booksmart TimescaleDB (sprint plan Phase 6.3,
# finding `no-backup-story` / C-12).
#
# Dumps schema `booksmart_data` (app-state + new event tables) and schema
# `public` MINUS the raw firehose hypertables (trades/bbo/mbp/options_trades/
# delta_metrics/session_cvd/svi_metrics/minute_bars - reconstructible from the
# live feed + backfill, and far too large to gzip nightly). The dump is
# gzip-compressed into $env:BACKUP_DIR and files older than
# $env:BACKUP_RETENTION_DAYS (default 7) are pruned. Empty output = failure.
#
# Plain PowerShell 5.1: no `$ErrorActionPreference='Stop'` (native stderr would
# throw); explicit exit-code checks instead. Two Windows realities shape how the
# pipeline runs (vs the plan's bare `pg_dump | gzip > file`):
#   * gzip is not on the Windows host PATH, so `pg_dump | gzip` is executed
#     INSIDE the container via `sh -c` (the image ships gzip); the host only
#     receives the finished gzip stream.
#   * PowerShell 5.1 re-encodes a native command's stdout as text when it
#     captures it with `>`, corrupting binary - so the container stream is
#     redirected to the .gz via `cmd /c`, whose `>` is byte-faithful.
#
# Canonical dump command (Phase 6.3; gzip runs container-side, cmd does the `>`).
# `set -o pipefail` makes a pg_dump failure (not just gzip's exit) set the pipeline
# status, which propagates out through docker/cmd to $LASTEXITCODE (checked below):
#   docker compose exec -T timescaledb sh -c "set -o pipefail; pg_dump -U booksmart -d booksmart \
#     -n booksmart_data -n public \
#     -T public.trades -T public.bbo_quotes -T public.mbp_snapshots \
#     -T public.options_trades -T public.delta_metrics -T public.session_cvd \
#     -T public.svi_metrics -T public.minute_bars | gzip" > $BACKUP_DIR\booksmart_<ts>.sql.gz
#
# Scheduled-task registration (operator step - run once, elevated). The repo path
# contains spaces, so the -File argument is wrapped in doubled inner quotes ("")
# else Task Scheduler would pass "C:\Users\Tatenda" as the script path:
#   schtasks /Create /SC DAILY /ST 03:17 /TN BookSmartPgBackup ^
#     /TR "powershell -NoProfile -File ""C:\Users\Tatenda Bwerinofa\Projects\booksmart\scripts\pg_backup.ps1"""
#
# -- Restore runbook (10 lines) -----------------------------------------------
# 1. Pick the dump:   $f = "$env:BACKUP_DIR\booksmart_YYYYMMDD_HHMM.sql.gz"
# 2. Ensure the target stack is up: docker compose -p booksmart up -d timescaledb
# 3. (Optional) create a clean DB: docker compose -p booksmart exec -T timescaledb \
#        psql -U booksmart -d postgres -c "CREATE DATABASE booksmart_restore;"
# 4. Stream the gz straight into psql (binary-safe via cmd):
#        cmd /c "gzip -dc `"$f`" | docker compose -p booksmart exec -T timescaledb psql -U booksmart -d booksmart"
# 5. The dump has CREATE SCHEMA/TABLE + COPY data for booksmart_data + non-raw public.
# 6. Raw hypertables (trades/bbo/mbp/...) are intentionally NOT in the dump - refill
#    them from the live feed + `scripts/backfill_minute_bars.py` after restore.
# 7. Verify: psql -U booksmart -d booksmart -c "\dt booksmart_data.*"
# 8. Re-point the app at the restored DB (DATABASE_URL) and boot supervised.
# 9. Confirm alembic head matches: docker compose -p booksmart run --rm booksmart alembic current
# 10. Keep the gz until the restore is validated; then let normal pruning reclaim it.
# -----------------------------------------------------------------------------

$BackupDir = $env:BACKUP_DIR
if (-not $BackupDir) { $BackupDir = "C:\booksmart-backups" }

$RetentionDays = 7
if ($env:BACKUP_RETENTION_DAYS) {
    $parsed = 0
    if ([int]::TryParse($env:BACKUP_RETENTION_DAYS, [ref]$parsed) -and $parsed -gt 0) {
        $RetentionDays = $parsed
    }
}

if (-not (Test-Path -LiteralPath $BackupDir)) {
    New-Item -ItemType Directory -Path $BackupDir -Force | Out-Null
}

$stamp = Get-Date -Format "yyyyMMdd_HHmm"
$outFile = Join-Path $BackupDir "booksmart_$stamp.sql.gz"

# pg_dump + gzip both run inside the container (host has no gzip); cmd does the
# binary-faithful redirect (see header note). The `|` lives inside the sh -c
# double-quotes, so cmd treats it as a literal and does not split the pipeline.
# `set -o pipefail` (busybox ash supports it) makes a pg_dump failure - not just
# gzip's status - become the pipeline exit code, so a broken dump that still
# emits a >1 KB partial gzip is caught by the $LASTEXITCODE check below.
$inner = "set -o pipefail; " +
         "pg_dump -U booksmart -d booksmart -n booksmart_data -n public " +
         "-T public.trades -T public.bbo_quotes -T public.mbp_snapshots " +
         "-T public.options_trades -T public.delta_metrics -T public.session_cvd " +
         "-T public.svi_metrics -T public.minute_bars | gzip"
# Task Scheduler launches this script from an arbitrary working directory, so
# `docker compose` would not find the compose project / --env-file there. Anchor
# to the repo root (parent of scripts\) before invoking Compose so the project
# and $EnvFile resolve exactly as they do in a manual in-repo run. $outFile is an
# absolute path, so the redirect target is unaffected by the location change.
$repo = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repo
$cmdLine = "docker compose --env-file $EnvFile -p $Project exec -T timescaledb " +
           "sh -c ""$inner"" > ""$outFile"""
cmd /c $cmdLine
$dumpExit = $LASTEXITCODE

# pipefail carries a pg_dump failure through docker/cmd to $LASTEXITCODE. A
# non-zero exit means the dump broke mid-stream - discard the (possibly >1 KB)
# partial gzip and fail loudly rather than reporting a false "Backup OK".
if ($dumpExit -ne 0) {
    Write-Host "ERROR: dump pipeline failed (exit $dumpExit) - discarding partial output: $outFile"
    Remove-Item -LiteralPath $outFile -Force -ErrorAction SilentlyContinue
    exit 1
}

if (-not (Test-Path -LiteralPath $outFile)) {
    Write-Host "ERROR: backup file was not created: $outFile"
    exit 1
}

$size = (Get-Item -LiteralPath $outFile).Length
# An empty-input gzip stream is ~20-30 bytes; a real dump is far larger. Treat a
# tiny file as a failed dump (empty output), delete it, and fail loudly.
if ($size -lt 1024) {
    Write-Host "ERROR: backup is empty/too small ($size bytes) - dump likely failed: $outFile"
    Remove-Item -LiteralPath $outFile -Force -ErrorAction SilentlyContinue
    exit 1
}

Write-Host "Backup OK: $outFile ($([math]::Round($size / 1MB, 2)) MB)"

# -- Prune old backups --------------------------------------------------------
$cutoff = (Get-Date).AddDays(-$RetentionDays)
$pruned = 0
Get-ChildItem -LiteralPath $BackupDir -Filter "booksmart_*.sql.gz" -File |
    Where-Object { $_.LastWriteTime -lt $cutoff } |
    ForEach-Object {
        Remove-Item -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue
        $pruned++
    }
Write-Host "Pruned $pruned backup(s) older than $RetentionDays day(s)."
exit 0
