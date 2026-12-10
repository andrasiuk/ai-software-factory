# ENG-11 independent maintenance review

Date: 2026-12-10. Reviewer: independent worker `/root/review_roles`; implementer:
`/root`. Reviewer role 1.2.0, shared contract 1.1.0.
Target: `andrasiuk/factory-pilot`.
Exact head: `74f772a72127e12ad89d8282bd98f701119508eb`.
Tree: `721830bd3bed1b675a611b10c899af3edc60ab96`.
Base: `6c6defd6e21c05dcef4de776f5334ca5a3322437`.
Pinned factory source: `a5c1627977d8d93841bf65643d44cdb91e83b762`.

## Verdict and findings

Qualified PASS for the maintenance change. No blocking correctness, scope,
provenance, managed-update or protection-tooling defect identified. No source
changes requested. This is independent code/instruction review, not separate QA
acceptance, merge authorization or professional role-performance certification.

Read back ENG-11: In Progress, approved maintenance, no blocking dependency,
root implementation claim, and explicit next independent reviewer/QA. Read the
project AGENTS, installed reviewer/shared contract, product requirements,
architecture, test strategy, delivery gates, maintenance record and complete
changed protection tooling. The repository has an ADR index and its accepted
small design in ARCHITECTURE; no additional ADR decision was needed.

## Assessment

- The CLI module and product tests are byte-identical to the accepted base.
  The change adds no application service, dependency, data store or runtime
  boundary. Existing design reuse and HTTP/Docker applicability exclusions fit
  this maintenance scope.
- The scanner and both executable hooks match the pinned factory source.
  Scanner output uses rule/location metadata without emitting matching values.
  Pre-commit scans index contents; pre-push scans the outgoing history and refuses
  a missing remote base. The normal runner stops before tests on a finding.
- CI replaces a skipped-job condition with a failing first-step check when the
  execution variable is absent/false. Contents permission remains read-only;
  checkout is commit-pinned and does not persist credentials. This validates
  configuration and local shell semantics, not an observed hosted run.
- The same five roles are selected. All twelve managed files match a pack built
  from the pinned factory source, and their SHA-256 values match the manifest.
  Installed wrapper links resolve. No Lyra source or additional role is installed.
- An independent replay from the base's old managed manifest produced the exact
  candidate pack. A local managed-file customization caused refusal before any
  file changed. Non-managed files survived the update unchanged.
- The rollback procedure restores the previous managed files and manifest using
  a new reviewed change, preserving protection fixes and unrelated work. Its
  managed-file restoration was reproduced in a temporary fixture; documentation
  requires reconciliation of the receipt/ticket and owner-approved merge.
- Provenance and README identify pre.4 as provisional and keep merge and
  professional behavioral acceptance open. Prior central instruction evidence
  is not represented as a new product or model benchmark. Job Search remains
  explicitly paused and outside the work.

## Actual independent checks

- `git diff --stat BASE HEAD`: 23 files, 610 insertions, 36 deletions.
- `git diff --exit-code BASE HEAD -- branch_slug.py tests`: exit 0, no delta.
- `git diff --check BASE HEAD`: exit 0.
- Source-archive consumed paths were compared byte-for-byte to the actual Git
  objects at the pinned factory commit: installer, registry, contract, scanner,
  five canonical role prompts and five wrappers; all matched.
- `PYTHONDONTWRITEBYTECODE=1 python3 private-scratch/pilot-eng11-review-probes.py`: final
  exit 0. Checks covered pack equality/hashes/links, exact old-to-new replay,
  non-managed preservation, managed conflict refusal and rollback restoration.
  An initial probe run stopped on removal of its intentionally modified synthetic
  fixture; the fixture cleanup was corrected before the successful complete run.
- `python3 scripts/check.py` in an isolated clone at exact head: exit 0,
  13 product tests passed, with publication scanning enabled.
- Exact revision, staged-index and outgoing `BASE..HEAD` scans: exit 0,
  zero findings; revision/history each inspected 36 files, history one commit.
- Synthetic negative probes: pre-commit refused a staged token despite a clean
  working-copy replacement; history scan and pre-push refused a subsequently
  deleted token; a missing remote base failed closed. Expected exits 1/2 observed.
  Captured output did not contain the synthetic matching value.
- A separate untracked synthetic token made the normal check runner fail before
  product tests and without printing the value: PASS.
- CI first-step shell probe: unset and false returned 1; true returned 0.
- Final head/tree read remained exactly as above; target working tree clean.

Private local evidence: `private-scratch/pilot-eng11-review-x382g6tg/checks.txt` and probe
source `private-scratch/pilot-eng11-review-probes.py`. Synthetic mutation tests ran only in
temporary fixtures; the reviewed target and remote state were not modified.

## Limits and next actor

The scanner is a bounded pattern-based safety net, not proof of confidentiality.
Git hooks require local activation and do not intercept connector/API publication;
payload/history/PR text checks remain required. An archive without Git inventory
explicitly reports publication scanning not run and executes product tests only;
that result cannot authorize publication. Hosted CI and linked PR events were not
observed by this reviewer. No API/browser/Docker or empirical role benchmark ran.
No application behavior change or professional role-quality improvement is claimed.

Next actor: independent QA and coordinator for final-head acceptance, separately
scanned draft publication and hosted validation. Concrete owner merge approval and
ENG-6 event observation remain pending work outside this review. A new source head
requires fresh, appropriately scoped review. No implementation claim is held by
this read-only reviewer; no delegation or Job Search work occurred.

## Published-head addendum

Date: 2026-12-10. Published head independently checked from the fetched Git object:
`64fbfe06f59c530385e47c1e8042e02e1859206b`.
Tree: `721830bd3bed1b675a611b10c899af3edc60ab96`.
Parent: `6c6defd6e21c05dcef4de776f5334ca5a3322437`.
The fetched `origin/codex/eng-11-protection-and-role-pack` reference resolves to
this published head. It is distinct from reviewed source
`74f772a72127e12ad89d8282bd98f701119508eb`, with identical tree and parent.

Qualified PASS extends to this exact published head for the original bounded
maintenance review scope. `git diff --exit-code SOURCE PUBLISHED`: exit 0,
no difference. Both commit/tree/parent records were read directly; the outgoing
range contains exactly the published commit. `python3 scripts/publication_guard.py
--history BASE..PUBLISHED`: exit 0, one commit, 36 files, zero findings, including
commit-message inspection. The target working tree remained clean; no edits,
publication, merge or broad test repetition occurred during this addendum.

Original test executions remain source-head executions against the identical
tree; they were not relabelled as fresh runs. PR 2 and hosted run 48531143778 were
reported by the coordinator but were not independently read in this recheck, so
their existence/result is not additional evidence from this reviewer. All prior
limits remain: no broad behavioral acceptance, hosted/provider verification or
owner merge authorization is inferred. Subsequent changes require fresh review.

Publication copy: temporary local artifact paths are represented by the
non-repository `private-scratch/` prefix; findings and outcomes are unchanged.
