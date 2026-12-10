# Review remediation — 2026-12-10

Scope approved by the owner: fix F1–F5, then implement the session coordinator
and improve roles through the existing Lyra DEEP workflow. This is authorized
local implementation, not merge approval. Original findings remain historical.

## Readiness and work ownership

The five findings define bounded changes, exact repositories, reproducible
negative cases and acceptance criteria. No product behavior changes are needed.
Current worker: root session, Architect/DevOps; no competing local claim observed.
Factory branch: `codex/role-maturity-and-pilot-acceptance`.
Pilot branch: `codex/review-followup`, based on source 52e65db with the accepted
public main tree. Local histories are not approved for direct publication.

## Changes

| Finding | Implemented correction | Verification boundary |
| --- | --- | --- |
| F1 | ENG-4 restored to Backlog; all six Engineering PR events set to No action | Linear issue readback and settings reload; new PR-event exercise pending |
| F2 | Pilot runner scans public content; scanner, hooks and English/public policy migrated; local hooks enabled | Normal suite and isolated synthetic-path rejection |
| F3 | QA identity required and different from implementer at merge/done gates | Missing, empty and implementer QA identities rejected; distinct identity passes |
| F4 | Required validation executes unconditionally; missing/false CI approval fails first shell step | Local shell cases and workflow schema checks; fresh hosted run pending publication |
| F5 | Current README, plan, implementation/pilot reports and pilot metadata reflect approved merge | Compared with live main/PR/Linear readback from the review; historical receipts retained |

Review and QA of this patch by independent workers are not yet recorded.
The local gate validates attestations, not authenticated worker identity or live
provider evidence. ENG-5 native launch and provider retention of old public
objects remain open; these are not silently included in F1–F5 acceptance.

## Validation

Results are recorded after the final local checks. No new merge is authorized.

Historical synthetic JSON receipts and their QA protocol retain their original
bytes. Evaluate them using their recorded gate version. New gate fixtures must
include an explicit QA worker; never relabel old receipts as current evidence.

Observed local checks: factory `python3 scripts/check.py` exit 0 (59 tests at
this checkpoint); pilot `PYTHONDONTWRITEBYTECODE=1 python3 scripts/check.py`
exit 0 (13 tests). In an isolated pilot copy, synthetic private-path input caused
runner exit 1 before tests and staged pre-commit hook exit 1. CI shell approval
cases unset/false/true yielded 1/1/0. Fresh hosted execution is not claimed.

Final local handoff: 59 factory tests and 13 pilot tests passed. Seven changed
skill wrappers passed the skill format validator (exit 0 each). The unfilled
coordinator CLI template was rejected with exit 1. Both current-worktree
publication scans passed; this is not an outgoing-history or publication approval.
These results cover the uncommitted candidate files, not the previously merged
heads. No new PR, hosted run, independent acceptance or merge is claimed.

ENG-4 authoring produced seven 1.1.0 candidates and a read-only coordinator.
The owner supplied the Job Search specification and confirmed a new codebase;
its intended TypeScript stack is recorded in the second-pilot intake. Application
implementation and role behavioral comparison remain separate work.

## Subsequent independent acceptance

The owner requested independent review. Frozen candidates were reviewed by
three separate workers; one P2 coordinator evidence defect was found, fixed
at 05c0aed and independently rechecked. See the [complete checkpoint](independent-2026-12-10/README.md).
Local remediation/coordinator checks pass; prior uncommitted-check statements
above are historical. Hosted/provider-event checks and full role performance
acceptance remain open. The authorized first product pilot has started under
ENG-7/ENG-8 in a separate local job-search-assistant repository.
