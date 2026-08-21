# Heatmap POC Phase 2, step 2.8 - adversarial RE-REVIEW, OPUS leg

```
STATUS: complete
LAST UPDATED: report complete, including the F1 probe appendix. Detached worktree and its
              node_modules junction removed; main-tree fingerprint re-checked and unchanged
              at ed08a9a18f6cba9c4e4c2f84b91b52f6d2cde9a9.
LEGS: opus: blind review COMPLETE and written (this file)
      codex: run by the caller concurrently on the identical brief, to
      docs/heatmap-poc-phase-2-rereview-codex.md; DELIBERATELY NOT OPENED by this leg,
      because blindness is the property the council is bought for. Consolidation is the
      caller's step, not this leg's, so THIS DOCUMENT IS ONE LEG AND NOT A COUNCIL VERDICT.
CONFIRMED: F1 F2 F3 F4 F5 F6 (19 raw candidates, 13 refuted, table below)
OUTSTANDING: nothing in this leg's scope. The caller still owes the consolidation against
             the codex leg, and the two deliberately-carried items N5 and N8 are unchanged.
```

**Subject:** the fix set `fa38f5bd..0f1ae357` over the 11 code and test paths (heatmap sampler,
ws server, heat mailbox, protocol, and their tests). HEAD under review is `0f1ae357`.

**Pre-existing working-tree state, recorded BEFORE this review touched anything** so that a
reader can tell what is mine and what is the other session's:

```
$ git diff -- src frontend/src | git hash-object --stdin
ed08a9a18f6cba9c4e4c2f84b91b52f6d2cde9a9

$ git status --porcelain -- frontend/src src
 M frontend/src/features/options/optionsHistory.test.tsx
 M frontend/src/features/orderflow/lastSession.test.ts
?? frontend/src/test/must.ts
```

That diff is NOT empty at the start of this review. It is the other session's work on this
shared tree (both files and the untracked `frontend/src/test/must.ts` were already dirty in
the session snapshot taken before this agent ran). The check this review owes at the end is
that the fingerprint is unchanged, not that the diff is empty. Every test and every mutation
in this report ran in a **detached worktree** at `0f1ae357`, never in the shared tree.

All 11 in-scope files were confirmed byte-identical between the working tree and `0f1ae357`
before any citation was taken, and re-confirmed at the end of the review after the other
session moved HEAD to `a54d28c3`. The only path in the `fa38f5bd..0f1ae357` range that has
since drifted is `tasks/heatmap-phase-2-2026-08-21.md`, the implementer's own log. So every
`file:line` below resolves against both `0f1ae357` and the current working copy.

---

## VERDICT

**ACCEPT-WITH-FIXES for the fix set. The DEPLOY is blocked by F2 until the two settings are
staged per-service instead of in `.env.prod`.**

The fix set does what it claims. Every finding it says it closed is closed at the mechanism
and not at the symptom, red-first, and load-bearing: 17 of my 18 independent Python mutants
died and 5 of my 6 TypeScript mutants died, with both survivors provably equivalent rather
than uncovered. B1's stall, B2's ungated walk, M1's silent-client leak, M3's unpinned
predicate, M4's drain order, M5's discarded ladder, N1/N2's interval, N4's stream death,
N6's buffer view, N7's teardown order and N9's single-product key are all genuinely shut.
The prior opus leg's M2, which was a plan finding rather than a code one, is fixed in the
plan at `docs/heatmap-poc-plan.md:2698-2711` with the wrong paragraph kept visible above it.

What stops this being a clean ACCEPT is three things the fix set introduced or left, plus
one deploy-procedure defect that the fix set did not cause and does not mention:

- **F1** is a new defect created by B2's own fix: the gate freezes `BboDivergenceMonitor`
  mid-episode, so the first column after a subscriber returns can carry a false
  `FLAG_DIVERGED`. It cannot fire on this deploy, because nothing subscribes until Step 3.5.
  It becomes a blocker at Step 3.5.
- **F2** is the deploy blocker. `.env.prod` is shared by all three product services and the
  repo's own comment says it "cannot express a one-product rollout", so
  `HEATMAP_LIVE_ENABLED=true` written there arms GC and ES as well as NQ, dormant until
  their next recreate.
- **F3** is the N1/N2 fix's blast radius: an interval that fails the new guard raises out of
  `main()` with nothing catching it, and `restart: unless-stopped` turns that into a crash
  loop. The codex leg's own minor 2 named this exact escalation condition in advance.

## Cull

**19 raw candidates -> 6 verified, 13 refuted.** This is the opus leg alone; I did not open
`docs/heatmap-poc-phase-2-rereview-codex.md`, so no finding below is deduplicated against it
and the caller owes that merge.

| | blocker | major | minor |
|---|---|---|---|
| Against the fix set | 0 | 2 (F1, F3) | 3 (F4, F5, F6) |
| Against the deploy procedure | 1 (F2) | 0 | 0 |

---

## F1 - the B2 gate carries `BboDivergenceMonitor`'s dwell across an unobserved gap

**Severity: MAJOR.** New defect, introduced by `339f2104`. Downgraded from blocker on
measured reachability (below), and it becomes a blocker the moment Step 3.5 lands.

**Where.**

- `src/booksmart/heatmap/sampler.py:272` - `if emit is None and live_wanted is not None and not live_wanted(): continue`
- `src/booksmart/main.py:2054-2063` - `BboDivergenceMonitor.check` IS the sampler's `extra_flags`
- `src/booksmart/heatmap/divergence.py:87-94` - the dwell, measured from `self._since_ms`
- `src/booksmart/heatmap/divergence.py:125-129` - `_end_episode`, which is the ONLY thing that
  clears `_since_ms`, and which only ever runs inside `check()`

