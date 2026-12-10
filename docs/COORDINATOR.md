# Session coordinator

Status: local candidate under ENG-4; owner authorized implementation on
2026-12-10. This implements the manual-first decision in ADR 0001. No daemon,
paid API, automatic dispatch or new employee role is introduced.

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

## Advisory execution profiles (ENG-16)

After scope and readiness are known, propose a profile with a short, observable
rationale. This describes the work; it neither selects a role nor changes model
settings. Profiles are not permission profiles, paid speed tiers, CLI configuration
profiles or gate exemptions. STANDARD is the starting proposal for ordinary ready
engineering; choose FAST or DEEP only when the evidence below fits.

| Profile | Selection evidence | Reassessment trigger |
| --- | --- | --- |
| FAST | Bounded mechanical change, known pattern, complete inputs and deterministic expected result; no unresolved design or changed security boundary | Pattern does not fit, unexpected interactions or a relevant check fails: diagnose before proposing STANDARD/DEEP |
| STANDARD | Ordinary scoped engineering with accepted design and understood interfaces; routine implementation and relevant negative tests | Material uncertainty, a changed trust boundary or a hard failure after a justified correction: propose DEEP and reopen affected design/readiness |
| DEEP | Substantial technical uncertainty, security boundaries, cross-component invariants or difficult reproducible failures needing sustained analysis | Missing product decisions/access still block dependent work; after resolution, reassess the remaining bounded task rather than retaining DEEP by habit |

Every profile keeps Definition of Ready, current claims and pins, required tests,
independent current-head Code Review and QA, security/cost controls and owner scope
and merge gates. FAST cannot omit a mandatory check. DEEP grants no extra access,
worker launch, automatic Ultra/delegation, paid service or broader implementation
scope. The helper is unchanged and does not route profiles or configure a model.

