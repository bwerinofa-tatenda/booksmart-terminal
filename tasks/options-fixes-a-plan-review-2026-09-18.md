# Plan review: `tasks/options-fixes-a-2026-09-18.md` (package A, options page)

```
STATUS: complete
LAST UPDATED: all six brief axes covered. 19 raw findings -> 12 verified (8 blocker, 3 major,
  1 minor), 7 refuted. Item 1 could NOT be settled from this system; see Q1.
VERDICT: FIX-FIRST. Eight blockers.
TOOLS: Bash ALIVE and PowerShell ALIVE, D484 three-part probe at 2026-09-18 on this leg.
  (1) side-effect: Bash wrote `bashprobe-gate18-k4m9x7.txt`, PowerShell read its CONTENT back
      as `probe-gate18-k4m9x7`, a token minted this turn (existence alone was not the check).
  (2) impossible-empty stdout: `wc -l AGENTS.md` -> 1054 and `git rev-parse HEAD` ->
      8e1ef47e08e58d7bb1311172f4eb4ac5e8dc802f, both non-empty.
  (3) re-probe after any empty return: held for the whole leg; no empty return occurred.
  `docker compose exec -T timescaledb psql` works; used for SELECT-only reads.
  WebFetch to cmegroup.com TIMED OUT twice at 60 s, so no external authority was reachable.
  `Edit` is DISABLED for this session, so this report was rewritten whole on every append.
REVIEW SHAPE: SINGLE LEG, Opus at max effort, D252 shape. No Codex leg and no Fable leg exists
  for this gate and none was dispatched; this is explicitly NOT a two-model council, and every
  finding below comes from one model. Stated here because a single-leg gate must never read as
  a council that ran.
LEGS: opus: complete. codex: not applicable (no second leg commissioned by the caller).
CONFIRMED: blocker F1 F2 F3 F5 F6 F9 F10 F11; major F4 F7 F12; minor F8.
REFUTED: R1 R2 R3 R4 R5 R6 R7.
SCRATCH PROBES (read-only, session scratchpad, all re-runnable):
  cal_probe.py  - GC cycle option-expiry vs futures LTD, and the gap dates
  rule_check.py - the proposed rule over all 12 anchor assertions
  mutants.py    - each S2 mutation row applied over all 12 assertions
  finds2.py     - every FIND block in the plan counted against every target file at HEAD
```

## Scope

Adversarial review of the PLAN at `tasks/options-fixes-a-2026-09-18.md`, at commit `8e1ef47e`,
before any code exists. Findings only; nothing outside this file was written. Brief:
`tasks/options-bugs-2026-09-18.md` `## BRIEF (leg 3, plan review, read-only)`.

Severity: **blocker** = must change before implementation. **major** = the plan ships a claim or a
decision that is not supported and a reader would act on it. **minor** = worth fixing, does not
gate.

**What is good, said once so the findings are not read as a verdict on the whole plan.** The
diagnosis is right and the evidence for it is strong: the eleven `"underlying": "GCX6"` commands in
`tasks/options-bugs-2026-09-18-evidence-0639z.log` are exactly what a payload-seeded anchor
produces, and `nats_options_feed.py:284-290` is the line that does it. The A1 fix removes the
payload dependency, which is the correct fix. S12's red test really is red on this host, for the
stated reason, with the exact expected string (verified below). A2's `dict(all_hedging)` really
does close the `json.dumps` cycle, and the Premises row at `:513` about the wire being
non-circular either way is honest and correct. The step decomposition, the red-before-green
ordering and the 30 s command budget are all right. The blockers below are concentrated in two
places: the evidence for the anchor RULE, and the mechanical accuracy of the find/replace and
mutation instructions.

---

## Findings

### F1 [blocker] `tasks/options-fixes-a-2026-09-18.md:982-983` and `:1142` — the plan writes a measurably FALSE statement into production source

The S2a REPLACE block puts this on the new `GCOptionSymbology.settlement_contract`:

> Last trading day and not first notice: OGQ6 terminates 2026-07-28 and GCQ6 trades until
> 2026-07-29, while its first notice was 2026-06-30.

