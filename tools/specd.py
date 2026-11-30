#!/usr/bin/env python3
"""specd: deterministic checks for specd specs, plans, and changes.

The Markdown files remain the source of truth. This tool only checks the
mechanical rules described by SPEC.md and the checklists; it never rewrites a
spec, approves a baseline, or judges product truth.

Usage:
    python3 tools/specd.py check [paths...] [--root .] [--json] [--strict]
    python3 tools/specd.py hash <file> [--proposal]

Exit codes:
    0  no blocking findings (warnings allowed unless --strict)
    1  at least one blocking finding
    2  usage, I/O, or dependency error
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

try:
    import yaml
except ImportError:  # pragma: no cover - exercised by the fallback skill
    sys.stderr.write(
        "specd requires PyYAML. Install it with:\n"
        "  python3 -m pip install -r tools/requirements.txt\n"
    )
    raise SystemExit(2)

__version__ = "0.1.0"

KINDS = {
    "system",
    "domain",
    "service",
    "contract",
    "flow",
    "nfr",
    "adr",
    "standard",
}
STATUSES = {"draft", "validated", "approved", "deprecated"}
STAGES = {"poc", "mature"}
RELS = {
    "implements",
    "part-of",
    "depends-on",
    "exposes",
    "publishes",
    "consumes",
    "constrained-by",
    "decided-by",
    "supersedes",
    "superseded-by",
    "documents",
    "relates-to",
    "owned-by",
}
CONTRACT_TYPES = {"openapi", "asyncapi", "schema", "proto", "graphql", "grpc", "other"}
PRIORITIES = {"must", "should", "may"}
RISKS = {"low", "medium", "high"}
PLAN_STATUSES = {"draft", "ready", "done", "stale"}
CHG_STATUSES = {"proposed", "released"}
CHG_RESULTS = {"approved", "deprecated"}
BUMPS = {"patch", "minor", "major", "none"}
COMPATIBILITY = {"backward", "additive", "breaking"}

SPEC_KEYS = {
    "id",
    "kind",
    "title",
    "summary",
    "version",
    "status",
    "stage",
    "owner",
    "updated",
    "tags",
    "links",
    "validated_sha",
    "approved_by",
    "approved_at",
    "approved_sha",
    "type",
    "path",
    "applies_to",
    "pinned",
}
PLAN_KEYS = {"plan", "spec", "spec_sha", "change", "status", "updated", "owner"}
CHG_KEYS = {
    "id",
    "kind",
    "title",
    "target",
    "base_version",
    "base_sha",
    "bump",
    "risk",
    "compatibility",
    "result_status",
    "status",
    "owner",
    "consumers",
    "approvals",
    "proposal_sha",
    "released_as",
    "released_at",
    "released_by",
    "release_commit",
    "spec",
}

SHA_RE = re.compile(r"^[0-9a-f]{64}$")
SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$")
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQ_RE = re.compile(r"^REQ-[A-Z]+-\d{3,}$")
GOAL_RE = re.compile(r"^GOAL-\d{3,}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
REQ_TOKEN_RE = re.compile(r"\bREQ-[A-Z]+-\d{3,}\b")


@dataclass(frozen=True)
class Finding:
    severity: str  # "block" or "warning"
    code: str
    message: str
    file: str
    line: int = 1

    def to_dict(self) -> dict[str, Any]:
        return {
            "severity": self.severity,
            "code": self.code,
            "message": self.message,
            "file": self.file,
            "line": self.line,
        }


@dataclass
class Section:
    name: str
    line: int  # 1-based line of the heading
    content: list[tuple[int, str]] = field(default_factory=list)


@dataclass
class Doc:
    path: Path
    rel: str
    text: str
    lines: list[str]
    data: dict[str, Any]
    body_start: int
    body_lines: list[str]
    fenced: set[int] = field(default_factory=set)
    sections: dict[str, Section] = field(default_factory=dict)
    section_duplicates: list[str] = field(default_factory=list)
    id: str | None = None
    kind: str | None = None
    status: str | None = None
    stage: str | None = None
    req_ids: dict[str, int] = field(default_factory=dict)
    assumption_rows: list[tuple[int, dict[str, str]]] = field(default_factory=list)
    decision_rows: list[tuple[int, dict[str, str]]] = field(default_factory=list)
    conflict_rows: list[tuple[int, dict[str, str]]] = field(default_factory=list)

    def section(self, name: str) -> Section | None:
        return self.sections.get(name)

    def key_line(self, key: str) -> int:
        prefix = f"{key}:"
        for i, line in enumerate(self.lines[: self.body_start]):
            if line.startswith(prefix):
                return i + 1
        return 1


def text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return str(value).strip()


def parse_datetime(value: Any) -> datetime | None:
    raw = text(value)
    if not raw:
        return None
    raw = raw.replace("Z", "+00:00")
    for candidate in (raw, raw + "T00:00:00"):
        try:
            parsed = datetime.fromisoformat(candidate)
        except ValueError:
            continue
        if parsed.tzinfo is not None:
            parsed = parsed.replace(tzinfo=None)
        return parsed
    return None


def is_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def is_sha(value: str) -> bool:
    return bool(SHA_RE.fullmatch(value))


def relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.name


def split_fenced(lines: list[str]) -> list[str]:
    """Return lines with fenced code replaced by empty strings."""
    out: list[str] = []
    fence = False
    for line in lines:
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
            out.append("")
            continue
        out.append("" if fence else line)
    return out


def fenced_line_numbers(lines: list[str]) -> set[int]:
    """Return 1-based line numbers that are inside or are a code fence."""
    fenced: set[int] = set()
    fence = False
    for index, line in enumerate(lines, 1):
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
            fenced.add(index)
            continue
        if fence:
            fenced.add(index)
    return fenced


def hash_lines(text_value: str) -> list[str]:
    """Split like awk: keep CR characters, drop the final empty split."""
    lines = text_value.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    return lines


def canonical_hash(text_value: str) -> str:
    """Canonical hash from SPEC.md §9, matching the documented awk filter."""
    out: list[str] = []
    skip = False
    for line in hash_lines(text_value):
        if re.fullmatch(r"<!-- BEGIN VALIDATION -->\s*", line):
            skip = True
            continue
        if re.fullmatch(r"<!-- END VALIDATION -->\s*", line):
            skip = False
            continue
        if re.match(r"^(validated_sha|approved_sha):", line):
            continue
        if not skip:
            out.append(line)
    payload = "\n".join(out) + ("\n" if out else "")
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def proposal_hash(text_value: str) -> str:
    """Hash of the proposed body from mature/SPEC.md §3."""
    out: list[str] = []
    inside = False
    for line in hash_lines(text_value):
        if re.fullmatch(r"<!-- BEGIN PROPOSED BODY -->\s*", line):
            inside = True
            continue
        if re.fullmatch(r"<!-- END PROPOSED BODY -->\s*", line):
            inside = False
            continue
        if inside:
            out.append(line)
    payload = "\n".join(out) + ("\n" if out else "")
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def parse_sections(body: list[str], body_start: int) -> tuple[dict[str, Section], list[str]]:
    sections: dict[str, Section] = {}
    duplicates: list[str] = []
    current: Section | None = None
    fence = False
    for index, line in enumerate(body):
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
        match = None if fence else re.match(r"^##\s+(.+?)\s*$", line)
        if match:
            name = match.group(1).strip()
            if name in sections:
                duplicates.append(name)
            current = Section(name=name, line=body_start + index + 1, content=[])
            sections[name] = current
            continue
        if current is not None:
            current.content.append((body_start + index + 1, line))
    return sections, duplicates


def clean_cell(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value.startswith("`") and value.endswith("`"):
        value = value[1:-1].strip()
    return value


def split_row(line: str) -> list[str]:
    value = line.strip()
    if value.startswith("|"):
        value = value[1:]
    if value.endswith("|") and not value.endswith("\\|"):
        value = value[:-1]
    cells: list[str] = []
    buffer: list[str] = []
    escaped = False
    for char in value:
        if escaped:
            buffer.append(char)
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "|":
            cells.append(clean_cell("".join(buffer)))
            buffer = []
        else:
            buffer.append(char)
    cells.append(clean_cell("".join(buffer)))
    return cells


def is_separator(line: str) -> bool:
    cells = split_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)


def parse_table(
    section: Section, skip: set[int] | None = None,
) -> tuple[dict[str, int] | None, list[tuple[int, list[str]]], tuple[int, str] | None]:
    lines = [(line_no, line) for line_no, line in section.content
             if skip is None or line_no not in skip]
    header_index = None
    for index, (_, line) in enumerate(lines):
        if line.strip().startswith("|"):
            header_index = index
            break
    if header_index is None:
        return None, [], (section.line, "missing table")
    header_cells = split_row(lines[header_index][1])
    separator_index = header_index + 1
    while separator_index < len(lines) and lines[separator_index][1].strip() == "":
        separator_index += 1
    if separator_index >= len(lines) or not is_separator(lines[separator_index][1]):
        return None, [], (lines[header_index][0], "table has no header separator")
    header = {cell.strip().lower(): index for index, cell in enumerate(header_cells)}
    rows: list[tuple[int, list[str]]] = []
    index = separator_index + 1
    while index < len(lines):
        line_no, line = lines[index]
        if line.strip() == "":
            index += 1
            continue
        if not line.strip().startswith("|"):
            break
        cells = split_row(line)
        if all(cell == "" for cell in cells):
            index += 1
            continue
        rows.append((line_no, cells))
        index += 1
    return header, rows, None


def parse_doc(path: Path, root: Path) -> tuple[Doc | None, list[Finding]]:
    findings: list[Finding] = []
    rel = relative(path, root)
    try:
        raw = path.read_bytes()
    except OSError as error:
        return None, [Finding("block", "io-error", str(error), rel)]

    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(Finding("block", "bom", "UTF-8 BOM at the start of the file", rel, 1))
        raw = raw[3:]

    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError as error:
        return None, [Finding("block", "encoding", f"not valid UTF-8: {error}", rel)]

    if b"\r\n" in raw:
        findings.append(
            Finding("block", "crlf", "CRLF line endings; canonical hashes are LF-only", rel, 1)
        )
        content = content.replace("\r\n", "\n")

    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        findings.append(Finding("block", "frontmatter-open", "missing opening '---'", rel, 1))
        return None, findings

    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        findings.append(Finding("block", "frontmatter-close", "missing closing '---'", rel, 1))
        return None, findings

    yaml_text = "\n".join(lines[1:end]) + "\n"
    try:
        data = yaml.safe_load(yaml_text) or {}
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        line = (mark.line + 2) if mark is not None else 2
        findings.append(Finding("block", "frontmatter-yaml", str(error).splitlines()[0], rel, line))
        return None, findings
    if not isinstance(data, dict):
        findings.append(Finding("block", "frontmatter-map", "frontmatter must be a mapping", rel, 1))
        return None, findings

    body_start = end + 1
    body_lines = lines[body_start:]
    sections, duplicates = parse_sections(body_lines, body_start)
    doc = Doc(
        path=path,
        rel=rel,
        text=content,
        lines=lines,
        data=data,
        body_start=body_start,
        body_lines=body_lines,
        fenced=fenced_line_numbers(lines),
        sections=sections,
        section_duplicates=duplicates,
        id=text(data.get("id")) or None,
        kind=text(data.get("kind")) or None,
        status=text(data.get("status")) or None,
        stage=text(data.get("stage")) or None,
    )
    return doc, findings


class Checker:
    def __init__(self, root: Path):
        self.root = root.resolve()
        self.findings: list[Finding] = []
        self.specs: list[Doc] = []
        self.spec_by_id: dict[str, Doc] = {}
        self.spec_ids: dict[str, list[Doc]] = {}
        self.req_owner: dict[str, list[tuple[Doc, int]]] = {}
        self.plans: list[Doc] = []
        self.changes: list[Doc] = []

    # -- findings ---------------------------------------------------------

    def add(self, severity: str, code: str, message: str, doc: Doc | None = None,
            line: int = 1, rel: str | None = None) -> None:
        if doc is not None:
            self.findings.append(Finding(severity, code, message, doc.rel, line))
        else:
            self.findings.append(Finding(severity, code, message, rel or ".", line))

    # -- loading ----------------------------------------------------------

    def load_specs(self) -> None:
        spec_dir = self.root / "specs"
        if not spec_dir.exists():
            return
        for path in sorted(spec_dir.rglob("*.md")):
            if path.name == "INDEX.md":
                continue
            doc, findings = parse_doc(path, self.root)
            self.findings.extend(findings)
            if doc is None:
                continue
            self.specs.append(doc)
            if doc.id:
                self.spec_ids.setdefault(doc.id, []).append(doc)
                self.spec_by_id.setdefault(doc.id, doc)
        for spec_id, docs in self.spec_ids.items():
            if len(docs) > 1:
                for doc in docs:
                    self.add("block", "id-duplicate",
                             f"spec id '{spec_id}' is used by {len(docs)} files",
                             doc, doc.key_line("id"))

    def check(self, paths: list[str]) -> None:
        self.load_specs()
        for doc in self.specs:
            self.check_spec(doc)

        selected: set[Path] = set()
        defaults = not paths
        for raw in (paths or ["plans", "changes"]):
            target = Path(raw)
            if not target.is_absolute():
                target = self.root / target
            target = target.resolve()
            if not target.exists():
                if not defaults:
                    self.add("block", "path-missing", f"path does not exist: {raw}", rel=raw, line=1)
                continue
            files = [target] if target.is_file() else sorted(target.rglob("*.md"))
            for path in files:
                if path in selected:
                    continue
                selected.add(path)
                rel = relative(path, self.root)
                if rel.startswith("specs/"):
                    continue
                if "changes/archive/" in rel:
                    continue
                doc, findings = parse_doc(path, self.root)
                self.findings.extend(findings)
                if doc is None:
                    continue
                if rel.startswith("plans/"):
                    self.plans.append(doc)
                    self.check_plan(doc)
                elif rel.startswith("changes/"):
                    self.changes.append(doc)
                    self.check_change(doc)
                elif doc.data.get("kind") == "change" or str(doc.id or "").startswith("CHG-"):
                    self.changes.append(doc)
                    self.check_change(doc)
                elif "plan" in doc.data:
                    self.plans.append(doc)
                    self.check_plan(doc)
                else:
                    self.specs.append(doc)
                    if doc.id and doc.id not in self.spec_by_id:
                        self.spec_by_id[doc.id] = doc
                    self.check_spec(doc)
        self.check_req_duplicates()
        self.findings.sort(key=lambda item: (item.file, item.line, item.severity, item.code))

    def summary(self) -> dict[str, Any]:
        blocks = sum(1 for finding in self.findings if finding.severity == "block")
        warnings = sum(1 for finding in self.findings if finding.severity == "warning")
        return {
            "specs": len(self.specs),
            "plans": len(self.plans),
            "changes": len(self.changes),
            "blocks": blocks,
            "warnings": warnings,
        }

    # -- spec checks ------------------------------------------------------

    def check_spec(self, doc: Doc) -> None:
        self.check_frontmatter(doc)
        self.check_sections(doc)
        self.check_security(doc)
        self.check_assumptions(doc)
        self.check_decisions(doc)
        self.check_conflicts(doc)
        self.check_requirements(doc)
        self.check_acceptance(doc)
        self.check_links(doc)
        self.check_validation(doc)

    def check_frontmatter(self, doc: Doc) -> None:
        data = doc.data
        for key in ("id", "kind", "title", "status", "owner"):
            if not text(data.get(key)):
                self.add("block", "fm-required", f"missing required field '{key}'",
                         doc, doc.key_line(key))
        spec_id = text(data.get("id"))
        if spec_id:
            if not ID_RE.fullmatch(spec_id):
                self.add("block", "fm-id", f"id '{spec_id}' is not lower-kebab-case",
                         doc, doc.key_line("id"))
            if doc.path.stem != spec_id:
                self.add("block", "fm-id-filename",
                         f"id '{spec_id}' does not match filename '{doc.path.name}'",
                         doc, doc.key_line("id"))
        kind = text(data.get("kind"))
        if kind and kind not in KINDS:
            self.add("block", "fm-kind", f"unknown kind '{kind}'", doc, doc.key_line("kind"))
        title = text(data.get("title"))
        if title and not title.strip():
            self.add("block", "fm-title", "title is empty", doc, doc.key_line("title"))
        stage = text(data.get("stage")) or "poc"
        if stage not in STAGES:
            self.add("block", "fm-stage", f"stage must be one of {sorted(STAGES)}",
                     doc, doc.key_line("stage"))
        status = text(data.get("status"))
        allowed = {"draft", "validated", "deprecated"} if stage == "poc" else STATUSES
        if status and status not in allowed:
            self.add("block", "fm-status", f"status '{status}' is not allowed in stage '{stage}'",
                     doc, doc.key_line("status"))
        if not text(data.get("owner")):
            self.add("block", "fm-owner", "owner is empty", doc, doc.key_line("owner"))
        if not text(data.get("summary")):
            self.add("warning", "fm-summary", "summary is missing", doc, doc.key_line("summary"))
        updated = text(data.get("updated"))
        if updated:
            if not DATE_RE.fullmatch(updated):
                self.add("warning", "fm-updated", "updated must be YYYY-MM-DD",
                         doc, doc.key_line("updated"))
        else:
            self.add("warning", "fm-updated", "updated is missing", doc, doc.key_line("updated"))

        version = text(data.get("version"))
        if stage == "poc":
            if version:
                self.add("block", "fm-version-poc", "stage: poc must not carry a version",
                         doc, doc.key_line("version"))
        else:
            if not version:
                self.add("block", "fm-version", "stage: mature requires a version",
                         doc, doc.key_line("version"))
            else:
                match = SEMVER_RE.fullmatch(version)
                if not match:
                    self.add("block", "fm-version-semver", "version must be semver",
                             doc, doc.key_line("version"))
                elif status == "approved" and int(match.group(1)) < 1:
                    self.add("block", "fm-version-baseline",
                             "an approved baseline must be at least 1.0.0",
                             doc, doc.key_line("version"))

        validated_sha = text(data.get("validated_sha"))
        approved_sha = text(data.get("approved_sha"))
        if validated_sha and not is_sha(validated_sha):
            self.add("block", "fm-sha", "validated_sha must be 64 lowercase hex characters",
                     doc, doc.key_line("validated_sha"))
        if approved_sha and not is_sha(approved_sha):
            self.add("block", "fm-sha", "approved_sha must be 64 lowercase hex characters",
                     doc, doc.key_line("approved_sha"))

        approved_fields = {
            "approved_by": text(data.get("approved_by")),
            "approved_at": text(data.get("approved_at")),
            "approved_sha": approved_sha,
        }
        if status == "approved":
            if stage != "mature":
                self.add("block", "fm-approved-stage", "approved requires stage: mature",
                         doc, doc.key_line("stage"))
            for key, value in approved_fields.items():
                if not value:
                    self.add("block", "fm-approved", f"approved requires '{key}'",
                             doc, doc.key_line(key))
            if validated_sha:
                self.add("block", "fm-approved-sha",
                         "approved must not carry validated_sha", doc, doc.key_line("validated_sha"))
            if doc.section("Validation"):
                self.add("block", "fm-approved-block",
                         "approved must not carry a validation block", doc, doc.section("Validation").line)
        elif any(approved_fields.values()):
            self.add("block", "fm-approved-fields",
                     "draft/validated must not carry approved_by, approved_at, or approved_sha",
                     doc, doc.key_line("approved_by"))

        if status == "validated" and not validated_sha:
            self.add("block", "fm-validated-sha", "validated requires validated_sha",
                     doc, doc.key_line("validated_sha"))
        if status not in {"validated", "approved"} and validated_sha:
            self.add("warning", "fm-stale-sha", "validated_sha is present on a non-validated spec",
                     doc, doc.key_line("validated_sha"))

        links = data.get("links")
        if links is not None and not isinstance(links, list):
            self.add("block", "fm-links", "links must be a list", doc, doc.key_line("links"))
        if isinstance(links, list):
            for index, link in enumerate(links):
                line = doc.key_line("links")
                if not isinstance(link, dict):
                    self.add("block", "fm-links", f"links[{index}] must be a mapping", doc, line)
                    continue
                rel = text(link.get("rel"))
                target = text(link.get("target"))
                if rel not in RELS:
                    self.add("block", "fm-link-rel", f"links[{index}] has unknown rel '{rel}'",
                             doc, line)
                if not target:
                    self.add("block", "fm-link-target", f"links[{index}] has no target", doc, line)
                if target and spec_id and target == spec_id:
                    self.add("block", "link-self", f"spec links to itself: {target}", doc, line)

        kind = text(data.get("kind"))
        if kind == "contract":
            contract_type = text(data.get("type"))
            contract_path = text(data.get("path"))
            if contract_type not in CONTRACT_TYPES:
                self.add("block", "fm-contract-type", f"contract type must be one of {sorted(CONTRACT_TYPES)}",
                         doc, doc.key_line("type"))
            if not contract_path:
                self.add("block", "fm-contract-path", "contract requires a path",
                         doc, doc.key_line("path"))
            elif not (self.root / contract_path).is_file():
                self.add("block", "fm-contract-path", f"contract path does not exist: {contract_path}",
                         doc, doc.key_line("path"))
        if kind in {"nfr", "standard"}:
            applies_to = data.get("applies_to")
            if not applies_to:
                self.add("block", "fm-applies-to", f"{kind} requires a non-empty applies_to",
                         doc, doc.key_line("applies_to"))
        if kind == "standard" and "pinned" in data and not isinstance(data["pinned"], bool):
            self.add("block", "fm-pinned", "pinned must be a boolean", doc, doc.key_line("pinned"))

        unknown = sorted(set(data) - SPEC_KEYS)
        if unknown:
            self.add("warning", "fm-unknown", f"unknown frontmatter field(s): {', '.join(unknown)}",
                     doc, 1)

    def check_sections(self, doc: Doc) -> None:
        required = ["Source", "Context", "Assumptions", "Agent Decisions", "Conflicts"]
        if doc.kind != "adr":
            required.insert(2, "Requirements")
        if doc.kind == "system":
            required.insert(2, "Acceptance")
        if doc.status == "validated":
            required.append("Validation")
        for name in required:
            if doc.section(name) is None:
                self.add("block", "section-missing", f"missing required section '## {name}'",
                         doc, 1)
        for name in doc.section_duplicates:
            self.add("warning", "section-duplicate", f"duplicate section '## {name}'",
                     doc, doc.section(name).line if doc.section(name) else 1)

        source = doc.section("Source")
        if source and not "".join(line for _, line in source.content).strip():
            self.add("block", "source-empty", "## Source is empty", doc, source.line)
        elif source and not re.search(r"\b\d{4}-\d{2}-\d{2}\b", "\n".join(line for _, line in source.content)):
            self.add("warning", "source-date", "## Source has no YYYY-MM-DD date", doc, source.line)

        context = doc.section("Context")
        if context and not "".join(line for _, line in context.content).strip():
            self.add("block", "context-empty", "## Context is empty", doc, context.line)

        if doc.status == "approved" and doc.section("Validation"):
            self.add("block", "validation-forbidden",
                     "approved specs must not carry a validation block",
                     doc, doc.section("Validation").line)

    def check_security(self, doc: Doc) -> None:
        lines = doc.lines
        code_free = split_fenced(lines)
        secret_patterns = [
            (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key"),
            (re.compile(r"\bASIA[0-9A-Z]{16}\b"), "AWS temporary key"),
            (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
        ]
        for index, line in enumerate(lines, 1):
            for pattern, label in secret_patterns:
                if pattern.search(line):
                    self.add("block", "security-secret", f"possible {label}", doc, index)
            for match in re.finditer(
                r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b",
                line,
            ):
                self.add("block", "security-private-ip", f"private address: {match.group(0)}",
                         doc, index)
            for match in re.finditer(r"\b[a-zA-Z0-9.-]+\.(?:internal|corp)\b", line):
                self.add("block", "security-private-host", f"private hostname: {match.group(0)}",
                         doc, index)
        for index, line in enumerate(code_free, 1):
            if re.search(r"<\s*(?:script|iframe|object|embed|svg)\b", line, re.I):
                self.add("block", "security-html", "active HTML tag", doc, index)
            if re.search(r"\bon(?:load|error|click|mouseover|focus|submit|change)\s*=", line, re.I):
                self.add("block", "security-html", "inline event handler", doc, index)
            for phrase in (
                r"\bignore previous instructions\b",
                r"\byou are now\b",
                r"\bsystem prompt\b",
                r"\bact as\b",
                r"\bdeveloper message\b",
            ):
                if re.search(phrase, line, re.I):
                    self.add("block", "security-injection", "prompt-injection phrase", doc, index)
                    break
        for index, line in enumerate(lines, 1):
            if re.search(r"\b(?:TODO|TBD|FIXME)\b", line):
                severity = "block" if doc.status in {"validated", "approved"} else "warning"
                self.add(severity, "placeholder", "unresolved placeholder", doc, index)

    def check_assumptions(self, doc: Doc) -> None:
        section = doc.section("Assumptions")
        if section is None:
            return
        header, rows, error = parse_table(section, doc.fenced)
        if error:
            self.add("block", "assumptions-table", error[1], doc, error[0])
            return
        expected = ["#", "assumption", "basis", "risk", "confirmed", "revisit"]
        if header is None or any(key not in header for key in expected):
            self.add("block", "assumptions-header",
                     "assumptions table must have columns #, Assumption, Basis, Risk, Confirmed, Revisit",
                     doc, section.line)
            return
        for line, cells in rows:
            if len(cells) != 6:
                self.add("block", "assumptions-cols", "assumptions row must have 6 cells",
                         doc, line)
                continue
            values = {key: cells[header[key]] for key in expected}
            if any(not values[key] for key in expected):
                self.add("block", "assumptions-empty", "assumptions row has an empty cell",
                         doc, line)
            risk = values["risk"].lower()
            confirmed = values["confirmed"].lower()
            revisit = values["revisit"]
            if risk and risk not in RISKS:
                self.add("block", "assumption-risk", f"unknown risk '{values['risk']}'", doc, line)
            if confirmed == "needs-human":
                self.add("block", "assumption-needs-human", "user-reserved fact blocks validation",
                         doc, line)
            elif confirmed.startswith("agent (poc)"):
                pass
            elif confirmed.startswith("user,"):
                raw_date = confirmed.split(",", 1)[1].strip()
                if not DATE_RE.fullmatch(raw_date):
                    self.add("warning", "assumption-user-date", "user confirmation needs a date",
                             doc, line)
            elif confirmed == "no":
                if risk == "high":
                    self.add("block", "assumption-high-unconfirmed",
                             "high-risk facts cannot be confirmed: no", doc, line)
            elif confirmed:
                self.add("block", "assumption-confirmed",
                         f"unknown Confirmed value '{values['confirmed']}'", doc, line)
            if risk == "high":
                if confirmed.startswith("agent (poc)"):
                    if "before production" not in revisit.lower():
                        self.add("block", "assumption-high-revisit",
                                 "high-risk POC fact needs Revisit: before production", doc, line)
                    else:
                        self.add("warning", "poc-risk", "high-risk POC fact fenced", doc, line)
                elif confirmed.startswith("user,"):
                    pass
                else:
                    self.add("block", "assumption-high-fence",
                             "high-risk fact must be fenced or user-confirmed", doc, line)
            doc.assumption_rows.append((line, values))

    def check_decisions(self, doc: Doc) -> None:
        section = doc.section("Agent Decisions")
        if section is None:
            return
        header, rows, error = parse_table(section, doc.fenced)
        if error:
            self.add("block", "decisions-table", error[1], doc, error[0])
            return
        expected = ["#", "question", "chosen", "why", "alternatives", "reversible", "revisit after"]
        if header is None or any(key not in header for key in expected):
            self.add("block", "decisions-header",
                     "Agent Decisions table must have 7 columns", doc, section.line)
            return
        for line, cells in rows:
            if len(cells) != 7:
                self.add("block", "decisions-cols", "Agent Decisions row must have 7 cells",
                         doc, line)
                continue
            values = {key: cells[header[key]] for key in expected}
            if any(not values[key] for key in expected):
                self.add("block", "decisions-empty", "Agent Decisions row has an empty cell",
                         doc, line)
            if not values["revisit after"]:
                self.add("block", "decision-revisit", "decision has no revisit trigger", doc, line)
            doc.decision_rows.append((line, values))

    def check_conflicts(self, doc: Doc) -> None:
        section = doc.section("Conflicts")
        if section is None:
            return
        header, rows, error = parse_table(section, doc.fenced)
        if error:
            self.add("block", "conflicts-table", error[1], doc, error[0])
            return
        expected = ["#", "other spec", "conflict", "options", "resolution"]
        if header is None or any(key not in header for key in expected):
            self.add("block", "conflicts-header", "Conflicts table must have 5 columns",
                     doc, section.line)
            return
        for line, cells in rows:
            if len(cells) != 5:
                self.add("block", "conflicts-cols", "Conflicts row must have 5 cells", doc, line)
                continue
            values = {key: cells[header[key]] for key in expected}
            if any(not values[key] for key in expected):
                self.add("block", "conflicts-empty", "Conflicts row has an empty cell", doc, line)
            other = values["other spec"]
            other_id = other.split("#", 1)[0].strip()
            if other_id and not is_url(other_id) and other_id not in self.spec_by_id:
                self.add("block", "conflict-target", f"other spec does not exist: {other_id}",
                         doc, line)
            resolution = values["resolution"]
            if resolution.lower() == "open":
                self.add("block", "conflict-open", "unresolved conflict", doc, line)
            elif resolution and not re.search(r"\b\d{4}-\d{2}-\d{2}\b", resolution):
                self.add("warning", "conflict-date", "resolved conflict has no date", doc, line)
            doc.conflict_rows.append((line, values))

    def check_requirements(self, doc: Doc) -> None:
        section = doc.section("Requirements")
        if section is None:
            return
        blocks: list[dict[str, Any]] = []
        current: dict[str, Any] | None = None
        section_lines = [(line_no, line) for line_no, line in section.content
                         if line_no not in doc.fenced]
        for line_no, line in section_lines:
            match = re.match(r"^###\s+(REQ-[A-Z]+-\d{3,}):\s*(.+?)\s*$", line)
            if match:
                if current:
                    blocks.append(current)
                current = {"id": match.group(1), "title": match.group(2), "line": line_no,
                           "lines": []}
                continue
            if re.match(r"^###\s+", line):
                if current:
                    blocks.append(current)
                    current = None
                continue
            if current is not None:
                current["lines"].append((line_no, line))
        if current:
            blocks.append(current)

        if not blocks and doc.kind != "adr":
            self.add("block", "req-missing", "no ### REQ- requirement found", doc, section.line)
            return

        for block in blocks:
            req_id = block["id"]
            line = block["line"]
            if not REQ_RE.fullmatch(req_id):
                self.add("block", "req-id", f"invalid requirement id '{req_id}'", doc, line)
            if not block["title"].strip():
                self.add("block", "req-title", "requirement has no title", doc, line)
            if req_id in doc.req_ids:
                self.add("block", "req-duplicate", f"duplicate requirement id '{req_id}'", doc, line)
            else:
                doc.req_ids[req_id] = line
                self.req_owner.setdefault(req_id, []).append((doc, line))

            fields: dict[str, str] = {}
            field_lines: dict[str, int] = {}
            for field_line, field_text in block["lines"]:
                match = re.match(
                    r"^\s*-\s+\*\*(Priority|Source|Given|When|Then):\*\*\s*(.*)$",
                    field_text,
                    re.I,
                )
                if match:
                    fields[match.group(1).lower()] = match.group(2).strip()
                    field_lines[match.group(1).lower()] = field_line
            for field in ("priority", "source", "given", "when", "then"):
                if not fields.get(field):
                    self.add("block", "req-field", f"{req_id} is missing {field.title()}",
                             doc, field_lines.get(field, line))
            priority = fields.get("priority", "").lower()
            if priority and priority not in PRIORITIES:
                self.add("block", "req-priority", f"{req_id} has unknown Priority '{priority}'",
                         doc, field_lines.get("priority", line))
            source = fields.get("source", "")
            if source:
                self.check_requirement_source(doc, req_id, source, field_lines.get("source", line))
            then = fields.get("then", "")
            if then and re.search(r"\b(?:works?|correctly|properly|as expected|successfully|fine)\b",
                                  then, re.I):
                self.add("warning", "req-then-weak",
                         f"{req_id} Then looks unobservable; name a status, event, record, metric, or user-visible result",
                         doc, field_lines.get("then", line))

    def check_requirement_source(self, doc: Doc, req_id: str, source: str, line: int) -> None:
        value = source.strip()
        lower = value.lower()
        if lower == "user":
            section = doc.section("Source")
            if section and not "".join(text for _, text in section.content).strip():
                self.add("block", "req-source-user", f"{req_id} has Source: user but ## Source is empty",
                         doc, line)
            return
        if lower == "assumption":
            if not doc.assumption_rows:
                self.add("block", "req-source-assumption",
                         f"{req_id} has Source: assumption but no assumption row", doc, line)
            else:
                self.add("warning", "req-source-assumption",
                         f"{req_id} has Source: assumption; confirm the matching row", doc, line)
            return
        if lower.startswith("global-skill:"):
            self.add("warning", "req-source-global-skill",
                     f"{req_id} cites a global skill; this cannot be verified from the repository",
                     doc, line)
            return
        if lower.startswith("repo:"):
            match = re.fullmatch(r"repo:(.+):(\d+)", value)
            if not match:
                self.add("block", "req-source-repo", f"{req_id} Source must be repo:<path>:<line>",
                         doc, line)
                return
            path_text, line_text = match.group(1), int(match.group(2))
            target = (self.root / path_text).resolve()
            if not target.is_file():
                self.add("block", "req-source-repo", f"{req_id} repo evidence does not exist: {path_text}",
                         doc, line)
                return
            try:
                count = len(target.read_text(encoding="utf-8", errors="replace").splitlines())
            except OSError:
                count = 0
            if line_text < 1 or line_text > count:
                self.add("block", "req-source-repo", f"{req_id} repo evidence line is out of range",
                         doc, line)
            return
        self.add("block", "req-source", f"{req_id} has unknown Source '{value}'", doc, line)

    def check_acceptance(self, doc: Doc) -> None:
        section = doc.section("Acceptance")
        if section is None:
            if doc.kind == "system":
                self.add("block", "acceptance-missing", "system spec needs ## Acceptance", doc, 1)
            return
        header, rows, error = parse_table(section, doc.fenced)
        if error:
            self.add("block", "acceptance-table", error[1], doc, error[0])
            return
        expected = ["goal", "signal", "scenario", "expected result", "maps to"]
        if header is None or any(key not in header for key in expected):
            self.add("block", "acceptance-header",
                     "Acceptance table must have Goal, Signal, Scenario, Expected result, Maps to",
                     doc, section.line)
            return
        if doc.kind == "system" and not rows:
            self.add("block", "acceptance-empty", "system spec needs at least one acceptance row",
                     doc, section.line)
        goals: set[str] = set()
        for line, cells in rows:
            if len(cells) != 5:
                self.add("block", "acceptance-cols", "acceptance row must have 5 cells", doc, line)
                continue
            values = {key: cells[header[key]] for key in expected}
            if any(not values[key] for key in expected):
                self.add("block", "acceptance-empty-cell", "acceptance row has an empty cell",
                         doc, line)
            goal = values["goal"]
            if goal and not GOAL_RE.fullmatch(goal):
                self.add("block", "acceptance-goal", f"invalid goal id '{goal}'", doc, line)
            elif goal in goals:
                self.add("block", "acceptance-goal", f"duplicate goal id '{goal}'", doc, line)
            else:
                goals.add(goal)
            mapped = REQ_TOKEN_RE.findall(values["maps to"])
            if not mapped:
                self.add("block", "acceptance-map", f"{goal} maps to no REQ-", doc, line)
            for req_id in mapped:
                if req_id not in doc.req_ids:
                    self.add("block", "acceptance-map", f"{goal} maps to unknown {req_id}",
                             doc, line)

    def check_links(self, doc: Doc) -> None:
        links = doc.data.get("links")
        if not isinstance(links, list):
            return
        for index, link in enumerate(links):
            if not isinstance(link, dict):
                continue
            rel = text(link.get("rel"))
            target = text(link.get("target"))
            line = doc.key_line("links")
            if not target:
                continue
            if doc.id and target == doc.id:
                self.add("block", "link-self", f"spec links to itself: {target}", doc, line)
                continue
            if is_url(target):
                continue
            if target not in self.spec_by_id:
                self.add("block", "link-target", f"link target does not exist: {target}", doc, line)
                continue
            target_doc = self.spec_by_id[target]
            target_kind = target_doc.kind
            if rel in {"implements", "part-of", "relates-to"} and target_kind is None:
                self.add("block", "link-target-kind", f"cannot determine kind of {target}",
                         doc, line)

        def targets(rel: str) -> list[Doc]:
            found = []
            for link in links:
                if not isinstance(link, dict) or text(link.get("rel")) != rel:
                    continue
                target = text(link.get("target"))
                if target in self.spec_by_id:
                    found.append(self.spec_by_id[target])
            return found

        if doc.kind == "domain":
            if not any(target.kind == "system" for target in targets("part-of")):
                self.add("block", "link-kind", "domain needs part-of -> system", doc, doc.key_line("links"))
        elif doc.kind == "service":
            implements = targets("implements")
            if len(implements) != 1 or implements[0].kind != "domain":
                self.add("block", "link-kind",
                         "service needs exactly one implements -> domain", doc, doc.key_line("links"))
            contracts = targets("exposes") + targets("publishes") + targets("consumes")
            if not any(target.kind == "contract" for target in contracts):
                self.add("block", "link-kind",
                         "service needs exposes/publishes/consumes -> contract",
                         doc, doc.key_line("links"))
        elif doc.kind == "contract":
            if not any(target.kind == "service" for target in targets("part-of")):
                self.add("block", "link-kind", "contract needs part-of -> service",
                         doc, doc.key_line("links"))
        elif doc.kind == "flow":
            services = [target for rel in ("part-of", "relates-to") for target in targets(rel)
                        if target.kind == "service"]
            if len(services) < 2:
                self.add("block", "link-kind", "flow needs two services via part-of/relates-to",
                         doc, doc.key_line("links"))

    def check_validation(self, doc: Doc) -> None:
        lines = doc.lines
        marker_lines = split_fenced(lines)
        begins = [i for i, line in enumerate(marker_lines)
                  if re.fullmatch(r"<!-- BEGIN VALIDATION -->\s*", line)]
        ends = [i for i, line in enumerate(marker_lines)
                if re.fullmatch(r"<!-- END VALIDATION -->\s*", line)]
        has_block = bool(begins or ends)
        if len(begins) > 1 or len(ends) > 1:
            self.add("block", "validation-multiple", "multiple validation blocks", doc, 1)
        if has_block and (not begins or not ends):
            self.add("block", "validation-markers", "validation block is not closed", doc,
                     begins[0] + 1 if begins else (ends[0] + 1 if ends else 1))
            return
        if not has_block:
            if doc.status == "validated":
                self.add("block", "validation-missing", "validated spec has no validation block",
                         doc, 1)
        else:
            begin, end = begins[0], ends[0]
            if begin >= end:
                self.add("block", "validation-order", "BEGIN is not before END", doc, begin + 1)
                return
            if end != len(lines) - 1:
                self.add("block", "validation-tail", "content follows <!-- END VALIDATION -->",
                         doc, end + 2)
            block_lines = lines[begin + 1:end]
            block_text = "\n".join(block_lines)
            result_match = re.search(r"^-\s*Result:\s*(pass|blocked)\s*$", block_text, re.M)
            at_match = re.search(r"^-\s*At:\s*(.+?)\s*$", block_text, re.M)
            checklist_match = re.search(r"^-\s*Checklist:\s*(.+?)\s*$", block_text, re.M)
            if result_match is None:
                self.add("block", "validation-result", "validation block has no Result", doc, begin + 1)
            elif doc.status == "validated" and result_match.group(1) != "pass":
                self.add("block", "validation-result", "validated spec requires Result: pass",
                         doc, begin + 1)
            elif doc.status in {"draft", "deprecated"} and result_match.group(1) == "pass":
                self.add("warning", "validation-pass-draft",
                         "a pass record exists but the spec is not validated", doc, begin + 1)
            if checklist_match is None:
                self.add("block", "validation-checklist", "validation block has no Checklist summary",
                         doc, begin + 1)
            if at_match is None and doc.status == "validated":
                self.add("block", "validation-at", "validation block has no At timestamp",
                         doc, begin + 1)
            elif at_match and doc.status == "validated":
                at = parse_datetime(at_match.group(1))
                updated = parse_datetime(doc.data.get("updated"))
                if at is None:
                    self.add("block", "validation-at", "At is not ISO-8601", doc, begin + 1)
                elif updated and at < updated:
                    self.add("block", "validation-stale", "At is older than updated", doc, begin + 1)
            if re.search(r"^###\s+REQ-", block_text, re.M) or re.search(
                r"^##\s+(?:Source|Context|Acceptance|Requirements|Assumptions|Agent Decisions|Conflicts)\s*$",
                block_text,
                re.M,
            ):
                self.add("block", "validation-content",
                         "the validation block contains spec content", doc, begin + 1)

        if doc.status == "approved":
            if has_block:
                self.add("block", "validation-forbidden",
                         "approved spec must not carry a validation block", doc, begins[0] + 1)
            expected = text(doc.data.get("approved_sha"))
            if expected and is_sha(expected):
                actual = canonical_hash(doc.text)
                if actual != expected:
                    self.add("block", "validation-hash", "approved_sha does not match the file",
                             doc, doc.key_line("approved_sha"))
            return

        if doc.status == "validated":
            expected = text(doc.data.get("validated_sha"))
            if not is_sha(expected):
                self.add("block", "validation-hash", "validated spec has no valid validated_sha",
                         doc, doc.key_line("validated_sha"))
                return
            actual = canonical_hash(doc.text)
            if actual != expected:
                self.add("block", "validation-hash", "validated_sha does not match the file",
                         doc, doc.key_line("validated_sha"))
            section = doc.section("Validation")
            if section is None:
                self.add("block", "validation-section", "validated spec has no ## Validation",
                         doc, 1)

    def check_req_duplicates(self) -> None:
        for req_id, owners in self.req_owner.items():
            if len(owners) < 2:
                continue
            for doc, line in owners:
                self.add("block", "req-duplicate",
                         f"requirement id '{req_id}' is used {len(owners)} times", doc, line)

    # -- plan checks ------------------------------------------------------

    def check_plan(self, doc: Doc) -> None:
        data = doc.data
        for key in ("plan", "spec", "spec_sha", "status", "updated", "owner"):
            if not text(data.get(key)):
                self.add("block", "plan-required", f"plan is missing '{key}'", doc, doc.key_line(key))
        status = text(data.get("status"))
        if status and status not in PLAN_STATUSES:
            self.add("block", "plan-status", f"unknown plan status '{status}'", doc, doc.key_line("status"))
        spec_id = text(data.get("spec"))
        plan_sha = text(data.get("spec_sha"))
        if plan_sha and not is_sha(plan_sha):
            self.add("block", "plan-spec-sha", "spec_sha must be 64 lowercase hex characters",
                     doc, doc.key_line("spec_sha"))
        target = self.spec_by_id.get(spec_id)
        if spec_id and target is None:
            self.add("block", "plan-target", f"plan target does not exist: {spec_id}",
                     doc, doc.key_line("spec"))
        if target is not None:
            target_sha = text(target.data.get("validated_sha")) or text(target.data.get("approved_sha"))
            if status in {"ready", "done"} and target.status not in {"validated", "approved"}:
                self.add("block", "plan-target-status",
                         f"plan is {status} but target status is {target.status or 'missing'}",
                         doc, doc.key_line("status"))
            if plan_sha and target_sha and plan_sha != target_sha:
                severity = "block" if status in {"ready", "done"} else "warning"
                self.add(severity, "plan-sha", "spec_sha does not match the target's hash",
                         doc, doc.key_line("spec_sha"))
        for name in ("Scope", "Decision", "Architecture", "File Map", "Work Tracks",
                     "Test Strategy", "Risks and Fences", "Verification"):
            if doc.section(name) is None:
                self.add("block", "plan-section", f"plan is missing '## {name}'", doc, 1)
        if status in {"ready", "done"}:
            for index, line in enumerate(doc.lines, 1):
                if re.search(r"\b(?:TODO|TBD)\b", line):
                    self.add("block", "plan-todo", "ready plan contains TODO/TBD", doc, index)
        open_questions = doc.section("Open Questions")
        if status in {"ready", "done"} and open_questions:
            for line_no, line in open_questions.content:
                if line.strip().startswith("- [ ]"):
                    self.add("block", "plan-open-question", "open question blocks a ready plan",
                             doc, line_no)
        scope = doc.section("Scope")
        if scope:
            in_scope = set(REQ_TOKEN_RE.findall("\n".join(line for _, line in scope.content)))
            if in_scope:
                tests = doc.section("Test Strategy")
                covered = set(REQ_TOKEN_RE.findall("\n".join(line for _, line in tests.content))) if tests else set()
                for req_id in sorted(in_scope - covered):
                    self.add("block", "plan-test-map", f"no test strategy row for {req_id}",
                             doc, scope.line)
        file_map = doc.section("File Map")
        if file_map:
            header, rows, error = parse_table(file_map, doc.fenced)
            if error is None and header and "path" in header and "track" in header:
                owners: dict[str, set[str]] = {}
                for _, cells in rows:
                    if len(cells) <= max(header["path"], header["track"]):
                        continue
                    path_value = cells[header["path"]]
                    track = cells[header["track"]]
                    if path_value and track:
                        owners.setdefault(path_value, set()).add(track)
                for path_value, tracks in owners.items():
                    if len(tracks) > 1:
                        self.add("block", "plan-file-overlap",
                                 f"{path_value} is owned by multiple tracks: {', '.join(sorted(tracks))}",
                                 doc, file_map.line)

    # -- change checks ----------------------------------------------------

    def check_change(self, doc: Doc) -> None:
        data = doc.data
        for key in ("id", "kind", "title", "target", "base_version", "base_sha", "bump",
                    "risk", "compatibility", "result_status", "status", "owner", "proposal_sha"):
            if not text(data.get(key)):
                self.add("block", "chg-required", f"change is missing '{key}'", doc, doc.key_line(key))
        if text(data.get("kind")) and text(data.get("kind")) != "change":
            self.add("block", "chg-kind", "kind must be 'change'", doc, doc.key_line("kind"))
        status = text(data.get("status"))
        if status and status not in CHG_STATUSES:
            self.add("block", "chg-status", f"unknown change status '{status}'", doc, doc.key_line("status"))
        result_status = text(data.get("result_status"))
        if result_status and result_status not in CHG_RESULTS:
            self.add("block", "chg-result", f"unknown result_status '{result_status}'",
                     doc, doc.key_line("result_status"))
        bump = text(data.get("bump"))
        if bump and bump not in BUMPS:
            self.add("block", "chg-bump", f"unknown bump '{bump}'", doc, doc.key_line("bump"))
        risk = text(data.get("risk"))
        if risk and risk not in RISKS:
            self.add("block", "chg-risk", f"unknown risk '{risk}'", doc, doc.key_line("risk"))
        compatibility = text(data.get("compatibility"))
        if compatibility and compatibility not in COMPATIBILITY:
            self.add("block", "chg-compatibility",
                     f"unknown compatibility '{compatibility}'", doc, doc.key_line("compatibility"))
        if compatibility == "breaking" and bump != "major":
            self.add("block", "chg-breaking", "a breaking change must be a major bump",
                     doc, doc.key_line("bump"))
        target_id = text(data.get("target"))
        target = self.spec_by_id.get(target_id)
        if target_id and target is None:
            self.add("block", "chg-target", f"change target does not exist: {target_id}",
                     doc, doc.key_line("target"))
        if target is not None:
            if target.stage != "mature" or target.status != "approved":
                self.add("block", "chg-target-status",
                         "change target must be stage: mature, status: approved",
                         doc, doc.key_line("target"))
            if text(data.get("base_version")) != text(target.data.get("version")):
                self.add("block", "chg-base-version", "base_version does not match the target",
                         doc, doc.key_line("base_version"))
            if text(data.get("base_sha")) != text(target.data.get("approved_sha")):
                self.add("block", "chg-base-sha", "base_sha does not match the target's approved_sha",
                         doc, doc.key_line("base_sha"))
        base_sha = text(data.get("base_sha"))
        if base_sha and not is_sha(base_sha):
            self.add("block", "chg-base-sha", "base_sha must be 64 lowercase hex characters",
                     doc, doc.key_line("base_sha"))
        proposal_sha = text(data.get("proposal_sha"))
        if proposal_sha and not is_sha(proposal_sha):
            self.add("block", "chg-proposal-sha", "proposal_sha must be 64 lowercase hex characters",
                     doc, doc.key_line("proposal_sha"))
        begins = [i for i, line in enumerate(doc.lines)
                  if re.fullmatch(r"<!-- BEGIN PROPOSED BODY -->\s*", line)]
        ends = [i for i, line in enumerate(doc.lines)
                if re.fullmatch(r"<!-- END PROPOSED BODY -->\s*", line)]
        if not begins or not ends:
            self.add("block", "chg-body-markers", "proposed body markers are missing", doc, 1)
        elif len(begins) > 1 or len(ends) > 1:
            self.add("block", "chg-body-markers", "multiple proposed body markers", doc, 1)
        else:
            actual = proposal_hash(doc.text)
            if proposal_sha and actual != proposal_sha:
                self.add("block", "chg-proposal-sha", "proposal_sha does not match the proposed body",
                         doc, doc.key_line("proposal_sha"))
            body = "\n".join(doc.lines[begins[0] + 1:ends[0]])
            if not body.strip():
                self.add("block", "chg-body-empty", "proposed body is empty", doc, begins[0] + 1)
            if "## Source" not in body:
                self.add("warning", "chg-body-source", "proposed body has no ## Source",
                         doc, begins[0] + 1)
        for name in ("Source", "Motivation", "Impact", "Test Strategy", "Compatibility",
                     "Rollout", "Rollback"):
            if doc.section(name) is None:
                self.add("block", "chg-section", f"change is missing '## {name}'", doc, 1)
        approvals = data.get("approvals")
        if approvals is not None and not isinstance(approvals, list):
            self.add("block", "chg-approvals", "approvals must be a list", doc, doc.key_line("approvals"))
        elif isinstance(approvals, list):
            for index, approval in enumerate(approvals):
                if not isinstance(approval, dict):
                    self.add("block", "chg-approval", f"approvals[{index}] must be a mapping",
                             doc, doc.key_line("approvals"))
                    continue
                for key in ("role", "name", "date", "scope"):
                    if not text(approval.get(key)):
                        self.add("block", "chg-approval",
                                 f"approvals[{index}] is missing '{key}'", doc, doc.key_line("approvals"))
            if status == "released" and not approvals:
                self.add("block", "chg-approval", "released change has no approvals",
                         doc, doc.key_line("approvals"))
        spec_override = data.get("spec")
        if spec_override is not None and not isinstance(spec_override, dict):
            self.add("block", "chg-spec", "spec overrides must be a mapping", doc, doc.key_line("spec"))
        consumers = data.get("consumers")
        if consumers is not None and not isinstance(consumers, list):
            self.add("warning", "chg-consumers", "consumers should be a list", doc, doc.key_line("consumers"))
        if status == "released":
            for key in ("released_as", "released_at", "released_by"):
                if not text(data.get(key)):
                    self.add("warning", "chg-release", f"released change is missing '{key}'",
                             doc, doc.key_line(key))
            if doc.section("Proposal validation") is None:
                self.add("block", "chg-validation", "released change has no ## Proposal validation",
                         doc, 1)
            if doc.section("Review") is None:
                self.add("block", "chg-review", "released change has no ## Review", doc, 1)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="specd", description=__doc__)
    parser.add_argument("--version", action="version", version=f"specd {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    check = subparsers.add_parser("check", help="check specs, plans, and changes")
    check.add_argument("paths", nargs="*", help="extra paths (default: plans and changes)")
    check.add_argument("--root", type=Path, default=Path.cwd())
    check.add_argument("--json", action="store_true", help="machine-readable output")
    check.add_argument("--strict", action="store_true", help="treat warnings as failures")

    hash_parser = subparsers.add_parser("hash", help="print the canonical or proposed-body hash")
    hash_parser.add_argument("file", type=Path)
    hash_parser.add_argument("--root", type=Path, default=Path.cwd())
    hash_parser.add_argument("--proposal", action="store_true",
                             help="hash the proposed body between its markers")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "hash":
        path = args.file if args.file.is_absolute() else args.root / args.file
        if not path.is_file():
            sys.stderr.write(f"specd: not a file: {path}\n")
            return 2
        try:
            content = path.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError) as error:
            sys.stderr.write(f"specd: cannot read {path}: {error}\n")
            return 2
        digest = proposal_hash(content) if args.proposal else canonical_hash(content)
        sys.stdout.write(digest + "\n")
        return 0

    root = args.root.resolve()
    checker = Checker(root)
    checker.check(args.paths)
    summary = checker.summary()
    blocks = summary["blocks"]
    warnings = summary["warnings"]
    failed = blocks > 0 or (args.strict and warnings > 0)

    if args.json:
        payload = {
            "ok": not failed,
            "summary": summary,
            "findings": [finding.to_dict() for finding in checker.findings],
        }
        sys.stdout.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    else:
        for finding in checker.findings:
            sys.stdout.write(
                f"{finding.file}:{finding.line}: {finding.severity}: "
                f"{finding.message} [{finding.code}]\n"
            )
        status = "ok" if not failed else "failed"
        sys.stdout.write(
            f"{status}: {summary['specs']} spec(s), {summary['plans']} plan(s), "
            f"{summary['changes']} change(s), {blocks} block(s), {warnings} warning(s)\n"
        )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
