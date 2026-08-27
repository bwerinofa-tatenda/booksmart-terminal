# P7 episode-emission council review, Codex leg B

**REJECT — the pinned path can publish a promotion before a same-timestamp contradiction is observed, and the last recorded deployed image rejects the key used by the stated arming edit.**

Reviewed SHA: `11b634c987cdae7377c1ac90fb6d7be4923f227a`.

Scope covered: every requested source file and test that exists at the reviewed SHA, plus the directly required `src/booksmart/signals/signal_code.py`, `src/booksmart/signals/product_scope.py`, `src/booksmart/main.py`, and `tests/episodes/test_ledger.py`. At this SHA, `src/booksmart/episodes/emission.py` and `tests/episodes/test_emission.py` no longer exist under those names; commit `428ee390` renamed them to `src/booksmart/signals/episode_emission.py` and `tests/signals/test_episode_emission.py`, which I reviewed. I also reviewed the P7 and workspace design authority and the scoped implementation history. Nothing else in the stated static scope was omitted.

Runtime limitation: the pinned implementation plan contains a recorded negative control against the then-deployed image. I tried to remeasure the current container, but this review environment was denied access to the Docker engine before returning any container or image data. The deployment finding below therefore distinguishes the recorded deployed state from the live state that I could not independently remeasure.

The findings were written in full before either authorized prior gate was opened. Their classifications below reflect the subsequent reconciliation; no finding was added from a prior report.

## Independent findings

### 1. BLOCKER — a same-timestamp contradiction can arrive after an irreversible arm

Classification: **NEW**. Neither prior gate examined the runner's observe/check ordering for two resolutions sharing an effective timestamp. The earlier ledger-only contradiction guard does not reach this production seam.

Citations: `src/booksmart/episodes/runner.py:546`, `src/booksmart/episodes/runner.py:553`, `src/booksmart/episodes/runner.py:557`, `src/booksmart/episodes/runner.py:560`, `src/booksmart/episodes/runner.py:606`, `src/booksmart/episodes/runner.py:660`, `src/booksmart/episodes/runner.py:668`, `src/booksmart/episodes/runner.py:694`; `src/booksmart/episodes/ledger.py:399`, `src/booksmart/episodes/ledger.py:412`, `src/booksmart/episodes/ledger.py:433`, `src/booksmart/episodes/ledger.py:437`.

What is wrong: the ledger correctly refuses a confirmation when a same-or-newer contradictory episode is already present, but the production runner evaluates and publishes after each recorded episode. At a minute close it calls five detectors in sequence and records each detector's results separately; it does not coalesce resolutions that share `closed_at`. A promotion can therefore pass the predicate and publish `EpisodeArmed` before the runner observes an invalidation from the next detector at the same minute. The later invalidation cannot retract the already-persisted and delivered signal.

Falsifiable failure scenario: start with seven older positive contributions at `T0`. At `T1`, process `PROMOTED` and then `INVALIDATED`, both for the confirming pattern and both with `resolved_at=T1`. Immediately after the promotion, the probe produced conviction `0.784`, `emit=True`, and confirmation `PROMOTED`. After the invalidation, the same ledger produced conviction `0.734`, `emit=False`, and no confirmation. The production order arms during the first state, so the trader receives a signal that the completed same-timestamp evidence says must not exist.

Smallest fix: coalesce all episode resolutions with the same effective timestamp before running one ledger emission evaluation, then publish only that aggregate decision. Add a production-seam test that feeds promotion then invalidation at the same timestamp through the runner and asserts that no `EpisodeArmed` event is published. Changing only the final confirmation lookup is insufficient because an older positive can still satisfy freshness during the first incremental check.

### 2. BLOCKER — the stated arming edit is incompatible with the last recorded deployed image

Classification: **PRIOR, operational precondition still open**. The phase gate reproduced this exact parser rejection and treated the deploy-before-edit runbook order as the resolution. The proposed operation in this review names only the bind-mount edit and restart, so the previously identified prerequisite must be proven again rather than presumed.

