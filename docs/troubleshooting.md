# Troubleshooting

| Symptom | Fix |
|---|---|
| The delivery flow feels slow | That is the bootstrap lane. Use the `spike` agent for a 90-minute demo first. In a mature project, small changes skip the plan and fleet. |
| `specd` is not in the agent picker | Reload the window. Confirm `.github/agents/specd.agent.md` exists and that the folder is trusted. The `specd` agent is the entry point. |
| `/fleet` is missing | `/fleet` is a Copilot CLI command. In VS Code, use the custom agents and subagents, or ask `specd` to plan and implement. |
| Skills do not appear in the `/` menu | Confirm `.agents/skills/*/SKILL.md` exists and reload. `.agents/skills/` is the project skill location. |
| The runner cannot spawn subagents | Validate in a fresh chat with only the spec path and checklist. Do not validate the draft in the same pass that wrote it; switching agents in one chat keeps the history. |
| The shell linter or hash command is missing | Use the `spec-validate-manual` skill (`.agents/skills/spec-validate-manual/SKILL.md`). It applies the checks by hand and blocks if no canonical hash can be computed. The linter needs Bash, `awk`, and `sha256sum` or `shasum`. |
| The spec-author found no global skills | Normal. It records "not accessible" in `## Context` and continues. |
| Validation is blocked | Read `## Validation`; the blocking list names the fix. Common: a requirement has no `Source`; a user-reserved fact is still `needs-human`; a conflict is open; the hash is stale; content follows `<!-- END VALIDATION -->`. |
| `approved_sha` does not match | The baseline was edited out of band (by hand or by another process). The agent restores it from the commit that wrote `approved_sha`, then records the intent as a `CHG`; it never "fixes" the hash (SPEC §8). |
| I edited a spec or source file by hand | Tell the agent what you meant. It stops, re-enters the flow, and reconciles the edit (SPEC §8); it never updates a hash to match edited bytes. |
| A mature change has no `## Proposal validation` | The validator has not reviewed the effective spec. Select `spec-validator` in a fresh chat with the CHG path; release is blocked until it records a pass. |
| Validation blocks a `service` or `contract` | A kind-required edge is missing. Check SPEC §4 and the front-matter `links`. |
| Validation blocks a user-reserved fact | Answer the `Confirmed: needs-human` assumption, or move it to `## Conflicts`; revalidate. |
| The spec has no version | Intentional in `stage: poc`. Semver starts when the spec is approved as a mature baseline. |
| I need to change an approved spec | Never edit it. Ask the agent: it uses `change-analyst`, reviews impact and approvals, and releases after you echo the hash. See [`change-mode.md`](../mature/docs/change-mode.md). |
| A mature project has no specs | Backfill one boundary with the `backfiller` agent, or have the agent build the manual baseline from [`adoption.md`](../mature/docs/adoption.md). |
| A mature change is blocked | Check [`../mature/checklists/change.md`](../mature/checklists/change.md): missing consumer, a `minor` with no `notified` entry per consumer, major without sign-off, no migration/rollback, or a high-risk change without the security/data owner. |
| The plan says `stale` | The spec changed. Ask the `architect` to re-plan; do not reuse the old file map. |
| Two agents overwrote each other | The plan assigned one file to two tracks. Fix the file map, then re-run. |
| The spec is too large | Keep one system spec; split only on evidence. See [`bootstrap.md`](bootstrap.md#one-system-spec-first). |
| I want no human approval | Bootstrap is agent-validated. Mature changes are tiered by design; a major change needs consumers. |
| I want an approval gate on bootstrap | Add your own review step before accepting; the validator is the built-in gate. |

## First checks

1. **Read the file the agent wrote.** `## Validation` and `## Assumptions` explain
   most surprises.
2. **Confirm the status.** A validated spec is read-only until the agent's edit
   demotes it to `draft`.
3. **Confirm the hash.** A plan or validation that no longer matches the spec is
   stale, not wrong.
4. **Check the lane.** Spike, bootstrap, and evolution have different rules; a fix
   from one lane may be an anti-pattern in another.
