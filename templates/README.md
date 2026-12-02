# Templates

The seed has **one POC kind**, `system`, plus the plan and spike forms. The mature
change template lives in [`../mature/templates/change.md`](../mature/templates/change.md).

| Template | Use |
|---|---|
| `system.md` | The bootstrap default. One per product; boundary, actors, requirements, acceptance. |
| `spike.md` | Timeboxed demo log: hypothesis, demo contract, feedback, decision. |
| `plan.md` | Implementation plan from the builder: architecture, file map, tracks, test strategy. |

Every spec template carries `## Source`, `## Context`, `## Assumptions`,
`## Agent Decisions`, and `## Conflicts`; a `system` also carries
`## Requirements` and `## Acceptance`. The validator adds the marker-delimited
`## Validation` block on first validation; templates ship no placeholder block.

See [`../SPEC.md`](../SPEC.md) for the required sections and
[`../mature/README.md`](../mature/README.md) for the baseline and promotion rules.
