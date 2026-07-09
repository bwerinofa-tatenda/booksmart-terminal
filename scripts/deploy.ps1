param([switch]$Rollback, [switch]$Force, [switch]$SkipAIRoutePreflight)

# Prod deploy for the 'booksmart' compose stack with image-tag rollback.
# Plain PowerShell 5.1. No $ErrorActionPreference = "Stop": under PS 5.1 that
# makes native stderr (docker/git write progress to stderr) throw, so instead
# every docker/git call is followed by an explicit $LASTEXITCODE check.

$Project = "booksmart"
$EnvFile = ".env.prod"

# Only the three application services are tagged/rolled back here. The infra
# services (nats, timescaledb) use pinned upstream images and are left alone.
$Services = @(
    @{ Container = "booksmart-booksmart-1";       Repo = "booksmart-booksmart" },
    @{ Container = "booksmart-watchdog-1";         Repo = "booksmart-watchdog" },
    @{ Container = "booksmart-rithmic-bridge-1";   Repo = "booksmart-rithmic-bridge" }
)

function Assert-Docker {
    docker info | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Docker is not running."
        exit 1
    }
}

function Read-EnvFile {
    param([string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        Write-Host "ERROR: env file '$Path' not found."
        exit 1
    }

    $values = @{}
    foreach ($line in Get-Content -LiteralPath $Path) {
        $trimmed = $line.Trim()
        if (-not $trimmed -or $trimmed.StartsWith("#")) {
            continue
        }

        $idx = $trimmed.IndexOf("=")
        if ($idx -lt 1) {
            continue
        }

        $key = $trimmed.Substring(0, $idx).Trim()
        $value = $trimmed.Substring($idx + 1).Trim()
        if ($value.Length -ge 2) {
            $first = $value.Substring(0, 1)
            $last = $value.Substring($value.Length - 1, 1)
            if (($first -eq '"' -and $last -eq '"') -or ($first -eq "'" -and $last -eq "'")) {
                $value = $value.Substring(1, $value.Length - 2)
            }
        }
        $values[$key] = $value
    }

    return $values
}

function Require-EnvNotContains {
    param($Values, [string]$Key, [string]$Forbidden)

    $actual = [string]$Values[$Key]
    if ($actual -like "*$Forbidden*") {
        Write-Host "ERROR: $Key must not contain '$Forbidden' in $EnvFile (actual '$actual')."
        exit 1
    }
}

function Require-EnvNonEmpty {
    param($Values, [string]$Key)

    if (-not $Values.ContainsKey($Key) -or -not ([string]$Values[$Key]).Trim()) {
        Write-Host "ERROR: $EnvFile must set $Key before deploy."
        exit 1
    }
}

function Assert-ProdAIRoute {
    if ($SkipAIRoutePreflight) {
        Write-Host "WARNING: skipping AI route preflight because -SkipAIRoutePreflight was passed."
        return
    }

    Write-Host "AI route preflight: validating $EnvFile ..."
    $values = Read-EnvFile $EnvFile

    Require-EnvNonEmpty $values "DEEPSEEK_API_KEY"
    Require-EnvNonEmpty $values "ALIBABA_API_KEY"
    Require-EnvNonEmpty $values "ALIBABA_BASE_URL"
    Require-EnvNonEmpty $values "OPENROUTER_API_KEY"

    # Cost guardrail (2026-06-25 runaway-bill incident): the micro stage runs every
    # minute, so the most-expensive model (qwen3.7-max) must never sit on its primary
    # or fallback path. Assert its ABSENCE rather than pinning the whole AI route to
    # exact provider/model/reasoning strings — that exact-match mirror duplicated
    # config.py + .env.prod and hard-blocked every deploy on any benign model change.
    # Route selection is owned by config.py defaults + .env.prod; a bad slug is caught
    # at runtime by the app's AI-route probe and the health-gate auto-rollback below.
    Require-EnvNotContains $values "AI_MICRO_MODEL" "qwen3.7-max"
    Require-EnvNotContains $values "AI_MICRO_FALLBACK_MODELS" "qwen3.7-max"

    Write-Host "AI route preflight PASSED."
}

function Wait-TimescaleReady {
    param([int]$TimeoutSeconds = 120)

    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        docker compose --env-file $EnvFile -p $Project exec -T timescaledb pg_isready -U booksmart -d booksmart | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "Infrastructure gate PASSED (TimescaleDB accepting connections)."
            return
        }
        Start-Sleep -Seconds 2
    }

    Write-Host "ERROR: TimescaleDB did not become ready within $TimeoutSeconds seconds."
    docker compose --env-file $EnvFile -p $Project logs --tail 80 timescaledb
    exit 1
}

