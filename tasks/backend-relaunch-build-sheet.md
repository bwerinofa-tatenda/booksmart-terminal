# Backend relaunch build sheet — 2026-07-19

## Commit A — Add missing runtime-persistence schema

### `alembic/versions/0022_runtime_persistence_schema.py`

Head is `0021`; follow its `_SCHEMA` pattern (`alembic/versions/0021_user_settings.py:19-43`). The four-object audit found only the requested drift:

| Object | Drift at `0021` | Runtime confirmation |
|---|---|---|
| `signal_attempts` | Missing nullable `decision_json TEXT`; 0018 already removed killzone fields (`alembic/versions/0014_booksmart_data_schema.py:89-117`, `alembic/versions/0018_drop_killzone_columns.py:28-55`) | Attempt writer supplies serialized decisions (`src/booksmart/signals/attempts.py:124-204`, `src/booksmart/ai/orchestrator.py:1475-1499`) |
| `staging_signal_attempts` | Missing nullable `decision_json TEXT`; lineage fields already exist (`alembic/versions/0014_booksmart_data_schema.py:119-150`) | Shadow writer supplies serialized decisions (`src/booksmart/signals/attempts.py:389-475`, `src/booksmart/ai/orchestrator.py:1556-1575`) |
| `staging_mech_directives` | Table absent | Writer supplies every model field except generated `id` (`src/booksmart/signals/repository.py:815-893`, `src/booksmart/core/booksmart_data_models.py:252-300`) |
| `regime_transitions` | Table and two indexes absent | Row adapter supplies every persisted field except generated `id`; `direction` and `message` are deliberately not persisted (`src/booksmart/core/models.py:665-687`, `src/booksmart/core/booksmart_data_models.py:478-509`) |

`BatchWriter` maps `regime_transition` to `BdRegimeTransitionModel` and performs the generic insert (`src/booksmart/recorder/batch_writer.py:77-82`, `src/booksmart/recorder/batch_writer.py:317-349`). Main queues those rows (`src/booksmart/main.py:349-380`). No additional drift exists within these four model/table pairs.

```python
"""Add missing runtime persistence schema objects.

Revision ID: 0022
Revises: 0021
Create Date: 2026-07-19
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0022"
down_revision: Union[str, None] = "0021"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"


def upgrade() -> None:
    op.create_table(
        "staging_mech_directives",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("cycle_id", sa.Text(), nullable=True),
        sa.Column("panel_id", sa.Text(), nullable=True),
        sa.Column("instrument", sa.Text(), nullable=True),
        sa.Column("brief_mode", sa.Text(), nullable=False),
        sa.Column("regime", sa.Text(), nullable=True),
        sa.Column("bias", sa.Text(), nullable=True),
        sa.Column("conviction", sa.Text(), nullable=True),
        sa.Column("primary_p", sa.Float(), nullable=True),
        sa.Column("dimensions_aligned", sa.Integer(), nullable=True),
        sa.Column("invalidation", sa.Text(), nullable=True),
        sa.Column("squeeze_watch", sa.Text(), nullable=True),
        sa.Column("alt1_bias", sa.Text(), nullable=True),
        sa.Column("alt1_p", sa.Float(), nullable=True),
        sa.Column("alt1_activation", sa.Text(), nullable=True),
        sa.Column("alt2_bias", sa.Text(), nullable=True),
        sa.Column("alt2_p", sa.Float(), nullable=True),
        sa.Column("alt2_activation", sa.Text(), nullable=True),
        sa.Column("rules_fired", sa.Text(), nullable=True),
        sa.Column("digest_text", sa.Text(), nullable=True),
        sa.Column("brain_regime", sa.Text(), nullable=True),
        sa.Column("brain_bias", sa.Text(), nullable=True),
        sa.Column("brain_conviction", sa.Text(), nullable=True),
        sa.Column("brain_primary_p", sa.Float(), nullable=True),
        sa.Column("brain_malformed", sa.Boolean(), nullable=True),
        sa.Column("brain_text", sa.Text(), nullable=True),
        sa.Column("match_bias", sa.Boolean(), nullable=True),
        sa.Column("match_regime", sa.Boolean(), nullable=True),
        sa.Column("match_conviction", sa.Boolean(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        schema=_SCHEMA,
    )

    op.create_table(
        "regime_transitions",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("axis", sa.Text(), nullable=False),
        sa.Column("window", sa.Text(), nullable=False),
        sa.Column("previous_label", sa.Text(), nullable=False),
        sa.Column("new_label", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("magnitude", sa.Float(), nullable=True),
        sa.Column("vol_regime", sa.Text(), nullable=True),
        sa.Column("window_fill_pct", sa.Float(), nullable=True),
        sa.Column("confirmed_minutes", sa.Integer(), nullable=False),
        sa.Column("grade", sa.Text(), nullable=True),
        sa.Column("conjunction_json", sa.Text(), nullable=True),
        sa.Column("advisory_sent", sa.Boolean(), nullable=False),
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_bd_regtrans_created_at",
        "regime_transitions",
        ["created_at"],
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_bd_regtrans_kind",
        "regime_transitions",
        ["kind"],
        schema=_SCHEMA,
    )

    op.add_column(
        "signal_attempts",
        sa.Column("decision_json", sa.Text(), nullable=True),
        schema=_SCHEMA,
    )
    op.add_column(
        "staging_signal_attempts",
        sa.Column("decision_json", sa.Text(), nullable=True),
        schema=_SCHEMA,
    )


def downgrade() -> None:
    op.drop_column("staging_signal_attempts", "decision_json", schema=_SCHEMA)
    op.drop_column("signal_attempts", "decision_json", schema=_SCHEMA)
    op.drop_table("regime_transitions", schema=_SCHEMA)
    op.drop_table("staging_mech_directives", schema=_SCHEMA)
```