and S2d repeats it in a test docstring (`:1142`: "NOTICE (2026-06-30) and GCQ6 trades until
2026-07-29. Last trading day is the right seed and this is the case that separates them.").

**Measured refutation**, from this system's own tape:

```
psql -c "select timestamp::date d, count(*) bars, sum(volume) vol, sum(num_trades) trades,
         min(source) src from public.minute_bars where instrument='GCQ6'
         and timestamp >= '2026-07-24' group by 1 order by 1;"

 2026-07-28 | 1377 | 77450 | 64946 | history
 2026-07-29 | 1248 | 22752 | 15586 | history     <- the plan's claimed last trading day
 2026-07-30 |  556 |  4153 |  2884 | history
 2026-07-31 |   45 |   193 |   146 | history
 2026-08-02 |    1 |     2 |     2 | live
 2026-08-03 |   51 |   124 |    91 | history
```

GCQ6 traded on four sessions after the date the plan calls its last trading day. The series ends
08-03 because **this system** rolled its own subscription to GCZ6 on 08-02 (`minute_bars` holds
GCZ6 from 2026-08-02), so 08-03 is a lower bound on GCQ6's life, not the contract's end.

**Why it is wrong rather than imprecise.** The sentence is the *why* offered for choosing
`expiry_date` over `first_notice_date`, so it is exactly the load-bearing kind of comment the
comment ruling says to keep, and it is false. The repo's own docstring says what the number is
(`src/booksmart/core/contract_calendar.py:519`): "GC Last Trade Date = 3rd-to-last business day of
month **PRIOR** to contract month". A date in the month before the delivery month is a roll-style
date.

Sharpened by the ES/NQ side: `EquityIndexContractCalendar.calculate_expiry`
(`contract_calendar.py:657-680`) really is the exchange last trade date, the third Friday of the
contract month. So `FuturesContract.expiry_date` means the true LTD for ES/NQ and a roll-style date
for GC, and the plan's new rule reads that field as if the name were reliable for both.

**Fix.** Delete both date sentences, or restate them as what is true and checkable: `expiry_date`
on `GCContractCalendar` lands exactly one business day after the same month's OG termination by
construction, and it is not the exchange's last trading day.

---

### F2 [blocker] `tasks/options-fixes-a-2026-09-18.md:492` — the Premises row for the anchor rule merges two claims, labels the unmeasured one `measured`, and the load-bearing claim has no row at all

> | The prescribed strictly-after cycle rule returns the right contract on all 16 measured cases,
> including all six assertions already in `tests/options/test_rithmic_feed.py:560-620` | measured |
> scratchpad `rule_sim2.py` -> `ALL MATCH: True` over the 16-case table above | 2026-09-18 |

1. **Two claims, one label.** What was measured is *the rule reproduces the healthy cases and the
   six existing test assertions*. What the row asserts is *the rule returns the right contract on
   all 16 cases*. The second is an inference over cases where no ground truth exists.
2. **Three of the 16 have no ground truth by construction.** The plan's own rows at `:485` and
   `:487` establish that GC open interest exists for expiries 09-15..09-24 and nothing after, and
   that seven days of `public.options_trades` contain no `V6`-lettered weekly root and no `OGX6`.
   The 2026-09-25 chain, the 09-28..10-02 block and `OGX6` are precisely the chains with zero
   prints and zero OI. `rule_sim2.py` cannot measure them; it can only confirm the rule agrees
   with itself.
3. **The load-bearing claim is absent.** *`GCV6` is the correct settlement contract for the weekly
   expiring 2026-09-25* has no row, no label and no evidence. It is the one case where the plan's
   rule departs from the rule it replaces (F3), and the one case the brief flagged as unsettled.
   A load-bearing claim absent from the table is a blocker.

Secondary: the evidence cites `scratchpad rule_sim2.py`, not in the tree, so the row is not
re-runnable. Every other A1 row cites a `psql` command with output or a `file:line`.

**Fix.** Split into (a) "reproduces the six assertions at `test_rithmic_feed.py:560-620` and the
four healthy live cases" — **measured**, with a re-runnable command; (b) "returns GCV6 for the
2026-09-25 weekly" — **not measured and it matters**, with the refuting observation named (Q1);
(c) "returns GCZ6 for the 09-28..10-02 block and for OGX6" — **mechanism**, since both candidate
rules agree there and `GCX6` naming no contract refutes today's answer independently (`:491`).

---

### F3 [blocker] `tasks/options-fixes-a-2026-09-18.md:192-197` — the rule's boundary is an artefact of `calculate_expiry`, and the 16-case validation has ZERO power to discriminate the rule it adopts from the rule it replaces

**Mechanism.** For GC the two calendar functions are one business day apart by construction:
`calculate_expiry(M)` is the 3rd-to-last business day of month M-1
(`contract_calendar.py:516-545`); `calculate_option_expiry(M)` is the 4th-to-last of that same
month, walking back one business day off a Friday or a pre-holiday (`:547-587`). So the plan's
rule — "first cycle contract whose `expiry_date` is **strictly after** the option's expiry" — is
the rule it replaces — "first monthly OG expiry **on or after** the weekly's own expiry", the CME
listing rule stated at `nats_options_feed.py:269-274` — **plus a one-to-two business day grace
window**. They can only disagree strictly inside that window.

**Measured** (`cal_probe.py`). Over GC cycle months in 2025, 2026 and 2027 the set of dates
strictly between `calculate_option_expiry` and `expiry_date` is **empty for every month except
GCV6 2026** (09-25, 09-26, 09-27), plus GCJ7 and GCZ7 in 2027. Both rules over every date the
plan's table covers:

```
2026-07-29  plan=GCV6   docstring_cycle=GCV6     (G5WN6, healthy: agree)
2026-09-18  plan=GCV6   docstring_cycle=GCV6     (healthy: agree)
2026-09-23  plan=GCV6   docstring_cycle=GCV6
2026-09-24  plan=GCV6   docstring_cycle=GCV6     (OGV6, healthy: agree)
2026-09-25  plan=GCV6   docstring_cycle=GCZ6     <-- the ONLY disagreement
2026-09-28  plan=GCZ6   docstring_cycle=GCZ6
2026-09-29  plan=GCZ6   docstring_cycle=GCZ6
2026-09-30  plan=GCZ6   docstring_cycle=GCZ6
2026-10-01  plan=GCZ6   docstring_cycle=GCZ6
2026-10-02  plan=GCZ6   docstring_cycle=GCZ6
2026-10-27  plan=GCZ6   docstring_cycle=GCZ6     (OGX6)
```

**Consequence.** `ALL MATCH: True` is true of *both* candidate rules on every case the plan
tested, so it carries no information about the choice the plan locked. The plan presents the rule
as confirmed ("locked", `:190`; "Reproduces every healthy case measured", `:195`) on evidence that
cannot distinguish it from the alternative.

The repo's own `calculate_option_expiry` docstring already warns against the substitution
(`contract_calendar.py:554-557`): the futures rule "is **one business day wrong as a substitute**".
The plan adopts exactly that substitute as its boundary, and the one business day decides
2026-09-25.

**Fix.** Either (a) implement the documented rule directly, walking `calculate_option_expiry` (F4)
— same code, same payload-free property, keeps the semantics the docstring and
`candidate_monthly_contracts` already assume; or (b) keep the `expiry_date` rule and record the
09-25 answer as a deliberate, unevidenced choice with a removal trigger, a Premises row labelled
*not measured and it matters*, and one line in the code saying the boundary is a roll-style date.

---

### F4 [major] `tasks/options-fixes-a-2026-09-18.md:194` — the plan's stated requirement is "never read the discovery payload", which the rule it replaces already satisfies; the semantic change was not required

The justification is that the new rule is "Calendar-derived, so it never reads the discovery
payload and never depends on which monthlies came back" (`:194`). That is the correct requirement
and the whole of the bug.

But the documented rule is **already** computable with no payload: the monthly OG termination is
`GCContractCalendar.calculate_option_expiry` (`contract_calendar.py:547`), and
`GCOptionSymbology.candidate_monthly_contracts` (`products/base.py:273-305`) already walks the
calendar calling exactly that function to decide which monthlies to ask the bridge for. So "stop
reading `_expiry_by_root`" and "keep the documented semantics" are not in tension.

The plan conflates changing the *input source* (required, and the fix) with changing the rule's
*meaning* (not required, unevidenced per F3), and argues only for the first. A reader cannot tell
the second one happened.

**Fix.** State the two changes separately and argue the second on its own merits, or drop it.

---

### F5 [blocker] `tasks/options-fixes-a-2026-09-18.md:1160` — the one character the design bolds is left unpinned, and the killing case is already in the plan's own evidence

> | `contract.expiry_date > target` to `>=` | none directly; instead use the next row |

`>` versus `>=` is the whole of "**strictly after**", bolded at `:193` and restated in the
docstring at `:978-979`. The plan ships it with no test.

**Measured** (`mutants.py`): `>=` applied over every anchor assertion the file will hold after S2
— six existing and six new — kills **nothing**, exactly as the plan says.

But it is not an equivalent mutant, and the killing case is **already in the plan's own 16-case
table as a measured healthy observation**: `G5WN6` expiring 2026-07-29, which `:196` lists among
the cases the rule "reproduces". 2026-07-29 is precisely `GCQ6.expiry_date`, the only kind of date
the two operators can disagree on:

```
rule('>')  2026-07-29 -> GCV6     <- matches the measured healthy case
rule('>=') 2026-07-29 -> GCQ6     <- contradicts it
```

The plan measured the discriminating case, cited it as evidence, and omitted it from the tests.
"Use the next row" does not cover it: row 2 mutates a different expression, and killing mutation B
is not evidence about guard A.

**Fix, one line.** Add `("G5WN6", datetime(2026, 7, 29, tzinfo=timezone.utc), "GCV6")` to the case
list in `test_underlying_for_root_serial_monthly_anchors_to_a_cycle_month` and name it in row 1.
The arm sits on the boundary, which is the only place a boundary can be pinned.

---

### F6 [blocker] `tasks/options-fixes-a-2026-09-18.md:1163` — mutation row 4 claims a kill that cannot happen; the mutant is EQUIVALENT for GC by construction

> | `year, month = target.year, target.month` to `target.year, target.month + 1` |
> `..._monthly_uses_settlement_contract` at expiry 2026-07-28 (skips August, answers GCV6) |

**Measured** (same probe): the mutant kills **nothing**, and at 2026-07-28 it answers `GCQ6`, not
`GCV6`. The parenthetical is wrong about the mechanism too — month+1 for a July target starts at
August, which the unmutated loop reaches anyway.

**Mechanism, and why no test can ever kill it.** `calculate_expiry(M)` returns a date in month
**M-1**. So for any target T inside a cycle month M, `get_contract(M).expiry_date < T` always, and
the loop's first iteration can never match. The starting month is dead code for GC, and
`settlement_contract` is added to `GCOptionSymbology` only, so no other calendar exercises it.

**Why blocker.** The implementer is told to "apply, confirm the named test fails, revert". They
will apply it, the named test will pass, and the plan gives no branch for that. A surviving mutant
is a prompt, not a pass, so the implementer is left with a decision the plan does not authorise:
stall, or record a kill that did not happen.

**Fix.** Delete the row, or replace it with the real finding: the loop's first iteration is
unreachable for GC — one line of comment, no test.

---

### F7 [major] `tasks/options-fixes-a-2026-09-18.md:1164` — mutation row 5 names the one test that does NOT fail

> | in `_underlying_for_root`, `_GC_SYMBOLOGY` to `self._calendar.get_front_month(expiry.date())` |
> `..._weekly_past_monthly_boundary` |

**Measured** (same probe). Killed by four tests; the named one is not among them:

```
KILLS: monthly_uses_settlement_contract        @ 2026-07-28  want GCQ6 got GCV6
       weekly_back_half_of_monthly_window      @ 2026-07-02  want GCQ6 got GCV6
       serial_monthly_anchors_to_a_cycle_month @ 2026-09-24  want GCV6 got GCZ6
       weekly_ignores_the_discovered_monthlies @ 2026-09-18  want GCV6 got GCZ6
SURVIVES: weekly_past_monthly_boundary         @ 2026-08-07  want GCV6 got GCV6
```

`get_front_month(2026-08-07)` is GCV6 because GCV6's first notice is 2026-08-31, which is the
expected value, so the named test passes under the mutant. Same consequence as F6.

**Fix.** Name `test_underlying_for_root_weekly_back_half_of_monthly_window` (`:588`) or
`..._monthly_uses_settlement_contract` (`:560`); both docstrings already say the front-month
calendar would answer GCV6 here.

Rows 2 and 3 were checked by the same probe and are **correct**. Cull on this five-row table:
three wrong.

---

### F8 [minor] one of the four surviving anchor tests keeps a docstring describing behaviour S2 deletes

S2c deletes three behaviours: the `len(root) == 4` letter slice (`nats_options_feed.py:282-283`),
the `_expiry_by_root` lookup (`:284-290`) and the `get_front_month` fallback (`:291`). **Measured**
(`rule_check.py`): all six existing assertions still pass under the new rule, so nothing fails and
nothing catches a stale docstring.

S2d handles three of the four: it renames `..._weekly_falls_back_to_front_month` to
`..._weekly_with_no_discovered_monthlies` (`:1094-1102`) and rewrites the docstrings of
`..._weekly` (`:1105-1123`) and `..._weekly_back_half_of_monthly_window` (`:1125-1144`). Good
work; this is most of the problem already solved.

What survives is `test_underlying_for_root_monthly_uses_settlement_contract` (`:560`), whose
docstring says "A 4-char monthly root maps to its **embedded** settlement contract. OGQ6 exercises
into GCQ6 — date-independent." After S2 the root's letter is never read and the answer is not
date-independent; abolishing exactly that reading is D-A1.1. S2 already touches this file, so
rewriting one docstring costs nothing.

---

### F9 [blocker] `tasks/options-fixes-a-2026-09-18.md:1233-1246` — S4a gives a FIND that matches FOUR places, no REPLACE block, and a conditional instruction

The step reads, in full:

> **S4a.** Initialise the field next to the other discovery counters. FIND:
> ```python
>         self._last_matched_count
> ```
> and read the surrounding `__init__` line (it is at `:159`); insert directly after that line:
> ```python
>         self._missing_roots: list[str] = []
> ```
> If the exact line reads `self._last_matched_count: int | None = None`, the replacement is that
> line followed by the new one. Keep the existing annotation untouched.

**Measured** (`finds2.py`, every FIND block in the plan counted against every target file at HEAD):
this block matches **4 times** in `src/booksmart/options/feeds/nats_options_feed.py`. It is the
only non-unique FIND in the plan; the other 30 blocks resolve to exactly one site.

Three separate decisions land on the implementer in one step: which of four matches, what the
REPLACE text is (none is given), and a conditional whose condition they must evaluate. The
implementer is GLM 5.3 Flash working from a find/replace brief, and the plan's own brief shape
requires "the exact text to find and its replacement". The answer is knowable and fixed: `:159` is
`        self._last_matched_count: int | None = None`.

**Fix.** Replace the step with a byte-exact unique FIND/REPLACE pair on that line plus one
neighbour for uniqueness, and delete the conditional.

---

### F10 [blocker] `tasks/options-fixes-a-2026-09-18.md:1620-1634` — S8a's FIND does not exist at HEAD, and the plan tells the implementer to improvise instead of fixing it

The FIND block is indented four spaces throughout, as if the map were inside a class. The real
text is at **module level, indentation 0** (`src/booksmart/websocket/serializers.py:599-606`):

```
599: # Backend: VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM | SKEW_SHIFT
600: # Frontend: BLOCK | SPIKE | UNUSUAL_RATIO | ACCUMULATION
601: _UOA_SIGNAL_TYPE_MAP: dict[str, str] = {
602:     "VOLUME_SPIKE": "SPIKE",
...
```

**Measured** (`finds2.py`): **0 hits** across every target file. Nothing before S8 touches
`serializers.py`, so the FIND has to match at HEAD and does not.

The plan notices the risk and hedges rather than fixing it: "REPLACE (note the leading indentation
of the real file; match whatever is there and change only the two comment lines and the one
value)". That is the plan telling the implementer its own FIND is wrong and asking them to
reconstruct the edit. It is the clearest instance of the brief's "flag any step leaving the
implementer a decision", and the fix is to dedent the block by four.

