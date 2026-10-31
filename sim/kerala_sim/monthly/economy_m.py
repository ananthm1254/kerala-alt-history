"""Monthly climate, agriculture and money engines (v1, 2026-10-20; W0 of sim/ENGINES-ROADMAP.md).

climate   real IMD Kerala monthly rain (world fate) against the 1901-1946 monthly normal; flood and drought flags.
agriculture  three rice crops (Virippu harvested Aug-Sep, Mundakan Dec-Jan, Puncha Mar-Apr), each set by the rain of its
          growing months; domestic output against need; imports by the state; the ration and the open market.
money     the Kerala rupee at par with the Indian rupee (user canon); Kerala's consumer prices follow India's wholesale
          index through the peg and trade, damped by rationing, plus the domestic rice gap; the bank rate; the Reserve
          Bank of Kerala's note issue (100% backed) as Kerala notes replace Indian notes.

All parameters are assumptions A-AG* and A-MO* (registered in sim/ENGINES.md); real anchors are cited inline.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..paths import SIM

MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
_RAIN = None


def rain_table() -> pd.DataFrame:
    global _RAIN
    if _RAIN is None:
        r = pd.read_csv(SIM / "data/raw/imd_subdivision_rainfall_1901-2015.csv")
        _RAIN = r[r.SUBDIVISION == "KERALA"].set_index("YEAR")[MONTHS]
    return _RAIN


def rain_normal(m: int) -> float:
    return float(rain_table().loc[1901:1946, MONTHS[m - 1]].mean())


# ------------------------------------------------------------------------------------------------ climate
# T-0053 item 1: the IMD subdivision of each division (Canara takes the coastal Karnataka subdivision).
DIV_SUBDIVISION = {"travancore": "KERALA", "cochin": "KERALA", "malabar": "KERALA", "canara": "COASTAL KARNATAKA"}
_RAIN_DIV: dict = {}


def rain_table_subdivision(name: str) -> pd.DataFrame:
    if name not in _RAIN_DIV:
        r = pd.read_csv(SIM / "data/raw/imd_subdivision_rainfall_1901-2015.csv")
        _RAIN_DIV[name] = r[r.SUBDIVISION == name].set_index("YEAR")[MONTHS]
    return _RAIN_DIV[name]


def rain_normal_subdivision(name: str, m: int) -> float:
    return float(rain_table_subdivision(name).loc[1901:1946, MONTHS[m - 1]].mean())


def climate_by_division(y: int, m: int) -> dict:
    """T-0053 item 1: each division's rain (mm), its 1901-46 normal and the ratio, from its IMD subdivision."""
    out = {}
    for div, sub in DIV_SUBDIVISION.items():
        mm = float(rain_table_subdivision(sub).loc[y, MONTHS[m - 1]])
        n = rain_normal_subdivision(sub, m)
        out[div] = {"rain_mm": mm, "normal_mm": n, "ratio": mm / n}
    return out


def climate_month(y: int, m: int) -> dict:
    """Real rain (mm) and its ratio to the 1901-46 normal. Flood flag (A-CL1): a south-west monsoon month above
    1.5 x normal; drought flag: a monsoon month below 0.6 x normal. `by_div` (T-0053) holds each division's rain."""
    mm = float(rain_table().loc[y, MONTHS[m - 1]])
    n = rain_normal(m)
    ratio = mm / n
    return {"rain_mm": mm, "normal_mm": n, "ratio": ratio,
            "flood": bool(m in (6, 7, 8) and ratio > 1.5), "drought": bool(m in (6, 7, 8, 9) and ratio < 0.6)}


