# Brief: why the feed queue still fills on NQ and at the ES close

For `opus-diagnoser`. Read-only on the product. Follow `diagnose`. Written 2026-10-06T07:39:39Z
(pasted) by the session that owns track C. Read this repo at `5c849292`.

## The symptom, measured

The batched consumer (D622, `tasks/queue-overflow-fix-2026-10-04.md`) went live 2026-10-04. In the
cash session of 2026-10-05 it cut drops by more than 99%, and two bursts remain
(`public.system_metrics`, `component='feed'`, read 2026-10-06T07:04Z):

| Product | Drops 13:30Z to 20:00Z | Depth average | Depth peak | By the minute, 06:10Z to 22:00Z |
|---|---|---|---|---|
| ES | 0 | 22.3 | 2,144 | 114,025 dropped in the 20:00Z minute only |
| GC | 0 | 3.1 | 268 | none |
| NQ | 57,255 | 879.2 | 50,000 | 64,952 dropped in 6 minutes between 14:35Z and 20:00Z |

The same window on 2026-10-02 is row P25 of the fix plan's Premises table.

## The question

What fills the queue to its limit in those minutes: name the cause of the NQ bursts and the cause
of the ES burst at 20:00Z, each chosen among competing explanations, with the ones ruled out.
They may be one cause or two.

## Where to start

- The fix plan, by line range and never whole (its lines are very long): OPEN 1, OPEN 11 and
  OPEN 12, D-9, and the review's MAJ-1 in `docs/queue-batch-consumer-code-review.md` (the
  consumer's rate is 256 events times the loop's turn rate, so a slow loop turn is a candidate).
- The cash-open probe's output for 2026-10-05, 13:25Z to 14:39Z:
  `tasks/queue-overflow-diagnosis-2026-10-04/open-2026-10-05` (720 files; list it, read a few).
  It doesn't cover 14:35Z onward in full, nor 20:00Z.
- `tasks/vp-go-live-2026-10-04.md`, rows 48 to 52, another session's reading of the same evening.
- The control: GC runs the same code on the same host and dropped nothing. ES dropped nothing
  until one minute. Say what differs.
- Database reads and `docker logs` work as `AGENTS.md` describes ("Probes that look blocked").

## Keep it cheap (operator, 2026-10-06: "use a token efficient approach")

- A first leg was stopped a minute in and left a stub report. Continue in that file.
- Start from the database, not from documents: one per-minute query on `event_queue_depth`,
  `queue_overflow_drops` and whatever loop or host metric `system_metrics` holds, for the seven
  drop minutes and the minutes around them, on all three products. Let that pick the hypotheses.
- Read a document only by `Grep` for an identifier and then a small line range. Never read the
  fix plan's STATUS, DONE or NEXT lines; each is thousands of words.
- Don't list or read the 720 probe files broadly. Open one only if a hypothesis needs it.
- Capture `docker logs` to a file and `Grep` it; never print a log into the context.
- Three to five hypotheses, one probe each, and stop when the control separates them. If two
  can't be separated from what is stored, stop and name the missing measurement.
- The report is short: tables and the commands, no narrative.

## Rules

- Change nothing in the product, the database, a container or `config/`. No deploy, no restart,
  no load test on the host. The CPU-hog probe in the NQ container was refused by the safety
  check once; don't run it or anything like it.
- Never open `.env.prod`. Never print a container's environment.
- No heavy job on the host between 13:25Z and 20:00Z.
- Keep a STATUS block at the top of the report and update it as you go.

## The report

`docs/queue-bursts-diagnosis-2026-10-06.md`. It needs:

- the probe commands and their output;
- the ranked hypotheses, each with its prediction;
- the control;
- each cause, with an evidence label on every claim;
- what was ruled out;
- what a fix would have to change (the behaviour, not the code).

If the evidence on disk can't separate two explanations, say which measurement would,
and when it can be taken.
