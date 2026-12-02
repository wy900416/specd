---
name: spec-review
description: "Mature-stage review of a spec or change proposal: cross-service consistency, impact, and version hygiene. Not the POC validation gate."
whenToUse: "A spec is being promoted to mature stage, a contract change needs cross-service impact review, or a change proposal is about to be released."
---
Read `agents/spec-validator.md` § "Mature review" for the procedure.
Read `mature/checklists/change.md` §5 for the gate.
Read `mature/SPEC.md` for the rules; the proposal is an SLF record set.
Write `## Review` into the CHG, or `reviews/<id>.review.md` for a promotion.
Do not approve or release; the user approves by echoing the hash.
