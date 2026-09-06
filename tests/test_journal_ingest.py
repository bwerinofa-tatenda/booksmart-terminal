"""Tests for the MT5 trade-journal ingest (`booksmart.journal`).

Design authority: ``docs/trade-journal-pipeline-plan.md`` (untracked, machine-local).

The pipeline is: an in-terminal Expert Advisor writes a CSV of this account's own
closed deals, and this package parses it, normalises the broker's server clock to
UTC, maps the broker symbol to a BookSmart product, and upserts it.

Two failures in that chain are silent, and most of these tests exist for them:

  * **the clock**: MT5 stamps deals in *broker server time*, returned naive. A
    wrong offset files every trade in the wrong session and looks entirely
    reasonable. The EA records the server-to-GMT offset at export, so a
    configured timezone that disagrees with it is a refusal, not a warning.
  * **the symbol**: the broker sells CFDs (``XAUUSD.pro``) and BookSmart tracks
    futures (``GC``). A mapping is recorded, never inferred from string
    similarity, and an unmapped symbol stores NULL rather than a guess.

Caveat worth stating: the CSV samples below are written from the EA's source
(``services/mt5-journal-ea/TradesExport.mq5``), not from a file the EA
has actually produced. Until the EA has run once against a real account these
tests pin the parser to the *intended* format.
"""

from __future__ import annotations

import pytest

# Imported at module scope so the models register on ``Base.metadata`` before the
# ``bd_session`` fixture creates the ``booksmart_data`` tables.
from booksmart.journal import models as journal_models  # noqa: F401

# ── sample exports ──────────────────────────────────────────────────────────

_HEADER = (
    "ticket,order_ticket,position_id,time_server,time_msc,symbol,"
    "type,type_name,entry,entry_name,reason,reason_name,"
    "volume,price,commission,swap,fee,profit,comment"
)


def _export(
    *,
    account: str = "3120445",
    gmt_offset_seconds: int = 10800,
    server_time: str = "2026.08.09 18:40:00",
    rows: list[str] | None = None,
) -> str:
    """Build a CSV in exactly the shape the EA writes."""
    body = rows if rows is not None else [_deal_row()]
    return "\n".join(
        [
            "#booksmart_journal_export,v1",
            f"#account={account},server=ACGMarkets-Live,"
            "company=ACG Markets Ltd,currency=USD",
            f"#server_time={server_time},gmt_time=2026.08.09 15:40:00,"
            f"gmt_offset_seconds={gmt_offset_seconds}",
            f"#deals={len(body)},from=2025.08.09 18:40:00,to=2026.08.10 18:40:00",
            _HEADER,
            *body,
            "",
        ]
    )


def _deal_row(
    *,
    ticket: int = 101,
    order_ticket: int = 201,
    position_id: int = 5001,
    time_server: str = "2026.08.09 10:00:00",
    time_msc: int = 1754733600000,
    symbol: str = "XAUUSD.pro",
    deal_type: int = 0,
    type_name: str = "DEAL_TYPE_BUY",
    entry: int = 0,
    entry_name: str = "DEAL_ENTRY_IN",
    reason: int = 0,
    reason_name: str = "DEAL_REASON_CLIENT",
    volume: float = 1.0,
    price: float = 3350.50,
    commission: float = -7.0,
    swap: float = 0.0,
    fee: float = 0.0,
    profit: float = 0.0,
    comment: str = "",
) -> str:
    return (
        f"{ticket},{order_ticket},{position_id},{time_server},{time_msc},"
        f'"{symbol}",{deal_type},{type_name},{entry},{entry_name},'
        f"{reason},{reason_name},"
        f"{volume:.8f},{price:.8f},{commission:.2f},{swap:.2f},{fee:.2f},"
        f'{profit:.2f},"{comment}"'
    )



class TestParser:
    def test_reads_the_metadata_block(self):
        from booksmart.journal.parser import parse_export

        export = parse_export(_export(account="3120445", gmt_offset_seconds=10800))

        assert export.account == "3120445"
        assert export.server == "ACGMarkets-Live"
        assert export.currency == "USD"
        assert export.gmt_offset_seconds == 10800
        assert export.declared_deal_count == 1

    def test_reads_every_field_of_a_deal_row(self):
        from booksmart.journal.parser import parse_export

        deal = parse_export(_export()).deals[0]

        assert deal.ticket == 101
        assert deal.order_ticket == 201
        assert deal.position_id == 5001
        assert deal.broker_symbol == "XAUUSD.pro"
        assert deal.deal_type == 0
        assert deal.entry == 0
        assert deal.reason == 0
        assert deal.volume == pytest.approx(1.0)
        assert deal.price == pytest.approx(3350.50)
        assert deal.commission == pytest.approx(-7.0)
        # The broker's clock, carried through unmodified. Normalisation is a
        # separate step and it must not have happened here.
        assert deal.ts_raw.isoformat() == "2026-08-09T10:00:00"
        assert deal.ts_raw.tzinfo is None

    def test_a_comma_inside_the_comment_does_not_split_the_row(self):
        from booksmart.journal.parser import parse_export

        row = _deal_row(comment="closed, manually")
        deal = parse_export(_export(rows=[row])).deals[0]

        assert deal.comment == "closed, manually"
        assert deal.profit == pytest.approx(0.0)

    def test_a_file_that_is_not_a_journal_export_is_refused(self):
        from booksmart.journal.parser import NotAJournalExport, parse_export

        # An MT5 account statement, not this EA's output. Parsing it as one
        # would silently produce zero deals and read as "no trades yet".
        with pytest.raises(NotAJournalExport):
            parse_export("Trade History Report\nOrder,Time,Type\n1,2,3\n")


class TestParserRefusesAnUnusableFile:
    """A file that parses is not the same as a file that is trustworthy.

    Every case here used to succeed and produce a plausible number. That is the
    whole problem: a commission of zero, an opening fill, a client-closed
    reason and a complete history are all perfectly ordinary values, so nothing
    downstream can tell them apart from the truth.
    """

    def test_an_unsupported_format_version_is_refused(self):
        from booksmart.journal.parser import UnsupportedExportVersion, parse_export

        # A newer EA writing a changed layout must stop the run, not be read
        # under the old column meanings.
        text = _export().replace(
            "#booksmart_journal_export,v1", "#booksmart_journal_export,v9"
        )

        with pytest.raises(UnsupportedExportVersion):
            parse_export(text)

    def test_a_missing_required_column_is_refused(self):
        from booksmart.journal.parser import MalformedExport, parse_export

        # Drop commission from the header and from the row. It used to become
        # 0.0, which understates the cost of every trade in the file.
        text = _export().replace(",commission,", ",").replace(",-7.00,", ",")

        with pytest.raises(MalformedExport, match="commission"):
            parse_export(text)

    def test_a_missing_column_that_is_not_a_number_is_refused(self):
        from booksmart.journal.parser import MalformedExport, parse_export

        # The case above is caught either by the column check or by refusing a
        # blank number, so on its own it cannot show the column check does
        # anything. `type_name` is a string, so nothing else can catch it: only
        # the column check stands between a file missing it and a load.
        text = (
            _export()
            .replace(",type,type_name,", ",type,")
            .replace(",DEAL_TYPE_BUY,", ",")
        )

        with pytest.raises(MalformedExport, match="type_name"):
            parse_export(text)

    def test_a_blank_numeric_cell_is_refused(self):
        from booksmart.journal.parser import MalformedExport, parse_export

        # A blank `entry` used to read as 0, which is DEAL_ENTRY_IN: a closing
        # fill would be silently promoted to the fill that opened the position.
        row = _deal_row(ticket=101)
        blanked = row.replace(",0,DEAL_ENTRY_IN,", ",,DEAL_ENTRY_IN,")
        assert blanked != row  # the substitution actually happened

        with pytest.raises(MalformedExport, match="entry"):
            parse_export(_export(rows=[blanked]))

    def test_missing_account_metadata_is_refused(self):
        from booksmart.journal.parser import MalformedExport, parse_export

        text = "\n".join(
            line
            for line in _export().splitlines()
            if not line.startswith("#account=")
        )

        with pytest.raises(MalformedExport, match="account"):
            parse_export(text)

    def test_a_file_carrying_fewer_rows_than_it_declares_is_refused(self):
        from booksmart.journal.parser import IncompleteExport, parse_export

        # The EA writes `#deals=` from HistoryDealsTotal() before it writes any
        # row, so a run that dies part way through leaves a file that is
        # internally consistent and simply short. Read as complete, it can
        # reopen a position that a dropped closing fill had closed.
        text = _export(rows=[_deal_row(ticket=101), _deal_row(ticket=102)])
        text = text.replace("#deals=2,", "#deals=100,")

        with pytest.raises(IncompleteExport, match="100"):
            parse_export(text)



