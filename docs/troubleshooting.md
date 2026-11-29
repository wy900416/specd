# Troubleshooting

| Symptom | Fix |
|---|---|
| The delivery flow feels slow | That is the bootstrap lane. Use the `spike` agent for a 90-minute demo first. In a mature project, small changes skip the plan and fleet. |
| `specd` is not in the agent picker | Reload the window. Confirm `.github/agents/specd.agent.md` exists and that the folder is trusted. In the VS Code Copilot harness there is no `/new-spec` fallback because prompt files are not loaded; the `specd` agent is the entry point. In Visual Studio or JetBrains, use the prompt picker. |
| `/fleet` is missing | `/fleet` is a Copilot CLI/app command. In VS Code, use the custom agents and subagents, or ask `specd` to plan and implement. |
| `/spike-demo` or `/new-spec` does nothing in VS Code Copilot | Prompt files are not loaded by the VS Code Copilot harness, CLI, or app. Use the matching agent or the `/spec-*` skill. Visual Studio, JetBrains, and VS Code Local do load prompt files. |
| Prompt files do not appear on github.com | Prompt files are an IDE surface. Use the custom agents there, or describe the step. |
| Prompt files do not appear in Visual Studio or JetBrains | Confirm `.github/prompts/*.prompt.md` exists. Visual Studio runs them from the prompt picker or `#prompt:`; JetBrains from its prompt menu and a recent Copilot plugin. |
| Skills do not appear in the `/` menu | Confirm `.agents/skills/*/SKILL.md` exists, switch to the Copilot harness, and reload. `.agents/skills/` is the cross-tool location; if your VS Code build only lists `.github/skills/`, copy the skill directory there and keep `.agents/skills/` for the other agents. |
| The runner cannot spawn subagents | Validate in a fresh chat with only the spec path and checklist. Do not validate the draft in the same pass that wrote it; switching agents in one chat keeps the history. |
| The gap-filler found no global skills | Normal. It records "not accessible" in `## Repo Profile` and continues. |
| Validation is blocked | Read `## Validation`; the blocking list names the fix. Common: a requirement has no `Source`; a user-reserved fact is still `needs-human`; a conflict is open; the hash is stale; content follows `<!-- END VALIDATION -->`. |
| `approved_sha` does not match | The approved baseline was edited in place. Restore it from git; do not "fix" the hash. A change must be a `CHG`. |
| A mature change has no `## Proposal validation` | The validator has not reviewed the effective spec. Select `spec-validator` in a fresh chat with the CHG path; release is blocked until it records a pass. |
| Validation blocks a `service` or `contract` | A kind-required edge is missing. Check SPEC §4 and the front-matter `links`. |
| Validation blocks `## Open Questions` | Resolve each unchecked item, or move it to `## Assumptions` as `Confirmed: needs-human`; revalidate. |
| The version is still `0.1.0` | Intentional in `stage: poc`. Semver starts when the spec is approved as a mature baseline. |
| I need to change an approved spec | Never edit it. Use the `change-analyst` agent, review impact and approvals, and let a human release. See [`change-mode.md`](../mature/docs/change-mode.md). |
| A mature project has no specs | Backfill one boundary with the `backfiller` agent, or write the manual baseline in [`adoption.md`](../mature/docs/adoption.md). |
| A mature change is blocked | Check [`../mature/checklists/change.md`](../mature/checklists/change.md): missing consumer, major without sign-off, no migration/rollback, or a high-risk change without the security/data owner. |
| The plan says `stale` | The spec changed. Ask the `architect` to re-plan; do not reuse the old file map. |
| Two agents overwrote each other | The plan assigned one file to two tracks. Fix the file map, then re-run. |
| The spec is too large | Keep one system spec; split only on evidence. See [`one-big-spec.md`](one-big-spec.md). |
| I want no human approval | Bootstrap is agent-validated. Mature changes are tiered by design; a major change needs consumers. |
| I want a human approval gate on bootstrap | Add your own review step; the validator is the built-in gate. |

## First checks

1. **Read the file the agent wrote.** `## Validation` and `## Assumptions` explain
   most surprises.
2. **Confirm the status.** A validated spec is read-only until an edit demotes it
   to `draft`.
3. **Confirm the hash.** A plan or validation that no longer matches the spec is
   stale, not wrong.
4. **Check the lane.** Spike, bootstrap, and evolution have different rules; a fix
   from one lane may be an anti-pattern in another.
