# specd shell linter

A small, optional Bash linter for the mechanical subset of `SPEC.md`. Markdown
is still the source of truth: it reads specs and never rewrites one, approves a
baseline, or judges product truth. It needs only Bash, `awk`, and a SHA-256 tool.

```bash
# Canonical hash (the same filter as SPEC.md §8)
bash tools/check.sh hash specs/system/url-shortener.md

# Hash the proposed body in a CHG
bash tools/check.sh hash changes/CHG-20261130-a1b2c3d4-orders.md --proposal

# Check all specs under <root>/specs
bash tools/check.sh check --root .
```

Exit codes: `0` no blocks, `1` at least one block, `2` usage or missing
`sha256sum`/`shasum`.

## What it checks

- frontmatter: closed block, `id`/filename, kind, status/stage, version rules;
- required sections: `Source`, `Context`, `Requirements` (except `adr`),
  `Assumptions`, `Agent Decisions`, `Conflicts`; `Acceptance` for `system`;
  `Validation` for `validated`;
- `### REQ-` headings whose prefix is the spec `id` uppercased, with no duplicate
  ids within or across specs;
- duplicate spec ids across `specs/` (unique ids are what make the REQ prefix
  collision-free);
- validation markers, `END` last, `Result: pass`, `At`, `Checklist`, and the
  canonical hash against `validated_sha` / `approved_sha`, with the validation
  block inside the hashed content;
- approved specs must not carry a validation block.

## What it does not check

- full YAML: `links`, `approvals`, `spec` overrides, tables;
- link targets, kind-required edges, the spec graph;
- acceptance `Maps to` completeness, assumption/decision/conflict table cells;
- `## Source` dates, `repo:` evidence, placeholders, BOM/CRLF, security patterns;
- plans and changes (use `hash --proposal` for the CHG body and the manual
  skill for the rest);
- the per-section verdicts in `Checks` are hashed but not verified: a record can
  claim `§1 pass` and still match its own hash. Only an edit made after the hash
  was written is caught;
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

The test builds a valid spec and a deliberately broken spec (missing owner,
duplicate `REQ-`), then asserts the linter passes one and blocks the other.
[`.github/workflows/specd.yml`](../.github/workflows/specd.yml) runs the test and
the repository check on push and pull request.

## No shell?

Use the `spec-validate-manual` skill in `.agents/skills/`. It applies the checks
by hand and uses a shell hash when available; if no hash can be computed, it
writes a blocked record instead of claiming a pass.
