#!/usr/bin/env python3
"""Tests for tools/specd.py. Run: python3 tools/tests/test_specd.py"""

import contextlib
import importlib.util
import io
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

        # A root with no specs is not a pass: the gate checked nothing.
        empty = root / "empty"
        (empty / "specs").mkdir(parents=True)
        result = run("check", "--root", str(empty))
        assert result.returncode == 2, result.stderr
        assert "no specs found" in result.stderr, result.stderr
        result = run("check", "--root", str(root / "missing-root"))
        assert result.returncode == 2, result.stderr
        result = run("check", "--root", str(empty), "--allow-empty")
        assert result.returncode == 0, result.stderr
        assert "note: no spec found (allowed by --allow-empty)" in result.stdout, result.stdout
        result = run("check", "--root", str(root / "missing-root"), "--allow-empty")
        assert result.returncode == 2, result.stderr

        # A file under specs/ without a spec record is checked and blocked.
        orphan = empty / "specs/orphan.slf"
        orphan.write_text("schema|specd/1\n")
        result = run("check", "--root", str(empty))
        assert result.returncode == 1, result.stderr
        assert "missing `spec` record" in result.stderr, result.stderr
        result = run("check", "--root", str(empty), "--allow-empty")
        assert result.returncode == 1, result.stderr
        orphan.unlink()

        # Every record type has an explicit card; none falls back to raw SLF.
        carded = root / "specs/system/carded.slf"
        carded.write_text("\n".join([
            "schema|specd/1",
            "spec|carded|system|poc|draft||team|2026-12-02|Carded|Card forms.",
            "src|2026-12-02|Show decisions and links.",
            "ctx|A spec with every optional record.|none",
            "goal|GOAL-001|a card is readable|open it|it is labelled|REQ-CARDED-001",
            "req|REQ-CARDED-001|Show the record|must|user|a card|it prints|it is labelled|",
            "asm|ASM-001|Cards beat raw SLF|the audit|low|no|never",
            "dec|DEC-001|How to render|explicit cards|readable|raw SLF|true|never",
            "conf|CON-001|demo|A conflict|keep;drop|resolved",
            "link|relates-to|demo",
        ]) + "\n")
        result = run("ctx", str(carded), "--format", "card")
        assert result.returncode == 0, result.stderr
        for expected in ("asm ASM-001", "dec DEC-001", "conf CON-001",
                         "link relates-to -> demo"):
            assert expected in result.stdout, result.stdout
        for raw in ("asm|ASM-001", "dec|DEC-001", "conf|CON-001", "link|relates-to"):
            assert raw not in result.stdout, result.stdout
        carded.unlink()

        spec = importlib.util.spec_from_file_location("specd_under_test", TOOL)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert set(module.SCHEMA) <= set(module.CARD_FORMATS)
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                module.card({"t": "bogus"})
            except SystemExit as exc:
                assert exc.code == 2
            else:
                raise AssertionError("card() accepted a record type with no format")

        # Views start with a provenance line; source paths are repo-relative.
        result = run("render", str(demo))
        first = result.stdout.splitlines()[0]
        assert first.startswith("> specd-view sha256:"), first
        assert f"sha256:{demo_hash}" in first, first
        assert "source=specs/system/demo.slf" in first, first
        result = run("ctx", str(demo))
        first = result.stdout.splitlines()[0]
        assert first.startswith("# specd-view sha256:"), first
        assert f"sha256:{demo_hash}" in first, first
        result = run("ctx", str(demo), "--format", "card")
        first = result.stdout.splitlines()[0]
        assert first.startswith("specd-view sha:"), first
        assert f"sha:{demo_hash[:12]}" in first, first
        assert f"sha256:{demo_hash}" in first, first
        assert not first.startswith("#"), first

        # A spec outside any root falls back to an absolute path and warns.
        with tempfile.TemporaryDirectory() as outside_tmp:
            loose = Path(outside_tmp) / "loose.slf"
            loose.write_text("\n".join([
                "schema|specd/1",
                "spec|loose|system|poc|draft||team|2026-12-02|Loose|Loose.",
                "src|2026-12-02|Loose.",
                "ctx|Loose.|none",
            ]) + "\n")
            result = run("render", str(loose))
            first = result.stdout.splitlines()[0]
            assert f"source={loose.resolve()}" in first, first
            assert "no repository root" in result.stderr, result.stderr

        # render --check: 0 current, 1 stale/tampered, 2 unusable view.
        view = root / "demo.view.md"
        view.write_text(run("render", str(demo)).stdout)
        result = run("render", str(view), "--check")
        assert result.returncode == 0, result.stderr
        assert "matches" in result.stdout, result.stdout

        original = demo.read_text()
        demo.write_text(original.replace("A demo.", "A changed demo."))
        result = run("render", str(view), "--check")
        assert result.returncode == 1, result.stderr
        assert "stale" in result.stderr, result.stderr
        demo.write_text(original)

        view.write_text(view.read_text().replace("A demo.", "A tampered demo."))
        result = run("render", str(view), "--check")
        assert result.returncode == 1, result.stderr
        assert "does not match a fresh render" in result.stderr, result.stderr

        bad_view = root / "bad.view.md"
        bad_view.write_text("# not a view\n")
        result = run("render", str(bad_view), "--check")
        assert result.returncode == 2, result.stderr
        assert "provenance marker" in result.stderr, result.stderr

        # digest/2 is record-level, deterministic, and diffs at field level.
        result = run("digest", "--root", str(root))
        assert result.returncode == 0, result.stderr
        first = result.stdout.splitlines()[0]
        assert first.startswith("digest/2 sha256:"), first
        assert "specs:2" in first, first
        assert "demo\tspec|demo|" in result.stdout, result.stdout
        assert "orders\tspec|orders|" in result.stdout, result.stdout
        assert f"sha256:{demo_hash}" not in result.stdout, result.stdout
        assert result.stdout == run("digest", "--root", str(root)).stdout
        result = run("digest", str(demo))
        assert result.returncode == 0, result.stderr
        assert "specs:1" in result.stdout, result.stdout
        assert "demo\tspec|demo|" in result.stdout, result.stdout

        baseline = root / "digest.baseline"
        baseline.write_text(run("digest", "--root", str(root)).stdout)
        result = run("digest", "--root", str(root), "--baseline", str(baseline))
        assert result.returncode == 0, result.stderr
        assert "unchanged" in result.stdout, result.stdout

        original = demo.read_text()
        demo.write_text(original.replace("it prints ok", "it prints pong"))
        result = run("digest", "--root", str(root), "--baseline", str(baseline))
        assert result.returncode == 1, result.stderr
        assert "~ req REQ-DEMO-001" in result.stdout, result.stdout
        assert 'then: "it prints ok" -> "it prints pong"' in result.stdout, result.stdout
        demo.write_text(original)

        extra = root / "specs/system/extra.slf"
        write_spec(extra, "extra", status="draft")
        result = run("digest", "--root", str(root), "--baseline", str(baseline))
        assert result.returncode == 1, result.stderr
        assert "+ spec extra (new file)" in result.stdout, result.stdout
        baseline.write_text(run("digest", "--root", str(root)).stdout)
        extra.unlink()
        result = run("digest", "--root", str(root), "--baseline", str(baseline))
        assert result.returncode == 1, result.stderr
        assert "- spec extra (deleted)" in result.stdout, result.stdout

        # Changed field, added req, removed asm, and a compressed val line.
        diffable = root / "specs/system/diffable.slf"
        diffable.write_text("\n".join([
            "schema|specd/1",
            "spec|diffable|system|poc|draft||team|2026-12-02|Diffable|Diff.",
            "src|2026-12-02|Diff.",
            "ctx|Diff.|none",
            "goal|GOAL-001|d|open|it works|REQ-DIFFABLE-001",
            "req|REQ-DIFFABLE-001|Keep me|must|user|a thing|it runs|old then|",
            "asm|ASM-001|Remove me|basis|low|no|never",
            "asm|ASM-002|Change me|basis|low|no|never",
            "val|2026-12-02T09:00:00+08:00|pass|checklists/validate.md@0123456789ab|1:p|",
        ]) + "\n")
        baseline.write_text(run("digest", "--root", str(root)).stdout)
        diffable.write_text("\n".join([
            "schema|specd/1",
            "spec|diffable|system|poc|draft||team|2026-12-02|Diffable|Diff.",
            "src|2026-12-02|Diff.",
            "ctx|Diff.|none",
            "goal|GOAL-001|d|open|it works|REQ-DIFFABLE-001",
            "req|REQ-DIFFABLE-001|Keep me|must|user|a thing|it runs|new then|",
            "req|REQ-DIFFABLE-900|Cancel a link|must|user|a link|it is cancelled|it is gone|",
            "asm|ASM-002|Changed me|basis|low|no|never",
            "val|2026-12-03T09:00:00+08:00|pass|checklists/validate.md@0123456789ab|1:p|",
        ]) + "\n")
        result = run("digest", "--root", str(root), "--baseline", str(baseline))
        assert result.returncode == 1, result.stderr
        assert "~ req REQ-DIFFABLE-001" in result.stdout, result.stdout
        assert 'then: "old then" -> "new then"' in result.stdout, result.stdout
        assert "+ req REQ-DIFFABLE-900  Cancel a link" in result.stdout, result.stdout
        assert "- asm ASM-001  Remove me" in result.stdout, result.stdout
        assert "~ asm ASM-002" in result.stdout, result.stdout
        assert 'text: "Change me" -> "Changed me"' in result.stdout, result.stdout
        assert "~ val (revalidated)" in result.stdout, result.stdout
        diffable.unlink()

        # v1 baselines are rejected, not guessed.
        v1 = root / "digest.v1"
        v1.write_text("digest sha256:" + "0" * 64 + " specs:2\n")
        result = run("digest", "--root", str(root), "--baseline", str(v1))
        assert result.returncode == 2, result.stderr
        assert "old digest/1" in result.stderr, result.stderr

        # --risks lists high-risk and agent-only assumptions, high first.
        riskable = root / "specs/system/riskable.slf"
        riskable.write_text("\n".join([
            "schema|specd/1",
            "spec|riskable|system|poc|draft||team|2026-12-02|Riskable|Risks.",
            "src|2026-12-02|Risks.",
            "ctx|Risks.|none",
            "goal|GOAL-001|r|open|it works|REQ-RISKABLE-001",
            "req|REQ-RISKABLE-001|Work|must|user|a thing|it runs|it works|",
            "asm|ASM-001|High unconfirmed|basis|high|agent (POC)|before production",
            "asm|ASM-002|Agent only|basis|low|agent (POC)|before release",
            "asm|ASM-003|Safe|basis|low|no|never",
        ]) + "\n")
        result = run("digest", "--risks", "--root", str(root))
        assert result.returncode == 0, result.stderr
        lines = result.stdout.splitlines()
        high = next(i for i, line in enumerate(lines) if "ASM-001" in line)
        agent = next(i for i, line in enumerate(lines) if "ASM-002" in line)
        assert high < agent, result.stdout
        assert ("high  asm ASM-001  High unconfirmed  "
                "(agent, reopen: before production)") in result.stdout
        assert ("agent asm ASM-002  Agent only  "
                "(agent, reopen: before release)") in result.stdout
        assert "ASM-003" not in result.stdout, result.stdout
        riskable.unlink()

        result = run("digest", "--risks", "--root", str(root), "--baseline", str(baseline))
        assert result.returncode == 2, result.stderr
        result = run("digest", "--root", str(root), "--baseline", str(root / "missing"))
        assert result.returncode == 2, result.stderr
        result = run("digest", "--root", str(empty))
        assert result.returncode == 2, result.stderr

    print("specd tests passed")


if __name__ == "__main__":
    main()
