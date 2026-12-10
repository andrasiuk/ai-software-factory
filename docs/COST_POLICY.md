# Cost policy

Additional recurring budget for MVP: **USD 0**. Existing owner subscriptions
are inputs, not evidence of free API usage. Never buy credits, upgrade plans,
change billing, add hosting, deploy paid infrastructure or enable paid automatic
coding/review without separate owner approval.

## Verified public terms and account state

As checked on 2026-12-10, [Linear Free](https://linear.app/pricing) lists two
teams and 250 issues. MCP/integrations are included. Usage-priced cloud coding
and automations are not automatically authorized by the presence of a Free plan.
Use one Engineering team and only useful tickets to preserve the quota.

[GitHub Free](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)
supports private repositories with limited features. Current documentation lists
a shared included compute allowance (USD 12 for Free); do not hardcode the older
2,000-minute assumption as a guarantee. Actual billing cycle, remaining allowance,
other usage and paid-overage behavior must be checked in the owner's account.
[Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
also distinguishes compute from storage allowances.

Account observation on 2026-12-10: organization `andrasiuk` displays GitHub Free,
USD 0/month. Its budget page displays Actions, Codespaces, Packages and Git LFS
each at USD 0 budget / USD 0 spent with **Usage blocked**. No budget or billing
setting was changed. Follow-up inspection verified **USD 0 used / USD 12 included**
compute and **0 GB used / 0.5 GB included** storage. The existing organization-wide
Actions budget has **Stop usage when budget limit is reached** checked and amount
**0**; the page also reports no payment method. Included-usage alerts are On.

At the owner's explicit request, `FACTORY_CI_ENABLED=true` was saved and read back
in both factory repositories. Actions are allowed and default workflow tokens
are read-only. Both workflows have actual successful hosted runs; see the
[factory evidence](evidence/github-publication.json) and
[pilot evidence](pilot/evidence/github-publication.json).
The zero-dollar budget caps paid overage, not the included allowance; GitHub
blocks additional usage after the allowance is exhausted. See [budget controls](https://docs.github.com/en/billing/how-tos/set-up-budgets).

## Execution policy

The owner subsequently selected public visibility for both repositories.
Standard GitHub-hosted Actions in public repositories are free and do not draw
from the included compute allowance, per the Actions billing source above.
The organization-wide USD 0 hard budget remains in place for billable usage;
public visibility does not make every GitHub service or runner type free.

Local validation uses Python standard library, no network and no hosted service.
Hosted CI has one short Ubuntu job, no matrix, schedule, artifacts or cache,
minimum token scope, cancellation of superseded runs and a five-minute timeout.
Required validation is unconditional. Its first shell step requires
`FACTORY_CI_ENABLED=true`; an unset/false value fails before checkout/tests.
A job-level skip would satisfy GitHub required checks without validation.
The guard starts a runner and is not a billing control. For a new repository,
disable the workflow in Actions before publication until cost approval is
recorded; then enable it and set the variable. Existing public repositories
already have approved free standard-runner execution.

Before enabling a new repository, verify Free plan, remaining included compute,
repository owner charged, no paid overage and no unrelated usage consuming the
allowance. Record the date/result in the audit. Do not alter payment/budget
settings yourself. If zero-cost execution cannot be established, leave CI
disabled and attach local test output to the PR. A skipped CI job is not a pass.

Native Linear PR linking/status rules may be used after testing their behavior.
Do not substitute usage-priced Linear Automations or Linear Cloud Coding for the
official Codex integration. Codex Cloud runs must use the existing subscription
within its actual allowance; never purchase overflow credits automatically.

## Paid alternatives (not enabled)

GitHub Team may add private-repository protections. Paid API orchestration or
hosted runners may support continuous dispatch. Compare verified current prices
and approve a concrete budget before changing this policy.

Initial implementation incurred no new service purchases or paid API calls.
Actual account invoice totals are not observable from this session.
