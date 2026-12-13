# Linear workflow

Target workspace supplied by owner: https://linear.app/aliaksei-andrasiuk/.
Workspace/team/projects/statuses/labels have been read back through the connector.
The Free plan was verified in the UI. Do not create a replacement workspace.

`config/linear-workflow.json` is the desired configuration, not a provisioning
receipt. Team: Engineering (`ENG`); projects: AI Software Factory and Factory
Pilot. Use one team. The existing team was renamed from ALI to Engineering/ENG
without replacing its identity or issues. All 12 target states and seven shared
views were configured in the UI and read back through MCP. Extra In Review and
Duplicate statuses are preserved. Existing
Feature/Bug labels satisfy feature/bug semantics; do not duplicate them only for
letter case. Real pilot: ENG-2; child/dependency: ENG-3, both Blocked. Read existing entities
and reuse IDs before adding. See [observed receipt](evidence/linear-verification.json).

## Project configuration and application bindings

The `projects` list names the projects covered by the configuration. Use
distinct display names. An additional configured project needs no Python
change. The common state categories and permitted transitions are checked
independently of that list.

The offline [handoff target helper](../scripts/handoff_target.py) supports two
separate operations. `inspect_application` reads only the installed role pack
for local inspection. `resolve_verified_application` also compares a private
operator-approved binding with the exact checkout, its effective GitHub fetch
and push origin, independently observed target IDs, the issue's observed Linear
membership, and the approved manifest digest. Both operations resolve the
application registry and selected instruction pins. The operator verifies
provenance and supplies the binding separately from ticket text.

The approved binding has `checkout_id` from local inspection, `origin` as a
credential-free GitHub remote, `target` with the
[Scope v1 target fields](SDLC.md#structured-scope-evidence), and
`manifest_sha256` for the exact approved manifest bytes. The separately
observed record has `target` and `issue_membership`, with the latter containing
the issue, workspace, team and project UUID fields from the actual issue
observation. Keep real bindings private. Both operations return role and pin
data without dispatching a worker or writing remote state.

## States and categories

| State | Linear category |
| --- | --- |
| Backlog | backlog |
| Analysis, Requirements Review, Ready for Development | unstarted |
| In Progress, Code Review, QA Testing, Changes Requested, Ready to Merge, Blocked | started |
| Done | completed |
| Cancelled | canceled |

Blocked is not completed. Record reason, dependency/owner, next action and previous
state. The manifest contains permitted transitions; native Linear status changes
are not assumed to enforce this graph. Follow [SDLC](SDLC.md) evidence gates.

Create the minimal initial label set in the manifest; add type/area/role labels
only when useful. Role labels are routing metadata, not distinct paid accounts.
All seven manifest views exist as shared Engineering views. Filters were checked
in the UI before saving; the connector verifies metadata, not filter definitions.
Ready for Agents requires Ready for Development AND agent-ready. Development
Board uses the six active development/review states. No view launches an agent.

## Setup and verification

Open workspace Settings → Teams → Engineering → workflow/status configuration.
Use the currently visible UI labels if menus differ. Configure category mappings,
then read them back through MCP where supported. Projects are shared under ENG.
Do not invent API methods for team/status/view creation if the exposed MCP tool
set lacks them: perform that setup in the UI and record observed values.

Create one test issue in Factory Pilot only after reading the exact team/project.
Read, update a harmless description field, comment and read back again. Reuse
that issue for the actual pilot when appropriate. Capture issue ID/URL, tool names,
timestamps and results in the implementation report. Test a child issue/relation
only when needed for the pilot decomposition; preserve the Free issue quota.

Linear is the single task tracker. Do not mirror this backlog into GitHub Issues.
A Ready status or `agent-ready` label does not launch Codex in Level 1.

## Native PR events

In Team settings → Issues → Rules → Pull request and commit automations, select
safe rules after inspecting actual availability. Draft/open PR may move an active
development task to Code Review; do not overwrite Blocked or unresolved changes.
Disable automatic Ready to Merge and Done unless their gates are guaranteed.
In MVP, review/QA/owner evidence is checked manually, then status is reconciled.
Use `Related to ENG-n` linking where automatic closing would bypass those checks.

The provider's default PR-merge → Done rule must be inspected and changed before
the pilot if it bypasses acceptance. See [official integration documentation](https://linear.app/docs/github).

## Verified native checkpoint — 2026-12-10

The owner installed Linear Code for all current and future organization
repositories. The installation includes code/workflow write access; this is an
owner-selected exception to the initially proposed two-repository scope.
Public GitHub comments remain disabled; GitHub Issues sync has no repositories.
All six PR-event transitions are set to No action, and automatic stale-issue
closing is disabled. Parent/child automatic closing is also disabled.

Updating the pilot PR title/body from ALI-2 to ENG-2 produced a native Linear
review card and linked activity. ENG-2 remained Blocked. This verifies linking
and status preservation for that update, not merge-event behavior or approved
Done. The original implementation predates creation of the Linear ticket.
