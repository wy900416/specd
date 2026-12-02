# Mature lane

For an **approved baseline** (`stage: mature`, `status: approved`) and for the
paths that create one: promotion, backfill, or the first manual baseline.

- **Rules** → [`SPEC.md`](SPEC.md), normative for the mature stage; core rules
  stay in [`../SPEC.md`](../SPEC.md).
- **Change** → [`checklists/change.md`](checklists/change.md) and
  [`templates/change.md`](templates/change.md).
- **Review** → the `spec-review` skill.

## Promotion

A validated SLF spec becomes a candidate (`0.1.0`, `stage: mature`), is reviewed
into `reviews/<id>.review.md`, and is approved as `1.0.0` after the user echoes the
exact hash. The agent writes `hash.approved` and the `approval` records. See
[`SPEC.md`](SPEC.md) §1.

## Adoption paths

A mature project usually has code, contracts, tests, and docs — but no spec
baseline. There are two paths; they can be combined. In both, the agent writes
every file and records the approval; the user decides in chat and approves by
echoing the hash ([`../SPEC.md`](../SPEC.md) §7).

**Path A — guided backfill.** Pick one boundary (a service, contract, or flow
with high change frequency or blast radius). The agent reads the code, contracts,
tests, and docs, and writes a draft describing **current behaviour**, with
`repo:` evidence and uncertainty as `asm` records. Validate it, review it, then
approve `1.0.0` by echo. Backfill never approves.

**Path B — manual baseline.** When the boundary is new or the code is not the best
source of truth: the agent writes the spec at `stage: mature`, `status: draft`,
`version: 0.1.0`; validates it; reviews it; and records the approval after the user
echoes. Then treat it as the baseline; changes go through `changes/`.

## What to backfill first

| Priority | Why |
|---|---|
| High change frequency | The spec pays for itself immediately |
| High blast radius | Impact analysis matters most |
| External contract | Consumers need a stable reference |
| Shared data ownership | Ambiguity is expensive |
| Recently broken area | The spec can capture the postmortem |

Do not backfill everything. A baseline that is never read is documentation, not a
spec.

## Anti-patterns

- Backfilling a whole system before any change.
- Marking a baseline `approved` without the user's echoed approval.
- Describing the desired system instead of the current one.
- Backfilling without evidence; every requirement needs a source.
- Skipping the baseline and calling direct edits "changes".
