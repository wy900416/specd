# specd checker

A small, optional Python checker for the mechanical rules in `SPEC.md`. Markdown
is still the source of truth: the checker reads specs, plans, and changes, and
never rewrites a requirement or approves a baseline.

Requires Python 3.10+ and PyYAML:

```bash
python3 -m pip install -r tools/requirements.txt
```

## Commands

```bash
# Check all specs plus plans/ and changes/ (default paths)
python3 tools/specd.py check --root .

# Check a specific plan or change; specs are always loaded for the id/link graph
python3 tools/specd.py check plans/url-shortener.md --root .

# Machine-readable output for an agent or CI
python3 tools/specd.py check --root . --json

# Fail on warnings too
python3 tools/specd.py check --root . --strict

# Canonical hash, or the hash of the proposed body in a CHG
python3 tools/specd.py hash specs/system/url-shortener.md
python3 tools/specd.py hash changes/CHG-20261130-001-orders.md --proposal
```

Exit codes: `0` no blocking findings, `1` at least one block (or warnings with
`--strict`), `2` usage, I/O, or missing dependency.

## What it checks

- frontmatter: closed YAML, required fields, `id`/filename, kind, status/stage,
  version rules, approved/validated fields, links shape;
- required sections, `## Source` date, `## Context`;
- requirements: ids, priority, source, Given/When/Then, duplicate ids, and
  `repo:<path>:<line>` evidence;
- acceptance: table shape, `GOAL-` ids, `Maps to` references;
- assumptions: columns, `needs-human`, high-risk fences, `Confirmed` values;
- decisions and conflicts: columns, revisit triggers, open conflicts, target
  existence;
- links: target existence, self-links, and kind-required edges;
- security: credentials, private addresses, active HTML, prompt-injection
  phrases, placeholders, BOM/CRLF;
- validation: markers, `END` last, `Result`, `At >= updated`, canonical hash;
- plans: required fields/sections, `spec_sha`, target status, test-strategy
  mapping, file-map overlap, open questions;
- changes: required fields, target approved baseline, `base_version`/`base_sha`,
  `proposal_sha`, proposed-body markers, bump/compatibility, approvals.

## What it does not check

- whether a requirement is the right product decision;
- whether a `Then` is observable in the real system (it only flags obvious weak
  wording);
- whether an assumption is true;
- whether an architecture is good, or whether a plan will work;
- whether the user accepts the result.

Those remain the validator's, verifier's, and user's job. The checker also cannot
make the validation record tamper-evident: the canonical hash excludes the
validation block by design (issue #1). Use the checker to make the mechanical
rules deterministic, not to claim product truth.

## Tests

```bash
python3 -m unittest discover -s tools/tests -v
```

The tests build temporary repositories and cover a valid spec, duplicate ids,
missing links, an open conflict, a stale hash, a plan hash mismatch, a CHG
proposal mismatch, and the CLI JSON contract.

## No Python?

Use the `spec-validate-manual` skill in `.agents/skills/`. It applies the same
checks by hand and uses the shell hash when available. If no shell is available,
it writes a blocked record instead of claiming a hash-bound pass.