`advisory_sent` has no database default because its ORM default is Python-side and the runtime row adapter always supplies it (`src/booksmart/core/booksmart_data_models.py:501`, `src/booksmart/core/models.py:679-686`). Plain `op.*` operations are correct despite the async Alembic connection wrapper (`alembic/env.py:61-85`).

### `tests/test_migration_0022.py`

Follow the import-by-path and mocked-operation conventions in `tests/test_migration_0020.py:15-41` and `tests/test_migration_0013.py:68-115`.

Add assertions for:

- `revision == "0022"` and `down_revision == "0021"`.
- Exact schema, column names, types, nullability, primary keys and identity modes for both new tables.
- `regime_transitions.id` uses `Identity(always=True)`.
- Exactly `ix_bd_regtrans_created_at` and `ix_bd_regtrans_kind`.
- Both added `decision_json` columns are nullable `Text`.
- `upgrade()` emits two `create_table`, two `create_index`, and two `add_column` operations.
- `downgrade()` emits two `drop_column` and two `drop_table` operations.

### `scripts/test_migrations_timescale.ps1`

The harness enumerates expected tables (`scripts/test_migrations_timescale.ps1:44-51`) and already exercises upgrade, `downgrade -1`, and re-upgrade (`scripts/test_migrations_timescale.ps1:260-335`).

Extend it to:

- Include `user_settings`, `staging_mech_directives`, and `regime_transitions` in the head table assertions.
- Assert both `decision_json` columns exist and are nullable.
- Assert both regime indexes exist.
- Assert regime `id` is identity `ALWAYS`; mech-directive `id` is identity `BY DEFAULT`.
- After `downgrade -1`, assert Alembic is at `0021`, the two new tables are absent, both added columns are absent, and `user_settings` remains.
- Re-upgrade and repeat all `0022` assertions.

No runtime model or writer changes belong in Commit A.

## Commit B — Launch GC/ES/NQ processes and remap Telegram delivery

The allowed feature keys and enums are defined in `src/booksmart/products/profiles.py:168-186`. `archetype_construction: shadow` is accepted; only `enforce` is currently rejected, and construction may not outrank emission (`src/booksmart/products/profiles.py:204-231`).

### `config/profiles/gc.yaml`

```yaml
meta:
  id: gc
  description: "GC live"

instances:
  - instance_id: gc
    product: GC
    template: config/templates/gc-default.yaml
    mode: live
    delivery:
      chat_id: "-1004419477368"
      tag_messages: true
      threads:
        briefs: 12
        signals: 14
        news: 6
        monitoring: 1
    features:
      options: true
      news: broadcast
      emission_decision: enforce
      archetype_construction: shadow
```

The live-chat guard accepts the locked nonzero chat ID (`src/booksmart/products/profiles.py:312-321`). Categories omitted from the four-entry whitelist resolve to `None` and are suppressed at the Telegram send choke point (`src/booksmart/products/profiles.py:380-404`, `src/booksmart/telegram/bot.py:303-320`).

Set `tag_messages: true` to express product tagging in the shared group, subject to the implementation contradiction below. The production GC template remains unchanged (`config/templates/gc-default.yaml:1-6`).

The slim map removes the dedicated Large Trades and Key Levels command surfaces: those are the only two inbound thread dispatches currently implemented (`src/booksmart/telegram/bot.py:405-413`), with their mutations handled at `src/booksmart/telegram/bot.py:414-495`. There is no liquidity-thread inbound handler.

