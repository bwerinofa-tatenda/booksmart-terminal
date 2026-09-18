# Adversarial review: `tasks/platform-freeze-fix-plan-2026-09-18.md`

Leg F3, round 1. Subject commit `76730862` on `main`. Cite with `git show 76730862:<path>`.

```
STATUS: complete
LAST UPDATED: complete. H1-H17, R1-R11, verdict, open questions and what-I-verified are all
      on disk. Targets (a), (b), (c) settled; (d) settled for active_contract and the tier
      cascade, with the consumer enumeration left as open question 4.
TOOLS: Bash ALIVE (D484 three-part probe: side-effect file `bashprobe-f3-9x4k.txt` read back
       by CONTENT = `probe-f3-9x4k-2026-09-18`, plus `git rev-parse HEAD` returning
       `767308624c03286e794793a866a1331937467648`, an impossible-empty stdout). PowerShell
       ALIVE (same two checks) and is what every measurement below was run from.
LEGS: opus (this leg): blind review WRITTEN, in full, in this file. codex: NOT RUN - the Codex council leg was retired
      2026-09-12 and the caller instructed a SINGLE leg. This is therefore a SINGLE-LEG review,
      not a council, and the verdict says so.
CONFIRMED: H1 H2 H3 H4 H5 H6 H7 H8 H9 H10 H11 H12 H13 H14 H15 H16 H17
      (2 blockers H1 H9, 13 majors, 2 minors H16 H17)
REFUTED SO FAR: R1 (docker logs survives a PowerShell pipe), R2 (the es/nq images are the same
      build as booksmart-booksmart), R3 (C4's FIND indentation does account for C2),
      R4 (C5 step 6's grep does match), R5 (DP9's GC exclusion is right), R6 (one
      ActiveInstrumentInfo construction site), R7 (C1/C3 helpers and imports all exist),
      R8 (no genuinely broken FIND is hiding behind H4)
OUTSTANDING: nothing this leg can settle read-only. Four items are in '## Open questions':
      Cline's line-ending behaviour, the deadline roll's unverified candidate, the metric
      collector's fail-open, and the ESU6/NQU6 consumer enumeration.
```

## Verdict

**FIX-FIRST.** Single leg, no council. Full statement at the end of this file.

---

## Findings

Severity: **blocker** = must change before an implementer or an operator touches this.
**major** = must change, but does not by itself break the run. **minor** = should change.

---

### H1 [blocker] The GC dates the plan hands the operator come from a calendar that is one month earlier than COMEX, and three shipped behaviours ride on it. The claim is also in no `## Premises` row.

**Where.** Plan `:205-211` (W5), `:891` (A3 Record), `:1628` (`GC_DEADLINE_DAY`), `:2204` (C5 step
7), `:3022` (escalation). Six occurrences of `2026-10-23` in the plan; **zero rows in
`## Premises`** (`:468-550`) carry it.

**Evidence, measured this session** from PowerShell against HEAD `76730862`, driving the shipped
`GCContractCalendar`/`EquityIndexContractCalendar` directly:

```
sym    expiry       first_notice anchor       roll_start(-5bd)  next
GCM6   2026-05-27   2026-04-30   2026-04-30   2026-04-23        GCQ6
GCQ6   2026-07-29   2026-06-30   2026-06-30   2026-06-23        GCV6
GCV6   2026-09-28   2026-08-31   2026-08-31   2026-08-24        GCZ6
GCZ6   2026-11-25   2026-10-30   2026-10-30   2026-10-23        GCG7
ESU6   2026-09-18   2026-09-18   2026-09-18   2026-09-11        ESZ6
ESZ6   2026-12-18   2026-12-18   2026-12-18   2026-12-11        ESH7
```

So the plan's arithmetic is **exactly right against the code**: GCZ6 roll_start is 2026-10-23. That
is not the finding. The finding is what those numbers mean.

`src/booksmart/core/contract_calendar.py`, `GCContractCalendar.calculate_expiry` docstring: *"GC
Last Trade Date = 3rd-to-last business day of month PRIOR to contract month"*; `calculate_first_notice`:
*"last business day of month two months prior to contract month"*. COMEX gold is the opposite by one
month on both: termination of trading is the third-last business day **of the delivery month**
(GCZ6 -> 2026-12-29) and first notice is the last business day of the month **immediately preceding**
it (GCZ6 -> 2026-11-30). The shipped calendar is a **roll-style** calendar, one month early by
construction, and a sibling task file written the same day already says so:
`tasks/options-bugs-2026-09-18.md:507` - *"The repo calendar's dates (GCV6 2026-09-28, GCZ6
2026-11-25) are about a month earlier than the exchange's real last trading day, so they are
roll-style dates, and the rule's behaviour hangs on them."*

**Why it is a blocker rather than a footnote.** The plan does not merely quote the number, it builds
three live things on `expiry_date` for GC:

1. **B6 ships `contract.days_to_expiry` `lt 5` as a CRITICAL page** (plan `:1360-1553`, DP7 at
   `:591`). On GC that fires around **2026-11-20**, on a GCZ6 with five more weeks of trading, and
   it pages the `monitoring_critical` topic. DP8 (`:595-598`) argues, correctly, that a CRITICAL
   which cries wolf "would train the operator to ignore the topic that deliverable 7 depends on".
   This is that exact failure, shipped by deliverable 7 itself.
2. **C4's `_has_expired` is `served.expiry_date < today`** (plan `:2096-2102`). On GC that is true
   from **2026-11-26**, while GCZ6 is still the liquid front month. It arms the "tolerate an
   unusable fetch and roll anyway" branch on a **live** contract, which is the premature roll the
   gate exists to prevent (`roll_gate.py:7-12`, D9).
3. **C5 step 7 and A3's Record line hand `2026-10-23` to the operator as GC's fuse** with no
   qualifier. An operator who acts on it removes GC's pin about five weeks before the real roll.

**One claim, one label, one evidence** is also breached: W5 is labelled `(measured)` and its
measurement is of the code. That the code agrees with the exchange is a *separate* claim, it is the
load-bearing one, and it is absent. By this repo's own rule (`AGENTS.md`, "Plan first"), a
load-bearing claim absent from the table is a blocker.

**The change I would make.**
- Add two `## Premises` rows: *"`GCZ6`'s roll window opens 2026-10-23 under the shipped calendar"* |
  **measured** | the probe above | 2026-09-19; and *"the shipped GC calendar's `expiry_date` and
  `first_notice_date` are one month earlier than COMEX's, by construction"* | **mechanism** |
  `contract_calendar.py` GC docstrings + `tasks/options-bugs-2026-09-18.md:507` | 2026-09-19.