**Mechanism.** `check()` is polled once per SAMPLED slot and from nowhere else. The B2 gate
skips `sample()`, and `sample()` is what calls `_extra_flags()`. So while no client is
subscribed the monitor is frozen mid-episode: `_since_ms` keeps the timestamp of the last
disagreement it happened to observe, `_last_counts` keeps the M8 counters it happened to read,
and neither can be cleared, because the clearing path is inside the call that is being skipped.
On the next subscribe the monitor compares a fresh disagreement against a `_since_ms` that is
minutes or hours old, so the dwell it was built to enforce reads as already elapsed.

**Failure scenario.** Store off, live on, 50 ms. A trader closes the heatmap tab at an instant
when the reconstructed book and the quote disagree - which the module's own docstring puts at
about 10,200 times per 900 seconds of healthy NQ, so this is the common case and not the corner.
Hours later the tab is reopened. The first disagreement after the reconnect is flagged
`FLAG_DIVERGED` on the very first column, having lasted 0 ms, and stays flagged for the whole
episode because `_counted_firing` is set. `monitor.firings` increments. D21's dwell exists
precisely to separate that noise from the one real event on record, a 51,750.8 ms book drift,
and across a subscriber gap it stops separating them.

**The M8 drop-counter arm does not save it, it delays it by one slot.** `check()` reads
`rising = self._counters_rising()` first and unconditionally, and that call updates
`_last_counts`. If the feed dropped messages during the gap, the first sampled slot after the
resume is suppressed rather than fired. But `_last_counts` is now current, so the second slot
has `rising == False` while `_since_ms` is still stale and the book is still disagreeing, and
it fires. The false positive moves 50 ms to the right; it does not go away.

**Reachability, measured rather than assumed.** The gate is live only when `emit is None`.
`docker-compose.yml:46`, `:113` and `:165` set `HEATMAP_STORE_ENABLED: "false"` in each product
service's own `environment:` block, which beats `env_file`, so `heatmap_writer` is None and
`emit` is None on every product regardless of what `.env.prod` says. The deploy sets
`HEATMAP_LIVE_ENABLED=true`, which is what binds `live_wanted`
(`src/booksmart/main.py:2081-2085`). Store-off-plus-live-on is therefore not a hypothetical
configuration; it is the one being shipped, and it is the only one in which this fires.

**Why MAJOR and not blocker.** `HEAT_COLUMN` appears nowhere under `frontend/src`
(`grep -rn "HEAT_COLUMN" frontend/src` returns nothing), and the plan states the same fact at
`docs/heatmap-poc-plan.md:2610`: nothing subscribes until Step 3.5. `has_heat_subscribers`
therefore returns False for the whole life of the 2.8 deploy, `sample()` never runs, and
`check()` is never called even once, so there is no episode to freeze. F1 is dormant on this
deploy and fires on the first day a real subscriber exists.

**Evidence command.** The probe is reproduced in full in the appendix at the end of this
document, because the scratchpad it ran from does not survive this session and it is the
sole evidence for this finding. Save it and run it from a worktree at `0f1ae357` with
`PYTHONPATH=src`. Two arms, identical 50 ms tape, identical fake clock; the ONLY difference
is whether anybody was subscribed for slots 2 to 99. Slot 100 carries a fresh disagreement
that is 0 ms old, so the correct answer is "no flag" in both arms.

```
--- CONTROL (always subscribed)
    slots sampled              : 101
    check() called at slot 100 : True
    slot 100 frame DIVERGED    : False     <- correct
    monitor.firings            : 0
--- TEST (gated)
    slots sampled              : 3
    check() called at slot 100 : True
    slot 100 frame DIVERGED    : True      <- false positive
    monitor.firings            : 1
```

**Fix.** Two shapes, both small. Either poll `self._extra_flags()` on the skipped slot and
discard the result, which keeps the monitor's state machine running at its designed cadence
for the price of one BBO comparison per slot; or give `BboDivergenceMonitor` a `reset()` and
call it when `live_wanted()` transitions from True to False, so the next episode starts clean.
The first is closer to the module's own model, since the monitor is written as a continuous
observer of the tape and not of the render path. Whichever is chosen, the acceptance test is
the probe above: the gated arm must agree with the control arm on slot 100.

**Note on scope.** `src/booksmart/heatmap/divergence.py` is NOT one of the 11 reviewed paths.
The defect is nonetheless entirely a property of the fix set: nothing in `divergence.py`
changed, and before `339f2104` the sampler polled `check()` on every slot unconditionally, so
the staleness had no way to occur. This is the prior opus leg's open question 1 - "whether B1's
stall can manufacture a false DIVERGED" - answered in the affirmative and against a different
cause.

---

## F2 - `.env.prod` cannot express the one-product rollout the deploy is written as, and the repo says so in its own comment

**Severity: BLOCKER, against the deploy procedure rather than against the code.** Nothing in
the fix set caused this and nothing in the fix set mentions it.

**Where.**

- `docker-compose.yml:4`, `:88`, `:140` - `env_file: .env.prod` on all three product services
- `docker-compose.yml:162-163` - the comment that states the rule this violates
- `docs/heatmap-poc-plan.md:2430-2431` - "The POC sets **50 for NQ only**" / "**true for NQ only**"
- the re-review brief, which names `.env.prod` as the destination

