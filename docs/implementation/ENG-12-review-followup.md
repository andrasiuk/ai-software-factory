# ENG-12 — independent review follow-up

The subsequent [actual conversational validation](ENG-12-behavioral-validation.md)
supersedes the launcher/behavior not-run checkpoint below. Historical results and
limits are retained; the later evidence distinguishes desktop runs and actual
local app-server compaction.

On 2026-12-10 the owner requested independent Code Review and QA in separate
sessions, correction of findings and repeat checks. The owner also authorized
publication of the derived owner-only role with the candidate. This supersedes
earlier publication-pending notes; the private original and translation remain
excluded. No merge or deployment approval was given.

Independent worker `eng12_review` reviewed `c97095cc40fc4c46bbf46ffb34e50efd392d9969`
and reported no actionable code/security findings or material source-fidelity
omissions. Its isolated checkout passed 81 tests. Independent worker `eng12_qa`
then reproduced a schema-type defect: Python treated boolean true as integer 1
for selection, application manifest and conversation checkpoint schema versions.
No privilege escalation was observed, but malformed input should be rejected.

The fix requires exact integers for registry schema/selection, manifest schema
and checkpoint schema. Regression tests also reject equivalent floating-point
values and numeric strings. `python3 scripts/check.py` passed 82 tests, exit 0,
after the fix; `git diff --check` exited 0. Both independent workers must recheck
the new head; prior approval alone does not approve the fix.

Fresh-session semantic activation, multi-turn persistence, independent-chat
isolation and compaction remain not-run. The installed CLI fails before startup
both inside and outside the sandbox because its Snap confinement is unavailable.
No host configuration repair or paid alternative was attempted. Offline and
source-fidelity results do not replace these behavioral checks. The candidate
may be published as a draft under the owner's instruction, but remains ineligible
for Ready to Merge until mandatory QA evidence and concrete owner merge approval.

The public main ref was refreshed before outgoing-history inspection. Publication
must scan the final index, tree and complete `origin/main..HEAD` range, including
the earlier local maintenance receipt. No original private history is included.

## Independent revalidation

At corrected head `b66c102a878b7291c73528f19fcb30ba56db3ed4`, the separate
[Code Reviewer](../evidence/eng-12-independent-review.md) passed the fix with no
new findings. Separate [QA](../evidence/eng-12-independent-qa.md) reproduced 20
invalid-type rejection cases and closed Q1. Both reran the full suite: 82 tests,
exit 0; exact-tree publication scans passed. No offline defect remains observed.
AC-1–AC-3 model behavior is still not-run, so full QA acceptance remains pending.
These reports are head-bound evidence; a documentation-only publication checkpoint
must retain their scope and be rechecked before publication.

Git transport lacks configured HTTPS authentication in this environment. The
connected GitHub Git-data interface can publish the scanned candidate tree with
an explicit Source-Commit mapping. Verify exact local/public tree equality and
record the resulting public commit in the draft PR. No force push or merge is
permitted. Publication authorization does not waive the open behavioral criteria.
