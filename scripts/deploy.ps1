param([switch]$Rollback, [switch]$Force, [switch]$SkipAIRoutePreflight)

# Prod deploy for the 'booksmart' compose stack with image-tag rollback.
# Plain PowerShell 5.1. No $ErrorActionPreference = "Stop": under PS 5.1 that
# makes native stderr (docker/git write progress to stderr) throw, so instead
# every docker/git call is followed by an explicit $LASTEXITCODE check.

$Project = "booksmart"
$EnvFile = ".env.prod"

# Compose file set applied to every stack call: base services + the Caddy
# TLS/SPA overlay (hardening council r2 — production/rollback compose calls use
# BOTH -f files). The overlay defines the caddy service (with the frontend/dist
# mount) and the booksmart WS_HOST=0.0.0.0 override, so caddy is a first-class
# member of the managed stack. Splats to `-f ... -f ...` on each native call.
$ComposeFiles = @("-f", "docker-compose.yml", "-f", "deploy/docker-compose.caddy.yml")

# Built SPA lives in frontend/dist (bind-mounted read-only into caddy). A deploy
# builds into dist.next then atomically swaps; the previous build is retained as
# dist.rollback for -Rollback. Paths are relative to the repo root (the cwd the
# script is invoked from, e.g. `.\scripts\deploy.ps1`).
$FrontendDir  = "frontend"
$Dist         = "frontend/dist"
$DistNext     = "frontend/dist.next"
$DistRollback = "frontend/dist.rollback"

# Every application service is tagged/rolled back here. The infra services (nats,
# timescaledb) use pinned upstream images and are left alone; caddy runs a pinned
# upstream image too and gets its own edge check at the end of the deploy path.
#
# booksmart-es / booksmart-nq were MISSING from this list until #125 (found by
# using the script, 2026-07-27). `up -d` deployed them like everything else, but
# they were snapshotted to no :rollback image, pinned under no :$sha tag and
# watched by no crash-loop guard: two of the three products deployed with the
# safety net off, and the health gate printed PASSED without ever looking at them.
# Note what including them means - the auto-rollback below is stack-wide, so an
# NQ-only crash-loop now reverts GC too. That is the right default: all five
# images are built from one tree at one commit, so a crash in any of them
# condemns the commit, not the container.
#
# Service is the compose service name (what `stop` takes), Container the runtime
# name (what `inspect` takes), Repo the built image (what `tag` takes). All three
# live on one row so the lists cannot drift apart again.
$Services = @(
    @{ Service = "booksmart";       Container = "booksmart-booksmart-1";       Repo = "booksmart-booksmart" },
    @{ Service = "booksmart-es";    Container = "booksmart-booksmart-es-1";    Repo = "booksmart-booksmart-es" },
    @{ Service = "booksmart-nq";    Container = "booksmart-booksmart-nq-1";    Repo = "booksmart-booksmart-nq" },
    @{ Service = "watchdog";        Container = "booksmart-watchdog-1";        Repo = "booksmart-watchdog" },
    @{ Service = "rithmic-bridge";  Container = "booksmart-rithmic-bridge-1";  Repo = "booksmart-rithmic-bridge" }
)

# Deploy-time notes register. Every "do this before" / "check this after" item lives in
# this one file so nothing deploy-time depends on anyone remembering it at the moment it
# matters. See Show-DeployNotes for the format contract.
$DeployNotes = "docs/deploy-notes.md"

function Show-DeployNotes {
    # Print the OPEN items from $DeployNotes for one section. Parses `- [ ]` bullets under
    # the requested `## <Section>` heading and their indented continuation lines; `- [x]`
    # bullets are retired and skipped.
    #
    # Advisory, never fatal: blocking a deploy because a docs file is absent would be worse
    # than the problem it solves. But the absence is WARNED loudly - a notes mechanism that
    # can go missing quietly is a notes mechanism that has already failed.
    param([string]$Section)

    Write-Host ""
    Write-Host "======================== DEPLOY NOTES: $Section ========================"
    if (-not (Test-Path -LiteralPath $DeployNotes)) {
        Write-Warning "$DeployNotes is MISSING - deploy-time notes are NOT being surfaced. Restore it before trusting this deploy."
        return
    }

    $inSection = $false
    $printing = $false
    $count = 0
    # -Encoding UTF8 is required: PS 5.1's Get-Content defaults to the system ANSI
    # codepage, which turns every em-dash and smart quote in the notes into mojibake.
    foreach ($line in Get-Content -LiteralPath $DeployNotes -Encoding UTF8) {
        if ($line -match '^##\s+(\S+)') {
            $inSection = ($matches[1] -eq $Section)
            $printing = $false
            continue
        }
        if (-not $inSection) { continue }

        if ($line -match '^- \[ \]') {
            $printing = $true
            $count = $count + 1
            Write-Host ""
            Write-Host $line
            continue
        }
        if ($line -match '^- \[[xX]\]') {
            $printing = $false
            continue
        }
        if ($printing) {
            # Indented text and blank lines continue the bullet; anything flush-left (a
            # `---` rule, loose prose) ends it.
            if (($line -match '^\s+\S') -or (-not $line.Trim())) {
                Write-Host $line
            }
            else {
                $printing = $false
            }
        }
    }

    if ($count -eq 0) {
        Write-Host "(no open $Section items)"
    }
    Write-Host "======================================================================="
    Write-Host ""
}

