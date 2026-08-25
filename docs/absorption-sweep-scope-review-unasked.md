# Absorption / sweep sprint - SCOPE review, `Unasked` axis + three axes on the late commits

```
STATUS: complete
LAST UPDATED: all three lists written, counts and verdict recorded; scoped suite run
  (135 passed) and the M3 tick-size probe run, both outputs pasted below
CHECKED: docs/absorption-sweep-scope-review.md (earlier truncated run) whole;
  tasks/absorption-sweep-fix-plan.md whole; docs/absorption-sweep-audit-2026-08-25.md
  whole; both council reports (opus O1/O2/O5/O6/O7/O8 and O9-O16 bodies, codex leg
  whole); work-inventory rows D391-D399 whole; the WP0 snapshot docstring's authorized
  moves 1-4 and 7; EVERY hunk of all nine commits traced - source, test, config and
  fixture; the twelve touched paths enumerated and each attributed; O9/O11/O12
  re-verified live at HEAD; load_absorption_config's signature and every call site;
  the on_trade RATIO cooling guard at HEAD; red-first ordering of both late pairs
CONFIRMED: M2 (O9-O16 dispositioned nowhere), M3 (Codex MINOR 1 half-shipped, probe
  pasted), M4 (O1's "state which, deliberately" never stated), M5 (D398 reverses plan
  2d while D395 and the plan's DECIDED bullet still assert the opposite).
  Unasked: ZERO, with all twelve paths traced and four candidates refuted.
  Misread: ZERO on the late commits, five candidates refuted.
OUTSTANDING: nothing.
```

Axis: **scope only**. Not a defect review. One incidental defect is noted, unranked, at
the very end under its own heading.

Continuation of `docs/absorption-sweep-scope-review.md`, which covers `Missing` and
`Misread` for the sprint up to `9d3315c4` (it ran at HEAD `eff073bb`) and died mid-write
before its `Unasked` sweep, its counts and its verdict. Its findings **M1** (the Phase 1
pre-step's producer-to-evaluator test was never written) and **X1** (Phase 3's
deploy-ordering constraint read as "commit now, deploy later") stand and are not repeated
here; its five refuted candidates R1-R5 were re-read and are not re-investigated.

Scope note: the dispatch put the divider after `d549e780` but called the post-report set
"four commits". The earlier report ran at `eff073bb` (2026-08-25T09:41), so `84b9b315`,
`d549e780`, `cc107cc0`, `d77b2849` and `3cb718ef` are all after it. I gave all **five**
the full three axes, which is a superset of either reading.

---

## Missing

Four. Scoped to the post-report commits; for the earlier commits see M1 in the previous
report.

### M2 The council's findings O9 to O16 are dispositioned nowhere

