# PILOT-LOCAL-001: Convert a task title into an ASCII branch slug

Tracking: **local rehearsal only; not a Linear issue**.  
Role that prepared the ticket: Business Analyst `1.0.0`.  
State: Analysis complete; awaiting technical readiness check.  
Source requirement: [PILOT-BR-001](REQUIREMENTS.md).

## Business Context

The owner explicitly requested a small zero-service demonstration feature to
exercise the factory workflow. See [MASTER TASK section 26](../requirements/MASTER_TASK.md).
This task provides deterministic string behavior and a deliberate failure
scenario. It does not implement a real business application.

## Objective

Deliver a Python function and CLI that convert one title to a predictable
ASCII branch-name component, with exact, testable success and error behavior.

## Scope

- `branch_slug.py`: pure `slugify(title: str) -> str` function and CLI entry point.
- Standard-library unit and subprocess tests under `tests/`.
- README usage examples and actual verification evidence.

## Out of Scope

No branch creation, uniqueness checks, issue prefix generation, transliteration,
external integrations, network, dependency installation or deployment.

## Functional Requirements

Follow FR-1 through FR-4 in [the canonical requirements](REQUIREMENTS.md).
Do not introduce a second algorithm or broaden the accepted alphabet. The
normalization order and error/output contract are intentional.

## Technical Requirements

- Python 3.11+; standard library only; no import-time CLI side effects.
- Export `slugify(title: str) -> str`. Strings are the function's supported
  input type; callers must supply strings. Empty normalized strings raise
  `ValueError("title must contain an ASCII letter or digit")`.
- Use `python3 branch_slug.py "TITLE"` and conventional `--` support.
- Run tests with `python3 -m unittest discover -s tests -v` from the pilot root.
- Do not use shell evaluation of the input title or create files/processes from it.

## Dependencies

- This requirements contract and Tech Lead's recorded acceptance/readiness check.
- A separate local `factory-pilot` checkout and a verified clean task branch.
- Python 3.11+ locally.
- For live execution: actual Linear issue, private GitHub remote, MCP access,
  native integration and account/cost checks. These are currently unresolved.

## Repository

Intended repository: `factory-pilot`, separate from `ai-software-factory`.
Proposed local branch: `feature/PILOT-LOCAL-001-branch-slug`; the identifier is
explicitly local. Exact checkout path and base/head commits must be recorded
by Tech Lead/Developer before implementation. Remote URL: **not yet verified**.
For the later live pilot, use the actual Linear issue ID in branch and PR names.

## Relevant Documentation

- [Requirements and acceptance matrix](REQUIREMENTS.md).
- [Master task](../requirements/MASTER_TASK.md).
- Factory root `AGENTS.md` and the target pilot's applicable instructions.
- [Environment audit](../SETUP_AUDIT.md) and [implementation plan](../PLAN.md).

## Acceptance Criteria

AC-1 through AC-12 in [PILOT-BR-001](REQUIREMENTS.md) are normative. QA must
record pass/fail/not-run for every row and exact tested commit. Acceptance
criteria must not be changed merely to accommodate a failed implementation.

## Testing Requirements

1. Unit-test all transformation, Unicode, length and rejection cases.
2. Subprocess-test valid stdout/stderr/exit codes, empty input, missing/extra
   arguments, and a title beginning with `-` after the `--` separator.
3. Execute the deliberate wrong expectation from AC-12 in an isolated fixture.
   Preserve the actual nonzero exit code and report a blocked quality gate.
4. Execute the normal suite after the negative scenario and record its actual
   result. Do not describe the deliberate failure as a passing functional test.

## Security Considerations

Title input is untrusted data. Do not execute it, expand shell syntax, fetch URLs
from it, or use it for file paths. Return only the specified safe character set.
No credentials are required. No production data or external side effects.

## Definition of Ready

For **local rehearsal**, the specification is bounded and testable, but Developer
starts only after Tech Lead records the target checkout, branch/base, accepted
contract, available runtime and absence of an active conflicting worker. The
master task authorizes a small demonstration; no additional business feature
scope is implied. Local execution is not evidence that the full live DoR passed.

For **live development**, all factory DoR criteria also require the actual
current Linear ticket/status, resolved dependencies, verified private target
repository and applicable owner approvals. That decision remains **Blocked**.

## Definition of Done

Local rehearsal result may be labelled **local implementation verified** only
after the normal tests and acceptance criteria pass, negative-case handling is
observed, independent review is complete and QA reports evidence for the current
commit. This label is not Linear Done and does not complete the integrated pilot.

Live Done additionally requires the real linked PR, current independent review
and QA, explicit approval of the concrete merge, observed merge into the target
branch, updated documentation, and read-back of the correct Linear status.
No merge or live Done approval has been granted by this document.

## Handoff

Business Analyst claim is released after writing and checking these documents.
Next accountable role: Solution Architect/Tech Lead. Record the small technical
design and readiness decision, then delegate one bounded implementation task.
Once access is available, create the real ticket through discovered Linear MCP
tools, read it back, and replace local-only references with genuine links while
preserving this local rehearsal evidence.
