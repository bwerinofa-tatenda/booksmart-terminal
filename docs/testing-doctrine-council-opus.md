# DE-49 council, OPUS leg: BookSmart testing-doctrine upgrade

```
STATUS: complete
LAST UPDATED: all ten findings written up with their commands, nine refutations
      recorded, both closing gates run, verdict written. This leg is done.
TOOLS: Bash WORKS (probe `echo probe-k7m2q9 > scratchpad/bashprobe.txt` wrote the file;
       PowerShell Test-Path confirmed it True). PowerShell WORKS. Read/Grep/Glob work.
       Mechanical gates were available throughout and every claim below is executed
       unless labelled ANALYTIC at the claim itself.
LEGS: opus (this file): blind review COMPLETE, written before any other leg was seen.
      codex: dispatched concurrently by the caller; NOT visible to this leg and NOT
      captured here. This file is ONE LEG ONLY; consolidation is the caller's job.
CONFIRMED: O1 comment_budget single-rev false clean; O2 both gates ignore git's return
      code; O3 hardcoded-port socket tests returned to the default gate; O4 the
      resilience criterion collides with the private-arrange rule and its signal is
      confounded; O5 three definitions of `small`; O6 1da83e46 is not behaviour-
      preserving; O7 a git-quoted path is silently skipped by two gates; O8 the
      header-walk extraction left one of three copies; O9 the 1,016/136 private-state
      figure does not reproduce; O10 the pgdata patch puts host disk state in small
      tests.
      REFUTED: R1-R9, listed in the cull.
OUTSTANDING: nothing this leg intended to check is unfinished. Two things I chose not
      to attempt and say so: I did not check out any commit (read-only), so the red
      state of 26275613 was reproduced by reconstructing its double rather than by
      running the committed tree; and I applied no mutants, because that needs a write.
```

Subject: the four-part testing-doctrine upgrade (doctrine text, size taxonomy with
per-size timeouts, `scripts/test_hygiene.py`, applied fixes), 37 commits
`91b2d665`..`337e7ff1`.

**Cull: 19 raw candidates -> 10 verified, 9 refuted.**

---

## Method and environment

- HEAD at review time is `d35d1615`, one commit past the package's last (`337e7ff1`);
  the extra commit touches only `tasks/cob-regime-badge-2026-09-01.md`. The working
  tree also carries uncommitted edits from the other session
  (`src/booksmart/indicators/liquidity/dynamics.py`, `tests/test_liquidity_indicator.py`).
- Every citation is resolved with `git show <sha>:<path>` and written `<sha>:<path>:<line>`.
- Everything below is executed. Where a step could not be executed under the read-only
  constraint it is labelled at the claim.

### The two closing gates

```
$ PYTHONPATH=src python -m pytest tests -q --durations=15
7426 passed, 2 skipped, 25 deselected, 242 warnings in 263.40s (0:04:23)

$ python -m ruff check --no-cache src scripts tests
All checks passed!
```

Green. No failure to triage for scope. The task file records
`7424 passed, 2 skipped, 25 deselected, 242 warnings in 276.79s` at `337e7ff1`; the
skip, deselect and warning counts reproduce exactly and the +2 is the other session's
uncommitted work.

---

## Findings

### O1 - MAJOR. The `--range` false clean the package fixed in one gate is still open in its twin

`d024eeda`/`bdd25a66` are the red/green pair that closed F14: `test_hygiene.py --range <single-rev>`
diffed the working tree against that rev, found nothing under `tests/`, and exited 0
reporting nothing. The fix:

`bdd25a66:scripts/test_hygiene.py:271-272`
```python
        if ".." not in rev_range:
            raise ValueError(f"--range takes base..head, not a single rev: {rev_range!r}")
```

`scripts/comment_budget.py` is the same gate, written the same way, wired into the same
hook, and has no such check:

`HEAD:scripts/comment_budget.py:221-226`
```python
def findings(rev_range: str | None = None) -> list[str]:
    if rev_range:
        diff_args = ["diff", "-U0", "--diff-filter=ACMR", rev_range]
        rev = rev_range.rsplit("..", 1)[-1] or "HEAD"
        base = rev_range.split("..", 1)[0] or "HEAD"
```

With a single rev both `rsplit` and `split` return that rev, so both ends point at the
same commit and the diff runs against the working tree: exactly the F14 shape.

**Failure.** Auditing a past commit with `python scripts/comment_budget.py --range <sha>`
on a clean tree returns exit 0 and no output, which reads as "that commit was within
budget". It says nothing about that commit at all.

**Verified**, throwaway repo seeded with an over-budget comment block:

