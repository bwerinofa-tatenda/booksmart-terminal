# Open implementation work: full inventory, 2026-08-15

**Provenance.** Produced by a dispatched `general-purpose` agent sweeping every sprint plan, spec and
register in the repo, assembled against HEAD `8e1fd8f`. Nothing was edited by it;
`tasks/book-persistence-plan.md` was read only. It is written out here under the rule that a subagent
report must reach a tracked file before it is acted on. **It was acted on before it was written out, in
the turn it arrived, and that is a lapse in the rule rather than a variation of it.** The order document
`docs/implementation-order-2026-08-15.md` is a summary of this, and a summary is not the artifact.

⚠️ **One claim in this report is refuted, and it is the most consequential one. Read the correction
below before acting on item C2 or on Q1's last paragraph.**

---

## ✅ Swept against the tree 2026-08-23, D375

**Q1 is superseded and both of the document's open items are closed.**

**This is a dated inventory, so its body is history and stays as written.** What is corrected here is
the one part an inventory is read for, which is the state it asserts: Q1 answers *"what is already
deployed?"* in the present tense, and it has been wrong since 2026-08-22. Nothing else in the
document is touched, and it is not a work list.

| Q1 claim, as written 2026-08-15 | measured 2026-08-23 |
| --- | --- |
| Alembic head on disk `0034_svi_composition_buy_pct.py` | `0038_refill_episodes.py`, through `0035` `0036` `0037` |
| Alembic head in the DB `0034` | `0038`, read from `alembic_version` |
| Deployed commit `7111821-dirty` | `74eb7e2f`, image built `2026-08-22T09:48:09Z` |
| Image built `2026-08-14T22:21:35Z` | superseded by the above |
| Code drift since the deploy: **zero** at `8e1fd8f` | meaningless as written, see below |

🔑 **The drift row is the one worth reading, and it is the same lesson this sweep keeps finding.**
"Zero drift" is a state claim pinned to `8e1fd8f`, and it decayed to false with the next commit
rather than at some later point when someone might have noticed. Every other row above carries its
own pin and survives as history because of it. Pin the revision and the sentence stops rotting.

**C2, the svi gate token, is CLOSED**, and this closes the correction block below rather than
merely dating it. That block ends by saying the remaining step "is not *write the code*, which is
now done, but *ship the image*". The image shipped. Measured from inside the running container
rather than from the tree, which is the whole point of the distinction it drew:
`docker compose exec booksmart grep -n svi_gate /app/src/booksmart/ai/prompt_builder.py` returns the
fill line, and `47e22aa` is an ancestor of the deployed commit. Two anchors in that block have also
drifted seven lines and are corrected in place: the fill is at `prompt_builder.py:308`, not `:301`.

**"The one red" is CLOSED, and it was fixed rather than expiring.** Q1 says
`scripts/test_migrations_timescale.ps1` hard-codes `'0022'` as head and therefore asserts the
opposite of the truth. `Assert-0022Applied` now opens with a comment recording that the head literal
was removed under A-D34 part 3, precisely because "it claimed to be THE HEAD, so it went stale the
moment the head moved past `0022` and said nothing while doing it". Every assertion is now scoped as
a fact about one revision's objects, `Assert-0022Reverted` runs only after an explicit
`downgrade 0021`, and the script is maintained through `0037`. It no longer gates
`tasks/book-persistence-plan.md` A3 steps 5 and 9.

⚠️ **One adjacent thing measured and deliberately NOT acted on**, so it does not read as covered:
the script carries no assertions for `0036` or `0038`. That is a coverage gap in someone else's
script rather than a stale claim in this document, and closing it is its own task.

---

## Correction to Q1 and Q4 item 1, measured 2026-08-15 after the report landed

The report states that the `{{svi_gate}}` token-*filling* half was removed by `6f5ce22` and that
`_build_skill_tokens` "builds an explicit dict containing `root`, `svi_bucket` and `aal_trigger` and no
`svi_gate` key". **That is false against the tree.** `src/booksmart/ai/prompt_builder.py:301` reads
`tokens["svi_gate"] = f"{load_svi_config(template).regime_pressure_threshold:g}"`.

The reason the report got it wrong is timing, not carelessness: `47e22aa`, "build the svi gate token
ahead of its prompt", landed at 2026-08-15 07:24:50 from the other session on this working tree, while
the sweep was running. The report is accurate as of `8e1fd8f`.

**The conclusion survives and its shape is sharper.** `git show 7111821:src/booksmart/ai/prompt_builder.py`
does not contain that line, so the **deployed image cannot fill the token** while the tree now can, and
`skills/specialists/svi.md:100` still carries the literal `regime_pressure_threshold = 0.13`. Writing
`{{svi_gate}}` into that bind-mounted file today still raises `ValueError unresolved skill token(s)` in
all three running containers, exactly as the report warns. What changes is the remaining step: it is not
"write the code", which is now done, but **"ship the image"**.

---

**Two live-tree facts that affect anything you sequence:**

1. A background agent was producing **rev 4 of `tasks/book-persistence-plan.md`** while this was written
   (ruling at `tasks/operator-rulings.md:110`). That document's contents were in flux.
2. `8e1fd8f test(recorder): pin the contract scope before it exists` adds only
   `tests/test_recorder_contract_scope.py`, test-only. That is the **red commit for the `capture.py`
   root-prefix scoping fix** (`operator-rulings.md:94`). *Since closed: the implementation landed at
   `26058d8`.*

---

# Part 1: the five questions, answered

## Q1. What is already deployed?

⛔ **SUPERSEDED 2026-08-23, D375. Every row below is true of 2026-08-15 and false of today.** The
current state is in the swept table at the head of this file. Read this section as the record of
what was deployed on the day, not as an answer to its own question.

**Everything. No deploy lag on any code path, and every written migration is applied.**

| Fact | Value | Source |
|---|---|---|
| Alembic head on disk | `0034_svi_composition_buy_pct.py`, single head, no branches | `alembic/versions/` |
| Alembic head in the DB | `0034` | `tasks/operator-rulings.md:108` |
| Migrations written but not applied | **none** | head on disk equals head in DB |
| Deployed commit | `7111821-dirty`, exit 0, five containers green | `tasks/operator-rulings.md:108` |
| Image built | 2026-08-14T22:21:35Z; containers created 22:22:10Z | `docs/implementation-order-2026-08-15.md` |
| Code drift since the deploy | **zero** at `8e1fd8f` | `git diff --name-only 7111821..HEAD -- src/ frontend/ alembic/ config/ skills/ services/` |

**Gates parked on "the image rebuild" that have now CLEARED:** the F16 migrations `0031`, `0032`, `0033`
(`docs/heatmap-architecture-decisions.md:1520-1522` recorded all three unapplied); migration `0034`;
`12c2939`, making a bare `PromptBuilder()` resolve a product's template from its profile instead of
`{product_id}-default.yaml`; D220 `wait_for_postgres` (`src/booksmart/core/database.py:133`, via
`e3700f6`); the T20 blocker fix (`b05eafc` plus `63370a2`).

✅ **C2 HAS SINCE CLEARED, 2026-08-22, and this heading is struck rather than softened.** The
outstanding half was the image and the image shipped in `74eb7e2f`; measurement at the head of this
file. Kept below as the record of what the gate was.

**~~The gate that has NOT cleared: C2, the svi gate token.~~** `docs/session-2026-08-14-open-items.md:1726-1727`
says the revert is safe after the image "because the code then resolves the profile's template and fills
the token itself". The second half is false: `12c2939` fixed template *resolution* only, and the
token-filling half was removed by `6f5ce22`, an ancestor of the deployed `7111821`.
**See the correction at the head of this file: the filling half returned to the tree at `47e22aa` on
2026-08-15, so the outstanding gate is the image, not the code.**

✅ **THE ONE RED IS CLOSED**, fixed under A-D34 part 3 rather than expired; measurement and the
reasoning at the head of this file. It no longer gates A3 steps 5 and 9. Kept as written:

**~~The one red.~~** `scripts/test_migrations_timescale.ps1` hard-codes `'0022'` as head at `:219` and `0021`
at `:240` against an alembic head of `0034`, and `:243` asserts `staging_mech_directives` and
`regime_transitions` are dropped when nothing after `0022` drops them, so the assertion now states the
opposite of the truth. pytest is green at 5,669 passed / 27 skipped (council gate 3), so this is one
isolated red, not a suite-wide STOP. It gates `tasks/book-persistence-plan.md` A3 steps 5 and 9.

## Q2. The chart gutter: who claims which pixels

**The ruling.** `docs/heatmap-architecture-decisions.md:1646` and `:1705` (F12b, revision 5): **Option F
is final and locked.** Budget at `:1662` and `:1728-1730`:

```
plot + time axis | volume profile 105 px | price axis 74 px | resting-size band 90 px | label gutter 110 px
```

**379 px** on the wide arm, **274 px** narrow, taken below `PROFILE_MIN_W = 1100`. F12c (`:1732`) rules
that the profile draws **one unsigned total per price bin**, never a buy/sell split, and notes that
`frontend/src/features/chart/overlays/vpProfile.ts:106-123` still computes both sides by design.

**No pixel conflict remains; the collision was reconciled 2026-08-13.**

| Document | Owns | Cite |
|---|---|---|
| `docs/heatmap-architecture-decisions.md` | The ruling. F12b sets the five band widths; F12c sets what the profile may draw | `:1646`, `:1662`, `:1705`, `:1732` |
| `docs/chart-gutter-redesign-plan.md` | The 105 px **slot**: position, width, collapse, the 379/274 boolean, and the `bands()` function owning every x boundary (GD1). Explicitly not the contents | §3.1 `:225-231`, §11 `:910` |
| `docs/vp-dp-sprint-plan.md` | The **contents** of the 105 px: delta 40 px left, volume 65 px right, value-area opacity, taller POC bar, three name tags | `:253-261` |
| `docs/heatmap-poc-plan.md` | **Nothing.** Records the gutter as an inherited constraint only | §3.4 `:1072-1077` |

The seam is `LevelsData.vpBand`: VP/DP's **V6** resolves it in `compose.ts`, the gutter plan's **GD2**
reads it as a single boolean.

