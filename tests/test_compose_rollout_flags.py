"""Every staged-rollout flag is declared per product service, explicitly.

Three flags in this repo exist to roll one product at a time:
`HEATMAP_STORE_ENABLED` (A4 step 5), `BOOK_RESEED_ENABLED` (C3 steps 12 and 13)
and `ROLL_GATE_ENABLED` (the volume-crossover roll gate). All three default to a
value in `Settings`, and all three product services share one `.env.prod`, which
the compose file's own comment records as unable to express a one-product
rollout. So the per-service `environment:` block is the only place any of them
can be staged from.

What this pins is the OMISSION, which is the failure with no other guard on it.
A flag left out of a service falls through to the `Settings` default, and
`book_reseed_enabled` defaults to True: forgetting one line ships an untested
live-subscription lever to all three products in a single deploy, which is
exactly what step 12's "deploy one product first" exists to prevent. Nothing
else in the tree reads this file, so nothing else would notice.

`roll_gate_enabled` defaults to False rather than True, so its omission is
inert rather than live, and it is still pinned here: the gate moves the traded
contract, so which products carry the line is a fact worth stating explicitly
rather than leaving to a default that a later edit could flip.

It deliberately does NOT pin the VALUES. Those move at every step of a staged
rollout, and a test that had to be edited on each step would be edited without
being read.

The live column tail is a fourth staged flag and is handled separately at the
bottom, because it is the one that is deliberately NOT on every product: it is
the heatmap POC, on NQ alone. Re-review opus F2.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

PRODUCT_SERVICES = ("booksmart", "booksmart-es", "booksmart-nq")
STAGED_FLAGS = ("HEATMAP_STORE_ENABLED", "BOOK_RESEED_ENABLED", "ROLL_GATE_ENABLED")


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
        f"Settings default, and the defaults differ: BOOK_RESEED_ENABLED is "
        f"True, so its omission rolls the lever to this product whether or not "
        f"that was the step, while HEATMAP_STORE_ENABLED and ROLL_GATE_ENABLED "
        f"are False and their omission leaves the product silently unstaged."
    )
    assert env[flag] in ("true", "false"), (
        f"{service}'s {flag} is {env[flag]!r}. Compose reads an unquoted YAML "
        f"boolean as true/false but pydantic wants the string, so quote it."
    )


# ---------------------------------------------------------------------------
# The live column tail, heatmap POC Phase 2, re-review opus F2.
#
# The plan rolled this out with an .env.prod write. That file is shared by all
# three products, so it cannot express a one-product rollout at all, and it is
# the DELAYED-ACTION path (D305): a container reads env_file only at CREATE, so
# the edit sits inert for as long as the containers happen to live and then
# fires on all three at the next recreate, in a different session from the one
# that wrote it. Declaring it per service removes the hazard rather than
# mitigating it.
#
# What is pinned is the PAIRING and the FORMAT, not which products carry it,
# for the same reason the block above gives: which product is being rolled
# moves at every step.
# ---------------------------------------------------------------------------

LIVE_FLAG = "HEATMAP_LIVE_ENABLED"
LIVE_INTERVAL = "HEATMAP_SAMPLE_INTERVAL_MS"


@pytest.mark.parametrize("service", PRODUCT_SERVICES)
def test_the_live_tail_and_its_cadence_are_declared_together(service: str) -> None:
    """Two settings under D345, and half of either pair is a defect.

    A product with the flag and no interval runs the tail at the 1000 ms
    default, which is not the POC and reads as one: the frames arrive, the
    dashboard renders, and it is 1 Hz. A product with the interval and no flag
    walks the book at 20 Hz with the wire off, which is the exact cost B2 exists
    to not pay.
    """
    env = _compose()["services"][service].get("environment") or {}
    assert (LIVE_FLAG in env) == (LIVE_INTERVAL in env), (
        f"{service} declares {LIVE_FLAG in env and LIVE_FLAG or LIVE_INTERVAL} "
        f"without the other. Under D345 the wire and its cadence are separate "
        f"settings, so half a pair falls through to a default that is silent "
        f"either way: 1 Hz frames that look like the POC, or a 20 Hz book walk "
        f"with nothing on the wire."
    )


def test_exactly_one_product_carries_the_live_tail() -> None:
    """The control, and it counts rather than merely checking for one.

    Without it every case above passes on a file that omits both. Asserting
    only that SOME service carries the flag is half a control: it catches the
    rollout vanishing and misses it spreading, so a second product picking up
    the pair, which is the whole risk of a one-product rollout, passes.

    It counts instead of naming a service on purpose. Which product is being
    rolled moves at every step, per the block above, and a test that must be
    edited at every step is a test that gets edited without being read. One is
    the property the rollout has; NQ is only today's value of it.
    """
    services = _compose()["services"]
    carriers = [
        name
        for name in PRODUCT_SERVICES
        if LIVE_FLAG in (services[name].get("environment") or {})
    ]
    assert len(carriers) == 1, (
        f"{len(carriers)} product services declare {LIVE_FLAG} ({carriers or 'none'}), "
        f"and the POC rolls one. None means it was staged in .env.prod instead, "
        f"which arms all three on the next recreate, whenever that is. More than "
        f"one means the rollout widened without the plan saying so."
    )


def test_the_declared_cadence_divides_a_second_exactly() -> None:
    """N1/N2's guard, moved one gate earlier than the sampler's constructor.

    That guard fires at container boot, which under `restart: unless-stopped` is
    a crash loop, and F3's containment now costs the product its heatmap rather
    than its life. Both are recoveries from a typo that is one character wide
    and visible right here, in the diff that introduces it.
    """
    services = _compose()["services"]
    declared = {
        name: (services[name].get("environment") or {})[LIVE_INTERVAL]
        for name in PRODUCT_SERVICES
        if LIVE_INTERVAL in (services[name].get("environment") or {})
    }

    for name, raw in declared.items():
        assert isinstance(raw, str), (
            f"{name}'s {LIVE_INTERVAL} is {raw!r}. Quote it: compose hands "
            f"pydantic a string and an unquoted YAML int is a different type."
        )
        interval = int(raw)
        assert interval > 0 and 1000 % interval == 0, (
            f"{name} declares {LIVE_INTERVAL}={raw}, which does not divide 1000 "
            f"exactly. ColumnSampler refuses it at construct, so this ships a "
            f"product whose heatmap cannot start."
        )
