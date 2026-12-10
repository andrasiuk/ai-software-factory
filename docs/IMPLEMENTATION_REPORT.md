# Implementation report

Date: 2026-12-10, Europe/Warsaw. Version: **1.0.0-pre.4**.
**The integrated MVP is not fully accepted.** Local implementation is delivered;
GitHub repositories and scoped connector access are verified; the pilot is
published with passing hosted CI. The central PR was merged with owner approval and passing 48-test validation; both main protections
are configured. Linear configuration/native PR linking and direct Cloud/manual
checks are verified. Pilot PR 1 merged with owner approval at `6c6defd`;
ENG-2 is Done. Native launch remains blocked under ENG-5.

## Architecture and repositories

Six layers separate product decisions, Linear task management, versioned agent
instructions, GitHub/Codex engineering, independent quality checks and bounded
automation. See [architecture](ARCHITECTURE.md) and [ADR](adr/0001-manual-first.md).
No permanent agent platform, paid API, hosting or business application was built.

| Repository | Local state | Remote URL |
| --- | --- | --- |
| ai-software-factory | Follow-up branch `codex/role-maturity-and-pilot-acceptance`; initial bootstrap merged | [PR 1](https://github.com/andrasiuk/ai-software-factory/pull/1) merged with approval; hosted CI passed |
| factory-pilot | Separate repo at `../factory-pilot`; main scaffold and demo branch; origin configured | [Merged PR 1](https://github.com/andrasiuk/factory-pilot/pull/1), hosted CI passed |

Authenticated GitHub connector identity: [aliaksei-andrasiuk](https://github.com/aliaksei-andrasiuk).
Owner-supplied workspace: [Linear](https://linear.app/aliaksei-andrasiuk/).
Organization `andrasiuk` and its Free plan were verified in the authenticated
browser. Both repositories are Public and have Issues disabled. Connector
installation 191164251 is scoped to exactly these two repositories. Read/write
was verified through pilot branch publication and draft PR creation. Real Linear issue ENG-2 and child ENG-3 now exist; a direct Cloud verification is recorded separately from failed native delegation.

The owner amended the original private-repository requirement to public open
source for both repositories and future products, selecting MIT for original
work. Root LICENSE files use MIT. Lyra is excluded from public distribution and
remains an external local dependency because its upstream license is undeclared. See [component notices](../THIRD_PARTY_NOTICES.md).

## Current owner checkpoint

Factory PR 1 merged to main at `f524c5ba2bfe1073277766228931a79367a44b9b`,
preserving reviewed tree `691486da91e95b3c5371ed1389c04bfa190d373a`. The owner
approved that infrastructure head. Subsequently the owner approved pilot head
2453663, merged at 6c6defd, and factory documentation head 61b97ea, merged at
bdd24f6. ENG-2 is Done; ENG-4 was restored to Backlog because documentation
acceptance did not implement or evaluate professional roles. ENG-4 is now
In Progress under the owner-authorized instruction/coordinator scope.

All eleven prompts are provisional professional baselines, including Backend and
Frontend 1.2.0 candidates. Their versions and structural checks do not certify final quality.
See [role maturity](AGENT_ROLES.md#current-maturity) and ENG-4. Ten candidate
prompts and their metadata changed; the original Lyra installation is unchanged.

## Workforce and Lyra

[Registry](../agents/registry.yaml) lists Business Analyst, Project Manager,
Solution Architect, Tech Lead, Frontend Developer, Backend Developer, Full-stack
Developer, Code Reviewer, QA Engineer, DevOps Engineer and Prompt Engineer.
Prompt Engineer remains 2.0.0. BA, PM, Tech Lead, Backend, Frontend, Reviewer
and QA have 1.2.0 candidates; Architect, Full-stack, DevOps and the shared contract
are 1.1.0. Role selection and local application security responsibilities are
explicit; no new role or tool authority was introduced.

Canonical instructions: `agents/prompts/contract.md` plus the selected role file.
Entry points: `.agents/skills/factory-*/SKILL.md`. Prompt Engineer uses the
unchanged original user-installed Lyra as an external dependency. The public
package and installer do not copy it; the former bundled copy is now ignored.
The original `~/.codex/skills/lyra` installation was not modified.

Lyra DEEP 6-D authoring was actually applied in this session. Eleven skill format
checks passed; the dependency hash matches the original. Source, hash, editorial
checks and actual role executions are in [Lyra provenance](LYRA_PROVENANCE.md).
No empirical improvement over a baseline or complete validation of every role is
claimed. Portable project packs contain only selected role snapshots and a hash
manifest, with conflict refusal on update.

## Feature status

| Function | Status | Evidence / limit |
| --- | --- | --- |
| Environment audit | Implemented and verified | [Audit](SETUP_AUDIT.md); account-specific unknowns explicitly separated |
| Free GitHub organization | Implemented and verified | Owner-created `andrasiuk`; browser billing displays GitHub Free, USD 0/month |
| Central and pilot public repositories | Implemented and verified | Originally created Private; owner-authorized Public visibility read back; Issues disabled; local origins configured |
| Remote branches and PRs | Implemented and verified | Factory PR 1 merged at f524c5b with approval; pilot PR 1 merged at 6c6defd with approval; exact source-tree mapping retained |
| Existing Linear workspace | Implemented and verified | Free plan and existing workspace/team identity verified; renamed Engineering/ENG |
| ENG/projects/states/labels/views | Implemented and verified | Two projects, 12 target states, initial labels and seven shared views verified; UI filter checks and MCP metadata readback |
| Linear plugin connector | Implemented and verified | Tools became callable after app restart; actual reads and writes passed. Separate local CLI MCP remains unverified |
| Linear read/create/update/comment/sub-issue | Implemented and verified | ENG-2, child ENG-3, update, comment and blocker relation written/read back |
| GitHub connector read | Implemented and verified | Identity, org list and repository list actually read |
| Linear/GitHub native integration | Partially verified | Owner-installed Linear Code; native ENG-2 review card appeared after PR update; prior Blocked preservation observed; unexpected merge transitions investigated in ENG-6; all PR rules now No action, fresh event test pending |
| Official Linear/Codex and Cloud environment | Blocked | Official Codex authorized for ENG; direct Cloud candidate verification passed; native mentions fail environment discovery |
| Desktop/local manual role launch | Manual operation | BA and Developer sessions actually executed; not an event trigger |
| Desktop Codex + Linear fallback | Implemented and verified | Live issue read, local 13-test run, result write/readback; separate CLI MCP remains unverified |
| Eleven role prompts and Skills | Implemented but not verified | All eleven are provisional baselines. Structural checks pass; professional depth and representative evaluation remain open in ENG-4 |
| Project and ticket templates | Implemented and verified | Eight issue types, project scaffold, reports and PR templates; installation tests |
| Managed skill installation | Implemented and verified | Hashes, selected roles, conflicts, symlinks, invalid input and repeat install tested |
| Readiness/merge/Done preflight | Implemented and verified | Offline attestation validator; not remote authorization or state enforcement |
| Offline checks and static validation | Implemented and verified | 48 tests plus docs/config/template/prompt/syntax checks passed at publication-hardening checkpoint |
| Hosted GitHub Actions | Implemented and verified | Approved factory checkpoint passed 48 tests in run 48506215361; current pilot head passed validate in run 48511927925; paid-overage block retained |
| Server-enforced main protection | Implemented and verified | Both saved rules read back: PR, GitHub Actions validate, strict/update, conversation resolution, admins included; force/deletion off; no rejection-write test |
| Main protection and merge discipline | Manual operation | Owner gates and separate review/QA; factory PR 1 merged with explicit approval; pilot PR 1 merged at 6c6defd with approval |
| Pilot local implementation | Implemented and verified | 13 tests, independent review and all 12 QA criteria passed at recorded head |
| Live integrated pilot | Partially verified | GitHub branch/PR/CI, native Linear link, direct Cloud checks and permitted manual fallback verified; owner-approved pilot merged; native launch tracked separately in ENG-5 |
| Full autonomous Level 3 | Future enhancement | Bounded extension contract only; no resident orchestration |
| Setup/operations/security/cost docs | Implemented and verified | Versioned runbooks and local link validation; external steps remain instructions |

## Historical implementation checks, review and pilot

Central source checkpoint: `e4a4943` after review fixes. `python3 scripts/check.py`
passed structure, local Markdown links, role versions, Lyra integrity, JSON/TOML,
workflow/template schema, Python syntax and **31 unittest tests** (exit 0).
The final local run is retained in [local-checks.txt](evidence/local-checks.txt).
An additional limited scan of 91 tracked files found no private-key headers or
the tested GitHub/OpenAI credential patterns; only filenames/counts were emitted.
This is not a comprehensive secret-detection guarantee.

Independent review found three real infrastructure defects: partial installation
on a parent-file conflict, missing validation of CI templates/Linear schema, and
an all-skipped test suite returning success. Fixes and targeted regressions were
committed; a follow-up missing-template case was also fixed. Preserve the original
findings and recheck in [infrastructure review](INFRASTRUCTURE_REVIEW.md).
Final independent re-review passed at `e4a4943a19de3f7743938f14dedfbfd9ae3efcd4`.

Pilot: base `2559d5bd9c2b6b77c61e0d5d0b417eacee38c6b7`, implementation
`dcd25fb2d78087ce1a2ff04619f1710c1239b499`, independently reviewed checkpoint
`d171ea19382174b0d71f29a86e970b12f8814aaf` after the test-runner fix.
Branch: `feature/PILOT-LOCAL-001-branch-slug`. No merge took place.
Pilot source `db16bd90eaac454674604dd39b4fb14c9e365a75` received fresh independent
review and QA after publication. A nonblocking stale status-doc finding was fixed
in source `3dbbce8459bc9288034043168977f448fab95b90`, published as
`635a2b4ac0911421d78cbb8ead68e0d19278b419`; implementation remains unchanged.
Current review/QA details are in [pilot report](PILOT_REPORT.md).
The normal suite has **13 passing tests**. Independent review, QA and deliberate
failure evidence are recorded in [pilot report](PILOT_REPORT.md); their status is
not inferred from these developer tests.
Independent pilot review passed for QA at that exact pilot head, with 13 normal
tests and 2,001 deterministic comparisons against a separate reference algorithm.
Independent QA then passed AC-1–AC-12. Its isolated intentionally wrong test
returned exit 1; both synthetic merge/Done gate checks rejected it. The unchanged
normal suite passed afterward. Raw commands, streams and fixtures are retained.

## Historical GitHub checkpoint

Factory source `cf7ed3cb56525d766cbb3d5539b1d9a49b7ebc30` passed independent
review and 33 tests in a clean archive without Lyra. Published
`b0bf50a6173765c92cfee9cd025d708d96ca3bbd` has the same tree; hosted run
48492062871 passed 33 tests. See [publication evidence](evidence/github-publication.json)
and [hosted output](evidence/hosted-actions.txt). Later status/evidence commits
are not automatically covered by that exact-head review.

Both repositories now have main protection read back through GitHub Settings:
require PR, GitHub Actions `validate`, up-to-date branch, resolved conversations,
and enforcement for administrators. Force push/deletion are disabled; bypass
actors absent. GitHub review approval count is zero because all agent sessions
share the owner's GitHub identity. Independent review/QA and explicit owner
merge consent remain procedural requirements, not separate GitHub approvers.

## Current integration checkpoint — 2026-12-10

Engineering/ENG, Free plan, both projects, labels, the 12 target states and all
seven shared views are verified. ENG-3 was reconciled Done using its allowed fallback
and the approved factory merge; ENG-2 is Done after reviewed, approved merge. The owner installed Linear Code for all organization repositories,
including future repositories and code/workflow write permissions. A pilot PR
metadata update produced a native review card while preserving Blocked. All six
PR state automations were subsequently found enabled for open/review/merge
and have now been reset to No action, verified after reload. ENG-6 retains
historical event attribution and a controlled fresh-event verification limit.

The owner approved official Codex OAuth for Engineering only. The pilot Cloud
environment selects the correct repository on main and is published/runnable.
A direct Cloud follow-up verified the exact feature candidate, committed
instructions and 13 passing tests. Three native Linear requests failed with no
available workspace environments. Desktop ticket read/local test/result-write
fallback is verified. See [Cloud evidence](CLOUD_VERIFICATION.md).
See [integration inventory](INTEGRATIONS.md) and [Linear receipt](evidence/linear-verification.json).

The factory history cleanup preserved the reviewed implementation tree. The
clean snapshot is 7a8490154363c8713818c16aff4b2b774d0b77b7; documentation source
a470f0529a280161ff73d7b70a86c6fa94ee03ad was independently reviewed and tested,
published as adffd33cd934bedbdb6677b880426aeb8e794762 with identical tree
e8189cfee487baad5adf52417152568c0a53649b. Hosted run 48501469882 succeeded.
The owner declined provider-side Support cleanup; old-object retention remains
unresolved. No Support request was sent. See [history cleanup](HISTORY_CLEANUP.md).
Later documentation changes require fresh checks/review before merge.

## Remaining acceptance and next actor

1. Independent verifier: exercise the corrected PR status rules under ENG-6.
   Pilot PR 1 is already merged and ENG-2 Done. ENG-5 tracks native environment
   discovery separately; automatic full issue-context delivery remains unverified.
2. Separate CLI MCP remains unverified; desktop connector read/write is verified.
   The documented desktop fallback is operationally verified. Do not install
   paid services or buy credits.
3. Prompt Engineer: keep ENG-4 open for Lyra DEEP professional prompt improvements
   and representative evaluation. All eleven prompts remain provisional.
4. Independent reviewer and QA: assess the final current documentation/code head.
5. Owner: approve each concrete merge only after readiness; coordinator then
   verifies the merge and reconciles Linear. Factory PRs 1/2 and pilot PR 1 were approved and merged; current candidate
   changes require their own review, QA and concrete merge approval.

Use the existing repositories, tickets and evidence. Do not recreate the pilot.
The original local factory history contains Lyra and must not be published.

## Costs and limitations

No paid API call, credit purchase, service subscription, paid hosting or production
operation was performed. No additional recurring service was activated. The
organization displays Free at USD 0/month and zero-dollar blocking budgets;
this is not an account invoice audit. No billing settings changed. Pilot hosted Actions ran successfully on a
standard Ubuntu runner in the public repository.

Role permissions and task claims are procedural where credentials are shared.
The local gate validates evidence fields, not their remote truth. Saved branch protections do not authenticate procedural approvals. Cloud
instruction discovery and live provider operations need their own verification.

Next development: evaluate the current role candidates and finish live integration
acceptance. The separate Job Search application is paused by the owner; do not
resume it through this factory update. Future automation remains
bounded by the [roadmap](ROADMAP.md) and cost policy.

## Current local remediation and role candidate

F1–F5 corrections, a read-only coordinator helper and the first seven role
candidates were independently reviewed at source 05c0aed. Their final pre.3 tree
was published in [draft PR 3](https://github.com/andrasiuk/ai-software-factory/pull/3)
at 6a1834234b4db16cb16d068f4298ea5118cc48f6; its hosted CI passed. No merge occurred.

The owner then authorized pre.4: Architect/Full-stack improvements, PM/Tech Lead
routing and local/Docker security shared across existing roles. The new
instructions have their own [scope and validation record](reviews/2026-12-10-routing-security.md).
Prior reports/CI do not approve changed instructions. See also
[remediation evidence](reviews/2026-12-10-remediation.md) and
[role validation limits](ROLE_EVALUATION.md). Current-head checks and concrete
owner merge approval remain required; full professional acceptance is open.

## Approved role-candidate merge

The owner subsequently approved PR 3 at 80b7a262d0d36b5c09fc342f659a6f7fffb55587.
Observed main merge: a5c1627977d8d93841bf65643d44cdb91e83b762. Reviewed source,
published head and merged result have identical tree
1e5e8e9405f35dc9f56d62dfa896c8049a41c8bf. Required validate and all execution steps
passed at the approved head. [Merge receipt](evidence/role-candidate-merge.json)
supersedes earlier pending-publication/merge checkpoints for this candidate.

ENG-4 remains In Progress for behavioral acceptance. See the
[remaining-work checkpoint](PLAN.md#approved-pr-3-merge-and-remaining-work) for
integration follow-ups and the separate pilot protection/managed-pack update in
PR 2, pending owner-approved merge. The pre.4 release and controlled adoption
guide are published. Manual delivery is available; full autonomous
dispatch is future scope. Job Search remains paused.


## Release and pilot maintenance follow-up

Pre-release v1.0.0-pre.4 is published on approved factory commit a5c1627;
[release/adoption instructions](RELEASES.md) pin the source and require reviewed
project upgrades and rollback PRs. ENG-11/pilot PR 2 updates its existing five
roles and protection tooling; hosted validation passed on published head 64fbfe0.
Fresh draft/ready PR events preserve the explicitly set Linear state. ENG-5 stays
blocked: the documented legacy environment link redirects to home, preventing
repository-map inspection. No repeated mention or permission/billing change was
made. This is bounded maintenance, not full role-performance acceptance; ENG-4
remains open and Job Search stays paused. Concrete follow-up merges need owner
approval. Current evidence: [integration receipt](evidence/integration-followup.json).


## Maintenance merges accepted

The owner-approved pilot PR 2 and factory PR 4 merged to main at `40fc4ae` and
`7c0a455`, respectively. Both merged trees match the independently reviewed
candidates. `python3 scripts/check.py` passed on both merged revisions: 13 pilot
and 61 factory tests, exit 0. The [maintenance merge receipt](evidence/maintenance-merges.json)
retains baseline and post-event Linear histories and distinguishes observation
from manual reconciliation. This supersedes earlier pending-merge statements;
ENG-4 and ENG-5 are unaffected, and Job Search remains paused. New receipt/status
updates are local repository evidence pending later documentation publication.
