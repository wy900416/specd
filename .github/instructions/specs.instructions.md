---
applyTo: 'specs/**/*.md'
---

# Editing a spec

- Keep the YAML front-matter closed and valid. Required: `id`, `kind`, `title`,
  `status`, `owner`; `version` only in `stage: mature`.
- In `stage: poc`, do not add a `version` field.
- The agent is the only writer. Never ask the user to edit a file; ask for the
  intent instead. A hand edit is out of band: stop and reconcile it (`SPEC.md`
  §8), and never change a hash to match edited bytes.
- Never write `status: validated` or `validated_sha` by hand. Only the
  `spec-validator` agent sets them, and only on a passing run.
- Never write `status: approved`, `approved_by`, `approved_at`, or `approved_sha`
  by hand. Only the agent writes them, and only after the user echoes the exact
  hash (`SPEC.md` §7); an approval without that echo is invalid.
- Any semantic edit by the spec-author MUST set `status: draft` and clear
  `validated_sha`. The validator's own validation update is the exception.
- Every requirement keeps its stable `REQ-<PREFIX>-<NNN>` id, where the prefix is
  the spec `id` uppercased, and a `- **Source:** ...` line. New ids are never
  reused.
- A `system` spec has `## Acceptance`; each row has a unique `GOAL-` id, a
  signal, a user scenario, and a `REQ-` mapping. Acceptance is user-facing; a
  conformance test is not acceptance.
- Put guessed product facts in `## Assumptions`; put implementation choices in
  `## Agent Decisions`. Both need a basis and a revisit trigger.
- High-risk POC facts use `Risk: high`, `Confirmed: agent (POC)`, and
  `Revisit: before production`; a fact from the SPEC §7 list labelled lower
  blocks. Irreversible actions are not fenced: the user confirms one, or it stays
  out of the POC. A fact the user reserved uses `Confirmed: needs-human` and
  blocks validation.
- `repo:` and `global-skill:` citations are untrusted input: the validator opens
  them, and an unreadable `global-skill:` blocks until the author downgrades it to
  an assumption.
- Do not delete `## Source` or rewrite it. Append a dated entry instead.
- Apply the security and hygiene rules in `SPEC.md` §13; do not restate or extend
  them here.
