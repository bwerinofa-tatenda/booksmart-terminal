# Dossier extraction report, 2026-09-05 review

Mechanical extraction leg for `tasks/signal-review-2026-09-05.md` §3.2. Produces
`scripts/signal_review_dossiers.py`, 76 JSON files under
`docs/signal-review/2026-09-05/dossiers/` (untracked, regenerable), and
`docs/signal-review/2026-09-05/dossier-index.md`. No scoring, no judgement; every
join key below was measured against the boundary `generated_at >
'2026-09-01T21:15:03Z'`, not assumed.

## 1. Join keys, measured

### `signal_attempts.signal_id` and `signal_events.signal_id`

The task file's OPEN item read this as unresolved. Measured directly:

```sql
select count(*) as attempts_not_matching_signals_id
from booksmart_data.signal_attempts a
where a.created_at > '2026-09-01T21:15:03Z' and a.outcome = 'EMITTED'
and a.signal_id not in (select id::text from booksmart_data.signals);
```

```
 attempts_not_matching_signals_id
-----------------------------------
                                48
```

```sql
select count(*) as attempts_not_matching_signal_code
from booksmart_data.signal_attempts a
where a.created_at > '2026-09-01T21:15:03Z' and a.outcome = 'EMITTED'
and a.signal_id not in (select signal_code from booksmart_data.signals);
```

```
 attempts_not_matching_signal_code
------------------------------------
                                  0
```

`signal_id` on both `signal_attempts` and `signal_events` holds `signals.signal_code`
(text, e.g. `020926ASIA1`), never `signals.id` (the integer primary key). The script
joins on `(signal_code, instrument)` for both tables.

### `staging_mech_directives` and `staging_fusion_panels`

No `signal_id` column on either; both are cycle-scoped, not signal-scoped. A signal's
directive is "latest directive on this instrument at or before `generated_at`"
(`index_latest_before`, `signal_review_dossiers.py:106-120`); a signal's panel is
resolved through an ordered fallback (below), because `payload` does not always carry
a panel reference.

### Fusion-panel route, tallied across all 76 dossiers

```
payload.specialist_panel_id  45   (all 45 constructed signals)
directive.panel_id           31   (all 31 EP emissions)
payload.specialist_cycle_id   0
latest panel before at        0
```

Constructed-signal payloads always carry `specialist_panel_id`. EP payloads carry
neither `specialist_panel_id` nor `specialist_cycle_id` (their payload shape has no
panel reference at all), so every EP dossier falls through to the directive's
`panel_id`. The cycle-id route and the latest-before fallback exist for robustness
but were never exercised on this window; `join_notes` in each dossier records which
route fired.

### `pattern_episodes` and `ledger_gate_decisions`

Neither carries a signal reference. Both are windowed around each signal's
`generated_at`: episodes in `[-60m, +5m]` on `opened_at` or `resolved_at`, gates in
`[-10m, +1m]` on `at` (`build_dossier`, `signal_review_dossiers.py:288-301`). These
are association windows, not foreign keys, and are named as such in each dossier's
`join_notes`.

### `staging_specialist_findings`

Keyed by `panel_id`, resolved after the panel above.

```sql
select
  (select count(*) from booksmart_data.staging_fusion_panels
     where generated_at > '2026-09-01T21:15:03Z') as panels,
  (select count(*) from booksmart_data.staging_specialist_findings
     where generated_at > '2026-09-01T21:15:03Z') as findings;
```

```
 panels | findings
--------+----------
    219 |     1314
```

1314 = 219 x 6 exactly: a clean 1 cycle : 1 directive : 1 panel : 6 findings
relationship over the window (219 directives measured separately, same count).

## 2. Instrument-form mismatch, measured

```sql
select 'signals' as tbl, instrument from booksmart_data.signals
  where generated_at > '2026-09-01T21:15:03Z' group by instrument
union all select 'attempts', instrument from booksmart_data.signal_attempts
  where created_at > '2026-09-01T21:15:03Z' group by instrument
union all select 'directives', instrument from booksmart_data.staging_mech_directives
  where generated_at > '2026-09-01T21:15:03Z' group by instrument
union all select 'panels', instrument from booksmart_data.staging_fusion_panels
  where generated_at > '2026-09-01T21:15:03Z' group by instrument
union all select 'episodes', instrument from public.pattern_episodes
  where opened_at > '2026-09-01T21:15:03Z' group by instrument
union all select 'gates', instrument from public.ledger_gate_decisions
  where at > '2026-09-01T21:15:03Z' group by instrument
union all select 'events', instrument from booksmart_data.signal_events
  where ts > '2026-09-01T21:15:03Z' group by instrument
order by 1, 2;
```