### `config/profiles/es-draft.yaml`

```yaml
meta:
  id: es-draft
  description: "ES observation soak - broadcasts suppressed"

instances:
  - instance_id: es
    product: ES
    template: config/templates/es-draft.yaml
    mode: observe
    delivery:
      chat_id: "-1004419477368"
      tag_messages: true
      threads:
        briefs: 2
        signals: 4
        news: 6
        monitoring: 1
    features:
      options: true
      news: fetch
      uoa: true
      cross_context:
        - NQ
      emission_decision: shadow
      archetype_construction: shadow
```

### `config/profiles/nq-draft.yaml`

```yaml
meta:
  id: nq-draft
  description: "NQ observation soak - broadcasts suppressed"

instances:
  - instance_id: nq
    product: NQ
    template: config/templates/nq-draft.yaml
    mode: observe
    delivery:
      chat_id: "-1004419477368"
      tag_messages: true
      threads:
        briefs: 8
        signals: 10
        news: 6
        monitoring: 1
    features:
      options: true
      news: fetch
      uoa: true
      cross_context:
        - ES
      emission_decision: shadow
      archetype_construction: shadow
```

Both templates load and have their required structural anchors, but remain explicitly draft/un-calibrated observation templates (`config/templates/es-draft.yaml:1-7`, `config/templates/es-draft.yaml:86-112`, `config/templates/nq-draft.yaml:1-7`, `config/templates/nq-draft.yaml:86-112`). No template edits belong in this commit.

### `docker-compose.yml`

Use one ignored `.env.prod` as both the service environment source and the `--env-file` interpolation source. Map one of three machine-local token variables into the generic `TELEGRAM_BOT_TOKEN` per process. `.env.prod` is already ignored; no `.gitignore` change is required (`.gitignore:21-25`).

Replace the current `booksmart` and `watchdog` blocks and add the ES/NQ blocks below. Keep `nats`, `rithmic-bridge`, and `timescaledb` unchanged.

```yaml
services:
  booksmart:
    build: .
    env_file: .env.prod
    environment:
      BOOKSMART_PROFILE: config/profiles/gc.yaml
      TELEGRAM_BOT_TOKEN: "${GC_TELEGRAM_BOT_TOKEN:?set GC_TELEGRAM_BOT_TOKEN in .env.prod}"
      GC_TELEGRAM_BOT_TOKEN: ""
      ES_TELEGRAM_BOT_TOKEN: ""
      NQ_TELEGRAM_BOT_TOKEN: ""
      DATABASE_URL: postgresql+asyncpg://booksmart:${DB_PASSWORD:-booksmart_dev}@timescaledb:5432/booksmart
      DATA_ROOT: /app/data
      NATS_URL: nats://nats:4222
      BARS_NATS_URL: nats://nats:4222
      FEED_MODE: nats
      WS_AUTH_ENABLED: "false"
    depends_on:
      timescaledb:
        condition: service_healthy
      nats:
        condition: service_healthy
      rithmic-bridge:
        condition: service_started
    volumes:
      - D:/booksmart-data:/app/data
      - ./skills:/app/skills
      - ./config:/app/config
    restart: unless-stopped

  booksmart-es:
    build: .
    env_file: .env.prod
    environment:
      BOOKSMART_PROFILE: config/profiles/es-draft.yaml
      TELEGRAM_BOT_TOKEN: "${ES_TELEGRAM_BOT_TOKEN:?set ES_TELEGRAM_BOT_TOKEN in .env.prod}"
      GC_TELEGRAM_BOT_TOKEN: ""
      ES_TELEGRAM_BOT_TOKEN: ""
      NQ_TELEGRAM_BOT_TOKEN: ""
      DATABASE_URL: postgresql+asyncpg://booksmart:${DB_PASSWORD:-booksmart_dev}@timescaledb:5432/booksmart
      DATA_ROOT: /app/data/es
      NATS_URL: nats://nats:4222
      BARS_NATS_URL: nats://nats:4222
      FEED_MODE: nats
      WS_AUTH_ENABLED: "false"
    depends_on:
      timescaledb:
        condition: service_healthy
      nats:
        condition: service_healthy
      rithmic-bridge:
        condition: service_started
    volumes:
      - D:/booksmart-data:/app/data
      - ./skills:/app/skills
      - ./config:/app/config
    restart: unless-stopped

  booksmart-nq:
    build: .
    env_file: .env.prod
    environment:
      BOOKSMART_PROFILE: config/profiles/nq-draft.yaml
      TELEGRAM_BOT_TOKEN: "${NQ_TELEGRAM_BOT_TOKEN:?set NQ_TELEGRAM_BOT_TOKEN in .env.prod}"
      GC_TELEGRAM_BOT_TOKEN: ""
      ES_TELEGRAM_BOT_TOKEN: ""
      NQ_TELEGRAM_BOT_TOKEN: ""
      DATABASE_URL: postgresql+asyncpg://booksmart:${DB_PASSWORD:-booksmart_dev}@timescaledb:5432/booksmart
      DATA_ROOT: /app/data/nq
      NATS_URL: nats://nats:4222
      BARS_NATS_URL: nats://nats:4222
      FEED_MODE: nats
      WS_AUTH_ENABLED: "false"
    depends_on:
      timescaledb:
        condition: service_healthy
      nats:
        condition: service_healthy
      rithmic-bridge:
        condition: service_started
    volumes:
      - D:/booksmart-data:/app/data
      - ./skills:/app/skills
      - ./config:/app/config
    restart: unless-stopped

  watchdog:
    build: .
    command: python -m booksmart.monitoring
    env_file: .env.prod
    environment:
      BOOKSMART_PROFILE: config/profiles/gc.yaml
      TELEGRAM_BOT_TOKEN: "${GC_TELEGRAM_BOT_TOKEN:?set GC_TELEGRAM_BOT_TOKEN in .env.prod}"
      GC_TELEGRAM_BOT_TOKEN: ""
      ES_TELEGRAM_BOT_TOKEN: ""
      NQ_TELEGRAM_BOT_TOKEN: ""
      DATABASE_URL: postgresql+asyncpg://booksmart:${DB_PASSWORD:-booksmart_dev}@timescaledb:5432/booksmart
    depends_on:
      timescaledb:
        condition: service_healthy
    volumes:
      - ./config:/app/config
    restart: unless-stopped
```

