# Mature spec rules

Normative for `stage: mature`: approved baselines, changes, releases, and mature
versioning. [`SPEC.md`](../SPEC.md) remains normative for the core format: front
matter, body sections, requirements, provenance, validation, and security. If they
disagree, `SPEC.md` wins for core rules and this file wins for mature-specific
rules; the full precedence order is at the top of `SPEC.md`.

## 1. Approved baseline

A mature spec is an **approved baseline**. Other specs, teams, and consumers depend
on it. Changes are proposals, not edits. An approved spec carries no validation
block.

Promote a spec when any of these is true: another team depends on it, it deploys
independently, an external consumer uses its contract, it handles real money or
PII, a reversal would be expensive, or the interface has survived two changes.

Promotion steps:

1. Confirm every high-risk assumption and every agent decision with the user.
2. Resolve conflicts and `needs-human` assumptions.
3. Create the candidate: set `stage: mature`, `status: draft`, `version: 0.1.0`;
   clear `validated_sha`, and remove the validation block. A mature draft is a
   `0.x` candidate; `1.0.0` is only ever an approved baseline.
4. Add the links the kind requires.
5. Review the candidate with `checklists/review.md` and commit the packet as
   `reviews/<id>.review.md`. A review that exists only in chat or `.context/` is
   not durable. The POC validation no longer applies once the file is mature.
6. On the user's echoed approval, only when that packet recommends
   `ready to release`: the agent sets `status: approved`, `approved_by`,
   `approved_at`, and `version: 1.0.0`; computes and writes `approved_sha`; and
   appends `## Approval` (name, date, echoed hash) to
   `reviews/<id>.review.md` (`SPEC.md` §7, §8). `approved_by` is that name. The
   echo is the approval; the user does not edit the file.
7. Keep the `id` and `REQ-` ids stable.

From that point:

- the approved spec is read-only for everyone: a change is a `CHG`, never an edit;
- `version` is semver and only a release changes it;
- references use `id@version#REQ-ID`;
- a change is a `CHG` in `changes/` with `base_version`, `bump`, `risk`,
  `compatibility`, impact, rollout, rollback, and approvals;
- release is a user decision executed by the agent after the echo.

## 2. Change record

A `change` record lives in `changes/` and is **not a spec**. It is exempt from the
`kind` enum and from spec validation; `mature/checklists/validate-proposal.md`
applies to its proposed body.

A `CHG` has `id`, `kind: change`, `title`, `target`, `base_version`, `base_sha`,
`bump`, `risk`, `compatibility`, `result_status`, `status`, `owner`, `consumers`,
`approvals`, `notified`, `proposal_sha`, `spec`, `released_as`, `released_at`,
`released_by`, and `release_commit`.

- `id` is `CHG-<YYYYMMDD>-<8hex>-<target>`: the UTC date, eight random hex
  characters, and the target id. Allocate the suffix when the record is created
  from a local source of randomness, never by scanning `changes/` or incrementing
  a counter, so parallel analysts cannot pick the same id.
- `base_sha` is the target's `approved_sha` at proposal time.
- `proposal_sha` binds the proposed body.
- `result_status` is `approved` (default) or `deprecated`.
- `status` is `proposed` or `released`.
- `approvals` is an array of `{role, name, date, scope, echo}` entries; the agent
  writes each entry only after the user echoes the exact hash (`SPEC.md` §7).
  `echo` is `sha256:<12hex>`, a prefix of the `approved_sha` it authorised.
- `notified` is an array of `{consumer, name, date, channel}` entries for a
  `minor` release, one per affected consumer. It records who was told, when, and
  where; the user notifies, and the agent records the report. A notification is not
  an approval and carries no echo.
- `spec` holds front-matter overrides (title, summary, owner, links, `applies_to`,
  `pinned`); leave it `{}` when only the body changes.
- Keep one active proposed CHG per `target` and `base_version`.

## 3. Change loop

1. **Request.** A `CHG` names the target, `base_version`, `base_sha`, bump, risk,
   motivation, consumers, `proposal_sha`, and proposed compatibility.
2. **Impact.** Name every consumer, contract, test, doc, data change, and ops step
   with a path or spec id.
3. **Proposal.** Copy the full target body between the markers and apply only the
   intended change. Keep `REQ-` ids stable. Remove the validation block; an
   approved baseline does not carry a current bootstrap validation.
4. **Review.** The validator applies `mature/checklists/validate-proposal.md` to the
   effective spec (target front-matter + `spec` overrides + proposed body) and
   records `## Proposal validation` in the CHG. The `spec-reviewer` records
   `## Review`. Then the tiered approval below applies.
5. **Release.** The agent verifies `base_sha` and `proposal_sha`, applies the body,
   bumps the version, sets `approved_sha`, and archives the change — only after the
   user's echoed approval (`SPEC.md` §7).
6. **Implement.** A single-track change goes straight to the implementer; a
   multi-track change uses an architect plan and the fleet.
7. **Verify.** Regression, conformance for changed `REQ-` ids, and contract
   compatibility for every consumer.
