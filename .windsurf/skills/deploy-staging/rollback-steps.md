# Staging Rollback Steps

## When to Roll Back
- The app does not become healthy after deployment.
- WebSocket handshakes or normal event flow stop working.
- The Rithmic bridge or NATS path regresses.
- A migration or config change causes runtime instability.

## Rules
- Roll back fast if the cause is not obvious.
- Do not delete persistent volumes during a normal rollback.
- Do not downgrade the database unless you have a tested downgrade plan and a backup.

## Procedure

### 1. Capture Evidence
Record:
- deployed revision
- operator
- timestamp
- failing service
- first clear error from `docker compose logs --tail=200`

### 2. Freeze Further Changes
- stop additional deploy attempts
- stop editing staging config in place
- identify the last known-good revision or image

### 3. Restore the Last Known-Good Revision
If staging deploys from git:
```bash
git fetch --all --tags
git checkout <last-known-good-revision>
```

If staging deploys from prebuilt images, restore the previous image tag instead of rebuilding from the failing revision.

### 4. Restore Known-Good Config
- restore the previous staging `.env` or secret-set version
- confirm any new required variables are removed only if the old revision does not need them
- keep a copy of the failed config for investigation

### 5. Restart the Stack Safely
```bash
docker compose up -d --build booksmart watchdog rithmic-bridge nats timescaledb
```

If only one service regressed, restart the smallest safe subset first.

### 6. Validate Rollback Health
Run:
```bash
docker compose ps
docker compose logs --tail=200 booksmart
python scripts/e2e_smoke_test.py
```

If the failure involved the bridge or feed path, also run:
```bash
python scripts/e2e_bridge_test.py --duration 300
```

### 7. Migration Handling
- Prefer rolling application code back to a schema-compatible version.
- If the failed release included a migration, do not run a downgrade automatically.
- Only downgrade after confirming the Alembic downgrade is safe for the current data.

### 8. Close the Incident
Record:
- rolled-back revision
- rollback time
- health status after rollback
- whether staging is ready for a corrected redeploy
- follow-up actions required before the next attempt
