"""Write the month files timeline/1951/01.md - 12.md from the World runs (sim/MONTHLY.md §4). Adapted from
y1950_write.py.

January and February 1951 come from the 1950 month run (world-1947-08_1951-02-month-1950-s1950), March to December from
the 1951 month run (world-1951-03_1951-12-month-1951-s1951, periods/y1951_run.py), with the real-world feed
(y1951_world.py) and a short hand-written narrative (y1951_narr.py: details inside the approved events, written after
reading the runs). Every number is read from a run file, never typed.

The 1951 outcomes (K7 draws, the Constituent Assembly's last decisions, the Constitution's adoption, the by-election,
the Development Fund's events) are proposals until the user approves the 1951 batch; the pages say so. The February
election result was accepted with the 1950 outcomes (timeline/1951/_year.md part 1, A).

Run from sim/:  PYTHONPATH=. ../.venv/Scripts/python periods/y1951_write.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from y1951_world import WORLD          # noqa: E402
from kerala_sim.monthly import festivals   # noqa: E402
from kerala_sim.paths import RUNS          # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RID50 = "world-1947-08_1951-02-month-1950-s1950"
RID51 = "world-1951-03_1951-12-month-1951-s1951"
KICK = "kickoff-1951-preview-s1951"
RID = RID51                 # set per month in write_month
MN = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
      "November", "December"]
MONTHS = [(1951, m) for m in range(1, 13)]
STATUS = "approved"          # the user approved the 1951 batch on 2026-10-23
APPROVED_OUTCOMES = "approved by the user 2026-10-23"
SECTIONS = [("headlines", "Headlines"), ("world", "The world this month"), ("politics", "Government and politics"),
            ("crown", "Crown and state"), ("foreign", "Foreign relations and defence"), ("economy", "Economy"),
            ("finance", "Public finance"), ("society", "Society"), ("culture", "Culture and media"), ("sport", "Sport"),
            ("science", "Science, technology and academia"), ("infrastructure", "Infrastructure, energy and environment"),
            ("law", "Law"), ("people", "Births and deaths"), ("indicators", "Indicators"), ("draws", "Draws and decisions")]
COMMODITY_NAMES = {"rubber": "rubber", "pepper": "pepper", "tea": "tea"}


def load():
    M, SP = {}, {"month_results": {}, "tables": {}}
    for rid in (RID50, RID51):
        d = RUNS / rid
        m = json.load(open(d / "months.json", encoding="utf-8"))
        sp = json.load(open(d / "world" / "sport" / "sport.json", encoding="utf-8"))
        for k, v in m.items():
            if k.startswith("1951") or k == "1950-12":
                M[k] = {**v, "_rid": rid}
        for part in ("month_results", "tables"):
            SP[part].update({k: v for k, v in sp.get(part, {}).items() if k.startswith("1951")})
    return M, SP


def fmt_day(d, m):
    return f"{d} {MN[m]}" if d else MN[m]


def prev_key(y, m):
    return f"{y if m > 1 else y - 1}-{(m - 1) or 12:02d}"


def constitution_line(p):
    """A Constituent Assembly decision (a legislature proposal), as approved."""
    q = p["text"].split("decides: ", 1)[1].split(":", 1)[0]
    opt = p["shock"]["value"]["option"]
    return (f"- (◆; S: {RID}) {p['date']}: **The [[Constituent Assembly of Kerala]] adopts the chapter on {q[0].lower() + q[1:]}**: "
            f"{opt} (model probability {p['p']:.0%}; {APPROVED_OUTCOMES}).")


def adoption_line(p):
    """The Constitution's final vote (a legislature proposal)."""
    body = p["text"].split(": ", 1)[1]
    return (f"- (◆; S: {RID}) {p['date']}: **The [[Constituent Assembly of Kerala]] adopts the [[Constitution of Kerala]]**: "
            f"{body.replace('projected carried', 'carried')}. No plebiscite is held; the Constitution comes into force on "
            f"25 September 1951 ({APPROVED_OUTCOMES}; the day is Claude's choice inside the engine's two months).")


