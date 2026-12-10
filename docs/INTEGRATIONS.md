# Integration inventory and verification

| Connection | Observed state | Required evidence |
| --- | --- | --- |
| Desktop → GitHub connector | Organization installation 191164251 scoped to both repos; read/write verified by pilot publication and draft PR | Both PRs published; native pilot Linear linkage verified |
| Shell → GitHub CLI | Unavailable: gh missing | Use the verified scoped connector; separate CLI auth is not required for this route |
| Browser → GitHub | Authenticated; two Public repos and scoped app verified | Owner-approved factory PR 3 merge and pre.4 release verified; pilot PR 2 pending approval |
| Desktop → Linear | Callable after app restart; ENG-2 create/read/update/comment/child/dependency verified; Free, ENG, states and seven views read back | Cloud delegation result remains |
| Local Codex → Linear MCP | Endpoint setup pending successful CLI/OAuth | Actual MCP tool list and read/write operations |
| Linear ↔ GitHub | Native PR links verified; six PR status actions read back as No action | Fresh pilot PR 2 draft/ready observations preserve state; factory PR 3 merge preserved ENG-4; bounded evidence below |
| Linear → official Codex | Owner-approved OAuth completed for Engineering only | Three mention requests received; all failed before launch with no available environments |
| Codex Cloud → repository skills | Pilot environment published/runnable; direct Cloud verification of exact candidate passed 13 tests and read committed instructions | Native Linear environment discovery still fails |
| ChatGPT → Linear/GitHub | GitHub read observed in this session only | Test each surface's read/write tool access separately |

## Official Linear MCP

Use `https://mcp.linear.app/mcp`, Streamable HTTP and OAuth; scope to ENG where
the consent dialog permits. Read-only roles can use read-only authorization or
`https://mcp.linear.app/mcp/readonly`. Do not replace it with a custom hosted server.
Use only tool names actually advertised by that connection.

Verification matrix: list/read teams, projects, issues and labels; retrieve one
issue; create a pilot issue; update it; add/read comment; create/read child and
dependency relationships when supported. Record unsupported operations rather
than inventing them. A plugin catalog listing is not a successful MCP operation.
See [official MCP docs](https://linear.app/docs/mcp).

## Native GitHub and Codex

Default to the two requested repositories for new connections. On 2026-12-10
the owner directly installed Linear Code for all current and future organization
repositories; that observed exception is preserved, including code/workflow write
permissions. It does not authorize paid Linear coding or review sessions.
Read back configuration and use an actual issue ID in branch and PR. Confirm
linking, PR state and permitted transitions on a real event. Default merge-Done
automation must not bypass owner/review/QA gates.

The [official Codex integration](https://linear.app/integrations/codex) requires
an eligible account, connected GitHub and Codex Cloud environment. From Codex
settings install the Linear agent; authorize only intended team/repositories.
Use a fully prepared test issue naming the exact repo/environment. Verify the
agent receives description, criteria, comments, AGENTS.md and skill references,
then returns artifacts to Linear. A task may still require human PR creation.
Record what actually happens. Do not substitute Linear's usage-priced cloud
coding sessions or assume subscription includes OpenAI API credits.

## Free manual fallback

Use the current desktop/local Codex session with the selected role. Read the
actual ticket through Linear MCP when available; otherwise the owner can pass a
complete approved ticket export and reconcile state manually. Clone/open the
public repository, use a task branch, implement, test, open a PR through the
authorized GitHub surface, get separate review/QA and request merge approval.
Manual ticket transfer is an operational fallback, not proof of MCP E2E.

For ChatGPT as CTO, connect the available Linear/GitHub apps and test read/write
capabilities there. A ChatGPT app does not automatically expose local files or
authorize Codex Cloud. If ChatGPT cannot write tickets, hand the approved
requirements to Business Analyst in Codex with actual Linear MCP tools.

## Current operational route

The desktop/manual route is tested: read live ENG-3 through the connector, run
13 pilot tests locally, write the result and read it back. A separate direct
Cloud run verified committed instructions and the published candidate. Native
Linear delegation returned an environment-discovery error three times, including after
publication. Use the manual route while diagnosing that limitation; separate CLI
MCP remains unverified. See [bounded verification evidence](CLOUD_VERIFICATION.md).

The post-restart request also failed before launch. ENG-5 now tracks that native
route separately. The verified manual route is the accepted master-task fallback
for pilot progression; it does not establish event-driven operation.

## PR automation correction — 2026-12-10

Live Engineering Rules showed PR open → In Progress, review activity → In Review,
and merge → Done, contradicting the earlier configuration record. All six PR
events are now No action, verified after reload. Parent/sub-issue/stale auto-close
remain off. ENG-4 was restored to Backlog. This is configuration readback; a new
controlled PR-event test is still needed for provider behavior acceptance.


## Follow-up verification and legacy diagnosis

On 2026-12-10, a fresh Engineering Rules readback confirmed all six PR actions
remain No action and parent/sub-issue/stale auto-close remain off. Opening linked
pilot PR 2 left ENG-11 In Progress with unchanged state history; its native PR
attachment appeared. After an explicit coordinator move to Code Review, marking
PR 2 ready for review preserved Code Review and its state-history start. Factory
PR 3 readiness/merge also left ENG-4 In Progress.
See [bounded observations](evidence/integration-followup.json). ENG-6 remains open
until the required event cases and independent assessment are complete.

Current Cloud inventory still reports factory-pilot ready/runnable, and the
existing GitHub connection is visible. Official documentation distinguishes
[Codex Cloud (Legacy)](https://learn.chatgpt.com/docs/environments/cloud-environment),
used for Linear/GitHub integrations, from current Cloud environments. The
legacy environment-settings link redirects to ChatGPT home in this session;
its repository mapping could not be inspected. Routing mismatch is a hypothesis,
not a proven cause. No new mention, access grant or billing change was attempted.
ENG-5 stays Blocked; use the verified desktop route until legacy settings become
accessible or provider evidence resolves the mismatch.
