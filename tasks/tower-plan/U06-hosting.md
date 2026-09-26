# U06: P2, host Tower beside the terminal (two commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U06-hosting.md`.

**What and why.** Tower builds into `frontend/apps/tower/dist`, but nothing serves it yet: the
public edge (Caddy) sends every path it doesn't know, `/tower/` included, to the terminal's
`index.html`, and `scripts/deploy.ps1` builds, swaps and rolls back only the terminal's build. This
unit hosts Tower under `/tower/` on the same site. It makes two commits:

1. **R (red):** two tests and the small PowerShell file one of them runs.
   - `tests/scripts/test_deploy_spa.py` runs `deploy.ps1`'s `Swap-SpaDist` and `Restore-SpaDist`
     in a scratch folder and checks that both apps' builds move together, or neither moves. It
     fails, because `deploy.ps1` moves only the terminal's build.
   - `tests/integration/test_edge_routes.py` starts the pinned Caddy image with the repo's
     `Caddyfile` and asks it for Tower's routes and the terminal's. It needs Docker, so you never
     run it; you only check that it is collected. The orchestrating session runs it.
2. **G (green):** the Caddy block for `/tower/`, the compose mount of Tower's build, `deploy.ps1`
   building, swapping, restoring and smoke-testing both apps, the two `.gitignore` lines for
   Tower's staging folders, and the `AGENTS.md` lines that name Tower's build as a live path.

This unit is a **deploy path**. Every change is given below as exact text. Don't change any other
line of `scripts/deploy.ps1`, `deploy/Caddyfile`, `deploy/docker-compose.caddy.yml`, `.gitignore`
or `AGENTS.md`, and change nothing under `frontend/`.

Two commands in this unit start Windows PowerShell from Python (step 2 of each Run step). The first
of them can take longer while Windows loads PowerShell: it measured 16,489 ms once, against about
4,500 ms after that, and both are inside the 25-second limit. The times below are the later ones.

---

## Step R (red): both apps' builds, and the edge

#### R.1 CREATE `tests/scripts/deploy_function.ps1`

```file
# Runs one function of scripts/deploy.ps1 without running the deploy. It defines what
# deploy.ps1 defines before its first action (its plain assignments and its functions),
# then calls the function named. Used by tests/scripts/test_deploy_spa.py, and by the
# Build-Spa gate of tasks/tower-plan/U06-hosting.md.
param([string]$Deploy, [string]$Call)
$Deploy = (Resolve-Path -LiteralPath $Deploy).ProviderPath
$errors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile($Deploy, [ref]$null, [ref]$errors)
if ($errors.Count) { Write-Output "deploy.ps1 does not parse: $($errors[0].Message)"; exit 3 }
$isCommand = { param($node) $node -is [System.Management.Automation.Language.CommandAst] }
foreach ($statement in $ast.EndBlock.Statements) {
    $isFunction = $statement -is [System.Management.Automation.Language.FunctionDefinitionAst]
    $isAssignment = $statement -is [System.Management.Automation.Language.AssignmentStatementAst]
    if (-not ($isFunction -or ($isAssignment -and -not $statement.Find($isCommand, $true)))) { break }
    . ([scriptblock]::Create($statement.Extent.Text))
}
& $Call
exit 0
```

#### R.2 CREATE `tests/scripts/test_deploy_spa.py`