function Ensure-DeployInfrastructure {
    Write-Host ""
    Write-Host "Infrastructure gate: ensuring TimescaleDB and NATS are running ..."
    docker compose --env-file $EnvFile -p $Project up -d timescaledb nats
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: failed to start deploy infrastructure services."
        exit 1
    }
    Wait-TimescaleReady
}

function Test-CrashLoop {
    # Watch the given containers for a window and return $true if any looks like it is
    # crash-looping or down. A single transient inspect failure is skipped (counts as
    # neither healthy nor crashed); a container we never get one clean reading for is
    # treated as UNVERIFIED => unsafe (returns $true) so an empty/failed inspect never
    # reads as healthy. 'up -d' resets RestartCount to 0 for a healthy boot; a loop
    # drives it up. The default window (~75s of sampling) is long enough that a slow
    # crasher accumulates RestartCount >= RestartThreshold before a PASS.
    param(
        [string[]]$Containers,
        [int]$Samples = 15,
        [int]$IntervalSeconds = 5,
        [int]$RestartThreshold = 2
    )

    $sawGood = @{}
    foreach ($c in $Containers) { $sawGood[$c] = $false }

    for ($i = 0; $i -lt $Samples; $i++) {
        Start-Sleep -Seconds $IntervalSeconds
        foreach ($c in $Containers) {
            $info = docker inspect $c --format "{{.RestartCount}}|{{.State.Status}}"
            if ($LASTEXITCODE -ne 0 -or -not $info) {
                continue
            }
            $parts = $info -split '\|', 2
            $rc = $parts[0]
            $status = $parts[1]
            if (-not $rc -or -not $status) {
                continue
            }
            $sawGood[$c] = $true
            if ([int]$rc -ge $RestartThreshold -or $status -eq "exited" -or $status -eq "restarting" -or $status -eq "dead") {
                Write-Host "  crash-loop signal: $c (RestartCount=$rc, status=$status)"
                return $true
            }
        }
    }

    foreach ($c in $Containers) {
        if (-not $sawGood[$c]) {
            Write-Host "  health unverified: never got a clean inspect for $c"
            return $true
        }
    }
    return $false
}

if ($Rollback) {
    Assert-Docker

    # All three rollback images must exist before any retagging, so a partial
    # set never leaves :latest half-reverted.
    foreach ($svc in $Services) {
        docker image inspect "$($svc.Repo):rollback" | Out-Null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "ERROR: no rollback image for $($svc.Repo) - cannot roll back."
            exit 1
        }
    }

    foreach ($svc in $Services) {
        docker tag "$($svc.Repo):rollback" "$($svc.Repo):latest"
        if ($LASTEXITCODE -ne 0) {
            Write-Host "ERROR: failed to retag $($svc.Repo):rollback -> :latest. Aborting."
            exit 1
        }
    }

    docker compose --env-file $EnvFile -p $Project up -d
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: 'compose up -d' failed during rollback."
        exit 1
    }

    docker compose --env-file $EnvFile -p $Project ps
    Write-Host ""
    Write-Host "Rolled back to the previous :rollback images."
    Write-Host "The bad build still exists under its :<shortsha> tag (see: docker images <Repo>)."
    exit 0
}

# --- DEPLOY PATH ---
Assert-ProdAIRoute
Assert-Docker

$sha = git rev-parse --short HEAD
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: 'git rev-parse --short HEAD' failed. Aborting."
    exit 1
}

# Dirty-tree gate (tracked files only). A dirty tree means the built image
# would not correspond to any clean commit. Non-interactive: no Read-Host.
$dirty = git status --porcelain --untracked-files=no
if ($dirty -and -not $Force) {
    Write-Host $dirty
    Write-Host "ERROR: tracked working tree is dirty - the built image will not match a clean commit. Commit first or re-run with -Force."
    exit 1
}
if ($dirty) {
    Write-Host "WARNING: WORKING TREE IS DIRTY AND -Force WAS PASSED."
    Write-Host "WARNING: the built image will NOT match commit $sha. Continuing anyway."
}

# Reaching here with a dirty tree already implies -Force (the gate above exits
# otherwise). A force-deployed dirty image does not correspond to commit $sha, so pin
# it under :$sha-dirty rather than overwriting/falsifying the clean per-commit tag.
$imageTag = $sha
if ($dirty) { $imageTag = "$sha-dirty" }

