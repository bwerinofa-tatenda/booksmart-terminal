"""Product scoping of the shared-spine signal tables (D58).

All three product processes write to ONE ``booksmart_data`` schema, so every
reader of ``signals`` / ``signal_attempts`` and their ``staging_*`` mirrors used
to see all three products' rows. Each test here plants a FOREIGN-product row and
asserts it is excluded — and is built so it FAILS against the unscoped code
rather than merely passing against the new code:

* the foreign row is always the NEWER one, so any ``ORDER BY generated_at DESC
  ... first()`` reader would return it unscoped;
* code-keyed readers use the SAME ``signal_code`` on both products, which is the
  real collision now that the sequence counter is per-product;
* counts use asymmetric row numbers (1 local vs 2 foreign) so a summed answer is
  distinguishable from a scoped one.

``get_active_product()`` resolves to GC under test, so GC is "local" throughout
and ES is the foreign product.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

LOCAL = "GCM6"  # active product under test (root GC)
FOREIGN = "ESU6"  # sibling product sharing the schema

T0 = datetime(2026, 6, 18, 14, 0, tzinfo=timezone.utc)
T1 = T0 + timedelta(minutes=5)  # always given to the FOREIGN row


def _signal(instrument: str, code: str, *, status: str = "ACTIVE") -> dict:
    return {
        "id": code,
        "instrument": instrument,
        "signal_type": "LONG",
        "confidence": "HIGH",
        "status": status,
        "entry": 2400.0,
        "targets": [{"price": 2410.0, "hit": False}],
    }


async def _insert_signal(bd, model, instrument: str, code: str, generated_at, payload=None):
    """Insert one row directly so ``generated_at`` is deterministic."""
    async with bd.get_bd_session() as db:
        db.add(
            model(
                instrument=instrument,
                signal_type="LONG",
                confidence="HIGH",
                trigger=None,
                signal_code=code,
                payload=payload if payload is not None else _signal(instrument, code),
                generated_at=generated_at,
            )
        )


# The predicate itself


class TestProductScopePredicate:
    def test_defaults_to_the_active_product_root(self):
        """No prefix given -> LIKE on the active product's ROOT, not the contract."""
        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals.product_scope import product_scope

        (pred,) = product_scope(BdSignalModel.instrument)
        sql = str(pred.compile(compile_kwargs={"literal_binds": True}))
        assert "LIKE 'GC%'" in sql

    def test_an_explicit_prefix_narrows_to_one_contract(self):
        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals.product_scope import product_scope

        (pred,) = product_scope(BdSignalModel.instrument, "GCQ6:COMEX")
        sql = str(pred.compile(compile_kwargs={"literal_binds": True}))
        assert "LIKE 'GCQ6:COMEX%'" in sql

    async def test_stored_instruments_are_contracts_not_roots(self, bd_session):
        """The premise the prefix match exists for.

        If the ``instrument`` column held the product root, ``== root`` would have
        worked and the prefix would be pointless. It holds whatever
        ``generate_signal`` was handed — the exchange-qualified contract — so
        ``== root`` matches nothing and reads as "no signals". Asserted against a
        real round-trip rather than against a docstring.
        """
        from sqlalchemy import func, select

        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.products.registry import get_active_product, get_product_for_symbol
        from booksmart.signals import repository

        root = get_active_product().root_symbol
        await repository.save_signal(_signal("GCQ6:COMEX", "180626NY1"))

        async with bd_session.get_bd_session() as db:
            stored = (await db.execute(select(BdSignalModel.instrument))).scalars().all()
            equals_root = (
                await db.execute(
                    select(func.count())
                    .select_from(BdSignalModel)
                    .where(BdSignalModel.instrument == root)
                )
            ).scalar_one()
        assert stored == ["GCQ6:COMEX"]
        assert equals_root == 0, "an == root predicate would have matched nothing"
        # The registry resolves the qualified contract back to the product; the
        # LIKE expresses that same relation in SQL.
        assert get_product_for_symbol("GCQ6:COMEX").root_symbol == root
        assert await repository.count_signals_for_session("180626NY") == 1

    def test_registered_roots_are_prefix_free_and_wildcard_free(self):
        """The two invariants ``product_scope`` relies on and does not enforce.

        A root that prefixed another root would make one product's scope swallow
        the other's rows; a LIKE wildcard in a root would make the predicate mean
        something else entirely. Both hold for GC/ES/NQ; this fails loudly if a
        fourth product breaks either.
        """
        from booksmart.products.registry import _REGISTRY

        roots = sorted({spec.root_symbol for spec in _REGISTRY.values()})
        assert roots, "registry is empty — the scope would resolve to nothing"
        for root in roots:
            assert "%" not in root and "_" not in root, f"{root!r} contains a LIKE wildcard"
        collisions = [(a, b) for a in roots for b in roots if a != b and b.startswith(a)]
        assert not collisions, f"root prefixes another root: {collisions}"


