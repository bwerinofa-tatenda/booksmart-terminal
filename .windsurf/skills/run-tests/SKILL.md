---
name: run-tests
description: Select and run the right BookSmart lint, unit, contract, integration, and smoke tests for backend, frontend, WebSocket, NATS, and staging validation.
---

# Run Tests

Use this skill when you need to decide what to test, add a regression test, or define CI for BookSmart.

## Read First
- `coverage-config.json`
- `test-template.py`
- `ci-workflow.yaml`
- `pyproject.toml`
- `client/package.json`
- `client/vitest.config.ts`

## Selection Strategy
Start with the smallest sufficient verification, then widen based on risk.

### Backend Python changes
- Run `python -m ruff check src tests`
- Run the most relevant targeted `pytest` file or folder first
- If config or contract behavior changed, add or update a regression test
- Widen to `python -m pytest tests -q` when the change is broad or cross-cutting

### Frontend changes
- Run `npm run lint` in `client`
- Run `npm run test` in `client`
- Run `npm run build` in `client`
- If payload handling changed, verify corresponding backend contract tests too

### Config / env / provider changes
- Prioritize `tests/test_config_env_aliases.py`
- Review `.env.example`, README, and runtime loaders together
- Treat auth fallback behavior as high-risk

### WebSocket contract changes
- Prioritize `tests/e2e/test_websocket_contracts.py`
- If a live server is available, optionally run `python scripts/e2e_smoke_test.py`

### NATS / bridge / feed plumbing changes
- Prioritize integration tests around feed and status handling
- If a live stack is available, run `python scripts/e2e_bridge_test.py --duration 300`
- Review C# and Python transport assumptions together

## Test Authoring Rules
- Use `test-template.py` as the starting point for new pytest tests.
- Prefer a focused regression test over broad incidental coverage.
- Name tests by observable behavior.
- Avoid live-server dependence unless the behavior truly cannot be validated otherwise.
- Skip or isolate live-only tests so normal local and CI runs remain reliable.

## Stop Conditions
- A failing test is unexplained.
- A contract change has no matching test update.
- CI adds coverage gates that the current toolchain cannot actually produce.

## Deliverables
- What was run
- What passed or failed
- Remaining risk
- Which higher-scope suite should run next, if any
