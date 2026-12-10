# Documentation map

Start with the [required context](../AGENTS.md#required-project-context), selected
role and [current plan checkpoint](PLAN.md#current-checkpoint). Then use the row
below to select task inputs from the canonical sources. Read relevant sections,
not every linked document. These rows neither select a role nor waive mandatory
reads or gates; [reuse and recovery](ROLE_SELECTION.md#context-reuse-and-freshness)
apply in the same conversation. Historical evidence stays available in the map.

| Active role | Required task inputs beyond the shared base | Broaden reads when |
| --- | --- | --- |
| Project Manager | Live ticket state, dependencies/claims, approvals, current plan and next gate evidence | A blocked dependency or conflicting status needs its source evidence |
| Business Analyst | Approved intent, relevant business rules, acceptance criteria and affected requirements | A user/data/access boundary or unresolved requirement affects scope |
| Solution Architect | Approved requirements, affected interfaces, accepted ADRs and security/cost constraints | A changed system boundary or tradeoff needs architectural history |
| Tech Lead | Accepted design, dependencies, implementation scope, security criteria and required checks | Readiness or implementation ownership is incomplete |
| Backend / Frontend / Full-stack Developer | Ready ticket, relevant source/interfaces, acceptance criteria, current head and checks | A change crosses a component boundary or invalidates a decision |
| DevOps Engineer | Authorized environment change, relevant setup/runtime configuration and verification | Exposure, credentials, deployment or cost assumptions change |
| Code Reviewer | Exact base/head diff, approved criteria/design, check evidence and applicable security decisions | A finding needs unchanged callers, prior decisions or missing evidence |
| QA Engineer | Current head, acceptance criteria, test procedure, review findings and environment limits | A failure or coverage gap needs adjacent behavior or historical evidence |
| Prompt Engineer | Target instructions as source data, existing Lyra DEEP dependency, relevant evaluation cases | Conflicting authority or a behavioral failure needs source provenance |
| AI Systems Architect (owner-only, factory) | Explicit owner scope, affected AI-system contracts/ADRs and verification criteria | A system, context or orchestration boundary changes; no operational handoff follows |

## Canonical sources

| Need | Canonical source |
| --- | --- |
| Scope and acceptance | [Master task](requirements/MASTER_TASK.md) |
| Current progress | [Plan](PLAN.md), [implementation report](IMPLEMENTATION_REPORT.md) |
| Observed environment | [Audit](SETUP_AUDIT.md) |
| System boundaries | [Architecture](ARCHITECTURE.md), [ADR 0001](adr/0001-manual-first.md) |
| Setup and operation | [Setup guide](SETUP_GUIDE.md), [operating guide](OPERATING_GUIDE.md) |
| Delivery gates | [SDLC](SDLC.md) |
| Session coordination | [Coordinator contract and helper](COORDINATOR.md) |
| Role candidate acceptance | [Authoring, cases and unrun evaluations](ROLE_EVALUATION.md) |
| Offline usage measurement | [Private input, aggregate output and fixed fixtures](ROLE_EVALUATION.md#offline-usage-measurement-eng-13) |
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
