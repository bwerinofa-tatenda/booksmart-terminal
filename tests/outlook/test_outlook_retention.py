"""The outlook's run history is pruned with the other staging tables."""

from types import SimpleNamespace

from booksmart.main import _plain_table_prune_targets


def test_outlook_runs_are_pruned_on_the_staging_clock():
    targets = _plain_table_prune_targets(SimpleNamespace(retention_staging_days=45))
    assert ("booksmart_data", "outlook_runs", "generated_at", 45) in targets, (
        "outlook_runs has no prune target on generated_at at the staging retention; "
        f"its targets are {[target for target in targets if target[1] == 'outlook_runs']}"
    )
