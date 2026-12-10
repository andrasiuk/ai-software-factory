# Setup audit

Observed 2026-12-10, Europe/Warsaw. Published inventory is minimized. Personal paths and unnecessary host settings
were removed in the privacy follow-up. This is a point-in-time audit, not a live dashboard.

## Verified

| Item | Evidence |
| --- | --- |
| OS | `/etc/os-release`: Linux |
| Working directory | `$FACTORY_ROOT` |
| Initial repository | `git status` initially: not a Git repository; no application files |
| Git | `git --version`: 2.53.0 |
| Runtime | Python 3.14.4 used for checks; Python 3.11+ required |
| GitHub connector identity | `aliaksei-andrasiuk` |
| GitHub organization | Owner created `andrasiuk`; authenticated browser verified organization and GitHub Free at USD 0/month |
| Private repositories | Browser created and read back `andrasiuk/ai-software-factory` and `andrasiuk/factory-pilot`; both Private, empty, Issues disabled |
| Connector scope | Organization installation 191164251, selected two repos, read/push/admin visibility read back; pilot writes succeeded |
| Lyra | `~/.codex/skills/lyra/SKILL.md`, name `lyra`, title LYRA 2.0; DEEP and full 6-D methodology read |
| Lyra support material | `agents/openai.yaml`; no other references/scripts in installed skill |
| Tool inventory | Shell/files, web, GitHub connector, plugin discovery and in-app browser; no Linear tool exposed |
| Browser GitHub | Initially required sign-in; owner subsequently authenticated and created `andrasiuk`; repository administration now works |
| Organization budgets | Actions, Codespaces, Packages and Git LFS each USD 0 budget / USD 0 spent, Usage blocked; Actions edit form confirms organization-wide scope and Stop usage checked |
| Included usage | Billing overview: USD 0 used / USD 12 included compute; 0 GB used / 0.5 GB included storage; no usage found |
| Payment/alerts | Budget form reports no payment method; included-usage alerts On; no payment or budget setting changed |
| Actions settings | Both repos allow Actions with read-only default tokens; `FACTORY_CI_ENABLED=true` created and read back in each repo |

## Configured

- Initialized this empty directory as a local Git repository on `setup/factory-v1`.
- Codex Connector installed with owner consent in andrasiuk, scoped to exactly the two repos; pilot read/write verified.
- Both local `origin` remotes point to the matching private repositories under `https://github.com/andrasiuk/`; no commits published yet.
- GitHub Issues disabled on both repositories; no billing settings changed.
- Owner explicitly authorized Actions within the free allowance. Enabled both
  repository CI variables after verifying the existing zero-dollar hard budget.
- Existing Lyra and architect skills reused without modifying their source.

## Not configured

- Central clean-snapshot publication remains; pilot branch/PR publication completed.
- Central hosted CI remains; pilot run 48490502081 passed 13 tests.
- No Linear server in the inspected local MCP configuration.
- No verified Codex Cloud environment or Linear/GitHub native integration.

## Unavailable

- `gh` is not installed; `gh auth status` cannot be run.
- Snap `codex --version`, `codex mcp --help`, `codex login status` fail before CLI
  startup. Sandbox error: Snap runtime directories unavailable. A scoped elevated
  version check also failed with snap-confine capability error. No reinstallation
  or global configuration changes attempted.
- GitHub connector has no organization/repository creation operation.
- Shell manual download failed DNS resolution; official documentation was read
  with the web tool instead.

## Requires user action

- Owner reports **Linear workspace created and connection ready**. Subsequent
  tool discovery still exposes no Linear tool; directory reports `installed:false`.
  This discrepancy is not proof that the owner's workspace does not exist.
  Reattach Linear to this chat/new session; the workspace URL is already known.
- GitHub authorization is resolved; installation and pilot publication were read back.
- Continue Linear/Cloud authorization and live integration acceptance; pilot hosted CI is verified.
- Supply a working Codex CLI session or continue in this desktop session; the
  desktop agent working does not establish that the Snap CLI or cloud works.

## Follow-up observation

The owner supplied `https://linear.app/aliaksei-andrasiuk/`. Opening that exact
workspace in the in-app browser showed **Log in to Linear**. Therefore the
workspace URL is known, but neither a live MCP tool nor an authenticated browser
session was available for reading or changing its configuration. The workspace
itself was not declared missing and no duplicate was created.

After the owner reported organization creation, the authenticated browser showed
`andrasiuk`. Both requested private repositories were created there, with no
README/license initialization; their empty setup pages and Private badges were
read back. Issues checkboxes were disabled and read back as unchecked. Local
origins were saved; this does not establish authenticated Git push access. No
credential helper was configured in the inspected local Git environment.

