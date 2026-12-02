#!/usr/bin/env python3
"""specd: SLF spec store and checks.

A spec is `specs/system/<id>.slf`: one record per line, `|`-separated fields,
`\\` escapes `\\ | ; newline`, `;` separates list items, field positions follow
the schema below.

    schema|specd/1
    spec|url-shortener|system|poc|validated||internal-tools|2026-12-02|URL Shortener|Short links for a small internal team.
    req|REQ-URL-SHORTENER-001|Create a short code|must|user|an absolute http or https URL|the team member shortens it|the response contains a short code|

Commands:
    specd.py check [--root DIR | FILE]   specs, plans, changes
    specd.py hash FILE                   canonical SLF hash
    specd.py ctx FILE [--req ID] [--format slf|card]
    specd.py render FILE                 Markdown view for audit
    specd.py index DIR                   one summary line per spec

Exit codes: 0 no blocks, 1 at least one block, 2 usage/parse error.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import re
import sys
from pathlib import Path

SCHEMA = {
    "schema": ["v"],
    "spec": ["id", "kind", "stage", "status", "version", "owner", "updated", "title", "summary"],
    "src": ["at", "text"],
    "ctx": ["text", "non_goals"],
    "goal": ["id", "signal", "scenario", "expect", "maps"],
    "req": ["id", "title", "p", "s", "g", "w", "th", "tests"],
    "asm": ["id", "text", "basis", "risk", "conf", "revisit"],
    "dec": ["id", "q", "chosen", "why", "alt", "rev", "revisit"],
    "conf": ["id", "other", "conflict", "options", "resolution"],
    "link": ["rel", "target"],
    "val": ["at", "result", "checklist", "checks", "findings"],
    "hash": ["validated", "approved"],
    "approval": ["role", "name", "at", "scope", "echo"],
    "notif": ["consumer", "name", "at", "channel"],
}
LISTS = {"non_goals", "maps", "tests", "alt", "options", "findings"}
CONFIRMED = re.compile(r"^(agent \(POC\)|user, \d{4}-\d{2}-\d{2}|needs-human|no)$")
LINKS = {"depends-on", "relates-to", "supersedes", "superseded-by"}


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def esc(value):
    if value is None:
        return ""
    return (str(value).replace("\\", "\\\\").replace("|", "\\|")
            .replace(";", "\\;").replace("\n", "\\n"))


def unesc(text):
    out, i = [], 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            n = text[i + 1]
            out.append({"n": "\n", "|": "|", ";": ";", "\\": "\\"}.get(n, "\\" + n))
            i += 2
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def split_escaped(text, sep="|"):
    parts, buf, i = [], [], 0
    while i < len(text):
        if text[i] == "\\" and i + 1 < len(text):
            buf.append(text[i:i + 2]); i += 2; continue
        if text[i] == sep:
            parts.append("".join(buf)); buf = []; i += 1; continue
        buf.append(text[i]); i += 1
    parts.append("".join(buf))
    return parts


def split_list(text):
    parts, i, start = [], 0, 0
    while i < len(text):
        if text[i] == "\\":
            i += 2; continue
        if text[i] == ";":
            parts.append(text[start:i]); start = i + 1
        i += 1
    parts.append(text[start:])
    return [unesc(p) for p in parts if p != ""]


def parse(text, src="<text>"):
    recs = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        fields = split_escaped(line)
        t = unesc(fields[0])
        if t not in SCHEMA:
            die(f"{src}:{n}: unknown record type {t!r}")
        names = SCHEMA[t]
        if len(fields) - 1 > len(names):
            die(f"{src}:{n}: too many fields for {t} ({len(fields) - 1} > {len(names)})")
        rec = {"t": t, "_line": n}
        for i, name in enumerate(names):
            raw = fields[i + 1] if i + 1 < len(fields) else ""
            rec[name] = split_list(raw) if name in LISTS else unesc(raw)
        if t == "spec" and rec.get("version") == "":
            rec["version"] = None
        recs.append(rec)
    return recs


def dump(recs):
    lines = []
    for rec in recs:
        names = SCHEMA[rec["t"]]
        vals = []
        for name in names:
            value = rec.get(name, "")
            vals.append(";".join(esc(x) for x in value) if name in LISTS else esc(value))
        lines.append("|".join([rec["t"]] + vals))
    return "\n".join(lines) + "\n"


def rec_line(r):
    return "|".join([r["t"]] + [
        (";".join(esc(x) for x in r.get(n, "")) if n in LISTS else esc(r.get(n, "")))
        for n in SCHEMA[r["t"]]])


def canon(recs):
    body = [r for r in recs if r["t"] != "hash"]
    body.sort(key=lambda r: (r["t"], str(r.get("id", "")), rec_line(r)))
    return "\n".join(rec_line(r) for r in body)


def digest(recs):
    return hashlib.sha256(canon(recs).encode("utf-8")).hexdigest()


def one(recs, t):
    return next((r for r in recs if r["t"] == t), None)


def load(path):
    text = Path(path).read_text(encoding="utf-8")
    return parse(text, str(path))


def check_spec(recs, rel="<spec>", proposal=False):
    errors, warnings = [], []

    def err(rec, msg):
        errors.append(f"{rel}:{rec.get('_line', '?')}: {msg}")

    for r in recs:
        if r["t"] not in SCHEMA:
            err(r, f"unknown record type {r['t']!r}")
    schema = one(recs, "schema")
    if recs and recs[0]["t"] != "schema":
        errors.append(f"{rel}: the first record must be `schema`")
    if schema is None:
        errors.append(f"{rel}: missing `schema` record")
    elif schema.get("v") != "specd/1":
        err(schema, "schema version must be specd/1")
    for t in ("spec", "src", "ctx", "val", "hash"):
        if sum(1 for r in recs if r["t"] == t) > 1:
            errors.append(f"{rel}: more than one `{t}` record")
    spec = one(recs, "spec")
    if spec is None:
        return [f"{rel}: missing `spec` record"], warnings, ""
    spec_id = spec.get("id", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", spec_id):
        err(spec, "id must be lower-kebab-case")
    if spec.get("kind") != "system":
        err(spec, "kind must be `system`")
    stage = spec.get("stage", "poc")
    status = spec.get("status", "")
    version = spec.get("version")
    if not proposal:
        if stage not in {"poc", "mature"}:
            err(spec, "stage must be poc or mature")
        allowed = {"poc": {"draft", "validated", "deprecated"},
                   "mature": {"draft", "validated", "approved", "deprecated"}}[stage]
        if status not in allowed:
            err(spec, f"status {status!r} not allowed in {stage}")
        if stage == "poc" and version not in (None, ""):
            err(spec, "poc must not carry a version")
        if stage == "mature" and not re.fullmatch(r"\d+\.\d+\.\d+", str(version or "")):
            err(spec, "mature requires a semver version")
    if one(recs, "src") is None:
        errors.append(f"{rel}: missing `src` record")
    if one(recs, "ctx") is None:
        errors.append(f"{rel}: missing `ctx` record")

    reqs = [r for r in recs if r["t"] == "req"]
    if not reqs:
        errors.append(f"{rel}: at least one `req` record is required")
    seen = {}
    for r in reqs:
        rid = r.get("id", "")
        prefix = f"REQ-{spec_id.upper()}-"
        if not re.fullmatch(re.escape(prefix) + r"\d{3,}", rid):
            err(r, f"id must be {prefix}NNN")
        if rid in seen:
            err(r, f"duplicate id {rid}")
        seen[rid] = r
        for field in ("p", "s", "g", "w", "th"):
            if not r.get(field):
                err(r, f"missing `{field}`")
        if r.get("p") not in {"must", "should", "may"}:
            err(r, "p must be must, should, or may")
        if r.get("s") not in {"user", "repo", "global-skill", "agent (POC)"}:
            err(r, "s must be user, repo, global-skill, or agent (POC)")

    goals = [r for r in recs if r["t"] == "goal"]
    if not goals:
        errors.append(f"{rel}: system spec needs at least one `goal` record")
    covered = set()
    for r in goals:
        if not r.get("id"):
            err(r, "missing goal id")
        for target in r.get("maps", []):
            if target not in seen:
                err(r, f"maps to unknown {target}")
            covered.add(target)
    for rid in seen:
        if rid not in covered:
            warnings.append(f"{rel}: req {rid} is not covered by a goal")

    for r in recs:
        if r["t"] == "asm":
            if not r.get("basis"):
                err(r, "missing basis")
            if r.get("risk") not in {"low", "medium", "high"}:
                err(r, "risk must be low, medium, or high")
            if not CONFIRMED.fullmatch(str(r.get("conf", ""))):
                err(r, "conf must be agent (POC), user <date>, needs-human, or no")
            if not r.get("revisit"):
                err(r, "missing revisit")
            if r.get("risk") == "high" and not (
                    str(r.get("conf")).startswith("user, ") or r.get("conf") in {"agent (POC)", "needs-human"}):
                err(r, "high-risk fact needs a fence or a user confirmation")
        if r["t"] == "conf" and r.get("resolution") == "open":
            err(r, "open conflict")
        if r["t"] == "link":
            if r.get("rel") not in LINKS:
                err(r, "unknown rel")
            if not r.get("target"):
                err(r, "missing target")
        if r["t"] == "val":
            if r.get("result") not in {"pass", "blocked"}:
                err(r, "result must be pass or blocked")
            if not r.get("at"):
                err(r, "missing at")
            if not r.get("checklist"):
                err(r, "missing checklist")
            if not r.get("checks"):
                err(r, "missing checks")

    computed = digest(recs)
    h = one(recs, "hash") or {}
    if proposal:
        return errors, warnings, computed
    approvals = [r for r in recs if r["t"] == "approval"]
    if status != "approved" and approvals:
        errors.append(f"{rel}: approval records on a spec that is not approved")
    if status == "approved" and any(r["t"] == "val" for r in recs):
        errors.append(f"{rel}: approved spec must not carry a val record")
    if status != "approved" and h.get("approved"):
        errors.append(f"{rel}: hash.approved on a spec that is not approved")
    if status != "validated" and h.get("validated"):
        errors.append(f"{rel}: hash.validated on a spec that is not validated")
    if status not in {"validated", "approved"} and any(r["t"] == "val" for r in recs):
        errors.append(f"{rel}: val record on a spec that is not validated")
    if stage == "mature" and version:
        major = str(version).split(".")[0]
        if status == "approved" and not major.isdigit():
            err(spec, "approved version must be at least 1.0.0")
        if status == "approved" and major == "0":
            err(spec, "approved version must be at least 1.0.0")
        if status in {"draft", "validated"} and not str(version).startswith("0."):
            err(spec, "a mature candidate is 0.x")
    if status == "validated":
        val = one(recs, "val")
        if not val:
            errors.append(f"{rel}: validated spec needs a `val` record")
        elif val.get("result") != "pass":
            err(val, "validated spec needs Result: pass")
        if h.get("validated") != computed:
            errors.append(f"{rel}: hash.validated does not match the canonical hash")
    if status == "approved":
        if h.get("approved") != computed:
            errors.append(f"{rel}: hash.approved does not match the canonical hash")
        if not [r for r in recs if r["t"] == "approval"]:
            errors.append(f"{rel}: approved spec needs at least one `approval` record")
    return errors, warnings, computed


def scan_specs(root):
    found, dups = {}, []
    for path in sorted(Path(root).glob("specs/**/*.slf")):
        recs = load(path)
        spec = one(recs, "spec")
        if spec:
            sid = spec.get("id")
            if sid in found:
                dups.append((sid, path))
            else:
                found[sid] = {"path": path, "recs": recs,
                              "hash": digest(recs), "spec": spec}
    return found, dups


def front_matter(path):
    text = Path(path).read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    head = text[3:end]
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    return meta, text[end + 4:]


def check_plan(path, specs):
    rel = str(path)
    meta, _ = front_matter(path)
    errors = []
    for key in ("plan", "spec", "spec_sha", "status", "updated"):
        if not meta.get(key):
            errors.append(f"{rel}: missing `{key}`")
    if meta.get("status") not in {"draft", "ready", "done", "stale"}:
        errors.append(f"{rel}: status must be draft, ready, done, or stale")
    spec = specs.get(meta.get("spec"))
    if not spec:
        errors.append(f"{rel}: plan target {meta.get('spec')!r} does not exist")
        return errors
    if spec["spec"].get("status") not in {"validated", "approved"}:
        errors.append(f"{rel}: plan target is not validated or approved")
    if meta.get("status") in {"ready", "done"} and meta.get("spec_sha") != spec["hash"]:
        errors.append(f"{rel}: spec_sha does not match the spec's hash")
    return errors


def proposal_block(path):
    text = Path(path).read_text(encoding="utf-8")
    begin = text.find("<!-- BEGIN PROPOSED BODY -->")
    end = text.find("<!-- END PROPOSED BODY -->")
    if begin < 0 or end < 0 or end < begin:
        return None
    return text[begin + len("<!-- BEGIN PROPOSED BODY -->"):end].strip() + "\n"


def check_chg(path, specs):
    rel = str(path)
    meta, _ = front_matter(path)
    errors = []
    for key in ("id", "kind", "title", "target", "base_version", "base_sha",
                "bump", "risk", "compatibility", "result_status", "status",
                "owner", "consumers", "approvals", "notified", "proposal_sha"):
        if meta.get(key) is None or meta.get(key) == "":
            errors.append(f"{rel}: missing `{key}`")
    if meta.get("kind") != "change":
        errors.append(f"{rel}: kind must be change")
    if meta.get("bump") not in {"patch", "minor", "major"}:
        errors.append(f"{rel}: bump must be patch, minor, or major")
    if meta.get("risk") not in {"low", "medium", "high"}:
        errors.append(f"{rel}: risk must be low, medium, or high")
    if meta.get("compatibility") not in {"backward", "additive", "breaking"}:
        errors.append(f"{rel}: compatibility must be backward, additive, or breaking")
    if meta.get("result_status") not in {"approved", "deprecated"}:
        errors.append(f"{rel}: result_status must be approved or deprecated")
    text = Path(path).read_text(encoding="utf-8")
    if text.count("<!-- BEGIN PROPOSED BODY -->") != 1 or text.count("<!-- END PROPOSED BODY -->") != 1:
        errors.append(f"{rel}: need exactly one proposed-body marker pair")
    if not re.fullmatch(r"CHG-\d{8}-[0-9a-f]{8}-.+", meta.get("id", "")):
        errors.append(f"{rel}: id must be CHG-<YYYYMMDD>-<8hex>-<target>")
    if meta.get("status") not in {"proposed", "released"}:
        errors.append(f"{rel}: status must be proposed or released")
    body = proposal_block(path)
    if body is None:
        errors.append(f"{rel}: missing proposed-body markers")
        return errors
    try:
        precs = parse(body, rel)
    except SystemExit:
        return errors + [f"{rel}: proposal is not valid SLF"]
    perr, _, phash = check_spec(precs, rel, proposal=True)
    errors += perr
    if meta.get("proposal_sha") != phash:
        errors.append(f"{rel}: proposal_sha does not match the proposal's canonical hash")
    if meta.get("status") == "proposed":
        target = specs.get(meta.get("target"))
        if not target:
            errors.append(f"{rel}: target {meta.get('target')!r} does not exist")
            return errors
        if target["spec"].get("status") != "approved":
            errors.append(f"{rel}: target is not an approved baseline")
        if meta.get("base_sha") != target["hash"]:
            errors.append(f"{rel}: base_sha does not match the target's hash")
        if meta.get("base_version") != str(target["spec"].get("version")):
            errors.append(f"{rel}: base_version does not match the target's version")
    if meta.get("status") == "released":
        text = Path(path).read_text(encoding="utf-8")
        if not re.search(r"sha256:[0-9a-f]{12}", text):
            errors.append(f"{rel}: released change has no approval echo")
    return errors


def check_root(root):
    specs, dups = scan_specs(root)
    errors, warnings = [], []
    for sid, path in dups:
        errors.append(f"{path}: duplicate spec id {sid!r}")
    for sid, info in specs.items():
        e, w, _ = check_spec(info["recs"], str(info["path"]))
        errors += e; warnings += w
        for r in info["recs"]:
            if r["t"] == "link" and not str(r.get("target", "")).startswith(("http://", "https://")):
                if r.get("target") == sid:
                    errors.append(f"{info['path']}:{r['_line']}: spec links to itself")
                elif r.get("target") not in specs:
                    errors.append(f"{info['path']}:{r['_line']}: link target {r.get('target')!r} does not exist")

    plans = list(Path(root).glob("plans/*.md"))
    for path in plans:
        errors += check_plan(path, specs)
    changes = list(Path(root).glob("changes/*.md")) + list(Path(root).glob("changes/archive/*.md"))
    for path in changes:
        errors += check_chg(path, specs)
    for e in errors:
        print(f"block: {e}", file=sys.stderr)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    print(f"checked {len(specs)} spec(s), {len(plans)} plan(s), {len(changes)} change(s): "
          f"{len(errors)} block(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


def card(rec):
    t = rec["t"]
    if t == "spec":
        return (f'spec {rec["id"]} | {rec["stage"]} | {rec["status"]} | '
                f'{rec.get("owner")} | {rec.get("summary", "")}')
    if t == "ctx":
        ng = "; ".join(rec.get("non_goals", []))
        return f'ctx | {rec.get("text", "")}' + (f' | non-goals: {ng}' if ng else "")
    if t == "goal":
        return (f'goal {rec["id"]} | {rec.get("signal")} | {rec.get("scenario")} | '
                f'{rec.get("expect")} | {",".join(rec.get("maps", []))}')
    if t == "req":
        return (f'req {rec["id"]} | {rec.get("p")} | {rec.get("s")} | G:{rec.get("g")} | '
                f'W:{rec.get("w")} | T:{rec.get("th")}')
    if t == "asm":
        return f'asm {rec["id"]} | {rec.get("risk")} | {rec.get("conf")} | {rec.get("text")}'
    return dump([rec]).strip()


def ctx(recs, req_id=None):
    spec, base = one(recs, "spec"), one(recs, "ctx")
    if spec is None or base is None:
        die("ctx needs `spec` and `ctx` records")
    out = [spec, base]
    if req_id:
        sel = [r for r in recs if r["t"] == "req" and r.get("id") == req_id]
        if not sel:
            die(f"no requirement {req_id}")
        ids = {req_id}
        out += sel
        out += [r for r in recs if r["t"] == "goal" and ids & set(r.get("maps", []))]
        return out
    out += [r for r in recs if r["t"] in {"goal", "req", "asm", "dec", "conf", "link"}]
    return out


def render(recs):
    spec = one(recs, "spec") or {}
    ctx_rec = one(recs, "ctx") or {}
    src = one(recs, "src") or {}
    lines = [f"# {spec.get('title') or spec.get('id', '')}", ""]
    if spec.get("summary"):
        lines += [f"> {spec['summary']}", ""]
    lines += ["## Source", "", f"> {src.get('text', '')} ({src.get('at', '')})", ""]
    lines += ["## Context", "", ctx_rec.get("text", "")]
    if ctx_rec.get("non_goals"):
        lines += ["", "Non-goals: " + ", ".join(ctx_rec["non_goals"])]
    goals = [r for r in recs if r["t"] == "goal"]
    if goals:
        lines += ["", "## Acceptance", "",
                  "| Goal | Signal | Scenario | Expected | Maps to |", "|---|---|---|---|---|"]
        for g in goals:
            lines.append(f"| `{g.get('id')}` | {g.get('signal')} | {g.get('scenario')} | "
                         f"{g.get('expect')} | {', '.join(g.get('maps', []))} |")
    reqs = [r for r in recs if r["t"] == "req"]
    if reqs:
        lines += ["", "## Requirements"]
        for r in reqs:
            lines += ["", f"### {r.get('id')}: {r.get('title', '')}", "",
                      f"- **Priority:** {r.get('p')}", f"- **Source:** {r.get('s')}",
                      f"- **Given:** {r.get('g')}", f"- **When:** {r.get('w')}",
                      f"- **Then:** {r.get('th')}"]
    asms = [r for r in recs if r["t"] == "asm"]
    if asms:
        lines += ["", "## Assumptions", "",
                  "| # | Assumption | Basis | Risk | Confirmed | Revisit |", "|---|---|---|---|---|---|"]
        for r in asms:
            lines.append(f"| {r.get('id')} | {r.get('text')} | {r.get('basis')} | "
                         f"{r.get('risk')} | {r.get('conf')} | {r.get('revisit')} |")
    decs = [r for r in recs if r["t"] == "dec"]
    if decs:
        lines += ["", "## Agent Decisions", "",
                  "| # | Question | Chosen | Why | Alternatives | Reversible | Revisit |",
                  "|---|---|---|---|---|---|---|"]
        for r in decs:
            lines.append(f"| {r.get('id')} | {r.get('q')} | {r.get('chosen')} | {r.get('why')} | "
                         f"{', '.join(r.get('alt', []))} | {r.get('rev')} | {r.get('revisit')} |")
    return "\n".join(lines) + "\n"


def index(directory):
    rows = []
    for path in sorted(Path(directory).glob("specs/**/*.slf")):
        recs = load(path)
        spec = one(recs, "spec")
        if not spec:
            continue
        rows.append({
            "id": spec.get("id"), "stage": spec.get("stage"),
            "status": spec.get("status"), "owner": spec.get("owner"),
            "reqs": sum(1 for r in recs if r["t"] == "req"),
            "open_conflicts": sum(1 for r in recs if r["t"] == "conf" and r.get("resolution") == "open"),
            "hash": digest(recs)[:12],
        })
    print(json.dumps({"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                      "spec_count": len(rows)}, sort_keys=True))
    for row in rows:
        print(json.dumps(row, sort_keys=True, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "hash", "ctx", "render", "index"])
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--root", default=None)
    ap.add_argument("--req", default=None)
    ap.add_argument("--format", choices=["slf", "card"], default="slf")
    args = ap.parse_args()
    if args.cmd == "check":
        target = Path(args.root or args.path)
        if target.is_file():
            recs = load(target)
            errors, warnings, _ = check_spec(recs, str(target))
            for e in errors:
                print(f"block: {e}", file=sys.stderr)
            for w in warnings:
                print(f"warning: {w}", file=sys.stderr)
            print(f"checked 1 spec(s): {len(errors)} block(s), {len(warnings)} warning(s)")
            return 1 if errors else 0
        return check_root(str(target))
    if args.cmd == "index":
        index(args.path); return 0
    recs = load(args.path)
    if args.cmd == "hash":
        print(digest(recs)); return 0
    if args.cmd == "ctx":
        for r in ctx(recs, args.req):
            print(card(r) if args.format == "card" else dump([r]).strip())
        return 0
    if args.cmd == "render":
        sys.stdout.write(render(recs)); return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
