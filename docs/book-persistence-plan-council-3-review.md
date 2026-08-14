# Council gate 3: `tasks/book-persistence-plan.md` rev 3

**Artifact under review:** `tasks/book-persistence-plan.md` rev 3, 1,898 lines, at commit `c0f631f`.
**Date:** 2026-08-14. **Repository head:** `9fa3040`. **Baseline claimed by the plan:** `458cfd1`
(verified to exist: `458cfd1 2026-08-14 tasks(lessons): an unexplained exit code is not a footnote`).

**Council composition.**

| Leg | Model | Effort | Status |
|---|---|---|---|
| A | Opus 5 (1M context), blind | max | complete, written to this file before leg B was dispatched |
| B | `gpt-5.6-sol` via the Codex companion | `xhigh` | see section 2 |

**The effort question, answered explicitly because the operator asked for it.** The agent definition
specified `--effort high` until today, and gate 2 therefore ran one tier below the recorded routing
without anything in its output naming the tier. This gate's dispatch line is recorded verbatim in
section 2 along with the returned output, so the tier that produced leg B is checkable from this file
rather than from memory.

**Checkpoint discipline.** Section 1 was written to disk in full before the Codex dispatch was made.
Section 2 is Codex's output appended verbatim on return. Section 3 is the consolidation, written last,
and it refutes findings from both legs including leg A's own.

**Prior gates.** Rev 1 rejected by gate 1 (36 findings, 10 blockers). Rev 2 rejected by gate 2
(34 findings: 7 blockers, 16 majors, 10 minors).

---

## 1. Leg A: Opus blind review

Written before any Codex output existed. Every line citation below was opened with `Read` or matched
with `Grep` at the stated revision; every arithmetic claim was re-derived rather than repeated.

### 1.1 The job this gate has that the previous two did not

The operator's specific instruction was to audit rev 3's clause verdict table mechanically rather than
read it. The table is at `tasks/book-persistence-plan.md:176-268`, in two sections: nine rows for
rev 1's inherited POC notes at `:191-199`, and thirty-eight rows for rev 1's Part A at `:205-242`. Its
own tally at `:244` reads **"Counts: 47 clauses. 35 Keep, 4 Keep-restored, 7 Supersede, 1 Drop."**

That tally is internally consistent. 9 + 38 = 47, and the four verdict categories reconcile to 47 when
the rows are counted. So the table is not sloppy arithmetic. The defect is one level down, in what the
rows point at, and it takes walking `docs/rev1-part-a-reference.md` line by line to see.

**Answer to (a), is 47 the real clause count.** No. It is a count of rev 3's own roster rows. Rev 1's
inherited POC section (`docs/rev1-part-a-reference.md:8-24`) carries **eight** bullets, D3, D4, D6, D7,
D8, D9, D17, D19, plus the D14 non-conflict note at `:26-30`, so nine items. Rev 3's POC section also
has nine rows, but the correspondence is not one to one: it **merges** D17 and D19 into a single row
(`:198`) and **adds** a D10 row (`:197`) that rev 1 never inherited. The merge and the addition cancel
numerically, which is what makes the count look clean. On the Part A side the collapse is much larger
and is covered under (b) below.

**Answer to (b), does every Keep appear in rev 3 with its content intact.** Mostly yes on content, but
the table cannot be used to check that, because for eleven of its seventeen decision rows the number in
the column headed "Rev 1 clause" is **rev 3's own** A-D number, not rev 1's. This is finding O-B4 and
it is the central result of this gate. Two Keeps are demonstrably false as written (O-B2, O-B3).

**Answer to (c), does every Supersede and the single Drop carry a reason that survives contact with the
code.** The seven Supersedes do, and their reasoning is good; the `A-D9` Supersede at `:213` in
particular is correct and settles a dispute in rev 2's favour. **The single Drop does not** (O-B2): it
names a decision number whose actual content rev 3 still uses.

**Verdict on the method.** It is not decorative, and I want to be precise about that because the
operator set it as the blocker condition. The thirty-eight Part A rows carry real, mostly accurate
content, and the four Keep-restored rows genuinely restore things rev 2 lost. What failed is the
**instrument**: the table cannot be used to verify the claim it exists to support, because its key does
not resolve to rev 1's clauses. And it demonstrably hid two real changes behind the word "Keep", one of
which is the subject of blocker BL1. So the remedy is to rebuild the table, not to rebuild the plan.

### 1.2 Blockers

---

**O-B1 [blocker] `src/booksmart/main.py:5774-5776`, with `:6217-6225` - the BL1 fix leaves a third path
unaddressed, and the failure is silent data loss rather than a crash.**

Rev 3's A-D18 (`:1109`) and A4 step (`:1551-1555`) prescribe: widen the construction gate to
`postgres_ready and feed_mode == NATS and (recorder_enabled or heatmap_store_enabled)`, assign to a new
local `writer`, then bind

```
batch_writer   = writer if settings.recorder_enabled      else None
heatmap_writer = writer if settings.heatmap_store_enabled else None
```

and "Replace `batch_writer.stop()` at `:6218` with `writer.stop()`."

I counted the gates as instructed. There are seventeen `batch_writer is None` reads, four
`batch_writer is not None` reads at `:1469, 3996, 4903, 4922`, one at `:4679`
(`writer_add=(batch_writer.add if batch_writer is not None else None)`), and two more at `:5775` and
`:6217`. All of them are inside `async def main()` (`:1692-6245`). Rev 3's claim that the binding makes
rev 2's assertion true by construction **holds for every data-path gate**. It does not hold for the
two lifecycle gates, and rev 3 addresses only one of them.

The one it misses:

```python
# main.py:5774-5776
batch_writer_task = (
    asyncio.create_task(batch_writer.run()) if batch_writer is not None else None
)
```

`BatchWriter.run()` (`recorder/batch_writer.py:234-255`) is the only driver of `flush_once()`. It also
creates `self._flush_event` and sets `self._loop`. With `recorder_enabled=False` and
`heatmap_store_enabled=True`, `batch_writer is None`, so no task is created and `writer.run()` never
executes. `add()` (`:192-206`) then does this:

```python
accepted, should_flush = self._enqueue(table_key, row)
if not accepted:
    if self.on_loss is not None:
        self.on_loss(table_key, [row], kind="overflow")
    return False
if should_flush and self._flush_event is not None:
    self._flush_event.set()
return True
```

`self._flush_event is None`, so the wake is skipped without error and `add()` returns `True`. Rows
accumulate in a `deque(maxlen=queue_max_rows)` that nothing drains. At
`recorder_queue_max_rows: int = 50_000` (`config.py:529`) and the plan's own measured row rate of
1.332 rows/s/product across three products, the queue fills in roughly three and a half hours, after
which `_enqueue` (`:169-190`) returns `(False, False)` for every subsequent row forever and every
column is lost through the overflow callback. Nothing raises. The store looks enabled, the flag is on,
the sampler runs, and the table stays empty.

The half it does address is also incomplete. `writer.stop()` is prescribed as a replacement for
`batch_writer.stop()`, but the call site is inside a guard rev 3 does not mention:

```python
# main.py:6217-6225
if batch_writer:
    batch_writer.stop()
    if batch_writer_task:
        try:
            await asyncio.wait_for(batch_writer_task, timeout=5.0)
```

Changing the callee inside `if batch_writer:` leaves `writer.stop()` unreachable on exactly the
configuration the fix exists to support. So the writer is neither started nor stopped.

**Why this is a blocker and not a major.** Rev 3 explicitly argues that its version is superior to
gate 2's prescribed fix *because* the downstream sites gate on `batch_writer is None` rather than on
the flag. That argument is right, and it is right about `:5775` and `:6217` too: those sites gate on
`batch_writer is None` and the binding therefore turns them off. The plan reasoned about the property
correctly and then enumerated the affected sites incompletely, which is the failure mode that survives
review. A4's five red tests do not catch it either: they assert `heatmap_writer is not None`,
`batch_writer is None`, `batch_writer is heatmap_writer`, `capture_recorder`/`coverage_tracker` are
`None`, and that the sampler started (`:1535-1549`). None asserts that the flush loop runs, and none of
the four stated mutations is "do not start `run()`".

**Suggested fix.** The lifecycle is an ownership question, not a `is None` read: name `writer` as the
owner of both `run()` and `stop()` and bind the task to `writer is not None`, not to `batch_writer`.
Concretely, `writer_task = asyncio.create_task(writer.run()) if writer is not None else None` at
`:5774`, and `if writer:` at `:6217` with the task await keyed to `writer_task`. Then add a sixth red
test to A4: with `recorder_enabled=False, heatmap_store_enabled=True`, a row added through
`heatmap_writer` reaches the database, with the mutation "do not start the flush loop" killing it. That
mutation is the one that matters, because it is the only one that distinguishes a bound name from a
running loop.

---

**O-B2 [blocker] `tasks/book-persistence-plan.md:196` - the table's only Drop names the wrong decision,
and the decision it names is in active use in rev 3.**

Row `:196` reads: `| POC D9, the palette | **Drop** | It is a rendering decision and this plan draws
nothing. R1 owns the renderer |`.

The palette is **POC D18**, at `docs/heatmap-poc-plan.md:854`: "**D18. Palette: one intensity ramp on
`bid + ask`, no side hue, for the POC.**"

**POC D9** is at `docs/heatmap-poc-plan.md:555`: "**D9. Saturation is flagged, not silent.** A level
above 65,535 clamps and sets bit2." Rev 1 inherited it verbatim at
`docs/rev1-part-a-reference.md:22`: "**D9**: a level above 65,535 clamps and sets the SATURATED bit.
Do not invent a second threshold."

Three consequences, all checkable:

1. **The Drop's stated reason is false of the clause it names.** D9 is not a rendering decision. It is
   a wire-format invariant about what happens when a level exceeds the range of a `uint16`.
2. **D18 was never a rev 1 clause**, so the Drop drops something rev 1 did not inherit, and the row
   inflates the 47 count by one.
3. **Rev 3 uses D9 and contradicts its own table.** BKH2 packs sizes as `uint16` (A-D9 at `:1100`, the
   frame at `:1130-1154`), so the 65,535 clamp is live. A-D25 (`:1116`) states "**SATURATED (bit2),
   SUSPECT (bit3), DIVERGED (bit4) and RESYNC (bit0) are ORed** across sources". The table says D9 is
   Dropped; the decision that reads the coarse-tier header semantics says bit2 exists and is ORed. Rev
   1's "Do not invent a second threshold" instruction is the one clause here that could actually be
   violated by an implementer, since 65,535 is not the only defensible clamp point for a mean-over-four
   rollup, and it now carries no verdict at all.

There is a second, milder instance of the same mislabel in the same section. Row `:191` reads "POC D3,
2,400-column ring at 50 ms = 120 s". The 2,400-column ring is **D17**
(`docs/heatmap-poc-plan.md:815`, "Texture and ring sizing"). **D3** (`:455`) is "Sampler placement and
cadence. New package `src/booksmart/heatmap/` with `column.py` (pure encoder), `sampler.py`
(`ColumnSampler`), `divergence.py`." Rev 1 inherited D3 as the package layout at
`docs/rev1-part-a-reference.md:8-9`. So D3's real content is unverdicted and D17's is verdicted three
times, at `:191`, inside `:194` (`texRows = 2048` is D17, not D7) and at `:198`. D3's content does
survive in rev 3 (`:1833` names `src/booksmart/heatmap/`), which is why this half is milder, but it
survives by luck rather than by the audit.

