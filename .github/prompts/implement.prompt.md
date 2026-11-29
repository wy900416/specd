---
agent: agent
description: 'Implement a validated spec from a ready plan: dispatch implementation and test tracks, then run the conformance gate.'
---

Implement this validated spec from a ready plan:

${input:spec}

Follow `agents/orchestrator.md`, `docs/fleet.md`, and `docs/implementation.md`.
Gate: `checklists/plan.md` (plan ready) and the plan's verification command.
Output: tracks, test results, spec gaps, and conformance vs acceptance.
