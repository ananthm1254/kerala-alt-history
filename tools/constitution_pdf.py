"""Print the Constitution of Kerala as a PDF in the style of the Government of India's edition of its Constitution.

Reads the two text pages (wiki/acts/constitution-of-kerala-text-1.md and -text-2.md), drops the provenance notes,
builds HTML with running heads per Part (CSS named pages) and prints it with headless Chrome. The front matter
(cover, preface, contents; roman page numbers) and the body (arabic page numbers) are printed separately and joined
with pypdf.

The Malayalam edition (``--lang ml``) reads the Malayalam text pages (wiki/acts/constitution-of-kerala-malayalam-1.md
and -2.md, the authoritative text under Art. 143), sets it in Noto Serif Malayalam, and fills each ``{ME:YYYY-MM-DD}``
placeholder with the Malayalam Era date from ``kerala_sim.me_calendar``.

Usage:  python tools/constitution_pdf.py  [--lang en|ml]  [--out <pdf>]
Needs Google Chrome (or Microsoft Edge) and pypdf.
"""
from __future__ import annotations

import argparse
import html
import re
import subprocess
import tempfile
from pathlib import Path

from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
LANGS = {
    "en": dict(src=["wiki/acts/constitution-of-kerala-text-1.md", "wiki/acts/constitution-of-kerala-text-2.md"],
               out="media/texts/constitution-of-kerala-1951.pdf",
               preamble="## Preamble", schedules="## Schedules", stop=("## Notes", "## References"),
               part=r"## Part ([IVX]+)\. (.+)", article=r"### Article (\d+)\. (.+)", section=r"### Section ([A-Z])\. (.+)",
               schedule=r"### Schedule ([IVX]+)\. (.+)"),
    "ml": dict(src=["wiki/acts/constitution-of-kerala-malayalam-1.md", "wiki/acts/constitution-of-kerala-malayalam-2.md"],
               out="media/texts/constitution-of-kerala-1951-malayalam.pdf",
               preamble="## ആമുഖം", schedules="## പട്ടികകൾ", stop=("## കുറിപ്പുകൾ", "## അവലംബം", "## Notes"),
               part=r"## ഭാഗം ([IVX]+)\. (.+)", article=r"### അനുച്ഛേദം (\d+)\. (.+)",
               section=r"### വിഭാഗം ([A-Z])\. (.+)", schedule=r"### പട്ടിക ([IVX]+)\. (.+)"),
}
L = LANGS["en"]
LANG = "en"
ML_ORDINAL = {"I": "ഒന്നാം", "II": "രണ്ടാം", "III": "മൂന്നാം", "IV": "നാലാം", "V": "അഞ്ചാം"}
BROWSERS = [Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
            Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")]
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI",
         "XVII"]
ORDINAL = {"I": "FIRST", "II": "SECOND", "III": "THIRD", "IV": "FOURTH", "V": "FIFTH"}
ME_PLACEHOLDER = re.compile(r"\s*\{ME:(\d{4}-\d{2}-\d{2})\}")


def me_dates(s: str) -> str:
    """Replace {ME:YYYY-MM-DD} with the Malayalam Era date in brackets, e.g. "(1127 കന്നി 9)"."""
    if "{ME:" not in s:
        return s
    import sys
    sys.path.insert(0, str(ROOT / "sim"))
    from kerala_sim import me_calendar                       # T-0080
    import datetime as dt
    return ME_PLACEHOLDER.sub(lambda m: " (" + me_calendar.to_me(dt.date.fromisoformat(m.group(1))).format("ml") + ")",
                              s)


# --------------------------------------------------------------------------------------------------- inline markup
def inline(s: str) -> str:
    s = me_dates(s)
    s = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    s = s.replace("\\|", "|")
    s = re.sub(r'"(.*?)"', "“\\1”", s).replace("'", "’")
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
    s = re.sub(r"\((\w)\)", lambda m: f"(<i>{m.group(1)}</i>)" if m.group(1).isalpha() and m.group(1).islower()
               else m.group(0), s)
    s = s.replace("--", "—")
    return s


