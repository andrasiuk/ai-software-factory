# Pilot report

Date: 2026-12-10. **Local rehearsal verified; live integrated pilot Blocked.**
Local identifier `PILOT-LOCAL-001` is not a Linear issue. A draft remote PR and
passing hosted run now exist. Real Linear tracking ENG-2 and child ENG-3 were
created after the local implementation; no merge or Done transition occurred.

## Target and evidence

Separate local repository:
`$PILOT_ROOT`.
Branch: `feature/PILOT-LOCAL-001-branch-slug`.
Base: `2559d5bd9c2b6b77c61e0d5d0b417eacee38c6b7`.
Previously reviewed head: `d171ea19382174b0d71f29a86e970b12f8814aaf`.
Current source head: `3dbbce8459bc9288034043168977f448fab95b90`.
Current published head: `635a2b4ac0911421d78cbb8ead68e0d19278b419`.
Independent review and QA were refreshed for this exact source/tree; both passed.
QA repeated AC-1–AC-12, the intentional failure and rejection by both synthetic
gates. The final normal suite passed all 13 tests, worktree unchanged.
See [final QA evidence](pilot/evidence/final-qa/QA_FINAL_REPORT.md).
The review's P3 stale publication status was fixed in README/project metadata;
no implementation/test/requirements file changed. Reviewer recheck closed P3.
Tree: `26add3cf939afc767918b2b4cacfd175a1f88b9a`.
The GitHub connector
import preserved each source tree exactly; commit identities differ because
GitHub authored the imported commits. The original local history was retained.
Anonymous fetch and `git diff --exit-code HEAD origin/feature/PILOT-LOCAL-001-branch-slug`
confirmed identical files (exit 0). See [commit mapping](pilot/evidence/github-publication.json).
Demo: Python standard-library ASCII branch-slug function and CLI.

- [Requirements](pilot/REQUIREMENTS.md) and [self-contained ticket](pilot/TICKET.md).
- [Architecture/readiness](pilot/TECHNICAL_SPEC.md).
- Developer report in the pilot repository: `docs/DEVELOPMENT_REPORT.md`.
- [Independent code review](pilot/CODE_REVIEW.md).
- [Independent QA](pilot/QA_REPORT.md) and [raw run record](pilot/evidence/qa-run.json).

## Actual requested-step outcomes