# Live path: signals


class TestLiveSignalReadsAreScoped:
    async def test_get_latest_signal_ignores_a_newer_foreign_signal(self, bd_session):
        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals import repository

        await _insert_signal(bd_session, BdSignalModel, LOCAL, "180626NY1", T0)
        await _insert_signal(bd_session, BdSignalModel, FOREIGN, "180626NY1", T1)

        row = await repository.get_latest_signal()
        assert row is not None
        assert row["instrument"] == LOCAL

    async def test_load_active_signals_excludes_the_foreign_product(self, bd_session):
        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals import repository

        now = datetime.now(timezone.utc)
        await _insert_signal(bd_session, BdSignalModel, LOCAL, "180626NY1", now)
        await _insert_signal(bd_session, BdSignalModel, FOREIGN, "180626NY2", now)

        payloads = await repository.load_active_signals()
        assert [p["instrument"] for p in payloads] == [LOCAL]

    async def test_the_session_counter_is_per_product(self, bd_session):
        """The counter the operator approved: GC's next sequence is 2, not 4."""
        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals import repository

        await _insert_signal(bd_session, BdSignalModel, LOCAL, "180626NY1", T0)
        await _insert_signal(bd_session, BdSignalModel, FOREIGN, "180626NY1", T1)
        await _insert_signal(bd_session, BdSignalModel, FOREIGN, "180626NY2", T1)

        assert await repository.count_signals_for_session("180626NY") == 1

    async def test_a_query_error_returns_zero_unless_the_caller_asked_to_fail_closed(
        self, bd_session, monkeypatch
    ):
        """Both branches, because only the pair pins where the flag sits.

        A caller allocating a sequence cannot treat a failed read as an empty
        session: it would hand out code 1 a second time, and the insert runs on
        its own transaction, so nothing downstream stops it. Everyone else
        wants the old lenient count.
        """
        from booksmart.signals import repository

        def _boom():
            raise RuntimeError("query failed")

        monkeypatch.setattr(repository, "get_bd_session", _boom)

        assert await repository.count_signals_for_session("180626NY") == 0
        with pytest.raises(RuntimeError):
            await repository.count_signals_for_session("180626NY", strict=True)

    async def test_list_signal_sessions_counts_only_this_product(self, bd_session):
        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals import repository

        await _insert_signal(bd_session, BdSignalModel, LOCAL, "180626NY1", T0)
        await _insert_signal(bd_session, BdSignalModel, FOREIGN, "180626NY2", T1)
        await _insert_signal(bd_session, BdSignalModel, FOREIGN, "180626LON1", T1)

        sessions = await repository.list_signal_sessions()
        assert [s["session"] for s in sessions] == ["180626NY"]
        assert sessions[0]["count"] == 1

    async def test_list_signals_excludes_the_foreign_product(self, bd_session):
        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals import repository

        await _insert_signal(bd_session, BdSignalModel, LOCAL, "180626NY1", T0)
        await _insert_signal(bd_session, BdSignalModel, FOREIGN, "180626NY1", T1)

        rows = await repository.list_signals("180626NY")
        assert [r["instrument"] for r in rows] == [LOCAL]

    async def test_get_signal_by_code_does_not_serve_the_foreign_row(self, bd_session):
        """Same code on two products, foreign written LATER — the ordering trap."""
        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals import repository

        await _insert_signal(bd_session, BdSignalModel, LOCAL, "180626NY1", T0)
        await _insert_signal(bd_session, BdSignalModel, FOREIGN, "180626NY1", T1)

        row = await repository.get_signal_by_code("180626NY1")
        assert row is not None
        assert row["instrument"] == LOCAL