Citations: `src/booksmart/products/templates.py:293`, `src/booksmart/products/templates.py:304`, `src/booksmart/products/templates.py:406`; `tasks/signal-redesign-implementation-plan-2026-08-22.md:5782`, `tasks/signal-redesign-implementation-plan-2026-08-22.md:5794`, `tasks/signal-redesign-implementation-plan-2026-08-22.md:5803`.

What is wrong: the pinned parser understands `episodes.emission_enabled`, but the design authority records that the unchanged deployed image did not. Its negative control rejected the candidate with `TemplateError: unknown key(s): emission_enabled`. The stated operation is to append the block to a live bind mount and restart GC. If no compatible-image deploy and in-container parser gate happens first, the edit takes effect against the old image at restart and GC fails during template loading. This is loud rather than a wrong signal, but it stops all GC product processing on the arming night.

Falsifiable failure scenario: leave the recorded deployed image unchanged; append `episodes: {emission_enabled: true}` to `gc-default.yaml`; restart GC. The parser enters `_section`, sees `emission_enabled` outside that image's older `EpisodesTemplate` field set, and raises `TemplateError` before the product starts. ES and NQ remaining unchanged does not protect GC.

Smallest fix: do not make the bind-mounted template edit until the compatible image is deployed and the runbook's in-container field/candidate-parse gate succeeds on the exact image that will restart. The pinned host parser accepting the candidate is not that gate. Re-run the negative/positive control immediately before the edit. If that gate now passes, this blocker is cleared; my Docker access failure prevented confirming that current live fact.

### 3. MAJOR — future-dated evidence is accepted as fresh and produces an impossible chronology

Classification: **NEW**. Neither prior gate tested the lower bound of the freshness interval or a decision timestamp earlier than its confirmation.

Citations: `src/booksmart/episodes/ledger.py:415`, `src/booksmart/episodes/ledger.py:425`, `src/booksmart/episodes/ledger.py:433`, `src/booksmart/episodes/ledger.py:437`; `src/booksmart/signals/episode_emission.py:176`, `src/booksmart/signals/episode_emission.py:177`.

What is wrong: the freshness filter has only an upper age bound. Any contribution in the future has a negative age and therefore passes, no matter how far ahead it is. The comment deliberately treats a contribution "just past" the decision instant as arrival reordering, but the implementation has no bound that limits the exception to that case. It therefore conflates tolerable ordering skew with arbitrary future evidence. The payload then reports a negative confirmation age while stamping the signal at the earlier evaluation time.

Falsifiable failure scenario: at decision time `T0`, put six maximum-weight promotions in the ledger with effective time `T0+1 hour`. The probe produced conviction `0.600`, `emit=True`, chose the future contribution as confirmation, and built a signal with `confirming_episode_age_seconds=-3600`. A trader receives a backdated bias call justified by evidence that, according to the payload itself, has not happened.

Smallest fix: require `0 <= (decision_at - contribution_at) <= freshness_window` for eligibility, or define and enforce a small explicit clock-skew tolerance. Add boundary tests for one second in the future, the allowed skew limit, and a timestamp well beyond it. Do not silently clamp a future contribution's age to zero.

### 4. MAJOR — one confirmation can be reused to spend the entire session budget

Classification: **NEW**. The phase gate noticed that the triggering and confirming episodes can differ and caused `confirming_at` to be persisted, but it did not examine repeated consumption of that same confirmation.

Citations: `src/booksmart/episodes/ledger.py:367`, `src/booksmart/episodes/ledger.py:399`, `src/booksmart/episodes/ledger.py:433`; `src/booksmart/episodes/runner.py:668`, `src/booksmart/episodes/runner.py:694`; `src/booksmart/signals/episode_emission.py:217`, `src/booksmart/signals/episode_emission.py:226`, `src/booksmart/signals/episode_emission.py:231`.