The connector installation form was prepared with **Only select repositories**
and exactly `andrasiuk/ai-software-factory` and `andrasiuk/factory-pilot`. It
requests read access to checks/statuses/metadata; read/write access to actions,
code, issues, PRs and workflows; and account email read access. The owner was
asked for action-time confirmation before granting this access.

## Public documentation checked

Later owner amendment: both repositories were changed to Public and their
settings read back as "currently public". MIT was selected for original work.
A read-only scan of all reachable Git blobs examined 139 central and 32 pilot
objects for private-key headers, common GitHub/OpenAI/AWS key formats and
credential-bearing HTTP URLs, with no matches. This limited pattern scan is not
a guarantee that every sensitive value was detected. Remote repositories remain
empty; publication of the bundled Lyra snapshot awaits licensing confirmation.

- [Linear pricing](https://linear.app/pricing): Free 2 teams/250 issues, MCP and
  integrations included; cloud coding and some automations are usage-based.
- [Linear MCP](https://linear.app/docs/mcp): official Streamable HTTP endpoint
  `https://mcp.linear.app/mcp`, OAuth, team scoping/read-only options.
- [GitHub plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans):
  private Free repositories have limited features; private branch protection is
  not assumed. Current page lists included compute allowance, not a fixed timeless minute quota.
- [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions):
  private hosted runs consume shared allowance; overage can be charged.
- [Codex in Linear](https://linear.app/integrations/codex): plan-dependent cloud
  integration, GitHub environment and separate app installation required.
- [Codex MCP](https://developers.openai.com/codex/mcp),
  [Skills](https://developers.openai.com/codex/skills),
  [Linear GitHub integration](https://linear.app/docs/github).

Public documentation proves product support, not this account's authorization.

## Scoped connection and hosted follow-up

Owner approved installing Codex Connector. Installation 191164251 is observed
in organization settings and connector tools with Only select repositories and
exactly the factory and pilot. Pilot PR 1 is open/draft/unmerged. Hosted run
48490502081 completed success; its validate step ran 13 passing tests on the
synthetic PR merge revision. Source and published trees match. See the
[pilot evidence](pilot/evidence/github-publication.json).

Lyra origin was supplied by the owner; upstream GitHub metadata has no license.
Public distribution now excludes its text and historical Git objects. The
original host skill and ignored local copy both retain the recorded SHA-256.

## Published GitHub checkpoint and protection — 2026-12-10

Factory draft PR 1 is published; source cf7ed3c maps to remote b0bf50a with an
identical tree. Hosted run 48492062871 / job 148965100933 passed 33 tests.
Pilot draft PR 1 and successful hosted run are recorded separately.
Both main branches now have classic protection rules, saved and read back:
PR required; GitHub Actions `validate` required; branch up to date; conversation
resolution; enforcement for admins; force pushes/deletion disabled. No bypass
actors. Approval count 0 avoids pretending shared-account agents are separate
GitHub reviewers. Owner merge approval remains procedural. No merges occurred.
Linear plugin inspection still returned `not_installed`; its workspace was not
modified, and no new workspace or fictional issue was created.

## Linear connection visible, tools absent — follow-up on 2026-12-10

The owner installed Linear and explicitly tagged `linear@openai-curated-remote`.
Fresh plugin permission inspection returns `found`, Primary connection scopes
`read` and `write`; catalog inspection returns `installed: true`. This supersedes
the earlier `not_installed` observation. The actual callable-tool inventory still
contains no Linear workspace/team/issue functions after the tag. Therefore no
workspace read, team/project mutation, issue creation or MCP E2E is verified.
Browser fallback showed the Linear login screen. Reinstallation is not requested;
a fresh project chat is the next diagnostic step, with no guaranteed outcome.

Independent Cloud inventory check succeeded. It returned the same default saved
configuration twice (`asenvcfg_base`), ready/runnable, with an empty repositories
list and no next cursor. Treat that as one configuration, not two environments.
The account usage tool allows ordinary use; no credits were purchased and no
Cloud task was launched. These reads do not verify repository association,
AGENTS.md/skill discovery or Linear-driven delegation. No billing settings changed.

## Linear tools operational after restart — 2026-12-10

The owner restarted the app. Linear workspace read now succeeded, followed by
team/project/status/label inventory. Existing ALI team and onboarding ALI-1 were
preserved. Created/read both projects, four additional labels, real ALI-2 and
Cloud child ALI-3, updated ALI-2 description, posted/read the authorized check
comment and verified blocks/blockedBy. Native GitHub event behavior is not yet
verified; explicit PR/issue references were saved and read back. No merge/Done.
Receipt: `docs/evidence/linear-verification.json`. The earlier missing-tool
observations remain historical. Team/status/view mutations are absent from this
connector and still require settings UI; plan and Cloud task remain unverified.
