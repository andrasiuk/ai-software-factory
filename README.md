# AI Software Factory

Reusable, human-supervised software delivery infrastructure using Codex,
Linear, GitHub, Markdown and deterministic checks. Version: **1.0.0-pre.2**.

**MVP acceptance is pending.** Local implementation and external provisioning
have separate evidence. Start with [implementation status](docs/IMPLEMENTATION_REPORT.md)
and the [phase plan](docs/PLAN.md); neither a prompt nor a passing local test
establishes a working integration.

## Start here

- Owner: [setup](docs/SETUP_GUIDE.md), [operation](docs/OPERATING_GUIDE.md).
- Engineer: [AGENTS.md](AGENTS.md), [documentation map](docs/README.md).
- Workforce: [role registry](agents/registry.yaml), [role guide](docs/AGENT_ROLES.md).
- Verification: `python3 scripts/check.py` (Python 3.11+, no third-party dependencies).

Linear owns task state. GitHub owns source, versioned instructions and test
evidence. The owner approves requirements, business priorities and merges.
Level 1 is manually launched; Level 2 requires verified live integrations;
Level 3 is an architecture proposal, not an implemented orchestrator.

The owner selected public open-source repositories for the factory, pilot and
future products. Original work uses [MIT](LICENSE); see [component notices](THIRD_PARTY_NOTICES.md)
for the external, locally installed Lyra dependency. Its text is not distributed.
Both GitHub repositories are public. The [factory PR](https://github.com/andrasiuk/ai-software-factory/pull/1)
and [pilot PR](https://github.com/andrasiuk/factory-pilot/pull/1) are open and unmerged;
the pilot remains a draft. Hosted CI passed in both. Linear configuration and
native PR linking, direct Cloud checks and the manual fallback are verified.
Native Linear-to-Codex launch and full acceptance remain pending.

No paid API, hosting, permanent agents or new subscription is required by the
local implementation. Hosted CI is enabled in both repository settings after
verifying free usage and blocking paid overage. Both main branches require
a PR and current GitHub Actions validation. See [cost policy](docs/COST_POLICY.md).
