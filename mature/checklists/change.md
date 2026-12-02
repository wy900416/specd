# Change checklist

The `spec-author` prepares sections 1-3; the `spec-validator` completes sections
4-5 (proposal validation, then review in a fresh context); the user decides the
approvals; the agent records them and releases. Section 8 is verified after
release and is not a precondition.

## 1. Preconditions

- [ ] The target is `stage: mature`, `status: approved`. **block**
- [ ] `base_version` equals the target's current `version`. **block**
- [ ] `base_sha` equals the target's `approved_sha`. **block**
- [ ] The target has no validation block. **block**
- [ ] The change has `id`, `kind: change`, `title`, `target`, `base_version`,
      `base_sha`, `bump`, `risk`, `compatibility`, `result_status`,
      `status: proposed`, `owner`, `consumers`, `approvals`, `notified`, and
      `proposal_sha`. **block**
- [ ] `result_status` is `approved` or `deprecated`. **block**
- [ ] No other `status: proposed` CHG targets the same `target` and
      `base_version`. **block**

## 2. Impact and compatibility

- [ ] Every direct consumer is named with its owner. **block**
- [ ] Each consumer's contract impact is stated: backward, additive, or breaking.
      **block**
- [ ] Every affected test, doc, and data change is named with a path. **block**
- [ ] A `major` has a consumer migration path and a deprecation window. **block**
- [ ] A stateful change has a rollout flag or canary, a first check, and a tested
      rollback. **block**
- [ ] No irreversible step runs without the user's confirmation. **block**

## 3. Proposal

- [ ] The body is the full replacement between the proposed-body markers, with
      only the intended change. **block**
- [ ] `REQ-` ids are stable; new ids follow the spec id prefix. **block**
- [ ] The old validation block is removed from the proposed body. **block**
- [ ] `proposal_sha` matches the body; `spec` holds only front-matter overrides.
      **block**

## 4. Proposal validation

Apply to the effective spec (target front-matter + `spec` overrides + proposed
body). Write `## Proposal validation` into the CHG; do not edit the target.

- [ ] Front-matter stays valid; `version` is not bumped in the proposal; status is
      not `validated` or `approved` in the proposal. **block**
- [ ] Every requirement has a `Source` and Given/When/Then; ids are unique and
      prefixed correctly. **block**
- [ ] `## Acceptance` still covers every goal and maps to existing `REQ-` ids.
      **block**
- [ ] No `needs-human` fact, open conflict, unfenced high-risk fact, or
      irreversible action on the agent's authority. **block**
- [ ] Every cited `repo:` and `global-skill:` path opens and supports the claim.
      **block**
- [ ] No security or hygiene finding under `SPEC.md` §13. **block**
- [ ] `base_sha` and `proposal_sha` are recorded; `Result` is `pass` for release.

## 5. Review

In a fresh context, before approval:

- [ ] Every direct consumer of the target is named with its owner. **block**
- [ ] The bump matches the diff: editorial `patch`, additive `minor`, breaking
      `major`. **block**
- [ ] Contract tests exist or are updated for every consumer. **block**
- [ ] The data migration is reversible, or the rollback is a restore. **block**
- [ ] The rollout flag/canary has an owner and a first check. **block**
- [ ] Two specs do not claim ownership of the same entity; every `depends-on`
      target exists. **block**
- [ ] The review packet is written to the CHG's `## Review` (or
      `reviews/<id>.review.md` for a promotion) with the recommendation
      `ready to release`, `revise`, or `reject`. **block**

## 6. Approval and notification

- [ ] `patch` + low risk: owner approval recorded. **block**
- [ ] `minor`: owner approval, and one `notified` entry per affected consumer
      with `consumer`, `name`, `date`, and `channel`. **block**
- [ ] `notified` uses only ids from `consumers`; no invented entry. **block**
- [ ] `major`: owner + affected consumers sign-off. **block**
- [ ] High risk: security/data owner sign-off. **block**
- [ ] Every approval is an `approvals` entry with `role`, `name`, `date`,
      `scope`, and `echo` (`sha256:<12hex>`). **block**
- [ ] Each `echo` is a prefix of the `approved_sha` release will write, and the
      user echoed it against the current hash; a stale echo blocks. **block**
- [ ] No approval exists without a user decision; no agent approved on its own.
      **block**

## 7. Release readiness

- [ ] `## Proposal validation` records a pass. **block**
- [ ] `## Review` recommends `ready to release`. **block**
- [ ] `base_sha` and `proposal_sha` will be re-verified at release. **block**
- [ ] The impact names the regression and consumer contract tests to run after
      implementation. **block**
- [ ] The target's `version` changes only on release, and the agent writes
      `approved_sha` only after the user's echoed approval. **block**
- [ ] The change will be archived with `released_as`, `released_at`,
      `released_by`, and `release_commit`, keeping the reviews, approvals, and
      notifications. **block**

## 8. After release

- [ ] Regression and conformance for changed `REQ-` ids pass. **block**
- [ ] Every consumer's contract test passes. **block**
- [ ] The rollout flag and rollback were exercised when the change is stateful.
      **block**
- [ ] The user accepts the outcome at rollout. **warning**

## Output

```md
## Change check
- target: <id>@<version>
- proposal validation: pass | block (<n>)
- review: ready to release | revise | reject
- approvals: owner / consumers / security-data
- echo: sha256:<12hex>
- notifications: <n> of <consumers> (minor)
- spec release: ready | blocked
- implementation: verified | pending | failed

### Blocking
- <file>:<line> — <finding>
```

Do not approve or release on your own. The user approves by echoing the exact
hash; the agent records it, and the release runs only after every gate above
passes.
