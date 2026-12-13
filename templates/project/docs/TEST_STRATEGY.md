# Test Strategy

Status: project-specific content and approval required.

## Scope and commands
Define relevant unit, integration and acceptance checks for this product.
`python3 scripts/check.py` verifies the installed Factory pack before running
product tests. An empty, fully skipped, or failing product suite fails
validation even when the pack is valid.

Use `python3 scripts/select_role.py --verify-pack` for the offline pack check on
its own. Add `--approved-pack` with the path to an independently approved source
revision and pack digest to check provenance. The default local check establishes
integrity, with provenance reported as unverified. Keep an approved pin outside
the application checkout and preserve publication validation when adapting the CI
command.

## Acceptance mapping
Each approved criterion needs pass/fail/not-run evidence at the current commit.
Include relevant boundary, failure and regression cases.

## Environments
Record runtime, test data, privacy limits and checks that cannot run locally.
