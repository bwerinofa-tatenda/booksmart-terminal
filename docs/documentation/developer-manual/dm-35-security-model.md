# Section 35 — Security Model

> **Scope:** Secret management, WebSocket authentication, network exposure, and the `.env` security posture.

---

## 35.1 Secret Management — `.env` File, `.gitignore`, No Hardcoding

**File:** `.env.example`, `.gitignore`

All secrets (API keys, Telegram token, Rithmic credentials, DB password) live exclusively in `.env`. The `.gitignore` file lists `.env` so it is never committed. `.env.example` documents every required variable with placeholder values and is committed.

**Rule:** No secret value may appear in any Python, TypeScript, YAML, or TOML file. `pydantic-settings` reads from the environment (populated from `.env` at startup via `python-dotenv`). The C# bridge reads from environment variables in Docker.

Credentials that are no longer active should be rotated, not just deleted from `.env` — old API keys in version control history are a permanent leak risk.

---

## 35.2 WebSocket Server — No Authentication

**File:** `src/booksmart/websocket/server.py`

The WebSocket server at port 8765 has **no authentication**. Any client that can reach the port will receive the full event stream.

This is an intentional design for a private LAN/VPN deployment where the server is not publicly reachable. The expected deployment topology:

```
Internet → VPN/Firewall → Private network → host:8765
                                              ↑
                                         Frontend browser
```

**Warning:** Never expose port 8765 directly to the internet without adding an authentication layer (e.g. WebSocket token validation, nginx reverse proxy with basic auth). The event stream contains position-sensitive market intelligence.

---

## 35.3 Database Credentials

| Database | Credential Management |
|---|---|
| TimescaleDB | `DB_PASSWORD` env var; default is `booksmart_dev` (development only) |
| SQLite | File-system permissions; no password |

`DB_PASSWORD` in `docker-compose.yml` is read from the `.env` file. The `booksmart_dev` default must be overridden in any internet-adjacent deployment.

---

## 35.4 C# Bridge — Rithmic API Credentials

Rithmic credentials (`RITHMIC_USER`, `RITHMIC_PASSWORD`) are passed to the C# bridge container via `env_file: .env` in `docker-compose.yml`. They are never logged by the bridge — the `RithmicConfig` class logs config presence but not values.

---

## 35.5 Telegram Bot Token

The `TELEGRAM_BOT_TOKEN` grants full control over the bot. If leaked, an attacker can:
- Send arbitrary messages to all threads
- Read message history via the bot's API access
- Disable the bot

Rotate immediately via BotFather if compromised. The group ID (`TELEGRAM_GROUP_ID`) is not a secret — it is a public identifier — but it should still be stored in `.env` rather than hardcoded to avoid confusion.

---

## 35.6 Frontend — No Secrets in Client Code

The React frontend has no secrets. `VITE_WS_URL` is a WebSocket URL (not a credential). The only value in the frontend that requires care is `VITE_WS_URL` if it references a private network address — this should not be committed in a public repository.

The `client/.env.example` documents `VITE_WS_URL` with a localhost placeholder. The `client/.gitignore` excludes `.env.local`.