class TestLiveSignalWritesAreScoped:
    async def test_update_signal_payload_does_not_overwrite_the_foreign_row(self, bd_session):
        """The corruption case: one code, two products, one lifecycle update."""
        from sqlalchemy import select

        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals import repository

        await _insert_signal(bd_session, BdSignalModel, LOCAL, "180626NY1", T0)
        await _insert_signal(bd_session, BdSignalModel, FOREIGN, "180626NY1", T1)

        updated = _signal(LOCAL, "180626NY1", status="STOPPED_OUT")
        updated["signal_type"] = "INVALIDATED"
        assert await repository.update_signal_payload(updated) is True

        async with bd_session.get_bd_session() as db:
            rows = (
                (await db.execute(select(BdSignalModel).order_by(BdSignalModel.generated_at.asc())))
                .scalars()
                .all()
            )
            by_instrument = {r.instrument: r for r in rows}
        assert by_instrument[LOCAL].payload["status"] == "STOPPED_OUT"
        assert by_instrument[LOCAL].signal_type == "INVALIDATED"
        # The sibling product's row must be exactly as planted.
        assert by_instrument[FOREIGN].payload["status"] == "ACTIVE"
        assert by_instrument[FOREIGN].signal_type == "LONG"

    async def test_update_signal_payload_fails_closed_on_a_blank_instrument(self, bd_session):
        """A blank instrument must take the active-product default, not ``LIKE '%'``.

        The prefix comes straight from ``signal.get("instrument")``, which is
        ``""`` — not ``None`` — when the key is present but empty. An empty LIKE
        matches every row, so this is the one input that would silently restore
        the cross-product write. The blank row is written by ``save_signal``,
        whose own fallback stores the root, so the two defaults have to agree for
        the update to find its row at all.
        """
        from sqlalchemy import select

        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals import repository

        blank = _signal("", "180626NY1")
        blank["instrument"] = ""
        assert await repository.save_signal(blank) > 0
        # AFTER the blank row, because save_signal stamps `now`: the foreign row
        # has to be the newer one or `ORDER BY generated_at DESC ... first()`
        # picks the right row by accident and the test proves nothing.
        await _insert_signal(
            bd_session,
            BdSignalModel,
            FOREIGN,
            "180626NY1",
            datetime.now(timezone.utc) + timedelta(hours=1),
        )

        updated = dict(blank)
        updated["status"] = "STOPPED_OUT"
        assert await repository.update_signal_payload(updated) is True

        async with bd_session.get_bd_session() as db:
            rows = (await db.execute(select(BdSignalModel))).scalars().all()
            by_instrument = {r.instrument: r for r in rows}
        assert by_instrument["GC"].payload["status"] == "STOPPED_OUT"
        assert by_instrument[FOREIGN].payload["status"] == "ACTIVE"

    async def test_save_signal_without_an_instrument_stays_visible_to_scoped_reads(
        self, bd_session
    ):
        """An empty instrument would be a persisted-but-unreadable row."""
        from booksmart.signals import repository

        payload = _signal("", "180626NY9")
        payload.pop("instrument")
        assert await repository.save_signal(payload) > 0

        rows = await repository.list_signals("180626NY")
        assert [r["instrument"] for r in rows] == ["GC"]


# Staging mirrors — where ES and NQ actually run


