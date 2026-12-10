# Public content audit — 2026-12-10

Scope: AI Software Factory draft PR 1, its published main/task-branch history,
current local candidate, publication tooling and language policy. The initial request authorized hardening without a merge or history rewrite.
The later explicit history-cleanup authorization and outcome are recorded in
[History cleanup](HISTORY_CLEANUP.md).

## Findings and remediation

The initial published head was `91ae993dd3a22a6f6dd360fdd7236a093ca0354e`.
The fetched public branches contained six commits, covering 490 file revisions.
The bounded offline credential scan found no matches. This is not a guarantee
that no unknown/encoded secret or arbitrary personal information exists.

The published content did contain unnecessary local home paths in 23 files,
host configuration inventory and detailed QA platform strings. These were
removed or replaced by `$FACTORY_ROOT`, `$PILOT_ROOT` and generic platform text
in the candidate. Historical QA JSON is explicitly marked as sanitized; its
original test results/commit identifiers remain historical, not a new QA run.
Relevant runtime versions and public resource links remain for reproducibility.
Local original history is preserved and must still not be pushed publicly.
At this checkpoint the old history still retained metadata. A later authorized
rewrite removed it from branch ancestry; provider-side cleanup remains pending.
See [History cleanup](HISTORY_CLEANUP.md).

New controls: a standard-library scanner with exact-index/tree/history modes,
commit/push hooks, CI integration, expanded ignore rules and sanitized reporting
policy. New project scaffolds inherit the scanner and English instructions.
Original quoted requirements and multilingual test inputs are preserved as data.
All newly authored prose, comments, identifiers, commits and PR descriptions must
be English. Chat with the owner remains Russian.

## Provider settings

Both `andrasiuk/ai-software-factory` and `andrasiuk/factory-pilot` now have Secret
Protection and Push protection enabled and read back in repository settings.
The confirmation explicitly said no additional licenses would be consumed.
No billing, paid AI scan, access grant, bypass or merge was performed.
Configuration read-back is not a live rejection test. Provider alert counts
are recorded only if directly observed; absence of local matches is not a claim
about the provider's full scan results.

## Verification

Local `core.hooksPath` was set to `.githooks` and read back; no pre-existing
hook path was configured. Synthetic tests exercised both hooks with no network.
PR title/body were inspected separately; the body scan found no matches.

- `python3 scripts/publication_guard.py --history origin/main origin/setup/factory-v1 --secrets-only`: exit 0; six commits, 490 file revisions, zero findings, before remediation.
- `python3 scripts/check.py`: exit 0; 48 tests, including synthetic credential,
  ignored-file, exact-index, deleted-history, symlink/binary and redacted-output
  negative checks. No real credential or paid service was used in tests.
- Full current candidate scan: zero findings before commit. The final source
  commit and published tree mapping are recorded in the PR delivery evidence.

[Security policy](SECURITY.md) defines exact coverage and remaining limitations.
Next role: independent Code Reviewer and QA at the final source commit; owner
approval remains required for merge. The broader Linear/Cloud acceptance is
still pending and is not certified by this audit.

Independent review of source `7f057e0` found diagnostic filename disclosure,
unscanned tag annotations and unsanitized inventory exceptions. These were fixed
with regression checks before publication. Review and QA must be refreshed at
the final source commit; the earlier QA result is not approval of later changes.