**Request line (tier 4, plus the operator's ratification of the split):** the dispatch
states that the two council reports "define findings O1-O16 and the Codex MAJOR plus four
MINORs", and that the operator ratified "a recommendation to run the cheap test-hardening
tranche now and hold the measurement tranche for the soak" with **"continue, lets finish
off"**. A two-tranche split is a claim that every finding lands in one tranche or the
other.

**What shipped.** `tasks/absorption-sweep-fix-plan.md:204-218` accounts for exactly eight:

> "One council tranche remains. The cheap half (O5, O7, all four Codex MINORs) is CLOSED
> — see DONE.
>       NEEDS TAPE MEASUREMENT, same class as D392, do not guess a number —
>       O3 (...), O4 and Codex's MAJOR (...), O6 (...), O8 (...)."

plus O1 and O2 closed as blockers. **O9, O10, O11, O12, O13, O14, O15, and O16 appear in
neither list.** Measured, not read:

```
$ grep -rn -oE "\bO(9|1[0-6])\b" docs/work-inventory.md tasks/absorption-sweep-fix-plan.md \
      docs/market-dynamics-ledger.md tasks/lessons.md
(no output)

$ grep -o -E "\bO1[0-6]\b|\bO[1-9]\b" tasks/absorption-sweep-fix-plan.md | sort -u
O3 O4 O5 O6 O7 O8
$ sed -n '424,432p' docs/work-inventory.md | grep -o -E "\bO1[0-6]\b|\bO[1-9]\b" | sort -u
O1 O2 O7
```

They are not refuted either: the council's own STATUS block reads "CONFIRMED: O1..O16
(opus leg), each with the probe or mutant that settles it"
(`docs/absorption-sweep-council-2026-08-25.md:10`), and all eight sit under `## Minor`,
not under `## Refuted`.

**Three of the eight are still live at HEAD and are cheap.** Verified rather than assumed:

```
$ grep -n "one_sided=" src/booksmart/indicators/absorption/detector.py
335, 392, 451, 500, 626:  one_sided=True    <- O11: every _emit_sweep call site passes
570:                      one_sided=one_sided     True, so the parameter is dead. An
                                                  orphan this sprint's own change created.
$ grep -n "int(self.config.hold_band_ticks)" src/booksmart/indicators/absorption/detector.py
670:        band = int(self.config.hold_band_ticks)          <- O12 unchanged
$ grep -n "_volume_history.append" src/booksmart/indicators/absorption/detector.py
424, 574, 634, 688                                          <- O9's double append stands
```

O13 is `### O13 [MINOR] test_absorption_detector.py:922, :1240 - two documented behaviours
have no test`. That is cheap test hardening, the same class as O5, and the four Codex
MINORs that *were* taken, and it was left out with no line saying so. O11 is an orphan the
sprint itself created, which by the dispatch's own carve-out is asked-for work rather than
creep.

**Why this is a scope miss rather than a judgement call.** The failure is uniform silence,
not a wrong call on any one item. A reader of the plan cannot tell whether the eight were
judged and refused, or never read. Every other disposition in this sprint was written down
in place, which is what makes the gap legible as an omission rather than as a choice.

Partial credit where it is due: O16's specific complaint (the STATUS/NEXT contradiction at
`plan:4-25`) has been overtaken by later rewrites of the plan's own STATUS block, so it is
closed in fact if not in record. The other seven are untouched.

**Suggested close:** one line per finding in the plan's `OPEN` block assigning each of the
eight to a tranche or recording its refusal, and closing the ones that cost a test edit.

### M3 Codex MINOR 1 shipped half its fix: the per-product band test never touches tick size and does not resolve through the profile

**Request line (tier 4, `docs/absorption-sweep-council-codex-2026-08-25.md:37`):**

> "Specific fix: add a parameterized test that **resolves each product's real profile and
> template** through `load_absorption_config(..., tick_size=product_spec.tick_size)` and
> asserts `(break_band_ticks, hold_band_ticks)` is GC `(40, 6)`, ES `(13, 2)`, and NQ
> `(95, 13)`. **Assert the resulting price widths too, which pins the ProductSpec tick
> injection at the same seam.**"

**What shipped** (`3cb718ef`, helper introduced at `cc107cc0`):

```python
def _resolved_bands(monkeypatch, tmp_path) -> dict:
    from booksmart.config import load_absorption_config
    from booksmart.products.templates import TEMPLATES_DIR, load_template
    ...
    return {
        name: load_absorption_config(load_template(TEMPLATES_DIR / f"{name}.yaml"))
        for name in ("es-draft", "gc-default", "nq-draft")
    }
```

with the assertion being the tick pairs alone:

```python
    assert {
        n: (c.break_band_ticks, c.hold_band_ticks) for n, c in resolved.items()
    } == {"es-draft": (13, 2), "gc-default": (40, 6), "nq-draft": (95, 13)}
```

**Half 1, not shipped: `tick_size`.** `src/booksmart/config.py:763-779` is
`def load_absorption_config(template=None, *, tick_size: float | None = None)` and its own
docstring reads: "``tick_size`` (an instrument fact, never template-fed) is injected from
the active ProductSpec and OVERWRITES the 0.10 dataclass default so ES/NQ (0.25) size
displacement bands correctly. **Omitted (tests/tooling) keeps the GC default**". The test
omits it. Measured through the test's exact resolution path:

```
$ PYTHONPATH=src python -c "...load_absorption_config(load_template(TEMPLATES_DIR/f'{name}.yaml'))..."
es-draft   break 13  hold 2   tick_size 0.1  break_width 1.3
gc-default break 40  hold 6   tick_size 0.1  break_width 4.0
nq-draft   break 95  hold 13  tick_size 0.1  break_width 9.5
```

All three carry GC's 0.10. The price widths Codex named - GC 4.00, **ES 3.25, NQ 23.75** -
are not what this path produces and are asserted nowhere. The seam Codex wanted pinned,
`main.py:2540`'s `tick_size=product_spec.tick_size`, is exactly as unpinned after the fix
as before it.

**Half 2, not shipped: the real profile.** The helper resolves by hardcoded filename. Its
own docstring claims it "Guards the inert-edit trap: ES and NQ resolve ``-draft.yaml``
while ``gc-draft.yaml`` does not exist, so GC's values have to live in
``gc-default.yaml``. A band put in the wrong file fails here instead of shipping inert."
That claim does not hold: the test asserts which file *it* opened, not which file the
product resolves. Repointing a profile at another template leaves it green.

The plan's close is accurate about what it did - "MINOR 1 pins ES 13/2, GC 40/6, NQ 95/13"
(`plan:59`) - and silent about the rest, so the gap is not disclosed either.

**Suggested close:** pass each `ProductSpec`'s `tick_size` and add the three price-width
assertions; resolve through the `SessionProfile` rather than a filename literal, which is
also what makes the docstring's inert-edit claim true.

### M4 O1 asked for one call to be stated deliberately, and it is stated nowhere

**Request line (tier 4, `docs/absorption-sweep-council-2026-08-25.md:96-98`):**

> "(and **keep the existing `not cooling` guard on the RATIO call at `:190` or move it
> with the same reasoning - state which, deliberately**). Add a red test: two adjacent
> candidates, one emits, the other must still accumulate."

`d549e780` shipped the first half of O1's fix verbatim and left the RATIO guard untouched.
At HEAD:

```python
190:        if price in self._candidates:
191:            self._accumulate_candidate(self._candidates[price], trade, current_mid)
192:        elif not cooling:
193:            self._promote_if_triggered(trade, price, ts, current_mid)
...
197:        if event is None and not cooling and price in self._candidates:
198:            event = await self._check_ratio_exit(...)
```

So a cooled candidate now accumulates and can resolve through `_scan_impact`
(`test_cooled_candidate_that_turns_one_sided_still_resolves`) while its RATIO exit stays
gagged - the asymmetry O1 asked to have adjudicated. Nothing states it: not `D397`, whose
🔧 column describes only the accumulate/promote restructure; not the commit message; not
the new comment at `:176-185`; not the plan.

**Judgement call on weight, not on fact:** `D398` makes RATIO unreachable through
`on_trade` anyway, so the guard is inert today. That *is* the deliberate answer, and it
costs one sentence to write.

**Suggested close:** one clause in `D397`, or beside `:197`, saying the guard is kept and
that D398 makes it moot.

### M5 D398 reverses plan step 2d, and the two records that carried 2d's rationale are left standing and unmarked

**Request line (tier 4, `council:141-142`, closing O2):**

> "Either way it needs a decision row, because 2d's 'keep, unchanged' is now the wrong
> call for a reason that did not exist when it was taken."

**D398 itself is adequate**, checked against that sentence item by item: it names the
reversal ("This reverses plan step 2d's 'keep RATIO, unchanged'"), gives the mechanism
(hold band against break band), the measurement (GC emitting at 7 ticks while IMPACT
needed 41), the consequence stated plainly (RATIO unreachable through `on_trade`), the
rejected alternative and why (deleting the path is a STOP condition), the reversibility,
and the gate that settles it (DE-29). As a record of the *new* call it is complete.

**What is missing is the other side of a reversal: the superseded records.** Both still
assert the rationale D398 destroyed, and neither points at it.

`tasks/absorption-sweep-fix-plan.md:236-238`, the `DECIDED` block, which §11 defines as
the field that exists so "a resume does not re-litigate them":

