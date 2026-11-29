# Agents, skills, and surfaces

The role briefs in `agents/` are the source of truth. The Copilot files are thin
wrappers, so the same procedure works in DSH, Claude Code, Cursor, or a custom
loop.

## Surfaces

| Surface | Path |
|---|---|
| Always-on instructions | `AGENTS.md`, `.github/copilot-instructions.md` |
| Path instructions | `.github/instructions/*.instructions.md` |
| Selectable agents | `.github/agents/*.agent.md` |
| Skills / slash commands | `.agents/skills/*/SKILL.md` |
| Prompt files (Visual Studio, JetBrains, VS Code Local) | `.github/prompts/*.prompt.md` |
| Cross-tool entry | [`AGENTS.md`](../AGENTS.md) |

Custom agents use `.github/agents/*.agent.md`; the older
`.github/chatmodes/*.chatmode.md` format has been superseded. Skills live in
`.agents/skills/` and are discovered by Copilot and other skills-aware agents.
Prompt files remain a supported surface in Visual Studio, JetBrains, and VS Code's
Local harness; the VS Code Copilot harness does not load them, so the skills and
agents are the Copilot-harness entry points.

## Harness notes

- **VS Code Copilot harness, Copilot CLI, Copilot app:** agents, `skills:`
  preloads, `user-invocable`, instructions, and `.agents/skills/` work. Prompt
  files are not loaded. Delegation uses the native `task` tool. The `agents:`
  frontmatter field is Local-only, so it does not constrain a Copilot
  orchestrator; routing comes from `AGENTS.md` and `.github/agents/specd.agent.md`.
- **Visual Studio and JetBrains:** custom agents work; prompt files load from
  `.github/prompts/`. Visual Studio runs them from the prompt picker or
  `#prompt:`; JetBrains from its prompt menu and also reads `AGENTS.md`.
- **Local harness:** deprecated and removed by February 2027. It reads
  `.github/prompts/` and `.agents/skills/`.
- **Other agents:** read `AGENTS.md` and the role briefs. `.agents/skills/` is the
  cross-tool project skill location (Codex and DSH also read it).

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

## Prompt files (Visual Studio, JetBrains, VS Code Local)

These are thin wrappers over the same agents and briefs. They are not loaded by
the VS Code Copilot harness, Copilot CLI, or the Copilot app; use the agents and
skills there.

| Command | Input | Step |
|---|---|---|
| `/spike-demo` | a description | 90-minute demo, feedback, decision |
| `/new-spec` | a description | draft, gap-fill, validate |
| `/fill-gaps` | spec path | repo profile, assumptions, decisions, conflicts |
| `/validate-spec` | spec path or CHG path | bootstrap or proposal validation |
| `/check-conflicts` | spec path | writes `## Conflicts` for the user to resolve |
| `/plan-implementation` | spec path | `plans/<id>.md` with architecture, tracks, tests |
| `/implement` | spec path | implementation and conformance tests |
| `/build-index` | none | `specs/INDEX.md` when the trigger is met |
| `/change` | target + change | impact, proposal, approvals for a mature spec |
| `/backfill` | a boundary | draft baseline from existing code |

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
in `## Repo Profile` and continues.

## Where the rules live

| File | Role |
|---|---|
| [`../AGENTS.md`](../AGENTS.md) | Routing and hard rules |
| [`../SPEC.md`](../SPEC.md) | Normative format and lifecycle |
| [`../agents/`](../agents/) | Role briefs (source of truth) |
| [`../checklists/`](../checklists/) | Pass/fail gates |
| [`../templates/`](../templates/) | Core spec and plan skeletons |
| [`../mature/`](../mature/) | Opt-in mature docs, checklists, and templates |
