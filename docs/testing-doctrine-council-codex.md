# DE-49 council, codex leg

Model `gpt-5.6-sol`, reasoning effort `xhigh`, `--sandbox read-only`.
Read the tree at `337e7ff1`; scope is the 37 commits `91b2d665`..`337e7ff1`.
The brief both legs read is `scratchpad/council_prompt.md`.

Verbatim, cut from the run's stdout capture: the sandbox is read-only, so the
leg could not write this file itself.

---

# DE-49 final adversarial council report

## Review basis

I reviewed the 37 named commits individually with `git show <sha>`, anchored the final state at `337e7ff1`, and read both out-of-repository doctrine files directly. The relevant paths are unchanged between `337e7ff1` and the current working tree.

The full pytest gate could not be independently rerun because the read-only environment has no writable temporary directory. I did run the Ruff gate:

```text
python -m ruff check --no-cache src scripts tests
All checks passed!
```

## Findings

### 1. BLOCKER — The refuted “maximum sensitivity” doctrine still governs future projects

Citations:

- `UNVERSIONED:C:\Users\Tatenda Bwerinofa\.claude\CLAUDE.md:270`
- `337e7ff1:tasks/operator-rulings.md:3921`
- `337e7ff1:tasks/testing-doctrine-2026-09-02.md:370`
- Contradicting correction: `337e7ff1:AGENTS.md:65`

The global doctrine still says a change detector answers yes to every mutation and has maximum sensitivity. The operator ruling and task synthesis repeat that statement, even though `acef3298` records the measured counterexample in `AGENTS.md`.

Concrete failure: a future project loads the global file, aims mutations at mirrored implementation rather than observable behavior, and accepts a brittle test that survives the actual seam mutation. The global rule predicts the opposite outcome.