class TestServerClock:
    def test_naive_server_time_becomes_utc(self):
        from booksmart.journal.normalize import to_utc

        # Athens is UTC+3 in August, so 10:00 on the broker's clock is 07:00Z.
        resolved = to_utc(
            _naive("2026-08-09T10:00:00"), timezone_name="Europe/Athens"
        )

        assert resolved.isoformat() == "2026-08-09T07:00:00+00:00"

    def test_configured_timezone_disagreeing_with_the_export_is_refused(self):
        from booksmart.journal.normalize import TimezoneMismatch, check_timezone

        # The EA recorded +3h at export. London is +1h in August. One of the two
        # is wrong and guessing which would misfile every trade by two hours.
        with pytest.raises(TimezoneMismatch) as excinfo:
            check_timezone(
                timezone_name="Europe/London",
                server_time=_naive("2026-08-09T18:40:00"),
                recorded_offset_seconds=10800,
            )

        # The message has to carry both numbers or it cannot be acted on.
        assert "10800" in str(excinfo.value)
        assert "3600" in str(excinfo.value)

    def test_a_matching_timezone_passes(self):
        from booksmart.journal.normalize import check_timezone

        check_timezone(
            timezone_name="Europe/Athens",
            server_time=_naive("2026-08-09T18:40:00"),
            recorded_offset_seconds=10800,
        )

    def test_an_unconfigured_timezone_reports_the_offset_it_observed(self):
        from booksmart.journal.normalize import TimezoneNotConfigured, check_timezone

        with pytest.raises(TimezoneNotConfigured) as excinfo:
            check_timezone(
                timezone_name="",
                server_time=_naive("2026-08-09T18:40:00"),
                recorded_offset_seconds=10800,
            )

        # Refusing is not enough; it must hand the operator the measurement they
        # need to choose the zone.
        assert "10800" in str(excinfo.value)

    def test_a_few_seconds_of_clock_jitter_is_not_a_timezone_error(self):
        from booksmart.journal.normalize import check_timezone

        # The EA measures the offset as TimeCurrent() - TimeGMT(), and
        # TimeCurrent() is the last QUOTE time, not the server clock. A quote a
        # couple of seconds old exports 10798 instead of 10800. No IANA zone
        # sits at 10798, so refusing here would be unsatisfiable by any correct
        # action the operator could take.
        check_timezone(
            timezone_name="Europe/Athens",
            server_time=_naive("2026-08-09T18:40:00"),
            recorded_offset_seconds=10798,
        )

    def test_a_stale_reading_is_reported_as_a_clock_fault_not_a_zone_error(self):
        from booksmart.journal.normalize import ClockReadingUnusable, check_timezone

        # Exported over a weekend, the last quote can be days old, and the
        # subtraction then yields something that is not a UTC offset at all.
        # Telling the operator to find the zone that matches it would send them
        # looking for a zone that does not exist.
        with pytest.raises(ClockReadingUnusable) as excinfo:
            check_timezone(
                timezone_name="Europe/Athens",
                server_time=_naive("2026-08-09T18:40:00"),
                recorded_offset_seconds=-165600,
            )

        assert "-165600" in str(excinfo.value)

    async def test_the_offset_used_and_the_offset_measured_are_both_stored(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)

        # Export written in August, deal executed in August. Athens is +3 for
        # both, so the offset applied is the one that was actually measured.
        await ingestor.ingest_text(
            _export(rows=[_deal_row(time_server="2026.08.09 10:00:00")])
        )

        stored = (await _stored_deals(bd_session))[0]
        assert stored.offset_applied_seconds == 10800
        assert stored.export_offset_seconds == 10800

    async def test_a_deal_outside_the_measured_season_records_the_difference(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)

        # The same export also carries a deal from January, when Athens is +2.
        # That conversion rests on the configured zone having the broker's
        # daylight-saving rules, which one measurement in August cannot show.
        # Storing both numbers is what makes the assumption visible afterwards.
        await ingestor.ingest_text(
            _export(rows=[_deal_row(time_server="2026.01.15 10:00:00")])
        )

        stored = (await _stored_deals(bd_session))[0]
        assert stored.offset_applied_seconds == 7200
        assert stored.export_offset_seconds == 10800