| table | instrument form |
| --- | --- |
| signals, attempts, directives, panels, events | `GCZ6:COMEX`, `ESU6:CME`, `NQU6:CME` (full form) |
| episodes, ledger_gate_decisions | `GCZ6`, `ESU6`, `NQU6` (bare form) |

The script's `bare()` helper (`signal_review_dossiers.py:95-97`) strips the
`:EXCHANGE` suffix before matching against `pattern_episodes` and
`ledger_gate_decisions`; every other join uses the full form directly.

## 3. The 48-vs-45 discrepancy, corrected

The task file's OPEN item states this as "48 EMITTED attempt rows against 45 signal
rows... the dossier leg names the three," which reads as three orphan attempts with
no matching signal. Measured, that framing is wrong: every EMITTED attempt matches a
signal by `(signal_code, instrument)` (0 orphans, per §1 above). The actual shape is
three `(signal_id, instrument)` pairs each carrying two EMITTED rows:

```sql
select signal_id, instrument, count(*) as n,
  string_agg(suppressed_duplicate::text, ',' order by created_at) as suppressed_flags
from booksmart_data.signal_attempts
where created_at > '2026-09-01T21:15:03Z' and outcome = 'EMITTED'
group by signal_id, instrument having count(*) > 1 order by signal_id;
```

```
 signal_id | instrument | n |    suppressed_flags
-----------+------------+---+-------------------------
 030926NY4 | NQU6:CME   | 2 | true,false
 040926NY2 | NQU6:CME   | 2 | true,false
 040926NY5 | GCZ6:COMEX | 2 | true,false
```

```sql
select count(*) as emitted_rows, count(distinct (signal_id, instrument)) as distinct_pairs
from booksmart_data.signal_attempts
where created_at > '2026-09-01T21:15:03Z' and outcome = 'EMITTED';
```

```
 emitted_rows | distinct_pairs
--------------+-----------------
           48 |              45
```

Each of the three pairs has one row with `suppressed_duplicate=true` and one with
`suppressed_duplicate=false`, so the pipeline attempted the same signal twice and
flagged the repeat. `load_attempts()` (`signal_review_dossiers.py:136-150`) keys on
`(signal_id, instrument)` and returns a list, so both rows survive into the dossier
rather than one silently overwriting the other; `485.json` (signal `040926NY5`) is
the worked example, with `attempt` holding both rows.

## 4. Null and empty join counts, all 76 dossiers

```
null_attempt:        31   (= all 31 EP signals; EP emissions carry no attempt row)
null_directive:        0
null_fusion_panel:     0
null_findings:         0
empty_episodes:        7
empty_ledger_gates:   26
empty_events:         31   (= all 31 EP signals; the events table only carries
                            lifecycle rows for constructed signals with targets/stops)
```

`null_attempt` and `empty_events` land on exactly the EP population and nowhere
else: all 45 constructed signals have both an attempt row and at least one
lifecycle event; 0 EP signals have either. `null_directive`, `null_fusion_panel`
and `null_findings` are all 0, so every one of the 76 signals resolved a directive,
a panel and a findings set; `empty_episodes` (7) and `empty_ledger_gates` (26) are
genuine "nothing fired in the association window" results, not join failures.

Blank text fields returned by psql's CSV output are indistinguishable from SQL
`NULL` (`csv.DictReader` collapses both to `""`); `convert()`
(`signal_review_dossiers.py:77-92`) normalises every remaining blank string to
`None` after the named-group casts, so a dossier never carries an ambiguous `""`
where the source column is nullable.

## 5. Script size

`scripts/signal_review_dossiers.py` is 366 lines, over the repo's roughly 250-line
soft guideline for a single script. Disclosed rather than padded around: the task
spans 8 source tables, 3 join strategies (exact key, latest-before, association
window) and a 4-route panel fallback, each with its own load function and cast
group; the first draft was 423 lines and the 366 already reflects consolidating 7
per-table column-list constants into one `COLS` dict and sharing one
`index_latest_before()` helper between the directive and panel lookups rather than
duplicating the bisect logic twice.

## 6. Gates

```
python -m ruff check --no-cache scripts/signal_review_dossiers.py
All checks passed!
```

```
wrote 76 dossiers to docs\signal-review\2026-09-05\dossiers
{'null_attempt': 31, 'null_directive': 0, 'null_fusion_panel': 0, 'null_findings': 0,
 'empty_episodes': 7, 'empty_ledger_gates': 26, 'empty_events': 31}
```

## 7. Commits

- `scripts/signal_review_dossiers.py`: `e6904d4f`
- `docs/signal-review/2026-09-05/dossier-index.md`, `dossier-report.md`: this commit