function Assert-Docker {
    docker info | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Docker is not running."
        exit 1
    }
}

function Assert-CaddyDomain {
    # CADDY_DOMAIN is deliberately absent from $EnvFile and has to come from the shell.
    # deploy/docker-compose.caddy.yml uses the ${CADDY_DOMAIN:?...} error-if-unset form,
    # and $ComposeFiles carries that overlay on EVERY compose call this script makes, so
    # unset or empty aborts the whole command on both paths.
    #
    # Checked here rather than left to compose, because of WHERE compose aborts. On the
    # deploy path that is after the SPA build, which throws minutes of work away but is
    # otherwise safe. On the rollback path it is after :latest has been retagged and the
    # SPA has been swapped, so the abort leaves a half-applied rollback - new images
    # tagged, old containers still running - and it does that during an incident, which
    # is the only time a rollback runs.
    #
    # docs/deploy-notes.md carries this warning and Show-DeployNotes prints it as early
    # as any line can, but a precondition on this process's own environment cannot be
    # delivered by this process. Hence a check that names its own remedy.
    if (-not $env:CADDY_DOMAIN) {
        Write-Host "ERROR: CADDY_DOMAIN is not set in this shell."
        Write-Host "  It is deliberately not in $EnvFile, so it has to be exported before launching."
        Write-Host "  Local form:  `$env:CADDY_DOMAIN='localhost'"
        Write-Host "  The live value is whatever the running edge already uses:"
        Write-Host "    (docker inspect booksmart-caddy-1 | ConvertFrom-Json).Config.Env |"
        Write-Host "        Where-Object { `$_ -like 'CADDY_DOMAIN=*' }"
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
        docker compose $ComposeFiles --env-file $EnvFile -p $Project exec -T timescaledb pg_isready -U booksmart -d booksmart | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "Infrastructure gate PASSED (TimescaleDB accepting connections)."
            return
        }
        Start-Sleep -Seconds 2
    }

    Write-Host "ERROR: TimescaleDB did not become ready within $TimeoutSeconds seconds."
    docker compose $ComposeFiles --env-file $EnvFile -p $Project logs --tail 80 timescaledb
    exit 1
}

