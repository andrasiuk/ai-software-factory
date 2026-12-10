# Role and ticket workflow recommendation

Date: 2026-12-10 (Europe/Warsaw). Status: research and design proposal.
Related work: [ENG-4](https://linear.app/aliaksei-andrasiuk/issue/ENG-4/strengthen-and-evaluate-provisional-professional-role-prompts).

The owner asked how business requirements should become Codex work, whether a
ticket needs a separate prompt, and which existing role/workflow packages are
worth adopting. This document records the comparison and a proposed approach.
It does not accept a new ADR, change role instructions, install a package, start
workers, or establish that a candidate has passed behavioral evaluation.

## Recommendation

Keep the factory's existing Linear, GitHub, role registry and delivery gates.
Use a ready technical ticket as the normal task specification. Add a linked
execution plan when complexity warrants it. A short launch instruction selects
the ticket, repository, role and authorized deliverable; it should not become
another independently maintained copy of the requirements.

The proposed division is:

```mermaid
flowchart TD
  Intent[Owner intent] --> BA[Business Analyst: requirements and acceptance criteria]
  BA --> Approval[Owner: approve business scope]
  Approval --> TL[Tech Lead: inspect repository and prepare technical task]
  Architect[Architect: resolve material design decisions when needed] --> TL
  TL --> Ready[Definition of Ready]
  Ready --> Dev[Codex with selected developer role]
  Dev --> Review[Separate reviewer: current commit]
  Review --> QA[QA: acceptance evidence for current commit]
  QA --> Merge[Owner approval of concrete PR and head]
```

This is a sequence of responsibilities. It does not require eleven active
agents for every task. PM, DevOps and other specialists participate when the
work needs their responsibility. Independent review and QA retain the
separation required by [SDLC](SDLC.md).

## Observed factory state

- [Role registry](../agents/registry.yaml) already selects canonical prompts;
  skill wrappers reference the shared contract and the selected role.
- [Business Analyst](../agents/prompts/business-analyst.md) already owns
  requirements, observable criteria and requirement-to-ticket traceability.
- [Tech Lead](../agents/prompts/tech-lead.md) already owns repository inspection,
  decomposition, dependencies, verification requirements and readiness.
- The [technical task template](../templates/issues/technical-task.md) already
  provides the principal fields needed by an implementer. Its presence does
  not establish that a particular ticket contains sufficient information.
- Backend and Frontend prompts contain useful boundaries and a short workflow,
  but limited guidance for choosing among engineering approaches. The
  [role maturity record](AGENT_ROLES.md#current-maturity) labels all eleven roles
  provisional. The live ENG-4 read returned Backlog, no assignee and no blocking
  relations; its description records no active implementation claim.

## What goes where

| Artifact | Responsibility | Canonical location |
| --- | --- | --- |
| Business requirements | Desired behavior, rules, scope and acceptance examples | Approved product document and linked Linear ticket, with ownership stated |
| Technical task | Bounded change, existing interfaces, constraints, dependencies and verification | Linear ticket using the existing template |
| Significant design decision | Alternatives, selected contract and consequences | Target application's architecture documents and ADRs |
| Execution plan, when needed | Implementation milestones, progress, discoveries and recovery | One linked document in the target application repository |
| Project instructions | Stable conventions, commands and delivery rules | Applicable `AGENTS.md` and canonical project documents |
| Role and skills | Reusable responsibility, decision criteria and procedures | Factory canonical role and selected skill/reference files |
| Launch context | Ticket reference, target repository, selected role/version and permitted result | Current Codex session; source references retained in handoff |

The BA specifies what the product must do. The Tech Lead adds implementation
context after inspecting the actual repository. The developer chooses routine
implementation details within those constraints. Prompt Engineer improves the
reusable role instructions; it is not a mandatory translator between every
ticket and developer.

For a small task with resolved decisions and clear tests, the ticket plus
repository guidance and role is sufficient. A plan becomes useful for multiple
dependent changes, migrations, unfamiliar integrations, long work or handoffs
between sessions. A major feature may need several linked technical tickets;
it should not become one oversized instruction with hidden dependencies.

Requirements remain authoritative in their declared source. Plans reference
acceptance criteria instead of silently redefining them. Any launch snapshot
needs its source ticket revision or retrieval time; the worker re-reads current
state before claiming work. A material requirement change triggers readiness
reassessment. A new code commit invalidates previous review evidence as already
required by SDLC.

## Terminology and context

For this factory, a role is a reusable contract describing responsibility and
judgment. A skill packages a repeatable procedure and any supporting resources.
An agent is a running worker with instructions, context and tools. A subagent
is a worker delegated a bounded task by another worker. A role file alone does
not start a worker or restrict its actual credentials.

A launch needs the selected ticket, relevant approved design, repository
instructions and selected role. Tools must make those sources accessible:
mentioning a ticket ID does not supply its contents. Without connector access,
the fallback is a dated, sanitized task snapshot with necessary linked content
and an explicit freshness limitation. Loading every role and every document
into every session would obscure the task's relevant context.

## External sources and candidate fit

Sources were read on the date above. Descriptions are documentation evidence,
not results of running these packages in this factory.

| Candidate | Verified documentation | Proposed use and integration cost |
| --- | --- | --- |
| [BMad Method](https://github.com/bmad-code-org/BMAD-METHOD) | Role-oriented process with analysis, product, UX, architecture and development; documented Codex support. [Current workflow](https://docs.bmad-method.org/start/how-bmad-works/) treats a ticket as the specification and scales planning to the work. | Closest reference for the owner's team model. Adapt role responsibilities and handoffs. Full adoption introduces its ticket tree and requires a deliberate mapping to Linear. |
| [GitHub Spec Kit](https://github.com/github/spec-kit) | Structured specification, planning and task decomposition, with [coding-agent integrations](https://github.github.io/spec-kit/integrations/index.html). | Useful reference for the BA-to-Tech-Lead handoff and bounded technical tasks. A full installation adds its own artifacts and process; reconcile ownership before adoption. |
| [Superpowers](https://github.com/obra/superpowers) | Composable planning, debugging, testing, review and verification skills; README documents Codex distribution and a behavioral evaluation harness. | Inspect selected practices for developer skills. Its automatic workflow, delegation and strict test-first rules require adaptation to factory authorization and proportionate checks. |
| [OpenAI Plugins](https://github.com/openai/plugins) | Official collection of plugin examples, including focused development integrations. The [older skills repository](https://github.com/openai/skills) explicitly directs readers here. | Reference for Codex packaging and focused capabilities. It is not evidence that a complete BA/backend/frontend workforce has been accepted for this project. |

Root license files for BMad Method, Spec Kit and Superpowers were read and each
declares MIT. Before importing selected files, pin the exact upstream revision,
inspect the files and dependencies, and preserve the applicable license and
attribution. No third-party source is copied by this proposal. Distribution
format and marketplace presence do not establish effectiveness on our tasks.

Other primary guidance used:

- [OpenAI AGENTS.md guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md):
  stable repository instructions belong in the repository instruction chain.
- [OpenAI skill guidance](https://learn.chatgpt.com/docs/build-skills): focused
  workflows, explicit inputs/outputs, selective context loading and trigger tests.
- [OpenAI prompting guidance](https://learn.chatgpt.com/docs/prompting): describe
  the desired result, relevant context and boundaries in proportion to the task.
- [Anthropic's workflow/agent patterns](https://www.anthropic.com/research/building-effective-agents):
  start with simple compositions and justify added autonomy. The 2024 article
  warns that its tooling examples have aged; only the architectural principle
  is used here.
- [OpenAI's execution-plan example](https://developers.openai.com/cookbook/articles/codex_exec_plans):
  a useful illustration of a maintained plan for complex work. The page is
  marked archived; its model/API advice is not a current recommendation or a
  mandatory Codex requirement.

The shell documentation helper failed to retrieve the manual because of DNS
resolution (exit 1). Official pages were subsequently read through the web
tool. No product claim depends on a successful helper download.

## Proposed improvement to role quality

Retain the existing shared contract and thin skill wrappers. Improve the
canonical roles through the existing Lyra DEEP process, using focused references
for depth instead of repeating all project rules in every prompt. Project stacks
come from the target repository; no universal stack should be invented here.

| Role | Decision guidance to develop | Representative evaluation |
| --- | --- | --- |
| Backend | Contract compatibility, authorization boundaries, transaction and retry semantics, migrations, error handling and proportionate tests | A bounded API change with invalid input, unauthorized access, duplicate requests and a recoverable failure where relevant |
| Frontend | Existing design system, state ownership, async behavior, semantic accessibility, keyboard use and responsive layout | A form or list with loading/empty/error/success states, keyboard navigation and narrow-screen verification |
| BA | Contradictions, business rule examples, measurable acceptance and explicit unresolved decisions | An ambiguous request that must become bounded criteria without invented business policy |
| Tech Lead | Repository evidence, task size, dependencies, minimal technical decisions and verification mapping | A feature prepared as an executable task with a justified choice of ticket-only or additional plan |
| Reviewer and QA | Current-commit evidence, independent assessment, criterion coverage and reproducible defects | Seeded defects that must prevent acceptance despite a plausible developer report |

These are proposed evaluation categories, not new requirements for every coding
task. They should be selected for the approved stack and risk of each case.

Evaluate the current and revised role against the same fixtures, model/settings
and tools. Record the role version, source commit, task inputs, actual outputs,
checks, unsupported assumptions, scope violations and human corrections. Include
normal, missing-context, boundary, conflicting-instruction and failure cases.
Use separate review/QA evidence, repeat variable cases when needed, and retain
failed runs. Structural validation and eloquent role descriptions do not prove
professional performance. No empirical role evaluation was run in this research.

## Next work and acceptance boundaries

1. Tech Lead prepares ENG-4 for requirements review using this comparison:
   agree the initial Backend/Frontend task fixtures, target stack, measurable
   evaluation rubric and selected source practices. Preserve its live state
   until the real readiness criteria are met.
2. Prompt Engineer applies the owner's existing Lyra in DEEP mode to the
   canonical roles, with registry/skill versions and provenance updated together.
3. Separate workers evaluate the candidate versions and compare their results
   with the baselines. Launch requires the existing authorization and claim rules.
4. Expand to other roles after the first two have useful measured evidence.
   Keep application fixtures in their own repository, following factory scope.

This preserves the zero-additional-recurring-cost policy and manual launch in
[ADR 0001](adr/0001-manual-first.md). A persistent orchestrator, automatic role
dispatch and migration of the task source of truth are not needed to answer the
current problem. No candidate package has been installed or certified here.

## Validation and delivery record

- `python3 scripts/check.py`: exit 0; structure, configuration, role versions,
  relative documentation links and Python syntax passed; 48 tests passed.
- The check includes a worktree publication scan. Nothing was staged, committed
  or published in this research step; no outgoing-history approval is claimed.
- Changed artifacts: this proposal and its entry in the documentation map.
  Existing role prompts, skill wrappers, registry and Linear state are unchanged.
- Open limitation: candidate packages and revised professional roles have not
  been executed or independently evaluated. There is no measured quality ranking.
- Next accountable role: Tech Lead for bounded ENG-4 requirements/readiness,
  then Prompt Engineer using Lyra DEEP. The research itself has no open blocker.