All app services need persistent data paths because runtime logs and state use `DATA_ROOT`; segregating ES/NQ prevents the three processes sharing one rotating log/state location (`src/booksmart/main.py:1274-1278`, `src/booksmart/core/logging.py:30-32`, `src/booksmart/core/logging.py:70-82`). GC keeps `/app/data`, preserving the existing manual-trigger path (`src/booksmart/main.py:2561-2569`).

`BARS_NATS_URL` must be overridden because `.env.example` documents a host-native `localhost` value (`.env.example:303-315`, `src/booksmart/feeds/bars/config.py:8-20`). The app blocks expose no host ports; `WS_AUTH_ENABLED=false` prevents the WebSocket server binding (`src/booksmart/websocket/server.py:370-380`).

One watchdog is sufficient for the sole live product, but it must be pinned to GC because monitoring loads a required profile and derives one product/instrument from it (`src/booksmart/monitoring/__main__.py:7-15`, `src/booksmart/monitoring/watchdog.py:34-49`). It uses `TELEGRAM_GROUP_ID` and the monitoring thread from `TelegramConfig`, not the profile delivery map (`src/booksmart/monitoring/watchdog.py:118-126`).

### `.env.example`

Amend the profile guidance:

```dotenv
# ── Product Profile (host-native/single-process only) ──
# Docker Compose pins BOOKSMART_PROFILE separately for GC, ES, NQ, and watchdog.
# For a host-native process, select the SessionProfile explicitly.
BOOKSMART_PROFILE=config/profiles/gc.yaml
```

Replace the Telegram section with:

```dotenv
# ── Telegram ──
# Docker Compose resolves these from the operator's machine-local .env.prod and
# maps exactly one into TELEGRAM_BOT_TOKEN for each product process.
GC_TELEGRAM_BOT_TOKEN=
ES_TELEGRAM_BOT_TOKEN=
NQ_TELEGRAM_BOT_TOKEN=

# Host-native/single-process token only.
TELEGRAM_BOT_TOKEN=

# Telegram API credentials for the Telethon news scraper.
TELEGRAM_API_ID=
TELEGRAM_API_HASH=

# Standalone watchdog destination. Product apps use profile delivery.chat_id.
TELEGRAM_GROUP_ID=-1004419477368

# Topic routing belongs to SessionProfile YAML in a multi-service deployment.
# Do not define TELEGRAM_*_THREAD_ID overrides in .env.prod.
TELEGRAM_DELTA_RETURNS_MODE=both
```

### Profile tests

Update:

