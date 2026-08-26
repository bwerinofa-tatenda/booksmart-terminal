# P6 dashboard episode tape - phase review, rev 2

```
STATUS: complete
LAST UPDATED: both axes written, and `.gitignore:262-266` now un-ignores this
  file. That was the last file operation of the run; the status flip below is
  the last edit.
CHECKED (clean unless named in a finding):
  - frontend/src/features/orderflow/tapeEvent.ts (all seven normalizers) + test
  - frontend/src/features/orderflow/tapeFilter.ts + test
  - frontend/src/store/eventFilters.ts + test
  - frontend/src/services/settingsSync.ts:75-163 and settingsSync.test.ts:105-170
    (only the eventFilters half; the rest of that file is out of scope)
  - frontend/src/types/events.ts:17-55, :486-512; types/history.ts:1-69
  - frontend/src/services/mock/fixtures/contract.test.ts (whole file)
  - frontend/contract/ws_contract.json events block
  - frontend/src/lib/guard.ts, features/orderflow/orderflowStats.ts
  - callers, read only to settle candidates: useTapeLive.ts:25-79,
    useOrderflowHistory.ts:55-58 and :189-202, TapeFilterRow.tsx:31
  - src/booksmart/core/models.py:257-298 and :776-793 (column nullability only)
  - tasks/signal-redesign-implementation-plan-2026-08-22.md P6 block
    (:2913-2927, :2936-3005, DONE :3007-3211, DECIDED :3213-3287,
     NEXT :3289-3342, :3560-3589) and :3890-3945, :3593-3627
  - tasks/signal-redesign-workspace-plan-2026-08-21.md heading map, 5.1-5.6
    (:1081-1163), Q-LOAD.2 (:1480-1508)
CONFIRMED: A1 major-latent, A2-A6 minor, B1-B4 minor.
REFUTED: R1-R12 plus two more, listed with reasons.
OUTSTANDING: one open question (O1, the mock enum-fidelity block's provenance),
  unsettleable without git on this host. Its one-line resolution command is at
  the bottom of this file. Nothing else is unreviewed within the two axes.
```

Reviewed commit: `4b228292` (HEAD on `main`).
Continues `docs/p6-tape-phase-review.md`, which died on a spend limit after F1,
F2, and F3. Those three are reported fixed and are not re-opened here.

**Verdict: fix-first.** Nothing here blocks the deploy that ships P6. A1 is a
latent repeat of the already-confirmed F1 blocker and is cheap now and
expensive after the eighth tape kind exists. A2-A6 are one-line test gaps each
shipped with the mutation that proves them. B1-B4 are execution-record
corrections that cost the next phase time if left. **No escalation to the max
gate from this scope** - P6 is a read-only dashboard surface and the emission
path is P7, which is where a `opus-reviewer` at `max` belongs.

## Environment

`Bash` is dead on this host. Confirmed in this session: `echo BASH_ALIVE_TEST;
pwd` returned empty at exit with no error. So no test, build or `git` command
can be run, and every claim below is static reading of the working tree. Where
a mutation would settle a question I ship the exact before/after snippet.

⚠️ **One tool artifact worth recording, because it manufactures a fake finding.**
On this host the `Grep` tool rewrites forward slashes as backslashes inside the
CONTENT it returns, not only in paths. Grepping `types/events.ts:489` returned
`\** ISO string...`, which reads as a broken block comment and a TypeScript
syntax error. `Read` on the same line returns `/**`. Verified twice: the same
substitution turns `core/event_bus.py` into `core\event_bus.py` at
implementation-plan `:3011` under `Grep` while `Read` shows the slash. **Confirm
any slash-sensitive grep hit with `Read` before writing it up.**

⚠️ **And one about this file's own tracking, because it nearly cost the report.**
`.gitignore:146` is `!docs/*-review.md`, which looks like it already covers
every review here. It does not cover this one: that pattern requires the name to
END in `-review.md`, and a `-rev2.md`, `-rev3.md` or `-codex.md` suffix falls
straight back under `docs/*` at `:84` and is invisible to git. The explicit
negation is at `:262-266`. **Any future continuation leg named `-revN.md` needs
its own line**, and reasoning from the glob's existence is what would skip it.