**Suggested fix.** Restore a D9 row with a Keep verdict and the "do not invent a second threshold"
instruction attached, since A-D25 already relies on it. Either drop the D18 row entirely or relabel it.
Relabel `:191` to D17 and add a D3 row for the package layout.

---

**O-B3 [blocker] `tasks/book-persistence-plan.md:1114` (A-D23) - the decision claims to adopt POC D22
verbatim and then states the opposite of its resynchronise branch, on a rule rev 1 pinned with an
explicit mutation.**

A-D23 reads: "**The sampler clock is POC D22's, adopted verbatim** ... A negative interval means the
loop is behind, and it **emits the missed column(s) immediately rather than sleeping**."

POC D22 is at `docs/heatmap-poc-plan.md:915-943`. It has three branches, not two. When `delay > 0` it
sleeps. When `-period < delay <= 0` it emits immediately without sleeping, which is what A-D23
describes. When `delay < -period` it **resynchronises**, with the in-code comment "Resynchronise to the
clock rather than emitting a burst of back-dated columns", and the surrounding prose pins the
behaviour: "a jump forward of 1 s produces **one** column at the new index, not 20 back-dated ones".

Rev 1 carried the same rule as a step with a mutation. `docs/rev1-part-a-reference.md`, A4 step 8:
"a stalled loop emits at the current bucket and **does not backfill** the skipped ones ...
**Mutations:** backfill skipped buckets (test 2 fails)".

So A-D23's sentence is correct for a small negative delay and **wrong for a large one**, and the
plural "column(s)" is precisely the burst POC D22 exists to prevent. An implementer working from the
decision row, which is what a decision row is for, writes the backfill. Two things make this worse than
a wording slip:

- A-D23 names the test it copies: `docs/heatmap-poc-plan.md:1511`,
  `test_a_one_second_clock_jump_emits_one_column`. The test's own name asserts one column. Implemented
  as the decision text reads, the copied test fails, so the plan's own red-first step produces a
  contradiction at A2 rather than at review.
- The verdict table row for it, `:233`, reads "A2, the sampler | **Keep, with the clock named** | Rev 1
  did not name a clock and neither did rev 2; A-D23 adopts POC D22's (gate 2 BL4)". So the audit
  records the clock as adopted, and the inversion sits one hop away inside the decision.

**Why the audit missed it.** Rev 1's A1 to A6 contain **seventeen numbered steps**
(`docs/rev1-part-a-reference.md:176-306`). Rev 3's verdict table collapses them into six rows,
`:232-237`. A4 step 8 is inside that collapse. This is the mechanism the operator asked me to look for,
demonstrated: the merge is what let a step-level rule be inverted under a step-level Keep.

**Suggested fix.** Restate A-D23's second sentence with all three branches, or delete the paraphrase
and cite `docs/heatmap-poc-plan.md:915-943` as the normative text. Carry rev 1's mutation ("backfill
skipped buckets") into A2 alongside the copied clock-jump test, because the copied test alone does not
kill a backfill that only fires on a jump larger than one period.

---

**O-B4 [blocker] `tasks/book-persistence-plan.md:205-242` - the column headed "Rev 1 clause" is keyed
to rev 3's own A-D numbers on eleven of seventeen decision rows, so the table cannot perform the audit
it exists to perform; and it records rev 3's rejection of rev 1's A-D13 as "Keep".**

Rev 1's operative decision table is `docs/rev1-part-a-reference.md:89-103`, A-D1 to A-D15. Setting rev
3's rows beside it:

| Row | Rev 3's label | Rev 1's clause under that number | Match |
|---|---|---|---|
| `:205` | A-D1, 1 s base tier | base tier 1 s | yes |
| `:206` | A-D2, powers-of-four ladder | five tiers powers of four | yes, but see O-m5 |
| `:207` | A-D3, buckets aligned to absolute epoch seconds | MEAN with a FIXED divisor of 4 | **no** |
| `:208` | A-D4, sampler-side rollup | precomputed by the sampler | yes |
| `:209` | A-D5, fixed divisor with a missing source | 6 bytes per level, ascending by offset | **no** |
| `:210` | A-D6, no continuous aggregate | the band as a CLIP on absolute ticks | **no** |
| `:211` | A-D7, `public.heatmap_columns` | `public.heatmap_columns` | yes |
| `:212` | A-D8, the band as a clip on absolute ticks | BKH2, sparse, 32-byte header | **no** |
| `:213` | A-D9, frame layout, 32-byte header, `72 + 6N` | read path as a new WS action | **no** |
| `:215` | A-D10, the `mid` fallback chain | server picks the tier, `MAX_COLUMNS = 2600` | **no** |
| `:216` | A-D11, `scale_ref` | the ring/store join and `t_join` | **no** |
| `:217` | A-D12, band width recorded on the row | one retention setting plus compression | **no** |
| `:218` | A-D13, retention and compression by the migration | reuse `batch_writer`, hoist out from under `recorder_enabled` | **no** |
| `:219` | A-D14, base64 inside the JSON reply | persist UNSEEDED and UNCONFIRMED as-is | **no** |
| `:220` | A-D15, a byte budget as well as a column budget | `mbp_snapshots` left alone | **no** |
| `:221` | A-D16, `tick_size` through `products/registry.py:57` | rev 1 has no A-D16 | **no** |

Eleven mismatches plus one number that does not exist in rev 1. The content descriptions do mostly
correspond to real rev 1 clauses scattered across rev 1's two decision tables and its prose sections,
so the table is a **rev 3 decision roster annotated with rev 1 commentary**, not a walk of rev 1's
clauses. As a roster it is useful. As the audit instrument the operator was asked to trust, it does not
work, because you cannot look up a rev 1 clause in it.

**The load-bearing instance, and it lands on BL1.** Rev 1's A-D13
(`docs/rev1-part-a-reference.md:101`) reads: "**Reuse `recorder/batch_writer.py`. Hoist the
`BatchWriter` construction (`main.py:1850-1861`) out from under `settings.recorder_enabled`, leaving
`CaptureRecorder` and `CoverageTracker` under it.** ... The condition becomes `postgres_ready and
feed_mode == NATS`." That is, near enough word for word, the fix gate 2's BL1 prescribed and rev 3
argues against, and rev 3 is **right** to argue against it: the naked hoist makes `batch_writer`
non-None with `RECORDER_ENABLED=false` and silently opens about twenty write paths. But a reader
auditing the table for "what happened to rev 1's A-D13?" reads row `:218` and finds "**Keep**". The one
rev 1 clause rev 3 substantively overrides is recorded as kept, under its own number, in the table
whose job is to prove nothing was lost.

A second instance is O-M3 below (A-D14, a reversal recorded as a Keep). Two independent instances in
one table is what moves this from a labelling nit to a blocker: the instrument fails in the exact case
it exists to catch.

**Suggested fix.** Re-key the Part A section to rev 1's numbers, walking
`docs/rev1-part-a-reference.md:89-103` top to bottom, and add rev 3's own number as a separate
"lands in" column. Rev 1's A-D13 then gets an explicit **Supersede** row carrying rev 3's reasoning,
which is good reasoning and currently appears nowhere in the table.

### 1.3 Majors

**O-M1 [major] `:227-231` - three of rev 1's five success criteria have no verdict row, and two rows
verdict criteria rev 1 did not have.**

Rev 1's five (`docs/rev1-part-a-reference.md:70-83`): (1) the hypertable exists with compression and
retention applied and `reconcile_retention_policies` reports it at startup; (2) after one hour, five
tiers in the ratio 3600 : 900 : 225 : 56 : 14 per instrument; (3) a 3-day request returns tier 4, at
most 2,600 frames, byte-identical round trip; (4) the weekend check; (5) the `dropped` column populated
and reported.

Rev 3's rows: "three days readable", "LOD tiers selectable", "the size budget holds", "the weekend
test", "the join is seamless". Rev 1's (1), (2) and (5) are absent; "the size budget holds" and "the
join is seamless" are not rev 1 criteria. Criterion (2) is the one with a falsifiable number in it and
it is also the one the harness blocks (see O-M2), so its absence from the audit is not neutral.

**O-M2 [major] `scripts/test_migrations_timescale.ps1:217-219, 238-240, 350` - the A3 step 5 operator
handoff is stated but not finished, against this repository's own standard for a rule-forced handoff.**

`Assert-0022Applied` hard-codes `'0022'` at `:217-219` and `Assert-0022Reverted` expects `0021` at
`:238-240`, called at `:350`. The repository's migration head is `0034`. So the harness has been red
since `0023` landed, for a reason that has nothing to do with this work, and A3 step 9 (which is rev 1
success criterion 2) cannot run until it is repaired.

Rev 3 correctly declines to fix it inline: AGENTS.md forbids autonomous bug fixes and this is somebody
else's defect. But the same file requires a rule-forced handoff to arrive **finished but unapplied**,
with "root cause, the exact change, the test that pins it, so the operator's decision is one word
rather than a new sprint". Rev 3 gives the root cause and names the repair in prose; it does not write
the change. The change is small enough that not writing it is the residue the rule names: parameterise
both functions on a `$Revision` argument, or read the expected head from `alembic heads` so the assert
tracks the tree instead of a literal.

**My judgment, since the operator asked for one:** the handoff is correctly *raised* and incompletely
*finished*. It blocks success criterion 2 only, so it does not block starting A3. It should be closed
before A3 step 9, not before A3 step 1.

**O-M3 [major] `:219` - A-D14 reverses rev 1's transport claim, correctly, and the table records it as
"Keep".**

Rev 1's A-D9 (`docs/rev1-part-a-reference.md:97`) argues for the WebSocket action over HTTP partly on
"msgpack encoding that carries `bytes` natively". Rev 3's A-D14 says base64 inside the JSON reply,
because "the WebSocket reply path is string-typed end to end".

**Rev 3 is right and rev 1 was wrong.** `_send_reply` (`server.py:1253-1277`) builds a `dict` and then
`message = json.dumps(reply)` at `:1267`. The reply is a JSON *string* before it reaches any transport
choice. `_encode_binary` (`:619-627`) is `msgpack.packb(json.loads(json_message), use_bin_type=True)`,
a transcode of that string, and `_send_to_client` (`:629-638`) picks between the string and the
transcode per client. Raw `bytes` cannot survive `json.dumps` at all; it raises
`TypeError: Object of type bytes is not JSON serializable`. So msgpack never sees a `bytes` object on
the reply path, and rev 1's stated reason for A-D9 is false.

The finding is that a reversal of this size is filed as **Keep**. The right verdict is Supersede with
exactly the reasoning above, which would also have caught rev 1's error explicitly rather than
silently. Second-order consequence, unstated anywhere: base64 costs 4/3 on the wire, and A-D20 sets
`heatmap_store_max_read_bytes: int = 8388608`. Whether that budget is measured before or after the
expansion is not stated, and it changes the effective column count by 25 percent.

**O-M4 [major] `:1189-1237` and A-D24 - the column budget and the byte budget are both stated and no
precedence rule exists between them.**

