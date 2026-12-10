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
