---
name: spec-validate
description: "Independently validate a specd spec against checklists/validate.md and set status: validated only on a clean pass."
whenToUse: "A draft has been gap-filled, or a validated spec was edited and needs re-validation."
---
Read `agents/spec-validator.md` for the procedure.
Read `checklists/validate.md` for the gate.
Read `SPEC.md` §9 for the record and the hash.
Run `bash tools/check.sh check --root .` when a shell is available; without one,
apply the checklist by hand and write a blocked record.
