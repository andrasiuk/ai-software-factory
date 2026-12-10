# Session coordinator

Status: local candidate under ENG-4; owner authorized implementation on
2026-12-10. This implements the manual-first decision in ADR 0001. No daemon,
paid API, automatic dispatch or new employee role is introduced.

## Use

Ask Codex to use `$factory-project-manager` in coordinator mode with the target
repository and issue URL. The canonical PM prompt contains the portable contract;
the skill wrapper remains a pointer. Registry permissions remain advisory.

The coordinator reads the live ticket and relevant repository facts, chooses the
next accountable role, assembles its context, and continues already authorized
work in the session. A different worker is required for independent review/QA.
Starting a worker requires explicit authorization and host support; a generated
packet is not that authorization. Existing manual launch remains the fallback.

```mermaid
flowchart LR
  Request[Owner request] --> Coordinator[PM session coordinator]
  Coordinator --> BA[Business Analyst]
  BA --> Scope[Owner scope decision]
  Scope --> TL[Tech Lead and Architect when needed]
  TL --> Ready[Readiness check]
  Ready --> Dev[Selected developer]
  Dev --> Review[Independent reviewer]
  Review --> QA[Independent QA]
  QA --> Owner[Concrete owner merge approval]
  Owner --> Done[Observed merge and Linear reconciliation]
```

A small task uses the technical ticket directly. A multi-step task can add one
linked execution plan. The coordinator does not rewrite requirements into a
second bespoke prompt. Stable role instructions and current task data stay separate.

## Read-only helper

```bash
python3 scripts/coordinate.py snapshot.json
```

Copy [the snapshot template](../templates/reports/coordinator-snapshot.json)
outside tracked source and fill it from actual reads. The template intentionally
fails until completed. `evidence` uses the existing gate record schema.

Required identity/context fields are `issue_id`, `issue_url`, `issue_revision`
(the observed update revision), `observed_at` (timezone-aware ISO timestamp),
`repository`, `worker`, explicit `active_claim` (null when absent), `state` and
`dependencies_clear`. Engineering stages also need a task `branch`, full
`head_sha`, ready `evidence`, and an explicit `implementation_role` for developer
work. Re-read state/claim/head immediately before any actual operation.

The helper rejects snapshots older than five minutes, future timestamps,
conflicting claims, wrong repository/issue/head, unresolved readiness and stale
quality evidence. Five minutes is a conservative local freshness limit, not a
lease or proof that provider state stayed unchanged. Review/QA stages reject the
implementation worker. Worker IDs are normalized and typed quality evidence is
validated by the same helper used by merge/done gates. Ready to Merge proposes an owner decision; it does not
merge. Done requires the existing done attestation gate. Unknown states fail
closed rather than silently mapping legacy In Review to a new policy state.

Output includes the registry role/version and canonical prompt/skill paths,
source references and next action. `dispatch` and `remote_write` are always false.
Errors return exit 1. The caller loads actual linked documents and criterion
content; the helper does not retrieve them. For installed application packs,
use the corresponding paths in `.factory/registry.json` when assembling the
packet; this central helper reads the factory registry and is not installed as
an application runtime.

## Launch packet and recovery

Use [the handoff template](../templates/reports/handoff.md), adding source
revision/time, role version, relevant accepted decisions, scoped tool authority,
verification commands and expected deliverable. Preserve canonical criterion IDs.
Do not put credentials, dumps or unnecessary account metadata into a packet.

On resume, compare live ticket, claims and head with the last checkpoint. A changed
requirement or commit invalidates affected readiness/approval evidence. Uncertain
writes require readback before retries. Never steal an active claim, poll forever,
or convert a timeout to successful completion. The PM reports the blocked action,
its owner and the smallest next step while continuing independent authorized work.

## Limits and acceptance

The helper trusts supplied attestations. It does not authenticate worker identity,
verify URLs, lock Linear, enforce host permissions, or prove live integrations.
Unit tests cover routing and refusal cases, not real multi-session performance.
Independent evaluation and the second product pilot remain required for acceptance.
