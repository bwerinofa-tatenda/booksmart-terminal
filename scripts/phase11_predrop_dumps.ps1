param(
    [string]$Project = "booksmart",
    [string]$EnvFile = ".env.prod",
    [string]$OptionsDbPath = "D:\booksmart-data\options.db"
)

# -----------------------------------------------------------------------------
# Phase 11 pre-drop archival + one-time prune (sprint plan Phase 11, decision 12).
#
# OPERATOR / EXECUTION-TIME script — run ONCE against the LIVE prod DB, during the
# cutover window, BEFORE `alembic upgrade head` applies migration 0017 (which drops
# these tables). It touches real data, so it is intentionally NOT run during the
# build (the sprint's global rule bars live/prod data access outside sanctioned
# steps); the build verifies the schema drops via the migration rehearsal harness.
#
# What it does:
#   1. AG-2/3/4/9  pg_dump each dormant legacy public table -> gzip archive; a
#      non-empty archive is asserted before the operator proceeds to the migration.
#   1b. AG-5       pg_dump public.hedging_pressure -> gzip archive before 0017 drops
#      its snapshot_id column (the table itself stays); same non-empty assertion.
#   2. AG-6        archive (COPY) the aged booksmart_data.options_strike_data slice
#      older than RETENTION_OPTIONS_STRIKE_DAYS, then one-time DELETE that slice.
#      Ongoing lifetime is P6's retention reconcile; this is the initial cleanup of
#      the rows the P3 ETL migrated in bulk.
#   3. AG-1        Compress-Archive the live options.db* into BACKUP_DIR and print
#      the SHA256. The live file is NOT deleted here — deletion is the +30d operator
#      follow-up (decision 11).
#
# Plain PowerShell 5.1: no `$ErrorActionPreference='Stop'` (native stderr would
# throw); explicit exit-code checks instead. Like pg_backup.ps1, pg_dump/psql + gzip
# run INSIDE the container (the Windows host has no gzip) and `cmd /c` performs the
# byte-faithful `>` redirect (PowerShell `>` re-encodes binary). AG-6 pins the
# retention boundary ONCE as a Unix epoch and passes it as a bare numeric to
# to_timestamp() in BOTH the COPY archive and the DELETE, so the two target the
# identical row set and no quoted literal has to survive the PS -> cmd -> sh boundary.
# -----------------------------------------------------------------------------

$BackupDir = $env:BACKUP_DIR
if (-not $BackupDir) { $BackupDir = "C:\booksmart-backups" }
if (-not (Test-Path -LiteralPath $BackupDir)) {
    New-Item -ItemType Directory -Path $BackupDir -Force | Out-Null
}

$strikeDays = 90
if ($env:RETENTION_OPTIONS_STRIKE_DAYS) {
    $parsed = 0
    if ([int]::TryParse($env:RETENTION_OPTIONS_STRIKE_DAYS, [ref]$parsed) -and $parsed -gt 0) {
        $strikeDays = $parsed
    }
}

# `docker compose` must resolve the project / --env-file relative to the repo root.
$repo = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repo

$stamp = Get-Date -Format "yyyyMMdd_HHmm"

# Legacy public tables dropped by migration 0017 (AG-2/3/4/9). booksmart_data.signals
# is the live store and is NOT in this list — only public-schema legacy tables.
$dropTables = @(
    "signals", "signal_updates", "signal_outcomes", "rd_performance",
    "liquidity_markers", "max_liquidity_levels", "absorption_at_levels",
    "iceberg_evaluation_reports"
)

function Invoke-GzDump {
    param([string]$Inner, [string]$OutFile)
    # gzip runs container-side; cmd does the binary-faithful `>` (see header). The
    # `|` lives inside the sh -c double-quotes so cmd treats it as literal. pipefail
    # propagates a pg_dump/psql failure (not just gzip's) out to $LASTEXITCODE.
    $cmdLine = "docker compose --env-file $EnvFile -p $Project exec -T timescaledb " +
               "sh -c ""$Inner"" > ""$OutFile"""
    cmd /c $cmdLine
    $exit = $LASTEXITCODE
    if ($exit -ne 0) {
        Write-Host "ERROR: dump pipeline failed (exit $exit) - discarding partial output: $OutFile"
        Remove-Item -LiteralPath $OutFile -Force -ErrorAction SilentlyContinue
        exit 1
    }
    if (-not (Test-Path -LiteralPath $OutFile)) {
        Write-Host "ERROR: dump file was not created: $OutFile"
        exit 1
    }
    $size = (Get-Item -LiteralPath $OutFile).Length
    # An empty-input gzip stream is ~20 bytes; a real pg_dump/COPY archive is larger.
    if ($size -le 30) {
        Write-Host "ERROR: dump is empty ($size bytes) - archive failed: $OutFile"
        Remove-Item -LiteralPath $OutFile -Force -ErrorAction SilentlyContinue
        exit 1
    }
    Write-Host "  archived: $OutFile ($size bytes)"
}

