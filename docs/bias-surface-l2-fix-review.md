# Bias surface L1+L2 fix-list review (adversarial, post-implementation)

```
STATUS: in progress
LAST UPDATED: all findings and refutations written; final verdict block being appended
CHECKED: plan STATUS + §8.2 + §8/§8.1 + §11; docs/bias-surface-l2-review.md whole (incl.
         caller verification); D469 row whole (work-inventory.md:498); useSignalFeed.ts whole;
         useSignalFeed.test.tsx whole; SignalBoard.tsx whole; SignalBoard.range.test.tsx whole;
         SignalBoard.bias.test.tsx whole; signalCard.ts whole; IntelPage.tsx whole;
         episode_emission.py whole; main.py:3415-3465; websocket/server.py:1085-1135;
         tests/signals/test_episode_emission.py:575-889; tests/test_signals_product_scope.py
         (index + :440-509); OverlayPopover.tsx:360-419 + bias grep (zero hits);
         OverlayPopover.test.tsx:164-185; store/overlaySettings.ts bias sites (:101-103, :165,
         :288); lib/guard.ts whole; App.tsx:39-47; RANGE_CARD_CAP all sites; fan_out /
         DeliveryLegError tree-wide grep; _ws_deliver grep. pin-the-defect invoked and applied.
CONFIRMED: 3 findings, all minor (below). 12 suspicions refuted or reclassified.
OUTSTANDING: nothing. Verdict block is the last append.
```

Subject: the eight-item fix list at §8.2 of `tasks/bias-surface-plan-2026-08-28.md`, decision D469,
commits `fb0831c6`, `7a9971f7`, `3052e686..770644f6`, `0853dda5..712c240f`, `2a11ad65..66831801`,
`7abee443`, `9962ee83..ab8a19a5`, plan/record writes `f17c6428`, `ac82d64b`, `1bcead58`.
HEAD at review time: `1bcead58` per the caller. All citations are against the WORKING TREE as read.

## Environment limitation (affects the whole review)

**The Bash tool is dead in this session**, exactly as it was for the stage 3 leg. `echo hello`
returns nothing and a redirect probe created no file, so the shell never ran. This is the known
third failure mode in project memory (a broken toolset presenting as a flake). Consequences:

- No `git show --stat`, so the fix file set is derived from §8.2, the plan's DONE block, and D469
  rather than from the commits. Where those three disagree it is recorded below (finding R1).
- No test execution, no mutation re-runs, no `npx tsc -b`, no ruff. Everything here is static
  verification with `Read`/`Grep`/`Glob`. The caller's gate numbers (ruff clean, 7,128 passed and
  27 skipped, `tsc -b` clean, 1,157 frontend tests) are taken as reported, not re-measured.
- Every mutant-survival claim below is therefore ANALYTIC: derived by tracing the mutant against
  every arm that could see it, not by applying it. Each names the arm set it was traced against.

## Verdict

**Ship the eight fixes as implemented; escalate the L1+L2 deploy/close decision to
`opus-reviewer` at max.** Three findings, all minor, none blocking: two are test gaps of the exact
class the dispatch asked me to hunt (a realistic defect no mutant catches) and one is record drift.
The escalation is structural, not a judgment about the code: F-M2 and F-M1 sit on the live emission
delivery path (`fan_out` now wraps the Telegram leg for three armed products the moment this
deploys), and the close spans the whole §8.2 stage, both of which are the final gate's territory by
this project's own routing. The stage 3 reviewer recommended the same escalation for the same
reason and it still holds.

**Cull: 15 raw → 3 verified (all minor) → 8 refuted, 4 reclassified as recorded observations.**

---

## Findings (all minor; ranked by consequence)

### [minor] F1 — `episode_emission.py:317`: the `leg=None` honesty claim is unpinned; a mutant on the changed line survives all 34

**CONFIRMED (analytic).** This is the answer to the dispatch's highest-value question: a realistic
defect on a changed line that none of the 34 mutants would have caught.

The changed line is the service's log read:

```python
# episode_emission.py:315-317
# fan_out names the leg. A deliver that is one plain callable
# has no legs to tell apart, so None is the honest answer.
leg=getattr(exc, "leg", None),
```

