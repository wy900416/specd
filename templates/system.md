---
id: {{id}}
kind: system
title: "{{title}}"
summary: "{{summary}}"
version: 0.1.0
status: draft
stage: poc
owner: "{{owner}}"
domain: ""
level: L1
created: {{date}}
updated: {{date}}
tags: [poc]
decision_mode: agent-assisted
source: chat
validated_by: ""
validated_at: ""
validated_sha: ""
conflicts_with: []
links: []
---

# {{title}}

> Draft hypothesis. The writer fills what the user said; the gap-filler fills the
> rest; only the validator sets `validated`. Version stays `0.1.0` in the POC
> stage. Keep `REQ-SYS-001` as this spec's prefix and keep ids stable.

## Source

> <the user's description, verbatim, with a date>

## Repo Profile

| Area | Finding | Evidence |
|---|---|---|
| Language | | `repo:<path>:<line>` |
| Framework | | `repo:<path>:<line>` |
| Tests | | `repo:<path>:<line>` |
| Conventions | | `repo:<path>:<line>` |
| Global skills | | `global-skill:<name>` or "not accessible" |

## Context

What problem does this system solve, for whom, and why now? State the boundary:
what is inside and what is explicitly outside.

## Goals

- `GOAL-001`: <measurable outcome and the signal that shows it>

## Acceptance

The user will accept the POC by trying these:

| # | Scenario | Expected result | Maps to |
|---|---|---|---|
| 1 | <what the user does> | <what they see> | `GOAL-001` or `REQ-SYS-001` |

An acceptance criterion is user-facing and observable. It is not a conformance
test; it is what the user will try.

## Non-goals

- <what this system deliberately does not do>

## Actors

- <actor>: <what they need>

## Requirements

### REQ-SYS-001: <testable statement>

- **Priority:** must
- **Normative:** true
- **Source:** user
- **Given:** <precondition>
- **When:** <action>
- **Then:** <observable outcome>

## Assumptions

<!-- The gap-filler fills this. A product guess needs a basis, a risk, and a revisit trigger.
     High-risk POC facts: Confirmed: agent (POC), Revisit: before production.
     A fact the user reserved: Confirmed: needs-human. -->

| # | Assumption | Basis | Risk | Confirmed | Revisit |
|---|---|---|---|---|---|
| | | | | | |

## Agent Decisions

<!-- The gap-filler fills this. One implementation choice per row. -->

| # | Question | Chosen | Why | Alternatives | Reversible | Revisit after |
|---|---|---|---|---|---|---|
| | | | | | | |

## Open Questions

<!-- No open question yet. Add a question with an owner only if it blocks
     validation; an unchecked item blocks. -->

## Conflicts

<!-- Conflicts with existing specs go here. The user resolves them. -->

| # | Other spec | Conflict | Options | Resolution |
|---|---|---|---|---|
| | | | | |

<!-- BEGIN VALIDATION -->
## Validation

<!-- The validator replaces this block. Keep END as the last line of the file.
     The canonical hash excludes everything between the two markers. -->
- Not run yet. The validator writes this section.
<!-- END VALIDATION -->
