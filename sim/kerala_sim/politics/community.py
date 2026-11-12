"""Community-based parties (T-0111 step 2, A-PO-L1..L3): organisation growth toward a ceiling, and the dated refit of the Muslim League's intercept.

``Party.base_community`` names the community a party draws on. From 1956 its organisation, in each division where it already has some,
grows toward a ceiling at a rate that rises with the community's religion grievance there and the party's support among the community
(``grow_org``, called from ``PoliticalWorld._adapt_and_hazards``). ``seed`` sets the base communities and refits the intercepts once at 1956-01.
"""
from __future__ import annotations

import numpy as np
import yaml

from ..paths import SIM
from .params import COMMUNITIES, DIVS

PATH = SIM / "params" / "politics_org.yaml"
_CFG: dict | None = None


def cfg() -> dict:
    global _CFG
    if _CFG is None:
        _CFG = yaml.safe_load(PATH.read_text(encoding="utf-8")) or {}
    return _CFG


def share_of(pw, party_key: str, community: str, division: str) -> float:
    """Expected vote share of a party among one community's cells in one division (every active party standing), no errors."""
    sh, voters = pw.intention_cells()
    j = pw.keys().index(party_key)
    m = pw.E.div == DIVS.index(division)
    c = COMMUNITIES.index(community)
    v = voters[m][:, c]
    return float((v * sh[m][:, c][..., j]).sum() / v.sum())


def refit_alpha(pw, party_key: str, community: str, division: str, target: float, lo: float = -9.0, hi: float = 3.0, iters: int = 30) -> float:
    """The party's intercept `alpha` at which it takes ``target`` of the community's votes in the division (bisection on a copy)."""
    def at(a: float) -> float:
        w = pw.copy()
        w.party(party_key).alpha = a
        return share_of(w, party_key, community, division)
    for _ in range(iters):
        mid = (lo + hi) / 2
        if at(mid) < target:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 3)


def seed(pw, label: str) -> list[str]:
    """Once at `from_year`-01 (recorded in pw.applied_shocks): set the base communities and refit the intercepts of `refit`. Returns what was done."""
    c = cfg()
    if label < f"{c['from_year']}-01" or "A-PO-L1:seed" in pw.applied_shocks:
        return []
    pw.applied_shocks.append("A-PO-L1:seed")
    done = []
    for pk, comm in (c.get("base_community") or {}).items():
        if any(p.key == pk for p in pw.parties):
            pw.party(pk).base_community = comm
    for pk, r in (c.get("refit") or {}).items():
        if label >= r["from"] and any(p.key == pk for p in pw.parties):
            before = share_of(pw, pk, r["community"], r["division"])
            a0 = pw.party(pk).alpha
            a1 = refit_alpha(pw, pk, r["community"], r["division"], float(r["target"]))
            pw.party(pk).alpha = a1
            done.append(f"{pk} intercept refitted {a0:.3f} -> {a1:.3f} (share of {r['division']} {r['community']}s {before:.3f} -> {r['target']})")
    return done


def grow_org(pw, dt: float, sh=None, voters=None) -> None:
    """A-PO-L2: from `from_year`, parties with a base community grow their organisation toward the ceiling (see the module note)."""
    c = cfg()
    if int(pw.year) < int(c["from_year"]):
        return
    todo = [p for p in pw.parties if p.active and getattr(p, "base_community", None)]
    if not todo:
        return
    if sh is None:
        sh, voters = pw.intention_cells()
    ci = {k: i for i, k in enumerate(COMMUNITIES)}
    for p in todo:
        j = pw.keys().index(p.key)
        k = ci[p.base_community]
        for d_i, d in enumerate(DIVS):
            if p.org.get(d, 0.0) < float(c["min_org"]):
                continue
            m = pw.E.div == d_i
            if not m.any():
                continue
            v = voters[m][:, k]
            S = float((v * sh[m][:, k][..., j]).sum() / max(v.sum(), 1e-12))
            w = pw.E.W[m][:, k]
            G = float((pw.griev["religion"][m][:, k] * w).sum() / max(w.sum(), 1e-12))
            g = min(float(c["griev_cap"]), G / float(c["griev_ref"]))
            p.org[d] = float(min(1.0, p.org[d] + dt * float(c["rate"]) * g * S * (float(c["ceiling"]) - p.org[d])))