def is_note(line: str) -> bool:
    t = line.strip()
    return (t.startswith(("*Model", "*Source:", "*The Constitution was adopted", "<!--", "{:"))
            or (t.startswith("*") and t.endswith("*") and not t.startswith("**")))


# ------------------------------------------------------------------------------------------------------- parsing
def parse() -> dict:
    """-> {preamble: [paras], parts: [{num, title, items}], schedules: [{num, title, items}]}"""
    lines = []
    for f in L["src"]:
        body = (ROOT / f).read_text(encoding="utf-8").split("\n---\n", 1)[1]
        body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
        keep = False
        for ln in body.split("\n"):
            if ln.startswith(L["preamble"]) or re.match(L["part"], ln) or ln.startswith(L["schedules"]):
                keep = True
            elif ln.startswith(L["stop"]):
                keep = False
            if keep:
                lines.append(ln)
    doc = {"preamble": [], "parts": [], "schedules": []}
    cur = None            # current container: list of items
    mode = None
    for ln in lines:
        t = ln.rstrip()
        if not t.strip() or is_note(t):
            continue
        if t.startswith(L["preamble"]):
            mode, cur = "preamble", doc["preamble"]
            continue
        m = re.match(L["part"], t)
        if m:
            part = {"num": m.group(1), "title": m.group(2), "items": []}
            doc["parts"].append(part)
            mode, cur = "part", part["items"]
            continue
        if t.startswith(L["schedules"]):
            mode = "schedules"
            continue
        m = re.match(L["schedule"], t)
        if m:
            sch = {"num": m.group(1), "title": m.group(2), "items": []}
            doc["schedules"].append(sch)
            cur = sch["items"]
            continue
        m = re.match(L["section"], t)
        if m:
            cur.append(("section", m.group(1), m.group(2)))
            continue
        m = re.match(L["article"], t)
        if m:
            cur.append(("article", int(m.group(1)), m.group(2)))
            continue
        if t.startswith("|"):
            cells = [c.strip() for c in t.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            if cur and cur[-1][0] == "table":
                cur[-1][1].append(cells)
            else:
                cur.append(("table", [cells]))
            continue
        if t.startswith("- "):
            cur.append(("sub", t[2:]))
            continue
        cur.append(("para", t))
    return doc


# ------------------------------------------------------------------------------------------------------- rendering
def preamble_html(paras: list) -> str:
    out = []
    for kind, *rest in paras:
        s = rest[0]
        if LANG == "ml":
            cls = "pre-item" if kind == "sub" else "pre-para"
            out.append(f'<p class="{cls}">{inline(s)}</p>')
            continue
        s = s.replace("We, the people of Kerala", "WE, THE PEOPLE OF KERALA")
        s = re.sub(r"^(and )?(justice|liberty|equality|fraternity)", lambda m: (m.group(1) or "") + m.group(2).upper(), s)
        s = s.replace("In our Constituent Assembly", "IN OUR CONSTITUENT ASSEMBLY")
        s = s.replace("we adopt, enact and give to ourselves this Constitution",
                      "do HEREBY ADOPT, ENACT AND GIVE TO OURSELVES THIS CONSTITUTION")
        cls = "pre-item" if kind == "sub" else "pre-para"
        out.append(f'<p class="{cls}">{inline(s)}</p>')
    return "\n".join(out)


def items_html(items: list) -> str:
    out = []
    i = 0
    while i < len(items):
        it = items[i]
        kind = it[0]
        if kind == "section":
            if LANG == "ml":
                out.append(f'<h3 class="section">വിഭാഗം {it[1]}.—{html.escape(it[2])}</h3>')
            else:
                out.append(f'<h3 class="section">SECTION {it[1]}.—{html.escape(it[2].upper())}</h3>')
        elif kind == "article":
            num, title = it[1], it[2]
            head = f'<b>{num}. {inline(title)}.</b>—'
            nxt = items[i + 1] if i + 1 < len(items) else None
            if nxt and nxt[0] == "para":
                out.append(f'<p class="art">{head}{inline(nxt[1])}</p>')
                i += 1
            else:
                out.append(f'<p class="art">{head}</p>')
        elif kind == "para":
            s = it[1]
            m = re.match(r"\*\*(.+?)\*\*(.*)", s)
            if m:                                         # a schedule's numbered heading
                out.append(f'<p class="sch-head">{inline(m.group(1))}<span class="ref">{inline(m.group(2))}</span></p>')
            elif s.startswith(('"', '“')):
                out.append(f'<p class="oath">{inline(s)}</p>')
            else:
                out.append(f'<p class="clause">{inline(s)}</p>')
        elif kind == "sub":
            out.append(f'<p class="sub">{inline(it[1])}</p>')
        elif kind == "table":
            rows = it[1]
            th = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
            tb = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            out.append(f'<table class="sch"><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>')
        i += 1
    return "\n".join(out)


BASE_CSS = """
@page { size: 8.5in 11in; margin: 1.05in 1.1in 0.95in 1.1in; }
html { font-family: "Times New Roman", Times, serif; font-size: 12.5pt; color: #000; }
body { margin: 0; }
p { margin: 0; text-align: justify; line-height: 1.32; hyphens: auto; }
.ml { font-family: "Nirmala UI", "Kartika", sans-serif; }
"""
ML_FONT = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+Malayalam:wght@400;600;700'
           '&display=block">')