**Ruled build order:** VP/DP **Phase A** (V1 to V6, in-plot, ships alone and is useful alone,
`vp-dp-sprint-plan.md:379`) then **gutter redesign** (G1 to G14) then VP/DP **Phase B** (V7 to V9,
`:542`). The heatmap is nowhere in that chain (`:605-613`, "the real dependency is the gutter redesign,
not the heatmap").

**Residual contradictions, none a pixel-budget conflict:**

1. `gutter-contention.html:796` still labels the chosen design "Build D" while `:589` says Option F is
   final.
2. `gutter-contention.html:1105-1173` still draws a two-tone buy/sell bar, which F12c supersedes.
3. The "before, only VAH and VAL were dashed" premise at ~~`heatmap-architecture-decisions.md:1658`~~
   **`:1682`** and ~~`:1672`~~ **`:1696`** is refuted by
   ~~`frontend/src/features/chart/overlays/levelsOverlay.ts:105`~~
   **`frontend/src/features/chart/engine/levelsOverlay.ts:105`** which passed an
   empty array, so every key level line was solid then. ⚠️ **That directory was FALSE ON ARRIVAL,
   not drift.** `git ls-tree 6aa2484` puts the file under `engine/` and there has never been an
   `overlays/` copy; the line number was exact.
   ~~`chart-gutter-redesign-plan.md:129`~~ **`:137`** §2.5 has the
   correction. ⚠️ **The premise is closed rather than open: G13 shipped on 2026-08-17 and the trio is
   dashed in production now** (`levelsOverlay.ts:96`, `const dash = l.va ? [4, 4] : []`).
4. **GD10, the POC filled chip.** ~~`:1715`~~ **`:1739`** and ~~`:1729`~~ **`:1753`** genuinely
   contradict each other on whether the
   filled treatment goes to the gutter chip or the band tag. ~~`chart-gutter-redesign-plan.md:385`~~
   **`:423`** §5.6
   resolves it by interpretation (band tag) and flags at ~~`:884`~~ **`:936`** that the other reading
   is one CSS rule. **Unresolved by ruling.**
5. F12b's two alternative resting-bar placements (~~`:706-718`~~ **`:730-742`**) are **RECORDED, not
   RULED**; the 90 px band is what to build.
6. ~~`vp-dp-sprint-plan.md:601` cites `ChartEngine.ts:47` for `GUT = 136`; the constant is at `:46`.~~
   **MOOT. The sentence is at `vp-dp-sprint-plan.md:691` now, and `GUT` no longer exists in
   `ChartEngine.ts` at all**: G4 replaced it with `bands()`, so the engine reads `b.chrome` at
   `ChartEngine.ts:919`. The off-by-one correction has nothing left to correct.
7. **G12 is DELETED** (tombstone ~~`chart-gutter-redesign-plan.md:767-788`~~ **`:817-838`**), so the
   gutter plan has **13** items, not 14. Do not size it off the G14 label.

⚠️ **Every LINE NUMBER struck above is DRIFT rather than a wrong citation, and each was confirmed
against the revision that wrote it rather than assumed. The one directory struck is the opposite
case and is labelled where it sits. Repointed and dated 2026-08-21 by D338.** At `6aa2484`,
this document's own last commit, `chart-gutter-redesign-plan.md:129` was §2.5's heading, `:385` was
§5.6's, `:767-788` was the G12 tombstone and `vp-dp-sprint-plan.md:601` carried the `GUT` sentence
word for word. All four landed exactly. The plans then grew: the gutter plan from 988 lines to 1,045
and `heatmap-architecture-decisions.md` by the 24 lines that move every anchor in items 3 and 4.
🔑 **So the anchors are pinned this time.** All of the above resolve against `0de3030` for the gutter
plan and against HEAD of 2026-08-21 for the other two; `git show <rev>:<file>` reads them back
whatever those documents do next. An unpinned line number in a register is a claim with a shelf life,
and this block is the worked example: six of them expired inside six days without one word of the
prose around them becoming wrong. Item 2's `gutter-contention.html:1105-1173` is the control. It is
still exact, because that artifact is a byte copy deliberately left unedited since `4d02114`.

## Q3. Items held ONLY by the implementation hold (row 95), now lifted

`tasks/operator-rulings.md:95` is superseded by `:109`, "THE IMPLEMENTATION HOLD IS LIFTED, 2026-08-15."
Five items were held by row 95 and nothing else:

| # | Item | Cite |
|---|---|---|
| 1 | Delete the **289,141 back-month rows**, scoping fixed first | `operator-rulings.md:93`, evidence `docs/heatmap-feasibility.md` §66.2 |
| 2 | Fix the **`capture.py` root-prefix scoping** | `operator-rulings.md:94`, `:97`, `:179-213`; root cause §66 |
| 3 | Give `scripts/probe_scale_ref.py` an `--output` path that flushes as it samples | `docs/heatmap-scaleref-probe-2026-08-14.md:78-80` |
| 4 | Give the probe containers a restart policy (`restart=no`) | `:81-83`. Wedges 28 to 31 were 9.5 h, 5.6 h and 2.5 h apart |
| 5 | Harden the `scale_ref` probe | `operator-rulings.md:101` item 3 |

**Not on this list:** `tasks/book-persistence-plan.md` was blocked by the hold **and** by its own re-gate
(`:1843-1846`). Gate 3 REJECTED rev 3 (5 blockers, 11 majors, 10 minors;
`docs/book-persistence-plan-council-3-review.md`). The operator then ruled at `:110` to split the plan.
Lifting the hold does not unblock it; rev 4 does.

## Q4. Finished but unapplied: diagnosed, written out, waiting on a decision

**Sixteen items.** Three closed 2026-08-15: rows 1, 2 and 6, all of them the mount-ordered work that
the rebuild released. They are struck through rather than deleted, because each was cited from
elsewhere and a reader arriving at the citation needs to find the outcome, not a gap.

| # | Item | Where the change is written | What decides it |
|---|---|---|---|
| 1 | ✅ ~~**C2, the svi gate revert.**~~ **DONE 2026-08-15**, and deliberately NOT as a revert: `7ba3a54`'s test half pinned GC at 0.13, which D245 has since moved to 0.145, so reverting would have restored a stale assertion. Re-applied by hand, red (`19b8955`) then mount (`cdc2d60`) | `docs/session-2026-08-14-open-items.md` §24; D246 | Nothing. The rebuild carried the token builder; measured live at GC 0.145, ES 0.065, NQ 0.075 |
| 2 | ✅ ~~**Delete `config/templates/es-default.yaml` and `nq-default.yaml`**~~ **DONE 2026-08-15.** `git rm` was not refused when re-tested. Landed split across `942d0b2` (the parallel session's wholesale staging) and `77099e1` (the glob count that keeps the suite green) | `docs/session-2026-08-14-open-items.md` §24; D246 | Nothing. `config/templates/` now holds exactly three files and `tests/test_svi.py` pins that count |
| 3 | **T24 Layer 1: exclusive gap bounds.** `BackfillOrchestrator._live_trades_present` (`src/booksmart/backfill/orchestrator.py:646-667`) asks `ts BETWEEN :start_ts AND :end_ts` over a gap whose endpoints are themselves trade rows, so every gap is discarded, including the 73.9% that hold nothing | `docs/t24-t5-diagnosis-2026-08-14.md:359-407`; red test `:408-513`, verified green out-of-tree `:514-534` | **Changes production data**: starts writing synthetic trade rows into `public.trades`. Two weighings at `:535-548` |
| 4 | **F6/D5 gateway selector**: drop the index reset, keep the transport-failure reset in `GatewaySelector.ReportStableSession()` | `docs/heatmap-architecture-decisions.md:252-258` | Bridge rebuild. Confirmed in production |
| 5 | **Heatmap D3**, fixed at `f528dd0`, not deployed | `docs/heatmap-feasibility.md:4090-4111` | Needs the ship |
| 6 | ✅ ~~**Row G: `gc-default.yaml` `bucket_volume` 500 to 400 plus `regime_pressure_threshold` 0.145**~~ **DONE 2026-08-15**, all four pins moved together: dataclass defaults, `gc-default.yaml`, the golden fixture and the calibration test. Red first at `3337dd9`. The ten tests it turned red were fixtures hardcoding 500, not the ladder: every seeded count reproduces unchanged | `docs/session-2026-08-14-open-items.md:447`; D245; `docs/market-dynamics-ledger.md` 2.13 | Nothing. Live in the GC container |
| 7 | **`scripts/docker_autoheal.ps1` `elapsedSeconds` key collision** (`:129` against `:347`), two-line fix | `docs/session-2026-08-14-open-items.md` | Operator |
| 8 | **`heap_census.py` `CensusResult` completeness flag** | `docs/docker-wedge-root-cause.md:375-389` | Operator |
| 9 | **Four Docker-wedge options** | `docs/docker-wedge-root-cause.md:191-211` | One decision picks among four |
| 10 | **Cap the live-bar reconnect backoff at about 5 s.** `LiveBarClient.cs:48` takes `ReconnectionPolicy` defaults of 1.0 and 60.0 | `docs/session-2026-08-14-open-items.md` | Bridge rebuild |
| 11 | **Emit `bars.feed_status` on an interval.** Only emission site is `src/booksmart/main.py:5846` | `docs/session-2026-08-14-open-items.md` | Operator |
| 12 | **Autoheal item 2's firing-behaviour change**, handed back after both options were refuted | `tasks/operator-rulings.md:107`; `tasks/todo.md:3686` | Operator decision |
| 13 | **Autoheal item 3**, blocked at the channel ACL | `tasks/operator-rulings.md:107` | Elevated shell |
| 14 | **Bar-staleness detector.** Ruled at `:102` to build it; the finding is that the thing ruled should not be built as specified. Root cause, controls and two alternatives written out | `tasks/operator-rulings.md:102` | Operator decision, stated in the row |
| 15 | **A6, TaskScheduler Operational log**, exit 5 | `tasks/todo.md:401`; `docs/autoheal-detection-latency.md:108-123` | Elevated shell |
| 16 | **Raise `.wslconfig` memory from 8 GB to 11 GB.** 98.2% utilised | `docs/session-2026-08-14-open-items.md:1789-1793` | Operator; requires a full Docker outage |
| 17 | **Rotate the iVolatility credential.** Valid vendor-side until rotated | D217; `docs/session-2026-08-14-open-items.md:440-443` | Vendor-side. Named urgent |
| 18 | **Remove the seven OIC keys from `.env.prod`** | same | Ruled deferred. *Since done in the file; see the order document §1.1* |
| 19 | **Row I: recorder loses tape on an unclean stop.** "No patch proposed on purpose" | `docs/session-2026-08-14-open-items.md:449` | Blocked on breaking `last_flush_ms` out per table first |

**Adjacent and biggest:** the **T19 comment correction** (`docs/t24-t5-diagnosis-2026-08-14.md:566-574`).
T19 is marked Done and its "159 of 160 chunks skipped" figure describes gaps that T24's defect discards,
not covered ranges. The fix is still correct; the comment at `orchestrator.py:391-394` is not. Not blocked.

## Q5. Items two documents both claim, or describe differently

**Twenty-two.**

**Namespace collisions:**

1. **U1 to U5.** `docs/ui-polish-sprint-2026-08-06.md` uses them for Phase 11 (shipped 2026-08-10/11).
   `docs/work-inventory-ui-2026-07-26.md` uses U1 to U18 for a sprint closed 2026-07-27. Different items,
   identical ids.
2. **D193 and D194 exist twice with different content**, because `docs/tape-svi-sprint-2026-08-06.md` was
   a second allocator. Known and deliberately unfixed. **The next free number is D243** (highest
   allocated is D242 at `docs/work-inventory.md:285`).
3. **`AGENTS.md` says `docs/work-inventory-ui-2026-07-26.md` uses the Snn namespace. It does not.** It
   uses U1 to U18, Q1/Q2 and D-U1 to D-U23. Snn is `docs/bug-register-2026-07-24.md`'s namespace.

**Documents contradicting themselves:**

4. `docs/ui-polish-sprint-2026-08-06.md:12` "Nothing here is implemented" against
   `docs/work-inventory.md:880-884`, which records all five shipped. Only U1 self-corrects, at `:35`.
5. `docs/ddia-alignment-sprint-2026-08-09.md:8` against its own `:45` and six of eleven shipped;
   `:461-465` still carries the pre-shipment gate.
6. `docs/value-area-trigger-spec.md:6` against step 1 being built at
   `src/booksmart/signals/construction.py:703` and `:709`.
7. `docs/work-inventory.md:490-538` PENDING DEPLOY and its red stop against `:280` (D237) and `:847`, and
   against the actual 0034 deploy.
8. `docs/work-inventory.md:886-894` "Until this is answered #151 cannot start, T1 stays open, and T5
   through T11 stay blocked" against `:900` (#151 SHIPPED, .NET prerequisite dissolved, 189 of 189 pass)
   and `:722` (T1 ANSWERED).
9. **Nine further self-contradicting rows** inside `docs/work-inventory.md`: staging `instrument`,
   `daily_bars`, the GCV6 purge, "alembic tops out at 0022", #145 leg 1, #129, #144, Infra option C, Mech
   retirement, and a row marked REOPENED sitting inside the Closed section.

**Two documents disagreeing about state:**

10. **Drawing tools.** `docs/work-inventory.md:651` says not-started and un-specced, and `:2163-2187`
    says spec-drafted and blocked on a ruling. Both refuted: `docs/chart-drawing-tools-spec.md:3` reads
    "RULED 2026-07-27, build to this document", the build table `:244-252` gives commits for all seven
    steps (`c6a3392`, `53ae947`, `1705954`, `c6db1d5`, `7512c52`, `7c2e293`, `7086701`), and the files
    exist with tests. **Consequence: `docs/work-inventory.md:653` makes Phase 7 EMPTY.**
11. **S22, watchdog dead-man switch.** `docs/work-inventory.md:2380-2382` treats it as permanently
    latched; `docs/bug-register-2026-07-24.md:844` says RESOLVED 2026-07-25, not a watchdog defect.
12. **Symbol-agnostic sprint.** `docs/symbol-agnostic-implementation-plan.md:3` "PROPOSED ... No
    implementation yet" against `docs/product-config-model-design.md:3` "IMPLEMENTED". The tree confirms
    the second: `src/booksmart/products/{base,gc,es,nq,registry,templates,profiles,cme_holidays}.py`.
13. **Trade journal.** `docs/trade-journal-pipeline-plan.md:3` "Status: PLAN. Nothing built." against its
    own `:100-106`, against `6e58137 feat(journal): ingest MT5 trade history into Postgres` with
    `src/booksmart/journal/` (11 modules) and `alembic/versions/0029_trade_journal.py`, and against
    `tasks/todo.md:14-330` where every box is checked. The memory index entry is also stale.
14. **T20 blocker fix.** `tasks/t20-blocker-fix-unapplied.md:5` "Nothing here has been applied" against
    `b05eafc` and `63370a2`.
15. **Specialist live workflow.** `docs/specialist-live-workflow-plan.md:5` against the implementation at
    `src/booksmart/ai/orchestrator.py:409`, `:728`, `:835-848`, `:3202` and `main.py:446, 504, 538, 582,
    813`.
16. **Specialist own payload keys.** `docs/specialist-own-payload-keys-plan.md:3` "ready for
    implementation" against `registry.py:265` (`OWN_PAYLOAD_KEYS`), invariants `:355-361`, wiring
    `runtime.py:53, 635, 643, 701`, and both prompt swaps applied.
17. A prompt drift inside that pair: `skills/specialists/liquidity.md:329` names
    `heatmap_targets_ranked`, which the plan text at `:244` does not list.

**Coverage gaps:**

18. **T20 to T26 exist only in `docs/work-inventory.md:847-855`.** `docs/tape-svi-sprint-2026-08-06.md`,
    which owns the T namespace, omits them.
19. **`docs/work-inventory.md:478-488`, the EXECUTION ORDER, is stale in four places**: the T14 gate is
    discharged; A2 is CLOSED INEFFECTIVE, not "ungated and can start now"; A3 is killed; the .NET
    paragraph has dissolved. Its Phase 12 partition is wrong too: #152 to Phase 4 is refuted
    (`ddia-alignment-sprint-2026-08-09.md:484` reads "Unconditional"), #153 to Phase 10 is struck through
    at `:902`, and #154 is missing entirely.
20. **`tasks/todo.md` duplicates two blocks verbatim**: U1 findings F1/F2 at `:2662-2727` and again at
    `:2731-2796`, neither with an Outcome section; and #150 to #153 at `:497-704` and `:2040-2465`.

**The frontend v2 closure, a record defect in its own right:**

21. `docs/frontend-v2-sprint-plan.md:3` still reads "Status: LOCKED, approved by operator 2026-07-06.
    Ready to build on operator go-ahead." Its 704 lines contain **no mention of a 2026-08-07 closure**,
    and `:434` carries a struck-through amendment dated **2026-08-11**, four days after the claimed
    closure. The only closure citations are secondary. **There is no Dnnn row and no
    `tasks/operator-rulings.md` entry.** The closure is real and frontend v2 is **not** reported as
    queued work, but it is recorded nowhere primary, which violates this repo's own ruling-durability
    rule. Two caveats survive it: the plan names `frontend-v2-mockup.html` as the binding appearance
    authority, and the state file carries operator flags inside its log.
22. **Three documents block on the same two unset env flags** and none cross-references the others:
    `docs/signal-lab-research-sprint.md:731` (R6) and `docs/value-area-trigger-spec.md:241-247` both need
    `AI_VALUE_REJECT_ENABLED` on ES and NQ; `docs/mech-sprint-implementation-plan.md:604-626` needs
    `AI_MECH_DIMENSIONS_ENABLED` and `AI_MECH_CANDIDATE_ENABLED`.

---

# Part 2: the inventory

Format per item: what it does, state with a cite, what blocks it, what it touches, and whether it reaches
the live path or production data.

## 2.1 `tasks/operator-rulings.md`, the control document

- **Row 93.** Delete the 289,141 back-month rows. **State:** accepted, not done. **Blocked on:** row 94
  landing first. **Production data: YES**, it is a deletion.
- **Row 94.** Fix `capture.py` root-prefix scoping. **State:** red test at `8e1fd8f`; *implementation
  since landed at `26058d8`*. **Live path: YES.**
- **Row 97.** Roll-window scope ruling. **State:** ruling applied to the record, code unwritten per the
  no-autonomous-fixes rule. *Since built with row 94.*
- **Rows 98 to 100.** B5 (roll every tier from tier 0), B7 (`cmd.DelayMs` on C1), and the re-gate being a
  two-model council. **State:** ruled 2026-08-14, awaiting rev 2. **Touches:** the persistence plan then
  `services/rithmic-bridge/`. **Live path: YES** once built.
- **Row 101 item 1.** Part 2a proven, **2b waits on a live market window**.
- **Row 101 item 3.** Harden the `scale_ref` probe. Released by `:109`. **Live path: no.**
- **Row 102.** Bar-staleness detector. Ruled to build; the analysis concludes the thing ruled should not
  be built as specified. **Blocked on:** an operator decision, stated in the row. **Live path: YES.**
- **Row 107 items 2 and 3.** Autoheal firing-behaviour change and the channel-ACL line. **Blocked on:** a
  decision and an elevated shell. **Live path: no**, ops tooling.
- **Row 110.** Split the persistence plan so the settled half ships. **Blocked on:** rev 4.
- **Row 112.** Produce a recommended order across all sprint plans. **State:**
  `docs/implementation-order-2026-08-15.md`. *Since filled in.*

## 2.2 `tasks/book-persistence-plan.md`

Read only; being rewritten as rev 4.

- **The settled half, part A, the column store.** Rev 3 REJECTED by gate 3; the operator ruled the
  settled half ships. **Blocked on:** rev 4. **Touches:** `alembic/versions/`, `src/booksmart/recorder/`,
  the Timescale schema. **Production data: YES**, A3 is a schema migration against the live volume with
  an irreversible downgrade path.
- **A3 steps 5 and 9 specifically.** Blocked additionally on the migration-harness ruling, because the
  harness is what would catch a bad migration.
- **The contested half, part C, the bridge reseed lever.** Takes a fourth pass. **Blocked on:** rev 4 plus
  the two-model council re-gate. **Live path: YES**, it commands the bridge.

## 2.3 `docs/implementation-order-2026-08-15.md`

- **D-A. Make the migration harness revision-agnostic.** Compute head from `alembic heads` rather than a
  literal; keep head-minus-one idempotence with generic assertions; give the 0021 to 0022 boundary its
  own explicit block. **Blocked on:** an operator ruling, because a pre-existing red is a STOP condition.
  **Touches:** `scripts/test_migrations_timescale.ps1:219, 240, 243, 348-356`. **Live path: no.**

## 2.4 `docs/chart-gutter-redesign-plan.md`, 13 items, G12 deleted

All thirteen are **not started**, all frontend, **none** changing the live emission path or production
data. They touch `frontend/src/features/chart/`.

- **G1** band geometry module, the `bands()` function owning every x boundary (`:550`).
- **G2** tick-legal price ladder (`:569`). Carries an unverified claim, that `yLabels` and `GRID_STEPS`
  have no callers beyond `ChartEngine.ts:399` and `:871`; grep before deleting (`:904`).
- **G3** plumb the tick size to the engine (`:601`).
- **G4** replace `GUT` with the band layout inside the engine (`:627`). `ChartEngine.ts:46` holds
  `GUT = 136`, not `:47`.
- **G5** price-axis band (`:646`). **G6** resting-size band (`:656`). **G7** remove the RESTING chips
  (`:686`).
- **G8** label band restyle (`:700`). Open: GD8 keeps the price on the chip as a deliberate departure,
  one span to remove if overruled (`:885`).
- **G9** retire the DOM last-price chip and the exclusion band (`:712`).
- **G10** regenerate the golden fixture (`:726`). §2.11 records that this deliberately breaks the golden
  gate.
- **G11** re-centre the control row (`:745`).
- **G13** dash VAH, POC and VAL and give them a dedicated field (`:791`). Unverified: whether
  `overlays/draw.test.ts` already asserts on `setLineDash` (`:902`).
- **G14** full-gate close (`:812`).
- **G12 is DELETED** (`:767-788`); `profileBand.ts` belongs entirely to the VP/DP sprint.

**Six open items the plan carries and does not decide** (`:879-888`): F12b's two alternative resting-bar
placements; GD10's POC filled chip; GD8's price on the chip; GC's 5x ladder jump, where the tick filter
drops 0.25 on GC so the step goes 0.10 then 0.5 with nothing between and nothing in the ruling covers an
intermediate value; GD6's lack of hysteresis at 1100 px; and widths below about 500 px, where there is no
ruling, no third arm, and the engine simply bails. **Five things not specified and it matters**
(`:890-896`), and **five unverified claims listed so they are not read as measured** (`:898-904`).

## 2.5 `docs/vp-dp-sprint-plan.md`, V1 to V9; VD1 to VD14 are decisions

**Phase A** (`:379`), ships alone and is useful alone:

- **V1.** Live `VOLUME_PROFILE` frame carries `price_buckets` (`:383`). **Touches:**
  `indicators/volume_profile/tracker.py` (`get_state`, `:216-274`), `websocket/serializers.py`
  (`serialize_volume_profile_state`, `:700-733`). Changes what the WebSocket emits, not what the signal
  path decides. Not started.
- **V2.** `computeClientVp` returns per-bin volume and delta (`:412`). Frontend. Not started.
- **V3.** `VpLive` carries bins, and hydrate stops discarding them (`:430`). Not started.
- **V4.** Three settings in the existing gear (`:446`). Not started.
- **V5.** The band layout function, pure and tested (`:479`). Not started.
- **V6.** Compose the band spec and draw it (`:515`). **This is the `LevelsData.vpBand` seam GD2 reads.**
  Not started.

**Phase B** (`:542`), blocked on the gutter redesign:

- **V7.** Adopt the 105 px gutter slot (`:544`). Blocked on G1 to G14.
- **V8.** Extend the three level lines across the band (`:552`). Blocked on V7.
- **V9.** VAH, POC and VAL tags inside the band (`:560`). Blocked on V7.

**Also open:** §4.4 where greyscale puts the sign of a signed quantity (`:267`), §4.5 F12b's two recorded
placements (`:294`), §4.6 what the narrow form draws (`:304`), §5.3 filling the SESSION gap (`:330`), and
§9 risks with escalation points (`:653`). §8 (`:637`) puts the volume-profile restart truncation
explicitly out of scope, which is the C2 defect filed at `docs/work-inventory.md:1434-1459`.

## 2.6 `docs/heatmap-poc-plan.md`

**NOT approved and NOT started** (`:55`). Rev 1 and rev 2 were both REJECTed; **rev 3 has not itself been
reviewed by anyone**. The rev-2 gates are on disk: `docs/heatmap-poc-plan-council-2-review.md:22`
**REJECT** with 20 findings, and `docs/heatmap-poc-plan-gate-design-completeness.md:14` **READY WITH
GAPS**, both against `fcf315f`. **Blocked on:** a rev-3 gate, and on **F12**, which is the operator's.
**Touches:** `src/booksmart/`, `frontend/src/features/chart/`, `services/rithmic-bridge/`, potentially
`alembic/versions/`. §1 `:107` is titled "Blocking ambiguities and operator decisions (read first)"; §5
`:1697` is risks and escalation.

## 2.7 `docs/heatmap-architecture-decisions.md`, the F series

**Three RECORDED but NOT RULED, and other plans block on them:**

- **F12.** Where the heatmap lives relative to the chart. **STILL DEFERRED, the operator's to rule**
  (`:505`, `:507`). `docs/heatmap-feasibility.md:6142` forbids the naive background-of-the-main-chart
  reading and notes a third configuration via `ChartEngine.ts:307 registerOverlay`. **Live path: no.**
- **F14.** Conditional MBO subscription. **NOT RULED** (`:557`). MBO is subscribed unconditionally today
  at `src/booksmart/feeds/nats_feed.py:341` and `:779`. **Live path: YES.**
- **F15.** Frame capture cadence. **NOT RULED** (`:630`). Decided by whether
  `indicators/liquidity/heatmap.py:167`'s 100 ms `_frames` capture stays contiguous under NQ load, which
  **has not been measured**. **Live path: YES.**

**Ruled but carrying open sub-items:**

- **F2a.** Failover order za, sg, ie, nyc confirmed (`:88`, `:90`); RTTs still to be re-measured against
  `/proc/net/tcp6`, "cheap, not yet done" (`:103-105`).
- **F2b.** Premise withdrawn, keep the four-entry list (`:109`); viability of entries 2 to 4 unmeasured.
- **F3.** RULED MBP-first (`:1142`). **Its ship gate has 4 items** (`:1167-1180`) and a prereq table
  (`:1200-1207`): the integrity contract is DELIVERED (`:1207`), **the empty-snapshot filter is still
  OPEN as D1** (`:1205`), and **`order_count` provenance is NEW/OPEN as D2/D3** (`:1206`).
- **F7.** RULED WebGL2 (`:294`). **The single-canvas rule is still unconfirmed** (`:340-341`, `:604-606`).
- **F8.** RULED server-side aggregation plus binary frames (`:348`); the "Caddy blocks it" blocker was
  withdrawn because `deploy/Caddyfile:70-77` already routes the three WebSocket paths to `:8765`.
  **Unconfirmed: `encode zstd gzip` against an upgraded WebSocket** (`:376-380`).
- **F9.** RULED custom binary frames (`:384`). **§9's 5-byte record layout is broken**, since
  `Uint16Array` needs an even byte offset; adopt separate numeric planes (`:392-402`). Design defect,
  unfixed in the document.
- **F10.** RULED coalesce-to-newest backpressure (`:427`). **The mechanism is new work:**
  `ConnectionManager.ts:158-162` dispatches every frame today. Operator ruled bubbles stay out (`:469`).
- **F16.** RULED, five states (`:831`), with an amendment carrying the implication mapping table
  (`:1469-1475`) and an ordering reversal (`:1759`). Tasks A and B built (`efab316`, `f8d74e0`), C the
  same day; migration 0033 persists `near_max_ticks`; later fixes `c90ecfd` and `d9b2fdc`. **Open:
  unmeasured consequences**, fewer BREAKOUT and R7 (`:1819-1822`) and leans living longer (`:1854`).
  **Live path: YES**, this is a signal-classification change already in production.
- **F6 / defect D5.** Confirmed in production; finished-but-unapplied fix at `:252-258`.

**Constraints, not forks:** C1 (`:672`), C2 (`:679`, the profile extends `overlays/vpProfile.ts`), C3
(`:686`, two independent greyscale toggles).

## 2.8 `docs/heatmap-feasibility.md`

- **Defect register §39** (`:4080`, table `:4090-4097`), and `:4099-4111` states **nothing in the register
  has reached production**. Six defects: **D1** empty `SNAPSHOT_IMAGE` discarded
  (`feeds/nats_feed.py:1164`, `recorder/capture.py:351`), instrumented at `6e5a747`, fix still open;
  **D2** `order_count` fabricated as 1 (`core/order_book.py:240`), live; **D3** fixed at `f528dd0`, not
  deployed; **D4** global drop accounting (`BridgeMetrics.cs:67`); **D5** gateway selector, live; **D6**
  recorder truncates MBP frames to ten levels (`capture.py:356-357`), latent. **D1, D2, D4 and D6 all
  affect what is recorded or measured.**
- **§65 `:6500`. The book is never persisted.** `OrderBook()` is constructed only at `main.py:1900`;
  `get_snapshot()` (`core/order_book.py:323`) has **no caller**; the `mbp_snapshots` writer at
  `capture.py:396-398` is gated by `config.py:532 recorder_mbp_enabled: bool = False`; production holds
  2,045 rows, all dated 2026-07-08. Same fact as bug-register S34, and it **directly blocks B01** and
  `first_seen_at`.
- **§67 `:6777`.** `scale_ref` across the RTH open **does not reproduce §60's 5.8x** (max 2.14x NQ, 1.95x
  GC). Unresolved.
- **§68.1.** Flagged *not measured and it matters*: **the compression ratio on a packed `bytea`**.
- **§68.3.** `RECORDER_ENABLED` is absent from `.env.prod` and `config.py:526` defaults it True. Latent.
- **§13 `:390-408`.** Seven open risks: MBO entitlement, how many price levels to render, whether the
  single-canvas rule holds, disk and memory cost, which products get it, F12, F14.

## 2.9 `docs/bug-register-2026-07-24.md`, the S series

- **S05** MED. Single-owner news writer. The `news_items` writer landed (`7d501e4`, `19562e5`). **Still
  open:** `KIND_HEADLINE` has no writer anywhere, and **Phase 2 is not started**, because no profile is
  `news: off` so nothing reads the table (`:768`). **Live path: YES**, S05's single owner is named as the
  cure for S27's polling topology (`:849`).
- **S08** LOW. `level_reactions.signal_id` is NULL in 100% of 4,567 rows (`:771`). **Production data:
  YES**, it is a write defect.
- **S12** follow-up. The `instrument` column landed; **a NOT NULL follow-up stays queued under Phase 6**
  (`:775`). **Production data: YES**, a constraint on live tables.
- **S17** MED. Boot-transient history-plant contention (`:780`). ⚠ The row carries its own correction: do
  **not** simply flip `RITHMIC_HISTORY_SINGLE_OWNER=true`; confirm the concurrent HISTORY_PLANT session
  budget with Rithmic first. **Blocked on:** a vendor answer. **Live path: YES.**
- **S25** MED, OPEN. Bridge live-bar crash-looped 16 times on restart (`:847`); corroborates S17.
- **S27.** Resolved (`a9b8791`, then `38c852a`) but `:849` says it is still mitigation and not cure: three
  processes independently polling one rate-limited endpoint is the wrong topology, and S05's single owner
  is the fix. So S27 re-enters through S05.
- **S33** MED. Seven tables show no rows after restart; **needs a warm-session re-check** (`:860`).
- **S34** HIGH. Order-book depth recording is OFF; `mbp_snapshots` holds 2,045 rows from one 46-minute
  window on 2026-07-08, GC only (`:861`). **Directly blocks B01 and `first_seen_at`.** **Touches:**
  `.env.prod`, `config.py:532`, `recorder/capture.py`. **Production data: YES**, it starts writing a
  high-volume table.
- **S37** LOW. `volume_profile_snapshots` holds only 30 rows for all time (`:864`).
- **Phase map** at `:15-17`: Phase 4 is S22/S24/S27 (all resolved) plus **S05 Phase 2, S25, S17**; Phase 6
  is **S12 NOT NULL**; Phase 7 is B13, B09, B10/B11; Phase 8 is **S34**; not scheduled are S33 and S37.

## 2.10 `docs/work-inventory.md` phases and the T/A/B series

- **Phase 3 = M1, the starved mechanical verdict** (`:605`). Marked highest-value work on the list; B22
  folded in via D53; M1 is the only route. **Blocked on:** mechanical rows existing, which needs the mech
  env flags on. **Live path: YES.**
- **Phase 4** (`:607-610`). S22, S24 and S27 are resolved, so what remains is **S05 Phase 2, S25 and S17**.
- **Phase 5, mech switch.** Code half CLOSED 2026-08-05 (`:612-632`). ⚠ What is NOT closed is the
  measurement: a live LLM-versus-mechanical parity reading that has never been taken because nothing from
  the sprint has ever run. **Blocked on:** the mech env flags plus a live window. **Live path: YES.**
- **Phase 6** (`:634-636`): staging `instrument` (S12 NOT NULL), VP restart-safety, `first_seen_at`.
  `first_seen_at` is blocked by S34.
- **Phase 7** (`:653`): "drawing tools (spec first), and nothing else". **EMPTY**, see Q5 item 10.
- **T-series still open**: **T7** recalibrate `bucket_volume` to received volume (currently 0.43% of
  exchange ADV); **T9** re-derive `regime_pressure_threshold` (0.13 sits beyond p95); **T5** seed yield
  lands under the warm-up gate (ES got 5 buckets from 20,379 replayed trades); **T6** two seeds returned
  0 trades outright; **T10** `signed_pressure_long` is a weak statistic (sd 0.024 to 0.028); **T11** the
  warm-up gate discards the tracker's graduated availability; **T18** COB regime warm-up needs 3,000 book
  frames (`indicators/liquidity/dynamics.py:412`); **T13** `CADDY_DOMAIN` in `.env.example` and not in
  `.env.prod`; **T16** ES/NQ per-specialist degrade detail. **T14** needs rulings on D1, D2 and D3;
  **T2**, **T4** and **T15** are open diagnoses. **T5, T7, T9 and T11 all change live thresholds.**
- **A2** is CLOSED INEFFECTIVE and **A3** is killed, against `:478-488`.

## 2.11 `docs/t24-t5-diagnosis-2026-08-14.md`

`:3` diagnosis only, nothing patched. `:9` COMPLETE, all five hypotheses settled. `:636-640` surfaced,
not patched, per the no-autonomous-fix rule. No blocked probes.

- **Layer 1** (`:359-407`): the exclusive-bounds fix. Q4 item 3. **Production data: YES.**
- **Layer 2, the rest of D231** (`:549-564`): contiguity test at 5-minute tolerance, closures excluded
  through `market_hours`, front month only, filling only missing sub-ranges; covers the 63 of 241 gaps
  that genuinely hold rows, including a 17.6 h ES gap holding 3,291. **Not written.** The document
  recommends deleting the pre-fetch check outright rather than making it cleverer. **Production data: YES.**
- **T19's comment footnote** (`:566-574`). Q4. Not blocked.
- **T5 must be re-measured after T24 ships** (`:578-632`). T5's filed claim is an **artifact of T24** and
  is refuted on a repaired tape (18 of 18 nights pass); but `warm_up_buckets = 20` is unreachable on ES by
  construction (supply/demand ratio 0.78) and **NQ never clears it at all, peaking at 17**. Two open
  calibration questions at `:606-614`. NQ's all-day figure is confounded by T22 and needs a clean start.
  **Touches:** `indicators/svi/config.py`, `backfill/seeder.py:266`, `config/templates/*.yaml`.
  **Live path: YES**, `warm_up_buckets` gates the live SVI dimension.

## 2.12 `docs/live-bar-coverage-2026-08-14.md`

`:3` measured, chronic, root cause NOT established, nothing changed. Coverage runs **0.0% to 90.7%**
(`:37-58`). Explicitly not a newly discovered signal-path defect (`:130-133`); blast radius bounded to the
ATR fallback stop (`:135-139`). Heal bars are deliberately excluded via `main.py:2068-2072`.

- **Question 1, root cause of the stalls** (`:146-148`). ES and GC track within half a point on every
  overlapping day, so the cause is upstream and shared: bridge, NATS, or the single HISTORY_PLANT
  session. **Untested.** **Blocked on:** chasing the `rithmic.heartbeat_unanswered` lead.
- **Question 2, how often is ATR actually `None` in production, and how often does that leave a slot with
  no stop** (`:149-152`). Named **the highest-leverage open question**. **Not measured, not blocked.**
- **Question 3, is 70 to 90% live coverage acceptable** (`:153-155`). **An operator judgement, unmade.**

## 2.13 `docs/signal-lab-research-sprint.md`

All rulings taken 2026-07-30; decision log L1 to L12 (`:742-752`).

- **R6.** Enable `AI_VALUE_REJECT_ENABLED` on ES and NQ (`:731`). **Not started, execution
  operator-timed.** Env only, not code. **Live path: YES**, it admits a new recipe arm into the live menu.
- **R9(b).** Exploratory 1m k3m6 on ES/NQ only (`:734`). **Blocked on:** Q8(b)'s context-ATR producer
  existing, and it must subsume `ai/orchestrator.py:3697` rather than sit beside it. **Live path: YES.**
- **R8.** Caps on trial (`:733`). **Deliberately frozen.** Blocked on a supported value of k existing;
  there is none.
- **WP1-b.** A day's LLM cost is not answerable from what is instrumented (`:85-86`). Blocked on per-call
  cost accounting that does not exist.

## 2.14 `docs/value-area-trigger-spec.md`

Header `:6` is stale; step 1 is built (`signals/construction.py:703`, `:709`, `_VALUE_EXCURSION_FADE` at
`:46`, wiring `:899-900`). Q1 to Q8 all CLOSED.

- **A1 to A7 acceptance criteria** (`:241-247`). **Not met, not measured.** **Blocked on:** live fire
  data, which cannot accumulate while `AI_VALUE_REJECT_ENABLED` is unset on ES/NQ.
- **§2.2 two-conditioner sweep** (`:117-126`). **Not run.** Blocked on the harness plus the same data.
- **§7.4 parameter ruling** (`:327-365`). No value of k, m or the unit has been ruled. Blocked on the
  sweep. **Live path: YES once ruled.**
- **§5 rollout steps 2 to 4** (`:266-272`). **Not started.** Blocked on the acceptance criteria.
  **Live path: YES**, these are what take it out of shadow.
- Settled: §3.2 stop and target stand for v1.

## 2.15 `docs/mech-sprint-implementation-plan.md`

LOCKED (`:3`); `:162` OPEN and lower priority than it first appeared. Sequencing (`:604-620`): Phase 0a
DONE, 0b DONE, 1 DONE, 2 BUILT, 3 BUILT, 4a DONE, 4b DONE, 5 DONE.

- **Phase 6, PARTIAL** (`6172343`). The veto is retired, the LLM code is not deleted, the env half is
  operator-timed. **Live path: YES**, it is the live-loop gate.
- **Phase 7, BLOCKED.** Blocked on mechanical rows existing, which cannot accumulate until Phase 6's flags
  are on. **Live path: YES.**
- **`:622-626` "Nothing above is running."** ⚠ **This row's stated reason is stale**: it names an image
  dating from 2026-07-31 as the gate. The rebuild happened 2026-08-14. **What actually remains is the two
  env flags.** **Live path: YES**, this is the entire mechanization path into live emission.

## 2.16 Specialist and brief plans

- **`docs/specialist-live-workflow-plan.md`.** Implemented. Open: **the two named test files do not
  exist** (`:415`, `:431`); coverage exists under other names. **Acceptance criteria `:510-526` are not
  recorded as met anywhere**, blocked on someone running them against the deployed image.
- **`docs/specialist-own-payload-keys-plan.md`.** Implemented. Open: **cache-thrash measurement**
  (`:186-192`), blocked on nothing but running a query against production `system_metrics`; and **deliver
  the options UOA plus calendar payload** (`:68-72`, `:293`), not started, not blocked. **Live path:
  YES**, it changes the options specialist's prompt input.
- **`docs/daily-brief-architecture.md:3`** spec ready for implementation. **Not started, not blocked**, and
  it is independent of the specialists so it can ship first. **Live path: YES**, it is a delivery path.
- **`tasks/todo.md:1714`** deliver `flow_analyst` curves, then un-guard `flow_analyst.md`. Blocked on
  flow_analyst going live; `_FLOW_LEGS` is down to svi and cumulative_delta.
- **`tasks/todo.md:1716`** repr to clean render across all 8 specialists. Not started, not blocked.

## 2.17 `docs/trade-journal-pipeline-plan.md`

Header stale. Nine open items:

1. **Phase 0 pre-approval email** (`:335-338`). Blocked on the operator sending it.
2. **Path A report parser** (`:264-276`). Never built. Blocked on one real exported MT5 report.
3. **Phase 2 done-when** (`:359-362`). Cannot be met as written. Same missing export.
4. **`InpLookbackDays` default 365 must be set at attach time** (`:364-375`). Operator action.
5. **`source` column** (`:317`). Not built, not blocked.
6. **Phase 3 reconcile done-when** (`:377-381`). Blocked on Phase 2.
7. **Phase 4 context join** (`:383-402`). **DEFERRED** by the plan itself.
8. **Account number still missing** (`:423-424`). Blocked on the operator supplying it.
9. **The plan file itself is untracked** (`:9-13`, `:420-421`). Not blocked. Touches `.gitignore`.

**None of the nine changes the live emission path.**

## 2.18 `docs/es-calibration-plan.md` and `docs/nq-calibration-plan.md`

Both `:3` DRAFT, seed values for the observe soak. Confirmed from the tree:
`config/templates/nq-draft.yaml:6` and `es-draft.yaml:6` both read `status: draft, calibrated: null`,
against `gc-default.yaml:6` `status: production, calibrated: 2026-06-04`.

1. **§8 observe-soak harness, six measurements** (`nq:292-306`, `es:308-322`). **Not run.** Blocked on a
   soak window plus operator time.
2. **Acceptance to `status: calibrated`** (`nq:306`, `es:322`). Outstanding, proven by the two template
   lines. Blocked on item 1. **Live path: YES**, every seed flagged live is a live threshold.
3. **Open risks:** nq `:470-486` (13 items), es `:488-501` (11 items).

**Cross-cutting:** ✅ resolved 2026-08-15. `nq-default.yaml` and `es-default.yaml` carried the same
draft meta at `:12`; the code half shipped in `12c2939` and both files are now deleted (Q4 item 2), so
the draft meta exists in one place per product rather than two.

## 2.19 `docs/gc-roll-volume-crossover-plan-2026-07-23.md`

Phases 1 to 5 (`:50-60`), decisions D1 to D13, primary files `:76-79`. A volume-crossover roll gate
replacing the Rithmic front-month flag, with persisted contract state and a chart marker. **NOT BUILT, at
all**, verified against the tree: no `src/booksmart/core/roll_gate.py`, no
`src/booksmart/core/contract_state.py`, no `frontend/src/features/chart/overlays/rollMarker.ts`, and the
`0023` slot is `0023_signal_attempt_error_message.py`, not the planned `0023_active_contract_state.py`.
**Blocked on:** nothing technical; unscheduled. The interim `GCZ6:COMEX` pin is holding the surface.
**Live path: YES**, it decides which contract the live feed and every indicator run on. ⚠ **Standing
risk: ES and NQ hit the same premature-roll exposure mid-September.**

## 2.20 `docs/ohlcv-bars-sprint-plan.md`

Shipped with a documented pivot (`:3-8`): `LiveBarClient.cs` uses a persistent HISTORY_PLANT template-200
subscription and `MinuteBarAggregator` was never built.

- **Delta from bars** (`:24-28`). Deriving delta from bar bid/ask volume instead of the live trade tape.
  **GATED, deliberately.** SVI stays on live trades. Blocked on a ruling that bar-derived delta is
  acceptable input for SVI. **Live path: YES if ungated**, it changes the input to the flow statistic.

## 2.21 `docs/feature-requests-operator-workflow.md`

- **FR-1, level imbalance** (`:12`). **Withdrawn as a chart overlay by the operator, 2026-08-05** (`:14`),
  on chart clutter and per-asset threshold calibration. **A counter-proposal is on the table and
  unruled** (`:17`): compute the levels and use them as a signal filter or scorer, drawing nothing.
  Recommendation: measure first, draw nothing (`:143-148`). **Open decision blocking step 2:** diagonal
  against same-price, with diagonal named as the one to test first (`:152-153`). **Two blockers:** profile
  bin resolution is far too coarse (GC $2.00, ES 4.00 pts, NQ 15 pts against a one-tick footprint
  comparison) (`:116-127`), and `_spread_side_volume` manufactures uniform per-price shape in seeded bars
  so any seeded region must be excluded (`:129-133`). Data is sufficient: raw `trades` carry aggressor
  side and are retained 730 days. **Live path: YES if it becomes a filter.**
- **FR-2, delta volume profile beside the total** (`:65`). Assessed LOW cost, HIGH value; recommendation
  "Do it" (`:106-110`, `:142`). **Its design ownership has moved to `docs/vp-dp-sprint-plan.md`**, which
  answers FR-2's three open parameters in its §4.1 to §4.3. **This file is the source, not the live
  plan. Do not schedule FR-2 separately from V1 to V9.**
- Recorded and explicitly **not a request** (`:157-167`): the resting-liquidity column, and the operator's
  target doctrine being resting-liquidity clusters rather than R multiples.

## 2.22 Market-dynamics ledger backfill

Both candidate files are CONSUMED (`docs/market-dynamics-ledger.md:2251-2257`, 51 candidates, all
written). Four residue items:

1. **D195 to D220 are unharvested** (`docs/ledger-backfill-candidates-inventory-2026-08-14.md:8-10`,
   `:67-70`). 26 decision numbers allocated by the second allocator, never walked for market facts.
2. **About seventy more `docs/` files never walked** (`market-dynamics-ledger.md:2260-2269`).
3. **Three unresolved measurement disagreements now carried inside the ledger** (`:2257-2259`): ledger
   1.15 on the book update rate; 3.16 against 3.14 on how much volume the tape misses; 6.4 against its own
   design percentiles. Two of the three would each be settled by one query.
4. **C2, the volume-profile restart truncation.** A stored volume profile is silently truncated by a
   restart and nothing on the row says so, which invalidates stored profile data for study purposes. Open
   defect at `docs/work-inventory.md:1434-1459`, out of scope for the VP/DP sprint by its §8. **Affects
   stored data, not live emission.**

## 2.23 The manuals

- **`docs/trader-manual/RESUME-STATE.md:267-327`, seven outstanding items.** Item 0 moot; item 1 done;
  **item 2** within-session and event study, blocked on the Docker wedge; **item 3** re-verify two
  container-env checks; **item 4** verify the mechanical stop placeholder on live data, called the
  highest-value check in the repo; **item 5** the CPC interview, blocked on the operator; **item 6**
  derive ES/NQ volume thresholds; **item 7** test the daily candle taxonomy, called the largest open
  piece of work.
- **`docs/risk-manual/PLAN-v3.md:224-246`**, a six-step order with gates; chapter 6 done, steps 1 to 6
  open. **`:250-263` lists four open inconsistencies needing rulings**, with the instruction "Surface
  them, do not resolve them."
- **Standing constraint, and a hard blocker on both:** BookSmart does not record trades, so every practice
  log is hand-kept by design and **outcome attribution is the blocked half** of each practice document.

## 2.24 `tasks/todo.md`

**Read this as a running log, not a live queue.** It holds 87 unchecked boxes and a large share sit inside
blocks that later closed. The genuinely live rows:

- **#154.** Exchange sequence number decoded and discarded. Fix shape is **detection, not repair**
  (`:714`).
- **#155.** `HistoryPlantLease` is **built, tested and wired to nothing** (`:721`). Blocked on a ruling.
  **Live path: YES** once wired.
- **#156.** A failed flush destroys the batch and trades are unrepairable (`:711`). The decision is binary
  and must be ruled. **Production data: YES.**
- **#157.** ctx and ladder not persisted; sequence into Phase 5, since it is why M5 has no inputs (`:727`).
- **#158.** No leader election for shared housekeeping (`:730`). **The ruling comes first**: nominate one
  of the three product processes.
- **#159.** Cross-subject ordering can flip an inferred aggressor (`:716`). After #151, which is shipped,
  so this is now unblocked.
- **R1 to R5 and the mutation work at `:531-611`**: R1 bound the None case by process uptime (RULED
  option A), R2 skip the gate on the first slot after a break boundary (RULED option A), R3 ARMED_SETUP
  goes dark during a stale window (RULED), R4 a failed `signal_attempts` write must not silently mute the
  slot, R5 put `last_tick_age_seconds` on `BaseFeed`. Plus 🚧 **two catastrophic mutants survive the
  entire suite** (`:569`). **All ruled, none built. Live path: YES**, these are the signal-slot gate.
- **Statement-timeout spec, steps 0 to 7** (`:2264-2274`) and its measurement precursor (`:624-633`).
  **Not started. Live path: YES.**
- **T1's remaining half** (`:597-611`): zero-code identity check, red test covering every exit, split the
  counter, mutation, then read it live.
- **Bridge reconnect-detection window** (`:771-776`): **operator ruling needed first: the new window.**
- **COB module hydrate** (`:925-931`): hydrate markers from the existing endpoint; give `CobModule.tsx:87`
  an empty state, because it removes the block entirely today. Frontend only.
- **A5** (`:391`) OPEN and now sharply narrower. **A6** (`:401`) OPERATOR, needs elevation. **A7** (`:406`)
  NOTED, not touched.
- **`:1837`** check Compose status/logs and the AI route after deploy. Cheap, unrun.

## 2.25 Documents whose headers are stale in the safe direction

Listed so they are not scheduled: `docs/symbol-agnostic-implementation-plan.md`,
`docs/specialist-live-workflow-plan.md`, `docs/specialist-own-payload-keys-plan.md`,
`docs/value-area-trigger-spec.md` (step 1 only), `docs/trade-journal-pipeline-plan.md` (phases 1 and 3),
`docs/chart-drawing-tools-spec.md` (fully delivered), `docs/ohlcv-bars-sprint-plan.md` (shipped with a
pivot).

---

# Part 3: documents that contribute zero open items

- **`docs/work-inventory-ui-2026-07-26.md`.** `:91` SPRINT COMPLETE, all 14 items closed; `:101-104` the
  second batch (U15 to U18) also closed.
- **`docs/chart-drawing-tools-spec.md`.** All seven build steps shipped (`:244-252`).
- **`docs/frontend-v2-sprint-plan.md`.** CLOSED by operator ruling 2026-08-07 and **not** reported as
  queued work. Its own `:3` still says LOCKED and ready to build, and there is no primary record of the
  closure. See Q5 item 21.
- **`docs/telegram-formatting-sprint-plan.md:4`** DRAFT, awaiting approval: **superseded** per D63.
- **`docs/ui-polish-sprint-2026-08-06.md`.** Phase 11 shipped 2026-08-10/11, despite its own `:12`.
- **`docs/ledger-backfill-candidates-inventory-2026-08-14.md`** and **`-sprints-2026-08-14.md`**: both
  CONSUMED; only the four residue items in §2.22 survive.
- **`docs/product-config-model-design.md`**: IMPLEMENTED (`:3`).

---

# Part 4: what was not verified, and why

- **`.env.prod` and `.env.staging` were not opened.** Every env claim above is a variable NAME sourced
  from a document (`AI_VALUE_REJECT_ENABLED`, `AI_MECH_DIMENSIONS_ENABLED`, `AI_MECH_CANDIDATE_ENABLED`,
  `RECORDER_MBP_ENABLED`, `RECORDER_ENABLED`, `CADDY_DOMAIN`, `RITHMIC_HISTORY_SINGLE_OWNER`, the seven
  OIC keys). **No value was read, and whether any of them is currently set was unconfirmed by the sweep.**
  If sequencing turns on one, that is a redacted-grep check, not a Read.
- **No test suite or container command was run by the sweep.** The 5,669 / 27 figure is council gate 3's.
  The deploy facts were measured by the concurrent session; the sweep independently confirmed the
  zero-code-drift half with `git diff`. *Both have since been re-measured directly; see the order
  document §1 and its correction about `47e22aa`.*
- **`tasks/book-persistence-plan.md` was being rewritten as rev 4** during the sweep. Everything reported
  about it is rev 3 plus the rulings.
- **`docs/heatmap-feasibility.md` (6,916 lines) was read by section index and targeted grep, not in
  full.** Sections outside §13, §39 and §60 to §68 may hold items not surfaced.
- **The graph was not used for any negative.** Every absence claim above (`svi_gate` in `src/`,
  `roll_gate.py`, `contract_state.py`, `rollMarker.ts`, the two named specialist test files) was confirmed
  with `Grep` or `Glob` against the tree. ⚠ **The `svi_gate` negative was nonetheless wrong**, not because
  of the method but because the tree moved underneath it. See the correction at the head of this file.
