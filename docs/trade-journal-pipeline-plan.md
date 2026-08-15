# Trade journal pipeline: MetaTrader 5 ingest

> ## ⚠️ Status corrected 2026-08-15. It IS built, it IS committed, and the schema is LIVE
>
> The line below said `PLAN. Nothing built.` for four days after the opposite became true. It is
> kept as history; do not act on it. Everything here was measured on 2026-08-15, not recalled.
>
> | What | State | Evidence |
> |---|---|---|
> | Code | **BUILT and COMMITTED** | `6e58137`, 2026-08-11 07:30 SAST, **4,252 insertions across 19 files**: 11 modules under `src/booksmart/journal/`, `scripts/ingest_journal.py`, the `services/mt5-journal-ea/` EA (`TradesExport.mq5` plus the compiled `.ex5`) |
> | Tests | **PRESENT** | `tests/test_journal_ingest.py`, 1,725 lines, in the same commit |
> | Schema | **LIVE IN PRODUCTION** | migration `0029_trade_journal.py`; the production database reports `alembic_version = 0034`, so 0029 is long applied. `booksmart_data.journal_deals`, `journal_positions` and `journal_symbol_map` all exist |
> | Data | **ZERO rows in all three tables** | counted 2026-08-15 against the production database |
>
> **So the one thing the old status line got right is the only thing still open: it has never been
> run against a real export.** The gap is not implementation and not schema. It is that nobody has
> fed it an MT5 export and looked at the result. That is also why the empty tables are not evidence
> of a defect; they are evidence of a pipeline that was never invoked.
>
> ⚠️ **This correction is not a licence to run it.** Three review rounds on this work each found
> blockers under a fully green suite, which is recorded in memory `trade-journal-mt5-pipeline` and
> is the reason a green suite is not evidence here. The first real run should be treated as a new
> piece of work with its own verification, not as a formality.
>
> ⚠️ **This document was UNTRACKED until 2026-08-15**, because `docs/*` is gitignored and no
> negation line named it. It is now tracked. The design authority for a 4,252-line committed
> feature sat outside version control for the four days after that feature landed.

**Status (superseded, kept as history):** PLAN. Nothing built. No implementation until the operator rules.
**Opened:** 2026-08-09
**Design authority:** this document.
**Scope:** fetch the operator's own executed trades from MetaTrader 5 and land them in Postgres
alongside the market data, so the trading journal stops being hand-kept.

> **This file is deliberately untracked** (operator ruling 2026-08-09). `docs/` is gitignored, so
> this plan is machine-local and invisible to git, to any other session, and to any future
> contributor. `services/mt5-journal-ea/` **is** tracked, so the EA and its email draft survive; this
> plan does not. A memory points at it so a later session can find it.

---

## 1. Why this exists

BookSmart records no trades of the operator's own. Verified, not assumed:

- `trades` (`src/booksmart/core/models.py:343`) is the **market tape**: `price`, `volume`, `side`,
  `aggressor_raw`, `trade_id`, `source`. Those are Rithmic prints. The name collision is a trap and
  this plan does not go near that table.
- 23 tables in `core/models.py`, 21 in `core/booksmart_data_models.py`. None holds an execution of
  the operator's.
- The only MetaTrader string anywhere in the repo before this plan is `#131`, a colour scheme
  (`docs/work-inventory.md:1774`).

Both manuals already state the consequence: every practice log is hand-kept **by design**, because
the system does not record trades. The risk manual's practice programs and the trader manual's
outcome attribution are blocked on exactly this. That is the value of the work; it is not a
convenience feature.

---

## 2. Compliance position

Alpha Capital Group is a prop firm and a rule breach is unrecoverable, so the compliance question is
settled before the design, not after.

### What Alpha publishes

**Prohibited trading strategies** (help centre article 6934275), complete list as published:
exploiting unrealistic prices or front-running feeds, latency trading, arbitrage trading,
high-frequency trading, reverse trading / group hedging, spamming the order book, group trading /
signal following. Plus: *"account management services are not allowed: all accounts and trades must
be handled by the trader whose name is on the account."*

**That article does not mention APIs, third-party tools, journaling tools, read-only access, or
investor passwords at all.**