ML_CSS = """
html { font-family: "Noto Serif Malayalam", "Nirmala UI", "Kartika", serif; font-size: 11.5pt; }
p { line-height: 1.55; hyphens: manual; }
h1.title { letter-spacing: 0; }
h2.preamble { font-variant: normal; letter-spacing: 0; }
"""

BODY_CSS = BASE_CSS + """
@page { @top-left { content: counter(page); font: 12pt "Times New Roman", serif; vertical-align: bottom;
                    padding-bottom: 6pt; } }
h1.title { text-align: center; font-size: 16pt; letter-spacing: 1.5pt; margin: 1.1in 0 0.55in; }
h2.preamble { text-align: center; font-size: 13pt; font-variant: small-caps; letter-spacing: 1pt;
              margin: 0 0 0.35in; }
.pre-para { text-indent: 0.5in; margin: 0 0 18pt; }
.pre-item { padding-left: 0.6in; margin: 0 0 16pt; }
section.part, section.schedule { break-before: page; }
h2.partno { text-align: center; font-size: 13pt; margin: 0.05in 0 2pt; }
h2.parttitle { text-align: center; font-size: 13pt; font-weight: normal; margin: 0 0 12pt; }
h3.section { text-align: center; font-size: 12pt; font-weight: normal; margin: 14pt 0 8pt; letter-spacing: .4pt;
             break-after: avoid; }
.sch-head, h2.partno, h2.parttitle { break-after: avoid; }
.art { text-indent: 0.45in; margin: 7pt 0 2pt; }
.clause { text-indent: 0.45in; margin: 2pt 0; }
.sub { padding-left: 0.9in; text-indent: 0; margin: 2pt 0; }
.sch-head { text-align: left; font-weight: bold; margin: 12pt 0 4pt; }
.sch-head .ref { font-weight: normal; }
.oath { margin: 2pt 0.45in 6pt; text-indent: 0.35in; }
table.sch { border-collapse: collapse; margin: 6pt auto 10pt; min-width: 3.2in; }
table.sch th, table.sch td { border: 0.6pt solid #000; padding: 3pt 12pt; font-size: 11.5pt; }
table.sch th { font-weight: bold; }
.end-rule { width: 1.6in; border-top: 0.8pt solid #000; margin: 26pt auto 0; }
"""

