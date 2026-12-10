# Independent QA — factory remediation and coordinator

Date: 2026-12-10 UTC. Worker: `/root/qa_factory`; implementation worker: `/root`.
Role: QA Engineer 1.1.0, shared contract 1.0.0. Bounded read-only QA assignment;
no implementation claim, source edit, remote write or delegation was performed.

## Exact scope and verdict

- Factory: `bbec457adeaa894e5f078af959ef54fd18823d85`.
- Pilot: `99ff09040006c0487100f268c8bb3e0b74513f41`.
- Each was cloned locally into an isolated temporary directory and checked out
  detached at the exact SHA. Negative fixtures and installation changes were
  confined to those copies. No source workspace files were modified.

**CHANGES REQUESTED for coordinator acceptance.** Local F2/F3/F4 mechanics pass,
and current task/merge summaries were independently checked. One reproduced P2
validation defect remains in the coordinator's review/QA phase checks. These
checks do not dispatch or mutate provider state, which limits immediate impact,
but their successful verdict incorrectly describes invalid evidence as ready
for independent acceptance.

## QA-1 — P2: coordinator accepts invalid independent-review evidence

Location: `scripts/coordinate.py:80`, `scripts/coordinate.py:85`,
`scripts/coordinate.py:87`, at the factory SHA above.

Start with a valid synthetic QA Testing snapshot containing a current matching
head, ready requirements, passing tests/review, no claim conflict and distinct
implementation/review/QA worker identities. Independently authored probe data
was used rather than importing the existing tests' fixture.

Each of the following single changes should prevent a qualified independent
handoff but returned `action=independent_acceptance`, `role=qa-engineer` and
`errors=[]`:

1. Current worker equals implementation worker after trimming surrounding spaces.
2. Review worker equals implementation worker after trimming surrounding spaces.
3. Review worker is whitespace-only or the number 42.
4. Review evidence is whitespace-only.
5. Test evidence is the number 42.

The local merge/done gate correctly rejects missing, blank, non-string and
trim-equivalent implementation QA identities. Coordinator stage checks duplicate
weaker logic: raw equality for worker identity and truthiness for evidence.
The discrepancy can produce a false handoff despite the stronger final gate.
This is not a claim that arbitrary worker strings authenticate independence;
consistent validation of the declared contract is still required.

Requested correction: use a consistent nonempty-string identity/reference
validator and normalized identity comparison in the coordinator's Code Review
and QA Testing stages; add regression cases for the reproductions above.
Recheck both valid distinct-worker control and invalid cases at the new head.

## Acceptance matrix

| Criterion | Observation | Result |
| --- | --- | --- |
| F1: unfinished role work not Done | Independent Linear read: ENG-4 In Progress, completedAt null | PASS for current task state |
| F1: effective PR automation disabled | Root's configuration receipt inspected; this QA did not independently inspect browser settings or trigger a fresh PR event | NOT RUN for effective event behavior |
| F2: pilot public-content scan before tests | New synthetic home-path fixture caused runner exit 1 and no application tests started | PASS |
| F2: staged hook scans staged bytes | Same fixture staged only in isolated pilot; pre-commit hook exit 1 | PASS |
| F2: migrated scanner and normal behavior | Scanner bytes match central source; normal 13-test suite exit 0 | PASS |
| F3: QA identity required | Missing, empty, whitespace, numeric, implementation and space-padded implementation identities rejected at both merge/done; valid distinct identity accepted | PASS |
| F4: CI approval missing/false | Actual first shell step exits 1 for unset/false, 0 for true | PASS locally |
| F4: required job does not skip | Root and both template workflows pass schema checks and have unconditional jobs with fail-closed first step | PASS locally |
| F4: hosted candidate behavior | New candidate not published; no new hosted run performed | NOT RUN |
| F5: accepted pilot state | Independent Linear read: ENG-2 Done; GitHub pilot PR 1 merged at 6c6defd6e21c05dcef4de776f5334ca5a3322437 | PASS |
| F5: factory documentation merge | Independent GitHub read: PR 2 merged at bdd24f68fc2725e77d245de64e6b7026048b3776 | PASS |
| Coordinator: stale/future snapshot, conflict, wrong issue/repo/head, direct implementer and unknown state | Each targeted synthetic case returned errors, no dispatch/write | PASS |
| Coordinator: whitespace-equivalent identity and malformed prerequisite evidence | Invalid cases accepted as independent_acceptance | FAIL, QA-1 |
| Coordinator: no side effects | Inspected implementation; proposals contain dispatch=false and remote_write=false; no provider write/dispatch path | PASS within code scope |
| Role-pack portability | Installed six selected roles into isolated app; wrappers and canonical prompts present, install exit 0 | PASS for packaging |
| Lyra unchanged/non-distribution | Existing installed skill hash equals provenance; selected pack includes external dependency but no Lyra skill copy | PASS |
| Professional role performance | No baseline/candidate model-output comparison or product task evaluated in this QA | NOT RUN |

## Commands and evidence

- `python3 scripts/check.py` in frozen factory: exit 0, 59 tests.
- `python3 scripts/check.py` in frozen pilot: exit 0, 13 tests.
- `python3 scripts/publication_guard.py --revision HEAD` in each frozen clone:
  exit 0, 155 factory files / 34 pilot files, no findings.
- `python3 /tmp/qa-factory-probes.py`: exit 0; writes actual probe outcomes to
  `/tmp/factory-independent-qa-wnvth5_1/probes.json`. The script completing does
  not mean every acceptance observation passed; QA-1 cases are explicitly
  recorded as accepted incorrectly.
- `python3 scripts/install_skills.py --target <isolated-app> --roles
  backend-developer frontend-developer project-manager code-reviewer qa-engineer
  prompt-engineer`: exit 0; canonical links resolve, Lyra not bundled.
- Read-only Linear `get_issue` for ENG-4/ENG-2 and GitHub `get_pr_info` for pilot
  PR 1 and factory PR 2: succeeded with the state/SHAs listed above.
- Raw normal-suite outputs: `ai-software-factory-check.txt` and
  `factory-pilot-check.txt` under the temporary evidence directory above.

## Pilot start boundary and handoff

The ordinary local tests, publication protections and bounded manual operation
support starting a supervised local application pilot **after QA-1 is corrected
and rechecked**, subject to the separate application's Definition of Ready.
Preparing its BA/Tech Lead ticket can proceed independently. Do not treat this
report as Ready to Merge, a merge approval, hosted CI proof, effective PR-event
proof, professional role certification, or permission for paid services.

Next role: Developer for QA-1, then this independent QA worker for the new exact
head. Parent coordinator retains issue ownership. No active implementation claim
is held by this QA worker.
