<#
Migration rehearsal harness for the booksmart-data sprint (finding
`migration-ddl-untested-against-timescale`).

Spins up a throwaway TimescaleDB container of the PINNED image on port 5439 with
its own ephemeral (scratch) storage, runs `alembic upgrade head` against it, and
asserts against the live database that:
  (a) every 0013/0014 hypertable exists in timescaledb_information.hypertables
  (b) compression + retention policies are present in timescaledb_information.jobs
  (c) the booksmart_data tables all exist
It then exercises `alembic downgrade 0021` + `alembic upgrade head` again to prove
the chain's down/up path is idempotent, and always tears the container down.
The downgrade target is named rather than relative: `-1` unwinds whatever happens
to be head today, which is not the segment the assertions below know about.

Run this in EVERY phase that adds a migration (P1, P5, P6, P11).
Exit code is non-zero on any assertion or step failure.

Usage: powershell -File scripts/test_migrations_timescale.ps1
#>

$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo

$image     = 'timescale/timescaledb:2.26.1-pg16'  # pinned in P1.1 (P0-measured)
$container = 'booksmart_migration_rehearsal'
$hostPort  = 5439
$venvPy    = Join-Path $repo 'venv\Scripts\python.exe'
if (Test-Path $venvPy) { $py = $venvPy } else { $py = 'python' }

$env:DATABASE_URL = "postgresql+asyncpg://postgres:test@localhost:$hostPort/postgres"

# Hypertables owned by migrations 0013 (public) + 0014 (booksmart_data), plus
# 0035's heatmap_columns.
$expectedHypertables = @(
    'public.trades',
    'public.bbo_quotes',
    'public.mbp_snapshots',
    'public.heatmap_columns',   # 0035, beside mbp_snapshots as the model is
    'public.options_trades',
    'public.large_trade_alerts',
    'public.large_trade_followthroughs',
    'public.svi_alerts',
    'public.uoa_events',
    'booksmart_data.options_strike_data'
)

# Every table migration 0014 creates in booksmart_data, plus later head tables.
$expectedBdTables = @(
    'signals', 'staging_signals', 'signal_attempts', 'staging_signal_attempts',
    'staging_specialist_findings', 'staging_fusion_panels', 'staging_market_briefs',
    'market_briefs', 'brief_failures', 'level_reactions', 'options_snapshots',
    'options_strike_data', 'signal_events', 'oi_daily', 'flow_absorption_events',
    'uoa_alerts', 'ingest_loss_events', 'news_items', 'user_settings',
    'staging_mech_directives', 'regime_transitions'
)

function Invoke-Psql([string]$sql) {
    $out = docker exec $container psql -U postgres -d postgres -tA -c $sql
    if ($LASTEXITCODE -ne 0) { throw "psql failed (exit $LASTEXITCODE): $sql" }
    return @($out | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne '' })
}

function Invoke-Alembic([string[]]$alembicArgs) {
    & $py -m alembic @alembicArgs
    if ($LASTEXITCODE -ne 0) { throw "alembic $($alembicArgs -join ' ') failed (exit $LASTEXITCODE)" }
}

function Get-RepoHead {
    # Single source of truth: Alembic's own ScriptDirectory. A literal here is
    # what made this harness go stale one revision at a time.
    # SINGLE quotes around alembic.ini, and this is not a style choice. PowerShell
    # 5.1 strips embedded double quotes when it hands an argument to a native
    # command, so Config("alembic.ini") arrives at python as Config(alembic.ini)
    # and dies on NameError: name 'alembic' is not defined, which reads as a
    # missing package rather than as a quoting fault.
    $src = 'from alembic.config import Config; from alembic.script import ScriptDirectory; ' +
           's = ScriptDirectory.from_config(Config(''alembic.ini'')); h = s.get_heads(); ' +
           'assert len(h) == 1, h; print(h[0]); print(s.get_revision(h[0]).down_revision)'
    $out = @(& $py -c $src)
    if ($LASTEXITCODE -ne 0 -or $out.Count -ne 2) { throw "could not resolve the Alembic head" }
    return @{ Head = $out[0].Trim(); Parent = $out[1].Trim() }
}

function Assert-HeadRevision([string]$expected) {
    $revision = @(Invoke-Psql "SELECT version_num FROM alembic_version;")
    if ($revision[0] -ne $expected) { throw "alembic_version should be $expected, got $($revision[0])" }
}

