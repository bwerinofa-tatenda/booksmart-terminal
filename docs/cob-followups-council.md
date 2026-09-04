# COB follow-ups (D499) - consolidated council

Composed by the caller from two blind legs, both dispatched concurrently against
`9ef9ef7467d46aea84c5422ba488858b9a71ecc1`, with `51e5f6ee` (C4) in retrospective scope.

| leg | agent | effort | report | verdict |
|---|---|---|---|---|
| A | Opus 5 (`opus-reviewer`) | max | `docs/cob-followups-council-opus.md` | NEEDS-FIXES |
| B | Codex `gpt-5.6-sol` | xhigh | `docs/cob-followups-council-codex.md` | NEEDS-FIXES |

Both raw legs are committed unedited at `e9d29229`. Read this file against them, not
instead of them. Leg B failed once on launch (PowerShell refuses `<` for stdin, a parser
error before `codex` ran) and was **re-dispatched rather than resumed**, per the
dead-agent memory.

**Consolidated verdict: NEEDS-FIXES.** Independently, both legs reached it. Neither found
a defect in what the two commits claim to do; both found that the field added by item 1 is
the wrong *shape* for the reader it was added for.

---

## The one finding that changes the design

Leg A's F1, which leg B did not reach. **`regime_since_iso` is on the exchange clock, and
the only other instant in the specialist's block is on the server wall clock**, so the
subtraction the field exists to enable is wrong by the feed lag, always in the direction
of overstating how long a regime has held.

The chain, every hop measured by leg A: `dynamics.py:744` sets `_regime_since` from
`on_frame`'s `timestamp`, whose single production call site (`heatmap.py:256`) passes
`bbo.timestamp`, built at `nats_feed.py:1242` from the Rithmic exchange stamp. Against it,
`context_engine.py:125-127` stamps the block with `datetime.now(timezone.utc)` and
`runtime.py:700` renders that as `ts`.

This repo has recorded feed lag reaching **1,440 to 2,791 s** (2026-08-24..28), with
`last_tick_age` reading ~0 throughout. At L = 2,400 s a regime that has held two minutes is
presented as having held forty-two.

**Question B was answered, and answered the wrong question.** Both legs confirm every BBO
ingress is timezone-aware, so the ISO cannot disagree with the epoch it is computed from.
Leg A's sentence is the one to keep: *awareness was the wrong thing to worry about; the
clock the aware stamp is on is the right thing.*

**Disposition: accepted, and taken further than leg A proposed.** Leg A offers to add
`regime_dwell_seconds` and leaves the ISO optional. Keeping both leaves the invitation to
the wrong subtraction in the payload and asks item 2's prose to talk the model out of it,
which is doctrine patching a shape. **`regime_since_iso` is dropped and replaced by
`regime_dwell_seconds`**, computed between `_last_frame_timestamp` and `_regime_since`,
both on the feed clock. That answers item 1's actual requirement - a bare float with no
unit is the one field a model cannot read - more directly than the ISO did, because a
duration needs no reference at all. `regime_since` stays for the chip.

The one property worth naming: when the feed goes dark, `_last_frame_timestamp` freezes and
so does the dwell. That is honest rather than a defect. The dwell is in market time.

⚠️ **CORRECTED 2026-09-04 by leg 2's V2, and the clause removed here was the whole of the
mitigation.** This paragraph used to end *"and the freshness metadata beside it already says
the suite is stale"*. It does not. `context_engine.py:634-643` writes the heatmap suite's
`"freshness": "live"` as a **literal**, gated on nothing but `heatmap_key_levels` being
non-empty, so a frozen dwell is labelled live for as long as the last frame is held. The
block one screen above it is the contrast that settles this: SVI computes
`age_s = _svi_update_age_seconds(svi, now)` at `:596` and writes `"live" if clock_healthy
else "stale"`, and `large_trades` at `:624-632` derives its label from an age too. The
heatmap suite is the one that does neither.

**So the risk is ACCEPTED AND UNMITIGATED rather than covered, and the correction changes
nothing that shipped.** The disposition above is unaffected: a frozen dwell in market time
is still the right field, and the alternative, a dwell that keeps counting on a dark feed,
is the reading D501 F2 removed. What is lost is only the sentence that said something else
was watching. Computing the heatmap suite's freshness is deferred as **DE-51**, on a gate
rather than on appetite: SVI's 1800 s stall threshold is calibrated for a volume clock and
is far too loose for a book, so the number has to come off the tape.

