# C0 and A0 baselines, taken 2026-08-16

Schedule row 1 of `tasks/book-persistence-plan.md`, which is the first implementation step in the
whole plan. C0 step 1 and A0 step 1 are one run serving both phases.

**These numbers were taken, not inherited.** A0 step 1 says so in as many words, and the reason is
that the two recorded baselines disagree. They are compared at the bottom of this file.

**Merge into the plan's own working notes once the gate 10 freeze lifts.** The plan is frozen while
gate 10 reviews it, so these live here rather than in the section that will own them.
`tasks/book-persistence-a0-step2-2026-08-16.md` holds A0 step 2 and merges at the same time.

## The SHA

| | |
|---|---|
| HEAD when the suite started | `ca4964b1ea93369a5e37b21c78264e1e1554abfc` |
| HEAD when the suite finished | `005b81eb46ffa5c7c18debe586c33e31b66201f8` |

⚠️ **HEAD moved twice under the run, and this is recorded rather than smoothed over**, because two
sessions share this working tree with no branches and nothing warns either of them. The five commits
in `ca4964b..005b81e` are `a3944f8`, `4afddfc`, `3544740`, `bcf88f5` and `005b81e`. `git diff --stat`
across that range touches five files: `docs/implementation-order-2026-08-15.md`,
`tasks/book-persistence-a0-step2-2026-08-16.md`, and three C# files under
`services/rithmic-bridge/`. **No file under `src/`, `scripts/` or `tests/` changed**, so the Python
result below holds for either end of the range. Take `ca4964b` as the baseline SHA; it is the tree
the collection actually ran against.

## Python: green

```
PYTHONPATH=src python -m pytest tests -q
5680 passed, 27 skipped, 11676 warnings in 444.98s (0:07:24)
```

| | |
|---|---|
| passed | **5680** |
| failed | **0** |
| skipped | **27** |
| wall time | **444.98 s** (7 min 24 s) |
| exit code | 0 |

`PYTHONPATH=src` is not decoration. The editable install on this host points at the sibling repo
`Projects/booksmart`, so a bare `python -m pytest` collects the wrong tree.

## Ruff: clean

```
python -m ruff check src scripts tests
All checks passed!
```

Exit 0. Run twice, once at `ca4964b` before the suite and once at `005b81e` after it, and clean both
times.

## C#: 211 passed, not re-run

**211 passed, 0 failed, 0 skipped**, `dotnet build` 0 warnings 0 errors. This figure is carried from
the plan (C0 step 1 and A0 step 1 both state it) and was **not** re-taken here: `dotnet --list-sdks`
returns nothing on this host, which has the runtime and no SDK, so the figure was originally produced
inside `mcr.microsoft.com/dotnet/sdk:8.0`.

⚠️ **This figure is already stale as a baseline for Part C.** `3544740` and `bcf88f5`, both inside the
range above, are C1's red test and its implementation, and `3544740` alone adds 124 lines to
`SubscriptionManagerTests.cs`. Whoever needs a C# comparison point for a later phase should re-take
it rather than read 211 off this page.

✅ **RE-TAKEN, 2026-08-17, and the carried figure was right.** C1 gate 1 minor m3 found that the
baseline was recorded at 14:32:14, after C1's two commits at 14:26:48 and 14:28:36, so the STOP
condition "if anything is already red, STOP" was evaluated after the fact and could not have fired.
The stated reason for not re-taking it does not survive: the SDK container path works, and it is
how the gate itself took the number. Measured **211 passed, 0 failed at `4afddfc`** by the gate, and
**215 passed, 0 failed at `a61b219`** by me, which is 211 plus C1's four tests. Nothing was red at
any point, so the STOP would not have fired had the order been right.

The command, and it is the one to use for every later C# comparison point on this host, because
`dotnet test` fails here with "No .NET SDKs were found" and that is not a permission block:

```powershell
docker run --rm -v "${PWD}:/src" -w /src/services/rithmic-bridge `
  -e DOTNET_CLI_TELEMETRY_OPTOUT=1 -e DOTNET_NOLOGO=1 `
  mcr.microsoft.com/dotnet/sdk:8.0 dotnet test
```

The image is already pulled. `bin/` and `obj/` are gitignored, so the container leaves the tree
clean; the first run restores NuGet packages over the network in about 30 s.

## A0 step 2

Run separately and recorded in full at `tasks/book-persistence-a0-step2-2026-08-16.md`. Summary: the
harness throws `Alembic head should be 0022` at `:219`, which is exactly what A0 step 2 predicted;
observed, not repaired, because the repair belongs to A3 step 5.

It was deferred out of this run on the premise that the Docker daemon was down. **That premise did
not hold.** `docker version --format '{{.Server.Version}}'` answered `29.6.1` from this session as
well, with no containers running. The main loop reached the same measurement and picked the step up,
so nothing was lost; the note is here so the deferral is not read back as a daemon outage.

## Against the two recorded baselines

| Source | passed | skipped | failed | wall |
|---|---|---|---|---|
| `docs/heatmap-feasibility.md` §68.2 | 5,669 | 27 | 0 | 482.50 s |
| plan rev 3, at `458cfd1` | 5,621 | 27 | 0 | 451.89 s |
| **this run, at `ca4964b`** | **5,680** | **27** | **0** | **444.98 s** |

The passed count has moved again, by 11 over §68.2 and 59 over rev 3. `skipped` is 27 in all three
and `failed` is 0 in all three. So the count is the volatile field and the other two are not, which
is the concrete form of the instruction to take the number rather than read it: a phase that
compares against 5,669 after this point is comparing against a tree that no longer exists.

## STOP condition

Nothing is red. `AGENTS.md` makes a pre-existing failing test an operator STOP, and there is no such
test: 0 failed, 0 errors, ruff clean. **Schedule row 1 is discharged for its Python and lint halves,
and row 1's dependants are unblocked on that ground.**
