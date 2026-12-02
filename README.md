# specd

**Spec-driven development where the agent writes and the user decides.** A spec is
a line-record file (SLF): one record per line, `|`-separated fields, fixed
positions. Records are canonical; Markdown is generated only for audit.

You describe, decide, and accept. The agent writes every spec, plan, change, test,
and line of code; you never edit a file by hand.

New here? Jump to the [quick start](#quick-start) or the
[worked example](examples/url-shortener/README.md).

## Three lanes

| Lane | Question | Flow | When |
|---|---|---|---|
| **Spike** | Would this be useful? | hypothesis -> demo -> feedback -> decide | 90 minutes, before a baseline |
| **Bootstrap** | What exactly to build? | describe -> draft + infer -> validate -> plan -> implement + test | new product or pre-baseline spec |
| **Evolution** | How do we change this safely? | change -> impact -> proposal -> validate/review -> echoed approval -> release -> verify | an approved baseline exists |

Start with a spike when you are unsure. Bootstrap creates the first baseline.
Evolution is opt-in under `mature/` and is the default once the project is mature.

The end-to-end loop: [`docs/workflow.md`](docs/workflow.md).

## How it works

- **Records, not prose.** A spec is `specs/system/<id>.slf`; one line per
  requirement, assumption, decision, goal, or validation record. The schema is in
  `SPEC.md` §3. `python3 tools/specd.py render` writes a Markdown view on demand.
- **Views are traceable.** Every `ctx` card and `render` view starts with the
  canonical hash of its source; the card leads with a short hash and the source
  path is repo-relative. `render --check` says whether a saved view is current;
  `digest` reports record-level changes since a baseline, and `digest --risks`
  lists the assumptions a human should read first.
- **Describe, don't interview.** One paragraph in, one draft out. The first
  useful answers come from a running product, not a questionnaire.
- **One writer.** The agent writes every file; you never edit one by hand. If a
  hand edit appears, the agent stops and reconciles it (SPEC §8). An approval is
  your decision, recorded only after you echo the exact hash (SPEC §7).
- **Infer, but label.** The agent chooses the stack, structure, and defaults, and
  records each guess as an `asm` or `dec` with basis, risk, and revisit.
- **Fence risky facts; ask about irreversible actions.** Security, privacy, data
  ownership/PII, authentication, retention, pricing, legal, and compliance are
  inferred for the POC only with fake data, marked `risk: high`, and confirmed
  before promotion. A breaking contract, one-way migration, real money/PII, or
  deletion needs your confirmation; fake data cannot fence it (SPEC §7).
- **Validate, don't approve.** A separate `spec-validator` applies the checklist
  and writes the `val` record and `hash.validated`; `specd.py check` verifies the
  schema, references, and hash. You approve only when the project is mature.
- **Acceptance is not conformance.** Green tests prove the code matches the spec,
  not that you want it. You accept the goals at the first baseline.
- **Record every gate.** A validated spec carries `val` and `hash.validated`; a
  mature change records proposal validation and review; release binds the new
  baseline with `hash.approved`.
- **Plan before code.** The builder writes `plans/<id>.md`; then it and the
  verifier write disjoint files.

## The checker

[`tools/specd.py`](tools/specd.py) is a Python checker and context tool:

```bash
python3 tools/specd.py check --root .              # schema, refs, plans, changes
python3 tools/specd.py check --root . --allow-empty # explicit empty-seed exception
python3 tools/specd.py hash specs/system/<id>.slf  # canonical hash
python3 tools/specd.py ctx <spec> --req REQ-...    # one requirement + context
python3 tools/specd.py render <spec>               # Markdown for audit
python3 tools/specd.py render --check <view.md>    # is this view current?
python3 tools/specd.py digest --root .             # record-level manifest
python3 tools/specd.py digest --root . --baseline old.digest  # what changed?
python3 tools/specd.py digest --risks --root .     # assumptions to read first
```

Every view starts with a `specd-view` line carrying the canonical hash, so a
card pasted into chat or a screenshot can be checked for staleness. It needs
Python 3.10+ and no packages. The rules it enforces are in
[`tools/README.md`](tools/README.md) and `SPEC.md`.

## Where the human guard is

Most of the flow is agent-run. A human is in the loop at exactly these points:

| Point | What the human does | Why here |
|---|---|---|
| POC spec | Nothing. The agent drafts, validates, and writes the records. | The draft is a cheap hypothesis; speed beats approval. |
| POC exceptions | Resolves an open conflict, answers a `needs-human` fact, or confirms a high-risk fence. The agent records it. | The agent cannot make a value or fact decision for you. |
| Implementation | The verifier is the gate. A human steps in only for an ambiguous requirement or an irreversible rollout. | Tests decide conformance; approval is not a substitute. |
| First baseline | Accepts the outcome and approves a promotion by echoing the hash; the agent writes the `1.0.0` baseline. | A hypothesis becomes a contract here. |
| Mature change | Approves by echoing the hash after tiered approval. The agent records it, releases, and accepts the rollout outcome. | Consumers, contracts, data, and irreversibles are involved. |

The agent writes every file; the human's input is a decision, never an edit.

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

The author writes `specs/system/url-shortener.slf`; a separate validator validates
it and reports the requirements, assumptions, fences, and result. There is no
approval step. If validation blocks, read the `val` findings; the blocking list
names the exact record.

### 3. Implement

Say **implement**. The builder writes `plans/url-shortener.md` first, then it and
the verifier work in parallel on disjoint files. To stop after the plan, ask for
the builder before saying implement.

### 4. If the project is mature

Do not edit an approved spec. Ask the agent for the change:

> Change `specs/system/orders.slf`: add idempotent order creation.

Review the impact, compatibility, rollout, rollback, and approvals. You approve
by echoing the hash; the agent releases.

## What is in the seed

```text
AGENTS.md                 agent entry point and routing
SPEC.md                   record schema and POC lifecycle, normative
mature/SPEC.md            mature-stage rules, normative
.github/                  Copilot instructions, path rules, agents
agents/                   five role briefs
.agents/skills/           spike, spec-author, spec-validate, spec-review
checklists/               validate, plan (with spike)
templates/                spec.slf, plan.md, spike.md
tools/                    specd.py and tests
docs/                     workflow, bootstrap, troubleshooting
mature/                   opt-in: SPEC, change template, change checklist
specs/                    your specs land here (*.slf)
examples/url-shortener/   worked example
```

## The manual

- [`docs/workflow.md`](docs/workflow.md) — the loop, gates, and artifacts.
- [`docs/bootstrap.md`](docs/bootstrap.md) — the new-build walkthrough.
- [`docs/troubleshooting.md`](docs/troubleshooting.md) — common stalls.

## Normative references

- [`SPEC.md`](SPEC.md) — record schema and POC lifecycle.
- [`mature/SPEC.md`](mature/SPEC.md) — mature-stage rules.
- [`AGENTS.md`](AGENTS.md) — agent entry point and hard rules.
- [`checklists/validate.md`](checklists/validate.md) — the bootstrap gate.

When they disagree: `SPEC.md` > `mature/SPEC.md` > checklists > agent briefs >
this file and `docs/`.

## What this is not

- Not a human document. The records are canonical; Markdown is generated for audit.
- Not a build system. The checker enforces the mechanical subset.
- Not a guarantee. Validation catches gaps the checklist can name; conformance
  proves the code matches the spec. Neither proves you accept the result.
- Not an interview. You describe once; the agent infers until a reserved fact or
  a conflict forces a question.
- Not a hand-edited repository. You never edit a spec, plan, or source file; the
  agent does. A hand edit is out of band, and the agent stops to reconcile it.
