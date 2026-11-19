"""C1 household consumption v2 (D31): how much the cells spend (permanent income, habit, expected inflation, the real rate, remittances),
durables in lumps, and the QUAIDS split over 25 groups. Pure functions on flattened cell arrays; `households` calls `C1.step` and keeps the
state. Parameters: params/households_v2.yaml (levers households_v2.*). Assumptions A-C1-1..9 (ENGINES.md)."""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from . import quaids

PARAMS = Path(__file__).resolve().parents[3] / "params"


def config() -> dict:
    import yaml
    return yaml.safe_load((PARAMS / "households_v2.yaml").read_text(encoding="utf-8"))


def on_from(v, label: str) -> bool:
    """A switch date: 'YYYY-MM' (from that month) or a year (9999 = never)."""
    v = str(v)
    return label >= v if "-" in v else int(label[:4]) >= int(float(v))


def par(world, label: str) -> dict:
    """params/households_v2.yaml overridden by dated levers households_v2.* (policy/params/households_v2.yaml)."""
    from ... import paths, yamlcache
    from ..levers import overlay
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(yamlcache.load(paths.SIM / "params" / "households_v2.yaml") or {}, getattr(eng, "tree", None), "households_v2", label)
    return p


def group_map(path: Path | None = None) -> dict:
    """{group: {good: share}} from params/hh_groups.csv (each good's household purchases spread over groups; rows of one good sum to 1)."""
    out: dict = {}
    for r in csv.DictReader(open(path or PARAMS / "hh_groups.csv", encoding="utf-8")):
        out.setdefault(r["group"], {})[r["good"]] = float(r["share"])
    return out


def system(cfg: dict, communities: list[str]) -> dict:
    """The calibrated QUAIDS: one parameter set, and alpha by community with the diet shifters (rice takes the balance)."""
    g = cfg["groups"]
    names = list(g)
    w0 = np.array([float(v["base_rs"]) for v in g.values()])
    w0 = w0 / w0.sum()
    lam = np.array([float((cfg.get("lam") or {}).get(n, 0.0)) for n in names])
    par = quaids.calibrate(w0, [float(v["e"]) for v in g.values()], [float(v["own"]) for v in g.values()], float(cfg["x0_rs_head"]),
                           lam if lam.any() else None)
    alpha_c = np.tile(par["alpha"], (len(communities), 1))
    for ci, c in enumerate(communities):
        for n, d in ((cfg.get("community_shift") or {}).get(c) or {}).items():
            alpha_c[ci, names.index(n)] += float(d)
        alpha_c[ci, names.index("rice")] -= alpha_c[ci].sum() - 1.0
    return {"names": names, "par": par, "alpha_c": alpha_c, "les": [g[n]["les"] for n in names]}


def group_prices(names: list[str], gmap: dict, goods: dict | None, ref: dict) -> np.ndarray:
    """Group price relatives from production's December good prices (prod.goods), each against the first value seen (kept in `ref`);
    a group with no priced good is 1. Weights: equal across a group's goods (no household purchase weights by good yet, NEEDS-DATA)."""
    out = np.ones(len(names))
    if not goods:
        return out
    for i, n in enumerate(names):
        rel = []
        for good, sh in (gmap.get(n) or {}).items():
            pr = (goods.get(good) or {}).get("price")
            if pr is None or float(pr) <= 0:
                continue
            ref.setdefault(good, float(pr))
            rel.append(float(pr) / ref[good])
        if rel:
            out[i] = float(np.mean(rel))
    return out


def _monthly(annual: float) -> float:
    return 1.0 - (1.0 - float(annual)) ** (1.0 / 12.0)


def durables_target(cfg: dict, x_head: np.ndarray) -> np.ndarray:
    """(n, J) ownership target: omax x logistic((ln x - ln x50) / spread), x50 set so the target at the base point is own_at_x0."""
    x0 = float(cfg["x0_rs_head"])
    cols = []
    for d in cfg["durables"].values():
        om, o0, s = float(d["omax"]), float(d["own_at_x0"]), float(d["spread"])
        lx50 = np.log(x0) - s * np.log((o0 / om) / (1.0 - o0 / om))
        cols.append(om / (1.0 + np.exp(-(np.log(np.maximum(x_head, 1e-9)) - lx50) / s)))
    return np.stack(cols, axis=-1)