**Expert Advisors** (help centre article 6934236): permitted on MT5 for **trade management only**
(lot sizing, stop-loss and take-profit management, break-even, general risk control). Prohibited:
*"Automated EAs that execute trades independently, without human oversight,"* extended to
*"third-party bots, fully automated strategies, high-frequency trading, and latency arbitrage
strategies."* Penalty is immediate account closure or permanent termination.

**Their enablement procedure, operator-supplied:**

1. **Enable EA at checkout.** When purchasing an account, select "Enable EA" during checkout. Support
   must still be contacted to complete the enabling process.
2. **Request pre-approval.** All EAs must be pre-approved before use. Email
   `support@alphacapitalgroup.uk` with the relevant EX5 file; the MQ5 source may also be submitted
   for review where available.

### How this work sits against those rules

Every published prohibition is about **placing orders** or **who controls the account**. The
collector in this plan places no orders, runs on the operator's own machine as the operator, and
shares credentials with nobody. On the published rules it is not a prohibited practice.

It is also **not an EA**, and the distinction is mechanical rather than a matter of interpretation:
an EA is MQL5 compiled to EX5 and executing inside the terminal. This is an external process that
reads closed history. The pre-approval procedure above asks for an EX5 file, and there is no EX5
file to submit, because nothing here compiles to one.

**Two claims that did not survive checking.** Third-party summary sites state Alpha "explicitly
prohibits API trading". That phrase appears in **neither** primary article. It reads as a paraphrase
of the automated-execution ban. It is recorded here as unverified, not as a rule, and the full terms
and conditions have not been read.

### RULED 2026-08-09: the collector is an EA, and the Python API path is dropped

**There is no investor password and there will not be one** (operator ruling, 2026-08-09). That
settles the design rather than blocking it.

The original concern was blast radius, not rules: without an investor password, a Python API
collector holds the **master** credential, which can trade, on an account where automated execution
is a hard breach with profit forfeiture. The script would never send an order; the credential can,
and a bug or a copied file is unrecoverable.

**An in-terminal EA removes that risk completely, because it holds no credential at all.** It runs
inside a terminal the operator has already logged in by hand. There is nothing to store, nothing to
leak, and no login switching, so the four-terminal hazard in §3 also disappears. It is strictly safer
than the Python API path on every axis that mattered.

**So the EA replaces the Python API path; it does not precede it.** Old phase 2 (`mt5.login`,
`history_deals_get`, credential handling, scheduled task) is **cancelled**. The new phase 2 is the
EA plus a file watcher.

**Built 2026-08-09.** `services/mt5-journal-ea/TradesExport.mq5`, compiled with the ACG
terminal's own MetaEditor to `TradesExport.ex5` (20,166 bytes, SHA256
`2A7D19C551F07772EF49BDD35CA0657A68DD41F2A73702A185A1E208D3D5055C`), **0 errors, 0 warnings**. It
places no orders, has an empty `OnTick`, makes no network call and imports no DLL; verified by grep
over the source, where every match for an order or network function falls inside the header comment
and none in executable code.

**Remaining operator action, and it blocks phase 2 only:** send the pre-approval email.
`services/mt5-journal-ea/SUPPORT-EMAIL-DRAFT.md` is ready; attach both the `.ex5` and the `.mq5`.
Keep the written reply. Phase 1 does not wait on it.

---

## 3. Measured environment

Commands run 2026-08-09, output as stated.

| Fact | Value |
| --- | --- |
| Alpha terminal | `C:\Program Files\ACG Markets MT5 Terminal\terminal64.exe` |
| Its data directory | `%APPDATA%\MetaQuotes\Terminal\1CF428C3FDF926B70F50CBA0C390D9FD` (created 2026-08-09 15:32) |
| Other terminals present | `FBS MetaTrader 5`, `MetaTrader 5` (stock), `MetaTrader 5 EXNESS` |
| EXNESS install | no `terminal64.exe`; treat as unusable |
| Host Python | 3.12.10, 64-bit, `%LOCALAPPDATA%\Programs\Python\Python312\python.exe` |
| `MetaTrader5` package | **not installed** |