- `tests/test_session_profile.py:99-113` for GC’s exact four-topic map, `tag_messages`, mode and feature modes.
- `tests/test_session_profile.py:225-248` to prove the four present categories resolve and every omitted category resolves to `None`.
- Old 15-topic parity assertions at `tests/test_session_profile.py:298-320` to the slim topology.
- Alias precedence tests to use a purpose-built test profile containing the relevant category.
- `tests/test_es_nq_products.py:266-280` for real chat IDs, exact maps, `news: fetch`, `uoa`, cross-context and both shadow modes.
- Keep the three-profile boot coverage at `tests/integration/test_wp8_boot_smoke.py:34-98`.

### Bridge/options constraints

- Set `RITHMIC_FRONT_MONTH_TRACK=GC:COMEX,ES:CME,NQ:CME`; the bridge parses comma-separated symbol/exchange pairs (`services/rithmic-bridge/src/Configuration/RithmicConfig.cs:81-93`).
- Set `RITHMIC_INSTRUMENTS` explicitly blank. If unset, the bridge subscribes to stale static default `GCM6:COMEX`; blank produces no static instruments, leaving front-month tracking and app commands authoritative (`services/rithmic-bridge/src/Configuration/RithmicConfig.cs:67-79`, `services/rithmic-bridge/src/Rithmic/RithmicConnection.cs:105-108`).
- Leave `OPTIONS_PROVIDER` unset. Product profiles select Rithmic for GC and CBOE for ES/NQ; a shared incompatible override aborts ES/NQ boot (`src/booksmart/main.py:1861-1883`).
- ES/NQ with blank `CBOE_BASE_URL` are degraded but non-fatal: connect warns, fetch returns no chain, and main continues (`src/booksmart/options/feeds/cboe_feed.py:131-143`, `src/booksmart/options/feeds/cboe_feed.py:219-230`, `src/booksmart/main.py:4869-4887`).
- UOA uses a separate engine-less NATS/Rithmic options tap and is independent of CBOE analytics (`src/booksmart/main.py:2046-2099`, `src/booksmart/main.py:4891-4912`, `src/booksmart/options/feeds/factory.py:245-295`).

## Verification gates

### Commit A

```powershell
$env:PYTHONPATH = "src"

python -m pytest `
  tests/test_migration_0022.py `
  tests/test_migration_0020.py `
  tests/test_migration_0013.py `
  tests/ai/test_mech_directive_diff.py `
  tests/signals/test_regime_transition_loop.py `
  tests/signals/test_emission_wiring.py `
  tests/signals/test_construction_wiring.py `
  -q

python -m ruff check src scripts tests alembic/versions/0022_runtime_persistence_schema.py

powershell -File scripts/test_migrations_timescale.ps1
```

Expected:

- All named tests green.
- Ruff green.
- Scratch database upgrades to `0022`.
- `downgrade -1` lands on `0021`, removes exactly the two tables and two columns, and retains `user_settings`.
- Re-upgrade restores all `0022` objects.

Do not add an “autogenerate empty diff” gate. Alembic imports incomplete application metadata and `include_object` permits reflected-only tables (`alembic/env.py:15-38`); valid tables such as `minute_bars` live in an unimported model module (`src/booksmart/feeds/bars/repository.py:40-59`), so global `alembic check` would report unrelated removals.

### Commit B

```powershell
$env:PYTHONPATH = "src"

python -m pytest `
  tests/test_session_profile.py `
  tests/test_es_nq_products.py `
  tests/integration/test_wp8_boot_smoke.py `
  tests/options/test_cboe_feed.py `
  tests/options/test_options_spec_wp1c.py `
  -q

python -m ruff check src scripts tests

docker compose --env-file .env.prod -p booksmart config --quiet
docker compose --env-file .env.prod -p booksmart config --services
```

Expected services include:

```text
booksmart
booksmart-es
booksmart-nq
watchdog
nats
rithmic-bridge
timescaledb
```

Expected profile modes:

- GC: `live`, emission `enforce`, construction `shadow`.
- ES: `observe`, emission `shadow`, construction `shadow`.
- NQ: `observe`, emission `shadow`, construction `shadow`.
- No application service publishes a host port.

The mandatory `PYTHONPATH=src` prefix avoids the known stale editable-install target (`tasks/lessons.md:91-97`). Do not use full-suite-green as a gate.

## Operator runbook

### 1. Edit `.env.prod`

Remove shared process settings now pinned by Compose:

- `BOOKSMART_PROFILE`
- `TELEGRAM_BOT_TOKEN`

Add and populate without committing values:

- `GC_TELEGRAM_BOT_TOKEN`
- `ES_TELEGRAM_BOT_TOKEN`
- `NQ_TELEGRAM_BOT_TOKEN`

Re-point:

- `TELEGRAM_GROUP_ID` to the new supergroup; watchdog still consumes it.

