# Project delivery gates

This project uses the pinned shared workforce contract in
`.factory/prompts/contract.md`. Linear owns task state; GitHub owns code and
commit-specific evidence. Record actual project links in `.factory/project.json`.

Before development, verify approved requirements, objective, measurable criteria,
target repository, resolved dependencies, accepted technical decisions, test
requirements, necessary owner approval and no conflicting active worker.

Flow: Backlog → Analysis → Requirements Review → Ready for Development →
In Progress → Code Review → QA Testing → Ready to Merge → Done.
Code Review/QA failures return to Changes Requested, then In Progress.
Blocked work records its previous state and resumes only after rechecking gates.

Ready to Merge requires passing tests, independent review, QA acceptance and
updated documentation for the current commit. Done additionally requires owner
approval, observed merge and reconciliation of Linear. An agent's completion
message or a skipped CI check cannot satisfy these gates.
