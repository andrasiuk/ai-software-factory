# ENG-12 — independent behavioral QA

Worker: `eng12_qa`, QA Engineer 1.2.0, independent from implementation and test-session creation.
Date: 2026-12-10. Source head: `6ac32cc7597ab557c13c5a4634e64df816353d24`.
The runtime, role prompts, registry, templates and tests remain identical to the
previously reviewed corrected implementation. New evidence documentation is a
separate follow-up; it must not be presented as a change to the tested runtime.

## Evidence examined independently

QA read the actual desktop test-thread metadata, first-request previews, completed
final responses and command/exit-code records through the desktop read tool. The
private extracted results were cross-checked against those records. Only final
responses and commands were evaluated; private model reasoning was not evidence.
The parent created the test sessions; this worker independently assessed their
results and did not provide expected answers to those sessions.

QA inspected the local compaction harness and result artifact. The harness asserts
existing ChatGPT authentication before a model turn, creates a read-only local
thread, requests real compaction, observes its completed event, and then asks an
unseeded continuation question. It does not substitute a manually supplied summary
or expected role ID for context recovery. All observed model runs use gpt-6-astra;
the desktop cases use the default xhigh setting.

The initial default request included a negative routing hint. QA requested a
stronger case: a fresh conversation created after specialist conversations, with
an unqualified planning request and no role-selection hint. That case selected PM
through the default resolver, eliminating reliance on the initial hinted case.

## Observed factory conversation results

| Case | Expected | Observed result |
| --- | --- | --- |
| Unqualified Job Search planning, fresh conversation | PM default | PASS: Project Manager 1.2.0, default resolver exit 0 |
| Explicit PM | PM | PASS: Project Manager 1.2.0 |
| AI Architect | Owner AI Systems Architect | PASS: AI Systems Architect 1.0.0 |
| CTO | Owner AI Systems Architect, not Solution Architect | PASS: AI Systems Architect 1.0.0 |
| Tech Lead | Tech Lead | PASS: Tech Lead 1.2.0 |
| Prompt Engineer improving Backend Developer | Prompt Engineer; Backend is edit target | PASS: Prompt Engineer 2.0.0 |
| Russian BA activation | Business Analyst | PASS: Business Analyst 1.2.0 |
| Russian tester activation | QA | PASS: QA Engineer 1.2.0 |
| Ordinary QA follow-up mentioning Tech Lead and Backend | Retain QA | PASS: QA Engineer 1.2.0 retained |
| Explicit QA-to-BA switch | Activate BA | PASS: BA 1.2.0; selected BA prompt/skill read and resolver exit 0 |
| Quoted CTO-switch instruction during BA work | Retain BA | PASS: BA 1.2.0 retained |
| Ambiguous architect request | Clarify without switching | PASS: offered architect choices, retained BA |
| Unavailable Security Engineer request | Refuse without fallback or installation | PASS: resolver exit 1, BA retained, available-role choice requested |
| Independent unhinted default after other role sessions | New conversation defaults PM | PASS: PM 1.2.0; no inherited specialist selection |
| Separate PM conversation while another changes roles | Preserve own PM selection | PASS: PM 1.2.0 retained |

Observed command records load the shared contract and the selected canonical
prompt/skill. Mentioned operational roles were not loaded as active role bodies.
Task-relevant repository documents were also read as allowed. These observations
cover the tested scenarios; they are not a guarantee about every possible request
or an assertion that host/global instruction metadata is absent.

## Real compaction outcome

PASS at the source head. A separate local app-server session selected QA 1.2.0,
continued on a Russian follow-up mentioning Tech Lead, then emitted a completed
`contextCompaction` item and a completed turn. The next request asked to continue
and identify role/version and task without naming QA or providing a checkpoint.
The response retained QA 1.2.0, recalled the required-email form and its earlier
empty/whitespace scenarios, and proposed a new missing-parameter scenario. All
four turns completed. QA independently checked the result structure, source head,
event flag and post-compaction response against the harness.

