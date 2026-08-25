# P4 gate, Codex leg

- **Commit under review:** `911305c5` (`test(p4): close five mutation survivors`)
- **Model / effort:** `gpt-5.6-sol` at `xhigh`
- **Invocation:** `node codex-companion.mjs task --model gpt-5.6-sol --effort xhigh "<prompt>"`
  (flags as separate ARGV tokens before the positional prompt, per section 2.1)
- **Read-only:** no `--write` passed.
- **Exit status:** 0
- **Scope:** the bias ledger (`episodes/ledger.py`: the decay, the emission predicate, the
  changelog), the weight plumbing (`products/templates.py`, `config.py`,
  `load_episodes_config`), and the runner seam plus `main.py` wiring
  (`episodes/runner.py`). Launched blind and concurrent with the `opus-phase-reviewer`
  leg; neither leg saw the other's findings.
- **Capture:** the whole session transcript is reproduced below, unedited, including the
  `[codex]` tool lines and the PowerShell host noise at the top. The final report begins at
  the `# FINDINGS` heading.

---

node : (node:32224) [DEP0190] DeprecationWarning: Passing args to a child process with shell option true can lead to security vulnerabilities, as the 
arguments are not escaped, only concatenated.
At line:38 char:1
+ node $companion task --model gpt-5.6-sol --effort xhigh $prompt 2>&1  ...
+ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
    + CategoryInfo          : NotSpecified: ((node:32224) [D...y concatenated.:String) [], RemoteException
    + FullyQualifiedErrorId : NativeCommandError
 
(Use `node --trace-deprecation ...` to show where the warning was created)
[codex] Starting Codex task thread.
[codex] Thread ready (01a03aa4-bc02-7b00-b5b9-7c08d939d650).
[codex] Turn started (01a03aa4-f01c-7291-88fb-25adbb81794b).
[codex] Assistant message captured: I’ll review only commit `911305c5`, with every citation resolved from `git show` so the movin...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "Get-Content -Liter...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "Get-Content -Liter... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "Get-ChildItem -Lit...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command 'git show 911305c5:...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "Get-ChildItem -Lit... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte... (exit 0)
[codex] Command failed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command 'git show 911305c5:... (exit 1)
[codex] Assistant message captured: The graphify procedure normally writes its graph outputs, which conflicts with your read-only...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$lines = Get-Conte... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "Get-ChildItem -Lit...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "Get-ChildItem -Lit... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "@' import json fro...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "@' import json fro... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Assistant message captured: The read-only graph confirms the intended runtime chain is present (`EpisodesTemplate → Ledge...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Assistant message captured: Two high-confidence issues have emerged in the gate itself: a prior positive keeps the freshn...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "@' import math hal...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "@' import math hal... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct...
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command "git -c safe.direct... (exit 0)
[codex] Running command: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe....
[codex] Command completed: "C:\\WINDOWS\\System32\\WindowsPowerShell\\v1.0\\powershell.exe" -Command '$n=0; git -c safe.... (exit 0)
[codex] Assistant message captured: # FINDINGS ## BLOCKER None. ## MAJOR ### M1 — An invalidated episode can still produce an aff...
[codex] Turn completion inferred after the main thread finished and subagent work drained.
# FINDINGS

## BLOCKER

None.

## MAJOR

### M1 — An invalidated episode can still produce an affirmative emission decision

`src/booksmart/episodes/runner.py:596`  
`src/booksmart/episodes/ledger.py:255`  
`src/booksmart/episodes/ledger.py:282`

`_feed_ledger` evaluates the gate after every resolved episode. `_fresh_confirmation` skips the current negative contribution but then reuses any earlier positive contribution still inside the window.

Concrete scenario: seven `+0.10` LONG promotions occur at T0. At T0+60s, a LONG episode is INVALIDATED for `-0.05`, with emission enabled. Conviction remains approximately `0.634`; the invalidation is skipped, but one of the T0 promotions is returned as fresh. The resulting decision has `emit=True` at the moment a long setup failed. The same positive contribution can also support repeated affirmative decisions for every subsequent episode during its 900-second window.

The intended safeguard is not pinned: `tests/episodes/test_ledger.py:419` places the invalidation three freshness windows after the positive stack, so the earlier positives are already stale and cannot expose this behavior.

Confidence: high (0.98).

### M2 — `_unreported` defeats the ledger’s bounded-memory guarantee

`src/booksmart/episodes/ledger.py:182`  
`src/booksmart/episodes/ledger.py:203`  
`src/booksmart/episodes/ledger.py:225`  
`src/booksmart/episodes/ledger.py:230`

The scored cases use bounded deques, but `_unreported` is an unbounded list. It is cleared only when the clamped score moves by at least epsilon.

Concrete scenario: an empty LONG case receives any number of INVALIDATED episodes. Every negative contribution is appended to `_unreported`, while `score()` remains clamped at zero and `changelog()` returns at line 226 without clearing the list. `_cases["LONG"]` remains capped at 64, but `_unreported["LONG"]` grows without limit. If the score eventually becomes positive, line 230 attempts to join the entire accumulated history into one log message.

A flapping detector can therefore cause unbounded memory growth and eventually a very large synchronous log operation despite `MAX_CONTRIBUTIONS`.

Confidence: high (1.00).

### M3 — Head-only pruning retains individually spent evidence and can materially corrupt the score

`src/booksmart/episodes/ledger.py:342`

The loop assumes that if the deque head remains above epsilon, every later contribution must also remain above epsilon. That is false because weights vary, especially after applying `invalidated_fraction`.

Concrete scenario with defaults:

- File one `+0.10` contribution at T0.
- File 62 invalidated passive-loading contributions of `-0.025` at T0+1s.
- At T0+4860s, file a fresh `+0.10` contribution.

At the final write, the head is approximately `+0.01539`, so pruning stops. Each later negative is approximately `-0.00385`, below the `0.005` floor, but all 62 remain and contribute about `-0.23863`. The score becomes zero after clamping; pruning every individually spent contribution would produce approximately `0.11539`.

`tests/episodes/test_ledger.py:150` checks negative evidence only when it is the deque head, leaving this interior case untested.

Confidence: high (1.00).

### M4 — The OFF-path log does not report the counterfactual emission result

`src/booksmart/episodes/ledger.py:146`  
`src/booksmart/episodes/runner.py:599`

When emission is disabled, `reason` always returns `"emission disabled"`. The runner logs only `emit`, `enabled`, `conviction`, and that reason; it omits `conviction_met`, the threshold, and `fresh_confirmation`.

Concrete scenario: a fresh 0.70 case that would emit and an above-threshold stale case that would fail freshness both log `emit=False` with reason `"emission disabled"`. Nothing in the emission-check record says whether the freshness limb passed, so the logged shadow stream cannot count counterfactual emissions as claimed.

`tests/episodes/test_episode_runner.py:2282` asserts only `emit=False` and `enabled=False`, so it remains green even if neither predicate limb is exposed in the log.

Confidence: high (1.00).

## MINOR

### m1 — Template-fed ledger parameters have no value validation

`src/booksmart/products/templates.py:308`  
`src/booksmart/config.py:828`  
`src/booksmart/episodes/ledger.py:121`

The template loader rejects unknown keys but passes values directly through plain dataclasses. No constraints enforce a positive half-life or epsilon, nonnegative weights, a threshold in `[0,1]`, or a sensible invalidation fraction.

Concrete scenario: a later permitted template block containing `decay_half_life_s: 0` loads successfully and reaches the running ledger. The first episode is appended, then `changelog()` calls `score()` and division by zero occurs. The runner contains the exception, so episode rows continue, but the ledger emits only `episodes.ledger_failed` and produces no shadow gate record. Negative weights or thresholds can instead invert evidence or admit low-conviction emissions.

This finding concerns validation of the new schema, not the deliberate absence of shipped `episodes:` blocks.

Confidence: high (0.99).

### m2 — Changelog arithmetic omits decay whenever a new contribution is pending

`src/booksmart/episodes/ledger.py:228`

Decay is named only when there are no pending contributions. When both decay and a new episode affect the score, the line lists only the new episode even if the net move is downward.

Concrete scenario: report nine `+0.10` contributions at T0, establishing 0.90. At T0+900s, add another `+0.10`. The old evidence has decayed to approximately 0.6364 and the new score is approximately 0.7364. The output is effectively:

`long case 0.74, down from 0.90: STOP_RUN_RECLAIM ... (+0.10)`

The displayed arithmetic cannot explain the reported movement because the approximately `-0.2636` decay term is omitted.

Confidence: high (1.00).

### m3 — Tests do not pin the template-to-running-ledger edge

`tests/episodes/test_episode_runner.py:461`

The main wiring is currently live at `src/booksmart/main.py:2644`, but the main-module test asserts only that calls named `EpisodeRunner`, `subscribe`, `reset`, and `reset_daily` exist. It does not assert construction of `BiasLedger`, use of `load_episodes_config(analysis_template)`, or the `ledger=` argument.

Concrete mutation: replace the running ledger’s config with `load_episodes_config(None)`. A future product template specifying threshold `0.75` would still run at `0.60`, while the config unit test and runner seam tests remain green because they exercise the loader and ledger separately.

Confidence: high (0.99).

### m4 — The “every detector has a weight” test is a second hand-maintained registry

`tests/episodes/test_ledger_config.py:35`

`EPISODE_TYPES` manually repeats the six current detector types. The parameterized check proves only that those six strings have weights; it does not discover the episode types declared by the detectors.

Concrete mutation: add a seventh detector with `episode_type = "NEW_PATTERN"` but update neither `_WEIGHT_FIELDS` nor this tuple. The claimed guard stays green. At runtime the episode row is recorded first, then the contained ledger call raises and the new pattern never affects either case.

All six current detector types do have live weights; the defect is specifically that the test does not enforce its stated future-detector guarantee.

Confidence: high (1.00).
