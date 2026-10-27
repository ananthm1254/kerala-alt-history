"""Perennial crops by planting-year vintage (T-0060, D03). Pure functions and one small class; no World, no files.

A crop's planted area is a cohort array indexed by planting year. Output in a year = sum over cohorts of area x yield(age) x
tapping intensity. Two stocks are carried: the actual stock (planting responds to the expected price) and the NO-RESPONSE stock
(planting at the base rates, intensity 1). Their ratio is the price-induced part of output, the index econ_m takes (P01); the
plan's own trend is left to the plan, so growth is not counted twice.

Assumptions (all weak unless marked; ids in sim/ENGINES.md): A-PL-1 intensity, A-PL-2 expectation and planting, A-PL-3 yield curve,
A-PL-4 initial stock, A-PL-5 calibration, A-PL-6 unit values, A-PL-7 farm income split.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

Y0 = 1870          # first cohort index
NY = 260           # cohorts 1870..2129


@dataclass
class Spec:
    name: str
    mature_age: int            # first bearing year (rubber 7 [W] Kurien 2001; tea and coffee 4: weak)
    ramp_years: int            # years from half to full yield
    peak_kg_ha: float          # yield at full bearing before the calibrated scale (weak)
    old_age: int               # decline starts
    life: int                  # age at which yield has fallen to `floor` x peak
    floor: float
    eps: float                 # A-PL-1: d ln(output) / d ln(real price relative to cost)
    tau_lo: float
    tau_hi: float
    cost_rel: float            # real price at which tapping is normal (1.0 = the 1949 mean)
    lam: float                 # A-PL-2: monthly weight of the new price in the expected price (1/12: about a year)
    eta: float                 # elasticity of planting to the expected relative price
    cap: float                 # planting cannot exceed cap x its base rate
    delay: int                 # months from the decision to the planting
    n0_frac: float             # base new planting a year, share of the initial area
    rep_frac: float            # base replanting a year, share of the area at or over `replant_age`
    replant_age: int
    first_planting: int
    g: float                   # growth of the initial cohorts' planting (A-PL-4)
    sub_from: str = ""         # a replanting subsidy (policy, not price response): label from, label to, ha a year
    sub_to: str = ""
    sub_ha_yr: float = 0.0


def yield_kg_ha(spec: Spec, age: int) -> float:
    """A-PL-3: bearing from `mature_age` at half the peak, rising to the peak over `ramp_years`, flat to `old_age`, then falling
    linearly to `floor` x peak at `life` and held there."""
    if age < spec.mature_age:
        return 0.0
    a = age - spec.mature_age
    if a < spec.ramp_years:
        return spec.peak_kg_ha * (0.5 + 0.5 * a / max(spec.ramp_years, 1))
    if age <= spec.old_age:
        return spec.peak_kg_ha
    if age >= spec.life:
        return spec.peak_kg_ha * spec.floor
    return spec.peak_kg_ha * (1.0 - (1.0 - spec.floor) * (age - spec.old_age) / max(spec.life - spec.old_age, 1))


def initial_area(spec: Spec, a0_ha: float, year: int) -> np.ndarray:
    """A-PL-4 (weak; NEEDS-DATA: the 1955 age profile): the cohorts planted from `first_planting` to year-1 follow exp(g x t); the
    total is `a0_ha`."""
    area = np.zeros(NY)
    ys = np.arange(spec.first_planting, year)
    w = np.exp(spec.g * (ys - year))
    area[ys - Y0] = a0_ha * w / w.sum()
    return area


def potential_t(spec: Spec, area: np.ndarray, year: int, scale: float) -> float:
    """Tonnes a year at intensity 1."""
    ages = year - (np.arange(NY) + Y0)
    ok = ages >= spec.mature_age
    if not ok.any():
        return 0.0
    tot = 0.0
    for i in np.nonzero(ok & (area > 0.0))[0]:
        tot += area[i] * yield_kg_ha(spec, int(ages[i]))
    return tot * scale / 1000.0


def plant(area: np.ndarray, year: int, ha: float) -> None:
    area[year - Y0] += ha


def fell_old(spec: Spec, area: np.ndarray, year: int, ha: float) -> float:
    """Replanting: remove up to `ha` from the oldest cohorts at or over `replant_age` (oldest first); returns what was removed."""
    left = ha
    for i in range(0, NY):
        if left <= 0.0:
            break
        if area[i] > 0.0 and (year - (i + Y0)) >= spec.replant_age:
            take = min(area[i], left)
            area[i] -= take
            left -= take
    return ha - left


def old_area(spec: Spec, area: np.ndarray, year: int) -> float:
    ages = year - (np.arange(NY) + Y0)
    return float(area[ages >= spec.replant_age].sum())


def in_window(label: str, a: str, b: str) -> bool:
    return bool(a) and a <= label <= (b or "9999-99")


@dataclass
class CropModel:
    spec: Spec
    scale: float = 1.0
    area: np.ndarray = field(default_factory=lambda: np.zeros(NY))
    base_area: np.ndarray = field(default_factory=lambda: np.zeros(NY))
    queue: list = field(default_factory=list)            # multipliers of the planting decided, not yet executed (oldest first)
    pe: float = 1.0
    hist: list = field(default_factory=list)             # the last 3 months' real relative prices

    @classmethod
    def start(cls, spec: Spec, a0_ha: float, scale: float, year: int) -> "CropModel":
        a = initial_area(spec, a0_ha, year)
        m = cls(spec=spec, scale=scale, area=a.copy(), base_area=a.copy())
        m.n0 = spec.n0_frac * a0_ha                       # ha a year, fixed at the start (A-PL-2)
        m.queue = [1.0] * spec.delay                      # the decisions of the months before the start were at the base rate (multiplier 1)
        return m

    def tau(self) -> float:
        """A-PL-1: tapping (plucking) intensity from the 3-month mean real relative price."""
        s = self.spec
        p = sum(self.hist) / len(self.hist) if self.hist else 1.0
        t = 1.0 + s.eps * math.log(max(p, 1e-6) / s.cost_rel)
        return min(s.tau_hi, max(s.tau_lo, t))

    def step(self, year: int, month: int, rel: float) -> dict:
        """One month at the real relative price `rel` (price over its 1949 mean, deflated by the WPI). Returns the month's record."""
        s = self.spec
        label = f"{year:04d}-{month:02d}"
        self.hist = (self.hist + [rel])[-3:]
        tau = self.tau()
        q = potential_t(s, self.area, year, self.scale) / 12.0 * tau
        q0 = potential_t(s, self.base_area, year, self.scale) / 12.0
        self.pe += s.lam * (rel - self.pe)
        # decisions of this month, planted `delay` months on
        mult = min(s.cap, max(0.0, (self.pe / s.cost_rel) ** s.eta))
        n0 = getattr(self, "n0", 0.0)
        self.queue.append(mult)                          # the queue holds the decision's multiplier on the base rates
        m_t = self.queue.pop(0)
        new_p = n0 / 12.0 * m_t
        rep_p = s.rep_frac * old_area(s, self.area, year) / 12.0 * m_t
        plant(self.area, year, new_p)
        got = fell_old(s, self.area, year, rep_p)
        plant(self.area, year, got)
        # the no-response stock: base rates, no delay needed
        plant(self.base_area, year, n0 / 12.0)
        got0 = fell_old(s, self.base_area, year, s.rep_frac * old_area(s, self.base_area, year) / 12.0)
        plant(self.base_area, year, got0)
        # a replanting subsidy is policy: in both stocks
        if in_window(label, s.sub_from, s.sub_to):
            for a in (self.area, self.base_area):
                g2 = fell_old(s, a, year, s.sub_ha_yr / 12.0)
                plant(a, year, g2)
        return {"label": label, "q_t": q, "q0_t": q0, "tau": tau, "pe": self.pe,
                "planted_new_ha": new_p, "replanted_ha": got, "area_ha": float(self.area.sum()),
                "base_area_ha": float(self.base_area.sum())}

    def bearing_ha(self, year: int) -> float:
        ages = year - (np.arange(NY) + Y0)
        return float(self.area[ages >= self.spec.mature_age].sum())

    def to_dict(self) -> dict:
        return {"area": self.area.tolist(), "base_area": self.base_area.tolist(), "queue": list(self.queue),
                "pe": self.pe, "hist": list(self.hist), "n0": getattr(self, "n0", 0.0), "scale": self.scale}

    def load_dict(self, d: dict) -> None:
        self.area = np.array(d["area"])
        self.base_area = np.array(d["base_area"])
        self.queue = [float(q) for q in d["queue"]]
        self.pe, self.hist, self.n0, self.scale = float(d["pe"]), list(d["hist"]), float(d["n0"]), float(d["scale"])


