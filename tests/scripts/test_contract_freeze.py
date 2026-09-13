"""Pin the contract freeze: a frozen ## CONTRACT block changes only by ruling.

The gate reads the block from HEAD and from the commit, compares their words,
and refuses a change or a removal that adds no AMENDED line. Ruling: D564.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
_SCRIPTS = _ROOT / "scripts"


def _load(name: str):
    if str(_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(_SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, _SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


cf = _load("contract_freeze")

FENCE = "`" * 3
DELIVERABLES = ("1. The gate.", "2. Its tests.")
RULED = "**AMENDED:** D999 the operator ruled it in"


def _plan(*contract: str, frozen: str = "**FROZEN:** 2026-09-13", below: str = "Notes.") -> str:
    rows = ["# A plan", "", "STATUS: in progress", "", "## CONTRACT", ""]
    if frozen:
        rows += [frozen, ""]
    rows += [*contract, "", "## Plan", "", below]
    return "\n".join(rows) + "\n"


class TestWhatTheFreezeRefuses:
    def test_an_unfrozen_block_may_change(self):
        head = _plan(*DELIVERABLES, frozen="")
        new = _plan(*DELIVERABLES, "3. One more thing.", frozen="")
        assert cf.verdict(head, new) is None

    def test_a_change_to_a_frozen_block_is_refused(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_removing_a_frozen_block_is_refused(self):
        head = _plan(*DELIVERABLES)
        new = "# A plan\n\nSTATUS: in progress\n\n## Plan\n\nNotes.\n"
        assert cf.verdict(head, new) == cf.REMOVED

    def test_deleting_the_frozen_line_is_a_change(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, frozen="")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_freezing_an_unfrozen_block_passes(self):
        head = _plan(*DELIVERABLES, frozen="")
        new = _plan(*DELIVERABLES)
        assert cf.verdict(head, new) is None


class TestTheAmendmentHatch:
    @pytest.mark.parametrize(
        "amended",
        [RULED, "- AMENDED: D999 the operator ruled it in"],
        ids=["bold", "bullet"],
    )
    def test_a_new_amended_line_licenses_the_change(self, amended):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, "3. One more thing.", amended)
        assert cf.verdict(head, new) is None

    def test_an_amended_line_already_in_head_licenses_nothing_further(self):
        head = _plan(*DELIVERABLES, RULED)
        new = _plan(*DELIVERABLES, RULED, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_an_amended_line_without_a_ruling_number_licenses_nothing(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, "3. One more thing.", "**AMENDED:** it seemed small")
        assert cf.verdict(head, new) == cf.CHANGED


class TestWhereTheBlockEnds:
    def test_edits_outside_the_block_pass(self):
        head = _plan(*DELIVERABLES)
        new = _plan(*DELIVERABLES, below="Notes, and a finding for later.")
        new = new.replace("STATUS: in progress", "STATUS: DONE")
        assert cf.verdict(head, new) is None

    def test_a_level_three_heading_stays_inside_the_block(self):
        head = _plan("### Deliverables", *DELIVERABLES)
        new = _plan("### Deliverables", *DELIVERABLES, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_a_comment_in_a_fenced_command_does_not_end_the_block(self):
        command = (FENCE + "sh", "# from the repo root", "python -m pytest tests -q", FENCE)
        head = _plan(*command, *DELIVERABLES)
        new = _plan(*command, *DELIVERABLES, "3. One more thing.")
        assert cf.verdict(head, new) == cf.CHANGED

    def test_a_contract_heading_inside_a_fence_is_not_a_block(self):
        example = [FENCE, "## CONTRACT", "", "**FROZEN:** 2026-09-13", "", "1. Example.", FENCE]
        head = "\n".join(["# A plan", "", *example, ""])
        new = head.replace("1. Example.", "1. Another example.")
        assert cf.verdict(head, new) is None


class TestTheComparisonIsByWords:
    @pytest.mark.parametrize(
        "reflow",
        [
            lambda text: text.replace("\n", "\r\n"),
            lambda text: text.replace("1. The gate.", "1. The\ngate."),
            lambda text: text.replace("1. The gate.", "1.  The   gate."),
            lambda text: text.replace("2. Its tests.", "\n\n2. Its tests."),
        ],
        ids=["crlf", "rewrap", "spaces", "blank-lines"],
    )
    def test_layout_is_not_an_edit(self, reflow):
        head = _plan(*DELIVERABLES)
        assert cf.verdict(head, reflow(head)) is None


class TestWhatFreezesABlock:
    def test_the_date_placeholder_does_not_freeze(self):
        placeholder = "**FROZEN:** YYYY-MM-DD"
        head = _plan(*DELIVERABLES, frozen=placeholder)
        new = _plan(*DELIVERABLES, "3. One more thing.", frozen=placeholder)
        assert cf.verdict(head, new) is None

    @pytest.mark.parametrize(
        "marker",
        ["**FROZEN:** 2026-09-13", "FROZEN: 2026-09-13", "- **FROZEN:** 2026-09-13"],
        ids=["bold", "plain", "bullet"],
    )
    def test_a_dated_frozen_line_freezes(self, marker):
        head = _plan(*DELIVERABLES, frozen=marker)
        new = _plan(*DELIVERABLES, "3. One more thing.", frozen=marker)
        assert cf.verdict(head, new) == cf.CHANGED


def _git(repo: Path, *args: str, check: bool = True, env=None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "user.email=t@e.st", "-c", "user.name=t", *args],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def _write(repo: Path, name: str, text: str) -> None:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def _repo(tmp_path: Path, files: dict[str, str]) -> Path:
    _git(tmp_path, "init", "-q")
    for name, text in files.items():
        _write(tmp_path, name, text)
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "seed")
    return tmp_path


def _run_gate(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(_SCRIPTS / "contract_freeze.py"), *args],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


PLAN = "tasks/plan.md"


@pytest.mark.medium
class TestTheGateAgainstARepository:
    def test_a_staged_edit_to_a_frozen_block_is_refused(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        _write(repo, PLAN, _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "add", PLAN)
        result = _run_gate(repo)
        assert result.returncode == 1, result.stderr
        assert f"{PLAN}: {cf.CHANGED}" in result.stderr

    def test_a_staged_edit_outside_the_block_passes(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        _write(repo, PLAN, _plan(*DELIVERABLES, below="Notes, and a finding for later."))
        _git(repo, "add", PLAN)
        result = _run_gate(repo)
        assert result.returncode == 0, result.stderr

    def test_a_renamed_plan_is_scored_against_its_old_path(self, tmp_path):
        # Enough lines that the edit stays above git's 50% similarity threshold,
        # or git reports a delete plus an add and the rename path never runs.
        notes = "\n".join(f"Note {i}." for i in range(40))
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES, below=notes)})
        _git(repo, "mv", PLAN, "tasks/renamed.md")
        _write(repo, "tasks/renamed.md", _plan(*DELIVERABLES, "3. One more thing.", below=notes))
        _git(repo, "add", "tasks/renamed.md")
        status = _git(repo, "diff", "--cached", "--name-status").stdout
        assert status.startswith("R"), f"git did not call this a rename: {status!r}"
        result = _run_gate(repo)
        assert result.returncode == 1, result.stderr
        assert f"tasks/renamed.md: {cf.CHANGED}" in result.stderr

    def test_the_row_after_a_rename_is_still_scored(self, tmp_path):
        frozen = _plan(*DELIVERABLES)
        repo = _repo(tmp_path, {"tasks/a.md": "An old note.\n", "tasks/c.md": frozen})
        _git(repo, "mv", "tasks/a.md", "tasks/b.md")
        _write(repo, "tasks/c.md", _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "add", "tasks/c.md")
        status = _git(repo, "diff", "--cached", "--name-status").stdout
        assert status.startswith("R"), f"the rename is not the first row: {status!r}"
        result = _run_gate(repo)
        assert result.returncode == 1, result.stderr
        assert f"tasks/c.md: {cf.CHANGED}" in result.stderr

    def test_a_committed_range_is_scored(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        _write(repo, PLAN, _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "commit", "-qam", "edit")
        result = _run_gate(repo, "--range", "HEAD~1..HEAD")
        assert result.returncode == 1, result.stderr
        assert f"{PLAN}: {cf.CHANGED}" in result.stderr

    def test_a_contract_outside_markdown_is_not_scored(self, tmp_path):
        repo = _repo(tmp_path, {"notes.txt": _plan(*DELIVERABLES)})
        _write(repo, "notes.txt", _plan(*DELIVERABLES, "3. One more thing."))
        _git(repo, "add", "notes.txt")
        result = _run_gate(repo)
        assert result.returncode == 0, result.stderr


@pytest.mark.medium
class TestTheHook:
    def test_a_plan_only_commit_is_refused_and_one_outside_the_block_lands(self, tmp_path):
        repo = _repo(tmp_path, {PLAN: _plan(*DELIVERABLES)})
        for name in ("hooks/pre-commit", "check_encoding.py", "contract_freeze.py"):
            (repo / "scripts" / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(_SCRIPTS / name, repo / "scripts" / name)
        path = f"{Path(sys.executable).parent}{os.pathsep}{os.environ.get('PATH', '')}"
        env = {**os.environ, "PATH": path}
        hooked = ("-c", "core.hooksPath=scripts/hooks", "commit", "-qm", "edit", "--", PLAN)

        _write(repo, PLAN, _plan(*DELIVERABLES, "3. One more thing."))
        refused = _git(repo, *hooked, check=False, env=env)
        assert refused.returncode != 0, "the hook let a frozen contract edit through"
        assert "contract_freeze:" in refused.stderr

        _write(repo, PLAN, _plan(*DELIVERABLES).replace("in progress", "DONE"))
        landed = _git(repo, *hooked, check=False, env=env)
        assert landed.returncode == 0, landed.stderr
