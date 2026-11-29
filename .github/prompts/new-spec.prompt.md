---
agent: agent
description: 'Create a specd spec from a description, fill the gaps, and validate it.'
---

Create a spec from this description:

${input:description}

Follow `agents/spec-writer.md`, then `agents/gap-filler.md` and `agents/spec-validator.md`.
Gate: `checklists/validate.md`.
Output: spec path, key requirements, assumptions, fenced risks, validation result.