What is wrong: there is no consumed-confirmation state. Every later episode evaluation during the freshness window can reuse the same newest positive episode if conviction remains above threshold, even when the later event contributes no positive weight. The per-session cap limits the damage but does not make the duplicate calls distinct or truthful.

Falsifiable failure scenario: create conviction `0.800` at `T0`, then evaluate unrelated `EXPIRED` episodes at `T0+5 minutes` and `T0+10 minutes`. The probe emitted three decisions at convictions `0.800`, `0.713`, and `0.635`, all citing the same confirmation at `T0`. Through `EpisodeEmissionService` they persisted and attempted delivery as ordinals 1, 2, and 3 with the identical `confirming_episode_at`, consuming the shipped cap without a new confirming episode.

Smallest fix: keep the last emitted confirmation timestamp per side in the ledger and require a strictly newer confirmation before another arm. The ledger itself is process-local and loses all evidence on restart, so this does not need a new durable store. Add a test that runs three evaluations inside one freshness window and proves the original confirmation arms only once.

### 5. MAJOR — Telegram failure permanently consumes capacity and has no recovery path

Classification: **PRIOR, not fixed for delivery failure**. Phase finding P7-6 explicitly identified that the budget counted attempts rather than trader-visible deliveries. Moving the counter to persisted rows fixed the failed-persist case, but it left the persisted-then-undelivered case described here.

Citations: `src/booksmart/signals/episode_emission.py:217`, `src/booksmart/signals/episode_emission.py:226`, `src/booksmart/signals/episode_emission.py:231`, `src/booksmart/signals/episode_emission.py:235`, `src/booksmart/signals/episode_emission.py:255`; `src/booksmart/signals/repository.py:217`, `src/booksmart/signals/repository.py:226`, `src/booksmart/signals/repository.py:229`.

What is wrong: persistence precedes Telegram delivery, and a delivery exception is only logged. The persisted row immediately counts against `max_per_session`; there is no delivery status, retry, or outbox. A transient Telegram outage can therefore silently exhaust the entire cap while the database makes the path look successful.

Falsifiable failure scenario: set the cap to one, let the first save succeed, and make `deliver` raise once. Restore delivery and arm a second valid episode in the same session. The probe retained the first row, made no second delivery attempt because count was already one, and delivered nothing after recovery. At the shipped cap of three, three transient failures black out the rest of the session.

Smallest fix: make delivery a retryable durable state for the same signal row/code, using an outbox or equivalent delivery-status record. Retry pending delivery before allocating a new ordinal, and define the cap over successfully delivered signals rather than treating an unattempted recovery as a new signal.

### 6. MINOR — the reachability guards manufacture evidence that the live ledger does not produce

Classification: **PRIOR, not fixed as a live-path proof**. The phase gate already warned that a zero-emission session exercises none of the delivery defects, and the plan records the zero-crossing measurement. The synthetic threshold fixtures still cannot serve as an end-to-end live canary. This is minor because the immediate failure direction is no signal, not a wrong signal.

Citations: `tests/signals/test_episode_emission.py:57`, `tests/signals/test_episode_emission.py:62`, `tests/episodes/test_ledger.py:337`, `tests/episodes/test_ledger.py:343`; `tasks/signal-redesign-implementation-plan-2026-08-22.md:6820`, `tasks/signal-redesign-implementation-plan-2026-08-22.md:6900`, `tasks/signal-redesign-implementation-plan-2026-08-22.md:6923`.

What is wrong: the principal armed fixture crosses `0.60` by inserting six identical maximum-weight promotions at one timestamp, and the ledger predicate test uses seven copies of the same synthetic episode. These tests prove only that arithmetic constructed to equal the threshold emits. The plan's captured live run saw zero threshold crossings, with maximum conviction `0.467` across 292 evaluations. The tests do not pin that a realizable detector stream can reach the shipped predicate, nor do they exercise the live delivery seam at the value being armed.

