# DE-49 council, consolidated

Both legs of the DE-49 council on the testing-doctrine upgrade, adjudicated against my own
verification. The two leg reports stand unedited beside this one:

- `docs/testing-doctrine-council-codex.md`, `gpt-5.6-sol` at `xhigh`, `--sandbox read-only`.
  **REJECT**, 11 findings: 1 blocker, 6 major, 4 minor.
- `docs/testing-doctrine-council-opus.md`, `opus-reviewer` at max. **ACCEPT-WITH-FIXES**,
  19 raw candidates culled to 10 verified and 9 refuted, no blocker.

Both read the tree at `337e7ff1` and were given the same brief (`scratchpad/council_prompt.md`),
launched concurrently so neither could see the other. Scope for both: the 37 commits
`91b2d665`..`337e7ff1`.

## The verdicts disagree, and the disagreement is informative

One leg says REJECT and the other ACCEPT-WITH-FIXES **on findings that barely overlap**. That is not
two readings of one body of evidence; it is two different bodies of evidence. Of 21 findings across
both legs, **three converge** and **eighteen were seen by exactly one leg**. So the right reading is
not "one leg was harsher" but "each leg found roughly half of what is there", and the union is the
finding set.

The severity gap resolves the same way. Codex's blocker is a doctrine-propagation defect that opus
never looked for, because opus scoped itself to the repository and the blocker lives in two files
outside it. Opus's most urgent finding breaks a test run today and codex never ran the suite,
because its read-only sandbox had no writable temp directory. **Neither leg could have reached the
other's headline finding with the tools it had.** That is the case for two legs, made by accident.

## Convergence

| Subject | Codex | Opus | My verification |
|---|---|---|---|
| Both git-backed gates fail open | 3 MAJOR | O2 MAJOR | **CONFIRMED**, and one spelling more than either leg reported |
| The arrange-or-assert resilience criterion is internally inconsistent | 2 MAJOR | O4 MAJOR | **CONFIRMED**, independently derived by both legs from different examples |
| `tempfile.gettempdir()` in a test declared small | 8 MINOR | O10 MINOR | **CONFIRMED**; opus's reading is the sharper one, see below |

Three independent agreements out of 21. The two legs derived the arrange-or-assert contradiction
from **different worked examples** (codex from a constructor-injection refactor, opus from renaming
`TestEventTypeRouting`), which is stronger than one leg finding it twice.

## Adjudicated finding list

Severity is mine, not the leg's, and it is the severity **after** verification. `->` marks where I
moved a leg's own rating and why.

### Confirmed, and they change code

| ID | Leg | Sev | What | Evidence |
|---|---|---|---|---|
| C1 | codex 3 + opus O2 | MAJOR | `_git` discards git's return code in both gates, so a failed diff becomes an empty diff and an empty diff passes | `--range BOGUS..HEAD` exits **0** on both while `git diff` exits **128** |
| C2 | opus O1 | MAJOR | The F14 single-rev guard was applied to `test_hygiene.py` only; its twin never got it | `--range HEAD`: test_hygiene exit **2** with a message, comment_budget exit **0** |
| C3 | opus O2 | MAJOR | `--range ..HEAD` passes the `..` guard and still reports clean, on **both** gates | both exit **0** |
| C4 | codex 4 | MAJOR | The hygiene rules miss four ordinary spellings | probe below; three controls fire, so the CLEAN results are gaps and not a broken probe |
| C5 | opus O3 | MAJOR | Four socket tests carry hardcoded ports 18765-18768 in the **default** gate, on a tree two sessions share | opus reproduced `OSError: [Errno 10048]`, `1 failed, 11 passed`; the correct `port=0` pattern is already in the sibling `test_ws_auth_gate.py` |
| C6 | codex 5 | MAJOR | The size tests derive every expectation from `TIMEOUT_SECONDS` itself, so nothing pins 30/300/900 | `test_each_size_has_a_timeout` asserts key-set equality, `test_the_budgets_increase_with_the_size` asserts distinct-and-increasing, and both hook arms compare the marker to the table. 29/299/899 leaves every arm green |
| C7 | codex 9 | MINOR | The live UOA test is file-marked `medium` **and** `skipif(True)`, so it is in no runnable tier | `pytestmark = [pytest.mark.asyncio, pytest.mark.medium]`; `@pytest.mark.skipif(True, ...)`. `-m large` omits it and the default run permanently skips it |
| C8 | opus O10 + codex 8 | MINOR | Patching `_PGDATA_VOLUME_PATH` to the temp dir makes six modules' small tests call `shutil.disk_usage` on the real host | the hermetic technique is already in the tree at `tests/test_monitoring.py:1356` |
| C9 | codex 7 | MINOR -> was MAJOR | The shared session is an unconstrained `MagicMock` of `AsyncSession`, a type we do not own, and accepts arbitrary members | `double_spec_class=None`, `arbitrary_member_accepted=True` |
| C10 | opus O5 | MINOR | `pyproject.toml`'s definition of `small`, which is the only one a developer sees without opening a document, drops **no database** and **no wall clock** | those are the two dimensions behind the 122.43 s find |
| C11 | opus O7 + O8 | MINOR | `removeprefix("b/")` on a git-quoted path, and the header walk was extracted from two of three copies so one fix would miss the third | no non-ASCII test filename exists here today |

