# Public history cleanup — 2026-12-10

The owner explicitly authorized removal of personal workspace paths and
unnecessary environment metadata from older AI Software Factory commits.
This is a one-time exception to the normal no-rewrite policy, limited to this
repository's initial `setup/factory-v1` branch. It does not authorize merges,
changes to main protection, other repository rewrites or routine force pushes.

## Completed

- Verified that main contains only the clean README/license bootstrap and that
  no published tags exist. The affected initial branch had five commits.
- Preserved an owner-readable private local Git bundle before rewriting.
- Replaced those five commits with one sanitized snapshot directly on top of main,
  using an expected-head lease. No concurrent branch update was overwritten.
- Verified identical file tree before/after replacement:
  `38595493e39860273d727ecf5e0334b603142efb`.
- Read back both branches and PR 1 head/merge refs. The old branch history is no
  longer reachable from those advertised refs. Main and factory-pilot were unchanged.
- Scanned the resulting three-commit branch history: 143 file revisions, zero
  findings. The local task branch was aligned to the clean history after checking
  there were no local changes. Never merge or republish the private backup.
- `python3 scripts/check.py` before replacement: exit 0, 48 tests. The replacement
  changed ancestry only. Subsequent documentation changes require their own checks.

The replacement snapshot is `7a8490154363c8713818c16aff4b2b774d0b77b7`.
Current delivery/hosted-check evidence is recorded in PR 1; the PR is not merged.

## Deferred by owner: provider-side removal

An anonymous HTTP check after rewriting returned 200 for an obsolete commit and
its old audit file; the old file still contained a personal home path. Therefore
this operation is **not complete removal of public access**. Old commit IDs and
specific values are kept out of this report; the private cleanup receipt contains
what is needed for a support request.

GitHub's [removal procedure](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
explains that cached commit views, PR references and other clones may survive
history rewriting. GitHub Support must assess removal of remaining server-side
references/caches; it does not promise to remove data it considers non-sensitive.
One PR is affected. No Support request has been submitted automatically.

A prepared private request identifies the repository, affected PR and first
replaced commit, and describes the data category without disclosing values.
The owner declined sending it on 2026-12-10. No request was sent; provider-side
cleanup is deferred by that decision. Do not contact Support or reopen this work
without a new owner instruction.
Do not claim complete erasure until the provider confirms remediation and public
checks no longer return the obsolete content. Copies already downloaded by
others cannot be recalled by rewriting this repository.

## Prevent reintroduction

Use the updated task branch or a fresh clone. Do not merge the old history or
restore old remote refs. The private backup is for recovery/investigation only.
Keep publication hooks, full outgoing-history scanning and GitHub Push protection
active. The limited credential/path detector is not a universal privacy guarantee.
