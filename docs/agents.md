# Agents, skills, and surfaces

The role briefs in `agents/` are the source of truth. The Copilot files are thin
wrappers, and both supported surfaces read the same briefs.

## Surfaces

| Surface | Path |
|---|---|
| Always-on instructions | `AGENTS.md`, `.github/copilot-instructions.md` |
| Path instructions | `.github/instructions/*.instructions.md` |
| Selectable agents | `.github/agents/*.agent.md` |
| Skills / slash commands | `.agents/skills/*/SKILL.md` |
| Agent entry point | [`AGENTS.md`](../AGENTS.md) |

Custom agents use `.github/agents/*.agent.md`; the older
`.github/chatmodes/*.chatmode.md` format has been superseded. Skills live in
`.agents/skills/` and are discovered by Copilot. Agents and skills are the only
entry points.

## Harness notes

- **VS Code Copilot and Copilot CLI:** agents, `skills:` preloads,
  `user-invocable`, instructions, and `.agents/skills/` work. Delegation uses the
  native `task` tool. Routing comes from `AGENTS.md` and
  `.github/agents/specd.agent.md`.
- **Skills location:** `.agents/skills/` is the project skill location; both
  supported surfaces read it.

## Which agent?

### Core

| Task | Agent | Why |
|---|---|---|
| Quick feedback / a demo | `spike` | one path, fake data, 90 minutes |
| New spec, end to end | `specd` | routes writer -> gap-filler -> validator |
| Draft only | `spec-writer` | no gap-fill or validation |
| Fill gaps on an existing draft | `gap-filler` | repo + global-skill inference |
| Validate only | `spec-validator` | independent gate; sets `validated` |
| Plan implementation | `architect` | architecture, file map, tracks, test strategy |
| Implement a planned track | `implementer` | one disjoint file set |
| Conformance + acceptance tests | `verifier` | tests from the spec, not the code |
| Several independent specs | `/fleet` + `specd` or `spec-writer` per file | disjoint files only |
| Implementation + tests | `/fleet` + `implementer` / `verifier` per track | plan must be ready first |

### Mature only

Do not pick these for a new build. See [`mature/README.md`](../mature/README.md).

| Task | Agent | Why |
|---|---|---|
| Change a mature spec | `change-analyst` | impact, compatibility, proposal, approvals |
| Adopt a mature project | `backfiller` | draft baseline from code and tests |
| Change review | `spec-reviewer` | graph consistency, impact, version hygiene |

You do not need to switch agents for the normal flow: select `specd` once. Switch
manually when you want to force a role, such as a second independent validation in
a fresh chat or a draft-only pass.

## Entry points

| Intent | Agent | Skill |
|---|---|---|
| Quick feedback / demo | `spike` | `/spike` |
| New spec, end to end | `specd` | — |
| Draft only | `spec-writer` | `/spec-draft` |
| Fill gaps | `gap-filler` | `/spec-gap-fill` |
| Validate only | `spec-validator` (fresh chat) | `/spec-validate` |
| Build a context pack | `architect` | `/spec-context` |
| Mature review | `spec-reviewer` | `/spec-review` |
| Plan implementation | `architect` | — |
| Implement a track | `implementer` | — |
| Conformance + acceptance | `verifier` | — |
| Change a mature spec | `change-analyst` | — |
| Adopt a mature project | `backfiller` | — |

`gap-filler` and `spec-reviewer` are hidden from the picker
(`user-invocable: false`); `specd` delegates to them. Use the matching skill
(`/spec-gap-fill`, `/spec-review`) or read the brief directly if you need to force
one.

## Global skills

The gap-filler also reads the user's installed global skills, if the runtime
exposes them:

```text
~/.copilot/skills/*/SKILL.md
~/.agents/skills/*/SKILL.md
~/.claude/skills/*/SKILL.md
```

Read-only. It cites `global-skill:<name>` and never copies their content into the
spec. If the runtime does not expose them, the gap-filler records "not accessible"
in `## Context` and continues.

## Where the rules live

| File | Role |
|---|---|
| [`../AGENTS.md`](../AGENTS.md) | Routing and hard rules |
| [`../SPEC.md`](../SPEC.md) | Core normative format and POC lifecycle |
| [`../mature/SPEC.md`](../mature/SPEC.md) | Mature-stage normative rules |
| [`../agents/`](../agents/) | Role briefs (source of truth) |
| [`../checklists/`](../checklists/) | Pass/fail gates |
| [`../templates/`](../templates/) | Core spec and plan skeletons |
| [`../mature/`](../mature/) | Opt-in mature docs, checklists, and templates |
