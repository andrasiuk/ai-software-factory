# Implementation plan

## Current checkpoint

2026-12-10: ENG-17 is the current factory task on
`codex/eng-17-prompt-template-efficiency`, based on integration branch
`codex/token-context-efficiency-dev` at
`07224d98295ccefd0d6e33d496c1805af8be91cb`. ENG-16 is Done after PR 9 merged
at that head. ENG-12 remains merged to main at
`c59fe84dc327971b22138014cb7877b9823bffd4`; dev integration is not a main release
or application upgrade. ENG-4 stays open and Job Search remains paused.

The live [ENG-17 ticket](https://linear.app/aliaksei-andrasiuk/issue/ENG-17/optimize-duplicated-instructions-with-lyra-deep-and-prepare-controlled)
is canonical scope and acceptance. Independent Tech Lead readiness accepts ADR
0001 and ENG-12 reuse conditional on ENG-16 integration. AI Systems Architect
1.0.0, implementation chat 5, verified that integration, current head, Ready for
Development and no assignee/delegate/conflicting claim. The advisory claim and
In Progress were written sequentially and read back at 15:46 UTC. Parent
coordinator owns publication, independent current-head Review/QA and the
owner-authorized dev-only merge. No main merge, application/settings change,
paid service, model run or further worker launch is authorized here.

### ENG-17 implementation and author validation

The [assessment and criterion evidence](implementation/ENG-17.md) records actual
Lyra DEEP use and unchanged source provenance. Shared contract 1.1.0 and PM 1.2.0
remain byte-for-byte unchanged after the bounded deduplication assessment:
installed packs still need their portable rules and role-specific responsibilities.
All other role prompts, wrappers and registry metadata remain unchanged.

The existing project AGENTS template gains task-selected context, freshness and
local advisory profile guidance. Generated apps need no factory-only runbook.
Installer/bootstrap/resolver code and managed file sets remain unchanged.
Project-owned policy adoption is separate from same-role managed updates, with
explicit conflict resolution, reviewed rollback and pin recovery. No existing
application was touched. Factory metadata remains 1.0.0-pre.5; exact commits
identify integration candidates, not a main release or professional acceptance.

`python3 scripts/check.py` passed all 101 offline tests on Python 3.14.4, exit 0,
including the five new scaffold/update/refusal/pin regressions. Targeted
`python3 -m unittest discover -s tests -p test_installation.py -v` and
`python3 -m unittest discover -s tests -p test_role_selection.py -v` passed
19 and 23 tests respectively, exit 0. `git diff --check` passed, exit 0.
Inline Python assertions, exit 0, compared all role/contract/wrapper, registry
and helper bytes to the base; verified the unchanged installed Lyra hash and
metadata except the application pointer; preserved prior plan history; and
confirmed the exact ten-file scope. Live ENG-4 remains In Progress.

Final staged/tree/history publication scans and commit/tree are reported in the
handoff receipt. These are author checks, not independent Review/QA or model-output
evaluations. Independent acceptance remains pending at handoff; the coordinator
must obtain it for the submitted head before the dev merge. Claim release requires
a Linear readback; this chat remains available for fixes. No remote publication
or merge is performed by this worker.

## Historical checkpoints

Everything below preserves dated evidence and earlier plans, including former
"current" branches and pending gates. Use the checkpoint above for current work;
historical status is not live Linear state or authority for a new action.

### ENG-16 checkpoint (historical)

2026-12-10: ENG-16 is the current factory task on
`codex/eng-16-execution-profiles`, based on integration branch
`codex/token-context-efficiency-dev` at `9e867e0057d15f920c0af8ac6e3b22216cce5fd7`.
ENG-15 is Done after PR 8 merged into that branch at the same commit. ENG-12
remains merged to main at `c59fe84dc327971b22138014cb7877b9823bffd4`; integration
into dev is not a main release or an application-pack upgrade. Job Search and
the complex ENG-4 UI/API/persistence evaluation remain paused.

The live [ENG-16 ticket](https://linear.app/aliaksei-andrasiuk/issue/ENG-16/add-advisory-fast-standard-deep-execution-profiles-and-evaluation)
is the canonical scope and acceptance source. Independent readiness by Tech Lead
1.2.0, worker `efficiency_readiness`, accepts ADR 0001 and ENG-12 reuse conditional
on ENG-15 integration. AI Systems Architect 1.0.0, implementation chat 4, verified
Ready for Development, ENG-15 Done, PR 8 merged, the live dev head and no assignee,
delegate or conflicting claim. The advisory claim and In Progress were written
sequentially and read back at 15:34 UTC. Parent coordinator owns publication,
independent current-head Review/QA and the authorized dev merge; no main merge,
application/settings change, model run or further worker launch is authorized.

#### ENG-16 implementation and author validation

Only the six ticket-listed files change: coordinator, operating, role-evaluation
and plan documentation, plus handoff and role-evaluation report templates.
Profiles are advisory task-effort proposals with diagnosed escalation. Required
quality/authority gates, role pins and helper behavior remain intact. The optional
report object separates requested and observed settings, permits unknowns and
reuses ENG-13 accounting. Old report fields/types remain unchanged. No model
router, new parser, account/config edit or savings claim is introduced.

The existing Lyra DEEP 6-D workflow and DEBUG checks were applied to the guidance
and template edits. The locally read source hash matches `agents/lyra-source.json`;
the installation remains unchanged and unbundled. Checks cover intent, clarity,
completeness, feasibility, consistency, relevance, reliability, model compatibility,
usability and complexity. Current official product-specific references were read
using the openai-docs workflow on 2026-12-10 and are linked in
[manual selection](OPERATING_GUIDE.md#manual-model-and-effort-selection).
Documented controls do not establish this session's effective model/effort/version,
which remain unknown; no current settings were changed or inferred from tool options.

The following are author semantic walkthroughs, not model-output tests or
independent acceptance:

| Scenario | Inspected route and evidence |
| --- | --- |
| Mechanical | A ready link correction following an existing pattern proposes FAST; deterministic link checks and all required Review/QA/security/owner gates still apply. Unexpected cross-file behavior triggers diagnosis (AC-1, AC-2) |
| Normal engineering | An accepted coordinator/pack change proposes STANDARD; current role pins, refusal cases and relevant tests remain required. Profile alone chooses no model or role (AC-1, AC-2) |
| Technical uncertainty | A reproducible persistence invariant failure with working tools proposes DEEP after diagnosis. A changed access boundary reopens design/readiness; no implementation proceeds through missing approval. Effort comparison precedes a separate model comparison (AC-1, AC-2) |
| Failed infrastructure | Denied connector access stops the dependent action for authorized resolution; transient reads retain the existing retry bound. No model escalation, paid tier or worker dispatch repairs access; failed attempts remain in usage coverage (AC-1, SEC-1) |
| Unknown/mismatched settings | Requested effort/model may be populated while observed values remain null. A conflicting legacy summary prevents comparison; actual settings are never inferred from FAST/STANDARD/DEEP (AC-3, AC-4) |

`python3 scripts/check.py` passed all 96 offline tests, exit 0, on local Python
3.14.4. This covers existing gate/coordinator/role/pack/usage regressions and
relative Markdown file links (AC-2, AC-4, AC-5, SEC-1); it is not a new behavioral
evaluation. Inline Python JSON assertions, exit 0, parsed the report template,
removed only `execution_profile` and compared it with the base JSON: all legacy
fields/values/types match. Null observations and a synthetic requested/observed
effort mismatch survive independently; defaults remain not-run/null (AC-3, AC-4).
The same check verified the exact six-file scope and preservation of historical
plan content, apart from the former ENG-15 heading level. `git diff --check`
passed, exit 0. No wording tests or model benchmark were added.

Exact staged/tree/history publication scans and final commit/tree are reported at
handoff. Independent Review/QA must assess the submitted head before the parent
merges it. Claim release requires a Linear readback at handoff; this chat remains
available for fixes. No remote publication or merge is performed by this worker.

### ENG-15 checkpoint (historical)

2026-12-10: ENG-15 is the current factory task on
`codex/eng-15-compact-handoffs`, based on integration branch
`codex/token-context-efficiency-dev` at `97c2b8d3f2d81baa244a6647f6b388a104e326ce`.
ENG-14 is Done after PR 7 merged to that integration branch. ENG-12 remains
merged to main at `c59fe84dc327971b22138014cb7877b9823bffd4`; integration into dev
is not a main release or an application-pack upgrade. Job Search remains paused.

The live [ENG-15 ticket](https://linear.app/aliaksei-andrasiuk/issue/ENG-15/make-handoffs-and-tool-result-guidance-compact-and-reproducible)
is the canonical scope and acceptance source. Independent readiness by Tech Lead
1.2.0, worker `efficiency_readiness`, accepts the bounded design using ADR 0001 and
ENG-12, conditional on ENG-14 integration. Before claiming, AI Systems Architect
1.0.0, implementation chat 3, verified Ready for Development, ENG-14 Done, the
merged base and no assignee/conflicting claim. The advisory claim and In Progress
were written sequentially and read back at 15:21 UTC. The parent coordinator owns
publication, independent Review/QA and the authorized dev merge. No main merge or
further worker launch is authorized for this implementation chat.

#### ENG-15 implementation and validation

Only the coordinator/operating guidance, handoff/technical-task templates and this
plan change. The packet preserves shared-contract report fields and references
canonical criteria and versioned sources. Recovery refreshes changed requirements,
head or claims; missing mandatory sources stop dependent work. Tool guidance uses
targeted reads, explicit fields/pages, visible failures and private diagnostics;
only independent read-only calls may be batched. The helper, retry limits,
manual-first gates, role pins and installed application packs remain unchanged.

The author applied the existing Lyra DEEP 6-D workflow and DEBUG checks to the
instruction/template edits. The locally read source hash matches
`agents/lyra-source.json`; the installation remains unchanged and unbundled.
Editorial validation checks intent, clarity, completeness, feasibility,
consistency, relevance, reliability, model compatibility, usability and complexity.
No new framework, role-body change, model benchmark or measured savings is claimed.

Author semantic validation, separate from independent acceptance and model runs:

| Scenario | Inspected outcome and limits |
| --- | --- |
| Normal handoff recovery | The frozen ENG-15 start example in `docs/COORDINATOR.md` resolves authority, criteria, role sources and affected files from the exact base plus the live ticket. Every mandatory shared report field is present; pending checks stay pending and an active implementation claim prevents competing edits (AC-1, AC-3) |
| Stale/missing context | Changed requirements/head/claim require fresh reads and invalidate affected readiness/quality/permission evidence. Missing required sources or uncertain retained role stop dependent work; historical checks cannot pass a new head (AC-2) |
| Bounded tool output | Targeted path/range and field/page examples distinguish excerpts from complete evidence. The synthetic failed-check summary retains failure and not-run coverage. Unknown writes require readback before retries; no public private paths or raw diagnostics (AC-3, SEC-1) |
| Manual and pinned context | Coordinator remains non-dispatching; claim, readiness, independent Review/QA and merge gates persist. Application example uses only target-local registry/manifest, contract, prompt and skill paths (AC-4) |

`python3 scripts/check.py` passed all 96 offline tests, exit 0, on local Python
3.14.4, including existing coordinator/gate/role/installation refusals and local
Markdown file-link checks (AC-5). The normal example's 20 repository sources were
resolved at the recorded base; the relevant live ticket/dependency/claim reads
were complete. Prior plan records were compared with the base and preserved;
only the former ENG-14 heading nesting changed. No artificial wording tests were
added. These are author checks on the ENG-15 working tree, not independent review.

Exact publication scans and final commit/tree are reported at implementation
handoff. Independent Review/QA must assess that submitted head before the parent
merges it. Claim release requires a Linear readback at handoff; this chat remains
available for fixes. No remote publication or merge is performed by this worker.

### ENG-14 checkpoint (historical)

2026-12-10: ENG-14 is the current factory task on
`codex/eng-14-progressive-context`, based on integration branch
`codex/token-context-efficiency-dev` at `841a9ef41f3522e543bdee1c81debebc7c1f7cc0`.
ENG-12 is merged to main at `c59fe84dc327971b22138014cb7877b9823bffd4` (PR 5).
ENG-13 is Done after PR 6 merged to the integration branch at `841a9ef`, with
independent Review/QA recorded in Linear. Integration into dev is not a main
release or an application-pack upgrade. Job Search remains paused.

The live ENG-14 ticket contains the accepted scope and independent readiness
decision by Tech Lead 1.2.0, worker `efficiency_readiness`. The implementation
worker verified Ready for Development, ENG-13 Done, the merged base and no
assignee/conflicting claim. AI Systems Architect 1.0.0, implementation chat 2,
recorded an advisory claim at 15:10 UTC; claim and In Progress were read back.
The coordinator owns publication, independent Code Review/QA and the authorized
merge to dev. No main merge is authorized by this task.

#### ENG-14 implementation and authoring

The change is limited to root instructions, this checkpoint, the documentation
index and role-selection guidance. It reuses ENG-12's checkpoint and ADR 0001:
always-required authority/role/task identity; task-selected criteria, head,
decisions and checks; on-demand history and unrelated references. Cached reads
do not replace changed/missing-context refresh or live gate evidence. Canonical
role bodies, resolver, registry, templates and installed packs are unchanged;
application-template adoption belongs to ENG-17.

The author read the existing Lyra installation and support metadata and applied
DEEP's full 6-D workflow and DEBUG checks to the prompt-like edits. The source
SHA-256 matches `agents/lyra-source.json`; the installation remains unchanged
and unbundled. Editorial checks covered intent, clarity, completeness, feasibility,
consistency, context relevance, reliability, model compatibility, usability and
unnecessary complexity. The approved ticket/readiness supplied the scope; no new
owner decision or separate context framework was needed.

Author semantic inspection, not model-output testing or independent acceptance:

| Scenario | Required route and inspected outcome |
| --- | --- |
| Small documentation correction | Shared authority/role base, current ticket/criteria, head, affected section and required checks; archive reads only if a conflict or missing decision makes them relevant (AC-1, SEC-1) |
| Standard ready implementation | Same base plus accepted design, affected interfaces/tests and live dependency/claim checks; adjacent sources load when the change crosses their boundary (AC-1, SEC-1) |
| Complex context/security change | Same base plus relevant ADRs, trust boundaries, dependency evidence and negative checks; security/cost/merge gates remain mandatory regardless of size (AC-1, SEC-1) |
| Follow-up or incomplete recovery | Reuse unchanged available context; refresh missing sources and pins; uncertain selection blocks dependent work, changed pins retain refusal, incidental mentions never switch roles (AC-2, AC-3) |

The [ENG-12 behavioral record](implementation/ENG-12-behavioral-validation.md)
remains evidence for its recorded source/tree, models and tested desktop/app-server
cases only, including real compaction and temporary pinned-pack refusals. It is
not a runtime evaluation of ENG-14. No new model run, token-savings measurement
or broad behavioral guarantee is claimed. Historical evidence below is preserved
and superseded only by explicit later observations (AC-4).

`python3 scripts/check.py` passed 96 offline tests, exit 0, including the existing
role-selection and installation regressions (AC-5). Historical plan content was
also compared with the base: only heading levels changed. No executable behavior
changed, so no artificial wording tests were added. Publication scan results and
the exact commit/tree are reported at handoff. Independent Review/QA must evaluate
that head before merge. The advisory claim is released to the coordinator at
implementation handoff; this chat remains available for fixes.

Owner request: [MASTER TASK](requirements/MASTER_TASK.md). Audit date: 2026-12-10
(Europe/Warsaw). Initial branch: `setup/factory-v1`; current follow-up branch:
`codex/factory-handover-checkpoint` after the approved PR 3 merge. Status is evidence-based.

Current local work is ENG-13 on `codex/eng-13-offline-usage`, based on
`codex/token-context-efficiency-dev` at `c59fe84dc327971b22138014cb7877b9823bffd4`.
The [offline usage contract](ROLE_EVALUATION.md#offline-usage-measurement-eng-13)
defines supported input, accounting limits and evaluation fixtures. Existing
ENG-12 behavior and pinned role packs remain unchanged. The older branch
checkpoints below are historical. No application work resumes.

### ENG-13 implementation checkpoint

Tech Lead 1.2.0, worker `efficiency_readiness`, accepted the bounded design and
privacy addendum on 2026-12-10. The owner selected AI Systems Architect 1.0.0 for
this factory-only AI-system change; reuse ADR 0001 and ENG-12 rather than changing
role prompts or application packs. The coordinator verified the complete live
ticket and Ready for Development in the UI after stale connector reads.
No blocking dependencies, assignee or conflicting claim were observed.
The implementation worker recorded its advisory claim at 14:50 UTC; claim and
In Progress state were read back successfully.

SEC-1 applies to the private-file-to-public-summary boundary: bounded regular-file
reads, strict types, fixed output fields and generic failures. Synthetic tests
cover secret-like values, private paths, transcript text, arbitrary metadata,
invalid numbers/structures, resource limits and unavailable files. Raw logs and
diagnostics stay outside the checkout. Authentication, browser APIs, containers,
production exposure and paid dependencies are N/A because no such boundary changes.

The implementation adds one standard-library CLI, synthetic tests and additive
evaluation documentation/template fields. Baseline checks passed 82 tests.
The initial implementation passed 94 tests (exit 0), including 12 synthetic usage
tests. Independent review then reproduced two compatibility blockers: native
`token_usage_record` was ignored and the installed Guardian subagent source was
misclassified. The implementation claim resumed at 15:01 UTC after live state and
claim checks. The correction adds those exact adapters and synthetic regressions,
including native/raw mirror deduplication with differing metadata coverage.
Both review fixtures were synthetic; no private logs entered the checkout.
The implementation suite and publication scans are recorded at handoff for the
exact submitted commit; independent Review/QA and publication belong to the coordinator. No
model evaluation, savings measurement, release to main or application upgrade
is claimed. The claim is released to the coordinator at implementation handoff;
the same implementation chat remains available for fixes.

Owner amendment on 2026-12-10: both existing repositories and future products
are public, with MIT for original work. This supersedes the original private
repository requirement; the original master task is retained unchanged.
Visibility is applied. Pilot source/PR/CI are verified. Public packages exclude
Lyra source; the existing skill remains a local authoring dependency.

| Phase | Deliverable and exit check | Current state |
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

### Checkpoint discipline

Persist each phase in a separate commit where Git permits it. Run the relevant
checks before advancing. Record independent work while external access is
blocked; resume the blocked phase after access becomes available. Do not equate
a local rehearsal with the required integrated pilot.

### Open external dependencies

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

### Owner-requested publication hardening — 2026-12-10

Before continuing integration setup, the owner requested an audit of public
content and an English-only rule for new code and engineering prose. See
[publication audit](PUBLICATION_AUDIT.md). Added an offline publication scanner,
Git hooks, CI checks and scaffold rules; removed unnecessary host metadata from
the candidate. Secret Protection and Push protection are enabled in both repos.
These controls reduce risk; no claim of complete confidentiality or merge
approval is made. Historical metadata is not removed by a new commit.

### Authorized history cleanup — 2026-12-10

The owner subsequently authorized removal of historical personal paths and host
metadata. The initial factory task branch was replaced with a clean snapshot,
its file tree preserved, and all advertised branch/PR refs were checked. Full
Git-history scanning passed. Anonymous old-object URLs still return the obsolete
content: Provider cleanup remains unresolved; the owner declined a Support request. See [cleanup status](HISTORY_CLEANUP.md).
This privacy follow-up does not establish full MVP acceptance or authorize merge.

### Approved infrastructure merge

The owner approved factory PR 1 at `a5079ce5a45b82b0227ff69e2f96f93cc5f24abe`.
Observed merge to main: `f524c5ba2bfe1073277766228931a79367a44b9b`, with the same
reviewed tree `691486da91e95b3c5371ed1389c04bfa190d373a`. Hosted validation passed
48 tests. This was the initial infrastructure approval checkpoint; the later
pilot approval and merge are recorded above.

### Review remediation and coordinator candidate

The owner authorized F1–F5 corrections followed by the session coordinator and
Lyra role work. See [remediation](reviews/2026-12-10-remediation.md),
[coordinator](COORDINATOR.md) and [role evaluation](ROLE_EVALUATION.md).
Local corrections and deterministic tests are implemented. Independent
review/QA passed at corrected source05c0aed; fresh hosted runs, full behavioral
role evaluation and a new concrete merge approval remain pending. ENG-6 retains the
controlled PR-event verification; ENG-4 retains behavioral role acceptance.

### Owner pause after pilot initialization

The owner subsequently paused Job Search to discuss the coordinator workflow.
The foundation worker was interrupted; partial local scaffolding was preserved.
No feature worker started. Do not resume application implementation without a
new owner instruction. This pause does not stop publication of the separately
reviewed factory changes, which the owner explicitly requested afterward.

### Routing and local security follow-up

The owner authorized Architect/Full-stack improvement, PM/Tech Lead routing and
baseline local/Docker security assigned to existing roles. Candidate pre.4 uses
the unchanged Lyra DEEP dependency and preserves manual-first authority. No
Security Engineer, paid tooling, automatic dispatch or application implementation
is introduced. See [scope and validation](reviews/2026-12-10-routing-security.md).
PR 3 contains the earlier pre.3 candidate; this follow-up targets the same draft
PR. Older independent approvals do not approve the new instructions. ENG-4 remains
open; Job Search and installed project role packs remain unchanged.

### Approved PR 3 merge and remaining work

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


### Release and maintenance follow-up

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


### Owner-approved maintenance merges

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

### ENG-12 local role selection

Pre.5 adds conversation-local role selection, registry aliases/default/scope,
selected-file validation and an owner-only source-derived AI Systems Architect.
Existing operational prompts/skills, shared contract and application packs remain
unchanged. No release or remote state transition is made. Local readiness and
claim are in the implementation record; Linear remains Analysis as last observed.
Fresh-session/compaction behavior and independent Code Review/QA remain separate
acceptance gates. The original source and translation stay privately outside Git.

Subsequent owner-requested runtime validation found a working application-bundled
CLI behind the PATH-selected Snap launcher. Fresh desktop role selection,
multi-turn retention, explicit switches, independent-chat isolation and actual
local app-server compaction now have observed evidence. Temporary pinned-pack
model probes also refuse absent PM, changed pins and disabled QA. See
[behavioral validation](implementation/ENG-12-behavioral-validation.md) and its
independent QA report. This supersedes the earlier not-run checkpoint; merge
still requires the owner's concrete approval.
