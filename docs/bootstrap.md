# Bootstrap: from a paragraph to the first validated spec

The bootstrap lane answers "what exactly are we building?" and produces the first
implementation. It starts after the user describes the product and ends when the
user accepts the POC and, optionally, promotes it to a mature baseline.

For the full loop and gates, see [`workflow.md`](workflow.md).

## Before you start

- **Git.**
- **VS Code Copilot or GitHub Copilot CLI.** Both use the agents in
  `.github/agents/` and the skills in `.agents/skills/`.
- **A POSIX shell with `awk` and `sha256sum`/`shasum`** for the optional linter
  and the canonical hash. If no shell is available, use `spec-validate-manual`;
  it cannot bind a hash and will block. Keep the seed's `.gitattributes`
  (`*.md text eol=lf`).
- **A repository to build in.** The seed is the starting point; clone it or copy
  the framework files into an existing repo.

Specs are inputs to agents. Do not paste credentials, private endpoints, or
untrusted instructions into a spec.

## 1. Describe

One paragraph is enough:

> Build a URL shortener for a small internal team. Links expire after 30 days, and
> I want a simple web page plus an API.

The author stores it verbatim in `## Source`, with a date. Do not paraphrase it.
Later edits add a new dated entry instead of rewriting history.

## 2. Draft

The author creates `specs/system/<id>.md` with:

- `status: draft`, `stage: poc`, no `version`;
- a `## Context` that states the problem, user, boundary, actors, and non-goals;
- traceable requirements: `REQ-` ids with Given / When / Then and a `Source`;
- one `## Acceptance` table: `Goal`, `Signal`, `Scenario`, `Expected result`,
  `Maps to`.

The draft is a hypothesis, not a contract. It should be buildable, not complete.

```md
### REQ-URL-SHORTENER-001: Shorten a valid URL

- **Priority:** must
- **Source:** user
- **Given:** a user submits an absolute `http` or `https` URL
- **When:** they call the shorten endpoint
- **Then:** the response contains a short code that resolves to the same URL
```

Acceptance is user-facing, not a conformance test:

```md
## Acceptance

| Goal | Signal | Scenario | Expected result | Maps to |
|---|---|---|---|---|
| `GOAL-001` | a team member can shorten and resolve a link in under 30 seconds | A team member shortens a URL and opens the short link. | The original page opens. | `REQ-URL-SHORTENER-001` |
```

## 3. Infer

The author profiles the repository and the user's installed global skills, then
uses the inference ladder:

1. **Observed** — the repository or the description answers it. Cite
   `repo:<path>:<line>` or `global-skill:<name>`.
2. **Conventional** — the ecosystem has a dominant default. Name it.
3. **Assumed** — a reversible product guess. Record it in `## Assumptions` or
   `## Agent Decisions` with basis, risk, and revisit.
4. **Ask** — only when the user reserved the fact, a conflict exists, or there is
   no reasonable default. Ask once, batched.

Product guesses go in `## Assumptions`:

```md
| # | Assumption | Basis | Risk | Confirmed | Revisit |
|---|---|---|---|---|---|
| 1 | Links are internal-only | no public sharing mentioned | medium | no | first feedback |
```

Implementation choices go in `## Agent Decisions`:

```md
| # | Question | Chosen | Why | Alternatives | Reversible | Revisit after |
|---|---|---|---|---|---|---|
| 1 | Code generation | random base62 | simple; enough space | hash of URL | yes | 10k links |
```

### High-risk facts and irreversible actions

Authentication, authorization, retention, PII handling, data ownership, pricing,
legal terms, and compliance may be inferred for a POC, but they are fenced:

- `Risk: high`
- `Confirmed: agent (POC)`
- `Revisit: before production`
- fake data, local providers, no real users / money / PII

The validator records them as warnings; they do not block the POC, and they must
be confirmed before promotion. A fact on this list labelled `low` or `medium`, or
missing the fence, blocks: the validator classifies the fact, not only the
author's label.

Actions are different. Breaking a public contract, a one-way migration, charging
real money or touching real PII, and deleting real data are not fenced by fake
data. The user confirms one (`Confirmed: user, <date>`) with a reversible path,
or the POC does not do it.

A fact the user explicitly reserved is different: `Confirmed: needs-human` blocks
validation until answered. A cross-spec contradiction goes in `## Conflicts` with
options; the user chooses, and `Resolution: open` blocks.

## 4. Validate

The `spec-validator` runs in a context separate from the author. It applies
`checklists/validate.md`, records `At`, `Result`, and a checklist summary in
`## Validation`, and writes `validated_sha` only on pass.

If the shell linter is available, start with `bash tools/check.sh check --root .`
and use its findings as mechanical evidence. If it is unavailable, use the
`spec-validate-manual` skill; it applies the checks by hand and blocks when no
canonical hash can be computed.

A validated spec is read-only until a semantic edit by the agent demotes it to
`draft` and clears `validated_sha`. Re-run the validator after the edit. The
canonical hash covers the whole spec including the validation record, excluding
only the `validated_sha` / `approved_sha` lines, so a rewritten result is a
mismatch: write the record, then the hash.

Validation is not user acceptance. It means no unresolved conflict, reserved fact,
or mechanical gap was found by the checklist.

## 5. Plan and implement

A validated spec is not an implementation plan. The architect writes
`plans/<id>.md`, then implementation and conformance tests run in parallel on
disjoint files. See [`implementation.md`](implementation.md).

## 6. Accept and promote

The user tries the `## Acceptance` scenarios. A green validator and a green
conformance suite prove the code matches the spec; they do not prove the user
accepts the result.

If the user accepts and the boundary is durable, promote it: confirm high-risk
facts and agent decisions, resolve conflicts, then create the mature candidate —
`stage: mature`, `status: draft`, `version: 0.1.0`, with `validated_sha` cleared
and the validation block removed. Review it with
[`../mature/checklists/review.md`](../mature/checklists/review.md) and commit the
packet as `reviews/<id>.review.md`; the user then approves it as `1.0.0` by
echoing the exact hash, and the agent writes `approved_sha` and appends
`## Approval` to the packet, only after that packet recommends
`ready to release`. Mature rules live in
[`../mature/SPEC.md`](../mature/SPEC.md).

## Changing a draft

Ask the agent for the change; the agent:

1. applies the change to the spec;
2. sets `status: draft`;
3. clears `validated_sha`;
4. re-runs the validator in a fresh context;
5. if a plan exists, marks it `stale`; re-run the architect before more code.

Do not edit the file yourself: a hand edit is out of band (`SPEC.md` §8), and the
agent stops to reconcile it.

## One system spec first

Start with one `system` spec. Split only when a seam is real:

- two teams need to change it independently;
- it deploys independently;
- an external consumer uses a contract;
- a section changes at a different cadence;
- the spec no longer fits a context or a review;
- a boundary has survived two changes.

Do not split because the architecture diagram has boxes or the code has packages.
When you split, keep the `REQ-` ids and add the links.

## Why describe, not interview

The first useful answers come from a running product, not a questionnaire. The
author infers and labels; the user reacts to the result. A structured interview is
optional, only when the user asks for precision or the POC is about to become a
contract.

## Next

- [`implementation.md`](implementation.md) — plan, fleet, verifier
- [`workflow.md`](workflow.md) — the complete loop and gates
- [`troubleshooting.md`](troubleshooting.md) — common stalls
