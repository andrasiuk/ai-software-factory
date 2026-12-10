# ENG-12 — independent Code Review and QA handoff

Subsequent owner authorization, independent findings and remediation are recorded
in the [review follow-up](ENG-12-review-followup.md). The initial handoff below is
historical; publication of the derived candidate is now authorized, but merge and
unfinished behavioral acceptance are not implied.

## Candidate and evidence

- Issue: [ENG-12](https://linear.app/aliaksei-andrasiuk/issue/ENG-12).
- Repository: `andrasiuk/ai-software-factory`, existing local checkout.
- Branch: `codex/eng-12-persistent-role-selection`.
- Implementation commit: `c7a32b8e88bb83121a25218d6a16ab2267547f7d`.
- Base: `5f7663f810ba33390b463f6243e4aa7bacd24f2a`.
- Implementer: `eng-12-local-author`; this handoff is not an independent verdict.
- [Readiness and criteria](ENG-12.md), [Lyra/source correspondence](ENG-12-authoring.md),
  [selection contract and behavioral cases](../ROLE_SELECTION.md),
  [exact implementation-head verification](../evidence/eng-12-local-verification.json).

This handoff and verification receipt are a documentation-only follow-up to the
implementation commit. Review the **current branch head**, including these files,
and record `git rev-parse HEAD` in each independent verdict. The implementation
receipt must not be relabeled as evidence from a later head. New changes require
fresh verification and invalidate prior approvals.

Live final readback still showed Analysis, no assignee/delegate and unchanged issue
revision `2026-12-10T12:39:31.001Z`. No Linear writes occurred under the local-only
request. The local advisory implementation claim is released at handoff. The next
worker must re-read live issue/dependencies/claims and record its own bounded claim
before work; local readiness does not pretend a remote status transition happened.

## Implemented scope

Root/future-project entry instructions define PM default, explicit bilingual role
activation, retention, recovery and no implicit switch from mentions/edit targets.
The exact-alias helper validates selected files and pins; it does not classify
natural-language intent. Registry schema 2 separates the owner-only architect
from eleven unchanged operational roles. Existing app packs, shared contract,
role prompt/skill bytes, CI pins, cost policy and quality gates are preserved.
The installer adds only registry metadata to the same selected managed file set.

The original and English draft were read privately and remain outside Git. Only
the derived canonical candidate is in the local branch. Lyra remains unchanged
and excluded from distribution. No unrelated repository, host configuration,
remote source, release, billing setting or merge was changed.

## Code Review

Next accountable role: Code Reviewer 1.2.0, in a different session/worker from
`eng-12-local-author`. Read the pinned
[skill](../../.agents/skills/factory-code-reviewer/SKILL.md), shared contract and
canonical prompt, root instructions, current ticket and the evidence above.
This is an authorized local review handoff, not permission to publish a PR.

1. Establish the exact current head and clean working tree. Inspect the complete
   diff from the base, including new files and the documentation follow-up.
2. Check alias uniqueness, PM/default failure, owner scope, malformed registries,
   path/symlink refusal, manifest validation, unchanged operational versions and
   selected-body loading. Check legacy pack behavior and managed-update conflicts.
3. Inspect root instructions for natural-language activation versus quotations,
   incidental references, edit targets and proposed handoffs. Challenge the
   documented persistence/recovery limits; do not infer host enforcement.
4. With private access to the supplied original and draft, independently compare
   all twelve source sections to the canonical owner prompt. Use the original as
   authority; check competencies, Reasonable Best, autonomy, six stages, Codex,
   security, current knowledge and partner style. Verify factory additions retain
   all gates. Keep source excerpts and private paths out of public evidence.
5. Run `python3 scripts/check.py` and the publication guard at the current head.
   Inspect preservation of the 23 old instruction files against the base. Report
   concrete findings with severity, relative path/line, consequence and reproduction.

Deliver a separate head-bound review report: pass/fail, worker identity, commands,
exit codes, source-fidelity coverage and unresolved findings. Missing private inputs
means semantic review is not-run; continue other review. Do not claim independence
from a change of role name in the implementation conversation. No automatic launch.

## QA

After current-head review, QA Engineer 1.2.0 independently verifies acceptance
using the [skill](../../.agents/skills/factory-qa-engineer/SKILL.md), shared contract,
canonical prompt and the ticket. Record a worker identity different from the
implementer and a separate report at the same current head.

| Criterion | Independent check and expected outcome | Author evidence |
| --- | --- | --- |
| AC-1 | Run all seven documented owner examples in fresh factory chats, plus English/Russian QA variants; expected role/version only | Exact-alias tests pass; model behavior not-run |
| AC-2 | Retain active Prompt Engineer while editing Backend; ignore quoted/incidental role mentions; switch only for explicit owner activation | Contract and negative helper tests; model behavior not-run |
| AC-3 | Chat A selects QA and continues/compacts/resumes; QA remains until explicit BA change. Fresh chat B defaults to PM independently | Checkpoint/isolation tests pass; real sessions/compaction not-run |
| AC-4 | Ambiguous, unknown, missing and disabled roles cannot silently switch; absent default asks for an available choice | Offline failure cases pass |
| AC-5 | Synthetic old/new app packs resolve their own versions/files; missing PM, changed pins and corrupt manifests refuse fallback/update | Legacy/hash/update tests pass |
| AC-6 | Owner role is absent from every generated operational pack and cannot be a coordinator implementation handoff; old role bytes unchanged | Installer/coordinator regressions and byte comparison pass |
| AC-7 | Independent semantic comparison accepts the original-source role, factory constraints and actual unchanged Lyra provenance | Author comparison only; independent acceptance pending |
| AC-8 | Reproduce checks, record exact head and limits; no publication/merge/unrelated app changes | Implementation-head receipt; later-head rerun required |
| SEC-1–3 | Negative paths/pins, private-source handling and no expansion of authority or gate bypass | Offline tests and inspection; independent verdict pending |

For fresh chats, use the existing desktop surface and existing subscription only.
Use planning-only tasks and synthetic targets; do not resume Job Search or launch
application implementation. The CLI probe exited 1 before startup due to Snap
confinement; no global repair or alternative paid API was authorized. If the
desktop cannot run a case, mark it not-run with its blocker. If compaction cannot
be exercised on that surface, record that limitation separately, not as a pass.

Capture actual inputs, selected paths/versions, ordinary follow-ups, changes and
observed outcomes. Keep raw transcripts private. Record sanitized pass/fail/not-run
per criterion in the repository after inspection. Behavioral acceptance cannot be
replaced by the 81 passing offline tests or the author's expected-output table.

## Current checks, blockers and next action

At the implementation commit, `python3 scripts/check.py` passed 81 tests, exit 0,
on Python 3.14.4. Exact tree and one-commit local task history scans passed, exit 0,
with no findings; staged scan and whitespace check also passed. The receipt is
author verification, not publication approval. Remote refs were not refreshed;
before any future authorized publication, scan exact staged bytes and the actual
outgoing history and review PR text/attachments separately.

No offline functional defect is open. Remaining acceptance blockers are fresh
Codex role-selection/persistence/isolation/compaction observations, independent
source-fidelity Code Review and independent QA. The source-derived candidate also
requires owner approval before publication; any merge needs a later concrete
head approval. No PR was opened, no agent launched, and no Ready to Merge or Done
claim is made. Next action: a separate Code Reviewer session uses this packet,
then an independent QA session completes the matrix.