**Mechanism.** The two settings appear nowhere in `docker-compose.yml`
(`grep -n "HEATMAP" docker-compose.yml` returns only the three `HEATMAP_STORE_ENABLED` lines).
So writing them to `.env.prod` writes them for GC, ES and NQ at once. The repo already knows
this and already solved it once for the sibling setting, three lines above:

> ```
> # Heatmap column store (Part A), per-service rather than in .env.prod,
> # which all three share and so cannot express a one-product rollout.
> ```

`HEATMAP_STORE_ENABLED` was put in each service's own `environment:` block for exactly this
reason. `HEATMAP_SAMPLE_INTERVAL_MS` and `HEATMAP_LIVE_ENABLED` were not, and they are the two
that carry the 20x cadence cost.

**Failure scenario, and the reason this is a blocker rather than a major.** The plan's deploy
block at `docs/heatmap-poc-plan.md:2632-2638` recreates `booksmart-nq` alone. That does not
contain the change, it **stages** it. `AGENTS.md`'s fifth live-from-the-working-tree trap is
precisely this: a container reads `env_file` only at CREATE, so the GC and ES containers keep
their old environment for as long as they happen to live, and then take
`HEATMAP_LIVE_ENABLED=true` and `HEATMAP_SAMPLE_INTERVAL_MS=50` in full on their next recreate
- which will be run by a different session, for an unrelated reason, days later. That is the
D305 shape that cost 35.1 hours of tape, with the same signature: the recreate is the visible
event, so the deploy that follows reads as the cause of whatever the 20 Hz sampler does to GC
and ES. It is worse here than a straightforward misconfiguration would be, because the harm
and the edit land in different sessions and different task files.

The mitigating fact is real and should be stated: with F1's reachability finding, an armed GC
or ES sampler with no subscriber does nothing, because B2's gate holds. So the immediate cost
of the staged change is zero and the cost arrives at Step 3.5 together with F1's. That is what
makes it cheap to fix now and expensive to leave.

**Evidence command.**

```bash
grep -n "env_file\|HEATMAP" docker-compose.yml
sed -n '160,166p' docker-compose.yml
```

**Fix.** Put both keys in `booksmart-nq`'s own `environment:` block, next to
`HEATMAP_STORE_ENABLED: "false"` at `:165`, with the same comment pointing at the same reason.
Then the rollout is expressible, the other two products are provably untouched by inspection
rather than by container age, and the `.env.prod` write - with all of its delayed-action
hazard - is not needed at all. If `.env.prod` is used anyway, the deploy step must carry the
D340 discriminator before any later recreate: compare `(Get-Item .env.prod).LastWriteTimeUtc`
against `docker inspect <c> --format '{{.Created}}'` for the GC and ES containers.

---

## F3 - the N1/N2 guard converts a config typo into an unrecoverable boot crash on every product

**Severity: MAJOR.** Introduced by `61b9ac5d`. The fix is right about what to reject and wrong
about how to fail.

**Where.**

- `src/booksmart/heatmap/sampler.py:115-119` - `raise ValueError(...)` in `ColumnSampler.__init__`
- `src/booksmart/main.py:2058-2063` - the constructor call, synchronous, inside `_start_column_sampler`
- `src/booksmart/main.py:6387-6395` - the call site in `main()`, with no `try`
- `src/booksmart/main.py:6399-6403` - the in-file counter-example, nine lines below
- `docker-compose.yml:73`, `:134`, `:186` - `restart: unless-stopped`

**Mechanism.** `ColumnSampler.__init__` raises. `_start_column_sampler` constructs the sampler
synchronously before it creates the task, so the exception is not deferred into the task and
`log_background_task_exception` never sees it. There is no `try:` at function-body indent
anywhere between `async def main()` at `main.py:2148` and `:6387`; the first one after the call
site is at `:6429`. So the `ValueError` propagates out of `main()`, the process exits non-zero,
and `restart: unless-stopped` restarts it into the same environment. Every line after `:6395`
- `monitoring.start()`, `ws_server.start()`, `scheduler.start()` - never runs. The product is
not degraded, it is gone, and it stays gone until somebody edits the environment.

Nine lines below the call site is the shape this should have taken:

```python
    recorder_task = None
    if capture_recorder is not None:
        try:
            await capture_recorder.connect()
        except Exception:
            logger.warning("capture_recorder.startup_connect_failed", exc_info=True)
            capture_recorder = None
```

**Failure scenario.** An operator writes `HEATMAP_SAMPLE_INTERVAL_MS=30` - a plausible value,
33 Hz, not in the guard's valid list because 1000 % 30 != 0. Composed with F2, that single
`.env.prod` line is inert until the next recreate and then crash-loops all three product
processes: no Telegram, no signals, no WebSocket, on GC and ES as well as NQ, for a setting
that governs an optional heatmap the two of them do not even serve. The blast radius of a
rejected optional-feature setting is the entire platform.

**This is the escalation the other council leg named in advance.** Its minor 2, at
`docs/heatmap-poc-phase-2-council-codex.md:135-137`:

> *"The sampler guards are strong for the intended 50 ms cadence, but the setting itself is
> unconstrained and feeds integer division and clock arithmetic directly. I'll treat that as a
> smaller configuration defect **unless a safe constructor probe shows it can fail startup**."*

The fix satisfied that condition rather than removing it. Validation was added, and the failure
mode it produces is startup failure - which is the thing the leg said would make it larger than
a minor.

**Evidence command.**

