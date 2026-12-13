# SDLC and evidence gates

Linear is the authoritative task state. `config/linear-workflow.json` defines
states/categories and the intended transition graph; the setup guide describes
applying it. Local `scripts/gates.py` evaluates readiness/merge/done snapshots;
it does not mutate Linear, authenticate evidence or protect main.

```text
Backlog → Analysis → Requirements Review → Ready for Development
        → In Progress → Code Review → QA Testing → Ready to Merge → Done
```

Analysis can become Blocked. Requirements Review can return to Analysis.
Code Review or QA Testing can become Changes Requested, then In Progress.
When blocked at another stage, record `blocked_from` and resume there only after
the dependency is resolved and that stage's gates are checked again.
Cancelled requires an owner decision and reason. Done must reflect actual merge.

## Definition of Ready

- Objective and approved business requirements are unambiguous.
- Scope and observable acceptance criteria are recorded.
- Exact target repository and relevant documents are known.
- Dependencies are resolved; architecture decisions are available.
- Test requirements are defined; no blocking question remains.
- Tech Lead records the implementation role and rationale, reused or needed
  architecture decisions, and applicable security criteria with owners/checks.
  N/A and any exceptions need reasons; do not invent unrelated controls.
- Required owner approval has evidence; no conflicting active worker claim.

Tech Lead records the readiness decision. Only then may a Developer claim work.
The initial infrastructure bootstrap is explicitly authorized by the Master Task
and uses `setup/factory-v1` before live Linear provisioning. This is not a reusable
exception allowing application developers to bypass readiness.

## Structured scope evidence

A Linear description may contain one top-level `factory-scope-v1` JSON fence.
Start both fence markers at the first column. The reader ignores nested
examples in lists, quotes, ordinary fenced blocks, and raw HTML. Use complete
HTML tags on one line and close literal tags and comments before the scope
fence. Escape markup written as prose. An unclosed literal context hides
subsequent fences. Use the [technical task template](../templates/issues/technical-task.md)
for the five required fields `objective`, `in_scope`, `out_of_scope`, `criteria` and
`decisions`. Each criterion has a stable ID, text and a JSON boolean
`required`. Keep at least one required criterion and one included scope item.
Use a concrete decision version such as `ADR-03@v1` or a SHA-256 pin such as
`ADR-03@sha256:<64 lowercase hex characters>`.

The offline [scope helper](../scripts/scope.py) accepts descriptions up to
262144 characters. `parse_scope(description)` reads and validates the block.
`scope_digest(scope)` returns `schema_version`, `algorithm` and `scope_hash`.
The digest covers only the five-field scope object. Normalize its strings to
NFC and LF, preserve meaningful spaces and case, sort criteria by ID, and
preserve all other list order. Encode compact sorted-key JSON as UTF-8 without
BOM or a trailing newline before hashing with SHA-256. Changes outside the
fence, including status and assignment, do not change the digest.
`compare_scopes(previous, current)` returns the added, removed and modified
criterion IDs and the changed fields outside `criteria`.

Record the normalized approved scope and its digest alongside independently
verified owner evidence in the authorized evidence store. Retain the approved
snapshot for later comparison. The operator verifies approval provenance
before supplying a record to
`validate_scope_approval(scope, actual_target, trusted_approval)`. Obtain
`actual_target` independently of the description. Use the GitHub numeric
repository ID, canonical Linear workspace, team, project and issue UUIDs,
and the exact base reference. The helper validates the format and compares the
target and digest. Owner identity and authority remain operator checks.

An approval record supplied separately from the description has this shape
using synthetic identifiers and a placeholder hash.

```json
{
  "target": {
    "repo_id": 75001,
    "linear_workspace_id": "00000000-0000-4000-8000-000000000001",
    "linear_team_id": "00000000-0000-4000-8000-000000000002",
    "linear_project_id": "00000000-0000-4000-8000-000000000003",
    "issue_id": "00000000-0000-4000-8000-000000000004",
    "base_ref": "main"
  },
  "scope_digest": {
    "schema_version": 1,
    "algorithm": "sha256",
    "scope_hash": "<computed digest>"
  },
  "approved_at": "2026-01-02T03:04:05Z",
  "evidence_ref": "owner-decision-fixture",
  "revoked": false
}
```

On an absent block, legacy prose may seed a draft for explicit approval. Keep
existing records and historical approvals readable, including records that
use unsupported versions. An unsupported version, revoked approval or
mismatch requires a new review. The optional `scope_observation` field in
[gate evidence v1](../templates/reports/gate-evidence.json) may hold the current
versioned digest. Use `null` or omit it when unobserved. Continue using the
existing v1 gates while observing this data. If scope observations are
withdrawn, retain the approved snapshots and compare requirements manually.

## Review and QA

The implementer submits a PR, test output and exact head commit. A different
session/worker performs review, with findings tied to that head. QA independently
uses a worker identity different from the implementer and maps each acceptance criterion to pass/fail/not-run evidence. Any mandatory
failure, missing evidence or unresolved blocking finding prevents Ready to Merge.
Fixes return to In Progress and pass review/QA again at the new head.

Security criteria use the same evidence process as functional criteria. Reviewer
inspects the changed boundaries; QA checks relevant negative outcomes and records
runtime coverage separately from configuration inspection. Mandatory failed or
not-run checks block merge readiness. This is a procedural policy; the gate
script does not independently verify the supplied security claims.

## Ready to Merge and Definition of Done

Ready to Merge requires the correct repository, linked PR, current passing tests,
independent review, acceptance verification and documentation updates. The owner
approves the concrete PR/head before merge. A merge-ready API status is not QA.

Done adds: owner approval for that head, an observed merge to the agreed branch,
merge evidence and a Linear state reconciled with the actual result. Never use
agent completion, opening a PR or passing some tests as Done.

Disable native automatic Done if it cannot verify these conditions; manually
reconcile after merge. Read-before-write and read-after-write apply to each status
change. Status rules are operating policy, not provider-enforced state machines.

## Claims and handoff

Before work: read status/dependencies/assignee and any active claim; record worker,
role, UTC start, repository, branch and scope, then read back. A conflict blocks
work until the owner/PM resolves it. For MVP, launch one worker per issue.
Release or explicitly retain the claim with a next action at handoff. No daemon
or lock service is implemented. See the [handoff template](../templates/reports/handoff.md).
