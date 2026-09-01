# Deploy batch 2026-09-01 - adversarial review (Opus leg)

```
STATUS: complete
LAST UPDATED: full blind leg written and closed - verdict, 4 blockers, 5 majors, 5 minors,
              5 refuted, 19 confirmed-correct. Full suite returned and scored.
TOOLS: Bash ALIVE (side-effect probe: wrote bashprobe.txt, confirmed present by a separate
       PowerShell Test-Path -> True). PowerShell ALIVE. docker, docker exec, psql and pytest
       all reachable and used. EVERY claim below is MEASURED against a command, an opened file
       or a live process. Nothing in this report is analytic-only.
LEGS: opus: blind review WRITTEN (this file), before any Codex output was read
      codex: dispatched by the caller as the second leg; not this leg's to run or consolidate
CONFIRMED: B1 B2 B3 B4 | M1 M2 M3 M4 M5 | m1 m2 m3 m4 m5 | C1-C19
REFUTED:   R1 R2 R3 R4 R5 (my own hypotheses, killed against the code and runtime)
OUTSTANDING: none for this leg.
```

Subject: `tasks/deploy-batch-2026-09-01.md` at commit `7b21df8f` (verified = HEAD of `main`).
Reviewed read-only. Nothing deployed, restarted, or written outside this file.

---

## VERDICT

**REJECT.** Not because the deploy is unsafe to run - the code is in good shape and every
mechanical gate I could run against it passes - but because **the manifest's model of what this
deploy changes is wrong in its headline, and four of its twelve acceptance criteria therefore
score nothing.** The single fact that breaks it: the product containers were **restarted on
2026-08-31**, so all four `config/` arms are *already in force in production right now*. The
manifest is written throughout as though they fire at the recreate. Fix sections 2.1, 2.4, 4.4,
4.10 and the rollback note in 7, and this becomes an APPROVE.

Council status: **this is one leg of two.** A Codex leg was dispatched by the caller against the
same artifact; this document is the Opus leg only and was written before any Codex output was
read. Consolidation is the caller's step.

**Cull:** 22 raw findings -> **14 verified** (4 blockers, 5 majors, 5 minors), **5 refuted**
against the code or the runtime, **3 resolved as confirmed-correct**.

---

## BLOCKERS

### B1. Criterion 4 names a log field that does not exist. It can neither pass nor fail.

**Claim** (§4.4, which §2.1 nominates as "the crisp acceptance check for this whole group"):

> 4. **`emission_check` reports `thr=0.36` on GC, `thr=0.88` on ES, `thr=0.32` on NQ.** Any 0.6
>    means the config arms did not take.

**Refuted.** The structlog key is `threshold`, not `thr`, and production logs JSON.

- `src/booksmart/episodes/runner.py:747-759` emits `"episodes.emission_check"` with
  `threshold=decision.threshold`. There is no `thr` key in the record.
- `grep -rn "thr=" src/` matches only a `__pycache__` binary. No source match.
- `src/booksmart/config.py:451`: `log_format: LogFormat = LogFormat.JSON`.
- Live line from `booksmart-booksmart-1`, captured 2026-09-01T05:20Z:

```json
{"instrument": "GCZ6", "side": "SHORT", "emit": false, "enabled": true, "conviction": 0.208,
 "reason": "conviction 0.21 below 0.36", "conviction_met": false, "raw_conviction": 0.208,
 "threshold": 0.36, "fresh_type": "BREAK_ACCEPT", "at": "2026-09-01T05:19:58.996702+00:00",
 "event": "episodes.emission_check", "level": "info",
 "logger": "booksmart.episodes.runner", "timestamp": "2026-09-01T05:20:21.072576Z"}
```

- `Select-String -Pattern "thr=" -SimpleMatch` over 4,000 lines of live GC log: **0 matches.**

The substring test matters: `"threshold"` does **not** contain `thr=`, because `thr` is followed
by `e`. A grep written from this criterion returns zero for `thr=0.36` *and* zero for `thr=0.6`.
Both the pass arm and the fail arm return nothing.

