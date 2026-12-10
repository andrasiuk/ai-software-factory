# Agent roles

The machine-readable source of truth is `agents/registry.yaml`. It uses the
JSON subset of YAML 1.2 so Python's standard library can read it without a
dependency. Do not maintain a second roster or full prompt in skill wrappers.

The requested roles are Business Analyst, Project Manager, Solution Architect,
Tech Lead, Frontend Developer, Backend Developer, Full-stack Developer,
Code Reviewer, QA Engineer, DevOps Engineer and Prompt Engineer.

Each role has a canonical file under `agents/prompts/`. Prompt Engineer is
version `2.0.0`. BA, PM, Tech Lead, Backend, Frontend, Reviewer and QA have
`1.1.0` candidates; the other roles and shared contract remain `1.0.0`.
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
It is In Progress after explicit owner authorization. Seven 1.1.0 candidates
now add professional decision guidance and PM session coordination. See the
[authoring and evaluation record](ROLE_EVALUATION.md). Independent behavioral
evaluation remains pending; the owner-installed Lyra is unchanged.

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
