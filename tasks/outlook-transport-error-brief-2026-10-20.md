# Brief: a dropped connection must fall through to the next bias model (2026-10-20)

Operator go in words, 2026-10-20: "go ahead and fix it". Autonomous bug fix, product code.

## The defect (diagnosed, don't re-diagnose)

`src/booksmart/outlook/models.py`, `_chat`: the `urlopen` call converts `HTTPError`, `URLError`
and `TimeoutError` into `ModelError`, and nothing else. `http.client.RemoteDisconnected` ("Remote
end closed connection without response") is neither: it subclasses `ConnectionResetError` and
`http.client.BadStatusLine`. It escapes `_chat`, `ask`'s `except ModelError` never sees it, and
the whole run fails instead of moving to the next model in `MODELS`.

Evidence: the bias replay of 2026-10-19 had 4 of 2,819 runs fail with
`RemoteDisconnected: Remote end closed connection without response` (GC 10-08 02:00Z, ES and NQ
10-08 07:00Z, GC 10-08 07:30Z), every one with `attempts` None, so no fallback ran. Control: the
other 2,815 runs on the same code answered. Live `booksmart_data.outlook_runs` holds 0 such rows
to date (measured 2026-10-20), so this has not yet cost a live run.

## The fix

In `_chat`, the transport `except` must also turn `OSError` and `http.client.HTTPException` into
`ModelError` with the same `"no response: {exc}"` message. `URLError` and `TimeoutError` are
`OSError` subclasses, so the clause becomes `except (OSError, http.client.HTTPException)`; keep
the `HTTPError` clause above it unchanged (it is an `OSError` too and must stay first). This
covers `RemoteDisconnected`, `ConnectionResetError` and `IncompleteRead` from `resp.read()`.
Nothing else in `models.py` changes.

`scripts/bias_replay.py`, `_chat_recording`, carries a copy of the same clause: apply the same
change there so the copy stays identical in behaviour.

## Red, then green (two commits, test first)

Red test in `tests/outlook/test_outlook_models.py`, through `ask`'s return value with the REAL
`_chat` (patch `models.urllib.request.urlopen`, as the tests at lines 116-172 do; reuse
`FakeResponse` and `_answer`): the first `urlopen` call raises
`http.client.RemoteDisconnected("Remote end closed connection without response")`, the next
returns a valid reply. Patch `models.validate` as `_ask_with` does. Assert `result["answer"] is
not None` and `result["model"] == models.MODELS[1]["label"]` (a `ModelError` skips to the next
model without a retry; see `test_an_unavailable_model_is_skipped_without_a_retry`). It must fail
before the fix with the `RemoteDisconnected` raised out of `ask`. Commit it alone, then the fix.

Mutation check at the seam (this guards the signal path): revert the clause to the old tuple and
confirm the test fails; narrow it to `OSError` only and confirm `RemoteDisconnected` is still
caught (it is a `ConnectionResetError`); report both.

## Verification

- `PYTHONPATH=src python -m pytest tests/outlook/test_outlook_models.py tests/scripts/test_bias_replay.py -q`
- `python -m ruff check --no-cache src/booksmart/outlook/models.py scripts/bias_replay.py tests/outlook/test_outlook_models.py`

## Anti-goals

No retry on the same model for a transport error, no change to `ask`, `MODELS`, timeouts or the
validator, no deploy, no other file. Comments: none needed beyond what exists.

## Hand-back

Commit path-scoped in your worktree (conventional prefix, e.g. `test(outlook):` / `fix(outlook):`).
Report to `tasks/outlook-transport-error-report-2026-10-20.md`: commits, test output red and
green, the mutation results.
