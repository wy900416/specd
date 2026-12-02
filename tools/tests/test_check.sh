#!/usr/bin/env bash
# Smoke tests for tools/check.sh. Linux/CI only; uses sed -i.
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
CHECK="$HERE/../check.sh"
ROOT=$(mktemp -d)
trap 'rm -rf "$ROOT"' EXIT

mkdir -p "$ROOT/specs/system"
SPEC="$ROOT/specs/system/url-shortener.md"
cat > "$SPEC" <<'EOF'
---
id: url-shortener
kind: system
title: "URL Shortener"
summary: "Short links for a small internal team."
status: validated
stage: poc
owner: "tony"
updated: 2026-11-25
tags: [poc]
links: []
validated_sha: "0000000000000000000000000000000000000000000000000000000000000000"
---

# URL Shortener

## Source

> Build a URL shortener for a small internal team. 2026-11-25

## Context

A small team needs short links.

## Acceptance

| Goal | Signal | Scenario | Expected result | Maps to |
|---|---|---|---|---|
| `GOAL-001` | a link resolves | Shorten and open | The page opens | `REQ-URL-SHORTENER-001` |

## Requirements

### REQ-URL-SHORTENER-001: Shorten a valid URL

- **Priority:** must
- **Source:** user
- **Given:** a valid URL
- **When:** the user shortens it
- **Then:** the response contains a code that resolves to the URL

## Assumptions

| # | Assumption | Basis | Risk | Confirmed | Revisit |
|---|---|---|---|---|---|
| | | | | | |

## Agent Decisions

| # | Question | Chosen | Why | Alternatives | Reversible | Revisit after |
|---|---|---|---|---|---|---|
| | | | | | | |

## Conflicts

| # | Other spec | Conflict | Options | Resolution |
|---|---|---|---|---|
| | | | | | |

<!-- BEGIN VALIDATION -->
## Validation

- At: 2026-11-25T09:00:00+08:00
- Result: pass
- Checklist: checklists/validate.md @ 0123456789ab
- Checks: §1 pass, §2 pass, §3 pass, §4 pass, §5 pass, §6 pass, §7 pass, §8 pass, §9 pass, §10 n/a
<!-- END VALIDATION -->
EOF

