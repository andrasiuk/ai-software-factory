# Implementation plan

Owner request: [MASTER TASK](requirements/MASTER_TASK.md). Audit date: 2026-12-10
(Europe/Warsaw). Work branch: `setup/factory-v1`. Status is evidence-based.

Owner amendment on 2026-12-10: both existing repositories and future products
are public, with MIT for original work. This supersedes the original private
repository requirement; the original master task is retained unchanged.
Visibility is applied. Pilot source/PR/CI are verified. Public packages exclude
Lyra source; the existing skill remains a local authoring dependency.

| Phase | Deliverable and exit check | Current state |
| --- | --- | --- |
| 0 Environment audit | Redacted local/account inventory and official sources | Audit recorded; account entitlements partly unknown |
| 1 GitHub infrastructure | Free organization, two public repositories, verified remote access | Free `andrasiuk` and both public repos verified; local origins configured; scoped connector read/write verified; both draft PRs published and main protections read back |
| 2 Linear workspace | ENG, projects, states, labels, views read back | Workspace and ALI team read; both projects/labels created and read back; ENG naming/custom states/views require UI |
| 3 MCP and integrations | Read/create/update/comment test and PR event evidence | Connector read/create/update/comment/child/dependency verified; native GitHub/Cloud still pending |
| 4 Lyra and workforce | 11 canonical prompts, registry, skills, checks | Implemented; 11 skill validations and Lyra hash passed |
| 5 Standards and templates | SDLC, project installer, all ticket/report templates | Implemented; portable scaffold and conflict tests passed |
| 6 Actions and QA | Deterministic local checks; opt-in hosted CI | 33 local tests passed; pilot hosted CI passed 13 tests; central hosted CI passed 33 tests; zero-dollar hard budget retained |
| 7 Pilot | Real Linear → branch → PR → independent review → QA → approved merge | Live flow blocked; local rehearsal passed 13 tests, independent review and all 12 QA criteria; deliberate failure rejected |
| 8 Handover | Exact test results, open criteria, owner actions | Local handover documented; live acceptance explicitly pending |

## Checkpoint discipline

Persist each phase in a separate commit where Git permits it. Run the relevant
checks before advancing. Record independent work while external access is
blocked; resume the blocked phase after access becomes available. Do not equate
a local rehearsal with the required integrated pilot.

## Open external dependencies

Linear tools became callable after the owner restarted the app. Workspace,
team, projects, states and labels were read. Both projects were created on the
existing ALI team; existing Feature/Bug labels were reused. Real pilot `ALI-2`,
Cloud-verification child `ALI-3`, a blocker relation, a description update and
a comment were written and read back. See [receipt](evidence/linear-verification.json).

1. Use the settings UI to finish Engineering/ENG naming, custom workflow/views,
   Free-plan verification and native GitHub integration. These mutations are not
   exposed by the current connector; browser login may require the owner.
2. Verify Cloud repository association, instruction discovery and official
   Linear delegation. Cloud inventory is reachable but its repository list is empty.
3. Exercise native PR/status events safely; current PR/issue links are explicit
   references only. Preserve the fact that local implementation predates ALI-2.
4. After current-head review/QA and live readiness, obtain concrete owner merge
   approval. Both PRs remain draft; ALI-2 is In Progress plus blocked label,
   blocked by ALI-3. No Ready to Merge or Done is claimed.

GitHub publication, hosted CI and main protection are complete. Original local
factory history remains local because it contains the previously bundled Lyra.

## Owner-requested publication hardening — 2026-12-10

Before continuing integration setup, the owner requested an audit of public
content and an English-only rule for new code and engineering prose. See
[publication audit](PUBLICATION_AUDIT.md). Added an offline publication scanner,
Git hooks, CI checks and scaffold rules; removed unnecessary host metadata from
the candidate. Secret Protection and Push protection are enabled in both repos.
These controls reduce risk; no claim of complete confidentiality or merge
approval is made. Historical metadata is not removed by a new commit.

## Authorized history cleanup — 2026-12-10

The owner subsequently authorized removal of historical personal paths and host
metadata. The initial factory task branch was replaced with a clean snapshot,
its file tree preserved, and all advertised branch/PR refs were checked. Full
Git-history scanning passed. Anonymous old-object URLs still return the obsolete
content: GitHub Support cleanup remains required. See [cleanup status](HISTORY_CLEANUP.md).
This privacy follow-up does not establish full MVP acceptance or authorize merge.