FRONT_CSS = BASE_CSS + """
@page { @bottom-center { content: "(" counter(page, lower-roman) ")"; font: 11pt "Times New Roman", serif; } }
@page cover { margin: 0.8in 1in; @bottom-center { content: none; } }
.cover { page: cover; text-align: center; }
.cover .emblem { margin: 0.2in auto 0; width: 3.4in; height: auto; display: block; }
.cover .ml-title { font-size: 27pt; white-space: nowrap; font-weight: bold; margin: 0.18in 0 0.05in; }
.cover .ml-sub { font-size: 10pt; margin-bottom: 0.65in; }
.cover .en-title { font-size: 23pt; font-weight: bold; letter-spacing: .5pt; }
.cover .asof { font-size: 13pt; font-style: italic; margin-top: 3pt; }
.cover .year { font-size: 16pt; font-weight: bold; margin: 0.18in 0 0.28in; }
.cover .ml-dept { font-size: 15pt; line-height: 1.55; }
.cover .en-dept { font-size: 11pt; font-weight: bold; line-height: 1.3; margin-top: 0.12in; }
.cover .tag { font-size: 8.5pt; letter-spacing: 1.2pt; margin-top: 0.6in; color: #333; }
.front { break-before: page; }
h1.front-title { text-align: center; font-size: 15pt; margin: 0.7in 0 0.2in; letter-spacing: 1pt; }
.rule { width: 1.1in; border-top: 0.8pt solid #000; margin: 6pt auto 14pt; }
h2.front-sub { text-align: center; font-size: 13pt; font-weight: normal; margin: 0 0 6pt; }
.preface p { text-indent: 0.45in; margin: 0 0 10pt; }
.sign { text-align: right !important; text-indent: 0 !important; margin-top: 18pt !important; }
.toc .tpart { text-align: center; font-weight: bold; margin: 12pt 0 0; break-after: avoid; }
.toc .ttitle { text-align: center; margin: 1pt 0 4pt; break-after: avoid; }
.toc .tsec { text-align: center; font-style: italic; margin: 6pt 0 2pt; break-after: avoid; }
.toc .tlabel { font-size: 10.5pt; margin: 2pt 0 2pt; break-after: avoid; }
.toc .trow { display: flex; margin: 0 0 1.5pt; line-height: 1.25; break-inside: avoid; }
.toc .tnum { width: 0.55in; text-align: right; padding-right: 0.25in; flex: none; }
.toc .ttext { flex: 1; text-align: left; }
.toc .tsch { margin: 2pt 0; text-align: left; }
"""

# The State emblem (Art. 6(2)), drawn by tools/emblem.py.
EMBLEM = ROOT / "media/emblem/kerala-emblem.svg"


def emblem_svg() -> str:
    svg = EMBLEM.read_text(encoding="utf-8")
    return svg.replace("<svg ", '<svg class="emblem" ', 1).replace(' width="840" height="500"', "")


