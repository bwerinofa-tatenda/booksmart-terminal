# Brief: implement Step 3 of the mech-calendar plan, and nothing else

You are implementing **one step** of an existing, reviewed plan. The plan was written for you
specifically, it survived two adversarial review councils, and it is detailed on purpose. Follow it
rather than improving on it.

## The one thing to do

Open `tasks/mech-calendar-plan-2026-09-08.md` and read the section headed
**`### Step 3 (A). The per-expiration ledger, as a pure function`** in full, from that heading to the
`---` before `### Step 4`. That section is the specification. Everything below here is a
precondition, a gate, a correction to the plan, or a warning about a mistake that has actually been
made here.

**Do not start Step 4.** Step 3 adds exactly two new files and changes nothing that exists. If you
find yourself writing a migration, importing the options engine, or touching
`src/booksmart/options/engine.py`, you have left the step.

```
new: src/booksmart/options/expiration_ledger.py
new: tests/options/test_expiration_ledger.py
```

That is the whole file list. Nothing else, in either commit.

## This step is TWO commits, red then green

1. **Red commit**: write `tests/options/test_expiration_ledger.py` with all ten tests. Run it,
   confirm the failure is against the module that does not exist yet, and commit **only that file**.
   Do not touch `src/` in this commit.
2. **Green commit**: build `src/booksmart/options/expiration_ledger.py`.

The red commit is separate because it is the only evidence the tests were written against the
requirement rather than derived from the implementation, and nothing later can recover it. A test
committed together with the code that passes it leaves nothing behind to show it ever failed.

⚠️ **The step's test list has TEN tests, not nine.** It numbers 1 to 9 with an extra `5b` between 5
and 6. Count them off the list, not off the last number. This plan has had a count-versus-list defect
at four separate steps, so verify rather than trusting either number.

The mutation list has **seven**, and that one is correct.

## Measurements taken on YOUR base commit, 2026-09-09

Every literal below was re-run against `8e46070f`, which is the commit your worktree is on. These are
not carried from a report, and several of them replace something the step states less precisely.

### The two root rules, over the six symbols test 9 parametrizes

```
'OGQ6 C2650'            gc(token[:-2])='OG'    leading_alpha='OGQ'    cboe=None
'OGJ6C2800'             gc(token[:-2])='OG'    leading_alpha='OGJ'    cboe=None
'OG1M6 P5755'           gc(token[:-2])='OG1'   leading_alpha='OG'     cboe=None
'G1RM6 C3250'           gc(token[:-2])='G1R'   leading_alpha='G'      cboe=None
'SPX260318C05000000'    gc(token[:-2])='SP'    leading_alpha='SPX'    cboe='SPX'
'SPXW260918C05500000'   gc(token[:-2])='SP'    leading_alpha='SPXW'   cboe='SPXW'
```

`parse_option_symbol` answers `None` for both CBOE symbols, confirmed by running it. It is GC-only
and it returns no root. Do not reach for it.

### The serializer round trip, and the `None` that has to survive it

```
input   _Ledger(blocks=[_Block(date(2026,9,18),'OG',10,1.0), _Block(date(2026,10,27),None,0,None)], version=1)
output  {'blocks': [{'expiration_date': '2026-09-18', 'root': 'OG', 'total_volume': 10, 'volume_share': 1.0},
                    {'expiration_date': '2026-10-27', 'root': None, 'total_volume': 0, 'volume_share': None}],
         'version': 1}
expiration type back = str
```

Two things measured there rather than assumed. The `date` comes back as the ISO **string**, which is
the one-way degradation the step tells you to document. And **both `None`s survive**: a `None` root
and a `None` volume share serialize as JSON `null` and come back as `None`, so the
withheld-versus-zero distinction the null-handling rule creates is not destroyed at the wire.

### `json.dumps` key positions, which is why the blocks are a LIST

```
date as KEY      -> RAISES TypeError keys must be str, int, float, bool or None, not datetime.date
tuple as KEY     -> RAISES TypeError keys must be str, int, float, bool or None, not tuple
date in VALUE    -> {"expiration": "2026-09-18"}
```

