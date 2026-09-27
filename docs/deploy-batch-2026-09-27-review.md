# Deploy batch 2026-09-27 review (rows 1, 2, 7)

```
STATUS: complete
LAST UPDATED: 2026-09-27T00:12:18Z
TOOLS: Bash live (git rev-parse printed ede1fbe43975514910a55cfb28442e604f950b6b, re-checked at close)
RANGE: 0000d48b..ede1fbe4 in C:\Users\Tatenda Bwerinofa\Projects\booksmart-batch (branch batch-0927)
DONE: shell check; diff read; rows 1, 2, 7 reviewed against their plans; file-scoped pytest (165 passed) and vitest (112 passed); findings, answers, verdict written
NEXT: none; the caller adjudicates R7-1
```

Line citations resolve with `git show ede1fbe4:<path>`.

## Row 1 (D602, P1 and P2)

Read against `tasks/ledger-filing-2026-09-26.md` deliverables 1, 2, 4 and checks 1 to 4, 8.

- `ledger.py:99` flips the default to `True`; the comment is two lines. Matches Step 2.2.
- `load_episodes_config` (`src/booksmart/config.py:704-723`) has no env tier; `_pick(None, section, defaults, name)` returns the template value when not `None`, else the dataclass default.
- No template or profile sets the key: `Grep file_break_accept|fade_promoted_break_accept` over `config/` in both the batch and the main tree returned only the three `episodes:` headers (`gc-default.yaml:152`, `es-draft.yaml:184`, `nq-draft.yaml:192`), and those blocks carry only `emission_enabled: true`, `conviction_threshold` and `decay_half_life_s`. `git diff --stat ede1fbe4 -- config skills` from the main tree printed nothing, so the mounted payload equals the batch's.
- The test changes match Steps 2.1 and 2.3 exactly. The runner test at `tests/episodes/test_episode_runner.py:3234-3262` builds `LedgerConfig(conviction_threshold=0.04)` and leaves `file_break_accept` to the default, so reverting the `ledger.py:99` default kills it. That mutant is the session's M-table result; it was not re-applied here, per the no-mutation instruction (analytic at this review).
- P1's scripts match Steps 1.2 and 1.3 verbatim. `_fix_filing` and the `_fix` regimes are analysis-only (`scripts/`), unreachable from the product.

No finding on row 1.

## Row 2 (D594 BBO sampling, D592 shutdown order)

Read against `tasks/plan-bbo-sampling-2026-09-22.md` and `tasks/plan-shutdown-feed-order-2026-09-22.md`; step 5 of each is out of range.

**D594.**

- `config.py:468-469` adds `recorder_bbo_size_sample_ms: int = 0`. The redacted name grep of `.env.prod` for `BBO_SIZE_SAMPLE` returned nothing, and no compose file names it, so production runs at 0.
- In `recorder/capture.py`, at 0 `_sample_bbo_row` is bypassed and `_emit_bbo_row` runs exactly as the old inline path did: same row, same queue. `flush_pending_bbo()` with an empty `_pending_bbo` is a no-op. With the setting unset the change is inert.
- With it set, a price change is emitted at once and the last size-only row per instrument is held per bucket, flushed on the next bucket or on `disconnect()`. `disconnect()` calls `flush_pending_bbo()` after `flush_pending_mbp()`, and `main.py:6746-6753` runs `capture_recorder.disconnect()` before `_stop_writer`, so pending rows are not lost at shutdown.
- No migration, retention or compression change for `bbo_quotes` (retention is still reconciled from `retention_bbo_days`, `main.py:1198`).
- The 7 new tests in `tests/test_recorder.py` and the wiring test in `tests/heatmap/test_store_wiring.py` assert through emitted rows and the queue depth, not through `_pending_bbo`. The disabled-path test (0 emits every row) fails if the default flips or the bypass is removed (analytic).

**D592.**

