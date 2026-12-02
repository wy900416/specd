# Evolution guide: changing a mature project

> Guide, not normative. Mature rules are in [`../SPEC.md`](../SPEC.md); core rules
> are in [`../../SPEC.md`](../../SPEC.md).

POC is the **bootstrap** phase. The long-term mode is **evolution**: a project has
an approved baseline, consumers depend on it, and every change is a proposal with
impact, compatibility, and a release.

## Bootstrap vs evolution

| | Bootstrap | Evolution |
|---|---|---|
| Stage | `stage: poc` | `stage: mature` |
| Status | `draft`, `validated` | `approved`, `deprecated` |
| Version | no version field | semver; only a release changes it |
| Gate | agent validation | agent validation + tiered human approval |
| Edit | edit the draft, re-validate | change request + proposal + release |
| Reference | `id#REQ-ID` | `id@version#REQ-ID` |
| Code | build from the validated spec | change from the approved baseline |

## The loop

```text
CHG-...          target, base_version, bump, risk, motivation
  → impact       consumers, contracts, tests, docs, data, ops
  → proposal     full target body + spec overrides, between markers
  → review       proposal validation + spec-reviewer + tiered approvals
  → release      apply, bump version, approve, archive
  → implement    single track, or plan + fleet
  → verify       regression + conformance + contract compatibility
  → rollout      flag / canary / migration / rollback
```

## Baseline

An approved spec is read-only: a change is a `CHG`, never an edit. Promotion rules,
including `approved_sha` and the `1.0.0` baseline, are in [`../SPEC.md`](../SPEC.md)
§1. The agent writes every file and records every decision; the user decides in
chat and approves by echoing the exact hash ([`../../SPEC.md`](../../SPEC.md) §7).

## Change record

A change is `changes/CHG-<YYYYMMDD>-<8hex>-<target>.md`. Take the date in UTC and
eight random hex characters (`openssl rand -hex 4`, or `uuidgen | cut -c1-8`);
the suffix is allocated, not counted, so parallel analysts cannot collide. Keep
one active proposed CHG per `target` and `base_version`. The fields and body rules
are in [`../SPEC.md`](../SPEC.md) §2; the minimum useful front matter is:

```yaml
id: CHG-20261126-a1b2c3d4-orders
kind: change
title: "Add idempotent order creation"
target: orders
base_version: 1.4.2
base_sha: "<target approved_sha>"
bump: minor
risk: medium
compatibility: additive
result_status: approved
status: proposed
owner: "orders-team"
consumers: [checkout, admin]
approvals: []
notified: []
proposal_sha: "<hash of the proposed body>"
spec: {}
```

## Impact

An impact section without a path or spec id is a guess, not an analysis. Name:

- **Consumers:** specs that `consumes`, `depends-on`, `exposes`, or `relates-to`
  the target, and the owning team.
- **Contracts:** additive or breaking, unknown-field policy, version skew,
  deprecation window.
- **Tests:** conformance, contract, and regression tests; which `REQ-` ids need
  new coverage.
- **Docs:** API docs, runbooks, onboarding, examples that name the old behaviour.
- **Data:** schema changes, migrations, backfill, retention.
- **Ops:** flag, canary, monitoring, rollback, on-call.

## Proposal

The proposal is a **full replacement body** of the target, not a diff. Keep
`REQ-` ids stable, remove the old validation block, and put the body between
`<!-- BEGIN PROPOSED BODY -->` and `<!-- END PROPOSED BODY -->`. `spec` holds
front-matter overrides; leave it `{}` when only the body changes.

`base_sha` is the target's `approved_sha` at proposal time. `proposal_sha` binds
the proposed body; the command is in [`../SPEC.md`](../SPEC.md) §3. A change whose
`proposal_sha` does not match the body is not reviewable.

## Review and approval

The validator applies `../checklists/validate-proposal.md` to the effective spec
(target front-matter + `spec` overrides + proposed body) and writes
`## Proposal validation` in the CHG. The `spec-reviewer` writes `## Review`.
Neither sets `status: validated` on the target. A promotion has no CHG: the same
reviewer commits the packet as `reviews/<id>.review.md` before the user's echoed
approval in [`../SPEC.md`](../SPEC.md) §1. After the echo, the agent appends
`## Approval` (name, date, echo) to that packet; the echo lives there, because
the promotion has no `approvals` array.

The approval tier is in [`../SPEC.md`](../SPEC.md) §4:

| Bump | Risk | Required approval |
|---|---|---|
| `patch` | low | owner |
| `minor` | low / medium | owner; affected consumers in `notified` |
| `major` | any | owner + affected consumers; migration and rollback required |
| any | high | owner + security/data owner |

Agents prepare; the user approves by echoing the exact hash, and the agent records
each entry and releases. Approvals live in the front-matter `approvals` array, one
`{role, name, date, scope, echo}` entry each. An approval without the user's echo
is invalid, and an agent never approves its own change. Notifications for a
`minor` live in `notified`, one `{consumer, name, date, channel}` entry per
affected consumer; the user notifies, the agent records the report, and it is not
an approval.

## Release

The agent releases only after `## Proposal validation` is `pass`, `## Review`
recommends `ready to release`, every required approval carries its echo, and the
current hash still matches the echoed one. The release steps, including
`approved_sha` and the archive, are in [`../SPEC.md`](../SPEC.md) §5.

## Implementation and verification

| Change size | Path |
|---|---|
| One file / one track | implementer + regression tests |
| Several disjoint tracks | architect plan + fleet + conformance tests |
| Data or contract migration | migration plan + rollout + rollback |

Verify the existing regression suite, conformance for changed and new `REQ-` ids,
acceptance criteria, and contract compatibility for every consumer. Exercise the
rollout flag and rollback when the change is stateful. The user accepts the
outcome at rollout.

## Retirement and split

Deprecation and split are changes, not deletions. The rules are in
[`../SPEC.md`](../SPEC.md) §7. A split is a sequence: create and approve the new
spec(s), then one `CHG` on the old target sets `result_status: deprecated` and the
outgoing links.

## Anti-patterns

- An agent approving or releasing without the user's echoed hash.
- A hand-edited target or a hash "fixed" to match an edit.
- Editing an approved spec directly.
- A `major` bump with no consumer sign-off or migration.
- Bumping `version` on every edit instead of on release.
- An impact section that lists only the target file.
- A proposal that includes unrelated edits.
- Running a fleet on a one-file change.
