# TODO — specd follow-ups

> Working backlog for the specd seed itself. This is **not a spec**: no
> frontmatter, no `REQ-` ids, never validated. A fix is done only when its
> **Done when** line was true and reproducible, not when the prose changed.

> **2026-12-02 goal change:** fully agentic spec coding. The user describes,
> decides, and accepts; the agent writes every file. Approvals are recorded only
> after the user echoes `approve <id>@<version> sha256:<12hex>`. A hand edit is out
> of band. See T-031.
>
> **2026-12-02 slimming (T-015):** 67 -> 38 Markdown files, ~43k -> ~20.5k words.
> Five roles, one POC kind, one mature pack. The checker and tests are the guard.

## Done

- **T-001** — The validation result is inside the canonical hash; a rewritten
  `Result` or an injected requirement fails the checker.
- **T-002** — The validator may edit `status`; a blocked or stale spec is demoted
  to `draft`.
- **T-003** — Re-validation replaces the block; a second block blocks.
- **T-004** — The gate is the file, including its labelled `Basis`/`Why`/
  `Alternatives`; the author's outside rationale is not read.
- **T-005** — `tools/check.sh` covers the mechanical subset; CI runs the tests,
  the repository check, and the worked example.
- **T-006** — One precedence order, at the top of `SPEC.md`.
- **T-007** — "Semantic edit" is defined mechanically; `check` flags a leftover
  hash.
- **T-008** — One version state machine: `0.1.0` candidate, `1.0.0` approved.
- **T-009** — No `none` bump; an editorial change is a `patch`.
- **T-010** — `notified` records the user's report; a `minor` needs one entry per
  consumer.
- **T-011** — Facts are fenced; irreversible actions need the user's
  confirmation.
- **T-012** — `REQ-<SPEC-ID>-NNN` and `CHG-<date>-<8hex>-<target>` allocate
  without collisions.
- **T-013** — `global-skill:` is untrusted; the validator opens it or it becomes
  an assumption.
- **T-014** — A promotion review is committed at `reviews/<id>.review.md`.
- **T-015** — Core slimmed: five roles, one POC kind, mature as one pack, docs as
  three pages.
- **T-020** — The mature entry page is true for change, promotion, and backfill.
- **T-021** — One derived view: the graph template is gone; the index is the only
  derived artifact.
- **T-022** — Empty assumption/decision rows are ignored by the checklist.
- **T-023** — The validation record has one verdict per section and a checklist
  hash.
- **T-025** — The plan template accepts a validated or approved target.
- **T-026** — The per-kind templates are gone with the kind split.
- **T-030** — Promotion says "will handle real money or PII".
- **T-031** — One writer, echoed approvals, and out-of-band reconciliation;
  `check.sh` enforces `approved_by`/`approved_at` and the released-change echo.

## Open

### P1 — adoption

- [ ] **T-016 — Qualify "no runtime" and make the hash portable.**
  `README.md` says authoring needs no runtime; `SPEC.md` §8 needs `awk` and
  `sha256sum`. Add the PowerShell hash command and a troubleshooting row, or
  qualify the claim. **Done when:** a Windows user can produce and verify the
  canonical hash without `awk`/`sha256sum`.

- [ ] **T-017 — Add a license, a framework version, and an upgrade story.**
  There is no `LICENSE`, `CHANGELOG`, tag, or framework version; "Use this
  template" has no legal default. **Done when:** a user can legally copy and
  upgrade it, and the version they use is visible.

- [ ] **T-018 — Finish the worked example.**
  `examples/url-shortener/` has a validated spec and a bound plan. Missing: the
  acceptance run, a committed blocked example, and one `CHG`. **Done when:** a new
  user can run it end to end and watch the gate both block and pass.

- [ ] **T-019 — Test the surface claims.**
  The Copilot agents and skills assume `.github/agents/` and `.agents/skills/`
  are loaded, with no fixture proving it. **Done when:** a smoke test shows the
  agents and skills load on each supported surface.

### P2 — polish

- [ ] **T-024 — Close the security blacklist.**
  `SPEC.md` §13 lists only `<script>`, `<iframe>`, `<object>`, `<embed>`;
  `<svg onload=...>` and event handlers are not covered, and prompt-injection
  detection is a phrase list. **Done when:** a fixture with `<svg onload=...>` is
  blocked.

- [ ] **T-028 — Decide whether `id#REQ` needs a content id.**
  POC specs have no version; a reference can point at a moving draft. **Done
  when:** the rule says whether a POC reference needs a `sha` or a date.

- [ ] **T-032 — Verify the echo prefix against `approved_sha`.**
  `check.sh` sees a `sha256:<12hex>` in a released CHG but cannot relate it to the
  target's `approved_sha`. At release time, parse the inline `approvals` and
  require each `echo` to be a prefix of the hash being written. **Done when:** a
  wrong prefix blocks before archiving.

- [ ] **T-033 — Detect code writes outside the plan.**
  Specs are guarded by the hash; code only by the plan's file map and `git`.
  **Done when:** there is a check (for example `check.sh --since <commit> --plan
  <plan>`) or the claim is dropped and documented.

## North star

A ~5k-word core, four roles (author, validator, builder, verifier), one `system`
kind, a ~200-line `specd check` in CI, one worked example, a LICENSE, a framework
version — with one writer: the agent writes every file, the user describes and
decides, and every approval echoes the exact hash. If an item does not serve that,
cut it.