> "Keep the RATIO path; do NOT reorder it ahead of IMPACT. **STRENGTHENED by P0.2: the
> recalibrated hold-to-break gap is 2->13 / 6->40 / 13->95 ticks, so RATIO gets a real
> operating window for the first time.**"

`docs/work-inventory.md:431`, **D395**, which is the decision row for step 2d:

> "**D392 widens that gap on every product**, GC to 34 ticks from 2, NQ to 82 from 4, ES
> to 11 from 1, which is **the first time the designed 'one-sided flow overwhelmed the
> level' detector has had room between the two bands to speak in**."

Both sentences are now false: the window is not wide, it is empty. Measured:

```
$ sed -n '431p' docs/work-inventory.md | grep -oE "D39[0-9]|superseded|~~"
D392  D392  D395              <- D395 does not mention D398
$ sed -n '426p' docs/work-inventory.md | grep -oE "D39[0-9]|DE-[0-9]+"
D392  D398  DE-29             <- D398 does not mention D395
```

So the decision log carries two live rows with opposite readings of the same mechanism,
five rows apart, with no link in either direction, and anyone grepping `RATIO` reaches
D395 first - it is the row whose subject *is* the RATIO disposition.

This is distinct from council finding O16, which is about the STATUS/NEXT contradiction at
`plan:4-25`; the contradiction here was created afterwards, by `d549e780`.

**Suggested close:** strike or annotate D395 in place pointing at D398 - the file already
uses `~~strikethrough~~` for a superseded row, see DE-20 at `:593` - and rewrite the
`DECIDED` bullet to the call that now holds.

---

## Unasked

**Zero.** This is a result rather than an absence of looking, so the evidence is below.

**Every path the nine commits touch, and what each traces to.** Twelve paths, enumerated
mechanically (`git show --stat` across all nine, deduplicated):

| path | commits | traces to |
|---|---|---|
| `src/booksmart/signals/bias_tracker.py` | 63fc017c | plan Phase 1; audit rec 5 |
| `src/booksmart/indicators/absorption/detector.py` | e805452c, d549e780 | plan 2a/2b/2c/2e; council O1, O2 |
| `src/booksmart/indicators/absorption/config.py` | d77b2849 | council O7, option (a) verbatim |
| `config/templates/es-draft.yaml` | 9d3315c4 | plan Phase 3 |
| `config/templates/nq-draft.yaml` | 9d3315c4 | plan Phase 3 |
| `config/templates/gc-default.yaml` | 9d3315c4, d77b2849 | plan Phase 3; then O7 (comment-only) |
| `tests/conftest.py` | 9d3315c4, d77b2849 | D396's shared helper, then O7 deleting it |
| `tests/test_analysis_template.py` | 9d3315c4, d77b2849 | the same gate, wired then unwired |
| `tests/test_session_profile.py` | 9d3315c4, d77b2849 | the same gate, wired then unwired |
| `tests/test_config_golden_snapshot.py` | d77b2849 | O7's "append authorized move" |
| `tests/fixtures/golden_config_gc.json` | d77b2849 | O7's "update the fixture" |
| `tests/test_absorption_detector.py` | six commits | red-first pairs, orphans, O5, Codex MINORs 1/2/3 |