```file
"""deploy.ps1 swaps and restores every app's build together, or moves none.

Each case lays out a scratch tree shaped like the repo's frontend, runs one of
deploy.ps1's functions through deploy_function.ps1 in Windows PowerShell, with
that tree as its working directory, and asserts where each build ended up. TD6
of tasks/tower-design-2026-09-11.md.
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

_POWERSHELL = shutil.which("powershell")

pytestmark = [
    pytest.mark.medium,
    pytest.mark.skipif(_POWERSHELL is None, reason="deploy.ps1 runs in Windows PowerShell"),
]

_DEPLOY = Path(__file__).resolve().parents[2] / "scripts" / "deploy.ps1"
_CALL = Path(__file__).resolve().with_name("deploy_function.ps1")

# Each app's live build, as deploy/docker-compose.caddy.yml mounts it into caddy.
APPS = {"terminal": "frontend/dist", "tower": "frontend/apps/tower/dist"}


def _run(tree: Path, function: str) -> subprocess.CompletedProcess[str]:
    command = [
        _POWERSHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
        "-File", str(_CALL), "-Deploy", str(_DEPLOY), "-Call", function,
    ]
    return subprocess.run(
        command, cwd=tree, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60
    )


def _build(tree: Path, folder: str, label: str) -> None:
    (tree / folder).mkdir(parents=True)
    (tree / folder / "build.txt").write_text(label, encoding="utf-8")


def _layout(tree: Path) -> dict[str, tuple[str | None, ...]]:
    """Each app's (dist, dist.next, dist.rollback) build labels, None where absent."""
    def label(folder: str) -> str | None:
        marker = tree / folder / "build.txt"
        return marker.read_text(encoding="utf-8") if marker.exists() else None

    return {app: tuple(label(dist + end) for end in ("", ".next", ".rollback")) for app, dist in APPS.items()}


def _assert_layout(tree: Path, want: dict, function: str, result: subprocess.CompletedProcess[str]) -> None:
    got = _layout(tree)
    for app in APPS:
        assert got[app] == want[app], (
            f"{app} after {function}: (dist, dist.next, dist.rollback) is {got[app]}, "
            f"expected {want[app]}. Output:\n{result.stdout}"
        )


def test_the_swap_puts_every_new_build_live_and_keeps_the_last(tmp_path: Path) -> None:
    for app, dist in APPS.items():
        _build(tmp_path, dist, f"{app} live")
        _build(tmp_path, f"{dist}.next", f"{app} new")

    result = _run(tmp_path, "Swap-SpaDist")

    assert result.returncode == 0, f"Swap-SpaDist exited {result.returncode}. Output:\n{result.stdout}"
    _assert_layout(tmp_path, {app: (f"{app} new", None, f"{app} live") for app in APPS}, "Swap-SpaDist", result)


def test_restore_puts_every_last_build_back(tmp_path: Path) -> None:
    for app, dist in APPS.items():
        _build(tmp_path, dist, f"{app} new")
        _build(tmp_path, f"{dist}.rollback", f"{app} live")

    result = _run(tmp_path, "Restore-SpaDist")

    assert result.returncode == 0, f"Restore-SpaDist exited {result.returncode}. Output:\n{result.stdout}"
    _assert_layout(tmp_path, {app: (f"{app} live", None, None) for app in APPS}, "Restore-SpaDist", result)


@pytest.mark.parametrize("missing", list(APPS))
def test_a_missing_build_stops_the_swap_before_any_app_moves(tmp_path: Path, missing: str) -> None:
    for app, dist in APPS.items():
        _build(tmp_path, dist, f"{app} live")
        if app != missing:
            _build(tmp_path, f"{dist}.next", f"{app} new")
    before = _layout(tmp_path)

    result = _run(tmp_path, "Swap-SpaDist")

    assert result.returncode == 1, (
        f"Swap-SpaDist exited {result.returncode} with no {missing} build; it should stop with 1. "
        f"Output:\n{result.stdout}"
    )
    _assert_layout(tmp_path, before, "Swap-SpaDist", result)


@pytest.mark.parametrize("missing", list(APPS))
def test_restore_still_restores_the_other_app_when_one_has_no_last_build(tmp_path: Path, missing: str) -> None:
    for app, dist in APPS.items():
        _build(tmp_path, dist, f"{app} new")
        if app != missing:
            _build(tmp_path, f"{dist}.rollback", f"{app} live")

    result = _run(tmp_path, "Restore-SpaDist")

    assert result.returncode == 0, f"Restore-SpaDist exited {result.returncode}. Output:\n{result.stdout}"
    want = {app: (f"{app} new" if app == missing else f"{app} live", None, None) for app in APPS}
    _assert_layout(tmp_path, want, "Restore-SpaDist", result)
```

#### R.3 CREATE `tests/integration/test_edge_routes.py`

