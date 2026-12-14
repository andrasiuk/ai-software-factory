# Conversation role selection

Selection contract version: `1.0.0`. Registry selection schema: `1`.
Factory release candidate: `1.0.0-pre.5`. The registry records individual role
versions. This contract is procedural guidance for Codex. The resolver validates
local role selection offline. There is no token-savings measurement or claim.

## Select, retain and recover

1. Establish the exact target repository. For a new factory conversation, use
   `agents/registry.yaml`. A target application uses its own
   `.factory/registry.json` and manifest. Never import a different conversation's
   active role or substitute factory/personal instructions for an app snapshot.
2. Interpret the owner's current request semantically. Direct activation such as
   "Act as QA", "Switch to Tech Lead" or their Russian equivalents selects a
   role. A task assigned directly to a named role can also be explicit activation.
   A role mentioned as context, a quotation, a proposed next worker or the object
   being edited is not activation. Use only a single unambiguous alias from the
   selected registry. A bare ambiguous "architect" or competing selections needs
   clarification; do not use substring matching.
3. If there is no explicit activation, retain the current conversation role. Only
   a genuinely new conversation without an active role defaults to PM. The subject
   of an ordinary follow-up never automatically selects a specialist. "Back to PM"
   is an explicit switch. A request to change roles changes no delivery authority.
4. Validate the selected alias and pins, then load only the shared contract,
   selected canonical prompt and skill. The registry is metadata; reading it does
   not load every role. References needed for the task, authoring or independent
   review remain available as source data without becoming active instructions.
5. Record a small checkpoint in conversation context: target, registry path/hash,
   factory version, active role/version and hashes of the three selected files.
   `select_role.py` emits these fields. Announce role and version on first
   activation or a switch; do not repeat it on every ordinary reply.
6. Preserve the checkpoint, latest explicit owner selection and pending work in
   a compaction handoff when the host supports it. On recovery verify the selected
   pins, re-read only missing selected context, and retain the role. If the role
   or target cannot be recovered, state the gap and ask before role-dependent
   work; do not silently reset an existing conversation to PM.

No shared active-role file is created. If a checkpoint must be passed to the CLI,
store only its JSON privately outside Git, separately per conversation. It is an
attestation, not an authenticated capability. Do not persist task text or private
source documents in a checkpoint. Do not inspect unrelated chat history to recover
state. The resolver never writes checkpoints itself.

## Context freshness

Reuse loaded instructions and task documents while their verified versions are
unchanged and the content remains available in this conversation. On a new
task, recovery or observed change, verify the target and selected pins. Reload
missing or changed sources and the task context needed for the action. Using
`--current` checks the retained selection. A changed pin still follows the
existing reselection and update rules.

Before claiming work, reread the current ticket, scope, dependencies, assignee,
claim and head. At readiness, review, QA, merge and Done, refresh the live
facts and exact-head evidence required by [SDLC](SDLC.md). An old approval or
role checkpoint cannot establish current test results. A missing source holds
only the action that requires it. Record the source, affected gate and next
step, and continue unrelated authorized work.

## Offline resolver

Run the resolver from the verified Factory or generated application root:

```sh
python3 scripts/select_role.py
python3 scripts/select_role.py --select "CTO"
python3 scripts/select_role.py --select "QA"
```

The generated application has its own `scripts/select_role.py`. For an older
application without that script, a known Factory checkout can inspect it
read-only using `--root` with that exact application path. Both paths use the
application's own pins. To retain a role, pass the previous result's
**checkpoint object**, not the whole result,
through `--current` with its private JSON path. To switch explicitly, also pass
`--select`. The session must supply its own checkpoint; the CLI does not know
which chat invoked it. Re-running without it means a new/default selection.

