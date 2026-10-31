"""Real-mode backtest harness for G-BT1 (Kerala 1957-75) and G-BT2 (Ceylon 1948-77), D5 section 10 (T-0068b item 3).

The government agent is run month by month through a real country's governments, with a catalogue of the real acts plus the decoys, and no
knowledge of the real dates: every transplant and analogue entry is open from the start (as in the live sim, where they open from 1952-01 and
are gated only by `requires`), mirrors open on their India dates, decoys on their own dates. Each month the agent's executive pass (2 adoptions,
no acts) and, in the agenda months, its legislative pass (3 acts) draw from U with the ruling family's weights and the real conditions of
`gbt_fixtures.yaml`. A fixture row is a HIT when the agent chose that entry within +-36 months of the real date while a ministry of the real
ruling family was in office. Score = mean share of rows hit over seeds. The baseline is the same run with uniform random picks (same slots, no
score filter). Terms of U are cached per (family, conditions), so a calibration can re-weight them cheaply (`agent.combine`).
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

from kerala_sim.world.catalogue import Catalogue
from kerala_sim.world.engines.community import config as ccfg
from kerala_sim.world.kits import agent as ag

FIX = Path(__file__).with_name("gbt_fixtures.yaml")
AXES = ag.AXES


def _m(label: str) -> int:
    return int(label[:4]) * 12 + int(label[5:]) - 1


def labels(a: str, b: str):
    for k in range(_m(a), _m(b) + 1):
        yield f"{k // 12}-{k % 12 + 1:02d}"


@lru_cache(maxsize=1)
def fixture_all() -> dict:
    return yaml.safe_load(FIX.read_text(encoding="utf-8"))


def fixture(name: str) -> dict:
    d = fixture_all()
    return {**d[name], "window_months": d["window_months"], "positions": d["positions"], "room": d["room"]}


def family_at(fx: dict, label: str):
    for g in fx["governments"]:
        if g["from"] <= label <= g["to"]:
            return g["family"] if g["family"] != "pr" else None
    return None


def cond_at(fx: dict, label: str) -> dict:
    out: dict = {}
    for c in fx["conditions"]:
        if c["from"] <= label <= c["to"]:
            out.update({k: v for k, v in c.items() if k not in ("from", "to", "note")})
    return out


KEEP = ("food_stock_months", "unrest", "reserve_cover_months", "disaster_damage", "bank_failed_recently")      # channels that the fixture conditions supply
_ATOM = re.compile(r"([A-Za-z_][A-Za-z_0-9.]*)\s*(<=|>=|==|!=|<|>)\s*(\d+(?:\.\d+)?)")


def open_when(text: str) -> str:
    """T-0076 item 1: the backtest tests the choice given that the problem is present, not the problem's emergence (the live sim supplies that). Every
    comparison on a channel the fixture does not supply is taken as true; param premises and the fixture's channels are kept."""
    def sub(m):
        return m.group(0) if m.group(1).startswith("param.") or m.group(1) in KEEP else "1 == 1"
    return _ATOM.sub(sub, text)


def test_catalogue(cat: Catalogue, origins: tuple) -> Catalogue:
    """A copy whose transplant entries are open from the start (the real dates stay in `real`; analogues and mirrors keep the date the policy exists elsewhere), keeping only `origins` and decoys."""
    ents = []
    for e in cat.entries:
        if e.get("origin") == "family" or e.get("canon"):
            continue
        if not (e.get("origin") in origins or e.get("decoy")):
            continue
        e2 = dict(e)
        if (e.get("available") or {}).get("when"):
            e2["available"] = dict(e["available"], when=open_when(e["available"]["when"]))
        if e.get("origin") == "transplant" and not e.get("decoy"):
            e2["available"] = dict(e2.get("available") or {}, **{"from": "0000-01"})
        ents.append(e2)
    canon = [e for e in cat.entries if e.get("canon")]
    return Catalogue(canon + ents)


