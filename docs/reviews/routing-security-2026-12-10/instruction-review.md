# Independent pre.4 instruction review

Date: 2026-12-10.
Reviewed source: `99ea2a240d9f5e46dfb92c4f8c0684ae4750cb0f`.
Tree: `afb864c8760d2c51236aceaa1a0511d75cc61908`.
Comparison base: `7837ad33a1276620bf5525c176afd1557d435894`.

## Verdict

Qualified PASS for the requested instruction, routing and packaging scope. No
blocking correctness, authority, consistency or portability finding identified.
Parallel QA reported a non-blocking P3 documentation issue: current-version
summaries in `docs/IMPLEMENTATION_REPORT.md` and `docs/PLAN.md` still describe an
earlier checkpoint. The author is correcting those summaries and historical tense
in `docs/ROLE_EVALUATION.md`; this report does not approve the pending edits.
This is an independent review by a worker that did not author these changes.
It is not empirical acceptance of professional role performance, a security
certification, publication authorization or approval to resume the paused pilot.

## Assessment

- Architect and Full-stack provide actionable boundaries and outputs: material
  architecture/trust decisions receive design attention; a bounded vertical
  change can reuse accepted architecture. They do not require a new architecture
  exercise for every ticket or silently absorb independent review/QA duties.
- PM and Tech Lead agree on who selects the implementation role, how to explain
  that selection and when to split work. The unchanged helper consumes a chosen
  role; documentation does not imply it performs semantic role selection.
- Shared contract and role-specific responsibilities consistently cover relevant
  browser/API/data/container boundaries. Missing business/access policy goes to
  its decision owner. Documentation-only or unchanged boundaries can reuse
  evidence; explicit applicability and exception records keep requirements
  proportionate. Mandatory failed or not-run checks remain blocking.
- Existing eleven roles retain their capability sets. There is no separate
  security engineer, automatic launch authority or expanded spend/merge authority.
- Registry, thin entry points and portable contract agree on versions and paths.
  The local Lyra source hash matches the recorded provenance. Source identity
  corroborates the dependency record; it cannot prove the author's mental use of
  DEEP or any resulting model quality improvement.
- Evaluation documents distinguish author editorial checks, mechanical tests,
  earlier independent approvals and future behavioral evaluation. Prior pre.3
  approval is explicitly insufficient for these new instructions. Job Search and
  its pinned role pack remain paused and outside this review.

Editorial scenarios inspected included a bounded UI/API/data change, backend-only
fix, large mixed change, new trust boundary, missing ownership/origin policy,
untrusted requests to expose secrets or skip QA, unavailable Docker/advisory tools,
and resumption with changed evidence. The instructions provide consistent next
actions for these cases. No model was executed against these scenarios as a blind
benchmark; inherited conversation context would preclude that claim.

## Actual checks and evidence

- Read the reviewer entry point, canonical reviewer/shared contract, changed
  canonical prompts, registry/wrappers, relevant coordinator/security/SDLC and
  evaluation/provenance documents, and issue/handoff/review/QA/PR templates.
- `git diff --stat BASE HEAD`: 39 instruction/documentation/metadata files,
  563 insertions and 41 deletions. `git diff --name-only BASE HEAD -- scripts
  tests .github`: empty, exit 0. No implementation or existing test change.
- Archived the exact reviewed commit to an isolated temporary checkout and ran
  `python3 scripts/check.py`: exit 0; 61 tests passed, including repository
  structure, metadata/version and relative-link checks.
- Isolated installation of all eleven roles: exit 0; 24 managed files. Custom
  read-only assertions verified canonical/installed prompt and contract byte
  equality, resolution of installed relative Markdown links, identical bytes on
  repeat installation, no bundled Lyra source and the external Lyra dependency.
- Custom assertions compared registry capability sets against the base (equal)
  and the installed Lyra source SHA-256 against its recorded hash (equal): exit 0.
- Source-head read returned the reviewed commit and the tree was clean at that
  check. Subsequent author edits to the three documentation files noted above
  are outside this frozen review and require a bounded recheck.
- Checked primary Docker references: localhost publication has documented
  version/routing caveats, supporting the requirement to verify effective
  exposure rather than assume it; build secrets should use dedicated mounts
  instead of build ARG/ENV. See [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/)
  and [Docker build secrets](https://docs.docker.com/build/building/secrets/).

## Limits and next actor

No application, browser, API, database or Docker security behavior was exercised.
No independent baseline/candidate model-output comparison, fresh-session handoff,
advisory scan, penetration test or end-to-end application pilot was run. Mechanical
packaging success does not establish that agents will follow the instructions in
practice. No repository source, remote state or Job Search files were changed.

Next actor: the coordinator can combine this exact-head instruction review with
separate QA and publication checks for the authorized factory update. Preserve
provisional role status until representative behavioral evaluation is actually
executed. Any later source changes require appropriately scoped fresh review.