```
=== comment_budget: SINGLE REV (the F14 shape) ===
exit=0
```

against a two-dot control on the same repo that reports the finding and exits 1.

F14 was found in one file and fixed in one file. The defect is in the shared shape, and
the task file records `comment_budget.py` as the model `test_hygiene.py` was written from.

**Fix:** duplicate the `".." not in rev_range` guard into `comment_budget.py` with an arm
mirroring `d024eeda`'s, or lift it into whichever module the other imports.

---

### O2 - MAJOR. Both gates discard git's return code, so a range git rejects is a silent pass

Neither the `..` guard nor anything else catches a range git refuses, because the
subprocess wrapper throws the return code away:

`bdd25a66:scripts/test_hygiene.py:235-236`, identical at `HEAD:scripts/comment_budget.py:212-213`
and `HEAD:scripts/check_encoding.py:135-136`:
```python
def _git(args: list[str]) -> bytes:
    return subprocess.run(["git", *args], capture_output=True, check=False).stdout
```

A failed `git diff` writes to stderr, exits 128, and leaves stdout empty. `findings()`
iterates an empty diff, returns `[]`, and `main()` exits 0.

**Failure.** `--range <typo-sha>..HEAD`, `--range ..HEAD`, a range naming a branch that
does not exist, or a range across a shallow boundary all report a clean gate. This is the
class the brief names: a check whose pass is empty output cannot be told apart from a
check that never ran.

**Verified**, throwaway repo whose HEAD adds `time.sleep(4)` to a test:

```
=== control: real two-dot range ===
test_hygiene: refusing the commit.
test_hygiene: tests/test_a.py:19: a test sleeps for 4s
exit=1
=== A: bogus base sha ===
exit=0
=== C: empty base side (..HEAD) ===
exit=0
```

and the mechanism:

```
$ git diff -U0 --diff-filter=ACMR deadbeefdeadbeefdeadbeefdeadbeefdeadbeef..HEAD -- tests
fatal: Invalid revision range deadbeefdeadbeefdeadbeefdeadbeefdeadbeef..HEAD
git exit=128
```

Note that case C (`..HEAD`) passes the F14 guard: the string contains `..`, git rejects
the range, and the gate reports clean. **The guard checks the string's shape; it does not
check that git accepted it.** So O2 is not a subset of O1 and fixing O1 does not close it.

**Fix:** `check=True` in `_git`, or capture the return code and raise on nonzero. One line
per file. An arm passing a range git rejects and asserting a nonzero exit pins it.

---

### O3 - MAJOR. F8 returned four socket-binding tests with hardcoded ports to the project's default verification gate

`1bbc95a4`/`f8301df4` are the red/green pair for F8: the whole of `tests/e2e/` had been
deselected, which took a WebSocket auth gate and a UOA contract out of the default run,
so the hermetic files were re-declared at their true size. `tests/e2e/test_uoa_e2e.py`
was declared `medium`:

`f8301df4:tests/e2e/test_uoa_e2e.py:35`
```python
pytestmark = [pytest.mark.asyncio, pytest.mark.medium]
```

Four of its thirteen tests start a real `WebSocketServer` on a **fixed** port and connect
to it:

```
f8301df4:tests/e2e/test_uoa_e2e.py:312   event_bus, port=18765, ...
f8301df4:tests/e2e/test_uoa_e2e.py:321   websockets.connect("ws://localhost:18765", ...)
f8301df4:tests/e2e/test_uoa_e2e.py:353   port=18766      :361  ws://localhost:18766
f8301df4:tests/e2e/test_uoa_e2e.py:380   port=18767      :388  ws://localhost:18767
f8301df4:tests/e2e/test_uoa_e2e.py:409   port=18768      :418  ws://localhost:18768
```

`AGENTS.md` states as a standing fact that **two sessions share this working tree**, and
`python -m pytest tests -q` is the project's mandated pre-close gate. Two concurrent runs,
or any host where something holds 18765-18768, now fail that gate for a reason unrelated
to the change under test.

**Verified.** Holding 18765 with a scratch socket, then running the file under the default
settings:

```
E  OSError: [Errno 10048] error while attempting to bind on address ('127.0.0.1', 18765):
   [winerror 10048] only one usage of each socket address (protocol/network address/port)
   is normally permitted
FAILED tests/e2e/test_uoa_e2e.py::test_websocket_server_broadcasts_uoa_event
1 failed, 11 passed, 1 skipped in 8.24s
```

And it is in the default gate: the full-suite run above lists
`tests/e2e/test_uoa_e2e.py::test_websocket_server_broadcasts_uoa_event` in the fifteen
slowest durations at 4.11s.

