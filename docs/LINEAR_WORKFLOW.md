# Linear workflow

Target workspace supplied by owner: https://linear.app/aliaksei-andrasiuk/.
Workspace/team/projects/statuses/labels have been read back through the connector.
The account plan still needs UI verification. Do not create a replacement workspace.

`config/linear-workflow.json` is the desired configuration, not a provisioning
receipt. Team: Engineering (`ENG`); projects: AI Software Factory and Factory
Pilot. Use one team. The existing ALI team was reused for both projects;
Engineering/ENG naming, custom states and views remain settings-UI work. Existing
Feature/Bug labels satisfy feature/bug semantics; do not duplicate them only for
letter case. Real pilot: ALI-2; child/dependency: ALI-3. Read existing entities
and reuse IDs before adding. See [observed receipt](evidence/linear-verification.json).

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
Create the seven views from manifest filters if the actual Free workspace permits
them; otherwise use saved/manual filters and record that limitation.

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