def front_html_ml(doc: dict) -> str:
    adopted = me_dates("1951 ജൂലൈ 25 {ME:1951-07-25}")
    commenced = me_dates("1951 സെപ്റ്റംബർ 25 {ME:1951-09-25}")
    cover = f"""
<div class="cover">
  {emblem_svg()}
  <div class="ml-title" style="font-size:30pt;margin-top:0.3in">കേരളത്തിന്റെ ഭരണഘടന</div>
  <div class="ml-sub" style="font-size:12pt;margin-bottom:0.25in">[{adopted}-ന് അംഗീകരിച്ച പ്രകാരം]</div>
  <div class="year">1951</div>
  <div class="ml-dept" style="font-size:16pt">കേരള സർക്കാർ<br>നിയമനിർമ്മാണ വകുപ്പ്<br>തിരുവനന്തപുരം</div>
  <div class="en-dept" style="font-family:Times New Roman,serif;font-weight:normal;margin-top:0.35in">
    THE CONSTITUTION OF KERALA: AUTHORITATIVE MALAYALAM TEXT (ARTICLE 143)</div>
  <div class="tag">സ്വതന്ത്ര കേരളം · ഒരു ബദൽ ചരിത്രം · സാങ്കൽപ്പിക രചന<br>
    <span style="font-family:Times New Roman,serif">INDEPENDENT KERALA · AN ALTERNATE HISTORY · A WORK OF FICTION</span></div>
</div>"""
    preface = f"""
<div class="front preface">
  <h1 class="front-title">മുഖവുര</h1><div class="rule"></div>
  <p>{adopted}-ന് കേരള ഭരണഘടനാ നിർമ്മാണ സഭ ഇരുപത്തിയൊമ്പതിനെതിരെ നൂറ്റിയിരുപത് വോട്ടുകൾക്ക് അംഗീകരിച്ച
  കേരളത്തിന്റെ ഭരണഘടനയാണ് ഈ പതിപ്പിലുള്ളത്. അനുച്ഛേദം 213 പ്രകാരം {commenced}-ന് ഭരണഘടന
  പ്രാബല്യത്തിൽ വന്നു. അനുച്ഛേദം 214 പ്രകാരം 1932-ലെ കേരള ഭരണഘടനാ നിയമവും അതിനെ ഭേദഗതി ചെയ്ത നിയമങ്ങളും
  അന്നുമുതൽ റദ്ദായി.</p>
  <p>ഭരണഘടന മലയാളത്തിലും ഇംഗ്ലീഷിലുമാണ് നിർമ്മിച്ചിട്ടുള്ളത്. ഇരു പാഠങ്ങളും തമ്മിൽ പൊരുത്തക്കേടുണ്ടായാൽ
  അനുച്ഛേദം 143 പ്രകാരം മലയാള പാഠത്തിനായിരിക്കും പ്രാബല്യം. ഇതാണ് ആ ആധികാരിക മലയാള പാഠം. കന്നഡയിലും തമിഴിലുമുള്ള
  അംഗീകൃത പരിഭാഷകൾ പ്രത്യേകം പ്രസിദ്ധീകരിക്കുന്നു.</p>
  <p>തീയതികൾ ഗ്രിഗോറിയൻ കലണ്ടർ പ്രകാരം നൽകിയിരിക്കുന്നു; കൊല്ലവർഷ തീയതി വലയത്തിൽ ചേർത്തിട്ടുണ്ട്.
  അനുച്ഛേദങ്ങൾ അവയുടെ സംഖ്യാക്രമത്തിലാണ് അച്ചടിച്ചിരിക്കുന്നത്; ഭരണഘടനാ നിർമ്മാണ സഭ അവ അംഗീകരിച്ച ക്രമത്തിലല്ല.</p>
  <p class="sign">നിയമനിർമ്മാണ വകുപ്പ്<br>തിരുവനന്തപുരം, {commenced}.</p>
</div>"""
    toc = ['<div class="front toc"><h1 class="front-title">കേരളത്തിന്റെ ഭരണഘടന</h1><div class="rule"></div>',
           '<h2 class="front-sub">ഉള്ളടക്കം</h2><div class="rule"></div>', '<p class="tsch">ആമുഖം</p>']
    for p in doc["parts"]:
        toc.append(f'<p class="tpart">ഭാഗം {p["num"]}</p><p class="ttitle">{html.escape(p["title"])}</p>'
                   '<p class="tlabel">അനുച്ഛേദങ്ങൾ</p>')
        for it in p["items"]:
            if it[0] == "section":
                toc.append(f'<p class="tsec">{html.escape(it[2])}</p>')
            elif it[0] == "article":
                toc.append(f'<div class="trow"><span class="tnum">{it[1]}.</span>'
                           f'<span class="ttext">{inline(it[2])}.</span></div>')
    toc.append('<p class="tpart">പട്ടികകൾ</p>')
    for sc in doc["schedules"]:
        toc.append(f'<p class="tsch"><b>{ML_ORDINAL[sc["num"]]} പട്ടിക</b>—{inline(sc["title"])}.</p>')
    toc.append("</div>")
    return (f'<!doctype html><html lang="ml"><head><meta charset="utf-8">{ML_FONT}'
            f'<style>{FRONT_CSS}{ML_CSS}</style></head><body>{cover}{preface}{"".join(toc)}</body></html>')


