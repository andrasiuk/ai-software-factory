# Cloud and manual fallback verification — 2026-12-10

## Scope

ENG-3 verifies repository/instruction access and the delegation route for ENG-2.
The tested published pilot is `635a2b4ac0911421d78cbb8ead68e0d19278b419`, tree
`26add3cf939afc767918b2b4cacfd175a1f88b9a`. No implementation changed.

## Provider configuration and failed native attempts

The owner approved official Codex OAuth, restricted to Engineering. A private
Cloud configuration named factory-pilot selects andrasiuk/factory-pilot on main.
The onboarding chat checked the main scaffold and correctly reported exit 1 for
its empty application test suite. Saving/publishing the configuration changed
inventory from not runnable to runnable. No credentials/dependencies were added.

Initially, two real Codex mentions in ENG-3 produced the same provider response: no available
workspace environments. The second attempt followed publication and a positive
runnable inventory readback. The discrepancy remains unresolved; neither attempt
started a verification task. No automated issue-context delivery is claimed.
Comment IDs: `d9cd0fdd-6f4c-4f02-ab87-0a7b3beb5d7d` and
`ac73a6f3-5bfe-4221-9a0a-795ee08811d9`. Failed sessions hold no active worker claim.

## Direct Cloud verification

A separate explicit follow-up in the environment setup chat checked the public
feature branch in an isolated detached checkout of the exact candidate above.
Its returned result reports `python3 scripts/check.py`: exit 0, 13 tests passed;
both checkouts clean. This is a direct Cloud run, not successful native delegation.

[Verification chat](https://chatgpt.com/local/6b1a61c4-db44-83ed-a6a3-4bb16df1e046?hostId=local)
requires owner account access. Do not copy raw chat or host inventory into public
evidence. The returned report identified these committed inputs as read:

- AGENTS.md, README.md, .agents/skills/factory-qa-engineer/SKILL.md.
- .factory/prompts/contract.md, .factory/prompts/qa-engineer.md, .factory/project.json.
- docs/TICKET.md, docs/PRODUCT_SPECIFICATION.md, docs/BUSINESS_REQUIREMENTS.md.
- docs/ARCHITECTURE.md, docs/adr/README.md, docs/TEST_STRATEGY.md, docs/SDLC.md.
- docs/DEVELOPMENT_REPORT.md and scripts/check.py.

The direct run did not repeat the isolated deliberate-failure scenario; its
existing independent evidence remains in [pilot report](PILOT_REPORT.md).

## Desktop/manual fallback

The coordinator read live ENG-3, acceptance criteria, status and dependency via
the connected Linear tools. The local pilot source
`3dbbce8459bc9288034043168977f448fab95b90` has the same tree as the published
candidate. `python3 scripts/check.py` executed successfully: exit 0, 13 tests.
The coordinator posted a result comment to ENG-3 and read it back through the
connector. This establishes live ticket read → local validation → result write.
It is coordinator verification, not new independent QA approval or a fresh
Linear-triggered implementation. The separate CLI installation remains unverified.

## Restart recheck and handoff — 2026-12-10

After the owner restarted ChatGPT, inventory again confirmed factory-pilot ready
and runnable. A third real Codex mention received the same pre-launch error;
response comment `63fd7548-3da7-425e-957c-a78e59eccff4`. This is a new failed
attempt, not a successful delegation. No task/worker claim remains active.
[ENG-5](https://linear.app/aliaksei-andrasiuk/issue/ENG-5/investigate-native-codex-environment-discovery-from-linear) tracks the native-route defect separately.

The master task permits the tested desktop/local route when the official
integration is unavailable. ENG-3's criterion 3 explicitly accepts that fallback.
ENG-3 was manually reconciled Done using the direct Cloud/manual evidence and
its owner-approved merged factory artifacts. Its ENG-2 dependency was removed.
Do not claim automatic issue-context delivery.

Factory PR 1, which contains the earlier verification artifacts, was merged with
owner approval at f524c5ba2bfe1073277766228931a79367a44b9b. That does not approve
the pilot merge, this documentation follow-up, or full MVP acceptance. All eleven
professional prompts remain provisional under ENG-4. Current pilot review/QA
and hosted CI passed at 2453663; ENG-2 is Ready to Merge pending owner approval.