Delete all profile-routing overrides:

- `TELEGRAM_LIQUIDITY_THREAD_ID`
- `TELEGRAM_KEY_LEVELS_THREAD_ID`
- `TELEGRAM_SVI_THREAD_ID`
- `TELEGRAM_VPIN_THREAD_ID`
- `TELEGRAM_SIGNALS_THREAD_ID`
- `TELEGRAM_DELTA_THREAD_ID`
- `TELEGRAM_LIQUIDITY_MARKER_THREAD_ID`
- `TELEGRAM_STACKPULL_THREAD_ID`
- `TELEGRAM_HEDGING_THREAD_ID`
- `TELEGRAM_HEDGING_0DTE_THREAD_ID`
- `TELEGRAM_SIGNALS_STAGING_THREAD_ID`
- `TELEGRAM_LARGE_TRADES_THREAD_ID`
- `TELEGRAM_ABSORPTION_THREAD_ID`
- `TELEGRAM_MONITORING_THREAD_ID`
- `TELEGRAM_UOA_THREAD_ID`
- `TELEGRAM_BRIEFS_THREAD_ID`
- `TELEGRAM_NEWS_THREAD_ID`

These are the canonical category overrides and aliases (`src/booksmart/products/profiles.py:46-69`). Removing `TELEGRAM_SIGNALS_STAGING_THREAD_ID` is also necessary because the specialist digest reads it directly (`src/booksmart/main.py:3370-3395`).

Set:

```dotenv
AI_BRIEF_MODE=mech_shadow
AI_PRICE_REGIME_ENABLED=true
AI_VOL_REGIME_ENABLED=true
BARS_LOOKBACK_HOURS=25
AI_REGIME_TRANSITION_ENABLED=true
RITHMIC_FRONT_MONTH_TRACK=GC:COMEX,ES:CME,NQ:CME
RITHMIC_INSTRUMENTS=
```

The bar/regime co-requisite is documented at `.env.example:303-331`.

Delete shared product-specific overrides:

- `RITHMIC_ROOT_SYMBOL`
- `RITHMIC_CONTRACT_OVERRIDE`
- `NATS_INSTRUMENTS`
- `OPTIONS_PROVIDER`
- `OPTIONS_SYMBOL`
- `OPTIONS_RITHMIC_UNDERLYING`
- `RITHMIC_UNDERLYING`

A mismatched root or contract override aborts profile-bound startup (`src/booksmart/core/active_instrument.py:155-198`); `NATS_INSTRUMENTS` is a stale fallback surface (`src/booksmart/core/active_instrument.py:416-423`). Blank/default `OPTIONS_SYMBOL` is relabelled from the active product; an explicit nondefault value is retained incorrectly across products (`src/booksmart/main.py:1242-1260`).

`CBOE_BASE_URL` may remain unset for the initial degraded ES/NQ soak.

### 2. Validate and build

Do not use `scripts/deploy.ps1` for this backend-only relaunch. It always includes the Caddy overlay, builds and swaps the SPA, and its rollback/health list omits ES/NQ (`scripts/deploy.ps1:11-33`, `scripts/deploy.ps1:201-287`, `scripts/deploy.ps1:391-396`, `scripts/deploy.ps1:461-482`).

```powershell
docker compose --env-file .env.prod -p booksmart config --quiet

docker compose --env-file .env.prod -p booksmart build `
  booksmart `
  booksmart-es `
  booksmart-nq `
  watchdog `
  rithmic-bridge
```

### 3. Start database/NATS and apply migration

```powershell
docker compose --env-file .env.prod -p booksmart up -d timescaledb nats

docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
  pg_isready -U booksmart -d booksmart

docker compose --env-file .env.prod -p booksmart run --rm --no-deps `
  booksmart alembic current

docker compose --env-file .env.prod -p booksmart run --rm --no-deps `
  booksmart alembic upgrade head

docker compose --env-file .env.prod -p booksmart run --rm --no-deps `
  booksmart alembic current
```

Expected Alembic head: `0022`.

### 4. Start the backend stack

```powershell
docker compose --env-file .env.prod -p booksmart up -d `
  timescaledb `
  nats `
  rithmic-bridge `
  booksmart `
  booksmart-es `
  booksmart-nq `
  watchdog

docker compose --env-file .env.prod -p booksmart ps
```

### 5. Confirm bridge readiness and instruments

```powershell
@'
import asyncio
import json
import nats

async def main():
    nc = await nats.connect("nats://nats:4222")
    sub = await nc.subscribe("rithmic.status")
    msg = await sub.next_msg(timeout=15)
    print(json.dumps(json.loads(msg.data), indent=2))
    await nc.close()

