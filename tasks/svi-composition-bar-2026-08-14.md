# SVI composition bar: replace PRESSURE · SLOW with a 3-bucket buy/sell split

**Requested 2026-08-14.** Operator: *"i thought we retired pressure long ... we were discussing
replacing that metric with another bar? that bar is what I was saying would stats from the last
bucket, but now that bucket is the equivalent of roughly 5 minutes and we are considering a 15
minute horizon for analysis, I wanted the bar to show buy/sell composition over the last 3 buckets,
perhaps as a percentage?"*

## The premise correction this starts from

**`signed_pressure_long` is NOT retired.** `839e2df` deleted the DRIFT-hold branch in the
confirmation machine, which was that branch's only use of it. The statistic is still computed
(`tracker.py:158`), still published (`:252`), still persisted, and still has live consumers:

| site | what it does | live? |
| --- | --- | --- |
| `tracker.py:503` | `aligned = flat_short * long > 0`, gates the ABSORBING branch at `:512` | **yes, decision path** |
| `signals/trigger.py:127-132` | `abs(long) >= 0.25` extremes pool | yes, but measured inert on warm windows (D218: 0/93, 0/340, 0/212) |
| `ai/context_engine.py:294`, `ai/prompt_builder.py:923,936,1183` | LLM prompt text | yes |
| `telegram/formatters.py:479` | the "Pressure slow" row | yes |
| `websocket/serializers.py:167` | the wire, which feeds PRESSURE · SLOW on the panel | yes |

⚠️ **The docstring `839e2df` left at `tracker.py:330` says the deleted branch was "the last
decision-path consumer" of `signed_pressure_long`. That is wrong**, because of `:503`. Correcting
it is step 0 below.

**So this task removes the statistic from the PANEL, not from the system.** Retiring
`signed_pressure_long` itself is T10's open A/B/C/D ruling and stays open.

## What gets built

A gauge showing what share of the last **3 completed buckets'** volume was buying, as a percentage.
On today's sizes that is roughly 13 minutes on ES, 10 on NQ and 20 on gold, against the operator's
stated 15-minute analysis horizon. The spread is inherent to a volume clock and is the subject of
ledger 2.11; it is not a defect in this bar.

**Definition, one place only:** `sum(buy_volume) / sum(buy_volume + sell_volume)` over the last 3
CLOSED buckets. `None` when none has closed.

⚠️ **A claim written into five files during implementation was false and is corrected here.** It
said the sum-over-sum form made the statistic volume-weighted and therefore different from the mean
of the three buckets' buy shares. Measured with a probe over both a clean tape and an overflowing
one: `_close_bucket` trims overflow back to `bucket_volume`, so every closed bucket carries the same
volume, the two forms are the same number, and the whole statistic is exactly
`(1 + signed_pressure(3)) / 2`. So this is not a new KIND of statistic. What is new is the window,
which no published field carries (`short_window` is 10 on gold and the long one is 50), and the
render, which is a buy/sell percentage split rather than a signed number. That still answers the
request, and the backend field is still required, but the panel now shows one statistic on three
window lengths and should be read as a term structure.

**3 is a module constant, not config.** `tests/test_config_golden_snapshot.py` declares
`tests/fixtures/golden_config_gc.json` write-once and treats any diff as a stop-on-contradiction, so
a new `SVIConfig` field costs a deliberate gate break. It is also product-blind on purpose: 3
buckets is 3 buckets everywhere, and what that buys in minutes differs by product because the clock
is volume, which is the point of 2.11. If it needs tuning, that is a decision through the gate.

## Steps

0. **Correct the false docstring** at `tracker.py:330`. Name `:503` and `trigger.py:127` as the
   surviving consumers. → verify: `rg "last decision-path consumer" src/` returns nothing.
1. **`_composition_buy_pct()` on the tracker**, over the last 3 completed buckets, `None` at zero
   volume. → verify: red test asserting the 3-bucket ratio, which must differ from both the
   last-bucket ratio and the all-buckets ratio, so a wrong window cannot pass.
2. **Carry it**: `SVIUpdate` field (defaulted `None`), the tracker's two `get_current_state`
   branches, `serializers.py`, `svi_update_to_row_dict`, `normalize_svi_history`.
3. **Persist it**: nullable `Numeric(5,4)` on `SVIMetricModel` plus migration `0034`. Persisted
   rather than live-only because SVI already hydrates from history, so a live-only field would be
   the one blank gauge on an otherwise populated panel after a reload, which is the T17 defect.
4. **Frontend**: `compositionBuyPct` on `SviView`, parsed in `parseSvi`; in `SviBody` the
   PRESSURE · SLOW gauge is replaced by the composition gauge, moved to the **top** of the three so
   the order is monotone in window length (3, 10, EMA).

## Completion criteria, checked as a list and not narrated

