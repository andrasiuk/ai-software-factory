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

Two real Codex mentions in ENG-3 produced the same provider response: no available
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

## Handoff and limits

Use the verified desktop/manual route while native environment discovery fails.
A plan setting, saved environment or completed agent response alone is not a
completed MVP. No merge, Done, paid API, credit purchase or production deployment
occurred. ENG-2/ENG-3 remain Blocked pending reconciliation of the native-route
limitation and final live acceptance. Next actors: independent review/QA for this
checkpoint, then coordinator/owner for the remaining acceptance and concrete merge.
