# Brief for the planner: repair of the short volume profile

Written 2026-10-05 by session `booksmart-terminal-da`, which carries the volume profile go-live
(`tasks/vp-go-live-2026-10-04.md`). The planner is `opus-planner-xhigh`, because the phase count
isn't known. Write the plan to `tasks/vp-profile-repair-2026-10-05.md`. Don't commit; the
dispatching session commits.

## 1. The request

The operator's words, 2026-10-05: "fix it". They answer this sentence of my report: "nothing in
`main` fixes it, and the profile can't repair itself between restarts. A repair path would be new
product code, so it needs a plan and your go if you want it." The register entry is in
`tasks/operator-rulings.md`, "the roster removal gets its go, the short profile is to be fixed".

The plan can't widen my reading: "it" is the shortfall of the stored row and of the live profile.
The go names no deploy.

## 2. What is known

Read `tasks/vp-snapshot-volume-shortfall-2026-10-05.md` first, in full. Its line citations are
against `9c13b09e` and resolve with `git show 9c13b09e:<path>`. Everything in it is a hypothesis
for your Premises table until you open the file or run the query yourself.

- The tracker's histogram never received some trades, by two routes. The feed queue filled and
  evicted them, or the bridge delivered the tape late and the 21:00Z reset stored the row first.
- A process start repairs the profile, because the seeder replays the stored tape into it.
  Between starts nothing does.
- The live profile and the stored row are the same histogram. So the directive's raw-profile rules
  (R6 and R8), the magnets in `signals/construction.py`, and the terminal's profile frame read a
  short profile in those sessions.
- No column says a stored row is short. The test today is the row's `total_volume` over the sum of
  the session's `minute_bars.volume`, complete at 0.99 or more.

## 3. What the plan must deliver

Turn these into the CONTRACT's deliverables and binary checks. Sharpen them; don't add to them.

1. After a span in which trades were lost or late before the tracker, the live profile comes back
   to the volume of the stored tape without a process restart, inside a bound the plan states.
2. The row stored at the session reset holds the session's tape. Where the tape arrives after the
   reset, the plan says what happens to the row, and what happens to the late trades.
3. A reader with only the database can tell a complete stored row from a short one.
4. While the live profile is known to be short, the plan says what its three readers do. Any
   change to when a signal fires or to what the trader receives is named as such, because that
   part comes back to the operator before it is built.

## 4. Questions the plan must answer with evidence

1. Do trades of a closed session that arrive after the 21:00Z reset enter the next session's
   histogram today? The diagnosis didn't test it.
2. How complete is `public.trades`, and how far behind the market is its newest row during a cash
   session? A repair from the tape is only as good as the tape. Two older records say the tape
   had holes in the cash session and that its frontier lagged (`docs/market-dynamics-ledger.md`
   entries 3.14 and 3.16, and the tape coverage script `scripts/tape_coverage.py`). The diagnosis
   found the tape equal to the bars in the hours it compared, and doubled live rows on part of
   2026-09-24. Measure it; don't inherit either.
3. Does any writer put synthetic rows into `public.trades` (grep `backfill_vp`)? A repair must not
   read them as trades.
4. What tells the running process that its profile is short: the rise of `queue_overflow_drops`,
   the bridge's feed age, a comparison with volume the process already holds, or something else?
   Pick one and say why the others lose.
5. How does a rebuild avoid counting a trade twice, or dropping one, at the join between the
   replayed tape and the live stream?
6. What does the fix cost the event loop while it runs? The queue overflow is a symptom of a
   starved loop (`tasks/queue-overflow-diagnosis-2026-10-04.md`), so a repair that blocks the loop
   causes the loss it repairs.

## 5. What is already decided, and by whom

- Other work owns the causes. D622 (`tasks/queue-overflow-fix-2026-10-04.md`, deployed 2026-10-04)
  owns the queue overflow, and its first cash-session reading comes after 20:00Z today. The
  feed-age gate (`tasks/feed-age-gate-2026-09-26.md`, branch `feed-age`, merged into `main`
  with its tip at `ec64d21c`) holds signals while the bridge feed is old. Why the bridge lagged on 2026-09-24 and 2026-09-29 is not
  this plan's question. This plan makes the profile whole whatever lost the trades.
- The `volume_profile` specialist is being removed from the backend roster under its own go
  (`tasks/vp-roster-removal-2026-10-05.md`). Don't lean on anything that plan deletes, and don't
  edit a file it edits unless the fix can't be made elsewhere; if it can't, say so under OPEN.
