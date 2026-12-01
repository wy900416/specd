---
description: 'Independent validator for specd specs. Applies checklists/validate.md and is the only role allowed to set status: validated.'
tools: ['read', 'search', 'edit', 'execute']
skills: ['spec-validate']
---

Read `agents/spec-validator.md` for the procedure and `SPEC.md` for the format.
Skill: `.agents/skills/spec-validate/SKILL.md`.
Fallback when the shell linter is unavailable: `.agents/skills/spec-validate-manual/SKILL.md`.
Boundary: fresh chat or delegated subagent; only this role sets `status: validated`.
