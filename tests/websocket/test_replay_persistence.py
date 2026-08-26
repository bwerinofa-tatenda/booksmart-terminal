"""FIX 1 (round-4): replay-state persistence.

The in-memory replay rings (``_latest_events`` / ``_history_buffers``) are the
only source of each section's last-state-before-close and die on a backend
restart. They are now persisted to ONE JSON file under ``DATA_ROOT`` (debounced,
atomic) and restored on server construction, so a reconnecting client re-sees the
flow book / tape / struct / options exactly as they were before the close.
"""

from __future__ import annotations

import asyncio
import json
import os
from collections import deque

from _events import make_episode

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import WebSocketServer


def _server() -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("test-pass"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
    )


class _FakeWS:
    def __init__(self) -> None:
        self.remote_address = ("127.0.0.1", 5555)
        self.booksmart_authenticated = True
        self.sent: list[str] = []

    async def send(self, message: str) -> None:
        self.sent.append(message)

    async def recv(self) -> str:
        await asyncio.sleep(3600)
        raise AssertionError("unreachable")


def _register(server: WebSocketServer, ws: _FakeWS) -> None:
    """Replay is enqueued rather than sent inline (single-sender discipline), so
    a client needs its replay deque + wakeup before ``_replay_buffer`` runs."""
    server._client_replay[ws] = deque()
    server._client_wakeups[ws] = asyncio.Event()


def _replayed(server: WebSocketServer, ws: _FakeWS) -> list[str]:
    return [m.message for m in server._client_replay[ws]]


def _replayed_types(server: WebSocketServer, ws: _FakeWS) -> list[str]:
    return [json.loads(m).get("eventType") for m in _replayed(server, ws)]


# ── round-trip: buffer → persist → fresh server loads → topic-filtered replay ──


async def test_persist_then_fresh_server_replays_the_frames(monkeypatch, tmp_path) -> None:
    path = str(tmp_path / "ws_replay_state.json")
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", path)

    writer = _server()
    writer._buffer_message("TRADE", json.dumps({"eventType": "TRADE", "seq": 1}))
    writer._buffer_message("TRADE", json.dumps({"eventType": "TRADE", "seq": 2}))
    writer._buffer_message("DELTA", json.dumps({"eventType": "DELTA"}))  # latest-only
    writer._buffer_message(
        "OPTIONS_LADDER", json.dumps({"eventType": "OPTIONS_LADDER"})
    )  # latest-only
    writer._write_state_file()  # flush the final debounced state

    # A brand-new server instance loads the persisted rings on construction.
    reader = _server()
    ws = _FakeWS()
    ws2 = _FakeWS()

    # Unfiltered client (never subscribed) sees every restored frame.
    _register(reader, ws)
    await reader._replay_buffer(ws)
    types = _replayed_types(reader, ws)
    assert types.count("TRADE") == 2  # both history frames restored, in order
    assert "DELTA" in types and "OPTIONS_LADDER" in types
    queued = _replayed(reader, ws)
    trades = [json.loads(m)["seq"] for m in queued if json.loads(m)["eventType"] == "TRADE"]
    assert trades == [1, 2]

    # Restored frames flow through the SAME topic filter as live-buffered ones.
    reader._client_topics[ws2] = frozenset({"TRADE", "DELTA"})
    _register(reader, ws2)
    await reader._replay_buffer(ws2)
    types2 = _replayed_types(reader, ws2)
    assert "TRADE" in types2 and "DELTA" in types2
    assert "OPTIONS_LADDER" not in types2


# ── debounce: two rapid buffers → one physical write ──────────────────────────


def test_debounced_write_collapses_rapid_buffers(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(tmp_path / "state.json"))
    server = _server()
    writes: list[int] = []
    monkeypatch.setattr(server, "_write_state_file", lambda: writes.append(1))

    server._buffer_message("TRADE", json.dumps({"eventType": "TRADE", "seq": 1}))
    server._buffer_message("TRADE", json.dumps({"eventType": "TRADE", "seq": 2}))

    assert writes == [1]  # second buffer is within the debounce window → no write


# ── malformed file → clean empty start (never crashes) ────────────────────────


def test_malformed_state_file_starts_empty(monkeypatch, tmp_path) -> None:
    path = tmp_path / "state.json"
    path.write_text("{ this is not valid json", encoding="utf-8")
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(path))

    server = _server()  # must not raise

    assert server._latest_events == {}
    assert all(len(buf) == 0 for buf in server._history_buffers.values())


