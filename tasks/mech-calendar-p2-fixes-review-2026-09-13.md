STATUS: in progress
LAST UPDATED: 2026-09-14 third run; mutation batches 1 to 3 (M0-M21, R1) RUN and recorded below: M1-M12,
              M15 and M18-M21 KILLED; M13 SURVIVED (K5), M14 SURVIVED (equivalent, K2), M16 SURVIVED
              (the K3 fix breaks no test), M17 SURVIVED (K4); R1 41 passed with 0 witness lines moved;
              every mutant landed and restored, target sha equal to 77028a54 after each batch. The
              proposed-arms check (A0, M16, M16a-c, M16+M17, M16+M13) is recorded below, NOT yet run.
TOOLS: third run (2026-09-14): Bash DEAD again (`echo probe-q7z3k9-third; git rev-parse HEAD` returned
       EMPTY; side-effect file `scratchpad/bashprobe-third-v5n2w8.txt` absent per Glob and PowerShell
       Test-Path False). PowerShell WORKS (token `ps-probe-m4x8r2` returned; `git rev-parse HEAD` in the
       shared tree = 0480e526; file `scratchpad/psprobe-third-k8d3q1.txt` written and read back by content
       `psfile-k8d3q1-third`). Re-probed after a context compaction: token `ps-probe-resume-t4j9w2`
       returned, dry-p2fix HEAD `77028a54c9b9cf9e9df279b2efff73a76db7af62`, porcelain 0 lines, target
       sha256 `76567dc0...af11b4e`. Re-probed after a second compaction: token `ps-probe-resume2-h6w3n8`
       returned, same dry-p2fix HEAD, porcelain 0 lines, same sha, `arms.out.jsonl` absent (the arms had
       never run); the shared tree's HEAD had moved to `28fabb10` through other sessions' commits. Read,
       Glob, Grep, Write available. Every command in this run goes through PowerShell.
       second run: Bash DEAD (`echo probe-q7k3m9zx; git rev-parse HEAD` returned EMPTY, and the side-effect
       file `scratchpad/bashprobe-final-q7k3m9zx.txt` does not exist per Read). PowerShell WORKED.