```file
"""The public edge serves Tower under /tower/ and the terminal everywhere else.

Runs the caddy image deploy/docker-compose.caddy.yml pins, with the repo's
Caddyfile and the overlay's other mounts pointed at two stand-in builds, and
asks it for each route over plain HTTP on the loopback. It skips without a
Docker engine or without that image, which it never pulls. TD5 and TD6 of
tasks/tower-design-2026-09-11.md.
"""

from __future__ import annotations

import shutil
import socket
import subprocess
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

import pytest
import yaml

_ROOT = Path(__file__).resolve().parents[2]
_OVERLAY = _ROOT / "deploy" / "docker-compose.caddy.yml"
_DOCKER = shutil.which("docker")

TERMINAL = "<title>BookSmart Terminal</title>"
TOWER = "<title>BookSmart Tower</title>"
TOWER_ASSET = "// tower asset"
STARTUP_SECONDS = 30


class _OverlayLoader(yaml.SafeLoader):
    """SafeLoader that reads compose's `!reset` merge tag as an empty list."""


_OverlayLoader.add_constructor("!reset", lambda loader, node: [])


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def _get(url: str) -> tuple[int, str, str]:
    """Status, Location header and body of one GET, without following a redirect."""
    try:
        with _OPENER.open(url, timeout=5) as response:
            return response.status, response.headers.get("Location", ""), response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.headers.get("Location", ""), err.read().decode("utf-8", "replace")


def _stand_in_builds(root: Path) -> None:
    for folder, title in ((root / "frontend/dist", TERMINAL), (root / "frontend/apps/tower/dist", TOWER)):
        (folder / "assets").mkdir(parents=True)
        (folder / "index.html").write_text(f"<!doctype html><html><head>{title}</head></html>", encoding="utf-8")
    (root / "frontend/apps/tower/dist/assets/tower.js").write_text(TOWER_ASSET, encoding="utf-8")


def _mounts(caddy: dict, builds: Path) -> list[str]:
    """The overlay's bind mounts: a file from the repo, anything else from the stand-ins."""
    mounts = []
    for volume in caddy["volumes"]:
        source, target = volume.split(":")[:2]
        if not source.startswith("./"):
            continue
        host = _ROOT / source if (_ROOT / source).is_file() else builds / source
        mounts += ["--mount", f"type=bind,source={host.resolve()},target={target},readonly"]
    return mounts


@pytest.fixture(scope="module")
def edge(tmp_path_factory: pytest.TempPathFactory):
    if _DOCKER is None or subprocess.run([_DOCKER, "info"], capture_output=True).returncode != 0:
        pytest.skip("needs a running Docker engine")
    caddy = yaml.load(_OVERLAY.read_text(encoding="utf-8"), Loader=_OverlayLoader)["services"]["caddy"]
    if subprocess.run([_DOCKER, "image", "inspect", caddy["image"]], capture_output=True).returncode != 0:
        pytest.skip(f"needs {caddy['image']} on this host; the test does not pull it")
    builds = tmp_path_factory.mktemp("edge")
    _stand_in_builds(builds)
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    name = f"tower-edge-{uuid.uuid4().hex[:8]}"
    subprocess.run(
        [_DOCKER, "run", "-d", "--rm", "--name", name, "-e", "CADDY_DOMAIN=:80",
         "-p", f"127.0.0.1:{port}:80", *_mounts(caddy, builds), caddy["image"]],
        check=True, capture_output=True,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + STARTUP_SECONDS
        while True:
            try:
                _get(base + "/")
                break
            except OSError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(0.25)  # hygiene: waits for the container this test started
        yield base
    finally:
        subprocess.run([_DOCKER, "rm", "-f", name], capture_output=True)


@pytest.mark.parametrize(
    ("path", "app"),
    [("/tower/", "tower"), ("/tower/gc/case", "tower"), ("/gc/chart", "terminal"), ("/", "terminal")],
)
def test_each_route_serves_its_own_app(edge: str, path: str, app: str) -> None:
    title = TOWER if app == "tower" else TERMINAL
    status, _, body = _get(edge + path)
    assert (status, title in body) == (200, True), (
        f"{path} answered {status} with {body[:120]!r}; it should serve {app}'s page titled {title}"
    )


def test_bare_tower_redirects_to_its_slash(edge: str) -> None:
    status, location, _ = _get(edge + "/tower")
    assert (status, location) == (308, "/tower/"), (
        f"/tower answered {status} with Location {location!r}, not a 308 to /tower/"
    )


def test_tower_assets_come_from_tower_build(edge: str) -> None:
    status, _, body = _get(edge + "/tower/assets/tower.js")
    assert (status, body) == (200, TOWER_ASSET), (
        f"/tower/assets/tower.js answered {status} with {body[:120]!r}, not Tower's asset"
    )
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U06-hosting.md R`
   - Expect: three `OP R.n CREATE` lines, then `APPLY R ok ops=3 files-written=3 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/scripts/test_deploy_spa.py --tb=line`
   - This must FAIL, because `deploy.ps1` moves only the terminal's build. Expect, in order:
     - the progress line `FF.FF.` with `[100%]`, then the `FAILURES` rule;
     - four failures, each an `E   AssertionError:` line, a few indented lines under it, and a
       line ending `test_deploy_spa.py:<n>: AssertionError: ...` that repeats it. The four
       `E   AssertionError:` lines start:
       - `tower after Swap-SpaDist: (dist, dist.next, dist.rollback) is ('tower live', 'tower new', None), expected ('tower new', None, 'tower live').`
       - `tower after Restore-SpaDist: (dist, dist.next, dist.rollback) is ('tower new', None, 'tower live'), expected ('tower live', None, None).`
       - `Swap-SpaDist exited 0 with no tower build; it should stop with 1.`
       - `tower after Restore-SpaDist: (dist, dist.next, dist.rollback) is ('tower new', None, 'tower live'), expected ('tower live', None, None).`
     - The indented lines under them quote what `deploy.ps1` printed. One of them is `WARNING: no
       frontend/dist.rollback to restore - SPA left as-is.`; it is not a difference.
     - then `short test summary info` and four `FAILED` lines, in this order:
       - `FAILED tests/scripts/test_deploy_spa.py::test_the_swap_puts_every_new_build_live_and_keeps_the_last`
       - `FAILED tests/scripts/test_deploy_spa.py::test_restore_puts_every_last_build_back`
       - `FAILED tests/scripts/test_deploy_spa.py::test_a_missing_build_stops_the_swap_before_any_app_moves[tower]`
       - `FAILED tests/scripts/test_deploy_spa.py::test_restore_still_restores_the_other_app_when_one_has_no_last_build[terminal]`
     - then `4 failed, 2 passed in <t>s` and `CHECK pytest exit=1`.
     Measured at 4,453 ms and 39 lines on 2026-09-25, and at 3,678 ms on the second dry run.
   - Any other failure (a different test failing, a different reason, `4 failed` not there, exit 0)
     is a STOP.
