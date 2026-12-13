# AI Software Factory

**Take a product idea from a well-defined Linear ticket to a reviewed GitHub pull request.**

AI Software Factory gives engineers a repeatable, human-supervised way to work
with Codex. Versioned roles, reusable templates, and deterministic checks keep
requirements, decisions, and test evidence traceable across handoffs. This
repository holds the delivery infrastructure. Each business application lives
in its own repository.

[Quick start](#quick-start) · [How it works](#how-it-works) · [Pilot PR](https://github.com/andrasiuk/factory-pilot/pull/1) · [Documentation](#documentation)

> [!NOTE]
> **MVP acceptance is pending.** All eleven operational role prompts are
> provisional professional baselines and still require representative
> evaluation. See [role maturity](docs/AGENT_ROLES.md#current-maturity).

## At a glance

- **Versioned AI roles and skills** give Codex a defined responsibility and
  handoff. Application repositories can pin the roles they use.
- **Linear** holds requirements, dependencies, and task state. **GitHub** holds
  source, pull requests, and evidence for the commit being reviewed.
- **Reusable templates** cover project setup, tickets, pull requests, and
  handoffs. **Deterministic checks** run offline and in enabled GitHub Actions.
- **People control the gates.** An operator starts Codex sessions manually.
  Review and QA are independent, and the owner approves the scope and each merge.

## How it works

### System architecture

```mermaid
flowchart TD
    accTitle: AI Software Factory responsibility layers
    accDescr: The owner sets scope. Linear holds task state. Manually started Codex sessions use versioned instructions and submit work to GitHub. Checks, independent review, and QA produce evidence tied to the PR commit.
    Owner["Product · owner decisions"] --> Linear["Project · Linear tasks and state"]
    Linear -->|Manual handoff| Codex["Engineering · Codex sessions"]
    Roles["Role registry and skills"] -.-> Codex
    Codex --> GitHub["Engineering · GitHub source and PRs"]
    GitHub --> Checks["Automation · deterministic checks"]
    Checks --> Quality["Quality · independent review and QA"]
```

### Delivery workflow

```mermaid
flowchart TD
    accTitle: Manual-first delivery from request to Linear reconciliation
    accDescr: Scope approval and readiness precede the manual start. CI, independent review, and QA precede explicit owner approval of the PR commit. Linear is reconciled after the merge is observed.
    Request["Owner request"] --> Analysis["Analysis and Linear ticket"]
    Analysis --> Scope{"Owner approves scope"}
    Scope --> Design["Design and readiness check"]
    Design -->|Operator starts Codex manually| Build["Develop on a task branch and open a PR"]
    Build --> CI["Local checks and GitHub Actions CI"]
    CI --> Review["Independent code review"]
    Review --> QA["Independent QA against acceptance criteria"]
    QA --> Approval{"Owner approves the PR commit"}
    Approval --> Merge["Merge to main"]
    Merge --> Done["Verify merge and reconcile Linear"]
```

The diagram shows the passing path. A failed gate returns the task for changes.
Review and QA evidence must refer to the current PR commit. See the [delivery gates](docs/SDLC.md).

### Project management in action

![Cropped Linear Engineering issues view showing AI Software Factory work in Blocked, Backlog, and Done](https://raw.githubusercontent.com/andrasiuk/ai-software-factory/041d2d17f8d75561fce1cec2d53401688bc0396a/docs/assets/linear-engineering-issues.webp)

*AI Software Factory work in the shared Engineering issue view, captured on
December 10, 2026. The crop shows how the team tracks task state, relationships,
and project ownership. Codex sessions are started separately by an operator.*

## Capabilities and maturity

| Status | Evidence and current use |
| --- | --- |
| **Implemented and verified** | Role-pack installation, project and ticket templates, and offline checks. The [manual-route pilot](docs/PILOT_REPORT.md) passed hosted CI and merged with owner approval. |
| **Manual · Level 1** | The desktop fallback was exercised with live Linear access and local tests. The operator reads the ready ticket and starts Codex. |
| **Partially verified · Level 2** | Native GitHub PR links in Linear and a direct Codex Cloud pilot run were verified. Level 2 depends on verified live integrations for the route in use. |
| **Blocked** | Native Linear-to-Codex launch fails during environment discovery. Use the desktop fallback while [ENG-5](https://linear.app/aliaksei-andrasiuk/issue/ENG-5/investigate-native-codex-environment-discovery-from-linear) is open. |
| **Proposed · Level 3** | Autonomous orchestration exists as an architecture proposal. Current delivery uses manually started sessions. |

See the [implementation report](docs/IMPLEMENTATION_REPORT.md) and
[integration evidence](docs/INTEGRATIONS.md) for what was exercised and what remains open.

## The AI team

The [registry](agents/registry.yaml) defines eleven operational roles. Their
prompts are provisional. A new factory conversation defaults to Project Manager
unless the owner selects another role. See [role selection](docs/ROLE_SELECTION.md).

| Role | Responsibility |
| --- | --- |
| Business Analyst | Turns approved product intent into requirements and testable acceptance criteria. |
| Project Manager | Coordinates priorities, dependencies, claims, and handoffs. |
| Solution Architect | Designs the smallest viable solution and records material decisions. |
| Tech Lead | Prepares executable tickets and checks readiness. |
| Frontend Developer | Implements and validates accessible, responsive user interfaces. |
| Backend Developer | Implements and tests server and data behavior. |
| Full-stack Developer | Delivers bounded features across existing frontend and backend interfaces. |
| Code Reviewer | Independently inspects the current change for defects, security, and maintainability. |
| QA Engineer | Independently verifies acceptance criteria against the current commit. |
| DevOps Engineer | Makes local checks and approved infrastructure reproducible. |
| Prompt Engineer | Authors and evaluates role instructions using the existing Lyra skill. |

## Quick start

You need Git and Python **3.11 or newer**. The factory check runs offline with
the Python standard library. The clone step requires access to GitHub.

```bash
git clone https://github.com/andrasiuk/ai-software-factory.git
cd ai-software-factory
python3 scripts/check.py
```

To run delivery, connect Codex to the intended GitHub repository and Linear
project using the [setup guide](docs/SETUP_GUIDE.md). The
[operating guide](docs/OPERATING_GUIDE.md) walks through the manual handoffs.

## Example request

> Give contributors a command that turns a ticket title into an ASCII branch slug.

The [pilot ticket](docs/pilot/TICKET.md) turned the request into a CLI scope
and concrete acceptance examples. `Fix Login Bug` must produce `fix-login-bug`.
A title with no ASCII letters or digits must exit with code `2`.

An operator started Codex manually. The
[pilot pull request](https://github.com/andrasiuk/factory-pilot/pull/1) passed
checks, independent review, and QA. After the owner approved the merge, the
team verified the merge and reconciled the Linear issue.

## Documentation

- **Set up and operate** with the [setup guide](docs/SETUP_GUIDE.md) and [operating guide](docs/OPERATING_GUIDE.md).
- **Understand the system** through the [architecture](docs/ARCHITECTURE.md) and [role guide](docs/AGENT_ROLES.md).
- **Verify behavior** against the [implementation report](docs/IMPLEMENTATION_REPORT.md) and [integration evidence](docs/INTEGRATIONS.md).
- **Understand current limits** in the [security policy](docs/SECURITY.md), [cost policy](docs/COST_POLICY.md), and [roadmap](docs/ROADMAP.md).

For all guides and evidence, see the [documentation index](docs/README.md).

## Trust, cost, and licensing

Use the narrowest available repository and workspace access. The host sandbox
and connector scopes enforce tool access. Role instructions define operating
responsibilities. The owner approves the exact PR commit before merge.

The design targets **zero additional recurring cost**. It uses local checks
and approved GitHub Actions runs on standard runners. The workflow requires
no paid API, dedicated hosting, or always-on agents. See the [cost policy](docs/COST_POLICY.md).

Original work is licensed under [MIT](LICENSE). Prompt authoring uses Lyra as an
external local dependency. Its text is excluded from distribution. See
[third-party notices](THIRD_PARTY_NOTICES.md).