A-D24 (`:1115`) selects the tier against `max_columns` (default 2600, clamped `[200, 4096]`) and issues
`ts > from_ms AND ts <= to_ms ORDER BY ts DESC LIMIT n`. A-D15 is retained as "a byte budget as well as
a column budget" and A-D20 gives the byte budget a number. At the measured occupancy the two never
collide: a frame is `40 + 4 * 203` = 852 bytes, so 2,600 frames is 2.2 MB raw and about 2.95 MB after
base64, inside 8 MiB. At maximal occupancy a frame is `40 + 4 * 1024` = 4,136 bytes, so 2,600 frames is
10.75 MB raw and 14.3 MB after base64, outside it. The reply carries `truncated` and `next_before`, so
the machinery to answer exists, but nothing says which budget trims the result, whether `truncated` is
set by the byte trim as well as the column trim, or whether `next_before` is recomputed after a byte
trim. A paging cursor computed from a column-trimmed result and then applied to a byte-trimmed one
skips columns.

**O-M5 [major] `:1112` and A3 step 7 - four `monitoring/service.py` citations are stale, and they were
already stale in rev 3's own tree.**

A-D21 cites `_HYPERTABLE_SIZE_TABLES` at `:232-241`, `self._thresholds` at `:279-288`, the gauge at
`:632-647` and the growth computation at `:707-710`. At HEAD the real anchors are `:265-274`, `:312`,
`:687` and `:751-753`, about 33 lines down. This is not drift since rev 3 was written: `git show
339bed7:src/booksmart/monitoring/service.py` has them at `:232`/`:279`, and `git show
c0f631f~1:src/booksmart/monitoring/service.py`, which is rev 3's own parent, already has them at
`:265`/`:312`. So the citations were copied forward from rev 1 or rev 2 without being re-checked.

This matters more than a normal stale citation because A3 step 7 is an edit prescribed **by line
number** into a tuple and a threshold list, and `:232-241` in the current file is inside a different
construct. Every other anchor block in the plan checks out, which is what makes this one worth naming:
`main.py:1086-1106`, `:1850-1861`, `:2195`, `:4277`, `:4305-4311`, `:5509`, `:5883`;
`server.py:194-201`, `:458`, `:466`, `:619-627`, `:629`, `:1126`, `:1253`, `:1279`;
`batch_writer.py:76`, `:192`, `:437-438`; `docker-compose.yml:2`, `:65`, `:104`;
`alembic/versions/0013_data_repository.py:105-129`; `scripts/deploy.ps1:477-559`;
`tests/test_coverage_audit.py:84`, `:155`, `:171`, `:188`, `:222`, `:243`;
`scripts/test_migrations_timescale.ps1:33-43`, `:86-102`. All verified correct.

**O-M6 [major] `:1086-1106` - `_retention_policy_targets` returns twelve rows, not eleven, and A3 step
3's red test asserts the count.**

I read the function and counted: `trades`, `bbo_quotes`, `mbp_snapshots`, `options_trades`,
`large_trade_alerts`, `large_trade_followthroughs`, `svi_alerts`, `uoa_events`, `delta_metrics`,
`session_cvd`, `svi_metrics`, `options_strike_data`. That is twelve, so the post-change count is
thirteen. `config.py:535` and `:541-550` carry eleven `retention_*_days` fields, which is probably
where the eleven came from; the mapping between settings fields and policy targets is not one to one.
A red test written to the wrong number fails for the wrong reason on its first run, which is the one
run whose failure mode the red-first discipline depends on being legible.

**O-M7 [major] `:1112` - the 8 GiB ceiling is derived from uncompressed row arithmetic while the gauge
it is compared against reads compressed on-disk size.**

I re-derived every figure in A-D21 and they are exact. Rows per second per product is
`1 + 1/4 + 1/16 + 1/64 + 1/256 = 1.33203125`, so 115,088.4 rows/day/product and 345,265 rows/day across
three products. At the measured N = 203 a frame is `40 + 4 * 203` = 852 bytes and the total is
0.3048 GiB/day, matching the plan to four decimals. At N = 1024 a frame is 4,136 bytes and the total is
1.3608 GiB/day, again matching, which implies about 96 bytes of row overhead. Seven days at N = 203 is
2.134 GiB and 8 / 2.134 = 3.75x. Three days maximal is 4.082 GiB. Seven days maximal is 9.525 GiB. Every
number in the plan reconciles.

What none of it accounts for is that A-D13 creates a **compression policy at one day**, and Timescale's
`hypertable_size()`, which is what `db.hypertable_size.heatmap_columns` reports, returns actual disk
bytes. So six of every seven days in the steady state are compressed when the gauge reads them, and the
threshold was computed as if none of them were. If compression achieves even 2x on packed `bytea` the
effective sensitivity of the alarm drops by a similar factor, and the plan's own risk row
("Timescale compression on a `bytea` column", `:240`, Keep, unchanged) records that the compression
ratio is unknown. The ceiling is not wrong, it is looser than its arithmetic claims.

**My judgment on the operator's second handoff question, whether a ceiling the maximal case exceeds is
defensible.** Yes, and rev 3's argument for it is sound: N = 1024 means all 1,024 rows occupied on both
sides continuously for a week against a measured 203 and 192, which is a runaway rather than a design
case, and an alarm that cannot fire on a runaway is not an alarm. The 3.75x headroom over the real
steady state is generous enough that retention failure, a widened band or a changed ladder all trip it.
The gap is the compression point above, not the choice of 8 GiB. State the threshold as
"uncompressed-equivalent" or measure the ratio once at A4 and re-derive.

**O-M8 [major] `:238-240` - four of rev 1's seven risks have no verdict row, and one of them silently
downgrades A5's implementation effort.**

Rev 1's risk list is `docs/rev1-part-a-reference.md:308-332`, seven bullets. Rev 3 verdicts three: the
partial bucket, the band width, and `bytea` compression. Unverdicted, and two of the four matter:

- "**`xhigh` required for A3, A4 and A5** ... A5 edits the shared WebSocket message loop." Rev 3's
  Ordering recommends A3 and A4 at `xhigh` and does not name A5. So a stated effort requirement on the
  step that edits the shared message loop was dropped without a verdict. This is the same shape as
  O-B3: a rev 1 clause disappearing through a section the audit sampled rather than walked.
- "**The RTH depth-rate multiplier is UNMEASURED** (§65.3 states this explicitly). Every figure in the
  sizing table is derived from an overnight ETH sample." Every figure in O-M7 above rests on N = 203 and
  N = 192.3, and `docs/heatmap-feasibility.md:6415-6450` (§64) records that sample as 05:05 to 05:17
  ET. §67 (`:6777-6844`) measures the open at 2.14x on NQ and 1.95x on GC on the `scale_ref` metric.
  The sizing section does carry the maximal case, so the risk is bounded, but rev 1 named it as a
  standing caveat on every number and rev 3's audit does not record it either way.

**O-M9 [major] `docs/rev1-part-a-reference.md:107` - `heatmap_band_ticks` is removed with no verdict
row, and it is the setting rev 1 justified twice.**

Rev 1's "Three settings only" is `heatmap_store_enabled`, `heatmap_band_ticks: int = 512`,
`retention_heatmap_days: int = 7`. Rev 3's A-D20 (`:1111`) also has three settings, but they are
`heatmap_store_enabled`, `heatmap_store_max_read_bytes` and `retention_heatmap_days`. The band width
stops being configurable and becomes the literal 512 inside A-D8 and A-D25.

That is a defensible decision, and the substitution is probably right given the read budget is a real
need. But it is a change to a rev 1 clause with no row, and rev 1 justified the setting twice: A-D6
argues that absolute keying means "**widening the band later needs no migration and invalidates no
stored row**", which is only a live property if the width can be changed, and POC D7 states plainly
that 1024 is "assumed on no evidence". §64.2 additionally warns the depth figure is a lower bound
because the probe was unseeded. So the one quantity the design admits it guessed is the one that lost
its adjustment.

### 1.4 Minors

- **O-m1** `:212`, `:213` - `docs/heatmap-feasibility.md:6500` is used twice as the anchor for §65.5.
  `:6500` is §65's own header line, so `§65 at :6500` is correct under the plan's convention and
  `§65.5 at :6500` is not; §65.5 begins at `:6628` and the 4-byte sentence is at `:6639`, which the
  plan cites correctly elsewhere.
- **O-m2** `:194` - the row folds `texRows = 2048` into POC D7. It is D17
  (`docs/heatmap-poc-plan.md:815-818`).