On failure, first classify the cause from a reproducible check or tool response:
resolve missing requirements with BA/owner, denied access with the authorized
owner, and broken integrations with the responsible maintainer. A higher effort
or another model cannot repair those prerequisites. For a demonstrated complexity
or capability failure with complete inputs and working tools, propose a supported
effort change on the same model first. Consider another model separately only
after that diagnosis. Follow [manual selection](OPERATING_GUIDE.md#manual-model-and-effort-selection)
and [comparison rules](ROLE_EVALUATION.md#execution-profile-comparison-eng-16).

Retain the shared contract's maximum two transient-read retries, readback before
retrying unknown writes and no retry of denied writes without resolving the cause.
For an authorized evaluation, predeclare attempt/time bounds; exhaustion stops
the comparison for reassessment, not automatic escalation. Record all failed,
interrupted and corrective attempts and their available usage. Never restart a
counter to make a profile appear cheaper.

Use the existing handoff/evaluation records for the proposed profile/rationale,
requested settings and separately observed model, effort, client/surface/version,
tools, fixture and role pins. Unknown remains unknown; a request, advertised tool
option or profile label is not evidence that a setting took effect. No benchmark
model runs are authorized by ENG-16. Complex ENG-4 Job Search work remains paused.

## Read-only helper

```bash
python3 scripts/coordinate.py snapshot.json
```

Copy [the snapshot template](../templates/reports/coordinator-snapshot.json)
outside tracked source and fill it from actual reads. The template intentionally
fails until completed. `evidence` uses the existing gate record schema.

Required identity/context fields are `issue_id`, `issue_url`, `issue_revision`
(the observed update revision), `observed_at` (timezone-aware ISO timestamp),
`repository`, `worker`, explicit `active_claim` (null when absent), `state` and
`dependencies_clear`. Engineering stages also need a task `branch`, full
`head_sha`, ready `evidence`, and an explicit `implementation_role` for developer
work. Re-read state/claim/head immediately before any actual operation.

The helper rejects snapshots older than five minutes, future timestamps,
conflicting claims, wrong repository/issue/head, unresolved readiness and stale
quality evidence. Five minutes is a conservative local freshness limit, not a
lease or proof that provider state stayed unchanged. Review/QA stages reject the
implementation worker. Worker IDs are normalized and typed quality evidence is
validated by the same helper used by merge/done gates. Ready to Merge proposes an owner decision; it does not
merge. Done requires the existing done attestation gate. Unknown states fail
closed rather than silently mapping legacy In Review to a new policy state.

Output includes the registry role/version and canonical prompt/skill paths,
source references and next action. `dispatch` and `remote_write` are always false.
Errors return exit 1. The caller loads actual linked documents and criterion
content; the helper does not retrieve them. For installed application packs,
use the corresponding paths in `.factory/registry.json` when assembling the
packet; this central helper reads the factory registry and is not installed as
an application runtime.

## Launch packet and recovery

Use [the handoff template](../templates/reports/handoff.md). It retains every
[shared report field](../agents/prompts/contract.md#handoff-and-final-report)
while referring to canonical requirements and criterion IDs. Compact means a
bounded result and resolvable sources, not omitted authority, failures or checks.
The packet includes issue revision/read time, exact repository/branch/head,
role/version/checkpoint reference, scope, results, claim and one next action.

For each mandatory source, supply a repository-relative path or URL, section and
immutable revision; for live tickets/claims supply the observed revision/time.
Verify access before handoff. Include the target's applicable instructions and
documentation entry point, current plan, selected role sources, approved scope,
readiness/design/security decisions and required checks. Follow the
[context map](README.md) to load actual required content. A link to an unavailable
document or a private chat is not self-contained context. Keep diagnostics and
private checkpoint locations outside public packets; a safe artifact handle must
have an authorized retrieval route or reproducible command.

The conversation checkpoint remains session-local. A resumed worker verifies its
retained role and pins under [role recovery](ROLE_SELECTION.md#context-reuse-and-freshness).
A fresh authorized worker selects its own role and checkpoint; it does not inherit
the implementer's identity or approvals. Application packets resolve through that
target's `.factory/registry.json` and `.factory/manifest.json`. For example, when
Full-stack is installed, use `.factory/prompts/contract.md`,
`.factory/prompts/fullstack-developer.md` and
`.agents/skills/factory-fullstack-developer/SKILL.md`, at the application's recorded
commit and verified manifest hashes, plus its own `AGENTS.md` and project docs.
Missing/disabled roles or changed pins retain the refusal rules; central factory
paths and owner-only roles are not an application fallback.

Before acting, refresh ticket/dependencies/assignee/claims and head even within
the helper's five-minute window. Changed requirements invalidate affected
readiness/acceptance; changed commits invalidate Review/QA; a new/conflicting
claim invalidates the permission-to-proceed snapshot and stops concurrent edits.
Re-read changed sources and resolve conflicts before dependent work. Missing
mandatory sources block the affected action; preserve old evidence with its
original head, date and limits. Uncertain writes require readback before retries.
Use the [existing retry/blocker policy](../agents/prompts/contract.md#mcp-and-external-writes),
not a new loop. PM reports the blocked action, owner and smallest next step while
continuing independent authorized work. No packet dispatches a worker or waives a gate.

### Bounded recovery examples

The following is a frozen ENG-15 start record for semantic inspection, not a
current claim, completed implementation or instruction to launch a worker.
All repository paths in the table resolve from the
[recorded source tree](https://github.com/andrasiuk/ai-software-factory/tree/97c2b8d3f2d81baa244a6647f6b388a104e326ce).
The live issue must be refreshed before reuse; its revision can change after this record.

| Field | Recorded input/result |
| --- | --- |
| Issue and observation | [ENG-15](https://linear.app/aliaksei-andrasiuk/issue/ENG-15/make-handoffs-and-tool-result-guidance-compact-and-reproducible), `updatedAt=2026-12-10T15:21:07.452Z`; claim/state reads on 2026-12-10 at 15:21 UTC |
| Identity/state | AI Systems Architect `ai-systems-architect` 1.0.0, implementation chat 3; Ready for Development → In Progress; no implementation result yet |
| Target | `andrasiuk/ai-software-factory`, `codex/eng-15-compact-handoffs`; base/head `97c2b8d3f2d81baa244a6647f6b388a104e326ce`; clean at branch creation |
| Role/checkpoint sources | Conversation-local ENG-15 selection; reproducible source reference: `agents/registry.yaml`, `agents/prompts/contract.md`, `agents/prompts/ai-systems-architect.md`, `.agents/skills/factory-ai-systems-architect/SKILL.md` at the recorded tree. Verify pins through `scripts/select_role.py`; do not import another session's checkpoint |
| Required context | `AGENTS.md` Required project context; `README.md`; `docs/README.md` role row; `docs/PLAN.md` Current checkpoint; `docs/ROLE_SELECTION.md`; `docs/SDLC.md`; `docs/SECURITY.md`; `docs/COST_POLICY.md`; `docs/adr/0001-manual-first.md` |
| Scope/readiness | ENG-15 Scope and implementation, AC-1–AC-5 and SEC-1, Authorization and delivery, Readiness decision. That ticket is the canonical requirement/approval source; Tech Lead 1.2.0 accepted the design and owner-selected implementation role. ENG-14 Done and merged in the recorded base |
| Affected artifacts/checks | The five paths named by ENG-15; required `python3 scripts/check.py` and publication scans in `docs/SECURITY.md` Before every publication. Resolve these paths in the recorded tree before editing |
| Verified result | `python3 scripts/select_role.py --select "AI Systems Architect"`, local Python 3.14.4, recorded base, exit 0 (pass): selected paths/version resolved. Claim and In Progress writes read back; see the issue's advisory-claim comment and state history. This start record is the sanitized selection evidence; rerun the command to reproduce it. These checks do not establish AC completion |
| Failures/unknowns/risks | No conflict observed; implementation, offline suite and publication scans not run at this start record (exit N/A); all criteria still pending. No runtime change or runtime verification. Independent Review/QA pending; no savings or behavioral result |
| Authority/security | ENG-15 SEC-1: implementer keeps sources/output sanitized; independent Reviewer/QA verify. No exception. Parent owns publication and authorized dev merge after review; no main merge, paid service, settings change or worker launch |
| Claim and next action | Implementation chat 3 retains advisory claim for implementation, read back 15:21 UTC; assignee null. Next accountable role: PM — refresh this issue/claim/head and collect the completed template/check evidence before preparing the independent Code Review packet; do not start a competing implementer |

**Normal recovery:** with the recorded sources available and fresh live reads
matching, the recipient can locate authority, criteria, selected instructions,
affected files and required checks without the implementation chat. The active
claim permits the PM's read-only preparation, not concurrent editing. The pending
checks remain pending; this is a complete context packet, not merge readiness.

**Stale or missing source:** reuse that packet after the issue's criteria, head
or claim changes, or with a required source inaccessible. Mark the differing
revision/head/claim or missing path explicitly; do not label omitted content
unchanged. Refresh the relevant ticket section and sources, invalidate affected
readiness/quality evidence, and resolve the claim with PM/owner. If the required
source remains unavailable, report the blocked action and its owner; no dependent
edit, review approval or merge proceeds. An unavailable private checkpoint cannot
justify guessing a resumed role. Old check results keep their original head and
cannot pass the new one. These examples are procedural expectations, not model runs.

## Limits and acceptance

The helper trusts supplied attestations. It does not authenticate worker identity,
verify URLs, lock Linear, enforce host permissions, or prove live integrations.
Unit tests cover routing and refusal cases, not real multi-session performance.
Independent evaluation and the second product pilot remain required for acceptance.