```bash
git show 0f1ae357:src/booksmart/heatmap/sampler.py | sed -n '113,121p'
awk 'NR>=2148 && NR<=6500 && /^    try:/ {print NR": "$0}' src/booksmart/main.py | head -20
grep -n "restart:" docker-compose.yml
```

The `awk` is the load-bearing one: it shows the nearest enclosing `try:` at `:6429`, after the
call site, so nothing catches the raise.

**Fix.** Keep the validation and move the failure. Either catch it at the call site and set
`sampler_task = None` with a `logger.error`, which matches `capture_recorder`'s shape exactly
and leaves the product running with no heatmap; or clamp to the nearest valid divisor with a
loud warning. The first is better here, because a silently clamped cadence would make the
BENCH 3 numbers unreadable. The pinning test is that a product with
`HEATMAP_SAMPLE_INTERVAL_MS=30` still reaches `ws_server.start()`.

---

## F4 - `broadcast_heat_column`'s docstring now asserts the exact model B2 and M6 refuted

**Severity: MINOR.** Comment only, and the highest-value minor in this report, because it is
the seed B2 grew from and it is still in the file.

**Where.** `src/booksmart/websocket/server.py:1135-1137`:

> *"The larger half of D23's cost argument is at the sampler's start, not here:
> HEATMAP_LIVE_ENABLED decides whether the book is walked at 20 Hz at all, because the walk
> precedes the emit."*

**Mechanism.** Both clauses are now false. `HEATMAP_LIVE_ENABLED` does not decide whether the
book is walked: with the store arm on, the sampler walks regardless of the flag, and with the
store off and live on, the walk is gated on `has_heat_subscribers()` - which is the predicate
this very method calls two lines below the sentence. So "the larger half of D23's cost
argument" is no longer at the sampler's start; after `339f2104` it is precisely here, in the
subscriber check, reached from `sampler.py:272`.

The sentence was true when written and the fix set made it false without touching it. That is
not a cosmetic problem: prior M6 was described in the plan at `:2626` as "the same gate seen
from the flag's side", and the plan's own step-2.8 deploy paragraph reasoned itself into
blocker B2 from this identical model. Leaving the sentence in the source is leaving the next
reader the premise that produced the blocker.

**Evidence command.**
`git show 0f1ae357:src/booksmart/websocket/server.py | sed -n '1125,1146p'`

**Fix.** Rewrite `:1135-1137` to say what is now true: the cost gate is `live_wanted` in
`ColumnSampler.run`, bound to this predicate, and this early return is the second half of the
same gate rather than a smaller one. Cite `339f2104` so the reader can see why the old
sentence is preserved nowhere.

---

## F5 - two `emit is not None` guards in `_accumulate` can never be false, in the same file and the same fix set that deleted an unreachable guard for being unreachable

**Severity: MINOR.**

**Where.**

- `src/booksmart/heatmap/sampler.py:406` - `if tier_state.sources > 0 and emit is not None:`
- `src/booksmart/heatmap/sampler.py:429` - `if emit is not None:`
- `src/booksmart/heatmap/sampler.py:210-211` - the only call, already behind `if emit is not None:`

**Mechanism.** M5's fix put the whole ladder behind an `emit` check at the call site.
`_accumulate` has exactly one caller in the entire repo:

```
$ grep -rn "_accumulate" src/ tests/ | grep -v "def _accumulate"
src/booksmart/heatmap/sampler.py:211:            self._accumulate(now_ms, keyed, mid_tick, flags, state, emit)
```

No test calls it directly. So `emit` is non-None on every execution of `:406` and `:429`, and
both conditions are dead. The `tier_state.sources > 0` half of `:406` is live and is A-D3's
real guard; only the `and emit is not None` is dead.

**Why it matters rather than being tidiness.** The prior council's N7 was *"the disconnect
guard in the heat branch is unreachable, and its mutation survives"*, and this fix set removed
it from `server.py` on that reasoning. The same fix set then left two guards of exactly the
same shape in `sampler.py`. A guard that cannot be false reads as protection to the next
reader and is not; that is what N7 said, and it applies here unchanged. It also means a
mutation run over this file will report survivors on `:406` and `:429` that are not defects,
which costs whoever runs BENCH 3's mutation pass real time to re-derive.

**Evidence command.**

```bash
grep -rn "_accumulate" src/ tests/ --include=*.py | grep -v "def _accumulate"
git show 0f1ae357:src/booksmart/heatmap/sampler.py | sed -n '196,212p;392,432p'
```

**Fix.** Drop `and emit is not None` at `:406` and the `if emit is not None:` wrapper at
`:429`, and change `_accumulate`'s signature to take `emit` as non-optional. Two lines, and
the M5 comment at `:198-209` already contains the argument for why it is safe.

---

## F6 - N4's containment has no ceiling, no re-log and no counter, and it silently removed A-D32's shutdown report

**Severity: MINOR.**

**Where.**

- `src/booksmart/heatmap/sampler.py:286-302` - the try/except and `failed_slots`
- `src/booksmart/main.py:1975-1979` - `_stop_sampler`'s exception branch
- `src/booksmart/main.py:1963-1966` - A-D32's docstring, which reasons explicitly about "a
  sampler that had ALREADY failed"

**Mechanism.** The fix logs one traceback on the first failure (`:297-298`) and a recovery
warning only if the slot later succeeds (`:300-302`). A permanently failing `live` or
`sample` - a wedged client, a raising callback, a book that throws on every walk - therefore
produces exactly one log line for the life of the process, and then twenty silent failed slots
per second forever. `failed_slots` is a local; it is never exposed, never sampled by
monitoring, and is not among BENCH 3's rows.