### Test 5b's numbers, so you do not have to invent a fixture that discriminates

Use these, or numbers with the same property:

```
0DTE block        OI 5000     <- the greatest OI in the whole ledger
block A (DTE>=1)  OI 3000
block B (DTE>=1)  OI 1000

DTE>=1 total = 4000      all-block total = 9000
largest over DTE>=1  = A          largest over all blocks = the 0DTE block
correct share  3000/4000 = 0.75
mutant  share  3000/9000 = 0.333333
```

🔑 **The property that makes 5b work: both denominators pick the SAME block, A.** So a test that only
asserted which block was chosen would pass against the mutant. Assert the **value** `0.75`.

### Mutant 6 simulated live, so you know what a correct kill looks like

Returning the blocks as `dict[tuple[date, str], Block]` instead of a list:

```
dataclasses.asdict  -> key types ['tuple', 'tuple']     (asdict does NOT stringify keys)
_json_serializer    -> RAISES TypeError: keys must be str, int, float, bool or None, not tuple
```

And the reason the step calls it the worst-shaped trap is now measured too. Under both shapes, every
observable tests 1 to 7 can reach is **identical**:

```
list  n_blocks=2 roots=['OG','OG1'] total_volume=14 front=2026-09-18
dict  n_blocks=2 roots=['OG','OG1'] total_volume=14 front=2026-09-18
```

So tests 1 to 7 passing is not evidence about the shape. Test 8 is the only thing that sees it.

## FIVE corrections and findings the step's own text does not carry

These were found at pre-flight. Each one would have cost you a cycle.

### 1. `tests/options/` ALREADY EXISTS and already has `__init__.py`. Do not create one.

Measured: 34 files, `tests/options/__init__.py` present. This is the opposite of the previous step,
where the directory had to be created, so do not carry that habit forward. Read the directory before
you write into it.

### 2. The branch ORDER in `extract_option_root` is unspecified, and the obvious order is wrong

The step says "exactly two branches and a `None` fallthrough" and does not say which goes first. It
matters, because the GC rule applied to a CBOE symbol does **not** fall through:

```
gc_rule('SPX260318C05000000') = 'SP'
```

`'SP'` is a plausible-looking root that no product has. A GC-first implementation therefore mislabels
every CBOE symbol silently rather than failing.

**Try the CBOE grammar first**, because it is fully anchored and can be matched exactly:
`^[A-Za-z]+\d{6}[CP]\d+$`. The GC branch is the fallthrough.

⛔ **And do NOT fix this by gating the GC branch on `symbol.startswith("OG")`.** That is the other
obvious repair and it is also wrong: `G1RM6 C3250` is a real GC weekly root and does not start with
`OG`. Test 9 carries it.

### 3. The ledger builder does NOT call `extract_option_root`. Step 5 does.

The step says this module owns producing the root, which is true, and it is easy to read that as
"the builder parses symbols". It does not. Step 5's own text is explicit: it calls
`extract_option_root(q.symbol)` when it builds the input records and **passes the result through as a
value**.

So: the input record carries a `root` field, already extracted. `extract_option_root` is a sibling
public function in the same module, exercised by test 9 and by nothing else. Keeping them uncoupled
is deliberate, and the step says why: test 1's two roots are the test's own fixture, so test 1 cannot
be trusted to cover the extractor.

### 4. Two of the plan's own line citations have drifted by 8. Anchor on the identifier.

```
plan says   parse_option_symbol at options/feeds/config.py:344    actually :352
plan says   product computed and discarded at :392                actually :400
```

The plan is right about both facts and wrong about both numbers. This repo's guidance says to anchor
on the identifier rather than the line, and this is why. Grep for `def parse_option_symbol`.

### 5. Test 8's import is safe with nothing running, and the plan's ban on retyping it is executable

The step tells you to import the real serializer:
`from booksmart.core.booksmart_data import _json_serializer`, and forbids hand-copying
`json.dumps(..., default=str)`. A reasonable worry is that importing that module needs a database.