# Objects created by migration 0015. These must be present at head AND survive
# `downgrade -1` (which now unwinds only 0017), so they double as the "0015 still
# there" assertion after the head migration is rolled back.
function Assert-0015Objects {
    $covIdx = Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='public' AND indexname='uq_data_coverage_natural';"
    if ($covIdx[0] -ne '1') { throw "MISSING unique index uq_data_coverage_natural" }
    $uoaIdx = Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='public' AND indexname='uq_uoa_events_identity';"
    if ($uoaIdx[0] -ne '1') { throw "MISSING unique index uq_uoa_events_identity" }
    $uoaCols = Invoke-Psql "SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name='uoa_events' AND column_name IN ('source_trade_id','event_seq');"
    if ($uoaCols.Count -ne 2) {
        throw "uoa_events MISSING source_trade_id/event_seq (present: $($uoaCols -join ', '))"
    }
}

# Objects created by migration 0016. Now that 0017 is head, these must be present
# at head AND survive `downgrade -1` (which unwinds only 0017), so they double as
# the "0016 still there" assertion after the head migration is rolled back.
# NOTE: single-row Invoke-Psql results are unwrapped to a scalar string on return,
# so multi-character values (e.g. 'YES') must be re-wrapped with @(...) before
# [0]-indexing — otherwise [0] grabs the first character.
function Assert-0016Objects {
    $deltaRet = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_retention' AND hypertable_name='delta_metrics';")
    if ($deltaRet[0] -ne '1') { throw "MISSING delta_metrics retention policy (0016)" }
    $cvdRet = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_retention' AND hypertable_name='session_cvd';")
    if ($cvdRet[0] -ne '1') { throw "MISSING session_cvd retention policy (0016)" }
    $sviRet = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_retention' AND hypertable_name='svi_metrics';")
    if ($sviRet[0] -ne '1') { throw "MISSING svi_metrics retention policy (0016)" }
    # mbp_snapshots retention: 0016 cut 90d -> 14d; 0020 raised it back to 90d.
    $mbpRet = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_retention' AND hypertable_name='mbp_snapshots' AND (config->>'drop_after')::interval = INTERVAL '90 days';")
    if ($mbpRet[0] -ne '1') { throw "mbp_snapshots retention should be 90 days at head (0020)" }
    # trades + minute_bars compression widened 3d -> 14d (DC-11).
    $tradesComp = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_compression' AND hypertable_name='trades' AND (config->>'compress_after')::interval = INTERVAL '14 days';")
    if ($tradesComp[0] -ne '1') { throw "trades compression should be 14 days at head (0016)" }
    $barsComp = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_compression' AND hypertable_name='minute_bars' AND (config->>'compress_after')::interval = INTERVAL '14 days';")
    if ($barsComp[0] -ne '1') { throw "minute_bars compression should be 14 days at head (0016)" }
    $buyNull = @(Invoke-Psql "SELECT is_nullable FROM information_schema.columns WHERE table_schema='public' AND table_name='session_cvd' AND column_name='session_buy_volume';")
    if ($buyNull[0] -ne 'YES') { throw "session_cvd.session_buy_volume should be NULLable at head (0016)" }
    $sellNull = @(Invoke-Psql "SELECT is_nullable FROM information_schema.columns WHERE table_schema='public' AND table_name='session_cvd' AND column_name='session_sell_volume';")
    if ($sellNull[0] -ne 'YES') { throw "session_cvd.session_sell_volume should be NULLable at head (0016)" }
    # Value column renamed session_cvd -> window_cvd (schema-honesty 17A).
    $winCvd = @(Invoke-Psql "SELECT count(*) FROM information_schema.columns WHERE table_schema='public' AND table_name='session_cvd' AND column_name='window_cvd';")
    if ($winCvd[0] -ne '1') { throw "session_cvd value column should be renamed to window_cvd at head (0016)" }
    $oldCvd = @(Invoke-Psql "SELECT count(*) FROM information_schema.columns WHERE table_schema='public' AND table_name='session_cvd' AND column_name='session_cvd';")
    if ($oldCvd[0] -ne '0') { throw "old session_cvd value column should be gone after rename at head (0016)" }
}

# 0017 approved disposals: the legacy public tables are DROPPED and
# hedging_pressure.snapshot_id is gone at head; `downgrade -1` restores them. All
# assertions scope strictly to schema 'public' — booksmart_data.signals (the live
# store, the collision-landmine target) must survive untouched.
$script:Phase11DroppedTables = @(
    'signals', 'signal_updates', 'signal_outcomes', 'rd_performance',
    'liquidity_markers', 'max_liquidity_levels', 'absorption_at_levels',
    'iceberg_evaluation_reports'
)

