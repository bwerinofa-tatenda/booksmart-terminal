# Intel redesign, part 2: delta 3 to the planner's brief (the second continuation)

Written on 2026-10-05 by session `booksmart-terminal-dd`. The second planner run ended at
13:53Z on a network error: the API server couldn't be reached. It didn't end on a limit. Its last
write to the plan was at 13:45:15Z. This file tells a third `opus-planner-xhigh` run how to finish
the same plan. It changes no decision.

## 1. What to produce

Finish `tasks/intel-redesign-part2-plan-2026-10-05.md` in place. Don't start a new file, and don't
rewrite a section that is on disk. Three files still bind: the brief
(`tasks/intel-redesign-part2-plan-brief-2026-10-05.md`), delta 1, and delta 2. Where two of them
differ, the later one wins. This file replaces three parts of delta 2: its line index (section 2),
its list of what is missing (section 3), and its line about the deploy (section 6).

No commit. The dispatching session commits. The plan is committed as it stands at the commit that
carries this file, so `git diff --stat HEAD -- tasks/intel-redesign-part2-plan-2026-10-05.md`
shows what this run adds.

## 2. What is on disk

The file has 6,358 lines and 577,987 bytes. Line numbers are as of that commit; your own inserts
move everything below them.

| lines | section | state |
|---|---|---|
| 3 to 9 | the status block | written at 13:41:59Z, and behind the file: see section 3 |
| 16 to 96 | `## CONTRACT` (C1 to C9, the checks, the anti-goals) | written; `**FROZEN:**` is a placeholder |
| 97 to 259 | `## Premises` | P1 to P116 |
| 260 to 938 | `## Decisions` | K5 to K38, the data shapes, the tables, the component map, the deletions |
| 751, 778, 839 | tables A, M, and W | A1 to A16, M1 to M16, W1 to W17 |
| 868, 900 | the component map, and "Deletions that the go covers" | written before phase 5 |
| 939 to 983 | "Decisions taken while phases 3 to 6 were written" | K39 to K44 |
| 984 to 1084 | `## Steps`, the conventions | Dispatches at 1050, the baselines table at 1056 |
| 1085 to 1210 | phase 1 | steps 1.1 to 1.10 |
| 1211 to 1542 | phase 2 | steps 2.1a to 2.15 |
| 1543 to 1815 | phase 3 | steps 3.1 to 3.11 |
| 1816 to 2119 | phase 4 | steps 4.1 to 4.14 |
| 2120 to 2938 | phase 5 | steps 5.1 to 5.32; the caller's gates after the phase are at 2935 |
| 2939 to 6358 | `## Working notes` | N1 to N56 |

The second run's notes: N45 (line 5149), N46 (5215), N47 (5281), N48 (5342, continued at 5434),
N49 (5605), N50 (5785), N51 (5920), N52 (6006), N53 (6073), N54 (6144), N55 (6262), and N56
(6318). N48 to N56 hold the frontend reads for phases 5 and 6.

## 3. What is missing

The lists of identifiers below are measured: a census over the file at this commit, of every
identifier that a line cites and that no row or bold entry defines.

1. **The status block.** It says that phase 5 is on disk as far as step 5.24. Steps 5.25 to 5.32
   and the caller's gates after phase 5 are on disk too (lines 2715 to 2937). Bring the block up
   to date at your first write, and again after each section.
2. **A check of steps 5.25 to 5.32 against the mockup.** The second run wrote them in one write
   at 13:45:15Z, then began to check them against `docs/intel-redesign-mockup.html` (its lines
   374 to 449 and 884 to 1035) and against the fixtures table of phase 5. It ended before it wrote
   a word of what it found. Do the check once, and write each correction in a new note.
3. **The decisions of phase 5.** K45 is cited at lines 5 and 8. K47 is cited at 2715, 2756, 2760,
   and 5775. K48 is cited at 2670, 2672, and 2868. None has an entry, and K46 has no citation.
   Write them under the heading at line 939. Each number has to resolve to the decision that its
   citing lines mean; read those lines and the notes N48 to N56 first.
