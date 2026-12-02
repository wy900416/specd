# specd

**Spec-driven development where the agent writes and the user decides.** Describe
the product; the agent drafts a spec, validates it, plans, and builds. A hand edit
by a human is not a supported path.

Specs are plain Markdown. Authoring needs no runtime, build step, or parser; an
optional shell linter enforces a mechanical subset. The seed works with VS Code
Copilot and GitHub Copilot CLI.

You describe, decide, and accept. The agent writes every spec, plan, change, test,
and line of code; you never edit a file by hand.

New here? Jump to the [quick start](#quick-start) or the
[worked example](examples/url-shortener/README.md), which shows a validated spec
and the checker passing and blocking.

## Three lanes

| Lane | Question | Flow | When |
|---|---|---|---|
| **Spike** | Would this be useful? | hypothesis -> demo -> feedback -> decide | 90 minutes, before a baseline |
| **Bootstrap** | What exactly to build? | describe -> draft + infer -> validate -> plan -> implement + test | new product or pre-baseline spec |
| **Evolution** | How do we change this safely? | change -> impact -> proposal -> validate/review -> echoed approval -> release -> verify | an approved baseline exists |

Start with a spike when you are unsure. Bootstrap creates the first baseline.
Evolution is opt-in under `mature/` and is the default once the project is mature.

The end-to-end loop, including gates and artifacts: [`docs/workflow.md`](docs/workflow.md).

## How it works

- **Describe, don't interview.** One paragraph in, one draft spec out. The first
  useful answers come from a running product, not a questionnaire.
- **One writer.** The agent writes every file; you never edit one by hand. If a
  hand edit appears, the agent stops and reconciles it (SPEC §8). An approval is
  your decision, and the agent records it only after you echo the exact hash
  (SPEC §7).
- **Infer, but label.** The agent chooses the stack, structure, and defaults, and
  records each guess with a basis, a risk, and a revisit trigger.
- **Fence risky facts; ask about irreversible actions.** Security, privacy, data
  ownership/PII, authentication, retention, pricing, legal, and compliance are
  inferred for the POC only with fake data, marked `Risk: high`, and confirmed
  before promotion. A breaking contract, one-way migration, real money/PII, or
  deletion needs your confirmation; fake data cannot fence it (SPEC §7).
- **Validate, don't approve.** A separate `spec-validator` applies the checklist;
  the optional shell linter verifies the content hash. You approve only when the
  project is mature, by echoing the hash.
- **Acceptance is not conformance.** Green tests prove the code matches the spec,
  not that you want it. You accept `## Acceptance` at the first baseline.
- **Record every gate.** Validation lives in a marker-delimited block; a mature
  change records `## Proposal validation` and `## Review`; a promotion commits
  `reviews/<id>.review.md`; release binds the new baseline with `approved_sha`.
- **Plan before code.** The builder writes `plans/<id>.md`; then it and the
  verifier write disjoint files.

## Optional shell linter

[`tools/check.sh`](tools/check.sh) is a small Bash linter for the mechanical
subset: front-matter, sections, `REQ-` ids, hashes, links, plans, changes, and
validation records. It is optional; the Markdown workflow works without it. It
needs Bash, `awk`, and `sha256sum` or `shasum`; see [`tools/README.md`](tools/README.md).

Without a shell, apply the checklist by hand and write a blocked record rather
than claiming a hash-bound pass.

## Where the human guard is

Most of the flow is agent-run. A human is in the loop at exactly these points:

| Point | What the human does | Why here |
|---|---|---|
| POC spec | Nothing. The agent drafts, validates, and writes the file. | The draft is a cheap hypothesis; speed beats approval. |
| POC exceptions | Resolves an open conflict, answers a `needs-human` fact, or confirms a high-risk fence. The agent records it. | The agent cannot make a value or fact decision for you. |
| Implementation | The verifier is the gate. A human steps in only for an ambiguous requirement or an irreversible rollout. | Tests decide conformance; approval is not a substitute. |
| First baseline | Accepts the outcome and approves a promotion by echoing the hash; the agent writes the `1.0.0` baseline. | A hypothesis becomes a contract here. |
| Mature change | Approves by echoing the hash after tiered approval. The agent records it, releases, and accepts the rollout outcome. | Consumers, contracts, data, and irreversibles are involved. |

The point is not "no humans". The agent writes every file; the human's input is a
decision, never an edit.

## Quick start

The supported surfaces are **VS Code Copilot** and **GitHub Copilot CLI**. Both
use the agents in `.github/agents/` and the skills in `.agents/skills/`; select
`specd` for the full flow, or `/spike` or `/spec-author` for one step.

### 0. Want a demo first?

Select the `spike` agent and paste:

> Build a URL shortener for a small internal team. Links expire after 30 days.

The agent writes `spikes/<id>.md`, builds one fake path on a `spike/<id>` branch,
and demos at the timebox. Then decide: kill, iterate, or graduate.

### 1. Get the seed

```bash
git clone https://github.com/wy900416/specd.git my-poc
cd my-poc
```

### 2. Describe the product

> Build a URL shortener for a small internal team. Links expire after 30 days, and
> I want a simple web page plus an API.

The author writes `specs/system/url-shortener.md`; a separate validator validates
it and reports the requirements, assumptions, fenced high-risk facts, and the
result. There is no approval step. If validation blocks, read `## Validation`; the
blocking list names the exact fix.

### 3. Implement

Say **implement**. The builder writes `plans/url-shortener.md` first, then it and
the verifier work in parallel on disjoint files. To stop after the plan, ask for
the builder before saying implement.

### 4. If the project is mature

Do not edit an approved spec. Ask the agent for the change:

> Change `specs/system/orders.md`: add idempotent order creation.

Review the impact, compatibility, rollout, rollback, and approvals. You approve
by echoing the hash; the agent releases.

## What is in the seed

```text
AGENTS.md                 agent entry point and routing
SPEC.md                   core format and POC lifecycle, normative
mature/SPEC.md            mature-stage rules, normative
.github/                  Copilot instructions, path rules, agents
agents/                   five role briefs
.agents/skills/           spike, spec-author, spec-validate, spec-review
checklists/               validate, plan (with spike)
templates/                system, plan, spike
tools/                    optional shell linter and tests
docs/                     workflow, bootstrap, troubleshooting
mature/                   opt-in: SPEC, change template, change checklist
specs/                    your specs land here
examples/url-shortener/   worked example
```

## The manual

- [`docs/workflow.md`](docs/workflow.md) — the loop, gates, and artifacts.
- [`docs/bootstrap.md`](docs/bootstrap.md) — the new-build walkthrough.
- [`docs/troubleshooting.md`](docs/troubleshooting.md) — common stalls.

## Normative references

- [`SPEC.md`](SPEC.md) — core format and POC lifecycle.
- [`mature/SPEC.md`](mature/SPEC.md) — mature-stage rules.
- [`AGENTS.md`](AGENTS.md) — agent entry point and hard rules.
- [`checklists/validate.md`](checklists/validate.md) — the bootstrap gate.

When they disagree: `SPEC.md` > `mature/SPEC.md` > checklists > agent briefs >
this file and `docs/`.

## What this is not

- Not a formal language. Prose is allowed; structure exists to expose gaps.
- Not a build system. The optional linter enforces a mechanical subset.
- Not a guarantee. Validation catches gaps the checklist can name; conformance
  proves the code matches the spec. Neither proves you accept the result.
- Not an interview. You describe once; the agent infers until a reserved fact or
  a conflict forces a question.
- Not a hand-edited repository. You never edit a spec, plan, or source file; the
  agent does. A hand edit is out of band, and the agent stops to reconcile it.
