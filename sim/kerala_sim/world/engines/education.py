"""D24 education engine in the World (sim/design/D24-education-research.md). Phase `social`, every month, after demography and
society. Off to 1958, shadow from 1959-01 (params/world_modes.yaml): nothing reads it.

E0 (T-0142 P4):
  * the first month it runs, it builds the attainment stock on demography's grid (kerala_sim/education/stock.py) from society's
    rows for the year (A-ED-1..6, A-ED-10): literacy by division x sex exactly as society's, by cohort with the real 1901-61
    gradient, split over nine levels;
  * every month it ages the stock like the cohort kit and rescales it to demography.N (A-ED-8, A-ED-9), so sums tie exactly;
  * it publishes education.stock (literacy, levels, mean years) every month and education.register (institutions) in January.
Parameters: params/education.yaml, overridden by dated levers `education.*` (policy/params/education.yaml).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ... import paths, yamlcache
from ...education import schools, stock
from .. import crosswalk
from ..contract import BaseEngine, Result, Tick
from ..errors import ShadowLeak
from ..levers import overlay

FILE = paths.SIM / "params" / "education.yaml"


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "education", label)
    return p


def live(world, name: str, label: str) -> bool:
    """E3: the link `name` (params/education.yaml links) acts at `label`."""
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, path: str, label: str, name: str):
    """A-ED-16..18 (as A-LK-0): the lagged value of an education channel for a reader whose link `name` is live, else None."""
    if not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path.lstrip("~"))


def edu6(C: np.ndarray) -> np.ndarray:
    """demography.edu's layout (80, 21, 2, 5, 6) from the stock: 5-year age groups (100+ last), grades none, literate without
    schooling, primary (primary and upper primary), secondary, higher secondary (with technical), degree (with postgraduate)."""
    G = np.array([0, 1, 2, 2, 3, 4, 4, 5, 5])
    X = C.sum(axis=1)                                        # (80, 101, 2, 5, 9)
    Y = np.zeros(X.shape[:-1] + (6,))
    for lv, g in enumerate(G):
        Y[..., g] += X[..., lv]
    Z = np.zeros((X.shape[0], 21) + X.shape[2:4] + (6,))
    for g in range(20):
        Z[:, g] = Y[:, 5 * g:5 * g + 5].sum(axis=1)
    Z[:, 20] = Y[:, 100]
    t = Z.sum(axis=-1, keepdims=True)
    out = np.where(t > 0, Z / np.where(t > 0, t, 1.0), 0.0)
    out[..., 0] = np.where(t[..., 0] > 0, out[..., 0], 1.0)
    return out


def register(p: dict) -> list[dict]:
    f = (p.get("register") or {}).get("file")
    if not f:
        return []
    path = paths.SIM / f if not str(f).startswith("params/") else paths.SIM / f
    return list(yamlcache.load(path) or []) if path.exists() else []


class Education(BaseEngine):
    key = "education"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("demography", "society")
    reads = ("demography.N", "society.rows", "payroll.year")
    writes = ("education.stock", "education.register", "education.year", "education.edu6")

    def __init__(self) -> None:
        self.C: np.ndarray | None = None
        self.opened: str | None = None
        self.ks: dict = {}
        self.base: dict = {}             # E1-E2 opening: enrolment by stage, teachers, seat units, colleges (A-ED-13)
        self.added: list[dict] = []      # E2: institutions added by the applications rule (A-ED-15)
        self.year_log: dict = {}
        self.lit_mult: np.ndarray | None = None  # the school year's literacy odds (A-ED-11c), set each June

    # ---- E1-E2
    def _teachers(self, world, p) -> float | None:
        py = self._get(world, "payroll.year") or {}
        cad = py.get("cadres") or {}
        vals = [float((cad.get(c) or {}).get("filled", 0.0)) for c in p["places"]["teacher_cadres"]]
        return sum(vals) if any(vals) else None

    def _seat_units(self, rows: list[dict], p, year: int) -> dict:
        out = {}
        for kind, units in p["places"]["seat_units"].items():
            out[kind] = sum(float(units.get(r.get("kind"), 0.0)) for r in rows
                            if r.get("status") == "open" and (r.get("opened") is None or int(r["opened"]) <= year))
        return out

    def _open_base(self, world, p, year: int, sd) -> None:
        """The opening year; the places base (enrolment the base continuation brings, teachers, seats) is set at the first June
        (A-ED-13), after the first year's flows, so every places ratio starts at 1."""
        self.base = {"year0": year}

    def _places_base(self, world, p, year: int, Eb: dict) -> None:
        rows = register(p)
        self.base.update({"enrol": Eb, "teachers": self._teachers(world, p) or 72000.0, "seats": self._seat_units(rows, p, year),
                          "colleges": sum(1 for r in rows if r.get("kind") == "arts_college" and r.get("status") == "open"),
                          "places_year": year})

    def _places(self, kind: str, Eb: dict, p, have: float) -> float:
        st = [n for n, v in p["stages"].items() if v.get("places") == kind and v.get("span")]
        d, d0 = sum(Eb[n] for n in st), sum(self.base["enrol"][n] for n in st)
        h0 = self.base["teachers"] if kind == "schools" else self.base["seats"].get(kind, 0.0)
        if d <= 0 or d0 <= 0 or h0 <= 0:
            return 1.0
        return (have / h0) / (d / d0)

    def _june(self, world, tick: Tick, p, sd) -> dict:
        y = tick.year
        op, stages, y0 = p["opening"], p["stages"], int(self.base["year0"])
        K = schools.k_array(self.ks, sd)
        pol = p["policy"]
        pmult = {name: np.broadcast_to(float(pol["stage_odds"].get(name, 1.0)) * schools.community_mult(name, pol)[None, None, :],
                                       (len(sd), 2, 5)) for name in stages}
        # demand: the pupils this year's policy would bring with no rationing (a trial June step on a copy, A-ED-13)
        Eb = schools.enrolment(schools.june(self.C, y, K, op, y0, stages, pmult)[0], y, K, op, y0, stages, pmult)
        if "enrol" not in self.base:
            self._places_base(world, p, y, Eb)
        rows = register(p) + self.added
        seats = self._seat_units(rows, p, y)
        ratio = {"schools": self._places("schools", Eb, p, self._teachers(world, p) or self.base["teachers"]),
                 "colleges": self._places("colleges", Eb, p, seats.get("colleges", 0.0)),
                 "technical": self._places("technical", Eb, p, seats.get("technical", 0.0))}
        eta = float(p["places"]["eta"])
        mult = {name: pmult[name] * min(1.0, ratio.get(st.get("places"), 1.0)) ** eta for name, st in stages.items()}
        self.C, out = schools.june(self.C, y, K, op, y0, stages, mult)
        self.lit_mult = np.asarray(mult["literate"], float)
        E = schools.enrolment(self.C, y, K, op, y0, stages, mult)
        new = self._applications(p, y, ratio, Eb, sd)
        T = self._teachers(world, p) or self.base["teachers"]
        sch = sum(E[n] for n, v in stages.items() if v.get("places") == "schools" and v.get("span"))
        DIV = ("travancore", "cochin", "malabar", "canara", "islands")
        out_div = {DIV[d]: {lv: float(out[sd == d][..., i].sum()) / 1e3 for i, lv in enumerate(p["levels"]) if i > 0}
                   for d in range(5) if (sd == d).any()}
        rec = {"year": y, "enrol_k": {k: v / 1e3 for k, v in E.items()}, "enrol_base_k": {k: v / 1e3 for k, v in Eb.items()},
               "places_ratio": ratio, "pupils_per_teacher": sch / max(T, 1.0), "teachers": T,
               "outturn_k": {lv: float(out[..., i].sum()) / 1e3 for i, lv in enumerate(p["levels"]) if i > 0},
               "outturn_k_div": out_div,
               "graduates_k_div_set_comm": [(out[sd == d][..., 7:9].sum(axis=(0, 2, 4)) / 1e3).round(4).tolist() for d in range(5)],   # A-ED-21
               "outturn_women_share": {lv: float(out[..., 0, :, i].sum() / max(out[..., i].sum(), 1e-9))
                                       for i, lv in enumerate(p["levels"]) if i > 0},
               "new_institutions": new}
        self.year_log[str(y)] = rec
        return rec

    def _applications(self, p, y: int, ratio: dict, Eb: dict, sd) -> list[dict]:
        """A-ED-15 (E2): new arts colleges when college places fall short; placed where the degree-age pool per seat is largest."""
        ap = p["applications"]
        if ratio["colleges"] >= float(ap["threshold"]):
            return []
        n = int(np.ceil((1.0 - ratio["colleges"]) * max(self.base.get("colleges", 1), 1)) * float(ap["sanction"]))
        if n <= 0:
            return []
        DIV = ("travancore", "cochin", "malabar", "canara")
        N = self.C.sum(axis=-1)
        pool = {d: float(self.C[sd == i][:, :, 17:21][..., [5, 7, 8]].sum()) for i, d in enumerate(DIV)}
        rows = register(p) + self.added
        seats = {d: 1.0 + sum(1 for r in rows if r.get("division") == d and r.get("kind") == "arts_college") for d in DIV}
        MAN = {"christian": "aided (church)", "savarna": "aided (community society)", "muslim": "aided (Muslim educational body)",
               "avarna": "aided (community society)", "bonded": "government"}
        out = []
        for j in range(n):
            d = max(DIV, key=lambda k: pool[k] / seats[k])
            i = DIV.index(d)
            comm = int(np.argmax(N[sd == i][:, :, 15:19].sum(axis=(0, 1, 2, 3))))
            row = {"name": f"new arts college ({d}, {y}, {j + 1})", "kind": "arts_college", "place": "", "division": d,
                   "management": MAN[schools.COMMS[comm]], "opened": y + 1, "status": "open", "source": "S: education applications rule (A-ED-15)"}
            self.added.append(row)
            out.append(row)
            seats[d] += 1.0
        return out

    def _get(self, world, path):
        try:
            return world.get(path, self.key)
        except (KeyError, ShadowLeak):
            return None

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        N = self._get(world, "demography.N")
        if N is None:
            return Result()
        N = np.asarray(N, float)
        sd = crosswalk.slot_division(tick.year)
        assumptions = []
        if self.C is None:
            rows = self._get(world, "society.rows") or []
            rows = [r for r in rows if int(r.get("year", tick.year)) == max(int(x.get("year", 0)) for x in rows)] if rows else []
            if not rows:
                return Result()
            self.C, self.ks = stock.opening(N, sd, rows, p["opening"], tick.year, len(p["levels"]))
            self.opened = tick.label
            self._open_base(world, p, tick.year, sd)
            self.lit_mult = np.ones((len(sd), 2, 5))
            assumptions += ["A-ED-1", "A-ED-2", "A-ED-3", "A-ED-5", "A-ED-6", "A-ED-10"]
        else:
            self.C = stock.rescale(stock.age_month(self.C), N, sd)
            assumptions += ["A-ED-8", "A-ED-9"]
            if self.lit_mult is not None and tick.month != 6:          # A-ED-11c: literacy accrues through the school year
                self.C, _ = schools.june(self.C, tick.year, schools.k_array(self.ks, sd), p["opening"], int(self.base["year0"]),
                                         p["stages"], {"literate": self.lit_mult}, only=("literate",))
        ind_y = {}
        if tick.month == 6 and tick.label != self.opened:
            rec = self._june(world, tick, p, sd)
            world.put("education.year", rec, self.key)
            assumptions += ["A-ED-11", "A-ED-12", "A-ED-13", "A-ED-14"] + (["A-ED-15"] if rec["new_institutions"] else [])
            ind_y = {"edu_enrol_lower_primary_k": round(rec["enrol_k"]["literate"], 1),
                     "edu_enrol_upper_primary_k": round(rec["enrol_k"]["upper_primary"], 1),
                     "edu_enrol_high_school_k": round(rec["enrol_k"]["secondary"], 1),
                     "edu_enrol_college_k": round(sum(rec["enrol_k"][k] for k in ("higher_secondary", "degree", "postgraduate")), 1),
                     "edu_sslc_outturn_k": round(rec["outturn_k"]["secondary"], 1),
                     "edu_degree_outturn_k": round(rec["outturn_k"]["degree"], 2),
                     "edu_pupils_per_teacher": round(rec["pupils_per_teacher"], 1),
                     "edu_places_schools": round(rec["places_ratio"]["schools"], 3),
                     "edu_places_colleges": round(rec["places_ratio"]["colleges"], 3),
                     "edu_new_colleges": len(rec["new_institutions"])}
        S = stock.summary(self.C, sd, p["levels"], p["years_of_schooling"])
        S.update({"year": tick.year, "month": tick.month, "opened": self.opened})
        world.put("education.stock", S, self.key)
        world.put("education.edu6", edu6(self.C), self.key)
        if tick.month == 1 or tick.label == self.opened:
            world.put("education.register", register(p) + self.added, self.key)
        ind = {"edu_lit_5plus_pct": round(100 * S["lit_5plus"], 2), "edu_lit_15plus_pct": round(100 * S["lit_15plus"], 2),
               "edu_mean_years_15plus": round(S["mean_years_15plus"], 3),
               "edu_secondary_plus_15plus_pct": round(100 * sum(S["level_share_15plus"][lv] for lv in p["levels"][4:]), 2)}
        ind.update(ind_y)
        return Result(indicators=ind, assumptions=assumptions)

    def save(self, folder: Path) -> None:
        if self.C is None:
            return
        folder.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(folder / "education_stock.npz", C=self.C.astype(np.float32),
                            **({"lit_mult": self.lit_mult} if self.lit_mult is not None else {}))
        (folder / "education.json").write_text(json.dumps({"opened": self.opened, "ks": self.ks, "base": self.base,
                                                                         "added": self.added, "year_log": self.year_log}, indent=1), encoding="utf-8")

    def load(self, folder: Path) -> None:
        z = folder / "education_stock.npz"
        if z.exists():
            with np.load(z) as npz:
                self.C = np.array(npz["C"], dtype=float)
                self.lit_mult = np.array(npz["lit_mult"], dtype=float) if "lit_mult" in npz.files else None
            meta = json.loads((folder / "education.json").read_text(encoding="utf-8"))
            self.opened, self.ks = meta.get("opened"), meta.get("ks", {})
            self.base, self.added, self.year_log = meta.get("base", {}), meta.get("added", []), meta.get("year_log", {})
