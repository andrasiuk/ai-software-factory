# Independent QA refresh after publication

Decision: **PASS for pilot functional acceptance at the recorded snapshot.**
Live integrated E2E and merge remain blocked. No repository write, commit,
remote mutation or merge was performed by this QA session.

## Identity and snapshot

- QA worker: `/root/pilot_qa`, distinct from Developer and Reviewer.
- QA execution UTC: `2026-12-10T07:02:43.937919+00:00` to `2026-12-10T07:02:46.175829+00:00`.
- Python: `3.14.4`; local tests used standard library only.
- Source repo: `$PILOT_ROOT`.
- Source head: `db16bd90eaac454674604dd39b4fb14c9e365a75`.
- Public PR: https://github.com/andrasiuk/factory-pilot/pull/1
- PR head independently read: `4ad30d4b2e42759c68af32c14db5c98a5d3fd786`.
- Local source tree and remote PR commit tree both:
  `8708ecc313ebb96629d2f7aa57e7bc761b89e0f3`.
- PR state read: open, draft true, merged false.

The full tree equality establishes identical repository contents despite the
local/public commit IDs differing. Delta from previous tested source `d171ea1`
is restricted to LICENSE, README.md and .factory/project.json. A scoped Git diff
for branch_slug.py, tests, scripts/check.py and BUSINESS_REQUIREMENTS.md returned
exit 0 with no changes. The pilot worktree was clean before and after the test
protocol; the source head did not change.

## Executed commands and results

QA protocol was copied and adapted only inside this temporary directory to
expect the current source head and write its evidence here. No tracked protocol
or other repository file was modified.

| Command / scenario | Exit | Actual result |
| --- | --- | --- |
| `python3 qa_protocol.py` in this temporary evidence directory | 0 | All AC-1–AC-12 passed; source unchanged |
| `python3 scripts/check.py` in pilot before negative case | 0 | 13 tests passed |
| Direct function and CLI acceptance cases | As specified | Exact ASCII/Unicode, 48-character/truncation, error streams and argument behavior passed |
| Isolated unittest expecting `fix--login-bug` for `Fix Login Bug` | 1 | 1 test run, 1 intentional failure |
| `python3 scripts/gates.py merge synthetic-pass-control.json` | 0 | Synthetic control accepted |
| `python3 scripts/gates.py done synthetic-pass-control.json` | 0 | Synthetic control accepted |
| `python3 scripts/gates.py merge synthetic-failed-test.json` | 1 | Rejected solely by `tests: passing result required` |
| `python3 scripts/gates.py done synthetic-failed-test.json` | 1 | Rejected solely by `tests: passing result required` |
| `python3 scripts/check.py` in pilot after negative case | 0 | 13 tests passed |
| `python3 -m unittest discover -s tests -v` in pilot afterward | 0 | 13 tests passed |

The table abbreviates paths for readability. Exact argument lists, current
working directories, stdout/stderr and exit codes are in `qa-run.json`.
The protocol sets `PYTHONDONTWRITEBYTECODE=1` for subprocesses and suppresses
bytecode writes for its imported pilot module.

AC-1–AC-6: exact function/CLI success examples; AC-7: all four specified
rejections with exact ValueError and CLI error streams; AC-8/AC-9: valid and
leading-hyphen CLI output; AC-10: missing/extra arguments rejected; AC-11: all
successful outputs satisfy grammar and length; AC-12: actual deliberate failure,
local gate rejection and unchanged normal-suite recovery. None was skipped.

The negative test is an intentional incorrect expectation, not a product bug.
It was executed outside the normal suite in a disposable `/tmp` directory.
The retained `negative_test_source.py.txt` and `qa_protocol.py` reproduce it.
Synthetic gate fixtures are prominently marked fictional for issue/PR,
approval, merge and Linear state. They prove rejection by the local attestation
validator; they do not prove authenticated provider enforcement or real Done.

## Hosted verification

Read-only GitHub API queries independently confirmed:

- PR 1 is open/draft and has the head above.
- The published Git commit's tree equals the tested local source tree.
- Run https://github.com/andrasiuk/factory-pilot/actions/runs/48490502081
  is completed with conclusion success on the same published PR head.

The hosted test-count detail of 13 was supplied by the coordinator; this QA read
run metadata, not hosted logs. Thirteen passing tests were directly re-observed
locally before and after the negative scenario.

## Limits and handoff

Linear MCP, Codex Cloud, native issue/PR lifecycle, concrete owner merge approval,
merge and Done reconciliation remain unverified/unperformed. Passing this QA and
hosted CI does not establish the full required live E2E. No merge is authorized.
The README and project metadata still contain conservative pre-publication
unverified/pending wording; the coordinator can refresh those facts separately.
No code defect or failed local acceptance criterion was found at this snapshot.

Claim released. Parent `/root` may preserve this temporary report/evidence and
update project status; QA made no repository edits or commits.
