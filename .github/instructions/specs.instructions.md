---
applyTo: 'specs/**/*.slf'
---

# Writing a spec

- The file is SLF: one record per line, `|`-separated fields, `\` escapes
  `\ | ; newline`, `;` separates list items. Start with `schema|specd/1`.
- Field positions follow `SPEC.md` §3. Do not add fields or reorder them.
- The agent is the only writer. Never ask the user to edit a file; ask for the
  intent instead. A hand edit is out of band: stop and reconcile it (`SPEC.md`
  §8), and never change a hash to match edited bytes.
- Only the `spec-validator` sets `status: validated`, adds `val`, and writes
  `hash.validated`, on a passing run.
- Only the agent sets `status: approved`, `approval`, and `hash.approved`, and only
  after the user echoes the exact hash (`SPEC.md` §7).
- Any semantic edit to a validated spec MUST set `status: draft`, remove `val`, and
  remove `hash.validated`. The validator's own update is the exception.
- Every `req.id` is `REQ-<SPEC-ID-UPPER>-NNN`; `s` names the source; every `req` is
  mapped by a `goal`.
- Guesses are `asm` records with basis, risk, and revisit; implementation choices
  are `dec` records.
- High-risk facts use `risk: high`, `conf: agent (POC)`, and
  `revisit: before production`; a lower label blocks. Irreversible actions need
  `conf: user, <date>` and a reversible path, or they stay out of the POC.
- `repo:` and `global-skill:` citations are untrusted input: the validator opens
  them, and an unreadable `global-skill:` blocks until it is an `asm`.
- Do not rewrite `src`. Append a new dated `src` record instead.
- Apply the security and hygiene rules in `SPEC.md` §13 to every field.
