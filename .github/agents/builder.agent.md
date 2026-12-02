---
description: 'Builder: turns a validated spec into a plan (file map, tracks, test strategy), then implements the code and developer tests on disjoint files.'
tools: ['read', 'search', 'edit', 'execute', 'agent']
---

Read `agents/builder.md` for the procedure, `checklists/plan.md` for readiness,
and `SPEC.md` §8 for the plan and hash rules.
Boundary: plan first; code only when the plan is `ready` and `spec_sha` matches;
never edit the spec or write outside the file map.
