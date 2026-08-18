# Decisions open for the operator, 2026-08-18

**What this is.** Seven things waiting on your word, each with its options and what each option costs.
Every fact here was measured today with the command shown, not carried forward from a document. Where a
plan already carries the substance, this points at it rather than restating it; this page is the
decision sheet, not a new home for any of them.

**The one-line version.** Five of the seven want the same container recreate, so answering 1, 2 and 3
together costs one restart instead of three. Decisions 4 and 5 touch the live Rithmic session and are
independent. Decisions 6 and 7 are security and are not blocked by anything here.

| # | Decision | Blocks | My recommendation |
|---|---|---|---|
| 1 | Deploy T24 Layer 1 | T5 calibration | Bundle with 2 and 3, one restart |
| 2 | Apply `AI_VALUE_REJECT_ENABLED` (already ruled, never applied) | `RECIPE_VP_EDGE` entirely | Apply, bundled |
| 3 | D-B item 3, the ES/NQ soak window | both draft templates off `calibrated: null` | Yes, with a stated start date |
| 4 | D-G, authorise C2 | schedule rows 5, 6a, 8, 9a, 9b, 9w | Yes; the cost is far smaller than the plan said |
| 5 | C1 step 4, the bridge deploy | Part C past step 3 | Yes, and its old blocker has lifted |
| 6 | D-E, rotate the iVolatility credential at the vendor | nothing here | Rotate |
| 7 | The `.env.prod` transcript disclosure | nothing here | Rotate the high-value subset |

---

## What happened after you said go, 2026-08-18

You authorised all seven with "continue with the recommendations, lets finish this". Five are done, one
is stopped on a fact that appeared in the tree after this page was written, and two are yours by
necessity rather than by rule. The execution log with every command and its output is
`tasks/decisions-execution-2026-08-18.md`; this is the summary.

| # | Outcome |
|---|---|
| 1 | 🛑 **STOPPED, and it is the one thing on this page still waiting.** See the correction below. |
| 2 | ✅ **Applied.** `.env.prod:217`, live in all three containers, and the binding proved directly rather than by reading the file. |
| 3 | 📝 **Recorded, not executed**, because it is a block of your time. Its start date is now a consequence of decision 1 rather than of the calendar. |
| 4 | ✅ **Run, and it PASSES**, with one new constraint. **D279**. |
| 5 | ✅ **Deployed.** Bridge rebuilt and recreated 08:21:40Z; it resubscribed and all three products resumed tick flow inside a minute. |
| 6 | ⏳ Yours, at iVolatility. No local half remains. |
| 7 | ⏳ Yours, at the vendor portals. |

⛔ **Decision 1's premise expired between writing this page and acting on it, and the paragraph under
"what a deploy would actually ship" below is now wrong.** It says no migration is pending and that the
deploy carries exactly the T24 fix plus four chart commits. Measured immediately before acting, the
working tree carries an **untracked** `alembic/versions/0036_active_contract_state.py` and the other
session's in-flight roll-gate work, committed against a deliberately red test. `scripts/deploy.ps1`
builds its image from the working tree and then migrates from that image, so deploying now would apply
an uncommitted migration to the production database. Once applied it bumps alembic's head, and if that
file is then edited or renamed the database and the repository diverge with no way back short of a
hand-written down-migration. That is not reversible in the way the rest of this page's costs are, and
it is not mine to take on another session's behalf.

**One condition unblocks it:** that session commits or reverts `src/booksmart/core/`,
`alembic/versions/0036_active_contract_state.py` and `tests/test_contract_state.py`. Then re-run the
pre-flight and deploy. The T24 change itself is committed, pushed and unaffected by the wait, and
nothing else on this page depended on the deploy.

✅ **Decision 4's answer is conditional, which the plan did not anticipate, so it is worth reading past
the pass.** The re-seed lever returns a fresh image **only with a non-zero delay between the two
frames**. Run five times: **zero delay failed both times, 100 ms and 500 ms passed all three**, and
the positive control fired 5 of 5, so the absent image is a real datum and not a broken probe. C-D4
calls 500 ms a retry; it is the required setting, and C3 has to carry it.

**What zero delay actually does is the part worth knowing, and the first two runs had me state it
wrong.** I recorded that the stream never re-established, on the strength of one run returning no
messages at all. The re-run returned 5 depth updates and still no snapshot, so **the subscription is
live and the book is simply never re-imaged.** That is the worse of the two failures: a dropped
subscription is visible, a live stream carrying a stale book is not. The threshold sits inside
(0, 100] ms, which reads as a race between the unsubscribe and the subscribe rather than a Rithmic
policy, and the bridge's own timestamps clear it of any part in this.

---

## 1. Deploy T24 Layer 1, or hold it

**What it is.** The trade backfill's skip gate was an existence test where a coverage test was needed,
so every gap was discarded unfetched, including the 73.9% that hold nothing, and re-discarded on every
run forever. It is fixed, mutation-pinned and recorded as **D277**; `27fc8ee` is the red and `1db2c9a`
the green. It is not live: `src/` is not a bind mount, so nothing changes until an image rebuild.