---

### F11 [blocker] `tasks/options-fixes-a-2026-09-18.md:1944-1950` — S12's `finally` restore does not restore; it poisons the worker's timezone irreversibly, and the plan's own verify command cannot see it

The new test is:

```ts
const tz = process.env.TZ;
try {
  process.env.TZ = 'America/New_York';
  expect(fmtTs(1_789_000_000)).toBe('02:26:40');
} finally {
  process.env.TZ = tz;
}
```

**Measured** on this host, node v25.4.0, from `frontend/`:

```
before: TZ = undefined   -> 02:26:40  Africa/Harare
inside:                  -> 20:26:40
after : TZ = "undefined" -> 00:26:40  Etc/Unknown       <- the finally block
after delete process.env.TZ: -> 00:26:40  Etc/Unknown   <- delete does NOT recover it either
```

`process.env.TZ` is genuinely undefined here (`vitest.config.ts` sets only `VITE_USE_MOCK`, and
`src/test/setup.ts` sets no TZ), so `process.env.TZ = tz` assigns the **string `"undefined"`**,
V8 resolves that to `Etc/Unknown`, and the process falls to UTC. Deleting the variable afterwards
does not bring the host zone back, so the damage is not reversible inside the process.

Two consequences, and the second is why it is a blocker rather than a tidy-up:

1. Every later date formatting in that worker sees `Etc/Unknown` instead of the host zone.
   `frontend/src/features/chart/markerCardContent.test.ts` is the other test file using the
   locale date APIs. (I did not measure vitest's pool isolation, so whether it actually crosses
   files on this config is an open question — Q2 — but the in-process corruption is measured.)
2. **The plan's own verification command cannot detect it.** S12 verifies with
   `npx vitest run src/products/format.test.ts`, a single file, which is exactly the run in which
   order-dependent pollution is invisible.

**Fix, measured to work.** Capture a real zone name rather than a possibly-undefined env var:

```ts
const tz = Intl.DateTimeFormat().resolvedOptions().timeZone;   // always a real IANA name
...
finally { process.env.TZ = tz; }
```

Verified round-trip: `Africa/Harare -> 02:26:40`, `America/New_York -> 20:26:40`, restored
`Africa/Harare -> 02:26:40`. Note `vi.stubEnv` + `vi.unstubAllEnvs()` does **not** fix this, because
unstubbing an originally-undefined var deletes it, and the measurement above shows deletion does
not recover the zone.

---

### F12 [major] `tasks/options-fixes-a-2026-09-18.md:501` — a Premises row reasons about a field name the plan never creates

The row:

> | **NOT resetting `_missing_monthly_roots` on disconnect** is safe because `current_options_status`
> returns on `not self._connected` before it could be read | mechanism |
> `src/booksmart/options/feeds/nats_options_feed.py:508-509` | 2026-09-18 |

