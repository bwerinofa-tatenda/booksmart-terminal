# Value-area fade harness

Reproduces `../value-area-fade-2026-08-05.md` (claims C-087, C-088). Run in order against the
production Timescale instance:

```bash
docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -f - < value_areas.sql
docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -f - < va_fade.sql
docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -f - < va_fade_bands.sql
docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -f - < va_fade_ordinal.sql
docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -f - < day_base.sql
docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -f - < va_ord_control2.sql
```

`day_base.sql` takes about 15 seconds; the rest are fast. Everything writes into the `research`
schema and is safe to drop and rebuild.

**`va_ord_control2.sql` is the one that matters.** The first five produce the raw fade result, which
looks like a finding and is not. The sixth scores each trade against a random entry on the same
product on the same day and removes almost all of it. Do not read the first five without the sixth.

**Two traps recorded because both were hit.**

`research.ladder` is a *sampled* table, roughly nine regular-hours anchors per product-day. An
earlier version of the control gated on `n_base >= 30` against it, which matched nothing and returned
four empty result sets rather than an error. `day_base.sql` exists because of that: it rebuilds the
baseline on a 15-minute grid so each day carries twelve to sixteen anchors, matched to the fade
anchors on instrument, session, barrier, horizon, completeness gate and resolution rule.

The baseline is checked before it is used. Its pooled long rates must land near the independently
built ladder's: ES 44.0 against 44.5, GC 45.5 against 45.7, NQ 44.0 against 43.9. If they diverge,
the match is broken and nothing downstream is readable.

**Dependency:** `research.front_month` and `research.ladder` must already exist, from the steps 1
and 2 harness of the same sprint.

---

# Delta thrust harness

`delta_thrust.sql` reproduces part 1 of `../directional-results-symmetric-2026-08-05.md` (claim
C-089). It depends on `research.front_month` and `research.day_base`, so run `day_base.sql` first.

```bash
docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -f - < delta_thrust.sql
```

The chance-survivor expectation is written into the file's header **above** the query, which is where
it belongs. It was written before the query was run.

---

# Value-area fade at four horizons

`va_fade_horizons.sql` closes step 3's verify condition. Depends on `research.va_fade` and rebuilds
its own baseline with first-touch times kept, so it can be run straight after `va_fade.sql`.

```bash
docker exec -i booksmart-timescaledb-1 psql -U booksmart -d booksmart -f - < va_fade_horizons.sql
```

**The anchor set is deliberately held fixed at the three-hour completeness gate for every horizon**,
so the time limit is the only thing changing by construction. The resolved subset still differs by
horizon, which is why the day counts fall from 62 to 35 as the limit shortens. Read the resolution
row first: at 30 minutes only 57.4% of trades finish, and a win rate over a minority of fast movers
is not the same quantity as one over nearly all of them.

Tables left behind: `research.day_base_t`.
