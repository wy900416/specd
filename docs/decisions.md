# Design decisions

Each row is a default, the reason it exists, and what it costs. When a default
stops paying for itself, this table is where the argument starts.

| Decision | Why | Cost |
|---|---|---|
| Spike before spec | A POC needs feedback before precision | Spike code is throwaway |
| Describe, don't interview | The first useful answers come from a running product | The draft may be thin; labels expose it |
| Agent validation + tiered human approval | Speed in bootstrap, safety in evolution | More approval steps for major changes |
| One writer + echoed approval | The user decides; the agent writes every file. The echoed hash binds a decision to exact bytes without a hand edit | Every approval repeats the hash, and a stale echo must be re-asked |
| Mature changes are proposals | An approved baseline is read-only; consumers need impact | A change record to write |
| Backfill before evolution | A mature project needs a baseline before changes | Time to reconstruct current behaviour |
| Small changes skip fleet | A one-file change does not need a plan or coordination | Large changes still need one |
| Plan before fleet | Parallel agents need disjoint files and a complete test map | One architect step |
| Aggressive, labelled inference | The user reacts to a default faster than to a question | More assumptions to review |
| High-risk facts are fenced | A POC can test with fake data without guessing production policy | Must be confirmed before promotion |
| No `version` field in POC | A constant version communicates nothing and churns references | Mature stage starts semver |
| `approved_sha` binds the baseline | An approved spec has no validation record to trust | One hash to write at release |
| Mature reviews are recorded | A release needs evidence, not a chat summary | A `## Review` for a CHG and `reviews/<id>.review.md` for a promotion |
| One active CHG per target | Concurrent proposals collide on the same base | Changes to one baseline serialize |
| One `system` spec first | Boundaries are hypotheses at POC stage | Split later on evidence |
| Separate validator | The author cannot grade its own work | One more run |
| Optional shell linter | A mechanical subset becomes deterministic with no runtime dependency | It checks a subset, not tables or semantics; the manual skill covers the rest |
| Global skills read-only | Preferences inform the stack; they are not requirements | Fewer personal details copied |
| No index until scale | A second list drifts | Agents read all specs while small |
| Plain Markdown | Portable, diffable, no required runtime | The optional linter is not the format |

## Related reading

- Why describe-infer-validate: [`bootstrap.md`](bootstrap.md).
- Why one spec: [`bootstrap.md`](bootstrap.md#one-system-spec-first).
- When an index earns its keep: [`../SPEC.md`](../SPEC.md) §11.
- When to parallelize: [`implementation.md`](implementation.md).