S4a declares `self._missing_roots` (`:1242`) and S4b assigns `self._missing_roots` (`:1263`,
`:1264`, `:1270`). `_missing_monthly_roots` appears nowhere in the steps. The *reasoning* in the
row is correct — `:508-509` is indeed the early return — but it is a not-doing-work claim, which
this project holds to a fix's evidence bar, and it is attached to an identifier that will not
exist. A reviewer grepping for it finds nothing and cannot tell whether the row is stale or the
step is missing.

**Fix.** Rename the row to `_missing_roots`. While there, consider whether `_missing_roots` is the
right name at all: S4b computes it from `_candidate_option_contracts()`, which returns monthly
roots only, so `_missing_monthly_roots` is the more accurate name and the row is arguably what is
right.

---

## Refuted

Findings and hypotheses I formed and then killed against the code, the tape or a probe. Kept per
the no-deletion rule; the cull is part of the deliverable.

### R1 — REFUTED: "ask the bridge's discovery payload what Rithmic says the underlying is"

Route (i) of the brief's suggested measurement for item 1. Two independent reasons it cannot work:

1. The `underlying` field on each discovered instrument is the **bridge's own** string slice, not
   Rithmic reference data: `services/rithmic-bridge/src/Rithmic/SubscriptionManager.cs:767` is
   `var underlying = "GC" + root[2..];`, and its docstring at `:734-741` says the field is
   "correct for 4-char monthly OG roots only and meaningless for 5-char weekly roots" and that
   "the Python side derives the real template-105 subscription underlying itself and never reads
   it".