---

# Axis 1 - the vitest suites, read for guards a mutation would survive

## A1 [MAJOR, latent] `frontend/src/store/eventFilters.ts:131` - the migration hardcodes `version < 2`, so the NEXT tape kind reproduces F1 exactly

```ts
export function migrateProductEventFilter(
  stored: Partial<ProductEventFilter> | undefined,
  version: number = EVENT_FILTERS_VERSION,
): ProductEventFilter {
  const filter = withEventFilterDefaults(stored);
  return version < 2 && filter.kinds.length > 0          // :131
    ? { ...filter, kinds: withKindsAddedAfterV1(filter.kinds) }
    : filter;
}
```

`withKindsAddedAfterV1` (`:137-140`) unions in **every** member of
`TAPE_KINDS_AFTER_V1`, and it does so only when the copy in front of it was
written at version 1. The two facts do not compose. Add an eighth tape kind,
append it to `TAPE_KINDS_AFTER_V1` per that constant's own instruction
(`tapeEvent.ts:24-31`, "newest LAST"), and bump `EVENT_FILTERS_VERSION` to 3:

- A **v1** blob gets both `EPISODE` and the new kind unioned. Correct by luck.
- A **v2** blob - which is every operator who has loaded the dashboard since P6
  deploys, so in practice all of them - takes the `: filter` branch, because
  `2 < 2` is false. The new kind is absent from the stored array,
  `withEventFilterDefaults` allowlists it out at `:56-58`, and it arrives
  **switched off**.

That is verbatim the failure the surrounding docstring says this code exists to
prevent (`eventFilters.ts:91-95`): *"Reading it as 'off' ships the new kind dark
for every existing operator, with the feature looking deployed and the tape
simply not showing it."* It is also verbatim F1 from the rev-1 report, one
version later, and it now reaches **both** copies of the slice at once, because
the F1 fix routed the server blob through this same function
(`settingsSync.ts:149`).

The code also does not implement what its own comment states.
`tapeEvent.ts:27-28` says the kinds are unioned back in *"for a blob older than
the version that introduced them"*, which is a per-kind rule. There is no
per-kind introduction version anywhere; there is one flat literal `2`.

**Why this is not merely a maintenance note.** The mistake is invisible at the
point it is made. Whoever adds the eighth kind edits `TAPE_KINDS`, edits
`TAPE_KINDS_AFTER_V1` (the comment tells them to), bumps
`EVENT_FILTERS_VERSION`, and runs the suite. Every existing arm passes: the v1
arm at `eventFilters.test.ts:120-126` still unions, the empty arm at `:128-134`
still holds, the face-value arm at `:136-142` passes `2` and gets the no-union
branch it always got, and the four `settingsSync` arms behave identically.
Nothing turns red. The tape ships dark again.

**Fix.** Replace the flat list with the introduction version it is already
pretending to carry, which deletes the literal `2` at the same time:

```ts
// tapeEvent.ts - replaces TAPE_KINDS_AFTER_V1
/** The EVENT_FILTERS_VERSION at which each kind was introduced. A kind absent
 *  from this map predates the persisted store and needs no migration. */
export const TAPE_KIND_INTRODUCED_AT: Readonly<Partial<Record<TapeKind, number>>> = {
  EPISODE: 2,
};

// eventFilters.ts:126-134
export function migrateProductEventFilter(
  stored: Partial<ProductEventFilter> | undefined,
  version: number = EVENT_FILTERS_VERSION,
): ProductEventFilter {
  const filter = withEventFilterDefaults(stored);
  if (filter.kinds.length === 0) return filter;   // an empty selection stays empty
  return {
    ...filter,
    kinds: TAPE_KINDS.filter(
      (k) => filter.kinds.includes(k) || (TAPE_KIND_INTRODUCED_AT[k] ?? 1) > version,
    ),
  };
}
```

Both existing v1 arms and both existing face-value arms still pass under that
shape (`EPISODE` has `2 > 1` true and `2 > 2` false), so it is a drop-in.

**If the operator prefers to keep the flat list**, the minimum honest change is
a guard that goes red at the moment the eighth kind is added rather than
silently shipping it dark:

```ts
it('the version check at migrateProductEventFilter covers every post-v1 kind', () => {
  // crude on purpose: the union fires only for version < 2, so the list must
  // never hold a kind introduced at 3 or later.
  expect(TAPE_KINDS_AFTER_V1).toHaveLength(EVENT_FILTERS_VERSION - 1);
});
```

## A2 [MINOR] `frontend/src/features/orderflow/tapeEvent.ts:222` - the `dur()` minute boundary is asserted on both sides and never ON it

`tapeEvent.test.ts:247-251` asserts `45 -> 45s`, `3661 -> 61m01s` and
`null -> —`, and `:216` asserts `180 -> 3m00s`. The branch is
`if (whole < 60)`. Nothing evaluates `dur(60)`.

**Mutation that survives the whole suite:**

```ts
// tapeEvent.ts:222
- if (whole < 60) return `${whole}s`;
+ if (whole <= 60) return `${whole}s`;
```

A 60-second episode then renders `60s` where the rule says `1m00s`. One minute
is not an exotic duration for a stop-run reclaim.

**Fix.** One line inside the existing arm:

```ts
expect(norm('EPISODE', episode({ duration_seconds: 60 })).fields).toContain('· 1m00s ·');
```

Two lesser mutants on the same function also survive and the same arm does not
kill them, so they are worth knowing rather than fixing:
`Math.round(seconds)` to `Math.floor(seconds)` (`:221`), and
`Math.floor(whole / 60)` to `Math.round(whole / 60)` (`:224`, wrong from
`whole = 3630` upward, which no arm reaches).

## A3 [MINOR] `frontend/src/features/orderflow/tapeEvent.ts:234` - `phaseChain`'s malformed-pair filter is claimed in a docstring and pinned by nothing

`:229-231` says the empty-array case *"falls out of the name count below, which
also covers a chain of malformed pairs."* That sentence is load-bearing: the
plan records at `:3120-3126` that the redundant `raw.length === 0` clause was
**deleted** (`8903929a`, M7) precisely because this line was said to cover it.

The three arms at `tapeEvent.test.ts:253-257` pass `[]`, `null` and
`'nonsense'`. All three are caught by `!Array.isArray(raw)` or by the empty
array. **No arm passes an array whose ELEMENTS are malformed**, which is the
case the sentence claims and the case that justified the deletion.

**Mutation that survives:**

```ts
// tapeEvent.ts:234
- const names = raw.map((t) => (Array.isArray(t) ? str(t[0]) : null)).filter((n): n is string => n !== null);
+ const names = raw.map((t) => (Array.isArray(t) ? str(t[0]) : null)) as string[];
```

`transitions: ['junk']` then renders the literal string `null` into the
trader-visible `fields`, and `transitions: [['SWEPT', iso], 'junk']` renders
`SWEPT→null`.

**Fix.** One arm:

```ts
expect(norm('EPISODE', episode({ transitions: ['junk', ['SWEPT', OPENED]] })).fields)
  .toMatch(/· SWEPT$/);
```

Reachability, stated plainly: the writer at `core/models.py:792` always builds
well-formed pairs, so this may be an unreachable defensive branch today. That
does not change the verdict. A guard whose docstring claims a case, with no arm
on that case, is exactly the shape that gets refactored away next - which is
what already happened to its neighbour.

## A4 [MINOR] `frontend/src/features/orderflow/tapeEvent.ts:78` - the thousands separator is unreachable from the suite

`n()` is `Math.round(v).toLocaleString('en-US')`. Every size and threshold in
`tapeEvent.test.ts` is under 1000 (largest is 900 at `:25`), so no arm ever
produces a separator.

**Mutation that survives:**

```ts
// tapeEvent.ts:78
- return v === null ? '—' : Math.round(v).toLocaleString('en-US');
+ return v === null ? '—' : String(Math.round(v));
```

So does dropping the explicit locale (`toLocaleString()`), which is the more
likely real edit and makes the rendered field depend on the browser's locale:
`1.500` under `de-DE`, which reads as one and a half contracts.

**Fix.** Raise one existing volume past 1000. At `tapeEvent.test.ts:52-58`,
`volume: 150, threshold: 40` becomes `volume: 1500, threshold: 400` and the
expected string becomes `'BUY 1,500 @ 2651.0 (≥400)'`. The bold arm stays
intact (1500 >= 1200) and the separator gets pinned in the same pass.