def test_missing_state_file_starts_empty(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(tmp_path / "absent.json"))
    server = _server()
    assert server._latest_events == {}
    assert all(len(buf) == 0 for buf in server._history_buffers.values())


# ── atomicity: the write goes through a tmp + os.replace, never a partial ──────


async def test_write_is_atomic_no_lingering_tmp(monkeypatch, tmp_path) -> None:
    path = tmp_path / "state.json"
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(path))
    server = _server()
    server._buffer_message("TRADE", json.dumps({"eventType": "TRADE", "seq": 1}))
    server._write_state_file()

    # os.replace leaves no ``.tmp`` behind, and the served file is a COMPLETE,
    # parseable snapshot (a client only ever loads the final path, never the tmp).
    assert path.exists()
    assert not (tmp_path / "state.json.tmp").exists()
    parsed = json.loads(path.read_text(encoding="utf-8"))
    assert parsed["version"] == 1
    assert "saved_at" in parsed
    assert parsed["history_buffers"]["TRADE"] == [json.dumps({"eventType": "TRADE", "seq": 1})]

    # And a fresh server serves EXACTLY that snapshot back.
    reader = _server()
    ws = _FakeWS()
    _register(reader, ws)
    await reader._replay_buffer(ws)
    assert _replayed_types(reader, ws) == ["TRADE"]


# ── persistence stays OFF when no data volume is configured (default tests) ────


def test_persistence_disabled_without_env(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("WS_REPLAY_STATE_PATH", raising=False)
    monkeypatch.delenv("DATA_ROOT", raising=False)
    server = _server()
    assert server._replay_state_path is None
    # Buffering never touches the filesystem when persistence is disabled.
    server._buffer_message("TRADE", json.dumps({"eventType": "TRADE"}))
    assert list(tmp_path.iterdir()) == []


# ── stop() flushes the final debounced state → no last-<5s loss on restart ─────


async def test_stop_flushes_final_debounced_state(monkeypatch, tmp_path) -> None:
    path = tmp_path / "state.json"
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(path))
    server = _server()

    # Leading debounce: the first buffer writes immediately; the second lands inside the
    # 5s window and is skipped, so on disk the file still holds the FIRST value.
    server._buffer_message("DELTA", json.dumps({"eventType": "DELTA", "v": 1}))
    server._buffer_message("DELTA", json.dumps({"eventType": "DELTA", "v": 2}))
    on_disk = json.loads(path.read_text(encoding="utf-8"))
    assert on_disk["latest_events"]["DELTA"] == json.dumps({"eventType": "DELTA", "v": 1})

    # stop() flushes the final debounced state so the newest frame survives a restart.
    await server.stop()
    flushed = json.loads(path.read_text(encoding="utf-8"))
    assert flushed["latest_events"]["DELTA"] == json.dumps({"eventType": "DELTA", "v": 2})


# ── DEPTH_SNAPSHOT never drives persistence and is never persisted/restored ────


def test_depth_snapshot_does_not_drive_persistence(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(tmp_path / "state.json"))
    server = _server()
    writes: list[int] = []
    monkeypatch.setattr(server, "_write_state_file", lambda: writes.append(1))

    # The 4Hz depth tick buffers a fresh frame every 250ms forever — it must never drive
    # the debounced write (which would otherwise fire perpetually 24/7, market closed).
    server._buffer_message("DEPTH_SNAPSHOT", json.dumps({"eventType": "DEPTH_SNAPSHOT", "t": 1.0}))
    server._buffer_message("DEPTH_SNAPSHOT", json.dumps({"eventType": "DEPTH_SNAPSHOT", "t": 2.0}))
    assert writes == []

    # …but the freshest depth is still buffered for LIVE (same-process) replay.
    assert server._latest_events["DEPTH_SNAPSHOT"] == json.dumps(
        {"eventType": "DEPTH_SNAPSHOT", "t": 2.0}
    )


# ── S43: restored frames are MARKED stale; live ones are not ──────────────────


def _saved_at(path) -> float:
    return json.loads(path.read_text(encoding="utf-8"))["saved_at"]


def _marker(message: str):
    """``restored_from`` off a serialized frame, or ``None`` when unmarked."""
    return json.loads(message).get("restored_from")