**The broker is "ACG Markets", not "Alpha Capital".** The server string will carry the broker's name,
not the brand. Anyone hunting for a server called "Alpha" will conclude the credentials are wrong.

**Four terminals on one host is a live hazard.** `mt5.initialize()` with no `path` argument attaches
to the last-used terminal. If that is FBS logged into a different account, the connection succeeds
and returns the wrong account's deals with no error anywhere. Mitigations are mandatory, not
optional, and are specified in phase 2.

---

## 4. Architecture decisions

**D1. The collector is host-side, not in the runtime.** The MT5 Python API drives a running,
logged-in Windows terminal over local IPC. `python -m booksmart` is Linux containers and cannot
reach it. The collector is a host script on a Windows scheduled task, the same shape as
`scripts/pg_backup.ps1` and `scripts/docker_autoheal.ps1`. It writes to Postgres directly.

Carries the same known consequence as those two: **registering the scheduled task is an operator
step**, because the permission layer refuses `schtasks /Create`. Until it is registered the pipeline
is inert, which is exactly how `#134` came to ship and do nothing.

**D2. A new concern gets its own module.** `src/booksmart/journal/`. It is not a branch inside
`recorder/` (market capture) and it is not in `backfill/` (history replay). Different subject,
different lifecycle, different failure modes.

**D3. Store deals raw; derive positions on top.** MT5 history is **deals** (individual fills), plus
balance operations, commission and swap rows. A journal entry is a **position**: entry fills and
exit fills grouped by `position_id`. Ingesting deals and calling them trades double-counts every
scale-in and every partial close, and books deposits as trades. Deals are stored because a position
cannot be re-derived from data that was never kept, and "how did I scale out" is a different journal
question from "what was the trade".

**D4. The natural key is `(provider, account, ticket)`.** The deal ticket is stable, so re-fetch is a
clean upsert and re-running the collector over an overlapping window is free. The `provider` column
is not speculative abstraction; there are already four MT5 terminals on this host and the operator
has said more providers follow. One adapter is written, and only one.

**D5. Both raw and normalized timestamps are stored.** `ts_raw` holds the broker's server time
exactly as returned. `ts` holds UTC. See §6; this is what makes a wrong timezone a recompute rather
than a refetch.

**D6. The report-export path is built first and is not throwaway.** See §7.

---

## 5. The symbol join

The point of landing trades next to the market data is to sit a trade beside the regime, the levels
and the signal that were live. The symbol mismatch will silently produce plausible garbage if it is
guessed.

MT5 returns the **broker's** symbol. BookSmart is keyed on a **rolling front month**, `GCZ6:COMEX`
today. So the mapping is not symbol to contract; it is symbol to **product**, with the contract
resolved by date.

**Design:** store the BookSmart **product** (`GC`, `ES`, `NQ`) on the deal row, and resolve the
contract at read time through `core/contract_calendar.py` and `research.front_month`. A roll decision
is never baked into a stored row, so a corrected roll calendar corrects every historical join with
it.

`journal_symbol_map` holds `(provider, broker_symbol) -> product`. It is a **recorded table, filled
from the operator's actual symbol list, never inferred from string similarity.** A broker rename is a
new row.

**Operator-supplied, 2026-08-09. This is the seed data for the table:**

| Broker symbol | BookSmart product | Note |
| --- | --- | --- |
| `XAUUSD.pro` | `GC` | Spot gold against COMEX gold futures |
| `US500.pro` | `ES` | S&P 500 CFD against the E-mini future |
| `NAS100.pro` | `NQ` | Nasdaq 100 CFD against the E-mini future |

**Every one of these three is a CFD or spot instrument, and every BookSmart product is a futures
contract.** The pair moves together and does not print together: different venue, different hours,
different tick size, and a basis that is not constant. The join is therefore valid for market
**context** and invalid for price reconciliation, and the pipeline never compares a fill price to a
futures print. `.pro` is the broker's account-class suffix, so a different account class would give
different strings and needs its own rows.

**Two things this join is not.** Spot gold is correlated with GC futures, not identical, so the join
is valid for market **context** and invalid for price reconciliation; the plan never compares a fill
price to a futures print. And a broker symbol with no BookSmart product maps to `NULL`, which is a
legitimate, expected state, not an error: the trade is still journalled, it simply carries no market
context.

