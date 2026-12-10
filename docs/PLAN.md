# Implementation plan

Owner request: [MASTER TASK](requirements/MASTER_TASK.md). Audit date: 2026-12-10
(Europe/Warsaw). Initial branch: `setup/factory-v1`; current follow-up branch:
`codex/role-maturity-and-pilot-acceptance`. Status is evidence-based.

Owner amendment on 2026-12-10: both existing repositories and future products
are public, with MIT for original work. This supersedes the original private
repository requirement; the original master task is retained unchanged.
Visibility is applied. Pilot source/PR/CI are verified. Public packages exclude
Lyra source; the existing skill remains a local authoring dependency.

| Phase | Deliverable and exit check | Current state |
| --- | --- | --- |
| 0 Environment audit | Redacted local/account inventory and official sources | Audit recorded; account entitlements partly unknown |
| 1 GitHub infrastructure | Free organization, two public repositories, verified remote access | Free `andrasiuk` and both public repos verified; local origins configured; scoped connector read/write verified; factory PR 1 merged with owner approval; pilot PR unmerged; main protections read back |
| 2 Linear workspace | ENG, projects, states, labels, views read back | Free plan, Engineering/ENG, both projects, labels, all 12 target states and seven shared views verified |
| 3 MCP and integrations | Read/create/update/comment test and PR event evidence | Connector operations and native pilot PR linking verified; direct Cloud instructions/tests and desktop fallback verified; native Codex mentions fail environment discovery |
| 4 Lyra and workforce | 11 canonical prompts, registry, skills, checks | Provisional baselines; structural checks passed, professional depth/evaluation incomplete; ENG-4 remains Backlog |
| 5 Standards and templates | SDLC, project installer, all ticket/report templates | Implemented; portable scaffold and conflict tests passed |
| 6 Actions and QA | Deterministic local checks; opt-in hosted CI | 48 local tests passed at the publication-hardening checkpoint; pilot hosted CI passed 13 tests; central 48-test hosted validation passed; zero-dollar hard budget retained |
| 7 Pilot | Recorded delivery, live integrations/manual fallback, independent review/QA and approved merge | Manual route selected under the master task; seven-file documentation correction reviewed; 13 tests and AC-1–AC-12 evidence pass; ENG-2 Ready to Merge, owner merge gate remains |
| 8 Handover | Exact test results, open criteria, owner actions | Local handover documented; live acceptance explicitly pending |

## Checkpoint discipline

Persist each phase in a separate commit where Git permits it. Run the relevant
checks before advancing. Record independent work while external access is
blocked; resume the blocked phase after access becomes available. Do not equate
a local rehearsal with the required integrated pilot.

## Open external dependencies

Linear configuration, native PR linking and direct Cloud instruction/test access
are verified. Three native Codex mentions failed before launch, including after
the owner's ChatGPT restart. [ENG-5](https://linear.app/aliaksei-andrasiuk/issue/ENG-5/investigate-native-codex-environment-discovery-from-linear) preserves that defect separately.
The master task explicitly permits the tested desktop/local fallback; native
launch failure does not prohibit accepting the bounded pilot through that route.

1. ENG-3 is Done after evidence-based reconciliation against the approved factory
   merge and allowed fallback. ENG-5 retains the native-launch defect.
2. ENG-2 is Ready to Merge at public head 2453663; current independent review/QA
   and hosted CI passed. Request approval for that concrete PR/head. The factory merge
   approval applies only to factory PR 1, not the pilot or a follow-up PR.
3. Keep all eleven professional prompts provisional; [ENG-4](https://linear.app/aliaksei-andrasiuk/issue/ENG-4/strengthen-and-evaluate-provisional-professional-role-prompts) remains
   open for Lyra DEEP improvements and behavioral evaluation. No final workforce
   or complete MVP acceptance follows from merging the infrastructure or pilot.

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
content: Provider cleanup remains unresolved; the owner declined a Support request. See [cleanup status](HISTORY_CLEANUP.md).
This privacy follow-up does not establish full MVP acceptance or authorize merge.

## Approved infrastructure merge

The owner approved factory PR 1 at `a5079ce5a45b82b0227ff69e2f96f93cc5f24abe`.
Observed merge to main: `f524c5ba2bfe1073277766228931a79367a44b9b`, with the same
reviewed tree `691486da91e95b3c5371ed1389c04bfa190d373a`. Hosted validation passed
48 tests. Pilot PR 1 remains unmerged; no approval is inferred for it.
