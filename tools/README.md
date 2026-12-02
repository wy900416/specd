# specd shell linter

A small, optional Bash linter for the mechanical subset of `SPEC.md`. Markdown
is still the source of truth: it reads specs, plans, and change records and never
rewrites one, approves a baseline, or judges product truth. It needs only Bash,
`awk`, and a SHA-256 tool.

```bash
# Canonical hash (the same filter as SPEC.md §8)
bash tools/check.sh hash specs/system/url-shortener.md

# Hash the proposed body in a CHG
bash tools/check.sh hash changes/CHG-20261130-a1b2c3d4-orders.md --proposal

# Check all specs, plans, and changes under <root>
bash tools/check.sh check --root .
```

Exit codes: `0` no blocks, `1` at least one block, `2` usage or missing
`sha256sum`/`shasum`.

## What it checks

- frontmatter: closed block, `id`/filename, lower-kebab id, kind, status/stage,
  version rules;
- required sections: `Source`, `Context`, `Requirements` (except `adr`),
  `Assumptions`, `Agent Decisions`, `Conflicts`; `Acceptance` for `system`;
  `Validation` for `validated`;
- `### REQ-` headings whose prefix is the spec `id` uppercased, with no duplicate
  ids within or across specs;
- duplicate spec ids across `specs/` (unique ids are what make the REQ prefix
  collision-free);
- links: `rel` is known, the target exists (or is an absolute URL), no self-link,
  and no duplicate `(spec, rel, target)` triple;
- plans: `plan`, `spec`, `spec_sha`, and `status` are present; the target exists
  and is validated/approved; a `ready` or `done` plan's `spec_sha` matches the
  target's canonical hash;
- changes: CHG id format and filename, `kind: change`, enum fields, a `notified`
  array, one proposed-body marker pair, `proposal_sha` matches the body, and a
  `proposed` CHG's target is an approved baseline with matching `base_version`
  and `base_sha`;
- validation markers, `END` last, `Result: pass`, `At`, `Checklist`, and the
  canonical hash against `validated_sha` / `approved_sha`, with the validation
  block inside the hashed content;
- approved specs must not carry a validation block, and must record `approved_by`
  and `approved_at`;
- a released CHG contains an approval echo (`sha256:<12hex>`); the agent writes
  it after the user echoes the hash (`SPEC.md` §7). This is a presence check: the
  value is not matched to a spec or to `approved_sha`.

## What it does not check

- full YAML/tables: `approvals`/`notified` entry contents, `spec` overrides,
  assumption/decision/conflict cells;
- kind-required edges beyond what `links` states, or the direction policy for
  draft/validated links;
- plan file maps, work tracks, DAG, disjoint files, or test-strategy coverage;
- CHG impact, compatibility, migration, rollback, or the evidence behind a
  notification;
- acceptance `Maps to` completeness;
- `## Source` dates, `repo:`/`global-skill:` evidence, placeholders, BOM/CRLF,
  security patterns;
- the per-section verdicts in `Checks` are hashed but not verified: a record can
  claim `§1 pass` and still match its own hash. Only an edit made after the hash
  was written is caught;
- whether an approval echo came from a real user, which approval it belongs to,
  or that it matches the target's `approved_sha`: any `sha256:<12hex>` in a
  released CHG satisfies the check, and the chat is invisible.
- semantics: whether a requirement is right, whether a `Then` is observable,
  whether the user accepts the result.

The linter targets Linux/GNU coreutils; it uses `sort -z` so multi-spec output is
stable. On BSD/macOS `sort`, switch to newline-separated `find | sort` (and quote
the paths accordingly).

It is a linter, not a gate. The output says this on every run so nobody mistakes
green for a full validation.

## Tests and CI

```bash
bash tools/tests/test_check.sh
```

The test builds a valid spec, a broken spec (missing owner, duplicate `REQ-`), a
bad link, a stale plan, and a CHG with a tampered proposed body, then asserts the
linter passes the good fixtures and blocks each bad one. The test also covers the
id, hash, and validation-record rules. [`.github/workflows/specd.yml`](../.github/workflows/specd.yml)
runs the test, the repository check, and `check --root examples/url-shortener` on
push and pull request.

## No shell?

Use the `spec-validate-manual` skill in `.agents/skills/`. It applies the checks
by hand and uses a shell hash when available; if no hash can be computed, it
writes a blocked record instead of claiming a pass.
