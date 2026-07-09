"""OIC login and bearer token management for iVolatility API."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

import httpx

logger = logging.getLogger(__name__)

OIC_LOGIN_URL = "https://www.optionseducation.org/api/account/login"


class OICAuth:
    """Manages OIC login and bearer token lifecycle.

    Tokens are JWTs; this class handles:
    - Initial login
    - Token refresh before expiry (60s buffer)
    - Retry on network/auth errors
    """

    def __init__(self, email: str, password: str, user_id: str = "OIC_test") -> None:
        self.email = email
        self.password = password
        self.user_id = user_id
        self._token: str | None = None
        self._expires_at: datetime | None = None

    async def get_token(self) -> str:
        """Return a valid bearer token, refreshing if needed."""
        if self._token and self._expires_at:
            buffer = 60  # seconds before expiry
            if datetime.now(timezone.utc).timestamp() < (self._expires_at.timestamp() - buffer):
                return self._token

        await self._login()
        return self._token

    async def _login(self) -> None:
        """Authenticate with OIC and extract bearer token."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            for attempt in range(3):
                try:
                    resp = await client.post(
                        OIC_LOGIN_URL,
                        json={"email": self.email, "password": self.password},
                    )
                    if resp.status_code == 200:
                        data = resp.json()
                        self._token = data.get("token") or data.get("access_token", "")
                        # Parse JWT expiry if present
                        self._parse_expiry()
                        logger.info("OIC login successful")
                        return
                    elif resp.status_code == 401:
                        logger.error("OIC login failed: invalid credentials")
                        raise ValueError("Invalid OIC credentials")
                    else:
                        logger.warning(
                            "OIC login attempt %d failed: %d",
                            attempt + 1,
                            resp.status_code,
                        )
                except httpx.RequestError as e:
                    logger.warning("OIC login network error (attempt %d): %s", attempt + 1, e)

                import asyncio

                await asyncio.sleep(5 * (attempt + 1))

        raise RuntimeError("OIC login failed after 3 attempts")

    def _parse_expiry(self) -> None:
        """Attempt to parse JWT expiry from token."""
        if not self._token:
            return
        try:
            import jwt

            payload = jwt.decode(self._token, options={"verify_signature": False})
            exp = payload.get("exp")
            if exp:
                self._expires_at = datetime.fromtimestamp(exp, tz=timezone.utc)
                logger.debug("Token expires at %s", self._expires_at)
        except Exception:
            # If we can't parse, assume 1 hour
            from datetime import timedelta

            self._expires_at = datetime.now(timezone.utc) + timedelta(hours=1)
