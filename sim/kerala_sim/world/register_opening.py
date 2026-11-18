"""D22 6.4 (G1): build the 1959 opening register from `params/finance/register_1959.yaml`, the approved 1938-47 firms run and the rules
in `params/finance/register.yaml`. Pure: no World, no draws.

Steps (A-FS-O1, A-FS-O2):
  1. The carried table: the firms run's 1947 capital by sector x owner (`sectors.json`, lakh 1913 Rs) x scale (price x real growth)
     -> sector x owner class in Rs lakh at 1959 prices.
  2. Houses: the 15 saved groups (`groups_top.json`) become owners (the five canon houses and the Kodial group by `group_map`, the rest
     `group:house-<id>`), each with one entity per sector it holds ("<house> companies in <sector>", kind `house_bin`) sized K x scale.
     They are carved out of the `kerala_private` bin of their sector, as econ/firms2.seed_1948 does.
  3. Named entities: each one's capital is carved out of its sector by owner class through the integrated shares U. A share held by
     a house comes out of that house's sector entity first (the named company was part of the house's capital), then out of the bin.
  4. Whatever cannot be carved (a named company larger than what its owner class had in that sector in the carried table, e.g. a
     post-1947 works) is a **conditioning offset**, logged by sector and class (D7): the opening's total is the carried total plus the
     offsets, and nothing is taken from another class to hide it.
Bins never go negative; entities + bins = carried table + offsets, exactly.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import yaml

from .. import paths
from .register import FIRMS_OWNER_MAP, OWNER_CLASSES, Register, analyse
from kerala_sim import yamlcache

OPENING_PATH = paths.SIM / "params" / "finance" / "register_1959.yaml"
RULES_PATH = paths.SIM / "params" / "finance" / "register.yaml"
FIRMS_RUN = paths.SIM / "runs" / "firms-1938-1947-s1938"


def load_yaml(p: Path) -> dict:
    return yamlcache.load(Path(p))


def carried_table(firms_dir: Path = FIRMS_RUN) -> dict:
    """The 1947 capital by sector x owner class, lakh 1913 Rs (unscaled)."""
    sec = json.loads((Path(firms_dir) / "sectors.json").read_text(encoding="utf-8"))
    out = {}
    for s, row in sec.items():
        out[s] = {c: 0.0 for c in OWNER_CLASSES}
        for k, v in row.items():
            out[s][FIRMS_OWNER_MAP[k]] += float(v)
    return out


def shares_1947(firms_dir: Path = FIRMS_RUN) -> dict:
    """Canon check: state, Kerala and European shares of 1947 modern capital, and the top five saved groups' share."""
    t = carried_table(firms_dir)
    total = sum(sum(r.values()) for r in t.values())
    by = {c: sum(r[c] for r in t.values()) / total for c in OWNER_CLASSES}
    groups = json.loads((Path(firms_dir) / "groups_top.json").read_text(encoding="utf-8"))
    top5 = sorted((g["K"] for g in groups), reverse=True)[:5]
    return {"total": total, "state": by["state"], "kerala": by["kerala_private"], "european": by["foreign_sterling"],
            "top5": sum(top5) / total, "top5_of_kerala": sum(top5) / (by["kerala_private"] * total)}


def build(opening_path: Path = OPENING_PATH, firms_dir: Path = FIRMS_RUN, scale: float | None = None) -> dict:
    spec = load_yaml(opening_path)
    label = spec["date"]
    if scale is None:
        scale = float(spec["scale"]["price_factor"]) * float(spec["scale"]["real_growth"])
    table = {s: {c: v * scale for c, v in row.items()} for s, row in carried_table(firms_dir).items()}
    reg = Register(meta={"date": label, "unit": spec["unit"], "scale": scale})
    for o in spec["owners"]:
        reg.add_owner(o)
    gmap = {g["firms_id"]: g for g in spec["group_map"]}
    groups = json.loads((Path(firms_dir) / "groups_top.json").read_text(encoding="utf-8"))
    bins = {s: dict(row) for s, row in table.items()}
    offsets: dict[str, dict[str, float]] = {}
    house_ent: dict[tuple[str, str], str] = {}

    def offset(s, c, v):
        offsets.setdefault(s, {}).setdefault(c, 0.0)
        offsets[s][c] += v

    for g in groups:
        m = gmap.get(g["id"])
        oid = m["id"] if m else f"group:house-{g['id']}"
        rec = {"id": oid, "name": m["name"] if m else f"House {g['id']} (name pending)", "class": "kerala_private",
               "community": g["community"], "home": g["home"], "founded": g["founded"], "firms_id": g["id"],
               "has_bank_1947": bool(g.get("bank"))}
        rec["source" if m else "assumption"] = m["source"] if m else "A-FS-O2"
        if not m:
            rec["name_pending"] = True
        reg.add_owner(rec)
        for s, k in g["sectors"].items():
            if k <= 0:
                continue
            eid = f"grp:{oid.split(':', 1)[1]}:{s}"
            reg.add_entity({"id": eid, "name": f"{rec['name']}: companies in {s}", "kind": "house_bin", "sector": s,
                            "capital": float(k) * scale, "start": f"{g['founded']}-01", "assumption": "A-FS-O2"})
            reg.add_link({"type": "holds", "src": oid, "dst": eid, "share": 1.0, "from": f"{g['founded']}-01",
                          "source": "runs/firms-1938-1947-s1938/groups_top.json"})
            house_ent[(oid, s)] = eid
            take = min(bins[s]["kerala_private"], float(k) * scale)
            bins[s]["kerala_private"] -= take
            if float(k) * scale - take > 1e-9:
                offset(s, "kerala_private", float(k) * scale - take)

    for e in spec["entities"]:
        reg.add_entity(e)
    for ln in spec["links"]:
        reg.add_link(ln)

    an = analyse(reg, label)
    owns, ents, U = an["owners"], an["entities"], an["U"]
    for k, eid in enumerate(ents):
        e = reg.entities[eid]
        if e["kind"] == "house_bin" or float(e.get("capital", 0.0)) <= 0:
            continue
        s, cap = e["sector"], float(e["capital"])
        held = 0.0
        for i, o in enumerate(owns):
            u = float(U[i, k])
            if u <= 0:
                continue
            held += u
            amt = u * cap
            c = reg.owners[o]["class"]
            he = house_ent.get((o, s))
            if he is not None:                                  # out of the house's own sector entity first
                t = min(reg.entities[he]["capital"], amt)
                reg.entities[he]["capital"] -= t
                amt -= t
            bc = "kerala_private" if c in ("public", "household") else c   # dispersed Kerala holders sit in the firms block's `kerala`
            t = min(bins[s][bc], amt)
            bins[s][bc] -= t
            amt -= t
            if amt > 1e-9:
                offset(s, c, amt)
        rest = cap * max(0.0, 1.0 - held)                     # a share held by nobody in the register: dispersed Kerala public
        if rest > 1e-9:
            t = min(bins[s]["kerala_private"], rest)
            bins[s]["kerala_private"] -= t
            if rest - t > 1e-9:
                offset(s, "public", rest - t)
    return {"register": reg, "bins": bins, "offsets": offsets, "carried": table, "scale": scale, "label": label}


def sector_totals(op: dict) -> dict:
    """Entities (operating capital) + bins by sector; must equal carried + offsets (A-FS-1 for capital)."""
    reg, out = op["register"], {s: sum(r.values()) for s, r in op["bins"].items()}
    for e in reg.entities.values():
        out[e["sector"]] = out.get(e["sector"], 0.0) + float(e.get("capital", 0.0))
    return out
