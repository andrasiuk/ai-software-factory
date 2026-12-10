# Releases and controlled project adoption

## Unpublished local follow-up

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

## First controlled adoption

[ENG-11](https://linear.app/aliaksei-andrasiuk/issue/ENG-11) proposes the pilot's
five existing roles: Business Analyst, Tech Lead, Full-stack Developer,
Code Reviewer and QA Engineer. [Pilot PR 2](https://github.com/andrasiuk/factory-pilot/pull/2)
contains the pre.1-to-pre.4 update, protection follow-up and source/rollback
record. This is a candidate until owner-approved merge. Job Search is paused;
its role pack was not upgraded.

Current pilot [review, QA and CI receipt](evidence/pilot-maintenance.json) names
the exact published head. No merge or role-performance certification is implied.
