# specd

**Spec-driven development for new and mature projects.** Start with a spike when
you need feedback; bootstrap a spec when you know what to build; evolve an approved
baseline when the project is mature. No interview, no ceremony, no required
runtime.

Specs are plain Markdown. Authoring needs no runtime, build step, or parser; an
optional shell linter enforces a mechanical subset. The seed works with VS
Code Copilot and GitHub Copilot CLI.

You describe, decide, and accept. The agent writes every spec, plan, change, test,
and line of code; you never edit a file by hand.

New here? Jump to the [quick start](#quick-start) or the
[manual index](docs/README.md). The
[worked example](examples/url-shortener/README.md) shows a validated spec and the
checker's pass/block behaviour.

## Three lanes

| Lane | Question | Flow | When |
|---|---|---|---|
| **Spike** | Would this be useful? | hypothesis -> demo -> feedback -> decide | 90 minutes, before a baseline |
| **Bootstrap** | What exactly to build? | describe -> draft + infer -> validate -> plan -> implement + test | new product or pre-baseline spec |
| **Evolution** | How do we change this safely? | change -> impact -> proposal -> tiered approval -> release -> verify | an approved baseline exists |

Start with a spike when you are unsure. Bootstrap creates the first baseline.
Evolution changes an approved baseline; it is opt-in under `mature/` and is the
default once the project is mature.

The end-to-end loop, including gates and artifacts: [`docs/workflow.md`](docs/workflow.md).

## How it works

- **Describe, don't interview.** One paragraph in, one draft spec out. The first
  useful answers come from a running product, not a questionnaire.
- **One writer.** The agent writes every spec, plan, change, test, and source
  file; you never edit one by hand. If a hand edit appears, the agent stops and
  reconciles it (SPEC §8). An approval is your decision, and the agent records it
  only after you echo the exact hash (SPEC §7).
- **Infer, but label.** The agent chooses the stack, structure, and defaults, and
  records each guess with a basis, a risk, and a revisit trigger.
- **Fence the risky facts; ask about irreversible actions.** Facts about
  security, privacy, data ownership/PII, authentication, retention, pricing,
  legal, and compliance are inferred for the POC only with fake data, marked
  `Risk: high`, and confirmed before promotion. A breaking contract, one-way
  migration, real money/PII, or deletion is an action: fake data cannot fence it,
  so it needs the user's confirmation. The full list is in SPEC §7.
- **Validate, don't approve.** A separate `spec-validator` applies the checklist;
  the optional shell linter verifies the content hash. Humans approve only when the
  project is mature.
- **Acceptance is not conformance.** The spec has a `## Acceptance` table; green
  tests prove the code matches the spec, not that the user wants it. The user
  accepts the outcome at the first baseline.
- **Record every gate.** Validation lives in a marker-delimited block; a mature
  change records `## Proposal validation` and `## Review`, a promotion commits
  `reviews/<id>.review.md`, and release binds the new baseline with `approved_sha`.
- **Plan before parallel code.** The architect writes `plans/<id>.md`; then
  implementers and the verifier write disjoint files.

## Optional shell linter

[`tools/check.sh`](tools/check.sh) is a small Bash linter for the mechanical
subset of the format: frontmatter basics, required sections, `REQ-` ids, hashes,
and validation records. It is optional; the Markdown workflow works without it.
It needs Bash, `awk`, and `sha256sum` or `shasum`; see
[`tools/README.md`](tools/README.md).

When the linter or a hash shell is unavailable, the `spec-validate-manual` skill
applies the checks by hand and writes a blocked record instead of claiming a
hash-bound pass.

## Where the human guard is

Most of the flow is agent-run. A human is in the loop at exactly these points:

| Point | What the human does | Why here |
|---|---|---|
| POC spec | Nothing. The agent drafts, validates, and writes the file. | The draft is a cheap hypothesis; speed beats approval. |
| POC exceptions | Resolves an open conflict, answers a `Confirmed: needs-human` fact, or confirms a high-risk fence before promotion. The agent records the answer. | The agent cannot make a value or fact decision for the user. |
| Implementation | The verifier is the gate. A human steps in only for an ambiguous requirement or an irreversible rollout. | Tests decide conformance; approval is not a substitute for them. |
| First baseline | Accepts the outcome and approves a promotion or a backfill by echoing the hash; the agent writes the `1.0.0` baseline. | This is where a hypothesis becomes a contract. |
| Mature change | Approves by echoing the hash after tiered approval: owner for patch/minor, consumers for major, security/data for high risk. The agent records the approvals and releases; the user accepts the changed outcome at rollout. | Consumers, contracts, data, and irreversible operations are now involved. |

The point is not "no humans". It is that the human is asked for the things an
agent cannot decide, and only when the cost of being wrong is real. The agent
writes every file; the human's input is a decision, never an edit.

## Quick start

The supported surfaces are **VS Code Copilot** and **GitHub Copilot CLI**. Both
use the custom agents in `.github/agents/` and the skills in `.agents/skills/`:
select `specd` for the full flow, or use `/spike` or `/spec-author` for one step.

### 0. Want a demo first?

Select the `spike` agent and paste:

> Build a URL shortener for a small internal team. Links expire after 30 days.

The agent writes `spikes/<id>.md`, builds one fake path on a `spike/<id>` branch,
and demos at the timebox. Then decide: kill, iterate, or graduate to the bootstrap
lane below.

### 1. Get the seed

```bash
git clone https://github.com/wy900416/specd.git my-poc
cd my-poc
```

Or click **Use this template** on GitHub and clone your copy.

### 2. Open it with an agent

| Surface | What to do |
|---|---|
| VS Code + Copilot | Open the folder, open Copilot Chat, select the `specd` agent, and paste the description. If the picker does not show it, reload the window and confirm `.github/agents/specd.agent.md` exists. |
| Copilot CLI | Start in the folder and describe the product. Custom agents are in `.github/agents/`; `/fleet` is available for implementation. |

### 3. Describe the product

> Build a URL shortener for a small internal team. Links expire after 30 days, and
> I want a simple web page plus an API.

The author writes `specs/system/url-shortener.md`; a separate validator validates
it and reports the requirements, the assumptions, any fenced high-risk fact, and the
validation result. There is no approval step. If validation blocks, read
`## Validation`; the blocking list names the exact fix.

### 4. Implement

Say **implement**. The `architect` agent writes `plans/url-shortener.md` first,
then the implementer and the verifier work in parallel on disjoint files. To stop
after the plan, ask for the `architect` agent before saying implement.

### 5. If the project is mature

Do not edit an approved spec. Select the `change-analyst` agent (or ask `specd`)
with the target and the change:

> Change `specs/service/orders.md`: add idempotent order creation.

Review the impact, compatibility, rollout, rollback, and the approvals needed. You
approve by echoing the hash; the agent releases. A small change goes straight to
the implementer, a multi-track change uses the architect plan and fleet.

Full walkthrough: [`docs/bootstrap.md`](docs/bootstrap.md).

## What is in the seed

```text
AGENTS.md                 cross-tool agent entry point
SPEC.md                   core format and POC lifecycle, normative
mature/SPEC.md            mature-stage rules, normative
.gitattributes            LF normalization for portable spec hashes
.github/                  Copilot instructions, path instructions, and agents
agents/                   role briefs (procedure; rules live in SPEC.md)
.agents/skills/           spec-author, spec-validate, spec-validate-manual, spec-review, spike
checklists/               validate, plan, spike (core)
templates/                system, plan, spike, graph (core)
tools/                    optional shell linter and tests
docs/                     the manual
mature/                   opt-in: SPEC, change, review, adoption, kind templates
specs/                    your specs land here
spikes/                   timeboxed demo logs
plans/                    implementation plans from the architect
changes/                  mature-stage proposals only
```

The `mature/` pack is opt-in; a new build never needs it.

The layout is above; `SPEC.md` §2 has the annotated version.

## The manual

The full index is [`docs/README.md`](docs/README.md). It has reading paths for the
loop, a new project, a mature change, roles, troubleshooting, and decisions.

## Normative references

- [`SPEC.md`](SPEC.md) — the core format and POC lifecycle.
- [`mature/SPEC.md`](mature/SPEC.md) — the mature-stage rules.
- [`AGENTS.md`](AGENTS.md) — the agent entry point and hard rules.
- [`checklists/validate.md`](checklists/validate.md) — the bootstrap validation
  gate.
- [`mature/README.md`](mature/README.md) — the opt-in mature lane.

When they disagree: `SPEC.md` > `mature/SPEC.md` (mature rules) > checklists >
agent briefs > this file and `docs/`. The full order is at the top of `SPEC.md`.

## What this is not

- Not a formal language. Prose is allowed; structure exists to expose gaps.
- Not a build system. The optional linter and CI workflow enforce a mechanical
  subset; authoring still needs neither.
- Not a guarantee. Validation catches what the checklist can name; conformance
  proves the code matches the spec. Neither proves the user accepts the result.
- Not an interview. The user describes once; the agent infers until a
  user-reserved fact or a conflict forces a question.
- Not POC-only. The evolution lane is the long-term mode: approved baselines,
  changes, impact, release, rollout.
- Not a delivery pipeline for a POC. Use the spike lane to learn; use bootstrap to
  establish the baseline; use evolution to change it.
- Not a hand-edited repository. You never edit a spec, plan, or source file; the
  agent does. A hand edit is out of band, and the agent stops to reconcile it.
