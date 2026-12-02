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

check covers specs, plans, and changes under <root>: frontmatter basics,
required sections, REQ ids, links, plan binding, CHG binding, validation
markers, and the canonical hash.
It does not parse tables, approvals, or proposal semantics.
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
spec_field() { # id, field number in SPEC_MAP
  awk -F '\t' -v id="$1" -v n="$2" '$1 == id { print $n; exit }' "$SPEC_MAP"
}
fail() { printf '%s:%s: block: %s [%s]\n' "$1" "$2" "$3" "$4"; blocks=$((blocks + 1)); }
warn() { printf '%s:%s: warning: %s [%s]\n' "$1" "$2" "$3" "$4"; warnings=$((warnings + 1)); }

check_spec() {
  local f=$1 rel=$2 id kind status stage version close begin end total expected actual begins ends lrel ltarget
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
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
      "$id" "$rel" "$status" "$stage" "$version" \
      "$(fm_value "$f" validated_sha)" "$(fm_value "$f" approved_sha)" >> "$SPEC_MAP"
  fi
  case "$kind" in system|"") ;; *) fail "$rel" 1 "unknown kind '$kind' (POC uses system)" fm-kind ;; esac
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
  # Approved fields belong only to an approved baseline (SPEC §3).
  if [ "$status" != approved ]; then
    [ -z "$(fm_value "$f" approved_by)" ] || fail "$rel" 1 "approved_by on a spec that is not approved" fm-dangling-approved
    [ -z "$(fm_value "$f" approved_at)" ] || fail "$rel" 1 "approved_at on a spec that is not approved" fm-dangling-approved
    [ -z "$(fm_value "$f" approved_sha)" ] || fail "$rel" 1 "approved_sha on a spec that is not approved" fm-dangling-approved
  fi

  [ "$kind" = system ] && ! has_section "$f" Acceptance && fail "$rel" 1 "system spec needs ## Acceptance" section-missing
  for section in Source Context Assumptions "Agent Decisions" Conflicts; do
    has_section "$f" "$section" || fail "$rel" 1 "missing ## $section" section-missing
  done
  has_section "$f" Requirements || fail "$rel" 1 "missing ## Requirements" section-missing
  grep -qE '^###[[:space:]]+REQ-' "$f" || fail "$rel" 1 "no ### REQ- requirement found" req-missing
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
    [ -n "$(fm_value "$f" approved_by)" ] || fail "$rel" 1 "approved spec needs approved_by" fm-approved-by
    [ -n "$(fm_value "$f" approved_at)" ] || fail "$rel" 1 "approved spec needs approved_at" fm-approved-at
    { [ -z "$begin" ] && [ -z "$end" ]; } || fail "$rel" 1 "approved spec has a validation block" validation-forbidden
    expected=$(fm_value "$f" approved_sha); actual=$(canonical_hash "$f")
    { [ -n "$expected" ] && [ "$expected" = "$actual" ]; } || fail "$rel" 1 "approved_sha does not match the file" validation-hash
  elif [ -n "$begin" ] && [ -n "$end" ] && ! sed -n "${begin},${end}p" "$f" | grep -qE '^- Result:[[:space:]]*blocked[[:space:]]*$'; then
    warn "$rel" "$begin" "pass record on a non-validated spec" validation-pass-draft
  fi

  if [ -n "$id" ]; then
    while IFS=$'\t' read -r lrel ltarget; do
      [ -n "$lrel$ltarget" ] || continue
      printf '%s\t%s\t%s\t%s\n' "$id" "$lrel" "$ltarget" "$rel" >> "$LINK_TMP"
    done < <(links_of "$f")
  fi
}

