# Independent QA — pre.4 routing and local security instructions

Date: 2026-12-10 UTC. Worker: `/root/qa_factory`; implementer: `/root`.
QA Engineer 1.2.0 with shared contract 1.1.0.
Exact factory head: `99ea2a240d9f5e46dfb92c4f8c0684ae4750cb0f`.
Compared with preceding source `7837ad33` and checked out the exact candidate
in an isolated local clone. No source workspace, remote state or application
was edited. No delegation was performed.

## Verdict

**PASS WITH A NONBLOCKING DOCUMENTATION FINDING** for the requested instruction,
packaging and deterministic-routing QA scope. No blocking mechanical defect was
found. Current summaries should be synchronized before publication (QA-P3-1).
This verdict does not certify application security, Docker behavior, professional
role effectiveness, baseline/candidate model performance or live delivery.

## QA-P3-1 — current status summaries still describe pre.3

Locations at the exact candidate head:

- `docs/IMPLEMENTATION_REPORT.md:3` still calls the version 1.0.0-pre.3.
- `docs/IMPLEMENTATION_REPORT.md:46` and `:56` describe Backend/Frontend and
  seven roles as 1.1.0 and the other roles/shared contract as 1.0.0.
- `docs/IMPLEMENTATION_REPORT.md:216` still describes seven 1.1.0 candidates.
- `docs/PLAN.md:19`, the current phase-4 row, still describes seven 1.1.0 candidates.

The registry, role wrappers and updated AGENT_ROLES correctly declare pre.4:
Architect/Full-stack/DevOps 1.1.0; BA/PM/TL/Backend/Frontend/Reviewer/QA 1.2.0;
Prompt Engineer 2.0.0; shared contract 1.1.0. The entry README directs readers to
the implementation report for current status, so leaving conflicting summaries
makes the changed shared security baseline and role scope unclear to a resuming
worker. Update those current summaries or label old snapshots as historical;
preserve actual historical evidence. This does not invalidate the verified pack.

## Acceptance observations

| Requested property | Independent observation | Result |
| --- | --- | --- |
| Repository checks | Frozen candidate check script completed 61 tests; structure, versions and relative links passed | PASS |
| Complete role pack | All 11 roles installed; 24 managed files; canonical role and shared-contract bytes match source, wrapper links resolve, manifest digests match | PASS |
| Minimal packs | Separate single-role Architect, Full-stack, PM and Backend installations each contain four managed files; same portable shared security contract and correct local links | PASS |
| Managed conflict handling | Synthetic customization in isolated Architect pack caused update refusal; every file remained unchanged by refused update | PASS |
| Version consistency | Registry, role headers and wrapper metadata agree; factory pre.4 and contract 1.1.0 are distributed | PASS |
| No Security Engineer | Registry retains exactly 11 existing role IDs; no added security role | PASS |
| Actual authority unchanged | Registry fields other than versions are identical to the preceding source, including tools, enabled state and permission descriptions | PASS |
| Lyra unchanged and external | Existing installed skill SHA matches recorded provenance; full pack lists external dependency, no tested pack copies Lyra | PASS |
| Explicit implementation routing | Full-stack, Backend, Frontend and DevOps each produce the selected role for a valid ready snapshot; no dispatch or remote write | PASS |
| Unsupported implementation role | Architect and a nonexistent security-engineer role are rejected as developer selections | PASS |
| Analysis route | Helper still routes Analysis to BA, even when supplied Architect as implementation_role; matches the documentation's explicit limitation | PASS |
| Declared unresolved design/security | architecture_ready=false and a declared unresolved access blocker each stop the proposed implementation handoff | PASS |
| No automatic security judgment | An arbitrary extra security annotation is not independently enforced; documented helper only trusts declared readiness/quality attestations | Expected procedural limitation |
| Application scope | Candidate delta contains 39 factory instruction/document/template files; no runtime helper, test or application source delta | PASS for candidate scope |
| Current summary consistency | Implementation report and plan current row retain old role/version summaries | QA-P3-1 |

## Instruction and template inspection

Architect explicitly owns material trust/interface/design decisions and preserves
accepted routine design; it does not invent requirements or approve its own ADR.
Full-stack is restricted to bounded UI/API/persistence outcomes and preserves
separate review/QA. PM coordinates; TL selects the implementation role using
component/complexity evidence. The coordinator guide explicitly says the helper
does not infer architecture, complexity or security from ticket prose.

The shared contract carries applicable local/API/Docker controls into every
selected pack. Responsibility is distributed across existing BA, Architect, TL,
implementation roles, DevOps, Reviewer, QA and PM. The technical-task template
captures controls, owners, expected checks and exceptions; handoff/review/QA/PR
and project-SDLC templates retain pass/fail/not-run and runtime-versus-configuration
distinctions. There is no claim that copying these templates enforces Docker
settings or grants additional privileges.

These are editorial consistency observations, not executed model-output scenarios.
Security checks remain procedural: the helper does not parse a security checklist
or inspect a container. A failure/not-run result must be represented truthfully
in declared blockers and quality attestations by the accountable roles. The
negative probe for an unmodeled annotation confirms this documented boundary,
not an automatic security enforcement feature.

## Commands, exit codes and artifacts

- Local clone and detached checkout at exact candidate: exit 0.
- `python3 scripts/check.py` in frozen clone: exit 0; 61 tests.
- `python3 /tmp/factory-pre4-probes.py`: exit 0. Independent assertions covered
  five selected packs, hashes, links, version metadata, managed conflict refusal,
  authority/roster preservation, Lyra integrity and explicit routing/refusal cases.
- Installer `install(...)` API for all five packs: successful completion; no
  files written outside isolated temporary targets. Managed-conflict case raised
  the expected ValueError before modifying any file.
- `python3 scripts/publication_guard.py --revision HEAD`: exit 0, 163 files,
  zero findings. No outgoing history or publication approval is implied.
- `git diff 7837ad33 HEAD -- scripts tests`: empty. Runtime helper and tests
  did not change in this instruction candidate.
- Frozen clone `git status --porcelain`: empty after checks/probes; pack probes
  used sibling temporary directories, not the frozen source.

Evidence directory: `/tmp/factory-pre4-qa-j0lmnlc4`.
Normal checks: `checks.txt`. Probe receipt: `probes.json`.
Probe source: `/tmp/factory-pre4-probes.py`.

## Coverage limits and handoff

No application browser/API/Docker, network exposure, vulnerability advisory,
image/runtime security or provider transition test was executed. No paid call,
cloud deployment, external message or remote write occurred. No Job Search files
were opened or changed; this report assesses the factory delta, not the current
state of another worktree. Source inspection and packaging cannot prove that a
model follows the new role instructions on a real product task.

Next actor: root coordinator for the minor summary correction and the separate
independent instruction-review verdict. Preserve candidate status and the owner's
Job Search pause. Publication and merge retain their own exact-tree/current-head
evidence and owner authorization requirements. No active implementation claim is
held by this QA worker.