function Assert-0017Applied {
    foreach ($t in $script:Phase11DroppedTables) {
        $cnt = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='public' AND tablename='$t';")
        if ($cnt[0] -ne '0') { throw "0017 did not drop public.$t" }
    }
    $bd = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='booksmart_data' AND tablename='signals';")
    if ($bd[0] -ne '1') { throw "0017 must NOT drop booksmart_data.signals" }
    $snap = @(Invoke-Psql "SELECT count(*) FROM information_schema.columns WHERE table_schema='public' AND table_name='hedging_pressure' AND column_name='snapshot_id';")
    if ($snap[0] -ne '0') { throw "0017 did not drop hedging_pressure.snapshot_id" }
    $oi = @(Invoke-Psql "SELECT count(*) FROM information_schema.columns WHERE table_schema='public' AND table_name='hedging_pressure' AND column_name='oi_shift_score';")
    if ($oi[0] -ne '1') { throw "0017 must KEEP hedging_pressure.oi_shift_score (decision 15 / D-e)" }
}

function Assert-0017Reverted {
    foreach ($t in $script:Phase11DroppedTables) {
        $cnt = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='public' AND tablename='$t';")
        if ($cnt[0] -ne '1') { throw "downgrade -1 did not restore public.$t (0017)" }
    }
    $snap = @(Invoke-Psql "SELECT count(*) FROM information_schema.columns WHERE table_schema='public' AND table_name='hedging_pressure' AND column_name='snapshot_id';")
    if ($snap[0] -ne '1') { throw "downgrade -1 did not restore hedging_pressure.snapshot_id (0017)" }
}

# 0018 killzone removal: at head the 10 killzone columns + 3 indexes are GONE from
# booksmart_data; `downgrade -1` (which now unwinds 0018, the head migration)
# restores them, so they double as the "0018 rolled back" assertion.
$script:KillzoneCols = @(
    @('signals', 'killzone'), @('staging_signals', 'killzone'),
    @('signal_attempts', 'killzone'), @('signal_attempts', 'killzone_slot_number'),
    @('staging_signal_attempts', 'killzone'), @('staging_signal_attempts', 'killzone_slot_number'),
    @('market_briefs', 'killzone'), @('staging_market_briefs', 'killzone'),
    @('brief_failures', 'killzone'), @('level_reactions', 'killzone')
)
$script:KillzoneIndexes = @(
    'ix_signal_attempts_killzone', 'ix_staging_signal_attempts_killzone', 'ix_brief_failures_killzone'
)

function Assert-0018Applied {
    foreach ($pair in $script:KillzoneCols) {
        $cnt = @(Invoke-Psql "SELECT count(*) FROM information_schema.columns WHERE table_schema='booksmart_data' AND table_name='$($pair[0])' AND column_name='$($pair[1])';")
        if ($cnt[0] -ne '0') { throw "0018 did not drop booksmart_data.$($pair[0]).$($pair[1])" }
    }
    foreach ($ix in $script:KillzoneIndexes) {
        $cnt = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='booksmart_data' AND indexname='$ix';")
        if ($cnt[0] -ne '0') { throw "0018 did not drop index booksmart_data.$ix" }
    }
}

function Assert-0018Reverted {
    foreach ($pair in $script:KillzoneCols) {
        $cnt = @(Invoke-Psql "SELECT count(*) FROM information_schema.columns WHERE table_schema='booksmart_data' AND table_name='$($pair[0])' AND column_name='$($pair[1])';")
        if ($cnt[0] -ne '1') { throw "downgrade -1 did not restore booksmart_data.$($pair[0]).$($pair[1]) (0018)" }
    }
    foreach ($ix in $script:KillzoneIndexes) {
        $cnt = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='booksmart_data' AND indexname='$ix';")
        if ($cnt[0] -ne '1') { throw "downgrade -1 did not restore index booksmart_data.$ix (0018)" }
    }
}

# 0019 drops program_detections. At head it is GONE and survives later rollbacks.
function Assert-0019Applied {
    $cnt = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='public' AND tablename='program_detections';")
    if ($cnt[0] -ne '0') { throw "0019 did not drop public.program_detections" }
}

