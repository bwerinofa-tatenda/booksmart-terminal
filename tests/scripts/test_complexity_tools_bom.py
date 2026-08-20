"""The complexity/dark-branch pair must parse a source file that carries a UTF-8 BOM.

Two files under src/ start with EF BB BF: ai/cross_context.py and
websocket/history_api.py. Python imports both without complaint, because the
tokenizer strips the mark per PEP 263, so nothing about them is illegal.

Both tools read source with encoding="utf-8", which leaves the mark in the text
and makes ast.parse reject it as "invalid non-printable character U+FEFF". The
two failures differ in how loud they are, and the quiet one is the expensive one:

  analyze_complexity  prints "skipped <path>" to stderr and continues, so the
                      ranked table silently omits the file. A tool whose whole
                      job is "here is the risk surface" answering with a short
                      list is worse than one that crashes.
  report_dark_branches  runs the full pytest-under-coverage pass first, then
                      dies in function_spans with a traceback, so the cost is
                      paid and the answer is lost.

These tests pin the read, not the two files. A file gaining or losing a BOM must
not change what either tool reports.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


analyze_complexity = _load("analyze_complexity")
report_dark_branches = _load("report_dark_branches")

_SOURCE = b'''\xef\xbb\xbf"""Module docstring."""


def branchy(x, y):
    if x:
        return 1
    if y:
        return 2
    return 0
'''


def _bom_module(tmp_path: Path) -> Path:
    path = tmp_path / "bom_module.py"
    path.write_bytes(_SOURCE)
    return path


def test_bom_source_is_importable_python(tmp_path):
    """The control: the mark is legal, so a tool refusing it is the tool's defect."""
    path = _bom_module(tmp_path)
    spec = importlib.util.spec_from_file_location("bom_module", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.branchy(1, 0) == 1


def test_analyze_complexity_ranks_a_bom_file(tmp_path):
    rows = analyze_complexity.scan([_bom_module(tmp_path)])
    assert [row["name"] for row in rows] == ["branchy"]
    assert rows[0]["cc"] == 3


def test_function_spans_reads_a_bom_file(tmp_path):
    spans = report_dark_branches.function_spans(_bom_module(tmp_path))
    assert [name for name, _, _ in spans] == ["branchy"]


def test_no_bom_file_is_unaffected(tmp_path):
    """Guards the fix itself: utf-8-sig must not change the ordinary case."""
    path = tmp_path / "plain_module.py"
    path.write_bytes(_SOURCE.removeprefix(b"\xef\xbb\xbf"))
    rows = analyze_complexity.scan([path])
    assert [row["name"] for row in rows] == ["branchy"]
    assert rows[0]["cc"] == 3
    spans = report_dark_branches.function_spans(path)
    assert [name for name, _, _ in spans] == ["branchy"]