This is a **regression the package introduced.** Before `f8301df4` those tests were
deselected and could not collide. The fix that returned them to the gate did not look at
what they bind.

**The correct pattern is already in the same directory**, in the sibling file the same
finding recovered:

`f8301df4:tests/e2e/test_ws_auth_gate.py:41,46-47`
```python
    return WebSocketServer(EventBus(), port=0, auth_config=auth_config or _make_auth_config())
    ...
    port = server._server.sockets[0].getsockname()[1]
    return f"ws://127.0.0.1:{port}"
```

**Fix:** `port=0` at the four sites and read the bound port back. Note the read is
`server._server.sockets[0]`, private state, which the doctrine permits because it
ARRANGES the client's URL rather than asserting anything. **This is the one I would fix
first**: it degrades the gate every other rule here depends on.

---

### O4 - MAJOR (doctrine). The resilience criterion contradicts the private-arrange rule, and its signal has two causes

This is the "does the doctrine do what it claims" finding, and it sits in the central
claim rather than at its edges. Two halves.

**Half one: the criterion collides with the doctrine's own endorsed practice.**

The resilience instrument, `~/.claude/skills/pin-the-defect/SKILL.md:116-117`, as narrowed
by `acef3298`:

> the evidence is an edit to an **arrange or an assert** - the test had to be taught the
> new shape of the internals before it would pass again.

The arrange rule, eight lines below at `SKILL.md:124-126`:

> **private state may ARRANGE, never ASSERT.** Reaching into an object to force it into an
> awkward state is a shortcut around a long setup, and if the internals move the arrange
> breaks loudly, at the point of the change, which is where you want it.

These cannot both hold. A prefactor's job is to move internals. A test that arranges
through private state is designed to break at that point, and the doctrine says so
approvingly. The prefactor rule then reads that same breakage as the signature of a change
detector. `~/.claude/CLAUDE.md` §12 states it without even the arrange/assert
qualifier, so it is broader there: *"If it forces a test edit, you have found a change
detector and the edit is the evidence."*

**Failure.** A `MonitoringService` test arranging with `svc._last_alert_at = ...` (legal,
endorsed) needs editing the moment a prefactor relocates that attribute. Under
`SKILL.md:116` the author must classify their own legal test as a change detector and
rewrite it, or quietly decide the rule did not mean this. The second is what will happen,
and then the resilience axis has no criterion left and each author applies their own.

**A worked instance from inside the package itself**, which is why this is not theoretical.
`tests/test_suite_sizes.py:133-138` hardcodes four class names, and renaming
`TestEventTypeRouting` in `tests/e2e/test_websocket_contracts.py:155` (a pure rename,
behaviour unchanged) breaks that test and forces an edit to the constant it reads. Under
`SKILL.md:116` that is an arrange edit and therefore a change detector; under AGENTS.md's
"following a moved symbol is not evidence: an import, a name, a constructor call" it is a
name and therefore not. **The criterion returns both answers for the same edit**, and the
edit is in the file that enforces the doctrine. (R6 below establishes the test itself is
correct and should not change.)

**Half two: when the instrument does fire, its signal is confounded.**

A prefactor that forces a test edit is evidence of a change detector *or* of a prefactor
that was not behaviour-preserving. Nothing distinguishes them, and the package's first
real prefactor is the second case (O6). An instrument whose one signal has two causes,
one of which the package itself produced on first use, does not measure what the doctrine
says it measures.

**Verified by reading**, ANALYTIC as to future consequence: no commit in the package has
hit half one yet, because all three prefactors avoided it - `ef76e15e` touched no test
file, `1da83e46` and `806ac040` are declared test-support restructurings which the
doctrine says measure no resilience. Latent, which is when it is cheapest to fix.

**Fix, two sentences.** (a) The evidence of a change detector is an edit to an **assert**,
or to an arrange that exists only to reach past the seam the test asserts through;
following a moved private attribute in an arrange is excluded by the same clause that
excludes following a moved import. (b) A prefactor that forces a test edit obliges you to
show the prefactor was behaviour-preserving first, because otherwise the edit is evidence
about the prefactor and not about the test. Both files.

---

### O5 - MINOR. Three definitions of `small`, and the authoritative one is the shortest

`SKILL.md`, `AGENTS.md` ("Test layout quirks") and `~/.claude/CLAUDE.md` §12 all define
small as one process, memory and the source tree, and **no socket, no subprocess, no
sleep, no database, no wall clock**.

What `pytest --markers` prints to an author is:

`HEAD:pyproject.toml:80`
```
    "small: no socket, no subprocess, no sleep, no disk beyond the source tree",
```

