#!/usr/bin/env python3
"""Tests for tools/specd.py. Run: python3 tools/tests/test_specd.py"""

import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "specd.py"


def run(*args, cwd=None):
    return subprocess.run([sys.executable, str(TOOL), *args], cwd=cwd,
                          capture_output=True, text=True)


def hash_of(path):
    return run("hash", str(path)).stdout.strip()


def write_spec(path, spec_id, status="validated", stage="poc", version="",
               extra=""):
    lines = [
        "schema|specd/1",
        f"spec|{spec_id}|system|{stage}|{status}|{version}|team|2026-12-02|Demo|A demo.",
        "src|2026-12-02|Build a demo.",
        "ctx|A demo context.|non-goals",
        f"goal|GOAL-001|a demo works|open it|it works|REQ-{spec_id.upper()}-001",
        f"req|REQ-{spec_id.upper()}-001|Do the thing|must|user|a demo|it runs|it prints ok|",
    ]
    if extra:
        lines.append(extra)
    path.write_text("\n".join(lines) + "\n")
    h = hash_of(path)
    if status == "validated":
        with path.open("a") as f:
            f.write("val|2026-12-02T09:00:00+08:00|pass|checklists/validate.md@0123456789ab|"
                    "1:p,2:p,3:p,4:p,5:p,6:p,7:p,8:p,9:p,10:na|\n")
        h = hash_of(path)
        with path.open("a") as f:
            f.write(f"hash|{h}|\n")
    elif status == "approved":
        with path.open("a") as f:
            f.write("approval|owner|tony|2026-12-02|release|sha256:0123456789ab\n")
        h = hash_of(path)
        with path.open("a") as f:
            f.write(f"hash||{h}\n")
    return hash_of(path)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "specs/system").mkdir(parents=True)
        (root / "plans").mkdir()
        (root / "changes").mkdir()

        demo = root / "specs/system/demo.slf"
        demo_hash = write_spec(demo, "demo")
        orders = root / "specs/system/orders.slf"
        orders_hash = write_spec(orders, "orders", status="approved", stage="mature",
                                 version="1.0.0")

        plan = root / "plans/demo.md"
        plan.write_text(f"---\nplan: \"plan-demo\"\nspec: \"demo\"\nspec_sha: \"{demo_hash}\"\n"
                        f"status: ready\nupdated: 2026-12-02\n---\n# Plan\n")

        proposal = (f"schema|specd/1\n"
                    f"spec|orders|system|mature|draft|1.0.1|team|2026-12-02|Orders|Orders.\n"
                    f"src|2026-12-02|Build orders.\n"
                    f"ctx|Orders.|none\n"
                    f"goal|GOAL-001|orders work|open|it works|REQ-ORDERS-001\n"
                    f"req|REQ-ORDERS-001|Do orders|must|user|an order|it runs|it prints ok|\n")
        chg_file = root / "changes/CHG-20261202-a1b2c3d4-orders.md"
        tmp_prop = root / "prop.slf"
        tmp_prop.write_text(proposal)
        phash = hash_of(tmp_prop)
        tmp_prop.unlink()
        chg_file.write_text(f"""---
id: "CHG-20261202-a1b2c3d4-orders"
kind: change
title: "Orders"
target: "orders"
base_version: "1.0.0"
base_sha: "{orders_hash}"
bump: patch
risk: low
compatibility: backward
result_status: approved
status: proposed
owner: "team"
consumers: []
approvals: []
notified: []
proposal_sha: "{phash}"
---
<!-- BEGIN PROPOSED BODY -->
{proposal}<!-- END PROPOSED BODY -->
""")

        result = run("check", "--root", str(root))
        assert result.returncode == 0, result.stderr
        assert "1 block" not in result.stdout
        assert "checked 2 spec(s), 1 plan(s), 1 change(s)" in result.stdout, result.stdout

        # A wrong REQ prefix and the hash mismatch block.
        original = demo.read_text()
        demo.write_text(original.replace("REQ-DEMO-001", "REQ-OTHER-001"))
        result = run("check", "--root", str(root))
        assert result.returncode == 1
        assert "id must be REQ-DEMO-NNN" in result.stderr, result.stderr
        demo.write_text(original)

        # A stale plan blocks.
        plan_text = plan.read_text()
        plan.write_text(plan_text.replace(demo_hash, "0" * 64))
        result = run("check", "--root", str(root))
        assert result.returncode == 1
        assert "spec_sha does not match" in result.stderr, result.stderr
        plan.write_text(plan_text)

        # A tampered proposal blocks.
        chg_text = chg_file.read_text()
        chg_file.write_text(chg_text.replace("Do orders", "Do other orders"))
        result = run("check", "--root", str(root))
        assert result.returncode == 1
        assert "proposal_sha does not match" in result.stderr, result.stderr
        chg_file.write_text(chg_text)

        # Missing schema line blocks.
        text = demo.read_text()
        demo.write_text("\n".join(l for l in text.splitlines()
                                   if not l.startswith("schema|")) + "\n")
        result = run("check", "--root", str(root))
        assert result.returncode == 1
        assert "missing `schema`" in result.stderr, result.stderr
        demo.write_text(text)

        # Approval records on a non-approved spec block.
        text = demo.read_text()
        demo.write_text(text.replace("hash|", "approval|owner|tony|2026-12-02|release|sha256:0123456789ab\n" + "hash|", 1))
        result = run("check", "--root", str(root))
        assert result.returncode == 1
        assert "approval records on a spec that is not approved" in result.stderr, result.stderr
        demo.write_text(text)

        # A missing link target blocks.
        text = demo.read_text()
        demo.write_text(text.replace("hash|", "link|depends-on|missing-spec\n" + "hash|", 1))
        result = run("check", "--root", str(root))
        assert result.returncode == 1
        assert "link target 'missing-spec' does not exist" in result.stderr, result.stderr
        demo.write_text(text)

        # ctx selects one requirement; the card form is labelled.
        result = run("ctx", str(demo), "--req", "REQ-DEMO-001")
        assert "REQ-DEMO-001" in result.stdout and "GOAL-001" in result.stdout
        result = run("ctx", str(demo), "--req", "REQ-DEMO-001", "--format", "card")
        assert "req REQ-DEMO-001" in result.stdout

        # Index has one header and one line per spec.
        result = run("index", str(root))
        assert '"spec_count": 2' in result.stdout and '"demo"' in result.stdout

        # Duplicate spec ids and self-links block.
        dup = root / "specs/system/dup.slf"
        dup.write_text(demo.read_text())
        result = run("check", "--root", str(root))
        assert result.returncode == 1
        assert "duplicate spec id 'demo'" in result.stderr, result.stderr
        dup.unlink()

        text = demo.read_text()
        demo.write_text(text.replace("hash|", "link|relates-to|demo\n" + "hash|", 1))
        result = run("check", "--root", str(root))
        assert result.returncode == 1
        assert "spec links to itself" in result.stderr, result.stderr
        demo.write_text(text)

        # A mature candidate must be 0.x.
        text = demo.read_text()
        demo.write_text(text.replace("|system|poc|validated||", "|system|mature|draft|5.0.0|"))
        result = run("check", "--root", str(root))
        assert result.returncode == 1
        assert "a mature candidate is 0.x" in result.stderr, result.stderr
        demo.write_text(text)

    print("specd tests passed")


if __name__ == "__main__":
    main()
