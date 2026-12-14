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

Use the exact task checkout for an authorized application. Verify the current
pack, accepted Factory revision, dependency state and ownership first. Releasing
Factory never schedules or applies a migration to an installed application.
Project-owned files such as `AGENTS.md`, workflows, hooks and product checks need
a separate reviewed diff. The migration plan lists that group without editing it.

From the reviewed Factory checkout, preview an ordinary update into a private
file. `update` preserves the exact ordered roster and profile. Use `--operation
managed` only for an explicitly approved transition to the managed profile. The
operator reviews the role additions, removals, hashes, source and application
revision. The preview writes nothing to either checkout. An installed pack with
conflicts must be reconciled before approval.

```bash
python3 scripts/migrate_role_pack.py --target "$PROJECT_ROOT" plan \
  --operation update > "$PRIVATE_PLAN"
python3 scripts/migrate_role_pack.py --target "$PROJECT_ROOT" apply \
  --plan "$PRIVATE_PLAN" --approved-pack "$APPROVED_PACK"
```

The approved pin follows the [F09 provenance format](SETUP_GUIDE.md#verify-an-installed-role-pack)
and comes from independently reviewed material outside the application. The
preview's digest identifies the proposed pack. It grants no source approval by
itself. Apply validates the complete staged candidate with F09. Before writing
its journal, it rechecks the approved source and pack, target checkout revision,
and exact managed bytes including the project role profile.
The ordinary installer still requires the existing ordered roster and does not
perform a profile migration. A legacy package can update with its old roster
before a separately planned managed migration.

The local transaction needs a POSIX Git checkout with its Git-private transaction
storage on the same filesystem as the managed files. The current installer and
migration command share an advisory checkout writer lock. The owner-only journal
lives in the checkout's Git directory. Both writers check for a pending marker or
an incomplete journal under the lock and require recovery before proceeding.
Before changes, stop older tools and other
writers, and quiesce application role sessions and direct host discovery.
The pending marker blocks updated readers. The activation manifest is removed
before grouped writes, so older readers that require it refuse access in that
window. The valid candidate manifest is published last. A reader that already
loaded an old pack cannot be recalled by this mechanism.

After an interrupted attempt, run `recover` before any other package changes.
An interrupted apply restores verified preimages, and an interrupted rollback
completes the recorded rollback. A completed transaction with a lingering marker
needs only verified final-state cleanup. The tool refuses unrecognized managed
changes rather than overwriting them. Retain the private journal for recovery and
the latest rollback. A later applied plan supersedes that local rollback record.

```bash
python3 scripts/migrate_role_pack.py --target "$PROJECT_ROOT" recover
python3 scripts/migrate_role_pack.py --target "$PROJECT_ROOT" rollback
```

Rollback restores the previous managed files, manifest and provenance metadata.
An explicit profile migration owns only the top-level `role_profile` field in
project metadata. Rollback reverses that field while preserving later unrelated
settings, product edits, and ordinary files next to a removed role wrapper. An
unexpected skill entry, an unsafe residual path, changed managed bytes, or a
conflicting profile stops the rollback. Older application-owned verifier copies
may reject the retained directory. Use the current Factory verifier and handle
any [application tooling update](SETUP_GUIDE.md#verify-an-installed-role-pack)
separately. Review the resulting application diff, run product and publication
checks, and use a separate PR for any approved update or rollback. The ordinary
owner approval and merge procedure still applies.

## First controlled adoption

[ENG-11](https://linear.app/aliaksei-andrasiuk/issue/ENG-11) proposes the pilot's
five existing roles: Business Analyst, Tech Lead, Full-stack Developer,
Code Reviewer and QA Engineer. [Pilot PR 2](https://github.com/andrasiuk/factory-pilot/pull/2)
contains the pre.1-to-pre.4 update, protection follow-up and source/rollback
record. This is a candidate until owner-approved merge. Job Search is paused;
its role pack was not upgraded.

Current pilot [review, QA and CI receipt](evidence/pilot-maintenance.json) names
the exact published head. No merge or role-performance certification is implied.