**No database** and **no wall clock** are gone, and "no disk beyond the source tree"
appears, which no other statement carries. `tests/test_suite_sizes.py:5-6` drops the same
two. The definition an author reads at the keyboard is looser than the doctrine's, in the
two dimensions that matter most for the failure `ac48fc24` fixed: that test was a
*wall-clock* dependency taking 122.43s while classified as a unit test.

Stated with it, because it is the same class of problem: the **wall-clock** figures in the
DONE list are not reproducible. The full suite reproduces at 263.40s against a recorded
423.15s at `62644d1d` and 276.79s at `337e7ff1`, on a host two sessions share. Test
counts, deselect counts and warning counts all reproduce exactly, so this is about
labelling a timing as an observation rather than a measurement, not about accuracy.

**Fix:** make `pyproject.toml:80` quote the doctrine's definition verbatim. It is the only
copy a developer sees without opening a document.

---

### O6 - MAJOR (process). `1da83e46` is declared behaviour-preserving and is not, its pinning test lands in the following commit, and the evidence offered cannot see either

The package's flagship rule is the three-commit shape: prefactor first, alone,
behaviour-preserving, touching no arrange and no assert; then red; then green. The first
exercise of it on shared doubles violates it in three ways.

`1da83e46`'s own message:

> Test-support restructuring, alone and behaviour-preserving, which is the third legal
> commit shape the doctrine names.
> ...
> No arrange and no assert moved.

and, four paragraphs later in the same message:

> FakeNatsClient.subscribe now carries the real client's parameter order, queue ahead of
> cb, so a positional callback fails here exactly as it would against a broker, and a
> missing cb raises instead of recording None.

The diff confirms the second. Deleted from `tests/test_nats_feed_bridge_restart.py`:

```python
    async def subscribe(self, subject: str, cb: Callable[..., Awaitable[None]], **kwargs):
    async def publish(self, subject: str, payload: bytes) -> None:
```

Added at `1da83e46:tests/fakes/nats_client.py`:

```python
    async def subscribe(self, subject: str, queue: str = "",
                        cb: Callable[..., Awaitable[None]] | None = None, **kwargs) -> FakeSubscription:
        if cb is None:
            raise TypeError(f"FakeNatsClient.subscribe({subject!r}) needs cb=; the real client's "
                            "future-based and iterator modes are not faked here")
    async def publish(self, subject: str, payload: bytes = b"") -> None:
```

`cb` moves from required-positional-second to optional-third, a call that used to bind a
callback now binds a queue-group name and then raises, and `publish` gains a default.

1. **It is a behaviour change inside the commit the doctrine defines as having none**, so
   the commit cannot be reverted to isolate either half.
2. **The test that pins the new behaviour is in the next commit.**
   `test_a_positional_callback_is_refused_by_the_fake_as_it_would_be_by_a_broker` arrives
   in `cf642c08`, so the behaviour shipped one commit ahead of the test that pins it -
   green before red, on the package whose binding rule is "the failing test is committed
   on its own, first, so the red state is in git history".
3. **The evidence offered for behaviour preservation cannot see the change.**
   `tasks/testing-doctrine-2026-09-02.md:494-497` says: *"Re-run after `1da83e46` it reads
   80 distinct, 33 duplicated, and the two names that left are exactly `FakeNatsClient`
   and `FakeWebSocket`. Nothing else moved, which is what a behaviour-preserving
   test-support prefactor should look like from outside."* That census counts **names**.
   It is structurally incapable of noticing that one of those two names changed its
   signature and started raising. So the file offers as proof an instrument blind to the
   thing being proved - which is the same defect the file itself documents two paragraphs
   earlier about the first census run.

**Verified:**
```
$ git show 1da83e46 --stat -- tests/fakes/
 tests/fakes/__init__.py | tests/fakes/nats_client.py | tests/fakes/ws_connection.py
$ git show cf642c08 --stat -- tests/fakes/test_contracts.py
 tests/fakes/test_contracts.py   (new file)
```

The change itself is **correct and an improvement**: the real
`nats.aio.client.Client.subscribe` does take `queue` second, and `cf642c08`'s contract arm
proves it against the installed library. The finding is that it is in the wrong commit and
that the record asserts a property its own evidence cannot establish. MAJOR because the
deliverable of this package is the process, and this is the process's first application.

**Fix:** nothing in the tree. Correct the record: say that `1da83e46` carried a deliberate
behaviour change to `FakeNatsClient.subscribe` whose pinning arm landed in `cf642c08`, and
that the name census is evidence about names only. Otherwise a later reader cites it as
the worked example of a clean prefactor.

---