class C1:
    """The v2 state of the cells: permanent income and remittances per head (real), last month's real spending per head, the expected
    inflation, the opening references, the spending ratio per cell, and durables ownership by cell."""

    def __init__(self, cfg: dict | None = None, communities: list[str] | None = None) -> None:
        self.cfg = cfg or config()
        self.communities = communities or ["savarna", "avarna", "dalit", "christian", "muslim"]
        self.sys = system(self.cfg, self.communities)
        self.gmap = group_map()
        self.st: dict | None = None

    # ---- persistence (plain lists)
    def to_plain(self) -> dict | None:
        if self.st is None:
            return None
        return {k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in self.st.items()}

    def from_plain(self, d: dict | None) -> None:
        if not d:
            self.st = None
            return
        arr = ("yp", "rp", "c_prev", "ratio", "own", "sum_y", "sum_r", "sum_c")
        self.st = {k: (np.asarray(v, float) if (k in arr and v is not None) else v) for k, v in d.items()}

    def set_cfg(self, cfg: dict) -> None:
        """Take this month's parameters (levers); recalibrate the demand system only when its inputs changed."""
        key = repr((cfg.get("groups"), cfg.get("lam"), cfg.get("community_shift"), cfg.get("x0_rs_head")))
        if key != getattr(self, "_sys_key", None):
            self.sys = system(cfg, self.communities)
            self._sys_key = key
        self.cfg = cfg

    # ---- the month
    def step(self, *, label: str, income: np.ndarray, remit: np.ndarray, persons: np.ndarray, cons_v1: np.ndarray, protected: np.ndarray,
             idx: float, bank_rate: float, comm_idx: np.ndarray, goods: dict | None, deposits: np.ndarray | None = None,
             credit_index: float = 1.0, les_rel: dict | None = None) -> dict:
        """All money arrays are Rs lakh a month by flattened cell; persons by cell. Returns the v2 spending by cell (Rs lakh), the group
        spending (n, G) Rs lakh, durables purchases and ownership, and the month's summary."""
        cfg = self.cfg
        P = np.maximum(persons, 1e-9)
        y = income * 1e5 / P / max(idx, 1e-12)                      # real Rs per head
        r_h = remit * 1e5 / P / max(idx, 1e-12)
        c1 = cons_v1 * 1e5 / P / max(idx, 1e-12)
        rs = float(cfg["remit_save"])
        if self.st is None:                                           # the opening: a calibration window of `calibrate_months` (A-C1-10)
            self.st = {"label0": label, "n": 0, "sum_y": np.zeros_like(y), "sum_r": np.zeros_like(y), "sum_c": np.zeros_like(y),
                       "yp": y.copy(), "rp": r_h.copy(), "c_prev": c1.copy(), "ratio": None, "pi_e": 0.0, "pi_e0": 0.0,
                       "r0": float(bank_rate), "idx0": float(idx), "idx_hist": [float(idx)], "own": None, "gref": {}}
        st = self.st
        hist = (list(st["idx_hist"]) + [float(idx)])[-13:] if st["label0"] != label else list(st["idx_hist"])
        if len(hist) == 13:
            pi_obs = float(np.log(hist[-1] / hist[0]))
        elif len(hist) >= 2:
            pi_obs = float(np.log(hist[-1] / hist[0]) * 12.0 / (len(hist) - 1))
        else:
            pi_obs = st["pi_e"]
        if st["label0"] != label:
            st["pi_e"] = st["pi_e"] + _monthly(cfg["infl_speed"]) * (pi_obs - st["pi_e"])
        st["idx_hist"] = hist
        calibrating = st["ratio"] is None
        if calibrating:                                               # v2 spends what the LES spends while it learns the year's ratio
            st["n"] += 1
            st["sum_y"] = st["sum_y"] + y
            st["sum_r"] = st["sum_r"] + r_h
            st["sum_c"] = st["sum_c"] + c1
            if st["n"] >= int(cfg.get("calibrate_months", 12)):
                n = float(st["n"])
                st["yp"], st["rp"] = st["sum_y"] / n, st["sum_r"] / n
                st["ratio"] = (st["sum_c"] / n) / np.maximum(st["yp"] - rs * st["rp"], 1e-9)
                st["pi_e0"], st["r0"] = float(st["pi_e"]), float(bank_rate)
                st["label_cal"] = label
                for k in ("sum_y", "sum_r", "sum_c"):
                    st[k] = None
            st["c_prev"] = c1.copy()
        real_rate = float(bank_rate) - st["pi_e"]
        if calibrating:
            cons = np.asarray(cons_v1, float).copy()
        else:
            wm = _monthly(cfg["perm_weight"])
            st["yp"] = st["yp"] + wm * (y - st["yp"])
            st["rp"] = st["rp"] + wm * (r_h - st["rp"])
            shift = ((1.0 + float(cfg["infl_sens"]) * (st["pi_e"] - st["pi_e0"]))           # rates as fractions: 0.01 = 1 point -> 0.1% at 0.1
                     * (1.0 - float(cfg["rate_sens"]) * (real_rate - (st["r0"] - st["pi_e0"]))))
            target = st["ratio"] * np.maximum(st["yp"] - rs * st["rp"], 0.0) * shift
            h = float(cfg["habit"])
            c_real = h * st["c_prev"] + (1.0 - h) * target
            cons = c_real * idx * P / 1e5
            cap = income + np.maximum(deposits if deposits is not None else 0.0, 0.0)
            cons = np.minimum(cons, np.maximum(cap, cons_v1))        # no more than income and money held (or the LES's own spending)
            cons = np.maximum(cons, protected)                        # the floor (A-HH-7)
        st["c_prev"] = cons * 1e5 / P / max(idx, 1e-12)

        # ---- durables (A-C1-4)
        names = self.sys["names"]
        gp = group_prices(names, self.gmap, goods, st["gref"])
        for i, l in enumerate(self.sys["les"]):                       # the households' own LES price relatives (rice's open-market premium)
            if les_rel and l in les_rel:
                r0 = st.setdefault("les0", {}).setdefault(l, float(les_rel[l]))
                gp[i] *= float(les_rel[l]) / max(r0, 1e-12)
        x_head = cons * 1e5 / P                                       # nominal Rs per head
        tgt = durables_target(cfg, st["c_prev"] * st["idx0"])                  # real spending per head at the opening month's prices
        if st["own"] is None:
            st["own"] = tgt.copy()
        dcfg = list(cfg["durables"].values())
        scrap = np.array([_monthly(d["scrap"]) for d in dcfg])
        unit = np.array([float(d["unit_rs"]) for d in dcfg])
        adj = float(cfg["durables_adjust"]) * max(0.0, 1.0 + float(cfg["credit_sens"]) * (float(credit_index) - 1.0))
        buy = adj * np.maximum(tgt - st["own"], 0.0) + scrap * st["own"]          # share of households buying this month
        hh = P / float(cfg["hh_size"])
        p_dur = gp[names.index("durables")] * idx
        lump = (buy * unit[None, :]).sum(axis=1) * hh * p_dur / 1e5               # Rs lakh by cell
        cap_l = float(cfg["durables_max_share"]) * cons
        scale = np.where(lump > cap_l, cap_l / np.maximum(lump, 1e-300), 1.0)
        buy = buy * scale[:, None]
        lump = lump * scale
        st["own"] = np.clip(st["own"] + buy - scrap * st["own"], 0.0, 1.0)

        # ---- the QUAIDS split of the rest (A-C1-1, A-C1-8)
        par = self.sys["par"]
        lnp = np.log(np.maximum(gp, 1e-12)) + np.log(max(idx, 1e-12) / st["idx0"])
        rest = np.maximum(cons - lump, 0.0)
        x_rest = rest * 1e5 / P
        w = np.empty((len(cons), len(names)))
        for ci in range(len(self.communities)):
            m = comm_idx == ci
            if m.any():
                w[m] = quaids.shares({**par, "alpha": self.sys["alpha_c"][ci]}, lnp, x_rest[m])   # nominal x; a(p) carries prices since the opening
        spend = w * rest[:, None]
        spend[:, names.index("durables")] += lump
        food = [i for i, n in enumerate(names) if self.sys["les"][i] in ("rice", "other_food")]
        Ptot = P.sum()
        out = {"cons": cons, "spend": spend, "income": income, "persons_cells": P, "lump": lump, "own": st["own"].copy(), "x_head": x_head,
               "summary": {"label": label, "cons_lakh": float(cons.sum()), "cons_v1_lakh": float(cons_v1.sum()),
                           "saving_rate": float(1.0 - cons.sum() / max(income.sum(), 1e-12)),
                           "saving_rate_v1": float(1.0 - cons_v1.sum() / max(income.sum(), 1e-12)),
                           "food_share": float(spend[:, food].sum() / max(spend.sum(), 1e-12)),
                           "calibrating": bool(calibrating), "pi_e": round(float(st["pi_e"]), 5), "real_rate": round(real_rate, 5),
                           "group_lakh": {n: round(float(spend[:, i].sum()), 4) for i, n in enumerate(names)},
                           "group_price": {n: round(float(gp[i]), 5) for i, n in enumerate(names)},
                           "durables_lakh": round(float(lump.sum()), 4),
                           "owners_per_100hh": {k: round(float(100 * (st["own"][:, j] * hh).sum() / max(hh.sum(), 1e-12)), 3)
                                                for j, k in enumerate(cfg["durables"])},
                           "persons": float(Ptot)}}
        return out

    def to_les(self, spend: np.ndarray, les_goods: list[str]) -> np.ndarray:
        """(n, 6) the group spending added up into the old LES goods (the collapse and the D23 L4 route)."""
        out = np.zeros((spend.shape[0], len(les_goods)))
        for i, l in enumerate(self.sys["les"]):
            out[:, les_goods.index(l)] += spend[:, i]
        return out
