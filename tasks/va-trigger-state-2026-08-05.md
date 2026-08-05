# Value-area fade trigger, state at 2026-08-05

Supersedes the S1 rows of `tasks/resume-state-2026-08-03.md`, which is stale: it predates both
commits below and still describes S1-B as an in-flight workflow.

Every fact here was established with a command in the session that wrote it. Re-verify anyway.
Another session shares this working tree with no branches, so nothing warns you about a collision.

## Where the build actually is

| | |
|---|---|
| HEAD | `1221716` |
| Build range | `351aa4d..HEAD`, four files, nothing else |
| Phase 1 (implementation) | closed |
| Phase 2 (pins) | closed, 14 mutations run red then green across the three commits |
| Phase 3 (review) | per-phase review DONE and its fix round landed; **council is the next action** |
| Phase 4 (deploy + measure) | not started; gated on the council, per ruling 1 |

Commits, newest first:

- `1221716` splits `entry_reference` from the Q1 anchor. Operator ruling 2, below.
- `fbdd334` phase-review fix round. A blocker plus two unpinned claims, all inside the owned files.
- `cb683fb` closes spec Q1: the fade anchors and stops on its excursion extreme.
- `0368ae7` (2026-08-04) Phase 1b/1c, which parked Q1 as a recorded divergence.
- `fe20cbf`, `a7f86e2` Phase 1a and its review fixes.

Suite at HEAD: 5188 passed / 27 skipped, against a 5185 baseline at `fbdd334`, which is the three
tests `1221716` adds. `ruff check` clean on both touched files.

Owned by this build and by nothing else: `src/booksmart/ai/context_engine.py`,
`src/booksmart/signals/construction.py`, `tests/ai/test_context_engine_excursion_onset.py`,
`tests/signals/test_value_area_fade_candidates.py`. `orchestrator.py`, `config.py` and
`mech_directive.py` belong to the mechanization sprint. A finding that reaches them is a STOP.

## What Q1's closure actually did

