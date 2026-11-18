"""Party wings (T-0111 step 4, A-PO-W1..W4). A party may carry ``wings`` {name: {pos, share, label}}. From 1956 a party with wings has a
wing-tension term in its split hazard; a drawn split names the breakaway wing, which becomes a new party at the wing's position and share
(``PoliticalWorld.apply_shock`` party_split). Wings are seeded on existing parties once (``seed_wings``); the Canara party's come with its config."""
from __future__ import annotations

import numpy as np
import yaml

from ..paths import SIM
from .params import AXES
from kerala_sim import yamlcache

PATH = SIM / "params" / "politics_wings.yaml"
_CFG: dict | None = None


def cfg() -> dict:
    global _CFG
    if _CFG is None:
        _CFG = yamlcache.load(PATH) or {}
    return _CFG


def seed_wings(pw, label: str) -> list[str]:
    """Once (recorded in pw.applied_shocks), from `from_year`-01: give the parties in `seed` their wings. Returns the parties seeded."""
    c = cfg()
    if label < f"{c['from_year']}-01" or "A-PO-W2:seed" in pw.applied_shocks:
        return []
    pw.applied_shocks.append("A-PO-W2:seed")
    done = []
    keys = {p.key: p for p in pw.parties}
    for pk, ws in (c.get("seed") or {}).items():
        p = keys.get(pk)
        if p is None or p.pos is None or p.wings:
            continue
        out = {}
        for n, w in ws.items():
            pos = np.array(p.pos, float)
            if "between" in w:
                a, b = keys[w["between"][0]], keys[w["between"][1]]
                for ax in w["axes"]:
                    i = AXES.index(ax)
                    pos[i] = a.pos[i] + float(w["t"]) * (b.pos[i] - a.pos[i])
            for ax, v in (w.get("pos") or {}).items():
                pos[AXES.index(ax)] = float(v)
            out[n] = {"pos": pos, "share": float(w["share"]), "label": w.get("label", n)}
        tot = sum(w["share"] for w in out.values())
        if tot < 1.0:                                   # the party's own mainstream is the remainder
            out = {**{"mainstream": {"pos": np.array(p.pos, float), "share": 1.0 - tot, "label": "mainstream"}}, **out}
        p.wings = out
        done.append(pk)
    return done


def tension(pw, p) -> float:
    """A-PO-W4: the tension between a party's wings = the largest, over pairs of wings, of sqrt(sum over axes of salience x (position difference)^2);
    salience is the electorate's adult-weighted mean axis salience."""
    if not p.wings or len(p.wings) < 2:
        return 0.0
    W = pw.E.W
    sal = (pw.sal * W[..., None]).sum((0, 1, 2, 3)) / W.sum()
    ws = list(p.wings.values())
    best = 0.0
    for i in range(len(ws)):
        for j in range(i + 1, len(ws)):
            d = np.asarray(ws[i]["pos"], float) - np.asarray(ws[j]["pos"], float)
            best = max(best, float(np.sqrt((sal * d * d).sum())))
    return best


def bump(pw, p) -> float:
    """1.0 for `bump_months` after the party's last noted defeat or leader loss, else 0."""
    t = (getattr(pw, "wing_bump", None) or {}).get(p.key)
    return 1.0 if t is not None and 0.0 <= float(pw.year) - float(t) <= cfg()["bump_months"] / 12.0 else 0.0


def hazard(pw, p) -> float:
    """Yearly split hazard added by wing tension: wing_h0 x tension x (1 + bump_mult x bump)."""
    c = cfg()
    if int(pw.year) < int(c["from_year"]) or not p.wings:
        return 0.0
    return float(c["wing_h0"]) * tension(pw, p) * (1.0 + float(c["bump_mult"]) * bump(pw, p))


def breakaway(p) -> str | None:
    """The wing that breaks away in a split: the smallest by share, never the party's own mainstream when another wing exists."""
    if not p.wings:
        return None
    cand = {n: w for n, w in p.wings.items() if n != "mainstream"} or p.wings
    return min(cand, key=lambda n: cand[n]["share"])

