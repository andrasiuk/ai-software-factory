# ENG-12 independent Code Review

Reviewer: `eng12_review`, Code Reviewer 1.2.0, separate worker from
`eng-12-local-author`. Date: 2026-12-10.
Repository: `andrasiuk/ai-software-factory`.
Branch: `codex/eng-12-persistent-role-selection`.
Reviewed head: `c97095cc40fc4c46bbf46ffb34e50efd392d9969`.
Compared base: `5f7663f810ba33390b463f6243e4aa7bacd24f2a`.

## Verdict

PASS for independent code and source-fidelity review at the named head.
No actionable correctness, security or maintainability finding was identified.
This is not QA acceptance, Ready to Merge, publication clearance for a later head,
or merge approval. Mandatory fresh-session behavior remains to be demonstrated
by QA. New changes require current-head review/revalidation.

## Scope and independence

The owner explicitly requested separate Code Review and QA sessions. This worker
reviewed the implementation without editing repository files or delegating.
The current Linear issue was read: Analysis, no assignee/delegate, no comments or
active claim, no blocking dependency; ENG-4 is related maturity work. This was a
bounded read-only review under the owner's request, not a remote state transition.
The working tree was clean at intake and final head readback remained unchanged.
The local review claim is released to the coordinator for QA handoff.

Read applicable instructions, README/docs map/plan, accepted ADR 0001, SDLC,
shared contract, review skill/prompt, current ticket, implementation plan,
authoring record and handoff. Inspected new selection code with its callers,
installer changes, validator, tests, registry and instruction entry points.

## Findings and inspected boundaries

No findings. Verified in code and tests:

- Metadata normalizes exact aliases and rejects collisions across scopes;
  canonical IDs, prompt/skill paths and versions are checked.
- Selection is separate from semantic interpretation. Ordinary-turn retention
  requires the conversation checkpoint; the CLI does not falsely claim to own
  conversation state or model intent classification.
- Missing/disabled/ambiguous roles, corrupt manifests, changed pins, unsafe paths
  and instruction symlinks refuse resolution without fallback or state writes.
- Application packs use local registry/manifest versions, including legacy packs;
  owner-only roles cannot be installed or become coordinator implementation roles.
- Selected-body loading is bounded to the shared contract and selected prompt/skill.
  No paid service, agent dispatch, merge or added effective tool permission exists.
- All 23 prior shared-contract and operational prompt/skill files match the base
  byte-for-byte; existing roles are not replaced by the owner role.

## Independent semantic comparison

Read the private original and complete English draft, then compared the canonical
owner-role candidate against the original's meaning across all twelve sections.
No material omission or mistranslation was identified. The nine competency areas,
mission capabilities, Reasonable Best comparison dimensions, engineering principles,
agent patterns/contracts, autonomy limits, six methodology stages, eight Codex task
fields, security/reliability concerns, knowledge verification, technical-partner
style and concise/complex task formats are retained.

Factory-specific additions explicitly bound spending, execution, deployment,
worker launch, independent review and merge authority. These are consistent with
the task's requirement to preserve factory policies, rather than a silent change
to the original strategic profile. The removal of fictional biography implications
preserves professional expectations. The role remains distinct from operational
Solution Architect and outside operational packs/handoffs.

Installed Lyra's source hash matches the recorded provenance. Its instruction-use
claim is documented as editorial authoring, not a separately executed service or
empirical performance guarantee. This reviewer does not infer actual model quality
from source correspondence or structural counts. Original/draft contents and paths
are omitted from this report and remain outside the checkout.

## Reproduced checks

- Isolated `git archive` of the exact reviewed head, followed by local `git init`
  in the temporary checkout: `python3 scripts/check.py` exit 0, 81 tests passed.
- Initial archive-only invocation exited 2 because publication inventory requires
  Git; after initializing the isolated checkout the full check ran successfully.
  The initial refusal is not counted as a pass.
- `python3 scripts/publication_guard.py --revision c97095cc40fc4c46bbf46ffb34e50efd392d9969`:
  exit 0, 181 files inspected, no findings.
- Base-to-head comparison of 23 existing instruction files: exit 0, unchanged.
- Installed Lyra hash comparison against provenance: exit 0, matches.
- Final head/status readback: exact reviewed head, clean tree.

## Remaining limits and next action

Next accountable role: independent QA Engineer 1.2.0. Run the ENG-12 criterion
matrix, including fresh English/Russian activation, multi-turn persistence,
independent-chat isolation and compaction/recovery where supported. These were
not executed by this code reviewer and cannot be substituted with unit tests.
Keep unavailable cases explicitly not-run. Parent reports the local CLI launcher
still fails before startup; this report does not certify fresh desktop behavior.

The owner's subsequent publication authorization can cover the derived candidate;
original/draft remain private. Any publication still needs exact outgoing-history
and staged/tree scans plus separate PR-text inspection. No merge is authorized.

## Independent revalidation — corrected head

Reviewed head: `b66c102a878b7291c73528f19fcb30ba56db3ed4`.
Reviewer: `eng12_review`, Code Reviewer 1.2.0. Date: 2026-12-10.
Verdict: PASS for independent Code Review at this corrected head; Q1 is addressed.

Read the independent QA report and inspected the full delta from `c97095c`.
The fix now requires exact integer types before checking registry schema and
selection version, application manifest schema, and conversation checkpoint
schema. Python boolean/numeric equality can no longer admit those malformed
values. The added regression covers booleans, equivalent floating-point values
and numeric strings at the relevant boundaries. No new code finding identified.

Inspected the authorization/follow-up documents: they accurately distinguish
owner-authorized draft publication from private input disclosure, deployment,
merge and incomplete behavioral acceptance. No source prompt changed, so the
previous independent semantic comparison still covers the identical role bytes;
the current-head code verdict is renewed rather than relying on stale approval.

Reproduced from an isolated archive of this exact head with initialized Git:
`python3 scripts/check.py` exit 0, 82 tests passed.
`python3 scripts/publication_guard.py --revision b66c102a878b7291c73528f19fcb30ba56db3ed4`
exit 0, 182 files, no findings. Re-read shared checkout head and status before
handoff; code review applies only to the named head.

Next role: independent QA revalidation. Fresh local semantic activation,
multi-turn persistence, independent-chat isolation and compaction remain separate
mandatory acceptance evidence; this code-review pass does not resolve them or
authorize merge. Read-only review claim released; no checkout edits or delegation.
