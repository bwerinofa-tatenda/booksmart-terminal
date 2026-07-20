# Codex investigation brief — specialists panel still fails (read-only, max effort)

The frontend specialists page (`/{product}/intel/specialists`) still renders:
"specialist query failed — the server dropped or rejected the request" (rendered at
`frontend/src/features/intel/specialists/SpecialistsPage.tsx:54-60` whenever the hydrate
promise rejects; the `catch` at `frontend/src/features/intel/specialists/useSpecialistCycles.ts:163`
SWALLOWS the rejection reason — nothing is logged client-side).

READ-ONLY: no file writes, no docker commands, never open `.env*` except `.env.example`.
Both the backend (`src/booksmart/websocket/`) and the frontend source (`frontend/src/`)
are in this repo — investigate BOTH SIDES of the wire. Cite `file:line` for every claim.

## VERIFIED FACTS — do NOT re-litigate these (empirically proven by the orchestrator)
1. Backend queries work: all 3 domains the page requests (`specialist_findings`,
   `fusion_panels`, `staging_market_briefs`) × all 3 product processes return
   `ok=True` with rows (6/5/5) via `get_history {domain, limit:5}` over token-authed
   sockets negotiating `booksmart-json-v1`.
2. The caddy proxy upgrades all three `/ws/gc|es|nq` paths with 101 (Host: localhost);
   prices stream live in the browser over these same sockets, so connect+auth+subscribe
   work in the real client.
3. The deployed bundle contains the correct domain strings (grep-verified).
4. No `internal_error`, no "Error handling WebSocket action", no Telegram/WS exceptions
   in server logs during failure windows (BadRequestError replies are NOT logged —
   `src/booksmart/websocket/server.py:863-866` — so a BadRequest rejection is invisible
   server-side).
5. A hard-refresh was suggested and the failure STILL reproduces (operator report).

## PRIME UNPROVEN SURFACES (ranked — investigate in this order)
A. **The binary subprotocol REPLY path.** The orchestrator's probes used
   `booksmart-json-v1`; the real client may negotiate `booksmart-binary-v1`
   (`src/booksmart/websocket/server.py:68,82`). Trace a `get_history` REPLY end-to-end
   under binary-v1: `_send_reply` → `_make_outbound_message` → the per-client drain
   queue → binary framing/encoding — then the frontend side: the WS Web Worker decode →
   DataSource request resolution. Any type the binary encoder can't represent in these
   domains' normalized rows (`normalize_specialist_finding_history` etc. — check every
   field type incl. None/datetime/Decimal), any frame-size cap, any REPLY-routing
   difference vs JSON. This is the main suspect: prices (binary frames) work while a
   REPLY-carrying request path could differ.
B. **Reply size.** `specialist_findings` rows can carry full `report` TEXT columns.
   What `limit` does the LIVE hydrate actually send (`useSpecialistCycles.ts` — the
   hook's limit constant), what is the resulting reply size at 801 stored rows, and are
   there any max-message/frame limits in: the server's websockets `serve(max_size=...)`
   config, the drain/queue layer, caddy's defaults for proxied WS frames, or the
   browser worker? A rejected oversized frame would close/error exactly like "server
   dropped the request".
C. **Frontend DataSource request lifecycle** (`frontend/src` — find the DataSource /
   worker `request()` implementation): timeout duration and what rejects it; behavior
   when the socket reconnects mid-request; whether the D-H1 connection gate can fire
   the hydrate BEFORE auth completes (an `unauthorized` reply string would reject);
   whether an `error` status ever re-runs without a page reload; which product socket
   the intel page binds for its requests.
D. **The RANGE branch** (`useSpecialistCycles.ts` isRange path): wall-clock driven
   `before/since` paging loops — server-side `int()` coercion of params
   (`src/booksmart/websocket/history_api.py:846-849`) raises ValueError on non-numeric
   input → becomes internal_error (logged — none seen) — but a `since > before` or
   zero-window shape returning a BadRequest string would be invisible. Enumerate every
   BadRequestError string reachable from these three domains' request shapes and which
   client-side shapes trigger them.
E. Any difference between the three-domain PARALLEL hydrate (all at once on one
   socket) vs my serial probes: per-connection request concurrency limits, reqId
   collision handling, rate limiting (`server.py:915` keys on remote_address — behind
   caddy ALL clients share the proxy IP bucket; check whether request-level rate
   limiting can reject bursts of 3+ concurrent requests and what the client sees).

## OUTPUT
1. ROOT CAUSE verdict if the code proves one — or the ranked surviving hypotheses,
   each with the ONE discriminating experiment (exact command/probe) that would
   confirm or kill it.
2. Minimal fix plan (file:line) for each surviving hypothesis, split backend vs
   frontend ownership.
3. A "make it observable" appendix: the smallest patch set so this failure class can
   never be invisible again (client: log the swallowed rejection; server: log
   BadRequest rejections with action+domain+reason at INFO).
No prose padding. Findings numbered, most load-bearing first.
