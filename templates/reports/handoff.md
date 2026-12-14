# Portable handoff

Write a short view of the [ticket-linked Run v1 record](../../docs/COORDINATOR.md#recover-an-interrupted-run-offline)
and independently verified facts. Keep requirements and approval evidence in
their canonical sources. The recipient selects their own role and verifies the
sources and live gate before acting.

## Run and task

- Ticket URL/ID, observed revision and UTC read time. Run locator/revision and
  last verified UTC observation. State before/after.
- Verified repository, task branch, exact base/head and linked PR. Approved Scope
  v1 digest, affected criterion IDs, stop point and remaining correction rounds.
- Role ID/version and selected pin reference. Current worker/claim reference and
  readback time. For engineering, link the role/design rationale and applicable
  security criteria, checks and justified exceptions.

## Evidence and limits

- Link required sources by section and immutable revision or observed time.
  State which criterion or action needs each source. Name missing sources and
  the resulting hold.
- Link the result and verification artifacts. For each check keep criterion ID,
  command, execution environment, exact tested head, exit code if observed,
  outcome (pass, fail, not run or unknown), and evidence reference. Mark
  truncated output and stale evidence explicitly. Keep configured behavior
  separate from observed results.
- Record remaining criteria, defects and uncertainty. Keep logs, credentials,
  private Run inputs, approval records and conversation checkpoints outside
  the packet.

## Next action

Give one accountable role, the next permitted action, its required sources and
expected result. State the affected hold or approval needed and whether the
claim was released or retained. The packet supplies no authority or launch.