## A5 [MINOR] `frontend/src/services/mock/fixtures/contract.test.ts:29,34` - the counts are right today but are the same tripwire that already went stale

Both read `30` and both are correct (see R1). Their real job is duplicate
detection, because the `toEqual(new Set(...))` line above each already pins
membership. But a hand-maintained literal is what went stale by one before P6,
in two files at once, and the derived form keeps the duplicate-catching
property with no maintenance:

```ts
// :29
- expect(CONTRACT_EVENT_TYPES).toHaveLength(30);
+ expect(CONTRACT_EVENT_TYPES).toHaveLength(Object.keys(contract.events).length);
// :34
- expect(CONTRACT_HISTORY_DOMAINS).toHaveLength(30);
+ expect(CONTRACT_HISTORY_DOMAINS).toHaveLength(Object.keys(contract.history).length);
```

Set equality plus equal lengths implies no duplicates, so nothing is lost.

## A6 [MINOR, pre-existing] `frontend/src/features/orderflow/tapeEvent.ts:123` - the LARGE_TRADE bold rule is asserted on both sides of its boundary and never on it

Not P6's code (`normLargeTrade` is one of the six v1 shapes), so per the
minimal-blast-radius rule this is named and not fixed. It is a surviving mutant
in a file the dispatch put in scope, so it is reported.

`bold: size !== null && threshold !== null && size >= 3 * threshold`. The arms
at `tapeEvent.test.ts:51-64` use 150 against 120 (true) and 100 against 120
(false). The boundary itself, `size === 3 * threshold`, is untested.

```ts
// tapeEvent.ts:123
- bold: size !== null && threshold !== null && size >= 3 * threshold,
+ bold: size !== null && threshold !== null && size > 3 * threshold,
```

survives the suite, and the docstring at `:60` says "bold when
`volume >= 3 × threshold`". One arm at `volume: 120, threshold: 40` expecting
`bold === true` closes it.

---

# Axis 1 - refuted

**R1. The three stale counts named in the dispatch are ALL CLOSED at
`4b228292`. None of the three is wrong.** Counted by hand off the files:

| site | reads | measured | verdict |
| --- | --- | --- | --- |
| `contract.test.ts:29` | `toHaveLength(30)` | `CONTRACT_EVENT_TYPES` is 30 entries (`types/events.ts:25-54`, `HELLO`..`EPISODE`) and `ws_contract.json` carries 30 event keys (its lines 5-34) | correct |
| `contract.test.ts:34` | `toHaveLength(30)` | `CONTRACT_HISTORY_DOMAINS` is 30 entries (`types/history.ts:18-58`, `delta`..`pattern_episodes`) | correct |
| `types/history.ts:10-16` | no count at all | the "exact 28 keys" wording is gone, replaced by an explicit note saying why no count is given | correct |

`types/events.ts:17-23` carries the matching replacement for the old "the exact
29" wording. The rev-1 report's closing claim on this item holds; A5 above is a
durability point about the shape, not a correction.

**R2. BOTH readers of `migrateProductEventFilter` are pinned.** The function has
exactly two call sites repo-wide (`eventFilters.ts:109`, `settingsSync.ts:149`).

- Persist reader: `eventFilters.test.ts:120-126` (a v1 blob unions), `:128-134`
  (an empty selection stays empty), `:136-142` (a current-version blob is
  untouched), `:144-155` (the persist config actually hands the version through,
  which kills the v1-lambda regression).
- Blob reader: `settingsSync.test.ts:142-145` (no rev is read as v1 and unions),
  `:147-150` (an empty v1-era selection stays empty), `:152-159` (a current-rev
  blob at face value), `:161-165` (a product absent from the blob keeps its
  local value), `:167-169` (`collectBlob` stamps the rev).

Both directions of the `rev` fallback at `settingsSync.ts:144` die under
mutation: changing `: 1` to `: EVENT_FILTERS_VERSION` fails `:144`, and dropping
the `typeof === 'number'` test leaves `rev` as `undefined`, `undefined < 2` is
false, and `:144` fails again.

