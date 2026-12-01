---
id: {{id}}
kind: system
title: "{{title}}"
summary: "{{summary}}"
status: draft
stage: poc
owner: "{{owner}}"
updated: {{date}}
tags: [poc]
links: []
---

# {{title}}

> Draft hypothesis. The spec-author captures what the user said, then infers and
> labels the rest; only the validator sets `validated`. POC specs carry no version.
> Keep ids stable. Requirement ids are `REQ-{{ID_UPPER}}-001`: replace
> `{{ID_UPPER}}` with this spec's `id` uppercased (hyphens kept).

## Source

> <the user's description, verbatim, with a date>

## Context

What problem does this system solve, for whom, and why now? State the boundary:
what is inside and what is explicitly outside.

- **Actors:** <actor>: <what they need>
- **Non-goals:** <what this system deliberately does not do>

## Acceptance

The user will accept the POC by trying these:

| Goal | Signal | Scenario | Expected result | Maps to |
|---|---|---|---|---|
| `GOAL-001` | <observable signal> | <what the user does> | <what they see> | `REQ-{{ID_UPPER}}-001` |

An acceptance row is user-facing and observable. It is not a conformance test; it
is what the user will try.

## Requirements

### REQ-{{ID_UPPER}}-001: <testable statement>

- **Priority:** must
- **Source:** user
- **Given:** <precondition>
- **When:** <action>
- **Then:** <observable outcome>

## Assumptions

<!-- The spec-author fills this. A product guess needs a basis, a risk, and a revisit trigger.
     High-risk POC facts: Confirmed: agent (POC), Revisit: before production.
     A fact the user reserved: Confirmed: needs-human.
     Irreversible actions do not belong here; they need the user's confirmation. -->

| # | Assumption | Basis | Risk | Confirmed | Revisit |
|---|---|---|---|---|---|
| | | | | | |

## Agent Decisions

<!-- The spec-author fills this. One implementation choice per row. -->

| # | Question | Chosen | Why | Alternatives | Reversible | Revisit after |
|---|---|---|---|---|---|---|
| | | | | | | |

## Conflicts

<!-- Conflicts with existing specs go here. The user resolves them. -->

| # | Other spec | Conflict | Options | Resolution |
|---|---|---|---|---|
| | | | | |
