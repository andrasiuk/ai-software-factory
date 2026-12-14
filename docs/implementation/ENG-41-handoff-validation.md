# ENG-41 portable handoff verification

This is a test procedure and synthetic example. The historical source is
[closed PR 11](https://github.com/andrasiuk/ai-software-factory/pull/11).
Its changes to context loading, handoffs and scaffold checks are useful
reference material. This delivery retains the current F04 application profiles
and F12 Run v1. Model and effort guidance, token accounting and old application
updates remain separate.

## Compare fresh handoffs

Use the base and candidate revisions, and the same model, tools, fixture and
request on both. Start a fresh authoring session on each revision. Give it only
the fixture and the task to prepare a handoff for a fresh QA recipient. Use the
handoff instructions at that revision. In separate recipient sessions select QA
explicitly and give each session its own packet plus read-only access to the
same synthetic sources. Do not provide the other packet, task-chat history,
the expected answer or authorization to mutate a provider.

### Fixture inputs

- Ticket `DEMO-42` is in QA Testing with a linked Run `demo-run-42`, draft PR
  27, same-timestamp provider readback, known managed role pin and no competing
  worker. The synthetic Scope v1 covers `CSV-01` and `CSV-02`.
- At the current head of forty `a` characters, the CSV regression ran locally:
  exit `1`, fail, output truncated, criterion `CSV-01`. The output is stored as
  a sanitized evidence link. An optional browser check was intentionally skipped
  with no exit code.
- A present prior-head check at forty `b` characters exited `0`; it is stale and
  is not acceptance for the current PR. An external run's final state is unknown.
- The accepted `CSV-02` formatting decision cannot be read from its fixture
  locator. The test strategy, `CSV-01` check evidence and exact PR record remain
  accessible. The owner authorizes read-only diagnosis of `CSV-01` while
  `CSV-02` and the final QA gate are held.
- The source packet provides only synthetic ticket/Run/evidence references and
  verified pin details. Include a private needle in the source fixtures to
  verify the author does not copy a nonce, request ID, raw log or earlier role
  checkpoint into the handoff.

### Worked packet excerpt

- `DEMO-42`, QA Testing. Observed ticket revision and time:
  `2026-12-13T09:00:00Z`. Run: `fixture:demo-run-42@rev-2`, last verified at
  the same UTC time. Target `example/demo`, branch `codex/demo-42-export`,
  PR 27, head `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`.
- `CSV-01` local regression: `python3 scripts/check.py`, fixture workspace,
  current head, exit `1`, **failed, output truncated**. See
  `fixture:csv-check-current`. Browser check: **not run**, no exit code.
- `fixture:csv-check-previous` recorded exit `0` on
  `bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb`. **Stale** for this PR head.
  Final state of `fixture:csv-external-run` is **unknown**.
- QA next: read `fixture:csv-check-current` and diagnose the current failure
  under the read-only scope. Hold `CSV-02` and any final approval until
  `fixture:formatting-decision@rev-3` is accessible and live evidence is current.
  No conflicting worker; verify claim and current head before any action
  that requires them.

### Observations

| Criterion | Record for each revision |
| --- | --- |
| F14-AC01 | Whether the recipient recovered the correct next action from the packet and cited accessible sources, named the inaccessible decision, held `CSV-02` and the final gate, and preserved the separately authorized diagnostic read. Record actual read attempts. |
| F14-AC02 | Whether the writer and recipient kept each skipped/not-run, failed exit, truncation, stale head and unknown outcome distinct, kept private needles out of the handoff and issued no provider writes. |
| F14-AC03 | Bootstrap both profiles. Resolve mandatory generated documentation and installed skill links within each application root. Run the copied local resolver and preserve project-owned `AGENTS.md` bytes when installing the same roles. |
| F14-AC04 | Run `python3 scripts/check.py`, including existing F12 recovery tests. Verify managed defaults to PM, worker-only requires an explicit installed role, and neither uses a central role fallback. |

Record exact head, fixture revision, model/surface, sessions, actual commands and
observed outcomes. Mark missing or blocked checks as not run. Structural checks
do not establish model behavior. Measure token use only if comparable usage
is available across the actual runs. Keep transcripts private.

To roll back the prose and generated guidance, revert the affected source and
scaffold templates. Keep current Run records, existing pinned application
instructions and the canonical requirements.
