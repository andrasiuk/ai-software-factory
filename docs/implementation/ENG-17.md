# ENG-17 — portable context and controlled template adoption

Date: 2026-12-10. Target: `andrasiuk/ai-software-factory`.
Branch: `codex/eng-17-prompt-template-efficiency`.
Base: `07224d98295ccefd0d6e33d496c1805af8be91cb` on
`codex/token-context-efficiency-dev` after ENG-16 / PR 9.
Canonical scope/readiness: [ENG-17](https://linear.app/aliaksei-andrasiuk/issue/ENG-17/optimize-duplicated-instructions-with-lyra-deep-and-prepare-controlled).
Implementation role: owner-selected AI Systems Architect 1.0.0, chat 5.

Independent Tech Lead 1.2.0 readiness accepts ADR 0001 and ENG-12 reuse,
conditional on ENG-16 integration. The implementation session verified that
dependency Done, PR 9 merged, matching live/local base, Ready for Development
and no conflicting assignee/delegate/claim. The advisory claim and In Progress
were written sequentially and read back at 15:46 UTC. Parent coordinator owns
publication, independent current-head Review/QA and the authorized dev-only
merge. This record neither grants nor claims any of those later outcomes.

## Lyra application and bounded assessment

The actual existing owner-installed Lyra skill was read and applied in DEEP
mode, using the full DEFINE, DECONSTRUCT, DIAGNOSE, DESIGN, DELIVER and DEBUG
method. Scope: compare the shared contract and PM prompt with ENG-14 context,
ENG-15 handoff and ENG-16 profile guidance; prepare portable future instructions.
The output is the revised project AGENTS template plus explicit no-change
decisions below. Target model/effort are not assumed. No model run is requested.

The observed source SHA-256 matches `agents/lyra-source.json`:
`a2b1ca6803dcb71a956eb3ef40248d3ce35d730fb371340ce0004a53667235f2`.
Source installation/support files remain unchanged and outside distribution.
Only the last-application pointer changes, retaining the source hash, date,
external-local-only distribution and previous authoring records.

| Assessed source | Decision and preservation evidence |
| --- | --- |
| `agents/prompts/contract.md`, 1.1.0 | No change. Context, claims, retry/readback, security, independent evidence and report fields are the portable baseline installed with every role. Replacing them with factory-guide links would leave application packs without required rules. These gates are not optional historical context. |
| `agents/prompts/project-manager.md`, 1.2.0 | No change. The compact packet and recovery overlap provides the PM's portable delivery responsibility; specialist routing, skipped-stage rationale and non-implementation authority are distinct competencies. ENG-14–16 elaborate the factory workflow without superseding this installed role. Cosmetic shortening has no demonstrated quality benefit. |
| Owner architect and other roles | Untouched. No demonstrated task dependency requires changing their instructions or versions. Registry and all role wrappers stay byte-identical to base. Shared-contract and individual role versions remain distinct. |
| `templates/project/AGENTS.md` | Keep selection/refusal and publication rules; replace blanket reference loading with always/task/on-demand context, explicit recovery/freshness and local profile guidance. Use existing project docs and registry-selected paths only. No central runbook is required at runtime. |

Editorial DEBUG checks covered intent, clarity, completeness, feasibility,
consistency, context relevance, reliability, model compatibility, usability and
unnecessary complexity. Observable outcomes: complete mandatory source/gate
requirements, task-selected reference reads, no authority changes, profiles
separate from settings/roles, explicit unknown observations and diagnosis before
escalation. This is author semantic inspection, not proof of equivalent model
performance or an independent review.

## Packaging and adoption boundary

`bootstrap_project.py`, `install_skills.py`, `select_role.py`, registry and
managed file sets are unchanged. Guidance lives in the existing AGENTS template;
its local profile anchor and project-document links resolve in generated apps.
Pinned contract/prompt/skill paths come from the generated registry/manifest.
No additional guide, framework, dependency or copied Lyra installation is needed.

AGENTS is project-owned, outside the role-pack manifest. Existing applications
do not receive this policy merely by updating their managed roles. A future
adoption needs a separate reviewed project-policy diff, an exact source commit,
same ordered roles for ordinary pack updates, local-conflict resolution and
current-head tests/Review/QA/owner approval. Rollback is an explicit reviewed
update restoring the earlier managed snapshot (or previous exact source) and,
if adopted, the separate project-policy diff. Preserve unrelated project work.
See [the procedure](../RELEASES.md).

Factory metadata stays 1.0.0-pre.5; identify this candidate by exact commit/tree.
There is no main release/tag or automatic app upgrade. Factory Pilot and Job
Search repositories and pins were not changed. ENG-4 remains open; Job Search
and complex UI/API/persistence evaluation remain paused.

## Reproducible author verification

All fixtures use synthetic temporary applications and a synthetic prior factory
source. No application checkout, private data, network, secret or model service
is needed by the tests. The synthetic earlier source changes only factory and
contract version markers to exercise real hash changes; it is not a historical
release or professional-role baseline.

| Criterion | Reproducible evidence and limit |
| --- | --- |
| AC-1 | Source hash comparison and base diff confirm unchanged Lyra source and prompt bytes. The assessment above records the no-change decisions and template semantics; no empirical model equivalence is asserted. |
| AC-2 | Full gate/coordinator/resolver suite; default PM when installed, retained role checkpoint, refusal of changed pins without explicit reselection and all existing authority rules. Profile prose is checked editorially, not by keyword tests. |
| AC-3 | `test_fresh_scaffold_references_and_selected_pack_are_local`: generated Markdown links/anchors, exact selected managed file set, content hashes, PM default, no owner-role/Lyra files. |
| AC-4 | `test_changed_source_update_preserves_roles_and_project_owned_files`: same-role update, changed contract hash, preserved project policy, explicit recovery and rollback. `test_changed_source_conflicts_refuse_before_any_write` covers missing/modified destinations; role addition/removal/reordering also refuse without writes. Real application snapshots are outside this task. |
| AC-5 | `test_generated_scaffold_checks_each_selected_pin_without_writes` and configuration/version checks verify registry, contract, prompt and skill consistency. `test_default_scaffold_missing_pm_and_owner_roles_do_not_fall_back` covers the actual CLI defaults and forbidden owner installation. Independent current-head Review/QA remain a coordinator gate. |
| AC-6 | Packaging/editorial checks only. The existing ENG-13 accounting and ENG-16 future comparison procedure are unchanged; no model benchmark, savings, subscription/API-cost or professional-certification claim. |

Commands and observed results are recorded in the current
[plan checkpoint](../PLAN.md#current-checkpoint). Publication scans, final commit
and tree belong to the handoff receipt; no commit can contain its own final hash.
Reviewers should rerun the full suite at that submitted head and inspect template
semantics separately from deterministic test success. Independent acceptance
remains pending at author handoff.
