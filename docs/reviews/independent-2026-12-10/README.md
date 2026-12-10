# Independent candidate checkpoint — 2026-12-10

The owner explicitly requested independent review before the first product pilot.
Original factory candidate: bbec457adeaa894e5f078af959ef54fd18823d85.
Corrected factory head: 05c0aed41915f8effe08b038cc1993a68a9d9e1d.
Pilot protection head: 99ff09040006c0487100f268c8bb3e0b74513f41.
Root implemented the changes; three separate workers performed the checks.

| Scope | Original result | Corrected-head result |
| --- | --- | --- |
| Mechanical review | [Changes Requested: P2 M1](factory-mechanics-review.md) | [PASS; 61 tests and 74 independent cases](factory-mechanics-recheck.md) |
| Instructions and packaging | [PASS within scope](factory-role-review.md) | [PASS; role bytes unchanged](factory-role-recheck.md) |
| Independent QA | [Changes Requested: P2 QA-1](factory-independent-qa.md) | [PASS; own negative probes reject malformed inputs](factory-independent-qa-recheck.md) |

M1 and QA-1 independently identified the same issue: coordinator stage handoff
used raw identity equality and truthy evidence while final gates used stricter
validation. The fix shares normalized identity and typed evidence validation.
The original failed reports are retained, not overwritten with a pass.

No local blocking finding remains at the corrected source head. Candidate roles
may be used in the supervised pilot after that pilot's readiness. This is not a
blind baseline comparison, complete professional acceptance, hosted CI evidence,
fresh provider-event validation, publication approval or merge approval.

The linked reports are original worker outputs. Temporary probe/log paths refer
to the executing session; verdicts, exact revisions, reproduced cases and command
outcomes are retained in these reports. No private source, Lyra text or raw
provider dumps are included. Subsequent code changes require new-head review.

Next: ENG-7 Job Search pilot, with foundation ENG-8 followed by Backend ENG-9 and
Frontend ENG-10, then separate review/QA. ENG-4 remains open for measured role
acceptance; ENG-6 retains the live PR-event check and ENG-5 native launch remains
unresolved. No new PR or merge was performed by this checkpoint.
