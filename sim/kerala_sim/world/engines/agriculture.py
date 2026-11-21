from __future__ import annotations

import functools
import json
from pathlib import Path

import yaml

from ... import paths, yamlcache
from .. import drivers
from ..contract import BaseEngine, Result, Tick, parse_label
from ...monthly import economy_m as eco
from ..kits import crops as ck
from . import agriculture_v2 as av2
from ..kits import ration as rt
from ..kits import first_plan as fp

def private_rice_share(label: str) -> float:
    """The private (overland, India) share of the rice imports from `rice_private.from` (A-TR-2b); 0 before it."""
    import yaml
    cfg = (yamlcache.load((paths.SIM / "params" / "trade_india.yaml")) or {}).get("rice_private") or {}
    return float(cfg["share"]) if cfg and label >= str(cfg["from"]) else 0.0


def ration_trading_posts(quantity_t: float, imports_t: float, issue_price: float, economic_cost_rs_maund: float) -> list[dict]:
    """T-0099 (A-RT9, weak): the food department's trading account. Households pay the issue price for the ration; the department buys
    the rationed tonnes not imported from home growers at the economic cost. Rs lakh, rounded to 6; a zero post is left out."""
    q = max(0.0, float(quantity_t))
    sale = round(q * rt.MAUNDS_PER_TONNE * float(issue_price) / 1e5, 6)
    buy_t = max(0.0, q - float(imports_t))      # `imports_t` here is the department's OWN imports: the tonnes it pays for abroad (A-FL-6: the privately imported tonnes are bought from the importers)
    proc = round(buy_t * rt.MAUNDS_PER_TONNE * float(economic_cost_rs_maund) / 1e5, 6)
    out = []
    if sale > 0:
        out.append({"kind": "sales:ration", "frm": "hh", "to": "gov", "amount_lakh": sale})
    if proc > 0:
        out.append({"kind": "trade:ration_procurement", "frm": "gov", "to": "firm", "sector": "rice_food", "amount_lakh": proc})
    return out


def rt_cfg() -> dict:
    """params/agriculture_v2.yaml `ration` (T-0078 item 4, A-RT4..A-RT6, weak)."""
    return (yamlcache.load(paths.SIM / "params" / "agriculture_v2.yaml") or {}).get("ration", {})


def av2_impacts() -> dict:
    """params/impacts/agriculture.yaml (T-0053 item 6)."""
    from ... import paths as _p
    return yamlcache.load(_p.SIM / "params" / "impacts" / "agriculture.yaml") or {}


# T-0053 item 5: unit values of the crops that feed econ_m's crop sectors, Rs lakh per unit at 1955-56 prices, from Table 2.7 of
# R-B-AG ([S]): rice Rs 41.4 crore / 869 thousand long tons; cashew Rs 3.8 crore / 56 thousand long tons; coconut Rs 49.4 crore /
# 310 crore nuts. Constant prices (weak: no price series in hand; the 1959-60 values are a check, not used).
UNIT_VALUE_LAKH = {"rice": 0.004764, "cashew": 0.006786, "coconut": 1.594e-6}   # per tonne; coconut per nut
# A-EC49 moved here (T-0053 item 7): excess mortality from food stress (weak). Zero below the threshold.
FOOD_STRESS_THRESHOLD = 0.35
FOOD_STRESS_MORT_EXCESS = 0.002
N_AGES = 101

RICE_SERIES = "rice_export"       # the drivers' rice price (Bangkok, Baht per 60 kg): the border price of imported rice
RICE_BASE_LABEL = "1948-07"       # the 1948 annual average (A-DR2 places a "year" row at July): the benchmark year of A-FB4


@functools.lru_cache(maxsize=None)
def import_cost_lakh_per_tonne() -> float:
    """A-FB4: the landed cost of imported rice in the 1948 benchmark year, from params/econ_benchmark_1948.yaml (Rs per
    tonne), in Rs lakh."""
    bench = yamlcache.load((paths.SIM / "params" / "econ_benchmark_1948.yaml"))
    return float(bench["accounts"]["rice_import_cost_rs_t"]) / 1e5


@functools.lru_cache(maxsize=None)
def _rice_price_1948() -> float:
    """The 1948 annual-average rice price, without overrides: the base of the index."""
    return float(drivers.price(RICE_SERIES, RICE_BASE_LABEL, ovr=[])[0])


