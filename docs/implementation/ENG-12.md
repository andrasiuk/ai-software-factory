# ENG-12 — local role selection implementation

## Scope and readiness

Source: [ENG-12](https://linear.app/aliaksei-andrasiuk/issue/ENG-12), revision
2026-12-10T12:39:31.001Z. Target: `andrasiuk/ai-software-factory`, existing
checkout, branch `codex/eng-12-persistent-role-selection`. Inspected base:
`5f7663f810ba33390b463f6243e4aa7bacd24f2a`. The owner explicitly requested local
implementation, verification and preparation of independent review/QA; publication,
merge and unrelated application changes are excluded.

Tech Lead 1.2.0 readiness decision, 2026-12-10T12:41:57Z: ready for the bounded
local implementation below. Live issue re-read showed Analysis, no assignee,
delegate, comments/claim or blocking dependencies. ENG-4 remains related role
maturity work, not a blocking dependency. No Linear status/write is implied.
Readiness is recorded locally under the owner's local-only instruction.

Inspected: root instructions, README/docs map/plan, registry, shared contract,
installer, coordinator, validation/tests, SDLC, security, cost and release policy.
Reuse accepted ADR 0001: manual launch, standard-library checks, pinned snapshots,
single-source prompts and procedural role authority. No orchestrator is added.

Implementation ownership is sequential within one worker `eng-12-local-author`:
Prompt Engineer 2.0.0 uses the unchanged installed Lyra DEEP for the owner role
and selection instructions; DevOps Engineer 1.1.0 implements local registry,
resolver, installer metadata, checks and runbooks. The same worker performed
readiness and implementation; neither is independent review or QA.
Local advisory claim starts at the readiness timestamp for this scope only.
Re-read of this record establishes the local claim; it is not a distributed lock.

The original role source was found privately outside the checkout and read in
full. The installed architect reference matches it byte-for-byte. The owner then
provided the complete English draft through a private local path; both documents
were read before canonical authoring. The original remains authoritative.
Lyra source hash matches the existing provenance. Its installation is unchanged.

## Design and implementation plan

1. Keep all eleven operational prompt/skill bytes and versions unchanged. Extend
   the registry with unique English/Russian aliases, scope and PM default; add
   a separate owner-only AI Systems Architect entry. AI Architect/CTO must never
   resolve to Solution Architect.
2. Add concise root and future-project entry instructions. Codex interprets
   direct owner activation intent. A deterministic resolver accepts a selected
   exact alias, checks availability and emits only selected instruction paths
   and a conversation checkpoint. It does not interpret arbitrary task prose,
   launch agents, write session state or grant authority.
3. Keep the active role/version and source fingerprint in the conversation,
   including compaction handoffs when available. Ordinary follow-ups, quoted
   text, edit targets and proposed handoffs retain it. New conversations have
   no checkpoint and default to PM. Never use a shared current-role file.
4. Prefer a target application's own registry/manifest, verify selected hashes
   and refuse missing/disabled/default roles or changed pins. Never fall back to
   current factory prompts, a personal skill or an owner-only role in an app.
   Existing installed packs remain untouched; new packs contain only selected
   operational entries and preserve the existing managed file set.
5. Apply Lyra DEEP to a faithful English owner-role candidate, retaining all
   twelve source topics and six methodology stages. Add factory authority and
   documentation rules explicitly. Keep the original and translation outside
   Git. Source-derived prompt publication still requires owner approval.
6. Validate structure and negative cases offline, run the full check suite,
   inspect exact changes, create a local checkpoint and prepare separate current
   head Code Review and QA instructions. Fresh local Codex behavior is separate
   from resolver tests; unavailable runs must be reported as not-run.

## Acceptance and security mapping

| Criterion | Owner and verification |
| --- | --- |
| AC-1 Seven owner examples, QA and bilingual selection | Prompt Engineer; fixture examples plus fresh-session QA transcripts |
| AC-2 Explicit change, incidental/quoted mention and edit target | Prompt Engineer; selection contract and multi-turn behavioral cases |
| AC-3 Persistence, compaction recovery and session isolation | DevOps; checkpoint tests plus fresh independent conversation runs |
| AC-4 Ambiguous, missing and disabled roles/default | DevOps; resolver negative tests, no fallback or state mutation |
| AC-5 Pinned app versions and missing PM | DevOps; synthetic installed packs, hash/version mismatch tests |
| AC-6 Owner-only exclusion and existing role preservation | DevOps; pack/coordinator regression tests and baseline byte comparison |
| AC-7 Faithful source-based Lyra DEEP owner role | Prompt Engineer; source topic mapping, provenance, independent semantic review |
| AC-8 Checks and honest handoff at exact head | DevOps; full check suite, publication guard, review/QA handoff |
| SEC-1 Only repository-relative regular instruction files | DevOps; traversal, symlink, malformed registry and pin negative tests |
| SEC-2 No private source or host state in public artifacts | Prompt Engineer/DevOps; changed-file inspection and publication guard; owner publication gate remains |
| SEC-3 Roles do not expand authority or bypass quality gates | Reviewer; retained factory policy and coordinator inspection, negative handoff tests |

Network/API/container access is unchanged, so new application authentication,
container runtime and deployment checks are not applicable. No paid services,
new frameworks, automatic launch or recursive delegation are introduced.

## Verification and handoff status

Local implementation is complete; independent acceptance is pending. The
[review/QA handoff](ENG-12-handoff.md) links the verification receipt and exact
implementation checkpoint. The local implementation claim is released for that
handoff. No independent approval is recorded here.

`python3 scripts/check.py` passed all 81 tests, exit 0, on Python 3.14.4. The first
full run had one test-fixture failure: the standalone publication-check fixture
did not copy the checker's new resolver import. The fixture was corrected without
weakening its sanitization assertions. All 61 existing tests and 20 new resolver
tests then passed. `git diff --check` exited 0. Byte comparison against the base
confirmed the shared contract and all 22 operational prompt/skill files unchanged.
Source/draft/canonical topic/list counts match the authoring record. These are
author checks, not independent review or model behavior.

The installed `codex --version` probe exited 1 because the Snap launcher refused
to run without its required confinement. No host configuration was changed.
Fresh-session/compaction model behavior is not established by that probe or by
offline resolver tests. The desktop fresh-session QA cases remain necessary.

No functional defect remains from the local offline suite. Open acceptance gaps:
fresh Codex English/Russian activation, multi-turn persistence, independent-chat
isolation, compaction recovery, independent source-fidelity review and independent
QA at the candidate head. None is marked passed. No remote write, release, push,
merge or application-repository change occurred.
