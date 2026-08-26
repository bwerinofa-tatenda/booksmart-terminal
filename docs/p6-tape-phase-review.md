# P6 dashboard episode tape - adversarial phase review

```
STATUS: in progress
LAST UPDATED: F1, F2 and F3 written up in full below, each verified against the
code. The Python side is read end to end; the frontend store/sync half is read
end to end. Still open: the runner's two candidates, the vitest test pass, and
the trace-to-request axis.
CHECKED (clean so far):
  - src/booksmart/core/event_bus.py publish / publish_sync
  - src/booksmart/main.py:2644-2670 the episode_log_enabled gate
  - src/booksmart/websocket/serializers.py:1044-1082 serialize_episode
  - src/booksmart/websocket/server.py EVENT_TYPES / VALID_TOPICS /
    _HISTORY_TYPES / _buffer_message / _on_event / _topics_allow
  - src/booksmart/websocket/history_api.py normalizer, _DomainSpec entry,
    _WIRE_COLUMNS, _resolve_key, _load_rows
  - src/booksmart/core/models.py:265-302 EpisodeLogModel
  - alembic/versions/0040_pattern_episodes.py index set
  - frontend: tapeFilter.ts, useOrderflowHistory.ts, ws/topics.ts,
    store/eventFilters.ts, services/settingsSync.ts
CONFIRMED: F1 (blocker, settingsSync defeats the persisted-filter migration),
F2 (major, the AST no-emission guard has a publish_sync blind spot),
F3 (major, "EPISODE" in VALID_TOPICS is pinned by nothing).
OUTSTANDING: (a) _broadcast is NOT gated on runtime_flags.SEEDING_ACTIVE while
record_episode is; (b) a record_episode failure costs the broadcast for that
event and every later event in the same _record list. Then the vitest suites
(tapeEvent, tapeFilter, eventFilters) for surviving guards, then
trace-to-request against workspace-plan 5.5.
```

## Environment limitation, recorded up front

The `Bash` tool returns empty output for every command in this session,
including `echo test`, re-tested twice hours apart. The phase's own progress
block records the same host defect
(`tasks/signal-redesign-implementation-plan-2026-08-22.md:2957-2964`), so it is
the host and not this agent. Consequences, and they bound what this review is
worth:

- I cannot run `git show <sha>`, so I review the **working tree** state rather
  than each of the sixteen commits individually. Anything I say about which
  commit introduced a line is inference from the plan's own record, not from a
  diff.
- I cannot run `python -m pytest`, `ruff`, `npm run typecheck` or `npx vitest
  run`. Every claim below is static reading. Where a mechanical gate would
  settle a question I say so and mark it unverified rather than guessing the
  outcome. **In particular, F3's "the suite stays green under this mutation" is
  reasoned from the three greps that locate every assertion on that symbol, not
  from an applied mutant.**
- The phase records that **none of the sixteen P6 commits are in the running
  image** (image stamped `2026-08-26T06:24:58Z` from `98c2488c`, before the
  first P6 commit at 08:27). So F1 below is a **pre-deploy** blocker: it has
  not happened in production, and it fires on the deploy that ships P6.

## Findings

### F1 [BLOCKER] `frontend/src/services/settingsSync.ts:136-144` - the server blob silently undoes the persisted-filter migration, so EPISODE ships dark

**What the phase built.** `store/eventFilters.ts` bumps
`EVENT_FILTERS_VERSION` to `2` (`:85`), passes the written-at version through to
`migrate` (`:143`), and unions the post-v1 kinds into any non-empty stored
selection (`:111-112`, `withKindsAddedAfterV1` at `:119-122`). Its own docstring
at `:91-95` states the exact failure this is for: *"a kind added after that blob
was written cannot appear in it ... Reading it as 'off' ships the new kind dark
for every existing operator, with the feature looking deployed and the tape
simply not showing it."* That is correct, was red-first, and the plan records
M8/M9/M10/M11 killed on it.

**What defeats it.** The same selection is also stored server-side inside the
`ui.v1` blob, and that path has neither a version nor a union:

```ts
if (isObject(blob.eventFilters)) {                                   // :136
  const cur = useEventFiltersStore.getState().byProduct;
  const next = { ...cur };
  for (const id of PRODUCT_IDS) {
    const v = blob.eventFilters[id];
    if (isObject(v)) next[id] = withEventFilterDefaults(v as Partial<ProductEventFilter>);
  }
  useEventFiltersStore.setState({ byProduct: next });                // :143
}
```

`withEventFilterDefaults` allowlists against `TAPE_KINDS`
(`eventFilters.ts:56-58`), so a stored six-kind array comes back as six kinds
with `EPISODE` dropped. `parseUiSettings` (`settingsSync.ts:99`) accepts the
blob because `UI_SETTINGS_VERSION` is still `1` (`types/settings.ts:49`); P6 did
not bump it.

**Concrete failure, in order.**

1. Any operator who ever changed *any* UI setting has an `eventFilters` map on
   the server, because `collectBlob()` writes the whole store unconditionally
   (`settingsSync.ts:90`) and seven stores share one dirty flag (`:246-253`). A
   theme change uploads the tape filter.
2. P6 deploys. On page load the persist middleware migrates localStorage v1 to
   v2 and unions `EPISODE` in. Correct, for about a second.
3. `providers.tsx:118-129` calls `sync.hydrate()` once the default product
   connects. `applyBlob` runs the block above, **server wins**, and the store
   goes back to six kinds.
4. That `setState` fires the store subscription at `:251`, which schedules a
   push; 1 s later `collectBlob()` uploads the six-kind map, and the persist
   middleware writes six kinds to localStorage **at version 2**.
5. The migration can now never fire again for that operator, on any machine.
   `EPISODE` is off permanently, the chip renders unselected, and the tape shows
   no episodes while the feature reads as deployed.

That is verbatim the sentence in the `eventFilters.ts` docstring, one layer up
from where the guard was installed.

**The tell that this is a gap and not a design choice** is nine lines below, at
`settingsSync.ts:152`: the sibling `collapse` slice *does* version-guard its
blob, `if (isObject(blob.collapse) && blob.collapseRev === COLLAPSE_REV)`, with
a comment explaining that a pre-rev blob carries a stale map and must be
ignored. Same problem, solved for `collapse`, not solved for `eventFilters`.

**Fix, cheapest first.** Carry the written-at version in the blob and route the
server value through `migrateEventFilters` rather than `withEventFilterDefaults`
- that is one call change plus one new field, and it reuses the union that is
already written and already mutation-gated. Bumping `UI_SETTINGS_VERSION` to `2`
also closes it but is a blunt instrument: `parseUiSettings` returns `null` for a
non-matching version, so it discards the operator's theme, chart settings,
overlays, peek and scale as collateral and raises a toast. Do not do that.

**Verification I could not run.** `npx vitest run
src/services/settingsSync.test.ts` would show whether any existing arm covers
this path; my grep found none asserting on `blob.eventFilters` against a post-v1
kind. One DB read would confirm the operator actually holds such a blob today
(`select value from ... where key='ui.v1'`), and I could not run it.

### F2 [MAJOR] `tests/episodes/test_episode_runner.py:444` - the "nothing leaves this layer" guard has a `publish_sync` blind spot, and P6 walked through it

The test is an AST sweep over the whole `booksmart.episodes` package:

```python
if isinstance(node, ast.Call)
and isinstance(node.func, ast.Attribute)
and node.func.attr in ("publish", "emit", "send_message", "send_photo")   # :444
```

P6 added `self._event_bus.publish_sync(event)` at `episodes/runner.py:604`.
`publish_sync` is not in that tuple, so the guard stayed green through the one
change in the project's history that was designed to make the episode layer
publish. Its docstring at `:434-436` still asserts the invariant as if it held:
*"The layer's defining property is that the only thing that leaves is the row,
and a property enforced by half a check is not enforced."* That sentence is now
false about its own check.

**Concrete failure.** A later phase - P7 is the named candidate, and it is the
emission path - adds `self._event_bus.publish_sync(SignalCreatedEvent(...))` or
any other event with a Telegram subscriber inside `booksmart/episodes/`. This
guard passes. The suite is green. An episode-layer change silently acquires a
live outbound emission, which is the exact class of change the guard exists to
stop and the exact class the STOP conditions treat as operator-gated.