function Ensure-DeployInfrastructure {
    Write-Host ""
    Write-Host "Infrastructure gate: ensuring TimescaleDB and NATS are running ..."
    docker compose $ComposeFiles --env-file $EnvFile -p $Project up -d timescaledb nats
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

function Build-Spa {
    # Build the SPA with the prod env into frontend/dist.next (NOT the live dist),
    # so a build failure never disturbs the currently-served SPA and the deploy
    # aborts before any container is touched. Prod build env (hardening pin):
    # VITE_USE_MOCK=false, VITE_MOCK_DEMO_MODE=false, VITE_WS_URL UNSET (the app
    # then falls back to same-origin wss://{location.host}/ws/{product}).
    Write-Host ""
    Write-Host "SPA build: npm ci + vite build -> $DistNext (prod env) ..."

    if (Test-Path -LiteralPath $DistNext) {
        Remove-Item -LiteralPath $DistNext -Recurse -Force
    }

    $env:VITE_USE_MOCK = "false"
    $env:VITE_MOCK_DEMO_MODE = "false"
    Remove-Item Env:\VITE_WS_URL -ErrorAction SilentlyContinue  # UNSET -> same-origin wss fallback

    Push-Location $FrontendDir
    try {
        # PS 5.1-safe (no &&): gate the build on npm ci, then abort on either
        # failure. `$?` is $true only when the native command exited 0.
        npm ci
        $ok = $?
        if ($ok) {
            npm run build -- --outDir dist.next --emptyOutDir
            $ok = $?
        }
        if (-not $ok) {
            Write-Host "ERROR: SPA build failed (npm ci or vite build) - aborting before any container is touched."
            exit 1
        }
    }
    finally {
        Pop-Location  # runs even on `exit` inside the try
    }

    if (-not (Test-Path -LiteralPath (Join-Path $DistNext "index.html"))) {
        Write-Host "ERROR: SPA build produced no $DistNext\index.html - aborting."
        exit 1
    }
    Write-Host "SPA build PASSED ($DistNext present)."
}

function Swap-SpaDist {
    # Atomic dist swap: previous dist -> dist.rollback, freshly-built dist.next ->
    # dist. Run only after every other deploy gate has passed, just before the
    # stack is brought up, so a failed build/migration never swaps the live SPA.
    if (-not (Test-Path -LiteralPath $DistNext)) {
        Write-Host "ERROR: $DistNext missing at swap time - aborting (SPA left as-is)."
        exit 1
    }
    if (Test-Path -LiteralPath $DistRollback) {
        Remove-Item -LiteralPath $DistRollback -Recurse -Force
    }
    # Wrap the two-step rename in try/catch (-ErrorAction Stop): if the first move
    # (live dist -> rollback) succeeds but the second (dist.next -> dist) fails,
    # the default non-terminating error would otherwise let the script print a
    # false "swapped" and bring the stack up with a MISSING dist. Catch it, keep
    # the "swapped" line off, and point at the (recoverable) rollback.
    try {
        if (Test-Path -LiteralPath $Dist) {
            Move-Item -LiteralPath $Dist -Destination $DistRollback -ErrorAction Stop
        }
        Move-Item -LiteralPath $DistNext -Destination $Dist -ErrorAction Stop
    }
    catch {
        Write-Host "ERROR: SPA dist swap FAILED mid-swap: $($_.Exception.Message)"
        Write-Host "       The live dist may be gone (moved to $DistRollback before the second step failed)."
        Write-Host "       Restore the previous SPA with: .\scripts\deploy.ps1 -Rollback"
        exit 1
    }
    Write-Host "SPA dist swapped (previous build retained as $DistRollback)."
}

function Restore-SpaDist {
    # Restore the previous SPA build captured at the last swap (single-level,
    # mirroring the :rollback image tag). Used by -Rollback and the health-gate
    # auto-rollback so a reverted backend never keeps serving the new SPA.
    if (-not (Test-Path -LiteralPath $DistRollback)) {
        Write-Host "WARNING: no $DistRollback to restore - SPA left as-is."
        return
    }
    if (Test-Path -LiteralPath $Dist) {
        Remove-Item -LiteralPath $Dist -Recurse -Force
    }
    Move-Item -LiteralPath $DistRollback -Destination $Dist
    Write-Host "SPA rolled back ($DistRollback -> $Dist)."
}

function Recreate-Caddy {
    # Force-recreate ONLY caddy so it re-resolves the frontend/dist bind mount
    # after an atomic swap/restore (the directory inode changes on rename, which
    # a plain `up -d` would not pick up on the container). App services untouched.
    docker compose $ComposeFiles --env-file $EnvFile -p $Project up -d --force-recreate caddy
    if ($LASTEXITCODE -ne 0) {
        Write-Host "WARNING: failed to force-recreate caddy - it may still serve the previous SPA until restarted."
    }
}

if ($Rollback) {
    Show-DeployNotes -Section "BEFORE"
    Assert-CaddyDomain
    Assert-Docker

    # EVERY rollback image must exist before any retagging, so a partial set never
    # leaves :latest half-reverted.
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

    # Roll the SPA back in lockstep with the images so the reverted backend is not
    # left serving the newer frontend.
    Restore-SpaDist

    docker compose $ComposeFiles --env-file $EnvFile -p $Project up -d
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: 'compose up -d' failed during rollback."
        exit 1
    }
    Recreate-Caddy

    docker compose $ComposeFiles --env-file $EnvFile -p $Project ps
    Write-Host ""
    Write-Host "Rolled back to the previous :rollback images."
    Write-Host "The bad build still exists under its :<shortsha> tag (see: docker images <Repo>)."
    exit 0
}

# --- DEPLOY PATH ---
# Notes first, before any gate can exit: an operator who is about to be stopped by the
# dirty-tree or preflight gate still needs to have read the standing notes.
Show-DeployNotes -Section "BEFORE"
Assert-CaddyDomain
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

# Build the SPA into dist.next before touching containers. A build failure aborts
# here (nothing built/restarted yet); the live dist + running containers are
# untouched. The atomic swap onto the live dist happens later, just before `up -d`.
Build-Spa

