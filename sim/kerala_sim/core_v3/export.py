"""Build the v3 state from the approved 1961-12 World (BRIEF stage 1). Reads the saved World through the existing loader
(world.steer.load_world) and, for the 1961 monthly flows that the World does not keep, the run's months.json and indicators.csv.
Cell incomes and consumption are not stored by the World (only aggregates): they are reconstructed by raking (assumption V3-1)."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from .levers import Levers
from .state import (CLASSES, GOODS, INSTITUTIONS, INSTRUMENTS, N_BANDS, SECTORS, SETTLEMENTS,
                    Cells, Population, Sectors, V3State)

MAIN_RUNS = Path("C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/sim/runs")
RUN = "world-1961-01_1961-12-steer-s1961"


def load_world(runs_root: Path = MAIN_RUNS, run: str = RUN, cut: str | None = None):
    from kerala_sim.world import steer as S
    y1 = int(cut[:4]) + 1 if cut else 1962                                   # V3-73: the first simulated year after the cut
    st = S.validate({"year": y1, "seeds": {"canon": y1}, "start_from": f"{run}/world_approved", "reseed": True,
                     "clear_halt": True, "autonomy": {"autonomous": True}})
    return S.load_world(st, runs_root=Path(runs_root))


def rake(seed: np.ndarray, margins: list, iters: int = 300) -> np.ndarray:
    """Iterative proportional fitting of an ndarray to margins given as (axes to keep, target array)."""
    x = seed.astype(float).copy()
    for _ in range(iters):
        worst = 0.0
        for axes, tgt in margins:
            other = tuple(i for i in range(x.ndim) if i not in axes)
            cur = x.sum(axis=other)
            f = np.where(cur > 0, tgt / np.maximum(cur, 1e-300), 0.0)
            shape = [x.shape[i] if i in axes else 1 for i in range(x.ndim)]
            x = x * f.reshape(shape)
            worst = max(worst, float(np.max(np.abs(cur - tgt))))
        if worst < 1e-11 * max(1.0, x.sum()):
            break
    return x


def _bands(N: np.ndarray) -> np.ndarray:
    out = np.zeros((N.shape[0], N.shape[1], N_BANDS, N.shape[3], N.shape[4]))
    ages = np.arange(N.shape[2])
    for b in range(N_BANDS):
        sel = np.minimum(ages // 5, N_BANDS - 1) == b
        out[:, :, b] = N[:, :, sel].sum(axis=2)
    return out


def _ledger_positions(lg) -> np.ndarray:
    pos = np.zeros((len(INSTITUTIONS), len(INSTRUMENTS)))
    for inst, subs in lg._balances.items():
        for sub, ins in subs.items():
            for instr, v in ins.items():
                sign = 1.0 if lg._get_side(inst, sub, instr) == "asset" else -1.0
                pos[INSTITUTIONS.index(inst), INSTRUMENTS.index(instr)] += sign * float(v)
    return pos


def _flows_1961(run_dir: Path) -> dict:
    d = json.loads((run_dir / "months.json").read_text(encoding="utf-8"))
    out: dict = {}
    for lab, m in d.items():
        agg: dict = {}
        for p in m["posts"]:
            k = "|".join(str(p.get(x)) for x in ("kind", "frm", "to"))
            agg[k] = agg.get(k, 0.0) + float(p.get("amount_lakh", 0.0))
        out[lab] = agg
    series = {lab: float(d[lab]["indicators"]["econ_m_output_value_lakh"]) for lab in d}
    wage = {lab: float(d[lab]["indicators"]["econ_m_wage_lakh"]) for lab in d}
    return {"flows": out, "output_series": series, "wage_series": wage}


def _indicators(run_dir: Path) -> dict:
    rows = list(csv.DictReader(open(run_dir / "indicators.csv", encoding="utf-8")))
    return {r["period"]: r for r in rows}


def export_state(world=None, runs_root: Path = MAIN_RUNS, run: str | None = None, cut: str = "1961-12") -> V3State:
    """V3-73: `cut` is the cutover label (cuts.RUNS names the approved run); the flows are that run's year (months.json, indicators.csv).
    The marks keep their old names (flows_1961, output_series_1961, ...) so old pickles load: read them as "of the cut year"."""
    from kerala_sim.world.crosswalk import slot_division
    from .cuts import RUNS
    run = run or RUNS[cut]
    lv = Levers.load()
    SETTLEMENT_INCOME = np.array(lv.at("export.settlement_income", cut), float)     # V3-1
    PARTICIPATION = np.array(lv.at("export.participation", cut), float)             # V3-2
    EMP_PROPENSITY = np.array(lv.at("labour.emp_chance", cut), float)               # V3-3
    w = world or load_world(runs_root, run, cut=None if cut == "1961-12" else cut)
    run_dir = Path(runs_root) / run
    fl = _flows_1961(run_dir)
    ind = _indicators(run_dir)
    last = ind[cut]
    hh = w.by_key["households"]
    hm = w.state["households"]["month"]
    D, U, C, K = hh.D, hh.U, hh.C, hh.K

    # ---- population
    core = w.by_key["demography"].core
    pop = Population(div_of_slot=slot_division(1961).astype(int), n=_bands(np.asarray(core.N, float)),
                     births_ytd=float(w.state["demography"]["vitals"]["births_ytd"]),
                     deaths_ytd=float(w.state["demography"]["vitals"]["deaths_ytd"]))

    # ---- cells
    n3 = np.zeros((D, U, C))
    n_slot = core.N.sum(axis=(2, 3))
    for d in range(D):
        n3[d] = n_slot[pop.div_of_slot == d].sum(axis=0)
    cs = np.asarray(hh.cs, float)
    P = n3[..., None] * cs
    inc_total = float(hm["income_lakh"])
    cls_p, div_p, com_p = P.sum(axis=(0, 1, 2)), P.sum(axis=(1, 2, 3)), P.sum(axis=(0, 1, 3))
    t_cls = np.array(hm["income_head_by_class"]) * cls_p
    t_div = np.array(hm["income_head_by_division"]) * div_p
    t_com = np.array(hm["income_head_by_community"]) * com_p
    t_cls, t_div, t_com = (t * inc_total / t.sum() for t in (t_cls, t_div, t_com))
    seed = P * SETTLEMENT_INCOME[None, :, None, None]
    net = rake(seed, [((3,), t_cls), ((0,), t_div), ((2,), t_com)])
    if "direct_tax_by_class_lakh" in hm:
        tax_k = np.array(hm["direct_tax_by_class_lakh"], float)
    else:                                                    # V3-73 (estimate): no class split in the World (the 1960-12 cut): the 1961-12 shares x the month's flow
        d_tax = sum(v for k, v in fl["flows"][cut].items() if k.startswith("tax:direct|"))
        tax_k = np.array(lv.at("export.direct_tax_class_share", cut), float) * d_tax
    cls_net = net.sum(axis=(0, 1, 2))
    tax = net * (tax_k / np.maximum(cls_net, 1e-300))[None, None, None, :]
    gross = net + tax
    sav_total = inc_total - float(hm["consumption_lakh"])
    sr = np.array(w.state["households"]["c1"]["saving_rate_by_class"], float)
    sav = net * sr[None, None, None, :]
    sav *= sav_total / sav.sum()
    cons = net - sav
    lab = w.state["labour"]["month"]
    lf_total, emp_total = float(lab["labour_force_k"]) * 1e3, float(lab["employed_k"]) * 1e3
    lf = P * PARTICIPATION[None, None, None, :]
    lf *= lf_total / lf.sum()
    emp = lf * EMP_PROPENSITY[None, None, None, :]
    emp *= emp_total / emp.sum()
    emp = np.minimum(emp, lf)
    emp *= emp_total / emp.sum()
    cells = Cells(cs=cs, persons=P, income=net, gross=gross, tax=tax, cons=cons, deposits=np.asarray(hh.dep, float).copy(),
                  exp_income=net.copy(), labour_force=lf, employed=emp, unemployed=lf - emp)

    # ---- sectors
    sm = w.state["econ_m"]["sector_month"]["sectors"]
    g = lambda key: np.array([float(sm[s][key]) for s in SECTORS])
    out, util = g("value_lakh"), g("utilisation")
    emp_s = np.array(w.by_key["labour"].emp_sector, float)
    sec = Sectors(output=out, cap=out / np.maximum(util, 1e-9), util=util, price=np.ones(len(SECTORS)), wage_bill=g("wage_lakh"),
                  surplus=g("surplus_lakh"), employment=emp_s, export=g("export_lakh"), inventory=0.2 * out)

    # ---- ledger and monetary scalars
    lg = w.by_key["ledger"].ledger
    pos = _ledger_positions(lg)
    sums = w.state["finance"]["banks"]["sums"]
    ms = w.by_key["money"].ms
    rb = w.state["rbk"]["sheet"]
    gb = w.state["government"]["budget"]
    sc = {
        "cpi": float(w.state["money"]["month"]["cpi_kerala"]), "wpi_india": float(w.state["money"]["month"]["wpi_india"]),
        "bank_rate": float(ms.bank_rate), "lending_rate": float(w.state["money"]["credit"]["lending_rate"]),
        "peg": float(w.state["money"]["month"]["peg_inr_per_krs"]),
        "bank_capital": float(sums["capital"]), "bank_bad": float(sums["bad"]),
        "imports_hist": [float(x) for x in w.by_key["rbk"].imports_hist],
        "ration_price": float(gb["ration"]["issue_price"]), "ration_qty_t": float(gb["ration"]["quantity_t_month"]),
        "year_gdp_lakh": float(w.state["econ"]["year"]["gdp_crore"]) * 100.0,
        "rain_ratio": float(w.state["climate"]["month"]["ratio"]),
        "export_price_rel": {k: float(last[f"export_price_rel_{k}"]) for k in ("rubber", "pepper", "tea")},
        "rice_stock_months": float(last["rice_stock_months"]),
        "unemployment_pct": float(last["labour_unemployment_pct"]),
    }
    st = V3State(label=cut, pop=pop, cells=cells, sec=sec, ledger_pos=pos, sc=sc)
    st.bank_nonfin = sc["bank_capital"] - float(pos[INSTITUTIONS.index("bank")].sum())
    # ---- the World's values at the cutover (round trip and cutover checks)
    imp = w.state["imports"]["month"]
    wanted = ("cpi_1939_100", "hh_poverty_pct", "labour_unemployment_pct", "rbk_cover_months", "ledger_rbk_reserves_lakh",
              "bank_loans_lakh", "hh_money_lakh")
    st.marks = {
        "pop_total": float(core.N.sum()), "income_lakh": inc_total, "consumption_lakh": float(hm["consumption_lakh"]),
        "income_head_by_class": list(hm["income_head_by_class"]), "income_head_by_division": list(hm["income_head_by_division"]),
        "income_head_by_community": list(hm["income_head_by_community"]), "hh_money_lakh": float(hh.dep.sum()),
        "poverty_pct": float(hm["poverty_pct"]), "unemployment_rate": float(lab["unemployment_rate"]),
        "labour_force": lf_total, "employed": emp_total, "cpi": sc["cpi"], "reserves_lakh": float(rb["reserves_lakh"]),
        "cover_months": float(rb["cover_months"]), "notes_lakh": float(rb["notes_lakh"]), "gdp_year_lakh": sc["year_gdp_lakh"],
        "output_month_lakh": float(out.sum()), "output_series_1961": fl["output_series"], "wage_series_1961": fl["wage_series"],
        "ledger_pos": pos.copy(), "imports_lakh": float(rb["imports_lakh"]), "exports_lakh": float(w.state["econ_m"]["exports"]["total_lakh"]),
        "imports_goods": {k: float(v) for k, v in imp["goods_lakh"].items()}, "imports_goods_total": float(imp["total_lakh"]),
        "indicators_1961": {lab_: {k: r[k] for k in wanted if k in r} for lab_, r in ind.items()},
        "flows_1961": fl["flows"], "budget_heads": dict(gb["heads"]), "budget_revenue_lakh": float(gb["revenue_lakh"]),
        "annual_plan_cap": float(gb["annual_plan"]["cap"]), "annual_plan_by_head": dict(gb["annual_plan"]["by_head"]),
        "financing_mix": dict(gb["financing"]["mix"]), "tax_levers": dict(w.by_key["tax"].priced),
        "sigma_class": [float(hh.cfg["sigma"][k]) for k in CLASSES], "beta_class": [float(hh.cfg["beta"][k]) for k in CLASSES],
        "tax_yield_annual": {k: float(v) for k, v in w.by_key["tax"].calibration["yield_lakh"].items()},
        "gamma": [float(hh.cfg["gamma_1960"][g_]) * float(hh.cfg["price_1952_to_1960"]) for g_ in GOODS],
        "settlement_price": [float(hh.cfg["settlement_price"][u]) for u in SETTLEMENTS], "goods_to_sector": hh.cfg["goods_to_sector"],
        "export_lines": {k: float(v["lakh"]) for k, v in w.state["econ_m"]["exports"]["lines"].items()},
        "cut_label": cut,
    }
    return st
