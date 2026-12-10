# Handoff report

Keep one compact packet. Resolve each required source before handoff; reference
canonical requirements by revision and criterion ID instead of copying them.
An inaccessible source is a blocker for dependent work, not permission to guess.

## Identity and scope

- Issue ID/URL; observed issue revision (for example, `updatedAt`) and UTC read time.
- State before/after; worker/session ID; selected role ID and prompt version.
- Repository URL; task branch; base and exact full head commit; dirty changes, if any.
- Conversation checkpoint reference; registry and selected contract/prompt/skill
  paths with immutable revision or verified hashes. Keep private checkpoint paths
  out of public packets. A new worker makes its own authorized role selection;
  a resumed worker verifies its retained checkpoint.
- Approved scope and criterion IDs; covered IDs and remaining gaps.
- Execution profile proposed (FAST/STANDARD/DEEP, or not recorded) and short
  rationale; see the target's applicable profile guidance. Requested model/effort
  and other settings separately from actually observed model/effort/settings,
  client/surface/version, observation source/time and unknowns. Include tools,
  fixture repository/commit/case when evaluating, and verified role pins above.
  Profile labels do not change authority or prove settings took effect.

## Sources and authority

- Canonical ticket/requirements, approval/readiness evidence, accepted decisions,
  dependencies and affected source/test paths. For each, give a resolvable URL or
  repository-relative path, section and revision; record read time for live data.
- Applicable instructions, documentation entry point and current plan checkpoint;
  required security/cost/SDLC sources in the target. An index is a route to required
  content, not a substitute for reading it. No previous chat should be necessary.
- Implementation-role rationale; design reused/needed; applicable security IDs,
  control owners/checks and justified exceptions, linked to the canonical ticket.
- Authorized tool/write scope and approval still needed. A packet grants no new
  authority. Application sources use the target's local pinned pack and manifest.

## Results and limits

- Result and artifact links (including PR when available); configured versus
  observed runtime behavior separately.
- Each check: command/scenario, environment, tested head, exit code (or N/A when
  not run), pass/fail/not-run, criterion IDs and evidence reference. Identify any
  checked working-tree changes; do not attribute them to the unchanged base commit.
- Failures, contradictions, defects, blockers, risks and unknowns, including
  missing sources, truncated/incomplete results and mandatory checks not run.
  Keep full diagnostics privately when needed; publish only sanitized evidence.
- Profile escalation, if any: diagnosed cause, requested change, attempt/time
  bounds and every failed/interrupted/corrective attempt. Link reviewed ENG-13
  usage aggregates and coverage limits when measured; otherwise mark not-run.
  Keep tokens/cache, context use, subscription allowance and API cost distinct.

## Claim and next action

- Claim released/retained, by whom, why and UTC readback time; live assignee and
  conflicting claims, if any. Release does not automatically claim for a successor.
- One next accountable role and self-contained action with inputs, expected
  deliverable and gate to satisfy; no automatic worker launch.

Before acting, refresh ticket/dependencies/claims/head and verify required sources.
Changed requirements invalidate affected readiness/acceptance; changed commits
invalidate review/QA; changed claims invalidate the permission-to-proceed snapshot.
Resolve missing context or conflicts before dependent work. Unknown write outcomes
require readback before retries. Preserve the target's existing retry and SDLC gates.
