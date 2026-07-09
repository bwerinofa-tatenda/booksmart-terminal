# Review Template

## Summary
- **Scope**: What changed and which subsystems are affected.
- **Risk level**: Low / Medium / High.
- **Decision**: Approve / Approve with follow-ups / Request changes.

## Must-Fix Findings

### [Severity] Short Title
- **Where**: `path/to/file.py` or `path/to/file.tsx`
- **What is wrong**: The concrete defect or risk.
- **Impact**: User-visible, operational, or security consequence.
- **Why it happens**: Root cause, not just symptom.
- **Recommended fix**: Smallest safe corrective action.
- **Suggested test**: Regression or contract test that would prevent recurrence.

## Important Non-Blocking Improvements
- **Improvement**: Brief description.
- **Reason**: Why it improves reliability, clarity, or maintainability.

## Contract / Config / Docs Drift
- **Drift found**: Any mismatch between implementation, README, `.env.example`, Docker, or tests.
- **Required follow-up**: What should be updated together.

## Test Assessment
- **Existing coverage**: What tests currently protect this area.
- **Missing coverage**: What important behavior remains untested.
- **Recommended commands**: Exact test or lint commands worth running.

## Deployment Notes
- **Operational risk**: Migrations, env changes, bridge changes, or rollout hazards.
- **Rollback concern**: Anything that could complicate recovery.