---

## Findings and dispositions

| # | Leg | Sev | Finding | Disposition |
|---|---|---|---|---|
| 1 | A F1 | MAJOR | ISO is exchange clock, block `ts` is server wall | **Accept, widened.** Drop the ISO, ship `regime_dwell_seconds` |
| 2 | A F2 | MAJOR | two `window_seconds` in one dict, ~60x apart | **Accept.** Rename to `regime_window_seconds` |
| 3 | A F3 | MAJOR | deploy delta is 5 keys + 1 constant turning computed; two research columns flip mid-column | **Accept.** Ledger boundary, and item 2 re-scoped to the deployed-to-HEAD delta |
| 4 | A F4 | MAJOR (C4) | chip mixes exchange clock with browser wall clock | **Accept.** Fixed in this batch, not deferred |
| 5 | B M3 | MAJOR | all four arms survive a wrong-source ISO mutant | **Accept.** The replacement arms drive `on_frame`; mutant added to the matrix |
| 6 | B M2 | MAJOR | skill edit after the deploy does not activate without a final recreate | **Accept.** Fourth step added to item 2's ordering |
| 7 | B M4 | MAJOR | item 2 does not pin the complete regime field set | **Accept**, under leg A's framing rather than leg B's count |
| 8 | B M1 | MAJOR | `window_seconds` causes recurring cache misses | **Refuted** by control. The claim it attacks is wrong in the other direction, and that correction is accepted |
| 9 | A F5 | MINOR | `astimezone()` mutant survives where local is UTC | **Moot for the ISO, carried to the dwell** as a cross-clock arm |
| 10 | B m2 | MINOR | the ISO arm pins one lexical spelling | **Moot.** The field is dropped |
| 11 | A F6 | MINOR | summary `signal_horizon` has zero code readers; the stated justification is refuted | **Accept the correction**, keep the field, record the exception |
| 12 | A F7 | MINOR | the skill teaches "absent means it did not occur" | **Accept** into item 2's prose (operator's) |
| 13 | B m1 + A D | MINOR | the 95.6% is conditional; the legs disagree on the bias direction | **Accept the narrowing.** Both mechanisms recorded, plus leg A's independent estimator |
| 14 | A F8 | note | reuse took the monotonic coupling from 3 arms to 5 | **Noted, no action.** Not a change detector under D497 |

### On #2, the name collision

Leg A drove a real `LiquidityMarker` to a transition and a flush and printed both keys:
the new top-level `window_seconds` at **95.0** (regime deque span, feed clock) beside
`active_stacking[0].window_seconds` at **60.0** (marker flush window, host monotonic),
in one dict, repr'd whole into one string for the model. In production the top-level key
reads roughly 3,400 to 7,800 s against the per-marker key's ~60 s.

`prompt_builder.py:450` already teaches `window_seconds` as a durability field at the ~60 s
scale, so the token carries a trained meaning that the new key contradicts. The key is
un-deployed today, so the rename is free now and costs a prompt-version invalidation and a
prose rewrite after the deploy.

### On #8, the finding I refused

Leg B measured that consecutive evaluations publish `window_seconds` 45.0 then 50.0 and
that the digest differs, and concluded the new key turns one post-deploy cache miss into a
recurring one. **That is only a change if the digest was stable before.** The control I ran
drove four frames of a moving book and built the `field=value!r` substrate
`_state_digest` hashes, with and without the two new keys:

```
WITH new keys:    4 distinct digests across 4 frames
WITHOUT new keys: 4 distinct digests across 4 frames
window_seconds per frame: [None, None, None, None]
bid_total per frame:      [150, 157, 164, 171]
```

Leg A reached the same conclusion by reading rather than running (its R1): `_last_imbalance`
carries `bid_total`, `ask_total`, `near_bid`, `near_ask`, recomputed every frame at
`dynamics.py:202` and spread into the summary at `:851`. The liquidity digest already
changed every cycle. The new key cannot raise a miss rate that is already 100%.

**But the claim leg B attacked is mine and it is wrong.** The C-F2 commit message says *"the
first specialist call after the deploy is a cache miss on every liquidity key. One cycle,
once."* The cost is not one cycle; there was never a stable digest to lose. The error
overstates the cache's value rather than understating the change's cost, so it is a
correction to the record and not a defect in the code. Recorded here because a commit
message cannot be amended once pushed.

