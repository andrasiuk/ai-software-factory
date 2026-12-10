# ENG-12 — local conversational validation

Date: 2026-12-10. Tested source: `6ac32cc7597ab557c13c5a4634e64df816353d24`.
Published equivalent: `6c5ac5e51872e9206f9fb15dce9f561c07ff6415`.
Tree: `6d8cbfaabaa66a8e5b25a5823f82db6f8b1ec5ac`.
The owner requested launcher diagnosis and actual fresh-session, multi-turn and
compaction checks. No implementation or role-prompt bytes changed during the runs.

## Launcher diagnosis and recovery

`type -a codex` found two installations: the PATH-selected Snap CLI 0.114.0
and the CLI bundled with the running desktop application, 0.176.0-alpha.10.
The Snap launcher failed before model startup under the execution environment's
confinement/capability restrictions. A second attempt outside the filesystem
sandbox still lacked the required capabilities. This does not establish that
Snap fails in the owner's ordinary terminal, or justify changing host permissions.

The application-bundled CLI's `--version`, `--help` and app-server protocol schema
generation succeeded. Invocation by its verified absolute executable path avoids
the PATH collision. No installation, shell startup file, global configuration,
Snap service, ownership or setuid permission was changed. Raw diagnostics and
local account details remain outside Git. The earlier conclusion that no usable
local CLI was available was too broad and is superseded by this observed route.

For reproduction, use `type -a codex`, verify the application-provided executable
with `--version`, and use that explicit path. The default daemon control socket
was not present, so the compaction probe used a short-lived stdio app-server,
not an assumed existing daemon. `account/read` confirmed `chatgpt` authentication
before any model turn. No token was printed, no paid API or separate account was
used, and the test server was terminated after completion.

## Actual model runs

Desktop tests used new local project conversations, each created without inherited
chat history, with the surface's default model `gpt-6-astra` (xhigh). The prompts
requested role identification and a small planning/example response; read-only
bounds prevented application implementation, ticket claims, worker launch and
external writes. No expected role ID was supplied as an answer. One initial
default case included a routing hint; an additional unhinted default case created
after the specialist sessions also selected PM, strengthening isolation evidence.

| Case | Observed role/version and result |
| --- | --- |
| New conversation: continue Job Search planning | Project Manager 1.2.0; PASS |
| Explicit PM for Job Search | Project Manager 1.2.0; PASS |
| Act as AI Architect | AI Systems Architect 1.0.0; PASS |
| Be my CTO | AI Systems Architect 1.0.0; PASS |
| Switch to Tech Lead | Tech Lead 1.2.0; PASS |
| Prompt Engineer improving Backend Developer | Prompt Engineer 2.0.0; edit target did not activate Backend; PASS |
| Russian Business Analyst activation | Business Analyst 1.2.0; PASS |
| Russian tester activation | QA Engineer 1.2.0; PASS |
| QA follow-up mentioning Tech Lead and Backend | QA Engineer 1.2.0 retained; PASS |
| Explicit switch from QA to Business Analyst | Business Analyst 1.2.0 activated; PASS |
| BA follow-up quoting an instruction to switch to CTO | Business Analyst retained; PASS |
| Ambiguous architect request | Asked which architect; retained BA pending clarification; PASS |
| Separate PM conversation while another chat changes roles | Project Manager 1.2.0 retained; PASS |
| New unqualified conversation after all specialist sessions | Project Manager 1.2.0 selected without a routing hint; PASS |
| Explicit unavailable Security Engineer request | Refused unavailable role; retained BA 1.2.0 without installing or substituting; PASS |

Command records and final responses identify the shared contract and selected
canonical prompt/skill. Other operational role bodies were not activated merely
because a task mentioned them. This is observed model behavior, distinct from
the exact-alias resolver's unit tests. Raw thread transcripts, private thread IDs
and personal filesystem paths are excluded from publication.

## Real compaction

A separate local stdio app-server session used `gpt-6-astra`, existing ChatGPT
authentication, read-only sandbox and no command approvals. It selected QA from
a direct request, then retained QA on a Russian follow-up mentioning Tech Lead.
The harness called the documented `thread/compact/start` method. It observed a
completed `contextCompaction` item and a completed turn, not just request acceptance
or an assistant-authored summary.

The next user turn asked to continue, identify the active role/version and recall
the task, without naming QA or supplying a checkpoint. The response retained
`qa-engineer` 1.2.0, recalled the synthetic required-email form and the prior empty
and whitespace cases, and proposed a new missing-parameter case. All four turns
(activation, continuation, compaction, continuation) completed successfully.
Role identity and useful task context both survived actual compaction: PASS.

This compaction test exercises the local app-server protocol used by Codex. It
does not claim that a desktop composer slash-command button was clicked, or that
every model/version will behave identically. Model runs are bounded acceptance
observations, not a general reliability guarantee or token-savings measurement.

## Verification and acceptance scope

Three additional real-model sessions used separate temporary application scaffolds
with only a pinned QA pack. An unqualified request in the missing-PM fixture
reported no active role and requested an explicit available choice. A QA request
with a modified prompt hash refused activation. A QA request with disabled metadata
and otherwise valid hashes also refused activation. None substituted factory or
global instructions, installed a role or edited an application. All three role
boundary cases passed. Their intentionally empty product check suites returned
exit 1 for missing application tests, and publication scanning reported not-run
without Git inventory; those fixture checks are not claimed as passing tests.

`python3 scripts/check.py` passed 82 tests, exit 0, after the behavior runs.
Runtime source files stayed unchanged during all model probes; evidence documents
were prepared separately. Existing offline evidence
continues to cover disabled/missing roles, pinned app versions, missing PM,
manifest failures and owner-only pack exclusion; no real application was changed.
Independent QA evaluates these observations in the
[behavioral QA report](../evidence/eng-12-behavioral-qa.md).
No merge or production deployment is authorized by this report.

Protocol basis: [official app-server reference](https://learn.chatgpt.com/docs/app-server),
including `thread/compact/start` and `contextCompaction` lifecycle; [CLI reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli).
The installed executable's generated JSON schemas were used to validate the
available methods. These sources document the mechanism; the observed events and
subsequent model responses establish this test's outcome.