- [x] `rg "last decision-path consumer" src/` is empty.
- [x] `PYTHONPATH=src python -m pytest tests -q` green: **5606 passed, 27 skipped, 0 failed**, which
      is the same count as before the change, so nothing was newly reddened. Re-run after the review
      fixes on the two touched files: 89 passed.
- [x] `python -m ruff check src scripts tests` clean.
- [x] `cd frontend && npx vitest run` green: **128 files, 1329 tests**, up from 1327 by the two tests
      the review asked for. `npx tsc --noEmit` exit 0, `npm run lint` exit 0,
      `npm run check:no-legacy-client` CLEAN.
- [x] Every new guard mutated, applied, killed, reverted, and the result reported per `pin-the-defect`.
      **Seven mutations, seven eventually killed, one only after a code fix.**
      First pass, four: `total == 0 -> None` **survived**, because the cold `get_current_state` branch
      hardcoded its own `None` and never called the method, so the guard was dead code and the test was
      scoring a literal. Fixed by having that branch call the method, giving the empty-window answer one
      definition; the mutation then died. The other three (window to 1 bucket, include the open bucket,
      sell half mirrors the buy half) died first time.
      Second pass, three, one per guard added for the review findings: independent rounding restored
      (killed by the ES half-percent test only), null label coerced to `B 0% · S 100%` (killed by the
      null test only), warm `get_current_state` branch returns a constant `0.5` (killed by the new
      third-bucket assertion only). Each mutation killed exactly one test, so no guard is riding on
      another's input.
- [x] `signed_pressure_long` still reaches `trigger.py`, the prompt, Telegram and the wire. Verified by
      grep after the change: `tracker.py:534` (still gates ABSORBING), `signals/trigger.py:127`,
      `ai/prompt_builder.py:923,936,1183`, `ai/context_engine.py:294`, `telegram/formatters.py:479`,
      `websocket/serializers.py:167`, `websocket/history_api.py:255`, both `ws_contract.json` lists,
      `events.ts:109` and `SviDetail.tsx:62`. Only the panel-body gauge and `SviView.pressLong` went.

## Review, and the five findings acted on

`opus-phase-reviewer` at xhigh, run in fresh context: **20 raw findings culled to 5 verified, 12
refuted, verdict fix-first, no escalation.** All five are fixed here.

1. ⚠️ **The "B% + S% always sums to 100" invariant was false, and the docstring asserting it was the
   defect.** Rounding the halves independently takes a `.5` upward on both, printing 101. Measured
   over every reachable reading rather than argued: **ES breaks on 78 of 12001**, worst case
   `60/12000` printing `B 1% · S 100%`; GC and NQ break on **zero**, because 1500 and 4500 admit no
   half-percent. So it was invisible on the two products with the smaller buckets. Fixed by rounding
   once and deriving the sell half, which makes the sum 100 by construction. The reviewer derived the
   same bug by hand and predicted 100 breakages from `b ≡ 60 (mod 120)`; the executed count is 78,
   because float representation rescues 22 of them. That gap is why the number in the docstring is
   the measured one.
2. **The null branch had no test**, and it is the branch every pre-0034 history row takes, which on a
   deploy into a closed market is the *first* thing the panel renders. Test added.
3. **A `get_current_state` assertion pinned nothing.** The warm branch carries the published value
   rather than recomputing it, so the assertion re-read the same object the line above had already
   checked. Confirmed by mutation: a constant `0.5` in that branch passed the old test. Fixed by
   asserting either side of a third bucket closing, and the comment claiming "recomputed" is gone.
4. **`SviView.pressLong` was orphaned by this change**, so it goes under "delete what you superseded"
   rather than under leave-pre-existing-dead-code-alone. Removed from the interface, the parser and
   the fixture; the wire field, contract entry and column all stay.
5. **`events.ts` kept the retracted "volume-weighted" wording**, the one place a frontend reader meets
   the field. Reworded to match the tracker.

Not acted on, deliberately: `KitchenSink.tsx:290` still demos a Gauge labelled `PRESSURE · SLOW`, but
it is a generic component showcase and not the SVI panel; `docs/frontend-spec/data-contracts.md` was
already stale before this change and `docs/` is gitignored. Both are mention-not-fix.

⚠️ **One open question the review raised and this task does not close.** A 3-bucket window straddles
the CME maintenance break more damagingly than the 50-bucket gauge it replaced: `on_feed_gap()` keeps
closed buckets and drops only the in-flight one, so after a break up to two thirds of the reading can
be pre-break volume, shown with no freshness annotation. `window_seconds` on the wire is the long
window's span, so no existing field can render a 3-bucket staleness. PRESSURE · FAST has the same
shape today, so this is raised rather than filed.

## Deployment hazard, stated before starting

Step 3 adds a column. **Migration 0034 must be applied WITH the image rebuild.** Code deployed
against an unmigrated database fails every `svi_metrics` INSERT, because `svi_update_to_row_dict`
would name a column that does not exist. This is the same shape as the mech sprint's migration 0028.
Steps 0, 1, 2 and 4 carry no such hazard on their own.
