# specd

This repository is a **specd seed**: Markdown specs. Authoring needs no runtime or
build step; an optional shell linter lives in `tools/`.

Read [`AGENTS.md`](../AGENTS.md) for routing and hard rules, and
[`SPEC.md`](../SPEC.md) for the normative format. This file only points there; it
does not repeat them. If the two disagree, `SPEC.md` wins.

- **Quick feedback or a demo:** use the `spike` agent (or `/spike`).
- **New spec:** use the `specd` agent. It delegates spec-author -> validator.
- **Mature target** (`stage: mature`, `status: approved`): read `mature/SPEC.md`;
  use `change-analyst` for a change or `backfiller` for a missing baseline. Never
  edit the approved target. The agent writes `approved_sha` only after the user
  echoes the exact hash; an agent never approves its own change.
- **Implement:** require `status: validated`, then `architect` -> `implementer` +
  `verifier`.

The validator is independent. Run it in a **fresh chat** or as a delegated
subagent with only the spec path and `checklists/validate.md`, never the author's
summary. Switching agents inside one chat keeps the history and breaks the gate.

The supported surfaces are **VS Code Copilot** and **GitHub Copilot CLI**. Use an
agent from `.github/agents/` or a skill from `.agents/skills/` (`/spike`,
`/spec-author`, `/spec-validate`, `/spec-validate-manual`, `/spec-review`).