The second half is the one worth catching, and it is an unpinning rather than an omission.
Before `c54d1069`, a sampler that raised ended its task, and `_stop_sampler` read the stored
exception at shutdown and logged `heatmap.sampler_shutdown_failed`. A-D32's docstring names
that branch as the point of the design: *"The first branch is the one a bare `except
CancelledError` misses: a sampler that had ALREADY failed."* After the fix the task never
completes with an exception from `sample()` or `live()`, so `sampler_task.cancelled()` is True
at `:1975` and the report at `:1977-1979` never runs for the failure class it was written for.
The fix traded a loud terminal failure for a silent permanent one, and the trade is not
recorded anywhere.

**Failure scenario.** Step 3.5 lands, a client subscribes, and a defect in the frame path
raises on every column. The operator sees one traceback, which log rotation removes within the
day. Thereafter the process is healthy by every available signal - the task is alive, the
shutdown report is clean, no metric moves - while the heatmap has been dark since the first
minute. Diagnosing that from the outside means reading the source to discover that a silent
containment exists.

**Evidence command.**

```bash
git show 0f1ae357:src/booksmart/heatmap/sampler.py | sed -n '286,303p'
git show 0f1ae357:src/booksmart/main.py | sed -n '1954,1980p'
grep -n "failed_slots" src/booksmart/heatmap/sampler.py
```

**Fix.** Keep the containment; the reasoning at `:291-295` about twenty tracebacks a second
burying the log is correct and should not be undone. Add a ceiling to the silence rather than
to the retries: re-log at a bounded cadence (every 1,200 failed slots is one line a minute at
50 ms), and expose `failed_slots` on the sampler so BENCH 3 and monitoring can read it. That
also gives A-D32 something to report at shutdown again.

---

## Answers to the brief's six questions

**1. Does each fix close the finding or only its symptom?** Each one closes the mechanism.
The two I pushed hardest on:

- **B1** is not a threshold change or a bigger window; `sampler.py:348-381` makes the append
  and the prune conditional on the epoch second having advanced, so the deque is bounded by
  seconds rather than by samples and the 20x cadence no longer multiplies the recompute's
  input. The `B1-window-60-to-600` and `B1-prune-off-by-one` mutants both die, so the bound
  itself is pinned and not just its effect.
- **B2** gates the *walk*, at `sampler.py:272`, not the fan-out. Removing the gate entirely
  and neutering it with `if False and ...` both die. The gate is asked per slot rather than
  captured once, and the slot index advances above it at `:266-267`, so a resumed sampler
  does not re-anchor its grid. `tests/heatmap/test_sampler.py:1128-1288` asserts the
  non-re-anchor directly rather than inferring it.

**2. Did any fix introduce a new defect?** Yes: **F1** from B2's gate, and **F3** from
N1/N2's validation. On the two the brief named specifically:

- *The sampler now runs at 20 Hz on the live path.* Correct, and it is intrinsic: the plan
  records 11.33% of a core at 50 ms against 1.05% at 1 Hz (`:2713-2716`), which is budgeted at
  `:2500-2502`. B1 removed the stall, not the cost, and the plan now says so.
- *`server.py` grew a per-client binary mailbox.* I could not break it. The one-slot mailbox
  is created and destroyed at the same four lifecycle sites as the other three queues,
  `_forget_client` removes the topic set before the mailbox (`:877` before `:884`), and
  `stop()` clears `_clients` before awaiting the drain tasks so nothing can enqueue into a
  half-torn-down map. Five separate attempts to manufacture a leaked mailbox or a phantom
  subscriber are in the refutation table below.

**3. Did any fix unpin an existing guard?** No test guard. One *diagnostic* guard: N4's
containment made `_stop_sampler`'s `sampler_task.exception()` branch unreachable for the
failure class A-D32 wrote it for. That is **F6**. I specifically re-ran the older guards that
the new ones sit in front of - `N7-forget-topics-last` and `M1-heat-check-via-topics_allow`
both die, so the teardown order and the topic check are each independently pinned rather than
one masking the other.

**4. Are the new tests load-bearing?** Yes, measured rather than read. 18 Python mutants and
6 TypeScript mutants, verdicts keyed on the process exit code only. 17 and 5 killed; both
survivors are provably equivalent (below). The tests I judged strongest are
`tests/heatmap/test_sampler.py:1128-1288`, which compares a bad-slot run against a control run
for grid identity rather than asserting a message, and the two N6 arms at
`frontend/src/services/ws/protocol.test.ts:269-315`, which use a 44-byte column embedded at
offset 32 of a 120-byte buffer and so cannot pass by accident on a whole-buffer view.

**5. Is anything reported closed that is still open?** No code finding. One wording point,
not a finding: `tasks/heatmap-phase-2-2026-08-21.md:6` says "Every blocker, every major and
every CODE minor is CLOSED", which reads as including the codex leg's MAJOR (BENCH 3 unbuilt).
That one is Step 2.9 work and is legitimately later; the enumeration in the same sentence is
honest and omits it. N5 and N8 are carried deliberately, as the brief says.

**6. Live-path risk on the deploy.** **F2 is the blocker.** Beyond it, one thing the deploy
step should know: with B2's fix in place the 2.8 deploy is now genuinely inert, which is what
makes it safe and also what makes its own acceptance test unreachable as written.
`docs/heatmap-poc-plan.md:2648` says to verify *"in the browser console, frames arriving at
~20 Hz"*, and `:2610` in the same step says nothing under `frontend/` subscribes to
`HEAT_COLUMN` until Step 3.5. Both are true. So no frames will arrive unless the verifier
manually issues a `subscribe` for `HEAT_COLUMN` over an already-authenticated socket, and the
step does not say to do that or how. This is not a code defect and I am not filing it as one,
but a deploy whose verification silently passes by observing nothing is worth naming before it
is run.

---

## Refutation table

Thirteen candidates that did not survive. Each was investigated to the point where it could be
settled against the code or a run, not dropped on judgement.

| # | Candidate | Why it does not survive |
|---|---|---|
| R1 | `has_heat_subscribers` reads `_client_topics` while `broadcast_heat_column` fans out over `_clients`, and `_drain_client_queue:979-987` discards from `_clients` alone. A client dropped by the drain task keeps its topic entry, so the sampler keeps walking the book for a phantom subscriber. | The split is real but bounded to microseconds. The only reachable exit through `:979-981` is `ConnectionClosed`, which means `_handler`'s `await` is about to return and its `finally: self._forget_client(websocket)` at `:647-648` runs immediately after. The generic `except Exception` at `:982-987` is near-unreachable: `_send_to_client` only calls `websocket.send` and `msgpack.packb` on `json.dumps` output. No durable phantom. |
| R2 | `_handler` registers the client in `_client_topics` at `:609-615` but the `try` that guarantees `_forget_client` does not open until `:639`, so a raise from any of the five on-connect senders leaks a permanent subscriber. | Every one of the five carries its own broad `except`, `_await_first_subscribe` catches `ConnectionClosed`, and `_send_reply` enqueues rather than sends for an authenticated client so it cannot raise a transport error. Nothing in `:609-638` can escape. |
| R3 | A client that only sends `login` could subscribe to `HEAT_COLUMN` and then leak, since login-only clients take a different reply path. | `_handle_login` (`:1378-1408`) issues a token and never sets `booksmart_authenticated = True`, so the `subscribe` handler refuses at `:1284`. A login-only client cannot reach `_client_topics` at all. |
| R4 | A JSON-format client subscribed to `HEAT_COLUMN` would hit `_encode_binary` on a `bytes` payload and kill its drain task with a `UnicodeDecodeError`, which is 2.1's original red. | `_send_to_client:677-679` short-circuits `isinstance(json_message, bytes)` before the format branch. That is exactly what `ecea75b` added, and `tests/websocket/test_binary_frame_relay.py` is its guard. |
| R5 | `stop()` clears `_clients` at `:542` and `_client_heat` at `:551` with an `await asyncio.gather(...)` between them, so a `broadcast_heat_column` landing in that window indexes a map that is about to be cleared. | `broadcast_heat_column` iterates `tuple(self._clients)`, already empty at `:542`, so the loop body never runs. The ordering is correct and deliberate. |
| R6 | The B1 fix makes `_scale_samples` hold one entry per second, so the first sample after a long subscriber gap computes its p99 over a nearly empty pool and the colour scale is wrong exactly when a user connects. | The pool is per-second buckets over a 60 s window and each bucket holds the second's values, so the first post-gap recompute has the same input as a cold start and self-heals within the window. Not a regression and not specific to the gap. |
| R7 | `_last_mid_tick` is carried across the gated period, so the first frame after a resume is drawn around a stale mid. | `_resolve_mid` anchors the carry to `_last_mid_ms` and `_mid_carry_ms`; any gap longer than the carry window yields `None` and no carry. A gap short enough to carry is a gap short enough for the mid to be valid. |
| R8 | `tests/websocket/test_binary_frame_relay.py`'s `_attach` now sets `_client_topics[websocket] = frozenset({"HEAT_COLUMN"})`, which is the harness being changed to keep a test passing after M1. | All three arms are positive byte-relay assertions; none asserts an absence. Under M1 the frames would not be enqueued at all without the subscription, so the change is what makes the arms reachable rather than what makes them pass. No negative assertion was weakened. |
| R9 | `_client_heat_evictions` is written at four sites and read nowhere, so the mailbox's discard property has no instrument - which is the prior codex leg's M3 concern. | Out of scope and correctly deferred: it predates the fix set (`f226b49`, step 2.4) and the plan books its surfacing into BENCH 3 and success criterion S6 at `docs/heatmap-poc-plan.md:434` and `:1321`. |
| R10 | The 2.8 deploy proves nothing, because nothing subscribes to `HEAT_COLUMN`, so it should be a finding against the fix set. | The plan states it in the step itself (`:1770`, `:2610`) and orders the two artifacts so that the half-landed state is inert by design. It is a property of the plan, not a defect the fix set introduced. Kept as a verified fact because F1's severity turns on it, and reported under question 6 rather than as a finding. |
| R11 | The `N7b` mutant (`self._client_heat[websocket]` -> `.get(websocket)` at `server.py:926`) SURVIVED the whole suite, so the unguarded index is unpinned. | Equivalent mutant. `_enqueue_for_client` reaches `:926` only after `_topics_allow` and the heat-topic check, both of which require a `_client_topics` entry, and `_forget_client:877` removes that entry strictly before the mailbox. So the key is always present and the two forms cannot differ. The invariant itself IS pinned: my `N7-forget-topics-last` mutant dies on `test_a_departing_client_stops_subscribing_before_it_loses_its_mailbox`. |
| R12 | The codex-minor-1 fix (`749cabf8`) still leaves a window: a column already popped by the drain loop is sent after the unsubscribe reply. | `_drain_client_queue:973-976` has no `await` between reading the mailbox and clearing it, so the only frame that can still land is one whose `send` was already committed. That is inherent to any single-sender design and is not what the finding was about. |
| R13 | The `N9-heat-frame-keyed-to-the-product-object` mutant (`id` -> `product.id` at `ConnectionManager.ts:294`) SURVIVED, so N9's key is still unpinned. | Equivalent mutant, provably. `:289` is `const product = this.product(id)`, and `private product(id)` at `:279-281` returns the registry entry whose id is `id` or throws, so `product.id === id` by construction. The discriminating mutant, `PRODUCTS[0].id`, is KILLED - which is the exact property N9 asked for. |

---

## Disagreements with the prior round

I am blind to the concurrent codex re-review leg by design, so this section is against the
prior council reports only.

- **The prior opus leg's N7** said the disconnect guard in the heat branch was unreachable and
  should go. It went. **F5** is the observation that the same fix set left two guards of the
  identical shape in `sampler.py:406` and `:429`. I am not reversing N7 - it was right - I am
  saying it was applied to one file and not the other.
- **The prior legs disagreed about B1's magnitude** (opus 305 ms max, codex 27.2 ms max) and
  `docs/heatmap-poc-phase-2-council-codex.md:108-116` reconciles them correctly: the stall only
  appears once the 60 s window has filled, so a short benchmark reports the honest steady-state
  cost and never sees it. I re-ran nothing on that, because the fix is now pinned by
  `da3aea65`'s prune and quantile tests, and both of my window mutants die. The reconciliation
  stands and needs no adjudication.
- **The prior codex leg's minor 2** hedged the interval finding with *"unless a safe
  constructor probe shows it can fail startup"*. **F3** is that condition being met by the fix
  rather than removed by it. This is the closest thing to a genuine disagreement in this round:
  the implementer read the finding as "validate the setting", and the leg's own wording read it
  as "find out whether it can kill the process". Both legs called it a minor; after the fix it
  is a major, and the severity moved because the fix moved it.

---

## Open questions - neither confirmed nor refuted

1. **What is the real duty cycle of BBO disagreement on live NQ?** F1's frequency is
   `P(disagreeing at unsubscribe) x P(disagreeing at resubscribe)`, and
   `divergence.py`'s docstring gives the count (about 10,200 per 900 s) but not the mean
   duration, so the product is not computable from what is written down. The mechanism is
   confirmed either way; only its rate is open. BENCH 3 could answer it for free by recording
   the fraction of sampled slots on which `check()` sees a disagreement.
2. **Whether `permessage-deflate` is active on this server.** `server.py` sets no
   `compression`, so the library default applies, and the plan flags this at `:2653-2655` as a
   deploy-time observation. I did not measure it; it does not bear on any finding above.
3. **Whether the 2.8 acceptance read at `:2648` is intended to be performed with a manual
   console subscribe.** The step does not say, and I could not settle it from the document.
   This is the substance of question 6's second half.

---

## What I verified

Everything below ran in a **detached git worktree at `0f1ae357`**, with a Windows junction for
`frontend/node_modules`, never in the shared tree.

| Gate | Result |
|---|---|
| `python -m ruff check src scripts tests` | `All checks passed!`, exit 0 |
| `npm run typecheck` | exit 0 (the real gate; `npx tsc --noEmit` typechecks zero files here, D349) |
| `npx vitest run` | 140 files, 1,576 tests, exit 0 |
| `python -m pytest tests/heatmap tests/websocket -q` | 392 passed, exit 0 |
| `python -m pytest tests -q` (full suite) | exit 0 |
| Python mutation set, 18 mutants | **17 KILLED, 1 SURVIVED (equivalent, R11)** |
| TypeScript mutation set, 6 mutants | **5 KILLED, 1 SURVIVED (equivalent, R13)** |
| F1 divergence-gap probe, control + test arms | hypothesis confirmed, output quoted in F1 |
| Main-tree fingerprint, before and after | `ed08a9a18f6cba9c4e4c2f84b91b52f6d2cde9a9` both times |

Python mutants, by finding: B1 x4 (per-sample append, p99->p95, prune off-by-one, window x10);
B2 x3 (gate removed, gate neutered, `live_wanted` unwired in `main.py`); M5 x1; N1/N2 x2 (each
half of the compound condition dropped independently); N4 x1; M1 x2 (check removed, check
rewritten as `_topics_allow`); M3 x1 (rewritten over `_clients`); N7 x2; M4 x1 (heat drained
first); codex minor 1 x1. TypeScript mutants: N6 x4 (`whole` forced true, forced false, slice
widened, transfer list emptied); N9 x2.

**Two harness faults found and fixed before any verdict was taken from them**, both of the
lying-harness class the brief warns about:

- The first TS run reported `baseline exit=1  Tests no tests` while the identical command in
  the same directory from a shell returned `3 passed / 60 passed`, exit 0. Root cause: the
  harness passed the worktree path in Windows 8.3 short form (`C:/Users/TATEND~1/...`), and
  vite resolved `src/test/setup.ts` against the short form while reporting the long form,
  failing all three suites at collection. It failed SAFE - a red baseline stops the run - but
  it would have blocked the entire TypeScript mutation set behind a fault with no relationship
  to the code under test.
- The same harness then crashed on `print` with `UnicodeEncodeError: 'charmap'`, the cp1252
  trap `AGENTS.md` records, because vitest's summary line carries box-drawing characters.

Both are why every verdict in this report is keyed on the process exit code and why the
baseline is re-asserted green before each set.

**What I could not check.** Nothing on live tape: no container was touched, `.env.prod` was
never opened or rendered, and no deploy command was run. The 20 Hz cost figures in this report
are the plan's own measurements, not mine. `tests/ai/test_specialist_panel.py::test_one_timeout_defers_and_other_six_succeed`
is the known D348 intermittent and is excluded by the brief.

**Shared-tree confirmation, as the brief requires.** `git diff -- src frontend/src` in the main
tree fingerprints to `ed08a9a18f6cba9c4e4c2f84b91b52f6d2cde9a9`, byte-identical to the capture
taken before this review began. `git status --porcelain -- src frontend/` shows the same three
paths as at the start, all belonging to the other session, and no stray build artifact. **This
review left the main tree unchanged.** The other session moved HEAD from `0f1ae357` to
`a54d28c3` during the review; all 11 in-scope files are still byte-identical to `0f1ae357`, so
every citation above resolves against the working copy as well as against the commit.

---

## Appendix - the F1 probe, in full

This is the whole of F1's evidence. It ran from a detached worktree at `0f1ae357` with
`PYTHONPATH=src` and touched nothing: no container, no database, no file in the tree. It is
reproduced here rather than cited by path because the scratchpad it lived in is discarded
when this review's session ends, and a finding whose only evidence has evaporated is one a
later reader has to re-derive from scratch.

The two arms differ in one predicate, `live_wanted`, and in nothing else. Both drive the
same tape through the same fake clock. If the monitor measured what it observed, both arms
would return `DIVERGED False` at slot 100, because the disagreement there is 0 ms old.

```python
"""Does B2's subscriber gate carry the 100 ms dwell across an unobserved gap?

Wiring, production: main.py:2054-2063 makes BboDivergenceMonitor.check the
sampler's ``extra_flags``, so it is polled once per SAMPLED slot and nowhere
else. sampler.py:272 now skips ``sample()`` when nobody is subscribed, which
skips ``check()`` with it. ``_since_ms`` is cleared only by ``_end_episode``,
which only runs inside ``check()``.

Tape, identical in both arms, 50 ms slots:

  slot 0        book and quote disagree      -> _since_ms is set
  slot 1        still disagreeing (50 ms)    -> under the 100 ms dwell, returns 0
  slots 2..99   book and quote AGREE         -> the episode is over in reality
  slot 100      a FRESH disagreement, 0 ms old

The only difference between the arms is whether anybody was subscribed for
slots 2..99. A monitor that measures what it observed returns 0 at slot 100 in
both arms, because the disagreement there is 0 ms old.
"""
from __future__ import annotations