- **O-m3** `:1093` - the primary key moves from rev 1's `(instrument, tier, ts)` to `(ts, instrument,
  tier)` with `create_default_indexes => FALSE`, and no verdict row covers the reorder. The stated
  reason is that `MbpSnapshotModel` (`core/models.py:389-396`) "is the style to match", which replaces
  rev 1's access-pattern argument with a style argument. I worked the read cost through and it is
  acceptable: at 6-hour chunks the per-chunk row count across all products and tiers is about 86,316,
  so chunk exclusion on `ts` plus a scan is not pathological. Recording it because the change is real
  and unverdicted, not because I think it is wrong.
- **O-m4** A-D24 - "`LIMIT n`" never defines `n`. Presumably the clamped `max_columns`, but the rest of
  the decision is specified to the millisecond and this is not.
- **O-m5** `:206` - rev 1's A-D2 specified the ladder as "a module tuple `TIER_SECONDS` and **not** as a
  setting". The verdict row says "Keep, unchanged" and does not carry the not-a-setting half, which is
  the half that stops someone adding `HEATMAP_TIER_SECONDS` later.
- **O-m6** `:1118` - A-D27 names the POC Phase 1.4 tension (`iter_band` as producer at
  `docs/heatmap-poc-plan.md:1420-1432` while `:1431` requires per-column out-of-band drop counters)
  and correctly declines to fix another plan's document. But A2 and A7 then depend on the POC changing,
  and that dependency is not tracked anywhere as an external precondition. **This is the third dispute
  the operator left to me and my adjudication is in 1.5 below.**
- **O-m7** `:1113` - A-D22's citation of `capture.py:236-240` and the 55.1 msg/s figure is attributed to
  "`docs/heatmap-feasibility.md:6500`, §65", which is the section header rather than the paragraph. Same
  class as O-m1.
- **O-m8** `:197` - the POC D10 row is an addition rather than a verdict; rev 1's inherited list
  (`docs/rev1-part-a-reference.md:8-24`) does not contain D10.
- **O-m9** `:198` - POC D17 and D19 are merged into one row where rev 1 carried them as two bullets.
- **O-m10** The plan states the full suite as "5621 passed, 27 skipped, 0 failed at `458cfd1`" and
  451.89 s. I verified `458cfd1` exists and is dated 2026-08-14. I did not re-run the suite, so the
  count itself is unverified here; see section 3's "what I could not check".
- **O-m11** `docs/rev1-part-a-reference.md` is gitignored. **This is the operator's fifth dispute and my
  adjudication is in 1.5.**

### 1.5 The three disputes left to leg A to judge

**Dispute 1: is gate 2's prescribed BL1 fix incomplete?** **Yes, and rev 3 is right to reject it.**
Gate 2 prescribed rev 1's A-D13 hoist, whose condition is `postgres_ready and feed_mode == NATS`. That
makes `batch_writer` non-None with `RECORDER_ENABLED=false`, and I confirmed the consequence by
counting: seventeen `batch_writer is None` gates plus four `is not None` reads plus `:4679`'s
`writer_add` binding all flip from off to on, including the coverage audit path. Rev 3's diagnosis is
correct and its binding is the right shape. It is incomplete for the separate reason in O-B1, which is
about lifecycle rather than about the gates. So: gate 2's fix is wrong, rev 3's replacement is right in
principle and incomplete in enumeration.

**Dispute 2: is POC Phase 1.4 internally in tension, and does it matter here?** **Yes to the tension,
and rev 3 handles it correctly but leaves a tracking gap.** `docs/heatmap-poc-plan.md:1420-1432`
specifies `OrderBook.iter_band(lo_price, hi_price)` "walking `self._levels` once with no sort" as the
producer, and `:1431` requires "Count what the band drops (M4)". A band iterator cannot count what it
never yields, so the two cannot both be satisfied by that signature. Rev 3 names this at `:1118` and
adopts `get_resting_levels()` instead. I checked the cost of that substitution because it looked like it
might import a sort: `feeds/rithmic/order_book.py:293-305` is a plain dict walk with no sort and no cap,
returning `(price, side, total_size, age_seconds)`. So there is no hidden cost and the substitution is
free. The gap is only O-m6: A2 and A7 now depend on the POC plan being amended, and nothing tracks that.

**Dispute 3: does `docs/rev1-part-a-reference.md` being gitignored matter?** **No, and I want to be
specific about why, because the reflex answer here is the wrong one.** The file is fully derivable:
`git show 51aa017~1:tasks/book-persistence-plan.md` returns rev 1 whole, and the reference file is an
extract of its Part A. AGENTS.md's durability rule exists because a **gate report** lives only in a
context window and cannot be re-derived from the repository. This file can. Adding a `!docs/` negation
for it would also commit a derived artifact that duplicates content already in git history, which is
the accumulation the design principles argue against. The one thing worth doing is what rev 3 already
does: cite the recovery command in the plan so the next reader does not have to find it.

### 1.6 What leg A refuted

Adversarial refutation of my own candidate findings, stated because a review that refutes nothing has
not looked hard enough.

1. **"BL6 is not really answered; another interval rule survives."** Refuted. I searched the whole file
   for interval statements and A-D24, A-D26 and A-D17 all use `(from, to]` consistently. `next_before =
   oldest - 1` with `ts` on a whole-millisecond 1000 ms grid cannot skip a column. BL6's interval half is
   genuinely closed. (The reply-envelope half is O-M3 and O-M4, which is a different defect.)
2. **"The sizing table is wrong."** Refuted. Every figure reconciles to four decimals, as shown in O-M7.
   I found no arithmetic error anywhere in Part A.
3. **"`get_resting_levels()` imports a sort cost over `iter_band`."** Refuted at
   `order_book.py:293-305`.
4. **"`docs/heatmap-feasibility.md:6500` is a wrong citation."** Partly refuted. `:6500` is §65's header,
   so two of the four uses are correct; only the `§65.5` ones are wrong (O-m1).
5. **"The primary key reorder is a read-performance blocker."** Refuted by working the chunk exclusion
   through; downgraded to O-m3.
6. **"The 47 count is arithmetically wrong."** Refuted. 9 + 38 = 47 and the four verdict categories
   reconcile. The defect is in the rows' referents, not the tally.
7. **"A-D18 forgets to widen the outer construction gate, so the writer is never built."** Refuted:
   `:1109` and `:1551` both state `(recorder_enabled or heatmap_store_enabled)` explicitly. The real
   defect is narrower and is O-B1.
8. **"§45 is an undischarged STOP and Part A would persist a corrupted book."** Refuted.
   `docs/heatmap-feasibility.md:5218-5244` records "§46.5 §45 is fixed", shipped as `ca993d8`, with both
   collision tests red first on `main` reproducing §45.2's numbers.

### 1.7 The two operator-verified disputes, confirmed

Both hold, and I re-checked them rather than accepting them.

- **BL3's second half is false.** `scripts/test_migrations_timescale.ps1:86-102`, `Assert-0016Objects`,
  already asserts a per-table retention policy with an exact interval at `:94-95`
  (`(config->>'drop_after')::interval = INTERVAL '90 days'`) and exact-interval compression assertions at
  `:97-100`. Only the generic block at `:297-305` is weak, and A3 does not use it. Confirmed.
- **§65.5 specifies 4 bytes per level.** `docs/heatmap-feasibility.md:6639` reads "4 bytes per level as
  an int16 price offset plus a uint16 size". So rev 2's 4-byte entry matched the measurement record and
  rev 1's 6-byte entry departed from it, and rev 3's Supersede at `:213` is correct. Confirmed.

### 1.8 Leg A verdict

**FIX FIRST.** Four blockers, nine majors, eleven minors.

The plan's content is in good shape and materially better than rev 2. Part A's arithmetic is exact,
BL6's interval rule is genuinely closed, the Supersede reasoning is sound, and the red-first discipline
is real. Two things stop it being implementable as written: **O-B1**, which is a live silent-data-loss
path created by the fix for the previous gate's blocker, and **O-B4 with O-B2 and O-B3**, which together
show the verdict table cannot do the job it was added to do and has already hidden two real changes and
one inverted behaviour rule.

O-B1 alone would be fix-first. O-B2 and O-B3 are what the audit was supposed to catch and did not,
which is the operator's stated blocker condition met from the inside.

---

## 2. Leg B: Codex, raw output

Dispatch command, recorded verbatim before the call was made:

```
node "C:/Users/Tatenda Bwerinofa/.claude/plugins/cache/openai-codex/codex/1.0.4/scripts/codex-companion.mjs" \
  task --model gpt-5.6-sol --effort xhigh "<prompt, reproduced below>"
