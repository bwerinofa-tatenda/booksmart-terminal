"""Single-user session-login auth for the WebSocket server (Phase 3).

Stdlib-only. A passphrase is verified against a stored memory-hard hash
(``hashlib.scrypt``) and, on success, a short-lived HMAC-signed session token is
issued. The browser presents that token (never the passphrase) on the WS
handshake, where it is verified before the socket opens.

scrypt is used instead of argon2id to avoid adding a compiled C-extension
dependency (argon2-cffi): both are memory-hard password KDFs and scrypt ships in
the standard library. Tokens are signed with ``WS_AUTH_SECRET``.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
import time

# scrypt cost parameters. N must be a power of 2. These are comfortably strong
# for an interactive single-user login while bounding memory at ~16 MiB
# (128 * N * r); maxmem is given headroom so OpenSSL never rejects the call.
_SCRYPT_N = 2**14
_SCRYPT_R = 8
_SCRYPT_P = 1
_SCRYPT_DKLEN = 32
_HASH_SCHEME = "scrypt"


def _maxmem(n: int, r: int) -> int:
    return 128 * n * r * 2


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64d(text: str) -> bytes:
    padding = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + padding)


def hash_passphrase(passphrase: str, *, salt: bytes | None = None) -> str:
    """Return an encoded scrypt hash ``scrypt$N$r$p$<salt>$<dk>`` (base64url).

    Run this once (e.g. in a REPL) to produce the ``WS_AUTH_PASSPHRASE_HASH``
    env value. The passphrase itself is never stored.
    """
    if salt is None:
        salt = secrets.token_bytes(16)
    dk = hashlib.scrypt(
        passphrase.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        maxmem=_maxmem(_SCRYPT_N, _SCRYPT_R),
        dklen=_SCRYPT_DKLEN,
    )
    return f"{_HASH_SCHEME}${_SCRYPT_N}${_SCRYPT_R}${_SCRYPT_P}${_b64e(salt)}${_b64e(dk)}"


def verify_passphrase(passphrase: str, encoded_hash: str) -> bool:
    """Constant-time verify a passphrase against an encoded scrypt hash.

    Returns False (never raises) on any malformed hash so callers can treat a
    bad config the same as a wrong passphrase.
    """
    try:
        scheme, n_s, r_s, p_s, salt_s, dk_s = encoded_hash.split("$")
        if scheme != _HASH_SCHEME:
            return False
        n, r, p = int(n_s), int(r_s), int(p_s)
        salt = _b64d(salt_s)
        expected = _b64d(dk_s)
        computed = hashlib.scrypt(
            passphrase.encode("utf-8"),
            salt=salt,
            n=n,
            r=r,
            p=p,
            maxmem=_maxmem(n, r),
            dklen=len(expected),
        )
        return hmac.compare_digest(computed, expected)
    except (ValueError, TypeError):
        return False


def issue_session_token(
    secret: str, ttl_seconds: int = 12 * 3600, *, now: float | None = None
) -> str:
    """Issue an HMAC-SHA256-signed session token carrying issued/expiry claims.

    Format: ``<base64url(payload json)>.<base64url(hmac)>``.
    """
    issued = int(now if now is not None else time.time())
    payload = {"iat": issued, "exp": issued + int(ttl_seconds)}
    payload_b = _b64e(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    sig = hmac.new(
        secret.encode("utf-8"), payload_b.encode("ascii"), hashlib.sha256
    ).digest()
    return f"{payload_b}.{_b64e(sig)}"


def verify_session_token(token: str, secret: str, *, now: float | None = None) -> bool:
    """Verify a session token's HMAC signature and expiry (constant-time).

    Returns False (never raises) on any malformed/tampered/expired token.
    """
    try:
        payload_b, sig_b = token.split(".")
        expected_sig = hmac.new(
            secret.encode("utf-8"), payload_b.encode("ascii"), hashlib.sha256
        ).digest()
        if not hmac.compare_digest(_b64d(sig_b), expected_sig):
            return False
        payload = json.loads(_b64d(payload_b))
        exp = int(payload.get("exp", 0))
        current = now if now is not None else time.time()
        return current < exp
    except (ValueError, TypeError, KeyError):
        return False


class LoginRateLimiter:
    """Per-IP login rate-limiting with exponential backoff/lockout.

    Up to ``free_attempts`` consecutive failures are allowed; each further
    failure locks that IP for ``base_lockout * 2**(extra-1)`` seconds (capped at
    ``max_lockout``). A success clears the IP's counter.
    """

    def __init__(
        self,
        *,
        free_attempts: int = 3,
        base_lockout: float = 5.0,
        max_lockout: float = 900.0,
    ) -> None:
        self._free = free_attempts
        self._base = base_lockout
        self._max = max_lockout
        self._failures: dict[str, int] = {}
        self._locked_until: dict[str, float] = {}

    def is_locked(self, ip: str, *, now: float | None = None) -> bool:
        current = now if now is not None else time.time()
        return current < self._locked_until.get(ip, 0.0)

    def record_failure(self, ip: str, *, now: float | None = None) -> None:
        current = now if now is not None else time.time()
        count = self._failures.get(ip, 0) + 1
        self._failures[ip] = count
        if count > self._free:
            backoff = min(self._base * (2 ** (count - self._free - 1)), self._max)
            self._locked_until[ip] = current + backoff

    def record_success(self, ip: str) -> None:
        self._failures.pop(ip, None)
        self._locked_until.pop(ip, None)
