# Templates

The seed has **one POC kind**, `system`, plus the plan and spike forms. The mature
change template lives in [`../mature/templates/change.md`](../mature/templates/change.md).

| Template | Use |
|---|---|
| `spec.slf` | The bootstrap default: records for one system boundary. |
| `spike.md` | Timeboxed demo log: hypothesis, demo contract, feedback, decision. |
| `plan.md` | Implementation plan from the builder: architecture, file map, tracks, test strategy. |

`spec.slf` is a skeleton: replace every `<...>` placeholder. The validator adds the
`val` and `hash` records on first validation; templates ship no hash. See
[`../SPEC.md`](../SPEC.md) §3 for the record schema.
