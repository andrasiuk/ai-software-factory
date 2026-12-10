# Integration inventory and verification

| Connection | Observed state | Required evidence |
| --- | --- | --- |
| Desktop → GitHub connector | Organization installation 191164251 scoped to both repos; read/write verified by pilot publication and draft PR | Both draft PRs published; live Linear linkage remains |
| Shell → GitHub CLI | Unavailable: gh missing | Interactive auth and actual repo access |
| Browser → GitHub | Authenticated; Free organization, two Public repos, scoped app and enabled CI verified | Pilot PR and hosted result verified through connector; no merge |
| Desktop → Linear | Callable after app restart; workspace/projects and real ALI-2 create/read/update/comment/child/dependency verified | Settings UI, plan, custom workflow/views and native integration |
| Local Codex → Linear MCP | Endpoint setup pending successful CLI/OAuth | Actual MCP tool list and read/write operations |
| Linear ↔ GitHub | Not configured/verified | PR linking and safe status events in Factory Pilot |
| Linear → official Codex | Not configured/verified | Account entitlement, environment, task launch and returned result |
| Codex Cloud → repository skills | Environment inventory accessible; default config ready/runnable, repositories empty | Repository association and actual Cloud task reading AGENTS.md/skill remain unverified |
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

Connect the official GitHub integration only to the two requested repositories.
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