That leaves a real observation neither leg raised as a finding: **the liquidity
specialist's on-change cache can essentially never hit**, because six imbalance fields move
every frame. That predates this batch entirely and is out of its scope. It goes to
`docs/work-inventory.md` rather than into this sprint.

### On #13, where the legs disagree

Both legs attacked item 5's 95.6% and both concluded it survives. They disagree on the
direction of the sampling bias, and both mechanisms are real:

- **Leg B:** pairs spanning a reset are indistinguishable in the stored rows, so a
  post-reset pair can report `(4000-3000)/500 = 2 fps` where the true post-reset rate was
  `8 fps`. Bias **down** on the rate, **up** on the projected span.
- **Leg A:** the pairs are drawn only from unsaturated stretches, which over-samples fast
  fills because they leave the sample sooner. Bias **up** on the rate, **down** on the span.

Leg A then ran an independent episode-level estimator over complete fills, which is biased
differently again, and every one of its eight numbers sits far above both the 1,200 s
nominal and the 1,800 s STRUCTURAL boundary (GCZ6 3,726-5,209 s; NQU6 2,524-3,435 s). Under
that estimator NQ's would-be-SESSION share falls from 27.9% per pair to **13.6% per fill**,
which weakens B1 rather than strengthening it.

**Item 5 stands.** The claim is narrowed to *retained unsaturated transition pairs* rather
than the full tape, and both bias mechanisms plus the independent estimator go to the
ledger.

### On #3, the part that outlives this sprint

The deployed image is `2026-09-01T21:14:34Z` and the whole COB batch is un-deployed.
`git show 7738a156^:...dynamics.py` shows the running `get_summary()` returning **11 keys
with a hardcoded STRUCTURAL and a nominal 1200.0 window** - which is the plan's own F4
mutant, running in production. Across 8,444 rows and four instruments,
`public.liquidity_regimes` holds exactly **one distinct `window_seconds` (1200.00) and one
horizon (SESSION)**.

The next deploy therefore changes the meaning of two research columns mid-column, with no
boundary recorded. This repo has an incident of precisely that shape already
(*sample_count changed meaning mid-column*), whose lesson was that the boundary is the
**deploy** and not a commit. Recorded before the deploy, not after.

---

## Questions A-E, as answered

| | question | leg A | leg B | settled |
|---|---|---|---|---|
| A | does any consumer break? | no, exhaustively | no | **yes** - no schema, validator, golden fixture, TS interface or DB column set pins the key set; the digest is in-process, so a shape change is a miss and never a corruption |
| B | is the timezone premise sound? | yes, and it is the wrong worry | yes, "always UTC" slightly too strong | **yes** - superseded by F1 |
| C | do the tests hold on both axes? | sensitive with one gap; no change detectors | insufficient: the wrong-source mutant survives | **no** - both gaps fixed here |
| D | does item 5 survive its bias? | yes, bias runs the other way | yes, but narrow the population | **yes**, narrowed |
| E | is the deploy ordering right? | yes, plus two additions | yes, plus a required final recreate | **yes**, with three additions |

Leg A's two additions to E, both accepted: a **new `{{token}}`** in the skill would raise
`ValueError` at the next process start and crash-loop all three products behind a watchdog
(the 2026-08-14 shape), so plain prose is safe and a token is not, in either order; and the
ordering is stated one-directionally, so a **rollback** of the image leaves the new prose on
the live mount in front of an 11-key summary, which is the forbidden state reached from the
other side. Leg B's addition: `load_specialist_prompt` is `@lru_cache(maxsize=None)`, so
editing the skill after the deploy leaves every running process on the old cached prompt
until it is recreated.

---

## What neither leg settled

Carried forward rather than closed.

1. **The live feed lag right now.** F1 and F4's mechanism is measured; their severity cites
   a recorded 1,440-2,791 s peak that was not re-measured this session. The defect exists at
   any lag.
2. **Whether item 2's prose will instruct the dwell subtraction.** Unwritten, and the
   operator's to write. With the ISO dropped, the question is now moot by construction.
3. **The specialist cache's real production hit rate for the liquidity key.** Argued from
   payload contents by both legs, never read off a gauge.
4. **Leg A applied no mutants** (read-only gate); its matrix verdicts are analytic except
   the one measured `astimezone()` equivalence demonstration.
