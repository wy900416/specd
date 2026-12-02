# TODO — specd follow-ups

> Working backlog for the specd seed itself. This is **not a spec**: no schema,
> never validated. A fix is done only when its **Done when** line was true and
> reproducible, not when the prose changed.

> **2026-12-02 goal change:** fully agentic spec coding. The user describes,
> decides, and accepts; the agent writes every file. Approvals are recorded only
> after the user echoes `approve <id>@<version> sha256:<12hex>`. A hand edit is
> out of band. See T-031.
>
> **2026-12-02 slimming (T-015):** five roles, one POC kind, one mature pack,
> three docs.
>
> **2026-12-02 format switch (T-034):** specs are SLF records
> (`specs/system/<id>.slf`), checked by `tools/specd.py`; Markdown is a generated
> audit view. `tools/check.sh` is retired.

## Done

- **T-001** — The `val` record is inside the canonical hash; a rewritten result
  or an injected record fails the checker.
- **T-002** — The validator may edit `status`; a blocked or stale spec is demoted
  to `draft`.
- **T-003** — Re-validation replaces the single `val` record.
- **T-004** — The gate is the file, including its labelled `basis`/`why`/`alt`;
  the author's outside rationale is not read.
- **T-005** — A checker covers the mechanical subset; CI runs the tests, the
  worked example, and the explicitly empty-seed `check --root . --allow-empty`.
- **T-006** — One precedence order, at the top of `SPEC.md`.
- **T-007** — "Semantic edit" is defined mechanically; the checker flags a stale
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
  an `asm`.
- **T-014** — A promotion review is committed at `reviews/<id>.review.md`.
- **T-015** — Core slimmed to five roles, one POC kind, one mature pack, three
  docs.
- **T-020** — The mature entry page is true for change, promotion, and backfill.
- **T-021** — One derived view: the index is the only derived artifact.
- **T-023** — The validation record has one verdict per section and a checklist
  hash.
- **T-025** — The plan template accepts a validated or approved target.
- **T-026** — The per-kind templates are gone with the kind split.
- **T-030** — Promotion says "will handle real money or PII".
- **T-031** — One writer, echoed approvals, and out-of-band reconciliation.
- **T-034** — SLF storage, `specd.py`, generated Markdown, and the example
  migrated; the old shell checker is gone.

## Open

### P1 — adoption

- [ ] **T-016 — Qualify the runtime and make the hash portable.**
  The checker now requires Python 3.10+; older docs still implied no runtime.
  Add a PowerShell/Python-on-Windows note or a fallback. **Done when:** a Windows
  user can compute and verify the canonical hash without Bash.

- [ ] **T-017 — Add a license, a framework version, and an upgrade story.**
  There is no `LICENSE`, `CHANGELOG`, tag, or framework version. **Done when:** a
  user can legally copy and upgrade it, and the version is visible.

- [ ] **T-018 — Finish the worked example.**
  The example has a validated SLF spec and a bound plan. Missing: the acceptance
  run, a committed blocked example, and one `CHG`. **Done when:** a new user can
  run it end to end and watch the gate both block and pass.

- [ ] **T-019 — Test the surface claims.**
  The Copilot agents and skills assume `.github/agents/` and `.agents/skills/`
  load, with no fixture proving it. **Done when:** a smoke test shows both load.

### P2 — polish

- [ ] **T-024 — Close the security blacklist.**
  `SPEC.md` §13 lists only `<script>`, `<iframe>`, `<object>`, `<embed>`;
  `<svg onload=...>` and event handlers are not covered. **Done when:** a fixture
  with `<svg onload=...>` is blocked.

- [ ] **T-028 — Decide whether `id#REQ` needs a content id.**
  POC specs have no version; a reference can point at a moving draft. **Done
  when:** the rule says whether a POC reference needs a hash or a date.

- [ ] **T-032 — Parse and verify the approval echo.**
  The checker sees a released CHG or an `approvals` array but does not parse the
  entries or compare each `echo` with `hash.approved`. **Done when:** a wrong
  prefix blocks before archiving.

- [ ] **T-033 — Detect code writes outside the plan.**
  Specs are guarded by the hash; code only by the plan's file map and `git`.
  **Done when:** a check exists (`--since <commit> --plan <plan>`) or the claim
  is dropped.

- [ ] **T-035 — Make a CHG a record patch.**
  A proposal is currently the full SLF record set. A `set/add/del` patch would
  cut change size and make review local. **Done when:** a CHG applies a patch to
  the base and the checker validates the result.

## North star

A small core: five roles, one `system` kind, one mature pack, a record store with
a dense line schema, one checker, one worked example, a LICENSE, a framework
version — with one writer: the agent writes every file, and every approval echoes
the exact hash. If an item does not serve that, cut it.
