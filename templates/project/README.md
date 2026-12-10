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
pinned snapshot. See `.factory/manifest.json`; update from the central factory
installer and do not edit managed prompt files locally.
