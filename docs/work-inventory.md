# BookSmart Terminal — Consolidated Work Inventory

**This is the single source of truth for planned work.** It supersedes and replaces:
- `docs/backend-work-order-2026-07-21.md` (the six data-integrity defects)
- `docs/pending-work-inventory-2026-07-23.md` (the full backend/frontend/infra inventory)

Both are now redirect stubs. **Defects** live separately in `docs/bug-register-2026-07-24.md` —
this document is *planned work*, not a bug list. Read from BOTH the frontend and backend sessions.

> 👉 **Starting work? Go to [▶ EXECUTION ORDER](#-execution-order-set-2026-07-25--start-here).** It
> sequences **both** this inventory and the bug register into 9 phases, and it is the only place the
> cross-document ordering exists. Gate 0 is fully ruled — nothing is waiting on the operator. *(2026-07-26 close-out: the operative waits are the D53/#80 ratification and S25/S17's external Rithmic answer — see the Phase 4 note.)*

> 📎 **Sprint inventory, 2026-07-26:** `docs/work-inventory-ui-2026-07-26.md` holds the UI /
> last-session-fallback sprint (operator's 11 screenshot observations). It does **not** supersede this
> document — it is one bounded surface. Its P0 (U1) was this register's **S43 / task #75**; it is now
> **RULED not a defect** (D-U5, 2026-07-26) — the "dead publishers" were measured off
> `ws_replay_state.json`, whose writer only reached production 1h39m after that week's last close, so
> the file held a fossil rather than a record. The live ring was healthy (ES served 517–554-frame
> replays through Friday against a 500-frame `TRADE` maxlen). **S43 closes with no code change**,
> pending one confirmatory re-measure after the next open. Full evidence in the sprint inventory.

**Consolidated:** 2026-07-24. **Branch:** `main` (`symbol-agnostic` merged as `075b626` and retired —
branch new work from `main`).

---

## 📋 DECISION LOG — 2026-07-25 autonomous session

Operator granted full autonomy ("where a decision is needed go with the recommendation and make a
record of that decision"). Every judgement call made without asking is recorded here, with its
reasoning, so it can be reversed on inspection rather than rediscovered.

| # | Decision | Reasoning | Reversible? |
|---|---|---|---|
| **D1** | **SVI clock threshold 600s → 1800s** (`context_engine.py`). | Operator-approved. 600s sat between GC's p50 (440s) and p75 (722s), grading ~1/3 of normal operation stale and gating SVI out of the panel. 1800s flags 1.5–3.6% instead of 18–34% and still catches every p99 stall. **Changes live emission** — directional regimes become more reachable. | Yes — one constant. |
| **D2** | **`GCM6:COMEX` NOT purged** alongside GCV6. | GCM6's range (05-18→05-26) is when June genuinely *was* front-month, so those rows are real history. GCV6's range (07-19→07-23) matches the premature-roll incident exactly. Purging both would have destroyed legitimate data to remove contamination. | No — deletion is irreversible, hence the care. |
| **D3** | **Two prose GCV6 mentions retained** (`market_briefs.content`, `staging_specialist_findings.report`). | These are LLM output recording what the system *said at the time*. Rewriting them would falsify the historical record; they are not identifier contamination. | n/a — retained. |
| **D4** | **123 orphaned retired-specialist rows retained**, consumers made roster-aware instead. | Same principle as D2/D3. Querying that table and getting `flow_analyst`/`buysell_program` back caused a real analysis error this session — the durable fix is that readers filter to the live roster, not that history is erased. Deleting would remove the evidence without removing the failure mode. | n/a — retained. |
| **D5** | **No site-level Caddy access log re-added** after the S28 fix. | The global filter alone closes the leak. A site-level `log` would newly enable access logging (off by default) with no rotation configured, on a host with documented disk/RAM pressure and recurring Docker wedges. Fixing a security bug should not introduce an unbounded log. | Yes. |
| **D6** | **`_ERROR_MESSAGE_MAX = 2000`** in `attempts.py`, vs `brief_failures.py`'s 500. | These rows capture raw provider exceptions, which can carry an entire HTML body; useful detail is often past 500 chars. Truncation placed in the *writer* so both `PIPELINE_ERROR` sites are bounded by construction rather than by remembering to slice. | Yes. |
| **D7** | **M1 `no_call` fix deferred to the Sunday 18:00 ET reopen.** | The defect is non-deterministic (different product each restart), the observation window after the last restart was ~45 min, and there are zero specialist rows to observe with the market closed. Writing it blind is the exact failure mode that produced the retired-`flow_analyst` error. | Yes — resumes Sunday. |
| **D8** | **Bug register S32 rewritten, not just annotated.** | Its core claim ("ES specifically fails") was measurably wrong and `svi_metrics` was unaffected on all three products. Leaving a wrong HIGH finding in place would keep mis-sequencing the work. | Yes. |
| **D9** | **`specialist_concurrency = 8` value left unchanged**; only its stale "8-key roster" comment corrected. | The 8 is a semaphore bound, not a roster count. Changing live concurrency tuning is out of scope for a comment fix. | n/a — no change. |
| **D10** | ⏳ **QUEUED — restore `qwen3.7-plus@alibaba` as micro's FIRST fallback**, free nemotron behind it. | Live probe proved Alibaba is **funded and responding** while DeepSeek (the primary for all three legs) is **402 dead**. Micro currently falls back to free-tier nemotron only. Micro *creates the signal text*, so it is the leg where model quality matters most — a funded, higher-quality fallback should sit ahead of the free backstop, not be replaced by it. **Deferred solely because an agent held `.env.prod`** at decision time; not a change of mind. | Yes — env key. |
| **D11** | **Providers probed from inside the container** using the app's own env, printing only HTTP status. | The only way to test funding without a key ever reaching the transcript. Standing constraint: `.env.prod` holds live Telegram tokens and DB passwords and must never be echoed. | n/a. |
| **D12** | **S27 fixed by STAGGERING the per-product calendar minute** (GC 5 / ES 12 / NQ 19), not by single-ownership. | Root cause is three processes on one IP hitting one rate-limited URL at a hardcoded `minute=5`. The stagger is ~4 lines, removes the self-inflicted burst immediately, and **does not prejudge** the fetch-ownership ruling that S05 needs. Unknown products keep minute 5 so a new product is never silently starved of a refresh. | Yes. |
| **D25** | **S05 fetch-ownership RULED: single-owner fetch, shared read** — and implemented in two phases, writer first. | I had deferred this as "needs a design ruling" when I was already authorised to make it. The ruling: **all-fetch is the topology that caused S27** — the ForexFactory limiter is per-IP over a window, measured, so concurrent fetchers cannot work no matter how they are spaced. Phase 1 (done): wire `upsert_news_item` into `daily_refresh`, which fixes S05's literal defect — the store had **zero** production callers, so `news_items` was permanently empty and every read surface over it silently returned nothing. Phase 2 (queued): switch `news: fetch` instances to READ the shared table instead of fetching. Split because populating the table is a **prerequisite** for reading it, and shipping the write half alone is independently correct and low-risk, whereas the read half changes `EconomicCalendar`'s data source. | Yes. |
| **D26** | **S12 `instrument` left NULLABLE with a partial (66-71%) backfill.** | The rest have no matching `staging_mech_directives` row and are genuinely unrecoverable. NOT NULL would require inventing a product label, and **a wrong label is worse than an absent one** for exactly the per-product analysis this column exists to enable. NULL means "not recoverable", not "unknown product". Validated: the new column reproduces the panel_id-join numbers exactly (ES svi 92.9%/104 warmup, NQ options 86.0%/88 no_call). | Yes. |
| **D27** | **S05 Phase 1 shipped as an explicitly PARTIAL commit, S05 left OPEN — three review findings deliberately deferred.** | Phase-1 review returned **fix-first**. Fixed now: the **blocker** (`payload={"url": …}` — `_row_to_event` prefers a non-empty `payload` dict, and every FF event has a `url`, so the fragment always won and every read-back lost name/country/impact/times: S05 in disguise), persist-after-scheduling over a `list()` snapshot, the store's own key helper, `first_seen_by`. **Deferred with reasons in-code:** (a) headlines have no writer — separate surface; (b) insert-only, because a blind `DO UPDATE` would break insert-wins arbitration (rowcount is 1 for updates too, so every instance would think it won) — and the stable natural key means a later update path heals existing rows, so waiting costs nothing; (c) time-revision duplicates need a ruling on genuine same-day/same-name repeats. Labelling the commit partial beats either overclaiming closure or holding a correct writer hostage to a ruling it does not need. | Yes. |
| **D28** | **Secrets: on-disk copies DELETED, rotation DECLINED by the operator, prevention moved into project `CLAUDE.md`.** | Live `.env.prod` values reached session transcripts. Operator declined rotation — recreating three Telegram bots plus Rithmic and five provider keys is real work, and the copies are local files. Accepted; deletion is partial mitigation and they were told so plainly (transcripts were already transmitted, so deletion cannot undo it). **Prevention is therefore the only real control**, and it went into project `CLAUDE.md` rather than memory **because subagents load `CLAUDE.md` and do not load memory** — and the leak came from a non-primary session. Root cause: Claude Code requires a Read before any Edit, so editing one value pulls the WHOLE file into the transcript; there is no safe way to edit `.env.prod` with the file tools. Deleted: `.env.prod.bak{,2,3}` plus two scratchpad copies (one with 97 vars / 12 credentials). | Rotation still available later. |
| **D29** | **B22 RC2 — the raw SVI divergence flag is now gated on the degraded flag.** | `inputs.svi_pressure_price_divergence` was read from RAW ctx svi and was NOT gated, unlike `_fstate(svi)` on the very next line of the same expression. A warmup-degraded SVI therefore could not CONFIRM a direction (the continuation gate needs a live `svi_state`) but could still VETO one — **during warmup SVI could only ever hurt**. Measured: R3 fired in 128/305 (42%) BALANCE directives while SVI was degraded on 92.9% ES / 84.2% NQ / 68.1% GC panels. The principle applied: if a specialist is too degraded to be trusted for evidence, it is too degraded to be trusted for a veto. A HEALTHY SVI still vetoes — the veto is narrowed, not removed, and there is a test pinning both directions. | Yes. |
| **D30** | **B22 RC1 — SVI demoted from absolute veto to confirming-not-mandatory, via a STRICTLY ADDITIONAL arm.** | `svi_state` is `_fstate(svi)` (None when degraded) and `flow_agreement` can never be COHERENT while SVI is degraded (fusion returns WARMING/vote 0), so **both** conditions of the continuation gate were unsatisfiable during warmup — a warming SVI forced BALANCE regardless of the rest of the panel. Measured by joining the fusion ledger to the directive on `panel_id`: **143 of 151 (94.7%) directional fusion verdicts discarded and emitted NEUTRAL**, including calls with 2 and 3 aligned dims. Design chosen for reversibility and blast radius: the original arm is **byte-unchanged** and still governs whenever SVI is healthy; the new arm is reachable **only** when `svi_state is None`, and demands MORE in exchange (≥2 aligned dims AND independent price-ladder agreement); R7 and R3 still block it. Mutation-verified 5/5 — including that weakening either new guard (dims≥1, or dropping the ladder) fails the suite, so the constraints are enforced, not decorative. Gated behind the two-model council because it changes live emission. | Yes — the new arm is one `or` clause. |
| **D31** | **B15b fixed on the UI side only; merge keyed on CONTENT, not `id`.** | The Telegram half needs a topic created (operator deferred) and should follow S10's dedup, so shipping the UI half alone is the separable, non-blocked piece. The merge cannot key on `id`: history derives `event_id` from the PK (symbol+ts+event_seq) while the live serializer uses a process-local counter, so the same print carries different ids in the two streams (D-H9) — an id-keyed merge would **double** every overlapping row rather than dedup it. Also pinned the ISO→epoch coercion in a test, because skipping it yields `ts: null`, which drops seeded rows from the 8H filter while the feed still looks populated. | Yes. |
| **D32** | **`AI_MICRO_FALLBACK_MODELS` restored to include `qwen3.7-plus@alibaba` — edited via targeted `sed` on the single key.** | An env change earlier on 2026-07-25 had removed the ONLY fallback with measured production success (241 completions) and left a proven-dead primary (`deepseek-v4-pro`, 0 successes since 07-22 08:00) followed by two **free-tier** OpenRouter models never exercised on this prompt. Confirmed against the live file and all three containers. Left the primary alone deliberately — `qwen3.7-plus` has 241 completions and 0 emissions (p≈0.18: suggestive, not significant), and changing the micro primary is a live-emission decision needing evidence Sunday will supply. Method matters: edited with `sed -i` on that one key, no Read, no copy, no `.bak` — the escape hatch defined in [[feedback-never-copy-env-files]], and verified afterwards that no backup file was created. | Yes. |
| **D33** | **B22 RC1+RC2 REVERTED after the two-model council returned FIX-FIRST. D30 is superseded — its central claim was wrong.** | D30 asserted the new arm "demands MORE in exchange". The council proved the opposite by execution: R1/R2/R4/R5 are all defined through `flow_long`/`flow_short`, which require `COHERENT` — mutually exclusive with the `svi_state is None` precondition of the arm (359/359 live degraded panels are WARMING). So **four of the eight §1.2 conflict rules are structurally unarmable on that path**, including the R1/R2 that RC3 (`344afd5`) had just re-armed everywhere else. My mutation battery was sound but scoped to the guards I wrote, so it could not see the rules the arm *bypasses*; two further mutants (`dims == 2`, `pt == "TRENDING_UP"`) survive, and `DRIFT_UP`/`DRIFT_DOWN` — the half of the ladder gate that does most of the production work — is untested. Second blocker: a healthy `cumulative_delta` with the OPPOSITE bias cannot block the arm (verified: `_DIM_OF_KEY` holds only liquidity/options/large_trades/volume_profile, so the delta read enters no alignment score), measured at **3 of 10 (30%)** of reaching panels. Third: it deviates from `tasks/mech-directive-build-sheet.md:175`, which the module header names as sole design authority, with no amendment. And the yield was **~6-9 briefs of 315**, not the 94.7% the headline implied — 107 of the 143 discarded verdicts are dims=1 and stay BALANCE regardless. Reverted rather than patched, because the better fix is upstream (see below) and the deviation needs an operator ruling either way. | Yes — diff preserved at `tasks/b22-rc1-rc2-council-rejected.patch`. |
| **D34** | **Proposed replacement for RC1: treat a degraded SVI leg as ABSENT in `fuse_flow_vote`, rather than adding an arm downstream in `mech_directive`.** | `fusion.py:218-220` short-circuits to `WARMING/vote 0` the moment SVI is degraded — *before* it inspects any leg. Yet the very next block (`:222-227`) already encodes the doctrine that "a leg with NO finding at all is genuinely absent — absence ≠ NEUTRAL — and does not break coherence", and `emerging_counts_lone_leg` already handles a LONE present directional leg. So a healthy, directional `cumulative_delta` is discarded by a special case that contradicts the module's own treatment of absence. Fixing it there restores flow votes through the **original, unmodified** gate: no sheet deviation, no disabled conflict rules, and the delta-opposition blocker cannot arise because coherence is computed over the legs actually present. NOT IMPLEMENTED — flags `emerging_enabled`/`emerging_counts_lone_leg` are live production behavior, so this needs an operator ruling first. Note 353 of 364 degraded SVI findings are **warmup**, which makes #68 (M1 specialist starvation) a candidate to dissolve B22 upstream without touching either module. | n/a — proposal only. |
| **D35** | **B15a closed WONTFIX (operator ruling: UOA is intentionally not sent to Telegram); S10 (#79) dropped from BLOCKER to LOW.** | Verified the suppression is inert everywhere else: `bot.py:316-320` returns False before building a payload (no fallback to the General topic), and `on_uoa_alert` persists **before** it broadcasts and discards the return, so no delivery outcome gates a write. UOA's other three consumers never touch the bot — WS live (`server.py:123`), the B15b cold-load hydrate reading `uoa_events` (`history_api.py:853`), and `UOASignalProvider`. S10's ~3.5% duplicates sit in `uoa_alerts`, which whole-repo grep shows has **no application reader at all** — written at `main.py:1182`, retention-swept at `:892`, read only by the offline `signal_lab/.../outcome_calibration.py --stream uoa_alerts`. Kept open rather than closed because that tool is exactly what would silently mis-measure UOA conviction against inflated counts. | Yes. |
| **D36** | **Telegram bot-token rotation CLOSED — operator declined, keep the existing bots.** | Asked twice on 2026-07-25; the second was unambiguous ("no need to rotate, just use those same bots"). The exposure is real and understood: `GC_/ES_/NQ_TELEGRAM_BOT_TOKEN` (`.env.prod:145-147`) were pasted in chat 2026-07-17 and sat in plaintext in the `telegram-topology-provisioned` memory until the 07-25 sweep redacted them. Recording it in that memory file too, with an explicit "do not re-raise" — a scheduled continuation prompt was still instructing me to surface this in every status summary, which is how a declined item turns into recurring noise. Practical note captured while checking: only the GC bot has live delivery (ES/NQ are `mode: observe`, suppressed at the choke point), so the blast radius was one bot, not three. | Yes — rotation remains available via BotFather at any time. |
| **D37** | **Deploy held Saturday night; test deploy Sunday morning — OPERATOR ruling, after I recommended a single Sunday-midday deploy.** | My recommendation was one deploy, frozen Sunday ~12:00 SAST. The reasoning stands and is recorded because the tradeoff will recur: market-closed is the argument FOR deploying (zero stakes, ~29h of slack before the Sun 18:00 ET reopen), but the three undeployed commits were all **dormant** with the market shut — S42 rescores emission with nothing emitting, S12p3 scopes staging reads with nothing staging, B15b hydrates UOA with no UOA flow. And the rehearsal argument was already spent: the 09:57 rebuild that morning had proved the build and warmed the layers. So a second rebuild bought nothing in between while adding a second Docker-wedge exposure on a host with 4.0 GB free of 15.7. **Also a correction: I had told the operator "seven commits and nothing deployed" — wrong.** The 09:57 images contained everything through `344afd5`; only three commits were actually undeployed, verified INSIDE the container (`floor: float = 2.0` still present, digest had no instrument scoping) rather than inferred from timestamps. Operator ruled a test deploy Sunday morning regardless, which is defensible — it finds a broken build path with a full day of slack. | Yes. |
| **D38** | **S43's badge is dated by the FRAME's own data time, not the state file's `saved_at`.** | Shipped as `saved_at`, which `_write_state_file` writes from `stop()` — i.e. container SHUTDOWN, structurally decoupled from when the data stopped moving, and always the NEWER of the pair. Measured on the live files: DELTA would have read 11.0h fresher than its data, PRICE_TICK **128.9h** fresher. The tooltip's "no live data on this surface since {when}" was literally false in both rows and erred in the one direction a staleness badge must never err — making dead data look current. Every restored frame carries its own `ts`/`timestamp` (9/9 verified) and `normalizeFrame` already coerces both to epoch seconds, so the true age was free on the client. Takes the OLDER of the pair, falls back to the stamp, and rejects a zero/negative own epoch so the badge can never date to 1970. | Yes — one function. |
| **D39** | **S43's badge NAMES the dead feeds and counts them, instead of reading as a transient alarm.** | It was written as "must never be permanent chrome". That claim is false as shipped: `BASE_TOPICS` carries `PRICE_TICK`, `OPTIONS_LADDER` and `KILLZONE_UPDATE` on every route, and all three have **no publisher at all**, so they restore marked and are never overwritten — GC shows it through live trading, indefinitely. I had told the operator it would "look alarming before it looks useful"; that was only true if it stayed informative. A standing badge with a WRONG date is noise; a standing badge naming which feeds are dead and how old each is remains a live inventory. The register sequences publish-side first (§S43 step 1-2 before step 3); the operator ruled ship-anyway with that known, so the mitigation is to make the standing case legible rather than to re-ask. When the publish side lands it reverts to transient with no wording change. | Yes. |
| **D40** | **The recorded "durable fix" for the blended follow-through walk was WRONG and is corrected in-docstring: partition by derived ROOT, not by `instrument`.** | I had recorded "~4 lines: partition the walk by `instrument`". The reviewer prototyped it: it does make the unscoped walk sound, but the stamp is contract-QUALIFIED (`GCQ6:COMEX`), so it partitions across a roll — a `GCM6` lean would never be resolved by a `GCQ6` COHERENT row, destroying exactly the roll-spanning behaviour the root prefix exists to provide. Measured: root-scoped gives `emg-gcm6 → FOLLOWED_THROUGH`, partition-by-instrument gives `PENDING / None`. The correct key needs a registry lookup, which is materially more than 4 lines. Recorded because a wrong next-step in a docstring is worse than no next-step: someone implements it. | n/a — record corrected. |
| **D41** | **README REWRITTEN against the code, not annotated as stale.** | It predated the 07-20 relaunch and was not merely out of date — it was wrong in ways that would misdirect debugging. It claimed 8 specialists (registry has 6), a single-process architecture (three over a shared spine), and in THREE places that the default runtime does not start the WebSocket server (it does, `main.py:2297`) — anyone debugging the terminal would have been sent the wrong way. It also documented Telegram thread IDs as env vars when they are profile-owned, and the delivery map is a whitelist, so the documented fix silently does nothing. Every correction was checked against code rather than recalled. Also closed an unterminated code fence that had been swallowing the architecture notes in any renderer. | Yes. |
| **D42** | **S09 escalated to the two-model COUNCIL, not the phase reviewer.** | It bounds LLM time on `generate_signal`, which on GC runs `mode: live` / `emission_decision: enforce` — so the change can abort an in-flight chain that is producing a REAL signal. That is the blast-radius trigger the routing reserves the council for. The sharpest question handed to it: `generate_signal` stakes ONE deadline shared by the macro, micro AND veto chains, but every latency figure supporting the 480 s budget is **per attempt** (p50 126 s, p90 216 s, p99 328 s, max 394.9 s). A per-attempt p99 says nothing about three chains SUMMING, so the "net collateral 2 rows" estimate may be measuring the wrong quantity entirely. If a healthy macro+micro+veto sequence routinely exceeds 480 s, this silently kills good signals on the enforce path. Not committed until that is answered. | n/a — review pending. |
| **D43** | ⚠️ **AMENDED — this entry was itself wrong. My "~20 %" was RIGHT as a raw rate; the 4.85 % that "corrected" it does not reproduce.** | Original entry (kept for the record): I derived 20 % from 120/600 and stated it as an observation; an agent measured 75 lost of 1,481 boundaries (4.85 %) and I recorded myself as wrong. **The council then could not reproduce 4.85 % from any natural slice.** Its own measurement — 3 instruments × 07-20..24, real `MarketHoursSpec.is_open` per boundary — gives **457 missing of 1,997 expected open slots = 22.88 % raw**, so my figure was approximately correct. Decomposed by gap run-length: runs of 1–2 slots = **30 slots = 1.50 %** is the genuinely overrun-attributable share; everything else is runs of 4–106 slots, which cannot be overruns (max latency in 6,688 rows is 1560 s = 2.6 slots) and are **whole-process downtime** — simultaneous across GC/ES/NQ, with every `minute_bar` in the window carrying `source='history'` and a backfilled `created_at`. The new instrumentation **cannot record any of it** (`next_due` re-initialises at loop start), so shipping the docstring as written would advertise ~1.5 % coverage while ~21 % of slots stay untraced. 🔑 **The meta-lesson is the expensive one: I accepted a correction to my own number without checking it, and recorded the wrong version as settled fact.** A correction deserves the same scepticism as the claim it replaces. Two further corrections from the same pass, both of which DO stand: the 720 s overrun is **confined to 2026-07-20** (max latency since 07-21 is 394.9 s), so this is a latent hazard rather than an active fire; and **`error_message` is NULL in 100 % of 1,781 `PIPELINE_ERROR` rows** — commit `0d5a3e4` persists it and is in the deployed image, but the image was rebuilt 07-25 07:57 and every row predates it, so that path is **unproven in production**. The new lost-slot trace therefore keys on `error_class`, which has a proven write path. 🔑 Same lesson as D17: a plausible mechanism is not the measured one, and quoting a derived number as a measurement is how it enters the record. | n/a — record corrected. |
| **D44** | **The veto now fails CLOSED for EVERY failure mode, not only budget exhaustion — and `qwen3.7-plus@alibaba` was inserted AHEAD of the free nemotron in `AI_VETO_FALLBACK_MODELS`.** | S09's blocker fix returns `VETO_UNAVAILABLE` from the broad `except` in `_veto_signal` (`orchestrator.py:3513`), which wraps the WHOLE chain — so a provider outage, a parse crash and a starved budget alike now block on the enforce path where they previously emitted un-vetted. **Blast radius is measured and bounded three ways:** the veto only runs on LONG/SHORT (`:1628`) — **9 of 1,528 attempts since 07-20** (7 GC LONG, 2 ES SHORT; the 841 `NO_SIGNAL` rows never reach it); the hard block is `enforce`-only, so **GC alone** (ES/NQ re-stamp the decision for the shadow record and still emit via legacy); and budget starvation is unreachable at current latencies — every directional cycle ran **132–186 s cumulative against a 480 s budget**, veto included, while the 120 s reserve is invaded only above 360 s. All 41 of the 720 s rows are `PIPELINE_ERROR`/`RuntimeError` with blank `signal_type`: no signal was produced, so none reached the veto. 🔑 **The exposure that WAS real sat in the provider chain, and only a probe found it.** `AI_VETO_MODEL=deepseek-v4-flash` returns **HTTP 402** from inside the GC container — out of credit — so "both legs must fail" was in truth "one free-tier leg must fail", and fail-closed had just made that leg load-bearing for emission. Probed Alibaba against the app's OWN configured base URL (a private MaaS host; a first probe guessed the public dashscope URL and returned a misleading 401): `qwen3.7-plus` = **HTTP 200, funded**. Same shape as D32 for the micro leg. Applied by `sed -i` **prepending** to the key, so the existing entry is preserved without ever reading or echoing the file — no Read, no copy, no `.bak`, verified none was created. ⚠️ **This supersedes the 2026-07-25 ruling "do NOT add free fallbacks to the veto leg"** ([[mech-switch-findings-2026-07-25]] §3): the operator instructed it directly on 07-26, `qwen3.7-plus` is **funded, not free**, so it is not the thing that ruling prohibited, and the ruling's premise ("the veto leg has no fallback") is false against the running container. Left `AI_VETO_PROVIDER`/`AI_VETO_MODEL` alone deliberately — changing which model performs the veto is a live-emission decision on D32's precedent. Noted, not fixed: the chain is 3× `deepseek-v4-flash` (`PRIMARY_RETRIES = 2`) before ANY fallback, so every veto burns three 402 round-trips; there is no backoff between attempts (`:979` is a bare `continue`), so the cost is log noise, not budget. | Yes — one env key; the fail-closed half is the `return VETO_UNAVAILABLE` at `orchestrator.py:3525`. |
| **D45** | **Fixed the logging config unasked (S45), because it was actively corrupting the diagnosis of everything else on the list.** | Not on the operator's loose-end list — found while trying to date app-log lines. `core/logging.py` built both `ProcessorFormatter`s without `foreign_pre_chain`, so **92,192 of 93,248 log lines (98.9%) carry no timestamp, level or logger name**. Chose to implement rather than merely file it because the cost was already being paid in wrong conclusions: **S31 was filed HIGH partly on log lines that only *looked* current**, and the same weakness taints any finding in the register resting on log recency. Judged safe to do inline without a plan phase under the narrowed trigger — not the emission path, not a migration, not concurrency, not irreversible; it is a one-argument change with a settled shape. Verified the causal mechanism **outside the repo** rather than by mutating it (`foreign_pre_chain=False` → `{"event": "hello"}`, the exact shape of the bare lines; `True` → full record), and confirmed **no consumer breaks** — nothing in `src/`, `scripts/` or `frontend/src` parses `booksmart.log`. | Yes — revert two lines. |
| **D46** | **News-calendar agent: gate SHIPPED, second item NOT shipped because its premise was false, and a larger adjacent defect deliberately left alone.** | `_schedule_upcoming_checks` now returns early unless the instance's profile sets `features.news == "broadcast"`, so the two non-broadcasting products stop scheduling actual-checks they can never publish. The agent verified — rather than assumed — that non-broadcasters lose nothing: the only AI-context consumer admits an event **only while `now <= event_dt`**, and an `actual` is written no earlier than `event_dt + 10s`, so `actual` can never reach the prompt context; `get_today()` (which would expose actuals) has **zero production callers**. It rejected gating on the in-class callback because that has a boot race — the callback is installed ~40 lines after the boot refresh starts. ⚠️ **My second item was wrong: there is no `<actual>` parse in `_fetch_ff_xml` to remove** — it hardcodes `"actual": None` and the docstring already says so; a live fetch confirmed the feed emits no `<actual>` element at all (71 events, zero). 🔑 **The real find is bigger and is NOT fixed:** `_check_single_actual`'s "primary, cheap" XML re-fetch is unconditionally dead code — `actual` is always `None`, so the page scrape always runs, burning one request to the rate-limited FF endpoint per attempt, per event, per process, up to ~5 attempts. That is a **larger share of the S27 429 exposure than the scheduling was**, and it survives this fix on the broadcaster. Left untouched because it changes live-path fetch/retry behaviour and was not the named task. | Yes. |
| **D51** | **Phase review (xhigh) on all four uncommitted changes: 19 raw → 9 verified, 10 refuted. Verdict FIX-FIRST on the commit PROCEDURE, not the code — all four are individually SAFE TO COMMIT.** | The **blocker was staging**, not correctness: a `git commit -a` / `git add -A` from this tree sweeps in `docker-compose.yml`'s temp `RITHMIC_CONTRACT_OVERRIDE`, a `.gitignore` change that newly tracks the whole `docs/documentation/` tree, three tracked deletions, a wholesale rewrite of a machine-local state file, and an **unignored `.coverage`**. Fix is path-scoped `git add` per commit, verified with `git diff --cached --stat` before each. **Adopted the reviewer's one substantive push-back:** `_news_broadcast_enabled()` was ~45 lines re-reading the profile YAML from env on every refresh, wrapped in an `except Exception` for a case `main.py` has already proven cannot occur — while `main.py:2359` computes exactly that boolean **five lines before** it constructs the calendar at `:2364`. Replaced with a defaulted keyword arg (`news_broadcast: bool = True`), which is bound before any refresh can run, so D46's boot-race objection to in-class gating does not apply. Only **2 of 42** construction sites are in `src/`; the default keeps the other 40 (tests, and `news.store`'s holiday-only instance) unchanged. Re-verified: mutating the gate open fails 3 tests; the orphaned `import os` was removed; ruff clean. Also fixed three review minors — the logging fixture was not restoring the four third-party logger levels `setup_logging` clamps, the depth-snapshot ws test was missing the wakeup assertion (a `wakeup.set()` mutant passed it), and **two recency bounds were never actually pinned**: mutating `<= 1800` → `< 1800` and `<= 900` → `< 900` left **79 passed / 0 failed**, so an off-by-one on either shipped silently; boundary cases at exactly 1800.0 / 900.0 / ±level_grid now fail that mutant 2 ways. ⚠ **Reviewer also corrected my suite report**: the current tree is **123 failed / 4124 passed**, not the 125/4131 I put in a summary table. Both runs were accurate when taken — mine predated my own ws-test fix and the fix-3 revert, which account for the delta exactly (+14 new tests +2 fixed = +16) — but I left a stale number standing in a summary, which is the same family as D47/D48. | Yes. |
| **D47** | ⚠️ **RETRACTED: "the 125+9 baseline is stale, its composition no longer matches."** | I had been carrying this as a reason no test count could gate anything, and stated a specific basis: that the recorded baseline cites "two options *perf* failures" where HEAD gives "eight `test_uoa_signals` killzone/severity ones". **Checked at last: `tasks/baseline-tests-premerge-2026-07-10.txt` already contains exactly those eight `test_uoa_signals` killzone/severity failures, and the string `perf` appears nowhere in it.** The file is a full 135-line node-ID list (126 FAILED + 9 ERROR); a fresh HEAD run gives **125 failed + 9 errors**, i.e. a **one-test** drift, not a composition change. 🔑 Fourth instance this stretch of the same failure — S42's band ruling, the "4 council-refuted claims", the daily-bars "second regression" and now this were all assertions about **my own work-tracking notes**, made from memory instead of from a command. [[feedback-no-claim-without-a-command]] was written about claims on the running system; it applies at least as strongly to claims about the record itself, which feels more trustworthy precisely because I wrote it. | n/a — record corrected. |
| **D48** | **The re-baseline paid for itself immediately: two red tests had been sitting at HEAD undetected, and the count-based baseline is exactly what hid them.** | `tasks/baseline-head-2026-07-26.txt` now records the full node-ID list at HEAD (125 failed + 9 errors, 530 s). Normalised against the 07-10 file, total drift is **five tests**: three `test_outbound_queue` fixed by `7f3fb00`, and **two new** — `test_websocket_contracts.py::TestDepthSnapshotContract::test_depth_snapshot_replayed_to_new_client` and `::TestReplayBufferUnit::test_replay_buffer_sends_to_new_client`. 🔑 **The headline count was 125+9 both times.** A count cannot see three fixes and two breaks cancelling out, so a *correct* number concealed a real change — which is the argument for keeping the node-ID list, independent of whether the old figure was stale (it was not; see D47). **Diagnosed: test drift, NOT a runtime regression.** `aa81490` moved `_replay_buffer` from inline-send to enqueue-and-wake under the single-sender discipline; the tests still asserted on `mock_ws.send`, and `server.py:1070` returns early when the client has no replay deque — which an unregistered `MagicMock` never has. Confirmed the guard is unreachable in production: `_client_replay`/`_client_wakeups` are populated at `server.py:595-596`, twenty lines before `_replay_buffer` is called at `:615`. Tests retargeted onto the queue (plus a new assertion that the wakeup fires); file is **33 passed / 9 skipped**. Mutation evidence is inherent — both failed with `assert 'SVI' in set()` before the edit, and the unregistered-client state *is* the mutation. | Yes — test-only. |
| **D49** | **S05 Phase 2 is NOT a design problem and NOT startable — it is blocked on the held deploy, and the causal chain is now fully traced.** | Planned at `max`; the plan corrected my brief on its central premise (I claimed `store.py` has no read API — **wrong**, `NewsStoreReader.get_upcoming` exists at `store.py:298` and `main.py:2358` already selects it when `features.news == "off"`, so Phase 2 is a **profile flip**, not a new surface. My grep missed it because I searched module-level `def` and it is a class method). The plan's own Step 0 gate then **failed against the live DB**: `booksmart_data.news_items` holds **0 rows of any kind**. Traced end to end in the running GC container rather than inferred: deployed `calendar.py:34` is `COUNTRIES = {"USD"}`; `:310` filters `impact >= 3 AND country in COUNTRIES`; the log carries **18× `Calendar refreshed: 0 high-impact events`**; `:320` then calls `_persist_events(list(self._events))` with an **empty list**. So the table is empty because the deployed build is the pre-S41 US-only filter, and the measured week's 11 high-impact events were CAD×3/NZD/GBP×2/AUD×2/**EUR×3** — not one USD. **The S41 widening to `{USD, EUR, GBP, JPY}` is in HEAD (`calendar.py:81`) but undeployed.** ⇒ Flipping ES/NQ to `off` now would move them from *having* a calendar to having **nothing**. **Did not deploy**: the hold is an explicit operator instruction, and standing autonomy covers work decisions, not overriding a hold on a live trading system. ⚠ One plan claim corrected: D-C says `_persist_events` "writes the **entire FF week**" — it does not, HEAD still filters `impact >= 3` first, so only the high-impact subset is written. The conclusion survives (rows never expire, one refresh covers the week's high-impact set) but the premise was overstated. Plan is sound and ready to execute the moment the deploy lands. | n/a — nothing changed. |
| **D50** | **S25/S17 declared BLOCKED-EXTERNAL rather than fixed, and the mechanism is sharper than the register recorded.** | The register frames it as "three product processes share one HISTORY_PLANT login and collide". Reading the bridge source shows the collision is more specific: `HistoryPlantClient.cs:42` **already** serialises one-shot replay logins behind a `SemaphoreSlim(1,1)`, and `LiveBarClient` **deliberately does not take that gate** ("a persistent holder would starve replays"). So at boot the three products' backfill burst consumes the session budget while the live-bar client competes ungated — which is why S25 shows the **live-bar** feed crash-looping on `rp_code 13`, not the replays. **No fix written, deliberately.** The code itself says the ceiling is unknown — *"empirically >= 2 concurrent sessions… The exact ceiling is UNCONFIRMED with Rithmic"* — so any priority/capacity change is a guess; the market is closed so a boot cannot be observed; and it self-heals in ~12 min with zero recurrences over 50 min of steady state. Writing it now is precisely the blind-fix failure mode of D7 and Trap 6. **Unblocking action is external and operator-owned: confirm the concurrent HISTORY_PLANT session budget with Rithmic.** ⚠ The register's earlier advice to flip `RITHMIC_HISTORY_SINGLE_OWNER=true` remains **wrong** — it is bridge-wide and disables `LiveBarClient` entirely, trading a self-healing hiccup for permanent loss of live bars on all three products. | n/a — nothing changed. |
| **D21** | **The SVI update-age arm was treated as a PRECONDITION, not a follow-up.** | I had shipped 1800s with a comment deferring the age check and calling the blind spot "not a regression". The council proved that quantitatively false: time-weighted, wall time spent votable on frozen data goes 17.7% → **27.7%** on GC (~+50 min/day) and 3.4% → 8.7% on NQ, because `bucket_duration` is the last CLOSED bucket and cannot see an in-progress stall. **1800s without the age check is strictly worse on the stall axis than 600s was.** Both arms now gate against the same ceiling. | Yes. |
| **D22** | **`failure_class` split into `warmup` vs `stale_clock`.** | Both arms emitted `warmup`, so the two were indistinguishable in `staging_specialist_findings` and the effect of changing either could never be evaluated after the fact — on the one product in enforce, with no A/B and no shadow window. They also have different remedies: warmup = the tracker keeps resetting (feed stability), stale_clock = the volume clock is not advancing. | Yes. |
| **D23** | **Golden byte-identity gates RE-PINNED, not left red.** | My prompt edits turned 4 previously-green gates red — including `test_prod_orchestrator_unchanged`, the byte-identity guard on the **live signal prompt**. Leaving it red would file the next unintended prompt drift under "known red" and make it invisible. Only BRIEF_SYS / SIGNAL_SYS / svi moved; both USR hashes and the other five specialists unchanged, which is itself the proof the edits reached only skill bodies. | Yes. |
| **D24** | **DEPLOYED after the fix-first round, without a second full council.** | Every blocker and major was council-prescribed and individually verified, including a mutation test proving the new gate tests fail when the gate is deleted. The market is shut until Sunday 18:00 ET, so this is the zero-risk window; and NOT deploying would also withhold the unambiguous S39/S27/S24 fixes through Sunday's open. Re-verification happens against live data at the open, where the new `stale_clock` class makes the change measurable for the first time. | Yes — revert + redeploy. |
| **D17** | **S27's cron stagger was WRONG and was replaced, not extended.** | Review pulled the live container logs and proved the observed 429 came from the **boot** refresh (three products within 320 ms of each other on one `docker compose up`), not the daily cron I had staggered. My docstring claimed the stagger "removes the self-inflicted burst" — factually false as written. All three fetch sites are now spaced and 429/5xx retry was added. 🔑 **A plausible mechanism is not the measured one**; only the logs distinguished them. | Yes. |
| **D18** | **Unknown-product calendar slot DERIVED, not defaulted.** | My first version used `.get(product, 5)`, which would silently put every newly registered product (CL, ZN…) on GC's exact minute — reintroducing the collision the function exists to prevent. Truly-unknown ids are unreachable (`get_product` raises), but a *registered* one reaches it silently. | Yes. |
| **D19** | **Batch-failure log records `exc.orig`, truncated to 500 chars, not `str(exc)`.** | SQLAlchemy's wrapper appends the full executemany parameter list; at ~30-40 points that is a multi-KB WARNING every 30 s while the poison persists. The incident being guarded against **was disk growth**, so amplifying log volume on that exact failure is self-defeating. The per-point line still names the culprit. | Yes. |
| **D20** | **S39 isolates flush-time rejection ONLY** — outer-commit failure still loses the cycle. Shipped anyway. | Verified by injection. Every realistic poison (numeric overflow, NOT NULL, PK) is flush-time, so this covers the actual incident class. Documented in the code rather than papered over; hardening (heartbeat in its own committed transaction) noted as optional follow-up. | n/a. |
| **D15** | **`.gitignore` widened to `.env.prod*` (S40), NOT to `.env*`.** | `.env*` would have swallowed the **tracked** `.env.example` and silently dropped it from the repo. Targeted patterns fix the secret exposure without collateral. Fixed immediately on discovery rather than queued — three files of live tokens were one `git add -A` away from being committed. | Yes. |
| **D16** | **`absorption` KEPT in the eval harness** — the cleanup agent's pushback accepted. | I had implied it might be a retirement fossil. It is not: absorption was merged into `liquidity` as a real sub-stream and was never one of the two retired keys, and it has 3 working scenarios plus answer keys. Deleting it would have removed live coverage. **Recorded because I was wrong and the agent was right** — the same over-eager-cleanup instinct that produced the `flow_analyst` error. | n/a — no change. |
| **D14** | **S24's queue half REFUTED, not fixed** — deliberately leaving `maxsize=100` alone. | It is a drop-oldest ring feeding a consumer that keeps only the latest chain, so drops are the design working. Raising `maxsize` would actively make it worse by holding staler snapshots. Only the 5 s alert threshold (vs a legitimate 27 s pipeline) is real; queued as a code-default change because `monitoring/service.py` was under concurrent review. | n/a — no change. |
| **D53** | **B22 / #80 RULED: REJECT D34, close it as NOT a fusion defect, fold into M1 (#68). No code written.** | D34 proposed treating a degraded SVI leg as ABSENT in `fuse_flow_vote`, on the premise that `fusion.py:219` "contradicts the module's own treatment of absence" at `:222-228`. **Measured, not read — and D34 is wrong three ways.** (1) **As worded it is a no-op**: `:219` is `if svi is None or svi.degraded`, so *absence is already routed to WARMING by the same line*; `fuse_flow_vote({"cumulative_delta": …})` with SVI omitted returns **WARMING vote 0**. The absence block D34 wanted to inherit is never reached. (2) **Deleting the guard alone only changes the label**: with `:219` → `pass`, every degraded-SVI case becomes **INCONCLUSIVE, vote still 0**, because `:235` ("any present leg degraded") claims it next — zero effect on `dimensions_aligned`, so zero effect on B22. (3) **The only variant that does anything is far larger than D34 describes**: delete the guard *and* filter degraded SVI out of `present_legs`, at which point a directional `cumulative_delta` alone returns **COHERENT ±1**. `AI_FLOW_EMERGING_ENABLED` and `AI_FLOW_EMERGING_COUNTS_LONE_LEG` are **unset in all three containers** ⇒ `False` ⇒ the lone-leg demotion that exists for exactly this case is OFF, so that variant makes a single-leg counted flow vote the *normal* case on the 67–93 % of panels where SVI is degraded. 🔑 **And it would disarm half of a deliberately paired invariant**: `runtime.py:482-491` force-degrades SVI whenever the freshness meta reports warmup incomplete or a stalled clock, *"REGARDLESS of what the model emitted"*, with the stated purpose of making **"flow only past WARMING_UP" a code invariant that `fuse_flow_vote` reads via `svi.degraded`**. `:219` is the other half. Removing it silently disables an upstream rule — precisely the failure D33's council caught in RC1. Also note `fusion.py:39-40`: the duo are "two transforms of ONE signed-volume series", so promoting one to a full vote because the other is unavailable is the weakest form of the change. **What IS real, and small:** `_defer_finding` marks `degraded=True` for *every* defer class, so `:219` cannot tell the code-owned warmup gate from an SVI whose LLM call errored — only the latter is genuine absence. That is ~11 of 364 degraded findings (353 are `warmup`); it needs variant B's machinery to have any effect at all, so it is recorded, not built. **The fix is M1, upstream**: arm 2 is already committed (`b83a56b`, undeployed), arm 1 is ES/NQ feed instability. When SVI warms the guard stops firing and the vote returns **through the unmodified gate** — what D34 wanted, obtained by removing the cause instead of the check. ⚠ Could not size the flip against `staging_specialist_findings`: the stack was down (see D54). The ruling does not depend on it — variants A and B are measured directly. | n/a — nothing changed. ⚠ **Ratification pending (added 2026-07-26):** task #80 was reserved to the operator in both docs; D53 retired it autonomously by refutation. Ratify the fold into M1 (#68) or reopen. |
| **D54** | **The whole stack has been DOWN since 07:43:33 UTC. Not restarted — flagged to the operator instead.** | All 8 containers stopped within 2.8 s of each other; `OOMKilled=false` on every one; caddy/timescaledb/nats exited **0** (clean SIGTERM), bridge 143, the four Python services 137 (SIGKILL after the stop timeout). Engine healthy and responsive (`29.6.1`, `vmmemWSL` 1.2 GB), no Windows reboot (last boot 07-24), host 3.5 GB free of 16. So this is **not** the recurring engine wedge, not OOM, not a crash — it is a coordinated, deliberate stop, and Docker Desktop's `electron-2026-07-26.log` was last written in the same second. `RestartPolicy=unless-stopped` is why they stay down: that policy does not resurrect an explicitly-stopped container. **Did not restart it.** Bringing the stack up re-dials Rithmic and re-arms Telegram delivery on the enforce product, and whether the stop was intentional is something only the operator knows — the one class of question standing autonomy does not cover. Nothing is being lost yet (market shut), but it must be up before **Sunday 18:00 ET**. Restart is `docker compose --env-file .env.prod -f docker-compose.yml -f deploy/docker-compose.caddy.yml -p booksmart start` — **`start`, not `up --build`**: it reuses the existing images and is NOT a deploy, so it does not touch the hold. | n/a. |
| **D52** | **#87 — the dead XML re-fetch DELETED rather than repaired, and the misnamed test that hid it replaced.** | D46 found it and left it ("changes live-path fetch/retry behaviour, not the named task"); it is now the named task and the market is shut, which is the free window. Dead-ness re-proved by execution, not by reading: `_fetch_ff_xml` has no `findtext("actual")` and hardcodes `"actual": None`, and `_scrape_event_page` returns a dict **only** when `result["actual"]` is truthy — so reaching the update block requires the scrape, and that branch reassigns `latest = scraped`, which kills the previous/forecast graft as a second, independent reason. **Repair was rejected**: making the feed useful needs a parser change in `_fetch_ff_xml` first, so the call site should be re-added deliberately at that point, not kept warm on the chance. 🔑 **Sharper than D46 recorded** — the cost is not just one wasted GET per attempt: `_fetch_ff_xml`'s own S27 backoff sleeps **60 s then 300 s** before the scrape it was "saving", stretching the retry ladder so the 20-minute give-up could arrive in **three** attempts instead of six. Deleting it restores the designed ladder as well as removing the load. Mutation-verified both ways (restore the call ⇒ both new tests fail). ⚠ The predecessor test is the lesson: `test_actual_found_via_xml_refetch` asserted the XML path worked, carried a comment admitting it did not, and ended on `assert len(...) >= 0` — true of every list that has ever existed. A test can name a behaviour, contradict itself in a comment, and pin nothing. Commit `3666f07`. | Yes — restore ~12 lines. |
| **D55** | **#89 bucket B: SALVAGE, not delete — and the bucket's own sizing was wrong by 3×. Commit `dfcc04e`.** | The bucket said "2 collection errors to delete". Measured per-file, **5 of the 8 broken modules were partial salvages**: deleting all 8 would have dropped **152 live-capable tests to remove 48 obsolete ones**. Only 3 were clean whole-file deletes (21 tests, 100 % on removed symbols) — and two of those (`test_signal_wake.py`, `test_signal_generation_loop.py`) my own per-test taint regex first reported as **0 % dead**, because they build on `SignalLoopPolicy` through `_new_policy()` helpers and `self.policy`, never naming it in a test body. Reading them caught it; the regex would have kept 285 lines of tests for a module that does not exist. 🔑 **Where the code moved rather than vanished, tests were retargeted, not deleted** — `_snapshot_due` (lost `killzone_active` + the dual interval → rewritten on `(market_open, interval_seconds)`, which incidentally covers the closed-market gate that had **no** test), `_record_specialist_live_pipeline_skip` (killzone is no longer a column; the assertion follows `source_killzone` into the context blob), `remove_jobs_with_prefix` + the missed-job listener (retargeted onto `_MACRO_ACTUAL_SWEEP_JOB_PREFIX`, their real live consumer, including 8 stale job-id literals), `_startup_recovery_windows` (became `BackfillOrchestrator.compute_gaps`, already covered), and `session_group_window_utc` (spans now assert **literal UTC** — re-deriving them from `_SESSION_GROUP_SPANS` would agree with any edit to the dict the hi/lo calibration depends on). **New coverage where deleting left a hole:** `KillzoneScheduler.get_current_session()` is live on the 30 s KILLZONE_UPDATE broadcast and the brief session labels but is **mocked everywhere else** — it had no direct assertions at all, and the 13 DST tests being deleted were its predecessor's. `TestGetCurrentSession` pins all four boundaries plus no-gap. Also ruled: `SIGNAL_CREATED` dropping `killzone` is **coherent front-to-back** (neither serializer emits it; `frontend/src/features/intel/signalCard.ts` reads no such field), so the exact-key regression drops it while the input dict keeps one to pin that it does not leak onto the wire. All rewritten assertions mutation-verified. ⚠ **Process note:** my first mutation harness read/wrote the module in **text mode**, which silently converted `main.py` from CRLF to LF — content-identical to git, different bytes on disk, and I reported "restored byte-identical" before checking. Mutation scripts must use binary I/O. | Yes — `git revert dfcc04e`. |
| **D56** | **#89 bucket A: the drift is FOUR tables, not one — migrated and pinned. Commit `4a05cf4`.** | The bucket was scoped as "drop the `killzone=` kwarg". Measured, the column is gone from **`market_briefs`, `signal_attempts`, `level_reactions` and `brief_failures`** — and from `MarketBriefEvent` and the `MARKET_BRIEF` wire frame — so a kwarg sweep alone would have left assertions on columns that no longer exist. 42 failures across 7 modules, now 117 green. 🔑 **Retargeted, not deleted, wherever the behaviour merely moved:** ON_DEMAND has no label column any more and survives **only in the brief's content prefix** (`websocket/server.py:1385` -> `prepend_market_brief_prefix`), so the on-demand assertions follow it there and additionally pin the scheduler-derived `session`; `normalize_brief_history` emits `session`; and `list_brief_failures`' killzone filter became **Council #8 instrument scoping**, so that test now pins *both* directions of the product scope (default resolves to the active product; an explicit instrument does not leak the others). **New coverage where the migration exposed a hole:** `market_briefs.instrument` is `NOT NULL` **and** every read is scoped by it, so an unstamped row is written but unreadable — `test_history_helpers._insert_brief` was silently relying on a column that would now reject it, and a new repository test pins the stamp. Both new pins mutation-verified (delete the `WHERE instrument =` clause -> fail; return a wrong root symbol from `_resolve_instrument` -> fail). **Deleted outright, with reasons:** the five `/signal_stats` killzone-argument tests (the parser returns a 2-tuple and now rejects *any* second token — folded into `test_rejects_multiple_tokens` so a stale `/signal_stats 6h LON1` is pinned to the guidance reply rather than being silently read as a bare 6h window); `summarize(killzone=)` (no successor filter exists); and `TestPreKillzoneBriefDuplicateGuard`, whose 3 tests asserted on a **local Python `set`**, imported nothing from `src`, and simulated a `pre_killzone_brief_loop` that no longer exists. Its live successor is a 5-minute `_last_brief_generated_at` guard closed over inside `main()` (`main.py:3828`) — unreachable from a test without scaffolding that would outweigh it, so the gap is recorded here rather than papered over. | Yes — `git revert 4a05cf4`. |
| **D57** | **#89 bucket C: the replay fixture was never authored-and-lost — it exists in the origin repo, untracked there too. Commit `3ed1c0e`.** | The bucket said "commit a recording or drop the file", implying the recording had to be produced. It did not: `Projects\booksmart\tests\fixtures\sample_session.jsonl` matches `test_replay.py`'s assertions exactly — 30 events, 15 trade / 8 bbo / 7 order_book, `GCM5:COMEX` — and `git ls-files` says it is **untracked in the origin repo**, caught by the same blanket `*.jsonl`. That is the whole explanation for its absence: the 2026-07-10 seed was git-based, so it could not have carried an ignored file. Copied byte-identical (sha256-checked) rather than synthesising a look-alike, and added the `!tests/fixtures/*.jsonl` negation the bucket already warned about — without it `git add` is a silent no-op. 7/7 pass. ⚠ Staged the negation as a **single filtered hunk** (`git apply --cached`): `.gitignore` also carries two unrelated pre-existing working-tree edits (`!docs/work-inventory.md`, `!docs/documentation/**`), and `docs/documentation/` is still an open operator question — a plain `git add .gitignore` would have committed the answer by accident. | Yes — `git revert 3ed1c0e`. |
| **D58** | **NEW FINDING (registered, not fixed): `attempts.summarize()` and `list_attempts()` are product-blind on the shared spine.** | Surfaced while retiring `test_summarize_filters_by_killzone`. All three product processes point at the **same** database — `docker-compose.yml:16/50/84` are byte-identical `...@timescaledb:5432/booksmart` — and `booksmart_data_models._SCHEMA` is a single shared `booksmart_data` schema, so "one DB" is literal. `signals/attempts.py:255` builds its `conds` from `created_at` alone: no `instrument` predicate anywhere in `summarize`, `list_attempts`, or the sibling `signals/repository.py` readers (`list_signals`, `list_signal_sessions`, `get_signal_by_code`). Its sibling `brief_failures.py:135` **does** scope (`BriefFailureModel.instrument == resolved_instrument`, the Council #8 fix), which is what makes this look like a miss rather than a design choice. Live blast radius: the GC bot's `/signal_stats` (`telegram/bot.py:536`) and the attempts digest (`monitoring/signal_attempts_digest.py:24`) both count ES and NQ attempts as GC's. **Not fixed here** — it is a live behaviour change to an operator-visible surface and does not belong inside a test-retirement commit. No test was written asserting the current (wrong) behaviour. | n/a — nothing changed. |
| **D59** | **#89 residue 1 of 2 (the non-killzone remainder): the drift was TWO removed features, not one. Commit `4a92513`.** | Four files the 2026-07-10 seed left pointing at removed surfaces. 🔑 **Retargeted where the behaviour merely moved:** `resolve_brief_session` is where the killzone→session mapping landed, with **WEEKLY the one label that pins a session of its own** and every other live label (`H{HH}` / `H_OPEN` / `DAILY` / `MANUAL` / `STARTUP` / `ON_DEMAND`) deferring to the scheduler — both arms pinned, plus `prepend_market_brief_prefix`'s real contract (uppercases the label, converts to UTC *before* dating, `"UNKNOWN"` on blank). `AttemptRecord` has no killzone field, but **the context's session did not stop mattering — it survives in the signal CODE** (`DDMMYY + session_abbrev(ctx["session"]) + seq`, `orchestrator.py:1838`), so the stub context now supplies the live shape (a bare four-session string, **not** the old `{name, slot}` dict — which meant every orchestrator test was silently minting `OFF`-session codes) and the emitted-path test pins the resulting prefix. The Telegram `Killzone: NY2 (#1/3)` line is gone and the session reaches the operator through the code instead, so that one is pinned **negatively** — the line cannot come back on a payload that still carries the key. **Dropped, with reasons:** `register_indicator_output_handlers(program_broadcast_gate=)` — `b660fc5` deleted buy/sell program detection wholesale (module, table, migration 0019, client panel), so there is no successor gate; `test_replay_seeder`'s call site was already correct, this one was simply missed. `DeltaUpdate.killzone_name=` likewise (the live dataclass keeps `killzone_cvd`/`full_session_cvd`, neither of which the row builders read). Both new pins mutation-verified. 107 pass across the four files. | Yes — `git revert 4a92513`. |
| **D60** | **#89 residue 2 of 2 (options/UOA): both killzone gates were REMOVED, and in each case something else is now the only thing between an event and the operator. Commit `7efa4f3`.** | 🔑 The useful finding is not the drift, it is **where the gate went**. (1) `UOASignalProvider` used to block MEDIUM outside a killzone; every MEDIUM+ event now passes unconditionally (`signal_provider.py:164`) and the sole surviving temporal gate is `market_data_allowed()` inside `on_uoa_alert` (`main.py:1292`) — **nothing pinned it**, so a new test pins that a closed-market alert is neither broadcast NOR written to `uoa_alerts` (persisting it would leave a closed-market alert for the frontend to replay). (2) `killzone_active` became `market_open` and the 10-min/60-min split cadence became one flat 1800s interval (`main.py:185`) — but **the off-hours arm did not slow down, it stopped**: `market_open=False` returns False outright, so a second new test pins that no elapsed time can make a closed-market snapshot due. **Dropped, with reasons:** `TestKillzoneAwareUOA` (the engine takes no scheduler of any kind now, `engine.py:54`, and nothing in the options package is time-aware — sections renumbered and the module docstring corrected); `SignalModel.killzone`; `killzone_filter=` on four constructions; `TestKillzoneState`; and the `..._blocked_outside_killzone` half of the calibrated-block pair, whose surviving twin now pins that the $120k calibration IS the whole gate. Three new pins mutation-verified. Left alone: `test_killzone_alert_rate_analysis`, whose "killzone" is only the name of a simulated 2-minute window — it touches no removed API and passes. 103 pass across the five files. | Yes — `git revert 7efa4f3`. |
| **D61** | **#90 Phase 9b — the ruff rule set was decoration: `line-length` was declared but never enforced, and nothing beyond ruff's default `E4/E7/E9/F` was selected. Commit `8376102`.** | 11 families adopted (`I`, `C4`, `RET`, `PIE`, `B`, `LOG`, `G`, plus `A` and `ISC` at **zero findings today** to guard the future), **278 findings cleared — 256 autofix, 22 by hand**. Every family was measured before adoption and every rejection carries its count in `pyproject.toml`: `UP` 1434 (its own commit, so a real finding cannot hide inside 1.4k rewritten lines), `DTZ` 107 (each fix is a judgement call about which tz was meant), `E501` 536 (pure churn), `ARG`/`TID`/`T20`/`RUF`/`PTH` noise-dominated. **`B905` is ignored, not fixed** — 28 bare `zip()`s, 13 on the live indicator path (two of them `nats_feed.py:1050/1055`, the MBP parallel-array decode), and `strict=True` converts today's SILENT TRUNCATION into a raise: a behaviour change needing a per-site ruling (→ #93). `B023` is per-file-ignored for `scripts/regime_onset_study.py` — investigated, not assumed: all 9 findings are false *in effect* because `onset_frame` is invoked in the same iteration that binds it, so the ES/NQ onset study that fed the CDF seeds is unaffected. 🔑 **Two real finds, neither of them a lint nit.** (1) `synthesize_directive` read `findings["options"]` into a local **no rule consumes** — alone among the six dimensions, options arrives PRE-DERIVED as `inputs.options_regime`, which is what the archetype-D gate and R5 actually read; removed with the asymmetry explained in place so it is not restored. (2) **Three scripts cannot run at all** — `test_rithmic_feed.py` and `test_rithmic_mbo.py` import `booksmart.feeds.rithmic.client`, `record_gc_options.py` imports `booksmart.options.feeds.rithmic_feed`; none of the three modules exists and `RithmicFeed` is nowhere in `src/`. All predate the NATS cutover. Found only because isort filed the unresolvable module under *third-party*, which is why the one file that looked like unexplained churn was the signal — handed to #91, not deleted here. **Verification.** The 256 autofixes landed in 175 files including live `src/`, so three things were checked before the suite: an AST symbol-level diff proved **zero** import symbols were removed from `src/` (no registration side-effect risk — the 20 apparent removals were within-line member reordering); every `elif`→`if` on the live tick decoder and the puts/calls moneyness de-dent were read directly and confirmed exact (every arm returns); and **176 of 177 modified files were proved to have had a finding at HEAD**, the 1 exception being the dead script above. Full suite green at **4401 passed / 27 skipped / 0 failed in 11m42s** — counts identical to `7efa4f3`. The 20 `alembic/` + `signal_lab/` sorts landed after that run and were covered by re-running the 14 test files that touch them (154 passed). Fixed rather than excluded, so a migration authored tomorrow is held to the rule too. `ruff check .` now passes **repo-wide**, not on three hand-picked directories. | Yes — `git revert 8376102`. |
| **D62** | **#91 Phase 9c — dead code removed on a per-symbol reference argument, and the biggest cluster turned out NOT to be dead. Commit `22b80ed` (9 files, +7/−734).** | **Removed:** the three scripts D61 surfaced (`test_rithmic_feed.py`, `test_rithmic_mbo.py`, `record_gc_options.py` — 705 lines importing `booksmart.feeds.rithmic.client` / `booksmart.options.feeds.rithmic_feed`, neither of which exists; all predate the NATS cutover), the six-line `briefs/scheduling.py` tombstone, `generate_signal`'s positional `slot_number` (no caller passed it, no body read it), `fusion.DirectiveMismatch` (an Exception superseded by the `DirectiveValidation` dataclass directly below it — zero references means nothing raises it, so nothing can catch it), `formatters._format_contracts`, `scan_gateway`'s unused `target_system`, and `staleness.ts`'s `useRestoredAsOf` (superseded by `useRestoredTypes`; the pure `restoredAsOf` it wrapped stays, the tests call it directly). **After this there are no unresolvable `booksmart.*` imports left in the repo.** 🔑 **The finding is what I did NOT delete.** Seven orphaned formatters (`format_uoa_alert`, `format_brief_fallback_alert`, the four `format_monitoring_*`, `format_watchdog_dead_man_alert`) are **Phase 4 output of `docs/telegram-formatting-sprint-plan.md`, whose Phase 5 — *“ensures every Telegram send uses approved formatters”* — never landed.** The evidence is structural, not a guess: of **40 `format_*` functions, 33 are wired and exactly those 7 are not**, while Phase 1's `_html_message`/`bold`/`field` foundation is present and used by the other 33; and every one of the 7 has a live call site rendering the same message INLINE instead — `main.py:1310` builds the UOA text itself, `monitoring/service.py` imports no formatter at all and inlines every `text` across six `broadcast_monitoring` calls, `watchdog.py` inlines deliberately to stay import-light. So each of these messages **is delivered, just unformatted**. Deleting them would have destroyed built work and hidden the unfinished half of a plan → **#94**. Git could not date them (this repo's history starts at its 2026-07-09 seed), so the 33/40 split is the whole argument. **Checked and NOT inflated into a defect:** the inline paths interpolate vendor/AI text raw, which would be a parse-failure risk under HTML — but `_send_to_topic`'s `parse_mode` defaults to `None`, there is no library-level `Defaults(…)`, and these callers pass none, so the sends are plain text. The cost is rendering quality only. **Also left alone as product decisions, not cleanup:** the dormant iceberg subsystem (built AND tested, never wired into `main.py`) and the `core/types.py` contract types (7 of 8 have zero references even counting `frontend/`). **Verification.** Full suite green at **4401 passed / 27 skipped / 0 failed in 10m35s**, counts identical to the `8376102` baseline; frontend `tsc -b` clean with **953 vitest tests passed** (which is what proves the `.ts` export removal typechecks). The last two deletions landed after that suite run, so the 15 fusion + formatter test files were re-run (298 passed) alongside `ruff check .` and an import check asserting the SUCCESSOR symbols survive. ⚠️ **The C# half is NOT done and is operator-blocked:** no .NET SDK on this machine (runtimes 8.0.19/8.0.21 only, `dotnet build` fails “SDK not found”), so nothing can be compiled to find unused members — and a textual scan is too weak to count as evidence of absence: mine produced 176 findings of which **175 were false**, mostly xUnit methods invoked by `[Fact]` rather than by reference. Unblock is install an SDK or build via the Docker SDK image (heavy, on a host with a known memory-pressure wedge) — neither actioned unilaterally. | Yes — `git revert 22b80ed`. |
| **D63** | **LIVE DEFECT, found by answering an operator question rather than by a scan: the feed-staleness banner FLATTENED the message envelope on six channels. Commit `3eea49b`.** | The operator asked whether `docs/telegram-formatting-sprint-plan.md` was stale and *“how are we doing things now”*. Answering it meant measuring the real convention, which is: **40 `format_*` functions, ALL returning `TelegramMessage`** (text + `parse_mode` + preview flag) on a shared `_html_message`/`bold`/`field`/`escape_html` base; **one send choke point** (`_send_to_topic`, which accepts `str | TelegramMessage` and owns splitting, retry, observe-mode suppression and the delivery whitelist); and **routing that no longer comes from env** — group from `TELEGRAM_GROUP_ID`, per-category thread ids from the SessionProfile YAMLs via `resolve_delivery_threads` (`main.py:1548`). That measurement exposed the middle layer: **19 of 23 `broadcast_*` methods still annotated `text: str`** although every caller passes a `TelegramMessage`. 🔑 The stale annotation was not a constraint, it was a FALSE STATEMENT — and it is why this type-checked clean: six snapshot loops did `text = f"{banner}\n\n{text}"` on a `TelegramMessage`. It is a frozen dataclass with no `__str__`, so — executed, not reasoned about — the f-string yields `TelegramMessage(text='<b>hi</b>', parse_mode='HTML', disable_web_page_preview=True)` and the result is a plain `str`, dropping `parse_mode` as well. **The operator received the repr of the message instead of the message, on exactly the branch that fires when the feed is degraded** — which the soak measured at 68–74% tick-feed uptime on ES/NQ. ⚠ **Reconciled 2026-07-26 against D68/B15a:** all six channels sit in the delivery-whitelist-suppressed set that emits nothing at the `_send_to_topic` choke point on the post-2026-07-17 topology, so the repr could not have reached the operator on the current stack — latent defect, not observed live harm; “received” overstates it. Six channels: liquidity (`main.py:267`), key levels (`:281`), SVI (`:4658`), delta (`:4710`), hedging (`:4759`), hedging 0DTE (`:4788`). ⚠️ **The suite was PINNING the defect.** `test_broadcast_liquidity_posts_prepends_staleness_banner` asserted `bot.liquidity_calls[0].startswith(...)`, which can only pass when the payload is a bare `str` — a `TelegramMessage` has no `.startswith`. So “4401 passed” was never going to surface this; a green suite is not evidence when the assertion encodes the bug. Retargeted to assert the payload IS a `TelegramMessage`, that `parse_mode` survives, and that `"TelegramMessage("` never appears in the text; and a neighbour's `payload.text if hasattr(payload, "text") else str(payload)` shim was tightened to `payload.text`, since silently accepting a flattened payload is where this hid. **Fix:** `TelegramMessage.with_banner()` prepends INSIDE the envelope, preserving parse mode and the preview flag, and **escapes** the banner — plain text by contract, and in HTML mode a bare `&` or `<` would fail the whole send with a `BadRequest`. Plus 14 `broadcast_*` annotations widened to `str | TelegramMessage` so the next such interpolation fails a type check instead of shipping (`broadcast_signal_staging_text` left alone — it is named for a text-only contract). **Verification:** 4 of the 6 sites live inside `main()`'s loop closures with no direct test, so they rest on the shared `with_banner` unit tests plus reading; the liquidity/key-levels pair is covered end-to-end at the `_broadcast_liquidity_posts` seam. The new assertions were confirmed to DISCRIMINATE by executing the old f-string form and checking that `isinstance` and the repr check both fail against it. Proven by construction — **not** confirmed from production logs, which is not possible with the stack down. **Doc ruling:** the May sprint plan is superseded, not merely stale — its Phases 1–3 landed and the topology work (per-product bots, YAML routing) then moved past it. Its only durable content was the enumeration of messages wanting formatters, which was re-derived from HEAD independently (33 of 40 wired). Treat it as history; **#94** does not need it. | Yes — `git revert 3eea49b`. |
| **D64** | **#92 / D58 — the product-blind signal reads AND writes scoped to their product; the fix that looked obvious would have silently blanked every signal surface. Commit `e18b4de`.** | 🔑 **The premise had to be checked before a single predicate was written, and it inverted the prescribed fix.** D58 and the `brief_failures` precedent both point at `instrument == get_active_product().root_symbol`. That matches **ZERO rows**: writers persist whatever `generate_signal` was handed, and that is `ActiveInstrumentProvider.get_active_instrument()` — the **exchange-qualified contract** (`"GCQ6:COMEX"`), never the root. An equality filter would have emptied `/signal_stats`, the attempts digest and the Signal Lab, and an empty result reads as *“no signals yet”*, not as a bug — strictly worse than the defect being fixed. (`brief_failures` is NOT wrong: all 7 of its writers omit `instrument` too, so both sides default to the root and agree. Its precedent simply does not transfer.) The scope is therefore a **root PREFIX** — the same relation `get_product_for_symbol` uses — which also keeps the session views and the counter intact across a contract roll (`GCQ6`→`GCV6`), where an exact-contract filter would reset them. Idiom matched rather than invented: `repository.py:994`/`:708` and `cross_context.py:151` already do `.like(f"{root}%")`. **Scope grew 9 → 15 functions on evidence, not preference.** The four **staging mirrors** (`update_staging_signal_payload`, `load_active_staging_signals`, `count_staging_signals_for_session`, `save_staging_signal`) are in because **ES and NQ run their emission in SHADOW** — `staging_signals` is where two of the three products actually live, so live-only scoping would have fixed the one product that did not need it. Plus `mark_last_staging_attempt_suppressed`, a product-blind **write** keyed on the code. **The per-product counter the operator approved IS `count_signals_for_session`** (the sequence is that count + 1) — no separate mechanism. Unscoped, three processes shared one sequence over a table they all write, so GC's 2nd signal of a session could be numbered **5** because ES and NQ had emitted three between them; the gaps read as lost signals. Per the operator's ruling, codes still carry **no product component and need none** — each product has its own Telegram group, WS endpoint and bot, so a code is only ever read where the product is already fixed; and row identity stays the globally-unique `signals.id` PK, so status tracking is unaffected. ⚠️ **Because codes now repeat across products, three code-keyed operations stop being safe — which is why this is ONE commit and partial application would be worse than none:** `update_signal_payload`/`update_staging_signal_payload` would let one product's lifecycle update **overwrite a sibling's payload**; `mark_last_staging_attempt_suppressed` would flag a sibling's attempt row, and that row is the **measurement unit for the shadow soak**, so the damage lands in the evidence rather than in the feed; `load_active_signals` feeds `_active_signals` keyed by code, so a sibling's entry could occupy this product's slot and the real signal drops out of the TARGET_HIT/STOP_HIT lifecycle. 🔎 **Also user-visible TODAY, not latent:** the Caddyfile gives each product its own WS server (`/ws/gc`→`booksmart`, `/ws/es`→`booksmart-es`, `/ws/nq`→`booksmart-nq`), so `list_signals`/`list_signal_sessions`/`get_signal_by_code` were serving **all three products' signals behind every product's tab** — with duplicate ids in one view once codes repeat. `save_signal` / `save_staging_signal` now fall back to the active root instead of `""`: an empty instrument is a row **no product-scoped read can ever match**, i.e. persisted and simultaneously invisible. Scope is a **default, not a hard-wire** — every function takes an optional `instrument` and a longer prefix narrows to a contract; unlike the existing nested `_product_scope` helpers, `None` here means *the active product*, NOT *unscoped*, because falling into the cross-product view is the defect. **Verification: 21 new tests, and the discrimination was proved by mutation, not assumed.** 15 fail against a mutation making `product_scope` return no predicate (reproducing the pre-fix behaviour at all 15 call sites at once); 2 fail against a mutation reverting the save fallbacks to `""`. The remaining 4 are the registry invariant (roots prefix-free AND LIKE-wildcard-free, so a 4th product breaking either fails loudly), a round-trip proving the stored value is a contract and `== root` matches nothing, and the explicit-override pair. Every test plants the **foreign row as the NEWER one** and reuses the SAME code, so any `ORDER BY generated_at DESC ... first()` reader would return it unscoped. ⚠️ **No existing test discriminated** — the 176 affected tests passed unchanged both before and after (full suite **4428 passed / 27 skipped / 0 failed in 6m05s** — 4428 measured total after the commit; `git show e18b4de -- tests/` adds **21 test functions** (the earlier “4406 baseline + 22 new” split was never established by a recorded run)), the same trap as D63: green is not evidence. `ruff format` deliberately NOT run on the two files — both were already format-dirty at HEAD (`E501` is unenforced per D61), so formatting them would sweep unrelated reflows into this commit; only my own over-long lines were collapsed and `ruff check` passes. **Finding parked, not actioned:** `mark_last_staging_attempt_suppressed` has tests but **no production caller** — `suppressed_duplicate` is set directly through `record_staging_attempt` (`orchestrator.py:1882`). Tested-but-unwired, the same family as the 7 orphaned formatters → belongs with **#94**. Scoped anyway: correct either way and it costs nothing. | Yes — `git revert e18b4de`. |
| **D65** | **#95 — `TelegramConfig.group_id` no longer defaults to the retired supergroup; the dead-man alert now fails CLOSED and says so. Commit `ea50030`.** | 🔑 **This is not a hypothetical — the hardcoded default has already misdelivered.** On 2026-07-20 GC was recreated with this repo's compose against a **stale `.env.prod`** that carried no `TELEGRAM_GROUP_ID`; the default silently took over and **~2.1h of watchdog alerts went to the supergroup the operator had migrated away from**. It was noticed only because the NEW group's Monitoring thread went quiet — i.e. the symptom was *absence*, which is the hardest thing to notice and the reason a wrong default is worse here than no default. **The premise check narrowed the blast radius sharply, and that is what made this small.** `TelegramConfig.group_id` has exactly **one `src/` reader** — `watchdog.py:118`/`:121`. The main pipeline never touches it: it takes its chat id from the SessionProfile (`instance.delivery.chat_id`), and all three profiles already carry the current supergroup `-1004419477368`. The watchdog is the outlier *by design* — it is deliberately cross-product and env-driven, and it imports light to stay independent of the pipeline it watches. So the change cannot affect signal, brief or UOA delivery, and — verified by redacted grep, `TELEGRAM_GROUP_ID` **is** set at `.env.prod:153` — it is a **no-op in correctly-configured production**. It bites in exactly one situation: the one that caused the incident. **The counter-risk was checked, not assumed:** a blank default could have traded misdelivery for total silence on a fresh install — except `.env.example:275` already ships `TELEGRAM_GROUP_ID=-1004419477368`, the current supergroup, so any env derived from it is configured correctly and the only way to reach the blank is to delete a key that the template supplies. **Fail-closed-by-default is already this file's convention, not a new idea** — `hedging_0dte_thread_id: int = 0` and `signals_staging_thread_id: int = 0` both default to *disabled* with the reason written in place; a delivery TARGET defaulting to a real group was the odd one out. ⚠️ **Silence was the second half of the defect.** Skipping the send is correct, but on its own the only trace would have been `watchdog.dead_man_triggered`, which is logged either way and therefore **cannot distinguish “alerted” from “could not alert”** — a blank group would have turned a misdelivery into a total loss of the alert with no evidence. Hence `watchdog.dead_man_alert_undeliverable` at ERROR, carrying `reason="TELEGRAM_GROUP_ID is not set"`; the pair now reads *down AND nobody was told*. 🔎 **The write-once golden fixture caught the change, as designed — and was reconciled, not regenerated.** `test_golden_config_snapshot_clean_defaults` compares the whole render byte-for-byte and says *“a diff means a GC config value moved. STOP and reconcile; do NOT regenerate the fixture.”* So the drift was **measured** before anything was touched: the fixture was stashed, the test's own regeneration path (which owns the correct env isolation) was let run, the two were diffed, and the original restored in a `finally` — **exactly one line moved**, `golden_config_gc.json:466`. That one line was then edited by hand. Regenerating would have passed just as green while hiding any second value that had drifted with it. **Verification: 3 new tests, mutation-proved three ways.** They live in `tests/test_monitoring.py`, whose module docstring has claimed *“registry, market hours, service, watchdog”* while containing **no watchdog test at all** — the sole mention was inside another docstring. Reverting the default fails 1; deleting the `elif bot:` log branch fails 1; inverting the deliverability condition fails 2. The loop is a bare `while True`, so it is driven through exactly one stale-heartbeat iteration by raising `CancelledError` from a patched `asyncio.sleep` — the loop's own documented exit (it is the one exception re-raised rather than swallowed, `watchdog.py:146`), so a test exit cannot be mistaken for `watchdog.loop_error`. 🔧 **Test-harness finding worth keeping:** `caplog` captures **nothing** from this module. `watchdog.py` logs through structlog, `structlog.configure` is only ever called in `core/logging.py:49` (an app-startup path no test runs, and `conftest.py` does not call it), so under test the default stdout factory applies and no record reaches the stdlib handlers pytest installs — the lines appear in captured stdout and `caplog.records` stays empty. The repo has **both** logger families (`signal_attempts_digest.py:16` is stdlib `logging.getLogger`, which is why `caplog` works there), so the capture mechanism must follow the logger: `structlog.testing.capture_logs` for structlog modules. **Follow-up, blocked not forgotten:** a compose-side `${TELEGRAM_GROUP_ID:?...}` guard on the watchdog service — matching the idiom already used for `GC_TELEGRAM_BOT_TOKEN` — would turn the stale-env case into a refusal to start. It cannot be committed yet: `docker-compose.yml` still carries the uncommitted temporary `RITHMIC_CONTRACT_OVERRIDE`, so any path-scoped `git add` of that file would sweep the landmine into history. Do it with the override removal. | Yes — `git revert ea50030` (restores the old default; the fixture line reverts with it). |
| **D66** | **#93 / B905 — all 28 bare `zip()` sites ruled and annotated; the rule is now ENFORCED, and the one-command bulk fix would have been exactly wrong. Commit `4119efb`.** | 🔑 **Ruff had a fix available and it points the wrong way.** `--unsafe-fixes` adds `strict=False` to every site — verified by running it on a scratch file, not assumed. That is behaviour-preserving, which is precisely the problem: it would have permanently written *“a length mismatch here is fine”* into **14 sites where a mismatch is a defect**, and left the rule looking enforced while enforcing nothing. **The split is 14/14, and it is not a preference — half the sites would raise on EVERY call under `strict=True`.** 13 are `zip(xs, xs[1:])` sliding windows (pairwise gaps, monotonicity checks, sign-flip counting, target ordering) where the operands differ by exactly one BY CONSTRUCTION → `strict=False`, which now states that intent instead of leaving it to be re-derived. The 14th `strict=False` is the only judgement call: `probe_liquidity_cob.py:48` is a **diagnostic that exists to find malformed bridge frames and has to survive one to report it** — its docstring claimed to mirror the production decoder, which is now strict, so the divergence is documented in place rather than left as a silent inconsistency. 🔎 **The 4 wire-format sites are the real change, and the safety was EXECUTED, not reasoned about.** `nats_feed.py:1050/1055` (live MBP decode) and `recorder/capture.py:339/344` zip parallel price/size arrays straight off the bridge. Truncating to the shorter one yields a book with a level **quietly missing** — fed into the order-book state and on into liquidity/absorption/SVI, or baked into the replay tape, with no trace anywhere. And if the size array is absent entirely (`_g(...) or []`), EVERY level is dropped and the frame still looks well-formed. `strict=True` makes that a raise — which is only safe because both call sites already wrap the decode: `_on_tick_message` increments `_deserialize_errors` plus the per-type counter (both on `get_status()`) and logs; `_on_mbp_message` increments `decode_errors` and logs `recorder.mbp_decode_failed`. **The frame is lost either way; now it is lost VISIBLY.** That containment is the claim the comments make, so it is pinned by 3 new tests rather than asserted: one that the ragged decode raises, one that `_on_tick_message` turns it into `{"mbp": 1}` with an empty queue, one that the recorder counts it and writes no row. **All 3 fail against a mutation reverting the two zips to bare** — the discrimination was measured, not assumed. **The remaining 8 `strict=True` sites are FREE, each for a reason checked at the source:** `_pearson` (`svi/tracker.py:657`) already returns 0.0 on `len(x) != len(y)` twelve lines above, so strict keeps that guard load-bearing; `runtime.py:464/:530` zip against `asyncio.gather`, which returns one result per awaitable in order, and the failure mode there would be **misalignment — every finding attributed to the wrong specialist** — not truncation; `history_api.py:1399` zips `pairs` against `rows` where `pairs` is a 1:1 comprehension over `rows` at the call site (`:1092`); `etl_options_db.py:411` maps `cur.description` onto a fetched row, where DB-API guarantees equal length and a mismatch would silently write the **wrong column mapping**; and the two eval scripts zip their inputs against `score_batch`, which appends exactly one result per input unconditionally (`ai/eval.py:247`/`:306`). ⚠️ **Honest coverage note:** `_dedup_date_rows` has **no direct test** — the only reference in `tests/` is a comment on the fallback path that mirrors it. Its strict rests on the 1:1 comprehension being read, not on a test; it cannot change behaviour, but nothing pins it. **`B905` is out of the ignore list**, so `ruff check .` now fails on a new bare `zip()` anywhere in the repo, and the ruling summary lives in `pyproject.toml` where the next author will hit it. ⚠️ **`scripts/calibrate_regime_cdf.py` is UNTRACKED and deliberately NOT staged** — planning and calibration artefacts in this tree are untracked by convention and may belong to a concurrent session, so sweeping it into a commit is not mine to do. Its 3 sites were fixed locally anyway, to keep `ruff check .` green repo-wide, and all 3 are behaviour-neutral (two sliding windows plus a zip of two lists built from the same `pcts` in the two preceding lines). If the operator commits that script later it arrives already compliant. **Verification:** 545 passed across the 17 test files covering every touched module, then the full suite at **4434 passed / 27 skipped / 0 failed in 6m50s** (4431 baseline + exactly the 3 new tests). | Yes — `git revert 4119efb`; the 14 `strict=False` sites are pure annotation, so a revert only restores silent truncation at the 4 wire sites. |
| **D67** | **#94 / Telegram formatting sprint Phase 5 — all 7 orphaned operational formatters wired across 10 call sites; D62's rationale for the last one did not survive measurement, and D64's companion finding turned out to be DEAD CODE, not a wiring gap. Commit `74a262e`.** | 🔑 **D62 said the watchdog “inlines deliberately to stay import-light”. Measured, not assumed: importing `telegram.formatters` there costs **+7ms and +11 modules** against the module's existing **973ms / 1060 modules**, it pulls in no `booksmart.monitoring` module (so no cycle), and it does not drag sqlalchemy in on its own. The rationale was protecting 0.7% of a startup cost in exchange for a second hand-maintained copy of the dead-man alert text.** The watchdog's module docstring claimed it imports only `core.database` and `config`; that was already untrue of `core.timezone` and is now untrue of `telegram.formatters`, so it was corrected rather than left as a lie about its own imports. 🔎 **The one genuine defect risk in this change is `parse_mode`, and it is the reason the watchdog was done last.** That module holds a raw `telegram.Bot`, not `BookSmartBot`, so **nothing downstream reads `parse_mode` off the `TelegramMessage`** — the formatter returns HTML, so wiring it without threading `parse_mode` into `send_message` would deliver literal `<b>DEAD MAN TRIGGERED</b>` markup **on the one alert that only ever fires when the system is already down**. Pinned by a test that asserts `ParseMode.HTML` on the kwargs, and mutation-verified: deleting the kwarg fails it. ⚠️ **`format_monitoring_alert` could NOT be wired at `_deliver_alert` without a signature change, and the tempting shortcut was wrong.** Two of the three `_safe_alert` callers prefix `"WARNING: "` but `notify_indicator_reset` never did — so recovering severity by splitting on `": "` would have been guesswork **on exactly the message that has no severity to find**. `severity` is now an explicit keyword-only parameter and the two prefixed bodies dropped the prefix the header renders. **Indicator reset ruled INFO, not WARNING**: roll and daily resets are expected boundaries and the reconnect case is already alerted by `record_feed_reconnect`, so WARNING would cry wolf twice a day on the two benign reasons. 🔑 **Wiring a formatter exposed a latent wart in it, so it was fixed rather than shipped.** `format_brief_fallback_alert`'s non-matching branch echoed the raw text under a bold `MARKET BRIEF ALERT` title — but the producer (`orchestrator.py:989`) prefixes its own `<TYPE> ALERT` heading, so the title printed **twice**. Invisible while the formatter was orphaned, and it fires only when the wording has drifted, i.e. on the branch nobody is watching. Fixed with `_strip_brief_title`, already in the module for this purpose. ⚠️ **The branch that matters had no coverage at all.** The only in-tree fixture for this alert (`test_briefs_pipeline.py`) uses wording that does **not** match `_BRIEF_FALLBACK_PATTERN`, so the *parse* branch — the one rendering structured Primary/Attempts/Fallback fields, and the one the live producer actually hits — went live uncovered. The real shape from `orchestrator.py:989-994` was run through the formatter, confirmed to parse, and pinned. That fixture was left alone otherwise: its test is about ORDERING (alert before brief), so its expectation now wraps the formatter instead of duplicating rendered HTML. **All 7 formatters had ZERO tests** — orphaned in both directions — so 7 unit tests were added; `_message_text` asserts `ParseMode.HTML` on the way past, which is the invariant that makes markup render instead of arriving literal. 📢 **Operator-visible wire-format change, flagged before it was made and approved:** the heartbeat was `Feed: connected \| Bridge: STREAMING \| HB RTT: 12ms`; it is now a rendered `Metric \| Value` table, `Bridge RTT` rather than `HB RTT`, and titles are upper-case (`BOOKSMART ALIVE`). That is the sprint's intended design, not drift. 🛑 **D64's `mark_last_staging_attempt_suppressed` rider is NOT a wiring bug — do NOT wire it.** Its only intended caller, `_shadow_loop_once`, **has no production caller** (the sole reference in the repo is its own test file), and the live orchestrator sets `suppressed_duplicate` **at INSERT time** (`orchestrator.py:1882` / `:1961` / `:2223` via `record_staging_attempt`) instead of flipping it afterwards. So the post-hoc updater is **architecturally superseded by the mech_shadow cutover**, not merely unwired; wiring it would be redundant at best and could double-flag the measurement unit for the shadow soak. Left in place per *mention dead code, don't delete it* — removing `_shadow_loop_once`, its test and this function is an operator call, and it is a bigger cut than it looks. **Deliberately NOT wired:** 3 `broadcast_monitoring` callers stay plain strings (`main.py:894` unfillable-coverage-gap warning, `main.py:3421` backfill stats, `signal_attempts_digest.py:39`) — none has a corresponding orphaned formatter, so they sit outside #94. Mixing types is safe: `split_message` routes through `as_telegram_message`, which escapes a bare `str` via `plain_message`. **Correction for the record:** D62 counted “six `broadcast_monitoring` calls” in `monitoring/service.py`; the measured number is **five** (`:271`, `:278`, `:725`, `:760`, `:881`). Immaterial to D62's ruling, which rested on the 33-of-40 wired split, but the number was wrong. **Test strategy:** 36 message-extraction sites became `.text` (a bare `str` has no `.text`, so this implicitly pins the type too), and the heartbeat's 10 assertions were rewritten to parse the table into a dict — `render_table` pads each column to its widest cell, so substring matching would silently depend on which OTHER rows that particular message happened to contain. Parsing also upgrades containment to equality and lets an absent Bridge row be asserted as a missing KEY rather than as the absence of a string. 🔎 **The full suite caught a test I had not touched, and it was right to fail.** `test_monitoring_plain_text.py::test_threshold_alert_text_is_plain_text` (present since the seed commit) pinned the threshold alert as the literal string `"CRITICAL: Database unreachable"` **and banned three emoji**. Neither assertion survives, but for different reasons, and the file could not simply be deleted: it holds the **only** `db.healthy` coverage in the repo — `tests/integration/test_monitoring_thresholds.py` covers `bridge.connected`, `bridge.heartbeat_rtt_ms` and `feed.connected` and never touches it. So it was **retargeted and renamed to `test_monitoring_db_threshold.py`**, keeping the load-bearing part (`db.healthy=0` sustained past the window fires exactly one CRITICAL naming the database) and dropping the wording snapshot. Renamed rather than left in place because a file called `plain_text` asserting HTML is the same species of self-describing lie as the watchdog docstring fixed above. **The emoji ban was dropped on an operator ruling given the same day**: emoji are welcome, only excessively cartoonish ones are not — which is a judgement no assertion can carry, so no proxy assertion was invented in its place. 📢 **A related claim of mine was wrong and is corrected here: I reported that the formatters emit no emoji at all.** The grep behind that tested seven hand-picked glyphs, so it could only ever show those seven absent; an AST sweep of every shippable string literal (comments and docstrings excluded) finds **five** glyphs in `src/`, four of them in `formatters.py` — `⚠️` (`format_watchdog_dead_man_alert`), and `⚡` / `✓` / `✗` plus three `→` in `format_regime_watch_advisory`. The other 22 `→` are log lines that never reach Telegram. Two formatters of 41 carry any glyph at all. **Emoji ruling (operator, 2026-07-26):** wiring the dead-man formatter silently dropped the `🚨` the inline text had led with; it was restored for parity, then **swapped to `⚠️` on operator ruling** — the revolving light was too cartoonish. `U+FE0F` is part of the fix, not decoration: bare `U+26A0` renders monochrome on most clients, so omitting the selector would lose the yellow triangle while still satisfying a laxer assertion. The emitted codepoints are pinned as `U+26A0 U+FE0F`. Mutation-verified: reverting the threshold site to plain text fails the retargeted test on `'str' object has no attribute 'parse_mode'`. ⚠️ **A genuine pre-existing defect surfaced while bounding this change's blast radius — logged as #96, NOT fixed here.** `split_message` splits on length (`DEFAULT_MESSAGE_MAX_CHARS = 3900`) with **zero awareness of HTML tags**. Measured: a 5185-char `<b>TITLE</b>\n<pre>prose</pre>` body splits into 3 parts, one with `<pre>` opened and never closed and one with the reverse — Telegram rejects unbalanced entities with a 400 and **drops** those parts rather than degrading them. The exposed callers are already-wired: **`format_signal`** wraps unbounded `reasoning` prose in `preformatted` (`:570`) and `format_hedging_pressure` wraps `event.narrative` (`:808`) — the first of those is the operator's primary output. **#94 itself adds no exposure, and that was measured rather than assumed**: the 7 new messages are 48–217 chars (started 70, stopped 48, heartbeat 217, dead-man 167, alert 113, brief-fallback 151), and the only variable-length body — `report_pipeline_duration_ms`'s `breakdown`, which IS live from `options/engine.py:1251` — is a fixed 4-field numeric f-string. Whether #96 has actually bitten in production is unmeasured; the send path should be grepped for logged 400s before a fix is chosen. **Verification:** `ruff check .` clean; 4 mutations (drop `parse_mode`, restore the doubled title, pass `0.0` instead of `None` for an absent bridge, revert the threshold site to plain text) each CAUGHT and reverted; full suite 4442 passed / 27 skipped / 0 failed (up from the 4434 baseline). | Yes — `git revert 74a262e` restores the inline text at all 10 sites and returns the 7 formatters to orphaned-but-present. No schema, no data, no live-path logic: presentation plus one severity parameter. |
| **D68** | **Emoji pass — a semantic glyph on the title of every formatter that reaches a LIVE delivery category. My “15 topics” reading of the topology was WRONG, and the pass then introduced a four-formatter defect of its own before it was caught. Commit `72308e6`.** | 🛑 **The scope correction is the main finding, and it was the operator's, not mine.** I reported 15 Telegram topics needing glyphs. That number came from the constructor defaults in `bot.py`/`config.py` — which are the **retired supergroup's** map, a group the operator says is bound to be deleted. The live routing authority is `config/profiles/*.yaml` (named by `.env.prod:142`), and it lists **four** topic kinds: per-product `briefs` and `signals` plus shared `news` and `monitoring` (GC 12/14, ES 2/4, NQ 8/10, chat `-1004419477368`). `resolve_delivery_threads` (`products/profiles.py:380`) resolves any category absent from the whitelist to `None` and suppresses it at the send choke point, and env “can never resurrect a category the profile omitted” — so the 11 retired categories (liquidity, key_levels, svi, delta, liquidity_marker, hedging, hedging_0dte, signals_staging, large_trades, absorption, uoa) are dead scaffolding that emits nothing. **A 35-formatter pass had already been applied on the wrong number and was reverted with `git checkout --` before it reached a commit**; the shipped pass touches 14. This independently re-confirms the known “UOA dark” root cause: ES/NQ carry `uoa: true` in features but have no `uoa` thread in `delivery.threads`. **This was the SECOND time in the session I took a narrow read for a general one** — the first was claiming the formatters emit no emoji at all off a seven-glyph grep (see D67). 🔎 **The pass then introduced a defect of its own, in four formatters, and it is the same species as D67's doubled title: a two-branch formatter where only the unwatched branch was handled.** The script took the FIRST `bold()` in each function. In `format_brief_message`, `format_breaking_news_digest` and `format_weekly_macro_releases` that first bold is the **empty/fallback** branch — so an empty brief, an empty news digest and an empty macro week would have shipped badged while **every real brief, every actual headline digest and every populated macro week went bare**. `format_signal_update`'s id-only branch (old persisted events lacking instrument/signal_type) was missed the same way. Caught by a source check across all glyphed formatters rather than by rendering — rendering the fallback is exactly what would have hidden it. ⚠️ **The first version of that check was itself blind:** it classified `lines = [bold(...)` as body rather than title, which is precisely the form the news and macro content branches use, so it reported those two clean. The detector was fixed before its verdict was trusted; the re-run confirms every title-position `bold()` in a glyphed formatter now carries its glyph, and both branches were rendered side by side to prove it rather than inferred. 🔑 **Two glyph choices are mine, logged as such, because the operator's ruling (emoji are welcome, nothing too cartoonish) settles taste but not semantics.** Signals get a **direction** glyph rather than a topic badge — `🟢` LONG / `🔴` SHORT — because the thing worth seeing at a glance in a list of signals is the side. Anything that is not LONG/SHORT gets `⚪` instead of defaulting to a direction: `UNKNOWN` reaches this path from old persisted payloads and **must not read as a long**. Monitoring alerts get a **severity** glyph — `ℹ️` INFO / `⚠️` WARNING / `⛔` CRITICAL — so a CRITICAL is distinguishable from an INFO in a phone notification preview without reading the word; an unrecognised severity falls back to `⚠️`, not `ℹ️`, on the principle that an alert nobody anticipated should not look quieter than one that was. 📢 **The abacus was dropped, on the operator's own follow-up.** They asked for `🧮` for liquidity, then clarified they were answering an earlier map and “if it's not used anywhere that's fine” — liquidity is one of the 11 suppressed categories, so no liquidity formatter can reach Telegram and the glyph would have been decoration on dead code. **Form is `"GLYPH " + bold(...)` at every site** — never a glyph nested inside an f-string quote, and the bold SPAN is left byte-identical, which is why the existing telegram/brief/news/signal tests pass with **zero** assertion changes. **`format_regime_watch_advisory`'s `⚡` was deliberately left alone**: it is pre-existing, the operator explicitly approved it, and it sits INSIDE the `bold()` — moving it out to match the new convention would alter `<b>` content for no operator-visible gain. The dead-man `⚠️` (D67) likewise keeps its `f"⚠️ {bold(...)}"` form. **Verification:** `ruff check` clean on the touched file; 1138 passed / 3 skipped / 0 failed across the telegram, brief, news, macro, monitoring and signal selection; full suite **4442 passed / 27 skipped / 0 failed in 7m25s** — identical to the post-#94 baseline, as a no-new-tests presentation change should be. Both branches of all four two-branch formatters rendered and compared. | Yes — `git revert 72308e6`. Presentation only: one file, title strings, no routing, schema or logic. The glyph sits OUTSIDE the `<b>` span at every new site, so a revert cannot disturb title text. |
| **D69** | **#96 / `split_text` was HTML-tag-blind — any body past 3,900 chars shipped one part with an unclosed tag and the next with a bare closer, and Telegram 400-drops BOTH. Fixed by closing open tags at each part's end and reopening them at the next part's start. Commit `18deb5b`.** | 🔎 **The defect (found in D67 while bounding #94's blast radius, fixed here):** the splitter cut on length and newlines only. Telegram parses each message independently and rejects unbalanced entities with a 400 — the part is DROPPED, not degraded, and `_send_to_topic` correctly treats BadRequest as permanent (no retry can help). The exposed callers are exactly the long, high-value messages: `format_signal` wraps unbounded `reasoning` in `<pre>` (the operator's primary output) and `format_hedging_pressure` wraps `event.narrative`. 🔑 **Fix shape:** every part closes the tags still open at its end; the next part reopens them **with attributes intact** (a spanning `<a href>` keeps its link, not a dead bare `<a>`). The reopened tags are prepended as plain text to the remainder, so the next iteration's stack accounts for them with no carried state. A budget walk-down re-derives the cut when appended closers would push a part past `max_chars` — content moves into the next part, never dropped; the budget strictly decreases, so it terminates. **Balancing is gated on `parse_mode`:** plain-text messages keep the exact old behaviour, where an angle bracket is literal content that must not be “repaired” into markup; tag-free HTML splits byte-identically to before, which is why all 13 pre-existing rendering tests pass unchanged. ⚠️ **My first test expectation was wrong and the code was right.** I asserted part 1 of the measured #96 shape (`<b>TITLE</b>\n<pre>…5k chars…</pre>`) would end `</pre>` — but the pre-existing boundary preference cuts at the lone newline after the title, so part 1 is the bald title and the `<pre>` block spans parts 2..n. The test was corrected to assert the property that matters (every part balanced, every pre-carrying part opens AND closes it, no content lost) rather than bending the splitter to a wrong guess about its boundaries. 📢 **Production incidence measured, not assumed — and measured BEFORE deploy destroyed the evidence.** The three exited product containers' logs (the full lifetime of the 2026-07-25 07:57 image, ~25h ending at the stack stop) were grepped for `Can't parse entities`, `Permanent send failure` and `Failed to send to topic`: **zero hits in all three**. So #96 is a proven MECHANISM with no observed incident in the observable window — which was mostly weekend/quiet with few emissions, and earlier container generations' logs are gone. The fix is preventive, and the alternative (waiting for a dropped signal to prove it) is measuring by losing exactly the message that matters most. **Verification:** `ruff` clean; 397 telegram/bot/brief tests pass; mutation (neutering the balance) fails all 4 new tests and was reverted; full suite green before push. | Yes — `git revert 18deb5b`. One function + one gate parameter, no callers changed (`split_message` passes the flag). A revert restores silent 400-drops on >3,900-char HTML bodies, nothing else. |
| **D70** | **Fable doc-review finding 1 acted on without waiting: retro phase review (opus-phase-reviewer, xhigh) launched over the unreviewed D55–D69 tail (`3eea49b^..7b02584`), live-path commits first.** | The 2026-07-26 Fable-at-max review of this log + the register found the run's tail shipped with no recorded independent review, while per-phase review is the standing routing default for the live emission path. The stack is dark until the Sunday reopen, so a retro review still lands before anything the tail touches goes live; it ran in parallel with the deploy and blocked nothing. Its findings route to the operator with the close-out report — they gate nothing mechanically. | n/a — read-only review. |
| **D71** | **First real `deploy.ps1` run hit TWO latent blockers; both dispatched — `CADDY_DOMAIN` absent from the env (documented local form applied) and the 0017 pre-drop gate misfiring on every revision except literally 0017 (fixed `b34d79a`).** | The gate tested the whole `alembic current` blob for “contains 00xx but not 0017” — false only when the DB sits exactly AT 0017. Prod is at **0026 (head)**, 0017 long applied, `C:\booksmart-backups` nonexistent: it demanded pre-drop archives with nothing left to archive. It never fired before because every prior deploy used the raw compose command (register §deploy-path correction), bypassing `deploy.ps1` entirely. Fix parses the revision off its own line (the blob carries docker stderr status noise; mid-line hex ids are the known grep-429 trap) and compares numerically `< 17`; verified on four regimes (at-head 0026 / pre-0017 / exactly-0017 / fresh-empty) before commit. `CADDY_DOMAIN`: set `$env:CADDY_DOMAIN='localhost'` per README:410 + this doc's Deploy command note; now also a deploy-notes BEFORE bullet. | `git revert b34d79a` restores the misfire (re-blocks every future `deploy.ps1` run at any revision ≠ 0017); the env var is per-shell, nothing persisted. |
| **D72** | **Retro-review findings fixed same day (`4034a7f`): splitter no-progress hang, entity-only-part 400, and a fuzz-found leading-tag fragment — all three could each stall or silently truncate Telegram delivery on adversarial content.** | The retro review demonstrated the hang at production defaults (synchronous in `_send_to_topic` — one message would freeze the whole product process). None reachable from today's formatters, so fix-first was optional for Sunday; fixed anyway while the stack was dark. Suite 4450/27/0; 2,000-trial tag-soup fuzz terminates with content preserved; 3 curated regressions. Redeploy of `4034a7f` was BLOCKED by the permission classifier (twice) — handed to the operator; the running image (`7b02584` src) is the reviewer-cleared one, so Sunday is unaffected either way. | `git revert 4034a7f`; the running image predates the fix regardless until the operator redeploys. |
| **D73** | **App login passphrase RESET with explicit operator permission: operator-supplied value hashed (`scrypt`, round-trip asserted), stored via targeted `sed` on the single `.env.prod` key (`$$`-escaped — compose interpolates env_file), 3 product containers recreated, login proven by the 18-route sweep.** | The 2026-07-26 04:09 rotation left the passphrase known to NOBODY (operator: “i genuinely dont know it”; hashes don't reverse; both historical sweep values rejected live). Ruled out the structural alternative first: the container hash was well-formed (6 `$`-fields, `$$` collapsed), so login wasn't broken — the secret was simply lost. NOTE: the operator chose to paste both the old hash and the new passphrase into the session; both are transcript-exposed — rotate at will (same 3-step path, ~2 min). | Old hash line is in the session transcript verbatim; restore = same targeted `sed` + container recreate. |
| **D74** | **Operator ruling (2026-07-26, UI-sprint item 11 / U13): the regime-flip entry signal is `FADE` → opposite-direction `ONSET`, NOT bare drift onset. Recorded here, built under *Signal quality & regime* — it belongs to the emission programme, not the UI sprint.** | 🔑 **The premise the operator was checking is already satisfied and that had to be stated before the ruling meant anything: Plan 2 IS live**, and has been since the 2026-07-20 relaunch — the detector, `booksmart_data.regime_transitions`, and the `TRANSITION_ALIGN` term in the emission score. What was deliberately left out is drift **onset as a standalone entry trigger** (63–83 % of fresh onsets revert to BALANCED within 3 min; ~10 false onsets/day at 5m), and that omission stands. The approved alternative is the council's: a fade out of a trend, then an onset the other way, as the reversal signature. 🔎 **Measured before recording, against the live table at 2026-07-26 22:30Z** (ESU6 150 rows, NQU6 117, GCQ6 50; PRICE axis: ONSET 120, FLAP_RESOLVE 106, FADE 22, ESCALATION 20 — VOL_SHIFT 49 is the VOL axis). Three things the build has to be designed around, none of them obvious from the ruling's wording: **(1) it is a THREE-row sequence, not two.** All 22 FADEs leave a `TRENDING_*` label and all 120 ONSETs enter from `BALANCED` — so on the 16 FADEs that land on `DRIFT_*` the intermediate hop to BALANCED is a separate `FLAP_RESOLVE` row (`DRIFT_UP→BALANCED` 62, `DRIFT_DOWN→BALANCED` 44). A rule reading two *consecutive* rows per instrument would silently match only the 6 `TRENDING_*→BALANCED` FADEs and miss the majority. **(2) The confirmation lag is long and the window choice is the whole signal.** Pairing each FADE with a later opposite ONSET on the same `(instrument, window)`: **1** hit at ≤30 min, **6** at ≤60, **9** at ≤90, **10** at ≤120. At 30 minutes the rule fires once in six days; at 120 the median entry is ~an hour after the trend broke, by which point a good part of the reversal has happened. That trade-off is the design decision, and it is not settled by this ruling. **(3) The 10 pairings are TWO market episodes, so dedup is mandatory, not a nicety.** 07-23 13:18–15:49 (all DOWN-fade → UP-onset: GC 15m, ES 1h ×2, NQ 1h) and 07-24 15:30–16:13 (all UP-fade → DOWN-onset: ES 15m/30m/1h ×2, NQ 1h ×2). One turn shows up on several ladder rungs *and* on both correlated index products — un-deduped, a single reversal emits up to six signals, which is how a rare signature becomes noise. **Not built here** — this is the live emission path, it needs its own plan and review, and the UI sprint has no business changing what emits. | n/a — a ruling plus a build item; no code. |
| **D75** | **Operator ruling (2026-07-27, S47): an INVALIDATED signal is DRAWN ON THE CHART, DIMMED — not hidden. Shipped `a8b52f0`: `useOverlayData.ts` stops dropping them, `SignalPinLive` gains `invalidated`, and `pins.ts` draws the same arrow at `globalAlpha` 0.35.** | 🔑 **The filter was not a cosmetic preference — it was the reason the chart had no signal overlay at all.** `useOverlayData.ts:263` dropped every INVALIDATED card before it became a pin, and at the time of the ruling the DB held **126 INVALIDATED vs 122 ACTIVE**, so roughly half of all signals were unrenderable by construction. Re-measured on the live table when the fix went in, the picture was worse than that: over the **last 14 days there are ONLY invalidated signals** — ESU6 3, GCQ6 4, and **zero** in any other status. The chart's signal layer had been drawing nothing whatsoever, and no amount of waiting would have changed it. 🔎 **Two design points, both measured rather than assumed.** **(1) The redraw key had to widen or the fix would be invisible in the one case that matters.** `syncSignals` skips the assign+redraw when the derived pin set matches the last one, and the key was `ts:price:dir` — with `invalidated` now changing the pixels, an ACTIVE→INVALIDATED flip mutates *only* that field, so the old key would have swallowed exactly the transition the operator asked to see. Key is now `ts:price:dir:invalidated`. **(2) Alpha is restored per pin, not per pass.** The pins overlay runs inside the engine's single shared post-price pass (the D22 seam), so a bare `globalAlpha = 0.35` would have dimmed every overlay drawn after it; `save()`/`restore()` bracket each dimmed arrow and a test asserts the pass gets `alpha=1` handed back. ✅ **Verified on the live ES chart, not just in unit tests** — the invalidated ES LONG at entry 7504.0 (07-27 00:55Z) renders as a 12×11 px cluster of 72 bull-coloured pixels at alpha **89/255 = 0.349**, canvas (1225–1236, 126–136). ⚠ The obvious pixel assertion is the wrong one: `getImageData` returns **un-premultiplied** RGBA, so a 0.35 bull fill comes back as `(32,138,92)`, not the exact `(31,138,91)` — an exact-match scan reports **zero** matching pixels and reads as "the fix did not ship". | Yes — `git revert a8b52f0` restores the filter. Frontend-only, docs + `frontend/`; no container rebuild. |
| **D76** | **Investigated "why are so many signals invalidated" (operator question, 2026-07-27), then SHELVED by the operator with no code written. Findings recorded under *Signal quality & regime* → "Stop sizing" so the measurement does not have to be repeated.** | 🔑 **The answer is not a defect in the lifecycle machinery, and that had to be established before anything else was worth saying.** Replaying `public.minute_bars` against every June GCQ6 signal with a numeric stop: **115 of 115 INVALIDATED signals genuinely had price reach the stop**, median **12.7 min** after emission; 22 of 24 ACTIVE ones correctly never did. **The cause is stop sizing** — average stop **4.29 pts** against a **median 5m GC range of 4.70 pts**, so **58 %** of 5m bars and **91.6 %** of 15m bars exceeded the whole stop on their own. The count is then inflated by a **four-day emission flood** (06-18 **54** signals, 123 over four days = 73 % of GCQ6's lifetime output, up to **15** in one killzone slot) and by a **fake denominator** — all **77 GCM6 signals carry a NULL `stop_loss`** and were never eligible for invalidation, so no cross-contract ACTIVE:INVALIDATED ratio means anything. ⚠ **Two premises I had to test and discard, both of which would have produced a confident wrong answer:** `check_confirmation` (`orchestrator.py:3525`) flips a signal to INVALIDATED whenever the LLM reply lacks the literal `"CONFIRMED"` — it fails *toward* invalidation and reads as the obvious culprit, but it has **zero callers**; and `signal_events` holds only 22 TARGET_HIT + 12 STOP_HIT starting 2026-07-08, which looks like "the invalidations were never recorded as stop-outs" when it actually means the *recorder* postdates them. **Deliverable of the sitting: a usable finding — MEDIUM confidence (77.9 % invalidated) is statistically indistinguishable from LOW (80.4 %), while HIGH is 31.6 %.** | n/a — investigation only, no code. Resume from the build item. |
| **D77** | **Operator ruling (2026-07-27): the follow-through star is ACHROMATIC — white on dark, black on light — and a follow-through print DRAWS ABOVE the pins. Shipped `f86bdbb`.** | 🔑 **These are two different defects wearing one report, and only one of them is about colour.** The colour half supersedes the side-hue shading that shipped the previous day (D-U22): the operator's argument is that a star only ever exists *inside* a bubble, so it always has a saturated backdrop and never has to identify its own side — the bubble already does that, and one tone stops a buy FT and a sell FT reading as two different marks. The overlap half is **z-order**, not styling: `ChartEngine` draws `this.overlays` front-to-back in registration order (`ChartEngine.ts:921`), and `useOverlayData` registered the large-trade overlay *before* the pins overlay, so an absorption square or sweep diamond on the same price and minute drew over the print it annotated — exactly the symptom reported. 🔎 **Three design points.** **(1) Split the marks, don't raise the overlay.** Registering large trades wholesale after the pins would put *every* bubble over the signal arrows and reaction flags, which is not what was objected to. The overlay now registers twice — `base` under the pins, `ft` over them — and each instance skips the marks that belong to the other layer. **(2) The D10 denominator must not fork.** Both layers compute `maxSameKindInView` over EVERY in-view print, not their own share; scoped per layer, a print would change radius the moment it gained a follow-through, turning a z-order fix into a silent sizing bug. **(3) FT membership is gated on `gear.ftBadges`, so turning the badge off restores the old stacking** — with no star drawn there is nothing to keep clear of. ⚠ The old shading helper returned `rgb(NaN,…)` on a malformed token and needed a fallback; an achromatic star cannot, but `isLightSurface('')` still reads a missing custom property as DARK → white star, which is the pre-theme default and is now asserted rather than assumed. ✅ tsc clean, 115 files / **1038** passed (+2 z-order tests), lint unchanged at 17 pre-existing errors in untouched files, bundle `index-Bol_Jg3F.js` confirmed served by caddy. | Yes — `git revert f86bdbb`. Frontend-only (`frontend/src/features/chart/`); `npm run build` is the deploy, no container rebuild. |
| **D78** | **U17 (operator 2026-07-27, "events and struct load afresh every time they are clicked on"): the four EVENTS/STRUCT hydrates now cache their result per app session in a new `lib/viewCache.ts`, so a rail `<Link>` return is stale-while-revalidate instead of a cold reload.** | 🔑 **Nothing was made lazier, and that is the whole design.** Every hydrate still fires on mount and on every reconnect (D-H1) and the 5-min refreshes still run — what changed is that the unmount no longer *throws the answer away*, so the return frame renders the last good rows behind the refresh instead of an empty table. This is D-U12 (specialists) generalised after a third and fourth page showed the same defect; `specialistCache` is deliberately left alone. 🔎 **Three design points, one of them the thing that would have made a naive port fail.** **(1) `useStructureLive` had to hoist its two accumulating buffers as well as its rendered snapshot.** The reaction map and the 1-min session buffer were `useRef`s; caching only the snapshot would have shown the session ranges for exactly one frame and then let the 1s clock recompute them from an empty buffer — a blank arriving a second late is *worse* than the one it replaces. Falsified rather than assumed: re-clearing the buffers on mount fails the new remount test (`expected null to be 110`) and nothing else. **(2) The EVENTS key carries the window** (`{product}\|{since}-{before}`), because cached LIVE rows satisfying a RANGE mount would make the picker look ignored. **(3) `isCold()` is read fresh via `getState()` on every call, never off a closure** — the effect outlives many cache writes, and the same flag decides both whether to blank and whether a failure may repaint `error`, so a refresh that fails over rows already on screen leaves them there. ⚠ **D-U12's trap was fixed at the root instead of repeated.** A cached entry outlives an unmount, so a warm entry from the previous test suppresses the loading/error state the next one asserts — three suites broke the moment the hoist landed. U12 answered with a per-file `beforeEach` clear, which is a trap for whoever adds the *next* cache; now `createViewCache` registers its own reset and `src/test/setup.ts` calls `resetAllViewCaches()` in the global `afterEach`. ✅ tsc clean, 112/112 orderflow + structure (**+8** cache tests), 1040/1040 full suite before them, **lint 17 → 16** — the EVENTS hydrate's synchronous `setResult(loading)` was a genuine `react-hooks/set-state-in-effect` error and is now a store write, confirmed by linting the pre-change file out of `git show HEAD:` rather than inferring it from the total. Bundle `index-DC_xt93-.js` confirmed served by caddy. | Yes — one revert. Frontend-only (`frontend/src/`); `npm run build` is the deploy, no container rebuild. |
| **D79** | **U18 (operator 2026-07-27, "session ranges is not showing information for closed sessions"): `computeSessionRanges`'s CLOSED-session coverage guard is REMOVED, not re-tuned. A row now reports the extremes of whatever tape falls in its window.** | 🔑 **The blank session is SYDNEY, and it is blank because SYDNEY opens into the CME daily maintenance halt.** The guard showed a CLOSED session's extremes only if the buffer's earliest bar was at or before the session start. SYDNEY starts 21:00 UTC = the first minute of the CME/COMEX break (17:00–18:00 ET) — the repo's own `killzones/scheduler.py:138` says the break "falls inside the NY→SYDNEY handoff" — so SYDNEY's own tape can never contain a 21:00 bar, and the guard could only ever be satisfied by the PREVIOUS day's tail still sitting in the buffer. 📏 **Measured on the live DB before anything was written** (8 days of `public.minute_bars`, GCQ6): SYDNEY **62–67 % covered every single day**, the missing ~60 minutes always its first hour; ASIA/LONDON/NEW_YORK **99–100 %**. 180 − 60 = 120 minutes and GC records 111–120 bars — **the hour is not missing data, it is the halt.** 🔎 **Why it read as intermittent:** the buffer's retention is 48 h from the newest bar, so after a weekend or holiday the previous day's NEW_YORK tail (…20:59) is gone and the earliest surviving bar is the new day's first at 22:01 — **the module went blank every Monday**, on the one session whose absent hour was never traded. Whether a 21:00 boundary-minute bar happened to exist (07-20/21/22 yes, 07-19/23/26 no) made it a coin flip on top of that. ⚠ **Re-tuning was considered and rejected.** Any predicate anchored on "a bar at or before the session start" fails for SYDNEY by construction, and a coverage-ratio threshold would have to be ~90 % (SYDNEY always partial) or ~60 % (a genuinely half-dark session slips through) — an invented number either way. What the guard protected against survives in practice: the left edge sits ~48 h back while the rendered day starts at most 24 h back, so it can only land inside a rendered session after a ≥1-day closure — exactly the case where the head of the day is untraded. A window with no bars at all still renders "—" (the `hi === -Infinity` branch, untouched). ✅ Reproduction written FIRST from the measured shape and confirmed failing (`expected null to be 110`) before the guard came out; 1049/1049 suite, tsc clean, lint 16 unchanged, bundle `index-DILuk1yB.js` served by caddy. | Yes — one revert. Frontend-only; `npm run build` is the deploy, no container rebuild. |
| **D80** | **Backlog-line audit (operator 2026-07-27, "check what else was carried as a backlog line and not a build item — seems like there may be some oversights"). Four oversights found, and the drawing-tools case was the least serious of them.** | 🔑 **The audit found the inventory wrong in BOTH directions, which is why a status-only review would have missed most of it.** Everything below is verified against source, not against the documents that were being audited. **(1) B12 — key-level DIST — was tracked nowhere at all.** It is a `CONFIRMED` register bug with a clean constant-offset proof (11 s-old levels exact, 10 m-old off by exactly −11 ticks, 3 h-old reading `0`) and it appears in **zero** lines of `work-inventory.md` — not even in the Phase 7 list that carries its four siblings. Still live: `keyLevels.ts:106` takes the server's stored `distance_ticks` verbatim. It is also worse than "a wrong number", because `distTicks` is the table's **sort field** and feeds the NEAREST LVL chip, so the ordering is wrong too. **(2) Two of the four items Phase 7 listed as open are already FIXED** — B13's prescribed fix ("hydrate the buffer from history on mount and on reconnect") is verbatim what `useStructureLive.ts:299` now does via `onEachConnect`, and B09's root cause ("defaults to LIVE, does not hydrate history on load") is contradicted by `TapePage.tsx:106`, which runs the history pager with the enable flag hard-true and merges it into the LIVE body. Both were closed as a side-effect of U-numbered work that never traced back to the B-number. **(3) The Session Ranges item read `not-started` when part 1 of its 4 parts had shipped.** **(4) Drawing tools + the backend "signal-quality sprint" seed are the same defect class** — a comma-separated line standing in for 1 and 4 build items respectively. ⚠ **The mechanism, and it will recur:** the U-sprint (`work-inventory-ui-2026-07-26.md`) drove all recent frontend work and contains **zero** references to B09/B10/B11/B12/B13 — two documents describing the same surface with no shared key, so work landing under a U-number could neither close a B-number nor be blocked by one. 📏 **Post-audit Phase 7 is B10/B11 · B12 · Session Ranges parts 2–4 · drawing tools (spec first)** — a different list from the one it carried, in both membership and size. Drawing tools is reclassified `blocked on a spec, not on effort`: five things are undecided (hit-testing/selection, drag handles, price-time vs pixel anchoring across zoom and TF change, persistence scope, and how an interactive layer lives inside the D22 single-pass seam). | n/a — documentation + reclassification; no code. |
| **D81** | **B12 (found by the D80 audit, tracked nowhere before it): the key-level DIST column is now DERIVED from the live price on every render — `round(\|price − lastPrice\| / tick)` — instead of rendering the wire's `distance_ticks`, which is frozen at the moment the level was emitted.** | 🔑 **The bug is not "a stale number in one column", it is a wrong ORDERING — `distTicks` is the table's default sort field and also feeds the strip's NEAREST LVL chip.** 📏 **Re-measured on the live GC book at 2026-07-27 08:15Z, market open, before committing:** against a live 4093.3, every level emitted 5 minutes earlier was off by **exactly ±8 ticks** (all frozen at 4092.5 — the same constant-offset signature the register caught at −11), the 1-minute-old rows were frozen at 4093.1, and levels 22 min and 145 min old both read **`0`** while genuinely sitting **87** and **113** ticks away. Sorted by the wire value ascending those two zeros sort to the TOP, above the true nearest level at 7 ticks — so the operator's DIST-sorted table was listing the two furthest levels first. 🔎 **Three design points.** **(1) The convention had to be read off the wire, not assumed.** The wire's own values are unsigned ticks (at 4056.2 it shipped 18 for 4058.0 and 22 for 4054.0, both positive), so the derived value is `Math.abs(...)` — a signed distance would silently invert `sortKeyLevels(…, 'asc')` from "nearest first" to "furthest below first". **(2) The price is seeded from the newest `get_bars` close, not only from PRICE_TICK.** Without the seed, DIST would fall back to the frozen wire value until the first live tick — i.e. permanently while the market is shut, which is exactly when the frozen value is furthest from the truth. **(3) The price is carried on the mutable buffer and published by the existing 1s clock, not written to the store per tick** — a store write per PRICE_TICK would re-render the whole dashboard several times a second; the 1s cadence is the one that already re-renders the AGE column. The two writers are stamped so they can be ordered: a bar seed is stamped at the minute START, so `>` for the seed and `>=` for the tick keeps a live price from being walked backwards by a reconnect's `get_bars` re-issue. ✅ tsc clean, **1058/1058** (+9), lint unchanged at 16, bundle `index-Cr-O00OE.js` confirmed served by caddy. The unit fixture IS the register's measured 4056.2 frame, and the ordering test is differential — same function called with and without a price — so it cannot pass vacuously. | Yes — one revert. Frontend-only (`frontend/src/features/structure/`); `npm run build` is the deploy, no container rebuild. |
| **D82** | **B10/B11 (a bare Phase 7 token until the D80 audit): the EVENTS tape filters — type chips, SIDE, MIN SIZE — now live in a persisted, versioned `store/eventFilters.ts` slice keyed PER PRODUCT (`bs.eventFilters.v1`), and ride the server `ui.v1` blob like every other setting.** | 🔑 **`kinds` persists as an ARRAY and the `Set` is rebuilt at the edge (`toTapeFilter`) — this is the whole reason the slice exists rather than persisting `TapeFilter` directly.** `TapeFilter.kinds` is a `Set`, and `JSON.stringify(new Set(['SWEEP']))` is `{}`; persisting the model as-is would rehydrate an **empty** selection, which matches no events — so the failure mode is a **blank tape that reads as a broken page**, strictly worse than the lost-setting bug being fixed. A test asserts the round-trip in both shapes so the trap cannot be reintroduced silently. 🔎 **Per-product, not global** — MIN SIZE 250 is a different statement on GC than on NQ, so a shared value would be wrong the moment the operator switched products; this also matches how `chartSettings` and `overlaySettings` are already keyed. 🔎 **Everything is re-coerced on the way in** (`withEventFilterDefaults`, applied by both the persist `migrate` and `applyBlob`): kinds allowlisted against `TAPE_KINDS` (junk dropped, duplicates collapsed, order stabilised), junk `side`/`minSize` reset. ⚠ **An EMPTY `kinds` array is deliberately PRESERVED** — it is a choice the operator can make with the chips, and "repairing" it to all-on would silently re-widen the tape, which is the very bug B10/B11 is about; only a **non-array** falls back to defaults. ⚠ **The store being global broke 10 TapePage tests** and the failure was diagnostic, not incidental: the chip-toggle test now leaves ABSORB switched off for every test after it. Fixed with a per-file `beforeEach` reset — matching the existing convention for persisted stores (`OverlayPopover.test.tsx:6`, `settingsSync.test.ts:49`) rather than U17's view-cache registry, which exists because caches self-register and stores do not. `resetStores()` in `settingsSync.test.ts` gained the slice too. ⚠ `defaultTapeFilter()` is now app-unused but still the canonical default for `tapeFilter.test.ts`; left in place, flagged not deleted. ✅ tsc clean, **1070/1070** (+12), lint unchanged at 16, bundle `index-CV5caulK.js` confirmed served by caddy. | Yes — one revert. Frontend-only; `npm run build` is the deploy, no container rebuild. A stale `bs.eventFilters.v1` in localStorage is inert once the reader is gone. |
| **D83** | **Session Ranges parts 2 + 4 shipped; part 3 (session delta) STOPPED before building, because the word "delta" decides a 20-line change or a several-hundred-line one and the codebase's own vocabulary contradicts the obvious reading.** | 🔑 **Part 2 (relocate).** The card became a plain `SessionRangesTable` — `ModuleCard`s cannot nest — rendered in the profile card's lower region; STRUCT is now a two-slot grid. ⚠ **The knock-on was the part worth catching:** the summary strip's RANGE chip scrolled to `goto="m-ranges"`, and deleting the card deletes that anchor, so the chip would have become a dead click. Repointed to `m-profile`. The `{product}.structure.ranges` collapse key is orphaned but inert — the table collapses with its host, and a stale key in the persisted map does nothing. 🔑 **Part 4 (range in points) was already numerically satisfied and the fix is a legibility one.** `range` renders `hi − lo`, which for GC/ES/NQ *is* points — but it sat as a bare `20.0` in a row of price-formatted columns (`4093.3`, `4085.3`) and reads as a fourth price. It now renders `20.0 pts`. ⚠ If the operator meant **ticks** (the unit key-level DIST speaks), it is a one-line change — `facts.tick_size` is already on the page. Flagged rather than assumed. ⚠ **Part 3 — NOT built, and deliberately.** Every use of "delta" in this system is buy-vs-sell VOLUME delta: the mockup's `CUMULATIVE DELTA` and `SESSION CVD` cards, the HVN `delta` rendered through `fmtDeltaFull`, the `gc.flow.delta` collapse key, the backend's per-session delta-CVD reset. None is a price change. Under that reading part 3 is not a column: it needs a `TRADE` subscription (verified — the live event carries `volume` + `side`), per-minute bid/ask accumulation, and a `trade_id` dedup ring, because the `get_bars` seed ASSIGNS a completed minute's `bidVolume`/`askVolume` while live trades ADD, and the WS replay ring re-delivers trades on reconnect — the two compose into a double-count without dedup. Under the alternative reading (session close − open) it is ~20 lines off the existing bar seed. **A wrong guess here ships a plausible number on a trading terminal, which is the B12 failure mode; the ruling is cheap and the rebuild is not.** ✅ Shipped half: tsc clean, **1072/1072** (+2), lint unchanged at 16, bundle `index-wFJz0jlf.js` confirmed served by caddy. | Yes — one revert. Frontend-only; `npm run build` is the deploy, no container rebuild. |
| **D84** | **Session Ranges part 3 shipped after the operator ruled "delta" = VOLUME delta / CVD (D83's open question). The DELTA column is a signed buy−sell volume figure per session, sourced from a new `TRADE` subscription reconciled against the `get_bars` seed by a gap-fill-only rule.** | 🔑 **The whole design is one asymmetry: hi/lo and delta CANNOT be merged the same way.** Extremes merge by widening (min/max) — order-free, idempotent, so the reconnect re-issue of `get_bars` is free. A delta is a SUM, and a bar's delta is a *complete* minute's total, so adding it to a minute the TRADE stream already summed double-counts that minute outright. Ruled: **the seed fills GAPS only** (`liveDelta === false`), which is exactly the case it exists for — the minutes an outage or a cold start left us blind to. A minute we were live for keeps its own sum. **Bound stated rather than left implicit: the worst case is under-counting the sub-minute slice of a reconnect; it can never invent volume.** 🔎 **Three further design points.** **(1) Dedup is mandatory, not defensive.** The WS replay ring re-delivers its buffered TRADEs on every reconnect; undeduped, one socket bounce inflates the session by a whole replay window. A 4096-entry `trade_id` ring (mirroring ChartController's) sits *before* the accumulate, and a test emits the same id twice and asserts 500, not 1000. **(2) A PRICE_TICK-only minute keeps `delta: null`, and "no bars" vs "no volume" stay different absences.** A tick carries no size, so a tick-only minute has a known price and unknown volume — rendering that as a flat 0 publishes "balanced" for a session nobody measured. `computeSessionRanges` tracks `sawVolume` separately from the extremes, so a partially-known session reports the delta of what it *does* know and a wholly volume-less one reports "—". **(3) A trade for an unseen minute seeds hi/lo from its own price** — `-Infinity`/`Infinity` would poison the extremes, and the tick path widens from there. 📏 **Verified the seed's inputs are real before trusting them**: on the live DB, `minute_bars.bid_volume`/`ask_volume` are **100 % populated** over 48 h across ESU6/GCQ6/NQU6 (666/664/666 rows, **0** nulls, **0** rows with volume but a zero split), so the seeded deltas are measured, not a `normalizeBarRow` fallback. ✅ tsc `-b` clean (the solution-file trap: plain `--noEmit` typechecks NOTHING here), **1082/1082** (+10 — 5 pure-logic, 4 buffer, 1 render), lint unchanged at 16 pre-existing errors in untouched files, bundle `index-kGp8ASSN.js` confirmed served by caddy. The gap-fill test is differential (350, not 1200 overwritten or 1250 added), so it cannot pass vacuously. | Yes — one revert. Frontend-only (`frontend/src/features/structure/`); `npm run build` is the deploy, no container rebuild. |
| **D85** | **PRIOR SESSION CVD rebuilt as a READ of persisted `session_cvd` history, replacing the client-side rollover capture. The Zustand `store/flow.ts` slice that held it is deleted.** | 🔑 **The stat could not work, and it was mislabelled even when it did.** Operator reported it blank (2026-07-27). The old design captured `full_session_cvd` into a store at the moment a `KILLZONE_UPDATE` changed name, so it required the Flow page to be MOUNTED across a killzone rollover, in ONE unbroken app session, with no `persist` middleware behind it — a reload, a navigate-away, or simply opening the page mid-session left it "—" forever. And `full_session_cvd` is the running **TRADING-DAY** total (`core/types.py:312`, reset once daily at SYDNEY open, `main.py:5054`), not the session's, so at 3 of the 4 boundaries the captured number was the day-so-far, not the session that just closed. 🔎 **There is no wire field for the quantity** — `full_session_cvd` is the day, `killzone_cvd` is the session *in progress* — but it is **persisted**: `session_cvd.window_cvd` (renamed in migration 0016) IS the killzone-window CVD the backend resets at each boundary, and `get_history` already exposes it as a domain (`history_api.py:775`). So the fix is a read, not a new event: **the newest row STRICTLY BEFORE the current session's start is that session's closing value**, and it lands on mount instead of waiting for a rollover to happen while someone is watching. 📏 **`before` is set to the exact boundary second, and the direction was measured, not assumed.** Live DB across today's 07:00 LONDON open: `06:59:50 | −525`, `07:00:00.06 | −518`, `07:00:01 | 0`, `07:00:02 | 5` — the per-killzone reset lands ~1 s AFTER the boundary. Strictly-before therefore can never catch a post-reset row (which would render the NEW session's opening 0 as the prior session's close); the entire cost is at most the final sub-second of tape. Re-verified on the running stack today, not recalled. 🧩 **`sessionWindow` extracted to `products/tradingDay.ts` as `sessionWindowEpoch` rather than copied.** Two real consumers now do the same boundary arithmetic (STRUCT's session-range table, FLOW's prior-CVD lookup) and it must not drift between them, because the backend derives its own buckets from ONE hardcoded table (`killzones/scheduler.py:144`) that HELLO's `SESSIONS` mirrors exactly. The SYDNEY case is the one that proves the wrap: its start IS the trading-day boundary, so its lookup reads back into the *previous* day for NEW_YORK's close — pinned in a test. ⚙️ **`sessions` is an optional third param, not a `useProductFacts` call inside the hook.** Calling the context hook there would throw in the three existing `useFlowLive` tests, which wrap only `DataSourceContext`; the detail pages that render no prior-session stat pass nothing and get `null`, which is the honest answer rather than a value nothing displays. Same `NO_SESSIONS` stable-ref convention as `StructurePage.tsx:31`. ✅ tsc `-b --force` exit 0, **1085/1085** (+7 new, −4 from the deleted store test), lint unchanged at the 16 pre-existing errors in 4 untouched files, bundle `index-Dz65OY5_.js` confirmed served by caddy. ⚠️ **Not visually confirmed by me** — the terminal is behind a passphrase gate and entering credentials is out of bounds; the data layer is verified live and the client logic under test, but the rendered "PRIOR SESSION" figure is the operator's to eyeball. | Yes — one revert. Frontend-only; `npm run build` is the deploy, no container rebuild. |
| **D13** | **S05 root-caused but NOT fixed tonight.** | `upsert_news_item` has zero production callers — the shared news store was built, tested, and never wired. Fixing it means choosing who fetches and who reads (the insert-wins return value exists precisely to arbitrate that), which is a design ruling, not a patch. Bolting a write call into one path in isolation would lock in the wrong topology. Same reasoning as D7: do not write blind. | Yes — nothing changed. |
| **D94** | **Phase 2 RUN 2026-07-27 on the live open market. Three of its five items were already closed; of the two that were live, BOTH stated root causes were wrong.** | Every conclusion below came from a command against the running stack — the phase's own header is "verify, do not assume", and the two refutations are exactly what assuming would have cost. **Item 6 (B05/B19/S01) — CLOSED, no work.** The 07-26 interaction sweep had already re-verified B05/B19 in a browser; I confirmed the mechanism independently: all 21 WS history domains were served by the GC container in 24 h, including the three `symbol-agnostic` lacked — `signal_attempts` 226, `regime_transitions` 127, `mech_directives` 27. S01 was already in "Closed — verified complete". **Item 7 (`daily_bars`/S31) — CLOSED, working as designed.** `public.daily_bars` holds **0 rows and always will**: Rithmic's quarterly-history ceiling means the daily replay returns nothing, and `history_api.py:1084` synthesizes dailies from the minute tape instead. Live proof: `history.daily_bars_aggregated_from_minutes rows=6` → `ws.get_history domain=daily_bars limit=6 rows=6` — full pages, 366 calls in 24 h. 🔑 **The 07-24 sweep's "still 0 rows" was reading the wrong artefact** — the empty table is the *precondition* for the fix, not evidence against it. **Item 8 (`error_message`) — SETTLED, and the answer is NO: veto was not the culprit.** M0b works (both post-deploy `PIPELINE_ERROR`s carry a message; only 2 of 7,018 rows total, because messages exist only for errors after the deploy). The two messages name the real causes: `RuntimeError` = the whole 8-leg chain exhausted, `Last error: RuntimeError('deepseek API request failed (402): Insufficient Balance')` — **5 of the 8 legs are DeepSeek and DeepSeek is out of credit**, confirming the earlier live finding with a persisted artefact; and `SlotBudgetExhausted` = GC abandoned after 6/8 attempts with 15.0 s left against a 15 s floor, which is S09's bound behaving correctly, not a defect. Separately `NO_CURRENT_SPECIALIST_BIAS` × 23 is M1/#68's starvation signature and carries no message by design (the class name is the diagnosis). **Direct input to M1: fix the provider chain, not the veto.** | n/a — verification. |
| **D95** | **B02 REFUTED — "Market Closed while the market is open" was the UI telling the truth. The register's root cause (missing ES/NQ killzone YAML) is wrong twice over.** | 🔑 **First refutation: GC's template omits the killzone stanza too** (`gc-default.yaml:5` — "Killzones (OD-1) and buysell (§5.1) sections were dropped"), yet GC renders `KZ NEW_YORK / LIVE`. A stanza absent from the working product cannot explain the broken one. **Second: the resolver takes no config at all.** `KillzoneScheduler.get_current_session()` is a pure UTC-clock function over four fixed bands; it is structurally incapable of returning a session for GC and nothing for ES/NQ. 🧩 **The actual cause is that ES/NQ were genuinely closed at the sweep instant.** The only gate on the 30 s `KILLZONE_UPDATE` publish is `market_data_allowed()` → `get_active_product().market_hours.is_open()`, and the ES/NQ `MarketHoursSpec` carries `extra_breaks=((16:15, 16:30) ET)` — the CME equity-index maintenance break — while GC's is `extra_breaks=()`. **The sweep ran at 16:27 ET.** Evaluated inside the live containers at that exact instant: GC `is_open=True`, ES `False`, NQ `False`; at 16:10 and 16:35 all three are `True`. That reproduces every reported symptom (watermark on `es/flow`+`nq/flow` only, `KZ —`, `BOOK —`, GC fine at the same moment) with no defect anywhere. ⚠️ **Residual worth keeping:** the banner will reappear for 15 minutes every weekday and will keep being re-reported as a bug. Whether a 15-minute scheduled break should read "market closed" or something narrower is a **UX ruling, not a defect** — filed as #112. | n/a — refuted. |
| **D96** | **S03 re-rooted: the `— —` ES/NQ tiles are NOT "downstream of B02". Two real causes, one already fixed, one an availability gap — and the frontend was never at fault.** | The register filed S03 as downstream of B02; with B02 refuted that inheritance is void, so I traced it. `ProductTile` renders `— —` only when the live tick is absent **and** `SessionCloses` is empty, and `SessionCloses` is built from a **`daily_bars` reply** (`tradingDay.ts:213`, `NO_CLOSES` = "a product whose `daily_bars` seed has not landed"). So at the 07-24 sweep both legs were down at once: ES/NQ were inside the 16:15–16:30 break (no tick) **and** the deployed backend still lacked the minute-bar aggregation (S31's deployment gap), so the closes fallback returned nothing. **S31 is now fixed, which removes the second leg permanently** — the tiles can now denominate a Δ% from closes even with the market shut. 🔑 **A separate, live availability defect surfaced on the way and is the more important find:** caddy logged 14 × **502** on `/ws/es` and `/ws/nq` in a 2-minute window (11:29–11:31 UTC today) — `dial tcp: lookup booksmart-es: i/o timeout`, then `connect: connection refused` — and the ES/NQ containers show **zero** `WebSocket client connected` in 24 h against GC's 217. The ES/NQ containers were **recreated at 15:50 UTC** (`restarts=0` with a fresh `StartedAt`, and their pre-15:50 logs are gone), so they were absent for roughly **4.4 hours of a live session** while GC ran throughout. Filed as #111. 🧩 **Two hypotheses I formed and killed by measurement rather than shipping:** (a) that `resolveWsUrl`'s product-blind `VITE_WS_URL`/DEV branches were collapsing all three products onto one endpoint — refuted by reading the built bundle, where Vite eliminated both branches and left `wss://${window.location.host}${e.wsPath}`; (b) that caddy lacked the ES/NQ routes — refuted by the Caddyfile (`/ws/es*` → `booksmart-es:8765`) and by `nc` from inside caddy showing all three upstreams **open right now**. ⚠️ **Stated plainly: the tiles are NOT confirmed rendering.** Nothing has dialled ES/NQ since 11:31 UTC, so the post-recreate state is untested, and confirming it needs a browser session behind the passphrase gate I must not enter. Preconditions are healthy; the render is unverified. | n/a — re-rooted. |
| **D92** | **#105 FLOW restructure SCOPED DOWN by operator ruling: build the live ANCHOR, DROP the historical percentile.** | The anchor earns its cost. The card today is a chronological list, so the trader has to reconstruct "which regime am I in, and is it fresh or established?" at glance-time — and fresh-vs-established is exactly what decides fade-or-follow. One line ("PRICE 30m: TREND UP, held 47m") removes the reconstruction. The build is small because `regime_transitions.py:250` sets `self._confirmed[key] = fresh` **above** the cooldown gate, so a parallel `_label_started` dict updated on that same line advances on cooldown-suppressed transitions for free — which is the whole requirement. 🔑 **The percentile was dropped because it is biased, not merely noisy.** The cooldown suppresses re-publication of short-lived flapping labels, so short holds are systematically absent from the published rows and any median computed from them is biased **long** — the surface would tell the trader the current regime is younger-relative-to-normal than it truly is, in a known direction, on the exact number the comparison exists to drive. A2 cannot repair this: it makes recorded holds correct but cannot create rows for labels that were never published. It only becomes honest if suppressed transitions are recorded too (a `published` flag or a second table) — its own item, and not worth doing for this. ⚠️ **Accepted visible cost:** existing rows cannot be backfilled (their true starts are unknowable), so history renders `—` for hold until new transitions accumulate. 🧩 **Consequence:** the still-unruled non-transition glyph question now applies only to the audit-trail list below the anchor, not to the anchor itself. | Yes — the percentile is additive if the censoring is ever fixed. |
| **D93** | **#105 anchor BUILT. Its label and its hold come from two different sources on purpose, and the hold is withheld rather than guessed whenever they disagree.** | 🔑 **The anchor deliberately restates no label the Regime Monitor already shows.** `RegimeModule` (#m-regime, span 5) sits directly above the ribbon and already answers "what regime am I in" off the live ladder. The thing missing from the page — and derivable nowhere else — is **how long**, so that is what the anchor adds. This narrowed the build considerably: no duplicate current-state panel, just the five monitored pairs with a hold beside each. 🧩 **Label from the live ladder, hold from history.** The ladder is the only authority on which label is in force, so the anchor never infers that from transitions. The hold has no live source at all — the detector's `_label_started` is in-memory and is emitted only for the label a transition *ends*, never for the current one — so it is measured as `now − newest_transition.created_at`, **gated on that row's `new_label` still matching the ladder**. When they disagree the label moved through a cooldown-suppressed transition, elapsed time from that row would span it, and the cell renders `—`. Mutation-verified: dropping the gate turns the guard test into `expected 200 to be null` and the component test into `expected 'held 1h' to be 'held —'`. ⚠️ **Accepted residual:** a fully-suppressed EVEN-length flap chain (A→B→A, both edges muted) returns the ladder to the same label, so the gate passes and the hold is overstated — it counts the flap as one continuous regime. This is exactly the chop case, where "established" is the more misleading direction, so it is not free. Fixing it properly means the live REGIME_UPDATE frame carrying the current label's start, which is a change to the live emission path and its own item — **filed as #109, not forgotten**. The label stays correct throughout. 🐛 **A live defect was found and fixed in passing:** `regimeTransition.ts:152` rendered `held {confirmedMinutes}m`, but `confirmed_minutes` is the detector's constant K — DB-verified, all 373 live rows carry `3` — so every hover on this ribbon has read "held 3m" since P14 shipped. The P14 test had set `confirmedMinutes: 3` and asserted `held 3m`, which is precisely why review never caught it; that test is now retargeted onto `heldMinutes` and a third asserts the two cannot be confused. ⚙️ **The clock ticks unconditionally (30s), including in RANGE mode where no hold renders.** Pausing it freezes it at the switch-away moment, and un-freezing needs a `Date.now()` either during render or synchronously in an effect — both correctly forbidden by the React purity/effect lint rules. One idle timer is the cheaper end of that trade. 📋 **Known gap, filed as #110:** under the MOCK data source the ladder and the transition series are independent generators, so they rarely agree and the anchor reads `held —` across the board. Harmless against the real backend (both come from one detector) but it makes the feature look dead during offline frontend work. ✅ tsc clean, eslint clean on all 7 touched files, **1187/1187** frontend tests (+14 new). | Yes — additive; the anchor is one component and one pure function. |
| **D91** | **Delta-tracker log-repeat filed as #107 rather than fixed inline.** | `tracker.py:254` tests `len(state_5m.buckets) == state_5m.window_seconds` on a **bounded deque**, so the "first fill" condition stays true forever and a one-shot log becomes permanent. Kept as its own item because it is unrelated to the poll-phase work in flight and the tree already carries two sessions' changes. ⚠️ **Two corrections to my own earlier note, both from measurement:** it is **GC**, not ES (ES/NQ read zero only because they had just rebooted and their window had not filled — the code is shared, so they will do it too), and the rate is **12.6/min** (13,242 lines over 1050.7 min), not the "dozens per minute" I had recorded. | n/a — filed. |
| **D90** | **S37 moved OFF "deliberately not scheduled" and filed as #108 — time-blocked, not shelved.** | Operator's point, and it holds: the writer is fine (30 rows with the newest at Friday's 21:00Z close is *correct* — Monday's close has not happened yet), but the item has a **live consumer that is silently degraded**. `naked_poc_lookback_sessions: 10` runs against **ES 4 / NQ 4** sessions of history. "Not scheduled" is the wrong shelf for something that accrues ~1 session per trading day with no work from us: it self-resolves around **2026-08-04**, which is a date to verify on, not a thing to forget. Split into two halves so the second does not wait on the first: verify on 08-04, and separately decide whether a lookback running below its configured N should say so — that half is a real defect today. | n/a — filed. |
| **D89** | **S33 CLOSED for 6 of its 7 tables; the 7th filed as a live regression (#106).** | Re-measured warm on 2026-07-27, which is the precise condition the original "re-check before calling it broken" ruling set and which had never been run. `absorption_events`, `large_trade_alerts`, `liquidity_regimes`, `svi_alerts`, `sweep_events` all wrote within the hour; `system_metrics` sits at 4,212,407 rows writing every ~30 s, which independently re-confirms the S23 fix. **`large_trade_followthroughs` did not** — last write 2026-07-24 17:06:10Z, **mid-session** on a Friday that ran to 20:59, after writing 3–5 rows every trading day 07-20→07-24. **106 large-trade alerts since, zero follow-throughs.** 🔑 **"No trade met the threshold" is ruled out by the row shape:** the last FT row is stamped **1.7 ms** after its alert, so `triggered_at` is written on the alert path and the row should exist regardless of whether follow-through later occurs. 🧩 **The meta-point, which is why this was worth the queries:** a shelved item whose shelving condition was never tested hid a three-day-old regression on a live surface. | n/a — 6 closed, 1 filed. |
| **D88** | **NQ's poll phase offset moved into `nq-draft.yaml` (`0771a0a`) — D87's fix had shipped INERT.** | 🔑 **The deploy succeeded and the fix did nothing, which is the worst shape a config change can have.** D87 put `fetch_phase_offset_min: 10` in `nq-**default**.yaml` on the stated belief that `-default` is what the runtime reads. It is the reverse: `main.py:1555` builds the live template from `profile.instance.template`, and `config/profiles/nq-draft.yaml` resolves that to **`config/templates/nq-draft.yaml`**; `-default.yaml` is a generated copy read only by `load_product_template` for prompt building. **Measured after the recreate: both ES and NQ logged `phase +0 min`** — the collision was still running. 🧪 **The test passed throughout, and that is the more important defect.** It asserted against the same `-default` file, so it could never have caught this. Retargeted to resolve **through the profile** — the same path the process takes — plus a second test pinning `-default`'s `options_engine` to `-draft`'s, because "keep in sync" was a comment with nothing enforcing it. The ES/NQ asymmetry in the first test (`is None` vs `== 10`) is what binds it to the right file. ⚙️ **No rebuild was needed: `./config:/app/config` is a bind mount**, so a restart sufficed — but **both** products still had to restart together, for D87's reason (the offset is measured from each process's own boot instant). Booted 251 ms apart against a 600 s offset. ✅ **Verified live: ES `phase +0 min`, NQ `phase +10 min`**, 37 tests green. 🧩 **Carry-forward:** GC's runtime template *is* `gc-default.yaml` while ES/NQ's are `-draft.yaml` — the naming does not encode which file is live, so read the profile, never the filename. | Yes — one key; `git revert 0771a0a` + restart the pair. |
| **D87** | **M1 second-order: the ES and NQ options polls are PHASE-LOCKED, not occasionally coincident. NQ's poll now sits half a cycle after ES's (`1d4a71c`, `options_engine.fetch_phase_offset_min: 10`); ES holds phase 0. ⚠️ COMMITTED, NOT DEPLOYED — see the deploy note below.** | 🔑 **The premise everyone would reach for — "sometimes they overlap" — is wrong, and the correction is what makes the fix a one-liner instead of a scheduler rewrite.** One `compose up` gives both containers one boot instant, and `IntervalTrigger`'s default `start_date` is `now + interval`, so the two jobs are born on the SAME phase: both logged `Added interval job options_fetch` at `11:31:05.297685Z` and both polled at :51:05, :11:05, :31:05. Equal intervals never drift apart, so this was permanent by construction — every fire, forever, not a coincidence to be lowered in probability. 📏 **Measured over D86's own post-deploy window, 11:31→13:37 UTC 2026-07-27.** Four NATS slow-consumer kicks, all `MaxPending`, all from `172.18.0.6` = `booksmart-booksmart-es-1` (IP resolved via `docker network inspect booksmart_default`; NQ at `.7` has never been kicked). Their timing is the finding: **12:14:19** with ES computing alone, then **13:32:13 / 13:34:06 / 13:36:10** — all three inside the four minutes NQ's first compute overlapped ES's. NQ's RTH gate had kept it idle until 13:30, so 13:31 was the first tick on which both products computed, and it took three kicks in four minutes. Three ES SVI tracker resets followed at 12:14:40, 13:32:49, 13:34:44, each 20–40 s behind a kick. Run lengths that have to fit in a 20-min cycle: ES 314.4 / 387.6 / 406.0 / 355.0 / 417.9 s, NQ 264.7 s. 🔎 **Four design points.** **(1) A fixed phase offset, not jitter.** Because the intervals are equal, a constant offset separates them permanently; jitter would only lower the collision *probability* and would make the cadence unpredictable on a surface where run timing feeds data freshness. **(2) Configured per template, not derived from `_calendar_slot`.** The calendar stagger's gap is set by an external rate limit and is uniform per product; this gap must exceed the OTHER product's measured run time, which is product-specific and measured — so it belongs in config, and it is logged at boot ("phase +N min") so a third product's phase is visible rather than inferred. **(3) `start_date = now + interval + offset`,** reproducing `IntervalTrigger`'s own default and adding to it — `now + offset` would pull the first run *forward* into boot, when everything else is still warming up. ES with offset 0 passes no `start_date` at all, so its trigger is built byte-identically to today. **(4) An offset at a whole multiple of the interval is no shift at all,** so it collapses to zero and WARNS rather than looking like it did something — the live templates pin `fetch_interval_min: 10` while production runs 20 via `OPTIONS_FETCH_INTERVAL_MIN`, so that trap is one env change away. ⚠️ **What this does NOT fix, stated because the measurement says so:** the 12:14 kick happened with ES computing alone. `asyncio.to_thread` (D86) frees the event loop but not the GIL, and `_run_pipeline_blocking` is pure Python — so a single poll pipeline can starve the NATS read path by itself. This lowers peak load; the durable fix is a separate process or a cheaper compute, and it is not this commit. ⚠️ **Two reporting errors of mine, corrected:** I first put the post-fix kick rate at ≈0.74/h (it is ≈1.9/h over the window, and the average hides the structure entirely — 1 kick in two hours alone against 3 in four minutes together), and described the run durations as "creeping +29 %" when the series has real variance rather than a clean trend. ⛔ **RETRACTED 2026-07-27 — this next claim is INVERTED, and believing it is what shipped the fix inert. See D88.** ~~Template tests read `-draft.yaml` while the runtime reads `-default.yaml` (`load_product_template`), so the existing `test_nq_template_key_values` covers a file nothing loads; the new assertion is written against the `-default` pair deliberately. Pre-existing divergence, flagged not fixed.~~ The truth is the other way round: `main.py:1555` builds the live template from `profile.instance.template`, which for ES/NQ resolves to **`-draft.yaml`** — so `test_nq_template_key_values` was correct all along, and it was the NEW assertion, written against `-default`, that covered a file the runtime never loads. ⚠️ **DEPLOY: deferred, then REVERSED on fresh measurement, then BLOCKED — and the reversal is the part worth keeping.** The first call was to wait for the post-20:00 window because a rebuild restarts ES and NQ and wipes SVI warmup, which is the damage this exists to prevent. Re-measuring 20 minutes later killed that reasoning: **ES has no warmup left to protect.** By 14:00 the kick count had gone 4 → 10 (13:38:50, then a second five-kick cascade at 13:51:58 / 13:54:01 / 13:55:50 / 13:57:08 / 13:58:42 on the 13:51 tick, when ES and NQ collided again) and ES logged **10 SVI resets, the last five roughly 90 seconds apart** (13:53:13, 13:55:09, 13:56:11, 13:58:02, 13:58:51). NQ still has **zero**. The collision also **doubles ES's compute**: `gex_ms` 372 550 against ~180 000 solo, for a 571.8 s run — 9.5 minutes inside a 20-minute cycle. Waiting to 20:00 costs ~18 further collisions; deploying costs one restart of a tracker already being destroyed every 90 s. 🧩 **Both containers must be recreated together, not NQ alone** — the offset is measured from each process's OWN boot instant, so restarting only NQ would set an arbitrary phase against ES's fixed :11:05 cadence (a 14:05 restart lands NQ 4 minutes behind ES, inside its 7.6-minute run); one `compose up` for the pair is what makes the configured 10 minutes mean 10 minutes. ⚠️ **Images built (`build booksmart-es booksmart-nq`, both `Built`) but the recreate was DENIED by the permission classifier, so the containers still run `:6fc42e9` and the collisions continue at :11:05 / :31:05 / :51:05 until an operator runs it.** ⚙️ **The compose invocation needed two things `deploy.ps1` supplies and a hand-rolled call does not:** `--env-file .env.prod -p booksmart`, and `CADDY_DOMAIN`, which is NOT in `.env.prod` and is not set by the script — it lives in the operator's shell, so the overlay's `${CADDY_DOMAIN:?…}` aborts any compose call made without it. Resolved here from the running caddy container without echoing the value. `--no-deps` added on top of the both-`-f`-files rule from D86. ✅ 845 passed / 1 skipped across the options + template + scheduler + product slice, ruff clean on all six files. | Yes — `git revert 1d4a71c`. Backend; needs an ES + NQ rebuild to take effect, and the same to undo. |
| **D86** | **M1 head-of-chain fixed: `OptionsEngine.run` now offloads to a worker thread (`6fc42e9`), deployed to ES + NQ only. The SVI-bucket preservation ruling is deliberately held until ES is observed.** | 🔑 **`run_stream` got the `asyncio.to_thread` offload after the 2026-06-09 stall incident; `run` never did — and `run` is the heavier of the two.** On the CBOE path `_calculate_from_chain` carries the full-chain greeks *and* `_compute_dealer_flow`'s profile grid, measured live at **2m25s–4m47s per run on ES** against a 20-min cadence. The chain, measured end to end: loop blocked → NATS cannot write 262 bytes inside its 30 s deadline → `Slow Consumer Detected` → server closes → reconnect → `reset_market_runtime_state` → `svi.reset_session()` → warmup needs 20 buckets but ES buckets take ~18 min and reset every ~19 → SVI degraded on 14/14 cycles → `fuse_flow_vote` hard-gates (`fusion.py:219`) and the flow vote is `WARMING`/0. 📏 **Pre-deploy baseline, 6 h window: 21 NATS slow-consumer kicks and 21 ES SVI resets — 1:1** — against **0 resets on NQ and 0 on GC**. GC never hit it (`_compute_dealer_flow` is CBOE-only and GC streams). **S48** (319 k dropped options messages on ES) is the same root cause, not a separate defect. 🧩 The compute body is unchanged — `run` calls the same `_run_pipeline_blocking` worker. Only two things moved: `_load_oi_shift` hoisted above the compute (the worker must not touch the async repository; it keys off `chain.spot_price` alone, set before either), and `snapshot_data` now built inside the worker, which hardcodes `spot_source="live"` — exact here because the guard above returns early on anything else. ✅ 464 `tests/options` pass (462 existing, which exercise `run` at ~20 sites, + 2 new pinning the offload itself; without the fix `_run_pipeline_blocking` is never reached from `run`, so they fail closed). ⚙️ **Deploy method: targeted `build`+`up` for `booksmart-es`/`booksmart-nq` instead of `scripts\deploy.ps1`** — the script rebuilds the SPA, runs migrations and recreates GC + caddy, none of which this commit touches, and its `$Services` health gate doesn't watch es/nq anyway. Rollback tags snapshotted by hand first (`booksmart-booksmart-{es,nq}:rollback`), build pinned as `:6fc42e9`. ⚠️ **That targeted `up` cost an unplanned infra restart and it was my error.** I dropped `-f deploy/docker-compose.caddy.yml` from the command; that overlay carries `ports: !reset []` for `nats` and `timescaledb`, so without it compose saw changed config and **recreated both**. Fallout: TimescaleDB did clean crash recovery (healthy, no corruption), **419 rows dropped before commit** with `data_coverage` force-closed to a backfillable gap, and **43,720 ticks dropped at the bridge's NATS publisher queue**. All 8 containers are up with `RestartCount=0`. The rule: **any compose call against this stack must pass BOTH `-f` files**, exactly as `deploy.ps1` does — a subset of the file set is a config change, not a narrower scope. 🧪 Falsifiable prediction **pre-empted by the deploy**: NQ's RTH-gated CBOE poll starts at 13:30 UTC and should have begun the same resets. Post-deploy the mechanism now predicts it will *not*. | Yes — `docker tag booksmart-booksmart-es:rollback …:latest` + recreate; code is one commit. |

> **⚠ Repo layout, 2026-07-25.** The `D:\booksmart-terminal-frontend` worktree is **deleted** — the
> frontend lives in `C:\...\booksmart-terminal\frontend`. Any guidance assuming a separate D: checkout
> is stale. `D:/booksmart-data` (pgdata) is a *separate* directory and is untouched. The full stack was
> rebuilt and deployed from C: on `main`.
>
> **Uncommitted in the working tree:** `docker-compose.yml` carries the interim GC roll override
> (`RITHMIC_CONTRACT_OVERRIDE=GCQ6:COMEX`). A stray `git checkout`/`stash` would silently un-pin GC.
>
> **Deploy command** (the bare form omits caddy, which lives in an overlay; `CADDY_DOMAIN` is *not* in
> `.env.prod`):
> `CADDY_DOMAIN=localhost docker compose --env-file .env.prod -f docker-compose.yml -f deploy/docker-compose.caddy.yml -p booksmart up -d --build`

**Status legend:** `not-started` · `in-progress` · `deferred` (intentionally postponed) · `blocked`
(waiting on a prerequisite) · `DONE` (verified — retained for the record)
**Evidence marker:** ✅ = verified against live code/DB/containers, evidence inline.

---

## Provenance — and why consolidation was necessary

Two documents independently tracked the same six data-integrity items and **re-audited them separately
on 2026-07-24, reaching contradictory conclusions.** Merging them forced those contradictions into the
open; each is resolved below with the winning evidence. Keeping two lists was actively producing
conflicting instructions to the backend session.

Audit history folded in:
- **2026-07-23** — original inventory compiled.
- **2026-07-24 (pass 1)** — inventory re-audited by three parallel agents: closed 9 items as already
  DONE, corrected 5 descriptions, re-pointed 2 backend→frontend, surfaced 1 setting live in production
  while documented as deferred.
- **2026-07-24 (pass 2)** — work order re-audited: 14 raw findings → 11 verified, 3 refuted, 2 open
  questions. **Framing fact: only 3 commits exist since 2026-07-21 and all are frontend** — zero files
  under `src/booksmart/`, `alembic/`, `config/`, `deploy/`. So nothing was overtaken by events; where a
  document was wrong, it was wrong when written.

### Contradictions resolved during consolidation

| Item | Inventory said | Work-order audit said | Resolution |
|---|---|---|---|
| **GC volume profile** | ✅ `DONE` — "ES and NQ now produce snapshots too" | ❌ ES/NQ snapshots are **truncated** (37.6% / 46.6% of the true session range) | **Not done.** The inventory checked snapshot *existence*; correctness was never tested. Real defect is broader — see Backend §4 |
| **`daily_bars` fallback** | "`history_api.py:658-665` reads the table with **no fallback**" | Fallback exists at `history_api.py:1083-1216` | **Both were right about different branches.** The fallback (`168265c`) was on `main` but **not** on `symbol-agnostic`, which is what was deployed. The 07-25 merge shipped it |
| **GCV6 contamination scale** | ~**1.56 M** rows incl. `bbo_quotes` **1,555,082** | ~4,239 rows across 6 tables | **Inventory wins decisively.** The work-order audit swept only the 8 tables it was pointed at and **missed `bbo_quotes` entirely** — a 99.7% undercount. Use the inventory's figures |

---

## Gate 0 — operator decisions (RULED 2026-07-24)

- ✅ **`AI_SPECIALIST_HISTORY_ENABLED=true` — RULED: accept as live.** The A/B precondition is
  **waived**. Context: it is live for GC/ES/NQ (`.env.prod:204`, wired `main.py:2457-2459,2512`) while
  documented as `deferred`; **there is no shadow mode in the code** — `ai/specialists/history.py` splices
  `<historical_context>` straight into the live prompt, a plain on/off switch, and
  `scripts/eval_specialists.py` has zero hits for shadow or this flag. **Rationale for waiving:** M2 may
  delete the specialist LLM leg entirely, so building an A/B harness for it would likely be wasted work.
  **Revisit only if specialists survive M2.** `closed — accepted as live`
- ✅ **`options.db` — RULED: archive, then delete.** Operator: *"I don't think anything uses it."*
  ⚠ **Still verify no reader exists before deleting** (grep for `options.db` / the sqlite path in `src/`,
  `scripts/`, and the bridge) — the operator's read is almost certainly right, but this is a delete.
  Then: set a real `BACKUP_DIR`, zip `D:\booksmart-data\options.db` (93,323,264 bytes, mtime Jul 2) with
  its `-wal`/`-shm`/`.corrupt-bak` siblings, and remove the file plus its **three duplicate copies**
  (`booksmart-data-dev`, `booksmart-data-staging`, `Mix of stuff`) — ~370 MB total. `not-started`
  > 🐛 **Separate defect, do not lose when this item closes:** `alembic_version=0022` and the AG-2/3/4/9
  > legacy tables are already dropped, meaning **migration 0017 applied even though
  > `deploy.ps1:439-451` gates it on the archive existing**. A deploy gate that does not gate is a defect
  > independent of what happens to the file. `not-started`
- ✅ **Level Reactions vs Session Ranges — RULED: remove the Level Reactions *card*; invest in Session
  Ranges, with an expanded spec.** See Frontend → Build items for the full spec. In short: drop the
  Level-Reactions card, and **relocate the Session Ranges card into the empty lower region of the Volume
  Profile card**, adding **session delta** and **range in points** to it.
  > ⚠ **The card only** (operator, 2026-07-25). `level_reactions` data stays: it feeds the chart and the
  > events feed, and the backend writer is NOT retired. The STRUCT hook's history seed also stays — Key
  > Levels depends on it. Full scope + the trap in Frontend → Build items.
- ✅ **Full mechanical switch — M3 (the prose question) — RULED 2026-07-25: option A**, template-render
  from the mech directive (`rules_fired`, `digest_text`). Rejected: B (drop prose, structured fields only)
  and C (fields in UI, prose in Telegram only). **Operator rationale: "I still want the briefs readable in
  the UI."** Prose stays in BOTH surfaces; no LLM writes it. M4 is unblocked.
  > ⚠ **SCOPE CORRECTION — `digest_text` is a HYBRID, not a template.** Measured 2026-07-25 over all 349
  > `staging_mech_directives` rows (100% populated, 432–1832 chars, avg 1168):
  > | Section | Source | Under full mech |
  > |---|---|---|
  > | `## PRIMARY HYPOTHESIS` | template — six fixed sentences, `_PRIMARY_SENTENCE[regime]` | ✅ survives |
  > | `## ALTERNATIVE HYPOTHESES` | template (`mech_directive.py:854`) | ✅ survives |
  > | `## KEY EVIDENCE` — `[CONFLICT Rn]` lines | template (`:869`) | ✅ survives |
  > | `## KEY EVIDENCE` — the 5 dimension one-liners | **LLM** — `findings[key].one_line` spliced at `:866` | ❌ **needs templating** |
  > | `## KEY LEVELS & TRIGGERS`, `## ACTION WINDOW` | template | ✅ survives |
  >
  > The docstring at `mech_directive.py:846` claims *"No prose beyond these constants"* — **it is wrong**;
  > line 866 splices specialist LLM text into the digest. Treat the docstring as a known lie.
  >
  > **The real M3 work is therefore: template the five KEY EVIDENCE one-liners.** Each is single-dimension
  > (verified against live samples — no line reaches across dimensions or back in time), so ≈5 dimensions ×
  > ~5 states ≈ 25 fixed sentences. A mechanical seam already exists: `specialists/runtime.py:138` writes
  > `one_line="insufficient evidence (<failure_class>)"` on failure.
  >
  > ❌ **DO NOT add new rules to "compensate for lost synthesis"** (operator asked; ruled 2026-07-25).
  > Cross-dimension synthesis is **already mechanical** — `ai/specialists/fusion.py` is the
  > *"Deterministic fusion — the single CODE-OWNED votable ledger"* and emits the `[CONFLICT Rn]` lines.
  > The specialist one-liners only prose-ify a single dimension's own metric. Adding rules would build a
  > capability to replace one that does not exist. What is lost is **fluency, not information** — and
  > fluent prose over thin evidence manufactures false confidence on a live trading system.
  > **Revisit trigger:** after ~1 month of mech-only briefs, if a specific decision would have gone
  > differently with the prose, add rules *then*, calibrated against that real case.

---

## ▶ EXECUTION ORDER (set 2026-07-25 — start here)

Covers **both** this inventory and `bug-register-2026-07-24.md`. Gate 0 is fully ruled; nothing below
waits on an operator decision.

> 🔄 **PROGRESS as of 2026-07-26 (commit `0439b34`).**
> **Phase 0 ✅ COMPLETE** (all three). **Phase 1 ✅ CLOSED** — M0b shipped; M0 was **folded into M4** by
> operator ruling rather than built, because the veto raise happens *before* the mechanical decision
> exists and the decision consumes LLM-derived inputs, so there was nothing to "degrade to".
> **Phase 4** — S22/S23/S24/S27 ✅ done; **BOTH remaining items are now BLOCKED (2026-07-26), neither on design**: **S05 Phase 2** is planned and ready but gated on the held deploy (`news_items` is 0 rows because the deployed build still carries the pre-S41 US-only filter — D49), and **S25/S17** is gated on an external answer from Rithmic on the concurrent HISTORY_PLANT session budget (D50). Phase 4 cannot advance without an operator action. **Update 2026-07-26 EOD: the held deploy EXECUTED** — S05 Phase 2's deploy gate is cleared (S41 filter live; watch `news_items` fill from the Sunday reopen); S25/S17 still waits on Rithmic (D50), which is external — the “operator action” clause above is retired. **Phase 6** — the GCV6 purge
> is ✅ **done**, so Phase 6 is now the S12 NOT NULL follow-up, VP restart-safety and `first_seen_at`,
> and it **no longer contains a council-gated item**.
> **Phase 2, 3, 5, 7, 8 unchanged and untouched.** Phase 3 (**M1**) is still the highest-value item.
>
> ⚠ **Two items sit OUTSIDE this map** because they were found after it was drawn: **S43** fixes 2+3
> (task #75) and the **S42 band ruling** (task #81). B22 (Phase 3) additionally **awaits your ruling**.
>
> ⚠ **Nothing since `344afd5` is deployed.** Re-measured 2026-07-26 against the running image (built
> 2026-07-25 07:57:09Z): **0 commits queued — the full set DEPLOYED 2026-07-26** (`3a40eda`..`b34d79a` pushed and live via `deploy.ps1 -Force`, `CADDY_DOMAIN=localhost`, `:sha-dirty` image carrying the intentional GC contract pin). The queued set had been 13 (`3a40eda`..`ea28080`) — 9 runtime, 2 test-only, 2 docs —
> differing in **13 source files**. "Done" below means committed; several are unobservable until the
> rebuild. Method: md5 every `.py` in `/app/src` against the working tree (`/app/src` is *not* a bind
> mount, so this compares the image, not the host). The command lives in **`docs/deploy-notes.md`**,
> which `scripts/deploy.ps1` now prints automatically at every deploy.
>
> ✅ **M0b is NOT queued — it is already live** (`signals/attempts.py` is byte-identical image-vs-HEAD).
> All 1,038 `PIPELINE_ERROR` rows still read `error_message IS NULL` because the last attempt of any
> kind was 2026-07-24 20:52 UTC, eleven hours *before* that image was built. They predate the fix. M0b
> has never been exercised, and the next session is its first real test — not a redeploy.

> ⚠ **FRAMING CORRECTION — "M0 restores signals" is optimistic.** Measured over the last 4 days:
> `PIPELINE_ERROR`/RuntimeError **683**, `NO_SIGNAL` (gates fired) **~630**, `EMITTED` **5** (last
> 2026-07-22 04:02). Cycles that did *not* error were **already** returning `NO_SIGNAL`. M0 converts 683
> aborts into 683 real decisions — but with M1's stuck verdict (`dimensions_aligned: 0`, ~95%
> stand-aside) most become `NO_SIGNAL` anyway.
> **M0 restores the PIPELINE. M1 restores the SIGNAL. Do not declare victory after M0.**

### Phase 0 — before Sunday's open · cheap, unblocks judgement
| # | Item | Why now | Effort |
|---|---|---|---|
| 1 | ✅ **DONE 2026-07-25 — all three providers probed live.** | **Alibaba/Qwen is FUNDED AND ALIVE** (`qwen3.7-plus` → HTTP 200, replied "pong"), so micro is not dead and Phase 1 does not grow a third item. **OpenRouter alive** (free nemotron → HTTP 200). **DeepSeek is CONFIRMED DEAD — HTTP 402 "Insufficient Balance."** Since `deepseek` is the *primary* provider for **specialists, micro AND veto**, every primary call is currently failing and the whole stack is running on fallbacks. Probed from inside `booksmart-booksmart-1` using the app's own env, so no key ever left the container. ⚠ **Follow-up queued (see D10):** micro's fallback is currently free-nemotron-only; qwen is funded and higher quality, and micro *creates the signal text* — restore qwen as micro's FIRST fallback with nemotron behind it. | XS |
| 2 | **S28 — JWT in cleartext in Caddy access logs** | Suppress the `Sec-Websocket-Protocol` header from error logging. *Honest severity: localhost / single-user / self-signed, so cheap-and-correct, not an emergency.* | XS |
| 3 | **S23 — `system_metrics` numeric overflow** | Every insert has failed every ~30 s, unaffected by restart; root cause of S14. | S |

### Phase 1 — THIS WEEKEND, market closed · the emission path
🕐 Last attempt 2026-07-24 20:52 UTC; futures reopen **Sunday 18:00 ET**. The only window where a mistake
on the live path is free. It does not recur until next weekend.

| # | Item | Note | Gate |
|---|---|---|---|
| 4 | **M0b — persist the exception message** | **BEFORE M0.** Migration 0023 + **two** write sites. Makes the next failure diagnosable instead of archaeology. Lower risk than M0 — the right warm-up. | `xhigh` + `opus-phase-reviewer` |
| 5 | **M0 — make the veto call total** | Confirm `None` is valid downstream through `veto_downgrade_reason` before wrapping. | `xhigh` + `opus-phase-reviewer` |

Both require a container rebuild + deploy **from C: with `.env.prod`** (see header banner).

### ✅ Phase 2 — RUN 2026-07-27 on the live open market (D94/D95/D96)
**Outcome: no code shipped, and that is the result — 3 items were already closed, and both live items'
stated root causes were REFUTED by measurement.** One new live defect (#111) and one UX ruling (#112)
came out of it. Details in D94–D96.

| # | Item | Verdict |
|---|---|---|
| 6 | Verify **B05, B19, S01** | ✅ **CLOSED.** Already re-verified in a browser by the 07-26 sweep; mechanism re-confirmed independently — all 21 WS history domains served in 24 h, incl. the three `symbol-agnostic` lacked (`signal_attempts` 226, `regime_transitions` 127, `mech_directives` 27). S01 was already closed-verified. |
| 7 | Verify **`daily_bars` / S31** | ✅ **CLOSED — works as designed.** The table is empty **by design** (Rithmic quarterly ceiling); `history_api.py:1084` aggregates from `minute_bars`. Live: `daily_bars_aggregated_from_minutes rows=6` → `limit=6 rows=6`, 366 calls/24 h. The 07-24 "still 0 rows" read the precondition, not the fix. |
| 8 | Read the persisted `error_message` | ✅ **SETTLED — veto was NOT the culprit.** Real causes: `RuntimeError` = 8-leg chain exhausted, last error **DeepSeek HTTP 402 "Insufficient Balance"** (5 of 8 legs are DeepSeek); `SlotBudgetExhausted` = S09's bound working. `NO_CURRENT_SPECIALIST_BIAS` ×23 = M1's starvation. → **M1 must fix the provider chain, not the veto.** |
| 9 | **B15 — UOA fully dark** | ✅ **CLOSED (already).** UI half fixed `3a40eda` — confirmed live, the `uoa` history domain served 30× in 24 h; Telegram half is **WONTFIX** per the register header. Data was never dark: `uoa_alerts` ES 6,731 / GC 2,170 / NQ 1,828, newest **today 16:30**. |
| 10 | **B02/S03 — ES/NQ "market closed"** | ❌ **B02 REFUTED (D95)** — not killzones; ES/NQ carry `extra_breaks=((16:15,16:30) ET)` and the sweep ran at **16:27 ET**, so they were genuinely closed. GC has no such break. ❌ **S03 re-rooted (D96)** — not downstream of B02; it was S31's gap + ES/NQ availability. → **#111** (ES/NQ 4.4 h outage, 502s) and **#112** (UX ruling on the break banner). |

### Phase 3 — the actual blocker (alone, deliberately)
| # | Item | Why it stands alone |
|---|---|---|
| 11 | **M1 — starved mechanical verdict** | Macro reports `dimensions_aligned: 0` where micro finds 2 on the same record. Simultaneously why briefs are useless, why signals will not emit after M0, and a hard blocker for M4. **Highest-value work on this list.** ✅ **B22 folded in here 2026-07-26 (D53)** — it is not a separate item and not a `fusion.py` defect; every downstream fix for it has now been measured to be either a no-op or a much larger change that disarms the `runtime.py` ↔ `fusion.py` warmup invariant. M1 is the only route. |

### Phase 4 — stop flying blind
**S22** (watchdog permanently latched — the outage alarm is useless *and* spams every 10 min) · **S24**
(options queue dropping 2000 snapshots) · **S27 + S05** (calendar 429, `news_items` empty — the whole
news surface is dead) · **S25 / S17** (history-plant contention).

### Phase 5 — finish the mech switch
**M2** (largely done — the measured config table is in M2 now) → ~~**M3 build**~~ ✅ **DONE 2026-07-26**
(26 templated KEY EVIDENCE sentences; see the Backend M3 entry for the four implementation notes) →
**M4** (flip + remove legs, ⚠ **specialists LAST** — M3 was the gate on that, and it is now clear) →
**M6** (labels) → **M5** (baseline error rate; needs M0b's data).

### Phase 6 — irreversible data ops
~~**GCV6 purge (~1.56 M rows)** — the one item on this list that earns the **two-model council gate**~~ ✅ **DONE 2026-07-25, council-gated, re-verified 0 rows 2026-07-26 (see Backend §3)** ·
staging `instrument` column (S12) · VP restart-safety · `first_seen_at` on the key-level wire.

### Phase 7 — frontend
⚠ **This line was a bare backlog list and it was wrong in both directions — audited against source
2026-07-27 (D80), and the phase has never formally been entered.** Half of what it listed had already
shipped under a U-number; one confirmed bug it never listed at all. Corrected state:

| Was listed | Measured now |
|---|---|
| Session Ranges rebuild + relocate | ✅ **ALL 4 DONE** — part 1 history hydrate (`useStructureLive.ts:299`), parts 2 + 4 shipped 2026-07-27 (D83), part 3 session delta shipped 2026-07-27 (D84) once the operator ruled it means volume delta. |
| remove the Level Reactions **card** | ✅ **DONE** — no `LevelReactionsModule.tsx` exists; `StructurePage.tsx:5` records the 2026-07-26 removal. Data + writer retained as ruled. |
| **B13** session ranges wrong | ✅ **FIXED.** Its prescribed fix *is* `useStructureLive.ts:299`; U18 (`5535d9f`) removed the last blocker. |
| **B09** blank Events page | ✅ **FIXED.** `TapePage.tsx:106` runs the history pager unconditionally and merges it into the LIVE body. |
| **B10/B11** filters do not persist | ✅ **FIXED 2026-07-27 (D82)** — persisted per-product `store/eventFilters.ts` (`bs.eventFilters.v1`) + carried in the server `ui.v1` blob. |
| — *(never listed)* | ✅ **B12 stale key-level DIST — FIXED 2026-07-27 (D81)**, and it was tracked NOWHERE in this document before the audit. `buildKeyLevels` now derives DIST from the live price, correcting the sort and the NEAREST LVL chip with it. |
| chart drawing tools | ❌ **`not-started` and still un-specced** — see the build item. |

Remaining Phase 7 work is therefore: **drawing tools (spec first)** — and nothing else. Session Ranges
is **closed**, and **PRIOR SESSION CVD** (found 2026-07-27) is ✅ **FIXED the same day (D85)**.

### Phase 8 — deferred
GC roll durable fix · gateway failover · `RITHMIC_HISTORY_SINGLE_OWNER` · OIC removal · CBOE (GLD)
backup · **S34** order-book depth (blocks B01, but enabling it carries storage cost worth deciding
on its own).

### Phase 9 — maintenance · the test suite (added 2026-07-26, operator-placed at the bottom)
**Green the suite.** ✅ **DONE 2026-07-26 at `7efa4f3`: 4401 passed / 27 skipped / 0 failed / 0 errors
in 580s.** Started at 123 failed / 4124 passed / 27 skipped / 9 errors (`ea28080`), measured again at
125 failed / 4290 passed / 1 error (`dfcc04e`) once the collection errors stopped hiding tests. Five
commits: `dfcc04e` (B) → `4a05cf4` (A) → `3ed1c0e` (C) → `4a92513` + `7efa4f3` (residue); rulings
D55–D60. The commit gate no longer needs an 8.5-minute run plus a normalised node-ID diff against
`tasks/baseline-head-2026-07-26.txt` — **green is the detector**, and the run is now 9m40s because the
8 collection errors are gone.

**Provenance — this is an unfinished port, not rot.** `git log -- src/booksmart/briefs/repository.py`
returns three commits, the oldest being `a8bfc43 Initial commit`. The seeded `src/` **never** had
`killzone` in `save_brief`. The drift arrived with the 2026-07-10 seed: tests came from the old
`booksmart` repo, `src/` came from the newer symbol-agnostic tree where `killzone` had already collapsed
into `session`. Killzone is *narrowed, not deleted* — `KillzoneScheduler` is live
(`killzones/scheduler.py:123`), `session_abbrev(session)` lost its first parameter, `MarketBriefModel`
carries `session` not `killzone`, and `killzone_cvd` survives as a frontend-v2 wire field
(`core/types.py:322`). So most of these tests cover **real live behaviour** through a dead signature.

| Bucket | Scope | Action |
|---|---|---|
| **A — migrate** | ✅ **DONE 2026-07-26, commit `4a05cf4`** (see D56) | 42 failures across 7 modules cleared, 117 tests green. The killzone column is gone from **four** persisted surfaces (`market_briefs`, `signal_attempts`, `level_reactions`, `brief_failures`) and from both the `MARKET_BRIEF` wire frame and `MarketBriefEvent`. Retargeted where the behaviour moved (ON_DEMAND → content prefix, `normalize_brief_history` → `session`, the brief-failure killzone filter → Council #8 instrument scoping); deleted where it did not (the `/signal_stats` killzone arg, `summarize(killzone=)`, `TestPreKillzoneBriefDuplicateGuard`). |
| **B — delete or rewrite** | ✅ **DONE 2026-07-26, commit `dfcc04e`** (see D55) | All 8 collection errors cleared. The bucket's own sizing was wrong: it said "2 collection errors to delete", but 5 of the 8 broken modules were **partial salvages** — deleting all 8 would have dropped **152 live-capable tests to remove 48 obsolete ones**. Final: 3 whole-file deletes (21 tests), 5 salvages keeping 128 and dropping 58, plus 4 new tests where deleting left real coverage holes. |
| **C — fixtures** | ✅ **DONE 2026-07-26, commit `3ed1c0e`** (see D57) | The fixture was not missing-and-needs-authoring: it exists in the **origin repo** (`Projects\booksmart\tests\fixtures\sample_session.jsonl`) and matches the assertions exactly (30 events = 15 trade / 8 bbo / 7 order_book, `GCM5:COMEX`). It is **untracked there too** — same blanket `*.jsonl` rule — which is why a git-based seed could never have carried it. Copied byte-identical + `!tests/fixtures/*.jsonl` negation; all 7 tests pass. |

| **R — the residue** | ✅ **DONE 2026-07-26, commits `4a92513` + `7efa4f3`** (see D59, D60) | The 25 failures A/B/C did not touch, in 9 modules. Two more removed features behind them: buy/sell **program detection** (`b660fc5` — module, table, migration 0019, client panel) and the **UOA/hedging killzone gates**. In both options cases the gate did not narrow, it moved: MEDIUM UOA is now bounded only by `market_data_allowed()` at delivery, and the hedging off-hours arm stopped rather than slowed. Neither successor had a test — both now do. The `⚠ do not bin whole files` warning below was load-bearing: `options/test_uoa_signals.py` needed 8 of 45 functions changed. |

| **D — dark branches** | 🔁 **STANDING, not a one-off.** Greening the suite (A/B/C) proves the tests *run*; it says nothing about whether they *observe* anything. `synthesize_directive` sat at 90% with **18 decision arms no test had ever entered**. Six spec-derived tests closed 12 of them (module 90% → 95%, `89d49aa`). Six remain, and five other functions score higher on complexity and have never been audited at all. | Two scripts landed 2026-07-26, both read-only, both survive a red suite: `scripts/analyze_complexity.py` ranks functions by **own** cyclomatic complexity (nested defs charged to themselves — this is what `radon` gets wrong, and it is why `main` reads 515 there but 130 here), then `scripts/report_dark_branches.py <module> <tests> --function <name>` prints the arms with no coverage, with source. Named next targets are in that script's docstring. |

⚠ **Do not bin whole files where failures are a minority.** `options/test_uoa_signals.py` has 45 test
functions and 8 failures — deleting it silently drops 37 passing tests. Same trap as #10 below.
✅ **Re-baselined.** Full run at `7efa4f3` is green, so the stale node-ID baseline file is retired as a
regression detector. Any future red is a real regression, not drift.
⚠ **Bucket D has one hard rule.** Assertions come from the build sheet, never from the implementation —
one of the six mech-directive tests failed on first run and the *sheet* said the test was wrong, not the
code. Then mutate the branch and confirm the test fails: one of the six passed its mutant and had to be
strengthened. A dark branch "covered" by a test that cannot fail is worse than one left dark, because it
reads as done. **Do not turn this into a CI gate on a global number.** The original objection has expired — the
suite IS green as of `7efa4f3`, so a threshold gate would no longer be bypassed on day one. The real
objection has not: a global coverage number rises fastest by testing the easiest code, and bucket D
exists precisely because 18 arms sat dark inside a module already scoring 90%. It is a work-queue
generator, run when touching a hot function.

### Phase 9b — maintenance · the lint gate (✅ DONE 2026-07-26, commit `8376102`)
**The rule set was decoration.** `line-length = 100` was declared and never enforced; `select` was absent, so the repo ran on ruff's default `E4/E7/E9/F` alone. 11 families now selected, 278 findings cleared, and **`ruff check .` passes repo-wide** — including `alembic/versions` and `signal_lab`, fixed rather than excluded so new migrations are held to the rule. Full ruling, the measured reason for every family left out, and the two real finds are in **D61**.

**Left as its own item, deliberately:** `UP` (1434, mechanical but too large to review honestly in a mixed commit) and `DTZ` (107 naive datetimes — genuinely matters in a trading system, but each fix is a ruling on which tz was meant). **#93** owns the `B905` `strict=` decision.

🔁 **The gate is now `ruff check .` + a green suite.** Neither existed a day ago. Two heads-up for whoever runs them: the suite takes ~12 minutes, and ruff respects `.gitignore`, which is why the 371 findings in the vendored `docs/RProtocolAPI…` samples never appear.

### Phase 9c — maintenance · dead-code removal (✅ Python/TS DONE 2026-07-26, commit `22b80ed`; C# BLOCKED)
**734 lines out, 7 in.** Every removal rests on a per-symbol reference check across `src/`, `tests/`, `frontend/` AND `docs/` — not on a bulk scan, because two false-positive classes make bulk scans lie here: the 18 `serialize_*` functions are reached only through the `@register(EventType)` decorator registry (`serializers.py:48`), and Python names mirrored in the TypeScript frontend look orphaned unless `frontend/` is in the roots (`SignalStatus` has 5 references, all there). Full ruling in **D62**.

🔑 **The cluster that looked deadest was not dead.** Seven orphaned Telegram formatters are the un-integrated remainder of a sprint — 33 of 40 `format_*` are wired, those 7 are not, and each has a call site inlining the same message today. Kept, and handed to **#94**.

**Still open on this item:** the C# pass cannot run — no .NET SDK is installed, and a textual scan scored 175 false out of 176. Operator call: install an SDK, or build in the Docker SDK image.

### Deliberately NOT scheduled yet
- **S33** — seven tables empty after restart. Event-driven; a quiet Friday evening legitimately yields
  zero. **Re-check warm before calling it broken.**
- **S37** — thin VP history (30 rows all-time). A consequence of once-per-session-close persistence, not
  a defect.

### The one thing that reorders this
If Phase 0 #1 comes back **dead**, micro is raising too, total-veto alone will not restore emission, and
Phase 1 grows a third item.

---

## CRITICAL PATH — Full mechanical pipeline switch
**Operator ruling 2026-07-24: DeepSeek will NOT be topped up.**

**Why this leads everything:** signal emission is **dead**. As the balance ran out,
`signal_attempts.PIPELINE_ERROR` climbed 23% (07-20) → 45% (07-22) → **76% (07-23)** → 67% (07-24)
while `EMITTED` went **4 → 1 → 0 → 0**. No signal has emitted since 2026-07-22.

**Key structural finding:** GC already runs `emission_decision: enforce` — the mechanical path
**already decides whether to emit**. Yet an LLM failure aborts a mechanically-decided signal.
**`AI_BRIEF_MODE=mech` alone is not sufficient**: `brief_mode` gates only
the brief/directive path (`orchestrator.py:2186/2466/2770`), while `micro` (signal text,
`orchestrator.py:1335`), `veto` (`orchestrator.py:3139`) and specialists (`specialists/runtime.py:205`)
are separate ungated LLM call sites.

> ⚠ **CORRECTION 2026-07-25 — "the LLM only writes prose" was WRONG.** An earlier revision of this
> paragraph said so; the code disagrees. `_decide_emission_safely` (`orchestrator.py:1437`) takes
> **`parsed_brief`** (`:1441`) and **`veto_reason=veto_downgrade_reason`** (`:1443`) as *inputs*. The
> mechanical decision **consumes LLM-derived values**. This is why M0 cannot be a simple "emit anyway on
> prose failure" — see M0 below. Do not restore the old wording.

- **~~M0~~ — ❌ DELETED 2026-07-25 by operator ruling: FOLDED INTO M4.** There is no separable "decouple
  prose from emission" item — the analysis below shows why. M4 now owns it. Kept in full because the
  refutation is the reason M4's scope grew, and a future session will otherwise re-derive it.

  🛑 **REFUTED TWICE (second time during implementation). READ BEFORE WRITING ANY CODE.**

  > **The veto is NOT the abort source — it is already total.** `_veto_signal`
  > (`orchestrator.py:3107`) ends in `except Exception: logger.warning("Signal veto pass failed —
  > allowing signal through"); return None`. It cannot raise. The "make the veto total" fix was
  > **already in the codebase**; implementing it would have been a no-op dressed as a fix.
  >
  > **The real unguarded call is MICRO at `orchestrator.py:1331`** — the only `_generate_text_with_fallback`
  > in `generate_signal` (starts `:1167`) not inside its own try. When its chain is exhausted,
  > `providers.py:814` raises `RuntimeError("All AI providers failed…")` straight into the blanket
  > `except` at `:1663` → `PIPELINE_ERROR`.
  >
  > **🛑 And micro CREATES the signal — it does not decorate it:**
  > ```
  > 1331  micro_result = await self._generate_text_with_fallback(...)   # unguarded
  > 1348  response_text = _strip_analysis_block(micro_result.content)
  > 1352  signal = self._parse_signal_response(response_text, ctx)      # ← the candidate
  > ```
  > The mechanical layer **gates a micro-produced candidate; it does not produce one.** So "emit anyway
  > when the LLM fails" is not implementable at any effort level — on micro failure there is no candidate
  > to emit and nothing for `_decide_emission_safely` to decide about. Wrapping micro in a try/except
  > would just move the abort, not remove it.
  >
  > **Consequence: removing the LLM from the emission path IS M4** (mech-sourced candidates), not a
  > try/except. M0 as a separable "do first" item does not exist. What genuinely mitigates the outage
  > now is (a) M0b, already shipped, and (b) micro's fallback chain repointed off dead DeepSeek/Alibaba
  > onto working free OpenRouter models — **done 2026-07-25**, unverified until the market reopens.
  >
  > ⚠ **Needs an operator decision on the new shape before any code is written.**

  Superseded first-reshape detail, kept because the call-order analysis is still correct: the
  `PIPELINE_ERROR` is raised BEFORE the mechanical decision, so the original wording ("degrade to
  signal-emitted / narrative-unavailable") was already unimplementable — at exception time there is no
  decision to degrade to.

  **Measured call order inside the single `try` that ends at `orchestrator.py:1663`:**
  | Line | What runs | Can raise? |
  |---|---|---|
  | `1377` | `await self._veto_signal(...)` — LLM | **yes** |
  | `1435` | `emission_decision = None` | — |
  | `1437` | `_decide_emission_safely(...)` — the mechanical decision | no (already TOTAL) |
  | `1663` | blanket `except Exception` → `PIPELINE_ERROR`, `return None` | — |

  A veto raise at `1377` means line `1437` **never runs**. The comment at `:1427` calls `1437` the
  *"CHOKE POINT — after NO_SIGNAL, before store"*. And it is not merely ordering: `1441`/`1443` feed
  `parsed_brief` and `veto_reason` INTO the decision, so a naive reorder is not available either.

  **New shape — establish the invariant, do not add fallbacks:**
  > **The mechanical decision must never depend on an LLM call succeeding.**

  Make the veto call **total**, exactly as `_decide_emission_safely` already is (hence its `_safely`
  suffix / TOTAL adapter / `None`-on-crash contract): on failure `veto_reason = None` and `1437` still
  runs. Confirm `None` is valid downstream through `veto_downgrade_reason` before wrapping.

  ❌ **REJECTED (operator, 2026-07-25): adding free-OpenRouter fallbacks to the veto leg.** It is
  scaffolding for a leg M4 deletes, it preserves the dependency that caused the outage (a longer fuse,
  not a fix), and it is speculative — the culprit is *unproven*, see M0b. **Test for anything proposed in
  this stretch: does it survive M4?** Free fallbacks on a doomed leg → no. The total-veto change → yes;
  it deletes cleanly with the leg.

  🕐 **Best window: a closed market.** Last attempt 2026-07-24 20:52 UTC; futures reopen Sunday 18:00 ET.
  **Routing: `xhigh` implement + `opus-phase-reviewer`** — live emission path, and it changes behaviour
  (a cycle that previously died now proceeds to a decision). No council: single-surface. `not-started`
- **M0b — Persist the `PIPELINE_ERROR` exception message** *(pairs with M0; survives M4)* —
  `orchestrator.py:1673` stores `error_class=type(exc).__name__` and **discards `str(exc)`**; the message
  goes only to `logger.exception`. Result: **683 `RuntimeError` rows over 4 days with no recoverable
  cause** — every one shows `error_class=RuntimeError`, blank `failed_gate`, NULL `decision_json`, NULL
  `macro_brief_failure_reason`. Diagnosis required source-diving because container logs rotate on restart
  (the 07-24 20:52 errors predate the 22:11 restart and are **gone**).
  - `signal_attempts` has **no** `error_message` column → **migration 0023**, nullable text. Do NOT reuse
    `macro_brief_failure_reason` (semantically the brief path).
  - **Two write sites**, not one: `orchestrator.py:1673` **and** `main.py:500`. Fixing one leaves the
    table half-observable.
  - **Not "just in case AI comes back":** `PIPELINE_ERROR` outlives the LLM. M5's undiagnosed 23%/13%
    baseline is mechanical and still there after M4 — this turns M5 from archaeology into a `select`.
  - Strongest current hypothesis for the 683 (**UNPROVEN — do not treat as fact**): the veto leg has **no
    fallback chain** (see M2 table), so a dead DeepSeek makes `providers.py:814`
    `RuntimeError("All AI providers failed…")` unavoidable. Micro is an equally live candidate if
    Alibaba is unfunded. M0b is what settles it.
  `not-started`
- **M1 — Fix the stuck mechanical brief verdict** — **ROOT-CAUSED 2026-07-25. The verdict is not STUCK,
  it is STARVED.** Hard blocker for M4. Bug register §B22.

  > ❌ **B22's framing is wrong — do not chase `dimensions_aligned`.** It is a *symptom*, not the defect:
  > `mech_directive.py:531` is `n = _dims_for_side(bias) if bias in {"LONG","SHORT"} else 0`, so `n=0` is
  > **correct by definition** whenever bias is NEUTRAL. The cascade is one-way:
  > `wait_class → regime=BALANCE → bias=NEUTRAL → n=0 → conviction=WAIT`.
  >
  > **Measured over all 349 `staging_mech_directives` rows:** 338 are `BALANCE/NEUTRAL/WAIT`;
  > `primary_p=0.30` on 336; `avg(dimensions_aligned)` is 0.00–0.09 *every day*.
  >
  > **149 rows fired NO rules at all** and still came out BALANCE — so conflict rules (R3/R6/R8) explain
  > only the other ~197. For those 149, evidence-line count vs outcome is decisive:
  > | evidence lines | rows | went directional |
  > |---|---|---|
  > | 0 | 30 | **0** |
  > | 2–3 | 54 | **0** |
  > | 4 | 33 | 1 |
  > | 5 | 32 | **7** |
  >
  > **A directional regime is effectively unreachable below 5 evidence lines**, and 30 cycles had *zero*
  > findings. 🔑 **5 is not arbitrary — it is a COMPLETE panel.** The 6 specialists fold to **5
  > dimensions** (the flow duo `svi`+`cumulative_delta` collapses to one vote in `fusion.py`; the other
  > four stand alone), and `mech_directive.py:867` caps evidence at 5. The frontend encodes the identical
  > fold (`specialistCycle.ts:22-39`: `FLOW_LEG_KEYS` + 4 `DIMENSION_CARDS`). So the real finding is:
  > **a directional call currently requires EVERY dimension to report — one degraded specialist forces
  > BALANCE.** That is why an 80%-degraded `svi` alone is near-fatal. `_build_digest` only emits a line `if f is not None and not f.degraded and f.one_line`
  > (`:865`), so digest length is a direct proxy for usable findings — BALANCE-no-rules averages 921
  > chars vs 1317–1752 for directional.
  >
  > **Specialist degradation is the real defect.** ⚠ **Roster first:** the live roster is the SIX keys in
  > `specialists/registry.py:29` — `svi, cumulative_delta, liquidity, volume_profile, large_trades,
  > options`. `staging_specialist_findings` ALSO holds `flow_analyst` (29 rows) and `buysell_program`
  > (94), **both RETIRED** — excluded from every figure below. Tell: all six live keys have exactly
  > **455** rows; the retired two have anomalous counts. (Also stale: `config.py:278`'s comment says
  > "the 8-key roster" — it is 6.)
  >
  > **Degradation, live six only:**
  > | specialist | degraded | dominant cause |
  > |---|---|---|
  > | `svi` | **80%** (364/455) | **`warmup` ×353** — near-total |
  > | `options` | 50% (228/455) | **`no_call` ×176** |
  > | `liquidity` | 40% (183/455) | **`no_call` ×106** |
  > | `volume_profile` | 11.6% (53/455) | error/timeout only |
  > | `large_trades` | 12.1% (55/455) | error/timeout only |
  > | `cumulative_delta` | 13.2% (60/455) | error/timeout only |
  >
  > ⚠ **Those blended figures hide the real targets.** `staging_specialist_findings` has **no instrument
  > column** (that is bug-register **S12**), so the table above silently averages all three products —
  > which is badly misleading when SVI usability ranges from 2.2% on ES to 57.9% on GC. **The scoping is
  > recoverable without waiting for S12**: join `panel_id` to `staging_mech_directives`, which *does*
  > carry `instrument`. (Caveat: only ~315 of 455 findings have a matching directive row, so this is a
  > representative sample, not the full set.)
  >
  > **Per-product degradation (recovered 2026-07-25):**
  > | specialist | ES | GC | NQ | dominant cause (ES/GC/NQ) |
  > |---|---|---|---|---|
  > | `svi` | **92.9%** | 67.4% | 84.2% | `warmup` 104 / 54 / 95 |
  > | `options` | 43.8% | 33.7% | **86.0%** | `no_call` 35 / 19 / **88** |
  > | `liquidity` | 37.5% | 39.3% | 43.9% | `no_call` 25 / 19 / 25 |
  > | `cumulative_delta` | 16.1% | 11.2% | 14.0% | error/timeout only |
  > | `large_trades` | 14.3% | 12.4% | 13.2% | error/timeout only |
  > | `volume_profile` | 14.3% | 11.2% | 12.3% | error/timeout only |
  >
  > 🔑 **This corroborates the data-availability diagnosis precisely.** NQ's `options` no_call (88, an
  > outlier at 86%) is the *same* product whose `hedging_pressure` was measured stalled; ES's `svi`
  > warmup (93%) is the *same* product with the worst tick-feed uptime. The two flat rows
  > (`cumulative_delta`/`large_trades`/`volume_profile`, uniform 11–16% with **zero** warmup/no_call)
  > are the genuine LLM-flakiness floor and are the same across all products. **Specialist degradation
  > tracks per-product data availability, not model behaviour** — which is why funding the LLM cannot
  > fix M1.
  >
  > **Failure classes (live six): `warmup` 353, `no_call` 282, `error` 194, `timeout` 89, `parse` 16,
  > `loop` 9.** These are not one defect but **three**:
  > 1. **`warmup` is exclusively `svi`** (353/353). SVI never accumulates enough history to produce a
  >    finding. Worst offender by far, and `fusion.py` additionally zeroes the flow vote on a warming SVI
  >    (`agreement=WARMING, vote=0`) — so it costs more than one dimension.
  > 2. **`no_call` is exclusively `options` + `liquidity`** (176 + 106 = 282). These two are simply never
  >    invoked on those cycles.
  > 3. **`error`/`timeout` (283)** spread across all six — the genuine LLM-flakiness baseline, and the
  >    *minority* of the problem.
  >
  > ⚠ **M1 is NOT fixed by funding the LLM.** `warmup`+`no_call` = 635 vs `error`+`timeout` = 283. It was
  > already broken before the balance died (07-20 shows 35/75 no-rule cycles — the same rate as 07-24).
  >
  > **Operator ruling 2026-07-25: fix `svi` warmup first.** Second target is the `options`/`liquidity`
  > `no_call` path. Explicitly NOT chosen: lowering the 5-evidence-line bar in the regime selector — that
  > lowers the standard rather than restoring signal.
  >
  > ---
  > ### `no_call` root cause (traced 2026-07-25) — ⏸ **fix BLOCKED until Sunday 18:00 ET**
  >
  > The gate is `adapters.py:809`, which defers whenever the specialist's OWN input slice is empty:
  > `_own_input_present(key, ctx)` → `_nonempty(ctx.get(OWN_INPUT[key]))`. For the two affected keys
  > `OWN_INPUT` is `liquidity → heatmap_key_levels` and `options → hedging_pressure`.
  >
  > ⚠ **Correction to the first-pass inference.** Those ctx slices do **not** come from the
  > `liquidity_dynamics` / `hedging_pressure` DB tables. `context_engine.py:96` reads
  > `liquidity_heatmap.get_heatmap_summary()` and `:153` reads `options_engine.get_latest_hedging_pressure()`
  > — both **in-memory engine state**. The tables are persistence *sinks* fed by the same engines. So DB
  > staleness and `no_call` are not cause-and-effect, they are **two symptoms of one cause**: the engine
  > holds no state. **The fix is therefore NOT in the DB write path and NOT in production cadence.**
  >
  > `get_latest_hedging_pressure()` is a bare `return self._latest_hedging_pressure` — **no staleness gate,
  > no DB fallback** — so it is `None` from process start until the first pipeline run lands. The heatmap's
  > `key_levels` derives from `self._frames` the same way. **Every restart therefore produces legitimate
  > `no_call` until the engine warms.** That is correct behaviour, not a defect — a specialist refusing to
  > spend an LLM call on absent input is the system working.
  >
  > **The real defect is the never-resumes case.** Measured against the 20:16 UTC restart (hourly counts):
  > GC+NQ `liquidity_dynamics` resumed but **ES did not**; GC+ES `hedging_pressure` resumed but **NQ did
  > not**. A *different product* fails each time ⇒ a race or an intermittently-failing per-subscription
  > init, **not** the ES-specific fault S32 originally claimed. (The 18:00–19:59 UTC hole in every series is
  > the `wsl --shutdown` recovery, not code.)
  >
  > 🔑 **Cadence is a dead end — do not pursue it.** `options/engine.py:41` sets
  > `PIPELINE_INTERVAL_SEC = 30*60`, so `hedging_pressure` at **2/hour is by design**. Its low row counts
  > were never starvation, and at that cadence a short window cannot separate "stalled" from "not due yet".
  >
  > ⏸ **Why no code was written.** Only ~45 min of market remained after the restart — too thin to declare a
  > 2/hour producer dead — and `staging_specialist_findings` has **zero rows** since tonight's restart
  > because the market is closed. The defect is non-deterministic, not currently reproducible, and not
  > verifiable until the **Sunday 18:00 ET reopen**. Writing an engine-resume fix now would be writing it
  > blind — the same failure mode that produced the retired-`flow_analyst` error (see Trap 6). **First
  > action Sunday: watch a real restart-resume, identify which pair fails, then fix.**
  >
  > ---
  > ### `svi` warmup root cause (measured 2026-07-25) — ⚠ **TWO defects, only ONE is SVI's**
  >
  > Gate is `runtime.py:487` → `_svi_warmup_incomplete(ctx)`, which degrades `svi` to `failure_class=warmup`
  > **without ever calling the LLM**. It trips when EITHER arm fails, per `context_engine.py:427-437`:
  > `warmup_complete = buckets_completed >= 20` **or** `clock_healthy = bucket_duration_seconds <= 600`.
  > Both values are persisted on `svi_metrics`, so this was measurable offline over 14 days:
  >
  > | | usable | fail: buckets<20 | fail: clock>600 | p50 dur | p75 | p90 | p95 | p99 |
  > |---|---|---|---|---|---|---|---|---|
  > | ESU6 | **2.2%** | 97.1% | 18.4% | 229s | 412s | 1033s | 1312s | 13029s |
  > | GCQ6 | **57.9%** | 15.5% | 34.5% | 440s | **722s** | 1107s | 1572s | 7603s |
  > | NQU6 | **19.2%** | 63.1% | 27.2% | 269s | 646s | 991s | 1206s | 5270s |
  >
  > **Arm 1 — `buckets_completed < 20`. NOT an SVI defect; do not "fix" it in SVI.** The decisive tell is a
  > contradiction: ES has the **fastest** buckets (p50 229s vs GC 440s) yet the **fewest** completed
  > (avg 4.9 vs GC 47.1). Buckets cannot be accruing too slowly — the in-memory counter is being **reset
  > repeatedly**, and it only resets on process restart. This is the known ES/NQ feed instability
  > (tick-feed up 68–74%, single-gateway-no-failover, 299 reconnects — see the soak memo), surfacing as an
  > SVI symptom. Fixing SVI would not move ES's 2.2%. **Route this to the ES/NQ feed-stability work**, and
  > note it shares a cause with the S32 never-resumes defect.
  >
  > **Arm 2 — `bucket_duration_seconds > 600`. This one IS a genuine SVI calibration defect.** The 600s
  > "healthy" ceiling sits **between GC's p50 (440s) and p75 (722s)**, so roughly a third of entirely
  > normal GC operation is classified `freshness=stale` and gated out. A slow bucket in a quiet overnight
  > session is not a stalled volume clock. The distribution shows a clean break: p95 is 1206–1572s, then
  > p99 jumps to 5270–13029s — the real stalls are the multi-thousand-second gaps.
  > **Recommended: raise the ceiling to 1800s**, which flags 1.5–3.6% (ES 15/414, GC 18/580, NQ 10/688)
  > instead of 18–34%, and still catches every genuine stall. A per-instrument multiple of the rolling
  > median would be better still, but 1800s is the minimal defensible change.
  >
  > ⚠ **Open nuance, raised 2026-07-25 while reading S17/S25 — flagged to the reviewer, not yet settled.**
  > A long bucket has **two possible meanings** and the threshold cannot tell them apart: (a) a genuinely
  > quiet market (legitimate — the metrics are fine), or (b) the tick feed was down, so no volume arrived
  > (the metrics ARE stale in substance, and letting them through is exactly what the gate exists to
  > prevent). The soak data says ES/NQ tick-feed uptime is only ~68-74% with multi-hour outages, which
  > makes (b) real for those products. **What keeps 1800s defensible:** GC's feed is the healthy one, and
  > GC's p50/p75 are 440s/722s — so long buckets demonstrably occur on a *healthy* feed, i.e. they are
  > normal quiet-market behaviour, not an outage signature. **If the reviewer disagrees**, the better fix
  > is not a different number but a different signal: gate on feed liveness directly rather than
  > inferring it from bucket duration. Note this also means arm 1 and arm 2 may share ONE root cause
  > (feed outages), which would make the ES/NQ feed-stability work higher-value than either.
  >
  > ⚠ **This is NOT the same as lowering the 5-evidence-line bar** (explicitly rejected above). That bar
  > governs *how much evidence a directional call requires*; this threshold governs *whether the data is
  > correctly labelled stale*. Fixing a misclassification restores signal; lowering the bar would discard
  > the standard. But it **does** change live emission behaviour (SVI usable more often ⇒ flow vote carries
  > ⇒ directional regimes more reachable), so it is **operator-ruling territory and xhigh-risk**, not a
  > drive-by edit. ~~**Awaiting ruling — no code written.**~~
  >
  > ✅ **CORRECTED 2026-07-26 — arm 2 IS WRITTEN AND COMMITTED. The line above was stale and I nearly
  > acted on it.** Verified in the code, not the notes: `ai/context_engine.py:25` sets
  > `_SVI_STALL_SECONDS = 1800`, and `:493-494` gates **both** arms against it
  > (`bucket_dur <= _SVI_STALL_SECONDS and (age_s is None or age_s <= _SVI_STALL_SECONDS)`) — which is
  > exactly what **D21** describes shipping, in commit **`b83a56b`** *"svi: add the update-age arm,
  > re-pin the golden gates, split the defer classes"*. The ruling was made, the companion age check the
  > council demanded was added, and the golden gates were re-pinned. **Do not re-implement this.**
  > ⚠ It is committed but **NOT deployed** (deploy on hold), so its effect is not yet live — verify at
  > the reopen. 🔑 Same failure as D47/D48: a section of this document asserted "no code written" about
  > code that was already in `main`. Prose in a long doc decays; `git log -S` does not.
  `arm-2 SHIPPED (b83a56b, undeployed) · arm-1 routed to ES/NQ feed-stability, NOT an SVI fix · no_call gated on the Sunday 18:00 ET reopen`
- **M2 — Inventory every LLM call site**, decide per site: mech equivalent, template-rendered text, or
  removal (micro, veto, specialists, brief prose, news).

  **Live prod config measured 2026-07-25** — read from all three running containers
  (`booksmart-booksmart-1` / `-es-1` / `-nq-1`; values identical across products):
  | Leg | Provider / model | Fallback chain | Status |
  |---|---|---|---|
  | **Specialists** | `deepseek` / `deepseek-v4-flash` | `nvidia/nemotron-3-super-120b-a12b:free@openrouter`, `deepseek/deepseek-v4-flash:free@openrouter` | ✅ **working — on FREE models** |
  | **Micro** (signal text) | `deepseek` / `deepseek-v4-pro` | `qwen3.7-plus@alibaba` | ❓ funding unknown |
  | **Veto** | `deepseek` / `deepseek-v4-pro` | **none** | ❌ raises once DeepSeek 402s |
  | Brief / News | `<unset>` → `config.py` defaults | `<unset>` | — |

  `AI_BRIEF_MODE=mech_shadow` on all three.

  🔑 **The briefs are readable today because of FREE OpenRouter models, not paid DeepSeek.** GC logs show
  the exact path: `402` → `Insufficient Balance` → `fallback` → `nemotron-3-super-120b-a12b:free`. So the
  specialist prose **costs nothing** — templating the one-liners (M3) is prudent (free tiers get
  rate-limited, deprecated, silently degraded) but is **not a spend problem and does not gate M4**.

  ⚠ **Note the asymmetry when sequencing M4:** the leg that still works is the one feeding the *readable*
  half of the brief; the legs that are dead are the ones in the *emission* path.

  **Deletion candidate ranking — veto is strongest.** `orchestrator.py:1429`: *"the veto still mutated
  confidence above and the signal still emits as today"* — it mutates confidence, it does **not** gate
  emission, and under `enforce` the tier is already code-owned. Confirm against
  `_decide_emission_safely` during M2 before deleting. `not-started`
- **M3 — ~~Decide~~ IMPLEMENT the prose question** — ✅ **DECIDED 2026-07-25: option A**, template-render
  from the mech directive; prose stays readable in **both** the UI and Telegram. Full ruling, the
  hybrid-`digest_text` breakdown, and the "no new rules for synthesis" call are in **Gate 0 item 4**.
  ✅ **BUILT 2026-07-26** — `mech_directive.py` gained `_EVIDENCE_SENTENCE`, **26** sentences keyed on
  `(specialist_key, STATE)`, plus `_evidence_sentence()`; the splice at the old `:866` now renders from
  the finding's typed fields instead of `f.one_line`. **M4's specialist-removal gate is now clear.**
  Four implementation notes worth keeping:
  1. **Keyed on the CONTRACT enum, not on production history.** 22 of the 26 states had ever fired
     (`staging_specialist_findings`, 2026-07-26); svi `TRENDING_LONG`/`TRENDING_SHORT`/`ABSORBING` and
     large_trades `CLIMAX` had not. A DB-derived table would have looked complete until the first one hit
     the enforce path. `tests/ai/test_mech_evidence.py` pins coverage against `STATE_ENUMS` in both
     directions (nothing missing, nothing orphaned).
  2. **`{bias}` and `{traj}` interpolate — STATE alone loses information.** Live rows show the same
     liquidity `BREAKOUT` reading bullish in one session and bearish in the next, and trajectory carries
     "weakened"/"strengthening"/"fading". Both are the dimension's *own* fields, so this stays
     single-dimension; no cross-dimension synthesis was added (still `fusion.py`'s job).
  3. **Emitted sentences are ASCII-only, and that is now a test.** `_PRIMARY_SENTENCE` was already pure
     ASCII (the module's 32 em-dashes are all in comments) while specialist prose is full of em-dashes and
     non-breaking hyphens — the typography that exposed the splice in the first place (trap #7). Keeping
     the constants ASCII makes any non-ASCII character in a digest positive evidence of an LLM leak.
  4. **The `options` sentences deliberately do NOT name a gamma sign.** That enum is the same
     CONTINUATION/REVERSAL/BALANCE triple volume_profile uses and does not carry it; live samples happen
     to line up, but asserting an unguaranteed mechanism is the false confidence the ruling warns about.
  The `:846` docstring ("No prose beyond these constants") was a **known lie** and is now true; it says so.
  `DONE (build complete, undeployed)`
- **M4 — Execute the switch** *(ABSORBED M0 on 2026-07-25 — now the ONLY route to LLM-free emission)* —
  flip `AI_BRIEF_MODE=mech`, disable/remove the specialist + veto LLM legs, strip DeepSeek fallback chains.
  > 🛑 **The scope M0 handed over: micro must stop being the source of the candidate signal.**
  > `orchestrator.py:1352` does `signal = self._parse_signal_response(response_text, ctx)` — the candidate
  > is *parsed out of micro's LLM text*. Until the mech directive produces the candidate instead, an LLM
  > failure necessarily kills the signal, and no try/except anywhere can change that. This is the single
  > largest piece of M4 and it was previously invisible because it hid behind M0's "just decouple prose"
  > framing. Interim mitigation already shipped: micro's fallback chain repointed off dead
  > DeepSeek/Alibaba onto working free OpenRouter models (2026-07-25).
  > ⚠ **Do not remove the specialist leg before M3's one-liner templates exist.** The specialists are the
  > only source of `## KEY EVIDENCE` content (M3 table). Deleting them first collapses every brief to
  > `insufficient evidence (…)` × 5 — structurally readable, informationally empty, which is the
  > *option B* outcome the operator explicitly rejected. **Order: M3 templates → then remove specialists.**
  `blocked` on M1 + M2 + M3-implementation (M3 is *decided*; its templating work is not done)
- **M5 — Fix the baseline `PIPELINE_ERROR` rate** — 07-20/07-21 show 23%/13% *before* the balance died: a
  relaunch-era defect independent of the LLM. **Do M0b first** — without the persisted exception message
  this is source-archaeology; with it, it is a `select`. `blocked` on M0b
- **M6 — Correct the "DeepSeek / AI model" labels in the UI** — signals carry `ai_model: deepseek-v4-pro`
  while the decision is mechanical. `blocked` on M4
- **⚠ Consequence to accept** — `mech_shadow` gates brain retirement on a ≥5-session mech-vs-brain diff
  checkpoint, which can never accumulate with the brain unfunded. Going to `mech` **consciously skips the
  designed gate**. Suggested substitute: a one-off comparison over the 07-20 → 07-22 overlap.
  `not-started`

---

## Backend

### Data-integrity defects (formerly the 2026-07-21 work order)

Of the six original items: **2 remain straightforwardly open**, **1 changed shape entirely**, **1 may
need nothing**, and **2 left the backend queue**.

**1. Staging tables lack an `instrument`/product column** — ✅ ~~STILL OPEN~~ **RESOLVED 2026-07-25**
across `8f2d5a4` (column + scope the readers), `e520390` (era backfill), `59db8f0` (the three staging
read paths) and `5bcf76e` (a 4th unscoped fusion-panel reader found afterwards). **Not deployed yet.**
⚠ Column is deliberately **NULLABLE with a partial 66–71% backfill** (D26) — the remainder have no
matching `staging_mech_directives` row and are unrecoverable, and a *wrong* product label is worse than
an absent one for the very analysis this column enables. A NOT NULL follow-up stays queued under Phase 6.
The diagnosis below is retained because it explains **why** the naive fix was wrong.
`core/booksmart_data_models.py:181-208` (`staging_specialist_findings`), `:211-230` (`staging_fusion_panels`),
`:233-249` (`staging_market_briefs`) have no product column, and no writer stamps one
(`signals/repository.py:455-513, 516-590, 772-807`). Live rows: 441 / 450 / 2,853, all interleaved. All
three history domains are `keying="none"` (`websocket/history_api.py:887-910`) → **no product filter is
ever applied**. Only `staging_mech_directives` has `instrument` (0 NULLs across 349 rows). **Blocks the
frontend SPECIALISTS tab.**
> ⚠ **The original prescription was WRONG — do NOT copy `signal_events`.** It is `keying="optional"`
> with `product_stamped` at its **default of `False`** (`history_api.py:771`); with no explicit
> instrument the query is **unfiltered** — itself a bleed surface. **Copy `mech_directives`**
> (`history_api.py:918-925`): `keying="optional", product_stamped=True`, which defaults the key to the
> process's own product root and never bleeds siblings.

Left: migration adding `instrument` to the 3 tables + writer stamping + `product_stamped=True` domains.
`not-started`

**2. `daily_bars` is empty (0 rows)** — ⚠ **May already be fixed; re-check before building anything.**
✅ Corrections: the table is **`public.daily_bars`**, not `booksmart_data.daily_bars` (the original SQL
would error). A writer **does** exist — `BackfillOrchestrator.maintain_daily_bars()`
(`backfill/orchestrator.py:264-313`, called `main.py:3253` once per process start) — so "nothing writes
rows" was false; its Rithmic daily replay returns nothing for quarterly futures (logged
`backfill.daily_bars_summary rows=0 status=empty`; limitation documented in-code at
`history_api.py:1062-1064`). Two aggravators remain: the call sits inside a blanket
`except Exception: logger.exception(...)`, and it was a **regression, not never-built** — `168265c`
live-verified "97 real dailies" once.
> ✅ **Root cause of the Δ% dash was a DEPLOYMENT GAP.** Commit `168265c` (the minute-bar daily fallback,
> `history_api.py:1083-1216`) is on `main` but **not an ancestor of `symbol-agnostic`** (verified via
> `git merge-base --is-ancestor`) — the deployed backend never had it. **Third instance of the same
> branch-divergence bug** (with B05/B19). Shipped by the 07-25 merge; verified present in the running
> container, and `public.minute_bars` holds 122–137 trading days per product (GCQ6 122, ESU6 137,
> NQU6 135, current to 07-24), so the aggregation has ample input.

Blocks the product-tile Δ% (`ProductProvider.tsx:94-95`) and the chart's 1D history pages
(`features/chart/aggregate.ts`). Left: **re-check the tiles on the redeployed stack first.** Only if Δ%
still dashes is backend work needed — and then it is "root-cause the empty replay", not "write a writer".
`not-started`

**3. GCV6 roll contamination — purge** — ✅ ~~STILL OPEN~~ **DONE 2026-07-25 — 1,561,209 rows purged,
operator-authorised (register S07). Re-verified 2026-07-26: `trades`, `minute_bars` and `bbo_quotes` all
return 0 GCV6 rows.** ⚠ **Phase 6 below still lists this as its council-gated item — that is stale; Phase 6
is now the S12 NOT NULL follow-up, VP restart-safety and `first_seen_at`.** `GCM6:COMEX` was deliberately
**NOT** purged alongside it (D2): GCM6's range (05-18→05-26) is when June genuinely *was* front-month, so
those rows are real history, whereas GCV6's (07-19→07-23) matches the premature-roll incident exactly.
The pre-purge counts and traps are retained below as the record of what was removed. Live GCV6 counts
**at the time of the sweep**: `bbo_quotes` **1,555,082**, `liquidity_key_levels` 2,167,
`trades` 1,860, `minute_bars` 1,556, `data_coverage` 291, `clusterer_checkpoints` 32,
`regime_transitions` 16, `svi_metrics` 5, `volume_profile_snapshots` 3, `ingest_loss_events` 3,
`absorption_events` 1. **No purge script or migration exists anywhere in the repo.**
> ⚠ Traps for whoever writes the purge:
> - **"The `trades` table is currently clean" (original work order) is FALSE** — 1,860 GCV6 rows.
> - **There is no table named `key_levels`.** The real name is `public.liquidity_key_levels`; a script
>   written against `key_levels` silently no-ops.
> - **GCM6 (June) contamination is also present** and was unmentioned: 451 rows in `signal_attempts`,
>   77 in `signals`. A GCV6-only purge leaves these behind.
> - Several tables are in `public`, not `booksmart_data` — see the schema trap at the foot of this doc.

✅ **The "guard" half is already satisfied**: every table's last GCV6 write is **2026-07-23**, and
`trades` stops at **12:45** — the moment the interim override was applied. Contamination is **historical
residue, not ongoing**. Durable guard = the roll fix below. `not-started`

**4. Volume profile — NOT restart-safe (supersedes "GC writer stale/malformed")** — ✅ **STILL OPEN, and
inverted from the original claim.** Measured VP range vs the true session range from `public.trades`:

| day | instrument | buckets | VP range | real range | **covered** |
|---|---|---|---|---|---|
| 07-23 | **GCQ6** | 41 | 93.10 | 93.10 | **100.0%** |
| 07-23 | ESU6 | 13 | 46.50 | 123.75 | **37.6%** |
| 07-23 | NQU6 | 24 | 349.50 | 750.75 | **46.6%** |
| 07-22 | ESU6 | 14 | 51.50 | 59.50 | 86.6% |
| 07-22 | NQU6 | 23 | 324.75 | 390.25 | 83.2% |

GC is **exact** (its extremes fell at 03:22 and 05:55, so this is not a late-day coincidence). ES/NQ are
**truncated**: their stored 07-23 highs/lows match the **15:00 UTC** trade window to the tick
(ES 7411.75/7458.25; NQ 28432.5/28782.0) — both began accumulating mid-session and lost the morning.
> **REAL ROOT CAUSE:** `price_buckets` and `_session_high/_session_low` are populated *only* by live
> `on_trade()` (`indicators/volume_profile/tracker.py:79-88`) and cleared by `reset_session()` (149-164).
> `seed_bar()` (90-133) — the only method that could rebuild from historical bars — has **zero call
> sites** in `src/booksmart` (tests only). So **any mid-session restart silently truncates that product's
> profile, and the snapshot carries no partial/complete marker**: a 30-minute profile is
> indistinguishable from a full session. This also explains the original 07-20 GC observation — GC had
> restarted. It is not GC-specific and it is not "the writer is broken".

Left: call `seed_bar()` on startup to rehydrate from `minute_bars`, **or** stamp coverage (first-trade
timestamp / bar count) on the snapshot so partial profiles are visibly partial. Note the snapshot date is
wall-clock at call time, not derived from trade data (`main.py:3592`, `main.py:1813-1814`).
`not-started`

**5. Session hi/lo/range** — ❌ **NOT A BACKEND ITEM.** Moved to Frontend → Build items. No table anywhere
stores per-session high/low/range; the only `session`-named table is `public.session_cvd` (520,833 rows:
`timestamp, instrument, window_cvd, session_buy_volume, session_sell_volume` — no high/low/range/name).
The 4-way STRUCT panel is **client-computed, LIVE-only**:
`frontend/src/features/structure/sessionRanges.ts:1-12` states it outright. That fully explains the
symptom (ASIA/SYDNEY blank, LONDON implausibly tight) — nothing is miscomputing. A backend fix would mean
building a **new** session-range history domain: a feature, an operator scoping call, not a bug fix.

**6. Level-reactions role** — ✅ **Backend is CORRECT; close unless it recurs.** Role is
`"resistance" if price > current_mid else "support"`, **re-derived at query time**
(`indicators/liquidity/clustering.py:473/537, 811/830-831, 873/880`; the code documents the re-derivation
at 881-883). Live data confirms correct orientation, and the table is clean of roll contamination (only
ESU6/GCQ6/NQU6). The residual is a **frontend display choice** — moved to Frontend → Build items.
> ❓ **Two open questions** (neither confirmed nor refuted — not findings):
> 1. **Role skew** — 4,122 `support` vs 445 `resistance` (90/10) across 4,567 rows. With role derived
>    from price position this should trend nearer parity. Unexplained.
> 2. **`signal_id` is NULL in 100% of 4,567 rows** — column exists, never populated. Matches bug-register
>    **S08**; uninvestigated.

**7. `first_seen_at` on the liquidity key-level wire** — ✅ **STILL OPEN — and it is NOT a "pre-existing
flag".** Zero hits in `src/booksmart` and **zero matches in the entire git history**. The key-level model
(`core/models.py:126-146`), history projection (`history_api.py:332-349`) and live serializer
(`websocket/serializers.py:272-278`) all lack it, so it is never emitted. Only near-match is the unrelated
news field `first_seen_by`. Frontend documents the gap and approximates client-side
(`frontend/src/features/chart/overlays/data.ts:109-113`). **This is an unimplemented feature, not a
dormant switch.**
⚠ **Second blocker:** `RECORDER_MBP_ENABLED=false` and `public.mbp_snapshots` holds only 2,045 rows from
a single 46-minute window on 2026-07-08 (GC-only, never any ES/NQ row) — so the **order-count data the
frontend's line thickness/brightness needs has no live source at all**. `first_seen_at` alone will not
unblock that surface. `not-started`

**8. Signal-quality backend sprint (queued seed)** — ⚠ **D80 audit: this is FOUR items compressed into
one line**, the same shape as the drawing-tools oversight, and it is the backend counterpart of it
(`bug-register-2026-07-24.md:901-902`). Enumerated so none can be silently dropped:
  1. **Exhaustion-at-session-extreme reversal signal** — new detector.
  2. **Generalize the July-8 early-flip** — currently a one-off; make it a rule.
  3. **WATCH/MUTE-conjunction + confirm-window review** — rule review, not a detector.
  4. **Latency instrumentation** — measurement, and the only one of the four that is not gated on
     signal semantics.

Unlike drawing tools this line does at least name its own preconditions, so it is a legitimate seed
rather than a hole: **spec at kickoff against clean data**, and it sits **behind the full-mech switch**,
which presumes a working emission path. Item 4 is separable and could be pulled forward if latency ever
becomes the question. `not-started`

### GC contract roll

- **Durable volume-crossover roll fix** — ✅ **0% implemented**: `alembic/versions/` tops out at
  `0022_runtime_persistence_schema.py` (no 0023); repo-wide grep for `active_contract` / `commit_roll` /
  `volume_crossover` = **zero hits**; no `core/contract_state.py` or `core/roll_gate.py`. Plan:
  `docs/gc-roll-volume-crossover-plan-2026-07-23.md` (5 phases, D1-D13). Left: Phases 1–4 (backend) +
  Ph5 (frontend). `deferred`
- **⚠ Remove interim `RITHMIC_CONTRACT_OVERRIDE=GCQ6:COMEX`** — ✅ still at `docker-compose.yml:11`,
  GC-service-only (ES/NQ would crash profile validation), read at `core/active_instrument.py:175`, and
  **correctly still needed** (GCQ6 remains volume-dominant). Uncommitted — see the banner.
  `blocked` on the item above

### Signal quality & regime

- **Stop sizing: stops are placed INSIDE the noise band** — opened 2026-07-27 from the operator's
  question "why are so many signals invalidated". **SHELVED by the operator the same day — resume
  from this entry; every number below is measured, so the investigation does not need repeating.**
  🔑 **The invalidation rate is not a defect in the status machinery — it is a stop-sizing problem.**
  Replaying `public.minute_bars` against every June GCQ6 signal carrying a numeric stop: **115 of 115
  INVALIDATED signals genuinely had price reach the stop**, at a **median of 12.7 minutes** after
  emission. 22 of the 24 ACTIVE ones correctly never reached it. The lifecycle code is behaving.
  - **The stop is smaller than one bar.** Average stop distance **4.29 pts**; over the same window GC's
    **median 5-minute range was 4.70 pts**. **58.0 %** of individual 5m bars, and **91.6 %** of 15m bars,
    had a range that on its own exceeded the entire stop distance. Signals were not failing on thesis —
    they were being taken out by ordinary oscillation before the thesis could resolve.
  - **The count is dominated by a four-day emission flood, not a standing rate.** 2026-06-18 **54**
    signals / 06-19 28 / 06-22 21 / 06-23 20 = **123 signals in four days, 73 % of GCQ6's lifetime
    output**, against a 1–7/day baseline either side. `killzone_signal_number` reached **15** inside a
    single killzone slot, so no effective per-slot cap was applied.
  - ⚠ **The ACTIVE denominator is not a win record.** All **77 GCM6 signals have a NULL `stop_loss`**
    (77/77) and so were never eligible for invalidation at all — plus **18 GCQ6 rows** with the same gap.
    Any "ACTIVE vs INVALIDATED" ratio quoted across contracts is inflated by 77 rows that were never
    measurable. On GCQ6, where the machinery ran end-to-end, the split is **124 invalidated / 45 active**.
  - **Confidence tiers do discriminate, and MEDIUM is mis-tiered.** % invalidated: **HIGH 31.6 %**
    (13 active / 6 inval), **MEDIUM 77.9 %** (23/81), **LOW 80.4 %** (9/37). HIGH is the only tier that
    survives more than it dies; **MEDIUM is statistically indistinguishable from LOW**.
  - 🔎 **Two small correctness tails found on the way, neither chased:** (1) **2 signals sit ACTIVE
    although price reached their stop** (~70 min after emission) — consistent with stop-hit *persistence*
    only starting 2026-07-08, which is also the first row in `booksmart_data.signal_events`; (2) the
    NULL-`stop_loss` rows above are invisible to the stop loop by construction.
  - 🔎 **Ruled out, do not re-suspect:** `check_confirmation` (`ai/orchestrator.py:3525`) marks a signal
    INVALIDATED whenever the LLM reply lacks the literal substring `"CONFIRMED"` — it fails *toward*
    invalidation and looks like a prime suspect. **It has zero callers. Dead code, never ran.**
  - **Current state is the opposite problem.** Since the 2026-07-20 relaunch: **3 GC + 3 ES signals
    total**, against **250–360 `signal_attempts`/day**. The flood is historical; gating is now very
    tight, which is M1 / task #68 territory.
  - **Not built.** Sizing stops off measured range rather than a fixed fraction is the live emission
    path and needs its own plan and review. `shelved`
- **Cross-context sibling regime (Commit B)** — ✅ **STILL OPEN; the "do-not-build-as-written" framing is
  accurate, not stale.** `tasks/regime-enable-crosscontext-build-sheet.md` self-supersedes and marks
  Commit B "DO NOT BUILD"; `ai/cross_context.py` carries only price/rvol/headline, and
  `ai/mech_directive.py` has no sibling-regime field in `SynthInputs`. ⚠ **Its precondition (ES/NQ CDF
  calibration + onset-study replication) is now satisfied — unblocked but untouched.** Left: the
  re-planned mechanical version, sourcing sibling regime from `regime_transitions` into `SynthInputs`.
  `not-started` (was `deferred`)
- **Reversal signature: `FADE` → opposite-direction `ONSET`** — opened 2026-07-26 by operator ruling
  **D74** (UI-sprint item 11 / U13). Plan 2 is already live; this is the *entry trigger* that was
  deliberately left unwired, now approved in the council's form rather than as bare drift onset.
  Source is `booksmart_data.regime_transitions`; the natural consumer is a new term alongside
  `TRANSITION_ALIGN` in the emission score, or a standalone trigger — undecided.
  **Measured shape (2026-07-26 22:30Z, 6 days of live rows), which the build must be designed around:**
  - **Three rows, not two.** Every FADE leaves `TRENDING_*`; every ONSET enters from `BALANCED`. On the
    16 of 22 FADEs that land on `DRIFT_*`, the hop to BALANCED is a separate `FLAP_RESOLVE` row. Reading
    two *consecutive* rows matches only the 6 `TRENDING_*→BALANCED` FADEs.
  - **The confirmation window is the design decision.** Hits at ≤30/60/90/120 min = **1 / 6 / 9 / 10**.
    Short = almost never fires; long = entry lands ~an hour after the trend broke.
  - **Dedup across ladder rungs AND across ES↔NQ is mandatory.** The 10 pairings are **2** market
    episodes (07-23 down→up, 07-24 up→down), each appearing on 15m/30m/1h and on both index products.
  - ⚠ Two episodes is not a sample. Treat any win-rate claim as unmeasurable until the shadow soak has
    more of them; the first build should emit in **shadow** and be counted, not enforced.
  `not-started`
- **Flow Analyst eval-harness coverage** — ✅ **STILL OPEN**: `scripts/eval_specialists.py:93-97` `CRUX`
  has exactly **8** entries, no flow entry; zero hits for `FLOW_STATES` or `flow_analyst` in
  `specialist_scenarios.py` or `eval_specialists.py`. Left: add `FLOW_STATES`, three
  `flow_analyst_{building,exhaustion,chop}` scenarios + answer keys, and the 9th `CRUX` entry.
  `not-started`

### Specialist roster reduction (8 → 6) — residual cleanup

Added 2026-07-25 after the operator flagged that `flow_analyst` and `buysell_program` are retired.
**Scoped before writing: most of the feared work does not exist.** Verified, not assumed:

- ✅ **Frontend needs NO change.** `specialistCycle.ts:22-39` already encodes exactly the 6-key roster
  folded to 5 dimensions (`FLOW_LEG_KEYS` = svi+cumulative_delta → one FLOW vote; `DIMENSION_CARDS` =
  liquidity, volume_profile, large_trades, options). **Zero** references to `flow_analyst` /
  `buysell_program` anywhere under `frontend/src/`.
- ✅ **No schema change needed.** Only two specialist tables exist —
  `booksmart_data.staging_specialist_findings` (row-per-key, so a retired key needs no DDL) and
  `booksmart_data.staging_fusion_panels`, whose columns are all **aggregate** (`alignment_score`,
  `dimensions_aligned`, `dominant_side`, `flow_vote`, …) with no per-specialist column.
- **Actual residual work — stale fossils that mislead readers (they broke nothing, but they cost real
  investigation time on 2026-07-25):**
  1. `config.py:278` — `specialist_concurrency: int = 8  # … (one wave for the 8-key roster)`. The
     **value** 8 is a harmless upper bound on a fan-out of 6; the **comment** is wrong. Fix the comment;
     decide separately whether to drop the bound to 6.
  2. `.env.prod` — dead `AI_FLOW_ANALYST_ENABLED=false`, `AI_FLOW_ANALYST_TELEGRAM_ENABLED=false`,
     `AI_FLOW_ANALYST_CONFIRMATION_SNAPSHOTS`, `AI_FLOW_ANALYST_MIN_ALERT_INTERVAL_SECONDS`. No code
     reads them.
  3. `scripts/eval_specialists.py:94` — the `program_exhaustion` scenario is a `buysell_program` fossil.
     (The inventory's old "Flow Analyst eval-harness coverage" item is **stale** — that file has zero
     "flow" references. Closed.)
  4. Optional: 123 orphaned rows in `staging_specialist_findings` (`flow_analyst` 29, `buysell_program`
     94). Historical, harmless, but they skew any `GROUP BY specialist_key` — which is exactly how they
     misled the first M1 analysis. Either purge or always filter to the live six.
  `not-started`

### Data pipeline & config follow-ups

- **Delta-from-bars (per-minute delta returns)** — ✅ **STILL OPEN**: locked decision at
  `docs/ohlcv-bars-sprint-plan.md:24-28`, gated on live bars proving stable; no `DELTA_FROM_BARS` /
  `delta_source` anywhere in `src/`; `DeltaTracker` still tick-sourced. Left: an operator judgment call on
  whether live `minute_bars` has now earned the gate lift. `deferred`
- **Wave-2 specialist history suites** — ✅ **STILL OPEN, corrected roster.**
  `ai/specialists/history.py:50-52` `WAVE1_SUITES = {liquidity, large_trades, options}` — **wave-1 is 3
  suites, not the plan's original 4**: `registry.py` lists 6 specialist keys and `buysell_program` no
  longer exists anywhere in `src/`. Left: svi / cumulative_delta / volume_profile history blocks — gated
  on a wave-1 A/B verdict that **cannot exist yet**, because no A/B harness has been built. `blocked`
- **Delete archived `options.db`** — see **Needs an operator decision**. `not-started`

### Options feed & gateway (shipped dark — need Rithmic confirmation)

- **Enable `RITHMIC_GATEWAYS` failover** — ✅ **STILL OPEN, code complete**: `GatewaySelector.cs` exists
  and `RithmicConfig.cs:50-61` parses the CSV, falling back to singular `[Gateway]`. `.env.prod` sets only
  `RITHMIC_GATEWAY=rprotocol-za.rithmic.com`; bridge logs show 0 rotation events. This is the cause of the
  **68–74% ES/NQ tick uptime**. Left: confirm alternate hostnames with Rithmic, then set the CSV.
  `blocked`
- **Enable `RITHMIC_HISTORY_SINGLE_OWNER`** — ✅ **STILL OPEN, and DO NOT flip it as a quick fix.**
  `.env.prod:205` = `false`; code complete (`RithmicConfig.cs:38,111-122`, `HistoryPlantClient.cs`
  busy-retry 5/15/30 s + jitter). Boot contention is real (7× `HistoryPlantBusyException rp_code=[13]` +
  11× `forced_logout` in ~12 min) but **boot-transient and self-healing — zero recurrences across the
  following 50 min**. ⚠ The flag is **bridge-wide** and disables `LiveBarClient` (the persistent live
  1-minute-bar stream) **entirely**, trading a self-healing 12-minute hiccup for permanent loss of
  continuous live bars on all three products. Left: the decision-19 precondition — **confirm the
  concurrent HISTORY_PLANT session budget with Rithmic first**. `blocked`

### Future / not scheduled

- **Remove OIC/iVolatility** — ✅ **STILL OPEN**: `options/oic_feed.py` is 261 lines, still wired via
  `factory.py:_create_oic_feed`, reading 5 `OIC_*`/`IVOL_*` keys that all still exist in `.env.prod`.
  Dormant in practice (`OPTIONS_PROVIDER` unset → factory defaults to `rithmic`). Left: strip the path,
  the factory branch, and the 5 env keys. `not-started`
- **Add CBOE (GLD) GC options backup** — ✅ **DESCRIPTION WAS WRONG: never started, and the CBOE work that
  shipped is unrelated.** `options/cboe_feed.py` (449 lines) is wired as **ES/NQ's primary** options feed
  (`products/es.py:80`, `products/nq.py:78` → `CboeIndexOptionsSpec`); GC (`products/gc.py:62`) declares
  only `RithmicOptionsSpec` with no fallback, and `oic_proxy_symbol="GLD"` remains live (`base.py:456`,
  `gc.py:78`). This is **new work**, not "finish what's started". `not-started`

---

## Frontend

### Build items

- **FLOW page restructure — REGIME TRANSITIONS as a table, SESSION CVD beside it (operator brief,
  2026-07-27)** — 🆕 **QUEUED, not started. Operator is brainstorming and asked for design help**
  (*"I'm adding this here so I don't forget, we will need to work on it later"*). Their brief, as given:
  - **REGIME TRANSITIONS becomes a table with line-by-line items.** Each line is the transition itself
    — `BALANCED → DRIFT_UP` etc. **The expand/drop-down carries the checks and crosses** (`✓ C1 vol`,
    `✗ C3 flow`, `✓ C4 brief`) — i.e. exactly what the current hover tooltip shows, moved into the row.
  - **Card header unchanged** — the timeframe pills (LIVE/1D/3D/1W/1M/3M) and the date-range picker
    stay under the title, as now.
  - **The marker moves onto the line item** carrying the transition event.
  - **SESSION CVD moves up beside REGIME TRANSITIONS** (currently a full-width row below it).
  - **Widths — two rows, DIFFERENT splits, stated explicitly.** Row 2 echoes row 1 (REGIME MONITOR /
    ORDER BOOK·COB) in that the left side is smaller, *but not the same numbers*: REGIME MONITOR
    **narrowed slightly**, while REGIME TRANSITIONS needs **more width than the current REGIME MONITOR**.
    So the two rows cannot share one column template.
  - Reference screenshot: `Pictures/Screenshot 2026-07-27 133602.png` (operator's, machine-local).
  ✅ **DESIGN LOCKED 2026-07-27 (operator).** The first draft — a chronological event table, unified or
  not — was **rejected on the right grounds**: *"there's no reason why a trader would want to see the
  same type of transitions in a table, that's not very informational."* A chronological list answers
  *"what happened"*; a trader at this page is asking *"is there an edge now, which way, do I trust it."*
  Operator set the standing basis for all design work from here: **argue from the decision a trader
  makes** ([[feedback-design-for-trader-decisions]] in memory). The locked design:
  1. **The row is a SIGNATURE, not an event** — `BALANCED → DRIFT_UP · 15m` — and the columns are its
     track record over the selected window: fire count, median held, count held past the noise floor,
     and a compact check-summary (`● ● ○`, filled = pass).
  2. **The expand carries the instances**: each occurrence with its timestamp, Δpts, vol regime and its
     own C1/C3/C4. That is where today's hover-tooltip content goes.
  3. **Anchor on the LIVE state.** Pin the current regime at the top (`NOW BALANCED · 15m · held 47m`)
     and default the table to its **exits only** — only transitions out of where you are can happen
     next. This is what makes the card actionable instead of encyclopaedic.
  4. **5 rows visible + an expand section; SESSION CVD stretched.** Note the convergence: the
     exits-from-current filter naturally yields 3-5 signatures, so 5 is the *natural* size, not an
     arbitrary truncation of 61 events.
  5. **The timeline strip is DEMOTED, not deleted** — a thin forensic header above the table
     (positional time, so clustering stays visible at a glance; click a marker to drill in). Its job
     shrinks to "what happened around 00:45", which is exactly the right size for a header strip.
  6. **Widths** — row 1 ≈ 38/62, row 2 ≈ 46/54. Satisfies both stated constraints (monitor slightly
     narrower; transitions wider than the current monitor). Eyeball before committing to the numbers.

  🔑 **Why this is decision support where the log was not:** it gives a **base rate** ("if this fires
  now, what usually follows"), it **separates signal from chatter** (61/week is mostly flicker — a
  signature with a 4-minute median hold is noise the log gives equal visual weight to), and it makes
  the check flags **earn their place** (do C1-confirmed instances actually hold longer? if not, C1 is
  decoration). Nothing on the page can answer any of the three today.

  ⛔ **PREREQUISITE before any layout work — the design needs an outcome measure and it is UNVERIFIED.**
  `held` is the natural one and already appears in the tooltip, but it is **not established** that it is
  stored per instance in a queryable form rather than computed for display. Check that first. If it is
  not queryable the design does not work as drawn and needs a different quality column. Also still
  unruled: what the non-transition marker glyphs (diamond, envelope-square) become under the strip's
  demoted role.
  `queued — design LOCKED, blocked on the `held` data check, no code`
- **Chart drawing tools** — ✅ **STILL OPEN**: `ChartToolbar.tsx` carries only TF / CANDLES-LINE /
  cursor / zoom / OVERLAYS controls; no draw tooling anywhere.
  ⚠ **NOT "correctly queued" — this is the item that prompted the D80 audit.** It has never been a build
  item anywhere: the build spec (`frontend-v2-sprint-plan.md:84`) specifies the toolbar as TF set /
  CANDLES-LINE / cursor mode / OVERLAYS popover / OHLC readout and it shipped that way in P4a, so
  drawing tools were never dropped from a plan — they were never *in* one. Every occurrence is a bare
  line (`bug-register-2026-07-24.md:900`, the Phase 7 list, here). **It cannot be started as written**,
  because it is the only remaining item that introduces a genuinely new interaction model, and none of
  the following is decided anywhere: hit-testing and selection, drag handles, whether anchors are
  price/time (surviving zoom + timeframe change) or pixel, persistence scope (per product? per
  timeframe? server `ui.v1` or local?), and how it lives inside the **D22 single-draw-pass seam** —
  the engine runs ONE post-price pass and a second synced canvas is forbidden, so an interactive layer
  has to register as an overlay like every other. **Left: a short spec ruling those five, then build.**
  ✅ **The spec is WRITTEN — `docs/chart-drawing-tools-spec.md` (2026-07-27), awaiting the operator's
  ruling** (they ruled the process: *"I draft the spec, you rule"*). It rules all five against source:
  screen-space hit-testing off the geometry the draw pass already produced; handles only on the
  selected object, endpoint-beats-body; **`(time, price)` data anchors — never pixels, never bar
  index**, because the y-range is recomputed candles-fit every draw (`ChartEngine.ts:753`), the index
  space is re-based by history prepends (the engine already re-anchors an in-flight drag for this,
  `:212`), and a TF change re-buckets the buffer; per-product-not-per-timeframe persistence into
  `ui.v1` with a **measured** cap (live blob 3,422 B against the API's 65,536 B, so 60/product ≈ 20 KB);
  and one registered overlay plus a **`PointerClient` first-refusal hook** on the engine, because the
  engine already owns pointerdown/move/up with `setPointerCapture` for drag-to-pan and a second
  listener would race it. Five questions are put back to the operator at §7.
  `spec-drafted — blocked on the ruling, not on effort`
- **Session Ranges card — rebuild + relocate (operator spec, 2026-07-24)** *(absorbs the former backend
  §5 item; **also closes B13**, which prescribed part 1 in the same words)*. Four parts:
  1. ✅ **DONE — hydrate from history.** `useStructureLive.ts:299` seeds the 1-min buffer from a
     `get_bars {limit: 2000}` page through `onEachConnect`, so it re-issues on **every reconnect**, not
     just mount — the half the spec warned gets forgotten. Bars **widen** the buffer rather than replace
     it, which is what makes the reconnect re-issue idempotent against live ticks that already own the
     minute. U18 (`5535d9f`) then removed the CLOSED-session coverage guard that was still blanking
     SYDNEY on top of a correctly-hydrated buffer (D79).
  2. ✅ **DONE 2026-07-27 (D83) — relocated into the Volume Profile card.** The card module became a
     plain `SessionRangesTable` (cards do not nest) rendered in `VolumeProfileModule`'s lower region;
     `SessionRangesModule.tsx` is deleted and the STRUCT grid is now TWO slots, not three. Knock-on
     handled: the strip's RANGE chip pointed `goto="m-ranges"`, an anchor that no longer exists → now
     `m-profile`. The orphaned `{product}.structure.ranges` collapse key is inert (the table collapses
     with its host).
  3. ✅ **DONE 2026-07-27 (D84) — session delta.** Operator ruled it means **volume delta / CVD**, so it
     was the expensive reading, built as scoped: a `TRADE` subscription folds signed `volume` into the
     same per-minute buffer the extremes use, behind a 4096-entry `trade_id` dedup ring (the WS replay
     ring re-delivers trades and a delta is a SUM, so an undeduped bounce inflates the session by a
     whole replay window). Seed-vs-live reconciliation resolved by rule: **hi/lo merge by widening,
     deltas do NOT — the `get_bars` seed fills GAPS only** (`liveDelta === false`), because a bar's
     delta is a complete minute's total and adding it to a minute TRADE already summed double-counts.
     Bound stated: at worst it under-counts the sub-minute slice of a reconnect, never invents volume.
     A PRICE_TICK-only minute keeps `delta: null` — a tick carries no size, and "unknown" must not
     render as a balanced 0. Verified on the live DB that the seed's inputs are real: `minute_bars`
     `bid_volume`/`ask_volume` are **100 % populated** across all three products over 48 h (0 nulls,
     0 zero-split rows with volume).
  4. ✅ **DONE 2026-07-27 (D83) — range stated in points.** `range` already held the points value but
     rendered bare among price-formatted columns and read as another price; it now renders
     `"20.0 pts"`. ⚠ If the operator meant **ticks**, that is a one-line change (`facts.tick_size` is
     already on the page) — flagged, not assumed. ⚠ **Operator ruled 2026-07-27: points, keep as
     shipped.** No further work.
  `closed — all 4 parts shipped`
- **~~PRIOR SESSION CVD blank on the SESSION CVD card~~** — ✅ **FIXED 2026-07-27 (D85)** (operator-reported
  the same day; never a build item before). Was: the figure was captured client-side from
  `full_session_cvd` at the moment `KILLZONE_UPDATE` changed name, into a non-persisted store — so it
  needed the Flow page open ACROSS a rollover in one unbroken app session, and even then it recorded the
  running **trading-day** total, not the session's. Now READ on mount from the `session_cvd` table, whose
  `window_cvd` column is the killzone-window CVD the backend resets at each boundary: the newest row
  strictly before the current session's start IS the prior session's close. `store/flow.ts` and its test
  are deleted; `sessionWindow` moved to `products/tradingDay.ts` as the shared `sessionWindowEpoch` so the
  STRUCT ranges table and this lookup cannot drift apart. Boundary direction measured on the live DB
  (the reset lands ~1 s AFTER the boundary), not assumed.
- **~~B10 / B11 — EVENTS filters do not persist~~** — ✅ **FIXED 2026-07-27 (D82)** (was carried only as
  a bare "B10/B11" token in the Phase 7 line; never a build item until D80). Was: `tapeFilter.ts:21`
  `defaultTapeFilter()` returned a fresh `{kinds: all, side: ALL, minSize: 0}` on every mount, so neither
  MIN SIZE nor the type-chip selection survived a reload or a navigate-away-and-back — the tape silently
  re-widened to everything the operator had just narrowed away. Now a persisted, versioned
  `store/eventFilters.ts` slice (`bs.eventFilters.v1`) holds it **per product** — MIN SIZE 250 means a
  different thing on GC than on NQ, so one shared value would be wrong — and it is carried in the server
  `ui.v1` blob, so it follows the operator across machines. `kinds` persists as an **array** and
  `toTapeFilter()` rebuilds the `Set` at the edge: a `Set` JSON-serialises to `{}`, which would rehydrate
  as an EMPTY selection matching no events, i.e. a blank tape reading as a broken page rather than a lost
  setting. Every persisted value is re-coerced on the way in (`withEventFilterDefaults`) — kinds
  allowlisted against `TAPE_KINDS`, junk side/minSize dropped — while an empty selection is deliberately
  *preserved*, being a legitimate operator choice rather than corruption. `closed`
- **~~B12 — key-level DIST is a frozen snapshot, not a live distance~~** — ✅ **FIXED 2026-07-27
  (D81)**, having been tracked NOWHERE in this document before the D80 audit (absent even from the
  Phase 7 line). `buildKeyLevels` now derives `distTicks` as `round(|price − lastPrice| / tick)` and
  ignores the wire's `distance_ticks` whenever a live price is available; `useStructureLive` supplies
  that price from the PRICE_TICK stream it already subscribed, seeded from the newest `get_bars` close
  so DIST is also correct while the market is shut. The two knock-on surfaces are corrected with it: the
  table's **sort** (`distTicks` is the default field) and the strip's **NEAREST LVL** chip. BE still
  ships the stale field; nothing reads it now. `closed`
- **~~B09 — blank data across the EVENTS page~~** — ✅ **CLOSED 2026-07-27 (D80), verified in source.**
  Root cause was "the page defaults to LIVE and does not hydrate history on load". It does now:
  `TapePage.tsx:106` calls `useOrderflowHistory(product, sinceS, beforeS, decimals, true)` with the
  enable flag **hard-true**, so the pager runs in LIVE mode for the stat tiles (`:173`) and its rows are
  merged into the LIVE body on a cold start (`:169-175`); the closed-market fallback (`:117-132`) widens
  an empty "today since 21:00 UTC" box to the last session. `closed`
- **~~Level-reactions role relative to live price~~** — ❌ **CLOSED by the 2026-07-24 ruling: the STRUCT
  *card* is being REMOVED**, so the display fix is moot. Backend role logic was already correct
  (`clustering.py:473/537, 811/830, 873/880`) and needs no work either.
  > ⚠ **SCOPE CORRECTION (operator, 2026-07-25) — `level_reactions` DATA STAYS. Only the STRUCT card goes.**
  > The operator uses reactions on the chart and in the events feed; the backend writer is load-bearing and
  > is **not** to be retired. There are **four independent consumers** — verified in source:
  > | Consumer | Path | Fate |
  > |---|---|---|
  > | Chart overlays (naked levels) | `chart/overlays/hydrate.ts:60`, `useOverlayData.ts:344` | **KEEP** |
  > | Events / tape feed | `orderflow/useOrderflowHistory.ts:40` | **KEEP** |
  > | Reactions detail drill-down | `detail/ReactionsDetail.tsx:72` | **KEEP** |
  > | STRUCT LevelReactions card | `StructurePage.tsx:92` | **REMOVE** |
  >
  > 🪤 **TRAP — do NOT drop the `get_history` seed at `useStructureLive.ts:175`.** An earlier revision of
  > this line called it "now-unused". It is not: `StructurePage.tsx:47` feeds `live.reactions` into the
  > **Key Levels** module's `naked` flag, and Key Levels is staying. Dropping the seed would silently
  > degrade Key Levels to live-WS-only naked state — a regression that renders as plausible-looking
  > (wrong) markings rather than as an error.
  >
  > **Actual removal scope** = delete the `<LevelReactionsModule …>` render (`StructurePage.tsx:92`), its
  > import (line 23), its grid slot, and the module + its tests. The `reactions` state, the
  > `LEVEL_REACTION` subscription and the history seed in `useStructureLive.ts` all **stay**.
  >
  > The two open questions on that data — the 90/10 support-vs-resistance skew and `signal_id` NULL in
  > 100% of rows (bug register **S08**) — therefore remain **live**, not moot, since the data keeps
  > feeding the chart and events.
  `closed — STRUCT card removed; data + writer retained`
- **Options history in the study/history layer** — ✅ **STILL OPEN by explicit ruling**:
  `overlays/historyLevels.ts` builds session S-H/L, VP POC/VAH/VAL, PDH/PDL and liquidity lifespans, but
  no options/GEX segments. `deferred`

### Blocked on a backend prerequisite

- **Durable liquidity line anchors** — ✅ `overlays/data.ts:109-113` documents the window-approximation and
  explicitly waits on the backend. ⚠ **Double-blocked**: `first_seen_at` does not exist, *and* MBP
  recording is off so order counts have no source (Backend §7). `blocked`
- **Per-product SPECIALISTS tab** — ✅ `IntelTabs.tsx` already routes per-product; blocked purely on the
  staging `instrument` migration + writer stamp (Backend §1). `blocked`
- **GC roll frontend (Ph5)** — ✅ zero hits for `rollMarker`; backend Phase-1 prerequisite (migration 0023)
  does not exist. `blocked`

### Docs & dangling references

- **Historical-backfill build specs A→B/C/D never formally cut** — ✅ **PARTIAL, low value**: no standalone
  phase-spec files exist, but the phases were implemented directly against the plan (e.g. `8728dc9`
  "Backfill-plan Phase B mapped to v2"). A doc-artifact gap, not missing functionality. `deferred`
- **Decision 12 (backfill-on-scroll) never appended** — ✅ **STILL OPEN, pure doc gap**:
  `docs/frontend-spec/open-questions.md` ends at "Decision 11 — Marker Immutability" while its header still
  claims "All decisions finalized"; `historical-backfill-plan.md:132` §5 item 4 lacks the "(done in this
  amendment)" marker its siblings carry. Phase C itself shipped. `not-started`
- **Dangling refs to deleted `frontend-rebuild-plan.md`** — ✅ **STILL OPEN, exactly 2 files**:
  `docs/frontend-spec/historical-backfill-plan.md:130` and `docs/frontend-spec/regime-monitor-build-spec.md:9`.
  The target has **zero git history in this repo** — it likely only ever existed untracked in the
  predecessor `booksmart_skeleton`. Left: strip or repoint the 2 references. `not-started`
- **Delete `frontend-perf-sprint-plan.md` + `frontend-data-flow-sprint-plan.md`** — ✅ **confirmed safe**:
  both carry extensive `client/src/...` path references and `client/` exists in neither checkout. Left:
  delete them. `not-started`

---

## Infra / host reliability

- **Docker engine wedge on the 16 GB host (recurring)** — under charting load the Docker/containerd
  control plane wedges (API 500, `docker ps`=0) while containers keep recording; live diag 2026-07-23
  shows root cause is **Windows-side memory pressure** (host 2.8 GB free of 15.7; whole container stack
  only ~770 MB), **not** VM/OOM — so the `.wslconfig memory=8GB` cap (already applied) bounds the VM but
  can't create Windows headroom. `in-progress` (diagnosed; durable fixes not started)
  - **A — lower cap to `memory=6GB`** — hand Windows ~2 GB back; containers need <1 GB + modest DB cache.
    `not-started` (cheap, today)
  - **B — move pgdata off the D: 9p bind mount to a native Docker volume** — kills the TimescaleDB SIGBUS
    class (07-20 03:27 crash) and the biggest 9p I/O source; relocate Docker's disk-image to D: first so
    it stays on D: but native ext4, not eating C:. `not-started` (biggest reliability win)
  - **C — host-side auto-heal watchdog** — Task Scheduler job pings the Docker API and on 500/timeout runs
    `wsl --shutdown` + relaunches Docker Desktop (an in-container watchdog can't help); turns multi-hour
    silent tick-loss into ~1-min self-heal. `not-started` (insurance)
  - **D — more RAM / dedicated host** — +16 GB (→32) or move the 24/7 recorder to an always-on mini-PC /
    small cloud box, keep charting on the laptop. `not-started` (strategic)
  - *Distinct from:* the TimescaleDB SIGBUS (fixed by B — a separate failure mode) and the 68–74% tick
    uptime (single-gateway-no-failover, under Options feed & gateway).
  - **Update 2026-07-23:** it **wedged again** with the cap live → the cap alone is insufficient; no RAM
    now (**D** parked); not touching pgdata now (**B** deferred). Revised path: **C** + **A** at 6GB.
  - **Update 2026-07-24 (wedged twice more — accelerating):** two further wedges in one session, each
    recovered by a manual `wsl --shutdown` (worked both times — VM RAM released, containers auto-resumed,
    Postgres crash-recovered **clean, no SIGBUS**). Free-RAM-at-wedge floor is **dropping — ~0.91 GB →
    ~0.43 GB** → recurrence is speeding up and each reprieve is shorter. **Op-note:** after each
    `wsl --shutdown`, Docker Desktop leaves a **stale host port-proxy for caddy 80/443** (TCP connects but
    curl returns empty-reply though caddy serves fine internally) → `docker restart booksmart-caddy-1`
    rebuilds it; the rebuilt proxy binds **IPv6-only**, so use `localhost` (→ `::1`), not `127.0.0.1`.
  - **✅ Update 2026-07-24 later (cold start, NOT a new wedge):** the platform being down at session start
    was the **expected consequence of a deliberate shutdown**, not a fourth wedge — 7.3 GB free, both WSL
    distros `Stopped`, no daemon, and Postgres logged `database system was shut down at 2026-07-24
    17:16:49 UTC` (**clean record, no crash recovery**). **The wedge count stands at three, not four.**
    ⚠ Related defect: the in-container **watchdog dead-man switch is permanently latched** (5 consecutive
    CRITICALs with `last_seen` frozen while trades flowed for 40 min) — it cannot detect the wedges option
    **C** is meant to auto-heal. See bug register §S22; fix before trusting any alerting built on it.
  - **A + C remain the recommended path and are still NOT executed** — cap is still at 8 GB.

---

## Near-term gates & milestones

- **Soak checkpoint (~Fri 07-24)** — the §3.5/C.3 mech-shadow soak decision gate. ⚠ **Now effectively
  void**: already likely-pushed on tick-feed uptime, and the mech-shadow comparison it depends on has had
  **no LLM leg since ~07-22** (DeepSeek 402). Re-scope against the full-mech switch rather than extending.
  `in-progress`
- **Plan 3 mech-shadow checkpoint** — ≥5-session mechanical agreement gates *brain retirement*. ⚠
  **Unreachable as designed** — the brain is unfunded, so agreement can never accumulate. Fold into the
  full-mech switch's "consequence to accept". `blocked`

---

## Closed — verified complete

Retained so nothing appears to vanish silently. All verified against code/DB.

| Item | Why closed |
|---|---|
| Level-reactions role assignment (backend) | Backend logic verified correct; residual is a frontend display choice |
| Enable price/vol regime axes (Commit A) | Already set in `.env.prod:125-127` |
| Revert `BACKFILL_LOOKBACK_DAYS` 14→3 | Variable absent everywhere; code default already 3 |
| Investigate `market_briefs` pollution | Typed columns + single writer; 593 clean rows |
| In-app gap recovery (Phase 6B.4) | Implemented and running (`fill()`, `reconcile_minute_bar_coverage()`, `maintain_daily_bars()`; post-restart `gaps=102/121/108, chunks_failed=0`); only the `daily_bars` residual remains |
| Assembled-app staging soak (§A.7) | Superseded by `deploy.ps1:396-537`, built and routinely exercised (20+ per-commit images over 6 weeks) |
| Unavailable-vs-empty history protocol | Shipped P5, widely adopted (`useRangeHistory.ts:24` + distinct copy across detail panels) |
| Flow DELTA/regime/COB honest-empty states | Shipped `168265c`/`4539212`/`ae158b1`. **Corollary:** the code provably never coerces null → BALANCED/QUIET, so GC's all-timeframes BALANCED/QUIET reading is a **real backend value** — bug register §B03 |
| Regime-vol-ladder worktree merge | Merged `958bba4`/`be8d581` (07-11); contained in `main` |
| WP1a deferred runtime re-verification | All four residuals now have passing tests (`contract_calendar.py:20-38`, `tests/test_active_instrument_routing.py:170-177,279-323`) |
| Caddy ES/NQ routing landmine (S01) | Closed by the `symbol-agnostic`→`main` merge; `/ws/gc`, `/ws/es`, `/ws/nq` verified live |
| `sprint/frontend-v2` 19 commits behind (S18) | Closed by the same merge |

**Calibration step-3 shadow soak** — partially closed: seeds are committed and wired
(`958bba4`/`be8d581`; `gc-default.yaml:83` cites the tool), while `scripts/calibrate_regime_cdf.py` and
the `{gc,es,nq}_regime_cdf.json` files remain intentionally untracked offline measurement tools. The soak
itself is a runtime observation window, not a code artifact — its completion cannot be confirmed from
source, and it shares the checkpoint problem above.

**~~GC volume-profile writer stale/malformed~~ — REOPENED.** Previously closed as `DONE` on the basis
that ES/NQ "now produce snapshots too". That checked *existence*, not correctness: the snapshots are
truncated. See Backend §4.

---

## Traps — read before acting on anything here

1. **Schema locations are not what the older docs assumed.** `booksmart_data.daily_bars` and `key_levels`
   **do not exist**. These live in `public`, not `booksmart_data`: `trades`, `daily_bars`,
   `volume_profile_snapshots`, `session_cvd`, `liquidity_key_levels`, `minute_bars`, `bbo_quotes`,
   `mbp_snapshots`. Verify a table exists before writing a purge or migration against it.
2. **UTC vs local dates.** After local midnight the UTC trading date is still "yesterday". This produced a
   false "the VP snapshot is a full day stale" finding.
3. **Never judge live-accumulated state on a day the stack restarted.** The first ES/NQ volume-profile
   reading was confounded by a container recreate ~30 min before the snapshot cron and had to be re-tested
   on two restart-free days.
4. **Check which branch a fix is on before calling it deployed.** Three separate defects (B05, B19, and the
   `daily_bars` Δ% dash) were all "fixed on `main`, missing from the deployed `symbol-agnostic` build".
5. **A narrow sweep understates contamination.** The work-order audit reported ~4,239 GCV6 rows because it
   swept only the tables it was pointed at; the true figure is ~1.56 M, dominated by `bbo_quotes`.
   Enumerate tables from `information_schema`, not from a doc.
6. **The database outlives the code — a key column is not a registry.** `staging_specialist_findings`
   ranked `flow_analyst` at 100% degraded, and it was briefly recommended as the top M1 target. It is
   **retired**: zero references in `src/`, and its rows predate this repo (seeded 2026-07-10 from
   `booksmart_skeleton`). The DB is shared/carried over, so it holds rows written by code that no longer
   exists. Before ranking anything by a `*_key`/`component`/`instrument` column, confirm each value still
   maps to live code — and check the row *dates* against the repo's own age. Same for the dead
   `AI_FLOW_ANALYST_*` keys still sitting in `.env.prod`.
7. **Docstrings in this codebase lie — check the data.** `mech_directive.py:846` states *"five templated
   sections. No prose beyond these constants."* Twenty lines later, `:866` splices specialist **LLM** text
   into the digest. The claim was refuted by reading actual `digest_text` rows (non-breaking hyphens and
   varied sentence structure that no template produces), not by reading code comments. Sample the
   production data before believing a docstring about what something contains.
8. **Container logs vanish on restart — persisted columns are the only durable record.** The 683
   `PIPELINE_ERROR` rows could not be diagnosed because `error_class` stores the exception *class* and
   drops the *message*; the matching logs rotated at the 22:11 UTC restart. When a failure's cause is not
   in a column, that is a **defect** (M0b), not an inconvenience — and it will recur every restart.
9. **A "verify first" note in a plan means the plan may be wrong.** M0's verify-first check *fired*: the
   error is raised **before** the mechanical decision, making the original M0 unimplementable. Run these
   checks before implementing, not after — and when one fires, reshape the item rather than working
   around it.
10. **"Remove the card" ≠ "remove the data path".** The STRUCT Level-Reactions removal looked like it also
   orphaned the `level_reactions` history seed — it does not. `level_reactions` has four consumers (chart
   overlays, events feed, reactions detail, the STRUCT card) and the seed additionally feeds **Key Levels'**
   `naked` flag. Before deleting any fetch/subscription that a removed component used, grep every consumer
   of the state it populates. This class of mistake regresses silently into plausible-looking wrong output,
   not into an error.
