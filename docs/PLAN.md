# Implementation plan

## Current checkpoint

See the [master task](requirements/MASTER_TASK.md) for original acceptance and
read Linear for live issue state. As observed on 2026-12-14, the original
role-selection task ENG-12 and the managed-app, owner work-mode and Run v1
deliveries ENG-30, ENG-38 and ENG-39 are Done. See
[role selection](ROLE_SELECTION.md) and [Run recovery](COORDINATOR.md#recover-an-interrupted-run-offline).
ENG-4 is Backlog for professional role evaluation. ENG-5 remains Blocked for
the native launch route. ENG-6 is Done for its bounded provider-event
investigation. These states were read from Linear on that date.

This Factory checkpoint does not resume paused application work. The original
audit and branch checkpoints below record earlier observations.

## Initial implementation checkpoints

The audit began on 2026-12-10 in `setup/factory-v1`. The ENG-12 local work
began from `5f7663f`. See the [ENG-12 implementation record](implementation/ENG-12.md).

Owner amendment on 2026-12-10: both existing repositories and future products
are public, with MIT for original work. This supersedes the original private
repository requirement; the original master task is retained unchanged.
Visibility is applied. Pilot source/PR/CI are verified. Public packages exclude
Lyra source; the existing skill remains a local authoring dependency.

| Phase | Deliverable and exit check | State at the original checkpoint |
| --- | --- | --- |
| 0 Environment audit | Redacted local/account inventory and official sources | Audit recorded; account entitlements partly unknown |
| 1 GitHub infrastructure | Free organization, two public repositories, verified remote access | Free `andrasiuk` and both public repos verified; local origins configured; scoped connector read/write verified; factory PR 1 merged with owner approval; pilot PR 1 merged at 6c6defd; main protections read back |
| 2 Linear workspace | ENG, projects, states, labels, views read back | Free plan, Engineering/ENG, both projects, labels, all 12 target states and seven shared views verified |
| 3 MCP and integrations | Read/create/update/comment test and PR event evidence | Connector operations and native pilot PR linking verified; direct Cloud instructions/tests and desktop fallback verified; native Codex mentions fail environment discovery |
| 4 Lyra and workforce | 11 canonical prompts, registry, skills, checks | Provisional baselines; ENG-4 In Progress; ten updated pre.4 candidates, explicit technical routing and shared local security baseline; professional evaluation remains incomplete |
| 5 Standards and templates | SDLC, project installer, all ticket/report templates | Implemented; portable scaffold and conflict tests passed |
| 6 Actions and QA | Deterministic local checks; opt-in hosted CI | 48 local tests passed at the publication-hardening checkpoint; pilot hosted CI passed 13 tests; central 48-test hosted validation passed; zero-dollar hard budget retained |
| 7 Pilot | Recorded delivery, live integrations/manual fallback, independent review/QA and approved merge | Manual route selected under the master task; seven-file documentation correction reviewed; 13 tests and AC-1–AC-12 evidence pass; ENG-2 Done after owner-approved merge at 6c6defd; native launch remains ENG-5 |
| 8 Handover | Exact test results, open criteria, owner actions | Manual pilot accepted; professional role acceptance and native launch remain open |

## Checkpoint discipline

Persist each phase in a separate commit where Git permits it. Run the relevant
checks before advancing. Record independent work while external access is
blocked; resume the blocked phase after access becomes available. Do not equate
a local rehearsal with the required integrated pilot.

## External dependencies at the initial checkpoint

Linear configuration, native PR linking and direct Cloud instruction/test access
are verified. Three native Codex mentions failed before launch, including after
the owner's ChatGPT restart. [ENG-5](https://linear.app/aliaksei-andrasiuk/issue/ENG-5/investigate-native-codex-environment-discovery-from-linear) preserves that defect separately.
The master task explicitly permits the tested desktop/local fallback; native
launch failure does not prohibit accepting the bounded pilot through that route.

1. ENG-3 is Done after evidence-based reconciliation against the approved factory
   merge and allowed fallback. ENG-5 retains the native-launch defect.
2. ENG-2 is Done after explicit owner approval of pilot head 2453663 and
   observed merge 6c6defd. Factory documentation PR 2 merged at bdd24f6.
   Those approvals do not cover the current remediation or role candidates.
3. Keep all eleven professional prompts provisional; [ENG-4](https://linear.app/aliaksei-andrasiuk/issue/ENG-4/strengthen-and-evaluate-provisional-professional-role-prompts) is In Progress for Lyra DEEP improvements and behavioral evaluation. No final workforce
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
48 tests. This was the initial infrastructure approval checkpoint; the later
pilot approval and merge are recorded above.

## Review remediation and coordinator candidate

The owner authorized F1–F5 corrections followed by the session coordinator and
Lyra role work. See [remediation](reviews/2026-12-10-remediation.md),
[coordinator](COORDINATOR.md) and [role evaluation](ROLE_EVALUATION.md).
Local corrections and deterministic tests are implemented. Independent
review/QA passed at corrected source05c0aed; fresh hosted runs, full behavioral
role evaluation and a new concrete merge approval remain pending. ENG-6 retains the
controlled PR-event verification; ENG-4 retains behavioral role acceptance.

## Owner pause after pilot initialization

The owner subsequently paused Job Search to discuss the coordinator workflow.
The foundation worker was interrupted; partial local scaffolding was preserved.
No feature worker started. Do not resume application implementation without a
new owner instruction. This pause does not stop publication of the separately
reviewed factory changes, which the owner explicitly requested afterward.

## Routing and local security follow-up

The owner authorized Architect/Full-stack improvement, PM/Tech Lead routing and
baseline local/Docker security assigned to existing roles. Candidate pre.4 uses
the unchanged Lyra DEEP dependency and preserves manual-first authority. No
Security Engineer, paid tooling, automatic dispatch or application implementation
is introduced. See [scope and validation](reviews/2026-12-10-routing-security.md).
PR 3 contains the earlier pre.3 candidate; this follow-up targets the same draft
PR. Older independent approvals do not approve the new instructions. ENG-4 remains
open; Job Search and installed project role packs remain unchanged.

## Approved PR 3 merge and remaining work

The owner explicitly approved merging the existing PR 3. Exact approved head
80b7a262d0d36b5c09fc342f659a6f7fffb55587 merged to main at
a5c1627977d8d93841bf65643d44cdb91e83b762 on 2026-12-10. The merged tree equals
the independently reviewed/published pre.4 tree. Required hosted validation
completed successfully, including its execution guard and offline checks.
See [merge receipt](evidence/role-candidate-merge.json). ENG-4 remains In Progress.
This accepts the candidate implementation, not unfinished behavioral acceptance.

| Remaining work | State and next accountable role |
| --- | --- |
| Role and end-to-end evaluation | ENG-4 open; evaluator runs bounded representative cases and feeds observed failures to Prompt Engineer |
| Effective Linear event behavior | ENG-6 open for final independent acceptance; both approved maintenance merges preserved ENG-11/ENG-6 status and full history through the delayed readback; see maintenance merge receipt |
| Native Linear-to-Codex launch | ENG-5 Blocked; coordinator resumes diagnosis only after a relevant provider/configuration change; verified manual desktop route remains usable |
| Existing pilot protection follow-up | Owner-approved pilot PR 2 merged at 40fc4ae with the managed pre.4 upgrade; reviewed tree equality and 13 post-merge tests pass; see maintenance merge receipt |
| Release and project-pack adoption | Pre-release v1.0.0-pre.4 published at approved a5c1627; selected pilot pack update merged through owner-approved PR 2; controlled adoption and rollback documented in RELEASES.md; Job Search unchanged |

For supervised manual delivery, the core repository, roles, templates, local
checks, GitHub/Linear access and PR workflow exist. Fully autonomous dispatch,
queues, locks and recovery remain future Level 3 scope, not an implemented feature
or a required expansion of the current manual-first MVP. Provider cleanup of old
anonymous objects remains a known deferred limitation under the owner's earlier
decision; see HISTORY_CLEANUP.md. Job Search stays paused. No new application or
full evaluation run was started as part of this merge/status checkpoint.


## Release and maintenance follow-up

The owner authorized the three remaining maintenance items. Pre-release
[v1.0.0-pre.4](https://github.com/andrasiuk/ai-software-factory/releases/tag/v1.0.0-pre.4)
is published at the approved factory merge a5c1627. [Controlled adoption](RELEASES.md)
records immutable source selection, conflict handling and rollback by a new PR.
Pilot [PR 2](https://github.com/andrasiuk/factory-pilot/pull/2), ENG-11, carries the
protection follow-up and upgrades only its five existing roles. Its hosted
validation passed at 64fbfe06f59c530385e47c1e8042e02e1859206b; merge awaits the owner.

Fresh draft-open and ready-for-review observations preserved ENG-11's explicit
state, with native linkage and unchanged history. ENG-6 retains bounded event
acceptance; the pilot PR 2 merge observation remains pending until the owner
approves that concrete merge. Legacy environment
settings remain inaccessible via the official link; ENG-5 stays Blocked with an
unproven current/legacy routing hypothesis. See the [integration receipt](evidence/integration-followup.json).
ENG-4 role evaluation remains open; Job Search remains paused and untouched.


## Owner-approved maintenance merges

On 2026-12-10 the owner approved the concrete unchanged pilot PR 2 and factory
PR 4. They merged to main at `40fc4aedf3c8bdf023ae7fb9683fa5d9493b3cc2` and
`7c0a4557b6e7e9b952c56bedb180079e7771b038`, respectively. Remote main trees equal
the independently reviewed heads. Post-merge checks passed: 13 pilot tests and
61 factory tests, each exit 0. See the [merge and Linear observation receipt](evidence/maintenance-merges.json)
for the separate provider-event observation and explicit reconciliation.
The older pending-merge checkpoints above are superseded by this receipt.
ENG-4 behavioral evaluation and ENG-5 native launch remain separate open work;
Job Search remains paused. This receipt is local repository evidence until
included in a later reviewed documentation publication.

Merge-event observation completed at 12:17:11Z with unchanged Linear states and
histories. Only afterward, at 12:17:47.111Z, the coordinator explicitly moved
ENG-11 to Done. ENG-6 remains In Progress for final independent acceptance.

## ENG-12 local role selection checkpoint

Pre.5 adds conversation-local role selection, registry aliases/default/scope,
selected-file validation and an owner-only source-derived AI Systems Architect.
At the initial local checkpoint, the operational prompts/skills, shared contract
and application packs were unchanged. There was no release or remote state
transition at that checkpoint. The implementation record preserves local
readiness and claim evidence from Linear Analysis. The original source and
translation remain private.

Subsequent owner-requested runtime validation found a working application-bundled
CLI behind the PATH-selected Snap launcher. Fresh desktop role selection,
multi-turn retention, explicit switches, independent-chat isolation and actual
local app-server compaction now have observed evidence. Temporary pinned-pack
model probes also refuse absent PM, changed pins and disabled QA. See
[behavioral validation](implementation/ENG-12-behavioral-validation.md) and its
independent QA report. This superseded the earlier not-run checkpoint. The
result later merged in [Factory PR 5](https://github.com/andrasiuk/ai-software-factory/pull/5),
and ENG-12 was read back as Done on 2026-12-14.
