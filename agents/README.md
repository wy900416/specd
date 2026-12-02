# Agents

These are **role briefs**, not presets. They are plain Markdown for the supported
surfaces: VS Code Copilot and Copilot CLI.

## Core

| Brief | Use it for | Reads |
|---|---|---|
| `spike.md` | quick feedback: one demo path, 90 minutes | `templates/spike.md`, `checklists/spike.md` |
| `orchestrator.md` | entry point; delegates and parallelizes | `AGENTS.md`, `docs/implementation.md` |
| `spec-author.md` | capture -> draft -> infer -> label | `SPEC.md`, `templates/system.md`, `checklists/validate.md` |
| `spec-validator.md` | independent gate; sets `status: validated` | `SPEC.md`, `checklists/validate.md` |
| `architect.md` | validated spec -> fleet-ready plan | `SPEC.md`, `templates/plan.md`, `checklists/plan.md` |
| `implementer.md` | implement a planned track | `SPEC.md`, `plans/<id>.md`, `.context/<id>.md` |
| `verifier.md` | conformance + acceptance tests from the spec | `SPEC.md`, the target spec, the test strategy |

## Mature only

Do not read these for a new build. They assume an approved baseline.

| Brief | Use it for | Reads |
|---|---|---|
| `change-analyst.md` | mature change -> impact + proposal | `SPEC.md`, `mature/docs/change-mode.md`, `mature/checklists/change.md` |
| `backfiller.md` | existing boundary -> draft baseline | `SPEC.md`, `mature/docs/adoption.md` |
| `spec-reviewer.md` | mature-stage consistency and impact | `SPEC.md`, `mature/checklists/review.md` |

## Handoff

```text
quick feedback:  spike -> demo -> feedback -> kill | iterate | graduate
bootstrap:       orchestrator -> spec-author -> validator
                                                          |
                                                          v
                                        architect -> implementer + verifier (fleet)
evolution:       change-analyst -> validator + spec-reviewer -> agent release after echo
                                                          |
                                                          v
                                        implementer / architect+fleet -> verifier
```

- **spike** is the fast lane: one hypothesis, one demo path, fake boundaries, no
  validator/architect/fleet. It ends with a decision.
- **orchestrator** is the bootstrap entry: it delegates one spec sequentially, then
  plans before implementing.
- **change-analyst** prepares a mature change: impact, compatibility, rollout,
  rollback, approvals, proposed body.
- **backfiller** reconstructs one existing boundary into a draft baseline; the user
  approves it by echo, and the agent records the approval.
- **spec-author** captures the description, writes the traceable draft, then
  reads the repo and the user's global skills to infer, label, and surface
  conflicts.
- **validator** applies the checklist and sets `validated` only on a clean pass.
  It does not read the author's chat summary, plan, or rationale outside the
  spec; the spec's labelled `Basis`, `Why`, and `Alternatives` are evidence
  inside the file.
- **architect** turns the validated spec into `plans/<id>.md`: architecture, file
  map, work tracks, and test strategy. It writes no code.
- **implementer** gets the spec, its ready plan track, and a context pack. If a
  requirement is ambiguous, it stops and reports a spec gap.
- **verifier** gets the spec, its `## Acceptance`, the `## Test Strategy`, and the
  test harness. It does **not** get the architecture notes, file map, or the
  implementer's summary.
- **spec-reviewer** is mature-stage only: cross-service consistency, impact, and
  version hygiene.

The validator and the verifier are separate roles with explicit information
barriers. A gate that reads the author's separate reasoning stops being a gate;
the labelled rationale a spec must carry is part of the file it judges.

## Run one

Use the brief as the agent's system prompt or as the first message:

```text
Read AGENTS.md. Follow agents/spec-author.md. Draft or fill gaps in
specs/system/url-shortener.md.
```

Copilot entry points live in `.github/agents/`. Each is a thin wrapper that points
at one of these briefs. The skills in `.agents/skills/` are the slash commands
(`/spike`, `/spec-author`, `/spec-validate`, `/spec-validate-manual`,
`/spec-review`). The `change-analyst`, `backfiller`, and `spec-reviewer` wrappers
are mature-only; the core path does not use them.

## Why not a preset?

A permanent preset is runner-specific configuration. These briefs are portable and
can be pasted into any agent. Promote one to a preset only when the role and tool
policy are stable.
