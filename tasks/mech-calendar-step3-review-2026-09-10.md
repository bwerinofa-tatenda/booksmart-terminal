# Step 3 adversarial review - the per-expiration ledger

```
STATUS: complete
LAST UPDATED: axis-3 section added and the mutant-5 correction narrowed against
  the plan's own recorded block; every section on disk
TOOLS: Bash is DEAD on this session (D484 preflight, both halves failed: the
  side-effect file `probe-mc3-8f4a2e.txt` was ABSENT when read back through
  PowerShell, and `wc -l` on an existing AGENTS.md returned EMPTY stdout).
  PowerShell 5.1 WORKS: `git rev-parse HEAD` in the mc3 worktree returned
  `70ba5df1c042f4550973fd5e7591fca9b850c65b`. Every command in this review ran
  through PowerShell. The session's auto-mode reminder to prefer Bash for file
  reads could not be followed; Read/Grep were used instead, which is also what
  AGENTS.md requires.
CHECKED: plan step 3 (1606-1838), step 4 (1842-1965), step 5 (2007-2079),
  step 6.0, section 0.1's ledger bullet, premises P16/P67/P71/P72/P73/P73a;
  `expiration_ledger.py` all 162 lines; `test_expiration_ledger.py` all 199;
  `core/booksmart_data.py:41-49` and `:99`/`:111`; `options/feeds/config.py:340-409`;
  `options/types.py:20-59`; `options/engine.py:452-492` and `:981-990`;
  `options/feeds/nats_options_feed.py:1570-1615`; `options/feeds/cboe_feed.py:56-57`,
  `:305-374`; `options/feeds/replay_feed.py:101-111`;
  `tests/options/test_rithmic_feed.py:386-412`.
  CLEAN: no test reaches into private state; no sleeps; `--strict-markers`
  satisfied; ruff clean; full suite green; the CBOE-before-GC ordering in
  `extract_option_root` is load-bearing AND pinned; the `_json_serializer`
  import is the real engine seam (`booksmart_data.py:99`, `:111`).
CONFIRMED: F1 blocker, F2 major, F3 major, F4 major, F5 major, F6 minor,
  F7 minor, F8 minor. Three of the caller's claims verified, two corrected.
OUTSTANDING: none. Not run: the `large` tier, and the pre-commit hooks
  (`comment_budget.py`, `test_hygiene.py`, `vale_changed.py`) - both commits
  exist so those passed at commit time, and I read the added test lines for
  private-state asserts and sleeps and found none.
```