**Provenance, which is the instructive part.** `thr=0.6` is real prose from `ec9481f5`'s own
commit body ("Every emission_check line in a 24 hour capture ... reports thr=0.6"). It is the
author's abbreviation, not a field name. The manifest lifted it into a binary criterion where it
reads as a literal log string. The log line exists; the field it names does not.

**Correction.** Replace with a runnable command:

```powershell
docker logs --tail 4000 booksmart-booksmart-1 |
  Select-String '"event": "episodes.emission_check"' | Select-String '"threshold": 0.36'
```

and the ES `0.88` / NQ `0.32` equivalents. But see B2: even corrected, this criterion cannot fail.

---

### B2. All FOUR config arms are ALREADY LIVE. The manifest's central mechanism claim is false, and criteria 4 and 10 are inert.

**Claims.** §2 preamble: "All four are already inside the containers and cached out of the
running processes, so all four fire together at the recreate." §2.1: "the config half ... is
cached out of the running processes, so it fires at the recreate alongside the code" and "After
the recreate those lines must read 0.36 on GC, 0.88 on ES, 0.32 on NQ. If they still read 0.6,
the config did not take." §2.4: "the running ES container keeps 4000 until it is restarted, which
is why this fires at the recreate rather than already being live."

**All refuted by measurement.** `docker inspect <c> --format '{{.Created}}|{{.State.StartedAt}}'`:

| container | created | **last started** |
| --- | --- | --- |
| `booksmart-booksmart-1` (GC) | 2026-08-27T22:25:02Z | **2026-08-31T07:20:54Z** |
| `booksmart-booksmart-nq-1` | 2026-08-27T22:25:02Z | **2026-08-31T07:20:55Z** |
| `booksmart-booksmart-es-1` | 2026-08-27T22:25:02Z | **2026-08-31T08:36:40Z** |

Config commit times (`git log -1 --format=%cI`), every one earlier than the restart that follows:

| sha | committed (UTC) | already live? |
| --- | --- | --- |
| `3f89faba` GC breaker | 2026-08-27T22:33:57Z | yes |
| `a9214d83` thresholds | 2026-08-28T09:20:07Z | yes |
| `ec9481f5` ES+NQ enable | 2026-08-28T12:41:24Z | yes |
| `fef9060c` ES 5m bar | **2026-08-31T08:12:49Z** | yes - ES restarted 24 minutes later |

**Directly observed from all three live processes** (last `emission_check` line each):

| product | `enabled` | `threshold` | manifest's "after the recreate" target |
| --- | --- | --- | --- |
| GC `GCZ6` | `true` | **0.36** | 0.36 |
| ES `ESU6` | `true` | **0.88** | 0.88 |
| NQ `NQU6` | `true` | **0.32** | 0.32 |

**The fourth arm has a decisive control, so it needs no inference about caching.**
`conviction_threshold: 0.88` (line 186) and `followthrough_5m_threshold: 1500` (line 48) are
**both in the same file**, `config/templates/es-draft.yaml`. The live ES process demonstrably
parsed that file after both edits, because it prints `"threshold": 0.88`. The same parse
returned `1500`. The mount is live and the container sees it:

```
docker exec booksmart-booksmart-es-1 grep -n followthrough_5m_threshold /app/config/templates/es-draft.yaml
48:  followthrough_5m_threshold: 1500   # [fire-ratio 0.68 vs the 1m stage, ... D130, D475]
```

**Consequences.**

1. **Criterion 4 cannot fail.** It already passes on all three products before the window opens.
   Worse: it would still pass if `deploy.ps1` never recreated a single container, because the
   *currently running* processes print those values. This is exactly the "criterion that cannot
   fail is worse than no criterion" case, and it is the manifest's own nominated headline check.
2. **Criterion 10 (ES 5m alert rate) is inert as a deploy check.** The 1500 bar has been live
   since 2026-08-31T08:36Z. A rate measured after the window measures a config that was already
   in force for a day; it cannot separate "the deploy took" from "nothing happened". Keep it as a
   D475 calibration follow-up, but it is not an acceptance criterion for this deploy.
