# Second pilot intake: AI Job Search

Date: 2026-12-10. Status: bounded first delivery authorized after independent factory review;
foundation ENG-8 in progress under parent ENG-7. The owner confirmed that only documentation exists and
that application code must start from scratch. No application was built here.

## Source and observations

The owner supplied `job-search-docs-fresh (7).zip`, containing eight Markdown
documents. Archive SHA-256:
`2b3fc0b47bb7c1ef960307a77de8fea288a40bf1093f39b8c9377d77622f30b3`.
Read: README, AGENTS, PRODUCT_VISION, APPLICATION_FLOW, REQUIREMENTS,
ARCHITECTURE, JOB_SOURCE_RESEARCH and ROADMAP. Source files remain outside this
infrastructure checkout; this note records factory evaluation context only.

The archive explicitly describes an unimplemented product and accepted v0.4
technical baseline. Target commands and logical models are not working code,
final API contracts or database migrations. Embedded AGENTS instructions were
reviewed as source material; they did not authorize remote writes, paid calls,
application submissions or changes to the factory's authority model.

Accessible GitHub repository inventory contained the factory, existing CLI pilot
and an unrelated setup repository. The local projects directory contained no
job-search checkout. The owner's subsequent confirmation resolves this: this
is a new application, not an existing implementation to migrate.

## Reuse the documented stack

| Concern | Supplied baseline |
| --- | --- |
| Workspace | TypeScript strict, pnpm Workspaces; apps/web, apps/api, packages/contracts |
| UI | React/Vite, Router, TanStack Query, React Hook Form, Zod, Tailwind and shadcn/ui |
| Backend | Node.js LTS, Express, Zod, Pino, Helmet |
| Persistence | SQLite, better-sqlite3, Drizzle ORM and Drizzle Kit |
| Local deployment | Docker Compose; web and api services; loopback publication and persistent storage |
| Checks | Vitest unit/critical integration tests, lint, formatting, typecheck, build; manual UI acceptance |
| Later integrations | grammY polling, official OpenAI Node SDK, PDF.js/Mammoth extraction, Playwright PDF and docx exports |

Dependency versions must be verified and pinned during bootstrap. No package
installation or live integration test occurred during this intake. The factory's
Python validation is for infrastructure; the application needs its documented
TypeScript checks. Do not copy the Python scaffold as though it implemented this
stack. Keep application code, schemas and product tickets in its own repository.

## Product constraints that affect the pilot

- Verified professional facts are authoritative; AI must not invent experience.
- Web and Telegram eventually share backend use cases and persistent state.
- Selection schedules preparation; it does not mean submission to an employer.
- Job availability, user review, preparation and application submission have
  separate lifecycles. Opening a listing never marks an application Applied.
- Ordinary CI uses synthetic fixtures and mocked providers. No paid API or
  Telegram operation is required to exercise the first local slice.
- Discovery source candidates are unverified. Their research plan is not evidence
  of permitted or working access. Full MVP acceptance needs a real authorized source.

The archive leaves its license undecided. Reconcile target repository documents
with the owner's later public/MIT policy before publication; preserve provenance
and applicable third-party licenses. No license or repository was created here.

## Proposed bounded first delivery

Use a small application foundation followed by one vertical slice:
**synthetic job list → explicit job selection → persisted application and queued
preparation intent**. This tests UI, REST contracts, SQLite transactions and
recovery without pretending that AI document generation or real discovery works.

1. Foundation ticket: implement the chosen workspace, actual local commands,
   database/migration setup, isolated test storage, origin protection, safe
   configuration and reproducible checks. Verify the minimal build/start contract.
2. Slice ticket: BA maps the relevant subset of APP-01, UI-01/02, DATA-01,
   REL-01, SEC-01/03 and DX-02/04 into concrete criteria. Tech Lead defines the
   exact API/schema and readiness using the implemented foundation.
3. Role evaluation: Backend and Frontend implement their bounded responsibilities;
   a different worker reviews, and QA independently checks criteria and recovery.
   Compare baseline and candidate roles on identical isolated fixture revisions.

Proposed acceptance observations, to finalize in the actual application ticket:

- Synthetic fixture jobs are explicitly labelled as demo data and have stable IDs.
- A valid selection creates one logical application and one preparation intent
  atomically; duplicate submissions do not create duplicate logical records.
- Invalid or unknown job input returns an agreed error without partial writes.
- Refresh and backend restart preserve the application and queued intent.
- The UI has relevant loading/empty/error/success states and keyboard-operable
  controls; failed requests preserve user intent and allow recovery.
- Nothing claims a real search, AI-generated package, Telegram delivery or Applied
  status. No processor consumes the queued intent until its own approved task.
- A harmless deliberate failure in an isolated evaluation is detected and blocks
  acceptance; a corrected head receives fresh review and QA evidence.

Synthetic prerequisite profile/job snapshots are evaluation data, not a substitute
for real onboarding or confirmed user facts. The complete application remains
subject to the broader supplied requirements; this slice does not close MVP.

## Readiness still required

Select the exact separate repository and record the approved slice as a live
Linear task. Resolve the local browser authorization/origin contract, physical
schema/API and supported runtime versions in that task. These are engineering
preparation needs, not reasons to reopen the supplied stack.

Real source selection, API model/budget, document templates and retention anchors
can remain deferred outside the initial slice. Do not convert proposed defaults
or example commands into verified implementation facts.

Next role: BA/Tech Lead for the bounded product ticket after the factory candidate
review. No developer claim, application implementation, external send or paid
operation is initiated by this intake.

## Authorized start

Independent factory review and QA passed at corrected source05c0aed. The owner
authorized this plan. A separate local job-search-assistant repository now holds
the supplied baseline, MIT license, pinned selected role pack and concrete
PILOT_CONTRACT. Linear project AI Job Search tracks ENG-7 (pilot), ENG-8
(foundation), ENG-9 (Backend) and ENG-10 (Frontend). Feature workers remain
blocked until the foundation checkpoint is usable. No remote repository, paid
provider call or production deployment is implied by this local start.

## Owner pause after pilot initialization

The owner subsequently paused Job Search to discuss the coordinator workflow.
The foundation worker was interrupted; partial local scaffolding was preserved.
No feature worker started. Do not resume application implementation without a
new owner instruction. This pause does not stop publication of the separately
reviewed factory changes, which the owner explicitly requested afterward.