- `main.py:2005-2035` adds `_disconnect_feed_stack` and `_shutdown_market_feeds`: options feed, then UOA tap, then the futures feed's drain, each step in its own `try`. The market-close path (`main.py:6135`) and process shutdown both use it.
- No hang: `NatsOptionsFeed.disconnect` (`nats_options_feed.py:327-356`, `691-763`) publishes the unsubscribe commands and drops its subscriptions. It issues no request/reply, so nothing waits on a down bridge.
- No new raise: every step is wrapped; a failing `feed.disconnect` is logged and shutdown continues to `bot.stop` and the Postgres close. Before this change it aborted the rest of the teardown, so this is strictly better.
- Refuted suspicion: the helper imports `NatsOptionsFeed` locally without the `None` guard that `options/feeds/__init__.py:9-12` allows for. That `None` is reachable only on an `ImportError` of nats-py or msgpack, both hard dependencies in `pyproject.toml:34-35`, and the rest of `main.py` would already have failed to import. Not a hazard.
- `tests/test_shutdown_feed_order.py` asserts the commands published to a fake bus, in order: the seam the bridge observes. Swapping the order in the helper fails it (analytic).

No finding on row 2.

## Row 7 (panel-unblind)

Read against `tasks/panel-unblind-2026-09-22.md`.

- `fusion.py:229-243`: `stale = svi is not None and svi.failure_class == "stale_clock"`; the collapsed flow result carries `agreement="STALE_CLOCK" if stale else "WARMING"` (`:241`) and logs the case. The docstring enumeration at `fusion.py:128` is updated.
- `signals/repository.py:680` bumps `_FLOW_DOCTRINE` to 3; it is written into the stored `flow_vote` JSON (`:719`) and read by nothing in `src`, `scripts` or `frontend/src`.
- `signals/repository.py:1105-1152` adds `degraded_by_failure_class`, consumed only by `monitoring/specialist_findings_digest.py:75-78`.
- `mech_dimensions.py:306-307` logs `panel.delta_tie` when the sign list is non-empty; it changes no return value.
- No mechanical rule branches on `agreement == "WARMING"` (grep over `src`), so splitting STALE_CLOCK out changes no vote, emission or sizing.
- Frontend: agreement is rendered as a plain string (`FusionStrip.tsx:95`, `PanelNow.tsx:90`, `CycleTimeline.tsx:72-73`); `frontend/contract/` doesn't enumerate agreement values (Grep for `WARMING"|INTERNAL_DISAGREE|"doctrine"`: no match); `services/mock/history.ts:211` adds the value to the mock list. The four touched vitest files pass (112 tests, run from `frontend/`).
- Tests in `test_fusion_flow_collapse.py`, `test_mech_dimensions_cumulative_delta.py` and `test_specialist_digest.py` assert on the returned agreement, the log record and the digest counts, in-process against the code they name.

Finding R7-1 below.

## Findings

One minor finding. No blocker, no major.

### R7-1 (minor): STALE_CLOCK now reaches the brain prompt and the trader narrative, and the plan's reader census did not list either

- **Where:** `src/booksmart/ai/specialists/fusion.py:445`, where `render_panel_block` writes `agreement="%s"` into the brain prompt's `<flow_vote>` element (called from `orchestrator.py:2753` and `:3083`); and `src/booksmart/ai/narrative.py:65`, `("flow_agreement", ("flow_agreement",))`, a placeholder bound through `_render`, so the raw value can reach trader-facing prose.
- **Scenario:** when SVI's clock is stale, the LLM reads `agreement="STALE_CLOCK"` where it used to read `WARMING`, and a narrative that uses `[[flow_agreement]]` prints `STALE_CLOCK` to the trader. No skill explains the token: `git grep -i 'warming\|stale_clock' ede1fbe4 -- skills` hits only prose about SVI warm-up (for example `skills/es/trader_expert.md:63-64, 81`), never the agreement value. It can't change a mechanical vote, so the cost is interpretive: an unexplained token for the brain, a code word for the trader.
- **Fix:** the wording is text a human or an LLM reads, so it is the operator's call. Option (a): one line beside the WARMING_UP rule in each product's `trader_expert.md`, for example: "`agreement="STALE_CLOCK"`: SVI's clock is stale; Flow does not vote, the same as warming." It is additive, so it's safe against both the deployed image and the new one, and it takes effect at the next process start. Option (b): map the token to a readable phrase where `narrative.py` binds `flow_agreement`.
- **Red test:** for (b), in `tests/ai/`, render a narrative with `flow_agreement="STALE_CLOCK"` and assert the output doesn't contain the literal `STALE_CLOCK`. Option (a) is prompt copy with no behaviour to pin.