3. `fef9060c`'s own commit body sentence ("the running ES container keeps 4000 until it is
   restarted") was true when written at 08:12:49Z and was overtaken 24 minutes later. The
   manifest quotes it as still-current.

**Correction.** Rewrite the §2 preamble and the §2.1/§2.4 mechanism sentences to state that all
four arms are already in force, with the `StartedAt` timestamps as evidence. Re-run the
`StartedAt` measurement at the window: a further restart does not change the conclusion, but a
rebuild changes which code is paired with it.

---

### B3. §2.1's headline row is wrong about which leg is new, and it hides a live half-state that is in production right now.

**Claim** (§2.1 table): `8b21ba2c` | "feat(bias): send an emission to the board and to Telegram" |
expected visible change: "**a new class of Telegram message**". And §2.1's heading: "episode
emissions go live on all three products **for the first time**".

**Refuted.** The Telegram leg is **already wired in the running image**. `git show 8b21ba2c`
shows the diff replaces an existing argument:

```diff
     emission_service = EpisodeEmissionService(
         max_per_session=bias_ledger.config.max_emissions_per_session,
-        deliver=bot.broadcast_signal,
+        deliver=fan_out(bot.broadcast_signal, _ws_deliver),
     )
```

`deliver=bot.broadcast_signal` is the **pre-existing** value. Confirmed inside the running
container (`/app/src` is image content, not a mount - `docker inspect` shows only `config`,
`data` and `skills` mounted):

```
docker exec booksmart-booksmart-1 grep -n -A4 "emission_service = EpisodeEmissionService" /app/src/booksmart/main.py
3428:    emission_service = EpisodeEmissionService(
3429-        max_per_session=bias_ledger.config.max_emissions_per_session,
3430-        deliver=bot.broadcast_signal,
3431-    )
docker exec booksmart-booksmart-1 grep -c "def fan_out" /app/src/booksmart/signals/episode_emission.py
0
```

So what `8b21ba2c` adds is the **WebSocket/board leg**, not the Telegram class. Combined with B2:
**the emission gate is armed, at its final thresholds, with a live Telegram delivery path, in
production, and has been since 2026-08-31.**

**The part the manifest does not say at all, and it is the real risk in this window.** Three of
the fixes that make an emission behave correctly are **not** in the running image. Each is listed
in §2.1 as a post-deploy improvement; each describes a defect that is **live now**:

| sha | manifest's "expected visible change" | what that means about production TODAY |
| --- | --- | --- |
| `64b04b51` | "an emission no longer suppresses a real AI signal after a restart; D458" | an emission **does** suppress a real AI signal after a restart |
| `eedcd42c` | "Signal Lab shows EMISSION, not a permanently ACTIVE signal with no geometry; D460" | the Lab **does** show a permanently ACTIVE signal with no geometry |
| `d4ee1380` | "a live emission reaches the chart and board fully populated instead of looking like a failed-load signal" | it **does** look like a failed-load signal |

The cooldown one is verified against the deployed code, and it is the one that touches the
trading path. `git show 64b04b51` says `get_latest_signal` must exclude EP-prefixed rows so
`_rehydrate_directional_cooldown` restores a real AI signal. The running image has no such
filter:

```
docker exec booksmart-booksmart-1 grep -n -A22 "def get_latest_signal" /app/src/booksmart/signals/repository.py
...
132:                await db.execute(
133:                    select(SignalModel)
134:                    .where(*product_scope(SignalModel.instrument, instrument))
135:                    .order_by(SignalModel.generated_at.desc())
```

Only `product_scope`. No EP exclusion. So if an emission fires before the window, it becomes the
cooldown anchor on the next restart and suppresses a genuine AI signal - a *missing* trading
signal, caused by config that shipped ahead of its image.

**It has not fired yet, and that is luck rather than design.** Across 4,000 log lines per
container: `"emit": true` count is **0** on all three. Max conviction seen against threshold:
GC 0.2635 / 0.36, ES 0.4476 / 0.88, NQ 0.2506 / 0.32. GC and NQ are within ~0.07-0.12 of firing.