class TestStagingSignalScoping:
    async def test_the_staging_counter_is_per_product(self, bd_session):
        from booksmart.core.booksmart_data_models import StagingSignalModel
        from booksmart.signals import repository

        await _insert_signal(bd_session, StagingSignalModel, LOCAL, "180626NY1", T0)
        await _insert_signal(bd_session, StagingSignalModel, FOREIGN, "180626NY1", T1)
        await _insert_signal(bd_session, StagingSignalModel, FOREIGN, "180626NY2", T1)

        assert await repository.count_staging_signals_for_session("180626NY") == 1

    async def test_load_active_staging_signals_excludes_the_foreign_product(self, bd_session):
        from booksmart.core.booksmart_data_models import StagingSignalModel
        from booksmart.signals import repository

        now = datetime.now(timezone.utc)
        await _insert_signal(bd_session, StagingSignalModel, LOCAL, "180626NY1", now)
        await _insert_signal(bd_session, StagingSignalModel, FOREIGN, "180626NY1", now)

        payloads = await repository.load_active_staging_signals()
        assert [p["instrument"] for p in payloads] == [LOCAL]

    async def test_update_staging_signal_payload_does_not_overwrite_the_foreign_row(
        self, bd_session
    ):
        from sqlalchemy import select

        from booksmart.core.booksmart_data_models import StagingSignalModel
        from booksmart.signals import repository

        await _insert_signal(bd_session, StagingSignalModel, LOCAL, "180626NY1", T0)
        await _insert_signal(bd_session, StagingSignalModel, FOREIGN, "180626NY1", T1)

        updated = _signal(LOCAL, "180626NY1", status="STOPPED_OUT")
        assert await repository.update_staging_signal_payload(updated) is True

        async with bd_session.get_bd_session() as db:
            rows = (
                (
                    await db.execute(
                        select(StagingSignalModel).order_by(StagingSignalModel.generated_at.asc())
                    )
                )
                .scalars()
                .all()
            )
            by_instrument = {r.instrument: r for r in rows}
        assert by_instrument[LOCAL].payload["status"] == "STOPPED_OUT"
        assert by_instrument[FOREIGN].payload["status"] == "ACTIVE"

    async def test_save_staging_signal_without_an_instrument_falls_back_to_the_root(
        self, bd_session
    ):
        from sqlalchemy import select

        from booksmart.core.booksmart_data_models import StagingSignalModel
        from booksmart.signals import repository

        payload = _signal("", "180626NY9")
        payload.pop("instrument")
        assert await repository.save_staging_signal(payload) > 0

        async with bd_session.get_bd_session() as db:
            instruments = (await db.execute(select(StagingSignalModel.instrument))).scalars().all()
        assert instruments == ["GC"]


# Attempts


class TestAttemptReadsAreScoped:
    async def test_summarize_counts_only_this_product(self, bd_session):
        """A diagnosis surface: foreign vetoes must not be attributed here."""
        from booksmart.signals import attempts

        await attempts.record_attempt(instrument=LOCAL, outcome="EMITTED", created_at=T0)
        await attempts.record_attempt(
            instrument=FOREIGN, outcome="VETOED", veto_reason="thin_book", created_at=T1
        )
        await attempts.record_attempt(
            instrument=FOREIGN, outcome="VETOED", veto_reason="thin_book", created_at=T1
        )

        summary = await attempts.summarize(since=T0 - timedelta(hours=1), until=T1 + timedelta(1))
        assert summary["total"] == 1
        assert summary["outcomes"]["EMITTED"] == 1
        assert summary["outcomes"]["VETOED"] == 0
        assert summary["veto_reasons"] == {}

    async def test_list_attempts_does_not_lose_this_product_to_the_page_limit(self, bd_session):
        """The foreign rows are newer, so unscoped they would fill limit=1."""
        from booksmart.signals import attempts

        await attempts.record_attempt(instrument=LOCAL, outcome="EMITTED", created_at=T0)
        await attempts.record_attempt(instrument=FOREIGN, outcome="NO_SIGNAL", created_at=T1)

        records = await attempts.list_attempts(
            since=T0 - timedelta(hours=1), until=T1 + timedelta(1), limit=1
        )
        assert [r.instrument for r in records] == [LOCAL]


