# Pilot requirements: task-title branch slug

Requirement ID: `PILOT-BR-001`  
Local tracking ID: `PILOT-LOCAL-001`  
Prepared: 2026-12-10  
Author role: Business Analyst, prompt `1.0.0`  
Status: Local rehearsal specification; live integration remains blocked.

## Business context and authority

The owner requested a small demonstration feature with no external service,
paid API or complex stack in [MASTER TASK, section 26](../requirements/MASTER_TASK.md).
This authorizes selecting a modest pilot feature. It does not constitute a
separate approval of a Pull Request, merge, production deployment or paid work.

The selected demonstration turns a task title into a predictable ASCII Git
branch-name component. It supplies enough behavior to exercise requirements,
development, independent review, QA and a deliberate failure without building
a real business application.

These documents prepare a **local rehearsal**. `PILOT-LOCAL-001` is an internal
reference, not a Linear issue identifier. No issue creation, remote repository,
PR, integration test or merge is claimed here.

## User story

As a developer, I want to convert a task title into a short ASCII branch slug
so that I can name a task branch consistently without manually removing spaces,
punctuation and characters outside the supported alphabet.

## Scope

- One deterministic function and one Python standard-library CLI.
- Input: one title string supplied as a command-line argument.
- Output: one nonempty slug containing only lowercase ASCII letters, digits
  and single interior hyphens, with a maximum length of 48 characters.
- Explicit rejection when the input contains no ASCII letter or digit.
- Automated positive, boundary and negative tests; an isolated deliberately
  incorrect expectation to demonstrate that failed tests prevent completion.

## Out of scope

Creating Git branches; adding issue IDs or branch prefixes; checking name
uniqueness; transliteration; Unicode normalization; GitHub/Linear API calls;
network use; package installation; web UI; persistence; production deployment.
The slug is a component, not a globally unique or complete workflow branch name.

## Functional requirements

**FR-1 — Exact transformation order.** Replace every maximal consecutive run of
characters outside ASCII `A-Z`, `a-z` and `0-9` with one `-`. Lowercase the
remaining ASCII letters. Strip leading and trailing `-`. If the result is
empty, reject it. Otherwise take the first 48 characters, then remove a trailing
`-` if truncation produced one. Do not transliterate or normalize Unicode.

**FR-2 — CLI success.** From the pilot repository root, the interface is
`python3 branch_slug.py "TITLE"`. For valid input, exit with code `0`, print
exactly the slug followed by one newline to stdout, and print nothing to stderr.
Use the conventional `--` separator when a title starts with a hyphen.

**FR-3 — Empty normalized input.** For an empty title or one without an ASCII
letter/digit, exit with code `2`, print nothing to stdout and print exactly
`error: title must contain an ASCII letter or digit` followed by one newline
to stderr. The pure function raises `ValueError` with the same message without
the `error: ` prefix.

**FR-4 — CLI argument validation.** Missing or extra positional arguments exit
with code `2`, no stdout and a nonempty usage/error message on stderr. Standard
`argparse` wording is acceptable; it is not part of the stable message contract.

## Acceptance criteria

Every output below is the slug before the CLI's final newline.

| ID | Input or condition | Expected result |
| --- | --- | --- |
| AC-1 | `Fix Login Bug` | `fix-login-bug` |
| AC-2 | `  API / v2__Health!!  ` | `api-v2-health` |
| AC-3 | `Café — API` | `caf-api` |
| AC-4 | `İ TEST` | `test`; Unicode case-folding must not introduce `i` |
| AC-5 | `A` repeated 60 times | `a` repeated exactly 48 times |
| AC-6 | `a` repeated 47 times, followed by ` b` | `a` repeated exactly 47 times; no trailing hyphen |
| AC-7 | `""`, `"   "`, `"!!!"`, or `"Привет"` | FR-3 rejection for each case |
| AC-8 | A valid CLI call for `Fix Login Bug` | Exit `0`; stdout `fix-login-bug\n`; empty stderr |
| AC-9 | `python3 branch_slug.py -- "-Fix Login"` | Exit `0`; stdout `fix-login\n`; empty stderr |
| AC-10 | No title, or two positional titles | FR-4 rejection |
| AC-11 | All successful results in this table | Match `[a-z0-9]+(?:-[a-z0-9]+)*`, length 1–48 |
| AC-12 | Isolated test intentionally expects `fix--login-bug` for `Fix Login Bug` | Test runner exits nonzero; report failure and block Ready to Merge/Done |

AC-12 is a workflow acceptance check, not an alternative implementation rule.
Do not keep a knowingly failing test in the normal test suite. Run it in an
isolated test fixture, capture the observed failure, then run the unchanged
normal suite again. A failing run cannot be relabelled as a functional pass.

## Constraints and evidence

Python 3.11+ and standard library only. Tests and execution run locally without
credentials, network, installed third-party packages or recurring costs.
Implementation belongs in a separate `factory-pilot` repository. Store actual
test commands, exit codes, environment and current commit in pilot evidence.
Independent review and QA must refer to the current implementation commit.

## Readiness and live blockers

The functional contract is complete for a small local rehearsal. Tech Lead
must still accept the contract, select/create the local pilot checkout, record
the task branch and verify no conflicting worker before developer execution.
Do not call this ticket live Ready for Development until the real Linear issue,
target private repository, access, dependencies and applicable approvals have
been read back and checked.

The owner provided workspace URL `https://linear.app/aliaksei-andrasiuk/`.
Available tools in this session have not exposed Linear access, and the private
remote `factory-pilot` repository is not yet verified. Live MCP writes, native
integration, Cloud delegation, PR linking and merge therefore remain untested.

## Analysis handoff

Business Analyst session: `/root/pilot_analysis`. Start recorded at
`2026-12-10T05:54:10Z`; scope is these two documentation files only.
Next role: Solution Architect/Tech Lead to record a minimal implementation
contract and readiness decision. The Business Analyst does not start a developer,
change application code, create a fictitious issue or approve a merge.
