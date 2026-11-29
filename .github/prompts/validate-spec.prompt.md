---
agent: agent
description: 'Validate a spec with checklists/validate.md, or a mature proposal with mature/checklists/validate-proposal.md.'
---

Validate this spec or change:

${input:spec}

Follow `agents/spec-validator.md`.
Gate: `checklists/validate.md` (bootstrap) or `mature/checklists/validate-proposal.md` (mature change).
Output: `## Validation` or `## Proposal validation` with pass/blocked and exact fixes.