asyncio.run(main())
'@ | docker compose --env-file .env.prod -p booksmart exec -T booksmart python -
```

Require `state` to reach `STREAMING`; `CONNECTED` is transitional. The payload publishes `state`, not a `connected=true` boolean (`services/rithmic-bridge/src/Metrics/BridgeMetrics.cs:118-160`, `services/rithmic-bridge/src/Metrics/BridgeMetrics.cs:168-207`).

```powershell
docker compose --env-file .env.prod -p booksmart logs --since 15m rithmic-bridge |
  Select-String "rithmic.config_loaded|rithmic.connected|rithmic.front_month_subscribe"

docker compose --env-file .env.prod -p booksmart logs --since 15m `
  booksmart booksmart-es booksmart-nq |
  Select-String "Session profile loaded|Active instrument|CboeOptionsFeed connected|UOA CME tap connected"
```

Require three `Session profile loaded` lines with the correct product/mode (`src/booksmart/main.py:1369-1379`), three product-appropriate active instruments (`src/booksmart/main.py:1560`, `src/booksmart/main.py:4846-4856`), and ES/NQ UOA tap connections (`src/booksmart/main.py:4905-4910`).

### 6. Confirm schema and writes

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
  psql -U booksmart -d booksmart -v ON_ERROR_STOP=1 -c "
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'booksmart_data'
  AND table_name IN ('staging_mech_directives', 'regime_transitions')
ORDER BY table_name;

SELECT table_name, column_name, is_nullable, data_type
FROM information_schema.columns
WHERE table_schema = 'booksmart_data'
  AND table_name IN ('signal_attempts', 'staging_signal_attempts')
  AND column_name = 'decision_json'
ORDER BY table_name;"
```

Trigger a GC brief:

```powershell
Set-Content `
  -Path "D:\booksmart-data\runtime_triggers\brief_now.txt" `
  -Value "relaunch smoke $(Get-Date -Format o)" `
  -NoNewline
```

Then verify:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
  psql -U booksmart -d booksmart -v ON_ERROR_STOP=1 -c "
SELECT created_at, instrument, brief_mode, regime, bias
FROM booksmart_data.staging_mech_directives
WHERE brief_mode = 'mech_shadow'
ORDER BY created_at DESC
LIMIT 10;

SELECT 'signal_attempts' AS source,
       count(*) FILTER (
         WHERE decision_json IS NOT NULL
           AND btrim(decision_json) <> ''
       ) AS populated
FROM booksmart_data.signal_attempts
UNION ALL
SELECT 'staging_signal_attempts',
       count(*) FILTER (
         WHERE decision_json IS NOT NULL
           AND btrim(decision_json) <> ''
       )
FROM booksmart_data.staging_signal_attempts;"
```

Test `regime_transitions` identity and writability without retaining probe data:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb `
  psql -U booksmart -d booksmart -v ON_ERROR_STOP=1 -c "
BEGIN;
INSERT INTO booksmart_data.regime_transitions (
    created_at,
    instrument,
    axis,
    window,
    previous_label,
    new_label,
    kind,
    confirmed_minutes,
    advisory_sent
) VALUES (
    now(),
    'GC',
    'price',
    '1h',
    'neutral',
    'bullish',
    'onset',
    3,
    false
)
RETURNING id;
ROLLBACK;"
```

### 7. Confirm delivery

- GC manual brief lands in topic `12`.
- GC signal lands in topic `14`.
- One GC news post lands in shared topic `6`.
- Watchdog monitoring lands in topic `1`.
- ES and NQ profile logs show `mode=observe`.
- During passive soak, neither ES nor NQ bot posts to topics `2`, `4`, `6`, `8`, `10`, or `1`; do not issue inbound commands while checking zero-send behavior.
- Watch GC logs for the first actual construction disagreement:

```powershell
docker compose --env-file .env.prod -p booksmart logs -f booksmart |
  Select-String "construction.divergence"
