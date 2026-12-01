#!/usr/bin/env bash
# specd shell linter: canonical hashes plus a small structural subset.
# It is not a YAML parser; see tools/README.md for the boundary.
set -uo pipefail
export LC_ALL=C

usage() {
  cat <<'EOF'
usage:
  tools/check.sh check [--root DIR]
  tools/check.sh hash [--proposal] FILE

check covers all specs under <root>/specs: frontmatter basics, required
sections, REQ ids whose prefix is the spec id, duplicate spec ids, validation
markers, and the canonical hash.
It does not parse links, tables, plans, or changes.
EOF
}

if command -v sha256sum >/dev/null 2>&1; then HASH=(sha256sum)
elif command -v shasum >/dev/null 2>&1; then HASH=(shasum -a 256)
else echo "check.sh: sha256sum or shasum is required" >&2; exit 2; fi

canonical_hash() {
  # The validation record is part of the hashed content; only the recorded
  # hashes are excluded. A rewritten Result therefore fails the hash check.
  awk '!/^(validated_sha|approved_sha):/' "$1" | "${HASH[@]}" | awk '{print $1}'
}

proposal_hash() {
  awk '
    /^<!-- BEGIN PROPOSED BODY -->[[:space:]]*$/ { inside=1; next }
    /^<!-- END PROPOSED BODY -->[[:space:]]*$/ { inside=0; next }
    inside { print }
  ' "$1" | "${HASH[@]}" | awk '{print $1}'
}

fm_value() {
  awk -v key="$2" '
    BEGIN { inside=0 }
    /^---[[:space:]]*$/ { inside++; next }
    inside == 1 && $0 ~ "^" key "[[:space:]]*:" {
      sub("^[^:]*:[[:space:]]*", ""); sub(/\r$/, ""); gsub(/^"|"$/, ""); print; exit
    }
  ' "$1"
}

has_section() { grep -qE "^##[[:space:]]+$2[[:space:]]*$" "$1"; }
fail() { printf '%s:%s: block: %s [%s]\n' "$1" "$2" "$3" "$4"; blocks=$((blocks + 1)); }
warn() { printf '%s:%s: warning: %s [%s]\n' "$1" "$2" "$3" "$4"; warnings=$((warnings + 1)); }

