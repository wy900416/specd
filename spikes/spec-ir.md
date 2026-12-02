# Spike: line-record spec storage

**Adopted** as T-034. The prototype under `prototype/spec-ir/` was removed after
the switch; the normative files are `SPEC.md` §3 and `tools/specd.py`.

## Hypothesis

If the agent never hands a spec to a human, a dense line-record store beats prose
Markdown on agent efficiency: read one record, edit one line, validate
mechanically.

## Format tested

SLF: one record per line, `|` fields, `\` escapes `\ | ; newline`, positional
schema, `;` lists, canonical hash over records sorted by `(type, id)`.

## Measured (same example, same content)

Tokens are `chars / 4`.

| View | chars | words | ~tokens |
|---|---:|---:|---:|
| Markdown spec, whole | 3,396 | 579 | 849 |
| JSONL, whole | 3,771 | 430 | 943 |
| **SLF, whole** | **1,951** | **231** | **488** |
| JSONL scoped to one `req` | 1,165 | 141 | 291 |
| **SLF scoped to one `req`** | **644** | **81** | **161** |
| Dense card scoped to one `req` | 641 | 115 | 160 |

## Findings

- SLF is 43% smaller than Markdown and 48% smaller than JSONL for the whole spec.
- One requirement with context is ~5.3x smaller than the whole Markdown.
- JSONL is self-describing but ~2x larger; SLF needs the schema in context.
- The mechanical win (schema, refs, hash, plans, changes) is larger than the token
  win; the agent stops re-reading a spec to verify it.

## Decision

Adopt SLF as the canonical store; Markdown is rendered for audit. The mature CHG
keeps a Markdown envelope with a full SLF proposal block; a record patch is T-035.