Falsifiable failure scenario: arm at `0.60` on the observed episode mix. The process runs normally and fresh confirmations occur, but conviction never crosses the threshold; no live signal is persisted or delivered, so a broken database-to-phone seam can remain dark and undetected indefinitely. The synthetic fixtures remain green because they inject a state that the observed detector stream did not create.

Smallest fix: add a captured or detector-generated replay that reaches the intended predicate without duplicate hand-inserted contributions, or explicitly treat `0.60` as a shadow/no-emission setting and run a separate controlled end-to-end canary that proves persistence and phone delivery before unattended arming. Do not use the six-copy fixture as evidence that the live seam has been exercised.

## Checks completed and found correct

These conclusions are independent of the prior gates at this point.

- Session prefixes are correct at every configured boundary I probed. The scheduler uses fixed UTC starts and a fixed UTC+2 source date, not a DST-observing zone. Around 00:00Z, 07:00Z, 13:00Z, and 21:00Z on the 2026 US DST start and end dates and on 2026-08-27, each occurrence had exactly one stable source date. A Sydney occurrence retains the source date of its 21:00Z start through its 00:00Z end; the Asia occurrence then begins on the current source date. Relevant code: `src/booksmart/killzones/scheduler.py:18`, `src/booksmart/killzones/scheduler.py:124`, `src/booksmart/killzones/scheduler.py:169`; `src/booksmart/signals/signal_code.py:39`; `src/booksmart/signals/episode_emission.py:116`.
- The decay equation is correct at and on both sides of one half-life. With weight `0.1` and half-life 1,800 seconds, direct results were `0.050019257796` at 1,799 seconds, exactly `0.05` at 1,800, `0.049980749618` at 1,801, and `0.025` at 3,600. The exact boundary is not hidden by saturation. Relevant code: `src/booksmart/episodes/ledger.py:188`; tests: `tests/episodes/test_ledger.py:60`.
- The cap cannot be defeated by a normal restart: it is database-backed and the next ordinal derives from the persisted session count. Within one `EpisodeEmissionService`, the lock spans count and save, so concurrent callbacks do not both allocate the same ordinal. Relevant code: `src/booksmart/signals/episode_emission.py:217`; `src/booksmart/signals/repository.py:196`. This does not supply cross-process serialization, but the reviewed topology constructs one episode runner/emission service per product process; I found no second writer in that topology.
- The prefix query is product-scoped through the root product, so a GC roll shares its GC cap while ES/NQ cannot collide. The code prefix includes source date and session abbreviation; the separate product-root predicate supplies the product dimension. Together they isolate normal adjacent sessions and products. Relevant code: `src/booksmart/signals/repository.py:217`, `src/booksmart/signals/repository.py:226`; `src/booksmart/signals/product_scope.py:32`; `src/booksmart/signals/signal_code.py:44`.
- `strict=True` rethrows query errors. Although `bd_ready() == False` still returns zero, `save_signal()` then also returns zero and the service refuses delivery, so that branch fails closed instead of sending an unpersisted signal. Relevant code: `src/booksmart/signals/repository.py:49`, `src/booksmart/signals/repository.py:214`, `src/booksmart/signals/repository.py:231`; `src/booksmart/signals/episode_emission.py:231`.
- The pinned parser accepts the proposed GC block with `emission_enabled=True`, defaults `log_enabled=True`, `conviction_threshold=0.60`, and `max_per_session=3`. Unchanged ES and NQ templates retain `emission_enabled=False`; they do not become armed merely because the deployed code gains the schema. Relevant code: `src/booksmart/products/templates.py:232`, `src/booksmart/products/templates.py:282`, `src/booksmart/products/templates.py:406`.
- The Telegram header says `EPISODE`, not `SETUP`, and includes pattern, direction, conviction, timestamp, and optional level. It suppresses the storage-only `confidence="LOW"` field and explicitly says the item is a bias reading with no computed entry, stop, target, or live track record. That is a truthful safety boundary for a trader; inventing sizing data would be worse. Relevant code: `src/booksmart/telegram/formatters.py:525`, `src/booksmart/telegram/formatters.py:548`, `src/booksmart/telegram/formatters.py:571`, `src/booksmart/telegram/formatters.py:577`.
- The save-before-send ordering correctly prevents a signal from reaching Telegram when persistence fails. The defect in finding 5 is the missing recovery after a later delivery failure, not that ordering itself. Relevant code: `src/booksmart/signals/episode_emission.py:231`, `src/booksmart/signals/episode_emission.py:235`.

