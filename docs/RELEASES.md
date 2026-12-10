# Releases and controlled project adoption

## ENG-17 integration candidate

ENG-12 was merged to main at `c59fe84dc327971b22138014cb7877b9823bffd4`.
ENG-13 through ENG-16 were subsequently integrated into
`codex/token-context-efficiency-dev`; ENG-17 starts at
`07224d98295ccefd0d6e33d496c1805af8be91cb`. This follow-up prepares future
scaffolds and adoption; it does not release that integration branch to main,
create a tag, upgrade applications or certify role performance.

The factory metadata remains `1.0.0-pre.5`. Use an exact independently reviewed
commit/tree to distinguish candidates. Shared contract 1.1.0, PM 1.2.0, all other
prompts, registry and skill metadata are unchanged. The
[bounded assessment](implementation/ENG-17.md) records why shortening was rejected.
The installer/bootstrap and managed file set are unchanged; project context and
profiles live in the existing [AGENTS template](../templates/project/AGENTS.md).

For a future scaffold, run the existing bootstrapper from the reviewed checkout
with an explicit selected operational role list. Include `project-manager` if a
new conversation should default to PM; the existing five-role bootstrap default
does not include PM and must refuse an unqualified default rather than substitute
a factory/global role. Only selected prompt/skill pairs, the shared contract and
registry enter the managed manifest. AI Systems Architect/CTO and Lyra source are
never bundled. Populate project requirements and links before live delivery;
creating a scaffold does not make its tickets ready or its empty test suite pass.

For an existing application, use the controlled pack procedure below only under
separate authorization. It preserves the same ordered roles and refuses conflicts.
ENG-17's AGENTS changes are **project-owned template guidance**, outside that
manifest: installing a pack does not adopt them. If wanted, propose a separate
reviewed project-policy diff, retaining local requirements, checks and decisions.
Review only references available in that application's selected pack and docs;
do not copy links to factory-only role-selection/coordinator/evaluation runbooks.
Retain an earlier project commit for an explicit reviewed rollback of that policy.
Never rerun bootstrap over an existing directory or rewrite hashes to hide edits.

Factory Pilot and Job Search repositories/pins are unchanged by this ticket.
Job Search stays paused and ENG-4 stays open. Synthetic fixture checks establish
packaging/refusal behavior only; comparative model runs remain separately bounded
and unauthorized here. Integration Review/QA must name the actual submitted head.

## ENG-12 initial local follow-up (historical)

`1.0.0-pre.5` is the ENG-12 local role-selection candidate. Registry schema 2
adds aliases, scope, PM default and a separate owner-only AI Systems Architect.
All eleven operational prompt/skill versions and bytes remain unchanged; the
shared contract remains 1.1.0. Selected application packs keep the same managed
file set, with updated registry metadata only when explicitly installed from this
candidate. Existing packs and the published pre.4 tag remain untouched.

No release/tag/publication is performed. The source-derived owner prompt needs
owner publication approval, exact staged/history scans and separate review of
external text before any future publication. Independent current-head review,
QA and fresh-session behavior remain release blockers. See
[ENG-12](implementation/ENG-12.md) and [role selection](ROLE_SELECTION.md).

## Current candidate

[v1.0.0-pre.4](https://github.com/andrasiuk/ai-software-factory/releases/tag/v1.0.0-pre.4)
was published as a **pre-release** on 2026-12-10, targeting the owner-approved
merge `a5c1627977d8d93841bf65643d44cdb91e83b762`, tree
`1e5e8e9405f35dc9f56d62dfa896c8049a41c8bf`.
It contains the independently reviewed coordinator, routing and security
candidate. The 61 offline checks and required PR 3 hosted validation passed.
See [merge evidence](evidence/role-candidate-merge.json).

This is not stable MVP acceptance. All roles remain provisional until ENG-4
behavioral evaluation is accepted. ENG-5 retains the optional native launch
blocker. ENG-6 tracks effective provider-event verification. Releases do not
silently update existing projects or grant automatic dispatch/merge authority.

Published at 11:03:41Z; GitHub readback confirmed `prerelease=true`,
`draft=false` and the exact target commit above. No binary assets were uploaded.

## Upgrade an installed pack

1. Read the target project's current ticket, claim, architecture and manifest.
   Approve the bounded maintenance scope and use a task branch.
2. Select a reviewed factory commit, not a moving branch. Record the repository,
   exact commit, factory version, previous project commit and selected roles.
3. From that factory checkout, run `python3 scripts/install_skills.py --target
   "$PROJECT_ROOT" --roles ...` with the **same ordered role IDs** as the existing
   manifest. The installer checks all old hashes before writing. A modified,
   missing or unmanaged destination is a conflict to resolve explicitly; do not
   overwrite it or regenerate its manifest to bypass the check.
4. Review the complete diff and compare each new manifest hash and prompt to the
   pinned source. A valid checksum establishes consistency, not source trust.
   Changing the selected role set needs an explicit migration, not this update.
5. Review project-owned tooling separately: publication scanner, hooks, check
   runner, workflow and AGENTS policy. The role installer does not migrate them.
6. Run project tests and publication scans, obtain independent current-head
   review and QA, open the linked PR and verify actual hosted checks. Ask the
   owner to approve that concrete PR/head before merge, then reconcile Linear.

For rollback, create a new PR restoring only managed files plus their manifest
from the recorded previous project commit. Preserve unrelated application work
and project-owned tooling; rerun checks and obtain owner approval. Do not reset
shared history, silently edit generated prompts, or move an existing release tag.
Alternatively, an explicitly reviewed update from the exact previous factory
source may restore the same managed file set/roles through the installer; all
current destination hashes must still match. A local conflict must be resolved
explicitly first. Recheck selected pins and recover/reselect the conversation's
role after either update or rollback; stale checkpoints never silently upgrade.

## First controlled adoption

[ENG-11](https://linear.app/aliaksei-andrasiuk/issue/ENG-11) proposes the pilot's
five existing roles: Business Analyst, Tech Lead, Full-stack Developer,
Code Reviewer and QA Engineer. [Pilot PR 2](https://github.com/andrasiuk/factory-pilot/pull/2)
contains the pre.1-to-pre.4 update, protection follow-up and source/rollback
record. This is a candidate until owner-approved merge. Job Search is paused;
its role pack was not upgraded.

Current pilot [review, QA and CI receipt](evidence/pilot-maintenance.json) names
the exact published head. No merge or role-performance certification is implied.