**R3. The face-value arm (`settingsSync.test.ts:152-159`) is NOT tautological.**
It is the arm that stops "just always union" being reinstated. `V1_KINDS`
(`:140`) is a hardcoded six-name array in `TAPE_KINDS` order, and
`withEventFilterDefaults` preserves `TAPE_KINDS` order (`eventFilters.ts:57`),
so `toEqual(V1_KINDS)` is both order-sensitive and length-sensitive. Both
mutations it exists to catch kill it:

```ts
// eventFilters.ts:131 - "always union", the earlier proposed shape
- return version < 2 && filter.kinds.length > 0
+ return filter.kinds.length > 0
```
```ts
// eventFilters.ts:131 - off-by-one
- return version < 2 && filter.kinds.length > 0
+ return version <= 2 && filter.kinds.length > 0
```

Either makes the arm receive seven kinds against a six-name expectation.

**R4. `sortTapeNewestFirst` sorting in place is harmless.** `Array#sort` mutates
its receiver and the function returns the same reference. Its only caller,
`useOrderflowHistory.ts:191-198`, builds `out` locally inside the `useMemo` and
holds no other reference, so no store or props array is mutated.

**R5. The `default`-less switch at `tapeEvent.ts:282-296` cannot leak
`undefined` to a caller that mishandles it.** The switch is exhaustive over
`TapeKind`, and both call sites test truthiness rather than `=== null`
(`useTapeLive.ts:50` `if (!ev || ...)`, `useOrderflowHistory.ts:195` `if (ev)`),
so even an off-contract kind at runtime is dropped rather than pushed.

**R6. `SIDE_ALIASES[raw]` cannot hit the prototype chain** (re-derived
independently of the rev-1 report). `raw` is upper-cased at `tapeFilter.ts:36`
before the index, and every inherited `Object.prototype` key is lower-case, so
`CONSTRUCTOR`, `TOSTRING`, `VALUEOF` and `__PROTO__` all miss. No reachable
input returns a function from that lookup.

**R7. `withEventFilterDefaults`'s `Number.isFinite` check IS pinned**, though not
by the arm that looks like it. `eventFilters.test.ts:32` (`NaN -> 0`) passes
even with `Number.isFinite` deleted, because `NaN >= 0` is already false. `:33`
(`Infinity -> 0`) is the arm that kills it. Worth knowing, because deleting the
`Infinity` arm as "redundant with NaN" would silently unpin the guard.

**R8. `types/events.ts:489` is NOT a broken block comment.** `Grep` returned
`\**`; `Read` returns `/**`. Tool artifact, documented under Environment above.

**R9. The stat tiles absorb EPISODE correctly and needed no change.**
`orderflowStats.ts:43-47` computes `total: rows.length` ("every domain"),
`heldBroken` keys on `terminal` (null for episodes) and `ftAndLt` keys on
`kind`. So `total` and `evPerHour` rise by the episode count, which is right,
and neither `heldPct` nor `ftRatePct` has its denominator disturbed.

**R10. The EPISODE filter chip needed no wiring.** `TapeFilterRow.tsx:31` maps
over `TAPE_KINDS`, so appending the kind at `tapeEvent.ts:19` renders the chip
and `TAPE_KIND_LABEL.EPISODE` at `:41` supplies its text.

**R11. `withEventFilterDefaults`'s `minSize >= 0` is an equivalent mutant, not a
gap.** Changing `>= 0` to `> 0` sends `minSize: 0` down the fallback branch,
whose value is `d.minSize`, which is `0`. Indistinguishable by construction. No
arm can kill it and none should be written.

**R12. A null `level_price` does not corrupt the dedup id in a way that
matters.** `normEpisode:242` skips only on `undefined`, so an in-contract
`level_price: null` (`types/events.ts:501`) yields `id = "<ts>+null+<type>"` and
`px = null`. That id is computed identically from the live frame and the history
row, which is the only property the id has to hold, and `fmtPrice(null, …)`
renders the null state. Ugly, correct.

---

# Axis 2 - trace-to-request

## What I traced against, and why it is not what the dispatch named

