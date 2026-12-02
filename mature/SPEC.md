# Mature spec rules

Normative for `stage: mature`: approved baselines, changes, releases, and mature
versioning. [`../SPEC.md`](../SPEC.md) remains normative for the core format. If
they disagree, `SPEC.md` wins for core rules and this file wins for mature rules.

## 1. Approved baseline

A mature spec is an **approved baseline** (`specs/system/<id>.slf`). Other specs
and teams depend on it. Changes are proposals, not edits. An approved spec carries
no `val` record; it has `status: approved`, `version: 1.0.0+`, one or more
`approval` records, and `hash.approved`.

Promote when any of these is true: another team depends on it, it deploys
independently, an external consumer uses its contract, it will handle real money
or PII, a reversal would be expensive, or the interface survived two changes.

Promotion steps:

1. Confirm every high-risk assumption and agent decision with the user.
2. Resolve conflicts and `needs-human` assumptions.
3. Create the candidate: set the `spec` record to `stage: mature`,
   `status: draft`, `version: 0.1.0`; remove `val` and `hash.validated`.
4. Add the links the boundary needs.
5. Review the candidate and commit the packet as `reviews/<id>.review.md`. A review
   that exists only in chat or `.context/` is not durable.
6. On the user's echoed approval, only when the packet recommends
   `ready to release`: the agent sets `status: approved`, `version: 1.0.0`, adds
   one `approval` record per approver with its `echo`, computes `hash.approved`,
   and appends `## Approval` (name, date, echoed hash) to
   `reviews/<id>.review.md` (`SPEC.md` §7, §8).
7. Keep the `id` and `req` ids stable.

From that point the baseline is read-only: a change is a `CHG`, never an edit.
`version` is semver and only a release changes it; references use
`id@version#REQ-ID`.

## 2. Change record

A `change` record lives in `changes/` and is **not a spec**. It is a Markdown
envelope with front-matter for the metadata and an SLF proposal block. It is
exempt from the spec `kind` enum and from spec validation; the checklist applies
to its proposal.

A `CHG` has `id`, `kind: change`, `title`, `target`, `base_version`, `base_sha`,
`bump`, `risk`, `compatibility`, `result_status`, `status`, `owner`, `consumers`,
`approvals`, `notified`, `proposal_sha`, `released_as`, `released_at`,
`released_by`, and `release_commit`.

- `id` is `CHG-<YYYYMMDD>-<8hex>-<target>`: UTC date, eight random hex characters,
  and the target id. Allocate from local randomness, never by scanning or
  incrementing, so parallel authors cannot collide.
- `base_sha` is the target's `hash.approved` at proposal time.
- `proposal_sha` is the canonical SLF hash of the proposal block.
- `result_status` is `approved` (default) or `deprecated`.
- `status` is `proposed` or `released`.
- `approvals` is an array of `{role, name, date, scope, echo}` entries; the agent
  writes each entry only after the user echoes the exact hash (`SPEC.md` §7).
  `echo` is `sha256:<12hex>`, a prefix of the `hash.approved` it authorised.
- `notified` is an array of `{consumer, name, date, channel}` entries for a
  `minor` release, one per affected consumer. The user notifies; the agent records
  the report. A notification is not an approval and carries no echo.
- Keep one active proposed CHG per `target` and `base_version`.

The proposal block is the **full SLF record set** of the target after the change:
`schema` first, then every record, with the intended edits applied. Keep `req` ids
stable; keep the schema line. There are no Markdown overrides; the `spec` record is
part of the proposal.

## 3. Change loop

1. **Request.** The CHG names the target, `base_version`, `base_sha`, bump, risk,
   motivation, consumers, and proposed compatibility.
2. **Impact.** Name every consumer, contract, test, doc, data change, and ops step
   with a path or spec id.
3. **Proposal.** Put the full SLF record set between the markers and apply only the
   intended change. Keep `req` ids stable.
