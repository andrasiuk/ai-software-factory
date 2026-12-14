# Project delivery gates

This project uses the pinned shared workforce contract at `.factory/prompts/contract.md`.
Linear owns task state; GitHub owns code and commit-specific evidence. Record
actual project links in [the project configuration](../.factory/project.json).

Before development, verify approved requirements, objective, measurable criteria,
target repository, resolved dependencies, accepted technical decisions, test
requirements, necessary owner approval and no conflicting active worker.
Tech Lead also records the implementation-role rationale, reused or needed
architecture decisions and applicable shared-contract security criteria/checks.

Flow: Backlog → Analysis → Requirements Review → Ready for Development →
In Progress → Code Review → QA Testing → Ready to Merge → Done.
Code Review/QA failures return to Changes Requested, then In Progress.
Blocked work records its previous state and resumes only after rechecking gates.

Ready to Merge requires passing tests, independent review, QA acceptance and
updated documentation for the current commit. Done additionally requires owner
approval, observed merge and reconciliation of Linear. An agent's completion
message or a skipped CI check cannot satisfy these gates.
Security criteria follow the same evidence rules: Reviewer inspects changed
boundaries, QA verifies relevant negative behavior, and mandatory failed/not-run
checks block readiness. Explain N/A and record narrowly justified exceptions.

## Handoff

Use one compact packet with links to the current ticket, its linked Run record
if present and the exact code revision. Record the role and selected pin,
covered criterion IDs, current claim and the next accountable action. Put
requirements and approvals in their own sources.

For each check retain the command, environment, tested head, observed exit code,
outcome and evidence. Mark skipped checks as not run, incomplete output as
truncated and older evidence as stale. Name an unavailable source and the action
that requires it. Record any observed result that remains unknown. Keep private
run journals, raw logs and credentials out of the packet. A new recipient
verifies the live task and selects their role independently before acting.