3. `node tasks/tower-plan/check.mjs pytest tests/integration/test_edge_routes.py --collect-only`
   - This only collects the edge test; it starts nothing. Expect six lines naming
     `tests/integration/test_edge_routes.py::` tests (four
     `test_each_route_serves_its_own_app[...]`, then `test_bare_tower_redirects_to_its_slash` and
     `test_tower_assets_come_from_tower_build`), then `6 tests collected in <t>s` and
     `CHECK pytest exit=0`. Measured at 1,903 ms.
4. `node tasks/tower-plan/check.mjs ruff tests/scripts/test_deploy_spa.py tests/integration/test_edge_routes.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`. Measured at 192 ms and 104 ms.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U06-hosting.md R`
   - Expect: `STAGED A` for `tests/integration/test_edge_routes.py`,
     `tests/scripts/deploy_function.ps1` and `tests/scripts/test_deploy_spa.py`; the commit hook's
     `All checks passed!`; git's own
     `[<branch> <sha>] test(deploy): ...` summary with `3 files changed, 266 insertions(+)` and
     three `create mode 100644` lines; then `COMMIT R ok sha=<sha> files=3`.

#### R COMMIT

```message
test(deploy): pin both apps' dist swap and the tower edge

Two red tests for P2's hosting. test_deploy_spa.py runs deploy.ps1's
Swap-SpaDist and Restore-SpaDist in a scratch tree, through
deploy_function.ps1, and asserts that both apps' builds move together
or neither does. test_edge_routes.py runs the pinned caddy image with
the repo's Caddyfile and the overlay's mounts and asks it for Tower's
and the terminal's routes; it skips without Docker or that image.
Red: deploy.ps1 moves only the terminal's build, and the Caddyfile has
no Tower block.

Step R of U06 in tasks/tower-plan.md.
```

---

## Step G (green): serve, build, swap, restore, and smoke both apps

The `Caddyfile` is indented with TAB characters, and the blocks below for it keep them. Copy
nothing by hand: `apply-edits.mjs` reads the blocks from this file.

#### G.1 EDIT `deploy/Caddyfile`

```find
	handle /ws/nq* {
		reverse_proxy booksmart-nq:8765
	}
