# Deploy handoff — read this top to bottom, then run it

You are deploying **BookSmart Terminal** (a live futures trading terminal: GC, ES, NQ) on the
operator's Windows machine. There is one deploy script and it does everything. **Your job is to run
it, read what it prints, and report back — not to improvise, tidy up, or fix things you notice.**

You do not need to understand the codebase to do this. Everything you need is in three places:

| File | What it is |
|---|---|
| `scripts/deploy.ps1` | The deploy. Run it. Do not reimplement any part of it. |
| `docs/deploy-notes.md` | The checklist. **The script prints it to you automatically** — the `BEFORE` items first, the `AFTER` items once the deploy is healthy. Do what the printed items say. |
| This file | The five rules, the command, and how to read the output. |

**As of this handoff:** the last deploy was `d48dd96-dirty` on 2026-07-28 and roughly **64 commits**
are waiting to ship. Do not trust that number or any commit hash written in this file — a second
session shares this working tree and may have committed since. Read the real values yourself:

```powershell
git rev-parse --short HEAD                       # the commit you are about to deploy
git log --oneline d48dd96..HEAD | Measure-Object -Line   # how many commits are shipping
```

---

## 1. Five absolute rules

**Rule 1 — Never open `.env.prod` or `.env.staging`.**
No `Read`, no `Edit`, no `Write`, no `cat`, no copy, no backup, no moving it to a scratch directory.
That file holds every live API key and password, and reading it once pastes all of them into this
transcript permanently. There is no safe way to view it. You never need to: the deploy script reads
it by itself. If a task seems to require its contents, it does not — stop and ask the operator.
The same rule binds any subagent you spawn.

**Rule 2 — Do not clean the git working tree. Three tracked files are dirty on purpose.**

```
docker-compose.yml                    <- a temporary GC contract override. Must NEVER be committed.
docs/frontend-v2-sprint-state.md      <- belongs to a SECOND Claude session working in this same
docs/signal-lab-research-sprint.md       working tree right now. Committing it steals their work.
```

The deploy script will stop and complain the tree is dirty. **That is expected. The fix is the
`-Force` flag, which is already in the command below.** Never `git add`, `git commit`, `git stash`,
`git checkout --`, or `git restore` to make that complaint go away. Confirm the state first:

```powershell
git status --porcelain --untracked-files=no
```

Expect exactly those three files, all `M`. **If you see more or different files, stop and ask the
operator** — do not proceed and do not revert anything.

**Rule 3 — You are not committing anything.** This is a deploy, not a code change. If you find
yourself typing `git commit`, you have gone off task.

**Rule 4 — Do not edit anything under `src/` while the build is running.** The build reads the
source tree from disk; editing mid-build produces an image that matches nothing.

**Rule 5 — Report what actually happened.** If a gate fails, paste the real output. If you skipped
a check, say so. Do not describe the deploy as successful until §5 confirms it landed.

---

## 2. Run the deploy

Use **PowerShell** (the `PowerShell` tool, not `Bash`). Two commands. The first is mandatory —
`CADDY_DOMAIN` is deliberately kept out of `.env.prod`, and without it the deploy hard-fails
immediately with `required variable CADDY_DOMAIN is missing a value`.

```powershell
cd "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal"
$env:CADDY_DOMAIN = 'localhost'
.\scripts\deploy.ps1 -Force
```

Set a generous timeout — **20 minutes**. It builds a Docker image and a frontend bundle. It is not
hung just because it is quiet for several minutes.

Do not add other flags. In particular do not use `-SkipAIRoutePreflight` unless the operator asks.

---

## 3. What the script does, in order

You do not need to drive any of this. It is listed so that you recognise a normal step and do not
mistake it for a problem.

1. **Prints the `BEFORE` block** from `docs/deploy-notes.md`. Read it. It prints first, before any
   gate can stop the run, so you always see it.
