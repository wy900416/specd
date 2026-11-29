---
agent: agent
description: 'Check a spec against every other spec and record conflicts for the user to resolve.'
---

Check this spec for conflicts:

${input:spec}

Follow `agents/gap-filler.md`.
Gate: `checklists/validate.md`.
Output: `## Conflicts` rows and the blocking choices for the user.
