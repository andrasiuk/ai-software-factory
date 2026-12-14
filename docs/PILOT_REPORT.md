# Pilot report

Date: 2026-12-10. **Manual-route pilot accepted and merged; ENG-2 Done.**
The owner approved public head `245366378935c810cb0a01dc86ed4a08f0a3b8ea`.
Pilot PR 1 merged at `6c6defd6e21c05dcef4de776f5334ca5a3322437`; the reviewed
tree is `87e7f080422f5673a75d25081beee42df8d35c05`. Hosted run
48511927925 passed. Live GitHub and Linear readback on 2026-12-10 confirmed
the merge and Done state. ENG-5 retains the native-launch defect.

The separate [ENG-42 local rehearsal](#eng-42-local-managed-application-rehearsal) appears below.

The sections below preserve earlier implementation and pre-merge checkpoints.
Their draft/Ready to Merge language is historical, not the current task state.
New remediation changes require fresh evidence and owner merge approval.

## Historical implementation evidence

Separate local repository:
`$PILOT_ROOT`.
Branch: `feature/PILOT-LOCAL-001-branch-slug`.
Base: `2559d5bd9c2b6b77c61e0d5d0b417eacee38c6b7`.
Previously reviewed head: `d171ea19382174b0d71f29a86e970b12f8814aaf`.
Earlier source head: `3dbbce8459bc9288034043168977f448fab95b90`.
Earlier published head: `635a2b4ac0911421d78cbb8ead68e0d19278b419`.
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

## Historical pre-merge requested-step outcomes

| Step | Actual result | Live integration status |
| --- | --- | --- |
| 1 Business requirement | PILOT-BR-001 recorded | Local artifact verified |
| 2 Business Analyst launch | Separate `/root/pilot_analysis` session used factory skill | Manual operation verified |
| 3 Linear issue via connector | ENG-2 created/read/updated/commented; ENG-3 child and dependency read back | Verified after local implementation; chronology retained |
| 4 Technical specification | Pure function/CLI contract accepted by root Architect/Tech Lead | Local artifact verified |
| 5 Decomposition | BA → technical readiness → Developer → independent review → QA | Manual local sequence verified |
| 6 Definition of Ready | Local demo scope, repo, branch, runtime and no conflicting worker checked | Original rehearsal predates live issue; direct Cloud and manual fallback later verified |
| 7 Delegate Codex | Separate `/root/pilot_developer` session actually implemented | Manual operation, not Codex Cloud/native delegation |
| 8 Task branch | Created/read back locally and on GitHub | Published with identical source tree |
| 9 Implementation | branch_slug.py and usage documentation | Implemented and verified locally |
| 10 Automated tests | 13 normal tests passed locally and in hosted validate job | [Run 48490502081](https://github.com/andrasiuk/factory-pilot/actions/runs/48490502081) succeeded; [log excerpt](pilot/evidence/hosted-actions.txt) |
| 11 Pull Request | [Draft PR 1](https://github.com/andrasiuk/factory-pilot/pull/1), read back open/unmerged | Published; draft remains pending owner decision, independent gates recorded separately |
| 12 PR/Linear link | ENG-2 has a native PR review card after the PR title/body update | Linking verified; Blocked preserved; merge events untested |
| 13 Independent review | `/root/factory_review` passed exact head; 13 tests and 2,001 reference comparisons | Local commit-diff review; no GitHub approval |
| 14 QA acceptance | `/root/pilot_qa` directly verified AC-1–AC-12 | Local acceptance verified |
| 15 Defect/failure handling | Deliberate wrong expectation exited 1; both local gates rejected; unchanged normal tests then passed | Local negative test; no remote bug ticket |
| 16 Ready to merge | ENG-2 is Ready to Merge at published head 2453663 | Current independent review/QA and hosted CI pass; manual route verified |
| 17 Approved merge | Not performed; owner must approve current PR/head | Awaiting owner |
| 18 Linear status update | ENG-3 Done against approved factory merge; ENG-2 Ready to Merge, not Done | Read back; pilot merge still required |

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

## Historical pre-merge resumption instructions

Reuse ENG-2 and pilot PR 1. Current independent review/QA and hosted CI passed
at the source/public tree below. Native PR linking and direct Cloud/manual
verification are established; native launch remains separately blocked in ENG-5.
Obtain explicit owner approval of the concrete pilot head before changing draft
status and merging. Only after the observed approved merge may ENG-2 become Done.
Preserve the original local rehearsal chronology.

## Earlier published checkpoint

Final independent reviewer: `/root/factory_review`, PASS source `3dbbce8459bc9288034043168977f448fab95b90`.
Final independent QA: `/root/pilot_qa`, PASS same source; all AC-1–AC-12 repeated.
Hosted run [48492613437](https://github.com/andrasiuk/factory-pilot/actions/runs/48492613437)
completed success for published `635a2b4ac0911421d78cbb8ead68e0d19278b419`.
Both source/tree mapping and prior review/QA records are preserved.
This is functional acceptance plus GitHub publication evidence, not live Linear/Cloud acceptance.

## Earlier Linear verification checkpoint

[ENG-2](https://linear.app/aliaksei-andrasiuk/issue/ENG-2/deliver-and-accept-the-ascii-branch-slug-pilot-through-the-live)
is the real tracking issue, with full functional criteria and remaining live gates.
Child ENG-3 tracks Cloud instruction/delegation verification and blocks ENG-2.
Create/read/update/comment and relationship readbacks succeeded; the existing
PR title/body now references ENG-2, and the issue has a PR attachment. This is
now native linking: after the organization installation and PR metadata update,
Linear displayed a review card and linked activity. Existing candidate head is
unchanged. Both ENG-2 and ENG-3 are Blocked with blocked_from recorded. Seven
shared views and all target states are verified. Direct Cloud candidate and
instruction verification passed 13 tests; native Linear delegation failed three times
before launch. Desktop/manual fallback is verified; see [Cloud evidence](CLOUD_VERIFICATION.md).
No Done or approved merge is asserted.

## Historical manual-route pre-merge checkpoint

The third actual mention after the owner's restart failed before launch;
ENG-5 preserves the native defect. The master task permits the tested manual
route. ENG-3 was manually reconciled Done against its criteria and the earlier
owner-approved factory PR 1 merge at `f524c5ba2bfe1073277766228931a79367a44b9b`.
Its dependency was removed; readback confirmed ENG-2 has no remaining blockers.

Independent review found three personal paths and stale pilot integration prose.
The seven-file documentation correction removed those paths from current files,
refreshed metadata and marked old rehearsal records historical. No application,
test, runner or managed prompt bytes changed. Retained old history was not
rewritten and is not certified clean; no Support request was sent.

- Source: `52e65dbb680f969088034d4e6cbc5c02eead1e85`.
- Public head: `245366378935c810cb0a01dc86ed4a08f0a3b8ea`.
- Identical tree: `87e7f080422f5673a75d25081beee42df8d35c05` (fetch and zero diff).
- Independent Code Reviewer `/root/security_review`: PASS, both P2 findings resolved.
- Independent QA `/root/security_qa`: PASS; fresh 13 tests, exit 0. AC-1–AC-12
  retained after byte comparison; AC-12 was not reexecuted for this docs-only change.
- Current-tree and new-commit history scans: exit 0, zero findings, 31 files.
- Hosted [validate run 48511927925](https://github.com/andrasiuk/factory-pilot/actions/runs/48511927925): success, job `149032092217`.
- Linear readback: ENG-2 **Ready to Merge**, ENG-3 **Done**, ENG-4 **Backlog**,
  ENG-5 **Blocked**. No active implementation claim; pilot PR 1 remains draft/unmerged.

See [checkpoint receipt](pilot/evidence/manual-acceptance.json) and
[independent QA report](pilot/evidence/manual-acceptance-qa.json).
Next actor: owner for approval of pilot PR 1 at the public head above. Factory
PR 1 approval does not cover this pilot or the new documentation follow-up.
All eleven professional prompts remain provisional under ENG-4 regardless of
the small pilot's result. The integrated MVP is not claimed fully accepted.

## ENG-42 local managed-application rehearsal

[ENG-42](https://linear.app/aliaksei-andrasiuk/issue/ENG-42/f15-rehearse-the-managed-application-pilot-locally) was rehearsed on 2026-12-14 using Factory
commit `2de5067169144cdc8680e52a6a1016e379f72252`, tree
`233c318559a45c3818f0f05ad7ce8fd680458aaf`. The app ran locally. Its
ticket, draft PR, and CI provider observations were simulated. The Factory PR for
this report is a separate deliverable.

| Criterion | Observed outcome |
| --- | --- |
| F15-LOCAL-AC01 | The sanitized text fixture “Export only selected rows to CSV” and one task, `F15FIX-1`, were recorded before development. The owner made zero text corrections. Fixture Scope v1 has SHA-256 `f05cad7831e4cafeb82557e308a5d9a63cb7a707aebc9cbec2000a711aa4d81d`. The task was linked to synthetic draft PR 1 on `codex/f15fix-1-selected-csv`. Its base was `6209e03647d059d9d2d13ceebd723501d5f5f3f1`, tree `ed0a58a6af095a8dbab69797206914797cdf49b0`. |
| F15-LOCAL-AC02 | Actual local Full-stack Developer 1.1.0, Code Reviewer 1.2.0, QA Engineer 1.2.0, and a fresh Project Manager 1.3.0 used pins from the installed pack. The fresh PM used one portable handoff and a fresh local provider readback. F12 returned `reuse_verified_object` for the same draft and recovered the existing assignment. Final independent Code Review and QA passed at `86af5ca22a0f73f41d00f366cbc71d16f062eb82`, tree `7faf617004c88d9141d6dcd827cc535cf80ea223`. QA independently passed original row order and exclusion, UTF-8 CSV round-trip, and the header-only empty selection. |
| F15-LOCAL-AC03 | Independent review at `6ef964eea0ade995e8b643b99d4f7444e538be84` reproduced the selected-row defect. Source `a,b,c` with selection `c,a` exported `a,b,c` instead of `a,c`. The probe exited 1. F13 recorded Changes Requested and held promotion. One correction added the missing regression and advanced the same draft's head. A replay of the initial CI evidence at the corrected head was held as unverified. Its fresh check suite ran three tests, exit 0. F13 returned `owner_merge_decision` with the draft still open. The ledger recorded one issue, one draft PR, one PR head update, zero app merges, and zero real provider writes. |
| F15-LOCAL-AC04 | A separate app generated by the exact pre.4 Factory commit was migrated to managed and rolled back. The dry run left the checkout unchanged. Rollback restored the five-role order, absent legacy profile, original manifest, and all 12 managed files. The full 30-file byte-hash inventory matched the expected result including later product, data, and settings changes. A second rollback was a no-op. |

The fresh app's F09 verification returned verified provenance for the six-role
managed pack. Its digest was
`da0e0d20c560c7d682d798a283a7c1bba41e3e2c12a6b3a5e199669cbbc21e4b`.
F13 recorded launch intents. The PM then launched the local roles and
read back their actual results. The app check used `python3 scripts/check.py --approved-pack "$APPROVED_PACK"`
at each app head. The first run passed two tests. The independent probe caught
the defect those tests missed. The simulated CI adapter bound each local check
result to its corresponding fixture head. No hosted application job ran.

For rollback, the historical Factory revision was
`a5c1627977d8d93841bf65643d44cdb91e83b762`, tree
`1e5e8e9405f35dc9f56d62dfa896c8049a41c8bf`. The old app's base was
`e654c3088e979053c656fe8b5c30abb3c4416403`, tree
`c88ad5ae665db0d51a1f492a9e59e2471783486f`. The later product and data commit was `d27e67faee52669108f55e7729fc1b77214fcf7d`. The pre- and post-rollback
manifest SHA-256 was
`ced2b352031949f3c889be3a8cd845534789243244ff6dd3415a0f889d6010c6`.
The current F09 verifier confirmed restored integrity. The pre.4 manifest
has no provenance pin.

Live F15 acceptance still requires an explicitly authorized test application
and Linear project. That route must verify actual issue-to-PR linking, hosted
CI at the reviewed head, and provider readback after a fresh session. Native
provider launch and post-merge reconciliation were outside this rehearsal.
The rehearsal left existing applications, provider projects, and package releases unchanged.
