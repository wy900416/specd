# Bootstrap: the first build

The new-project lane. One paragraph in, a validated spec, a plan, code, and tests
out. The user is asked only for reserved facts, conflicts, and acceptance.

## 1. Describe

Say what you want, in a paragraph. The author writes it verbatim into a `src`
record, dated. You do not write the spec.

## 2. Draft and infer

The author reads the repository, your global skills, and conventions, then writes
`specs/system/<id>.slf`:

- `spec` — id, `kind: system`, `stage: poc`, `status: draft`, no version.
- `src` — your description, verbatim, dated.
- `ctx` — the problem, the user, the boundary, and non-goals.
- `goal` — one record per outcome you will actually try; `maps` points at `req`.
- `req` — one record per requirement with `p`, `s`, `g`, `w`, `th`.
- `asm` — every product guess with basis, risk, and revisit.
- `dec` — every implementation choice with why, alternatives, and reversibility.
- `conf` — one record per contradiction with an existing spec.

The agent infers aggressively and labels each guess. It asks one batched question
only for a thin description, a reserved fact, or a conflict. High-risk facts are
fenced; irreversible actions need your confirmation (`SPEC.md` §7).

## 3. Validate

The `spec-validator` runs in a separate context. It checks the records against
[`../checklists/validate.md`](../checklists/validate.md), adds one `val` record,
sets `status: validated`, and writes `hash.validated`.

```bash
python3 tools/specd.py check --root .
```

`check` is mechanical evidence, not the verdict. Without Python, apply the
checklist by hand and write a blocked record rather than claiming a hash.

A validated spec is read-only until the agent's semantic edit demotes it to
`draft` (remove `val` and `hash.validated`); re-run the validator after the edit.

## 4. Plan

The builder writes `plans/<id>.md`: decision, architecture, file map (one owner
per file), work tracks with dependencies and "done when", and a test strategy
mapping every in-scope `req` to a test file. The plan records `spec_sha`; it is
`draft`, `ready`, `done`, or `stale`. Code starts only when it is `ready` and the
hash matches.

## 5. Implement and verify

The builder runs the setup track first, then parallel tracks on disjoint files.
The verifier writes conformance tests from the spec and runs them after the code
lands. Tests prove the code matches the spec; they do not prove you accept it.

## 6. Accept and promote

Try the `goal` scenarios. If you accept and the boundary is durable:

1. The agent confirms high-risk facts and decisions, resolves conflicts, and
   creates the candidate: `stage: mature`, `status: draft`, `version: 0.1.0`,
   `val` and `hash.validated` removed.
2. The validator reviews the candidate against
   [`../mature/checklists/change.md`](../mature/checklists/change.md) §5 and
   commits the packet as `reviews/<id>.review.md`.
3. You approve by echoing the exact hash the agent prints
   (`approve <id>@1.0.0 sha256:<12hex>`); the agent writes `hash.approved`, sets
   `status: approved`, `version: 1.0.0`, and appends `## Approval` to the packet.

From then on, changes go through a `CHG`; the approved spec is read-only.

## Changing a draft

Ask the agent; it:

1. applies the change to the records;
2. sets `status: draft`;
3. removes `val` and `hash.validated`;
4. re-runs the validator in a fresh context;
5. marks an existing plan `stale`, then re-plans before more code.

Do not edit the file yourself: a hand edit is out of band (`SPEC.md` §8), and the
agent stops to reconcile it.

## One system spec first

Start with one `system` spec. Split only when a seam is real: two teams change it
independently, it deploys independently, an external consumer uses a contract, or
a section changes at a different cadence. A split is a mature-lane change; it
creates additional `system` specs.

## The worked example

[`../examples/url-shortener/`](../examples/url-shortener/README.md) has a
validated SLF spec, its `val`/`hash` records, and a plan bound to the hash. It
also shows the checker catching an out-of-band mutation.
