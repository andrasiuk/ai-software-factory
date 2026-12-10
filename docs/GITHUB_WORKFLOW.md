# GitHub workflow

The owner created [andrasiuk](https://github.com/andrasiuk), verified as GitHub
Free. The public repositories [ai-software-factory](https://github.com/andrasiuk/ai-software-factory)
and [factory-pilot](https://github.com/andrasiuk/factory-pilot) now exist; Issues
are disabled to avoid duplicate task state. Their local origins are configured.
Scoped connector installation 191164251 is verified. Pilot branches and draft
PR 1 and the central clean snapshot/open PR 1 are published. Reuse these targets.

The owner explicitly selected public open-source products and MIT licensing.
Before mutation verify owner, visibility, existing content, redistribution rights
and plan. Each future application uses its own public repository. Scope
integrations to the intended repositories only.

## Initial publication

Local central work is on `setup/factory-v1`. Git commits use an explicit
`AI Software Factory automation <factory@localhost>` identity because no user
Git identity was configured; global identity was not changed.

Pilot publication used the connector Git-data API: initial main contains the
scaffold, and the task branch imports the three later source snapshots. Tree
hashes match exactly; Source-Commit trailers and recorded mapping preserve
provenance while GitHub-authored commit identities differ. Local history remains
intact. Anonymous fetch and a zero-diff check verify the published candidate.

Central local history contains the former Lyra copy and must not be pushed to a
public remote. Publish only the current clean tracked snapshot, with no Lyra
source, onto a task branch based on a minimal public README/LICENSE bootstrap.
Never force-push or rewrite local history. Record source/tree/remote mapping and
verify the published tree. Use the fetched public branch as the base for future
changes; retain local historical refs without publishing them.

## Normal delivery

Use `feature/ENG-12-description` or `fix/ENG-12-description` with the actual
Linear ID. PR title: `ENG-12: Concrete outcome`. Include the real issue URL in
the body, tests and current-head evidence using the PR template. A local pilot
identifier must never be represented as a real Linear issue.

Read AGENTS.md before work. Keep one task per branch and worktree for concurrent
engineering. Do not force push, delete history or modify another worker's branch.
Independent review and QA must refer to the current head; new changes invalidate
old evidence. Owner approves the concrete merge. No automatic merging.

## CI and protection

`.github/workflows/validate.yml` checks structure, docs, configurations, templates,
role versions, Python syntax and local behavioral tests. It uses a pinned
checkout, read-only token, five-minute job and cancellation. It is not live-run
evidence. The owner authorized free-tier execution; `FACTORY_CI_ENABLED=true` is
now saved in both existing repositories after the [cost policy](COST_POLICY.md)
checks. Both repositories have passing hosted runs. New repositories retain
the opt-in guard until their allowance and paid-overage block are verified.

Both public repositories have a classic `main` protection rule, saved and read
back in Settings → Branches on 2026-12-10: require PR, `validate` from GitHub
Actions, an up-to-date branch, resolved conversations, and enforcement for admins.
Force pushes and deletion are disabled; no bypass actors are configured.

Required GitHub approval count is zero because the owner and agent connector
share one account: separate agent sessions are not separate GitHub approvers.
Independent review/QA and explicit owner merge approval remain procedural gates.
A green or skipped GitHub status alone is not proof of those approvals or a real
test execution; inspect the job and evidence. No protection-rejection write was
attempted against main. Configuration is verified, not a destructive enforcement test.

To amend a rule, open the repository's Settings → Branches → main → Edit, review
the concrete change, save and read it back. Reducing protection requires separate
owner approval. Future projects need their own configured rule after first CI.

## Publication safety

Follow [the security policy](SECURITY.md#before-every-publication-including-connector-writes)
before sending any Git object or PR text. Public draft branches are already public
before CI/merge review. Local hooks cannot intercept connector writes. The
[publication audit](PUBLICATION_AUDIT.md) records bounded scan coverage and residual risks.

## Authorized initial-history cleanup

The owner's explicit 2026-12-10 privacy request authorized a one-time replacement
of the initial factory task-branch history with a sanitized snapshot. This is
complete for advertised Git refs; provider-side cached access remains pending.
See [History cleanup](HISTORY_CLEANUP.md). Main protection was not weakened and
no merge occurred. Normal no-force-push rules still apply. Use the clean local
branch or a fresh clone; never merge or republish the private original history.

## Required validation and scaffold upgrades

The required validate job must execute, not be skipped. An unset or false
`FACTORY_CI_ENABLED` fails its first step before checkout/tests. This starts a
runner; disable Actions workflows before publishing a new repository until
zero-cost execution is established, then enable and verify a real run.

Role-pack installation updates managed prompts only. Existing projects also
need an explicit tooling migration: compare `scripts/publication_guard.py`,
`scripts/check.py`, `.githooks`, workflow files and AGENTS public-content policy.
Preserve product-specific checks, enable hooks in each checkout and verify a
synthetic private-path rejection in an isolated copy. Never overwrite local
project customizations without reconciling their purpose.
