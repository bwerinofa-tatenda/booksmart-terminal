# Report: a dropped connection falls through to the next bias model (2026-10-20)

STATUS: complete
LAST UPDATED: 2026-10-20
DONE:
- 2386da83 test(outlook): pin a dropped connection falling through (red)
- 0333cc2e fix(outlook): fall through on a dropped connection (green)
NEXT: caller merges the worktree branch; no deploy was done
OPEN:
- The `bias_replay.py` copy of the clause has no test of its own (the brief asked only for the
  `models.py` test). It is identical to the `models.py` clause. Existing `test_bias_replay.py` passes.
- The repo's commit-msg gate rejects the `Co-Authored-By` footer the session reminder asks for, and the
  global CLAUDE.md forbids it; the commits carry no attribution line.

Brief: tasks/outlook-transport-error-brief-2026-10-20.md. Worktree fast-forwarded from a9d5b72c to
ea823a29 first.

## Red run (commit 2386da83)

`PYTHONPATH=src python -m pytest tests/outlook/test_outlook_models.py -q`

```
src\booksmart\outlook\models.py:74: in _chat
    with urllib.request.urlopen(req, timeout=CALL_TIMEOUT_S) as resp:
E           http.client.RemoteDisconnected: Remote end closed connection without response
FAILED tests/outlook/test_outlook_models.py::test_a_dropped_connection_falls_through_to_the_next_model
1 failed, 13 passed in 0.46s
```

## Green run (commit 0333cc2e)

`PYTHONPATH=src python -m pytest tests/outlook/test_outlook_models.py tests/scripts/test_bias_replay.py -q`
-> `35 passed in 3.11s`.
`python -m ruff check --no-cache src/booksmart/outlook/models.py scripts/bias_replay.py tests/outlook/test_outlook_models.py`
-> `All checks passed!`

## Mutation table (file: src/booksmart/outlook/models.py, `_chat` transport clause)

| Mutant | Diff present | Result |
|---|---|---|
| Revert to `except (urllib.error.URLError, TimeoutError)` | yes (`git diff --stat` showed the change) | killed: `test_a_dropped_connection_falls_through_to_the_next_model` fails with `RemoteDisconnected` (1 failed, 13 passed) |
| Narrow to `except OSError` | yes (`-`/`+` except lines shown) | survives by design: 14 passed, since `RemoteDisconnected` is a `ConnectionResetError`; the brief expected this |

File restored after both; 14 passed on the restored fix.
