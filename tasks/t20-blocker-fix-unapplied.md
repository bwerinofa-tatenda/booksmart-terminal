# T20 blocker: the fix, finished and NOT applied

⛔ **APPLIED AND DEPLOYED. This file is closed, corrected 2026-08-15.** The fix landed at `b05eafc`
on 2026-08-14 10:17:52, with `63370a2` alongside it, and the image was built at 22:21:35Z the same
day, so it went out twelve hours later on the very deploy it was blocking. D224 is discharged; see
the ✅ CLEARED block at `docs/work-inventory.md:490`.

~~Opened 2026-08-13. This exists so the operator's decision on the blocked D224 deploy is one word
rather than a new sprint. **Nothing here has been applied.** The no-autonomous-fix rule binds, and
T20 is the live AI emission path for all three products.~~ Kept as the record of the finished-but-
unapplied handoff, which is the shape the rule asks for and worth reading as an example of it.

Context: the council review returned FIX FIRST on `714a92b` (`hydrate_latest`), which blocks the
deploy (D226). `714a92b` is on `main` with descendants, so the deploy cannot be scoped around it.

---

## 1. The defect, confirmed by reading three files rather than relayed

**`meta["options"]` is never set after a hydrate, and the restored age reaches only
`meta["hedging_pressure"]`.**

- `src/booksmart/ai/context_engine.py:714-718` builds `meta["options"]` **inside the snapshot
  branch**. A hydrate restores the hedging payload only and leaves `_latest_snapshot` cold on
  purpose, so this branch does not run and the key is absent.
- `src/booksmart/ai/context_engine.py:735-741` computes `own_age_s` from the restored payload's own
  `timestamp` and writes the grade to `meta["hedging_pressure"]` only.
- `src/booksmart/ai/specialists/runtime.py:720-734` (`_freshness_stamp`) returns `""` when the key
  has no freshness meta. Its own docstring says so: *"An empty string when the key has no freshness
  meta ... the prompt then degrades on own-fields alone."*

So the options element renders with **no `freshness` attribute at all**.

**Why that is the worst of the three outcomes rather than a missing nicety.**
`skills/specialists/options.md:88-97` instructs the specialist, in capitals, to apply an
up-to-30-minutes-stale caveat on **every** read regardless of the label, and adds *"never infer
freshness from the absence of a shift warning"*. With no attribute the specialist has nothing to
grade on and falls back to that standing instruction. **A 22 hour restored value is therefore
treated as at most 30 minutes old, which is fresher than a live read that merely aged past its
threshold.**

Label thresholds, for the test values below, from `context_engine.py:544-555`: `<= interval` is
`live`, `<= 2 * interval` is `{N}m`, beyond is `stale`. `interval` is
`OptionsEngine.PIPELINE_INTERVAL_SEC` (1800 s).

---

## 2. The change

In `src/booksmart/ai/context_engine.py`, inside the `if hp:` block, after `own_age_s` is computed
and the `hp_meta` fields are set (that is, after the existing line 740), before
`meta["hedging_pressure"] = hp_meta`:

```python
            # The restored payload is the only options-derived read there is, so
            # grade the options block with it too. Without this the key is absent,
            # `_freshness_stamp` returns "" and the specialist falls back to its
            # standing "at most 30 minutes" caveat on a value that can be a day old.
            if own_age_s is not None and "options" not in meta:
                meta["options"] = {
                    "freshness": hp_meta["freshness"],
                    "data_age_seconds": hp_meta["data_age_seconds"],
                    "coverage_complete": hp_meta["coverage_complete"],
                }
```

Guarded on `"options" not in meta` so it cannot overwrite a real snapshot grade, and on
`own_age_s is not None` so a payload with no timestamp is left ungraded rather than labelled from
a default.