links_of() {
  awk '
    function flush() {
      if (rel != "" || target != "") { print rel "\t" target; rel = ""; target = "" }
    }
    BEGIN { fm = 0; inlinks = 0 }
    /^---[[:space:]]*$/ {
      fm++
      if (fm >= 2) { flush(); exit }
      next
    }
    fm != 1 { next }
    /^links:[[:space:]]*\[[[:space:]]*\][[:space:]]*$/ { next }
    /^links:[[:space:]]*$/ { inlinks = 1; next }
    inlinks && /^[^[:space:]-]/ { flush(); inlinks = 0; next }
    !inlinks { next }
    inlinks && /^[[:space:]]*#/ { next }
    /^[[:space:]]*-[[:space:]]*/ {
      flush()
      if (match($0, /rel:[[:space:]]*[^,}]+/)) {
        rel = substr($0, RSTART + 4, RLENGTH - 4)
        gsub(/^[[:space:]]+|[[:space:]]+$/, "", rel); gsub(/"/, "", rel)
      }
      if (match($0, /target:[[:space:]]*[^,}]+/)) {
        target = substr($0, RSTART + 7, RLENGTH - 7)
        gsub(/^[[:space:]]+|[[:space:]]+$/, "", target); gsub(/"/, "", target)
      }
      next
    }
    inlinks && /^[[:space:]]*rel:/ {
      rel = $0; sub(/^[^:]*:[[:space:]]*/, "", rel)
      gsub(/^[[:space:]]+|[[:space:]]+$/, "", rel); gsub(/"/, "", rel)
      next
    }
    inlinks && /^[[:space:]]*target:/ {
      target = $0; sub(/^[^:]*:[[:space:]]*/, "", target)
      gsub(/^[[:space:]]+|[[:space:]]+$/, "", target); gsub(/"/, "", target)
      next
    }
    END { flush() }
  ' "$1"
}

check_links() {
  local id lrel ltarget rel dup
  [ -f "$LINK_TMP" ] || return 0
  while IFS=$'\t' read -r id lrel ltarget rel; do
    [ -n "$id" ] || continue
    case "$lrel" in
      depends-on|relates-to|supersedes|superseded-by) ;;
      *) fail "$rel" 1 "unknown link rel '$lrel'" link-rel; continue ;;
    esac
    [ -n "$ltarget" ] || { fail "$rel" 1 "link has no target" link-target; continue; }
    [ "$ltarget" = "$id" ] && { fail "$rel" 1 "spec links to itself" link-self; continue; }
    case "$ltarget" in http://*|https://*) continue ;; esac
    [ -n "$(spec_field "$ltarget" 1)" ] || fail "$rel" 1 "link target '$ltarget' does not exist" link-target
  done < "$LINK_TMP"
  while IFS= read -r dup; do
    [ -n "$dup" ] && fail specs 1 "duplicate link (spec, rel, target): $dup" link-duplicate
  done < <(cut -f1-3 "$LINK_TMP" | sort | uniq -d)
}

check_plans() {
  [ -d "$ROOT/plans" ] || return 0
  local f rel plan spec status spec_sha target_status target_sha
  while IFS= read -r -d '' f; do
    rel=${f#"$ROOT"/}
    plan=$(fm_value "$f" plan); spec=$(fm_value "$f" spec)
    status=$(fm_value "$f" status); spec_sha=$(fm_value "$f" spec_sha)
    [ -n "$plan" ] || fail "$rel" 1 "missing plan id" plan-fields
    [ -n "$spec" ] || fail "$rel" 1 "missing spec" plan-fields
    [ -n "$spec_sha" ] || fail "$rel" 1 "missing spec_sha" plan-fields
    case "$status" in draft|ready|done|stale) ;; *) fail "$rel" 1 "unknown plan status '$status'" plan-status ;; esac
    [ -n "$spec" ] || continue
    target_status=$(spec_field "$spec" 3)
    [ -n "$target_status" ] || { fail "$rel" 1 "plan target '$spec' does not exist" plan-target; continue; }
    case "$target_status" in
      validated) target_sha=$(spec_field "$spec" 6) ;;
      approved) target_sha=$(spec_field "$spec" 7) ;;
      *) fail "$rel" 1 "plan target '$spec' is '$target_status', not validated/approved" plan-target; continue ;;
    esac
    if [ "$status" != stale ] && [ "$spec_sha" != "$target_sha" ]; then
      if [ "$status" = ready ] || [ "$status" = done ]; then
        fail "$rel" 1 "plan spec_sha does not match the target; the plan is stale" plan-stale
      else
        warn "$rel" 1 "draft plan spec_sha does not match the target" plan-stale-draft
      fi
    fi
    if [ "$status" = stale ] && [ "$spec_sha" = "$target_sha" ]; then
      warn "$rel" 1 "plan is marked stale but spec_sha matches" plan-not-stale
    fi
  done < <(find "$ROOT/plans" -maxdepth 1 -type f -name '*.md' -print0 | sort -z)
}