8. **Rollout.** Flag, canary, migration, deprecation window, and a tested rollback.

`proposal_sha` is the SHA-256 of the exact lines between
`<!-- BEGIN PROPOSED BODY -->` and `<!-- END PROPOSED BODY -->`, excluding the
marker lines:

```bash
awk '/^<!-- BEGIN PROPOSED BODY -->[[:space:]]*$/ { p=1; next }
     /^<!-- END PROPOSED BODY -->[[:space:]]*$/ { p=0 }
     p' <chg> | sha256sum
# macOS: replace sha256sum with: shasum -a 256
```

On Windows PowerShell, extract the same lines and hash them with the same
UTF-8/LF normalization:

```powershell
$lines = Get-Content -LiteralPath <chg> -Encoding utf8
$p = $false
$body = foreach ($line in $lines) {
  if ($line -match '^<!-- BEGIN PROPOSED BODY -->\s*$') { $p = $true; continue }
  if ($line -match '^<!-- END PROPOSED BODY -->\s*$') { $p = $false; continue }
  if ($p) { $line }
}
$text = ($body -join "`n") + "`n"
$sha = [System.Security.Cryptography.SHA256]::Create()
([System.BitConverter]::ToString(
  $sha.ComputeHash([System.Text.Encoding]::UTF8.GetBytes($text))
)).Replace('-', '').ToLower()
```

A change whose `proposal_sha` does not match the body is not reviewable.

## 4. Approval tiers

| Bump | Risk | Required approval |
|---|---|---|
| `patch` | low | owner |
| `minor` | low / medium | owner; affected consumers in `notified` |
| `major` | any | owner + affected consumers; migration and rollback required |
| any | high (security, privacy, data ownership, payments) | owner + security/data owner |

Agents prepare the request, impact, proposal, and checklist. They never approve on
their own: a human approves by echoing the exact hash, and the agent records each
`approvals` entry with its `echo` (`SPEC.md` §7). When a tier has more than one
approver, each echoes the same frozen hash. The agent performs the release only
after every required approval is recorded. Each entry has `role`, `name`, `date`,
`scope`, and `echo`. The change body has no separate approvals table, and an
approval without a user echo is invalid. The release records `released_by` (the
executing agent) and, when available, a `release_commit`; that commit or PR is the
external evidence the framework itself cannot verify.

A `minor` change is ready only when `notified` has one entry per affected
consumer listed in `consumers`; the reviewer verifies the two arrays against each
other from the CHG alone. A `major` change still needs consumer sign-off in
`approvals`; a notification does not substitute for it.

A change is ready to release only when the CHG has a `## Proposal validation`
block with `Result: pass` and a `## Review` block whose recommendation is
`ready to release`.

## 5. Release

The agent executes the release only after every required approval is recorded with
its echo (`SPEC.md` §7) and the target hash is still the one the user approved.

1. Verify `base_version` equals the target's current `version`, and `base_sha`
   equals the target's `approved_sha`.
2. Verify `proposal_sha` matches the proposed body between the markers.
3. Apply the proposed body and the `spec` overrides.
4. Set the new `version` according to `bump`.
5. Set `status: result_status` (default `approved`; `deprecated` for a retirement),
   `approved_by` (the owner named in `approvals`), `approved_at`, `updated`;
   clear `validated_sha`, and remove the validation block. Reuse the `approved_at`
   and `updated` values that were frozen for the echo; do not restamp them.
6. Compute `approved_sha` from the resulting target file (`SPEC.md` §8) and write
   it.
7. Move the change to `changes/archive/` with `status: released`,
   `released_as`, `released_at`, `released_by`, and `release_commit`; keep the
   recorded reviews, approvals, and notifications.
8. Update the index and any graph view.

## 6. Versioning

Semver `MAJOR.MINOR.PATCH`:

| Bump | When |
|---|---|
| `patch` | editorial or clarification that does not change behaviour |
| `minor` | additive behaviour or contract field |
| `major` | breaking contract or behaviour change |

Only a release changes `version`, and every release bumps it: there is no `none`
release, because `id@version` must name exactly one baseline. An editorial change
is a `patch`. References use `id@version#REQ-ID`, for example
`orders@1.2.0#REQ-ORDERS-001`.

## 7. Retirement and split

Retiring an approved spec is a change: a `CHG` with `result_status: deprecated`,
`superseded-by` where a replacement exists, consumer migration, and the normal
approval tier. A split is a sequence: create and approve the new spec(s) through
the manual-baseline path, then one `CHG` on the old target sets
`result_status: deprecated` and the outgoing links. There is no multi-target CHG.

## 8. Adoption

A mature project usually starts without specs. Backfill a baseline from code,
contracts, and tests, then use this mode. A backfilled baseline is a draft; backfill
never approves it. The user approves the `1.0.0` baseline by echoing the exact
hash; the agent records it and writes the baseline. See
[`docs/adoption.md`](docs/adoption.md) and [`docs/change-mode.md`](docs/change-mode.md).