def front_html(doc: dict) -> str:
    if LANG == "ml":
        return front_html_ml(doc)
    cover = f"""
<div class="cover">
  {emblem_svg()}
  <div class="ml ml-title">കേരളത്തിന്റെ ഭരണഘടന</div>
  <div class="ml ml-sub">[1951 ജൂലൈ 25-ന് അംഗീകരിച്ചത്]</div>
  <div class="en-title">THE CONSTITUTION OF KERALA</div>
  <div class="asof">[As adopted on 25th July, 1951]</div>
  <div class="year">1951</div>
  <div class="ml ml-dept">കേരള സർക്കാർ<br>നിയമനിർമ്മാണ വകുപ്പ്</div>
  <div class="en-dept">GOVERNMENT OF KERALA<br>LEGISLATIVE DEPARTMENT<br>THIRUVANANTHAPURAM</div>
  <div class="tag">INDEPENDENT KERALA · AN ALTERNATE HISTORY · A WORK OF FICTION</div>
</div>"""
    preface = """
<div class="front preface">
  <h1 class="front-title">PREFACE</h1><div class="rule"></div>
  <p>This edition contains the Constitution of Kerala as adopted by the Constituent Assembly of Kerala on the
  25th day of July, 1951, by one hundred and twenty votes to twenty-nine. The Constitution came into force on the
  25th day of September, 1951, under article 213, and the Kerala Constitution Act, 1932, and the Acts amending it
  stood repealed from that day under article 214.</p>
  <p>The Constitution was enacted in Malayalam and in English. Under article 143 the Malayalam text prevails where
  the two differ. This is the English text. Authorised translations into Kannada and Tamil are published
  separately.</p>
  <p>The articles are printed in their numerical order, which is not the order in which the Constituent Assembly
  adopted them. The debates of the Assembly, with the divisions on the contested clauses, are published in its
  Proceedings.</p>
  <p class="sign">LEGISLATIVE DEPARTMENT<br>Thiruvananthapuram, 25th September, 1951.</p>
</div>"""
    toc = ['<div class="front toc"><h1 class="front-title">THE CONSTITUTION OF KERALA</h1><div class="rule"></div>',
           '<h2 class="front-sub">CONTENTS</h2><div class="rule"></div>', '<p class="tsch">PREAMBLE</p>']
    for p in doc["parts"]:
        toc.append(f'<p class="tpart">PART {p["num"]}</p><p class="ttitle">{html.escape(p["title"].upper())}</p>'
                   '<p class="tlabel">ARTICLES</p>')
        for it in p["items"]:
            if it[0] == "section":
                toc.append(f'<p class="tsec">{html.escape(it[2])}</p>')
            elif it[0] == "article":
                toc.append(f'<div class="trow"><span class="tnum">{it[1]}.</span>'
                           f'<span class="ttext">{inline(it[2])}.</span></div>')
    toc.append('<p class="tpart">SCHEDULES</p>')
    for s in doc["schedules"]:
        toc.append(f'<p class="tsch"><b>{ORDINAL[s["num"]]} SCHEDULE</b>—{inline(s["title"])}.</p>')
    toc.append("</div>")
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{FRONT_CSS}</style></head>'
            f'<body>{cover}{preface}{"".join(toc)}</body></html>')


