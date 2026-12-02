# Implementation: plan, then fleet

A validated spec (or an approved target with a released `CHG`) is not an
implementation plan. The architect designs the architecture and the parallel work
first.

## 1. Produce the plan

Ask the `architect` agent for the plan:

> Plan `specs/system/url-shortener.md`; do not implement yet.

The plan lives at `plans/<id>.md` and contains:

- **Decision:** build, build a slice, or wait;
- **Architecture** and data flow;
- **File map:** one owner per file;
- **Work tracks:** disjoint files, dependencies, done when;
- **Test strategy:** every in-scope `REQ-` and every acceptance criterion mapped
  to a test file;
- **Risks and fences** carried from the spec.

The plan is bound to the spec's canonical hash (`spec_sha`): copy `validated_sha`
for a validated spec or `approved_sha` for an approved baseline. If the spec
changes, the plan is `stale` and must be re-planned.

### Context pack

The architect also writes `.context/<id>.md` (the bounded context pack) when the
environment can keep it. Use the order in `SPEC.md` §12; do not duplicate it here.

1. **Resolve the target.** If the spec id is given, use it. Otherwise search
   `specs/**/*.md` front-matter for ids, kinds, titles, and summaries. If
   `specs/INDEX.md` exists and is fresh, use it as a shortcut; never treat it as
   the source of truth.
2. **Write the pack.** Put the target and its context in `.context/<id>.md` with a
   manifest at the bottom. A review may use `.context/<id>.review.md` as its
   working pack so it does not overwrite the implementation pack; the committed
   packet goes to the CHG's `## Review` or `reviews/<id>.review.md`.
3. **Check the warnings.** A `draft` is a hypothesis; `validated` is the current
   POC truth; an `approved` mature spec is the baseline, and a pending `CHG` means
   it is about to change. A fenced high-risk assumption is a warning; an unresolved
   conflict or `needs-human` fact means the spec is not ready to rely on.
   `TRUNCATED` means the body is partial.
4. **Widen only when needed.** Follow `depends-on` one more level, read a consumer,
   or read a named spec directly. Never assume omission means irrelevance.
5. **Cite.** Every claim cites `id@version#REQ-ID` in mature, or `id#REQ-ID` in POC.

Budget: about 8k characters for a narrow change, 12k for a normal implementation
task, and 20k for a cross-service review. Pinned and target content is never
truncated; mark omitted entries `TRUNCATED` with the path, and raise the budget if
pinned content alone exceeds it.

Never edit a spec from this path. Return a manifest, not the whole pack:

```md
## Context
- target: orders (validated), stage: poc
- included: security-baseline (pinned), orders, orders-api, commerce
- excluded: <ids and why>
- warnings: <draft / open conflict / high-risk / truncation>
- requirements in scope: REQ-ORDERS-001, REQ-ORDERS-002
- gaps: <what the pack does not answer>
```

## 2. Run the fleet

Say **implement**, or use `/fleet` in Copilot CLI. A single-track change can go
straight to the implementer; a multi-track plan uses one implementer per track plus
the verifier.

```text
/fleet Implement plans/url-shortener.md.

Tracks:
1. T1 core — src/shorten/**, tests/unit/shorten/** — @implementer.agent.md
2. T2 API — src/api/**, tests/api/** — @implementer.agent.md
3. V1 conformance — tests/conformance/shorten.test.ts — @verifier.agent.md

Run T1, T2, V1 in parallel; the files are disjoint.
If the plan has a setup track, run it first.
After all finish, run `pnpm test` and report each REQ as pass/fail/blocked.
```

Each track receives `.context/<id>.md` when it exists, plus its plan row. If the
pack is absent, the track uses the plan and the spec. The verifier gets the
`## Test Strategy` table as text, not the plan file.

## 3. What runs in parallel

- **Setup first:** dependencies, lockfile, shared config, schema, test config.
- **Implementation tracks and verifier test tracks in parallel.** Each owns
  disjoint files.
- **Tests run after both land.** The verifier writes from the spec and the
  `## Test Strategy` table, not from the implementation.
- **The verifier gets the Test Strategy table as text, not the plan file.** The
  plan also contains the architecture notes and file map it must not see.
- **The verifier never grades the implementer's own tests.**

## 4. Safe parallel work

The filesystem has no locking. If two agents write the same file, the last one wins
silently.

- **Implementation tracks**, one disjoint file set each.
- **Test tracks**, one test file or directory each.
- **Discovery scans** for a spec, one artifact each under `.context/<id>/`:
  repo profile, global-skill preferences, conflict scan, contract impact. One
  agent merges them into `.context/<id>.md` before implementation.
- **One spec per agent** for a multi-spec POC, with disjoint paths.

Do not parallelize:

- two agents editing the same source or test file;
- two agents editing `package.json`, a lockfile, `tsconfig`, or test config;
- the verifier reading the implementation while writing assertions;
- running tests before the implementation tracks finish;
- generating `specs/INDEX.md` while specs are being added;
- two agents writing the same `.context/<id>.md`;
- two change-analysts preparing a CHG for the same `target` and `base_version`;
- two architects re-planning the same spec in place.

A file outside the plan's file map is an out-of-band edit: stop and reconcile it
([`../SPEC.md`](../SPEC.md) §8), do not fold it into the current track.

## 5. Read the result

The verifier reports one row per in-scope `REQ-` and one row per acceptance
criterion: pass, fail, or blocked. Each failure is classified as a **code bug**, a
**spec ambiguity**, or a **harness issue**. The plan is `done` only when every
in-scope `REQ-` and acceptance test passes. That is still not user acceptance; the
user accepts the outcome at the first baseline.

## 6. When not to fleet

If the plan has only one track total, run the implementer, then the verifier.
Fleet is for disjoint work, not for a single file.

For a **mature single-track change**, skip the plan and the fleet: run the
implementer, then regression plus contract tests. The verifier reads the CHG's
`## Test Strategy`, not a plan. The plan is for new builds and multi-track
changes.

Every subagent is an independent model interaction. Use a fleet when the plan has
two or more file-disjoint tracks, the conformance tests split cleanly by file, or a
contract change needs parallel impact scans. Do not use it for one file, a draft
spec, or work without a plan.

## 7. Independence

The verifier must run in a context that did not write the draft or the
implementation. Give it the spec, its `## Acceptance`, and the `## Test Strategy`
table as text — not the plan file, the architecture notes, or a summary of what was
implemented. Give it its own test files and run it after the implementation lands.

The architect owns the plan; the orchestrator dispatches it. A plan can also be a
deliberate stop: ask the architect for the plan, read the decision and tracks, then
say implement.