- In B6, anchor the GC arm of `contract.days_to_expiry` on `first_notice_date` rather than
  `expiry_date`, or scope the CRITICAL to calendars that already carry
  `ROLLS_ON_CALENDAR_DEADLINE = True` (that flag is precisely "this calendar's dates are the
  exchange's"), and give GC its own rule with its own threshold. Either way say in the plan which
  date the number means.
- In C4, gate `_has_expired` on the same flag rather than on raw `expiry_date`, or state in the
  plan that GC's `expiry_date` is a month early and that the branch is therefore not safe to arm on
  GC until the calendar is corrected.
- In A3 Record and C5 step 7, write `2026-10-23 (the repo calendar's roll window; the exchange's
  GCZ6 first notice is 2026-11-30)`. Correcting the GC calendar is out of this plan's scope and
  should stay out - what has to change is that the plan stops presenting a repo date as an exchange
  date.

---

### H2 [major] The one command phase A comes down to drops both `-f` files, contradicting the plan's own W8 and the brief that asked for it.

**Where.** Plan `:845` (A3 Apply) and `:2177` (C5 step 5), both:

```powershell
docker compose --env-file .env.prod -p booksmart up -d --force-recreate --no-deps booksmart-es booksmart-nq
```

**Evidence, measured.** The running stack's own label names two files - the plan measured it itself
at W8 `:255` (`com.docker.compose.project.config_files` = `<repo>\docker-compose.yml,<repo>\deploy\docker-compose.caddy.yml`)
and I re-read it from `docker inspect ... | ConvertFrom-Json`. The house form is
`scripts/deploy.ps1:16`, `$ComposeFiles = @("-f","docker-compose.yml","-f","deploy/docker-compose.caddy.yml")`,
splatted onto every native compose call, with `:13` saying "BOTH -f files". And the project models
differ:

```
docker compose --env-file .env.prod -p booksmart config --services
  -> booksmart, booksmart-es, booksmart-nq, nats, rithmic-bridge, timescaledb, watchdog   (7, no caddy)
```

`caddy` is defined only in `deploy/docker-compose.caddy.yml` (read whole, 61 lines), so under the
plan's invocation `booksmart-caddy-1` is an **orphan**.

**What it does and does not break.** It does **not** change the rendered config of the two services
being recreated: the overlay touches only `booksmart` (`WS_HOST: "0.0.0.0"`), `nats`
(`ports: !reset []`), `timescaledb` (`ports: !reset []`) and defines `caddy`. I checked; there is no
`docker-compose.override.y*ml` either. So this is not a functional break of phase A, and I am not
claiming it is. What it does:
- compose prints an orphan warning naming `booksmart-caddy-1`, and the natural reflex to that
  warning is `--remove-orphans`, which destroys the public TLS edge - an explicit anti-goal of this
  plan;
- the two recreated containers come back carrying `config_files` = one file, so the next session
  that derives the house form from a container label (which is exactly what W8 did, and what
  `AGENTS.md`'s deploy canvass tells you to do) gets a different, wrong answer;
- it publishes a command shape for reuse. Reused whole-stack it reverts `ports: !reset []` on nats
  and timescaledb, which D323 records as a **deliberate production security boundary**, and drops
  `WS_HOST: 0.0.0.0` from `booksmart`.

The F2 brief in `tasks/platform-freeze-2026-09-18.md` asked in terms for *"the exact recreate
command, using the same compose files the running stack names in
`com.docker.compose.project.config_files`"*. The plan measured the label and then did not use it.

**The change I would make.** Both at `:845` and `:2177`:

```powershell
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml --env-file .env.prod -p booksmart `
  up -d --force-recreate --no-deps booksmart-es booksmart-nq
```

and add one sentence: the two `-f` files are the ones the running containers name, the overlay
changes nothing for `booksmart-es`/`booksmart-nq`, and it is passed so that compose's project model
still contains `caddy` and the recreated containers keep the correct `config_files` label.

---

### H3 [major] Deliverable 9 (C3+C4) cannot execute on any product as this plan ships it, and the OPEN blocker written to settle it probes a symbol whose path never reaches the code.

**Evidence, arithmetic over the plan's own patches.** After C2, `run` is:

```
if self._deadline_reached(calendar, confirmed_symbol, today):   # plan :1827
    source = CONTRACT_SOURCE_DEADLINE
else:
    ... confirmed fetch ... -> this is where C4's _has_expired lives (plan :2081)
```

`_deadline_reached` is `today >= calendar.roll_start(served)` when `ROLLS_ON_CALENDAR_DEADLINE`
(plan `:1903-1920`). `roll_start(c)` is `_subtract_business_days(c.first_notice_date, roll_days)`
(plan B2 `:1018`), and for the equity calendar `first_notice_date == expiry_date`
(`EquityIndexContractCalendar.calculate_first_notice`, and measured above: ESU6 `2026-09-18` /
`2026-09-18`). So for ES and NQ, `roll_start <= expiry` always, hence

> `expiry < today`  =>  `roll_start < today`  =>  `_deadline_reached` is True  =>  the `else`
> branch is never entered.

`_has_expired` therefore returns False on **every reachable call** for ES and NQ. For GC,
`ROLLS_ON_CALENDAR_DEADLINE` is False so the `else` branch is the only branch - but GC carries
`RITHMIC_CONTRACT_OVERRIDE: "GCZ6:COMEX"` (`docker-compose.yml:26`) and `RollGate.run` returns None
at `roll_gate.py:134-135` before any of this. So on the stack as this plan leaves it, C4's branch is
reachable on no product.

**Why that matters, rather than being a harmless belt-and-braces.** OPEN blocker 1 (plan `:554-563`)
is written as the premise under deliverable 9 and says it is settled by probing **`ESU6`**:
`--symbol ESU6 --exchange CME --kind daily`, *"If it answers 7, ... deliverable 9 is required. If it
answers 0 with bars, deliverable 9 is a defence rather than a fix and may be dropped."* Neither
answer can settle anything, because ES never reaches the code the probe is about. The probe that
would settle it is on a **GC** symbol, and it only matters once GC's pin is removed - which the plan
puts out of scope at C5 step 7.

This is not an argument for deleting C3/C4. The scenario is real for GC and the test is a good one.
It is an argument that the plan is wrong about **who** deliverable 9 is for, which changes the
blocker, the probe, and the order the work should ship in.

**The change I would make.** Rewrite the deliverable-9 framing as "this is the **GC** path, and it
is dormant until GC's pin comes off"; move OPEN blocker 1's probe to `GCQ6`/`GCV6` (a month the
plant has genuinely retired) and say it blocks the GC pin removal rather than phase C; and add one
line to C4 noting that for ES and NQ the branch is unreachable because `_deadline_reached`
dominates it, so nobody later reads its absence from an ES trace as a defect.

---

### H4 [major] The anchor instrument counts a block's OWN later REPLACE as evidence that an earlier step inserted it, so a FIND that exists nowhere can print clean. C4's second FIND is exactly that shape.

**Where.** `tasks/platform-freeze-find-count.py:71-74`:

```python
    if n != 1:
        inserted = sum(1 for b in bodies if b is not body and body in b)
        note = f"  <== {inserted} earlier plan block(s) contain it"
        bad += not (n == 0 and inserted >= 1)
```

`bodies` (`:47`) is **every** fence body in the document, in document order, with no filter on
position. So a FIND block scoring 0 at HEAD is accepted as "an earlier step inserted it" when the
only block containing it is its own step's REPLACE, further down the file. The printed word
"earlier" is wrong, and the module docstring (`:11-14`) states the intended rule as "must appear in
AT LEAST one earlier fenced block", so the code does not implement what the file says it does.

**It is live, not theoretical.** C4's second FIND (plan `:2086-2091`) is
`    def _deadline_reached(self, calendar, confirmed_symbol: str, today: date) -> bool:`, and the
plan's own prose says it scores "0 at HEAD against 2 earlier plan blocks - C2's REPLACE inserted it
and **this step's own REPLACE re-states it**". `inserted >= 1` is satisfied by the second of those
alone. If C2 were reordered, renumbered, or its REPLACE text edited, C4's FIND would match nothing
that will ever exist in the file and the instrument would still print `not_resolved=0`. I re-ran it
at HEAD and it does print `rows=43, not_resolved=0, exit 0`, reproducing the plan's pasted table
(line numbers shift +3 against the copy taken at `fcd7286c`; counts identical).

**The change I would make.** One line, and it restores the check the docstring describes:

```python
        earlier = [b for ln, _, b in fences if ln < line_no]
        inserted = sum(1 for b in earlier if body in b)
```

and keep the rest. Re-run and confirm `not_resolved=0` still holds; if it does not, the block that
trips it is a genuine find.

---

### H5 [major] Removing GC's pin after 2026-10-30 puts gold on GCG7, not GCZ6, and C5 step 7 says the opposite.

**Where.** Plan `:2203-2208`: *"GC is still pinned ... the only thing that can move gold off `GCZ6`
is the volume gate, and the volume gate cannot run while the `GCZ6:COMEX` override stands."*

**Evidence, measured.** `_resolve_sync` (`active_instrument.py:526-550`) is override -> confirmed ->
bridge_push -> env -> calendar. The plan's own Premises row (`:482`) records that
`public.active_contract` has rows for ES and NQ and **none for GC**; I re-ran it:

```
 root_symbol | instrument |  source   |         confirmed_at
-------------+------------+-----------+-------------------------------
 ES          | ESU6:CME   | resolved  | 2026-08-19 01:25:09.708044+00
 NQ          | NQU6:CME   | resolved  | 2026-08-19 01:25:09.708043+00
(2 rows)
```

and the calendar tier:

```
front month by date (GC):
  2026-09-19 GCZ6   2026-10-23 GCZ6   2026-10-30 GCG7   2026-11-26 GCG7
```

So with the pin removed, GC has no tier-1b row to fall back on; tier 2 is observability-only since
D9 (`active_instrument.py:580-594`, the push changes nothing) and its cache is empty at boot anyway;
tier 4 is not set; tier 5 answers **GCG7 from 2026-10-30**. That is February 2027 gold, with a
COMEX-real GCZ6 still five weeks from first notice. It is the same shape as the incident
`docker-compose.yml:19-25` was written to prevent.

Note also the GC candidate chain: `get_next_contract(GCQ6)` is **GCV6**, an October contract that
has never traded (measured: `public.minute_bars` holds `GCM6`, `GCQ6`, `GCZ6` for GC and nothing
else). DP9's exclusion of GC from the calendar deadline is therefore **correct**, and for exactly
the reason it gives - I tried to refute it and could not.

**The change I would make.** Replace the "only the volume gate" sentence with the mechanism: GC has
no `public.active_contract` row, so removing the pin drops gold to the calendar tier, which answers
`GCZ6` until 2026-10-29 and `GCG7` from 2026-10-30. Add that the removal runbook must **write a
`public.active_contract` row for GC first** (the same shape as C5 step 4 does for ES and NQ), and
say that the pin cannot simply be deleted after 2026-10-30 without it.

---

### H6 [major] A3's "Before" checks omit the live bind mounts, which is the one ordering check on this repo that has already caused a production incident.

**Where.** Plan `:823-841` (A3 Before) and W8 `:241-264`, which is titled "Ordering checks for the
phase A recreate" and checks `.env.prod` staleness, the pin text, and the tree. Neither mentions
`config/` or `skills/`.

**Why.** `booksmart-es` mounts `./skills:/app/skills` and `./config:/app/config`
(`docker-compose.yml:146-149`; `booksmart-nq` the same). Both payloads are read once and cached, so
a recreate is the moment an edit made since the last process start takes effect. `AGENTS.md` records
the 2026-08-14 incident from exactly this: a `{{svi_gate}}` token the running image could not fill
(`ValueError: unresolved skill token(s)`) and a deleted `config/templates/es-default.yaml`
(`FileNotFoundError`), neither of which faulted the live processes and both of which would have
crash-looped the next start. A watchdog container runs here. On the two services this plan is
restoring, a crash loop converts a restore into a longer outage.

**Today's exposure is nil, and I measured it rather than assuming it**, which is why this is major
and not a blocker:

```
newest mtime under config/ and skills/ : 2026-09-05T23:37:23Z  config\profiles\es-draft.yaml
ES/NQ container Created                 : 2026-09-14T16:34:57Z
ES/NQ StartedAt                         : 2026-09-18T06:37:37Z
git status --porcelain -- config skills : (empty)
```

Every mount payload predates both the container create and the last process start, and nothing is
uncommitted. But A3 tells the operator to re-run check 1 *"because both sides move"*, and the same
is true of these, on a runbook that will be executed at an unknown later hour.

**The change I would make.** Add a fourth "Before" check:

```powershell
# 4. Nothing staged on the two live bind mounts: every payload older than the last process start.
(Get-ChildItem -Recurse -File config, skills | Sort-Object LastWriteTimeUtc -Descending |
  Select-Object -First 1).LastWriteTimeUtc.ToString('o')
docker inspect booksmart-booksmart-es-1 booksmart-booksmart-nq-1 --format '{{.Name}} {{.State.StartedAt}}'
git status --porcelain -- config skills
```

with the reading: if the newest payload is newer than `StartedAt`, or the porcelain is non-empty,
stop and read the diff against the **deployed image** before recreating.

---

### H7 [major] 29 of the 43 FIND blocks are written with LF while 16 of the 18 target files are CRLF on disk, and the plan's own instrument normalises both sides so it cannot see this.

**Evidence.** `git config core.autocrlf` is `true` on this host, so git stores LF and checks out
CRLF. Measured over every file the plan patches (byte scan from PowerShell): **pure CRLF** for
`tests/test_compose_rollout_flags.py`, `docker-compose.yml`, `tests/test_contract_calendar.py`,
`src/booksmart/core/contract_calendar.py`, `tests/test_active_instrument_routing.py`,
`src/booksmart/core/active_instrument.py`, `src/booksmart/main.py`, `tests/test_monitoring.py`,
`src/booksmart/monitoring/service.py`, `tests/test_roll_gate.py`,
`src/booksmart/websocket/server.py`, `frontend/src/services/ws/protocol.ts`,
`frontend/src/services/ws/ConnectionManager.ts`,
`frontend/src/services/ws/ConnectionManager.test.ts`, `frontend/src/services/ws/worker.ts` and
`frontend/src/main.tsx`; **pure LF** for only `src/booksmart/core/contract_state.py` and
`src/booksmart/core/roll_gate.py`.

I re-implemented the anchor check to score every FIND block twice: once against
`git show HEAD:<path>` normalised to `\n`, which is what the plan's instrument does, and once
against the **raw bytes on disk**, which is what an editor doing a literal match sees. Result:
**43 rows, of which 29 score 1 against the LF blob and 0 against the file on disk.** The 14 that
match on both sides are the single-line FIND blocks, which carry no embedded newline, plus the
seven in the two LF files.

The plan's instrument cannot report this by construction: `tasks/platform-freeze-find-count.py:27`
normalises the plan and `:61` normalises the blob, so both sides are LF and every block scores 1.
The pasted anchor check at plan `:3034` is green on a property it does not test.

**Why it matters here specifically.** The implementer is GLM 5.3 Flash through Cline, chosen
because it follows exact FIND/REPLACE text. Whether Cline's edit tool normalises line endings
before matching is untested, and the plan says nothing about it. If it does not, 29 of 43 blocks
come back "not found", and a weak model's next move after a failed exact match is to improvise the
edit, which is the failure the FIND/REPLACE discipline exists to prevent.

**What I am NOT claiming.** With `autocrlf=true` a whole-file line-ending flip is invisible to
`git diff`, so this cannot corrupt a commit or trip the pre-commit hooks. The exposure is confined
to the match failing and to the implementer's recovery from it.

**The change I would make.** One paragraph in `## Read this first` (plan `:94`): the working tree is
CRLF, every FIND block in this plan is written with LF, match on line content rather than on bytes,
and report "FIND not found" back rather than working around it. And add a `DISK` column to
`tasks/platform-freeze-find-count.py`, which is four lines and turns an untested property into a
measured one.

---

### H8 [major] Three of the stated expected test outcomes are wrong, on a plan that tells a weak implementer to expect exact counts.

**Evidence, all measured at `76730862`.** `tests/test_compose_rollout_flags.py` collects **15** tests
at HEAD and all 15 pass (`PYTHONPATH=src python -m pytest tests/test_compose_rollout_flags.py -q
--collect-only` ends `15 tests collected`). A1 adds two
`@pytest.mark.parametrize("service", PRODUCT_SERVICES)` functions over three services, so the file
holds **21** after A1. `git show HEAD:docker-compose.yml` carries exactly one
`RITHMIC_CONTRACT_OVERRIDE`, on `booksmart`; ES and NQ have none.

| step | plan says | actual | plan line |
|---|---|---|---|
| A1 red | `2 failed, 1 skipped, 8 passed` | **2 failed, 2 skipped, 17 passed** | `:732` |
| A2 green | `11 passed` | **21 passed** | `:802` |
| C1 red | `5 failed` | **4 failed, 1 passed** | `:1702` |

- **A1.** The pass count is hedged ("exact pass count may differ"); the skip count is not. The prose
  at `:736` reads "The one skip is `test_a_declared_pin_names_this_products_own_contract` for a
  service with no pin". Two services have no pin at HEAD, so there are two skips.
- **A2.** `11 passed` carries no hedge at all, and the sentence after it ("No skip remains") is
  correct, which makes the wrong number look measured rather than guessed.
- **C1.** `-k "calendar_deadline or its_own_roll_window"` selects 5: four parametrisations of
  `test_an_index_contract_inside_its_own_roll_window_rolls_with_no_volume` (2 roots x 2 days) plus
  `test_gold_does_not_roll_on_a_calendar_deadline`. The headline "Expected: 5 failed" contradicts
  the plan's own next sentence at `:1705`, which says the gold case "otherwise **passes**" once B2
  is in; B2 precedes C1 in the plan's own order. On the ordered path the answer is 4 failed,
  1 passed.

**Why it matters.** The plan is explicit that the implementer is weaker than the reviewing models
and follows text literally. An implementer told to expect `11 passed` and seeing `21 passed` has two
readings available, and the wrong one ("something is broken, I will fix it") edits a file nobody
asked it to touch. Same class as a false-clean gate: the number is the only thing between a correct
run and an improvised one.

**The change I would make.** Replace all three with the measured values, and put A1's and A2's in
the hedged form the rest of the plan already uses ("the two failures are what matters; the pass
count moves with the file"). For C1, delete "Expected: 5 failed" and write "Expected: **4 failed,
1 passed** on the ordered path, because B2 is already in. 5 failed means B2 was skipped."

---

### H9 [blocker] C4 degrades the crossover into "did the candidate print a lot at all", its control test is calibrated on the same one-month-early calendar as H1, and C3 writes a roll onto GCV6 down as the expected answer.

This is the only finding in this review that can put a live product on the wrong contract.

**Evidence, three parts.**

1. **What C4 leaves the gate deciding on.** After C4 (`:2076-2083`) an unusable confirmed fetch on
   an expired contract sets `confirmed_volume = {}`. `crossover_confirmed`
   (`roll_gate.py:83-88`) then evaluates
   `all(candidate.get(d, 0) > confirmed.get(d, 0) for d in settled[-sessions:])` over
   `settled = sorted(d for d in set(confirmed) | set(candidate) if d < today)`. With `confirmed`
   empty the union is the candidate's own dates and every comparison is `candidate > 0`;
   `DEFAULT_CONFIRM_SESSIONS` is 2 (`roll_gate.py:36`). So the decision reduces to **"the candidate
   produced a non-zero daily bar on each of the last two settled days"**. No volume floor, no
   comparison against any other month, no check that the candidate is a month this product has ever
   served.

2. **The control cannot catch the real hazard, because it shares H1's calendar.**
   `test_an_unusable_fetch_on_a_live_contract_still_stands_down` (plan `:2019-2049`) asserts
   `served.expiry_date >= day` as its premise, and `_has_expired` (`:2096-2102`) is
   `served.expiry_date < today`. Both read the same `GCContractCalendar` that H1 shows is one month
   earlier than COMEX: **repo `GCZ6.expiry_date` is 2026-11-25 while real GCZ6 trades to
   2026-12-29.** From 2026-11-26 onward `_has_expired("GCZ6")` is True while GCZ6 is the liquid
   month carrying the position. `_daily_volume` returns None on any status outside
   `{"complete", "empty"}` (`roll_gate.py:57`, `:225`), which includes a transient plant error and
   not only a deleted contract. One such error inside that window is sufficient to roll gold onto
   GCG7 a month early, and the control test passes throughout, because it is asking the same wrong
   calendar. A test whose premise and whose subject read the same defective source cannot bound it.

3. **C3 writes the unsafe answer down as the expected one.** `:2015` asserts
   `rolled == f"{candidate}:COMEX"` where `candidate = get_next_contract(GCQ6)`, and `:2059` names
   the value: `assert None == 'GCV6:COMEX'`. That is a roll onto the October gold month that
   `docker-compose.yml:19-25` refuses in as many words ("NOT GCV6: October is a minor month"), that
   has never traded on this tape (measured: `public.minute_bars` holds GCM6, GCQ6, GCZ6 and nothing
   else for GC), and that DP9 excludes GC from the deadline path precisely to avoid. The fixture
   gives the candidate 200 lots a day, which any listed month prints.

**Reachability, stated plainly, because it is what sets the severity.** As shipped the branch is
dead on every product, for the reasons in H3: ES and NQ never reach it because `_deadline_reached`
dominates the `else`, and GC never reaches it because `run` returns at `roll_gate.py:134-135` on the
override, which C5 step 3 removes for ES and NQ only while step 7 explicitly keeps GC's. So nothing
fires on the day this ships. It fires on the day GC's pin comes off, which C5 step 7 hands forward
as "a separate decision on a separate day with its own runbook" - and that runbook will be written
by a session reading these tests as the ratified behaviour. I grade it blocker on that ground: the
defect is not that it runs, it is that the plan installs a green test asserting it is correct, and
green tests outlive plans. It is also the same day H5 fires, so the two compound.

**The change I would make**, and the first is sufficient on its own:

- Gate the tolerance on a candidate the product can actually trade rather than on any successor.
  Cheapest form: when `confirmed_volume` is forced to `{}`, require the candidate to equal
  `calendar.get_front_month(today).symbol`. On ES and NQ that is already true; on GC it refuses
  GCV6, which is the whole point.
- Or add an absolute floor to the degraded branch only (`candidate.get(d, 0) >= ROLL_MIN_DAILY_VOLUME`),
  set from the measured GC tape rather than guessed. This trades against D2's "strictly greater, no
  magic numbers" and should be argued in the plan rather than slipped in.
- Either way rewrite C3's assertion so the expected answer is a month the product can trade, and say
  in the test docstring why GCV6 is not one. A test asserting `GCV6:COMEX` is a change detector for
  a bug.
- And fix H1 first. While the GC calendar is a month early, `_has_expired` is wrong by a month on
  the one product whose pin removal makes this path live.

---

### H10 [major] C2 adds a second roll-writing source and does not update the one place that reads the source to decide whether a row's stamp is a roll epoch, so every calendar-deadline roll loses its marker at the next restart.

**Where.** `src/booksmart/core/contract_state.py:212-222` at HEAD:

```python
        # The row's stamp is a roll epoch only when a crossover wrote it. Every
        # other source is boot deciding where to START, and their confirmed_at
        # is the moment the seed ran, so passing it on would put D13's marker on
        # a fresh deploy at a time nothing happened -- a line the trader cannot
        # tell from a real roll.
        provider.prime_initial_instrument(
            instrument,
            confirmed_at=(
                row.confirmed_at if row.source == CONTRACT_SOURCE_CROSSOVER else None
            ),
        )
```

C2 adds `CONTRACT_SOURCE_DEADLINE = "calendar_deadline"` (plan `:1722-1730`) and makes the gate
write it in two places: `provider.commit_roll(new_instrument, source=source)` (`:1856`) and
`await self._store.save(provider.root_symbol, new_instrument, source=source)` (`:1874-1876`). The
test at `:220` is not touched by any step in the plan.

**Why it is wrong.** The condition's own stated rationale is *"every other source is boot deciding
where to START"*. A calendar-deadline roll is not boot deciding where to start; it is the roll, and
the plan's own comment on the new constant says so: *"Also the roll gate"* (`:1727`). So on the
first process start after a deadline roll, `row.source` is `calendar_deadline`, the ternary yields
`None`, and `provider.confirmed_at` is lost. That value is not internal: `websocket/hello.py:57-71`
sends it to every connecting dashboard as `int(confirmed_at.timestamp())`, which is D13's roll
marker. A deadline roll is exactly the mechanism phase C ships for ES and NQ, so this is the normal
path and not an edge.

**What does NOT break.** In-process behaviour is fine (`active_instrument.py:479` stamps
`_confirmed_at` at `commit_roll`), and C5 step 4's hand-written row, which also carries
`source='calendar_deadline'`, is correctly excluded, because that stamp really is an operator edit
rather than a roll. So the fix has to keep that case out.

**The change I would make.** One line, in C2, beside the source constant:

```python
            confirmed_at=(
                row.confirmed_at
                if row.source in (CONTRACT_SOURCE_CROSSOVER, CONTRACT_SOURCE_DEADLINE)
                else None
            ),
```

and one red arm in `tests/test_contract_state.py` beside the existing
`CONTRACT_SOURCE_CROSSOVER` case at `:315`. If the C5-step-4 row must stay excluded, then give the
runbook a different source string rather than teaching the seed to guess.

---

### H11 [major] B4 hands the implementer a command measured at 37.2 s, which Cline kills at 30.0 s, and it is there to prove something a one-second grep settles.

**Where.** Plan `:1232`, inside B4's Verify block. B4 is an implementer step: A3 and C5 are the two
that carry "nothing below is run by the implementer", and B4 does not.

**Evidence, measured this session from PowerShell at HEAD:**

```
PYTHONPATH=src python -m pytest tests -q -k "instrument or calendar or contract"
  -> 679 passed, 7577 deselected, 2 warnings in 32.00s
  -> ELAPSED_MS=37181
```

`AGENTS.md` records Cline's limit as a hard 30,000 ms with no CLI flag to raise it
(`bashTimeoutMs`, settable only by an SDK embedder), and the failure text as
`Command failed: Command timed out after 30000ms`. This is the only command in the plan that
exceeds it. I timed the other three multi-file ones for the comparison, and they are not close:

```
tests/test_monitoring.py tests/test_active_instrument_routing.py        ->  9.0 s (134 passed)
tests/test_roll_gate.py tests/test_contract_calendar.py                 ->  2.7 s (61 passed)
the CONTRACT's five-file check                                          ->  9.9 s (210 passed)
```

**Why it matters rather than being a slow command.** The implementer sees a failed verification on
a step whose code is correct. The one recorded observation of GLM under this timeout has it
reporting the timeout rather than reporting a pass, which is the safe direction, but that is one
observation and the plan is written for a model that follows text literally. The plausible recovery
is to undo the B4 edit.

**And it is buying nothing.** The stated purpose is *"because `ActiveInstrumentInfo` is constructed
in more than one place if anybody has added one, prove it is not"*. It is not:
`ActiveInstrumentInfo(` has exactly one construction site in `src/`
(`active_instrument.py:666-674`). Replace the command with the check that actually answers the
question:

```
git grep -n "ActiveInstrumentInfo(" -- src
```

Expected: one hit, at `src/booksmart/core/active_instrument.py`. Any second hit must be given the
same expression.

---

### H12 [major] Nothing in phase B asserts that the CRITICAL page actually fires. The test that is supposed to pin it asserts the shape of `_THRESHOLDS`, which is a change detector for the table rather than a test of the alert.

**Where.** B5's four tests (plan `:1259-1331`). Their asserts are: two metric keys are present in
the registry flush; `rule["op"] == "lt"`, `rule["severity"] == "CRITICAL"`, `rule["value"] == 5`,
`rule["cooldown"] == 21600`; `points["contract.push_disagreement"] == 1.0`; and
`bot.broadcast_monitoring.assert_not_called()`.

**What is missing.** There is no arm anywhere in the plan that puts `contract.days_to_expiry` at 4,
runs `_evaluate_thresholds`, and asserts that a CRITICAL reached the bot. Deliverable 7 is "a
CRITICAL threshold rule on the first", the whole of DF2 is that expiry becomes loud, and the seam a
user observes is a message arriving in the monitoring topic. The plan tests the negative arm (the
cooldown suppresses a refire) and never the positive one. This repo has the rule written down twice:
*mutate at the seam the user observes*, and *the positive control can BE the defect, because
mutation never touches the good-input arm*.

**Why the rule-shape test does not cover it.** `test_a_contract_about_to_expire_pages_at_critical`
reads `monitoring_service._THRESHOLDS`, finds the dict, and asserts its literal fields. It passes
whether or not `_evaluate_thresholds` reads that table, whether or not `_collect_contract_metric`
publishes the key it is joined on, and whether or not the bot is wired. It fails on any
behaviour-preserving refactor of the rules table, for example moving the rules to a dataclass or a
YAML file. That is Google's change-detector shape and D497 rates it negative value: it can never
disagree with the code it was copied from. The mutation table for B6 does not rescue it either;
none of its rows mutate the firing path.

**The change I would make.** Add one arm to B5, and it is four lines:

```python
    @pytest.mark.asyncio
    async def test_a_contract_four_days_from_expiry_reaches_the_bot(self):
        svc, bot, _ = self._make_service()
        now = datetime(2026, 9, 18, 12, 0, tzinfo=timezone.utc)
        await svc._evaluate_thresholds({"contract.days_to_expiry": 4.0}, now)
        # sustained-violation window, same shape as the existing bridge tests
        await svc._evaluate_thresholds({"contract.days_to_expiry": 4.0}, now + timedelta(seconds=121))
        bot.broadcast_monitoring.assert_called()
```

and keep the shape assertions only for `value == 5` and `cooldown == 21600`, which are the two
numbers the operator is being asked to approve. Then B6's mutation table gets the row that matters:
delete the `contract.days_to_expiry` rule and this new test must fail.

---

### H13 [major] `contract.push_disagreement` cannot leave 0.0 on any product while a pin is set, which is all three products for the whole of phases A and B, and once it can it latches and never clears.

**Where.** `src/booksmart/core/active_instrument.py:600-618` at HEAD:

```python
        if self._override:
            logger.info(
                "active_instrument.push_ignored_override: %s/%s %s->%s "
                "(override=%s)", symbol, exchange, old, new, self._override,
            )
            return

        new_instrument = f"{new}:{exchange}"
        if self._last_instrument is not None and self._last_instrument != new_instrument:
            ...
            return
```

B6 sets `self.last_push_disagreement` inside the second branch (plan `:1396`). The first branch
returns before it.

**Arm 1: unreachable while pinned.** GC has carried `RITHMIC_CONTRACT_OVERRIDE: "GCZ6:COMEX"` since
2026-08-03 (`docker-compose.yml:26`), and phase A adds pins to ES and NQ. So from the moment phase A
lands until C5 removes two of the three pins, `_override` is truthy on **every** product and the
disagreement branch is unreachable on all of them. `contract.push_disagreement` is a gauge that can
only read 0.0, and its WARNING rule (`op eq 1`) can never fire. DF2 asked for
`push_disagrees_with_confirmed` to be promoted from a log line to something visible; what ships is
visible and structurally silent.

**Arm 2: it latches.** Nothing in the plan or in the file ever resets `last_push_disagreement` to
`None`. The agreement path (`:620`, `push_observed`) does not clear it, and neither does
`commit_roll`. So after C5 arms the gate on ES and NQ, the first disagreement sets the gauge to 1.0
permanently, and the WARNING re-fires every six hours for the life of the process even after the
gate has rolled and the bridge agrees again. That is the "cries wolf" failure DP8 (`:595-598`)
argues against for the CRITICAL, applied to the WARNING.

**Why the B5 test does not see either arm.** It constructs `ActiveInstrumentProvider(roll_days=5)`
with no override and calls `_on_feed_front_month_change` directly, so it enters the branch
production cannot reach; and it asserts a single flush, so a latch reads the same as a live value.
This is the "verify that something exists rather than that it is correct" trap.

**The change I would make**, and the first is the one that makes the deliverable real:

- Record the disagreement in the override branch too. A pinned product whose bridge is pushing a
  different month is precisely the state that preceded this outage, and it is the state all three
  products are in today. One line, plus a second arm in the B5 test constructing the provider
  **with** an override.
- Clear it on agreement: set `self.last_push_disagreement = None` on the `push_observed` path, and
  add the arm that pins it (disagree, then agree, then assert the gauge is 0.0). Without this the
  WARNING is a one-way latch.
- If the intent really is "only unpinned products report this", say so in DP-something and drop the
  metric from the phase B deliverable list, because as written it reports on nothing that exists.

---

### H14 [major] The CONTRACT's checks that decide done run five test files. Eight other test files exercise symbols the plan changes, and no check in the plan runs them.

**Where.** Plan `:75`, the first "check that decides done":

```
PYTHONPATH=src python -m pytest tests/test_compose_rollout_flags.py tests/test_contract_calendar.py tests/test_active_instrument_routing.py tests/test_monitoring.py tests/test_roll_gate.py -q
```

**Evidence.** A grep of `tests/` for the symbols the plan's steps change
(`days_until_roll`, `ActiveInstrumentInfo`, `_evaluate_thresholds`, `CONTRACT_SOURCE*`, the boot
line's `Active instrument:`) returns 102 occurrences across 11 files. Three are in the check list.
The other eight are not:

| file | hits | what the plan does to it |
|---|---|---|
| `tests/integration/test_monitoring_thresholds.py` | 27 | B6 rewrites `_evaluate_thresholds`'s cooldown line; this file is the regression suite for that function (15 tests, all driving it directly) |
| `tests/test_contract_state.py` | 16 | C2 edits `contract_state.py`; see H10 |
| `tests/test_tape_persistence_guard.py` | 7 | reads the same provider surface B4 changes |
| `tests/test_monitoring_db_threshold.py` | 2 | `_evaluate_thresholds` |
| `tests/integration/test_monitoring_feed_staleness.py` | 2 | `_evaluate_thresholds` |
| `tests/integration/test_wp8_boot_smoke.py` | 1 | B4 rewrites the boot line |
| `tests/integration/test_monitoring_bridge_heartbeat_age.py` | 1 | `_evaluate_thresholds` |
| `tests/integration/test_monitoring_bridge_feed_age.py` | 1 | `_evaluate_thresholds` |

None of the per-step Verify commands reaches them either: B6's is
`tests/test_monitoring.py tests/test_active_instrument_routing.py` (`:1534`), and C2's is
`tests/test_roll_gate.py tests/test_contract_calendar.py` (`:1930`). The only whole-suite run in the
plan is C5 step 0, which is operator work inside phase C, and the CONTRACT says every phase ships
independently, so phase B can ship with `_evaluate_thresholds` rewritten and its 15-test regression
suite never run.

I do not claim any of them breaks; a `rule.get("cooldown", _COOLDOWN_SECONDS)` default preserves
them and I read the file. The finding is that nothing in the plan would tell you if it did, on the
one function phase B rewrites in place.

**The change I would make.** Add `PYTHONPATH=src python -m pytest tests -q` to the checks that
decide done, which is this repo's own gate under "Verify before done", and note beside it that it
belongs to the dispatching session rather than to an implementer command, exactly as C5 step 0
already does. Add `tests/integration/test_monitoring_thresholds.py` to B6's Verify line: it runs in
under two seconds and it is the file most likely to catch a cooldown regression.

---

### H15 [major] D8 step 4's count command sums the two patterns into one number, so the single check that validates D2's declared survivor cannot be read.

**Where.** Plan `:2913-2918`:

```powershell
docker compose -p booksmart logs --since 45m booksmart |
  Select-String "ws.client_disconnected|WebSocket client connected" |
  Measure-Object |
  Select-Object -ExpandProperty Count
```

`Select-String` with an alternation emits one `MatchInfo` per matching line regardless of which
alternative matched, and `Measure-Object` then returns a single total. The step's own next paragraph
(`:2930-2933`) says what it needs: *"connects and disconnects must now come out within one of each
other"*. That is two numbers, and this command returns their sum.

**Why it matters more than a typo.** The plan states at `:2428` that D2's important mutant, the
`_log_disconnect` call sitting under the `except` instead of in the `finally`, is invisible to every
unit test, and nominates this count as its verification. So this command is the only evidence that
the phase D fix works, on a plan that correctly refuses to claim a kill it cannot demonstrate.

**The change I would make.** One command, and it also drops the unescaped `.`:

```powershell
docker compose -p booksmart logs --since 45m booksmart |
  Select-String "ws\.client_disconnected|WebSocket client connected" |
  ForEach-Object { if ($_ -match 'ws\.client_disconnected') { 'disconnect' } else { 'connect' } } |
  Group-Object | Select-Object Name, Count
```

Add one sentence too: login-only clients (`server.py:589-602`) return before the instrumented block,
so they appear on neither side of this count and cannot explain a gap.

---

### H16 [minor] The deadline roll advances exactly one contract per cron run, so a product several contracts stale takes several days to catch up, and the plan does not say so.

After C2 the candidate is `get_next_contract(contract_for_symbol(confirmed))` (`roll_gate.py:148-158`,
unchanged), which is one step. A product whose confirmed row has been stale across more than one
expiry rolls one contract per run and serves a dead contract until it catches up. It is not a
correctness defect and it does not double-roll (after the first roll, `_deadline_reached` on the new
contract is False until its own window opens, which I checked against the measured ESZ6 roll_start of
2026-12-11). It is a property an operator reading "the calendar is a deadline the gate cannot miss"
would not expect, and it is one sentence in DP-whichever-owns-the-deadline.

---

### H17 [minor] Six implementer-facing frontend commands use `&&`, which PowerShell 5.1 rejects with a parser error.

Plan `:2520`, `:2631`, `:2632`, `:2720`, `:2808`, `:2809`, all of the form
`cd frontend && npx vitest run ...` or `cd frontend && npx tsc -b`. `AGENTS.md` records that
pipeline chain operators `&&` and `||` are not available in Windows PowerShell 5.1 and cause a
parser error. Whether this bites depends on which shell Cline starts, which is untested and which
the plan does not name, so I grade it minor rather than major. The fix is free and works in either
shell:

```
cd frontend
npx vitest run src/services/ws
```

The repo's own Commands section uses the `&&` form, so this is consistent with the house style
rather than a novel error; it is only the implementer's shell that makes it a risk.

---

## Refuted (tried and could not stand them up)

- **R1. "`docker compose logs | Select-String` in PowerShell loses the half written to stderr."**
  `AGENTS.md` warns about this for Postgres. Measured on `booksmart-es`: raw `--tail 3` returns 3
  lines and the same command piped through `Select-String "."` returns `matched=3`. The plan's A3
  (`:856`) and C5 (`:2187`) log checks are fine as written.
- **R2. "The Premises row measured only the `booksmart-booksmart` image, so the es/nq images are
  unbounded."** `docker images` shows `booksmart-booksmart`, `-es`, `-nq` and `-watchdog` all at
  `af81482a`, all created `2026-09-14 18:34:44 +0200` (= `16:34:44Z`), i.e. one build. The premise
  extends to the two services being recreated.
- **R3. "C4's first FIND is written at HEAD indentation and will not match after C2 deepens it."**
  It is written at 12 spaces (plan `:2068-2071`), matching the post-C2 `else:` block, and the step
  says so. Correct as written.
- **R4. "C5 step 6's `Select-String 'active_instrument|days_to_expiry|roll_gate'` cannot match the
  boot line, which is `Active instrument: ...` (`main.py:2481`)."** True of that one alternative -
  space, not underscore - but B4 puts `days_to_expiry=` on the same line, which the second
  alternative matches, and `active_instrument.*` matches the roll/seed lines. Not a defect.
- **R5. "DP9's exclusion of GC from the calendar deadline is over-cautious."** It is not.
  `get_next_contract(GCQ6)` returns `GCV6`, and the GC tape has never carried an October contract
  (measured: `GCM6`, `GCQ6`, `GCZ6` only). The exclusion is right and its stated evidence is right.
- **R6. "B4 adds a field to `ActiveInstrumentInfo` and some other construction site will break."**
  `ActiveInstrumentInfo(` is constructed in exactly one place in `src/`
  (`active_instrument.py:666-674`), and the field is added with a default. Nothing else to update.
- **R7. "C1 and C3 use helpers and imports that `tests/test_roll_gate.py` does not have, and neither
  step adds an import block the way B1 and B5 do."** Every helper exists at HEAD: `TODAY` `:28`,
  `D1` `:29`, `D2` `:30`, `_FakeFetcher` `:229`, `_PerSymbolStatusFetcher` `:249`, `_FakeStore`
  `:301`, `_primed` `:309`, `_now` `:315`. And `:21` is
  `from datetime import date, datetime, timedelta, timezone`, so C1's `_at()` (`timezone.utc`) and
  C3's `_two_settled_before` (`timedelta`) both resolve. No import edit is needed and its absence is
  correct.
- **R8. "H4's instrument defect is masking a genuinely broken FIND."** It is not, today. I re-scored
  every block under the strict rule (only fences *earlier in the document* may explain a zero):
  43 rows, `unresolved_strict=0`. All three zero-scoring blocks (C3 `:1957`, C4 `:2067`, C4 `:2089`)
  are genuinely contained in a strictly earlier block. H4 stands as a latent false-clean in the
  instrument, not as a masked defect in this plan.
- **R9. "D2's `connected_at` can be unbound when the `finally` runs, so every abnormal connect path
  raises `UnboundLocalError` and masks the real exception."** It cannot. D2 assigns it at
  `server.py:612`, and the `try` whose `finally` reads it starts at `:642`. Every path that reaches
  `:642` passes through `:612`, and the login-only path returns at `:602` long before either.
- **R10. "A client that closes during the HELLO/replay burst never reaches the `finally`, so D2
  misses exactly the population phase D is measuring."** It does reach it. Every connect-phase await
  between `:612` and `:642` swallows its own failure: `_send_hello_on_connect` at `:1140-1143`,
  `_send_holidays_on_connect` at `:1245`, `_send_latest_brief_on_connect` at `:1272`,
  `_send_options_status_on_connect` at `:1670`, `_send_uoa_status_on_connect` at `:1692+`,
  `_await_first_subscribe` catches `ConnectionClosed` at `:1014`, and `_replay_buffer` queues rather
  than sends. D2's placement is sound.
- **R11. "C2 adds a source string that `active_contract.source` will reject, and C5 step 4 writes it
  in raw SQL."** No constraint exists. `core/models.py:719` is `source = Column(Text, nullable=False)`
  and `alembic/versions/0036_active_contract_state.py:49` is `source TEXT NOT NULL`. The plan's
  "no migration" claim at `:1732-1734` is correct as written.

---

## Verdict

**FIX-FIRST. Single-leg review, not a council.** The Codex leg was retired on 2026-09-12 and the
caller instructed one leg, so this is one strong model at max effort with no cross-model check. Read
the findings with that in mind: a second leg is the thing that has historically caught what one leg
does not, and it did not run.

**Cull: 28 raw findings -> 17 verified, 11 refuted.** 2 blockers, 13 majors, 2 minors.

**Phase A can ship separately and should.** ES and NQ are dark now, and phase A's defects are two
edits to a runbook, H2 (the recreate command drops both `-f` files) and H6 (the Before checks omit
the `config/` and `skills/` ordering check). Neither touches the code path, I measured that today's
exposure on H6 is nil, and the diagnosis phase A rests on is correct. Fix those two lines and run it.

**Phases B and C must not ship as written.** H1 and H9 are the blockers, and they are the same root
fact reaching two places: the shipped GC calendar is a month earlier than COMEX, `expiry_date` is
what B6's CRITICAL and C4's `_has_expired` both read, and C4's degraded crossover reduces to "did
the candidate print a lot at all" with its only control calibrated on that same calendar. H10, H12
and H13 are each the difference between an instrument that works and one that reports a constant.

**The CONTRACT block is not yet frozen** (`**FROZEN:** YYYY-MM-DD`, a placeholder), and the plan says
the operator dates it before the first implementation commit. Several findings change the CONTRACT
itself: deliverable 9's framing (H3), the checks that decide done (H14), and the phase B deliverable
that cannot fire (H13). Those edits have to land **before** the date goes in, because
`scripts/contract_freeze.py` refuses a commit that changes the block's words afterwards and the only
way out is a `Dnnn` amendment.

**What the plan gets right, stated because it is most of it.** The diagnosis is correct and I tried
to break it: the five-tier resolution, the persisted row outranking the calendar, the gate disabled
on both products, and D9's observability-only push together explain the freeze with nothing left
over. The refutation of leg F1's premise is right (target (c)). DP9's exclusion of GC from the
calendar deadline is right and I could not refute it (R5). The `## Premises` discipline is real, the
declared survivors in the mutation tables are honest rather than padded, and D2's declared survivor
is correctly identified as unkillable by unit test. The anchor instrument exists at all, which is
more than most plans here carry.

---

## Open questions

Neither confirmed nor refuted. Not mixed into the findings above.

1. **Does Cline's edit tool normalise line endings before matching a FIND block?** H7 turns on it.
   Settling it needs a throwaway dispatch against a CRLF file, which is outside a read-only review.
2. **The deadline roll commits without checking that the candidate trades at all.** That is the
   ruled design (DF3, "calendar as deadline, volume as optimiser") and C1's test asserts it in as
   many words. So it is not a finding. What is unresolved is what happens if the bridge cannot
   subscribe to the new contract: the gate has committed, `active_contract` has the new row, and
   nothing in phases B or C notices a product producing no bars on a contract with 90 days to run.
   `contract.days_to_expiry` will read healthy throughout, which is the exact failure mode phase B
   exists to close, one contract later.
3. **Is `_collect_contract_metric`'s `except Exception: return` the right disposition?** It publishes
   no gauge at all on failure, so the CRITICAL cannot fire and nothing reports that the check itself
   went dark. A sentinel value or a `contract.metric_failed` gauge would be loud; the plan's choice
   is quiet. This is a design call rather than a defect and I did not grade it.
4. **Target (d) is not finished.** I settled `public.active_contract`, the tier cascade and the
   claim that nothing is contaminated (every per-instrument table is keyed by instrument). I did not
   enumerate every consumer still keyed on ESU6/NQU6 by reading them: the history reseed, the volume
   profile, key levels, the heatmap and the options underlying commands. The plan's claim that the
   cost is warm-up rather than contamination is consistent with everything I did read, and it is not
   independently verified here.

---

## What I verified

Every measurement below was run from PowerShell or from `python` under `PYTHONPATH=src`, against
`76730862`, on 2026-09-19. Nothing was committed, recreated, restarted or deployed, and no source,
test, config or compose file was edited.

| what | how | result |
|---|---|---|
| tool health | D484 three-part probe, both shells | Bash and PowerShell both alive; content read back, `git rev-parse HEAD` non-empty |
| the GC and ES calendars | drove the shipped classes directly | the plan's arithmetic reproduces exactly; the calendar is a month early vs COMEX (H1) |
| `public.active_contract` | `psql` via `docker compose exec -T` | ES -> ESU6:CME, NQ -> NQU6:CME, no GC row |
| the GC tape's contract set | `psql` on `public.minute_bars` | GCM6, GCQ6, GCZ6 only. No GCV6 ever (R5, H9) |
| the compose project model | `docker compose ... config --services` | 7 services, no caddy under the plan's invocation (H2) |
| the running stack's compose files | `docker inspect` labels | two `-f` files (H2) |
| image identity | `docker images` | booksmart, -es, -nq, -watchdog all `af81482a`, one build (R2) |
| the live bind mounts | newest mtime under `config/`+`skills/` vs `StartedAt` | nothing staged today (H6) |
| all 43 FIND blocks | the plan's instrument, re-run | `rows=43, not_resolved=0, exit 0` |
| all 43 FIND blocks again | my own checker, strict-earlier rule plus a disk-bytes column | `unresolved_strict=0` (R8), 29 of 43 fail on disk bytes (H7) |
| line endings of all 18 target files | byte scan | 16 pure CRLF, 2 pure LF (H7) |
| `tests/test_compose_rollout_flags.py` | `pytest --collect-only`, then the run | 15 collected, 15 passed (H8) |
| B4's verify command | timed | 37,181 ms wall, 32.00 s pytest, 679 passed (H11) |
| B6's, C2's and the CONTRACT's check commands | timed | 9.0 s, 2.7 s, 9.9 s. All well inside 30 s |
| tests exercising the symbols each step changes | grep over `tests/` | 102 hits, 11 files, 8 of them run by no check in the plan (H14) |
| `active_contract.source` constraints | `models.py:719`, migration 0036 | `Text`/`TEXT NOT NULL`, no CHECK (R11) |
| the WS handler's control flow | read `server.py:582-660`, `:987-1020`, `:1136-1280` | D2's `finally` is reachable and `connected_at` always bound (R9, R10) |
| `ActiveInstrumentInfo` construction sites | grep over `src/` | exactly one, `active_instrument.py:666-674` (R6, H11) |
| `tests/test_roll_gate.py` helpers and imports | read `:1-35`, grep | all present, `timezone`/`timedelta` imported at `:21` (R7) |
| `docker compose logs` through a PowerShell pipe | `--tail 3` raw vs piped | 3 lines both ways (R1) |

**What I could not check.** I did not run `npx tsc -b` or `npx vitest`, because both write into the
shared `frontend/` tree (`tsc -b` writes `.tsbuildinfo`) and the brief forbids touching it, so every
claim about phase D's frontend steps is from reading. I did not dispatch anything to Cline, so H7's
central question is analytic (see open question 1). I did not run the whole suite; the timings above
are the file-scoped commands the plan itself names. And no second council leg ran, so nothing here
has been checked by a different model.