```

```replace
	handle /ws/nq* {
		reverse_proxy booksmart-nq:8765
	}

	# Tower, built on its own and served under /tower/ (TD5): a bare /tower gets its
	# slash, and Tower's own index.html is the fallback for its deep links.
	redir /tower /tower/ 308
	handle /tower/* {
		uri strip_prefix /tower
		root * /srv/tower-ui
		try_files {path} /index.html
		file_server
	}
```

#### G.2 EDIT `deploy/docker-compose.caddy.yml`

```find
      - ./frontend/dist:/srv/booksmart-ui:ro
```

```replace
      - ./frontend/dist:/srv/booksmart-ui:ro
      # Tower's built SPA (frontend/apps/tower/dist), served under /tower/ (TD5).
      - ./frontend/apps/tower/dist:/srv/tower-ui:ro
```

#### G.3 EDIT `scripts/deploy.ps1`

```find
# Built SPA lives in frontend/dist (bind-mounted read-only into caddy). A deploy
# builds into dist.next then atomically swaps; the previous build is retained as
# dist.rollback for -Rollback. Paths are relative to the repo root (the cwd the
# script is invoked from, e.g. `.\scripts\deploy.ps1`).
$FrontendDir  = "frontend"
$Dist         = "frontend/dist"
$DistNext     = "frontend/dist.next"
$DistRollback = "frontend/dist.rollback"
```

```replace
# Each app's built SPA lives in its dist, bind-mounted read-only into caddy: the
# terminal's in frontend/dist, Tower's in frontend/apps/tower/dist. A deploy builds
# each into its dist.next, then swaps both; each previous build is retained as its
# dist.rollback for -Rollback. Script is the npm script that builds the app. Paths
# are relative to the repo root (the cwd the script is invoked from, e.g.
# `.\scripts\deploy.ps1`).
$FrontendDir  = "frontend"
$Spas = @(
    @{ Name = "terminal"; Script = "build";       Dist = "frontend/dist";            DistNext = "frontend/dist.next";            DistRollback = "frontend/dist.rollback" },
    @{ Name = "tower";    Script = "build:tower"; Dist = "frontend/apps/tower/dist"; DistNext = "frontend/apps/tower/dist.next"; DistRollback = "frontend/apps/tower/dist.rollback" }
)
```

#### G.4 EDIT `scripts/deploy.ps1`

```find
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
```

```replace
function Build-Spa {
    # Build every app in $Spas with the prod env into its dist.next (NOT the live
    # dist), so a build failure never disturbs a currently-served SPA and the deploy
    # aborts before any container is touched. Prod build env (hardening pin):
    # VITE_USE_MOCK=false, VITE_MOCK_DEMO_MODE=false, VITE_WS_URL UNSET (each app
    # then falls back to same-origin wss://{location.host}/ws/{product}).
    Write-Host ""
    Write-Host "SPA build: npm ci + vite build of $($Spas.Name -join ' and ') into each dist.next (prod env) ..."

    foreach ($spa in $Spas) {
        if (Test-Path -LiteralPath $spa.DistNext) {
            Remove-Item -LiteralPath $spa.DistNext -Recurse -Force
        }
    }

    $env:VITE_USE_MOCK = "false"
    $env:VITE_MOCK_DEMO_MODE = "false"
    Remove-Item Env:\VITE_WS_URL -ErrorAction SilentlyContinue  # UNSET -> same-origin wss fallback

    Push-Location $FrontendDir
    try {
        # PS 5.1-safe (no &&): gate the builds on npm ci, then abort on any
        # failure. `$?` is $true only when the native command exited 0. Each app's
        # --outDir is relative to its own Vite root, so dist.next lands beside its dist.
        npm ci
        $ok = $?
        foreach ($spa in $Spas) {
            if ($ok) {
                npm run $spa.Script -- --outDir dist.next --emptyOutDir
                $ok = $?
            }
        }
        if (-not $ok) {
            Write-Host "ERROR: SPA build failed (npm ci or vite build) - aborting before any container is touched."
            exit 1
        }
    }
    finally {
        Pop-Location  # runs even on `exit` inside the try
    }

    foreach ($spa in $Spas) {
        if (-not (Test-Path -LiteralPath (Join-Path $spa.DistNext "index.html"))) {
            Write-Host "ERROR: SPA build produced no $($spa.DistNext)\index.html - aborting."
            exit 1
        }
    }
    Write-Host "SPA build PASSED ($($Spas.DistNext -join ' and ') present)."
}
```

#### G.5 EDIT `scripts/deploy.ps1`

```find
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
```

```replace
function Swap-SpaDist {
    # Atomic dist swap for every app in $Spas: previous dist -> dist.rollback,
    # freshly-built dist.next -> dist. Run only after every other deploy gate has
    # passed, just before the stack is brought up, so a failed build/migration never
    # swaps a live SPA. Every dist.next is checked before any app moves, so a
    # missing build leaves both apps as they were.
    foreach ($spa in $Spas) {
        if (-not (Test-Path -LiteralPath $spa.DistNext)) {
            Write-Host "ERROR: $($spa.DistNext) missing at swap time - aborting (every SPA left as-is)."
            exit 1
        }
    }
    foreach ($spa in $Spas) {
        if (Test-Path -LiteralPath $spa.DistRollback) {
            Remove-Item -LiteralPath $spa.DistRollback -Recurse -Force
        }
        # Wrap the two-step rename in try/catch (-ErrorAction Stop): if the first move
        # (live dist -> rollback) succeeds but the second (dist.next -> dist) fails,
        # the default non-terminating error would otherwise let the script print a
        # false "swapped" and bring the stack up with a MISSING dist. Catch it, keep
        # the "swapped" line off, and point at the (recoverable) rollback.
        try {
            if (Test-Path -LiteralPath $spa.Dist) {
                Move-Item -LiteralPath $spa.Dist -Destination $spa.DistRollback -ErrorAction Stop
            }
            Move-Item -LiteralPath $spa.DistNext -Destination $spa.Dist -ErrorAction Stop
        }
        catch {
            Write-Host "ERROR: SPA dist swap FAILED mid-swap for $($spa.Name): $($_.Exception.Message)"
            Write-Host "       Its live dist may be gone (moved to $($spa.DistRollback) before the second step failed)."
            Write-Host "       Restore the previous SPAs with: .\scripts\deploy.ps1 -Rollback"
            exit 1
        }
        Write-Host "SPA dist swapped for $($spa.Name) (previous build retained as $($spa.DistRollback))."
    }
}
```

#### G.6 EDIT `scripts/deploy.ps1`

```find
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
```

```replace
function Restore-SpaDist {
    # Restore each app's previous SPA build captured at the last swap (single-level,
    # mirroring the :rollback image tag). Used by -Rollback and the health-gate
    # auto-rollback so a reverted backend never keeps serving a new SPA. An app with
    # no rollback is left as it is, and the others are still restored.
    foreach ($spa in $Spas) {
        if (-not (Test-Path -LiteralPath $spa.DistRollback)) {
            Write-Host "WARNING: no $($spa.DistRollback) to restore - $($spa.Name) SPA left as-is."
            continue
        }
        if (Test-Path -LiteralPath $spa.Dist) {
            Remove-Item -LiteralPath $spa.Dist -Recurse -Force
        }
        Move-Item -LiteralPath $spa.DistRollback -Destination $spa.Dist
        Write-Host "SPA rolled back for $($spa.Name) ($($spa.DistRollback) -> $($spa.Dist))."
    }
}
```

#### G.7 EDIT `scripts/deploy.ps1`

```find
    # Force-recreate ONLY caddy so it re-resolves the frontend/dist bind mount
```

```replace
    # Force-recreate ONLY caddy so it re-resolves both apps' dist bind mounts
```

#### G.8 EDIT `scripts/deploy.ps1`

```find
        Write-Host "WARNING: failed to force-recreate caddy - it may still serve the previous SPA until restarted."
    }
}
```

```replace
        Write-Host "WARNING: failed to force-recreate caddy - it may still serve the previous SPA until restarted."
    }
}

function Test-TowerEdge {
    # Ask this host's caddy for Tower's three routes by name (SNI) on the loopback,
    # and return one line per failure. A body must carry Tower's own title: before
    # Tower was hosted, /tower/ answered 200 with the terminal's page, so a status
    # code alone proves nothing. Only Tower's index.html carries that title.
    $domain = $env:CADDY_DOMAIN
    $curl = @("-s", "-k", "--max-time", "10", "--resolve", "$($domain):443:127.0.0.1")
    $failures = @()
    foreach ($path in @("/tower/", "/tower/gc/case")) {
        $body = curl.exe @curl "https://$domain$path" | Out-String
        if ($body -notmatch "<title>BookSmart Tower</title>") {
            $failures += "$path did not serve Tower's page"
        }
    }
    $answer = curl.exe @curl -o NUL -w "%{http_code} %{redirect_url}" "https://$domain/tower"
    if ("$answer" -notmatch "^308 .*/tower/$") {
        $failures += "/tower answered '$answer', not a 308 to /tower/"
    }
    return $failures
}
```

#### G.9 EDIT `scripts/deploy.ps1`

```find
        Write-Host "Caddy edge check PASSED ($caddyContainer up and serving its config)."
    }
}
```

```replace
        Write-Host "Caddy edge check PASSED ($caddyContainer up and serving its config)."
    }
}

