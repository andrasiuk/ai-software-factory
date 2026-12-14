# SDLC and evidence gates

Linear is the authoritative task state. `config/linear-workflow.json` defines
states/categories and the intended transition graph; the setup guide describes
applying it. Local `scripts/gates.py` evaluates delivery snapshots and
prepares offline merge plans. The operator verifies evidence and provider facts.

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
existing records and historical approvals readable. Unsupported versions,
revocation and mismatches require a new review.

## Evidence v2 and historical inspection

Use [evidence v2](../templates/reports/gate-evidence.json) for new engineering
transitions. Record the approved five-field Scope v1 snapshot in
`approved_scope`, its versioned `scope_digest`, the stable `target`, and the
current `head_sha`. Set `requirements_approval` to the verified approval record's
`evidence_ref`. Evidence schema `2` and Scope schema `1` are separate versions.

Prepare an operator-verified context with `verified_target`, `task_reference`,
`head_sha`, a fresh `scope_description` from Linear, and `trusted_approval`
supplied separately from the ticket description. The `task_reference` contains
`repository`, `issue_id`, `issue_url` and `issue_revision`. Take all four values
from the same independent task observation used to establish the stable target.
The gate checks that the evidence repository and issue match this reference.
The coordinator also checks the snapshot URL and revision before proposing an
engineering handoff. Place that context in `scope_context` of a coordinator
snapshot or in a separate context file for the gate CLI. Use the actual target
and head from independent observations. Keep both files outside the public
working tree. The CLIs reject duplicate JSON fields at any nesting level.

```bash
python3 scripts/gates.py ready current-evidence.json --context current-context.json
python3 scripts/gates.py ready_to_request_merge current-evidence.json --context current-context.json --format text
python3 scripts/gates.py history archived-v1.json
```

The `review` and `qa` gates validate entry into Code Review and QA Testing.
Each new engineering decision validates the approved snapshot against trusted
approval, then recomputes the digest from the current description. A valid
but changed scope yields `scope_changed`. JSON and text output include added,
removed or modified criterion IDs and changed non-criterion fields. An invalid
scope or unverified approval also blocks the decision.

Put the implementer's worker and session identities in `implementation_worker`
and `implementation_session`. Review and QA each record `worker`, `session`,
`target`, `scope_digest`, `head_sha`, a verifiable evidence reference, and their
attested result. Trim identities for collision checks. Each of the three workers
and sessions must be distinct. A changed head invalidates prior test, Review and
QA evidence. These records are offline attestations. The helper does not retrieve
provider facts or authenticate identities.

QA supplies exactly one object per approved criterion in `qa.criteria`. Set
`id` and `status` to the approved criterion ID and `pass`, `fail` or `not_run`.
Include `evidence` for a pass and `reason` for `not_run`. Every required
criterion must pass. Optional skips and their reasons appear in the report.
`criteria_checked` is derived from valid results that ran. A submitted count
cannot establish coverage. Open blocking findings prevent progression regardless
of criterion optionality.

The `history` command describes a v1 record without evaluating a transition.
Its output labels the old count as reported and lacks a new gate verdict.
Preserve archived records, including optional historical scope observations.
If v2 is unavailable, compare current scope and verify each criterion manually.
The old count cannot establish merge readiness.

## Review and QA

For Review, QA and Ready to Merge, the operator supplies live PR and
attempt-specific CI observations under `pr_evidence` in the same private
context. The running job, its validation step and its actual checkout must
match the current verified head/base and stable target. A bare green badge,
stale attempt, missing link or manual dispatch cannot open these gates.
Follow the [PR evidence runbook](GITHUB_WORKFLOW.md#bind-ci-to-the-current-pr).
Readiness before a PR and post-merge reconciliation keep their existing
contracts.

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
independent review, acceptance verification and documentation updates.
`ready_to_request_merge` only evaluates whether to present the exact PR to the
owner. Its output always reports `authorized: false`. The deprecated `merge`
CLI alias has the same behavior and remains available to existing callers.

For execution preflight, use `authorize_merge` with a separate private
[owner decision record](../templates/reports/merge-approval.json):

```bash
python3 scripts/gates.py authorize_merge current-evidence.json --context current-context.json --merge-approval private-merge-approval.json
```

The operator verifies the owner's explicit decision and absence of revocation
through the trusted coordination channel. Scope approval, free text in a
ticket, a shared provider account and role labels supply no merge decision.
Bind the receipt to repository, stable target, PR number, base ref and SHA,
original approved head SHA, scope digest, decision, time and distinct evidence
reference. Refresh GitHub and Linear after the decision. Follow the
[operator preflight](GITHUB_WORKFLOW.md#validate-one-owner-authorized-merge)
for observation fields and how to use the offline plan. Revocation, conflicts
or missing current facts prevent a plan.

Done requires the original owner decision and acceptance for the approved
head, proof of its published merge into the agreed branch, and an independently
observed matching Linear state. After a successful or ambiguous merge attempt,
use the offline `reconcile_merge` gate before deciding which operation remains:

```bash
python3 scripts/gates.py reconcile_merge retained-evidence.json --context retained-context.json --reconciliation private-post-merge.json
python3 scripts/coordinate.py retained-snapshot.json --reconcile-merge private-post-merge.json
```

Retain the exact pre-merge evidence and scope context that passed F07, including
the F03/F06 quality and the F07 owner approval and operation plan. The
reconciliation gate verifies them at the recorded historical preflight time.
It cannot issue a new merge plan. The private
[reconciliation template](../templates/reports/merge-reconciliation.json)
accepts the separate provider observations used to produce a MergeReceipt.
The coordinator uses the retained snapshot's evidence and scope context;
the task branch and checkout may already be gone.

A verified receipt links the original approval, base, head, scope and tested
tree to the published result. The operator observes the actual closed and merged
PR, result commit, merge timestamp, method, and current `main` history from the
exact repository. Match the regular merge's ordered base/head parents. For
squash, require a single approved base parent. For rebase, require the
provider-linked replay sequence rooted at that base and ending at the reported
result. All methods require verified equivalence with the F06 tested tree. The
[GitHub PR API](https://docs.github.com/en/rest/pulls/pulls#get-a-pull-request)
returns different result commits for merge, squash, and rebase, so a result SHA
alone cannot establish method-specific proof.

The reconciliation result is an advisory `propose_linear_update` or `no_op`
when all evidence agrees, `reconciliation_pending` when an observation is
unavailable, or a discrepancy requiring investigation. A verified Done requires
its observed completion time to fall between the merge and the Linear read.
A proposed Linear update requires an explicit observation that no previous
update outcome remains unresolved. Use the
[Linear runbook](LINEAR_WORKFLOW.md#reconcile-an-observed-merge) for the operator
read-back and permitted transition. Keep native automatic Done disabled if it
cannot verify these conditions. The legacy `done` gate remains for existing
evidence consumers.

## Claims and handoff

Before work: read status/dependencies/assignee and any active claim; record worker,
role, UTC start, repository, branch and scope, then read back. A conflict blocks
work until the owner/PM resolves it. For MVP, launch one worker per issue.
Release or explicitly retain the claim with a next action at handoff. No daemon
or lock service is implemented. See the [handoff template](../templates/reports/handoff.md).