# 0020: instrument keying + news_items + OD-2 retention. These remain present
# at head and after a 0022-only rollback.
function Assert-0020Applied {
    $mb = @(Invoke-Psql "SELECT is_nullable FROM information_schema.columns WHERE table_schema='booksmart_data' AND table_name='market_briefs' AND column_name='instrument';")
    if ($mb[0] -ne 'NO') { throw "market_briefs.instrument should be NOT NULL at head (0020)" }
    $bf = @(Invoke-Psql "SELECT is_nullable FROM information_schema.columns WHERE table_schema='booksmart_data' AND table_name='brief_failures' AND column_name='instrument';")
    if ($bf[0] -ne 'NO') { throw "brief_failures.instrument should be NOT NULL at head (0020)" }
    $smInstr = @(Invoke-Psql "SELECT count(*) FROM information_schema.key_column_usage WHERE constraint_name='system_metrics_pkey' AND table_name='system_metrics' AND column_name='instrument';")
    if ($smInstr[0] -ne '1') { throw "system_metrics PK should include instrument at head (0020)" }
    $smCols = @(Invoke-Psql "SELECT count(*) FROM information_schema.key_column_usage WHERE constraint_name='system_metrics_pkey' AND table_name='system_metrics';")
    if ($smCols[0] -ne '4') { throw "system_metrics PK should have 4 columns at head (0020)" }
    $news = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='booksmart_data' AND tablename='news_items';")
    if ($news[0] -ne '1') { throw "news_items table should exist at head (0020)" }
    $nk = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='booksmart_data' AND indexname='uq_news_items_natural_key';")
    if ($nk[0] -ne '1') { throw "news_items natural_key unique index should exist at head (0020)" }
    $bbo = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_retention' AND hypertable_name='bbo_quotes' AND (config->>'drop_after')::interval = INTERVAL '90 days';")
    if ($bbo[0] -ne '1') { throw "bbo_quotes retention should be 90 days at head (0020)" }
    $mbp = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_retention' AND hypertable_name='mbp_snapshots' AND (config->>'drop_after')::interval = INTERVAL '90 days';")
    if ($mbp[0] -ne '1') { throw "mbp_snapshots retention should be 90 days at head (0020)" }
    $delta = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_retention' AND hypertable_name='delta_metrics' AND (config->>'drop_after')::interval = INTERVAL '120 days';")
    if ($delta[0] -ne '1') { throw "delta_metrics retention should be 120 days at head (0020)" }
    # trades + options_trades intentionally UNTOUCHED at 730d (OD-2 / OPERATOR-TODO §B).
    $trades = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_retention' AND hypertable_name='trades' AND (config->>'drop_after')::interval = INTERVAL '730 days';")
    if ($trades[0] -ne '1') { throw "trades retention should stay 730 days at head (0020)" }
}

function Assert-0021Applied {
    $settings = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='booksmart_data' AND tablename='user_settings';")
    if ($settings[0] -ne '1') { throw "user_settings table should exist at 0021+" }
}

function Assert-0022Applied {
    # The revision literal that used to open this function is gone (A-D34 part 3).
    # It claimed to be THE HEAD, so it went stale the moment the head moved past
    # 0022 and said nothing while doing it. Everything below is a fact about
    # 0022's objects and is still true at every head after it.
    foreach ($table in @('staging_mech_directives', 'regime_transitions')) {
        $cnt = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='booksmart_data' AND tablename='$table';")
        if ($cnt[0] -ne '1') { throw "$table table should exist at head (0022)" }
    }
    foreach ($table in @('signal_attempts', 'staging_signal_attempts')) {
        $nullable = @(Invoke-Psql "SELECT is_nullable FROM information_schema.columns WHERE table_schema='booksmart_data' AND table_name='$table' AND column_name='decision_json';")
        if ($nullable[0] -ne 'YES') { throw "$table.decision_json should exist and be nullable at head (0022)" }
    }
    foreach ($index in @('ix_bd_regtrans_created_at', 'ix_bd_regtrans_kind')) {
        $cnt = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='booksmart_data' AND indexname='$index';")
        if ($cnt[0] -ne '1') { throw "MISSING regime transition index $index (0022)" }
    }
    $regimeIdentity = @(Invoke-Psql "SELECT identity_generation FROM information_schema.columns WHERE table_schema='booksmart_data' AND table_name='regime_transitions' AND column_name='id';")
    if ($regimeIdentity[0] -ne 'ALWAYS') { throw "regime_transitions.id should be identity ALWAYS (0022)" }
    $mechIdentity = @(Invoke-Psql "SELECT identity_generation FROM information_schema.columns WHERE table_schema='booksmart_data' AND table_name='staging_mech_directives' AND column_name='id';")
    if ($mechIdentity[0] -ne 'BY DEFAULT') { throw "staging_mech_directives.id should be identity BY DEFAULT (0022)" }
}

function Assert-0022Reverted {
    # Revision literal removed (A-D34 part 3); the caller asserts where the
    # database landed with Assert-HeadRevision $revertTo, which is the same fact
    # written once and now adjacent to the downgrade that produces it.
    foreach ($table in @('staging_mech_directives', 'regime_transitions')) {
        $cnt = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='booksmart_data' AND tablename='$table';")
        if ($cnt[0] -ne '0') { throw "downgrade -1 should drop $table (0022)" }
    }
    foreach ($table in @('signal_attempts', 'staging_signal_attempts')) {
        $cnt = @(Invoke-Psql "SELECT count(*) FROM information_schema.columns WHERE table_schema='booksmart_data' AND table_name='$table' AND column_name='decision_json';")
        if ($cnt[0] -ne '0') { throw "downgrade -1 should drop $table.decision_json (0022)" }
    }
    Assert-0021Applied
}

