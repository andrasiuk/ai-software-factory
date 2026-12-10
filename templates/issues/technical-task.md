# Technical Task

## Title

<Concise outcome; use the actual Linear ID only after creation.>

Specify the existing component/interface, concrete change and relevant repository test commands. Resolve design decisions before Ready.

## Business Context

Source requirement, actor and business value; cite the canonical approved
document/section and revision. Link its approval evidence rather than maintaining
a second editable copy of the requirement.

## Objective

One observable result.

## Scope

Included changes and affected components.

## Out of Scope

Explicit exclusions that prevent ambiguity.

## Functional Requirements

Required behavior; use N/A with a reason if this task has none.

## Technical Requirements

Interfaces, constraints and accepted decisions relevant to this task.

Implementation role/version and component-based rationale; architecture reused
or consultation needed. Split independently complex work into dependent tickets.

## Dependencies

Issue links and resolved/blocking state; no hidden prerequisites.

## Repository

Exact repository URL and approved visibility, target/base branch and environment.
Record the observed full head and UTC read time for readiness; refresh the task
branch/head in the claim and handoff rather than treating this snapshot as live.

## Relevant Documentation

Sources required to begin without previous chat: applicable instructions,
documentation entry point/current plan, selected role contract/prompt/skill,
approved requirements/decisions, affected source/tests and required gate policies.
Give repository-relative paths or URLs, sections and immutable revisions (or
observed revision/time for live sources). Every mandatory source must resolve;
missing access or a changed source blocks dependent work until refreshed.
Application tasks use their local `.factory/registry.json`, `.factory/manifest.json`
and the selected pinned paths, never the latest central role as a substitute.

## Acceptance Criteria

Stable criterion IDs with observable normal, boundary and failure outcomes where
relevant. Reference these IDs in handoffs and evidence; keep the criterion text
canonical here or in the linked approved specification.

## Testing Requirements

Commands/scenarios, environment, expected outcomes and evidence to retain.
Handoffs record tested head, exit codes, pass/fail/not-run and criterion coverage;
include failures and unknowns even when output is summarized. Keep required full
diagnostics private outside the checkout; public evidence is sanitized. Truncated
output or an unfinished page set cannot establish a passing check or absent claim.

## Security Considerations

Changed data/access/exposure boundaries and applicable shared-baseline controls.
For each applicable control: criterion ID, implementation owner, expected outcome
and verification. Include local API origins and Docker exposure/storage when
changed. N/A needs a reason. Exceptions name a compensating measure, decision
owner and revisit trigger. Do not copy secrets or resolved environments here.

## Definition of Done

Linked PR, required tests, independent review, QA, docs, owner approval, merge and Linear reconciliation; justify non-code exceptions.
