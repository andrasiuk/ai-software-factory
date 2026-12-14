# Operating guide

## Start a request

Start a new factory conversation with an unqualified request to use PM, or
explicitly select a role in English/Russian. The selected role/version persists
until an explicit change. Mentions and role-edit targets do not change it. Follow
[selection and recovery](ROLE_SELECTION.md), including the missing-PM path for
application packs. This is separate from task routing and does not launch workers.

Owner describes the desired outcome and boundaries. Business Analyst reads the
product docs and current Linear context, clarifies blocking questions and writes
requirements/stories with acceptance criteria. Owner reviews business scope.
Architect resolves significant design choices; Tech Lead prepares executable
tickets and records Definition of Ready. PM preserves approved priorities.

Launch the selected role manually with its issue URL, exact repository and
environment. Example: `$factory-fullstack-developer` plus the current ready
ticket. If skill discovery is stale, explicitly read its `SKILL.md` and linked
contract/prompt. A label or status alone is not a launch mechanism.

For owner-requested coordination, use PM in [session coordinator mode](COORDINATOR.md).
The coordinator assembles current context and proposes the next role. To launch
a worker, the PM needs explicit owner authorization and host support.

## Direct the PM

PM 1.3.0 interprets the owner's request as text, whether typed or transcribed.
The conversation role, coordinator setting and current work mode are separate.
Specify the work and its stopping point in ordinary language.

| Example | Work mode and effect |
| --- | --- |
| “How would you approach this?” | Discuss. Evaluate with read-only access. |
| “Draft the tickets. Hold off on creating them.” | Plan. Return drafts and dependencies for review. |
| “Create the agreed Atlas tickets.” | Plan with a write instruction. Verify the target and duplicates, create the approved missing tickets, and verify each issue's actual project. |
| “Take DEMO-42 to a verified PR. Stop there.” | Execute. Check the agreed scope and readiness, then deliver to the requested point. |
| “Where did we stop?” | Status. Report the last verified outcome and next step using read-only access. |
| “Continue.” | Resume. Refresh live facts and recover one verified run from this conversation with its existing limits. |
| “Stop all work on DEMO-42.” | Stop. Issue no further actions for the run and report the status of operations already started. |

Use the last direct correction in the request. Quoting another person's merge
instruction grants no authority. The PM asks one concrete question when a choice
would change the authorized action and reuses a single verified target. Approve a
concrete merge separately after the exact PR revision and evidence are presented.

## Develop and hand off

Read live state/dependencies/current claimant. Record and read back the claim.
Open the correct task branch; isolate concurrent work. Implement approved scope,
run the task's relevant tests and update docs. Create the linked PR with actual
head commit and evidence. Release/transfer the claim with a next action.

An independent reviewer checks the current implementation; QA verifies every
acceptance criterion. Failures return to Changes Requested. Fixes invalidate
old review/QA evidence, which must be renewed. Present the concrete PR/head and
evidence to the owner for merge approval. After an explicit decision, record
its exact PR and revisions using the private merge approval template. After
an observed merge, reconcile Linear to Done.

Use the [portable handoff](../templates/reports/handoff.md) and
[Run reference rules](COORDINATOR.md#portable-handoffs). The recipient should be
able to identify the next action from the packet and its sources without prior
conversation history. Check access to mandatory inputs before claiming work.

## Read and report tool results

Start from the exact ticket, repository paths and pending action. Read the
affected sections at their current revision. Expand the read when a dependency,
failure or unresolved decision requires more context. Use the
[role reading map](README.md) to locate those sources.

Record a check's command, environment, tested revision, exit code, criterion IDs
and evidence link. Report incomplete output as truncated, an unexecuted check
as not run, and prior-head results as stale. Preserve the observed exit code
even when the displayed output is incomplete. Keep full diagnostics privately
and provide a sanitized reference. If the result of a write is uncertain,
check for the existing operation with [Run v1](COORDINATOR.md#recover-an-interrupted-run-offline)
before any retry.

## Local preflight and evidence

`python3 scripts/gates.py ready evidence.json --context current-context.json`
checks readiness using evidence v2 and a separately verified task context. Use
`review` or `qa` to check entry into those stages, `ready_to_request_merge`
to ask for the owner's decision, and `done` for approval, merge and
reconciliation. The deprecated `merge` alias only checks readiness.
Pass the current context
with each operative command. Use `python3 scripts/gates.py history archived-v1.json`
to inspect legacy evidence. See [the v2 contract](SDLC.md#evidence-v2-and-historical-inspection)
and [the evidence template](../templates/reports/gate-evidence.json).
For one owner-approved operation, refresh GitHub and Linear facts and run
`authorize_merge` with `--merge-approval` pointing to the separate private
receipt. Verify the base and head again at the existing operator call. Send
the plan's original expected head on the SHA-aware route. A conflict requires
a new read and decision check. See the [operator preflight](GITHUB_WORKFLOW.md#validate-one-owner-authorized-merge).

Local preflight checks supplied attestations. Remote URL authenticity, Linear
status enforcement and GitHub main protection remain external controls.

`python3 scripts/check.py` validates factory files and runs offline tests. In a
generated app it runs actual app tests and rejects an empty suite. Record command,
exit code, environment and current commit; don't infer success from file presence.

## Recover from failure

For missing tools/auth, stop remote operations and retain local drafts. Resolve
access through interactive login; never send credentials. After an uncertain
write, search/read back before retry. Two bounded read retries are enough before
reporting a blocker. Do not create recursive agent handoffs.

For failed checks, attach reproducible evidence, assign a bounded fix and retest.
For conflicting claims, stop concurrent edits and ask PM/owner to resolve. For
stale instructions, update the canonical prompt via Lyra, version the change and
install a reviewed pack; don't edit generated copies or weaken gates.

## New application and maintenance

Use the bootstrap command in the setup guide; create a separate public remote
and Linear Project. Replace project-specific draft content and record approvals.
Keep only selected managed skills; local edits cause update refusal. Before an
instruction update, review the source commit, run checks, then inspect the app
diff and commit the new manifest. Use a reviewed rollback PR for the managed files and manifest; preserve unrelated
work and project tooling. Follow [controlled adoption](RELEASES.md).

Recheck changing provider limits before hosted use. Maintain current canonical
docs, dated evidence and unresolved owner actions in the report. Never describe
manual launch or untested integrations as full autonomy.
