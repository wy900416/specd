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
- Checks: §1 pass, §2 pass, §3 pass, §4 pass, §5 pass, §6 pass, §7 pass, §8 pass, §9 pass, §10 pass, §11 n/a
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
CHECKS='- Checks: §1 pass, §2 pass, §3 pass, §4 pass, §5 pass, §6 pass, §7 pass, §8 pass, §9 pass, §10 pass, §11 n/a'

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
sed -i "s/$hash/$crlf_hash/" "$SPEC"
bash "$CHECK" check --root "$ROOT" >/dev/null

# T-002: a blocked or stale spec is demoted to draft, not left validated.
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

echo "shell linter tests passed"
