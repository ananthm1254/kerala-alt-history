"""Build the browsable wiki.

    .venv/Scripts/python tools/build_wiki.py            # stubs + assemble + mkdocs build -> site/
    .venv/Scripts/python tools/build_wiki.py --serve    # live preview at http://127.0.0.1:8000
    .venv/Scripts/python tools/build_wiki.py --stubs-only

Sources (never modified except that missing stubs are created):
  wiki/<category>/<slug>.md       encyclopaedia pages (frontmatter: title, type, status, ...)
  wiki/_meta/entities.yaml        seed list for stubs
  timeline/baseline.md, timeline/<year>.md, timeline/<year>/<mm>.md
  canon/*.md, state/*.md, sim/backtests/REPORT.md (+figures)
Output: .wiki_build/docs (generated markdown) and site/ (HTML). Both are git-ignored.

Links: [[Title]] or [[Title|label]], resolved case-insensitively by page title. Unresolved links
render as "wanted" and are listed on the Wanted pages page. The first mention of a known page title
in each timeline line and in stub summaries is linked automatically (in the build output only).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WIKI = ROOT / "wiki"
BUILD = ROOT / ".wiki_build"
DOCS = BUILD / "docs"
CACHE = ROOT / "wiki" / "_meta" / "enwiki_check.json"
CATS = {"people": "People", "places": "Places", "acts": "Acts and proclamations", "treaties": "Treaties",
        "wars": "Wars, battles and movements", "institutions": "Institutions and organisations",
        "elections": "Elections", "governments": "Governments", "parties": "Parties",
        "economy": "Economy", "society": "Society", "religion": "Religion", "culture": "Culture",
        "sport": "Sport", "science": "Science", "infrastructure": "Infrastructure",
        "disasters": "Disasters", "organisations": "Organisations", "lists": "Lists",
        "battles": "Battles"}
TYPE_OF = {"people": "person", "places": "place", "acts": "act", "treaties": "treaty", "wars": "war",
           "institutions": "institution"}
STATUS_NOTE = {
    "real": "As in our history.",
    "altered-real": "Real, but its course differs in this history (see [[Butterfly rules]]).",
    "alternate": "Exists only in this history.",
}
LINK = re.compile(r"\[\[([^\]|#]+)(?:\|([^\]]+))?\]\]")
CODE = re.compile(r"(```[\s\S]*?```|`[^`\n]*`)")


def slugify(s: str) -> str:
    s = s.lower().replace("&", "and")
    s = re.sub(r"[–—]", "-", s)
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


def front(text: str) -> tuple[dict, str]:
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return yaml.safe_load(text[3:end]) or {}, text[end + 4:].lstrip("\n")
    return {}, text


# ------------------------------------------------------------------ Wikipedia title check (cached)
def check_enwiki(titles: list[str]) -> dict:
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    todo = [t for t in titles if t and t not in cache]
    for i in range(0, len(todo), 40):
        batch = todo[i:i + 40]
        q = urllib.parse.urlencode({"action": "query", "titles": "|".join(t.replace("_", " ") for t in batch),
                                    "redirects": 1, "format": "json"})
        try:
            req = urllib.request.Request("https://en.wikipedia.org/w/api.php?" + q,
                                         headers={"User-Agent": "kerala-alt-history-wiki/0.1"})
            d = json.load(urllib.request.urlopen(req, timeout=30))["query"]
        except Exception as e:  # offline: leave unchecked
            print("  enwiki check skipped:", e)
            return cache
        norm = {n["from"]: n["to"] for n in d.get("normalized", [])}
        redir = {r["from"]: r["to"] for r in d.get("redirects", [])}
        exists = {p["title"] for p in d["pages"].values() if "missing" not in p}
        for t in batch:
            name = t.replace("_", " ")
            name = norm.get(name, name)
            final = redir.get(name, name)
            cache[t] = final.replace(" ", "_") if final in exists else None
    CACHE.write_text(json.dumps(cache, indent=1, sort_keys=True), encoding="utf-8")
    return cache


def enwiki_url(title: str | None, cache: dict, fallback: str) -> str:
    if title and cache.get(title):
        return "https://en.wikipedia.org/wiki/" + urllib.parse.quote(cache[title])
    return "https://en.wikipedia.org/w/index.php?search=" + urllib.parse.quote(fallback)


# ------------------------------------------------------------------ stubs
def make_stubs() -> int:
    ents = yaml.safe_load((WIKI / "_meta" / "entities.yaml").read_text(encoding="utf-8"))
    ents.pop("aliases", None)
    cache = check_enwiki([e.get("enwiki") for cat in ents.values() for e in cat if e.get("enwiki")])
    made = 0
    # A page whose file name differs from slugify(title) still counts as existing (match on its title).
    have = set()
    for f in WIKI.glob("*/*.md"):
        if f.parent.name == "_archive":
            continue
        meta, _ = front(f.read_text(encoding="utf-8"))
        if meta.get("title"):
            have.add(str(meta["title"]).lower())
    for cat, items in ents.items():
        (WIKI / cat).mkdir(parents=True, exist_ok=True)
        for e in items:
            path = WIKI / cat / f"{slugify(e['title'])}.md"
            if path.exists() or e["title"].lower() in have:
                continue
            fm = {"title": e["title"], "type": TYPE_OF.get(cat, cat), "status": e["status"]}
            for k in ("born", "died", "date"):
                if k in e:
                    fm[k] = e[k]
            if e.get("guide"):
                fm["guide"] = True
            fm["tags"] = e.get("tags", [])
            fm["related"] = []
            fm["sim_runs"] = []
            fm["stub"] = True
            url = enwiki_url(e.get("enwiki"), cache, e["title"])
            life = ""
            if "born" in e or "died" in e:
                life = f" ({e.get('born', '?')}–{e.get('died', '')})"
            body = [f"# {e['title']}", "",
                    f"**{e['title']}**{life}: {e['summary']}", ""]
            body += ["| | |", "|---|---|", f"| Status | {e['status']} |"]
            for k in ("born", "died", "date"):
                if k in e:
                    body.append(f"| {k.capitalize()} | {e[k]} |")
            body.append(f"| Our-world article | [Wikipedia]({url}) |")
            body += ["", f"*{STATUS_NOTE[e['status']]}*" + (" *Baseline guide — not yet confirmed by simulation.*"
                                                            if e.get("guide") else ""),
                     "", "*This article is a stub. Expand it with `/article`.*", ""]
            path.write_text("---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True) + "---\n\n"
                            + "\n".join(body), encoding="utf-8")
            made += 1
    return made


# ------------------------------------------------------------------ assemble
class Page:
    def __init__(self, out: str, title: str, body: str, meta: dict, section: str):
        self.out, self.title, self.body, self.meta, self.section = out, title, body, meta, section


def collect() -> list[Page]:
    pages: list[Page] = []
    for f in sorted(WIKI.rglob("*.md")):
        if "_meta" in f.parts or "_archive" in f.parts:  # archived pages are kept, not published
            continue
        meta, body = front(f.read_text(encoding="utf-8"))
        rel = f.relative_to(WIKI).as_posix()
        title = meta.get("title") or f.stem
        pages.append(Page(f"wiki/{rel}", title, body, meta, rel.split("/")[0]))
    tl = ROOT / "timeline"
    for f in sorted(tl.rglob("*.md")):
        if {"archive", "_templates"} & set(f.parts):
            continue
        meta, body = front(f.read_text(encoding="utf-8"))
        rel = f.relative_to(tl).as_posix()
        title = "Baseline timeline 1757–1947" if f.stem == "baseline" else meta.get("title") or _h1(body) or f.stem
        pages.append(Page(f"timeline/{rel}", title, body, meta, "timeline"))
    for src, title in [("canon/premise.md", "Premise"), ("canon/butterfly-rules.md", "Butterfly rules"),
                       ("canon/style-guide.md", "Style guide"), ("state/world-state.md", "Current state of the world"),
                       ("state/storylines.md", "Open storylines"), ("state/decisions.md", "Decision log"),
                       ("sim/ENGINES.md", "Simulation engines"), ("sim/backtests/REPORT.md", "Backtest report"),
                       ("sim/data/SOURCES.md", "Data sources"), ("sim/runs/LOG.md", "Simulation run log")]:
        p = ROOT / src
        if p.exists():
            meta, body = front(p.read_text(encoding="utf-8"))
            pages.append(Page(f"project/{Path(src).name}", title, body, meta, "project"))
    return pages


def _h1(body: str) -> str | None:
    m = re.search(r"^# (.+)$", body, re.M)
    return m.group(1).strip() if m else None


def relpath(frm: str, to: str) -> str:
    a = Path(frm).parent.as_posix().split("/") if "/" in frm else []
    b = to.split("/")
    i = 0
    while i < len(a) and i < len(b) - 1 and a[i] == b[i]:
        i += 1
    return "/".join([".."] * (len(a) - i) + b[i:])


def autolink_line(line: str, titles: list[str], self_title: str) -> str:
    """Link the first occurrence of each known title in a line (skip existing links/headers)."""
    if line.lstrip().startswith("#") or "[[" in line:
        return line
    used = set()
    for t in titles:
        if t == self_title or t in used or len(t) < 4:
            continue
        m = re.search(r"(?<![\w\[])" + re.escape(t) + r"(?![\w\]])", line)
        if m and not _inside_link(line, m.start()):
            line = line[:m.start()] + f"[[{t}]]" + line[m.end():]
            used.add(t)
    return line


def _inside_link(line: str, pos: int) -> bool:
    return line.rfind("[[", 0, pos) > line.rfind("]]", 0, pos) or line.rfind("](", 0, pos) > line.rfind(")", 0, pos)


def build_docs(pages: list[Page]) -> dict:
    if DOCS.exists():
        shutil.rmtree(DOCS)
    DOCS.mkdir(parents=True)
    by_title = {p.title.lower(): p for p in pages}
    ents = yaml.safe_load((WIKI / "_meta" / "entities.yaml").read_text(encoding="utf-8"))
    alias_of = {}
    for target, names in (ents.get("aliases") or {}).items():
        for n in names or []:
            alias_of[n] = target
    for p in pages:
        for n in p.meta.get("aliases") or []:
            alias_of[n] = p.title
    for n, target in alias_of.items():
        if target.lower() in by_title and n.lower() not in by_title:
            by_title[n.lower()] = by_title[target.lower()]
    wiki_titles = sorted({p.title for p in pages if p.out.startswith("wiki/")}
                         | {n for n, t in alias_of.items() if t.lower() in by_title}, key=len, reverse=True)

    # auto-link timeline lines and stub summaries
    for p in pages:
        if p.section == "timeline" or p.meta.get("stub"):
            p.body = "\n".join(autolink_line(l, wiki_titles, p.title) for l in p.body.split("\n"))

    backlinks: dict[str, set] = defaultdict(set)
    wanted: dict[str, set] = defaultdict(set)

    def resolve(p: Page):
        def sub(m):
            target, label = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
            t = by_title.get(target.lower())
            if t is None:
                wanted[target].add(p.title)
                return f'<span class="wanted" title="Page not yet written">{label}</span>'
            if t is not p:
                backlinks[t.title].add(p.title)
            return f"[{label}]({relpath(p.out, t.out)})"
        parts = CODE.split(p.body)          # leave code spans and fenced blocks untouched
        return "".join(part if i % 2 else LINK.sub(sub, part) for i, part in enumerate(parts))

    rendered = {p.title: resolve(p) for p in pages}
    for p in pages:
        body = rendered[p.title]
        if p.out.startswith("wiki/"):
            st = p.meta.get("status")
            chip = f' <span class="status status-{st}">{st}</span>' if st else ""
            tag = f'<p class="tagline">From the Encyclopaedia of Kerala, an alternate history{chip}</p>\n\n'
            m = re.search(r"^# .+$", body, re.M)
            body = body[:m.end()] + "\n\n" + tag + body[m.end():] if m else f"# {p.title}\n\n" + tag + body
        bl = sorted(backlinks.get(p.title, []))
        if "{{references}}" not in body and "[^" in body:
            body += "\n\n## References\n\n{{references}}\n"
        if bl and p.section != "project":
            body += "\n\n---\n\n**What links here:** " + ", ".join(
                f"[{t}]({relpath(p.out, by_title[t.lower()].out)})" for t in bl) + "\n"
        out = DOCS / p.out
        out.parent.mkdir(parents=True, exist_ok=True)
        head = "" if re.search(r"^# ", body, re.M) else f"# {p.title}\n\n"
        fm = "---\n" + yaml.safe_dump({"title": p.title}, allow_unicode=True) + "---\n\n"
        out.write_text(fm + head + body, encoding="utf-8")
    return {"by_title": by_title, "backlinks": backlinks, "wanted": wanted}


def generated_pages(pages: list[Page], info: dict) -> list[str]:
    by_cat = defaultdict(list)
    for p in pages:
        if p.out.startswith("wiki/"):
            by_cat[p.section].append(p)
    nav_lists = []
    # category indexes
    for cat, ps in by_cat.items():
        lines = [f"# {CATS.get(cat, cat.title())}", ""]
        for p in sorted(ps, key=lambda x: x.title.lower()):
            extra = ""
            if "born" in p.meta or "died" in p.meta:
                extra = f" ({p.meta.get('born', '?')}–{p.meta.get('died', '')})"
            elif "date" in p.meta:
                extra = f" ({p.meta['date']})"
            lines.append(f"- [{p.title}]({Path(p.out).relative_to('wiki/' + cat).as_posix()}){extra}"
                         f" — *{p.meta.get('status', '')}*")
        (DOCS / "wiki" / cat / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def write_list(name, title, intro, rows):
        lines = [f"# {title}", "", intro, ""] + (rows or ["*None yet — the simulation has not reached this.*"])
        (DOCS / "lists").mkdir(exist_ok=True)
        (DOCS / "lists" / f"{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        nav_lists.append({title: f"lists/{name}.md"})

    def tagged(tag):
        return sorted([p for p in pages if tag in (p.meta.get("tags") or [])],
                      key=lambda p: str(p.meta.get("born") or "0000"))  # born may be a year or a full date

    monarchs = [f"| [{p.title}](../{p.out}) | {p.meta.get('born', '')} | {p.meta.get('died', '')} | {p.meta.get('status')} |"
                for p in tagged("monarch-travancore")]
    write_list("monarchs", "Monarchs of Travancore and Kerala", "Rulers and regents (reign details on each page).",
               ["| Name | Born | Died | Status |", "|---|---|---|---|"] + monarchs)
    dewans = [f"- [{p.title}](../{p.out})" for p in tagged("dewan")]
    write_list("dewans", "Dalawas and Dewans", "Chief ministers. The office is abolished in 1946 (premise).", dewans)
    write_list("prime-ministers", "Prime Ministers of Kerala", "From 1946 (premise).", [])
    write_list("elections", "Elections", "Popular Assembly elections begin in 1904–05 (user canon).", [])
    for cat, title in [("wars", "Wars, battles and movements"), ("acts", "Acts and proclamations"),
                       ("treaties", "Treaties")]:
        ps = sorted(by_cat.get(cat, []), key=lambda p: str(p.meta.get("date", "")))
        write_list(cat, title, "Chronological.",
                   [f"- {p.meta.get('date', '')} — [{p.title}](../{p.out}) *({p.meta.get('status')})*" for p in ps])
    # timeline index
    tl = sorted([p for p in pages if p.section == "timeline"], key=lambda p: p.out)
    write_list("timeline", "Timeline index", "The baseline guide, then simulated years as they are written.",
               [f"- [{p.title}](../{p.out})" for p in tl])
    # wanted pages
    w = sorted(info["wanted"].items(), key=lambda kv: (-len(kv[1]), kv[0].lower()))
    write_list("wanted", "Wanted pages", "Linked from existing pages but not yet written.",
               [f"- **{t}** — linked from {len(src)} page(s): {', '.join(sorted(src))[:200]}" for t, src in w])
    return nav_lists


def main_page(pages, info):
    ws = (ROOT / "state" / "world-state.md").read_text(encoding="utf-8")
    asof = re.search(r"\*As of: \*\*(.+?)\*\*", ws)
    n_wiki = sum(1 for p in pages if p.out.startswith("wiki/"))
    txt = f"""# Kingdom of Travancore and Kerala