### Observations, not findings

- Nothing loads the three real templates and asserts the resolved `file_break_accept`, and `tests/fixtures/golden_config_gc.json` carries no `episodes` key. A later template edit that sets it would not be caught. Pre-existing coverage gap; the plan's anti-goal forbids touching `config/`.
- `_shared_nc = None` after the feed-stack disconnect isn't pinned by a test. It's moved code, not new behaviour.
- `panel.delta_tie` logs on the mechanical classification in every `brief_mode`. The default is `mech` (`config.py:328`), so this is log volume only, a matter of taste.

## Checked and found sound

- HEAD `ede1fbe43975514910a55cfb28442e604f950b6b`; batch worktree clean at close (`git status --short | wc -l` printed 0).
- File-scoped pytest over `test_recorder.py`, `test_shutdown_feed_order.py`, `heatmap/test_store_wiring.py`, `ai/test_fusion_flow_collapse.py`, `ai/test_mech_dimensions_cumulative_delta.py`, `ai/test_specialist_digest.py`: `165 passed in 17.36s`.
- Four touched vitest files: 112 passed.
- Row 1 test edits match plan Steps 2.1 and 2.3.
- D594 inert at 0; its env var is absent from `.env.prod` (names only) and compose.
- D592 teardown: no request/reply, every step wrapped, pending BBO flushed before the writer stops, the `None` guard refuted as a hazard.
- Row 7: no reader of the doctrine field, no rule on `WARMING`, frontend and WS contract string-agnostic, the digest key has one consumer.
- `git diff --stat ede1fbe4 -- config skills` from the main tree: empty.

## Answers to the five questions

**1. `file_break_accept` per product.** GC, ES and NQ all run with `file_break_accept=True` and `fade_promoted_break_accept=True`. `load_episodes_config` (`config.py:704-723`) resolves the template value, then the dataclass default, with no env tier. None of `gc-default.yaml`, `es-draft.yaml` or `nq-draft.yaml` sets either key in its `episodes:` block, no profile sets them, and the dataclass default is now `True` (`ledger.py:99`). BREAK_ACCEPT filing is on and the D565 fade stays on for all three products, which is option (a) of D602.

**2. D594 with the setting unset.** Safe and inert. `recorder_bbo_size_sample_ms` defaults to 0, no `.env.prod` key or compose entry sets it, and at 0 every BBO row takes the old emit path unchanged. The new flush in `disconnect()` has nothing pending. There's no schema, retention or compression change.

**3. D592 shutdown.** No hang: the options-feed disconnect only publishes commands and unsubscribes, with no request/reply that could wait on a down bridge. No new raise: each step of `_shutdown_market_feeds` is wrapped, so a failing disconnect now logs and continues to `bot.stop` and the Postgres close, where before it aborted the rest. No skipped teardown: shutdown now also disconnects the UOA tap, which it previously skipped, and the recorder's pending BBO rows flush before `_stop_writer`. The dropped `None` guard is unreachable because nats-py and msgpack are hard dependencies.

**4. Row 7 downstream.** Nothing breaks. Doctrine 3 is written and read by nothing; no mechanical rule branches on `WARMING`, so STALE_CLOCK changes no vote or emission; the frontend and the WS contract treat agreement as an opaque string; and `degraded_by_failure_class` is consumed only by the digest. The one effect outside the plan's census is textual: the brain prompt and the narrative `[[flow_agreement]]` placeholder now carry `STALE_CLOCK` (R7-1, minor).

**5. Mounted `config/` and `skills/`.** No ordering hazard. The range touches neither directory (`git diff --stat ede1fbe4 -- config skills` from the main tree is empty). It adds no template or profile key (`EpisodesTemplate.file_break_accept` already existed), adds no delivery category, and the new Settings field has a default. The deployed image and the new image both run against the mounted payload as it stands.

## Verdict

**SHIP.** One minor finding (R7-1), no major, no blocker. R7-1 is prompt and narrative wording, which is the operator's call, and it can follow the deploy as an additive `skills/` edit.
