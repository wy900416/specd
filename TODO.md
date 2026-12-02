# TODO — specd review follow-ups

> Working backlog for the specd seed itself. This is **not a spec**: no
> frontmatter, no `REQ-` ids, never validated. It exists so the 2026-11-30 review
> does not evaporate into chat.
>
> Priority: **P0** breaks the core promise or lets a bad spec pass; **P1** blocks
> adoption or creates a consistency/scale trap; **P2** polish.
> GitHub: 30 detailed issues (#1–#30) plus
> [tracking #31](https://github.com/wy900416/specd/issues/31).
> Evidence links were checked against the reviewed working tree at `16beba1`;
> line numbers may drift after edits.
> A fix is done only when its **Done when** line is true and reproducible — not
> when the prose is rewritten.

> **2026-12-01 decision: option C.** The Python checker was replaced by
> [`tools/check.sh`](tools/check.sh), a shell linter for the canonical hash plus a
> small structural subset. The mechanical links/plans/CHG subset now lives in
> `check.sh`; YAML tables and semantics still need the `spec-validate-manual`
> skill. T-005 is closed; close GitHub issue #5 separately.

> **2026-12-02 goal change: fully agentic spec coding.** The user describes,
> decides, and accepts; the agent writes every spec, plan, change, test, and source
> file. `approved_sha`, `notified`, `approvals`, and the release are no longer
> human write points: the user approves by echoing
> `approve <id>@<version> sha256:<12hex>`, and the agent records it. A hand edit is
> out of band: the agent stops and reconciles it. See T-031.

## How to work this list

1. Do T-001 through T-005 first: the tamper-evident record, the validator
   lifecycle fix, and the executable checker are the foundation. T-006/T-007
   (hierarchy and semantic edit) come immediately after.
2. Then the rest of P0, then P1: cut the surface area, add one worked example,
   and make the repo legally and operationally adoptable.
3. P2 last. Do not let polish delay the checker.

## P0 — trust and correctness

- [x] **T-001 — Bind the validation result to the content hash.**
  - Evidence: [README.md:38](README.md#L38) claims the validator "binds the
    result to the file hash"; [SPEC.md:383](SPEC.md#L383) removes the whole
    validation block from the canonical content. The result is excluded, not
    bound; `blocked` can become `pass` without changing the hash.
  - Fix: include `## Validation` in the canonical content, **or** store the
    result in a separate hashed record referenced from frontmatter. Add a
    negative test.
  - Done when: changing `Result`, or adding a requirement inside the block,
    fails `specd check`.
  - Done: 2026-12-01 — took the first option: the hash is the file minus the
    `validated_sha`/`approved_sha` lines, so the record is inside it. Updated
    SPEC §9, `tools/check.sh`, the validator brief, the checklist, the manual
    skill, and the docs. `tools/tests/test_check.sh` now fails on the pre-fix
    `check.sh` and on a rewritten `Result` or an injected requirement.

- [x] **T-002 — Fix the validator's write/status contradiction.**
  - Evidence: [agents/spec-validator.md:43](agents/spec-validator.md#L43) tells
    the validator to set `status: validated`; [agents/spec-validator.md:136](agents/spec-validator.md#L136)
    says it may edit only `## Validation` and `validated_sha`. A stale validated
    spec must also be demoted to `draft` ([SPEC.md:112](SPEC.md#L112)).
  - Fix: explicitly allow `status` edits; define the blocked/stale demotion path.
  - Done when: a stale validated spec can be demoted by the validator without
    breaking its boundary.
  - Done: 2026-12-01 — step 5 and the boundaries now allow `status` edits and
    name the blocked/stale demotion path; SPEC §9's re-validation rule says the
    demotion is part of the validator's own update; the checklist blocks a
    `blocked` record left on `status: validated`.

- [x] **T-003 — Make re-validation replace, not append.**
  - Evidence: [agents/spec-validator.md:37](agents/spec-validator.md#L37) says
    "append" the block; [SPEC.md:108](SPEC.md#L108) says the `END` marker must be
    the last line. Re-validation either produces two blocks or violates the
    format.
  - Fix: "delete any existing block, write one new block, keep `END` last."
  - Done when: re-validation produces exactly one block and `END` is last.
  - Done: 2026-12-01 — the validator brief and SPEC §12 say replace, SPEC §2
    says "at most one block", and `tools/check.sh` reports
    `validation-duplicate` for a second block.

- [x] **T-004 — Tell the truth about the rationale barrier.**
  - Evidence: [AGENTS.md:61](AGENTS.md#L61) says the validator gets the spec, not
    the author's rationale; [SPEC.md:274](SPEC.md#L274) requires `Basis`, and
    [SPEC.md:288](SPEC.md#L288) requires `Why`/`Alternatives` inside the spec.
    [agents/README.md:65](agents/README.md#L65) says a gate that reads the
    author's reasoning stops being a gate.
  - Fix: either drop the claim, or give the validator a reduced artifact
    (requirements + evidence) without the author's rationale. Pick one.
  - Done when: the docs describe the validator's actual input and there is no
    contradiction between AGENTS, SPEC, and the validator brief.
  - Done: 2026-12-02 — dropped the claim; the file is the gate. The validator
    reads the spec, including its labelled `Basis`/`Why`/`Alternatives`, but not
    the author's chat summary, plan, or rationale outside it. AGENTS, SPEC §9,
    agents/README, the validator brief, and the manual skill now say this.

- [x] **T-005 — Add an executable checker and CI for the framework's own rules.**
  - Evidence: [SPEC.md:4](SPEC.md#L4) says there is no linter;
    [docs/decisions.md:25](docs/decisions.md#L25) lists "No automated lint" as a
    cost. There is no `.github/workflows/`. Every gate is an LLM reading prose.
  - Fix: ship `specd check` (~200 lines) covering frontmatter schema, required
    sections, `REQ-`/link uniqueness, canonical hash, stale plan, and
    `base_sha`/`proposal_sha`; run it in CI.
  - Done when: `specd check` fails on a known-bad fixture and passes on the
    worked example, and CI runs it on every PR.
  - Done: 2026-12-02 — `check.sh` covers frontmatter, sections, REQ prefixes and
    duplicates, links, plan binding, CHG binding (`base_version`, `base_sha`,
    `proposal_sha`), validation markers, and hashes. CI runs the tests, the
    repository check, and `examples/url-shortener` on every push and PR.
    `tools/tests/test_check.sh` covers a bad link, a stale plan, and a tampered
    CHG body; `examples/url-shortener/` is a validated spec plus plan that passes
    the checker, and its README shows a mutation that blocks.

- [x] **T-006 — Define one source-of-truth hierarchy.**
  - Evidence: [SPEC.md:4](SPEC.md#L4) says SPEC is normative;
    [docs/agents.md:3](docs/agents.md#L3) says role briefs are the source of
    truth; [mature/SPEC.md:6](mature/SPEC.md#L6) says mature SPEC wins for
    mature rules; [AGENTS.md:107](AGENTS.md#L107) adds hard rules. There is no
    rule for a brief vs. SPEC conflict.
  - Fix: one precedence order: SPEC wins on core rules, mature/SPEC wins on
    mature-specific rules, then checklists, agent briefs, README/docs; add a
    conflict-resolution rule.
  - Done when: every entry point states the same order and a conflict has a
    defined winner.
  - Done: 2026-12-01 — the order lives once, at the top of `SPEC.md`; README,
    docs/README, docs/agents, AGENTS, mature/README, mature/SPEC, and the
    Copilot instructions point at it. Briefs are procedure, not rules; a
    same-tier conflict goes to `## Conflicts` and the user.

- [x] **T-007 — Define "semantic edit."**
  - Evidence: [SPEC.md:421](SPEC.md#L421) and [AGENTS.md:111](AGENTS.md#L111)
    hinge the validated/read-only lifecycle on "semantic edit" without defining
    it. Is a typo semantic? An assumption edit? A link addition?
  - Fix: define it mechanically for the chosen T-001 model: any byte change
    outside the `validated_sha`/`approved_sha` lines (and, if the validation
    block stays excluded, outside that block). List examples and non-examples.
  - Done when: the definition is in SPEC and `specd check` can flag a semantic
    edit that left `validated_sha` in place.
  - Done: 2026-12-01 — SPEC §8 has a "Semantic edit" subsection with examples
    and non-examples; `tools/check.sh` blocks a non-empty `validated_sha` on a
    spec that is not `validated` (`fm-dangling-sha`), and a validated spec whose
    content changed is already a hash mismatch. Both are covered by tests.

- [x] **T-008 — Resolve the promotion-version contradiction.**
  - Evidence: [SPEC.md:94](SPEC.md#L94) says a promoted baseline starts at
    `0.1.0` as a draft and becomes `1.0.0` on approval;
    [mature/SPEC.md:24](mature/SPEC.md#L24) and
    [docs/bootstrap.md:137](docs/bootstrap.md#L137) jump from validated straight
    to `1.0.0`.
  - Fix: choose one state machine and update every reference; no doc should say
    both.
  - Done when: a single transition table covers POC -> promotion -> release.
  - Done: 2026-12-01 — kept the two-step model, which the backfiller, the
    review checklist, adoption Path B, and SPEC already used. SPEC §10 now holds
    the transition table; mature/SPEC §1, docs/bootstrap §6, and adoption Path A
    create a `0.1.0` candidate first and approve `1.0.0` after the review.
    `check.sh` enforces both version states (`fm-version-candidate`,
    `fm-version-approved`).

- [x] **T-009 — Make `none` bump consistent and unambiguous.**
  - Evidence: [mature/SPEC.md:154](mature/SPEC.md#L154) defines `none`;
    [agents/change-analyst.md:38](agents/change-analyst.md#L38) and
    [mature/checklists/change.md:63](mature/checklists/change.md#L63) only know
    patch/minor/major. A `none` release changes the body and `approved_sha` but
    not `version`, so `id@version` can point to two different baselines.
  - Fix: either allow `none` everywhere and define how references stay unique
    (e.g., include the sha, or do not release editorial changes), or drop
    `none` and always use `patch`.
  - Done when: all four docs agree, a `none` CHG passes the checklist, and
    `id@version` is unambiguous.
  - Done: 2026-12-01 — chose the drop option: every release bumps the version, so
    an editorial change is a `patch`. Removed `none` from mature/SPEC §4 and §6,
    mature/docs/change-mode, both mature checklists, and the spec-reviewer brief;
    the change checklist now blocks any other value. `id@version` names exactly
    one baseline again.

- [x] **T-010 — Record "affected consumers notified" or stop blocking on it.**
  - Evidence: [mature/SPEC.md:116](mature/SPEC.md#L116) requires notification
    for `minor`; [mature/checklists/change.md:74](mature/checklists/change.md#L74)
    makes it a **block**; the only canonical record is the `approvals` array
    ([mature/SPEC.md:121](mature/SPEC.md#L121)), which has no notification
    field.
  - Fix: add `notified: [{consumer, name, date, channel}]`, or record a
    notification entry with `scope: notified` and define the evidence.
  - Done when: a reviewer can verify every consumer notification from the CHG
    alone.
  - Done: 2026-12-02 — a CHG carries `notified`, an array of
    `{consumer, name, date, channel}` entries. A `minor` is ready only with one
    entry per affected consumer; the user notifies, the agent records the report,
    and the reviewer compares `notified` with `consumers` from the CHG alone. A
    notification is not an approval, and a `major` still needs sign-off.
    Updated mature SPEC §2/§4, the template, the change checklist, change-mode,
    and the analyst/reviewer briefs.

- [x] **T-011 — Split high-risk facts from irreversible actions.**
  - Evidence: [SPEC.md:279](SPEC.md#L279) requires every high-risk fact to be
    `agent (POC)`; [checklists/validate.md:57](checklists/validate.md#L57) makes
    the fence only a **warning**, so validation can pass with an unfenced or
    mislabeled high-risk fact. [AGENTS.md:116](AGENTS.md#L116) puts "breaking
    contract" and "irreversible migration" in the same fence, but those are
    actions, not facts; fake data cannot fence an executed migration.
  - Fix: separate "fact" from "action"; block unfenced high-risk facts and any
    breaking/irreversible action in a POC; make risk classification a validator
    check, not only an author label.
  - Done when: a high-risk fact labelled `medium`/`no` blocks, and an
    irreversible action cannot be "fenced" with fake data.
  - Done: 2026-12-02 — SPEC §7 now has two lists. Facts (auth, retention,
    ownership/PII, pricing, legal, compliance) are inferred and fenced; a
    mislabelled or unfenced fact blocks, and risk classification is the
    validator's check. Breaking contracts, one-way migrations, real money/PII,
    and deletion are actions: fake data, flags, and local providers never fence
    them, so the user confirms with a date and a reversible path or the POC
    leaves them out. Updated the checklist, both briefs, the template, README,
    AGENTS, bootstrap, Copilot instructions, and the manual skill.

- [x] **T-012 — Allocate ids without collisions or races.**
  - Evidence: [templates/system.md:45](templates/system.md#L45) hardcodes
    `REQ-SYS-001`; [SPEC.md:203](SPEC.md#L203) requires global uniqueness, so a
    second system spec collides. `CHG-<date>-<nnn>` scans and increments
    ([agents/change-analyst.md:27](agents/change-analyst.md#L27)) under the
    acknowledged no-locking model
    ([docs/implementation.md:101](docs/implementation.md#L101)).
  - Fix: spec-specific `REQ` prefixes (or a registry), and a UUID or lock/allocator
    for CHG ids.
  - Done when: two parallel authors/analysts cannot produce the same id, and a
    second system spec does not collide.
  - Done: 2026-12-02 — a requirement id is `REQ-<SPEC-ID-UPPERCASE>-NNN`, so its
    prefix is unique because the spec id is; nothing is allocated and nothing
    races. Uniqueness follows from the id, not from a registry.
    `check.sh` rejects a foreign prefix and a duplicate spec id, with tests.
    CHG ids are now `CHG-<YYYYMMDD>-<8hex>-<target>`, with a random suffix taken
    at creation, so two analysts cannot pick the same number. Updated every
    template, the mature SPEC, change-mode, the change checklist, and the change
    analyst.

- [x] **T-013 — Verify `global-skill:` provenance and close the trust boundary.**
  - Evidence: [checklists/validate.md:85](checklists/validate.md#L85) verifies
    `repo:` evidence but not `global-skill:`; [SPEC.md:261](SPEC.md#L261) tells
    the author to read `~/.copilot/skills` and `~/.agents/skills`, which §13 does
    not treat as untrusted input.
  - Fix: verify the skill/name or downgrade `global-skill:` to an assumption;
    add global skills and repo evidence to the §13 threat model.
  - Done when: `global-skill:` claims are checked or not treated as evidence,
    and §13 covers every input the author reads.
  - Done: 2026-12-02 — `global-skill:` is untrusted input under §13. The
    validator opens `~/.copilot/skills/<name>/SKILL.md` or
    `~/.agents/skills/<name>/SKILL.md` and confirms the cited preference; if the
    path is unreadable in that context, the citation blocks until the author
    downgrades it to an assumption. §13 now covers repo files and skills,
    including copied instructions. Checklist §7, the validator inputs, and the
    manual skill enforce both.

- [x] **T-014 — Give a promotion review a durable home.**
  - Evidence: [mature/checklists/review.md:80](mature/checklists/review.md#L80)
    says write the review packet into the CHG's `## Review`; a promotion has no
    CHG. The reviewer can only write `.context/<id>.review.md`, which is
    gitignored ([.gitignore:2](.gitignore#L2)). A review that exists only in
    chat is explicitly rejected by the same checklist.
  - Fix: define `reviews/<id>.review.md` (committed; add `reviews/` to the
    layout) or require a promotion CHG; link it from `approved_sha`.
  - Done when: a promotion has a durable review file in the repository.
  - Done: 2026-12-02 — a promotion review is committed at
    `reviews/<id>.review.md`; a CHG keeps its `## Review`, and `.context/` is
    scratch only. `reviews/` is in the layout (with `.gitkeep`), mature SPEC §1
    requires the packet and a `ready to release` recommendation before human
    approval, and the review checklist, reviewer brief, adoption paths,
    bootstrap, and change-mode all point at the same path.

- [x] **T-031 — Make the agent the only writer and the user a decider.**
  - Goal change (2026-12-02): the seed is used for **fully spec-driven coding**.
    The user describes, decides, and accepts, and never hand-edits a spec or a
    source file. Four human write points remained: `approved_sha`, `notified`,
    `approvals`, and the release.
  - Fix: one writer (SPEC §1, §7); the user approves by echoing
    `approve <id>@<version> sha256:<12hex>`, and the agent records it and writes
    every file; a hand edit is out of band (SPEC §8), so the agent stops and
    reconciles it instead of fixing a hash. `check.sh` requires
    `approved_by`/`approved_at` on an approved spec and an approval echo on a
    released CHG.
  - Done when: no normative document says a human writes a file, and a released
    change without the echo blocks.
  - Done: 2026-12-02 — updated SPEC §1/§3/§7/§8/§10/§14, AGENTS, mature SPEC,
    mature docs and checklists, agent briefs, Copilot instructions, README,
    workflow, bootstrap, implementation, adoption, change-mode, troubleshooting,
    decisions, the CHG template, and the example note. A promotion records the
    approval as `## Approval` in `reviews/<id>.review.md`; a CHG records it in
    `approvals[].echo`.
    `tools/tests/test_check.sh` covers a released CHG without the echo; both the
    suite and the repository check pass.

## P1 — adoption and consistency

- [ ] **T-015 — Cut the core to a readable size.**
  - Evidence: [README.md:5](README.md#L5) says "No interview, no ceremony"; the
    repo is ~30k words / 61 Markdown files, with a 573-line SPEC, a 175-line
    mature SPEC, 10 roles, 8 spec kinds, and an 11-section checklist. There are
    8 `lean:` commits and it is still this size.
  - Fix: target ~5k words for the core; 4 roles (author, validator, builder,
    verifier); one `system` kind in the POC; move mature material to an optional
    appendix.
  - Done when: a new user can read the core path in under 30 minutes, and the
    quick start contains no mature-lane vocabulary.

- [ ] **T-016 — Stop calling it "no runtime"; make the hash portable.**
  - Evidence: [SPEC.md:4](SPEC.md#L4) says no runtime/build step;
    [docs/bootstrap.md:14](docs/bootstrap.md#L14) requires a shell for the
    canonical hash; [SPEC.md:404](SPEC.md#L404) hand-waves the Windows filter;
    [docs/troubleshooting.md](docs/troubleshooting.md) has no missing-shell row.
  - Fix: ship the cross-platform checker; add a PowerShell canonical-hash
    command; document the shell dependency and its fallback.
  - Done when: a Windows user can produce and verify the canonical hash without
    `awk`/`sha256sum`, and the README qualifies the "no runtime" claim.

- [ ] **T-017 — Add a license, a framework version, and an upgrade story.**
  - Evidence: there is no `LICENSE`, no `CHANGELOG`, no tag, and no version of
    specd itself; the README invites "Use this template." Default copyright is
    all rights reserved, and a framework that preaches versioning does not
    version itself.
  - Fix: add a LICENSE (MIT or Apache-2.0), a CHANGELOG, a `v0.1.0` tag, and a
    framework version in SPEC; decide whether the seed is a template or a
    package.
  - Done when: a user can legally copy and upgrade it, and the version they use
    is visible.

- [ ] **T-018 — Ship one worked example.**
  - Evidence: `specs/`, `spikes/`, and `plans/` are empty; the README's URL
    shortener is hypothetical. A methodology's product is the example, and there
    is none.
  - Fix: add `examples/url-shortener/` with the spec, its `## Validation`, a
    plan, tests, the acceptance run, one blocked example, and one CHG; link it
    from the README.
  - Done when: a new user can run the example end to end and watch the gate both
    block and pass.
  - Progress 2026-12-02 — `examples/url-shortener/` now has a validated spec and
    a plan bound to its hash; the README shows a mutation that blocks. Tests, the
    acceptance run, a committed blocked example, and a CHG remain.

- [ ] **T-019 — Test the surface claims.**
  - Evidence: [docs/agents.md:24](docs/agents.md#L24) says delegation uses the
    native `task` tool; [.github/agents/specd.agent.md:3](.github/agents/specd.agent.md#L3)
    grants `agent`. `skills:` and `user-invocable:` are host-specific fields with
    no fixture proving either surface reads them.
  - Fix: align the tool name; add a smoke test/fixture per supported surface, or
    drop the surface claim.
  - Done when: a smoke test proves the agents and skills load on each supported
    surface.

- [ ] **T-020 — Fix the mature entry page for pre-approval paths.**
  - Evidence: [mature/README.md:3](mature/README.md#L3) says "For an approved
    baseline only" and :11 says "Do not read this directory before approval";
    [agents/backfiller.md:12](agents/backfiller.md#L12) reads
    `mature/docs/adoption.md` before approval, and promotion review uses
    [mature/checklists/review.md:3](mature/checklists/review.md#L3) before
    approval.
  - Fix: split pre-approval (promotion/backfill) from post-approval (change) in
    the entry page and links.
  - Done when: the entry page is true for change, promotion, and backfill.

- [ ] **T-021 — Pick one derived view.**
  - Evidence: [templates/graph.md](templates/graph.md) and `specs/INDEX.md`
    ([SPEC.md:514](SPEC.md#L514)) have different schemas, different rules, and
    both are maintained by hand.
  - Fix: keep the index, delete the graph template, or define separate triggers,
    schemas, and one owner.
  - Done when: there is exactly one derived artifact, or the two have distinct
    documented jobs.

- [ ] **T-022 — Remove or explicitly ignore template placeholder rows.**
  - Evidence: [templates/system.md:61](templates/system.md#L61) ships an empty
    `| | | | | |` row; [checklists/validate.md:50](checklists/validate.md#L50)
    says every row needs a basis/risk/confirmed/revisit but does not say empty
    rows are ignored.
  - Fix: remove the placeholder rows or add "empty rows are ignored" to the
    checklist.
  - Done when: a spec created from the template does not fail validation solely
    because of placeholder rows.

- [x] **T-023 — Replace "11/11 checks" with evidence.**
  - Evidence: [SPEC.md:489](SPEC.md#L489) and
    [checklists/validate.md:141](checklists/validate.md#L141) record
    "11/11 checks, 0 blocks, 1 warning"; the checklist has dozens of checkboxes,
    not 11, and a warning means not everything passed.
  - Fix: record per-section pass/warn/block counts, include `checklist_sha`, and
    never print "11/11" with a warning.
  - Done when: the validation record is auditable per check and identifies the
    checklist version used.
  - Done: 2026-12-01 — the record now carries `Checklist: <path> @ <12-hex sha>`
    and `Checks:` with one verdict per section (`pass`, `pass (n warnings)`,
    `block (n)`, `n/a`), so no total can drift and a warning can never read as a
    clean pass. `check.sh` enforces both fields (`validation-checklist`,
    `validation-checks`); tests cover a missing `Checks` and a missing sha.

- [ ] **T-024 — Close the security blacklist and the untrusted-input gaps.**
  - Evidence: [SPEC.md:543](SPEC.md#L543) lists only `<script>`, `<iframe>`,
    `<object>`, `<embed>`; `<svg onload=...>` and event handlers are not covered.
    Prompt-injection detection is a phrase blacklist. Global skills and repo
    evidence are read but not covered by §13.
  - Fix: use an HTML allowlist/sanitizer or expand the patterns and add bypass
    fixtures; add global skills/repo evidence to the threat model.
  - Done when: a fixture with `<svg onload=...>` is blocked, and every input the
    author reads is classified as trusted or untrusted.

- [ ] **T-032 — Verify the echo prefix against `approved_sha`.**
  `check.sh` sees a `sha256:<12hex>` in a released CHG but cannot relate it to the
  target's `approved_sha`. At release time (before archiving), parse the inline
  `approvals` entries and require each `echo` to be a prefix of the `approved_sha`
  being written; do not re-check an archived CHG against a later baseline.

- [ ] **T-033 — Detect code writes outside the plan.**
  The out-of-band rule covers specs mechanically (hash mismatch) but code only
  procedurally (the plan's file map plus `git`). Define a check (for example
  `check.sh --since <commit> --plan <plan>`) or drop the claim, and cover a
  fixture either way.

## P2 — polish and smaller inconsistencies

- [ ] **T-025 — Plan template hardcodes "(validated)."**
  [templates/plan.md:18](templates/plan.md#L18) says `Spec: ... (validated)` even
  for an approved mature target. Use `(validated|approved)` or a status field.

- [ ] **T-026 — Align the service template section order.**
  [mature/templates/service.md:71](mature/templates/service.md#L71) puts
  `## Conflicts` before `## Agent Decisions`, unlike every other template; align
  or state that order is free.

- [ ] **T-027 — Make the index trigger actionable.**
  [SPEC.md:518](SPEC.md#L518) includes "conflict detection missed a real conflict
  twice"; a missed conflict is unknowable until after the failure. Replace it
  with a measurable trigger.

- [ ] **T-028 — Decide whether `id#REQ` needs a content id.**
  POC specs have no version ([SPEC.md:92](SPEC.md#L92)); the de facto version is
  a 64-character hash. Say whether a POC reference may point at an arbitrary
  draft, or require `sha`/date for reproducibility.

- [ ] **T-029 — Apply the docs "one job" rule to SPEC.**
  [docs/README.md:50](docs/README.md#L50) says keep a document to one job;
  [SPEC.md](SPEC.md) is 573 lines and 14 sections. Split it or explicitly exempt
  the normative constitution.

- [ ] **T-030 — Fix the promotion-criteria wording.**
  [mature/SPEC.md:16](mature/SPEC.md#L16) says "it handles real money or PII,"
  but a POC is supposed to have no real money/PII. Say "will handle" or "is
  intended to handle."

## North star

The shortest credible version: a ~5k-word core, four roles (author, validator,
builder, verifier), one `system` kind in the POC, a ~200-line `specd check` in
CI, one worked example, a LICENSE, and a framework version — with **one writer**:
the agent writes every file, the user describes and decides, and every approval
echoes the exact hash. If an item does not serve that, cut it.