```

`construction.divergence` is conditional on an actual counterfactual block or tier difference, so absence during a quiet/no-signal interval is not a startup failure (`src/booksmart/ai/orchestrator.py:1448-1474`).

## Contradictions (repo vs brief)

1. The brief locates attempt writes in `src/booksmart/signals/repository.py`; that file contains the mech-directive insert, while attempt writes are in `src/booksmart/signals/attempts.py:124-204` and `src/booksmart/signals/attempts.py:389-475`.

2. `features.news: fetch` is not fetch-only. Main converts every news mode other than `off` into both fetch and broadcast, and the scheduled job calls `broadcast_news` (`src/booksmart/main.py:2103-2118`, `src/booksmart/main.py:3404-3428`). ES/NQ remain silent only because they are currently `observe`; promoting either to live would post news.

3. `tag_messages` is parsed (`src/booksmart/products/profiles.py:91-104`, `src/booksmart/products/profiles.py:265-284`) but is not passed into `BookSmartBot` or otherwise consumed (`src/booksmart/main.py:2501-2525`). Setting it true currently has no output effect.

4. The brief refers to three inbound-command threads. Code dispatches only Large Trades and Key Levels; no liquidity inbound handler exists (`src/booksmart/telegram/bot.py:405-495`).

5. `mode: observe` suppresses sends through `_send_to_topic`, but direct command replies use `message.reply_text` outside that choke point (`src/booksmart/telegram/bot.py:288-320`). `/signal_stats` is registered for every bot and accepted from the configured group (`src/booksmart/telegram/bot.py:115-128`, `src/booksmart/telegram/bot.py:497-521`). “Zero outbound sends” is therefore true only for passive/scheduled delivery.

6. The claimed “one precedence rule everywhere” has an exception: the daily specialist digest reads `tg_config.signals_staging_thread_id` directly instead of the resolved profile whitelist (`src/booksmart/main.py:3370-3395`). Removing `TELEGRAM_SIGNALS_STAGING_THREAD_ID` leaves its default zero and disables that path.

7. ES/NQ templates are observation-loadable but not fully calibrated deployment templates: both declare draft status and missing/low-confidence calibration anchors (`config/templates/es-draft.yaml:1-7`, `config/templates/es-draft.yaml:86-112`, `config/templates/nq-draft.yaml:1-7`, `config/templates/nq-draft.yaml:86-112`).

8. ES/NQ UOA specifications still identify themselves as draft/probe-gated and contain provisional strike/expiry assumptions (`src/booksmart/products/es.py:16-21`, `src/booksmart/products/es.py:88-111`, `src/booksmart/products/nq.py:17-22`, `src/booksmart/products/nq.py:86-110`). This does not prevent the locked observe soak but blocks treating the settings as production-calibrated.

9. The scratch migration harness still treats `0020` as head and asserts a `0020` rollback target even though repository head is `0021` (`scripts/test_migrations_timescale.ps1:185-224`, `scripts/test_migrations_timescale.ps1:314-335`, `alembic/versions/0021_user_settings.py:19-43`). Commit A must update the harness as specified.

## Findings out of scope

- Global Alembic autogeneration is not a reliable drift gate because application metadata registration is incomplete (`alembic/env.py:15-38`).
- `AttemptRecord` read DTOs do not expose `decision_json`, although the ORM writers persist it (`src/booksmart/signals/attempts.py:97-121`, `src/booksmart/signals/attempts.py:355-379`).
- A blank CBOE URL still marks `CboeOptionsFeed` connected before returning no data, so “connected” alone is not a valid ES/NQ options-health signal (`src/booksmart/options/feeds/cboe_feed.py:131-143`, `src/booksmart/options/feeds/cboe_feed.py:194-230`).
- One watchdog can monitor only its GC-bound product/instrument; future live ES/NQ promotion requires a separate monitoring design (`src/booksmart/monitoring/watchdog.py:34-49`).
- Existing product/model comments describing NQ news as off become stale when the profile moves to `fetch`; documentation cleanup is outside the frozen two-commit scope.

## Orchestrator amendments (2026-07-19, post-plan review)

**A1 — news `fetch` must be fetch-only (folded into Commit B).** Contradiction 2 above
conflicts with the locked operator ruling ("GC posts news; ES/NQ fetch — calendar consumed
for AI context, no posting"). Commit B therefore includes a minimal, profile-driven fix:
`features.news: fetch` must not register/execute the news broadcast path
(`src/booksmart/main.py:2103-2118`, `src/booksmart/main.py:3404-3428`); `broadcast` and
`off` behavior unchanged. Add a targeted test proving a fetch-profile registers no news
broadcast job while a broadcast-profile does. Without this, ES/NQ's future live promotion
would triple-post the shared News topic.

**Recorded, no action this sprint:** tag_messages parsed-but-unconsumed (Contradiction 3;
kept in YAML as forward-correct config); observe-mode command replies bypass the send
choke (Contradiction 5; runbook says issue no commands during the zero-send check);
specialist digest's direct staging-thread read disabled by env removal (Contradiction 6 —
desired); ES/NQ templates + UOA specs remain draft-calibration (Contradictions 7/8 —
the observe soak is the calibration vehicle).