Measured: it imports and runs in a plain script with no database, no NATS and no containers. So the
instruction is executable as written. Do not retype the serializer; a hand-copy agrees with your own
test forever and stops tracking the engine the moment the real one changes.

Also measured: `scripts/test_hygiene.py` **passes** the test 8 shape the step prescribes, with the
`_json_serializer` call in the arrange. Run against the prescribed test plus a deliberate control
(`assert ledger._blocks == []`), it returned exactly one finding, the control. So the private name in
an arrange is fine and the private name in an assert is not, which is the rule.

## One more measured detail, and do not match on it

The step quotes the `None`-root sort failure as
`'<' not supported between instances of 'NoneType' and 'str'`. Measured, the operand order comes back
the other way round:

```
'<' not supported between instances of 'str' and 'NoneType'
```

The fact is right and the string is not stable. Never assert on that message. The guarded form
`sorted(rows, key=lambda r: (r[0], r[1] or ""))` works and is what step 6 will use.

## The comment-budget gate, again

The step asks you to document the one-way `date` to `str` degradation in the module docstring. This
repo runs `scripts/comment_budget.py` off the pre-commit hook: a **docstring caps at 15 added lines**
and a **consecutive comment block at 3**, scoring ADDED lines only.

If the explanation genuinely needs more, the escape hatch is real and is the intended mechanism:
`# budget: <one-line reason>` at the site. Use it rather than deleting the explanation or reaching
for `--no-verify`. Try to fit it first.

## Gates. Run these; paste the output in your final message.

