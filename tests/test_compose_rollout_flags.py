"""Every staged-rollout flag is declared per product service, explicitly.

Two flags in this repo exist to roll one product at a time: `HEATMAP_STORE_ENABLED`
(A4 step 5) and `BOOK_RESEED_ENABLED` (C3 steps 12 and 13). Both default to a
value in `Settings`, and all three product services share one `.env.prod`, which
the compose file's own comment records as unable to express a one-product
rollout. So the per-service `environment:` block is the only place either flag
can be staged from.

What this pins is the OMISSION, which is the failure with no other guard on it.
A flag left out of a service falls through to the `Settings` default, and
`book_reseed_enabled` defaults to True: forgetting one line ships an untested
live-subscription lever to all three products in a single deploy, which is
exactly what step 12's "deploy one product first" exists to prevent. Nothing
else in the tree reads this file, so nothing else would notice.

It deliberately does NOT pin the VALUES. Those move at every step of a staged
rollout, and a test that had to be edited on each step would be edited without
being read.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

PRODUCT_SERVICES = ("booksmart", "booksmart-es", "booksmart-nq")
STAGED_FLAGS = ("HEATMAP_STORE_ENABLED", "BOOK_RESEED_ENABLED")


def _compose() -> dict:
    path = Path(__file__).resolve().parents[1] / "docker-compose.yml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_the_three_product_services_are_all_present() -> None:
    """A renamed or dropped service would make every case below vacuous."""
    services = _compose()["services"]
    for name in PRODUCT_SERVICES:
        assert name in services, f"{name} is not a service in docker-compose.yml"


@pytest.mark.parametrize("service", PRODUCT_SERVICES)
@pytest.mark.parametrize("flag", STAGED_FLAGS)
def test_staged_flag_is_declared_on_every_product(service: str, flag: str) -> None:
    env = _compose()["services"][service].get("environment") or {}
    assert flag in env, (
        f"{service} does not declare {flag}. It would fall through to the "
        f"Settings default, which for BOOK_RESEED_ENABLED is True, so the "
        f"next deploy rolls it to this product whether or not that was the step."
    )
    assert env[flag] in ("true", "false"), (
        f"{service}'s {flag} is {env[flag]!r}. Compose reads an unquoted YAML "
        f"boolean as true/false but pydantic wants the string, so quote it."
    )
