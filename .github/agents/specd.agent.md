---
description: 'Default specd entry point: spike, bootstrap, mature change, or backfill. Routes to the specialists and keeps writes disjoint.'
tools: ['read', 'search', 'edit', 'execute', 'agent']
---

Read `AGENTS.md` for routing and `agents/orchestrator.md` for the procedure.
Boundary: the agent is the only writer; the user never edits a file and approves
by echoing the exact hash. Mature only for approved targets; write `approved_sha`
only after that echo; never run two writers on one file.