Subject: worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-mc3`, branch
`mc-step3`, commits `ca761bb6` (red, test-only) and `70ba5df1` (green).
Cite with `git show <sha>:<path>`.

**Cull: 14 raw -> 8 verified, 6 refuted.**

---

## Findings

### F1 [BLOCKER] `expiration_ledger.py:35`, `:96`, `:134` - the input type is a `date` that the engine will satisfy with a `datetime`, and `datetime` is a subclass of `date` so nothing objects

`OptionQuote.expiration` is a **`datetime`** (`options/types.py:32`). Every
producer builds one: `replay_feed.py:109` `datetime.fromisoformat(...)`,
`cboe_feed.py:330-335` `datetime(y, m, d, tzinfo=timezone.utc)`,
`nats_options_feed.py:1592` `self._resolve_expiry(...)`. Step 5's anchor says
the pass-1 tuple `(q, gamma, dte, oi, volume)` "already carries everything step
3's function needs except the root", so the natural step 5 call is
`LedgerQuote(expiration=q.expiration, ...)`.

Measured on this host (PowerShell, `python -c`, mc3 worktree, `PYTHONPATH=src`):

```
str(datetime)= 2026-09-18 20:30:00
dt <= d RAISES TypeError: can't compare datetime.datetime to datetime.date
sorted mixed RAISES TypeError: can't compare datetime.datetime to datetime.date
isinstance(dt, date) = True
```

Three concrete failures, depending on what step 5 does:

1. `evaluation_date` is a `date`, quotes carry `datetime` -> `:134`
   `withheld = expiration <= evaluation_date` raises `TypeError` inside the
   options pipeline.
2. Any mix of `date` and `datetime` keys -> the sort at `:114-116` raises the
   same `TypeError`.
3. Both sides are `datetime` -> **nothing raises and the damage is silent**.
   The block key becomes the expiration *instant*, so quotes on one expiration
   day with different settle instants split into separate blocks; and
   `str(datetime)` writes `"2026-09-18 00:00:00+00:00"` into the JSONB column
   where this step's own test 8 asserts `"2026-09-18"`.

`isinstance(dt, date) is True`, so the annotation `expiration: date` accepts the
wrong thing and no static check fires. This is the exact class the plan says
step 3 exists to close ("the shape a step 3 test cannot see is what breaks three
steps later") and it is not closed: every fixture in
`test_expiration_ledger.py:18-21` builds `date` objects by hand.

**Fix.** Coerce at the boundary rather than trusting the annotation - in
`build_expiration_ledger`, `exp = quote.expiration.date() if isinstance(quote.expiration, datetime) else quote.expiration`
(and the same for `evaluation_date`) - plus one test whose quotes carry
`datetime` expirations and whose serialized `expiration_date` still reads
`"2026-09-18"`. A docstring line is not enough, because the annotation actively
says the wrong thing is legal.

**Established by:** `Read` of the five files above; the probe output pasted.

---

### F2 [MAJOR] `expiration_ledger.py:68-75` - the ledger is a dataclass, `_json_serializer` has `default=str`, and passing the dataclass straight through writes a **Python repr string** into the JSONB column with no error

`_json_serializer` is `json.dumps(obj, default=str)` (`core/booksmart_data.py:41-49`)
and is wired as `json_serializer=` on both engines (`:99`, `:111`), so it is the
real write path. Step 5 says only: *"find the result dict and the line
`"oi_coverage": oi_coverage,`. Add `"expiration_ledger":` to that dict"*. It
never says `dataclasses.asdict`. Measured:

```
AS DATACLASS -> {"expiration_ledger": "ExpirationLedger(blocks=(ExpirationBlock(expiration_date=datetime.date(2026, 9, 18), root='OG', ...
AS ASDICT    -> {"expiration_ledger": {"blocks": [{"expiration_date": "2026-09-18", "root": "OG", "total_volume": 10, ...
```

`default=str` swallows the dataclass and stores its `repr` as a JSON **string**.
No exception, no warning. Every step 3 and step 4 test stays green, because test 8
performs `dataclasses.asdict(ledger)` **in its own arrange**
(`test_expiration_ledger.py:175`) - the test does the conversion that production
has no obligation to do. The guard the plan added specifically to close blocker
12 is therefore satisfied by the test's own hand.

**Fix.** Make the wire form unavoidable from the module: add
`def ledger_payload(ledger: ExpirationLedger) -> dict: return dataclasses.asdict(ledger)`
(or a `to_wire()` on the frozen class), have test 8 call **that** rather than
`asdict` inline, and have step 5 call it. Then a step 5 implementer cannot hand
the dataclass to the column, and test 8 pins the production conversion instead
of its own.

**Established by:** `Grep` for `json_serializer` across `src`; the probe above,
run in the mc3 worktree.

---

### F3 [MAJOR] `expiration_ledger.py:73` + `:120` - `front_expiration` is a **date**, but the plan and step 6 need the front **block**, and this step's own test 1 builds the case where a date names two blocks

Plan 0.1: *"front expiration is what is ranked"*. Step 3's output list: *"which
**block** is the FRONT expiration"*. Step 6's goal: *"Give the front **block** the
derived fields the display needs"*, and step 6 then wants `front.volume_ratio`,
its rank and `front.settles_utc`.

The implementation returns `front_expiration: date | None`
(`:73`), set to `blocks[0].expiration_date` (`:120`). When two roots share the
front expiration that date names **two** blocks and step 6 cannot tell which one
is "the front block" from the ledger alone.

This is not hypothetical: `test_expiration_ledger.py:43-54` (test 1) builds
exactly that fixture - `_quote(FRONT, "OG")` and `_quote(FRONT, "OG1")` - and
asserts two blocks come back on one expiration. GC monthly and a Friday weekly
landing on the same date is the real-world instance, and AGENTS.md records 11 GC
expiration roots streaming at once.

**Fix.** Either return the front block's identity (`(expiration_date, root)` or
its index), or state in the docstring and in step 6 which block wins a tie and
pin it with a test. Leaving it a bare date defers a choice into a step whose
whole point is the front block's derived fields.

**Established by:** `Read` of plan 0.1 (`:546`), step 3 (`:1692-1694`), step 6
(`:2092-2094`), and `test_expiration_ledger.py:43-54`.

---

### F4 [MAJOR] `expiration_ledger.py:139` - the volume-share denominator's inclusion of 0DTE blocks is **unpinned**; the mutant survives at 16 passed

The plan specifies two different denominators and says so twice: a block's share
is *"the block's share of total volume across **all** blocks"*, while
`largest.oi_share`'s denominator is *"the DTE>=1 total, not the all-block total,
and the two are different numbers"*. Only the second is tested.

Applied to a scratchpad **copy** (the worktree was not touched):

```
A volume_share denominator excludes 0DTE     anchors=1 SURVIVED  16 passed
```

Mutant: `total_volume = sum(v for (e,_r),(v,_o) in totals.items() if e > evaluation_date) or 1`.
It survives because no fixture in the file both contains a 0DTE block and
asserts a volume share. Test 3 and test 4 have no 0DTE block; tests 5, 5b and 7
have 0DTE blocks and assert nothing about `volume_share`.

That matters at step 6, where the volume ratio is the **headline**: a ledger
whose block shares silently exclude the 0DTE block reports a different headline
number with a green suite.

**Fix.** Add a 0DTE block with positive volume to test 3's fixture, or add one
arm asserting a specific non-saturated `volume_share` in a fixture containing a
0DTE block.

**Established by:** `<scratchpad>/mut3/drive.py`, output pasted; harness proved
live by two positive controls that were KILLED (see "What I verified").

---

### F5 [MAJOR] `expiration_ledger.py:138` - `ExpirationBlock.total_volume` is asserted by **no test at all**; setting it to a constant 0 survives

```
B block.total_volume always 0                anchors=1 SURVIVED  16 passed
```

`total_volume` is the first item on the plan's per-block output list and it is
the numerator step 6 turns into the headline volume ratio. Tests 3 and 4 assert
`volume_share`, which `_build_block` computes from the local `volume` argument
(`:139`) and not from the field, so the field itself is free. Test 8 asserts only
`expiration_date` and `front_expiration` out of the serialized payload.

**Fix.** One assertion. Test 3's fixture already knows the answer: assert
`by_expiration[FRONT].total_volume == 10`.

**Established by:** same driver, output pasted.

---

### F6 [MINOR] `expiration_ledger.py:23`, `:54`, `:65` - the versioned `unit` label is required by the inherited spine and pinned by nothing

```
C2 unit label wrong (block)                  anchors=2 SURVIVED  16 passed
```

Plan 0.1 lists *"leg A's unit convention (no ES/NQ proxy dollars, no
cross-product comparison, versioned unit label)"* as spine, and step 3's output
list repeats *"a `unit` label, versioned"*. The string `unit` does not appear
once in `test_expiration_ledger.py`. Changing `UNIT_LABEL` to `"WRONG"` on both
records passes all 16.

Related and cheap: `version` is asserted **only** on the empty ledger
(`test_expiration_ledger.py:148`), and test 8 does not assert
`round_tripped["version"]` even though step 4's reader decodes with
`int(data.get("version", 0) or 0)` and discards the payload on a mismatch. The
one place the version has to survive is the serialized payload, and that is the
one place it is not checked.

**Fix.** Add `assert round_tripped["version"] == 1` and one `unit` assertion to
test 8.

**Established by:** same driver plus `Grep` for `unit`/`version` in the test file.

---

### F7 [MINOR] `expiration_ledger.py:152-155` - a deterministic tiebreak nobody asked for, untested, and `max()` over the already-sorted blocks would do the same job

```
D largest tiebreak reversed                  anchors=1 SURVIVED  16 passed
```

`winner = min(candidates, key=lambda b: (-(b.total_open_interest or 0), b.expiration_date, b.root or ""))`.
Blocks are already sorted by `(expiration, root or "")` at `:114-116`, and
Python's `max` returns the first maximal element, so
`max(candidates, key=lambda b: b.total_open_interest)` gives the identical
answer with no negation and no `or 0`. The plan specifies a tiebreak for the
block **sort** (6.2) and none for `largest`.

Three inert `or 0` guards in the same function (`:151`, `:154`, `:159-160`) are
dead by construction: `candidates` is filtered on `total_open_interest is not None`
at `:148`, so none of them can ever fire. They also weaken the type story, since
they make a `None` look survivable where it is already excluded.

**Fix.** `max(candidates, key=lambda b: b.total_open_interest)` and drop the
three `or 0`s, or keep the tiebreak and pin it with an equal-OI fixture.

---

### F8 [MINOR] `expiration_ledger.py:25` + `:134` - the withheld reason says "zero_dte" but the condition is `<=`, so an already-expired block gets a reason that misnames it

`withheld = expiration <= evaluation_date` covers 0DTE **and** already-expired,
while the constant is `OPEN_INTEREST_WITHHELD_REASON =
"zero_dte_open_interest_is_structurally_stale"`. The plan asks only for the 0DTE
case. On the live engine path the expired arm is unreachable
(`engine.py:476-477` drops `dte < 0` before `records.append`), so today this
costs a wrong label rather than a wrong number - but the reason string is
carried into the JSONB payload and read by a human at step 8.

Second, smaller point in the same place: the ledger now holds a **third**
implementation of this project's calendar-DTE rule, after
`OptionsEngine._bucket_dte` (`engine.py:981-990`) and `uoa.detector.calendar_dte`
(`detector.py:29`), whose own docstring says the two share "this exact
calendar-diff logic". The engine's pass-1 record already carries `dte`
(`engine.py:473`, `:492`), so the ledger could take `dte` per quote instead of
`evaluation_date` - which would also delete F1 outright.

**Fix.** Either widen the reason string to cover both, or narrow the condition to
`==`. If step 5 passes `dte` instead, both this and F1 go away.

---

## Judgment on the caller's mutation question (asked for explicitly)

**"Is unifying candidacy and withholding a strength or a hole?" It is a hole,
and it is provable from the signature.**

First, credit where it is due: **the plan's own recorded block already found the
collapse** (`mech-calendar-plan-2026-09-08.md:468-475`) and named it correctly -
"the candidate set is derived from `total_open_interest is not None`" and "the
shipped design makes them one rule". What follows is the part that is not yet
recorded: the structural proof, and what it costs.

`_select_largest(blocks)` at `:146` receives **only** `blocks`. It has no
`evaluation_date` and blocks carry no DTE, so the only 0DTE signal available to
it is reason 2's artifact, `total_open_interest is None`. Reason 3 is therefore
*derived from* reason 2, not independent of it. The plan asked for "three
independent reasons ... none of which is a check"; what shipped is one genuinely
independent reason (no per-block `oi_share` field, `:44-54`) plus one reason with
two consequences.

The measured cost is a single lever. The control confirms it:

```
CTRL withheld = expiration < evaluation_date  KILLED  3 failed
      FAILED test_zero_dte_block_withholds_open_interest
      FAILED test_largest_excludes_zero_dte_and_its_share_uses_the_dte1_denominator
      FAILED test_all_blocks_are_zero_dte_leaves_largest_none
```

One edit to `:134` takes down reasons 2 and 3 together. The realistic future
version of that edit is benign-looking: someone writes `0` instead of `None` for
a 0DTE OI total (a natural "don't put None in a numeric field" change at step 4
or 5), and both reasons vanish silently while the suite stays green. That is the
same "a rule someone deletes in six months" failure the structural design was
bought to prevent; the single point of failure moved from an `if` to a `None`.

**Cheap fix that restores the independence:** pass `evaluation_date` into
`_select_largest` and filter on `b.expiration_date > evaluation_date`. Reason 3
then stands on its own and the control above kills only test 5.

---

## Adjudication of the caller's claims

| Claim | Verdict | Evidence |
|---|---|---|
| Full suite `7836 passed, 1 skipped, 26 deselected`, exit 0 | **CONFIRMED, exact** | `PYTHONPATH=src python -m pytest tests -q` in mc3, 248.47 s, `[exited with code 0]` |
| `ruff check --no-cache src scripts tests` -> `All checks passed!` | **CONFIRMED** | exit 0 |
| 7836 is right because 10 test items collect as 16 ids | **CONFIRMED** | `--collect-only -q` -> `16 tests collected`; 7820 + 16 = 7836 |
| Mutant 4 is killed by test 7, not test 5b | **CONFIRMED** | `M4 let 0DTE into the candidate set  KILLED  FAILED test_all_blocks_are_zero_dte_leaves_largest_none` (test 5b passed) |
| Mutant 5 is an EQUIVALENT mutant and survives at 16 passed | **CONFIRMED as applied; the equivalence is a property of WHERE it was placed, not of the code** | faithful form KILLED at `0.333 != 0.75`, see below |
| `extract_option_root` requires its GC guard or test 9's None case cannot pass | **CONFIRMED in substance, arithmetic wrong** | `'NOT'[:-2]` is `'N'`, not `'NO'`. Conclusion unchanged: unguarded it returns `'N'`, not `None` |
| The guard yields exactly `token[:-2]` on all four P73 GC forms and `None` otherwise | **CONFIRMED** | probe: `OG`, `OG`, `OG1`, `G1R`; `''`, `'OG'`, `'NOT A SYMBOL'` -> `None` |
| `symbol[:4]` cannot handle a no-space weekly `OG1M6P5755`; following the spec was right | **CONFIRMED, and it CANNOT reach step 5** | see below |

### The mutant-5 correction

Scope it carefully, because the plan's recorded block is more careful than the
prompt's summary of it. `plan:490-493` already rescues test 5b's value assertion
by a different route (a `/ len(candidates)` divide-by-count error moves the value
and preserves the winner, `assert 1500.0 == 0.75`), so "the value assertion pins
nothing" is NOT what the plan concluded and I am not correcting that.

**What is wrong is the narrower sentence at `plan:481-482`:** *"The step's
predicted 0.333333 needs the withheld block's raw 5000, which this implementation
has already destroyed by the time `_select_largest` runs."* That reads as "this
implementation cannot produce 0.333333". It can.

The raw open interest is **not** destroyed at the point the mutant should be
applied. `totals` at `:105-109` holds the un-withheld OI for every block,
including 0DTE, and it is still in scope at `:111` where the all-block total
would be computed. Applying mutant 5 in its faithful form - denominator = the
raw all-block OI total, taken from `totals` and passed into `_select_largest`:

```
>       assert ledger.largest.oi_share == pytest.approx(0.75)
E       assert 0.3333333333333333 == 0.75 +- 7.5e-07
FAILED test_copy.py::test_largest_excludes_zero_dte_and_its_share_uses_the_dte1_denominator
VERDICT: KILLED
```

3000/9000 against 3000/4000 - the exact pair `BRIEF-step3.md:94-97` predicted.

The recorded pass applied the mutant to the line the test names (`dte1_total`
inside `_select_largest`, post-withholding) rather than to the semantics the
step named ("over the all-block total"). The applied edit does not compute the
all-block total at all: it computes 4000 twice. So "equivalent" is a property of
**where the mutant was placed**, not of the implementation, and the same
`pin-the-defect` clause the plan quotes - mutate at the seam the caller observes,
not at the line - is what separates them. Here it ran in the under-reporting
direction and made a live guard look dead.

Two consequences worth recording. **The sequence contract is what the plan should
carry forward, not the equivalence**: step 6 reuses `oi_share`, and if "mutant 5
is equivalent" is believed there, a real denominator defect will read as
unkillable-by-design. And this does **not** rescue the independence argument
above; it is orthogonal. Test 5b is stronger than recorded, *and* reasons 2 and 3
are still one lever.

### The no-space weekly cannot reach step 5, so following the spec was right twice over

`extract_option_root("OG1M6P5755")` returns `None`. So does
`parse_option_symbol("OG1M6P5755")`, whose docstring already declares the
boundary: *"Weekly roots are only recognised in the spaced live form; the
compact form stays monthly-only."* (`options/feeds/config.py:361-362`). The new
function therefore **agrees with** the only existing parser rather than
contradicting it, which is what P72's concern asks for.

And the shape cannot reach the ledger on the live path. `nats_options_feed.py:1577-1583`
drops any quote whose symbol `parse_option_symbol` rejects, and
`tests/options/test_rithmic_feed.py:390-412`
(`test_filter_discovered_options_monthly_only`) asserts the compact weekly
`OG1J6C2800` is filtered out at discovery. Two independent upstream gates. The
only producer that would bypass them is `replay_feed.py:101-111`, which takes
symbol, strike and expiration straight from JSON - a dev and test path.

**Judgment: the decision to follow the spec rather than fix it was correct.**
The gap is a documented boundary of the existing parser, not a divergence from
it. Worth one line in the module docstring so the next reader does not
"fix" it into a silent `OG`.

---

## Axis 3: test strength on both axes

**Resilience: CLEAN.** No test reaches into private state (`scripts/test_hygiene.py`
would refuse it; I re-read all 199 lines and there is none). No test asserts on a
rendered string. No test sleeps. Every assertion goes through the returned ledger
or the serialized payload, which is the seam a caller observes. There is no
prefactor to judge, because the step creates two files and edits none, so the
resilience axis has little to measure here beyond those shapes - and they are
good. There is no whole-object comparison anywhere in the file.

The `hasattr` guard at `:121-122` and the positional indexing at `:177-180` are
the only structural couplings, and both are defensible: the first is a negative
guard the plan asked for by name, the second pins a real sort order.

**Sensitivity: this is where the step under-delivers.** The recorded seven-mutant
pass is honest and well run - the applied state was proved with `git hash-object`
at each run, which is exactly the right defence against a silent no-op, and five
of seven predictions were corrected against measurement rather than asserted. But
seven mutants aimed at the seven behaviours the step happened to name is not
coverage of the output the step specified. Eight further mutants aimed at the same
seam, on scratchpad copies, returned **four survivors**, and none is exotic: the
volume-share denominator (F4), `total_volume` (F5), the `unit` label (F6) and the
`largest` tiebreak (F7). Three of the four are fields the plan's own output list
names.

**One structural note on the red commit, and it is not a criticism of the
implementer.** The red state is `ModuleNotFoundError` at `EXIT=2`, which is a
*collection* error: all ten tests fail identically, for a reason unrelated to any
behaviour any of them pins. The red commit therefore proves the tests predate the
module - which is what it is for, and it did that - but it carries **no**
discriminating information about whether an individual assertion is load-bearing.
On a new-module step the whole sensitivity load falls on the mutation pass, and
the four survivors are what that means in practice. Worth carrying into step 4,
which is also a new-file step.

**Vacuous assertions: CLEAN, and this was checked deliberately** because
`BRIEF-step3.md:311-319` flags it as step 2's deferred defect (D554, a field
constant at `False`). Both places it could have happened carry a discriminating
fixture: test 4 asserts `BACK.volume_share is None` **and**
`FRONT.volume_share == 1.0` (`:102-103`), and test 5 asserts
`EVAL_DATE.total_open_interest is None` **and** `BACK.total_open_interest == 300`
(`:117-120`). The brief's instruction was followed exactly.

---

## Refuted

Six raw findings did not survive.

1. **"Importing the private `_json_serializer` is the wrong seam."** Refuted.
   `Grep json_serializer src` returns three hits: the definition at
   `booksmart_data.py:41` and `json_serializer=_json_serializer` at `:99` and
   `:111`, both on the async engine constructors. It IS the production JSONB
   path, so the import tracks the engine rather than a copy of it, exactly as
   the plan argued. It is also in the ARRANGE, so `scripts/test_hygiene.py` is
   satisfied. If it moves, the test breaks loudly at import - which is the
   correct place for that break.
2. **"The CBOE-first ordering in `extract_option_root` is arbitrary."** Refuted,
   and it is load-bearing. `_GC_TOKEN` on `"SPX2"` (i.e. `"SPX260318..."[:4]`)
   matches and yields `"SP"`, so GC-first would mislabel every SPX chain.
   Test 9's SPX and SPXW arms pin the ordering.
3. **"`assert not hasattr(block, 'oi_share')` is a change-detector."** Refuted.
   It is a negative structural guard the plan asked for by name, it does not
   move under rename/extraction of anything else, and it fires only on the
   thing it exists to catch. (It is `hasattr`, so a `__getattr__`-based or
   dict-based block could still slip past - noted, not a finding at this shape.)
4. **"The withheld-reason string should be asserted exactly."** Refuted. The
   test asserts `is not None`, which is what the plan asked for ("with its
   reason set") and is the narrow assertion `pin-the-defect` prefers over
   pinning a human string. Mutant E survived and that is correct behaviour.
5. **"`LedgerQuote.is_call`/`strike`/`gamma` are speculative fields."**
   Refuted as scope drift - the plan's "The input" paragraph names all three
   explicitly. They are inert at this step (nothing in
   `build_expiration_ledger` reads them) and step 6 needs gamma. Left as an
   observation, not a finding.
6. **"The `<=` in `:134` will misclassify already-expired blocks in
   production."** Refuted as a live defect: `engine.py:476-477` drops `dte < 0`
   before `records.append`, so no expired quote reaches the ledger on the engine
   path. Survives only as the label mismatch in F8.

---

## What I verified

| Check | Command | Result |
|---|---|---|
| Toolset preflight | Bash side-effect + `wc -l`; PowerShell `git rev-parse HEAD` | Bash DEAD (file absent, stdout empty); PowerShell alive |
| Full suite | `$env:PYTHONPATH="src"; python -m pytest tests -q` in mc3 | `7836 passed, 1 skipped, 26 deselected` in 248.47 s, exit 0 |
| Lint | `python -m ruff check --no-cache src scripts tests` | `All checks passed!`, exit 0 |
| Collected ids | `python -m pytest tests/options/test_expiration_ledger.py --collect-only -q` | `16 tests collected` |
| Red commit is test-only | `git show --stat ca761bb6` | `1 file changed, 199 insertions`, tests only |
| `datetime` vs `date` | `python -c` probe | comparison raises; `str()` gives `"... 00:00:00"` |
| Dataclass vs asdict on the wire | `python -c` probe through the real `_json_serializer` | dataclass -> repr STRING; asdict -> correct object |
| `extract_option_root` over 14 forms, cross-checked against `parse_option_symbol` | `python -c` probe | table in the no-space-weekly section |
| Mutation batch 1 (8 mutants, new ones) | `<scratchpad>/mut3/drive.py` on COPIES | 2 controls KILLED, survivors A/B/C2/D |
| Mutation batch 2 (recorded pass's contested pair + control + M9) | `<scratchpad>/mut3/drive2.py` | M4 KILLED by test 7, M5 SURVIVED, CTRL KILLED x3, M9 KILLED x5 |
| Mutation batch 3 (faithful mutant 5) | `<scratchpad>/mut3/drive3.py` | KILLED, `0.333 != 0.75` |

**Not checked:** the pre-commit hooks (`comment_budget.py`, `test_hygiene.py`,
`vale_changed.py`) were not run - both commits exist, so they passed at commit
time, and I read the added test lines for private-state asserts and sleeps and
found none. I did not run the `large` tier. I did not open `.env.prod` or
`.env.staging`, did not `git stash`, `git pull` or commit anything, and the mc3
worktree is byte-unchanged: every mutation ran against copies under
`<scratchpad>/mut3/`, and each driver ends by restoring the copy and printing
`restored: True`, which it did in all three runs.

---

## Verdict

**ACCEPT WITH FIXES.**

The step is genuinely good work: the module is small and pure, the root
extractor is correct on every measured form and its ordering is load-bearing and
pinned, the red commit is clean and test-only, ruff and the full suite are green
with an exactly-predicted count, and the no-space-weekly decision to follow the
spec was right for a better reason than the one recorded.

What blocks a clean accept is one boundary defect and one shape defect, both of
which the step was explicitly chartered to prevent and both of which are
invisible to every test in it:

- **F1 (blocker)**: the input type accepts the `datetime` every producer
  actually emits, and it either raises inside the pipeline or silently changes
  the wire shape.
- **F2 (major)**: passing the ledger dataclass to the column writes a Python
  repr string, and test 8's arrange does the conversion production is never told
  to do.

F1 and F2 are both fixable inside this module, in under twenty lines, without
touching step 5. F3 (front block vs front date) should be settled here rather
than discovered at step 6. F4 and F5 are one assertion each in fixtures that
already contain the right numbers.

Not escalating to `opus-reviewer` at max: this is a pure function with no engine
wiring, no persistence, no irreversible operation and no live-path exposure.
