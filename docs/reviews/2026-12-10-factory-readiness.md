# Cross-repository factory readiness review

Reviewed: 2026-12-10, with final GitHub ref readback at 09:25:49 UTC.
Scope: the owner's request to assess both repositories against a software
factory in which Codex performs analysis, development, review and testing.

## Decision

The repositories provide a useful, tested foundation for manually supervised
delivery. They do not yet demonstrate a dependable AI workforce that coordinates
real application work for the owner. The next investment should be trustworthy
task state, consistent checks, a bounded coordinator workflow, and measured role
quality. Replacing the repositories or adopting several complete frameworks is
not justified by the observed problems.

Five actionable findings are recorded below. This review does not revoke the
bounded pilot's owner-approved acceptance, certify the full MVP, or constitute
new merge approval. It is an architecture and implementation audit. The author's
earlier uncommitted workflow recommendation is excluded from independent approval.

## Reviewed revisions and method

| Repository | Live main commit | Tree | Local source with identical tree |
| --- | --- | --- | --- |
| [Factory](https://github.com/andrasiuk/ai-software-factory) | `bdd24f68fc2725e77d245de64e6b7026048b3776` | `59ad4329d3928e50b4234b72e2e7a3da9ccf509a` | `c5fb629ccdf38de2588c289227c7c998c6b45fc1` |
| [Pilot](https://github.com/andrasiuk/factory-pilot) | `6c6defd6e21c05dcef4de776f5334ca5a3322437` | `87e7f080422f5673a75d25081beee42df8d35c05` | `52e65dbb680f969088034d4e6cbc5c02eead1e85` |

Both local source trees match the live merged trees exactly. Tests ran in
isolated local clones at those source commits, not against mutable workspaces.
GitHub PR metadata, main protection/check names, successful candidate workflow
runs, Linear issue descriptions, state history and ENG-4 comments were read.
The final main ref readback returned the same revisions.

The review inspected the core validator, evidence gates, installer, bootstrap,
publication scanner, shipped workflows, role contracts, project templates,
pilot implementation/tests, requirements and delivery/integration evidence.
Historical reviews were treated as records, not substitutes for these checks.

No reviewed implementation, live issue state, remote configuration, role prompt
or installed skill was changed. No worker was delegated, paid service used,
PR comment posted, commit published or merge performed by this review.

## Factory repository check

Strengths confirmed:

- Separate application repositories and a central versioned role source.
- Clear requirements, readiness, review, QA and owner merge responsibilities.
- Offline tests and conservative scaffold/managed-update conflict handling.
- An actual publication scanner, with staged/tree/history modes and regression
  tests; documentation correctly limits its guarantees.
- Factory validation passed 48 tests. Hosted validation for the approved PR 2
  head also reports success in [run 48512940318](https://github.com/andrasiuk/ai-software-factory/actions/runs/48512940318).

### F-3 — QA independence is not represented in the evidence gate (P2)

Location: [gates.py, lines 61-66](https://github.com/andrasiuk/ai-software-factory/blob/bdd24f68fc2725e77d245de64e6b7026048b3776/scripts/gates.py#L61-L66)
and `templates/reports/gate-evidence.json`.

The gate requires a reviewer identity different from the implementer, but QA
only needs a passing flag, matching commit, evidence string and criterion count.
Both a missing QA worker and `qa.worker == implementation_worker` pass the
`merge` and `done` gates. This was reproduced using the existing completed-record
fixture; all four evaluations returned an empty error list.

The current reports do identify separate QA workers, so this is not evidence
that the historical pilot was self-approved. It is a reusable contract gap:
future workers can accidentally submit self-QA without a preflight error.
The policy requires separate review/QA evidence, and the gate already enforces
the corresponding reviewer constraint.

Correction: add a required QA worker/session field and reject missing or
implementer-matching identity; update the template and negative tests together.
This remains a consistency check on attestations, not authentication of people
or remote evidence. Owner: Tech Lead specification, then Backend/DevOps.

### F-4 — The required CI job can report a skip instead of executing tests (P2)

Location: [factory workflow, line 20](https://github.com/andrasiuk/ai-software-factory/blob/bdd24f68fc2725e77d245de64e6b7026048b3776/.github/workflows/validate.yml#L20),
the corresponding pilot workflow, and both shipped workflow templates.

The required `validate` job has a job-level condition on `FACTORY_CI_ENABLED`.
If the variable is missing or not `true`, the job is skipped. GitHub explicitly
documents that a conditionally skipped job reports success and does not block
merging even when required. Both main branch reads require `validate` from the
GitHub Actions app. Consequently this condition does not enforce the project's
rule that an unexecuted check cannot satisfy validation.

Current candidate runs actually succeeded; this finding does not reclassify
them as skipped. The failure mode was established by configuration inspection
and [GitHub's documented behavior](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions).
No live variable was changed and no skipped-run experiment was performed.

Correction: design a required result that fails or remains unsatisfied when
execution is disabled. A small unconditional gate may check the execution
setting and test result once its hosted use is approved; before that, retain a
manual merge restriction. Apply the same design to the factory, pilot and
templates without silently changing the cost policy. Owner: DevOps.

## Pilot repository check

The branch-slug function is small, deterministic and consistent with its stated
ASCII and truncation rules. The 13 tests passed in the isolated clone; no
functional defect was found in the reviewed conversion/CLI behavior. Candidate
hosted [run 48511927925](https://github.com/andrasiuk/factory-pilot/actions/runs/48511927925)
reports success. The pilot PR is now merged, and live ENG-2 is Done with an
explicit recorded owner-approved merge.

### F-2 — Pilot checks omit the publication safeguards shipped by the factory (P1)

Location: [pilot check.py, lines 3-17](https://github.com/andrasiuk/factory-pilot/blob/6c6defd6e21c05dcef4de776f5334ca5a3322437/scripts/check.py#L3-L17),
`AGENTS.md` and the absent publication scanner/hooks in the pilot tree.

The pilot runner executes application tests only. It has no publication scan;
its AGENTS.md also lacks the current template's public-content/English section.
The central factory's new-project template does contain those safeguards.
The pilot's role manifest remains at `1.0.0-pre.1`, and the role installer only
updates managed instructions, not project runner/AGENTS/hooks. Updating the role
pack alone would therefore not close this gap.

Reproduction: an isolated pilot clone received a Markdown fixture containing
only a synthetic home-directory path. `python3 scripts/check.py` still returned
0 with all 13 tests passing. The central scanner against the same clone returned
1 and identified `personal-home-path` in that fixture. The fixture was removed.
The unchanged pilot tree itself passes the central scanner: this is missing
future prevention, not a claim of a current credential leak.

Correction: migrate the existing pilot to the reviewed publication runner,
scanner, public-content rules and opt-in hooks; retain its product behavior.
Verify a harmless synthetic rejection and the normal 13-test run. Define how
future template security changes reach already-created applications, separately
from skill-pack updates. Owner: DevOps, followed by separate Review/QA.

## Live task-state and documentation check

### F-1 — ENG-4 is Done without its prompt-improvement deliverables (P1)

Evidence: [ENG-4](https://linear.app/aliaksei-andrasiuk/issue/ENG-4/strengthen-and-evaluate-provisional-professional-role-prompts),
its only returned comment, the unchanged role files, and [factory PR 2](https://github.com/andrasiuk/ai-software-factory/pull/2).

ENG-4 is currently Done. Its history records Backlog to In Progress at
09:20:39.377 UTC, then Done at 09:20:45.236 UTC. Factory PR 2 merged at
09:20:42 UTC. Both that PR's description and the 09:17:32 ENG-4 comment explicitly
say that the documentation checkpoint does not complete ENG-4; prompt content,
versions and skills did not change. The ticket's own acceptance criteria still
require Lyra improvements and independent behavioral evaluation.

This is a demonstrated invalid completion state. The proximity to PR events is
evidence for investigation, not proof of the actor or exact automation cause.
[ENG-6](https://linear.app/aliaksei-andrasiuk/issue/ENG-6/investigate-unexpected-pilot-state-transitions-on-pr-readiness-and)
already records a similar unexplained pilot transition. The pilot's final Done
has substantive completion evidence; ENG-4 does not.

Correction: reconcile ENG-4 to its actual unfinished stage, investigate effective
GitHub/Linear linking and automation rules, and verify that a documentation-only
PR cannot close a related but unfinished engineering task. Use contributing
references where appropriate after confirming actual settings. Preserve the
history and distinguish manual decisions from integration effects. Owner: PM
for reconciliation and DevOps for ENG-6. No live status was changed by this audit.

### F-5 — Current entry documents still request an already completed pilot merge (P2)

Locations include [factory README, lines 28-33](https://github.com/andrasiuk/ai-software-factory/blob/bdd24f68fc2725e77d245de64e6b7026048b3776/README.md#L28-L33),
`docs/PLAN.md`, `docs/PILOT_REPORT.md`, and pilot README/project metadata.

The current prose describes the pilot PR as draft/unmerged and requests owner
approval. GitHub reports the owner-approved merge at
`6c6defd6e21c05dcef4de776f5334ca5a3322437`, and ENG-2 records completion.
A new worker following the repository entry points can request approval again
or resume already-completed acceptance work.

Correction: update current summaries and next actions from the observed merge,
keeping earlier review/QA receipts as dated historical evidence. Preserve the
still-open native launch and professional-role limitations. Owner: PM/documentation
maintenance. These status errors do not make dated pre-merge receipts false.

## Gaps against the owner's intended product

These are capability gaps, not claims that the approved manual-first design
violated its own initial scope.

1. **Coordination is still supplied by the operator.** The operating guide asks
   for manual role launches, every role prohibits automatic handoff, and scripts
   validate/install rather than dispatch work. A clearer prompt cannot by itself
   supply task selection, context transfer, failure recovery and current-state
   reconciliation. The original task allowed manual launch for the first stage;
   the next stage should reduce those interventions deliberately.
2. **There is no demonstrated representative application delivery cycle.** The
   CLI pilot proves a bounded function, local checks and parts of integration.
   Its implementation predates the live Linear issue. It does not show a fresh
   idea becoming a ready ticket, separate frontend/backend changes, a discovered
   defect, correction and acceptance without the owner moving context between
   specialists. The existing failure test is a useful rehearsal, not proof of
   the entire live defect-return cycle.
3. **Role quality remains unmeasured.** The short role files establish boundaries
   but provide little task-specific engineering judgment. Structural tests do
   not measure BA requirement quality, backend transaction choices, frontend
   accessibility or QA's ability to find a planted defect. There are no dedicated
   Backend and Frontend task evaluations in the reviewed evidence.
4. **Native ticket-to-Codex launch remains unavailable.** ENG-5 is Blocked; the
   previously verified manual route is usable. This audit did not launch another
   Cloud task or retry the failed integration. That limitation need not block an
   explicitly authorized coordinator operating within an active Codex session.

## Recommended role organization

Retain the eleven canonical roles, their versions and separation of duties.
Use a smaller active route for a typical task; specialist depth can be loaded
only when relevant. Do not equate role count with concurrent worker count.

| Responsibility | Proposed normal use |
| --- | --- |
| Delivery Coordinator | One owner-facing entry point. Tracks the current ticket/stage, prepares bounded handoffs, verifies results, resumes failures and asks for business/merge decisions. This is a proposed orchestration capability, not a currently implemented twelfth employee. |
| Business Analyst | Turns intent into explicit behavior, constraints, acceptance examples and unresolved business decisions. |
| Tech Lead, with Solution Architect when needed | Inspects the target code, resolves technical choices, prepares executable tasks and records readiness. |
| Developer | Full-stack for a small vertical result; Backend or Frontend when specialization is useful. Each receives only the relevant stack/context. |
| Code Reviewer | Separate worker assessing the exact implementation commit, including failure and security paths. |
| QA Engineer | Separate acceptance evidence and defect reproduction, independent of the implementer; retests the corrected commit. |
| PM, DevOps and Prompt Engineer | Invoked for backlog/integration problems, build/release tooling, and role maintenance respectively. |

The coordinator should first operate within an explicitly started Codex session,
using the existing subscription, one active implementer per ticket, bounded
delegation and durable handoffs. No always-on service or paid model API is needed
for that proposed first step. Existing rules do not yet authorize automatic
dispatch; its scope, stopping rules and allowed child tasks must be designed and
accepted before implementation. The owner remains responsible for product
choices, spending/production authorization and approval of the concrete merge.

For reusable instructions, preserve three distinct layers: the common factory
contract, role-specific judgment, and target-project stack guidance. Improve
the canonical roles through the owner's existing Lyra DEEP workflow. A task's
technical plan belongs with that task, not inside a universal developer prompt.

## Best fit among existing projects

**BMad Method is the closest design reference for the requested team model.**
Its documented flow covers clarification, planning, building and verification,
with specialist responsibilities and a ticket-centered specification. Use it
to compare our handoffs and role outputs. Full adoption would require choosing
how its ticket tree relates to Linear; that migration is not currently justified.
See [BMad workflow](https://docs.bmad-method.org/start/how-bmad-works/).

**Superpowers is a useful source of selected developer practices**, especially
debugging, verification and review. Its complete workflow includes automatic
activation, delegation and strict test-first behavior; adopting it unchanged
would conflict with parts of the factory's current authority/process rules.
See [upstream README](https://github.com/obra/superpowers).

**Spec Kit is a useful reference for turning specifications into plans/tasks.**
It should not become a second independently maintained requirements system
beside Linear. See [Spec Kit](https://github.com/github/spec-kit).

Recommended choice: existing factory as the delivery system, BMad as the main
role/process reference, and selected Superpowers practices adapted through
Lyra. Do not install all three methodologies or claim any package is validated
for this project. The [earlier comparison](../ROLE_WORKFLOW_RECOMMENDATION.md)
contains the source/license checks; no upstream code has been imported.

## Proposed delivery order

1. **Restore trustworthy state:** reconcile ENG-4, investigate ENG-6, update
   current merge summaries. Acceptance: state matches unfinished criteria and
   a relevant event cannot silently close unrelated work.
2. **Close mechanical gaps:** migrate pilot publication protection, enforce QA
   identity in preflight, and fix skipped required CI behavior. Acceptance:
   normal runs pass and each targeted negative case is rejected.
3. **Prepare the coordinator contract:** defined inputs, allowed roles, context
   packet, bounded attempts, resumption and owner decision points. Keep it a
   proposal until its authority is explicit; no recursive delegation.
4. **Strengthen the active delivery chain:** BA/Tech Lead output contracts,
   Backend/Frontend professional decisions, Reviewer/QA failure detection.
   ENG-4 can start its developer specialization work while the upstream handoff
   contract is made testable. Prompt authoring uses Lyra DEEP and versioned sources.
5. **Run a representative second pilot:** a small feature spanning UI, API and
   persistence in a separate application repository, using an approved local
   stack. Start from a newly created live ticket, introduce a harmless deliberate
   defect, verify rejection, correct it, repeat review/QA and present the exact
   result for owner merge approval.

Measure owner interventions, missing-context questions, first-pass acceptance,
escaped defects, scope violations and actual checks, using identical fixtures
for baseline and revised roles. A new task should resume in a fresh session from
repository/ticket evidence alone. Do not invent numerical pass thresholds before
the workload and evaluation rubric are agreed.

## Verification and coverage limits

| Check | Observed result |
| --- | --- |
| `python3 scripts/check.py`, isolated factory source | Exit 0; 48 tests passed |
| `python3 scripts/check.py`, isolated pilot source | Exit 0; 13 tests passed |
| Central `publication_guard.py --root <factory-clone> --revision HEAD` | Exit 0; 144 files, no findings |
| Central `publication_guard.py --root <pilot-clone> --revision HEAD` | Exit 0; 31 files, no findings |
| QA identity negative cases | Missing identity and implementer identity both accepted by merge/done preflight |
| Synthetic publication fixture in isolated pilot | Pilot check exit 0; central scan exit 1 with expected path-policy finding |
| Hosted candidate CI | Both current merged candidate runs report success |
| Live ENG-4 | Done on repeated read; no completion deliverables in reviewed source/comment |

Sanitized evidence is in [the review receipt](2026-12-10-factory-readiness.json).
This review did not rerun hosted CI, test a live skipped CI job, inspect all
account automation settings, authenticate historical worker identities, assess
provider-retained old objects, or execute professional role benchmarks.
The two negative probes used isolated copies and synthetic data only.

Next accountable roles are PM/DevOps for the operational findings and Tech Lead
for the coordinator/evaluation specifications. Review findings remain open;
this report does not implement their corrections.