def rice_price_index(label: str) -> float:
    """The drivers' rice price at `label` (with any driver overrides) over its 1948 annual average (1.0 in 1948)."""
    return float(drivers.price(RICE_SERIES, label)[0]) / _rice_price_1948()


def rice_import_posts(label: str, cost_lakh: float) -> list[dict]:
    """The rice import post(s) of a month. Before params/trade_india.yaml rice_private.from: one government post as always. After: the private
    share (overland trade from India, A-TR-2b) is its own post, firm -> row, partner India; the rest is the government's overseas rice."""
    if cost_lakh <= 0:
        return []
    import yaml
    cfg = (yamlcache.load((paths.SIM / "params" / "trade_india.yaml")) or {}).get("rice_private") or {}
    if not cfg or label < str(cfg["from"]):
        return [{"kind": "import", "frm": "gov", "to": "row", "amount_lakh": cost_lakh}]
    share = float(cfg["share"])
    out = [{"kind": "import", "frm": "gov", "to": "row", "amount_lakh": cost_lakh * (1.0 - share), "good": "rice", "partner": "rest_of_world"},
           {"kind": "import", "frm": "firm", "to": "row", "amount_lakh": cost_lakh * share, "good": "rice", "partner": "india"}]
    return [p for p in out if p["amount_lakh"] > 0]


def landed_cost_lakh_per_tonne(label: str) -> float:
    """A-FB4 indexed (T-0052 item 4): the 1948 landed cost moved with the drivers' rice price index. It changes the
    import post's amount only; the tonnage and agriculture's indicators do not depend on it."""
    return import_cost_lakh_per_tonne() * rice_price_index(label)


def _lever(world, path: str, label: str, default: float) -> float:
    try:
        v = world.param(path, label)
    except Exception:
        return default
    return default if v is None else float(v)


def ration_issue_price(world, label: str, premium: float = 0.0) -> float:
    """The ration's issue price in a month, Rs a maund.
    - Before `repricing_from` (A-RT1): the lever `food.ration.issue_price`.
    - A-RT9b: from then the price is re-set to cost recovery; until 1961 each January (A-RT9c: the lever's steps act as an offset while
      `food.ration.offset_anchor` is above 0).
    - A-RT9d (1961 builds, C17; the user's 1960 halt 3: "the subsidy should be a dynamic number"): `food.ration.reprice_months` re-sets the
      price every 12 (January, as before), 3 (January, April, July, October) or 1 months; `food.ration.subsidy_mode` 0 keeps the offset
      rule, 1 sets the price at the cost less `food.ration.subsidy_rs` a maund, 2 at the cost x (1 - `food.ration.subsidy_share`). Modes
      1 and 2 price from the reprice month's economic cost at this month's open-market premium (exact when repricing monthly); the issue
      price lever is then not the price. Defaults (12, 0) are the old rule, so approved years replay exactly."""
    lever = float(world.param("food.ration.issue_price", label))
    rp_from = rt_cfg().get("repricing_from")
    if not (rp_from and label >= str(rp_from)):
        return lever
    from ..kits import ration as rt
    y, m = parse_label(label)
    k = int(round(_lever(world, "food.ration.reprice_months", label, 12.0)))
    k = k if k in (1, 2, 3, 4, 6, 12) else 12
    ref = f"{y}-{((m - 1) // k) * k + 1:02d}"
    mode = int(round(_lever(world, "food.ration.subsidy_mode", label, 0.0)))
    if mode == 1:
        cost = rt.economic_cost_rs_maund(landed_cost_lakh_per_tonne(ref) * 1e5, premium, rt_cfg())
        return max(0.0, cost - _lever(world, "food.ration.subsidy_rs", label, 0.0))
    if mode == 2:
        cost = rt.economic_cost_rs_maund(landed_cost_lakh_per_tonne(ref) * 1e5, premium, rt_cfg())
        return max(0.0, cost * (1.0 - min(1.0, max(0.0, _lever(world, "food.ration.subsidy_share", label, 0.0)))))
    issue = rt.start_issue_price(landed_cost_lakh_per_tonne(ref) * 1e5, rt_cfg())
    anchor = _lever(world, "food.ration.offset_anchor", label, 0.0)   # A-RT9c (A2)
    if anchor > 0.0:
        issue = max(0.0, issue + (lever - anchor))
    return issue


