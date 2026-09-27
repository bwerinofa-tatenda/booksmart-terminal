# U07: P3, send Intel's old routes to Tower (two commits)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U07-intel-redirect.md`.

**What and why.** The terminal's Intel pages are retired: Tower's CASE and SPECS replace them, and
the next unit (U08) removes Intel from the terminal. The terminal had two Intel routes,
`/<product>/intel` and `/<product>/intel/specialists`. This unit makes the public edge (Caddy)
answer both with a permanent redirect (308) to Tower, so an old bookmark still lands on the right
page. It makes two commits:

1. **R (red):** the edge test `tests/integration/test_edge_routes.py` gains four Intel paths that
   must answer 308 to Tower. It needs Docker, so you never run it; you only check that it is
   collected. The orchestrating session runs it.
2. **G (green):** the Caddy redirects, and the deploy's smoke check asks the edge for two Intel
   paths and for the terminal's chart page.

This unit changes the **public edge**. Every change is given below as exact text. Don't change any
other line of `tests/integration/test_edge_routes.py`, `deploy/Caddyfile` or `scripts/deploy.ps1`,
and change no other file.

---

## Step R (red): Intel's routes answer 308 to Tower

#### R.1 EDIT `tests/integration/test_edge_routes.py`

```find
"""The public edge serves Tower under /tower/ and the terminal everywhere else.
```

```replace
"""The public edge serves Tower under /tower/, sends Intel's old routes there, and
serves the terminal everywhere else.
```

#### R.2 EDIT `tests/integration/test_edge_routes.py`

```find
Docker engine or without that image, which it never pulls. TD5 and TD6 of
tasks/tower-design-2026-09-11.md.
```

```replace
Docker engine or without that image, which it never pulls. TD5, TD6 and TO6 of
tasks/tower-design-2026-09-11.md.
```

#### R.3 EDIT `tests/integration/test_edge_routes.py`

```find
def test_tower_assets_come_from_tower_build(edge: str) -> None:
    status, _, body = _get(edge + "/tower/assets/tower.js")
    assert (status, body) == (200, TOWER_ASSET), (
        f"/tower/assets/tower.js answered {status} with {body[:120]!r}, not Tower's asset"
    )
```

```replace
def test_tower_assets_come_from_tower_build(edge: str) -> None:
    status, _, body = _get(edge + "/tower/assets/tower.js")
    assert (status, body) == (200, TOWER_ASSET), (
        f"/tower/assets/tower.js answered {status} with {body[:120]!r}, not Tower's asset"
    )


@pytest.mark.parametrize(
    ("path", "target"),
    [
        ("/gc/intel", "/tower/gc/case"),
        ("/es/intel/briefs", "/tower/es/case"),
        ("/nq/intel/specialists", "/tower/nq/specialists"),
        ("/gc/intel/specialists/", "/tower/gc/specialists"),
    ],
)
def test_intel_routes_redirect_to_tower(edge: str, path: str, target: str) -> None:
    status, location, _ = _get(edge + path)
    assert (status, location) == (308, target), (
        f"{path} answered {status} with Location {location!r}, not a 308 to {target}"
    )
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U07-intel-redirect.md R`
   - Expect: `OP R.1 EDIT tests/integration/test_edge_routes.py`, the same for `R.2` and `R.3`,
     then `APPLY R ok ops=3 files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/integration/test_edge_routes.py --collect-only`
   - This only collects the edge test; it starts nothing. Expect ten lines naming
     `tests/integration/test_edge_routes.py::` tests: the six already there, then four
     `test_intel_routes_redirect_to_tower[...]`, whose ids start `[/gc/intel-`,
     `[/es/intel/briefs-`, `[/nq/intel/specialists-` and `[/gc/intel/specialists/-`. Then
     `10 tests collected in <t>s` and `CHECK pytest exit=0`. Measured at 1,983 ms.
3. `node tasks/tower-plan/check.mjs ruff tests/integration/test_edge_routes.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`. Measured at 116 ms.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U07-intel-redirect.md R`
   - Expect: `STAGED M	tests/integration/test_edge_routes.py`; the commit hook's
     `All checks passed!`; git's own `[<branch> <sha>] test(edge): ...` summary with
     `1 file changed, 19 insertions(+), 2 deletions(-)`; then `COMMIT R ok sha=<sha> files=1`.
     Measured at 1,131 ms.

#### R COMMIT

```message
test(edge): pin intel's old routes as redirects to tower

