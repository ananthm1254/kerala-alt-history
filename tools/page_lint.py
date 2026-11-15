"""Mechanical page lint (framework review T7, T-0107): the greps of skill `month-pages` step 5 as one command.

    python tools/page_lint.py 1953            # timeline/1953/*.md
    python tools/page_lint.py wiki            # wiki/**/*.md (not _archive, _meta)
    python tools/page_lint.py 1952 1953 wiki --details 25 [--json OUT]

Reports only; it never edits a page. Checks (counts first, then the first N lines of each kind):
  meta     meta phrases (not in _year.md) outside the "Draws and decisions" section ("the run", "the user", "seed", "the engine",
           "steering", "the digest", "the government agent", "research file", "open point"); wikilinks and (S: ...) citations are blanked first
  hidden   covert, CIA, KGB, Soviet funds and similar (month pages only; (R) lines are skipped, they may be real history)
  dead     a person the latest approved World's roster marks "died YYYY" named in a month page of a later year
           (not in "Births and deaths", not on a line about the death)
  front    front matter that does not parse, missing keys, or a status outside the vocabulary
  figures  (S: RUN, Mon) citations: the run exists, the month matches the page, and the approval and consumer-index
           figures agree with the run's indicators.csv
  links    wikilinks that match no wiki, timeline or project page title or alias (build_wiki's rule, case-insensitive)
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RUNS = Path(os.environ["KSIM_RUNS"]) if os.environ.get("KSIM_RUNS") else ROOT / "sim" / "runs"

META = [(re.compile(p, re.I), n) for p, n in [
    (r"\bthe run\b|\bthe run's\b", "the run"), (r"\bthe user\b", "the user"), (r"\bseeds?\b", "seed"),
    (r"\bthe engine\b", "the engine"), (r"\bsteering\b", "steering"), (r"\bthe digest\b", "the digest"),
    (r"\bthe government agent\b", "the government agent"),
    (r"\bresearch file\b", "research file"), (r"\bopen point\b", "open point")]]   # leaked into the 1958 bodies
HIDDEN = re.compile(r"\bcovert\b|\bCIA\b|\bKGB\b|Soviet funds|\bhidden item", re.I)
DEATH_WORDS = re.compile(r"\b(dies|died|death|funeral|mourn|obituary|late|successor|by-election|vacan|memory)", re.I)
TIMELINE_STATUS = {"skeleton", "draft", "proposed", "approved"}
WIKI_STATUS = {"real", "altered-real", "alternate"}
MONTHS = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
CITE = re.compile(r"\(S: ([\w.\-]+)(?:, ([A-Z][a-z]{2}))?\)")
LINK = re.compile(r"\[\[([^\]\|#]*)(?:#[^\]\|]*)?(?:\|[^\]]*)?\]\]")
FIGS = [(re.compile(r"[Gg]overnment approval \*\*([\d.]+)%"), "govt_approval_pct", 0.06),
        (re.compile(r"consumer index \*\*([\d.]+)\*\*"), "cpi_1939_100", 0.06)]


def split_front(text: str):
    if not text.startswith("---"):
        return None, text, 0
    end = text.find("\n---", 3)
    if end < 0:
        return None, text, 0
    head = text[3:end]
    body = text[end + 4:]
    return head, body, text[:end + 4].count("\n")


def sections(body: str, offset: int):
    """(line number, text, section title) for each body line."""
    sec = ""
    for i, line in enumerate(body.split("\n")):
        if line.startswith("## "):
            sec = line[3:].strip()
        yield offset + i + 1, line, sec


def blank(line: str) -> str:
    line = CITE.sub(" ", line)
    line = re.sub(r"\[\[([^\]\|]*)(?:\|([^\]]*))?\]\]", lambda m: " " + (m.group(2) or "") + " ", line)
    return re.sub(r"`[^`]*`|https?://\S+", " ", line)


def wiki_titles() -> set[str]:
    titles: set[str] = set()
    for f in list((ROOT / "wiki").rglob("*.md")) + list((ROOT / "timeline").rglob("*.md")):
        if "_archive" in f.parts or "_meta" in f.parts:
            continue
        head, body, _ = split_front(f.read_text(encoding="utf-8"))
        meta = {}
        if head:
            try:
                meta = yaml.safe_load(head) or {}
            except yaml.YAMLError:
                meta = {}
        t = meta.get("title") if isinstance(meta, dict) else None
        if not t:
            m = re.search(r"^# (.+)$", body, re.M)
            t = m.group(1).strip() if m else f.stem
        titles.add(str(t).lower())
        titles.add(f.stem.lower())
        for a in (meta.get("aliases") or []) if isinstance(meta, dict) else []:
            titles.add(str(a).lower())
    ents = yaml.safe_load((ROOT / "wiki" / "_meta" / "entities.yaml").read_text(encoding="utf-8")) or {}
    for sect, items in ents.items():
        if sect == "aliases":
            for names in (items or {}).values():
                titles.update(str(n).lower() for n in names)
        elif isinstance(items, list):
            titles.update(str(i["title"]).lower() for i in items if isinstance(i, dict) and "title" in i)
    titles.update(["premise", "butterfly rules", "style guide", "baseline timeline 1757–1947"])
    return titles


def dead_roster() -> dict[str, int]:
    """name -> death year from the newest approved World's roster, and its people engine."""
    cands = sorted(RUNS.glob("world-*-steer-*/world_approved/politics/politicians.csv"), key=lambda p: p.parts[-4][6:12])
    out: dict[str, int] = {}
    if cands:
        for r in csv.DictReader(cands[-1].open(encoding="utf-8", newline="")):
            m = re.match(r"died (\d{4})", r.get("status") or "")
            if m:
                out[r["name"]] = int(m.group(1))
    return out