def run_path(spec: Spec, a0_ha: float, scale: float, start_year: int, rels: dict[str, float], labels: list[str]) -> list[dict]:
    """The model alone over `labels` (calibration and backtests): rels[label] is the month's real relative price."""
    m = CropModel.start(spec, a0_ha, scale, start_year)
    out = []
    for lb in labels:
        out.append(m.step(int(lb[:4]), int(lb[5:7]), rels[lb]))
    return out


def calibrate(spec: Spec, start_year: int, labels: list[str], rels: dict[str, float], area_label: str, area_ha: float,
              out_labels: list[str], out_t: float) -> tuple[float, float]:
    """A-PL-5: solve (a0_ha, scale) so that the area at `area_label` equals `area_ha` and the output over `out_labels` equals `out_t`.
    The area is monotone in a0 (bisection); the output is linear in scale. Returns (a0_ha, scale)."""
    last = labels.index(area_label)

    def area_at(a0: float) -> float:
        return run_path(spec, a0, 1.0, start_year, rels, labels[: last + 1])[-1]["area_ha"]

    lo, hi = 0.2 * area_ha, 1.5 * area_ha
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if area_at(mid) < area_ha:
            lo = mid
        else:
            hi = mid
    a0 = 0.5 * (lo + hi)
    path = run_path(spec, a0, 1.0, start_year, rels, labels)
    got = sum(p["q_t"] for p in path if p["label"] in set(out_labels))
    return a0, out_t / got