2. Rithmic supplies no such field.
   `services/rithmic-bridge/src/Proto/response_search_symbols.proto` carries only `template_id`,
   `user_msg`, `rq_handler_rp_code`, `rp_code`, `symbol`, `exchange`, `symbol_name`,
   `product_code`, `instrument_type` and `expiration_date`.

So every `underlying` string in the pipeline, including all eleven `GCX6` values in this morning's
evidence log, is this system's own answer echoed back.

### R2 — REFUTED: "find a past month with the same window and read the tape"

Route (iii). No such month exists in the ingested history. The two rules can only disagree
strictly between a month's `calculate_option_expiry` and its `expiry_date` (F3), and that gap is
**empty for every GC cycle month in 2025-2027 except GCV6 2026**; it exists at all only because
the OG termination walked back off Friday 2026-09-25 onto Thursday 09-24 while the roll-style
futures date is Monday 09-28. The nearest tape candidate, `G5WN6` expiring 2026-07-29, sits exactly
ON `GCQ6.expiry_date`, where **strictly** after makes both rules answer GCV6. (It does discriminate
`>` from `>=`, which is F5.) `public.minute_bars` holds only GCM6, GCQ6 and GCZ6, from 2026-03-04.

### R3 — REFUTED (my own hypothesis): "the two rules also disagree across 09-28..10-02"

I expected the plan's rule to pull the whole 09-28..10-02 block onto GCV6, making this a
blast-radius argument about ten chains. `cal_probe.py` shows they agree on all of them. The dispute
is exactly one chain.