*An alternate-history encyclopaedia: Kerala as a separate kingdom from 1757, sovereign from
15 August 1947.*

**Simulation has reached:** {asof.group(1) if asof else '—'} · **Articles:** {n_wiki} ·
**Wanted pages:** {len(info['wanted'])}

## Start here
- [Premise](project/premise.md) — the divergence and the fixed anchors
- [Current state of the world](project/world-state.md)
- [Baseline timeline 1757–1947](timeline/baseline.md) — the guide the simulation starts from
- [Butterfly rules](project/butterfly-rules.md) — how real events play out here

## Browse
""" + "\n".join(f"- [{CATS.get(c, c)}](wiki/{c}/index.md)" for c in sorted({p.section for p in pages if p.out.startswith('wiki/')})) + """

## Lists
- [Monarchs](lists/monarchs.md) · [Dewans](lists/dewans.md) · [Prime Ministers](lists/prime-ministers.md) ·
  [Elections](lists/elections.md) · [Wars](lists/wars.md) · [Acts](lists/acts.md) ·
  [Treaties](lists/treaties.md) · [Timeline](lists/timeline.md) · [Wanted pages](lists/wanted.md)

## About the simulation
Measurable things (population, revenue, battles, rainfall, elections) come from simulation engines
anchored in real data and checked against real history — see the
[backtest report](project/REPORT.md) and the [engine registry](project/ENGINES.md).