check_spec() {
  local f=$1 rel=$2 id kind status stage version close begin end total expected actual begins ends
  if [ "$(head -n 1 "$f" | tr -d '\r')" != "---" ]; then
    fail "$rel" 1 "missing opening '---'" frontmatter-open; return
  fi
  close=$(grep -nE '^---[[:space:]]*$' "$f" | sed -n '2p' | cut -d: -f1)
  if [ -z "$close" ]; then fail "$rel" 1 "missing closing '---'" frontmatter-close; return; fi

  id=$(fm_value "$f" id); kind=$(fm_value "$f" kind)
  status=$(fm_value "$f" status); stage=$(fm_value "$f" stage)
  version=$(fm_value "$f" version); stage=${stage:-poc}
  [ -n "$id" ] || fail "$rel" 1 "missing id" fm-required
  [ -n "$kind" ] || fail "$rel" 1 "missing kind" fm-required
  [ -n "$status" ] || fail "$rel" 1 "missing status" fm-required
  [ -n "$(fm_value "$f" owner)" ] || fail "$rel" 1 "missing owner" fm-required
  if [ -n "$id" ] && [ "$(basename "$f" .md)" != "$id" ]; then
    fail "$rel" 1 "id '$id' does not match filename" fm-id
  fi
  if [ -n "$id" ]; then
    printf '%s' "$id" | grep -qE '^[a-z0-9]+(-[a-z0-9]+)*$' || fail "$rel" 1 "id '$id' is not lower-kebab-case" fm-id
    printf '%s:%s\n' "$rel" "$id" >> "$ID_TMP"
  fi
  case "$kind" in system|domain|service|contract|flow|nfr|adr|standard|"") ;; *) fail "$rel" 1 "unknown kind '$kind'" fm-kind ;; esac
  case "$stage" in poc|mature) ;; *) fail "$rel" 1 "unknown stage '$stage'" fm-stage ;; esac
  if [ "$stage" = poc ]; then
    case "$status" in draft|validated|deprecated) ;; *) fail "$rel" 1 "status '$status' not allowed in poc" fm-status ;; esac
    [ -z "$version" ] || fail "$rel" 1 "poc must not carry a version" fm-version
  else
    case "$status" in draft|validated|approved|deprecated) ;; *) fail "$rel" 1 "status '$status' not allowed in mature" fm-status ;; esac
    [ -n "$version" ] || fail "$rel" 1 "mature requires a version" fm-version
    printf '%s' "$version" | grep -qE '^[0-9]+\.[0-9]+\.[0-9]+' || fail "$rel" 1 "version is not semver" fm-version
    case "$status" in
      draft|validated)
        printf '%s' "$version" | grep -qE '^0\.' || fail "$rel" 1 "mature $status is a 0.x candidate; 1.0.0 comes on approval" fm-version-candidate ;;
      approved)
        printf '%s' "$version" | grep -qE '^[1-9][0-9]*\.' || fail "$rel" 1 "approved baseline must be at least 1.0.0" fm-version-approved ;;
    esac
  fi
  # A demotion that leaves the recorded hash behind is a semantic edit that did
  # not clear its record (SPEC §9, "Semantic edit").
  if [ "$status" != validated ] && [ -n "$(fm_value "$f" validated_sha)" ]; then
    fail "$rel" 1 "validated_sha on a spec that is not validated" fm-dangling-sha
  fi

  [ "$kind" = system ] && ! has_section "$f" Acceptance && fail "$rel" 1 "system spec needs ## Acceptance" section-missing
  for section in Source Context Assumptions "Agent Decisions" Conflicts; do
    has_section "$f" "$section" || fail "$rel" 1 "missing ## $section" section-missing
  done
  if [ "$kind" != adr ]; then
    has_section "$f" Requirements || fail "$rel" 1 "missing ## Requirements" section-missing
    grep -qE '^###[[:space:]]+REQ-' "$f" || fail "$rel" 1 "no ### REQ- requirement found" req-missing
  fi
  if [ "$status" = validated ] && ! has_section "$f" Validation; then
    fail "$rel" 1 "validated spec needs ## Validation" section-missing
  fi

  while IFS=: read -r line _; do
    local heading req_id prefix id_upper
    heading=$(sed -n "${line}p" "$f")
    req_id=$(printf '%s\n' "$heading" | sed -E 's/^###[[:space:]]+(REQ-[A-Z0-9]+(-[A-Z0-9]+)*-[0-9]{3,}):.*/\1/')
    if [ "$req_id" = "$heading" ]; then
      fail "$rel" "$line" "invalid requirement heading" req-id
    else
      prefix=$(printf '%s' "$req_id" | sed -E 's/^REQ-(.*)-[0-9]{3,}$/\1/')
      id_upper=$(printf '%s' "$id" | tr '[:lower:]' '[:upper:]')
      if [ -z "$id" ] || [ "$prefix" != "$id_upper" ]; then
        fail "$rel" "$line" "REQ prefix '$prefix' must be the spec id '$id' uppercased" req-prefix
      fi
      printf '%s:%s\n' "$rel" "$req_id" >> "$REQ_TMP"
    fi
  done < <(grep -nE '^###[[:space:]]+REQ-' "$f" || true)

  begin=$(grep -nE '^<!-- BEGIN VALIDATION -->[[:space:]]*$' "$f" | head -n 1 | cut -d: -f1)
  end=$(grep -nE '^<!-- END VALIDATION -->[[:space:]]*$' "$f" | head -n 1 | cut -d: -f1)
  begins=$(grep -cE '^<!-- BEGIN VALIDATION -->[[:space:]]*$' "$f")
  ends=$(grep -cE '^<!-- END VALIDATION -->[[:space:]]*$' "$f")
  if [ "$begins" -gt 1 ] || [ "$ends" -gt 1 ]; then
    fail "$rel" 1 "more than one validation block; replace the record, do not append" validation-duplicate
  fi
  if [ "$status" = validated ]; then
    if [ -z "$begin" ] || [ -z "$end" ]; then
      fail "$rel" 1 "validated spec has no validation block" validation-missing
    else
      total=$(awk 'END { print NR }' "$f")
      [ "$end" -eq "$total" ] || fail "$rel" "$((end + 1))" "content follows END marker" validation-tail
      sed -n "${begin},${end}p" "$f" | grep -qE '^- Result:[[:space:]]*pass[[:space:]]*$' || fail "$rel" "$begin" "Result is not pass" validation-result
      sed -n "${begin},${end}p" "$f" | grep -qE '^- At:[[:space:]]*.+' || fail "$rel" "$begin" "missing At" validation-at
      sed -n "${begin},${end}p" "$f" | grep -qE '^- Checklist:[[:space:]]+[^[:space:]]+[[:space:]]+@[[:space:]]+[0-9a-f]{8,64}[[:space:]]*$' || fail "$rel" "$begin" "Checklist must name the file and its sha (path @ sha)" validation-checklist
      sed -n "${begin},${end}p" "$f" | grep -qE '^- Checks:[[:space:]]+.+' || fail "$rel" "$begin" "missing Checks (one verdict per section)" validation-checks
    fi
    expected=$(fm_value "$f" validated_sha); actual=$(canonical_hash "$f")
    { [ -n "$expected" ] && [ "$expected" = "$actual" ]; } || fail "$rel" 1 "validated_sha does not match the file" validation-hash
  elif [ "$status" = approved ]; then
    { [ -z "$begin" ] && [ -z "$end" ]; } || fail "$rel" 1 "approved spec has a validation block" validation-forbidden
    expected=$(fm_value "$f" approved_sha); actual=$(canonical_hash "$f")
    { [ -n "$expected" ] && [ "$expected" = "$actual" ]; } || fail "$rel" 1 "approved_sha does not match the file" validation-hash
  elif [ -n "$begin" ] && [ -n "$end" ] && ! sed -n "${begin},${end}p" "$f" | grep -qE '^- Result:[[:space:]]*blocked[[:space:]]*$'; then
    warn "$rel" "$begin" "pass record on a non-validated spec" validation-pass-draft
  fi
}