**Every hunk, traced.** `e805452c`'s eleven detector hunks map one-to-one onto plan **2a**
(the `_is_one_sided` extraction, the `_scan_impact` gate, the legacy adverse-mixed branch
deleted, the `_finalize` safety-net restructure, the `mixed-break` fizzle reason), **2b**
(three `_apply_cooldown` call sites plus the helper), **2c** (the module constant, both
append sites, `_record_accumulator_volume`) and **2e** (`_retry_anchor`'s falsy checks).
`d549e780`'s two hunks are O1's fix verbatim and O2's "minimum honest change" verbatim.
`d77b2849`'s seven hunks are O7 option (a) item by item. `3cb718ef`'s five test changes are
O5's M4 boundary, O5's M5 / Codex MINOR 3 first half, Codex MINOR 3 second half
(IMPACT / REJECTED / HELD parameterization), Codex MINOR 2 (both arms of the accumulator
gate) and Codex MINOR 1. `84b9b315`'s four tests are two for O1, two for O2. `d17d7918`'s
seven tests are the red half of 2a / 2b / 2c / 2e. `63fc017c`'s single hunk is Phase 1.

**Four candidates examined and refused**, three of them named by the dispatch as the likely
places this widened:

| # | Candidate | Why it is not creep |
|---|---|---|
| U1 | `9d3315c4` moved ES and NQ bands, and only GC's were "the measured subject" | Refuted on the plan's own text. Phase 3 reads "Apply P0.2-derived `break_band_ticks` / `hold_band_ticks` to `es-draft.yaml` and `nq-draft.yaml` (keys exist); ADD both keys to `gc-default.yaml`". P0.2's SQL groups by product and its results table gives each product its own row. The operator's tier-1 words are "especially on es and nq" and "for all products". ES and NQ are the *most* asked-for part of Phase 3. |
| U2 | `d549e780` reversed plan step 2d | Traced, not silent. See M5, which is about the superseded records rather than the reversal itself. D398 exists, names the reversal in its first sentence, and is the fix a numbered blocker (O2) demanded in writing. |
| U3 | `d77b2849` deleted `_GC_RETUNED_BANDS` and `assert_absorption_matches_wp0`, D396's own mechanism, eight commits after they landed | Council O7 asked for exactly this: option (a) is "move the dataclass defaults to 40/6, update the fixture, and append authorized move 4 to the snapshot docstring - restoring 'all three move together'". Deleting another decision's mechanism is traced because the council numbered the request, and D399 records the choice between (a) and (b) with the rejected option and its reason. |
| U4 | `d77b2849` edited `config/templates/gc-default.yaml`, on the live production bind mount | Comment-only, and both comments were made false by the same commit (`"(was the 5.0 dataclass default)"` while the dataclass default is now 40.0), so it is orphan cleanup the change itself created. D399's reversibility column flags the mount and records the syntax check. No parsed value moves. |

Nothing in the diff is a refactor of adjacent code, a rename, extra configurability,
defensive handling for an impossible case, or an abstraction with one caller. The new
helpers all have two or three call sites (`_is_one_sided` 2, `_apply_cooldown` 3,
`_record_accumulator_volume` 2, `_resolved_bands` 2). The one abstraction with a
single-purpose smell, `assert_absorption_matches_wp0`, was deleted by this same sprint.

---

## Misread

**Zero on the late commits.** For the earlier commits see X1 in the previous report, which
still stands and is still the sprint's largest scope finding. Five candidates examined:

| # | Candidate, and the two honest readings | Verdict |
|---|---|---|
| X-a | O2's fix offered (a) "the minimum honest change is `directional > break_band_ticks`" and (b) "if a genuine mid-window is wanted, add `ratio_min_displacement_ticks` derived from tape". (a) shipped, which makes RATIO unreachable. | **Refuted.** (a) is the council's own named minimum, and D398 records the consequence in its own words, keeps (b) available ("it needs its OWN band measured from tape rather than either existing one") and gates the disposition on DE-29. Both readings are disclosed; the one taken is the one the council put first. |
| X-b | O7 named two sentences in the tree as false (`gc-default.yaml:3-4`, `config.py:29`) and `d77b2849` edited neither. | **Refuted.** Those sentences were false only under option (b). Under (a) the dataclass and the template agree again, so both become true without an edit. The commit message says exactly this and is correct. |
| X-c | Codex MINOR 4's specific fix was "additionally assert the WP0 input contains exactly `{"break_band_ticks": 5.0, "hold_band_ticks": 3.0}`"; what shipped deletes the helper instead and loses those historical values from the fixture. | **Refuted as a misread, and it is a traced deviation.** MINOR 4's *finding* was that the two keys could be removed from or altered inside the fixture with both gates still green; exact dictionary equality closes that completely. D399 discloses the cost in its own ⚠️ ("the pre-move WP0 values ... are now recorded ONLY in authorized move 7 ... That is the cost of (a) and it is deliberate"). |
| X-d | `d77b2849` moved a fixture that the tree calls "WRITE-ONCE" and "MUST NEVER CHANGE", which is the re-baseline D396 explicitly refused. | **Refuted against the docstring itself.** Authorized move 1 reads "The dataclass default and ``gc-default.yaml`` moved with it—this fixture pins all three equal, so they can only move together", and move 3 reads "one fixture key cannot hold two answers ... which is why the dataclass default moved instead". D399's distinction (source of truth first, fixture follows) is the documented rule, not a new one. I also confirmed the alternative is unavailable: `test_golden_config_snapshot_clean_defaults` renders off the bare dataclass, so a fixture-only move would go red. |
| X-e | O5's M5 justified the never-shorten guard by the `_emit_sweep` (`exchange_ts`) against `_emit_absorption` (`event.timestamp`) asymmetry; the shipped test drives two `_emit_sweep` calls with out-of-order timestamps instead. | **Refuted.** Same guard, same reachable trigger (out-of-order exchange timestamps), and the test's docstring states why ordered timestamps cannot reach it. The asymmetry O5 cited is one route to the trigger, not the requirement. |

**Red-before-green ordering, checked mechanically for both late behaviour pairs**, since
that is a plan constraint and a project rule rather than a preference:
`84b9b315` (tests only, `--stat` shows one file) then `d549e780`; `cc107cc0` (tests only)
then `d77b2849`. Both red commits are alone in history. `3cb718ef` changes no behaviour, so
the rule does not apply to it.

---

## Counts and verdict

**Cull: 15 raw candidates → 4 verified, 11 refuted.** Missing **4** (M2, M3, M4, M5),
Unasked **0** (4 candidates refuted), Misread **0** on the late commits (5 refuted; 2
further refutations are the red-first ordering checks). Carried unchanged from the earlier
report and not re-counted here: Missing M1, Misread X1.

**Verdict: the diff as it stands delivers the CODE that was asked for, and does not
deliver the DISPOSITION RECORD that the tranche split implies.**

The code half is clean on this axis, and unusually so. Every one of the twelve touched
paths and every hunk inside them traces to a quoted plan step, an audit recommendation or
a numbered council finding; nothing was refactored on the way past; the one reversal of an
approved plan step (2d) is recorded in a decision row that meets the council's own
requirement; and the two blockers were closed with the fix the council wrote, not a
variant of it. The `Unasked` axis, which is the one this dispatch was raised to sweep, is
empty.

The record half is not finished. Eight of sixteen council findings (**M2**) fall outside
both tranches with no line saying so, three of them still reproducing at HEAD and one of
them (O11) an orphan this sprint's own change created. One numbered fix shipped half its
content with the gap undisclosed (**M3**). One explicit "state which, deliberately"
instruction went unanswered (**M4**). And the sprint's own decision log now contains two
live rows asserting opposite readings of the RATIO window with no link between them
(**M5**). Under this project's "finish it, don't hand it back" rule those are bin-1 items:
each was already investigated by the council, so the expensive half is paid.

**Recommendation: fix-first on the record, then close.** M2 and M5 are text edits to
`tasks/absorption-sweep-fix-plan.md` and `docs/work-inventory.md`; M4 is one clause; M3 is
a test edit of maybe fifteen lines. None needs tape and none needs the deploy.

**Escalation note, separate from the verdict above.** The still-open step is a deploy of a
change to the live emission path, against a shared tree where a deploy is not
path-selective, and the plan's `NEXT` already blocks on that as the operator's call. That
step, when it is taken, warrants `opus-reviewer` at `max` as a final gate. This scope
review does not cover it and neither does either council leg, both of which reviewed at
`9d3315c4`.

---

## Incidental defect (one line, unranked, not part of the scope findings)

`tests/test_absorption_detector.py`, `_resolved_bands` docstring: it claims to guard the
inert-edit trap ("a band put in the wrong file fails here instead of shipping inert"), but
because it opens templates by hardcoded filename rather than resolving the product profile,
it asserts only which file it opened and would stay green if a profile were repointed.
