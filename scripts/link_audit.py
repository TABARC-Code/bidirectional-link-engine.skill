#!/usr/bin/env python3
"""
link_audit.py - bidirectional-link-engine v2.1.0
Deterministic link-matching audit for skill contracts.

A contract is a heading block:  "### > target" (outbound) or "### < source" (inbound),
followed by bold-labelled fields. This tool finds every block outside code fences,
checks that each has a mirror on the other end, and checks the fields say something.

    python3 link_audit.py SKILLS_DIR [--json] [--mentions]
    python3 link_audit.py SKILLS_DIR --blast NAME

Exit: 0 clean, 1 any finding above low severity, 2 usage error.

Author: TABARC-Code
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

HEADING = re.compile(r"^###\s*([<>])\s*(.+?)\s*$")
ANY_HEADING = re.compile(r"^#{1,6}\s")
FIELD = re.compile(r"^\s*\*\*(.+?):\*\*\s*(.*)$")
FENCE = re.compile(r"^\s*(```|~~~)")

OUT_FIELDS = (("sends", "Sends"), ("action for target", "Action for target"), ("feedback loop", "Feedback loop"))
IN_FIELDS = (("receives", "Receives"), ("action here", "Action here"), ("feedback loop", "Feedback loop"))

PLACEHOLDER = re.compile(r"^\W*(tbd|todo|fixme|fill in|placeholder|xxx|n/?a)\W*$", re.I)
GENERIC = {"data", "information", "info", "output", "outputs", "results", "result", "analysis", "content",
           "stuff", "things", "details", "input", "inputs", "the", "a", "an", "of", "and", "some", "any",
           "relevant", "necessary", "with", "for", "from", "to"}
TRIGGER = re.compile(r"\b(if|when|on|after|once|below|above|fails?|exceeds?|drops?|than|unless|whenever)\b|[<>]=?", re.I)
SEVERITY = {"no-backlink": "critical", "no-forward": "critical", "dangling": "critical",
            "placeholder": "high", "missing-field": "high",
            "vague": "medium", "duplicate": "medium",
            "order": "low", "mention-only": "low"}
RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}


@dataclass
class Block:
    file: str
    line: int
    direction: str          # ">" outbound, "<" inbound
    target: str
    fields: dict = field(default_factory=dict)


def _clean_target(raw: str) -> str:
    first = raw.strip().split()[0] if raw.strip() else ""
    return first.strip("`*_:;,.").strip()


def parse_blocks(text: str, file: str) -> list[Block]:
    """Contract blocks in `text`, ignoring anything inside code fences."""
    blocks: list[Block] = []
    fence = None
    cur: Block | None = None
    key = None
    for n, line in enumerate(text.splitlines(), 1):
        m = FENCE.match(line)
        if m:
            fence = None if fence == m.group(1) else (fence or m.group(1))
            continue
        if fence:
            continue
        h = HEADING.match(line)
        if h:
            cur = Block(file, n, h.group(1), _clean_target(h.group(2)))
            blocks.append(cur)
            key = None
            continue
        if ANY_HEADING.match(line):
            cur, key = None, None
            continue
        if cur is None:
            continue
        f = FIELD.match(line)
        if f:
            key = f.group(1).strip().lower()
            cur.fields[key] = f.group(2).strip()
        elif line.strip() and key and line[:1] in " \t":
            cur.fields[key] = (cur.fields[key] + " " + line.strip()).strip()
        elif not line.strip():
            key = None
    return blocks


def _strip_fences(text: str) -> str:
    out, fence = [], None
    for line in text.splitlines():
        m = FENCE.match(line)
        if m:
            fence = None if fence == m.group(1) else (fence or m.group(1))
            out.append("")
            continue
        out.append("" if fence else line)
    return "\n".join(out)


def _node(rel: Path) -> tuple[str, str]:
    """(skill, node). SKILL.md and anything not in subskills/ is the skill; subskills/x.md is skill/x."""
    parts = rel.parts
    skill = parts[0]
    if len(parts) >= 3 and parts[1] == "subskills":
        return skill, f"{skill}/{Path(parts[-1]).stem}"
    return skill, skill


class Ecosystem:
    def __init__(self, root: Path):
        root = Path(root).resolve()   # "." has no folder name until resolved
        self.scope: set[str] | None = None
        if (root / "SKILL.md").exists():
            self.scope = {root.name}
            root = root.parent
        self.root = root
        self.files: dict[str, tuple[str, str, str]] = {}      # rel -> (skill, node, text)
        for skill_dir in sorted(p for p in root.iterdir() if p.is_dir() and (p / "SKILL.md").exists()):
            for md in sorted(skill_dir.rglob("*.md")):
                rel = md.relative_to(root)
                skill, node = _node(rel)
                self.files[rel.as_posix()] = (skill, node, md.read_text(encoding="utf-8", errors="replace"))
        self.skills = sorted({s for s, _, _ in self.files.values()})
        self.nodes = {n for _, n, _ in self.files.values()}
        self.blocks = {rel: parse_blocks(text, rel) for rel, (_, _, text) in self.files.items()}

    def in_scope(self, rel: str) -> bool:
        return self.scope is None or self.files[rel][0] in self.scope

    def resolve(self, target: str) -> list[str]:
        """Files a target points at: every file of a skill, or the one subskill file."""
        if "/" in target:
            return [r for r, (_, n, _) in self.files.items() if n == target]
        return [r for r, (s, _, _) in self.files.items() if s == target]


def _words(value: str) -> list[str]:
    return re.findall(r"[\w'-]+", value.lower())


def _field_findings(b: Block) -> list[tuple[str, str, str]]:
    out = []
    spec = OUT_FIELDS if b.direction == ">" else IN_FIELDS
    for key, label in spec:
        if key not in b.fields:
            out.append(("missing-field", f"{label} line is missing", label))
            continue
        v = b.fields[key].strip()
        if not v or PLACEHOLDER.match(v) or re.fullmatch(r"\[[^\]]*\]", v):
            out.append(("placeholder", f"{label} is empty or a placeholder", label))
            continue
        w = _words(v)
        if key == "feedback loop":
            if v.strip(" .").lower() == "none":
                continue
            if len(w) < 4 or not TRIGGER.search(v):
                out.append(("vague", f"{label} names no trigger: \"{v}\"", label))
        elif key.startswith("action"):
            if len(w) < 3 or re.search(r"as needed|as appropriate|inform the analysis", v, re.I):
                out.append(("vague", f"{label} is not an operational instruction: \"{v}\"", label))
        else:
            if sum(1 for x in w if x not in GENERIC) < 2:
                out.append(("vague", f"{label} does not name concrete data: \"{v}\"", label))
    return out


def audit(root, mentions: bool = False, external: set[str] | None = None) -> dict:
    """`external` names skills that live outside this tree: not dangling, but listed as unverified."""
    eco = Ecosystem(Path(root))
    external = external or set()
    used_external: set[str] = set()
    findings: list[dict] = []

    def add(kind, rel, line, msg):
        findings.append({"severity": SEVERITY[kind], "kind": kind, "file": rel, "line": line, "message": msg})

    checked = 0
    bad_blocks: set[tuple[str, int]] = set()
    linked: set[str] = set()
    for rel, blocks in eco.blocks.items():
        skill, node, _ = eco.files[rel]
        for b in blocks:
            linked.add(skill)
            linked.add(b.target.split("/")[0])
        if not eco.in_scope(rel):
            continue
        seen: set[tuple[str, str]] = set()
        for b in blocks:
            checked += 1
            before = len(findings)
            if (b.direction, b.target) in seen:
                add("duplicate", rel, b.line, f"second '{b.direction} {b.target}' block in the same file")
            seen.add((b.direction, b.target))
            for kind, msg, _ in _field_findings(b):
                add(kind, rel, b.line, f"{b.direction} {b.target}: {msg}")
            targets = eco.resolve(b.target)
            if not targets and b.target.split("/")[0] in external:
                used_external.add(b.target.split("/")[0])
            elif not targets:
                add("dangling", rel, b.line, f"{b.direction} {b.target}: no such skill or subskill")
            else:
                want = "<" if b.direction == ">" else ">"
                ok = any(c.direction == want and c.target in (node, skill)
                         for t in targets for c in eco.blocks[t])
                if not ok:
                    kind = "no-backlink" if b.direction == ">" else "no-forward"
                    need = f"### {want} {node}"
                    add(kind, rel, b.line, f"{b.direction} {b.target}: {b.target} has no '{need}' block")
            if any(f["severity"] != "low" for f in findings[before:]):
                bad_blocks.add((rel, b.line))
        # placement: inbound group first, then outbound, each alphabetical
        order = [(0 if b.direction == "<" else 1, b.target) for b in blocks]
        if order != sorted(order):
            first = next(i for i in range(len(order)) if order[i] != sorted(order)[i])
            add("order", rel, blocks[first].line, "blocks should be inbound first, then outbound, each alphabetical")

    if mentions:
        for rel, (skill, node, text) in eco.files.items():
            if not eco.in_scope(rel):
                continue
            body = _strip_fences(text)
            contracted = {b.target.split("/")[0] for b in eco.blocks[rel]}
            for other in eco.skills:
                if other == skill or other in contracted:
                    continue
                m = re.search(rf"(?<![\w/-]){re.escape(other)}(?![\w/-])", body)
                if m:
                    ln = body.count("\n", 0, m.start()) + 1
                    add("mention-only", rel, ln, f"'{other}' is mentioned but there is no contract block for it")

    findings.sort(key=lambda f: (RANK[f["severity"]], f["file"], f["line"]))
    scoped = [s for s in eco.skills if eco.scope is None or s in eco.scope]
    return {"checked": checked, "passed": checked - len(bad_blocks), "failed": len(bad_blocks),
            "findings": findings, "external": sorted(used_external),
            "orphans": [s for s in scoped if s not in linked
                        and not any(b.target.split("/")[0] == s for bl in eco.blocks.values() for b in bl)]}


def blast_radius(root, name: str) -> dict:
    """Everything that would be touched by removing skill `name` (unwiring step 1)."""
    eco = Ecosystem(Path(root))
    contracts, prose, own = [], [], []
    pat = re.compile(rf"(?<![\w/-]){re.escape(name)}(?![\w/-])")
    for rel, (skill, _, text) in eco.files.items():
        if skill == name:
            own.append(rel)
            continue
        if any(b.target.split("/")[0] == name for b in eco.blocks[rel]):
            contracts.append(rel)
        body = "\n".join(l for l in _strip_fences(text).splitlines() if not HEADING.match(l))
        if pat.search(body):
            prose.append(rel)
    return {"skill": name, "own_files": sorted(own), "contracts": sorted(contracts), "prose": sorted(prose)}


def _render(r: dict) -> str:
    lines = ["## Bidirectional Link Audit Report", "", "Method: link-matching", "", "### Summary",
             f"- Contract blocks checked: {r['checked']}", f"- Passed: {r['passed']}", f"- Failed: {r['failed']}"]
    if r["checked"]:
        lines.append(f"- Pass rate: {100 * r['passed'] // r['checked']}%")
    for sev in ("critical", "high", "medium", "low"):
        items = [f for f in r["findings"] if f["severity"] == sev]
        if items:
            lines += ["", f"### {sev.capitalize()}"] + [f"{f['file']}:{f['line']} {f['message']}" for f in items]
    if r.get("external"):
        lines += ["", "### Declared external (other end not checked)"] + [f"- {s}" for s in r["external"]]
    if r["orphans"]:
        lines += ["", "### Orphans (no links in or out)"] + [f"- {s}" for s in r["orphans"]]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Link-matching audit for skill contracts")
    ap.add_argument("root", help="directory of skills, or a single skill directory")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--mentions", action="store_true", help="also report names mentioned without a contract (low)")
    ap.add_argument("--external", default="", help="comma list of skills that live outside this tree")
    ap.add_argument("--blast", metavar="NAME", help="list everything that references a skill, for removal")
    args = ap.parse_args(argv)
    root = Path(args.root)
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2
    if args.blast:
        r = blast_radius(root, args.blast)
        print(json.dumps(r, indent=2) if args.json else
              "\n".join([f"Removing {r['skill']}:", f"  own files: {len(r['own_files'])}"]
                        + [f"  contract: {f}" for f in r["contracts"]]
                        + [f"  prose only: {f}" for f in r["prose"] if f not in r["contracts"]]))
        return 0
    r = audit(root, mentions=args.mentions, external={x.strip() for x in args.external.split(",") if x.strip()})
    print(json.dumps(r, indent=2) if args.json else _render(r))
    return 1 if r["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
