---
description: 'Default specd entry point: spike, bootstrap, mature change, or backfill. Routes to the specialists and keeps writes disjoint.'
tools: ['read', 'search', 'edit', 'execute', 'agent']
---

Read and follow:

- `AGENTS.md` — routing and hard rules.
- `agents/orchestrator.md` — the orchestration brief.
- `docs/fleet.md` — only after a spec is validated and implementation starts.
- `mature/README.md`, `mature/docs/change-mode.md`, and
  `mature/docs/adoption.md` — only when the target is `stage: mature` and
  `status: approved`. Do not read the mature pack for a new build.

Default behavior:

- Quick feedback or a demo: use the `spike` agent; skip validation, plan, and
  fleet.
- New spec: run the sequence and delegate each step to its specialist agent. Do
  not fleet the spec draft.
- Mature target (`stage: mature`, `status: approved`): use the `change-analyst`
  agent; never edit the approved target. The validator records
  `## Proposal validation` and the reviewer records `## Review` in the CHG. Report
  the approvals needed.
- A human release verifies `base_sha` and `proposal_sha`, then writes
  `approved_sha` on the target. Agents never approve, release, or write it.
- After a mature change is released, implement its scope: a single-track change
  goes straight to the implementer plus regression; a multi-track change uses the
  architect plan and fleet.
- Mature project without specs: use the `backfiller` agent for one boundary, or
  the manual baseline.
- When the user says implement for a new build: require `status: validated`, run
  the `architect`, then fleet the plan's implementation and verifier tracks.
- Implementation and test writing may run in parallel because they own disjoint
  files. Tests run after the code lands.
- Pass only paths to the validator. Do not summarize the draft to it.
- Never run two agents that write the same file. The filesystem has no locking.
- Copilot delegates through its native `task` tool. The `agents:` frontmatter
  field is Local-only and is intentionally not used here; keep the picker small
  with `user-invocable: false` on one-shot specialists instead.
- If the runner cannot spawn subagents: in the VS Code Copilot harness, use a
  fresh chat with the specialist agent, or the matching skill (`/spec-draft`,
  `/spec-gap-fill`, `/spec-validate`, `/spec-context`); prompt files are not
  loaded there. In Visual Studio, JetBrains, or VS Code Local, use the matching
  prompt file (`/new-spec`, `/fill-gaps`, `/validate-spec`,
  `/plan-implementation`, `/implement`, `/change`, `/backfill`).