class TestSymbolMap:
    async def test_a_recorded_symbol_resolves_to_its_product(self, bd_session):
        from booksmart.journal.repository import JournalRepository

        repo = JournalRepository(session_factory=bd_session.get_bd_session)
        await repo.seed_symbol_map()

        assert await repo.load_symbol_map() == {
            "XAUUSD.pro": "GC",
            "US500.pro": "ES",
            "NAS100.pro": "NQ",
        }

    async def test_seeding_never_overwrites_a_hand_edited_row(self, bd_session):
        from booksmart.journal.repository import JournalRepository

        repo = JournalRepository(session_factory=bd_session.get_bd_session)
        await repo.seed_symbol_map()
        await repo.upsert_symbol_map({"XAUUSD.pro": "SI"})

        await repo.seed_symbol_map()

        mapping = await repo.load_symbol_map()
        assert mapping["XAUUSD.pro"] == "SI"

    async def test_an_unmapped_symbol_is_stored_with_no_product(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        row = _deal_row(symbol="EURUSD.pro")

        result = await ingestor.ingest_text(_export(rows=[row]))

        # The trade is still journalled. Only its market context is missing.
        assert result.deals_written == 1
        assert result.unmapped_symbols == ("EURUSD.pro",)
        stored = await _stored_deals(bd_session)
        assert stored[0].product is None


# ── the account guard ───────────────────────────────────────────────────────


class TestTheClockGuardIsWiredIn:
    """The timezone check has to run on the path the operator actually uses.

    Testing ``check_timezone`` directly proves the function is correct. It does
    not prove anything calls it, and a guard that is never reached is worth
    exactly nothing. This drives a disagreeing zone through ``ingest_text``.
    """

    async def test_a_disagreeing_zone_stops_an_ingest_before_it_writes(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor
        from booksmart.journal.normalize import TimezoneMismatch
        from booksmart.journal.repository import JournalRepository

        ingestor = JournalIngestor(
            config=JournalConfig(
                provider="mt5",
                account="3120445",
                server_timezone="Europe/London",  # +1 in August, export says +3
                export_path="",
            ),
            repository=JournalRepository(
                session_factory=bd_session.get_bd_session, provider="mt5"
            ),
        )

        with pytest.raises(TimezoneMismatch):
            await ingestor.ingest_text(_export())

        # And nothing was written, so the refusal is a refusal and not a
        # half-load that leaves the journal in an invented state.
        assert await _stored_deals(bd_session) == []
        assert await _stored_positions(bd_session) == []

    def test_normalize_deals_refuses_on_its_own_and_not_only_through_ingest(self):
        """The check inside ``normalize_deals`` is a second, separate guard.

        ``ingest_text`` gained its own ``check_timezone`` call so that nothing
        is written before a rejecting check, and that call made this one
        unreachable from the ingest path: deleting the call inside
        ``normalize_deals`` left all seventy tests passing. Which is the exact
        shape of a guard that is not pinned. ``normalize_deals`` is a module
        function and its docstring promises it refuses, so the promise gets a
        test that reaches it directly rather than through its caller.
        """
        from booksmart.journal.normalize import TimezoneMismatch, normalize_deals
        from booksmart.journal.parser import parse_export

        export = parse_export(_export())  # export records +3, London is +1

        with pytest.raises(TimezoneMismatch):
            normalize_deals(
                export, timezone_name="Europe/London", symbol_map={}
            )


class TestAccountGuard:
    async def test_an_export_from_another_account_is_refused(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import AccountMismatch, JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)

        # Four MT5 terminals share this host. A CSV picked up from the wrong one
        # would contaminate the journal with somebody else's trades.
        with pytest.raises(AccountMismatch):
            await ingestor.ingest_text(_export(account="9999999"))

        assert await _stored_deals(bd_session) == []

    async def test_an_unconfigured_account_refuses_before_writing(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import AccountNotConfigured, JournalIngestor
        from booksmart.journal.repository import JournalRepository

        # An empty JOURNAL_ACCOUNT used to disable the guard entirely, which
        # turns the one defence against picking up another terminal's file into
        # an opt-in. The setting being absent is exactly when it is needed.
        ingestor = JournalIngestor(
            config=JournalConfig(
                account="", server_timezone="Europe/Athens", export_path=""
            ),
            repository=JournalRepository(session_factory=bd_session.get_bd_session),
        )

        with pytest.raises(AccountNotConfigured):
            await ingestor.ingest_text(_export())

        assert await _stored_deals(bd_session) == []

    async def test_an_export_naming_no_account_is_refused(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor
        from booksmart.journal.parser import MalformedExport

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)

        # Metadata the EA could not read. The parser refuses it before the
        # account comparison is ever reached, which is the stronger place for
        # it: a file that cannot say whose it is has no business being matched
        # against anything, and rows keyed on account="" never get built.
        with pytest.raises(MalformedExport, match="account"):
            await ingestor.ingest_text(_export(account=""))

        assert await _stored_deals(bd_session) == []



class TestPersistence:
    async def test_the_same_export_ingested_twice_writes_each_deal_once(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        text = _export(rows=[_deal_row(ticket=101), _deal_row(ticket=102)])

        await ingestor.ingest_text(text)
        await ingestor.ingest_text(text)

        assert len(await _stored_deals(bd_session)) == 2

    async def test_a_reingest_refreshes_a_changed_field(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)

        await ingestor.ingest_text(_export(rows=[_deal_row(ticket=101, swap=0.0)]))
        await ingestor.ingest_text(_export(rows=[_deal_row(ticket=101, swap=-2.5)]))

        stored = await _stored_deals(bd_session)
        assert len(stored) == 1
        assert float(stored[0].swap) == pytest.approx(-2.5)

    async def test_the_stored_timestamp_is_utc_not_the_broker_clock(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)

        await ingestor.ingest_text(
            _export(rows=[_deal_row(time_server="2026.08.09 10:00:00")])
        )

        stored = (await _stored_deals(bd_session))[0]
        # The broker's clock is kept as it was, so a wrong zone stays fixable.
        assert stored.ts_raw.hour == 10
        # And the stored instant is UTC: Athens is +3 in August.
        assert _as_utc(stored.ts).hour == 7


# ── positions (phase 3) ─────────────────────────────────────────────────────


class TestPositionDerivation:
    def test_an_entry_and_an_exit_become_one_position(self):
        from booksmart.journal.positions import derive_positions

        deals = _parsed(
            _deal_row(ticket=1, position_id=900, entry=0, entry_name="DEAL_ENTRY_IN",
                      deal_type=0, type_name="DEAL_TYPE_BUY", volume=1.0, price=3300.0,
                      time_server="2026.08.09 10:00:00"),
            _deal_row(ticket=2, position_id=900, entry=1, entry_name="DEAL_ENTRY_OUT",
                      deal_type=1, type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
                      profit=100.0, time_server="2026.08.09 11:00:00"),
        )

        positions = derive_positions(deals)

        assert len(positions) == 1
        position = positions[0]
        assert position.position_id == 900
        assert position.direction == "long"
        assert position.entry_volume == pytest.approx(1.0)
        assert position.closed_volume == pytest.approx(1.0)
        assert position.avg_entry_price == pytest.approx(3300.0)
        assert position.avg_exit_price == pytest.approx(3310.0)
        assert position.is_open is False
        assert position.deal_count == 2

    def test_a_scaled_entry_averages_by_volume_not_by_row(self):
        from booksmart.journal.positions import derive_positions

        # 1 lot at 3300 and 3 lots at 3320. The volume-weighted mean is 3315;
        # the mean of the two prices is 3310, which is the bug this pins.
        deals = _parsed(
            _deal_row(ticket=1, position_id=901, volume=1.0, price=3300.0),
            _deal_row(ticket=2, position_id=901, volume=3.0, price=3320.0),
            _deal_row(ticket=3, position_id=901, entry=1, entry_name="DEAL_ENTRY_OUT",
                      deal_type=1, type_name="DEAL_TYPE_SELL", volume=4.0, price=3330.0),
        )

        position = derive_positions(deals)[0]

        assert position.avg_entry_price == pytest.approx(3315.0)
        assert position.entry_volume == pytest.approx(4.0)

    def test_a_deposit_is_not_a_trade(self):
        from booksmart.journal.positions import derive_positions

        deals = _parsed(
            _deal_row(ticket=1, position_id=0, deal_type=2,
                      type_name="DEAL_TYPE_BALANCE", symbol="", volume=0.0,
                      price=0.0, profit=25000.0),
        )

        assert derive_positions(deals) == []

    def test_a_money_movement_attached_to_a_real_position_is_not_a_trade(self):
        from booksmart.journal.positions import derive_positions

        # A deposit carries position_id 0, so the rule about unidentified
        # trades already excludes it and the test above cannot show that
        # "only buys and sells are trades" does any work on its own.
        # DEAL_TYPE_COMMISSION (7) is the case that separates them: MT5 ties it
        # to the position it was charged against, so it arrives with a real
        # position_id and DEAL_ENTRY_IN, and counting it as a fill would add a
        # phantom deal and let a type-7 row set the direction.
        #
        # Structure only. Its MONEY belongs to the position and is folded in;
        # see TestMoneyBookedOffTheFills for why dropping it was wrong.
        deals = _parsed(
            _deal_row(ticket=1, position_id=907, volume=1.0, price=3300.0,
                      commission=-7.0),
            _deal_row(ticket=2, position_id=907, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
                      commission=-7.0, profit=100.0,
                      time_server="2026.08.09 11:00:00"),
            _deal_row(ticket=3, position_id=907, deal_type=7,
                      type_name="DEAL_TYPE_COMMISSION", volume=0.0, price=0.0,
                      commission=-3.0, time_server="2026.08.09 11:00:01"),
        )

        position = derive_positions(deals)[0]

        assert position.deal_count == 2
        assert position.commission == pytest.approx(-17.0)

    def test_a_position_still_open_is_flagged_and_keeps_no_exit_price(self):
        from booksmart.journal.positions import derive_positions

        deals = _parsed(
            _deal_row(ticket=1, position_id=902, volume=2.0, price=3300.0),
            _deal_row(ticket=2, position_id=902, entry=1, entry_name="DEAL_ENTRY_OUT",
                      deal_type=1, type_name="DEAL_TYPE_SELL", volume=1.0,
                      price=3310.0, profit=100.0),
        )

        position = derive_positions(deals)[0]

        assert position.is_open is True
        assert position.closed_volume == pytest.approx(1.0)
        assert position.closed_at is None

    def test_the_close_reason_comes_from_the_last_exit(self):
        from booksmart.journal.positions import derive_positions

        # This is the field a hand-kept journal gets wrong most often, because
        # a trader is not a neutral witness to their own stop-out.
        deals = _parsed(
            _deal_row(ticket=1, position_id=903, time_server="2026.08.09 10:00:00"),
            _deal_row(ticket=2, position_id=903, entry=1, entry_name="DEAL_ENTRY_OUT",
                      deal_type=1, type_name="DEAL_TYPE_SELL", reason=4,
                      reason_name="DEAL_REASON_SL",
                      time_server="2026.08.09 11:00:00"),
        )

        position = derive_positions(deals)[0]

        assert position.close_reason == 4
        assert position.close_reason_name == "DEAL_REASON_SL"

    def test_the_close_reason_comes_from_the_LATER_of_two_exits(self):
        from booksmart.journal.positions import derive_positions

        # Two partial closes. A test with a single exit cannot tell exits[-1]
        # from exits[0], because they are the same object; only a second exit
        # makes the choice observable.
        deals = _parsed(
            _deal_row(ticket=1, position_id=906, volume=2.0,
                      time_server="2026.08.09 10:00:00"),
            _deal_row(ticket=2, position_id=906, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, reason=3,
                      reason_name="DEAL_REASON_TP",
                      time_server="2026.08.09 11:00:00"),
            _deal_row(ticket=3, position_id=906, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, reason=4,
                      reason_name="DEAL_REASON_SL",
                      time_server="2026.08.09 12:00:00"),
        )

        position = derive_positions(deals)[0]

        assert position.close_reason == 4
        assert position.close_reason_name == "DEAL_REASON_SL"
        assert position.closed_at.hour == 9  # 12:00 Athens is 09:00Z
        assert position.is_open is False

    def test_a_reversal_is_not_persisted_as_an_ordinary_position(self):
        from booksmart.journal.positions import derive_positions

        # DEAL_ENTRY_INOUT closes and reopens in one deal. This group is net
        # SHORT 1. Counting the reversal and writing the row anyway reported it
        # as long, still open, with nothing closed: four fields wrong, none of
        # them implausible. Refusing is the honest answer; the deals are stored.
        deals = _parsed(
            _deal_row(ticket=1, position_id=904, volume=1.0, price=3300.0),
            _deal_row(ticket=2, position_id=904, entry=2,
                      entry_name="DEAL_ENTRY_INOUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=2.0, price=3310.0),
        )

        assert derive_positions(deals) == []

    def test_a_close_by_opposite_is_not_persisted_as_an_ordinary_position(self):
        from booksmart.journal.positions import derive_positions

        # DEAL_ENTRY_OUT_BY closes against an opposite position, so this trade
        # is CLOSED. It used to report is_open=True with closed_volume=0 and no
        # closed_at, which is a live position that does not exist.
        deals = _parsed(
            _deal_row(ticket=1, position_id=906, volume=1.0, price=3300.0),
            _deal_row(ticket=2, position_id=906, entry=3,
                      entry_name="DEAL_ENTRY_OUT_BY", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0),
        )

        assert derive_positions(deals) == []

    def test_trades_with_no_position_id_are_not_merged_together(self):
        from booksmart.journal.positions import derive_positions

        # A blank position_id parses as 0, and every 0 grouped into one
        # position. Gold at 3300 and the Nasdaq at 23000 became a single
        # "XAUUSD.pro" position with an average entry of 13150.
        deals = _parsed(
            _deal_row(ticket=1, position_id=0, symbol="XAUUSD.pro",
                      volume=1.0, price=3300.0),
            _deal_row(ticket=2, position_id=0, symbol="NAS100.pro",
                      volume=1.0, price=23000.0,
                      time_server="2026.08.09 11:00:00"),
        )

        assert derive_positions(deals) == []

    def test_costs_are_summed_into_a_net_result(self):
        from booksmart.journal.positions import derive_positions

        deals = _parsed(
            _deal_row(ticket=1, position_id=905, commission=-7.0),
            _deal_row(ticket=2, position_id=905, entry=1, entry_name="DEAL_ENTRY_OUT",
                      deal_type=1, type_name="DEAL_TYPE_SELL", commission=-7.0,
                      swap=-1.5, fee=-0.5, profit=100.0),
        )

        position = derive_positions(deals)[0]

        assert position.gross_profit == pytest.approx(100.0)
        assert position.commission == pytest.approx(-14.0)
        # Net is what the journal reports, so it is computed, never estimated.
        assert position.net_profit == pytest.approx(84.0)


class TestPositionPersistence:
    async def test_positions_are_written_and_reingest_keeps_one_row(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        text = _export(
            rows=[
                _deal_row(ticket=1, position_id=910, time_server="2026.08.09 10:00:00"),
                _deal_row(ticket=2, position_id=910, entry=1,
                          entry_name="DEAL_ENTRY_OUT", deal_type=1,
                          type_name="DEAL_TYPE_SELL", profit=100.0,
                          time_server="2026.08.09 11:00:00"),
            ]
        )

        first = await ingestor.ingest_text(text)
        await ingestor.ingest_text(text)

        assert first.positions_written == 1
        assert len(await _stored_positions(bd_session)) == 1


# ── the export window is not the whole history ──────────────────────────────
#
# The EA exports a trailing window (`InpLookbackDays`, 365 by default), so an
# export is a slice and not the account. A position derived from one slice must
# never be allowed to overwrite what a wider slice already established.


class TestNarrowedExport:
    async def test_a_later_narrower_export_does_not_rewrite_a_stored_position(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        entry = _deal_row(
            ticket=1, position_id=920, volume=1.0, price=3300.0,
            time_server="2026.08.09 10:00:00",
        )
        exit_ = _deal_row(
            ticket=2, position_id=920, entry=1, entry_name="DEAL_ENTRY_OUT",
            deal_type=1, type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
            profit=100.0, time_server="2026.08.09 11:00:00",
        )

        await ingestor.ingest_text(_export(rows=[entry, exit_]))
        # The window slides forward and the opening fill ages out of it. The
        # deal is still in the database; only this file has stopped carrying it.
        await ingestor.ingest_text(_export(rows=[exit_]))

        position = (await _stored_positions(bd_session))[0]
        assert position.direction == "long"
        assert float(position.avg_entry_price) == pytest.approx(3300.0)
        assert float(position.entry_volume) == pytest.approx(1.0)

    async def test_a_scale_in_split_across_two_exports_accumulates(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)

        # 1 lot at 3300, then 3 more at 3320, arriving in separate exports. The
        # second export's batch looks complete on its own, because it does carry
        # an opening fill, so refusing to invent a position is not enough here:
        # the derivation has to read what is already stored. Batch-only gives
        # 3 lots at 3320. The truth is 4 lots at 3315.
        await ingestor.ingest_text(
            _export(rows=[_deal_row(ticket=1, position_id=922, volume=1.0,
                                    price=3300.0,
                                    time_server="2026.08.09 10:00:00")])
        )
        await ingestor.ingest_text(
            _export(rows=[_deal_row(ticket=2, position_id=922, volume=3.0,
                                    price=3320.0,
                                    time_server="2026.08.09 11:00:00")])
        )

        position = (await _stored_positions(bd_session))[0]
        assert float(position.entry_volume) == pytest.approx(4.0)
        assert float(position.avg_entry_price) == pytest.approx(3315.0)

    def test_a_group_with_no_opening_fill_is_not_invented(self):
        from booksmart.journal.positions import derive_positions

        # Taking direction from a closing fill inverts it, and taking the entry
        # price from one reports the exit as the entry. Refusing to emit is the
        # only honest answer: the deals are stored either way.
        deals = _parsed(
            _deal_row(ticket=2, position_id=921, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
                      profit=100.0),
        )

        assert derive_positions(deals) == []


# ── recovering from a wrong zone ────────────────────────────────────────────
#
# Storing `ts_raw` makes a wrong timezone a recompute rather than a re-export,
# but only if something can actually perform the recompute. Without this, the
# raw clock survives in the table and there is no supported way to act on it.


class TestRebuild:
    async def test_a_corrected_timezone_recomputes_deals_and_positions(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor
        from booksmart.journal.rebuild import rebuild_journal
        from booksmart.journal.repository import JournalRepository

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        await ingestor.ingest_text(
            _export(
                rows=[
                    _deal_row(ticket=1, position_id=930, volume=1.0, price=3300.0,
                              time_server="2026.08.09 10:00:00"),
                    _deal_row(ticket=2, position_id=930, entry=1,
                              entry_name="DEAL_ENTRY_OUT", deal_type=1,
                              type_name="DEAL_TYPE_SELL", volume=1.0,
                              price=3310.0, profit=100.0,
                              time_server="2026.08.09 11:00:00"),
                ]
            )
        )

        # Ingested as Europe/Athens, +3 in August: 10:00 server is 07:00Z.
        assert _as_utc((await _stored_deals(bd_session))[0].ts).hour == 7

        # The broker turns out to run Europe/London, +1 in August. The raw
        # clock never moved, so this is arithmetic on what is already stored.
        repository = JournalRepository(session_factory=bd_session.get_bd_session)
        result = await rebuild_journal(
            repository=repository,
            account="3120445",
            timezone_name="Europe/London",
        )

        assert result.deals_updated == 2
        assert result.positions_written == 1

        deals = await _stored_deals(bd_session)
        assert _as_utc(deals[0].ts).hour == 9  # 10:00 London is 09:00Z
        assert deals[0].offset_applied_seconds == 3600
        # ts_raw is the broker's own clock and must survive untouched, or the
        # next correction has nothing left to work from.
        assert deals[0].ts_raw.hour == 10

        position = (await _stored_positions(bd_session))[0]
        assert _as_utc(position.opened_at).hour == 9
        assert _as_utc(position.closed_at).hour == 10

    async def test_rebuilding_with_no_timezone_is_refused(self, bd_session):
        from booksmart.journal.normalize import TimezoneNotConfigured
        from booksmart.journal.rebuild import rebuild_journal
        from booksmart.journal.repository import JournalRepository

        repository = JournalRepository(session_factory=bd_session.get_bd_session)

        with pytest.raises(TimezoneNotConfigured):
            await rebuild_journal(
                repository=repository, account="3120445", timezone_name=""
            )


# ── what the two-leg review found, 2026-08-10 ───────────────────────────────
#
# Two independent Opus reviews of this package, blind to each other. Every test
# below pins a defect one of them reproduced by running code. They are grouped
# by the defect rather than by module, because several span the parser, the
# derivation and the store at once.


class TestARefusedGroupLeavesNoStaleRow:
    """Refusing to derive a row only helps if no row is there already.

    ``upsert_positions`` writes and never deletes, so "no row is better than a
    wrong row" held only for a group that was never derivable. A group stays
    derivable right up until the deal that makes it complex arrives, which for a
    timed exporter is the ordinary case: the fills go out on one run and the
    close-by on the next.
    """

    async def test_a_group_that_turns_complex_loses_the_row_it_had(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        entry = _deal_row(ticket=1, position_id=940, volume=1.0, price=3300.0,
                          time_server="2026.08.09 10:00:00")
        exit_ = _deal_row(ticket=2, position_id=940, entry=1,
                          entry_name="DEAL_ENTRY_OUT", deal_type=1,
                          type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
                          profit=100.0, time_server="2026.08.09 11:00:00")
        closed_by = _deal_row(ticket=3, position_id=940, entry=3,
                              entry_name="DEAL_ENTRY_OUT_BY", deal_type=1,
                              type_name="DEAL_TYPE_SELL", volume=1.0,
                              price=3320.0, profit=250.0,
                              time_server="2026.08.09 12:00:00")

        first = await ingestor.ingest_text(_export(rows=[entry, exit_]))
        assert first.positions_written == 1

        second = await ingestor.ingest_text(_export(rows=[entry, exit_, closed_by]))

        assert second.positions_written == 0
        assert second.positions_removed == 1
        # The stored row said: 1-lot round trip, closed, +86. Three deals and
        # +336 of gross now exist. Leaving it is the exact wrong-row-that-looks
        # -right this refusal was written to prevent, only now it is also stale.
        assert await _stored_positions(bd_session) == []
        assert len(await _stored_deals(bd_session)) == 3

    async def test_the_removal_cannot_reach_a_position_the_export_never_named(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        other = [
            _deal_row(ticket=1, position_id=941, volume=1.0, price=3300.0,
                      time_server="2026.08.09 10:00:00"),
            _deal_row(ticket=2, position_id=941, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
                      profit=100.0, time_server="2026.08.09 11:00:00"),
        ]
        subject = [
            _deal_row(ticket=3, position_id=942, volume=1.0, price=3300.0,
                      time_server="2026.08.09 10:00:00"),
            _deal_row(ticket=4, position_id=942, entry=3,
                      entry_name="DEAL_ENTRY_OUT_BY", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, price=3320.0,
                      profit=200.0, time_server="2026.08.09 12:00:00"),
        ]

        await ingestor.ingest_text(_export(rows=other))
        # A second export naming only 942. Deleting anything outside the ids
        # this run actually considered would take 941 with it.
        await ingestor.ingest_text(_export(rows=subject))

        stored = await _stored_positions(bd_session)
        assert [p.position_id for p in stored] == [941]

    async def test_a_rebuild_also_removes_a_row_it_can_no_longer_derive(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor
        from booksmart.journal.rebuild import rebuild_journal
        from booksmart.journal.repository import JournalRepository

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        await ingestor.ingest_text(
            _export(
                rows=[
                    _deal_row(ticket=1, position_id=950, volume=1.0, price=3300.0,
                              time_server="2026.08.09 10:00:00"),
                    _deal_row(ticket=2, position_id=950, entry=1,
                              entry_name="DEAL_ENTRY_OUT", deal_type=1,
                              type_name="DEAL_TYPE_SELL", volume=1.0,
                              price=3310.0, profit=100.0,
                              time_server="2026.08.09 11:00:00"),
                ]
            )
        )
        assert len(await _stored_positions(bd_session)) == 1

        repository = JournalRepository(session_factory=bd_session.get_bd_session)
        # Written straight through the repository, which is how this state
        # exists at all: the row predates the deal that invalidates it. The
        # rebuild is the recovery path, so it has to stand on its own here
        # rather than rely on an ingest having cleaned up first.
        await repository.upsert_deals(
            _parsed(
                _deal_row(ticket=3, position_id=950, entry=3,
                          entry_name="DEAL_ENTRY_OUT_BY", deal_type=1,
                          type_name="DEAL_TYPE_SELL", volume=1.0, price=3320.0,
                          profit=250.0, time_server="2026.08.09 12:00:00")
            )
        )

        result = await rebuild_journal(
            repository=repository,
            account="3120445",
            timezone_name="Europe/Athens",
        )

        assert result.positions_removed == 1
        assert await _stored_positions(bd_session) == []


class TestAGroupThatClosesMoreThanItOpened:
    def test_it_is_refused_rather_than_averaged_over_what_survived(self):
        from booksmart.journal.positions import derive_positions

        # 1 lot at 3300 and 3 at 3320 were opened, and 4 were closed at 3400.
        # The 1-lot fill has aged out of the export window. The `incomplete`
        # guard catches a group with NO opening fill and this group has one, so
        # it derives: entry 3 lots at 3320, closed 4, is_open False, closed_at
        # set. It reads as an ordinary completed trade at +80 a lot when the
        # truth is +85. closed_volume > entry_volume is arithmetically
        # impossible and is computed two lines from where the row is built.
        deals = _parsed(
            _deal_row(ticket=2, position_id=960, volume=3.0, price=3320.0,
                      time_server="2026.08.09 10:30:00"),
            _deal_row(ticket=3, position_id=960, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=4.0, price=3400.0,
                      profit=320.0, time_server="2026.08.09 11:00:00"),
        )

        assert derive_positions(deals) == []

    def test_closing_exactly_what_was_opened_still_derives(self):
        from booksmart.journal.positions import derive_positions

        # The control, built from the same producer as the arm above and
        # differing only in the volume that makes the group impossible. Without
        # it, a guard that refused every group would pass the test above.
        deals = _parsed(
            _deal_row(ticket=2, position_id=962, volume=4.0, price=3320.0,
                      time_server="2026.08.09 10:30:00"),
            _deal_row(ticket=3, position_id=962, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=4.0, price=3400.0,
                      profit=320.0, time_server="2026.08.09 11:00:00"),
        )

        position = derive_positions(deals)[0]
        assert position.is_open is False
        assert position.closed_volume == pytest.approx(4.0)


class TestMoneyBookedOffTheFills:
    def test_commission_charged_as_its_own_deal_reaches_net_profit(self):
        from booksmart.journal.positions import derive_positions

        # Brokers use one of two booking schemes and they are alternatives, not
        # both. One puts commission on the trade legs, leaving no type-7 deal at
        # all. The other leaves the legs at zero and charges it as its own deal
        # against the position. Under the second, dropping the type-7 row from
        # the totals overstates every trade by the full commission, which on
        # gold is about 7 dollars a lot round turn: a systematic bias in the
        # operator's own performance record, in the flattering direction.
        #
        # Folding is safe under both, because no broker charges twice.
        deals = _parsed(
            _deal_row(ticket=1, position_id=961, volume=1.0, price=3300.0,
                      commission=0.0),
            _deal_row(ticket=2, position_id=961, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
                      commission=0.0, profit=100.0,
                      time_server="2026.08.09 11:00:00"),
            _deal_row(ticket=3, position_id=961, deal_type=7,
                      type_name="DEAL_TYPE_COMMISSION", volume=0.0, price=0.0,
                      commission=-14.0, time_server="2026.08.09 11:00:01"),
        )

        position = derive_positions(deals)[0]

        assert position.commission == pytest.approx(-14.0)
        assert position.net_profit == pytest.approx(86.0)
        # Money only. It is a charge, not a fill, so it must not become a
        # phantom deal, set the direction, or move a volume.
        assert position.deal_count == 2
        assert position.entry_volume == pytest.approx(1.0)

    def test_a_money_deal_with_nothing_on_it_changes_nothing(self):
        from booksmart.journal.positions import derive_positions

        # The control. A type-7 row carrying no money must leave every total
        # exactly where it was, or "fold the money in" would be indistinguishable
        # from "fold anything attached in".
        deals = _parsed(
            _deal_row(ticket=1, position_id=963, volume=1.0, price=3300.0,
                      commission=-7.0),
            _deal_row(ticket=2, position_id=963, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
                      commission=-7.0, profit=100.0,
                      time_server="2026.08.09 11:00:00"),
            _deal_row(ticket=3, position_id=963, deal_type=7,
                      type_name="DEAL_TYPE_COMMISSION", volume=0.0, price=0.0,
                      commission=0.0, time_server="2026.08.09 11:00:01"),
        )

        position = derive_positions(deals)[0]
        assert position.commission == pytest.approx(-14.0)
        assert position.net_profit == pytest.approx(86.0)


class TestRebuildRepairsTheOtherSilentFailure:
    """The symbol map is the second thing the design says a hand edit can fix.

    ``rebuild`` exists because the export is a trailing window, so a wrong
    timezone has to be repairable by arithmetic on stored rows rather than by a
    re-export nobody can obtain. The identical argument applies to the symbol
    map, and the identical raw material is stored.
    """

    async def test_a_corrected_symbol_map_reaches_deals_already_stored(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor
        from booksmart.journal.rebuild import rebuild_journal
        from booksmart.journal.repository import JournalRepository

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        await ingestor.ingest_text(
            _export(
                rows=[
                    _deal_row(ticket=1, position_id=970, symbol="XAUUSD.raw",
                              volume=1.0, price=3300.0,
                              time_server="2026.08.09 10:00:00"),
                    _deal_row(ticket=2, position_id=970, symbol="XAUUSD.raw",
                              entry=1, entry_name="DEAL_ENTRY_OUT", deal_type=1,
                              type_name="DEAL_TYPE_SELL", volume=1.0,
                              price=3310.0, profit=100.0,
                              time_server="2026.08.09 11:00:00"),
                ]
            )
        )
        assert (await _stored_deals(bd_session))[0].product is None

        repository = JournalRepository(session_factory=bd_session.get_bd_session)
        await repository.upsert_symbol_map({"XAUUSD.raw": "GC"})

        result = await rebuild_journal(
            repository=repository,
            account="3120445",
            timezone_name="Europe/Athens",
        )

        assert result.symbols_remapped == 2
        assert (await _stored_deals(bd_session))[0].product == "GC"
        assert (await _stored_positions(bd_session))[0].product == "GC"


class TestTheUnmeasuredConversionWarning:
    """The warning that says which conversions the export did not measure.

    It is the only runtime signal that a timestamp rested on the configured
    zone's daylight-saving rules rather than on something checked, so it has to
    fire when that is true and stay silent when it is not.
    """

    def test_clock_jitter_is_not_reported_as_a_daylight_saving_conversion(
        self, caplog
    ):
        import logging

        from booksmart.journal.normalize import normalize_deals
        from booksmart.journal.parser import parse_export

        # 10798 rather than 10800: the EA derives the offset from the last quote
        # it received, so a couple of seconds of lag is ordinary and is exactly
        # what `check_timezone`'s 300 second tolerance exists to absorb. Both
        # deals are in August, on the same side of every change in Athens.
        export = parse_export(
            _export(
                gmt_offset_seconds=10798,
                rows=[
                    _deal_row(ticket=1, time_server="2026.08.09 10:00:00"),
                    _deal_row(ticket=2, time_server="2026.08.09 11:00:00"),
                ],
            )
        )

        with caplog.at_level(logging.WARNING, logger="booksmart.journal.normalize"):
            normalize_deals(
                export,
                timezone_name="Europe/Athens",
                symbol_map={"XAUUSD.pro": "GC"},
            )

        assert "journal.offset_not_measured" not in caplog.text

    def test_a_deal_on_the_other_side_of_a_change_is_reported(self, caplog):
        import logging

        from booksmart.journal.normalize import normalize_deals
        from booksmart.journal.parser import parse_export

        # Exported in August at +3, with a deal from January at +2. That deal's
        # conversion rests on Athens sharing the broker's daylight-saving rules,
        # which one reading at one instant cannot establish.
        export = parse_export(
            _export(
                gmt_offset_seconds=10800,
                rows=[
                    _deal_row(ticket=1, time_server="2026.08.09 10:00:00"),
                    _deal_row(ticket=2, time_server="2026.01.15 10:00:00"),
                ],
            )
        )

        with caplog.at_level(logging.WARNING, logger="booksmart.journal.normalize"):
            normalize_deals(
                export,
                timezone_name="Europe/Athens",
                symbol_map={"XAUUSD.pro": "GC"},
            )

        assert "journal.offset_not_measured" in caplog.text
        assert "deals=1 of 2" in caplog.text

    def test_a_whole_hour_of_disagreement_is_still_refused(self):
        from booksmart.journal.normalize import TimezoneMismatch, check_timezone

        # The tolerance absorbs quote lag and must not grow to absorb a
        # daylight-saving error, which is the failure the module names as most
        # likely and is exactly one hour.
        with pytest.raises(TimezoneMismatch):
            check_timezone(
                timezone_name="Europe/Athens",
                server_time=_naive("2026-08-09T18:40:00"),
                recorded_offset_seconds=10800 - 3600,
            )


class TestExitOrderComesFromTheClock:
    def test_the_close_reason_does_not_depend_on_the_order_deals_arrive_in(self):
        from booksmart.journal.positions import derive_positions

        # Two exits in the same second, a take-profit at .100 and a stop at
        # .500. Sorting on `ts` alone leaves the tie to input order, which for
        # the stored path is a result set with no ORDER BY. `time_msc` is
        # parsed and stored precisely so this is decidable.
        take_profit = _deal_row(
            ticket=2, position_id=980, entry=1, entry_name="DEAL_ENTRY_OUT",
            deal_type=1, type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
            profit=100.0, reason=3, reason_name="DEAL_REASON_TP",
            time_server="2026.08.09 11:00:00", time_msc=1754733600100,
        )
        stop = _deal_row(
            ticket=3, position_id=980, entry=1, entry_name="DEAL_ENTRY_OUT",
            deal_type=1, type_name="DEAL_TYPE_SELL", volume=1.0, price=3290.0,
            profit=-100.0, reason=4, reason_name="DEAL_REASON_SL",
            time_server="2026.08.09 11:00:00", time_msc=1754733600500,
        )
        entry = _deal_row(ticket=1, position_id=980, volume=2.0, price=3300.0,
                          time_server="2026.08.09 10:00:00")

        one_way = derive_positions(_parsed(entry, take_profit, stop))[0]
        other_way = derive_positions(_parsed(entry, stop, take_profit))[0]

        assert one_way.close_reason == other_way.close_reason == 4
        assert one_way.close_reason_name == "DEAL_REASON_SL"


class TestIngestFileReadsWhatTheEaActuallyWrites:
    async def test_a_file_in_the_brokers_ansi_codepage_is_read(
        self, bd_session, tmp_path
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        # The EA opens with FILE_ANSI, which is the system codepage and not
        # UTF-8. Nothing has covered `ingest_file` at all, so the one method the
        # operator actually invokes was untested end to end.
        text = _export(rows=[_deal_row(comment="cloture anticipee")]).replace(
            "company=ACG Markets Ltd", "company=Societe Generale"
        ).replace("Societe", "Société").replace("cloture", "clôture")

        target = tmp_path / "TradesExport.csv"
        target.write_bytes(text.encode("cp1252"))

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        result = await ingestor.ingest_file(target)

        assert result.deals_written == 1
        assert (await _stored_deals(bd_session))[0].comment == "clôture anticipee"

    async def test_an_empty_export_path_is_refused(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        # `Path("")` is `.`, which is truthy, so the guard as written could
        # never fire and the operator got a PermissionError on a directory.
        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)

        with pytest.raises(ValueError, match="JOURNAL_EXPORT_PATH"):
            await ingestor.ingest_file()


class TestWhatTheOperatorIsToldToMap:
    async def test_a_deposit_is_not_reported_as_an_unmapped_symbol(self, bd_session):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        # Balance deals carry a blank DEAL_SYMBOL, and every MT5 account opens
        # with one, so this reaches the first real run: the script prints an
        # empty name and invites the operator to map a symbol that does not
        # exist.
        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        result = await ingestor.ingest_text(
            _export(
                rows=[
                    _deal_row(ticket=1, position_id=0, deal_type=2,
                              type_name="DEAL_TYPE_BALANCE", symbol="",
                              volume=0.0, price=0.0, profit=25000.0),
                    _deal_row(ticket=2, position_id=990, volume=1.0, price=3300.0),
                ]
            )
        )

        assert result.unmapped_symbols == ()


class TestTheSymbolJoinIsAppliedNotJustRecorded:
    async def test_a_mapped_symbol_reaches_the_stored_deal_and_position(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor

        # The positive control the suite was missing. Everything else checks
        # that the map LOADS and that an unmapped symbol stores NULL, so
        # replacing the lookup with a constant None passed the whole suite:
        # every trade lands with no product, the phase 4 join has nothing to
        # work on, and nothing goes red.
        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        await ingestor.ingest_text(
            _export(
                rows=[
                    _deal_row(ticket=1, position_id=991, volume=1.0, price=3300.0,
                              time_server="2026.08.09 10:00:00"),
                    _deal_row(ticket=2, position_id=991, entry=1,
                              entry_name="DEAL_ENTRY_OUT", deal_type=1,
                              type_name="DEAL_TYPE_SELL", volume=1.0,
                              price=3310.0, profit=100.0,
                              time_server="2026.08.09 11:00:00"),
                ]
            )
        )

        assert (await _stored_deals(bd_session))[0].product == "GC"
        assert (await _stored_positions(bd_session))[0].product == "GC"


class TestARefusalIsAudible:
    """A skip writes nothing, so the log line is the operator's only notice.

    The module docstring says such a group is "skipped, loudly". Nothing used
    caplog, so silencing every one of these left the suite green.
    """

    def test_a_group_with_no_opening_fill_says_so(self, caplog):
        import logging

        from booksmart.journal.positions import derive_positions

        deals = _parsed(
            _deal_row(ticket=2, position_id=992, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
                      profit=100.0),
        )

        with caplog.at_level(logging.WARNING, logger="booksmart.journal.positions"):
            derive_positions(deals)

        assert "journal.position_without_opening_fill" in caplog.text
        assert "992" in caplog.text

    def test_a_complex_group_says_so(self, caplog):
        import logging

        from booksmart.journal.positions import derive_positions

        deals = _parsed(
            _deal_row(ticket=1, position_id=993, volume=1.0, price=3300.0),
            _deal_row(ticket=2, position_id=993, entry=3,
                      entry_name="DEAL_ENTRY_OUT_BY", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
                      profit=100.0, time_server="2026.08.09 11:00:00"),
        )

        with caplog.at_level(logging.WARNING, logger="booksmart.journal.positions"):
            derive_positions(deals)

        assert "journal.position_with_complex_entry" in caplog.text
        assert "993" in caplog.text

    def test_a_trade_with_no_position_id_says_so(self, caplog):
        import logging

        from booksmart.journal.positions import derive_positions

        deals = _parsed(
            _deal_row(ticket=1, position_id=0, volume=1.0, price=3300.0),
        )

        with caplog.at_level(logging.WARNING, logger="booksmart.journal.positions"):
            derive_positions(deals)

        assert "journal.trade_without_position_id" in caplog.text

    def test_a_clipped_group_says_so(self, caplog):
        import logging

        from booksmart.journal.positions import derive_positions

        deals = _parsed(
            _deal_row(ticket=2, position_id=994, volume=3.0, price=3320.0),
            _deal_row(ticket=3, position_id=994, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=4.0, price=3400.0,
                      profit=320.0, time_server="2026.08.09 11:00:00"),
        )

        with caplog.at_level(logging.WARNING, logger="booksmart.journal.positions"):
            derive_positions(deals)

        assert "journal.position_closing_more_than_it_opened" in caplog.text
        assert "994" in caplog.text


class TestThingsMeasuredInLots:
    def test_a_fraction_of_a_lot_still_open_keeps_the_position_open(self):
        from booksmart.journal.positions import derive_positions

        # The direction of the is_open comparison is pinned elsewhere; its
        # magnitude was not, so a tolerance of half a lot stored a position with
        # 0.4 lots running as closed, with a closed_at and a close_reason.
        deals = _parsed(
            _deal_row(ticket=1, position_id=995, volume=1.0, price=3300.0),
            _deal_row(ticket=2, position_id=995, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=0.6, price=3310.0,
                      profit=60.0, time_server="2026.08.09 11:00:00"),
        )

        position = derive_positions(deals)[0]

        assert position.is_open is True
        assert position.closed_at is None
        assert position.close_reason is None

    def test_opened_at_is_the_first_fill_of_a_scaled_entry(self):
        from booksmart.journal.positions import derive_positions

        # The timestamp the phase 4 context join would read. Taking it from the
        # last add reports the trade as opened into a regime it was already in.
        deals = _parsed(
            _deal_row(ticket=1, position_id=996, volume=1.0, price=3300.0,
                      time_server="2026.08.09 10:00:00"),
            _deal_row(ticket=2, position_id=996, volume=3.0, price=3320.0,
                      time_server="2026.08.09 10:45:00"),
        )

        position = derive_positions(deals)[0]

        assert _as_utc(position.opened_at).hour == 7  # 10:00 Athens is 07:00Z


class TestTwoAccountsDoNotShareAPosition:
    async def test_a_position_id_is_only_grouped_within_its_own_account(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor
        from booksmart.journal.repository import JournalRepository

        # MT5 numbers positions per account, so the same id in two accounts is
        # ordinary rather than exotic. Nothing exercised more than one account,
        # so dropping the account filter from the load changed nothing visible.
        repo = JournalRepository(session_factory=bd_session.get_bd_session)
        mine = JournalIngestor(
            config=JournalConfig(account="3120445",
                                 server_timezone="Europe/Athens", export_path=""),
            repository=repo,
        )
        theirs = JournalIngestor(
            config=JournalConfig(account="7654321",
                                 server_timezone="Europe/Athens", export_path=""),
            repository=repo,
        )

        pair = [
            _deal_row(ticket=1, position_id=997, volume=1.0, price=3300.0,
                      time_server="2026.08.09 10:00:00"),
            _deal_row(ticket=2, position_id=997, entry=1,
                      entry_name="DEAL_ENTRY_OUT", deal_type=1,
                      type_name="DEAL_TYPE_SELL", volume=1.0, price=3310.0,
                      profit=100.0, time_server="2026.08.09 11:00:00"),
        ]
        await mine.ingest_text(_export(account="3120445", rows=pair))
        await theirs.ingest_text(
            _export(
                account="7654321",
                rows=[
                    _deal_row(ticket=3, position_id=997, volume=5.0, price=1000.0,
                              time_server="2026.08.09 10:00:00"),
                    _deal_row(ticket=4, position_id=997, entry=1,
                              entry_name="DEAL_ENTRY_OUT", deal_type=1,
                              type_name="DEAL_TYPE_SELL", volume=5.0,
                              price=1010.0, profit=500.0,
                              time_server="2026.08.09 11:00:00"),
                ],
            )
        )

        stored = sorted(
            await _stored_positions(bd_session), key=lambda p: p.account
        )
        assert [p.account for p in stored] == ["3120445", "7654321"]
        assert float(stored[0].entry_volume) == pytest.approx(1.0)
        assert float(stored[1].entry_volume) == pytest.approx(5.0)


class TestNothingIsWrittenBeforeARejectingCheck:
    async def test_a_disagreeing_zone_does_not_even_seed_the_symbol_map(
        self, bd_session
    ):
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor
        from booksmart.journal.normalize import TimezoneMismatch
        from booksmart.journal.repository import JournalRepository

        # The module docstring's central claim, and the invariant a reader
        # relies on. The seed ran before the timezone check, so a rejected file
        # left three rows behind. Benign rows, but the claim was false.
        ingestor = JournalIngestor(
            config=JournalConfig(account="3120445",
                                 server_timezone="Europe/London", export_path=""),
            repository=JournalRepository(session_factory=bd_session.get_bd_session),
        )

        with pytest.raises(TimezoneMismatch):
            await ingestor.ingest_text(_export(gmt_offset_seconds=10800))

        repo = JournalRepository(session_factory=bd_session.get_bd_session)
        assert await repo.load_symbol_map() == {}


class TestARebuildSaysWhichRowsItTouched:
    async def test_derived_at_moves_when_a_position_is_rebuilt(
        self, bd_session, monkeypatch
    ):
        from datetime import datetime, timedelta, timezone
        from itertools import count

        from booksmart.journal import models
        from booksmart.journal.config import JournalConfig
        from booksmart.journal.ingest import JournalIngestor
        from booksmart.journal.rebuild import rebuild_journal
        from booksmart.journal.repository import JournalRepository

        # `default=` is insert-only and merge issues an UPDATE, so the one
        # column that identifies rows a rebuild moved stayed frozen at first
        # derivation.
        # The clock is driven, not waited on: this host advances datetime.now
        # in steps of up to 16 ms, so two real writes share a stamp (D522).
        ticks = count()
        monkeypatch.setattr(
            models,
            "_now",
            lambda: datetime(2026, 8, 9, 12, tzinfo=timezone.utc)
            + timedelta(seconds=next(ticks)),
        )

        ingestor = _ingestor(bd_session, JournalConfig, JournalIngestor)
        await ingestor.ingest_text(
            _export(
                rows=[
                    _deal_row(ticket=1, position_id=998, volume=1.0, price=3300.0,
                              time_server="2026.08.09 10:00:00"),
                    _deal_row(ticket=2, position_id=998, entry=1,
                              entry_name="DEAL_ENTRY_OUT", deal_type=1,
                              type_name="DEAL_TYPE_SELL", volume=1.0,
                              price=3310.0, profit=100.0,
                              time_server="2026.08.09 11:00:00"),
                ]
            )
        )
        first = (await _stored_positions(bd_session))[0].derived_at

        await rebuild_journal(
            repository=JournalRepository(session_factory=bd_session.get_bd_session),
            account="3120445",
            timezone_name="Europe/London",
        )

        position = (await _stored_positions(bd_session))[0]
        assert _as_utc(position.opened_at).hour == 9  # the rebuild did move it
        assert position.derived_at > first


# ── helpers ─────────────────────────────────────────────────────────────────


def _naive(iso: str):
    from datetime import datetime

    return datetime.fromisoformat(iso)


def _as_utc(value):
    """Read a stored timestamp as UTC.

    SQLite has no timezone type, so the test backend returns the stored UTC
    instant with its offset dropped. Attaching UTC back is a backend artifact,
    not a claim about the value: on PostgreSQL the column round-trips aware.
    """
    from datetime import timezone

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _parsed(*rows: str):
    """Parse rows into normalised deals, so position tests use the real path."""
    from booksmart.journal.normalize import normalize_deals
    from booksmart.journal.parser import parse_export

    export = parse_export(_export(rows=list(rows)))
    return normalize_deals(
        export,
        timezone_name="Europe/Athens",
        symbol_map={"XAUUSD.pro": "GC"},
    )


def _ingestor(bd_session, config_cls, ingestor_cls):
    from booksmart.journal.repository import JournalRepository

    config = config_cls(
        account="3120445",
        server_timezone="Europe/Athens",
        export_path="",
    )
    repo = JournalRepository(session_factory=bd_session.get_bd_session)
    return ingestor_cls(config=config, repository=repo)


async def _stored_deals(bd_session):
    from sqlalchemy import select

    from booksmart.journal.models import JournalDealModel

    async with bd_session.get_bd_session() as session:
        result = await session.execute(
            select(JournalDealModel).order_by(JournalDealModel.ticket)
        )
        return list(result.scalars().all())


async def _stored_positions(bd_session):
    from sqlalchemy import select

    from booksmart.journal.models import JournalPositionModel

    async with bd_session.get_bd_session() as session:
        result = await session.execute(select(JournalPositionModel))
        return list(result.scalars().all())
