---
agent: agent
description: 'Generate specs/INDEX.md from the spec front-matter once the graph is large enough to need it.'
---

Generate `specs/INDEX.md` from the spec front-matter.

Follow `SPEC.md` §11 and `docs/index.md`.
Gate: the `docs/index.md` trigger; if it is not met, say so and stop.
Output: `specs/INDEX.md`, or why the trigger is not met.
