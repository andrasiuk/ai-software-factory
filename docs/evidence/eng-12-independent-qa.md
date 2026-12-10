# ENG-12 independent QA

Worker: `eng12_qa` (separate from implementer `eng-12-local-author`).
Role: QA Engineer 1.2.0. Date: 2026-12-10.
Target: `andrasiuk/ai-software-factory`, branch `codex/eng-12-persistent-role-selection`.
Verified head: `c97095cc40fc4c46bbf46ffb34e50efd392d9969`.
Read-only QA; no repository or application edits, remote writes or delegation.
Live issue observation: Analysis, no assignee/delegate, no comments/active claim,
no blocking dependency; ENG-4 is related. Local scope is owner-authorized independent QA.
Local QA claim released with this report; it is not a Linear state transition.

## Decision

Changes requested for Q1. Full acceptance additionally blocked by unrun fresh
Codex conversational behavior. No Ready to Merge or Done verdict is issued.
Draft publication authorization is separate from acceptance and merge approval.

## Finding Q1 — Boolean schema values accepted

Severity: low correctness defect, affecting schema validation (AC-4/SEC-1).
`scripts/select_role.py` compares version values using ordinary equality at
registry selection_version, application manifest schema_version and conversation
checkpoint schema_version. Python treats True as 1, so invalid JSON Boolean
versions are accepted as numeric version 1. No privilege expansion was observed.

Reproduction at the verified head:

1. Load the factory registry and set `selection_version = True`;
   `registry_errors(registry)` returns `[]`.
2. Install a synthetic PM-only pack in a temporary directory, change its manifest
   `schema_version` to `True`; `resolve(target)` still selects PM.
3. Set the returned checkpoint's `schema_version` to `True`;
   `resolve(target, current=checkpoint)` retains PM.

Expected: malformed version types fail closed, matching the existing gate
helpers' numeric-type discipline. Use exact integer checks and add regressions
covering these three locations. Retest the corrected commit and refresh review.

## Commands and observed results

- `python3 scripts/select_role.py --select QA`: exit 0; QA Engineer 1.2.0,
  selected contract/prompt/skill only; no dispatch or remote write.
- `python3 scripts/check.py`: exit 0; 81 tests passed, including existing
  installer/coordinator/gate/publication regression tests.
- `python3 scripts/publication_guard.py --revision c97095cc40fc4c46bbf46ffb34e50efd392d9969`:
  exit 0; 181 files, zero findings.
- Independent standard-library fixture probes: exit 0; checked expected role IDs
  for the seven owner-example alias decisions plus Russian QA; an app pack without
  PM refused default/PM/owner/unknown/ambiguous choices; QA checkpoint retained;
  resolver left all fixture bytes unchanged; modified pinned prompt was refused.
- Byte comparison against base `5f7663f810ba33390b463f6243e4aa7bacd24f2a`: exit 0;
  shared contract and all 22 existing operational prompt/skill files unchanged.
- Q1 reproduction: exit 0; all three invalid Boolean schema values accepted,
  confirming the defect rather than a passing negative test.

## Acceptance matrix

| Criterion | Status | Evidence and limitation |
| --- | --- | --- |
| AC-1 Seven examples and bilingual selection | Partial / model behavior not-run | Exact-alias/default results pass. Natural-language intent recognition in fresh local Codex sessions was not executed. |
| AC-2 Explicit change versus mentions/quotes/edit targets | Partial / model behavior not-run | Contract inspection and helper negative tests pass; actual multi-turn model behavior not-run. |
| AC-3 Persistence, compaction, session isolation | Partial / model behavior not-run | Independent checkpoint retention and no shared-file mutation pass. Fresh desktop session isolation and compaction recovery not-run. |
| AC-4 Missing/disabled/ambiguous roles and malformed state | Fail | Normal role refusal tests pass; Q1 malformed Boolean schema acceptance remains. |
| AC-5 Pinned app versions and missing PM | Pass offline | Suite legacy-version/manifest/hash checks plus independent PM-absent/tampered-prompt fixture probes pass; no fallback or installation occurred. |
| AC-6 Owner-only exclusion and existing roles | Pass offline | Installer/coordinator regressions pass; independent missing-owner resolution and 23-file byte comparison pass. |
| AC-7 Faithful source/Lyra authoring | Separate semantic review | Independent Code Reviewer reports source fidelity accepted; QA does not relabel that review as its own semantic comparison. Provenance/structure checks pass. |
| AC-8 Verification/honest exact-head evidence | Pass for this QA run | Actual commands and limitations above; no publication/merge or application changes performed by QA. |
| SEC-1–3 | Partial / Q1 correction required | Negative pins/paths/pack boundaries and exact-tree scan pass. Q1 schema strictness fails. Prompt rules remain procedural, not isolation. |

