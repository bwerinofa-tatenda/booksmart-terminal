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

The frontend build needs `VITE_USE_MOCK=false` and `VITE_WS_URL=wss://your.domain`.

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

## 3. Host firewall (only 443/80 + SSH)

Hetzner Cloud Firewall (or `ufw`) — inbound allow ONLY:

- `443/tcp` (and `80/tcp` for the ACME challenge / HTTP→HTTPS redirect)
- `22/tcp` (SSH)

Everything else denied. The app port (8765), Postgres (5432), NATS (4222/8222)
must **never** be publicly reachable — they stay on the Docker internal network
(and the base compose's host mappings for 5432/4222 should be removed or firewalled
on a public host).

## 4. SSH hardening

- Key-only auth: `PasswordAuthentication no`.
- `PermitRootLogin no` (use a sudo user).
- Consider fail2ban for the SSH + (optionally) the Caddy access log.

## 5. Go-live gates (do NOT deploy until all pass)

- [ ] `WS_AUTH_PASSPHRASE_HASH` + `WS_AUTH_SECRET` set (server fail-closes otherwise).
- [ ] `WS_AUTH_ALLOWED_ORIGINS` set to the real frontend origin.
- [ ] Caddy TLS provisioned; `wss://your.domain` upgrades successfully; a bad/absent
      token is rejected; login with the passphrase returns a token.
- [ ] Firewall: only 443/80/22 inbound; 8765/5432/4222 not publicly reachable.
- [ ] SSH key-only, root login disabled.
- [ ] **Live-tick verification** — with the real Rithmic feed running, confirm the
      authenticated client receives live TRADE / PRICE_TICK / DEPTH_SNAPSHOT frames
      (the WS server is freshly re-wired into `main.py`, which has crash-looped prod
      before — smoke-test the boot + a live tick before trusting it).
- [ ] **`/security-review`** run over this branch's diff (auth gate, serving layer,
      handshake, token handling) with findings addressed.
- [ ] Nothing merged to `main` / deployed until the above are green and reviewed.
