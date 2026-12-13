# ENG-28 delivery regression baseline

Observed on 2026-12-13 in a disposable Git clone of
`andrasiuk/ai-software-factory` at
`651a2348174a471343552984dce871fd5497f6e0`, using Python 3.14.4.
All records and application packs below are synthetic. The probes run offline
against local copies and read-only evidence helpers.

## Observations

| Criterion | Probe | Expected behavior | Observed on the baseline | Follow-up |
| --- | --- | --- | --- | --- |
| F01-AC01 | Ready, verified and merged snapshots | Ready can prepare a handoff, the verified change can seek the owner's decision, and the unchanged merged snapshot passes | `prepare_implementation_handoff`, `owner_merge_decision`, `verify_completion` and no Done errors | Positive controls |
| F01-AC01 | New head with old quality evidence and old owner approval | Refuse stale results and approval | Refused with stale test, review and QA errors plus a stale merge approval error | Negative control |
| F01-AC02 | Replace one acceptance criterion and preserve the list length | Refuse to reuse the previous acceptance result | `owner_merge_decision` and no Done errors | F03 |
| F01-AC02 | Substitute a PR URL for a different synthetic repository | Refuse the unrelated PR | `owner_merge_decision` and no Done errors | F06 |
| F01-AC02 | Bootstrap the default application pack | Resolve the intended PM from the installed pack | Default role selection exits 1. An explicit PM-enabled pack resolves `project-manager`, exit 0 | F04 |
| F01-AC02 | Pass an empty application registry to the coordinator | Refuse the missing registry | The coordinator proposes the central `backend-developer` | F05 |
| F01-AC03 | Run the full suite with an external or in-checkout `TMPDIR` | Run to completion without recursive copies | External: 82 tests, exit 0. In-checkout: 82 tests, exit 1. Two configuration fixtures recursively copied their own staging directories | ENG-28 fixture fix |

The two failing methods at the baseline were
`test_missing_ci_templates_are_rejected` and
`test_validator_reaches_templates_and_linear_configuration`.
The ENG-28 candidate snapshots the Git file inventory before creating the
fixture. It copies individual regular files, refuses unsafe sources, and
omits files removed from the working tree. Each test validates its untouched
fixture before changing it.

## Reproduce the historical probes

Use a disposable clone checked out at the baseline commit. The readiness and
quality snapshots reuse the standard gate and coordinator test fixtures. The
pack probes create one default scaffold and one explicitly PM-enabled scaffold
in a temporary directory. Keep these historical diagnostics separate from the
passing suite until F03, F04, F05 and F06 land.

```bash
PYTHONPATH=tests:scripts python3 - <<'PY'
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from coordinate import propose
from gates import evaluate
from test_coordinator import NOW, snapshot

for state in ('Ready for Development', 'Ready to Merge', 'Done'):
    print(state, propose(snapshot(state), NOW)['action'])
print('unchanged done', evaluate(snapshot('Done')['evidence'], 'done'))

changed_head = snapshot('Done')
changed_head['head_sha'] = changed_head['evidence']['head_sha'] = 'b' * 40
print('new head', propose(changed_head, NOW)['errors'])

same_count = snapshot('Ready to Merge')
same_count['evidence']['acceptance_criteria'] = ['Different behavior']
print('same count', propose(same_count, NOW)['action'], evaluate(same_count['evidence'], 'done'))

foreign_pr = snapshot('Ready to Merge')
foreign_pr['evidence']['pr_url'] = 'https://example.test/other/fixture/pull/42'
print('foreign PR', propose(foreign_pr, NOW)['action'], evaluate(foreign_pr['evidence'], 'done'))

with tempfile.TemporaryDirectory() as temporary:
    for name, options in (
        ('default-roles', []),
        ('explicit-pm', ['--roles', 'project-manager', 'tech-lead']),
    ):
        target = Path(temporary) / name
        subprocess.run(
            [sys.executable, 'scripts/bootstrap_project.py', '--target', str(target),
             '--name', name, *options],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        result = subprocess.run(
            [sys.executable, 'scripts/select_role.py', '--root', str(target)],
            check=False,
            capture_output=True,
            text=True,
        )
        print(name, 'exit', result.returncode, json.loads(result.stdout).get('role_id', 'refused'))

print('empty registry', propose(snapshot(), NOW, registry={})['role'])
PY
```

The diagnostic script exits 0 when it can report the observations. The
`default-roles` line reports the role resolver's separate exit 1.

## Verify the fixture and report changes

From the root of a disposable Git clone, run the focused configuration checks
and the full validation with a writable temporary directory inside the checkout
and a separate one outside.

```bash
mkdir -p ../factory-external-tmp .factory-configuration-tmp
TMPDIR="$PWD/.factory-configuration-tmp" python3 -m unittest discover -s tests -p test_configuration.py -v
TMPDIR="$PWD/../factory-external-tmp" python3 scripts/check.py
TMPDIR="$PWD/.factory-configuration-tmp" python3 scripts/check.py
```

On the baseline the in-checkout command exposes the two errors above. For the
ENG-28 candidate, both full-suite runs should exit 0. The focused suite also
checks that the fixture omits an unstaged deletion, refuses outside and
dangling symlinks, and reports a private-directory allocation failure.

For F01-AC04, parse the [role evaluation template](../../templates/reports/role-evaluation.json)
and confirm that business decisions, technical hints, owner minutes, retries,
and outcome are separate fields. The template represents each unknown as
`null`. Only enter zero or an empty list when the observation supports it.