### O7 - MINOR. A git-quoted path is silently skipped by two of the three pre-commit gates

Root cause, `HEAD:scripts/check_encoding.py:90`:
```python
            path = None if target == "/dev/null" else target.removeprefix("b/")
```
Git quotes a path containing a byte >= 0x80 (and `"` or `\`) in the `+++` header, so
`target` is `"b/tests/test_café.py"` including the literal quotes, and `removeprefix("b/")`
does nothing. Downstream:

- **`scripts/test_hygiene.py:283`** filters `if not scores(path) or not path.endswith(".py")`.
  The quoted path starts with `"b/` and ends with `"`, so both are False and the whole
  file is dropped with no message.
- **`scripts/comment_budget.py:239-242`** reaches `_blob(rev, path)`, `git show` fails on
  the quoted name, and `blob is None -> continue` drops the whole file. This is the
  reachable case for the `_blob is None` skip.
- **`scripts/check_encoding.py`** still fires, but prints an unusable citation
  (`"b/caf\303\251.py":2`).

**Verified.** Throwaway repo, one staged file `tests/test_café.py` containing `time.sleep(3)`:

```
=== staged now ===
"tests/test_caf\303\251.py"
=== GATE (only the non-ASCII file, which sleeps 3s) ===
exit=0
```

and separately, one staged module `café_mod.py` whose body is a 12-line comment block
(86% comment):

```
=== BOTH staged ===
comment_budget: refusing the commit.
comment_budget: plain_mod.py:2: this change adds 12 lines to a block, cap 3
comment_budget: this change is 86% comment and docstring (12 of 14 added lines), cap 50%
exit=1
=== ONLY the non-ASCII-named module, same 12-line comment block ===
"caf\303\251_mod.py"
exit=0
```

A path with a **space** is handled correctly (git does not quote it, and the parser strips
the trailing tab), so the trigger is specifically a quoted path.

**Likelihood, stated plainly rather than inflated:** no test file in this repo has a
non-ASCII name, all 401 are ASCII, and adding one would be unusual. That is why this is
MINOR and not MAJOR. It is still a demonstrated silent false clean in two gates, and it
also distorts the share cap even when the gate does fire, because the dropped file leaves
the denominator.

**Fix:** one flag. Pass `-c core.quotepath=false` to the diff invocation in `_git`, or
unquote in `diff_rows`. See O8 for why the fix needs applying in two places, not one.

---

### O8 - MINOR. The header-walk extraction removed one of three copies

`ef76e15e` is the prefactor: *"extract the diff header walk into diff_rows"*. Its stat is
one file:

```
$ git show --stat ef76e15e
 scripts/check_encoding.py | 25 +++++++++++++++++++------
```

`test_hygiene.py:28` imports the extracted helpers. But `HEAD:scripts/comment_budget.py:187-196`
still carries the same nine-line header walk inline, including the identical
`previous_was_minus_header` guard and the identical `startswith` tuple:

```python
        if previous_was_minus_header and raw.startswith("+++ "):
            target = raw[4:].strip()
            path = None if target == "/dev/null" else target.removeprefix("b/")
```

The docstring at `:179` justifies keeping the *function* local ("only the share cap needs
it"), which is fine. It does not justify duplicating the walk that the previous commit
extracted for exactly this reason.

**Consequence, concretely:** O7's one-flag fix to `diff_rows` reaches `check_encoding` and
`test_hygiene` and silently misses `comment_budget`'s share-cap path.

**This is the third instance of one pattern in this package**, which is the part worth
carrying: F14's `..` guard applied to one of two gates (O1); the quoted-path parser fixed
in none of three but shared by two; and the header walk extracted from two of three. A fix
to a duplicated mechanism keeps being applied to the instance where it was found.

**Fix:** `comment_budget.removed_lines_by_file` calls `diff_rows` for the header walk and
keeps only its own `@@`/`-` accounting.

---

### O9 - MINOR. The corrected private-state figure does not reproduce either

`acef3298`'s F12 corrected a 3,210-line debt figure that "counts a practice the rule
explicitly allows", replacing it with, at
`tasks/testing-doctrine-2026-09-02.md:343-345`:

> the gate's own AST count over the current tree, after its exemptions, is **1,016**
> attribute nodes across 136 files. **So the change-detector surface is about 1,000 lines,
> not 3,210**

Run through the gate's own `findings_for_source` over every tracked `tests/**/*.py` with
every line treated as added:

```
rev=WORKING TREE  test .py files=401
private-assert findings=751 across 88 files
sleep findings=65 across 28 files
unparsed=[]
```

Identical at `e9b5685b`, `337e7ff1`, `ba7dbb60` and `2234ba3a`. Counting attribute nodes
only, excluding the alias and `getattr` findings, gives **722 across 86 files**.

A grid over the five plausible variations of the count finds no combination producing
1,016/136. Every variant landing near 1,016 requires **dropping the private-method-call
exemption** (`_score_assert`'s `called` filter), which the claim says was applied:

```
skip_calls=False skip_selfcls=True  with_msg=False dunder_ok=False screaming_ok=True -> 1015 nodes / 120 files
skip_calls=False skip_selfcls=False with_msg=True  dunder_ok=True  screaming_ok=True -> 1116 nodes / 137 files
```

So the corrected number is itself about 35% high, in a commit whose subject is correcting
figures, and the phrase that will get quoted ("about 1,000 lines") should be about 750.
The ruling does not move, because it is forward-only either way, and the error runs in the
safe direction (it overstates the debt).

**Fix:** replace the figure with the gate's own output and name the command, so it can be
re-derived rather than re-typed.

---

### O10 - MINOR. The pgdata patch puts host disk state inside six modules' small tests

`c01e4d47` added, at `HEAD:tests/fakes/monitoring_db.py:60-62`:

```python
        patch(
            "booksmart.monitoring.service._PGDATA_VOLUME_PATH", tempfile.gettempdir()
        ),
```

The collector then runs for real: `src/booksmart/monitoring/service.py:1006` is
`usage = shutil.disk_usage(_PGDATA_VOLUME_PATH)` and `:1015` publishes
`db.pgdata_free_bytes` as **this host's actual free space**. `tests/test_monitoring.py`
sits at the root of `tests/`, so it is `small`, and `pyproject.toml:80` defines small as
"no disk beyond the source tree". The temp directory is not the source tree.

**The hermetic technique is already in the same file**, 500 lines below the shared double:

`HEAD:tests/test_monitoring.py:1356-1361`
```python
        monkeypatch.setattr(
            "booksmart.monitoring.service.shutil.disk_usage",
            lambda _path: SimpleNamespace(
                total=453 * 1024**3, used=159 * 1024**3, free=294 * 1024**3
            ),
        )
```

**No current flake, and I checked rather than assumed.** Nothing asserts on
`db.pgdata_free_bytes` from the shared arrangement (`grep -rn` over `tests/` returns one
hit, at `:1370`, in the test that patches `disk_usage` itself and does not use the shared
double). `db.pgdata_days_to_full` always publishes its 9999.0 sentinel under the double,
because growth needs `db.pgdata_bytes` samples and that query returns None, so the `lt`
WARNING at `service.py:386-391` cannot fire. And there is no threshold on
`db.pgdata_free_bytes` at all.

**Fix:** patch `booksmart.monitoring.service.shutil.disk_usage` in `monitoring_db` instead
of the path constant. Hermetic, deterministic, and it makes a future assertion on the
gauge possible.

---

## The cull

19 raw candidates, 10 verified above, 9 refuted below. Each refutation cost a command and
each is recorded, because a council that reports only its hits cannot be told apart from
one that did not look.

- **R1. "`import fakes` is collection-order dependent."** REFUTED. `tests/integration/__init__.py`
  exists and `tests/__init__.py` does not, so pytest's prepend import mode walks the
  basedir up to `tests/` and puts it on `sys.path` from any test file, whichever is
  collected first. `test_the_fakes_package_resolves_inside_this_repository` covers the
  shadowing half.
- **R2. "AGENTS.md's note about a function-level `@pytest.mark.timeout` surviving the hook
  is inverted."** REFUTED. The note describes the test arm: a function-level marker
  precedes the hook's appended one in `own_markers`, so an arm written that way would pass
  with the guard deleted, which is why `TestAHandWrittenTimeoutSurvivesTheHook` is declared
  at class level (`tests/test_suite_sizes.py:96-97`). Code and note both correct.
- **R3. "The doctrine hides that the prefactor fires only opportunistically."** REFUTED,
  `SKILL.md:210-214` says it outright: *"Sensitivity has a procedure, a criterion and, in a
  repo that gates it, a hook; resilience has an instrument that only fires when a
  restructuring happened to be needed."*
- **R4. "`_row_derived` counts a disk-derived gauge as row-derived, so the contract arm's
  'must be dark' claim is wrong."** REFUTED. `db.pgdata_bytes` comes from a query; the
  disk-derived gauges are `db.pgdata_free_bytes` and `db.pgdata_days_to_full` and are
  correctly excluded. Checked against `service.py:822-847` and `:867-870`.
- **R5. "The `small`-marked classes in `tests/e2e/test_websocket_contracts.py` bind
  sockets."** REFUTED. Their `_make_server()` only constructs `WebSocketServer(port=19999)`
  and never calls `.start()`. O3 stands on `test_uoa_e2e.py` alone.
- **R6. "`LIVE_STACK_CLASSES` makes `test_nothing_else_under_e2e_is_deselected` a change
  detector; assert every deselected node carries the `large` mark instead."** REFUTED, and
  this one is worth reading: **my proposed seam-based alternative is strictly weaker.** The
  mutant the arm exists to kill is dropping `@pytest.mark.small` from a hermetic class, so
  it falls back to the directory's `large` default and leaves the gate. Under
  `deselected == large-marked` that mutant satisfies the equality and survives. Under the
  whitelist it fails, because the class is not in `LIVE_STACK_CLASSES`. The property being
  pinned is inherently a list of names, so the coupling is necessary. The docstring's "11
  tests" is exact:
  ```
  $ pytest tests/e2e/test_websocket_contracts.py --collect-only -q | ...uniq -c
       11 TestBinaryWireFormat
       13 TestDepthSnapshotContract
        9 TestReplayBufferUnit
  ```
  (The rename fragility is real and unavoidable; it is evidence for O4, not against this
  test.)
- **R7. "The ~30 arms asserting `_rules(source) == ['sleep']` couple to `Finding.rule`
  rather than to what a user sees."** REFUTED. `rule` is the stable key and §12 prescribes
  exactly that ("assert the stable key and the fields that matter, not the human
  sentence"). Where the sentence carries the content, the arms assert a substring:
  `tests/scripts/test_test_hygiene.py:93` is `assert "2.5" in _check(source)[0].detail` and
  `:107` is `assert "_window" in _check(source)[0].detail`.
- **R8. "The monitoring change weakened an existing assertion."** REFUTED.
  `monitoring.pgdata_volume_unreadable` and the four swallowed-read events are asserted by
  no test before or after (`grep -rn` over `tests/` returns only the fake and the
  contract arm). Nothing was asserted, so nothing was lost; what changed is that an
  unasserted branch stopped being accidentally exercised.
- **R9. "The `26275613` red may not have been red."** REFUTED - it was, and it reproduces.
  Reconstructing `806ac040`'s double and running the arm's two assertions against it:
  ```
  execute calls : 12
  swallowed kinds: 5
     - monitoring.db_bars_age_failed
     - monitoring.db_hypertable_size_failed
     - monitoring.db_pgdata_failed
     - monitoring.db_tape_age_failed
     - monitoring.pgdata_volume_unreadable
  db.healthy present: True
  row-derived gauges published: []
  ```
  Exactly the "five kinds of swallowed read" the task file claims.

---

## What is right

The brief asks for this explicitly and it is not filler. Several of the package's most
attackable claims survived attack, and six of the seven claimed figures I could reproduce
did reproduce.

**Measurements that reproduce.**

| claim | recorded | measured here |
| --- | --- | --- |
| monitoring selection after the fix | `230 passed in 16.72s` | `230 passed, 7226 deselected in 18.25s` (`-k monitor`), against the `263.91s` baseline captured in `bnxw2x103.output` |
| `tests/e2e` default run | `63 passed, 1 skipped, 25 deselected in 15.38s` | `63 passed, 1 skipped, 25 deselected in 15.36s` |
| large tier | exactly 25 | `25/89 tests collected (64 deselected)` |
| full suite at `337e7ff1` | `7424 passed, 2 skipped, 25 deselected, 242 warnings` | `7426 passed, 2 skipped, 25 deselected, 242 warnings` (+2 uncommitted) |
| ruff | `All checks passed!` | `All checks passed!` |
| `TestBinaryWireFormat` | 11 tests | 11 |
| the `26275613` red | 5 kinds of swallowed read | 5, named identically |
| private-state debt | `1,016` nodes / 136 files | **751 findings / 88 files** - the one that does not (O9) |

**Design points that survived attack.**

- **The size hook is correctly ordered against pytest's own deselection.** The conftest
  `pytest_collection_modifyitems` runs before `_pytest/mark`'s, so the markers it adds are
  visible to `-m "not large"`. If it ran after, the whole taxonomy would be inert and the
  suite would look identical. This is the single load-bearing mechanic of part 2.
- **`--strict-markers` closes a real hole**: without it `@pytest.mark.smal` was a warning
  and the test fell through to the directory default, a size claim silently downgraded.
- **The taxonomy fails closed if `pytest-timeout` goes missing.** `pytest.mark.timeout`
  would be unregistered, `--strict-markers` makes that a collection error, and
  `pytest-timeout>=2.3` is declared in the dev extras. It cannot silently stop budgeting.
- **`ac48fc24` is a find nothing else would have reported**: a green "unit" test taking
  122.43s because 2023-dated fixture bars read as a three-year gap against a live clock,
  now 0.01s. That fix justifies the budgets on its own.
- **The strongest single idea in the package is `acef3298`'s correction, not the second
  axis**: *"mutate at the seam the user observes, not at the line the test names. Aiming at
  the named line lets the test choose its own mutant, which is circular."* That recovers
  most of the sensitivity axis for free, and the correction is honest enough to say the
  prefactor "is not the only thing standing between this doctrine and a change detector".
- **`test_the_session_double_serves_every_read_a_collect_cycle_makes` has the subtle second
  property right.** `float(MagicMock())` is 1.0, so a double that stops raising can start
  fabricating, and the "these four gauges must be dark" assert is what distinguishes the
  two. It asserts through the registry, a seam, not through the service's internals.
- **`assert_golden` raises `AssertionError` directly rather than using `assert`**, so it
  survives `python -O`, and the self-inconsistent-pin branch fires only when the hash
  matches, which is the only case where a stale count is distinguishable. The four pins are
  consistent, proved by the green suite.
- **The rulings that say "no" are the well-argued ones.** `respx` stays undeclared and is
  genuinely imported nowhere (`grep -rn respx src scripts tests` returns nothing); the
  byte-identity gates keep their whole-output assertions with a stated exception; the fake
  census's mechanical answer ("consolidate all 8") is refused with a reason.
- **The forward-only shape is applied consistently** across `vale_changed.py`,
  `check_encoding.py`, `comment_budget.py` and `test_hygiene.py`, which is what makes these
  gates adoptable on a 250k-line tree without a cleanup sprint.
- **The record is unusually honest about its own refuted premises**: three figures struck
  through rather than deleted, the first census's blindness kept visible, the "maximum
  sensitivity" clause kept beside its correction. That is the practice that made most of
  this review cheap, and it should not change.

---

## Open questions

- Whether `_score_assert`'s exclusion of private **method calls** is a hole worth closing.
  `assert obj._compute() == 3` passes the gate today, and the docstring calls it a
  different argument. I could not establish whether that is a laundering route in practice
  (writing a helper is not cheaper than writing the pragma), so it is not a finding.
- Whether the `\ No newline at end of file` marker produces an off-by-one in
  `added_lines_by_file`'s `elif not raw.startswith("-"): lineno += 1`. The marker begins
  with `\`, so it is counted as a context line. I did not construct a diff that reaches it
  with a following added line, so I cannot say whether any real citation shifts.
- Whether the `72 nonzero asyncio.sleep()` figure in AGENTS.md and my gate-derived
  `65 sleep findings across 28 files` are the same population measured two ways or a real
  disagreement. They use different instruments (the gate sees literals only), so I did not
  treat the gap as a finding.

---

## Verdict

**ACCEPT-WITH-FIXES.**

This is a single-model leg. The Codex leg was dispatched concurrently by the caller and is
not visible here; consolidation is the caller's job, and this verdict covers only what one
leg found.

Nothing here is a BLOCKER. Both closing gates are green, the central claim survives its own
correction, the three-commit shape is real work rather than ceremony, and six of seven
reproducible figures reproduce. The package makes the suite materially better: 122.43s to
0.01s on one test, 263.91s to 18.25s on the monitoring selection, 14,930 warnings to 242.

The shortest list that would make it ACCEPT, in the order I would do them:

1. **O3** - `port=0` at `tests/e2e/test_uoa_e2e.py:312,353,380,409` and read the bound port
   back, as `test_ws_auth_gate.py:41,46-47` already does. This is a regression the package
   introduced into the project's own verification gate, on a tree two sessions share.
2. **O2** - `check=True` in `_git` in all three gate scripts, with one arm passing a range
   git rejects.
3. **O1** - the `".." not in rev_range` guard in `comment_budget.py`, with an arm mirroring
   `d024eeda`.
4. **O4** - two sentences in `SKILL.md` and `CLAUDE.md` §12: narrow the change-detector
   evidence to an assert (or an arrange that reaches past the asserted seam), and require a
   prefactor to be shown behaviour-preserving before a forced test edit is read as evidence
   about the test.
5. **O6** - correct the record in `tasks/testing-doctrine-2026-09-02.md`: `1da83e46`
   carried a deliberate behaviour change pinned one commit later, and the name census is
   evidence about names.
6. **O5, O7, O8, O9, O10** - each is one line or one flag, and each is stated with its fix
   above.
