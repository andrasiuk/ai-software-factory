# Independent infrastructure review

Date: 2026-12-10. Reviewer: `/root/factory_review`, Code Reviewer prompt `1.0.0`.
Implementation worker: `/root`. Reviewed branch: `setup/factory-v1`.
Reviewed commit: `fb5a78b0412d57659556a069f71a0f989c6c61e3`.
Untracked `docs/pilot/` files were present; no reviewed implementation file was
changed by this review. No remote PR or live integration was available.

Decision at this commit: **Changes Requested**. Three reproducible P2 findings
remain; the normal check suite's green result does not cover these cases.

## Findings

### F-1 — Reject ancestor file conflicts before writing the instruction pack (P2)

Location: `scripts/install_skills.py`, lines 68–79 (`install` destination
preflight and write loop); `safe_path` checks symlinks but not non-directory
ancestors.

If an existing target contains a normal file named `.agents`, the destination
preflight accepts all intended paths because the final wrapper paths do not
exist. The write loop first creates `.factory/prompts/contract.md` and the role
prompt, then fails with `NotADirectoryError` when creating the skill directory.
The manifest is never written. A subsequent run refuses the newly generated
contract as an unmanaged destination. This leaves an apparently failed install
partially applied and requires manual recovery.

Reproduction, executed in an isolated temporary directory:

```python
target.mkdir()
(target / ".agents").write_text("existing user file")
install(target, ["code-reviewer"])
```

Observed: `NotADirectoryError`; files remaining were `.agents`,
`.factory/prompts/contract.md`, `.factory/prompts/code-reviewer.md`; no manifest.
Second call: `unmanaged destination exists: .factory/prompts/contract.md`.
The existing user file remained unchanged.

Expected correction: preflight all destination ancestors and final file types
before any writes, and add a regression asserting the target is unchanged when
an ancestor is a regular file. Preserve explicit limits around unexpected I/O
failure; do not claim transactional recovery unless implemented and tested.

### F-2 — Validate shipped workflows and Linear configuration semantics (P2)

Location: `scripts/check.py`, lines 53–68 (configuration collection/validation).

The validator reads only root `.github/workflows/*.yml`. It ignores
`templates/project/.github/workflows/validate.yml` and
`templates/ci/python-stdlib.yml`, although these files are copied to future
projects. Linear configuration is JSON-decoded without validating required
fields, state/category definitions or transition targets. Consequently a passing
check can ship unusable project CI or an empty setup manifest.

Reproduction, executed in an isolated full repository copy:

```python
(copy / "templates/project/.github/workflows/validate.yml").write_text("not a workflow")
(copy / "templates/ci/python-stdlib.yml").write_text("not a workflow")
(copy / "config/linear-workflow.json").write_text("{}")
```

Then `python3 scripts/check.py` returned **0**, printed
`Structure, configuration, prompt versions, links and Python syntax: PASS`, and
all 24 tests passed. No source workspace file was mutated by this reproduction.

Expected correction: apply the same workflow safety/structure checks to every
shipped workflow template, validate required Linear configuration structure and
state/transition references, and add negative tests for malformed inputs. If
those configurations intentionally are not validated, narrow the documented
claim; the requested reusable infrastructure still needs a verification path.

### F-3 — Reject a project suite with no executed tests (P2)

Location: `templates/project/scripts/check.py`, lines 12–16.

The project runner rejects an empty discovered suite, but `unittest` counts
skipped tests as discovered/run and `wasSuccessful()` is true when every test is
skipped. A scaffold can therefore report success without executing any product
test, contradicting its explicit requirement for meaningful application checks.

Reproduction in a bootstrapped temporary project:

```python
import unittest

@unittest.skip("not yet implemented")
class ProductTests(unittest.TestCase):
    def test_feature(self):
        self.fail("must execute to validate")
```

`python3 scripts/check.py` returned **0** with `Ran 1 test` and
`OK (skipped=1)`. No product assertion ran.

Expected correction: fail when no tests actually execute (for example, reject
`testsRun == len(skipped)`), while documenting how intentionally optional skips
are reported. Add a regression for the all-skipped case and retain acceptance
review of required checks; raw counts alone cannot prove adequate coverage.

## Checks performed

| Check | Result |
| --- | --- |
| `git rev-parse HEAD`, status | Reviewed commit above; only untracked pilot documents |
| `python3 scripts/check.py` on original checkout | Exit 0; structure checks and 24 tests passed |
| Ancestor-file installation reproduction | Failure and partial outputs reproduced |
| Invalid template/config reproduction in temporary copy | Exit 0 despite invalid content reproduced |
| All-skipped project suite reproduction | Exit 0 with zero executed assertions reproduced |

Python runtime: 3.14.4. Reproductions used Python standard library only and
temporary directories cleaned automatically. No network, credentials, paid
services, remote comments, merges or production actions were used.

