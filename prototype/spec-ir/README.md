# Spike: line-record spec storage

A throwaway prototype, not the adopted format. It tests one hypothesis: **if the
agent never hands a spec to a human, a dense line-record store beats prose Markdown
on agent efficiency** — read one record, edit one line, validate mechanically.

Two candidates, same 15 records:

- `specs/url-shortener.jsonl` — self-describing baseline (`specd.py`).
- `specs/url-shortener.slf` — **SLF**, a custom pipe-delimited format (`slf.py`).

## SLF (candidate canonical)

One record per physical line. Fields are separated by `|`; the first field is the
record type; field positions are fixed by the schema. `\` escapes `\`, `|`, `;`,
and newline (`\n`). A list is `;`-separated with `\;` escapes.

```text
schema|specd/1
spec|url-shortener|system|poc|validated||internal-tools|2026-12-02|URL Shortener|Short links for a small internal team.
req|REQ-URL-SHORTENER-001|Create a short code|must|user|an absolute http or https URL|the team member shortens it|the response contains a short code|
asm|ASM-003|Any team member may create a short link|The source names an internal team, not roles|high|agent (POC)|before production
```

| Type | Fields (after the type) |
|---|---|
| `schema` | `v` |
| `spec` | `id, kind, stage, status, version, owner, updated, title, summary` |
| `src` | `at, text` |
| `ctx` | `text, non_goals(;)` |
| `goal` | `id, signal, scenario, expect, maps(;)` |
| `req` | `id, title, p, s, g, w, th, tests(;)` |
| `asm` | `id, text, basis, risk, conf, revisit` |
| `dec` | `id, q, chosen, why, alt(;), rev, revisit` |
| `conf` | `id, other, conflict, options(;), resolution` |
| `link` | `rel, target` |
| `val` | `at, result, checklist, checks, findings(;)` |
| `hash` | `validated, approved` |
| `approval` | `role, name, at, scope, echo` |
| `notif` | `consumer, name, at, channel` |

The canonical hash sorts records by `(type, id)`, re-serializes each with the same
escaping, joins with `\n`, and hashes; the `hash` record is excluded.

## Run

```bash
cd prototype/spec-ir
python3 slf.py  check specs/url-shortener.slf
python3 slf.py  ctx   specs/url-shortener.slf --req REQ-URL-SHORTENER-001
python3 slf.py  ctx   specs/url-shortener.slf --req REQ-URL-SHORTENER-001 --format card
python3 slf.py  index specs
python3 specd.py check specs/url-shortener.jsonl     # the JSONL baseline
python3 specd.py render specs/url-shortener.jsonl    # Markdown for audit
```

A missing field shifts the positions; the checker reports the semantic damage:

```text
$ # delete the `title` field from one req line
block: req:7: missing `th`
block: req:7: p must be must, should, or may
block: req:7: s must be user, repo, global-skill, or agent (POC)
```

## Measured (same example, same content)

Tokens are `chars / 4`; they track relative size, not a tokenizer.

| View | chars | words | ~tokens |
|---|---:|---:|---:|
| Markdown spec, whole | 3,396 | 579 | 849 |
| JSONL, whole | 3,771 | 430 | 943 |
| **SLF, whole** | **1,951** | **231** | **488** |
| JSONL scoped to one `req` | 1,165 | 141 | 291 |
| **SLF scoped to one `req`** | **644** | **81** | **161** |
| Dense card scoped to one `req` | 641 | 115 | 160 |
| Markdown, one `REQ` block only | 223 | 35 | 56 |

## Findings

1. **SLF is the densest whole-spec form**: 1,951 chars vs 3,396 for Markdown
   (−43%) and 3,771 for JSONL (−48%). The win comes from dropping keys, headings,
   table borders, and the validation block.
2. **Scoped reads win the most**: one requirement with spec/context/goal is 644
   chars vs 3,396 for the whole Markdown — **~5.3x less**.
3. **Self-description vs density.** The card view is the same size as SLF scoped
   to one `req` but carries field names. SLF needs the schema in context; the card
   does not. Store SLF, read SLF when the schema is loaded, read cards when it is
   not.
4. **The mechanical win is larger than the token win.** `check` validates schema,
   `REQ` prefixes, goal coverage, fences, conflicts, and the hash in one pass. The
   model no longer reads a spec to verify it.
5. **Positional brittleness is real but cheap.** A missing field shifts the rest,
   and the checker names the broken record line. JSONL would self-describe instead,
   at ~2x the tokens.
6. **Edit locality.** One record is one line; the diff is one line. The hash is
   still file-level here; per-record hashes (Merkle root) would make invalidation
   per record.

## What adoption would change

- **Store:** `specs/system/<id>.slf` per spec; `specs/index.jsonl` generated
  (small, self-describing, not the canonical store).
- **Rules:** `SPEC.md` gains the SLF schema and escaping rules; front-matter,
  section headings, and the `awk` hash command are replaced by the serializer.
  The constitution itself stays Markdown.
- **Tooling:** one `tools/specd.py` (parse/check/hash/ctx/render/index) replaces
  `check.sh` for specs; the shell checker remains for plans and changes until they
  move too.
- **Roles:** author writes SLF records, validator checks records, builder reads
  cards or SLF.
- **Mature lane:** a `CHG` becomes a record patch (`set/add/del` ops) instead of a
  full Markdown body; that is a second design pass.
- **Claims:** "plain Markdown, no runtime" is dropped; the tool is required.

## Open questions

1. SLF (pipe + positional schema) or CSV with quoting? SLF is simpler to escape;
   CSV is a standard the model already knows.
2. Schema in `SPEC.md` only, or a `fields|...` legend record at the top of each
   file (self-describing, +~300 chars)?
3. One file per spec, or one file per record (better merge, more reads)?
4. Record-level hash: per-record SHA-256 + Merkle root, or file hash only?
5. Do plans and change records stay Markdown, or move to the same store?
6. How much prose survives? `ctx` and `why` are still free text.

## Verdict

The hypothesis holds: a dense line format is ~2x smaller than JSONL and ~1.7x
smaller than Markdown for the whole spec, and ~5x smaller for one requirement. The
cost is a positional schema and escaping, which the checker enforces. If adopted,
store SLF, render Markdown only for audit, and use cards when the schema is not in
context.