The original Google article says derivative tests are equally likely to accept correct and incorrect implementations; it does not support universal mutation sensitivity. [Google Testing Blog: Change-Detector Tests Considered Harmful](https://testing.googleblog.com/2015/01/testing-on-toilet-change-detector-tests.html)

Ran:

```text
Get-Content C:\Users\Tatenda Bwerinofa\.claude\CLAUDE.md [lines 270-276]
→ “answers yes to every mutation you can invent”
→ “Maximum sensitivity”

git show 337e7ff1:AGENTS.md [lines 65-70]
→ the private-state test “survives a mutant that inverts the filter”
```

### 2. MAJOR — A prefactor detects one specific coupling, not resilience in general

Citations:

- `337e7ff1:AGENTS.md:74`
- `UNVERSIONED:C:\Users\Tatenda Bwerinofa\.claude\skills\pin-the-defect\SKILL.md:109`
- `UNVERSIONED:C:\Users\Tatenda Bwerinofa\.claude\skills\pin-the-defect\SKILL.md:113`
- `UNVERSIONED:C:\Users\Tatenda Bwerinofa\.claude\skills\pin-the-defect\SKILL.md:124`

A prefactor is a useful probe, but passing one refactor demonstrates resilience only to that refactor. Conversely, a forced edit proves structural dependency, not automatically a negative-value change detector.

The “arrange or assert” classification is internally inconsistent. The same skill permits private-state arrangement because it should break when internals move. For example, replacing `subject._clock = fake` with constructor injection legitimately changes the arrange while the public assertion remains sound. That edit is simultaneously:

- Evidence of a change detector under line 116.
- Approved private arrangement under lines 124–128.
- A constructor-call update explicitly exempted at lines 113–116.

Concrete failure: reviewers can reject a useful public-seam test merely because its sanctioned private arrangement changed, or claim general resilience after testing only one structural move.

Establishment: reasoning-only, based on the directly conflicting normative clauses above. Google’s article supports testing behavior instead of transformed implementation structure; it does not establish the prefactor as a proof of general resilience.

### 3. MAJOR — Both Git-backed gates return clean on Git failure

Citations:

- `bdd25a66:scripts/test_hygiene.py:235`
- `bdd25a66:scripts/test_hygiene.py:279`
- `ecb2d563:scripts/comment_budget.py:212`
- `ecb2d563:scripts/comment_budget.py:232`

Both `_git()` implementations discard the subprocess return code and stderr. A failed `git diff` therefore becomes an empty diff, and an empty diff returns success. Failed blob reads are also silently skipped.

Concrete failure: an invalid revision, Git permission failure, corrupt index, or unavailable object causes the pre-commit gate to inspect nothing and exit 0.

Ran:

```text
python scripts/test_hygiene.py --range THIS_REF_DOES_NOT_EXIST..HEAD
test_hygiene_exit=0

python scripts/comment_budget.py --range THIS_REF_DOES_NOT_EXIST..HEAD
comment_budget_exit=0

git diff THIS_REF_DOES_NOT_EXIST..HEAD -- tests
fatal: bad revision 'THIS_REF_DOES_NOT_EXIST..HEAD'
git_diff_exit=128
```

### 4. MAJOR — The hygiene gate still has ordinary false-clean spellings

Citations:

- `bdd25a66:scripts/test_hygiene.py:89`
- `bdd25a66:scripts/test_hygiene.py:135`
- `bdd25a66:scripts/test_hygiene.py:150`
- `bdd25a66:scripts/test_hygiene.py:170`
- `d024eeda:tests/scripts/test_test_hygiene.py:160`

The sleep rule ignores a valid keyword call such as `asyncio.sleep(delay=1)`. The private-state rule handles plain `Assign` but not annotated assignment, `vars(obj)["_private"]`, or `obj.__dict__["_private"]`.

Concrete failure: newly added tests can contain a real one-second wait or assert another object’s private state while the gate reports clean.

Ran the gate core with every input line marked added:

```text
asyncio.sleep(1)                         → ['sleep']
asyncio.sleep(delay=1)                   → []
got: list = detector._candidates
assert got == []                         → []
assert vars(detector)["_candidates"]==[] → []
assert detector.__dict__["_candidates"]==[] → []
getattr(detector, "_candidates")         → ['private-assert']
```

### 5. MAJOR — The timeout tests mirror the implementation instead of pinning 30/300/900

Citations:

- `f8301df4:tests/conftest.py:15`
- `f8301df4:tests/test_suite_sizes.py:74`
- `f8301df4:tests/test_suite_sizes.py:77`
- `f8301df4:tests/test_suite_sizes.py:87`

The tests check that all sizes have distinct increasing values and derive hook expectations from `TIMEOUT_SECONDS` itself. Nothing asserts the doctrine’s exact 30/300/900 calibration.

Concrete failure: changing the budgets to 29/299/899 changes behavior but leaves all budget and hook assertions green.

Ran:

```text
TIMEOUT_SECONDS = {'small': 29, 'medium': 299, 'large': 899}
all_budget_and_hook_assertions=PASS
```

This is the package’s clearest self-example of a test that agrees with its implementation without protecting the requirement.

### 6. MAJOR — Several fake “contract” tests are brittle and blind at once

Citations:

- `266891c2:tests/fakes/test_contracts.py:132`
- `266891c2:tests/fakes/test_contracts.py:167`
- `266891c2:tests/fakes/test_contracts.py:184`

The tests require `is_connected` to be represented specifically as a `property` and require `subprotocol` to be absent specifically from the class. Neither representation is part of what production consumes. Meanwhile, the real `remote_address` arm checks only existence, not that the value production indexes is indexable.

Concrete failures:

- A non-property descriptor returning the same boolean breaks the contract while production remains correct.
- A harmless class default of `subprotocol = None` breaks the contract while production’s `getattr(..., None)` result is unchanged.
- A non-indexable real `remote_address` satisfies the contract although `server.py:1405` would fail.

Mutation probe output:

```text
descriptor_refactor=FALSE_POSITIVE; production_read=True
class_default_refactor=FALSE_POSITIVE; production_getattr=None
non_indexable_real_remote=FALSE_CLEAN
```

### 7. MAJOR — The monitoring session remains an unconstrained mock of an unowned API

Citations:

- `c01e4d47:tests/fakes/monitoring_db.py:32`
- `c01e4d47:tests/fakes/monitoring_db.py:42`
- `cf642c08:tests/fakes/__init__.py:1`
- `266891c2:tests/fakes/test_contracts.py:212`

The shared session is a bare `MagicMock`, with an `AsyncMock` assigned to `execute`. The monitoring contract drives only that double; it does not compare its API with `AsyncSession` or an owned adapter.

Concrete failure: if SQLAlchemy removes a member or tightens `execute` arguments, production can fail while the fake accepts the call. It also accepts arbitrary nonexistent members.

Ran:

```text
real_execute=(self, statement, params=None, *, execution_options=..., bind_arguments=None, **kw)
double_execute=(*args, **kwargs)
double_spec_class=None
arbitrary_member_accepted=True
```

This conflicts directly with the supplied council standard: do not mock a type the project does not own.

### 8. MINOR — A small monitoring test now requires the host temporary directory

Citations:

- `c01e4d47:tests/fakes/monitoring_db.py:61`
- `f8301df4:tests/conftest.py:35`
- `acef3298:pyproject.toml:80`

`tests/fakes/test_contracts.py` defaults to small, but `monitoring_db()` calls `tempfile.gettempdir()`. That probes writable locations outside the source tree. The isolation intent is correct—the unit test should not depend on `/app/data`—but a stable existing source-tree path would satisfy the declared size.

Concrete failure: entering the shared arrangement in a read-only environment fails before the monitoring service executes.

Ran:

```text
with monitoring_db():
    pass

FileNotFoundError: No usable temporary directory found
```

Google’s size taxonomy likewise assigns filesystem access to medium rather than small tests. [Google Testing Blog: Test Sizes](https://testing.googleblog.com/2010/12/test-sizes.html)

### 9. MINOR — The live UOA test is classified medium and cannot be run as documented

Citations:

- `f8301df4:tests/e2e/test_uoa_e2e.py:32`
- `f8301df4:tests/e2e/test_uoa_e2e.py:35`
- `f8301df4:tests/e2e/test_uoa_e2e.py:538`
- `f8301df4:tests/e2e/test_uoa_e2e.py:545`

The file-level medium marker includes the test that explicitly requires a running server. It is therefore absent from `-m large`, and its unconditional `skipif(True)` means the documented `--run-live` command can never run it.

Concrete failure: the large suite omits a genuine system test, while the default medium suite permanently skips it.

Ran:

```text
size_of(('e2e', 'test_uoa_e2e.py'), {'asyncio', 'medium'})
resolved_size=medium
selected_by_m_large=False
```

### 10. MINOR — The claimed “four gauges” are twelve concrete gauge keys

Citations:

- `337e7ff1:tasks/testing-doctrine-2026-09-02.md:116`
- `266891c2:tests/fakes/test_contracts.py:203`

The registry assertion covers three named gauges plus every hypertable-size gauge. There are currently nine hypertables, for twelve keys total. If “four” meant four categories, the task must say categories rather than gauges.

Ran:

```text
hypertable_gauges=9
row_derived_total=12
```

This does not invalidate the assertion itself; it invalidates the recorded measurement.

### 11. MINOR — Key monitoring measurements reference evidence absent from the package

Citations:

- `337e7ff1:tasks/testing-doctrine-2026-09-02.md:154`
- `337e7ff1:tasks/testing-doctrine-2026-09-02.md:158`

The 230-test timing references `bnxw2x103.output`, and the 3.217-second profile references `scratchpad/profile_cycle.py`. Neither is tracked, and the task does not identify the exact 230-test selection or provide the profiling command.

Concrete failure: a cold reviewer cannot reproduce the 15.5× comparison, the 72-exception count, or the exact profile from the committed package. I am not claiming the figures are false; they are unconfirmable from the supplied evidence.

Ran:

```text
git ls-tree -r --name-only 337e7ff1 |
  Select-String 'bnxw2x103.output|scratchpad/profile_cycle.py'

tracked_evidence_paths=0
```

## Confirmed sound

- The corrected core observation is sound: mutation at the observable seam measures behavioral sensitivity, while structural brittleness is a separate concern.
- The size hook declares exactly one size, applies timeouts, rejects multiple sizes, uses strict markers, and excludes large tests by default. I found no empty-collection false-clean in the hook itself.
- The golden-hash fixes provide subject, expected, actual, size delta, and re-pin provenance without duplicating the golden text.
- `806ac040` did not weaken any existing monitoring assertion:

```text
changed_assert_lines=0
```

- The `26275613` red and `c01e4d47` green sequence correctly exposed and fixed the swallowed database reads.
- The final monitoring registry assertion is a legitimate observable-seam assertion. `db.healthy` is a valid positive control against an empty registry, and the no-row contract correctly requires row-derived gauges to remain absent.
- Patching `_PGDATA_VOLUME_PATH` for unit isolation is sound in principle; the problem is specifically the chosen temporary-directory dependency.

## Verdict: REJECT

The shortest acceptable fix set is:

1. Correct every live doctrine copy, especially global `CLAUDE.md`, and describe a prefactor as a refactor-specific resilience probe—not proof. Remove “arrange edit means change detector.”
2. Make both Git gates fail closed on any nonzero Git/blob operation, and add hygiene arms for keyword sleeps, annotated aliases, and reflective private reads.
3. Pin the exact 30/300/900 budgets independently and classify the live UOA test as runnable large work.
4. Replace the unconstrained `AsyncSession` mock with an owned, constrained interface/fake; rewrite the structural contract arms around consumed behavior and use a source-tree path for the small monitoring test.
5. Correct the gauge count and preserve exact commands or tracked artifacts for the monitoring measurements.
