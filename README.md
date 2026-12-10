# AI Software Factory

Reusable, human-supervised software delivery infrastructure using Codex,
Linear, GitHub, Markdown and deterministic checks. Local candidate: **1.0.0-pre.5**.

**MVP acceptance is pending. All eleven role prompts are provisional baselines,
not final professional profiles.** See [role maturity](docs/AGENT_ROLES.md#current-maturity).
Local implementation and external provisioning
have separate evidence. Start with [implementation status](docs/IMPLEMENTATION_REPORT.md)
and the [phase plan](docs/PLAN.md); neither a prompt nor a passing local test
establishes a working integration.

## Project management in action

AI Software Factory uses Linear as the operational source of truth for task
state. This curated snapshot comes from the real Engineering issues view and
focuses on AI Software Factory work across the visible workflow groups.

![Curated Linear Engineering issues view showing AI Software Factory work in Blocked, Backlog and Done](docs/assets/linear-engineering-issues.webp)

*The shared Engineering view makes blocked work, backlog, completed tasks,
issue relationships and project ownership visible at a glance. This is a
curated crop, not a separate project-only board; it demonstrates task
management and visibility, not automatic Codex dispatch or autonomous
execution.*

## Start here

- Owner: [setup](docs/SETUP_GUIDE.md), [operation](docs/OPERATING_GUIDE.md).
- Engineer: [AGENTS.md](AGENTS.md), [documentation map](docs/README.md).
- Workforce: [role registry](agents/registry.yaml), [role guide](docs/AGENT_ROLES.md).
- Conversations: [persistent role selection](docs/ROLE_SELECTION.md), default PM;
  [ENG-12 local implementation](docs/implementation/ENG-12.md).
- Verification: `python3 scripts/check.py` (Python 3.11+, no third-party dependencies).

Linear owns task state. GitHub owns source, versioned instructions and test
evidence. The owner approves requirements, business priorities and merges.
Level 1 is manually launched; Level 2 requires verified live integrations;
Level 3 is an architecture proposal, not an implemented orchestrator.

The owner selected public open-source repositories for the factory, pilot and
future products. Original work uses [MIT](LICENSE); see [component notices](THIRD_PARTY_NOTICES.md)
for the external, locally installed Lyra dependency. Its text is not distributed.
Both GitHub repositories are public. The [factory PR](https://github.com/andrasiuk/ai-software-factory/pull/1)
was merged with explicit owner approval at `f524c5b`. The [pilot PR](https://github.com/andrasiuk/factory-pilot/pull/1)
was merged with explicit owner approval at `6c6defd`. Factory documentation PR 2
was subsequently merged at `bdd24f6`. Hosted CI passed in both. Linear
configuration, native PR linking, direct Cloud checks and the desktop/manual
fallback are verified. Native Linear-to-Codex launch remains unavailable; the
pilot continues through the manual route permitted by the master task.

No paid API, hosting, permanent agents or new subscription is required by the
local implementation. Hosted CI is enabled in both repository settings after
verifying free usage and blocking paid overage. Both main branches require
a PR and current GitHub Actions validation. See [cost policy](docs/COST_POLICY.md).