The edge test asks the caddy it starts for four Intel paths and
expects a 308 to Tower's CASE or SPECS page: /<product>/intel and
anything under it to /tower/<product>/case, and the specialists path,
with or without its slash, to /tower/<product>/specialists. Red: the
Caddyfile has no Intel redirect, so each answers 200 with the
terminal's page.

Step R of U07 in tasks/tower-plan.md.
```

---

## Step G (green): the redirects, and the smoke asks for them

The `Caddyfile` is indented with TAB characters, and the block below for it keeps them. Copy nothing
by hand: `apply-edits.mjs` reads the blocks from this file.

#### G.1 EDIT `deploy/Caddyfile`

```find
		file_server
	}

	# SPA fallback: serve the requested asset if it exists, else index.html so
```

```replace
		file_server
	}

	# Intel's retired routes go to Tower (TO6). Caddy runs every redir before any
	# handle and keeps these two in the order written; specialists stays first,
	# because the second also matches its paths. A route block would run last.
	@intelSpecs path_regexp intelSpecs ^/(gc|es|nq)/intel/specialists/?$
	redir @intelSpecs /tower/{re.intelSpecs.1}/specialists 308
	@intel path_regexp intel ^/(gc|es|nq)/intel(/.*)?$
	redir @intel /tower/{re.intel.1}/case 308

	# SPA fallback: serve the requested asset if it exists, else index.html so
```

#### G.2 EDIT `scripts/deploy.ps1`

```find
    # Ask this host's caddy for Tower's three routes by name (SNI) on the loopback,
    # and return one line per failure. A body must carry Tower's own title: before
    # Tower was hosted, /tower/ answered 200 with the terminal's page, so a status
    # code alone proves nothing. Only Tower's index.html carries that title.
```

```replace
    # Ask this host's caddy by name (SNI) on the loopback for Tower's routes, Intel's
    # retired ones and the terminal's chart page, and return one line per failure. A
    # page must carry its own app's title: before Tower was hosted, /tower/ answered
    # 200 with the terminal's page, so a status code alone proves nothing.
```

#### G.3 EDIT `scripts/deploy.ps1`

```find
        $failures += "/tower answered '$answer', not a 308 to /tower/"
    }
    return $failures
```

```replace
        $failures += "/tower answered '$answer', not a 308 to /tower/"
    }
    $intel = [ordered]@{ "/gc/intel" = "/tower/gc/case"; "/nq/intel/specialists" = "/tower/nq/specialists" }
    foreach ($path in $intel.Keys) {
        $answer = curl.exe @curl -o NUL -w "%{http_code} %{redirect_url}" "https://$domain$path"
        if ("$answer" -notmatch "^308 .*$($intel[$path])$") {
            $failures += "$path answered '$answer', not a 308 to $($intel[$path])"
        }
    }
    $body = curl.exe @curl "https://$domain/gc/chart" | Out-String
    if ($body -notmatch "<title>BookSmart Terminal</title>") {
        $failures += "/gc/chart did not serve the terminal's page"
    }
    return $failures
```

#### G.4 EDIT `scripts/deploy.ps1`

```find
    Write-Host "Tower smoke PASSED (/tower/ and /tower/gc/case serve Tower; /tower redirects to /tower/)."