# -- 1. AG-2/3/4/9: per-table pre-drop archives -------------------------------
Write-Host "Phase 11 pre-drop archives (AG-2/3/4/9):"
foreach ($t in $dropTables) {
    $outFile = Join-Path $BackupDir "predrop_${t}_$stamp.sql.gz"
    $inner = "set -o pipefail; pg_dump -U booksmart -d booksmart -t public.$t | gzip"
    Invoke-GzDump -Inner $inner -OutFile $outFile
}

# -- 1b. AG-5: pre-drop archive of public.hedging_pressure --------------------
# 0017 drops only this table's snapshot_id column (the table itself stays and P9
# keeps writing oi_shift_score). Full-table pg_dump so the discarded column's
# values stay recoverable; the same non-empty assertion as the table archives
# above means the operator cannot reach the migration without a good archive.
Write-Host "Phase 11 pre-drop archive (AG-5 hedging_pressure.snapshot_id):"
$hpOut = Join-Path $BackupDir "predrop_hedging_pressure_$stamp.sql.gz"
$hpInner = "set -o pipefail; pg_dump -U booksmart -d booksmart -t public.hedging_pressure | gzip"
Invoke-GzDump -Inner $hpInner -OutFile $hpOut

# -- 2. AG-6: archive then prune the aged options_strike_data slice -----------
Write-Host "Phase 11 AG-6: options_strike_data rows older than $strikeDays day(s):"

# Pin the retention boundary ONCE (as a Unix epoch) so the COPY archive and the
# DELETE operate on the identical row set. Evaluating now() separately in each
# command could let a row cross the boundary between them and be pruned un-archived.
$cutoffSql = "SELECT floor(extract(epoch FROM (now() - make_interval(days => $strikeDays))))::bigint;"
$cutoffEpoch = docker compose --env-file $EnvFile -p $Project exec -T timescaledb `
    psql -U booksmart -d booksmart -Atc $cutoffSql
$cutoffExit = $LASTEXITCODE
$cutoffEpoch = ("$cutoffEpoch").Trim()
$epochVal = 0.0
if ($cutoffExit -ne 0 -or -not [double]::TryParse($cutoffEpoch, [ref]$epochVal)) {
    Write-Host "ERROR: could not compute AG-6 retention cutoff (exit $cutoffExit): '$cutoffEpoch'"
    exit 1
}

$strikeOut = Join-Path $BackupDir "predrop_strike_history_$stamp.sql.gz"
$copyInner = "set -o pipefail; psql -U booksmart -d booksmart -Atc " +
             "'COPY (SELECT * FROM booksmart_data.options_strike_data " +
             "WHERE fetched_at < to_timestamp($cutoffEpoch)) TO STDOUT' | gzip"
Invoke-GzDump -Inner $copyInner -OutFile $strikeOut

# Aged slice is safely archived above; now the one-time prune at the SAME cutoff.
$delSql = "DELETE FROM booksmart_data.options_strike_data " +
          "WHERE fetched_at < to_timestamp($cutoffEpoch);"
$delOut = docker compose --env-file $EnvFile -p $Project exec -T timescaledb `
    psql -U booksmart -d booksmart -Atc $delSql
$delExit = $LASTEXITCODE
if ($delExit -ne 0) {
    Write-Host "ERROR: options_strike_data prune failed (exit $delExit)"
    exit 1
}
Write-Host "  pruned: $delOut"

# -- 3. AG-1: freeze-archive the live options.db* (do NOT delete the live file) -
Write-Host "Phase 11 AG-1: options.db archive:"
$dbDir = Split-Path -Parent $OptionsDbPath
$dbLeaf = Split-Path -Leaf $OptionsDbPath
$dbFiles = @()
if (Test-Path -LiteralPath $dbDir) {
    $dbFiles = @(Get-ChildItem -LiteralPath $dbDir -Filter "$dbLeaf*" -File)
}
if ($dbFiles.Count -eq 0) {
    Write-Host "ERROR: no options.db* files found under $dbDir (set -OptionsDbPath)"
    exit 1
}
$zipFile = Join-Path $BackupDir "options-db-final-$stamp.zip"
Compress-Archive -Path ($dbFiles | ForEach-Object { $_.FullName }) -DestinationPath $zipFile -Force
if (-not (Test-Path -LiteralPath $zipFile)) {
    Write-Host "ERROR: options.db archive was not created: $zipFile"
    exit 1
}
$sha = (Get-FileHash -LiteralPath $zipFile -Algorithm SHA256).Hash
$zipSize = (Get-Item -LiteralPath $zipFile).Length
Write-Host "  archived: $zipFile ($zipSize bytes)"
Write-Host "  SHA256:   $sha"
Write-Host "  (live options.db* left in place - deletion is the +30d operator follow-up)"

Write-Host ""
Write-Host "Phase 11 archival complete. Next operator step: alembic upgrade head (applies 0017)."
exit 0