4. **Validate and review.** The validator checks the proposal against the mature
   checklist and records `## Proposal validation` in the CHG. In a fresh context,
   it records `## Review` with a recommendation.
5. **Release.** The agent verifies `base_sha` and `proposal_sha`, applies the
   records, bumps the version, adds approvals, writes `hash.approved`, and archives
   the change — only after the user's echoed approval (`SPEC.md` §7).
6. **Implement.** A single-track change goes straight to the builder; a
   multi-track change uses a plan and a fleet.
7. **Verify.** Regression, conformance for changed `req` ids, and contract
   compatibility for every consumer.
8. **Rollout.** Flag, canary, migration, deprecation window, and a tested rollback.

`proposal_sha` is the canonical SLF hash of the lines between
`<!-- BEGIN PROPOSED BODY -->` and `<!-- END PROPOSED BODY -->`:

```bash
# extract the block, then:
python3 tools/specd.py hash proposal.slf
```

A change whose `proposal_sha` does not match is not reviewable.

## 4. Approval tiers

| Bump | Risk | Required approval |
|---|---|---|
| `patch` | low | owner |
| `minor` | low / medium | owner; affected consumers in `notified` |
| `major` | any | owner + affected consumers; migration and rollback required |
| any | high (security, privacy, data ownership, payments) | owner + security/data owner |

Agents prepare the request, impact, proposal, and checklist. They never approve on
their own: a human approves by echoing the exact hash, and the agent records each
`approvals` entry with its `echo` (`SPEC.md` §7). When a tier has several
approvers, each echoes the same frozen hash. The agent releases only after every
required approval is recorded. An approval without an echo is invalid, and an
agent never approves its own change.

A `minor` is ready only when `notified` has one entry per affected consumer. A
`major` still needs consumer sign-off in `approvals`; a notification does not
substitute for it. A change is ready to release only with `## Proposal validation`
`pass` and a `## Review` recommending `ready to release`.

## 5. Release

The agent releases only after every required approval is recorded with its echo
and the target hash is still the one the user approved.

1. Verify `base_version` equals the target's `spec.version`, and `base_sha`
   equals the target's `hash.approved`.
2. Verify `proposal_sha` matches the proposal block.
3. Replace the target records with the proposal records.
4. Set the new `version` from `bump` in the `spec` record.
5. Set `status: approved` (or `deprecated`), add the `approval` records with their
   echoes, and remove `val` and `hash.validated`.
6. Compute and write `hash.approved` from the resulting records (`SPEC.md` §8).
7. Move the change to `changes/archive/` with `status: released`, `released_as`,
   `released_at`, `released_by`, and `release_commit`; keep the reviews,
   approvals, and notifications.
8. Regenerate `specs/index.jsonl` when it exists.

## 6. Versioning

Semver `MAJOR.MINOR.PATCH`:

| Bump | When |
|---|---|
| `patch` | editorial or clarification that does not change behaviour |
| `minor` | additive behaviour or contract field |
| `major` | breaking contract or behaviour change |

Only a release changes `version`, and every release bumps it: there is no no-op
release, because `id@version` must name exactly one baseline. An editorial change
is a `patch`. References use `id@version#REQ-ID`, for example
`orders@1.2.0#REQ-ORDERS-001`.

## 7. Retirement, split, and adoption

Retiring an approved spec is a change: a `CHG` with `result_status: deprecated`,
a `superseded-by` link, consumer migration, and the normal approval tier. A split
is a sequence: create and approve the new spec(s), then one `CHG` on the old
target sets `result_status: deprecated` and the outgoing links. There is no
multi-target CHG.

A mature project usually starts without specs. Backfill one boundary from code,
contracts, and tests into a draft baseline, then use this mode. A backfilled
baseline is a draft; backfill never approves it. The user approves the `1.0.0`
baseline by echoing the exact hash; the agent records it and writes the baseline.
See [`README.md`](README.md) for the adoption paths.