D469 states the requirement in as many words: *"a deliver that is one plain callable still logs
honestly rather than claiming a leg it has not got."* Nothing pins it. The mutant
`leg=getattr(exc, "leg", "telegram")` (or any string default) survives every arm:

- The two named-leg arms (`test_the_delivery_failure_log_names_the_leg_that_failed` :860,
  `..._names_the_socket_leg_too` :877) both drive a `fan_out` deliver, so `exc` always HAS `.leg`
  and the default is never evaluated.
- The one plain-callable arm, `test_a_delivery_failure_does_not_cost_the_stored_row` (:581-609),
  raises a bare `RuntimeError` and asserts the event list and the stored row, but never reads
  `e.get("leg")` from the captured log. Under the mutant it logs `leg="telegram"` for a failure that
  had no legs, and stays green.
- M2-4 (`self.leg = "telegram"` in `DeliveryLegError.__init__`) mutates the exception, not the
  service's default, so it does not cover this line either.

**Failure scenario.** Any future caller that passes a plain `deliver` (the constructor documents
`None` and plain callables as supported states, and the store-only arms use them) gets a delivery
failure attributed to a named leg that does not exist, which is precisely the misattribution F-M2
was built to end. Today `main.py:3452` always passes `fan_out`, so the reachable exposure is nil,
which is why this is minor and not major.

**Fix.** One line in the existing plain-callable arm:
`assert [e.get("leg") for e in logs if e["event"] == "episodes.emission_delivery_failed"] == [None]`.
That kills the default-mutant and turns D469's sentence into a pinned claim.

**The dangerous direction is already pinned, checked before reporting this.** The nastier mutant
`leg=exc.leg` (no getattr) raises `AttributeError` inside the handler before `logger.warning` runs,
so `emission_delivery_failed` never logs and the same arm's event-list assertion
(:605-608) goes red. Only the false-name direction is open.

### [minor] F2 — F-B4 pins the predicate, not the wiring: a regression at `App.tsx:43` survives the whole suite

**CONFIRMED (analytic).** Second instance of the same class.

B4's own text names the seam: *"Had `App.tsx` passed the qualified contract, every emission card
would be dropped at `useSignalFeed.ts:76` and L2 would render nothing."* The fix pins
`belongsToProduct` (`useSignalFeed.ts:60-63`) with six arms, and every one of them hard-codes the
root: `belongsToProduct('GCZ6', 'GC')`, and the hook-level arms mount `useSignalFeed('gc', 'GC')`
(`useSignalFeed.test.tsx:22`). The actual load-bearing argument, `facts[active]?.root_symbol ?? null`
at `App.tsx:43`, is read by no test, and the F-B4 mutation spec ("scope on the qualified contract
instead of the root, on each side independently") targets the scope functions only.

**Failure scenario.** A later change rewires `App.tsx:43` to `facts[active]?.instrument` (a
plausible "tighten the cross-product scoping" edit, since the docstring at `useSignalFeed.ts:15-22`
flags the scoping as a heuristic awaiting a backend fix). Every emission card (stored bare, `GCZ6`)
then fails `'GCZ6'.startsWith('GCZ6:COMEX')`, the whole bias surface goes dark, and all six F-B4
arms plus all 34 mutants stay green.

**Mitigations that exist**: the Python side's `test_registered_roots_are_prefix_free_and_wildcard_free`
pins the root registry, and the B4 write-up survives in three documents. But the TS wiring itself is
pinned by nothing. **Fix**: either an arm that renders the shell far enough to observe what
`useSignalFeed` receives, or the cheaper form, an arm on whatever exports the facts-to-feed mapping.
Half-measure honestly stated: this is harder to pin cheaply than F1, which is presumably why it was
not done; a comment at `App.tsx:43` naming B4 would at least put the warning at the seam.

### [minor] F3 — record drift: §8.2's table names a Python test file that does not exist

**CONFIRMED.** `tasks/bias-surface-plan-2026-08-28.md:983` (§8.2 item 2, files column) names
`tests/signals/test_repository_sessions.py`. No such file exists (globbed both `tests/**` forms).
The F-B4 Python arm actually landed in `tests/test_signals_product_scope.py`
(`TestBothInstrumentFormsShareOneScope`, :452-486), which is what the plan's own DONE block and
D469 say. The table cell was written at scoping time and never updated when the arm found its real
home. One-cell edit; worth making because §8.2 is the document stage 6 executes from.

Related, for the record rather than as a separate finding: the dispatch prompt for this review
carried the same class of drift in the other direction, placing F-B3 in
`tests/signals/test_episode_emission.py`. F-B3's arms are in
`frontend/src/features/intel/SignalBoard.bias.test.tsx`, as the §8.2 table correctly says.

---

## The dispatch's specific questions, answered

### F-B1, attacked hardest — the implementation survives every input the dispatch listed

`initialSessions` (`useSignalFeed.ts:43-55`) partitions by kind with
`picked.some((s) => s.startsWith('EP') === isEpisode)`:

- **No emission session**: first ordinary picked, later ordinaries skipped as same-kind, loop runs
  out, returns one session. Pinned by the control arm (`useSignalFeed.test.tsx:127-136`), which also
  asserts exactly one `list_signals` request.
- **No ordinary session**: returns `[EP…]` only; the board honestly shows emissions only. Correct by
  the same partition logic. **No arm covers this case** (the only all-one-kind arm is the ordinary
  side). Cosmetic gap; the code path is the same `continue` branch the control arm exercises.
- **Both the same session / colliding ids / duplicate fetch**: impossible by construction. A session
  key either starts with `EP` or it does not, one pick per kind, so two picks can never be equal and
  no code can appear in both sessions' summaries (the `LIKE 'EP…%'` and `LIKE '<digits>…%'` prefixes
  are disjoint). Refuted.
