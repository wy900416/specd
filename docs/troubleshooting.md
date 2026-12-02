# Troubleshooting

| Symptom | Fix |
|---|---|
| The delivery flow feels slow | That is the bootstrap lane. Use the `spike` agent for a 90-minute demo first. In a mature project, small changes skip the plan and fleet. |
| `specd` is not in the agent picker | Reload the window. Confirm `.github/agents/specd.agent.md` exists and the folder is trusted. |
| `/fleet` is missing | `/fleet` is a Copilot CLI command. In VS Code, use the custom agents and subagents, or ask `specd` to plan and implement. |
| Skills do not appear in the `/` menu | Confirm `.agents/skills/*/SKILL.md` exists and reload. |
| The runner cannot spawn subagents | Validate in a fresh chat with only the spec path and checklist. Never validate the draft in the same pass that wrote it. |
| Python or the checker is missing | Apply `checklists/validate.md` by hand and write a blocked record; do not claim a hash-bound pass. `tools/specd.py` needs Python 3.10+ and no packages. |
| The spec-author found no global skills | Normal. It records "not accessible" and continues. |
| Validation is blocked | Read the `val` record and its `findings`; the record ids name the fix. Common: no `src`; a `needs-human` fact; an open `conf`; a stale hash. |
| `hash.validated` or `hash.approved` does not match | The spec was edited out of band. The agent restores it from the commit that wrote the hash, then records the intent as a `CHG`; it never "fixes" the hash (`SPEC.md` §8). |
| I edited a spec or source file by hand | Tell the agent what you meant. It stops, re-enters the flow, and reconciles the edit (`SPEC.md` §8). |
| A mature change has no `## Proposal validation` | The validator has not reviewed the proposal. Ask it to run in a fresh context with the CHG path; release is blocked until it records a pass. |
| Validation blocks a reserved fact | Answer the `conf: needs-human` assumption, or move it to a `conf` record; revalidate. |
| The spec has no version | Intentional in `stage: poc`. Semver starts when the spec is approved as a mature baseline. |
| I need to change an approved spec | Never edit it. Ask the agent: it writes a `CHG` with an SLF proposal, reviews impact and approvals, and releases after you echo the hash. See [`../mature/README.md`](../mature/README.md). |
| A mature project has no specs | Ask the agent to backfill one boundary, or to build the manual baseline. See [`../mature/README.md`](../mature/README.md). |
| A mature change is blocked | Check [`../mature/checklists/change.md`](../mature/checklists/change.md): missing consumer, a `minor` with no `notified` entry, a `major` without sign-off, no migration/rollback, or a high-risk change without the security/data owner. |
| The plan says `stale` | The spec changed. Ask the builder to re-plan; do not reuse the old file map. |
| Two agents overwrote each other | The plan assigned one file to two tracks. Fix the file map, then re-run. |
| The spec is too large | Keep one system spec; split only on evidence. See [`bootstrap.md`](bootstrap.md#one-system-spec-first). |
| I want no approval | Bootstrap is agent-validated. Mature changes are tiered by design; a major change needs consumers. |
| I want an approval gate on bootstrap | Add your own review step before accepting; the validator is the built-in gate. |
| `check` exits `2` with "no specs found" | The `--root` is wrong, or this seed has no specs yet. This is deliberate: a gate that checked nothing must not pass. Point it at a root with `specs/**/*.slf`, or use the explicit `--allow-empty` for a seed. |
| A pasted card or screenshot may be stale | Read the first line: `sha:<12hex>` for a quick human check, and `sha256:<64hex>` for the exact source hash. Compare with `python3 tools/specd.py hash <spec>`, or save the render and run `python3 tools/specd.py render --check <view.md>`. |
| I need to know what changed since last time | Save `python3 tools/specd.py digest --root .` as a baseline, then run it with `--baseline <file>`. It prints changed records and fields, plus added/deleted records and specs. |
| I have too many assumptions to review | Run `python3 tools/specd.py digest --risks --root .`; it lists high-risk and agent-only assumptions, high first. |

## First checks

1. **Read the `val`, `asm`, and `dec` records.** They explain most surprises.
2. **Confirm the status.** A validated spec is read-only until the agent's edit
   demotes it to `draft`.
3. **Confirm the hash.** `python3 tools/specd.py hash <spec>` must match the `hash`
   record; a stale plan is not a stale spec.
4. **Check the lane.** Spike, bootstrap, and evolution have different rules; a fix
   from one lane may be an anti-pattern in another.