LEGS: opus: in progress (single strong leg at max per the brief and D252; no Codex leg, no Fable leg,
      by the brief's instruction, so this is a SINGLE-LEG review)
      codex: not dispatched (brief: Codex gone since 2026-09-12; brief forbids a second leg)
CONFIRMED: K3 (minor defect; behaviour re-executed this run); K5 (minor test gap; M13 survived); K4 (minor
           test gap; M17 survived)
OUTSTANDING: (1) from `scratchpad/p2review` run
             `python mutate4.py A0 M16 M16a M16b M16c M16+M17 M16+M13` and record the per-arm results;
             (2) cull, verdict, what I verified, final porcelain and sha check; flip STATUS last.

# Review: mech-calendar priority 2 fixes for C3, C4 and C2

- **Brief:** `tasks/mech-calendar-p2-fixes-review-brief-2026-09-13.md` (committed at `a1fd9108`)
- **Subject:** `9d464c0d..77028a54` on local branch `mech-calendar-p2-fixes-dry` (six commits,
  `f54f717e` to `77028a54`). Every citation is against `77028a54`.
- **Files:** `src/booksmart/ai/mech_inputs.py`, `tests/ai/test_mech_inputs.py`
- **Mutation worktree:** `scratchpad/dry-p2fix`, detached at `77028a54`.
- **Shape:** single strong leg at max (D252). No second model leg was run.
- **History:** the first run of this review died on the account usage limit at about 20:08Z on
  2026-09-13 and left only a skeleton. The second run was from scratch and died on the same limit; its
  report was last written 00:36:41Z on 2026-09-14 and committed at `0480e526`. The third run continues
  from that report and keeps its executed results.

## Baseline (executed)

- `git -C dry-p2fix rev-parse HEAD` = `77028a54c9b9cf9e9df279b2efff73a76db7af62`; `git status --porcelain`
  empty (0 lines).
- Blob ids at HEAD: `mech_inputs.py` `2668811b`, `test_mech_inputs.py` `66103cf7` (match the diff
  header `edd967ea..2668811b` and `75d7b09f..66103cf7`).
- Import origin: `booksmart.ai.mech_inputs.__file__` resolves inside `dry-p2fix\src` (the probe script
  asserts it and prints it; the editable install points at the sibling repo, so this was checked).
- `$env:PYTHONPATH="src"; python -m pytest tests/ai/test_mech_inputs.py -q -p no:cacheprovider` from
  dry-p2fix: `41 passed in 2.86s`, `$LASTEXITCODE` 0.
- Base module for side-by-side probes: `git show 9d464c0d:src/booksmart/ai/mech_inputs.py` extracted to
  `scratchpad/p2review/mech_inputs_base_9d464c0d.py`; `git hash-object` gives `edd967ea41e9...`, equal
  to `git rev-parse 9d464c0d:src/booksmart/ai/mech_inputs.py`.
- Third run: target sha256 of `dry-p2fix/src/booksmart/ai/mech_inputs.py` measured
  `76567dc0144718eceb7583ce90d7be97ce2779d2bcec41ff647bec3d4af11b4e`.
- Third run: `git diff --stat 9d464c0d 77028a54` = `mech_inputs.py | 17 ++++-`,
  `test_mech_inputs.py | 135 +++-`. The source diff (`scratchpad/p2review/diff_src_run3.txt`, 48 lines)
  is the import at `:77`, the `largest` read moved above the stale gate (`:287`, `:295`), the settle
  decision (`:296-304`) and `front_settles_utc` bound to it (`:320`). Every changed source line is under
  at least one mutant below.
- Test seam: every new test goes through the public `build_synth_inputs` (`test_mech_inputs.py:60-73`)
  and asserts `SynthInputs.calendar_facts` fields or a rendered digest label; none calls
  `_calendar_facts` directly and none asserts private state.

## Boundary probes (executed in run 2: `scratchpad/p2review/probe_p1.py`, exit 0)

The script calls `_calendar_facts` on ledgers built by the real `build_expiration_ledger` /
`derive_front_context` / `ledger_payload`, against both the dry worktree module (NEW) and the
`9d464c0d` module (BASE). It writes nothing to any tree.

**Re-executed in the third run:** output `scratchpad/p2review/probe_p1.run3.out.txt`, exit 0, 70 lines,
and a line diff against run 2's `probe_p1.out.txt` returned 0 lines. So every row below is re-measured.

| Probe | Input | NEW result | BASE result |
|---|---|---|---|
| K1 naive stamp, baseline None | OG2 expiration `datetime(2026,9,11,17,30)` (naive), polled 17:15Z, read 18:00Z | **TypeError** can't compare offset-naive and offset-aware | `baseline_not_loaded` |
| K1 same stamp, baseline loaded | as above, 12-session baseline | ledger itself raises TypeError at `expiration_ledger.py:367` | (same, upstream) |
| K1 naive `now` | aware GC stamp, read `datetime(2026,9,11,18)` naive | TypeError | `None` |
| K2 engine filter | `OptionsEngine._bucket_dte(09-10 00:00Z, 09-11 00:30Z)` | -1 (dropped) | n/a |
| K2 forced construction | ledger polled 00:15Z 09-11 holding a 09-10 SPXW front, read 04:00Z | `(2026-09-10, dte -1, 2.5, None)`: not settled | n/a |
| K3 gamma_median_not_positive | GC, baseline gex 0.0; poll 17:15Z vs 17:45Z; read 18:00Z | `gamma_median_not_positive` vs `settled` | n/a |
| K3 front_volume_zero | GC front volume 0; same clocks | `front_volume_zero` vs `settled` | n/a |
| K3 chain_volume_zero | all volume 0; same clocks | `chain_volume_zero` vs `settled` | n/a |
| K3 stampless | NQ-style stampless front, volume 0, polled 19:30Z, read 20:30Z | `front_volume_zero` (the override also skips it on the CBOE path) | n/a |
| DST C2 (EST) | NDXP 11-12 front polled 19:30Z; read 20:00Z / 20:59Z / 21:00Z / 23:59Z | `(2.5,None)` / `(2.5,None)` / settled / settled | n/a |
| DST C2 UTC roll | same, read 00:00Z 11-13 | `front_context_stale` | n/a |
| DST C4 (CST) | OG1 stamp 18:30Z on Mon 2026-11-02; read 17:45Z / 18:29Z / 18:30Z | None / None / settled | n/a |
| Stale stamped front | GC polled 23:30Z 09-10, read 18:00Z 09-11 | `front_settles_utc` None, largest None, `front_context_stale` x2 | `front_settles_utc` None, largest present, reason None |
| JSONB C4 | GC ctx through `json.dumps(default=str)`; read 17:20Z / 17:30Z / 18:00Z | `(2.5,None)` / settled / settled | n/a |
| JSONB C2 (EST) | NQ ctx round-tripped; read 20:59Z / 21:00Z | `(2.5,None)` / settled | n/a |
| Weekend | ES, polled Fri 19:30Z, read Sat 15:00Z | stale on front and largest | n/a |
| Early close | NDXP 11-27, read 17:30Z and 19:30Z (12:30 and 14:30 ET) | `(2.5,None)` both (the recorded (xxxix) limit) | n/a |
| Aware non-UTC stamp | OG2 at 12:30 America/Chicago, read 17:30Z | settled | n/a |
| Totality | None product, bare no-cash product, GC, ES, NQ; empty opt and stampless ledger | no raise; no-cash shapes never settle | n/a |

The EXPIRY lines for K3 (rendered by `mech_directive._expiry_line`, read 18:00Z):

```
poll 17:15Z: ...volume-weighted gamma unknown (gamma_median_not_positive)
poll 17:45Z: ...volume-weighted gamma unknown (settled)
poll 17:15Z: ...traded volume unknown (front_volume_zero); volume-weighted gamma unknown (front_volume_zero)
poll 17:45Z: ...traded volume unknown (front_volume_zero); volume-weighted gamma unknown (settled)
```

## Witness probes (executed in the third run: `scratchpad/p2review/probe_p2.py`, exit 0)

Written by run 2 after its last report update and recorded nowhere, so read in full this run before use.
It builds ledgers the same way as `probe_p1.py` and prints one `[...]` line per case; the mutation
harness diffs these lines against the M0 control. Output `scratchpad/p2review/probe_p2.run3.out.txt`:

```
[W-K2 past-dated stampless front, polled 20:00Z 09-10, read 20:30Z] front=2026-09-09 settles=None ratio=2.5 reason=None largest=True largest_reason=None
[W-M9 NQ front 09-11 polled 00:15Z read 00:30Z] front=2026-09-11 settles=None ratio=2.5 reason=None largest=False largest_reason=no_dte1_block_with_open_interest
[W-M15 GC baseline None polled 17:15Z read 18:00Z] front=2026-09-11 settles=2026-09-11 17:30:00+00:00 ratio=None reason=baseline_not_loaded largest=True largest_reason=None
[W-C3 GC polled 23:30Z 09-23 read 23:45Z] front=2026-09-24 settles=2026-09-24 17:30:00+00:00 ratio=2.5 reason=None largest=True largest_reason=None
[W-C3 GC polled 23:30Z 09-23 read 00:00Z 09-24] front=None settles=None ratio=None reason=front_context_stale largest=False largest_reason=front_context_stale
[W-C3 GC polled 23:30Z 09-23 read 18:00Z 09-24] front=None settles=None ratio=None reason=front_context_stale largest=False largest_reason=front_context_stale
```

The first line is the forced past-dated construction K2 rests on (unreachable, see K2); every other
line is a production-shaped input.

## Candidates under verification (run 2's list, dispositions below)

- **K1** `mech_inputs.py:301` naive stamp raises. EXECUTED: new raise path, base did not raise.
  REFUTED on reachability.
- **K2** `mech_inputs.py:299` `==`. EXECUTED: the forced construction shows `==` misses a past-dated front.
  REFUTED (unreachable; M14 equivalent).
- **K3** `mech_inputs.py:302` guard keeps reasons the ledger ranks below SETTLED. EXECUTED: the rendered
  label depends on whether the poll landed before or after the settle. CONFIRMED, minor defect.
- **K4** test gap: nothing pins `front_settles_utc` for a stale stamped front. M17 SURVIVED. CONFIRMED,
  minor test gap.
- **K5** test gap: every stampless boundary arm is in EDT; production is DST-correct (executed above), the
  question is whether a fixed-offset mutant survives. M13 SURVIVED. CONFIRMED, minor test gap.

## Third run: dispositions

### K1: REFUTED on reachability (analytic; every citation read this run at `77028a54`)

The raise is real (executed in run 2) and new, but no runtime producer hands `_calendar_facts` a naive
stamp or a naive clock:

- GC stamps are aware UTC. `nats_options_feed.py:1550-1566` `_resolve_expiry` returns
  `_expiry_by_root`, filled at `:1320` from `expiry_datetime_utc(...)`, or falls back to
  `resolve_option_expiry_datetime` (`options/feeds/config.py:191-215`), which also ends in
  `expiry_datetime_utc`; that returns `local_dt.astimezone(timezone.utc)` (`options/feeds/config.py:125`).
- CBOE stamps are aware midnight UTC (`cboe_feed.py:330-335`) and `_Totals.add` drops every midnight
  stamp (`expiration_ledger.py:67-73`), so a CBOE front reaches `_calendar_facts` with `settles_utc` None.
- The only parse that can yield a naive expiry is `replay_feed.py:109`
  (`datetime.fromisoformat(q["expiration"])`). `ReplayOptionsFeed(` is constructed only in
  `tests/integration/test_options_pipeline.py` (Grep over every `*.py` in the dry tree), and
  `options/feeds/factory.py` has no replay branch (Grep `replay|Replay`: no match).
- Every clock is aware: `orchestrator.py:2626` and `:2948` (`cycle_now = datetime.now(timezone.utc)`),
  `mech_inputs.py:424` (default), `engine.py:195` and `:1343` (the poll clock that becomes `as_of`).
- A JSONB round trip keeps the offset (`json.dumps(default=str)` writes `+00:00`), executed in run 2.

Recorded for the record, not as a finding: were it ever reachable, the raise is caught at
`orchestrator.py:2454-2459`, which returns `(None, None)`, so in `mech` mode the cycle would silently
take the brain LLM path (`orchestrator.py:2724-2729`) rather than crash.

### K2: REFUTED (analytic; runtime path read this run; M14 below is the executed half)

`front_expiration == et.date()` at `mech_inputs.py:299` differs from `<=` only when the front is dated
before the brief's ET date. That is unreachable for any ledger that passes the stale gate:

1. The gate at `mech_inputs.py:288` keeps a ledger only when its `as_of` UTC date equals the brief's UTC
   date (`today`, `mech_inputs.py:265`; run 3's first write cited `:264`, which is `et`).
2. `as_of` is the `now` given to `derive_front_context` (`expiration_ledger.py:386`), which the engine
   passes as `ref_now` (`engine.py:633-634`). The DTE gate uses the same `ref_now` (`engine.py:419`,
   `:512-516`) with `_bucket_dte` = `(expiration.date() - ref.date()).days` (`engine.py:1049-1059`), and
   the ledger is built only from `records` appended after that gate (`engine.py:531`, `:628`).
3. `front_expiration` is the earliest surviving block (`expiration_ledger.py:231`), so
   `front_expiration >= as_of UTC date == today >= et.date()`, because the ET date is never ahead of
   the UTC date.
4. The gate skips a ledger whose `as_of` is None, so that case was checked too. A front dict always
   carries `as_of`: `FrontContext.as_of` is a required field (`expiration_ledger.py:141`) and
   `ledger_payload` is `dataclasses.asdict` (`expiration_ledger.py:180-187`). The cycle reads the
   engine's in-memory snapshot (`context_engine.py:229` calls `engine.py:1249-1250`, which returns
   `self._latest_snapshot`), never a persisted row; the persisted row is read back only to seed open
   interest (`engine.py:1134`). Without a front dict the guard's reason is `front_context_missing`
   (`mech_inputs.py:282-284`), so `settled` cannot act.

Run 2's forced construction called `build_expiration_ledger` directly and skipped the engine's DTE
gate, which is why it could hold a past-dated front. It shows behaviour only, not a reachable input.

**Clock ordering, checked this run and not a finding.** A brief clock earlier than its own poll would
make every "decided again at the brief clock" rule read backwards. It cannot happen in the cycle: the
context holding the ledger is built at `orchestrator.py:2618` (`ctx = await
self.context.build_context(instrument)`) and the brief clock is taken after it at `:2626`
(`cycle_now = datetime.now(timezone.utc)`), so `as_of <= now` for every ledger the cycle reads.

### Priority 3: the changed facts reach delivered Telegram text with `AI_NARRATIVE_ENABLED` off (analytic, code path read this run)

- Defaults: `config.py:328` `brief_mode: str = "mech"` (env `AI_BRIEF_MODE`), `config.py:332`
  `narrative_enabled: bool = False`. Neither key appears in any `docker-compose*.yml` (Grep: no
  match). The deployed value of `AI_BRIEF_MODE` was NOT measured: the brief forbids docker and any read
  of `.env.prod`. So the statement below holds for `mech` (the code default) and `mech_shadow`; in
  `shadow` the directive is built and withheld, in `llm` it is not built.
- Path: `main.py:4029-4035` `generate_bias_brief` calls `generate_specialist_live_bias`
  (`orchestrator.py:2874-2898`), which calls `_build_specialist_bias_cycle`. That builds the directive at
  `orchestrator.py:2713-2715` with `now=cycle_now`, through `build_synth_inputs` (`orchestrator.py:2451`)
  and `_calendar_facts` (`mech_inputs.py:505`, unconditional). `_build_digest` always appends
  `_calendar_section` (`mech_directive.py:1131-1134`), which renders EXPIRY and, when its rule holds,
  BLOCK (`mech_directive.py:1181-1198`).
- In mech and mech_shadow the directive is passed as `mech_override` (`orchestrator.py:2724-2737`);
  `generate_brief_result` sets `content = digest_text + "\n\n" + directive_block`
  (`orchestrator.py:2237-2239`) and returns before `_narrate` when the flag is off
  (`orchestrator.py:2268-2269`). The cycle writes it back to `brief_result.content`
  (`orchestrator.py:2785`) and returns it (`orchestrator.py:2864`).
- Delivery: `main.py:4059-4067` `_publish_market_brief_result`; `main.py:3724`
  `compress_brief_to_digest` strips only the `<brief_directive>` block (`briefs/formatting.py:12-15`,
  `:67-78`); `main.py:3737-3740` persists it; `main.py:3769` `bot.broadcast_brief(content)`;
  `telegram/bot.py:667-674` wraps it in `format_brief_message`, whose body keeps every non-blank line
  (`telegram/formatters.py:1089-1125`).
- The same text is the macro brief for every 10-minute signal slot: `main.py:5862`
  `macro_brief_override=(snapshot.brief_text, snapshot.parsed_brief)`, with `brief_text` set at
  `orchestrator.py:2859`.
- The whole `SynthInputs`, `calendar_facts` included, is also persisted as `inputs_json`:
  `synth_inputs_json` is `json.dumps(asdict(inputs), default=str)` (`mech_inputs.py:534-541`), returned
  with the directive (`orchestrator.py:2453`) and passed on as `inputs_json` (`orchestrator.py:2833`,
  `:3157`; `signals/repository.py:1001-1050`, whose docstring at `:1009` names it the serialized
  `SynthInputs` snapshot; column `core/booksmart_data_models.py:325`).
- With the narrative flag ON, `front_settles_utc` is also a value the narrative model may name
  (`narrative.py:57`, bound from that same snapshot at `narrative.py:99-113`); that path is outside
  Priority 3's question and was not traced further.

So every C3, C4 and C2 defect that the running image `4063a247` carries is in delivered brief text today
under the code-default mode, and this fix changes delivered text on the day it deploys.

### K3 / Priority 2: CONFIRMED, a defect, minor (behaviour executed in run 2 and re-executed in run 3)

- **What happens.** The override at `mech_inputs.py:302` fires only when the poll published no gamma
  reason. `derive_front_context` ranks the pool reason (`expiration_ledger.py:366`), then SETTLED
  (`:367-368`), then `GAMMA_MEDIAN_NOT_POSITIVE` (`:369-370`), then dark volume (`:372-373`, whose
  `_dark_volume_reason` at `:391-397` returns only `chain_volume_zero`, `front_volume_zero` or None),
  and withholds the ratio whenever any reason is set (`:374`). Re-read this run. A stamped front polled
  before its settle with one of the three lower reasons keeps that reason when read after the settle,
  while a poll after the settle prints `settled` for the identical brief-clock state.
- **Breaking input** (re-executed this run, identical output): GC OG2 front stamped 17:30Z on
  2026-09-11 with a baseline whose `front_abs_gex_vol` is 0.0, polled 17:15Z, read 18:00Z, renders
  `volume-weighted gamma unknown (gamma_median_not_positive)`; the same ledger polled 17:45Z renders
  `(settled)`. The same split holds for a zero front volume (`front_volume_zero`) and a zero chain
  volume (`chain_volume_zero`), and on the stampless CBOE path (a zero-volume front polled 19:30Z and
  read 20:30Z keeps `front_volume_zero`).
- **Why it is a defect.** C4's own rule is that SETTLED is decided at the brief clock, meaning the brief
  says what a poll at the brief clock would say. For these three reasons it does not, and the label now
  depends on poll timing. The dispatcher's reading in the brief is correct.
- **Why minor, not major.** The ratio is None on both sides (`expiration_ledger.py:374`), the kept reason
  is a true statement about the poll, and nothing branches on the string: the only reader of
  `gamma_ratio_unavailable_reason` in `src/` is the renderer at `mech_directive.py:1174` (Grep for
  `gamma_ratio_unavailable_reason|SETTLED|"settled"` over the dry tree's `src/`). Beyond the label, the
  reason also rides into the persisted `inputs_json` (Priority 3 above).
- **Can the lower reasons co-occur with `settled=True`?** Yes for all three. Stale and missing reasons
  cannot: both replace `front` with a dict that carries no `settles_utc` and clear `front_expiration`, so
  `settled` is False on both paths (`mech_inputs.py:282-295`, `:297-299`).
- **The fix breaks no current test** (executed: M16, the fix below, 41 passed; its witness moved exactly
  the seven K3 lines to `settled` and left `baseline_not_loaded` kept). So no test encodes the narrow
  guard, and the only test that pins the guard at all is the pool-reason arm that kills M15.
- **Smallest fix** (one condition, and the import at `mech_inputs.py:77` grows by three names already
  exported at `expiration_ledger.py:42-45`):

  ```python
  if settled and front.get("gamma_ratio_unavailable_reason") in (
      None, GAMMA_MEDIAN_NOT_POSITIVE, CHAIN_VOLUME_ZERO, FRONT_VOLUME_ZERO
  ):
  ```

  Plus one arm per reason in that tuple, beside
  `test_a_read_after_the_settle_keeps_a_reason_the_poll_already_gave` (`test_mech_inputs.py:425-433`),
  because an arm for one reason leaves a mutant that drops another from the tuple alive. The arms are
  the K3 test in the proposed-arms section below; their run is pending.

### K5: CONFIRMED, a test gap, minor (executed: M13 survived)

- **What is unpinned.** The stampless rule reads the ET wall clock through `ET_TZ`
  (`mech_inputs.py:264`, `:299`), which is DST-correct (run 2's EST probes, re-executed this run). No
  test arm reads a stampless front inside the one hour where EDT and EST disagree about the cash close,
  so a fixed UTC-4 clock passes all 41 tests. The one EST arm, `early_close_day_after_the_regular_close`
  (`test_mech_inputs.py:479-486`), reads 23:00Z, where both clocks are past the close.
- **Breaking input** (executed through the witness under M13): an NDXP front dated 2026-11-12 (EST),
  polled 19:30Z, read 20:00Z or 20:59Z (15:00 and 15:59 EST). Correct result `(2.5, None)`; under M13
  `(None, 'settled')`, and the same on the JSONB round trip at 20:59Z.
- **What it would cost if it regressed.** From November to March the valid gamma ratio would be
  withdrawn from the delivered brief for the last hour of every expiry day's cash session. A wrong
  label on a fact, not a signal, which is why it is minor.
- **Smallest fix.** One `pytest.param` in `test_a_front_with_no_settle_stamp_has_settled_by_the_cash_close`
  (parameters at `test_mech_inputs.py:446-495`): quotes `(_quote(_at(2026, 11, 12, 0), "NDXP",
  open_interest=0, volume=900),)`, polled `_at(2026, 11, 12, 19, 30)`, read `_at(2026, 11, 12, 20, 30)`,
  product `NQ`, expected `(2.5, None)`, id `standard_time_before_the_cash_close`. Its run is pending
  (proposed arms).

### K4: CONFIRMED, a test gap, minor (executed: M17 survived)

- **What is unpinned.** The fix reads `settles_utc` after the stale gate (`mech_inputs.py:296`), so a
  stale front, whose dict the gate replaces (`:291-294`), carries no settle time. Base `9d464c0d` had the
  same property (the read sat in the `CalendarFacts` call, after the gate; boundary table, "Stale stamped
  front"). Nothing pins it: hoisting the read above the gate (M17) passes all 41 tests.
- **Breaking input** (executed through the witness under M17): GC OG front stamped 17:30Z on 2026-09-24,
  polled 23:30Z on 09-23, read 00:00Z or 18:00Z on 09-24. Correct `front_settles_utc` None; under M17
  `2026-09-24 17:30:00+00:00`, beside `front_expiration` None and `front_context_stale`. Run 2's stale
  probe (polled 23:30Z 09-10, read 18:00Z 09-11) moves the same way.
- **Where it would show.** Not in the rendered EXPIRY line: `_expiry_line` returns
  `front block unknown (front_context_stale)` before it reads the settle time
  (`mech_directive.py:1152-1153`). It would show in `CalendarFacts`, in the persisted `inputs_json`
  (Priority 3 above), and, with the narrative flag on, as a bindable value (`narrative.py:57`): a settle
  time for a front the same facts call unknown. That is why it is minor.
- **Why the natural home is not the earlier-session test.** `test_a_front_context_from_an_earlier_session_date_is_withheld`
  (`test_mech_inputs.py:365-376`) uses CBOE midnight stamps, which the ledger drops, so its front has no
  settle time on either side of M17 and an assert there cannot kill it. The stamped stale arm is
  `test_a_stale_ledger_withholds_its_largest_block_too` (`test_mech_inputs.py:385-399`).
- **Smallest fix.** One line after `test_mech_inputs.py:395`:
  `assert (facts.front_settles_utc is None) is stale, facts.front_settles_utc`. Its run is pending
  (proposed arms).

### M14: equivalent on reachable input (executed: survived; witness moves only the forced line)

M14 widens `==` to `<=` on the stampless date check. It survived, and the only witness line it moved is
`[W-K2 past-dated stampless front ...]`, the forced construction K2 shows unreachable. Every
production-shaped witness line was unchanged. No test is owed for it.

### R1: resilience holds (executed)

R1 extracts the settle decision into a helper and turns the `largest` read into an `if/elif/else` on the
stale gate (exact edits below). Result: 41 passed, 0 witness lines moved, landed and restored. The
witness is the evidence that R1 preserved behaviour on every probed input, which is the precondition for
reading "no test moved" as resilience: no new test is coupled to the structure of `_calendar_facts`.

## Mutation pass: exact edits, recorded before any mutant is applied (third run)

**Harness.** `scratchpad/p2review/mutate3.py` imports `scratchpad/p2review/mutate.py` (written by run 2,
never run by run 2, read in full this run and again before batch 3) and adds M18 to M21. Target
`scratchpad/dry-p2fix/src/booksmart/ai/mech_inputs.py`; the harness refuses to start unless the target's
sha256 is `76567dc0144718eceb7583ce90d7be97ce2779d2bcec41ff647bec3d4af11b4e`. The file is CRLF, and the
harness converts every `\n` in an anchor and its replacement to `\r\n`. Each anchor must occur exactly
once or the mutant is recorded `NOT APPLIED` and nothing is written. After writing a mutant it re-reads
the file and records `landed` (bytes on disk equal the mutant and differ from the original); the
original bytes are written back in a `finally`, `restored` is the sha check, and a failed restore stops
the run.

Per mutant it runs `python -m pytest tests/ai/test_mech_inputs.py -q -p no:cacheprovider` from
`dry-p2fix` with `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1` and a fresh `PYTHONPYCACHEPREFIX` (so no
stale bytecode can mask an edit), then `probe_p1.py` and `probe_p2.py` as witnesses, whose `[...]` lines
are diffed against M0's. KILLED means a nonzero pytest exit; each summary line is read so a collection
error or a timeout is not counted as a kill. Output is appended to `scratchpad/p2review/mutants.out.txt`
and `mutants.out.jsonl`.

**Restore procedure if a run dies mid-mutant.** Copy `scratchpad/p2review/mech_inputs_77028a54.orig.bin`
over the target (the harness writes it from the verified original bytes on first use and asserts its
sha), confirm sha256 `76567dc0...af11b4e`, then `git -C scratchpad/dry-p2fix status --porcelain` must
return 0 lines.

**Anchor lines** at `77028a54`, shown with LF:

```
L287 `    largest, largest_reason = (None, ledger_reason) if ledger_reason else _largest(ledger)`
L288 `    if as_of is not None and as_of.astimezone(timezone.utc).date() != today:`
L295 `        largest, largest_reason = None, _FRONT_STALE`
L296 `    settles_utc = _as_datetime(front.get("settles_utc"))`
L297 `    if settles_utc is None:`
L299 `        settled = bool(cash) and front_expiration == et.date() and et.time() >= cash[1]`
L301 `        settled = now >= settles_utc`
L302 `    if settled and front.get("gamma_ratio_unavailable_reason") is None:`
L304 `        front = {**front, "abs_gex_vol_ratio": None, "gamma_ratio_unavailable_reason": SETTLED}`
L320 `        front_settles_utc=settles_utc,`
```

**Mutants.** Each is `anchor -> replacement`, whole lines with their indentation. "Expected" is my
analytic prediction, written before the run so the measurement can disagree with it.

```
M0  harness control: no edit.                                                  expected: 41 pass
M1  C3, stale branch keeps largest:
    L295 -> (deleted: replacement is the empty string)                         expected: KILLED
M2  C3, largest nulled but its reason kept:
    L295 -> `        largest = None`                                           expected: KILLED
M3  C4, > for >=:
    L301 -> `        settled = now > settles_utc`                              expected: KILLED
M4  override never applies:
    L302 -> `    if False and settled and front.get("gamma_ratio_unavailable_reason") is None:`
                                                                               expected: KILLED
M5  override keeps the ratio:
    L304 -> `        front = {**front, "gamma_ratio_unavailable_reason": SETTLED}`
                                                                               expected: KILLED
M6  override keeps the reason None:
    L304 -> `        front = {**front, "abs_gex_vol_ratio": None}`             expected: KILLED
M7  C4 decided at the POLL clock (the original C4 defect):
    L301 -> `        settled = as_of is not None and as_of >= settles_utc`     expected: KILLED
M8  C2, UTC wall time for ET time:
    L299 -> `        settled = bool(cash) and front_expiration == et.date() and now.time() >= cash[1]`
                                                                               expected: KILLED
M9  C2, UTC date for ET date (the original C2 UTC-roll defect):
    L299 -> `        settled = bool(cash) and front_expiration == today and et.time() >= cash[1]`
                                                                               expected: KILLED
M10 C2, > for >=:
    L299 -> `        settled = bool(cash) and front_expiration == et.date() and et.time() > cash[1]`
                                                                               expected: KILLED
M11 C2, cash open for cash close:
    L299 -> `        settled = bool(cash) and front_expiration == et.date() and et.time() >= cash[0]`
                                                                               expected: KILLED
M12 C2, bool(cash) dropped:
    L299 -> `        settled = front_expiration == et.date() and et.time() >= cash[1]`
                                                                               expected: KILLED (TypeError on the no-cash arm)
M13 C2, fixed UTC-4 clock (EDT hard-coded), the K5 mutant:
    L299 -> `        settled = bool(cash) and front_expiration == (now - __import__("datetime").timedelta(hours=4)).date() and (now - __import__("datetime").timedelta(hours=4)).time() >= cash[1]`
                                                                               expected: SURVIVES (every stampless arm but one is EDT; the EST arm reads 23:00Z)
M14 C2, <= for == (K2's alternative):
    L299 -> `        settled = bool(cash) and front_expiration is not None and front_expiration <= et.date() and et.time() >= cash[1]`
                                                                               expected: SURVIVES, equivalent on reachable input (K2)
M15 guard dropped:
    L302 -> `    if settled:`                                                  expected: KILLED
M16 guard widened to the reasons the ledger ranks below SETTLED (the K3 fix):
    L302 -> `    if settled and front.get("gamma_ratio_unavailable_reason") in (None, "gamma_median_not_positive", "chain_volume_zero", "front_volume_zero"):`
                                                                               expected: SURVIVES (fix-compatible)
M17 settles read hoisted above the stale gate, the K4 mutant; two edits, in order:
    (1) L296 followed by L297 -> L297 alone (L296 deleted)
    (2) L287 followed by the prefix `    if as_of is not None` of L288
        -> L287, then L296, then that prefix
                                                                               expected: SURVIVES tests, witness W-C3 stale lines change
M18 rendered settle time dropped:
    L320 -> `        front_settles_utc=None,`                                  expected: KILLED
M19 C3 positive control, every ledger's largest withheld:
    L295 -> `        pass`
            `    largest, largest_reason = None, _FRONT_STALE`               expected: KILLED
M20 C4 positive control, override without the settle:
    L302 -> `    if front.get("gamma_ratio_unavailable_reason") is None:`     expected: KILLED
M21 C2, ET-date check dropped:
    L299 -> `        settled = bool(cash) and et.time() >= cash[1]`            expected: KILLED
```

**R1, resilience instrument** (behaviour-preserving restructure; expected: 41 pass). Three edits, in
order:

1. Insert before `def _calendar_facts(opt: dict, product: object, now: datetime) -> CalendarFacts:`:

   ```python
   def _front_has_settled(
       settles_utc: datetime | None, front_expiration: date | None, cash: object, now: datetime
   ) -> bool:
       if settles_utc is not None:
           return now >= settles_utc
       et = now.astimezone(ET_TZ)
       return bool(cash) and front_expiration == et.date() and et.time() >= cash[1]


   ```

2. Replace lines 297-302 (the `if settles_utc is None:` block, its comment, its `else` and the guard
   line) with:

   ```python
       settled = _front_has_settled(settles_utc, front_expiration, cash, now)
       if settled and front.get("gamma_ratio_unavailable_reason") is None:
   ```

3. Replace lines 287-295 (the `largest` read and the stale block) with the stale block alone, then:

   ```python
       elif ledger_reason:
           largest, largest_reason = None, ledger_reason
       else:
           largest, largest_reason = _largest(ledger)
   ```

   Why this is behaviour-preserving (analytic): a stale ledger needs a non-None `as_of`, which needs a
   `front` dict from a dict ledger, so `ledger_reason` is None on the stale path; and `_largest`
   (`mech_inputs.py:246-259`) has no side effect, so skipping it on the stale path changes nothing
   observable. The one input where it could differ is a `float()` overflow inside `_as_float`
   (`mech_inputs.py:127-131` catches only `TypeError` and `ValueError`), which no JSON ledger produces.
   The run agrees: 0 witness lines moved.

## Mutation results (executed, third run)

Raw record: `scratchpad/p2review/mutants.out.txt` and `mutants.out.jsonl`. Before batch 1 neither file
nor `witness.M0.json` existed (PowerShell `Test-Path` False for both), so every line in them is this
run's. Commands, from `scratchpad/p2review` with `PYTHONPATH` empty: batch 1
`python mutate3.py M0 M1 M2 M3 M4 M5 M6 M7`, batch 2 `python mutate3.py M8 M9 M10 M11 M12 M13 M14`,
batch 3 `python mutate3.py M15 M16 M17 M18 M19 M20 M21 R1` (its records start at line 227 of
`mutants.out.txt`). All three exited 0 and all three ended
`final target sha matches 77028a54 bytes: True`.

| Id | Landed / restored | pytest (exit) | Verdict | Failing arms | Witness lines changed | As predicted |
|---|---|---|---|---|---|---|
| M0 | True / True | 41 passed in 35.97s (0) | pass | none | baseline written | yes |
| M1 | True / True | 1 failed, 40 passed (1) | KILLED | `test_a_stale_ledger_withholds_its_largest_block_too[after_the_utc_date_rolled]` | 4 | yes |
| M2 | True / True | 1 failed, 40 passed (1) | KILLED | same arm as M1 | 4 | yes |
| M3 | True / True | 1 failed, 40 passed (1) | KILLED | `test_settled_is_decided_again_at_the_brief_clock[at_the_settle]` | 3 | yes |
| M4 | True / True | 5 failed, 36 passed (1) | KILLED | brief_clock `[at_the_settle]`, `[after_the_settle]`; no_settle_stamp `[at_the_cash_close]`, `[after_the_cash_close]`, `[early_close_day_after_the_regular_close]` | 11 | yes |
| M5 | True / True | 5 failed, 36 passed (1) | KILLED | same five as M4 | 6 | yes |
| M6 | True / True | 5 failed, 36 passed (1) | KILLED | same five as M4 | 11 | yes |
| M7 | True / True | 2 failed, 39 passed (1) | KILLED | brief_clock `[at_the_settle]`, `[after_the_settle]` | 5 | yes |
| M8 | True / True | 2 failed, 39 passed (1) | KILLED | `test_a_front_context_from_an_earlier_session_date_is_withheld[same_session]`; no_settle_stamp `[before_the_cash_close]` | 5 | yes |
| M9 | True / True | 1 failed, 40 passed (1) | KILLED | no_settle_stamp `[next_utc_date_before_its_own_close]` | 1 (W-M9) | yes |
| M10 | True / True | 1 failed, 40 passed (1) | KILLED | no_settle_stamp `[at_the_cash_close]` | 2 | yes |
| M11 | True / True | 3 failed, 38 passed (1) | KILLED | `test_a_midnight_stamped_expiry_is_not_a_settle_time`; earlier_session_date `[same_session]`; no_settle_stamp `[before_the_cash_close]` | 5 | yes |
| M12 | True / True | 1 failed, 40 passed (1) | KILLED | no_settle_stamp `[product_without_a_cash_session]` | 2 | yes |
| M13 | True / True | 41 passed in 7.40s (0) | **SURVIVED** | none | 3 | yes (K5) |
| M14 | True / True | 41 passed in 8.94s (0) | **SURVIVED** | none | 1 (forced W-K2 only) | yes (equivalent) |
| M15 | True / True | 1 failed, 40 passed in 9.78s (1) | KILLED | `test_a_read_after_the_settle_keeps_a_reason_the_poll_already_gave` | 8 | yes |
| M16 | True / True | 41 passed in 8.68s (0) | **SURVIVED** | none | 7 (the K3 lines, all to `settled`) | yes (fix-compatible) |
| M17 | True / True | 41 passed in 7.98s (0) | **SURVIVED** | none | 3 (stale reads gain a settle time) | yes (K4) |
| M18 | True / True | 2 failed, 39 passed in 8.50s (1) | KILLED | `test_calendar_facts_are_bound_into_synth_inputs[in_memory]`, `[jsonb_round_trip]` | 8 | yes |
| M19 | True / True | 11 failed, 30 passed in 7.56s (1) | KILLED | 11 arms, among them `test_a_stale_ledger_withholds_its_largest_block_too[same_utc_date]`, `test_block_line_absent_when_there_is_no_largest_group[healthy_control]` and both `test_calendar_facts_are_bound_into_synth_inputs` arms | 4 | yes |
| M20 | True / True | 8 failed, 33 passed in 7.67s (1) | KILLED | bound `[in_memory]`, `[jsonb_round_trip]`; `test_a_midnight_stamped_expiry_is_not_a_settle_time`; earlier_session_date `[same_session]`; brief_clock `[before_the_settle]`; no_settle_stamp `[before_the_cash_close]`, `[next_utc_date_before_its_own_close]`, `[product_without_a_cash_session]` | 14 | yes |
| M21 | True / True | 1 failed, 40 passed in 8.67s (1) | KILLED | no_settle_stamp `[next_utc_date_before_its_own_close]` | 2 | yes |
| R1 | True / True | 41 passed in 7.49s (0) | pass (resilient) | none | 0 | yes |

Every kill is an assertion failure or a raise in the arm that names the rule, not a collection error:
the summaries are ordinary `N failed, M passed` lines. The witness diffs agree with the rules the kills
claim:

- M1 puts `LargestBlockFacts(expiration=2026-09-24, ...)` back on the stale GC reads and on the
  Saturday ES read.
- M3 moves the at-the-stamp reads (`[GC EST stamp 18:30Z read 18:30Z]`, `[rt GC read 17:30Z]`,
  `[GC CT-zoned stamp, read 17:30Z]`) from settled to not settled.
- M5 leaves `(2.5, 'settled')`, a ratio printed beside the reason that withholds it.
- M8 and M11 settle the EST reads at 20:00Z and 20:59Z and both early-close reads (12:30 and 14:30 ET),
  so they break the rule on real sessions, not only on the tested one.
- M9 moves only `[W-M9 NQ front 09-11 polled 00:15Z read 00:30Z]` to `reason=settled`: the original
  UTC-roll defect, 20:30 ET the evening before the expiry.
- M12 raises `TypeError: 'NoneType' object is not subscriptable` on the None product and on the bare
  no-cash product.
- M13 moves exactly the three EST reads inside the disputed hour:
  `[EST NQ front 11-12 read 20:00Z] (2.5, None) --> (None, 'settled')`, the same at 20:59Z, and
  `[rt NQ EST read 20:59Z]`.
- M15 moves the seven K3 lines to `settled` (three facts lines, three EXPIRY lines, and the stampless
  `front_volume_zero` read) and also `[W-M15 GC baseline None ...]` from `baseline_not_loaded` to
  `settled`; only that last move is pinned, by the pool-reason arm.
- M16 moves the same seven K3 lines and leaves `W-M15` at `baseline_not_loaded`: the fix is exactly the
  difference between M15 and the code.
- M17 gives `[stale GC read 18:00Z 09-11 NEW]` a settle time of `2026-09-11 17:30 UTC` and both stale
  `W-C3` reads `settles=2026-09-24 17:30:00+00:00`, each beside `front=None` and `front_context_stale`.
- M18 renders `settlement time unknown` on every stamped EXPIRY line.
- M19 withholds the largest block on healthy ledgers (`W-M9`, `W-M15`, the fresh `W-C3` read).
- M20 settles before the stamp (`[GC EST stamp 18:30Z read 17:45Z]`), before the cash close (the EST
  and early-close reads) and on the no-cash totality shapes.
- M21 settles `W-M9` (a front dated tomorrow in ET) and the forced `W-K2` line.

## Proposed arms: exact text and variants, recorded before the run (third run)

The three smallest test fixes above are measured before they are recommended: each arm must pass on the
code it pins and fail on the mutant it exists for. They live in a scratch file, not in any tree:
`scratchpad/p2review/test_proposed_arms.py`, which imports the helpers of the dry tree's
`tests/ai/test_mech_inputs.py` (so the arrange is the file's own) and asserts that
`booksmart.ai.mech_inputs` resolves inside `dry-p2fix`. Harness `scratchpad/p2review/mutate4.py`: the
same sha refusal, CRLF anchors, `landed` check, `finally` restore and fresh `PYTHONPYCACHEPREFIX` as
`mutate.py`, running `python -m pytest <arms file> -q -rA -p no:cacheprovider` from `dry-p2fix` with
`PYTHONPATH=src`. Output appended to `scratchpad/p2review/arms.out.jsonl`, which did not exist before
this run.

The arms (the file's test bodies, verbatim):

```python
_POLL = base._at(2026, 9, 11, 17, 15)
_READ = base._at(2026, 9, 11, 18)
_DARK_OG2 = dataclasses.replace(
    base._quote(base._OG2_SETTLES, "OG2", open_interest=100, volume=0), gex_vol=0.0
)
_DARK_OG = dataclasses.replace(
    base._quote(base._at(2026, 9, 24, 17, 30), "OG", open_interest=900, volume=0), gex_vol=0.0
)


@pytest.mark.parametrize(
    ("quotes", "gex_norm", "poll_reason"),
    [
        (base._GC_QUOTES, 0.0, "gamma_median_not_positive"),
        ((_DARK_OG2, base._GC_QUOTES[1]), 2.0, "front_volume_zero"),
        ((_DARK_OG2, _DARK_OG), 2.0, "chain_volume_zero"),
    ],
    ids=["gamma_median_not_positive", "front_volume_zero", "chain_volume_zero"],
)
def test_k3_a_read_after_the_settle_says_settled_over_a_reason_ranked_below_it(
    quotes: tuple, gex_norm: float, poll_reason: str
) -> None:
    ledger = build_expiration_ledger(quotes, evaluation_date=_POLL, oi_coverage=0.9)
    baseline = [BaselineSession(date(2026, 8, day), 400, gex_norm) for day in range(1, 13)]
    derived = derive_front_context(ledger, baseline=baseline, now=_POLL)
    assert derived.front.gamma_ratio_unavailable_reason == poll_reason, "arrange"
    ctx = {"options": {"expiration_ledger": ledger_payload(derived)}}
    facts = base._facts(ctx, GC, _READ)
    got = (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason)
    assert got == (None, "settled"), f"GC polled 17:15Z with {poll_reason}, read 18:00Z"


@pytest.mark.parametrize(
    ("brief_at", "stale"),
    [(base._at(2026, 9, 23, 23, 45), False), (base._at(2026, 9, 24, 0, 0), True)],
    ids=["same_utc_date", "after_the_utc_date_rolled"],
)
def test_k4_a_stale_stamped_front_carries_no_settle_time(brief_at, stale: bool) -> None:
    quotes = (
        base._quote(base._at(2026, 9, 24, 17, 30), "OG", open_interest=900, volume=300),
        base._quote(base._at(2026, 10, 27, 17, 30), "OG", open_interest=100, volume=50),
    )
    ctx = base._ledger_ctx(quotes, oi_coverage=0.9, now=base._at(2026, 9, 23, 23, 30))
    facts = base._facts(ctx, GC, brief_at)
    assert (facts.front_settles_utc is None) is stale, facts.front_settles_utc


def test_k5_a_stampless_front_has_not_settled_before_the_standard_time_close() -> None:
    quotes = (base._quote(base._at(2026, 11, 12, 0), "NDXP", open_interest=0, volume=900),)
    ctx = base._ledger_ctx(quotes, oi_coverage=0.9, now=base._at(2026, 11, 12, 19, 30))
    facts = base._facts(ctx, NQ, base._at(2026, 11, 12, 20, 30))
    got = (facts.front_abs_gex_vol_ratio, facts.gamma_ratio_unavailable_reason)
    assert got == (2.5, None), f"front {facts.front_expiration} read 20:30Z, 15:30 EST"
```

The K3 arrange checks its own precondition (the poll really gave the lower reason) so that a wrong
arrange fails as `arrange` rather than passing vacuously. `derive_front_context` returns an
`ExpirationLedger` (`expiration_ledger.py:321-326`, `:376`) whose public `front` field
(`expiration_ledger.py:159`) is the `FrontContext` it attached.

Variants (anchors as in the mutation pass; each replacement is a whole line):

```
A0      no edit
        expected: K3 x3 FAIL (the defect, red), K4 x2 pass, K5 pass
M16     as above (the K3 fix)
        expected: all 6 pass
M16a    L302 -> `    if settled and front.get("gamma_ratio_unavailable_reason") in (None, "chain_volume_zero", "front_volume_zero"):`
        expected: only K3[gamma_median_not_positive] FAIL
M16b    L302 -> `    if settled and front.get("gamma_ratio_unavailable_reason") in (None, "gamma_median_not_positive", "front_volume_zero"):`
        expected: only K3[chain_volume_zero] FAIL
M16c    L302 -> `    if settled and front.get("gamma_ratio_unavailable_reason") in (None, "gamma_median_not_positive", "chain_volume_zero"):`
        expected: only K3[front_volume_zero] FAIL
M16+M17 the M16 edit, then M17's two edits (disjoint anchors)
        expected: only K4[after_the_utc_date_rolled] FAIL
M16+M13 the M16 edit, then M13's edit (disjoint anchors)
        expected: only K5 FAIL
```

Stacking M17 and M13 on the fix isolates each arm: on the fixed tree the K3 arms pass, so any failure
is the arm the mutant exists for.