- **More than two sessions**: first of each kind wins, `break` at 2. Pinned by the two-EP-ahead arm
  (:109-125), which is also the arm that killed the surviving mutant B1-2.
- **False `EP` prefix on an ordinary key**: impossible for well-formed keys (`\d{6}` after the
  optional `EP` in `_SESSION_PREFIX_RE`, so ordinary keys start with a digit); a malformed
  non-matching key would classify as ordinary, which matches the old behaviour for the same input.
- **Empty-start requirement**: enforced by `afterEach` store reset (:86) with a comment naming why.

Two recorded observations, neither a finding:

1. **Stale-emission mixing.** The newest EP session can be days older than the newest ordinary one,
   so the LIVE board can now show today's signals beside a BIAS group from several days ago. This is
   exactly what §8.2 item 4 specified ("the newest EP session"), the card carries its own date
   stamp, and hiding old emissions would re-open the fix in the other direction. Design as ratified;
   noting it so the next session does not re-litigate.
2. **All-or-nothing load.** The two `list_signals` calls run under one `Promise.all` with no
   per-request catch (unlike the `get_signal` fan-out at :95), so a transient failure of either
   session's request empties the whole cold load until the next reconnect. Defensible as the honest
   choice: a partial load that silently drops the EP half would show a BIAS count of 0, which is the
   lie L2 exists to end. Pre-existing shape, doubled surface; not a defect.

### F-B2 — the rewrite kept every real guarantee, and the cap did not go anywhere

- **The cap is not dropped.** `RANGE_CARD_CAP` still lives at `useSignalRange.ts:25` and still caps
  the fan-out (:147-149); its behaviour is still pinned by `useSignalRange.test.tsx:137-156` (at-cap
  not truncated, one-past-cap truncated keeping the newest, fan-out capped). Only the banner's TEXT
  changed. The import left `SignalBoard.tsx` because the constant left the render; it stays in
  `SignalBoard.range.test.tsx:12` where the rewritten arm uses it in the negative assertion (:113).
- **The rewritten M5 arm kept the old arm's real guarantee** ("truncation is reported, never
  silent"): it still renders `truncated: true` and asserts the banner text is present, now with the
  rendered count, plus an untruncated control (:116-119). Nothing real was thrown away. Refuted.