docker compose $ComposeFiles --env-file $EnvFile -p $Project build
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
$curRev = (docker compose $ComposeFiles --env-file $EnvFile -p $Project run --rm --no-deps booksmart alembic current 2>&1 | Out-String)
Write-Host $curRev
# --- 0017 irreversible-drop gate --------------------------------------------
# Migration 0017 (approved disposals) DROPs legacy public tables +
# hedging_pressure.snapshot_id. Plan Decision 12 / Phase 11 requires those be
# pg_dump-archived FIRST. Refuse to apply 0017 unless the pre-drop archives
# exist in BACKUP_DIR, so a routine deploy can never drop un-archived data.
# Active only when the applied revision is numerically BEFORE 0017 (skips fresh
# DBs with nothing to drop, and is a no-op once 0017+ is applied). Parse the
# revision from its own line: $curRev also carries docker-compose stderr status
# noise, and the old whole-blob substring test ("contains 00xx but not 0017")
# misfired on every revision EXCEPT literally 0017 — first hit 2026-07-26 with
# the DB at 0026 (head), where nothing is pending and no archive is needed.
$revLine = [regex]::Match($curRev, '(?m)^(00\d\d)\b')
if ($revLine.Success -and ([int]$revLine.Groups[1].Value -lt 17)) {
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
docker compose $ComposeFiles --env-file $EnvFile -p $Project run --rm --no-deps booksmart alembic upgrade head
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: 'alembic upgrade head' FAILED. The live app is UNTOUCHED (still on the previous image)."
    Write-Host "       Fix the migration, then re-run deploy. This gate is what stops the 2026-06-15 crash-loop."
    exit 1
}
Write-Host "Migration gate PASSED (DB at head)."

# All pre-up gates passed: atomically swap the freshly-built SPA onto the live
# dist (previous build retained as dist.rollback), then bring the stack up.
Swap-SpaDist

docker compose $ComposeFiles --env-file $EnvFile -p $Project up -d
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: up -d failed. Restore last stable with: .\scripts\deploy.ps1 -Rollback"
    exit 1
}
# Ensure caddy picks up the swapped dist (bind-mount inode changed on rename).
Recreate-Caddy

# --- HEALTH GATE (auto-rollback on crash-loop) -------------------------------
# Second safety net: even with the schema migrated, any other startup failure
# (bad config, missing data) would crash-loop. Watch the freshly-built app
# containers and auto-roll-back if any cannot stay up, so a crash-loop never runs
# unattended like the 96x incident. EVERY app service in $Services is watched, not
# just booksmart: a crash-looping rithmic-bridge means prod has no market data,
# watchdog is the alerting process, and booksmart-es/nq are two thirds of the
# products. The window is long enough (~85s) that a slow crasher accumulates
# RestartCount >= 2 before the gate passes.
$appContainer = "booksmart-booksmart-1"
$watched = $Services | ForEach-Object { $_.Container }
# Compose service names for the stop-on-failure paths below, which take services
# rather than containers. Derived, never re-typed - a hand-kept second copy of
# this list is what #125 was.
$watchedServices = $Services | ForEach-Object { $_.Service }
Write-Host ""
# Name them rather than describing them: this line hard-coded "app + watchdog +
# rithmic-bridge", so it could only ever tell the truth about a three-entry
# $Services, and would have gone on claiming it after the list grew.
Write-Host "Health gate: watching $($watched -join ', ') for ~85s (crash-loop guard) ..."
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
        docker compose $ComposeFiles --env-file $EnvFile -p $Project stop $watchedServices | Out-Null
        Write-Host "FIRST DEPLOY FAILED: app stopped, no rollback target. Fix the startup error above, then re-deploy."
        exit 1
    }

    foreach ($svc in $Services) {
        docker tag "$($svc.Repo):rollback" "$($svc.Repo):latest" | Out-Null
    }
    # Roll the SPA back in lockstep with the images before the stack comes up.
    Restore-SpaDist
    docker compose $ComposeFiles --env-file $EnvFile -p $Project up -d
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: ROLLBACK 'up -d' FAILED - stack may be partially down. Manual intervention required."
        exit 1
    }
    Recreate-Caddy

    # Image rollback does NOT downgrade the DB schema, so a non-additive migration can
    # leave the rolled-back old image crash-looping against head schema. Re-watch and
    # confirm recovery before claiming success rather than announcing it blind.
    Write-Host "Rollback applied; re-watching for ~45s to confirm recovery ..."
    Start-Sleep -Seconds 10
    if (Test-CrashLoop -Containers $watched -Samples 7 -IntervalSeconds 5) {
        Write-Host "ERROR: ROLLBACK ALSO FAILED - rolled-back stack is not healthy (possible schema/rollback mismatch)."
        Write-Host "Stopping the stack; manual intervention required."
        docker compose $ComposeFiles --env-file $EnvFile -p $Project stop $watchedServices | Out-Null
        exit 1
    }
    Write-Host ""
    Write-Host "ROLLED BACK to the previous :rollback images and confirmed healthy."
    Write-Host "The bad build is kept under its :$imageTag tag. Investigate the startup error above before re-deploying."
    exit 1
}
Write-Host "Health gate PASSED ($($watched.Count) containers healthy: $($watched -join ', '))."

