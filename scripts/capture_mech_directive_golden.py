"""Capture the df7beb31 mech-directive golden (mech-calendar plan Step 0).

For each pinned case in tests/ai/test_mech_directive.py GRID, run the REAL
synthesize_directive and store every MechDirective field EXCEPT digest_text,
keyed by case name. digest_text is excluded because step 9 extends it by
design; a stored copy would fail 23 cases there and invite regenerating the
golden, which destroys the oracle. directive_block IS stored: it is the text
the trader reads and the text parse_brief_directive parses.

Usage:
    python scripts/capture_mech_directive_golden.py
"""

from __future__ import annotations

import dataclasses
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from booksmart.ai.mech_directive import synthesize_directive  # noqa: E402

_COMMIT = "df7beb31"
_TEST_MODULE = (
    Path(__file__).resolve().parent.parent / "tests" / "ai" / "test_mech_directive.py"
)
_FIXTURE = (
    Path(__file__).resolve().parent.parent
    / "tests"
    / "fixtures"
    / "mech_directive_golden_df7beb31.json"
)


def _load_pinned_inputs():
    spec = importlib.util.spec_from_file_location("mech_directive_grid", _TEST_MODULE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.GRID, module.PARAMS


def main() -> None:
    grid, params = _load_pinned_inputs()
    cases = {}
    for name, inputs, carry in grid:
        record = dataclasses.asdict(synthesize_directive(inputs, params, carry))
        del record["digest_text"]
        cases[name] = record
    payload = {
        "_meta": {
            "capture_command": "python scripts/capture_mech_directive_golden.py",
            "commit": _COMMIT,
            "captured_at": datetime.now(timezone.utc).isoformat(),
        },
        **cases,
    }
    _FIXTURE.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"captured {len(cases)} cases to {_FIXTURE}")


if __name__ == "__main__":
    main()
