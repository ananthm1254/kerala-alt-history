"""Party wings (T-0111 step 4, A-PO-W1..W4). A party may carry ``wings`` {name: {pos, share, label}}. From 1956 a party with wings has a
wing-tension term in its split hazard; a drawn split names the breakaway wing, which becomes a new party at the wing's position and share
(``PoliticalWorld.apply_shock`` party_split). Wings are seeded on existing parties once (``seed_wings``); the Canara party's come with its config."""
from __future__ import annotations

import numpy as np
import yaml

from ..paths import SIM
from .params import AXES

PATH = SIM / "params" / "politics_wings.yaml"
_CFG: dict | None = None


def cfg() -> dict:
    global _CFG
    if _CFG is None:
        _CFG = yaml.safe_load(PATH.read_text(encoding="utf-8")) or {}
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
