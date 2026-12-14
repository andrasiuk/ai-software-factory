# Session coordinator

The session coordinator implements the manual-first decision in ADR 0001.
The owner authorizes each operation through the existing Factory roles.

## Use

Ask Codex to use `$factory-project-manager` in coordinator mode with the target
repository and issue URL. The canonical PM prompt contains the portable contract;
the skill wrapper remains a pointer. Registry permissions remain advisory.

The coordinator reads the live ticket and relevant repository facts, chooses the
next accountable role, assembles its context, and continues already authorized
work in the session. A different worker is required for independent review/QA.
Starting a worker requires explicit authorization and host support; a generated
packet is not that authorization. Existing manual launch remains the fallback.

```mermaid
flowchart LR
  Request[Owner request] --> Coordinator[PM session coordinator]
  Coordinator --> BA[Business Analyst]
  BA --> Scope[Owner scope decision]
  Scope --> TL[Tech Lead and Architect when needed]
  TL --> Ready[Readiness check]
  Ready --> Dev[Selected developer]
  Dev --> Review[Independent reviewer]
  Review --> QA[Independent QA]
  QA --> Owner[Concrete owner merge approval]
  Owner --> Done[Observed merge and Linear reconciliation]
```

A small task uses the technical ticket directly. A multi-step task can add one
linked execution plan. The coordinator does not rewrite requirements into a
second bespoke prompt. Stable role instructions and current task data stay separate.

## Execution boundary

Read the entire current owner turn before calling a tool that can cause an
effect. In Discuss and Status use read-only inspection. In Plan return drafts
by default. Create agreed tickets only with a direct owner instruction. Verify
the exact repository and Linear workspace, team and project.
Check for duplicates, create each missing agreed ticket and verify its
membership on readback. Hold further writes if the readback mismatches.

