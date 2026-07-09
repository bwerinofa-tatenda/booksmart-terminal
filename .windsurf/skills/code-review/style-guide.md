# BookSmart Review Style Guide

## General Review Principles
- Review behavior before aesthetics.
- Prefer evidence from the changed code, tests, and runtime contracts.
- Flag drift across implementation, configuration, documentation, and tests.
- Reward small, focused changes; be skeptical of broad edits without matching tests.

## Backend Python Expectations
- Python 3.11 features are acceptable.
- Public runtime boundaries should stay typed where practical.
- Avoid broad `except Exception` blocks that swallow actionable failures.
- Error handling should preserve the root cause and make production debugging easier.
- Async boundaries must be explicit: background tasks, cancellation, reconnect loops, and callbacks need clear ownership.
- Config changes must preserve authoritative env names and any documented legacy aliases.
- If a bug fix changes behavior, add a regression test in `tests/`.

## Frontend TypeScript / React Expectations
- Treat live payloads as partially trusted input.
- `eventType` is the authoritative discriminator for payload handling.
- Nullability in live payloads is real and must be handled defensively.
- Worker/main-thread protocol changes require contract tests.
- State persisted in `localStorage` is migration-sensitive; changes should remain backward-compatible or migrate intentionally.
- UI fallbacks should distinguish between disconnected, reconnecting, and no-data-yet states when relevant.

## Data Contract Expectations
- WebSocket payload changes must update producers, frontend consumers, and contract tests together.
- Status events should keep stable required fields.
- Cross-language transport changes between the C# bridge and Python consumers must stay compatible at the serialization layer.
- If enums or field names change, review serializers, snapshots, frontend types, filters, and any AI context adapters.

## Configuration And Operations Expectations
- `.env.example`, README, config loaders, and runtime behavior must agree.
- Do not allow inline comment text to become part of env values.
- Docker changes should preserve service start order, health assumptions, and rollback safety.
- Migrations should be reviewed for backward compatibility and operational blast radius.

## Test Expectations
- Prefer the smallest sufficient regression test.
- Unit or contract tests are preferred before slow live tests.
- Live-system tests should be explicit, isolated, and skippable in normal CI.
- A code change without an appropriate test should be treated as higher risk.

## Severity Guidance
- **Blocker** — security issue, data loss, outage, broken deploy, or a core contract break
- **High** — likely correctness regression or unsafe runtime behavior
- **Medium** — maintainability issue, missed edge case, incomplete test coverage, or doc/config drift
- **Low** — polish, readability, naming, or non-critical cleanup
