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
It assembles current context and proposes the next role; it does not dispatch
workers or grant merge authority.

## Develop and hand off

Read live state/dependencies/current claimant. Record and read back the claim.
Open the correct task branch; isolate concurrent work. Implement approved scope,
run the task's relevant tests and update docs. Create the linked PR with actual
head commit and evidence. Release/transfer the claim with a next action.

Use the [compact handoff](../templates/reports/handoff.md) and
[source/recovery rules](COORDINATOR.md#launch-packet-and-recovery). Link canonical
requirements by revision and criterion ID; include failures, unknowns, claim
readback and one accountable next action. Check that a new authorized recipient
can resolve the mandatory sources without this chat. A changed head, requirement
or claim requires fresh reads and invalidates affected evidence.

An independent reviewer checks the current implementation; QA verifies every
acceptance criterion. Failures return to Changes Requested. Fixes invalidate
old review/QA evidence, which must be renewed. Present the concrete PR/head and
evidence to the owner for merge approval. After merge, reconcile Linear to Done.

## Local preflight and evidence

`python3 scripts/gates.py ready evidence.json` checks readiness attestations.
Use `merge` for review/QA readiness and `done` for approval/merge/reconciliation.
See `templates/reports/gate-evidence.json`. The template is intentionally failing
until filled with real data. Local preflight does not authenticate remote URLs,
claim truth, enforce Linear status or technically protect GitHub main.

`python3 scripts/check.py` validates factory files and runs offline tests. In a
generated app it runs actual app tests and rejects an empty suite. Record command,
exit code, environment and current commit; don't infer success from file presence.

## Bounded reads and tool results

Start with the exact ticket, repository paths and question. Use `rg --files` to
locate files, then targeted `rg -n` searches and relevant line ranges. Expand only
when a dependency, contradiction or missing decision requires it. For example,
from this factory root:

```sh
rg -n '^## (Definition of Ready|Claims and handoff)' docs/SDLC.md
sed -n '19,35p' docs/SDLC.md
git show 97c2b8d3f2d81baa244a6647f6b388a104e326ce:docs/SDLC.md
```

The range is an excerpt at that revision, not the whole required gate policy;
relocate the section after edits and load any required surrounding content. The
immutable reference makes the example reproducible; live decisions still use
current applicable rules. `rg` exit 1 means no match, while an error such as a
missing file remains a failure, not evidence that no rule exists.

Discover each connector's actual schema. Select explicit fields and a small page
size when supported. For a known Linear issue, a useful first read requests
`id`, `url`, `description`, `updatedAt`, `status`, `assignee` and `relations`;
the description carries criteria/readiness. Fetch dependencies and claim comments
as separate scoped reads. For comments, request a bounded page, inspect
`hasNextPage` and follow the returned cursor until the relevant claim/release
history is complete. If a safe bound is reached first, report incomplete claim
coverage and stop the dependent claim; never infer no claimant from one page.
Selected-out fields and unrequested pages are unknown, not null or absent.

Batch only independent read-only calls and inspect every result, including
partial failures. For example, reading a known ticket and its known repository
head may be batched. Discovering its dependencies must finish before fetching
unknown dependency IDs. Keep mutations, dependent operations, approvals and
adaptive follow-ups sequential: read target → authorized write → readback →
next dependent action. On timeout, read/search for the intended write before any
retry. Reuse the shared contract's maximum two transient-read retries; denied
writes and authorization, cost or ambiguous-target errors stop affected work.
Do not disable integrations or add an output-filter service to reduce output.

Choose a bounded output size that preserves the necessary evidence. A truncated
tool result is incomplete even if its visible tail looks successful. Retrieve
the omitted relevant range/page or inspect the full artifact before concluding;
do not rerun an unknown write to obtain prettier output. Keep needed full
diagnostics in an access-controlled private artifact outside the checkout, never
in tickets or Git. Do not collect secrets or environment dumps. Publish only a
sanitized summary with source/revision, command, exit code, coverage, failures,
unknowns and an authorized evidence retrieval route or reproduction command.

For example, a **synthetic** result summary can say: `head=<full checked SHA>;
check.py exit 1; AC-2 failed: stale head accepted; SEC-1 not-run; full diagnostic
artifact retained privately; next: fix AC-2 and rerun required checks`. An output
cap must never turn that into "checks passed" or erase SEC-1's missing coverage.
If the artifact is inaccessible to the recipient, label that evidence gap and
provide reproducible sanitized inputs. Configured checks and observed runs remain
separate; these examples make no performance or token-savings claim.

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