## Behavioral environment limit and next action

The parent observed the local Codex Snap launcher failing both normally and outside
the sandbox before a model session started. This QA worker has no supported fresh
desktop-chat/compaction harness within its read-only scope and did not repair host
configuration, spawn recursive agents or substitute a paid API. The present QA
worker and exact-alias tests are not evidence of fresh desktop session behavior.

Next role: DevOps Engineer corrects Q1; independent Code Reviewer and QA recheck
that exact commit. Then execute the documented fresh local conversation matrix
on a functioning desktop surface and retain separate pass/fail/not-run evidence.
The original and draft remain private; neither is included in this report.


## Corrected-head QA recheck

Rechecked head: `b66c102a878b7291c73528f19fcb30ba56db3ed4`.
Same independent QA worker `eng12_qa`; clean checkout before and after read-only
verification. Inspected the complete resolver/test correction relative to the
initially reviewed head. The change requires exact integer types for registry
schema/selection versions, manifest schema and checkpoint schema.

- `python3 scripts/check.py`: exit 0, **82 tests passed**.
- Independent standard-library probe: exit 0, **20 malformed-type cases refused**:
  Boolean true/false, numerically matching float, numeric string and null at each
  of registry schema, registry selection, application manifest and checkpoint.
  A valid integer checkpoint still retains PM. These probes are independent of
  the new repository regression test.
- `python3 scripts/publication_guard.py --revision b66c102a878b7291c73528f19fcb30ba56db3ed4`:
  exit 0, 182 files, zero findings.
- `git status --short`: empty, no QA checkout changes.

Q1 is **fixed and independently retested** at this head. There are no remaining
observed offline functional defects. AC-4 and SEC-1 schema typing now pass; all
previously passing offline coverage remains passing in the 82-test suite.

### Updated acceptance matrix

| Criterion | Corrected-head status |
| --- | --- |
| AC-1 | Exact-alias/default checks pass; fresh natural-language model cases not-run |
| AC-2 | Contract and negative helper checks pass; actual model activation/mention/edit-target behavior not-run |
| AC-3 | Offline checkpoint retention/isolation pass; actual fresh-chat isolation, multi-turn persistence and compaction not-run |
| AC-4 | PASS offline, including independently retested Q1 invalid schema types |
| AC-5 | PASS offline, pinned app/missing-PM/legacy/hash suite |
| AC-6 | PASS offline, owner exclusion and existing installer/coordinator regressions |
| AC-7 | Source semantic acceptance remains the separate Code Review result; QA provenance/structure checks pass |
| AC-8 | PASS for this exact-head QA run; recorded actual results and limits |
| SEC-1–3 | PASS for scoped offline validation and publication scan; procedural authority controls are not claimed as runtime isolation |

Corrected-head QA verdict: **offline verification passed; full acceptance remains
pending** because AC-1–AC-3 fresh local Codex behavioral coverage is not-run. This
is not a Ready to Merge or Done verdict. Next action is the functioning-desktop
conversation matrix from the handoff; do not waive those criteria merely because
Q1 is fixed or draft publication is authorized. Local QA claim released.