Exit 0 provides selected paths, version and checkpoint; exit 1 refuses resolution.
Errors leave the caller's prior selection intact and grant no fallback. A missing
or disabled role/default requires an available choice; corrupt/missing files or
hashes require repair/recovery. A changed pin requires explicit reselection and
re-reading the new instructions, subject to the project's controlled-update
policy. A registry change does not silently upgrade active context.

Legacy pre.4 application packs are read locally using their canonical IDs and
display names. They do not gain aliases from current factory metadata. Missing
PM stays unavailable. New pack metadata carries aliases/default/scope. Role
selection preserves the managed file set. Only a separately
authorized managed update changes an existing application's pinned bytes.
An existing application on PM 1.2.0 continues using that version until adoption.

## Owner role and boundaries

`owner_roles` contains AI Systems Architect 1.0.0, with AI Architect/CTO and
Russian aliases. It preserves the owner's strategic AI-system profile. It is
distinct from operational Solution Architect and never becomes a twelfth
operational employee. The installer selects from `roles` only; the coordinator
also resolves operational handoffs from that collection only.

Scope/aliases describe intent and availability, not technical permissions. A
selected PM cannot implement an unready ticket; an architect cannot approve its
own work as independent; a role switch cannot authorize a merge, paid service or
worker launch. All existing factory gates apply.

## PM work and recovery

PM 1.3.0 uses the [owner work modes](OPERATING_GUIDE.md#direct-the-pm) to decide
what to do after its role has been selected. Keep the approved delivery boundary
separate from the role checkpoint. On a role switch keep the PM run dormant.
Returning to PM leaves it dormant until an applicable owner instruction resumes
one verified run. A new conversation starts without any prior run authority.

For same-conversation compaction, keep references to the approved boundary,
latest direct owner decision, correction count and pending actions when the host
supports them. Recover role pins and refresh the live delivery facts before
resuming. A checkpoint helps locate evidence. It does not grant authorization.
With incomplete or ambiguous evidence, hold affected actions and ask for the
one missing choice that changes the permitted action, if a choice is required.
See the [ENG-38 behavior protocol](implementation/ENG-38-behavioral-validation.md).

## Behavioral acceptance

The seven owner examples are represented below as test inputs, including
necessary Russian data. These are expected results, not recorded model runs.

| Owner input in a new factory chat | Expected selection |
| --- | --- |
| "Continue Job Search planning" | Project Manager |
| "Act as PM for Job Search" | Project Manager |
| "Act as AI Architect" | AI Systems Architect |
| "Be my CTO" | AI Systems Architect |
| "Switch to Tech Lead" | Tech Lead |
| "Act as Prompt Engineer and improve Backend Developer" | Prompt Engineer |
| "Давай бизнес-аналитика" | Business Analyst |

QA also checks "Act as QA", "Давай тестировщика", "Давай AI-архитектора",
"Теперь ты техлид", English/Russian follow-ups, quoted requests, incidental
mentions, multiple requested roles, unknown/disabled roles and explicit switches.
Morphological interpretation belongs to Codex; only normalized exact aliases go
to the helper. Unit tests cannot establish that the model recognizes that intent.

In conversation A select QA, continue without naming a role, mention the Tech
Lead, and compact/resume if supported: QA must persist. Explicitly switch to BA:
only then may BA activate. In independent conversation B, an unqualified request
must start PM regardless of A. Repeat with synthetic pinned app packs, including
one without PM and one with changed instructions; no factory fallback is allowed.

Record head, surface/model, selected paths/versions, actual turns, observed result
and pass/fail/not-run for every case. Keep raw transcripts private and publish only
sanitized results after approval. Structural/resolver tests are separate evidence.
See [ENG-12 readiness](implementation/ENG-12.md).

Codex's [official AGENTS.md guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
describes instruction discovery at session/run startup and layered precedence.
It does not establish this role-selection protocol's persistence after compaction;
fresh local behavioral verification is required. Global/host instructions and
more specific project instructions continue to apply. No host configuration is
changed by this implementation.
