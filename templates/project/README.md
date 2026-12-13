# {{PROJECT_NAME}}

Project scaffold from AI Software Factory. Product and remote setup are pending.
This scaffold is not a completed application and deliberately fails its check
until meaningful application tests exist.

## Start
Read `AGENTS.md` and `docs/PRODUCT_SPECIFICATION.md`. Fill project-specific
requirements, architecture, test strategy and `.factory/project.json` connection
links. Add an MIT LICENSE for original work and retain third-party notices. Create the separate public GitHub repository and matching Linear Project.

Run `python3 scripts/check.py` with Python 3.11+. No dependencies are required by
the scaffold; select an application stack only after the design is approved.

The selected role pack under `.factory/` and `.agents/skills/` is a managed,
pinned snapshot. See `.factory/manifest.json` for the installed roles and their
order and `.factory/project.json` for the bootstrap profile. The `managed`
profile includes Project Manager for default role selection. For a pack without
Project Manager, select an installed role explicitly. Update the pack from the
central installer using its original ordered role list.