```

```replace
    Write-Host "Tower smoke PASSED (/tower/ and /tower/gc/case serve Tower; /tower, /gc/intel and /nq/intel/specialists redirect to it; /gc/chart serves the terminal)."
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U07-intel-redirect.md G`
   - Expect four `OP` lines, in order: `OP G.1 EDIT deploy/Caddyfile`, then
     `OP G.2 EDIT scripts/deploy.ps1` through `OP G.4 EDIT scripts/deploy.ps1`. Then
     `APPLY G ok ops=4 files-written=2 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/scripts/test_deploy_spa.py --tb=line`
   - This test runs functions from `deploy.ps1`, so it shows the file still parses. Expect:
     `......` with `[100%]`, then `6 passed in <t>s` and `CHECK pytest exit=0`. Measured at
     3,603 ms. Any `F`, `E` or `failed` is a STOP.
3. `node tasks/tower-plan/check.mjs grep "intel" deploy/Caddyfile`
   - Expect four lines, `deploy/Caddyfile:98:` (`@intelSpecs path_regexp ...`), `:99:`
     (`redir @intelSpecs ...`), `:100:` (`@intel path_regexp ...`) and `:101:`
     (`redir @intel ...`), then `CHECK grep exit=0 matches=4`. Measured at 39 ms.
4. `node tasks/tower-plan/check.mjs grep "intel|gc/chart" scripts/deploy.ps1`
   - Expect seven lines, at `scripts/deploy.ps1:446:`, `:447:`, `:449:`, `:450:`, `:453:`,
     `:455:` and `:765:` (the `Tower smoke PASSED` line), then `CHECK grep exit=0 matches=7`.
     Measured at 36 ms.
5. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U07-intel-redirect.md G`
   - Expect: `STAGED M	deploy/Caddyfile` and `STAGED M	scripts/deploy.ps1`; git's own
     `[<branch> <sha>] feat(edge): ...` summary with
     `2 files changed, 24 insertions(+), 5 deletions(-)`; then `COMMIT G ok sha=<sha> files=2`.
     The commit hook prints nothing here, because no Python file is staged.

You don't run the edge test, the Caddy validation or the smoke: they need Docker or the live edge.
The orchestrating session runs them.

#### G COMMIT

```message
feat(edge): redirect intel's old routes to tower

The terminal's Intel pages are retired for Tower's CASE and SPECS
(TO6), so the edge answers each old path with a 308: the specialists
path to /tower/<product>/specialists, and /<product>/intel and
anything under it to /tower/<product>/case. They are two top-level
redirs, which Caddy runs before any handle, where the design's route
block would have run after the catch-all and never fired. The deploy
smoke also asks for /gc/intel and /nq/intel/specialists, and checks
that /gc/chart still serves the terminal.

Step G of U07 in tasks/tower-plan.md.
```

---

## Orchestrator gates

