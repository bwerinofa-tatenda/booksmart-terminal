# Intel redesign, part 2: delta 2 to the planner's brief (the continuation)

Written on 2026-10-05 by session `booksmart-terminal-dd`. The first planner run ended at about
10:40Z on the account's session limit, in the middle of the Steps section. This file tells a new
`opus-planner-xhigh` run how to finish the same plan. It changes no decision.

## 1. What to produce

Finish `tasks/intel-redesign-part2-plan-2026-10-05.md` in place. Don't start a new file, and don't
rewrite a section that is on disk. The brief is
`tasks/intel-redesign-part2-plan-brief-2026-10-05.md`, as
`tasks/intel-redesign-part2-plan-brief-delta-1-2026-10-05.md` changes it. Both still bind. Where
they differ, delta 1 wins. The plan's own DECIDED line already carries delta 1.

No commit. The dispatching session commits. The plan file is committed as it stands at the commit
that carries this file, so `git diff --stat HEAD -- tasks/intel-redesign-part2-plan-2026-10-05.md`
shows what this run adds.

## 2. What is on disk

The file has 3,707 lines. Line numbers are as of that commit; your own inserts move everything
below them.

| lines | section | state |
|---|---|---|
| 3 to 9 | the status block | written at 10:17:05Z, and behind the file: see section 3 |
| 16 to 96 | `## CONTRACT` (C1 to C9, the checks, the anti-goals) | written; `**FROZEN:**` is a placeholder |
| 97 to 259 | `## Premises` | P1 to P116 |
| 260 to 938 | `## Decisions` | K5 to K38, the data shapes, tables A, M and W, the component map, "Deletions that the go covers" |
| 939 to 1039 | `## Steps`, the conventions | how a step reads, the worktree, the implementer's rules, the dispatches, the baselines, the key table |
| 1040 to 1165 | phase 1 | steps 1.1 to 1.10 |
| 1166 to 1497 | phase 2 | steps 2.1 to 2.15, and the caller's gates after phase 2 |
| 1498 to 3707 | `## Working notes` | N1 to N44 |

The notes that hold the newest decisions and corrections are N26 (line 2411), N32 (2685), N35
(2855), N37 (3085), N38 (3225), N39 (3394), N40 (3440), N41 (3479), N42 (3553), N43 (3577), and
N44 (3619). A later note corrects an earlier one, and the Decisions section is the locked form.

## 3. What is missing

1. **Phases 3 to 6.** The dispatch list at line 1007 and the baselines table at line 1017 already
   name step ranges in them (3.5 to 3.8, 4.1 to 4.5, 5.1, 5.2, 6.2, 6.3), and other sections cite
   steps 4.2, 4.9, and 6.5. Keep those numbers where the design still holds; where a number has to
   move, change the citing line too.
2. **The deploy steps**, as caller steps: the operator's `.env.prod` step by the variable's name,
   the recreate it stages, and the order against the migrations.
3. **`## Risks and escalation`**, above `## Working notes`. The file cites R1, R3, R9, R10, R12,
   R16, R17, and R21 (lines 544, 619, 810, 819, 825, 826, 981, 1197, 3334, 3628, 3676) and defines
   none. Each cited number has to resolve to the risk that its citing line means.
4. **Premises P117 to P123.** They are cited and have no row: P117 at lines 5 and 1140; P118 at
   1182; P119 at 1234; P120 at 1262; P121 at 1297; P122 at 1314 and 1372; P123 at 1317 and 1372.
   Read each citing line, establish the claim again with a command or a `file:line`, and write
   the row. The first run's last words were that it was about to write "the amendments and
   premises for what I just measured". Those measurements were never written, so they aren't
   known. Don't fill a row from what the citing line implies.
5. **The status block.** It says phase 1 is the last one written. Phase 2 is on disk too. Bring
   it up to date at your first write, and again after each phase.
6. **A last pass**, when the sections exist: every P, K, R, C, A, M, and W identifier that the
   file cites resolves; every step that another line cites exists; the deletions table and the
   component map agree with the steps of phase 6; and the phase count at the top is the count of
   the phases written.

## 4. How to read the file

The file is about 314,000 bytes. Reading it from end to end spends most of a run before the first
write. Give every `Read` a `limit`.

- Read in full: lines 1 to 96 (the status block and the CONTRACT), 260 to 938 (the Decisions),
  939 to 1039 (the conventions), and 1040 to 1165 (phase 1, as the model of a phase).
- Read by need: the Premises, phase 2, and a note when a decision cites it.
- Trust what the Decisions section locks. Check a `file:line` again only where a step you write
  rests on it, and anchor on the identifier.

`main` has moved since `bab53de5`; `git rev-parse HEAD` printed `283fa66a` at 2026-10-05T11:11Z.
The plan cites lines against `bab53de5`. Keep that revision, run the path check of the TOOLS line
once more, and add its result to that line.

## 5. How to write

- One phase for each write, inserted above `## Working notes`, then the status block. Treat every
  write as the last one you get: the first run lost its last measurements by holding them.
- A measurement goes into a working note in the same step that takes it, before it is used.
- Order: phase 3, phase 4, phase 5, phase 6, the deploy steps, the Risks, the premises P117 to
  P123, and then the last pass. If you take a premise's measurement earlier, write its row then.
- The rules of the brief hold: no implementation code in a step, and every word the trader reads
  comes from the mockup or from table W.

## 6. Limits

Section 10 of the brief stands. Four additions:

- **The refused read stays refused.** At about 09:35Z the permission system refused a read of the
  null counts in `public.liquidity_key_levels` and `public.large_trade_alerts` (N44). Don't try
  it again by any route, and don't try a query that gets the same numbers another way. It goes to
  the operator in words. R21 carries it, and so does OPEN.
- **Another refusal is handled the same way**: record it in a note, state the quantity in words,
  and put it under OPEN.
- **A deploy runs today from 21:00Z to 22:00Z**, by session `booksmart-terminal-e0`. Start
  nothing heavy at any hour, and run no command at all against a container between 20:55Z and
  22:10Z.
- **If the limit ends this run too**, the file is the handover. That is why the status block is
  written after each phase.

## 7. The answer

When the plan is complete: set the status block to say so, put the phase count at the top of your
answer, and list what is the operator's under OPEN. That list has at least the ruling on the
half-hour run's effect on what the signal slot reads (K35, N39), the refused read (R21), and the
key in `.env.prod` as a step.
