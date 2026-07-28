# Deploy notes

Everything that must be **done before** or **checked after** a deploy. `scripts/deploy.ps1`
prints the open items here automatically — the `BEFORE` block as the first thing the deploy
does, the `AFTER` block once the health gate passes — so none of it depends on anyone
remembering at the moment it matters.

**Format is parsed, not decorative.** The script reads `- [ ]` bullets under the `## BEFORE`
and `## AFTER` headings and ignores everything else in the file. Indented continuation lines
print with their bullet. A note is *standing* — it prints on every deploy until you retire it
by ticking the box (`- [x]`) or deleting the line.

**This only fires on `.\scripts\deploy.ps1`.** A raw `docker compose ... up -d --build`
bypasses it entirely. Deploy through the script.

Last audited against the running stack: **2026-07-28**, immediately after deploying `d48dd96-dirty`.
All four app containers are hash-identical to the working tree (207/207 `.py` files under `src/`).
Note what the previous audit could not see: the three products were on **different images** going in
— GC 39h old on `7b02584-dirty`, ES and NQ 11h old — because a service-scoped rebuild had touched
ES/NQ alone. Audit per container, not per stack.

---

## BEFORE

- [ ] **The tracked tree is intentionally dirty — the dirty-tree gate will stop you.**
  `docker-compose.yml:11` carries `RITHMIC_CONTRACT_OVERRIDE: "GCQ6:COMEX"`, the temporary pin
  that keeps GC off the premature GCV6 roll. It is deliberately uncommitted and must **never**
  enter git history. `deploy.ps1` refuses with *"tracked working tree is dirty"*; re-run with
  `-Force` and expect a `:<sha>-dirty` image tag. Retire this note when the volume-crossover
  roll fix lands and the override is removed.

- [ ] **DeepSeek has no balance — the AI preflight cannot see this.**
  `Assert-ProdAIRoute` only checks that `DEEPSEEK_API_KEY` is non-empty. The account ran dry on
  2026-07-22: the micro path fell from 260 `deepseek-v4-pro` calls/day to 0, and has run on
  `qwen3.7-plus@alibaba` (paid) ever since. Briefs fall back to the free OpenRouter Nemotrons.
  A deploy will pass preflight and still have no DeepSeek. Decide the top-up separately; just
  do not read a green preflight as "the AI route is funded".

- [ ] **Never let `.env.prod` reach a terminal, a transcript, or a file tool.**
  Inspect variable *names* only: `grep -n "PATTERN" .env.prod | sed 's/=.*/=<redacted>/'`.
  Change one value with a targeted in-place `sed -i` on that key. Same rule for container env:
  pipe `docker inspect` output through a redacting `sed`.

---

- [ ] **`CADDY_DOMAIN` must be in the shell env — it is deliberately NOT in `.env.prod`.**
  `deploy.ps1` composes the caddy overlay, whose interpolation hard-fails without it
  (`required variable CADDY_DOMAIN is missing a value`). Local form: `$env:CADDY_DOMAIN='localhost'`
  before invoking. The first real `deploy.ps1` run (2026-07-26) failed exactly here.