class Harness:
    def __init__(self, name: str, origins: tuple, cat: Catalogue | None = None, cfg: dict | None = None, pol: dict | None = None):
        self.name, self.fx = name, fixture(name)
        self.base = cat or Catalogue.load()
        self.cat = test_catalogue(self.base, origins)
        self.cfg = cfg or ag.load_config()
        self.pol = pol if pol is not None else ag.load_politics_policies()
        self.orgs = ccfg()["orgs"]
        self.terms: dict = {}
        self.rows = self.fx["rows"]
        self.in_force0 = self.base.in_force(self.fx["start"])
        self._avail: dict = {}

    # ---- the context and the cached terms
    def ctx(self, family: str, cond: dict, label: str) -> dict:
        fx = self.fx
        room = float(fx["room"]["lakh"]) * (1.0 + float(fx["room"]["growth"])) ** max(0, (int(label[:4]) - int(fx["room"]["year"])))
        return {"s0": dict.fromkeys(AXES, 0.0), "coalition": [{"pos": fx["positions"][family], "seat_share": 1.0}], "partners": {},
                "fiscal_room_lakh": room, "food_stock_months": cond.get("food_stock_months"), "unrest": cond.get("unrest"),
                "reserve_cover_months": cond.get("reserve_cover_months"), "movements": {}, "relations": {}, "bias": {},
                "allied_orgs": [o for o, v in self.orgs.items() if v["ally"].lower() == family], "minister_trait": {}, "identity": {}}

    def term(self, family: str, cond: dict, label: str, i: str) -> dict:
        key = (family, tuple(sorted(cond.items())), int(label[:4]), i)
        t = self.terms.get(key)
        if t is None:
            _, t = ag.utility(self.cat.get(i), self.ctx(family, cond, label), ag.weights_for(family, self.cfg), self.cfg, self.pol)
            self.terms[key] = t
        return t

    def available(self, label: str, in_force: frozenset, cond: dict, kinds: str) -> list:
        key = (label, in_force, bool(cond.get("bank_failed")), tuple(sorted((k, v) for k, v in cond.items() if k in KEEP)), kinds)
        v = self._avail.get(key)
        if v is None:
            wctx = {"disaster_damage": 0.0, "bank_failed_recently": int(bool(cond.get("bank_failed"))), **(self.fx.get("premises") or {}),
                    **{k: float(cond[k]) for k in ("food_stock_months", "unrest", "reserve_cover_months") if k in cond}}
            ids = self.cat.available(label, set(in_force), wctx, include_decoys=True)
            v = [i for i in ids if (self.cat.get(i).get("kind") == "act") == (kinds == "act")]
            self._avail[key] = v
        return v

    # ---- one run
    def simulate(self, seed: int, mode: str = "agent", cfg: dict | None = None) -> list:
        cfg = cfg or self.cfg
        rng = np.random.default_rng(seed)
        fx = self.fx
        in_force = set(self.in_force0)
        out = []
        T, top_n = float(cfg["choice"]["temperature"]), int(cfg["choice"]["top_n"])
        cap = cfg["capacity"]
        for label in labels(fx["start"], fx["end"]):
            fam = family_at(fx, label)
            if fam is None:
                continue
            cond = cond_at(fx, label)
            w = ag.weights_for(fam, cfg)
            passes = [("executive", int(cap["executive_per_month"]), "exec")]
            if int(label[5:]) in cfg["passes"]["legislative_months"]:
                passes.append(("legislative", int(cap["bills_per_session"]), "act"))
            for pname, k, kinds in passes:
                ids = self.available(label, frozenset(in_force), cond, kinds)
                if not ids:
                    continue
                if mode == "random":
                    pick_ids = list(rng.permutation(len(ids))[:k])
                    picks = [ids[j] for j in pick_ids]
                else:
                    scored = [(i, ag.combine(self.term(fam, cond, label, i), w, cfg)) for i in ids]
                    picks = [p["id"] for p in ag.choose(scored, k, T, top_n, rng) if p["score"] > 0]
                for i in picks:
                    in_force.add(i)
                    out.append({"id": i, "label": label, "family": fam, "pass": pname})
        return out

    def score(self, n_seeds: int = 30, mode: str = "agent", cfg: dict | None = None) -> dict:
        win = int(self.fx["window_months"])
        per_row = {r["id"]: 0 for r in self.rows}
        per_seed, counts, decoys = [], [], []
        by_year = {"executive": [], "legislative": []}
        for s in range(n_seeds):
            ch = self.simulate(s, mode, cfg)
            hit = 0
            for r in self.rows:
                ok = any(c["id"] == r["id"] and abs(_m(c["label"]) - _m(r["date"])) <= win and (r["family"] == "pr" or c["family"] == r["family"]) for c in ch)
                per_row[r["id"]] += ok
                hit += ok
            per_seed.append(hit / len(self.rows))
            yrs = max(1, (_m(self.fx["end"]) - _m(self.fx["start"]) + 1) / 12)
            by_year["executive"].append(sum(c["pass"] == "executive" for c in ch) / yrs)
            by_year["legislative"].append(sum(c["pass"] == "legislative" for c in ch) / yrs)
            counts.append(len(ch))
            decoys.append(sum(bool(self.cat.get(c["id"]).get("decoy")) for c in ch))
        return {"score": float(np.mean(per_seed)), "sd": float(np.std(per_seed)), "rows": {k: round(v / n_seeds, 3) for k, v in per_row.items()},
                "choices_per_run": float(np.mean(counts)), "decoys_chosen_per_run": float(np.mean(decoys)),
                "executive_per_year": float(np.mean(by_year["executive"])), "bills_per_year": float(np.mean(by_year["legislative"]))}