```

Flags are separate ARGV tokens before the positional prompt, so they are not swallowed into the prompt
string. **Effort: `xhigh`.** Output follows on return.

Revision 3 is not ready to implement from. I found 7 blockers, 6 majors, and 2 minors.

## Blockers

1. **Blocker, `tasks/book-persistence-plan.md:176-246`: the clause verdict table is not a clause-by-clause audit.**

   The 47 count is only the number of rows in the new table. A mechanical minimum count of revision 1 gives 58 units after deduplicating its repeated seven-row decision table:

   ```text
   inherited POC bullets  8
   D14 note              1
   scope consequences    2
   success criteria      5
   final decisions      15
   numbered steps       17
   risks                 7
   ordering steps        3
   total                 58
   ```

   The table merges 17 steps into six phase rows, two scope clauses into one, D17 and D19 into one, and three ordering steps into one. It also invents or misidentifies clauses:

   - Line 191 calls ring sizing POC D3. Actual D3 is sampler placement, paths, and cadence.
   - Line 196 calls the palette POC D9. Actual D9 is saturation; the palette is D18.
   - POC D10 did not appear in revision 1’s inherited list.
   - Revision 1 A-D3 was fixed-divisor mean, not epoch alignment.
   - Revision 1 A-D13 was the BatchWriter hoist, not retention.
   - Revision 1 A-D14 was seed-state persistence, not base64.
   - Line 185 promises first-column line references, but none exists.

   Several Keep rows also lack their claimed content: the D14 registry assertion, exact per-tier production ratio, repeated weekend stability check, and `HEATMAP_BAND_TICKS` setting are absent. The D4 Supersede rationale is false: 256 seconds not dividing one day evenly does not make a timestamp-derived `column_idx` undefined.

   Suggested fix: rebuild the audit using at least the 58 objectively delineated units, with one source line and one revision 3 counterpart per unit. Mark new revision 3 decisions as new rather than relabelling them as revision 1 clauses.

2. **Blocker, `tasks/book-persistence-plan.md:1067-1118, 1382-1385, 1693-1695`: Part A does not plug into the binding POC design.**

   `docs/heatmap-poc-plan.md:126-132` says Part A builds the D3/D4/D6/D7/D8/D9 paths and semantics, after which Phase 3 raises cadence and adds the live consumer. Revision 3 instead changes several of them:

   - POC D3 requires `column.py`, `sampler.py`, and `divergence.py`; revision 3 builds `codec.py`, `sampler.py`, and `repository.py`.
   - POC D4 requires `column_idx`; BKH2 replaces it with `reserved0`.
   - POC D6 requires dense BKH1; revision 3’s sampler emits sparse BKH2.
   - POC D8 requires 50,000 samples, recomputed every 200 columns; revision 3 substitutes 60 seconds.
   - POC Phase 1.4 requires `iter_band(...)` while also requiring out-of-band counts. The tension is real because an in-band iterator cannot count values it never yields. Revision 3 acknowledges the conflict but leaves the authority unchanged and chooses `get_resting_levels()`.
   - A `Uint16Array(2048)` represents 1,024 RG rows, not the POC texture’s 2,048 rows. POC Phase 3 still requires `mapColumnIntoScratch` before upload, so revision 3’s claim that the decoded array goes to `texSubImage2D` unchanged is false.

   Suggested fix: reconcile the POC authority first. Use a neutral logical column model, explicitly retain BKH1 plus D4 for the live path, encode BKH2 for storage, settle one producer contract capable of returning drop metrics, and rule the D8 policy in both documents.

3. **Blocker, `tasks/book-persistence-plan.md:1853-1858`: revision 3 silently removes the C-before-A correctness gate.**

   The measurement record says a Python-only restart produces an under-filled book and concludes, “A needs a correct book to sample, and C is what makes the book correct at startup” at `docs/heatmap-feasibility.md:6519-6532, 6653-6659`. Revision 3 instead says failed C2 does not stop A and calls flagged under-filled columns merely “less complete.”

   Flags make the corruption visible but cannot restore walls that were never captured. Persisting those columns makes an irreversible incomplete archive, contrary to the measurement record, which outranks the plan.

   Suggested fix: allow offline A1 through A3 work to proceed, but block A4 activation on successful reseeding. Proceeding without C needs an explicit operator ruling that accepts a permanently incomplete archive.

4. **Blocker, `tasks/book-persistence-plan.md:1109, 1532-1558`: the two-name BatchWriter fix protects recorder consumers but omits the shared lifecycle.**

   Counting `main.py` found exactly 25 direct gates, 17 `batch_writer is None` and 8 `batch_writer is not None`. Revision 3 is right that binding `batch_writer = None` protects those sites without editing all of them.

   It misses every shared path outside those gates:

   - `main.py:5775` at the plan’s tree still creates the flush task from `batch_writer.run()`. Heatmap-only mode therefore starts no flush loop.
   - Shutdown remains under `if batch_writer:` at `main.py:6217`. Replacing only the call with `writer.stop()` leaves the heatmap-only writer neither stopped nor awaited.
   - `MonitoringService` still receives `batch_writer`, so heatmap-only mode loses queue, drop, and write-error metrics.
   - `BatchWriter` defaults `on_loss=None`; `CoverageTracker` installs the callback. Revision 3 deliberately leaves `CoverageTracker` absent in heatmap-only mode, so A-D2’s claim that the writer already carries a loss callback is false.
   - The newly started sampler task has no scheduled cancellation or await. It can enqueue after the writer’s final flush.

   Suggested fix: initialize one shared `writer`, run and stop it through a shared `writer_task`, pass it to monitoring, define heatmap loss handling, cancel and await the sampler before stopping the writer, and add a heatmap-only run, flush, loss, and shutdown test.

5. **Blocker, `tasks/book-persistence-plan.md:1105-1115, 1629-1663, 1703-1713`: the history contract can change tiers while paging.**

   The 8 MiB byte cap can truncate before the column cap. Using the plan’s maximal frame:

   ```text
   frame bytes              40 + 4*1024 = 4136
   frames fitting 8 MiB     floor(8388608/4136) = 2028
   initial 10,000 s span    tier 1, 2500 four-second columns
   remaining span           about 1888 s
   next request             tier 0, because 1888 <= 2600
   ```

   A7 passes `next_before` back as a smaller `to_ms`, so the server recomputes tier from the shrinking span. The client then concatenates tier-1 and tier-0 pages, while the reply exposes one tier and one `tier_seconds`.

   The contract is also duplicated:

   - A-D14 omits `tier_seconds`, `tick_size`, and `row_count`.
   - A-D24 includes them.
   - A-D15 describes `max_columns = 4096` as a module constant.
   - A-D24 gives a request default of 2600 clamped to 4096.

   The active interval convention itself is otherwise consistent: `(from_ms, to_ms]`, newest-first query, then reverse. The failure is that the cursor does not preserve tier.

   Suggested fix: define one canonical envelope and distinguish `DEFAULT_MAX_COLUMNS=2600` from `MAX_COLUMNS=4096`. Add a separate paging cursor or opaque token that pins the originally selected tier and range. Test byte-cap pagination across multiple pages and assert one tier throughout.

6. **Blocker, `tasks/book-persistence-plan.md:1274-1280, 1436-1453, 1816-1819, 1873-1874`: the migration-harness handoff is not finished and the schedule violates its own STOP.**

   `python -m alembic heads` returned `0034 (head)`. The harness still embeds 0022 at `scripts/test_migrations_timescale.ps1:217-219` and 0021 at `:238-240`.

   A0 calls the exact repair a change to those two literals. A3 later correctly says that literal replacement is stale again at 0036 and proposes a different head-relative mechanism. It does not specify how the expected head and parent are derived.

   The gating is contradictory:

   - A3 says step 5, the prohibited harness repair, is gated on operator approval.
   - Ordering says only step 9 is blocked and schedules steps 1 through 8 before that approval.

   Thus the rule-forced handoff does not arrive with one exact viable change and the schedule authorizes applying it before the ruling.

   Suggested fix: specify a concrete algorithm using Alembic’s `ScriptDirectory` to obtain the single repository head and its `down_revision`, remove revision checks from the 0022 object assertion, and compare the database version before and after downgrade. Block both A3 step 5 and step 9 on the operator ruling.

7. **Blocker, `tasks/book-persistence-plan.md:1114, 1341-1344`: A-D23 states the opposite of the POC clock it claims to adopt verbatim.**

   POC D22 at `docs/heatmap-poc-plan.md:939-943` skips and resynchronizes when more than one period late, specifically to avoid a burst of back-dated columns. Revision 3 says a negative delay emits the missed columns immediately.

   That would stamp repeated samples of the current book at historical bucket closes after a stall. A2 tests only a one-period jump, so it does not pin the multi-period branch.

   Suggested fix: copy D22’s skip and resynchronize branch and add a multi-period clock-jump test asserting no burst or backfill.

## Majors

8. **Major, `tasks/book-persistence-plan.md:1212-1223, 1505-1521`: gate 2 M10 is only partly answered.**

   The migration now enables compression and restores `compress_segmentby`, but it never sets `timescaledb.compress_orderby = 'ts DESC'`. `Select-String compress_orderby` returned zero matches. Gate 2 explicitly identified both `segmentby (instrument, tier)` and `orderby ts DESC` as the lost layout.

   The proposed harness only checks for a compression job, not the compression layout.

   Suggested fix: add `timescaledb.compress_orderby = 'ts DESC'` to migration 0035 and assert both compression settings in `Assert-0035Applied`.

9. **Major, `tasks/book-persistence-plan.md:1095, 1116`: coarse accumulators are both cleared and retained after emission.**

   A-D4 says each accumulator is divided, emitted, and zeroed. A-D25 says it is pruned to the emitted band after emission and uses that pruning to justify the memory bound. Retaining entries leaks one bucket into the next; clearing them makes pruning irrelevant.

   Suggested fix: state that every accumulator is cleared after its independent epoch bucket closes. Bound within-bucket state using `2 * (row_count + D)` and remove the prune rationale.

10. **Major, `tasks/book-persistence-plan.md:1753-1761`: restart behavior gives two mutually exclusive outcomes.**

   Lines 1757-1758 say the post-restart bucket is emitted with short `source_count` and PARTIAL. Lines 1759-1760 say the bucket spanning the restart is absent because nothing emits it.

   If the process resumes before the bucket closes, the bucket is present and partial. Buckets whose closes occur entirely while the process is down are absent.

   Suggested fix: state those two cases separately and add a restart-mid-bucket test plus a downtime-across-boundary test.

11. **Major, `tasks/book-persistence-plan.md:1427-1434, 1469-1474`: the new size gauge breaks an existing test and is not pinned end to end.**

   `tests/test_monitoring.py:1072` at both `9fa3040` and `c0f631f` asserts `len(size_keys) == 8`. Adding `heatmap_columns` makes nine. A3’s targeted verification runs the new `tests/monitoring/` directory but not `tests/test_monitoring.py`, so the phase remains red until A4’s later full-suite run.

   The new threshold-row test also passes if the table list contains the wrong ninth table, leaving the threshold without a producing gauge.

   Suggested fix: update the existing test in the same A3 commit, assert the exact nine gauge keys and the heatmap value, and include `tests/test_monitoring.py` in A3 verification.

12. **Major, `tasks/book-persistence-plan.md:230, 1038-1059, 1597-1607`: the weekend acceptance is not actually restored.**

   Revision 1 required the same fixed-window request twice, hours apart, with identical frame counts and identical newest timestamp. Revision 3 makes one request and records the session-close profile.

   The new profile measurement is useful, but it does not prove that persisted history is stable while the tape is shut.

   Suggested fix: keep the new empty, frozen, or stopped profile measurement and separately repeat an identical fixed-window request hours later, comparing count, newest timestamp, and bytes.

13. **Major, `tasks/book-persistence-plan.md:228, 1020-1023`: revision 1’s per-tier production acceptance disappeared.**

   Revision 1 required five production tiers in the one-hour ratio `3600 : 900 : 225 : 56 : 14`, within one row for partial buckets. Revision 3 checks 60 tier-0 rows and an aggregate 1.332 rows/s.

   A missing or duplicated coarse tier can escape the aggregate check. Searching revision 3 for the original ratio returned no match.

   Suggested fix: restore the `GROUP BY tier` production query and exact expected counts after one hour.

## Minors

14. **Minor, `tasks/book-persistence-plan.md:1112, 1202-1210, 1779-1783`: the occupancy ceiling arithmetic is correct, but the physical-maximum explanation is not.**

   Recalculation produced:

   ```text
   N=203   0.304830 GiB/day, 2.133811 GiB at 7 days
   N=1024  1.360803 GiB/day, 9.525620 GiB at 7 days
   N=2048  2.677875 GiB/day, 18.745123 GiB at 7 days
   headroom at N=203: 3.749x
   ```

   N=1024 does not require a fully crossed book. It is one entry per row, which can be split normally between bids below and asks above the touch. N=2048 is the fully crossed representable case because `OrderBook` keys independently by `(price, side)`.

   The compared gauge is actual `SUM(total_bytes)` from `hypertable_detailed_size`, while the table is explicitly an uncompressed estimate and no compression ratio is known. Therefore 9.525 GiB uncompressed does not prove the physical gauge will exceed 8 GiB.

   The 8 GiB value is still defensible as a physical-size WARNING. It is not a reliable occupancy or runaway detector.

   Suggested fix: call N=1024 the non-crossed full-band bound, retain N=2048 as the crossed stress bound, and remove the claim that either must trip the physical-size gauge after compression.

15. **Minor, `tasks/book-persistence-plan.md:591-594, 1112, 1469-1471`: several monitoring citations were stale in the plan’s own commit.**

   At `9fa3040`, the cited lines were accurate: `_HYPERTABLE_SIZE_TABLES` at 232, thresholds at 279, gauge loop at 632, growth calculation at 708. At `c0f631f`, where revision 3 was committed, those had already moved to 265, 312, 675, and 751.

   Suggested fix: refresh citations against the same tree as the plan commit or cite symbols without fragile ranges.

## Confirmed disputes and non-findings

- Gate 2’s prescribed BL1 edit of every downstream consumer was unnecessarily broad. The two-name alias is a good mechanism for the 25 recorder gates, but it does not cover lifecycle, monitoring, or callbacks.
- POC Phase 1.4’s `iter_band` versus out-of-band-counter tension is real.
- Gate 2 BL3’s second half is false. `Assert-0016Objects` already demonstrates an exact per-table retention assertion.
- Four bytes per stored level agrees with `docs/heatmap-feasibility.md:6639`.
- Section 45’s MBO/MBP collision STOP is discharged by section 46.5 and commit `ca993d8`.
- The ignored revision 1 reference is not a provenance defect. Its 356 lines match the Part A extraction recoverable from `git show 51aa017~1:tasks/book-persistence-plan.md`. Adding that recovery command to revision 3 would improve convenience, but ignoring the duplicate file is defensible.
- The active history interval rule is consistently `(from, to]`. The remaining BL6 defect is tier-changing pagination, not interval overlap.

## Could not confirm or refute

- Whether Rithmic emits the second `SNAPSHOT_IMAGE` after a genuine reseed. C2 is correctly an invasive live STOP gate, so I did not run it.
- The session-close empty, frozen, or stopped behavior. It requires the Saturday observation.
- Actual permessage-deflate behavior on the deployed WebSocket path. Revision 3 schedules a live observation.
- Seeded-book level counts, compression ratio, and resulting physical table size. These require C3 and deployment measurements.

## Verdict

**No. Revision 3 is not ready to implement from.**

The central clause-audit claim fails mechanically, multiple gate 2 blockers remain unresolved, Part A conflicts with the binding live-heatmap design, and the two critical runtime paths can respectively fail to flush data and return mixed-tier history.

I made no edits. The workspace HEAD moved during the review and ended at `dcf1b61`, not the stated `9fa3040`; the reviewed plan blob remained byte-identical to `c0f631f`. I used commit-qualified reads for the requested revisions. I did not run the full pytest or lint suites because no implementation exists to exercise these planned behaviors, and I did not run the migration harness because it creates and removes Docker state despite this gate being read-only.

---

## 3. Consolidation

Written after both legs. Every finding below, **including leg A's own**, was re-tested against the code
before it was allowed to survive. Line numbers are at the current HEAD unless stated otherwise.

### 3.1 A note on the tree, because it moved under this gate

Leg B reported that HEAD ended at `dcf1b61`, not the `9fa3040` this gate started from. Confirmed: the
other session landed 20-plus commits during the review, most of them under `src/booksmart/monitoring/`.
**The artifact under review did not move**: `git log -1 -- tasks/book-persistence-plan.md` is still
`c0f631f`. But the monitoring anchors moved a second time, which changes the numbers in finding 17 and
is itself evidence for it.

### 3.2 The cull

| | raw | after dedup | verified | refuted | demoted |
|---|---|---|---|---|---|
| Leg A (opus) | 24 | | | 1 | 3 |
| Leg B (codex) | 15 | | | 2 | 3 |
| **Union** | **39** | **30** (9 pairs merged) | **27** | **3** | **6** |

One leg-A finding was additionally **resolved by measurement** rather than refuted: the plan's claimed
test baseline. The suite is green at HEAD, `5669 passed, 27 skipped, 0 failed` in 482.50 s, against the
plan's `5621 passed, 27 skipped` at `458cfd1` (which exists, dated 2026-08-14). The skip count matches
exactly and the extra 48 tests are the commits since. So A0's premise holds and no pytest STOP is live.

### 3.3 Blockers

**1. [both] `tasks/book-persistence-plan.md:176-246` and especially `:185` - the verdict table does not
perform the audit it exists to perform, and the plan states the exact property that would have made it
checkable.**

Line 185 reads: *"Line references in the first column are into `docs/rev1-part-a-reference.md`."*
**There are none.** Not one of the 47 rows carries a line reference. That single sentence is what turns
this from a labelling complaint into a blocker: the plan specifies the traceability contract for the
column and then does not honour it, so the claim "nothing leaves rev 1 silently" (`:181`) is unfalsifiable
from the document.

The two legs found the same failure by different routes and both routes hold.

- Leg A: for **eleven of seventeen** decision rows the number in the column headed "Rev 1 clause" is
  rev 3's own A-D number. Rev 1's A-D13 is the `BatchWriter` hoist that rev 3 substantively **rejects**;
  the row headed A-D13 says **Keep**. Rev 1's A-D14 is seed-state persistence; the row headed A-D14 is
  base64 transport, a **reversal**, and says **Keep**. Full table in section 1.2, finding O-B4.
- Leg B: a mechanical recount of rev 1 gives **58** delineable units (8 POC bullets, 1 D14 note, 2 scope
  clauses, 5 success criteria, 15 decisions, 17 steps, 7 risks, 3 ordering steps), against a table of 47
  rows. Leg B's count is the better instrument and this gate adopts it over leg A's looser one.
- Both: `:191` labels D17's ring as POC D3; `:196` labels D18's palette as POC D9. Verified against
  `docs/heatmap-poc-plan.md:455` (D3, the package layout), `:555` (D9, saturation), `:815` (D17, the
  ring), `:854` (D18, the palette).

**The Drop is the sharpest instance.** The table's single Drop drops "POC D9, the palette". D9 is the
saturation rule, which rev 3 **implements and tests**: A1's test list carries
`test_saturation_sets_bit2`, and A-D25 (`:1116`) states "SATURATED (bit2) ... ORed across sources". So
the only Drop in the table drops a rule the plan relies on, and rev 1's actual D9 instruction, *"Do not
invent a second threshold"*, carries no verdict.

**Fix.** Rebuild the table against leg B's 58 units, one rev 1 source line per row and one rev 3
counterpart per row, and mark rev 3's own new decisions as new rather than relabelling them as rev 1
clauses. Rev 1's A-D13 needs an explicit **Supersede** row carrying rev 3's reasoning, which is good
reasoning that currently appears nowhere in the table.

**2. [both] `src/booksmart/main.py:5774-5776`, `:6217`, `:3064` and `src/booksmart/recorder/coverage.py:64`
- the two-name binding covers the data path and none of the lifecycle, and heatmap-only mode loses the
flush loop, the shutdown, the loss callback and the metrics at once.**

Both legs independently agree that rev 3 is **right** to reject gate 2's prescribed hoist and that the
two-name binding is the correct mechanism for the roughly 25 recorder gates. Leg A counted 17
`batch_writer is None` plus 4 `is not None` plus `:4679`; leg B counted 17 plus 8. Either way the data
path is covered by construction. Four paths are not, and leg B found three of them:

- **No flush loop.** `main.py:5774-5776` creates `batch_writer_task` from `batch_writer.run()` gated on
  `batch_writer is not None`. `run()` is the only driver of `flush_once()` and the only thing that
  creates `self._flush_event`. With `recorder_enabled=False`, `add()` (`batch_writer.py:192-206`)
  accepts rows into a deque nothing drains, skips the wake because `_flush_event is None`, and returns
  `True`. At 50,000 rows it drops every subsequent row forever. Nothing raises.
- **No shutdown.** `:6217` is `if batch_writer:`. Rev 3 replaces the callee with `writer.stop()` and does
  not touch the guard, so the writer is never stopped or awaited on the same configuration.
- **[codex] No loss callback.** `BatchWriter.__init__` defaults `on_loss=None` (`:137`), and the only
  installer in the whole tree is `coverage.py:64`, `batch_writer.on_loss = self.on_loss`. A-D18 keeps
  `CoverageTracker` inside the nested `if recorder_enabled:`. So A-D2's claim (`:1093`) that the writer
  "already carries a loss callback" is **false for exactly the configuration Part A introduces**.
- **[codex] No metrics.** `MonitoringService` takes `batch_writer` (`monitoring/service.py:302`, `:312`)
  and gates the recorder gauges on `if self._batch_writer is None:` (`:675`). Heatmap-only mode emits no
  `recorder.rows_written`, `rows_dropped`, `write_errors` or `ingest_loss_rows`.

Those four compound: the queue silently fills, the overflow has no callback, and no gauge reports it.

**Scope, measured.** `RECORDER_ENABLED` is **absent from `.env.prod`** (confirmed by redacted name-only
grep) and `config.py:526` defaults it `True`, so production is unaffected today and rev 3's claim to that
effect is correct. This is a staging and local-run defect now and a latent production one the moment
anyone turns the tape recorder off while keeping the store, which is the configuration the fix exists to
enable and which A4's own red test exercises.

**Why it survived.** A4's five red tests (`:1535-1549`) assert `heatmap_writer is not None`,
`batch_writer is None`, `batch_writer is heatmap_writer`, the two recorder objects `None`, and the sampler
started. None asserts that the loop runs. None of the four stated mutations is "do not start `run()`".

**Fix.** Make `writer` the owner of the lifecycle, not `batch_writer`: `writer_task` keyed to
`writer is not None`, `if writer:` at shutdown, pass `writer` to `MonitoringService`, define who installs
`on_loss` in heatmap-only mode, and cancel and await the sampler before stopping the writer. Add a sixth
red test that a row added through `heatmap_writer` reaches the database, with the mutation "do not start
the flush loop".

**3. [both] `tasks/book-persistence-plan.md:1114` - A-D23 claims to adopt POC D22 verbatim and states the
opposite of its resynchronise branch.**

A-D23: *"adopted verbatim ... A negative interval means the loop is behind, and it emits the missed
column(s) immediately rather than sleeping."* POC D22 (`docs/heatmap-poc-plan.md:915-943`) has three
branches: sleep when `delay > 0`, emit immediately when `-period < delay <= 0`, and **resynchronise** when
`delay < -period`, with the comment "Resynchronise to the clock rather than emitting a burst of
back-dated columns" and the prose "a jump forward of 1 s produces **one** column at the new index, not 20
back-dated ones". Rev 1 pinned the same rule with a mutation: A4 step 8, *"does not backfill the skipped
ones ... Mutations: backfill skipped buckets (test 2 fails)"*.

A-D23 is correct for a small negative delay and wrong for a large one. The plural "column(s)" is the burst
D22 exists to prevent, and a stalled sampler would stamp repeated copies of the *current* book at
historical bucket closes. The test A2 copies is named
`test_a_one_second_clock_jump_emits_one_column`, so the decision text and the test it prescribes disagree
and only one can survive implementation. Rev 1's mutation is inside the seventeen steps the audit
collapsed into six rows, which is how it got past a Keep.

**Fix.** State all three branches or cite `:915-943` as normative. Add a multi-period jump test; the
one-period test does not reach the branch.

**4. [codex] `tasks/book-persistence-plan.md:1115` - the paging cursor does not preserve the tier, so a
truncated history read returns pages at different resolutions.**

A-D24 selects the tier as the smallest `i` with `(to_ms - from_ms)/1000/TIER_SECONDS[i] <= max_columns`,
and pages by `next_before = oldest_returned_ts - 1` passed back as the next `to_ms`. Page 2 therefore has
a **smaller span** against the same `from_ms`, so the server re-selects and can drop to a **finer** tier.
Confirmed by construction, and reachable: the byte cap can truncate before the column cap, and at the
largest tier the column cap can truncate too. Leg B worked a concrete case (a 10,000 s span truncating at
2,028 frames, leaving about 1,888 s which re-selects tier 0). The client concatenates pages at different
resolutions while the reply exposes one `tier` and one `tier_seconds`.

Leg A missed this and had recorded BL6's interval half as genuinely answered. **That half is still
answered**: `(from, to]` is consistent across A-D17, A-D24 and A-D26, and `next_before = oldest - 1` on a
1000 ms grid cannot skip a column. Both legs agree on that. The defect is orthogonal to the interval rule
and is the better finding.

**Fix.** Pin the tier in the cursor (an opaque token carrying the originally selected tier and range), or
carry `tier` in the request once selected. Test paging across at least two pages and assert one tier
throughout.

**5. [codex] `tests/test_monitoring.py:1208` - A3 step 7 breaks an existing test, and A3's own verification
command does not run it.**

`tests/test_monitoring.py:1204-1208` builds `size_keys` and asserts `len(size_keys) == 8`.
`_HYPERTABLE_SIZE_TABLES` (`monitoring/service.py:271`) holds eight tables today. A3 step 7 adds
`heatmap_columns`, making nine, and the assertion fails. A3's verification line (`:1474`) runs
`tests/heatmap tests/monitoring tests/test_coverage_audit.py tests/test_core_postgres_migration.py`, so
`tests/test_monitoring.py` is not in it and the phase closes green while the suite is red.

Leg B cited `:1072`, which was the line at `9fa3040` and `c0f631f`; the other session's monitoring work
moved it to `:1208`. The substance is unchanged.

**This is a blocker because rev 3 already knows the pattern and applied it one file over.** A3 step 7
correctly adds `"heatmap_columns"` to `PREEXISTING_MIGRATION_TABLES` in the same commit precisely because
`test_0005_covers_all_core_model_tables_not_already_migrated` would otherwise go red, and `:1479` argues
"a commit that leaves it red is a red baseline for everything after it". The identical hazard in
`test_monitoring.py` was not enumerated.

**Fix.** Update `tests/test_monitoring.py` in the same A3 commit, assert the exact nine gauge keys rather
than the count, and add `tests/test_monitoring.py` to A3's verification command.

### 3.4 Majors

**6. [both] `scripts/test_migrations_timescale.ps1:217-219, 238-240` and the plan at `:1436-1453`,
`:1730-1735`, `:1873-1874` - the harness handoff is not finished, and the schedule authorises the
prohibited repair before the ruling.**

Both legs confirm the root cause: the harness pins `'0022'` and `0021` literally against a migration head
of `0034` (34 files under `alembic/versions/`), so it has been red since `0023`. Rev 3 correctly declines
to fix it under the no-autonomous-fix rule.

Two defects on top, one from each leg.

- **[opus] The handoff is raised but not finished.** AGENTS.md requires a rule-forced handoff to arrive
  *finished but unapplied*, with the exact change. Rev 3 names the repair in prose and does not write it.
  A3 step 5 says "extract the revision check into `Assert-HeadRevision([string]$expected)` and call it
  with the current head rather than a literal" without saying where `$expected` comes from. If it is a
  literal at the call site, rev 3's own criticism of gate 2 ("stale again at 0036") applies to rev 3.
- **[codex] The schedule contradicts the STOP.** `:1733` says the repair "does not get written until that
  word arrives". Schedule row 7 (`:1873`) is "A3 **steps 1 to 8**", blocked by step 6b, "**Not** step 2".
  Step 5 is inside steps 1 to 8. So the schedule authorises writing the prohibited repair before the
  operator rules on it, while row 7g correctly gates step 9.

**Fix.** Write the change: derive the head and its `down_revision` from Alembic's `ScriptDirectory` rather
than from a literal, and block **both** A3 step 5 and step 9 on the ruling.

**7. [codex, adjudicated down from blocker] `tasks/book-persistence-plan.md:1853-1859` against
`docs/heatmap-feasibility.md:6653-6659` - rev 3 departs from the measurement record's "C then A"
recommendation without recording the departure.**

The record at `:6656` reads: *"It is complementary to A, not an alternative: **A needs a correct book to
sample, and C is what makes the book correct at startup.**"* and at `:6658` *"**Recommendation: C then
A.**"* Rev 3 says a failed C2 gate does not stop A, and that A "does not become wrong without C. It
becomes less complete."

**Leg B called this a blocker. This gate demotes it to major, and here is the adjudication.** Three things
cut against the blocker reading, all checkable:

1. The departure is scoped to **C2 failing**, in which case Option C is not available at all, so "C then
   A" is not a choice of order but a choice between A-with-flags and no A. The record's recommendation
   presumes C works.
2. The record itself accepts an imperfect start: `:6661`, *"the last three days cannot be recovered ...
   its history starts on the day it is switched on."*
3. Rev 3 does not drop C. C3 steps 8 and 9, the three-state seed model, ship regardless and are pulled
   **ahead** of the gate (`:1847-1851`) precisely so every column records its own seed state.

What leg B is right about, and it is why this is still a finding: the operator's standing rule is that the
feasibility record outranks the plan and a disagreement is a finding. Rev 3 states its position as a
settled consequence, cites section 65.3 elsewhere but never section 65.6, and records no decision. Leg B's
suggested fix is the right one and this gate adopts it.

**Fix.** Let A1 to A3 proceed regardless; gate **A4 activation** on C2, or record an explicit operator
decision accepting a permanently incomplete archive, citing section 65.6.

**8. [codex] `tasks/book-persistence-plan.md:1315`, `:1657`, `:216` against `docs/heatmap-poc-plan.md:455`,
`:544-546` - Part A renames the POC's modules and changes the POC's `scale_ref` window, and both changes
are unverdicted because POC D3's and D8's rows point elsewhere.**

POC D3 requires `src/booksmart/heatmap/` with `column.py` (pure encoder), `sampler.py`, `divergence.py`.
Rev 3 builds `codec.py` (`:1315`), `sampler.py` (`:1382`) and `repository.py` (`:1657`); `divergence.py`
appears nowhere. Two plans that must merge in one package will produce `column.py` and `codec.py` both
claiming to be the pure encoder, which is precisely the handoff failure A-D27 exists to prevent.

POC D8 (`:544-546`) specifies `scale_ref` as "p99 of the last **50,000** non-zero in-band level sizes,
recomputed every **200 columns (10 s)**". Rev 3's A-D11 re-specifies the window in **seconds**. The verdict
table then contradicts itself: the POC D8 row (`:195`) says **Keep**, and the A-D11 row (`:216`) says
**Supersede in units**. Both cannot be right, and if the live and stored paths normalise on different
windows the two pictures are not comparable at the join, which is what A-D17 exists to make seamless.

**Fix.** Adopt POC D3's module names or amend the POC in the same change. Rule the `scale_ref` policy once,
in both documents.

**9. [codex] `tasks/book-persistence-plan.md:1694`, `:1025`, `:1100`, `:725` - "2048" is used for two
different quantities, and the claim that the decoded array reaches `texSubImage2D` unchanged is false.**

POC D17 (`docs/heatmap-poc-plan.md:817-819`) sets `texRows = 2048` as "**double `row_count`**, so price can
drift without an immediate re-derive", with the ring as `Uint16Array(2400 * 1024 * 2)`. So one column is
`1024 rows x 2 channels = 2048 u16 values`, and the **texture** is 2048 rows tall so that a 1024-row column
sits at a variable offset inside it. Rev 3 uses 2048 for the array length at `:1025` and `:1694`, for the
texture height at `:725` and `:1100`, and then claims at `:1694` that the POC's `texSubImage2D` path takes
the array unchanged. It cannot: the whole point of the 2x texture is the row-offset placement step.

A6's own tests are correct (`:1682`, `dense.length === 2048` and `dense[1023 * 2]`), so this is a handoff
claim defect, not a decoder defect.

**10. [codex] `tasks/book-persistence-plan.md:1095` against `:1116` - the coarse accumulator is specified as
both zeroed and pruned after emit, and only one of those is correct.**

A-D4: "at a tier boundary that accumulator is divided, emitted and **zeroed**". A-D25: "the accumulator is
then **pruned to the emitted band**", meaning in-band entries are kept. Keeping them leaks one bucket's
sizes into the next and double-counts; zeroing makes A-D25's pruning and its memory argument dead text.
Leg A read both rows and did not catch it.

**Fix.** State that every accumulator is cleared at its own bucket close, bound the within-bucket state at
`2 * (row_count + D)`, and delete the prune rationale.

**11. [both] `tasks/book-persistence-plan.md:230`, `:1038-1044` - the weekend criterion is recorded as
"Keep, restored" and is not the same test.**

Rev 1 (`docs/rev1-part-a-reference.md:79-81`): *"the same request ... returns **the same data it returned
on Friday evening**"*, which is a stability comparison across two readings. Rev 3 criterion 8 makes **one**
Saturday request and checks that it spans Friday's session, plus a new profile measurement of `dropped`
and `level_count` across the close. The new measurement is valuable and answers gate 2's open question 1.
It does not prove that persisted history is stable while the tape is shut, which was the point.

**Fix.** Keep the profile measurement and separately repeat an identical fixed-window request hours later,
comparing count, newest timestamp and bytes.

**12. [both] `tasks/book-persistence-plan.md:228`, `:1020-1023` - no acceptance criterion observes tiers 1
to 4 on live data.**

Rev 1 criterion 2 required, after one hour, five tiers in the ratio `3600 : 900 : 225 : 56 : 14` per
instrument. Rev 3 criterion 3 checks 60 tier-0 rows in a 60-second window plus an aggregate 1.332 rows/s.
A 60-second window cannot resolve tier 4 at all, since its period is 256 s, and a missing or duplicated
coarse tier escapes an aggregate. The verdict row says "LOD tiers selectable | **Keep** | Unchanged".

The ladder **is** pinned at unit level by `test_tier_rolls_from_tier_zero` (A-D4, B5), which is why this is
a major and not a blocker. But A-D4 is an operator ruling whose alternative fails 18,432 of 65,536
enumerated cases, and nothing observes it in production.

**Fix.** Restore the `GROUP BY tier` production query with the exact expected counts after one hour.

**13. [opus] `tasks/book-persistence-plan.md:1417-1419` - A3 step 3's red test asserts twelve rows and its
stated red reason says eleven, and the function returns twelve today.**

`_retention_policy_targets` (`main.py:1086-1106`) returns **twelve** rows: `trades`, `bbo_quotes`,
`mbp_snapshots`, `options_trades`, `large_trade_alerts`, `large_trade_followthroughs`, `svi_alerts`,
`uoa_events`, `delta_metrics`, `session_cvd`, `svi_metrics`, `options_strike_data`. The step says "the full
expected list of **twelve** rows" and "red, because the function returns **eleven**". Both numbers are one
low; the expected list is thirteen. The likely source is the eleven `retention_*_days` fields in
`config.py`, which are not one-to-one with policy targets.

This matters more than an off-by-one because the step tells the implementer **what red looks like**, and
red-first depends on the first failure being legible.

**14. [opus] `tasks/book-persistence-plan.md:219` - A-D14 reverses rev 1's transport claim, correctly, and
the table calls it Keep.**

Rev 1's A-D9 argued for the WebSocket action partly on "msgpack encoding that carries `bytes` natively".
That is **false**: `_send_reply` (`server.py:1253-1277`) does `message = json.dumps(reply)` at `:1267`
before any transport choice, and `_encode_binary` (`:619-627`) is `msgpack.packb(json.loads(...))`, a
transcode of that string. Raw `bytes` raises `TypeError` at `json.dumps`. Rev 3's A-D14 is right and rev 1
was wrong. The verdict row records this reversal as **Keep**, which is the second instance of finding 1's
mechanism. Unstated consequence: base64 costs 4/3 on the wire and nothing says whether
`heatmap_store_max_read_bytes` is measured before or after the expansion.

**15. [both] `tasks/book-persistence-plan.md:1112`, `:1779-1783` - the 8 GiB ceiling is derived from
uncompressed row arithmetic and compared against a gauge that reads compressed on-disk bytes.**

Both legs re-derived the sizing independently and both got the plan's numbers exactly. Rows per second per
product is `1 + 1/4 + 1/16 + 1/64 + 1/256 = 1.33203125`; 345,265 rows/day across three products; at N=203 a
frame is `40 + 4*203 = 852` bytes giving 0.3048 GiB/day and 2.134 GiB at seven days; at N=1024 a frame is
4,136 bytes giving 1.3608 GiB/day and 9.5256 GiB at seven days; headroom 3.75x. **Every figure in the plan
reconciles.** Leg A found no arithmetic error anywhere in Part A and leg B agrees.

Two corrections to the plan's reasoning, one from each leg.

- **[opus]** A-D13 creates a compression policy at one day, and `db.hypertable_size` reports actual disk
  bytes, so six of every seven days are compressed when the gauge reads them while the threshold was
  computed as if none were. The plan's own risk row records the compression ratio as unknown.
- **[codex]** N=1024 is **not** the fully crossed case. It is one entry per row, which splits normally
  between bids below and asks above the touch. `OrderBook` keys by `(price, side)`, so the crossed bound is
  N=2048, at 2.678 GiB/day and 18.745 GiB at seven days.

**Adjudication of the operator's second handoff question.** Both legs agree the 8 GiB ceiling is
**defensible as a physical-size WARNING**, and both agree the justification as written is wrong. It is not
a reliable occupancy or runaway detector, because the quantity it compares is compressed and the arithmetic
is not, and because the "fully crossed book" framing describes N=2048 rather than the N=1024 the plan
computes. State the threshold as uncompressed-equivalent, or measure the ratio once at A4 and re-derive.

**16. [opus] `docs/rev1-part-a-reference.md:107` - `heatmap_band_ticks` is removed with no verdict row.**

Rev 1's three settings were `heatmap_store_enabled`, `heatmap_band_ticks: int = 512`,
`retention_heatmap_days: int = 7`. Rev 3's A-D20 substitutes `heatmap_store_max_read_bytes` for the band
width, so 512 becomes a literal in A-D8 and A-D25. The substitution is probably right, but rev 1 justified
that setting twice: A-D6 argued "**widening the band later needs no migration and invalidates no stored
row**", which is only a live property if the width can be changed, and POC D7 states the 1024 is "assumed
on no evidence". Section 64.2 warns the depth figure is a lower bound because the probe was unseeded. The
one quantity the design admits it guessed is the one that lost its adjustment.

### 3.5 Minors

- **17. [both]** `monitoring/service.py` citations at `:1112` and `:1470` (`:232-241`, `:279-288`,
  `:632-647`, `:707-710`) were **already stale in rev 3's own tree**: `git show c0f631f~1` puts them at
  `:265`, `:312`, `:687`, `:751`. They have since moved again to `:271`, `:318`, `:740`, `:804`. Both legs
  agree on the diagnosis; the exact gauge line differs between legs by a few lines and does not matter.
  Everything else the plan cites is correct, verified at HEAD: `main.py:1086-1106`, `:1850-1861`, `:2195`,
  `:4277`, `:4305-4311`, `:5509`, `:5883`; `server.py:194-201`, `:458`, `:466`, `:619-627`, `:629`,
  `:1126`, `:1253`, `:1279`; `batch_writer.py:76`, `:192`, `:437-438`; `docker-compose.yml:2`, `:65`,
  `:104`; `alembic/versions/0013_data_repository.py:105-129`; `scripts/deploy.ps1:477-559`;
  `tests/test_coverage_audit.py:84`, `:155`, `:171`, `:188`, `:222`, `:243`;
  `scripts/test_migrations_timescale.ps1:33-43`, `:86-102`.
- **18. [codex, demoted from major]** `compress_orderby` appears **zero** times in the plan, and rev 1's
  A-D12 specified `orderby ts DESC`. Demoted because `alembic/versions/0013_data_repository.py:116-121`,
  the precedent A3 copies, also sets only `compress_segmentby`, and Timescale defaults `compress_orderby`
  to the time dimension descending. The gap is in the spec and in the harness assertion, not necessarily in
  the resulting layout. Assert both settings in `Assert-0035Applied` and the point closes.
- **19. [codex, demoted from major]** `:1753-1761`, the restart bullet. Leg B read "the bucket that follows
  the restart" and "the bucket spanning the restart is simply absent" as mutually exclusive. They describe
  two different buckets, so this is ambiguity rather than contradiction, but it is ambiguity about a
  behaviour that needs a test. Leg B's fix stands: state the resume-mid-bucket and downtime-across-boundary
  cases separately, with a test each.
- **20. [opus]** `docs/heatmap-feasibility.md:6500` is used three times as the anchor for section 65.5
  (`:212`, `:213`, `:1763`). `:6500` is section 65's own header; section 65.5 starts at `:6628` and the
  4-byte sentence is at `:6639`, which the plan cites correctly elsewhere.
- **21. [opus]** The primary key moves from rev 1's `(instrument, tier, ts)` to `(ts, instrument, tier)`
  with `create_default_indexes => FALSE`, with no verdict row, replacing an access-pattern argument with a
  style argument (`MbpSnapshotModel` "is the style to match"). Read cost worked through and acceptable:
  about 86,316 rows per 6-hour chunk across all products and tiers.
- **22. [opus]** A-D24's "`LIMIT n`" never defines `n`. The rest of the decision is specified to the
  millisecond.
- **23. [opus]** `:206` drops the "module tuple `TIER_SECONDS` and **not** a setting" half of rev 1's A-D2,
  which is the half that stops someone adding `HEATMAP_TIER_SECONDS` later.
- **24. [opus]** The collision set (`:1830-1843`, `:1887`) names `main.py` and `config.py` and lists
  `alembic/versions/` as Part A only. But `0035` is a **shared counter on a tree two sessions write to**,
  exactly like the `Dnnn` numbers the same section is careful about, and it is hard-coded in the file name,
  `Assert-0035Applied` and `Assert-0035Reverted`. Head is `0034` today, 34 files.
- **25. [opus]** `:197` adds a POC D10 row rev 1 never inherited; `:198` merges rev 1's separate D17 and D19
  bullets.
- **26. [opus]** A5 is scheduled at `high` (`:1878`, `:1727`) where rev 1's risk required `xhigh` for A3, A4
  **and A5**. The downgrade is **defensible**, because A-D14's base64 choice removes the shared-message-loop
  edit that was rev 1's stated reason, but nothing connects the two and the risk clause has no verdict row.

### 3.6 Refuted

Findings raised by one leg or the other and killed on inspection.

- **[opus, refuted]** "Four of rev 1's seven risks were dropped." The two that mattered are both present and
  better stated than rev 1's: the effort requirement at `:1722-1727` and the unmeasured RTH multiplier at
  `:1742-1747`, which now names the probe as passive and unseeded, orders C3 step 14's harvest before A4 to
  convert the bound to a number, and names the TOAST crossover near N=480. Survives only as
  table-incompleteness, folded into finding 1.
- **[opus, refuted]** "Three of rev 1's five success criteria have no coverage." They have no **criterion**,
  but each is covered by a step-level test: `test_server_selects_the_tier` reproduces rev 1's criterion 3
  exactly (a 3-day span with `max_columns = 2600` selects tier 4), and `test_max_columns_is_clamped` pins
  the clamp. The surviving loss is the tier ratio, which is finding 12.
- **[codex, refuted]** "The D4 Supersede rationale is false: 256 s not dividing a day evenly does not make a
  timestamp-derived `column_idx` undefined." POC D4's construction is specifically
  `column_idx = (now_ms - day_start_ms) // 50`, day-relative and u32; 86,400 / 256 = 337.5 means that
  construction has no integral extension to tier 4. Rev 3's "does not exist" is loose wording, and the
  decision to drop the field is right.
