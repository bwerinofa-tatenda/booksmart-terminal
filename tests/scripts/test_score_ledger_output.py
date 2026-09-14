"""The ledger-output scorer's own tests.

Loaded by path and registered in ``sys.modules`` before exec, following
``test_replay_ledger.py`` next door.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "score_ledger_output.py"
_spec = importlib.util.spec_from_file_location("score_ledger_output", _SCRIPT)
assert _spec and _spec.loader
S = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = S
_spec.loader.exec_module(S)


def test_the_configs_come_from_the_profiles_templates(tmp_path, monkeypatch):
    template = tmp_path / "probe.yaml"
    template.write_text("episodes:\n  conviction_threshold: 0.77\n", encoding="utf-8")
    monkeypatch.setattr(S, "template_path_by_product", lambda: {"GC": template})
    configs = S.shipped_configs()
    assert list(configs) == ["GC"]
    assert configs["GC"].conviction_threshold == 0.77
