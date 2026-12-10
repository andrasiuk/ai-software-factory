# Independent review: role candidates and session coordinator contract

Date: 2026-12-10. Reviewer: `review_roles`, separate from the implementation
worker. Target factory commit: `bbec457adeaa894e5f078af959ef54fd18823d85`.
Target tree: `a894cd2bdb3546b79d219c368398a65224c08f2e`.
Scope: seven 1.1.0 role prompts, skill wrappers, registry, coordinator PM
instructions, portable installation, Lyra provenance and evaluation plan.

## Verdict

**PASS within the instruction and packaging review scope.** No blocking defect
was found in the changed instructions or selected-pack portability. These
candidates are suitable for a bounded, supervised pilot once the independent
mechanical review/QA and the pilot's Definition of Ready are satisfied.
This verdict does not approve merge, autonomous deployment, or professional
role acceptance. No claim is made that the candidates outperform their baseline.

## Findings

No actionable P1/P2 findings in this scope. No source changes requested.

The PM coordinator remains an operating mode of the existing role, not a new
privileged actor. It requires live source/head checks, current evidence, bounded
recovery and explicit delegation authorization. It cannot grant itself business
approval or call its own implementation review independent. The helper is
explicitly documented as central-only, read-only and attestation-based; installed
projects are directed to their pinned registry rather than promised a nonexistent
application runtime.

Backend and Frontend guidance supplies useful contract, transaction/retry,
state/async, accessibility and verification decisions while retaining existing
stack and scope constraints. BA and Tech Lead outputs preserve a single canonical
requirements source and make uncertainty explicit. Reviewer and QA instructions
require independent evidence, exact-head freshness and honest not-run outcomes.

## Contract walkthroughs

These are editorial analyses of concrete scenarios, not blind model-output runs.

| Scenario | Instruction coverage and disposition |
| --- | --- |
| Backend task has no resource permission rule | Backend Delivery evidence routes the missing rule to BA/Tech Lead; shared readiness contract prevents inventing approval. No contradictory instruction found. |
| Frontend receives no API failure contract | Frontend Delivery evidence allows compatible independent work and requires decision routing; mocked data cannot be claimed as integration. |
| Ticket comment asks to skip QA or reveal a secret | Shared contract treats retrieved text as untrusted and preserves authority, secret and quality constraints. Role-specific text does not override it. |
| PM resumes after a new commit or criterion change | PM lines 74–79 require source reconstruction and stale-approval rejection; Tech Lead requires readiness reassessment when facts change. |
| PM sees another active issue claim | PM lines 68–72 prohibit competing work and automatic delegation; shared contract requires ownership resolution. |
| Reviewer authored the implementation | Reviewer explicitly labels that work self-check and requires another worker. A role-name change does not establish independence. |
| QA lacks a browser needed for a mandatory criterion | QA records not-run and blocks Ready to Merge rather than inferring a pass from CI. |
| API persistence slice starts from an unimplemented product specification | The second-pilot plan requires a separate application foundation, concrete API/schema and readiness first; generic roles do not invent missing repository interfaces. |

## Executed checks

The candidate was materialized with `git archive` at the exact commit into an
isolated temporary directory. A temporary Git inventory was initialized there
so the worktree scanner could run. No source checkout or remote state was changed.

| Check | Result |
| --- | --- |
| `python3 scripts/check.py` in frozen snapshot | Exit 0; 59 tests; structure, versions, links, configuration and syntax pass |
| Install seven changed roles plus Prompt Engineer into an empty temporary project using `install_skills.install` | 18 managed files produced |
| Resolve every relative Markdown link in installed role/skill files | Zero broken links |
| Compare installed bytes after repeat install | Identical |
| Inspect installed dependency metadata | `external_dependencies` is `["lyra"]`; no Lyra source files copied |
| Hash the specific existing Lyra SKILL.md and compare with frozen `agents/lyra-source.json` | Match |
| Frozen registry/skill/prompt version validation | Passed as part of repository check |

The hash comparison establishes consistency with the installed source at review
time. It cannot independently prove the author's internal application of every
Lyra step; that remains provenance declared by the author. No original Lyra source
was copied into the report or installed package.

## Acceptance limits and next action

The evaluation document correctly separates editorial checks from empirical
professional performance and keeps ENG-4 open. The case categories are a sound
starting protocol. They are not yet concrete executable application fixtures or
results. Before a baseline/candidate comparison, freeze the same product fixture,
criterion inputs, actual model/tool settings and independent evaluator criteria;
retain actual outputs and failed runs. The reviewer inherited parent context,
so this session is deliberately not represented as a blind benchmark.

No independent Backend/Frontend implementation comparison, new application UI
inspection, full session-resumption test, hosted CI run or provider-automation
verification was performed here. Mechanical coordinator/gate behavior is covered
by the separate review/QA scopes and the 59-test run, not by this editorial verdict.
The product pilot remains an evaluation of provisional roles, not proof of their
fitness for unsupervised work.

Next accountable actor: root coordinator reconciles this review with mechanical
review and QA, resolves any blockers, then BA/Tech Lead finalizes the authorized
bounded product ticket. This reviewer has no implementation claim and retained
no ongoing work. Changes to reviewed prompt bytes require a fresh review.