---

## 6. The timestamp problem

**MT5 deal timestamps are broker server time, returned naive.** ACG Markets, like most MT5 brokers,
will run on a fixed offset from a base with its own daylight-saving calendar. Everything in BookSmart
is timezone-aware UTC. A silent two-hour offset files every trade in the wrong session and the wrong
regime, and it looks entirely reasonable on inspection. This is the single most dangerous defect in
the whole pipeline because nothing about it looks wrong.

**Design:**

- `ts_raw` stores what the broker returned, unmodified.
- The account config carries a **timezone identifier**, not an integer offset. A fixed offset is
  wrong across a DST boundary, and historical deals will straddle one.
- `ts` is computed with `zoneinfo` from `ts_raw` plus that identifier.

**The identifier is measured, not assumed.** The measurement is the first thing phase 1 does, and it
has two independent legs, because either alone can be wrong in a way the other catches:

1. **Known-time control.** A deal whose true wall-clock time the operator can state independently.
   The difference between its `ts_raw` and that time gives the current offset.
2. **DST-boundary control.** Two deals from either side of a daylight-saving change. If the offset is
   the same for both, the zone guess is wrong or the broker does not observe DST; either way the
   single-offset assumption is refuted before it ships.

Storing `ts_raw` means a wrong identifier is fixed by recomputing one column, with no refetch and no
data loss. That is the entire reason the column exists.

---

## 7. Two ingest paths, one schema

Both paths produce the same records. The MT5 report carries ticket, time, symbol, type, volume,
price, commission, swap and profit; the API carries those plus `entry` and `reason`.

**Path A: report export. Needs no permission from anyone.** In MT5: History tab, right-click, Report,
save as HTML or XLSX. That is the operator exporting their own data. Nothing in either Alpha article
touches it.

**Path B: the in-terminal EA.** `TradesExport.ex5` writes the same records to
`MQL5\Files\booksmart_journal_deals.csv` on a timer, and a file watcher on the host ingests it.
Gated on Alpha's pre-approval reply. **This replaced the Python API path entirely; see §2.**

The EA's CSV is a superset of the report: it carries `DEAL_ENTRY` and `DEAL_REASON`, which the
report may not, and it carries the server-clock metadata described below.

**The build order follows from this and not from preference.** Path A is built first, so the schema,
the symbol map, the timezone measurement and the parser are all proved against real data while the
compliance answer is outstanding. If Alpha approves, path B changes only where the CSV comes from
and everything underneath carries over unchanged. If Alpha refuses or never answers, the journal
exists anyway and the operator exports by hand. Waiting costs nothing.

> **Correction, 2026-08-10. That build order was not followed and path A does not exist.**
> Only path B was built. The council found it: the one parser refuses an MT5 account report by
> design, and there is no HTML or XLSX reader anywhere in the package, so an operator who saved a
> report today would get `NotAJournalExport` and no trades.
>
> This matters more than a missed step, because the paragraph above justifies the whole design by
> saying the journal exists either way. It does not. **If Alpha refuses the EA, there is currently
> no path at all**, and the fallback has to be written before it is a fallback.
>
> It is still not built, deliberately: there is no real MT5 report to test against, so a parser
> written now would be pinned by invented fixtures against a format nobody has looked at. The
> prerequisite is one real exported report. Save an HTML and an XLSX from the History tab and the
> parser becomes ordinary work; until then it would be guesswork wearing tests.

**The EA also solves half of §6 outright.** It writes a metadata line carrying `TimeCurrent()` and
`TimeGMT()` side by side, so the server-to-GMT offset at the moment of export is a **recorded
measurement rather than an inference**. That is leg 1 of §6 for free, on every export. Leg 2, the
daylight-saving boundary, still has to be checked by hand, because MQL5 exposes no historical offset
and a single current reading cannot tell you whether the broker observed DST last March.

**The one field path A loses, and it matters.** The API's `reason` field (client / expert / SL / TP /
SO) answers "was I stopped out, did I take the target, or did I close it by hand" without the
operator typing anything. That is the hardest field to keep honestly by hand, because it is the one
a trader is most motivated to misremember. The report may carry it in the comment field or not at
all. **Phase 1 must measure what the report actually contains before the schema treats `reason` as
populated.**