## Verification performed before prior-gate review

- Targeted ledger/emitter/config run: 103 tests passed; five `tmp_path` setup errors were caused by sandbox denial while pytest tried to create its base directory under the user temp path. No test assertion failed.
- Targeted runner/product-scope/Telegram run with cache disabled: 107 passed, 98 deselected.
- Direct boundary probes covered session dating, decay at 1,799/1,800/1,801 seconds, future confirmation, confirmation reuse, same-timestamp contradiction ordering, and delivery failure followed by recovery.
- Candidate-template parsing was tested in memory against the pinned parser, without touching the live-bound `config/` tree.
- No container was restarted, recreated, stopped, or changed.

## Prior-gate reconciliation

I opened `docs/signal-redesign-p7-phase.md` and `docs/signal-redesign-p7-codex-gate.md` only after the independent list above was durable. The following earlier findings are fixed at the reviewed SHA, and the fixes hold under this review:

- The prior concurrent-allocation blocker is fixed for the reviewed one-service-per-product topology. The service-owned lock now spans count through save (`src/booksmart/signals/episode_emission.py:217-234`), and the concurrent-arm test drives two tasks. The database still supplies no cross-process uniqueness, but I found no second writer in the reviewed topology.
- The prior contract-roll budget reset is fixed. Counting now passes the canonical product root, and the roll test shares the cap across GC contracts (`src/booksmart/signals/episode_emission.py:220-226`; `src/booksmart/signals/product_scope.py:32-55`).
- The prior lenient-count failure is fixed. This path passes `strict=True`, so a query exception propagates and prevents save and delivery (`src/booksmart/signals/episode_emission.py:226`; `src/booksmart/signals/repository.py:231-235`). The separate `bd_ready() == False` return remains fail-closed because save also returns zero and the service checks it.
- The prior Sydney split is fixed. `_session_date` now dates the logical occurrence from `session_start(at)`, and boundary probes confirmed one prefix on both sides of 22:00Z (`src/booksmart/signals/episode_emission.py:116-123`).
- Phase P7-1, restart-refilled in-memory budget, is fixed by deriving the ordinal and cap from persisted rows. Phase P7-2, delivery after a no-op save, is fixed by refusing to send on a falsy row id. Phase P7-3, missing structured confirmation join, is fixed by `confirming_episode_at`. Those fixes held in targeted tests and direct probes (`src/booksmart/signals/episode_emission.py:90`, `src/booksmart/signals/episode_emission.py:217-235`).
- Phase P7-4 and P7-5 were record/runbook defects. The pinned plan now says the flag is boot-cached, requires a restart, and verifies the running process from a post-restart `episodes.ledger_priors` line. Finding 2 is not a claim those corrections failed; it is the still-load-bearing deploy-before-live-edit prerequisite in the exact arming operation stated for tonight.
- Phase P7-7 is closed for the candidate because omitted `log_enabled` resolves to `True`. Phase P7-8 is closed: the current header includes the episode pattern, while the storage-only `LOW` tier remains suppressed. Both choices match the pinned implementation and formatter tests.

The earlier gates did not raise findings 1, 3, or 4. Findings 2, 5, and 6 are marked PRIOR above with the precise part that remains applicable.
