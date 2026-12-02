#!/usr/bin/env python3
"""specd IR prototype: a spec is JSONL records, one per line.

The canonical store is a single `spec.jsonl` per spec, plus a derived
`index.jsonl`. Records are line-addressable so an agent can read or replace one
record instead of the whole spec.

Commands:
  specd.py check  <spec.jsonl>     schema + references + hash
  specd.py hash   <spec.jsonl>     canonical hash (all records except `hash`)
  specd.py ctx    <spec.jsonl>     compact context; --req to select one requirement
  specd.py render <spec.jsonl>      Markdown view for audit (not canonical)
  specd.py stats  <spec.jsonl>     record and size report
  specd.py index  <dir>            one summary line per *.jsonl spec
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

TYPES = {
    "schema", "spec", "src", "ctx", "goal", "req", "asm", "dec", "conf",
    "link", "val", "hash", "approval", "notif",
}
RISKS = {"low", "medium", "high"}
CONFIRMED = re.compile(r"^(agent \(POC\)|user, \d{4}-\d{2}-\d{2}|needs-human|no)$")


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def load(path):
    recs = []
    for i, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError as exc:
            die(f"{path}:{i}: invalid JSON: {exc}")
        if not isinstance(rec, dict):
            die(f"{path}:{i}: a record must be an object")
        rec["_line"] = i
        recs.append(rec)
    return recs


def canon(recs):
    body = [r for r in recs if r.get("t") != "hash"]
    body.sort(key=lambda r: (r.get("t", ""), r.get("id", "")))
    return "\n".join(
        json.dumps({k: v for k, v in r.items() if k != "_line"}, sort_keys=True,
                   separators=(",", ":"), ensure_ascii=False)
        for r in body
    )


def digest(recs):
    return hashlib.sha256(canon(recs).encode("utf-8")).hexdigest()


def one(recs, t):
    found = [r for r in recs if r.get("t") == t]
    return found[0] if found else None


def err(errors, rec, msg):
    errors.append(f"{rec.get('t', '?')}:{rec.get('_line', '?')}: {msg}")


def check(recs, computed=None):
    errors, warnings = [], []
    for r in recs:
        if r.get("t") not in TYPES:
            err(errors, r, f"unknown record type {r.get('t')!r}")
    spec = one(recs, "spec")
    if spec is None:
        errors.append("missing `spec` record")
        return errors, warnings, ""
    spec_id = spec.get("id", "")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", spec_id):
        err(errors, spec, "id must be lower-kebab-case")
    if spec.get("kind") != "system":
        err(errors, spec, "kind must be `system`")
    stage = spec.get("stage", "poc")
    status = spec.get("status", "")
    if stage not in {"poc", "mature"}:
        err(errors, spec, "stage must be poc or mature")
    allowed = {"poc": {"draft", "validated", "deprecated"},
               "mature": {"draft", "validated", "approved", "deprecated"}}[stage]
    if status not in allowed:
        err(errors, spec, f"status {status!r} not allowed in {stage}")
    version = spec.get("version")
    if stage == "poc" and version is not None:
        err(errors, spec, "poc must not carry a version")
    if stage == "mature" and not re.fullmatch(r"\d+\.\d+\.\d+", str(version or "")):
        err(errors, spec, "mature requires a semver version")
    if one(recs, "src") is None:
        errors.append("missing `src` record")
    if one(recs, "ctx") is None:
        errors.append("missing `ctx` record")

    reqs = [r for r in recs if r.get("t") == "req"]
    if not reqs:
        errors.append("at least one `req` record is required")
    seen = {}
    for r in reqs:
        rid = r.get("id", "")
        prefix = f"REQ-{spec_id.upper()}-"
        if not re.fullmatch(re.escape(prefix) + r"\d{3,}", rid):
            err(errors, r, f"id must be {prefix}NNN")
        if rid in seen:
            err(errors, r, f"duplicate id {rid}")
        seen[rid] = r
        for field in ("p", "s", "g", "w", "th"):
            if not r.get(field):
                err(errors, r, f"missing `{field}`")
        if r.get("p") not in {"must", "should", "may"}:
            err(errors, r, "p must be must, should, or may")
        if r.get("s") not in {"user", "repo", "global-skill", "agent (POC)"}:
            err(errors, r, "s must be user, repo, global-skill, or agent (POC)")

    goals = [r for r in recs if r.get("t") == "goal"]
    if not goals:
        errors.append("system spec needs at least one `goal` record")
    covered = set()
    for r in goals:
        if not r.get("id"):
            err(errors, r, "missing goal id")
        for target in r.get("maps", []):
            if target not in seen:
                err(errors, r, f"maps to unknown {target}")
            covered.add(target)
    for rid in seen:
        if rid not in covered:
            warnings.append(f"req {rid} is not covered by a goal")

    for r in recs:
        if r.get("t") == "asm":
            if r.get("risk") not in RISKS:
                err(errors, r, "risk must be low, medium, or high")
            if not CONFIRMED.fullmatch(str(r.get("conf", ""))):
                err(errors, r, "conf must be agent (POC), user <date>, needs-human, or no")
            if not r.get("revisit"):
                err(errors, r, "missing revisit")
            if r.get("risk") == "high" and r.get("conf") not in {
                    "agent (POC)", "user", "needs-human"} and not str(r.get("conf", "")).startswith("user, "):
                err(errors, r, "high-risk fact needs a fence or a user confirmation")
        if r.get("t") == "conf" and r.get("resolution") == "open":
            err(errors, r, "open conflict")
        if r.get("t") == "link":
            if r.get("rel") not in {"depends-on", "relates-to", "supersedes", "superseded-by"}:
                err(errors, r, "unknown rel")
            if not r.get("target"):
                err(errors, r, "missing target")

    computed = computed or digest(recs)
    h = one(recs, "hash") or {}
    if status == "validated":
        val = one(recs, "val")
        if not val:
            errors.append("validated spec needs a `val` record")
        elif val.get("result") != "pass":
            err(errors, val, "validated spec needs Result: pass")
        if h.get("validated") != computed:
            errors.append("hash.validated does not match the canonical hash")
    if status == "approved":
        if h.get("approved") != computed:
            errors.append("hash.approved does not match the canonical hash")
        if not [r for r in recs if r.get("t") == "approval"]:
            errors.append("approved spec needs at least one `approval` record")
    return errors, warnings, computed


def ctx(recs, req_id=None):
    spec = one(recs, "spec")
    base = [r for r in recs if r.get("t") == "ctx"]
    if spec is None or not base:
        die("ctx needs `spec` and `ctx` records")
    out = [spec] + base
    if req_id:
        sel = [r for r in recs if r.get("t") == "req" and r.get("id") == req_id]
        if not sel:
            die(f"no requirement {req_id}")
        ids = {req_id}
        out += sel
        out += [r for r in recs if r.get("t") == "goal" and ids & set(r.get("maps", []))]
        return out
    out += [r for r in recs if r.get("t") in {"goal", "req", "asm", "dec", "conf", "link"}]
    return out


def card(rec):
    t = rec.get("t")
    if t == "spec":
        return (f'spec {rec.get("id")} | stage={rec.get("stage")} | status={rec.get("status")} '
                f'| owner={rec.get("owner")} | updated={rec.get("updated")} | {rec.get("summary", "")}')
    if t == "ctx":
        ng = "; ".join(rec.get("non_goals", []))
        return f'ctx | {rec.get("text", "")}' + (f' | non-goals: {ng}' if ng else "")
    if t == "goal":
        return (f'goal {rec.get("id")} | signal={rec.get("signal")} | scenario={rec.get("scenario")} '
                f'| expect={rec.get("expect")} | maps={",".join(rec.get("maps", []))}')
    if t == "req":
        return (f'req {rec.get("id")} | p={rec.get("p")} | s={rec.get("s")} | g={rec.get("g")} '
                f'| w={rec.get("w")} | th={rec.get("th")}')
    if t == "asm":
        return (f'asm {rec.get("id")} | risk={rec.get("risk")} | conf={rec.get("conf")} '
                f'| {rec.get("text")} | basis={rec.get("basis")} | revisit={rec.get("revisit")}')
    if t == "dec":
        return (f'dec {rec.get("id")} | q={rec.get("q")} | chosen={rec.get("chosen")} '
                f'| why={rec.get("why")} | alt={";".join(rec.get("alt", []))} | rev={rec.get("rev")}')
    return json.dumps(rec, sort_keys=True, ensure_ascii=False)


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
    goals = [r for r in recs if r.get("t") == "goal"]
    if goals:
        lines += ["", "## Acceptance", "", "| Goal | Signal | Scenario | Expected | Maps to |",
                  "|---|---|---|---|---|"]
        for g in goals:
            lines.append(f"| `{g.get('id')}` | {g.get('signal')} | {g.get('scenario')} | "
                         f"{g.get('expect')} | {', '.join(g.get('maps', []))} |")
    reqs = [r for r in recs if r.get("t") == "req"]
    if reqs:
        lines += ["", "## Requirements"]
        for r in reqs:
            lines += ["", f"### {r.get('id')}: {r.get('title', '')}", "",
                      f"- **Priority:** {r.get('p')}", f"- **Source:** {r.get('s')}",
                      f"- **Given:** {r.get('g')}", f"- **When:** {r.get('w')}",
                      f"- **Then:** {r.get('th')}"]
    asms = [r for r in recs if r.get("t") == "asm"]
    if asms:
        lines += ["", "## Assumptions", "", "| # | Assumption | Basis | Risk | Confirmed | Revisit |",
                  "|---|---|---|---|---|---|"]
        for r in asms:
            lines.append(f"| {r.get('id')} | {r.get('text')} | {r.get('basis')} | "
                         f"{r.get('risk')} | {r.get('conf')} | {r.get('revisit')} |")
    decs = [r for r in recs if r.get("t") == "dec"]
    if decs:
        lines += ["", "## Agent Decisions", "",
                  "| # | Question | Chosen | Why | Alternatives | Reversible | Revisit |",
                  "|---|---|---|---|---|---|---|"]
        for r in decs:
            lines.append(f"| {r.get('id')} | {r.get('q')} | {r.get('chosen')} | {r.get('why')} | "
                         f"{', '.join(r.get('alt', []))} | {r.get('rev')} | {r.get('revisit')} |")
    return "\n".join(lines) + "\n"


def stats(recs):
    path = Path(recs[0].get("_path", "")) if recs else None
    payload = "\n".join(json.dumps({k: v for k, v in r.items() if k != "_line"},
                                   ensure_ascii=False) for r in recs)
    chars = len(payload)
    words = len(payload.split())
    print(f"records: {len(recs)}")
    print(f"chars: {chars}")
    print(f"words: {words}")
    print(f"~tokens (chars/4): {chars // 4}")
    by = {}
    for r in recs:
        by[r.get("t")] = by.get(r.get("t"), 0) + 1
    print("by type:", ", ".join(f"{k}={v}" for k, v in sorted(by.items())))


def index(directory):
    for path in sorted(Path(directory).glob("*.jsonl")):
        recs = load(path)
        spec = one(recs, "spec")
        if not spec:
            continue
        line = {
            "id": spec.get("id"), "status": spec.get("status"),
            "owner": spec.get("owner"),
            "reqs": len([r for r in recs if r.get("t") == "req"]),
            "open_conflicts": len([r for r in recs if r.get("t") == "conf" and r.get("resolution") == "open"]),
            "hash": (one(recs, "hash") or {}).get("validated", "")[:12],
        }
        print(json.dumps(line, sort_keys=True, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "hash", "ctx", "render", "stats", "index"])
    ap.add_argument("path")
    ap.add_argument("--req", default=None)
    ap.add_argument("--format", choices=["jsonl", "card"], default="jsonl")
    args = ap.parse_args()
    if args.cmd == "index":
        index(args.path)
        return
    recs = load(args.path)
    for r in recs:
        r["_path"] = args.path
    if args.cmd == "hash":
        print(digest(recs))
        return
    if args.cmd == "ctx":
        for r in ctx(recs, args.req):
            if args.format == "card":
                print(card(r))
            else:
                print(json.dumps({k: v for k, v in r.items() if k != "_line"}, sort_keys=True,
                                 ensure_ascii=False))
        return
    if args.cmd == "render":
        sys.stdout.write(render(recs))
        return
    if args.cmd == "stats":
        stats(recs)
        return
    errors, warnings, computed = check(recs)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    for e in errors:
        print(f"block: {e}", file=sys.stderr)
    if errors:
        sys.exit(1)
    print(f"ok: {len(recs)} records, hash {computed[:12]}")


if __name__ == "__main__":
    main()