Note the shape: the guard is not *wrong* about P6, because P6's publish is
intended and the phase argued for it. The defect is that the guard did not
**notice**. A check that fails to fire on the change it was written to catch has
told you nothing about the changes it did not see.

**Fix.** Add `"publish_sync"` to the tuple and add an explicit allowlist for the
one intended site, so the invariant reads "nothing leaves except the bus publish
in `_broadcast`" rather than being silently weakened. That keeps the guard
load-bearing for P7. As it stands the honest options are to fix the tuple or to
delete the docstring's claim; leaving both is the worst of the three.

### F3 [MAJOR] `src/booksmart/websocket/server.py:193` - `"EPISODE" in VALID_TOPICS` is pinned by nothing, and dropping it fails silently in the dangerous direction

This is the registry the dispatch asked me to look for. `EpisodeEvent` is
correctly present in all four places it must be: `EVENT_TYPES` (`:157`),
`@register(EpisodeEvent)` (`serializers.py:1065`), `_HISTORY_TYPES` (`:305`) and
`VALID_TOPICS` (`:193`). Three of those four are pinned. The fourth is not.

**The pin evidence.** `VALID_TOPICS` appears in exactly three test files
repo-wide:

| site | what it pins |
| --- | --- |
| `tests/websocket/test_subscriptions.py:150` | a hardcoded seven-name list from §4.3. `EPISODE` is not in it. |
| `tests/websocket/test_subscriptions.py:124` | `set(reply["valid_topics"]) == set(VALID_TOPICS)` - reads the same constant on both sides, so it is invariant under any membership change. |
| `tests/websocket/test_history_regime_transitions.py:307` | `"REGIME_TRANSITION" in VALID_TOPICS` |
| `tests/websocket/test_heat_stream.py:205` | `"HEAT_COLUMN" in VALID_TOPICS` |

The last two are the precedent: the two most recent topics each got their own
membership assertion, and the heatmap plan wrote it up as a named test
(`docs/heatmap-poc-plan.md:2427`, `test_heat_topic_is_registered`). P6 skipped
it. The phase's own mutation record for that step
(`tasks/signal-redesign-implementation-plan-2026-08-22.md:3030-3034`) lists nine
mutants over `serializers.py` and `server.py`, including two registry mutants -
M8 moves EPISODE to `_LATEST_ONLY_TYPES`, M9 deletes it from `EVENT_TYPES` -
and **no mutant on `VALID_TOPICS`**. So the "32 of 32 killed" figure is true of
the mutants that were run and overstates coverage of that file.

**Concrete failure.** Delete `server.py:193` (a merge, a refactor of the
frozenset, a rename). The suite stays green. At runtime, a client entering
`/{product}/orderflow` sends the section topic set, which includes `'EPISODE'`
(`frontend/src/services/ws/topics.ts:51`). `_handle_subscribe` rejects **the
whole request** on one unknown topic (`server.py:1398-1405`), so
`_client_topics` is never populated for that socket; `_topics_allow` then
returns `True` for every type because `topics is None` (`:925-927`). The client
receives every stream on the server - UOA, MARKET_BRIEF, COB_SNAPSHOT, all of
it - plus the full replay of every history buffer on reconnect
(`:1085-1094`). The tape still renders episodes correctly, so nothing looks
broken. This is not my inference: the comment at `server.py:194-200`, written
for `HEAT_COLUMN`, states this exact failure mode in those words, three lines
above the line that has no test.

**Fix.** One line, `assert "EPISODE" in VALID_TOPICS`, in the P6 server test
alongside the existing registry arms - matching what `test_heat_stream.py:205`
and `test_history_regime_transitions.py:307` already do. Better still, replace
the hardcoded seven-name list at `test_subscriptions.py:141-149` with an
iteration over the contract's event types, which would have caught this and
every future one; that is a larger change and belongs to whoever owns that test,
not to P6.

## Verified clean (do not re-derive on a resume)

**The `EVENT_TYPES` claim holds.** `server.py:484-487` (`_install_subscriptions`)
is the only place a serializer subscription is installed, and it iterates
`EVENT_TYPES` alone. `EpisodeEvent` is at `server.py:157`. Deleting it means
`_on_event` never runs for an episode, so nothing is buffered and nothing is
broadcast, while every shape assertion still passes. The plan's M9 finding is
real and its resolution (`240d8f83`, the replay-ring arm) does kill it.

