# Bias surface L1/L2—adversarial phase review

```
STATUS: complete
LAST UPDATED: final pass. B1's reconnect half REFUTED against store/signals.ts
              mergeById (union, not replace); the cold-load half stands and is
              re-verified line-exact against the tree as it moved to fd23f9d0.
              All seven findings, two minors and eleven cleared hypotheses on disk.
CHECKED: plan sections 1-8; episode_emission.py whole; serializers.py:380-580;
         signals/repository.py:100-370; signal_code.py; websocket/server.py
         EVENT_TYPES, _on_event, _broadcast, broadcast_payload, _HISTORY_TYPES,
         _LATEST_ONLY_TYPES, _PERSIST_EXCLUDED_TYPES; main.py:3425-3452;
         store/signals.ts whole incl. mergeById/loadInitial/LIST_CAP;
         features/intel/signalCard.ts whole; SignalBoard.tsx whole (re-read at
         fd23f9d0); IntelPage.tsx whole (re-read at fd23f9d0); useSignalFeed.ts
         whole (re-read at fd23f9d0); useSignalRange.ts whole;
         chart/useOverlayData.ts:355-390; chart/OverlayPopover.tsx:370-415;
         chart/overlays/pins.ts:1-45; store/overlaySettings.ts:96-165, :196-296,
         :298-355; services/ws/protocol.ts:80-125;
         tests/websocket/test_signal_bias_keys.py whole;
         tests/websocket/test_history_signal_attempts.py:355-413;
         tests/signals/test_episode_emission.py (index + fan_out block);
         SignalBoard.bias.test.tsx whole; tasks/intel-signal-date-filter.md:52-81;
         tasks/signal-redesign-implementation-plan-2026-08-22.md:8200-8289.
         CLEAN, nothing found: overlaySettings bias plumbing and the no-REV-bump
         rule; setGear's shallow merge; isoToEpochSeconds on a zoned confirming_at;
         _signal_status for non-emission rows; the SignalGenerated subscriber set;
         broadcast_payload's parity with _on_event; parseSignalCard's null returns;
         derivedStatus's empty-targets guard; useSignalRange's EP handling; sideOf
         on an emission; mergeById's union semantics; DecisionPanel/PlacementSection.
CONFIRMED: nothing is CONFIRMED in the caller's sense. Bash never ran. Every
           finding is ANALYTIC. See the proof-of-execution block.
OUTSTANDING: nothing I planned to check is unchecked. What remains undone is
             everything MECHANICAL: pytest, ruff, tsc -b, vitest, the mutation
             pass, and `git show` on the pre-merge blob. None of it was runnable.
CALLER:      the mechanical half WAS run in the main thread, and its record is
             the "Caller's stage 3 verification" section at the end of this
             file. Open questions 1 and 3 are both settled by command, B3 by
             applying the named mutant, and one new finding (B4) is added that
             needed a DB read. Read that section together with any finding here.
```

## PROOF OF EXECUTION—READ THIS FIRST

**MY BASH TOOL DID NOT EXECUTE ANYTHING. EVERY FINDING IN THIS REPORT IS `ANALYTIC`.**

The caller asked me to run `git rev-parse HEAD` and paste the result as proof of execution. I did.
It returned nothing. Four separate probes, all "Bash completed with no output" at reported success:

1. `git rev-parse HEAD && git status --porcelain` -> empty
2. `echo "BASH_ALIVE_PROBE"` -> empty
3. `git rev-parse HEAD > <scratchpad>/probe1.txt` -> empty, **and the file was never created**
   (checked with the `Read` tool: "File does not exist"). That is the discriminator: the shell is
   not running, it is not merely that stdout is being swallowed.
4. `pwd; whoami; date` -> empty

So: **no pytest, no ruff, no `npx tsc -b`, no `npx vitest run`, no `git show`, no `git diff`, no
mutation pass, no DB read.** Nothing here is CONFIRMED. Every item is labelled `ANALYTIC`.

`Read`, `Grep` and `Glob` all work. They are the whole instrument set behind this review.

### Consequence for citations, and a revision warning

I could not run `git show a3beea00:<path>`, so **every citation is against the WORKING COPY**, not
against `a3beea00`. I read the git plumbing as text to bound the risk:

- `.git/HEAD` -> `ref: refs/heads/main`
- `.git/refs/heads/main`, read early in the run -> `6eaf91eb988f4f8a7a964805397ae758056b5f7e`
- `.git/logs/HEAD:3214-3221` -> the reflog tail
- `.git/refs/heads/main`, **re-read at the end of the run** -> `fd23f9d07622f8ccabf767f1b7854ecca0aa3ffa`

**The working tree is NOT at `a3beea00`, and it moved twice while I was reading it.** After
`a3beea00` the reflog shows `12dc94ab` feat(heatmap) mount the engine, `50c52314` tasks(bias) close
L2, `e3b18c97` tasks(mh), `ca919278` feat(chart) heatmap behind the candles, `606cd8da` fix(chart)
place the card off the mark's drawn edge, `6eaf91eb` test(chart) right-click clear, then `963aa23a`
tasks(bias) log the stage 3 review dispatch, then at least one more to `fd23f9d0`.

**Mitigation, and it is the reason I still stand behind the two top findings.** After the tree
moved I re-read the load-bearing files end to end and confirmed the citations are **line-exact**:
`SignalBoard.tsx:351`, `:358-359`, `:369`, `:378`, `:390`, `:393`, `:404`, `:420-426`;
`useSignalFeed.ts:55-59`, `:78`, `:83`; `IntelPage.tsx:66-72`, `:74-82`. None of the peer's commit
subjects names a file under review, and the re-read found no drift in any of them.

**Everywhere else, re-resolve the line number against the quoted identifier.** I have quoted the
load-bearing code text at every finding for exactly this reason.

### One tool artifact, so nobody re-reports it

`Grep`'s content output sometimes renders a forward slash as a backslash. It showed
`server.py:1045` as `"Error serializing\broadcasting event"`, `overlaySettings.ts:139` as
`\** Current default-on...`, and `OverlayPopover.tsx:405` as `{\* Same key...`. `Read` on all three
shows a normal `/`. **Those are not defects in the source.** If you see a stray backslash in a grep
result quoted here, `Read` the line.

---

## Verdict

