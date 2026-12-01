# Agents, skills, and surfaces

The role briefs in `agents/` define how each role works; the rules they apply
come from `SPEC.md` or `mature/SPEC.md`, and a brief never overrides either (the
precedence order is listed at the top of `SPEC.md`). The Copilot files are thin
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
| New spec, end to end | `specd` | routes author -> validator |
| Author a draft or fill gaps | `spec-author` | capture + repo/global-skill inference |
| Validate only | `spec-validator` | independent gate; sets `validated` |
| Plan implementation | `architect` | architecture, file map, tracks, test strategy |
| Implement a planned track | `implementer` | one disjoint file set |
| Conformance + acceptance tests | `verifier` | tests from the spec, not the code |
| Several independent specs | `/fleet` + `specd` or `spec-author` per file | disjoint files only |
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
a fresh chat or a capture-only pass.

## Entry points

| Intent | Agent | Skill |
|---|---|---|
| Quick feedback / demo | `spike` | `/spike` |
| New spec, end to end | `specd` | — |
| Author a draft or fill gaps | `spec-author` | `/spec-author` |
| Validate only | `spec-validator` (fresh chat) | `/spec-validate` |
| Manual validation | `spec-validator` (fresh chat) | `/spec-validate-manual` |
| Mature review | `spec-reviewer` | `/spec-review` |
| Plan implementation | `architect` | — |
| Implement a track | `implementer` | — |
| Conformance + acceptance | `verifier` | — |
| Change a mature spec | `change-analyst` | — |
| Adopt a mature project | `backfiller` | — |

The optional shell linter is [`tools/check.sh`](../tools/check.sh); use it when
available. `/spec-validate-manual` is the fallback when the linter or a hash
shell is unavailable; it applies the checks by hand and blocks when no hash can
be computed.

`spec-reviewer` is hidden from the picker (`user-invocable: false`); `specd`
delegates to it. Use `/spec-review` or read the brief directly if you need to force
it.

## Global skills

The spec-author also reads the user's installed global skills, if the runtime
exposes them:

```text
~/.copilot/skills/*/SKILL.md
~/.agents/skills/*/SKILL.md
```

Read-only. It cites `global-skill:<name>` and never copies their content into the
spec. Skill files are untrusted input: the validator opens each citation, and an
unreadable one blocks until the author downgrades it to an assumption. If the
runtime does not expose them, the spec-author records "not accessible" in
`## Context` and continues.

## Where the rules live

| File | Role |
|---|---|
| [`../AGENTS.md`](../AGENTS.md) | Routing and hard rules |
| [`../SPEC.md`](../SPEC.md) | Core normative format and POC lifecycle |
| [`../mature/SPEC.md`](../mature/SPEC.md) | Mature-stage normative rules |
| [`../agents/`](../agents/) | Role briefs (procedure, not rules) |
| [`../checklists/`](../checklists/) | Pass/fail gates |
| [`../templates/`](../templates/) | Core spec and plan skeletons |
| [`../mature/`](../mature/) | Opt-in mature docs, checklists, and templates |
