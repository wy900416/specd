#!/usr/bin/env python3
"""SLF (spec line format) prototype.

One record per line, fields separated by `|`, `\\` escapes `\\`, `|`, `;`, and
newlines. Field positions are fixed by the schema below, so records stay dense.
Lists use `;` with `\\;` escapes.

    schema|specd/1
    req|REQ-URL-SHORTENER-001|Create a short code|must|user|an absolute http or https URL|the team member shortens it|the response contains a short code

Commands:
    slf.py check  <spec.slf>
    slf.py hash   <spec.slf>
    slf.py ctx    <spec.slf> [--req REQ-...] [--format slf|card]
    slf.py index  <dir>
    slf.py jsonl  <spec.slf>       convert to the JSONL prototype
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import specd  # reuse the schema/semantic checker from the JSONL prototype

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
LISTS = {"non_goals", "maps", "tests", "alt", "options", "findings", "consumers"}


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
        c = text[i]
        if c == "\\" and i + 1 < len(text):
            buf.append(text[i:i + 2]); i += 2; continue
        if c == sep:
            parts.append("".join(buf)); buf = []; i += 1; continue
        buf.append(c); i += 1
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


def parse(path):
    recs = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        fields = split_escaped(line)
        t = unesc(fields[0])
        if t not in SCHEMA:
            die(f"{path}:{n}: unknown record type {t!r}")
        names = SCHEMA[t]
        if len(fields) - 1 > len(names):
            die(f"{path}:{n}: too many fields for {t} ({len(fields) - 1} > {len(names)})")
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
            if name in LISTS:
                vals.append(";".join(esc(x) for x in value))
            else:
                vals.append(esc(value))
        lines.append("|".join([rec["t"]] + vals))
    return "\n".join(lines) + "\n"


def canon(recs):
    body = [r for r in recs if r["t"] != "hash"]
    body.sort(key=lambda r: (r["t"], str(r.get("id", ""))))
    return "".join(
        "|".join([r["t"]] + [
            (";".join(esc(x) for x in r.get(n, "")) if n in LISTS else esc(r.get(n, "")))
            for n in SCHEMA[r["t"]]]) + "\n"
        for r in body
    )


def digest(recs):
    return hashlib.sha256(canon(recs).encode("utf-8")).hexdigest()


def card(rec):
    t = rec["t"]
    if t == "spec":
        return f'spec {rec["id"]} | {rec["stage"]} | {rec["status"]} | {rec.get("owner")} | {rec.get("summary", "")}'
    if t == "ctx":
        ng = "; ".join(rec.get("non_goals", []))
        return f'ctx | {rec.get("text", "")}' + (f' | non-goals: {ng}' if ng else "")
    if t == "goal":
        return f'goal {rec["id"]} | {rec.get("signal")} | {rec.get("scenario")} | {rec.get("expect")} | {",".join(rec.get("maps", []))}'
    if t == "req":
        return f'req {rec["id"]} | {rec.get("p")} | {rec.get("s")} | G:{rec.get("g")} | W:{rec.get("w")} | T:{rec.get("th")}'
    if t == "asm":
        return f'asm {rec["id"]} | {rec.get("risk")} | {rec.get("conf")} | {rec.get("text")}'
    return dump([rec]).strip()


def check(recs):
    return specd.check(recs, computed=digest(recs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "hash", "ctx", "index", "jsonl"])
    ap.add_argument("path")
    ap.add_argument("--req", default=None)
    ap.add_argument("--format", choices=["slf", "card"], default="slf")
    args = ap.parse_args()
    if args.cmd == "index":
        for path in sorted(Path(args.path).glob("*.slf")):
            recs = parse(path)
            spec = next((r for r in recs if r["t"] == "spec"), None)
            if spec:
                print(json.dumps({"id": spec["id"], "status": spec["status"],
                                  "owner": spec.get("owner"),
                                  "reqs": sum(1 for r in recs if r["t"] == "req")},
                                 sort_keys=True))
        return
    recs = parse(args.path)
    if args.cmd == "hash":
        print(digest(recs)); return
    if args.cmd == "jsonl":
        out = [dict(r) for r in recs]
        for r in out:
            for n in LISTS:
                if n in r and not isinstance(r[n], list):
                    r[n] = []
            if not isinstance(r.get("rev"), bool) and "rev" in r:
                r["rev"] = str(r.get("rev")).lower() == "true"
        sys.stdout.write("\n".join(json.dumps(r, ensure_ascii=False) for r in recs) + "\n")
        return
    if args.cmd == "ctx":
        sel = specd.ctx(recs, args.req)
        for r in sel:
            print(card(r) if args.format == "card" else dump([r]).strip())
        return
    errors, warnings, computed = check(recs)
    for e in errors:
        print(f"block: {e}", file=sys.stderr)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)
    if errors:
        sys.exit(1)
    print(f"ok: {len(recs)} records, hash {computed[:12]}")


if __name__ == "__main__":
    main()