**fix-first**, and I recommend the caller **escalate the close to `opus-reviewer` at max** regardless
of what is fixed. Two structural reasons, neither of them a judgement about the code: this is the
live emission path with GC, ES and NQ armed and delivering to a live Telegram thread today, and **I
could run no mechanical gate at all.** The plan's own §8 verification list—pytest, ruff, `tsc -b`,
`vitest`, and the mutation pass—is entirely unexecuted by me. A review that could not run a single
test is not a sufficient final gate for a live path, however carefully it read.

**Cull: 18 raw -> 7 verified + 2 minors -> 11 refuted or cleared.**

The refuted set is written out in full below, with the line that settles each, because six of them
are the caller's own numbered questions and **one of them is half of my own top finding**, refuted
against `mergeById` after I had already written it up. A cleared hypothesis is worth as much as a
finding here.

**The one-line summary.** The diff itself is careful and mostly correct; the two backend questions
the caller was most worried about (the tuple merge and the status rename) come back clean. What the
work missed is on the **frontend list plane**, and the worst of it is not in the diff at all: on a
cold load the board can fetch **only** emissions, and L2 shipped a hidden-by-default group with two
counters that still count what it hides.

---

## Findings, ranked by consequence

### [blocker] B1—on a COLD LOAD the board fetches only the emission session, so every AI signal and every chart pin is missing until the next live frame

`ANALYTIC`. **Not introduced by this diff—root-caused to D460, dated below. It is still the
state the operator will judge L2 in, and it is live now.**

**Anchors:** `frontend/src/features/intel/useSignalFeed.ts:55-59` (re-verified line-exact at
`fd23f9d0`); `src/booksmart/signals/repository.py:254-256`, `:284`, `:291-305`, `:326`.

```ts
// useSignalFeed.ts:55-59
const sessionsReply = await ds.request(product, 'list_signal_sessions', { limit: SESSION_LIMIT });
if (aborted || !isArray(sessionsReply) || sessionsReply.length === 0) return;
const first = sessionsReply[0];
const session = isObject(first) ? str(first.session) : null;
if (session === null) return;
```

`useSignalFeed` loads exactly **one** session: `sessionsReply[0]`.
`tasks/intel-signal-date-filter.md:61-62` says so independently—*"The SignalBoard can only show
one killzone of one day: `useSignalFeed.ts:55-78` reads `sessionsReply[0]` and stops"*—and
decision 4 of that document (`:77-79`) records that `useSignalFeed.ts` was deliberately left
untouched by the RangePicker work. The behaviour is current, not something a later change fixed.

That was safe while every signal code shared one session key per killzone. It stopped being safe
when D460 gave emissions their own key:

```python
# repository.py:254-256
_SESSION_PREFIX_RE = re.compile(
    rf"^((?:{re.escape(EPISODE_CODE_PREFIX)})?\d{{6}}(?:ASIA|SYD|LON|NY|OFF))\d+$"
)
```

The `EP` is **inside** the capture group, so an emission's session key is `EP280826NY`, parallel to
the AI `280826NY`. `list_signal_sessions` builds an insertion-ordered dict over rows sorted
`generated_at DESC` (`:284`, `:291-305`) and returns `list(sessions.values())[:limit]`. Python dicts
preserve insertion order, so **`sessions.values()[0]` is the group of the single newest row for that
product**—and an emission arms *after* the signals it summarises, so it is very often that row.

**Concrete failure, with inputs.** GC's New York killzone. The orchestrator emits `280826NY1` at
14:10Z. The bias ledger arms at 15:40Z and writes `EP280826NY1`. A trader **opens the dashboard or
hits browser refresh** at 15:45Z.

1. `list_signal_sessions` returns `[{session: 'EP280826NY', …}, {session: '280826NY', …}]`.
2. `useSignalFeed` takes `[0]` -> `'EP280826NY'`.
3. `list_signals { session: 'EP280826NY' }` -> `signal_code LIKE 'EP280826NY%'` (`:326`) -> the
   emission rows only.
4. `loadInitial(product, cards)` seeds a store that is **empty on a cold load**, so the union at
   `store/signals.ts:130-135` merges emissions with nothing.

**What breaks.** With `pinsGear.bias` at its default `false` (`overlaySettings.ts:165`),
`SignalBoard` renders zero rows across all three visible columns while its header badge reads a
non-zero count (B2). The AI signal is not late, it is **absent** until a fresh `SIGNAL_CREATED`
arrives—which, for a signal already generated 95 minutes ago, is never. **And the same store feeds
the chart**: `useOverlayData.ts:370` iterates `getSignalsFor(product)`, so the chart's signal pins
are missing too. Two surfaces, one silent cause.

⚠️ **REFUTED sub-claim, and I had written it before I checked.** My first draft said a **socket
reconnect** was an equal trigger, on the reading that `onEachConnect` (`useSignalFeed.ts:83`)
re-fires `run()` and wipes the board. **That is wrong.** `loadInitial` routes through `mergeById`
(`store/signals.ts:130-135`), which is a **union**:

```ts
const byId = new Map<string, SignalCard>();
for (const s of existing) byId.set(s.signalId, s);
for (const s of incoming) byId.set(s.signalId, s); // incoming (authoritative reload) wins
```

and its docstring at `:128` states the intent outright: *"Existing cards absent from the reload are
kept (union)"*. So a mid-session reconnect keeps every AI signal already in the store, and a
product-switch-away-and-back does too, because `byProduct` is module-level and never cleared while
`IntelPage` remounts on `key`. `LIST_CAP` is 200 (`:72`), far above any session, so emissions cannot
crowd signals out either.

**The blast radius is therefore exactly the cold load**—first open of the day, browser refresh,
new tab. That is narrower than I first wrote and it is still the single most common way a trader
arrives at this board.

**Dating, settled.** `tasks/signal-redesign-implementation-plan-2026-08-22.md:8233-8243` is the
decision that shipped this regex, as "Reading A", explicitly preferred over "Reading B" (merge the
keys). Its recorded cost is:

> Cost: the selector grows a parallel `EP…` entry beside each `…` entry, so a trader sees two rows
> per killzone.

That analysis considered the **RANGE selector** and never considered `useSignalFeed`'s
`sessionsReply[0]`. So the mechanism predates `0e28287e` and **L1/L2 neither introduced nor worsened
it**. It is a pre-existing live defect surfaced by reviewing this work.

**Why it still blocks the L2 close.** §8.1's stop exists so the operator can judge whether the row
reads the way the artifact promised. This is the state in which they cannot: the board they open may
be showing them the wrong set entirely. And per this repo's standing rule, a bug found while doing a
task belongs to that task.