- Features ship live, with no shadow stage (operator ruling 2026-09-28).
- The pre-launch bar goes up for a live change: this is the signal path and data integrity, so
  every guard carries its mutation, at the seam a reader observes.

## 6. Anti-goals

- No change to `BaseFeed` or `BaseOptionsFeed`, and no Rithmic path in Python. Either one is a
  STOP condition: hand the plan back with the reason.
- No new migration unless deliverable 3 can't be met without one. If it can't, say so at the top
  of your answer, because the `alembic/versions/` chain rebuilds the live volume.
- No rewrite or backfill of stored rows already in the table. If old rows should be marked or
  repaired, that is a separate decision; put it under OPEN with what it would touch.
- No setting, flag, or tunable that nobody asked for.

## 7. Host rules for this run

The host is short of memory, and a cash-session measurement runs today.

- Between 13:25Z and 20:00Z on 2026-10-05, and again between 20:55Z and 22:00Z: no test run beyond
  one small file, no build, no container start, and no query that scans `public.trades`. A read
  there is bounded by instrument, by a span of at most one hour, and by a `limit`. Prefer
  `public.delta_metrics`, `public.minute_bars`, and `public.system_metrics`.
- A premise that needs a heavy read goes under OPEN as a blocker with the exact query, and the
  dispatching session runs it after 22:00Z.
- Database reads, from PowerShell at the repo root:
  `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A -t -c "..."`.
  Never open, copy, or print `.env.prod`.
- Paste every timestamp from the host; don't type one.

## 8. What comes back

The plan file, with its CONTRACT left unfrozen, its Premises table, its decisions, its steps
marked prefactor, red, or green, the mutation for each guard, file-scoped test commands with
their baseline counts, the gates that stay with the dispatching session, the deploy order with
what the first process start does, the review need check, and the phase count at the top of your
answer. Keep your own STATUS block current in the file as you go.

## 9. Continuation, 2026-10-05

The first leg on this brief ended on an API error after 13:28Z, before it wrote any plan
section. Its file is `tasks/vp-profile-repair-2026-10-05.md`, committed as it stood in
`adc1e78a`: a STATUS block and Working notes passes 1 to 4. The notes hold its design leanings
and a list of what it ruled out.

- You are a fresh leg. Read that file first, whole, and continue from it. Don't repeat a
  measurement that a note already carries. Open the source a note cites only where a premise
  needs the line again.
- Its OPEN gives the order for what is left: CONTRACT, Premises, Decisions, Steps, Risks.
- Section 5 said the feed-age gate was not in `main`. That was wrong and is corrected above.
  The first leg's note Q7 found it, and `git merge-base --is-ancestor feed-age main` exits 0.
- `python scripts/vale_changed.py tasks/vp-profile-repair-2026-10-05.md` prints four alerts on
  the notes (lines 17, 27, 63, 73). Clear them, and return with that command printing none.
- Section 7 holds as written. The first hold window is in force until 20:00Z.

### Second continuation, 2026-10-05

The second leg ended on a session limit after 15:12Z, its file's last write. The file is
committed as it stood in `e4af9cf6`: the CONTRACT (not frozen), the Premises table, and
Working notes passes 5 to 7. Where this subsection differs from the bullets above, it wins.

- You are a third leg, fresh. Read the file whole and continue from it.
- What is left: Decisions, Steps, Risks, the Deploy section, and the OPEN list. The CONTRACT
  cites every one of them.
- The file's STATUS block is behind the file. It says no Premises section exists, and one does
  (lines 56 to 148). Bring the STATUS block up to date first, and check that table against
  the notes before you build on it.
- The CONTRACT was written before pass 7. The list headed "Changed in pass 7, against pass 6"
  holds what the CONTRACT doesn't carry yet: the counter's name in C8, the four files of C1,
  the tape that C9 compares with, and the one sentence in `episodes/runner.py` (note S21).
  Bring the CONTRACT into line with it.
- The prose gate needs a base now, because the notes are committed.
  `python scripts/vale_changed.py --base cc55758f tasks/vp-profile-repair-2026-10-05.md`
  prints 13 alerts. Return with that command printing none.
- Write each section to the file as you finish it and update the STATUS block each time, so
  another interruption costs one section at most.
- The first hold window ends at 20:00Z, and the second runs 20:55Z to 22:00Z.
