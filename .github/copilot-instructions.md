# specd

This repository is a **specd seed**: Markdown specs, no runtime, no build step.

Read [`AGENTS.md`](../AGENTS.md) for routing and hard rules, and
[`SPEC.md`](../SPEC.md) for the normative format. This file only points there; it
does not repeat them.

- **Quick feedback or a demo:** use the `spike` agent (or `/spike`).
- **New spec:** use the `specd` agent. It delegates writer -> gap-filler ->
  validator.
- **Mature target** (`stage: mature`, `status: approved`): use `change-analyst`
  for a change or `backfiller` for a missing baseline. Never edit the approved
  target. A human approves and releases; an agent never writes `approved_sha`.
- **Implement:** require `status: validated`, then `architect` -> `implementer` +
  `verifier`.

The validator is independent. Run it in a **fresh chat** or as a delegated
subagent with only the spec path and `checklists/validate.md`, never the writer's
summary. Switching agents inside one chat keeps the history and breaks the gate.

The VS Code Copilot harness, Copilot CLI, and Copilot app do not load
`*.prompt.md` files; Visual Studio, JetBrains, and VS Code Local do. The skills in
`.agents/skills/` are the portable slash commands (`/spike`, `/spec-draft`,
`/spec-gap-fill`, `/spec-validate`, `/spec-context`, `/spec-review`).