- **The banner's "newest N" is arithmetically honest** even when emissions crowd the cap: the
  newest-120-overall set contains every lifecycle row newer than its cutoff, so the visible
  lifecycle rows are exactly the newest N lifecycle rows in range. Checked and refuted as a finding.
- One traced mutant on the new `shown` line is **equivalent, not a gap**:
  `biasOn ? signals.length : lifecycle.length` differs from the shipped `showBias ? …` only when
  `biasOn && bias.length === 0`, where the two expressions are numerically equal.

### F-B3 and F-B4 — "already correct" verified, and the arms would go red on regression

- **F-B3.** Every routing site reads the key, verified by reading: `SignalBoard.tsx:162` (meter),
  `:182` (badge), `:195` (levels), `:358-359` (the split), `IntelPage.tsx:69` (strip), and
  `parseSignalCard`'s `raw.episode_emission === true` (`signalCard.ts:74`). Regression to
  status-routing at any of those sites is caught: the `emission({ status: 'ACTIVE' })` arm asserts
  placement AND all three rendered treatments (`SignalBoard.bias.test.tsx:166-182`), the strip has
  its own arm (:184-192), and `episode_emission: 'yes'` pins the `=== true` (:194-200).
- **F-B4.** `product_scope`'s root fallback is exercised through the real repository with real rows
  in both instrument forms (`test_signals_product_scope.py:469-486`), asserting both session keys
  and both instruments come back under the unscoped read. Narrowing to the qualified contract makes
  the bare row unmatchable and the assert red. The TS predicate arms go red on an exact-match
  regression. The expected values are independent literals, not recomputed from the code
  (`"EP180626NY"` is a literal, so even an `EPISODE_CODE_PREFIX` drift goes red). The one thing the
  arms do NOT reach is finding F2 above.

### F-M2 — the identity move is safe tree-wide; the semantics are pinned through the production path

- **Grep beyond the diff, as instructed**: `fan_out` and `DeliveryLegError` across the whole tree
  (code, tests, docs). The composed deliver has exactly one consumer, `on_armed`, which catches
  bare `Exception` (`episode_emission.py:308`), and exactly one composition site, `main.py:3452`,
  already in pair form. No other `except` clause anywhere catches what `deliver` used to raise.
  Refuted as a break risk.
- The two identity arms pin `__cause__ is boom` (:789, :812), the ordering arm pins Telegram-first,
  the leg-isolation arm pins the later leg still running, and the two named-leg arms are driven
  through the real `EventBus` + service + repository, not a stub of the service. Production-path
  resolution per `pin-the-defect`: yes.
- **Both-legs-fail names only the first**: as documented ("the FIRST leg that failed"), pinned at
  :792-812. With F-M1 true, the WS leg's only real failures are frame-construction ones, so
  first-only is the right economy. Not a finding.
- The plain-single-callable case "logs honestly": implemented, UNPINNED. That is finding F1.

### F-M1 — the comment's factual claim is TRUE, verified against the code it cites

`broadcast_payload` (`websocket/server.py:1103-1120`) wraps its entire body, `json.dumps` included,
in `try/except Exception` with `logger.exception` and no re-raise, exactly as the comment at
`main.py:3432-3434` records, and the cited line range is accurate at this revision. What can still
raise in `_ws_deliver` is the frame construction ahead of the call (`payload["id"]`,
`fromisoformat`), which is what keeps the `ws` leg name reachable and is consistent with the
comment. One nuance, checked and dismissed: `except Exception` does not catch
`asyncio.CancelledError`, so a cancellation DOES propagate out of `broadcast_payload`. That is not
an outage, propagating cancellation is correct asyncio behaviour, and `fan_out`'s legs (also
`except Exception`) correctly decline to swallow it. The comment's claim holds for its subject.
The comment is 3 lines, inside the comment-budget cap. Refuted as a finding.

### M4 — clean deletion; the restore-promise question, answered as asked

- The `Bias` checkbox is gone: a grep for `bias` over `OverlayPopover.tsx` returns zero hits, and
  the pins gear case (:378-413) holds exactly the four toggles plus the size-mode Seg. The store
  keeps the key, its default and its hydration (`overlaySettings.ts:101-103`, `:165`, `:288`);
  `SignalBoard.tsx:393` is the sole writer and `:353` the reader. No orphan import (`Check` serves
  every other row). Refuted as a leftover risk.
