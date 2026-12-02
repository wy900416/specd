# specd checker

[`specd.py`](specd.py) is the required checker and context tool. It reads SLF
records (`specs/system/<id>.slf`), plan front-matter, and change envelopes; it
never rewrites a spec, approves a baseline, or judges product truth.

```bash
python3 tools/specd.py check --root .              # specs, plans, changes
python3 tools/specd.py check specs/system/x.slf    # one spec
python3 tools/specd.py hash specs/system/x.slf     # canonical hash
python3 tools/specd.py ctx <spec> --req REQ-...    # one requirement + context
python3 tools/specd.py ctx <spec> --format card    # labelled lines
python3 tools/specd.py render <spec>               # Markdown for audit
python3 tools/specd.py index .                     # one line per spec
```

It needs Python 3.10+ and no packages. Exit codes: `0` no blocks, `1` at least
one block, `2` usage or parse error.

## What it checks

- the `schema|specd/1` line, the record types, and the field count per type;
- one `spec` record; `kind: system`; `stage`/`status`/`version` rules;
- `src`, `ctx`, at least one `goal` and one `req`; `REQ-<ID>-NNN` prefixes and
  unique ids; `goal.maps` targets and coverage;
- `asm` basis/risk/conf/revisit; high-risk fences; open `conf`; `link` rel/target;
- `val` fields and the hash on `validated`; one `approval` and the hash on
  `approved`; orphaned `val`/`hash` on a non-validated spec; approval records on
  a non-approved spec; a mature `1.0.0` baseline vs a `0.x` candidate;
- duplicate spec ids across files, self-links, and missing link targets;
- plans: required front-matter, target exists and is validated/approved, and a
  `ready`/`done` plan's `spec_sha` matches the spec's canonical hash;
- changes: the id, enum fields, `base_version`/`base_sha`, exactly one proposal
  block, `proposal_sha`, the proposal parsed and checked as a spec, and the
  target of a proposed CHG.

## What it does not check

- whether a requirement is right, whether a `th` is observable in the real
  system, or whether the user accepts the result;
- prose in the CHG envelope (impact, rollout, review) beyond the required
  front-matter and the proposal block;
- whether an approval echo came from a real user, which approval it belongs to,
  or that it equals `hash.approved`; the checker sees the recorded
  `sha256:<12hex>`;
- record semantics beyond the schema: a `checks` verdict is accepted as written;
- whether `specs/index.jsonl` is fresh (regenerate it with `index`).

## Tests and CI

```bash
python3 tools/tests/test_specd.py
```

The test builds a valid spec, an approved baseline, a plan, and a CHG, then
mutates a `req` id, the plan hash, and the proposal. CI runs the test, the
repository check, and the worked example on push and pull request.

## No Python?

Apply `checklists/validate.md` by hand and write a blocked record; never claim a
hash you did not compute.
