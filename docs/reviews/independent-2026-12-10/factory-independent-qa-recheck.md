# Independent QA recheck — corrected coordinator

Date: 2026-12-10 UTC. Worker: `/root/qa_factory`; implementer: `/root`.
Factory head: `05c0aed41915f8effe08b038cc1993a68a9d9e1d`.
Pilot head: `99ff09040006c0487100f268c8bb3e0b74513f41` (unchanged).
Original report: `/tmp/factory-independent-qa.md`; original finding QA-1 is
preserved there against factory bbec457, not retroactively changed to a pass.

## Verdict

**PASS for the bounded local remediation/coordinator checks. QA-1 is resolved.**
No open blocking local QA defect was found in this recheck. Starting the approved
supervised application pilot is supported once its own technical readiness is
recorded. This does not close external provider verification, publish a release,
mark ENG-4 Done, or certify professional role performance.

## Independent reproduction and controls

Fresh isolated clones were checked out at the exact heads above. The original
QA-authored malformed probes were rerun without using the new production tests
as the expected-result oracle. All six previously accepted cases now return
errors with no role handoff, dispatch or remote write:

- Space-padded current worker matching the implementation identity.
- Space-padded review worker matching the implementation identity.
- Numeric review worker.
- Whitespace-only review worker.
- Whitespace-only review evidence.
- Numeric test evidence.

A valid distinct-worker QA Testing control still returns qa-engineer with no
errors. Valid merge and done attestation controls still pass. The stale/future
snapshot, conflicting claimant, wrong issue/repository/head, exact implementer
and unknown-state negatives still reject. Missing/blank/whitespace/non-string
or implementer QA identities still fail both final gates.

Source inspection confirms coordinator stage checks now use the same normalized
worker identity and quality-evidence validation functions as the final gate.
The changed role and skill files are byte-identical between bbec457 and 05c0aed;
this code fix does not imply a new role behavior evaluation.

## Commands and outcomes

| Check | Result |
| --- | --- |
| Factory `python3 scripts/check.py` | Exit 0; 61 tests |
| Pilot `python3 scripts/check.py` | Exit 0; 13 tests |
| Independent QA probe script | Exit 0; explicit result assertions passed |
| Actual CI first-step shell, approval unset/false/true | Exit 1 / 1 / 0 |
| Root and both template workflow schema checks | No errors |
| Factory and pilot `publication_guard.py --revision HEAD` | Exit 0; no findings |
| Isolated pilot synthetic private-path runner check | Exit 1 before application tests |
| Isolated pilot staged pre-commit hook check | Exit 1 |
| Selected six-role installation | Exit 0; canonical links resolve |
| Local Lyra source hash versus provenance | Match; no source mutation performed |
| Installed role pack Lyra non-distribution | Pass; external dependency, no copied skill |
| Role/skill diff between reviewed factory heads | Empty |

Recheck artifacts are in `/tmp/factory-independent-qa-recheck-gyhquuzw`:
`probes.json`, `ai-software-factory-check.txt`, `factory-pilot-check.txt`.
Probe source: `/tmp/qa-factory-probes.py`. It uses synthetic inputs and isolated
copies only. Original probe outcomes remain in the original evidence directory.

## Remaining limits and next action

The initial independent provider reads confirmed ENG-4 In Progress/not completed,
ENG-2 Done, pilot PR 1 merged at 6c6defd, and factory PR 2 merged at bdd24f6.
No new provider writes, fresh PR-event exercise or hosted candidate run occurred
in this recheck. Those external acceptance checks remain not-run, not passed.
The helper validates supplied attestations; it cannot authenticate their truth.

No baseline/candidate model-output comparison, separate application feature,
browser acceptance or full workforce competency evaluation was performed here.
Proceed with the bounded local Job Search pilot under existing owner authority,
using separate current-head review/QA for its deliverables. Keep automatic
provider transitions and paid integrations outside that initial local slice.

No source workspace or remote state was edited by this QA worker. No active
implementation claim is held. Next actor: parent coordinator/BA/Tech Lead for
application readiness and the independently assigned product implementation.
