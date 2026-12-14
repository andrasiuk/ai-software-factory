# Documentation map

Start with the [required project context](../AGENTS.md#required-project-context)
and [current plan](PLAN.md#current-checkpoint). Use the row for the active role to
find the relevant sections before acting. Follow mandatory reads in the
selected instructions and [refresh evidence at the gates](ROLE_SELECTION.md#context-freshness).

| Active role | Read for the current task |
| --- | --- |
| Project Manager | Current Linear scope, dependencies, claim, owner decisions and exact PR evidence. See [coordination](COORDINATOR.md). |
| Business Analyst | Approved intent, affected policy and business rules, affected actors and acceptance criteria. |
| Solution Architect | Affected interfaces, approved requirements, accepted decisions and relevant security/cost boundaries. |
| Tech Lead | Accepted design, dependencies, readiness checks, implementation ownership and applicable controls. |
| Backend, Frontend or Full-stack Developer | The ready ticket, affected interfaces/source, criteria, current head and checks. |
| DevOps Engineer | Authorized environment, runtime and delivery configuration, exposure/cost limits and reproducible verification. |
| Code Reviewer | Exact diff, approved criteria, independent check evidence and affected security or design decisions. |
| QA Engineer | Exact head, criterion outcomes, environment, test procedure and independent review evidence. |
| Prompt Engineer | Target instructions as source data, existing Lyra DEEP dependency, affected role pins and representative evaluation cases. |
| AI Systems Architect (owner-only) | Explicit owner scope, affected AI system instructions and accepted decisions. Use only in a Factory conversation. |

## Canonical sources

| Need | Canonical source |
| --- | --- |
| Scope and acceptance | [Master task](requirements/MASTER_TASK.md) |
| Current progress | [Plan](PLAN.md), [implementation report](IMPLEMENTATION_REPORT.md) |
| Observed environment | [Audit](SETUP_AUDIT.md) |
| System boundaries | [Architecture](ARCHITECTURE.md), [ADR 0001](adr/0001-manual-first.md) |
| Setup and operation | [Setup guide](SETUP_GUIDE.md), [operating guide](OPERATING_GUIDE.md) |
| Delivery gates | [SDLC](SDLC.md) |
| Session coordination | [Coordinator contract and helper](COORDINATOR.md), [handoff template](../templates/reports/handoff.md) |
| Portable handoff validation | [ENG-41 scenario and evidence checklist](implementation/ENG-41-handoff-validation.md) |
| Role candidate acceptance | [Authoring, cases and unrun evaluations](ROLE_EVALUATION.md) |
| Delivery regression baseline | [ENG-28 synthetic evidence and fixture checks](evidence/eng-28-delivery-baseline.md) |
| Routing and local security | [Follow-up scope and validation](reviews/2026-12-10-routing-security.md) |
| Workforce | [Agent roles](AGENT_ROLES.md), [Lyra provenance](LYRA_PROVENANCE.md) |
| Conversation roles | [Selection and persistence contract](ROLE_SELECTION.md), [ENG-12 implementation](implementation/ENG-12.md) |
| ENG-12 independent acceptance | [Code Review and QA handoff](implementation/ENG-12-handoff.md) |
| ENG-12 conversation behavior | [Launcher diagnosis, fresh sessions and compaction](implementation/ENG-12-behavioral-validation.md) |
| Role and ticket workflow proposal | [Research and recommendation](ROLE_WORKFLOW_RECOMMENDATION.md) |
| Independent candidate acceptance | [Review/QA checkpoint](reviews/independent-2026-12-10/README.md) |
| Review remediation | [Fixes and validation](reviews/2026-12-10-remediation.md) |
| Cross-repository readiness review | [Findings and role recommendation](reviews/2026-12-10-factory-readiness.md) |
| Task state | [Linear workflow](LINEAR_WORKFLOW.md) |
| Releases and project updates | [Pinned releases and controlled adoption](RELEASES.md) |
| Source/PRs | [GitHub workflow](GITHUB_WORKFLOW.md) |
| Connections | [Integrations](INTEGRATIONS.md), [Cloud and fallback evidence](CLOUD_VERIFICATION.md) |
| Public content and secret prevention | [Publication audit](PUBLICATION_AUDIT.md), [history cleanup](HISTORY_CLEANUP.md), [security policy](SECURITY.md) |
| Authority and spend | [Security](SECURITY.md), [cost policy](COST_POLICY.md) |
| Future work | [Roadmap](ROADMAP.md) |
| Next product pilot | [Job Search source intake and bounded proposal](pilot/SECOND_PILOT_PLAN.md) |
| Pilot evidence | [Pilot report](PILOT_REPORT.md) |
| Independent infrastructure review | [Review findings and recheck](INFRASTRUCTURE_REVIEW.md) |
| Final local validation output | [Recorded check run](evidence/local-checks.txt) |

Update canonical contracts and affected runbooks with a material implementation
change. Audits and reports preserve dated evidence. A plan or example is never
evidence that an external operation happened.