def reshare(pw, spec: dict) -> dict:
    """A-PO-W6 (user 2026-11-15): a breakaway's support is local, not a uniform slice of its parent. In each seat the breakaway holds a fraction
    f_s of the two parties' combined identification, f_s = min(cap, k x w_s) with w_s = 1 in its base seats, `w_district` in the other seats of their
    districts and `w_else` elsewhere; k is solved so that the breakaway holds `target` of the combined identification over the electorate.
    The two parties' organisation is re-split the same way by division, and the breakaway's seat organisation follows f_s. Returns a summary."""
    new, par = spec["party"], spec["parent"]
    if new not in pw.PID or par not in pw.PID:
        return {}
    seats = pw.E.seats
    names = list(seats["name"])
    base = set(spec["base_seats"])
    dist = seats["district_2011"].astype(str).to_numpy()
    bdist = {dist[i] for i, n in enumerate(names) if n in base}
    w = np.array([1.0 if n in base else (float(spec.get("w_district", 0.35)) if dist[i] in bdist else float(spec.get("w_else", 0.08)))
                  for i, n in enumerate(names)])
    cap = float(spec.get("cap", 0.45))
    Wv = pw.E.W
    C = pw.PID[new] + pw.PID[par]
    cs = (C * Wv).sum(axis=(1, 2, 3))
    before = float((pw.PID[new] * Wv).sum() / max(cs.sum(), 1e-12))
    tgt = float(spec["target"])
    lo, hi = 0.0, 1.0 / max(w.min(), 1e-9)
    for _ in range(100):
        k = 0.5 * (lo + hi)
        if (np.minimum(cap, k * w) * cs).sum() / cs.sum() < tgt:
            lo = k
        else:
            hi = k
    f = np.minimum(cap, 0.5 * (lo + hi) * w)
    old_f = (pw.PID[new] * Wv).sum(axis=(1, 2, 3)) / np.maximum(cs, 1e-12)
    fb = f[:, None, None, None]
    pw.PID[new] = fb * C
    pw.PID[par] = (1.0 - fb) * C
    p_new, p_par = pw.party(new), pw.party(par)
    divs = seats["division"].astype(str).to_numpy()
    for d in list(p_new.org):
        m = divs == d
        if not m.any():
            continue
        fd = float((f[m] * cs[m]).sum() / max(cs[m].sum(), 1e-12))
        od = float((old_f[m] * cs[m]).sum() / max(cs[m].sum(), 1e-12))
        tot = p_new.org[d] + p_par.org[d]
        p_new.org[d] = p_new.org[d] * fd / max(od, 1e-9)
        p_par.org[d] = min(1.0, tot - p_new.org[d])
    pw.seat_org[new] = np.maximum(f / f.max(), float(spec.get("org_floor", 0.1)))     # local presence: full in the base seats, thin elsewhere
    after = float((pw.PID[new] * Wv).sum() / max(cs.sum(), 1e-12))
    vt = float(spec.get("target_vote", tgt))                     # the valence shift that puts its vote at `target_vote` of the two parties' vote
    def vshare():
        it = pw.intention()
        return it.get(new, 0.0) / max(it.get(new, 0.0) + it.get(par, 0.0), 1e-12)
    v0 = vshare()
    a0, lo, hi = float(p_new.alpha), -6.0, 2.0
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        p_new.alpha = a0 + mid
        if vshare() < vt:
            lo = mid
        else:
            hi = mid
    p_new.alpha = a0 + 0.5 * (lo + hi)
    v1 = vshare()
    return {"party": new, "before": round(before, 4), "after": round(after, 4), "vote_before": round(v0, 4), "vote_after": round(v1, 4),
            "alpha_shift": round(float(p_new.alpha - a0), 4), "base_max": round(float(f.max()), 4),
            "district": round(float(f[np.isin(dist, list(bdist)) & ~np.isin(names, list(base))].mean()), 4) if bdist else None,
            "else": round(float(f[~np.isin(dist, list(bdist))].mean()), 4)}