async def test_restored_frames_carry_the_state_files_saved_at(monkeypatch, tmp_path) -> None:
    """The bug: a restored frame is byte-identical to a live one on the wire, so a
    Friday snapshot renders as current. Every frame that comes off disk must carry
    the file's ``saved_at`` — history ring AND latest-only alike."""
    path = tmp_path / "state.json"
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(path))

    writer = _server()
    writer._buffer_message("TRADE", json.dumps({"eventType": "TRADE", "seq": 1}))
    writer._latest_events["DELTA"] = json.dumps({"eventType": "DELTA", "cvd": 7})
    writer._write_state_file()
    saved_at = _saved_at(path)

    reader = _server()
    ws = _FakeWS()
    _register(reader, ws)
    await reader._replay_buffer(ws)

    replayed = _replayed(reader, ws)
    assert len(replayed) == 2
    assert [_marker(m) for m in replayed] == [saved_at, saved_at]
    # The marker is ADDITIVE — the frame's own payload survives the round-trip intact.
    by_type = {json.loads(m)["eventType"]: json.loads(m) for m in replayed}
    assert by_type["TRADE"]["seq"] == 1
    assert by_type["DELTA"]["cvd"] == 7


def test_live_buffered_frames_are_never_marked(monkeypatch, tmp_path) -> None:
    """Negative guard: marking happens at RESTORE, so a frame buffered live in this
    process must stay unmarked — otherwise the badge would fire on a live surface."""
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(tmp_path / "state.json"))
    server = _server()
    server._buffer_message("TRADE", json.dumps({"eventType": "TRADE", "seq": 1}))
    server._buffer_message("DELTA", json.dumps({"eventType": "DELTA"}))

    assert _marker(server._history_buffers["TRADE"][0]) is None
    assert _marker(server._latest_events["DELTA"]) is None


def test_a_live_frame_replaces_and_clears_the_marker(monkeypatch, tmp_path) -> None:
    """A restored frame is marked; the first live frame of that type overwrites the
    ring string wholesale, so the marker clears on its own and the UI goes live."""
    path = tmp_path / "state.json"
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(path))
    writer = _server()
    writer._latest_events["DELTA"] = json.dumps({"eventType": "DELTA", "v": 1})
    writer._write_state_file()

    reader = _server()
    assert _marker(reader._latest_events["DELTA"]) == _saved_at(path)  # restored → marked

    reader._buffer_message("DELTA", json.dumps({"eventType": "DELTA", "v": 2}))
    assert _marker(reader._latest_events["DELTA"]) is None  # live → clean


def test_marker_keeps_the_original_date_across_repeated_restarts(monkeypatch, tmp_path) -> None:
    """A restored frame that is re-persisted and restored AGAIN must keep the FIRST
    save's date. Re-dating it to each new ``saved_at`` would walk the reported age
    forward on every restart until a Friday snapshot claims to be minutes old."""
    path = tmp_path / "state.json"
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(path))
    writer = _server()
    writer._latest_events["DELTA"] = json.dumps({"eventType": "DELTA"})
    writer._write_state_file()
    first_saved_at = _saved_at(path)

    # Restart 1: restore → marked with the first save. Then this server persists its
    # (still un-updated) ring, and restart 2 restores that.
    second = _server()
    second._write_state_file()
    assert _saved_at(path) != first_saved_at  # the file really was re-dated…

    third = _server()
    assert _marker(third._latest_events["DELTA"]) == first_saved_at  # …the FRAME was not


def test_marker_falls_back_to_file_mtime_when_saved_at_is_absent(monkeypatch, tmp_path) -> None:
    """``saved_at`` is always written, but a truncated/hand-edited file must still
    mark: an UNMARKED restore is precisely the failure this fixes."""
    path = tmp_path / "state.json"
    path.write_text(
        json.dumps({"version": 1, "latest_events": {"DELTA": json.dumps({"eventType": "DELTA"})}}),
        encoding="utf-8",
    )
    os.utime(path, (1_600_000_000, 1_600_000_000))
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(path))

    server = _server()
    assert _marker(server._latest_events["DELTA"]) == 1_600_000_000


def test_marker_is_the_only_difference_from_the_persisted_frame(monkeypatch, tmp_path) -> None:
    """The restore re-serializes each frame ONCE; strip the marker back off and the
    bytes must equal what was persisted. Guards the round-trip against a formatting
    regression (``indent=``/``sort_keys=``) that would silently reshape every frame."""
    original = json.dumps(
        {"eventType": "SVI", "ts": 1.5, "levels": [1, 2], "note": "café", "n": None}
    )
    path = tmp_path / "state.json"
    path.write_text(
        json.dumps({"version": 1, "saved_at": 42.0, "latest_events": {"SVI": original}}),
        encoding="utf-8",
    )
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(path))

    raw = _server()._latest_events["SVI"]
    # Compare the RAW bytes: the marker is appended with default separators and the
    # original key order, nothing reformatted. `sort_keys=`/`indent=`/`ensure_ascii=False`
    # would each reshape EVERY restored frame on the wire and are invisible to a
    # parse-and-re-dump comparison.
    assert raw == json.dumps({**json.loads(original), "restored_from": 42.0})
    # …and the change is purely ADDITIVE: strip the marker and the payload is back.
    restored = json.loads(raw)
    assert restored.pop("restored_from") == 42.0
    assert json.dumps(restored) == original


