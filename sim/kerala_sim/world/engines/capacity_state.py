"""State capacity (T-0073, D10 G-10). Off before 1952-01.

Civil-service stock by department (normalised to 1.0 at the first month: no headcounts in the repo, NEEDS-DATA: R-C-CAP), recruitment
toward a target that follows the department's real budget head, attrition, pay against prices, vacancies and corruption. Publishes
`capacity_state.index` ({catalogue domain: index}): the government agent divides a policy's lead months by it and multiplies the
instrument's effect ramp by it (`scale_lead`, `ramp`). Distinct from the `capacity` engine, which holds physical stocks (teachers, beds).
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

from ... import paths
from .. import entities
from ..contract import BaseEngine, Result, Tick
from kerala_sim import yamlcache


def config() -> dict:
    return yamlcache.load((paths.SIM / "params" / "capacity_state.yaml"))


def scale_lead(lead_months: float, index: float) -> int:
    """A-SC6: a policy's lead time over the domain's capacity index (an index of 1.0 leaves it unchanged)."""
    return int(round(float(lead_months) / max(float(index), 0.05)))


def ramp(index: float) -> float:
    """A-SC6: the share of a policy's effect that is delivered (the instrument ramp), at most 1.0."""
    return max(0.0, min(1.0, float(index)))


class CapacityState(BaseEngine):
    key = "capacity_state"
    cadence = frozenset({"M"})
    phase = "public"
    reads = ("~econ.budget", "~money.month")
    writes = ("capacity_state.index", "capacity_state.staff")

    def __init__(self) -> None:
        self.cfg = config()
        d = self.cfg["departments"]
        self.stock = {k: 1.0 for k in d}
        self.corr = {k: float(self.cfg["corruption"]["base"]) for k in d}
        self.head0: dict[str, float] = {}
        self.cpi0: float | None = None

    def _get(self, world, path, default):
        try:
            v = world.get(path, self.key)
        except KeyError:
            return default
        return default if v is None else v

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()      # off in the approved years: nothing to import

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        res = Result()
        c = self.cfg
        if tick.label < c["active_from"]:
            return res
        bud = self._get(world, "~econ.budget", {}) or {}
        heads = bud.get("heads") or {}
        cpi = (self._get(world, "~money.month", {}) or {}).get("cpi_kerala")
        if cpi is not None and self.cpi0 is None:
            self.cpi0 = float(cpi)
        infl = float(cpi) / self.cpi0 if (cpi is not None and self.cpi0) else 1.0
        cor = c["corruption"]
        index_dom: dict[str, float] = {}
        eff: dict[str, float] = {}
        for k, d in c["departments"].items():
            h = heads.get(d["head"])
            if h is not None and k not in self.head0:
                self.head0[k] = float(h)
            real = (float(h) / self.head0[k] / infl) if (h is not None and k in self.head0) else 1.0
            target = max(0.1, real ** float(c["real_budget_elasticity"]))
            vacancy = max(0.0, target - self.stock[k])
            self.stock[k] = max(0.05, self.stock[k] * (1.0 - float(c["attrition"])) + float(c["recruit_share_of_vacancy"]) * vacancy)
            filled = min(1.0, self.stock[k] / target)
            pay = 1.0 / infl                                     # pay is fixed in money: real pay falls with prices (A-SC4)
            pressure = float(cor["pay_beta"]) * max(0.0, 1.0 - pay) + float(cor["vacancy_beta"]) * (1.0 - filled)
            self.corr[k] += float(cor["speed"]) * (float(cor["base"]) + pressure - self.corr[k])
            self.corr[k] = max(0.0, min(1.0, self.corr[k]))
            eff[k] = self.stock[k] / 1.0 * (1.0 - float(c["corruption_loss"]) * self.corr[k]) / (1.0 - float(c["corruption_loss"]) * float(cor["base"]))
        for k, d in c["departments"].items():
            for dom in d["domains"]:
                index_dom.setdefault(dom, []).append(eff[k])
        index = {dom: round(max(float(c["index_floor"]), min(1.5, sum(v) / len(v))), 5) for dom, v in index_dom.items()}
        lt = entities.mod(world, "lead_time_mult", 1.0)          # A-NE1 (T-0110, default off): named ministers' capability shortens or lengthens lead times
        if lt != 1.0:
            index = {dom: round(max(float(c["index_floor"]), min(1.5, v / lt)), 5) for dom, v in index.items()}
        world.put("capacity_state.index", index, self.key)
        world.put("capacity_state.staff", {"label": tick.label, "stock": {k: round(v, 5) for k, v in self.stock.items()}, "corruption": {k: round(v, 5) for k, v in self.corr.items()}}, self.key)
        res.indicators = {"cap_state_mean": round(sum(index.values()) / len(index), 5), "cap_state_corruption": round(sum(self.corr.values()) / len(self.corr), 5)}
        res.assumptions = ["A-SC1", "A-SC2", "A-SC3", "A-SC4", "A-SC5", "A-SC6"]
        return res

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "capacity_state.json").write_text(json.dumps({"stock": self.stock, "corr": self.corr, "head0": self.head0, "cpi0": self.cpi0}), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = Path(folder) / "capacity_state.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.stock, self.corr, self.head0, self.cpi0 = d["stock"], d["corr"], d["head0"], d["cpi0"]