**The `_buffer_message` claim holds.** `server.py:709-716`: an event type in
neither `_LATEST_ONLY_TYPES` nor `_history_buffers` falls to a bare `return`.
No log, no raise. `"EPISODE": 50` is registered at `server.py:305`, and
`_history_buffers` is built from `_HISTORY_TYPES` at `server.py:439-441`, so the
ring exists.

**Three of the four registries are populated and correct.** `_LATEST_ONLY_TYPES`,
`_HOT_EVENT_TYPES` and `_PERSIST_EXCLUDED_TYPES` are all correctly *not*
carrying EPISODE. See F3 for the fourth.

**The `keying="futures"` zero-row claim holds.** `history_api.py:1437-1457`:
with no explicit instrument, `futures` keying resolves through
`resolve_front_month_instrument`, which returns the resolved contract form, and
`_load_rows:1512-1513` then compares with `==`. The runner stamps
`instrument=active_symbol` (`main.py:2648`), the bare contract, so the equality
never matches. `keying="optional"` plus `product_stamped=True` produces
`f"{root}%"` at `:1429` and a `LIKE` at `:1511`, which does match. The phase's
choice is right.

**`resolved_at` genuinely carries no index.**
`alembic/versions/0040_pattern_episodes.py:73-80` creates exactly
`ix_pattern_episodes_opened_at` and
`ix_pattern_episodes_lookup (instrument, episode_type, opened_at)`;
`core/models.py:287` declares `resolved_at` with no `index=True`. Judgement
below under Minor, once written.

**The `ts`-not-`resolved_at` naming is load-bearing on BOTH sides and is
correct.** `EPOCH_FIELDS = ['ts','timestamp']` is defined identically in
`frontend/src/services/ws/protocol.ts:89` (live frames) and
`frontend/src/lib/historyRow.ts` (history rows). The serializer ships
`"ts"` (`serializers.py:1069`) and the history normalizer ships `"ts"`
(`history_api.py:~667`), so both paths get the ISO-to-epoch coercion. The
cursor declaration at `useOrderflowHistory.ts:58` is `'ts'` with a comment
saying why, and it matches. A rename to `resolved_at` on either side breaks the
coercion silently, and the plan's M4 (live) and M1 (history) both pin it.

**`ws_contract.json` and its two mirrors agree.** `frontend/contract/ws_contract.json:34`
(live `EPISODE`) and `:66` (history `pattern_episodes`) carry identical key
lists; `types/events.ts:54` and `types/history.ts:58` carry the type. The two
`toHaveLength(29)` counts the phase flagged as an open item are closed - both
read `30` at `frontend/src/services/mock/fixtures/contract.test.ts:29` and
`:34` - and the stale "exact 28 keys" comment in `types/history.ts:10-16` has
been replaced.

**The side-alias fix does not change any other tape kind.**
`tapeFilter.ts:31-38`: the alias table is consulted only after `ev.side` is
uppercased, and its two keys are `LONG` and `SHORT`. No other tape kind emits
either token - the six pre-P6 kinds emit `BUY`/`SELL`/`null` - so for every one
of them `SIDE_ALIASES[raw]` is `undefined` and the `??` falls through to the
previous behaviour exactly. The `null` early return at `:35` is unchanged, so
side-less kinds still always pass.

## Refuted (raw candidates that did not survive)

- **`SIDE_ALIASES` prototype-chain lookup.** I expected `SIDE_ALIASES[raw]` to
  return a function for `ev.side === 'constructor'` or `'toString'`, making a
  junk side pass the wrong chip. Refuted: the object literal's inherited keys
  are all lowercase-ish and `raw` is uppercased first, so `CONSTRUCTOR` and
  `TOSTRING` miss the prototype. No reachable input.
- **A broken history cursor.** I expected `nextHistoryCursor(rawRows[0], 'ts')`
  to page on a field the episode rows do not carry. Refuted: the server renames
  `resolved_at` to `ts` in the normalizer, so the rows do carry it, and the
  declaration at `useOrderflowHistory.ts:58` matches with an explicit comment.
- **The two contract-count open items.** Both already closed in the tree.