`context_engine` publishes three additive `volume_profile` keys: `excursion_started_at` (the D1
onset), `excursion_extreme` (the run's running extreme, high above VAH and low below VAL), and
`excursion_side`. Seeded at onset, moved only away from value, carried through a price-unknown
slot, cleared on re-entry, re-seeded on a side flip. `session_high` / `session_low` are NOT this
quantity: they are session-scoped and survive a re-entry, which is exactly what makes them wrong.

`construction._collect_value_edge_candidates` anchors and stops on that extreme, and fails closed
on absent, null, non-numeric, wrong-provenance or no-longer-beyond-its-boundary.

The blocker `fbdd334` fixed, worth carrying because the shape recurs: **a boundary test is not a
provenance test.** Asking "is this number outside the boundary" cannot answer "which side's run
produced it". Hold state through a dark tick slot (26 to 32% of ES/NQ slots) while the settled VA
jumps past the carried extreme, and an above-side poke high of 5310.0 is genuinely below a VAL of
5312.0, so a LONG anchored and stopped on the high of an unrelated short-side excursion, PASS on
both recipe and stop. The producer had the side and was not publishing it.

## Operator rulings, 2026-08-05

**Ruling 1, on item 1 below: accepted, and the waiver is retired.** Verbatim: "I'll go with your
recommendation, you're right that a 1 tick stop is nonsense." So the live-path change to emitted
stops and targets is accepted on its merits, and the build routes to the **two-model council at
`max` before any deploy**, replacing the build sheet's waived per-phase review. That council is also
the sprint-end council the operator asked for, so it is one gate, not two.

**Ruling 2, on item 3 below: fix it, route left to me.** Verbatim: "lets fix this, I need it to be
robust, investigate the best route to take and implement the recommended." Landed as `1221716`.

What the investigation found, since the answer decided the fix. Q1's ruling text reasons ONLY about
`_select_recipe`'s reach filter and the H5 topology rule, and §3.2 scopes `anchor_price` to exactly
those. It does not rule the two other jobs `anchor_price` was carrying by accident, because every
producer had `anchor == live` until Q1:

- **Targets.** §1.5 says `_usable_magnets` filters "strictly beyond entry", and `_assess_targets`
  already recomputes from the DECLARED entry post-parse. Only the menu-time suggestion list was
  sourced from the anchor. Measured on the ES fixture: a SHORT fade at 5302.0 with its poke high at
  5308.0 was offered `(5305.0, 5302.0, 5300.0, 5295.0, 5290.0)`, the first two at or behind entry.
- **The H7 / P3 void segment.** Moved with the anchor too, and this one is subtler: it is **inert
  wherever it matters.** Once the stop is behind the extreme (H6 PASS) it already clears every
  interval below it, so the wider segment only ever adds intervals the stop has cleared, changing
  neither H7's status nor P3's `required`. It is observable only when the stop is NOT behind its
  anchor, where H6 has already failed. Fixed anyway, because that inertness is a coincidence of H6
  and the anchor sharing a reference, and Q1 is precisely the kind of change that breaks such a
  coincidence silently.

The route chosen over the two alternatives: a third field, `entry_reference`, defaulting to the
anchor. Rejected reverting the anchor to live (re-opens a closed ruling) and the broad reading (the
operator's stated problem). The default is what makes it surgical: every other producer was already
passing its anchor into `_menu_suggestions`, so those candidates are byte-identical, and only the
fade names the field. Three pins, red first, all killed by the single mutation
`entry_reference=anchor`.

## Open, and NOT for an agent to decide

1. **The sheet's blast-radius premise is dead.** RULED, see ruling 1 above. Phase 3 waives council
   review because this is
   "a shadow-only candidate source plus one additive ctx key". `eec89f9` (2026-08-04) ended that:
   `_recipe_stops` reads `required_stop` off EVERY offered candidate, selected or not, ranked ahead
   of all structural and ATR stops, and `_apply_mechanical_geometry` is unconditional on every
   directional signal and not gated on construction mode. So this build changes live emitted stops
   and targets on all three products including GC, which the sheet excludes. Measured against the
   parent on one ES fixture: stop 5302.25 to 5308.25, `risk_ticks` 1.0 to 25.0, and LOW
   `stop_cap_exceeded` False to True. Consequence for the record: offered-but-unselectable is NOT
   inert, because an unselectable fade still injects its `required_stop` into live geometry.
2. **Q1 anchor-reach collision.** `_select_recipe` filters `|entry - anchor| <=
   entry_anchor_max_ticks * tick` (ES 16, GC 20, NQ 60) BEFORE the topology rule Q1 was reasoned
   from, so a fade retraced past that reach is offered and then filtered to `H5_NO_RECIPE`. Verified
   through the production path: entry 5302.0 against anchor 5308.0 is 24 ticks and yields
   `H5_NO_RECIPE`; at 5304.0 it PASSes. The state is absorbing, not transient: the extreme is
   monotone within a run, so once the retrace exceeds the reach the candidate stays unselectable
   until a new extreme or the 660s onset clock expires. Fixable only by a reach change (doctrine)
   or by splitting `anchor_price` from `stop_reference` (re-opens a closed ruling). Pinned as
   `test_retrace_beyond_the_anchor_reach_cannot_be_selected`, not worked around.
3. **Does Q1's anchor redefinition govern target sourcing and the H7 void segment?** RULED and
   CLOSED by ruling 2 above: no to both, and `1221716` names `entry_reference` apart from the
   anchor so neither can move with it again.
4. **`context_payload` capture is dark** on all three products since the 2026-07-30 14:50Z mech
   cutover. Blocks A4 and any forward measurement. Not caused by this build.

## Resuming

Verify first, in this order: `git log --oneline -5`, `git status --porcelain src/ tests/`, then
`PYTHONPATH=src python -m pytest -q -p no:randomly` (PYTHONPATH is mandatory; an editable install
points at the sibling `booksmart` repo). Do not deploy: container lifecycle and `scripts/deploy.ps1`
are refused by the permission layer and belong to the operator.

Item 2 (the reach collision) and item 4 (`context_payload` dark) stay open and are the operator's,
not findings: item 2 is pinned deliberately and fixing it needs either a doctrine change or a
re-opened ruling, and item 4 predates this build and blocks A4's forward measurement whatever the
council said.

## Council verdict, 2026-08-05: FIX FIRST, DO NOT DEPLOY

Both legs ran (Opus blind first, then Codex `gpt-5.6-sol`). 22 raw findings, 8 verified. Full report
is in the agent output; the parts that change what happens next:

**BLOCKER, one defect with two reachability paths, live emission path, all three products
including GC in enforce.** The fade's `required_stop` collapses to one stop buffer of risk and wins
the live stop ladder.

- *Modal path.* `context_engine.py:443` seeds `excursion_extreme` to the reference price at onset
  and `:445` keeps it at `max(prior, price)`, so at the onset sample and at every sample that
  extends the run, `extreme == live` exactly. `stop_reference = anchor = extreme`, so
  `required_stop` is one buffer from entry. `geometry.py:341` sorts recipe stops nearest first and
  recipe outranks structure and ATR. Re-measured independently through
  `build_construction_menu` on the ES fixture: at `extreme == live` the stop is 5302.25, **risk 1.0
  tick**; at the shipped 24 tick retrace it is 5308.25, risk 25.0 ticks. `low_risk_cap_ticks` reads
  *satisfied* precisely when the stop is degenerate, and `emission._geometry_fails` returns False.
- *Sub-buffer path (Codex).* With `delta.last_price` and `large_trades.last_seen_trade_price` both
  dark, `context_engine.py:437` carries the prior extreme while `_resolve_live_reference` still
  resolves the heatmap leg, which can sit past the carried extreme. GC extreme 3400.1, heatmap live
  3400.2 gives 1.0 risk tick against a 2 tick buffer. I had filed this refuted after testing only a
  large gap; it does not fail closed at one tick.

**This inverts the premise of ruling 1.** The measurement that supported "a 1 tick stop is nonsense"
(stop 5302.25 to 5308.25, risk 1.0 to 25.0) was taken on a retraced fixture. At the price where the
fade actually originates the build produces the same 1 tick stop the ruling rejected, and the 660s
`event_freshness_s` clock runs from onset, not from the last extreme, so exposure concentrates on
the slots where retrace is smallest.

Fix routes: (a) the fade declines, or floors its `required_stop`, when the extreme is within a
product floor of the live reference (inside this build's boundary); (b) a minimum-risk floor in
`signals/geometry.py` (adjacent sprint, flag not edit); (c) gating `_recipe_stops` on construction
mode is a STOP (`orchestrator.py`). **Operator's call, not taken autonomously.**

Also verified, not blockers:
- MAJOR, selection. At onset `abs(entry - anchor) == 0` and `age == 0` are the leading sort keys, so
  the fade wins selection unconditionally and H6 passes trivially. 24,000 fuzzed assessments: 1,230
  selection changes, **all** to the fade, displacing `ABSORPTION_HELD` and `S1_CONFIRMED`. Shadow
  telemetry only, but it is the measurement basis for A1 to A6.
- MAJOR, premise. Adding the fade evicts a candidate from `menu.offered` under the three-per-
  direction cap, and `offered` is the only production consumer, so the evicted candidate's stop
  leaves the live ladder too. 72 offered-set changes across 12,000 contexts. No line of code is
  wrong (the cap behaves as specified); what is false is the build sheet's "additive" premise, which
  the phase reviews relied on.
- MAJOR, test. `test_stop_now_lands_beyond_the_poke_which_is_what_q1_is_for` pins the fixture, not
  the defect: rerun at `extreme == live` and H6 flips to PASS accepting the exact 1 tick stop its
  docstring names. Needs the `live == extreme` configuration added.
- MINOR. `target_suggestions` has no consumer outside its own test, and the H7 label moves both ways
  while P3 stays inert, so `1221716` is production-inert apart from the fade's own H7 label. The
  inertness argument in this doc is right in substance, wrong in the letter.
- PROCESS. `351aa4d..HEAD` is not this build alone: `eec89f9` (mech sprint) sits inside it and adds
  41 lines to `construction.py`. Two sprints interleave in one file inside one stated range, each
  review believing it owned the file. HEAD also advanced to `b04d549` during the review, from the
  concurrent session; the owned files are untouched by those commits.

Refuted, for the record: ctx mutation corrupting VP tracker state, the `float(age)` crash, future
skew on the onset stamp, and `_replace_origin`'s `__dict__` round trip (0 diffs over 27,222
candidates, which mechanically confirms byte-identity for every other producer).

---

## Blocker fixed, 2026-08-05: the fade declines while price is still at its extreme

Operator ruled route (a). `_collect_value_edge_candidates` now declines when the retrace off the
excursion extreme is shorter than `entry_live_tolerance_ticks` (ES 2, GC 5, NQ 12), the quantum H5
already uses for "these two prices are the same place", so no new number is invented and none needs
calibrating. The retrace is **signed**, so the dark-tick path (a carried extreme the live reference
has already passed) declines too rather than reading as a healthy retrace.

Selectable window after the fix, measured through the real `assess_construction`, not reasoned:
ES offered 2 to 21 ticks / selectable 2 to 16; GC 5 to 25 / 5 to 20; NQ 12 to 65 / 12 to 60.
Non-empty on all three.

Red first: three pins written and shown failing for the stated reason before the guard existed
(`assert 'PASS' == 'H5_NO_RECIPE'`, a fade offered with `required_stop=5302.25`, a fade offered with
the inverted stop `required_stop=5302.75` against a 5303.0 entry).

**Pre-fix, measured through `plan_trade_geometry` on a scratch copy with the guard removed, LOW tier,
`extreme == live`:** ES `stop=5302.25 src=recipe risk=1.0 cap_exceeded=False`; GC 2.0 ticks; NQ 4.0
ticks. The degenerate stop was not merely produced, it was *preferred*, because it was the only thing
that ever satisfied the LOW cap. The council was right.

### Consequences of the fix, stated not hidden

- A LOW-tier fade can no longer be stopped in-cap off its own invalidation geometry anywhere: in-cap
  needs retrace + buffer <= `low_risk_cap_ticks`, i.e. retrace <= ES 1 / GC 3 / NQ 8, and the floor
  is 2 / 5 / 12. Geometry prefers an in-cap structural stop where one exists and records
  `cap_exceeded` where none does. This is the already-open, operator-owned LOW risk-budget question
  (that constant is a proximity quantum, not a risk budget).
- `entry_live_tolerance_ticks` is now load-bearing for two unrelated rules, H5's same-place check and
  the fade's minimum retrace. Tuning one moves the other.
- Firing-rate cost is **unmeasured**: the fade is declined at onset and at every sample that extends
  the run, and with `signal_interval_seconds` 600 against a 660s onset ceiling an excursion gets
  roughly one usable slot. The production DB read that would size this is refused by the permission
  layer, so it is the operator's to run or to accept.

### Phase review (opus-phase-reviewer, xhigh), 2026-08-05

Verdict: nothing blocking, safe to commit, and it escalates to the max council before deploy because
it writes the emitted `stop_loss` on all three products including GC in enforce. That escalation is
the sprint-end gate already planned.

Acted on, in this same change:

- The signed retrace's **LONG leg was pinned by nothing**: the reviewer's `abs()` mutation on that
  leg survived all 64 tests. Added `test_the_carried_extreme_pin_has_a_long_mirror_below_val`;
  mutation applied, test red, reverted, suite green.
- The dark-tick test's docstring over-claimed: an inverted stop does NOT reach emission,
  `geometry.py:343` drops any recipe stop not `_beyond` the entry. That leg's cost is the candidate
  itself, which can still be selected, pass H6 and displace a sound recipe. Corrected.
- The collector docstring did not carry the new decline condition or its cost, against the module's
  own "Known consequence, measured not assumed" precedent. Added.
- The fixture default published an extreme outside `session_high`/`session_low`, a shape the producer
  cannot reach. The session range now contains the extreme.

Not acted on, deliberately:

- The ruling is recorded here and in the test file, not in `docs/value-area-trigger-spec.md`. `docs/`
  is being edited by the concurrent session; the spec update is owed and is not a code change.
- `orchestrator.py:4144` sets `entry_price` from the LLM's `Entry Zone:` line, so an LLM entry AT the
  anchor still yields a buffer-only stop. Pre-existing, general to every recipe (an S1 confirmed at
  the LLM's entry does the same), not the systematic mechanism the council blocked, and
  `orchestrator.py` belongs to the mech sprint. Flagged, not touched.

Suite at the fixed state: **5190 passed, 27 skipped** (baseline 5185 at `351aa4d`). `ruff check src
scripts tests` returns the 2 pre-existing I001 errors in `tests/ai/test_mech_candidate.py` and
`tests/ai/test_mech_directive_wiring.py`, mech-sprint files this change does not touch.
