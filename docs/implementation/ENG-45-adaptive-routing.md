# Adaptive routing advisory

[ENG-45](https://linear.app/aliaksei-andrasiuk/issue/ENG-45/f17-route-roles-models-and-reasoning-proportionally)
implements F17 as a read-only input to the
[existing coordinator](../COORDINATOR.md#technical-routing-before-implementation).
Tech Lead supplies structured task facts. The selector checks the actual role
registry and proposes a specialty or states which prerequisite needs attention.
The coordinator and its current [delivery gates](../SDLC.md) still govern the
handoff. Automatic settings selection is off unless a separately approved policy
explicitly enables it. There is no launch, model call, config change or merge.

| Task facts | Next role before a normal delivery handoff |
| --- | --- |
| Product behavior or criteria unresolved | Business Analyst |
| Architecture, permissions or integration contract unresolved | Solution Architect |
| Independently complex frontend and backend changes | Tech Lead for decomposition |
| UI within an accepted API | Frontend Developer |
| Server, data or accepted server integration | Backend Developer |
| Small UI, API and persistence slice | Full-stack Developer |
| Build, CI or approved local runtime | DevOps Engineer |

A recommendation names the role, pinned version and rationale. It explains
when settled requirements or an accepted design let the team reuse earlier work.
A missing or invalid required pin holds the affected recommendation. Application
mode checks the deployed application manifest, exact checkout/origin, membership,
head and task branch. It never substitutes a central specialist. Independent
review and QA roles must also be present and verifiable for implementation advice.
A worker-only pack can use its existing approved external coordinator.

## Profiles and settings

These are the relevant profile rules from the
[historical ENG-16 design](https://github.com/andrasiuk/ai-software-factory/blob/30e082ae1bf9e976eeccbbccd825e2e70021c637/docs/COORDINATOR.md)
and [evaluation protocol](https://github.com/andrasiuk/ai-software-factory/blob/30e082ae1bf9e976eeccbbccd825e2e70021c637/docs/ROLE_EVALUATION.md).

| Profile | Conditions |
| --- | --- |
| FAST | Mechanical work with a known pattern and resolved scope and design |
| STANDARD | Ordinary scoped engineering |
| DEEP | Material uncertainty within accepted scope, security or reliability risk, or an accepted integration design |

Readiness, tests, independent Code Review, independent QA and the owner decision
stay required for every profile. Explicit boundary risk or integration selects
DEEP even if the remaining implementation looks mechanical. If a new risk changes
the required architecture or product scope, route to architecture or scope review
first. Compare efforts on the same model and host before comparing model changes.

A model setting is an exact `(model, reasoning_effort, profile)` tuple. The first
approved tuple for the proposed profile that the host independently confirms
available and included or free is eligible. No Cartesian product or implicit
upgrade is assumed. The operator verifies capacity and cost under the
[cost policy](../COST_POLICY.md). Unknown or paid entries cannot establish
support. A duplicate tuple in either input invalidates that input. If selection
is disabled or unsupported, an exact still-permitted, verified existing route
may be retained when its profile is at least as strong as the proposed profile.
Otherwise the advisory holds and the operator can re-establish evidence or use
the existing manual process. Neither result authorizes a worker launch.

`task_profile` reflects task complexity. `recommended` and `observed` are separate. A verified actual-settings receipt can
report partial facts. Each unobserved field remains `null`. The output names
the exact binding digest and sanitized observation, policy and actual-settings
evidence IDs when present.
An available model entry, a configured default, an exact recommendation and
settings observed in an actual turn are different types of evidence.

## Offline use

Keep the two input files private. The operator verifies their provenance and
records the stable evidence IDs before asking the helper to evaluate them.
Use short opaque IDs and the exact installed host model and effort identifiers.
Do not place raw logs or account details in an input or its evidence ID.

```sh
python3 scripts/recommend_route.py ../private/routing-snapshot.json
python3 scripts/recommend_route.py ../private/routing-snapshot.json \
  --policy ../private/routing-policy.json
python3 scripts/recommend_route.py ../private/app-routing-snapshot.json \
  --policy ../private/app-routing-policy.json --target ../app-checkout
```

The [test fixture](../../tests/test_recommend_route.py) builds complete synthetic
input records for both modes. Supply the following fields.

- Snapshot schema version `1`. Set `target_mode` to `factory` or `application`.
  Include `run_id`, `host`, the structured `task`, `scope_context` and the fresh
  `observation`. Application mode also requires its exact `branch` and
  `application_binding`, using the [existing approved and observed binding](../COORDINATOR.md).
- Task facts include `change_type` (`ui`, `api`, `vertical_slice`, `integration`,
  `infrastructure` or `split`), `complexity` (`mechanical`, `routine` or
  `material`), and booleans `requirements_clear`, `design_accepted` and
  `material_risk`. Set `design_accepted` only when the design covers the
  declared change and risk.
- Scope context supplies the verified stable target, exact `head_sha`, the
  current Linear `scope_description` and independently verified
  `trusted_approval` following [Scope v1](../SDLC.md#structured-scope-evidence).
  Both the policy and observation carry the same exact `binding`. It includes
  target, head, scope hash, run ID, host, checkout ID, selected role/version,
  registry SHA-256 or approved application manifest, and selected instruction
  hashes. The local [role resolver](../ROLE_SELECTION.md#offline-resolver)
  provides the checkout identity, version and instruction hashes.
- The separate policy has schema version `1`, its binding, `verified: true`,
  `revoked: false`, an independent `evidence_id`, `approved_at`, `enabled`,
  ordered `allowlist` of exact tuples, and `max_corrections` (0–2, bounded by
  the current delivery policy). One tuple has fields `model`, `reasoning_effort`
  and `profile`. Obtain approval specific to this run and binding.
- A matching `observation` includes `verified: true`, `observed_at`, a
  distinct `evidence_id`, the operator's `execution` read-back, `active_claim`
  (explicit `null` when clear), `stopped` and `capabilities`. Each capability
  row holds `settings`, `available` and `access` (`free`, `included`, `paid`
  or `unknown`). The read-back may be at most five minutes old and must
  follow the current approval. Optional `existing_route` and `actual_route`
  receipts each contain `verified`, `evidence_id` and `settings`. An actual
  settings receipt can use `null` for unknown values. Use a distinct evidence
  ID for each verified fact. Scope, policy and host-capability IDs cannot
  stand in for observed settings, an existing route, a risk signal or a
  previous failure. Optional receipts that reuse an ID cannot attest either
  conflicting fact.

A `recommend`, `retain_existing`, `needs_prerequisite` or `propose_escalation`
result exits 0. Check the action before using any settings. A `hold` exits 1,
including malformed input. Invalid private filenames or input fragments are
omitted from errors.

## Escalation

With a known idle or failed execution and an explicitly free claim, the
operator may supply an independently verified `escalation_signal`. Use
`kind: new_risk` and an empty `independent_failure_ids` list, or
`kind: repeated_error` and two distinct failure evidence IDs from the settled
run. The signal has its own `evidence_id` and `verified: true`. The snapshot
also supplies the observed `corrections_used` and `escalation_used` from the
retained run. Pending, running, unknown or stopped executions hold. A failed
result by itself never proposes an ordinary retry.

An available deeper policy tuple can be proposed once per run from a still
permitted FAST or STANDARD route. The proposal cites the evidence and remaining
correction limit. Its stable ID identifies that run's single escalation even if
the risk evidence or head changes. Repeated evaluation without a state change
produces the same proposal, with no consumed budget or persisted state.
Before handoff, the operator re-reads current authority, scope, head, host,
claim and corrections, records whether the run used its escalation, and uses
the existing gated delivery workflow. If already DEEP, the limit was used,
or a stronger permitted tuple is missing, reassess instead of switching settings.

## Evaluation and limits

Run the focused selector tests and the normal Factory check:

```sh
python3 -B -m unittest discover -s tests -p test_recommend_route.py -v
python3 -B scripts/check.py
```

| Case | Input | Expected result and developer check |
| --- | --- | --- |
| F17-AC01 · UI | Mechanical change with the accepted API | Frontend, FAST, settled scope and design explain omitted stages. |
| F17-AC01 · API | Validation-only server change | Backend, STANDARD, exact current role version. |
| F17-AC01 · Missing context and pin | Unclear UI requirements, bound app missing Frontend, changed app instruction bytes | BA first when requirements are unclear. Missing or changed role pins hold without substituting a worker. |
| F17-AC02 · Vertical slice and integration | Bounded cross-layer change; accepted server integration with mechanical implementation | Full-stack and STANDARD; Backend and DEEP for integration. Independent quality and owner gates remain in both cases. Unresolved integration design goes to Architect first. |
| F17-AC02 · Capability limits | Stale or future observation, unverified host, unknown or paid access, mismatched effort, two exact permitted candidates | No route on stale, unknown, mismatched or paid-only inputs. Policy order chooses one eligible tuple. Independent partial actual settings are preserved. |
| F17-AC03 · Escalation | Known failed outcome, two distinct failures, unconsumed correction budget and an available DEEP tuple | Traceable DEEP proposal. Identical failure IDs, pending work, occupied claim, used limit or scope mismatch hold. |
| F17-AC04 · Comparison boundary | Same synthetic fixture, vary task risk and completeness | Deterministic recommendations and refusal paths can be reproduced. Actual role quality, handoff churn, savings and defect escape rates need controlled trials. |

The developer checks above use synthetic provider facts, including the model and
effort names. They prepare the exact candidate for separate Code Review and QA.

On 2026-12-14, a separate local host preflight observed desktop app-server version
`0.176.0-alpha.10`. Its stdio session initialized with existing ChatGPT
authentication. The catalog listed eight entries and reported
`gpt-6.2-sol` with `low` as its default pair. No model turn ran. The catalog
did not verify a usable Factory profile tuple, available entitlement, an
approved automatic rule or actual execution settings. This observation does not
seed the selector's fixtures or enable a production policy.

The pilot covers the advisory path for Backend and Frontend. Broader role
evaluation remains in
[ENG-4](https://linear.app/aliaksei-andrasiuk/issue/ENG-4/strengthen-and-evaluate-provisional-professional-role-prompts).
Real paired delivery measurements and routing benefits remain to be established
in [ENG-47](https://linear.app/aliaksei-andrasiuk/issue/ENG-47/f19-compare-factory-against-ordinary-codex).
