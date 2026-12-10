# Independent mechanical review

Date: 2026-12-10. Reviewer: `/root/review_mechanics`, Code Reviewer 1.1.0.
Implementation worker: `/root`. Verdict: **Changes Requested** for factory;
no blocking source finding in the pilot migration at the reviewed commit.

## Exact scope

- Factory: `bbec457adeaa894e5f078af959ef54fd18823d85`, tree
  `a894cd2bdb3546b79d219c368398a65224c08f2e`, compared with its parent.
- Pilot: `99ff09040006c0487100f268c8bb3e0b74513f41`, tree
  `ae6abc9fe6380c49a23e951b0d40d697482ff7eb`, compared with its parent.
- Read-only review of F1–F5 mechanical fixes, coordinator, workflows, gate
  validation, publication migration and related tests/docs. Tests with mutations
  used isolated local clones. No source changes, external writes or delegation.
- Separate role-content review and application behavioral evaluation are outside
  this report. Root retains the coordinating issue; no competing claim acquired.

## Finding M1 — P2: share strict evidence and identity validation with the gates

Location: `scripts/coordinate.py:80`, `scripts/coordinate.py:85`,
`scripts/coordinate.py:87` at the factory commit above.

The new coordinator reimplements partial evidence validation using raw string
comparisons and truthiness. This accepts the same implementation identity with
surrounding whitespace, and accepts non-string identities/evidence references.
As a result, it proposes `independent_review` or `independent_acceptance` even
though the gate validator rejects equivalent records. That defeats the helper's
stated refusal of self-review/QA and lets malformed evidence appear ready for
handoff. It is not a remote authorization bypass: this helper never dispatches,
and the later merge gate still rejects invalid review evidence.

Reproduction using the committed synthetic fixture and fixed fixture clock:

```python
from test_coordinator import snapshot, NOW
from coordinate import propose

s = snapshot('Code Review')
s['worker'] = ' developer '
# implementation_worker is 'developer'
assert propose(s, NOW)['errors'] == []
assert propose(s, NOW)['action'] == 'independent_review'

s = snapshot('QA Testing')
s['evidence']['review']['worker'] = ['developer']
s['evidence']['review']['evidence'] = True
s['evidence']['tests']['evidence'] = True
assert propose(s, NOW)['errors'] == []
assert propose(s, NOW)['action'] == 'independent_acceptance'
```

Run from the factory clone with `PYTHONPATH=scripts:tests`. Additionally observed:
`worker=' developer '` during QA and `review.worker=' developer '` with a distinct
current worker both passed without errors.

Correction: require nonempty strings for every worker and evidence reference,
normalize identity consistently before comparisons, and reuse a common validator
for stage evidence where practical. Add rejection cases for padded same identities,
blank/whitespace, boolean/list/object identities, and non-string evidence references.
Retain valid independent stage cases. Re-run independent review on the new commit.

## Checks actually run

| Check | Result |
| --- | --- |
| Factory `python3 scripts/check.py` on exact isolated commit | Exit 0; 59 tests |
| Pilot `python3 scripts/check.py` on exact isolated commit | Exit 0; 13 tests |
| Adversarial coordinator probes above | Four invalid records accepted; finding reproduced |
| Pilot scanner and both hook files compared with factory | Byte-identical; hook executable bits present |
| Synthetic private-home-path file in isolated pilot, `python3 scripts/check.py` | Exit 1 before application tests |
| Same staged synthetic file, `sh .githooks/pre-commit` | Exit 1 |
| Factory `python3 scripts/publication_guard.py --history HEAD^..HEAD` | Exit 0; one commit, 155 file inspections, zero findings |
| Pilot `python3 scripts/publication_guard.py --history HEAD^..HEAD` | Exit 0; one commit, 34 file inspections, zero findings |

Normal suites include independent-QA rejection, stale evidence, CI approval
unset/false/true and missing/skipped/ignored validation scenarios. Existing
positive tests did not detect M1. Isolated fixture mutations were removed; the
shared working trees were untouched.

## Findings disposition and limits

F2 publication migration, F3 QA identity gate change and F4 unconditional CI
source change have no additional blocking source finding in this review.
F1 and F5 source reports explicitly distinguish observed configuration/readback
from a future controlled provider-event exercise; no live provider operations
were performed by this reviewer. Historical task state and merge evidence were
read as supplied records, not independently authenticated against GitHub/Linear.
A fresh hosted run and corrected PR-event behavior remain unverified here.

The history scan covers only the new commits. It does not certify old histories,
provider-retained objects, complete confidentiality or permission to publish.
No merge approval is supplied. After M1 is fixed, hand the new exact head to this
reviewer for recheck and to separate QA for acceptance.