- [x] **RETIRED 2026-07-29 — #125 landed (`79dcd0f`).** `$Services` (`deploy.ps1:44-50`) now carries all
  five app services on one row each, so the snapshot / recovery tag / health gate / `-Rollback` paths
  all cover ES and NQ. The script runs from the working tree, so this was true the moment the commit
  existed, image or not. The manual snapshot below is no longer needed. Original note:
  **`-Rollback` only reverts GC. ES and NQ have no rollback image unless you make one (#125).**
  `$Services` (`deploy.ps1:29-33`) lists `booksmart`, `watchdog`, `rithmic-bridge`. It drives the
  pre-build `:rollback` snapshot, the `:<sha>` recovery tag, the crash-loop health gate *and* the
  `-Rollback` path — but `up -d` replaces `booksmart-es`/`booksmart-nq` anyway, and those run their
  own image repos. Two of three products deploy unguarded. Until #125 lands, snapshot them by hand
  **before** the build:
  ```powershell
  foreach ($p in @(@("booksmart-booksmart-es-1","booksmart-booksmart-es"),
                   @("booksmart-booksmart-nq-1","booksmart-booksmart-nq"))) {
      docker tag (docker inspect $p[0] --format "{{.Image}}") "$($p[1]):rollback"
  }
  ```

## AFTER

- [ ] **Confirm the deploy actually landed — image vs HEAD, not exit code.**
  A zero exit does not prove the running image contains your commit. This diff is the only
  proof, and it should print nothing:
  ```bash
  docker exec booksmart-booksmart-1 sh -c "cd /app/src && find . -name '*.py' -exec md5sum {} +" \
    | sed 's/ \*\?\.\// /' | awk '{print $2" "$1}' | sort > /tmp/c.txt
  (cd src && find . -name '*.py' -exec md5sum {} +) \
    | sed 's/ \*\?\.\// /' | awk '{print $2" "$1}' | sort > /tmp/h.txt
  join /tmp/c.txt /tmp/h.txt | awk '$2!=$3{print "STILL UNDEPLOYED: "$1}'
  ```
  Note `/app/src` is **not** a bind mount (only `skills`, `config` and `D:/booksmart-data`
  are), so this genuinely compares the image against the working tree.

- [x] **RETIRED 2026-07-29 — #126 landed (`79dcd0f`).** `deploy.ps1:667` now dials
  `http://127.0.0.1:2019/config/`, matching caddy's v4-only admin bind, so the smoke is a real signal
  again and a warning here means something. The edge check below is still the better proof that the
  swapped SPA is being served — keep running it, just not because the smoke is broken. Original note:
  **The caddy smoke ALWAYS warns. Ignore the warning; check the edge yourself (#126).**
  `deploy.ps1:634` dials `http://localhost:2019/config/` inside the caddy container. `localhost`
  resolves to `::1` there while caddy binds its admin API on `127.0.0.1`, so it is refused on every
  deploy regardless of caddy's health. Until #126 lands, verify the edge directly — this is the
  check that actually proves the swapped SPA is being served:
  ```powershell
  curl.exe -sk -o NUL -w "HTTP %{http_code}`n" https://localhost/
  curl.exe -sk https://localhost/ | Select-String -Pattern "index-[A-Za-z0-9_-]+\.js" -AllMatches |
      ForEach-Object { $_.Matches.Value }   # must match frontend/dist/assets/index-*.js
  ```

- [x] **S41 — the news country filter must start persisting rows.**
  The deployed image filtered on `COUNTRIES = {"USD"}`; HEAD widens it to
  `{"USD","EUR","GBP","JPY"}`. `booksmart_data.news_items` sat at **0 rows** because the
  measured week's 11 high-impact events were all CAD/NZD/GBP/AUD/EUR and none survived the
  filter, so `_persist_events` was handed an empty list every refresh. After deploy:
  ```bash
  docker exec booksmart-timescaledb-1 psql -U booksmart -d booksmart \
    -tAc "SELECT count(*), max(fetched_at) FROM booksmart_data.news_items;"
  ```
  Still 0 an hour past the next calendar refresh → S05 Phase 2 is still broken; do not close it.

- [x] **S45 — stdlib log records must carry timestamp/level/logger.**
  The deployed `core/logging.py` has no `foreign_pre_chain`, so 92,192 of 93,248 lines render
  as a bare `{"event": ...}` with no way to date them. After deploy this should be ~50/50, not
  ~1/50:
  ```bash
  docker logs booksmart-booksmart-1 --tail 50 | grep -c '"timestamp"'
  ```

- [x] **M0b — VERIFIED 2026-07-28. Retired, but note the query below is the wrong shape.**
  It reads 11 rows / 6 messages, which looks like a partial failure and is not. The 5 NULLs are
  `NO_CURRENT_SPECIALIST_BIAS` and `SPECIALIST_LIVE_SLOT_UNSERVED` — mechanical outcome classes with
  no exception to record. Every row whose `error_class` is a real exception carries a message (6/6).
  Group by `error_class` before judging: `... GROUP BY error_class, (error_message IS NOT NULL)`.
  `signals/attempts.py` is byte-identical between the running image and HEAD, so M0b shipped in
  the 2026-07-25 07:57 image. All 1,038 `PIPELINE_ERROR` rows still have `error_message IS NULL`
  because the last attempt of any kind was 2026-07-24 20:52 UTC — eleven hours *before* that
  image existed. They predate the fix; they are not evidence it failed. The first
  `PIPELINE_ERROR` after the next session is the verdict:
  ```bash
  docker exec booksmart-timescaledb-1 psql -U booksmart -d booksmart -tAc \
    "SELECT count(*), count(error_message) FROM booksmart_data.signal_attempts
     WHERE outcome='PIPELINE_ERROR' AND created_at > now() - interval '6 hours';"
  ```
  Rows present but `count(error_message)` still 0 → **M0b is broken**, and that is a defect to
  raise, not a thing to keep waiting on. This matters: `PIPELINE_ERROR` ran at 14% of attempts
  on 07-21 and ~70% on 07-23/07-24, and nothing currently explains the jump.

- [ ] **S09 — the veto now fails CLOSED on GC. Watch that it does not mute the product.**
  GC runs `emission_decision: enforce`, so a veto that cannot run now blocks the signal instead
  of passing it. The primary (`deepseek-v4-flash`) 402s while DeepSeek is dry and falls to a
  single free OpenRouter Nemotron; if that leg also fails, GC stops emitting **silently**.
  ```bash
  docker logs booksmart-booksmart-1 --since 2h 2>&1 | grep -c "could NOT RUN"
  ```

- [ ] **S42 — expect fewer GC emissions.** The emission band floor moved 2.0 → 2.5. A drop in
  emission count is the intended behaviour, not a regression. Do not chase it.

- [ ] **Re-read the Telegram monitoring thread for the first few minutes.** Heartbeat and
  startup errors surface there before they surface anywhere queryable.
