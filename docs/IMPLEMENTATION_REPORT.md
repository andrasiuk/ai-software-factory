# Implementation report

Date: 2026-12-10, Europe/Warsaw. Version: **1.0.0-pre.2**.
**The integrated MVP is not fully accepted.** Local implementation is delivered;
GitHub repositories and scoped connector access are verified; the pilot is
published with passing hosted CI. The central PR is open with passing 48-test validation; both main protections
are configured. Linear configuration/native PR linking are verified; Cloud and
final merge acceptance remain open.

## Architecture and repositories

Six layers separate product decisions, Linear task management, versioned agent
instructions, GitHub/Codex engineering, independent quality checks and bounded
automation. See [architecture](ARCHITECTURE.md) and [ADR](adr/0001-manual-first.md).
No permanent agent platform, paid API, hosting or business application was built.

| Repository | Local state | Remote URL |
| --- | --- | --- |
| ai-software-factory | Work branch `setup/factory-v1`; phased commits; origin configured | [PR 1](https://github.com/andrasiuk/ai-software-factory/pull/1), hosted CI passed |
| factory-pilot | Separate repo at `../factory-pilot`; main scaffold and demo branch; origin configured | [Draft PR 1](https://github.com/andrasiuk/factory-pilot/pull/1), hosted CI passed |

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

## Workforce and Lyra

[Registry](../agents/registry.yaml) lists Business Analyst, Project Manager,
Solution Architect, Tech Lead, Frontend Developer, Backend Developer, Full-stack
Developer, Code Reviewer, QA Engineer, DevOps Engineer and Prompt Engineer.
Prompt Engineer is version 2.0.0 after its dependency-delivery change; the other
ten role prompts and shared contract remain version 1.0.0.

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
| Remote branches and PRs | Implemented and verified | Both PRs published with exact source-tree mapping; pilot draft, factory open; no merge |
| Existing Linear workspace | Implemented and verified | Free plan and existing workspace/team identity verified; renamed Engineering/ENG |
| ENG/projects/states/labels/views | Implemented and verified | Two projects, 12 target states, initial labels and seven shared views verified; UI filter checks and MCP metadata readback |
| Linear plugin connector | Implemented and verified | Tools became callable after app restart; actual reads and writes passed. Separate local CLI MCP remains unverified |
| Linear read/create/update/comment/sub-issue | Implemented and verified | ENG-2, child ENG-3, update, comment and blocker relation written/read back |
| GitHub connector read | Implemented and verified | Identity, org list and repository list actually read |
| Linear/GitHub native integration | Partially verified | Owner-installed Linear Code; native ENG-2 review card appeared after PR update; Blocked preserved; merge events untested |
| Official Linear/Codex and Cloud environment | Blocked | Official Codex authorized for ENG; direct Cloud candidate verification passed; native mentions fail environment discovery |
| Desktop/local manual role launch | Manual operation | BA and Developer sessions actually executed; not an event trigger |
| Desktop Codex + Linear fallback | Implemented and verified | Live issue read, local 13-test run, result write/readback; separate CLI MCP remains unverified |
| Eleven role prompts and Skills | Implemented and verified | Registry, format, path/version and provenance checks; scope is structural plus recorded role runs |
| Project and ticket templates | Implemented and verified | Eight issue types, project scaffold, reports and PR templates; installation tests |
| Managed skill installation | Implemented and verified | Hashes, selected roles, conflicts, symlinks, invalid input and repeat install tested |
| Readiness/merge/Done preflight | Implemented and verified | Offline attestation validator; not remote authorization or state enforcement |
| Offline checks and static validation | Implemented and verified | 48 tests plus docs/config/template/prompt/syntax checks passed at publication-hardening checkpoint |
| Hosted GitHub Actions | Implemented and verified | Factory 48-test validation passed; latest cleanup-docs run 48501469882 succeeded; pilot run 48492613437 passed 13 tests; paid-overage block retained |
| Server-enforced main protection | Implemented and verified | Both saved rules read back: PR, GitHub Actions validate, strict/update, conversation resolution, admins included; force/deletion off; no rejection-write test |
| Main protection and merge discipline | Manual operation | Owner gates and separate review/QA; no merge performed |
| Pilot local implementation | Implemented and verified | 13 tests, independent review and all 12 QA criteria passed at recorded head |
| Live integrated pilot | Partially verified | GitHub branch/PR/CI, native Linear link and direct Cloud checks verified; native Cloud delegation and approved merge remain |
| Full autonomous Level 3 | Future enhancement | Bounded extension contract only; no resident orchestration |
| Setup/operations/security/cost docs | Implemented and verified | Versioned runbooks and local link validation; external steps remain instructions |

## Checks, review and pilot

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
seven shared views are verified. ENG-2 and ENG-3 are Blocked with previous states
recorded. The owner installed Linear Code for all organization repositories,
including future repositories and code/workflow write permissions. A pilot PR
metadata update produced a native review card while preserving Blocked. All six
PR state automations are No action; no merge/Done event was tested.

The owner approved official Codex OAuth for Engineering only. The pilot Cloud
environment selects the correct repository on main and is published/runnable.
A direct Cloud follow-up verified the exact feature candidate, committed
instructions and 13 passing tests. Two native Linear requests failed with no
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

1. Coordinator: reconcile the native Linear environment-discovery failure and
   remaining live pilot acceptance. Direct Cloud instructions/tests passed, but
   automatic full issue-context delivery remains unverified.
2. Separate CLI MCP remains unverified; desktop connector read/write is verified.
   The documented desktop fallback is operationally verified. Do not install
   paid services or buy credits.
3. Independent reviewer and QA: assess the final current documentation/code head.
4. Owner: approve each concrete merge only after readiness; coordinator then
   verifies the merge and reconciles Linear. Neither merge is approved yet.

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

Next development: finish live integration acceptance, tag the verified release,
then start a separately approved first application. Future automation remains
bounded by the [roadmap](ROADMAP.md) and cost policy.
