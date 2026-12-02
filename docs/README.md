# The specd manual

The [README](../README.md) has the pitch and the three lanes. This page is the
manual index: pick a reading path, or jump to a document.

## Terms

| Term | Meaning |
|---|---|
| `stage: poc` | The pre-baseline spec stage. No version field; the validator is the gate. |
| **spike** | An optional 90-minute demo lane. A spike is not a spec and its code is throwaway. |
| **bootstrap** | The lane that writes the first spec and the first implementation. |
| **evolution** | The lane for changing an approved (`stage: mature`) baseline. |
| **mature** | An approved baseline with consumers, a version, and tiered approvals. |
| **one writer** | The agent writes every file; the user describes, decides, accepts, and never hand-edits. A hand edit is out of band (SPEC §8). |
| **acceptance** | The user-facing criteria in `## Acceptance`; a green conformance test is not acceptance. |

## Reading paths

| You want to... | Read |
|---|---|
| See the whole loop | [`workflow.md`](workflow.md) — one end-to-end diagram |
| Start a new project | [`bootstrap.md`](bootstrap.md) → [`implementation.md`](implementation.md) |
| Change an approved baseline | [`../mature/README.md`](../mature/README.md) |
| Look up a role, skill, or surface | [`agents.md`](agents.md) |
| Fix a stuck flow | [`troubleshooting.md`](troubleshooting.md) |
| Understand a default | [`decisions.md`](decisions.md) |
| Know the required format | [`../SPEC.md`](../SPEC.md) — core normative |
| Know the mature rules | [`../mature/SPEC.md`](../mature/SPEC.md) — mature normative |

## Documents

| Document | What it covers |
|---|---|
| [`workflow.md`](workflow.md) | The complete loop: spike, bootstrap, evolution, and human gates |
| [`bootstrap.md`](bootstrap.md) | Describe, draft, infer, validate, accept, promote; one system spec first |
| [`implementation.md`](implementation.md) | Plan, fleet, verifier independence, when not to fleet |
| [`agents.md`](agents.md) | Roles, skills, surfaces, harness notes, global skills |
| [`troubleshooting.md`](troubleshooting.md) | Symptom → fix for common stalls |
| [`decisions.md`](decisions.md) | Why each default exists, and what it costs |

## Normative references

- [`../SPEC.md`](../SPEC.md) — core format and POC lifecycle.
- [`../mature/SPEC.md`](../mature/SPEC.md) — mature-stage rules.
- [`../AGENTS.md`](../AGENTS.md) — agent entry point and hard rules.
- [`../checklists/validate.md`](../checklists/validate.md) — bootstrap validation gate.

When they disagree: `SPEC.md` > `mature/SPEC.md` (mature rules) > checklists >
agent briefs > `README.md` and `docs/`. The list is at the top of `../SPEC.md`.

## Keeping this useful

- Keep a document to one job. If it starts covering two, split it and add a row
  here.
- This page lists documents; it does not restate them.
- When a document is added, renamed, or removed, update this page in the same
  change.
