# ADR 0002 · Retain manual delivery gates after F19

Date: 2026-12-14. Status: proposed in ENG-47.

## Context

The [F19 comparison](../implementation/ENG-47-comparative-evaluation.md)
exercised ordinary Codex and Factory using matched synthetic fixtures and
fresh model sessions. The study could observe task outcomes, request-to-ready
time and local controller actions. Actual owner effort, total usage coverage,
expense and maintenance cost remain unknown.

## Decision

Retain the P1 manual process and version-bound requirements, scoped handoffs,
and independent review and QA. Avoid adding default handoffs to routine,
already specified tasks on the strength of this study. Model-facing handoff
receipts and coordinator dispatch permissions should have separate interfaces
when exercised in further studies.

Defer a Symphony background experiment. Revisit when several comparable
cases link losses specifically to session startup, maintenance or waiting
for a closed client. Verify comparable human effort and maintenance before
recommending broader adoption.

## Consequences

The same safety and quality controls continue for consequential work. Existing
routing remains advisory. The study leaves open whether Factory saves owner
time in representative work.