2. Checks the AI route, checks Docker is up, then hits the dirty-tree gate → `-Force` carries you
   through, and the image gets tagged `:<sha>-dirty`. **A `-dirty` tag is correct here**, see Rule 2.
3. Snapshots the currently running containers as `:rollback` images, so there is something to go
   back to.
4. Builds the frontend into `frontend/dist.next`, then builds the Docker images. **This is the slow
   part.**
5. Starts the database, waits for it to be ready, runs database migrations (`alembic upgrade head`).
6. Swaps the new frontend into place, brings all containers up, recreates the web server.
7. **Health gate, about 85 seconds.** If containers crash-loop, **the script rolls itself back
   automatically.** You do not perform the rollback in that case; it is already done.
8. Runs a web-server smoke check and an ingest-loss check.
9. **Prints the `AFTER` block** from `docs/deploy-notes.md`. This is your post-deploy checklist.

---

## 4. Reading the output

**These are advisory. A warning here is not a failed deploy — do not roll back for them:**

- the ingest-loss advisory (data gap during the restart — inherent to any deploy)
- the web-server smoke check
- anything the script itself labels a warning while continuing to the next step

**These are real failures:**

- the script exits non-zero
- the health gate fails and it announces it is rolling back
- `alembic upgrade head` errors

**If the deploy fails and did not already roll itself back**, this is the rollback:

```powershell
.\scripts\deploy.ps1 -Rollback
```

Then report the failure output to the operator and **stop**. Do not attempt a fix, a second deploy,
or a manual `docker compose up`. A raw `docker compose up -d --build` **bypasses every gate and the
entire checklist** — never use it as a workaround.

---

## 5. After it finishes — the one check that actually proves anything

A zero exit code does **not** prove the running containers contain the new code. This does. Run it
with the `Bash` tool (it needs `find`/`awk`/`join`), from the repo root:

```bash
docker exec booksmart-booksmart-1 sh -c "cd /app/src && find . -name '*.py' -exec md5sum {} +" \
  | sed 's/ \*\?\.\// /' | awk '{print $2" "$1}' | sort > /tmp/c.txt
(cd src && find . -name '*.py' -exec md5sum {} +) \
  | sed 's/ \*\?\.\// /' | awk '{print $2" "$1}' | sort > /tmp/h.txt
join /tmp/c.txt /tmp/h.txt | awk '$2!=$3{print "STILL UNDEPLOYED: "$1}'
```

**It must print nothing.** Any `STILL UNDEPLOYED:` line means the image does not match the source
and the deploy did not really land — report it.

Then **work through the `AFTER` items the script printed** in step 9. They are specific to this
deploy, they include the exact commands to run, and they tell you what the correct result looks
like — including several cases where *no output is the good outcome*. Follow them literally. One of
them warns you that a counter resets to zero on every deploy and that a fresh zero must **not** be
read as a bug being fixed; do not fall into that.

Two of the three products are `booksmart-booksmart-es-1` and `booksmart-booksmart-nq-1`; GC is
`booksmart-booksmart-1`. Several checks must be run against all three.

---

## 6. Known quirk: the site is unreachable right after a Docker restart

If `https://localhost/` returns an empty reply even though the web server looks healthy, Windows'
port proxy has gone stale. One command fixes it:

```powershell
docker restart booksmart-caddy-1
```

Use `localhost`, **not** `127.0.0.1`, when checking the public URL.

---

## 7. Report back

Tell the operator:

1. The image tag that was deployed. It must be `<short HEAD>-dirty`, using the `git rev-parse` value
   you read at the top — the `-dirty` suffix is expected, see Rule 2.
2. Whether the health gate passed.
3. The result of the §5 md5 check — the exact words "printed nothing" or the offending lines.
4. Each `AFTER` item, and its actual result.
5. Anything you skipped or could not run, and why.

Do not summarise a failure as a success, and do not fill in a check you did not run.
