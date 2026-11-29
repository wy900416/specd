---
agent: agent
description: 'Prepare a mature change: impact, compatibility, rollout, rollback, approvals, and a proposed target body.'
---

Prepare a mature change to this target:

${input:target}

Requested change:

${input:change}

Follow `agents/change-analyst.md`.
Gate: `mature/checklists/change.md`.
Output: CHG path, bump/risk/compatibility, consumers, approvals needed, blocking findings.