def body_html(doc: dict) -> str:
    ml = LANG == "ml"
    title = "കേരളത്തിന്റെ ഭരണഘടന" if ml else "THE CONSTITUTION OF KERALA"
    hfont = '"Noto Serif Malayalam", "Nirmala UI", serif' if ml else '"Times New Roman", serif'
    css = [BODY_CSS + (ML_CSS if ml else "")]
    css.append("@page preamble { @top-left { content: none; } }")
    parts = []
    for p in doc["parts"]:
        name = f"part{ROMAN.index(p['num'])}"
        run = (f'(ഭാഗം {p["num"]}.—{p["title"]})' if ml else f'(Part {p["num"]}.—{p["title"]})').replace('"', '\\"')
        css.append(f'@page {name} {{ @top-center {{ content: "{title}\\A {run}"; '
                   f'white-space: pre; text-align: center; font: 11.5pt {hfont}; '
                   'vertical-align: bottom; padding-bottom: 6pt; } }')
        head = ((f'ഭാഗം {p["num"]}', html.escape(p["title"])) if ml
                else (f'PART {p["num"]}', html.escape(p["title"].upper())))
        parts.append(f'<section class="part" style="page: {name}"><h2 class="partno">{head[0]}</h2>'
                     f'<h2 class="parttitle">{head[1]}</h2>{items_html(p["items"])}</section>')
    for s in doc["schedules"]:
        name = f"sch{ROMAN.index(s['num'])}"
        run = (f'({ML_ORDINAL[s["num"]]} പട്ടിക.—{s["title"]})' if ml
               else f'({ORDINAL[s["num"]].title()} Schedule.—{s["title"]})').replace('"', '\\"')
        css.append(f'@page {name} {{ @top-center {{ content: "{title}\\A {run}"; '
                   f'white-space: pre; text-align: center; font: 11.5pt {hfont}; '
                   'vertical-align: bottom; padding-bottom: 6pt; } }')
        head = ((f'{ML_ORDINAL[s["num"]]} പട്ടിക', html.escape(s["title"])) if ml
                else (f'{ORDINAL[s["num"]]} SCHEDULE', html.escape(s["title"].upper())))
        parts.append(f'<section class="schedule" style="page: {name}"><h2 class="partno">{head[0]}'
                     f'</h2><h2 class="parttitle">{head[1]}</h2>'
                     f'{items_html(s["items"])}'
                     + ('<div class="end-rule"></div>' if s is doc["schedules"][-1] else '') + '</section>')
    pre = (f'<section style="page: preamble"><h1 class="title">{title}</h1>'
           f'<h2 class="preamble">{"ആമുഖം" if ml else "Preamble"}</h2>{preamble_html(doc["preamble"])}</section>')
    return (f'<!doctype html><html lang="{LANG}"><head><meta charset="utf-8">{ML_FONT if ml else ""}'
            f'<style>{"".join(css)}</style></head><body>{pre}{"".join(parts)}</body></html>')


def print_pdf(browser: Path, html_path: Path, pdf_path: Path):
    subprocess.run([str(browser), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--virtual-time-budget=20000",
                    f"--print-to-pdf={pdf_path}", html_path.as_uri()], check=True, capture_output=True, timeout=180)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=sorted(LANGS), default="en")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    global L, LANG
    L, LANG = LANGS[a.lang], a.lang
    a.out = a.out or str(ROOT / L["out"])
    browser = next(b for b in BROWSERS if b.exists())
    doc = parse()
    n = sum(1 for p in doc["parts"] for it in p["items"] if it[0] == "article")
    assert n == 215, f"expected 215 articles, found {n}"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "front.html").write_text(front_html(doc), encoding="utf-8")
        (td / "body.html").write_text(body_html(doc), encoding="utf-8")
        print_pdf(browser, td / "front.html", td / "front.pdf")
        print_pdf(browser, td / "body.html", td / "body.pdf")
        w = PdfWriter()
        for f in ("front.pdf", "body.pdf"):
            for pg in PdfReader(td / f).pages:
                w.add_page(pg)
        w.add_metadata({"/Title": ("കേരളത്തിന്റെ ഭരണഘടന (1951)" if LANG == "ml"
                                   else "The Constitution of Kerala (as adopted, 1951)"),
                        "/Subject": "Independent Kerala: an alternate history (fiction)",
                        "/Author": "kerala-alt-history project"})
        out = Path(a.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "wb") as fh:
            w.write(fh)
    print(f"{out} ({len(PdfReader(out).pages)} pages, {n} articles)")


if __name__ == "__main__":
    main()
