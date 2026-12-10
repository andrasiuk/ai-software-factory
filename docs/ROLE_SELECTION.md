# Conversation role selection

Selection contract version: `1.0.0`. Registry selection schema: `1`.
Factory release candidate: `1.0.0-pre.5`; operational role versions are unchanged.
This contract is procedural guidance for Codex. The resolver is an offline
validator, not a model router, daemon, authorization mechanism or persistent
Codex configuration feature. There is no token-savings measurement or claim.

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

## Context reuse and freshness

Use the [three context layers](../AGENTS.md#required-project-context) and
[role-to-context map](README.md) with the existing ENG-12 checkpoint. This changes
reference loading, not selection, instruction precedence or the checkpoint schema.
Already-loaded instructions and task references can be reused while they remain
available and unchanged in this conversation. Do not rerun default selection on
each follow-up or activate the role whose instructions are being edited.

At a new task, recovery or observed repository/instruction change, verify the
target and selected pins against the retained checkpoint; `--current` validates
retention without a new default. Refresh changed or missing applicable instructions
and affected task sources. A changed pin still requires the recovery/reselection
rules below; rereading it is not acceptance of an upgrade. Another target needs
its own conversation context. Application pins, unavailable/disabled roles,
missing PM and owner-role exclusion retain the same refusals and no fallback.

Keep the latest explicit selection, pending task, source references and unresolved
decisions alongside the checkpoint in a compaction handoff. The checkpoint proves
neither that source text survived nor that live evidence is fresh. If selection
is recoverable but task context is missing, reload the current ticket, current
plan checkpoint and affected sources. If role/target is uncertain, resolve that
gap before role-dependent work. Never substitute another chat or a historical plan.

Before a claim, reread live status, dependencies, assignee/claims and target head;
read back claims and state writes. At readiness, review, QA, merge and Done gates,
refresh the live state and exact-head evidence required by [SDLC](SDLC.md).
New commits invalidate old approvals. Neither cached context nor a plan checkpoint
replaces these checks. Missing mandatory evidence blocks the affected action;
unrelated authorized work can continue. Consult older evidence only when needed
to resolve a task question, and retain its original head, date and coverage limits.

## Offline resolver

From the exact target root, using the factory script when available:

```sh
python3 scripts/select_role.py
python3 scripts/select_role.py --select "CTO"
python3 scripts/select_role.py --select "QA"
```

`--root` explicitly selects a different target for read-only inspection. For an
application, run the script from a known factory checkout with `--root` pointing
to the application. This does not install code or instructions there. To retain
a role, pass the previous result's **checkpoint object**, not the whole result,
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
PM stays unavailable. New pack metadata carries aliases/default/scope, while the
eleven role prompt/skill bytes and selected managed file set remain unchanged.
Only a separately authorized managed update changes an existing application.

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
