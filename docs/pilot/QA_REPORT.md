# Independent pilot QA report

Date: 2026-12-10, Europe/Warsaw. **Local acceptance verified.**
This is a local rehearsal, not the live integrated pilot or merge approval.

## Identity, claim and target

- QA worker: `/root/pilot_qa`; QA Engineer prompt `1.0.0`.
- Implementation worker: `/root/pilot_developer`; test-runner correction by `/root`.
- Independent reviewer: `/root/factory_review`; [Pass for QA](CODE_REVIEW.md).
- Local ticket: `PILOT-LOCAL-001` (not a Linear issue).
- Repository: `$PILOT_ROOT`.
- Branch: `feature/PILOT-LOCAL-001-branch-slug`.
- Reviewed and tested head: `d171ea19382174b0d71f29a86e970b12f8814aaf`.
- Claim started UTC: `2026-12-10T06:10:48Z`.
- QA execution: `2026-12-10T06:12:23.624003+00:00` to `2026-12-10T06:12:25.637314+00:00`.
- Developer/reviewer claims were released before QA; pilot worktree was clean.
- Head and clean worktree were read back after QA and remained unchanged.
- QA did not modify any pilot source, test, documentation or commit. Python
  bytecode writes were disabled for QA subprocesses and module import.

Environment: Python 3.14.4 on Linux x86_64. Standard library only;
no network, external service, credentials, production data or paid API used.

## Acceptance matrix

The normative criteria are in [requirements](REQUIREMENTS.md), with the same
contract committed in the pilot's `docs/BUSINESS_REQUIREMENTS.md`.
All twelve criteria were executed; none is marked passed from developer claims.

| Criterion | Observed result | Status |
| --- | --- | --- |
| AC-1 | Function and CLI return `fix-login-bug` for `Fix Login Bug` | Pass |
| AC-2 | Function and CLI return `api-v2-health` for mixed spaces/punctuation | Pass |
| AC-3 | `Café — API` returns `caf-api` | Pass |
| AC-4 | `İ TEST` returns exactly `test`, without an introduced `i` | Pass |
| AC-5 | 60 uppercase A characters yield exactly 48 lowercase a characters | Pass |
| AC-6 | 47 a characters followed by space+b yield exactly 47 a characters, no trailing hyphen | Pass |
| AC-7 | Empty, whitespace, punctuation and Cyrillic-only inputs each raise the specified ValueError; CLI exits 2, empty stdout, exact error stderr | Pass |
| AC-8 | Valid CLI exits 0, stdout `fix-login-bug\n`, empty stderr | Pass |
| AC-9 | `-- "-Fix Login"` exits 0, stdout `fix-login\n`, empty stderr | Pass |
| AC-10 | Missing/extra arguments each exit 2, empty stdout, nonempty usage/error stderr | Pass |
| AC-11 | All successful criterion outputs match the specified ASCII grammar and length 1–48 | Pass |
| AC-12 | Isolated wrong expectation actually fails with exit 1; synthetic merge/Done gates reject it; unchanged normal suite passes afterward | Pass (failure-handling criterion) |

Raw observations, arguments, streams and exits for every CLI case are retained
in [qa-run.json](evidence/qa-run.json). The reproducible independent protocol is
[qa_protocol.py](evidence/qa_protocol.py). From the central factory root run:

```bash
python3 docs/pilot/evidence/qa_protocol.py
```

The protocol expects the recorded pilot head, uses a disposable `/tmp` directory
for the deliberately failing test, and leaves the pilot unchanged. It writes
only its central evidence files. It does not update any provider state.

## Normal suite and negative scenario

| Execution | Exit | Actual result |
| --- | --- | --- |
| `python3 scripts/check.py` in pilot, before negative scenario | 0 | 13 tests passed |
| Isolated `unittest` expecting `slugify("Fix Login Bug") == "fix--login-bug"` | 1 | 1 test run, 1 intentional failure |
| `python3 scripts/check.py` in pilot, after negative scenario | 0 | 13 tests passed, unchanged implementation |
| `python3 -m unittest discover -s tests -v` in pilot, afterward | 0 | 13 tests passed |

The intentional failure was **not** relabelled as a passing functional test.
Its failure is the expected observation for AC-12. The incorrect expectation
was never inserted into the normal suite; no product defect was fabricated.

Evidence: [normal before](evidence/normal-before-output.txt),
[negative source](evidence/negative_test_source.py.txt),
[raw negative output](evidence/negative-test-output.txt),
[normal after](evidence/normal-after-output.txt),
[direct unittest after](evidence/normal-unittest-after-output.txt).
The raw negative output records the temporary command/path actually executed;
that temporary directory was cleaned up. The retained source/protocol recreates it.

## Failed-test gate verification — synthetic local fixture only

[Pass-control fixture](evidence/synthetic-pass-control.json) and
[failed-test fixture](evidence/synthetic-failed-test.json) are prominently marked
**SYNTHETIC**. Their issue, PR, approval, merge and Linear fields are fictional
control inputs, including an `example.invalid` URL. They are **not** evidence
of a real issue, approval, merge or Done status. The actual pilot commit and
observed test exits are the only live execution facts used by these controls.

The failed fixture differs from the control only in the `tests` object:
`passed` comes from the actual intentional test's nonzero exit, and its evidence
reference identifies that run. Other fields are populated synthetically to
isolate this one gate condition rather than failing merely because no PR exists.

From the central factory root the recorded gate commands are:

```bash
python3 scripts/gates.py merge docs/pilot/evidence/synthetic-pass-control.json
python3 scripts/gates.py done docs/pilot/evidence/synthetic-pass-control.json
python3 scripts/gates.py merge docs/pilot/evidence/synthetic-failed-test.json
python3 scripts/gates.py done docs/pilot/evidence/synthetic-failed-test.json
```

| Gate input | Merge gate | Done gate |
| --- | --- | --- |
| Synthetic passing control | Exit 0, passed true | Exit 0, passed true |
| Actual failing test embedded in synthetic fixture | Exit 1, passed false | Exit 1, passed false |

Both rejected runs returned exactly `tests: passing result required`, with no
other rejection reason. This verifies failed-test rejection in the local
attestation validator. The validator does not authenticate evidence or enforce
GitHub/Linear state; no stronger guarantee is claimed.

## Decision and handoff

No implementation defect or unmet local acceptance criterion was found at the
recorded head. All AC-1–AC-12 have direct QA evidence, and the normal tests pass
again after the deliberate failure. **Local implementation verified.**

Live Ready to Merge/Done and integrated MVP acceptance remain **Blocked**:
no real Linear issue/MCP lifecycle, private remote PR/link, native/Cloud event,
hosted CI evidence, concrete owner merge approval or actual merge/reconciliation
has been performed. No external status was changed by QA.

Claim released at `2026-12-10T06:12:25.637314+00:00`. Next accountable role: coordinator
`/root` to preserve this evidence and continue external setup. After access is
available, execute the real pilot at its actual issue/PR/head. Any implementation
change requires renewed review and QA. This report does not authorize a merge.
