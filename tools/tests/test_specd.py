import json
import subprocess
import sys
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import specd  # noqa: E402


VALIDATION_BLOCK = """
<!-- BEGIN VALIDATION -->
## Validation

- At: 2026-11-25T09:00:00+08:00
- Result: pass
- Checklist: checklists/validate.md (11/11 checks, 0 blocks, 0 warnings)
<!-- END VALIDATION -->
"""


def spec_text(
    spec_id: str = "url-shortener",
    status: str = "validated",
    stage: str = "poc",
    body: str | None = None,
) -> str:
    head = [
        "---",
        f"id: {spec_id}",
        "kind: system",
        'title: "URL Shortener"',
        'summary: "Short links for a small internal team."',
        f"status: {status}",
        f"stage: {stage}",
        'owner: "tony"',
        "updated: 2026-11-25",
        "tags: [poc]",
        "links: []",
    ]
    if stage == "mature":
        head.append("version: 1.0.0")
    if status == "validated":
        head.append(f'validated_sha: "{"0" * 64}"')
    if status == "approved":
        head.append(f'approved_sha: "{"0" * 64}"')
        head.append('approved_by: "tony"')
        head.append("approved_at: 2026-11-25T09:00:00+08:00")
    head.append("---")
    if body is None:
        body = f"""
# URL Shortener

## Source

> Build a URL shortener for a small internal team. 2026-11-25

## Context

A small team needs short links.

## Acceptance

| Goal | Signal | Scenario | Expected result | Maps to |
|---|---|---|---|---|
| `GOAL-001` | a link resolves | Shorten and open | The page opens | `REQ-SYS-001` |

## Requirements

### REQ-SYS-001: Shorten a valid URL

- **Priority:** must
- **Source:** user
- **Given:** a valid URL
- **When:** the user shortens it
- **Then:** the response contains a code that resolves to the URL

## Assumptions

| # | Assumption | Basis | Risk | Confirmed | Revisit |
|---|---|---|---|---|---|
| | | | | | |

## Agent Decisions

| # | Question | Chosen | Why | Alternatives | Reversible | Revisit after |
|---|---|---|---|---|---|---|
| | | | | | | |

## Conflicts

| # | Other spec | Conflict | Options | Resolution |
|---|---|---|---|---|
| | | | | | |
"""
    text = "\n".join(head) + "\n" + body
    if status == "validated":
        text += VALIDATION_BLOCK
    return text


def write_validated(root: Path, rel: str = "specs/system/url-shortener.md") -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    text = spec_text()
    path.write_text(text, encoding="utf-8")
    digest = specd.canonical_hash(text)
    path.write_text(text.replace("0" * 64, digest), encoding="utf-8")
    return path


def write_approved(root: Path, spec_id: str = "orders") -> Path:
    path = root / "specs/system" / f"{spec_id}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    text = spec_text(spec_id=spec_id, status="approved", stage="mature")
    path.write_text(text, encoding="utf-8")
    digest = specd.canonical_hash(text)
    path.write_text(text.replace("0" * 64, digest), encoding="utf-8")
    return path


class SpecdTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write(self, rel: str, text: str) -> Path:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def check(self) -> specd.Checker:
        checker = specd.Checker(self.root)
        checker.check([])
        return checker

    def codes(self, checker: specd.Checker) -> set[str]:
        return {finding.code for finding in checker.findings}

    def test_valid_spec_passes(self) -> None:
        write_validated(self.root)
        checker = self.check()
        self.assertEqual([], checker.findings)
        self.assertEqual(1, checker.summary()["specs"])

    def test_fenced_examples_are_ignored(self) -> None:
        text = spec_text()
        example = "```md\n### REQ-SYS-999: example\n<!-- BEGIN VALIDATION -->\n```\n\n"
        text = text.replace("## Assumptions", example + "## Assumptions")
        path = self.root / "specs/system/url-shortener.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        digest = specd.canonical_hash(text)
        path.write_text(text.replace("0" * 64, digest), encoding="utf-8")
        checker = self.check()
        self.assertEqual([], checker.findings)

    def test_hash_excludes_validation_block_and_sha_lines(self) -> None:
        text = (
            "validated_sha: abc\n"
            "body\n"
            "<!-- BEGIN VALIDATION -->\n"
            "record\n"
            "<!-- END VALIDATION -->\n"
            "tail\n"
        )
        self.assertEqual(sha256(b"body\ntail\n").hexdigest(), specd.canonical_hash(text))

    def test_proposal_hash(self) -> None:
        text = (
            "before\n"
            "<!-- BEGIN PROPOSED BODY -->\n"
            "body\n"
            "<!-- END PROPOSED BODY -->\n"
            "after\n"
        )
        self.assertEqual(sha256(b"body\n").hexdigest(), specd.proposal_hash(text))

    def test_missing_owner_and_bad_fields(self) -> None:
        text = spec_text().replace('owner: "tony"', 'owner: ""')
        text = text.replace("updated: 2026-11-25", "updated: nope")
        write_validated(self.root)
        self.write("specs/system/url-shortener.md", text)
        codes = self.codes(self.check())
        self.assertIn("fm-owner", codes)
        self.assertIn("fm-updated", codes)

    def test_duplicate_requirement_and_acceptance_mapping(self) -> None:
        text = spec_text()
        text = text.replace("`REQ-SYS-001` |", "`REQ-SYS-999` |")
        duplicate = """
### REQ-SYS-001: Another

- **Priority:** must
- **Source:** user
- **Given:** a
- **When:** b
- **Then:** it works
"""
        text = text.replace("## Assumptions", duplicate + "\n## Assumptions")
        write_validated(self.root)
        self.write("specs/system/url-shortener.md", text)
        codes = self.codes(self.check())
        self.assertIn("req-duplicate", codes)
        self.assertIn("acceptance-map", codes)

    def test_link_target_and_validation_tamper(self) -> None:
        write_validated(self.root)
        path = self.root / "specs/system/url-shortener.md"
        text = path.read_text(encoding="utf-8")
        text = text.replace(
            "links: []",
            "links:\n  - rel: part-of\n    target: missing",
        )
        text = text.replace("The page opens", "The page changes")
        # The hash is now stale; the link target is also missing.
        path.write_text(text, encoding="utf-8")
        codes = self.codes(self.check())
        self.assertIn("link-target", codes)
        self.assertIn("validation-hash", codes)

    def test_validation_tail(self) -> None:
        write_validated(self.root)
        path = self.root / "specs/system/url-shortener.md"
        path.write_text(path.read_text(encoding="utf-8") + "leak\n", encoding="utf-8")
        codes = self.codes(self.check())
        self.assertIn("validation-tail", codes)

    def test_needs_human_and_open_conflict(self) -> None:
        text = spec_text()
        before, after = text.split("## Assumptions", 1)
        after = after.replace(
            "| | | | | | |\n",
            "| 1 | x | y | high | needs-human | before production |\n",
            1,
        )
        text = before + "## Assumptions" + after
        before, after = text.split("## Conflicts", 1)
        after = after.replace(
            "| | | | | | |\n",
            "| 1 | url-shortener#REQ-SYS-001 | contradiction | a / b | open |\n",
            1,
        )
        text = before + "## Conflicts" + after
        path = self.root / "specs/system/url-shortener.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        digest = specd.canonical_hash(text)
        path.write_text(text.replace("0" * 64, digest), encoding="utf-8")
        checker = self.check()
        codes = self.codes(checker)
        self.assertIn("assumption-needs-human", codes)
        self.assertIn("conflict-open", codes)

    def test_plan_sha_mismatch(self) -> None:
        write_validated(self.root)
        plan = """---
plan: "plan-url-shortener"
spec: "url-shortener"
spec_sha: "%s"
change: ""
status: ready
updated: 2026-11-25
owner: "agent:architect"
---

# Implementation plan

## Scope

- In scope: `REQ-SYS-001`

## Decision

Build.

## Architecture

One module.

## File Map

| Path | Action | Track | Depends on |
|---|---|---|---|
| `src/app.py` | create | T1 | |

## Work Tracks

| Track | Agent | Files | Depends on | Done when |
|---|---|---|---|---|
| T1 | implementer | `src/app.py` | | tests pass |

## Test Strategy

| REQ | Test file | Level | Owner |
|---|---|---|---|
| `REQ-SYS-001` | `tests/test_app.py` | black-box | verifier |

## Risks and Fences

None.

## Verification

`python3 -m unittest`
""" % ("0" * 64)
        self.write("plans/url-shortener.md", plan)
        codes = self.codes(self.check())
        self.assertIn("plan-sha", codes)

    def test_approved_sha_mismatch(self) -> None:
        path = write_approved(self.root)
        text = path.read_text(encoding="utf-8")
        expected = specd.parse_doc(path, self.root)[0].data["approved_sha"]
        path.write_text(text.replace(expected, "0" * 64), encoding="utf-8")
        codes = self.codes(self.check())
        self.assertIn("validation-hash", codes)

    def test_change_proposal_mismatch(self) -> None:
        write_approved(self.root)
        approved = (self.root / "specs/system/orders.md").read_text(encoding="utf-8")
        approved_body = approved.split("---\n", 2)[2]
        change = f"""---
id: CHG-20261130-001-orders
kind: change
title: "Add idempotent order creation"
target: orders
base_version: 1.0.0
base_sha: "{"0" * 64}"
bump: minor
risk: low
compatibility: additive
result_status: approved
status: proposed
owner: "orders-team"
consumers: []
approvals: []
proposal_sha: "{"0" * 64}"
released_as: ""
released_at: ""
released_by: ""
release_commit: ""
spec: {{}}
---

# Add idempotent order creation

## Source

> Add idempotent order creation. 2026-11-30

## Motivation

Avoid duplicates.

## Impact

One consumer.

## Test Strategy

| REQ | Test file | Level | Owner |
|---|---|---|---|
| `REQ-SYS-001` | `tests/test_app.py` | black-box | verifier |

## Compatibility

Additive.

## Rollout

Direct.

## Rollback

Revert.

<!-- BEGIN PROPOSED BODY -->
{approved_body}
<!-- END PROPOSED BODY -->
"""
        # base_sha must match the target; fix it after reading the target.
        target_sha = specd.text(
            specd.parse_doc(self.root / "specs/system/orders.md", self.root)[0].data.get("approved_sha")
        )
        change = change.replace("0" * 64, target_sha, 1)
        self.write("changes/CHG-20261130-001-orders.md", change)
        codes = self.codes(self.check())
        self.assertIn("chg-proposal-sha", codes)

    def test_cli_json(self) -> None:
        write_validated(self.root)
        result = subprocess.run(
            [sys.executable, str(TOOLS / "specd.py"), "check", "--root", str(self.root), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(1, payload["summary"]["specs"])


if __name__ == "__main__":
    unittest.main()
