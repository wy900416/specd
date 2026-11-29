---
id: {{id}}
kind: {{kind}}
title: "{{title}}"
summary: "{{summary}}"
version: {{version}}
status: draft
stage: mature
decision_mode: agent-assisted
validated_by: ""
validated_at: ""
validated_sha: ""
owner: "{{owner}}"
domain: ""
level: "{{level}}"
created: {{date}}
updated: {{date}}
tags: []
links: []
---

# {{title}}

> Draft. Record the decision and the alternatives that were rejected. A decision
> without rejected alternatives is usually a preference, not an ADR.

## Context

What forces are at play? What constraint makes this decision necessary now?

## Decision

State the decision in one paragraph, in the active voice.

> An ADR is exempt from `## Requirements` (see SPEC §3): the decision itself is
> the binding record. Affected specs link to it with `decided-by`.

## Alternatives considered

| Alternative | Why rejected |
|---|---|
| <alternative> | <reason> |

## Consequences

- positive: <...>
- negative: <...>
- follow-up: <...>

> Accepted decisions use `status: approved`; superseded decisions use
> `status: deprecated`. The body does not carry a second status label.

## Source

> <the user's description or backfill request, verbatim, with a date>

## Repo Profile

| Area | Finding | Evidence |
|---|---|---|
| Language | | `repo:<path>:<line>` |
| Framework | | `repo:<path>:<line>` |
| Tests | | `repo:<path>:<line>` |
| Conventions | | `repo:<path>:<line>` |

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


## Open Questions

<!-- No open question yet. Add a question with an owner only if it blocks
     validation; an unchecked item blocks. -->

<!-- BEGIN VALIDATION -->
## Validation

<!-- The validator replaces this block. Keep END as the last line of the file.
     The canonical hash excludes everything between the two markers. -->
- Not run yet. The validator writes this section.
<!-- END VALIDATION -->