# Objects created by migration 0035: the heatmap column store. The hypertable
# itself is covered by $expectedHypertables at check (a); what is asserted here
# is the pair of policies, which that check says nothing about. A migration that
# created the table without its retention and compression jobs would otherwise
# pass the head-side leg silently.
#
# The exact-interval pattern is Assert-0016Objects'. A count of retention jobs
# alone passes on any interval, and the interval is the whole of A-D30.
function Assert-0035Applied {
    $ret = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_retention' AND hypertable_name='heatmap_columns' AND (config->>'drop_after')::interval = INTERVAL '7 days';")
    if ($ret[0] -ne '1') { throw "heatmap_columns retention should be 7 days at head (0035)" }
    $comp = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE proc_name='policy_compression' AND hypertable_name='heatmap_columns';")
    if ($comp[0] -ne '1') { throw "MISSING heatmap_columns compression policy (0035)" }
}

function Assert-0035Reverted {
    $tbl = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='public' AND tablename='heatmap_columns';")
    if ($tbl[0] -ne '0') { throw "downgrade should drop heatmap_columns (0035)" }
    # BOTH jobs, not just the table. Dropping a hypertable removes its jobs, so a
    # surviving row here means the downgrade dropped something else or nothing.
    $jobs = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.jobs WHERE hypertable_name='heatmap_columns';")
    if ($jobs[0] -ne '0') { throw "downgrade should drop both heatmap_columns policy jobs (0035)" }
}

# Objects rebuilt by migration 0037: minute_bars re-based onto the opening edge.
# 0037 does not add a table, it REPLACES one, so what has to be asserted is that
# the replacement kept every property of the original. The compression policy is
# already covered by Assert-0016Objects, which is exactly why that check is worth
# more here than a new one: it was written for 0016 and it fails if 0037 forgets
# to recreate the policy on the rebuilt table.
#
# The index names are the half a rebuild silently gets wrong. They are global to
# the schema, so if the primary key were added before the old table was renamed
# out of the way, the new table would end up carrying `minute_bars_new_pkey` and
# nothing downstream would notice until a later migration named the old one.
#
# There are THREE of them and only two are written down anywhere. 0010 declares
# the primary key and ix_minute_bars_lookup; create_hypertable then adds a
# default time index named for the table, minute_bars_timestamp_idx, which
# appears in no migration at all. A rebuild written by reading 0010 therefore
# hands over two names and loses the third. Both directions are asserted below:
# the live table must hold the canonical name and the archive must have released
# it. This is what the run of 2026-08-20 caught.
function Assert-0037Applied {
    $hyper = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.hypertables WHERE hypertable_schema='public' AND hypertable_name='minute_bars';")
    if ($hyper[0] -ne '1') { throw "minute_bars should still be a hypertable after the rebuild (0037)" }
    $archive = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='public' AND tablename='minute_bars_pre0037';")
    if ($archive[0] -ne '1') { throw "MISSING minute_bars_pre0037 archive - it is the only rollback (0037)" }
    $pk = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='public' AND tablename='minute_bars' AND indexname='minute_bars_pkey';")
    if ($pk[0] -ne '1') { throw "rebuilt minute_bars lost its canonically named primary key (0037)" }
    $ix = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='public' AND tablename='minute_bars' AND indexname='ix_minute_bars_lookup';")
    if ($ix[0] -ne '1') { throw "rebuilt minute_bars lost ix_minute_bars_lookup (0037)" }
    $stray = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='public' AND indexname LIKE '%minute_bars_new%';")
    if ($stray[0] -ne '0') { throw "rebuilt minute_bars carries an index still named for the scratch table (0037)" }
    $tsIx = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='public' AND tablename='minute_bars' AND indexname='minute_bars_timestamp_idx';")
    if ($tsIx[0] -ne '1') { throw "rebuilt minute_bars lost the implicit hypertable index minute_bars_timestamp_idx (0037)" }
    $tsArch = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='public' AND tablename='minute_bars_pre0037' AND indexname='minute_bars_pre0037_timestamp_idx';")
    if ($tsArch[0] -ne '1') { throw "archive did not release the name minute_bars_timestamp_idx (0037)" }
    $seg = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.compression_settings WHERE hypertable_schema='public' AND hypertable_name='minute_bars' AND attname='instrument' AND segmentby_column_index IS NOT NULL;")
    if ($seg[0] -ne '1') { throw "rebuilt minute_bars lost compress_segmentby='instrument' (0037)" }
}