# Snapshot :rollback from the RUNNING containers BEFORE building.
# Safety contract: 'compose build' retags :latest per-service as each finishes,
# so a failed build can leave a mixed :latest set. Because :rollback is captured
# from the running containers here and no 'up' has run yet, a failed build can
# never half-deploy - the live containers keep running their old images and
# :rollback already points at them.
foreach ($svc in $Services) {
    $img = docker inspect $svc.Container --format "{{.Image}}"
    if ($LASTEXITCODE -eq 0 -and $img) {
        docker tag $img "$($svc.Repo):rollback" | Out-Null
    }
    else {
        docker image inspect "$($svc.Repo):latest" | Out-Null
        if ($LASTEXITCODE -eq 0) {
            docker tag "$($svc.Repo):latest" "$($svc.Repo):rollback" | Out-Null
            Write-Host "Note: $($svc.Container) not running; snapshotted :rollback from $($svc.Repo):latest instead."
        }
        else {
            Write-Host "no prior image for $($svc.Repo); skipping rollback snapshot (first deploy)"
        }
    }
}

docker compose --env-file $EnvFile -p $Project build
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: build failed - running containers untouched, rollback tags intact."
    exit 1
}

# Pin this build under its commit sha so a superseded build is still recoverable.
# ($imageTag carries a -dirty suffix for a force-deployed dirty tree so it never
# overwrites the clean :$sha recovery image with unreconstructable code.)
foreach ($svc in $Services) {
    docker tag "$($svc.Repo):latest" "$($svc.Repo):$imageTag" | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "WARNING: failed to tag $($svc.Repo):latest -> :$imageTag (non-fatal)."
    }
}

# --- DB MIGRATION GATE -------------------------------------------------------
# Root cause of the 2026-06-15 crash-loop: a new image was deployed while the
# DB stayed on an older alembic revision, so the app crash-looped 96x. Fix it
# by migrating the DB to head with the FRESHLY-BUILT image BEFORE the live app
# is restarted. The running containers are still on the previous image at this
# point, so a failed migration aborts the deploy with nothing restarted
# (rollback tags intact, no crash-loop). The run uses --no-deps so Compose does
# not recreate infra/bridge containers before the app deploy. alembic/env.py
# overrides the URL from the service's DATABASE_URL env, so this targets the
# prod timescaledb (not the localhost default in alembic.ini). Assumes
# migrations are backward-compatible (additive) so the still-running old code
# tolerates the new schema briefly.
Ensure-DeployInfrastructure
Write-Host ""
# Informational only (non-fatal): the 'alembic upgrade head' below aborts on the same
# unreachable/unreadable DB with the live app still untouched, so a separate fatal
# 'current' gate was redundant. Kept purely for the revision readout in the deploy log.
Write-Host "Migration gate: current DB revision (informational) ..."
$curRev = (docker compose --env-file $EnvFile -p $Project run --rm --no-deps booksmart alembic current 2>&1 | Out-String)
Write-Host $curRev
# --- 0017 irreversible-drop gate --------------------------------------------
# Migration 0017 (approved disposals) DROPs legacy public tables +
# hedging_pressure.snapshot_id. Plan Decision 12 / Phase 11 requires those be
# pg_dump-archived FIRST. Refuse to apply 0017 unless the pre-drop archives
# exist in BACKUP_DIR, so a routine deploy can never drop un-archived data.
# Active only when a pre-0017 revision is applied (skips fresh DBs with nothing
# to drop, and is a no-op once 0017 is already applied).
if (($curRev -match '00[0-9][0-9]') -and ($curRev -notmatch '0017')) {
    $BackupDir = if ($env:BACKUP_DIR) { $env:BACKUP_DIR } else { 'C:\booksmart-backups' }
    $predrop = @(Get-ChildItem -Path $BackupDir -Filter 'predrop_*.sql.gz' -ErrorAction SilentlyContinue)
    $dbArchive = @(Get-ChildItem -Path $BackupDir -Filter 'options-db-final-*.zip' -ErrorAction SilentlyContinue)
    if ($predrop.Count -eq 0 -or $dbArchive.Count -eq 0) {
        Write-Host "ERROR: migration 0017 is pending but its pre-drop archives are missing in $BackupDir."
        Write-Host "       0017 irreversibly DROPs legacy public tables + hedging_pressure.snapshot_id."
        Write-Host "       Run scripts\phase11_predrop_dumps.ps1 (and the options.db archive) with BACKUP_DIR set,"
        Write-Host "       verify the archives land, then re-run deploy. The live app is UNTOUCHED."
        exit 1
    }
    Write-Host "0017-drop gate PASSED: pre-drop archives present in $BackupDir ($($predrop.Count) table dump(s) + db archive)."
}
Write-Host "Migration gate: applying 'alembic upgrade head' ..."
docker compose --env-file $EnvFile -p $Project run --rm --no-deps booksmart alembic upgrade head
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: 'alembic upgrade head' FAILED. The live app is UNTOUCHED (still on the previous image)."
    Write-Host "       Fix the migration, then re-run deploy. This gate is what stops the 2026-06-15 crash-loop."
    exit 1
}
Write-Host "Migration gate PASSED (DB at head)."

