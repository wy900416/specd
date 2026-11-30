---
applyTo: 'specs/**/*.md'
---

# Editing a spec

- Keep the YAML front-matter closed and valid. Required: `id`, `kind`, `title`,
  `status`, `owner`; `version` only in `stage: mature`.
- In `stage: poc`, do not add a `version` field.
- Never write `status: validated` or `validated_sha` by hand. Only the
  `spec-validator` agent sets them, and only on a passing run.
- Never write `status: approved`, `approved_by`, `approved_at`, or `approved_sha`
  by hand. A human promotion or release sets them.
- Any semantic edit by a writer, gap-filler, or human MUST set `status: draft` and
  clear `validated_sha`. The validator's own validation update is the exception.
- Every requirement keeps its stable `REQ-<PREFIX>-<NNN>` id and a
  `- **Source:** ...` line. New ids are never reused.
- A `system` spec has `## Acceptance`; each row has a unique `GOAL-` id, a
  signal, a user scenario, and a `REQ-` mapping. Acceptance is user-facing; a
  conformance test is not acceptance.
- Put guessed product facts in `## Assumptions`; put implementation choices in
  `## Agent Decisions`. Both need a basis and a revisit trigger.
- High-risk POC assumptions use `Risk: high`, `Confirmed: agent (POC)`, and
  `Revisit: before production`. A fact the user reserved uses
  `Confirmed: needs-human` and blocks validation.
- Do not delete `## Source` or rewrite it. Append a dated entry instead.
- Apply the security and hygiene rules in `SPEC.md` §13; do not restate or extend
  them here.