**Fix anchor.** `useSignalFeed.ts:57`. Select the newest **non-EP** session and the newest **EP**
session and load both, rather than `[0]`. The discriminator already exists as `EPISODE_CODE_PREFIX`
/ `not_episode_code_sql` (`signal_code.py:24`, `:27-33`); client-side the test is
`!key.startsWith('EP')`. **Do not filter EP out entirely**—that takes emissions back off the live
board and undoes L2. Red-first arm: a fake data source whose `list_signal_sessions` returns
`['EP280826NY', '280826NY']`, asserting the store ends up holding both cards **from an empty start**,
since the union hides the defect on any pre-populated store.

---

### [major] B2—L2's F14 split reached the columns and the strip but not the module badge or the empty-state gate

`ANALYTIC`. **Introduced by this diff**, in the sense that L2 made the split and applied it to two
of the four counters over the same list. Re-verified line-exact at `fd23f9d0`.

**Anchors:** `frontend/src/features/intel/SignalBoard.tsx:351`, `:358-359`, `:378`, `:404`.

```tsx
const signals = live ? stored : range.cards;                              // :351  unsplit
const bias = signals.filter((s) => s.episodeEmission);                    // :358
const lifecycle = signals.filter((s) => !s.episodeEmission);              // :359
…
badge={<Badge variant="neut" className="num">{signals.length}</Badge>}    // :378  unsplit
…
) : signals.length === 0 ? (                                              // :404  unsplit
```

L2 correctly split the three lifecycle columns (`:363-368`) and fixed `IntelPage`'s ACTIVE strip
(`IntelPage.tsx:66-72`). The `ModuleCard` badge at `:378` and the empty-state gate at `:404` still
read the **unsplit** list.

**Concrete failure, with inputs.** A product whose killzone produced two emissions and no AI signal.
That is the common case here, not an edge: the ledger arms up to 3 a killzone against an
orchestrator that vetoes most candidates, and the memory `no-llm-switchoff-unverified` records a
five-day window with zero signals across all three products.

- `signals.length === 2`, so the empty-state branch at `:404` does not fire.
- `bias.length === 2`, `lifecycle.length === 0`.
- `showBias = biasOn && bias.length > 0` is `false` at the default (`:369`), so the BIAS column is
  not rendered (`:421`).
- The board renders `ACTIVE · WAITING 0`, `HIT 0`, `INVALIDATED 0`—three empty columns—under a
  header badge reading **2**.

The trader sees "SIGNALS 2" with no signal anywhere and no empty-state text to explain it. That is
the same class of lie F14 names, at a site step 5 did not enumerate. F14's own wording—*"inflates
the strip's ACTIVE count. L2 fixes both"*—counts two sites; there are four.

**Interaction with B1**: B1 produces exactly the store contents that put B2 in its worst state.

**Fix anchor.** `:378` -> `lifecycle.length` (the BIAS count already has its own control at `:393`),
or `signals.length` when `biasOn` and `lifecycle.length` otherwise. `:404` needs the same treatment,
so a board holding only hidden emissions says "no signals yet" instead of rendering three empty
columns. One red arm covers both: seed `[emission()]` alone with bias off, assert the empty state
renders and the badge is `0`.

---

### [major] B3—"route on the key, never the status" is written down four times and pinned by nothing; the mutant survives the whole L2 suite

`ANALYTIC`. A `pin-the-defect` finding, and the one the L2 mutation pass could not have caught by
construction.

**The requirement.** Plan step 5(c) (`:504-506`): *"Branch on `card.episodeEmission`, never on
`status === 'EMISSION'` alone, so the guard survives a later status rename."* Restated at step 8
(`:528-529`), at H3 (`:614-616`), and in the store's own comment
(`frontend/src/store/signals.ts:53-56`).

