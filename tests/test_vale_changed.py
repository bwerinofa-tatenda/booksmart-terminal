"""Pin the line filter that makes the Vale gate forward-only.

The gate's whole value is that it reports alerts on lines this change wrote and stays
silent about the 2.4M words around them. Both halves fail silently if the parsing is
wrong: a filter that drops everything looks exactly like a clean run, and a filter that
keeps everything looks exactly like a legacy file nobody can fix.
"""
import io
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import vale_changed  # noqa: E402


def test_hunk_with_a_count_covers_every_added_line():
    diff = "--- a/docs/a.md\n+++ b/docs/a.md\n@@ -1,2 +3,4 @@\n"
    assert vale_changed.added_lines(diff) == {"docs/a.md": {3, 4, 5, 6}}


def test_hunk_without_a_count_is_one_line():
    diff = "--- a/docs/a.md\n+++ b/docs/a.md\n@@ -5 +7 @@\n"
    assert vale_changed.added_lines(diff) == {"docs/a.md": {7}}


def test_pure_deletion_adds_no_lines():
    # git writes the new-side count as 0 and the start as the line BEFORE the gap, so a
    # parser that ignores the count reports an alert on a line the change never touched.
    diff = "--- a/docs/a.md\n+++ b/docs/a.md\n@@ -10,3 +12,0 @@\n"
    assert vale_changed.added_lines(diff) == {}


def test_deleted_file_is_skipped():
    diff = "--- a/docs/a.md\n+++ /dev/null\n@@ -1,5 +0,0 @@\n"
    assert vale_changed.added_lines(diff) == {}


def test_several_files_and_hunks():
    diff = (
        "--- a/docs/a.md\n"
        "+++ b/docs/a.md\n"
        "@@ -1 +1 @@\n"
        "@@ -8,0 +9,2 @@\n"
        "--- a/tasks/b.md\n"
        "+++ b/tasks/b.md\n"
        "@@ -4,1 +4,1 @@\n"
    )
    assert vale_changed.added_lines(diff) == {
        "docs/a.md": {1, 9, 10},
        "tasks/b.md": {4},
    }


def test_alert_on_an_added_line_survives():
    alerts = ["docs/a.md:9:4:Google.EmDash:Use an em dash without spaces."]
    assert vale_changed.filter_alerts(alerts, {"docs/a.md": {9}}) == alerts


def test_alert_on_an_untouched_line_is_dropped():
    alerts = ["docs/a.md:400:4:Google.EmDash:Use an em dash without spaces."]
    assert vale_changed.filter_alerts(alerts, {"docs/a.md": {9}}) == []


def test_windows_separators_still_match():
    # Vale echoes the path as given, and git always reports forward slashes, so on this
    # host the two disagree on every single path.
    alerts = [r"docs\a.md:9:4:Google.EmDash:Use an em dash without spaces."]
    assert vale_changed.filter_alerts(alerts, {"docs/a.md": {9}}) == alerts


def test_a_colon_in_the_message_does_not_break_the_split():
    alerts = ["docs/a.md:9:4:Google.Colons:'GC' should be in lowercase: fix it."]
    assert vale_changed.filter_alerts(alerts, {"docs/a.md": {9}}) == alerts


def test_a_line_vale_did_not_format_is_kept_rather_than_swallowed():
    # An unparseable line is nearly always Vale itself reporting a config error, and the
    # one thing the gate must never do is turn that into silence.
    alerts = ["E201: error parsing regexp"]
    assert vale_changed.filter_alerts(alerts, {"docs/a.md": {9}}) == alerts


def _explode(name):
    raise AssertionError(f"{name} was read, and only Markdown should be")


def test_an_untracked_file_contributes_every_line():
    # The gap this closes is the worst one a FORWARD-only gate can have. `git diff HEAD`
    # never lists an untracked file, so a brand-new document, which is entirely lines
    # nobody has linted, reported "no changed Markdown lines" and passed. Measured on
    # docs/heatmap-poc-phase-2-final-opus.md, which returned zero alerts until it was
    # `git add -N`ed and then returned one.
    assert vale_changed.untracked_added_lines(["docs/new.md"], lambda _: 3) == {
        "docs/new.md": {1, 2, 3}
    }


