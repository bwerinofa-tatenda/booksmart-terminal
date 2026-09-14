STATUS: complete, closed by the dispatcher (session c5) at 2026-09-14T15:27Z; the leg died on the session limit, and `## Dispatcher close` at the end is the dispatcher's, not the reviewer's
LAST UPDATED: 2026-09-14 fourth run: K3, K4 and K5 SETTLED from the arms (their sections now carry the
              measured results; the K3 sub-claim about the missing path is corrected); K6, a new
              candidate, REFUTED on reachability (analytic); a regression check RUN on the unedited dry
              tree over the 11 test files that reach the changed module (394 passed, exit 0); the
              `mutate5.py M0W M16W` run RECORDED below and NOT yet applied. Before that in this run: the
              seven proposed-arms records verified and recorded under `## Proposed arms: results`.
              Carried from the third run: batches 1 to 3 (M0-M21, R1) run and recorded below.
TOOLS: fourth run (2026-09-14): Bash DEAD in a new shape: both calls, `echo probe-r4-q7m2x9k > <unique
       scratchpad file>; git rev-parse HEAD` and a bare `echo probe-r4-b2`, came back as the tool error
       `ENAMETOOLONG: name too long, uv_spawn`, so no shell spawned; the side-effect file
       `scratchpad/bashprobe-r4-q7m2x9k.txt` is absent (PowerShell Test-Path False). PowerShell WORKS:
       `scratchpad/psprobe-r4-z8w3v.txt` written and read back by content `probe-r4-z8w3v-content`, and
       `git rev-parse HEAD` in the shared tree returned `c77711a3`. Re-probed after a context compaction:
       token `probe-r4-resume3-k2v9` returned, dry-p2fix HEAD `77028a54c9b9...`, porcelain 0 lines, target
       sha256 `76567dc0...af11b4e`, `regress.out.jsonl` absent. Read, Glob, Grep and Write available;
       there is no Edit tool, so the report is rewritten whole with Write and each rewrite is checked
       with `git diff --numstat`. Every command in this run goes through PowerShell.
       third run (2026-09-14): Bash DEAD again (`echo probe-q7z3k9-third; git rev-parse HEAD` returned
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
CONFIRMED: K3 (minor defect; the proposed arm is red on 77028a54 and green under the fix, and each
           tuple member is pinned by its own param); K5 (minor test gap; M13 survives the suite and
           the proposed param kills it); K4 (minor test gap; M17 survives the suite and the proposed
           line kills it)
OUTSTANDING: (1) run `python mutate5.py M0W M16W` from `scratchpad/p2review` and record it; (2) cull,
             verdict, ranked findings, what I verified; (3) final porcelain and sha check in dry-p2fix;
             flip STATUS last.

# Review: mech-calendar priority 2 fixes for C3, C4 and C2

- **Brief:** `tasks/mech-calendar-p2-fixes-review-brief-2026-09-13.md` (committed at `a1fd9108`)
- **Subject:** `9d464c0d..77028a54` on local branch `mech-calendar-p2-fixes-dry` (six commits,
  `f54f717e` to `77028a54`). Every citation is against `77028a54`.
- **Files:** `src/booksmart/ai/mech_inputs.py`, `tests/ai/test_mech_inputs.py`
- **Mutation worktree:** `scratchpad/dry-p2fix`, detached at `77028a54`.
- **Shape:** single strong leg at max (D252). No second model leg was run.
- **History:** the first run of this review died on the account usage limit at about 20:08Z on
  2026-09-13 and left only a skeleton. The second run was from scratch and died on the same limit; its
  report was last written 00:36:41Z on 2026-09-14 and committed at `0480e526`. The third run continued
  from that report, kept its executed results, and died on the limit after issuing the arms command; its
  report was committed at `61da23de`. The fourth run continues from that commit. Times in this report
  are the host's own UTC readings.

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

## Candidates under verification (run 2's list plus K6; dispositions below)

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
- **K6** (added in the fourth run) `mech_inputs.py:288`: a ledger with no front dict carries no `as_of`,
  so the stale gate can never fire on it and its largest block would survive a read on a later date.
  REFUTED on reachability (analytic; see the fourth-run section).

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

### K3 / Priority 2: CONFIRMED, a defect, minor (behaviour executed in run 2 and re-executed in run 3; red and green arms executed, recorded in the fourth run)

- **What happens.** The override at `mech_inputs.py:302` fires only when the poll published no gamma
  reason. `derive_front_context` ranks the pool reason (`expiration_ledger.py:366`), then SETTLED
  (`:367-368`), then `GAMMA_MEDIAN_NOT_POSITIVE` (`:369-370`), then dark volume (`:372-373`, whose
  `_dark_volume_reason` at `:391-397` returns only `chain_volume_zero`, `front_volume_zero` or None),
  and withholds the ratio whenever any reason is set (`:374`). Re-read in the third and fourth runs. A
  stamped front polled before its settle with one of the three lower reasons keeps that reason when read
  after the settle, while a poll after the settle prints `settled` for the identical brief-clock state.
- **Breaking input** (re-executed in the third run, identical output): GC OG2 front stamped 17:30Z on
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
- **Can the lower reasons co-occur with `settled=True`?** Yes for all three. The stale path cannot
  settle: it replaces `front` with a dict that carries no `settles_utc` and clears `front_expiration`
  (`mech_inputs.py:290-294`), so the stampless rule at `:299` is False there.
  **Corrected in the fourth run (analytic, code read at `77028a54`).** The third run's sentence here
  said the same of the missing path, and that half was wrong. The missing path replaces `front`
  (`:282-284`) but does not clear `front_expiration`, which is read from the ledger at `:279` and
  cleared only at `:290`; so a stampless read on that path can make `settled` True. The output is still
  identical under the current guard and under the fix, because that path's reason is
  `front_context_missing` or `expiration_ledger_missing` (`:175`, `:277`, `:283`), which is neither None
  nor in the fix's tuple, so the override never fires on it.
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
  the K3 test in the proposed-arms section below.
- **Measured (proposed arms, results section below).** The arm is red on `77028a54`: under A0 all three
  params fail at the final assert (`test_proposed_arms.py:58`) with the poll's own reason as the actual
  value, so the `arrange` assert at `:54` held. It is green under the fix (M16: 6 passed). Each tuple
  member is pinned by its own param: M16a, M16b and M16c each drop one reason and each fail only that
  reason's param. The measured fix used string literals; the constant form above is the same tuple,
  because the three names are those strings (`expiration_ledger.py:42-45`; analytic). The arm needs no
  new import in `test_mech_inputs.py`: `dataclasses` (`:5`), `date` (`:8`), `BaselineSession`,
  `build_expiration_ledger`, `derive_front_context` and `ledger_payload` (`:22-26`), `GC` (`:29`), and
  the `_at` (`:33`), `_facts` (`:72-73`), `_quote` (`:76`), `_OG2_SETTLES` (`:99`) and `_GC_QUOTES`
  (`:100-103`) helpers are already there (read this run). Placing it in that file drops the `base.`
  prefixes and nothing else (analytic).

### K5: CONFIRMED, a test gap, minor (executed: M13 survived; the proposed param kills it)

- **What is unpinned.** The stampless rule reads the ET wall clock through `ET_TZ`
  (`mech_inputs.py:264`, `:299`), which is DST-correct (run 2's EST probes, re-executed in the third
  run). No test arm reads a stampless front inside the one hour where EDT and EST disagree about the
  cash close, so a fixed UTC-4 clock passes all 41 tests. The one EST arm,
  `early_close_day_after_the_regular_close` (`test_mech_inputs.py:479-486`), reads 23:00Z, where both
  clocks are past the close.
- **Breaking input** (executed through the witness under M13): an NDXP front dated 2026-11-12 (EST),
  polled 19:30Z, read 20:00Z or 20:59Z (15:00 and 15:59 EST). Correct result `(2.5, None)`; under M13
  `(None, 'settled')`, and the same on the JSONB round trip at 20:59Z.
- **What it would cost if it regressed.** From November to March the valid gamma ratio would be
  withdrawn from the delivered brief for the last hour of every expiry day's cash session. A wrong
  label on a fact, not a signal, which is why it is minor.
- **Smallest fix.** One `pytest.param` in `test_a_front_with_no_settle_stamp_has_settled_by_the_cash_close`,
  whose parameter names are `("quotes", "polled_at", "brief_at", "product", "gamma")` (`:445`; the
  params list is `test_mech_inputs.py:446-495`):

  ```python
  pytest.param(
      (_quote(_at(2026, 11, 12, 0), "NDXP", open_interest=0, volume=900),),
      _at(2026, 11, 12, 19, 30),
      _at(2026, 11, 12, 20, 30),
      NQ,
      (2.5, None),
      id="standard_time_before_the_cash_close",
  ),
  ```

- **Measured (proposed arms).** The executed arm passes on `77028a54` (A0) and under the fix (M16), and
  with M13 stacked on the fix (M16+M13) it is the only one of the six arms that fails. The param form
  above is the same arrange and assert, because the parametrized body at `test_mech_inputs.py:504-507`
  is the executed arm's three lines with these values bound (analytic; read this run).

### K4: CONFIRMED, a test gap, minor (executed: M17 survived; the proposed line kills it)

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
  `test_a_stale_ledger_withholds_its_largest_block_too` (decorators from `test_mech_inputs.py:379`,
  `def` at `:385`, body to `:399`).
- **Smallest fix.** One line after `test_mech_inputs.py:395`, using that test's own `facts` (`:392`) and
  `stale` (parametrized at `:381-382`, bound at `:385`), with a message in the style of `:395`:
  `assert (facts.front_settles_utc is None) is stale, f"GC polled 23:30Z, read {brief_at.isoformat()}: {facts.front_settles_utc}"`.
- **Measured (proposed arms).** The executed arm passes on `77028a54` (A0) and under the fix (M16), and
  with M17 stacked on the fix (M16+M17) exactly `[after_the_utc_date_rolled]` fails. The in-file line is
  the same assert on the same arrange: the test's quotes (`:386-389`), poll (`:390`) and brief clocks
  (`:382`) equal the arm's, and `inputs.calendar_facts` (`:391-392`) is exactly what the arm's `_facts`
  returns (`:72-73`). That equivalence is read, not executed (analytic). Only the failure message
  differs from the executed arm, and a message cannot change an outcome.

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

## Proposed arms: results (executed by the third run's command; verified and recorded in the fourth run)

The third run issued `python mutate4.py A0 M16 M16a M16b M16c M16+M17 M16+M13` from `scratchpad/p2review`.
It finished at 06:42:10Z on 2026-09-14, after that run had died. Its records are
`scratchpad/p2review/arms.out.jsonl` (7 lines, 6969 bytes) and its stdout `arms.run1.out.txt` (the same
seven records, then `final target sha matches 77028a54 bytes: True`). Every record carries the proof
below, so no arm was re-run.

| Id | Edit (as recorded above) | note / landed / restored | pytest summary (exit) | K3 gmnp | K3 fvz | K3 cvz | K4 same | K4 rolled | K5 | As predicted |
|---|---|---|---|---|---|---|---|---|---|---|
| A0 | none | applied / True / True | 3 failed, 3 passed in 8.07s (1) | FAIL | FAIL | FAIL | pass | pass | pass | yes |
| M16 | the K3 fix | applied / True / True | 6 passed in 7.68s (0) | pass | pass | pass | pass | pass | pass | yes |
| M16a | fix without `gamma_median_not_positive` | applied / True / True | 1 failed, 5 passed in 6.53s (1) | FAIL | pass | pass | pass | pass | pass | yes |
| M16b | fix without `chain_volume_zero` | applied / True / True | 1 failed, 5 passed in 7.46s (1) | pass | pass | FAIL | pass | pass | pass | yes |
| M16c | fix without `front_volume_zero` | applied / True / True | 1 failed, 5 passed in 7.59s (1) | pass | FAIL | pass | pass | pass | pass | yes |
| M16+M17 | fix, then M17 | applied / True / True | 1 failed, 5 passed in 5.81s (1) | pass | pass | pass | pass | FAIL | pass | yes |
| M16+M13 | fix, then M13 | applied / True / True | 1 failed, 5 passed in 7.82s (1) | pass | pass | pass | pass | pass | FAIL | yes |

Column key: `K3 gmnp`, `K3 fvz` and `K3 cvz` are
`test_k3_a_read_after_the_settle_says_settled_over_a_reason_ranked_below_it[gamma_median_not_positive]`,
`[front_volume_zero]` and `[chain_volume_zero]`; `K4 same` and `K4 rolled` are
`test_k4_a_stale_stamped_front_carries_no_settle_time[same_utc_date]` and
`[after_the_utc_date_rolled]`; `K5` is
`test_k5_a_stampless_front_has_not_settled_before_the_standard_time_close`. Every summary also carries
`34 warnings`.

Proof, property by property (all executed in the fourth run unless marked analytic):

- **The run used the recorded text.** The 53-line python block under "The arms" above equals lines
  29-81 of `test_proposed_arms.py` with 0 line diffs (PowerShell line comparison). The file's mtime is
  06:28:29Z, before the run, and it has not been written since. `mutate4.py` (mtime 06:28:43Z, read in
  full) builds exactly the recorded variants: A0 has no edit; M16 is `mutate.MUTANTS["M16"]`; M16a,
  M16b and M16c come from `_guard(...)`, whose output is the recorded L302 replacement character for
  character; M16+M17 and M16+M13 concatenate M16 with `mutate.MUTANTS["M17"]` and `["M13"]`, the
  mutation pass's recorded edits. sha256 of `test_proposed_arms.py`
  `6a6a5f4d36335af8da89a042a07b03cf2aa840dfd02843e1857d6a81f0372377`, of `mutate4.py`
  `94687a010612ea4381646df5202ccb61636e0cbd9eddc8cf969963dc2fc92b3e`, of `mutate.py`
  `e0b7af88d5d4ffd6e640fce581f07510f48ac68ea8c5c11acf988e416e82a6e2`.
- **Each mutant landed.** `note: applied` means every anchor was found exactly once. `landed: true`
  means the bytes on disk equalled the mutated text and their sha differed from the original (for A0,
  equal by design: `mutate4.py:65`). The outcomes give the behavioural half: each variant flips exactly
  the arm its edit predicts, which needs the edit to be in the imported module. The harness ran each arm
  set with a fresh `PYTHONPYCACHEPREFIX` and `PYTHONDONTWRITEBYTECODE=1` (`mutate4.py:58-60`), and the
  arms file asserts at import that `booksmart.ai.mech_inputs` resolves inside `dry-p2fix`
  (`test_proposed_arms.py:26-27`); a failing assert there would have errored every arm at collection,
  and no record shows an error.
- **Each mutant was restored.** All seven records carry `restored: true` (the sha after the `finally`
  equals `76567dc0...af11b4e`), and the run ended `final target sha matches 77028a54 bytes: True`.
  Re-measured in the fourth run: target sha256
  `76567dc0144718eceb7583ce90d7be97ce2779d2bcec41ff647bec3d4af11b4e`, equal to
  `mech_inputs_77028a54.orig.bin`; target LastWriteTimeUtc `2026-09-14T06:42:10.663Z`, which is the last
  arm's restore, with no write since; `dry-p2fix` HEAD `77028a54c9b9cf9e9df279b2efff73a76db7af62`;
  `git status --porcelain` 0 lines; no `pyc-arms-*` directory left in `p2review`.
- **The red is the defect, not a broken arrange.** `scratchpad/p2review/arms.A0.direct.out.txt` was
  written at 06:43:00Z, after the last restore; the third run recorded no provenance for it. It is a
  direct `-rA` run of the arms file on the unedited tree: `3 failed, 3 passed, 34 warnings in 11.46s`,
  the same outcomes as A0. Each K3 arm fails at `test_proposed_arms.py:58`, the final assert. The first
  prints `assert (None, 'gamma...not_positive') == (None, 'settled')`, which is pytest's own truncation;
  its diff line reads `At index 1 diff: 'gamma_median_not_positive' != 'settled'`. The other two diff
  lines read `'front_volume_zero' != 'settled'` and `'chain_volume_zero' != 'settled'`. So the `arrange`
  assert at `:54` passed for all three.
- **The 34 warnings.** 22 are `PytestUnknownMarkWarning: Unknown pytest.mark.small`, one at each of the
  22 `@pytest.mark.small` lines of `dry-p2fix/tests/ai/test_mech_inputs.py` from `:106` to `:443`, and
  12 are one `DeprecationWarning` from `pytest_freezegun.py:17`; the direct output lists both. The first
  kind shows the arms ran without `dry-p2fix/pyproject.toml` as their config, because the arms file sits
  outside that tree. It follows (analytic) that `dry-p2fix/tests/conftest.py`, with its autouse
  environment snapshot and size timeouts, did not load either. None of the six arms reads the
  environment, a socket or a wall clock, so neither difference can change an outcome (analytic).

## Fourth run: regression check over every test file that reaches the changed module (executed)

The implementer's route kills any command at 30 s, so the wider suite is the part most likely never to
have run on this subject. The brief allows file-scoped runs only, so the files were selected by two
Greps over `dry-p2fix/tests` (re-run while writing this section, same result). The first,
`calendar_facts|CalendarFacts|build_synth_inputs|front_settles_utc|expiration_ledger|_calendar_section|_expiry_line`,
matches 9 files. The second, `mech_inputs|synth_inputs_json|mech_override|_build_specialist_bias_cycle|generate_specialist_live_bias`,
matches 7. Their union is 13 files, and two were left out:

- `tests/test_migration_0046_schema.py` matches only at `:30` (the migration file name), `:33` and `:95`
  (the `expiration_ledger` column).
- `tests/options/test_options_repository.py` matches only on building a ledger payload and persisting
  it (`:20-23`, `:60`, `:91-119`).

Neither is in the second Grep's list, so neither names `mech_inputs` (measured); that neither reaches
`_calendar_facts` another way is analytic.

Command, from `dry-p2fix` in PowerShell with `$env:PYTHONPATH="src"`, the brief's form:

```
python -m pytest tests/ai/test_mech_directive.py tests/ai/test_mech_directive_flow_seam.py
  tests/ai/test_mech_directive_wiring.py tests/ai/test_mech_evidence.py
  tests/ai/test_specialist_shadow_lineage.py tests/ai/test_mech_bias_cycle.py
  tests/ai/test_mech_directive_cutover.py tests/ai/test_narrative_branch.py
  tests/options/test_expiration_ledger.py tests/options/test_engine_expiration_ledger.py
  tests/ai/test_mech_inputs.py -q -p no:cacheprovider
```

Result: `394 passed in 10.84s`, with `$LASTEXITCODE` 0 read at the time. The output is
`scratchpad/p2review/regress.r4.out.txt` (7 lines, pytest's stdout only, so the command and the exit
code are recorded here rather than in that file; the M0W control below re-measures the same set under
the harness). HEAD `77028a54c9b9cf9e9df279b2efff73a76db7af62`, porcelain 0 lines before and after,
target sha256 `76567dc0...af11b4e` before and after. This run used the dry tree's own config and
conftest.

## Fourth run: K6, a new candidate, REFUTED on reachability (analytic; code read this run at `77028a54`)

**Claim tested.** The stale gate at `mech_inputs.py:288` needs `as_of`, which is read only from the
front dict (`:286`). A ledger dict whose `front` is not a dict gets a replacement front with no `as_of`
(`:282-284`), so the gate can never fire on it and `largest` keeps whatever `_largest(ledger)` returned
at `:287`, however old the ledger is. That would be C3's defect surviving on one shape.

**Why no runtime input has that shape.**

1. The only producer of `expiration_ledger` in `src/` is the engine (Grep `expiration_ledger` over the
   dry tree's `src/`), which builds the payload as
   `ledger_payload(derive_front_context(build_expiration_ledger(...), baseline=..., now=ref_now))`
   (`engine.py:612-636`) and puts it in the snapshot (`:655`).
2. Both assignments of the in-memory snapshot the cycle reads, `engine.py:216` and `:1400`, take the
   result of that same pipeline (`_run_pipeline_blocking`, `:212-214` and `:1388-1394`). The persisted
   row (`repository.py:199`) is read back only by `get_latest_snapshot` at `engine.py:1134`, which
   primes open-interest fallbacks; this is K2 item 4, unchanged.
3. `derive_front_context` returns the ledger without a front only when `front_expiration` is None
   (`expiration_ledger.py:334-335`); otherwise it always attaches a `FrontContext` whose `as_of` is
   `now` (`:376-388`).
4. `front_expiration` is None only when there are no blocks (`:231`), and with no blocks
   `_select_largest` has no candidates and returns None (`expiration_ledger.py:281-283`).

So a payload without a front also has no largest block, and the stale gate has nothing to withhold.

## Fourth run: the K3 fix across the wider files, recorded before it is applied

The 41-test file already passes under M16 (batch 3). The fix is only safe to recommend if the other ten
files pass under it too, because `test_mech_directive.py` and its siblings render the same facts.

- **Harness.** `scratchpad/p2review/mutate5.py`, written this run and read in full before the run,
  sha256 `320772527da0efecbf5484fe204b0c76cd7e4d3d51cb4c67965dcaea115023b0`. It is `mutate4.py`'s loop
  with the same sha refusal, backup assert, CRLF anchors, exactly-once anchor count, `landed` check,
  `finally` restore, fresh `PYTHONPYCACHEPREFIX` and `PYTHONDONTWRITEBYTECODE=1`. Inside the mutated
  window it runs the 11-file command above with `-rfE` (`mutate5.py:68-69`), then the proposed arms file
  with `-rA` (`:70-71`), whose K3 params pass only when the widened guard is the module that process
  imported. Output is appended to `scratchpad/p2review/regress.out.jsonl`, which did not exist before
  this run (PowerShell `Test-Path` False).
- **Variants.** `M0W`: no edit, the harness control. `M16W`: exactly M16's recorded edit
  (`mutate.MUTANTS["M16"]`, `mutate5.py:35`), L302
  `    if settled and front.get("gamma_ratio_unavailable_reason") is None:` replaced by
  `    if settled and front.get("gamma_ratio_unavailable_reason") in (None, "gamma_median_not_positive", "chain_volume_zero", "front_volume_zero"):`.
- **Expected.** M0W: 394 passed, exit 0; K3 arms 3 failed. M16W: 394 passed, exit 0; K3 arms 3 passed.
- **Command.** `python mutate5.py M0W M16W` from `scratchpad/p2review`.
- **Restore procedure if the run dies mid-mutant.** As in the mutation pass: copy
  `mech_inputs_77028a54.orig.bin` over the target, confirm sha256 `76567dc0...af11b4e`, and confirm
  `git -C scratchpad/dry-p2fix status --porcelain` returns 0 lines.

## Dispatcher close (written by the dispatcher, session c5, 2026-09-14T15:27Z; not the review leg)

The review leg died on the session limit with OUTSTANDING (1) to (3) open. Under the operator's ruling of
2026-09-14 (plan DECIDED (m)) it is not re-dispatched, and the dispatcher closed the three items as follows.

- **(1) `python mutate5.py M0W M16W`, run from `scratchpad/p2review`**, output
  `scratchpad/p2review/regress.run1.out.txt`, measured:

  | Variant | Edit | 11-file regression | Proposed arms |
  |---|---|---|---|
  | M0W | none (control) | `394 passed`, exit 0 | `3 failed, 3 passed`: the three K3 params fail |
  | M16W | the K3 fix | `394 passed`, exit 0 | `6 passed` |

  Target restored: `final target sha matches 77028a54 bytes: True`. So the K3 fix breaks none of the 11 test
  files that reach `mech_inputs.py`, and each K3 param goes red to green on it, as the section above predicted.
- **(2) Verdict.** No blocker and no major. CONFIRMED and fixed, all minor: **K3** (a defect: a settled front
  keeps `gamma_median_not_positive`, `front_volume_zero` or `chain_volume_zero`), **K4** (a test gap: M17
  survives) and **K5** (a test gap: M13 survives). K1, K2 and K6 stay REFUTED as recorded above.
- **(3) Porcelain.** `git -C scratchpad/dry-p2fix status --porcelain` was empty after the run.

**Disposition.** All three go into one GLM fix brief, `tasks/mech-calendar-p2-review-fixes-brief-2026-09-14.md`,
on `mech-calendar-p2-fixes` from `fdbf900a`, dispatched 2026-09-14T15:25Z (plan NEXT (l)). No second review
runs. The dispatcher re-applies M16's tuple drops, M13 and M17 on the fixed branch before landing, and each
must be killed.