**The code satisfies it.** Every routing site reads the key: `SignalBoard.tsx:162`, `:182`, `:195`,
`:358`, `:359`, and `IntelPage.tsx:69` (whose comment even says *"Routed on the key, never on the
status"*).

**Nothing pins it.** `episode_emission` appears in exactly **one** fixture in the whole frontend
tree—`SignalBoard.bias.test.tsx:34`—and that fixture also carries `status: 'EMISSION'` at `:32`:

```ts
function emission(extra: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    …
    status: 'EMISSION',
    …
    episode_emission: true,
```

Both discriminators agree on both fixtures (`signal()` at `:45-59` has `status: 'ACTIVE'` and no
`episode_emission`), so **no arm can distinguish them.**

**The surviving mutant, named.** Rewrite `SignalBoard.tsx:358-359` as

```ts
const bias = signals.filter((s) => s.status === 'EMISSION');
const lifecycle = signals.filter((s) => s.status !== 'EMISSION');
```

and every one of the eight arms in `SignalBoard.bias.test.tsx` still passes. The same holds for the
three card-level branches (`:162`, `:182`, `:195` -> `shownStatus === 'EMISSION'`) and for
`IntelPage.tsx:69` (-> `derivedStatus(s) === 'EMISSION'`), which the strip arm at `:157` would not
catch either.

**Why this is realistic rather than academic.** H2 (`:612-613`) already ruled that the project's
name for this concept is `BIAS_*` and not `EMISSION_*`, because `features/intel/decision.ts:20-22`
owns `EMISSION_FLOOR` / `EMISSION_TIER_*` for an unrelated scale. A later rename of the wire status
from `"EMISSION"` to `"BIAS"` at `serializers.py:534` is exactly the change the plan wrote this
guard to survive—and under a status-routed board, that rename silently puts every bias mark back
in the ACTIVE column as a tradeable signal, on three armed products, with a green suite.

**A second, smaller unpinned guard of the same shape.** `signalCard.ts:72-74` documents
*"`=== true` rather than key presence, because this one routes a card to a different surface and a
falsy value must not do that"*, and the only fixture sets `episode_emission: true`. Mutants
`'episode_emission' in raw` and `!!raw.episode_emission` both survive.

**Fix anchor.** One arm, one line of fixture, and it kills the primary mutant:

```ts
it('routes on the key, not the status, so a status rename cannot re-arm it', () => {
  showBias(true);
  seed([emission({ status: 'ACTIVE' })]);
  …assert the card is in BIAS and the ACTIVE column is empty
});
```

`status: 'ACTIVE'` on an emission is a realistic wire shape, not a contrivance:
`_signal_status` returns an explicit status first (`serializers.py:531-533`), and the Python suite
already builds its analogue at `test_signal_bias_keys.py:121`
(`_emission_payload() | {"status": "INVALIDATED"}`). A second arm with
`emission({ episode_emission: 'yes' })` asserting it lands in the lifecycle columns kills the
`signalCard.ts` pair.

---

### [major] M1—the WS leg can never report a failure, so `fan_out`'s re-raise is inert on the path it was built for

`ANALYTIC`. The half of the caller's question 5 that does not clear.

**Anchors:** `src/booksmart/websocket/server.py:1111-1120`; `src/booksmart/main.py:3432-3445`;
`src/booksmart/signals/episode_emission.py:205-214`.

```python
# server.py:1111-1120
try:
    message = json.dumps(payload)
    event_type = str(payload.get("eventType", ""))
    self._buffer_message(event_type, message)
    if self._clients:
        await self._broadcast(message, event_type=event_type)
except Exception:
    logger.exception("Error broadcasting payload: %s", payload.get("eventType"))
```

`broadcast_payload` **swallows every exception and never re-raises.** `_ws_deliver`
(`main.py:3432-3445`) awaits nothing after it, so once control reaches `broadcast_payload` the WS
leg is incapable of raising.

The plan justifies `fan_out`'s first-failure re-raise at step 3 (`:477-483`) as what keeps
`episodes.emission_delivery_failed` *"reachable and reports the leg that actually failed first"*.
For the **WS** leg that is not true. A serialization failure, a `json.dumps` on a non-serializable
value, a per-client enqueue error—all are logged inside the server as `Error broadcasting payload`
and reported to the emission service as **success**.

What can still raise in `_ws_deliver` is the frame construction *ahead* of the call:
`payload["id"]`, `payload["instrument"]`, `payload["signal_type"]` (`KeyError`) and
`datetime.fromisoformat(payload["timestamp"])` (`ValueError`). So the re-raise is load-bearing for a
malformed payload and inert for a delivery outage—the opposite of what the plan claims.

**Why it matters.** The operator's whole monitoring for this path is one log line. A dashboard that
silently stops receiving emissions produces `episodes.emission_saved` with no
`episodes.emission_delivery_failed`, so the log affirmatively says delivery succeeded.

**And the L1 mutation pass could not have caught it.** The plan records 4 of 4 mutants killed on
`fan_out`, all against `fan_out`'s own composition with recorder stubs
(`tests/signals/test_episode_emission.py:759-825`). None exercises the real `_ws_deliver`, because
`main.py` has no tests and the plan says so (`:478`). The green suite is evidence that `fan_out` is
correct. It is not evidence that the composition `fan_out` was built for reports anything.

**Fix anchor.** Either accept it and correct the plan's claim, or make the WS leg assert delivery —
`broadcast_payload` returning a bool, or a thin wrapper in `_ws_deliver` that re-raises. Given
"minimal blast radius", I lean to the smaller honest change: a one-line comment at `main.py:3432`
recording that the WS leg is best-effort by construction, and striking the WS half of the plan's
re-raise justification so the next reader does not inherit the wrong belief.

---

### [major] M2—`emission_delivery_failed` names no leg, and fires when Telegram succeeded

`ANALYTIC`. The other half of question 5.

**Anchors:** `src/booksmart/signals/episode_emission.py:205-214`, `:292-302`.

```python
async def deliver(payload: dict[str, Any]) -> None:
    first: Exception | None = None
    for leg in legs:
        try:
            await leg(payload)
        except Exception as exc:
            if first is None:
                first = exc
    if first is not None:
        raise first
```

`fan_out` discards **which** leg failed, and the service logs one event with no leg field
(`:297-302`). With two legs and one log line, `episodes.emission_delivery_failed` is ambiguous
across the states it can report—and per M1 the "WS failed" state is unreachable, so in practice
the event means "Telegram failed" while reading as "delivery failed". The docstring at `:199-202`
claims it *"reports the leg that actually failed first"*; the exception carries that and
`exc_info=True` puts a traceback in the log, but no structured key names it, and structlog event
keys are how this repo is meant to be queried.

**Concrete scenario.** Telegram rate-limits (the WP7 per-chat token bucket exists and can raise).
`bot.broadcast_signal` raises, `_ws_deliver` still runs and the dashboard **does** get the row, and
the log says `emission_delivery_failed`. An operator reading that concludes the emission was not
delivered. It was, to one of the two surfaces. M1 is the same error in the other direction.

**The caller's actual question—is there a double-Telegram risk? NO. Cleared.** `on_armed`
(`:292-302`) catches the re-raised exception and only logs. No retry, no re-publish. `EpisodeArmed`
has exactly one subscriber (`:241-242`), and `_ws_deliver` deliberately never publishes
`SignalGenerated` (`main.py:3433-3434`), so H1 holds. **And a re-emit could not duplicate a code
anyway**: `save_signal` runs before delivery (`:271`), so `count_signals_for_session` would return
`issued + 1` next time and `EpisodeEmitter.build` would mint a new code.

**Fix anchor.** `fan_out(*legs)` -> named legs, for example `fan_out(("telegram", bot.broadcast_signal),
("ws", _ws_deliver))`, with the name threaded into the raised exception or into a `leg=` field on
the service's log. One line each, and the existing four `fan_out` arms already cover the ordering
and re-raise semantics the change must preserve.

---

### [minor] M4—L2 ships a "Bias" checkbox in the CHART overlay popover that draws nothing on the chart

`ANALYTIC`. As-ratified in §4.5, but with a consequence §4.5 did not consider at the L2 stop point.

**Anchors:** `frontend/src/features/chart/OverlayPopover.tsx:405-411`;
`frontend/src/features/chart/overlays/pins.ts:40-44`.

```tsx
{/* Same key the signal list's own BIAS control writes: two controls, one switch. */}
<Check
  id="ping-bias"
  label="Bias"
  checked={s.pinsGear.bias}
  onChange={(v) => setGear(product, 'pinsGear', { bias: v })}
/>
```

```ts
const { absorption, sweeps, reactions, signals, gear } = getState();
if (gear.absorption) drawEventPins(dc, absorption, gear.sizeMode, 'absorption');
if (gear.sweeps)     drawEventPins(dc, sweeps, gear.sizeMode, 'sweep');
if (gear.reactions)  drawReactionPins(dc, reactions);
if (gear.signals)    drawSignalPins(dc, signals);
```

`pins.ts` reads no `gear.bias`, because the drawing is L3 step 10 (`:540-542`) and L3 is unwritten.
A grep for `bias` across `frontend/src/features/chart/` returns only `OverlayPopover.tsx` and four
`PinsGear` literals in `overlays/draw.test.ts`—nothing draws.

§4.5 asked for the popover checkbox at L2 (`:436-438`), and §3 says **"Stop after L2 and
reassess"** (`:283-285`) with L1+L2 deploying as one unit. Those two together put an inert control
on the live chart for however long the reassessment takes. §4.5 did anticipate the *related*
asymmetry—bias on in the list, `pins` master off, nothing on the chart (`:447-451`)—but that
argument turns on "the list is the primary surface for both", and it does not cover a chart control
that draws nothing **even with `pins` on**.

Small, but it is a control on a live dashboard that lies about what it does, and the design brief
for this surface is "the dashboard stops lying about what an emission is".

**Fix anchor.** Either hold the `OverlayPopover.tsx:406-411` block back to L3 step 10 where the draw
lands (`setGear` from `SignalBoard.tsx:390` already writes the key, so one control is enough for
L2), or ship it disabled with a title explaining it is list-only until the chart mark lands. This is
a design call with a visible product surface, so under the repo's own rule it is the operator's to
take rather than mine—I state the options and the tradeoff and stop.

---

### [minor] M5—`RANGE_CARD_CAP` and the truncation banner now spend budget on rows the default hides

`ANALYTIC`.

**Anchors:** `frontend/src/features/intel/useSignalRange.ts:29-30`, `:147`, `:149`;
`SignalBoard.tsx:412-416`.

`useSignalRange` walks every in-range session including the `EP*` ones (`SESSION_LIMIT = 400`,
`PER_SESSION_LIMIT = 200`), caps the `get_signal` fan-out at `RANGE_CARD_CAP = 120` newest-first,
and shows *"showing the newest 120—older signals in this range truncated"* when more existed.
Emissions are now part of that 120. With `pinsGear.bias` off—the default—a RANGE query over a
busy period returns fewer **visible** signals than before emissions existed, and can raise the
truncation banner over budget consumed by rows the trader cannot see.

Same root as B1 (EP rows are now first-class in every list path), much smaller consequence.

**Fix anchor.** I would leave the cap alone—the fetch has to happen for the BIAS control's count
to be honest—and only make the truncation banner count what the current `biasOn` renders.

---

### [minor] N1—the plan's STATUS block cites a §4.6 that does not exist

`ANALYTIC`. Plan-drift, not a code defect, but it is the record the next session reads, and the
caller's own task prompt inherited it ("read §4.5 and §4.6 in particular").

`tasks/bias-surface-plan-2026-08-28.md:34-36`:

```
derivedStatus is left untouched, per §4.6: every routing site
reads episodeEmission, so a later status rename cannot turn a
bias mark back into a tradeable signal.
```

**There is no §4.6.** The headings run 4.1 (`:297`), 4.2 (`:323`), 4.3 (`:361`), 4.4 (`:404`),
4.5 (`:421`), then `## 5. The steps` at `:455`. The justification is sound and the code honours it,
but note it is the same claim B3 shows is untested, so a pointer resolving to nothing is not the
only thing wrong with that line.

**Fix anchor.** Re-point at step 6 (`:515`, *"`derivedStatus` needs no change; leave it"*), which is
where the decision actually lives, or write the §4.6 the block promises.

---

## Cleared hypotheses—do not re-open these

All `ANALYTIC`. Each carries the line that settles it.

### Q1—does an emission with `entryPrice: null` reach the chart pin overlay? **NO. Cleared.**

`frontend/src/features/chart/useOverlayData.ts:368-378`:

```ts
const syncSignals = () => {
  const pins: SignalPinLive[] = [];
  for (const s of getSignalsFor(product)) {
    if (s.entryPrice === null || s.timestamp === null) continue;
```

`EpisodeEmission.to_signal` emits no `entry_price` key at all (`episode_emission.py:83-100`), so
`signal.get("entry_price")` is `None` on both wire paths (`serializers.py:421`, `:547`), and
`parseSignalCard` maps that through `finiteNumber` to `null` (`signalCard.ts:54`). The guard at
`:371` drops the card **before any coordinate is computed**. No NaN, no off-screen pin, no crash, no
pin at price 0. This is plan F6 and it holds.

**I enumerated every consumer, not only the two edited.** Non-test readers of `useSignalStore` /
`getSignalsFor`: `useSignalFeed.ts` (writer), `IntelPage.tsx:50`, `SignalBoard.tsx:349`,
`useOverlayData.ts:22`, `:370`, `:386`. Non-test subscribers to `SIGNAL_CREATED`:
`useSignalFeed.ts:93`; and `useGatedAttempts.ts:94`, which fires a soft refetch and reads **no field
of the frame**, so an emission causes one extra `list_signal_attempts` round trip—harmless, worth
knowing. `useSignalEvents.ts:82` is `SIGNAL_UPDATED` only, which an emission never produces.

**What L1 newly exposed is not the chart—it is the store and the counters over it**, which is B1
and B2.

### Q2—can an emission reach `HIT` or `INVALIDATED` through `derivedStatus`? **NO. The `[].every()` guard exists. Cleared.**

`frontend/src/store/signals.ts:109-122`:

```ts
function allTargetsHit(signal: SignalCard): boolean {
  return signal.targets.length > 0 && signal.targets.every((t) => t.hit);
}

export function derivedStatus(signal: SignalCard): SignalStatus {
  if (signal.status === 'INVALIDATED') return 'INVALIDATED';
  if (signal.status === 'HIT' || allTargetsHit(signal)) return 'HIT';
  return signal.status;
}
```

The `targets.length > 0 &&` at `:110` is exactly the guard the caller asked me to hunt for. The
JavaScript hazard is real and it is closed here. `applySignalUpdate`'s TARGET_HIT branch carries the
same guard independently at `:99`.

The INVALIDATED route needs `signal.status === 'INVALIDATED'`, written only by `applySignalUpdate`
(`:91-94`) on a `SIGNAL_UPDATED` frame matched **by id** (`:168`). An emission's id is `EP`-prefixed
(`signal_code.py:24`; `episode_emission.py:174-177`); the orchestrator is the only publisher of
`SignalUpdated`, and its lifecycle set comes from `load_active_signals`, which an emission cannot
enter because `to_signal` writes no `status`—the docstring at `episode_emission.py:77-82` says so
in as many words. So no `SIGNAL_UPDATED` can name an emission's id.

`derivedStatus` therefore returns `'EMISSION'` unchanged, and leaving `IntelPage`'s `lastOutcome`
alone (`IntelPage.tsx:74-82`) is correct: its filter admits only `HIT` and `INVALIDATED`.
**The claim survives falsification.** What does not survive is the *test* evidence for it—B3.

### Q3—were the two passthrough tuples identical before the merge? **NO, they differed by one key, and the merge is safe.**

I could not run `git show 0e28287e^:…`. The plan's own measured F5 (`:249`, read at `88ba4390`)
records the before state:

> history's is `("emission_decision", "declared_confidence", "placement_path", "episode_emission")`
> and live's is the first three only.

So merging to one `_PASSTHROUGH_KEYS` (`serializers.py:386-396`) **adds `episode_emission` to the
live path** and drops nothing from either. For a non-emission row that addition is inert: the only
writer of `episode_emission` anywhere in `src/` is `episode_emission.py:90`, which sets it `True` on
emissions only. A grep over `src/` returns exactly `serializers.py:390`, `:534`, `:575-576`,
`main.py:2420`, `:3429`, `telegram/formatters.py:537`, `episode_emission.py:90`—no other producer.
The passthrough is `if _key in signal`, so an absent key is omitted and the wire shape stays
byte-identical.

Parity for the three older keys is independently pinned by
`tests/websocket/test_history_signal_attempts.py:364-412`, both present and absent cases, and those
arms are untouched by this diff.

⚠️ **One residual I could not settle**: this rests on the plan's F5 rather than on the blob. If F5 is
wrong about the live tuple, the merge could have dropped a key from the live path silently. **The
single highest-value command for whoever picks this up is
`git show 0e28287e^:src/booksmart/websocket/serializers.py`.**

### Q4—does `_signal_status` change behaviour for a NON-emission row? **NO. Cleared.**

`serializers.py:522-534`:

```python
status = payload.get("status")
if status:
    return str(status)
return "EMISSION" if payload.get("episode_emission") else "ACTIVE"
```

The live branch previously read `signal.get("status") or "ACTIVE"`. For a payload without
`episode_emission`, the function reduces to exactly that, with one difference: the explicit limb
returns `str(status)` rather than the raw value, so a non-string truthy status would now be
stringified. Every writer in `signals/` stores a string, so no reachable row changes. There is also
a third normalizer, `normalize_signal_summary` (`:561-577`), already routed through the same helper.

**Consumers whose behaviour changes for a non-emission row: none I can find.** Pinned by
`test_signal_bias_keys.py:108-116` (the omit-and-ACTIVE control) and `:119-123` (the explicit-status
precedence, which is the arm that makes the rename safe).

### Q5—can `fan_out`'s re-raise cause a double Telegram post? **NO. Cleared.** See M1 and M2 for what it does cost.

### Q6—is bypassing the event bus correct for every subscriber? **YES, as far as I can determine. Cleared.**

`SignalGenerated` has exactly one bus consumer: the WS server, via `EVENT_TYPES`
(`websocket/server.py:110-142`, `SignalGenerated` at `:122`). Nothing in `monitoring/`,
`signals/repository.py` or anywhere else subscribes to it—the only other mentions in `src/` are the
import in `ai/orchestrator.py:21` (a **publisher**) and `websocket/serializers.py:30` (the registry).

`_ws_deliver` calls `broadcast_payload` (`server.py:1103`), which mirrors `_on_event`
(`:1017-1045`) step for step: same `json.dumps`, same `_buffer_message(event_type, message)`, same
`_broadcast(message, event_type=…)`. `SIGNAL_CREATED` is a 50-deep history ring (`:260`) and is not
in `_PERSIST_EXCLUDED_TYPES` (`:284`), so an emission frame replays on reconnect and survives a
backend restart through the state file, identically to an AI signal.

Persistence is already handled **ahead** of delivery (`save_signal`, `episode_emission.py:271`), so
nothing is lost by not publishing. Metrics and monitoring do not subscribe to `SignalGenerated` at
all, so there is nothing there to miss. H1 is respected and its reasoning holds.

### Q7—does `useSignalRange` surface `EP` rows in RANGE mode? **YES. Cleared.** The BIAS control does not read 0.

Three links, all present:

1. `repository.py:254-256`—`EP` **inside** the capture group, so `list_signal_sessions` emits
   `EP280826NY` as its own session with its own `count` and `latest`.
2. `useSignalRange.ts:130-132` selects sessions on `latest` alone and never parses the key—the
   docstring at `:8-10` says so explicitly—so an `EP` key is selected on the same terms.
3. `repository.py:326`—`list_signals` is `signal_code.like(f"{session}%")`, so `'EP280826NY%'`
   returns the emissions and `'280826NY%'` cannot match them.

Then `get_signal` -> `normalize_signal_full` -> the full six-key passthrough, so a RANGE card carries
`conviction` and the gate. The BIAS control (`SignalBoard.tsx:393`) reads `bias.length` off
`signals`, which is `range.cards` in RANGE (`:351`). **No drop, no mis-bucket.** The costs of EP rows
being first-class are M5 here and B1 on the *other* list path.

### Q8—can a real emission payload parse to `null`? **NO. Cleared.**

`signalCard.ts:44-47`:

```ts
export function parseSignalCard(raw: unknown): SignalCard | null {
  if (!isObject(raw)) return null;
  const sid = raw.signal_id;
  if (sid === undefined || sid === null) return null;
```

Those are the only two `null` returns. `signal_id` is `str(signal.get("id", …))` live
(`serializers.py:416`) and `str(payload.get("id") or row.get("id"))` on history (`:542`), and
`to_signal` always sets `"id": self.code` (`episode_emission.py:84`), which `EpisodeEmitter.build`
always populates (`:174-177`). A missing `entry_price` degrades to `null` and never trips the guard.

### Cleared: a reconnect or a product switch does NOT wipe the board

Refuted against `store/signals.ts:130-135` and its docstring at `:125-129`. `loadInitial` unions
rather than replaces, `byProduct` is module-level and survives `IntelPage`'s `key` remount, and
`LIST_CAP` is 200 (`:72`). This was half of my own B1 write-up before I checked it; see the ⚠️ block
in B1.

### Cleared: §4.5's "one switch, two surfaces" is implemented as ratified

`overlaySettings.ts:103` (interface), `:165` (`bias: false` in `OVERLAY_DEFAULTS.pinsGear`),
`:288` (`bias: bool(pn.bias, d.pinsGear.bias)`). `OVERLAY_DEFAULTS_REV` is **3**, attributed at
`:139` to D459's cob change and **not bumped for `bias`**—which is what §4.5's ⛔ requires.

The plan's recorded equivalent-mutant finding is correct: `pn` at `:214` is
`{ ...d.pinsGear, ...partial.pinsGear }`, defaults first, so a legacy gear with no `bias` key gets
`d.pinsGear.bias === false` from the spread and the `bool(...)` fallback never fires. The corrected
comment at `:286-287` now names the right mechanism.

`setGear` (`:343-352`) shallow-merges into `cur[gear]`, so the list's control at `SignalBoard.tsx:390`
(`setGear(product, 'pinsGear', { bias: !biasOn })`) cannot clobber `absorption` / `sweeps` /
`reactions` / `signals` / `sizeMode`. Two controls, one key, as designed.

### Cleared: the emission's `signalType` renders correctly

`SignalBoard.tsx:60-64` maps `'LONG'` -> `▲`, `'SHORT'` -> `▼`, anything else -> `●`.
`EpisodeEmission.side` is `decision.side`, and `episodes/ledger.py:534-536` raises on any side not in
`SIDES`, with the message stating *"EpisodeEvent.side is LONG/SHORT for every detector"*. The neutral
fallback is unreachable for an emission.

### Cleared: `confirming_at` parses correctly despite keeping its offset

`confirming_at` rides the passthrough **verbatim**, so unlike `timestamp` it is not stripped of
`+00:00` (`serializers.py:412-413` strips only `timestamp`). `isoToEpochSeconds`
(`services/ws/protocol.ts:105-112`) tests `/(?:[zZ]|[+-]\d{2}:?\d{2})$/` and appends `Z` **only** to
a tz-less date-time, so a zoned `confirming_at` is parsed untouched and correctly. `confirmingAt` is
a required non-null field on `SignalCard` and nothing currently renders it, so this was latent either
way—but it is right.

**One honesty note on the test, not a defect.** `SignalBoard.bias.test.tsx:36` uses a **tz-less**
`confirming_at: '2026-08-28T09:14:00'`, while the real payload emits `fresh.at.isoformat()`, which is
zoned for a tz-aware `EpisodeEvent.resolved_at`. The file's docstring claims every arm drives *"the
wire shape `EpisodeEmission.to_signal()` produces"*; that fixture is a hand transcription across the
Python/TypeScript boundary, not a derivation. It happens to be harmless because both forms parse. The
Python side really does call the producer (`test_signal_bias_keys.py:32-44`), so a producer rename
does go red—just in the other file.

---

## Open questions

1. **Was the live passthrough tuple really the first three keys before the merge?** Q3 rests on the
   plan's F5 rather than on the blob. One command:
   `git show 0e28287e^:src/booksmart/websocket/serializers.py`. Neither confirmed nor refuted here.
2. **Does the suite actually pass at `a3beea00`?** The plan claims 7121 passed / 27 skipped for L1
   and 354 frontend tests for L2. I could run nothing. Unverified in both directions.
3. **How often is B1 actually biting today?** It depends on whether an emission is the newest row per
   product at cold-load time, which needs a DB read I could not perform. The query is
   `select signal_code, generated_at from booksmart_data.signals where instrument like 'GC%' order by generated_at desc limit 5;`
  —note the schema, per AGENTS.md, is `booksmart_data` for `signals`.

---

## What I verified, and what I could not

**Could not run, at all:** `PYTHONPATH=src python -m pytest tests -q`,
`python -m ruff check --no-cache src scripts tests`, `npx tsc -b`, `npx vitest run`, `git show`,
`git diff`, `git log`, any mutation pass, any DB read. Bash returned empty at reported success on
four probes, and the redirect probe proved the shell never ran.

**Verified by reading**, against the file list in the status block, which includes the areas that
came back **clean** so a resuming run does not re-read them. The two top findings were additionally
re-read end to end after the tree moved to `fd23f9d0`, and their citations are line-exact.

**Not reviewed, and named so nobody assumes it was:**
`frontend/src/features/chart/cardPlacement.ts`, `useMarkerInfo.ts` and the untracked heatmap files
(out of scope by the caller's instruction); `src/booksmart/telegram/formatters.py`; the
`confidence: "LOW"` hardcode; templates and thresholds (D464); the card's visual treatment; and
`frontend/src/features/intel/DecisionPanel.tsx` / `PlacementSection.tsx`, which an emission never
reaches (`hasEmissionDecision` is `'emission_decision' in raw`, and `to_signal` writes no such key;
`placementPath` is `undefined`, so `parsePlacementPath` returns `null` and the section does not
render).

---

# Caller's stage 3 verification, 2026-08-28

Written by the main thread, not by the reviewer. §8.1 stage 3 requires each finding to be checked
against the code before it is accepted, and a rejected one to be recorded with the command that
refutes it. This section is that record. It settles the two open questions the reviewer could not
run, and it adds one finding of its own that only the DB read exposes.

**One recorded style departure.** `vale_changed.py` reports 13 `Google.Headings` sentence-case alerts
against the reviewer's own finding headings, all of them capitals that carry the verdict: `NO.`,
`COLD LOAD`, `CHART`. They are left as written. This file is the verbatim record of what another
agent reported, the capitals are its signalling convention rather than decoration, and the style
guide's own philosophy allows departing from it where that serves the content. Everything mechanical
was fixed, and the plan file itself is clean.

## The reviewer's open questions, answered by command

**Open question 1—was the live passthrough tuple really the first three keys before the merge?
CONFIRMED, and Q3 stands.** `git show 0e28287e^:src/booksmart/websocket/serializers.py`, read with
`Read` rather than reasoned from F5:

| path | before `0e28287e` | after |
|---|---|---|
| live signal event serializer (`:423` before, `:429` after) | `emission_decision`, `declared_confidence`, `placement_path` | the same three **plus `episode_emission`** |
| `normalize_signal` (`:553-558` before, `:555` after) | all four | unchanged |
| `normalize_signal_summary` (`:578-579` before, `:575-576` after) | `episode_emission` only, on its own `if` | unchanged |

The merge **added exactly one key to the live path and dropped none from either**, which is what F5
claimed. For a non-emission row the addition is inert: `episode_emission` has exactly one writer in
`src/`, `episode_emission.py:90`, which sets it `True` on emissions only, and the passthrough is
`if _key in payload`, so an absent key is omitted. The non-emission live wire shape is byte-identical
across L1. Q3's residual is closed and the reviewer's reading was right.

**Open question 3—how often is B1 actually biting? RIGHT NOW, on two of the three products.**

```
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart \
  -c "select distinct on (instrument) instrument, signal_code, generated_at
      from booksmart_data.signals order by instrument, generated_at desc;"

 instrument | signal_code |         generated_at
------------+-------------+-------------------------------
 ESU6:CME   | 280826NY3   | 2026-08-28 14:00:00.461318+00
 GCZ6       | EP280826NY3 | 2026-08-28 15:00:13.013111+00
 GCZ6:COMEX | 280826NY1   | 2026-08-28 14:10:00.162581+00
 NQU6       | EP280826NY3 | 2026-08-28 15:31:48.196838+00
 NQU6:CME   | 270826LON2  | 2026-08-27 11:30:00.193409+00
```

GC's newest row is an emission at 15:00:13Z against its newest AI signal at 14:10:00Z, and NQ's is an
emission at 15:31:48Z against an AI signal from the previous day. Both call sites pass no
`instrument` argument (`websocket/server.py:1380`, `:1382-1385`), so `product_scope` falls to
`get_active_product().root_symbol` and scopes `LIKE 'GC%'`, which spans both instrument forms. So
`sessionsReply[0]` is `EP280826NY` on GC and on NQ today, and a cold load on either product fetches
the emission session alone. ES has no emission rows yet and is unaffected at this moment.
**B1 is CONFIRMED, not analytic, and it is live.**

Open question 2 (does the suite pass at `a3beea00`) is answered by the plan's own gate records, which
were run in the main thread at the time: 7121 passed / 27 skipped for L1, and 33 files / 354 tests for
L2. Not re-run here.

## Findings and their verdicts

| id | verdict | note |
|---|---|---|
| B1 | CONFIRMED, accepted | live on GC and NQ, measured above |
| B2 | CONFIRMED, accepted | `SignalBoard.tsx:378` and `:404` read the unsplit list, re-read at this revision |
| B3 | CONFIRMED, accepted | the mutant was applied and all eleven arms passed |
| M1 | CONFIRMED, accepted with a narrower fix | see below |
| M2 | CONFIRMED, accepted | `fan_out` discards the leg |
| M4 | CONFIRMED, **operator's call** | a visible control on a live dashboard is a UI decision, not a coding one |
| M5 | CONFIRMED, accepted, folded into B2 | `RANGE_CARD_CAP = 120` and the banner prints that constant |
| N1 | CONFIRMED, accepted | there is no §4.6 |

B3 was verified by applying the reviewer's named mutant rather than by reading. Rewriting the split at
`SignalBoard.tsx:358-359` to `s.status === 'EMISSION'` / `s.status !== 'EMISSION'` leaves the whole
`SignalBoard.bias.test.tsx` suite green, because the one `emission()` fixture carries both
discriminators. The finding is exactly right and the L2 mutation pass could not have caught it.

**M1 is accepted, but the reviewer's option (b) is taken rather than (a), and for a stronger reason
than blast radius.** Making `broadcast_payload` report failure would be a defect of its own.
`broadcast_payload` has six call sites in `main.py` (`:324`, `:3435`, `:5083`, `:5589`, `:5611`,
`:5627`) and a test double at `tests/test_roll_broadcast.py:33` typed `-> None`. Its swallow is
deliberate: a WS broadcast failure must not take down the producer of the event, which is why every
other caller uses it. Wiring one caller to raise would make `emission_delivery_failed` fire on a
transient client-enqueue error where the emission was saved and Telegram delivered, which is a worse
log line than the one that exists. **And the outage is not actually unobservable**: `server.py:1118`
logs `Error broadcasting payload` itself, so a WS delivery failure has a log, just not that one. The
defect is therefore the plan's claim and the docstring, not the mechanism, and the fix is to correct
both and to name the legs (M2) so `emission_delivery_failed` stops being ambiguous.

## B4—a new finding: emissions are stored under a DIFFERENT instrument string, and two scopes are safe only by accident

`MEASURED`. Not visible to the reviewer, because it needs the DB.

```
select instrument,
       count(*) filter (where signal_code like 'EP%')     as ep,
       count(*) filter (where signal_code not like 'EP%') as ai
from booksmart_data.signals group by instrument;

 instrument | ep | ai
------------+----+-----
 NQU6       |  3 |   0
 GCZ6       |  3 |   0
 GCZ6:COMEX |  0 |  47
 ESU6:CME   |  0 |  43
 NQU6:CME   |  0 |  40
```

The split is total: **every** emission row carries the bare contract and **every** AI signal row
carries the exchange-qualified form. It is not a bug in the emission path. It is the seam between two
subsystems with different conventions: `public.pattern_episodes` holds `ESU6`, `NQU6`, `GCZ6` and
nothing qualified, and `EpisodeEmission.to_signal` passes `self.instrument` straight through
(`episode_emission.py:85`), so the emission keeps the episode side's form while landing in a table
where every other row uses the signal side's. Since `confirming_at` is documented as the join key back
into `pattern_episodes` (`episode_emission.py:92-94`), the bare form is arguably the *right* one to
store, and changing it would break the side that the row points at. **So this is not a defect to fix.
It is an undocumented dependency, and the dependency is load-bearing in two places.**

Both are safe, and both for the same reason—they scope on the **root symbol**, never on the
contract:

- **Python.** `product_scope` (`signals/product_scope.py:43-44`) is
  `column.like(f"{prefix or get_active_product().root_symbol}%")`, and both list call sites pass no
  prefix, so `GC%` spans `GCZ6` and `GCZ6:COMEX`. The one site that passes an explicit prefix is
  `repository.py:100`, `update_signal_payload`, which threads the signal's *own* instrument, so an
  emission matches itself; and an emission never takes that path anyway, having no lifecycle.
- **TypeScript.** `belongsToProduct` (`useSignalFeed.ts:38-41`) is
  `cardInstrument === root || cardInstrument.startsWith(root)`, and `App.tsx:43` passes
  `facts[active]?.root_symbol`, which is `GC` and not `GCZ6:COMEX`. **This was my leading hypothesis
  for a second blocker and the call site refutes it**: `'GCZ6'.startsWith('GC')` is true, so no
  emission card is dropped at `useSignalFeed.ts:76`, `:95` or `useSignalRange.ts:156`. Had `App.tsx`
  passed the qualified contract, every emission would be filtered out client-side and L2 would render
  nothing at all.

Neither has a test carrying an emission's bare instrument. The property that keeps the whole bias
surface visible is currently pinned by nothing, which is B3's shape one layer down.

**Fix: two arms, no production change.** One Python arm asserting a bare-instrument row and a
qualified-instrument row both come back under a single product scope; one TypeScript arm asserting
`belongsToProduct('GCZ6', 'GC')` is true. The mutation for each is to scope on the qualified contract
instead of the root, which must turn the arm red.
