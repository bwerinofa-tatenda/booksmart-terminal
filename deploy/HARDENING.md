# BookSmart frontend — security & deployment hardening (Phase 9)

Pre-go-live checklist for exposing the new web frontend on a public Hetzner VPS.
The **runtime** security is already in the app (shipped in P1/P3); this document
covers the **deployment edge** and the operational gates.

## What's already enforced in the app (P1/P3)

- **Session-login auth at the WS handshake.** A passphrase is verified
  (scrypt, constant-time) over a login-only connection; on success the server
  issues a short-lived HMAC session token. The authenticated session presents
  that token in the `booksmart-auth.<token>` subprotocol; `process_request`
  validates it **before the socket opens** (invalid/expired ⇒ 401, zero frames).
  A connection with no token is *login-only* — it gets no state, no events, no
  broadcast membership (zero data leak).
- **Fail-closed:** the server refuses to start unless `WS_AUTH_PASSPHRASE_HASH`
  and `WS_AUTH_SECRET` are set.
- **Origin allowlist** (when `WS_AUTH_ALLOWED_ORIGINS` is set) + **per-IP login
  rate-limiting / lockout**.
- **The app never publishes its port to the host** (the `8765` mapping was
  removed). Public exposure is the Caddy proxy's job only.

## 1. Secrets (generate on the host, store in `.env.prod`)

```bash
# WS_AUTH_PASSPHRASE_HASH — scrypt hash of your chosen passphrase (the passphrase
# itself is never stored anywhere):
python -c "from booksmart.websocket.auth import hash_passphrase; print(hash_passphrase('CHANGE-ME-strong-passphrase'))"

# WS_AUTH_SECRET — HMAC signing key for session tokens (>= 32 bytes of entropy):
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Add to `.env.prod` (gitignored — never commit secrets):

```ini
WS_AUTH_PASSPHRASE_HASH=scrypt$...        # from the command above
WS_AUTH_SECRET=...                        # from the command above
WS_AUTH_ALLOWED_ORIGINS=https://your.domain   # comma-separated; enforced when set
WS_AUTH_TOKEN_TTL_SECONDS=43200           # optional (default 12h)
# WS_HOST is set to 0.0.0.0 by the caddy overlay; do not set it for bare-metal.
CADDY_DOMAIN=your.domain                  # public hostname Caddy provisions TLS for
```

The frontend build needs `VITE_USE_MOCK=false` and `VITE_WS_URL` **UNSET** — the
app then connects same-origin to `wss://{location.host}/ws/{product}` (e.g.
`wss://your.domain/ws/gc`), which Caddy reverse-proxies. `scripts/deploy.ps1`
unsets it for exactly this reason. Do **not** set `VITE_WS_URL=wss://your.domain`:
`resolveWsUrl` returns the override verbatim (no `/ws/{product}` path), so it hits
the SPA fallback and the WebSocket upgrade fails. If you must override, give the
full path: `VITE_WS_URL=wss://your.domain/ws/gc`.

## 2. TLS reverse proxy (Caddy)

`deploy/Caddyfile` + `deploy/docker-compose.caddy.yml` add a Caddy service that
auto-provisions Let's Encrypt TLS for `$CADDY_DOMAIN` and proxies `wss://` to the
app's unpublished internal port. Bring the stack up with the overlay:

```bash
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml up -d
```

`CADDY_DOMAIN` must resolve (A/AAAA record) to the host, and ports 80+443 must be
reachable, for the ACME challenge to succeed.

> Linux host note: the base `docker-compose.yml` uses Windows volume paths
> (`D:/booksmart-data`). Repoint those to a Linux path (e.g. `/opt/booksmart-data`)
> before deploying.

## 3. Firewall — the Hetzner Cloud Firewall is MANDATORY (host `ufw` is NOT enough)

Use the **Hetzner Cloud Firewall** (network-level, applied at the hypervisor
*before* traffic reaches the host). Inbound allow ONLY:

- `443/tcp` (and `80/tcp` for the ACME challenge / HTTP→HTTPS redirect)
- `22/tcp` (SSH)

Everything else denied.

> **Why not `ufw`?** Docker publishes ports by inserting `DNAT` rules into the
> `nat`/`DOCKER` iptables chains, which are traversed **before** the `filter`
> `INPUT` chain that `ufw` manages. A host `ufw deny 5432` therefore does **not**
> block a Docker-published `5432:5432` — the packet is DNAT'd straight to the
> container. Host `ufw` alone is INSUFFICIENT for any Docker-published port; the
> Hetzner Cloud Firewall (or a Docker-aware `iptables`/`DOCKER-USER` ruleset) is
> the only reliable network-level control.

Defense in depth — both layers, not either/or:

1. **Ports unpublished (Fix applied):** the production overlay
   `deploy/docker-compose.caddy.yml` clears the host port mappings for `nats`
   (4222/8222) and `timescaledb` (5432) via `ports: !reset []`, so the prod
   stack (`-f docker-compose.yml -f deploy/docker-compose.caddy.yml`) never binds
   them to the host in the first place. Verify with
   `docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml config`
   — only caddy (80/443) should show host `ports`.
2. **Cloud firewall (this section):** even so, keep the Hetzner Cloud Firewall
   restricted to 443/80/22 as the network-level backstop, so a future compose
   change or a manually-run container can never accidentally re-expose 8765 /
   5432 / 4222 to the public internet.

(NATS is currently unauthenticated and Postgres defaults to `booksmart_dev` — see
§1; give them real credentials as well, since the internal Docker network is not a
trust boundary.)

## 4. SSH hardening

- Key-only auth: `PasswordAuthentication no`.
- `PermitRootLogin no` (use a sudo user).
- Consider fail2ban for the SSH + (optionally) the Caddy access log.

## 5. Go-live gates (do NOT deploy until all pass)

- [ ] `WS_AUTH_PASSPHRASE_HASH` + `WS_AUTH_SECRET` set (server fail-closes otherwise).
- [ ] `WS_AUTH_ALLOWED_ORIGINS` set to the real frontend origin.
- [ ] Caddy TLS provisioned; `wss://your.domain` upgrades successfully; a bad/absent
      token is rejected; login with the passphrase returns a token.
- [ ] **Hetzner Cloud Firewall** (not just host `ufw`): only 443/80/22 inbound;
      8765/5432/4222 not publicly reachable. Confirm the overlay unpublishes
      nats/timescaledb (`... config` shows host ports only for caddy) AND the
      cloud firewall denies them at the network layer (§3).
- [ ] SSH key-only, root login disabled.
- [ ] **Live-tick verification** — with the real Rithmic feed running, confirm the
      authenticated client receives live TRADE / PRICE_TICK / DEPTH_SNAPSHOT frames
      (the WS server is freshly re-wired into `main.py`, which has crash-looped prod
      before — smoke-test the boot + a live tick before trusting it).
- [ ] **`/security-review`** run over this branch's diff (auth gate, serving layer,
      handshake, token handling) with findings addressed.
- [ ] Nothing merged to `main` / deployed until the above are green and reviewed.
