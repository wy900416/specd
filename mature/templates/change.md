---
id: "CHG-YYYYMMDD-<8hex>-<target>"
kind: change
title: "Change to <target>"
target: "<target-id>"
base_version: "<current-version>"
base_sha: "<target hash.approved>"
bump: patch
risk: low
compatibility: backward
# approved | deprecated
result_status: approved
status: proposed
owner: "<owner>"
consumers: []
# Canonical approvals array. Each entry: role, name, date, scope, echo.
# The agent writes an entry only after the user echoes sha256:<12hex>.
approvals: []
# Notifications for a minor release. Each entry: consumer, name, date, channel.
# The user notifies; the agent records the report.
notified: []
proposal_sha: "<hash of the proposed SLF records>"
released_as: ""
released_at: ""
released_by: ""
release_commit: ""
---

# CHG-YYYYMMDD-<8hex>-<target>: <title>

## Source

> The change request, quoted verbatim and dated.

## Motivation

What problem does this change solve, and what outcome proves it worked?

## Impact

### Consumers

- `<spec-id>` — <team, what it uses, what breaks>

### Contracts

- Compatibility: backward / additive / breaking
- Unknown fields:
- Version skew:
- Deprecation window:

### Tests

- Existing: <suite/path>
- New/changed `req` coverage: <path>

### Docs

- <runbook, API doc, example>

### Data

- Migration/backfill:
- Retention:

### Ops

- Rollout:
- Monitoring:
- On-call:

## Test Strategy

Conformance:

| REQ | Test file | Level | Owner |
|---|---|---|---|
| `REQ-...` | `tests/...` | unit / integration / black-box | builder or verifier |

Acceptance:

| Goal | Test file | Level | Owner |
|---|---|---|---|
| `GOAL-...` | `tests/...` | black-box | verifier |

## Compatibility

What changes for a consumer, and what does not? For a breaking change, name the
migration path.

## Rollout

Direct / feature flag / canary. Who enables it, and what is the first check?

## Rollback

Trigger:
Action:
Owner:

## Migration / deprecation

For breaking changes only: consumer migration steps and the deprecation window.

## Proposal validation

<!-- The spec-validator writes this block after checking the proposal against
     mature/checklists/change.md §4. Keep it outside the proposed-body markers.
     It records base_sha, proposal_sha, Result, and the findings. -->

## Review

<!-- The validator writes the review packet here, including the recommendation:
     ready to release / revise / reject. The agent records approvals in the
     front-matter `approvals` after the echo. -->

## Notes

<!-- Anything the validator needs that is not in the target records. -->

<!-- Copy every target record, apply only the intended change, keep ids stable.
     Release applies the block below as the new spec record set. No comments
     inside the markers. -->
<!-- BEGIN PROPOSED BODY -->
schema|specd/1
spec|<target-id>|system|mature|draft|<new-version>|<owner>|<date>|<title>|<summary>
src|<date>|<the existing source, copied>
ctx|<the existing context, copied>|<existing non-goals>
goal|<existing GOAL-...>|<...>|<...>|<...>|<REQ-...>
req|<existing REQ-...>|<...>|<...>|<...>|<...>|<...>|<...>|
<!-- END PROPOSED BODY -->

## Verification

<!-- Post-release evidence: regression, conformance, and consumer contract tests. -->
