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