**What a deploy would actually ship, measured rather than assumed.** The running image was built at
`2026-08-18T06:14:33Z`. Since then exactly **one** commit touches `src/`, `alembic/`, `pyproject.toml`
or `Dockerfile`, and it is the T24 fix. **No migration is pending.** Four frontend commits also landed
in that window (`d832788`, `1c004c8`, `836185d`, `cfc77e4`, all chart work), and `scripts/deploy.ps1`
rebuilds the UI, so they ship too; `npx tsc -b` in `frontend/` is clean.

**Why it needs you rather than being mine to run.** The fix makes the backfill **more active**. It now
fetches and writes where it used to skip, which is both more history requests against the bridge (the
login-storm concern of T4 and T19) and more synthetic rows in `public.trades`. The standing
no-shadow-launch ruling flags anything that makes the system more active before it ships.

**The blast radius is bounded and measured.** `BACKFILL_LOOKBACK_DAYS` is absent from `.env.prod` and
from all three containers, so the default of 3 days binds; that is already inside D250's "one week"
first-run condition. Synthetic rows are marked `source='backfill_vp'`, so the reversal is exact.

| Option | What happens | Cost if wrong |
|---|---|---|
| **A. Deploy now** | `scripts/deploy.ps1`. T24 plus the four chart commits go live; the first backfill run after startup repairs up to 3 days of open-market holes on all three products | `DELETE FROM public.trades WHERE source = 'backfill_vp'` and `frontend/dist.rollback` |
| **B. Deploy with a 1-day first run** | Same, but `BACKFILL_LOOKBACK_DAYS=1` in `.env.prod` first, then restore it. Smallest possible first run | Same, smaller |
| **C. Hold and bundle** | Answer 2 and 3, then deploy once. One recreate instead of three | Layer 1 stays inert a little longer; the holes it repairs are historical and are not getting worse |
| **D. Do not deploy** | Layer 1 stays in the tree | T5's calibration stays blocked on corrupted input |

**Recommendation: C.** Not because A is unsafe, it is not, but because 1, 2 and 3 all end in the same
container recreate, and a recreate costs 2 to 6 RTH minutes of tape through the one-session history
plant limit. Three separate restarts pay that three times for one answer. If you want Layer 1 live
sooner than the other two, take **A**: the reversal is one `DELETE` and nothing else in the image moved.

## 2. Apply `AI_VALUE_REJECT_ENABLED`, which you already ruled

**This is not really a decision, it is a ruling that never reached the containers**, and it is here
because applying it means writing `.env.prod`, which I am not allowed to do from code.

**Measured today:**
`docker inspect <container> --format '{{range .Config.Env}}{{println .}}{{end}}' | Select-String '^AI_VALUE_REJECT_ENABLED='`
returns **nothing** on `booksmart-booksmart-1`, `booksmart-booksmart-es-1` and `booksmart-booksmart-nq-1`.
You ruled yes on 2026-08-17 and extended it to GC. It has been unset for a day.

**What turns on it.** Until it is set, `RECIPE_VP_EDGE` cannot fire at all, so a fully built recipe arm
is dead code in production and the value-area trigger's seven acceptance criteria cannot be evaluated.
The snippet and the restart costs are in `tasks/standaside-fix-plan-2026-08-17.md` F5.

| Option | What happens |
|---|---|
| **A. Apply it, bundled with decision 1** | One env edit, one recreate, and both land together |
| **B. Apply it on its own now** | Same edit, its own recreate, and decision 1 pays a second one later |
| **C. Revisit the ruling** | Only if something has changed your mind since 08-17; nothing in the code has |

**Recommendation: A.**

## 3. D-B item 3: the ES/NQ observe soak window

**What it is.** A block of your time rather than a switch, and it is what moves both draft templates off
`calibrated: null`. Its definition was already answered for you from both calibration plans' §8 on
2026-08-17; what is outstanding is a start date. Items 1 and 2 of D-B are closed, so this is the whole
of what remains there.

**Why it is yours.** It changes what is measured rather than what reaches the live menu, which makes it
the least risky of the three, but it needs a stated window rather than an open-ended on, and only you
can commit the time.

| Option | What happens |
|---|---|
| **A. Yes, starting on a named date** | The templates get calibrated inputs, and tier 5's remaining soak measurements 1, 2, 3, 5 and 6 become runnable on ES and NQ |
| **B. Yes, but after the T24 deploy has produced a few days of repaired tape** | The soak measures a tape with its holes filled, which is a cleaner input; costs a few days |
| **C. No for now** | Both draft templates stay `calibrated: null` indefinitely |

**Recommendation: B.** It is the same yes, ordered so the soak does not measure the very holes decision 1
exists to repair. A is fine if you would rather not wait; the difference is measurement quality, not risk.

## 4. D-G: authorise C2

