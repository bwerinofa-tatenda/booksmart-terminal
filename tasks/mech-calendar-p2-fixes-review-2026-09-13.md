STATUS: in progress
LAST UPDATED: 2026-09-14 second run; probe_p1.py RUN (exit 0, 70 lines, output at
              scratchpad/p2review/probe_p1.out.txt) and its results recorded below; no mutant applied yet
TOOLS: Bash DEAD this run (`echo probe-q7k3m9zx; git rev-parse HEAD` returned EMPTY, and the side-effect
       file `scratchpad/bashprobe-final-q7k3m9zx.txt` does not exist per Read). PowerShell WORKS
       (token `ps-probe-r4t8w2` came back, `git rev-parse HEAD` returned d9d70e09 in the shared tree;
       re-probed after a context compaction: token `ps-probe-resume-m3v8` written to a file and read
       back by content, `git rev-parse HEAD` in dry-p2fix returned 77028a54c9b9cf9e...).
       Read, Glob, Grep, Write available. Every command in this review runs through PowerShell.
LEGS: opus: in progress (single strong leg at max per the brief and D252; no Codex leg, no Fable leg,
      by the brief's instruction, so this is a SINGLE-LEG review)
      codex: not dispatched (brief: Codex gone since 2026-09-12; brief forbids a second leg)
CONFIRMED: none yet (K3 behaviour executed; severity ruling pending a consumer grep)
OUTSTANDING: (1) K2: confirm the engine's DTE filter and the ledger's as_of use one clock; (2) K1:
             reachability of a naive stamp (replay feed); (3) K3: grep consumers of the `settled` reason;
             (4) mutation pass with old/new text recorded here first; (5) Priority 3 section; (6) cull,
             verdict, what I verified.

# Review: mech-calendar priority 2 fixes for C3, C4 and C2

- **Brief:** `tasks/mech-calendar-p2-fixes-review-brief-2026-09-13.md` (committed at `a1fd9108`)
- **Subject:** `9d464c0d..77028a54` on local branch `mech-calendar-p2-fixes-dry` (six commits,
  `f54f717e` to `77028a54`). Every citation is against `77028a54`.
- **Files:** `src/booksmart/ai/mech_inputs.py`, `tests/ai/test_mech_inputs.py`
- **Mutation worktree:** `scratchpad/dry-p2fix`, detached at `77028a54`.
- **Shape:** single strong leg at max (D252). No second model leg was run.
- **History:** the first run of this review died on the account usage limit at about 20:08Z on
  2026-09-13 and left only a skeleton. This file is a from-scratch second run.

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

## Boundary probes (executed: `scratchpad/p2review/probe_p1.py`, exit 0)

The script calls `_calendar_facts` on ledgers built by the real `build_expiration_ledger` /
`derive_front_context` / `ledger_payload`, against both the dry worktree module (NEW) and the
`9d464c0d` module (BASE). It writes nothing to any tree.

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

## Candidates under verification (analytic until marked otherwise)

- **K1** `mech_inputs.py:301` naive stamp raises. EXECUTED: new raise path, base did not raise. Reachability
  still being traced; the ledger already raises on the same stamp whenever a baseline is loaded.
- **K2** `mech_inputs.py:299` `==`. EXECUTED: the forced construction shows `==` misses a past-dated front;
  refutation rests on the engine filter, whose clock is being checked against the `as_of` clock.
- **K3** `mech_inputs.py:302` guard keeps reasons the ledger ranks below SETTLED. EXECUTED: the rendered
  label depends on whether the poll landed before or after the settle.
- **K4** test gap: nothing pins `front_settles_utc` for a stale stamped front (mutant pending).
- **K5** test gap: every stampless boundary arm is in EDT; production is DST-correct (executed above), the
  question is whether a fixed-offset mutant survives (mutant pending).