- The new arm (`OverlayPopover.test.tsx:173-184`) asserts the count (4), the four names, and the
  Bias null. Traced against M4's four mutants: the two count-preserving ones (label typo, swap
  Reactions for Bias) fail the name loop and/or the null line, so the arm is a set check in fact
  and not only in name.
- **Is the promise strong enough?** Yes, as a recorded residual, and D469 already states the risk
  honestly ("nothing fails if L3 step 10 lands the draw without putting the checkbox back"). What
  carries it: step 10's own bolded text, the four-to-five arm edit a step 10 implementer meets as a
  failing count when they add any fifth toggle, and the §8.2 item 8 record. A mechanism that FORCED
  the restore would have to pin the absence of a reader in `overlays/pins.ts`, which is the
  tautological kind the plan rightly declines. The one cheap strengthening, if wanted at stage 6:
  the step 10 checklist in §5 already carries the restore; no code change needed. **And the store
  keeping a one-writer key is safe in the meantime**: the list reads and writes it, the chart
  ignores it, hydration fills legacy gears with `false`, and no `OVERLAY_DEFAULTS_REV` bump was
  made (verified: the bump rule's assertion in §8's mutation list is about keeping `cob`, and the
  rev sites were not touched by this fix set).

---

## Refuted, in one line each (do not re-open)

1. F-B1 breaks with no emission session → control arm `useSignalFeed.test.tsx:127-136`.
2. F-B1 duplicate/colliding fetch → impossible by kind partition, `useSignalFeed.ts:49-52`.
3. F-B1 breaks with no ordinary session → same partition logic returns `[EP…]`; arm absent (noted).
4. F-B2 silently dropped the 120 cap → cap intact `useSignalRange.ts:147-149`, pinned `useSignalRange.test.tsx:137-156`.
5. F-B2 rewrite lost "truncation is reported" → still asserted, `SignalBoard.range.test.tsx:108-119`.
6. F-B2 banner count dishonest under emission crowding → set arithmetic, above.
7. F-M2 identity move breaks a catcher elsewhere → tree-wide grep, sole consumer catches `Exception`.
8. F-M1 comment factually wrong → `server.py:1103-1120` read; swallow verified, line cite exact.
9. M4 leftover writer, reader, or orphan import → zero `bias` hits in the popover; store sites intact.
10. F-B3 "already correct" false → all six routing sites read the key (cites above).
11. F-B4 "already correct" false → real-repository arm returns both forms under one root scope.
12. `shown` reading `biasOn` instead of `showBias` → equivalent mutant, numerically identical.

## Open questions

1. **None blocking.** The one thing this review could not do at all is run anything; the 34/34
   mutant kill claim and the gate numbers rest on the caller's records plus my static traces, which
   found the two survivable mutants above (F1's default, F2's wiring), both outside the 34's specs
   rather than contradicting them.
2. Whether the all-EP (no ordinary session) case deserves its own arm is a taste call; the code is
   correct and the partition logic is shared with the tested branch.

## What I verified, and how

**Could not run anything** (dead Bash): no pytest, ruff, tsc, vitest, git, DB reads, mutation
driver. **Verified by reading**, per the CHECKED list in the status block, including everything
that came back clean. Every mutant-survival and mutant-kill claim above is an analytic trace
against the named arms, not an executed pass; the two survivors (F1, F2) were each re-traced
against every arm in their file before being reported, which is the self-refutation pass this
review owes. `pin-the-defect` was invoked and its anti-pattern list applied to every new arm:
no tautological assertion found (all expected values are independent literals), no
off-production-path resolution found (the Python arms drive the real bus, service and repository;
the hook arms drive the real hook and store), and the one known hand-transcribed fixture
(`SignalBoard.bias.test.tsx`'s wire shape) was already flagged in the stage 3 review and is
unchanged by this fix set.

**Out of scope, noticed anyway:** nothing. No peer files were read beyond the App.tsx wiring line,
which is shared infrastructure the F-B4 finding required.
