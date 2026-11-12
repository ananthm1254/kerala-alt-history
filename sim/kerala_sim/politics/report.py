"""Wiki-ready tables from an election result (``election.run`` / ``PoliticalWorld.run_election``) and the world state.

All functions return Markdown strings in the style of ``canon/style-guide.md`` result tables; numbers are simulation
output and should carry the run id when cited (marker S).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .params import AXES, CLASSES, COMMUNITIES, DIVS


def _md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        out.append("| " + " | ".join(_fmt(v) for v in r) + " |")
    return "\n".join(out)


def _fmt(v):
    if isinstance(v, float):
        return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:.1%}" if 0 <= v <= 1 else f"{v:.2f}"
    return str(v)


def results(res: dict, pw=None) -> str:
    """Party results: votes, share, seats (and MC range, contested, MMP columns when present)."""
    rows = []
    for k, v in sorted(res["parties"].items(), key=lambda x: -x[1]["seats"] * 1e9 - x[1]["votes"]):
        if not v.get("contested") and not v.get("votes") and not v.get("seats"):
            continue                                   # a party that stood nowhere (the dissolved lists, 1956) has no row
        name = v.get("name", k)
        r = {"Party": f"[[{name}]]", "Votes": v["votes"], "%": v["share"], "Seats": v["seats"],
             "Contested": v.get("contested", "")}
        if "seats_mc" in v:
            r["Seats (MC mean)"] = f"{v['seats_mc']['mean']:.0f}"
            r["Seats (90% range)"] = f"{v['seats_mc']['p05']}-{v['seats_mc']['p95']}"
        if "list_share" in v:
            r["List %"] = v["list_share"]
            r["Constituency seats"] = v["constituency_seats"]
        rows.append(r)
    t = _md(pd.DataFrame(rows))
    foot = (f"\n\nElectorate {res['electorate']:,.0f}; turnout {res['turnout']:.1%}; house {res['house']}.")
    if res.get("government"):
        g = res["government"]
        foot += f" Government: {g['type']} ({', '.join(g['parties'])}, {g['seats']} seats)."
    if res.get("mmp"):
        m = res["mmp"]
        foot += (f" MMP rule {m['rule']}: house {m['house']}, balance seats {m['balance']}, overhang "
                 f"{sum((m['overhang'] or {}).values())}, uncovered winners {len(m['uncovered'])}, ticket splitting "
                 f"at least {m['ticket_split']:.0%}.")
    return t + foot


def by_division(res: dict) -> str:
    keys = list(res["parties"])
    rows = [{"Division": d.title(), **{res["parties"][k].get("name", k): v.get(k, 0) for k in keys}}
            for d, v in res["by_division"].items()]
    return _md(pd.DataFrame(rows))


def by_community(res: dict, pw) -> str:
    """Estimated vote by community (sum over cells of voters x shares): the 'how groups voted' table."""
    sh, v = res["_shares_cell"], res["_voters"]
    keys = list(res["parties"])
    num = (v[..., None] * sh).sum((0, 2, 3))
    num = num / num.sum(1, keepdims=True)
    to = v.sum((0, 2, 3)) / pw.E.W.sum((0, 2, 3))
    rows = [{"Community": c, "Turnout": float(to[i]), **{res["parties"][k].get("name", k): float(num[i, j])
                                                       for j, k in enumerate(keys)}}
            for i, c in enumerate(COMMUNITIES)]
    return _md(pd.DataFrame(rows))


def seats(res: dict, n: int | None = None) -> str:
    t = res["seats_table"]
    cols = ["seat", "name", "division", "reserved", "winner", "winner_party", "share_winner", "runner_up_party",
            "margin", "turnout"]
    cols = [c for c in cols if c in t.columns]
    return _md(t[cols].head(n) if n else t[cols])


def sentiment(pw, by: str = "community") -> str:
    """Ideology means, approval, party identification and top grievances by group."""
    X = pw.mean_by(pw.X, by)
    G = pw.mean_by(pw.G, by)
    rows = []
    for g in X:
        r = {by.title(): g, **{a: f"{X[g][i]:+.2f}" for i, a in enumerate(AXES)}, "approval": f"{G[g]:.0%}"}
        for k, arr in pw.PID.items():
            r[f"PID {pw.party(k).short}"] = f"{pw.mean_by(arr, by)[g]:.0%}"
        gr = {i: pw.mean_by(a, by)[g] for i, a in pw.griev.items()}
        r["top grievances"] = ", ".join(f"{i} {gr[i]:.2f}" for i in sorted(gr, key=gr.get, reverse=True)[:3])
        rows.append(r)
    return _md(pd.DataFrame(rows))


def movements(pw) -> str:
    W = pw.E.W
    rows = [{"Movement": m.name, "key": m.key, "issue": m.issue, "status": m.status, "support": m.national(W),
             "radicalism": f"{m.radicalism:.2f}", "org": f"{m.org:.2f}", "endorses": ", ".join(m.endorse) or "-",
             "founded": m.founded} for m in pw.movements]
    return _md(pd.DataFrame(rows)) if rows else "(no movements)"
