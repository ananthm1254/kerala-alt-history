"""Region axis and downscaling to taluks and districts (DESIGN section 2-3). Districts and taluks are derived, not simulated.

Region axis: ``n=5`` -> Travancore, Cochin, Malabar, Canara, Islands; ``n=1`` -> Kerala. The Islands region is a
PROPOSED unit, not approved canon: it is behind ``islands=False`` (default). When off the region keeps its slot (so
state arrays keep R = 5) but has zero weight and no taluks. When on it is a placeholder with a fixed population share
ISLANDS_POP_SHARE (A-EC5, weak: Lakshadweep-scale, ~0.2% of the population) and one pseudo-taluk "Islands" that takes
all of the region's output (the engine gives the region its own simulated GVA).

Taluk-to-region: ``politics/geography.at(year)`` taluk ``division`` column (so a ``taluk_transfer`` in the geography
change log moves the taluk between regions). Downscaling of a regional sector output x[r, s]:

    w[t, s] = pop_t * I[d(t), s]       pop_t = the taluk's 2011 Census persons (A-EC4)
    share[t, s] = w[t, s] / sum_{t' in region(t)} w[t', s]            (sums to 1 over each region's taluks, every sector)
    x_taluk[t, s] = share[t, s] * x[region(t), s]  ;  x_district = sum of x_taluk over the district's taluks

with I[d, s] = (district GDVA per head in the sector's census-style category) / (Kerala's), from the Economic Review 2023
district GDVA 2022-23 (A-EC4, weak: the 2022-23 mix stands in for earlier years; Census workers by taluk are not in hand,
D-EC-1). Districts without data (Udupi, Dakshina Kannada, Tirunelveli, Kanniyakumari) get I = 1.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..paths import MANUAL
from ..politics import geography
from .state import REGIONS5, SECTORS

ISLANDS_POP_SHARE = 0.0019          # A-EC5 placeholder (proposed unit, not approved)
DIVISION_TO_REGION = {"travancore": 0, "cochin": 1, "malabar": 2, "canara": 3}
# Census 2011 district codes used in taluks_base.csv -> names
DISTRICT_NAME = {569: "Udupi", 575: "Dakshina Kannada", 588: "Kasaragod", 589: "Kannur", 590: "Wayanad", 591: "Kozhikode",
                 592: "Malappuram", 593: "Palakkad", 594: "Thrissur", 595: "Ernakulam", 596: "Idukki", 597: "Kottayam",
                 598: "Alappuzha", 599: "Pathanamthitta", 600: "Kollam", 601: "Thiruvananthapuram",
                 628: "Tirunelveli", 629: "Kanniyakumari"}
GDVA = "gdva_const2011:"
# sector -> how its district intensity is measured (A-EC4)
CATEGORY = {"rice_food": "agri", "plantations": "agri", "coconut_coir": "agri", "cashew": "mfg", "fisheries": "fish",
            "forestry_mining": "mining", "other_traditional": "mfg", "modern_mfg": "mfg", "construction_utilities": "constr",
            "trade_transport_tourism": "tert", "finance_realestate": "tert", "public_admin_edu_health": "tert",
            "it_business": "tert"}


def district_intensity() -> pd.DataFrame:
    """I[district name, category]: GDVA per head relative to Kerala (2022-23, constant 2011-12 prices)."""
    d = pd.read_csv(MANUAL / "econ_kerala_district_gdva_2022_23.csv")
    p = d[d.series == "population"].set_index("region").value
    g = lambda name: d[d.series == GDVA + name].set_index("region").value      # noqa: E731
    agri, fish, mining = g("1 Agriculture, forestry and fishing"), g("1.4 Fishing"), g("2 Mining and quarrying")
    mfg, constr = g("3 Manufacturing"), g("5 Construction")
    cats = {"agri": agri - fish, "fish": fish, "mining": mining, "mfg": mfg,
            "constr": g("Secondary") - mfg, "tert": g("Tertiary")}       # constr = construction + utilities
    dist = [r for r in p.index if r != "KERALA"]
    return pd.DataFrame({k: (v[dist] / p[dist]) / (v[dist].sum() / p[dist].sum()) for k, v in cats.items()})


@dataclass
class RegionMap:
    year: int
    n: int
    islands: bool
    taluks: pd.DataFrame            # taluk_id, taluk, district (name), region (index), pop (relative within division)
    share: np.ndarray               # (T, S) within-region sector shares of each taluk
    names: tuple

    @property
    def R(self) -> int:
        return len(self.names)

    def region_pop_share(self) -> np.ndarray:
        """Population share by region (R,). Islands only when switched on (placeholder share, A-EC5)."""
        v = np.zeros(self.R)
        k = self.taluks.division != "islands"
        np.add.at(v, self.taluks.region.to_numpy()[k], self.taluks["pop"].to_numpy()[k])
        if self.islands and self.n == 5:
            v[4] = ISLANDS_POP_SHARE * v.sum() / (1 - ISLANDS_POP_SHARE)
        return v / v.sum()

    def taluk_values(self, x: np.ndarray) -> pd.DataFrame:
        """x (R, S) regional sector output -> taluk x sector DataFrame; regions add back to x."""
        if not self.islands and self.n == 5 and np.any(x[4] != 0):
            raise ValueError("Islands region has output but islands=False (proposed unit, not approved)")
        out = self.share * x[self.taluks.region.to_numpy(), :]
        return pd.DataFrame(out, index=self.taluks.taluk_id, columns=SECTORS)

    def district_values(self, x: np.ndarray) -> pd.DataFrame:
        tv = self.taluk_values(x)
        tv.index = pd.MultiIndex.from_arrays([self.taluks.district.to_numpy(), tv.index])
        return tv.groupby(level=0).sum()

    def downscale_matrix(self) -> np.ndarray:
        """(T, R, S): coefficient so that x_taluk[t, s] = sum_r M[t, r, s] x[r, s] (a single nonzero r per taluk)."""
        M = np.zeros((len(self.taluks), self.R, len(SECTORS)))
        M[np.arange(len(self.taluks)), self.taluks.region.to_numpy(), :] = self.share
        return M


def build(year: int = 1948, n: int = 5, islands: bool = False, changes: list | None = None, taluk_pop: dict | None = None) -> RegionMap:
    if n not in (1, 5):
        raise ValueError("n must be 1 or 5")
    m = geography.at(year, changes=changes)
    base = geography.load_base()
    t = m.taluks[["taluk_id", "taluk", "division", "district_2011", "weight", "pop2011"]].copy()
    # persons: the 2011 Census figure for an unchanged base taluk (so a transfer moves its people with it); a taluk
    # made by a split or new-taluk edit gets its within-division weight x the division's base 2011 total (A-EC4)
    div_tot = base.groupby("division").pop2011.sum()
    t["pop"] = np.where(t.taluk_id.isin(base.taluk_id), t.pop2011, t.weight * t.division.map(div_tot))
    if taluk_pop:
        # D23 L2 (A-LK-1): the simulated persons of the year where given; a taluk without one keeps its 2011 figure scaled by its
        # division's ratio of simulated to 2011 persons over the taluks that have both (so missing taluks keep their 2011 weight)
        sim = t.taluk_id.map(taluk_pop)
        have = sim.notna() & (sim > 0)
        ratio = (sim.where(have).groupby(t.division).sum() / t["pop"].where(have).groupby(t.division).sum()).fillna(1.0)
        t["pop"] = np.where(have, sim, t["pop"] * t.division.map(ratio).fillna(1.0))
    t = t.drop(columns=["weight", "pop2011"])
    t["district"] = t.district_2011.map(DISTRICT_NAME).fillna(t.district_2011.astype(str))
    t["region"] = t.division.map(DIVISION_TO_REGION) if n == 5 else 0
    t["division"] = t["division"].astype(str)
    I = district_intensity()
    inten = np.ones((len(t), len(SECTORS)))
    for j, s in enumerate(SECTORS):
        col = I[CATEGORY[s]]
        inten[:, j] = t.district.map(col).fillna(1.0).to_numpy()
    w = t["pop"].to_numpy()[:, None] * inten
    share = np.zeros_like(w)
    reg = t.region.to_numpy()
    for r in np.unique(reg):
        k = reg == r
        share[k] = w[k] / w[k].sum(axis=0)
    names = REGIONS5 if n == 5 else ("Kerala",)
    if islands and n == 5:
        t = pd.concat([t, pd.DataFrame([{"taluk_id": "ISL", "taluk": "Islands", "division": "islands", "pop": 1.0,
                                         "district": "Lakshadweep", "region": 4}])], ignore_index=True)
        share = np.vstack([share, np.ones((1, len(SECTORS)))])
    return RegionMap(year, n, islands, t.reset_index(drop=True), share, names)


def region_names(n: int = 5) -> tuple:
    return REGIONS5 if n == 5 else ("Kerala",)