def test_unparseable_frame_restores_unchanged(monkeypatch, tmp_path) -> None:
    """Unmarkable is not unservable: a ring entry that is not a JSON object rides
    through untouched instead of crashing the boot or being dropped."""
    path = tmp_path / "state.json"
    path.write_text(
        json.dumps(
            {
                "version": 1,
                "saved_at": 1.0,
                "latest_events": {"DELTA": "not json at all"},
                "history_buffers": {"TRADE": ["[1, 2]"]},  # valid JSON, not an object
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(path))

    server = _server()  # must not raise
    assert server._latest_events["DELTA"] == "not json at all"
    assert list(server._history_buffers["TRADE"]) == ["[1, 2]"]


def test_depth_snapshot_not_written_or_restored(monkeypatch, tmp_path) -> None:
    path = tmp_path / "state.json"
    monkeypatch.setenv("WS_REPLAY_STATE_PATH", str(path))
    server = _server()
    server._latest_events["DEPTH_SNAPSHOT"] = json.dumps({"eventType": "DEPTH_SNAPSHOT", "t": 1.0})
    server._latest_events["DELTA"] = json.dumps({"eventType": "DELTA"})
    server._write_state_file()

    # A restored stale depth frame would flash old walls, so it is never persisted…
    parsed = json.loads(path.read_text(encoding="utf-8"))
    assert "DEPTH_SNAPSHOT" not in parsed["latest_events"]
    assert "DELTA" in parsed["latest_events"]

    # …and a fresh server never restores it.
    reader = _server()
    assert "DEPTH_SNAPSHOT" not in reader._latest_events
    assert "DELTA" in reader._latest_events


# ── EPISODE replay class (P6) ────────────────────────────────────────────────


async def test_episode_frames_replay_in_order_on_reconnect() -> None:
    """A RING, not latest-only, and the failure it guards is silent.

    ``_buffer_message`` drops an event type that is in neither replay class
    without raising, so a tape wired everywhere else would still come back empty
    on every reconnect with nothing in a log to say why. Episodes resolve a few
    times an hour per product (P5 measured 104 rows in 9.5 hours across three),
    so latest-only would throw away all but the newest of a whole session's
    worth. REGIME_TRANSITION is the precedent at the same order of rate.
    """
    server = _server()
    server._buffer_message("EPISODE", json.dumps({"eventType": "EPISODE", "seq": 1}))
    server._buffer_message("EPISODE", json.dumps({"eventType": "EPISODE", "seq": 2}))

    ws = _FakeWS()
    _register(server, ws)
    await server._replay_buffer(ws)

    # [] means unbuffered, [2] means latest-only. Both are wrong for a tape.
    assert [json.loads(m)["seq"] for m in _replayed(server, ws)] == [1, 2]


async def test_a_published_episode_reaches_the_replay_ring() -> None:
    """The whole live seam in one arm, and it exists because a mutant survived.

    Deleting EpisodeEvent from EVENT_TYPES left every other episode test green:
    the serializer was still registered, the topic still valid, the ring still
    sized, and no frame would ever have reached a client. That is the tape going
    silently dark with nothing to grep for, so a membership assertion on the
    list is not enough - publishing the real event and reading what landed is.

    It also covers the two failures on either side of the subscription, because
    _on_event catches its own exceptions: an unregistered serializer and an
    unknown topic both end here as an empty ring rather than as a traceback.
    """
    server = _server()
    server._install_subscriptions()

    # _on_event is a coroutine handler, so publish defers it as a task.
    await server._event_bus.publish(make_episode())
    await asyncio.sleep(0)

    frames = [json.loads(m) for m in server._history_buffers["EPISODE"]]
    assert [f["eventType"] for f in frames] == ["EPISODE"]
    assert frames[0]["episode_type"] == "STOP_RUN_RECLAIM"
    assert frames[0]["verdict"] == "PROMOTED"