# ------------------------------------------------------------------------------------------------ agriculture
# A-AG1: rice in a normal year about 1.20 Mt (cleaned rice) for this Kerala of four divisions (real Kerala of 1956 grew
# about 1 Mt in the 1950s; Canara adds its share; weak). Need about 1.60 Mt (16.3 M people at about 270 g of rice a day
# with tapioca and other grains making up the rest; weak). Normal deficit ~0.40 Mt, imported by the state.
RICE_NORMAL_T = 1.20e6
RICE_NEED_PER_HEAD_T = 0.0985          # a year (270 g/day)
# A-AG2: the crops' shares of the rice year and the months whose rain sets each (prior knowledge of Kerala's seasons)
CROPS = {"virippu": {"share": 0.40, "harvest": (8, 9), "rain": (5, 6, 7, 8)},
         "mundakan": {"share": 0.45, "harvest": (12, 1), "rain": (9, 10, 11)},
         "puncha": {"share": 0.15, "harvest": (3, 4), "rain": (12, 1, 2)}}
# A-AG3: output response to the growing-season rain anomaly a = rain / normal - 1: dry side 0.45 per unit, a small gain
# when wet up to +30%, flood loss beyond +45% (the existing annual elasticities' shape, A-E1, applied per crop).
# Puncha is mostly irrigated in the kole and Kuttanad fields: half the response.


def crop_index(a: float, irrigated: bool = False) -> float:
    k = 0.5 if irrigated else 1.0
    return 1 + k * (0.45 * min(a, 0) + 0.05 * min(max(a, 0), 0.3) - 0.3 * max(a - 0.45, 0))


def crop_outcome(crop: str, season: int) -> dict:
    """Output index of a crop of ``season`` from its growing months' real rain. The season is the year of the rain for
    Virippu and Mundakan (Mundakan's harvest runs from December of that year into January); for Puncha it is the
    harvest year (its rain is December of the year before to February)."""
    c = CROPS[crop]
    tot, nor = 0.0, 0.0
    for mo in c["rain"]:
        yy = season - 1 if (crop == "puncha" and mo == 12) else season
        tot += float(rain_table().loc[yy, MONTHS[mo - 1]])
        nor += rain_normal(mo)
    a = tot / nor - 1
    idx = crop_index(a, crop == "puncha")
    return {"crop": crop, "season": season, "rain_anomaly": a, "index": idx, "tonnes": RICE_NORMAL_T * c["share"] * idx}


@dataclass
class FoodState:
    stock_t: float = 0.25e6            # A-AG4: state and trade stocks at 15 Aug 1947 (about two months' need; weak)
    ration_share: float = 0.45         # A-AG5: share of rice reaching people through the ration (towns, deficit taluks)
    rationing: bool = True             # canon since 1942 (A-AI5); kept in 1948 (P2)
    imports_ytd_t: float = 0.0
    log: list = field(default_factory=list)


def _expected_arrivals(y: int, m: int, harvests: dict) -> float:
    out = 0.0
    for crop, c in CROPS.items():
        if m in c["harvest"]:
            hy = y - 1 if (crop == "mundakan" and m == 1) else y
            hv = harvests.get((crop, hy))
            if hv:
                out += hv["tonnes"] / len(c["harvest"])
    return out


def food_month(fs: FoodState, y: int, m: int, pop: float, harvests: dict, horizon: int = 4, import_cap_t: float = 60000.0) -> dict:
    """Harvest arrivals this month, consumption, and the state's imports. A-AG6 (revised 2026-10-20): the food
    department plans ahead: it imports enough that the stock projected over the next ``horizon`` months (known harvest
    forecasts, steady consumption) never falls below one and a half months' need, within a cap of import_cap_t (default 60,000 t a month; the
    ports' and shipping limit; weak). The open-market premium rises when stocks fall below that floor."""
    need = pop * RICE_NEED_PER_HEAD_T / 12
    arrive = _expected_arrivals(y, m, harvests)
    floor = 1.5 * need
    # lowest projected stock over the horizon if nothing is imported beyond this month
    proj, low = fs.stock_t + arrive - need, None
    yy, mm = y, m
    low = proj
    for _ in range(horizon):
        mm += 1
        if mm == 13:
            yy, mm = yy + 1, 1
        proj += _expected_arrivals(yy, mm, harvests) - need
        low = min(low, proj)
    # spread the needed imports over the horizon (ships booked ahead), at most the cap this month
    gap = max(0.0, floor - low)
    imports = float(min(import_cap_t, max(gap / horizon if low > floor - need else gap, max(0.0, floor - (fs.stock_t + arrive - need)))))
    fs.stock_t = fs.stock_t + arrive + imports - need
    fs.imports_ytd_t += imports
    short = max(0.0, (floor - fs.stock_t) / floor)
    # A-AG7: the open-market rice premium over the ration rises with the stock gap (x1.2) and with imports' share of
    # need (private supply is scarce when the state must import, x0.15); rationing halves the pass-through
    # T-0068b (A-PA-FD1): the ration's damping scales with the ration size: 0.5 at the end-1951 share (0.45), none at 0, none beyond twice it
    damp = (1.0 - 0.5 * min(2.0, fs.ration_share / 0.45)) if fs.rationing else 1.0
    premium = (1.2 * short + 0.15 * imports / need) * damp
    rec = {"need_t": need, "harvest_t": arrive, "imports_t": imports, "stock_t": fs.stock_t, "stock_months": fs.stock_t / need,
           "shortfall": short, "open_market_premium": premium}
    fs.log.append({"period": f"{y}-{m:02d}", **rec})
    return rec