### R4 — REFUTED (my own finding, killed before write-up): "S1c's red test dies with a TypeError"

I had this as a blocker. S1c calls `self._FakeNats(expiration=exp, symbol="OGU6 C2650")` and
`_FakeNats.__init__` at `tests/options/test_rithmic_feed.py:967` takes only `expiration`, with the
published symbol hardcoded at `:987`. But **S1a adds the parameter first** (`:782-789` adds
`symbol: str = "OGQ6 C2650"`, `:802` replaces the literal with `self.symbol`), inside the same
commit and ahead of S1c. The default keeps every other `_FakeNats` caller byte-identical.

### R5 — REFUTED: "`EquityIndexOptionSymbology` contradicts premise `:493`"

`products/base.py:443-462` anchors ES/NQ on `get_front_month`, which `:493` rules out for GC
because "it rolls at first notice, a month before last trade date". That reasoning is GC-specific
and correct: `EquityIndexContractCalendar.calculate_first_notice` (`contract_calendar.py:682-689`)
returns `calculate_expiry` itself, because the contracts are cash-settled, so for ES/NQ first
notice *is* the last trade date. The asymmetry lives in the calendars, not the symbologies. (It
does sharpen F1.)

### R6 — REFUTED: "S12's red test will be green on this UTC+2 host"

The obvious trap: `Africa/Harare` is UTC+2 and this host resolves to it, so a test pinning CAT
could pass without the fix. **Measured**: reassigning `process.env.TZ` at runtime does take effect
on node v25.4.0, and the plan's expected failure string is exactly right:

```
host resolved tz = Africa/Harare
baseline         = 02:26:40
after TZ=NY      = 20:26:40   (resolved = America/New_York)
```

So S12 goes red for the stated reason and reads `expected '20:26:40' to be '02:26:40'` as the plan
says. The defect in that test is the restore, not the arm (F11).

### R7 — REFUTED: "`dict(all_hedging)` does not close the `json.dumps` cycle"

S6c copies with `dict(all_hedging)` (`:1504`) and S6d passes the composite (`:1533`). The copy is
taken during `_compute_buckets`, which runs at `options/engine.py:1517` **before**
`hedging["buckets"] = buckets` at `:1306`, so the shallow copy never contains `buckets` and the
graph is acyclic. Passing the same object instead would make
`hedging["buckets"]["all"]["hedging"] is hedging` and raise `ValueError: Circular reference
detected`. The Premises row at `:513` is also correct that a **wire-only** assertion cannot kill
the no-copy mutant, because `_ladder_bucket_hedging` (`websocket/serializers.py:940-986`) rebuilds
a fresh dict. Readers of bucket hedging are `serializers.py:986`, `ai/context_engine.py:498-502`,
`ai/prompt_builder.py:1866-1869` and `telegram/formatters.py:871-878`; only the first reads the
`all` bucket, the rest read `0dte`. No finding.

---

## Open questions

### Q1 — brief item 1 is NOT settleable from this system; here is what measurement did settle

The disputed surface is exactly one date, **2026-09-25** (one chain, the September week-4 weekly).
Measurement bounded it (F3) and killed two of the brief's three routes (R1, R2). The third, an
authoritative CME listing rule for gold weekly options, was **not reachable from this leg**:
`WebFetch` to `https://www.cmegroup.com/markets/metals/precious/gold.contractSpecs.options.html`
and to `.../gold.contractSpecs.html` both exceeded the 60 s timeout. I have not confirmed the CME
rule and will not assert it from memory.

What measurement did settle, and it changes the shape of the question:

- The plan's answer for 09-25 is produced by a one-business-day artefact of `calculate_expiry`,
  not by a settlement argument (F3).
- The plan's evidence for its rule cannot see the disputed case (F2, F3).
- The alternative answer, GCZ6, comes from the rule the repo already documents in the very
  function being replaced, and that rule is validated against the two monthly chains this system
  has ingested (`contract_calendar.py:561-564`: OGQ6 2026-07-28 and OGV6 2026-09-24).

**Which is safer.** The cost is symmetric and small: whichever answer is wrong, that one chain gets
quotes but no prints and no OI for one week, and it self-clears on 2026-09-25. So safety does not
choose; evidence quality does, and it favours the calendar-validated option-expiry instrument over
the roll-style futures date this leg measured to be wrong as a last trading day (F1). **My
recommendation is GCZ6 for 2026-09-25** — implement the documented rule per F4. Either way the
honest label today is *not measured and it matters*, and that is the label the plan must carry.

