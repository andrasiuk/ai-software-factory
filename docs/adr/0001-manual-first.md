# ADR 0001 — Manual launch with deterministic checks

Date: 2026-12-10. Status: accepted for local MVP implementation within the
owner's approved stack and zero-additional-recurring-cost policy.

## Context

We need repeatable engineering roles and traceable delivery. Cloud entitlements,
Linear authorization and GitHub cost controls are not yet verified. A ChatGPT
subscription does not establish free API access or hosted compute overage safety.

## Decision

Use a manually launched role workflow, native service integrations where
verified, GitHub PRs and a Python standard-library check suite. Keep shared
instructions in one contract and role files; skill entry points only link them.
Use JSON-compatible YAML for machine configuration to avoid a runtime dependency.
Install selected instruction snapshots with checksums and refuse local conflicts.
Gate hosted jobs behind `FACTORY_CI_ENABLED=true` after account verification.

## Alternatives and consequences

- A custom persistent multi-agent orchestrator adds cost, leases, deployment and
  failure recovery before the manual process is validated; defer it.
- Paid AI calls from Actions exceed current authorization; do not use them.
- Copying all central documentation into every app creates drift; ship only the
  required role pack and project-specific documents with upstream references.
- Prompt-only permissions cannot enforce access. MVP uses procedural controls
  plus the host's actual sandbox/OAuth scopes; residual risk is explicit.
- GitHub Free private repositories may lack server-required review/check gates.
  The owner enforces merge discipline; green local gates cannot force compliance.
- Opt-in CI protects against accidental unverified hosted usage, but does not
  itself impose a billing cap. The account-level check is still required.