def trailing_ration_lines(world, label: str, quantity_t: float, premium: float) -> dict:
    """A-RT8b (1961 builds, C17): the ration's cost over the last twelve months (this one and the eleven before), at this month's
    rationed quantity and open-market premium: each month's economic cost from the rice series against the issue price the dated levers
    gave that month. Rebuilt from the series and the levers, so it needs no stored history and works from any saved World. Rs lakh a year."""
    from ..kits import ration as rt
    sub = margin = 0.0
    lbl = label
    for _ in range(12):
        gap = rt.economic_cost_rs_maund(landed_cost_lakh_per_tonne(lbl) * 1e5, premium, rt_cfg()) - ration_issue_price(world, lbl, premium)
        sub += max(0.0, gap)
        margin += max(0.0, -gap)
        lbl = prev_label(lbl)
    q = float(quantity_t) * rt.MAUNDS_PER_TONNE / 1e5
    return {"subsidy_12m_lakh": round(sub * q, 4), "margin_12m_lakh": round(margin * q, 4)}


def prev_label(label: str) -> str:
    y, m = parse_label(label)
    if m == 1:
        return f"{y - 1}-12"
    return f"{y}-{m - 1:02d}"


class Agriculture(BaseEngine):
    key = "agriculture"
    cadence = frozenset({"M"})
    reads = ("population.total", "effects.import_cap_mult", "climate.month", "~demography.N", "~development.irrigation", "~research.year",
             "~distribution.pds")   # D34 A-DB-14: D1's offtake for the ration_qty link (lag store; read only while it is live)
    writes = ("agriculture.food", "agriculture.harvests", "agriculture.stock_t", "agriculture.output", "agriculture.value",
              "agriculture.labour_demand", "agriculture.mort_mult", "agriculture.value_base", "agriculture.ration")
    posts = ("import", "sales:ration", "trade:ration_procurement")
    handles = ("flood", "drought")                          # T-0053 item 6 (params/impacts/agriculture.yaml)

    def __init__(self) -> None:
        self.fs = eco.FoodState()
        self.hv: dict[tuple[str, int], dict] = {}
        self._ratio: dict[tuple[str, int, int], float] = {}  # v2: (division, year, month) -> rain ratio, from climate.month by_div
        self._pending_loss = 0.0                            # the arrival loss of the bus events handled this month
        self._pending_log: list[dict] = []
        self._irr_mult = 1.0                                # T-0087 item 1 (A-IR2): rice yield multiplier from the finished irrigation works
        self._flood_left = 1.0                              # A-IR4: the share of a flood's arrival loss left after Kuttanad's protection

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        """T-0053 item 6: a bus flood or drought takes a share of the month's rice arrivals (v2 only; the legacy path ignores them)."""
        if not world.v2(self.key, tick.label):
            return Result()
        imp = av2_impacts()
        kind = event.get("kind")
        if kind == "flood":
            self._pending_loss = max(self._pending_loss, float(imp["flood"]["rice_arrival_loss"]) * self._flood_left)
        elif kind == "drought" and event.get("irrigation_failure"):
            self._pending_loss += float(imp["drought"]["extra_arrival_loss_irrigation_failure"])
        self._pending_log.append({"id": event.get("id"), "kind": kind})
        return Result()

    def export_state(self) -> dict:
        return {"stock_t": self.fs.stock_t, "imports_ytd_t": self.fs.imports_ytd_t,
                "ration_share": self.fs.ration_share, "rationing": self.fs.rationing}

    def import_v2_state(self, state: dict) -> None:
        """The handover from the shadow twin (T-0050, D11 R2): its food stock and import total take over at 1952-01. A twin that
        never ran (the approved end-1951 World predates it) hands over nothing: the legacy stock carries on."""
        if not state:
            return
        self.fs = eco.FoodState(stock_t=state["stock_t"], ration_share=state["ration_share"], rationing=state["rationing"],
                                imports_ytd_t=state["imports_ytd_t"])

    def _ratio_at(self, d: str, y: int, mo: int) -> float:
        """A month's rain ratio of division d: the World's climate.month by_div as it was published that month (T-0053 review, C01),
        the IMD table for the months before the native history starts."""
        v = self._ratio.get((d, y, mo))
        return v if v is not None else ck.table_ratio(d, y, mo)

    def _v2_tonnes(self, season: str, y: int) -> float:
        r = ck.rice_season_by_division(season, y, ratio_at=self._ratio_at)
        k = getattr(self, "_kut_k", None)
        if season == "puncha" and k is not None and r["total"] > 0:      # D40 (EV03): Kuttanad's salt and barrage, while environment.links.kuttanad is live
            sh = self._kut_sh
            tc = sum(r["div"].get(d, 0.0) for d in ("travancore", "cochin"))
            return (r["total"] + tc * sh * (k - 1.0)) * self._irr_mult
        return r["total"] * self._irr_mult

    def _need_t(self, world, pop: float) -> float:
        """Rice need of the month (t): by single age from demography's array when it has one (A-AG-v2-3), else the legacy per head."""
        try:
            N = world.get("~demography.N", self.key)
        except KeyError:
            return pop * eco.RICE_NEED_PER_HEAD_T / 12
        import numpy as np
        N_age = np.asarray(N, float).sum(axis=(0, 1, 3, 4))
        return ck.need_by_age(N_age) / 12

    def _step_v2(self, world, tick: Tick) -> Result:
        """T-0053 item 5: the native path from 1952-01. Same food stock as the twin at the handover (no offset); the outputs by taluk
        and crop, the values for econ_m (A02), labour demand, food stress and its mortality channel (A06)."""
        import numpy as np
        y, m = tick.year, tick.month
        pop = float(world.get("population.total", self.key))
        try:                                                  # T-0087 item 1: the works finished so far (published from 1954-01)
            works = world.get("~development.irrigation", self.key)
        except KeyError:
            works = None
        from . import infra as _if                          # D33: development's works plus I1's minor irrigation while infra.links.irrigation is live
        works = _if.read(world, tick.label, "irrigation", "infra.irrigation") or works
        self._irr_mult = fp.rice_multiplier(works, ck.crop_table()["rice"]["area_ha"])
        from . import research as _rs                         # D24 E5 (A-RS-11): rice yield x research's rice_food factor, while agri_yield is live
        _rr = _rs.read(world, tick.label, "agri_yield")
        if _rr:
            self._irr_mult *= float(_rs.factor(_rr, ["rice_food"], _rs.live(world, "variants", tick.label))[0])
        from . import land as _ld                             # K1 (A-LD-30): rice yield x the tenure factor, while land.links.agri_tenure is live
        _lm = _ld.read(world, tick.label, "agri_tenure")
        if _lm and _lm.get("tenure_factor"):
            self._irr_mult *= float(_lm["tenure_factor"])
        self._flood_left = fp.flood_loss_factor(works)
        from . import environment as _ev
        _em = _ev.read(world, tick.label, "kuttanad", "environment.month")
        self._kut_k = float(_em["puncha_factor"]) if _em else None
        self._kut_sh = float(_ev.par(world, tick.label)["kuttanad"]["share_of_puncha"]) if _em else 0.0
        need = self._need_t(world, pop)
        tap = ck.tapioca_month_rice_eq()
        # the handover month: the twin's stock (F12 rules) replaces the legacy stock of December 1951. The difference is posted by the
        # ledger as an explicit handover adjustment (food.handover_t), so the rice account still closes (I-4).
        handover_t = 0.0
        if tick.label == "1952-01":
            try:
                legacy_prev = float(world.get("agriculture.stock_t", self.key))   # December 1951's, not yet overwritten this month
            except KeyError:
                legacy_prev = self.fs.stock_t
            handover_t = self.fs.stock_t - legacy_prev
        bd = (world.get("climate.month", self.key) or {}).get("by_div") or {}
        for d, v in bd.items():
            self._ratio[(d, y, m)] = float(v["ratio"])
        for k in [k for k in self._ratio if (k[1], k[2]) < (y - 2, 1)]:      # keep the last two years only
            del self._ratio[k]
        loss = self._pending_loss
        flood_flag = bool(world.get("climate.month", self.key).get("flood", False))
        if flood_flag and loss > 0.0:                       # the double count rule (params/impacts/agriculture.yaml, flood)
            loss = max(0.0, loss - float(av2_impacts()["flood"]["climate_flag_loss"]))
        from . import infra as _if                          # D33 A-IF-16: the import cap follows Cochin's grain capacity while infra.links.import_cap is live
        _im = _if.read(world, tick.label, "import_cap", "infra.month")
        _cap_kw = {"import_cap_t": float(_im["import_cap_t"])} if _im else {}
        try:                                                # A-AG6b (A8): rice import policy as dated levers: the stock floor imports defend, and a scale on the cap
            _floor = float(world.param("food.imports.floor_months", tick.label))
            _cmult = float(world.param("food.imports.cap_mult", tick.label))
        except Exception:
            _floor, _cmult = 1.5, 1.0
        if _cmult != 1.0:
            _cap_kw = {"import_cap_t": float(_cap_kw.get("import_cap_t", av2.IMPORT_CAP_T)) * _cmult}
        rec = av2.month_balance(self.fs, y, m, need, self._v2_tonnes, tapioca_t=tap, arrival_loss=loss, floor_months=_floor, **_cap_kw)
        self._pending_loss, self._pending_log = 0.0, []
        # T-0065 item 5: the kit never lets the stock go below 0 and reports the part of the month's need that stock, arrivals and imports could not
        # meet as `clamped_t`. That rice was not eaten, so consumption_t is net of it (the ledger's rice account then closes in a famine month: the
        # 1975-06 halt was this term missing from the post: expected stock -29,167 t, actual 0). The unmet need is the `shortfall` the mortality
        # channel (A06) reads, so it is not hidden.
        food = {"need_t": need, "harvest_t": rec["harvest_t"], "imports_t": rec["imports_t"], "stock_t": self.fs.stock_t,
                "consumption_t": rec["need_t"] - rec["tapioca_sub_t"] - rec["clamped_t"], "clamped_t": rec["clamped_t"], "losses_t": rec["harvest_t"] * ck.HANDLING_LOSS,
                "tapioca_sub_t": rec["tapioca_sub_t"], "handover_t": handover_t, "stock_months": self.fs.stock_t / need,
                "shortfall": rec["shortfall"],
                "open_market_premium": rec["open_market_premium"]}
        world.put("agriculture.food", food, self.key)
        world.put("agriculture.stock_t", self.fs.stock_t, self.key)
        # outputs by crop and taluk (t at harvest): rice by season, the other crops at their table output over the year
        taluk_out, value, labour = {}, {}, np.zeros(76)
        for season in eco.CROPS:
            if m in eco.CROPS[season]["harvest"]:
                hy = av2.season_of_harvest(season, y, m)
                split = ck.rice_season_by_division(season, hy, ratio_at=self._ratio_at)["div"]   # tonnes by division (no offset from 1952)
                n_months = len(eco.CROPS[season]["harvest"])
                taluk_out.setdefault("rice", np.zeros(76))
                for d, t in split.items():
                    taluk_out["rice"] += t / n_months * self._taluk_w_div(d) * self._irr_mult
        value["rice"] = float(taluk_out.get("rice", np.zeros(76)).sum()) * UNIT_VALUE_LAKH["rice"]
        for crop in ("cashew", "coconut"):
            c = ck.params()["crops"][crop]
            if m in c["harvest"]:
                tab = ck.crop_table()[crop]
                per_month = tab["output_1955_56"] / len(c["harvest"]) if crop == "cashew" else tab["output_1955_56"] / 12
                taluk_out[crop] = per_month * self._taluk_w_all()
                value[crop] = float(per_month * UNIT_VALUE_LAKH[crop])
        for crop in ck.params()["crops"]:
            if crop.startswith("rice"):
                continue
            area = ck.crop_table().get(crop, {}).get("area_ha", 0.0) if crop in ck.crop_table() else 0.0
            labour += ck.labour_days(crop, area / 12) * self._taluk_w_all()
        world.put("agriculture.output", {k: v.tolist() for k, v in taluk_out.items()}, self.key)   # taluk x crop, tonnes at harvest (T-0053 review, item 3)
        # the handover baseline of the A02 index (A-AG-v2-10): canon's 1951 season values at the same prices (review round 2)
        self._fill_harvests(y)
        base = {f"rice_{s}": float(self.hv[(s, 1951)]["tonnes"]) * UNIT_VALUE_LAKH["rice"] for s in eco.CROPS}
        base["cashew"] = float(ck.crop_table()["cashew"]["output_1955_56"]) * UNIT_VALUE_LAKH["cashew"]
        base["coconut"] = float(ck.crop_table()["coconut"]["output_1955_56"]) * UNIT_VALUE_LAKH["coconut"]
        world.put("agriculture.value_base", base, self.key)
        world.put("agriculture.value", value, self.key)
        world.put("agriculture.labour_demand", {"label": tick.label, "person_days_by_taluk": labour.tolist()}, self.key)
        excess = max(0.0, rec["shortfall"] - FOOD_STRESS_THRESHOLD) / (1.0 - FOOD_STRESS_THRESHOLD)
        mort = np.ones((4, N_AGES)) * (1.0 + FOOD_STRESS_MORT_EXCESS * excess)
        world.put("agriculture.mort_mult", mort.tolist(), self.key)
        world.put("agriculture.harvests", {f"{c}-{s}": v for (c, s), v in self.hv.items()}, self.key)
        # T-0053 regression found in T-0056: the v2 path dropped the rice import post (A-FB4, T-0052), so the government's outlay and the RBK's
        # reserves never saw the imports. Same post as the legacy path.
        cost_lakh = float(food.get("imports_t", 0.0)) * landed_cost_lakh_per_tonne(tick.label)
        posts = rice_import_posts(tick.label, cost_lakh)
        # T-0078 item 4 (E2): the ration. Quantity = ration share x the month's need while rationing; economic cost = import parity (the world
        # rice series, as the import post prices it) plus a handling margin, the procured share at the domestic price; the subsidy line is
        # (economic cost - issue price) x quantity. The budget (government engine) reads it as a line in the deficit; no cash post is added
        # here (the import post is the cash side; sales receipts are not posted anywhere, A-RT6).
        try:
            share = float(world.param("food.ration.share", tick.label))
        except Exception:
            share = self.fs.ration_share
        from . import distribution as _db                   # D34 (A-DB-14): the ration quantity = D1's offtake share of need while distribution.links.ration_qty is live
        _pds = _db.read(world, tick.label, "ration_qty", "distribution.pds")
        if _pds:
            share = float(_pds["offtake_share"])
        premium = float(food["open_market_premium"])
        issue = ration_issue_price(world, tick.label, premium)
        rline = rt.month_line(need, share, self.fs.rationing, issue, landed_cost_lakh_per_tonne(tick.label) * 1e5, premium, rt_cfg())
        try:                                                 # A-RT8b (1961, C17): the budget's basis; 1 = the last twelve months' cost path
            basis = int(float(world.param("fiscal.ration.budget_basis", tick.label) or 0))
        except Exception:
            basis = 0
        trail = trailing_ration_lines(world, tick.label, rline["quantity_t"], premium) if basis == 1 else {}
        world.put("agriculture.ration", {"label": tick.label, "ration_share": share, **rline, **trail}, self.key)
        tp_from = rt_cfg().get("trading_posts_from")
        extra: dict = {}
        if tp_from and tick.label >= str(tp_from) and world.mode_of(self.key, tick.year) == "native":
            tp = ration_trading_posts(rline["quantity_t"], float(food.get("imports_t", 0.0)) * (1.0 - private_rice_share(tick.label)), rline["issue_price"], rline["economic_cost_rs_maund"])
            posts = posts + tp
            extra = {"ration_sales_lakh": round(sum(p["amount_lakh"] for p in tp if p["kind"] == "sales:ration"), 3),
                     "ration_procurement_lakh": round(sum(p["amount_lakh"] for p in tp if p["kind"] == "trade:ration_procurement"), 3)}
        return Result(indicators={
            **extra,
            "rice_stock_months": round(food["stock_months"], 2),
            "rice_imports_t": round(food["imports_t"]),
            "rice_open_market_premium": round(food["open_market_premium"], 3),
            "agri_food_stress": round(float(rec["shortfall"]), 4),
            "ration_subsidy_lakh": rline["subsidy_lakh"],
            "ration_margin_lakh": rline.get("margin_lakh", 0.0),
        }, posts=posts)

    def _taluk_w_all(self):
        """A-AG-v2-1 (weak): the 76 taluks' weights over the state: each division's share times the taluk's share of its division's
        rural population; the sum is 1."""
        import numpy as np
        if not hasattr(self, "_tw"):
            w = np.zeros(76)
            for d in ck.DIVS:
                w += self._taluk_w_div(d) * ck.division_shares()["rice"][d]
            self._tw = w
        return self._tw

    def _taluk_w_div(self, d: str):
        """A-AG-v2-1 (weak): the 76 taluks' weights within division `d` (sum 1 over the division's taluks, 0 elsewhere)."""
        if not hasattr(self, "_twd"):
            self._twd = {}
        if d not in self._twd:
            self._twd[d] = ck.taluk_shares(d)
        return self._twd[d]

    def _fill_harvests(self, year: int) -> None:
        for c in eco.CROPS:
            for s in range(1947, year + 2):
                if (c, s) not in self.hv:
                    self.hv[(c, s)] = eco.crop_outcome(c, s)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if world.v2(self.key, tick.label):
            return self._step_v2(world, tick)
        self._fill_harvests(tick.year)
        pop = world.get("population.total", self.key)
        try:
            mult = world.get("effects.import_cap_mult", self.key)
        except KeyError:
            mult = 1.0
        if tick.year >= 1952:                       # T-0068b: the ration size is a dated param (food.ration.share)
            try:
                self.fs.ration_share = float(world.param("food.ration.share", tick.label))
            except Exception:
                pass
        from . import infra as _if                          # D33 A-IF-16 (legacy path)
        _im = _if.read(world, tick.label, "import_cap", "infra.month")
        _cap = float(_im["import_cap_t"]) if _im else 60000.0
        food = eco.food_month(self.fs, tick.year, tick.month, pop, self.hv, import_cap_t=_cap * mult)
        world.put("agriculture.food", food, self.key)
        world.put("agriculture.stock_t", self.fs.stock_t, self.key)
        world.put("agriculture.harvests", {f"{c}-{s}": v for (c, s), v in self.hv.items()}, self.key)
        imports_t = float(food.get("imports_t", 0.0))
        cost_lakh = imports_t * landed_cost_lakh_per_tonne(tick.label)  # A-FB4, indexed to the rice price (T-0052)
        posts: list[dict] = rice_import_posts(tick.label, cost_lakh)
        return Result(
            indicators={
                "rice_stock_months": round(food["stock_months"], 2),
                "rice_imports_t": round(food["imports_t"]),
                "rice_open_market_premium": round(food["open_market_premium"], 3),
            },
            posts=posts,
        )

    def load_canon(self, world, tick: Tick, canon) -> Result:
        self._fill_harvests(tick.year)
        rec = canon.month(tick.label).record
        world.put("agriculture.food", rec["food"], self.key)
        world.put("agriculture.stock_t", rec["food"]["stock_t"], self.key)
        world.put("agriculture.harvests", {f"{c}-{s}": v for (c, s), v in self.hv.items()}, self.key)
        return Result()

    def handover(self, world, tick: Tick, canon) -> None:
        prev = prev_label(tick.label)
        rec = canon.month(prev).record
        self.fs = eco.FoodState()
        self.fs.stock_t = rec["food"]["stock_t"]

    def save(self, folder: Path) -> None:
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        data = {
            "stock_t": self.fs.stock_t,
            "ration_share": self.fs.ration_share,
            "rationing": self.fs.rationing,
            "imports_ytd_t": self.fs.imports_ytd_t,
        }
        data["ratio"] = [[d, y, mo, v] for (d, y, mo), v in self._ratio.items()]     # the rain history of the native seasons
        (folder / "fs.json").write_text(json.dumps(data, indent=2), encoding="utf-8")

    def load(self, folder: Path) -> None:
        folder = Path(folder)
        p = folder / "fs.json"
        if p.is_file():
            data = json.loads(p.read_text(encoding="utf-8"))
            self.fs = eco.FoodState(
                stock_t=data["stock_t"],
                ration_share=data["ration_share"],
                rationing=data["rationing"],
                imports_ytd_t=data["imports_ytd_t"],
            )
            self._ratio = {(d, int(y), int(mo)): float(v) for d, y, mo, v in data.get("ratio", [])}