# --- CADDY EDGE CHECK (Phase 10) --------------------------------------------
# The health gate above watches only the $Services app containers; caddy - the public
# TLS edge that serves frontend/dist and reverse-proxies /ws/* - is not in
# $Services, and a failed Recreate-Caddy is only a warning, so without this the
# deploy could print "healthy" while the public frontend is down or serving the
# pre-swap dist. Surface a caddy crash-loop and an unreachable edge here. Advisory
# (mirrors the ingest-loss style below): a caddy-only problem does not roll back
# the healthy backend, but it is made loud instead of hidden.
$caddyContainer = "booksmart-caddy-1"
Write-Host ""
Write-Host "Caddy edge check: watching $caddyContainer for ~35s (crash-loop guard) ..."
if (Test-CrashLoop -Containers @($caddyContainer) -Samples 7 -IntervalSeconds 5) {
    Write-Warning "CADDY EDGE DOWN: $caddyContainer is not staying up - the public frontend/TLS edge is unavailable (backend is healthy). Inspect: docker logs $caddyContainer. Advisory only; app deploy not blocked."
}
else {
    # Best-effort SPA smoke, non-fatal: a transient Let's-Encrypt/TLS-provisioning
    # delay must not hard-fail an otherwise-good deploy, but a persistent outage is
    # surfaced. Query caddy's in-container admin API (127.0.0.1:2019, on by default)
    # rather than the public https:// endpoint - it needs no CADDY_DOMAIN / SNI /
    # valid cert and answers 200 only when caddy is running AND loaded its config (a
    # broken Caddyfile or missing frontend/dist mount fails config load).
    #
    # 127.0.0.1, NOT localhost (#126). Caddy's admin endpoint binds the v4 loopback
    # only, while `localhost` inside the container resolves to ::1 first, so the
    # original `http://localhost:2019/config/` was refused on every deploy that has
    # ever run this check - a false negative by construction, not a flaky one, which
    # is also why the warning below could never have been trusted. Both forms were
    # dialled against the live container (localhost: "Connection refused", exit 1;
    # 127.0.0.1: exit 0) rather than reasoned about.
    docker exec $caddyContainer wget -q -O /dev/null http://127.0.0.1:2019/config/
    if ($LASTEXITCODE -ne 0) {
        Write-Warning "CADDY SMOKE FAILED: $caddyContainer did not answer its admin API - the frontend edge may still be provisioning TLS or failed to load its config. Verify https://<CADDY_DOMAIN>/ serves the SPA. Advisory only; app deploy not blocked."
    }
    else {
        Write-Host "Caddy edge check PASSED ($caddyContainer up and serving its config)."
    }
}

# Ingest-loss advisory (Phase 5, C-1): warn but never fail if any ingest_loss
# rows landed in the last 10 minutes. A loss row means a batch was dropped
# before commit and data_coverage was force-closed to preserve the gap.
$lossSql = "SELECT count(*) FROM booksmart_data.ingest_loss_events WHERE ts > now() - interval '10 minutes';"
$lossCount = docker compose $ComposeFiles --env-file $EnvFile -p $Project exec -T timescaledb psql -U booksmart -d booksmart -tA -c $lossSql
if ($LASTEXITCODE -eq 0) {
    $lossCount = ("$lossCount").Trim()
    if ($lossCount -and $lossCount -ne '0') {
        Write-Warning "INGEST LOSS: $lossCount ingest_loss_events row(s) in the last 10 min - data_coverage force-closed; check recorder queue / DB health. Advisory only; deploy not blocked."
    }
}

docker compose $ComposeFiles --env-file $EnvFile -p $Project ps
Write-Host ""
Write-Host "Deployed $imageTag (DB migrated to head, app healthy). Rollback available via .\scripts\deploy.ps1 -Rollback."

# The health gate proves the containers stay up - it proves nothing about whether the
# change did what it was deployed to do. These are the checks that close that gap.
Show-DeployNotes -Section "AFTER"