**C9 moved down from codex's MAJOR.** The charter at `tests/fakes/__init__.py` says the package
exists precisely *because* these are types we do not own, and the mitigation it names is a contract
test. Five of the six contract arms do compare against the real type; the monitoring arm is the one
that does not, and it compares against something better in a different way, by driving a real
`_collect_cycle`. So the gap is narrower than "an unconstrained mock of an unowned API": it is a
missing `spec=`. That is worth fixing and it is not major.

### Confirmed, and they change text rather than code

| ID | Leg | Sev | What |
|---|---|---|---|
| C12 | codex 1 | **BLOCKER** | The refuted "answers yes to every mutation, maximum sensitivity" clause still stands in the copies a future project loads |
| C13 | codex 2 + opus O4 | MAJOR | The resilience criterion "an edit to an arrange or an assert" contradicts "private state may ARRANGE", because an arrange is *designed* to break when internals move |
| C14 | opus O6 | MAJOR (process) | `1da83e46` calls itself behaviour-preserving and "no arrange and no assert moved" while its own final paragraph discloses a signature change to `FakeNatsClient.subscribe`. Both cannot be true |
| C15 | opus O9 | MINOR | The corrected private-assert figure does not reproduce: the gate's own count is 751 findings over 88 files, not 1,016 over 136 |
| C16 | codex 10 | MINOR | The recorded "four gauges" is twelve concrete gauge keys, because `_row_derived` covers three named plus nine hypertable gauges |
| C17 | codex 11 | MINOR | Two headline measurements cite untracked evidence (`bnxw2x103.output`, `scratchpad/profile_cycle.py`), so a cold reviewer cannot reproduce them from the package |

**C12 is the blocker and I am upgrading the reasoning behind it, because the grep that verified it
found something neither leg did.** Codex checked two files. Sweeping every markdown file under the
user root found the refuted clause has **already propagated to a second project**:

```
Projects\hedgemaster\AGENTS.md:201-202
Projects\hedgemaster\.claude\skills\pin-the-defect\SKILL.md:86-87
C:\Users\Tatenda Bwerinofa\.claude\CLAUDE.md:273
```

The global `pin-the-defect` skill **was** corrected (`SKILL.md:88` now reads "every mutation *of the
structure*"), and `AGENTS.md:65` carries the full retraction. So the correction was applied to two
of five live copies and missed three. The operator's request was explicitly "in this and future
projects"; the copies that reach a future project are exactly the three that are stale.

### Refuted or downgraded

| Leg finding | Status |
|---|---|
| codex 6, contract arms require `property` and require `subprotocol` absent | **PARTIALLY UPHELD.** The `remote_address` half is a real gap. The `property`/`subprotocol` half is a fair change-detector charge and needs its own read before acting |
| opus, 9 self-refuted candidates | Accepted as refuted; the leg culled them itself, which is what a cull is for |
| opus O6's "the prefactor was not behaviour-preserving" | **HALF REFUTED.** The change was deliberate and **disclosed in the commit message's own final paragraph**, and all 55 tests passed either side. What survives is C14, that the same message also claims the opposite |

## Fix order

Opus's instruction to fix C5 first is right and I am taking it: it is the only finding that breaks a
run today, and on a shared tree it breaks the other session's run too.

1. **C5**, the hardcoded ports, with C7 in the same file.
2. **C1, C2, C3**, the three gate false-cleans, one fix area.
3. **C4**, the four hygiene spellings.
4. **C6**, pin 30/300/900 literally.
5. **C10**, `pyproject.toml`'s `small` definition.
6. **C8**, the monitoring temp-dir dependency.
7. **C9**, `spec=` the session double.
8. **C11**, `core.quotePath=false`, in all three copies rather than the one where it was found.
9. **C12, C13**, the doctrine text, in every live copy including the second project.
10. **C14 to C17**, the record corrections.

Each code fix takes the doctrine's own shape: red committed alone, then green, then a mutation pass
at the seam. C6 and C12 are the two worth stating plainly, because they are this package failing its
own test: **the file that enforces the anti-change-detector rule contains a change detector, and the
doctrine that says to correct a refuted claim left the refuted claim standing in three places.**