# Tower smoke (TD6), advisory like the caddy check above: a failure warns and rolls
# nothing back; the operator confirms Tower in a browser after the deploy.
$towerFailures = @(Test-TowerEdge)
if ($towerFailures.Count) {
    foreach ($failure in $towerFailures) {
        Write-Warning "TOWER SMOKE FAILED: $failure. Advisory only; app deploy not blocked."
    }
}
else {
    Write-Host "Tower smoke PASSED (/tower/ and /tower/gc/case serve Tower; /tower redirects to /tower/)."
}
```

#### G.10 EDIT `.gitignore`

```find
frontend/dist.rollback/
```

```replace
frontend/dist.rollback/
frontend/apps/tower/dist.next/
frontend/apps/tower/dist.rollback/
```

#### G.11 EDIT `AGENTS.md`

```find
- **`frontend/dist` is bind-mounted into the caddy container and served to the public TLS edge per request.** `npm run build` in `frontend/` writes straight into it. **Never run a bare `npm run build` on this tree**; check the frontend with `npx tsc -b` and `npx vitest run`. `scripts/deploy.ps1` builds into `frontend/dist.next`, swaps atomically, keeps `frontend/dist.rollback`, and force-recreates caddy; that indirection is the safety property, so don't simplify it.
```

```replace
- **`frontend/dist` and `frontend/apps/tower/dist` are bind-mounted into the caddy container and served to the public TLS edge per request.** `npm run build` in `frontend/` writes straight into the first and `npm run build:tower` into the second. **Never run a bare `npm run build` or `npm run build:tower` on this tree**; check the frontend with `npx tsc -b` and `npx vitest run`. `scripts/deploy.ps1` builds each app into its `dist.next`, swaps both atomically, keeps each `dist.rollback`, and force-recreates caddy; that indirection is the safety property, so don't simplify it.
```

#### G.12 EDIT `AGENTS.md`

```find
Six paths go live without a rebuild, each on its own clock: `config/` and `skills/` at the next process start, `frontend/dist` per request,
```

```replace
Seven paths go live without a rebuild, each on its own clock: `config/` and `skills/` at the next process start, `frontend/dist` and `frontend/apps/tower/dist` per request,
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U06-hosting.md G`
   - Expect twelve `OP` lines, in order: `OP G.1 EDIT deploy/Caddyfile`,
     `OP G.2 EDIT deploy/docker-compose.caddy.yml`, `OP G.3 EDIT scripts/deploy.ps1` through
     `OP G.9 EDIT scripts/deploy.ps1`, `OP G.10 EDIT .gitignore`, `OP G.11 EDIT AGENTS.md`,
     `OP G.12 EDIT AGENTS.md`. Then `APPLY G ok ops=12 files-written=5 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/scripts/test_deploy_spa.py --tb=line`
   - Expect: `......` with `[100%]`, then `6 passed in <t>s` and `CHECK pytest exit=0`. Measured at
     3,871 ms, 4,147 ms and 3,692 ms. Any `F`, `E` or `failed` is a STOP.
3. `node tasks/tower-plan/check.mjs grep "/srv/tower-ui" deploy/Caddyfile deploy/docker-compose.caddy.yml`
   - Expect: `deploy/Caddyfile:90:` with `root * /srv/tower-ui`, then
     `deploy/docker-compose.caddy.yml:56:` with `- ./frontend/apps/tower/dist:/srv/tower-ui:ro`,
     then `CHECK grep exit=0 matches=2`. Measured at 49 ms.
4. `node tasks/tower-plan/check.mjs grep "frontend/apps/tower/dist\.(next|rollback)/" .gitignore`
   - Expect: `.gitignore:62:frontend/apps/tower/dist.next/`,
     `.gitignore:63:frontend/apps/tower/dist.rollback/`, then `CHECK grep exit=0 matches=2`.
     Measured at 35 ms.
5. `node tasks/tower-plan/check.mjs grep "build:tower|Seven paths" AGENTS.md`
   - Expect two long lines, `AGENTS.md:81:` and `AGENTS.md:149:`, then
     `CHECK grep exit=0 matches=2`. Measured at 38 ms.
6. `node tasks/tower-plan/check.mjs grep "Script = |Test-TowerEdge" scripts/deploy.ps1`
   - Expect: `scripts/deploy.ps1:26:` (the terminal's line), `scripts/deploy.ps1:27:` (Tower's),
     `scripts/deploy.ps1:428:function Test-TowerEdge {`,
     `scripts/deploy.ps1:747:$towerFailures = @(Test-TowerEdge)`, then
     `CHECK grep exit=0 matches=4`. Measured at 42 ms.
7. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U06-hosting.md G`
   - Expect: `STAGED M` for `.gitignore`, `AGENTS.md`, `deploy/Caddyfile`,
     `deploy/docker-compose.caddy.yml` and `scripts/deploy.ps1`; git's own
     `[<branch> <sha>] feat(deploy): ...` summary with
     `5 files changed, 126 insertions(+), 60 deletions(-)`; then `COMMIT G ok sha=<sha> files=5`.
     The commit hook prints nothing here, because no Python file is staged.

You don't run the edge test, the Caddy validation or the build: they need Docker or npm, or take
longer than 30 seconds. The orchestrating session runs them.

#### G COMMIT

```message
feat(deploy): host tower under /tower/ beside the terminal

The edge sent /tower/ to the terminal's index.html, and deploy.ps1
built, swapped and restored only the terminal's build. Caddy now
serves frontend/apps/tower/dist under /tower/, with Tower's own
index.html as the fallback for its deep links and a 308 from a bare
/tower. deploy.ps1 builds both apps into their dist.next, checks every
build before it moves any, swaps and restores both, and asks the edge
for Tower's routes after the caddy check, as an advisory smoke like
that check. .gitignore and AGENTS.md name Tower's build folders.

Step G of U06 in tasks/tower-plan.md.
```

---

## Orchestrator gates

For the orchestrating session, not the implementer. `<path>` is the unit's worktree, `<base>` the
`tower/integration` tip it was cut from (U05's last commit), and `<R>` and `<G>` the shas in the
report's `COMMIT R` and `COMMIT G` lines. Every command runs in PowerShell: Git Bash rewrites the
container paths `/etc/...` and `/srv/...`. Times are from the dry runs on scratch (`7ffede9`,
then `ef3199a` after the edge test moved to `tests/integration/`), 2026-09-25 UTC.

**Before dispatch.** G3 must be open (TO12 ruled); otherwise STOP. Then the protocol's steps 1 to 3.

**After the report** (protocol step 4 first):

1. `git -C <path> log --oneline <base>..HEAD` prints two lines: `<G> feat(deploy): host tower under
   /tower/ beside the terminal`, then `<R> test(deploy): pin both apps' dist swap and the tower
   edge`.
2. **Nothing under `frontend/` changed**, so protocol step 5's frontend gates (tsc, the title
   report, the `tower` project, eslint, knip) are not run for this unit.
   - `git -C <path> diff --stat <base>..HEAD -- frontend` prints nothing.
   - Its control, `git -C <path> diff --stat <base>~1..<base> -- frontend`, prints
     `2 files changed, 200 insertions(+)` (U05's H commit), which shows the command reads the range.
3. **The edge test is red at R.** It can't run in the unit's worktree at R without moving its
   files, so it runs in a throwaway detached worktree:
   `git -C <path> worktree add --detach <path>-r <R>`, then from `<path>-r`
   `$env:PYTHONPATH="src"; python -m pytest tests/integration/test_edge_routes.py -q`. Expect
   `4 failed, 2 passed`, the four being `test_each_route_serves_its_own_app[/tower/-tower]`,
   `[/tower/gc/case-tower]`, `test_bare_tower_redirects_to_its_slash` and
   `test_tower_assets_come_from_tower_build`; each message says the page answered with the
   terminal's title, or `/tower answered 200 with Location ''`. Then
   `git -C <path> worktree remove <path>-r`. About 5 s; it needs the Docker engine.
4. **Both tests are green at G**, from `<path>`: `python -m pytest tests/scripts/test_deploy_spa.py
   -q` prints `6 passed` (4,147 ms), and `python -m pytest tests/integration/test_edge_routes.py -q`
   prints `6 passed` (3,621 ms). A `skipped` here is not a pass: it means no Docker engine or no
   pinned image (the live caddy runs that image, so on this host it is there while the stack is).
   Fix that and rerun. Then `docker ps -a --filter "name=tower-edge-" --format "{{.Names}}"` prints
   nothing.
5. **Caddy adapts and loads the Caddyfile in the pinned image:**
   `docker run --rm -e CADDY_DOMAIN=localhost -v "<path>\deploy\Caddyfile:/etc/caddy/Caddyfile:ro"
   caddy:2.11.4@sha256:af5fdcd76f2db5e4e974ee92f96ee8c0fc3edb55bd4ba5032547cbf3f65e486d caddy adapt
   --config /etc/caddy/Caddyfile --adapter caddyfile --validate` exits 0 and prints the JSON config
   (709 ms). In it the route matching path `/tower` (a `static_response`) comes before `encode`, and
   the `/tower/*` subroute before the three `/ws/*` ones and the catch-all.
6. **Build-Spa builds both apps**, from `<path>` and never from the main tree:
   `powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File
   tests/scripts/deploy_function.ps1 -Deploy scripts/deploy.ps1 -Call Build-Spa`. It runs `npm ci`
   and both Vite builds, and ends `SPA build PASSED (frontend/dist.next and
   frontend/apps/tower/dist.next present).` with exit 0 (60,425 ms, 25 s of it `npm ci`). Then
   `git -C <path> status --short` prints nothing, because `.gitignore:60` and `:62` ignore both
   folders; `Select-String -Path <path>\frontend\apps\tower\dist.next\index.html -Pattern
   "<title>BookSmart Tower</title>","/tower/assets/"` prints two lines; and `Remove-Item -Recurse
   -Force <path>\frontend\dist.next, <path>\frontend\apps\tower\dist.next` clears them.
7. **The Tower smoke fails on today's edge**, which shows it can fail: from `<path>`,
   `$env:CADDY_DOMAIN="localhost"; powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass
   -File tests/scripts/deploy_function.ps1 -Deploy scripts/deploy.ps1 -Call Test-TowerEdge` prints
   `/tower/ did not serve Tower's page`, `/tower/gc/case did not serve Tower's page` and
   `/tower answered '200 ', not a 308 to /tower/` (450 ms). It sends three GETs to the live edge
   and changes nothing. Once batch 1 is deployed, the same command prints nothing.
8. **The Python gates**, from `<path>`: `$env:PYTHONPATH="src"; python -m pytest tests -q` and
   `python -m ruff check --no-cache src scripts tests`. The run takes about four minutes. It must
   print no `failed` and no `error`, and ruff must print `All checks passed!`. On the dry run
   (scratch `ef3199a`, main `a04532e9`'s tests) it printed `8419 passed, 2 skipped, 26 deselected`
   in 239.57 s, and ruff was clean. Both U06 test files are in that run: the edge test is medium,
   so the default `-m "not large"` keeps it. A `failed` on
   `test_nothing_else_under_e2e_is_deselected` means the edge test is under `tests/e2e/`, not
   `tests/integration/`.
9. **Prose.** `AGENTS.md` is the unit's only prose file. The worktree has no Google Vale package
   (`.vale/styles/Google/` is ignored and comes from `vale sync`), so compare Vale's alerts on
   `AGENTS.md` at R and at G, using the main tree's configuration. From `<path>` (`cmd /c`, because
   PowerShell 5.1's `>` writes UTF-16):
   - `New-Item -ItemType Directory -Force "$env:TEMP\u06-r", "$env:TEMP\u06-g" | Out-Null`
   - `cmd /c "git show <R>:AGENTS.md > $env:TEMP\u06-r\AGENTS.md"`
   - `cmd /c "git show <G>:AGENTS.md > $env:TEMP\u06-g\AGENTS.md"`
   - `vale --config "<main tree>\.vale.ini" --output line "$env:TEMP\u06-r\AGENTS.md"`, and the same
     for `u06-g`.

   The two lists are the same once each line's path is cut off. On the dry run each was 3 alerts,
   at `1:3` and `262:4` (`Google.Headings`) and `79:243` (`Google.OxfordComma`); none is on a line G
   changed (81 and 149). Then remove both folders.

**At batch 1's deploy** (after G4's review and landing; the protocol's batch end):

10. RK10's discriminator before the deploy, then `.\scripts\deploy.ps1` from the main tree, bare.
    Its output includes `SPA build PASSED (frontend/dist.next and frontend/apps/tower/dist.next
    present).`, `SPA dist swapped for terminal (...)`, `SPA dist swapped for tower (...)`, and
    after the caddy edge check `Tower smoke PASSED (/tower/ and /tower/gc/case serve Tower; /tower
    redirects to /tower/).`
11. CONTRACT check 3 after the deploy. The smoke line in step 10 covers its three paths; also
    `curl.exe -s -k --resolve localhost:443:127.0.0.1 https://localhost/` must still carry
    `<title>BookSmart Terminal</title>`. Then the operator confirms in a browser: the terminal,
    Tower at `/tower/`, the TERMINAL link back, and Tower opened in a separate tab, which asks for
    the passphrase again (TD7).
12. A `TOWER SMOKE FAILED` warning, or a terminal page that is gone, goes to the operator with the
    output before anything else. The smoke is advisory, like the caddy check before it, so the
    deploy has already finished; `.\scripts\deploy.ps1 -Rollback` restores both apps' previous
    builds and the previous images, and it is the operator's call.