- **[codex, refuted]** "A3 step 5's harness repair is a two-literal swap." That is A0's description; A3
  explicitly rejects it and proposes the head-relative mechanism. Leg B says both, and the second is the
  accurate reading. What survives is that the mechanism is unspecified, which is finding 6.
- **[opus, refuted]** "Another interval rule survives against BL6." Both legs agree `(from, to]` is
  consistent across A-D17, A-D24 and A-D26, and that `next_before = oldest - 1` on a 1000 ms grid cannot
  skip a column. BL6's interval half is genuinely closed; the surviving defect is finding 4.
- **[opus, refuted]** "`get_resting_levels()` imports a sort cost over `iter_band`."
  `feeds/rithmic/order_book.py:293-305` is a plain dict walk, no sort, no cap.
- **[opus, refuted]** "Section 45 is an undischarged STOP and Part A would persist a corrupted book."
  `docs/heatmap-feasibility.md:5218-5244`: "section 46.5 section 45 is fixed", shipped as `ca993d8`, both
  collision tests red first on `main` reproducing section 45.2's numbers. Both legs agree.
- **[opus, refuted]** "The 47 count is arithmetically wrong." 9 + 38 = 47 and the verdict categories
  reconcile. The defect is in the referents.
- **[opus, refuted]** "A-D18 forgets to widen the outer construction gate." `:1109` and `:1551` both state
  `(recorder_enabled or heatmap_store_enabled)` explicitly.