## Coverage and limitations

Reviewed evidence gates, installer, bootstrap, validator, tests and shipped CI
configuration. The gate script is explicitly an attestation preflight, not a
remote evidence authenticator; that boundary is documented correctly. Existing
tests exercise failed/stale evidence, self-review, missing readiness and common
installer conflicts. No claim is made about private branch protection, hosted
Actions execution, Linear access or Cloud behavior.

Next role: Developer to address F-1–F-3 and add regression evidence, then this
independent reviewer rechecks the new head. This review is not an owner merge
approval. Review claim released; no automatic worker was launched.

## Re-review addendum — e95a505

Re-reviewed commit: `e95a505f39ca352900a296c03b812ec6581deda5`.
Reviewer remains `/root/factory_review`; implementation changes were made by
`/root`. The original findings above are preserved as historical evidence.

| Finding | Independent recheck | Disposition at this head |
| --- | --- | --- |
| F-1 | Same ancestor-file input now raises `ValueError` before writing; byte-for-byte target file map unchanged | Resolved |
| F-2 original reproduction | Invalid workflow templates and empty Linear config now produce exit 1 with specific errors | Original case resolved; remaining case below |
| F-3 | Bootstrapped all-skipped and all-expectedFailure suites each return exit 1 | Resolved |

`python3 scripts/check.py` returned 0 with **30 tests passed**. The added
regressions exercise parent-file conflicts, all-skipped/expected-failure suites,
workflow template collection, invalid Linear transitions and strict evidence
types. No reviewed source was modified by this recheck.

### F-2 residual — Missing mandatory CI templates are not rejected

The new workflow collection uses globbing; it checks files that are present
but does not establish that the required templates exist. In a temporary full
repository copy, deleting both `templates/project/.github/workflows/validate.yml`
and `templates/ci/python-stdlib.yml` caused `validate(copy)` to return `[]`.
The bootstrap could then produce a project without its promised CI workflow.

Add both templates to required files and a negative regression for their absence.
Decision for `e95a505`: **Changes Requested** for this residual P2 only; F-1
and F-3 are closed. Unexpected OS write failures are still not claimed to be
transactional, and this review does not certify external integrations.

## Final re-review addendum — e4a4943

Final reviewed implementation commit:
`e4a4943a19de3f7743938f14dedfbfd9ae3efcd4`.
The change adds both required CI template paths to the presence checks and
adds a regression deleting them from an isolated copy.

Independent rerun of the deletion scenario now reports both missing paths:
`templates/project/.github/workflows/validate.yml` and
`templates/ci/python-stdlib.yml`. `python3 scripts/check.py` returned 0 with
**31 tests passed** on the unchanged implementation checkout.

Decision: **Pass for the reviewed local infrastructure scope**. F-1, F-2
(including the missing-template residual) and F-3 are resolved at this head.
No additional blocking finding was identified during the scoped re-review.
Original reports remain above to preserve the failure → correction → recheck
history. External provisioning, hosted CI, live integrations and owner merge
approval remain outside this decision. The reviewer made no implementation
change or commit.

## Public distribution review — 2026-12-10

Reviewer: separate `/root/factory_review` session, read-only.
Source head: `0b0817d22675267029dc9b51c6f9154669101ff5`.
Decision: **Changes Requested** for two P2 findings:

1. Generated public projects did not ignore `.agents/skills/lyra/`, so a
   user-installed local copy was visible to ordinary Git staging.
2. Agent roles documentation still promised bundled Lyra and version 1.0.0
   for every role; the architecture table also placed Lyra in the repository.

The reviewer independently passed 33 tests in the workspace and a clean archive,
found no Lyra text in that archive, and verified that an actual legacy pack
from `9483807` was rejected before any file changed. Fixes add the ignore rule
to the generated project and correct the canonical documentation. Exact-head
recheck follows; this paragraph is not a self-approval of those fixes.

## Public distribution exact-head recheck

Independent `/root/factory_review` returned **PASS** for source
`cf7ed3cb56525d766cbb3d5539b1d9a49b7ebc30`. Both P2 findings above are resolved.
A generated project's local Lyra fixture is ignored by Git; bootstrap does not
copy Lyra and records the external dependency. Documentation now agrees.
The clean source archive contains no Lyra source paths/text, and all 33 tests
pass. The reviewer made no source changes. The published commit
`b0bf50a6173765c92cfee9cd025d708d96ca3bbd` has identical tree
`2d781cec6a46616133081ad372f44d7e2d7cf907` (fetch/diff exit 0).
Hosted run 48492062871 also passed 33 tests. This review covers the recorded
source checkpoint; subsequent documentation/evidence commits need their own
current-head review before merge. No owner approval or live E2E is implied.