For Execute record the verified target, objective, approved scope reference,
permitted writes, worker-launch permission, stopping point and correction
round limit. Reuse an approved limit if available. Track remaining rounds so a
resume cannot restart the counter. Tool read retries follow the shared
contract. Keep one active worker per ticket and require independent Code Review
and QA on the current revision. Preserve a new idea as a plan until scope is
approved. The [owner work modes](OPERATING_GUIDE.md#direct-the-pm) apply even
when a helper returns a technically available next operation.

On Stop, halt new actions for the affected work. Observe operations already in
flight where read-only evidence is available and report unknown outcomes.
Closing, reverting or cancelling requires its own authority. An explicitly
authorized merge still uses the separate [F07 preflight](SDLC.md#ready-to-merge-and-definition-of-done).

## Technical routing before implementation

PM is the owner's delivery contact; Tech Lead owns the implementation-role
recommendation and readiness. BA resolves unclear product behavior. Architect
resolves material design gaps: a new system without accepted architecture,
changed trust/access boundaries, new integrations, significant migrations or
unresolved reliability tradeoffs. Existing accepted design can be reused; the
absence of a new architecture stage needs a short reason, not a new approval.

| Task boundary | Default next implementation role |
| --- | --- |
| UI with accepted API | Frontend |
| Server/API/data behavior within accepted design | Backend |
| Small end-to-end UI/API/persistence outcome | Full-stack |
| Build, CI or local runtime | DevOps |
| Independently complex UI and server work | Separate dependent Frontend/Backend tickets |

Tech Lead records affected components, role/version, rationale, design reused or
needed, dependencies and applicable security checks. PM arranges that handoff and
tracks evidence. Role choice does not authorize parallel work, create a worker,
or change scope. New scope or a design discovery triggers reassessment.

For example, adding one field to an existing form/API/table can be a Full-stack
slice. A server-only validation bug goes to Backend. Adding multi-user ownership
to a single-user application first needs BA/owner requirements and Architect
decisions, then technical decomposition. These are examples, not keyword routing.

This technical selection happens through the role instructions. The helper below
does not infer complexity, choose Architect/Tech Lead from ticket prose or judge
security. Its Analysis route remains a BA handoff; PM must coordinate unresolved
design/readiness work before supplying a ready implementation snapshot.

The optional [adaptive routing advisory](implementation/ENG-45-adaptive-routing.md)
can evaluate explicit task facts and a verified model, reasoning effort and
profile policy before this handoff. Its output carries no execution authority.

## Read-only helper

```bash
# Factory handoff from the Factory checkout
python3 scripts/coordinate.py --factory ../private/factory-snapshot.json

# Verified application handoff from the Factory checkout
python3 scripts/coordinate.py --target ../sample-app ../private/application-snapshot.json

# Same application handoff from the application checkout
python3 ../ai-software-factory/scripts/coordinate.py --target . ../private/application-snapshot.json

# Local role inspection before GitHub or Linear links are available
python3 scripts/coordinate.py --target ../sample-app --inspect-role qa-engineer
```

Copy [the snapshot template](../templates/reports/coordinator-snapshot.json)
outside tracked source and fill it from actual reads. The template intentionally
fails until completed. `evidence` uses the [v2 gate record schema](SDLC.md#evidence-v2-and-historical-inspection) for new engineering decisions.

Required identity/context fields are `issue_id`, `issue_url`, `issue_revision`
(the observed update revision), `observed_at` (timezone-aware ISO timestamp),
`repository`, `worker`, explicit `active_claim` (null when absent), `state` and
`dependencies_clear`. Engineering stages also need a task `branch`, full
`head_sha`, v2 `evidence`, verified `scope_context`, and an explicit
`implementation_role` for developer work. Code Review and QA Testing also need
the prospective actor's `session` alongside its `worker`. The snapshot
`head_sha` must match the verified `scope_context.head_sha`. Populate
`scope_context.task_reference` from an independent read of the task. Its
repository, issue ID, URL and revision must match the engineering snapshot.
Re-read state, claim, scope and head immediately before any actual operation.

Factory mode reads the central registry. Omitting both mode flags retains the
existing Factory command, and a snapshot with an application binding requires
`--target`. Application mode uses only the pinned role pack at the selected
checkout. Both commands with `--target` use the same helper and produce the same
proposal when they identify the same checkout and snapshot. An application
without a PM points to its approved external coordinator when it needs a PM.

For an application handoff, fill `application_binding` in the private operator
snapshot. The operator verifies approval and observation provenance before
supplying these two objects.

| Object | Required fields |
| --- | --- |
| `approved` | `checkout_id` from `select_role.checkout_id` using the canonical checkout root, credential-free GitHub `origin`, stable `target`, and the separately approved SHA-256 `manifest_sha256` of `.factory/manifest.json` |
| `observed` | Stable `target` from live GitHub and Linear reads, `issue_membership` from the actual issue/project/team/workspace read, and `task_reference` from that task read |
| `target` | Numeric GitHub `repo_id`, Linear UUIDs `linear_workspace_id`, `linear_team_id`, `linear_project_id` and `issue_id`, and observed `base_ref` |
| `issue_membership` | The issue's actual stable `issue_id`, `linear_workspace_id`, `linear_team_id` and `linear_project_id` |
| `task_reference` | GitHub `repository` slug, readable Linear `issue_id` such as `TEST-1`, Linear `issue_url` and `issue_revision` |

Use the canonical app checkout; path aliases using symlinks are refused.
The helper checks its exact Git root, fetch and push origin, and the selected
manifest, registry and instruction pins. Engineering proposals also compare
the current checkout head to the attested head and require F03's verified
target and task reference to match the application observations. Application
developer proposals also require the checked-out local branch to match the
snapshot task branch. Switch to that branch before requesting a developer
handoff. Independent review and QA can use a detached checkout at the verified
head. Project display names and the readable issue key can help locate the
right records.
Use stable IDs and actual issue membership for the binding comparison.

Keep actual bindings and snapshots outside the repository. When any live fact
is missing or mismatched, recover the approved binding or use the explicit
local inspection command until the facts can be verified. Inspection checks
local pins and returns role information for that checkout. It cannot issue an
operative proposal.

The helper rejects snapshots older than five minutes, future timestamps,
conflicting claims, wrong repository/issue/head, unresolved readiness and stale
quality evidence. Five minutes is a conservative local freshness limit, not a
lease or proof that provider state stayed unchanged. Review/QA stages reject the
implementation worker and session. QA Testing also rejects collisions with the
recorded reviewer. The same v2 evaluator verifies the approved and freshly
observed Scope v1 at every engineering gate. A changed scope blocks routing
with `scope_changed` and reports changed criterion IDs and other scope fields.
Use `--format text` to display those details and criterion results without JSON.
Ready to Merge routes `owner_merge_decision` through the canonical
`ready_to_request_merge` gate. The default proposal never authorizes a merge
or reads a private merge receipt. After an explicit owner decision, the
operator may use the coordinator's separate offline plan step:

```bash
python3 scripts/coordinate.py snapshot.json --authorize-merge --merge-approval private-merge-approval.json
```

Its Ready to Merge proposal and the
[operator preflight](GITHUB_WORKFLOW.md#validate-one-owner-authorized-merge)
must both pass. Done requires the merge and Linear reconciliation
attestations. Unknown states fail closed. Use `gates.py history` for archived
v1 records.

Output includes the selected role/version, relative instruction paths and pins,
source references and next action. For application and engineering handoffs, the
`source` metadata carries the verified task reference and stable target.
Application proposals keep optional QA reasons in the private QA record and
return the criterion IDs and statuses. Inspection returns no task source.
`dispatch` and `remote_write` are always false. Errors return exit 1. The caller
loads linked documents and criterion content. Application operators invoke the
same helper from the Factory checkout without installing a runtime in the app.

## Launch packet and recovery

Use [the handoff template](../templates/reports/handoff.md) to prepare the next
role. Read and verify required sources before acting on the packet.

On Resume, recover a unique verified run with its original execution boundary
and remaining correction rounds. A new conversation can read the ticket-linked
Run v1 checkpoint and reconcile it without importing the earlier active role or
write authority. A role switch or compaction grants no authority. For multiple
plausible runs, ask one question before acting.

Uncertain writes require readback before retries. Never steal an active claim,
poll forever or convert a timeout to successful completion. The PM reports the
blocked action, its owner and the smallest next step while continuing other
authorized work where the owner's latest boundary permits it.

## Portable handoffs

Use one compact handoff as a human-readable view of the ticket-linked Run v1,
current provider reads and evidence. Link the Run record by its locator,
revision and last verified UTC observation. Extract the exact target, branch,
base/head and linked PR, scope digest and criterion IDs, stopping point and
remaining correction limit. Verify changed facts from their authoritative
sources. Record the actor, role/version, claim and accountable next action.
Use the approved scope and current execution authority from their own sources.

Provide only versioned links and the facts needed for the action. In particular,
keep the private request journal, nonce, provider payloads, private approval
records, credentials, raw logs and prior conversation's role checkpoint out of
the packet. A recipient resolves their own selected pin. They use
[Run recovery](#recover-an-interrupted-run-offline) when appropriate. The handoff
neither changes the checkpoint format nor supplies write approval.

On an unavailable or stale source, name its locator, affected criterion or
gate, and the next accountable read. Leave dependent work held and continue
other authorized work. Keep configured behavior separate from observed results.
Preserve test exit codes, unexecuted checks, truncated diagnostic output,
unknown outcomes and older evidence with their original revision. The
[ENG-41 protocol](implementation/ENG-41-handoff-validation.md) supplies a worked
test packet and exercises a new recipient.

## Recover an interrupted run offline

Keep one discoverable [Run v1 checkpoint](../templates/reports/run-checkpoint.json)
linked from the verified Linear issue, with dated evidence references. The
operator reads the current linked record, rather than a title match, archived
comment or local cache. Keep the conversation role checkpoint separate. Store
only the run boundary, stable identifiers and evidence references in Run v1.
A linked record carries a null `request_id`; the pre-attachment journal stays
private outside Git and provider text.

For the first issue, record a random UUID as `request_id` in that private
journal and leave `target.issue_id` and `issue_key` null. For an issue or comment,
record `intent_fingerprint` before deriving the key. Compute it privately with
`run_recovery.request_fingerprint(kind, intent, private_nonce)`. Keep the random
UUID nonce in the private journal while the operation can require verification.
The normalized issue intent includes the title, description and any other
material fields. The comment intent includes the body. Use the same
normalization on provider readback, removing the exact generated marker line
before hashing. The stable target and comment parent are checked separately.
PR operations use a null fingerprint and verify exact revision and branch.
Pass only the digest to the recovery helper. Keep the nonce, request ID and
source payload in the private workflow.

Use `run_recovery.operation_key(run, kind, sequence)` to derive a stable key. The
provider marker is the exact line `factory-operation-v1:<key>` at the location
chosen by the operator. Publish the marker only, never the request ID. Keep the
same sequence, operation kind and key across retries and new chats. Assign a
new sequence only to a genuinely new approved operation. Record `intent` before
preflight and persist `unknown` before any provider send. Record `confirmed`
with the provider's stable `object_id` only after verified readback. A verified
issue attachment then stores its issue UUID and key and drops the private
request ID. The original issue operation key can still be reconciled in the
linked record. Loss of the pre-attachment identity requires reconciliation.

```sh
python3 scripts/coordinate.py run.json --recover-run provider-read.json
python3 scripts/coordinate.py run.json --recover-run provider-read.json --recovery-mode resume
```

The second file contains private, normalized observations from the operator.
There is no provider adapter in the helper. For a live run use a version 1
object with `providers_verified: true` and a UTC `observed_at` no older than
five minutes. Supply these facts after independent readback:

| Field | Observation |
| --- | --- |
| `repository`, `target`, `linear_workspace_url` | Verified GitHub repository and stable GitHub/Linear target. Match the canonical `https://linear.app/<workspace>` URL from the independently read workspace to the checkpoint. Before first creation verify the workspace, team and project with `issue_id` null. |
| `task` | Exact Linear `issue_key`, canonical `issue_url` on the verified workspace path, current `issue_revision`, `phase` and a `membership` object carrying the read-back `issue_id`, `linear_workspace_id`, `linear_team_id` and `linear_project_id`. Use null only before an issue is attached. |
| `boundary` | Latest `run_id`, `stopped`, `stop_at` and `fix_cycles_used` from the linked record or, before attachment, the private journal. An older copy cannot clear a recorded Stop. |
| `scope_description`, `pack`, `active_claim` | Current Scope v1 description, verified pack profile and SHA-256, and current worker claim or explicit null. Obtain the application pack digest from the verified target manifest, without substituting the Factory registry. |
| `branch`, `head_sha`, `base_sha`, `pr` | Fresh GitHub branch/head and base. Use null branch/head before one exists. If a PR is already known, re-read it by its exact number even if search finds another. `pr` holds `number`, the independently verified linked `issue_id`, `base_repository_id`, `head_repository_id`, `base_ref`, `branch`, `head_sha`, `base_sha` and `test_merge_sha`, or is null when no PR has been verified. |
| `lookup` | The operation `key`, `complete` flag, `definitely_unsent` flag and candidate list. `definitely_unsent` requires positive evidence from the original dispatch journal. A complete search with zero visible objects alone cannot establish it. |
| `pr_evidence`, `quality_evidence`, `trusted_scope_approval` | Optional [F06 provider facts](#read-only-helper), version 2 gate evidence and its separately verified Scope v1 approval. Checks are reported for the current PR identity, head, base and test merge only. |
| `authorization` | Optional receipt for the exact pending action from the trusted owner channel. Bind `target`, `scope_hash`, `pack`, `branch`, `base_sha`, `head_sha`, `operation_key`, `parent_comment_id`, `intent_fingerprint`, `approved_at`, `evidence_ref` and `revoked`. The run checkpoint supplies no approval. |

A candidate has `kind`, the full `marker`, the independently verified `target`,
`object` and `intent_fingerprint`. Recompute the fingerprint for an issue or
comment from its actual provider payload and the private nonce. A copied marker
or metadata digest is insufficient. If the nonce is unavailable or the
provider payload cannot be normalized reliably, hold reconciliation. Use a
null fingerprint for a PR. For issue creation, `target.issue_id` is the candidate
UUID and `object` contains its `issue_key`. For PR creation the object uses the same
fields as `pr`. For comment creation it contains `comment_id` and the verified
`parent_comment_id`, null only for a top-level issue comment. Check the exact
object, membership and explicit relationships at the provider before marking
any candidate as observed. Do not send a loose search result as a verified
candidate. Incomplete searches, multiple distinct results, conflicting result
rows, wrong markers and unexpected relationships hold the operation. An
identical duplicate result row represents the same object. Match by identity,
never by a title, truncated SHA, branch suffix or partial marker.

`reuse_verified_object` identifies an existing artifact. `prepare_operator_recheck`
is a read-only recommendation for a definitely unsent intent with a verified
absence and a separately bound authority receipt. It never schedules a write.
If a send may have occurred, repeated empty searches remain `operation_unknown`.
Fresh head, base, scope, pack, claim or boundary differences have separate hold
reasons. A missing, undecodable or malformed provider read returns
`provider_unknown` and retains `last_verified_at` and the recorded Stop. The
CLI rejects duplicate keys in provider JSON. After Stop, observe any action
already started while holding new launches and cancellations. Honor the stopping
point and correction usage; obtain fresh authority for any later logical
operation. Both commands always report `dispatch`, `remote_write` and `authorized`
as false. An exit code of zero means that the helper returned a structured
observation or hold; inspect `status`, `reason` and `action` before continuing.

This path can be disabled by returning to manual readback with the retained
checkpoint. Keep known provider outcomes and verify their identity before any
later action. The recoverer does not authenticate supplied evidence, coordinate
competing operators or guarantee exactly-once provider writes.

## Drive one bounded ticket

Use the delivery step after identifying one approved ticket and its exact
checkout. It returns one private continuation and, when permitted, an
operator packet. The caller collects fresh live observations, runs the
helper, persists the returned checkpoint, and reads back the effects of any
separately authorized host operation. The helper does not invoke a host,
publish a PR, update Linear, poll, launch another worker, or merge. Use
[Run v1 recovery](#recover-an-interrupted-run-offline) for a possibly dispatched
issue, comment or PR operation before asking for another delivery step.

```bash
python3 scripts/coordinate.py ../private/delivery.json \
  --delivery-step ../private/fresh-readback.json \
  --delivery-authority ../private/current-pm-grant.json --delivery-mode execute
```

Add `--target ../sample-app` for the verified application checkout. Factory
mode checks the verified central registry digest. Application mode checks the
approved manifest digest, named profile, exact checkout/origin and actual
installed role pins. Keep the input and output private. Use `--delivery-mode
status` (the default) to read the run without issuing a packet or moving its
stage. Use `--delivery-mode stop` for an explicit Stop.

### Delivery inputs

- Start the private delivery checkpoint with `schema_version: 1`,
  `execution_mode: "operator"` or `"simulated"`, `stage: "implementation"`,
  the approved `implementation_role`, and the approved `max_corrections`
  from 0 to 2. Embed an already linked [Run v1 checkpoint](../templates/reports/run-checkpoint.json)
  as `run` with `stop_at: "ready_to_request_merge"`. Set `pending`,
  `implementation`, `review`, `qa` and `failure` to null at the verified initial start.
  After that use the returned checkpoint, including the Run v1 boundary
  and every consumed correction slot. Do not initialize a new checkpoint
  to bypass an earlier claim, Stop or correction.
- Gather the current independent Run v1 observations, including the
  approved scope, F03 evidence as `quality_evidence`, and
  `trusted_scope_approval`. Supply the normal verified `application_binding`
  when using a named application pack. Set `delivery_host` to the verified
  capability readback: `execution_mode`, `verified: true`, boolean `launch`
  and `stop`, and a time-appropriate `evidence_ref`. The top-level Run v1
  observation timestamp also bounds the freshness of these observations.
  Leave an unknown capability unverified. In particular, a missing capability
  does not prove a launch was refused.
- Supply a separate current grant only from the verified PM execution
  boundary. Required fields are `schema_version: 1`, `actor: "project-manager"`,
  `execution_mode`, `verified: true`, `revoked: false`, `approved_at`
  (timezone-aware), `evidence_ref`, `allowed_effects` (`"launch"` and/or
  `"stop"`), `roles` (exact role IDs mapped to allowed versions), and
  `max_corrections`. Copy the independently verified Run v1 binding
  `run_id`, `target`, `repository`, `pack`, `scope_hash`, `branch`,
  `base_sha`, `head_sha`, `stop_at`, `fix_cycles_used`, and `stopped`
  into that grant. Refresh after a new head or changed boundary. For an
  explicitly authorized stop operation the grant's `stopped` field is true.
  The observation of the previous boundary may still be false on the turn
  that records the new Stop. Scope approval and Run v1 recovery are not
  execution grants.

### Worker and quality readback

A `request_worker` result is a launch intent. Persist its checkpoint before
calling the host, read the live issue and claim again, and send at most once.
A verified unsupported host or an independently observed refusal with no
active claim can yield a `manual_handoff` from the exact selected pack. Carry
the same logical key into the manual handoff and read back its separate
channel. An unknown launch holds the key and produces no replacement packet.
Use the normal operator claim procedure, with explicit claim readback around
the handoff. A claim is an advisory safeguard and provides no distributed lock.

Set `worker_readback` from the independently read host and claim facts. It
carries the packet's `key`, `role`, `role_version` and `channel`, plus
`verified: true`, a safe `evidence_ref`, exact `head_sha`, and observed
`worker` and `session` IDs. The `status` is one of `running`, `passed`,
`failed`, `stopped`, `refused`, or `unknown`. A refusal or unknown launch
has null actor IDs until verified. A running launch needs the matching live
claim and actual actor IDs. A worker can finish and release its claim before
the first running readback. In that case also supply `launch_claim` from the
independently observed historical launch and claim. It needs `verified: true`,
its own distinct `evidence_ref`, matching `key`, `role`, `role_version`,
`channel`, `worker` and `session`, and the head at launch in `head_sha`.
The historical launch and terminal result cannot substitute for a fresh read
of the current claim. Without both, hold and reconcile. An imported Run with
only a retained worker reference and no pending delivery launch does not
identify a reusable or replaceable worker. Obtain verified operator
reconciliation before clearing that boundary.

The implementation worker supplies the exact task branch and one PR.
The coordinator re-reads both; the runner never opens or substitutes a PR.
Before issuing a review packet, require Run v1 to correlate passing CI with
the observed PR number, base and test-merge checkout. Quality evidence for a
coherent but different PR cannot qualify. QA also requires current correlated
review evidence and its separately bound worker receipt. After a confirmed
correction, the new head retains the same PR number and must have its own
F06 check run and independent Code Review and QA evidence.
Use the approved issue phase when requesting each handoff. A failed
review or QA yields `changes_requested`; record the corresponding Linear
phase through the existing operator path. Each additional implementation
launch reserves a correction slot before dispatch, including a manual
fallback on the same key. A failed correction releases its worker only after
verified terminal and claim-release readback, retaining the failure receipt and
consumed slot. The next fresh authorized correction uses the remaining budget.
Once exhausted, hold with the last failure. An initial implementation failure
requires operator reconciliation before any further work. When the latest
head and its three separate checks are verified and
Linear is Ready to Merge, the result is `owner_merge_decision` with links to
the open PR, CI, review and QA. Use the existing separately guarded F07
path for any concrete merge.

Stop holds all future launches. If an exact active worker and fresh stop
support are verified, an explicit stop grant can yield one
`request_worker_stop`. A stop intent remains pending until the host
observation establishes termination and the claim is released. For an
unsupported or unknown stop, observe without handing off to another worker.
Keep simulator and actual observations separate: the example tests supply
`execution_mode: "simulated"` and count fixture calls. This evidence does not
show that an installed host or provider accepted real effects. For a manual
return, keep the same confirmed Run and consult the existing handoff path.

## Limits and acceptance

The helper trusts supplied attestations. It does not authenticate worker identity,
verify URLs, lock Linear, enforce host permissions, or prove live integrations.
Unit tests cover routing and refusal cases, not real multi-session performance.
Independent evaluation and the second product pilot remain required for acceptance.
