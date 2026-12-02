# Change checklist

The `spec-author` prepares sections 1-3; the `spec-validator` completes sections
4-5 (proposal validation, then review in a fresh context); the user decides the
approvals; the agent records them and releases. Section 8 is verified after
release and is not a precondition.

## 1. Preconditions

- [ ] The target is `stage: mature`, `status: approved`, `specs/system/<id>.slf`.
      **block**
- [ ] `base_version` equals the target's `spec.version`. **block**
- [ ] `base_sha` equals the target's `hash.approved`. **block**
- [ ] The target has no `val` record. **block**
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

- [ ] The proposal is a full SLF record set between the markers, starting with
      `schema|specd/1`. **block**
- [ ] Only the `spec` record's `stage`, `status`, and `version` differ for the
      promotion/release mechanics; the intent is the changed records. **warning**
- [ ] `req` ids are stable; new ids follow the spec id prefix. **block**
- [ ] No `val`, `hash`, or `approval` records are invented in the proposal.
      **block**
- [ ] `proposal_sha` matches the proposal's canonical hash. **block**

## 4. Proposal validation

Apply to the proposed records. Write `## Proposal validation` into the CHG; do not
edit the target.

- [ ] `python3 tools/specd.py check --root .` reports no block for the proposal.
      **block**
- [ ] `spec.kind` is `system`; the schema line is present; field positions are
      intact. **block**
- [ ] Every `req` has `p`, `s`, `g`, `w`, `th`; every `goal` maps to an existing
      `req`; no requirement is silently dropped. **block**
- [ ] No `needs-human` fact, open `conf`, unfenced high-risk fact, or
      irreversible action on the agent's authority. **block**
- [ ] Every cited `repo:` and `global-skill:` path opens and supports the claim.
      **block**
- [ ] No security or hygiene finding under `SPEC.md` §13. **block**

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
- [ ] Each `echo` is a prefix of `hash.approved`, and the user echoed it against
      the current target hash; a stale echo blocks. **block**
- [ ] No approval exists without a user decision; no agent approved on its own.
      **block**

## 7. Release readiness

- [ ] `## Proposal validation` records a pass. **block**
- [ ] `## Review` recommends `ready to release`. **block**
- [ ] `base_sha` and `proposal_sha` will be re-verified at release. **block**
- [ ] The impact names the regression and consumer contract tests to run after
      implementation. **block**
- [ ] The target's `version` changes only on release, and the agent writes
      `hash.approved` only after the user's echoed approval. **block**
- [ ] The change will be archived with `released_as`, `released_at`,
      `released_by`, and `release_commit`, keeping the reviews, approvals, and
      notifications. **block**

## 8. After release

- [ ] Regression and conformance for changed `req` ids pass. **block**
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
- <record id> — <finding>
```

Do not approve or release on your own. The user approves by echoing the exact
hash; the agent records it, and the release runs only after every gate above
passes.
