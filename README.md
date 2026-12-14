# AI Software Factory

**Take an app idea to a reviewed pull request with Codex.**

Set up a new application with a pinned set of AI roles, templates, and delivery
checks. Use Linear for requirements and decisions, and keep product code in its
own GitHub repository. The Factory helps you turn a request into an approved
ticket and see which checks passed on the code you are about to merge.

[Quick start](#quick-start) · [Worked example](#worked-example) · [Delivery workflow](#delivery-workflow) · [Architecture](#architecture) · [Capabilities and status](#capabilities-and-status)

## Quick start

You need Git and Python **3.11 or newer**. The checks run offline with Python's
standard library once the repository is cloned.

**1. Check the Factory.** Clone the repository and check out the example
revision below. For your own application, choose a
[reviewed Factory revision](docs/RELEASES.md) and record it before setup.

```sh
git clone https://github.com/andrasiuk/ai-software-factory.git
cd ai-software-factory
git checkout --detach fccd6754fa41d18cbfe4a639163b47b9730eaa74
python3 scripts/check.py
```

**2. Scaffold an application.** From the same checkout, generate a managed
project in a new directory and verify its installed roles.

```sh
python3 scripts/bootstrap_project.py --name my-app --target ../my-app --profile managed
cd ../my-app
python3 scripts/select_role.py --verify-pack
```

This creates a local scaffold with project templates, six roles including a
Project Manager (PM), and a manifest recording the pinned instructions. Pack
verification checks for missing or changed role files. Add product tests before
using the application check as evidence that the app works.

**3. Set up delivery.** Give the app its own GitHub repository and Linear
project, complete `.factory/project.json`, and commit the role pack and manifest
with the app. Agree on the first ticket's acceptance criteria. Once the ticket
is ready, start the selected role in Codex with the ticket link, app repository,
and working environment. An authorized PM can coordinate the handoff within the
capabilities of the current Codex session. Follow the [setup guide](docs/SETUP_GUIDE.md#5-checks-and-new-project)
and [operating guide](docs/OPERATING_GUIDE.md#start-a-request) for the full setup.

## Worked example

> Export only the selected rows to CSV.

In the [managed-app pilot](https://linear.app/aliaksei-andrasiuk/issue/ENG-43/f15-live-pilot-export-only-selected-rows-to-csv),
that request became a ticket for a small Python app. The approved criteria
required only selected rows in source order, correct CSV quoting, and a
header-only result for an empty selection.

The first draft deliberately included an extra row to exercise the review gate.
Review caught it, the developer added a regression test, and a fresh PM session
recovered the same ticket and PR without duplicating either one. The corrected
commit passed CI, independent review, and QA in the
[pilot PR](https://github.com/andrasiuk/ai-software-factory-f15-pilot/pull/1).
The owner later approved the [merge](https://github.com/andrasiuk/ai-software-factory-f15-pilot/commit/dc3c054dcaa5c3782ea30a7ee2d36e5252309d43).

## Delivery workflow

```mermaid
flowchart TD
    accTitle: Delivery from request to verified completion
    accDescr: Analyze the request and investigate open questions, then approve scope and confirm readiness. Start the selected Codex role, verify the current pull request commit through CI, review, and QA, and approve the exact merge before updating Linear.
    Request["Analyze the request in Linear"] --> Ready{"Scope approved and ticket ready?"}
    Ready -->|Open question| Research["Run a research spike or revise scope"]
    Research --> Request
    Ready -->|Authorized start| Build["Codex opens a draft PR from a task branch"]
    Build --> Evidence{"Current commit passes CI, independent review, and QA?"}
    Evidence -->|Changes requested| Build
    Evidence -->|Checks pass| Approval["Owner approves the exact merge"]
    Approval --> Done["Verify the merge and reconcile Linear"]
```

Before implementation, record a [Scope v1](docs/SDLC.md#structured-scope-evidence)
with the agreed criteria and have the Tech Lead confirm readiness. Settle
unanswered design questions in a [research spike](templates/issues/research-spike.md)
when needed. The developer works on a task branch, and CI, independent code
review, and QA provide evidence for the current PR commit.

A scope change goes back for approval. A changed commit needs fresh quality
evidence. If work is interrupted, recover the run and check which actions
already happened before retrying. Update Linear to Done after verifying the
approved merge. See the [delivery gates](docs/SDLC.md) and
[run recovery](docs/COORDINATOR.md#recover-an-interrupted-run-offline).

## Architecture

```mermaid
flowchart TD
    accTitle: Factory, Codex, Linear, and the application repository
    accDescr: The owner and coordinator manage decisions and tasks in Linear. Factory supplies pinned roles and offline checks. Codex uses the ticket and app's installed instructions to work in the separate GitHub repository, where pull requests and commit-linked evidence are recorded.
    Owner["Owner and PM"] --> Linear["Linear · Scope, status, and handoffs"]
    Owner -->|Authorizes start| Codex["Codex · Scoped role sessions"]
    Linear -->|Ticket and handoff| Codex
    Factory["Factory repository · Role packs and offline checks"] -->|Supplies pinned roles| App["GitHub app repository · Code and PRs"]
    Factory -->|Supplies preflight checks| Owner
    App -->|Installed role instructions| Codex
    Codex -->|Task branch and PR| App
    App --> Quality["CI, independent review, and QA"]
    Quality -->|Evidence for the current commit| Owner
```

The **Factory repository** supplies roles, templates, and offline tools that
check inputs and evidence for handoffs. **Linear** holds the agreed scope and
work status. **Codex** executes the selected role with the authority supplied by
the host. The **application repository** holds product code, its pinned role
pack, and GitHub PRs with linked check results. The owner controls scope and
merge decisions. See the [architecture guide](docs/ARCHITECTURE.md) and
[security model](docs/SECURITY.md) for enforcement boundaries.

## Capabilities and status

| Capability | What it gives you today |
| --- | --- |
| Versioned role packs | Check installed role integrity and preview [controlled updates or rollback](docs/RELEASES.md#upgrade-an-installed-pack). The [role guide](docs/AGENT_ROLES.md) covers the full registry. |
| Scoped acceptance and recovery | Tie decisions and quality evidence to the ticket and PR commit. A fresh coordinator can [recover an interrupted run](docs/COORDINATOR.md#recover-an-interrupted-run-offline) and check existing issues, PRs, and merges before retrying writes. |
| Optional routing and measurement | The [routing advisor](docs/implementation/ENG-45-adaptive-routing.md) recommends a role and can suggest a model and effort when an approved policy enables it. [Usage measurement](docs/ROLE_EVALUATION.md#offline-usage-measurement) runs on demand over selected records. |
| Pilot and comparison evidence | The [managed-app pilot](https://github.com/andrasiuk/ai-software-factory-f15-pilot/pull/1) exercised the live review and merge path. A separate [local rehearsal](docs/pilot/ENG-46-layered-pilot.md) checked browser, API, and SQLite behavior. The [controlled comparison](docs/implementation/ENG-47-comparative-evaluation.md) used synthetic tasks and leaves owner time savings and actual spend unknown. |

**Start with the verified manual workflow.** Use local Codex or launch directly
in Codex Cloud when the target environment and access are verified. Launching
Codex from a Linear ticket remains blocked on Legacy environment discovery
([ENG-5](https://linear.app/aliaksei-andrasiuk/issue/ENG-5)). Background
orchestration with Symphony is deferred. The project is still pre-release,
with the operational role profiles provisional pending representative
[evaluation](docs/AGENT_ROLES.md#current-maturity).

## Further reading

- [Setup and operating guide](docs/SETUP_GUIDE.md) for project configuration and [day-to-day handoffs](docs/OPERATING_GUIDE.md).
- [Documentation map](docs/README.md) for role instructions, templates, architecture, and recorded evidence.
- [Cost policy](docs/COST_POLICY.md) and [security model](docs/SECURITY.md) for account, access, and hosted CI boundaries.

Original work is licensed under [MIT](LICENSE). Prompt authoring uses Lyra as an
external local dependency. See the [third-party notices](THIRD_PARTY_NOTICES.md).
