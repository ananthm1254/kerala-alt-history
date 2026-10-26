#!/usr/bin/env python3
"""Lint a Kerala Review issue (press/YYYY/MM.md) against press/DESIGN.md.

Checks: frontmatter fields, source file exists and is approved, no simulation
internals in the reader-facing text, every story has a source comment.
Usage: python tools/press_lint.py press/1951/07.md [more files]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ["title", "type", "period", "volume", "number", "status", "source", "source_status"]
FORBIDDEN = [
    (r"\((?:R|◇|◆)[;)]", "event marker"),
    (r"\(S[:;)]", "simulation tag"),
    (r"\bsim/|\bworld-\d{4}|month-\d{4}|kickoff-|-s19\d\d\b", "run id or sim path"),
    (r"\bp\s*=\s*0?\.\d", "probability"),
    (r"\b(?:probabilit|hazard|multiplier|seed|engine|threshold|draw outcome|the draw)\w*", "model vocabulary"),
    (r"approved by the user|Claude|Gemini|to be decided|\(to check\)", "process leakage"),
    (r"\bAug(?:ust)? 1939 = 100\)\s*\(approval|vote intention|approval (?:rating|of)", "poll internal"),
]
COLOPHON = "work of alternate history"


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.split("#")[0].strip().strip('"')
    return meta, text[m.end():]


def lint(path):
    errs = []
    text = Path(path).read_text(encoding="utf-8")
    meta, body = frontmatter(text)
    for k in REQUIRED:
        if k not in meta:
            errs.append(f"frontmatter: missing {k}")
    src = ROOT / meta.get("source", "")
    if not src.is_file():
        errs.append(f"source not found: {meta.get('source')}")
    else:
        smeta, _ = frontmatter(src.read_text(encoding="utf-8"))
        if smeta.get("status") != "approved":
            errs.append(f"source {meta['source']} is not approved (status: {smeta.get('status')})")
        if meta.get("source_status") != smeta.get("status"):
            errs.append("source_status does not match the source file")
    # reader-facing text = body without HTML comments
    visible = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    for n, line in enumerate(visible.splitlines(), 1):
        for pat, why in FORBIDDEN:
            if re.search(pat, line, re.I):
                errs.append(f"body line {n}: {why}: {line.strip()[:80]}")
    if COLOPHON not in visible:
        errs.append("colophon missing")
    if body.count("<!-- src:") < 3:
        errs.append("too few <!-- src: ... --> comments (each story needs one)")
    return errs


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:] or sorted(str(x) for x in (ROOT / "press").glob("*/*.md")):
        errs = lint(p)
        print(("FAIL " if errs else "ok   ") + p)
        for e in errs:
            print("   -", e)
        bad += bool(errs)
    sys.exit(1 if bad else 0)
