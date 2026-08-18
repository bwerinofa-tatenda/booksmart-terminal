"""Pin the line filter that makes the Vale gate forward-only.

The gate's whole value is that it reports alerts on lines this change wrote and stays
silent about the 2.4M words around them. Both halves fail silently if the parsing is
wrong: a filter that drops everything looks exactly like a clean run, and a filter that
keeps everything looks exactly like a legacy file nobody can fix.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import vale_changed  # noqa: E402


def test_hunk_with_a_count_covers_every_added_line():
    diff = "+++ b/docs/a.md\n@@ -1,2 +3,4 @@\n"
    assert vale_changed.added_lines(diff) == {"docs/a.md": {3, 4, 5, 6}}


def test_hunk_without_a_count_is_one_line():
    diff = "+++ b/docs/a.md\n@@ -5 +7 @@\n"
    assert vale_changed.added_lines(diff) == {"docs/a.md": {7}}


def test_pure_deletion_adds_no_lines():
    # git writes the new-side count as 0 and the start as the line BEFORE the gap, so a
    # parser that ignores the count reports an alert on a line the change never touched.
    diff = "+++ b/docs/a.md\n@@ -10,3 +12,0 @@\n"
    assert vale_changed.added_lines(diff) == {}


def test_deleted_file_is_skipped():
    diff = "+++ /dev/null\n@@ -1,5 +0,0 @@\n"
    assert vale_changed.added_lines(diff) == {}


def test_several_files_and_hunks():
    diff = (
        "+++ b/docs/a.md\n"
        "@@ -1 +1 @@\n"
        "@@ -8,0 +9,2 @@\n"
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