4. **Three rows of table M:** M17 (cited at 2868, 2898, 2925), M18 (2145, 6256), and M19 (6299).
5. **Three rows of table A:** A17 (cited at 1459), A18 (1372, 1412), and A19 (1374, 1410). N45
   records them at line 5161.
6. **Three amendments for phase 5**, which the status block names: the baselines table, the
   Dispatches paragraph, and the component map.
7. **Phase 6**: the page, its stylesheet (the `itl-` rules), the one swap of the route (K36), and
   the deletions. Lines 922 and 5040 cite step 6.5; keep that number for what they mean, or change
   the citing lines.
8. **The deploy steps**, as caller steps: the operator's `.env.prod` step by the variable's name,
   the recreate that it stages, and the order against the two migrations.
9. **`## Risks and escalation`**, above `## Working notes`. Eight numbers are cited and none is
   defined: R1 (lines 619, 819, 1820), R3 (1820, 5117), R9 (810), R10 (825, 826), R12 (1242), R16
   (1026), R17 (544), and R21 (5069). Each has to resolve to the risk that its citing line means.
10. **Premises P117 to P124.** P117 is cited at lines 1185, 1861, and 5222; P118 at 1227; P119 at
    1279; P120 at 1307; P121 at 1342; P122 at 1359, 1417, 1580, and 5163; P123 at 1362, 1417, and
    5174; P124 at 5169. N45 holds the second run's measurements for P122, P123, and P124. For the
    others, read the citing line, establish the claim again with a command or a `file:line`, and
    write the row. Don't fill a row from what the citing line implies.
11. **A last pass**, when the sections exist: every P, K, R, C, A, M, and W identifier that the
    file cites resolves; every step that another line cites exists; the deletions table and the
    component map agree with the steps of phase 6; the path check of the TOOLS line is run once
    more; and the phase count at the top is the count of the phases written.

## 4. How to read the file

The file is too large to read from end to end in one run. Give every `Read` a `limit`.

- Read in full: lines 1 to 96 (the status block and the CONTRACT), 260 to 983 (the Decisions),
  984 to 1084 (the conventions), 2120 to 2175 (the opening of phase 5), and 2715 to 2938 (the
  component steps, which phase 6 mounts).
- Read by need: the Premises, phases 1 to 4, the rest of phase 5, and a note when a line cites it.
- Trust what the Decisions section locks. Check a `file:line` again only where a step you write
  rests on it, and anchor on the identifier.

The plan cites code lines against `bab53de5`. `main` has moved since; `git rev-parse HEAD` printed
`7cb305d2` at 2026-10-05T14:22:50Z. Keep `bab53de5` as the revision.

## 5. How to write

- One section for each write, then the status block. Treat every write as the last one you get:
  the first run lost its last measurements by holding them, and the second run lost its check of
  eight steps the same way.
- A measurement goes into a working note in the same step that takes it, before it is used.
- Order: the status block; items 3 to 6 of section 3, which close phase 5; the check of item 2;
  phase 6; the deploy steps; the Risks; the premises; and then the last pass.
- The rules of the brief hold: no implementation code in a step, and every word the trader reads
  comes from the mockup or from table W.

## 6. Limits

Section 10 of the brief and section 6 of delta 2 stand, with one change. Session
`booksmart-terminal-e0`, which announced today's deploy, is closed. Another session may run the
deploy from `main` between 21:00Z and 22:00Z, or it may not run tonight. Your rule doesn't change:
start nothing heavy at any hour, and run no command at all against a container between 20:55Z and
22:10Z.

The refused read stays refused (N44), by every route. If this run ends early too, the file is the
handover.

## 7. The answer

As section 7 of delta 2: when the plan is complete, set the status block to say so, put the phase
count at the top of your answer, and list what is the operator's under OPEN.
