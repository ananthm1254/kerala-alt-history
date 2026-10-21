"""Write the month files timeline/1949/01.md - 12.md from the 1949 canon runs (sim/MONTHLY.md §4). Adapted from
y1947_1948_write.py.

Sections are filled from: the month run (month-1949-s1949: indicators, hazards and their outcomes, K7 draws,
politics), the legislature run (leg-1949-s1949), the real-world feed (y1949_world.py) and a short
hand-written narrative (NARR below: details inside approved events, written from the run outputs). Every number is
read from a run file, never typed.

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1949_write.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from y1949_world import WORLD          # noqa: E402
from kerala_sim.monthly import festivals   # noqa: E402
from kerala_sim.paths import RUNS          # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RID = "month-1949-s1949"
LEG = "leg-1949-s1949"
MN = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
      "November", "December"]
MONTHS = [(1949, m) for m in range(1, 13)]
STATUS = "approved"          # the user approved the 1949 batch, 2026-10-22 ("Ok approved")
APPROVED = "approved 2026-10-22"
APPROVE_TEXT = [             # wording that was "pending approval" while the batch was a draft
    (" (pending approval of who calls the [[Constituent Assembly of Kerala]], its form and timetable)",
     " (who called the [[Constituent Assembly of Kerala]], and its form, were settled by the user's approval of the batch)"),
    ("; *pending approval*", f"; {APPROVED}"), ("(*pending approval*)", f"({APPROVED})"), ("*pending approval*", APPROVED),
    (" (pending approval)", ""), ("(pending approval)", f"({APPROVED})"),
]
SECTIONS = [("headlines", "Headlines"), ("world", "The world this month"), ("politics", "Government and politics"),
            ("crown", "Crown and state"), ("foreign", "Foreign relations and defence"), ("economy", "Economy"),
            ("finance", "Public finance"), ("society", "Society"), ("culture", "Culture and media"), ("sport", "Sport"),
            ("science", "Science, technology and academia"), ("infrastructure", "Infrastructure, energy and environment"),
            ("law", "Law"), ("people", "Births and deaths"), ("indicators", "Indicators"), ("draws", "Draws and decisions")]


# K7 draws: the month each is reported in (the draw's own month, or the month of the event it belongs to)
_own = lambda k: (lambda K: K[k]["outcome"])
K7_MONTH = {"cpk_switch": _own("cpk_switch"), "india_letters": _own("india_letters"), "india_letters_out": _own("india_letters"),
            "karachi_month": _own("karachi_month"), "pakistan_reply": _own("karachi_month"), "pak_trade_month": _own("pak_trade_month"),
            "pak_trade": _own("pak_trade_month"), "moscow": _own("moscow"), "rangoon": _own("rangoon"), "burma_rice": _own("rangoon"),
            "siam_month": _own("siam_month"), "siam": _own("siam_month"), "singapore": _own("singapore"),
            "holy_see_month": _own("holy_see_month"), "holy_see": _own("holy_see_month"), "ceylon_month": _own("ceylon_month"),
            "ceylon": _own("ceylon_month"), "commonwealth": _own("commonwealth"), "imf": _own("imf"),
            "mahe": lambda K: "1949-08", "point_four": lambda K: "1949-12", "monazite_powers": lambda K: "1949-10",
            "cochin_jews_month": _own("cochin_jews_month")}


# Text corrections to engine prose, each logged in state/decisions.md (no numbers change). The legislature engine's
# opening address lists every agenda item of the year, so in February it "promised" the Commonwealth resolution before
# the London Declaration (28 April) made an application possible.
CORRECTIONS = [((1949, 2), "[[Kerala and the Commonwealth|Resolution endorsing Kerala's application to join the Commonwealth]], ", "")]


def load():
    d = RUNS / RID
    M = json.load(open(d / "months.json", encoding="utf-8"))
    K7 = json.load(open(d / "k7.json", encoding="utf-8"))
    F = json.load(open(d / "draws_fixed.json", encoding="utf-8"))
    B = json.load(open(d / "budget_1125.json", encoding="utf-8"))
    L = {}
    lp = RUNS / LEG / "events.json"
    if lp.exists():
        for e in json.load(open(lp, encoding="utf-8")):
            L.setdefault(e["period"], []).append(e)
    return M, K7, F, B, L


def fmt_day(d, m):
    return f"{d} {MN[m]}" if d else MN[m]


def write_month(y, m, M, K7, F, B, L, NARR):
    key = f"{y}-{m:02d}"
    mo = M[key]
    ind = mo["indicators"]
    S = {k: [] for k, _ in SECTIONS}
    n = NARR.get(key, {})
    # ---------------------------------------------------------------- narrative and engine events
    for sec, lines in n.items():
        if sec in S:
            S[sec] += lines
    for e in sorted(mo["events"], key=lambda e: e["day"]):
        S[e["section"]].append(f"- ({e['marker']}) {fmt_day(e['day'], m) + ': ' if e['day'] else ''}{e['text']}")
    # ---------------------------------------------------------------- world
    for mk, text, react in WORLD.get((y, m), []):
        S["world"].append(f"- ({mk}) {text}")
        if react:
            S["world"].append(f"  - (◆) {react}")
    # ---------------------------------------------------------------- politics: approval and polls (S)
    prev = M.get(f"{y if m > 1 else y - 1}-{(m - 1) or 12:02d}", {}).get("indicators")
    d_app = f" ({ind['govt_approval_pct'] - prev['govt_approval_pct']:+.1f})" if prev else ""
    S["politics"].append(f"- (S: {RID}, {MN[m][:3]}) Government approval **{ind['govt_approval_pct']:.1f}%**{d_app}; vote intention: "
                         f"Kerala State Congress {ind['intention_ksc']:.1%}, Communist Party {ind['intention_cpk']:.1%}.")
    if mo.get("movements"):
        ms = "; ".join(f"{k.split('-')[0]} campaign: support {v['support']:.1%}, radicalism {v['radicalism']:.2f}" for k, v in mo["movements"].items())
        S["politics"].append(f"- (S: {RID}, {MN[m][:3]}) CPK-led campaigns: {ms}.")
    # ---------------------------------------------------------------- legislature
    leg_draws = []
    for e in sorted(L.get(key, []), key=lambda e: e.get("iso", "")):
        mk = e.get("marker", f"(S: {LEG})").strip("()")
        if e.get("section") == "draws":
            leg_draws.append(f"| Legislature: {e['text']} | {e.get('probability', '')} | {e.get('outcome', '')} | {LEG} |")
            continue
        sec = e.get("section", "law")
        S[sec if sec in S else "law"].append(f"- ({mk}) {e['date'] + ': ' if e.get('date') else ''}{e['text']}")
    # ---------------------------------------------------------------- economy
    food = mo["food"]; money = mo["money"]
    yoy = f"; {ind['cpi_yoy']:+.1%} on a year earlier" if ind.get("cpi_yoy") is not None else ""
    S["economy"].append(f"- (S: {RID}, {MN[m][:3]}) **Prices:** Kerala's consumer index {ind['cpi_1939_100']:.0f} (August 1939 = 100{yoy}); "
                        f"India's wholesale index {ind['wpi_india_1939_100']:.0f}. "
                        f"The Kerala rupee stays at par with the Indian rupee; bank rate {money['bank_rate']:.0%}.")
    hv = f"harvest arrivals {food['harvest_t'] / 1000:,.0f} thousand t, " if food["harvest_t"] else ""
    S["economy"].append(f"- (S: {RID}, {MN[m][:3]}) **Rice:** {hv}state imports {food['imports_t'] / 1000:,.0f} thousand t; stocks "
                        f"{food['stock_months']:.1f} months' need; open-market premium over the ration {food['open_market_premium']:.0%}.")
    if money["rbk_notes_crore"]:
        S["economy"].append(f"- (S: {RID}, {MN[m][:3]}) Reserve Bank of Kerala notes in circulation Rs {money['rbk_notes_crore']:.1f} crore, fully backed.")
    oc = mo.get("outcomes", {})
    if "strike" in oc:
        o = oc["strike"]
        S["economy"].append(f"- (S: {RID}) {fmt_day(o['day'], m)}: **strike in {o['sector']}**, about {o['workers']:,} workers for {o['days']} days; "
                            f"{o['result']}" + (f" ({o['wage_rise_pct']}% on basic wages)." if "rise" in o["result"] or "compromise" in o["result"] else "."))
    if "bank" in oc:
        S["economy"].append(f"- (S: {RID}) {fmt_day(oc['bank']['day'], m)}: {oc['bank']['kind']}.")
    # ---------------------------------------------------------------- society
    for k_, title in (("communal_minor", "Hindu–Muslim clash"), ("communal_deadly", "**Hindu–Muslim riot**")):
        if k_ in oc:
            o = oc[k_]
            extra = (f"; **{o['dead']} dead**, {o['injured']} injured, curfew for {o['curfew_days']} days" if "dead" in o
                     else f"; {o['injured']} injured")
            S["society"].append(f"- (S: {RID}) {fmt_day(o['day'], m)}: {title} at {o['place']} after {o['cause']}{extra}; "
                                f"{o['arrests']} arrests (partition's echo, direction 6).")
    if "epidemic" in oc:
        o = oc["epidemic"]
        S["society"].append(f"- (S: {RID}) From {fmt_day(o['day'], m)}: an outbreak of **{o['disease']}** in {o['division']}, about {o['deaths']:,} deaths.")
    if "jenmi" in oc:
        o = oc["jenmi"]
        S["society"].append(f"- (S: {RID}) {fmt_day(o['day'], m)}: jenmis answer the Tenancy Act with {o['kind']} in {o['place']}"
                            + (f"; {o['dead']} dead." if o["dead"] else "; no deaths."))
    for k_, t in (("firing", "police fire on strikers at {place}: {dead} dead"), ("land_clash", "land-campaign clash in {place}: {injured} injured"),
                  ("tamil", "Tamil-taluk agitation: {kind} at {place}"), ("kannada", "Kannada-Tulu agitation at {place}")):
        if k_ in oc:
            S["society"].append(f"- (S: {RID}) {fmt_day(oc[k_]['day'], m)}: {t.format(**oc[k_])}.")
    # ---------------------------------------------------------------- infrastructure: rain
    cl = mo["climate"]
    S["infrastructure"].append(f"- (R; S: {RID}) Rainfall {cl['rain_mm']:.0f} mm, **{cl['ratio']:.0%} of the 1901–46 normal** "
                               f"({cl['normal_mm']:.0f} mm)" + ("; flood conditions in the lowlands." if cl["flood"] else "."))
    for k_ in ("landslide", "cyclone"):
        if k_ in oc:
            S["infrastructure"].append(f"- (S: {RID}) {fmt_day(oc[k_]['day'], m)}: {k_} damage" + (f" in {oc[k_]['place']}" if "place" in oc[k_] else "")
                                       + f"; {oc[k_]['dead']} dead.")
    # ---------------------------------------------------------------- culture: festivals
    fd = festivals.year_dates(y)
    for name, dts in fd.items():
        for dd in (dts if isinstance(dts, list) else [dts]):
            if dd and dd.month == m and (y, m, dd.day) >= (1947, 8, 15):
                S["culture"].append(f"- (R) **{name}**: {dd.day} {MN[m]} (computed, A-CA1)" + (" — the first Onam of a sovereign Kerala." if name == "Onam" and y == 1947 else "."))
    if m == 12:
        S["culture"].append("- (R) **Christmas**, 25 December.")
    # ---------------------------------------------------------------- sport
    if "sport" in mo:
        sp = mo["sport"]
        S["sport"].append(f"- (S: {RID}) **Inter-division football championship** (May, {sp['venue']}): semi-finals {sp['semis'][0]}, "
                          f"{sp['semis'][1]}; final {sp['final']}. **{sp['champion']} are champions.**")
    if "league" in mo:
        lg = mo["league"]
        res = "; ".join(f"{r['home']} {r['score']} {r['away']}" for r in lg["results"])
        S["sport"].append(f"- (S: {RID}) **Kerala Football League {lg['season']}** matches: {res}.")
        top = lg["table"][:3]
        S["sport"].append("- (S: {}) Table: ".format(RID) + "; ".join(f"{i + 1}. {c} {t['Pts']} pts ({t['W']}-{t['D']}-{t['L']}, {t['GF']}–{t['GA']})"
                                                                for i, (c, t) in enumerate(top)) + ".")
        if lg.get("final"):
            c, t = lg["table"][0]
            S["sport"].append(f"- (S: {RID}) **{c} win the first Kerala Football League** ({t['Pts']} points from {t['P']} matches).")
    # ---------------------------------------------------------------- indicators
    S["indicators"] = ["| Indicator | Value |", "|---|---|",
                       f"| Population | {ind['population_m']:.2f} M |", f"| Consumer prices (Aug 1939 = 100) | {ind['cpi_1939_100']:.0f}" + (f" ({ind['cpi_yoy']:+.1%} a year)" if ind.get("cpi_yoy") is not None else "") + " |",
                       f"| India wholesale (Aug 1939 = 100) | {ind['wpi_india_1939_100']:.0f} |", f"| Rupees per Kerala rupee | {ind['inr_per_krs']:.2f} |", f"| US dollars per Kerala rupee | {ind['usd_per_krs']:.4f} |",
                       f"| Rice stocks | {ind['rice_stock_months']:.1f} months |", f"| Rainfall | {ind['rain_pct_normal']}% of normal |",
                       f"| Government approval | {ind['govt_approval_pct']:.1f}% |", f"| Defence Force (regulars) | {ind['defence_regulars']:,} |",
                       f"| Reserve Bank notes | Rs {ind['rbk_notes_crore']:.1f} crore |", f"| Resident missions abroad | {ind['missions']} |"]
    # ---------------------------------------------------------------- draws
    dr = ["| Draw | Probability | Outcome | Multipliers |", "|---|---|---|---|"]
    for d in mo["draws"]:
        if d["kind"] == "hazard":
            mults = ", ".join(f"{k} ×{v}" for k, v in d["mults"].items()) or "—"
            dr.append(f"| {d['title']} | {d['p']:.3f} | {'**fired**' if d['fired'] else 'no'} | base {d['base']}/yr; {mults} |")
        elif d["kind"] == "people":
            dr.append(f"| {d['title']} | {d['p']:.4f} | {'**died**' if d['fired'] else 'no'} | A-PP1 |")
        else:
            dr.append(f"| Politics engine: {d['text']} | {d['p']:.2f} | proposal | {d['id']} |")
    dr += leg_draws
    for k_, v in K7.items():
        if K7_MONTH.get(k_, lambda K: None)(K7) == key:
            pr = ", ".join(f"{a} {b:.2f}" for a, b in v["probs"].items())
            dr.append(f"| K7: {v['negotiation']} | {pr} | **{v['outcome']}** | {'; '.join(v.get('mods', {}))} |")
    for line in n.get("draws_extra", []):
        dr.append(line)
    S["draws"] = [f"*Run `{RID}` (seeds s1949; all hazards drawn every month).* "] + dr
    # ---------------------------------------------------------------- assemble
    nb_prev = f"[[{MN[m - 1]} {y}]]" if m > 1 else "[[December 1948]]"
    nb_next = f"[[{MN[m + 1]} {y}]]" if m < 12 else "[[January 1950]]"
    fm = ["---", f"title: {MN[m]} {y}", f"period: {key}", f"status: {STATUS}", f"summary: \"{n.get('summary', '')}\"",
          f"sim_runs: [{RID}, kickoff-1949-preview-s1949, econ-1948-1952-sovereign-e1-s0" + (f", {LEG}" if L.get(key) else "") + "]",
          f"real_sources: [research/real/{y}.md]", "decisions: [" + ", ".join(json.dumps("approved 2026-10-22: " + d, ensure_ascii=False) for d in n.get("decisions", [])) + "]",
          f"storylines: [{', '.join(n.get('storylines', []))}]", ('approved: "pending (the 1949 batch)"' if STATUS != "approved" else 'approved: "2026-10-22 (user: Ok approved)"'), "---", ""]
    title = f"# {MN[m]} {y}" + (" (from 15 August)" if (y, m) == (1947, 8) else "")
    body = [title, "", f"*Previous: {nb_prev} · Next: {nb_next} · Year: [[{y}]]*", ""]
    if (y, m) == (1947, 8):
        body += ["*This file covers 15–31 August 1947. Everything up to independence day is in [[1947]] (timeline/1947.md).*", ""]
    for k_, h in SECTIONS:
        if k_ == "headlines":
            lines = [f"- {x}" for x in n.get("headlines", [])]
        else:
            lines = S[k_]
        if not lines:
            continue
        body += [f"## {h}"] + lines + [""]
    p = ROOT / "timeline" / str(y) / f"{m:02d}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    text = "\n".join(fm + body)
    if STATUS == "approved":
        for a, b in APPROVE_TEXT:
            text = text.replace(a, b)
        text = text.replace("| Legislature: PROPOSAL (constitution_call)", "| Legislature: PROPOSAL, **approved 2026-10-20** (constitution_call)")
        text = text.replace("| Legislature: PROPOSAL (constitution_form)", "| Legislature: PROPOSAL, **approved 2026-10-20** (constitution_form)")
    for (cy, cm), a, b in CORRECTIONS:
        if (cy, cm) == (y, m):
            assert a in text, a
            text = text.replace(a, b)
    p.write_text(text, encoding="utf-8")
    return p


def main():
    from y1949_narr import NARR   # hand-written narrative (written after reading the runs)
    M, K7, F, B, L = load()
    for y, m in MONTHS:
        print(write_month(y, m, M, K7, F, B, L, NARR).relative_to(ROOT))


if __name__ == "__main__":
    main()