**Markers:** (R) real · (◇) real but altered · (◆) alternate · ⚓ premise anchor ·
<span class="status status-real">real</span> <span class="status status-altered-real">altered-real</span>
<span class="status status-alternate">alternate</span>
"""
    (DOCS / "index.md").write_text(txt, encoding="utf-8")


def mkdocs_yml(pages, nav_lists):
    cats = sorted({p.section for p in pages if p.out.startswith("wiki/")})
    nav = [{"Main page": "index.md"},
           {"Encyclopaedia": [{CATS.get(c, c): f"wiki/{c}/index.md"} for c in cats]},
           {"Lists": nav_lists},
           {"Timeline": [{p.title: p.out} for p in sorted([p for p in pages if p.section == "timeline"],
                                                           key=lambda p: p.out)]},
           {"Project": [{p.title: p.out} for p in pages if p.section == "project"]}]
    cfg = {"site_name": "Encyclopaedia of Kerala",
           "docs_dir": "docs", "site_dir": str(ROOT / "site"), "use_directory_urls": False,
           "theme": {"name": "material", "font": False,
                     "features": ["navigation.sections", "search.suggest", "search.highlight", "navigation.top",
                                  "toc.follow"],
                     "palette": [{"media": "(prefers-color-scheme: light)", "scheme": "default", "primary": "white", "accent": "indigo",
                                  "toggle": {"icon": "material/weather-night", "name": "Dark mode"}},
                                 {"media": "(prefers-color-scheme: dark)", "scheme": "slate", "primary": "black", "accent": "indigo",
                                  "toggle": {"icon": "material/weather-sunny", "name": "Light mode"}}]},
           "plugins": ["search"],
           "markdown_extensions": ["tables", "attr_list", "md_in_html", {"toc": {"title": "Contents"}},
                                   {"footnotes": {"PLACE_MARKER": "{{references}}"}}],
           "extra_css": ["assets/wiki.css"],
           "nav": nav,
           "not_in_nav": "/wiki/**\n/timeline/**\n"}
    (BUILD / "mkdocs.yml").write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
    (DOCS / "assets").mkdir(exist_ok=True)
    (DOCS / "assets" / "wiki.css").write_text((ROOT / "tools" / "wiki.css").read_text(encoding="utf-8"), encoding="utf-8")
    fig = ROOT / "sim" / "backtests" / "figures"
    if fig.exists():
        shutil.copytree(fig, DOCS / "project" / "figures", dirs_exist_ok=True)


def main(argv):
    made = make_stubs()
    print(f"stubs created: {made}")
    if "--stubs-only" in argv:
        return
    pages = collect()
    info = build_docs(pages)
    nav_lists = generated_pages(pages, info)
    main_page(pages, info)
    mkdocs_yml(pages, nav_lists)
    print(f"pages: {len(pages)}, wanted: {len(info['wanted'])}")
    exe = Path(sys.executable).parent / ("mkdocs.exe" if sys.platform == "win32" else "mkdocs")
    if not exe.exists():   # system Python with mkdocs installed elsewhere on PATH (cloud sessions)
        exe = shutil.which("mkdocs") or exe
    cmd = [str(exe), "serve" if "--serve" in argv else "build", "-f", str(BUILD / "mkdocs.yml")]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
