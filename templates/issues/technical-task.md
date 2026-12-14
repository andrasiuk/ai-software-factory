# Technical Task

## Title

State the concise outcome. Use the actual Linear ID only after creation.

Specify the existing component/interface, concrete change and relevant repository test commands. Resolve design decisions before Ready.

## Business Context

Source requirement, actor and business value; cite approved documents.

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

Exact repository URL and approved visibility, target branch and environment.

## Relevant Documentation

Link the canonical requirements, accepted decisions and affected source/test
paths by revision or observation time. For each required source, identify the
action or criterion that depends on it. Name unavailable evidence as a blocker
for that action. The next role should be able to start from these links and the
[handoff report](../reports/handoff.md) without earlier conversation history.

## Acceptance Criteria

Observable criteria with normal, boundary and failure examples where relevant.

## Scope v1

Place both markers of the top-level `factory-scope-v1` JSON fence at the first
column. Replace the sample before asking for approval. Keep the approved criteria,
scope boundaries, and pinned decisions inside the fence. Status, assignee, and
approval provenance belong outside it. See [the scope contract](../../docs/SDLC.md#structured-scope-evidence).

```factory-scope-v1
{
  "objective": "Export selected rows as CSV",
  "in_scope": ["CSV"],
  "out_of_scope": ["XLSX"],
  "criteria": [
    {"id": "AC-01", "text": "Only selected rows are exported.", "required": true}
  ],
  "decisions": []
}
```

## Testing Requirements

Commands/scenarios, environment, expected outcomes and evidence to retain.

## Security Considerations

Changed data/access/exposure boundaries and applicable shared-baseline controls.
For each applicable control: criterion ID, implementation owner, expected outcome
and verification. Include local API origins and Docker exposure/storage when
changed. N/A needs a reason. Exceptions name a compensating measure, decision
owner and revisit trigger. Do not copy secrets or resolved environments here.

## Definition of Done

Linked PR, required tests, independent review, QA, docs, owner approval, merge and Linear reconciliation; justify non-code exceptions.
