"""Phase 0.2 — the 7-key roster + label-collision guard.

Absorption is merged into liquidity (no standalone key). Asserts the roster is
exactly 7 keys, every key emits a UNIQUE ``SPECIALIST:`` contract label (the
absorption↔liquidity collision is structurally impossible), and the liquidity
prompt body carries the absorption sub-stream.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

import booksmart
from booksmart.ai.specialists import (
    SPECIALISTS,
    load_specialist_prompt,
    specialist_label,
)

_EXPECTED = {
    "svi",
    "cumulative_delta",
    "liquidity",
    "volume_profile",
    "large_trades",
    "options",
    "candles",
}


def test_exactly_seven_keys():
    assert len(SPECIALISTS) == 7
    assert set(SPECIALISTS) == _EXPECTED
    assert len(set(SPECIALISTS)) == 7  # no dup keys


def test_no_standalone_absorption_key():
    assert "absorption" not in SPECIALISTS


def test_labels_are_unique():
    labels = [specialist_label(k) for k in SPECIALISTS]
    assert len(set(labels)) == len(labels), f"label collision: {labels}"


def test_each_prompt_emits_its_own_label_uniquely():
    """No two keys' shipped prompts emit the same ``SPECIALIST:`` line."""
    emitted: dict[str, str] = {}
    for key in SPECIALISTS:
        text = load_specialist_prompt(key)
        line = f"SPECIALIST: {specialist_label(key)}"
        assert line in text, f"{key}: prompt missing its own label line {line!r}"
        assert key not in emitted
        emitted[key] = specialist_label(key)
    assert len(set(emitted.values())) == 7


def test_liquidity_owns_absorption_substream():
    text = load_specialist_prompt("liquidity")
    assert "SPECIALIST: liquidity" in text
    assert "ABSORPTION-AT-LEVELS SUB-STREAM" in text


# ── Importing this module must not resolve product configuration ─────────────
# The renderer these prompts load through used to be built at import time, so
# merely importing the registry read a product template off disk. That made the
# import depend on process configuration, and it is what stops the renderer from
# resolving the ACTIVE PROFILE the way every other consumer does: the profile
# loader raises when BOOKSMART_PROFILE is unset, and plenty of importers of this
# module (tests, tooling, `signals.repository`'s deferred roster import) have no
# profile set and want none.
#
# The child process is the only honest seam. In-process, the module is already
# imported by the time any test body runs, so an assertion here could only
# observe the cache AFTER other tests have warmed it.

_PROBE = """
import booksmart.ai.specialists.registry as registry
print("IMPORTED_OK")
print("BUILDERS_AT_IMPORT", registry._prompts.cache_info().currsize)
registry.load_specialist_prompt("svi")
print("BUILDERS_AFTER_USE", registry._prompts.cache_info().currsize)
"""


@pytest.fixture(scope="module")
def bare_import():
    """Import the registry in a child with BOOKSMART_PROFILE scrubbed."""
    src_root = str(Path(booksmart.__file__).resolve().parents[1])
    env = {k: v for k, v in os.environ.items() if k != "BOOKSMART_PROFILE"}
    env["PYTHONPATH"] = os.pathsep.join(
        p for p in (src_root, env.get("PYTHONPATH", "")) if p
    )
    return subprocess.run(
        [sys.executable, "-c", _PROBE],
        capture_output=True,
        text=True,
        env=env,
        timeout=180,
        cwd=str(Path(booksmart.__file__).resolve().parents[2]),
    )


def test_the_registry_imports_without_a_profile_in_the_environment(bare_import):
    """Nothing about loading a specialist prompt should need the env set first."""
    assert bare_import.returncode == 0, bare_import.stderr
    assert "IMPORTED_OK" in bare_import.stdout


def test_importing_the_registry_builds_no_renderer(bare_import):
    """The renderer is built on first USE, not on import.

    This is the guard that lets the renderer resolve the active profile. Restore
    the eager module-level instance and the import above starts reading a
    template, which is both work nobody asked for and a configuration dependency
    that fails in every process that has no profile.
    """
    assert bare_import.returncode == 0, bare_import.stderr
    assert "BUILDERS_AT_IMPORT 0" in bare_import.stdout, bare_import.stdout


def test_the_renderer_is_built_once_and_reused(bare_import):
    """Lazy must not mean per-call: loading a prompt leaves exactly one builder."""
    assert bare_import.returncode == 0, bare_import.stderr
    assert "BUILDERS_AFTER_USE 1" in bare_import.stdout, bare_import.stdout