def test_an_empty_untracked_file_contributes_nothing():
    assert vale_changed.untracked_added_lines(["docs/empty.md"], lambda _: 0) == {}


def test_an_untracked_non_markdown_file_is_never_read():
    # Only Markdown reaches Vale, so counting the lines of anything else is a file read
    # with no consumer, and the untracked set is exactly where a binary turns up.
    assert vale_changed.untracked_added_lines(["scratch/blob.png"], _explode) == {}


def test_a_commit_range_never_asks_for_untracked_files(monkeypatch, capsys):
    # An untracked file belongs to no revision, so a `--base HEAD~3` question about what
    # a RANGE OF COMMITS changed cannot be answered with one. The guard is a single
    # condition in main(), which is the shape that gets deleted as redundant.
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr(vale_changed.subprocess, "run", fake_run)
    monkeypatch.setattr(sys, "argv", ["vale_changed.py", "--base", "HEAD~3"])

    assert vale_changed.main() == 0
    assert [cmd[1] for cmd in calls] == ["diff"]
    assert "no changed Markdown lines" in capsys.readouterr().out


def _fake_vale_run(alert):
    """A subprocess.run stand-in: one added line in docs/a.md, one alert on it."""

    def run(cmd, **kwargs):
        if cmd[0] == "vale":
            return subprocess.CompletedProcess(cmd, 1, stdout=alert + "\n", stderr="")
        out = "--- a/docs/a.md\n+++ b/docs/a.md\n@@ -1,0 +2,1 @@\n" if cmd[1] == "diff" else ""
        return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr="")

    return run


def test_an_alert_carrying_an_emoji_reaches_a_cp1252_stdout(monkeypatch):
    # Inputs are decoded with replacement and the output was not, so the gate raised
    # UnicodeEncodeError exactly when it had something to say about a line carrying an
    # emoji, which this repo's Markdown is ruled to contain. D432.
    alert = "docs/a.md:2:5:Google.Headings:'⚠ Heading' should use sentence case."
    monkeypatch.setattr(vale_changed.subprocess, "run", _fake_vale_run(alert))
    monkeypatch.setattr(sys, "argv", ["vale_changed.py"])
    stdout = io.TextIOWrapper(io.BytesIO(), encoding="cp1252", newline="")
    monkeypatch.setattr(sys, "stdout", stdout)

    assert vale_changed.main() == 1

    stdout.flush()
    written = stdout.buffer.getvalue().decode("cp1252")
    assert "docs/a.md:2:5:Google.Headings:" in written
    assert "1 on changed lines" in written


def test_a_config_error_reaches_a_cp1252_stderr(monkeypatch):
    # Same defect, second print site. Vale quotes the offending file, so its own error
    # text carries what an alert carries, and a fix applied to one print and not the
    # other leaves the gate crashing on the config error it is reporting. D432.
    def run(cmd, **kwargs):
        if cmd[0] == "vale":
            return subprocess.CompletedProcess(cmd, 2, stdout="", stderr="⚠ bad config")
        out = "--- a/docs/a.md\n+++ b/docs/a.md\n@@ -1,0 +2,1 @@\n" if cmd[1] == "diff" else ""
        return subprocess.CompletedProcess(cmd, 0, stdout=out, stderr="")

    monkeypatch.setattr(vale_changed.subprocess, "run", run)
    monkeypatch.setattr(sys, "argv", ["vale_changed.py"])
    stderr = io.TextIOWrapper(io.BytesIO(), encoding="cp1252", newline="")
    monkeypatch.setattr(sys, "stderr", stderr)

    assert vale_changed.main() == 2

    stderr.flush()
    assert "bad config" in stderr.buffer.getvalue().decode("cp1252")


def test_an_added_body_line_is_not_read_as_a_file_header():
    # With --unified=0 a NEW line of prose that begins "++ " renders as "+++ ...", which
    # matches the file-header shape on its own. git always writes "--- a/x" first, so the
    # pair is what tells the two apart.
    diff = (
        "--- a/docs/a.md\n"
        "+++ b/docs/a.md\n"
        "@@ -1,0 +2,1 @@\n"
        "+++ b/evil.md is prose, not a header\n"
        "@@ -9,0 +11,1 @@\n"
    )
    assert vale_changed.added_lines(diff) == {"docs/a.md": {2, 11}}
