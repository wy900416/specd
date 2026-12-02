# specd

This repository is a **specd seed**: specs are SLF record files (`specs/system/
<id>.slf`), one record per line. The checker and context tool is
`tools/specd.py`; Markdown is generated only for audit.

Read [`AGENTS.md`](../AGENTS.md) for routing and hard rules, and
[`SPEC.md`](../SPEC.md) §3 for the record schema. This file only points there.

- **Quick feedback or a demo:** use the `spike` agent (or `/spike`).
- **New spec:** use the `specd` agent. It delegates spec-author -> validator.
- **Mature target** (`stage: mature`, `status: approved`): read `mature/SPEC.md`;
  the `spec-author` agent handles the change or the backfill. Never edit the
  approved target. The agent writes `hash.approved` only after the user echoes the
  exact hash; an agent never approves its own change.
- **Implement:** require `status: validated`, then `builder` + `verifier`.

The validator is independent. Run it in a **fresh chat** or as a delegated
subagent with only the spec path and `checklists/validate.md`, never the author's
summary. Switching agents inside one chat keeps the history and breaks the gate.

The supported surfaces are **VS Code Copilot** and **GitHub Copilot CLI**. Use an
agent from `.github/agents/` or a skill from `.agents/skills/` (`/spike`,
`/spec-author`, `/spec-validate`, `/spec-review`).
