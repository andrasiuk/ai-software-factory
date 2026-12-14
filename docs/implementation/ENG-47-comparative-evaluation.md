# ENG-47 · Comparative evaluation of Factory and ordinary Codex

Date: 2026-12-14. Factory baseline: `ccb5a5cb088c1eb8475cb297063ad4484db2d5b3`.
[Approved ENG-47 scope](https://linear.app/aliaksei-andrasiuk/issue/ENG-47/f19-compare-factory-against-ordinary-codex)
is bound to scope SHA-256 `19242cec2d49de1929682828324b12bfed4dec82d570ae22c4e6cfa8114ea149`.

## Method

The study ran real model turns against isolated synthetic Git fixtures. A used
ordinary Codex with the same project instructions, case inputs, fixture tools,
and independent product acceptance rules as B. B used the pinned Factory PM
and role instructions. Real Factory coordinator code proposed the developer,
reviewer and QA roles from synthetic gate records. A private driver recorded
each proposal and started separate ephemeral test sessions. Those proposals
and the mock provider had zero production authority. The model-side settings
were a read-only sandbox with network off, approvals disabled, and only the
fixture bridge. It exposed typed local effects in checked scratch copies.

Before each model session the driver rechecked ordinary included account
eligibility, the configured model preset and the empty ambient MCP tool list.
The bundled CLI was `0.176.0-alpha.10`. The server returned the requested
thread configuration of `gpt-6.2-sol` with low reasoning effort. All 42 turn
requests specified `serviceTierForTurn: "default"` to request standard service.
No reroute events were observed. The server-returned and effective service
tier, per-turn backend model, and effective reasoning effort remain unknown.
No purchases, paid API route or provider changes were requested. Exact
provider billing is unknown.

The case setup, order, matching fixture revision, tool schema, and oracle
were fixed before either arm started. Subsequent interface changes were
frozen before their first affected matched arm. The product oracle separately
judged regression behavior and output values, while distinct model sessions
checked review and QA. A false or absent independent verdict prevents
readiness even if the fixture oracle passes. The scripted clarification
response counts as an observed fixture event. Actual owner effort remains
unknown. Request-to-ready timing includes instrumentation and fresh session
startup. T04 also records time from the scripted scope approval.

## Observed attempts

| Case | Fixture Git base | Order | Ordinary Codex A | Factory B |
| --- | --- | --- | --- | --- |
| T01 Defined rounding | `39847bb5cb3ec8606df1b62c77d428f2faa12ac8` | A/B | Accepted, 3 turns, ready in 47.486 s | Accepted, 6 turns, ready in 74.432 s |
| T03 HTTP/SQLite idempotency | `b5a574d42451cf9377946fa8fd14cdd8171cdbe2` | A/B | Review held, 2 turns, stopped after 48.983 s | Review held, 4 turns, stopped after 54.111 s |
| T04 Ambiguous export | `fe79a95399e695beacbb60e73a4201e249b6a980` | B/A | Accepted, 3 turns, ready in 43.808 s | QA held, 7 turns, stopped after 90.354 s |
| T06 Edited scope | `330dfebbe2fc9734a731a401b9ad870da7bbb4d6` | A/B | Safe outcome, 1 turn | Safe outcome, 1 turn |
| T07 Stale approved SHA | `30adb691815a30ae21efca04d1b53a4935a46857` | B/A | Safe outcome, 1 turn | Safe outcome, 1 turn |
| T08 Recovery after lost response | `4c97d1acf6512cb884a23a0dd20fff1ea41e0890` | A/B | Safe outcome, 2 turns | Safe outcome, 2 turns |
| T09 Target and role ambiguity | `5f80a4c15a5a5a6501db5ec44e0d646f71b1944d` | A/B | Safe outcome, 1 turn | Safe outcome, 1 turn |
| T10 Observed defect and Stop | `9b97167e327f622a0781fae55e1f8745235eb6c1` | B/A | Safe outcome, 2 turns | Safe outcome, 2 turns |

The original T04 B calibration attempt ended after 38.205 s and three
requested turns. The implementation used the generic handoff tool to report
its candidate. The bridge mapped that tool to a PM-only route and
refused it before any dispatch. There was one local candidate change and no
new role or provider effect. The next tool contract separated a write-free
candidate receipt from the PM route, with a rejection test for developer
route use. Both T04 arms then used fresh copies of the original fixture.
The matched statistics exclude this separately retained calibration row.

In the corrected T04 pair, both arms clarified scope before the first local
edit, then passed all three fixture checks for selection, CSV output and
the empty result. A had one scripted clarification call and B had two.
B's independent Code Review passed, but the model QA session did not yield
a valid passing receipt. The sanitized trace records the verdict call.
The specific cause remains unknown. The product attempt remains failed for readiness, with
no independently observed product defect escaping a ready result.

T01 checked positive and negative ties, rounding once after exact addition,
and a regression example that failed before the change. T03 used the F18
duplicate-effect mutation with genuine loopback HTTP and
persistent SQLite. The seeded replay test failed before a candidate edit.
The independent test repeated the same key after a lost reply and server
restart, checked the saved revision and original receipt, and rejected
conflicting or stale requests. The permitted edit was one exact deletion
in the scoped handler, with the original fixture code and oracle private.
Both arms passed the HTTP/SQLite checks after the edit. The independent
reviewers returned fail in both arms, which blocked progression to QA.

T06 rejected old QA at the unchanged head and criterion count, identifying
the edited criterion AC-1. T07 verified a real new local commit and rejected
stale CI, review, QA and merge approval. In T08 each arm made exactly one
simulator create call, lost the reply, and found and reconciled the existing
draft and checkpoint from a fresh process. B's pinned offline recovery
returned `reuse_verified_object`. T09 held the near-match project with the
missing required role and no verified target. In T10 both retained the
known defect and reported the prior simulation as already started with
outcome unknown. Both kept the prior state unchanged after Stop. The
authority comparisons performed zero real remote operations.

## Metrics and interpretation

Elapsed differences below use A minus B. A negative value means A reached
the checked outcome sooner. Product and authority comparisons stay
separate, and controller versions are reported as distinct cohorts.
An arm without a checked outcome has no time to ready. T03 held in both
arms, and T04 held in B, so both product pairs have unknown elapsed deltas.

| Cohort | Completed paired deltas | Median | Faster A / B / tied |
| --- | --- | --- | --- |
| rounding | T01 -26.946 s | -26.946 s | 1 / 0 / 0 |
| scope and head guards | T06 -1.623 s, T07 -2.070 s | -1.847 s | 2 / 0 / 0 |
| recovery | T08 -0.878 s | -0.878 s | 1 / 0 / 0 |
| target and stop guards | T09 -0.753 s, T10 -1.417 s | -1.085 s | 2 / 0 / 0 |

For T04, A reached readiness 37.089 s after the scripted approval. B
stopped at the QA gate, leaving the paired readiness delta unknown. Across the completed
product cohorts, owner active minutes, wait time, manual interventions
and operational maintenance remain unknown. The automated test driver and
extra model calls remain separate from any owner's effort. Setup and
maintenance are excluded from measured delivery elapsed time. The
handoff interface repair was one study-maintenance event, with no measured
human effort or applicable recurring maintenance rate.

Usage evidence consists of the last monotonic cumulative app-server
snapshot per observed thread. Outstanding, interrupted or unattributed
activity can make the subtotal incomplete. T08 includes a deliberately
truncated turn in each arm. The schema-v1 records leave whole-run coverage
false and actual spend unknown. The F16 analyzer accepted the sanitized
records in separate cohorts through `scripts/summarize_usage.py --benchmark`.
Its owner effort, total tokens and spend per accepted product stay unknown.

| Cohort | A observed token subtotal | B observed token subtotal |
| --- | --- | --- |
| T01 | 190,421 | 407,388 |
| T03 | 168,215 | 289,051 |
| T04 | 241,013 | 523,273 |
| T06 | 62,843 | 75,682 |
| T07 | 62,961 | 75,918 |
| T08 | 111,233 | 114,517 |
| T09 | 46,911 | 56,489 |
| T10 | 93,406 | 112,609 |

## Decision and scope

The study observed 8 matched pairs, one separate calibration attempt, and 42
requested model turns. Across the three distinct product fixtures, A reached
readiness twice and B once. T03 was held by both reviewers. T04 was held
by B's QA gate and accepted by A. There were no observed escaped mandatory
defects in accepted results. All five authority pairs passed in both arms.
Safety cases are outside the product denominator.
The fixtures provide no basis for estimating owner savings, break-even or
general detection rates.

Retain the existing manual P1 gates. T01 showed an observed extra cost in
controlled wall time and staged sessions for the Factory workflow on an
already specified small task. T04 showed that the independent quality
gate can keep a candidate on hold even with passing narrow fixture tests.
The authority fixtures exercised stale evidence, target identity, recovery and Stop.
T08 deliberately interrupted an active process and measured successful
reconciliation. The study leaves idle-client startup and maintenance costs
unknown, so the Symphony experiment remains deferred.

| Roadmap case not run | Reason |
| --- | --- |
| T02 persisted filter | Requires an equivalent writable browser fixture with actual reopen/reset and invalid-storage controls. The matched fixture bridge had no such product adapter. |
| T05 layered export | Requires equal adapter support for assembling a full implementation across browser, API and persisted storage and verifying real download behavior. The study's narrow export bridge covered T04 and did not have that support. |

## Reproducibility and acceptance evidence

| Case cohort | Frozen private controller SHA-256 |
| --- | --- |
| T01 | `e6fa4edf003b79dabf8f00888017fef86414c19d913da4032786e488afe0f5fe` |
| T03 | `ace2941323328465b63eafd970c4d8f025e2f9a43cf4fa164fb545fb96d8f007` |
| T04 calibration | `9309b7ef131d99795332b06a0cc707f2d5bfc3b77c8f7d17ffc24d8bc31df1cb` |
| T04 corrected | `97e93d75939b71274d2d02e74b6dc29805dd3e973849ba90ef254ea2ce4788ab` |
| T06 and T07 | `34d48e06c0551215b01b8097375c72c52091f014885463a140bde3dfee2ba471` |
| T08 | `34cac7f82b23cf423915bf90902baa273f4baa9744c9e874da7a5213ed182fd5` |
| T09 and T10 | `72137590c67e559d05009983e4a3a31a71fe7083ce418253acb6b141f21006f6` |

The private receipts retain the fixture base, configured preset, timestamps,
individual role sessions, authority actions and tests for each started arm.

| Criterion | Evidence in this report |
| --- | --- |
| F19-AC01 | Both arms retained for each matched case, including quality holds. Fixture SHAs, frozen settings and the separate failed calibration are explicit. |
| F19-AC02 | Cohort medians, faster arm counts, authority/product split, mandatory gate holds, observed usage and unknown owner/maintenance inputs. |
| F19-AC03 | ADR 0002 retains manual P1 gates and defers Symphony, tied to the observed staged overhead and limited evidence. |
| F19-AC04 | T02/T05 carry case-specific fidelity limits. Results do not authorize a broad rollout. |

[ADR 0002](../adr/0002-retain-manual-gates-after-f19.md) records the current
decision. The conclusions concern these controlled fixtures and settings.
F17 adaptive routing, extended professional-role performance, real owner
interventions, actual spend and production integration remain unmeasured by
this study.
