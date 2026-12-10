# Pilot technical specification and local readiness

Decision date: 2026-12-10. Architect/Tech Lead session: `/root`.
Scope: **local rehearsal only**, `PILOT-LOCAL-001`.

## Accepted design

Accept the [BA requirements](REQUIREMENTS.md) and [ticket](TICKET.md) unchanged.
Use one `branch_slug.py` module with a pure `slugify(str) -> str` function and
`main()` guarded by `if __name__ == '__main__'`. Use `re` for exact ASCII
replacement and `argparse` for the one positional argument. Validate before
truncation, then strip a truncation-created trailing hyphen. No dependencies,
normalization, transliteration, filesystem writes, network or shell evaluation.

Testing uses `unittest` and subprocess execution with argument lists. Unit tests
cover all algorithm examples; subprocess tests establish CLI streams/status.
The wrong expectation is isolated outside the normal suite. Capturing its
nonzero exit demonstrates failure handling, not a feature defect.

## Decomposition and handoff

1. BA: requirements/ticket (completed by `/root/pilot_analysis`).
2. Architect/Tech Lead: this small design, local target and readiness (root).
3. Full-stack Developer: module, tests, README and actual test report.
4. Independent Code Reviewer: current diff and surrounding code, findings.
5. QA: acceptance matrix, deliberate failing scenario and gate rejection.
6. Owner: later live repository/Linear verification and concrete merge approval.

## Local readiness

- Exact local target: `$PILOT_ROOT`.
- Task branch: `feature/PILOT-LOCAL-001-branch-slug` after initial scaffold commit.
- Python 3.14.4 observed; required minimum 3.11.
- Requirements, scope, technical choices and test criteria are explicit.
- Master Task section 26 authorizes this small demo; no new business scope.
- No other implementation worker has been launched for this ticket.
- Developer must record the observed base commit and claim before editing.

Decision: **ready for local rehearsal** once the branch/base are read back.
This is not live Linear Ready for Development. The actual Linear issue, private
remote, MCP lifecycle and native integrations remain unresolved. No PR or merge
approval is implied. Local checks must not mark the integrated pilot Done.