docker compose --env-file $EnvFile -p $Project up -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: up -d failed. Restore last stable with: .\scripts\deploy.ps1 -Rollback"
    exit 1
}

# --- HEALTH GATE (auto-rollback on crash-loop) -------------------------------
# Second safety net: even with the schema migrated, any other startup failure
# (bad config, missing data) would crash-loop. Watch the freshly-built app
# containers and auto-roll-back if any cannot stay up, so a crash-loop never runs
# unattended like the 96x incident. All three app services are watched (not just
# booksmart): a crash-looping rithmic-bridge means prod has no market data, and
# watchdog is the alerting process. The window is long enough (~85s) that a slow
# crasher accumulates RestartCount >= 2 before the gate passes.
$appContainer = "booksmart-booksmart-1"
$watched = $Services | ForEach-Object { $_.Container }
Write-Host ""
Write-Host "Health gate: watching app + watchdog + rithmic-bridge for ~85s (crash-loop guard) ..."
Start-Sleep -Seconds 10
$crashed = Test-CrashLoop -Containers $watched -Samples 15 -IntervalSeconds 5
if ($crashed) {
    Write-Host "ERROR: health gate FAILED - crash-loop detected. Attempting auto-rollback ..."
    Write-Host "--- last 25 log lines from booksmart ---"
    docker logs $appContainer --tail 25
    Write-Host "-----------------------------------------------"

    # First deploy has no :rollback snapshot; do not pretend to roll back onto images
    # that do not exist (that would leave the bad image looping while printing success).
    # Mirror the manual -Rollback existence guard.
    $missingRollback = $false
    foreach ($svc in $Services) {
        docker image inspect "$($svc.Repo):rollback" | Out-Null
        if ($LASTEXITCODE -ne 0) { $missingRollback = $true }
    }
    if ($missingRollback) {
        Write-Host "ERROR: no :rollback image exists (first deploy?) - cannot revert."
        Write-Host "Stopping the crash-looping app so nothing loops unattended ..."
        docker compose --env-file $EnvFile -p $Project stop booksmart watchdog rithmic-bridge | Out-Null
        Write-Host "FIRST DEPLOY FAILED: app stopped, no rollback target. Fix the startup error above, then re-deploy."
        exit 1
    }

    foreach ($svc in $Services) {
        docker tag "$($svc.Repo):rollback" "$($svc.Repo):latest" | Out-Null
    }
    docker compose --env-file $EnvFile -p $Project up -d
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: ROLLBACK 'up -d' FAILED - stack may be partially down. Manual intervention required."
        exit 1
    }

    # Image rollback does NOT downgrade the DB schema, so a non-additive migration can
    # leave the rolled-back old image crash-looping against head schema. Re-watch and
    # confirm recovery before claiming success rather than announcing it blind.
    Write-Host "Rollback applied; re-watching for ~45s to confirm recovery ..."
    Start-Sleep -Seconds 10
    if (Test-CrashLoop -Containers $watched -Samples 7 -IntervalSeconds 5) {
        Write-Host "ERROR: ROLLBACK ALSO FAILED - rolled-back stack is not healthy (possible schema/rollback mismatch)."
        Write-Host "Stopping the stack; manual intervention required."
        docker compose --env-file $EnvFile -p $Project stop booksmart watchdog rithmic-bridge | Out-Null
        exit 1
    }
    Write-Host ""
    Write-Host "ROLLED BACK to the previous :rollback images and confirmed healthy."
    Write-Host "The bad build is kept under its :$imageTag tag. Investigate the startup error above before re-deploying."
    exit 1
}
Write-Host "Health gate PASSED (app, watchdog, rithmic-bridge healthy)."

# Ingest-loss advisory (Phase 5, C-1): warn but never fail if any ingest_loss
# rows landed in the last 10 minutes. A loss row means a batch was dropped
# before commit and data_coverage was force-closed to preserve the gap.
$lossSql = "SELECT count(*) FROM booksmart_data.ingest_loss_events WHERE ts > now() - interval '10 minutes';"
$lossCount = docker compose --env-file $EnvFile -p $Project exec -T timescaledb psql -U booksmart -d booksmart -tA -c $lossSql
if ($LASTEXITCODE -eq 0) {
    $lossCount = ("$lossCount").Trim()
    if ($lossCount -and $lossCount -ne '0') {
        Write-Warning "INGEST LOSS: $lossCount ingest_loss_events row(s) in the last 10 min - data_coverage force-closed; check recorder queue / DB health. Advisory only; deploy not blocked."
    }
}

docker compose --env-file $EnvFile -p $Project ps
Write-Host ""
Write-Host "Deployed $imageTag (DB migrated to head, app healthy). Rollback available via .\scripts\deploy.ps1 -Rollback."
Write-Host "Watch the Telegram monitoring thread for heartbeat and startup errors over the next few minutes."
