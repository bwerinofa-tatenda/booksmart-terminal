# Intel redesign, part 2: the plan

```
STATUS: in progress
LAST UPDATED: 2026-10-05T15:03:57Z, by the third planner run, after note N58 gained the reads and measurements behind phase 6 (the mockup's strip, layout and rules, the stylesheet contract test, the shell's geometry, the reused components, the routes, the contract's unused block, the census of the brief's names, and the design of phase 6 as it stood). Not on disk at 15:04Z: any line of phase 6, the deploy steps, `## Risks and escalation`, and the premise rows P117 to P131. The 14:45Z text, kept: 2026-10-05T14:45:03Z, by the third planner run, after note N57 (the check of steps 5.25 to 5.32 against the mockup: what agrees, three kept extensions, and seven corrections of decoration and layout) and the dated amendments under steps 5.26, 5.28, 5.30 and 5.32 were written; so "the check of steps 5.25 to 5.32" in the 14:42Z text that follows is now on disk, and phase 5 is closed. Not on disk at 14:45Z: phase 6, the deploy steps, `## Risks and escalation`, and the premise rows P117 to P131. The 14:42Z text, kept: 2026-10-05T14:42:21Z, by the third planner run, after the three amendments for phase 5 were written (the Dispatches paragraph now says eight dispatches; the baselines table has rows for `MockDataSource.test.ts` and `specialistCycle.test.ts`; the component map has an amending paragraph with the 30 new files of phase 5). On disk since the 14:33Z text that follows: M17 to M19 in table M, A17 to A19 in table A, and those three amendments. Cited and not yet written at 14:42Z: premises P117 to P131 (M18 cites P127, M19 cites P128, A17 cites P129, A18 cites P130, A19 cites P123 and P131), R22, step 6.1, and every other R identifier. Still not on disk at 14:42Z: the check of steps 5.25 to 5.32 against the mockup, phase 6, the deploy steps, `## Risks and escalation`, and the premise rows. The 14:33Z text, kept: 2026-10-05T14:33:44Z, by the third planner run, after K45 to K48 were written under "Decisions taken while phases 3 to 6 were written" (the second run ended at 13:53Z on a network error, after its last write at 13:45:15Z; `tasks/intel-redesign-part2-plan-brief-delta-3-2026-10-05.md` is the third run's brief). CORRECTION TO WHAT FOLLOWS, measured by a heading and step census at 14:27Z: steps 5.25 to 5.32 and the caller's gates after phase 5 ARE on disk (the second run wrote them at 13:45:15Z and didn't update this block), so the words "phase 5 as far as step 5.24" and "Not on disk: steps 5.25 to 5.32 ... and the caller's gates after phase 5" below are out of date; steps 5.25 to 5.32 are NOT yet checked against the mockup. K45 to K48 ARE on disk since 14:33Z, so "K48, which isn't written yet" and "(K45 onward) ... aren't written yet" below are out of date too. K47 and K48 cite P125, P126, R22 and step 6.1, none of which is written yet. Still not on disk at 14:33Z: M17 to M19, A17 to A19, the three amendments for phase 5, phase 6, the deploy steps, `## Risks and escalation`, and premises P117 to P126. The second run's text, kept as it wrote it at 13:41:59Z: by the second planner run (the first ended at about 10:40Z on the account's session limit, inside the Steps; `tasks/intel-redesign-part2-plan-brief-delta-2-2026-10-05.md` is its continuation brief), after steps 5.19 to 5.24 (the hooks `useCycleWindow`, `useOutlook` with `useOutlookRun`, and `useCadence` with `CadenceSeg`) and notes N54 to N56 were written. On disk: the Steps section's conventions, the worktree, the implementer's rules, the dispatches, the baselines table, the key table, phase 1 (steps 1.1 to 1.10), phase 2 (steps 2.1a to 2.15), phase 3 (steps 3.1 to 3.11) and phase 4 (steps 4.1 to 4.14), each with the caller's gates after it, and phase 5 as far as step 5.24, with the caller's gates between its two dispatches and the opening of the second dispatch. CONTRACT, Premises (P1 to P116), Decisions (K1 to K38, tables A, M and W, the component map, "Deletions that the go covers", and K39 to K44 under "Decisions taken while phases 3 to 6 were written") and Working notes N1 to N56 are in this file. Corrections of this stretch, each in N54 or N56: step 5.17 adds 46 tests and step 5.18 ends at 67 (a duplicate number formatter went, and `biasView` gained `empty`); M16 is amended in place (a deferred finding is never blank, so a card with no stored finding draws no vote chip). Not on disk: steps 5.25 to 5.32 (the components; phase 5 says so at its end) and the caller's gates after phase 5, phase 6, the deploy steps, and `## Risks and escalation`, so a step number above 5.24 and every R identifier that another section cites don't resolve yet. Steps 5.20 to 5.24 cite K48, which isn't written yet. Phase 5's own decisions (K45 onward), M17 to M19, and the amendments it needs to the baselines table, the Dispatches paragraph and the component map aren't written yet either. Cited and without a row: premises P117 to P123 (steps 1.8, 2.1a, 2.4, 2.5, 2.6 and 2.7 cite them; N45 holds the measurements for P122 and P123 and a new P124), and departures A17, A18 and A19 (steps 2.6, 2.7 and 2.9 cite them; table A ends at A16). N44 amended K7 (two helpers in `schedule.py`, and where `SheetInputs` lives), K8 (one import under `TYPE_CHECKING`) and K15 (the late-tick rule), and records a production read that was refused, so one quantity is not measured. N39 corrects N26: a half-hour run isn't free of effect on what the signal slot reads. N40 supersedes N35's reading of the FUSION line's `dimensions`. N41 amended K24 (the cadence module is `core/specialist_cadence.py`) and K26 (a forward helper in `main.py` carries the cycle event from the specialist bus to the main bus), and supersedes the step designs that named `tests/ai/test_mech_bias_cycle.py` as the harness. N43 amended the `frontend/package.json` row of the deletions: the `react-markdown` line is removed by hand and the lock follows through a lock-only install, because a worktree's `node_modules` is a junction to the main tree's
TOOLS: Bash answered `git rev-parse HEAD` with bab53de5805dcb38cfa8b4d455a116e43fec6f2d at 2026-10-05T06:38Z, 5040ef1b at 06:43Z to 07:02Z, 211d6751 at 07:07Z and 07:11Z (PowerShell gave the same sha at 07:10Z), d0b3a520 at 07:18Z, 7f84347a at 07:31Z, 943f072a at 07:38:33Z, 4e04f5401d7621ebf178c967a27e96823ec619b1 at 07:52:09Z, 7d8a159ed88b6d85e2113dc9b9921294d75e1c2d at 08:26:40Z, 27b712ed3b2a7c5c5b274e95789c48679d8e1f35 at 08:33:52Z, ba67fa9d26b26d78f043a9f2fc7016782adcf1a2 at 08:44:24Z, and 283fa66ad19451808198a0b9b2da785b6ec8502f at 09:00:27Z, 09:14:16Z, 09:19:17Z, 09:24:23Z, 09:25:35Z, 09:33:27Z, 09:36:11Z, 09:43:21Z, 09:47:51Z, 09:52:51Z, 09:53:46Z and 09:55:30Z. One bounded production read (null counts in two tables) was refused by the permission system at about 09:35Z and not retried by any route (N44). `git diff --name-only bab53de5 HEAD -- src tests frontend docs/intel-redesign-mockup.html alembic` at 09:00Z (run with `scripts/signal_review_dossiers.py`, `scripts/candle_replay.py`, `scripts/deploy.ps1`, `docker-compose.yml`, `pyproject.toml` and `.env.example` added to the path list) lists the same seven files as at 07:52Z, `frontend/src/components/KitchenSink.tsx` and six under `frontend/src/features/chart/`, so line citations against bab53de5 hold for every file this plan cites. Second run: Bash answered `git rev-parse HEAD` with a2dd534a89007feab988e06f1e91b9a79ce816c9 at 2026-10-05T11:14:33Z and ba47fb76e4e1ef6bbe4580bc3d0c15238a52fe3c at 11:15:06Z. The same path check at 11:15:06Z lists 14 files: the seven above, and seven that the merge `91e011f3` brought, `src/booksmart/indicators/volume_profile/acceptance.py`, `src/booksmart/research/acceptance_replay.py`, `src/booksmart/research/acceptance_scoring.py` and four test files under `tests/` (`research/test_acceptance_replay.py`, `research/test_acceptance_scoring.py`, `scripts/test_replay_value_area_acceptance.py`, `test_value_area_acceptance.py`). `Grep` for `acceptance` over this file finds no citation of any of the seven, and `ls alembic/versions` still ends at `0049_news_items_event_time_utc.py`, so the citations against bab53de5 still hold for every file this plan cites. Later answers of the second run (other sessions are committing): e032ddef at 11:20:14Z, ed0b145e at 11:26:45Z, 8761096a at 11:31:09Z, 4f1ecd02e185884aaec0529dc2d380fd1db914d2 at 11:33:59Z, 9c13b09e30536ce64f17616ab7c37195126f3bc8 at 11:37:58Z, fbbc982d6da6697b3d0c76e4448541045fc715ea at 11:39:48Z, 6b482a51c599781f614d6ba6e2ad8bcb1b24a6de at 11:45:40Z, 17866330aa62301b3be0a06ef5536ab9902cb85d at 11:52:33Z, 003105d8edad899cd8d85623fe599269f5630b6b at 11:57:08Z e7423cb41ecffa04515c8f08f967ca1eda47b087 at 12:03:32Z and 12:13:57Z, 56bebeaf036d0c1736910f750c96ef7c08bbd366 at 12:24:59Z and 12:25:49Z, 09f881f2213a9a89544367dd8809287f5024f118 at 12:39:33Z, 6c2d08707fdec4ecf5f8834a6d5d8b4b106b8a49 at 12:52:45Z, 98761dcc734a8ccbf3be2c578826dc46358404c6 at 13:08:18Z, 01fa627b15b57b96d15a092740a9666036a05354 at 13:20:11Z, and cc55758fad2824c64d964727865a51d922836f52 at 13:33:27Z and 13:41:59Z. The path check hasn't been run again since 11:15:06Z; it is run once more in the last pass. Third run: Bash answered `git rev-parse HEAD` with 4043223e00cd16f613445d735153187c3cdb40cc at 2026-10-05T14:27:08Z, 14:27:29Z and 14:32:46Z, and a0f5cc3526461fa62fe27edf2e0e5b4bed8ab59c at 14:42:21Z, 14:46:04Z, 14:49:41Z, 14:51:32Z, 14:55:22Z and 15:03:57Z. The path check run again at 14:46:04Z lists 37 files (N58), none of them cited by this plan, so the citations against bab53de5 still hold; it is run once more in the last pass
DECIDED: four operator rulings of 2026-10-05T07:23:02Z (delta 1, N21): (1) the hourly / every-30m-close switch for the specialists is kept as a real control, opening on hourly; (2) the bias's business logic is copied from the half-hour chime application as it is; (3) the briefs reader is removed from the terminal, the backend's brief untouched; (4) the wording the mockup lacks is decided in the plan, as a recommendation of the session that the operator went with. The planner's decisions K5 to K38 are locked by the Decisions section: the code name `outlook`; the bias computed in each product's process from a port of the application; the store `outlook_runs` with every run stored; the application's schedule gated to scheduled closes; one run at a time on the service's own lock; a run on demand stored and marked; two trigger events, one history domain and four keyed actions; cells stored on the finding rows; the half-hour run as the panel stage only, never installed; the cadence in `user_settings`, one per product; one window load for the grid; the FUSION line on the backend's fields; fixtures as the port's proof; the copied-file rule (K31); six phases on one branch with one merge and one deploy. Review need check (K38): a review is needed, because the change reaches the running system through two migrations, a cron job and a loop task in `main.py`, and a prefactor of the live cycle function
OPEN: (third run, 14:45Z) next, in this order: phase 6; the deploy steps; `## Risks and escalation`; premises P117 to P124; and a last pass over every cited identifier. For the operator, so far: a ruling on the half-hour run's effect on what the signal slot reads (K35, N39); the null counts in `public.liquidity_key_levels` and `public.large_trade_alerts`, a read the permission system refused at about 09:35Z and that isn't to be retried by any route (N44)
```

Brief: `tasks/intel-redesign-part2-plan-brief-2026-10-05.md` (committed at `bab53de5`), amended by
`tasks/intel-redesign-part2-plan-brief-delta-1-2026-10-05.md`. Six phases. Identifiers: `C` a
contract deliverable, `P` a premise, `K` a decision, `M` a departure from the mockup, `A` a
departure from the application, `W` a wording row, `R` a risk; a step is `phase.number`.

## CONTRACT

**FROZEN:** YYYY-MM-DD

### Deliverables

- **C1. Cells stored with each specialist run.** A nullable JSONB column `cells` on
  `booksmart_data.staging_specialist_findings` (migration `0050`). Each mechanical run stores the
  delta timeframe cells on its `cumulative_delta` row and the candle cells on its `candles` row.
  The `specialist_findings` history rows carry `cells`.
- **C2. The `outlook` package**, `src/booksmart/outlook/`: the half-hour chime application's bias
  logic (fact sheet, prompt, validation, model route and fallback chain, frames, closes, settle
  delay) copied as it is, with its reads moved to the backend's database layer. Three captured
  fixtures show the port's fact sheet equal to the application's, character for character.
- **C3. The store.** A table `booksmart_data.outlook_runs` (migration `0051`), its model, its
  write, and its retention entry. Every run that starts is stored.
- **C4. The schedule and the run on demand.** Per product, a run 150 s after each scheduled 30m
  close and each scheduled 4H close on the exchange clock, one run at a time, and a run on request.
- **C5. The WebSocket surface.** Events `OUTLOOK` and `SPECIALIST_CYCLE`; history domain
  `outlook_runs`; actions `get_outlook_run`, `generate_outlook`, `get_specialist_cadence`,
  `set_specialist_cadence`.
- **C6. The half-hour specialist run and the cadence setting.** With a product's cadence at
  `half`, the panel and its fusion are stored at each :30 inside market hours with `cycle_mode =
  half_hour`. The setting opens on `hour`.
- **C7. The Intel page of the mockup** at `/{product}/intel`: the BIAS card with both frames and
  GENERATE NOW, four specialist cards, the `cumulative_delta` card, the `candles` card, the FUSION
  line, the Cycles grid at three grains, the cadence switch, and the stepper for a past close.
- **C8. The deletions** listed under "Deletions that the go covers".
- **C9. The key by name.** `OPENCODE_API_KEY` is named in `.env.example`, and the plan states the
  operator's `.env.prod` step and the recreate it stages.

### Checks that decide done

Each is true or false.

1. Every step's own command passes with the output the step names.
2. The caller's gates pass: `PYTHONPATH=src python -m pytest tests -q` with no failure and no
   error; `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`; in
   `frontend/`, `npx tsc -b` exits 0, `npx vitest run` has no failed test, `npm run lint`, `npm run
   knip` and `npm run check:no-legacy-client` exit 0; `python scripts/vale_changed.py` reports no
   new alert on this file.
3. `ls alembic/versions` shows `0050_specialist_finding_cells.py` and `0051_outlook_runs.py`, and
   the chain is `0049` to `0050` to `0051` with one head.
4. For `prompt.py`, `validate.py` and `models.py`, `git diff --no-index --ignore-cr-at-eol`
   between the application's file and the copy shows no changed line except those the implementer
   reported under the copied-file rule (K31).
5. The three fixture comparisons of step 2.5 pass.
6. `Grep` for `halfhour_chime` over `src`, `tests` and `frontend/src` finds nothing. (Today it
   finds nothing too; the check is that the port adds no import of the application.)
7. `Grep` for `BriefsReader|useBriefs|parseBrief|SpecialistsPage|IntelTabs|HealthTiles|PanelNow|
   FusionStrip|CycleTimeline` over `frontend/src`, and for `react-markdown` over
   `frontend/package.json`, finds nothing. Today each name finds at least its own file.
8. A half-hour run stores seven finding rows and one fusion row and nothing else, and leaves the
   installed specialist snapshot as it was (the tests of step 4.2).
9. After the deploy, with every cadence at `hour`: `select count(*) from
   booksmart_data.staging_fusion_panels where cycle_mode = 'half_hour' and generated_at > now() -
   interval '2 hours'` returns 0, and each product has one `outlook_runs` row for the first
   scheduled 30m close after its start. (At `half` the first query returns one row per :30.)
10. `/gc/intel`, `/es/intel` and `/nq/intel` each draw the BIAS card and the Cycles grid, and no
    briefs reader.

### Anti-goals

- No change to the accepted mockup's design, and no element it lacks: no dimension cards, no
  "Regime transitions" table, no DIRECTIVE or MECH row, no turn notifications, no summary chips, no
  confidence on a specialist card, no volume profile card or row. Each departure is in table M.
- The bias is shown on the terminal and nowhere else. It feeds no signal, brief, fusion or Telegram
  message, and nothing on the signal path imports `booksmart.outlook`.
- No step touches the brief's generation, its delivery to Telegram, or its stored rows.
- A half-hour run sends nothing to Telegram, writes no brief row and no directive row, and never
  installs a specialist snapshot.
- No edit under `C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime`, and no import of it from
  `src/`, `tests/` or `frontend/`. The fixture files are the only link.
- No redesign of the application's logic. Each difference is in table A with its reason.
- No change to the specialist roster, the classifiers, or the fusion weights.
- No Python Rithmic path, no change to `BaseFeed` or `BaseOptionsFeed`, no write to `.env` from
  code, no edit under `config/` or `skills/`.
- No change to `src/booksmart/ai/providers.py` or `src/booksmart/config.py`.
- No shadow stage, no backfill of bias runs, nothing for Tower.
- No `Dnnn` is allocated by this plan; the caller allocates one at implementation.

## Premises

Every row was checked on 2026-10-05, in this run. A `file:line` is against `bab53de5` for this
repo, and against the folder as read for the application (`app/` stands for
`Projects/halfhour-chime/halfhour_chime/`). `Qn` is a query in working note N33 or N36, where the
full command and output are. A claim this run couldn't evidence isn't here; it is under OPEN.

### Specialist runs today, and what a half-hour run costs

| id | claim | label | evidence |
|---|---|---|---|
| P1 | Every specialist finding stored in the last 48 h is mechanical. | measured | Q1: one group, `mech`, `mech-dimensions-v1`, 294 rows |
| P2 | No directive stored in the last 48 h carries a model's narrative. | measured | Q2: `mech`, 42 of 42 with a null `narrative_envelope` |
| P3 | The stored panel latency over six days averages 2 to 3 ms and peaks at 194 ms. | measured | Q3: ESZ6 2 and 62, GCZ6 2 and 68, NQZ6 3 and 194, on 693 rows each |
| P4 | A whole hourly cycle, first finding row to stored brief row, took at most 5.5 s. | measured | Q5: 14 cycles per product in 48 h; maxima 1.1, 5.5, 4.1 s |
| P5 | The panel stage calls a model only when the LLM specialists are enabled. | mechanism | `ai/orchestrator.py:2692-2702` |
| P6 | A finding row is about 550 bytes on the wire, and the hourly run stored 99 cycles per product in six days. | measured | Q3: 549, 551, 551 bytes; 99 distinct `cycle_id` each |
| P7 | The specialist cycle runs only inside `generate_bias_brief`, which also saves and sends the brief and installs the snapshot. | mechanism | `main.py:4159-4233`, `:3862-3970` |
| P8 | The signal slot reads the installed snapshot, and nothing but `generate_bias_brief` installs it. | mechanism | `main.py:5989`, `:4159-4233` |
| P9 | The specialist orchestrator and the signal slot share one `ContextEngine`. | mechanism | `main.py:3377`, `:3559-3561`, `:6010` |
| P10 | Every `build_context` call advances the value-area excursion state with its own clock and price. | mechanism | `ai/context_engine.py:219`, `:404-450` |
| P11 | Signal construction reads the excursion keys, and the mechanical classifiers don't. | measured | `Grep` for the three key names: `signals/construction.py` 3, `ai/mech_dimensions.py` 0 |
| P12 | The heatmap captures an absorption event's baseline at the first `build_context` that sees it. | mechanism | `indicators/liquidity/heatmap.py:566-611`; called at `ai/context_engine.py:165-171` |
| P13 | `build_context` already runs off the 10-minute slot grid today (hourly cycle, catch-up, brief on demand). | mechanism | `ai/orchestrator.py:2301`, `:2680`; `main.py:5217-5250` |
| P14 | Zero finding rows written aborts the cycle. | mechanism | `ai/orchestrator.py:2717-2723` |
| P15 | The catch-up job keys on the installed snapshot only. | mechanism | `main.py:5217-5250` |
| P16 | `volume_profile` isn't a votable dimension, and the largest fused score is 5. | mechanism | `ai/specialists/fusion.py:33-41`, `:357-360` |
| P17 | Both alignment scores were whole numbers on the 297 fusion rows of six days, and every row was `live_bias`. | measured | Q6: `live_bias`, 297, 0 fractional, largest 4 |
| P18 | In `src/`, the staging tables are read only by the history API, the repository and the daily digest. | measured | `Grep` over `src/` (N25) |
| P19 | The digest counts every panel row beside the count of briefs. | mechanism | `signals/repository.py:1081-1230`; `monitoring/specialist_findings_digest.py` |
| P20 | `signal_review_dossiers.py` attributes a signal to the latest panel before it, of any `cycle_mode`. | mechanism | `scripts/signal_review_dossiers.py:170-186` |
| P21 | `candle_replay.py` already filters on `cycle_mode = 'live_bias'`. | mechanism | `scripts/candle_replay.py:68-73` |

### The cells

| id | claim | label | evidence |
|---|---|---|---|
| P22 | Nothing stored today can redraw the delta or candle cells of a past run. | measured | N8: the newest GC directive's `inputs_json` (4,084 characters) holds no timeframe cell; `raw` is null on all seven findings |
| P23 | The delta state and the candle payload are in `ctx` at the findings write. | mechanism | `ai/context_engine.py:133-148`; `ai/orchestrator.py:2680`, `:2710` |
| P24 | The delta tracker's timeframes are the mockup's seven, and its state carries the trading day's total. | mechanism | `indicators/delta/tracker.py:162-170`, `:471-484` |
| P25 | `ctx` holds no session price change. | measured | `Grep` of `ai/context_engine.py` for a session or day open (N16): no match. A healthy case would be a key beside `full_session_cvd` |
| P26 | No stored column says a finding came from a cache. | mechanism | `signals/repository.py:613-667`; `core/booksmart_data_models.py:185-344` |
| P27 | `staging_specialist_findings` and `user_settings` are plain tables, not hypertables. | measured | Q10: only `large_trade_alerts` and `minute_bars` of the six asked |
| P28 | A JSONB column works on the in-memory store the tests use. | mechanism | `core/booksmart_data.py:55` |
| P29 | A delta verdict is null under half a window, and a counted one is neither FLAT nor below its floor. | mechanism | `indicators/delta/reward.py:91-130`; `ai/mech_dimensions.py:299-374` |
| P30 | H12 refuses a LONG on `SELLERS_IN_CONTROL` and a SHORT on `BUYERS_IN_CONTROL`, from the 15m candle. | mechanism | `signals/emission.py:184-185` |

### The application

| id | claim | label | evidence |
|---|---|---|---|
| P31 | `prompt.py`, `validate.py` and `models.py` import only the standard library and each other. | mechanism | the import lines of the three files (N38) |
| P32 | `facts.py` reaches the database through four readers only, and two lines read `ctx.ref`. | mechanism | `app/bias/facts.py:87-148`, `:503`, `:581` |
| P33 | `_to_bars` casts every value, so the builders accept numbers where psql gave text. | mechanism | `app/bias/facts.py:169-185` |
| P34 | The application's candle rules and the repo's agree on the nine thresholds and on `shape_of`, the classifier, `flow_state`, `lean_of` and `size_ratio`. | mechanism | `app/bias/candles.py:11-19`, `:60-114`; `indicators/candles/model.py:123-212` |
| P35 | The relation words the model reads exist only in the application. | mechanism | `app/bias/candles.py:24`; `indicators/candles/model.py:28-38` |
| P36 | The application's tick, t3 and decimals equal the repo's for the three products. | measured | N11: `get_product` gives GC 0.1, 9.0, 1; ES 0.25, 7.5, 2; NQ 0.25, 56.25, 2 |
| P37 | The application's gold cash session is 08:20 to 13:30, and the repo's `cash_session` is 09:30 to 16:00. | measured | N11 (`get_product`) against `app/bias/facts.py` `PRODUCTS` |
| P38 | All three products trade New York hours, open 18:00, break 17:00 to 18:00. | measured | N11 (`get_product`) |
| P39 | Ten days of minute bars hold one contract per product. | measured | Q4: ESZ6, GCZ6, NQZ6 and no other |
| P40 | No minute is stored twice across the two bar writers in the ten days before the fixture time. | measured | Q9: `count(*)` equals `count(distinct timestamp)` on all three |
| P41 | At `2026-10-02 14:02:30+00` each product has a book snapshot under 900 s old, prints, and ten days of bars. | measured | Q7, Q8, Q9 |
| P42 | The book table has about 1.2 million rows and no index that leads with the contract. | measured | Q12, Q13 |
| P43 | The application's 30m closes are all 48 half hours, with no knowledge of the break or the weekend. | mechanism | `app/alerts.py:14-103` |
| P44 | The application refreshes each frame after its close and queues a refresh behind a run in flight. | mechanism | `app/app.py:778-839`; `app/settings.py:48-49` |
| P45 | One `ask` is at most 4 models x 2 attempts x 150 s, which is 1,200 s. | mechanism | `app/bias/models.py` (`MODELS`, `CALL_TIMEOUT_S`, the attempt loop) |
| P46 | With no key, `ask` returns the attempt "OPENCODE_API_KEY is not set." and makes no network call. | mechanism | `app/bias/models.py` (`ask`); its test `test_missing_key_short_circuits_before_any_network` |
| P47 | The application has no test file for `facts.py`. | measured | the `tests/` listing (N22) |
| P48 | The application's tests to port number 4 (candles), 6 of 9 (prompt), 10 (validate), 12 (models) and 9 (`next_refresh`). | measured | `Grep` for `def test_` in the five files (N38) |

### The key, the container and the deploy

| id | claim | label | evidence |
|---|---|---|---|
| P49 | No `OPENCODE` name is in `.env.prod` or in a compose file. | measured | names-only grep at 07:07Z (N15); `Grep` of the compose files (N31) |
| P50 | A product container reaches `https://opencode.ai/` over TLS. | measured | N33: the `urllib` probe printed `tls_ok status 200` |
| P51 | Five services declare `env_file: .env.prod`. | mechanism | `docker-compose.yml:4`, `:104`, `:168`, `:276`, `:315` |
| P52 | The deploy migrates before it starts containers, and starts them with a plain `up -d`. | mechanism | `scripts/deploy.ps1:573`, `:585` |
| P53 | The products stop with a 30 s grace period. | mechanism | `docker-compose.yml:100`, `:164`, `:271` |
| P54 | The alembic head is `0049`. | measured | `ls alembic/versions` at 08:44Z; `0049_news_items_event_time_utc.py:23-24` |
| P55 | No table records the tokens of a model call. | measured | `information_schema.columns` at 07:10Z (N15) |
| P56 | Ruff's selection has no line-length rule. | mechanism | `pyproject.toml:85-103` |
| P57 | No worktree or branch exists for this task. | measured | `git worktree list` and `git branch --list "intel*"` at 08:44Z |

### The server, the contract and the scheduler

| id | claim | label | evidence |
|---|---|---|---|
| P58 | One unknown topic rejects a whole `subscribe`. | mechanism | `websocket/server.py:149-184` |
| P59 | A connection's requests are handled one at a time, and the client gives up at 15 s. | mechanism | `websocket/server.py:593`, `:645`; `frontend/src/services/ws/rpc.ts:9` |
| P60 | An event type in neither replay registry is never replayed on connect. | mechanism | `websocket/server.py:250-297`, `:689-701` |
| P61 | A subscriber's exception never reaches the publisher. | mechanism | `core/event_bus.py:60-86` |
| P62 | The frontend contract test needs the frontend's lists plus `terminal_unused` to equal the contract's keys, and each mock row's keys to equal the field list. | mechanism | `frontend/src/services/mock/fixtures/contract.test.ts` (N23) |
| P63 | The backend contract test needs a serializer payload per contract event and a model instance per history domain. | mechanism | `tests/websocket/test_frontend_contract.py:83-139`, `:204-221`, `:390-395` |
| P64 | `cycle_mode` is already on the fusion row's wire shape. | mechanism | `websocket/history_api.py:742-761` |
| P65 | A staging domain filters by the product's root. | mechanism | `websocket/history_api.py:1333-1338` |
| P66 | `add_cron_job` has no seconds field and runs on UTC. | mechanism | `core/scheduler.py:147-176` |
| P67 | `MarketHoursSpec.is_open` is false in the daily break, on a holiday, and over the weekend. | mechanism | `products/base.py:20-196` |
| P68 | The retention list is a module-level function a test can call. | mechanism | `main.py:1337-1367` |
| P69 | `user_settings` is one key-value table shared by the three processes, with 2 rows. | measured | Q11; `core/booksmart_data_models.py:696-712` |

### The frontend

| id | claim | label | evidence |
|---|---|---|---|
| P70 | Outside the feature, only two route files import from `features/intel/`. | measured | `Grep` (N23): `app/SectionRoute.tsx:11`, `app/DetailRoute.tsx:9` |
| P71 | `react-markdown` is imported only by the briefs reader. | measured | `Grep` (N27): `features/intel/BriefsReader.tsx:10` |
| P72 | `ageLabel` of `features/intel/format.ts` has no importer outside the two files being replaced. | measured | `Grep` (N27): `IntelPage.tsx:16`, `BriefsReader.tsx:14` |
| P73 | The two headless scripts check only what this plan removes. | mechanism | `frontend/scripts/headless-p9.mjs`, `headless-p12.mjs` (N27) |
| P74 | The mockup opens on the hourly cadence, the 30m frame and the 1H grain. | mechanism | `docs/intel-redesign-mockup.html:293-294`, `:331`, `:431` |
| P75 | The mockup carries a 4H answer to every finer column until the next 4H close. | mechanism | `docs/intel-redesign-mockup.html:526-537`, `:629-634` |
| P76 | `tokens.css` lacks six of the mockup's variables. | measured | N36: `--fsd1`, `--fsd3`, `--hatch`, `--mono`, `--sans`, `--top-h` |
| P77 | The frontend's calendar has no intraday break. | mechanism | `frontend/src/types/hello.ts:20-29`; `products/tradingCalendar.ts:39-49` |
| P78 | An unknown detail route already redirects. | mechanism | `frontend/src/app/DetailRoute.tsx` (N18) |
| P79 | A window load that hits the page cap loses its oldest rows. | mechanism | `features/intel/specialists/useSpecialistCycles.ts` (`pageRange`, N31) |

### Reasons for not doing work

| id | claim (the work not done, and why) | label | evidence |
|---|---|---|---|
| P80 | No backfill of bias runs: a past close's answer needs one model run per close, and the trader never had that answer at that close. | mechanism | `app/bias/models.py` (`ask` is the only source of an answer); P43 |
| P81 | No RUNNING event: a page that connects during a run would miss it anyway. | mechanism | P60 |
| P82 | No guard around the two new publishes. | mechanism | P61 |
| P83 | No change to `ai/providers.py`: the application's own `_chat` carries the retry turns. | mechanism | P31; `app/bias/models.py` (`_chat`, `ask`) |
| P84 | No change to `config.py`: the key is read from the environment at call time. | mechanism | `app/bias/models.py` (`API_KEY_ENV`, `ask`) |
| P85 | No secondary index on `outlook_runs`: 52 scheduled runs per product per session is at most 156 rows a day. | mechanism | `app/alerts.py` `CLOSES` with the gate of K15: 46 + 6 per product |
| P86 | No hand test per threshold of the fact sheet: the application has none to port, and the fixture compares the whole sheet. | measured | P47 |
| P87 | No change to the catch-up job. | mechanism | P15 |
| P88 | No new redirect for `/…/intel/specialists`. | mechanism | P78 |
| P89 | No compose change for the key. | mechanism | P51: `env_file` already hands every name to the products |
| P90 | No read-only mode of `build_context` for the half-hour run. | mechanism | P10, P12: the state lives in two objects and in getters this run didn't read (N39) |
| P91 | No bias service when persistence is off: the bar repository is None then. | mechanism | `main.py:2706` |
| P92 | No full bias row in `get_history`: a page is capped at 240 KB. | mechanism | `websocket/history_api.py:93` |
| P99 | No unit test of the wiring lines inside `main()`: a closure defined there can't be imported, so the new logic sits in modules and module-level helpers, and the wiring itself is checked by a grep, an import, and the checks after the deploy. | mechanism | the jobs and loop tasks are closures of `main()` (`main.py:5199-5210`, `:6810-6843`); `tests/test_main_snapshot_scheduling.py:8` imports module-level names of `booksmart.main` |

### Found while writing the Steps (N41 to N44)

| id | claim | label | evidence |
|---|---|---|---|
| P93 | The specialist orchestrator publishes on a bus of its own, and nothing subscribes the WebSocket server to that bus. | mechanism | `main.py:3558-3563`, `:3285-3286`; `websocket/server.py:460-462`; `Grep specialist_event_bus` over `main.py` prints two lines |
| P94 | No module under `websocket/` imports the AI layer at run time. | measured | `Grep` for `^\s*(from\|import) (booksmart\.ai\|\.\.ai\|\.\.\.ai)\b` over `src/booksmart/websocket`: one line, `server.py:64`, under `if TYPE_CHECKING:` at `:63` |
| P95 | The orchestrator class publishes `SignalUpdated` and `SignalGenerated` on `self.event_bus` at four sites, so an instance's bus decides who hears a signal event from it. Which of the four the specialist instance reaches wasn't traced. | mechanism | `ai/orchestrator.py:1260`, `:1840`, `:4207`, `:4236`, read at 09:25Z (N42) |
| P96 | The directive half of the cycle reads thirteen names from the panel stage, and no other name assigned there. | measured | the per-name count over `ai/orchestrator.py:2751-2939` at `bab53de5`, 09:21Z (N41) |
| P97 | `tests/ai/test_mech_directive_wiring.py` awaits the live cycle and reads stored rows back; `tests/ai/test_mech_bias_cycle.py` reads none. | mechanism | `test_mech_directive_wiring.py:222-257`; `test_mech_bias_cycle.py:151-197` |
| P98 | `install_live_specialist_bias` has one caller, in `generate_bias_brief`, on the main orchestrator. | measured | `Grep` over `src/booksmart` at 09:25Z: two lines, the call at `main.py:4232` and the definition at `ai/orchestrator.py:704` |
| P100 | Each of the three worktrees under `D:\bs-worktrees` has `frontend\node_modules` as a junction to the main tree's. | measured | PowerShell `Get-Item <path> -Force` at 09:28Z: `LinkType=Junction`, `Target=...\booksmart-terminal\frontend\node_modules`, three times (N43) |
| P101 | The deploy runs `npm ci` in the main tree's `frontend/` before it builds the SPA. | mechanism | `scripts/deploy.ps1:327-334` |
| P102 | On this host's npm 11.7.0, `npm install --package-lock-only --ignore-scripts` drops a dependency that left `package.json` from the lock, and leaves `node_modules` as it was. | measured | a probe in the scratchpad at 09:28:52Z: the lock's entry for the dependency went from 1 match to 0, and the `node_modules` listing and a marker file in it were unchanged (N43). The dependency was a `file:` one, not `react-markdown`. |
| P103 | The backend contract test fails on a contract event with no payload entry and on a contract domain that isn't registered. | mechanism | `tests/websocket/test_frontend_contract.py:204-221`, `:390-402` |
| P104 | A staging history domain is one `_DomainSpec` with `keying="optional"` and `product_stamped=True`, and a domain in `_WIRE_COLUMNS` selects only the listed columns. | mechanism | `websocket/history_api.py:811-825`, `:943-976`, `:1012-1034`, `:1333-1338` |
| P105 | The application's book and prints builders cast every number they print, and use four values with no cast: `threshold_contracts`, `trend`, the cluster key `(ny_hm, side, price)`, and `ref_ny`. | mechanism | `app/bias/facts.py:501-623`, `:359`, read again at 09:53Z (N44) |
| P106 | The live large-trade tracker always sets `threshold_contracts`, from its config; the column is nullable. | mechanism | `indicators/large_trades/types.py:13`, `tracker.py:124`; `core/models.py:620` |
| P107 | `facts.head` is the first line of the application's rendered sheet. | mechanism | `app/bias/facts.py:65-70` |
| P108 | The application's refresh tick re-arms from now and runs once, so a late tick never runs a backlog. | mechanism | `app/app.py:810-825` |
| P109 | A create-table migration has a test pattern here: `module.op` replaced by a `Mock`, then `create_table.call_args_list` and `drop_table.call_args_list` read. | mechanism | `tests/test_migration_0022.py:41-55`, `:246-263` |
| P110 | The add-column migration tests load the migration inside each test, so a missing migration file fails five tests and isn't a collection error. | mechanism | `tests/test_migration_0047_schema.py:30-84` |
| P111 | The live cycle marks itself complete after the build returns, outside the lines the prefactor moves. | mechanism | `ai/orchestrator.py:2941-2965` |
| P112 | `EventBus.publish` awaits its coroutine handlers before it returns, and logs a handler's exception without raising it. | mechanism | `core/event_bus.py:60-86` |
| P113 | `load_ai_config()` builds a fresh config on each call. | mechanism | `config.py:559` |
| P114 | The registry gives a root's tick and decimals, and `t3_distance` takes a bare root. | mechanism | `products/registry.py:33`; `products/base.py:704`, `:707`; `research/episode_outcomes.py:99` |
| P115 | The new paths `tests/fixtures/outlook/*.json.gz`, `tasks/outlook-capture-fixtures.py` and `tests/outlook/*.py` aren't ignored by git. | measured | `git check-ignore -v <path>` at 09:53:46Z: no output and exit 1 for each; the control `docs/zz-not-a-file.md` printed `.gitignore:93:docs/*` |
| P116 | `tests/` has no `__init__.py`, `tests/websocket/` has none, and no test file is named `test_outlook*.py`. | measured | `Glob tests/__init__.py`, `Glob tests/*/__init__.py` (eleven directories, not `websocket`) and `Glob tests/**/test_outlook*.py` at 09:53Z; `tests/websocket/test_frontend_contract.py:13` is `import _events as E` |

## Decisions

Each decision is locked by this section. `Rejected` says what it replaced, so the next run doesn't
propose it again. A path with no root is under `src/booksmart/`.

### The operator's four rulings (2026-10-05T07:23:02Z, delta 1)

| id | the ruling | readings of the dispatching session (not the operator's words) |
|---|---|---|
| K1 | The switch between an hourly specialist run and a run on every 30m close stays, as the mockup has it. | It is a real switch of the backend's cadence. It opens on the hourly run. The labels are `ON THE HOUR` and `EVERY 30m CLOSE`; the mockup's words TODAY and PLANNED go. |
| K2 | The bias's business logic is copied from the half-hour chime application as it is. | The reads go through the backend's database layer. The key goes into the products' environment. The repo's candle model is used where the two agree. All three products run. |
| K3 | The briefs reader is removed from the terminal. | Only the reader goes; the backend's brief, its delivery and its rows aren't touched. Today's specialists page is replaced by the redesign. |
| K4 | The wording for the states the mockup doesn't draw is decided in the plan. | The operator went with a recommendation of the session (D298). The table is under "Wording the mockup doesn't have". |

### Where the bias is computed, and what it is called

- **K5. The name in code is `outlook`.** Package `booksmart.outlook`, table `outlook_runs`, event
  `OUTLOOK`, actions `generate_outlook` and `get_outlook_run`. The label the trader reads is
  `BIAS`, and no other trader-facing string says "outlook". Rejected: `bias`, because the backend
  already says it for the specialist cycle (`cycle_mode = live_bias`, `generate_bias_brief`,
  `install_live_specialist_bias`, `SpecialistBiasSnapshot`); `frame_read` and `frame_permission`,
  because "frame" reads as a WebSocket frame here.
- **K6. The bias is computed inside each product's process.** One `OutlookService` per process,
  built in `main.py` only when the bar repository exists, because `bar_repo` is None when
  persistence is off (P91). Rejected: a fourth container (a new
  compose service and a new deploy surface for 52 short runs a day); the application as a
  dependency or a sidecar (the brief forbids it); a computation in the browser (the key would
  leave the server).
- **K7. The package's layout.**

  | file | what it holds | source |
  |---|---|---|
  | `outlook/__init__.py` | nothing but the package marker | new |
  | `outlook/prompt.py` | the application's `bias/prompt.py` | copied, K31 |
  | `outlook/validate.py` | the application's `bias/validate.py` | copied, K31 |
  | `outlook/models.py` | the application's `bias/models.py` | copied, K31 |
  | `outlook/facts.py` | the application's `bias/facts.py`, with the edits of K8 | copied, then edited |
  | `outlook/candles.py` | an adapter: the repo's candle functions under the application's names, plus the application's `Candle` shape and its nine `RELATION` word strings | new, K9 |
  | `outlook/loader.py` | the record `SheetInputs`, the four reads, and the per-bar session fields | new, K10 |
  | `outlook/schedule.py` | `CLOSES`, `SETTLE_SECONDS`, `frame_of`, `next_refresh`, `latest_close`, `is_scheduled_close`, `due_runs` | `next_refresh` copied from `alerts.py`, the rest new |

  (Amended 2026-10-05, between 09:47Z and 09:54Z, N44: the `schedule.py` row lacked `frame_of`,
  which the copied `next_refresh` calls, and `latest_close`, which the late-tick rule of K15
  needs; the `loader.py` row didn't say where `SheetInputs` is defined.)
  | `outlook/store.py` | `save_run` | new |
  | `outlook/service.py` | `OutlookService` | new |

  The model class `OutlookRunModel` goes in `core/booksmart_data_models.py`, and the bus class
  `OutlookRunCompleted` in `core/types.py`.
- **K8. `facts.py` is the application's file with these edits and no others.** The import of
  `query`, the four reader functions and `_ref_sql` go. `BiasUnavailable` becomes
  `OutlookUnavailable`. `Context.ref` becomes `Context.inputs`. `_context(product, inputs,
  timeframe)` reads `inputs.resolved` and `inputs.bars`. The book builder's reader call
  (application line 503) reads `ctx.inputs.book`; the prints builder's (line 581) reads
  `ctx.inputs.prints`. The signature is `build(product, inputs, timeframe="30m")`. The CLI block
  at the end goes. `BARS_LOOKBACK` becomes seconds (5 x 86,400 for 30m and 10 x 86,400 for 4h).
  An import that these edits leave unused goes. Every string template, threshold, window and
  builder stays character for character. (Amended 2026-10-05, between 09:47Z and 09:54Z, N44: one
  more edit. `Context.inputs` is annotated `SheetInputs`, and the name comes from `from .loader
  import SheetInputs` under `if TYPE_CHECKING:`, so `facts.py` imports nothing from the loader at
  run time while the loader imports `OutlookUnavailable`, `BARS_LOOKBACK` and `PRINTS_WINDOWS`
  from `facts.py`.) Rejected: a rewrite of the builders on the repo's
  indicator state, which would be a redesign of the fact sheet (K2).
- **K9. The candle adapter.** `outlook/candles.py` re-exports from
  `indicators/candles/model.py`: `shape_of`, `classify_candle` under the name `classify`,
  `flow_state`, `lean_of`, `size_ratio`, and the state and threshold constants the copied
  `facts.py` reads. It defines the application's `Candle` shape (with `expected_bars` and the New
  York labels) and the application's `RELATION` table of `(state, words)`. So the copied file
  keeps its line `from . import candles as cm`. The differences found between the two candle
  files are in the table "Candle model differences".
- **K10. The loader does every read up front, and the builders stay pure.**
  `load_inputs(*, root, as_of, frame, bar_repo, pg_session_factory, market_hours)` is async and
  returns a `SheetInputs`. `ref` is `as_of` truncated to whole seconds, as an integer epoch.

  | read | rule | the application's read it replaces |
  |---|---|---|
  | contract | `bar_repo.resolve_front_month_instrument(root, ref - 86400 + 1, ref, sources=<both bar sources>)`: the contract with the most volume in the last 24 hours | `_resolve_contract` |
  | bars | `bar_repo.load_range(contract, ref - lookback_s + 1, ref - 60, sources=<both>)` | the bars reader |
  | book | the newest SNAPSHOT time at or before `ref` and after `ref - 86400`; then that snapshot's rows in the 5 s before it with `avg_volume > 0`, ordered by `price_zone` | the book reader, which has no lower bound |
  | prints | rows with `ts <= ref and ts > ref - max(PRINTS_WINDOWS[frame]) * 60`, ordered by `ts` | the prints reader |

  The loader raises `OutlookUnavailable` with the application's no-bars sentence when the resolve
  finds no contract or the bars read is empty. Every number arrives as a number. The session
  fields per bar come from a pure function `session_fields(ts, market_hours)`: the trading day's
  base date is `(ny - open).date()`; `sess_start` is `market_hours.open` on that date; `sess_end`
  is the start of `market_hours.daily_break` on the next calendar day; `ny` is `'YYYY-MM-DD
  HH:MM'`, `ny_min` is hour x 60 + minute, `ny_hm` is `'HH:MM'`; all on `market_hours.tz`.
  Rejected: raw SQL copied from the application for the bars (the repository already owns the two
  bar sources and their de-duplication); a read per builder (four awaits threaded through a file
  that is otherwise a copy).
- **K11. Product constants are the application's.** The `PRODUCTS` table is copied as it is, and
  one test pins its tick, t3 and decimals to `get_product(...)` for the three products (P36). Its
  gold cash window, 08:20 to 13:30, differs from the repo's `cash_session` (P37) and stays,
  because it is part of the fact sheet the model reads (K2).
- **K12. The model call is the application's code, run in a thread.** `models.ask` is synchronous
  `urllib`; the service awaits it through `asyncio.to_thread`. The key is read from the
  environment at call time under the application's own name, `OPENCODE_API_KEY`. The request
  headers keep the application's strings (`USER_AGENT`, `SESSION_PREFIX`), because the route is
  known to answer with them and a refused header would show only after the deploy. Rejected: the
  repo's providers (`ai/providers.py`), which have no retry turn that appends the model's failed
  answer; product-named header strings.
- **K13. What the bias does without the key, or when the provider refuses.**

  | case | what happens | what is stored |
  |---|---|---|
  | `OPENCODE_API_KEY` absent | `ask` returns no answer with the one attempt "OPENCODE_API_KEY is not set." and makes no network call (P46) | `status = no_answer`, with the facts |
  | the provider refuses or times out on every model | `ask` walks its four models, two attempts each, and returns no answer | `status = no_answer`, with the facts |
  | the sheet can't be built (stale bars, no bars) | `OutlookUnavailable` with the application's sentence; no model call | `status = unavailable`, the sentence in `error` |
  | anything else raises | the service catches it, logs `outlook.run_failed` | `status = failed`, `error` null |

  In every case the process goes on, the completion event is published, and nothing outside
  `booksmart.outlook` is called: the brief and the signal path share no lock, no state and no
  import with it.

### The store, the schedule, and a run on demand

- **K14. One table, `booksmart_data.outlook_runs`, and every run that starts is stored**, whatever
  started it and however it ended. Columns are in the table "`outlook_runs`". Retention is one
  more tuple in `_plain_table_prune_targets`, `("booksmart_data", "outlook_runs", "generated_at",
  staging_days)`. No secondary index (P85). `save_run` returns the new id, or None when the store
  isn't ready or the write fails; it never raises. Rejected: storing only answered runs (a close
  with no answer would then look like a close with no run); a column per answer field (the answer
  is drawn whole and never queried by field); the staging brief tables (K3 keeps the brief
  untouched).
- **K15. The schedule is the application's, gated to scheduled closes.** Frames and closes are the
  application's `CLOSES`: every half hour for `30m`; 02:00, 06:00, 10:00, 14:00, 17:00 and 22:00
  New York for `4h`. A run starts `SETTLE_SECONDS = 150` after its close. `next_refresh(now,
  frame, *, tz, settle_seconds)` is the application's function with the zone as a parameter,
  filled from `MarketHoursSpec.tz`. A close is scheduled when `market_hours.is_open(close_at - 1
  second)` is true (departure A1). `due_runs(now, armed, market_hours)` is pure: it returns the
  runs that are due, in the order `("30m", "4h")`, and the re-armed times. `schedule_loop` is one
  task per process beside `manual_brief_task`; it sleeps to the earliest armed time, runs what is
  due, and logs and continues on any error. A restart arms the next close and doesn't run a missed
  one. (Added 2026-10-05, between 09:47Z and 09:54Z, N44, the late-tick rule: when a frame is
  due, `due_runs` gives one run for it, for `latest_close(now, frame, ...)`, the newest close of
  the frame with `close + settle_seconds <= now`, and re-arms the frame with `next_refresh(now,
  ...)`. So a tick that wakes late answers the newest close once and never a backlog, as the
  application's tick does, P108.) Rejected: `add_cron_job` (no seconds field, and it runs on UTC, P66); UTC literals (the
  brief forbids them); catching up a missed close after a restart (the fact sheet would describe
  now under a past close's name).
- **K16. One run at a time per product, on the service's own lock.** One `asyncio.Lock`. A
  scheduled run waits for it, as the application queues a refresh behind a run in flight (P44). A
  request is refused while a run is in flight. Rejected: `brief_generation_lock`, because one
  `ask` can last 1,200 s (P45) and would hold up the hourly brief and the specialist snapshot the
  signal slots read.
- **K17. A run on demand is stored, and shown as one.** `trigger = on_demand`, `close_at` null,
  `as_of` the moment of the request. The live card shows it when it is the newest stored run for
  its frame, with the mockup's line "as of {HH:MM} NY · on demand". It never fills a grid cell
  and never counts in the since line. `request_run(frame)` returns `(accepted, running_frame)`
  at once and runs in a background task. GENERATE NOW is off at a past close (the mockup's rule)
  and while the market isn't open (departure M13); the server still stores `unavailable` for a
  request that arrives anyway.

### How the terminal gets it

- **K18. Two new events, both triggers and not payloads.** `OUTLOOK` is published when a bias run
  ends, in any status. `SPECIALIST_CYCLE` is published when a specialist run's fusion row is
  stored. On either, the page re-reads history; on `OUTLOOK` it also fetches the full row. Shapes
  are in the table "Events". Rejected: an event that carries the whole run (a third shape of one
  record and a large broadcast, while the fetch is needed anyway for the first load and a past
  close); a RUNNING event at the start of a run (P81).
- **K19. History for the grid is a domain; the full row is a keyed fetch.** `outlook_runs` joins
  the `get_history` registry with a lean row (ten fields), filtered by the product's root as the
  staging domains are (P65). `get_outlook_run {id}` returns the full row for the card and for a
  past close. `attempts` never goes on the wire: it holds a provider's name and an exception's
  text. Rejected: `get_history` with the full row (the grid needs ten fields of up to 48 runs and
  the card needs one whole run, so a full row on every page would spend the 240 KB page budget,
  `websocket/history_api.py:93`, on text the grid never draws); an instrument guard on
  `get_outlook_run` (the three products hold the same kind of data and one operator reads all
  three).
- **K20. Requests use the existing keyed-action path** (`_dispatch_history_action`), one mechanism
  for GENERATE NOW and for the cadence: `generate_outlook`, `get_outlook_run`,
  `get_specialist_cadence`, `set_specialist_cadence`. The server gets the service through
  `set_outlook_service`, on the `set_brief_deps` pattern; with none set, `generate_outlook`
  replies `outlook_unavailable`. Shapes are in the table "Actions". Rejected: the client's plain
  `set_settings` for the cadence (no validation at the point where a value that changes behaviour
  enters, and the client would compose another product's key).
- **K21. What changes in the WebSocket contract** (`frontend/contract/ws_contract.json`):

  | entry | change | phase |
  |---|---|---|
  | `history.specialist_findings` | gains `cells` as its 18th field | 1 |
  | `history.outlook_runs` | new, the ten lean fields; listed in `terminal_unused.history` until phase 5 | 3 |
  | `events.OUTLOOK` | new; listed in `terminal_unused.events` until phase 5 | 3 |
  | `events.SPECIALIST_CYCLE` | new; listed in `terminal_unused.events` until phase 5 | 4 |
  | `terminal_unused.events` | gains `MARKET_BRIEF` | 6 |
  | `terminal_unused.history` | gains `market_briefs`, `staging_market_briefs`, `mech_directives` | 6 |

  The backend keeps serving the brief event and the three brief domains; only the terminal stops
  declaring them. The four actions aren't in the contract file, which lists events and history
  only.

### The specialists: cells, the half-hour run, the cadence

- **K22. The delta and candle cells are stored with the run that produced them.** A nullable
  JSONB column `cells` on `staging_specialist_findings`: the delta cells on the `cumulative_delta`
  row, the candle cells on the `candles` row, null on the other five. `build_cells(ctx)` in
  `ai/specialist_cells.py` builds both from the context the cycle already holds (P23); it never
  raises, logs `specialist.cells_failed`, and returns an empty mapping on any error, so a cells
  fault can't abort a cycle. `save_staging_specialist_findings` gains the keyword `cells:
  dict[str, dict] | None = None`, keyed by specialist key. Both cards draw the stored cells of the
  run in force, live and at a past close (departure M4). Shapes are in the table "`cells`".
  Rejected: the live DELTA frame for the live card (two sources for one card, and the past close
  would still need the stored one); a rebuild from stored rows (P22); a separate table (a second
  write that can fail apart from its run).
- **K23. A half-hour specialist run is the panel stage and nothing else.** Context, panel,
  findings write with the cells, the mechanical swap, the fusion, and the fusion write with
  `cycle_mode = "half_hour"`. No directive row, no staging brief row, no `market_briefs` row, no
  `MarketBriefEvent`, nothing to Telegram, and **no install of the snapshot**, so the signal slots
  keep reading the hourly snapshot (P8). A prefactor extracts `ai/orchestrator.py:2665-2750`, the
  gates included, into `_run_panel_stage(self, instrument, *, cycle_mode)`, which returns a frozen
  record or None; `_build_specialist_bias_cycle` calls it first, and the new public method
  `generate_specialist_half_hour(instrument) -> bool` calls it alone. `log_scope` gains the value
  `specialist_half_hour`. Rejected: `generate_bias_brief` with `broadcast=False` (it saves a
  brief row, publishes `MarketBriefEvent`, and replaces the snapshot the signal slots read); the
  whole cycle with its result discarded (a directive row and a staging brief row every half hour
  that governed no slot); a `panel_only` flag with an early return (a return type that changes by
  flag, inside the function on the live path); a copy of the lines (two pipelines that drift); a
  separate table for half-hour runs (the page would read two domains for one grid).
- **K24. The cadence is a stored setting, one per product.** A row in
  `booksmart_data.user_settings` under the key `specialist_cadence.{root}`, holding the bare JSON
  string `"hour"` or `"half"` (the mockup's `data-mode` values). No migration (P69). A missing
  row, an unknown value or a read error reads as `hour`. `core/specialist_cadence.py` holds
  `CADENCES`, `read_cadence`, `write_cadence` and `half_hour_tick`. (Amended 2026-10-05, between
  09:19Z and 09:24Z, N41: this said `ai/specialist_cadence.py`. The WebSocket layer imports nothing from the AI
  layer at run time, P94, and the action handlers need these functions.) The two store functions
  use the store's module-level session, as `signals/repository.py` does. The page re-reads the cadence
  on each connect and on each `SPECIALIST_CYCLE` event, so a second open page catches up within
  one run and no broadcast is added. Rejected: one setting for all three products (a switch on
  the GC page would change ES and NQ unseen); an in-memory value (it reverts on a restart); an
  environment variable (not switchable from the page); a `config/` key (a live bind mount, read
  once per process).
- **K25. The half-hour tick.** One cron job, `half_hour_specialist_run`, at minute 30 of the hours
  the hourly brief's job already uses, registered after it. `half_hour_tick(*, root, market_hours,
  now, lock, run)` checks in this order and returns its reason: `closed` when
  `market_hours.is_open(now)` is false (the hourly run's own gate); `cadence_hour` when the
  cadence isn't `half`; `busy` when `brief_generation_lock` is held; otherwise it runs under that
  lock and returns `ran`. That is 23 runs per product per full session, at :30 from 18:30 to
  16:30 New York. Rejected: a run at 17:00's half hour or in the break (no hourly run exists
  there either); waiting for a held lock (the hourly cycle is the one that matters, and the next
  :30 is the retry).
- **K26. The page's live trigger for the specialists is a bus event from the panel stage.**
  `SpecialistCycleStored(cycle_id, cycle_mode, timestamp)` is published right after the fusion
  row is stored: one site that covers the hourly run, the catch-up job, the manual trigger and the
  half-hour run. The shadow-compare cycle has its own pipeline and publishes nothing. No guard
  around the publish (P82). **Amended 2026-10-05, between 09:19Z and 09:24Z, N41:** the specialist orchestrator's bus
  is its own and nothing bridges it to the WebSocket server (P93), so the publish alone would
  reach nobody. A module-level helper in `main.py`, `_forward_specialist_cycle_events(
  specialist_bus, main_bus)`, subscribes the main bus's `publish` to `SpecialistCycleStored` on
  the specialist bus, and `main()` calls it right after it builds that bus. The helper has its own
  test, because the orchestrator's test passes with or without the bridge. Rejected: keeping
  `MARKET_BRIEF` as the trigger (a half-hour run emits none, and the brief surface leaves the
  terminal); polling; a publish site per caller in `main.py` (two closures no unit test reaches);
  giving the specialist orchestrator the main bus (the class publishes `SignalGenerated` and
  `SignalUpdated` on `self.event_bus` at four sites, P95, so the private bus is what keeps a
  signal event of that instance away from the main bus's subscribers; sharing the bus removes
  that isolation on the emission path for the sake of one page trigger).
- **K27. The switch sits in the strip, after the `INTEL` title**, in the slot `IntelTabs` holds
  today, as a `Seg` with the group label "Specialist run cadence" and the two labels `ON THE
  HOUR` and `EVERY 30m CLOSE` (departure M1). A failed save leaves it on the previous value and
  raises a `Toast` (W13). Rejected: the Cycles head (two segmented switches side by side read as
  one control); a new head row over the specialist cards (an element the mockup lacks).
- **K28. `scripts/signal_review_dossiers.py` drops half-hour panels.** `load_panels` skips a row
  whose `cycle_mode` is `half_hour`, because its latest-before fallback would otherwise attribute
  a signal to a panel the signal path never read (P20). The other offline readers are Risks rows.

### The grid, and what a past close shows

- **K29. One window load, and the three grains are derived from it.** The window runs from the
  24th four-hour close back, less 4,500 s, to now. `specialist_findings` and `fusion_panels` load
  through the existing `pageRange`, and `outlook_runs` the same way.

  | grain | 24 columns cover | specialist rows on deploy day | bias rows on deploy day |
  |---|---|---|---|
  | 30m | 12 hours of open market | drawn: hourly runs are already stored, and each spans two columns | blank; the 30m row gains a cell per half hour, the 4H row a wide cell per 4H close |
  | 1H | 24 hours of open market | drawn | blank, then one cell per hour (30m row) and per 4H close |
  | 4H | 24 four-hour closes, which is four full sessions and about six calendar days across a weekend | drawn | blank; the row is full after four sessions |

  No backfill (P80). A run stored before the deploy has no cells, so its two cards show W10. On a
  `SPECIALIST_CYCLE` event the two specialist domains are re-read whole; on `OUTLOOK`,
  `outlook_runs` is. Rejected: a load per grain (three caches and a reload on every grain click,
  for a first load that is already bounded); an incremental merge by `since` (more logic for a
  small saving: six days of findings are 693 rows per product at the hourly cadence, P6, about
  twice that at `half`, against five pages of 240 KB; that last part is arithmetic, not a
  measurement, and R17 carries its trigger).
- **K30. The grid's rules.**
  - **Columns.** The last column is the newest scheduled 30m close at or before now, labelled
    `NOW`. Before it come the 23 newest scheduled closes on the grain. A close is a column when
    `isOpenIgnoringBreaks(cal, close - 1 s)` is true and the New York minute of `close - 1 s`
    isn't inside `[cal.close, cal.open)`, the daily break (P77).
  - **A specialist cell** shows the newest run with `generated_at <= close + 150 s` and
    `generated_at >= close - 4,500 s`; for `NOW`, `generated_at <= now` and `>= now - 4,500 s`.
    4,500 s is the backend's own validity for a specialist snapshot (`main.py:616-636`).
  - **A bias cell** for a frame shows the scheduled run whose `close_at` equals that frame's
    latest scheduled close at or before the column's time. This is what carries a 4H answer
    across the finer columns, as the mockup does (P75).
  - **Merging.** Adjacent columns that resolve to the same run draw as one wide cell. So an
    hourly run spans two 30m columns and a half-hour run one, and the grid needs no rule for a
    switch of cadence. At the 1H and 4H grains a :30 run between columns isn't drawn.
  - **A cell's value.** Specialist rows: `defer` when the finding is degraded, else long, short
    or neutral by `bias`. The `fusion` row: by `dominant_side`. Bias rows: long, short or none by
    `permission` for an answered run; `defer` for `no_answer`, `unavailable` and `failed`; blank
    for no run.
  - **Selecting a column** shows the specialist run in force there and, for each frame, the
    stored bias run for that frame's latest close at or before it, fetched whole through
    `get_outlook_run`. The strip's `#cycT` is the specialist run's New York time. `#cycS` is its
    UTC time, then "hourly run" when the fusion row's `cycle_mode` is `live_bias` or "half-hour
    run" when it is `half_hour` (departure M5), then " · in force at {HH:MM}" when the run's
    minute differs from the selected close.
  - **"Deferred in view"** lists `{failure_class} × {n} ({key})` over the grid's columns, or the
    mockup's "none in view". `volume_profile` is left out everywhere on the page.
- **K32. The FUSION line draws one backend field per item.** `long` is `long_alignment_score`,
  `short` is `short_alignment_score`, `dominant` is `dominant_side`, `flow` is the flow vote's
  `agreement`, and `dimensions` is `{dimensions_aligned} / 5`: the aligned count over the five
  dimensions that can vote (departure M6). The brief's premise that the backend still counts
  `volume_profile` is false (P16), so the count needs no correction. A score draws with no
  decimals when it is whole, which it is by mechanism (`ai/specialists/fusion.py:357-360`) and on
  the 297 rows measured (P17), and with one decimal otherwise. Rejected: the mockup's pair of
  per-side counts, which on the backend's numbers are the `long` and `short` items of the same
  line, so the line would print two numbers twice.
- **K33. The since line, times, and a stale answer.**
  - The since line is computed over scheduled runs with an answer, for the frame. A streak of two
    or more: "{Head} for {k} closes, since {HH:MM} NY". A streak of one with an earlier, different
    answer: "Turned from {Head} at {HH:MM} NY, after {j} closes {long|short|aside}". One run with
    nothing before it, and every past close: the mockup's "Run on the {HH:MM} NY close". A run
    with no answer neither extends nor breaks a streak. The time in the first two is the run's
    own time, not the close.
  - Every displayed time is HH:MM on `MarketHoursSpec.tz`, truncated to the minute, so a run at a
    close plus 150 s shows as HH:02 or HH:32, as the mockup's samples do.
  - An answer is stale when 450 s have passed since the frame's latest scheduled close and no run
    is stored for that close: the 150 s settle plus two of the application's 150 s call ceilings.

### The port's proof, the copied files, and the signal path

- **K34. The port is shown equal to the application by captured fixtures.** A capture tool,
  `tasks/outlook-capture-fixtures.py`, is written by the implementer and run once by the
  dispatching session on the host, with the application's folder passed as an argument. It calls
  the application's own `facts.build` while it records what the four readers returned, and writes
  `tests/fixtures/outlook/{gc_30m,gc_4h,es_30m}.json.gz`. Two comparisons read each fixture: the
  port's `build` over the captured rows renders the captured sheet character for character and
  gives the same fact IDs, and the port's `session_fields` gives the captured `ny`, `ny_min`,
  `sess_start` and `sess_end` for every captured bar. This is the plan's one whole-object
  comparison, because the sheet's text is the contract with the application; its failure message
  names the first line that differs. Hand cases cover what a capture on an open market can't
  reach: the unknown-product sentence, the stale-bar sentence, the no-bars sentence and the
  unknown-frame fallback. The tool lives under `tasks/` because `scripts/` is copied into the
  image. Rejected: importing the application in a test (the product would depend on its folder);
  hand cases per threshold (P86: a second transcription of what the fixture already compares).
- **K31. The copied-file rule.** `prompt.py`, `validate.py` and `models.py` are copied with `cp`
  and not retyped, and `facts.py` is copied and then edited only as K8 says. In a copied file: a
  string literal is never changed; a comment-budget finding gets the line `# budget: copied from
  the half-hour chime application as it is`; a ruff finding is fixed only where the fix can't
  change behaviour (import order, an unused import) and otherwise gets `# noqa: <code>`. The
  implementer reports every such line, and the caller's check is `git diff --no-index
  --ignore-cr-at-eol -- <application file> <copied file>`, which must show those lines and no
  others. Ruff has no line-length rule here (P56), so a long line passes.
- **K35. The half-hour run's effect on what the signal slot reads is accepted as designed, and
  goes to the operator.** The run never installs a snapshot, but its `build_context` call adds
  one sampling instant per hour to two states the signal slot reads later (P9 to P12). The plan
  keeps the run as K23 has it, carries the effect as R1, and lists it under OPEN, as delta 1
  section 1 directs. The switch opens on `hour`, so the deploy changes nothing until the operator
  turns it. Rejected: a read-only mode of `build_context` (P90: it would thread through the
  engine, the heatmap and every getter this run didn't read, on the live path, for every caller);
  saving and restoring the two private states around the call (it breaks silently when a third
  state appears); a second `ContextEngine` (it would share the same trackers).

### The frontend's shape, and how the work lands

- **K36. The page is built beside the old one and swapped in once.** Phase 5 adds files and
  changes no route, so the page of today keeps working; phase 6 rewrites `IntelPage.tsx` and
  `intel.css`, swaps the subscription, and deletes what is superseded. Mockup classes are carried
  with the prefix `itl-`. An element that an existing component draws uses the component
  (`SummaryStrip`, `Seg`, `Chip`, `KillzoneChip`, `EmptyState`, `Toast`). The layout is the
  mockup's split inside `.dash`. `--mono` becomes `--font-mono`; `--sans` and `--top-h` aren't
  carried; `--fsd1` and `--fsd3` become the literals `1.5rem` and `.875rem`; the hatch is a class
  background in `intel.css` (P76). The states the mockup doesn't draw get the smallest treatment
  the terminal already has: one line of text from the wording table, in the place the missing
  thing would be. The component map and the deletions are in their own tables below.
- **K37. Six phases on one branch, one merge, one deploy.** Worktree
  `D:/bs-worktrees/bs-intel-part2`, branch `intel-part2`, base `main` at the go (P57). The caller
  runs the gates after each phase, merges once after phase 6 and its review, and deploys once.
  Rejected: merging the backend phases early (another session's deploy would then ship bias runs
  with no page to show them, which is a shadow stage); two deploys (the same, by design).
- **K38. Review need check: a review is needed.** The change reaches the running system through
  two migrations, a cron job and a loop task in `main.py`, and a prefactor of the live cycle
  function. So a plan review comes before the go, and one code review of the branch comes before
  the merge, with the affected files and their direct callers as its scope. Each waits for the
  operator's go in words.

Identifiers follow the order the decisions were taken, with one exception: the CONTRACT cites
K31, so the copied-file rule kept that number where it sits.

### Data shapes

**`cells`** (the JSONB value on a finding row; null on a row with no cells):

| on the row of | key | type | from |
|---|---|---|---|
| `cumulative_delta` | `timeframes` | list, one entry per name in the tracker's `TIMEFRAMES` order (`5m, 10m, 15m, 30m, 1h, 4h, 8h`) that `ctx["delta"]["timeframes"]` holds | |
| | `timeframes[].tf` | text | the timeframe's name |
| | `timeframes[].delta` | number or null | the row's `delta` |
| | `timeframes[].points` | number or null | the row's `returns_points` |
| | `timeframes[].verdict` | `FLAT`, `REWARDED`, `DIVERGENT`, `UNREWARDED`, or null | `axis_r_verdict(name, row)`; null when it returns None (P29) |
| | `timeframes[].below_floor` | boolean or null | the verdict's below-floor flag; null with a null verdict |
| | `session_delta` | number or null | `ctx["delta"]["full_session_cvd"]` (P24) |
| `candles` | `timeframes` | list in the order `15m, 30m, 1h, 4h, daily`; a timeframe the payload lacks is skipped | |
| | `timeframes[].tf` | text | the timeframe's name |
| | `timeframes[].state` | text | the candle's state |
| | `timeframes[].flow` | `FLOW_WITH`, `FLOW_AGAINST`, `FLOW_FLAT` | the candle's flow state |
| | `timeframes[].lean` | `UP`, `DOWN`, `NONE` | the candle's lean |

`build_cells` returns a mapping with the key `cumulative_delta` only when the context has a delta
state, and `candles` only when the candle payload has at least one timeframe.

**`outlook_runs`** (schema `booksmart_data`; no secondary index):

| column | type | null | meaning |
|---|---|---|---|
| `id` | BigInteger, identity, primary key | no | |
| `instrument` | Text | no | the product's root (`GC`, `ES`, `NQ`), the key the history domain filters on |
| `contract` | Text | yes | the contract the sheet was built on; null when none resolved |
| `generated_at` | timestamptz | no | when the run ended |
| `as_of` | timestamptz | no | the moment the sheet describes |
| `frame` | Text | no | `30m` or `4h` |
| `close_at` | timestamptz | yes | the scheduled close the run answers; null on a run on demand |
| `trigger` | Text | no | `scheduled` or `on_demand` |
| `status` | Text | no | `answered`, `no_answer`, `unavailable`, `failed` |
| `permission` | Text | yes | `LONG`, `SHORT`, `NONE`; set only when answered |
| `confidence` | Text | yes | `LOW`, `MEDIUM`, `HIGH`; set only when answered |
| `answer` | JSONB | yes | the validated answer as the model gave it: `permission`, `confidence`, `summary`, `reasons`, `would_change` |
| `facts` | JSONB | yes | `{"head": text, "facts": [{"id", "lean", "text"}]}`; null when the sheet couldn't be built |
| `model` | Text | yes | the ID of the model that answered (departure A6) |
| `attempts` | JSONB | yes | the application's attempts list; never on the wire |
| `error` | Text | yes | the application's sentence on `unavailable`; null otherwise |

**Wire rows.** Times go as ISO strings through the existing `_iso` helper. The lean row, for the
history domain: `id, generated_at, as_of, frame, close_at, trigger, status, permission,
confidence, model`. The full row, for `get_outlook_run`: the lean fields plus `contract, answer,
facts, error`.

**Events** (the contract's field lists; each frame also carries `eventType`):

| event | fields | bus class | published |
|---|---|---|---|
| `OUTLOOK` | `ts, id, frame, trigger, status` | `OutlookRunCompleted(id, frame, trigger, status, timestamp)` | by the service when a run ends; `id` is null when the store write failed |
| `SPECIALIST_CYCLE` | `ts, cycleId, cycleMode` | `SpecialistCycleStored(cycle_id, cycle_mode, timestamp)` | by the panel stage after the fusion row is stored |

Both are live-only: neither joins a replay registry (P60), and both names join `VALID_TOPICS`.

**Actions** (through `_dispatch_history_action`):

| action | request | reply | errors |
|---|---|---|---|
| `get_outlook_run` | `{id}` | `{"run": <full row>}` or `{"run": null}` | `bad_id` when `id` is absent or not an integer |
| `generate_outlook` | `{frame}` | `{"accepted": bool, "running_frame": "30m" or "4h" or null}` | `bad_frame`; `outlook_unavailable` when no service is set |
| `get_specialist_cadence` | `{}` | `{"cadence": "hour" or "half"}` | none |
| `set_specialist_cadence` | `{cadence}` | `{"cadence": <the saved value>}` | `bad_cadence`; `cadence_not_saved` |

`running_frame` is the frame of the run in flight when the request was refused, and null when it
was accepted.

**`SheetInputs`** (what the loader hands the builders; every row keeps the application's keys,
with numbers as numbers):

| field | type | holds |
|---|---|---|
| `resolved` | mapping | `instrument`, `ref_epoch`, `ref_ny`, `last_bar_epoch` |
| `bars` | list of mappings | the minute bars of the lookback, each with its session fields |
| `book` | list of mappings | the newest snapshot's rows |
| `prints` | list of mappings | one list, covering the longest prints window of the frame |

**A fixture file** (gzip JSON): `product, frame, as_of, resolved, bars, book, prints, sheet, ids`,
where `sheet` is the application's rendered text and `ids` the mapping its `FactSheet.ids()`
returned.

### Candle model differences

Delta 1 asks for each difference between `app/bias/candles.py` and
`indicators/candles/model.py`. Where they differ, the application's behaviour is kept.

| difference | application | repo | what the port does |
|---|---|---|---|
| the classifier's name | `classify` | `classify_candle` | the adapter exports the repo's function under the application's name |
| the relation table | maps a lean pair to `(state, words)` | `_RELATION` maps it to the state only, read through `relate` | the adapter carries the application's table; a test pins its nine states to `relate` |
| the candle record | `Candle` with `expected_bars` and New York labels | the repo's own record | the adapter defines the application's shape; the repo's functions read only `open`, `high`, `low`, `close`, `volume`, `delta` |
| aggregation | done by `facts.py`, which applies the half-of-its-minutes rule | `aggregate` applies the coverage rule itself | the copied `facts.py` keeps its own; the repo's `aggregate` isn't used |
| extra functions | none | `range_per_delta`, `build_candles`, `build_day`, `TIMEFRAMES` | not used by the sheet |

They agree on the nine thresholds, `_UP`, `_DOWN`, `shape_of`, the classifier's rule order,
`flow_state`, `lean_of` and `size_ratio` (P34).

### Table A: departures from the application

| id | departure | reason |
|---|---|---|
| A1 | A run is scheduled only for a close with `market_hours.is_open(close_at - 1 s)` true: 46 thirty-minute and 6 four-hour closes per full session. | The application tries all 54 a day, every day (P43). No candle closes at 17:30 or 18:00 New York, the mockup's grid hides both, and without the gate every break, weekend and holiday would store a refused row at each try. |
| A2 | The book read looks back 24 hours only. | The table has about 1.2 million rows and no index on the contract (P42). The sheet's text can differ only when the newest snapshot is over 24 hours old while the newest bar is under 10 minutes old. |
| A3 | The contract is resolved through `resolve_front_month_instrument` with `LIKE '{root}%'`. | The repository owns that read; ten days of bars hold one contract per product (P39). |
| A4 | Bar lookbacks are in seconds, not SQL intervals. | The repository takes epochs. The spans are the same: 5 and 10 days. |
| A5 | All three products run, on every scheduled close. | The terminal has an Intel page for each (a reading under K2). |
| A6 | The stored `model` is the model's ID, mapped from the label `ask` returns through `MODELS`. | The mockup's byline shows the ID. |
| A7 | The service takes `frame` as an argument. | The application parses it from a typed request line; the terminal sends a field. Its three request-line tests aren't ported. |
| A8 | The key is read in the product's environment. | The application reads its own; the name is the same. |
| A9 | `ask` runs through `asyncio.to_thread`. | The product is async; the call's code is unchanged. |
| A10 | `next_refresh` takes the zone as a parameter. | The zone comes from `MarketHoursSpec.tz`; the brief forbids a literal. |
| A11 | Every run is stored. | The application keeps none; the grid and a past close need them. |
| A12 | The attempts list isn't drawn. | It holds a provider's name and an exception's text (delta 1 section 4). |
| A13 | `sess_end` is the start of `daily_break` on the next calendar day. | The application adds 23 hours to the session's start in SQL; the two are equal for the three products (P38). |
| A14 | The `ny` strings are formatted in Python. | The application formats them in SQL; the fixture's session comparison pins them equal. |
| A15 | `BiasUnavailable` is named `OutlookUnavailable`. | K5. |
| A16 | The candle functions come from the repo through the adapter. | Delta 1 section 2; see "Candle model differences". |
| A17 | `frame_of` tests membership in `CLOSES`. (Written 2026-10-05 by the third run, from step 2.9; P129.) | The application tests it in `FRAMES`, which also holds its request lines, tab words and button words, none of which is ported (A7). The two mappings have the same two keys, `30m` and `4h`, so the function returns the same frame for every input. |
| A18 | An empty bar read is refused with the application's own sentence, `No {root} minute bars in the 24 hours before the request.` (Written 2026-10-05 by the third run, from steps 2.6 and 2.7; P130.) | The state is a contract that resolves and has no bar at or before one minute before the reference inside the lookback. The application has no branch for it: it converts `last_bar_epoch` with `int(...)` and then indexes `bars[-1]`. A refusal in words is what an `unavailable` run stores and what W5 draws. |
| A19 | The reference is the request's time cut to the whole second. (Written 2026-10-05 by the third run, from steps 2.6 and 2.7; P123, P131.) | The application takes it in SQL as `extract(epoch from now())::bigint`, and that cast rounds to the nearest second on Postgres (P123). The port takes the time once in Python and hands one integer to every reader, so the two can differ by one second for the same instant, on a sheet whose times are written to the minute. Cutting never names a reference later than the request. |

Kept as they are, and so not departures: the `PRODUCTS` table with the gold cash window of 08:20
to 13:30, `USER_AGENT`, `SESSION_PREFIX`, `MAX_TOKENS = 24000`, `CALL_TIMEOUT_S = 150`, the four
models and their order, temperature 0.2, `SETTLE_SECONDS = 150`, every template of the sheet and
the prompt, every rule of the validation, and the start rule: a start arms the next close and
runs no missed one (`app/app.py:112`, `:788`, read 2026-10-05).

### Table M: departures from the mockup

| id | departure | reason |
|---|---|---|
| M1 | The cadence switch sits in the strip after the `INTEL` title, without the words TODAY and PLANNED. | The mockup has it in the sample-data banner, which the live page doesn't have (delta 1 section 1). |
| M2 | The delta card's `session` cell has no "pts" value. | The context holds no session price change (P25). |
| M3 | No `from cache` chip. | No stored column says a finding came from a cache (P26). |
| M4 | The delta and candles cards draw the stored cells of the run in force, not the live DELTA frame. | One source for the live card and a past close (K22); the mockup's note names the frame only as a source. |
| M5 | The strip's "hourly run" or "half-hour run" comes from the fusion row's `cycle_mode`. | The mockup reads it off the run's minute; a catch-up run off the hour is still an hourly run. |
| M6 | On the FUSION line, `long` and `short` are the backend's two scores and `dimensions` is `{dimensions_aligned} / 5`. | The mockup's fractions are sample numbers, and its per-side counts are the two scores (K32). |
| M7 | The banner, the NOTES button, the five design notes, the PLANNED tag and `#dimSeg` aren't built. | They are the mockup's own apparatus; the brief's anti-goals name the dimension cards. |
| M8 | The `KZ` chip is the existing `KillzoneChip`. | The terminal already draws it. |
| M9 | The fact text and the answer are the application's real output. | The mockup's are samples. |
| M10 | Mockup classes carry the prefix `itl-`; `--mono` is `--font-mono`; `--fsd1` and `--fsd3` are rem literals; the hatch is a class background. | The terminal's tokens and its css contract test (P76). No drawn difference is intended. |
| M11 | A frame button whose frame has no answered run shows no glyph. | The mockup always has an answer. |
| M12 | A run that isn't answered shows no verdict, no pips and no Reasoning fold. | The mockup always has an answer; the words are in W3 to W7. |
| M13 | GENERATE NOW is off while the market isn't open. | A run then can only answer that there is no bias to give, and it would replace the last answer on the card. |
| M14 | Over a weekend the next-run text keeps the mockup's one format, for example "next run 18:32 NY, in 49 h 15 min". | The mockup never crosses a day; a second format would be an element it lacks. |
| M15 | The page sits inside the terminal's shell and `.dash`, not the mockup's own top bar. | Brief ruling 6: Intel stays in the terminal. |
| M16 | A specialist that deferred draws the `DEFER` chip over its stored state and its stored sentence, and the `options` card of a product with no options read is that case. A card whose run stored no finding for it draws the terminal's "no reading" and no vote chip. (Amended 2026-10-05 by the second run, N56. The first wording was: "The `options` card of a product with no options read shows the terminal's "no reading" and a `DEFER` chip." It ran two cases together: a deferred finding always carries a state and a sentence, `src/booksmart/ai/mech_dimensions.py:122-136`.) | The mockup draws gold only. |
| M17 | The two folds of the BIAS card return to their defaults when the run drawn changes: Reasoning open and Facts closed for an answered run, Facts open for a run with no answer. On the mockup a fold stays as the trader left it, across a frame change too (`:543`, `:1014-1033`). (Written 2026-10-05 by the third run, from steps 5.31 and 5.32.) | W3 opens the facts under a run with no answer, so a fold's state has to belong to the run drawn. A fold left closed on one run would otherwise hide the only thing a run with no answer has to show. |
| M18 | A number on a card is written by the terminal's `products/format.ts`, which differs from the mockup's `sgn` (`:466`) in three places: a zero delta reads `+0` and a zero price change `+0.0`, where the mockup writes `0` and `0.0`; a price change of 1,000 points or more has no thousands separator; and a level has none either (`4298.5 support`, where the mockup's sample reads `4,298.5 support`, `:647`). A delta keeps its separator, and a negative keeps U+2212, as on the mockup. (Written 2026-10-05 by the third run, from the opening of phase 5 and N54; P127.) | Every other page of the terminal writes the same three quantities through these functions, and the FLOW page's AXIS R column shows the same delta and price change. A second formatter for one page would give one level two spellings. |
| M19 | The strip keeps `SummaryStrip`'s own pill as the last element, after the `KZ` chip, and it is the only place the word `LIVE` appears: it reads `LIVE`, `MARKET CLOSED` or `SCHEDULED BREAK` by the market's state while the page shows the live moment. The mockup's `#live` button is drawn only at a past close, where it reads `RETURN TO LIVE`, and the pill isn't drawn then (`live={false}`). The mockup draws the button always: `LIVE` and disabled when the view is live, before the `KZ` chip (`:316`, `:846-849`). (Written 2026-10-05 by the third run, from N55.) | The mockup's `LIVE` means "the view is live"; the terminal's means "the market is open and the feed is live" on every page (P128). Both on one strip would put the word twice with two meanings, and `LIVE` beside `MARKET CLOSED` over a weekend. W8 keeps the strip's MARKET CLOSED and SCHEDULED BREAK, so the pill stays and the button gives way. |

### Facts for the operator: the 30m setting

**What a 30m run costs** (delta 1 section 1 asks for it as a fact):

| quantity | value | label |
|---|---|---|
| model calls per run | none: every finding of the last 48 h is mechanical | measured, P1, P2 |
| time in the panel stage | 2 to 3 ms on average, 194 ms at worst, over six days | measured, P3 |
| time of a whole hourly cycle, which contains that stage | 5.5 s at worst over 48 h | measured, P4 |
| rows written per run | seven finding rows and one fusion row | mechanism, `signals/repository.py:613-667` |
| extra runs with the switch on | 23 per product per full session, at :30 from 18:30 to 16:30 New York | mechanism, K25 |
| if the LLM specialists are ever enabled | the panel stage would call them at :30 as well | mechanism, P5; carried as R9 |

**What the setting changes for each reader of the specialists' findings:**

| reader | with the cadence at `half` |
|---|---|
| the fusion | One more fused row per hour, from the same function and weights. |
| the directive | Nothing. None is built at :30. |
| the installed snapshot, and so the directive the signal slots read | Nothing. A half-hour run never installs (K23, P8). |
| **the signal slot's context** | **One more sampling instant per hour, at :30, for the value-area excursion state and for the heatmap's absorption baselines (P9 to P12). The size of the effect on any signal isn't measured. R1, and OPEN.** |
| the brief and Telegram | Nothing. No brief row, no event, no message. |
| the terminal | The half-hour read is drawn. |
| the daily digest | `findings` and `panels` rise while `briefs` and `complete_cycles` don't (P19). |
| `scripts/candle_replay.py` | Nothing: it reads `live_bias` rows only (P21). |
| `scripts/signal_review_dossiers.py` | Nothing after step 4.9; before it, a half-hour panel could be attributed to a signal (P20). |
| `scripts/score_dimension_states.py`, `scripts/failed_auction_census.py` | Twice the sampling density while the switch is on, separable by joining a finding to its fusion row on `cycle_id`. R10. |
| `scripts/replay_mech_directive.py` | A half-hour cycle has no staging brief to compare. R10. |

**Model calls a day for the bias** (delta 1 section 2 asks for it as a fact). The product makes 52
scheduled runs per product per full session, 46 on the 30m frame and 6 on the 4H frame, so 156 for
three products. Each run is at least one model call and at most eight (four models, two attempts
each), and at most 1,200 s (P45). The application's own schedule makes 54 tries per product a day
(48 half-hour closes and 6 four-hour closes, P43), 162 for three. On a full session 53 of the 54
reach the model, 159 for three: its 17:30 try finds bars over ten minutes old and is refused
before any call. That last sentence is derived from the application's stale rule and the daily
break, not observed on a run. This plan's gate drops the 17:30 and 18:00 tries (A1). On a weekend
or a holiday the product makes no run at all. Tokens per call aren't measured (P55), and are
under OPEN.

### Wording the mockup doesn't have

This table is a recommendation of the session that the operator went with (D298, delta 1 section
4). `{frame}` is `30m` or `4H`; every time is HH:MM on the New York clock. Words the mockup
already has aren't repeated here: the working line "Reading the tape and asking the model… {n}s",
the lines "as of {HH:MM} NY · after the {HH:MM} close", "as of {HH:MM} NY · on demand", " · a
{frame} run is in progress", "as of {HH:MM} NY · return to live to generate", "Run on the
{HH:MM} NY close", and "none in view".

| id | state | exact words | where |
|---|---|---|---|
| W1 | no run is stored yet for the frame | `No {frame} answer yet.` | the BIAS card, in place of the verdict; the next-run line under it says when |
| W2 | stale: 450 s past the frame's latest scheduled close, with no run for it | the as-of line gains ` · no answer yet for the {HH:MM} close` | the BIAS card's status line |
| W3 | a scheduled run ended with no valid answer | `No valid answer for the {HH:MM} NY close. The facts below are as of {HH:MM} NY.` | the BIAS card, in place of the verdict; the Facts fold is drawn open |
| W4 | a run on demand ended with no valid answer | `No valid answer on demand. The facts below are as of {HH:MM} NY.` | the same |
| W5 | the sheet couldn't be built | the application's own sentence from the stored run, as it is | the BIAS card, in place of the verdict |
| W6 | a scheduled run didn't finish | `The run for the {HH:MM} NY close did not finish. There is no answer for this close.` | the BIAS card, in place of the verdict |
| W7 | a run on demand didn't finish | `The run on demand did not finish. There is no answer from it.` | the same |
| W8 | the market isn't open | the as-of line gains ` · market closed` or ` · scheduled break`; GENERATE NOW is off | the BIAS card's status line; the strip keeps its existing MARKET CLOSED and SCHEDULED BREAK treatment |
| W9 | no specialist run is in force at the selected close | `no specialist run in force`; `#cycT` shows `—`; each card shows the terminal's `no reading`; the FUSION line shows the terminal's `no fused panel for this cycle` | the strip, the cards, the FUSION line |
| W10 | the run in force has no cells stored | `No timeframe cells for this run.` | the delta card and the candles card, in place of the cells; the counted line, the vote line and the H12 sentence aren't drawn |
| W11 | a GENERATE NOW request didn't go through | the as-of line gains ` · the request did not go through` | the BIAS card's status line, until the next event or request |
| W12 | a past close has no stored run for the frame | `No stored answer for the {HH:MM} NY close.` | the BIAS card, in place of the verdict |
| W13 | the cadence wasn't saved | `Specialist cadence not changed.` | a `Toast`; the switch stays on its previous value |
| W14 | loading | `loading the last answer…` on the BIAS card; the terminal's `loading specialist cycles…` with `hydrating the newest panels` on the right | each column's body |
| W15 | a load failed | `bias query failed` on the BIAS card; the terminal's `specialist query failed` on the right | each column's body |
| W16 | the window load was cut at its page limit | the span line gains ` · older columns not loaded` | the Cycles card's span line |
| W17 | no specialist run is stored at all | the terminal's `no specialist cycles yet` | the right column's body |

### The component map

Every file under `frontend/src/features/intel/` at `bab53de5` (25 files, P70).

| file | fate | by what |
|---|---|---|
| `IntelPage.tsx` | changed: rewritten | the mockup's page (phase 6) |
| `IntelPage.test.tsx` | changed: rewritten | the new page's tests |
| `intel.css` | changed: rewritten | the `itl-` rules |
| `BriefsReader.tsx` | deleted | nothing (K3) |
| `useBriefs.ts` | deleted | nothing |
| `parseBrief.ts`, `parseBrief.test.ts` | deleted | nothing |
| `format.ts` | deleted | `intelTime.ts` (`nyHm`); `ageLabel` has no other importer (P72) |
| `intelHistory.test.tsx` | deleted | the tests of `useOutlook` and `useCycleWindow` |
| `specialists/specialistCache.ts` | reused | |
| `specialists/specialistCycle.ts` | changed | gains `cells` in phase 5; `CycleBrief`, `CycleMech`, `normalizeBrief`, `normalizeMech`, `parseDirectiveBias`, `HealthRow`, `aggregateHealth`, `DIMENSION_CARDS` and `TIMELINE_DIMENSION_ROWS` go in phase 6 |
| `specialists/specialistCycle.test.ts` | changed: rewritten for what stays | |
| `specialists/SpecialistsPage.tsx`, `SpecialistsPage.test.tsx` | deleted | `IntelPage.tsx` |
| `specialists/PanelNow.tsx`, `PanelNow.test.tsx` | deleted | `SpecialistCard.tsx`, `DeltaCard.tsx`, `CandlesCard.tsx` |
| `specialists/FusionStrip.tsx`, `FusionStrip.test.tsx` | deleted | `FusionLine.tsx` |
| `specialists/CycleTimeline.tsx`, `CycleTimeline.test.tsx` | deleted | `CycleGrid.tsx` |
| `specialists/HealthTiles.tsx` | deleted | nothing: the mockup has no health tiles; "Deferred in view" is in `CycleGrid.tsx` |
| `specialists/IntelTabs.tsx` | deleted | nothing: the mockup has no tabs |
| `specialists/useSpecialistCycles.ts`, `useSpecialistCycles.test.tsx` | deleted | `useCycleWindow.ts`, `pageRange.ts` and their tests |
| `specialists/specialists.css` | deleted | `intel.css` |

New files, all in phase 5: `intelTime.ts`, `intelView.ts`, `wording.ts`, `outlook/outlookRun.ts`,
`outlook/useOutlook.ts`, `outlook/BiasCard.tsx`, `specialists/pageRange.ts`,
`specialists/useCycleWindow.ts`, `specialists/useCadence.ts`, `specialists/CadenceSeg.tsx`,
`specialists/SpecialistCard.tsx`, `DeltaCard.tsx`, `CandlesCard.tsx`, `FusionLine.tsx`,
`CycleGrid.tsx`, `testSupport.tsx`, each with its test file except `testSupport.tsx`.

**Amended 2026-10-05T14:38Z by the third run, to agree with phase 5 as it is written.** The
table and the sentence above were written before phase 5; where they differ from this paragraph,
this paragraph holds.

- **The new files of phase 5 number 30**, all under `frontend/src/features/intel/`: fifteen
  modules, thirteen test files and two files of test support.

  | module | its test file | steps |
  |---|---|---|
  | `specialists/pageRange.ts` | none of its own: `specialists/useCycleWindow.test.tsx` pins it, and step 5.20 carries its mutation | 5.1 |
  | `intelTime.ts` | `intelTime.test.ts` | 5.7, 5.8 |
  | `outlook/outlookRun.ts` | `outlook/outlookRun.test.ts` | 5.11, 5.12 |
  | `wording.ts` | `wording.test.ts` | 5.13, 5.14 |
  | `intelView.ts` | `intelView.test.ts` | 5.15 to 5.18 |
  | `specialists/useCycleWindow.ts` | `specialists/useCycleWindow.test.tsx` | 5.19, 5.20 |
  | `outlook/useOutlook.ts` | `outlook/useOutlook.test.tsx` | 5.21, 5.22 |
  | `specialists/useCadence.ts` | none of its own: `specialists/CadenceSeg.test.tsx` is its seam | 5.24 |
  | `specialists/CadenceSeg.tsx` | `specialists/CadenceSeg.test.tsx` | 5.23, 5.24 |
  | `specialists/SpecialistCard.tsx` | `specialists/SpecialistCard.test.tsx` | 5.25, 5.26 |
  | `specialists/FusionLine.tsx` | `specialists/FusionLine.test.tsx` | 5.25, 5.26 |
  | `specialists/DeltaCard.tsx` | `specialists/DeltaCard.test.tsx` | 5.27, 5.28 |
  | `specialists/CandlesCard.tsx` | `specialists/CandlesCard.test.tsx` | 5.27, 5.28 |
  | `specialists/CycleGrid.tsx` | `specialists/CycleGrid.test.tsx` | 5.29, 5.30 |
  | `outlook/BiasCard.tsx` | `outlook/BiasCard.test.tsx` | 5.31, 5.32 |
  | `testFixtures.ts`, `testSupport.tsx` | test support, no test file (K46) | from 5.7 and 5.19 |

  The first fifteen rows are the modules, and thirteen of them have a test file of their own.
  The last row is the two support files. `SpecialistCard.tsx` also exports `VoteChip`, which the
  delta card, the candles card and the FUSION line import.
- **`specialists/specialistCache.ts` is changed, not only reused**: step 5.2 moves
  `SpecialistCyclesResult` and `Status` into it, and phase 6 rewords its header comment, which
  names `IntelTabs` and the hook that go.
- **`specialists/specialistCycle.ts`** gains `deltaCells` and `candleCells` in steps 5.9 and
  5.10. What it loses in phase 6, and the fate of each name that the deletions orphan, is in
  phase 6's step for that file, which supersedes the table's list for it. (Phase 6 isn't on disk
  at this write; its step numbers are filled in here when it is.)
- **Existing files that phase 5 changes outside `features/intel/`** (the table above lists only
  that folder): `frontend/contract/ws_contract.json` (step 5.3), `types/events.ts`,
  `types/history.ts`, `services/mock/fixtures/events.ts` and `services/mock/history.ts` (step
  5.4), and `services/datasource/MockDataSource.ts` with its test (steps 5.5 and 5.6).

### Deletions that the go covers

The operator sees this list before the go (delta 1 section 3). Phase 6 makes every one of them.
No file here belongs to the backend, and the backend's brief isn't touched.

**Whole files, under `frontend/src/features/intel/`** (19): `BriefsReader.tsx`, `useBriefs.ts`,
`parseBrief.ts`, `parseBrief.test.ts`, `format.ts`, `intelHistory.test.tsx`,
`specialists/SpecialistsPage.tsx`, `specialists/SpecialistsPage.test.tsx`,
`specialists/PanelNow.tsx`, `specialists/PanelNow.test.tsx`, `specialists/FusionStrip.tsx`,
`specialists/FusionStrip.test.tsx`, `specialists/CycleTimeline.tsx`,
`specialists/CycleTimeline.test.tsx`, `specialists/HealthTiles.tsx`, `specialists/IntelTabs.tsx`,
`specialists/useSpecialistCycles.ts`, `specialists/useSpecialistCycles.test.tsx`,
`specialists/specialists.css`.

**Whole files, elsewhere** (2): `frontend/scripts/headless-p9.mjs` and
`frontend/scripts/headless-p12.mjs`, which check only the briefs reader and the specialists
detail route (P73).

**Lines and entries** (citations against `bab53de5`):

| file | what goes |
|---|---|
| `frontend/package.json` | the scripts `headless:p9` and `headless:p12` (`:21-22`); the dependency `react-markdown` (`:44`, P71), its line removed by hand. `frontend/package-lock.json` then follows through the caller's `npm install --package-lock-only --ignore-scripts` (step 6.5). (Amended 2026-10-05T09:28:52Z, N43: this said `npm uninstall react-markdown`. In a worktree whose `node_modules` is a junction, that would delete the package from the main tree's `node_modules`, where the briefs reader still imports it until the merge; P100 to P102.) |
| `frontend/knip.json` | the `react-markdown` entry under `ignoreDependencies` (`:4-6`) |
| `frontend/src/app/DetailRoute.tsx` | the `intel/specialists` branch (`:9`, `:11-14`, `:24`); a bookmarked `/gc/intel/specialists` then follows the existing unknown-detail redirect (P78) |
| `frontend/src/types/events.ts` | `'MARKET_BRIEF'` (`:37`), `MarketBriefEvent` (`:252-253`), its event-map line (`:549`) |
| `frontend/src/types/history.ts` | `'market_briefs'` (`:42`), `'staging_market_briefs'` (`:47`), `'mech_directives'` and its comment (`:48-49`) |
| `frontend/src/services/ws/topics.ts` | `intel: ['MARKET_BRIEF']` (`:48`) becomes `intel: ['OUTLOOK', 'SPECIALIST_CYCLE']` |
| `frontend/src/services/mock/orchestrator.ts` | the brief line (`:44`) |
| `frontend/src/services/datasource/MockDataSource.ts` | the brief imports (`:38-40`), the cases `list_briefs`, `get_brief`, `generate_brief` (`:190-196`), `listBriefs` and `getBrief` (`:250-278`) |
| `frontend/src/services/mock/history.ts` | every entry and builder for `market_briefs`, `staging_market_briefs` and `mech_directives` (`:34`, `:47-53`, `:91-101`, `:131-135`, `:153-161`, `:549`, `:624-662`) |
| `frontend/src/services/mock/fixtures/events.ts` | `buildMarketBrief` (`:410-412`) and its map entry (`:1138`) |
| `frontend/src/app/sections.ts` | the Intel section's description and chips (`:101-109`) are rewritten for the new page, not deleted |
| `frontend/src/services/ws/latestFrameCache.ts`, `frontend/src/features/flow/regimeTransition.ts` | one comment each (`:20`, `:146`) names a thing that goes; the comment is reworded |
| `frontend/contract/ws_contract.json` | nothing is deleted: `MARKET_BRIEF`, `market_briefs`, `staging_market_briefs` and `mech_directives` are added to `terminal_unused` (K21) |

Line numbers are hints once phase 5 has added lines to these files; the implementer anchors on
the identifier.

### Decisions taken while phases 3 to 6 were written (the second run, N45)

Each is a working choice inside this plan. None changes a decision above; where one fills a gap
that a decision left, it says which.

- **K39. `OutlookService` takes its four outside-world calls as constructor arguments with
  defaults:** `load` (the loader's reads), `ask` (the network call), `clock` (the wall clock) and
  `sleep` (the timer). `main.py` passes none of them. The tests of steps 3.1 and 3.3 pass fakes,
  so they need no socket, no sleep and no wall clock, and they don't depend on how the service
  imports a name. Rejected: `monkeypatch` on the service module's names (each test would then be
  tied to the module's import lines, and the wall clock has no name to replace); the real loader
  over a fake repository in the service's tests (step 2.6 already pins the loader, and a captured
  fixture gives a real sheet in one line).
- **K40. The `outlook_runs` history domain projects its ten wire columns** through
  `_WIRE_COLUMNS`, the mechanism `specialist_findings` uses (`websocket/history_api.py:1015`,
  `:1447-1456`). It fills in K19: without it a page would select the `facts`, `answer` and
  `attempts` of every run and drop them. Rejected: a plain `select(model)` with a lean
  normalizer.
- **K41. The tests of the two trigger events share one new file,
  `tests/websocket/test_trigger_events.py`**, with its own server builder and client attach, as
  five files under `tests/websocket/` already have their own. Rejected: adding the tests to
  `tests/websocket/test_subscriptions.py`, which would put one more file in the caller's
  baselines for two steps.
- **K42. The panel stage returns a frozen dataclass, `PanelStage`,** with the thirteen names that
  the directive half reads (measured, N41), and `_build_specialist_bias_cycle` binds them back
  under the same names, so the prefactor edits no line of the directive half. It fills in K23's
  "a frozen record". Rejected: a tuple of thirteen (the one call site would name them by
  position); a mapping (a misspelt key fails at run time, and a missing dataclass field fails in
  ruff); `SpecialistBiasCycleBuild` reused (it carries what the directive half produces).
- **K43. `SpecialistCycleStored` and its publish land in the pair 4.2 and 4.3, with the half-hour
  method,** and the WebSocket half follows in 4.4 and 4.5, because the factory of step 4.4 builds
  an instance of the class. The tests of step 4.2 import the class inside one helper, so the
  existing test file still collects at the red commit. Rejected: the type in the WebSocket pair
  (the publish would then have no red test at the orchestrator, which is where its order against
  the fusion write is decided).
- **K44. The cadence module's edges.** `write_cadence` doesn't validate, because the action owns
  the error name `bad_cadence` and `read_cadence` reads any unknown value as `hour`; the tick
  returns `ran` whatever the run returned, because the panel stage logs its own failure; and a
  run that raises isn't caught, because `async with` frees the lock and the scheduler logs a
  job's exception. A free `asyncio.Lock` with no waiter is taken without a suspension (the host's
  Python 3.12.10, `asyncio/locks.py:98-101`, read at 11:52Z), so no other task runs between the
  `locked()` check and the `async with`; if a waiter is queued, the tick waits its turn behind
  it, which costs nothing but the order. Rejected: a `try` around the run that returns a fifth
  reason (nothing reads it).

The four below are phase 5's. The second run designed its steps on them and ended before it wrote
them down; the third run wrote them at 2026-10-05T14:33Z from the steps that cite them and from
notes N48 to N56, and each says which lines it was read from.

- **K45. The page's rules live in four pure modules, the hooks only read, and a component draws a
  model.** `intelTime.ts` holds the clock rules (closes, frames, the New York texts);
  `intelView.ts` holds what each part of the page shows (`voteOf`, `cycleInForce`, `gridModel`,
  `stripModel`, `fusionLine`, `deltaCount`, `candleVote`, `h12Sentence`, `biasView`);
  `wording.ts` holds table W; and `outlook/outlookRun.ts` holds the normalizers of a stored run.
  A hook reads the data source and returns rows. A component takes its model as props and reads
  no store, no data source and no clock; `CadenceSeg` is the one exception, because the switch is
  a control with its own read and write (step 5.24). So a rule is pinned by a small test on a
  return value (steps 5.7 to 5.18), and a component test asserts only what is drawn. Read from:
  steps 5.7 to 5.18, and the opening lines of steps 5.30 and 5.32. Rejected: the rules inside the
  components, as `SpecialistsPage.tsx` has them today (each rule would need a rendered page and a
  fake clock to pin); one module for all of it (the clock rules have no knowledge of a finding,
  and the two halves change for different reasons).
- **K46. The hook and component tests of phase 5 run on the terminal's own fake data source,
  and mock nothing.** `createFakeDataSource()` and `renderShell` of `frontend/src/test/
  shellHarness.tsx` (`:77`, `:87`) are the harness; a reply is a value, a function of the
  request's params, a parked promise or a rejection. A hook that needs the time takes `nowMs` as
  an argument with `Date.now` as its default, so no test uses a fake timer or waits on the wall
  clock. The shared rows live in `features/intel/testFixtures.ts`, a `.ts` file with no
  component in it, and the shared render helpers in `features/intel/testSupport.tsx`, which
  exports what `shellHarness.tsx` exports in kind (functions that render), so neither trips the
  `react-refresh` lint rule. No line cites this number; it records the choice that steps 5.5,
  5.19, 5.21 and 5.23 make. Rejected: moving `makeDs` out of `useSpecialistCycles.test.tsx`
  (it answers by domain only and records no params, and the old test, which phase 6 deletes,
  would be edited in phase 5); `vi.mock` on the data-source module (it mocks the seam the hook
  is tested through); `vi.useFakeTimers` (the async harness of `shellHarness.tsx` resolves on
  real microtasks, and a fake clock under it is where a small test starts to hang).
- **K47. A card on the specialists' side draws the mockup's own words, each chosen by a stored
  value, and nothing that the run didn't store.** Four places: (1) the vote chip is the mockup's
  `CHIP` (`:763`) on `voteOf`'s letter, so a deferred finding reads `DEFER` and never `NEUTRAL`;
  (2) the delta card's counted line and each cell's reward word come from the stored cells
  (`verdict`, `below_floor`), and the terminal's `features/flow/axisR.ts` isn't called, because
  `axisRLong` needs a side that a stored cell doesn't carry (N48); (3) the candles card's vote
  line is the stored 30m lean, and its H12 line is the mockup's three sentences (`:890`) on the
  stored 15m state: `BUYERS_IN_CONTROL` refuses a SHORT, `SELLERS_IN_CONTROL` refuses a LONG,
  and any other stored state "refuses nothing. Both sides pass." This supersedes N37's "anything
  else draws nothing"; N49 holds the reading; (4) the chip after the FUSION line is the engine
  name that the run stored, the `model` of the cycle's findings, and no chip is drawn when the
  findings carry none or disagree. The mockup's chip there is the literal `mech-dimensions-v1`
  (`:419`), which is what a mechanical run stores (P126); the page derives it, in step 6.1.
  Read from: steps 5.25 to 5.28 and N49 at "K47 below locks it". Rejected: a literal
  `mech-dimensions-v1` (it would be a false statement on the first cycle that an LLM panel
  produced); a sentence synthesised in the frontend where a cell is missing (W10 says so
  instead); the H12 line hidden for every state but the two that refuse (the mockup draws it
  always, and "refuses nothing" is what a trader needs to read on the other states).
- **K48. The bias list lives in `useOutlook`'s own state, and the GENERATE NOW wait ends on
  exactly four things.** The list isn't cached across a remount. The specialists' cache
  (`specialistCache.ts`, a zustand store) exists because `IntelTabs` navigated with `<Link>`, so
  each tab switch unmounted the page (`specialistCache.ts:4-7`, P125); phase 6 deletes
  `IntelTabs` and the second route, so the page unmounts only when the trader leaves Intel for
  another section. A return then shows W14 on the bias column for one list read and one
  `get_outlook_run`, while the right column draws at once from the specialists' cache, which
  `useCycleWindow` keeps (K29). The wait starts at the click, and ends on: the `OUTLOOK` event
  whose `trigger` is `on_demand`; a reply `accepted: false` that names a `running_frame`, which
  sets `busyFrame` (W12); any other reply or a rejected request, which sets `requestFailed`
  (W11); and a reconnect. A scheduled run's event never ends it, and `accepted: true` changes
  nothing, because the answer arrives as an event and not as the reply (K17). Read from: step
  5.22's rows "where the list lives", "the reply to `generate_outlook`", "an `OUTLOOK` event"
  and "a reconnect". Rejected: a second zustand cache for the runs (it buys one spared read on
  a return from another section, and a cache next to a guard needs its own expiry rule: a
  product switch, a reconnect and a truncated read would each have to clear it; R22 names the
  trigger that would reopen this); ending the wait on a timer (every run that ends publishes
  `OUTLOOK`, in any status, K18, and a process that dies inside a run drops the socket, which
  the reconnect rule covers; so a timer in the page could only end a wait whose run is still
  going, and re-arm a button that the lock of K16 would then refuse).

## Steps

### How a step reads

Each step is written `[change] -> verify: [check]`, carries a mark, and is one commit.

| mark | what it is |
|---|---|
| P | prefactor: code moves and behaviour doesn't change. It touches no test file. (A move of test support alone is also marked P; it edits no assert.) |
| R | red: tests alone, committed failing for the reason the step states |
| G | green: only the code that turns the red tests of the step before it green |
| tool | a script under `tasks/` that isn't product code |
| caller | a step of the dispatching session, never the implementer's |

- No step holds a body. A step names the file, the symbol, the behaviour, the test's name, and the
  one assertion that fails red, with its values. The implementer writes the code.
- **A red step's output** is the failure the step names. If a red test fails for another reason,
  or passes, the implementer stops and reports it.
- **A pass prints**, for pytest, `N passed` for a new file, and "the baseline plus N" for a file
  that exists today, where the baseline is the caller's count (see "Baselines"). For vitest it
  prints `Test Files  1 passed (1)` and `Tests  N passed (N)` for a new file.
- **New backend tests** are `async def` where they touch the store, carry no size mark (so they
  are small), and use no sleep, socket, subprocess or wall clock. They assert through a stored
  row, a return value or a published event, never on a private attribute. `tests/outlook/` gets
  no `__init__.py`, as `tests/websocket/` has none, so every file in it has a unique basename
  (`test_outlook_*.py`, P116).
- **A mutation**, where a step lists one, is run after the green commit exists: make the break,
  run the step's command, see the named test fail, undo it with `git checkout -- <file>`, and
  confirm `git status --short` no longer lists the file. Each mutation and what failed goes in the
  phase report. A mutation that no test kills is a finding to report, not a pass.
- **Line numbers** are against `bab53de5` and are hints; anchor on the identifier.

### The worktree and its base (caller, on a go)

1. `git worktree add D:/bs-worktrees/bs-intel-part2 -b intel-part2 main` -> verify: `git -C
   D:/bs-worktrees/bs-intel-part2 rev-parse --abbrev-ref HEAD` prints `intel-part2`.
2. From PowerShell: `cmd /c mklink /J D:\bs-worktrees\bs-intel-part2\frontend\node_modules
   "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\frontend\node_modules"` -> verify:
   `(Get-Item D:\bs-worktrees\bs-intel-part2\frontend\node_modules -Force).LinkType` prints
   `Junction` (P100).
3. `ls alembic/versions` in the worktree ends at `0049_news_items_event_time_utc.py`. If the head
   moved, the two migration numbers and their `down_revision` move with it before any dispatch
   (R16).
4. Removal, after the merge: `cmd /c rmdir D:\bs-worktrees\bs-intel-part2\frontend\node_modules`
   first (it removes the junction, not its target), then `git worktree remove`.

### The implementer's rules (every brief carries them)

- First command: `git -C D:/bs-worktrees/bs-intel-part2 rev-parse HEAD` prints the sha the
  dispatch line gives, and the branch is `intel-part2`.
- Every pytest command carries `PYTHONPATH=src` (in PowerShell, `$env:PYTHONPATH="src"`), run from
  the worktree's root. A file-scoped `python -m ruff check --no-cache <file>` is allowed.
- Never `npm install`, `npm ci`, `npm uninstall`, `git clean`, or anything else that writes or
  deletes under `frontend\node_modules`: it is a junction into the main tree (P100). Never a bare
  `npm run build`.
- Before every vitest run, this guard must print `0`:
  `@(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*deploy[.]ps1*' }).Count`.
  If it prints another number, run it again every 60 s for up to 20 minutes, then stop and report.
- Only the file-scoped commands a step names. The full pytest run, `npx tsc -b`, a whole `npx
  vitest run`, `npm run lint`, `npm run knip` and every build belong to the caller.
- No edit under `config/`, `skills/`, `frontend/dist`, `docs/`, or
  `C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime`. No `.env` write. No push, no merge.
- A commit message is gated first with `python scripts/hooks/commit_msg_check.py <message file>`:
  conventional prefix, no em dash, no prose double hyphen, no attribution footer of any kind.
- A test that fails before the implementer's own change is a STOP, reported with its output.

### Dispatches

Eight, each on one brief file under `tasks/`, each after the caller's gates on the one before:
phase 1; phase 2 up to step 2.3; phase 2 from step 2.4, after the caller's capture (step 2.1b);
phase 3; phase 4; phase 5 from step 5.1 to step 5.18 (the pure modules); phase 5 from step 5.19
to step 5.32 (the hooks and the components), after the caller's `npx tsc -b`; phase 6. No
implementer runs while a deploy is armed or running. (Amended 2026-10-05T14:38Z by the third
run: this said "Seven", with phase 5 as one dispatch. Phase 5's own opening splits it in two,
and the caller's gate between them is written after step 5.18.)

### Baselines the dispatching session measures

The brief's limits kept this run from any test run, so every count below is the caller's to
measure in the worktree before the first dispatch, and to write into the brief. The step text says
"the baseline plus N" for these files.

| file | command | used by |
|---|---|---|
| `tests/ai/test_mech_directive_wiring.py` | `PYTHONPATH=src python -m pytest <file> -q` | 1.7, 1.8, 4.1 to 4.3 |
| `tests/websocket/test_history_specialists.py` | the same form | 1.9, 1.10 |
| `tests/websocket/test_frontend_contract.py` | the same form | 1.9, 1.10, 3.5 to 3.8, 4.4, 4.5 |
| `tests/ai/test_mech_bias_cycle.py`, `tests/ai/test_mech_directive_cutover.py`, `tests/ai/test_specialist_shadow_lineage.py`, `tests/ai/test_specialist_digest.py` | one command naming the four files | 4.1 |
| `frontend/src/services/mock/fixtures/contract.test.ts` | `npx vitest run <file>` from `frontend/` | 1.10, 5.3, 5.4, 6.2, 6.3 |
| `frontend/src/services/datasource/MockDataSource.test.ts` | the same form | 5.5, 5.6 |
| `frontend/src/features/intel/specialists/specialistCycle.test.ts` | the same form | 5.9, 5.10 |
| `frontend/src/services/ws/topics.test.ts` | the same form | 6.2, 6.3 |
| `frontend/src/features/intel` and `frontend/src/app` | `npx vitest run src/features/intel src/app` | 5.1, 5.2, 6.x |

(Amended 2026-10-05T14:38Z by the third run, for phase 5: the `contract.test.ts` row said "5.x",
and the rows for `MockDataSource.test.ts` and `specialistCycle.test.ts` are new, because steps
5.5 and 5.9 print "its baseline" for them. A frontend count is taken on the worktree's base
commit, before step 5.1. The rows that phase 6 uses are set again when phase 6 is written; until
then "6.x" stands as the second run left it.)

### The key table (shared by the capture tool and the loader)

A captured row and a loaded row have the same types because both follow this table (N44).

| type | keys |
|---|---|
| integer | `epoch`, `ny_min`, `sess_start`, `sess_end`, `volume`, `bid_volume`, `ask_volume`, `avg_volume`, `max_volume`, `trade_volume`, `threshold_contracts`, `ref_epoch`, `last_bar_epoch` |
| float | `open`, `high`, `low`, `close`, `price_zone`, `bucket_start`, `bucket_end`, `persistence_pct`, `price` |
| text | `ny`, `ny_hm`, `role`, `trend`, `side`, `instrument`, `ref_ny` |

A null text value arrives as the empty string, as psql gave the application; a null number stays
null.

### Phase 1: cells stored with each specialist run

The page of today is unchanged after this phase: the history row gains one field that the old
page ignores.

**1.1 R.** New file `tests/test_migration_0050_schema.py`, on the pattern of
`tests/test_migration_0047_schema.py`: `_COLUMNS = {"cells"}`, the model
`StagingSpecialistFindingModel`, the path `alembic/versions/0050_specialist_finding_cells.py`, and
the migration loaded inside each test. Five tests:

| test | the assertion |
|---|---|
| `test_upgrade_adds_cells_where_the_model_resolves` | one `op.add_column` call; `args[0]` equals the model's `__tablename__`; `kwargs["schema"]` equals the model table's schema; the added column names equal `{"cells"}` |
| `test_downgrade_drops_cells_from_the_same_schema` | one `op.drop_column` call with the same table, the same `schema` keyword, and `"cells"` |
| `test_the_model_declares_cells` | `"cells"` is among the model table's column keys |
| `test_cells_is_nullable_jsonb_in_both_places` | the migration's column and the model's column are both nullable and both `JSONB` |
| `test_it_chains_onto_0049` | `revision == "0050"` and `down_revision == "0049"` |

-> verify: `PYTHONPATH=src python -m pytest tests/test_migration_0050_schema.py -q` prints `5
failed`: four with `FileNotFoundError` naming `0050_specialist_finding_cells.py`, and
`test_the_model_declares_cells` on its assert (P110).

**1.2 G.** New file `alembic/versions/0050_specialist_finding_cells.py`: revision `0050` on
`0049`; the upgrade adds one nullable JSONB column `cells` to `staging_specialist_findings` with
the schema passed as the keyword `schema="booksmart_data"`; the downgrade drops it with the same
keyword. In `src/booksmart/core/booksmart_data_models.py`, `StagingSpecialistFindingModel` gains
`cells`, declared as `narrative_envelope` is at `:329` (`JSONB(none_as_null=True)`, nullable).
-> verify: the 1.1 command prints `5 passed`.
Mutations: make the migration's column not nullable (`test_cells_is_nullable_jsonb_in_both_places`
fails); drop the `schema` keyword from the downgrade (`test_downgrade_drops_cells_from_the_same_schema`
fails).

**1.3 R.** New file `tests/ai/test_specialist_cells.py`, for `build_cells(ctx)` of the module
`booksmart.ai.specialist_cells`, imported at the top of the file. Each test builds a plain `ctx`
mapping. A delta row is `{"delta", "returns_points", "window_fill_pct"}` under
`ctx["delta"]["timeframes"][<name>]`; a candle entry is `{"state", "flow"}` under
`ctx["candles"]["timeframes"][<name>]`.

| test | arrange | the assertion |
|---|---|---|
| `test_delta_cells_follow_the_tracker_order_and_carry_the_verdict` | timeframes inserted in the order `24h`, `15m`, `5m`. `5m`: delta `5 * REWARD_DELTA_FLOOR["5m"]`, returns `-1.0`, fill 0.9. `15m`: delta `0`, returns `1.0`, fill 0.9 | the `tf` values are `["5m", "15m"]`; the `5m` cell has `verdict == "DIVERGENT"`, `below_floor is False`, and `delta` and `points` equal to the row's; the `15m` cell has `verdict == "FLAT"` and `below_floor is True` |
| `test_a_timeframe_under_half_a_window_has_a_null_verdict` | `5m` with fill 0.4 | `verdict is None` and `below_floor is None`; `delta` and `points` still equal the row's |
| `test_session_delta_is_the_trading_days_total` | `ctx["delta"]["full_session_cvd"] = -1234.0` | `cells["cumulative_delta"]["session_delta"] == -1234.0` |
| `test_candle_cells_keep_the_fixed_order_and_skip_a_missing_timeframe` | entries inserted `daily`, `15m`, `1h`; the `15m` entry is `SELLERS_IN_CONTROL`, `FLOW_WITH` | the `tf` values are `["15m", "1h", "daily"]`; the `15m` cell is `state == "SELLERS_IN_CONTROL"`, `flow == "FLOW_WITH"`, `lean == "DOWN"` |
| `test_no_delta_and_no_candles_gives_no_cells` | `{}` | `build_cells({}) == {}` |
| `test_a_malformed_ctx_gives_no_cells_and_does_not_raise` | `{"delta": "not a mapping", "candles": 7}` | the result is `{}` |

The two verdicts asserted, `DIVERGENT` and `FLAT`, don't depend on a returns floor
(`indicators/delta/reward.py:91-130`), so no test reads a floor literal; the delta floor is read
from `REWARD_DELTA_FLOOR` itself. -> verify: `PYTHONPATH=src python -m pytest
tests/ai/test_specialist_cells.py -q` ends in a collection error, `ModuleNotFoundError: No module
named 'booksmart.ai.specialist_cells'`.

**1.4 G.** New file `src/booksmart/ai/specialist_cells.py` with `build_cells(ctx) -> dict[str,
dict]`, shaped as the table "`cells`" says. Delta: for each name of the tracker's `TIMEFRAMES`, in
that order, that the context holds, one cell with the row's `delta` and `returns_points`, and the
verdict and below-floor flag of `axis_r_verdict(name, row)` (both null when it returns None);
`session_delta` is `full_session_cvd`. Candles: the order `15m, 30m, 1h, 4h, daily`, a missing
one skipped, `lean` from `lean_of(state)`. The key `cumulative_delta` is present only when the
context has a delta state, and `candles` only with at least one timeframe. The function never
raises: on any error it logs `specialist.cells_failed` and returns `{}`. -> verify: the 1.3
command prints `6 passed`.
Mutation: remove the never-raises guard (`test_a_malformed_ctx_gives_no_cells_and_does_not_raise`
fails).

**1.5 R.** New file `tests/ai/test_specialist_cells_store.py`, on the `bd_session` fixture. It
builds its own `SpecialistPanel` of two findings, `svi` and `cumulative_delta`, on the pattern of
`tests/ai/test_mech_directive_wiring.py:57-85`, and reads rows back with a `select` of
`StagingSpecialistFindingModel`.

| test | the assertion |
|---|---|
| `test_cells_are_stored_on_the_rows_of_their_own_specialist` | after a save with `cells={"cumulative_delta": {"timeframes": [], "session_delta": 5.0}}`, the `cumulative_delta` row's `cells` equals that inner mapping and the `svi` row's `cells is None` |
| `test_a_save_without_cells_stores_null_on_every_row` | after a save with no `cells` argument, every row's `cells is None` (the control) |

-> verify: `PYTHONPATH=src python -m pytest tests/ai/test_specialist_cells_store.py -q` prints `1
failed, 1 passed`; the failure is `TypeError` naming the unexpected keyword argument `cells`.

**1.6 G.** `save_staging_specialist_findings` (`src/booksmart/signals/repository.py:613`) gains
the keyword `cells: dict[str, dict] | None = None`. Each row stores the entry under its own
specialist key, or null when there is none. Nothing else in the function changes. -> verify: the
1.5 command prints `2 passed`.
Mutations: store the whole `cells` mapping on every row (the first test fails on the `svi` row);
ignore the argument (the first test fails on the `cumulative_delta` row).

**1.7 R.** In `tests/ai/test_mech_directive_wiring.py`: a row reader `_finding_rows(bd)` beside
`_fusion_rows`, the import of `StagingSpecialistFindingModel`, and one test,
`test_the_bias_cycle_stores_the_cells_of_its_own_context(_init_bd, monkeypatch)`. It runs the
production shape, as `:859-860` does (`AI_SPECIALIST_ENABLED` set to `false` in the body, and
`_specialist("mech", _code_dims(), mech_dimensions_enabled=True)`), then `_run_bias_cycle`.
Assertions, in order: the `cumulative_delta` row's `cells is not None`, with a message saying the
cycle stored no cells; `cells["timeframes"][0]["tf"] == "5m"`; its `delta == 200` and `points ==
6.0` (the values of `_StubContext`, `:155`); `cells["session_delta"] is None`; and the `svi`
row's `cells is None`. No verdict is asserted here. -> verify: `PYTHONPATH=src python -m pytest
tests/ai/test_mech_directive_wiring.py -q` prints the baseline passed and `1 failed`, on the
first assertion.

**1.8 G.** In `src/booksmart/ai/orchestrator.py`: a module-level import of `build_cells`, and in
`_build_specialist_bias_cycle`, `build_cells(ctx)` computed before the findings write at `:2710`
and passed to it as `cells=`. The second caller of `save_staging_specialist_findings`, at `:3038`
in the shadow-compare pipeline, isn't touched (P117). -> verify: the 1.7 command prints the
baseline plus 1 passed.
Mutation: drop the `cells=` argument at `:2710` (the 1.7 test fails on its first assertion).

**1.9 R.** `frontend/contract/ws_contract.json`: `"cells"` appended to
`history.specialist_findings` as its 18th field. In `tests/websocket/test_history_specialists.py`,
one test, `test_specialist_findings_carry_cells`: a stored `cumulative_delta` finding with
`cells={"timeframes": [], "session_delta": 5.0}` comes back from `get_history` with `row["cells"]`
equal to that mapping, and a finding stored with no cells comes back with `row["cells"] is None`.
-> verify: `PYTHONPATH=src python -m pytest tests/websocket/test_history_specialists.py
tests/websocket/test_frontend_contract.py -q` prints `2 failed` over the two baselines: the new
test with `KeyError: 'cells'`, and the contract test with "specialist_findings normalizer missing
{'cells'}" (P103). The frontend's `contract.test.ts` is red on `specialist_findings` at this
commit too, until 1.10.

**1.10 G.** `normalize_specialist_finding_history` (`src/booksmart/websocket/history_api.py:715`)
returns `cells` as stored; `_WIRE_COLUMNS["specialist_findings"]` (`:1015`) gains `"cells"`. In
`frontend/src/services/mock/history.ts`, the findings builder (`:568`) gives every row a `cells`
key: a delta sample on the `cumulative_delta` row (two timeframes, one of them below its floor,
and a `session_delta`), and null on the others. -> verify: the 1.9 command prints both baselines
plus 1 passed; and, after the guard, `cd frontend; npx vitest run
src/services/mock/fixtures/contract.test.ts` prints its baseline with no failure.

**Caller's gates after phase 1:** `PYTHONPATH=src python -m pytest tests -q`; `python -m ruff
check --no-cache src scripts tests`; in `frontend/`, `npx tsc -b` and `npx vitest run`.

### Phase 2: the `outlook` package, its fixtures and its store

The page of today is unchanged after this phase. It adds a backend package that nothing imports
yet, three fixture files, and a table that nothing writes yet.

"The application" below is `C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime`; `app/` stands for
its `halfhour_chime/` folder and `app-tests/` for its `tests/` folder. The implementer reads those
files and never edits them.

**2.1a tool.** New file `tasks/outlook-capture-fixtures.py` (K34). It isn't product code and no
test imports it.

| part | what it must do |
|---|---|
| options | `--app` (the folder that holds the `halfhour_chime` package), `--as-of` (a timestamp the application accepts, such as `2026-10-02 14:02:30+00`), `--out` (default `tests/fixtures/outlook`) |
| import | put `--app` first on `sys.path` and import `halfhour_chime.bias.facts` |
| recording | replace that module's attributes `_resolve_contract`, `_bars`, `_book` and `_prints` with wrappers that call the original and keep what it returned. Each is called once per `build` (P118); a second call of one reader inside one `build` stops the tool with an error that names the reader |
| the three captures | the application's own `build(product, as_of, frame)` for `GC` `30m`, `GC` `4h` and `ES` `30m`, in that order |
| conversion | every recorded value is converted by "The key table": integer keys through `int`, float keys through `float`, text keys left as text; an empty string under a numeric key becomes null |
| output | one file per capture, `gc_30m.json.gz`, `gc_4h.json.gz`, `es_30m.json.gz`, each a gzip of one JSON object with the keys `product, frame, as_of, resolved, bars, book, prints, sheet, ids`. `sheet` is `render()` of the sheet the application returned and `ids` is its `ids()`. JSON is written with sorted keys, and the gzip header carries modification time 0, so a second run on the same moment gives the same bytes |
| stops | if `build` raises, print the application's sentence and exit 2. If a captured sheet contains the words `Book facts are absent`, name the product and frame and exit 3. In both cases no file is left behind for that run |
| report | one line per file: its name, the number of bars, book rows, prints and facts, and its size in bytes |

-> verify: `python tasks/outlook-capture-fixtures.py --help` exits 0 and names the three options;
`python -m py_compile tasks/outlook-capture-fixtures.py` exits 0. The implementer doesn't run a
capture: it needs docker and the production database, which are the caller's.

**2.1b caller, on a go, after the gates on step 2.3.** From the worktree's root, in PowerShell:
`python tasks/outlook-capture-fixtures.py --app "C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime"
--as-of "2026-10-02 14:02:30+00"`. That moment is 10:02:30 New York on a Friday, 150 s after a
30m close that is also a 4H close. The application's reader shells `docker exec ... psql` with a
read-only transaction (N1), so this is the caller's read of the production database (R12).
-> verify: the tool exits 0 and prints three lines; `git -C D:/bs-worktrees/bs-intel-part2 status
--short tests/fixtures/outlook` lists three untracked files. The caller commits the three files
alone and writes their sizes into the brief for the next dispatch.
If the tool exits 2 or 3, the caller uses the newest weekday moment in the past that reads
10:02:30 or 14:02:30 New York, written in UTC with `+00`, and logs the value it used. No test
depends on which moment was captured.

**2.2 R.** Three new test files, each a copy of the application's file with only its import lines
changed. Copy with `cp`; don't retype a test.

| new file | copied from | import lines after | tests |
|---|---|---|---|
| `tests/outlook/test_outlook_prompt.py` | `app-tests/test_bias_prompt.py` | `from booksmart.outlook import prompt as bp`; the `service` import goes | 6: the three whose names start `test_service_` are deleted with it (A7) |
| `tests/outlook/test_outlook_validate.py` | `app-tests/test_bias_validate.py` | `from booksmart.outlook.validate import validate` (the form the application's line has, with the package swapped) | 10 |
| `tests/outlook/test_outlook_models.py` | `app-tests/test_bias_models.py` | `from booksmart.outlook import models` (the same rule) | 12 |

The test names are the application's and N38 lists them. No assertion changes. A ruff finding in
a copied test follows K31: fix it only where the fix can't change behaviour, otherwise `# noqa:
<code>`, and report the line. -> verify: `PYTHONPATH=src python -m pytest tests/outlook -q` ends in
three collection errors, each `ModuleNotFoundError: No module named 'booksmart.outlook'`.

**2.3 G.** New package `src/booksmart/outlook/`: an empty `__init__.py`, and `prompt.py`,
`validate.py` and `models.py` copied with `cp` from `app/bias/` (K31). No line of the three
changes, apart from the lines K31 allows, each reported. -> verify: the 2.2 command prints `28
passed`; and for each of the three files, `git diff --no-index --ignore-cr-at-eol --
"C:/Users/Tatenda Bwerinofa/Projects/halfhour-chime/halfhour_chime/bias/<file>"
src/booksmart/outlook/<file>` prints nothing, or only the reported lines.
The dispatch ends here. The caller runs its gates, then step 2.1b.

**2.4 R.** Two new test files. Both read the fixtures of step 2.1b from `tests/fixtures/outlook/`,
through one small helper per file that opens a `.json.gz` and builds a `SheetInputs` from its
`resolved`, `bars`, `book` and `prints`.

`tests/outlook/test_outlook_candles.py` is `app-tests/test_bias_candles.py` copied with `cp`, its
two import lines changed to `from booksmart.outlook import candles as cm` and `from
booksmart.outlook import facts as bf`, plus one new test. The test-hygiene hook doesn't refuse the
ported asserts on `bf._candles(...)`, because a called private function is skipped (P119).

| test | the assertion |
|---|---|
| the four ported tests (N38) | unchanged |
| `test_relation_states_equal_the_repo_model` | `cm.RELATION` has nine keys, and for every key `(long, short)`, `cm.RELATION[(long, short)][0] == relate(long, short)`, with `relate` imported from `booksmart.indicators.candles.model`; the failure message names the pair |

`tests/outlook/test_outlook_facts.py`, twelve tests. `build`, `OutlookUnavailable` and `PRODUCTS`
come from `booksmart.outlook.facts`, imported at the top as `from booksmart.outlook import facts
as bf`.

| test | arrange | the assertion |
|---|---|---|
| `test_the_port_renders_the_applications_sheet`, once per fixture (`gc_30m`, `gc_4h`, `es_30m`) | `bf.build(product, inputs, frame)` over the fixture's rows | `render()` equals the fixture's `sheet`. The failure message gives the first line that differs, as its number, the expected line and the line the port gave |
| `test_the_port_gives_the_applications_fact_ids`, once per fixture | the same build | `ids()` equals the fixture's `ids` |
| `test_an_unknown_product_is_refused_in_the_applications_words` | `bf.build("XX", <the gc_30m inputs>, "30m")` | `OutlookUnavailable` whose text is `Unknown product 'XX'. Use ES, NQ or GC.` |
| `test_a_stale_bar_is_refused_in_the_applications_words` | the `gc_30m` inputs with `resolved["ref_epoch"]` replaced by `resolved["last_bar_epoch"] + 60 + 1200` | `OutlookUnavailable` whose text is `The newest {instrument} minute bar is 20 minutes old. The market is closed or the feed is down, so there is no bias to give.`, with the fixture's `resolved["instrument"]` |
| `test_an_unknown_frame_reads_as_30m` | `bf.build("GC", <the gc_30m inputs>, "2h")` | `render()` equals the `gc_30m` fixture's `sheet` |
| `test_product_constants_equal_the_registrys`, once per root (`GC`, `ES`, `NQ`) | `spec = get_product_by_root(root)` | `bf.PRODUCTS[root]["tick"] == spec.tick_size`, `["decimals"] == spec.price_decimals`, and `["t3"] == t3_distance(root)` (`research/episode_outcomes.py:99`) |

-> verify: `PYTHONPATH=src python -m pytest tests/outlook/test_outlook_candles.py
tests/outlook/test_outlook_facts.py -q` ends in two collection errors: `ImportError: cannot import
name 'candles' from 'booksmart.outlook'` and `ImportError: cannot import name 'facts' from
'booksmart.outlook'`.

**2.5 G.** Three new files in `src/booksmart/outlook/`.

`candles.py`, the adapter (K9). It exports exactly the eight names the copied `facts.py` and the
ported tests read from `cm` (P120):

| name | where it comes from |
|---|---|
| `shape_of`, `flow_state`, `lean_of`, `size_ratio`, `MIN_COVERAGE` | imported from `booksmart.indicators.candles.model` under the same names |
| `classify` | the repo's `classify_candle`, under the application's name |
| `Candle` | the application's record, copied from `app/bias/candles.py:37-48` |
| `RELATION` | the application's table, copied from `app/bias/candles.py:24-34`; its nine word strings are part of the fact sheet and don't change by a character |

`loader.py` holds, for now, one thing: the frozen record `SheetInputs` with the fields `resolved`,
`bars`, `book`, `prints` (the table "`SheetInputs`"). It imports nothing from `facts.py` yet.

`facts.py` is `app/bias/facts.py` copied with `cp`, then edited in these places and no others
(K8). Line numbers are the application's.

| # | at | before | after |
|---|---|---|---|
| 1 | `:10` | `import re` | removed: its one use is inside `_ref_sql` |
| 2 | `:14` | `from .data import query` | removed. In its place, `from typing import TYPE_CHECKING` and, under `if TYPE_CHECKING:`, `from .loader import SheetInputs` |
| 3 | `:26` | `BARS_LOOKBACK` holds `"5 days"` and `"10 days"` | it holds `5 * 86400` and `10 * 86400` (A4) |
| 4 | `:42` | `class BiasUnavailable` | `class OutlookUnavailable`; its docstring stays (A15) |
| 5 | `:76-148` | the SQL comment line, `_ref_sql`, `_resolve_contract`, `_bars`, `_book`, `_prints` | removed |
| 6 | `:301` | `ref: str` | `inputs: SheetInputs` |
| 7 | `:326` | `_context(product: str, as_of: str \| None, timeframe: str)` | `_context(product: str, inputs: SheetInputs, timeframe: str)` |
| 8 | `:329`, `:337` | `raise BiasUnavailable(` | `raise OutlookUnavailable(`; both sentences stay |
| 9 | `:331` | `ref = _ref_sql(as_of)` | removed |
| 10 | `:333` | `meta = _resolve_contract(product, ref)` | `meta = inputs.resolved` |
| 11 | `:342` | `_to_bars(_bars(contract, ref, BARS_LOOKBACK[timeframe]))` | `_to_bars(inputs.bars)` |
| 12 | `:360` | `ref=ref,` | `inputs=inputs,` |
| 13 | `:503` | `_book(ctx.contract, ctx.ref)` | `ctx.inputs.book` |
| 14 | `:581` | `_prints(ctx.contract, ctx.ref, max(windows))` | `ctx.inputs.prints` |
| 15 | `:682-685` | `build(product: str, as_of: str \| None = None, timeframe: str = "30m")`, a docstring of two sentences, and the call `_context(product, as_of, timeframe)` | `build(product: str, inputs: SheetInputs, timeframe: str = "30m")`, the docstring's first sentence only, and `_context(product, inputs, timeframe)` |
| 16 | `:698-706` | the `if __name__ == "__main__":` block | removed |

Every other line stays as `cp` left it: each template, threshold, window and builder. The
application's file holds no character outside ASCII (P121). -> verify: the 2.4 command prints `17
passed`; `git diff --no-index --ignore-cr-at-eol -- "C:/Users/Tatenda
Bwerinofa/Projects/halfhour-chime/halfhour_chime/bias/facts.py" src/booksmart/outlook/facts.py`
shows hunks at the sixteen places and nowhere else, apart from lines K31 allows, each reported.
If a sheet comparison fails, the implementer reports the first differing line and stops: the
difference is either an edit outside the table or a difference between the two candle models that
P34 missed, and neither is fixed by changing a template.

**2.6 R.** New file `tests/outlook/test_outlook_loader.py`, importing `SheetInputs`, `load_inputs`
and `session_fields` from `booksmart.outlook.loader`. Its harness:

- **A fake bar repository**, written in the test file. It has the two async methods of the real
  one under the same names and keyword, `resolve_front_month_instrument(root, start_epoch,
  end_epoch, *, sources)` and `load_range(instrument, start_epoch, end_epoch, *, sources)`. It
  records each call's arguments and returns what the test gave it: a contract name or None, and a
  list of real `Bar` rows (`booksmart.feeds.bars.Bar`). A real repository over SQLite isn't used:
  SQLite gives a timezone-aware column back naive, and the repository's epoch then moves by the
  host's UTC offset (P122). The "most volume" rule is the repository's and its own tests pin it.
- **A store**, on the pattern of `tests/websocket/test_history_api.py:40-68` without the
  `HistoryApi`: the in-memory store with every table created. Tests pass `bd.get_bd_session` as
  `pg_session_factory`. Every stored row gets a UTC stamp on a whole second (P123).
- **Fixed values**: `AS_OF` is `2026-10-02T14:02:30Z`, so `REF = 1790949750`; the market hours are
  `get_product_by_root("GC").market_hours`; the contract is `GCZ6`.

| test | arrange | the assertion |
|---|---|---|
| `test_session_fields_equal_the_applications_for_every_captured_bar`, once per fixture | for each captured bar, `session_fields` of the bar's `epoch` as a UTC datetime, with the product's own market hours | `ny`, `ny_min`, `sess_start` and `sess_end` equal the captured bar's; the message names the first epoch that differs and the field |
| `test_the_contract_is_asked_for_over_the_last_day_on_both_sources` | the fake returns `GCZ6` and two bars | the one recorded resolve call is root `GC`, start `1790863351`, end `1790949750`, and its sources as a set are `{SOURCE_LIVE, SOURCE_HISTORY}` |
| `test_bars_are_asked_for_over_the_frames_lookback`, for `30m` and `4h` | the same | the one recorded `load_range` call is `GCZ6`, end `1790949690`, both sources, and start `1790517751` for `30m` or `1790085751` for `4h` |
| `test_no_contract_is_refused_in_the_applications_words` | the fake's resolve returns None | `OutlookUnavailable` whose text is `No GC minute bars in the 24 hours before the request.`, and no `load_range` call was recorded |
| `test_no_bar_before_the_last_minute_is_refused_the_same_way` | resolve returns `GCZ6`, `load_range` returns an empty list | the same sentence (A18) |
| `test_resolved_carries_the_reference_and_the_last_bar` | two bars, at epochs `1790949600` and `1790949660` | `resolved["instrument"] == "GCZ6"`, `["ref_epoch"] == 1790949750`, `["ref_ny"] == "2026-10-02 10:02"`, `["last_bar_epoch"] == 1790949660` |
| `test_a_fraction_of_a_second_is_cut_from_the_reference` | `as_of` is `2026-10-02T14:02:30.900000Z` | `resolved["ref_epoch"] == 1790949750` (A19) |
| `test_a_bar_row_carries_the_applications_keys` | one bar at epoch `1790949600`, volume 12, bid volume 7, ask volume 5 | the row has `epoch == 1790949600`, `ny == "2026-10-02 10:00"`, `ny_min == 600`, `sess_start == 1790892000`, `sess_end == 1790974800`, `bid_volume == 7`, `ask_volume == 5` |
| `test_the_book_is_the_newest_snapshot_and_only_it` | the rows of "Book rows" below | the `price_zone` values are `[4160.0, 4170.0, 4180.0]` in that order, and their `epoch` values are `[1790949690, 1790949687, 1790949690]` |
| `test_a_snapshot_a_day_old_is_not_read`, for three ages | one `SNAPSHOT` row at `REF - age` | age 90,000 s: `book == []`; age 86,400 s: `book == []`; age 86,399 s: one row (A2) |
| `test_prints_stop_at_the_reference_and_cover_the_frames_longest_window`, for `30m` and `4h` | the rows of "Print rows" below | the `epoch` values are `[1790946151, 1790949740, 1790949750]` for `30m`, and `[1790935351, 1790946150, 1790946151, 1790949740, 1790949750]` for `4h` |
| `test_a_print_row_carries_the_applications_keys` | one print at `2026-10-02T13:47:10Z`: side `BUY`, volume 25, price 4171.5, threshold 20 | `epoch == 1790948830`, `ny_hm == "09:47"`, `side == "BUY"`, `trade_volume == 25`, `price == 4171.5`, `threshold_contracts == 20` |
| `test_numbers_arrive_as_numbers_and_a_null_text_as_an_empty_string` | one bar; one book row with `persistence_pct` 0.75 and a null `trend`; one print with a null `threshold_contracts` | for each key of "The key table" that a row holds, the value's type is exactly `int`, `float` or `str` as the table says; `book[0]["trend"] == ""`; `prints[0]["threshold_contracts"] is None` |

**Book rows** (`liquidity_key_levels`; contract `GCZ6` and event type `SNAPSHOT` unless the row
says otherwise; `zone_width_ticks` is required by the model and any integer serves):

| at | `price_zone` | `avg_volume` | other | read? |
|---|---|---|---|---|
| `REF - 600` | 4150.0 | 40 | | no: an older snapshot |
| `REF - 60` | 4180.0 | 50 | | yes |
| `REF - 60` | 4160.0 | 30 | | yes |
| `REF - 63` | 4170.0 | 20 | | yes: inside the 5 s before the newest |
| `REF - 65` | 4175.0 | 20 | | no: exactly 5 s before is outside |
| `REF - 60` | 4190.0 | 0 | | no: no resting volume |
| `REF - 60` | 4200.0 | 60 | event type `REMOVED` | no |
| `REF - 30` | 4230.0 | 60 | event type `REMOVED` | no, and it doesn't move the snapshot's time |
| `REF - 60` | 4210.0 | 60 | contract `GCG7` | no |
| `REF + 30` | 4220.0 | 60 | | no: after the reference |

**Print rows** (`large_trade_alerts`; contract `GCZ6` unless said; each with its own `trade_id`):
at `REF - 14400`, `REF - 14399`, `REF - 3600`, `REF - 3599`, `REF - 10`, `REF`, `REF + 1`, and one
of contract `GCG7` at `REF - 10`. The windows are open at the old end and closed at the reference.

-> verify: `PYTHONPATH=src python -m pytest tests/outlook/test_outlook_loader.py -q` ends in a
collection error, `ImportError: cannot import name 'load_inputs' from 'booksmart.outlook.loader'`.

**2.7 G.** `src/booksmart/outlook/loader.py` gains `load_inputs` and `session_fields` (K10).

| part | the behaviour it must have |
|---|---|
| signature | `async load_inputs(*, root, as_of, frame, bar_repo, pg_session_factory, market_hours) -> SheetInputs`. `as_of` is an aware datetime; `frame` is `30m` or `4h` |
| the reference | `ref` is `as_of` cut to the whole second, as an integer epoch (A19). Every time bound of a query is a UTC datetime built from it |
| contract | `bar_repo.resolve_front_month_instrument(root, ref - 86400 + 1, ref, sources=<SOURCE_LIVE and SOURCE_HISTORY>)`. None raises `OutlookUnavailable` with `No {root} minute bars in the 24 hours before the request.` |
| bars | `bar_repo.load_range(contract, ref - BARS_LOOKBACK[frame] + 1, ref - 60, sources=<both>)`. An empty result raises the same sentence (A18) |
| a bar row | the keys `epoch, ny, ny_min, sess_start, sess_end, open, high, low, close, volume, bid_volume, ask_volume`, the session fields from `session_fields` of the bar's epoch as a UTC datetime |
| `resolved` | `instrument` is the contract; `ref_epoch` is `ref`; `ref_ny` is `ref` as `YYYY-MM-DD HH:MM` on `market_hours.tz`; `last_bar_epoch` is the last bar's epoch |
| book | on one session from `pg_session_factory()`, used as `HistoryApi` uses its factory (`websocket/history_api.py:1245`). First the newest `timestamp` of `LiquidityKeyLevelModel` for the contract with event type `SNAPSHOT`, `timestamp <= ref` and `timestamp > ref - 86400` (A2); none gives an empty list. Then the rows of that contract and event type with `timestamp > newest - 5 s`, `timestamp <= newest` and `avg_volume > 0`, ordered by `price_zone`. Keys: `epoch, role, price_zone, bucket_start, bucket_end, avg_volume, max_volume, persistence_pct, trend` |
| prints | the rows of `LargeTradeAlertModel` for the contract with `ts <= ref` and `ts > ref - max(PRINTS_WINDOWS[frame]) * 60`, ordered by `ts`. Keys: `epoch, ny_hm, side, trade_volume, price, threshold_contracts` |
| `epoch` of a book or print row | selected in SQL as the epoch of the row's time column cast to a big integer, which is the application's own expression. It is never computed in Python from the datetime the driver returns (P122, P123) |
| `ny_hm` | `HH:MM` on `market_hours.tz`, formatted in Python from the row's `ts`; a naive value is read as UTC, as `websocket/history_api.py:130` does |
| types | "The key table": a `Decimal` becomes a `float`, a null text becomes the empty string, a null number stays null |
| `session_fields(ts, market_hours)` | pure, for an aware `ts`. It returns `ny`, `ny_min`, `ny_hm`, `sess_start` and `sess_end` as K10 defines them; the two session values are integer epochs |
| imports | `OutlookUnavailable`, `BARS_LOOKBACK` and `PRINTS_WINDOWS` from `.facts`; the two source names from `booksmart.feeds.bars` |

-> verify: the 2.6 command prints `19 passed`.

**2.8 R.** New file `tests/outlook/test_outlook_schedule.py`, importing `from booksmart.outlook
import schedule`. Ten tests are ported from `app-tests/test_alerts.py`, each function's text
copied with the helper `ny` (`:10`):

| ported test (application line) | change |
|---|---|
| `test_frame_of_normalises_and_defaults` (`:15`) | `alerts.` becomes `schedule.` |
| the nine that call `next_refresh` (`:35`, `:41`, `:46`, `:64`, `:72`, `:78`, `:86`, `:100`, `:156`; N38 names them) | `alerts.` becomes `schedule.`, and each of the thirteen `next_refresh(` calls gains `tz=NY` |

`NY` is defined in the test file as the `America/New_York` zone, in place of the application's
`alerts.EXCHANGE_TZ` (`:7`). The seven other tests of the application's file aren't ported: they
test its request line, tab words, baseline, change, headline and toast (A7).

Eight new tests, with `MH = get_product_by_root("GC").market_hours`. Times are UTC.

| test | arrange | the assertion |
|---|---|---|
| `test_a_close_inside_the_daily_break_is_not_scheduled` | Thursday 2026-10-01 | `is_scheduled_close` is False at `21:30:00Z` and `22:00:00Z`, and True at `21:00:00Z` and `22:30:00Z` |
| `test_the_weekend_schedules_nothing_until_sunday_1830` | | True at `2026-10-02T21:00:00Z`; False at `2026-10-02T21:30:00Z`, `2026-10-03T12:00:00Z` and `2026-10-04T22:00:00Z`; True at `2026-10-04T22:30:00Z` |
| `test_a_full_session_schedules_46_half_hour_closes_and_6_four_hour_closes` | step `next_refresh(moment, frame, tz=NY, settle_seconds=0)` from `2026-10-01T22:00:00Z` while the result is at or before `2026-10-02T22:00:00Z` | the closes for which `is_scheduled_close` is True number 46 for `30m` and 6 for `4h` |
| `test_latest_close_is_the_newest_close_whose_settle_has_passed` | | `latest_close(2026-10-02T14:02:30Z, "30m", tz=NY)` is `14:00:00Z`; at `14:02:29Z` it is `13:30:00Z`; for `4h` at `14:02:30Z` it is `14:00:00Z`, and at `14:02:29Z` it is `10:00:00Z` |
| `test_a_due_frame_is_returned_once_and_rearmed_for_the_next_close` | now `2026-10-02T14:02:30Z`, both frames armed at that moment | `due_runs` returns the runs `[("30m", 14:00:00Z), ("4h", 14:00:00Z)]` and the armed times `{"30m": 14:32:30Z, "4h": 18:02:30Z}`; a second call at the same now with those armed times returns no run |
| `test_nothing_is_due_before_the_armed_time` | now `2026-10-02T14:10:00Z`, armed `{"30m": 14:32:30Z, "4h": 18:02:30Z}` | no run, and the armed times come back equal |
| `test_an_unscheduled_close_rearms_without_a_run` | now `2026-10-01T21:32:30Z`, `30m` armed at now, `4h` armed at `2026-10-02T02:02:30Z` | no run; `30m` is re-armed at `2026-10-01T22:02:30Z`; `4h` is unchanged |
| `test_a_late_tick_answers_the_newest_close_once` | now `2026-10-02T14:40:00Z`, armed `{"30m": 14:02:30Z, "4h": 18:02:30Z}` | the runs are `[("30m", 14:30:00Z)]`; `30m` is re-armed at `15:02:30Z`; `4h` is unchanged |

-> verify: `PYTHONPATH=src python -m pytest tests/outlook/test_outlook_schedule.py -q` ends in a
collection error, `ImportError: cannot import name 'schedule' from 'booksmart.outlook'`.

**2.9 G.** New file `src/booksmart/outlook/schedule.py` (K15).

| name | the behaviour it must have |
|---|---|
| `CLOSES`, `SETTLE_SECONDS` | the application's two tuples and its 150, copied from `app/alerts.py` |
| `frame_of(value)` | the application's function (`app/alerts.py:53-56`), with membership tested in `CLOSES` (A17) |
| `next_refresh(now, frame, *, tz, settle_seconds=SETTLE_SECONDS)` | the application's body (`app/alerts.py:85` onward) with `EXCHANGE_TZ` replaced by the parameter (A10) |
| `latest_close(now, frame, *, tz, settle_seconds=SETTLE_SECONDS)` | for an aware `now`, the newest close of the frame with `close + settle_seconds <= now`, as an aware datetime |
| `is_scheduled_close(close_at, market_hours)` | `market_hours.is_open(close_at - 1 s)` (A1) |
| `due_runs(now, armed, market_hours)` | pure. For each frame in the order `30m`, `4h`: when `now >= armed[frame]`, the frame's `latest_close` is one run if it is a scheduled close, and the frame is re-armed with `next_refresh(now, ...)` whether or not it ran; otherwise the frame is left as it is. The zone is `market_hours.tz`. It returns the runs as `(frame, close_at)` pairs and a new mapping of armed times, and doesn't change the mapping it was given |

-> verify: the 2.8 command prints `18 passed`.

**2.10 R.** New file `tests/test_migration_0051_schema.py`, on the create-table pattern of
`tests/test_migration_0022.py:41-55` and `:246-263` (the module's `op` replaced by a `Mock`). It
imports `OutlookRunModel` from `booksmart.core.booksmart_data_models` at the top and loads
`alembic/versions/0051_outlook_runs.py` inside each test.

| test | the assertion |
|---|---|
| `test_upgrade_creates_the_table_where_the_model_resolves` | one `op.create_table` call; `args[0]` equals the model's `__tablename__`; `kwargs["schema"]` equals the model table's schema |
| `test_the_migration_and_the_model_have_the_same_columns` | the names of the columns passed to `create_table` equal the model table's column keys; the message lists the names found on one side only |
| `test_each_column_is_nullable_in_both_places_or_in_neither` | for each name, the migration column's `nullable` equals the model column's; the message names the column |
| `test_downgrade_drops_the_table_from_the_same_schema` | one `op.drop_table` call with the model's table name and the same `schema` keyword |
| `test_it_chains_onto_0050` | `revision == "0051"` and `down_revision == "0050"` |

The columns are compared with the model's and not with a typed list, so the table "`outlook_runs`"
isn't written a third time; the store tests of step 2.12 and the history tests of phase 3 read
the columns through the seam. -> verify: `PYTHONPATH=src python -m pytest
tests/test_migration_0051_schema.py -q` ends in a collection error, `ImportError: cannot import
name 'OutlookRunModel'`.

**2.11 G.** `OutlookRunModel` in `src/booksmart/core/booksmart_data_models.py`: table
`outlook_runs`, the sixteen columns of the table "`outlook_runs`" with its types and its null
column, `id` declared as `StagingSpecialistFindingModel.id` is (`:202`), the three JSONB columns
declared with `none_as_null=True`, and `__table_args__` as that model has it (`:227`). New file
`alembic/versions/0051_outlook_runs.py`, in the form of `alembic/versions/0021_user_settings.py`:
revision `0051` on `0050`; the upgrade creates the table with the schema passed as the keyword;
the downgrade drops it with the same keyword. No index (P85). -> verify: the 2.10 command prints
`5 passed`.
Mutations: give the migration's `create_table` another schema keyword
(`test_upgrade_creates_the_table_where_the_model_resolves` fails); make the migration's `close_at`
not nullable (`test_each_column_is_nullable_in_both_places_or_in_neither` fails, naming
`close_at`); drop the `schema` keyword from the downgrade
(`test_downgrade_drops_the_table_from_the_same_schema` fails).

**2.12 R.** New file `tests/outlook/test_outlook_store.py`, on the `bd_session` fixture, importing
`save_run` from `booksmart.outlook.store`. Rows are read back with a `select` of
`OutlookRunModel`. Times are fixed aware values, never the clock.

| test | arrange | the assertion |
|---|---|---|
| `test_an_answered_run_is_stored_with_its_answer_and_facts` | a save for `GC`, contract `GCZ6`, frame `30m`, trigger `scheduled`, status `answered`, permission `LONG`, confidence `MEDIUM`, model `deepseek-v4.1-flash`, an answer mapping and a facts mapping of two facts | the return value is an `int`; the row with that id has the same `instrument`, `contract`, `frame`, `status` and `permission`, and its `answer` and `facts` equal the two mappings |
| `test_an_unavailable_run_stores_the_sentence_and_no_sheet` | status `unavailable`, `error` set to the stale-bar sentence, no answer, no facts, no contract | the row's `error` equals the sentence, and `facts`, `answer`, `permission` and `contract` are each None |
| `test_a_run_on_demand_has_no_close` | trigger `on_demand`, `close_at=None` | the row's `trigger == "on_demand"` and `close_at is None` |
| `test_a_store_that_is_not_ready_returns_none` | `bd_ready` of `booksmart.outlook.store` replaced to return False, as `tests/signals/test_episode_emission.py:723` does for its module | `await save_run(...)` returns None and raises nothing |
| `test_a_write_the_store_refuses_returns_none` | `status=None`, which the not-null column refuses | the return value is None, nothing is raised, and the table holds no row |

-> verify: `PYTHONPATH=src python -m pytest tests/outlook/test_outlook_store.py -q` ends in a
collection error, `ModuleNotFoundError: No module named 'booksmart.outlook.store'`.

**2.13 G.** New file `src/booksmart/outlook/store.py` with `async save_run(*, instrument,
contract, generated_at, as_of, frame, close_at, trigger, status, permission, confidence, answer,
facts, model, attempts, error) -> int | None` (K14). It follows
`save_staging_specialist_findings` (`signals/repository.py:613`): `bd_ready`, `bd_degraded` and
`get_bd_session` imported by name from the store module; one row added; the new id returned. It
never raises: when the store isn't ready or the write fails it logs `outlook.store_failed` and
returns None. -> verify: the 2.12 command prints `5 passed`.
Mutations: drop `answer=` from the row (`test_an_answered_run_is_stored_with_its_answer_and_facts`
fails on `answer`); remove the catch around the write
(`test_a_write_the_store_refuses_returns_none` fails with the driver's error).

**2.14 R.** New file `tests/outlook/test_outlook_retention.py`, one test,
`test_outlook_runs_are_pruned_on_the_staging_clock`: `_plain_table_prune_targets(
SimpleNamespace(retention_staging_days=45))`, imported from `booksmart.main`, contains the tuple
`("booksmart_data", "outlook_runs", "generated_at", 45)`. -> verify: `PYTHONPATH=src python -m
pytest tests/outlook/test_outlook_retention.py -q` prints `1 failed`, on that assert.

**2.15 G.** `_plain_table_prune_targets` (`src/booksmart/main.py:1337`) gains one tuple after the
`staging_market_briefs` line: `("booksmart_data", "outlook_runs", "generated_at", staging_days)`.
-> verify: the 2.14 command prints `1 passed`.
Mutations: write the literal 90 in place of `staging_days` (the test fails: it expects 45); name
the column `as_of` (the test fails).

**Caller's gates after phase 2:** `PYTHONPATH=src python -m pytest tests -q`; `python -m ruff
check --no-cache src scripts tests`; `python scripts/comment_budget.py` as the pre-commit hook
runs it, read for the copied files (K31). No frontend gate: this phase touches nothing under
`frontend/`.

### Phase 3: the bias service, its schedule, and the WebSocket surface

Written by the second planner run (N45). After this phase the three products compute and store a
bias on the application's schedule and on request, and the server serves it. Nothing under
`frontend/src` changes: the contract's two new entries sit in `terminal_unused` until phase 5
(K21, P62).

**Fixed values for the service's tests.** `NOW` is `2026-10-02T14:02:31Z` and `CLOSE` is
`2026-10-02T14:00:00Z`, both aware. `MH` is `get_product_by_root("GC").market_hours`. `VALID` is
the mapping `{"permission": "LONG", "confidence": "MEDIUM", "summary": "s", "reasons": ["F1"],
"would_change": "w"}`. `ANSWERED` is `{"answer": VALID, "model": "DeepSeek V4.1 Flash",
"attempts": ["DeepSeek V4.1 Flash: valid on attempt 1 (3 s)"]}`.

**3.1 R.** New file `tests/outlook/test_outlook_service.py`, on the `bd_session` fixture. Its
first import is `from booksmart.outlook.service import OutlookService`; it also imports
`OutlookRunCompleted` from `booksmart.core.types`, `OutlookUnavailable` and `build` from
`booksmart.outlook.facts`, and `OutlookRunModel`. Its harness:

- The fixture helper of step 2.4 (one function that opens a `.json.gz` under
  `tests/fixtures/outlook/` and builds a `SheetInputs`), copied into this file.
- A fake `load`: an async function that records its keyword arguments and returns the inputs it
  was given, or raises the exception it was given. A fake `ask`: a plain function that records
  its positional arguments and returns the mapping it was given, or raises.
- A real `EventBus`, with one plain handler subscribed to `OutlookRunCompleted` that appends each
  event to a list.
- A builder that returns `OutlookService(root="GC", bar_repo=None, pg_session_factory=None,
  market_hours=MH, event_bus=<the bus>, load=<fake>, ask=<fake>, clock=<a function returning
  NOW>)`. Rows are read back with a `select` of `OutlookRunModel` ordered by `id`.

Every test below awaits `service.run_scheduled("30m", CLOSE)` once, over the `gc_30m` inputs and
`ANSWERED` unless its row says otherwise.

| test | arrange | the assertion |
|---|---|---|
| `test_an_answered_run_is_stored_and_announced` | | one row: `instrument == "GC"`, `frame == "30m"`, `trigger == "scheduled"`, `status == "answered"`, `permission == "LONG"`, `confidence == "MEDIUM"`, `answer == VALID`, `model == "deepseek-v4.1-flash"`, `error is None`, and `contract` equal to `build("GC", <the inputs>, "30m").contract`. One event: `id` equal to the row's `id`, `frame == "30m"`, `trigger == "scheduled"`, `status == "answered"`, `timestamp == NOW` |
| `test_the_model_is_asked_with_the_rendered_sheet_and_its_fact_ids` | | the fake `ask` has one recorded call, `("GC", <the fixture's sheet>, <the fixture's ids>, "30m")`; the fake `load` has one, with `root == "GC"`, `as_of == NOW` and `frame == "30m"` |
| `test_the_stored_facts_are_the_sheets_head_and_its_facts` | | `row.facts["head"]` equals the first line of the fixture's `sheet`; the mapping of `id` to `lean` over `row.facts["facts"]` equals the fixture's `ids`; every stored fact's `text` is a non-empty string that the fixture's `sheet` contains |
| `test_a_scheduled_run_stores_its_close_and_the_moment_it_describes` | | `row.close_at` with its zone dropped is `2026-10-02 14:00:00`, and `row.as_of` with its zone dropped is `2026-10-02 14:02:31` (SQLite gives the value back with no zone, P122) |
| `test_no_key_stores_no_answer_with_the_facts` | `monkeypatch.delenv("OPENCODE_API_KEY", raising=False)`, and the service built with no `ask` argument, so the real one runs | `status == "no_answer"`; `attempts == ["OPENCODE_API_KEY is not set."]`; `facts is not None`; `answer`, `permission`, `confidence`, `model` and `error` are each None; the event's `status == "no_answer"` |
| `test_a_sheet_the_loader_refuses_is_stored_as_unavailable` | `load` raises `OutlookUnavailable("No GC minute bars in the 24 hours before the request.")` | `status == "unavailable"`; `error` equals that sentence; `facts`, `contract` and `attempts` are each None; the fake `ask` has no recorded call; the event's `status == "unavailable"` |
| `test_a_sheet_the_builder_refuses_is_stored_as_unavailable` | the `gc_30m` inputs with `resolved["ref_epoch"]` replaced by `resolved["last_bar_epoch"] + 60 + 1200` | `status == "unavailable"`; `error` equals the stale-bar sentence of step 2.4 with the fixture's `resolved["instrument"]`; the fake `ask` has no recorded call |
| `test_an_unexpected_error_is_stored_as_failed` | `load` raises `RuntimeError("boom")` | nothing is raised; `status == "failed"`; `error is None`; `facts is None`; the event's `status == "failed"` |
| `test_a_model_call_that_raises_is_stored_as_failed_with_the_facts` | `ask` raises `RuntimeError("boom")` | `status == "failed"`; `error is None`; `model is None`; `row.facts["head"]` equals the first line of the fixture's `sheet` |
| `test_a_run_the_store_refuses_is_still_announced` | `bd_ready` of `booksmart.outlook.store` replaced to return False, as step 2.12 does | nothing is raised; the table holds no row; one event, with `id is None` and `status == "answered"` |

-> verify: `PYTHONPATH=src python -m pytest tests/outlook/test_outlook_service.py -q` ends in a
collection error, `ModuleNotFoundError: No module named 'booksmart.outlook.service'`.

**3.2 G.** Two changes (K6, K12, K13, K16, K39).

`OutlookRunCompleted` in `src/booksmart/core/types.py`, after `SignalUpdated` (`:833`): a plain
`@dataclass` with the fields `id` (an integer or None), `frame`, `trigger`, `status`,
`timestamp`, in that order.

New file `src/booksmart/outlook/service.py` with the class `OutlookService`.

| part | the behaviour it must have |
|---|---|
| constructor | keyword-only: `root`, `bar_repo`, `pg_session_factory`, `market_hours`, `event_bus`, and four seams with defaults, `load` (`load_inputs`), `ask` (`models.ask`), `clock` (the aware UTC now) and `sleep` (`asyncio.sleep`). It holds one `asyncio.Lock` and the frame of the run in flight, None at the start (K39) |
| `async run_scheduled(frame, close_at)` | waits for the lock, then does one run with the trigger `scheduled`. It returns nothing and raises nothing but a cancellation |
| a run, in this order | (1) the frame in flight is set. (2) `as_of` is read from the clock once the lock is held. (3) `inputs = await load(root=..., as_of=..., frame=..., bar_repo=..., pg_session_factory=..., market_hours=...)`. (4) `sheet = build(root, inputs, frame)` and `facts_text = sheet.render()`. (5) `result = await asyncio.to_thread(ask, sheet.product, facts_text, sheet.ids(), frame)`. This is the application's `service.run` order (`app/bias/service.py`, N44) |
| the status | `answered` when `result["answer"]` isn't None, else `no_answer`. `OutlookUnavailable` from (3) or (4) gives `unavailable`, with the exception's text as `error`. Any other `Exception` gives `failed`, logged as `outlook.run_failed` with the traceback, and `error` stays None |
| what is stored | one `save_run` call, with `generated_at` read from the clock after (5): `instrument` is the root; `contract` is `sheet.contract`, or None with no sheet; `permission` and `confidence` are the answer's, set only when answered; `answer` is the answer mapping; `facts` is `{"head": <the first line of facts_text>, "facts": [{"id", "lean", "text"} for each fact of the sheet, in the sheet's order]}` whenever the sheet was built, else None; `model` is the `id` of the `MODELS` entry whose `label` equals `result["model"]`, or None (A6); `attempts` is `result["attempts"]`, or None when `ask` wasn't reached; `error` as above |
| the end of a run | the frame in flight is cleared and the lock released in a `finally`. Then, outside the lock, `OutlookRunCompleted(id=<what save_run returned>, frame, trigger, status, timestamp=<generated_at>)` is published on the bus, and `outlook.run_completed` is logged with the root, the frame, the trigger, the status and the id. A cancelled run stores nothing and publishes nothing |
| imports | `build` and `OutlookUnavailable` from `.facts`, `load_inputs` from `.loader`, `save_run` from `.store`, `MODELS` and `ask` through `from . import models`. Nothing from `booksmart.ai`, `booksmart.signals` or `booksmart.websocket` (the anti-goal) |

-> verify: the 3.1 command prints `10 passed`.
Mutations: store `answered` whatever `ask` returned (`test_no_key_stores_no_answer_with_the_facts`
fails on `status`); let the general handler take `OutlookUnavailable` too (the two `unavailable`
tests fail on `status`); store the model's label
(`test_an_answered_run_is_stored_and_announced` fails on `model`); skip the publish when
`save_run` returns None (`test_a_run_the_store_refuses_is_still_announced` fails: no event).

**3.3 R.** Ten more tests in `tests/outlook/test_outlook_service.py`. Two additions to the
harness: a fake `ask` that sets a `threading.Event` named `entered` when it is called and then
waits on a second one, `release`, before it returns `ANSWERED`; and a handler that sets an
`asyncio.Event` on each completion, which a test awaits under `asyncio.wait_for(..., 5)`. No test
sleeps: a test waits for `entered` with `await asyncio.to_thread(entered.wait, 5)`, and yields
with `await asyncio.sleep(0)`. The fake `load` returns the `gc_30m` inputs for `30m` and the
`gc_4h` inputs for `4h`. `T(text)` reads a UTC time of 2026-10-02 unless the row gives a date.

| test | arrange | the assertion |
|---|---|---|
| `test_a_request_is_accepted_and_stored_as_on_demand` | `service.request_run("30m")`, then the completion is awaited | the call returned `(True, None)`; one row with `trigger == "on_demand"`, `close_at is None` and `frame == "30m"`; one event with `trigger == "on_demand"` |
| `test_a_request_is_refused_while_a_run_is_in_flight` | the blocking `ask`; `request_run("30m")`, then at once, with no `await` between, `request_run("4h")`; then `entered` is awaited and `request_run("4h")` is called again; then `release` is set and the completion awaited; then `request_run("4h")` a third time and its completion awaited | the four return values, in order, are `(True, None)`, `(False, "30m")`, `(False, "30m")` and `(True, None)`; two rows, with frames `30m` then `4h` |
| `test_a_request_is_refused_while_a_scheduled_run_is_in_flight` | the blocking `ask`; `run_scheduled("4h", CLOSE)` started as a task; `entered` awaited; `request_run("30m")`; `release` set; the task awaited | the request returned `(False, "4h")`; one row |
| `test_a_scheduled_run_waits_for_a_run_in_flight` | the blocking `ask`; `request_run("30m")`; `entered` awaited; `run_scheduled("30m", CLOSE)` started as a task; three yields | before `release`: the task isn't done and no event has arrived. After `release` and both completions: two events, with triggers `on_demand` then `scheduled`, and two rows |
| `test_the_first_tick_arms_and_runs_nothing` | `await service.tick(T("14:10:00Z"))` on a new service | the return value is `2026-10-02T14:32:30Z`; no event, no row, and the fake `load` has no recorded call |
| `test_a_tick_at_the_armed_time_runs_the_due_frame_once` | the arming tick at `14:10:00Z`, then `tick(T("14:32:30Z"))`, then the same tick again | the second tick returned `2026-10-02T15:02:30Z`; after the third, one event in all, with `frame == "30m"` and `trigger == "scheduled"`; the row's `close_at` with its zone dropped is `2026-10-02 14:30:00` |
| `test_a_tick_runs_both_frames_in_order_when_both_are_due` | the arming tick at `13:50:00Z`, then `tick(T("14:02:30Z"))` | two events, with frames `30m` then `4h`; the tick returned `2026-10-02T14:32:30Z` |
| `test_a_tick_inside_the_daily_break_runs_nothing` | the arming tick at `2026-10-01T21:20:00Z`, then `tick` at `2026-10-01T21:32:30Z` | no event; the second tick returned `2026-10-01T22:02:30Z` |
| `test_the_loop_sleeps_to_the_earliest_armed_time` | the clock returns `14:10:00Z`; the fake `sleep` records its argument and raises `asyncio.CancelledError` | `await service.schedule_loop()` raises `asyncio.CancelledError`, and the recorded arguments are `[1350.0]` |
| `test_an_error_in_one_pass_of_the_loop_does_not_stop_it` | the clock raises `RuntimeError` on its first call and returns `14:10:00Z` after it; the fake `sleep` records each argument and raises `asyncio.CancelledError` on its second call | the recorded arguments are `[30, 1350.0]` |

-> verify: the 3.1 command prints `10 failed, 10 passed`; each failure is an `AttributeError`
naming `request_run`, `tick` or `schedule_loop`.

**3.4 G.** Three methods on `OutlookService`, and one constant (K15, K16, K17).

| name | the behaviour it must have |
|---|---|
| `request_run(frame)` | a plain method, not a coroutine, so that the check and the claim can't be split by another task. When a frame is in flight it returns `(False, <that frame>)`. Otherwise it sets the frame in flight, starts one background task that takes the lock and does one run with the trigger `on_demand` and no `close_at`, keeps a reference to the task until it ends, and returns `(True, None)` |
| `async tick(now)` | The first call arms both frames with `next_refresh(now, frame, tz=market_hours.tz)`, logs `outlook.schedule_armed` with the root and the two times, and runs nothing. A later call takes `due_runs(now, <the armed times>, market_hours)`, keeps the armed times it returns, and awaits `run_scheduled(frame, close_at)` for each run in the order given. Every call returns the earliest armed time |
| `async schedule_loop()` | forever: read the clock once, `wake = await tick(<that reading>)`, then `await sleep(max(0, <seconds from the reading to wake>))`. An `Exception` in a pass is logged as `outlook.schedule_error` with the traceback, the loop sleeps `SCHEDULE_ERROR_WAIT_S`, and it goes on. A cancellation ends it |
| `SCHEDULE_ERROR_WAIT_S` | 30, a module constant |

-> verify: the 3.1 command prints `20 passed`.
Mutations: drop the in-flight check from `request_run`
(`test_a_request_is_refused_while_a_run_is_in_flight` fails on its second value); set the frame
in flight inside the background task and not before it (the same test fails on its second
value); keep the old armed times in `tick`
(`test_a_tick_at_the_armed_time_runs_the_due_frame_once` fails: two events); remove the catch in
`schedule_loop` (`test_an_error_in_one_pass_of_the_loop_does_not_stop_it` fails with the
`RuntimeError`).

**3.5 R.** The history domain, red (K19, K21). Three files.

`frontend/contract/ws_contract.json`: `history` gains `"outlook_runs": ["id", "generated_at",
"as_of", "frame", "close_at", "trigger", "status", "permission", "confidence", "model"]`, and
`terminal_unused.history` gains `"outlook_runs"`.

`tests/websocket/test_frontend_contract.py`: `_history_model_instances()` (`:227`) gains the key
`"outlook_runs"`, an `OutlookRunModel` with every one of its sixteen columns set (`id=7`, the
three times set to the file's `TS`, `attempts=["x"]`, `error="e"`).

New file `tests/websocket/test_history_outlook.py`, with the `store` fixture and the autouse
`_pin_active_root` of `tests/websocket/test_history_specialists.py:41-72` copied, and a row
builder `_run(generated_at, **overrides)` that defaults to an answered scheduled `30m` run for
`GC` with an answer, a facts mapping and an attempts list. `BASE` is a fixed aware UTC time on a
whole second; every request passes `before` one hour after the newest row.

| test | arrange | the assertion |
|---|---|---|
| `test_a_page_holds_the_lean_row_and_nothing_else` | one row | `set(row)` equals the ten names of the contract's list; `row["id"]` is the stored id; `frame == "30m"`, `trigger == "scheduled"`, `status == "answered"`, `permission == "LONG"`, `confidence == "MEDIUM"`, `model == "deepseek-v4.1-flash"`; `row["generated_at"]`, `row["as_of"]` and `row["close_at"]` each parse with `datetime.fromisoformat` to the stored instant when a value with no zone is read as UTC |
| `test_a_run_on_demand_has_a_null_close` | one row with `trigger="on_demand"`, `close_at=None` | `row["close_at"] is None` and `row["trigger"] == "on_demand"` |
| `test_rows_are_scoped_to_the_products_root` | one row each for `GC`, `ES` and `NQ` | a request with no instrument returns `out["instrument"] == "GC"` and only the `GC` row's id; with `"instrument": "ES"` it returns only the `ES` row's id |
| `test_rows_come_back_oldest_first` | three `GC` rows, at `BASE`, 30 minutes later and 60 minutes later | the ids of `out["rows"]` are in that order |

-> verify: `PYTHONPATH=src python -m pytest tests/websocket/test_history_outlook.py
tests/websocket/test_frontend_contract.py -q` prints `6 failed`: the four new tests with
`BadRequestError: unknown_domain`, `test_every_contract_history_domain_is_registered` on its set
comparison, and `test_every_history_normalizer_emits_contract_fields[outlook_runs]` with
`KeyError: 'outlook_runs'`. Every other test of the contract file passes.

**3.6 G.** In `src/booksmart/websocket/history_api.py` (K19):

| name | the behaviour it must have |
|---|---|
| `normalize_outlook_run_history(row)` | after `normalize_fusion_panel_history` (`:742`). It returns the ten lean fields and no other key: `id`, the three times through `_iso`, and the six text columns as stored. It reads no other attribute of the row |
| `DOMAINS["outlook_runs"]` | a `_DomainSpec` in the form of the staging domains (`:943-976`): `OutlookRunModel`, `"generated_at"`, `"bd"`, the normalizer, `keying="optional"`, `product_stamped=True` (P65) |
| `_WIRE_COLUMNS["outlook_runs"]` (`:1015`) | the same ten names, so that a page never selects `answer`, `facts` or `attempts` |

-> verify: the 3.5 command prints no failure, and the contract file's count is one more than
before step 3.5 (the new parameter); the new file prints 4 passed.
Mutations: add `"facts": row.facts` to the normalizer
(`test_a_page_holds_the_lean_row_and_nothing_else` fails: the projected row has no such
attribute); set `product_stamped=False` (`test_rows_are_scoped_to_the_products_root` fails: the
first request returns three ids).

**3.7 R.** The `OUTLOOK` event, red (K18, K21). Four files.

`frontend/contract/ws_contract.json`: `events` gains `"OUTLOOK": ["ts", "id", "frame", "trigger",
"status"]`, and `terminal_unused.events` gains `"OUTLOOK"`.

`tests/websocket/_events.py`: a factory `make_outlook_run_completed()` beside
`make_killzone_update` (`:308`), returning `OutlookRunCompleted(id=7, frame="30m",
trigger="scheduled", status="answered", timestamp=<the file's fixed time>)`.

`tests/websocket/test_frontend_contract.py`: `_serializer_event_payloads()` (`:83`) gains
`"OUTLOOK": S.serialize(E.make_outlook_run_completed())`.

New file `tests/websocket/test_trigger_events.py`, with a server builder in the form of
`tests/websocket/test_subscriptions.py:18-26`, a client attached as
`tests/websocket/test_heat_stream.py:59-75` attaches one, a reply capture as
`test_subscriptions.py` has, and a helper `_queued_frames(server, ws)` that returns the parsed
JSON of each message queued for the client, on the pattern of `_queued_types`
(`test_subscriptions.py:45`).

| test | arrange | the assertion |
|---|---|---|
| `test_a_subscribe_naming_outlook_is_accepted` | `await server._handle_subscribe(ws, {"topics": ["OUTLOOK"]}, "r1")` | the reply's `ok is True` and its `data["topics"] == ["OUTLOOK"]` |
| `test_a_published_bias_run_reaches_a_subscribed_client` | `server._install_subscriptions()`; the client subscribed to `["OUTLOOK"]`; `await server._event_bus.publish(E.make_outlook_run_completed())` | `_queued_frames` holds one frame, with `eventType == "OUTLOOK"`, `id == 7`, `frame == "30m"`, `trigger == "scheduled"`, `status == "answered"`, and `ts` equal to the factory time's `isoformat()` |
| `test_a_run_the_store_refused_is_sent_with_a_null_id` | the same, with the event's `id` set to None | the frame's `id is None` |

-> verify: `PYTHONPATH=src python -m pytest tests/websocket/test_trigger_events.py
tests/websocket/test_frontend_contract.py -q` fails in two groups. In the new file, 3 failed: the
subscribe test on `ok` (the reply is `unknown_topic`), and the two publish tests with no frame
queued. In the contract file, every case of `test_every_event_serializer_emits_contract_fields`
(32 with the new one, on today's 31 events) and `test_every_contract_event_has_a_fixture` fail
with `ValueError: No serializer registered for OutlookRunCompleted`, because the payload map is
built whole on each call (`:83-139`, `websocket/serializers.py:67-68`). The history tests of the
contract file pass.

**3.8 G.** In `src/booksmart/websocket/serializers.py`, a serializer registered for
`OutlookRunCompleted` in the form of `KillzoneUpdate`'s (`:1010-1041`), returning `eventType`
`"OUTLOOK"`, `ts` through `_serialize_datetime`, and `id`, `frame`, `trigger`, `status` as they
are. In `src/booksmart/websocket/server.py`: `OutlookRunCompleted` joins `EVENT_TYPES` (`:110`)
and `"OUTLOOK"` joins `VALID_TOPICS` (`:149`). It joins neither `_LATEST_ONLY_TYPES` nor
`_HISTORY_TYPES` (P60). -> verify: the 3.7 command prints no failure; the new file prints 3
passed, and the contract file's count is one more than before step 3.7.
Mutations: take `OutlookRunCompleted` out of `EVENT_TYPES`
(`test_a_published_bias_run_reaches_a_subscribed_client` fails: no frame); take `"OUTLOOK"` out
of `VALID_TOPICS` (`test_a_subscribe_naming_outlook_is_accepted` fails).

**3.9 R.** The two bias actions, red (K20). New file `tests/websocket/test_outlook_actions.py`,
with the `settings_api` fixture of `tests/websocket/test_settings_actions.py:10-27` copied under
the name `history_api`, a server built as `:79-99` builds one, and every action called as
`await server._dispatch_history_action(<action>, <message>)`. A fake service is a small class
with `request_run(frame)` that records the frame and returns the pair the test gave it. Rows are
stored through `bd.get_bd_session`.

| test | arrange | the assertion |
|---|---|---|
| `test_get_outlook_run_returns_the_full_row` | one answered row with an answer, a facts mapping, an attempts list and `contract="GCZ6"` | `reply["run"]` has exactly the fourteen keys of the full row (the ten lean names and `contract`, `answer`, `facts`, `error`); `answer` and `facts` equal the stored mappings; `"attempts"` isn't a key |
| `test_get_outlook_run_gives_null_for_an_unknown_id` | an empty table, `{"id": 99}` | `reply == {"run": None}` |
| `test_get_outlook_run_refuses_a_bad_id`, for `{}`, `{"id": "7"}`, `{"id": 7.5}` and `{"id": True}` | | `BadRequestError` whose text is `bad_id` |
| `test_generate_outlook_hands_the_frame_to_the_service` | `server.set_outlook_service(<fake returning (True, None)>)`, `{"frame": "4h"}` | `reply == {"accepted": True, "running_frame": None}`, and the fake recorded `["4h"]` |
| `test_generate_outlook_reports_the_run_in_flight` | the fake returns `(False, "30m")` | `reply == {"accepted": False, "running_frame": "30m"}` |
| `test_generate_outlook_refuses_a_bad_frame`, for `{}`, `{"frame": "1h"}` and `{"frame": 30}` | a fake service set | `BadRequestError` whose text is `bad_frame`, and the fake recorded nothing |
| `test_generate_outlook_without_a_service_is_unavailable` | no service set, `{"frame": "30m"}` | `BadRequestError` whose text is `outlook_unavailable` |
| `test_a_bad_frame_is_reported_before_a_missing_service` | no service set, `{"frame": "1h"}` | `BadRequestError` whose text is `bad_frame` |

-> verify: `PYTHONPATH=src python -m pytest tests/websocket/test_outlook_actions.py -q` prints
`13 failed`: the five cases that call `set_outlook_service` with `AttributeError`, and the eight
others with the server's unknown-action error (`_UnknownAction`, `server.py:1586`).

**3.10 G.** Three changes (K19, K20).

| where | the behaviour it must have |
|---|---|
| `HistoryApi.get_outlook_run(msg)` in `history_api.py`, beside `get_settings` (`:1578`) | `msg["id"]` must be an `int` and not a `bool`; anything else raises `BadRequestError("bad_id")`. With no store, or when the read fails (logged as `outlook.load_failed`), it returns `{"run": None}`, as `get_settings` degrades. It reads the one row with that `id`, whatever its instrument (K19), and returns `{"run": <the full row>}`, or `{"run": None}` when there is none |
| `normalize_outlook_run_full(row)` in `history_api.py` | the lean fields of `normalize_outlook_run_history` plus `contract`, `answer`, `facts` and `error` as stored. Never `attempts` |
| `WebSocketServer` in `server.py` | `__init__` sets the service to None beside the brief dependencies (`:423-431`). `set_outlook_service(service)` stores it, in the form of `set_brief_deps` (`:433`). The type name comes from an import under `TYPE_CHECKING` (`:63-72`) |
| `_dispatch_history_action` (`:1460`), two branches before the final `raise` (`:1586`) | `get_outlook_run`: with no `HistoryApi` it returns `{"run": None}`, else the method's reply. `generate_outlook`: a `frame` that isn't a key of `schedule.CLOSES` raises `BadRequestError("bad_frame")`, checked first; then no service raises `BadRequestError("outlook_unavailable")`; then `accepted, running = service.request_run(frame)` and the reply is `{"accepted": accepted, "running_frame": running}` |

-> verify: the 3.9 command prints `13 passed`.
Mutations: add `attempts` to the full normalizer (`test_get_outlook_run_returns_the_full_row`
fails on its key set); accept a `bool` as an id (`test_get_outlook_run_refuses_a_bad_id` fails on
`{"id": True}`); check the service before the frame
(`test_a_bad_frame_is_reported_before_a_missing_service` fails: the text is
`outlook_unavailable`); reply `accepted` True whatever the service returned
(`test_generate_outlook_reports_the_run_in_flight` fails).

**3.11 G.** The wiring in `src/booksmart/main.py`, and the key's name. There is no red step: the
lines sit inside `main()`, which no test can import a closure from (P99), and every piece of
logic they call was pinned in steps 3.1 to 3.10.

| where | the change |
|---|---|
| after the server is built (`:3285-3295`) | when `bar_repo is not None` (K6, P91): one `OutlookService(root=product_spec.root_symbol, bar_repo=bar_repo, pg_session_factory=get_pg_session, market_hours=active_market_hours, event_bus=event_bus)`, then `ws_server.set_outlook_service(...)`. Otherwise the name holds None and nothing is set |
| beside `manual_brief_task` (`:6832-6834`) | when the service exists, `outlook_task = asyncio.create_task(outlook_service.schedule_loop())`; otherwise `outlook_task = None` |
| the shutdown block, beside the cancel of `manual_brief_task` (`:6873-6874`) | `if outlook_task: outlook_task.cancel()` |
| `.env.example`, after `OPENROUTER_API_KEY=` (`:134`) | one comment line saying that the key is OpenCode Go's and that the terminal's bias reads it, and that without it each bias run is stored with no answer; then `OPENCODE_API_KEY=` with no value (C9) |

-> verify, each from the worktree's root:
`PYTHONPATH=src python -c "import booksmart.main"` exits 0 and prints nothing;
`Grep` for `OutlookService\(|set_outlook_service\(|schedule_loop\(\)|outlook_task\.cancel\(\)` over
`src/booksmart/main.py` finds four lines, one for each;
`Grep` for `^OPENCODE_API_KEY=$` over `.env.example` finds one line;
`Grep` for `outlook`, case-insensitive, over `src/booksmart` finds lines in `outlook/`, `main.py`,
`core/types.py`, `core/booksmart_data_models.py`, `websocket/` and `news/calendar.py` (one line
there today, N45) and in no other file, so nothing under `ai/`, `signals/` or `telegram/` names
it (the anti-goal);
and the 3.1, 3.7 and 3.9 commands print `20 passed`, no failure, and `13 passed`.
No edit to `docker-compose.yml`: the three products get every key of `.env.prod` through
`env_file` (`docker-compose.yml:4`, `:104`, `:168`).

**Caller's gates after phase 3:** `PYTHONPATH=src python -m pytest tests -q`; `python -m ruff
check --no-cache src scripts tests`; in `frontend/`, after the guard, `npx vitest run
src/services/mock/fixtures/contract.test.ts` prints its baseline with no failure, which is the
check that the two new contract entries sit in `terminal_unused` (P62). No other frontend gate:
this phase touches nothing under `frontend/src`.

### Phase 4: the panel stage, the half-hour run, the cadence, and the cycle event

Deliverables C5 (the `SPECIALIST_CYCLE` event and the two cadence actions) and C6. Fourteen steps.
Steps 4.1 and 4.3 edit the function the hourly brief runs, and steps 4.7 and 4.14 add a second
holder of `brief_generation_lock`; both are high-risk surfaces (R1, R3, and the Risks section).
Nothing here changes the hourly cycle's stored rows, its directive, its brief, or what it installs.
The one thing the hourly cycle gains is a publish after its fusion row (step 4.3).

Fixed values used by the tests of this phase:

| value | what it is |
|---|---|
| `"GCM6"` | the instrument of the harness in `tests/ai/test_mech_directive_wiring.py` (`:222-225`) |
| `2026-10-02T14:30:00Z` | a Friday, 10:30 New York: `is_open` is True for GC, ES and NQ (measured, N46) |
| `2026-10-03T14:30:00Z` | a Saturday: `is_open` is False (measured, N46) |
| `2026-10-01T21:30:00Z` | a Thursday, 17:30 New York, inside the daily break: `is_open` is False (measured, N46) |
| the calendar | `get_product_by_root("GC").market_hours`, the real one (`products/registry.py:33`) |
| the cadence key | `specialist_cadence.GC`, holding the bare JSON string `"hour"` or `"half"` (K24) |

**4.1 P.** The prefactor of the cycle function (K23, K42). One file,
`src/booksmart/ai/orchestrator.py`, and no test file.

| symbol | the behaviour it must have |
|---|---|
| `PanelStage` | a dataclass with `frozen=True, slots=True`, placed after `SpecialistBiasCycleBuild` (`:373`). Thirteen fields, in this order and with these annotations: `cycle_id: str`, `log_scope: str`, `ctx: dict`, `cycle_now: datetime`, `ladder: dict`, `panel: "SpecialistPanel"`, `effective_panel: "SpecialistPanel"`, `fusion: "FusionPanel"`, `panel_latency_ms: int`, `degraded_count: int`, `call_count: int`, `cache_hit_count: int`, `retry_total: int`. `SpecialistPanel` is imported under `TYPE_CHECKING`, beside `FusionPanel` (`:48`), from `.specialists.runtime` |
| `_run_panel_stage(self, instrument, *, cycle_mode)` | an `async` method placed directly above `_build_specialist_bias_cycle`. It holds, moved and not copied, every line of that function from `if self._specialist_runtime is None:` (`:2665`) to the `return None` that follows the fusion write (`:2750`), with phase 1's `build_cells(ctx)` and its `cells=` argument. Each `return None` stays a `return None`. After the fusion write succeeds it returns a `PanelStage` built from the thirteen local names. It returns `PanelStage | None` |
| `_build_specialist_bias_cycle` | its signature doesn't change. Its first statement after its imports awaits `self._run_panel_stage(instrument, cycle_mode=cycle_mode)`; a None result returns None; otherwise the thirteen names are bound from the record, under the same names, so that no line of the directive half (`:2752-2939`) is edited |
| the function-level imports (`:2660-2663`, `:2671`) | each goes with the lines that use it: `uuid`, `fuse_panel` and `load_ai_config` to the stage; `render_panel_block` and `validate_directive` stay; the repository as `_repo` is imported in both |

The thirteen names are the measured set of N41: the names assigned in the moved lines that the
directive half reads. The eight other names assigned there (`panel_provider`, `panel_model`,
`invoked_keys`, `cache_hit_keys`, `findings_written`, `findings_parity`, `specialists_enabled`,
`panel_start`) stay local to the stage. `log_scope` keeps its two values in this step.

-> verify, each from the worktree's root:
`PYTHONPATH=src python -m pytest tests/ai/test_mech_directive_wiring.py -q` prints its baseline
with no failure (the count after step 1.8);
`PYTHONPATH=src python -m pytest tests/ai/test_mech_bias_cycle.py
tests/ai/test_mech_directive_cutover.py tests/ai/test_specialist_shadow_lineage.py
tests/ai/test_specialist_digest.py -q` prints its baseline with no failure;
`python -m ruff check --no-cache src/booksmart/ai/orchestrator.py` prints `All checks passed!`
(a name the directive half reads and the record lacks is an `F821` here);
`git show --stat --format= HEAD` lists `src/booksmart/ai/orchestrator.py` and no other file;
`Grep` over that file finds one line for `def _run_panel_stage`, one for `class PanelStage`, two
for `save_staging_specialist_findings\(` and two for `save_staging_fusion_panel\(` (one of each
in the stage and one in the shadow-compare pipeline, P117), so the lines were moved and no copy
was left.
If a test file needs an edit for these commands to pass, the implementer stops and reports it:
either the move changed behaviour or a test was pinned to the function's structure, and the
caller decides which.

**4.2 R.** The half-hour run and the cycle event, red (K23, K26, K43). One file,
`tests/ai/test_mech_directive_wiring.py`. Two helpers beside `_run_bias_cycle`:

| helper | what it does |
|---|---|
| `_run_half_hour(orch)` | awaits `orch.generate_specialist_half_hour("GCM6")` and returns the result |
| `_cycle_events(orch)` | imports `SpecialistCycleStored` from `booksmart.core.types` inside its own body (so that the file still collects at this commit), subscribes a new list's `append` to that class on `orch.event_bus`, and returns the list |

Every test below takes `_init_bd` and `monkeypatch` and runs the production shape, as `:859-860`
does: `AI_SPECIALIST_ENABLED` set to `false` in the body, then `_specialist("mech", _code_dims(),
mech_dimensions_enabled=True)`. `bd` is the store that `_init_bd` yields. Fusion rows are read in
`id` order.

| test | arrange | the assertion |
|---|---|---|
| `test_a_half_hour_run_stores_the_panel_and_its_fusion_and_nothing_else` | `_run_half_hour(orch)` | it returns True; the finding rows' `specialist_key` values, sorted, equal `sorted(SPECIALISTS)` (seven); there is one fusion row, with `cycle_mode == "half_hour"` and `cycle_complete is False`; every finding row's `cycle_id` equals the fusion row's; `_mech_rows(bd) == []`; `_brief_rows(bd) == []`. Each assertion carries a message that names the row kind |
| `test_a_half_hour_run_leaves_the_installed_snapshot_as_it_was` | `build = await _run_bias_cycle(orch)`; `orch.install_live_specialist_bias(build.snapshot)`; then `_run_half_hour(orch)` | `orch.get_live_specialist_bias() is build.snapshot`; the fusion rows' modes are `["live_bias", "half_hour"]`; one mech row and one brief row, both from the hourly cycle |
| `test_a_half_hour_run_with_no_panel_source_stores_nothing` | the orchestrator built with `mech_dimensions_enabled=False`, the LLM switch still `false` | `_run_half_hour` returns False; no finding row and no fusion row |
| `test_a_half_hour_run_announces_its_stored_cycle` | `events = _cycle_events(orch)`; `_run_half_hour(orch)` | one event; its `cycle_mode == "half_hour"`; its `cycle_id` equals the fusion row's; its `timestamp.tzinfo is not None` |
| `test_the_hourly_cycle_announces_its_stored_cycle` | `events = _cycle_events(orch)`; `build = await _run_bias_cycle(orch)` | one event; its `cycle_mode == "live_bias"`; its `cycle_id == build.snapshot.cycle_id` |
| `test_a_cycle_whose_fusion_row_is_not_stored_announces_nothing` | `booksmart.signals.repository.save_staging_fusion_panel` replaced, through `monkeypatch.setattr`, by an `async` function that returns -1; `events = _cycle_events(orch)`; `_run_half_hour(orch)` | it returns False, and `events == []` |
| `test_the_cycle_event_arrives_after_its_fusion_row_is_readable` | an `async` handler subscribed to `SpecialistCycleStored` on `orch.event_bus` that appends `len(await _fusion_rows(bd))` to a list (the class imported inside the test body); `_run_half_hour(orch)` | the list equals `[1]` |

-> verify: `PYTHONPATH=src python -m pytest tests/ai/test_mech_directive_wiring.py -q` prints the
baseline passed and `7 failed`: the first three with `AttributeError` naming
`generate_specialist_half_hour`, and the last four with `ImportError` naming
`SpecialistCycleStored`.

**4.3 G.** Three changes (K23, K26).

| where | the behaviour it must have |
|---|---|
| `src/booksmart/core/types.py`, after `OutlookRunCompleted` | a plain `@dataclass` `SpecialistCycleStored` with `cycle_id: str`, `cycle_mode: str` and `timestamp: datetime`, in that order, no default |
| `_run_panel_stage` in `ai/orchestrator.py` | `log_scope` is `specialist_live` for `live_bias`, `specialist_half_hour` for `half_hour`, and `specialist_shadow` otherwise. After the fusion write has succeeded, and before the record is returned, it awaits `self.event_bus.publish(...)` of one `SpecialistCycleStored` with the stage's `cycle_id`, its `cycle_mode` and `timestamp=cycle_now`. No `try` around the publish (P82, P112). The class joins the import at `:21` |
| `generate_specialist_half_hour(self, instrument) -> bool` in `ai/orchestrator.py`, after `generate_specialist_live_bias` (`:2941`) | it awaits `self._run_panel_stage(instrument, cycle_mode="half_hour")` and returns whether a record came back. It builds no directive, calls no brief function, doesn't call `mark_specialist_cycle_complete`, and doesn't call `install_live_specialist_bias` |

-> verify: the 4.2 command prints the baseline plus 7 passed, and the four-file command of step
4.1 prints its baseline with no failure.
Mutations (the live cycle and the half-hour run's anti-goals; each undone before the next):
move the publish above the fusion write
(`test_the_cycle_event_arrives_after_its_fusion_row_is_readable` fails with `[0]`, and
`test_a_cycle_whose_fusion_row_is_not_stored_announces_nothing` fails with one event);
remove the publish (`test_a_half_hour_run_announces_its_stored_cycle` and
`test_the_hourly_cycle_announces_its_stored_cycle` fail with no event);
make the half-hour method await `_build_specialist_bias_cycle` with `cycle_mode="half_hour"` and
install its snapshot (`test_a_half_hour_run_stores_the_panel_and_its_fusion_and_nothing_else`
fails on the mech rows, and `test_a_half_hour_run_leaves_the_installed_snapshot_as_it_was` fails
on identity);
make the half-hour method call `mark_specialist_cycle_complete`
(`..._and_nothing_else` fails on `cycle_complete`);
pass `cycle_mode="live_bias"` from the half-hour method (`..._and_nothing_else` fails on
`cycle_mode`).

**4.4 R.** The `SPECIALIST_CYCLE` event, red (K26, K41). Four files, in the form of step 3.7.

`frontend/contract/ws_contract.json`: `events` gains `"SPECIALIST_CYCLE": ["ts", "cycleId",
"cycleMode"]`, and `terminal_unused.events` gains `"SPECIALIST_CYCLE"`.

`tests/websocket/_events.py`: a factory `make_specialist_cycle_stored()` beside
`make_outlook_run_completed`, returning `SpecialistCycleStored(cycle_id="c-1",
cycle_mode="half_hour", timestamp=TS)`.

`tests/websocket/test_frontend_contract.py`: `_serializer_event_payloads()` gains
`"SPECIALIST_CYCLE": S.serialize(E.make_specialist_cycle_stored())`.

`tests/websocket/test_trigger_events.py` (created in step 3.7) gains two tests on its own helpers:

| test | arrange | the assertion |
|---|---|---|
| `test_a_subscribe_naming_specialist_cycle_is_accepted` | `await server._handle_subscribe(ws, {"topics": ["SPECIALIST_CYCLE"]}, "r1")` | the reply's `ok is True` and its `data["topics"] == ["SPECIALIST_CYCLE"]` |
| `test_a_stored_cycle_reaches_a_subscribed_client` | `server._install_subscriptions()`; the client subscribed to `["SPECIALIST_CYCLE"]`; `await server._event_bus.publish(E.make_specialist_cycle_stored())` | `_queued_frames` holds one frame, with `eventType == "SPECIALIST_CYCLE"`, `cycleId == "c-1"`, `cycleMode == "half_hour"`, and `ts` equal to `TS.isoformat()` |

-> verify: `PYTHONPATH=src python -m pytest tests/websocket/test_trigger_events.py
tests/websocket/test_frontend_contract.py -q` fails in two groups. In the trigger file, `2 failed,
3 passed`: the subscribe test on `ok` (the reply is `unknown_topic`) and the publish test with no
frame queued. In the contract file, every case of
`test_every_event_serializer_emits_contract_fields` (33 with the new one) and
`test_every_contract_event_has_a_fixture` fail with `ValueError: No serializer registered for
SpecialistCycleStored`. The history tests of the contract file pass.

**4.5 G.** In `src/booksmart/websocket/serializers.py`, a serializer registered for
`SpecialistCycleStored` in the form of `OutlookRunCompleted`'s (step 3.8), returning `eventType`
`"SPECIALIST_CYCLE"`, `ts` through `_serialize_datetime`, `cycleId` from `cycle_id` and
`cycleMode` from `cycle_mode`. In `src/booksmart/websocket/server.py`: the class joins
`EVENT_TYPES` (`:110`) and `"SPECIALIST_CYCLE"` joins `VALID_TOPICS` (`:149`). It joins neither
`_LATEST_ONLY_TYPES` nor `_HISTORY_TYPES` (P60). -> verify: the 4.4 command prints no failure; the
trigger file prints `5 passed`, and the contract file's count is one more than before step 4.4.
Mutations: take the class out of `EVENT_TYPES` (`test_a_stored_cycle_reaches_a_subscribed_client`
fails: no frame); take `"SPECIALIST_CYCLE"` out of `VALID_TOPICS`
(`test_a_subscribe_naming_specialist_cycle_is_accepted` fails).

**4.6 R.** The cadence store and the tick, red (K24, K25, K44). New file
`tests/core/test_specialist_cadence.py` (`tests/core/` is a package and holds one test file
today, N46). The store tests take `bd_session`; rows are written and read through
`bd.get_bd_session` with `UserSettingModel`. The tick's tests pass the real GC calendar, a fixed
`now`, a new `asyncio.Lock()`, and a `run` that is an `async` function recording its calls in a
list and returning True.

| test | arrange | the assertion |
|---|---|---|
| `test_a_missing_row_reads_as_hour` | an empty store | `await read_cadence("GC") == "hour"` |
| `test_a_saved_cadence_is_read_back_for_its_own_product` | `await write_cadence("GC", "half")` | the write returned True; `read_cadence("GC") == "half"`; `read_cadence("ES") == "hour"` |
| `test_the_cadence_is_stored_under_the_products_key_as_a_bare_string` | the same write; then a row stored directly with key `specialist_cadence.ES` and value `"half"` | the store holds a row whose `key == "specialist_cadence.GC"` and whose `value == "half"`; and `read_cadence("ES") == "half"` |
| `test_a_second_save_replaces_the_first` | `half`, then `hour`, for `GC` | `read_cadence("GC") == "hour"`, and the store holds one row for that key |
| `test_an_unknown_stored_value_reads_as_hour` | rows stored directly: `specialist_cadence.GC` with `"weekly"`, `specialist_cadence.ES` with `{"cadence": "half"}` | both read `hour` |
| `test_a_store_that_is_not_ready_reads_as_hour_and_saves_nothing` | no `bd_session`; `await bd.close_booksmart_data()` first, so the test doesn't depend on what ran before it | `read_cadence("GC") == "hour"`, and `write_cadence("GC", "half") is False` |
| `test_a_store_that_fails_reads_as_hour_and_saves_nothing` | no `bd_session`; `await bd.init_booksmart_data("sqlite+aiosqlite://")` with no table created, closed again in a `finally` | the same two assertions |
| `test_the_tick_is_closed_outside_market_hours`, for the Saturday and for the break | the tick called with no row stored, then again after `write_cadence("GC", "half")` | both calls return `"closed"`, and `run` recorded no call |
| `test_the_tick_does_nothing_at_cadence_hour` | the open instant, no row; called once with the lock free and once with the lock held | both calls return `"cadence_hour"`, and `run` recorded no call |
| `test_the_tick_is_busy_while_a_brief_is_generating` | the open instant, `half` stored, `await lock.acquire()` before the call; the tick awaited through `asyncio.wait_for(..., timeout=1.0)`, so that a tick which waits for the lock fails in a second and not at the 30 s budget | it returns `"busy"`; `run` recorded no call; `lock.locked()` is still True |
| `test_the_tick_runs_under_the_lock_and_frees_it` | the open instant, `half` stored, a `run` that appends `lock.locked()` | it returns `"ran"`; the list equals `[True]`; `lock.locked()` is False afterwards |
| `test_a_run_that_raises_leaves_the_lock_free` | the same, with a `run` that raises `RuntimeError("boom")` | the tick raises that `RuntimeError`, and `lock.locked()` is False afterwards |

-> verify: `PYTHONPATH=src python -m pytest tests/core/test_specialist_cadence.py -q` fails at
collection with `ModuleNotFoundError: No module named 'booksmart.core.specialist_cadence'`, and
runs no test.

**4.7 G.** New module `src/booksmart/core/specialist_cadence.py` (K24, K25, K44). It imports
nothing from `booksmart.ai` or `booksmart.websocket`. Its logger is a `structlog` logger, created
as `core/market_holidays.py:15-19` creates one.

| name | the behaviour it must have |
|---|---|
| `CADENCES` | the tuple `("hour", "half")` |
| `async read_cadence(root) -> str` | when `bd_ready()` is false it returns `"hour"`. Otherwise it reads the `UserSettingModel` row whose key is `specialist_cadence.{root}` through `get_bd_session`, and returns the stored value when that value is a `str` in `CADENCES`, and `"hour"` in every other case: no row, any other value, or a read that raises (logged as `cadence.read_failed` with the root). It never raises |
| `async write_cadence(root, value) -> bool` | when `bd_ready()` is false it returns False. Otherwise it upserts the row under that key with `session.merge`, as `set_settings` does (`websocket/history_api.py:1603-1608`), with the value as given and `updated_at` set to the current UTC time, and returns True. A write that raises is logged as `cadence.write_failed` with the root and returns False. It doesn't validate the value: `set_specialist_cadence` does (step 4.11), and `read_cadence` reads an unknown value as `hour` |
| `async half_hour_tick(*, root, market_hours, now, lock, run) -> str` | in this order: `"closed"` when `market_hours.is_open(now)` is false; `"cadence_hour"` when `await read_cadence(root)` isn't `"half"`; `"busy"` when `lock.locked()`; otherwise it awaits `run()` inside `async with lock` and returns `"ran"`, whatever `run` returned. A `run` that raises is not caught. Each return is logged first as `specialist.half_hour_tick` with the root and the reason |

-> verify: the 4.6 command prints `13 passed`.
Mutations (the lock is the one the hourly brief takes, `main.py:4176`; each undone before the
next): await `run()` without taking the lock (`test_the_tick_runs_under_the_lock_and_frees_it`
fails with `[False]`); take the lock with `acquire` and release it after `run()` returns, with no
`finally` (`test_a_run_that_raises_leaves_the_lock_free` fails); take the lock without the
`locked()` check (`test_the_tick_is_busy_while_a_brief_is_generating` fails with a timeout);
read the cadence before the market check (`test_the_tick_is_closed_outside_market_hours` fails on
its first call with `"cadence_hour"`); drop the market check (the same test fails on its second
call with `"ran"`); return the stored value without the `CADENCES` check
(`test_an_unknown_stored_value_reads_as_hour` fails).

**4.8 R.** The dossier script, red (K28). New file `tests/scripts/test_signal_review_dossiers.py`.
It loads `scripts/signal_review_dossiers.py` by path, as
`tests/scripts/test_failed_auction_census.py:22-27` loads its script, and replaces the module's
`query` (`:43`, the one function that reaches a container) with a stub that returns the rows the
test gives it. Each row is a mapping of strings, as `csv.DictReader` gives them, with `id`,
`panel_id`, `cycle_mode`, `generated_at` (for example `2026-10-02T14:00:05+00:00`) and
`instrument` (`GCZ6:COMEX`).

| test | arrange | the assertion |
|---|---|---|
| `test_the_fallback_never_returns_a_half_hour_panel` | `p-hour` with `cycle_mode` `live_bias` at 14:00:05Z, and `p-half` with `half_hour` at 14:30:05Z; `by_id, find = load_panels("2026-10-02T00:00:00+00:00")` | `find("GCZ6:COMEX", <14:45:00Z, aware>)["panel_id"] == "p-hour"`, with a message naming the panel returned; and `set(by_id) == {"p-hour"}` |
| `test_the_fallback_returns_the_latest_hourly_panel` | two `live_bias` panels, `p-1` at 14:00:05Z and `p-2` at 15:00:05Z | the lookup at 15:10:00Z returns `p-2`, and at 14:45:00Z returns `p-1` |

-> verify: `PYTHONPATH=src python -m pytest tests/scripts/test_signal_review_dossiers.py -q`
prints `1 failed, 1 passed`: the first test fails because the lookup returns `p-half`.

**4.9 G.** In `scripts/signal_review_dossiers.py`, `load_panels` (`:170`) drops every row whose
`cycle_mode` is `half_hour` before it builds `by_id` and the latest-before index. Nothing else in
the script changes; `COLS["panels"]` already selects the column (`:35`). -> verify: the 4.8
command prints `2 passed`, and `python -m ruff check --no-cache
scripts/signal_review_dossiers.py` prints `All checks passed!`.

**4.10 R.** The two cadence actions, red (K20, K24). New file
`tests/websocket/test_cadence_actions.py`, with the `settings_api` fixture of
`tests/websocket/test_settings_actions.py:10-27` copied under the name `history_api`, and an
autouse fixture that pins the product as `tests/websocket/test_history_specialists.py:66-72` does
(`_active_root` returns `"GC"`). A server is built as `test_settings_actions.py:86-94` builds one.

| test | arrange | the assertion |
|---|---|---|
| `test_the_cadence_reads_hour_before_any_save` | an empty store | `await api.get_specialist_cadence({}) == {"cadence": "hour"}` |
| `test_a_saved_cadence_is_returned_and_read_back` | `await api.set_specialist_cadence({"cadence": "half"})` | the reply is `{"cadence": "half"}`, and `get_specialist_cadence({})` then returns the same |
| `test_the_cadence_is_saved_for_the_active_product_only` | the same save; then `_active_root` pinned to `"ES"` | `get_specialist_cadence({}) == {"cadence": "hour"}` |
| `test_a_bad_cadence_is_refused_and_nothing_is_saved`, for `{"cadence": "weekly"}`, `{}`, `{"cadence": 1}` and `{"cadence": "HALF"}` | | `BadRequestError` whose text is `bad_cadence`, and `get_specialist_cadence({})` still returns `{"cadence": "hour"}` |
| `test_a_save_the_store_refuses_is_reported` | `await bd.close_booksmart_data()` in the body, before the save | `set_specialist_cadence({"cadence": "half"})` raises `BadRequestError` whose text is `cadence_not_saved`, and `get_specialist_cadence({})` returns `{"cadence": "hour"}` |
| `test_the_cadence_actions_route_through_the_server_dispatch` | a server with the API | `await server._dispatch_history_action("set_specialist_cadence", {"cadence": "half"})` returns `{"cadence": "half"}`, and the `get_specialist_cadence` action then returns the same |
| `test_the_cadence_actions_without_a_history_api` | a server built with no `history_api` | the `get_specialist_cadence` action returns `{"cadence": "hour"}`, and the `set_specialist_cadence` action raises `BadRequestError` whose text is `cadence_not_saved` |

-> verify: `PYTHONPATH=src python -m pytest tests/websocket/test_cadence_actions.py -q` prints
`10 failed`: the eight cases that call the API's methods with `AttributeError`, and the two that
go through the server with its unknown-action error (`_UnknownAction`, `server.py:1586`).

**4.11 G.** Two changes (K20, K24).

| where | the behaviour it must have |
|---|---|
| `HistoryApi.get_specialist_cadence(msg)` in `websocket/history_api.py`, beside `get_settings` (`:1578`) | returns `{"cadence": await read_cadence(self._active_root())}`. It never raises |
| `HistoryApi.set_specialist_cadence(msg)` | `msg.get("cadence")` must be a `str` in `CADENCES`; anything else raises `BadRequestError("bad_cadence")`, checked before any write. Then `await write_cadence(self._active_root(), <the value>)`; a False result raises `BadRequestError("cadence_not_saved")`. It returns `{"cadence": <the value>}`. The three names are a module-level import from `..core.specialist_cadence` |
| `_dispatch_history_action` in `websocket/server.py`, two branches before the final `raise` (`:1586`), after the two of step 3.10 | `get_specialist_cadence`: with no `HistoryApi` it returns `{"cadence": "hour"}`, else the method's reply. `set_specialist_cadence`: with no `HistoryApi` it raises `BadRequestError("cadence_not_saved")`, else the method's reply |

-> verify: the 4.10 command prints `10 passed`.
Mutations: save before the check (`test_a_bad_cadence_is_refused_and_nothing_is_saved` fails:
nothing is raised, or the cadence read back isn't `hour`); use a fixed root in place of
`_active_root()` (`test_the_cadence_is_saved_for_the_active_product_only` fails); reply
`{"cadence": "half"}` whatever `write_cadence` returned
(`test_a_save_the_store_refuses_is_reported` fails).

**4.12 R.** The forward helper, red (K26, P93, P95). New file
`tests/test_main_cycle_event_forward.py`. It imports `_forward_specialist_cycle_events` from
`booksmart.main` at module level, as `tests/test_main_snapshot_scheduling.py:8` imports names of
that module. Each test builds two `EventBus()` instances, `specialist_bus` and `main_bus`, and
calls `_forward_specialist_cycle_events(specialist_bus, main_bus)`.

| test | arrange | the assertion |
|---|---|---|
| `test_a_stored_cycle_on_the_specialist_bus_reaches_the_main_bus` | a list's `append` subscribed to `SpecialistCycleStored` on `main_bus`; one such event published on `specialist_bus` | the list holds that one event, by identity |
| `test_a_signal_event_does_not_cross_from_the_specialist_bus` | a list's `append` subscribed to `SignalGenerated` on `main_bus`; `SignalGenerated(signal_id="sig-1", instrument="GCM6", signal_type="LONG", timestamp=<a fixed aware time>)` published on `specialist_bus` | the list is empty |

-> verify: `PYTHONPATH=src python -m pytest tests/test_main_cycle_event_forward.py -q` fails at
collection with `ImportError: cannot import name '_forward_specialist_cycle_events'`, and runs no
test.

**4.13 G.** In `src/booksmart/main.py`, a module-level function
`_forward_specialist_cycle_events(specialist_bus, main_bus) -> None`, placed with the module's
other helpers above `main()`. It subscribes `main_bus.publish`, the bound method itself and no
wrapper, to `SpecialistCycleStored` on `specialist_bus`, and to no other class. (A plain function
that calls `publish` would be run as a synchronous handler, and its coroutine would never be
awaited: `core/event_bus.py:70-73`.) `SpecialistCycleStored` joins the module's import from
`.core.types`. -> verify: the 4.12 command prints `2 passed`.
Mutations: subscribe a `lambda` that calls `main_bus.publish(event)`
(`test_a_stored_cycle_on_the_specialist_bus_reaches_the_main_bus` fails: the list is empty); add a
second subscription for `SignalGenerated`
(`test_a_signal_event_does_not_cross_from_the_specialist_bus` fails).

**4.14 G.** The wiring in `src/booksmart/main.py`. There is no red step, for the reason step 3.11
gives (P99): every piece of logic these lines call was pinned in steps 4.2 to 4.13.

| where | the change |
|---|---|
| right after `specialist_event_bus = EventBus()` (`:3558`) | `_forward_specialist_cycle_events(specialist_event_bus, event_bus)` |
| a closure `half_hour_specialist_run()`, defined directly after `generate_hourly_brief` (`:4814`) | it returns at once when `specialist_shadow_orchestrator is None`. Otherwise it awaits `half_hour_tick(root=product_spec.root_symbol, market_hours=active_market_hours, now=<the current aware UTC time>, lock=brief_generation_lock, run=<a zero-argument callable>)`. The callable returns the awaitable of `specialist_shadow_orchestrator.generate_specialist_half_hour(active_instrument)`, and reads `active_instrument` when it is called, because a roll rebinds that name (`:2858`, `:2924`). The closure returns None |
| right after the hourly brief's registration (`:5199-5204`) | `scheduler.add_cron_job(half_hour_specialist_run, hour=_HOURLY_MARKET_BRIEF_CRON_HOURS, minute=30, job_id="half_hour_specialist_run")` |

Nothing is added to `_on_brief_job_missed` (`:4235`): a half-hour job that the scheduler missed
starts no catch-up, and the next :30 is the retry (K25, N46).

-> verify, each from the worktree's root:
`PYTHONPATH=src python -c "import booksmart.main"` exits 0 and prints nothing;
`Grep` over `src/booksmart/main.py` finds two lines for `_forward_specialist_cycle_events\(` (the
definition and the call), one for `half_hour_tick\(`, one for `generate_specialist_half_hour\(`,
and one for `job_id="half_hour_specialist_run"`;
`Grep` for `half_hour` over `src/booksmart/telegram` and `src/booksmart/signals` finds nothing
(the anti-goal: a half-hour run reaches neither);
`python -m ruff check --no-cache src/booksmart/main.py` prints `All checks passed!`;
and the commands of steps 4.2, 4.6, 4.10 and 4.12 print the baseline plus 7 passed, `13 passed`,
`10 passed` and `2 passed`.

**Caller's gates after phase 4:** `PYTHONPATH=src python -m pytest tests -q`; `python -m ruff
check --no-cache src scripts tests`; in `frontend/`, after the guard, `npx vitest run
src/services/mock/fixtures/contract.test.ts` prints its baseline with no failure (the new event
sits in `terminal_unused`, P62). No other frontend gate: this phase touches nothing under
`frontend/src`. The mutations of steps 4.3 and 4.7 are in the phase report before the caller
reads this phase as done.

### Phase 5: the page's data layer and its components, built beside the old page

The route doesn't change in this phase: `/gc/intel` draws today's page until phase 6 (K36). Paths
are under `frontend/src` unless a step says otherwise, and every vitest command runs from
`frontend/` after the guard.

- **Two dispatches.** Steps 5.1 to 5.18 are pure modules: no React, no data source. Steps 5.19 to
  5.32 are the hooks and the components. The caller runs `npx tsc -b` between the two.
- **A red step whose module is new** fails as a whole file: vitest prints `Test Files  1 failed
  (1)` and runs no test, and the error is vite's `Failed to resolve import "<specifier>" from
  "<the test file>". Does the file exist?` (N51). **A red step that adds tests to a module that
  exists** fails test by test, because a name the module doesn't export yet is `undefined` at run
  time.
- **A test count** counts each row of an `it.each` as one test, as vitest does.
- **Words.** Every string a trader reads is the mockup's or table W's. A step gives it in quotes,
  and the implementer copies it by character: `…` is U+2026, `−` is U+2212, `·` is U+00B7, `×` is
  U+00D7, and `—` is U+2014. Every clock text is HH:MM.
- **Components** take props and read no store and no data source; `CadenceSeg` is the one
  exception (step 5.24). They carry `itl-` class names and import no stylesheet; phase 6 writes
  the rules. A component test finds an element by its role, its accessible name or its text, and
  asserts two classes only: `itl-low` on a dim delta cell (step 5.27) and `itl-hl` on a
  highlighted card (step 5.25, and the page's test in phase 6). Each is a state the trader sees
  that no text or role carries, so the class is its only seam in jsdom (N54).
- **Numbers** on a card go through `products/format.ts`, as every other page's do: `fmtDeltaFull`
  for a delta, `fmtSigned(value, 1)` for a price change in points, and `fmtPrice(value,
  decimals)` for a level. Where that differs from the mockup's own text it is departure M18.
- **No mutation routine.** The page isn't the emission path, sizing or data integrity, so the
  committed red and green pair is the bar. Step 5.20 lists one mutation anyway, because phase 6
  deletes the old tests of `pageRange`.

**Fixtures.** `features/intel/testFixtures.ts` is test support: a `.ts` file, so the react-refresh
lint rule doesn't scan it (N52). Each name is added in the red step that first uses it. A row
builder returns a wire row (snake-case keys, times as ISO text), and `over` replaces fields.

| name | what it gives | first used |
|---|---|---|
| `NY_CAL` | `{tz: 'America/New_York', open: '18:00', close: '17:00', holidays: []}` | 5.7 |
| `NOW_S` | `1790954220`, Friday 2026-10-02 at 11:17 New York (`15:17:00Z`) | 5.7 |
| `iso(s)` | the ISO-8601 UTC text of an epoch second, as `toISOString` writes it | 5.11 |
| `leanRun(id, frame, closeS, over?)` | the ten lean fields: `id`, `frame`, `close_at: iso(closeS)`, `as_of: iso(closeS + 151)`, `generated_at: iso(closeS + 170)`, `trigger: 'scheduled'`, `status: 'answered'`, `permission: 'LONG'`, `confidence: 'MEDIUM'`, `model: 'm-1'` | 5.11 |
| `onDemandRun(id, frame, asOfS, over?)` | `leanRun` with `close_at: null`, `as_of: iso(asOfS)`, `generated_at: iso(asOfS + 20)`, `trigger: 'on_demand'` | 5.11 |
| `fullRun(id, frame, closeS, over?)` | `leanRun` plus `contract: 'GCZ6'`, `error: null`, `answer: {permission: 'LONG', confidence: 'MEDIUM', summary: 'Buyers hold the 30m.', reasons: [{stance: 'FOR', text: 'r1', facts: ['C1', 'F2']}, {stance: 'AGAINST', text: 'r2', facts: ['B1']}], would_change: [{text: 'w1', facts: ['C1']}]}` and `facts: {head: 'FACTS for GC (GCZ6) on the 30m frame as of 2026-10-02 10:02 New York time', facts: [{id: 'C1', lean: 'UP', text: 'f1'}, {id: 'F2', lean: 'NONE', text: 'f2'}, {id: 'B1', lean: 'DOWN', text: 'f3'}]}` | 5.11 |
| `findingRow(cycleId, atS, key, over?)` | every field of `history.specialist_findings`: `generated_at: iso(atS)`, `cycle_id` and `panel_id` the id, `specialist_key: key`, `bias: 'NEUTRAL'`, `state: 'BALANCED'`, `one_line: 'two-sided'`, `degraded: false`, `cells: null`, and null for the rest | 5.15 |
| `fusionRow(cycleId, atS, over?)` | every field of `history.fusion_panels`: `generated_at: iso(atS)`, the two ids, `cycle_mode: 'live_bias'`, `cycle_complete: true`, `dominant_side: 'LONG'`, `long_alignment_score: 3`, `short_alignment_score: 1`, `dimensions_aligned: 3`, `alignment_score: 3`, `shared_level_weight: null`, `flow_vote: {direction: 'LONG', vote: 1, agreement: 'COHERENT', quality: null}` | 5.15 |
| `cycleRows(cycleId, atS, over?)` | `{findings, fusion}`: one `findingRow` for each of `svi`, `cumulative_delta`, `liquidity`, `large_trades`, `options`, `candles`, and one `fusionRow`. `over.bias[key]` sets that finding's `bias`. `over.deferred[key]` sets `degraded: true`, `state: 'DEFER'` and `failure_class` to the value given (text or null). `over.dominant` and `over.mode` set the fusion row's `dominant_side` and `cycle_mode` | 5.15 |
| `cyclesOf(...sets)` | the cycles of any number of `cycleRows` sets: the rows go through `normalizeHistoryRows(rows, 'generated_at')`, then `normalizeFinding` and `normalizeFusion`, then `buildCycles(findings, fusions, [])` | 5.15 |
| `C0900` | `cycleRows('c-0900', 1790946005, {dominant: 'NONE'})` | 5.15 |
| `C1000` | `cycleRows('c-1000', 1790949605, {bias: {svi: 'LONG', cumulative_delta: 'LONG'}, deferred: {options: 'options_stale'}, dominant: 'LONG'})` | 5.15 |
| `C1030` | `cycleRows('c-1030', 1790951405, {mode: 'half_hour', dominant: 'NONE'})` | 5.15 |
| `C1100` | `cycleRows('c-1100', 1790953205, {bias: {svi: 'SHORT'}, deferred: {options: 'options_stale'}, dominant: 'SHORT'})` | 5.15 |

The clock values behind every assertion below are worked in N49 and N51. At `NOW_S` the 30m
columns run from index 0 at 1790911800 (Thursday 23:30 New York) to index 23 at 1790953200 (11:00);
index 19 is 09:00, 20 is 09:30, 21 is 10:00 and 22 is 10:30. The four sample cycles are stored five
seconds after the 09:00, 10:00, 10:30 and 11:00 closes.

**5.1 P.** `pageRange` moves to its own module. New file
`features/intel/specialists/pageRange.ts` holds, unchanged, what
`features/intel/specialists/useSpecialistCycles.ts` has at `:57-58` (`MAX_PAGES`, `PAGE_LIMIT`),
`:75-78` (`DomainRows`) and `:93-134` (`pageRange`), with its own private `CURSOR` of the same
value. `pageRange` and `DomainRows` are exported; the three constants aren't. The old hook imports
the two names from `./pageRange`, keeps its own `CURSOR` for `fetchLive`, and loses the imports
only `pageRange` used. No test file is touched. -> verify: `cd frontend; npx vitest run
src/features/intel src/app` prints its baseline with no failure.

**5.2 P.** The cache stops depending on the old hook, so that phase 6 can delete the hook.
`SpecialistCyclesResult` and `Status` move, unchanged, from `useSpecialistCycles.ts:65-71` into
`features/intel/specialists/specialistCache.ts`: the interface exported, `Status` not. The cache
imports the type `SpecialistCycle` from `./specialistCycle` in place of its import at `:20`, and
the old hook imports `SpecialistCyclesResult` as a type from `./specialistCache`. The cache's
header comment isn't touched here. No test file is touched. -> verify: the 5.1 command prints the
same baseline.

**5.3 R.** The three new names leave the unused lists (K21). In
`frontend/contract/ws_contract.json`, `terminal_unused.events` loses `OUTLOOK` and
`SPECIALIST_CYCLE`, and `terminal_unused.history` loses `outlook_runs`. Nothing else in the file
changes and no test file is edited. -> verify: `cd frontend; npx vitest run
src/services/mock/fixtures/contract.test.ts` prints `2 failed` and the rest of its baseline passed.
The two are 'event types plus the declared-unused ones equal the contract event keys' and 'history
domains plus the declared-unused ones equal the contract history keys'.

**5.4 G.** The terminal declares the three names, and the mock can build each.

| where | the behaviour it must have |
|---|---|
| `types/events.ts`, `CONTRACT_EVENT_TYPES` (`:24-54`) | gains `'OUTLOOK'` and `'SPECIALIST_CYCLE'` after `'NEWS_STATE'` |
| `types/events.ts`, two interfaces on the model of `KillzoneUpdateEvent` (`:429`), each with a one-line doc comment as that one has | `OutlookEvent`: `eventType: 'OUTLOOK'`, `ts: number`, `id: number or null`, `frame: '30m' or '4h'`, `trigger: 'scheduled' or 'on_demand'`, `status`: one of `answered`, `no_answer`, `unavailable`, `failed`. `SpecialistCycleEvent`: `eventType: 'SPECIALIST_CYCLE'`, `ts: number`, `cycleId: string`, `cycleMode: string` |
| `types/events.ts`, `WireEventMap` (`:536-566`) | one line for each of the two |
| `types/history.ts`, `CONTRACT_HISTORY_DOMAINS` (`:17`) | gains `'outlook_runs'` at its end |
| `services/mock/fixtures/events.ts`, `EVENT_BUILDERS` (`:1125-1155`) and two builders beside the others | `OUTLOOK`: `ts`, an integer `id`, `frame: '30m'`, `trigger: 'scheduled'`, `status: 'answered'`. `SPECIALIST_CYCLE`: `ts`, a `cycleId` text, `cycleMode: 'live_bias'`. Each builds exactly the contract's fields for its event |
| `services/mock/history.ts` | for `outlook_runs`: `CURSOR_FIELD` `'generated_at'`, a line in `ISO_CURSOR_DOMAINS`, `STEP` 1,800, and a `ROW_BUILDERS` entry that returns exactly the ten lean fields of K19, with `as_of` and `close_at` written as ISO text by the builder itself (the series writes ISO for the cursor field alone) |

`services/mock/orchestrator.ts` gets no entry, so the mock emits neither event on a timer (N52).
-> verify: the 5.3 command prints its baseline plus 3 passed and no failure. The contract test
makes one test for each event name and each domain name (N51), so three names add three tests.

**5.5 R.** The mock's four actions, red (K20). In
`services/datasource/MockDataSource.test.ts`, a new `describe('intel actions')` whose tests use
the file's own `ds()`.

| test | the assertion |
|---|---|
| 'the cadence reads hour before any save' | `get_specialist_cadence` on `gc` replies `{cadence: 'hour'}` |
| 'a saved cadence is read back for its product only' | `set_specialist_cadence {cadence: 'half'}` on `gc` replies `{cadence: 'half'}`; then `get_specialist_cadence` replies `{cadence: 'half'}` on `gc` and `{cadence: 'hour'}` on `es` |
| 'generate_outlook is accepted and announces a run on demand' | with a listener subscribed to `OUTLOOK` on `gc`: `generate_outlook {frame: '4h'}` replies `{accepted: true, running_frame: null}`, and the listener then holds one frame whose `eventType` is `'OUTLOOK'`, `frame` is `'4h'` and `trigger` is `'on_demand'` |
| 'get_outlook_run finds no stored run' | `get_outlook_run {id: 1}` replies `{run: null}` |

-> verify: `cd frontend; npx vitest run src/services/datasource/MockDataSource.test.ts` prints `4
failed` and its baseline passed; each failure is `MockDataSource: no handler for action
"<action>"`.

**5.6 G.** In `services/datasource/MockDataSource.ts`: the four action names join `MOCK_ACTIONS`
(`:29-41`), and `handle` (`:159-200`) gets four cases.

| action | the behaviour it must have |
|---|---|
| `get_specialist_cadence` | replies `{cadence}`, the value held for the product; `hour` until one is saved |
| `set_specialist_cadence` | holds `hour` or `half` for the product, in memory, for the life of the instance, and replies `{cadence}`. Any other value throws an `Error` whose text is `bad_cadence` |
| `generate_outlook` | replies `{accepted: true, running_frame: null}`, and inside `handle`, before the reply, emits one `OUTLOOK` frame for the product through the instance's own `emit` (`:71-75`): the payload of `buildEvent('OUTLOOK', ...)` with `frame` the requested one and `trigger: 'on_demand'`. No timer is used, so the disposed check that `request` already makes (`:127`) is the only guard it needs |
| `get_outlook_run` | replies `{run: null}` |

-> verify: the 5.5 command prints its baseline plus 4 passed.

**5.7 R.** The page's clock rules, red (K29, K30, K33). New file
`features/intel/intelTime.test.ts`; it imports from `./intelTime` and `./testFixtures` (which
this step creates with `NY_CAL` and `NOW_S`). Every call below takes `NY_CAL` unless the row says
otherwise.

| test | rows | the assertion |
|---|---|---|
| 'clock text is HH:MM on each clock' | 1 | `nyHm(1790949750) === '10:02'`, `nyHm(1790953649) === '11:07'`, `utcHm(1790949750) === '14:02'` |
| 'a close is scheduled when the market was open one second before it' | 8 | `isScheduledClose` is true for 1790888400, 1790893800, 1790974800 and 1791153000, and false for 1790890200, 1790892000, 1790976600 and 1791151200 |
| 'every grain gives 24 columns that end at the newest 30m close' | 3 | for `30m`, `1h` and `4h`: `gridColumns(NY_CAL, NOW_S, grain)` has length 24 and its last value is 1790953200 |
| 'the 30m columns are consecutive half hours' | 1 | index 0 is 1790911800 and index 22 is 1790951400 |
| 'the 1h columns skip the closed hour' | 1 | index 0 is 1790866800; the list holds 1790888400 and 1790895600 and doesn't hold 1790892000 |
| 'the 4h columns sit on the six four-hour closes' | 1 | index 0 is 1790629200, index 1 is 1790647200 and index 22 is 1790949600 |
| 'the latest close of a frame includes a close at that very second' | 1 | `latestFrameClose(NY_CAL, '30m', NOW_S) === 1790953200`; for `'4h'` it is 1790949600; `latestFrameClose(NY_CAL, '4h', 1790949600) === 1790949600`; and on a Saturday, `latestFrameClose(NY_CAL, '30m', 1791039600) === 1790974800` |
| 'the next run is the close plus the settle delay' | 5 | `nextRunAt` gives 1790955150 for (`30m`, `NOW_S`), 1790964150 for (`4h`, `NOW_S`), 1790953350 for (`30m`, 1790953300), 1790955150 for (`30m`, 1790953350) and 1791153150 for (`30m`, 1790975820) |
| 'the window starts 4,500 seconds before the 24th four-hour close' | 1 | `windowStart(NY_CAL, NOW_S) === 1790613900` |
| 'a day label follows the trading day or the calendar day' | 1 | `tradingDayParts(1790911800)` equals `{dow: 'FRI', day: 2, mon: 'OCT'}`; `calendarDayParts(1790911800)` equals `{dow: 'THU', day: 1, mon: 'OCT'}`; `tradingDayParts(1790629200)` equals `{dow: 'MON', day: 28, mon: 'SEP'}` |
| 'a calendar closed for a month gives no column and no next run' | 1 | with `holidays` holding every date from `2026-09-01` to `2026-10-31`: `gridColumns` for `1h` equals `[]`; `latestFrameClose` for `30m` is null; `nextRunAt` for `30m` is null; `windowStart` is `NOW_S - 4500` |

-> verify: `cd frontend; npx vitest run src/features/intel/intelTime.test.ts` prints `Test Files
1 failed (1)` with vite's unresolved-import error for `./intelTime`, and runs no test.

**5.8 G.** New file `features/intel/intelTime.ts`: pure functions, no React, no `Date.now`. Every
New York reading goes through `etFields` of `products/tradingDay.ts`, and the open test is
`isOpenIgnoringBreaks` of `products/tradingCalendar.ts`, which takes milliseconds (N50).

| name | the behaviour it must have |
|---|---|
| `OUTLOOK_SETTLE_S`, `SPECIALIST_VALID_S`, `STALE_AFTER_S` | exported constants 150, 4,500 and 450 |
| `Grain`, `Frame` | the types `'30m'`, `'1h'`, `'4h'` and `'30m'`, `'4h'` |
| `nyHm(epochS)`, `utcHm(epochS)` | HH:MM on the New York clock and on UTC, truncated to the minute |
| `isScheduledClose(cal, closeS)` | true when `isOpenIgnoringBreaks(cal, closeS - 1 s)` is true and the New York minute of the day of `closeS - 1 s` isn't inside `[cal.close, cal.open)` (K30) |
| on a grain or a frame | a close is on `30m` when its New York minute of the day is a multiple of 30, on `1h` when a multiple of 60, and on `4h` when it is one of 120, 360, 600, 840, 1,020 and 1,320 (02:00, 06:00, 10:00, 14:00, 17:00 and 22:00) |
| `gridColumns(cal, nowS, grain)` | epoch seconds, ascending. The last is the newest scheduled 30m close at or before `nowS`; before it, the 23 newest scheduled closes on the grain that are earlier than it |
| `latestFrameClose(cal, frame, atS)` | the newest scheduled close on the frame at or before `atS`, or null |
| `nextRunAt(cal, frame, nowS)` | for the earliest scheduled close `c` on the frame with `c + 150 > nowS`, the value `c + 150`; or null |
| `windowStart(cal, nowS)` | the 24th newest scheduled four-hour close at or before `nowS`, less 4,500 s (K29) |
| `tradingDayParts(epochS)`, `calendarDayParts(epochS)` | `{dow, day, mon}` of the New York date: three upper-case letters, the day number with no leading zero, three upper-case letters. The trading day is the date of the instant plus six hours, so 18:00 starts the next day; the calendar day is the date of the instant itself |
| the bound | every walk moves in 1,800 s steps and stops after 1,008 of them (21 days). Past the bound `gridColumns` returns what it found, `latestFrameClose` and `nextRunAt` return null, and `windowStart` returns the oldest four-hour close it found less 4,500 s, or `nowS - 4500` when it found none |

-> verify: the 5.7 command prints `Test Files  1 passed (1)` and `Tests  24 passed (24)`.

**5.9 R.** The cells on a finding, red (K22). In
`features/intel/specialists/specialistCycle.test.ts`, a new `describe('cells')`. Each test calls
`normalizeFinding` on a row with the `specialist_key` and the `cells` value named.

| test | rows | the assertion |
|---|---|---|
| 'a cumulative_delta row carries its delta cells' | 1 | with `cells: {timeframes: [{tf: '5m', delta: 200, points: 6, verdict: 'REWARDED', below_floor: false}, {tf: '10m', delta: -40, points: -0.3, verdict: 'FLAT', below_floor: true}], session_delta: 1250}`: `deltaCells` equals `{timeframes: [{tf: '5m', delta: 200, points: 6, verdict: 'REWARDED', belowFloor: false}, {tf: '10m', delta: -40, points: -0.3, verdict: 'FLAT', belowFloor: true}], sessionDelta: 1250}`, and `candleCells` is null |
| 'a candles row carries its candle cells' | 1 | with `cells: {timeframes: [{tf: '15m', state: 'BUYERS_IN_CONTROL', flow: 'FLOW_WITH', lean: 'UP'}, {tf: '30m', state: 'SELLERS_IN_CONTROL', flow: 'FLOW_AGAINST', lean: 'DOWN'}]}`: `candleCells` equals `{timeframes: [<the same two entries>]}`, and `deltaCells` is null |
| 'a row with no cells has neither' | 1 | a `cumulative_delta` row with `cells: null`, and one with no `cells` key: `deltaCells` is null for both |
| 'cells on another specialist are ignored' | 1 | an `svi` row carrying the delta cells of the first test: `deltaCells` and `candleCells` are both null |
| 'a malformed cells value never throws' | 4 | a `cumulative_delta` row whose `cells` is `'x'`, `[]`, `{timeframes: 'x'}` or `{}`: `deltaCells` is null |
| 'a verdict outside the four words reads as null, and an entry without a name is dropped' | 1 | with `timeframes: [{tf: '5m', delta: 1, points: 1, verdict: 'ODD', below_floor: false}, {delta: 2}]`: `deltaCells.timeframes` equals `[{tf: '5m', delta: 1, points: 1, verdict: null, belowFloor: false}]` |

-> verify: `cd frontend; npx vitest run src/features/intel/specialists/specialistCycle.test.ts`
prints `9 failed` and its baseline passed; the first test fails with `deltaCells` being
`undefined`.

**5.10 G.** In `features/intel/specialists/specialistCycle.ts`: four exported types and two fields
(the data shapes of the Decisions section give the wire form).

| where | the behaviour it must have |
|---|---|
| `DeltaCell`, `DeltaCells` | `{tf, delta, points, verdict, belowFloor}` and `{timeframes, sessionDelta}`. `delta`, `points` and `sessionDelta` are a finite number or null; `verdict` is an `AxisRVerdict` (`types/events.ts:593-594`) or null; `belowFloor` is true only for a stored `true` |
| `CandleCell`, `CandleCells` | `{tf, state, flow, lean}` and `{timeframes}`. `state` is text or null; `flow` is one of `FLOW_WITH`, `FLOW_AGAINST`, `FLOW_FLAT` or null; `lean` is one of `UP`, `DOWN`, `NONE` or null |
| `SpecialistFinding` and `normalizeFinding` (`:147-170`) | gain `deltaCells`, which is non-null on a `cumulative_delta` row only, and `candleCells`, non-null on a `candles` row only. Either is null unless the stored `cells` is an object whose `timeframes` is a list. An entry that isn't an object with a text `tf` is dropped. The order of the entries is the stored order. Nothing throws |

Every `SpecialistFinding` in `frontend/src` is built through `normalizeFinding` (N53), so the two
new fields break no literal. -> verify: the 5.9 command prints its
baseline plus 9 passed.

**5.11 R.** A stored bias run, red (K19). New file
`features/intel/outlook/outlookRun.test.ts`; `testFixtures.ts` gains `iso`, `leanRun`,
`onDemandRun` and `fullRun`.

| test | rows | the assertion |
|---|---|---|
| 'a lean row becomes a run with its times in epoch seconds' | 1 | `normalizeLeanRun(leanRun(7, '30m', 1790949600))` equals `{id: 7, generatedAt: 1790949770, asOf: 1790949751, frame: '30m', closeAt: 1790949600, trigger: 'scheduled', status: 'answered', permission: 'LONG', confidence: 'MEDIUM', model: 'm-1'}` |
| 'a time already in epoch seconds is kept' | 1 | the same row with `generated_at: 1790949770` gives `generatedAt === 1790949770` (the page's reader has turned the cursor field into a number by then, N48) |
| 'a run on demand has no close' | 1 | `normalizeLeanRun(onDemandRun(8, '4h', 1790953500))` has `closeAt === null`, `asOf === 1790953500` and `trigger === 'on_demand'` |
| 'a row the page cannot place is dropped' | 8 | `normalizeLeanRun` returns null for: `'x'`; a row with `id: 'a'`; with `frame: '1h'`; with `status: 'odd'`; with `trigger: 'odd'`; with `as_of: 'not a time'`; with `generated_at: null`; and a scheduled row with `close_at: null` |
| 'a run with no answer carries no permission' | 1 | `leanRun(9, '30m', 1790949600, {status: 'no_answer'})` gives `permission === null` and `confidence === null`, whatever the row holds |
| 'an answered run with an unknown permission is dropped' | 1 | `{status: 'answered', permission: 'UP'}` gives null |
| 'a full row carries the answer, the facts and the contract' | 1 | `normalizeRun(fullRun(7, '30m', 1790949600))` has `contract === 'GCZ6'`, `error === null`, `answer.summary === 'Buyers hold the 30m.'`, `answer.reasons` equal to `[{stance: 'FOR', text: 'r1', facts: ['C1', 'F2']}, {stance: 'AGAINST', text: 'r2', facts: ['B1']}]`, `answer.wouldChange` equal to `[{text: 'w1', facts: ['C1']}]`, `facts.head` equal to the fixture's head, and `facts.facts` equal to the fixture's three entries |
| 'a malformed answer or fact sheet reads as null and the run is kept' | 1 | with `answer: 'x'` and `facts: []`: the result isn't null, `answer` is null and `facts` is null |
| 'a reason with an unknown stance and a fact with no id are dropped' | 1 | with a third reason `{stance: 'MAYBE', text: 'r3', facts: []}` and a fourth fact `{lean: 'UP', text: 'f4'}`: `answer.reasons` has length 2 and `facts.facts` has length 3 |
| 'the error sentence of a run that could not start is kept' | 1 | `fullRun(7, '30m', 1790949600, {status: 'unavailable', answer: null, error: 'The market is closed.'})` gives `error === 'The market is closed.'` and `answer === null` |

-> verify: `cd frontend; npx vitest run src/features/intel/outlook/outlookRun.test.ts` prints
`Test Files  1 failed (1)` with vite's unresolved-import error for `./outlookRun`, and runs no
test.

**5.12 G.** New file `features/intel/outlook/outlookRun.ts`: types and two pure functions.

| name | the behaviour it must have |
|---|---|
| `OutlookRunLean` | `id`, `generatedAt`, `asOf`, `frame`, `closeAt` (a number or null), `trigger`, `status`, `permission` (`LONG`, `SHORT`, `NONE` or null), `confidence` (`LOW`, `MEDIUM`, `HIGH` or null), `model` (text or null) |
| `OutlookRun` | the lean fields plus `contract` (text or null), `error` (text or null), `answer` (`{summary, reasons: [{stance, text, facts}], wouldChange: [{text, facts}]}` or null) and `facts` (`{head, facts: [{id, lean, text}]}` or null) |
| `normalizeLeanRun(row)` | returns a run or null. A time is accepted as a finite number of epoch seconds or as ISO text, and is stored as whole epoch seconds. It returns null when the row isn't an object; when `id` isn't an integer; when `frame`, `status` or `trigger` is outside its list; when `generated_at` or `as_of` isn't a time; when a scheduled row has no `close_at`; or when an answered row's `permission` or `confidence` is outside its list. `permission` and `confidence` are null unless the status is `answered` |
| `normalizeRun(row)` | the same rules for the lean part, then the four full fields. An `answer` or a `facts` value that doesn't have the shape reads as null and the run is kept. A reason whose `stance` isn't `FOR` or `AGAINST` is dropped; a fact with no text `id` is dropped; a `facts` list inside a reason keeps its text entries. `attempts` is never read |

-> verify: the 5.11 command prints `Test Files  1 passed (1)` and `Tests  17 passed (17)`.

**5.13 R.** The words of table W, red. New file `features/intel/wording.test.ts`. Each test
compares one export of `./wording` with the literal text of its row in "Wording the mockup doesn't
have"; the implementer copies the text from that table, not from this step.

| test (one per row of W, W5 has none) | the export and its value |
|---|---|
| W1 | `noAnswerYet('30m') === 'No 30m answer yet.'` and `noAnswerYet('4h') === 'No 4H answer yet.'`; `frameLabel('4h') === '4H'` and `frameLabel('30m') === '30m'` |
| W2 | `staleSuffix('11:00') === ' · no answer yet for the 11:00 close'` |
| W3 | `noValidAnswer('10:30', '10:32') === 'No valid answer for the 10:30 NY close. The facts below are as of 10:32 NY.'` |
| W4 | `noValidAnswerOnDemand('11:05') === 'No valid answer on demand. The facts below are as of 11:05 NY.'` |
| W6 | `runDidNotFinish('10:30') === 'The run for the 10:30 NY close did not finish. There is no answer for this close.'` |
| W7 | `RUN_ON_DEMAND_DID_NOT_FINISH === 'The run on demand did not finish. There is no answer from it.'` |
| W8 | `marketSuffix('closed') === ' · market closed'`, `marketSuffix('break') === ' · scheduled break'`, and `''` for `'open'` and for null |
| W9 | `NO_RUN_IN_FORCE === 'no specialist run in force'`, `NO_READING === 'no reading'`, `NO_FUSED_PANEL === 'no fused panel for this cycle'`, `DASH === '—'` |
| W10 | `NO_CELLS === 'No timeframe cells for this run.'` |
| W11 | `REQUEST_FAILED_SUFFIX === ' · the request did not go through'` |
| W12 | `noStoredAnswer('06:00') === 'No stored answer for the 06:00 NY close.'` |
| W13 | `CADENCE_NOT_CHANGED === 'Specialist cadence not changed.'` |
| W14 | `LOADING_ANSWER === 'loading the last answer…'`, `LOADING_CYCLES === 'loading specialist cycles…'`, `LOADING_CYCLES_NOTE === 'hydrating the newest panels'` |
| W15 | `BIAS_QUERY_FAILED === 'bias query failed'`, `SPECIALIST_QUERY_FAILED === 'specialist query failed'` |
| W16 | `OLDER_NOT_LOADED_SUFFIX === ' · older columns not loaded'` |
| W17 | `NO_CYCLES_YET === 'no specialist cycles yet'` |

-> verify: `cd frontend; npx vitest run src/features/intel/wording.test.ts` prints `Test Files  1
failed (1)` with vite's unresolved-import error for `./wording`, and runs no test.

**5.14 G.** New file `features/intel/wording.ts` with the exports of step 5.13 and nothing else. A
function takes clock text that its caller has already formatted. W5 has no export: the card draws
the stored run's `error` text as it is. -> verify: the 5.13 command prints `Test Files  1 passed
(1)` and `Tests  16 passed (16)`.

**5.15 R.** The grid's model, red (K30). New file `features/intel/intelView.test.ts`;
`testFixtures.ts` gains `findingRow`, `fusionRow`, `cycleRows`, `cyclesOf` and the four sample
sets. Unless a row says otherwise, a test calls `gridModel({cal: NY_CAL, nowS: NOW_S, grain,
cycles, runs, truncated: false})` with `grain: '30m'`, `cycles: cyclesOf(C0900, C1000, C1100)` and
`runs: []`, and reads one row's cells as a list of `{start, span, vote}`. A run in `runs` is a
`normalizeLeanRun` of a fixture row.

| test | rows | the assertion |
|---|---|---|
| 'the rows are the six specialists, fusion and the two bias frames' | 1 | the row labels equal `['svi', 'cumulative_delta', 'liquidity', 'large_trades', 'options', 'candles', 'fusion', 'bias 4H', 'bias 30m']` |
| 'a read that held across two closes is one wide cell' | 1 | the `svi` row equals `[{start: 0, span: 19, vote: null}, {start: 19, span: 2, vote: '·'}, {start: 21, span: 2, vote: 'L'}, {start: 23, span: 1, vote: 'S'}]` |
| 'a half-hour run splits the cell at its close' | 1 | with `C1030` added: the `svi` row equals `[{0, 19, null}, {19, 2, '·'}, {21, 1, 'L'}, {22, 1, '·'}, {23, 1, 'S'}]` |
| 'at the 1h grain a half-hour run between two columns is not drawn' | 1 | with `C1030` added and `grain: '1h'`: the `svi` row equals `[{0, 21, null}, {21, 1, '·'}, {22, 1, 'L'}, {23, 1, 'S'}]` |
| 'two deferred runs stay two cells and are counted by run' | 1 | the `options` row equals `[{0, 19, null}, {19, 2, '·'}, {21, 2, 'D'}, {23, 1, 'D'}]`, and `deferred` equals `['options_stale × 2 (options)']` |
| 'nothing deferred gives an empty list' | 1 | with `cycles: cyclesOf(C0900)`: `deferred` equals `[]` |
| 'a deferred finding with no class is listed as unlabelled' | 1 | with one cycle `cycleRows('c-1100', 1790953205, {deferred: {options: null}})`: `deferred` equals `['unlabelled × 1 (options)']` |
| 'the fusion row follows the dominant side, and a tie reads as neutral' | 1 | the `fusion` row equals `[{0, 19, null}, {19, 2, '·'}, {21, 2, 'L'}, {23, 1, 'S'}]`; with `C1100`'s `dominant` set to `'TIE'` its last cell's vote is `'·'` |
| 'the 4H bias row holds a run until the next four-hour close' | 1 | with scheduled 4h runs for the closes 1790935200 (`permission: 'SHORT'`) and 1790949600 (`LONG`): the `bias 4H` row equals `[{0, 13, null}, {13, 8, 'S'}, {21, 3, 'L'}]` |
| 'a 30m run with no answer draws as defer, and a close with no run stays blank' | 1 | with scheduled 30m runs for 1790949600 (answered, `LONG`) and 1790951400 (`status: 'no_answer'`): the `bias 30m` row equals `[{0, 21, null}, {21, 1, 'L'}, {22, 1, 'D'}, {23, 1, null}]` |
| 'a run on demand fills no cell' | 1 | the runs of the test before plus `onDemandRun(9, '30m', 1790953500, {permission: 'SHORT'})`: the `bias 30m` row is the same list |
| 'a cell names its run, its word and its span' | 1 | the `svi` cell at 21 has the aria text `'svi, run at 10:00 New York, long, in force for 2 columns'`; the `options` cell at 23 has `'options, run at 11:00 New York, defer'`; the `fusion` cell at 19 has `'fusion, run at 09:00 New York, none, in force for 2 columns'`; with the 4h runs above, the `bias 4H` cell at 21 has `'bias 4H, run at 10:02 New York, long, in force for 3 columns'`; and a blank cell's aria text is null |
| 'a column is labelled by its New York hour, and the last one is NOW' | 1 | `columns[23].label === 'NOW'`, `columns[22].label === ''`, `columns[21].label === '10'`, `columns[21].aria === 'Open the 10:00 New York close'`, `columns[21].closeS === 1790949600`; at `grain: '1h'`, `columns[22].label === '10'` |
| 'the day header is the trading day, shortened when it is narrow' | 4 | `dayGroups` as a list of `{label, span}`: for `1h`, `[{'THU 1 OCT', 7}, {'FRI 2 OCT', 17}]`; for `4h`, `[{'MON', 1}, {'TUE 29 SEP', 6}, {'WED 30 SEP', 6}, {'THU 1 OCT', 6}, {'FRI 2 OCT', 5}]`; for `30m`, `[{'FRI 2 OCT', 24}]`; and for `1h` at `nowS: 1790903820`, `[{'THU 1 OCT', 21}, {'FRI 2', 3}]` |
| 'the span line starts at the first column' | 1 | for `1h`: `spanLine === '24 columns · from THU 1 OCT 11:00 NY'`; for `30m`: `'24 columns · from THU 1 OCT 23:30 NY'`; for `1h` with `truncated: true`: `'24 columns · from THU 1 OCT 11:00 NY · older columns not loaded'` |
| 'the rule line names the grain' | 1 | for `4h`: `rule === 'One column per 4h candle close on the New York clock; the last column is now. Each cell is the read in force at that close. A read that held across several closes is drawn as one wide cell.'` |
| 'the NOW column reads up to now and not past the validity window' | 1 | `cycleInForce(cyclesOf(C0900), {closeS: 1790953200, isNow: true}, NOW_S)` is null (the run is older than `NOW_S - 4500`, which is 1790949720); and with a cycle `cycleRows('c-late', 1790954100)` it returns the cycle whose `cycleId` is `'c-late'` (a run stored after the close plus 150 s still shows at `NOW`) |
| 'a selection that is not a column moves to the newest column before it' | 1 | with the `1h` columns: `resolveSelection(columns, 1790951400) === 1790949600`; `resolveSelection(columns, 1790953200)` is null; `resolveSelection(columns, 1790800000) === 1790866800`; `resolveSelection(columns, null)` is null |

-> verify: `cd frontend; npx vitest run src/features/intel/intelView.test.ts` prints `Test Files
1 failed (1)` with vite's unresolved-import error for `./intelView`, and runs no test.

**5.16 G.** New file `features/intel/intelView.ts`, pure, with these exports. It imports the clock
rules from `./intelTime`, the words from `./wording`, and types only from the two data modules.

| name | the behaviour it must have |
|---|---|
| `Vote` | `'L'`, `'S'`, `'·'` or `'D'` |
| `voteOf(finding)` | `'D'` when the finding is degraded; else `'L'` for the bias `LONG`, `'S'` for `SHORT`, and `'·'` for anything else |
| `cycleInForce(cycles, column, nowS)` | the cycle with the greatest `generatedAt` such that `generatedAt <= closeS + 150` and `generatedAt >= closeS - 4500`; for the `NOW` column the bounds are `<= nowS` and `>= nowS - 4500`. A cycle with no `generatedAt` is never in force. Null when there is none. No cycle is left out for its mode |
| `biasRunAt(runs, cal, frame, atS)` | the scheduled run of the frame whose `closeAt` equals `latestFrameClose(cal, frame, atS)`; with two, the one with the greater `generatedAt`; null with none. A run on demand is never returned |
| `resolveSelection(columns, selectedCloseS)` | the mockup's `curIdx` (`:777-784`); `columns` is the list of close seconds that `gridColumns` returns. Null stays null. A value that is a column is kept; a value that isn't becomes the newest column at or before it, or the first column when there is none. A result that is the last column becomes null, which is the live view |
| `gridModel({cal, nowS, grain, cycles, runs, truncated})` | returns `columns`, `dayGroups`, `rows`, `spanLine`, `deferred` and `rule`, as the next rows say |
| `columns` | one `{closeS, isNow, label, aria}` for each value of `gridColumns`. `label` is `NOW` for the last column; otherwise the New York hour as two digits, and the empty text on a :30 column at the `30m` grain. `aria` is 'Open the {HH:MM} New York close' |
| `dayGroups` | adjacent columns with the same trading day, as `{label, span}`. The label is `{DOW} {D} {MON}` when the span is 5 or more, `{DOW} {D}` when it is 2 to 4, and `{DOW}` when it is 1 (the mockup, `:796`) |
| `rows` | nine `{label, cells}` in the order of the first test. Each cell is `{start, span, vote, aria}`. For a specialist row a column's value is `voteOf` of that key's finding in the cycle in force, or blank when there is no cycle or no such finding. For `fusion` it is `'L'` or `'S'` by the fusion row's `dominantSide` and `'·'` for any other value, or blank with no fusion row. For a bias row it comes from `biasRunAt` at the column's close (the `NOW` column included): `'L'`, `'S'` or `'·'` by `permission` for an answered run, `'D'` for a run that isn't answered, blank with no run |
| merging | adjacent columns of a row are one cell when they hold the same run (the same cycle key, or the same run id), and adjacent blank columns are one blank cell. Two different runs with the same vote stay two cells |
| a cell's `aria` | null for a blank cell. Otherwise '{label}, run at {HH:MM} New York, {word}' and then ', in force for {n} columns' when the span is above 1. The time is the cycle's `generatedAt`, or the bias run's `asOf`. The word is `long`, `short`, `defer`, and for `'·'` it is `neutral` on a specialist row and `none` on `fusion` and the two bias rows (the mockup, `:822`) |
| `spanLine` | '{n} columns · from {DOW} {D} {MON} {HH:MM} NY', on the calendar day of the first column; then W16's suffix when `truncated` is true. With no column it is the empty text |
| `deferred` | over the distinct cycles in force across the columns (the mockup counts runs, `:830-832`): for each specialist key with at least one degraded finding, in the order of the rows, one text for each failure class, '{class} × {n} ({key})', where the class of a finding that has none is `unlabelled`. An empty list when nothing is deferred; the component then draws "none in view" |
| `rule` | 'One column per {30m, 1h or 4h} candle close on the New York clock; the last column is now. Each cell is the read in force at that close. A read that held across several closes is drawn as one wide cell.' |

-> verify: the 5.15 command prints `Test Files  1 passed (1)` and `Tests  21 passed (21)`.

**5.17 R.** The cards' texts and the BIAS card's view, red (K17, K32, K33). Added to
`features/intel/intelView.test.ts`, in three `describe` blocks. `c1000` is the cycle of `C1000`
from `cyclesOf`, and so on. A bias test calls `biasView` through one local helper that fills these
defaults and takes overrides: `cal: NY_CAL`, `nowS: NOW_S`, `frame: '30m'`, `runs: []`,
`selectedCloseS: null`, `generating: null`, `generatingSinceMs: null`, `busyFrame: null`,
`requestFailed: false`, `phase: 'open'`. `r(closeS, over)` below is a scheduled 30m run for that
close, `normalizeLeanRun(leanRun(closeS, '30m', closeS, over))`: its id is the close's own value,
so two runs never share one.

*The strip and the specialists' cards.*

| test | rows | the assertion |
|---|---|---|
| 'the strip shows the run in force on both clocks' | 1 | `stripModel({cycle: c1000, closeS: 1790949600, live: false})` equals `{cycT: '10:00 NY', cycS: '14:00Z · hourly run', viewing: 'VIEWING FRI 2 · 10:00 NY CLOSE'}` |
| 'a run still in force at a later close says so' | 1 | with `closeS: 1790951400`: `cycS === '14:00Z · hourly run · in force at 10:30'` |
| 'a half-hour run is named as one' | 1 | `c1030` at `closeS: 1790951400`: `cycT === '10:30 NY'` and `cycS === '14:30Z · half-hour run'` |
| 'the word follows the stored mode, not the minute' | 1 | a cycle `cycleRows('c-x', 1790951405)` (mode `live_bias`) at `closeS: 1790951400`: `cycS === '14:30Z · hourly run'` |
| 'an unknown mode shows the time alone' | 1 | `cycleRows('c-y', 1790949605, {mode: 'shadow_compare'})` at `closeS: 1790949600`: `cycS === '14:00Z'` |
| 'no run in force' | 1 | `stripModel({cycle: null, closeS: 1790953200, live: true})` equals `{cycT: '—', cycS: 'no specialist run in force', viewing: null}` |
| 'the viewing chip names the calendar day of the close' | 1 | `stripModel({cycle: null, closeS: 1790911800, live: false}).viewing === 'VIEWING THU 1 · 23:30 NY CLOSE'` |
| 'the fusion line reads the stored fields' | 1 | `fusionLine(c1000.fusion)` equals `{long: '3', short: '1', dominant: 'L', dimensions: '3 / 5', flow: 'COHERENT'}` |
| 'a score keeps one decimal only when it is not whole' | 1 | with `long_alignment_score: 2.5`: `long === '2.5'`; with `3.0`: `'3'` |
| 'a tie, none and a missing side read as no side, and a missing field draws a dash' | 1 | `dominant === '·'` for `TIE`, `NONE` and null; with `long_alignment_score: null`, `long === '—'`; with `flow_vote: null`, `flow === '—'`; with `dimensions_aligned: null`, `dimensions === '— / 5'` |
| 'the counted line leaves out flat cells, cells under the floor and cells with no verdict' | 1 | for five cells with the verdicts `REWARDED`, `FLAT`, `UNREWARDED` with `belowFloor: true`, null, and `DIVERGENT`: `deltaCount(cells) === 'counted 2 of 5 timeframes'` |
| 'the H12 sentence follows the 15m state' | 3 | `h12Sentence` for a 15m cell in state `BUYERS_IN_CONTROL` is `'H12 reads the 15m candle: BUYERS_IN_CONTROL refuses a SHORT. A LONG passes.'`; in `SELLERS_IN_CONTROL`, `'H12 reads the 15m candle: SELLERS_IN_CONTROL refuses a LONG. A SHORT passes.'`; in `SELLERS_LEAN`, `'H12 reads the 15m candle: SELLERS_LEAN refuses nothing. Both sides pass.'` |
| 'no 15m cell, no H12 sentence' | 1 | `h12Sentence` of cells with no `15m` entry, and of a `15m` entry whose state is null, is null |
| 'the vote line reads the 30m lean' | 3 | `candleVote` for a 30m cell with the lean `UP` is `'votes the 30m lean: ▲ up'`; `DOWN`, `'votes the 30m lean: ▼ down'`; `NONE`, `'votes the 30m lean: ○ none'` |
| 'no 30m cell, no vote line' | 1 | `candleVote` of cells with no `30m` entry, and of one whose lean is null, is null |

*The BIAS card, live and at a past close.*

| test | rows | the assertion |
|---|---|---|
| 'live shows the newest run of the frame, whatever started it' | 1 | with `r(1790951400)`, `r(1790953200)` and `onDemandRun(2, '30m', 1790953500, {permission: 'SHORT'})`: `shown.id === 2` and `status === 'as of 11:05 NY · on demand'` (the 11:00 close has its run, so nothing is stale) |
| 'a scheduled run names its close' | 1 | with `r(1790953200)`: `status === 'as of 11:02 NY · after the 11:00 close'` |
| 'a past close shows the scheduled run of that close, never a run on demand' | 1 | the runs of the first test and `selectedCloseS: 1790951400`: `shown.closeAt === 1790951400`, `status === 'as of 10:32 NY · return to live to generate'`, `next` is null, `canGenerate` is false and `live` is false |
| 'a past close with no run' | 1 | `runs: []`, `selectedCloseS: 1790951400`: `shown` is null and `status === 'return to live to generate'` |
| 'with no run to show, the card is told which words to draw' | 1 | `runs: []`: `empty === 'No 30m answer yet.'`; with `frame: '4h'`: `'No 4H answer yet.'`; with `selectedCloseS: 1790951400`: `'No stored answer for the 10:30 NY close.'`; with `frame: '4h'` and `selectedCloseS: 1790947800`: `'No stored answer for the 06:00 NY close.'`; and with `r(1790953200)`: `empty` is null |
| 'the 4H frame at a past close reads its own latest close' | 1 | `frame: '4h'`, a scheduled 4h run for 1790935200, `selectedCloseS: 1790947800`: `shown.closeAt === 1790935200` |
| 'each frame button carries its own answer' | 1 | with `r(1790953200, {permission: 'SHORT'})` and a 4h run for 1790949600 with `status: 'no_answer'`: `glyphs` equals `{'30m': '▼', '4h': null}` |
| 'the next run is told in minutes, then in hours' | 3 | `next` is `'next run 11:32 NY, in 15 min'` for the defaults; `'next run 14:02 NY, in 2 h 45 min'` for `frame: '4h'`; `'next run 18:32 NY, in 49 h 15 min'` for `nowS: 1790975820` |
| 'a close with no run after 450 seconds says so' | 1 | with `r(1790951400)`: at `nowS: 1790953650`, `status === 'as of 10:32 NY · after the 10:30 close · no answer yet for the 11:00 close'`; at `nowS: 1790953649`, `'as of 10:32 NY · after the 10:30 close'` |
| 'a run that did not finish still answers for its close' | 1 | with `r(1790953200, {status: 'failed'})` at `nowS: 1790953650`: `status === 'as of 11:02 NY · after the 11:00 close'` |
| 'with no run the line starts at its first part' | 1 | `runs: []`, `nowS: 1790953650`: `status === 'no answer yet for the 11:00 close'`; and with `phase: 'closed'`: `'no answer yet for the 11:00 close · market closed'` |
| 'a run on this frame counts its seconds' | 1 | `generating: '30m'`, `generatingSinceMs: (NOW_S - 7) * 1000`: `status === 'Reading the tape and asking the model… 7s'`, `buttonText === 'GENERATING…'`, `canGenerate` is false |
| 'a run on the other frame is named' | 1 | with `r(1790953200)` and `generating: '4h'`: `status === 'as of 11:02 NY · after the 11:00 close · a 4H run is in progress'`, `buttonText === 'GENERATE NOW'`, `canGenerate` is false; and with `generating: null`, `busyFrame: '30m'`: the line ends `' · a 30m run is in progress'` and `canGenerate` is false |
| 'a request that did not go through says so' | 1 | with `r(1790953200)` and `requestFailed: true`: `status === 'as of 11:02 NY · after the 11:00 close · the request did not go through'` and `canGenerate` is true |
| 'GENERATE NOW is off while the market is not open' | 4 | with `r(1790953200)`: `phase: 'closed'` ends the line with `' · market closed'` and `canGenerate` is false; `'break'` ends it with `' · scheduled break'`, false; null adds nothing, false; `'open'` adds nothing, true |

*The since line.* Each test sets `nowS: 1790949900` (10:05 New York), so the 10:00 close is the
latest one and its run is the one shown.

| test | rows | the assertion |
|---|---|---|
| 'a streak of two names its first run' | 1 | `r(1790947800)`, `r(1790949600)`: `since === 'Longs only for 2 closes, since 09:32 NY'` |
| 'a turn names the answer before it' | 1 | `r(1790944200)`, `r(1790946000)`, `r(1790947800)`, then `r(1790949600, {permission: 'SHORT'})`: `since === 'Turned from Longs only at 10:02 NY, after 3 closes long'` |
| 'a run with no answer neither extends nor breaks a streak' | 1 | `r(1790946000)`, `r(1790947800, {status: 'no_answer'})`, `r(1790949600)`: `since === 'Longs only for 2 closes, since 09:02 NY'` |
| 'a run on demand and the other frame do not count' | 1 | the first test's runs plus `onDemandRun(8, '30m', 1790948700, {permission: 'SHORT'})` and a scheduled 4h run for 1790949600 with `permission: 'SHORT'`: the same text as the first test |
| 'stand aside reads as aside' | 1 | `r(1790947800, {permission: 'NONE'})`, `r(1790949600, {permission: 'NONE'})`: `since === 'Stand aside for 2 closes, since 09:32 NY'`; and `r(1790946000, {permission: 'NONE'})`, `r(1790947800, {permission: 'NONE'})`, `r(1790949600)`: `'Turned from Stand aside at 10:02 NY, after 2 closes aside'` |
| 'a first run, and every past close, names the close' | 1 | `r(1790949600)` alone: `since === 'Run on the 10:00 NY close'`; the second test's runs with `selectedCloseS: 1790947800`: `'Run on the 09:30 NY close'` |
| 'no since line under a run on demand or a run with no answer' | 1 | with `onDemandRun(2, '30m', 1790949800)` as the newest run: `since` is null; with `r(1790949600, {status: 'no_answer'})` alone: null |

-> verify: the 5.15 command prints `46 failed` and `21 passed` (19, 20 and 7 by the three tables;
N54 and N56); the first new test fails with `stripModel is not a function`.

**5.18 G.** `features/intel/intelView.ts` gains these exports.

| name | the behaviour it must have |
|---|---|
| `stripModel({cycle, closeS, live})` | `cycT` is '{HH:MM} NY', the New York time of the cycle's `generatedAt`. `cycS` is '{HH:MM}Z' on UTC, then ' · hourly run' when the fusion row's `cycleMode` is `live_bias`, ' · half-hour run' when it is `half_hour`, and nothing for any other value or with no fusion row (M5); then ' · in force at {HH:MM}' when the cycle's New York HH:MM differs from that of `closeS`. With no cycle, `cycT` is `—` and `cycS` is W9's `no specialist run in force`. `viewing` is null when `live` is true, else 'VIEWING {DOW} {D} · {HH:MM} NY CLOSE' on the calendar day of `closeS` |
| `fusionLine(fusion)` | `long` and `short` are the two alignment scores, drawn with no decimals when whole and with one otherwise; `dominant` is `'L'`, `'S'` or `'·'`; `dimensions` is '{dimensionsAligned} / 5'; `flow` is the flow vote's `agreement`. A missing number or word draws `—` (K32) |
| `deltaCount(cells)` | 'counted {n} of {m} timeframes': `m` is the number of stored cells, and `n` counts the cells whose verdict isn't null, isn't `FLAT`, and that aren't below their floor |
| `h12Sentence(cells)` | the three sentences of the mockup (`:890`) on the `15m` cell's state: `BUYERS_IN_CONTROL` refuses a SHORT, `SELLERS_IN_CONTROL` refuses a LONG, any other state refuses nothing. Null with no `15m` cell or no state |
| `candleVote(cells)` | 'votes the 30m lean: ' and then `▲ up`, `▼ down` or `○ none`, by the `30m` cell's stored `lean`. Null with no `30m` cell or no lean |
| `FAMILY` | the fact family of each specialist key: `svi` and `cumulative_delta` are `F`, `liquidity` is `B`, `large_trades` is `P`, `candles` is `C`, and `options` has none |
| `biasView(input)` | returns `{live, shown, glyphs, status, next, since, empty, canGenerate, buttonText}`, as the next rows say. `input` is the helper's eleven fields |
| `empty` | null when `shown` isn't null. Otherwise the words the card draws in place of the verdict: live, W1 for the frame; at a past close, W12 with the HH:MM of `latestFrameClose(cal, frame, selectedCloseS)`, or W1 when there is no such close |
| `live`, `shown` | `live` is true when `selectedCloseS` is null. Live, `shown` is the frame's run with the greatest `generatedAt`, whatever its trigger and status (K17). At a past close it is `biasRunAt` at that close |
| `glyphs` | for each of the two frames, by the same rule as `shown`: `▲`, `▼` or `○` by the permission of an answered run, and null for anything else (M11) |
| `status`, at a past close | 'as of {HH:MM} NY · return to live to generate', the time being the run's `asOf`; with no run, 'return to live to generate' |
| `status`, live | when `generating` is this frame: 'Reading the tape and asking the model… {n}s', where `n` is the whole seconds from `generatingSinceMs` to `nowS`, never below 0. Otherwise a base and then suffixes. The base is 'as of {HH:MM} NY · on demand' for a run on demand, 'as of {HH:MM} NY · after the {HH:MM} close' for a scheduled one (its `asOf`, then its `closeAt`), and nothing with no run. The suffixes, in this order: W2 with the frame's latest close, when `nowS` is at or past that close plus 450 s and no scheduled run of the frame is stored for it; ' · a {frame} run is in progress', for `generating` when it is the other frame, else for `busyFrame` when it is set; W11 when `requestFailed`; W8 by `phase`. A line with no base starts at its first suffix without the leading ' · ' |
| `next` | null at a past close, and null when `nextRunAt` is null. Otherwise 'next run {HH:MM} NY, in {m} min' when the run is under 60 minutes away, and 'next run {HH:MM} NY, in {h} h {m} min' from 60 minutes on; the minutes are floored (M14) |
| `since` | null unless `shown` is an answered scheduled run. At a past close: 'Run on the {HH:MM} NY close', on its `closeAt`. Live, over the frame's answered scheduled runs up to `shown`, in close order (a run that isn't answered, a run on demand and the other frame's runs are skipped): when the last two or more carry the same permission, '{Head} for {k} closes, since {HH:MM} NY', on the `asOf` of the first run of that streak; when `shown` differs from the run before it, 'Turned from {Head} at {HH:MM} NY, after {j} closes {long, short or aside}', where the head, `j` and the word describe the streak that ended, and the time is `shown`'s `asOf`; with no run before it, 'Run on the {HH:MM} NY close' (K33). `{Head}` is `Longs only`, `Shorts only` or `Stand aside` |
| `canGenerate`, `buttonText` | `canGenerate` is true only when live, `phase` is `'open'`, and `generating` and `busyFrame` are both null (M13). `buttonText` is `GENERATING…` when `generating` is this frame, else `GENERATE NOW` |

-> verify: the 5.15 command prints `Test Files  1 passed (1)` and `Tests  67 passed (67)`.

**Caller's gates between the two dispatches of phase 5:** in `frontend/`, after the guard, `npx
tsc -b`, then `npx vitest run src/features/intel src/services` with no failure.

**The second dispatch: the hooks, then the components.** What steps 5.19 to 5.32 share:

- **The test double** is `createFakeDataSource()` from `test/shellHarness.tsx` (N54), the real
  hooks and the real pure modules of steps 5.1 to 5.18 on top of it. Nothing is mocked. A hook
  test renders with `renderHook(..., {wrapper: wrapper(ds)})` and waits with `waitFor`. A
  component test renders with `render`; `CadenceSeg`'s renders with `renderShell`, because it
  needs the toast.
- **Test support.** New file `features/intel/testSupport.tsx`, created in step 5.19. It exports
  four functions and no component: `wrapper(ds)` returns a component that provides
  `DataSourceContext` (`app/dataSourceContext.ts:5`) with `ds`; `startDisconnected(ds)` replaces
  the fake's `connectionState` with one that answers `{state: 'connecting', since: 0, topics: [],
  lastError: null}`; `connect(product)` sets that product's snapshot in `useConnectionStore` to
  `{state: 'connected', since: 0, topics: [], lastError: null}`; `dropAndReconnect(product)` sets
  it to `connecting` and then to `connected`. A test calls the last two inside `act`.
  `testFixtures.ts` gains `serve(rows, pageSize?)` in step 5.19: a reply function for
  `setHistoryReply` that returns `{instrument: '', rows}`, holding the rows whose `generated_at`
  is under `params.before` and at or over `params.since`, oldest first, and only the newest
  `pageSize` of them when a size is given.
- **Each hook test file** resets the connection store in an `afterEach`
  (`useConnectionStore.getState().reset()`), and `useCycleWindow.test.tsx` also clears the
  specialist cache in a `beforeEach` (`useSpecialistCache.getState().clear()`), because the shared
  test setup doesn't know that cache (N54).
- **The clock.** A hook takes `nowMs: () => number` as its last argument, `Date.now` by default.
  A test file passes one module-level `clock` that returns `NOW_S * 1000`.
- **A read, not a request.** The pager always asks for one more page after a page that held rows
  (N55). So a test never asserts a total number of requests. `reads(ds, domain)`, a local function
  of a hook test file, counts the `get_history` requests of that domain whose `params.before` is
  1790954520 (`NOW_S + 300`): one for each read. The five-page tests are the exception, and they
  say so.
- **An event** is sent with `ds.emit('gc', name, payload)` inside `act`. An `OUTLOOK` payload is
  `{eventType: 'OUTLOOK', ts: NOW_S, id: 2, frame: '30m', trigger: 'scheduled', status:
  'answered'}` with the fields that a row names replaced; a `SPECIALIST_CYCLE` payload is
  `{eventType: 'SPECIALIST_CYCLE', ts: NOW_S, cycleId: 'c-1100', cycleMode: 'live_bias'}`.
- **A test that asserts that nothing happened** first lets the pending promises settle (an empty
  asynchronous `act`), and its row names the test that is its control.
- **The calendar's identity.** A hook starts its read again when the calendar object that it is
  given changes. Each HELLO gives a product a new facts object (N56), so the page hands both
  hooks one calendar value whose identity holds while its content does. That is phase 6's step
  and phase 6's test; a hook test passes the constant `NY_CAL`.
- **Class names** are the mockup's own with the prefix `itl-` (`.verdict` becomes `itl-verdict`),
  so that phase 6 carries the mockup's rules over by name (K36).
- **A parked reply** is a reply function that returns a promise which the test settles later; a
  **rejected reply** returns `Promise.reject(Object.assign(new Error('boom'), {name:
  'RpcTimeoutError', code: 'timeout', reqId: 'r-9'}))`. A test with a rejected reply spies on
  `console.error` with an empty implementation, as the old hook's tests do.

**5.19 R.** The cycles of the grid's window, red (K29). New files
`features/intel/specialists/useCycleWindow.test.tsx` and `features/intel/testSupport.tsx`;
`testFixtures.ts` gains `serve`. Unless a row says otherwise, `specialist_findings` replies
`serve([...C1000.findings, ...C1100.findings])`, `fusion_panels` replies `serve([C1000.fusion,
C1100.fusion])`, and the hook is rendered as `useCycleWindow('gc', NY_CAL, clock)`.

| test | the assertion |
|---|---|
| 'the first page of each domain asks for the whole window' | once the status is `done`: the first `get_history` request for `specialist_findings` has the params `{domain: 'specialist_findings', before: 1790954520, since: 1790613900, limit: 1000}`; the first for `fusion_panels` has the same with its own domain; the findings request comes first; and no `get_history` request names any other domain |
| 'the rows become cycles, oldest first' | `cycles.map((c) => c.cycleId)` equals `['c-1000', 'c-1100']`, each cycle has six findings and a fusion row, `truncated` is false and `status` is `'done'` |
| 'an older page is read until the window is covered' | with `specialist_findings` replying `serve(the same twelve rows, 7)`: the `c-1000` cycle has six findings (the first page holds one of them, N55) |
| 'the read stops at five pages and says so' | with `specialist_findings` answering every request with one `findingRow('c-p', params.before - 3600, 'svi')`: `truncated` is true, and the requests for that domain number exactly five |
| 'a SPECIALIST_CYCLE event brings the new cycle in' | the replies start with the `C1000` rows alone; once `done`, the replies become the default ones and the event is sent: straight after the event `status` is still `'done'`, and then the ids become `['c-1000', 'c-1100']` |
| 'an OUTLOOK event starts no read' | once `done`, an `OUTLOOK` event is sent: `reads(ds, 'specialist_findings')` stays 1 (control: the test above) |
| 'nothing is read until the product is connected' | after `startDisconnected(ds)` and the render: no request at all and `status` is `'idle'`; after `connect('gc')` the two cycles arrive |
| 'a reconnect reads again' | the replies start with the `C1000` rows alone; once `done`, the replies become the default ones and `dropAndReconnect('gc')` runs: the ids become `['c-1000', 'c-1100']` |
| 'with no calendar nothing is read' | rendered with `null` for the calendar: `ds.requests` stays empty and `status` is `'idle'` (control: the second test) |
| 'a first read that fails shows the error state' | with a rejected reply for `specialist_findings`: `status` becomes `'error'`, `cycles` is empty, and `console.error` was called with `'[specialists] query failed'` and an object that contains `{product: 'gc', name: 'RpcTimeoutError', code: 'timeout', reqId: 'r-9'}` |
| 'a later read that fails keeps the cycles' | once `done` with two cycles, the findings reply becomes a rejected one and a `SPECIALIST_CYCLE` event is sent: after `console.error` has been called, `status` is `'done'` and the two cycles are still returned |
| 'a return to the page shows the cached cycles at once' | the hook is rendered until `done` and unmounted; both replies become parked ones; a second render of the hook on the same `ds` returns `status: 'done'` and the two cycles from its first render on |
| 'another product starts empty' | after `gc` is `done`, both replies become parked ones and the hook is rendered for `'es'`: its `cycles` is empty and its `status` isn't `'done'` |
| 'events that land during a read give one more read, not one each' | the first findings reply is parked; three `SPECIALIST_CYCLE` events are sent; the reply is released: `reads(ds, 'fusion_panels')` becomes 2, and after the promises settle `reads(ds, 'specialist_findings')` is 2 |

-> verify: `cd frontend; npx vitest run src/features/intel/specialists/useCycleWindow.test.tsx`
prints `Test Files  1 failed (1)` with vite's unresolved-import error for `./useCycleWindow`, and
runs no test.

**5.20 G.** New file `features/intel/specialists/useCycleWindow.ts`, on the model of the old hook
(`useSpecialistCycles.ts:136-238`, N54), which this step doesn't touch.

| what | the behaviour it must have |
|---|---|
| `useCycleWindow(product, cal, nowMs = Date.now)` | returns the cache's `SpecialistCyclesResult` (`cycles`, `status`, `truncated`): the entry of `useSpecialistCache` under the key `{product}|WINDOW`, or the idle result when there is none. With a null calendar it reads nothing |
| one read | at its start `nowS` is the floor of `nowMs() / 1000`, `since` is `windowStart(cal, nowS)` and `before` is `nowS + 300`. It calls `pageRange` for `specialist_findings` and then for `fusion_panels`, one after the other, and stores `buildCycles(findings through normalizeFinding, fusions through normalizeFusion, [])` with `truncated` true when either domain was cut short. No other domain is read, and no cycle is left out for its mode |
| when it reads | a hard read at each connect, through `onEachConnect`; a soft read at each `SPECIALIST_CYCLE` event, through `ds.subscribe`. Nothing else starts one |
| the loading state | shown only by a hard read that finds no `done` entry in the cache. A soft read, and a hard read over a `done` entry, replace the cycles when they finish and show nothing before |
| one read at a time | a read asked for while one is in flight isn't started; when the one in flight ends, one soft read follows, however many were asked for |
| a failure | logs `console.error('[specialists] query failed', {product, soft, name, message, reqId, code})`. The error state is stored only when the cache holds no `done` entry; otherwise the entry is kept as it is |
| unmount | the subscriptions are dropped, and a read that is still in flight stores nothing |

-> verify: the 5.19 command prints `Test Files  1 passed (1)` and `Tests  14 passed (14)`.
Mutation, run after this step's commit, because phase 6 deletes the old tests of `pageRange`: in
`features/intel/specialists/pageRange.ts`, make the loop stop after its first page. 'an older page
is read until the window is covered' must fail, with one finding in the `c-1000` cycle where six
are expected. Undo with `git checkout -- frontend/src/features/intel/specialists/pageRange.ts` and
run the command again for 14 passed.

**5.21 R.** The stored bias runs and a run on demand, red (K17, K18, K19). New file
`features/intel/outlook/useOutlook.test.tsx`, in two `describe` blocks. Unless a row says
otherwise, `outlook_runs` replies `serve([leanRun(1, '30m', 1790951400), leanRun(2, '30m',
1790953200)])`, `generate_outlook` replies `{accepted: true, running_frame: null}`, and the hook
is rendered as `useOutlook('gc', NY_CAL, clock)`.

*`useOutlook`: the list and the request.*

| test | rows | the assertion |
|---|---|---|
| 'the list is read over the grid's window' | 1 | once `done`: the first `get_history` request has the params `{domain: 'outlook_runs', before: 1790954520, since: 1790613900, limit: 1000}`; `runs.map((r) => r.id)` equals `[1, 2]`; `truncated` is false |
| 'a row the page cannot place is left out' | 1 | with a third row `leanRun(3, '30m', 1790949600, {frame: '1h'})`: the ids equal `[1, 2]` |
| 'the read stops at five pages and says so' | 1 | with the domain answering every request with one `leanRun(n, '30m', params.before - 3600)`, `n` counting up from 1: `truncated` is true, and the requests for the domain number exactly five |
| 'an OUTLOOK event re-reads the list' | 1 | the reply starts with run 1 alone; once `done`, the reply becomes the default one and an `OUTLOOK` event is sent: the ids become `[1, 2]` |
| 'a SPECIALIST_CYCLE event starts no bias read' | 1 | once `done`, the event is sent: `reads(ds, 'outlook_runs')` stays 1 (control: the test above) |
| 'nothing is read until the product is connected' | 1 | after `startDisconnected(ds)`: no request and `status` is `'idle'`; after `connect('gc')` the ids are `[1, 2]` |
| 'with no calendar nothing is read' | 1 | rendered with `null`: `ds.requests` stays empty, `status` is `'idle'` and `runs` is empty |
| 'a first load that fails shows an error' | 1 | with a rejected reply: `status` becomes `'error'`, and `console.error` was called with `'[outlook] query failed'` and an object that contains `{product: 'gc', name: 'RpcTimeoutError', code: 'timeout', reqId: 'r-9'}` |
| 'a failed re-read keeps the runs' | 1 | once `done`, the reply becomes a rejected one and an `OUTLOOK` event is sent: after `console.error` has been called, `status` is `'done'` and the ids are still `[1, 2]` |
| 'generate marks the frame at the click and sends the request' | 1 | `generate('4h')` inside `act`: `generating === '4h'` and `generatingSinceMs === 1790954220000`; `ds.requests` holds `{product: 'gc', action: 'generate_outlook', params: {frame: '4h'}}`; and after the accepted reply has settled, `generating` is still `'4h'` |
| 'the run's own event ends the wait' | 1 | after an accepted `generate('4h')`, an `OUTLOOK` event with `trigger: 'on_demand'` and `frame: '4h'`: `generating` and `generatingSinceMs` become null |
| 'a scheduled run's event does not end the wait' | 1 | after an accepted `generate('4h')`, an `OUTLOOK` event with `trigger: 'scheduled'`: once `reads(ds, 'outlook_runs')` is 2, `generating` is still `'4h'` |
| 'a refusal names the frame in flight' | 1 | with the reply `{accepted: false, running_frame: '30m'}`: `generating` becomes null, `busyFrame` is `'30m'` and `requestFailed` is false |
| 'a refusal that names no frame reads as a request that did not go through' | 2 | for the replies `{accepted: false, running_frame: null}` and `{}`: `generating` becomes null, `busyFrame` is null and `requestFailed` is true |
| 'a rejected request reads the same way' | 1 | with a rejected reply for `generate_outlook`: `generating` becomes null and `requestFailed` is true |
| 'the next event clears a busy frame' | 1 | after the refusal that names `'30m'`, an `OUTLOOK` event: `busyFrame` becomes null |
| 'the next event clears a failed request' | 1 | after a rejected request, an `OUTLOOK` event: `requestFailed` becomes false |
| 'a new request clears a failed request at the click' | 1 | after a rejected request, the reply becomes a parked one and `generate('30m')` runs inside `act`: `requestFailed` is false and `generating` is `'30m'` |
| 'a second generate while one waits sends nothing' | 1 | with a parked reply, `generate('4h')` and then `generate('30m')`: one `generate_outlook` request in `ds.requests`, and `generating` is `'4h'` |
| 'a reconnect re-reads the list and ends the wait' | 1 | after an accepted `generate('4h')`, `dropAndReconnect('gc')`: `reads(ds, 'outlook_runs')` becomes 2 and `generating` becomes null |

*`useOutlookRun`: one full run by id.* Unless a row says otherwise, `get_outlook_run` replies
through a function that returns `{run: fullRun(params.id, '30m', 1790949600)}`, and the hook is
rendered as `useOutlookRun('gc', id)` with `id` as a render prop.

| test | rows | the assertion |
|---|---|---|
| 'fetches the full run by id' | 1 | with id 7: `status` becomes `'done'`, `run.id === 7`, `run.answer.summary === 'Buyers hold the 30m.'`, and `ds.requests` holds `{product: 'gc', action: 'get_outlook_run', params: {id: 7}}` |
| 'asks once for a run it already holds' | 1 | the id goes 7, 8, and back to 7, each waited to `done`: the `get_outlook_run` requests with `id: 7` number one |
| 'a new id never shows the run of the id before' | 1 | the hook's callback records, at every render, the id asked for and the id of the run returned; the id goes from 7 (waited to `done`) to 8 with a parked reply: no record pairs 8 with 7, and the last one has a null run and `status: 'loading'` |
| 'a reply with no usable run reads as an error' | 2 | for the replies `{run: null}` and `{run: {id: 'x'}}`: `status` becomes `'error'` and `run` is null |
| 'a rejected fetch shows an error' | 1 | with a rejected reply: `status` becomes `'error'` and `run` is null |
| 'no id, no request' | 1 | with a null id: `status` is `'idle'`, `run` is null and `ds.requests` stays empty |

-> verify: `cd frontend; npx vitest run src/features/intel/outlook/useOutlook.test.tsx` prints
`Test Files  1 failed (1)` with vite's unresolved-import error for `./useOutlook`, and runs no
test.

**5.22 G.** New file `features/intel/outlook/useOutlook.ts` with the two hooks.

| what | the behaviour it must have |
|---|---|
| `useOutlook(product, cal, nowMs = Date.now)` | returns `{runs, status, truncated, generating, generatingSinceMs, busyFrame, requestFailed, generate}`. `runs` is a list of `OutlookRunLean`, oldest first by `generatedAt`; `status` is `idle`, `loading`, `done` or `error`. With a null calendar it reads nothing |
| one read of the list | `nowS`, `since` and `before` as in step 5.20; one `pageRange` over `outlook_runs`; each row through `normalizeLeanRun`, and a null result is dropped |
| when it reads | a hard read at each connect, through `onEachConnect`; a soft read at each `OUTLOOK` event. One read at a time with one soft read after it, as in step 5.20 |
| loading and failure | the loading state shows only while there is no list to keep. A failure logs `console.error('[outlook] query failed', {product, soft, name, message, reqId, code})` and shows the error state only when there is no list to keep |
| where the list lives | in the hook's own state. It isn't cached across a remount (K48) |
| `generate(frame)` | does nothing while `generating` isn't null. Otherwise, at the call: `generating` is the frame, `generatingSinceMs` is `nowMs()`, `busyFrame` is null and `requestFailed` is false; then it sends `generate_outlook {frame}` |
| the reply to `generate_outlook` | `accepted: true` changes nothing: the wait goes on until the event. `accepted: false` with a `running_frame` of `30m` or `4h` ends the wait and sets `busyFrame` to that frame. Any other reply, and a rejected request, ends the wait and sets `requestFailed` (K48) |
| an `OUTLOOK` event | clears `busyFrame` and `requestFailed`; when its `trigger` is `on_demand` it also ends the wait; then the soft read. A scheduled run's event never ends the wait |
| a reconnect | ends the wait and clears `busyFrame`, then the hard read |
| `useOutlookRun(product, id)` | returns `{run, status}`, `run` an `OutlookRun` or null. With a null id: `idle` and no request. Otherwise it sends `get_outlook_run {id}` through `onEachConnect` and puts the reply's `run` through `normalizeRun`. `done` always carries a run: a reply whose run is null or doesn't normalize is `error`, and so is a rejected request, which also logs `console.error('[outlook] run fetch failed', {product, id, name, message, reqId, code})` |
| a run already fetched | is kept by its id for the life of the hook and returned without a request, because a stored run is written once (K14). The run returned always has the id asked for: from the first render with a new id, the hook returns the kept run of that id, or null with `loading` |

-> verify: the 5.21 command prints `Test Files  1 passed (1)` and `Tests  28 passed (28)`.

**5.23 R.** The cadence switch, red (K24, M1, W13). New file
`features/intel/specialists/CadenceSeg.test.tsx`. Each test renders `<CadenceSeg product="gc" />`
through `renderShell` with a fake data source. Unless a row says otherwise,
`get_specialist_cadence` replies `{cadence: 'hour'}` and `set_specialist_cadence` replies through
a function that returns `{cadence: params.cadence}`. The two options are the buttons named `ON THE
HOUR` and `EVERY 30m CLOSE` inside the group named "Specialist run cadence".

| test | the assertion |
|---|---|
| 'shows the saved cadence' | with the reply `{cadence: 'half'}`: `EVERY 30m CLOSE` becomes pressed (`aria-pressed="true"`) and `ON THE HOUR` isn't |
| 'both options are off until the cadence is known' | with a parked reply: both buttons are disabled and neither is pressed |
| 'a malformed reply leaves the switch off' | with the reply `{cadence: 'daily'}`: after the promises settle both buttons are disabled and neither is pressed (control: the first test) |
| 'a click saves and shows the new cadence' | once `ON THE HOUR` is pressed, a click on `EVERY 30m CLOSE`: it becomes pressed, and `ds.requests` holds `{product: 'gc', action: 'set_specialist_cadence', params: {cadence: 'half'}}` |
| 'both options are off while a save is in flight' | with a parked reply for the save, after the click: both buttons are disabled and `ON THE HOUR` is still the pressed one |
| 'a save that fails leaves the switch and says so' | with a rejected reply for the save, after the click: the text `Specialist cadence not changed.` appears, `ON THE HOUR` is still pressed, and both buttons are enabled again |
| 'a click on the pressed option sends nothing' | a click on `ON THE HOUR`: no `set_specialist_cadence` request (control: the click test) |
| 'a SPECIALIST_CYCLE event reads the cadence again' | once `ON THE HOUR` is pressed, the read's reply becomes `{cadence: 'half'}` and the event is sent: `EVERY 30m CLOSE` becomes pressed |

-> verify: `cd frontend; npx vitest run src/features/intel/specialists/CadenceSeg.test.tsx`
prints `Test Files  1 failed (1)` with vite's unresolved-import error for `./CadenceSeg`, and runs
no test.

**5.24 G.** New files `features/intel/specialists/useCadence.ts` and
`features/intel/specialists/CadenceSeg.tsx`. The hook has no test file of its own: the component's
tests are its seam.

| what | the behaviour it must have |
|---|---|
| `useCadence(product)` | returns `{cadence, saving, save}`. `cadence` is `'hour'`, `'half'` or null; it is null until a reply carries one of the two words, and a reply that carries neither leaves it as it was |
| when it reads | `get_specialist_cadence {}` at each connect, through `onEachConnect`, and at each `SPECIALIST_CYCLE` event, which is how a change made on another screen arrives |
| `save(next)` | sends `set_specialist_cadence {cadence: next}` with `saving` true until it settles. It resolves true and sets `cadence` when the reply carries one of the two words; it resolves false and leaves `cadence` when the reply carries neither or the request is rejected. The switch never shows a cadence that the backend hasn't confirmed |
| `CadenceSeg({product})` | draws the existing `Seg` with the label "Specialist run cadence" and the options `ON THE HOUR` (`hour`) and `EVERY 30m CLOSE` (`half`), in that order; its value is `cadence`. Both options are disabled while `cadence` is null or `saving` is true. A click on the option that isn't pressed calls `save`, and a false result shows W13 through `useToast()`. It is the one component of the page that reads the data source |

-> verify: the 5.23 command prints `Test Files  1 passed (1)` and `Tests  8 passed (8)`.

**5.25 R.** The four top-row cards and the FUSION line, red (K32, K47, M6, M16, W9). New files
`features/intel/specialists/SpecialistCard.test.tsx` and
`features/intel/specialists/FusionLine.test.tsx`. `testFixtures.ts` gains `finding(key, over?)`:
the `SpecialistFinding` that `normalizeFinding` gives for `findingRow('c-1100', 1790953205, key,
over)` once the row has gone through `normalizeHistoryRows(..., 'generated_at')`. A card is found
as the region named by its key, and the line as the region named "Fusion".

*`SpecialistCard`*, rendered with `specialistKey: 'svi'`, `decimals: 1` and `hl: false` unless a
row says otherwise.

| test | rows | the assertion |
|---|---|---|
| 'draws the key, the state, the vote and the sentence' | 1 | with `finding('svi', {bias: 'LONG', state: 'BUYERS_IN_CONTROL', one_line: 'buyers lift the offer'})`: the card's text contains `svi`, `BUYERS_IN_CONTROL`, `▲ LONG` and 'buyers lift the offer' |
| 'the vote chip follows the bias, and a deferred finding reads DEFER' | 4 | `bias: 'LONG'` draws `▲ LONG`; `'SHORT'` draws `▼ SHORT`; `'NEUTRAL'` draws `· NEUTRAL`; and `{degraded: true, bias: 'NEUTRAL', state: 'DEFER', one_line: 'No read this cycle (options_stale).'}` draws `DEFER` with that state and that sentence, and no `NEUTRAL` |
| 'a card with no stored finding draws no reading and no vote' | 1 | with `specialistKey: 'options'` and a null finding: the card's text contains `options` and `no reading`, and none of `DEFER`, `NEUTRAL`, `LONG`, `SHORT` |
| 'a level is drawn in the product's decimals with its role' | 2 | with `{primary_level: 4298.5, primary_level_role: 'support'}`: at `decimals: 1` the card contains '4298.5 support'; at `decimals: 2`, '4298.50 support' |
| 'no level, no level chip' | 1 | with `{primary_level: null, primary_level_role: 'support'}`: the card's text doesn't contain `support` (control: the test above) |
| 'a highlighted card carries the highlight class' | 1 | with `hl: true` the region has the class `itl-hl`; with `hl: false` it doesn't |

*`FusionLine`*, rendered with `fusion` the fusion row of `cyclesOf(C1000)[0]` and `model:
'mech-dimensions-v1'` unless a row says otherwise.

| test | rows | the assertion |
|---|---|---|
| 'draws the five stored fields in the mockup's order' | 1 | the heading `Fusion` is drawn, and the region's text contains 'long 3 · short 1 · dominant ▲ LONG · dimensions 3 / 5 · flow COHERENT' |
| 'a short side, and no side' | 2 | with `dominant_side: 'SHORT'` the text contains 'dominant ▼ SHORT'; with `'NONE'`, 'dominant NONE' |
| 'the chip names the engine that the run stored' | 1 | the text `mech-dimensions-v1` is drawn; with `model: null` and the same fusion row, the region's text ends at `COHERENT` |
| 'with no fusion row the line says so and keeps its head' | 1 | with `fusion: null`: the heading `Fusion` and the text `no fused panel for this cycle` are drawn, and the region's text doesn't contain `dominant` |

-> verify: `cd frontend; npx vitest run src/features/intel/specialists/SpecialistCard.test.tsx
src/features/intel/specialists/FusionLine.test.tsx` prints `Test Files  2 failed (2)`, each with
vite's unresolved-import error for its own module, and runs no test.

**5.26 G.** New files `features/intel/specialists/SpecialistCard.tsx` and
`features/intel/specialists/FusionLine.tsx`.

| what | the behaviour it must have |
|---|---|
| `SpecialistCard({specialistKey, finding, decimals, hl})` | a `section` whose accessible name is the key. It draws the key. With a null finding it draws W9's `no reading` after the key and nothing else (M16). Otherwise: the stored state, or `—` when there is none; the vote chip; the stored sentence when there is one; and, when `primaryLevel` isn't null, a level chip that reads `fmtPrice(primaryLevel, decimals)` and then a space and the role when there is one. `hl` adds the class `itl-hl`. It draws no confidence, no latency and no `from cache` chip (M3) |
| the state's text | is the stored text unchanged. It may break after an underscore, as the mockup's does (`:465`); the break adds no character |
| `VoteChip({vote})`, exported from `SpecialistCard.tsx` | the mockup's `CHIP` (`:763`) on `voteOf`'s letter: `L` draws `▲ LONG`, `S` draws `▼ SHORT`, `·` draws `· NEUTRAL`, and `D` draws `DEFER`. The delta card, the candles card and the FUSION line reuse it |
| `FusionLine({fusion, model})` | a `section` named "Fusion" with the heading `Fusion`. With a null `fusion` it draws W9's `no fused panel for this cycle` in place of the line. Otherwise, from `fusionLine(fusion)`: 'long {long} · short {short} · dominant {chip} · dimensions {dimensions} · flow {flow}', where the chip is `VoteChip` for `L` and `S` and the text `NONE` for `·` (`:928`). After the line, a chip with `model` when it isn't null (K47) |

Decoration, with no test (amended 2026-10-05T14:44Z, N57 correction 1): for no dominant side the
FUSION line draws `NONE` inside a plain chip, the element that `VoteChip` draws but with no
side's class (the mockup, `:928`), not as bare text. Step 5.25's 'dominant NONE' still holds.

-> verify: the 5.25 command prints `Test Files  2 passed (2)` and `Tests  15 passed (15)`.

**5.27 R.** The delta card and the candles card, red (K22, K47, M2, W10). New files
`features/intel/specialists/DeltaCard.test.tsx` and
`features/intel/specialists/CandlesCard.test.tsx`. Each card is the region named by its key, and
each timeframe cell is a list item named by its timeframe.

*`DeltaCard`*, rendered with `hl: false` and, unless a row says otherwise, `finding('cumulative_delta',
{bias: 'LONG', state: 'REWARDED', one_line: 'delta paid', cells})`, where `cells` is
`{timeframes: [{tf: '5m', delta: 1250, points: 6, verdict: 'REWARDED', below_floor: false}, {tf:
'10m', delta: -40, points: -0.3, verdict: 'UNREWARDED', below_floor: true}, {tf: '15m', delta: 0,
points: 0, verdict: 'FLAT', below_floor: false}, {tf: '30m', delta: 300, points: -2, verdict:
'DIVERGENT', below_floor: false}, {tf: '1h', delta: null, points: null, verdict: null,
below_floor: false}], session_delta: 2100}`.

| test | rows | the assertion |
|---|---|---|
| 'draws the key, the state, the vote, the counted line and the sentence' | 1 | the card's text contains `cumulative_delta`, `REWARDED`, `▲ LONG`, 'counted 2 of 5 timeframes' and 'delta paid' |
| 'a cell shows the delta, the price change and the reward check' | 1 | the `5m` cell contains '+1,250', '+6.0 pts' and '✓ REWARDED' |
| 'a negative delta, a flat cell and a divergent one' | 3 | the `10m` cell contains '−40', '−0.3 pts' and '~ UNREWARDED'; the `15m` cell contains '+0', '+0.0 pts' and `·`, and not the word `FLAT`; the `30m` cell contains '+300', '−2.0 pts' and '✗ DIVERGENT' |
| 'a cell with no stored values draws dashes and no unit' | 1 | the `1h` cell's text holds `—` three times and doesn't contain `pts` |
| 'a cell that the card does not count is dim' | 1 | the `10m`, `15m` and `1h` cells have the class `itl-low`; the `5m` and `30m` cells don't |
| 'the session cell shows the session delta and is not scored' | 1 | the `session` cell contains '+2,100' and 'not scored', and doesn't contain `pts` (M2) |
| 'a run that stored no cells says so' | 1 | with `cells: null`: the card contains 'No timeframe cells for this run.', `REWARDED` and 'delta paid', and doesn't contain `counted`; no list item is drawn |
| 'a card with no stored finding draws no reading' | 1 | with a null finding: the card contains `cumulative_delta` and `no reading`, and none of `counted`, `per timeframe` |
| 'the fine line explains a cell' | 1 | the card contains "per timeframe: the delta, the price change over the same window, then the reward check: ✓ rewarded · ~ unrewarded · ✗ divergent. A dim cell is under its delta floor: it keeps its word and the card doesn't count it." |

*`CandlesCard`*, rendered with `hl: false` and, unless a row says otherwise, `finding('candles',
{bias: 'SHORT', state: 'SELLERS_IN_CONTROL', cells})`, where `cells` is `{timeframes: [{tf:
'15m', state: 'SELLERS_LEAN', flow: 'FLOW_FLAT', lean: 'NONE'}, {tf: '30m', state:
'SELLERS_IN_CONTROL', flow: 'FLOW_WITH', lean: 'DOWN'}, {tf: '1h', state: 'BUYERS_IN_CONTROL',
flow: 'FLOW_AGAINST', lean: 'UP'}, {tf: '4h', state: 'BALANCED', flow: null, lean: null}, {tf:
'daily', state: null, flow: 'FLOW_FLAT', lean: 'NONE'}]}`.

| test | rows | the assertion |
|---|---|---|
| 'draws the key, the state, the vote and the vote line' | 1 | the card's text contains `candles`, `SELLERS_IN_CONTROL`, `▼ SHORT` and 'votes the 30m lean: ▼ down' |
| 'a cell shows the candle state, then the flow and the lean' | 3 | the `15m` cell contains `SELLERS_LEAN` and '· flat · ○ none'; the `30m` cell, `SELLERS_IN_CONTROL` and '◆ with · ▼ down'; the `1h` cell, `BUYERS_IN_CONTROL` and '◇ against · ▲ up' |
| 'the cells are named in the stored order, daily as 1d, with their tags' | 1 | the list items' names equal `['15m', '30m', '1h', '4h', '1d']`; the `15m` cell contains `H12`; the `30m` and `4h` cells contain `STATE`; the `1h` and `1d` cells contain neither |
| 'a missing word draws a dash' | 1 | the `4h` cell contains `BALANCED` and '— · —'; the `1d` cell contains `—` and '· flat · ○ none' |
| 'the H12 sentence follows the 15m cell' | 1 | the card contains 'H12 reads the 15m candle: SELLERS_LEAN refuses nothing. Both sides pass.' |
| 'a run that stored no cells says so' | 1 | with `cells: null`: the card contains 'No timeframe cells for this run.' and `SELLERS_IN_CONTROL`, and none of `votes the 30m lean`, `H12 reads`; no list item is drawn |
| 'a card with no stored finding draws no reading' | 1 | with a null finding: the card contains `candles` and `no reading`, and doesn't contain `candle state, then flow` |
| 'the fine line explains a cell' | 1 | the card contains "candle state, then flow: ◆ with · ◇ against · · flat, then lean: ▲ up · ▼ down · ○ none" |

-> verify: `cd frontend; npx vitest run src/features/intel/specialists/DeltaCard.test.tsx
src/features/intel/specialists/CandlesCard.test.tsx` prints `Test Files  2 failed (2)`, each with
vite's unresolved-import error for its own module, and runs no test.

**5.28 G.** New files `features/intel/specialists/DeltaCard.tsx` and
`features/intel/specialists/CandlesCard.tsx`. Each takes `{finding, hl}`, is a `section` named by
its key, adds `itl-hl` when `hl` is true, and with a null finding draws its key and W9's `no
reading` and nothing else.

| what | the behaviour it must have |
|---|---|
| `DeltaCard`, the head and the sentence | the key, the stored state (or `—`), `VoteChip`, and `deltaCount(cells)` when the finding has cells; then the stored sentence when there is one (`:378-388`) |
| `DeltaCard`, a timeframe cell | a list item named by its `tf`, in the stored order. It draws the name; the delta through `fmtDeltaFull`, or `—` when it is null; the price change through `fmtSigned(points, 1)` and then ' pts', or `—` with no unit when it is null; and the reward check: `✓ REWARDED`, `~ UNREWARDED`, `✗ DIVERGENT`, `·` for `FLAT`, and `—` for no verdict (`:770`, `:893-910`). It carries `itl-low` when it is below its floor, when its verdict is `FLAT`, or when it has no verdict: the cells that `deltaCount` leaves out |
| `DeltaCard`, the session cell | the last list item, named `session`: the session delta through `fmtDeltaFull`, or `—`, and the words 'not scored'. No price change (M2) |
| `DeltaCard`, no cells | with `deltaCells` null it draws W10 in place of the list and no counted line |
| `DeltaCard`, the fine line | the text of the ninth test, after the cells or after W10 |
| `CandlesCard`, the head | the key, the stored state (or `—`), `VoteChip`, and `candleVote(cells)` when it isn't null. The card draws no sentence, as the mockup's doesn't (`:397-410`) |
| `CandlesCard`, a timeframe cell | a list item named by its `tf`, with `daily` named and drawn as `1d`, in the stored order. It draws the name and its tag (`H12` on `15m`, `STATE` on `30m` and `4h`, none on the others); the stored candle state, or `—`; and then '{flow} · {lean}', where the flow word is `◆ with`, `◇ against` or `· flat`, the lean word is `▲ up`, `▼ down` or `○ none`, and a null one is `—` (`:766-767`) |
| `CandlesCard`, under the cells | `h12Sentence(cells)` when it isn't null, then the fine line of the last test |
| `CandlesCard`, no cells | with `candleCells` null it draws W10 in place of the list, no vote line and no H12 sentence, and keeps the fine line |

Decoration, with no test (amended 2026-10-05T14:44Z, N57 corrections 2 and 3). In the delta
card: a delta value carries `itl-up` when it is above zero and `itl-dn` when it is below, and
neither at zero or with no value (`:903`); a reward word carries `itl-up` for `REWARDED`,
`itl-un` for `UNREWARDED` and `itl-dn` for `DIVERGENT` (`:770`, `:905`); the session cell carries
`itl-ses` (`:909`). In the candles card: the lean word carries `itl-up` for `▲ up` and `itl-dn`
for `▼ down` (`:767`, `:883`); the flow word carries none.

-> verify: the 5.27 command prints `Test Files  2 passed (2)` and `Tests  21 passed (21)`.

**5.29 R.** The Cycles grid, red (K30, W16). New file
`features/intel/specialists/CycleGrid.test.tsx`. A local helper renders the component with
`model: gridModel({cal: NY_CAL, nowS: NOW_S, grain: '30m', cycles: cyclesOf(C0900, C1000, C1100),
runs: [], truncated: false})`, `grain: '30m'`, `selectedCloseS: null` and two `vi.fn()` callbacks,
`onGrain` and `onSelect`, and takes replacements. The clock values are step 5.15's: at this grain
column 21 is the 10:00 close, 1790949600, and column 23 is the 11:00 close, labelled `NOW`.

| test | the assertion |
|---|---|
| 'draws the head, the frame switch and the span line' | the heading `Cycles`; the group "Cycle frame" holds the buttons `4H`, `1H` and `30m`, and `30m` is the pressed one; the text '24 columns · from THU 1 OCT 23:30 NY' is drawn |
| 'a click on a frame asks for that grain' | a click on `1H` calls `onGrain` with `'1h'`; a click on `4H`, with `'4h'` |
| 'the day header and the corner label are drawn' | the texts `FRI 2 OCT` and 'close · NY' |
| 'the nine row labels are drawn' | each of `svi`, `cumulative_delta`, `liquidity`, `large_trades`, `options`, `candles`, `fusion`, `bias 4H` and `bias 30m` is the whole text of one element |
| 'a column button opens its close' | a click on the button named 'Open the 10:00 New York close' calls `onSelect` with 1790949600 |
| 'the NOW column returns to live' | the button named 'Open the 11:00 New York close' reads `NOW`, and a click on it calls `onSelect` with null |
| 'the selected column is the pressed one' | with `selectedCloseS: 1790949600` the 10:00 column's button has `aria-pressed="true"` and the 11:00 one `"false"`; with `selectedCloseS: null` it is the other way round |
| 'a cell is a button that carries its vote' | the button named 'svi, run at 10:00 New York, long, in force for 2 columns' reads `L`; the button named 'options, run at 11:00 New York, defer' reads `D` |
| 'a click on a cell opens the first close of its span' | a click on that `svi` cell calls `onSelect` with 1790949600; a click on that `options` cell, which sits in the `NOW` column, calls it with null |
| 'a blank stretch is not a button' | the region holds 48 buttons: the 3 of the switch, the 24 columns, and the 21 cells that carry a run (three in each of the six specialist rows and in `fusion`, none in the two bias rows) |
| 'the legend names the five marks' | each of 'long', 'short', 'neutral, or stand aside', 'defer' and 'one run, still in force' is drawn |
| 'the rule line names the grain' | the text 'One column per 30m candle close on the New York clock; the last column is now. Each cell is the read in force at that close. A read that held across several closes is drawn as one wide cell.' |
| 'deferred in view lists each class' | the term 'Deferred in view' and the text 'options_stale × 2 (options)' |
| 'nothing deferred says none in view' | with the model built from `cyclesOf(C0900)`: the text 'none in view' |

-> verify: `cd frontend; npx vitest run src/features/intel/specialists/CycleGrid.test.tsx` prints
`Test Files  1 failed (1)` with vite's unresolved-import error for `./CycleGrid`, and runs no test.

**5.30 G.** New file `features/intel/specialists/CycleGrid.tsx`. It draws a model and holds no
state. Its `model` prop has the type `ReturnType<typeof gridModel>`; no new type is exported for
it.

| what | the behaviour it must have |
|---|---|
| `CycleGrid({model, grain, onGrain, selectedCloseS, onSelect})` | a `section` named "Cycles" (`:426-447`). The head: the heading `Cycles`, the existing `Seg` with the label "Cycle frame" and the options `4H` (`4h`), `1H` (`1h`) and `30m` (`30m`), its value `grain` and its change `onGrain`; and `model.spanLine` |
| the day headers and the column buttons | one header for each of `model.dayGroups`, drawn across its span; the corner label 'close · NY'; and one button for each of `model.columns`, whose text is the column's `label`, whose accessible name is its `aria`, and whose `aria-pressed` is true for the selected column: the one whose `closeS` equals `selectedCloseS`, or the `NOW` column when `selectedCloseS` is null. A click calls `onSelect(closeS)`, and `onSelect(null)` on the `NOW` column |
| the rows | the nine of `model.rows`, each with its label, and one separator between `candles` and `fusion` (`:629-635`). A cell with a vote is a button across its span: its text is the vote letter, its accessible name the cell's `aria`, and a click selects the first column of its span by the rule of the column buttons. A blank cell is drawn across its span and isn't a button |
| the spans | a day header and a cell carry their span as an inline `gridColumn`, which is a count (N54, N56). The component uses no other inline style |
| under the grid | the legend's five entries (`:439-445`): `L` 'long', `S` 'short', `·` 'neutral, or stand aside', `D` 'defer', and a wide `L` 'one run, still in force'; then `model.rule`; then the term 'Deferred in view' with `model.deferred` as its list, or 'none in view' when the list is empty (`:832`) |
| what it never draws | W14, W15 and W17. Those take the place of the whole right column, and the page draws them (phase 6) |

Decoration and layout, with no test (amended 2026-10-05T14:44Z, N57 corrections 4 to 6):

- **Classes.** A column button carries `itl-hr`, with `itl-now` on the last one and `itl-sel` on
  the selected one (`:805`). The three rows under the separator (`fusion`, `bias 4H`, `bias
  30m`) are the answer rows: their label and their cells carry `itl-ans` (`:813`, `:819`). A cell
  that is a button carries `itl-tc`, its vote's class (`itl-L`, `itl-S` or `itl-D`, and none for
  `·`), and `itl-sel` when its span holds the selected column (`:818-819`). The selected column
  is the one of the `aria-pressed` rule above.
- **A blank stretch** is an empty `div` with its span and no class.
- **The scroller.** The grid sits in a wrapper that scrolls sideways on a narrow screen (the
  mockup's `tlwrap`, `:438`). When the component mounts, and when `grain` changes, the wrapper's
  `scrollLeft` is set to its `scrollWidth`, so the newest column is in view; a change of
  `selectedCloseS` or of `model` doesn't move it (`:835-837`, `:1056`). This is the component's
  one effect, and it doesn't make the component hold state. jsdom lays nothing out, so no test
  reads it; the caller checks it in a browser after phase 6.

-> verify: the 5.29 command prints `Test Files  1 passed (1)` and `Tests  14 passed (14)`.

**5.31 R.** The BIAS card, red (K17, K33, K48, M11 to M13, M17, W1 to W7, W12, W14, W15). New file
`features/intel/outlook/BiasCard.test.tsx`. The tests share one local helper, `draw(over?)`. Its
defaults: the lean row `leanRun(7, '30m', 1790953200)` and the full row `fullRun(7, '30m',
1790953200)`; the view is `biasView` of the normalized lean row with step 5.17's defaults; and the
props are `frame: '30m'`, that view, `run` the normalized full row, `runStatus: 'done'`,
`listStatus: 'done'`, `symbol: 'GC'`, `contract: 'GCZ6'` and three `vi.fn()` callbacks,
`onFrame`, `onGenerate` and `onFamily`. `over.row` replaces fields of both rows; `over.onDemandAtS`
makes both rows a run on demand at that second (`close_at: null`, `trigger: 'on_demand'`, `as_of:
iso(s)`, `generated_at: iso(s + 20)`); `over.runs` replaces the list of lean rows; `over.view`
replaces fields of the `biasView` input; `over.props` replaces props. The helper's result carries
`redraw(over)`, which renders the same card again with other values.

| test | rows | the assertion |
|---|---|---|
| 'the head names the product, the contract and the two frames' | 1 | the heading `BIAS`; the texts `GC` and `GCZ6`; in the group "Bias frame" the first button reads '30m▲' and is pressed, and the second reads exactly `4H` (M11: no answered 4H run, no glyph) |
| 'a click on a frame asks for it' | 1 | a click on the `4H` button calls `onFrame` with `'4h'` |
| 'the contract chip follows the run shown' | 2 | `draw({row: {contract: 'GCV6'}})` draws `GCV6` and no element whose text is `GCZ6`; `draw({runs: [], props: {run: null, runStatus: 'idle'}})` draws `GCZ6` |
| 'the card says what its frame reads' | 2 | the default draws 'The last closed 30m candle carries the answer, with 15m, 1h and 4h around it.'; `draw({runs: [], view: {frame: '4h'}, props: {frame: '4h', run: null, runStatus: 'idle'}})` draws 'The last closed 4h candle carries the answer, with 1h and day around it.' |
| 'GENERATE NOW asks for a run' | 1 | the button `GENERATE NOW` is enabled, and a click calls `onGenerate` once |
| 'GENERATE NOW is off when the view says so' | 1 | `draw({view: {phase: 'closed'}})`: the button is disabled, and the status line (the element with the role `status`) reads 'as of 11:02 NY · after the 11:00 close · market closed' |
| 'while a run is asked for, the button and the line say so' | 1 | `draw({view: {generating: '30m', generatingSinceMs: (NOW_S - 7) * 1000}})`: the button reads `GENERATING…` and is disabled, and the status line reads 'Reading the tape and asking the model… 7s' |
| 'the status line and the next run are the view's' | 1 | the status line reads 'as of 11:02 NY · after the 11:00 close', and the text 'next run 11:32 NY, in 15 min' is drawn |
| 'an answered run draws the verdict, the confidence, the since line and the summary' | 1 | the texts '▲ Longs only', `confidence`, `MEDIUM`, 'Run on the 11:00 NY close' and 'Buyers hold the 30m.' |
| 'the verdict follows the permission' | 2 | `draw({row: {permission: 'SHORT'}})` draws '▼ Shorts only'; `draw({row: {permission: 'NONE'}})` draws '○ Stand aside' |
| 'the Reasoning fold is open and counts its parts' | 1 | the button whose name contains `Reasoning` has `aria-expanded="true"` and contains '1 for · 1 against · 1 would change it' and `HIDE`; the texts 'Reasons for', 'Reasons against', 'What would change it', `r1`, `r2` and `w1` are drawn |
| 'a click closes a fold' | 1 | after a click on that button: `aria-expanded="false"`, it contains `SHOW`, and `r1` is no longer in the document |
| 'the Facts fold is closed and counts the sheet' | 1 | the button whose name contains `Facts` has `aria-expanded="false"` and contains '3 on the fact sheet' and `SHOW`, and `f1` isn't in the document. After a click, the list named "Facts" holds three items: the first contains `C1`, `UP` and `f1`; the second `F2`, `NONE` and `f2`; the third `B1`, `DOWN` and `f3` |
| 'the byline and the disclaimer' | 1 | the texts 'via m-1 • FACTS for GC (GCZ6) on the 30m frame as of 2026-10-02 10:02 New York time' and 'Decision support only. Confidence measures how consistently the facts agree, not the chance of a winning trade.' |
| 'a fact chip opens its fact' | 1 | with a spy on `Element.prototype.scrollIntoView`: the buttons named 'Open fact C1' number two and the one named 'Open fact B1' one; a click on the latter gives the Facts button `aria-expanded="true"`, and the spy is then called with `{block: 'nearest'}` on an element whose text contains `f3` |
| 'a fact chip marks its family while the pointer or the focus is on it' | 1 | on the chip 'Open fact B1', through `fireEvent`: the pointer entering calls `onFamily` with `'B'` and leaving calls it with null; a focus calls it with `'B'` and a blur with null |
| 'the folds return to their defaults when another run is shown' | 1 | after a click on each fold, `redraw` with the rows of id 8 for the close 1790951400 and `view: {selectedCloseS: 1790951400}`: the Reasoning button has `aria-expanded="true"` and the Facts button `"false"` (M17) |
| 'a run with no valid answer says so and opens the facts' | 2 | `draw({row: {status: 'no_answer', answer: null, permission: null, confidence: null}})` draws 'No valid answer for the 11:00 NY close. The facts below are as of 11:02 NY.'; the same with `onDemandAtS: 1790953500` draws 'No valid answer on demand. The facts below are as of 11:05 NY.' In both the Facts button has `aria-expanded="true"` and `f1` is drawn, and there is no button whose name contains `Reasoning`, no text `confidence` and no disclaimer |
| 'a run that could not start shows its stored sentence' | 1 | `draw({row: {status: 'unavailable', answer: null, facts: null, error: 'The market is closed.', permission: null, confidence: null}})` draws 'The market is closed.', and no button whose name contains `Facts` or `Reasoning` |
| 'a run that did not finish says so' | 2 | with `status: 'failed'`, `answer: null`, `facts: null`, `error: null`: the scheduled run draws 'The run for the 11:00 NY close did not finish. There is no answer for this close.'; the run on demand at 1790953500 draws 'The run on demand did not finish. There is no answer from it.' |
| 'with no run the card draws the view's words' | 2 | `draw({runs: [], props: {run: null, runStatus: 'idle'}})` draws 'No 30m answer yet.'; the same with `view: {selectedCloseS: 1790951400}` draws 'No stored answer for the 10:30 NY close.' |
| 'while the list loads, and when its read fails' | 3 | with `runs: []`, `run: null` and `runStatus: 'idle'`: `listStatus: 'loading'` draws 'loading the last answer…' and not 'No 30m answer yet.'; `'idle'` draws the same; `'error'` draws 'bias query failed' |
| 'while the full run loads, and when its fetch fails' | 2 | with the default lean row and `run: null`: `runStatus: 'loading'` draws 'loading the last answer…'; `'error'` draws 'bias query failed'. Neither draws 'Longs only' |
| 'at a past close the card shows the stored run and cannot generate' | 1 | the rows of id 7 for the close 1790951400 with `view: {selectedCloseS: 1790951400}`: the status line reads 'as of 10:32 NY · return to live to generate', `GENERATE NOW` is disabled, no text starts with `next run`, and 'Run on the 10:30 NY close' is drawn |

-> verify: `cd frontend; npx vitest run src/features/intel/outlook/BiasCard.test.tsx` prints `Test
Files  1 failed (1)` with vite's unresolved-import error for `./BiasCard`, and runs no test.

**5.32 G.** New file `features/intel/outlook/BiasCard.tsx`. It reads no store, no data source and
no clock: every time-dependent text is the view's, which the page builds again each second. Its
`view` prop has the type `ReturnType<typeof biasView>`.

| what | the behaviour it must have |
|---|---|
| `BiasCard({frame, view, run, runStatus, listStatus, symbol, contract, onFrame, onGenerate, onFamily})` | the mockup's column `:327-372`, without the PLANNED tag and the design note (M7) |
| the head | the heading `BIAS`; one chip whose key is `symbol` and whose value is the contract of the run drawn, or `contract` when no run is drawn or the run stored none; and the existing `Seg` with the label "Bias frame" and the options `30m` and `4H`, each followed by `view.glyphs` for its frame when that isn't null (M11). Its value is `frame` and its change `onFrame` |
| the card's top | `frameLabel(frame)` and the frame's hint (`:686`, `:724`, the two texts of the fourth test); the button, whose text is `view.buttonText`, disabled unless `view.canGenerate`, and whose click calls `onGenerate`; `view.status` in an element with the role `status`; and `view.next` when it isn't null. While the button reads `GENERATING…` the body under it carries `itl-wait` |
| the body, with no run to show (`view.shown` is null) | W14's `loading the last answer…` while `listStatus` is `idle` or `loading`; W15's `bias query failed` when it is `error`; otherwise `view.empty` |
| the body, while the full run isn't there (`view.shown` isn't null and `run` is null) | W15 when `runStatus` is `error`, otherwise W14 |
| the body, an answered run | the verdict '{glyph} {Head}' (`▲ Longs only`, `▼ Shorts only`, `○ Stand aside`), with the mockup's class for its side (`:1005`); the word `confidence`, three pips filled up to the confidence (one for `LOW`, two for `MEDIUM`, three for `HIGH`; decoration, hidden from the accessibility tree) and the stored confidence word; `view.since` when it isn't null; the summary; the Reasoning fold; the byline; the disclaimer; the Facts fold. An answered run whose stored answer didn't normalize draws W15 |
| the Reasoning fold | open by default. Its button carries `aria-expanded`, `▾` when open and `▸` when closed, the word `Reasoning`, the count '{a} for · {b} against · {c} would change it', and `HIDE` or `SHOW` (`:936-942`, `:1020`). Its body: 'Reasons for' with the reasons whose stance is `FOR`, 'Reasons against' with those that are `AGAINST`, and 'What would change it' with `wouldChange`; each entry is its text and then a fact chip for each of its fact ids |
| the Facts fold | drawn whenever the run has a fact sheet; closed by default, and open by default for a run with no answer (W3). Its button reads `Facts`, '{n} on the fact sheet', and `HIDE` or `SHOW`. Its body is a list named "Facts": one item for each fact, with its id, its lean word (`UP`, `DOWN` or `NONE`) and its text (`:1024-1031`) |
| a closed fold | doesn't render its body |
| the folds' state | returns to the defaults when the id of the run drawn changes (M17) |
| a fact chip | a button whose text is the fact's id and whose accessible name is 'Open fact {id}'. A click opens the Facts fold, then calls `scrollIntoView({block: 'nearest'})` on that fact's item once it is drawn, and gives the item `itl-flash` for 1,600 ms (`:944-960`); the timer is cleared on unmount. A pointer entering it, and a focus, call `onFamily` with the id's first letter; a pointer leaving it, and a blur, call `onFamily(null)` |
| the byline | 'via {model} • {head}', from the run's `model` and its fact sheet's `head`; a part that isn't stored is left out with its separator. Drawn for an answered run only, as is the disclaimer |
| a run with no answer | W3 for a scheduled run, with the HH:MM of its `closeAt` and of its `asOf`; W4 for a run on demand, with the HH:MM of its `asOf`. No verdict, no pips, no since line, no Reasoning fold (M12) |
| a run that couldn't start | the stored `error` sentence as it is (W5). With no stored sentence it is drawn as a run that didn't finish |
| a run that didn't finish | W6 for a scheduled run, with the HH:MM of its `closeAt`; W7 for a run on demand |
| the clock texts | every HH:MM the card formats itself goes through `nyHm` of `intelTime.ts`, and every sentence through `wording.ts` |

Decoration, with no test (amended 2026-10-05T14:44Z, N57 correction 7): the status element
carries `itl-busy` while the button reads `GENERATING…` (`:978`); a frame button's glyph carries
`itl-up` for `▲` and `itl-dn` for `▼` (`:1000`); the verdict carries `itl-verdict` and one of
`itl-L`, `itl-S` and `itl-N` by its permission (`:1005`); a filled pip carries `itl-f` (`:1008`);
and a fact row's lean word carries `itl-up` for `UP` and `itl-dn` for `DOWN` (`:1028`).

-> verify: the 5.31 command prints `Test Files  1 passed (1)` and `Tests  33 passed (33)`.

**Caller's gates after phase 5:** in `frontend/`, after the guard: `npx tsc -b`; `npx vitest run`
with no failure; `npm run lint`. `npm run knip` isn't a gate here: until phase 6 mounts the new
page, every module of this phase is an unused file to it, so it is judged after phase 6 only.

## Working notes

Citations are against `bab53de5` for this repo. `Projects/halfhour-chime` isn't a git repository,
so its lines are cited from the folder as read on 2026-10-05. A note that turns out wrong is marked
wrong, never deleted.

### N1. The application (`Projects/halfhour-chime/halfhour_chime/`), read 2026-10-05

- `bias/data.py`: `query()` shells `docker exec -i ... booksmart-timescaledb-1 psql` with
  `default_transaction_read_only=on`; `QUERY_TIMEOUT_S = 20`. Unqualified table names, so it reads
  through the `booksmart` role's search path.
- `bias/facts.py`: the fact sheet reads four tables and nothing else: `minute_bars`
  (`_resolve_contract`, `_bars`), `liquidity_key_levels` (`_book`, `event_type = 'SNAPSHOT'`),
  `large_trade_alerts` (`_prints`). `PRODUCTS` hardcodes tick, `t3`, the cash session in New York
  minutes, and decimals for ES, NQ, GC. `VIEWS = ("30m", "4h")`; `BARS_LOOKBACK` 5 and 10 days;
  `FLOW_WINDOWS` (60, 30, 15) and (240, 120, 60); `PRINTS_WINDOWS` (60, 15) and (240, 60);
  `STALE_BAR_S = 600`, `STALE_BOOK_S = 900`, `SETTLE_S = 150`, `FLAT_FLOW_SHARE = 0.02`,
  `BOOK_BALANCE_RATIO = 1.5`, `PRINTS_MIN_COUNT = 3`, `PRINTS_MIN_NET_SHARE = 0.20`,
  `NEAREST_ZONES = 3`.
- `facts.build(product, as_of, timeframe)` order: `_status_fact` (S), `_candles_30m` or
  `_candles_4h` (C), `_flow_facts` (F), `_book_facts` (B), `_prints_facts` (P), `_level_facts` (L).
  A fact is `id`, `lean` (UP, DOWN, NONE), `text`. `FactSheet.render()` puts a head line first:
  `FACTS for {product} ({contract}) on the {timeframe} frame as of {as_of_ny} New York time`.
- `BiasUnavailable` is raised with a trader-readable message in three cases: unknown product, no
  minute bars in 24 hours, and a newest bar older than `STALE_BAR_S` ("The market is closed or the
  feed is down, so there is no bias to give.").
- Minute-bar delta is `bid_volume - ask_volume` with the comment "bid = BUY aggressor (D578)".
  The session is 18:00 to 17:00 New York, computed in SQL (`sess_start`, `sess_end`). The contract
  is the one with the most volume in the last 24 hours (`_resolve_contract`).
- `bias/candles.py` says it is a port of `src/booksmart/indicators/candles/model.py`; constants and
  `classify`, `flow_state`, `lean_of`, `size_ratio`, `RELATION` are in it.
- `bias/prompt.py`: `GUIDE` per frame, `_SHARED_HEAD`, `_SHARED_TAIL`, `system_prompt(frame)`,
  `USER_TEMPLATE`, `USER_TEMPLATE_4H`, `RETRY_TEMPLATE`, `user_message`. The model returns one JSON
  object: `permission` (LONG, SHORT, NONE), `confidence` (LOW, MEDIUM, HIGH), `summary`, `reasons`
  (2 to 6 of `stance`, `text`, `facts`), `would_change` (1 to 3 of `text`, `facts`).
- `bias/validate.py`: `validate(raw, facts_text, leans)` returns `(answer | None, errors)`. Checks:
  one JSON object, enum fields, list sizes, every cited id exists, every number and clock time in
  the answer's text is already in the facts, no trade-instruction words (`_FORBIDDEN`), stance
  against the cited leans, and an AGAINST reason when any fact leans the other way.
- `bias/models.py`: `OPENCODE_URL`, `API_KEY_ENV = "OPENCODE_API_KEY"`, `MAX_TOKENS = 24000`,
  `CALL_TIMEOUT_S = 150`, `MODELS` (four, DeepSeek V4.1 Flash first, temperature 0.2). `ask()` walks
  the models; per model up to 2 attempts; a failed validation appends the model's answer and the
  `RETRY_TEMPLATE` and tries once more; an `EmptyAnswer` retries; a `ModelError` goes to the next
  model. Returns `{"answer", "model", "attempts"}`, with `answer` None when all failed.
- `bias/service.py`: `run(request, as_of, frame)` returns `{"error"}` or
  `{"facts", "timeframe", "answer", "model", "attempts"}`.
- `alerts.py`: `CLOSES` (30m: every half hour; 4h: 02:00, 06:00, 10:00, 14:00, 17:00, 22:00 New
  York), `SETTLE_SECONDS = 150`, `HEADLINES`, `FRAMES[...]["hint"]` (the two hint sentences the
  mockup shows), `next_refresh`.
- `biaspanel.py`: `DISCLAIMER`; `answer_chunks` order (verdict, confidence, summary, Reasons FOR,
  Reasons AGAINST, What would change it, byline, disclaimer); `footer()` byline is
  `via {model} • {fact-sheet head}`; the no-answer view is "No model gave a valid answer" with the
  attempts list and "The facts are shown below for direct reading."; the working line is
  "Reading the tape and asking the model…".

### N2. The mockup (`docs/intel-redesign-mockup.html` at `bab53de5`, 1,078 lines)

- Sample only: the fact texts on the mockup are shorter than the application's real fact lines
  (the application's S fact, its "Forming candle" fact, its per-zone B facts and its print clusters
  aren't on the mockup). The page ports the application's sheet; the mockup's fact text is sample
  data (brief section 3).
- Trader-readable literals the mockup fixes: strip `INTEL`, `LIVE`, `RETURN TO LIVE`, the chip
  `VIEWING {DOW} {D} · {HH:MM} NY CLOSE`, stepper labels "Earlier close" and "Later close"; `BIAS`,
  frame buttons `30m` and `4H` with a glyph (`▲`, `▼`, `○`); `GENERATE NOW`, `GENERATING…`,
  "Reading the tape and asking the model… {n}s", "as of {HH:MM} NY · after the {HH:MM} close",
  "as of {HH:MM} NY · on demand", " · a {frame} run is in progress",
  "as of {HH:MM} NY · return to live to generate", "next run {HH:MM} NY, in {n} min";
  the answers `Longs only`, `Shorts only`, `Stand aside`; `confidence` with three pips and
  LOW/MEDIUM/HIGH; the since line ("Turned from Longs only at 10:32 NY, after 3 closes long",
  "Longs only for 2 closes, since 06:02 NY", "Run on the {HH:MM} NY close"); fold bars
  `Reasoning` and `Facts` with `SHOW`/`HIDE` and the counts "{n} for · {n} against · {n} would
  change it" and "{n} on the fact sheet"; section labels `Reasons for`, `Reasons against`,
  `What would change it`; the byline `via {model} • {fact-sheet head}`; the disclaimer; fact rows
  with `UP`/`DOWN`/`NONE`.
- Right side literals: specialist keys as card titles (`svi`, `liquidity`, `large_trades`,
  `options`, `cumulative_delta`, `candles`); vote chips `▲ LONG`, `▼ SHORT`, `· NEUTRAL`, `DEFER`;
  the chip `from cache`; a level chip such as "4,298.5 support"; delta card "counted {n} of 7
  timeframes", cells `5m 10m 15m 30m 1h 4h 8h` then `session` with "not scored", the marks
  `✓ REWARDED`, `~ UNREWARDED`, `✗ DIVERGENT`, `·`, and the fine line under the cells; candles
  card "votes the 30m lean: ▲ up", cells `15m 30m 1h 4h 1d` with tags `H12` and `STATE`, flow
  words `◆ with`, `◇ against`, `· flat`, lean words `▲ up`, `▼ down`, `○ none`, the H12 sentence,
  and the legend line; `Fusion` line "long {x} · short {x} · dominant {chip} · dimensions {l} / {s}
  · flow {WORD}" with the chip `mech-dimensions-v1`; `Cycles` with the `4H`/`1H`/`30m` switch,
  "24 columns · from {DOW} {D} {MON} {HH:MM} NY", row labels `svi`, `cumulative_delta`,
  `liquidity`, `large_trades`, `options`, `candles`, `fusion`, `bias 4H`, `bias 30m`, the label
  `close · NY`, `NOW` on the last column, the legend (long, short, "neutral, or stand aside",
  defer, "one run, still in force"), the rule sentence, and "Deferred in view".
- Mockup-only, not built: the banner and its two controls, the five dashed design notes, the
  `PLANNED` tag beside BIAS, the NOTES button, the `#bPast` placeholder text ("The stored answer
  for this run would show here..."), which stands in for the stored card at a past close.
- Behaviour: `sel == null` is live. A past close turns GENERATE NOW off. One run at a time across
  both frames (`gen.fk != null` disables the button on both). The reasoning opens at start and the
  facts are closed; both survive a frame switch. The grid's 4H closes are 02:00, 06:00, 10:00,
  14:00, 17:00, 22:00 New York, and the daily break hides the 17:30 and 18:00 closes.
- Breakpoints: 1320 (delta cells 4 across), 1200 (specialist cards 2 across), 1080 (the split
  stacks, bias first), 860, 720 (rail hides), 520.

### N3. The Intel page as part 1 left it (`frontend/src/features/intel/`, 25 files)

- `IntelPage.tsx:40-49`: `SummaryStrip` titled INTEL with `IntelTabs`, the `LATEST BRIEF` chip and
  `KillzoneChip`, over `BriefsReader` in `.grid`.
- `specialists/SpecialistsPage.tsx:25-86`: the detail route; `RangePicker`, `PanelNow`,
  `FusionStrip`, `CycleTimeline`, `HealthTiles`; selection by cycle key; LIVE or RANGE.
- `specialists/useSpecialistCycles.ts:176-181`: four `get_history` domains, read serially:
  `specialist_findings` (limit 300), `fusion_panels` (50), `staging_market_briefs` (50),
  `mech_directives` (50). The live trigger is a `MARKET_BRIEF` frame (`:232`). The cursor is
  `generated_at`. Results live in `specialistCache` (zustand), keyed product and window.
- `specialists/specialistCycle.ts:30-44`: `DIMENSION_CARDS` (with `volume_profile`) and
  `TIMELINE_DIMENSION_ROWS`; `:147-170` `normalizeFinding`; `:197-215` `normalizeFusion` reads
  `long_alignment_score`, `short_alignment_score`, `dominant_side`, `dimensions_aligned`,
  `flow_vote` (a JSON string with `direction`, `vote`, `agreement`, `quality`).

### N4. The rest of the Intel feature, its routes, and the WebSocket path (read 2026-10-05)

- `specialists/PanelNow.tsx`: `FindingBody` (state, one line, primary level with its role through
  `fmtPrice`, a `NOT BUILT` badge, a `DEGRADED · {failureClass}` badge), `DimensionCard` (fades
  with `spc-is-degraded`, shows "no reading" when a finding is absent), `FlowSuperCard` (SVI and
  CUM-DELTA cells with the fused vote from `flow_vote`), in a `ModuleCard` titled `PANEL NOW` or
  `PANEL · TIME-TRAVEL`; empty state "no specialist cycles yet".
- `specialists/CycleTimeline.tsx`: `MAX_COLUMNS = 24`; **one column per cycle, not per candle
  close**; rows FLOW, LIQ, VP, PRINTS, OPTIONS, FUSION, DIRECTIVE, MECH; opacity 0.12 absent, 0.5
  unproven, 1 proven; `spc-hatch` for degraded; ESC returns to live.
- `specialists/FusionStrip.tsx`: `PIP_COUNT = 5`, `AlignmentBar`, the flow `agreement` word, the
  `VP·BOOK CO-LOCATED` badge, `DirectiveBadge`; "no fused panel for this cycle".
- `specialists/HealthTiles.tsx`: degrade share, average latency, retries, provider and model over
  the last 24 cycles, in a `ModuleCard` titled `SPECIALIST HEALTH`. Not on the mockup.
- `specialists/IntelTabs.tsx`: `<Link>` tabs `INTEL` and `SPECIALISTS`.
- `BriefsReader.tsx`: `ModuleCard` `BRIEFS`, a list pane and a reader (`react-markdown`,
  `parseBrief`). `useBriefs.ts`: `get_history` domain `market_briefs` (limit 50, cursor
  `created_at`), `get_brief {id}` for the content, live `MARKET_BRIEF` prepend.
- `format.ts`: `ageLabel(epochS, nowMs)`. `frontend/src/features/flow/regimeTransition.ts:146`
  names it in a comment, so check for an importer outside `intel/` before moving it.
- Routes: `frontend/src/app/SectionRoute.tsx:11,32` renders `IntelPage` for the `intel` section;
  `frontend/src/app/DetailRoute.tsx:9,24` renders `SpecialistsPage` at `intel/specialists`;
  `frontend/src/app/sections.ts:13,102` defines the section; `frontend/src/app/router.test.tsx:15-17`
  renders `/gc/intel`.
- Topics: `frontend/src/services/ws/topics.ts:48` gives the `intel` section `['MARKET_BRIEF']`;
  `BASE_TOPICS` is TRADE, PRICE_TICK, DELTA, SVI, OPTIONS_LADDER, KILLZONE_UPDATE, so the DELTA
  frame (which carries `axis_r`) already arrives on every route.
- History: `frontend/src/types/history.ts` holds `CONTRACT_HISTORY_DOMAINS`, generated from
  `contract/ws_contract.json`; a reply is exactly `{instrument, rows}` and a request is
  `{domain, before, since, limit, params}`. `frontend/src/services/mock/history.ts:91,96` and
  `services/mock/fixtures/contract.test.ts` follow the contract.
- Backend: `src/booksmart/websocket/history_api.py:811-824` `_DomainSpec` (model, `ts_attr`, store
  `pg` or `bd`, `normalize`, `keying`, `product_stamped`); `:943-976` the four staging domains,
  all `bd`, `keying="optional"`, `product_stamped=True`, cursor `generated_at`; `:1015-1034`
  `_WIRE_COLUMNS` projects only the serialized columns for `specialist_findings`;
  `:715-739` the finding's wire shape (17 fields, no `report`, no `raw`); `:742-761` the fused
  panel's wire shape; `:1124-1174` `get_history` (unknown domain raises
  `BadRequestError("unknown_domain")`, `limit` is clamped to `spec.cap`).
- **WRONG in this note and in the first status block:** the contract isn't at
  `contract/ws_contract.json`. It is `frontend/contract/ws_contract.json` (`Glob`, 2026-10-05).

### N5. The WebSocket server and the contract (read 2026-10-05)

- `src/booksmart/websocket/server.py:110-142` `EVENT_TYPES`, the bus event classes the server
  subscribes to. `:147` `TOPIC_FILTER_BYPASS`. `:149-184` `VALID_TOPICS`: **one unknown topic
  rejects the whole `subscribe` with `unknown_topic`**, so a frontend that subscribes to a new
  topic against an old backend image loses every topic. Backend image first.
- `:1303-1359` `_handle_client_message`: `login`; `generate_brief` is handled before the `reqId`
  check and sends no reply; every other action goes through `_dispatch_history_action(action, msg)`
  and gets a REPLY (`_send_reply`, `:1435-1458`, frame `{eventType: "REPLY", reqId, ok, data?,
  error?}`). `_UnknownAction` becomes `unknown_action`, `BadRequestError` becomes its own string,
  anything else `internal_error`.
- `:1460-1586` `_dispatch_history_action` handles `list_briefs`, `get_brief`, `list_signal_sessions`,
  `list_signals`, `get_signal`, `get_bars`, `get_heatmap_columns`, `get_large_trades`, `get_hello`,
  `get_history`, `get_settings`, `set_settings`. `:1588-1640` `_handle_generate_brief` is the
  on-demand precedent (orchestrator call, save, a `MarketBriefEvent` on the bus, Telegram).
- `src/booksmart/main.py:3285-3294` constructs `WebSocketServer(event_bus, order_book=..., calendar=...,
  bar_repo=..., large_trade_repo=..., history_api=..., heatmap_repo=..., news_fetch=...)`;
  `:3269` `HistoryApi(pg_session_factory=get_pg_session, bd_session_factory=get_bd_session,
  bar_repo=bar_repo)`.
- `src/booksmart/websocket/serializers.py`: `register(event_type)` and `serialize(event)`;
  `:133-175` `serialize_delta` adds `axis_r` to every timeframe row; `:1010-1041` `KillzoneUpdate`
  is a frozen dataclass defined in this module with its own `@register` serializer, the pattern for
  an event that exists only on the WebSocket plane.
- `frontend/contract/ws_contract.json` (73 lines): `ws_contract: 2`, `events` (31), `history` (30
  domains), `terminal_unused`. A field list holds REQUIRED names only. Actions aren't in it.
- `tests/websocket/test_frontend_contract.py`: `:83-139` `_serializer_event_payloads()` maps each
  contract event to a payload built by a `tests/websocket/_events.py` factory; `:204-221` every
  serializer emits its contract fields and every contract event has a fixture; `:227+`
  `_history_model_instances()`; `:390-395` the contract's history domains equal `DOMAINS` and every
  normalizer emits its contract fields. So a new event costs a contract entry, a serializer, a
  factory, and a payload-map entry; a new history domain costs a contract entry, a `DOMAINS` entry,
  and a model-instance entry.

### N6. The scheduler, the model routes, and the settings (read 2026-10-05)

- `src/booksmart/main.py:30-31` `_HOURLY_MARKET_BRIEF_CRON_HOURS = "0-23"`,
  `_LIVE_BIAS_CATCH_UP_INTERVAL_MINUTES = 5`. `:4814-4863` `generate_hourly_brief` skips when
  `active_market_hours.is_open(now)` is false, then calls `generate_bias_brief`. `:5199-5210`
  registers it with `scheduler.add_cron_job(..., hour="0-23", minute=0,
  job_id="hourly_market_brief")`. `:5217-5250` `_periodic_live_bias_catch_up` on
  `scheduler.add_interval_job(..., minutes=5, job_id="live_bias_catch_up")`.
- **"live bias" is taken**: `cycle_mode = "live_bias"`, `_periodic_live_bias_catch_up`,
  `generate_specialist_live_bias` (`ai/orchestrator.py:2941`), `get_live_specialist_bias` (`:701`).
  The new thing needs a code name that can't be read as that one.
- `:296` `_refresh_candles(candle_reader, now)`; `:2795` `CandleReader(bar_repo, active_symbol)`;
  `:2889` `candle_reader.repoint(new_sym)` on a roll.
- `:1362-1366` the retention list covers `staging_specialist_findings`, `staging_fusion_panels` and
  `staging_market_briefs` at `retention_staging_days` (default 90). A new table needs a decision.
- `:3313-3329` providers are registered only when their key is set, on
  `ProviderManager(default=ai_config.default_provider.value)`.
- `src/booksmart/config.py:150-274`: `brief_provider = "deepseek"`, `brief_model`,
  `brief_reasoning_effort = "high"`, `specialist_model`, `specialist_provider = "deepseek"`,
  `specialist_enabled = False` (the LLM specialists are off by the ruling of 2026-07-30).
- `src/booksmart/ai/providers.py`: `AIResponse(text, provider, model, prompt_tokens,
  completion_tokens, total_tokens, cached_tokens, latency_ms)`; `BaseProvider.generate(system_prompt,
  user_prompt, *, model, temperature, max_tokens, reasoning_effort, ...)`;
  `ProviderManager.generate_with_provider(..., provider_name=...)` raises with no fallback and
  `ProviderManager.generate(...)` walks `DEFAULT_FALLBACK_ORDER`. **There is no multi-turn
  parameter**, so the application's retry (the failed answer and `RETRY_TEMPLATE` as extra turns)
  can't go through this interface unchanged. No OpenCode route and no `OPENCODE_API_KEY` exist in
  the backend.

### N7. The mechanical specialists, the candle model, and fusion (read 2026-10-05)

- `src/booksmart/ai/mech_dimensions.py`: `CLASSIFIERS` holds seven keys (`svi`,
  `cumulative_delta`, `liquidity`, `volume_profile`, `large_trades`, `options`, `candles`);
  `classify_panel_findings(ctx, ladder, now)` fills a missing key with `_defer`. `:299-374`
  `classify_cumulative_delta` builds its verdicts from `axis_r_verdict(name, tf)` and drops
  `below_floor` and `FLAT`. `:950-980` `classify_volume_profile` is always degraded. `:1027-1057`
  `classify_candles` reads `ctx["candles"]` and votes the 30m lean.
- `src/booksmart/ai/specialists/contract.py`: frozen `Finding(specialist_key, bias, state,
  trajectory, confidence, one_line, report, primary_level, primary_level_role, degraded,
  missing_cross_inputs, retry_count, failure_class, raw)`; `STATE_ENUMS`; `DEFER_STATE`.
- `src/booksmart/indicators/candles/model.py` (212 lines): the original of the application's port,
  with the same constants; `TIMEFRAMES = ("15m", "30m", "1h", "4h", "daily")`; `build_day`,
  `classify_candle`, `flow_state`, `lean_of`, `relate`, `size_ratio`.
- `src/booksmart/indicators/candles/reader.py` (192 lines): `SETTLE_SECONDS = 150`;
  `load_days(bar_repo, root, now, n_dates, market_hours=None)`; `build_payload(days, cutoff_epoch)`
  returns `as_of_epoch`, `relation`, `timeframes` (five keys, each a candle dict with `state`,
  `flow`, epochs, OHLC, shares) and `sessions`. `CandleReader.get_state()`. The payload reaches
  `context["candles"]` (`ai/context_engine.py:147-148`) and H12 (`signals/emission.py:184-185`,
  `_H12_OPPOSING = {"LONG": "SELLERS_IN_CONTROL", "SHORT": "BUYERS_IN_CONTROL"}`). **It is on no
  WebSocket event and the frontend has no reader for it.**
- `src/booksmart/ai/specialists/fusion.py:33-41` `_DIM_OF_KEY` maps `liquidity`, `options`,
  `large_trades` and `candles`; **`volume_profile` isn't a votable dimension** (A4). `:357-360`
  every weight is 1.0, the score is an integer and its maximum is 5 (the flow pair counts once).
  `:342-413` `fuse_panel` sets `alignment_score = max(long, short)`, `dominant_side` in LONG, SHORT,
  TIE, NONE, and `long_dimensions_aligned`/`short_dimensions_aligned` as the floors of the two
  scores. `FlowVote.agreement` is one of COHERENT, INTERNAL_DISAGREE, INCONCLUSIVE, WARMING,
  STALE_CLOCK, EMERGING.
- `src/booksmart/signals/repository.py:596-745`: `save_staging_specialist_findings(panel, *,
  latency_ms, provider, model, instrument)` writes one row per finding with `raw=finding.raw or
  None`; `save_staging_fusion_panel(fusion, *, cycle_id, cycle_mode, instrument, ...)` writes
  `flow_vote` as a JSON string. Callers: `ai/orchestrator.py:2710` (the live cycle) and `:3038`
  (the shadow-compare cycle).
- `src/booksmart/core/booksmart_data_models.py:185-344`: `StagingSpecialistFindingModel` (22
  columns, `raw = Column(JSONB, nullable=True)`), `StagingFusionPanelModel`,
  `StagingMarketBriefModel`, `StagingMechDirectiveModel`. The shape for a new table: a `Base`
  subclass with a `BigInteger` `Identity()` key, `instrument`, `generated_at` with a time zone, and
  `_SCHEMA`.

### N8. Database measurements (2026-10-05, about 06:45Z)

All through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart
-d booksmart`, each with a 48 hour window.

- Catalog (`information_schema.tables`): `booksmart_data` owns `market_briefs`,
  `staging_fusion_panels`, `staging_market_briefs`, `staging_mech_directives`,
  `staging_specialist_findings`; `public` owns `delta_metrics`, `large_trade_alerts`,
  `liquidity_key_levels`, `minute_bars`. A search for `%candle%` and `%bias%` returned no table.
- `staging_specialist_findings`, grouped by product, key, provider and model: 21 groups, n = 12
  each, **every row `provider = mech`, `model = mech-dimensions-v1`**; average latency 10 ms (ESZ6),
  12 ms (GCZ6), 9 ms (NQZ6), maximum 62 to 68 ms; no row carries a confidence; `volume_profile` is
  degraded 12 of 12 on all three; NQ `options` is degraded 12 of 12; ES `svi` 7 of 12.
- `staging_fusion_panels` for GC: 12 rows, all `cycle_mode = live_bias`; times 10-04 22:00:00,
  22:00:01, 23:00:00, 10-05 00:00:00, 00:48:10, then hourly to 06:00:04, and 06:08:01. So a cycle
  also fires off the hour (a restart or the catch-up job). `long_alignment_score` and
  `short_alignment_score` are whole numbers (0, 1, 2).
- The newest GC cycle's seven findings: `raw` is null and `report` is empty on every row.
- The newest GC `staging_mech_directives` row (06:08:02Z, `brief_mode = mech`): `inputs_json`
  (4,084 characters) carries every finding, price, value area, walls and calendar facts, **and no
  per-timeframe delta cell and no candle cell**. Nothing stored today can redraw the delta card's
  or the candles card's cells at a past close.

### N9. Mockup literals from the second read (`docs/intel-redesign-mockup.html:284-1078`)

- Strip: `#cycT` is "{HH:MM} NY", the specialist run in force; `#cycS` is "{HH:MM}Z · hourly run"
  or "{HH:MM}Z · half-hour run", with " · in force at {HH:MM}" when the run is older than the
  selected close; a `KZ` chip.
- Bias card at a past close: "Run on the {HH:MM} NY close" and
  "as of {HH:MM} NY · return to live to generate"; the mockup's run time is the close plus two
  minutes. Fact chips open the Facts fold, flash the row, and light the specialist card of the same
  family on hover (`data-fam` F, B, P, C).
- Cycles: cell label "{row}, run at {HH:MM} New York, {long|short|defer|neutral|none}[, in force
  for {n} columns]"; column label "Open the {HH:MM} New York close"; the rule sentence "One column
  per {30m|1h|4h} candle close on the New York clock; the last column is now. Each cell is the read
  in force at that close. A read that held across several closes is drawn as one wide cell.";
  "Deferred in view" lists "{failure_class} × {n} ({key})" or "none in view".
- Candles card H12 sentence, three forms: "H12 reads the 15m candle: {STATE} refuses a SHORT. A
  LONG passes." / "... refuses a LONG. A SHORT passes." / "... refuses nothing. Both sides pass."
- The delta card's design note says the live card needs no new backend field because the DELTA
  frame carries the verdict. That is a note about the source, not a drawn element.

### N10. What a specialist cycle is (`src/booksmart/main.py`, `ai/orchestrator.py`, read 2026-10-05)

- **The specialist cycle is the brief cycle.** `main.py:4159-4233` `generate_bias_brief(*,
  source_label, trigger_source, is_catch_up=False, is_refresh=False, broadcast=True,
  anchor_iso=None)` takes `brief_generation_lock` (`:3796`), calls
  `specialist_shadow_orchestrator.generate_specialist_live_bias(active_instrument, ...)`, then
  `_publish_market_brief_result` (`:3862-3970`: `save_brief`, a `MarketBriefEvent` on the bus, and
  `bot.broadcast_brief(content)` to Telegram when `broadcast`), then
  `orchestrator.install_live_specialist_bias(build.snapshot)`. Its docstring: "The fused panel feeds
  both this brief (macro) and every 10-min signal slot (micro)."
- `main.py:616-636` `_live_specialist_bias_is_current`: a snapshot is valid for 4,500 s and only if
  generated after the session open.
- `ai/orchestrator.py:2650-2939` `_build_specialist_bias_cycle`: `ctx = await
  self.context.build_context(instrument)` (`:2680`), the panel (`:2692-2703`),
  `save_staging_specialist_findings(...)` (`:2710-2716`), and **zero rows written aborts the cycle**
  (`:2717-2723`); `fuse_panel` (`:2732-2737`); `save_staging_fusion_panel` (`:2738-2750`); the mech
  directive and the staging brief after that. `ctx["delta"]` and `ctx["candles"]` are in hand at the
  findings write, so this is the one site where the cells of a run can be stored.
- `ai/orchestrator.py:2233-2299` `generate_brief_result`: with `mech_override` no model runs
  (`provider="mech"`, `model="mech-directive-v1"`); `_narrate` (`:2406-2468`) is the only model call
  and runs only when `_narrative_enabled`.
- Anchors in `main.py` for new wiring: `product_spec = get_product(instance.product)` `:2376`;
  `active_market_hours` `:2389`; `get_pg_session` `:2482`; `active_instrument` `:2612-2624` (the
  `GCZ6:COMEX` form); `active_symbol` `:2627`; `bar_repo` `:2706` (None when `bars_cfg.persist` is
  off); roll updates `:2924-2925`; `scheduler = Scheduler()` `:3747`; `manual_brief_trigger_loop`
  `:4286-4305` (the loop-task pattern); the loop tasks are created at `:6810-6843`.
- `core/scheduler.py`: UTC, `coalesce`, `max_instances 1`, `misfire_grace_time 60`;
  `add_cron_job(func, *, hour, minute, day_of_week, ...)` (`:147-176`) **has no seconds field**;
  `add_date_job` `:178-197`.
- `products/base.py:20-196` `MarketHoursSpec`: `tz`, `open`, `close`, `daily_break`, `extra_breaks`,
  `cash_session`, `is_open(now_utc)`, `market_phase` (open, break, closed).
- `indicators/delta/reward.py`: frozen `AxisR(verdict, side, below_floor)`;
  `axis_r_verdict(timeframe, tf)` returns None under half a window; verdicts REWARDED, UNREWARDED,
  DIVERGENT, FLAT; the two floor tables are rewritten in place per product.
- `alembic/versions/`: the head is `0049_news_items_event_time_utc.py`; `0047` is the pattern for an
  additive JSONB column (`op.add_column(table, Column, schema="booksmart_data")`, the schema as a
  keyword).

### N11. Measurements for Q1 and for the fact sheet's inputs (2026-10-05, 06:52Z to 06:58Z)

Same `psql` route as N8, every query with a time window.

- `booksmart_data.staging_mech_directives`, 48 h: ESZ6:CME, GCZ6:COMEX, NQZ6:CME, 12 rows each, all
  `brief_mode = mech`, **`narrative_envelope` null on 36 of 36**. So a specialist cycle today makes
  no model call.
- Run time of a cycle (first finding row to the staging brief row), 48 h: ES 12 cycles, average
  0.1 s, maximum 0.6 s; GC 12, 0.4 s, 3.8 s; NQ 12, 0.5 s, 4.1 s.
- `public.liquidity_key_levels`, `event_type = 'SNAPSHOT'`, 2 h: ESZ6 284 rows (newest 06:49:08Z),
  GCZ6 471 (06:48:33Z), NQZ6 402 (06:48:24Z). The instrument is the bare contract, and the newest
  snapshot was about 9 minutes old at 06:57Z, inside the application's 900 s limit.
- `public.large_trade_alerts`, 24 h: ESZ6 18, GCZ6 2, NQZ6 9 (bare contract).
- `public.minute_bars`, 2 h: each contract has rows from both writers, `history` (newest 06:06Z) and
  `live` (newest 06:55Z). The loader reads both, as `_LEVEL_TAPES` does.
- `PYTHONPATH=src python -c` over `get_product`: `research.episode_outcomes.t3_distance` gives GC
  9.0, ES 7.5, NQ 56.25; `price_decimals` 1, 2, 2; tick 0.1, 0.25, 0.25. All equal the
  application's `PRODUCTS` table. Hours for all three: New York, open 18:00, break 17:00 to 18:00.
- **`MarketHoursSpec.cash_session` is 09:30 to 16:00 for GC as well, and the application's gold
  cash window is 08:20 to 13:30.** The two disagree for gold only; four fact texts depend on it
  (Phase, Prior cash session, Overnight session, Today's cash open).
- Name search (`grep -rIl -i` over `src/booksmart` and `frontend/src`): `outlook` 1 file in `src`
  (`news/calendar.py:139`, a word in a list) and 0 in the frontend; `permit` 4 and 0; `frame_read`,
  `frame_bias`, `frame_permission` 0 and 0.

### N12. The application's fact sheet against the backend's candle model (read 2026-10-05)

- `halfhour_chime/bias/facts.py` (706 lines): `_resolve_contract` picks the contract matching
  `^{product}[FGHJKMNQUVXZ][0-9]$` with the most volume in the 24 hours before the reference;
  `_bars` reads minute bars up to `ref - 1 minute`; `_context` raises `BiasUnavailable` when the
  newest bar is older than 600 s; `cutoff = ref - 150 s`. The fact builders are `_status_fact`,
  `_candle_fact`, `_forming_candle`, `_relation`, `_candles_30m`, `_candles_4h`, `_flow_facts`,
  `_book_facts`, `_prints_facts`, `_level_facts`. `python -m halfhour_chime.bias.facts <product>
  [as_of] [frame]` prints the sheet, which is a ready acceptance comparison for one fixed `as_of`.
- `halfhour_chime/bias/candles.py` (114 lines): `RELATION` maps a lean pair to a state and to
  **words the model reads** ("buyers hold both the 4h and the 30m candle", and eight more).
- `indicators/candles/model.py:26-122`: `_RELATION` maps the same nine pairs to the same nine
  states and carries no words; `aggregate`, `build_candles`, `build_day` reproduce the
  application's `_candles` and `_day_candles` given the same bars and session bounds.
  `classify_candle` is the application's `classify`.
- `feeds/bars/repository.py`: `load_range(instrument, start_epoch, end_epoch, *, sources)`
  `:182-217` (inclusive, ascending, `[]` on any error); `resolve_front_month_instrument(root,
  start_epoch, end_epoch, *, sources)` `:316-341` (the most volume in the window, the application's
  rule). `indicators/candles/reader.py:1-80` `load_days` resolves the front month per trading date,
  so two dates near a roll can be two contracts.
- `core/models.py:131-153` `LiquidityKeyLevelModel` and `:615-624` `LargeTradeAlertModel` carry
  every column the application's `_book` and `_prints` select.
  `feeds/bars/large_trade_repository.py` `load_recent` is limit-based with no time window, so the
  prints read needs its own select.

### N13. The mockup's opening state and the frontend parts (read 2026-10-05)

- `docs/intel-redesign-mockup.html:293-294` the cadence control opens on `data-mode="hour"`,
  "ON THE HOUR · TODAY"; `:300` LINE ONLY; `:331` frame `30m`; `:431` grain `1H`; `:843` the strip's
  run word is "half-hour run" when the run's minute isn't zero, else "hourly run". **The locked
  state is the hourly specialist run.**
- `frontend/src/features/flow/axisR.ts`: `verdictClass` dims a null, FLAT or below-floor verdict;
  `axisRLong` puts the side in brackets (`~ UNREWARDED (LONG)`) and draws a null as a dash. The
  mockup's delta cells carry no side and no dash, so the Intel card needs its own four-entry mark
  table and reuses nothing from that file.
- `frontend/src/services/datasource/DataSource.ts:35-58`: `subscribe(product, eventType, cb)`,
  `request(product, action, params)` (a promise that carries the REPLY's data), `replaceTopics`,
  `connectionState`.
- `specialists/specialistCycle.ts`: `normalizeFinding` (`:147-170`), `normalizeFusion`
  (`:197-215`), `parseFlowVote`, `buildCycles` (`:279-331`), `isNotBuilt`, `aggregateHealth`,
  `biasGlyph`, `biasVariant`; `DIMENSION_CARDS` and `TIMELINE_DIMENSION_ROWS` both carry
  `volume_profile`. `specialists/useSpecialistCycles.ts`: LIVE reads the newest rows with
  `{domain, limit}` (`FINDINGS_LIMIT = 300`, written when a panel was 6 findings; a panel is 7 now,
  so 300 rows are about 42 cycles), RANGE pages with `before` and `since`; single-flight; the result
  is in `specialistCache`.
- `frontend/src/components/`: `Badge`, `Chip`, `DataTable`, `EmptyState`, `ModuleCard`, `Popover`,
  `RangePicker`, `Seg`, `SummaryStrip`, `Toast`, `fields`.

### N14. Decisions forming, with what each rejected (not locked until the Decisions section exists)

- **Code name `outlook`**, never "bias": package `src/booksmart/outlook/`, table
  `booksmart_data.outlook_runs`, event `OUTLOOK`, history domain `outlook_runs`, action
  `generate_outlook`. Rejected: `frame_bias` (one more "bias" beside `live_bias`, `bias_brief`,
  `SpecialistBiasSnapshot`), `frame_read` and `frame_permission` ("frame" reads as a WebSocket
  frame), `permit` (reads as access control), `side_gate` (a gate means a signal gate here, and
  this must never gate a signal). The trader's label stays BIAS.
- **The fact sheet is a port of the application's `facts.py`, text templates character for
  character, on the backend's own candle model and repositories.** One contract per sheet through
  `resolve_front_month_instrument` over the 24 hours before the reference (the application's rule);
  per-date `load_days` rejected because it can mix two contracts across a roll. The relation words
  are copied from the application, never imported from `mech_dimensions`, because they are words
  the model reads.
- **A specialist cycle's cells are stored with the run**, in a new nullable JSONB column on
  `staging_specialist_findings`, and the live card reads the stored cells of the run in force too.
  Rejected: the live DELTA frame for the live card (the delta now isn't the delta the run's state,
  count and sentence were computed from, so the card would disagree with itself; this overrules the
  mockup's design note, N9 last bullet); reuse of the `raw` column (it means a model's verbatim
  output); recomputing candle cells from minute bars on request (a second implementation of a
  stored fact).
- **The schedule is a loop task driven by a pure function over `MarketHoursSpec`**, running at the
  close plus 150 s. Rejected: an APScheduler cron (no seconds field, UTC clock, so the 150 s settle
  needs a sleep inside the job), a chained date job (a missed fire breaks the chain), a per-minute
  tick (1,440 wakes a day to do 52 things).
- **An own lock**, never `brief_generation_lock`, so a run of this never delays the hourly brief.
- **Q1 recommendation: keep the hourly run.** A half-hour run through the existing path is a second
  Telegram brief each hour unless muted, a `market_briefs` row, and a replaced live specialist bias
  for the 10-minute signal slots: more active, with no measured effect. A display-only refresh was
  rejected because the page would then show a read the signal path doesn't use.
- **Model route recommendation: the existing `deepseek` provider and key, one model, no fallback
  chain.** No new key, so no `.env.prod` write.
- **The prompt and the validation are ported word for word into the new package, not under
  `skills/`.** The application's retry sends the failed answer and a retry message as extra turns;
  the backend's provider takes one system and one user prompt, so the port needs an additive
  multi-turn keyword on the provider (a prefactor on shared code). Rejected: a blind retry with the
  same prompt (loses the error feedback) and folding the feedback into one user message (changes
  the words the model reads, which is the operator's).

### N15. Loop tasks, retention, providers, and the key names (read 2026-10-05, 07:02Z to 07:10Z)

- `src/booksmart/main.py:6810-6843`: a loop task is one `asyncio.create_task(...)` line (for example
  `manual_brief_task = asyncio.create_task(manual_brief_trigger_loop())` under an `if`), then
  `await shutdown_event.wait()` in a `try`. `:6850-6878`: the `finally` cancels each task by name
  (`manual_brief_task.cancel()` under `if manual_brief_task:`), then stops the sampler, the
  WebSocket server, the writer and the bot, awaits `scheduler.shutdown()`, and closes the
  databases. **A new loop task needs a create line and a cancel line.**
- `main.py:1340-1367`: the retention list holds tuples `(schema, table, ts_column, days)`.
  `staging_days = retention_staging_days` (default 90) covers `staging_signals`,
  `staging_signal_attempts`, `staging_specialist_findings`, `staging_fusion_panels` and
  `staging_market_briefs`; `market_briefs` is 365. A new table needs one tuple here.
- `main.py:3285-3295` builds `ws_server`; `:3313` `providers = ProviderManager(...)`;
  `:3324-3325` `providers.register("deepseek", DeepSeekProvider(ai_config.deepseek_api_key))` only
  when the key is set; `:3748` `ws_server.set_brief_deps(orchestrator, bot, killzones,
  active_instrument)` is the late-injection pattern (`websocket/server.py:433-444`).
- `main.py:2682-2684`: `bar_series = BarSeries(maxlen=bars_cfg.lookback_hours * 60)` and
  `bar_returns_provider`; `:6104-6106` `delta.reset_full_session_cvd()` when the session becomes
  SYDNEY.
- `src/booksmart/ai/providers.py:161-172` `AIResponse(text, provider, model, prompt_tokens,
  completion_tokens, total_tokens, cached_tokens, latency_ms)`. `:446-509`
  `DeepSeekProvider.generate`: default model `deepseek-v4-flash`; the payload's `messages` is
  exactly one system turn and one user turn; `reasoning_effort` goes through
  `_deepseek_reasoning_effort` (`:130-158`, honoured only for `deepseek-v4-*` and
  `deepseek-flash`); **`httpx.AsyncClient(timeout=120.0)`**; a status of 400 or above and a
  non-JSON body raise `RuntimeError`; the returned `model` is the API's own (`data.get("model",
  model)`). `:761-810` `ProviderManager.generate_with_provider(system_prompt, user_prompt, *,
  provider_name, model, temperature, max_tokens, reasoning_effort, top_p, frequency_penalty,
  presence_penalty)` raises when the provider isn't registered, forwards only the set keywords,
  and re-raises on any error with no fallback.
- `src/booksmart/config.py:141-143` `deepseek_api_key` (aliases `DEEPSEEK_API_KEY`,
  `AI_DEEPSEEK_API_KEY`); `:192-193` `brief_provider = "deepseek"`, `brief_model =
  "deepseek-v4-pro"` (the default; production sets `AI_BRIEF_MODEL`); `:209`
  `brief_reasoning_effort = "high"`; `:332` `narrative_enabled: bool = False`.
- `.env.prod` NAMES through `grep -n ... | sed 's/=.*/=<redacted>/'` at 07:07Z:
  `AI_DEFAULT_PROVIDER`, `DEEPSEEK_API_KEY`, `OPENROUTER_API_KEY`, `AI_BRIEF_PROVIDER`,
  `AI_BRIEF_MODEL`, `AI_BRIEF_FALLBACK_MODELS`, `AI_BRIEF_REASONING_EFFORT`, `AI_BRIEF_MODE`,
  `AI_SPECIALIST_*`, `BARS_LOOKBACK_HOURS`, `AI_MECH_DIMENSIONS_ENABLED`, `AI_NARRATIVE_ENABLED`.
  **No `OPENCODE_*` name exists.**
- `Projects/halfhour-chime/halfhour_chime/bias/models.py` (133 lines): `MAX_TOKENS = 24000` (its
  comment: at 8000 about one DeepSeek call in six spent the whole budget thinking and returned
  nothing), `CALL_TIMEOUT_S = 150`, first model `{"label": "DeepSeek V4.1 Flash", "id":
  "deepseek-v4.1-flash", "extra": {"temperature": 0.2}}`. `ask(product, facts_text, leans,
  frame="30m")`: attempts 1 and 2 per model; an attempts entry is one of "{label} attempt {n}:
  {exc}", "{label}: {exc}", "{label}: valid on attempt {n} ({secs:.0f} s)", "{label} attempt {n}
  failed checks ({secs:.0f} s): " + the errors joined with " | ". A failed validation extends the
  messages with the assistant's raw answer and a user turn of `RETRY_TEMPLATE` with the errors as
  "- {e}" lines. The application's tests (`tests/test_bias_candles.py`, `test_bias_validate.py`,
  `test_bias_prompt.py`, `test_bias_models.py`, `test_schedule.py`) are a source of test cases.
- Highest decision number in `docs/work-inventory.md`: `**D628**` (grep, 07:07Z). This plan
  allocates none.
- `information_schema.columns`, 07:10Z: the only tables with a `model` column are
  `staging_specialist_findings` (with `provider`); `signal_attempts` and
  `staging_signal_attempts` carry `micro_model`. No table records the tokens of a model call, so
  the tokens of a bias run can't be measured from stored rows before the first run.

### N16. The delta state, the classifiers, and the candle payload (read 2026-10-05)

- `src/booksmart/indicators/delta/tracker.py:162-170` `TIMEFRAMES` is `5m, 10m, 15m, 30m, 1h, 4h,
  8h` (the mockup's seven); `:178-181` `RETURNS_ONLY_TIMEFRAMES = {"12h", "24h"}` (rows with no
  delta); `:401-417` a timeframe row carries `delta`, `buy_volume`, `sell_volume`, `imbalance`,
  `delta_rate`, `trade_count`, `returns_points`, `returns_pct`, `window_fill_pct`,
  `window_seconds`, `signal_horizon`, `firmness`; `:471-484` the state carries `instrument`,
  `timeframes`, `session_cvd` (resets at each killzone boundary), `full_session_cvd` (the trading
  day's total), `last_price`. `ai/context_engine.py:135` puts it in `ctx["delta"]`.
- **No session price change is in `ctx`** (grep of `context_engine.py` for a session or day open:
  no match). `feeds/bars/returns.py` `BarReturnsProvider.get_returns(window_seconds, *,
  now_epoch)` could give one, and it isn't reachable at the cycle site except through the delta
  tracker's private attribute.
- `ai/mech_dimensions.py:299-374` `classify_cumulative_delta`: a counted verdict is one where
  `axis_r_verdict(name, tf)` isn't None, isn't `below_floor`, and isn't FLAT. Sentences:
  "No timeframe's delta cleared its reward floor.", "Delta and price disagree on {list}.",
  "Delta was rewarded on {n} of {m} timeframes.", "Delta pushed without reward on {n} of {m}
  timeframes." `:985-1024` `_CANDLES_LINE` holds the nine candle sentences; `:1027-1057`
  `classify_candles` defers with `candles_stale` or `candles_incomplete`.
- `indicators/candles/reader.py:80-106` `_candle_dict`: per timeframe `state`, `flow`,
  `start_epoch`, `end_epoch`, OHLC, four shares, `size_ratio`, `range_per_delta`, `prior_*`,
  `at_10d_high`, `at_10d_low`; `:125-155` `build_payload` returns `as_of_epoch`, `relation`,
  `timeframes` (keys `15m`, `30m`, `1h`, `4h`, `daily`) and `sessions`, or `{}` with no 15m candle.
- `signals/repository.py:613-664` `save_staging_specialist_findings(panel, *, latency_ms=None,
  provider=None, model=None, instrument=None) -> int`: 0 when the store isn't ready or on any
  error; one model row per `panel.findings.items()`. Tests that reach the cycle functions:
  `tests/ai/test_mech_bias_cycle.py`, `test_mech_directive_wiring.py`,
  `test_mech_directive_cutover.py`, `test_specialist_shadow_lineage.py`,
  `test_specialist_digest.py`.

### N17. History and the request path (read 2026-10-05)

- `src/booksmart/websocket/history_api.py:81` `DEFAULT_LIMIT = 1000`; `:93` `PAGE_BYTE_BUDGET =
  240 * 1024` (the oldest rows are trimmed past it); `:811-824` `_DomainSpec(model, ts_attr,
  store, normalize, keying, key_attr, cap, date_keyed, product_stamped)`; `:1333-1338`
  `_resolve_key` gives `"{root}%"` for an optional-keyed staging domain, so a root's contracts
  match across a roll; `:1397-1475` `_load_rows` filters `ts < before`, `ts >= since`, the key and
  the domain's own params, newest first, and any exception returns `[]`. `_WIRE_COLUMNS
  ["specialist_findings"]` (`:1015-1034`) lists the same 17 fields the normalizer emits
  (`:715-739`), guarded by `tests/websocket/test_history_specialists.py`. **A new wire field goes
  in both.**
- `websocket/server.py:593, 645` the receive loop awaits `_handle_client_message` inline, so **a
  connection's requests are handled one at a time**. `frontend/src/services/ws/rpc.ts:9`
  `REQUEST_TIMEOUT_MS = 15_000`. So an action that ran the model inside the request would block
  every other request on that connection and time out on the client.
- `server.py:250-271` `_LATEST_ONLY_TYPES`, `:274-297` `_HISTORY_TYPES`, `:689-701`
  `_buffer_message` drops a type in neither: such an event is live-only and is never replayed on
  connect (`MARKET_BRIEF` is in neither).

### N18. The frontend's rules and parts (read 2026-10-05)

- `frontend/DESIGN.md` (294 lines): style through CSS classes that consume tokens, never an inline
  style that reads a variable; type steps `--fs1` to `--fs6` in `rem` (a new `px` font size fails
  `uiScale.cssContract.test.ts`); spacing in `px`; pages use the twelve-column `.grid`; every
  animation inside `prefers-reduced-motion:no-preference`; a `Badge` takes only `bull`, `bear`,
  `neut`; numerals in `--font-mono` with `tabular-nums`.
- `frontend/src/products/format.ts`: `fmtDeltaFull(v)` (always signed with `+` or U+2212,
  thousands separated: the mockup's delta), `fmtSigned(v, decimals)` (the mockup's points),
  `fmtPrice(v, decimals)`; a null draws an em dash.
- `features/intel/IntelPage.tsx` (58 lines): `IntelDashboard({product})` with `useBriefs`, a 1 s
  clock, `SummaryStrip title="INTEL"` with `IntelTabs`, the `LATEST BRIEF` chip and `KillzoneChip`,
  over `BriefsReader`. `IntelPage.test.tsx` asserts `#m-briefs` exists and the chip keys contain
  `LATEST BRIEF`: those assertions describe the page being replaced, so they are superseded with
  it. `intelHistory.test.tsx` covers the `market_briefs` cursor on `useBriefs` and stays with the
  reader.
- `frontend/src/app/sections.ts`: the `intel` section's `description` is 'Briefs reader and the
  specialists cycle.' and its `chips` are ['Market briefs (killzone / daily / weekly)',
  'Specialist cycle']. `DetailRoute.tsx:24` renders `SpecialistsPage` at `intel/specialists`; an
  unknown detail redirects to `/gc/chart`.
- `frontend/src/types/events.ts:593-640`: `AXIS_R_VERDICTS`, `AxisR {verdict, side, below_floor}`,
  `DeltaTimeframeRow` with `axis_r: AxisR | null`.
- `specialists/useSpecialistCycles.ts`: `FINDINGS_LIMIT = 300`, `PANEL_LIMIT = 50`, `MAX_PAGES =
  5`, `PAGE_LIMIT = 1000`; LIVE reads four domains serially; `ds.subscribe(product,
  'MARKET_BRIEF', () => void run(true))`; RANGE pages through `pageRange`.
- Test names under `specialists/` (the superseded list): `CycleTimeline.test.tsx` (DIRECTIVE cell,
  MECH row, opacity scale, not-built state, 24 columns), `PanelNow.test.tsx`,
  `FusionStrip.test.tsx` (pips, co-location, directive count), `SpecialistsPage.test.tsx` (four
  modules and the tab strip, time travel, empty, error, loading), `specialistCycle.test.ts`,
  `useSpecialistCycles.test.tsx`.
- Line counts: `BriefsReader.tsx` 121, `useBriefs.ts` 172, `parseBrief.ts` 133, `format.ts` 11,
  `intel.css` 35, `specialists.css` 108, `CycleTimeline.tsx` 247, `FusionStrip.tsx` 113,
  `HealthTiles.tsx` 68, `IntelTabs.tsx` 29, `PanelNow.tsx` 175, `SpecialistsPage.tsx` 92,
  `specialistCache.ts` 33, `specialistCycle.ts` 396, `useSpecialistCycles.ts` 241.

### N19. More mockup literals (`docs/intel-redesign-mockup.html`, read 2026-10-05)

- `:322` design note: specialist cards show no confidence; everything reads one moment on the New
  York clock.
- `:466` `sgn` uses `+` and U+2212 with thousands separators; `:682-683` `HEAD = {L: 'Longs only',
  S: 'Shorts only', '·': 'Stand aside'}`, `GLY = {L: '▲', S: '▼', '·': '○'}`, `CONF = ['LOW',
  'MEDIUM', 'HIGH']`; `:766-770` `FLOWW`, `LEANW`, `AXR = {REWARDED: '✓ REWARDED', UNREWARDED:
  '~ UNREWARDED', DIVERGENT: '✗ DIVERGENT', FLAT: '·'}`.
- `:650-677` a candle cell is frame, tag, state, flow for `15m` (tag `H12`), `30m` (tag `STATE`),
  `1h`, `4h` (tag `STATE`), `1d`. `:893-910` a delta cell is the frame label, the signed delta,
  "{signed, 1 decimal} pts", and the verdict word; a cell is dim when below the floor or FLAT; the
  last cell is `session` with a delta, a "pts" value and "not scored".
- `:378-410` the delta card's fine line: "per timeframe: the delta, the price change over the same
  window, then the reward check: ✓ rewarded · ~ unrewarded · ✗ divergent. A dim cell is under its
  delta floor: it keeps its word and the card doesn't count it." The candles card's legend: "candle
  state, then flow: ◆ with · ◇ against · · flat, then lean: ▲ up · ▼ down · ○ none".
- `:974-994` generate: the button is off when not live or when any run is in progress; its text is
  `GENERATING…` only on the frame that is running; `:1009-1013` a past close shows "Run on the
  {HH:MM} NY close", no next-run text, and "as of {HH:MM} NY · return to live to generate".
  `:688`, `:726` next-run samples: "next run 11:02 NY, in 25 min", "next run 14:02 NY, in 3 h 25
  min".
- The disclaimer, exact: "Decision support only. Confidence measures how consistently the facts
  agree, not the chance of a winning trade."

### N20. Decisions that firmed up after N14 (not locked until the Decisions section exists)

- **GENERATE NOW is a keyed action that replies at once and runs in a background task**, because a
  connection's requests are serial and the client gives up at 15 s (N17). The result arrives as an
  event. Rejected: running the model inside the request.
- **One new event type, live-only**, in no replay registry; the page reads the history domain on
  every connect. The variant with a RUNNING frame at the start of every run is preferred, so every
  open page shows a run in progress; a stored row carries a terminal status only.
- **Model call parameters**: the provider's own 120 s timeout stays (no change to shared code for
  it), `max_tokens` 24000 and temperature 0.2 as in the application, two attempts with the
  application's retry turns, one model, no fallback chain. A failed run is stored as failed with
  its attempts and its facts.
- **Delta cells**: one entry per tracker timeframe in the tracker's order, plus the trading day's
  total from `full_session_cvd`. **A departure to list:** the mockup's `session` cell also shows a
  "pts" value and no session price change exists at the cycle site (N16).
- **Candle cells**: `15m, 30m, 1h, 4h, daily` (drawn as `1d`) with `state`, `flow`, `lean`.
- **The cells write** sits in `_build_specialist_bias_cycle` just before
  `save_staging_specialist_findings`, inside a guard, because zero rows written aborts the cycle
  (N10) and a cells failure must never do that.
- **The briefs reader** (operator item): the recommendation forming is a route of its own, so no
  logic of another session is deleted by this plan.

### N21. Delta 1: four operator rulings, and the notes they supersede (2026-10-05)

`tasks/intel-redesign-part2-plan-brief-delta-1-2026-10-05.md` (129 lines, read in full twice). The
operator answered section 7 of the brief at 2026-10-05T07:23:02Z. Where the delta and the brief
differ, the delta wins. The four rulings are the operator's; the readings under each are the
dispatching session's.

1. The switch between the two specialist cadences stays, as a real control of how often the backend
   runs the specialists. It opens on the hourly run. Labels "ON THE HOUR" and "EVERY 30m CLOSE".
2. The bias's business logic is copied from the application as it is: the fact sheet, the candle
   states, the prompt, the validation, the model and its route, the frames and their closes, the
   settle delay, and what starts a run. What changes: the reads (the backend's own database layer),
   the key (`OPENCODE_API_KEY` in the product services' environment, an operator step), the candle
   model (the repo's where the two agree), the products (all three run).
3. The briefs reader is removed from the terminal. The backend's brief, its delivery and its rows
   aren't touched.
4. The wording for states the mockup doesn't draw is decided in the plan, in one table, on the test
   "useful and appropriate to a trader in a live session".

**Superseded by these rulings (the notes stay above as written):**

- N14 "Q1 recommendation: keep the hourly run": SUPERSEDED by ruling 1. Its facts stand (what a
  half-hour run through the existing path would do) and they now shape what a 30m run must not be.
- N14 "Model route recommendation: the existing `deepseek` provider and key, one model, no fallback
  chain": SUPERSEDED by ruling 2. The route is the application's (`OPENCODE_URL`, four models).
- N14 "an additive multi-turn keyword on the provider (a prefactor on shared code)": SUPERSEDED.
  The application's own `_chat` carries the turns, so `ai/providers.py` isn't touched by this plan.
- N14 "on the backend's own candle model and repositories" for the whole fact sheet: NARROWED. The
  application's builders are copied; only the four SQL readers are replaced, and the repo's candle
  functions are used where they agree rule for rule (N22).
- N14 "The schedule is a loop task driven by a pure function over `MarketHoursSpec`": NARROWED. The
  loop task stays; the function is the application's `next_refresh` over the application's `CLOSES`.
- N20 "The variant with a RUNNING frame at the start of every run is preferred": SUPERSEDED by the
  variant with no RUNNING frame (N25).
- N20 "Model call parameters ... one model, no fallback chain" and "the provider's own 120 s
  timeout": SUPERSEDED by the application's chain (four models, two attempts, 150 s a call).
- N20 "The briefs reader ... a route of its own": SUPERSEDED by ruling 3.
- N4 "`frontend/src/types/history.ts` holds `CONTRACT_HISTORY_DOMAINS`, generated from
  `contract/ws_contract.json`": WRONG. Both `CONTRACT_EVENT_TYPES` (`types/events.ts:24`) and
  `CONTRACT_HISTORY_DOMAINS` (`types/history.ts:17`) are hand-kept arrays, checked against the
  contract by `frontend/src/services/mock/fixtures/contract.test.ts` (N23).

### N22. The application, second read (`Projects/halfhour-chime/halfhour_chime/`, 2026-10-05)

- `bias/facts.py` (706 lines, read in full). Constants: `PRODUCTS` (ES tick 0.25, t3 7.5, cash
  09:30 to 16:00, 2 decimals; NQ 0.25, 56.25, 09:30 to 16:00, 2; GC 0.10, 9.0, **08:20 to 13:30**,
  1), `VIEWS`, `BARS_LOOKBACK`, `FLOW_WINDOWS`, `PRINTS_WINDOWS`, `STALE_BAR_S`, `STALE_BOOK_S`,
  `SETTLE_S`, `FLAT_FLOW_SHARE`, `BOOK_BALANCE_RATIO`, `PRINTS_MIN_COUNT`, `PRINTS_MIN_NET_SHARE`,
  `NEAREST_ZONES` (values in N1).
- The four SQL readers, which are the only parts a product container can't run:
  - `_resolve_contract(product, ref)`: the instrument matching `^{product}[FGHJKMNQUVXZ][0-9]$` with
    the most volume where `timestamp > ref - 24 hours and <= ref`; returns `instrument`,
    `ref_epoch`, `ref_ny` ('YYYY-MM-DD HH24:MI'), `last_bar_epoch` (the newest bar at or before
    `ref - 1 minute`). No rows raises `BiasUnavailable("No {product} minute bars in the 24 hours
    before the request.")`.
  - `_bars(contract, ref, lookback)`: bars with `timestamp <= ref - 1 minute and > ref - lookback`,
    each with `epoch`, `ny`, `ny_min`, `sess_start` (18:00 New York of the bar's trading day),
    `sess_end` (`sess_start` plus 23 hours on the wall clock), OHLC, `volume`, `bid_volume`,
    `ask_volume`. **No filter on `source`.**
  - `_book(contract, ref)`: the newest `liquidity_key_levels` SNAPSHOT timestamp at or before
    `ref`, the rows within the 5 s before it with `avg_volume > 0`, ordered by `price_zone`:
    `epoch`, `role`, `price_zone`, `bucket_start`, `bucket_end`, `avg_volume`, `max_volume`,
    `persistence_pct`, `trend`.
  - `_prints(contract, ref, minutes)`: `large_trade_alerts` with `ts <= ref and ts > ref - minutes`,
    ordered by `ts`: `epoch`, `ny_hm`, `side`, `trade_volume`, `price`, `threshold_contracts`.
- The pure parts: `Bar` (with `delta = bid_volume - ask_volume`), `_px`, `_signed`, `_pct`,
  `_flow_lean`, `_hm`, `_add_minutes`, `_aggregate`, `_candles(bars, timeframe, cutoff)` (bucket by
  `(sess_start, (epoch - sess_start) // step)`, `end = min(start + step, sess_end)`, skip a candle
  whose `end > cutoff` or with fewer than `MIN_COVERAGE * expected` bars), `_day_candles`,
  `_window`, `Context` (`product, contract, sheet, ref, d, t3, ref_epoch, bars, price, last,
  sess_start, session, prior, by_epoch, cash_lo, cash_hi, phase, cutoff, bar_age`, and `dist`),
  `_context` (`bar_age = ref_epoch - (last_bar_epoch + 60)`; over `STALE_BAR_S` raises
  `BiasUnavailable("The newest {contract} minute bar is {bar_age // 60} minutes old. The market is
  closed or the feed is down, so there is no bias to give.")`; `phase` is "cash session", "after
  the cash close" or "overnight session"; `cutoff = ref_epoch - SETTLE_S`), and the fact builders
  `_status_fact`, `_candle_fact`, `_forming_candle`, `_relation`, `_candles_30m`, `_candles_4h`,
  `_flow_facts`, `_book_facts`, `_prints_facts`, `_level_facts`, and `build` (order S, C, F, B, P,
  L). The text templates are in the file; the port copies them character for character.
- The file has a command line: `python -m halfhour_chime.bias.facts <product> [as_of] [frame]`
  prints the rendered sheet (`as_of` like `2026-09-28 19:30:00+00`).
- **`bias/candles.py` (114 lines) against `src/booksmart/indicators/candles/model.py` (212
  lines).** They agree rule for rule on the nine thresholds (`STRONG_BODY_SHARE` 0.60,
  `SMALL_BODY_SHARE` 0.25, `DEFENDED_WICK_SHARE` 0.50, `PUSHBACK_WICK_SHARE` 0.33,
  `CLOSE_HIGH_SHARE` 0.67, `CLOSE_LOW_SHARE` 0.33, `FLOW_FLAT_SHARE` 0.02, `MIN_COVERAGE` 0.5,
  `SIZE_LOOKBACK` 10), `_UP`, `_DOWN`, `shape_of`, the classifier, `flow_state`, `lean_of` and
  `size_ratio`. **The differences:**
  1. The classifier's name: `classify` in the application, `classify_candle` in the repo.
  2. `RELATION` in the application maps a lean pair to `(state, words)`; `_RELATION` in the repo
     maps it to the state only. The nine word strings exist only in the application.
  3. The `Candle` shape: the application's is `(start, end, open, high, low, close, volume, delta,
     bar_count, expected_bars)` with New York "HH:MM" labels held beside it; the repo's is
     `(timeframe, start_epoch, end_epoch, open, high, low, close, volume, delta, bar_count)`.
  4. The repo's `aggregate(bars, timeframe, start_epoch, end_epoch)` reads `bid_volume` and
     `ask_volume` from each bar and applies the coverage rule itself.
  5. The repo has `relate`, `range_per_delta`, `build_candles`, `build_day`, `TIMEFRAMES`, which
     the application's fact sheet doesn't use.
- `bias/models.py` (133 lines, read in full): `OPENCODE_URL =
  "https://opencode.ai/zen/go/v1/chat/completions"`, `API_KEY_ENV = "OPENCODE_API_KEY"`,
  `MAX_TOKENS = 24000`, `CALL_TIMEOUT_S = 150`, `USER_AGENT = "halfhour-chime/1.0 (bias page)"`,
  `SESSION_PREFIX = "halfhour-chime-bias-"`, `MODELS` in fallback order, each with `extra
  {"temperature": 0.2}`: DeepSeek V4.1 Flash `deepseek-v4.1-flash`, Qwen 3.7 Plus `qwen3.7-plus`,
  GLM 5.3 Flash `glm-5.3-flash`, MiMo 2.6 Flash `mimo-v2.6-flash`. `_chat(model, messages, key,
  session)` is a synchronous `urllib.request` POST with the headers `Authorization: Bearer`,
  `Content-Type`, `Accept`, `User-Agent`, `x-opencode-session`. Error strings: `HTTP {code}:
  {detail[:300]}`, `no response: {exc}`, `response has no message content`, `empty answer,
  finish_reason {reason}` with " (it ran out of tokens while thinking)" where it applies. `ask`
  with no key returns `{"answer": None, "model": None, "attempts": ["OPENCODE_API_KEY is not
  set."]}` and makes no network call. The returned `model` is the LABEL. Worst case: 4 models x 2
  attempts x 150 s = 1,200 s.
- `bias/service.py` (41 lines): `run(request, as_of=None, frame=None)` returns `{"error":
  str(exc)}` on `BiasUnavailable`, else `{"facts": sheet.render(), "timeframe": wanted, **answer}`.
- `alerts.py:14-103`: `EXCHANGE_TZ = ZoneInfo("America/New_York")`; `CLOSES = {"30m":
  tuple(range(0, 24*60, 30)), "4h": tuple(hour*60 for hour in (2, 6, 10, 14, 17, 22))}` (minutes
  after New York midnight); `SETTLE_SECONDS = 150`; `next_refresh(now, frame,
  settle_seconds=SETTLE_SECONDS)` returns the first `close + settle` strictly after `now`, searching
  today and tomorrow on the New York clock. **`CLOSES["30m"]` holds all 48 half hours; nothing in
  it knows the daily break or the weekend.**
- `app.py:778-839`: `_arm_bias_auto`, `_bias_auto_tick` (when `now >= due`, re-arm with
  `next_refresh(now, frame)` and call `_auto_bias_run(frame)`, which queues behind a run in
  flight). `settings.py:48-49`: `"bias_auto_30m": True`, `"bias_auto_4h": True`.
- The application's test files and counts, the source of the port's cases:
  `tests/test_bias_candles.py` 4, `test_bias_models.py` 12, `test_bias_prompt.py` 9,
  `test_bias_validate.py` 10, `test_schedule.py` 16, `test_alerts.py` 17, `test_bias_page.py` 14.
  **There is no test file for `facts.py`.**

### N23. The frontend, second read (2026-10-05)

- `frontend/src/features/intel/`, 25 files: `IntelPage.tsx`, `IntelPage.test.tsx`,
  `BriefsReader.tsx`, `useBriefs.ts`, `parseBrief.ts`, `parseBrief.test.ts`, `format.ts`,
  `intel.css`, `intelHistory.test.tsx`, and under `specialists/`: `SpecialistsPage.tsx`,
  `SpecialistsPage.test.tsx`, `PanelNow.tsx`, `PanelNow.test.tsx`, `FusionStrip.tsx`,
  `FusionStrip.test.tsx`, `CycleTimeline.tsx`, `CycleTimeline.test.tsx`, `HealthTiles.tsx`,
  `IntelTabs.tsx`, `specialistCycle.ts`, `specialistCycle.test.ts`, `specialistCache.ts`,
  `useSpecialistCycles.ts`, `useSpecialistCycles.test.tsx`, `specialists.css`. Importers from
  outside the feature: `frontend/src/app/SectionRoute.tsx:11` (`IntelPage`) and
  `frontend/src/app/DetailRoute.tsx:9` (`SpecialistsPage`), and no other.
- `frontend/src/app/DetailRoute.tsx` (26 lines): `:24` `if (section === 'intel' && detail ===
  'specialists') return <SpecialistsPage />;`, the import at `:9`, the doc comment at `:11-14`.
  `frontend/src/app/router.tsx:72` `<Route path="/:product/:section/:detail" ...>`.
- `frontend/src/app/sections.ts:101-109`: the `intel` entry, `description: 'Briefs reader and the
  specialists cycle.'`, `chips: ['Market briefs (killzone / daily / weekly)', 'Specialist cycle']`.
- `docs/intel-redesign-mockup.html:272-341`: the banner (`:289-304`, mockup-only) holds
  `Mockup controls · specialist runs` and `#modeSeg` (`role="group"`, `aria-label="Specialist run
  cadence"`, buttons `data-mode="hour"` "ON THE HOUR · TODAY" pressed and `data-mode="half"`
  "EVERY 30m CLOSE · PLANNED") and `#dimSeg`. The strip (`:306-318`): `<h1>INTEL</h1>`, a grow, the
  `#viewing` chip, the stepper (`#prev`, `#cycT`, `#next`), `#cycS`, `#live` "LIVE", a `KZ` chip.
  The bias head (`:327-336`): `<h2>BIAS</h2>`, a chip `GC` / `GCZ6`, `#frameSeg` (`aria-label="Bias
  frame"`), a `PLANNED` tag (mockup-only). The design note at `:322` says the tabs are gone and
  "this is the whole Intel page".
- `frontend/src/services/mock/fixtures/contract.test.ts` (195 lines): `[...CONTRACT_EVENT_TYPES,
  ...contract.terminal_unused.events]` must equal the contract's event keys, and the same for
  `CONTRACT_HISTORY_DOMAINS` with `terminal_unused.history`; for every `CONTRACT_EVENT_TYPES` entry
  the mock's `buildEvent` must carry exactly the contract's keys; for every
  `CONTRACT_HISTORY_DOMAINS` entry `getMockHistory(domain, 'gc', {limit: 5})` must return at least
  one row whose keys EQUAL the contract's field list. The tests "the terminal declares no signal
  event" and "... no signal history domain" are part 1's pattern for a removed surface.
  **Consequences:** a field added to a contract domain the terminal reads forces the mock row in
  the same phase; a new event or domain can sit in `terminal_unused` through the backend phases and
  move into the frontend's lists, with a mock fixture, in the frontend phase.
- Files under `frontend/src` that name `MARKET_BRIEF`, `market_briefs`, `staging_market_briefs`,
  `mech_directives`, `get_brief`, `generate_brief` or `list_briefs`, by count: `types/history.ts`
  4, `types/events.ts` 3, `features/intel/useBriefs.ts` 10, `specialists/useSpecialistCycles.ts` 8,
  `useSpecialistCycles.test.tsx` 21, `SpecialistsPage.test.tsx` 3, `specialistCycle.ts` 1,
  `specialistCycle.test.ts` 1, `CycleTimeline.tsx` 1, `intelHistory.test.tsx` 6, `BriefsReader.tsx`
  2, `services/ws/latestFrameCache.ts` 1, `services/ws/topics.test.ts` 1, `services/ws/topics.ts`
  1, `services/mock/orchestrator.ts` 1, `services/mock/history.ts` 18,
  `services/mock/fixtures/events.ts` 3, `services/datasource/MockDataSource.ts` 7.

### N24. Backend shapes and test patterns (read 2026-10-05)

- `tests/test_migration_0047_schema.py` (87 lines): loads the migration by path, and has five
  tests (`test_upgrade_adds_the_column_where_the_model_resolves`,
  `test_downgrade_drops_the_column_from_the_same_schema`, `test_the_model_declares_the_column`,
  `test_the_column_is_nullable_jsonb_in_both_places`, `test_it_chains_onto_the_current_head`). The
  pattern for the new migration's test. `alembic/versions/0047_narrative_shadow_envelope.py` is 41
  lines.
- `tests/ai/test_mech_bias_cycle.py`: stubs `_StubContextEngine` (`build_context` returns
  `{"instrument": instrument}`), `_StubPromptBuilder`, `_StubProvider`, `_StubRuntime`;
  `_orchestrator(*, mech_dimensions_enabled, runtime)`; the fixture `_init_bd(bd_session)`;
  `_run_cycle(o)` runs `o._build_specialist_bias_cycle("GCZ6:COMEX", source_killzone="NY_AM",
  cycle_mode="live_bias")`; `_answering_ctx()` builds a `ctx["delta"]["timeframes"]` entry from the
  reward floors. The arrangement for a test of the cells write. `tests/ai/test_specialist_digest.py`
  calls `signal_repository.save_staging_specialist_findings(...)` directly.
- `src/booksmart/core/booksmart_data.py:55` `@compiles(JSONB, "sqlite")`: a JSONB column works on
  the in-memory store that `bd_session` gives a test.
- `src/booksmart/feeds/bars/series.py:25-50`: `SOURCE_LIVE = "live"`, `SOURCE_HISTORY =
  "history"`; frozen `Bar(epoch, open, high, low, close, volume, bid_volume, ask_volume,
  num_trades, source)`. `indicators/liquidity/historical_levels.py:53` `_LEVEL_TAPES =
  (SOURCE_LIVE, SOURCE_HISTORY)`; `:544` `_trading_date_window_utc(d, market_hours=None) ->
  tuple[datetime, datetime]`. `killzones/scheduler.py:98` `recent_trading_dates(n, *, now=None)`.
- `core/models.py:131-153` `LiquidityKeyLevelModel`: `price_zone`, `bucket_start`, `bucket_end`
  Numeric(12,4); `avg_volume`, `max_volume` Integer; `persistence_pct` Numeric(4,3); `role`,
  `event_type`, `trend` Text. `:615-624` `LargeTradeAlertModel`: `ts`, `instrument`,
  `threshold_contracts` Integer, `trade_volume` Integer, `side`, `price` Numeric(12,4), `trade_id`.
  A Numeric comes back as `Decimal`; the application's builders call `float()` on every value
  except the prints cluster key `(ny_hm, side, price)`, which the application builds from psql's
  text. The port's loader converts to `float` at the read, so the key compares numbers.
- Git and worktrees, 07:18Z to 07:38Z: HEAD was `d0b3a520` at 07:18:35Z, `7f84347a` at 07:31:45Z,
  `943f072a76ef525271f5ef48aa7bf12dd5bf34da` at 07:38:33Z. `git merge-base --is-ancestor c3786f9a
  HEAD` printed that part 1's merge is an ancestor. `git diff --stat bab53de5 HEAD -- src tests
  frontend docs/intel-redesign-mockup.html alembic` at 07:38Z: three files, all under
  `frontend/src/components` and `frontend/src/features/chart` (commit `51a49d5a`), so citations
  against `bab53de5` hold for every file this plan cites. Worktrees on D:
  `/d/bs-worktrees/bs-heatmap-look`, `/d/bs-worktrees/bs-news-marks`.

### N25. What a specialist run is today, and every reader of what it writes (read 2026-10-05)

- `src/booksmart/main.py:4159-4233` `generate_bias_brief(*, source_label, trigger_source,
  is_catch_up=False, is_refresh=False, broadcast=True, anchor_iso=None) -> int | None`. Runs inside
  `async with brief_generation_lock:`. Calls
  `specialist_shadow_orchestrator.generate_specialist_live_bias(active_instrument,
  source_killzone=source_label, session=..., monitoring=monitoring, previous_daily=...)`, then
  `_publish_market_brief_result(build.brief_result, ...)`, and only `if brief_id is not None:
  orchestrator.install_live_specialist_bias(build.snapshot)`. **The snapshot the signal path reads
  is installed here and nowhere else.**
- `main.py:4814-4863` `generate_hourly_brief`: skips when `not active_market_hours.is_open(now)`
  and when the last brief is under 300 s old; label `H_OPEN` or `H{HH}`. `:5199-5210` its cron,
  `scheduler.add_cron_job(generate_hourly_brief, hour=_HOURLY_MARKET_BRIEF_CRON_HOURS, minute=0,
  job_id="hourly_market_brief")`. `:5217-5250` `_periodic_live_bias_catch_up` returns when the
  market is closed, when `brief_generation_lock.locked()`, or when the installed snapshot is
  current; it keys on the INSTALLED snapshot. `:3905-3910` `_publish_market_brief_result` publishes
  `MarketBriefEvent`. Readers of the installed snapshot: `:5225`, `:5989`, `:6553`, `:6770`.
- `src/booksmart/ai/orchestrator.py:2650` `_build_specialist_bias_cycle(self, instrument, *,
  source_killzone, session=None, monitoring=None, cycle_mode, previous_daily=None) ->
  SpecialistBiasCycleBuild | None`. Two halves.
  - **The panel half, `:2677-2750`**: `cycle_id`, `log_scope`, `ctx = await
    self.context.build_context(instrument)`, `cycle_now`, `ladder`, the panel (LLM when
    `specialist_enabled`, else `_build_mech_panel` with `panel_provider, panel_model = "mech",
    "mech-dimensions-v1"`), the counters, `findings_written = await
    _repo.save_staging_specialist_findings(panel, latency_ms=..., provider=..., model=...,
    instrument=instrument)` (**zero rows aborts the cycle**, `:2717-2723`), `effective_panel,
    findings_parity = self._apply_mech_dimensions(...)`, `fusion = fuse_panel(...)`,
    `save_staging_fusion_panel(fusion, cycle_id=cycle_id, cycle_mode=cycle_mode,
    instrument=instrument, findings_parity=..., findings_in_force=...)` (a negative return aborts).
  - **The directive half, `:2752-2939`**: gauges, `render_panel_block`, the mech directive,
    `generate_brief_result` (no model call under `mech` mode unless the narrative is on),
    `validate_directive`, `save_staging_market_brief`, `_persist_mech_directive_row`, the returned
    `SpecialistBiasSnapshot`.
  - `generate_specialist_live_bias` (`:2941-2965`) passes `cycle_mode="live_bias"` and then marks
    the cycle complete. `generate_specialist_shadow_cycle` (`:2967+`) is a separate inline pipeline
    with `cycle_mode="shadow_compare"`, and returns None unless the LLM specialists are enabled.
  - `SpecialistBiasCycleBuild` at `:373-384`. `AIOrchestrator.__init__` takes `event_bus` (`:427`)
    and publishes with `await self.event_bus.publish(SignalUpdated(...))` (`:1260`).
- `src/booksmart/core/event_bus.py:60-86`: `publish` catches a synchronous handler's exception and
  logs it (`:74-75`), awaits async handlers and logs theirs (`:81-86`). **A raising subscriber
  never propagates to the publisher**, so a new publish inside the cycle needs no guard of its own.
- `src/booksmart/core/types.py:833` `SignalUpdated`, `:861-867` `MarketBriefEvent(content,
  timestamp, brief_id=None, is_weekly=False)`: where a bus event that the orchestrator publishes
  lives. `src/booksmart/websocket/serializers.py:1005-1041` `KillzoneUpdate` with `@register`: the
  pattern for an event class and its serializer (`eventType`, `ts`, camelCase fields).
- The settings store. `core/booksmart_data_models.py:696-712` `UserSettingModel`
  (`booksmart_data.user_settings`: `key` Text primary key, `value` JSONB, `updated_at`).
  `websocket/history_api.py:1578-1612` `get_settings(msg)` (reads `msg["keys"]`, returns
  `{"entries": {...}}`, empty on any error) and `set_settings(msg)` (non-empty `entries`, a size
  cap, `session.merge(UserSettingModel(...))`, returns `{"saved": n}`). `websocket/server.py:1578-
  1586` routes both. `frontend/src/services/settingsSync.ts` is the client (`ui.v1`, `drawings.v1`).
  One table, shared by the three product processes.
- `src/booksmart/signals/repository.py`: `save_staging_fusion_panel` takes `cycle_mode: str | None`
  (`:687`) and writes `cycle_complete=False` (`:738`); `mark_specialist_cycle_complete` `:921`;
  `summarize_staging_specialist_findings(since, *, instrument=None)` `:1081-1230` counts
  `findings_total`, `panels` (every panel row), `complete_cycles` (`cycle_complete IS TRUE`) and
  `briefs`; `load_specialist_lineage(cycle_id)` `:1411-1513` reads by `cycle_id`.
  `core/booksmart_data_models.py:248-249` `cycle_mode` Text nullable, `cycle_complete` Boolean
  nullable. `websocket/history_api.py:759-760`: the fusion row's wire shape already carries
  `cycle_mode` and `cycle_complete`.
- **In `src/`, the staging tables are read only by `history_api.py`, `signals/repository.py` and
  the digest. The signal path reads the in-memory snapshot.** `orchestrator.py:2849` writes
  `self._latest_shadow_canonical_brief`; a grep over `src/` found its init (`:612`) and two writes
  (`:2849`, `:3181`) and no reader.
- `src/booksmart/monitoring/specialist_findings_digest.py` (168 lines): the daily digest prints
  `findings: {total} (degraded {n})`, `G1 well-formed`, `panels: {n}  briefs: {n}`, `G2
  directive-match`; it posts only when a staging thread id is non-zero, else it logs.
- Offline readers under `scripts/`: `candle_replay.py:68-73` filters `p.cycle_mode = 'live_bias'`;
  `signal_review_dossiers.py:170-186` `load_panels(since)` indexes every panel row with
  `index_latest_before(rows, "instrument", "_at")`, and `:189-201` `load_findings` groups by
  `panel_id`; `score_dimension_states.py:41-47` scores every finding since a date;
  `failed_auction_census.py:545-547` reads `liquidity` findings; `replay_mech_directive.py:71-81`
  reads all three tables by `cycle_id`; `etl_options_db.py:109-116`. `Glob
  tests/**/*signal_review*` found no test file (a missing test file by that name, not proof that
  nothing tests the script).

### N26. Decisions formed 07:38Z to 07:52Z: the half-hour run, the cadence, the live trigger

- **A half-hour specialist run is the panel half of the cycle and nothing else.** Context, panel,
  findings write (with the cells), the mech swap, the fusion, and the fusion write with
  `cycle_mode = "half_hour"`. No directive row, no staging brief row, no `market_briefs` row, no
  `MarketBriefEvent`, nothing to Telegram, not marked complete, and **not installed**, so the
  signal slots keep reading the hourly snapshot. Mechanics: a prefactor extracts `:2677-2750` into
  a method that returns a frozen record of the locals the directive half needs (`cycle_id`,
  `log_scope`, `ctx`, `cycle_now`, `ladder`, `panel`, `effective_panel`, `fusion`,
  `panel_latency_ms`, `degraded_count`, `call_count`, `cache_hit_count`, `retry_total`) or None;
  a new public method runs it alone; a cron at minute 30 in `main.py` beside the hourly one skips
  when the market is closed, when the cadence isn't `half`, or when `brief_generation_lock` is
  held, and otherwise runs under that lock.
  - Rejected: the full `generate_bias_brief` path with `broadcast=False` (it saves a
    `market_briefs` row, publishes `MarketBriefEvent`, and replaces the snapshot the signal slots
    read: the live emission path, which the operator hasn't ruled on).
  - Rejected: the whole cycle function with its result discarded (a directive row and a staging
    brief row every half hour that governed no slot, and a model call per run if the narrative is
    ever on).
  - Rejected: a `panel_only` flag with an early return (a return type that changes by flag, and a
    new branch inside the function on the live path).
  - Rejected: a copy of the 70 lines (two pipelines that drift).
  - Rejected: a separate table for half-hour runs (a second store of one fact; the page would read
    two domains for one grid).
- **The catch-up job needs no change**: it keys on the installed snapshot, which a half-hour run
  never touches.
- **What the 30m setting changes for each reader.** The fusion: one more fused row per hour, same
  function, same weights. The directive: nothing (none is built at :30). The signal path: nothing
  (it reads the installed snapshot). The brief and Telegram: nothing. The terminal: the half-hour
  read is drawn. The daily digest: `findings` and `panels` rise while `briefs` and
  `complete_cycles` don't, so `panels` stops equalling `briefs` on that line.
  `candle_replay.py`: nothing. `signal_review_dossiers.py`: its latest-before fallback could
  attribute a signal to a half-hour panel that the signal path never read. `score_dimension_states`
  and `failed_auction_census`: twice the sampling density while the switch is on, separable only by
  joining a finding to its fusion row on `cycle_id`. `replay_mech_directive.py`: a half-hour cycle
  has no staging brief to diff.
- **The cost of a 30m run, from N8 and N11**: no model call today (36 of 36 directives `brief_mode
  = mech`; every finding row `provider = mech`); a whole cycle averaged 0.1 s (ES), 0.4 s (GC),
  0.5 s (NQ), maxima 0.6, 3.8, 4.1 s, and the panel half is part of that; seven finding rows and
  one fusion row per run; 23 extra runs per product per full session. If `AI_SPECIALIST_ENABLED`
  were turned on, the panel half would call the LLM panel at :30 as well: a risk to state.
- **The cadence setting**: a row in `booksmart_data.user_settings` (no migration), one per product
  root, values `hour` and `half` (the mockup's `data-mode` values). Per product, because the control
  sits on a product's page and each process reads its own row. Two keyed actions validate it,
  the same mechanism as the bias request. Any read error, missing row or unknown value means
  `hour`. Rejected: the client's plain `set_settings` (no validation where a behaviour-changing
  value enters, and the client would compose another product's key); an in-memory value (reverts on
  a restart); an environment variable (not switchable from the page); one setting for all three (a
  switch on the GC page would change ES and NQ unseen).
- **The page's live trigger** is a new live-only event published by the extracted panel stage right
  after the fusion row is stored, one site that covers the hourly, catch-up, manual and half-hour
  runs. Rejected: keeping `MARKET_BRIEF` as the trigger (a half-hour run emits none, and the briefs
  surface leaves the terminal), polling, and two publish sites in `main.py`.
- **The strip's run word comes from the fusion row's `cycle_mode`**, not from the run's minute as
  the mockup's sample logic does: a catch-up run off the hour is an hourly-kind run.
- **The control sits in the strip**, after the `INTEL` title, in the slot `IntelTabs` holds today.
  Rejected: the Cycles head (two segmented switches side by side read as one), and a new head row
  over the specialist cards (an element the mockup lacks).
- **The grid across a switch**: cells merge by run identity, and a column shows the read in force
  at its close, so an hourly run spans two 30m columns and a half-hour run one. At the 1H and 4H
  grains a :30 run that falls between columns isn't drawn. One load covers the 4H window (24
  four-hour closes back, about six calendar days across a weekend) through the existing paging,
  and the three grains are derived from it.

### N27. The mockup's two columns, and the frontend lines the deletions touch

- `docs/intel-redesign-mockup.html:326-373` `aside.biascol`: the bias head, `section.panel.bias`
  with the `.hd` (`#bFrame`, `#bHint`), `.genrow` (`#gen` "GENERATE NOW", `#gstat`, `#bNext`),
  `#bVerdict` (`#bHead`, the pips `#bPips`, `#bConf`), `#bSince`, `#bLive` (`#bSum`, the fold
  "Reasoning" with "Reasons for", "Reasons against", "What would change it", the byline `#bBy`,
  the disclaimer, the fold "Facts"), `#bPast`. `:375-453` `div.main`: `#specs` (four cards), the
  `cumulative_delta` panel (`#dState`, `#dChip`, `#dCount`, `#dOne`, `#dcells`), the `candles`
  panel (`#candState`, `#candChip`, `#candVote`, `#cc`, `#h12`), the `Fusion` panel ("long · short
  · dominant · dimensions · flow" and the chip `mech-dimensions-v1`), the `Cycles` panel
  (`#grainSeg` "Cycle frame": `4H`, `1H` pressed, `30m`; `#span`; `#tl`; the legend; "Deferred in
  view"). The right column has no head row.
- Exact lines the brief surface holds outside `features/intel/`:
  `frontend/src/types/events.ts:37` (`'MARKET_BRIEF'`), `:252-253` (`interface MarketBriefEvent`),
  `:549` (the event map entry); `frontend/src/types/history.ts:42` (`'market_briefs'`), `:47`
  (`'staging_market_briefs'`), `:48-49` (`'mech_directives'` and its comment);
  `frontend/src/services/mock/orchestrator.ts:44`;
  `frontend/src/services/datasource/MockDataSource.ts:38-40`, `:190-195`, `:263`;
  `frontend/src/services/mock/history.ts:34`, `:47-53`, `:91-101`, `:131-135`, `:153-161`, `:549`,
  `:624-662`; `frontend/src/services/ws/latestFrameCache.ts:20` (a comment);
  `frontend/src/services/ws/topics.ts:48` (`intel: ['MARKET_BRIEF']`);
  `frontend/src/services/ws/topics.test.ts:103`;
  `frontend/src/services/mock/fixtures/events.ts:410-412`, `:1138`.
- `react-markdown` is imported only by `features/intel/BriefsReader.tsx:10`; declared at
  `frontend/package.json:44`; listed at `frontend/knip.json:4-6` under `ignoreDependencies`.
- `frontend/package.json:21-22` `headless:p9` and `headless:p12`;
  `frontend/scripts/headless-p9.mjs` checks only `/gc/intel` and `#m-briefs`;
  `frontend/scripts/headless-p12.mjs` checks only `/gc/intel/specialists`. Both test only what
  this plan removes.
- `ageLabel` at `features/intel/format.ts:2` is imported only by `IntelPage.tsx:16` and
  `BriefsReader.tsx:14`. `HedgingStrip.tsx:61` and `options/modules/HealthModule.tsx:15` have their
  own local functions of that name. `features/flow/regimeTransition.ts:146` cites it in a comment.
- Patterns the page reuses: `useMarketState()` returns `{open, phase, resumesAt, name, ts, stale}`
  and `marketStripProps(m)` feeds `SummaryStrip` (the MARKET CLOSED and SCHEDULED BREAK
  treatment); `frontend/src/products/tradingCalendar.ts` has `isOpenIgnoringBreaks(cal, ms)`,
  `lastCloseMs`, `stepBackTradingDates`, `presetRange`; `products/tradingDay.ts` has `etFields`
  and `etWallClockToMs`; `MarketCalendar` is at `types/hello.ts:20`; the test double
  `makeDs(rowsByDomain, initialState)` with `emit`, `requestCount`, `setFailing`, `hold`,
  `release`, `setConnState`, and `wrapper(ds)`, are in `useSpecialistCycles.test.tsx`.
- `src/booksmart/products/base.py:20-196` `MarketHoursSpec`: frozen; `tz`, `open`, `close`,
  `daily_break`, `holidays`, `holiday_names`, `extra_breaks`, `cash_session`; `is_open(now_utc)`
  is False on a holiday date, on Saturday, on Friday at or after `close`, on Sunday before `open`,
  inside `daily_break` on Monday to Thursday, and inside any `extra_breaks` window.

### N28. The port's layout, the candle functions, and the parity proof (07:38Z to 07:52Z)

- `src/booksmart/indicators/candles/model.py:173-212`, re-read against the application's
  `bias/candles.py:98-114`: `flow_state(candle, shape)`, `lean_of(state)` and `size_ratio(candle,
  prior)` have the same rules in both files. The repo's functions read `candle.volume`,
  `candle.delta`, `candle.high`, `candle.low` only, so they accept any object with those fields.
  The repo's `shape_of` and `classify_candle` read `open`, `high`, `low`, `close` and the shape.
  **So the port imports `shape_of`, `classify_candle`, `flow_state`, `lean_of`, `size_ratio` and the
  threshold constants from the repo, and carries only what the repo lacks: the application's
  `Candle` shape (with `expected_bars` and the New York labels) and the nine `RELATION` word
  strings.** `relate` in the repo returns the state only, so the port's table of words is keyed on
  the same lean pair and a test pins that its states equal the repo's `_RELATION` through `relate`.
- **Layout of `src/booksmart/outlook/`**: `facts.py` (the pure builders and `FactSheet`),
  `loader.py` (the async reads, the conversion to `float`, the per-bar session fields),
  `prompt.py`, `validate.py`, `models.py`, `schedule.py`, `store.py`, `service.py`; the model
  class `OutlookRunModel` in `core/booksmart_data_models.py`.
- The application computes `ny`, `ny_min`, `sess_start` and `sess_end` in SQL. The port computes
  them in Python from `MarketHoursSpec.tz`, `open`, and the start of `daily_break`; the
  application's `sess_end = sess_start + 23 hours` on the wall clock equals the start of the daily
  break for all three products (N11 measured the three specs).
- **The parity proof.** A capture tool kept under `tasks/` (it isn't in the image; `scripts/` is),
  run once on the host by the dispatching session with the application's folder on its path. It
  wraps the application's `halfhour_chime.bias.data.query` to record each reader's rows while it
  calls `facts.build(product, as_of, frame)`, and writes fixtures under `tests/fixtures/outlook/`
  for `gc_30m`, `gc_4h` and `es_30m` at a fixed `as_of` on an open market. Two tests read them:
  the port's builder over the captured rows must render the captured sheet (the one whole-object
  comparison in the plan, because the sheet's text IS the contract with the application; the
  failure message names the first line that differs), and the port's session-field function must
  give the captured `ny`, `ny_min`, `sess_start`, `sess_end` for every captured bar. Beside them:
  boundary assertions written by hand (a flow share at 2%, a book ratio at 1.5, three prints at a
  20% net share, the head line, the two unavailable sentences).
  - Rejected: importing the application in a test (the product would depend on the application's
    folder, which the brief forbids). Rejected: no fixture, hand cases only (the templates are
    about 40 strings; a port that drifts in one string passes hand cases that don't name it).
  - Running the capture is a read-only measurement on the host (`docker exec psql` through the
    application's own reader). It is the dispatching session's step, because it needs an open
    market and the application's folder, and this run may not execute it under the host's memory
    limit on what a planner runs.

### N29. Store rules, migrations and the phase order (07:38Z to 07:52Z)

- **Every bias run that starts is stored**, whatever started it and however it ended: one rule.
  The live card shows the newest stored run for the frame. A run on demand is marked "on demand"
  and stays out of the grid and the since line. A scheduled run with no valid answer, or an
  unavailable one, draws a defer cell; a close with no row draws a blank cell.
- **Two migrations, each landing with the code that uses it**: the `cells` column on the findings
  table, then the `outlook_runs` table. Numbered from the alembic head at the go: `ls
  alembic/versions` at 07:52Z shows `0049_news_items_event_time_utc.py` as the newest file, so
  they are `0050` and `0051` unless the head moves first. Each gets a schema test on the
  `test_migration_0047_schema.py` pattern.
- **Six phases**: (1) the cells stored with each specialist run; (2) the `outlook` package: the
  port, the fixtures, the store; (3) the bias schedule, the WebSocket surface and the wiring in
  `main.py`; (4) the prefactor of the cycle, the half-hour run, the cadence and the cycle event;
  (5) the frontend's data layer and components, unrouted; (6) the page swap with the deletions.
  The page is unchanged through phases 1 to 5 and whole after phase 6. A brand-new module's red
  state is a collection error (`ModuleNotFoundError`), and the plan says so beside each such step.
- Git at 07:52:09Z: HEAD `4e04f5401d7621ebf178c967a27e96823ec619b1`. `git diff --name-only
  bab53de5 HEAD -- src tests frontend docs/intel-redesign-mockup.html alembic` lists seven files:
  `frontend/src/components/KitchenSink.tsx` and six under `frontend/src/features/chart/`. None is a
  file this plan cites.

### N30. Measurements taken 07:55Z to 08:00Z (2026-10-05)

- Six days of `booksmart_data.staging_specialist_findings` (`generated_at > now() - interval '6
  days'`): ESZ6, GCZ6 and NQZ6 each 693 rows in 99 cycles, the oldest at 2026-09-29 08:00Z; the
  average wire row (the JSON of the 17 wire fields) is 549, 551 and 551 bytes. So a 240 KB page
  holds about 436 finding rows today. Arithmetic, not measured: with cells on two of the seven rows
  (about 143 bytes more on average) a page holds about 354 rows, and four sessions at the half-hour
  cadence are at most about 1,288 rows, under four pages, inside `MAX_PAGES = 5`. A truncated load
  loses the OLDEST rows, which draw as blank columns.
- The fixture as-of, `2026-10-02 14:02:30+00` (Friday 10:02:30 New York, a close of both frames).
  Newest SNAPSHOT at or before it: ESZ6 13:59:27, GCZ6 13:58:51, NQZ6 13:54:17, all inside the
  application's 900 s. Prints in the four hours before it: ESZ6 196, GCZ6 19, NQZ6 22. Minute bars
  over the ten days before it: ESZ6 10,928, GCZ6 11,033, NQZ6 10,927, the newest at 14:01:00, about
  one row per minute, so the two writers don't both store a minute.
- TLS from a product container (PowerShell, `docker compose --env-file .env.prod -p booksmart exec
  -T booksmart python -c` with a `urllib.request.urlopen('https://opencode.ai/', timeout=20)`):
  printed `tls_ok status 200`. So `urllib` in the product image verifies TLS and reaches the host.
  Whether the key answers from a container isn't measured, and can't be before the key is there.
- Git: HEAD was `d7ab05939723467e35b4e81bda4ff39b52b7d580` at 08:00Z and again at 08:02:10Z; the
  product diff against `bab53de5` still lists the same seven files (N29).

### N31. Exact text read 07:52Z to 08:02Z, for the steps

- `src/booksmart/ai/orchestrator.py:2650-2774`. Local imports at `:2660-2663` (`uuid as _uuid`,
  `..signals repository as _repo`, `fuse_panel, render_panel_block, validate_directive`). The gates
  at `:2665-2675`: `self._specialist_runtime is None` returns None; `specialists_enabled =
  load_ai_config().specialist_enabled`; both switches off returns None. `:2677` `cycle_id`; `:2678`
  `log_scope = "specialist_live" if cycle_mode == "live_bias" else "specialist_shadow"`;
  `:2679-2683` the context build; `:2688-2689` `cycle_now`, `ladder`; `:2691-2709` the panel and the
  counters; `:2710-2723` the findings write and the zero-rows abort; `:2728-2730`
  `_apply_mech_dimensions`; `:2732-2737` `fuse_panel(effective_panel, emerging_enabled=...,
  emerging_counts_lone_leg=..., level_grid=getattr(self._specialist_runtime, "_level_grid", 2.0))`;
  `:2738-2750` the fusion write and its abort; `:2752` `directive_repaired = False` opens the
  directive half, which reads `panel.findings.items()` for gauges. `specialists_enabled` is used
  only at `:2673`, `:2674`, `:2692`; `source_killzone` and `session` only at `:2858` and `:2923`.
  **So the extraction covers `:2665-2750`, the gates included.**
- `src/booksmart/websocket/server.py`: `:110-142` `EVENT_TYPES` is a list of bus classes;
  `:149-184` `VALID_TOPICS` is a literal frozenset of strings; `:433-444` `set_brief_deps(
  orchestrator, bot, killzone_scheduler, instrument)`; `:1460-1491` `_dispatch_history_action`
  opens with local imports and `if action == ...` branches; `get_bars` reads
  `get_active_instrument_provider().root_symbol` from `..core.active_instrument`.
- Tests that name topics or the registries: `tests/websocket/test_subscriptions.py:124,151,168`;
  `test_news_state.py:281`; `test_history_regime_transitions.py:304-307` (asserts the class is in
  `EVENT_TYPES` and the topic in `VALID_TOPICS`: the pattern for a new event's bridge test);
  `test_heat_stream.py:191`. Factories in `tests/websocket/_events.py`: `make_market_brief`
  (`:229`), `make_killzone_update` (`:308`), `make_regime_transition`, `make_episode`.
- `tests/test_main_snapshot_scheduling.py` tests module-level pure helpers of `booksmart.main`
  (`test_hourly_market_brief_cron_covers_every_open_hour_incl_dst_2300`, `:203`). Closures inside
  `main()` have no unit test, which is why new logic goes into its own module behind a seam.
  `tests/ai/__init__.py` and `tests/indicators/__init__.py` exist and `tests/websocket/` has none,
  so new test files get unique basenames.
- `frontend/contract/ws_contract.json` (73 lines): `terminal_unused` is `{"events":
  ["SIGNAL_CREATED", "SIGNAL_UPDATED"], "history": ["signal_events", "signal_attempts"]}`;
  `events.MARKET_BRIEF` is `["content", "timestamp", "briefId", "isWeekly"]`;
  `events.KILLZONE_UPDATE` is `["ts", "name", "phase", "resumesAt"]`; `history.market_briefs` is
  `["id", "created_at", "brief_type", "killzone"]`; `history.specialist_findings` is the 17 fields
  `generated_at, cycle_id, panel_id, specialist_key, bias, state, trajectory, confidence, one_line,
  primary_level, primary_level_role, degraded, failure_class, retry_count, latency_ms, provider,
  model`; `history.fusion_panels` is `generated_at, cycle_id, panel_id, alignment_score,
  dimensions_aligned, long_alignment_score, short_alignment_score, dominant_side,
  shared_level_weight, flow_vote, cycle_mode, cycle_complete`. **`cycle_mode` is already on the
  wire.**
- `tests/websocket/test_history_specialists.py` test names: `test_three_domains_registered`,
  `test_specialist_findings_fields_and_ascending`, `test_specialist_findings_cycle_id_filter`,
  `test_specialist_findings_multipage_before_walk`, `test_fusion_panels_flow_vote_passthrough`,
  `test_specialist_findings_page_under_256kib`, `test_wire_columns_cover_every_normalized_field`
  (`:519`).
- `src/booksmart/signals/repository.py:613-667` `save_staging_specialist_findings`: returns 0 when
  `not bd_ready()`; one `StagingSpecialistFindingModel(...)` per `panel.findings.items()`; **no
  column stores a cache marker**. Every function there uses `async with get_bd_session() as db:`.
- `frontend/src/features/intel/specialists/useSpecialistCycles.ts` (241 lines): `pageRange(ds,
  product, domain, sinceS, beforeS, isAborted)` walks older with `before =
  nextHistoryCursor(rawRows[0], CURSOR)`, stops on an empty page or a page of boundary rows, and
  sets `truncated` at page five, so the server's trimming of the oldest rows doesn't break the walk.
  The hook reads four domains serially, calls `buildCycles(findings, fusion, briefs, mechs)`, keeps
  results in `useSpecialistCache` keyed `{product}|LIVE` or `{product}|{since}-{before}`, is
  single-flight with a trailing soft re-run, gates on `onEachConnect(ds, product, ...)`, and
  subscribes `MARKET_BRIEF` at `:232`.
- `frontend/src/features/intel/specialists/specialistCycle.ts` (396 lines): `SpecialistFinding`
  (camelCase: `specialistKey`, `oneLine`, `primaryLevel`, `primaryLevelRole`, `degraded`,
  `failureClass`), `FlowVote`, `FusionPanel` (already has `cycleMode`, `cycleComplete`),
  `CycleBrief`, `CycleMech`, `SpecialistCycle {key, cycleId, panelId, generatedAt, findings: Map,
  fusion, brief, mech}`, `normalizeFinding`, `parseFlowVote`, `normalizeFusion`,
  `parseDirectiveBias`, `normalizeMech`, `normalizeBrief`, `buildCycles(findings, fusions, briefs,
  mechs = [])`, `HealthRow`, `aggregateHealth`, `biasGlyph`, `biasVariant`.
- CSS importers: `specialists.css` by `SpecialistsPage.tsx:23` and `IntelPage.tsx:19`; `intel.css`
  by `IntelPage.tsx:18`.
- `docs/intel-redesign-mockup.html:983` the byline is `'via deepseek-v4.1-flash • ' + head`: the
  model's ID, where the application's own page shows the label.
- `frontend/src/types/hello.ts:20-29` `MarketCalendar {tz, open, close, holidays}` ("Intraday
  breaks are deliberately absent"). `frontend/src/products/tradingCalendar.ts:39-49`
  `isOpenIgnoringBreaks(cal, ms)`; `tradingDay.ts:98` `etFields(ms)`, `:116`
  `etWallClockToMs(year, month, day, hour)`.
- `scripts/deploy.ps1`: the SPA build into `dist.next` (`:317-350`), the image build (`:508-513`),
  the migration gate `docker compose ... run --rm --no-deps booksmart alembic upgrade head`
  (`:572-579`), `up -d` (`:585`), the caddy force-recreate (`:403`); `:508` says the dist swap
  happens "just before `up -d`".
- `docker-compose.yml`: `env_file: .env.prod` at `:4`, `:104`, `:168`, `:276`, `:315`, five
  services. No `OPENCODE` name is in any compose file.
- The application: `bias/service.py` passes `sheet.ids()` as the `leans` argument of `ask`;
  `bias/facts.py:13-14` imports `from .data import query`, so a capture tool patches the name
  `query` in the module `halfhour_chime.bias.facts`; `:46-73` `Fact(id, lean, text)` and
  `FactSheet(product, contract, as_of_ny, timeframe="30m", facts)` with `add(prefix, lean, text)`,
  `render()` and `ids()`.

### N32. Decisions refined after N29 (not locked until the Decisions section exists)

- **Correction to N21:** it says the no-RUNNING-frame variant is recorded in "N25". It isn't; N25
  holds other things. The decision is here. No RUNNING frame: the reply to `generate_outlook` is
  the only source of a run in progress, `{accepted, running_frame}`. The page that asked shows
  GENERATING, and a page whose request was refused shows that the other frame is running. Rejected:
  a RUNNING event at the start of every run, because the event plane is live-only (N17), so a page
  that connects in the middle of a run misses the frame anyway and the state still isn't reliable.
- **The schedule gate.** A close is scheduled when `market_hours.is_open(close - 1 second)` is
  true: one probe, with no dependence on the frame's step. It gives 46 thirty-minute closes (18:30
  to 17:00 New York) and six four-hour closes per full session: 52 runs per product, 156 for three
  products, each at least one model call and at most eight. The application ungated answers 53 per
  product (159): it also answers the 18:00 close at 18:02:30, and its 17:30 try is refused as stale
  with no model call. The gate is a departure from the application; the reason is that no candle
  closes at 17:30 or 18:00, the mockup's grid hides both, and without the gate every break,
  weekend and holiday stores a refused row at each of the 54 daily tries.
- **The schedule loop.** `next_refresh` ported; a gate function; a pure step function that returns
  the runs due and the re-armed times; the loop sleeps until the earliest due time; frames in
  `("30m", "4h")` order; a scheduled run queues behind a run in flight, as the application does; a
  restart arms the next close and skips a missed one.
- **`outlook_runs` columns**: `id`, `instrument`, `contract`, `generated_at`, `as_of`, `frame`,
  `close_at`, `trigger`, `status`, `permission`, `confidence`, `answer`, `facts`, `model`,
  `attempts`, `error`. The wire keys are snake_case and the same in the event, the fetch reply and
  the history rows, so one frontend normalizer reads all three. `attempts` never goes on the wire.
- **The byline shows the model's ID**, as the mockup does; the application returns its label, so
  the store maps the label to the ID through `MODELS`.
- **Displayed times** are HH:MM New York truncated to the minute, so a run at a close plus 150 s
  shows as HH:02 or HH:32, which is what the mockup's samples show.
- **The since line.** Over scheduled runs with an answer, for the frame. A streak of two or more:
  "{Head} for {k} closes, since {time} NY". A streak of one with an earlier different answer:
  "Turned from {Head} at {time} NY, after {j} closes {long|short|aside}". One run with nothing
  before it: the mockup's "Run on the {HH:MM} NY close". A run with no answer neither extends nor
  breaks a streak.
- **The no-answer view** is one sentence from the wording table over the Facts fold. The
  application's attempts list isn't drawn (it holds a provider's name and an exception's text).
- **Grid rules.** A bias row matches by `close_at` and is never carried forward. A specialist row
  shows the newest run stored by the close plus 150 s that is no older than 4,500 s at the close
  (the backend's own validity for a specialist snapshot, `main.py:616-636`), else blank; adjacent
  columns that show the same run merge into one wide cell.
- **The window load** is one read back to the 24th four-hour close; the refresh on a live trigger
  re-reads the window. Rejected: an incremental merge by `since`, more logic for a small saving.
- **The prefactor** extracts `orchestrator.py:2665-2750` into `_run_panel_stage(self, instrument,
  *, cycle_mode)`, which returns a frozen record or None; `_build_specialist_bias_cycle` calls it
  first.
- **Names.** Migrations `0050_specialist_finding_cells.py` and `0051_outlook_runs.py`;
  `src/booksmart/ai/specialist_cells.py`; `src/booksmart/ai/specialist_cadence.py`; the cron's job
  id `half_hour_specialist_run`; bus classes `OutlookRunCompleted` and `SpecialistCycleStored`;
  events `OUTLOOK` and `SPECIALIST_CYCLE`; actions `generate_outlook`, `get_outlook_run`,
  `get_specialist_cadence`, `set_specialist_cadence`; the capture tool
  `tasks/outlook-capture-fixtures.py`; fixtures `tests/fixtures/outlook/{gc_30m,gc_4h,es_30m}.json.gz`.
- **Cells.** Delta: seven timeframe entries in the tracker's order and the trading day's total.
  Candles: five entries with state, flow and lean. Departures: no `from cache` chip (no column
  stores a cache marker) and no "pts" value in the session cell.
- **One deploy after all six phases merge.** A backend-first deploy with no page would be a shadow
  stage. The operator adds `OPENCODE_API_KEY` to `.env.prod` before it. Five services declare
  `env_file: .env.prod`, so the write stages a recreate on each of them.
- **The request headers of the model call keep the application's own strings** (`USER_AGENT`,
  `SESSION_PREFIX`). The route is known to answer with them and with no others, and a refused
  header would show only after the deploy, as a bias that never answers. Rejected: product-named
  strings, a cosmetic gain against a risk that can't be measured before the key is in a container.

### N33. Measurements re-run 08:12:58Z to 08:13:09Z, with their commands (2026-10-05)

All through Bash, `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U
booksmart -d booksmart`, with the SQL on stdin. HEAD printed `165c0509d613bc195fdbfe8c88ec17ef7b82a201`
first. Every query carries a time window.

| id | query | output |
|---|---|---|
| Q1 | `select provider, model, count(*) from booksmart_data.staging_specialist_findings where generated_at > now() - interval '48 hours' group by 1,2;` | one row: `mech`, `mech-dimensions-v1`, 294 |
| Q2 | `select brief_mode, count(*) filter (where narrative_envelope is null) as null_env, count(*) from booksmart_data.staging_mech_directives where generated_at > now() - interval '48 hours' group by 1;` | one row: `mech`, 42, 42 |
| Q3 | six days of `staging_specialist_findings` by `split_part(instrument, ':', 1)`: `count(*)`, `count(distinct cycle_id)`, `round(avg(octet_length(json_build_object(<the 17 wire fields>)::text)))`, `round(avg(latency_ms))`, `max(latency_ms)` | ESZ6 693, 99, 549, 2, 62; GCZ6 693, 99, 551, 2, 68; NQZ6 693, 99, 551, 3, 194 |
| Q4 | `select instrument, count(*) from public.minute_bars where timestamp > now() - interval '10 days' group by 1 order by 1;` | three rows only: ESZ6 8194, GCZ6 8274, NQZ6 8194 |
| Q5 | 48 hours, the first finding row of a cycle to the staging brief row of the same `cycle_id`, in seconds, by contract | ESZ6 14 cycles, average 0.2, maximum 1.1; GCZ6 14, 0.8, 5.5; NQZ6 14, 0.6, 4.1 |
| Q6 | six days of `staging_fusion_panels` by `cycle_mode`: count, count of rows where either alignment score has a fractional part, the largest score | one row: `live_bias`, 297, 0, 4 |
| Q7 | the newest SNAPSHOT row of the book table (N11) at or before `2026-10-02 14:02:30+00`, window from `12:02:30+00`, by contract | ESZ6 13:59:27.827219; GCZ6 13:58:51.151847; NQZ6 13:54:17.263909 |
| Q8 | large-trade rows (N11) with `ts <= '2026-10-02 14:02:30+00' and ts > '2026-10-02 10:02:30+00'`, by contract | ESZ6 196; GCZ6 19; NQZ6 22 |
| Q9 | `public.minute_bars` with `timestamp <= '2026-10-02 14:01:30+00' and timestamp > '2026-09-22 14:02:30+00'`: `count(*)`, `count(distinct timestamp)`, `max(timestamp)`, by contract | ESZ6 10928, 10928; GCZ6 11033, 11033; NQZ6 10927, 10927; newest `2026-10-02 14:01:00+00` on all three |

What each one settles:

- Q1 and Q2: on the 48 hours measured, every specialist finding is mechanical and no directive
  carries a narrative, so a half-hour run of the panel makes no model call today.
- Q3: 99 cycles in six days per product is the hourly run (N8); a finding row is about 550 bytes
  on the wire; the panel stage takes 2 to 3 ms on average and 194 ms at worst on the 2,079 rows.
- Q4: one contract per product in ten days, so the repository's `LIKE '{root}%'` and the
  application's regex pick the same contract on the stored data.
- Q5: the whole hourly cycle, findings to stored brief, took 5.5 s at worst on the 42 measured.
- Q6: both alignment scores are whole numbers on the 297 measured, and only `live_bias` rows exist,
  so "dimensions l / s" can draw the two scores as integers and a new `cycle_mode` value is new.
- Q7 to Q9: the fixture as-of `2026-10-02 14:02:30+00` has a book snapshot, prints and ten days of
  bars for all three products, and no minute is stored twice across the two bar writers.

A probe from the product container (PowerShell, about 08:14Z): `docker compose --env-file .env.prod
-p booksmart exec -T booksmart python -c "import urllib.request as u; r =
u.urlopen(u.Request('https://opencode.ai/', headers={'User-Agent': 'probe'}), timeout=20);
print('tls_ok status', r.status)"` printed `tls_ok status 200`. So the container resolves and
reaches the model's host over TLS. It doesn't show that the key answers; no key is in a container.

### N34. Exact text read 08:02Z to 08:19Z, for the steps

- `src/booksmart/websocket/history_api.py:104-113`: helpers `_f(value) -> float | None`,
  `_i(value) -> int | None`, `_iso(value: datetime | None) -> str | None` (`value.isoformat()`).
  `:715-739` `normalize_specialist_finding_history` (17 keys, `generated_at` through `_iso`);
  `:742-761` `normalize_fusion_panel_history` (carries `cycle_mode`, `cycle_complete`). So a
  history row's times go on the wire as ISO strings.
- `src/booksmart/websocket/serializers.py:1005-1041`: the frozen dataclass `KillzoneUpdate` and
  `@register(KillzoneUpdate) def serialize_killzone_update(event)`, which returns `eventType`,
  `ts` through `_serialize_datetime(event.timestamp)`, and its own fields. The pattern for a new
  event.
- `src/booksmart/ai/orchestrator.py:427, 474`: `event_bus: EventBus` is a required constructor
  argument, used as `await self.event_bus.publish(...)` at `:1260` and `:1840`;
  `tests/ai/test_mech_bias_cycle.py:73-84` builds the orchestrator with `event_bus=EventBus()`. A
  publish in the panel stage needs no guard for a missing bus.
- `src/booksmart/core/active_instrument.py`: `get_active_instrument_provider()`, `.root_symbol`,
  `.get_active_instrument()` (synchronous, `"GCZ6:COMEX"` form), `.get_symbol()` (bare),
  `contract_symbol(instrument)`.
- `src/booksmart/feeds/bars/repository.py`: `BarRepository(*, session_factory=...)` `:125-131`;
  `load_range(instrument, start_epoch, end_epoch, *, sources)` `:182`, inclusive at both ends and
  ascending; `resolve_front_month_instrument(root, start_epoch, end_epoch, *, sources)` `:316`,
  with `instrument.like(f"{root}%")` and both bounds inclusive (`:457-466`); `sources` has no
  default (`:84-87`). `tests/test_contract_state.py:110` builds one on an in-memory engine.
- `src/booksmart/main.py:1337-1367`: module-level `_plain_table_prune_targets(settings)` returns a
  list of `(schema, table, column, days)`; `staging_days = int(getattr(settings,
  "retention_staging_days", 90))`; the staging tuples end with `("booksmart_data",
  "staging_market_briefs", "generated_at", staging_days)`. A test can call it with a
  `SimpleNamespace`.
- `tests/websocket/test_history_regime_transitions.py`: `:44-65` the `store` fixture
  (`bd.init_booksmart_data("sqlite+aiosqlite://")`, `Base.metadata.create_all`,
  `HistoryApi(pg_session_factory=bd.get_bd_session, bd_session_factory=bd.get_bd_session)`,
  `bd.close_booksmart_data()`); `:68-71` `_add(bd, *rows)`; `:285-289` the history and live key
  parity test; `:302-309` `test_ws_server_wiring_additive` (`in EVENT_TYPES`, `in VALID_TOPICS`).
  The pattern for a new domain and a new event.
- `tests/test_volume_profile_repo.py:1-75`: an in-memory `aiosqlite` engine with
  `@compiles(JSONB, "sqlite")` and a committing session factory.
- `.env.example:129-134`: provider keys are bare `NAME=` lines (`DEEPSEEK_API_KEY=`,
  `OPENROUTER_API_KEY=`).
- `frontend/src/services/datasource/MockDataSource.ts:171-199`: `request` is a `switch (action)`
  over `get_history`, `get_bars`, `get_large_trades`, `get_settings`, `set_settings`,
  `list_briefs`, `get_brief`, `generate_brief`, and its `default` throws `MockDataSource: no
  handler for action "<action>"`. The three brief cases are `:190-196`; `listBriefs` is `:250-260`
  and `getBrief` `:262-278`.
- `frontend/src/features/intel/specialists/specialists.css` (108 lines): every rule is `.spc-*`
  for the tabs, Panel Now, the fusion strip, the cycle timeline, the health tiles, or `.spc-trunc`.
- `frontend/src/services/mock/history.ts`: per-domain tables `CURSOR_FIELD` `:32-61`,
  `ISO_CURSOR_DOMAINS` `:115-138`, `STEP` `:150-164`; row builders keyed by domain
  (`market_briefs` `:549`, `specialist_findings` `:568`, `fusion_panels` `:598`,
  `staging_market_briefs` `:628`, `mech_directives` `:662`).
- `frontend/src/services/mock/fixtures/events.ts`: `buildMarketBrief` near `:410`,
  `buildKillzoneUpdate` `:878`, the builder map with `MARKET_BRIEF: buildMarketBrief` at `:1138`,
  `export function buildEvent(...)` `:1157`.
- `frontend/src/types/events.ts`: `CONTRACT_EVENT_TYPES` holds `'MARKET_BRIEF'` at `:37`; its
  interface is at `:253` and its event-map line at `:549`.
- `frontend/src/services/ws/topics.ts:48`: `intel: ['MARKET_BRIEF'],` inside `SECTION_TOPICS`
  (`:22-49`). `topics.test.ts:97-104`: the test 'subscribes to no signal topic, on the base set or
  on any section' ends with the control `expect(all).toContain('MARKET_BRIEF');` at `:103`.
- `terminal_unused` of the contract file is read only by
  `frontend/src/services/mock/fixtures/contract.test.ts:12, 36, 51`. No Python test reads it.
- `docs/intel-redesign-mockup.html`: `:345` the button `GENERATE NOW`; `:977` its text while a run
  is in flight, `GENERATING…`; `:772-774` `cols()` builds 24 columns ending at NOW; `:804` the
  last column's label is `NOW` and a 30m column off the hour has no label; `:829` the span line
  `24 columns · from {day} {HH:MM} NY`; `:412-417` the FUSION line `long · short · dominant ·
  dimensions · flow` with the chip `mech-dimensions-v1`.
- The application's tests (`Projects/halfhour-chime/tests/`): `test_bias_candles.py` 4 tests,
  `test_bias_models.py` 10, `test_bias_prompt.py` 9 (three of them about the service's request
  line), `test_bias_validate.py` 10. `test_schedule.py` has no test of `next_refresh`.
- Bash at 08:12Z: the newest migrations are `0048_uoa_events_session_volume.py` and
  `0049_news_items_event_time_utc.py`; neither `tests/outlook` nor `src/booksmart/outlook`
  exists; `tests/fixtures/` exists.

### N35. Decisions formed after N32 (not locked until the Decisions section exists)

- **SUPERSEDES one line of N32.** N32 says the wire keys are the same in the event, the fetch
  reply and the history rows. That is withdrawn. **The two new events are triggers, not payloads.**
  `OUTLOOK` carries `ts`, `id` (an integer, or null when the store write failed), `frame`,
  `trigger`, `status`. `SPECIALIST_CYCLE` carries `ts`, `cycleId`, `cycleMode`. On either, the page
  re-reads history; on `OUTLOOK` it also fetches the full row. Rejected: the event carrying the
  full row, which is a third shape of one record and a large broadcast, while the fetch is needed
  anyway for the first load and for a past close.
- **The full row comes from `get_outlook_run {id}`**, a `HistoryApi` method beside `get_settings`.
  Reply `{"run": {...}}` or `{"run": null}`; an absent or non-integer id is `bad_id`. Two
  normalizers in `history_api.py`: the lean one (`id, generated_at, as_of, frame, close_at,
  trigger, status, permission, confidence, model`) for the history domain and the full one (lean
  plus `contract, answer, facts, error`) for the fetch. `attempts` never goes on the wire.
- **Statuses**: `answered`, `no_answer`, `unavailable` (the application's `BiasUnavailable`, with
  its sentence in `error`), and `failed` (an unexpected error; `error` null). The service always
  publishes a completion event, so the page needs no ceiling timer.
- **The key is read from `os.environ` at call time**, as the application does (`API_KEY_ENV =
  "OPENCODE_API_KEY"`). A missing key is never a startup failure and `config.py` isn't touched.
  `.env.prod` reaches the three products through `env_file`, so no compose file changes. The name
  goes into `.env.example`.
- **The model call** is the application's synchronous `urllib` code, run through
  `asyncio.to_thread`.
- **Product constants**: the application's `PRODUCTS` table copied as it is, with one test that
  pins tick, t3 and decimals equal to `get_product(...)` for the three products.
- **The port's shape**: `loader.load_inputs(...)` is async and does every read up front; it
  returns a `SheetInputs` record. `facts.build(product, inputs, timeframe)` is pure. A builder's
  reader call becomes a read of the matching `SheetInputs` field. The exception is
  `OutlookUnavailable`.
- **Reader semantics** (integer epochs, `ref` = `as_of` truncated to whole seconds): contract =
  `resolve_front_month_instrument(root, ref - 86400 + 1, ref, sources=(live, history))`; bars =
  `load_range(contract, ref - lookback_s + 1, ref - 60, sources=...)`; book = the newest SNAPSHOT
  time at or before `ref`, rows in the 5 s before it with `avg_volume > 0`, by `price_zone`;
  prints = `ts <= ref and ts > ref - minutes`, by `ts`.
- **The fixture** holds the four readers' return values with numbers as numbers, the rendered
  sheet and the fact IDs, for `gc_30m`, `gc_4h` and `es_30m` at `2026-10-02 14:02:30+00`. The
  capture tool wraps the application's four reader functions while it calls the application's own
  `facts.build`. The implementer writes the tool; the dispatching session runs it.
- **The service**: `request_run(frame) -> (accepted, running_frame)` refuses while a run is in
  flight; `run_scheduled(frame, close_at)` waits for the lock; one `asyncio.Lock`. The server gets
  it through `set_outlook_service`, on the `set_brief_deps` pattern; with none set, the reply is
  `outlook_unavailable`.
- **The cadence actions** are handled in the server. `half_hour_tick(...)` returns its reason
  (`closed`, `cadence_hour`, `busy`, `ran`), so a test asserts on a return value.
- **Retention**: one tuple `("booksmart_data", "outlook_runs", "generated_at", staging_days)`.
- **The frontend's contract lists**: `MARKET_BRIEF`, `market_briefs`, `staging_market_briefs` and
  `mech_directives` move to `terminal_unused`; the backend still serves them. `OUTLOOK`,
  `SPECIALIST_CYCLE` and `outlook_runs` sit in `terminal_unused` through the backend phases and
  move to the frontend's lists in the phase that reads them.
- **The FUSION line**: "dimensions l / s" draws the two alignment scores; five dimensions can
  vote, because `volume_profile` isn't one (`fusion.py:33-41`).
- **Model calls a day**: 52 scheduled runs per product per full session, 156 for three; each run
  is at least one call and at most eight.

### N36. Exact text and measurements, 08:19Z to 08:33Z (2026-10-05)

HEAD printed `7d8a159ed88b6d85e2113dc9b9921294d75e1c2d` at 08:26:40Z and
`27b712ed3b2a7c5c5b274e95789c48679d8e1f35` at 08:33:52Z; the product diff against `bab53de5` at
08:33:52Z is the same seven files as N30.

**The application's `bias/facts.py` (706 lines), read in full.**

- Imports `:8-14`: `from __future__ import annotations`, `import re`, `from dataclasses import
  dataclass, field`, `from . import candles as cm`, `from .data import query`.
  `BiasUnavailable(RuntimeError)` `:42`; `Fact` `:47`; `FactSheet` `:54`.
- `_ref_sql(as_of)` `:79-84`.
- `_resolve_contract(product, ref)` `:87-101` returns `instrument`, `ref_epoch`, `ref_ny`
  (`'YYYY-MM-DD HH24:MI'`, New York), `last_bar_epoch` (the newest bar at or before `ref - 1
  minute`). The contract is the one matching `^{product}[FGHJKMNQUVXZ][0-9]$` with the most volume
  where `timestamp > ref - 24 hours and <= ref`. No rows raises `BiasUnavailable(f"No {product}
  minute bars in the 24 hours before the request.")`.
- `_bars(contract, ref, lookback)` `:104-122`: `timestamp <= ref - 1 minute and > ref - interval
  '{lookback}'`, ordered by timestamp. Row keys: `epoch`, `ny` (`'YYYY-MM-DD HH24:MI'`), `ny_min`
  (hour x 60 + minute), `sess_start` (the epoch of `date_trunc('day', ny - 18 hours) + 18 hours`
  at New York), `sess_end` (the same base `+ 41 hours`, so 17:00 New York on the next day),
  `open, high, low, close, volume, bid_volume, ask_volume`.
- `_book(contract, ref)` `:125-136`: the newest SNAPSHOT timestamp at or before `ref`, **with no
  lower bound**, then rows `> mx - 5 seconds and <= mx` with `avg_volume > 0`, ordered by
  `price_zone`. Keys `epoch, role, price_zone, bucket_start, bucket_end, avg_volume, max_volume,
  persistence_pct, trend`.
- `_prints(contract, ref, minutes)` `:139-148`: `ts <= ref and ts > ref - minutes`, ordered by
  `ts`. Keys `epoch, ny_hm ('HH24:MI'), side, trade_volume, price, threshold_contracts`.
- `Bar` `:154-166` (`epoch, ny, ny_min, sess_start, sess_end, open, high, low, close, volume,
  delta`). `_to_bars` `:169-185` calls `int()` or `float()` on every value and sets `delta =
  int(bid_volume) - int(ask_volume)`. So the copied builders accept numbers where psql gave text.
- `Context` `:294-323` has a field `ref: str` (the SQL reference). Only two lines read it: `:503`
  `book = _book(ctx.contract, ctx.ref)` and `:581` `prints = _prints(ctx.contract, ctx.ref,
  max(windows))`.
- `_context(product, as_of, timeframe)` `:326-376`: an unknown product raises
  `BiasUnavailable(f"Unknown product {product!r}. Use ES, NQ or GC.")`; `meta =
  _resolve_contract(product, ref)` `:333`; `bar_age = ref_epoch - (int(meta["last_bar_epoch"]) +
  60)`; over `STALE_BAR_S` it raises `f"The newest {contract} minute bar is {bar_age // 60}
  minutes old. The market is closed or the feed is down, so there is no bias to give."`; `bars =
  _to_bars(_bars(contract, ref, BARS_LOOKBACK[timeframe]))` `:342`; `phase` from `cash_lo`,
  `cash_hi` and `18 * 60`; `cutoff = ref_epoch - SETTLE_S`.
- `_book_facts` `:501-519`: an empty book adds "No resting-liquidity snapshot is stored for this
  contract. Book facts are absent."; an age over `STALE_BOOK_S` adds f"The newest
  resting-liquidity snapshot is {age // 60} minutes old, too old to use. Book facts are absent."
- `_prints_facts(ctx, windows)` `:579-596` makes **one** read, for `max(windows)`, and filters per
  window in Python (`int(p["epoch"]) > ctx.ref_epoch - minutes * 60`). `thr =
  prints[0]["threshold_contracts"] if prints else "the product's"`. **This refines N28 and N35:**
  `SheetInputs.prints` is one list, not a mapping keyed by minutes.
- `build(product, as_of=None, timeframe="30m")` `:682-695`: `timeframe if timeframe in VIEWS else
  VIEWS[0]`; the order is `_status_fact`, `_candles_4h` or `_candles_30m`, `_flow_facts(ctx,
  FLOW_WINDOWS[tf])`, `_book_facts`, `_prints_facts(ctx, PRINTS_WINDOWS[tf])`, `_level_facts`. A
  CLI block is at `:698-706`.
- Other definitions: `_px :188`, `_signed :192`, `_pct :196`, `_flow_lean :200`, `_hm :206`,
  `_add_minutes :211`, `_aggregate :217`, `_candles :235`, `_day_candles :262`, `_window :287`,
  `_status_fact :382`, `_candle_fact :392`, `_forming_candle :414`, `_relation :432`,
  `_candles_30m :441`, `_candles_4h :453`, `_flow_facts :468`, `_level_facts :626`.

**The application's `bias/candles.py` (114 lines):** nine constants `:11-19`, `_UP`, `_DOWN`,
`RELATION :24`, `Candle(start, end, open, high, low, close, volume, delta, bar_count,
expected_bars) :38-48`, `Shape :52`, `shape_of(c) :60`, `classify(shape) :75`, `flow_state(c,
shape) :98`, `lean_of(state) :106`, `size_ratio(c, prior) :110`.

**The repo's `src/booksmart/indicators/candles/model.py`:** `TIMEFRAMES :12`, `_RELATION :28`,
`Candle(timeframe, start_epoch, end_epoch, open, high, low, close, volume, delta, bar_count)
:42-52`, `CandleShape :56`, `aggregate :64`, `build_candles :89`, `build_day :110`,
`shape_of(candle) :123`, `classify_candle(shape) :144`, `flow_state(candle, shape) :173` (returns
`FLOW_FLAT`, `FLOW_WITH`, `FLOW_AGAINST`), `lean_of(state) :184` (returns `UP`, `DOWN`, `NONE`),
`relate :192`, `size_ratio :197`, `range_per_delta :208`.

**Migrations.** `alembic/versions/0049_news_items_event_time_utc.py:23-24`: `revision: str =
"0049"`, `down_revision: Union[str, None] = "0048"`. `0048` is down `"0047"`. So the two new ones
are `"0050"` down `"0049"` and `"0051"` down `"0050"`, unless the head moves before the go.

**The mockup's grid and strip code (`docs/intel-redesign-mockup.html`).** Style block `:4-261`;
the light scheme `:22`; breakpoints `:231, 234, 238, 245, 249, 257`; `<main class="wrap">` `:288`;
`<div class="split">` `:325`; script `:459-1077`.

- `.chip.defer{background-image:var(--hatch)}` `:90`. `CHIP = {L: ['long','▲ LONG'], S:
  ['short','▼ SHORT'], '·': ['','· NEUTRAL'], D: ['defer','DEFER']}` `:763`. `voteEl` gives
  `ABSTAIN` for a vote that isn't directional `:765`. `FLOWW`, `LEANW`, `WORD = {L:'long',
  S:'short', D:'defer', '·':'neutral'}` and `AXR` are at `:766-770`.
- **`B4` carries the 4H answer forward to every 30m close until the next 4H close** `:526-537`.
- `specRun = i => mode === 'hour' ? back(i, '1H') : i` `:544`.
- `ROWS` `:629-634`: `fusion` with `run: specRun`, `bias 4H` with `run: i => back(i, '4H')`, `bias
  30m` with `run: i => i`.
- `cols()` `:772-776`: NOW is the newest 30m close, preceded by the newest closes on the grain, 24
  in all. `curIdx` `:777-784`: a selection that isn't a column snaps to the nearest earlier one.
- `buildGrid` `:788-838`: day header spans; the row label `close · NY`; hour labels with `NOW`
  last and no label off the hour at 30m; cells merged while `row.run` is equal; aria labels
  "{row}, run at {HH:MM} New York, {word}[, in force for {n} columns]" and "Open the {HH:MM} New
  York close"; `#span`; `#defers` "…× n (key)" or "none in view"; the rule sentence; the scroll
  pinned to the newest column once.
- `renderStrip` `:840-849`: `#cycT` "{HH:MM} NY"; `#cycS` "{HH:MM}Z · hourly run" or "half-hour
  run", plus " · in force at {HH:MM}" when the run isn't the selected column's; `#prev` and
  `#next` disabled at the ends; `#live` reads "LIVE" or "RETURN TO LIVE".
- Function index: `renderCards :855`, `renderDelta :893`, `renderFusion :912`, `hl :934`, `folds
  :935`, `factChip :944`, `fill :961`, `renderGen :974`, `renderBias :995`, `render :1037`, `seg
  :1047`.
- Hint sentences: `:686` "The last closed 30m candle carries the answer, with 15m, 1h and 4h
  around it." and `:724` "The last closed 4h candle carries the answer, with 1h and day around
  it." Sample fact rows `:742-758`.

**The mockup's CSS variables against `frontend/src/theme/tokens.css` (251 lines).** The mockup
uses `--accent --bear --bear-d --bear-l --bg0..3 --bull --bull-d --bull-l --chip-bg --fs1..6
--fsd1 --fsd3 --gold-d --gold-l --hatch --ink --ink-low --ink-mid --line --line-soft --mono
--radius1..3 --sans --top-h --warn`. `tokens.css` defines all of them except `--fsd1` (the mockup
gives `1.5rem`), `--fsd3` (`.875rem`), `--hatch` (mockup `:17`:
`repeating-linear-gradient(135deg,transparent 0 4px,color-mix(in srgb,var(--ink-low)
30%,transparent) 4px 5px)`), `--mono`, `--sans`, and `--top-h` (`46px`). The frontend's own name
for the monospace family is `--font-mono`, defined outside `tokens.css`. The css contract test is
`frontend/src/theme/uiScale.cssContract.test.ts`. A Bash loop that counted the names under
`frontend/src` failed 37 times on a misplaced `--include` and its file counts are void; the
per-name counts inside `tokens.css` from the same loop are the ones used here.

**Frontend text.**

- `frontend/src/products/tradingCalendar.ts:1-75`: a private `minutes(hm)` `:18-20`;
  `isTradingDate` `:28-32`; `export function isOpenIgnoringBreaks(cal, ms)` `:39-49`, documented
  as `MarketHoursSpec.is_open` minus its two break clauses; `lastCloseMs` `:52-74`. It imports
  `etFields`, `etWallClockToMs`, `currentSessionAnchor` and `sessionOpenForTradeDate` from
  `./tradingDay`.
- `frontend/src/shell/useMarketState.ts`: `useMarketState()` `:84`, `marketStripProps(m)` `:215`.
  `frontend/src/components/SummaryStrip.tsx:29-34` draws MARKET CLOSED and SCHEDULED BREAK.
- `frontend/src/features/intel/specialists/SpecialistsPage.tsx:54-62`: `EmptyState
  title="specialist query failed"` and `EmptyState title="loading specialist cycles…"
  description="hydrating the newest panels"`.
- `frontend/package.json:6-28`: scripts `dev`, `build` (`tsc -b && vite build`), `typecheck`,
  `lint` (`eslint .`), `test` (`vitest`), `knip` (`node scripts/run-knip.mjs`),
  `check:no-legacy-client`, and `headless:*`, among them `headless:p9` `:21` and `headless:p12`
  `:22`. `react-markdown` is a dependency at `:44`.

**Backend text.**

- `scripts/signal_review_dossiers.py`: `COLS` `:31`, whose `"panels"` entry `:35` already selects
  `cycle_mode`; `def query(sql)` `:43`; `def index_latest_before(rows, group_key, time_key)`
  `:106`; `load_panels(since)` `:170-186` reads every `staging_fusion_panels` row since a date and
  returns `by_id` plus `index_latest_before(rows, "instrument", "_at")`; `load_findings`
  `:189-201` groups by `panel_id`.
- `src/booksmart/main.py`: `_plain_table_prune_targets` `:1337`; `specialist_shadow_orchestrator =
  None` `:3513`, built at `:3559`; `ws_server.set_brief_deps(...)` `:3748`; `brief_generation_lock
  = asyncio.Lock()` `:3796`; `generate_bias_brief` `:4159`, with `if specialist_shadow_orchestrator
  is None:` at `:4183`; `generate_hourly_brief` `:4814`; `job_id="hourly_market_brief"` `:5203`;
  `job_id="live_bias_catch_up"` `:5249`; `manual_brief_task = None` `:6832`, created at `:6834`.
- `docker-compose.yml`: `stop_grace_period: 30s` at `:100`, `:164` and `:271` (the three
  products); `15s` at `:292` and `:336`; `120s` at `:365`.
- `tests/ai/test_mech_bias_cycle.py:73-84`: `_orchestrator(*, mech_dimensions_enabled, runtime)`
  builds an `AIOrchestrator` with stub providers, `EventBus()`, `brief_mode="mech"`. `:151-156`
  `_run_cycle(o)` runs `o._build_specialist_bias_cycle("GCZ6:COMEX", source_killzone="NY_AM",
  cycle_mode="live_bias")` under `asyncio.run`. `:146-148` the `_init_bd` fixture wraps
  `bd_session`. `:169-177` `test_specialists_off_but_mech_on_builds_a_panel_without_the_llm`
  asserts through the runtime's call counter, because the harness doesn't stand up brief
  generation. `:90-108` pins the seven finding keys of a mechanical panel.

**The application's tests (`Projects/halfhour-chime/tests/`).** `test_alerts.py` has seven
`next_refresh` tests (`:35, 41, 46, 64, 86, 100, 156`). **This corrects N34**, which looked for
them in `test_schedule.py`. `test_bias_candles.py` has 4 tests, `test_bias_models.py` 10,
`test_bias_validate.py` 10, and `test_bias_prompt.py` 9, of which three are about the service's
request line (`test_service_reads_the_frame_from_the_request_line`,
`test_service_request_pattern_covers_both_frames`,
`test_service_run_reports_a_frame_and_an_error_without_a_key`).

**Measurements (Bash, the psql route of N33).**

| id | when | query | output |
|---|---|---|---|
| Q10 | 08:26:40Z | `select hypertable_schema, hypertable_name from timescaledb_information.hypertables where hypertable_name in ('staging_specialist_findings','staging_fusion_panels','liquidity_key_levels','large_trade_alerts','minute_bars','user_settings');` | two rows: `public.large_trade_alerts`, `public.minute_bars` |
| Q11 | 08:26:40Z | `select count(*) from booksmart_data.user_settings;` | 2 |
| Q12 | about 08:28Z | `pg_class` for `public.liquidity_key_levels` (`reltuples`, `pg_total_relation_size`) | about 1,229,539 rows, 230 MB |
| Q13 | about 08:28Z | `select indexname, indexdef from pg_indexes where tablename = 'liquidity_key_levels';` | `liquidity_key_levels_pkey` on `(id)` and `ix_liquidity_key_levels_timestamp` on `("timestamp")`, and no other |

What they settle: `staging_specialist_findings`, `staging_fusion_panels`, `liquidity_key_levels`
and `user_settings` are plain tables, so `ALTER TABLE ... ADD COLUMN` on the findings table is an
ordinary catalog change; the book table's only time index is on `timestamp` alone, so the
application's unbounded "newest SNAPSHOT at or before the reference" walks the index backwards
and filters by contract and kind row by row.

### N37. Decisions formed after N35 (not locked until the Decisions section exists)

- **SUPERSEDES N32's grid rule for the bias rows** ("A bias row matches by `close_at` and is never
  carried forward"). That is WRONG against the mockup, whose `B4` carries the 4H answer to every
  finer column until the next 4H close (`:526-537`, `:633`). The rules are:
  - **Columns.** The last column is the newest scheduled 30m close at or before now, labelled NOW.
    Before it come the 23 newest scheduled closes on the grain. A close is a column when
    `isOpenIgnoringBreaks(cal, close - 1 s)` is true and the New York minute of `close - 1 s`
    isn't inside `[cal.close, cal.open)`, the daily break.
  - **A bias cell** for frame f at a column is the scheduled run whose `close_at` equals the
    frame's latest scheduled close at or before the column's time; blank when there is none.
    Adjacent columns that resolve to the same run merge, which is what gives the 4H row its wide
    cells on the finer grains.
  - **A specialist cell** is the newest run with `generated_at <= close + 150 s` and `>= close -
    4,500 s`; for NOW, `generated_at <= now` and `>= now - 4,500 s`. Adjacent columns showing the
    same run merge.
  - **Selecting a past column** shows the specialist run in force there, and for each frame the
    stored bias run for that frame's latest close at or before it (the full row through
    `get_outlook_run`).
  - `#cycT` is the run's New York time. `#cycS` is the run's UTC time plus "hourly run"
    (`cycle_mode` is `live_bias`) or "half-hour run" (`half_hour`), plus " · in force at {HH:MM}"
    when the run's minute differs from the selected column's close.
- **Worked values for the frontend's time tests.** Calendar `{tz: 'America/New_York', open:
  '18:00', close: '17:00', holidays: []}`. 2026-10-01 is a Thursday, 10-02 a Friday, 10-04 a
  Sunday; New York is UTC-4. A scheduled close is true at Thu 17:00 (21:00Z), Thu 18:30 (22:30Z),
  Fri 17:00 and Sun 18:30 (10-04 22:30Z), and false at Thu 17:30, Thu 18:00 (22:00Z), Fri 17:30
  and Sun 18:00. With now `2026-10-02T15:17:00Z` and grain 1H there are 24 columns, the last at
  15:00Z (11:00 New York) and the first at `2026-10-01T15:00:00Z`, and `2026-10-01T22:00:00Z`
  isn't one of them. The latest 4H close at 15:17Z is 14:00Z; the next 30m run is at 15:32:30Z.
  The 4H close minutes of the New York day are 120, 360, 600, 840, 1020, 1320.
- **Since-line examples.** Closes 09:00, 09:30, 10:00 all LONG: "Longs only for 3 closes, since
  09:02 NY". Closes 08:30, 09:00, 09:30 LONG, then 10:00 NONE: "Turned from Longs only at 10:02
  NY, after 3 closes long". One run alone: "Run on the 10:00 NY close".
- **The facts port's edits, complete.** `facts.py` is copied character for character except: the
  import of `query`, the four readers and `_ref_sql` go; `BiasUnavailable` becomes
  `OutlookUnavailable`; `Context.ref` becomes `Context.inputs`; `_context(product, inputs,
  timeframe)` reads `inputs.resolved` and `inputs.bars`; `:503` reads `ctx.inputs.book`; `:581`
  reads `ctx.inputs.prints`; `build(product, inputs, timeframe="30m")`; the CLI block goes; `re`
  goes if nothing uses it. `SheetInputs` has `resolved` (keys `instrument`, `ref_epoch`, `ref_ny`,
  `last_bar_epoch`), `bars`, `book`, and `prints` (one list, for `max(PRINTS_WINDOWS[frame])`
  minutes), each row with the application's keys and numbers as numbers. The loader raises the
  no-bars sentence when the resolve finds nothing or the bars read is empty.
- **The candle adapter.** `src/booksmart/outlook/candles.py` re-exports the repo's `shape_of`,
  `classify_candle` as `classify`, `flow_state`, `lean_of`, `size_ratio` and the state constants,
  and carries the application's `Candle` shape and `RELATION` words, so the copied `facts.py`
  keeps `from . import candles as cm`. The application's four candle tests are ported, plus a pin
  that `RELATION`'s states equal the repo's `relate`.
- **Session fields in the loader.** The trading day's base date is `(ny - open).date()`;
  `sess_start` is `market_hours.open` on that date; `sess_end` is the start of `daily_break` on
  the next calendar day; both on `market_hours.tz`. `ny` is `'YYYY-MM-DD HH:MM'`, `ny_min` is hour
  x 60 + minute, `ny_hm` is `'HH:MM'`. `BARS_LOOKBACK` becomes 5 x 86,400 and 10 x 86,400 seconds.
- **Departures from the application**, each to be listed with its reason: (a) the schedule gate
  (52 runs per product, not 54 tries); (b) the book read is bounded to the 24 hours before the
  reference (Q12, Q13), and the text differs only when the newest snapshot is older than 24 hours
  while the newest bar is under 10 minutes old; (c) the contract is resolved with `LIKE
  '{root}%'` through `resolve_front_month_instrument` (Q4); (d) lookbacks in seconds; (e) all
  three products run; (f) the byline shows the model's ID; (g) the service takes `frame` as an
  argument, so the three request-line tests aren't ported; (h) the key is read in the product's
  environment; (i) `ask` runs in a thread.
- **A verbatim-copy check for the caller**: `git diff --no-index -- "<application>/bias/<file>.py"
  src/booksmart/outlook/<file>.py` for `facts.py`, `prompt.py`, `validate.py` and `models.py`,
  with the expected hunks listed in the step. Rejected: hand boundary tests for each threshold,
  written from my reading of the application, which would be a second transcription of the thing
  the fixture already compares. The hand cases kept are the ones a capture on an open market
  can't reach: the two unavailable sentences, the unknown-product sentence and the head line.
- **Cells shapes.** `cumulative_delta`: `timeframes` (one entry per name in the tracker's
  `TIMEFRAMES` that `ctx["delta"]["timeframes"]` holds: `tf`, `delta`, `points` from
  `returns_points`, `verdict` from `axis_r_verdict(name, row)` or null, `below_floor`) and
  `session_delta` from `full_session_cvd`. `candles`: `timeframes` in the order 15m, 30m, 1h, 4h,
  daily: `tf`, `state`, `flow`, `lean`; a missing timeframe is skipped; an empty payload gives
  null. `build_cells(ctx)` in `src/booksmart/ai/specialist_cells.py` never raises: it logs
  `specialist.cells_failed` and returns `{}`. `save_staging_specialist_findings` gains a keyword
  `cells: dict[str, dict] | None`. The page counts a delta cell when its verdict isn't null, isn't
  FLAT and isn't below the floor, and dims the others. The H12 sentence comes from the 15m cell's
  state: `SELLERS_IN_CONTROL` refuses a LONG, `BUYERS_IN_CONTROL` refuses a SHORT, anything else
  draws nothing.
- **The specialist card's vote chip** is `DEFER` when `degraded` is true, else by `bias`.
  "Deferred in view" lists `{failure_class} × {n} ({key})` over the grid's columns. A product with
  no options read gets the same treatment and no other.
- **`scripts/signal_review_dossiers.py` gets a step in phase 4.** `load_panels` drops rows whose
  `cycle_mode` is `half_hour` before it builds `by_id` and the latest-before index. The red test
  stubs the module's own `query` and asserts the fallback returns the hourly panel. The other
  offline readers are Risks rows with a trigger.
- **One branch, one merge, one deploy.** All six phases are commits on the task's branch, in the
  worktree `D:/bs-worktrees/bs-intel-part2` (base: `main` at the go). The caller runs the gates
  per phase, merges once after phase 6 and the review, and deploys once. Rejected: merging the
  backend phases early, which would let another session's deploy ship bias runs with no page to
  show them, a shadow stage. `npm run knip` is judged after phase 6 only.
- **Phase 5 is additive only**, so the old page keeps working through it. New files: `intelTime.ts`,
  `intelView.ts`, `wording.ts`, `outlook/outlookRun.ts`, `outlook/useOutlook.ts`,
  `outlook/BiasCard.tsx`, `specialists/useCycleWindow.ts`, `specialists/SpecialistCard.tsx`,
  `DeltaCard.tsx`, `CandlesCard.tsx`, `FusionLine.tsx`, `CycleGrid.tsx`,
  `specialists/CadenceSeg.tsx`, `specialists/useCadence.ts`, and a test helper extracted from
  `useSpecialistCycles.test.tsx`. `specialistCycle.ts` gains `cells` additively. The mock gains
  handlers for the four actions, an `outlook_runs` builder and two event builders, and `OUTLOOK`,
  `SPECIALIST_CYCLE` and `outlook_runs` move from `terminal_unused` into the frontend's lists.
- **Phase 6 swaps the page and deletes.** `IntelPage.tsx` is rewritten, `intel.css` rewritten, the
  old parts of `specialistCycle.ts` removed, `topics.ts:48` becomes `intel: ['OUTLOOK',
  'SPECIALIST_CYCLE']`, and `topics.test.ts:103` controls on `'OUTLOOK'`. `MARKET_BRIEF`,
  `market_briefs`, `staging_market_briefs` and `mech_directives` move to `terminal_unused`.
  Deleted: `BriefsReader.tsx`, `useBriefs.ts`, `parseBrief.ts`, `parseBrief.test.ts`, `format.ts`,
  `intelHistory.test.tsx`, `specialists/SpecialistsPage.tsx`, `SpecialistsPage.test.tsx`,
  `PanelNow.tsx`, `PanelNow.test.tsx`, `FusionStrip.tsx`, `FusionStrip.test.tsx`,
  `CycleTimeline.tsx`, `CycleTimeline.test.tsx`, `HealthTiles.tsx`, `IntelTabs.tsx`,
  `useSpecialistCycles.ts`, `useSpecialistCycles.test.tsx`, `specialists.css`,
  `frontend/scripts/headless-p9.mjs`, `headless-p12.mjs`, the two `headless:` script lines, the
  `react-markdown` dependency and its `knip.json` entry, the `intel/specialists` branch of
  `DetailRoute.tsx` (`:9`, `:11-14`, `:24`), and the brief lines in `types/events.ts`,
  `types/history.ts`, `services/mock/*` and `MockDataSource.ts`. `sections.ts`'s description and
  chips are rewritten. A bookmarked `/gc/intel/specialists` then follows the existing
  unknown-detail redirect. `specialistCache.ts` is reused; `IntelPage.test.tsx` and
  `specialistCycle.test.ts` are rewritten. The Decisions section verifies each path before it
  lists it.
- **CSS mapping.** `--mono` becomes `--font-mono`; `--sans` and `--top-h` aren't carried; the hatch
  gradient is a class background in `intel.css`, not a new token; `--fsd1` and `--fsd3` become
  the literals `1.5rem` and `.875rem` (a rem passes the css contract test, a new `px` size fails).
- **GENERATE NOW in a closed market is off.** A run then can only answer that there is no bias to
  give, and it would replace the last answer on the card. The server still stores `unavailable`
  for a request that arrives anyway.
- **The half-hour tick's gate** is `market_hours.is_open(now)`, the hourly run's own gate, which
  gives 23 runs at :30 per full session (18:30 to 16:30). The closure guards
  `specialist_shadow_orchestrator is None` as `generate_bias_brief` does. The cadence is stored as
  the bare JSON string `"hour"` or `"half"` under the key `specialist_cadence.{root}`. A save
  failure replies `cadence_not_saved`.
- **Service details.** `_running_frame` is set before the background task is created and cleared
  in a `finally`. `generate_outlook` with a frame outside `30m` and `4h` replies `bad_frame`. The
  schedule loop logs `outlook.schedule_armed` with the next times (the post-deploy check) and
  `outlook.run_completed` per run; a failing iteration logs `outlook.schedule_error` and the loop
  goes on.
- **`outlook_runs` gets no secondary index.** At most 156 scheduled rows a day; 90 days of
  retention is about 14,000 rows. That is arithmetic on the schedule, not a measurement.
- **Risks found in this window.** A stop of a product during a model call waits out the 30 s grace
  period (a thread inside `urlopen` can't be cancelled); an early-close day stores `unavailable`
  rows; the alembic head and `main.py` may move before the merge; a window load that is truncated
  draws the oldest columns blank.
- **States for the wording table** (the words are fixed when the table is written): no run yet on
  a frame; `no_answer`; `unavailable`; `failed`; a stale answer; a closed market or a break; no
  specialist run in force; a run with no cells stored; a refused request; a request that didn't
  go through; the cadence not saved; a past close with no stored run; loading; a failed load.

### N38. Reads, corrections and decisions after N37 (08:33Z to 08:44Z, 2026-10-05)

**Corrections to earlier notes.**

- N34 says `tests/test_bias_models.py` in the application has 10 tests. WRONG: it has 12 (names
  below).
- N36 says seven tests call `next_refresh`. WRONG: nine do (`tests/test_alerts.py:35`, `:41`,
  `:46`, `:64`, `:72`, `:78`, `:86`, `:100`, `:156`).
- A draft value of mine had the 4h run after `2026-10-02T14:02:30Z` at 21:02:30Z. WRONG: the next
  4h close after 10:00 New York is 14:00 New York, so the run is at `18:02:30Z`. Every schedule
  test uses `{"30m": 14:32:30Z, "4h": 18:02:30Z}` as the re-armed pair after the 14:00Z closes.
- A `grep -nP '[^\x00-\x7F]'` over the four files to copy printed 0 and is VOID (the shell's locale
  rejected the class). Whether they hold non-ASCII characters isn't measured.

**Reads (application, `Projects/halfhour-chime/halfhour_chime/`).**

- Imports: `bias/prompt.py` has none; `bias/validate.py` imports `json`, `re`, `Decimal,
  InvalidOperation`; `bias/models.py` imports `json, os, time, urllib.error, urllib.request, uuid`,
  `from . import prompt as bp`, `from .validate import validate`; `bias/service.py` imports `json,
  re, sys` and `facts`, `models`, `prompt`. So `prompt.py`, `validate.py` and `models.py` copy with
  a zero diff into one package.
- Line counts: `facts.py` 706, `prompt.py` 154, `validate.py` 131, `models.py` 133, `candles.py`
  114, `service.py` 41, `alerts.py` 151. In the four files to copy, 14 lines are over 100
  characters and 1 over 120.
- Test names. `test_bias_candles.py` (4): `test_classification_follows_the_rule_order`,
  `test_flow_state_uses_the_two_percent_flat_line`, `test_relation_maps_4h_then_30m`,
  `test_a_candle_needs_half_its_minutes_and_must_be_closed`. `test_bias_prompt.py` (9, of which 6
  are ported): `test_both_frames_render_without_leftover_tokens`,
  `test_the_30m_frame_still_reads_the_30m_candle_and_the_15m_veto`,
  `test_the_4h_frame_reads_the_4h_candle_and_the_1h_veto`,
  `test_an_unknown_frame_falls_back_to_30m`, `test_the_shared_name_is_the_30m_prompt`,
  `test_user_message_names_the_frame_the_trader_asked_for`; not ported, because they test the
  application's request line: `test_service_reads_the_frame_from_the_request_line`,
  `test_service_request_pattern_covers_both_frames`,
  `test_service_run_reports_a_frame_and_an_error_without_a_key`. `test_bias_validate.py` (10):
  `test_valid_answer_passes_and_tolerates_a_fence_and_trailing_zeros`,
  `test_invented_number_is_rejected`, `test_computed_difference_is_rejected_but_copied_one_passes`,
  `test_invented_clock_time_is_rejected`, `test_unknown_fact_id_is_rejected`,
  `test_for_reason_citing_only_opposite_lean_is_rejected`,
  `test_hiding_the_opposing_fact_is_rejected`, `test_trade_instructions_are_rejected`,
  `test_bad_enum_and_non_json`, `test_none_permission_skips_lean_checks`. `test_bias_models.py`
  (12): `test_main_model_is_deepseek_v41_flash_first`,
  `test_uses_the_go_subscription_endpoint_and_key`,
  `test_fallbacks_are_models_that_answer_on_chat_completions`,
  `test_the_token_budget_leaves_room_for_thinking`,
  `test_missing_key_short_circuits_before_any_network`, `test_the_frame_reaches_both_messages`,
  `test_only_plain_chat_completions_parameters_are_sent`,
  `test_chat_sends_identity_and_session_headers`,
  `test_a_response_cut_off_while_thinking_is_reported_as_such`,
  `test_an_empty_answer_is_asked_again_on_the_same_model`,
  `test_two_empty_answers_fall_through_to_the_next_model`,
  `test_an_unavailable_model_is_skipped_without_a_retry`. `test_alerts.py`, the nine that call
  `next_refresh`: `test_next_refresh_waits_for_the_close_plus_the_settle_window` (asserts
  `next_refresh(now, "30m") == ny(2026, 9, 30, 11, 32, 30)` and `"4h" == ny(2026, 9, 30, 14, 2,
  30)`), `test_next_refresh_is_always_strictly_in_the_future`,
  `test_four_hour_refresh_follows_the_exchange_candles_not_a_clock_grid`,
  `test_four_hour_refresh_tracks_new_york_through_daylight_saving`,
  `test_the_answer_is_the_same_instant_in_any_zone`,
  `test_a_naive_clock_is_local_time_and_the_answer_comes_back_local`,
  `test_repeated_refreshes_step_one_candle_at_a_time`,
  `test_a_settle_window_of_zero_aims_at_the_next_close`,
  `test_every_refresh_lands_the_settle_window_after_a_grid_point`.

**Reads (this repo).**

- `frontend/src/features/intel/IntelPage.tsx` (58 lines): `IntelDashboard({product})` keeps a 1 s
  clock and renders `<section className="page"><div className="dash"><SummaryStrip title="INTEL"
  {...marketStripProps(market)}>` holding `<IntelTabs product={product} active="intel" />`, `<Chip
  k="LATEST BRIEF" goto="m-briefs">` and `<KillzoneChip key={product} />`, then `<div
  className="grid"><BriefsReader briefs={briefs} nowMs={nowMs} /></div>`. `IntelPage()` renders
  `<IntelDashboard key={active} product={active} />`.
- `frontend/src/components/Seg.tsx` (46 lines): `SegOption<T> {value, label: ReactNode, disabled?,
  title?}`; `SegProps<T> {options, value: T | null, onChange, ariaLabel, className?}`; renders
  `<div className="seg ..." role="group" aria-label>` with one `<button aria-pressed>` per option.
  The three segmented controls use it.
- Signatures: `EmptyState({icon, title, description, chips, note})`, `Chip({k, children, goto,
  onClick, className, title})`, `ModuleCard({title, moduleId, badge, summary, detailTo, span,
  children})`.
- `src/booksmart/ai/orchestrator.py:2678` assigns `log_scope` (`"specialist_live" if cycle_mode ==
  "live_bias" else "specialist_shadow"`); it is read at `:2682`, `:2696`, `:2913`.
- `scripts/deploy.ps1`: `:254` `up -d timescaledb nats`; `:545` `alembic current`; `:573` `alembic
  upgrade head`; `:585` a plain `up -d` for every service; `:403` `up -d --force-recreate caddy`;
  `:436` and `:642` the rollback's `up -d`.
- `pyproject.toml:85-103`: ruff `line-length = 100`, and `select` holds `E4, E7, E9, F, I, C4, RET,
  PIE, B, LOG, G, A, ISC`. No `E501`, so a long line in a copied file passes; another family may
  flag one.
- `tests/websocket/` tests call `server._dispatch_history_action("<action>", {...})`
  (`test_settings_actions.py:95-98`, `test_hello.py:130`, `test_history_api.py:632`).
- `tests/ai/test_mech_bias_cycle.py`: `_NOW` `:29`; `_orchestrator(*, mech_dimensions_enabled,
  runtime)` `:73-84`; `_init_bd(bd_session)` `:146-148`; `_run_cycle(o)` `:151-156`; the spy on
  `_build_mech_panel` `:184-197`; `_answering_ctx()` `:203-223`, which builds one delta timeframe
  with `window_fill_pct` 0.9, `returns_points` at three times its floor and `delta` at five times
  its floor.
- `src/booksmart/indicators/candles/model.py`: `TIMEFRAMES` and `STEP_SECONDS` `:12-13`; `_UP` and
  `_DOWN` `:25-26`; `_RELATION` `:28-38` (nine pairs); `classify_candle` `:144-170`; `flow_state`
  `:173-181` (returns `FLOW_FLAT`, `FLOW_WITH`, `FLOW_AGAINST`); `lean_of` `:184-189`; `relate`
  `:192-194`.
- `src/booksmart/indicators/delta/reward.py:91-130` `axis_r_verdict(timeframe, tf)`: None when the
  timeframe has no floor, `window_fill_pct` is None or under 0.5, or `returns_points` or `delta` is
  None; else an `AxisR` of verdict (`FLAT`, `REWARDED`, `DIVERGENT`, `UNREWARDED`), side and
  below-floor flag.
- At 08:44:24Z HEAD is `ba67fa9d26b26d78f043a9f2fc7016782adcf1a2` with the same seven-file product
  diff against `bab53de5`. `git worktree list` shows three worktrees under `D:/bs-worktrees/`, none
  for this task, and `git branch --list "intel*"` prints nothing. `ls alembic/versions` ends at
  `0049_news_items_event_time_utc.py`. `tests/outlook` and `src/booksmart/outlook` don't exist.

**Decisions formed after N37.**

- **Identifiers in this plan**: contract deliverables `C1…`, premises `P1…`, decisions `K1…`, steps
  by phase `1.1…`, risks `R1…`, mockup departures `M1…`, application departures `A1…`, wording
  rows `W1…`.
- **Worktree** `D:/bs-worktrees/bs-intel-part2`, branch `intel-part2`, base `main` at the go.
- **Bus events** live in `src/booksmart/core/types.py` beside `SignalUpdated`:
  `SpecialistCycleStored(cycle_id, cycle_mode, timestamp)` and `OutlookRunCompleted(id, frame,
  trigger, status, timestamp)`. The orchestrator must not import from `websocket/`. The
  shadow-compare cycle publishes nothing.
- **`log_scope`** gains `specialist_half_hour` for `cycle_mode == "half_hour"`, in the green step.
- **`outlook_runs`** columns: `id` (BigInteger identity), `instrument`, `contract`, `generated_at`,
  `as_of`, `frame`, `close_at` (null on a run on demand), `trigger` (`scheduled`, `on_demand`),
  `status` (`answered`, `no_answer`, `unavailable`, `failed`), `permission`, `confidence`, `answer`
  (JSONB), `facts` (JSONB `{"head", "facts": [{"id", "lean", "text"}]}`), `model`, `attempts`
  (JSONB, never on the wire), `error`. Lean wire row: `id, generated_at, as_of, frame, close_at,
  trigger, status, permission, confidence, model`. The full row adds `contract, answer, facts,
  error`.
- **Service**: `OutlookService` with `run`, `request_run(frame) -> (accepted, running_frame)`,
  `run_scheduled`, `tick`, `schedule_loop`. A missing key gives the application's own result with
  the attempt "OPENCODE_API_KEY is not set.", stored as `no_answer` with the facts. `save_run`
  returns None when the store isn't ready or on any error, and the event then carries a null id.
  `main.py` builds the service only when `bar_repo is not None`.
- **Schedule module** `outlook/schedule.py`: `CLOSES`, `SETTLE_SECONDS`, `next_refresh(now, frame,
  *, tz, settle_seconds)` copied from `alerts.py` with the zone as a parameter;
  `is_scheduled_close(close_at, market_hours)` is `market_hours.is_open(close_at - 1 s)`; a pure
  `due_runs(now, armed, market_hours) -> (runs, armed')` in `("30m", "4h")` order.
- **Cadence**: `src/booksmart/ai/specialist_cadence.py`, key `specialist_cadence.{root}` in
  `booksmart_data.user_settings`, values `hour` and `half`; `read_cadence` falls back to `hour` on
  any error; `half_hour_tick(...)` returns `closed`, `cadence_hour`, `busy` or `ran`. Actions
  `get_specialist_cadence` and `set_specialist_cadence`. The page re-reads the cadence on each
  connect and on each `SPECIALIST_CYCLE` event, so no broadcast is needed.
- **Orchestrator**: the prefactor extracts `:2665-2750` into `_run_panel_stage(self, instrument,
  *, cycle_mode)`; the new public method is `generate_specialist_half_hour(instrument) -> bool`.
- **Fixture capture**: `tasks/outlook-capture-fixtures.py`, written by the implementer and run by
  the dispatching session. It calls the application's own `facts.build` while recording what the
  four readers returned, converts values to numbers by a key table, and writes
  `tests/fixtures/outlook/{gc_30m,gc_4h,es_30m}.json.gz` with the keys `product, frame, as_of,
  resolved, bars, book, prints, sheet, ids`.
- **The hand head-line test of N37 is DROPPED**: the whole-sheet comparison covers it, and my
  literal for its date format was a guess. Hand cases kept: the unknown-product sentence, the
  stale-bar sentence, the no-bars sentence, and the unknown-frame fallback.
- **Frontend**: mockup classes are carried with the prefix `itl-`; an element an existing component
  draws uses the component; the page's layout is the mockup's split inside `.dash`, not the
  twelve-column `.grid`. `pageRange` moves into `specialists/pageRange.ts` and the test double into
  a shared helper, both as prefactors. `generating` clears on an `OUTLOOK` event whose trigger is
  `on_demand` and on each reconnect. Constants mirrored from the backend: `OUTLOOK_SETTLE_S = 150`,
  `SPECIALIST_VALID_S = 4500`, `FOUR_HOUR_CLOSE_MINUTES = [120, 360, 600, 840, 1020, 1320]`.
- **Stale answer**: 450 s past the frame's latest scheduled close with no run for it (the 150 s
  settle plus two of the application's 150 s call ceilings).
- **Deploy**: `deploy.ps1:585` is a plain `up -d` and five services declare `env_file: .env.prod`
  (`docker-compose.yml:4`, `:104`, `:168`, `:276`, `:315`), so after the operator adds
  `OPENCODE_API_KEY` the deploy is expected to recreate `watchdog` and `rithmic-bridge` too. That
  is Compose's documented behaviour and is NOT measured here; the caller measures it with the
  script's own compose files and `--dry-run up -d`, which prints no values.
- **Copied files against the gates**: never change a string literal in a copied file; a
  comment-budget finding gets `# budget: copied from the half-hour chime application as it is`; a
  ruff finding is fixed only where it isn't behavioural (import order, an unused import) or gets a
  `# noqa: <code>`, and each such line is reported as an allowed hunk. The caller's check is `git
  diff --no-index --ignore-cr-at-eol -- <application file> <copied file>`.
- **The step designs, the wording rows, and the M and A departure lists** are written straight into
  the Decisions and Steps sections; this note doesn't repeat them.

### N39. FINDING: a half-hour run isn't free of effect on what the signal slot reads (08:50Z)

**This corrects N26**, which says the 30m setting changes nothing for the signal path. The
installed snapshot is untouched, and that part of N26 stands. But the panel stage calls
`self.context.build_context(instrument)` (`ai/orchestrator.py:2680`), and that call isn't
read-only.

- One `ContextEngine` is built at `main.py:3377` and given to the specialist orchestrator
  (`main.py:3559-3561`); the 10-minute signal slot calls the same object at `main.py:6010`
  (`live_ctx = await context_engine.build_context(active_instrument)`).
- `ai/context_engine.py:219` calls `_update_excursion_onset(context, instrument, now)` on every
  build. `:404-450`: it writes `self._excursion_onset[instrument]`, stamping the onset with the
  call's own `now` when price is first seen outside value (`:441`) and folding the call's price
  into the running extreme (`:443-444`). Its docstring says the extreme is the fade's
  `anchor_price` and `stop_reference`. `signals/construction.py` reads the excursion keys (3
  matches for `excursion_started_at|excursion_extreme|excursion_side`); `ai/mech_dimensions.py`
  has none.
- `indicators/liquidity/heatmap.py:566-611` `get_absorption_at_levels`, called at
  `context_engine.py:165-171`: "The resting-volume baseline for each event is captured at FIRST
  cross-reference ... and reused on later calls"; it also deletes stale baselines (`:606-608`).
- `indicators/large_trades/tracker.py:147`: `get_state` calls
  `self._expire_followthroughs(reference_time)`. Whether the expiry's result depends on when it is
  called isn't read.
- Read and found to be plain reads: `absorption/detector.py:755-808` (`get_recent`,
  `get_recent_sweeps`), `candles/reader.py:167-168`, `heatmap.py:488-505` (`get_cob_context`),
  `volume_profile/tracker.py:331-357` (first 27 lines), `svi/tracker.py:590-616` (first 27 lines).
- NOT read: `delta_tracker._compute_state`, `heatmap.get_key_levels`, `get_liquidity_targets`,
  `_marker.get_summary`, `_recent_removed_levels_summary`, `level_reaction_monitor.get_state`, the
  options engine's two getters, `calendar.get_upcoming`.
- The same call is made today off the slot grid by the hourly cycle, by the catch-up job, by the
  manual brief trigger and by a brief on demand (`orchestrator.py:2301`, `:2680`).

So with the cadence on `half`, the excursion state and the absorption baselines each get one more
sampling instant per hour, at :30:00. A 10-minute slot also falls at :30, so the two samples are
seconds apart when the slot reaches its own build; when the slot is skipped above `main.py:6010`
(`:5978-6007`), the half-hour call is the only sample between :20 and :40. The size of the effect
on any signal isn't measured.

**Decision**: the half-hour run stays as designed, the effect is a Risks row, and it goes under
OPEN for the operator, as delta 1 section 1 directs. Rejected: a read-only mode of `build_context`
(it has to thread through the engine, the heatmap and every unread getter, on the live path, for
every caller, and it would make the half-hour panel see a different context from the hourly one);
saving and restoring the two private states around the call (an assert-free reach into two
objects' internals that breaks silently when a third state appears); a second `ContextEngine` for
the half-hour run (it would share the same trackers, so the heatmap's baselines are still shared).

### N40. Found while writing the Decisions section (09:00Z to 09:14Z, 2026-10-05)

(The header first said "to 09:30Z", a typed stamp that was ahead of the clock; `date -u` printed
09:24:23Z after N41 was on disk. Corrected in N42.)

- At 09:00:27Z HEAD is `283fa66ad19451808198a0b9b2da785b6ec8502f`. The product diff against
  `bab53de5`, with six more paths in the list (two scripts, `deploy.ps1`, `docker-compose.yml`,
  `pyproject.toml`, `.env.example`), is the same seven frontend files. `Glob` of
  `frontend/src/features/intel/**` returns 25 files, the ones N23 lists.
- **SUPERSEDES N35's line on the FUSION item `dimensions`** ("draws the two alignment scores").
  Read `ai/specialists/fusion.py:342-413`: `long_alignment_score` and `short_alignment_score` are
  the per-side tallies, each votable dimension weighs 1.0, and `dimensions_aligned` is
  `floor(max(long, short))`. The mockup's `fusion(j)` (`:623-628`) draws `long` and `short` as
  invented fractions and `dimensions` as the count of dimensions on each side. On the backend's
  numbers that count pair IS the two scores, so N35's reading prints the same two numbers twice
  on one line. Decision: `long` and `short` draw the two scores, and `dimensions` draws
  `{dimensions_aligned} / 5`, the aligned count over the five dimensions that can vote. Today's
  `FusionStrip.tsx:17-28` already draws that count as pips out of five, for the same reason.
- **The mockup's fact chips weren't in the step designs until now.** `:944-960`: each reason
  carries a button per cited fact, labelled "Open fact {id}"; a click opens the Facts fold,
  scrolls the row into view and flashes it for 1,600 ms; hover or focus lights every panel whose
  `data-fam` equals the fact ID's first letter (`:934`). The families are `F` for `svi` and
  `cumulative_delta`, `B` for `liquidity`, `P` for `large_trades`, `C` for `candles`, and none for
  `options` (`:510-515`, `:378`, `:397`). The application's fact IDs start with `S`, `C`, `F`,
  `B`, `P` or `L` (N1), so `S` and `L` chips light nothing. This goes into the BIAS card's step.
- Mockup text re-read for the card: the working line is "Reading the tape and asking the model…
  {n}s" (`:981`); the as-of line is "as of {HH:MM} NY · after the {HH:MM} close", or "as of
  {HH:MM} NY · on demand" (`:982`); the byline is "via {model} • {head}" (`:983`); the heads are
  "Longs only", "Shorts only" and "Stand aside" with the glyphs ▲, ▼ and ○ (`:682`); the past
  state's line is "as of {HH:MM} NY · return to live to generate" (`:1013`); the disclaimer is
  "Decision support only. Confidence measures how consistently the facts agree, not the chance of
  a winning trade." (`:366`); the mockup's note for a past close says the stored answer shows "in
  the same order" (`:370`). The group labels are "Specialist run cadence", "Bias frame" and "Cycle
  frame" (`:293`, `:330`, `:429`); the stepper's are "Earlier close" and "Later close" (`:311`,
  `:313`).
- The answer the model returns (N1): `permission` (LONG, SHORT, NONE), `confidence` (LOW, MEDIUM,
  HIGH), `summary`, `reasons` (2 to 6 of `stance`, `text`, `facts`), `would_change` (1 to 3 of
  `text`, `facts`). The page maps LONG, SHORT and NONE to the three heads.

### N41. Three findings while writing the Steps (09:14Z to 09:24Z, 2026-10-05)

HEAD printed `283fa66ad19451808198a0b9b2da785b6ec8502f` at 09:14:16Z and 09:19:17Z.

- **FINDING: the specialist orchestrator publishes on a bus of its own, and nothing bridges it.**
  `src/booksmart/main.py:3558` is `specialist_event_bus = EventBus()`, and `:3559-3563` passes it
  to the `AIOrchestrator` that runs the specialist cycle. `Grep specialist_event_bus` over
  `main.py` prints those two lines and no other. The WebSocket server is built on the main
  `event_bus` (`main.py:3285-3286`) and subscribes each class of `EVENT_TYPES` on that bus
  (`websocket/server.py:460-462`). **So K26 as first written was WRONG in effect**: a
  `SpecialistCycleStored` published from the panel stage would reach no subscriber, the terminal
  would never get `SPECIALIST_CYCLE`, and a test at the orchestrator's own bus would still pass.
  K26 is amended in place: the publish site stays in the panel stage, and one module-level helper
  in `main.py` forwards the class from the specialist bus to the main bus, with its own test.
  `core/event_bus.py:41` is `subscribe(event_type, handler)` and `:60` is `async publish(event)`,
  so the main bus's `publish` is itself a valid handler.
- **FINDING: the WebSocket layer imports nothing from the AI layer at run time.** `Grep` for
  `^\s*(from|import) (booksmart\.ai|\.\.ai|\.\.\.ai)\b` over `src/booksmart/websocket` prints one
  line, `server.py:64`, inside the `if TYPE_CHECKING:` block of `:63`.
  `indicators/delta/reward.py:9-10` gives the rule in words: the function moved there "because the
  websocket serializer needs it and must not import the AI layer to get it". A cadence module
  under `ai/` would be the first such import. **K24 is amended in place**: the module is
  `core/specialist_cadence.py`. It needs nothing from the AI layer, because the tick takes the
  run as a callable.
- **FINDING: `tests/ai/test_mech_bias_cycle.py` isn't the harness for a stored-row test of the
  cycle.** Its `_run_cycle` (`:151-156`) runs the cycle under `asyncio.run` inside a synchronous
  test whose store was opened by an async fixture on another loop, and no test there reads a
  stored row (`:169-197` asserts on a spy). `tests/ai/test_mech_directive_wiring.py` is the one
  that awaits `generate_specialist_live_bias` and reads rows back: `_init_bd(bd_session,
  monkeypatch)` `:48-51` (sets `AI_SPECIALIST_ENABLED=true`), `_FakeRuntime` `:88-98` (a fixed
  seven-key panel), `_StubContext.build_context` `:145-158` (a context whose `delta.timeframes`
  holds `5m` with `delta` 200, `returns_points` 6.0, `window_fill_pct` 0.9, and no
  `full_session_cvd`), `_specialist(brief_mode, dims, *, mech_dimensions_enabled=False)`
  `:179-197`, `_run_bias_cycle(orch)` `:222-225`, and the row readers `_mech_rows` `:228`,
  `_fusion_rows` `:246`, `_brief_rows` `:253`. **This supersedes the step designs that named
  `test_mech_bias_cycle.py`'s helpers**: the cycle's cells test and the half-hour run's tests go
  into `test_mech_directive_wiring.py`, as `async def` tests.
- **Measured: the names the directive half reads from the panel stage are thirteen.** At
  09:21Z, for each name assigned in `ai/orchestrator.py:2665-2750`, a count of the lines of
  `:2751-2939` (from `git show bab53de5:src/booksmart/ai/orchestrator.py`) that hold it as a whole
  word not after a dot: `cycle_id` 3, `log_scope` 1, `ctx` 6, `cycle_now` 2, `ladder` 2, `panel`
  6, `effective_panel` 2, `fusion` 7, `panel_latency_ms` 1, `degraded_count` 2, `call_count` 2,
  `cache_hit_count` 2, `retry_total` 1; and 0 for `panel_provider`, `panel_model`, `invoked_keys`,
  `cache_hit_keys`, `findings_written`, `findings_parity`, `specialists_enabled` and
  `panel_start`. The thirteen are the record's fields.
- Reads for the steps. `ai/orchestrator.py:615` holds the snapshot, `:701-705`
  `get_live_specialist_bias` and `install_live_specialist_bias`; the only install call is
  `main.py:4232`, on the main `orchestrator`, not on the specialist one. `main.py:5199-5204` is
  the hourly job's `scheduler.add_cron_job(generate_hourly_brief,
  hour=_HOURLY_MARKET_BRIEF_CRON_HOURS, minute=0, job_id="hourly_market_brief")`; `:6832-6834`
  the `manual_brief_task` lines. `websocket/server.py:1330-1352` turns a `BadRequestError` into a
  reply with `error=str(e)`; `:1563-1586` the last branches of `_dispatch_history_action`
  (`get_hello`, `get_history`, `get_settings`, `set_settings`), then `raise
  _UnknownAction(action)`. `websocket/history_api.py:1578-1612` `get_settings` and `set_settings`
  on `self._bd`; `:1369-1372` the static `_active_root()`, which
  `tests/websocket/test_history_specialists.py:66-72` pins with `monkeypatch.setattr(HistoryApi,
  "_active_root", staticmethod(lambda: "GC"))`. `tests/websocket/test_settings_actions.py:10-27`
  is the fixture for an API on the in-memory store, and `:79-99` builds a `WebSocketServer` for a
  dispatch test. `core/booksmart_data.py:139` `get_bd_session`, `:157` `bd_ready`;
  `signals/repository.py:13` imports both. `tests/conftest.py:78-98` `bd_session` yields the
  module. `indicators/delta/reward.py:34-37`: the gold floors are 200 and 5.0 at `5m`, 500 and
  12.5 at `15m`, and both tables are rewritten in place per product, so a test never asserts a
  verdict from a literal floor. `ai/context_engine.py:148` puts the candle payload in
  `ctx["candles"]`. `indicators/candles/model.py:25-26, 184-189`: `lean_of("SELLERS_IN_CONTROL")`
  is `DOWN`. Model classes (`core/booksmart_data_models.py`): `StagingSpecialistFindingModel`
  `:197`, `StagingFusionPanelModel` `:230`, `StagingMarketBriefModel` `:264`,
  `StagingMechDirectiveModel` `:286`, `UserSettingModel` `:696` (`key`, `value` JSONB,
  `updated_at`).
- Decisions formed here, locked by the Steps: `read_cadence(root)` and `write_cadence(root,
  value)` use the store's module-level session on the `signals/repository.py` pattern, so the
  tick keeps K25's signature; the three keyed reads (`get_outlook_run`, `get_specialist_cadence`,
  `set_specialist_cadence`) are methods of `HistoryApi`, which already owns `user_settings` and
  `_active_root`; `generate_outlook` is dispatched in the server, which holds the service.

### N42. Premises P93 to P99, and corrections (2026-10-05)

HEAD printed `283fa66ad19451808198a0b9b2da785b6ec8502f` at 09:24:23Z and 09:25:35Z.

- **Stamps corrected.** N40's header said "to 09:30Z", N41's "to 09:25Z", and the K24 and K26
  amendments "09:25Z". All four were typed, and `date -u` printed 09:24:23Z after they were on
  disk. They now read 09:14Z, 09:24Z, and "between 09:19Z and 09:24Z".
- **P93 to P99 are in the Premises**, under "Found while writing the Steps" (P99 sits with the
  reasons for not doing work). P93, P94, P96 and P97 carry N41's evidence.
- **P95, read at 09:25Z.** `Grep` for `event_bus.publish` over `ai/orchestrator.py` prints four
  lines: `:1260` (`SignalUpdated`, `REVERSED`), `:1840` (`SignalGenerated`), `:4207`
  (`SignalUpdated`, `STOP_HIT`, through `publish_sync`) and `:4236` (`SignalUpdated`,
  `TARGET_HIT`). So what an orchestrator instance publishes besides the new class is signal
  events, and the private bus of `main.py:3558` is what keeps such an event of the specialist
  instance away from the main bus. Which of the four sites that instance reaches wasn't traced;
  the rejection in K26 doesn't need it, because sharing the bus would remove the isolation
  whether or not a site is reached today. K26's rejected reason was reworded to say this.
- **P98, measured at 09:25Z.** `Grep install_live_specialist_bias` over `src/booksmart` prints
  two lines: `main.py:4232` (the call) and `ai/orchestrator.py:704` (the definition).
- **P99.** `tests/test_main_snapshot_scheduling.py:8` imports names from `booksmart.main`, and its
  tests (`:35` onward) call module-level helpers. The cron jobs and loop tasks of this plan are
  wired inside `main()`.
- **P85's evidence cell said "the gate of K12"; the schedule's gate is K15.** Fixed.

### N43. The worktree's `node_modules`, and how a dependency leaves (2026-10-05, 09:26Z to 09:29Z)

HEAD printed `283fa66ad19451808198a0b9b2da785b6ec8502f` at about 09:27Z. `npm --version` printed
`11.7.0` and `node --version` `v25.4.0`.

- **FINDING: a worktree's `frontend\node_modules` on this host is a junction to the main
  tree's.** PowerShell, about 09:28Z, `Get-Item <worktree>\frontend\node_modules -Force` for each
  directory under `D:\bs-worktrees`: `bs-chart-shift`, `bs-heatmap-look` and `bs-news-marks` each
  print `LinkType=Junction` and `Target=C:\Users\Tatenda
  Bwerinofa\Projects\booksmart-terminal\frontend\node_modules`. A fresh worktree has no
  `node_modules` at all, so the caller makes the junction before any implementer runs vitest.
- **So `npm uninstall react-markdown`, which the deletions table named, is WRONG for this
  worktree.** It would delete the package from the main tree's `node_modules` while
  `features/intel/BriefsReader.tsx:10` on `main` still imports it, and every session's vitest
  and `tsc` would break until the merge. The table's row is amended.
- **Measured: a lock-only install is the route.** In the scratchpad
  (`npmlock-probe-0925/`), an `app` with one `file:` dependency and a `node_modules` directory
  holding a marker file. `npm install --package-lock-only --ignore-scripts` exits 0 and the lock
  holds `"node_modules/a"` once. With the dependency taken out of `package.json`, the same
  command exits 0 and the lock holds it 0 times. The `node_modules` listing (`keepme`) and the
  marker's content are the same before and after. Stamp from `date -u`: 2026-10-05T09:28:52Z.
  Not measured: the same on `react-markdown`, whose removal also has to prune its transitive
  packages from the lock; step 6.5 checks the diff.
- `scripts/deploy.ps1:327-334`: `Push-Location $FrontendDir`, `npm ci`, then `npm run build --
  --outDir dist.next --emptyOutDir`. `npm ci` fails when `package.json` and the lock disagree, so
  the lock has to be right at the merge, and the main tree's `node_modules` loses the package at
  the next deploy and not before.
- `tasks/delta-profile-scale-brief-2026-10-05.md:21-31` is how another session briefs an
  implementer on this: never `npm install`, `npm ci` or `git clean` in the worktree, and before
  every vitest run a guard that counts running `deploy.ps1` processes and must print `0`. The
  Steps carry the same two rules.
- **Read for the steps.** `tests/websocket/test_frontend_contract.py:83-139`
  `_serializer_event_payloads()` maps each event name to a payload, most through
  `S.serialize(E.make_...())`; `:204-216` fails with "no fixture for contract event {name}" when
  the contract names an event the map lacks; `:219-221` needs the two key sets equal; `:227-387`
  `_history_model_instances()`; `:390-391` needs `set(CONTRACT["history"]) == set(DOMAINS)`;
  `:394-402` fails with "{domain} normalizer missing {fields}". `websocket/history_api.py:811-825`
  `_DomainSpec(model, ts_attr, store, normalize, keying, key_attr, cap, date_keyed,
  product_stamped)`; `:943-950` the `specialist_findings` entry; `:1015-1034` its `_WIRE_COLUMNS`
  tuple of 17 names; `:1338` a product-stamped domain filters on `f"{root}%"`, which matches a
  bare root such as `GC` too.

### N44. Findings before the Steps were written (2026-10-05, 09:33Z to 09:54Z)

HEAD printed `283fa66ad19451808198a0b9b2da785b6ec8502f` at 09:36:11Z, 09:43:21Z, 09:47:51Z,
09:52:51Z and 09:53:46Z (each stamp pasted from `date -u`).

- **REFUSED, so NOT MEASURED: null values in the book and prints columns.** At about 09:35Z a
  bounded read of the null counts in `public.liquidity_key_levels` and
  `public.large_trade_alerts` over the last day was refused by the permission system as a
  production read. No second attempt was made by any route. The quantity goes to the operator in
  words (R21): for the last 24 hours, the count of `SNAPSHOT` rows of `liquidity_key_levels` with
  a null in `price_zone`, `bucket_start`, `bucket_end`, `avg_volume`, `persistence_pct` or
  `trend`, and the count of `large_trade_alerts` rows with a null in `price`, `side`,
  `trade_volume` or `threshold_contracts`. The healthy answer is 0 for both.
- **What a null would do** (mechanism, `app/bias/facts.py:501-623`, read again at 09:53Z). The
  builders cast every number they print (`float(z["price_zone"])`, `int(z["avg_volume"])`,
  `int(p["trade_volume"])`, `float(p["price"])`, `int(p["epoch"])`), so a null number fails the
  run on both sides: `int("")` in the application, `int(None)` in the port, which the service
  stores as `failed`. Four values are used with no cast: `threshold_contracts` (`:582`, printed),
  `trend` (`:545`, `:557`, printed), the cluster key `(ny_hm, side, price)` (`:606`, a key only;
  the price is printed through `float` at `:610`), and `ref_ny` (`:359`). A null
  `threshold_contracts` would print nothing in the application and `None` in the port. The live
  tracker always sets it (`indicators/large_trades/types.py:13`, `tracker.py:124`), and the
  prints window is at most 240 minutes, so only live rows are read; the column itself is nullable
  (`core/models.py:620`) and `backfill/seeder.py:450` defends against a null.
- **The key table (a decision; the Steps carry it).** The capture tool and the loader share one
  table of keys, so a captured row and a loaded row have the same types. Integer keys: `epoch`,
  `ny_min`, `sess_start`, `sess_end`, `volume`, `bid_volume`, `ask_volume`, `avg_volume`,
  `max_volume`, `trade_volume`, `threshold_contracts`, `ref_epoch`, `last_bar_epoch`. Float keys:
  `open`, `high`, `low`, `close`, `price_zone`, `bucket_start`, `bucket_end`, `persistence_pct`,
  `price`. Text keys: `ny`, `ny_hm`, `role`, `trend`, `side`, `instrument`, `ref_ny`. A null text
  value arrives as the empty string, as psql gave the application; a null number stays null.
  Column types behind it: `core/models.py:131-153`, `:615-624`; `feeds/bars/repository.py:57-63`,
  `:444-450`.
- **`facts.head`** is the first line of `FactSheet.render()` (`app/bias/facts.py:65-70`). The
  service follows the application's `service.run` order: build, render, `ask(sheet.product,
  facts_text, sheet.ids(), frame)`. `ask` returns the model's LABEL; the store maps it to the ID
  through `MODELS` (A6).
- **The application's tick re-arms from now and runs once** (`app/app.py:810-825`), so a late tick
  never catches up. **The late-tick rule (a decision, in K15's amendment and step 2.9):** when
  `now >= armed[frame]`, `due_runs` gives ONE run for the frame, for the newest close of the
  frame with `close + settle <= now`; if that close isn't a scheduled one, the frame is re-armed
  with no run; either way the frame is re-armed from now.
- **CORRECTION of a note I carried and never wrote down: a create-table migration does have a
  test pattern.** `tests/test_migration_0022.py:41-55` replaces `module.op` with a `Mock`, calls
  `upgrade()`, and reads `create_table.call_args_list` (name in `args[0]`, `kwargs == {"schema":
  "booksmart_data"}`, columns through `_column_map`); `:246-263` does the same for `downgrade()`.
  Step 2.10 uses it. It compares the columns to the MODEL's instead of a typed list, so the test
  pins that the migration and the model agree and doesn't repeat the table a third time.
  `tests/test_migration_0047_schema.py:30-84` is the add-column pattern: five tests, each loading
  the migration inside the test, so a missing migration file gives failures and not a collection
  error. So step 1.1's red output is `5 failed`.
- **The live cycle marks itself complete after the build** (`ai/orchestrator.py:2941-2965`:
  `build.cycle_complete = bool(await _repo.mark_specialist_cycle_complete(...))`). The half-hour
  method doesn't call it, which is why `complete_cycles` doesn't rise (P19).
- **`EventBus.publish` awaits its coroutine handlers before it returns and logs a handler's
  exception without raising** (`core/event_bus.py:60-86`). So the forward helper's handler and the
  WebSocket broadcast run inside the live cycle, between the fusion write and the directive half.
  R3 carries it.
- **`load_ai_config()` builds a fresh config on each call** (`config.py:559`), so a test turns the
  LLM specialists off with `monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")` in its body.
- **The `PRODUCTS` pin's accessors.** `get_product_by_root(root)` (`products/registry.py:33`)
  gives `tick_size` (`products/base.py:704`) and `price_decimals` (`:707`);
  `t3_distance(root)` (`research/episode_outcomes.py:99`) takes a bare root. K11's
  `get_product(...)` stands for the registry; the test uses `get_product_by_root`, as
  `tests/ai/test_skill_load_failure.py:21` imports it.
- **Measured at 09:53:46Z: the new paths aren't ignored.** `git check-ignore -v` printed nothing
  and exited 1 for `tests/fixtures/outlook/gc_30m.json.gz`, `tasks/outlook-capture-fixtures.py`
  and `tests/outlook/test_outlook_facts.py`; the control `docs/zz-not-a-file.md` printed
  `.gitignore:93:docs/*`.
- **Measured at 09:53Z: test layout.** `Glob tests/*/__init__.py` lists eleven directories and
  not `tests/websocket`; `Glob tests/__init__.py` and `Glob tests/**/test_outlook*.py` find
  nothing. `tests/websocket/test_frontend_contract.py:13` is `import _events as E`. So
  `tests/outlook/` gets no `__init__.py`, as `tests/websocket/` has none, and its files carry
  unique basenames (`test_outlook_*.py`).
- **Corrections to my own step designs, none of which was on disk.** (1) The capture tool wraps
  the application's four reader functions (`_resolve_contract`, `_bars`, `_book`, `_prints`) as
  module attributes of `halfhour_chime.bias.facts`; an earlier design patched the name `query`,
  which can't tell which read a result belongs to. (2) `SheetInputs` had no home: it is defined
  in `outlook/loader.py`, and `facts.py` names it only in an annotation, through an import under
  `TYPE_CHECKING`. That is one edit more than K8 listed, so K8 is amended in place. (3) K7's row
  for `outlook/schedule.py` omitted `frame_of` and `latest_close`; amended in place. (4) The
  stale-bar hand case arranges `ref_epoch = last_bar_epoch + 60 + 1200`, which gives "20 minutes"
  whatever the capture holds. (5) The delta-cell test asserts `FLAT` and `DIVERGENT`, the two
  verdicts that don't depend on a returns floor (`indicators/delta/reward.py:28-131`), instead of
  comparing with `axis_r_verdict` of the same row, which would mirror the implementation. (6) The
  service's constructor takes no `get_instrument`: the root is fixed per process. (7) The service
  reads `as_of` after it takes the lock, and publishes after it releases the lock, so a request
  sent on hearing the event is accepted.

### N45. The second planner run: reads and measurements (2026-10-05, from 11:14Z)

HEAD printed `a2dd534a` at 11:14:33Z, `ba47fb76` at 11:15:06Z and
`e032ddef7b63ed0e5b0bb845f814e28f7624adfc` at 11:20:14Z (stamps pasted from `date -u`). The plan
file had 3,706 lines at 11:20:14Z.

- **The first run's step designs for phases 3 to 6 were never on disk** (N38's last bullet says
  so). This run designs them from the Decisions section, N26, N32, N35, N37, N38, N40, N41, N43
  and N44, and the code. The step numbers that other sections cite fix part of the layout: 3.5 to
  3.8 touch `tests/websocket/test_frontend_contract.py`; 4.1 is the prefactor; 4.2 and 4.3 are
  the half-hour run; 4.4 and 4.5 touch the contract test; 4.9 is the dossier script; 5.1 and 5.2
  are prefactors; 6.2 and 6.3 touch `topics.test.ts`; 6.5 is the caller's lock-only install.
- **Cited and undefined, beyond delta 2's list:** departures A17 (step 2.9), A18 and A19 (steps
  2.6 and 2.7). Table A ends at A16. Their rows are written with the premises.
- **MEASURED at 11:22:46Z, for P122.** In-memory `sqlite+aiosqlite`, SQLAlchemy 2.0.37, a
  `DateTime(timezone=True)` column, host UTC offset 7,200 s. The aware value
  `2026-10-02T14:02:30+00:00` came back as `datetime.datetime(2026, 10, 2, 14, 2, 30)` with
  `tzinfo` None, and `int(value.timestamp())` printed `1790942550` against the true epoch
  `1790949750`: 7,200 s early, the host's offset. Command: a `python -` heredoc run with
  `PYTHONPATH=src`, inserting three rows and selecting them back.
- **MECHANISM, read 11:23Z, for P124 (new).** The bar repository computes a bar's epoch in Python
  from the datetime the driver returns: `feeds/bars/repository.py:443` is
  `epoch=int(row.timestamp.timestamp())`. With the measurement above, a real repository over
  SQLite gives epochs that are wrong by the host's offset, which is why step 2.6 uses a fake
  repository.
- **MEASURED at 11:22:46Z and 11:23Z, for P123.** The same run selected
  `cast(func.extract("epoch", col), BigInteger)`, which SQLAlchemy compiles for SQLite as
  `CAST(CAST(STRFTIME('%s', t.ts) AS INTEGER) AS BIGINT)`. For the row stored as
  `14:02:30+00:00` it printed `1790949750` (right). For `14:02:30.900000+00:00` it printed
  `1790949750` (the fraction is cut). For the same instant stored as `16:02:30+02:00` it printed
  `1790956950` (7,200 s late: SQLite keeps the wall time and drops the offset). On Postgres,
  `select extract(epoch from timestamptz '2026-10-02 14:02:30.9+00')::bigint, ...'30.4+00'...,
  ...'30+00'...` through the documented `docker compose ... exec -T timescaledb psql` printed
  `1790949751|1790949750|1790949750`: the cast rounds, where SQLite cuts. So the two engines
  agree on a UTC stamp on a whole second, and on nothing else that the tests could store. The
  Postgres query read no table.
- **Read for phase 3** (`file:line` against `e032ddef`; `git diff --name-only bab53de5 HEAD`
  showed none of these files at 11:15:06Z, so the lines equal `bab53de5`'s):
  `websocket/server.py:63-72` (the `TYPE_CHECKING` imports), `:110-142` (`EVENT_TYPES`),
  `:149-184` (`VALID_TOPICS`), `:433-444` (`set_brief_deps`), `:460-463` (one subscription per
  entry of `EVENT_TYPES`), `:1059-1087` (`_on_event` serializes, buffers and broadcasts, and
  catches every exception), `:1303-1359` (`BadRequestError` becomes `error=str(e)`,
  `_UnknownAction` becomes `unknown_action`), `:1460-1586` (`_dispatch_history_action`; its last
  branches are `get_settings` and `set_settings`, then `raise _UnknownAction(action)`).
  `websocket/serializers.py:1010-1041` (`KillzoneUpdate` and its registered serializer, the form
  of an event whose only time is `ts`). `websocket/history_api.py:742-761`
  (`normalize_fusion_panel_history`), `:811-824` (`_DomainSpec`), `:943-976` (the four staging
  domains: store `"bd"`, `keying="optional"`, `product_stamped=True`), `:1333-1338` (the key is
  `f"{root}%"`), `:1368-1372` (`_active_root`), `:1578-1612` (`get_settings`, `set_settings`).
  `tests/websocket/test_frontend_contract.py:83-139` (the event payload map), `:204-221`,
  `:227-387` (the history model instances), `:390-402`. `tests/websocket/_events.py:308`
  (`make_killzone_update`). `tests/websocket/test_settings_actions.py:10-27` and `:79-99` (a
  server built on `EventBus()` with `port=0` and a `HistoryApi` over the in-memory store, and
  `server._dispatch_history_action(...)` called directly). `tests/websocket/
  test_history_specialists.py:41-72` (the `store` fixture and the autouse `_pin_active_root`).
  `core/types.py:832-840` (`SignalUpdated`, a plain `@dataclass`). `main.py:2376`
  (`product_spec = get_product(instance.product)`), `:2389` (`active_market_hours`), `:2706`
  (`bar_repo`), `:3269-3294` (`HistoryApi` and the server are built), `:3748`
  (`ws_server.set_brief_deps(...)`), `:6832-6834` (`manual_brief_task`), `:6873-6874` (its
  cancel in the shutdown block). `.env.example:130-140` (the model keys, `OPENROUTER_API_KEY` at
  `:134`). The application's `bias/service.py` (41 lines) and `bias/models.py` (133 lines).
- **`frontend/contract/ws_contract.json` today**, by a read-only `python -c` print: 31 events, 30
  history domains, `terminal_unused` is `{"events": ["SIGNAL_CREATED", "SIGNAL_UPDATED"],
  "history": ["signal_events", "signal_attempts"]}`, and `KILLZONE_UPDATE` is `['ts', 'name',
  'phase', 'resumesAt']`.

### N46. Reads for phase 4 (2026-10-05, 11:33Z to 11:40Z, the second run after a compaction)

HEAD printed `4f1ecd02e185884aaec0529dc2d380fd1db914d2` at 11:33:59Z,
`9c13b09e30536ce64f17616ab7c37195126f3bc8` at 11:37:58Z and
`fbbc982d6da6697b3d0c76e4448541045fc715ea` at 11:39:48Z (stamps pasted from `date -u`; other
sessions are committing). Python is 3.12.10.

- **MEASURED at 11:35Z, for P117.** `Grep` for
  `save_staging_specialist_findings|save_staging_fusion_panel|mark_specialist_cycle_complete` over
  `src` prints two call sites of the findings write, `ai/orchestrator.py:2710` and `:3038`, and
  two of the fusion write, `:2738` and `:3068`. `:3038` and `:3068` are inside
  `generate_specialist_shadow_cycle` (defined at `:2967`), which returns None at `:3003-3004`
  unless `load_ai_config().specialist_enabled`. That pipeline is a second copy of the panel
  lines, not a caller of the live cycle's lines, so the prefactor of step 4.1 and the publish of
  step 4.3 don't reach it.
- **The cycle function, read again.** `ai/orchestrator.py:2650-2659` is the signature of
  `_build_specialist_bias_cycle`; `:2660-2663` its function-level imports (`uuid`, the
  repository as `_repo`, and `fuse_panel, render_panel_block, validate_directive`); `:2665-2750`
  the panel lines, ending at the `return None` after the fusion write; `:2752` (`directive_repaired
  = False`) starts the directive half, which ends at `:2939`. `:354-355` is
  `SpecialistBiasSnapshot` and `:373-374` `SpecialistBiasCycleBuild`, both dataclasses in this
  file. `:427` and `:474`: `event_bus: EventBus` is a required constructor argument, held as
  `self.event_bus`. `:21` is `from ..core.types import SignalGenerated, SignalUpdated`.
  `:701-707`: `get_live_specialist_bias` and `install_live_specialist_bias`.
- **The harness, read again.** `tests/ai/test_mech_directive_wiring.py:37` imports `SPECIALISTS`;
  `ai/specialists/registry.py:29-37` lists seven keys, and `ai/mech_dimensions.py:1064-1072`
  (`CLASSIFIERS`) lists the same seven, and `classify_panel_findings` (`:1116-1142`) returns
  every one of them, so a mechanical panel in this harness has seven findings.
  `signals/repository.py:683-767`: `save_staging_fusion_panel` returns the row id, or -1 when the
  store isn't ready or the write fails, and writes `cycle_complete=False`.
- **The scheduler.** `core/scheduler.py:42-44`: every job has `coalesce` True, `max_instances` 1
  and a `misfire_grace_time` of 60 s. `:147-176`: `add_cron_job(func, *, hour, minute,
  day_of_week, job_id, args, kwargs)`. `main.py:4235-4282`: `_on_brief_job_missed` acts on five
  job ids and returns None for any other, so a missed half-hour job starts no catch-up.
  `main.py:5217-5238`: the live-bias catch-up skips when `brief_generation_lock.locked()`
  (`:5222`). `main.py:4831`: the hourly brief's gate is `active_market_hours.is_open(now)`.
- **The dossier script.** `scripts/signal_review_dossiers.py:35`: `COLS["panels"]` already
  selects `cycle_mode`. `:43-51` `query`; `:106-120` `index_latest_before`; `:170-186`
  `load_panels`, which returns `(by_id, find)`. `Grep signal_review_dossiers` over every `.py`
  file finds nothing, and `Glob tests/**/test_signal_review*.py` finds nothing: the script has
  no test and no importer today. `tests/scripts/test_failed_auction_census.py:22-27` loads a
  script by path; `tests/scripts/` holds 28 tracked files and no `__init__.py`.
- **The store for the cadence.** `core/booksmart_data_models.py:696-712`: `UserSettingModel`
  (`key` Text primary key, `value` JSONB not null, `updated_at`), with `__table_args__ =
  (_SCHEMA,)`, so the `bd_session` fixture of `tests/conftest.py:78-98`, which creates the
  tables of the `booksmart_data` schema, creates it. `websocket/history_api.py:1603-1608`:
  `set_settings` upserts with `session.merge`. `core/booksmart_data.py:138-159`:
  `get_bd_session` and `bd_ready`.
- **The broadcast.** `websocket/server.py:1089-1104`: `_broadcast` puts the message on each
  client's queue and awaits no send. With `core/event_bus.py:60-86` (a publish awaits each
  handler and logs a handler's exception), a publish from the panel stage costs the forward
  helper, one serializer call and one enqueue per client, inside the cycle.
- **Names free for new test files**, by `ls` and `git ls-files` at 11:37:58Z: `tests/core/`
  holds `__init__.py` and `test_market_holidays.py`; the files named `tests/test_main_*.py` are
  `candles_refresh`, `failed_auction_install`, `options_degradation` and `snapshot_scheduling`;
  no tracked file is named `test_specialist_cadence*.py`, `test_cadence*.py` or
  `test_main_cycle*.py`.
- **MEASURED at 11:40:28Z, the half-hour gate on the real calendars.** A `python -` heredoc with
  `PYTHONPATH=src` called `get_product_by_root(root).market_hours.is_open(...)` for `GC`, `ES`
  and `NQ`. All three printed the same: True at `2026-10-02T14:30:00Z` (Friday 10:30 New York);
  False at `2026-10-03T14:30:00Z` (Saturday); False at `2026-10-01T21:30:00Z` (Thursday 17:30,
  inside the daily break); True at `2026-10-01T22:30:00Z` (18:30); True at
  `2026-10-02T20:30:00Z` (Friday 16:30); False at `2026-10-02T21:30:00Z` (Friday 17:30). Of the
  24 instants at :30 from `2026-10-01T21:30:00Z` on, 23 are open, for each product. That is
  K25's 23 runs per full session, measured on one session and not on a holiday week.

### N47. Reads taken while phase 4 was written (2026-10-05, 11:40Z to 11:53Z)

HEAD printed `6b482a51c599781f614d6ba6e2ad8bcb1b24a6de` at 11:45:40Z,
`17866330aa62301b3be0a06ef5536ab9902cb85d` at 11:52:33Z and
`003105d8edad899cd8d85623fe599269f5630b6b` at 11:57:08Z. These reads were used by phase 4 and
K42 to K44 and were written here one write late, after a compaction; each was opened in this run.

- **One caller of the cycle function.** `Grep _build_specialist_bias_cycle` over `src`:
  `ai/orchestrator.py:2650` defines it and `:2941-2965` (`generate_specialist_live_bias`) is its
  one caller, with `cycle_mode="live_bias"`, followed by `mark_specialist_cycle_complete`.
  `generate_specialist_shadow_cycle` (`:2967`) is a second copy of the panel lines and writes
  `cycle_mode="shadow_compare"` at `:3071`.
- **`cycle_mode` carries no constraint.** `alembic/versions/0014_booksmart_data_schema.py:191`
  and `core/booksmart_data_models.py:248`: a nullable `Text` column, no check, no enum.
  `signals/repository.py:1459` reads `p.cycle_mode or "shadow_compare"`. `Grep half_hour` over
  `src/booksmart` finds nothing, where a value already written by the product would show as a
  match, so the value `half_hour` is new and needs no migration.
- **Types the record of step 4.1 names.** `ai/orchestrator.py:307`: `_elapsed_ms(start_perf) ->
  int`. `:2577`: `_read_regime_ladder(self, instrument) -> dict`. `:2584-2612`:
  `_build_mech_panel` imports `SpecialistPanel` from `.specialists.runtime`. `:48`: `FusionPanel`
  is imported from `.specialists.fusion` under `TYPE_CHECKING`. `:15-18`: `time`, `dataclass,
  replace`, `datetime, timedelta, timezone`, `TYPE_CHECKING, Awaitable, Callable` are already
  imported.
- **The harness of step 4.2.** `tests/ai/test_mech_directive_wiring.py:48-51`: `_init_bd` yields
  `bd_session`. `:222-225`: `_run_bias_cycle`. `:228` `_mech_rows`, `:246` `_fusion_rows` (no
  `order_by`), `:253` `_brief_rows`. `:859-860`: the production shape.
- **The store's "not ready" arm.** `core/booksmart_data.py:157-159`: `bd_ready()` is
  `_bd_session_factory is not None`. `:182-189`: `close_booksmart_data()` sets the engine and the
  factory to None and is a no-op when nothing is open, so a test reaches "store not ready"
  through it, with no monkeypatch of an import.
- **The handler rule of the bus.** `core/event_bus.py:41-86`: `publish` runs a handler as a task
  only when `inspect.iscoroutinefunction(handler)` is true (`:70-73`), and calls any other
  handler synchronously, dropping what it returns. A bound `async` method passes that test; a
  `lambda` that returns a coroutine doesn't, and its coroutine would never be awaited. That is
  why step 4.13 subscribes the bound `main_bus.publish` itself.
- **The lock.** `C:\Users\Tatenda Bwerinofa\AppData\Local\Programs\Python\Python312\Lib\asyncio\locks.py:92-101`
  (Python 3.12.10): `acquire` returns at once, without a suspension, when the lock is free and
  no live waiter is queued. K44's wording rests on it.
- **`main.py`.** `:2389`: `active_market_hours = product_spec.market_hours`. `:2612-2624`:
  `active_instrument` is assigned, and it is rebound on a roll (`nonlocal` at `:2858` and
  `:2924`), so the closure of step 4.14 reads it at call time. `:3558`: `specialist_event_bus =
  EventBus()`. `:4159-4233`: `generate_bias_brief`, `async with brief_generation_lock` at
  `:4176`, `orchestrator.install_live_specialist_bias(build.snapshot)` at `:4232`. `:4814`:
  `generate_hourly_brief`. `:5199-5204`: the hourly cron registration; `:5205-5210`: the
  session-open briefs at 22:00 and 23:00.
- **The dossier script.** `scripts/signal_review_dossiers.py:31-40` `COLS`; `:77-92` `convert`
  (reads with `row.get(k, "")`); `:249-260` `_resolve_panel`, whose fallback is
  `ctx["latest_panel"](inst, at)`; `:323` `main()` and `:365` the `__main__` guard, so loading
  the module by path runs no query.
- **The settings actions, as the model for step 4.10.** `tests/websocket/test_settings_actions.py`
  (read in full): the fixture `settings_api` at `:10-27`, the server built at `:86-94`, the
  dispatch at `:95-98`. `websocket/history_api.py:1578-1612`: `get_settings` and `set_settings`.
  `websocket/server.py:1578-1586`: the settings branches, then `raise _UnknownAction(action)`.
- **Test support.** `tests/websocket/_events.py:48`: `TS = datetime(2026, 6, 20, 12, 0, 0,
  tzinfo=timezone.utc)`. `:211-217`: `make_signal_created()` builds `SignalGenerated(signal_id=
  "sig-1", instrument="GCQ6", signal_type="LONG", timestamp=TS)`. `:308`:
  `make_killzone_update`.
- **Others.** `products/registry.py:33`: `get_product_by_root(root_symbol) -> ProductSpec`.
  `products/base.py:52`: `is_open`. `core/market_holidays.py:15-19`: the structlog logger
  pattern that `core/specialist_cadence.py` follows.

### N48. Frontend reads for phases 5 and 6 (2026-10-05, 11:57Z to 12:04Z)

HEAD printed `003105d8edad899cd8d85623fe599269f5630b6b` at 11:57:08Z and
`e7423cb41ecffa04515c8f08f967ca1eda47b087` at 12:03:32Z. Each file below was opened in this run.
Paths are under `frontend/src/` unless they start with another directory. The first part of this
note was written one write late, after a compaction; nothing of phase 5 was on disk before it.

- **The window hook that phase 6 deletes.** `features/intel/specialists/useSpecialistCycles.ts`
  (241 lines): `CURSOR = 'generated_at'` `:56`, `MAX_PAGES = 5` `:57`, `PAGE_LIMIT = 1000` `:58`;
  `type Status = 'idle' | 'loading' | 'done' | 'error'` `:65`; `SpecialistCyclesResult {cycles,
  status, truncated}` `:67-71`; `DomainRows {rows, truncated}` `:75-78`; `fetchLive` `:81-90`,
  which reads `CURSOR`; `pageRange(ds, product, domain, sinceS, beforeS, isAborted)` `:93-134`,
  which asks `get_history` with `{domain, before, since, limit: PAGE_LIMIT}`, returns `{rows: [],
  truncated: false}` when aborted, stops on an empty page or a page of boundary rows, sets
  `truncated` on the page of index `MAX_PAGES - 1`, and takes the next cursor from
  `nextHistoryCursor(rawRows[0], CURSOR)`. The hook `:136-241`: the key is
  `{product}|{sinceS}-{beforeS}` or `{product}|LIVE`; it reads four domains one after another;
  it logs `[specialists] query failed`; it re-reads through `onEachConnect(ds, product, ...)`
  `:231` and on `ds.subscribe(product, 'MARKET_BRIEF', ...)` `:232`.
- **Its test file holds the test support.** `useSpecialistCycles.test.tsx` (303 lines): `ISO`
  `:12`; `makeDs(rowsByDomain, initialState = 'connected')` `:24-83`, which returns `{ds, emit,
  requestCount, setFailing, hold, release, setConnState}` and answers a request by
  `params.domain` alone with `{instrument: '', rows}`; `wrapper(ds)` `:85-89`, a
  `DataSourceContext.Provider`. `makeDs` reads no `action`, so it can't answer `get_outlook_run`,
  `generate_outlook` or the two cadence actions as it stands.
- **The cache's type comes from that hook.** `specialists/specialistCache.ts` (33 lines) imports
  the type `SpecialistCyclesResult` from `./useSpecialistCycles`. The component map marks the
  cache "reused", and the hook is deleted in phase 6, so the type needs a home that outlives it.
- **`specialists/specialistCycle.ts`** (396 lines): `Bias` `:19`; `FLOW_LEG_KEYS` `:22`, private;
  `DIMENSION_CARDS` `:30-35`; `TIMELINE_DIMENSION_ROWS` `:38-44`; `NOT_BUILT_CLASS` and
  `isNotBuilt` `:49-53`; `SpecialistFinding` `:55-74`, with no `cells` field; `FlowVote` `:76-81`;
  `FusionPanel` `:83-97`; `CycleBrief` `:99-111`; `CycleMech` `:119-128`; `SpecialistCycle`
  `:130-140`, with `brief` and `mech`; `normalizeFinding` `:147-170`; `parseFlowVote` `:178-195`;
  `normalizeFusion` `:197-215`; `parseDirectiveBias` `:227-239`; `normalizeMech` `:241-254`;
  `normalizeBrief` `:256-271`; `buildCycles(findings, fusions, briefs, mechs = [])` `:279-331`,
  ascending by `generatedAt`; `HealthRow` and `aggregateHealth` `:333-379`, the one user of
  `FLOW_LEG_KEYS`; `BiasVariant`, `biasGlyph` (`▲`, `▼`, `●`) and `biasVariant` `:383-396`.
- **`specialists/PanelNow.tsx`** (175 lines): the state as `finding.state ?? '—'`; the level as
  `fmtPrice(finding.primaryLevel, decimals)` then a space and `primaryLevelRole`; the empty card's
  text `no reading`; `EmptyState title="no specialist cycles yet"`. W9 and W17 take their words
  from here.
- **`features/flow/axisR.ts`** (70 lines): `axisRLong` returns `—` for null, `✓ REWARDED`,
  `~ UNREWARDED ({side})`, `✗ DIVERGENT ({side})` and `·`. It needs a `side`; the stored cells
  carry none (the data shapes), so the delta card can't call it.
- **`products/tradingCalendar.ts`** (105 lines): `minutes(hm)` `:18-20`, private;
  `isOpenIgnoringBreaks(cal, ms)` `:39-49`; `lastCloseMs` `:52-74`; `presetRange` `:95-105`. It
  imports `etFields` and `etWallClockToMs` from `./tradingDay`.
- **`services/mock/fixtures/contract.test.ts`** (194 lines), the four rules a new event or domain
  has to meet: the event list and the history list each equal the contract's keys less
  `terminal_unused`, with the length derived (`:35-39`, `:50-54`); for every event in the list,
  `buildEvent(eventType, 'gc', ...)` has `payload.eventType === eventType` and its other keys
  equal `contract.events[eventType]` (`:67-75`); for every domain in the list,
  `getMockHistory(domain, 'gc', {limit: 5})` is exactly `{instrument, rows}` with at least one
  row, and every row's keys equal the contract's field list (`:85-97`). `:56-64` hold part 1's
  two tests for a removed surface ('the terminal declares no signal event', '... no signal
  history domain').
- **`services/datasource/MockDataSource.ts`** (355 lines): `MOCK_ACTIONS` `:29-41` holds `login,
  subscribe, get_hello, get_history, get_bars, get_large_trades, get_settings, set_settings,
  list_briefs, get_brief, generate_brief`; `request` throws `MockDataSource: no handler for
  action "<action>"` for a name outside the set (`:123-125`); `handle` is a switch `:159-200`
  with the brief cases at `:190-196`; `emit(product, eventType, payload)` `:71-75`; `listBriefs`
  `:250-260`; `getBrief` `:268-278`; `FIVE_SECTION_BRIEF_MD` from `:282`, and `WEEKLY_BRIEF_MD`.
- **`types/history.ts`** (88 lines): `CONTRACT_HISTORY_DOMAINS` `:17-56`; `'market_briefs'` `:42`;
  `'specialist_findings'` `:45`; `'fusion_panels'` `:46`; `'staging_market_briefs'` `:47`; the
  comment `:48` and `'mech_directives'` `:49`.
- **`services/mock/history.ts`** (786 lines; `:1-200` read so far): `HISTORY_ANCHOR_S =
  1_780_000_000`; `CURSOR_FIELD` `:32-61`; `ISO_CURSOR_DOMAINS` `:115-138` under a comment
  `:66-114`; `STEP` `:150-164`; `SPECIALIST_KEYS` `:174-181` holds `svi, cumulative_delta,
  liquidity, options, large_trades, volume_profile` and no `candles`.
- **The mockup**, `docs/intel-redesign-mockup.html`: the body `:288-456`; `brk` `:465`; `sgn`
  `:466`; `SPEC` `:509-516`; `TOPROW` `:517`; `ROWS` `:629-635`; `HEAD`, `GLY`, `CONF` `:682-683`;
  `CHIP`, `voteEl`, `FLOWW`, `LEANW`, `WORD`, `AXR` `:763-770`; `curIdx` `:777-784`; `buildGrid`
  `:788-838`; `renderStrip` `:840-853`; `renderCards` `:855-891`; `renderDelta` `:893-910`;
  `renderFusion` `:912-931`; the bias card `:934-1035`; Esc returns to live `:1065`. Phase 5
  quotes the words from these lines.
- **The application's stances.** `C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime\halfhour_chime\bias\validate.py:11`:
  `STANCES = {"FOR", "AGAINST"}`; `:93` `reasons` is 2 to 6 items with a stance; `:94`
  `would_change` is 1 to 3 items without one.
- **File sizes** at `003105d8`, by `wc -l`: `BriefsReader.tsx` 121, `IntelPage.test.tsx` 27,
  `IntelPage.tsx` 58, `format.ts` 11, `intelHistory.test.tsx` 61, `parseBrief.test.ts` 118,
  `parseBrief.ts` 133, `useBriefs.ts` 172, `CycleTimeline.test.tsx` 317, `CycleTimeline.tsx` 247,
  `FusionStrip.test.tsx` 151, `FusionStrip.tsx` 113, `HealthTiles.tsx` 68, `IntelTabs.tsx` 29,
  `PanelNow.test.tsx` 77, `PanelNow.tsx` 175, `SpecialistsPage.test.tsx` 145,
  `SpecialistsPage.tsx` 92, `specialistCache.ts` 33, `specialistCycle.test.ts` 269,
  `specialistCycle.ts` 396, `specialists.css` 108, `useSpecialistCycles.test.tsx` 303,
  `useSpecialistCycles.ts` 241, `MockDataSource.ts` 355, `mock/history.ts` 786,
  `mock/fixtures/events.ts` 1167, `contract.test.ts` 194, `types/events.ts` 781,
  `types/history.ts` 88, `tradingCalendar.ts` 105, `tradingDay.ts` 233, `topics.ts` 106,
  `topics.test.ts` 105, `sections.ts` 116, `DetailRoute.tsx` 26, `SectionRoute.tsx` 58.

Reads added to this note as they are taken follow under "N48, continued".

### N48, continued. More frontend reads for phases 5 and 6 (2026-10-05, 12:04Z to 12:14Z)

HEAD printed `e7423cb41ecffa04515c8f08f967ca1eda47b087` at 12:13:57Z. This part was written one
write late too, after a second compaction; nothing of phase 5 was on disk before it. Paths are
under `frontend/src/` unless they start with another directory.

- **The page of today.** `features/intel/IntelPage.tsx` (58 lines) imports `Chip`,
  `SummaryStrip`, `marketStripProps` and `useMarketState` from `../../shell/useMarketState`,
  `KillzoneChip` from `../../shell/KillzoneChip`, `useProduct`, `BriefsReader`, `IntelTabs`,
  `ageLabel` from `./format`, `useBriefs`, `./intel.css` and `./specialists/specialists.css`.
  `IntelDashboard({product})` keeps a 1 s clock and draws `<section className="page">`, then
  `<div className="dash">`, then `<SummaryStrip title="INTEL" {...marketStripProps(market)}>`
  holding `IntelTabs`, a `Chip k="LATEST BRIEF" goto="m-briefs"` and `<KillzoneChip
  key={product} />`, then `<div className="grid">` with the briefs reader. `IntelPage()` reads
  `useProduct().active` and keys the dashboard by it.
- **Its test.** `features/intel/IntelPage.test.tsx` (27 lines) calls `renderShell(<IntelPage />,
  {ds: createFakeDataSource(), product: {active: 'gc', section: 'intel'}})`. Two tests under
  'IntelPage carries briefs and nothing signal-related': 'renders the briefs reader and no signal
  module' (`#m-briefs` isn't null; `#m-signals` and `#m-gated` are) and 'keeps the brief chip on
  the strip and drops the two signal chips' (the `.chip .k` texts hold 'LATEST BRIEF' and neither
  'ACTIVE' nor 'LAST OUTCOME').
- **The subscription.** `services/ws/topics.ts` (106 lines): `BASE_TOPICS` `:13-20`;
  `SECTION_TOPICS: Record<SectionId, readonly ContractEventType[]>`, with `intel:
  ['MARKET_BRIEF']` at `:48`; `topicsForSection` `:52`. `services/ws/topics.test.ts` (105 lines):
  the test 'subscribes to no signal topic, on the base set or on any section' `:97-104`, whose
  control is `expect(all).toContain('MARKET_BRIEF')` at `:103`.
- **The routes.** `app/DetailRoute.tsx` (26 lines): the import `:9`, the comment `:11-14` ("P12
  the intel specialists tab"), the branch `:24`, and the fallthrough `<Navigate to="/gc/chart"
  replace />` `:25`. `app/sections.ts:101-109`: the intel entry has `description: 'Briefs reader
  and the specialists cycle.'`, `chips: ['Market briefs (killzone / daily / weekly)', 'Specialist
  cycle']` and `phase: 'P9'`. `app/SectionRoute.tsx:32` returns `<IntelPage />` before
  `PlaceholderSection` (`:33`, `:38-58`), and `Grep` for `\.description|\.chips|\.phase` over
  `frontend/src` finds `def.description`, `def.chips` and `def.phase` at `SectionRoute.tsx:51-53`
  alone, inside the placeholder. So the intel entry's description and chips are drawn nowhere for
  a trader, and their rewrite in phase 6 is a line for a reader of the code, not trader wording.
- **The mock's history.** `services/mock/history.ts`: `CAP = 5000` `:28`; `CURSOR_FIELD:
  Partial<Record<ContractHistoryDomain, string>>` `:32-61` (`market_briefs: 'created_at'` `:34`;
  a comment `:44-48`; `specialist_findings` `:49`; `fusion_panels` `:50`; `staging_market_briefs`
  `:51`; a comment `:52`; `mech_directives` `:53`); `cursorField` defaults to `'timestamp'`
  `:62-64`; the comment paragraphs P9 `:91-94`, P12 `:96-99` and P12-1 `:101-103`;
  `ISO_CURSOR_DOMAINS` `:115-138` (`'market_briefs'` `:131`, `'specialist_findings'` `:132`,
  `'fusion_panels'` `:133`, `'staging_market_briefs'` `:134`, `'mech_directives'` `:135`); `STEP:
  Partial<Record<...>>` `:150-164` (`market_briefs: 3_600` `:153`, a comment `:154-155`,
  `specialist_findings` `:156`, `fusion_panels` `:157`, `staging_market_briefs` `:158`, a comment
  `:159-160`, `mech_directives` `:161`), default 300 `:165-167`; `CYCLE_MODES = ['live_bias',
  'shadow_compare']` `:202`; `mockCycleId` `:208`; `type RowBuilder` `:215-219`, which may return
  one row or an array; **`ROW_BUILDERS: Record<ContractHistoryDomain, RowBuilder>` `:234`, a full
  Record, so a new name in the domain list doesn't compile without a builder**; the
  `market_briefs` builder `:549-555`; `specialist_findings` `:563-594` (it maps
  `SPECIALIST_KEYS`, 17 fields); `fusion_panels` `:595-623`; the `staging_market_briefs` comment
  `:624-627` and builder `:628-653`; the `mech_directives` comment `:654-661` and builder
  `:662-687`; `getSeries` `:714-738` (`cursor = HISTORY_ANCHOR_S - (SERIES_LEN - 1 - i) * stepS`,
  and it sets `row[field] = cursor`); `getMockHistory(domain, product, params)` `:765-786`, which
  keeps rows `< before` and `>= since`, takes the newest `limit`, and writes ISO for a domain in
  `ISO_CURSOR_DOMAINS`. `HISTORY_ANCHOR_S = 1_780_000_000` is 2026-05-28T20:26:40Z, so a window
  load whose `since` is a few days before the real now finds no mock row.
- **The mock's events.** `services/mock/fixtures/events.ts` (1,167 lines): `buildMarketBrief`
  `:408-418`; `LIVE_BRIEF_MD` `:420-433`, which `Grep` finds used by `buildMarketBrief` alone, so
  it is an orphan once that builder goes; `buildKillzoneUpdate()` `:876`; `MOCK_LIVE_BASE_S`
  `:1074`; `type EventBuilder = (product, rng) => Record<string, unknown>` `:1123`;
  **`EVENT_BUILDERS: Record<ContractEventType, EventBuilder>` `:1125-1155`, a full Record too**
  (`MARKET_BRIEF: buildMarketBrief` `:1138`); `buildEvent` `:1157-1163`; `ALL_EVENT_TYPES`
  `:1167`. `services/mock/orchestrator.ts:26-56`: `FAST_EVENTS`, `MID_EVENTS` and `SLOW_EVENTS`,
  the lists the mock emits on timers, with `'MARKET_BRIEF'` at `:44`.
- **The event types.** `types/events.ts` (781 lines): `CONTRACT_EVENT_TYPES` `:24-54`
  (`'MARKET_BRIEF'` `:37`, the last entry `'NEWS_STATE'` `:53`); `MarketBriefEvent` with its doc
  comment from `:251`; `KillzoneUpdateEvent` `:428-444`, the model of a small event interface (a
  doc comment `/** @public — flat wire payload; mirrored by WireEventMap (contract surface). */`,
  an `eventType` literal, `ts: number`); `WireEventMap` `:536-566` (`MARKET_BRIEF:
  MarketBriefEvent` `:549`); `DELTA_TIMEFRAME_KEYS` `:571-579`; `AXIS_R_VERDICTS` `:593`;
  `AxisRVerdict` `:594`; `AxisR {verdict, side, below_floor}` `:605-609`.
- **Records keyed by the two lists.** `Grep` for `Record<ContractEventType` and
  `Record<ContractHistoryDomain` over `frontend/src` finds four: `CURSOR_FIELD` and `STEP`
  (Partial), and `ROW_BUILDERS` and `EVENT_BUILDERS` (full). So adding `OUTLOOK`,
  `SPECIALIST_CYCLE` and `outlook_runs` to the lists forces two event builders and one row
  builder at compile time.
- **The contract file.** `frontend/contract/ws_contract.json`: `terminal_unused` `:4-7` is today
  `{"events": ["SIGNAL_CREATED", "SIGNAL_UPDATED"], "history": ["signal_events",
  "signal_attempts"]}`; `MARKET_BRIEF` `:23`; `KILLZONE_UPDATE` `:36`; `market_briefs` `:63`;
  `specialist_findings` `:65`; `fusion_panels` `:66`; `staging_market_briefs` `:67`;
  `mech_directives` `:68`. `Grep` for `terminal_unused` over `tests`, `src`, `scripts` and
  `frontend/src` finds `contract.test.ts:12`, `:36` and `:51` alone; no Python file reads it.
- **The contract test's names.** `services/mock/fixtures/contract.test.ts:1-97`: the `Contract`
  interface `:10-15`; the file is read from `process.cwd()/contract/ws_contract.json` `:19-21`,
  so the command runs from `frontend/`; 'event types plus the declared-unused ones equal the
  contract event keys' `:35-39`; 'NEWS_STATE carries the two snapshot lists' `:45-48`; 'history
  domains plus the declared-unused ones equal the contract history keys' `:50-54`; 'the terminal
  declares no signal event' `:56-59`; 'the terminal declares no signal history domain' `:61-64`;
  the loop over the events `:67-75`; the loop over the domains `:85-97`.
- **Every brief identifier under `frontend`** (`Grep`, less `node_modules`, `dist*` and the
  lock): what the deletions table lists, and `frontend/package.json:44` (`"react-markdown":
  "^10.1.0"`), `frontend/knip.json:4-6`, `features/intel/intel.css:22` (a comment, rewritten with
  the file), `MockDataSource.ts:38-40` (the three action names in `MOCK_ACTIONS`), `:190-196`
  (the cases), `:263-278` (`getBrief`), `:282` `FIVE_SECTION_BRIEF_MD` and `:307`
  `WEEKLY_BRIEF_MD` (each used at `:273` alone, so both go with `getBrief`),
  `specialistCycle.test.ts:187` (a loop over the four domains),
  `features/intel/specialists/CycleTimeline.tsx:14`, `frontend/scripts/headless-p12.mjs:103-105`
  and `headless-p9.mjs:77-83`.
- **Who imports what phase 6 touches** (`Grep`): `isNotBuilt` is used by `PanelNow.tsx` and
  `CycleTimeline.tsx` alone; `biasGlyph` by `PanelNow.tsx` alone; `biasVariant` by `PanelNow.tsx`,
  `FusionStrip.tsx`, `CycleTimeline.tsx` and `specialistCycle.test.ts:262-267`; `aggregateHealth`
  by `HealthTiles.tsx` and `specialistCycle.test.ts:168-174`; `TIMELINE_DIMENSION_ROWS` by
  `CycleTimeline.tsx`; `DIMENSION_CARDS` by `PanelNow.tsx` and `aggregateHealth`;
  `useSpecialistCache` by `useSpecialistCycles.ts:39`, `:144`, `:156`, `:159`, by its test `:10`,
  `:17` and by `SpecialistsPage.test.tsx:11`, `:18`; `lib/viewCache.ts:12` names
  `specialistCache` in a comment only. So once the files of the deletions table are gone,
  `isNotBuilt`, `NOT_BUILT_CLASS`, `biasGlyph`, `biasVariant`, `BiasVariant` and `FLOW_LEG_KEYS`
  have no user unless a new component takes one. Each is an orphan this plan's change makes, so
  phase 6 states its fate.
- **The test doubles.** `useSpecialistCycles.test.tsx:24-83` `makeDs(rowsByDomain,
  initialState)` and `:85-89` `wrapper(ds)`. `SpecialistsPage.test.tsx:21-30` has a smaller
  `makeDs` of its own and a `renderPage` `:60-80` (a `MemoryRouter` at `/gc/intel/specialists`
  with `ToastProvider`, `DataSourceContext` and a `ProductContext` whose `facts` is `{gc:
  MOCK_PRODUCT_FACTS.gc}`). `intelHistory.test.tsx:21` has its own `wrapper`.
  `useSpecialistCycles.test.tsx:104-303` uses `makeDs` in 16 tests: `setFailing` (`:155`, `:169`,
  `:263`), `hold` and `release` (`:178-187`, `:219-226`, `:237`, `:250`), `setConnState` with
  `useConnectionStore.getState().setSnapshot('gc', {state: 'connected', since: 0, topics: [],
  lastError: null})` (`:201-204`), and `useConnectionStore.getState().reset()` in an `afterEach`
  (`:147-150`). Its `truncatingDs()` `:276-295` is a local double for the five-page cap.
- **The shell harness.** `test/shellHarness.tsx` (105 lines): `type ReplyFn = (params) =>
  unknown` `:12`; `interface FakeDataSource extends DataSource` `:15-25`, with `emit(product,
  event, payload)`, `setReply(action, value | ReplyFn)`, `setHistoryReply(domain, value |
  ReplyFn)` (it takes precedence for `get_history`), `prime(product, event, payload)` and
  `requests: {product, action, params}[]`; `createFakeDataSource()` `:77-79`, whose
  `connectionState()` is always `connected` and whose unset action replies `{}`;
  `RenderShellOptions {ds: DataSource; product?: Partial<ProductContextValue>}` `:81-84`;
  `renderShell(ui, opts)` `:87-104`, which renders inside `MemoryRouter`, `ToastProvider`,
  `DataSourceContext.Provider` and `ProductContext.Provider` (defaults `active: 'gc'`, `section:
  'chart'`, `facts: {}`, `closes: {}`).
- **The connect gate.** `services/datasource/connectionGate.ts` (60 lines):
  `runWhenConnected(ds, product, fn)` `:20-32`; `onEachConnect(ds, product, fn(isReconnect))`
  `:44-60`, which reads `ds.connectionState(product).state` once at mount and after that follows
  rising edges in `useConnectionStore` (`s.byProduct[product]?.state === 'connected'`). So a test
  makes a reconnect through the store alone.
- **The row normaliser.** `lib/historyRow.ts` (92 lines): `normalizeHistoryRows(rows,
  cursorField)` `:29-50` turns ISO into epoch seconds for `ts`, `timestamp` and the cursor field
  and for nothing else, so `as_of` and `close_at` of an `outlook_runs` row stay ISO strings and
  the page's own normaliser parses them; `nextHistoryCursor(row, cursorField)` `:66-77`;
  `historyRowKey(row)` `:90-92`.
- **The components the page reuses.** `components/Seg.tsx` (45 lines): `SegOption<T> {value,
  label, disabled?, title?}`, `SegProps<T> {options, value: T | null, onChange, ariaLabel,
  className?}`, a `div.seg` with `role="group"` and `aria-label`, and buttons with
  `aria-pressed`. `components/Chip.tsx:16`: `Chip({k, children, goto, onClick, className,
  title})`. `components/EmptyState.tsx:15`: `EmptyState({icon, title, description, chips,
  note})`. `components/Badge.tsx:16`: `Badge({variant = 'neut', children, className, title,
  role})`. `components/SummaryStrip.tsx:21`, `:53`: `SummaryStripProps` and `SummaryStrip`.
  `components/Toast.tsx:8`: `ToastProvider`. `components/toastContext.ts:8`: `useToast():
  ShowToast`, called as `toast(msg)`.
- **The market state.** `shell/useMarketState.ts`: `type MarketPhase = 'open' | 'break' |
  'closed'` `:69`; `interface MarketState {open: boolean | null; phase: MarketPhase | null;
  resumesAt: string | null; name; ts; stale}` `:71-82`, where `phase` is null before the first
  frame; `useMarketState()` `:84`; `marketStripProps(m)` `:220` returns `{marketOpen,
  marketPhase, resumesAt}`. W8 reads `phase`.
- **The product facts.** `products/productContext.ts:23` `useProduct()`, `:30`
  `useProductFacts(product): ProductFacts | null`; `types/hello.ts:20` `MarketCalendar`, `:48`
  `market_hours: MarketCalendar | null` on `ProductFacts`; `components/RangePicker.tsx:34` reads
  `ctx.facts[ctx.active]?.market_hours ?? null`; `SpecialistsPage.tsx:26-27` reads
  `facts?.price_decimals ?? 2`; `products/format.ts:17` `fmtPrice(v, decimals)`, `:47`
  `fmtSigned(v, decimals)`; `products/tradingDay.ts:98` `etFields(ms)` gives `{year, month, day,
  hour, minute, second}`, `:116` `etWallClockToMs(year, month, day, hour)`;
  `products/tradingCalendar.ts:39-49` `isOpenIgnoringBreaks` is false on a holiday, on a
  Saturday, on a Friday at or after `cal.close` and on a Sunday before `cal.open`, and true
  otherwise. That re-reads N37's worked values and they hold.
- **The mock data source's gate.** `services/datasource/MockDataSource.ts:118-129`: `request`
  throws for an action outside `MOCK_ACTIONS`, then awaits `delay(this.latencyMs())`, then calls
  `handle` (`:159-200`). `services/datasource/MockDataSource.test.ts` exists (`Glob`), beside
  `connectionGate.test.ts`, `mock/cobParity.test.ts`, `mock/fixtures/regimeCoherence.test.ts` and
  `contract.test.ts`.

Reads added after this follow under "N49".

### N49. The worked time values and the last reads before phase 5 (2026-10-05, 12:14Z to 12:26Z)

`git rev-parse HEAD` printed `56bebeaf036d0c1736910f750c96ef7c08bbd366` at 12:24:59Z and at
12:25:49Z.

**The worked time values (measured).** One Python computation on the host, run at about 12:20Z
and run again at 12:25:49Z with the same output. It imports `zoneinfo` and nothing of the
product, reads no file and no database, and writes nothing. It implements K30's rule as written:
the calendar is `America/New_York`, open 18:00, close 17:00, no holidays; `isOpenIgnoringBreaks`
is false on a Saturday, on a Friday at or after 17:00 and on a Sunday before 18:00; a close is
scheduled when `isOpenIgnoringBreaks(close - 1 s)` is true and the New York minute of `close -
1 s` isn't in `[17:00, 18:00)`; a 30m close is at :00 or :30, a 1h close at :00, and a 4h close
where the New York minute of the day is in `[120, 360, 600, 840, 1020, 1320]`. These are the
values the red tests of phase 5 use. The script isn't kept in the tree; the values below are the
record.

- Now is `2026-10-02T15:17:00Z`, epoch 1790954220, Friday 11:17 New York. Epoch 1790949750 is
  `2026-10-02T14:02:30Z`, New York `10:02`.
- Scheduled or not:

  | close (UTC) | epoch | New York | scheduled |
  |---|---|---|---|
  | `2026-10-01T21:00:00Z` | 1790888400 | Thu 17:00 | true |
  | `2026-10-01T21:30:00Z` | 1790890200 | Thu 17:30 | false |
  | `2026-10-01T22:00:00Z` | 1790892000 | Thu 18:00 | false |
  | `2026-10-01T22:30:00Z` | 1790893800 | Thu 18:30 | true |
  | `2026-10-02T21:00:00Z` | 1790974800 | Fri 17:00 | true |
  | `2026-10-02T21:30:00Z` | 1790976600 | Fri 17:30 | false |
  | `2026-10-04T22:00:00Z` | 1791151200 | Sun 18:00 | false |
  | `2026-10-04T22:30:00Z` | 1791153000 | Sun 18:30 | true |

- Columns at now 1790954220. Every grain gives 24, and the last is `2026-10-02T15:00:00Z`
  (1790953200, 11:00 New York).

  | grain | first column | second to last | day-header groups (trading day, columns) |
  |---|---|---|---|
  | 30m | `2026-10-02T03:30:00Z` (1790911800, Thu 01 Oct 23:30 New York) | `2026-10-02T14:30:00Z` | `FRI 02 OCT` 24 |
  | 1h | `2026-10-01T15:00:00Z` (1790866800, Thu 01 Oct 11:00 New York) | `2026-10-02T14:00:00Z` | `THU 01 OCT` 7, `FRI 02 OCT` 17 |
  | 4h | `2026-09-28T21:00:00Z` (1790629200, Mon 28 Sep 17:00 New York) | `2026-10-02T14:00:00Z` | `MON 28 SEP` 1, `TUE 29 SEP` 6, `WED 30 SEP` 6, `THU 01 OCT` 6, `FRI 02 OCT` 5 |

  The 4h list in full: `09-28T21:00Z`, `09-29T02:00Z`, `06:00Z`, `10:00Z`, `14:00Z`, `18:00Z`,
  `21:00Z`, `09-30T02:00Z`, `06:00Z`, `10:00Z`, `14:00Z`, `18:00Z`, `21:00Z`, `10-01T02:00Z`,
  `06:00Z`, `10:00Z`, `14:00Z`, `18:00Z`, `21:00Z`, `10-02T02:00Z`, `06:00Z`, `10:00Z`,
  `14:00Z`, `15:00Z`. The 1h list crosses Thursday's daily break: `10-01T21:00Z` is a column,
  `10-01T22:00Z` isn't, and `10-01T23:00Z` is.
- The trading day is the time plus 6 h on the New York clock, the calendar day the time itself:
  `2026-10-02T03:30:00Z` is calendar `THU 01 OCT 23:30` and trading day `FRI 02 OCT`;
  `2026-10-01T22:30:00Z` is calendar `THU 01 OCT 18:30` and trading day `FRI 02 OCT`;
  `2026-10-01T15:00:00Z` is `THU 01 OCT` on both; `2026-09-28T21:00:00Z` is `MON 28 SEP` on both.
- The window. The 24th four-hour close at or before now is `2026-09-28T18:00:00Z` (1790618400),
  so the window starts at 1790613900 (`2026-09-28T16:45:00Z`).
- The frames at now. Latest 30m close 1790953200; latest 4H close `2026-10-02T14:00:00Z`
  (1790949600). Next 30m run `2026-10-02T15:32:30Z` (1790955150), text "next run 11:32 NY, in
  15 min". Next 4H run `2026-10-02T18:02:30Z` (1790964150), text "next run 14:02 NY, in 2 h
  45 min". From `2026-10-02T21:17:00Z` (1790975820, after Friday's close) the next 30m run is
  `2026-10-04T22:32:30Z` (1791153150), text "next run 18:32 NY, in 49 h 15 min". Minutes are
  floored.
- Epochs and New York labels on 2026-10-02:

  | UTC | epoch | New York |
  |---|---|---|
  | `10:00:00Z` | 1790935200 | 06:00 |
  | `10:02:30Z` | 1790935350 | 06:02 |
  | `11:00:00Z` | 1790938800 | 07:00 |
  | `11:02:30Z` | 1790938950 | 07:02 |
  | `12:00:00Z` | 1790942400 | 08:00 |
  | `12:02:30Z` | 1790942550 | 08:02 |
  | `12:30:00Z` | 1790944200 | 08:30 |
  | `12:32:30Z` | 1790944350 | 08:32 |
  | `13:00:00Z` | 1790946000 | 09:00 |
  | `13:02:30Z` | 1790946150 | 09:02 |
  | `13:30:00Z` | 1790947800 | 09:30 |
  | `13:32:30Z` | 1790947950 | 09:32 |
  | `14:00:00Z` | 1790949600 | 10:00 |
  | `14:02:30Z` | 1790949750 | 10:02 |
  | `14:30:00Z` | 1790951400 | 10:30 |
  | `14:32:30Z` | 1790951550 | 10:32 |
  | `15:00:00Z` | 1790953200 | 11:00 |
  | `15:02:30Z` | 1790953350 | 11:02 |
  | `15:07:29Z` | 1790953649 | 11:07 |
  | `15:07:30Z` | 1790953650 | 11:07 |
  | `15:10:00Z` | 1790953800 | 11:10 |

  Stale (K33) for the 30m frame at now: the latest close is 1790953200, so an answer is stale
  from 1790953650 (the close plus 450 s) when no run is stored for that close; at 1790953649 it
  isn't yet.

**The specialists' data layer, re-read.**

- `frontend/src/features/intel/specialists/specialistCycle.ts` (396 lines). `SpecialistFinding`
  `:55-74` has `key, cycleId, panelId, generatedAt, specialistKey, bias, state, trajectory,
  confidence, oneLine, primaryLevel, primaryLevelRole, degraded, failureClass, retryCount,
  latencyMs, provider, model`. `FlowVote` is `{direction, vote, agreement, quality}`.
  `FusionPanel` is `{key, cycleId, panelId, generatedAt, alignmentScore, dimensionsAligned,
  longAlignmentScore, shortAlignmentScore, dominantSide, sharedLevelWeight, flowVote, cycleMode,
  cycleComplete}`. `SpecialistCycle` is `{key, cycleId, panelId, generatedAt, findings:
  Map<string, SpecialistFinding>, fusion, brief, mech}`. `normalizeFinding(row)` reads through
  `lib/guard` (`bool`, `finiteNumber`, `isObject`, `str`; `guard.ts` also exports `isArray`).
  `buildCycles(findings, fusions, briefs, mechs = [])` `:279-331` groups by `cycle_id ??
  panel_id`, sets `generatedAt` to the newest of the fusion, brief, mech and finding stamps, and
  sorts ascending. `DIMENSION_CARDS` still holds `volume_profile`.
- `specialists/useSpecialistCycles.ts` (241 lines, read whole). Imports `:37-54`; `CURSOR`,
  `MAX_PAGES`, `PAGE_LIMIT` `:56-58`; `FINDINGS_LIMIT = 300`, `PANEL_LIMIT = 50` `:62-63`; `type
  Status` `:65`, used only by `SpecialistCyclesResult` `:67-71`; `IDLE` `:73`; `DomainRows`
  `:75-78`; `fetchLive` `:81-90`; `pageRange` `:93-134`; the hook `:136-241` with the
  single-flight pair `inFlight` and `rerun`, `blank = !soft && !isWarm()`, serial domain reads,
  `console.error('[specialists] query failed', ...)`, an error state only when `blank`,
  `onEachConnect` `:231` and `ds.subscribe(product, 'MARKET_BRIEF', ...)` `:232`.
- `specialists/specialistCache.ts` (33 lines): `import type { SpecialistCyclesResult } from
  './useSpecialistCycles'` `:20`; `SpecialistCacheState {entries, put, clear}`;
  `useSpecialistCache` (zustand). `Grep SpecialistCyclesResult` over `frontend/src` finds
  `useSpecialistCycles.ts` (`:67`, `:73`, `:136`, `:155`) and `specialistCache.ts` (`:20`, `:23`,
  `:24`) and no test file. `SpecialistsPage.tsx:22` and `:32` hold the hook's only caller outside
  a test.
- `specialists/useSpecialistCycles.test.tsx:1-104`: its imports (`useConnectionStore` from
  `../../../store/connection`, `DataSourceContext` from `../../../app/dataSourceContext`); `ISO`
  `:12`; a `beforeEach` that clears `useSpecialistCache` `:16-18`; `makeDs` `:24-83`, which
  builds a `DataSource` with `subscribe`, `request` (it answers by `params.domain`, rejects with
  an error shaped like `RpcTimeoutError` when failing, and parks when held), `replaceTopics`,
  `connectionState` and `destroy`, and returns `{ds, emit, requestCount, setFailing, hold,
  release, setConnState}`; `wrapper` `:85-89`; the fixtures `FINDINGS`, `FUSION`, `BRIEFS` and
  `MECH` `:91-103`.
- `specialists/SpecialistsPage.tsx` (92 lines). The terminal's words of today: `EmptyState
  title="specialist query failed" description="the server dropped or rejected the request —
  retry the range or reconnect"` and `EmptyState title="loading specialist cycles…"
  description="hydrating the newest panels"`. `decimals = facts?.price_decimals ?? 2`. The frame
  is `section.page > div.dash > div.strip`, then `div.grid`.
- `types/hello.ts:20-29`: `MarketCalendar {tz, open, close, holidays}`, with no break list.
  `ProductFacts` `:31-50` holds `root_symbol`, `contract`, `price_decimals` and `market_hours:
  MarketCalendar | null`.

**The mock, re-read.**

- `services/datasource/MockDataSource.test.ts:1-80`: `ds()` is `new MockDataSource({ latencyMs:
  () => 0 })`; `describe('MockDataSource request inventory', ...)` holds tests such as 'throws on
  an action outside the inventory', whose assertion is `rejects.toThrow(/no handler/)`.
- `services/datasource/MockDataSource.ts:1-130`: `MOCK_ACTIONS` `:29-41`; `emit(product,
  eventType, payload)` `:71-75`; `subscribe` `:90-116`; `request` `:118-129`.
- `services/mock/history.ts:196-234`: `DOMINANT_SIDES`, `FLOW_QUALITIES`, `CYCLE_MODES =
  ['live_bias', 'shadow_compare']` `:202`, `FAILURE_CLASSES`; `mockCycleId` `:208`; `type
  RowBuilder = (product, rng, cursor) => row | row[]` `:215-219`; `ROW_BUILDERS:
  Record<ContractHistoryDomain, RowBuilder>` `:234`.
- `services/mock/fixtures/events.ts:1123-1167`: `EventBuilder`, `EVENT_BUILDERS` (29 entries;
  `KILLZONE_UPDATE: buildKillzoneUpdate` `:1151`), `buildEvent`, `ALL_EVENT_TYPES`.

**The frontend's tools.**

- `frontend/package.json` scripts: `lint` is `eslint .`, `test` is `vitest`, `knip` is `node
  scripts/run-knip.mjs`, and there are `typecheck`, `check:no-legacy-client`, `headless:p9`
  `:21` and `headless:p12` `:22`. `react-markdown` is at `:44`.
- `frontend/eslint.config.js` (30 lines): one block for `**/*.{ts,tsx}` with
  `reactRefresh.configs.vite`, and no override for a test file. So a `.tsx` that exports
  something other than a component is under `react-refresh/only-export-components` exactly as
  `test/shellHarness.tsx` is today, which exports `createFakeDataSource` and `renderShell`.
  Whether that rule reports on such a file is the caller's `npm run lint` to show; it isn't
  measured here (no lint run is allowed in this run).
- `frontend/knip.json`: `project` is `["src/**/*.{ts,tsx}", "scripts/**/*.mjs"]`;
  `ignoreDependencies` is `["react-markdown"]`.
- `frontend/vitest.config.ts`: `environment: 'jsdom'`, `setupFiles: ['./src/test/setup.ts']`,
  `restoreMocks: true`, `env: { VITE_USE_MOCK: 'true' }`.
- A `Grep` whose `glob` holds a brace list returned "No matches found" for files that exist
  (twice in this run). A brace glob in `Grep` is a false zero here; read the file or use one
  glob per call.

**H12 in the backend.** `src/booksmart/signals/emission.py:184-185`: `_H12_OPPOSING = {"LONG":
"SELLERS_IN_CONTROL", "SHORT": "BUYERS_IN_CONTROL"}`; `:420-426`: a None state can't fire and any
other state passes both sides. P30 already carries it. So the mockup's third H12 sentence, "
refuses nothing. Both sides pass." (`docs/intel-redesign-mockup.html:890`), is true to the
backend for every state that isn't one of the two. **N37's phrase "anything else draws nothing"
is wrong** against the mockup and against this file's own note of the three forms; the mockup's
three sentences are what the candles card draws, and K47 below locks it.

**The fact sheet's leans.** `C:\Users\Tatenda Bwerinofa\Projects\halfhour-chime\halfhour_chime\
bias\facts.py:70` renders a fact as `{id} [lean {lean}] {text}` and `:73` maps `id` to `lean`;
this file's data-shapes table (the `facts` row) and N-notes give the stored fact as `{"id",
"lean", "text"}` with `lean` one of `UP`, `DOWN`, `NONE`, which are the three words the mockup's
fact rows draw.

Reads added after this follow under "N50".

### N50. Reads taken after N49, before phase 5 was written (2026-10-05, 12:26Z to 12:40Z)

`git rev-parse HEAD` printed `09f881f2213a9a89544367dd8809287f5024f118` at 2026-10-05T12:39:33Z.
Paths are under `frontend/src` unless a line says otherwise.

**A correction to N49's day labels.** The script that produced N49's tables printed a day with
`%d`, so those tables show `FRI 02 OCT`. The mockup's `cday`
(`docs/intel-redesign-mockup.html:489`) returns the day number as `getUTCDate()` gives it, with no
leading zero: `FRI 2 OCT`, `THU 1 OCT`, `MON 28 SEP`. The labels a step pins are the mockup's
form. The epochs, the New York clock times and the group sizes of N49 stand.

**The old hook's test, whole** (`features/intel/specialists/useSpecialistCycles.test.tsx`, 303
lines).

- `makeDs` `:24-83` answers every `request` by `params.domain` and ignores `before`, `since` and
  `action`. Through `pageRange` a domain with rows therefore costs two requests (the second page
  holds only boundary rows, so the loop stops) and an empty domain costs one. It records a count
  (`requestCount`), never the parameters. So a test that has to read the window's `since` and
  `before` can't use `makeDs`; it uses `createFakeDataSource()` (below), whose `requests` list
  holds `{product, action, params}`.
- Its tests, by name: 'gated hydrate folds...' `:106`; 'a live MARKET_BRIEF triggers a
  re-hydrate' `:129`; 'zero rows → empty cycles' `:138`; the cold-open group `:146-208`, which
  holds 'a failed hard hydrate paints error AND logs a structured reason' (it asserts
  `console.error` was called with `'[specialists] query failed'` and an object `{product, mode,
  soft, name: 'RpcTimeoutError', code: 'timeout', reqId: 'r-9'}`), 'a failed SOFT refresh keeps
  the last good cycles', a single-flight test that uses `hold` and `release`, and 'RANGE mounted
  while disconnected defers, then hydrates on connect', which makes the rising edge with
  `setConnState('connected')` and `useConnectionStore.getState().setSnapshot('gc', {state:
  'connected', since: 0, topics: [], lastError: null})`; the cache group `:210-271`; and a local
  `truncatingDs()` `:276-295` with 'sets truncated once the five-page cap is hit' `:297-302`.
- The fixtures `FINDINGS`, `FUSION`, `BRIEFS` and `MECH` `:91-103` use `ISO(1_780_000_000)`.

**`pageRange`, exactly** (`features/intel/specialists/useSpecialistCycles.ts:93-134`). It
normalises each page with `normalizeHistoryRows(rawRows, CURSOR)`, which turns an ISO
`generated_at` into epoch seconds, dedupes by `historyRowKey(rawRows[i])`, and returns `{rows,
truncated}`. The hook `:136-241` is single-flight, starts from `blank`, reads its domains one
after the other, re-reads through `onEachConnect` `:231`, subscribes to `MARKET_BRIEF` `:232`, and
returns `cached ?? IDLE`.

**The shell's test harness, whole** (`test/shellHarness.tsx`, 105 lines).

- `FakeDataSourceImpl.request` `:59-67` pushes `{product, action, params}` onto `requests`,
  answers a `get_history` from `historyReplies` by domain when one is set, and otherwise from
  `replies.get(action) ?? {}`. A reply that is a function is called as
  `Promise.resolve(fn(params))`. So a reply function that throws makes `request` throw
  synchronously, and a rejected request is written as `() => Promise.reject(new Error(...))`.
- `connectionState()` `:71-73` always answers `connected`, so the fake can't hold a hook at the
  connection gate. A test of that gate uses `makeDs` (`setConnState`).
- `renderShell(ui, {ds, product?})` `:87-104` wraps in the data source, the product context
  (defaults `active: 'gc'`, `section: 'chart'`, `facts: {}`, `closes: {}`) and the router.
- It exports functions and types only: `createFakeDataSource`, `renderShell`, `ReplyFn`,
  `FakeDataSource`, `RenderShellOptions`. That is the export shape `testSupport.tsx` has.

**The test setup, whole** (`test/setup.ts`, 122 lines). `configure({ asyncUtilTimeout: 4000 })`
`:9`; an `afterEach` that runs `cleanup()` and `resetAllViewCaches()` `:11-17`; polyfills for
storage, `matchMedia`, `ResizeObserver` and a 2D canvas stub; and `Element.prototype.
scrollIntoView` stubbed at `:119-122`, so a component that calls it needs no guard for the test
environment. `useSpecialistCache` isn't one of the view caches (`lib/viewCache.ts:12` names it in
a comment only), so a test that fills it clears it in a `beforeEach`
(`useSpecialistCache.getState().clear()`), as the old test does at `:16-18`.

**The calendar.**

- `products/tradingCalendar.ts` (whole, 105 lines): `isOpenIgnoringBreaks(cal, ms)` `:39-49`
  takes **milliseconds**. `minutes(hm)` `:18-20` is private to the file. It imports `etFields`,
  `etWallClockToMs`, `currentSessionAnchor` and `sessionOpenForTradeDate` from `./tradingDay`.
- `types/hello.ts:18-29`: `MarketCalendar {tz, open, close, holidays}`, with the comment that
  this client computes only in `America/New_York`; `:45-48`: `market_hours` is null when the
  server sent none or one this client can't compute in. `types/guards.ts:102` is
  `parseMarketCalendar`; `types/guards.test.ts:83-105` tests it.
- `src/booksmart/websocket/hello.py:76-80` (repo root): the server always builds `market_hours`
  (`tz`, `open`, `close`, `holidays`) from `spec.market_hours`. So on the page the calendar is
  null only before HELLO has arrived, or for a zone the client can't compute in.
- `services/mock/fixtures/events.ts:65`, `:78`, `:91`: the mock's product facts carry
  `MARKET_HOURS` for all three products.

**The market's phase** (`shell/useMarketState.ts:60-222`, read at 12:38Z). `MarketPhase` is
`'open' | 'break' | 'closed'` `:69`. `useMarketState()` `:84` returns `MarketState {open, phase,
resumesAt, name, ts, stale}` `:71-82`: `phase` is null before the first `KILLZONE_UPDATE` frame,
`'closed'` when the newest frame is stale, and otherwise the frame's own phase (`'break'` or
`'open'`) `:204`. `marketStripProps(m)` `:215-221` gives the three props `SummaryStrip` takes. The
hook reads the data source and the product context, so it is a page-level read; the BIAS card
takes the phase as a prop.

**Types the new code leans on.** `types/events.ts:593-594`: `AXIS_R_VERDICTS = ['REWARDED',
'UNREWARDED', 'DIVERGENT', 'FLAT'] as const` and the type `AxisRVerdict`. `KillzoneUpdateEvent`
`:429-431`, its name in the event list `:50` and its `WireEventMap` line `:562` are the model for
a new event's three edits.

**`specialistCycle.ts:14-218`.** It imports `bool, finiteNumber, isObject, str` from
`../../../lib/guard` `:17`; `type Bias = 'LONG' | 'SHORT' | 'NEUTRAL'` `:19`; `normalizeFinding`
`:147-170` reads `generated_at` with `finiteNumber`, so it expects a row after
`normalizeHistoryRows`, and sets `degraded: bool(row.degraded) ?? false`; `parseFlowVote`
`:178-195` accepts a JSON string or an object; `normalizeFusion` `:197-215` reads `cycle_mode`,
`cycle_complete` and `dominant_side`.

**The fusion's vocabulary** (repo root). `src/booksmart/ai/specialists/fusion.py:200` and `:517`
(`dominant_side == "TIE"`), `:242-288` (the flow vote's `agreement`: `STALE_CLOCK`, `WARMING`,
`INCONCLUSIVE`, `COHERENT`, `INTERNAL_DISAGREE`, `EMERGING`). Lines 2359 to 2362 of this file
already record `dominant_side` as one of `LONG`, `SHORT`, `TIE`, `NONE`. So the grid's `fusion`
row and the FUSION line's dominant chip have two values besides the two sides, and K30 draws both
as `·` in the grid; the mockup's FUSION line draws `NONE` for them.

**The terminal's words of today that table W reuses.** `features/intel/specialists/PanelNow.tsx`
`:81`, `:124`, `:137`: `no reading`; `:162`: `no specialist cycles yet`.
`features/intel/specialists/FusionStrip.tsx:86`: `no fused panel for this cycle`.

**The shadow-compare pipeline.** Lines 2990 to 2992 and 4472 to 4476 of this file:
`generate_specialist_shadow_cycle` writes `cycle_mode="shadow_compare"`
(`src/booksmart/ai/orchestrator.py:3071`) into the same two staging tables and returns None unless
the LLM specialists are enabled. The page doesn't filter a cycle by its mode, so on the day those
specialists are turned on, a shadow-compare run that is newer at a close would be the run a
column draws. That is a risk with a trigger, not a step; `## Risks and escalation` carries it.

**The mockup, lines N48 doesn't hold** (`docs/intel-redesign-mockup.html`).

- `:293-296`: the banner's `Seg`, aria label "Specialist run cadence", buttons "ON THE HOUR ·
  TODAY" (pressed) and "EVERY 30m CLOSE · PLANNED".
- `:370`: the disclaimer, "Decision support only. Confidence measures how consistently the facts
  agree, not the chance of a winning trade."
- `:465-466`: `brk` lets a state name wrap after an underscore, never inside a word; `sgn` writes
  `+` or the minus sign U+2212, with `en-US` thousands separators and a given number of decimals.
- `:472-479`: `isClose`. `:543`: `shown = { reasons: true, facts: false }`, so the Reasoning fold
  opens and the Facts fold doesn't.
- `:629-635`: `ROWS` is the six `SPEC` keys in order (`svi`, `cumulative_delta`, `liquidity`,
  `large_trades`, `options`, `candles`), a separator, then `fusion`, `bias 4H`, `bias 30m`.
- `:682-689`: `HEAD = {L: 'Longs only', S: 'Shorts only', '·': 'Stand aside'}`, `GLY = {L: '▲',
  S: '▼', '·': '○'}`, `CONF = ['LOW', 'MEDIUM', 'HIGH']`, and the 30m hint 'The last closed 30m
  candle carries the answer, with 15m, 1h and 4h around it.'
- `:724-727`: the 4H hint, 'The last closed 4h candle carries the answer, with 1h and day around
  it.'
- `:863`: a specialist card draws its state through `brk`.

Reads added after this follow under "N51".

### N51. Reads and worked values taken while phase 5 was written (2026-10-05, 12:40Z to 12:47Z)

Paths are under `frontend/src` unless a line says otherwise.

**Reads.**

- `frontend/node_modules/vite/dist/node/chunks/node.js:27393`: an import that doesn't resolve is
  the error `Failed to resolve import "<specifier>" from "<file>". Does the file exist?`. So a
  red test file that imports a module which doesn't exist yet fails as a whole file, before any
  test runs. That is the red output of every phase 5 step whose module is new.
- `Grep` for `MAX_PAGES|PAGE_LIMIT` over `frontend/src`: in the intel feature the two names are
  at `specialists/useSpecialistCycles.ts:57-58`, `:105`, `:110`, `:125` and nowhere else; no test
  imports either from that file. So both can move to `pageRange.ts` and stay private.
- `frontend/contract/ws_contract.json:65-66` at this commit: `specialist_findings` has 17 fields
  (`generated_at, cycle_id, panel_id, specialist_key, bias, state, trajectory, confidence,
  one_line, primary_level, primary_level_role, degraded, failure_class, retry_count, latency_ms,
  provider, model`; step 1.9 adds `cells`), and `fusion_panels` has 12 (`generated_at, cycle_id,
  panel_id, alignment_score, dimensions_aligned, long_alignment_score, short_alignment_score,
  dominant_side, shared_level_weight, flow_vote, cycle_mode, cycle_complete`).
- `features/intel/specialists/specialistCache.ts` (whole, 34 lines): the header comment `:1-17`
  names `useSpecialistCycles` and `IntelTabs`; `import type { SpecialistCyclesResult } from
  './useSpecialistCycles'` `:20`; the store is `{entries, put(key, value), clear()}`.
- `services/mock/fixtures/contract.test.ts:28-97`: the event loop `:68-75` and the domain loop
  `:86-96` each make **one test per name**, titled by the name. So a name added to a list adds a
  test, and a name taken out removes one.
- `services/datasource/MockDataSource.ts:24-200`: `MOCK_ACTIONS` `:29-41`; `request` `:118-129`
  throws `MockDataSource: no handler for action "<action>"` before any delay; `handle` `:159-200`
  is synchronous; `emit` `:71-75`. `MockDataSource.test.ts:1-60`: `ds()` `:4-6`, and the tests
  call `ds().request('gc', <action>, <params>)`. `Grep` for `brief|Brief` over `frontend/src`
  counts no match in `MockDataSource.test.ts`, so no test there covers the three brief actions.
- `products/tradingCalendar.ts:39-49`: a holiday is a New York calendar date written
  `YYYY-MM-DD`, compared with the date of the instant itself. So a test can close a calendar for
  a month by listing its dates.
- `src/booksmart/ai/mech_dimensions.py:113-135` and `src/booksmart/ai/specialists/runtime.py
  :106-133` (repo root): a deferred finding is built with a `failure_class` argument that is
  required. `ai/specialists/contract.py:158` types the field `str | None`, and
  `signals/repository.py:1146` reads a degraded finding with none as `"unlabelled"` in the daily
  digest. So a degraded finding without a class isn't produced by the mechanical dimensions, and
  the backend already has a word for one.
- `docs/intel-redesign-mockup.html:466`: `sgn(0)` gives `0` with no sign. `:772-785`: `cols`,
  `curIdx` and `pick`. A selected close that isn't a column of the new grain moves to the newest
  column at or before it, or to the first column when there is none; a selection that lands on
  the last column is the live view. `:830-832`: "Deferred in view" counts **distinct runs in
  force** over the columns, not columns. `:822`: a cell's label is '{row}, run at {HH:MM} New
  York, {word}' and then ', in force for {n} columns' when it spans more than one; the word is
  `none` for a `·` on an answer row (`fusion`, `bias 4H`, `bias 30m`). `:1013`: at a past close
  the status line is 'as of {HH:MM} NY · return to live to generate'. `:997-1001`: each frame
  button's glyph is that frame's answer at the selected close.
- This file's step 3.1 (line 1580): a scheduled run for the close `14:00:00Z` stores `as_of`
  `14:02:31Z`, the clock when the lock was taken. So a scheduled run's `as_of` is the close plus
  the settle and a moment, and its New York label is HH:02 or HH:32.

**Worked values (measured).** One more Python computation on the host at 12:46:34Z. It imports
the functions of N49's script, reads no file and no database, and writes nothing.

- The 30m columns at now 1790954220, by index: 0 is `03:30Z` (1790911800, 23:30 New York; its
  latest four-hour close is 1790906400, 22:00); 5 is `06:00Z` (1790920800, 02:00); 12 is `09:30Z`
  (1790933400, 05:30; four-hour close 1790920800); 13 is `10:00Z` (1790935200, 06:00; four-hour
  close 1790935200); 19 is `13:00Z` (1790946000, 09:00); 20 is `13:30Z` (1790947800, 09:30;
  four-hour close 1790935200); 21 is `14:00Z` (1790949600, 10:00; four-hour close 1790949600);
  22 is `14:30Z` (1790951400, 10:30); 23 is `15:00Z` (1790953200, 11:00; four-hour close
  1790949600).
- The 1h columns at the same now: 0 is 1790866800 (Thu 11:00, trading day `THU 1 OCT`); 6 is
  1790888400 (Thu 17:00, `THU 1 OCT`); 7 is 1790895600 (Thu 19:00, `FRI 2 OCT`); 20 is
  1790942400 (08:00); 21 is 1790946000 (09:00); 22 is 1790949600 (10:00); 23 is 1790953200.
- The 4h columns: 0 is 1790629200, 1 is 1790647200 (`09-29T02:00Z`), 22 is 1790949600, 23 is
  1790953200.
- A second now, 1790903820 (`2026-10-02T01:17:00Z`, Thursday 21:17 New York), at the 1h grain:
  24 columns from 1790816400 (`10-01T01:00Z`) to 1790902800 (`10-02T01:00Z`); the day groups are
  `THU 1 OCT` 21 and `FRI 2 OCT` 3; the last five columns are `10-01T20:00Z`, `21:00Z`,
  `23:00Z`, `10-02T00:00Z` and `01:00Z`.
- Sample instants: 1790946005 is `13:00:05Z` (09:00 New York), 1790949605 `14:00:05Z` (10:00),
  1790951405 `14:30:05Z` (10:30), 1790953205 `15:00:05Z` (11:00), 1790953500 `15:05:00Z`
  (11:05), 1790954100 `15:15:00Z` (11:15). Now less 4,500 s is 1790949720 (`14:02:00Z`).
- A Saturday: at 1791039600 (`2026-10-03T15:00:00Z`) the latest scheduled 30m close is 1790974800
  (Friday 17:00 New York).
- **The script's `next_run` starts at the next half hour, so it doesn't cover the 150 s after a
  close.** It printed 1790955150 for 1790953300, where K-rule "the earliest scheduled close `c`
  on the frame with `c + 150 > now`" gives 1790953350, because 1790953200 is a scheduled close
  (it is the `NOW` column) and its run isn't due until 1790953350. The two values the step uses
  inside that gap are derived by hand from the rule and from that measured close: at 1790953300
  the next 30m run is 1790953350, and at 1790953350 it is 1790955150. N49's three next-run values
  are outside the gap and stand.

Reads added after this follow under "N52".

### N52. Reads taken at the start of the phase 5 write (2026-10-05, 12:52Z to 13:05Z)

`git rev-parse HEAD` printed `6c2d08707fdec4ecf5f8834a6d5d8b4b106b8a49` at 2026-10-05T12:52:45Z.
Paths are under `frontend/src` unless a line says otherwise.

- **The lint rule on a support file.** `frontend/eslint.config.js` (whole, 31 lines): one block for
  `**/*.{ts,tsx}` `:10` that extends `reactRefresh.configs.vite` `:15`, and no override for a test
  file. `frontend/node_modules/eslint-plugin-react-refresh/index.js:39`: the rule scans a file
  only when its name ends in `.jsx` or `.tsx` (`.js` with `checkJS`); `:301`: the `vite` config
  sets `allowConstantExport: true`. So a `.ts` file of constants and row builders is outside the
  rule by its extension, and a `.tsx` file that exports lower-case functions alone has the export
  shape of `test/shellHarness.tsx`. That is why the fixtures go in `testFixtures.ts` and the hook
  wrapper in `testSupport.tsx`.
- **The connection gate, exactly** (`services/datasource/connectionGate.ts:44-60`).
  `onEachConnect` reads `ds.connectionState(product).state` once; when it is `connected` it calls
  `fn(false)` at once. After that it follows `useConnectionStore`: a change from not connected to
  connected calls `fn(everConnected)`. So with the fake data source, which always answers
  `connected` (`test/shellHarness.tsx:71-73`), a test makes a reconnect by setting the store's
  snapshot for the product to `connecting` and then to `connected`; and a test of a mount that
  starts disconnected replaces the fake's `connectionState` method with one that answers
  `connecting`, then sets the store to `connected`. **This supersedes N50's line that the gate
  test uses `makeDs`**: `makeDs` isn't moved, and the old test file isn't edited in phase 5.
- **The fake's reply rule, exactly** (`test/shellHarness.tsx:59-67`): a `get_history` whose
  `params.domain` has a history reply takes it; anything else takes `replies.get(action) ?? {}`;
  a reply that is a function is called with `params`. So a history reply written as a function
  can count its calls and read `before`, which is how a test serves pages.
- **The old hook, `:46-135`.** `CURSOR`, `MAX_PAGES`, `PAGE_LIMIT` `:56-58`; `type Status` `:65`;
  `SpecialistCyclesResult {cycles, status, truncated}` `:67-71`; `interface DomainRows` `:75-78`;
  `fetchLive` `:81-90`, which uses `CURSOR`; `pageRange` `:93-134`. A page is read with `before`,
  `since` and `limit: 1000`; an empty page ends the read; the rows of a page already seen are
  dropped by `historyRowKey`; a page with no fresh row ends the read; the fifth page sets
  `truncated`; the next `before` is `nextHistoryCursor(rawRows[0], CURSOR)`, the page's first
  row. The old test's `truncatingDs` `:276-295` serves one fresh row a call, an hour older each
  time.
- **`specialistCycle.ts:130-140` and `:279-284`.** `SpecialistCycle {key, cycleId, panelId,
  generatedAt: number | null, findings: Map<string, SpecialistFinding>, fusion, brief, mech}`;
  `buildCycles(findings, fusions, briefs, mechs = [])` returns the cycles ascending by
  `generatedAt`.
- **The product facts** (`types/hello.ts:31-50`): `ProductFacts` carries `root_symbol`,
  `contract`, `price_decimals` and `market_hours`.
- **The mock's timers.** `Grep` for `FAST_EVENTS|MID_EVENTS|SLOW_EVENTS` over `frontend/src` finds
  `services/mock/orchestrator.ts` alone (`:26`, `:27`, `:36`, `:96`, `:116`, `:159`). No test
  reads the three lists, so an event that joins none of them is emitted by the mock only where a
  handler emits it.
- **The mockup's static text** (`docs/intel-redesign-mockup.html:306-447`). The strip `:306-318`:
  `<h1>INTEL</h1>`, the chip `#viewing`, `#prev` (aria "Earlier close", `‹`), `#cycT`, `#next`
  (aria "Later close", `›`), `#cycS`, the button `#live`, then the killzone chip. The BIAS head
  `:327-336`: `<h2>BIAS</h2>`, a chip of the root symbol and the contract (`GC`, `GCZ6`), then
  the `Seg` "Bias frame" with `30m` and `4H`. The card `:342-370`, in order: the frame and its
  hint; GENERATE NOW, the status line and the next-run line; the verdict with the word
  `confidence`, three pips and the confidence word; the since line; the summary; the fold
  "Reasoning" with "Reasons for", "Reasons against" and "What would change it"; the byline; the
  disclaimer; the fold "Facts". The delta card `:378-395`: key, state, chip, the counted line,
  the one-line sentence, the cells, and the fine line "per timeframe: the delta, the price change
  over the same window, then the reward check: ✓ rewarded · ~ unrewarded · ✗ divergent. A dim
  cell is under its delta floor: it keeps its word and the card doesn't count it." The candles
  card `:397-410`: key, state, chip, the vote line, the cells, the H12 sentence, and the fine
  line "candle state, then flow: ◆ with · ◇ against · · flat, then lean: ▲ up · ▼ down · ○
  none". Fusion `:412-418`: `<h2>Fusion</h2>`, "long {n} · short {n} · dominant {chip} ·
  dimensions {n} · flow {word}", and the chip `mech-dimensions-v1`. Cycles `:426-447`:
  `<h2>Cycles</h2>`, the `Seg` "Cycle frame" (`4H`, `1H` pressed, `30m`), the span line, the
  grid, the legend's five entries ("long", "short", "neutral, or stand aside", "defer", "one run,
  still in force"), the rule line, and "Deferred in view". `:650`, `:657`, `:677`: the candles
  card's last cell is labelled `1d`.

Reads added after this follow under "N53".

### N53. Reads behind steps 5.1 to 5.18, and what the write corrected (2026-10-05, 13:05Z to 13:20Z)

Every path is under `frontend/src` unless it says otherwise. Read from the working tree; the path
check of the TOOLS line lists no file named here.

- **Every finding is built by one function.** `features/intel/specialists/PanelNow.test.tsx:25-37`
  and `CycleTimeline.test.tsx:189-203` build a `SpecialistFinding` through `normalizeFinding`.
  `Grep` for `specialistKey:|: SpecialistFinding\b|as SpecialistFinding` over `frontend/src` finds
  one construction, `specialistCycle.ts:155`, inside `normalizeFinding` (`:147`). So two new
  required fields on the type (step 5.10) break no object literal, and the caller's `npx tsc -b`
  isn't put at risk by that step.
- **The lists the terminal declares.** `types/events.ts:24` `CONTRACT_EVENT_TYPES`, whose last
  entry is `'NEWS_STATE'` at `:53`; `:429` `KillzoneUpdateEvent`; `:536` `WireEventMap`; `:593-594`
  `AXIS_R_VERDICTS` and `AxisRVerdict`. `types/history.ts:17` `CONTRACT_HISTORY_DOMAINS`, `:58`
  `ContractHistoryDomain`.
- **The mock's builders are full Records.** `services/mock/fixtures/events.ts:1125`
  `EVENT_BUILDERS: Record<ContractEventType, EventBuilder>`, `:1157-1162` `buildEvent`.
  `services/mock/history.ts:234` `ROW_BUILDERS: Record<ContractHistoryDomain, RowBuilder>`; `:32`
  `CURSOR_FIELD` (a Partial, default `'timestamp'` at `:63`); `:115` `ISO_CURSOR_DOMAINS`; `:150`
  `STEP` (a Partial); `:23` `HISTORY_ANCHOR_S = 1_780_000_000`; `:724` a row's cursor is the anchor
  less a multiple of the step; `:782` the cursor field alone is written as ISO text. So a name
  added to either list without its builder fails `npx tsc -b` and not vitest, which is why step 5.4
  adds the builders in the same commit as the names.
- **The contract test makes one test for each name.** `services/mock/fixtures/contract.test.ts`:
  `:35` 'event types plus the declared-unused ones equal the contract event keys'; `:50` 'history
  domains plus the declared-unused ones equal the contract history keys'; `:68-69` one `it` for
  each entry of `CONTRACT_EVENT_TYPES`; `:86-87` one for each entry of `CONTRACT_HISTORY_DOMAINS`.
  Step 5.3 edits the JSON alone, so exactly the two tests at `:35` and `:50` fail; step 5.4 adds
  two event names and one domain name, so three tests are added.
- **The mock data source.** `services/datasource/MockDataSource.ts`: `MOCK_ACTIONS` `:29-41` is a
  `Set` of eleven names (`login`, `subscribe`, `get_hello`, `get_history`, `get_bars`,
  `get_large_trades`, `get_settings`, `set_settings`, `list_briefs`, `get_brief`,
  `generate_brief`); `MockDataSourceOptions {latencyMs?, onSnapshot?}` `:45-49`; `emit(product,
  eventType, payload)` `:71-75` is public and calls each listener synchronously; `request`
  `:118-129` throws `MockDataSource: no handler for action "<action>"` at `:124` for a name outside
  the set, then waits out the latency, then throws when disposed (`:127`), then calls `handle`;
  `handle` `:159-200` is a `switch` whose default throws the same text (`:198`).
  `MockDataSource.test.ts`: `ds()` at `:4`; two `describe` blocks (`:8`, `:131`); no test names a
  brief action, so phase 6 deletes no test there.
- **The cache's one import.** `features/intel/specialists/specialistCache.ts:20` imports the type
  `SpecialistCyclesResult` from `./useSpecialistCycles`, and nothing else in `frontend/src`
  imports that type (`Grep` for `SpecialistCyclesResult`: the hook `:67`, `:73`, `:136`, `:155`,
  and the cache `:20`, `:23`, `:24`). `Status` is named twice in the hook, `:65` and `:69`. So step
  5.2 moves both and leaves no use behind.
- **The mockup's grid, read again for the words.** `docs/intel-redesign-mockup.html`: `ROWS`
  `:629-634`, where `fusion`, `bias 4H` and `bias 30m` carry `ans: true`; `:822` a cell's aria
  text, with `none` for `·` on an `ans` row and `WORD[v]` otherwise; `:796` the day header's three
  lengths; `:804` the column text; `:807` the column's aria text; `:829` the span line, on `cday`;
  `:830-832` the deferred count over a `Set` of runs; `:834` the rule line; `:843` `#cycS`, where
  the suffix shows when the run's index differs from the selected column's; `:852` the viewing
  chip. `renderCards` `:855-891`, `renderDelta` `:893-910` and `renderFusion` `:912-931` are quoted
  in N52's reading and in step 5.18; the H12 mapping is at `:890`.
- **`running_frame`.** The actions table of the Decisions section and N32: the frame of the run in
  flight when a request was refused, and null when it was accepted. The reply is the page's only
  source of a run in progress that it didn't start.

**Corrected while writing.** (1) The first BIAS test, 'live shows the newest run of the frame',
was drafted with a 10:30 run and a run on demand alone. At `NOW_S` the 11:00 close would then be
450 s old with no run stored, and the status line would carry W2's suffix. The test as written adds
the 11:00 run. (2) `resolveSelection` takes the close seconds of `gridColumns`, not the model's
column objects, so the page can resolve the selection before it builds the model.

**Counts on disk for steps 5.1 to 5.18.** Step 5.4 adds 3 tests to `contract.test.ts`; 5.5 adds 4
to `MockDataSource.test.ts`; 5.7, 24 in a new file; 5.9, 9 in `specialistCycle.test.ts`; 5.11, 17
in a new file; 5.13, 16 in a new file; 5.15, 21 in a new file; and 5.17, 50 more in that file (24
on the strip and the specialists' cards, 19 on the BIAS card, 7 on the since line). Each count was
added up from the `rows` column of its step's table. **Superseded for step 5.17 by N54:** the
`signed` row (5 tests) was removed, so the step adds 45 (19, 19 and 7) and step 5.18 ends at 66.

Reads added after this follow under "N54".

### N54. Reads for steps 5.19 to 5.32, and one correction to step 5.17 (2026-10-05, 13:08Z to 13:22Z)

Every path is under `frontend/src` unless it says otherwise. Read from the working tree at
`01fa627b15b57b96d15a092740a9666036a05354` (`git rev-parse HEAD` at 13:20:11Z); the path check of
the TOOLS line lists no file named here.

- **The test double.** `test/shellHarness.tsx` (105 lines): `ReplyFn = (params) => unknown`;
  `FakeDataSource` carries `emit(product, event, payload)`, `setReply(action, value | ReplyFn)`,
  `setHistoryReply(domain, value | ReplyFn)`, `prime(...)` and `requests`, a list of `{product,
  action, params?}`. `request` `:59-67` pushes to `requests`, picks the history reply by
  `params.domain` for `get_history` and `replies.get(action) ?? {}` otherwise, calls a function
  reply with `params`, and returns `Promise.resolve(...)` of the result. So a reply function that
  throws does so synchronously out of `request`, and a reply function may return a rejected
  promise or one that a test settles later. `connectionState()` `:71-73` always answers
  `{state: 'connected', since: 0, topics: [], lastError: null}`. `createFakeDataSource()` `:77`.
  `renderShell(ui, {ds, product?})` `:87-104` wraps in `MemoryRouter`, `ToastProvider`,
  `DataSourceContext.Provider` and `ProductContext.Provider`, whose defaults are `active: 'gc'`,
  `section: 'chart'`, `facts: {}`, `closes: {}`.
- **The test setup.** `test/setup.ts`: `:9` `configure({asyncUtilTimeout: 4000})`; `:11-17` an
  `afterEach` that runs `cleanup()` and `resetAllViewCaches()`; `:119-122` a no-op
  `Element.prototype.scrollIntoView` where jsdom has none. So a component may call
  `scrollIntoView` under test, and a test that asserts the call spies on the prototype.
  `resetAllViewCaches` doesn't know the specialist cache, which is its own zustand store, so a
  test file that uses that cache clears it itself (`useSpecialistCycles.test.tsx:16-18`).
- **The old hook, as the model of the new ones.** `features/intel/specialists/
  useSpecialistCycles.ts:136-235`: `useDataSource()` from `app/dataSourceContext`; the cache key
  `${product}|LIVE`; `useSpecialistCache((s) => s.entries[key])`; an effect with an `aborted`
  flag, a single flight (`inFlight`, and `rerun` giving one trailing soft run), `setResult`
  through `useSpecialistCache.getState().put(key, value)`, and `isWarm()`. A hard run over a warm
  cache refreshes without a loading state. The domains are read one after another. A failure
  logs `console.error('[specialists] query failed', {product, mode, soft, name, message, reqId,
  code})` and shows the error state only when there is nothing to keep. `onEachConnect(ds,
  product, () => void run())` starts the hard run, and `ds.subscribe(product, 'MARKET_BRIEF', ()
  => void run(true))` the soft one. Its header comment `:1-35` gives the reason for the cache:
  operator item 10 of 2026-07-26, a return to the page must not show an empty state while it
  reloads. Its test file renders with `renderHook(..., {wrapper: wrapper(ds)})`, waits with
  `waitFor`, and spies `console.error` with an empty implementation in the error tests.
- **The connection store.** `store/connection.ts`: `useConnectionStore` with `setSnapshot(product,
  snapshot)` (`:13`, `:19`) and `reset()` (`:14`, `:21`). `onEachConnect` follows this store after
  mount (N50), so a test drives a connect and a reconnect through `setSnapshot`.
- **The components the page reuses.** `components/Seg.tsx`: `SegOption<T> {value, label:
  ReactNode, disabled?, title?}` and `SegProps<T> {options, value: T | null, onChange, ariaLabel,
  className?}`; it draws `div.seg` with `role="group"` and `aria-label`, and a button for each
  option with `aria-pressed` and `disabled`. `components/Toast.tsx`: `ToastProvider` draws `<div
  class="toast" role="status">` with the message; `components/toastContext.ts` exports
  `ShowToast`, `ToastContext` and `useToast()`. `components/EmptyState.tsx`: `{icon?, title,
  description?, chips?, note?}` draws `div.empty` with an `h3` for the title and a `p` for the
  description when there is one. `components/Chip.tsx`: `{k?, children, goto?, onClick?,
  className?, title?}`, a `span.chip.num`, or a button when it has a `goto` or an `onClick`.
- **History rows.** `lib/historyRow.ts`: `normalizeHistoryRows(rows, cursorField)` turns `ts`,
  `timestamp` and the cursor field from ISO text to epoch seconds and leaves every other field;
  `nextHistoryCursor(row, cursorField)` is the floor of the oldest cursor plus 1, so the boundary
  second is always fetched again; `historyRowKey(row)` is `JSON.stringify(row)`.
- **The types the cards read.** `features/intel/specialists/specialistCycle.ts:55-74`
  `SpecialistFinding {key, cycleId, panelId, generatedAt, specialistKey, bias, state, trajectory,
  confidence, oneLine, primaryLevel, primaryLevelRole, degraded, failureClass, retryCount,
  latencyMs, provider, model}`; `:83-97` `FusionPanel` with `alignmentScore, dimensionsAligned,
  longAlignmentScore, shortAlignmentScore, dominantSide, sharedLevelWeight, flowVote, cycleMode,
  cycleComplete`; `FlowVote {direction, vote, agreement, quality}`.
- **The terminal's number formats** (`products/format.ts`, read whole). `fmtPrice(v, decimals)`
  is `v.toFixed(decimals)`, with no thousands separator, and `—` for null. `fmtDeltaFull(v)` is
  always signed, with `+` or U+2212, and a thousands-separated integer, so `fmtDeltaFull(0)` is
  `+0`. `fmtSigned(v, decimals)` is always signed with fixed decimals and no thousands separator,
  so `fmtSigned(0, 1)` is `+0.0`. Every price on the terminal goes through `fmtPrice` (Structure,
  Options, Tape, and `features/intel/specialists/PanelNow.tsx:35`), and every delta through
  `fmtDeltaFull`. N18 had recorded `fmtDeltaFull` as "the mockup's delta" and `fmtSigned` as "the
  mockup's points".
- **The design rule on styles.** `frontend/DESIGN.md:261-262`: "Do style a component through CSS
  classes that consume tokens, never through an inline style that reads a variable (plan D25)."
  A `Grep` for `style=\{` over `frontend/src/features` finds inline styles that carry a computed
  size or a layout constant (`features/orderflow/TapeList.tsx:69`, `:77`) and none that reads a
  variable outside the perf page. So a day header's span, which is a count, may be an inline
  `gridColumn`, and nothing else on the new page uses an inline style.
- **The mockup, read again for the words** (`docs/intel-redesign-mockup.html`). `:465` `brk`: a
  state may wrap after an underscore (the text, then a `<wbr>`), so a card's text content is the
  state unchanged. `:466` `sgn`. `:777-784` `curIdx`. `renderCards` `:855-891`: a top-row card is
  `section.panel.spec` with a head row (the key, and an optional chip `d.chip`, which is M3's
  `from cache` and isn't built), the state through `brk`, a row with the vote chip, `p.one` the
  sentence, and a foot row with the level chip when there is a level; `#candVote` is 'votes the
  30m lean: ' and the lean word of the cell at index 1; a candle cell is its `tf` (and a tag
  span), the state through `brk`, and '{flow word} · ' with the lean word; `:890` the three H12
  sentences. `renderDelta` `:893-910`: `#dState`, `#dChip`, `#dCount` 'counted N of 7
  timeframes', `#dOne`; a cell is its tf, `sgn(dv)` with class `up` or `dn`, `sgn(rt, 1) + '
  pts'`, and the verdict word; a cell has class `low` when it is below the floor or FLAT; the
  last cell is `session` with 'not scored'. `renderFusion` `:912-931`: 'long <b> · short <b> ·
  dominant {chip} · dimensions <b> · flow <b>', where a dominant `·` draws the chip `NONE` and
  anything else the vote element. The bias `:934-1035`: `hl(fam, on)` toggles class `hl` on
  `[data-fam]`; a fold carries `aria-expanded`, `▾` or `▸`, and `HIDE` or `SHOW`; a fact chip is
  a button whose text is the id, with aria 'Open fact {id}', whose click opens the Facts fold,
  flashes the row for 1,600 ms and calls `scrollIntoView({block: 'nearest'})`, and whose hover or
  focus highlights by the id's first letter; `#gen` is disabled when the view isn't live or a run
  is in flight; `#gstat` has `role="status"`; `#bHead` is '{glyph} {Head}'; the pips are filled
  up to the confidence's index; `#bSince`; `#bNext` shows only when live; the counts read '{a}
  for · {b} against · {c} would change it' and '{n} on the fact sheet'; a fact row is `<b>` the
  id, `<i>` the lean word (`UP`, `DOWN`, `NONE`) and `<span>` the text; the byline is 'via
  {model} • {head}'. The static HTML `:327-372`: the head `<h2>BIAS</h2>`, the chips `GC` and
  `GCZ6`, the Seg with aria "Bias frame" (`30m`, `4H`, each button followed by its glyph), `.hd`
  with the frame and the hint, the gen row, the verdict with the word `confidence`, the since
  line, the summary, the fold "Reasoning" ("Reasons for", "Reasons against", "What would change
  it"), the byline, the disclaimer "Decision support only. Confidence measures how consistently
  the facts agree, not the chance of a winning trade.", and the fold "Facts". The delta panel is
  at `:378-395`, the candles at `:397-410` (`<p class="fine"><b id="h12">` and then the second
  fine line), the fusion at `:412-418`, and Cycles at `:426-447` (the Seg with aria "Cycle
  frame": `4H`, `1H` pressed, `30m`; the legend; the rule; `<dt>Deferred in view</dt>`).

**Corrected by these reads: step 5.17 drafted a second number formatter.** Its first table had a
row 'a number is signed the mockup's way' (5 rows) on a function `signed` in `intelView.ts`. That
function would duplicate `fmtDeltaFull` and `fmtSigned`, which the terminal already uses for the
same two quantities. The row and the function go: step 5.17 adds 45 tests, not 50 (19 on the
strip and the specialists' cards, 19 on the BIAS card, 7 on the since line), and step 5.18 ends
at 66 passed, not 71. N53's count sentence is superseded by this one. The cards format through
`products/format.ts`, and the three places where that differs from the mockup's own text are
departure M18. The same reads change one sentence of phase 5's opening: a component test asserts
a class in two places, `itl-low` on a dim delta cell and `itl-hl` on a highlighted card, because
each is a state the trader sees and no text or role carries it.

Reads added after this follow under "N55".

### N55. Reads taken while steps 5.19 to 5.32 were laid out (2026-10-05, 13:22Z to 13:33Z)

Paths are under `frontend/src` unless a line says otherwise. HEAD as in N54.

- **`pageRange` never stops on a short page** (`features/intel/specialists/
  useSpecialistCycles.ts:93-134`, read again). The loop ends on an empty page (`:114`), on a page
  with no row it hasn't seen (`:123`), on the fifth page (`:125-128`, which sets `truncated`), or
  on a null cursor (`:130`). A page shorter than `limit` doesn't end it. So a domain with rows
  always costs a second request, which re-reads the oldest second and finds nothing new, and an
  empty domain costs one (N50 measured the same on the old test). A hook test therefore never
  asserts a total request count. It counts **reads**: the `get_history` requests of a domain
  whose `before` is the first page's value, `NOW_S + 300`, which is 1790954520 under the fixed
  clock.
- **Worked pages for the paging test.** Twelve finding rows, six at 1790949605 and six at
  1790953205, served seven to a page, ascending: page 0 holds the last row of the 10:00 run and
  the six of the 11:00 run, and its first row gives the next cursor 1790949606; page 1 holds the
  six rows of the 10:00 run, five of them new; page 2 holds the same six, none new, and ends the
  read. With paging broken after page 0, the 10:00 cycle has one finding and not six.
- **The calendar is null only before HELLO, on all three products.** `types/guards.ts:68-83`
  `parseMarketCalendar` returns null unless `tz` is `America/New_York` and the other fields
  parse. `src/booksmart/products/gc.py:56`, `es.py:73` and `nq.py:71` (repo root) each set
  `tz=ZoneInfo("America/New_York")`, and `src/booksmart/websocket/hello.py:76-80` always builds
  the block (N50). So a page with no calendar is a page whose HELLO hasn't arrived, and it shows
  the loading words of W14 until it has.
- **`SummaryStrip`** (`components/SummaryStrip.tsx`, 95 lines, read whole). Props `:21-47`:
  `title`, `children`, `live` (default true), `marketOpen`, `marketPhase`, `resumesAt`, `note`,
  `asOf`. It draws `div.strip` with `span.title`, then the children, then, when `live` is true,
  `span.live` holding a dot and one label: `LIVE`, `MARKET CLOSED`, `SCHEDULED BREAK` (with ` ·
  RESUMES {HH:MM} ET` when it knows), or nothing before the first frame (`:63-77`). So the
  strip's last element is already a `LIVE` word that means the market is open.
- **The mockup's strip** (`docs/intel-redesign-mockup.html:306-318`, `:840-853`, `:1062-1065`):
  `<h1>INTEL</h1>`, a grow, the chip `#viewing` (hidden when live), the stepper (`#prev` with
  aria "Earlier close" and `‹`, `#cycT`, `#next` with aria "Later close" and `›`), `#cycS`, the
  button `#live`, and the `KZ` chip. `#prev` is disabled at the first column and `#next` at the
  last. `#live` reads `LIVE` and is disabled when the view is live, and reads `RETURN TO LIVE`
  otherwise; its click, and the Escape key, set the selection to none. `stepBy(d)` `:786` moves
  the selection one column. The mockup's `LIVE` means the view is live, which is a second
  meaning of the word that `SummaryStrip` already shows; departure M19 settles it.
- **More of the mockup's words.** `:543` `shown = {reasons: true, facts: false}`, and nothing
  resets it when the frame changes (`:1014-1033` redraw the content, then call `folds()`).
  `:686`, `:724` the two hints: 'The last closed 30m candle carries the answer, with 15m, 1h and
  4h around it.' and 'The last closed 4h candle carries the answer, with 1h and day around it.'
  `:517` `TOPROW = ['svi', 'liquidity', 'large_trades', 'options']`, the four cards of the top
  row. `:629-635` `ROWS` has one separator, between `candles` and `fusion`. `:763` `CHIP`: `▲
  LONG`, `▼ SHORT`, `· NEUTRAL`, `DEFER`. `:765` `voteEl`. `:766` `FLOWW`: `◆ with`, `◇
  against`, `· flat`. `:767` `LEANW`: `▲ up`, `▼ down`, `○ none`. `:770` `AXR`: `✓ REWARDED`,
  `~ UNREWARDED`, `✗ DIVERGENT`, and `·` for FLAT. `:650`, `:657`, `:677` the candle cells' tags:
  `H12` on `15m`, `STATE` on `30m` and `4h`, none on `1h` and `1d`. `:801` the grid's corner
  label 'close · NY'. `:819-823` a cell is a button whose text is its vote letter and whose click
  picks the first column of its span; `:805` a column button carries `sel` when it is the
  selected one. `:928` the FUSION line draws the chip `NONE` for no dominant side. `:439-445`
  the legend: `L` 'long', `S` 'short', `·` 'neutral, or stand aside', `D` 'defer', and a wide
  `L` 'one run, still in force'. `:832` 'none in view'.

Reads added after this follow under "N56".

### N56. Corrections made while steps 5.19 to 5.32 were written (2026-10-05, from 13:33Z)

`git rev-parse HEAD` printed `cc55758fad2824c64d964727865a51d922836f52` at 13:33:27Z. The headers
of N55 and N56 first carried typed end times that were ahead of the clock (13:40Z); both are now
set against that stamp.

- **Each HELLO gives a product a new facts object.** `frontend/src/products/ProductProvider.tsx:
  87-88`: `const f = parseProductFacts(raw); if (f) setFacts((prev) => ({ ...prev, [product]: f
  }))`. So `facts.market_hours` has a new identity after every reconnect while its content is the
  same. A hook that restarted its effect on that identity would read twice on each reconnect (once
  from `onEachConnect`, once from the restart), so the new hooks key their effect on the
  calendar's content (`tz`, `open`, `close`, and the holidays joined), not on the object.
- **A deferred finding is never blank.** `src/booksmart/ai/mech_dimensions.py:113-137`, `_defer`:
  `bias="NEUTRAL"`, `state=DEFER_STATE[key]`, `one_line=_DEFER_LINE.get(failure_class, f"No read
  this cycle ({failure_class}).")`, `degraded=True`, with the docstring "never to a blank card".
  `src/booksmart/ai/specialists/runtime.py:115-133` builds the same shape for the LLM path.
- **What today's card draws.** `frontend/src/features/intel/specialists/PanelNow.tsx:24-143`:
  `FindingBody` draws `finding.state ?? '—'`, the one-line, the level as `fmtPrice(primaryLevel,
  decimals)` then a space and the role, and a badge `NOT BUILT` or `DEGRADED · {failureClass}`;
  `DimensionCard` draws `no reading` in place of the body when the finding is undefined, and its
  head badge `{biasGlyph(bias)} {bias ?? '—'}` in both cases.

- **`biasView` gains `empty`, so step 5.17 adds 46 tests and step 5.18 ends at 67.** The BIAS
  card needs the words for "no run to show" (W1 live, W12 at a past close), and W12 names the
  frame's latest close at or before the selected column. `biasView` already holds the calendar,
  the frame and the selection, so it returns the text and the card draws it. Step 5.17's second
  table gained one test ('with no run to show, the card is told which words to draw'), which
  makes the three tables 19, 20 and 7. This supersedes N54's counts of 45 and 66. Rejected: the
  card taking the calendar and the selection as props to work the close out itself (a component
  would then hold a clock rule).
- **A card with no stored finding draws no vote chip.** M16 said the `options` card of a product
  with no options read shows "no reading" and a `DEFER` chip, which runs two cases together. A
  specialist that defers stores a finding with `degraded` true: the card then draws the `DEFER`
  chip with the stored state and sentence. A card with no stored finding at all (W9, or a key the
  run didn't store) draws `no reading` and no chip, because nothing reported a deferral. The
  backend can't produce the mixed case that M16's first wording drew (a `DEFER` chip over "no
  reading"), because a deferred finding always carries a state and a sentence (the read above). M16 is
  amended in place, dated.
- **Phase 5 asserts two classes, in three files.** `itl-low` in the delta card's test, and
  `itl-hl` in the specialist card's test and in the page's test of phase 6, where a hover on a
  fact chip has to reach the cards. The opening of phase 5 says so.

### N57. The check of steps 5.25 to 5.32 against the mockup (the third run, 2026-10-05, 14:27Z to 14:44Z)

`git rev-parse HEAD` printed `4043223e00cd16f613445d735153187c3cdb40cc` at 14:27:08Z and
`a0f5cc3526461fa62fe27edf2e0e5b4bed8ab59c` at 14:43:30Z. The second run wrote steps 5.25 to 5.32
in one write and ended before it wrote down its check (delta 3, section 3 item 2). This is that
check, done once: each step read against `docs/intel-redesign-mockup.html` at `bab53de5` (`:306-
453` for the markup, `:763-770` for the word tables, `:788-838` for the grid, `:855-931` for the
cards, `:934-969` for the folds and the fact chip, `:974-1035` for the BIAS card) and against the
fixtures table of phase 5.

**What agrees, so no step changes for it.**

| step | what was compared | the mockup |
|---|---|---|
| 5.25, 5.26 | a card's order: the key, the state, the vote chip, the sentence, the level chip | `:859-872` |
| 5.25, 5.26 | the vote chip's four texts | `CHIP`, `:763` |
| 5.25, 5.26 | the FUSION line's order and words, 'long · short · dominant · dimensions · flow' | `:415` |
| 5.25 | the default fusion row of `cyclesOf(C1000)` gives 'long 3 · short 1 · dominant ▲ LONG · dimensions 3 / 5 · flow COHERENT' | step 5.17's `fusionLine` row holds the same five values |
| 5.27, 5.28 | the delta card's head: the key, the state, the chip, the counted line; then the sentence, the cells, the fine line | `:378-389`, `:895-898` |
| 5.27, 5.28 | a delta cell: the name, the delta, the price change and ' pts', the reward word | `:900-906`, `AXR` `:770` |
| 5.27, 5.28 | a cell is dim when it is under its floor or `FLAT` | `:908` |
| 5.27, 5.28 | the session cell reads 'not scored' | `:909` |
| 5.27, 5.28 | the delta card's fine line, word for word | `:389` |
| 5.27, 5.28 | the candles card's head: the key, the state, the chip, the vote line; no sentence | `:397-404`, `:877` |
| 5.27, 5.28 | a candles cell: the name with its tag, the state, then '{flow} · {lean}' | `:880-887`, `FLOWW` `:766`, `LEANW` `:767` |
| 5.27, 5.28 | the tags `H12` on 15m, `STATE` on 30m and 4h, and `1d` as the last name | `:650`, `:657` |
| 5.27, 5.28 | the H12 sentence's three forms, and the candles card's fine line | `:890`, `:408` |
| 5.29, 5.30 | the head: `Cycles`, the "Cycle frame" switch in the order 4H, 1H, 30m, the span line | `:427-435`, `:829` |
| 5.29, 5.30 | the day label rule, the corner label, a column button's text and name | `:796`, `:801`, `:803-808` |
| 5.29, 5.30 | a cell is a button named '{row}, run at {HH:MM} New York, {word}[, in force for n columns]', and a click picks the first column of its span | `:819-823` |
| 5.29, 5.30 | the nine rows and the one separator | `ROWS`, `:629-635`, `:812` |
| 5.29, 5.30 | the legend's five entries, the rule line, 'Deferred in view', 'none in view' | `:439-447`, `:832-834` |
| 5.31, 5.32 | the head: `BIAS`, the product chip, the "Bias frame" switch with a glyph inside each button | `:327-333`, `:997-1001` |
| 5.31, 5.32 | the card's top: the frame and its hint, the button, the status line with the role `status`, the next line | `:342-348` |
| 5.31, 5.32 | the verdict, `confidence`, three pips, the confidence word, the since line | `:349-353`, `:1005-1009` |
| 5.31, 5.32 | the body's order: the summary, the Reasoning fold, the byline, the disclaimer, the Facts fold | `:355-368` |
| 5.31, 5.32 | a fold's `aria-expanded`, `▾` or `▸`, `HIDE` or `SHOW`, and the two counts | `:935-942`, `:1020-1021` |
| 5.31, 5.32 | a fact chip: its name, the click that opens the Facts fold, `scrollIntoView({block: 'nearest'})`, the flash of 1,600 ms, the hover and the focus | `:944-959` |
| 5.31, 5.32 | a fact row: the id, the lean word, the text | `:1025-1029` |
| 5.31, 5.32 | the disclaimer, word for word | `:366` |
| 5.17, 5.18 | the other frame's run: the button stays `GENERATE NOW` and is off, and the line gains ' · a {frame} run is in progress' with the frame's label | `:976-977`, `:982` |
| 5.31, 5.32 | at a past close: 'as of {HH:MM} NY · return to live to generate', no next line, 'Run on the {HH:MM} NY close' | `:1009-1013` |

**Three extensions for states the mockup never draws, already in the steps and kept.** A delta
cell with no verdict is dim, as `deltaCount` leaves it out (the mockup's cells always have one).
A blank stretch of the grid isn't a button (the mockup's sample has a run in every column). At a
past close the card draws the stored run in the mockup's order (the mockup says so in words,
`:370`, and writes out the live run only).

**Corrections. Each is decoration or layout that a step left unsaid; none changes a test's
count or an assertion.** A class below is the mockup's own with the prefix `itl-` (K36).

| # | step | what the step now says | the mockup |
|---|---|---|---|
| 1 | 5.26 | on the FUSION line, no dominant side draws `NONE` inside a plain chip, not as bare text | `:928` |
| 2 | 5.28 | a delta value carries `itl-up` when it is above zero and `itl-dn` when below; a reward word carries `itl-up` for `REWARDED`, `itl-un` for `UNREWARDED`, `itl-dn` for `DIVERGENT`; the session cell carries `itl-ses` | `:903`, `:905`, `:770`, `:909` |
| 3 | 5.28 | a candles cell's lean word carries `itl-up` for `▲ up` and `itl-dn` for `▼ down` | `:883`, `:767` |
| 4 | 5.30 | a column button carries `itl-hr`, with `itl-now` on the last and `itl-sel` on the selected one; the label and the cells of the three rows under the separator carry `itl-ans`; a cell carries `itl-tc`, its vote's class (`itl-L`, `itl-S`, `itl-D`, none for `·`), and `itl-sel` when its span holds the selected column | `:805`, `:813`, `:818-819` |
| 5 | 5.30 | a blank stretch is an empty `div` with its span and no class | none: the state isn't in the mockup |
| 6 | 5.30 | the grid's scroller opens at its newest column: when the component mounts and when `grain` changes, the wrapper's `scrollLeft` is set to its `scrollWidth`; a selection doesn't move it | `:835-837`, `:1056` |
| 7 | 5.32 | the status element carries `itl-busy` while the button reads `GENERATING…`; a frame button's glyph carries `itl-up` for `▲` and `itl-dn` for `▼`; a fact row's lean word carries `itl-up` for `UP` and `itl-dn` for `DOWN`; a filled pip carries `itl-f`; the verdict carries `itl-L`, `itl-S` or `itl-N` beside `itl-verdict` | `:978`, `:1000`, `:1028`, `:1008`, `:1005` |

Why no test for them: a class that only colours is formatting, and a test on it would be a
change detector (AGENTS.md, `pin-the-defect`). The two classes that carry meaning keep their
tests (`itl-low` and `itl-hl`, N56). Correction 6 has no test because jsdom lays nothing out:
`scrollWidth` is 0 there, so an assertion would pass for a component that never scrolls. The
caller looks at it once in a browser, in phase 6's check of the page.

**What phase 6 owes these steps.** Its stylesheet holds a rule for every `itl-` name that a
phase 5 component carries, and its last step counts them: the set of `itl-` names in the
`.tsx` files under `features/intel/` minus the set of `.itl-` selectors in `intel.css` is empty.

### N58. The third run's measurements and reads (2026-10-05, from 14:46Z)

Each entry is written in the step that took it.

- **The path check, run at 2026-10-05T14:46:04Z** (`git rev-parse HEAD` printed
  `a0f5cc3526461fa62fe27edf2e0e5b4bed8ab59c`). `git diff --name-only bab53de5 HEAD -- src tests
  frontend docs/intel-redesign-mockup.html alembic scripts/signal_review_dossiers.py
  scripts/candle_replay.py scripts/deploy.ps1 docker-compose.yml pyproject.toml .env.example`
  lists 37 files: `frontend/scripts/headless-heatmap.mjs`,
  `frontend/src/components/KitchenSink.tsx`, 15 under `frontend/src/features/chart/`, 9 under
  `frontend/src/features/heatmap/`, 4 named `frontend/src/store/chartSettings*`, and the seven
  acceptance files of the 11:15Z check (three under `src/booksmart/`, four under `tests/`). The
  mockup, `alembic/`, `scripts/deploy.ps1`, `docker-compose.yml`, `pyproject.toml`,
  `.env.example` and the two scripts aren't in the list. `ls alembic/versions` still ends at
  `0049_news_items_event_time_utc.py`. `Grep` over this file for `features/chart|features/heatmap|
  chartSettings|headless-heatmap|KitchenSink|acceptance` finds the TOOLS line, the two earlier
  records of this same check (in N24 and N29) and one unrelated sentence of N12, and no citation of a
  line in any of the 37 files. So the citations against `bab53de5` hold for every file this plan
  cites.
- **Later stamps of the third run.** `git rev-parse HEAD` printed
  `a0f5cc3526461fa62fe27edf2e0e5b4bed8ab59c` at 14:49:41Z, 14:51:32Z, 14:55:22Z and 15:03:57Z. At
  14:51:32Z, `git diff --name-only bab53de5 HEAD` over the paths read for phase 6 (the files named
  in the bullets below) printed nothing (`wc -l` gave `0`), so every line cited below is the line
  at `bab53de5`. The run was compacted between 14:55Z and 15:03Z; the bullets below were held in
  context across it and are written here at 15:04Z, before any of them is used.
- **The mockup's strip** (`docs/intel-redesign-mockup.html:306-318`): `<h1>INTEL</h1>`, `.grow`,
  `<span class="chip warnline" id="viewing" hidden>`, a `.step` holding
  `<button class="sbtn" id="prev" aria-label="Earlier close">‹</button>`,
  `<span class="cyc" id="cycT">`, `<button class="sbtn" id="next" aria-label="Later close">›</button>`,
  then `<span class="muted cycs" id="cycS">`, `<button class="live on" id="live">LIVE</button>`, and
  the `KZ` chip. `renderStrip` (`:840-853`): `#prev` is disabled at the first column and `#next` at
  the last; the live button reads `RETURN TO LIVE` at a past close; the viewing chip is hidden
  when live. Handlers (`:1056-1065`): a grain change pins the scroller to its end; `#prev` and
  `#next` call `stepBy(-1)` and `stepBy(1)`; a click on `#live` sets `sel = null`; a `keydown` of
  `Escape` on the document, with `sel != null`, returns to live. `stepBy` (`:786`) moves to the
  neighbouring column inside the bounds; `pick` (`:785`) makes the NOW column select null. State
  (`:542-543`): `grain = '1H'`, `mode = 'hour'`, `sel = null`, `frame = '30m'`. `hl(fam, on)`
  (`:934`) toggles `hl` on every `[data-fam]` card of that family.
- **The mockup's layout** (`:325-452`): `.split` holds `aside.biascol` (`aria-label="Bias"`,
  `:326-373`) and `div.main` (`:375`). The right column's order: `.specs` (the four top cards), the
  `cumulative_delta` panel (`data-fam="F"`), the `candles` panel (`data-fam="C"`), the `Fusion`
  panel (`panel solo`; the engine chip's literal `mech-dimensions-v1` is at `:417`, **not `:419`
  as K47 writes**), the `Cycles` panel.
- **The mockup's rules that phase 6 reads** (line numbers at `bab53de5`): `.grow` `:41`, `.k` `:42`,
  `.muted` `:43`, `.up/.dn` `:44`, `.wrap` `:69`, `.step` `:78`, `.sbtn` `:79-80`, `.cyc` `:81`,
  `.cycs` `:82`, `.live` `:83-85`, `.chip` and its variants `:86-91`, `.seg` `:94-100`, `.panel`
  `:105-106`, `.hd` `:107-109`, `.bd` `:110`, `.row` `:111`, `.key` `:112`, `.state` `:113`, `.dl`
  `:114-117`, `.split` `:120`, `.biascol,.main` `:121`, `.biascol` `:122`, `.specs` `:125` to `.fus`
  `:153-154`, `.tlwrap` `:161`, `.tl` `:162`, `.tl .lab` `:163`, the grid's cell rules `:164-176`,
  `.legend` `:177-180`, `.rule` `:181`, the bias card's rules `:184-229`, and the media queries
  `:231-260` (1320px, 1200px, 1080px, 860px, 720px, 520px). `--hatch` is defined at `:17` as
  `repeating-linear-gradient(135deg,transparent 0 4px,color-mix(in srgb,var(--ink-low) 30%,transparent) 4px 5px)`
  and `--top-h` at `:20` as `46px`. `.biascol` (`:122`) is `position:sticky` with
  `top:calc(var(--top-h) + 12px + env(safe-area-inset-top,0px))`,
  `max-height:calc(100vh - var(--top-h) - 24px)` and `overflow-y:auto`; at 1080px it becomes
  `position:static;max-height:none;overflow:visible`.
- **Two measurements on the mockup.** `Grep` for
  `transition|animation|@keyframes|prefers-reduced-motion` over the mockup finds nothing, so the
  mockup has no animation. `Grep` for a `px` length inside a `font` shorthand finds two rules and
  no other: `:81` (`font:600 var(--fs2)/22px var(--mono)`) and `:163`
  (`font:600 var(--fs5)/18px var(--mono)`).
- **The stylesheet contract test** (`frontend/src/theme/uiScale.cssContract.test.ts`, 214 lines,
  two `describe` blocks of three tests each). `PX_FONT` is
  `/font(?:-size)?:\s*[^;{}]*?[\d.]+px/`, tested against each rule body of every `.css` file under
  `src/`; the test 'has no px font-size outside the documented exemptions' expects the offenders
  to equal `EXEMPT` exactly, and `EXEMPT` (14 entries) has none for `intel.css`. So `intel.css`
  holds no `px` inside a `font` or a `font-size` declaration. A separate `line-height:22px`
  declaration doesn't match the pattern.
- **The shell's geometry.** `frontend/src/shell/shell.css`: `.shell` is
  `display:grid;grid-template:auto 1fr / 56px 1fr;height:100vh` (`:5`); `.topbar` has `height:46px`
  (`:8`); `.main` is `position:relative;overflow:hidden` (`:80`); `.page` is
  `position:absolute;inset:0;display:flex;flex-direction:column` (`:81`); `.dash` is
  `flex:1;overflow-y:auto;overflow-x:hidden` (`:83`); `.grid` is a 12-column grid with
  `gap:10px;padding:14px 16px 24px` (`:84`); `.shell.peek-top .strip{padding-right:250px}` (`:88`).
  So the `.dash` scrollport is 100vh less the 46px top bar.
  `frontend/src/components/SummaryStrip.css:1`: `.strip` is `position:sticky;top:0;z-index:10`,
  `display:flex;align-items:center;gap:8px;padding:8px 16px`, with a 1px bottom border; `Grep` for
  `position:\s*sticky` over `frontend/src` finds that rule and no other. `SummaryStrip.css:3`
  defines a **global `.live` class** (the strip's pill, with `.live .dot` rules), so the mockup's
  `.live` button can't keep that name.
- **Theme.** `frontend/src/theme/base.css`: `*{box-sizing:border-box}` (`:12`),
  `body{font:var(--fs1)/1.45 var(--font-ui)}` (`:24`), `--font-mono` (`:5`),
  `button{font:inherit;color:inherit;background:none;border:none;cursor:pointer;padding:0}`
  (`:28`), the global `.up`, `.dn`, `.muted`, `.low` (`:33`). `frontend/src/theme/tokens.css`:
  `--fs1` to `--fs6` (`:79`), `--radius1` to `--radius5` (`:80`), `--motion-*` (`:81`); no token
  for the strip's height or the top bar's.
- **The components K36 reuses.** `frontend/src/components/Chip.tsx`:
  `Chip({k, children, goto, onClick, className, title})` draws `<span class="chip num {className}">`
  with `<span class="k">{k}</span>` when `k` is given (a button when it is interactive).
  `Chip.css:1` holds the base `.chip` rule and `:3` the `.chip .k` rule.
  `frontend/src/components/Seg.tsx`:
  `Seg({options: [{value, label, disabled?, title?}], value, onChange, ariaLabel, className})`
  draws `<div class="seg {className}" role="group" aria-label>` with one `button[aria-pressed]`
  per option; `Seg.css` holds `.seg` and `.seg button` (`padding:3px 8px;font-size:var(--fs3)`).
  `frontend/src/components/EmptyState.tsx`: `EmptyState({icon?, title, description?, chips?, note?})`
  draws `div.empty` with an `h3` and a `p`.
- **How the terminal draws W14 and W15 today**
  (`frontend/src/features/intel/specialists/SpecialistsPage.tsx`, 93 lines): `EmptyState` with the
  title `specialist query failed` for `status === 'error'`, and `EmptyState` with the title
  `loading specialist cycles…` and the description `hydrating the newest panels` for `idle` and
  `loading`; `decimals = facts?.price_decimals ?? 2`; the page is
  `section.page > div.dash > div.strip + div.grid`.
- **Today's Intel page** (`frontend/src/features/intel/IntelPage.tsx`, 58 lines): it imports
  `Chip`, `SummaryStrip`, `marketStripProps`, `useMarketState`, `KillzoneChip`, `useProduct`,
  `BriefsReader`, `IntelTabs`, `ageLabel`, `useBriefs`, `./intel.css` and
  `./specialists/specialists.css`. `IntelDashboard({product})` holds a 1 s clock (a `useState` of
  `Date.now()` and a `setInterval`) and draws
  `section.page > div.dash > SummaryStrip title="INTEL" (…, <KillzoneChip key={product} />) + div.grid`;
  `IntelPage()` returns `<IntelDashboard key={active} product={active} />`.
- **The routes.** `frontend/src/app/SectionRoute.tsx` (58 lines) imports `IntelPage` at `:11` and
  returns a page for each of `chart`, `flow`, `orderflow`, `structure`, `options` and `intel` at
  `:27-32`, before `<PlaceholderSection>` at `:33`, which is the only reader of `def.description`,
  `def.chips` and `def.phase` (`:51-53`). So the Intel section's `description` and `chips` in
  `frontend/src/app/sections.ts:105-106` are never drawn. `sections.ts:101-109` is the intel
  entry: `description: 'Briefs reader and the specialists cycle.'`,
  `chips: ['Market briefs (killzone / daily / weekly)', 'Specialist cycle']`, `phase: 'P9'`.
  `frontend/src/app/DetailRoute.tsx`: `:9` imports `SpecialistsPage`, `:13` holds the comment's
  clause "P12 the intel specialists tab", `:24` holds the branch. `Grep` over `frontend/src/app`
  for `specialists` and for the section's text finds no test that names the route or the text.
  The pages' importers outside `features/intel`: `SectionRoute.tsx:11`, `:32` and
  `DetailRoute.tsx:9`, `:24`, and no other.
- **The contract's unused block.** `frontend/contract/ws_contract.json:4-7`:
  `"terminal_unused": {"events": ["SIGNAL_CREATED", "SIGNAL_UPDATED"], "history": ["signal_events", "signal_attempts"]}`;
  `MARKET_BRIEF` is at `:23`, `market_briefs` at `:63`, `staging_market_briefs` at `:67`,
  `mech_directives` at `:68`. `Grep` for `terminal_unused` over the repo outside `tasks/` finds
  `ws_contract.json:4`, `frontend/src/services/mock/fixtures/contract.test.ts:12`, `:36`, `:51`,
  and two documents; no Python file names it. The Python tests that open the contract
  (`tests/websocket/test_frontend_contract.py:57` and nine other files) read its `events` and
  `history` blocks.
- **Where the brief's names are.** `Grep` over `frontend` (without `node_modules`) for
  `MARKET_BRIEF|market_briefs|mech_directives|list_briefs|get_brief|generate_brief|buildMarketBrief|MarketBriefEvent|LIVE_BRIEF_MD|FIVE_SECTION_BRIEF_MD|WEEKLY_BRIEF_MD`
  finds 107 occurrences in 21 files: `contract/ws_contract.json` 4, `src/types/events.ts` 4,
  `src/types/history.ts` 4, `scripts/headless-p9.mjs` 2, `scripts/headless-p12.mjs` 2,
  `src/services/datasource/MockDataSource.ts` 10, `src/services/ws/topics.ts` 1,
  `src/services/ws/topics.test.ts` 1, `src/services/ws/latestFrameCache.ts` 1,
  `src/services/mock/orchestrator.ts` 1, `src/services/mock/history.ts` 18,
  `src/services/mock/fixtures/events.ts` 6, and under `src/features/intel/`: `useBriefs.ts` 10,
  `specialists/specialistCycle.ts` 1, `specialists/useSpecialistCycles.ts` 8,
  `specialists/specialistCycle.test.ts` 1, `specialists/useSpecialistCycles.test.tsx` 21,
  `specialists/SpecialistsPage.test.tsx` 3, `specialists/CycleTimeline.tsx` 1,
  `intelHistory.test.tsx` 6, `BriefsReader.tsx` 2. `intelHistory.test.tsx:14-19` imports
  `useBriefs` from `./useBriefs`: it tests the briefs hook, so it goes with the hook.
  `headless:p9` and `headless:p12` are named at `frontend/package.json:21-22` and nowhere else.
- **`vi.useFakeTimers` with a set system time** is the frontend's pattern for a page that reads
  the clock: `features/structure/StructurePage.test.tsx:16-17`,
  `features/options/OptionsPage.test.tsx:37-38`, `shell/KillzoneChip.test.tsx:31-32` and eleven
  other files (a `Grep` for `useFakeTimers|setSystemTime` at 15:03Z).
  `frontend/src/test/shellHarness.tsx:87-104`: `renderShell(ui, {ds, product?})` wraps in
  `MemoryRouter`, `ToastProvider`, `DataSourceContext.Provider` and `ProductContext.Provider`,
  with the product defaults `{active: 'gc', section: 'chart', facts: {}, closes: {}}`.
- **N56 against the second dispatch's conventions.** N56's first bullet says the new hooks key
  their effect on the calendar's content. The opening of phase 5's second dispatch says a hook
  starts its read again when the calendar *object* changes, and that the page hands both hooks one
  calendar value whose identity holds while its content does. The steps (5.19 to 5.22) are
  written to the second sentence, so **the second sentence stands and N56's first bullet is wrong
  on that point**: the page memoises the calendar on its content, and a page test in phase 6 pins
  it.
- **Phase 6's design, as it stood at 15:04Z** (each item is written as a step, a decision or an
  amendment below `### Phase 6`; this bullet is the record in case the run ends first).
  (a) The steps are numbered in their natural order, and the two lines that cite "step 6.5" for
  the lock-only install are amended to its new number. (b) The order keeps every commit
  type-checking: the engine name (red, green); the page's tests (red) and the page (green); the
  stylesheet; the deletions; the topics and contract tests (red) and the removal of the brief's
  names (green); the caller's lock-only install; the caller's gates. (c) A chip is the existing
  `Chip` with its side as an `itl-` class, and a switch is the existing `Seg`, so the mockup's base
  `.chip` and `.seg` rules aren't carried. (d) The bias column is pinned under the strip with a
  literal offset, static under 1080px as on the mockup; the strip's height is arithmetic from
  `SummaryStrip.css:1` and `Seg.css`, not a measurement, so the caller checks it in a browser.
  (e) The two `px` line-heights leave the `font` shorthand for a `line-height` declaration, so the
  contract test passes. (f) The Intel section's `description` and `chips` are never drawn, so new
  text there is for a reader of the code.