class TestStagingAttemptWriteIsScoped:
    async def test_mark_last_staging_attempt_suppressed_leaves_the_foreign_row_alone(
        self, bd_session
    ):
        """Same ``signal_id`` on two products; the flag is the soak's measurement unit."""
        from sqlalchemy import select

        from booksmart.core.booksmart_data_models import StagingSignalAttemptModel
        from booksmart.signals import attempts

        await attempts.record_staging_attempt(
            instrument=LOCAL, outcome="EMITTED", signal_id="180626NY1", created_at=T0
        )
        await attempts.record_staging_attempt(
            instrument=FOREIGN, outcome="EMITTED", signal_id="180626NY1", created_at=T1
        )

        assert await attempts.mark_last_staging_attempt_suppressed("180626NY1") is True

        async with bd_session.get_bd_session() as db:
            rows = (
                (
                    await db.execute(
                        select(StagingSignalAttemptModel).order_by(
                            StagingSignalAttemptModel.created_at.asc()
                        )
                    )
                )
                .scalars()
                .all()
            )
            flags = {r.instrument: r.suppressed_duplicate for r in rows}
        assert flags[LOCAL] is True
        assert not flags[FOREIGN]


# Two instrument forms, one scope


class TestBothInstrumentFormsShareOneScope:
    """The dependency the bias surface rests on, measured 2026-08-28 in production.

    Every episode emission is stored under the BARE contract and every AI signal
    under the exchange-qualified one, with no overlap: GCZ6 held 3 emissions and
    0 signals, GCZ6:COMEX 0 and 47. That is the seam between two subsystems, not
    a bug — ``public.pattern_episodes`` holds bare contracts and ``confirming_at``
    joins back into it — so the split is deliberate and stays.

    What it means is that the emission and the signal reach one dashboard only
    because the scope keys on the ROOT, which spans both forms. Narrow it to a
    contract and the board silently shows one kind of row.
    """

    QUALIFIED = "GCZ6:COMEX"  # what generate_signal stores
    BARE = "GCZ6"  # what EpisodeEmission.to_signal passes through

    async def test_one_root_scope_returns_both_forms(self, bd_session):
        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals import repository
        from booksmart.signals.signal_code import EPISODE_CODE_PREFIX

        emission_code = f"{EPISODE_CODE_PREFIX}180626NY1"
        await _insert_signal(bd_session, BdSignalModel, self.QUALIFIED, "180626NY1", T0)
        await _insert_signal(bd_session, BdSignalModel, self.BARE, emission_code, T1)

        # Both call sites in websocket/server.py pass no instrument, so this is
        # the scope the dashboard actually reads with.
        sessions = await repository.list_signal_sessions()
        assert sorted(s["session"] for s in sessions) == ["180626NY", "EP180626NY"]

        signals = await repository.list_signals("180626NY")
        emissions = await repository.list_signals("EP180626NY")
        assert [r["instrument"] for r in signals] == [self.QUALIFIED]
        assert [r["instrument"] for r in emissions] == [self.BARE]


# The scope is a default, not a hard-wire


class TestExplicitInstrumentStillWorks:
    @pytest.mark.parametrize("prefix", ["ES", FOREIGN])
    async def test_an_explicit_prefix_reaches_the_other_product(self, bd_session, prefix):
        """Passing an instrument overrides the active-product default.

        Both the root and the full contract work, since the stored value starts
        with either.
        """
        from booksmart.core.booksmart_data_models import BdSignalModel
        from booksmart.signals import repository

        await _insert_signal(bd_session, BdSignalModel, LOCAL, "180626NY1", T0)
        await _insert_signal(bd_session, BdSignalModel, FOREIGN, "180626NY1", T1)

        row = await repository.get_signal_by_code("180626NY1", prefix)
        assert row is not None
        assert row["instrument"] == FOREIGN