**This is the 2026-08-14 `{{svi_gate}}` incident shape** - a `config/` edit ahead of the image
that reads it - which AGENTS.md names as a premise trap and which the manifest itself cites in
§5 as a hazard for a *future* edit. It does not notice that the same thing has **already
happened** with the emission arms.

**Correction.** (a) Change the `8b21ba2c` row to "the board/chart leg; Telegram delivery was
already wired". (b) Re-title §2.1: the gates are already live; this deploy connects the board leg
and lands the three correctness fixes. (c) Add the current half-state as a stated pre-window
condition, which makes this deploy *more* urgent rather than less - it is the fix for a live
defect, not the introduction of a new risk.

---

### B4. §5's config edit is a one-way door with respect to §7's rollback, and §7 does not say so.

**Claims.** §5: write `monitoring_critical: 24088` into the three profile YAMLs "after the image
is live, and only then". §7: "**Python:** the `:rollback` image tag, or `git revert` of the named
commit" and "**Config:** the four arms ... revert by editing the YAML back".

**The interaction is unstated and it disarms the documented recovery path.** Verified:

1. The `monitoring_critical` category is introduced by `f9344157` (§2.5), which is *in this
   batch*. `git show f9344157 -- src/booksmart/products/profiles.py` adds the key and moves the
   comment from "15 canonical delivery categories" to 16.
2. The running image does **not** know it:
   `docker exec booksmart-booksmart-1 grep -c monitoring_critical /app/src/booksmart/products/profiles.py` -> **0**
   (and **0** in `/app/src/booksmart/telegram/bot.py`).
3. An unknown category is a hard raise. `products/profiles.py:244-253`, `_parse_threads` (called
   by `_parse_delivery`): `unknown = sorted(set(data) - set(DELIVERY_CATEGORIES))` then
   `raise ProfileError(...)`. `ProfileError` subclasses `ValueError` (`:85-86`).
4. `config/` is a live bind mount from this working tree, confirmed by
   `docker inspect booksmart-booksmart-1`. **Rolling back the image does not roll back the config.**
5. Neither rollback path touches `config/`. `scripts/deploy.ps1 -Rollback` (`:409-445`) retags
   `:rollback` -> `:latest`, calls `Restore-SpaDist`, `up -d`, `Recreate-Caddy`. The automatic
   health-gate rollback (`:615-664`) does the same. No config revert anywhere.

**So once §5's edit is made, `deploy.ps1 -Rollback` brings up an image that cannot parse the
profile.** All three products raise `ProfileError` at load and crash-loop. And the script's own
recovery arm then fires: `:652-658` re-watches for ~45s, finds the rolled-back stack unhealthy,
prints "ROLLBACK ALSO FAILED" and **stops the whole stack**.

The exposure window runs from the §5 edit until the next successful deploy, after which
`:rollback` is snapshotted from a container that does know the category (`:483-498`). That window
is exactly the period this manifest governs.

**The same one-way property applies to §7's other offer.** "`git revert` of the named commit" -
if the named commit is `f9344157`, reverting it while the profiles carry `monitoring_critical`
crash-loops all three products for the same reason.

**Correction.** §7 gains an explicit ordering rule: **revert the profile YAMLs before any image
rollback, and never revert `f9344157` while the key is present.** §5 gains the note that making
the edit disarms the rollback until it is undone. Better still, make §5 its own window with its
own rollback line rather than a tail on this one.

---

## MAJORS

### M1. §2.5 quotes two numbers from a line and drops the third, which is 91% of the distribution.

**Claim** (§2.5): "Eight days of samples hold **157** in the 60-90s band and **209** in 90-180s,
and the feed is chronically late in US afternoons."

**Source line, `tasks/monitoring-criticals-2026-08-31.md:138-139`:**

> Eight days of `bridge.feed_age_seconds` samples (values < 50000): 45-60s: 93; 60-90s: 157;
> 90-180s: 209; **>180s: 4,165.**