def run_table(run_id: str, cache: dict) -> dict | None:
    if run_id not in cache:
        p = RUNS / run_id / "indicators.csv"
        cache[run_id] = ({r["period"]: r for r in csv.DictReader(p.open(encoding="utf-8", newline=""))} if p.is_file() else None)
    return cache[run_id]


def lint_file(f: Path, kind: str, ctx: dict) -> list[tuple[str, int, str]]:
    text = f.read_text(encoding="utf-8")
    out: list[tuple[str, int, str]] = []
    head, body, offset = split_front(text)
    if kind == "timeline" and f.name == "_year.md":
        sub = "year"
    else:
        sub = kind
    # front matter
    meta: dict = {}
    if head is None:
        out.append(("front", 1, "no front matter"))
    else:
        try:
            meta = yaml.safe_load(head) or {}
        except yaml.YAMLError as e:
            out.append(("front", 1, f"does not parse: {str(e).splitlines()[0]}"))
        if isinstance(meta, dict) and meta:
            need = [] if sub == "year" else ["title", "status"] + (["period", "summary", "sim_runs"] if sub == "timeline" else [])
            for k in need:
                if k not in meta:
                    out.append(("front", 1, f"missing key {k}"))
            vocab = TIMELINE_STATUS if kind == "timeline" else WIKI_STATUS
            st = str(meta.get("status", "")).split("#")[0].strip()
            if sub == "year":
                st = st.split(" ")[0]                     # "approved (part 1)"
            if "status" in meta and st not in vocab:
                out.append(("front", 1, f"status {st!r} not in {sorted(vocab)}"))
    period = str(meta.get("period", "")) if isinstance(meta, dict) else ""
    page_year = int(period[:4]) if re.match(r"\d{4}", period) else None
    page_mon = int(period[5:7]) if re.match(r"\d{4}-\d{2}", period) else None
    for ln, line, sec in sections(body, offset):
        if not line.strip():
            continue
        in_draws = sec.lower().startswith("draws and decisions")
        plain = blank(line)
        if not in_draws and sub != "year" and not line.startswith("[^"):   # _year.md is written to the user; footnotes cite sources
            for pat, name in META:
                if pat.search(plain):
                    out.append(("meta", ln, f"{name}: {line.strip()[:110]}"))
        if kind == "timeline" and sub == "timeline" and HIDDEN.search(line) and not line.lstrip().startswith("- (R)"):
            out.append(("hidden", ln, line.strip()[:110]))
        if kind == "timeline" and page_year and sec != "Births and deaths" and not in_draws and not DEATH_WORDS.search(line):
            for name, yr in ctx["dead"].items():
                if yr < page_year and name in line:
                    out.append(("dead", ln, f"{name} (died {yr}): {line.strip()[:90]}"))
        for m in LINK.finditer(line):
            t = m.group(1).strip()
            if t and t.lower() not in ctx["titles"]:
                out.append(("links", ln, f"[[{t}]]"))
        for m in CITE.finditer(line):
            run_id, mon = m.group(1), m.group(2)
            tab = run_table(run_id, ctx["runs"])
            if tab is None:
                out.append(("figures", ln, f"run {run_id} not found"))
                continue
            if mon and page_mon and MONTHS.get(mon) != page_mon:
                out.append(("figures", ln, f"cites {mon} on a {period} page (allowed when recalling)"))
            label = f"{page_year}-{MONTHS[mon]:02d}" if mon and page_year else None
            if label and label in tab:
                for pat, col, tol in FIGS:
                    fm = pat.search(line)
                    if fm and col in tab[label] and tab[label][col] != "":
                        ctx["fig_checked"] += 1
                        have, want = float(fm.group(1)), float(tab[label][col])
                        if abs(have - want) > max(tol, 0.0005 * abs(want)):
                            out.append(("figures", ln, f"{col} {have} on the page, {want:g} in {run_id} {label}"))
    return out


def files_for(target: str):
    if target == "wiki":
        for f in sorted((ROOT / "wiki").rglob("*.md")):
            if "_archive" not in f.parts and "_meta" not in f.parts:
                yield f, "wiki"
    elif re.fullmatch(r"\d{4}", target):
        for f in sorted((ROOT / "timeline" / target).glob("*.md")):
            yield f, "timeline"
    else:
        raise SystemExit(f"unknown target {target!r}: a year or 'wiki'")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("targets", nargs="+")
    ap.add_argument("--details", type=int, default=12, help="lines shown per kind and target")
    ap.add_argument("--json", default=None, help="write all findings here")
    a = ap.parse_args(argv)
    ctx = {"titles": wiki_titles(), "dead": dead_roster(), "runs": {}, "fig_checked": 0}
    allf = {}
    for target in a.targets:
        found = defaultdict(list)
        n = 0
        for f, kind in files_for(target):
            n += 1
            for k, ln, msg in lint_file(f, kind, ctx):
                found[k].append((str(f.relative_to(ROOT)).replace("\\", "/"), ln, msg))
        allf[target] = found
        print(f"== {target}: {n} pages; " + ", ".join(f"{k} {len(found.get(k, []))}" for k in ("meta", "hidden", "dead", "front", "figures", "links")))
        for k in ("meta", "hidden", "dead", "front", "figures"):
            for p, ln, msg in found.get(k, [])[:a.details]:
                print(f"  {k:8s} {p}:{ln} {msg}")
        top = Counter(m for _, _, m in found.get("links", [])).most_common(a.details)
        for m, c in top:
            print(f"  links    {m} x{c}")
    print(f"figures matched against indicators: {ctx['fig_checked']}; roster dead names: {len(ctx['dead'])}")
    if a.json:
        Path(a.json).write_text(json.dumps(allf, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
