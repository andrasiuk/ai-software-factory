# Architecture

Status: local infrastructure design implemented incrementally; external links
require the integration evidence listed in the implementation report.

```mermaid
flowchart LR
  Owner[Owner / Product Owner] --> BA[Business Analyst]
  BA --> Linear[Linear: requirements and task state]
  Linear --> Design[Architect + Tech Lead]
  Design --> Ready[Approved ready ticket]
  Ready -->|manual launch| Codex[Codex Developer]
  Codex --> GitHub[GitHub: branch and PR]
  GitHub --> CI[Deterministic checks]
  CI --> Review[Independent review]
  Review --> QA[Acceptance verification]
  QA --> Approval[Owner merge approval]
  Approval --> Main[Merge to main]
  Main -->|verified reconciliation| Linear
  Registry[Versioned prompts and skills] -.-> BA
  Registry -.-> Design
  Registry -.-> Codex
  Registry -.-> Review
  Registry -.-> QA
```

## Layers and ownership

| Layer | Components | Source of truth |
| --- | --- | --- |
| Product Management | Owner, BA, requirements and scope decisions | Approved product documents; linked decisions |
| Project Management | Linear Engineering team, projects, issues, dependencies | Live Linear task state |
| Agent Management | Registry, canonical prompt contract, role prompts and skill wrappers; external Lyra authoring dependency | This repository for factory roles; owner's existing local installation for Lyra |
| Engineering | Codex, GitHub repositories, task branches and PRs | GitHub source and engineering docs |
| Quality Assurance | Deterministic tests, independent review, acceptance matrix | Evidence tied to current commit |
| Automation | Native PR linking, optional status rules, gated CI | Verified service configuration and workflow files |

## Boundaries

The central repository contains infrastructure, not future business apps. Each
app receives its own public repository, Linear Project and pinned selected
role pack. No resident orchestrator, queue service, database or API subscription
is introduced. Python scripts validate contracts and install templates; they
do not call LLMs, launch employees, post messages or mutate remote task state.

An employee is a role launched in an existing Codex session, not a separately
purchased account. MCP/API access is independent of the prompt. GitHub connector
access, Git CLI auth, browser sign-in and Codex Cloud access are distinct.

## State and recovery

Linear remains authoritative. Local gate input is an evidence snapshot used for
preflight only. Its booleans and URLs are human-supplied attestations; the local
script does not authenticate remote evidence or enforce GitHub merge policy.
Read live state before a write and reconcile after it. After timeout, inspect
the target before retrying; do not generate duplicate issues or PRs.

Developer and reviewer use separate sessions/identities and, for concurrent work,
separate worktrees. A Linear claim plus read-back reduces accidental collisions
but is not an atomic lock. Concurrent dispatch remains out of scope for MVP.

## Extension contract for Level 3

Future dispatch inputs: workspace/team/issue IDs, target repo, expected revision,
role and prompt version, approved scope, deadline, budget and correlation ID.
Outputs: run ID, head commit, artifacts, tests, findings, next-state proposal.
Events need a stable deduplication key `(provider, event_id)` and payload hash.

A future runner must implement an atomic lease with expiry and fencing token,
bounded retry/backoff, hard timeout, idempotency before mutations, cancellation,
dead-letter handling, cost cap, owner approval gates and a kill switch. Preserve
an auditable state/event ledger; monitor stuck work, failures, spend and duplicate
events. Never turn this document into permission to deploy that runner.

See [ADR 0001](adr/0001-manual-first.md) and [roadmap](ROADMAP.md).