For the orchestrating session, not the implementer. `<path>` is the unit's worktree, `<base>` the
`tower/integration` tip it was cut from (U06's G), and `<R>` and `<G>` the shas in the report's
`COMMIT R` and `COMMIT G` lines. Every command runs in PowerShell: Git Bash rewrites the container
path `/etc/...`. Times are from the dry run on scratch (`8a37d67` and `abc7f3f`), 2026-09-25 UTC.

**Before dispatch.** G3 must be open (TO12 ruled); otherwise STOP. Then the protocol's steps 1 to 3.

**After the report** (protocol step 4 first):

1. `git -C <path> log --oneline <base>..HEAD` prints two lines: `<G> feat(edge): redirect intel's
   old routes to tower`, then `<R> test(edge): pin intel's old routes as redirects to tower`.
2. **Three files changed, none under `frontend/` and none prose**, so protocol step 5's frontend
   gates and a Vale check are not run for this unit (PD46).
   - `git -C <path> diff --name-only <base>..HEAD` prints exactly `deploy/Caddyfile`,
     `scripts/deploy.ps1` and `tests/integration/test_edge_routes.py`.
   - `git -C <path> diff --stat <base>..HEAD -- frontend` prints nothing. Its control, `git -C
     <path> diff --stat <base>..HEAD -- deploy`, prints `deploy/Caddyfile | 8 ++++++++` and `1 file
     changed, 8 insertions(+)`, which shows the command reads the range.
3. **The edge test is red at R**, in a throwaway detached worktree:
   `git -C <path> worktree add --detach <path>-r <R>`, then from `<path>-r`
   `$env:PYTHONPATH="src"; python -m pytest tests/integration/test_edge_routes.py -q --tb=line`.
   Expect `4 failed, 6 passed`, the four being
   `test_intel_routes_redirect_to_tower[/gc/intel-/tower/gc/case]`,
   `[/es/intel/briefs-/tower/es/case]`, `[/nq/intel/specialists-/tower/nq/specialists]` and
   `[/gc/intel/specialists/-/tower/gc/specialists]`, each message `<path> answered 200 with
   Location '', not a 308 to <target>`. Then `git -C <path> worktree remove <path>-r`. 5,980 ms in
   all; it needs the Docker engine.
4. **Both tests are green at G**, from `<path>`: `python -m pytest tests/scripts/test_deploy_spa.py
   -q` prints `6 passed`, and `python -m pytest tests/integration/test_edge_routes.py -q` prints `10
   passed` (3,523 ms). A `skipped` is not a pass: it means no Docker engine or no pinned image. Fix
   that and rerun. Then `docker ps -a --filter "name=tower-edge-" --format "{{.Names}}"` prints
   nothing.
5. **Caddy adapts the Caddyfile, and the redirects sort first.** From `<path>`, one line:
   `$j = docker run --rm -e CADDY_DOMAIN=localhost -v "<path>\deploy\Caddyfile:/etc/caddy/Caddyfile:ro"
   caddy:2.11.4@sha256:af5fdcd76f2db5e4e974ee92f96ee8c0fc3edb55bd4ba5032547cbf3f65e486d caddy adapt
   --config /etc/caddy/Caddyfile --adapter caddyfile --validate`. Caddy's five `info` log lines go
   to the console, not into `$j`. Then `$LASTEXITCODE` prints `0` (781 ms). Then
   `(($j | Out-String) | ConvertFrom-Json).apps.http.servers.srv0.routes[0].handle[0].routes |
   ForEach-Object { ($_.match | ConvertTo-Json -Compress -Depth 8) + " " + (($_.handle |
   ForEach-Object { $_.handler }) -join ",") }` prints twelve lines. Lines 4 to 7 must be, in this
   order:
   - `{"path":["/tower"]} static_response`
   - `{"path_regexp":{"name":"intelSpecs","pattern":"^/(gc|es|nq)/intel/specialists/?$"}} static_response`
   - `{"path_regexp":{"name":"intel","pattern":"^/(gc|es|nq)/intel(/.*)?$"}} static_response`
   - ` encode` (a leading space: that route has no matcher)

   Lines 8 to 12 are `{"path":["/tower/*"]} subroute`, the three `/ws/*` subroutes, and ` subroute`,
   the catch-all. If lines 5 and 6 aren't the two `path_regexp` lines, STOP: the redirects would
   run after a handle, or never (departure 14).
6. **The smoke fails on today's edge**, which shows it can fail: from `<path>`,
   `$env:CADDY_DOMAIN="localhost"; powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass
   -File tests/scripts/deploy_function.ps1 -Deploy scripts/deploy.ps1 -Call Test-TowerEdge`. It
   sends six GETs to the live edge and changes nothing. It must print `/gc/intel answered '200 ',
   not a 308 to /tower/gc/case` and `/nq/intel/specialists answered '200 ', not a 308 to
   /tower/nq/specialists`, and no `/gc/chart` line. Before batch 1's deploy it also prints U06's
   three Tower lines (five lines in 531 ms on the dry run); after it, only the two Intel lines.
   Once batch 2 is deployed, the same command prints nothing.
7. **The Python gates**, from `<path>`: `$env:PYTHONPATH="src"; python -m pytest tests -q` and
   `python -m ruff check --no-cache src scripts tests`. The run takes about four minutes. It must
   print no `failed` and no `error`, and ruff must print `All checks passed!`. On the dry run
   (scratch `abc7f3f`, main `a04532e9`'s tests) it printed `8423 passed, 2 skipped, 26
   deselected` in 241.65 s: U06's 8419 and the four new edge tests. On `tower/integration` the
   count is the plan's protocol step 5 (PD123): `passed` is the last recorded run's plus 4.

**At batch 2's deploy** (after G4's review and landing; the protocol's batch end):

8. `.\scripts\deploy.ps1` from the main tree, bare, after RK10's discriminator. After the caddy edge
   check its output includes `Tower smoke PASSED (/tower/ and /tower/gc/case serve Tower; /tower,
   /gc/intel and /nq/intel/specialists redirect to it; /gc/chart serves the terminal).` That line
   covers CONTRACT check 4's two redirects. Then the operator confirms in a browser that an old
   Intel bookmark (`/gc/intel`) opens Tower's CASE page.
9. A `TOWER SMOKE FAILED` warning goes to the operator with the output before anything else. The
   smoke is advisory, so the deploy has already finished; `.\scripts\deploy.ps1 -Rollback`
   restores both apps' previous builds and the previous images, and it is the operator's call
   (PD38, RK3).