- **[opus, refuted]** "The primary key reorder is a read-performance blocker." Chunk exclusion makes it
  acceptable; demoted to finding 21.

### 3.7 The five disputes, adjudicated

1. **Is gate 2's prescribed BL1 fix incomplete?** **Yes, and rev 3 is right to reject it.** Both legs
   independently confirmed that rev 1's A-D13 hoist makes `batch_writer` non-None with
   `RECORDER_ENABLED=false` and turns on every gate keyed to `batch_writer is None`. Rev 3's replacement is
   the right mechanism and is incomplete on the lifecycle, which is finding 2.
2. **Is POC Phase 1.4 internally in tension?** **Yes**, both legs agree. `iter_band(lo, hi)` at
   `docs/heatmap-poc-plan.md:1420-1432` cannot satisfy `:1431`'s per-column out-of-band counters. Rev 3
   handles it correctly by adopting `get_resting_levels()` and declining to edit another plan's document.
   The residue is that A2 and A7 now depend on the POC being amended and nothing tracks that dependency.
3. **Does `docs/rev1-part-a-reference.md` being gitignored matter?** **No**, both legs agree independently.
   It is fully derivable from `git show 51aa017~1:tasks/book-persistence-plan.md`, and leg B additionally
   verified that its 356 lines match that extraction. AGENTS.md's durability rule exists for artifacts that
   **cannot** be re-derived; this one can, and committing it would duplicate content already in git.
