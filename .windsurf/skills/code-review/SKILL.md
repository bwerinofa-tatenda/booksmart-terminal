---
name: code-review
description: Review BookSmart changes for correctness, regression risk, security, config drift, and test coverage across the Python backend, React frontend, Docker runtime, and Rithmic bridge.
---

# Code Review

Use this skill when you are asked to review a diff, pull request, refactor, bug fix, or feature implementation.

## Read First
- `style-guide.md`
- `security-checklist.md`
- `review-template.md`
- changed files and adjacent tests
- `README.md`
- `.env.example`
- `docker-compose.yml`

## Review Priorities
1. Correctness and regressions
2. Security and secret handling
3. Runtime safety and operability
4. Contract compatibility across backend, frontend, and WebSocket/NATS boundaries
5. Test quality and coverage gaps
6. Maintainability and clarity

## BookSmart-Specific Hotspots
- `src/booksmart/main.py` for startup sequencing, provider wiring, and failure handling
- `src/booksmart/websocket/server.py` for event contracts, replay buffers, and client compatibility
- `src/booksmart/options/feeds/` for auth, provider switching, and live status transitions
- `src/booksmart/feeds/nats_feed.py` and `services/rithmic-bridge/src/` for wire-format compatibility
- `client/src/services/data-source/` for transport decoding and worker/main-thread boundaries
- `client/src/store/index.ts` for UI persistence and contract assumptions
- `docker-compose.yml`, `.env.example`, and config classes for environment drift

## What Good Review Output Looks Like
- Use `review-template.md` as the output structure.
- Cite exact files, functions, or contracts.
- Prioritize findings by severity.
- Explain the user-visible or operational impact.
- Recommend the smallest safe fix.
- Call out missing tests when a bug could recur.

## Review Rules
- Prefer high-signal findings over stylistic noise.
- Do not report formatting issues that Ruff or ESLint already enforce unless the config is wrong.
- If a central abstraction changes, look for all downstream consumers.
- If payload shape changes, review backend serializers, frontend types, replay logic, and tests together.
- If env/config semantics change, review code, `.env.example`, README, and Docker together.
- For audit-only requests, do not edit code unless explicitly asked to implement fixes.

## Required Deliverables
- A short summary
- Must-fix findings, if any
- Important non-blocking improvements
- Test gaps
- Deployment or rollback concerns for risky changes
