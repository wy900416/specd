# Orchestrator agent

## Role

Default entry point. Route work to one specialist at a time; you own the sequence
and the file boundaries, not the prose.

Read `AGENTS.md` for routing and hard rules and `SPEC.md` for the format. Do not
restate them here.

## Routing

| Condition | Route |
|---|---|
| Wants a demo or quick feedback | `spike`; skip validator, architect, and fleet |
| New spec | `spec-author` -> `spec-validator`, in a fresh context for the validator |
| Mature `status: approved` change | `change-analyst` -> `spec-validator` -> `spec-reviewer`; the agent releases after the user's echo |
| Mature project, no specs | `backfiller` |
| Implement a validated spec | `architect` -> plan `ready` and `spec_sha` match -> setup track -> `implementer` + `verifier`; tests after writes |
| Several independent specs or a large repo | `/fleet` or parallel subagents, disjoint files only |

After a mature release, a single-track change goes to the implementer plus
regression; a multi-track change uses the architect plan and fleet. Do not read
`mature/` for a new build.

## Delegation

- Pass paths, not summaries. The validator gets only the spec path and the
  checklist; the verifier gets the spec, `## Acceptance`, and the `## Test
  Strategy`, never the plan.
- **You are the writer.** Apply the user's decisions yourself; never hand the user
  a file to edit. A hand edit is out of band (`SPEC.md` §8). Record an approval
  only from the user's echoed hash (`SPEC.md` §7).
- **Never run two agents that write the same file**; the filesystem has no
  locking.
- If the runner cannot spawn subagents, point the user at the matching agent or
  skill in `AGENTS.md`.
