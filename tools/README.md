# specd checker

[`specd.py`](specd.py) is the required checker and context tool. It reads SLF
records (`specs/system/<id>.slf`), plan front-matter, and change envelopes; it
never rewrites a spec, approves a baseline, or judges product truth.

```bash
python3 tools/specd.py check --root .              # specs, plans, changes
python3 tools/specd.py check --root . --allow-empty # explicit empty-seed exception
python3 tools/specd.py check specs/system/x.slf    # one spec
python3 tools/specd.py hash specs/system/x.slf     # canonical hash
python3 tools/specd.py ctx <spec> --req REQ-...    # one requirement + context
python3 tools/specd.py ctx <spec> --format card    # labelled lines
python3 tools/specd.py render <spec>               # Markdown for audit
python3 tools/specd.py render <spec> > view.md
python3 tools/specd.py render --check view.md      # 0 current, 1 stale/tampered, 2 unusable
python3 tools/specd.py digest --root .             # digest/2 record manifest
python3 tools/specd.py digest --root . --baseline old.digest  # record/field diff
python3 tools/specd.py digest --risks --root .     # high-risk / agent-only assumptions
python3 tools/specd.py index .                     # one line per spec
```

It needs Python 3.10+ and no packages. Exit codes: `0` no blocks or no change,
`1` at least one block or a view/digest difference, `2` usage, parse, missing
view source, an unusable baseline, or an empty root.

`check` refuses a root that has no specs. A mistyped `--root` must fail the CI
gate, not pass it. The only exception is the explicit `--allow-empty`; it prints
`note: no spec found (allowed by --allow-empty)` and is for a seed or a
deliberately empty CI root. A `.slf` file without a `spec` record still blocks
under that flag, even when it is the only file under `specs/`.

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
marker. The card form is plain text and leads with a short hash a human can
compare; the full hash is at the end of the same line. The render form keeps the
full hash for `--check`.

```text
ctx --format card:  specd-view sha:<12hex> spec=<id> status=<stage>/<status> source=<path> sha256:<64hex>
ctx (slf):          # specd-view sha256:<64hex> spec=<id> status=<stage>/<status> source=<path>
render:             > specd-view sha256:<64hex> spec=<id> status=<stage>/<status> source=<path>
```

`source` is relative to the nearest repository root: the nearest ancestor with
`.git`, or, if none, the nearest ancestor with `specs/`. If neither exists, the
view stores an absolute path and warns on stderr. `render --check` resolves the
recorded path from the view file's root, so a committed view survives a machine
or checkout move.

`render --check <view.md>` reads the marker, resolves the recorded source,
recomputes the canonical hash, and compares the body with a fresh render. It
returns `0` for a current view, `1` for a stale or tampered view, and `2` when
the marker, source, or parse is unusable. Regenerate the view after a spec
change; do not edit it.

`ctx --format card` has an explicit card for every record type. There is no raw
SLF fallback: a new record type without a card is a tool error, not a record
that silently leaks onto a human-facing card.

## Digest

`digest` is deterministic and record-level. Each body line is one canonical SLF
record, tab-separated from its spec id; `hash` records are excluded because the
other records derive them. The aggregate is SHA-256 over the sorted
`(spec-id, rec_line)` lines, so the same store produces the same bytes.

```text
digest/2 sha256:<aggregate> specs:<n>
<id><TAB><rec_line>
```

Save that output as a baseline and compare later:

```bash
python3 tools/specd.py digest --root . > .specd.digest
python3 tools/specd.py digest --root . --baseline .specd.digest
```

`--baseline` reports record-level changes:

```text
~ req REQ-URL-SHORTENER-001  then: "the response contains a short code" -> "the response contains a code"
+ req REQ-URL-SHORTENER-900  Cancel a link
- asm ASM-002  Only http and https URLs are accepted
+ spec new-spec (new file)
- spec old-spec (deleted)
~ val (revalidated)  [url-shortener]
```

Identity is `(spec-id, record type, record id)`; a changed record is compared
field by field, and `val` is compressed to one line instead of one line per
check. A whole new or deleted spec is reported at file level, not as a stream of
records. The exact result is `0` unchanged, `1` differences, `2` unusable
baseline or store. `1` means "there are differences", not "the command failed";
do not blanket-swallow it with `|| true` in CI.

Old `digest/1` baselines (one hash per spec) are rejected with exit `2` and a
regenerate hint; the tool never guesses what changed.

`digest --risks` is a read-only lens over the current store. It lists every
`asm` whose `risk` is `high` or whose `conf` starts with `agent`, ordered with
`high` first and then by spec id:

```text
high  asm ASM-003  Any team member may create a short link  (agent, reopen: before production)  [url-shortener]
agent asm ASM-004  Sessions are not persisted              (agent, reopen: before production)  [url-shortener]
```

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
`--allow-empty`, orphan spec files, complete card coverage, portable view
provenance, `render --check`, record/field-level `digest` diffs, v1 baseline
rejection, and `--risks`. CI runs the test, the explicit
`check --root . --allow-empty`, and the worked example on push and pull request.

## No Python?

Apply `checklists/validate.md` by hand and write a blocked record; never claim a
hash you did not compute.