check_changes() {
  [ -d "$ROOT/changes" ] || return 0
  local f rel id kind target status result bump risk compat base_version base_sha psha actual target_status target_sha begins ends
  while IFS= read -r -d '' f; do
    rel=${f#"$ROOT"/}
    id=$(fm_value "$f" id); kind=$(fm_value "$f" kind)
    target=$(fm_value "$f" target); status=$(fm_value "$f" status)
    result=$(fm_value "$f" result_status); bump=$(fm_value "$f" bump)
    risk=$(fm_value "$f" risk); compat=$(fm_value "$f" compatibility)
    base_version=$(fm_value "$f" base_version); base_sha=$(fm_value "$f" base_sha)
    [ "$id" = "$(basename "$f" .md)" ] || fail "$rel" 1 "CHG id '$id' does not match filename" chg-id
    printf '%s' "$id" | grep -qE '^CHG-[0-9]{8}-[0-9a-f]{8}-.+$' || fail "$rel" 1 "CHG id must be CHG-<YYYYMMDD>-<8hex>-<target>" chg-id-format
    [ "$kind" = change ] || fail "$rel" 1 "kind must be 'change'" chg-kind
    case "$status" in proposed|released) ;; *) fail "$rel" 1 "status must be proposed or released" chg-status ;; esac
    case "$result" in approved|deprecated) ;; *) fail "$rel" 1 "result_status must be approved or deprecated" chg-result ;; esac
    case "$bump" in patch|minor|major) ;; *) fail "$rel" 1 "bump must be patch, minor, or major" chg-bump ;; esac
    case "$risk" in low|medium|high) ;; *) fail "$rel" 1 "risk must be low, medium, or high" chg-risk ;; esac
    case "$compat" in backward|additive|breaking) ;; *) fail "$rel" 1 "compatibility must be backward, additive, or breaking" chg-compat ;; esac
    grep -qE '^notified:' "$f" || fail "$rel" 1 "missing notified array" chg-notified
    begins=$(grep -cE '^<!-- BEGIN PROPOSED BODY -->[[:space:]]*$' "$f")
    ends=$(grep -cE '^<!-- END PROPOSED BODY -->[[:space:]]*$' "$f")
    { [ "$begins" -eq 1 ] && [ "$ends" -eq 1 ]; } || fail "$rel" 1 "need exactly one proposed-body marker pair" chg-markers
    psha=$(fm_value "$f" proposal_sha); actual=$(proposal_hash "$f")
    { [ -n "$psha" ] && [ "$psha" = "$actual" ]; } || fail "$rel" 1 "proposal_sha does not match the proposed body" chg-proposal-sha
    if [ "$status" = proposed ]; then
      [ -n "$target" ] || { fail "$rel" 1 "missing target" chg-fields; continue; }
      target_status=$(spec_field "$target" 3)
      [ "$target_status" = approved ] || fail "$rel" 1 "CHG target '$target' is not an approved baseline" chg-target
      target_sha=$(spec_field "$target" 7)
      [ "$base_sha" = "$target_sha" ] || fail "$rel" 1 "base_sha does not match the target's approved_sha" chg-base-sha
      [ "$base_version" = "$(spec_field "$target" 5)" ] || fail "$rel" 1 "base_version does not match the target's version" chg-base-version
    fi
    if [ "$status" = released ]; then
      grep -qE 'sha256:[0-9a-f]{12}' "$f" || fail "$rel" 1 "released change has no approval echo (sha256:<12hex>)" chg-echo
    fi
  done < <(find "$ROOT/changes" -type f -name '*.md' -print0 | sort -z)
}

check_all() {
  local specs=0 f rel
  REQ_TMP=$(mktemp); ID_TMP=$(mktemp); SPEC_MAP=$(mktemp); LINK_TMP=$(mktemp)
  trap 'rm -f "$REQ_TMP" "$ID_TMP" "$SPEC_MAP" "$LINK_TMP"' EXIT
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
  check_links
  check_plans
  check_changes
  echo "checked $specs spec(s): $blocks block(s), $warnings warning(s)"
  echo "note: tables, approval contents beyond the presence of an echo, and proposal semantics are not checked; apply the checklist by hand."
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
