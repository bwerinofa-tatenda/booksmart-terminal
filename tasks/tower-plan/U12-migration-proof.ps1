# U12's migration proof: alembic applies and reverses 0048 through alembic/env.py, as the
# deploy does, on a throwaway database of the pinned Timescale image stamped at 0047.
# powershell -NoProfile -File tasks/tower-plan/U12-migration-proof.ps1 -Root <worktree>
param([Parameter(Mandatory = $true)][string]$Root)

$image = 'timescale/timescaledb:2.26.1-pg16'
$name = 'u12-proof-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
$objects = "SELECT count(*) FROM pg_class WHERE relname IN ('monitoring_alerts', 'monitoring_alerts_pkey', 'monitoring_alerts_id_seq', 'ix_monitoring_alerts_lookup');"

function Run([string]$label, [string]$cmdline, [string[]]$want) {
  $out = @(cmd /c "$cmdline 2>&1")
  $code = $LASTEXITCODE
  foreach ($line in $out) { Write-Host "$label | $line" }
  if ($code -ne 0) { throw "$label exited $code" }
  if ($null -ne $want -and ($out -join "`n") -ne ($want -join "`n")) {
    throw "$label printed other lines than: $($want -join ' / ')"
  }
}

function Sql([string]$label, [string]$query, [string[]]$want) {
  Run $label "docker exec $name psql -U postgres -v ON_ERROR_STOP=1 -At -c ""$query""" $want
}

function Alembic([string]$label, [string]$arguments, [string[]]$want) {
  Push-Location $Root
  try { Run $label "python -m alembic $arguments" $want } finally { Pop-Location }
}

$started = $false
$failed = $false
$sw = [Diagnostics.Stopwatch]::StartNew()
try {
  Run 'start' "docker run --rm -d --name $name -e POSTGRES_PASSWORD=proof -p 127.0.0.1::5432 $image"
  $started = $true
  $ready = $false
  foreach ($i in 1..120) {
    # TCP, because the image's init server answers on the socket and then restarts.
    cmd /c "docker exec $name pg_isready -h 127.0.0.1 -U postgres >nul 2>&1"
    if ($LASTEXITCODE -eq 0) { $ready = $true; break }
    Start-Sleep -Milliseconds 500
  }
  if (-not $ready) { throw 'the database never accepted a TCP connection' }
  $port = (@(docker port $name 5432/tcp)[0] -split ':')[-1]
  Sql 'stamp' "CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL PRIMARY KEY); INSERT INTO alembic_version VALUES ('0047');"
  $env:DATABASE_URL = "postgresql+asyncpg://postgres:proof@127.0.0.1:$port/postgres"
  $env:PYTHONPATH = 'src'
  Alembic 'upgrade' 'upgrade head'
  Alembic 'current' 'current' @('0048 (head)')
  Sql 'columns' "SELECT column_name || ' ' || data_type || ' ' || is_nullable FROM information_schema.columns WHERE table_name = 'monitoring_alerts' ORDER BY ordinal_position;" @(
    'id bigint NO', 'at timestamp with time zone NO', 'instrument text NO', 'severity text NO',
    'rule text NO', 'value double precision YES', 'message text NO')
  Sql 'indexes' "SELECT indexdef FROM pg_indexes WHERE tablename = 'monitoring_alerts' ORDER BY indexname;" @(
    'CREATE INDEX ix_monitoring_alerts_lookup ON public.monitoring_alerts USING btree (instrument, at)',
    'CREATE UNIQUE INDEX monitoring_alerts_pkey ON public.monitoring_alerts USING btree (id)')
  Sql 'insert' "INSERT INTO monitoring_alerts (at, instrument, severity, rule, value, message) VALUES (now(), 'GC', 'INFO', 'indicator.reset', NULL, 'proof row') RETURNING id;" @('1', 'INSERT 0 1')
  Sql 'objects' $objects @('4')
  Alembic 'downgrade' 'downgrade 0047'
  Sql 'objects' $objects @('0')
  Sql 'version' 'SELECT version_num FROM alembic_version;' @('0047')
} catch {
  Write-Host "PROOF failed: $($_.Exception.Message)"
  $failed = $true
} finally {
  if ($started) { cmd /c "docker stop $name >nul 2>&1" }
}
if ($failed) { exit 1 }
Write-Host "PROOF ok ms=$($sw.ElapsedMilliseconds)"