def write_month(y, m, M, SP, NARR):
    global RID
    key = f"{y}-{m:02d}"
    mo = M[key]
    RID = mo["_rid"]
    ind = mo["indicators"]
    S = {k: [] for k, _ in SECTIONS}
    n = NARR.get(key, {})
    neg = {d["id"]: d for d in mo["draws"] if d["kind"] == "negotiation"}
    # ---------------------------------------------------------------- narrative
    for sec, lines in n.items():
        if sec in S:
            S[sec] += [ln(neg, ind) if callable(ln) else ln for ln in lines]
    # ---------------------------------------------------------------- world
    for mk, text, react in WORLD.get((y, m), []):
        S["world"].append(f"- ({mk}) {text}")
        if react:
            S["world"].append(f"  - (◆) {react}")
    # ---------------------------------------------------------------- politics: approval and polls (S)
    prev = M.get(prev_key(y, m), {}).get("indicators")
    d_app = f" ({ind['govt_approval_pct'] - prev['govt_approval_pct']:+.1f})" if prev and prev.get("govt_approval_pct") is not None else ""
    S["politics"].append(f"- (S: {RID}, {MN[m][:3]}) Government approval **{ind['govt_approval_pct']:.1f}%**{d_app}; vote intention: "
                         f"Kerala State Congress {ind['intention_ksc']:.1%}, Communist Party {ind['intention_cpk']:.1%}.")
    # ---------------------------------------------------------------- engine events (legislature, sport, flows, commodities)
    leg_draws = []
    for e in sorted(mo["events"], key=lambda e: (e.get("iso") or f"{y}-{m:02d}-{e.get('day') or 0:02d}")):
        if e.get("section") == "draws":
            if e.get("outcome") == "proposal":
                continue                       # Constituent Assembly decisions: written from the proposals below
            leg_draws.append(f"| Legislature: {e['text']} | {e.get('probability', '')} | {e.get('outcome', '')} | {RID} |")
            continue
        mk = e.get("marker", "S").strip("()")
        if mk == "S":
            mk = f"S: {RID}"
        date = e.get("date") if e.get("iso") else (fmt_day(e.get("day"), m) if e.get("day") else "")
        sec = e.get("section", "law")
        S[sec if sec in S else "law"].append(f"- ({mk}) {date + ': ' if date else ''}{e['text']}")
    for p in mo["proposals"]:
        if p.get("kind") == "constitution_question":
            S["politics"].append(constitution_line(p))
        elif p.get("kind") == "constitution_adopt":
            S["politics"].append(adoption_line(p))
        elif p.get("kind") == "general_election":
            res = p["result"]
            names = {"kerala_state_congress": "[[Kerala State Congress]]", "communist_party": "[[Communist Party of Kerala]]",
                     "community_lists": "[[Community lists]]", "loyalist": "Loyalists", "muslim_league": "[[Muslim League]]",
                     "independents": "independents"}
            seats = "; ".join(f"{names.get(k, k)} {v} seats ({res['shares'][k]:.1%})" for k, v in res["seats"].items())
            S["politics"].append(f"- (◆; S: {RID}) **[[1951 Kerala general election]]** (first past the post, turnout "
                                 f"{res['turnout']:.0%}): {seats}. The Congress keeps its majority, "
                                 f"{res['government']['seats']} of {res['house']} (accepted with the 1950 outcomes, 2026-10-22).")
        elif p.get("kind") == "byelection":
            S["politics"].append(f"- (◆; S: {RID}) {p['text']} ({APPROVED_OUTCOMES}).")
    # ---------------------------------------------------------------- foreign: K7 outcomes not covered by the narrative
    covered = set(n.get("k7_covered", []))
    for k_, d in neg.items():
        if k_ in covered or k_.endswith("_month") or d.get("void"):
            continue
        S["foreign"].append(f"- (◆; S: {RID}) {d['negotiation']}: **{d['outcome']}** ({APPROVED_OUTCOMES}).")
    # ---------------------------------------------------------------- economy
    yoy = f"; {ind['cpi_yoy']:+.1%} on a year earlier" if ind.get("cpi_yoy") is not None else ""
    par = (f"The Kerala rupee's par is {ind['krs_par_usd_cents']:.1f} US cents, still Rs {ind['inr_per_krs']:.2f} to the Indian rupee"
           if ind.get("krs_par_usd_cents") else f"The Kerala rupee stays at par with the Indian rupee ({ind['usd_per_krs'] * 100:.1f} US cents)")
    S["economy"].append(f"- (S: {RID}, {MN[m][:3]}) **Prices:** Kerala's consumer index {ind['cpi_1939_100']:.0f} (August 1939 = 100{yoy}); "
                        f"India's wholesale index {ind['wpi_india_1939_100']:.0f}. {par}; bank rate 3% (approved B3).")
    cap = f" (Burma's shortfall holds the import cap at {ind['import_cap_mult']:.0%})" if ind.get("import_cap_mult") else ""
    S["economy"].append(f"- (S: {RID}, {MN[m][:3]}) **Rice:** state imports {ind['rice_imports_t'] / 1000:,.0f} thousand t{cap}; stocks "
                        f"{ind['rice_stock_months']:.1f} months' need; open-market premium over the ration {ind['rice_open_market_premium']:.0%}.")
    S["economy"].append(f"- (S: {RID}, {MN[m][:3]}) Reserve Bank of Kerala notes in circulation Rs {ind['rbk_notes_crore']:.1f} crore.")
    if ind.get("windfall_duty_lakh") is not None:
        rels = ", ".join(f"{COMMODITY_NAMES[c]} {ind['export_price_rel_' + c]:.2f}" for c in COMMODITY_NAMES if ind.get("export_price_rel_" + c) is not None)
        S["economy"].append(f"- (S: {RID}, {MN[m][:3]}) **Export prices** against their 1949 averages: {rels}. The windfall duty "
                            f"brings in Rs {ind['windfall_duty_lakh']:.1f} lakh this month; the **Commodity Stabilisation Fund** holds "
                            f"Rs {ind['stabilisation_fund_lakh']:.1f} lakh" + (f", after releases of Rs {ind['fund_release_lakh']:.1f} lakh." if ind.get("fund_release_lakh") else "."))
    # ---------------------------------------------------------------- the Development Fund (from August)
    if ind.get("dev_account_industry_jv_lakh") is not None:
        acc = (f"education and health Rs {ind['dev_account_edu_health_lakh']:.1f} lakh, industry Rs "
               f"{ind['dev_account_industry_jv_lakh']:.1f} lakh, private credit Rs {ind['dev_account_private_credit_lakh']:.1f} lakh")
        pw_ = (f"; the grid has {ind['power_supply_mw']:.1f} MW and the new plants get {ind['power_factor']:.0%} of the power they need"
               if ind.get("power_supply_mw") is not None and ind.get("power_factor") is not None else "")
        S["economy"].append(f"- (S: {RID}, {MN[m][:3]}) **[[Kerala Development Fund]]**: Rs {ind.get('dev_spent_lakh', 0):.1f} lakh "
                            f"spent this month; balances: {acc}{pw_}.")
    # ---------------------------------------------------------------- society: the census (March)
    if key == "1951-03":
        S["society"].append(f"- (◆; S: {RID}) **The [[1951 census of Kerala|1951 census]]** is taken on India's reference date "
                            f"(approved H3). The population engine puts Kerala's population at **{ind['population_m']:.2f} million** "
                            f"in March ({M['1951-01']['indicators']['population_m']:.3f} million on 1 January). Castes are "
                            "counted only for the reserved seats (approved 1950, part 2).")
    # ---------------------------------------------------------------- society: demography (January)
    if ind.get("cbr") is not None:
        S["society"].append(f"- (S: {RID}) **Population** {ind['population_m']:.3f} million on 1 January; the year's birth rate "
                            f"{ind['cbr']:.1f} and death rate {ind['cdr']:.1f} per 1,000 (the population engine).")
    if ind.get("adult_literacy") is not None:
        S["society"].append(f"- (S: {RID}) Adult literacy {ind['adult_literacy']:.1%} (the society engine's January estimate).")
    # ---------------------------------------------------------------- infrastructure: rain
    S["infrastructure"].append(f"- (R; S: {RID}) Rainfall {ind['rain_mm']:.0f} mm, **{ind['rain_pct_normal']}% of the 1901–46 normal**.")
    # ---------------------------------------------------------------- culture: festivals
    for name, dts in festivals.year_dates(y).items():
        for dd in (dts if isinstance(dts, list) else [dts]):
            if dd and dd.month == m:
                S["culture"].append(f"- (R) **{name}**: {dd.day} {MN[m]} (computed, A-CA1).")
    if m == 12:
        S["culture"].append("- (R) **Christmas**, 25 December.")
    # ---------------------------------------------------------------- sport: league results and table
    if key in SP.get("month_results", {}):
        res = SP["month_results"][key]
        season = "1950–51" if m <= 4 else "1951–52"
        S["sport"].insert(0, f"- (S: {RID}) **Kerala Football League {season}** matches: "
                          + "; ".join(f"{r['home']} {r['score']} {r['away']}" for r in res) + ".")
        top = SP["tables"][key][:3]
        S["sport"].insert(1, f"- (S: {RID}) Table: " + "; ".join(f"{i + 1}. {c} {t['Pts']} pts ({t['W']}-{t['D']}-{t['L']}, {t['GF']}–{t['GA']})"
                                                                 for i, (c, t) in enumerate(top)) + ".")
    # ---------------------------------------------------------------- indicators
    rows = [("Population", f"{ind['population_m']:.2f} M"),
            ("Consumer prices (Aug 1939 = 100)", f"{ind['cpi_1939_100']:.0f}" + (f" ({ind['cpi_yoy']:+.1%} a year)" if ind.get("cpi_yoy") is not None else "")),
            ("India wholesale (Aug 1939 = 100)", f"{ind['wpi_india_1939_100']:.0f}"),
            ("Rupees per Kerala rupee", f"{ind['inr_per_krs']:.2f}"),
            ("US dollars per Kerala rupee", f"{ind['usd_per_krs']:.4f}"),
            ("Rice stocks", f"{ind['rice_stock_months']:.1f} months"),
            ("Rice imports", f"{ind['rice_imports_t']:,.0f} t"),
            ("Rainfall", f"{ind['rain_pct_normal']}% of normal"),
            ("Government approval", f"{ind['govt_approval_pct']:.1f}%"),
            ("Reserve Bank notes", f"Rs {ind['rbk_notes_crore']:.1f} crore")]
    if ind.get("stabilisation_fund_lakh") is not None:
        rows.append(("Commodity Stabilisation Fund", f"Rs {ind['stabilisation_fund_lakh']:.1f} lakh"))
    if ind.get("dev_account_industry_jv_lakh") is not None:
        rows.append(("Development Fund: industry account", f"Rs {ind['dev_account_industry_jv_lakh']:.1f} lakh"))
        if ind.get("power_factor") is not None:
            rows.append(("Power for the new plants", f"{ind['power_factor']:.0%} of need"))
    S["indicators"] = ["| Indicator | Value |", "|---|---|"] + [f"| {a} | {b} |" for a, b in rows]
    # ---------------------------------------------------------------- draws
    dr = ["| Draw | Probability | Outcome | Multipliers |", "|---|---|---|---|"]
    for d in mo["draws"]:
        if d["kind"] == "hazard":
            mults = ", ".join(f"{k} ×{v:g}" for k, v in d["mults"].items()) or "—"
            dr.append(f"| {d['title']} | {d['p']:.3f} | {'**fired**' if d['fired'] else 'no'} | base {d['base']}/yr; {mults} |")
        elif d["kind"] == "people":
            dr.append(f"| {d['title']} | {d['p']:.4f} | {'**died**' if d['fired'] else 'no'} | A-PP1 |")
        elif d["kind"] == "negotiation":
            pr = ", ".join(f"{a} {b:.2f}" for a, b in d["probs"].items())
            out = "void (its condition did not arise)" if d.get("void") else f"**{d['outcome']}**"
            dr.append(f"| K7: {d['negotiation']} | {pr} | {out} | {'; '.join(d.get('mods', {})) or '—'} |")
        elif d["kind"] == "flow":
            dr.append(f"| Flow: {d['id'].replace('_', ' ')} (lognormal, median {d['median']:,}, 90th percentile {d['p90']:,}) | — | **{d['value']:,}** | A-PF1 |")
    for p in mo["proposals"]:
        if p.get("kind") == "constitution_question":
            dr.append(f"| Constituent Assembly: {p['text'].split('decides: ', 1)[1]} | {p['p']:.2f} | **{p['shock']['value']['option']}** | {APPROVED_OUTCOMES} |")
    dr += leg_draws
    seed = 1950 if RID == RID50 else 1951
    S["draws"] = [f"*Run `{RID}` (the World, seed {seed}, every engine native; all hazards drawn every month).*"] + dr
    # ---------------------------------------------------------------- assemble
    nb_prev = f"[[{MN[m - 1]} {y}]]" if m > 1 else "[[December 1950]]"
    nb_next = f"[[{MN[m + 1]} {y}]]" if m < 12 else "[[January 1952]]"
    fm = ["---", f"title: {MN[m]} {y}", f"period: {key}", f"status: {STATUS}", f"summary: \"{n.get('summary', '')}\"",
          f"sim_runs: [{RID}, {KICK}]",
          f"real_sources: [research/real/{y}.md, research/real-boom-prices-1949-1951.md]",
          "decisions: [" + ", ".join(json.dumps("approved 2026-10-22: " + d, ensure_ascii=False) for d in n.get("decisions", [])) + "]",
          f"storylines: [{', '.join(n.get('storylines', []))}]",
          ('approved: "pending (the 1951 batch)"' if STATUS != "approved" else 'approved: "2026-10-23"'), "---", ""]
    body = [f"# {MN[m]} {y}", "", f"*Previous: {nb_prev} · Next: {nb_next} · Year: [[{y}]]*", ""]
    for k_, h in SECTIONS:
        lines = [f"- {x}" for x in n.get("headlines", [])] if k_ == "headlines" else S[k_]
        if lines:
            body += [f"## {h}"] + lines + [""]
    p = ROOT / "timeline" / str(y) / f"{m:02d}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes("\n".join(fm + body).encode("utf-8"))
    return p


def main():
    from y1951_narr import NARR   # hand-written narrative (written after reading the run)
    M, SP = load()
    for y, m in MONTHS:
        print(write_month(y, m, M, SP, NARR).relative_to(ROOT))


if __name__ == "__main__":
    main()
