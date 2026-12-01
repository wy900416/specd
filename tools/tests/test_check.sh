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
| `GOAL-001` | a link resolves | Shorten and open | The page opens | `REQ-SYS-001` |

## Requirements

### REQ-SYS-001: Shorten a valid URL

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
- Checklist: checklists/validate.md (11/11 checks, 0 blocks, 0 warnings)
<!-- END VALIDATION -->
EOF

hash=$(bash "$CHECK" hash "$SPEC")
[ ${#hash} -eq 64 ]
sed -i "s/0000000000000000000000000000000000000000000000000000000000000000/$hash/" "$SPEC"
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
sed -i '/^## Assumptions/i ### REQ-SYS-001: Duplicate\n' "$BAD"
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

echo "shell linter tests passed"