4. **BL3's second half.** Confirmed false by both legs and by the operator.
   `scripts/test_migrations_timescale.ps1:86-102` already asserts an exact-interval per-table retention
   policy at `:94-95`. Only `:297-305` is weak and A3 does not use it.
5. **Section 65.5's 4 bytes per level.** Confirmed by both legs at `docs/heatmap-feasibility.md:6639`.
   Rev 3's Supersede at `:213` is correct and rev 1's 6 bytes was the departure.

### 3.8 Open questions

Neither confirmed nor refuted, and deliberately not mixed in above.

- Whether Rithmic emits a second `SNAPSHOT_IMAGE` after a genuine reseed. C2 is an invasive live gate and
  neither leg ran it, correctly.
- What the book does at the session close (empties, freezes or stops). Needs the Saturday observation, which
  is criterion 8 and gate 2's open question 1.
- Whether permessage-deflate recovers base64's 4/3 on the deployed path. A-D14 flags this as "confirmed by
  one observation at A5, not assumed", which is the right handling.
- The compression ratio on a packed `bytea`, and therefore the true sensitivity of the 8 GiB ceiling.
  Needs A4's 24-hour harvest.
- Seeded-book level counts. Needs C3 step 14.
- Whether `Assert-HeadRevision`'s `$expected` is meant to be computed or passed as a literal. The plan does
  not say and both readings are grammatical.

### 3.9 Verdict

**REJECT. Rev 3 is not ready to implement from. Both council legs ran and both reached the same verdict
independently.**

Leg A: 4 blockers, 9 majors, 11 minors. Leg B: 7 blockers, 6 majors, 2 minors. Consolidated: **5 blockers,
11 majors, 10 minors**, from 39 raw findings, 9 merged pairs, 3 refuted and 6 demoted.

Rev 3 is a large improvement on rev 2 and the improvement is real rather than claimed. Part A's arithmetic
is exact to four decimals in every figure both legs checked independently. `(from, to]` is genuinely one
rule. The Supersede reasoning is sound, including where it overturns gate 2. The deploy order now matches
`scripts/deploy.ps1` exactly. The red-first discipline is properly written, with mutations, and every gate
2 finding id from BL1 to m12 appears in the change map.

What stops it is two things and they are different in kind.

**The audit instrument failed.** The plan states at `:185` that the table's first column carries line
references into rev 1, and it carries none. Both legs, working independently, found the same consequence:
two rev 1 clauses that rev 3 substantively **overrides** are recorded as **Keep**, one of them the very
`BatchWriter` decision that BL1 turns on. The operator set the condition for this gate as "if it is
decorative, the method failed silently and that is a blocker". It is not wholly decorative; the
thirty-eight Part A rows carry real content. But it cannot be used to check the claim it exists to support,
and it has already concealed three real changes. That is the blocker condition met from the inside.

**Two live paths fail.** Heatmap-only mode never starts the flush loop, never stops the writer, has no loss
callback and emits no metrics, which is silent data loss on exactly the configuration the BL1 fix exists to
enable. And a truncated history read returns pages at different tiers while the reply advertises one. Both
were produced by the fixes for the previous gate's blockers, which is the composition failure a per-phase
review structurally cannot catch.

### 3.10 If and when it is re-gated

The first implementation step is **not** A3. The plan's own schedule row 1 is "C0 and A0 baselines, one run
serving both, plus A0 step 2's harness observation" at `high`, and A3 is row 7. The `xhigh` requirement
attaches to A3 and A4 because A3 is a schema migration against the production Timescale volume with an
irreversible downgrade path and A4 changes the live product process; per finding 26, rev 1 also required it
for A5 and rev 3's downgrade to `high` is defensible but unrecorded.

Findings 1, 2, 3, 4 and 5 are document and design changes, so they can all be made before any code is
written, and none of them needs the operator except finding 6, which needs the harness ruling before A3
step 5 and step 9.
