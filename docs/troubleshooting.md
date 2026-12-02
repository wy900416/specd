# Troubleshooting

| Symptom | Fix |
|---|---|
| The delivery flow feels slow | That is the bootstrap lane. Use the `spike` agent for a 90-minute demo first. In a mature project, small changes skip the plan and fleet. |
| `specd` is not in the agent picker | Reload the window. Confirm `.github/agents/specd.agent.md` exists and the folder is trusted. |
| `/fleet` is missing | `/fleet` is a Copilot CLI command. In VS Code, use the custom agents and subagents, or ask `specd` to plan and implement. |
| Skills do not appear in the `/` menu | Confirm `.agents/skills/*/SKILL.md` exists and reload. |
| The runner cannot spawn subagents | Validate in a fresh chat with only the spec path and checklist. Never validate the draft in the same pass that wrote it. |
| The shell linter or hash command is missing | Apply the checklist by hand and write a blocked record; do not claim a hash-bound pass. `tools/check.sh` needs Bash, `awk`, and `sha256sum` or `shasum`. |
| The spec-author found no global skills | Normal. It records "not accessible" in `## Context` and continues. |
| Validation is blocked | Read `## Validation`; the blocking list names the fix. Common: no `Source`; a `needs-human` fact; an open conflict; a stale hash; content after `<!-- END VALIDATION -->`. |
| `approved_sha` does not match | The baseline was edited out of band. The agent restores it from the commit that wrote `approved_sha`, then records the intent as a `CHG`; it never "fixes" the hash (`SPEC.md` §8). |
| I edited a spec or source file by hand | Tell the agent what you meant. It stops, re-enters the flow, and reconciles the edit (`SPEC.md` §8). |
| A mature change has no `## Proposal validation` | The validator has not reviewed the effective spec. Ask it to run in a fresh context with the CHG path; release is blocked until it records a pass. |
| Validation blocks a reserved fact | Answer the `Confirmed: needs-human` assumption, or move it to `## Conflicts`; revalidate. |
| The spec has no version | Intentional in `stage: poc`. Semver starts when the spec is approved as a mature baseline. |
| I need to change an approved spec | Never edit it. Ask the agent: it writes a `CHG`, reviews impact and approvals, and releases after you echo the hash. See [`../mature/README.md`](../mature/README.md). |
| A mature project has no specs | Ask the agent to backfill one boundary, or to build the manual baseline. See [`../mature/README.md`](../mature/README.md). |
| A mature change is blocked | Check [`../mature/checklists/change.md`](../mature/checklists/change.md): missing consumer, a `minor` with no `notified` entry, a `major` without sign-off, no migration/rollback, or a high-risk change without the security/data owner. |
| The plan says `stale` | The spec changed. Ask the builder to re-plan; do not reuse the old file map. |
| Two agents overwrote each other | The plan assigned one file to two tracks. Fix the file map, then re-run. |
| The spec is too large | Keep one system spec; split only on evidence. See [`bootstrap.md`](bootstrap.md#one-system-spec-first). |
| I want no approval | Bootstrap is agent-validated. Mature changes are tiered by design; a major change needs consumers. |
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