hash=$(bash "$CHECK" hash "$SPEC")
[ ${#hash} -eq 64 ]
sed -i "s/0000000000000000000000000000000000000000000000000000000000000000/$hash/" "$SPEC"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-023: the record names the checklist sha and carries per-section verdicts.
rehash() {
  local h
  h=$(bash "$CHECK" hash "$SPEC")
  sed -i "s/^validated_sha: \".*\"$/validated_sha: \"$h\"/" "$SPEC"
}
CHECKS='- Checks: §1 pass, §2 pass, §3 pass, §4 pass, §5 pass, §6 pass, §7 pass, §8 pass, §9 pass, §10 n/a'

sed -i '/^- Checks:/d' "$SPEC"; rehash
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a record without Checks to fail" >&2
  exit 1
fi
grep -q "missing Checks" "$ROOT/out"
sed -i "/^- Checklist:/a $CHECKS" "$SPEC"; rehash
bash "$CHECK" check --root "$ROOT" >/dev/null

sed -i 's/ @ 0123456789ab$//' "$SPEC"; rehash
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a Checklist without a sha to fail" >&2
  exit 1
fi
grep -q "Checklist must name the file" "$ROOT/out"
sed -i 's|^- Checklist: checklists/validate.md$|- Checklist: checklists/validate.md @ 0123456789ab|' "$SPEC"; rehash
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-001: the validation record is bound to the canonical hash, so a rewritten
# result or injected content inside the block must fail.
expect_hash_mismatch() {
  if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
    echo "expected a hash mismatch after $1" >&2
    exit 1
  fi
  grep -q "validated_sha does not match the file" "$ROOT/out" || {
    echo "missing hash-mismatch finding after $1" >&2
    cat "$ROOT/out" >&2
    exit 1
  }
}

sed -i 's/^- Result: pass$/- Result: blocked/' "$SPEC"
expect_hash_mismatch "rewriting Result"
sed -i 's/^- Result: blocked$/- Result: pass/' "$SPEC"

sed -i '/^- Checklist:/i ### REQ-URL-SHORTENER-009: Injected in the record' "$SPEC"
expect_hash_mismatch "injecting a requirement into the record"
sed -i '/^### REQ-URL-SHORTENER-009: Injected in the record$/d' "$SPEC"

# Re-validation stays legal: rewrite the record, then rewrite the hash.
sed -i 's/^- At: 2026-11-25T09:00:00+08:00$/- At: 2026-11-26T09:00:00+08:00/' "$SPEC"
hash=$(bash "$CHECK" hash "$SPEC")
sed -i "s/^validated_sha: \".*\"$/validated_sha: \"$hash\"/" "$SPEC"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-007: a demotion that leaves validated_sha behind is a semantic edit that did
# not clear its record.
sed -i 's/^status: validated/status: draft/' "$SPEC"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a dangling validated_sha to fail" >&2
  exit 1
fi
grep -q "validated_sha on a spec that is not validated" "$ROOT/out"
sed -i 's/^status: draft/status: validated/' "$SPEC"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-012: the prefix is the spec id uppercased, and a second spec cannot reuse
# that id; uniqueness comes from the id, not from a counter.
sed -i 's/^### REQ-URL-SHORTENER-001:/### REQ-SYS-001:/' "$SPEC"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a foreign REQ prefix to fail" >&2
  exit 1
fi
grep -q "must be the spec id" "$ROOT/out"
sed -i 's/^### REQ-SYS-001:/### REQ-URL-SHORTENER-001:/' "$SPEC"
bash "$CHECK" check --root "$ROOT" >/dev/null

mkdir -p "$ROOT/specs/flow"
cp "$SPEC" "$ROOT/specs/flow/url-shortener.md"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a duplicate spec id to fail" >&2
  exit 1
fi
grep -q "duplicate spec id" "$ROOT/out"
rm -rf "$ROOT/specs/flow"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-005: links resolve, a spec cannot link to itself, and a plan is bound to the
# target's canonical hash.
cat > "$ROOT/specs/system/billing.md" <<'EOF'
---
id: billing
kind: system
title: "Billing"
summary: "A link target."
status: draft
stage: poc
owner: "tony"
updated: 2026-11-26
links: []
---

# Billing

## Source

> Billing exists. 2026-11-26

## Context

A linked system.

## Acceptance

| Goal | Signal | Scenario | Expected result | Maps to |
|---|---|---|---|---|
| `GOAL-001` | a bill exists | Read it | It shows | `REQ-BILLING-001` |

## Requirements

### REQ-BILLING-001: Show a bill

- **Priority:** must
- **Source:** user
- **Given:** a bill
- **When:** it is read
- **Then:** it shows

## Assumptions

| # | Assumption | Basis | Risk | Confirmed | Revisit |
|---|---|---|---|---|---|
| | | | | | |

## Agent Decisions

| # | Question | Chosen | Why | Alternatives | Reversible | Revisit after |
|---|---|---|---|---|---|---|
| | | | | | | |

## Conflicts

| # | Other spec | Conflict | Options | Resolution |
|---|---|---|---|---|
| | | | | | |
EOF
bash "$CHECK" check --root "$ROOT" >/dev/null

sed -i 's/^links: \[\]$/links:\n  - rel: depends-on\n    target: billing/' "$SPEC"
rehash
bash "$CHECK" check --root "$ROOT" >/dev/null
sed -i 's/target: billing/target: nowhere/' "$SPEC"; rehash
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a missing link target to fail" >&2
  exit 1
fi
grep -q "does not exist" "$ROOT/out"
sed -i 's/target: nowhere/target: url-shortener/' "$SPEC"; rehash
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a self-link to fail" >&2
  exit 1
fi
grep -q "links to itself" "$ROOT/out"
sed -i '/^links:$/,/^    target: url-shortener$/c\links: []' "$SPEC"
rehash
bash "$CHECK" check --root "$ROOT" >/dev/null

# A duplicate (spec, rel, target) triple is a duplicate link.
sed -i 's/^links: \[\]$/links:\n  - rel: relates-to\n    target: url-shortener\n  - rel: relates-to\n    target: url-shortener/' "$ROOT/specs/system/billing.md"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a duplicate link to fail" >&2
  exit 1
fi
grep -q "duplicate link" "$ROOT/out"
sed -i '/^  - rel: relates-to$/d; /^    target: url-shortener$/d; s/^links:$/links: []/' "$ROOT/specs/system/billing.md"
bash "$CHECK" check --root "$ROOT" >/dev/null

vsha=$(sed -n 's/^validated_sha: "\(.*\)"$/\1/p' "$SPEC")
mkdir -p "$ROOT/plans"
cat > "$ROOT/plans/url-shortener.md" <<EOF
---
plan: "plan-url-shortener"
spec: "url-shortener"
spec_sha: "$vsha"
change: ""
status: ready
updated: 2026-11-26
owner: "agent:architect"
---

# Implementation plan
EOF
bash "$CHECK" check --root "$ROOT" >/dev/null
sed -i 's/^spec_sha: .*/spec_sha: "0000000000000000000000000000000000000000000000000000000000000000"/' "$ROOT/plans/url-shortener.md"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a stale ready plan to fail" >&2
  exit 1
fi
grep -q "plan is stale" "$ROOT/out"
sed -i "s/^spec_sha: .*/spec_sha: \"$vsha\"/" "$ROOT/plans/url-shortener.md"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-003: re-validation replaces the record; a second block is an error.
cat >> "$SPEC" <<'EOF'
<!-- BEGIN VALIDATION -->
## Validation

- At: 2026-11-26T10:00:00+08:00
- Result: pass
- Checklist: checklists/validate.md @ 0123456789ab
- Checks: §1 pass
<!-- END VALIDATION -->
EOF
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a second validation block to fail" >&2
  exit 1
fi
grep -q "more than one validation block" "$ROOT/out"
first_end=$(grep -n '^<!-- END VALIDATION -->' "$SPEC" | head -n 1 | cut -d: -f1)
head -n "$first_end" "$SPEC" > "$ROOT/trimmed"
cat "$ROOT/trimmed" > "$SPEC"
bash "$CHECK" check --root "$ROOT" >/dev/null

cat > "$ROOT/chg.md" <<'EOF'
<!-- BEGIN PROPOSED BODY -->
body
<!-- END PROPOSED BODY -->
EOF
got=$(bash "$CHECK" hash --proposal "$ROOT/chg.md")
want=$(printf 'body\n' | sha256sum | awk '{print $1}')
[ "$got" = "$want" ]

BAD="$ROOT/specs/system/bad.md"
cp "$SPEC" "$BAD"
sed -i 's/^owner: "tony"/owner: ""/' "$BAD"
sed -i '/^## Assumptions/i ### REQ-URL-SHORTENER-001: Duplicate\n' "$BAD"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a failure for the bad spec" >&2
  exit 1
fi
grep -q "owner" "$ROOT/out"
grep -q "duplicate requirement id" "$ROOT/out"

# CRLF regression: parsing strips CR; the hash follows the CRLF bytes.
rm "$BAD"
sed -i 's/$/\r/' "$SPEC"
crlf_hash=$(bash "$CHECK" hash "$SPEC")
old_hash=$(sed -n 's/^validated_sha: "\(.*\)".*/\1/p' "$SPEC" | tr -d '\r')
sed -i "s/$old_hash/$crlf_hash/" "$SPEC"
sed -i "s/^spec_sha: .*/spec_sha: \"$crlf_hash\"/" "$ROOT/plans/url-shortener.md"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-002: a blocked or stale spec is demoted to draft, not left validated.
rm -rf "$ROOT/plans"
sed -i 's/^status: validated/status: draft/' "$SPEC"
sed -i '/^validated_sha:/d' "$SPEC"
sed -i 's/^- Result: pass/- Result: blocked/' "$SPEC"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-008: one version state machine: mature drafts are 0.x, approved is >= 1.0.0.
MAT="$ROOT/specs/system/mature-demo.md"
cat > "$MAT" <<'EOF'
---
id: mature-demo
kind: system
title: "Mature Demo"
summary: "A promotion candidate."
status: draft
stage: mature
version: 0.1.0
owner: "tony"
updated: 2026-11-26
links: []
---

# Mature Demo

## Source

> Backfill request. 2026-11-26

## Context

A service that already exists.

## Acceptance

| Goal | Signal | Scenario | Expected result | Maps to |
|---|---|---|---|---|
| `GOAL-001` | a call resolves | Call it | It answers | `REQ-MATURE-DEMO-001` |

## Requirements

### REQ-MATURE-DEMO-001: Answer a call

- **Priority:** must
- **Source:** repo:svc/main.go:1
- **Given:** a request
- **When:** it arrives
- **Then:** the service answers

## Assumptions

| # | Assumption | Basis | Risk | Confirmed | Revisit |
|---|---|---|---|---|---|
| | | | | | |

## Agent Decisions

| # | Question | Chosen | Why | Alternatives | Reversible | Revisit after |
|---|---|---|---|---|---|---|
| | | | | | | |

## Conflicts

| # | Other spec | Conflict | Options | Resolution |
|---|---|---|---|---|
| | | | | | |
EOF
bash "$CHECK" check --root "$ROOT" >/dev/null

sed -i 's/^version: 0.1.0$/version: 1.0.0/' "$MAT"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a 1.0.0 mature draft to fail" >&2
  exit 1
fi
grep -q "0.x candidate" "$ROOT/out"
sed -i 's/^version: 1.0.0$/version: 0.1.0/' "$MAT"

sed -i 's/^status: draft$/status: approved/' "$MAT"
sed -i 's/^links: \[\]$/links: []\napproved_by: "tony"\napproved_at: 2026-11-26/' "$MAT"
mat_sha=$(bash "$CHECK" hash "$MAT")
sed -i "/^approved_at: 2026-11-26$/a approved_sha: \"$mat_sha\"" "$MAT"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected an approved 0.1.0 baseline to fail" >&2
  exit 1
fi
grep -q "at least 1.0.0" "$ROOT/out"

sed -i 's/^version: 0.1.0$/version: 1.0.0/' "$MAT"
mat_sha=$(bash "$CHECK" hash "$MAT")
sed -i "s/^approved_sha: \".*\"$/approved_sha: \"$mat_sha\"/" "$MAT"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-031: an approved spec records who approved it.
cp "$MAT" "$ROOT/mat.bak"
sed -i '/^approved_by:/d' "$MAT"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected an approved spec without approved_by to fail" >&2
  exit 1
fi
grep -q "approved_by" "$ROOT/out"
mv "$ROOT/mat.bak" "$MAT"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-005: a proposed CHG must match its target and its own proposal hash.
mkdir -p "$ROOT/changes"
CHG="$ROOT/changes/CHG-20261202-a1b2c3d4-mature-demo.md"
cat > "$CHG" <<EOF
---
id: "CHG-20261202-a1b2c3d4-mature-demo"
kind: change
title: "Clarify the greeting"
target: "mature-demo"
base_version: "1.0.0"
base_sha: "$mat_sha"
bump: patch
risk: low
compatibility: backward
result_status: approved
status: proposed
owner: "tony"
consumers: []
approvals: []
notified: []
proposal_sha: "0000000000000000000000000000000000000000000000000000000000000000"
spec: {}
---

# CHG

<!-- BEGIN PROPOSED BODY -->
# Mature Demo

## Source
<!-- END PROPOSED BODY -->
EOF
proposal=$(bash "$CHECK" hash --proposal "$CHG")
sed -i "s/^proposal_sha: \".*\"$/proposal_sha: \"$proposal\"/" "$CHG"
bash "$CHECK" check --root "$ROOT" >/dev/null

sed -i 's/^# Mature Demo$/# Mature Demo changed/' "$CHG"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a tampered proposed body to fail" >&2
  exit 1
fi
grep -q "proposal_sha does not match" "$ROOT/out"
sed -i 's/^# Mature Demo changed$/# Mature Demo/' "$CHG"
bash "$CHECK" check --root "$ROOT" >/dev/null

sed -i 's/^base_sha: .*/base_sha: "0000000000000000000000000000000000000000000000000000000000000000"/' "$CHG"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a base_sha mismatch to fail" >&2
  exit 1
fi
grep -q "base_sha does not match" "$ROOT/out"
sed -i "s/^base_sha: .*/base_sha: \"$mat_sha\"/" "$CHG"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-031: a released CHG must record the user's approval echo.
sed -i 's/^status: proposed$/status: released/' "$CHG"
sed -i 's/^released_by: ""$/released_by: "specd"/' "$CHG"
sed -i 's/^released_at: ""$/released_at: "2026-12-02T09:00:00+08:00"/' "$CHG"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected a released CHG without an approval echo to fail" >&2
  exit 1
fi
grep -q "approval echo" "$ROOT/out"
printf '\n- approval echo: mature-demo@1.0.0 sha256:%s\n' "${mat_sha:0:12}" >> "$CHG"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-031: approved fields belong only to an approved spec.
cp "$MAT" "$ROOT/mat2.bak"
sed -i 's/^status: approved$/status: draft/' "$MAT"
sed -i 's/^version: 1.0.0$/version: 0.1.0/' "$MAT"
sed -i '/^approved_sha:/d' "$MAT"
if bash "$CHECK" check --root "$ROOT" >"$ROOT/out" 2>&1; then
  echo "expected approved_by on a draft to fail" >&2
  exit 1
fi
grep -q "approved_by" "$ROOT/out"
mv "$ROOT/mat2.bak" "$MAT"
bash "$CHECK" check --root "$ROOT" >/dev/null

echo "shell linter tests passed"