The `>180s: 4,165` bucket is omitted. It is not incidental - the new WARNING rule carries
`"ceiling": 180` and `service.py:1140-1142` sets `violated = False` above it, so **those 4,165
samples are exactly the ones the WARNING is silent for**. Quoting 157+209 alone presents the
WARNING band as the operating regime when it is 366 of 4,624 elevated samples, about 8%.

Independently re-measured against `public.system_metrics` (`component='bridge'`,
`metric_name='feed_age_seconds'`, `value < 50000`, last 8 days), which reproduces the shape:

| instrument | samples | median gap | in-band 60-180s | **above ceiling >180s** |
| --- | --- | --- | --- | --- |
| ES | 14,558 | 36.2s | 389 | **4,379** |
| GC | 14,549 | 36.1s | 388 | **4,286** |
| NQ | 14,441 | 36.2s | 390 | **4,335** |

**Correction.** Quote all three buckets, and say that the ceiling makes the WARNING silent for
the largest one.

### M2. Criterion 11 is one-sided where the analogous criterion 10 is two-sided, so a WARNING flood cannot fail the window.

**Claim** (§4.11): "A feed-age WARNING fires at some point. Silence for a week, given the chronic
afternoon lateness, means the tier is not wired rather than that the feed got better."

The premise is sound - I verified it (C13) - but the criterion only detects **silence**. Compare
criterion 10, which is explicitly two-sided ("Near-silence means the config did not take; a flood
past the 1m rate means 1500 is too low"), and criterion 5, which bounds CRITICALs ("no CRITICAL
storm in the first hour"). Nothing bounds WARNING volume.

That gap has a size. Counting consecutive in-band runs with a 120s gap guard over the last 8 days:

| instrument | in-band runs | **runs >= 120s sustain** | longest run |
| --- | --- | --- | --- |
| ES | 77 | **28** | 1,319s |
| GC | 73 | **29** | 1,330s |
| NQ | 79 | **29** | 1,399s |

That is ~3.6 qualifying runs per product per day, so roughly **11 new WARNING pages a day across
the three products** on a topic that has had zero from this key - and more, because
`service.py:1171-1172` deletes the sustain state and starts a cooldown after firing, so a 1,300s
run can fire more than once. The manifest's "Expect WARNINGs that have never fired before, and do
not read them as a fault" is directionally right and quantitatively silent.

**Correction.** Give criterion 11 an upper bound as well as a lower one, from the measured rate:
"expect roughly 3-5 per product per day; materially more means the sustain or the ceiling is
wrong."

### M3. §3 attributes the store-version move to four shas, two of which are test-only, and omits the two that set the shipped values.

**Claim** (§3): "`50671623`, `11db83d0`, `b4990e48` and `568d875f` move the store version and
derive it from the defaults rev."

Measured subjects:

| sha | subject | moves a version? |
| --- | --- | --- |
| `50671623` | fix(chart): migrate the persisted chart slice | yes |
| `11db83d0` | fix(chart): derive the store version from the defaults rev | yes |
| `b4990e48` | test(chart): widen the corrupt-blob arm to null shapes | **no, test only** |
| `568d875f` | test(chart): pin the migration guard at the function | **no, test only** |

The commits that actually set the values in the range, found with `git log -S`, are **not named**:

- `0d1e628d fix(chart): default the resting-order column on` -> `OVERLAY_DEFAULTS_REV = 3`
- `56483a81 feat(chart): put the heatmap behind a chart setting` -> `CHART_SETTINGS_VERSION = 2`

**Correction.** Name `0d1e628d` and `56483a81`; keep the other four as supporting.

### M4. §3's migration risk is vaguer than the truth, and the precise version is worse: exactly one toggle resets, it resets ON, and it lands into a change that makes it much denser.

**Claim** (§3): "a trader who had customised toggles may find them reset."

**Measured, and it is narrower and sharper than that.** The deployed bundle
(`frontend/dist/index.html` mtime `2026-08-27T22:24:33Z`, base commit `809841c8`) carries
`OVERLAY_DEFAULTS_REV = 2`; HEAD carries `3`. `overlaySettings.ts:211,223`:

```ts
const revCurrent = p.defaultsRev === OVERLAY_DEFAULTS_REV;
...
cob: revCurrent ? bool(p.cob, d.cob) : d.cob,
```

So a stored blob at rev 2 has its `cob` value **ignored and forced to the default, which is
`true`**. Every other field is rebuilt field-by-field and preserved: `lqm` is protected by its own
`LQM_REBASE_REV = 2` floor (`:212,225`), `pinsGear.bias` resolves to `false` through the `pn`
spread, `pinsGear.news` to `true`. On the chart store, `migrateChartSettings` maps every product
through `withChartDefaults`, preserving each scalar and defaulting only the new `heatmap` to
`false`.

**So the honest statement is: exactly one toggle is reset, `cob`, and it is forced ON.**

**And it composes with a change listed two sections away that the manifest never connects to
it.** §2.3's `95e23ff1` opens the display path: `cob.py` gains `display_cob_config(config)`
returning `replace(config, block_min_size=1, max_blocks=120)`, up from a five-block cap at the
signal floor. The client-side floor the commit says is now "the only size floor" defaults to
`cobGear.minBlockSize: 0` (`overlaySettings.ts:164`).

Net effect for a trader who deliberately turned the COB column off because it was noisy: **the
deploy turns it back on, and it now draws up to 120 blocks down to size 1 instead of 5 blocks
above the signal floor.** Two listed changes, each individually accurate in the manifest,
interacting in a way neither section mentions.

**Correction.** Say which toggle resets and in which direction, and cross-reference §2.3 from
§3's structural risk 1.

### M5. Criterion 6 sits in the at-the-gate list but cannot be answered at the gate.

**Claim** (§4.6): "A monitoring alert, when one fires, carries its product tag in the header."

The mechanism is real and I confirmed it (C11). But criteria 1-9 are scored at the gate and 10-12
"over the first full session". Criterion 6 is conditional on an alert firing, which is not
guaranteed in the gate window; its own wording ("when one fires") concedes this. As placed it
either gets skipped or gets scored "pass" vacuously.

**Correction.** Move criterion 6 into the 10-12 group, or pre-verify it in the window with a
forced alert path rather than waiting on a real one.

---

## MINORS

- **m1. §5 attributes the raise to the wrong function.** "`_parse_delivery` is strict, so an
  unknown thread category raises `ValueError`." The check is in `_parse_threads`
  (`profiles.py:244-253`), which `_parse_delivery` calls at `:274`. The behaviour claim is
  correct, including "ValueError" - `ProfileError` subclasses it (`:85-86`). Anchor on
  `_parse_threads`.
- **m2. §1's "All paths, any file 568" is already 581 at HEAD.** `git log --oneline --since=... |
  wc -l` returns 581 at `7b21df8f`. The row is labelled "ignore" and §1 warns it rots, so this is
  cosmetic - but it means the section-1 table was already stale at the commit that shipped it,
  which slightly undercuts "the manifest is written AS work lands".
- **m3. §2.5's 157/209 are not stated as per-product.** My re-measurement returns ~389 in-band per
  instrument, ~1,167 pooled, against the quoted 366. The quoted figures reconcile as roughly one
  product's counts. Say which.
- **m4. §5's precondition is supplied by `f9344157` in §2.5, and the two are never linked.** §5
  says the edit needs an image that knows the category; §2.5 lists the commit that adds it without
  noting that role. That link is what makes B4 legible.
- **m5. The 28 and the 261 are not disjoint, and §7's two rollback levers do not cover the
  overlap.** Set-intersecting the two commit lists returns **2**: `ae9bed1c` and `2d2f8514`. Both
  ship backend *and* frontend files - `ae9bed1c` touches `src/booksmart/ai/mech_dimensions.py`
  plus `frontend/src/features/intel/specialists/PanelNow.tsx` and `specialists.css` (this is where
  "ConfidenceBar removed" comes from; confirmed gone by grep over `frontend/src` and `src`). So
  the batch is 287 distinct commits, not 289, and more usefully: §7 presents "Python: `git revert`
  of the named commit" and "Frontend: `frontend/dist.rollback`" as two independent levers, but a
  targeted revert of either of these two needs **both** an image rebuild and a frontend rebuild,
  and `dist.rollback` only restores the whole previous build rather than one commit's worth.
  Neither lever alone delivers it. This also cuts against §3's "the frontend acceptance rows are
  theirs to supply": two frontend changes have their acceptance rows in §2.3 instead.

---

## REFUTED (my own hypotheses, killed before reporting)

A review that refutes nothing has not looked hard enough. These five were real suspicions that
did not survive contact with the code or the runtime.

- **R1. `main.py:3416` `delivery_threads["monitoring_critical"]` KeyError at startup.** It is a
  bare subscript and the profiles do not carry the key, so this looked like a guaranteed
  crash-loop on the new image. **Refuted:** `resolve_delivery_threads` (`profiles.py:381-406`)
  iterates all 16 `DELIVERY_CATEGORIES` and writes `None` for any absent from the whitelist.
  Executed against the real profiles: all three load, `monitoring_critical=None`.
- **R2. `f6b77ef3`'s new `raise ValueError` in `LedgerConfig.__post_init__` crash-loops products
  against live config.** A new fail-at-load validation running against templates the old image
  accepted is the reverse of the 2026-08-14 hazard. **Refuted by running it:** all three templates
  pass at **4.64x** margin (`eps=0.005`, `hl=1800`, `smallest=0.025`, `survival=4179.5s`,
  `fresh_window=900`). This also pre-verifies criterion 3.
- **R3. `frontend/dist.rollback` pairing broken by a stray bare `npm run build`.** **Refuted:**
  `dist.rollback/index.html` is `2026-08-26T06:24:39Z` and `dist/index.html` is
  `2026-08-27T22:24:33Z` - correct one-deploy-back pairing.
- **R4. The forward path swaps `dist` without force-recreating caddy.** **Refuted:**
  `Swap-SpaDist` at `:583`, `up -d` at `:585`, `Recreate-Caddy` at `:591`.
- **R5. The §2.6 "no behaviour" commits carry behaviour.** **Refuted by a token-identity check** I
  wrote independently: tokenised every modified `.py` in `5d9d96d2`, `6c9d266d`, `5e02ccf9` before
  and after, dropping comments and layout tokens. Token counts identical in all 15 files; every
  differing token is a `STRING`. The manifest's claim holds.

---

## CONFIRMED-CORRECT

The manifest's value is in what survived checking, and most of it did.

| # | claim | verification |
| --- | --- | --- |
| C1 | 28 Python image-path commits | Dockerfile-derived path list (`alembic alembic.ini config pyproject.toml scripts skills src` + `Dockerfile`); `git log --oneline --since` -> **28**, and all 28 shas appear as manifest rows |
| C2 | 261 frontend commits | `git log --since -- frontend \| wc -l` -> **261** |
| C3 | **0 alembic migrations** | `git log --since -- alembic/versions \| wc -l` -> **0**. The claim the batch's defensibility rests on |
| C4 | image built `2026-08-27T22:24:48Z` | `docker image inspect booksmart-booksmart --format '{{.Created}}'` -> `2026-08-27T22:24:48.258227692Z`, exact |
| C5 | `frontend/dist` built `2026-08-27T22:24:33Z` | `index.html` mtime -> `2026-08-27T22:24:33.222450Z`, exact |
| C6 | exactly four commits touch `config`/`skills` | `git log --since -- config skills` -> exactly `fef9060c ec9481f5 a9214d83 3f89faba`. No `skills/` change at all, so no `{{token}}` hazard |
| C7 | GC 0.36, ES 0.88, NQ 0.32 | grep of the three templates; and the live processes print them |
| C8 | `CHART_DEFAULTS.heatmap = false` | `chartSettings.ts:35` |
| C9 | `cob: true`, `pinsGear.bias: false`, `pinsGear.news: true` | `overlaySettings.ts:156,169` |
| C10 | store version derived from the defaults rev | `overlaySettings.ts:152` `OVERLAY_STORE_VERSION = OVERLAY_DEFAULTS_REV` |
| C11 | every alert names its product | `formatters.py` `format_monitoring_alert(..., instrument=None)` builds `f"{instrument} MONITORING ALERT - {upper}"` when set |
| C12 | criterion 8: topic 24088 unset, criticals still go to monitoring | `bot.py:685-688` falls back rather than suppressing; `resolve_delivery_threads` returns `monitoring_critical=None` for all three profiles |
| C13 | criterion 11's premise (a WARNING will fire) | 28-29 sustained in-band runs >= 120s per product over 8 days (gaps-and-islands query on `public.system_metrics`) |
| C14 | §7 auto-rollback is stack-wide, `deploy.ps1:36-39` | exact, verbatim: "an NQ-only crash-loop now reverts GC too" |
| C15 | §7 caddy force-recreated on the swap, inode reason | `deploy.ps1:399-403`, called at `:591` (forward) and `:441`/`:647` (rollback) |
| C16 | §6 blocker: cause and fix direction | test reproduces `assert 0 == 1`; `refresh(self, mid)` takes no `now` (`historical_levels.py:245`) while `compute(self, mid, now=None)` does (`:259-261`), so the suggested fix is available exactly as described |
| C17 | §2.4's diff, §2.3's `95e23ff1` | `4000 -> 1500` one-line change; `display_cob_config` -> `block_min_size=1, max_blocks=120` |
| C18 | no live-from-the-tree script touched | `git log --since -- scripts/docker_autoheal.ps1 scripts/pg_backup.ps1 scripts/run_hidden.vbs scripts/deploy.ps1 scripts/hooks/` -> **empty**. Only `de_population_census.py`, `replay_emission_decision.py`, `replay_signal_construction.py` change. Confirmed negative by grep, not by graph |
| C19 | **§6's suite counts, exactly** | `PYTHONPATH=src python -m pytest tests -q` -> `1 failed, 7209 passed, 27 skipped in 601.50s`, and the single failure is the named test. The manifest says "1 failed, 7,209 passed, 27 skipped" |

Also pre-verified for criterion 3: all three profiles parse and all three ledger configs construct
under the **new** code, so the profile/template half of "no `ValueError` at startup" is already
answered green.

---

## OPEN QUESTIONS

- **Does §2.1's "roughly one emission per product per day" survive the p99 fit?** The three live
  processes produced 0 emissions in ~22 hours with max convictions well under threshold (GC
  0.2635/0.36, NQ 0.2506/0.32, ES 0.4476/0.88). Consistent with a p99 gate, but one day is not a
  test of it. Neither confirmed nor refuted.
- **Is the WARNING ceiling handoff clean under a rising feed?** `service.py:1140-1142` sets
  `violated = False` above 180s and `:1175` pops the sustain state on non-violation, so a feed
  climbing through the band resets the WARNING clock as it crosses 180 and hands to the CRITICAL.
  That reads as intended, but I found no test pinning the handoff and did not construct one.

---

## WHAT I COULD NOT CHECK

- **The 261 frontend commits individually.** I verified the count, the six default values, the
  store-version transition and the named migration shas. I did not read 261 diffs, and §3 itself
  defers its acceptance rows to the peer session, so the frontend half is the least-reviewed part
  of this report.
- **Telegram state.** Criterion 8's "topic 24088 is still EMPTY" needs the Telegram client. I
  confirmed the *code* cannot route there (thread id resolves `None` on all three profiles), which
  is the mechanism but not the observation.
- **`.env.prod` contents.** Per the standing rule I checked names only (`LOG_FORMAT` present at
  line 160) and never rendered the file; `docker compose config` was not used in any form. §1's
  D340 mtime I took on the manifest's word, but I did confirm all product, watchdog and bridge
  containers were created `2026-08-27T22:25`, after the stated `2026-08-20T12:09:59Z` write, so
  nothing is staged.
- **Anything requiring the deploy to actually run.** Read-only throughout: no build, no recreate,
  no restart, no write under `config/`, `skills/`, `frontend/dist` or `scripts/`.