The dispatch relays the plan's own instruction faithfully
(`tasks/signal-redesign-implementation-plan-2026-08-22.md:3564`: *"trace-to-request
against workspace-plan §5.5"*). That pointer is wrong, which is B1 below. I
traced against the operative authority instead, most authoritative first per
AGENTS.md's "Where requests live on this project":

1. **Operator ruling 2026-08-22** - emission is in scope, Telegram included, and
   the tape becomes a **precondition for arming** rather than a substitute for
   it. `workspace-plan:1491-1500` (the strike on Q-LOAD.2) and
   `implementation-plan:3608-3619`.
2. **The P6 scope statement**, `implementation-plan:3916-3927`: *"Scope: WS event
   type, serializer entry, `frontend/contract/ws_contract.json` addition
   (nullable fields for old rows, the D370 precedent), history route, tape
   rendering. Frontend checks are `npm run typecheck` and `npx vitest run`;
   never a bare `npm run build`."* Restated at `:2913-2916`.
3. **P6's own DECIDED 1-7**, `implementation-plan:3213-3287`. Read as recorded
   decisions, so none of them is a finding.
4. **P7 precondition 2**, `:3941-3942`: *"P6's dashboard tape is live, so an
   emission traces back to the episode that caused it without anyone opening a
   database."*

### Q1 - what the authority asks for that is MISSING

Every item of the scope statement is present. Verified individually:

| scope item | where it landed | verdict |
| --- | --- | --- |
| WS event type | `EPISODE` in `EVENT_TYPES`, `VALID_TOPICS`, `_HISTORY_TYPES` (rev-1 report, F3 now closed) | present |
| serializer entry | `serializers.py` `@register(EpisodeEvent)` (rev 1) | present |
| `ws_contract.json` addition | `ws_contract.json` `EPISODE` key list (12 fields) and `pattern_episodes` history block | present |
| nullable fields per D370 | `types/events.ts:501,506,507,508,509` declare `\| null` | present **except one** - see B2 |
| history route | `types/history.ts:58` domain, `useOrderflowHistory.ts:58` request entry with `cursor: 'ts'` | present |
| tape rendering | `tapeEvent.ts:238-271` normalizer, `:19` kind, `:41` label, `useTapeLive.ts:31` live subscription, `TapeFilterRow.tsx:31` chip | present |
| frontend checks | `npm run typecheck` and `npx vitest run` recorded at `:3313-3314`; no `npm run build` anywhere in the P6 log | present |

The only Q1 gap is B2.

### Q2 - what shipped that NOBODY asked for

Four candidates, and **three are recorded departures rather than findings**:

- **The `eventFilters` persist migration** (`EVENT_FILTERS_VERSION`,
  `TAPE_KINDS_AFTER_V1`, the version parameter on `migrateEventFilters`) is not
  in the scope list. It is recorded at `implementation-plan:3296-3299` as
  belonging to step 4, and it is bin-1 work under the autonomous-bug-fix rule -
  adding `EPISODE` to `TAPE_KINDS` is what creates the defect. Not a finding.
- **Step 5b, the side alias table**, is recorded at `:3172-3211` with the same
  bin-1 reasoning stated explicitly. Not a finding. (One record error inside it
  is B4.)
- **The serializer replay ring** is declared by the phase itself at `:3293-3294`
  as scope the step as written did not name. Declared, so not a finding.
- **The live-mock enum-fidelity block** (`contract.test.ts:122-165`, rewriting
  the `LEVEL_REACTION` and `COB_SNAPSHOT` mocks, neither of which is EPISODE) is
  the one I could not settle. See O1.

### Q3 - what implements a DIFFERENT READING

One finding, B3. Two candidates refuted:

- **The tape is not gated on `episode_emission_enabled`**, while `:3894-3895`
  says the emission rule ships "off at merge so P4 through P6 land without
  changing what the trader sees". DECIDED 1 (`:3220-3225`) resolves the tension
  explicitly and gives the reason: the tape is what P7 diagnoses a misfiring
  detector with, so gating it on the emission switch would make it dark in the
  one situation it exists for. Recorded departure. **Refuted.**
- **The badge COLOUR rule was decided by the implementer while the badge LABEL
  was routed to the operator** as text-a-human-reads (DECIDED 6, `:3275-3280`).
  This looked like an inconsistent split. DECIDED 3 (`:3244-3251`) refutes it:
  the colour is derived from `episodes/events.py:24-32`'s existing ruling that
  INVALIDATED counts against the pattern rather than in favour of the other
  side, so it is a coding call following a recorded doctrine, not a wording
  call. **Refuted.**

Per the dispatch, the two `OPEN` items - the badge label / `fields` string, and
whether the tape should show unresolved candidates - are the operator's and are
not written up.

---

## B1 [MINOR] `tasks/signal-redesign-implementation-plan-2026-08-22.md:3564` - the trace-to-request pointer names a section that says nothing about the tape

The re-dispatch instruction reads *"`trace-to-request` against workspace-plan
§5.5"*, and §1 Authorities at `:3597-3599` names workspace-plan Part five
(5.1-5.6) as the design authority.

But `tasks/signal-redesign-workspace-plan-2026-08-21.md:1130` is
`#### 5.5 Probabilities: calibrate, don't assign`, and its body is the
outcome-scorer argument: conviction ladder, T3-scale targets, operator priors,
evidence labels. **That is P5's subject, not P6's**, and this same plan's own
heading at `:3907` is literally `### P5. The outcome scorer (5.5)`.

I checked all six Part-five subsections (`:1081`, `:1089`, `:1108`, `:1119`,
`:1130`, `:1141`). **None describes a dashboard tape surface.** A
case-insensitive grep for `tape|dashboard` across the whole workspace plan
returns 15 hits, and the only one that is a request for this surface is
Q-LOAD.2 at `:1486-1490`, which is **struck through** and whose replacement note
at `:1498` says only *"The dashboard tape is still built (P6) and is now a
precondition for arming rather than a substitute for it."*

A reviewer following the pointer literally would trace P6's diff against
probability-calibration prose, find nothing to say, and report the axis clean.
That is the failure mode `trace-to-request` exists to prevent, produced by the
instruction that invokes it.

**Fix.** Change `:3564` to name the real authority: the operator ruling of
2026-08-22 at `workspace-plan:1491-1500`, plus this plan's own P6 scope
statement at `:3916-3927` and DECIDED 1-7 at `:3213-3287`. If §5.5 was meant as
P5's trace pointer, it is in the wrong phase's NEXT block.

## B2 [MINOR] `frontend/src/types/events.ts:511` - `transitions` is the one nullable column declared non-nullable, and the suite tests it as nullable

The D370 clause in the scope statement is "nullable fields for old rows". Four
of the five nullable `pattern_episodes` columns got it:

| column (`core/models.py`) | DB nullability | TS declaration |
| --- | --- | --- |
| `duration_seconds` `:288` | nullable | `number \| null` `:506` |
| `instant_regime` `:293` | nullable | `string \| null` `:508` |
| `confirmed_regime` `:294` | nullable | `string \| null` `:509` |
| `session_bucket` `:291` | `nullable=False` | `string \| null` `:507` (safe direction) |
| **`transitions` `:298`** | **nullable** (`Column(JSONB)`, no `nullable=False`) | **`[string, string][]`** `:511` |

The declaration and the tested behaviour contradict each other:
`tapeEvent.test.ts:255` explicitly asserts `transitions: null` renders an em
dash, and `phaseChain` (`tapeEvent.ts:232-236`) is written for it. So the
runtime handles a value the type says cannot arrive.

Low blast radius today, because the writer at `core/models.py:792` always builds
a list, so no stored row is null. It matters because the type is the contract a
later consumer reads before writing a `.map()` over it.

**Fix, one character:**

```ts
// types/events.ts:511
- transitions: [string, string][];
+ transitions: [string, string][] | null;
```

## B3 [MINOR] `tasks/signal-redesign-implementation-plan-2026-08-22.md:2988-3005` vs `:3941-3942` - "the tape is LIVE" is a P7 precondition with no owner, and P6 closes reading it as "merged"

P7 precondition 2 is *"P6's dashboard tape **is live**, so an emission traces
back to the episode that caused it without anyone opening a database."* The
P6 heading at `:3920-3921` says P7 will not flip the flag *"until this phase is
done"*.

The phase's own measurement at `:2988-3005` is that **none of the sixteen P6
commits are in the running image** (image `2026-08-26T06:24:58Z` from
`98c2488c`; five P6 shas each measured `in-image=False`), so the production
process runs the P5 tree without the broadcast seam. The block closes that
paragraph with *"A later rebuild picks them up; nothing blocks one."*

That sentence is the whole of the ownership. There is no numbered step, no
owner and no verification command, and P6's `NEXT` list (`:3289-3342`) ends at
the review with no deploy item. So the phase closes with precondition 2 unmet
while reading as done, and the risk is precisely that P7 checks its own
precondition list against "P6 complete" rather than against the image.

This is a different reading of the request rather than a defect: "done" was read
as merged, and the authority wrote "live". It is also the reading with the
larger cost, because the deploy is what makes the F1 fix effective too - the F1
blocker fires on the deploy that ships P6, and both are still ahead of the
image.

**Fix.** Add the deploy as an explicit numbered P6 step (or a P7 step 0) with
the binary check written for a cold reader:

```powershell
$img = docker image inspect booksmart-booksmart --format '{{.Created}}'
git merge-base --is-ancestor 4b228292 (git rev-parse HEAD)   # the P6 head is in the tree
# then, after the deploy, re-read $img and confirm it is later than the P6 head's commit date
```

and state which of P6 or P7 owns running it.

## B4 [MINOR] `tasks/signal-redesign-implementation-plan-2026-08-22.md:3186` - the execution record says "a three-entry alias table"; the shipped table has two entries

`:3186` reads *"A **three-entry** alias table resolved inside `passesSide`,
rather than a branch on the kind."* The shipped code is
`tapeFilter.ts:31`:

```ts
const SIDE_ALIASES: Readonly<Record<string, SideFilter>> = { LONG: 'BUY', SHORT: 'SELL' };
```

Two entries. The mutation record immediately below (`:3196-3198`, M1 `SHORT`
mapped to `'BUY'`, M2 the lookup dropped, M3 an aliased side always passes) is
consistent with a two-entry table, so the likeliest reading is that the record
miscounted rather than that an entry was removed after the mutation pass. I
cannot separate the two without `git`.

It matters because a resume reading `:3186` will look for a missing third alias
and either add one (widening the mapping vocabulary nobody asked for) or spend a
diagnosis proving it was never there.

**Fix.** Correct `:3186` to "a two-entry alias table", or if a third entry was
in fact dropped after the mutation pass, say which and re-run M1-M5 against the
shipped table.

---

## O1 [OPEN QUESTION] the provenance of `contract.test.ts:122-165`, the live-mock enum-fidelity block

That block rewrites the `LEVEL_REACTION` and `COB_SNAPSHOT` mock fixtures -
neither of which is EPISODE - and its header calls itself
*"§5 P6 Fix 5"*.

**Why it is a Q2 candidate.** If it landed inside this sprint's P6, it is
unrequested scope: it changes the mock vocabulary of two pre-existing event
types, and the P6 scope statement lists neither. Nothing in the P6 execution log
mentions it; greps of the whole implementation plan for `Fix 5`, `enum
fidelity`, `S1_CONFIRMED` and `COB_SNAPSHOT` return no relevant hit, and the
step 5 record at `:3137-3170` describes only the EPISODE mock, the orphaned
`useOrderflowHistory.test.tsx:297` and the comment triage.

**Why I lean the other way.** "§5 P6" in this codebase refers to the FRONTEND
plan's P6, not this sprint's. `tapeFilter.ts:1` cites "§5 P6, single sticky row"
for the filter row itself, `orderflowStats.ts:2` cites "§5 P6, pinned formulas",
and `frontend/scripts/headless-p6.mjs` exists - all of that predates this
sprint. The block's subject, the HELD/BROKEN terminal path, is a
`LEVEL_REACTION` feature of that earlier phase.

**How to settle it in one command**, since I cannot run one:

```powershell
git log --oneline -1 -L 122,165:frontend/src/services/mock/fixtures/contract.test.ts
```

If the sha is one of the sixteen P6 shas, it is unrequested scope and belongs in
the phase record; if it predates `273829d3`, this entry closes as pre-existing
and no action follows.