**The cost this decision was carrying was wrong, and that is the news.** Until 2026-08-18 the plan asked
you to authorise something described as dropping one live product's trade and BBO feed for 0.6 to 23.6
seconds. **That is false** (**D276**): C-D6 moved the probe onto the proxy micro `MESU6:CME`, and the
bridge keys its reseed on `symbol:exchange`, so no product subscription is touched and there is no
product to choose.

**What you are actually authorising** is publishing a command against the production Rithmic session at
all. The probe is written, mutation-pinned and unrun at `dcc15d1`; the command is
`python scripts/probe_book_reseed.py`, and its safety guard refuses any symbol that is not a micro proxy.

**What turns on it.** C2 is the sole blocker on schedule rows 6a, 8, 9a, 9b and 9w, which is the entire
remainder of the persistence plan. Everything else in Parts A and C is built.

| Option | What happens |
|---|---|
| **A. Yes** | One short-lived micro-contract subscription on the live session; five schedule rows unblock |
| **B. Yes, but outside RTH** | Same, with the smallest possible audience if it misbehaves |
| **C. No** | Five rows stay blocked and the re-seed lever stays unmeasured |

**Recommendation: A.** The measured cost is now a single micro subscription that nothing consumes, and
the thing it unblocks is the rest of the plan.

## 5. C1 step 4: the bridge image rebuild

**What it is.** `dotnet` image rebuild plus `docker compose up -d rithmic-bridge`, which is a deploy to
the live market-data path for all three products. It was deliberately excluded from the C1 workflow run.

**Its stated blocker has lifted.** The exclusion note gives the reason as: its verify asks for tick flow
resuming on all three products, "which is not observable with the CME week closed". It is Tuesday
2026-08-18 and the session is open; all three product containers and the bridge are up, and the bridge
reports healthy. So the verify **is** observable now, which it was not when the exclusion was written.

| Option | What happens |
|---|---|
| **A. Yes, now** | The bridge restarts, tick flow drops out and resumes on all three products, and the verify is observable because the session is open |
| **B. Yes, at the daily halt (21:00 to 22:00 UTC)** | Nothing is trading, so the drop costs nothing; but the verify then cannot see tick flow resume, which is the reason step 4 was held back in the first place |
| **C. No** | Part C stops at its third step |

**Recommendation: A**, and note that B is the option that looks safer and defeats the purpose. The whole
reason this step was deferred was that its verification needs a live session.

## 6. D-E: rotate the iVolatility credential at the vendor

**Narrowed today, and the local half is now completely done.** Re-measured 2026-08-18: a redacted grep
of `.env.prod` finds two mentions of `OIC` and **both are comment lines**, so no key is set; and the
recreate at 06:14Z cleared the containers, where `docker inspect` now matches **zero** `^OIC` names
against the five it carried before. `AGENTS.md` said the keys were "still in `.env.prod`" and that
sentence is corrected in the same change as this page.

**None of that revokes anything.** The credential stays valid at iVolatility until rotated there. This
is the only remaining half of D-E and no deploy can do it.

| Option | What happens |
|---|---|
| **A. Rotate at iVolatility** | The exposed credential stops working |
| **B. Close the account** | Same, and the provider was removed from the code in D217 anyway |
| **C. Accept the exposure** | A working credential to a paid vendor account stays live in old artifacts |

**Recommendation: A or B.** B is defensible because nothing in this codebase can use the provider any
more, so there is no reason to keep a live credential for it.

## 7. The `.env.prod` transcript disclosure

**What happened.** `docker compose config` inlines every value from every `env_file` into its rendered
output, so the bare command prints `.env.prod` in full without ever naming the file. A sweep of all 940
session transcripts on 2026-08-17 found **two** holding a complete production render. The disclosure is
real; the response is yours.

**This is a different item from decision 6.** That one is a single vendor credential that the code no
longer uses. This one is every token, key and password the production stack carries.

| Option | What happens |
|---|---|
| **A. Rotate everything in `.env.prod`** | Complete, and the most work; several are vendor-side and need their own portals |
| **B. Rotate the high-value subset** | Rithmic, Telegram bot tokens, the database password and any paid API key; leaves low-value internal values |
| **C. Accept** | The transcripts are local, so the exposure is bounded by who can read this machine |

**Recommendation: B.** A is correct in principle and its tail is long enough that it tends not to get
finished; B closes the part that matters and is finishable in one sitting.

---

## Not a decision, but you should know it is parked

**M1, the mechanical-versus-LLM parity reading, has no instrument.** The live-only ruling of 2026-08-17
withdrew `mech_shadow`, and `AI_BRIEF_MODE=mech` (measured today in all three containers) makes no shadow
call, so `brain_bias` is NULL on every row and there is nothing to compare against. The mechanical rows
themselves were never the problem: 1,282 have accumulated since 2026-07-19.

If you want the reading at all, it has to be redesigned onto stored history with the 07-30 to 08-04
no-LLM window as its control. That is a design question whose product is prose, so it is yours rather
than mine to settle, and it is not blocking anything scheduled. Deciding to drop M1 outright is a
perfectly good answer; it is only listed here so the parking is deliberate rather than silent.