**This is deliberately the smaller of the two shapes.** The alternative, teaching
`_freshness_stamp` to fall back to `hedging_pressure` when `options` is missing, spreads the
provenance rule into the consumer and would have to be repeated at `prompt_builder.py:2251`. Keep
the rule at the single place that knows the payload was restored.

---

## 3. The test, and the part that will surprise whoever applies this

⚠️ **An existing, green, council-reviewed test asserts the defect as its premise and WILL FAIL.**

`tests/ai/test_context_engine_freshness.py:109`, inside
`test_restored_hedging_is_graded_from_its_own_timestamp`:

```python
    assert "options" not in meta  # the premise: nothing to inherit from
```

That line pins the absence the fix removes. It must become an assertion about the restored grade:

```python
    assert meta["options"]["freshness"] == "stale"
    assert meta["options"]["coverage_complete"] is False
    assert meta["options"]["data_age_seconds"] >= 16 * 3600
```

The 16 hour age in that test is already past `2 * interval`, so `stale` is the correct expectation.

**This is the third recorded instance in this repo of a green test encoding the bug it guards**, and
it is exactly why `AGENTS.md` makes red-before-green binding. Nobody has to be at fault for it: the
test was written from the implementation, and the implementation was wrong in a way the test then
froze.

New test to add beside it, which is the one that goes red on today's code:

```python
@pytest.mark.asyncio
async def test_restored_read_grades_the_options_block_too():
    """A hydrated payload must not leave the options block ungraded.

    With no ``meta["options"]`` the specialist runtime emits no freshness
    attribute, and skills/specialists/options.md tells the model to assume at
    most 30 minutes staleness when it sees none. A day-old restored read would
    then be treated as fresher than a live read that aged out.
    """
    ts = datetime.now(timezone.utc) - timedelta(hours=22)
    engine = _engine_with_hedging_only(timestamp=ts.isoformat(), source="persistence")

    ctx = await engine.build_context("GCM6")
    meta = ctx["_freshness_meta"]

    assert meta["options"]["freshness"] == "stale"
    assert meta["options"]["coverage_complete"] is False
    assert meta["options"]["data_age_seconds"] >= 22 * 3600
```

Both helpers it uses (`_engine_with_hedging_only`, the imports) already exist in that file.

**Run it red first**, before applying section 2, and confirm it fails on `KeyError: 'options'`
rather than on an assertion, since that is the actual defect. Then apply and confirm green.

---

## 4. Verification

```
PYTHONPATH=src python -m pytest tests/ai/test_context_engine_freshness.py -q
PYTHONPATH=src python -m pytest tests -q
python -m ruff check src scripts tests
```

Baseline to match: **5588 passed, 27 skipped** (the council ran it twice at that figure, and ruff
clean). Codex's reported "30 failed" in that review was chased down and refuted as a sandbox
artifact, so do not treat it as a regression to hunt.

**Mutation, per `pin-the-defect`:** delete the `if own_age_s is not None and "options" not in meta:`
guard body and confirm the new test is what fails; then restore. Also flip the guard to
`if own_age_s is not None:` (dropping the `not in meta` half) and confirm a snapshot-present test
fails, which is what proves the guard is load-bearing rather than decorative.

---

## 5. What is NOT covered here

- **The MAJOR finding is separate and is NOT fixed by this.** `ai/mech_dimensions.py:860-874` turns
  a 22 hour restored row into `state=CONTINUATION bias=LONG degraded=False` and a weight-1.0
  `DimVote`, so the stale value carries full authority in fusion. That is a second decision, it has
  its own blast radius, and it is not a prerequisite for unblocking the deploy. **I did not design
  a fix for it.**
- **I did not measure how often a hydrate actually occurs in production.** The wedge rate is about
  4 per day (T21, D219), and each recovery is a restart, so the path is exercised, but the count of
  hydrates that carried a genuinely old payload is unmeasured.
- The three options in D226 remain open: apply this, revert `714a92b`, or ship the label. This
  document only makes the first one cheap.
