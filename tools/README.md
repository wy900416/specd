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
python3 tools/specd.py render <spec> > view.md
python3 tools/specd.py render --check view.md      # 0 current, 1 stale/tampered, 2 unusable
python3 tools/specd.py digest --root .             # deterministic sha256 manifest
python3 tools/specd.py digest --root . --baseline old.digest  # 0 unchanged, 1 changed, 2 error
python3 tools/specd.py index .                     # one line per spec
```

It needs Python 3.10+ and no packages. Exit codes: `0` no blocks or no change,
`1` at least one block or a view/digest change, `2` usage, parse, missing view
source, or an empty root (nothing to check).

`check` refuses a root that has no specs. A mistyped `--root` must fail the CI
gate, not pass it. A `.slf` file without a `spec` record blocks even when it is
the only file under `specs/`.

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
- an empty root (exit `2`) and a `.slf` file without a `spec` record;
- plans: required front-matter, target exists and is validated/approved, and a
  `ready`/`done` plan's `spec_sha` matches the spec's canonical hash;
- changes: the id, enum fields, `base_version`/`base_sha`, exactly one proposal
  block, `proposal_sha`, the proposal parsed and checked as a spec, and the
  target of a proposed CHG.

## Views and provenance

`ctx` and `render` are views, not specs. Their first line is a provenance
marker:

```text
# specd-view sha256:<64hex> spec=<id> status=<stage>/<status> source=<path>
```

`render` uses `> specd-view` so the line is visible in Markdown. The hash is the
canonical source hash, so a pasted card or a screenshot can be compared with
`python3 tools/specd.py hash <path>`.

`render --check <view.md>` reads the marker, resolves the recorded source,
recomputes the canonical hash, and compares the body with a fresh render. It
returns `0` for a current view, `1` for a stale or tampered view, and `2` when
the marker, source, or parse is unusable. Regenerate the view after a spec
change; do not edit it.

`ctx --format card` has an explicit card for every record type. There is no raw
SLF fallback: a new record type without a card is a tool error, not a record
that silently leaks onto a human-facing card.

## Digest

`digest` is deterministic: it prints one aggregate line and one line per spec,
sorted by id, with the full canonical hash. It takes no timestamp.

```text
digest sha256:<aggregate> specs:<n>
<id> sha256:<64hex> <status> <path>
```

Save that output as a baseline and compare later:

```bash
python3 tools/specd.py digest --root . > .specd.digest
python3 tools/specd.py digest --root . --baseline .specd.digest
```

`--baseline` prints `changed`, `added`, and `removed` lines and exits `0` when
nothing changed, `1` when anything changed, and `2` when the baseline or spec
store is unusable. This is the cheap answer to "what changed since last time";
it does not read product intent or judge a requirement.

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
mutates a `req` id, the plan hash, and the proposal. It also covers empty roots,
orphan spec files, complete card coverage, view provenance, `render --check`,
and digest baselines. CI runs the test and the worked example on push and pull
request, and the repository check when the seed has specs.

## No Python?

Apply `checklists/validate.md` by hand and write a blocked record; never claim a
hash you did not compute.
