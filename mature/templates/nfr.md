---
id: {{id}}
kind: {{kind}}
title: "{{title}}"
summary: "{{summary}}"
version: {{version}}
status: draft
stage: mature
owner: "{{owner}}"
applies_to: []
updated: {{date}}
tags: []
links: []
---

# {{title}}

> Draft. An NFR is a constraint, not a feature. State who it applies to, how it is
> measured, and what happens when the budget is exhausted.

## Applies to

- kinds: `service`, `contract`
- tags: <optional>

## Requirements

### REQ-{{ID_UPPER}}-001: <measurable statement>

- **Priority:** must
- **Source:** user
- **Given:** <load / condition>
- **When:** <period or operation>
- **Then:** <threshold and measurement window>

## Measurement

- signal: <metric / log / trace / audit>
- query: <how to compute it>
- window: <e.g. 30 days>
- threshold: <e.g. p95 < 300 ms>

## Budget and response

What happens when the budget is exhausted? Who is notified? What is degraded first?

## Source

> <the user's description or backfill request, verbatim, with a date>

## Context

What problem does this boundary solve, for whom, and why now? State the boundary.

## Assumptions

| # | Assumption | Basis | Risk | Confirmed | Revisit |
|---|---|---|---|---|---|
| | | | | | |

## Agent Decisions

| # | Question | Chosen | Why | Alternatives | Reversible | Revisit after |
|---|---|---|---|---|---|---|
| | | | | | | |

## Conflicts

| # | Other spec | Conflict | Options | Resolution |
|---|---|---|---|---|
| | | | | |
