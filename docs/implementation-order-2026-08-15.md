# Implementation order, set 2026-08-15

**Why this document exists.** The operator lifted the implementation hold on 2026-08-15 and asked for a
recommended order across the sprint plans before work begins. `tasks/operator-rulings.md` carries the
ruling. `docs/work-inventory.md` keeps its `## ▶ EXECUTION ORDER`, which was set 2026-07-25 and is the
older schedule; where the two disagree, this document is the newer one and says so explicitly rather
than silently overriding it.

---

## 1. The starting state, measured 2026-08-15 rather than remembered

Every entry here was produced by a command run today. This section exists because the last three
scheduling mistakes on this project all came from a stale premise rather than from a bad plan.

**There is no deploy lag.** This is the single most useful fact for sequencing and it is unusual here.

| Fact | Value | How it was checked |
|---|---|---|
| Image built | 2026-08-14T22:21:35Z | `docker image inspect booksmart-booksmart --format '{{.Created}}'` |
| Containers created | 2026-08-14T22:22:10Z | `docker inspect ... --format '{{.Created}}'`, not the "Up N hours" column |
| Commits to `src/`, `config/`, `skills/`, `alembic/`, `services/` since that build | **none** | `git log --since=... -- src/ config/ skills/ alembic/ services/` |
| Alembic head on disk | `0034_svi_composition_buy_pct.py` | `ls alembic/versions/` |
| Alembic head in the DB | `0034` | recorded in `tasks/operator-rulings.md` from the deploy run |
| Containers up | 8, bridge and Timescale and NATS all healthy | `docker ps` |

So the deployed image is current with the tree on every code path. Two consequences:

- **The image-rebuild gate has cleared.** Anything in the record that was parked on "waits for the
  rebuild" is now schedulable on that axis. That includes the F16 migrations (`0031` to `0033`), which
  the record flagged as unapplied and which are now in.
- **`12c2939` is deployed** (committed 2026-08-14T21:15:58Z, before the build). That is the fix making
  the bare `PromptBuilder()` resolve a product's template from its profile rather than from
  `{product_id}-default.yaml`. `AGENTS.md` states that after this lands, both `-default.yaml` copies are
  deleted and its own warning stops being true. That deletion is now unblocked and is an item below, not
  something to do in passing: `config/` is a live bind mount, so deleting a file there is a production
  change with no restart in front of it, and deleting `config/templates/es-default.yaml` ahead of the
  image is what caused the 2026-08-14 incident.

**What is still red.** The PowerShell migration harness, `scripts/test_migrations_timescale.ps1`, hard
codes `'0022'` as head at `:219` and `0021` at `:240` against an alembic head of `0034`. Council gate 3
established that the pytest suite is green at 5,669 passed and 27 skipped, so this is one isolated red
and not a suite-wide STOP. It still needs an operator ruling before the persistence plan's A3 steps 5
and 9, and that ruling is listed below.

---

## 2. How this order was chosen

Five rules, applied in this priority. They are written down because the order is only defensible if the
method is.

1. **Data integrity before anything that reads the data.** A fix that stops bad rows being written comes
   before any work whose output is computed from those rows. Getting this backwards means measuring the
   same defect twice, which this project has already done once.
2. **Unblock the blockers.** An item that is the sole precondition for two or more others is promoted
   above its own value, because its cost is paid once and its delay is paid repeatedly.
3. **Ship the settled half of a contested plan.** Where a plan has a part that has survived every gate
   and a part that has not, the settled part is scheduled and the contested part waits for its gate.
   This is the ruling of 2026-08-15 applied generally, not only to the persistence plan.
4. **Operator decisions are surfaced early, in a batch, before the work that needs them.** A decision
   asked for at the moment it blocks costs a whole cycle. Every ruling this order needs is collected in
   one section so they can be answered together.
5. **Blast radius ascends.** Within a tier, the item that touches no live emission path and no production
   data goes first. Nothing that changes the live path is scheduled before the thing it depends on has
   been proven on a quiet path.

**What is deliberately not a rule.** Effort estimates do not order this list. Two of the three items
that have cost the most on this project were small and were scheduled late.

---

## 3. The order

_(filled in below once the work inventory is complete)_

---

## 4. Decisions the operator owns

_(collected here so they can be answered in one pass)_

### D-A. The migration harness is red, and it is not two stale literals

**This corrects something I told the operator earlier.** I described the repair as changing two revision
literals. Council gate 3's BL3 showed that is wrong, and reading the script today confirms it. The
harness does not merely name the wrong numbers; it encodes a structural assumption that stopped holding
twelve migrations ago.

*Measured 2026-08-15, reading `scripts/test_migrations_timescale.ps1`:*

- `:219` asserts the alembic head is the literal `'0022'`. The head is `0034`.
- `:240` asserts that `downgrade -1` lands on `0021`. From `0034` it lands on `0033`.
- `:243` then asserts that `staging_mech_directives` and `regime_transitions` are **dropped**. Those
  tables are created by `0022` and nothing later drops them, so at `0033` they must still exist. The
  assertion is not merely mis-numbered, it now asserts the opposite of the truth.
- `:348` comments the block as "downgrade the head migration (0022)" and the code does head-minus-one.
  Those were the same thing when it was written and have not been since. Every assertion from `:350`
  to `:356` is written for a world where minus one from head lands on `0021`.

**Recommendation: make the harness revision-agnostic rather than move it forward.** Moving it to `0034`
buys one migration of life and puts it back on the treadmill that produced this. Concretely, three
changes:

1. Compute the expected head from `alembic heads` instead of a literal. This also answers gate 3's open
   question about whether `Assert-HeadRevision`'s `$expected` is meant to be computed or literal:
   computed.
2. Keep the head-minus-one idempotence test, because "the newest migration must be reversible and
   re-appliable" is the generic property worth having, but replace its `0022`-specific assertions with
   generic ones: after `downgrade -1` the revision equals the second-newest, and after `upgrade head`
   every expected table is back.
3. If the `0021` to `0022` boundary is still worth pinning specifically, give it its own explicit
   `downgrade 0021` block rather than reaching it through a relative step.

**Why it needs the operator and cannot just be done.** It is a pre-existing red, which is a STOP
condition on this project, and gate 3's finding 6 ties it to the persistence plan: schedule row 7
currently authorises A3 step 5 ahead of this ruling, and A3 is a schema migration against the production
Timescale volume with an irreversible downgrade path. The harness is the thing that would catch a bad
one.

**Scope note.** The pytest suite is green at HEAD (5,669 passed, 27 skipped, gate 3), so this is one
isolated red. It does not gate work that touches no migration.