function Assert-0037Reverted {
    $archive = @(Invoke-Psql "SELECT count(*) FROM pg_tables WHERE schemaname='public' AND tablename='minute_bars_pre0037';")
    if ($archive[0] -ne '0') { throw "downgrade should rename minute_bars_pre0037 back (0037)" }
    $hyper = @(Invoke-Psql "SELECT count(*) FROM timescaledb_information.hypertables WHERE hypertable_schema='public' AND hypertable_name='minute_bars';")
    if ($hyper[0] -ne '1') { throw "downgrade must leave minute_bars in place as a hypertable (0037)" }
    $pk = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='public' AND tablename='minute_bars' AND indexname='minute_bars_pkey';")
    if ($pk[0] -ne '1') { throw "downgrade did not rename the primary key back to minute_bars_pkey (0037)" }
    $ix = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='public' AND tablename='minute_bars' AND indexname='ix_minute_bars_lookup';")
    if ($ix[0] -ne '1') { throw "downgrade did not rename ix_minute_bars_lookup back (0037)" }
    $tsIx = @(Invoke-Psql "SELECT count(*) FROM pg_indexes WHERE schemaname='public' AND tablename='minute_bars' AND indexname='minute_bars_timestamp_idx';")
    if ($tsIx[0] -ne '1') { throw "downgrade did not rename minute_bars_timestamp_idx back (0037)" }
}

# The SQL the seed above and the check below share. Two rows, deliberately
# adjacent minutes, so a copy that dropped one is not hidden by the other.
$seed0037 = "INSERT INTO minute_bars (timestamp, instrument, exchange, open, high, low, close, " +
            "volume, bid_volume, ask_volume, num_trades, source, created_at) VALUES " +
            "('2026-08-19 12:33:00+00','GCZ6','COMEX',1.1,2.2,3.3,4.4,5,6,7,8,'history','2026-08-19 12:34:00+00'), " +
            "('2026-08-19 12:34:00+00','GCZ6','COMEX',9.9,10.1,11.11,12.12,13,14,15,16,'live','2026-08-19 12:35:00+00');"

# 0037 is a DATA migration and every check above it is structural. The outcome
# structure cannot see is a rebuild that lands ZERO rows: the archive would hold
# everything, the live table would be empty, and the hypertable, both index names
# and the compression settings would all still be exactly as Assert-0037Applied
# demands. So the rehearsal seeds two rows while the chain is rolled back below
# 0037, then reads them back here after the re-upgrade has moved them.
function Assert-0037MovedRows {
    $live = @(Invoke-Psql "SELECT to_char(timestamp AT TIME ZONE 'UTC','YYYY-MM-DD HH24:MI:SS') || '|' || close || '|' || source FROM minute_bars WHERE instrument='GCZ6' ORDER BY timestamp;")
    if ($live.Count -ne 2) { throw "0037 copied $($live.Count) of the 2 seeded rows (0037)" }
    if ($live[0] -ne '2026-08-19 12:32:00|4.4000|history') { throw "0037 did not re-base the seeded row and carry its columns across (got: $($live[0])) (0037)" }
    if ($live[1] -ne '2026-08-19 12:33:00|12.1200|live') { throw "0037 did not re-base the second seeded row (got: $($live[1])) (0037)" }
    $archived = @(Invoke-Psql "SELECT to_char(timestamp AT TIME ZONE 'UTC','YYYY-MM-DD HH24:MI:SS') FROM minute_bars_pre0037 WHERE instrument='GCZ6' ORDER BY timestamp;")
    if ($archived.Count -ne 2 -or $archived[0] -ne '2026-08-19 12:33:00') {
        throw "the archive must keep the PRE-shift stamps, the rollback depends on it (got: $($archived -join ', ')) (0037)"
    }
}

# 0049 is a data migration too: a summer and a winter release, each stored late
# the way the old parse stored it, so a fixed four-hour move fails the winter row.
$seed0049 = "INSERT INTO booksmart_data.news_items (kind, natural_key, event_time, title, source, fetched_at, payload) VALUES " +
            "('econ_event','2026-10-02|16:30|USD|non-farm employment change','2026-10-02 16:30:00+00','Non-Farm Employment Change','forexfactory_xml','2026-10-02 12:31:43+00', " +
            "jsonb_build_object('event_date','2026-10-02','event_time','16:30','event_name','Non-Farm Employment Change','country','USD')), " +
            "('econ_event','2026-02-19|18:30|USD|unemployment claims','2026-02-19 18:30:00+00','Unemployment Claims','forexfactory_xml','2026-02-19 13:31:00+00', " +
            "jsonb_build_object('event_date','2026-02-19','event_time','18:30','event_name','Unemployment Claims','country','USD'));"

