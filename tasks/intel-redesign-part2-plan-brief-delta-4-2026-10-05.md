# Intel redesign, part 2: delta 4 to the planner's brief (the third continuation)

Written on 2026-10-05 by session `booksmart-terminal-dd`. The third planner run ended at about
15:05Z on the account's session limit, which reset at 16:10Z. Its last write to the plan was at
15:05:03Z. This file tells a fourth `opus-planner-xhigh` run how to finish the same plan. It
changes no decision.

## 1. What to produce

Finish `tasks/intel-redesign-part2-plan-2026-10-05.md` in place. The brief
(`tasks/intel-redesign-part2-plan-brief-2026-10-05.md`) and deltas 1 to 3 still bind. Where two of
them differ, the later one wins. This file replaces delta 3's line index (its section 2), its list
of what is missing (its section 3), and the line ranges of its section 4. Delta 3's sections 5 to
7 stand as they are, with the two changes of section 5 below.

No commit. The dispatching session commits. The plan is committed as it stands at the commit that
carries this file, so `git diff --stat HEAD -- tasks/intel-redesign-part2-plan-2026-10-05.md`
shows what this run adds.

## 2. What is on disk

The file has 6,764 lines and 619,000 bytes. Line numbers are as of that commit; your own inserts
move everything below them.

| lines | section | state |
|---|---|---|
| 3 to 9 | the status block | last written at 15:03:57Z; see section 3 |
| 16 to 96 | `## CONTRACT` | written; `**FROZEN:**` is a placeholder |
| 97 to 259 | `## Premises` | P1 to P116 |
| 260 to 1100 | `## Decisions` | K5 to K48, the data shapes, the tables, the component map, the deletions |
| 751, 781, 845 | tables A, M, and W | A1 to A19, M1 to M19, W1 to W17 |
| 874, 947 | the component map, and "Deletions that the go covers" | the map has phase 5's amendment at 910 |
| 986 | "Decisions taken while phases 3 to 6 were written" | K39 to K48 |
| 1101 to 1213 | `## Steps`, the conventions | Dispatches at 1167, the baselines table at 1177 |
| 1214 to 3100 | phases 1 to 5 | 82 steps; phase 5 starts at 2249 and is closed |
| 3101 to 6764 | `## Working notes` | N1 to N58 |

The third run's notes are N57 (line 6522), the check of steps 5.25 to 5.32 against the mockup,
and N58 (line 6594), its reads for phase 6. N58 ends with "Phase 6's design, as it stood at
15:04Z" at line 6751. That entry is the third run's handover: start phase 6 from it.

## 3. What is missing

The identifiers below are measured: a census over the file at this commit, of every identifier
that a line cites and that no row or bold entry defines. K, M, A, W, C, and N all resolve.

1. **The status block.** Each run has kept the text of the run before it, so the block is now
   long and hard to read. Replace it at your first write with one current block: what is on disk,
   what isn't, and the OPEN line. Git holds the older texts. Its OPEN line names the premises as
   P117 to P124; the census finds P117 to P131.
2. **Phase 6**: the page, its stylesheet (the `itl-` rules), the one swap of the route (K36), and
   the deletions. Line 1074 cites step 6.1. Lines 969, 5202, and 6753 cite step 6.5. Keep those
   numbers for what the citing lines mean, or change the citing lines.
3. **The deploy steps**, as caller steps: the operator's `.env.prod` step by the variable's name,
   the recreate that it stages, and the order against the two migrations.
4. **`## Risks and escalation`**, above `## Working notes`. Nine numbers are cited and none is
   defined: R1 (lines 619, 825, 1949), R3 (1949, 5279), R9 (816), R10 (831, 832), R12 (1371), R16
   (1143), R17 (544), R21 (5231), and R22 (1095). Each has to resolve to the risk that its citing
   line means.
5. **Premises P117 to P131.** The notes hold measurements for four of them: P122 at line 5325,
   P124 at 5331, P123 at 5336, and P117 at 5384. The citing lines of the others: P118 at 1356;
   P119 at 1408; P120 at 1436; P121 at 1471; P125 at 1083; P126 at 1074; P127 at 802; P128 at 803;
   P129 at 771; P130 at 772; P131 at 773. Read each citing line, establish the claim again with a
   command or a `file:line`, and write the row. Don't fill a row from what the citing line
   implies.
6. **A last pass**, as item 11 of delta 3's section 3 describes it.

## 4. How to read the file

Give every `Read` a `limit`. Read in full: lines 1 to 96; the Decisions from 260 to 1100, in
several reads; the conventions from 1101 to 1213; and the notes N57 and N58 from 6522 to 6764.
Read by need: the Premises, phases 1 to 4, and the steps of phase 5 that phase 6 mounts (2249 to
3100).

The plan cites code lines against `bab53de5`. `git rev-parse HEAD` printed `a0f5cc35` at
2026-10-05T16:11:02Z. Keep `bab53de5` as the revision.

## 5. Two changes to how to write

- **Write phase 6 in parts.** The third run ended 38 minutes after it started, with the design of
  phase 6 in a note and no step on disk. Write the first steps of phase 6 as soon as you can
  state them, and add the rest in further writes. A phase half on disk is worth more than a whole
  phase in your context.
- **Order:** the status block; phase 6; the deploy steps; the Risks; the premises; and then the
  last pass.

## 6. Limits

As delta 3's section 6: start nothing heavy at any hour, run no command at all against a
container between 20:55Z and 22:10Z, and leave the refused read refused (N44). If this run ends
early too, the file is the handover.
