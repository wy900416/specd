# Spike: JSONL spec IR

A throwaway prototype, not the adopted format. It tests one hypothesis: **if the
agent never hands a spec to a human, a record store beats prose Markdown on agent
efficiency** — reading one requirement, editing one line, and validating
mechanically.

```text
specd.py                  ~350-line Python tool (schema, check, hash, ctx, cards, render, index)
specs/url-shortener.jsonl the worked example as 15 records
specs/url-shortener.pipe  the same records in a dense pipe encoding, for comparison
```

## Run

```bash
cd prototype/spec-ir
python3 specd.py check specs/url-shortener.jsonl     # schema + refs + hash
python3 specd.py hash  specs/url-shortener.jsonl     # canonical hash
python3 specd.py ctx   specs/url-shortener.jsonl --req REQ-URL-SHORTENER-001 --format card
python3 specd.py render specs/url-shortener.jsonl    # Markdown, for audit only
python3 specd.py index specs                         # one line per spec
```

A record is one line:

```jsonl
{"t":"req","id":"REQ-URL-SHORTENER-001","title":"Create a short code","p":"must","s":"user","g":"an absolute http or https URL","w":"the team member shortens it","th":"the response contains a short code"}
```

The canonical hash sorts records by `(t, id)`, serializes each with sorted keys,
and hashes the result; the `hash` record is excluded, so reordering or formatting
never changes it.

## Measured (same example, same content)

Approximate tokens are `chars / 4`; they track relative size, not a tokenizer.

| View | chars | words | ~tokens |
|---|---:|---:|---:|
| Markdown spec, whole | 3,396 | 579 | 849 |
| JSONL, whole | 3,771 | 430 | 943 |
| Dense card, whole (`ctx --format card`) | 1,831 | 306 | 458 |
| JSONL scoped to one `REQ` (`ctx --req`) | 1,165 | 141 | 291 |
| Dense card scoped to one `REQ` | 714 | 117 | 179 |
| Markdown, one `REQ` block only | 223 | 35 | 56 |

## Findings

1. **Whole-file JSONL is not smaller.** It is 11% larger than Markdown because the
   keys repeat. Do not store records for raw token size.
2. **The Win is scoped reading.** One requirement with its spec/context/goal is
   714 chars as a card versus 3,396 for the whole Markdown: ~4.8x less. The agent
   never needs the validation block or the other records to change one `Then`.
3. **Cards beat JSONL for reads** (~40% less). A two-tier design is the honest
   conclusion: store JSONL (safe, self-describing, line-addressable), read a
   generated dense card. If one format is mandatory, CSV/pipe is ~2x denser than
   JSONL but needs quoting/escaping rules and a fixed column layout.
4. **The mechanical win is larger than the token win.** `check` validates schema,
   `REQ` prefixes, goal coverage, fences, conflicts, and the hash in one pass;
   the model no longer needs to read the file to verify it.
5. **Edit locality.** One record is one line (~430 chars of JSONL) and the diff is
   one line. The canonical hash is still file-level in this prototype; record-level
   hashes (Merkle root) would make invalidation per record.
6. **Caveat.** The card view is a projection: it must be regenerated from the
   canonical store and never edited. Rendering Markdown for audit is a separate,
   non-canonical view.

Negative tests (both exit 1):

```text
block: req:7: id must be REQ-URL-SHORTENER-NNN
block: hash.validated does not match the canonical hash
block: validated spec needs a `val` record
```

## What adoption would change

- **Store:** `specs/system/<id>.jsonl` (one file per spec) plus a generated
  `specs/index.jsonl`; Markdown is rendered only for audit.
- **Rules:** `SPEC.md` gains a record schema section; front-matter, section
  headings, and the Markdown hash command are replaced by the canonical
  serializer. The constitution itself stays Markdown.
- **Tooling:** `tools/specd.py` replaces `tools/check.sh` for specs; the shell
  linter remains for plans and changes until those move too.
- **Roles:** author writes records, validator checks records, builder reads cards.
- **Mature lane:** a CHG should become a **record patch** (`set/add/del` ops)
  rather than a full Markdown body; that is a second design pass, not covered here.
- **Claims:** "plain Markdown, no runtime" is dropped; the tool is required.

## Open questions

1. JSONL + card projection, or a single dense CSV/pipe format?
2. One file per spec, or one file per record (better merge, more reads)?
3. Record-level hash: `sha256` per record + Merkle root, or file hash only?
4. Do plans and change records stay Markdown, or move to the same store?
5. How much prose survives? `ctx` and `why` are still free text; everything else
   is fields.

## Verdict

The hypothesis holds for **scoped reads and mechanical validation**, not for
whole-file size. If adopted, the agent should read cards, not the JSONL, and the
tool should enforce the schema so the model never re-reads a spec just to check it.