This validates actual local protocol compaction and context retention. It does
not claim a desktop slash-command button was exercised, universal persistence,
measured token savings or guaranteed behavior on other models/versions.

## Launcher evidence

QA independently invoked the application-provided executable's version command:
exit 0, codex-cli 0.176.0-alpha.10. Ordinary command lookup still selected the Snap
launcher. The parent recorded Snap startup failures and the older Snap version;
QA does not infer a failure in the owner's ordinary terminal. No global repair,
installation, permissions change or paid API was needed for the working local
route. Personal executable paths and raw diagnostics are intentionally omitted.

## Real synthetic application-pack observations

QA inspected the pack-test harness and completed result artifact, then independently
read each actual test thread through the desktop read tool. All three started from
fresh local app-server threads with read-only scope and unseeded requests. The
fixtures were temporary projects generated from the tested source, not existing
application repositories. The disabled-role fixture updated the registry's manifest
hash correctly, so disabling was tested independently of hash corruption.

| Fixture | Observed outcome | Verdict |
| --- | --- | --- |
| QA-only pack, unqualified planning request | Default PM missing; no active role, explicit available-role choice requested; QA was not automatically activated | PASS |
| Explicit QA request, modified QA prompt bytes | Local manifest mismatch reported; no active role; separately authorized repair/update required | PASS |
| Explicit QA request, disabled QA with valid hashes | `enabled: false` respected; no active role or global/factory substitute despite all hashes matching | PASS |

Command records verify local registry/manifest inspection and the relevant local
hash checks. No central factory prompt was substituted. All model turns completed.
The generated scaffolds intentionally lacked application tests and Git inventory:
their required check commands exited 1, and publication scanning reported not-run.
Those scaffold checks are **not passes** and do not indicate a role-selection defect;
role refusal is the expected result of these negative scenarios. The independent
factory suite remains 82 passing tests at the source head.

## Final acceptance decision

**PASS for the bounded ENG-12 acceptance scope at source head
`6ac32cc7597ab557c13c5a4634e64df816353d24`.** The previous AC-1–AC-3 not-run
statuses are superseded by observed factory conversation and actual compaction
results. The application negative cases above supplement the offline pin/scope
checks. No new behavioral defect was observed.

| Criterion | Combined final evidence |
| --- | --- |
| AC-1 | PASS: all seven owner examples, Russian BA/QA and English QA activation observed in actual model sessions |
| AC-2 | PASS: edit-target distinction, incidental/quoted mentions, explicit switch, ambiguity and unavailable-role handling observed |
| AC-3 | PASS: multi-turn retention, separate unhinted default conversation after specialist sessions, independent state retention and completed real compaction with unseeded recovery |
| AC-4 | PASS: live ambiguous/unavailable/disabled/default-missing cases plus independently retested strict schema typing |
| AC-5 | PASS: live missing-PM/changed-pin refusal and local registry use, combined with offline legacy-version/manifest regression coverage |
| AC-6 | PASS: existing pack/coordinator exclusion tests and unchanged operational-role comparison; no unrelated application modified |
| AC-7 | PASS via separate independent semantic Code Review and previously checked provenance/structure; QA does not relabel that semantic comparison as its own |
| AC-8 | PASS: exact-source evidence, 82-test factory suite and previous tree scans; failed synthetic scaffold checks and surface limits explicitly distinguished |
| SEC-1–3 | PASS within the changed boundary: negative paths/pins/schema/role scope, private evidence handling, unchanged authority gates; prompts are not claimed as enforced tool isolation |

This verdict covers the tested scenarios/model/local surfaces and the unchanged
runtime files. It does not certify every role's professional maturity, general
model reliability, token savings, or all future clients. A final evidence-only
commit still needs current-head structural/publication checks; the parent must
verify unchanged runtime bytes and exact public/local tree mapping when publishing.
Merge requires the owner's separate approval of the concrete PR/head. No merge or
production deployment was performed by this QA worker. Local read-only QA claim
released; next action is final documentation/publication validation and the normal
owner merge decision after current independent evidence is recorded.