function Assert-0049MovedRows {
    $moved = @(Invoke-Psql "SELECT natural_key || '|' || to_char(event_time AT TIME ZONE 'UTC','YYYY-MM-DD HH24:MI') || '|' || (payload->>'event_date') || '|' || (payload->>'event_time') FROM booksmart_data.news_items WHERE kind='econ_event' ORDER BY natural_key;")
    if ($moved.Count -ne 2) { throw "0049 left $($moved.Count) of the 2 seeded releases (0049)" }
    if ($moved[0] -ne '2026-02-19|13:30|USD|unemployment claims|2026-02-19 13:30|2026-02-19|13:30') { throw "0049 did not move the winter release five hours (got: $($moved[0])) (0049)" }
    if ($moved[1] -ne '2026-10-02|12:30|USD|non-farm employment change|2026-10-02 12:30|2026-10-02|12:30') { throw "0049 did not move the summer release four hours (got: $($moved[1])) (0049)" }
}

try {
    # Resolved once, from Alembic's own ScriptDirectory, and used by both legs.
    # NOT named $repo: that name is already the repository PATH at the top of
    # this file, and shadowing it here would leave two unrelated things sharing
    # one name in a script that does Join-Path on the other one.
    $chain = Get-RepoHead

    # ── Fresh scratch container of the pinned image ──────────────────────────
    # Native stderr is intentionally NOT redirected: under $ErrorActionPreference
    # 'Stop', PowerShell 5.1 wraps redirected native stderr as a terminating
    # NativeCommandError, so a stale-cleanup miss ("No such container") would
    # otherwise abort the run. A non-zero native exit code alone never throws.
    if (@(docker ps -aq --filter "name=^$container$").Count -gt 0) {
        docker rm -f $container | Out-Null
    }
    docker run -d --name $container -e POSTGRES_PASSWORD=test -p "${hostPort}:5432" $image | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "docker run failed (exit $LASTEXITCODE)" }

    # Wait for readiness.
    $ready = $false
    for ($i = 0; $i -lt 60; $i++) {
        docker exec $container pg_isready -U postgres | Out-Null
        if ($LASTEXITCODE -eq 0) { $ready = $true; break }
        Start-Sleep -Seconds 2
    }
    if (-not $ready) { throw "TimescaleDB container never became ready" }

    # The image provisions the timescaledb extension itself (restarting the
    # container once to load its preload library). Poll until the extension is
    # present so create_hypertable() resolves; do not CREATE it ourselves (that
    # races the init and trips a duplicate-key error).
    $extReady = $false
    for ($i = 0; $i -lt 60; $i++) {
        $cnt = docker exec $container psql -U postgres -d postgres -tA -c "SELECT count(*) FROM pg_extension WHERE extname = 'timescaledb';"
        if ($LASTEXITCODE -eq 0 -and (@($cnt)[0]).Trim() -eq '1') { $extReady = $true; break }
        Start-Sleep -Seconds 2
    }
    if (-not $extReady) { throw "timescaledb extension never became available" }

    # ── Apply the full chain ─────────────────────────────────────────────────
    Invoke-Alembic @('upgrade', 'head')
    Assert-HeadRevision $chain.Head

    # (a) hypertables
    $liveHypertables = Invoke-Psql "SELECT hypertable_schema || '.' || hypertable_name FROM timescaledb_information.hypertables;"
    foreach ($h in $expectedHypertables) {
        if ($liveHypertables -notcontains $h) {
            throw "MISSING hypertable: $h (present: $($liveHypertables -join ', '))"
        }
    }
    Write-Output "OK (a): all $($expectedHypertables.Count) expected hypertables present"

    # (b) compression + retention policy jobs
    $procNames = Invoke-Psql "SELECT proc_name FROM timescaledb_information.jobs;"
    if ($procNames -notcontains 'policy_compression') {
        throw "MISSING compression policy jobs (present procs: $($procNames -join ', '))"
    }
    if ($procNames -notcontains 'policy_retention') {
        throw "MISSING retention policy jobs (present procs: $($procNames -join ', '))"
    }
    Write-Output "OK (b): compression + retention policy jobs present"

    # (c) booksmart_data tables
    $liveBdTables = Invoke-Psql "SELECT tablename FROM pg_tables WHERE schemaname = 'booksmart_data';"
    foreach ($t in $expectedBdTables) {
        if ($liveBdTables -notcontains $t) {
            throw "MISSING booksmart_data table: $t (present: $($liveBdTables -join ', '))"
        }
    }
    Write-Output "OK (c): all $($expectedBdTables.Count) booksmart_data tables present"

    # (d) 0015 objects: data_coverage natural key + uoa_events identity
    Assert-0015Objects
    Write-Output "OK (d): 0015 data_coverage natural key + uoa_events identity present"

    # (e) 0016 objects: firehose retention + session_cvd honesty
    Assert-0016Objects
    Write-Output "OK (e): 0016 firehose retention + mbp 14d + trades/minute_bars 14d compression + session_cvd NULLable columns + window_cvd rename present"

    # (f) 0017 objects: approved disposals applied
    Assert-0017Applied
    Write-Output "OK (f): 0017 approved disposals applied (legacy public tables dropped, hedging_pressure.snapshot_id dropped, oi_shift_score kept)"

    # (g) 0018 objects: killzone columns + indexes dropped
    Assert-0018Applied
    Write-Output "OK (g): 0018 killzone columns + indexes dropped from booksmart_data"

    # (h) 0019 objects: program_detections dropped
    Assert-0019Applied
    Write-Output "OK (h): 0019 program_detections dropped from public"

    # (i) 0020 objects: instrument keying + news_items + OD-2 retention
    Assert-0020Applied
    Write-Output "OK (i): 0020 instrument keying + news_items + retention (bbo/mbp 90d, delta 120d, trades 730d)"

    # (j) 0021 object: user settings
    Assert-0021Applied
    Write-Output "OK (j): 0021 user_settings present"

    # (k) 0022 objects: runtime persistence schema
    Assert-0022Applied
    Write-Output "OK (k): 0022 runtime persistence tables, columns, indexes, and identities present"

    # (l) 0035 objects: the heatmap column store's two policies
    Assert-0035Applied
    Write-Output "OK (l): 0035 heatmap_columns retention (7d) + compression policies present"

    # (m) 0037 objects: minute_bars rebuilt onto the opening edge, archive kept
    Assert-0037Applied
    Write-Output "OK (m): 0037 minute_bars rebuilt (hypertable, canonical index names, segmentby) + minute_bars_pre0037 archive present"

    # ── Idempotence: downgrade to 0021, then re-apply ────────────────────────
    # The segment under test, named on purpose. This is NOT the stale-literal
    # defect returning: 0022 is the revision whose objects Assert-0022Reverted
    # knows about, so the downgrade target and those assertions are one fact
    # written once, and they are now adjacent rather than four hundred lines
    # apart, which is what let them drift.
    $revertTo = '0021'
    Invoke-Alembic @('downgrade', $revertTo)
    Assert-HeadRevision $revertTo
    Assert-0022Reverted  # 0022 rolled back; 0021 user_settings remains
    Assert-0035Reverted  # and so is 0035, which sits above 0022 in the chain
    Assert-0037Reverted  # and 0037, which sits above 0035
    Assert-0020Applied   # 0020 survives the rollback to 0021
    Assert-0019Applied   # 0019 survives the rollback (program_detections still dropped)
    Assert-0018Applied   # 0018 survives the rollback (killzone columns still dropped)
    Assert-0017Applied   # 0017 survives the rollback
    Assert-0016Objects   # 0016 survives the rollback
    Assert-0015Objects   # 0015 survives the rollback
    # Seed 0037's input while the chain is below it. See Assert-0037MovedRows.
    Invoke-Psql $seed0037 | Out-Null
    Invoke-Psql $seed0049 | Out-Null
    Invoke-Alembic @('upgrade', 'head')
    $liveBdTables2 = Invoke-Psql "SELECT tablename FROM pg_tables WHERE schemaname = 'booksmart_data';"
    foreach ($t in $expectedBdTables) {
        if ($liveBdTables2 -notcontains $t) {
            throw "re-upgrade MISSING booksmart_data table: $t"
        }
    }
    Assert-0015Objects
    Assert-0016Objects
    Assert-0017Applied
    Assert-0018Applied
    Assert-0019Applied
    Assert-0020Applied
    Assert-0021Applied
    Assert-0022Applied
    Assert-0035Applied
    Assert-0037Applied
    Assert-0037MovedRows
    Assert-0049MovedRows
    # End by proving where the chain landed, not by proving what it found.
    Assert-HeadRevision $chain.Head
    Write-Output "OK (idempotence): downgrade to $revertTo + upgrade head round-trips cleanly"

    Write-Output "Migration rehearsal PASSED against $image"
}
finally {
    docker rm -f $container | Out-Null
    Remove-Item Env:\DATABASE_URL -ErrorAction SilentlyContinue
}