check_all() {
  local specs=0 f rel
  REQ_TMP=$(mktemp); ID_TMP=$(mktemp)
  trap 'rm -f "$REQ_TMP" "$ID_TMP"' EXIT
  blocks=0; warnings=0
  if [ ! -d "$ROOT/specs" ]; then echo "ok: no specs/ under $ROOT"; exit 0; fi
  while IFS= read -r -d '' f; do
    specs=$((specs + 1)); rel=${f#"$ROOT"/}; check_spec "$f" "$rel"
  done < <(find "$ROOT/specs" -type f -name '*.md' ! -name 'INDEX.md' -print0 | sort -z)
  while IFS= read -r dup; do
    [ -n "$dup" ] && fail specs 1 "duplicate requirement id '$dup' across specs" req-duplicate
  done < <(cut -d: -f2- "$REQ_TMP" | sort | uniq -d)
  while IFS= read -r dup; do
    [ -n "$dup" ] && fail specs 1 "duplicate spec id '$dup' across specs" spec-id-duplicate
  done < <(cut -d: -f2- "$ID_TMP" | sort | uniq -d)
  echo "checked $specs spec(s): $blocks block(s), $warnings warning(s)"
  echo "note: links, tables, plans, changes, and semantics are not checked; use the manual skill."
  [ "$blocks" -eq 0 ]
}

ROOT="$PWD"; cmd=${1:-check}; [ $# -gt 0 ] && shift
case "$cmd" in
  hash)
    proposal=0; [ "${1:-}" = --proposal ] && { proposal=1; shift; }
    [ $# -eq 1 ] && [ -f "$1" ] || { usage >&2; exit 2; }
    if [ "$proposal" -eq 1 ]; then proposal_hash "$1"; else canonical_hash "$1"; fi ;;
  check)
    while [ $# -gt 0 ]; do
      case "$1" in
        --root) [ $# -ge 2 ] || { echo "check.sh: --root needs a value" >&2; exit 2; }; ROOT=${2%/}; shift 2 ;;
        --root=*) ROOT=${1#--root=}; ROOT=${ROOT%/}; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "check.sh: unknown argument: $1" >&2; exit 2 ;;
      esac
    done
    [ -d "$ROOT" ] || { echo "check.sh: not a directory: $ROOT" >&2; exit 2; }
    check_all ;;
  -h|--help) usage ;;
  *) usage >&2; exit 2 ;;
esac
