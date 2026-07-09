"""Phase 3: WebSocket session-login auth primitives."""

from __future__ import annotations

from booksmart.websocket import auth


def test_passphrase_roundtrip() -> None:
    encoded = auth.hash_passphrase("correct horse battery staple")
    assert auth.verify_passphrase("correct horse battery staple", encoded) is True
    assert auth.verify_passphrase("wrong", encoded) is False


def test_verify_passphrase_rejects_malformed_hash() -> None:
    assert auth.verify_passphrase("x", "not-a-hash") is False
    assert auth.verify_passphrase("x", "") is False
    assert auth.verify_passphrase("x", "bcrypt$1$2$3$4$5") is False  # wrong scheme


def test_session_token_roundtrip_and_expiry() -> None:
    secret = "s" * 32
    token = auth.issue_session_token(secret, ttl_seconds=100, now=1000.0)
    assert auth.verify_session_token(token, secret, now=1050.0) is True
    assert auth.verify_session_token(token, secret, now=1101.0) is False  # expired


def test_session_token_rejects_tamper_and_wrong_secret() -> None:
    secret = "s" * 32
    token = auth.issue_session_token(secret, ttl_seconds=100, now=1000.0)
    assert auth.verify_session_token(token, "other-secret", now=1050.0) is False
    payload_b, sig_b = token.split(".")
    flipped = payload_b[:-1] + ("A" if payload_b[-1] != "A" else "B")
    assert auth.verify_session_token(f"{flipped}.{sig_b}", secret, now=1050.0) is False
    assert auth.verify_session_token("garbage", secret, now=1050.0) is False
    assert auth.verify_session_token("", secret, now=1050.0) is False


def test_rate_limiter_locks_after_free_attempts() -> None:
    rl = auth.LoginRateLimiter(free_attempts=3, base_lockout=10.0)
    for _ in range(3):
        rl.record_failure("1.2.3.4", now=0.0)
    assert rl.is_locked("1.2.3.4", now=0.0) is False  # 3 free attempts, not yet locked
    rl.record_failure("1.2.3.4", now=0.0)  # 4th failure -> lock
    assert rl.is_locked("1.2.3.4", now=1.0) is True
    assert rl.is_locked("1.2.3.4", now=100.0) is False  # lock window (10s) elapsed


def test_rate_limiter_success_resets() -> None:
    rl = auth.LoginRateLimiter(free_attempts=2, base_lockout=10.0)
    for _ in range(3):
        rl.record_failure("ip", now=0.0)
    assert rl.is_locked("ip", now=1.0) is True
    rl.record_success("ip")
    assert rl.is_locked("ip", now=1.0) is False


def test_rate_limiter_isolates_ips() -> None:
    rl = auth.LoginRateLimiter(free_attempts=1, base_lockout=10.0)
    rl.record_failure("a", now=0.0)
    rl.record_failure("a", now=0.0)
    assert rl.is_locked("a", now=1.0) is True
    assert rl.is_locked("b", now=1.0) is False