```
PYTHONPATH=src python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

The `--no-cache` is load-bearing. Without it ruff's mtime-keyed cache can report clean on a tree that
is not, and the failure direction is a false CLEAN, which is silent because a pass is empty output.

**Measure your OWN baseline first, in this worktree, before you change anything.** Run the suite and
record the number. Then the passing condition is a DELTA: your ten new tests pass and **no existing
test changes state**. Do not trust any absolute pass count quoted from another tree or another
session; several sessions commit to this repo daily and a count handed across trees is stale on
arrival.

This step adds two files and edits none, so the delta should be exactly your ten tests. Anything else
moving is a defect in your change.

## Mutation. Seven, applied one at a time, each reverted.

Apply each, confirm the named test fails, restore, and report all seven.

1. Front expiration becomes the LATEST block. Test 2 fails.
2. Zero-volume share becomes `0.0`. Test 4 fails.
3. Key blocks by expiration only, dropping the root. Test 1 fails.
4. Let 0DTE blocks into the `largest` candidate set. Test 5b fails.
5. Compute `largest.oi_share` over the all-block total instead of the DTE>=1 total. Test 5b's
   **value** assertion fails, at 0.333333 against 0.75. This is the subtle one.
6. Return the blocks as a `dict` keyed by the `(expiration_date, root)` tuple. Test 8 fails with
   `TypeError: keys must be str, int, float, bool or None, not tuple`. ⚠️ **Tests 1 to 7 keeping
   passing is the POINT of this mutant rather than a defect in it**, and it is measured above: every
   observable they can reach is identical under both shapes.
7. Replace `extract_option_root`'s GC branch with the leading run of letters. Test 9's `OG1M6` case
   fails and the CBOE cases keep passing. Test 1 may keep passing too; that asymmetry is the point.

🔑 **Mutate at the seam the caller observes, which is the returned ledger, not at the line a test
names.** Aiming a mutant at the line the test points to lets the test choose its own mutant, which is
circular.

## Project rules that bind, and are enforced in code

- `PYTHONPATH=src` is mandatory. The editable install resolves `booksmart` to a SIBLING repo, so
  without it you are testing another tree.
- **No emoji in any code file.** Not in a comment, a docstring, a log message or a test name.
- **Test sizes are declared.** All ten tests are `@pytest.mark.small`. `--strict-markers` is on, so a
  typo in a marker is a collection error, not a warning. Small means no socket, no subprocess, no
  sleep, no database and no wall clock.
- **No test may depend on `date.today()`.** Every test pins explicit dates. A 0DTE block means a
  block whose expiration equals the evaluation date you pass in, not a block that happens to be
  today.
- **Private state may ARRANGE, never ASSERT**, enforced by `scripts/test_hygiene.py` over added test
  lines.
- **Commit messages**: subject at most 72 chars, the summary after the `type(scope):` prefix at most
  50 and lowercase, blank line before the body, body wrapped at 72, no trailing period, **no em
  dash**, and **no AI attribution footer of any kind** (no `Co-Authored-By`, no "Generated with"). A
  hook enforces all of it. Pre-check before committing:
  `python scripts/hooks/commit_msg_check.py <your-message-file>` and expect exit 0.
- Do not use `git stash` or `git pull` in this worktree.

## Anti-goals, from the step

- **No database, no engine import, no I/O.** The new module must be importable with nothing running.
  Your test file may import `booksmart.core.booksmart_data` for the serializer; the module under test
  may not.
- **There is no `oi_share` field on a block. None.** It exists once, at the top level, on `largest`.
  Test 5 asserts its absence with `not hasattr(block, "oi_share")` on purpose, so a later reader who
  adds it back fails there rather than shipping it.
- **Never compute or expose the 0DTE open-interest share.** The output shape is built so that this is
  unreachable rather than guarded: no block carries a share to leak, the 0DTE block carries no OI
  total to derive one from, and `largest` cannot select a 0DTE block. Do not add a guard; do not add
  a field that would need one.
- A block with zero total volume has a volume share of `None`, not `0.0`. Zero and unknown are
  different answers and a later step renders them differently.
- Do not persist anything, and do not wire this into the engine. That is step 5.

## The review axis, and it is now measured over three steps rather than predicted

Your step 0, step 1 and step 2 work was reviewed. The weakness you were originally graded on
(inventing a pattern instead of reading the existing one) did **not** recur on any of the three. What
recurred on **all three** is a **cross-file interaction**: files each correct on their own,
disagreeing with each other.

- Step 0: a script execs a test module to reach a fixture, and that test module gained an import-time
  read of the artifact the script exists to create. From a clean state the script could not run.
- Step 1: the change made two docstrings in other modules false, sixty lines and one module away.
- Step 2: a comment claimed its name table matched a shipped table verbatim; it accounted for 10 of
  12 entries.

**No gate can see this class**, because a gate reads the finished tree and these are defects of
agreement between files. So before you commit, ask specifically: what else in this repo states or
assumes something my change just made false?

⚠️ **This step is the hardest one yet to answer that on, because it adds files and edits none, so the
obvious answer is "nothing".** That is not quite true. The candidates here are claims this module
makes ABOUT other code: any docstring or comment you write describing what `parse_option_symbol`
does, what the engine's pass 1 record carries, what the serializer covers, or what a later step will
do with the ledger. Every one of those is a cross-file claim, and step 2's defect was exactly that
shape. If you write one, verify it by opening the file rather than by trusting this brief.

## Step 2's deferred finding, which is not yours to fix but is worth knowing

Step 2 shipped a field, `is_ordinary_trading_day`, that is the constant `False` at every construction
site, so the test asserting on it cannot fail. It is recorded as D554 with a gate. The general lesson
applies to you here: **an assertion on a field that only ever takes one value is vacuous even though
the test passes.** Test 4 (`volume_share is None`) and test 5 (`total_open_interest is None`) are the
two places in this step where that could happen. Make sure the fixture for each has at least one
block where the field takes the OTHER value, so the assertion is discriminating rather than
tautological.

## What to report when you are done

1. The two commit shas, and confirmation the red one is test-only.
2. Your measured baseline, and the final suite result, as counts.
3. The ruff result.
4. All seven mutants: applied, which test failed, restored. For mutant 5, report the two share
   values. For mutant 6, report whether tests 1 to 7 stayed green.
5. Anything you found that the step or this brief got wrong. Say so plainly; five corrections came
   out of this step's pre-flight and they were worth more than the step's own text.
