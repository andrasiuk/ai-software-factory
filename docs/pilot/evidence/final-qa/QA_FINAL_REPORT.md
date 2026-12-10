# Final independent pilot QA refresh

**PASS — AC-1 through AC-12 at the final recorded snapshot.**
Worker: `/root/pilot_qa`, QA Engineer `1.0.0`.
Executed UTC: `2026-12-10T07:05:47.618595+00:00` → `2026-12-10T07:05:49.677672+00:00`.

## Exact snapshot

- Source head: `3dbbce8459bc9288034043168977f448fab95b90`.
- Public PR head: `635a2b4ac0911421d78cbb8ead68e0d19278b419`.
- Common full tree: `26add3cf939afc767918b2b4cacfd175a1f88b9a`.
- PR: https://github.com/andrasiuk/factory-pilot/pull/1
- Read-only GitHub fetch confirmed the PR head, open/draft state, `merged=false`,
  and the published commit tree. Local Git independently returned the same tree.
- Delta from source `db16bd90eaac454674604dd39b4fb14c9e365a75`: README and
  .factory/project.json only. Scoped diff of code, tests, runner and normative
  acceptance requirements returned exit 0 with no changes.

## Executed verification

The prior independent QA protocol was copied and adapted only inside `/tmp`,
then executed once against this source head. No repository file was changed.

| Check | Result |
| --- | --- |
| `python3 qa_protocol.py` in this temporary directory | Exit 0; AC-1–AC-12 all pass |
| `python3 scripts/check.py` in pilot before intentional failure | Exit 0; 13 tests pass |
| Exact function/CLI examples, input rejection, streams, argument handling and output invariants | AC-1–AC-11 pass; raw results in qa-run.json |
| Isolated unittest expecting `fix--login-bug` for `Fix Login Bug` | Exit 1; one intentional test failure |
| Synthetic pass controls for local merge and Done gates | Both exit 0 |
| Synthetic fixtures carrying actual failed test outcome | Merge and Done both exit 1; only error `tests: passing result required` |
| `python3 scripts/check.py` in pilot after intentional failure | Exit 0; 13 tests pass |
| `python3 -m unittest discover -s tests -v` afterward | Exit 0; 13 tests pass |
| Head/status read-back | Same source head; clean worktree |

Python 3.14.4; subprocesses used `PYTHONDONTWRITEBYTECODE=1`.
Exact commands, cwd, stdout/stderr and criterion observations: `qa-run.json`.
Protocol, negative-test source, raw normal/negative logs and prominently marked
synthetic fixtures are retained in this temporary directory. Synthetic PR,
approval, merge and Linear fields are fictional isolation inputs, not evidence
of those live operations. The negative test is an intentional incorrect
expectation, not a product defect or a passing functional test.

## Limits and handoff

No implementation defect or unmet local criterion found. This refresh does not
claim hosted CI at the new head: the previously verified run 48490502081 applies
to the earlier published head. Current-head CI is the coordinator's separate
check. Branch-protection settings were not independently re-audited here.

Linear/Cloud/native linking and full live E2E remain blocked. No merge is
approved or performed. No repository mutation, commit or remote write occurred.
Claim released; parent `/root` may preserve this evidence and finish handover.
