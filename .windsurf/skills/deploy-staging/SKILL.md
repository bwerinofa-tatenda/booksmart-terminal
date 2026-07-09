---
name: deploy-staging
description: Safely deploy BookSmart to staging with repo-specific checks for Docker, NATS, the Rithmic bridge, frontend build health, smoke tests, and rollback readiness.
---

# Deploy Staging

Use this skill when you need to prepare or execute a staging deployment for BookSmart.

## Read First
- `pre-deploy-checks.sh`
- `environment-template.env`
- `rollback-steps.md`
- `README.md`
- `.env.example`
- `docker-compose.yml`

## Inputs To Confirm
- Target branch, commit, or tag
- Staging host or runner
- Whether the change touches backend, frontend, Docker, migrations, NATS, WebSocket, or the Rithmic bridge
- Whether `.env` or secrets changed
- The last known-good revision for rollback

## Deployment Standards
- Run the smallest sufficient validation first, then widen if the change is cross-cutting.
- Treat migrations, feed plumbing, WebSocket contracts, and env changes as high-risk.
- Do not deploy if a failure is unexplained.
- Do not assume staging secrets match local `.env.example`; validate explicitly.

## Required Validation
1. Validate env values against `environment-template.env`.
2. Run `pre-deploy-checks.sh`.
3. If backend behavior changed, run targeted `pytest` for the touched area plus broader regression as needed.
4. If client code changed, run `npm run lint`, `npm run test`, and `npm run build` in `client`.
5. If Docker or runtime config changed, run `docker compose config`.
6. If Alembic migrations changed, confirm rollback or compatibility strategy before deploy.

## Deployment Sequence
1. Record the current staging revision and active env file location.
2. Back up staging-only config before replacing it.
3. Pull or check out the target revision.
4. Rebuild and restart only the impacted services first.
5. Apply migrations only after the target build is ready.
6. Validate runtime health:
   - `docker compose ps`
   - `docker compose logs --tail=200 booksmart`
   - `docker compose logs --tail=200 rithmic-bridge`
7. Run post-deploy verification:
   - `python scripts/e2e_smoke_test.py`
   - If bridge/feed plumbing changed: `python scripts/e2e_bridge_test.py --duration 300`
8. Record the result, operator, revision, and follow-up items.

## Stop Conditions
- Missing required env values
- Invalid Docker Compose config
- Failing lint, tests, or client build on changed areas
- Services start but no normal WebSocket or bridge status data appears
- Migration completes but the app cannot reach a healthy state

## Rollback Rule
If staging is not healthy quickly and the cause is not obvious, stop investigating in-place and follow `rollback-steps.md`.
