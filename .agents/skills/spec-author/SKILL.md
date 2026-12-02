---
name: spec-author
description: "Turn a product description into a specd draft (SLF records), then infer and label the gaps. Use before the independent validation gate."
whenToUse: "A new spec or a draft that needs gap-fill; a mature change proposal; a backfill; the validator runs separately."
---
Read `agents/spec-author.md` for the procedure (POC, change mode, backfill mode).
Read `SPEC.md` §3 for the record schema and escaping.
Read `templates/spec.slf` for the skeleton.
Read `checklists/validate.md` for what the validator will check.
The user never edits a file: you write the records, and record their decisions.
