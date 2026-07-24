# Codex investigation brief — get ES/NQ WebSocket online (read-only)

READ-ONLY code investigation in this repo. Write nothing, run no docker commands, never
open `.env*` except `.env.example`. Cite `file:line` for every claim. Runtime facts you
must take as given (gathered by the orchestrator; do not re-derive):

- Three product app containers (GC/ES/NQ) from this repo's docker-compose.yml, plus a
  caddy reverse proxy managed OUT of this repo (separate checkout) routing
  `/ws/gc|es|nq` → `booksmart[-es|-nq]:8765` on the compose network.
- The GC container was recreated out-of-band and currently runs
  `WS_HOST=0.0.0.0`, `WS_AUTH_ENABLED=true`, `WS_AUTH_SECRET=<set>`,
  `WS_AUTH_PASSPHRASE_HASH=<set>`, `WS_AUTH_ALLOWED_ORIGINS=https://localhost` — its WS
  works through caddy. The ES/NQ containers run only `WS_AUTH_ENABLED=false`,
  `WS_PORT=8765` → their WS servers never start → caddy gets connection-refused.
- HAZARD: this repo's docker-compose.yml still pins `WS_AUTH_ENABLED: "false"` on ALL
  THREE app services — compose and GC's runtime have drifted; a future recreate would
  strip GC's auth. Your deliverable must make compose the declarative source of truth.

## Questions (answer from code, in this order)

A. **WS server contract.** From `src/booksmart/websocket/server.py` + its wiring in
   `src/booksmart/main.py`: the exact start conditions (what `WS_AUTH_ENABLED=false`
   does; what `true` without SECRET/HASH does — the fail-closed RuntimeError); the
   `WS_HOST` default (`server.py:270-273` — what `self.HOST` is) and why 0.0.0.0 is
   needed behind caddy; whether `mode: observe` profiles (ES/NQ) suppress or alter WS
   server startup or payloads anywhere.

B. **Handshake surface.** Does the server validate the URL path (does `/ws/es` reach it
   or must caddy strip the prefix — what path does the server expect)? Exact
   `WS_AUTH_ALLOWED_ORIGINS` matching semantics (scheme/port sensitivity — would
   `https://localhost` match a browser origin `https://localhost:443`?). Anything else
   the handshake checks that a reverse proxy must preserve (headers, subprotocols).

C. **Product scoping.** Scan `src/booksmart/websocket/` for GC-only assumptions that
   would break an ES/NQ socket AFTER it connects (panels/actions reading GC-shaped
   config, options/hedging assumptions, hardcoded product roots, tables an ES/NQ
   process would not populate). List each with file:line and whether it errors, returns
   empty, or degrades silently.

D. **The compose delta.** Exact minimal edit to this repo's `docker-compose.yml` so all
   three app services declaratively carry: `WS_HOST: 0.0.0.0`,
   `WS_AUTH_ENABLED: "true"`, secret + hash via required interpolation
   (`${WS_AUTH_SECRET:?...}` / `${WS_AUTH_PASSPHRASE_HASH:?...}` — values live in the
   operator's machine-local env file, never committed), and
   `WS_AUTH_ALLOWED_ORIGINS: ${WS_AUTH_ALLOWED_ORIGINS:-https://localhost}`. Confirm
   whether `.env.example` needs a doc update (var names only). State which containers
   must be recreated and the exact commands (recreate, not restart — env changes need
   recreate; note any port-publish caveat you can see in the compose file).

E. **Other blockers to "ES/NQ online".** Anything else in code that would keep the
   ES/NQ tiles dead or lying after the socket connects: WS DB reads (which DSN/role do
   websocket data paths use — rw `DATABASE_URL` or `BOOKSMART_RO_URL`?), hydrate paths
   touching tables/queries that need grants, per-product thread/feature gates. Backend
   repo scope only; frontend/caddy internals are out of scope.

## Output
Findings numbered, most load-bearing first, each with file:line + one-line consequence.
Then: the compose edit block, the `.env.prod` VAR NAMES to add (no values), the recreate
+ verification commands (include an in-network handshake probe distinguishing
connection-refused / 401 / 101), and a risk list. No prose padding.