# ------------------------------------------------------------------------------------------------ money
WPI_ANCHORS = {"1947-01": 290.5, "1947-11": 302.0, "1947-12": 314.2, "1948-07": 390.1, "1948-12": 376.0}  # A-K3


def wpi_india(y: int, m: int) -> float:
    t = lambda p: int(p[:4]) * 12 + int(p[5:]) - 1
    xs = sorted(WPI_ANCHORS, key=t)
    return float(np.interp(y * 12 + m - 1, [t(x) for x in xs], [WPI_ANCHORS[x] for x in xs]))


@dataclass
class MoneyState:
    cpi: float = 0.0                   # Kerala consumer prices, Aug 1939 = 100
    wpi_prev: float = 0.0
    premium_prev: float = 0.0
    bank_rate: float = 0.03            # A-MO3: 3%, as the Reserve Bank of India's rate (unchanged 1935-1951)
    notes_kerala_crore: float = 0.0    # Reserve Bank of Kerala notes outstanding
    currency_need_crore: float = 49.0  # A-MO4: currency with the public ~ Rs 30 a head (India about Rs 35 in 1948; weak)
    rbk_open: bool = False


# A-MO1: Kerala's consumer index starts (Aug 1947) at 0.95 of India's wholesale index (rationing since 1942 held local
# prices a little below the all-India level; weak). A-MO2: each month ln CPI moves 0.8 x the change in ln WPI (A-K4)
# plus 0.35 x the change in the rice premium (rice and rice-substitutes about 35% of a household budget; weak).
CPI_START_RATIO = 0.95
CPI_PASS = 0.8
FOOD_WEIGHT = 0.35


def money_month(ms: MoneyState, y: int, m: int, premium: float, inr_per_krs: float = 1.0) -> dict:
    """Monthly money and prices. A-MO6: India's WPI enters Kerala's prices in Kerala rupees (scaled by inr_per_krs)."""
    w = wpi_india(y, m) / inr_per_krs
    if ms.cpi == 0.0:
        ms.cpi = CPI_START_RATIO * w
        ms.wpi_prev, ms.premium_prev = w, premium
    else:
        dl = CPI_PASS * np.log(w / ms.wpi_prev) + FOOD_WEIGHT * (np.log(1 + premium) - np.log(1 + ms.premium_prev))
        ms.cpi *= float(np.exp(dl))
        ms.wpi_prev, ms.premium_prev = w, premium
    # A-MO5: Kerala notes replace Indian notes over 30 months from the first issue (linear), 100% backed by rupee and
    # sterling assets, so the Bank's reserves equal the notes it has issued
    if ms.rbk_open:
        ms.notes_kerala_crore = min(ms.currency_need_crore, ms.notes_kerala_crore + ms.currency_need_crore / 30)
    return {"wpi_india": w, "cpi_kerala": ms.cpi, "bank_rate": ms.bank_rate, "peg_inr_per_krs": 1.0,
            "rbk_notes_crore": ms.notes_kerala_crore, "rbk_reserves_crore": ms.notes_kerala_crore}
