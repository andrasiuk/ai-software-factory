# Setup guide

Read the [audit](SETUP_AUDIT.md) and [implementation report](IMPLEMENTATION_REPORT.md)
first; reuse existing accounts/configuration. Current workspace supplied by owner:
https://linear.app/aliaksei-andrasiuk/. Do not create another one.

## 1. GitHub account and organization

The owner-created organization [andrasiuk](https://github.com/andrasiuk) is on
GitHub Free. Both requested repositories now have public visibility and local origins point
to them. GitHub Issues are disabled. The browser is authenticated; the connector
now has organization installation `191164251`, scoped to the two factory repos.

The [ChatGPT Codex Connector installation](https://github.com/apps/chatgpt-codex-connector/installations/select_target)
was completed with owner approval for `andrasiuk`, **Only select repositories**,
with exactly `ai-software-factory` and `factory-pilot`. Both repos were read back
with write access and pilot publication/PR writes succeeded. Never put tokens or
passwords in chat. Do not grant
access to all current/future repositories or recreate existing resources.

If using a working official GitHub CLI instead, verify `gh --version`, then
`gh auth login --web --git-protocol https` and `gh auth status`. No CLI is
currently installed here. Prefer the already connected plugin for supported
operations; its current tool set lacks repository/organization creation.

Follow the initial publication procedure in [GitHub workflow](GITHUB_WORKFLOW.md).
Record actual URLs/visibility/default branch in the report. Do not publish until
the target owner and approved public visibility are verified.

## 2. Linear

Linear is now callable after the owner restarted the app. The Primary connection
has read/write scopes and real issue operations passed. No reinstall or new chat
is required at this checkpoint. Workspace URL remains the existing one above.

Reuse Engineering/ENG and both existing projects (receipt in
`docs/evidence/linear-verification.json`). The team rename, Free plan, 12 target
states, initial labels and seven shared views are verified. Preserve identities
and the onboarding issue. Do not recreate the setup or duplicate GitHub tasks.

## 3. Local CLI MCP (when a working CLI is available)

The installed Snap fails before startup even with a scoped elevated version
check; do not reinstall a working desktop app or assume the Snap metadata proves
the CLI works. Inspect `codex --version` and `codex mcp --help` in a working
terminal before using commands below.

Back up the active config before any change, with owner-only permissions and a
unique filename. The desktop audit inspected `~/.codex/config.toml`; Snap metadata
sets a different `CODEX_HOME`. Confirm which config your actual CLI uses first.
Do not overwrite or print existing credential values.

```bash
codex mcp add linear --url https://mcp.linear.app/mcp
codex mcp login linear
codex mcp list
```

If the server already exists, inspect it and reuse/update only the intended URL.
No obsolete experimental flag is needed by current public documentation. OAuth
completion is an interactive owner action. Configuration without an actual
read/write test is not a verified integration.

`config/linear-mcp.toml` contains the equivalent minimal configuration snippet.
It is a reviewed reference, not a claim that the active global config was changed.

## 4. Native integrations and Cloud

Follow [integration verification](INTEGRATIONS.md), test issue lifecycle and PR
events, then verify the exact Codex Cloud plan/environment and repo/team access.
Cloud tasks must report reading committed AGENTS.md and selected role files;
local presence alone is insufficient. Preserve the manual fallback.

## 5. Checks and new project

```bash
python3 scripts/check.py
python3 scripts/bootstrap_project.py --name my-app --target /path/to/new/my-app
python3 scripts/bootstrap_project.py --name worker-app --target /path/to/new/worker-app --profile worker-only
python3 scripts/bootstrap_project.py --name review-app --target /path/to/new/review-app --roles code-reviewer qa-engineer
```

The default `managed` profile installs Project Manager, Business Analyst, Tech
Lead, Full-stack Developer, Code Reviewer and QA Engineer in that order. Choose
`--profile worker-only` for the same ordered set without Project Manager. Choose
`--roles` to install your own ordered list. Use either `--profile` or `--roles`.
The scaffold records `managed`, `worker-only`, or `custom` in
`.factory/project.json` under `role_profile`.

Bootstrap requires an absent target and existing parent. It creates local files
only. Fill `.factory/project.json` with the actual central/public repo, Linear
Project and environment links, then approve project-specific product, business,
architecture and test documents. The application check fails until product tests
exist. Update an existing pack with its original ordered role list using
`scripts/install_skills.py --target <existing-project> --roles <role-id> ...`.
Managed updates and CI validate the same project profile. A profile-bound pack
requires matching `role_profile` in `.factory/project.json`. An unbound pack can
omit the profile, and any supplied profile must match the installed pack.
A named profile supplied for a legacy pack must match its ordered role list.
Malformed project metadata blocks installation before managed files are written.
Role-set migrations and conflicts require an explicit reviewed change.

Prompt Engineer requires the owner's existing Lyra installation in the executing
environment. The public factory records this dependency but never copies or
downloads its source. Read the actual installed SKILL.md before prompt authoring;
if absent, stop that role and obtain the existing skill through an authorized
private channel. Do not commit it to public repositories. Other roles work
without Lyra. Old packs containing a managed Lyra copy need explicit migration;
use a new target for a clean installation instead of silently deleting files.

Use a reviewed central release or commit for installations. Commit the managed
pack and manifest in the application repository for Cloud portability.

### Verify an installed role pack

From a newly generated application, run the standard validation command or the
read-only pack check on its own.

```bash
python3 scripts/check.py
python3 scripts/select_role.py --verify-pack
```

The Python scaffold checks the entire installed pack before discovering product
tests. The verifier checks the installed registry, ordered roles and profile,
instruction identities and links, and every managed file digest. Both commands
work offline. The standalone command runs only the pack check, so a repository
with custom CI can run it alongside its existing build, tests and publication
checks. For that opt-in path, add the reviewed `scripts/select_role.py` from the
chosen Factory revision to the application in a separate reviewed change.

New installations record a canonical pack digest. The installer records a source
revision when the actual instruction inputs match the corresponding local Git
commit. A source archive without Git history or locally changed inputs leaves the source
revision unknown. A local manifest check establishes integrity, and valid
legacy packs without provenance metadata also report integrity with unverified
provenance.

For approved provenance, an operator prepares a separate JSON record from the
accepted Factory revision and independently reviewed pack digest. Supply the
record from protected release or CI configuration outside the application checkout.
Use its exact `source_revision` and `pack_digest` with integer `schema_version`
set to 1.

```bash
python3 scripts/select_role.py --verify-pack --approved-pack /path/to/approved-pack.json
python3 scripts/check.py --approved-pack /path/to/approved-pack.json
```

The verifier reports approved provenance when both pins match. A missing or
inconsistent supplied pin fails the check. When a pack check fails, restore the
last accepted package and its matching verifier, then rerun the product checks.
Role-pack migrations have their own approval.

## 6. Enable hosted CI and finish pilot

Both existing repositories now have `FACTORY_CI_ENABLED=true`, saved after the
owner requested free-tier Actions. The account shows USD 12 included compute,
zero usage and an organization-wide USD 0 hard budget; no payment method is set.
Both workflows are published and have passed hosted validation. For future
repositories, repeat the allowance and hard-budget checks before enabling CI.
Do not increase budgets or add payment methods.
Run the pilot plan; preserve actual failure and recovery evidence. Request owner
approval only on the concrete reviewed PR/head; merge, read back and reconcile
Linear. Until then the integrated MVP remains incomplete.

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
