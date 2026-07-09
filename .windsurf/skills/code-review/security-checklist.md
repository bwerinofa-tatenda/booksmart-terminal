# Security Checklist

## Secrets And Credentials
- [ ] No real credentials, tokens, or account details are hardcoded.
- [ ] `.env.example` and templates contain placeholders only.
- [ ] Logs do not print API keys, bearer tokens, passwords, or session secrets.
- [ ] Error messages do not leak secrets through string interpolation.

## Input Validation And Deserialization
- [ ] Incoming WebSocket, NATS, HTTP, and MessagePack payloads are validated before use.
- [ ] Code does not assume a single payload shape when multiple serialized forms are possible.
- [ ] Unsupported or malformed payloads fail loudly enough for operators to diagnose the issue.
- [ ] New parsing paths do not silently drop production data.

## Authentication And Provider Safety
- [ ] Auth fallback order matches the config loaders and documentation.
- [ ] Missing credentials degrade safely when intended and fail fast when required.
- [ ] External provider requests do not expose secrets in logs, exceptions, or telemetry.
- [ ] AI provider setup does not accidentally leak sensitive internal context or secrets into prompts.

## Runtime And Command Safety
- [ ] New scripts default to safe, non-destructive behavior.
- [ ] Shell commands do not delete data or mutate infra without an explicit operator step.
- [ ] Rollback steps exist for risky runtime changes.
- [ ] Docker or deployment changes do not widen exposure unintentionally.

## Database And Migration Safety
- [ ] Schema changes are compatible with the deployment plan.
- [ ] Destructive migrations have an explicit rollback or backup strategy.
- [ ] Application code and schema expectations remain compatible during rollout.

## Client And Web Surface
- [ ] Frontend code does not trust missing or malformed payload fields.
- [ ] New UI state does not expose internal debugging details to end users.
- [ ] Browser-facing config only contains values intended for client exposure.

## Dependency And Supply Chain Review
- [ ] New packages are justified and compatible with the project stack.
- [ ] New network calls are necessary and documented.
- [ ] CI or deployment automation does not introduce unreviewed secrets handling.