| Step | Actual result | Live integration status |
| --- | --- | --- |
| 1 Business requirement | PILOT-BR-001 recorded | Local artifact verified |
| 2 Business Analyst launch | Separate `/root/pilot_analysis` session used factory skill | Manual operation verified |
| 3 Linear issue via connector | ENG-2 created/read/updated/commented; ENG-3 child and dependency read back | Verified after local implementation; chronology retained |
| 4 Technical specification | Pure function/CLI contract accepted by root Architect/Tech Lead | Local artifact verified |
| 5 Decomposition | BA → technical readiness → Developer → independent review → QA | Manual local sequence verified |
| 6 Definition of Ready | Local demo scope, repo, branch, runtime and no conflicting worker checked | Original rehearsal predates live issue; current live acceptance awaits Cloud |
| 7 Delegate Codex | Separate `/root/pilot_developer` session actually implemented | Manual operation, not Codex Cloud/native delegation |
| 8 Task branch | Created/read back locally and on GitHub | Published with identical source tree |
| 9 Implementation | branch_slug.py and usage documentation | Implemented and verified locally |
| 10 Automated tests | 13 normal tests passed locally and in hosted validate job | [Run 48490502081](https://github.com/andrasiuk/factory-pilot/actions/runs/48490502081) succeeded; [log excerpt](pilot/evidence/hosted-actions.txt) |
| 11 Pull Request | [Draft PR 1](https://github.com/andrasiuk/factory-pilot/pull/1), read back open/unmerged | Implemented; draft is not Ready to Merge |
| 12 PR/Linear link | ENG-2 has a native PR review card after the PR title/body update | Linking verified; Blocked preserved; merge events untested |
| 13 Independent review | `/root/factory_review` passed exact head; 13 tests and 2,001 reference comparisons | Local commit-diff review; no GitHub approval |
| 14 QA acceptance | `/root/pilot_qa` directly verified AC-1–AC-12 | Local acceptance verified |
| 15 Defect/failure handling | Deliberate wrong expectation exited 1; both local gates rejected; unchanged normal tests then passed | Local negative test; no remote bug ticket |
| 16 Ready to merge | Draft PR and green hosted CI exist | Current source review/QA passed; real Linear/Cloud readiness remains |
| 17 Approved merge | Not requested/performed; owner must approve actual PR/head | Blocked |
| 18 Linear status update | ENG-2 and ENG-3 moved to Blocked with previous state recorded; no Done | Blocked |

## Negative scenario and its limits

The isolated test intentionally expected `fix--login-bug` instead of the required
`fix-login-bug`. The runner returned **exit 1, one failure**. A clearly labelled
synthetic evidence fixture injected that observed failed-test result into the
local attestation validator. `merge` and `done` each returned **exit 1** with
only `tests: passing result required`. Corresponding synthetic passing controls
returned 0, isolating the failed-test condition.

All synthetic issue, PR, approval, merged and Linear fields are fictional control
inputs, not real provider activity. This verifies local gate logic only. It does
not prove provider-enforced rejection or substitute for live end-to-end testing.
No intentionally failing test was added to the normal pilot suite.
Afterward the unchanged 13-test normal suite passed. No implementation defect was
fabricated; real infrastructure defects and fixes are in the separate review.

The retained [QA protocol](pilot/evidence/qa_protocol.py), fixtures and raw outputs
make the observation reproducible against the recorded pilot head. The reviewer
and QA were independent of the Developer; claims were released at handoff.

## Resume the real pilot

Reuse ENG-2 and ENG-3, the published candidate and draft PR. Native PR linking
and status preservation on metadata update are verified. Direct Cloud candidate/
instruction checks and the desktop/manual fallback passed. Reconcile native
environment discovery and remaining acceptance, obtain current review/QA, then
request approval for the concrete merge.
Only after an observed merge and acceptance may the coordinator reconcile Done.
Preserve the local rehearsal chronology and record live results separately.

## Current published checkpoint

Final independent reviewer: `/root/factory_review`, PASS source `3dbbce8459bc9288034043168977f448fab95b90`.
Final independent QA: `/root/pilot_qa`, PASS same source; all AC-1–AC-12 repeated.
Hosted run [48492613437](https://github.com/andrasiuk/factory-pilot/actions/runs/48492613437)
completed success for published `635a2b4ac0911421d78cbb8ead68e0d19278b419`.
Both source/tree mapping and prior review/QA records are preserved.
This is functional acceptance plus GitHub publication evidence, not live Linear/Cloud acceptance.

## Linear verification after app restart

[ENG-2](https://linear.app/aliaksei-andrasiuk/issue/ENG-2/deliver-and-accept-the-ascii-branch-slug-pilot-through-the-live)
is the real tracking issue, with full functional criteria and remaining live gates.
Child ENG-3 tracks Cloud instruction/delegation verification and blocks ENG-2.
Create/read/update/comment and relationship readbacks succeeded; the existing
PR title/body now references ENG-2, and the issue has a PR attachment. This is
now native linking: after the organization installation and PR metadata update,
Linear displayed a review card and linked activity. Existing candidate head is
unchanged. Both ENG-2 and ENG-3 are Blocked with blocked_from recorded. Seven
shared views and all target states are verified. Direct Cloud candidate and
instruction verification passed 13 tests; native Linear delegation failed twice
before launch. Desktop/manual fallback is verified; see [Cloud evidence](CLOUD_VERIFICATION.md).
No Done or approved merge is asserted.
