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

## Technical routing before implementation

PM is the owner's delivery contact; Tech Lead owns the implementation-role
recommendation and readiness. BA resolves unclear product behavior. Architect
resolves material design gaps: a new system without accepted architecture,
changed trust/access boundaries, new integrations, significant migrations or
unresolved reliability tradeoffs. Existing accepted design can be reused; the
absence of a new architecture stage needs a short reason, not a new approval.

| Task boundary | Default next implementation role |
| --- | --- |
| UI with accepted API | Frontend |
| Server/API/data behavior within accepted design | Backend |
| Small end-to-end UI/API/persistence outcome | Full-stack |
| Build, CI or local runtime | DevOps |
| Independently complex UI and server work | Separate dependent Frontend/Backend tickets |

Tech Lead records affected components, role/version, rationale, design reused or
needed, dependencies and applicable security checks. PM arranges that handoff and
tracks evidence. Role choice does not authorize parallel work, create a worker,
or change scope. New scope or a design discovery triggers reassessment.

For example, adding one field to an existing form/API/table can be a Full-stack
slice. A server-only validation bug goes to Backend. Adding multi-user ownership
to a single-user application first needs BA/owner requirements and Architect
decisions, then technical decomposition. These are examples, not keyword routing.

This technical selection happens through the role instructions. The helper below
does not infer complexity, choose Architect/Tech Lead from ticket prose or judge
security. Its Analysis route remains a BA handoff; PM must coordinate unresolved
design/readiness work before supplying a ready implementation snapshot.

## Read-only helper

```bash
python3 scripts/coordinate.py snapshot.json
```

Copy [the snapshot template](../templates/reports/coordinator-snapshot.json)
outside tracked source and fill it from actual reads. The template intentionally
fails until completed. `evidence` uses the [v2 gate record schema](SDLC.md#evidence-v2-and-historical-inspection) for new engineering decisions.

Required identity/context fields are `issue_id`, `issue_url`, `issue_revision`
(the observed update revision), `observed_at` (timezone-aware ISO timestamp),
`repository`, `worker`, explicit `active_claim` (null when absent), `state` and
`dependencies_clear`. Engineering stages also need a task `branch`, full
`head_sha`, v2 `evidence`, verified `scope_context`, and an explicit
`implementation_role` for developer work. Code Review and QA Testing also need
the prospective actor's `session` alongside its `worker`. The snapshot
`head_sha` must match the verified `scope_context.head_sha`. Populate
`scope_context.task_reference` from an independent read of the task. Its
repository, issue ID, URL and revision must match the engineering snapshot.
Re-read state, claim, scope and head immediately before any actual operation.

The helper rejects snapshots older than five minutes, future timestamps,
conflicting claims, wrong repository/issue/head, unresolved readiness and stale
quality evidence. Five minutes is a conservative local freshness limit, not a
lease or proof that provider state stayed unchanged. Review/QA stages reject the
implementation worker and session. QA Testing also rejects collisions with the
recorded reviewer. The same v2 evaluator verifies the approved and freshly
observed Scope v1 at every engineering gate. A changed scope blocks routing
with `scope_changed` and reports changed criterion IDs and other scope fields.
Use `--format text` to display those details and criterion results without JSON.
Ready to Merge proposes an owner decision. Done requires the merge and Linear
reconciliation attestations. Unknown states fail closed. Use `gates.py history`
for archived v1 records.

Output includes the registry role/version and canonical prompt/skill paths,
source references and next action. For engineering handoffs, the `source`
metadata carries the verified task reference and stable target. `dispatch` and `remote_write` are always false.
Errors return exit 1. The caller loads actual linked documents and criterion
content; the helper does not retrieve them. For installed application packs,
use the corresponding paths in `.factory/registry.json` when assembling the
packet; this central helper reads the factory registry and is not installed as
an application runtime.

## Launch packet and recovery

Use [the handoff template](../templates/reports/handoff.md), adding source
revision/time, role version, relevant accepted decisions, scoped tool authority,
verification commands and expected deliverable. Preserve canonical criterion IDs.
Include the implementation-role rationale and applicable security criteria,
control owners, checks and justified exceptions; reuse approved policy for
unchanged boundaries. The shared contract carries the portable baseline.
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