**Cheapest way to settle it for real, and it costs nothing to run:** the chain is live now. Once A1
ships, watch that one chain for prints and an OI row. If it stays dark through a US session while
the 09-24 and 09-28 chains carry prints, the answer is GCZ6. A one-week window that closes on its
own, and a better instrument than any document. It belongs in the plan as a named follow-up with a
date, not as a settled premise.

### Q2 — does F11's timezone corruption cross test files?

Measured: it corrupts the process irreversibly. Not measured: whether vitest's default pool
isolation gives `frontend/src/features/chart/markerCardContent.test.ts` a fresh process. Running
the full frontend suite to find out costs a cold 39 s vitest start, which the plan itself flags as
over the implementer's 30 s ceiling, and the fix is one line either way. Worth one run by the
dispatching session after the fix lands.

### Q3 — does A1's second half fire spuriously on the ES/NQ UOA taps?

`options/feeds/factory.py:261` builds a second production `NatsOptionsFeed` per product as a UOA
trade tap, which the plan knows and documents (`:579`, `:580`, `:2141`). A1's *first* half is safe
there: `_symbology` is non-None, so ES/NQ already take the `settlement_contract` path today and
S2c does not move them. A1's *second* half is unconditional — S4b's WARNING and S4c's status branch
run on those taps too, computing `_candidate_option_contracts()` minus the returned roots against
an ES/NQ symbology. I did not establish whether that set is normally empty there, so I cannot say
whether it produces a recurring WARNING on ES and NQ. The plan does not discuss it. Worth one
premise row before S4 ships.

### Q4 — S3's fixture expiry rots on 2026-10-27

S3's red test hardcodes `expiration="20261027"` (`:1190`), where S1c deliberately uses a relative
date and D-A1.2 gives the reason ("a literal contract that would rot"). Once the wall clock passes
2026-10-27 the instrument is past the DTE filter and the test's arrange stops producing a chain.
I did not run the filter to confirm the exact failure mode, so this is a question rather than a
finding, but the plan's own D-A1.2 reasoning applies to it unchanged.

---

## What I verified

| check | result |
|---|---|
| D484 three-part toolset preflight | Bash and PowerShell both alive; content-checked unique side-effect file, impossible-empty stdout |
| `public.minute_bars` GCQ6 daily volume 2026-07-24..08-03 | 4 sessions of trading past the plan's claimed LTD (F1) |
| GC cycle option-expiry vs futures LTD, 2025-2027 (`cal_probe.py`) | gap empty except GCV6 2026, GCJ7, GCZ7 (F3, R2) |
| proposed rule over all 12 anchor assertions (`rule_check.py`) | all 12 match; the plan's `ALL MATCH: True` reproduces |
| all 5 S2 mutation rows applied over all 12 assertions (`mutants.py`) | rows 2 and 3 correct; rows 1, 4, 5 wrong (F5, F6, F7) |
| all 31 FIND blocks counted against 11 target files at HEAD (`finds2.py`) | 28 unique; S4a matches 4 (F9); S8a matches 0 (F10); one 0-hit is correct by construction (S11 finds what S9 creates) |
| `process.env.TZ` reassignment under node v25.4.0 | takes effect, so S12's red is real (R6) |
| S12's `finally` restore | sets the string `"undefined"`, resolves `Etc/Unknown`, not recoverable by `delete` (F11) |
| the corrected restore via `Intl.DateTimeFormat().resolvedOptions().timeZone` | round-trips correctly |
| `dict(all_hedging)` vs the `json.dumps` cycle | copy taken before `engine.py:1306`, acyclic (R7) |
| bucket-hedging reader census | 4 readers; only `serializers.py:986` reads the `all` bucket (R7) |
| ES/NQ symbology and calendar asymmetry | explained by the calendars, premise `:493` stands (R5) |
| A1's "report loudly, no retry" | genuinely loud: `monitoring/service.py:742-754` reads `current_options_status` into gauge `options.connected`, `:199` registers it as an alert key, `:1161-1162` appends `_last_options_status_message` to the alert text |

**Could not check.** The CME listing rule for gold weekly options (WebFetch timed out twice, 60 s).
Whether vitest's pool isolation contains F11 across files (Q2). Whether A1's second half is quiet
on the ES/NQ UOA taps (Q3). S3's DTE-filter behaviour past 2026-10-27 (Q4). No test was executed:
every check above is a read, a SELECT, or a scratchpad probe, per the read-only brief.
