# Agent roles

The machine-readable source of truth is `agents/registry.yaml`. It uses the
JSON subset of YAML 1.2 so Python's standard library can read it without a
dependency. Do not maintain a second roster or full prompt in skill wrappers.

New factory conversations default to PM; explicit English/Russian activation
selects a canonical role and retains its pinned version for later turns. See
[selection, recovery and availability rules](ROLE_SELECTION.md). Registry schema
2 keeps the eleven operational entries in `roles` and one owner-only strategic
AI Systems Architect 1.0.0 in `owner_roles`. AI Architect/CTO refer to that owner
role, never Solution Architect. The installer and coordinator continue to use
only operational roles. The owner role is a source-derived candidate present in
[Factory PR 5](https://github.com/andrasiuk/ai-software-factory/pull/5). The
[ENG-12 evidence](implementation/ENG-12-behavioral-validation.md) covers
selection and recovery behavior. Strategic role competency requires its own
representative evaluation.

The requested roles are Business Analyst, Project Manager, Solution Architect,
Tech Lead, Frontend Developer, Backend Developer, Full-stack Developer,
Code Reviewer, QA Engineer, DevOps Engineer and Prompt Engineer.

Each role has a canonical file under `agents/prompts/`. Prompt Engineer is
version `2.0.0`. PM `1.3.0` defines the
[owner work modes](OPERATING_GUIDE.md#direct-the-pm). BA, Tech Lead, Backend,
Frontend, Reviewer and QA have `1.2.0` candidates. Architect, Full-stack and
DevOps are `1.1.0`. The shared local application security baseline is in
contract `1.1.0`.
Combine that file with `agents/prompts/contract.md`. Each `.agents/skills/`
entry links to those two files. The prefix `factory-` avoids collisions with
existing personal roles such as `business-analyst`; it changes no responsibility.

## Current maturity

Owner clarification on 2026-12-10: **all eleven role prompts are provisional
baseline instructions, not final professional profiles**. The versions identify
reproducible snapshots; they do not certify professional completeness. Workflow,
authority and handoff rules exist, but role-specific engineering judgment and
representative behavioral evaluation need further work. Backend and frontend
have not each completed a dedicated professional task evaluation.

[ENG-4](https://linear.app/aliaksei-andrasiuk/issue/ENG-4/strengthen-and-evaluate-provisional-professional-role-prompts) tracks competency gaps, Lyra DEEP authoring and independent
behavioral evaluation, starting with Backend Developer and Frontend Developer.
It was observed in Backlog on 2026-12-14. The current role candidates include
architecture/full-stack decisions, technical routing and distributed security
responsibilities. See the
[authoring and evaluation record](ROLE_EVALUATION.md). Independent behavioral
evaluation remains pending; the owner-installed Lyra is unchanged.

PM coordinates the flow; Tech Lead selects the implementation role with a short
component-based rationale. Architect handles material design gaps; ordinary work
reuses accepted design. See [routing](COORDINATOR.md#technical-routing-before-implementation)
and [security ownership](SECURITY.md#application-security-including-local-docker).

The infrastructure merge and a small CLI pilot do not close this follow-up or
prove the professional quality of every role. Existing roles may support bounded,
supervised work; report their limits rather than calling them final.

## Use and distribution

Example invocation: `$factory-business-analyst` with an issue URL and target
repository. If the host has not refreshed skill discovery, explicitly instruct
it to read the skill and both referenced files. Discovery is not verification
of tool permissions or of Cloud availability.

The owner or authorized coordinator launches a role as a separate session.
Use a different session/worker for independent Code Review; one shared GitHub
identity cannot provide a second human GitHub approval. Record session identity
and current commit in review evidence. QA must inspect acceptance criteria,
not merely repeat a developer's success statement.

Lyra is an unchanged dependency skill, not a twelfth employee. Prompt Engineer
reads it before creating or improving roles. See [provenance](LYRA_PROVENANCE.md).

The managed project installer copies selected roles plus the shared contract
and checksums. It records Lyra as an external dependency for Prompt Engineer but
does not copy its text. That role must read the existing user-installed skill;
when unavailable it stops prompt authoring only. Installed role copies are pinned
release snapshots; edits belong upstream. Conflicting local modifications block
an update. Old managed packs that included Lyra require explicit migration.

Role permissions remain procedural where tools share the owner's credentials.
Enforce read-only access through actual OAuth scopes/host sandbox when possible.
Do not describe prompt restrictions as a security boundary.