---

## 8. Schema sketch

New migration, `alembic/versions/0029_*` (0028 is head). Two tables in phase 1.

**`journal_deals`**: one row per MT5 deal, including balance operations.

| Column | Type | Note |
| --- | --- | --- |
| `provider` | TEXT | PK. `mt5` |
| `account` | TEXT | PK. The login |
| `ticket` | BIGINT | PK. Stable, so upsert is idempotent |
| `order_ticket` | BIGINT | |
| `position_id` | BIGINT | Groups fills into a position. Phase 3 reads this |
| `ts` | TIMESTAMPTZ | UTC, computed. §6 |
| `ts_raw` | TIMESTAMP | Broker server time, naive, unmodified. §6 |
| `broker_symbol` | TEXT | As returned |
| `product` | TEXT NULL | `GC` / `ES` / `NQ`, via `journal_symbol_map`. NULL is legitimate |
| `deal_type` | SMALLINT | buy / sell / balance / credit / … |
| `entry` | SMALLINT NULL | IN / OUT / INOUT / OUT_BY |
| `reason` | SMALLINT NULL | client / expert / SL / TP / SO. NULL on the report path if absent |
| `volume` | DOUBLE PRECISION | |
| `price` | DOUBLE PRECISION | |
| `commission`, `swap`, `fee`, `profit` | DOUBLE PRECISION | Net R is computed, not estimated |
| `comment` | TEXT | |
| ~~`source`~~ | TEXT | ~~`report` or `api`. Which path wrote the row~~ **Not built, 2026-08-10.** The `api` value names the Python API path, which is cancelled (§2), and the report path does not exist yet, so this column would hold the constant `'ea'` on every row. It gets added with the report parser, which is the change that first makes two values possible. |
| `ingested_at` | TIMESTAMPTZ | |

**`journal_symbol_map`**: `(provider, broker_symbol)` PK, `product` TEXT NULL, `note` TEXT.

**`journal_positions`** is phase 3 and is deliberately not specified here. Its shape depends on what
the deal data actually shows about partial closes, and specifying it now would be guessing.

---

## 9. Phases

Standing rules, stated once. **Red before green is binding**: the failing test is written first and
shown failing for the stated reason. **Every guard is mutated**, applied, killed, reverted, reported.
Verification is `PYTHONPATH=src python -m pytest tests -q` and `ruff check .`, with output shown; the
`PYTHONPATH` prefix is not optional. Baseline is green at 5185 passed / 27 skipped, so a red suite is
mine. Review is `opus-phase-reviewer` per commit.

### Phase 0: operator, unblocks phase 2 only. **EA BUILT, EMAIL OUTSTANDING**
The EA is written and compiled (§2). What remains is sending
`services/mt5-journal-ea/SUPPORT-EMAIL-DRAFT.md` with both attachments. Does not block phase 1.
**Done when:** a written reply from Alpha is on file.

### Phase 1: schema, report parser, symbol map, timezone
Migration 0029. `src/booksmart/journal/` with a provider-neutral deal record, the report parser, the
symbol map and the timezone normalization. No MT5 dependency; no credentials; no network.
**Done when:** a real exported Alpha report loads into `journal_deals`; the timezone identifier is
measured by both legs of §6 with the measurement recorded here; every broker symbol the operator
trades has a `journal_symbol_map` row; re-loading the same report twice changes no row; and it is
recorded whether the report carries `reason`.

### Phase 2: EA export plus file watcher, GATED on phase 0
The EA runs attached to any chart in the ACG terminal and re-exports on a timer. A host-side watcher
ingests the CSV whenever it changes. No credentials anywhere, so none of the old phase 2's three
credential guards are needed; they were guarding a problem this design does not have.
**One guard survives and is mandatory:** the watcher reads the `#account=` metadata line and refuses
to write a row whose account does not match the configured one, so a CSV from a different terminal
cannot contaminate the journal.
**Done when:** the EA's CSV produces the same rows, row for row, that phase 1's report path already
wrote for an overlapping window. That equality is the test that path B is correct, and it exists only
because path A was built first.

