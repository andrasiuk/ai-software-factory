# GitHub workflow

The owner created [andrasiuk](https://github.com/andrasiuk), verified as GitHub
Free. The public repositories [ai-software-factory](https://github.com/andrasiuk/ai-software-factory)
and [factory-pilot](https://github.com/andrasiuk/factory-pilot) now exist; Issues
are disabled to avoid duplicate task state. Their local origins are configured.
Scoped connector installation 191164251 is verified. Pilot branches and draft
PR 1 and the central clean snapshot/open PR 1 are published. Reuse these targets.

The owner explicitly selected public open-source products and MIT licensing.
Before mutation verify owner, visibility, existing content, redistribution rights
and plan. Each future application uses its own public repository. Scope
integrations to the intended repositories only.

## Initial publication

Local central work is on `setup/factory-v1`. Git commits use an explicit
`AI Software Factory automation <factory@localhost>` identity because no user
Git identity was configured; global identity was not changed.

Pilot publication used the connector Git-data API: initial main contains the
scaffold, and the task branch imports the three later source snapshots. Tree
hashes match exactly; Source-Commit trailers and recorded mapping preserve
provenance while GitHub-authored commit identities differ. Local history remains
intact. Anonymous fetch and a zero-diff check verify the published candidate.

Central local history contains the former Lyra copy and must not be pushed to a
public remote. Publish only the current clean tracked snapshot, with no Lyra
source, onto a task branch based on a minimal public README/LICENSE bootstrap.
Never force-push or rewrite local history. Record source/tree/remote mapping and
verify the published tree. Use the fetched public branch as the base for future
changes; retain local historical refs without publishing them.

## Normal delivery

Use `feature/ENG-12-description` or `fix/ENG-12-description` with the actual
Linear ID. PR title: `ENG-12: Concrete outcome`. Include the real issue URL in
the body, tests and current-head evidence using the PR template. A local pilot
identifier must never be represented as a real Linear issue.

Read AGENTS.md before work. Keep one task per branch and worktree for concurrent
engineering. Do not force push, delete history or modify another worker's branch.
Independent review and QA must refer to the current head; new changes invalidate
old evidence. Owner approves the concrete merge. No automatic merging.

## CI and protection

`.github/workflows/validate.yml` checks structure, docs, configurations, templates,
role versions, Python syntax and local behavioral tests. It uses a pinned
checkout, read-only token, five-minute job and cancellation. It is not live-run
evidence. The owner authorized free-tier execution; `FACTORY_CI_ENABLED=true` is
now saved in both existing repositories after the [cost policy](COST_POLICY.md)
checks. Both repositories have passing hosted runs. New repositories retain
the opt-in guard until their allowance and paid-overage block are verified.

Both public repositories have a classic `main` protection rule, saved and read
back in Settings → Branches on 2026-12-10: require PR, `validate` from GitHub
Actions, an up-to-date branch, resolved conversations, and enforcement for admins.
Force pushes and deletion are disabled; no bypass actors are configured.

Required GitHub approval count is zero because the owner and agent connector
share one account: separate agent sessions are not separate GitHub approvers.
Independent review/QA and explicit owner merge approval remain procedural gates.
A green or skipped GitHub status alone is not proof of those approvals or a real
test execution; inspect the job and evidence. No protection-rejection write was
attempted against main. Configuration is verified, not a destructive enforcement test.

To amend a rule, open the repository's Settings → Branches → main → Edit, review
the concrete change, save and read it back. Reducing protection requires separate
owner approval. Future projects need their own configured rule after first CI.

## Bind CI to the current PR

Use the approved issue's GitHub attachment and the live Factory target before
collecting evidence. Keep the private operator context outside the checkout.
The collector is an operator procedure. The offline verifier authenticates no
provider and writes nothing to GitHub or Linear.

1. Re-read the issue attachment, GitHub repository, the open PR, its base
   branch, its current head and the temporary test-merge commit. Record the
   numeric repository and PR IDs. Use the independent branch tip for the
   current base SHA. On a closed PR, the REST PR merge field can describe the
   actual merge. Preserve those closing observations as history.
2. Read the enabled workflow by its approved path and confirm its provider ID.
   Inspect the workflow and runner source in the exact tested checkout and
   match it to the approved validation contract. Validate the existing job
   and required checkout/test invocation. A run label or a pasted log alone
   cannot establish source provenance.
3. Identify the latest applicable run for this workflow and PR revision.
   Re-read that run and its latest attempt. Use the API for **jobs in a
   specific attempt**, then read the exact job's full log. The connector
   provides both reads. Refuse ambiguous applicable runs or attempts. Match the
   successful `validate` job and its successful opt-in, checkout and
   `Validate offline` steps. Extract exactly one bounded record from the
   last step using its provider timestamp interval and the runner's command
   group. No raw log is included in the decision or in the PR.
4. Read the exact checkout commit from the same GitHub repository. For a
   `pull_request` run, verify the ordered parents against the current base
   and PR head and compare the checkout SHA to the live temporary merge.
   Missing direct PR associations in the run response can be corroborated
   by the independently read PR, its live test merge and parent tuple, and
   the trusted step's event, repository, PR and attempt fields. If their
   relation cannot be established, leave the result `unknown`.
5. Check the prepared offline context. Re-read before an authorized PR
   edit. Use the current body containing one marker pair. Compare the
   produced body against the previously read revision, update only the
   proposed text through the connector, and re-read. On a concurrent body,
   scope, repo, PR, head or base change, refresh that observation. Ownership
   and permission to merge are separate decisions.

The operator keeps a current `scope_context.pr_evidence` mapping alongside the
approved scope and task reference. Copy only the allowlisted fields below.
Names in backticks are the normalized keys, and provider fields may be nested.

| Object | Populate from the independent observation |
| --- | --- |
| Root | `linked_pr_number` from the exact issue attachment, `current_base_sha` from the live base ref |
| `pr` | `number`, `state` (open), `base_ref`, `base_sha`, `head_sha`, numeric `base_repository_id` and `head_repository_id`, and `test_merge_sha` from the **open** PR's merge field |
| `workflow` | `id`, `repository_id`, `path`, and `source_verified: true` only after inspection of the tested workflow and check code |
| `run` | `id`, `repository_id`, `head_repository_id`, `workflow_id`, `path`, `event`, `head_sha`, `status`, `conclusion`, `attempt` from the observed run, and the separately confirmed `latest_applicable_id` and `latest_attempt`. If present, normalize native PR associations to `pull_request_numbers`; the empty list does not identify a PR |
| `attempt` | `run_id` and `number` from the exact attempt resource used for the job lookup, plus the single `job` object named `validate`. Include job `id`, `run_id`, `name`, `status`, `conclusion`, and observed `steps` with `name`, `number`, `status`, `conclusion`, `started_at`, `completed_at` |
| `checkout` | `sha`, `repository_id` from the checked Git object origin and ordered commit `parents` (SHA strings) |
| `capture` | `job_id`, `step_number`, and allowlisted `record` from the `capture` subcommand |
| Optional `history`, `versions` | Previously verified same-PR `history` rows with `run_id`, `attempt`, `repository_id`, `pr_number`, `head_sha`, `base_sha`. Separate observed `versions.main_sha`, `versions.actual_merge_sha`, and `versions.installed_pack` with `version` and `sha256` |

The runner writes one `FACTORY_CI_EVIDENCE_V1 ` JSON line of at most 2 KiB,
after successful actual tests and a recheck of the Git HEAD captured before
validation. It binds the execution count to the checkout, run, attempt,
repository and PR event when applicable. Skips and expected failures do
not increase the count, including skips reported by fixtures or subtests.
The check scripts keep ordinary local output.
`workflow_dispatch` records carry the dispatched checkout and cannot qualify
the `pull_request` evidence gate. PR head, base, test-merge checkout, and
actual merge SHA are distinct facts, even if some provider fields differ by
event. No additional job, write scope, artifact or cache is required.

Use private files for the exact attempt job object, job log, v2 evidence,
operator context, and read-back body. Set the record's `tests.evidence` to the
verified run's canonical `https://github.com/<owner>/<repo>/actions/runs/<id>`.
The private `capture` output fits directly under `pr_evidence.capture`.

```bash
python3 scripts/pr_evidence.py capture private-job.json private-job.log
python3 scripts/pr_evidence.py verify current-evidence.json --context current-context.json
python3 scripts/pr_evidence.py render current-evidence.json --context current-context.json --body current-pr.md
```

The verify command checks current CI before review. Separate gate commands
still assess the independent Code Review and QA attestations against the head,
target and approved scope. Rendering fails on missing, duplicate or malformed
section markers. It preserves outside text and emits only controlled statuses,
hashes, safe links and criterion IDs. The displayed IDs use UTF-8 percent
encoding where needed, while their evidence remains keyed to the approved
normalized IDs. The renderer refuses an updated body over the same byte
limit as the input. When the observed head or base changes,
supply old links as history and collect fresh current proof. Missing live
links remain `unknown` and can be tracked for the integrated F15 scenario.

Rollback is a reviewed change restoring the prior workflow commands and
validator together while retaining the existing `validate` job and read-only
permissions. A prior workflow cannot produce F06 evidence. Keep the new
readiness decision pending if a rollback leaves the link unverified.

## Validate one owner-authorized merge

`ready_to_request_merge` uses current scope, independent Review/QA and the
verified PR run to prepare an owner decision. The F06 PR section uses this
readiness result. Ordinary readiness and summary flows do not read the
[private owner receipt](../templates/reports/merge-approval.json).

After the owner explicitly approves one PR at its concrete base and head,
the operator verifies the decision and checks for revocation in the trusted
coordination channel. Store the separate receipt outside the checkout.
Set `schema_version` to `1`, `decision` to `approve_merge`, and `revoked`
to `false` only after that verification. The evidence reference identifies
the concrete merge decision separately from the scope approval. Use the same
verified repository, stable task target, `main` base ref, base and head SHAs,
PR number and scope digest that were presented to the owner.

Re-read provider facts after the decision and use the exact same observations
for the existing private context and these additional fields:

| Context field | Independently observed value |
| --- | --- |
| `pr_evidence.pr.draft`, `pr_evidence.pr.merged`, `pr_evidence.pr.mergeable` | Boolean values from the same GitHub PR read as the head, base and state. A null mergeability value is unresolved. |
| `merge_observation.github_observed_at`, `merge_observation.linear_observed_at` | Timezone-aware ISO 8601 timestamps for the GitHub and Linear reads, no older than five minutes. |
| `merge_observation.linear_status`, `merge_observation.claim_conflict` | Actual current task status and whether a conflicting claim exists, from the same Linear read as the task reference and target. |
| `merge_observation.operator_route` | `{"name":"github_merge_pull_request","expected_head_sha_supported":true}` when the trusted operator verified the permitted connector route and its expected-head support. |

An authorized result produces one offline plan for the operator. Keep the
plan and receipt private. At a separately authorized invocation, re-read
the target base and head immediately before submitting. If the operation
has changed or the client's expected-head support is unavailable, stop
and refresh the evidence. Use the plan's original `expected_head_sha`
for the connector input, which maps to `sha` in the
[GitHub merge REST API](https://docs.github.com/en/rest/pulls/pulls#merge-a-pull-request).
The API checks the head on submission. The operator's base check is a
separate read. A `409` requires a fresh read without a retry or SHA
substitution. Tests model this with an offline fake transport.

## Publication safety

Follow [the security policy](SECURITY.md#before-every-publication-including-connector-writes)
before sending any Git object or PR text. Public draft branches are already public
before CI/merge review. Local hooks cannot intercept connector writes. The
[publication audit](PUBLICATION_AUDIT.md) records bounded scan coverage and residual risks.

## Authorized initial-history cleanup

The owner's explicit 2026-12-10 privacy request authorized a one-time replacement
of the initial factory task-branch history with a sanitized snapshot. This is
complete for advertised Git refs; provider-side cached access remains pending.
See [History cleanup](HISTORY_CLEANUP.md). Main protection was not weakened and
no merge occurred. Normal no-force-push rules still apply. Use the clean local
branch or a fresh clone; never merge or republish the private original history.

## Required validation and scaffold upgrades

The required validate job must execute, not be skipped. An unset or false
`FACTORY_CI_ENABLED` fails its first step before checkout/tests. This starts a
runner; disable Actions workflows before publishing a new repository until
zero-cost execution is established, then enable and verify a real run.

Role-pack installation updates managed prompts only. Existing projects also
need an explicit tooling migration: compare `scripts/publication_guard.py`,
`scripts/check.py`, `.githooks`, workflow files and AGENTS public-content policy.
Preserve product-specific checks, enable hooks in each checkout and verify a
synthetic private-path rejection in an isolated copy. Never overwrite local
project customizations without reconciling their purpose.