import asyncio

from booksmart.feeds.rithmic.order_book import SeedState
from booksmart.heatmap.column import FLAG_DIVERGED, decode_column
from booksmart.heatmap.divergence import BboDivergenceMonitor
from booksmart.heatmap.sampler import ColumnSampler

GAP_START, GAP_END = 2, 100
LAST = 101


class _BBO:
    def __init__(self, bid, ask):
        self.bid, self.ask = bid, ask


class _Book:
    def __init__(self):
        self.quote = _BBO(100.0, 101.0)
        self.book_bid, self.book_ask = 99.9, 101.0  # slot 0 already disagrees

    def get_resting_levels(self):
        return [(self.book_bid, "BUY", 5), (self.book_ask, "SELL", 5)]

    def get_bbo(self):
        return self.quote

    def best_bid_ask(self):
        return (self.book_bid, self.book_ask)

    def seed_state(self):
        return SeedState.SEEDED


def tape(slot: int, book: _Book) -> None:
    """Disagree on slots 0, 1 and 100. Agree on everything in between."""
    book.book_bid = 99.9 if slot in (0, 1, GAP_END) else 100.0


class _Stop(BaseException):
    pass


async def arm(gated: bool):
    book = _Book()
    clock = {"now": 1000.0}
    monitor = BboDivergenceMonitor(book, monotonic=lambda: clock["now"])
    slot = {"k": 0}
    seen: dict[int, int] = {}
    frames: dict[int, bytes] = {}

    async def sleep(seconds):
        clock["now"] += seconds
        slot["k"] += 1
        if slot["k"] > LAST:
            raise _Stop
        tape(slot["k"], book)

    def flags():
        value = monitor.check()
        seen[slot["k"]] = value
        return value

    sampler = ColumnSampler(
        book,
        tick_size=0.1,
        interval_ms=50,
        monotonic=lambda: clock["now"],
        sleep=sleep,
        epoch_ms=lambda: 1_750_000_000_000,
        extra_flags=flags,
    )

    def live(frame):
        frames[slot["k"]] = frame

    def live_wanted():
        return True if not gated else not (GAP_START <= slot["k"] < GAP_END)

    try:
        await sampler.run(live=live, live_wanted=live_wanted)
    except _Stop:
        pass
    return frames, monitor, seen


async def main():
    for label, gated in (("CONTROL (always subscribed)", False), ("TEST (gated)", True)):
        frames, monitor, seen = await arm(gated)
        at100 = frames.get(GAP_END)
        print(f"--- {label}")
        print(f"    slots sampled              : {len(frames)}")
        print(f"    check() called at slot 100 : {GAP_END in seen}")
        print(
            "    slot 100 frame DIVERGED    : "
            + (str(bool(decode_column(at100).flags & FLAG_DIVERGED)) if at100 else "no frame")
        )
        print(f"    monitor.firings            : {monitor.firings}")


asyncio.run(main())
```