> **This done-when cannot be met, 2026-08-10.** Path A was never built, so there is no second set of
> rows to compare against and the stated test for path B's correctness does not exist. What stands in
> its place today is weaker and worth naming as such: the parser is pinned against the EA's *source*,
> not against a file the EA has produced. Restoring the real check needs one real report.

> **Set `InpLookbackDays` when you attach the EA, 2026-08-10.** It defaults to 365, while the comment
> beside it says the whole account life is normally wanted. An 18-month account therefore loads with
> its first six months missing, and nothing about the result looks short. Set it in the properties
> dialog on first attach, which needs no recompile and so does not disturb the binary Alpha is
> reviewing. Use a value that covers the account with room to spare, on the order of 7300 (twenty
> years). Do not reach for an enormous number: MQL5's `datetime` is unsigned, and `now - days*86400`
> going below zero would wrap to a date in the far future and select nothing at all, which reads as
> an account with no history rather than as an error.
>
> The source default should become full history, but not yet. The email attaches the `.mq5` beside
> the `.ex5` (§2), so changing the source now would leave Alpha reviewing one thing and the repo
> holding another. It goes in with the atomic-write fix at the first rebuild after they reply.

### Phase 3: derive positions. **IN SCOPE** (operator ruling 2026-08-09)
Group deals by `position_id`, resolve scale-ins and partial closes, exclude balance operations.
`journal_positions` is specified at the start of this phase, from what the phase 1 data actually
shows about partial closes, not guessed now.
**Done when:** total position count and net profit reconcile against the Alpha dashboard.

### Phase 4: the context join. **DEFERRED, NOT CANCELLED** (operator ruling 2026-08-09)

**Recorded here so it is picked up later rather than lost.** Join a position to the regime, the key
levels and the live signal at entry, so a trade can be read against what the market was doing when it
was taken.

- **Why deferred:** the operator's ask is the pipeline first. Phase 4 is the payoff, but it is worth
  nothing until phases 1 to 3 hold real trades.
- **What unblocks it:** phase 3 complete, with enough closed positions in `journal_deals` for the
  join to be worth reading.
- **What it depends on that already exists:** `journal_deals.product` plus `ts` in UTC, resolved
  through `core/contract_calendar.py` to the contract that was front month on the day. §5 and §6 were
  built to make this phase possible, which is why they are strict about the two silent failures.
- **What it must not become:** a price reconciliation. §5 says why: the operator trades CFDs and
  BookSmart tracks futures.

**Also deferred with it: any frontend surface.** The operator's ruling is pipeline only, not served
to the dashboard yet. The dormant `client/` and `src/booksmart/websocket/` stay dormant.

**Phases 1 to 3 are the agreed scope. Phase 4 is deferred and needs a fresh ruling to start.**

---

## 10. Operator rulings, 2026-08-09

All five answered. Nothing on this plan is waiting on a ruling.

1. **Investor password: there will not be one.** Resolved by adopting the EA instead of the Python
   API path. See §2. The credential risk is designed out rather than accepted.
2. **Broker symbols supplied:** `XAUUSD.pro` → `GC`, `US500.pro` → `ES`, `NAS100.pro` → `NQ`. Seeded
   into §5.
3. **Purely mechanical. No notes, no screenshots.** The journal records what happened, not what the
   operator thought about it. `journal_deals` carries no free-text column beyond the broker's own
   `comment`, and no notes table is created. **If this is revisited, it is a schema change, not an
   addition to an existing table.**
4. **Phase 3 in scope. Phase 4 deferred and recorded in §9**, with its unblock condition, so it is
   picked up rather than lost.
5. **This file is not tracked.** No `.gitignore` exception. It stays machine-local, which means it is
   one disk failure from gone and is not visible to any other session or contributor.

**Still open, and phase 1 needs it:** the account number. §5 has the symbols; the account identifier
that keys every row in `journal_deals` has not been given yet.

---

## 11. Not in scope

- Any write path to MT5. The collector reads. It never places, modifies or closes anything.
- Any second Rithmic path, or any change to `trades`, `BaseFeed` or `BaseOptionsFeed`.
- Any provider other than MT5. The key carries `provider`; exactly one adapter is written.
- The dormant frontend. No journal UI is proposed here.
