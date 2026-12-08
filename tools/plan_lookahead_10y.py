"""Ten-year look-ahead of the Third Plan's size from the approved 1962 state (Core v3 with the Rust engine, mode 2).

Usage (from sim/, PYTHONPATH=.):  python ../tools/plan_lookahead_10y.py VARIANT OUT.json [YEARS]
Variants: size1, size2, size3, size4 (plan.next.size from 1963-08), struct2 (size 2 plus the structural levers the bridge can
reach today: the free-trade zone, the tax holiday, a development bank and the Malaysia-type export path from 1964-01).
Each variant is one possible future with shocks off and normal rain; it writes nothing into the runs folder.
"""
import json
import os
import pickle
import sys
import time
from pathlib import Path

import kerala_sim.core_v3.year as Y                     # puts the Rust module on the path
import kerala_sim.core_v3.econ_rs_core as E
from kerala_sim.core_v3 import econ_rs_bridge as B

CAP_SHARE = {"rs:construction.plan_capital_share": [("1963-08", 0.7)], "rs:soe.auto_infra_on": [("1963-08", 1.0)]}
FACTORIES = {"soe.capex_inject.kseb_power": [("1963-08", 40.0), ("1968-08", 0.0)],
             "soe.capex_inject.alupuram_smelter": [("1963-08", 15.0), ("1968-08", 0.0)],
             "soe.capex_inject.modern_mfg_pool": [("1963-08", 40.0), ("1968-08", 0.0)],
             "soe.capex_inject.cochin_port_trust": [("1963-08", 10.0), ("1968-08", 0.0)],
             **{f"mfg.avail.{r}": [("1964-01", 1.0)] for r in ("fact_fertiliser_chem", "rubber_tyre_plant", "travancore_tio2_plant",
                "walayar_cement_kiln", "coir_defibering_power", "cashew_steam_drum", "telk_transformers", "metal_fab_workshop")}}
TFP = {"rs:prod.tfp.mfg": [("1965-01", 1.05), ("1967-01", 1.10), ("1969-01", 1.15), ("1971-01", 1.20)],
       "rs:prod.tfp.utilities": [("1965-01", 1.05), ("1967-01", 1.10), ("1969-01", 1.15), ("1971-01", 1.20)],
       "rs:prod.tfp.agri": [("1965-01", 1.025), ("1967-01", 1.05), ("1969-01", 1.075), ("1971-01", 1.10)],
       "rs:prod.tfp.services": [("1965-01", 1.025), ("1967-01", 1.05), ("1969-01", 1.075), ("1971-01", 1.10)]}
RS_BASE = {"construction.plan_capital_share": -1.0, "soe.auto_infra_on": 0.0}

def _pkg(share, alloc, mon, sales, pit, pf, bank_rate, slr, dfi, test, directed, aid, cons, crawl_k, regime, tariff, tech, train, ftz, paths, avail, ppp=-1.0):
    """The design's section 5 lever table for one Third Plan package (effective 1963-08 unless a list gives dates). alloc: power hydro,
    thermal, irrigation, roads, ports, fertiliser, factories, schools, hospitals. Not set: trade.export_subsidy.mfg (no lever in the engine)."""
    d = {"plan.target_gdp_share": share, "plan.monetise_cap_gdp": mon, "tax.sales.rate": f"+{sales}", "tax.pit_scale": pit,
         "finance.pf_rate": pf, "rbk.bank_rate": bank_rate, "bank.slr": slr, "credit.dfi.lakh_pa": dfi, "dfi.export_test_on": test,
         "bank.directed_weight.modern_mfg": directed, "aid_mult": aid, "bop.consortium.on": 1.0, "bop.consortium_gdp_share": cons,
         "fx.rs_regime": regime, "fx.crawl_cover_k": crawl_k, "import.tariff_default": tariff, "tech.licence_open": tech,
         "labour.train_scale": train, "fdi.ftz": ftz, "era.gate_on": 1.0, "fx.crawl_ppp_weight": ppp}
    for k, a in zip(("power_hydro", "power_thermal", "irrigation", "roads_transport", "ports", "fertiliser_chem", "public_factories",
                     "schools", "hospitals"), alloc):
        d[f"plan.alloc.{k}"] = a
    for k in paths:
        d[f"mfg.path.{k}"] = paths[k]
    for k in avail:
        d[f"mfg.avail.{k}"] = 1.0
    return d


LIGHT = ("telk_transformers", "metal_fab_workshop", "rubber_tyre_plant")
HEAVY = ("fact_fertiliser_chem", "alupuram_smelter", "walayar_cement_kiln", "travancore_tio2_plant", "electric_arc_steel")
PKGS = {
    "pkg_a": _pkg(0.080, (0.14, 0.12, 0.14, 0.18, 0.06, 0.06, 0.08, 0.13, 0.09), 0.012, 0.015, 1.20, [("1963-08", 0.12), ("1964-01", 0.15)],
                  0.055, 0.25, 600.0, 1.0, 0.25, 1.8, 0.015, 0.015, 1.0, 0.20, 0.85, 1.8, [("1966-01", 1.0)],
                  {"malaysia_1960s": 1.0, "malaysia": [("1972-01", 1.0)]}, LIGHT, ppp=0.80),
    "pkg_b": _pkg(0.105, (0.12, 0.16, 0.10, 0.16, 0.06, 0.10, 0.14, 0.09, 0.07), 0.020, 0.030, 1.40, [("1963-08", 0.16), ("1966-01", 0.20)],
                  0.075, 0.22, 1500.0, 1.0, 0.45, 2.8, 0.030, 0.025, 1.0, 0.25, 1.0, 2.5, [("1966-01", 1.0)],
                  {"malaysia_1960s": 1.0, "malaysia": [("1972-01", 1.0)], "korea_hci": [("1973-01", 1.0)]}, LIGHT + HEAVY, ppp=0.80),
    "pkg_c": _pkg(0.100, (0.22, 0.04, 0.14, 0.10, 0.04, 0.12, 0.22, 0.07, 0.05), 0.035, 0.010, 1.15, 0.08,
                  0.045, 0.35, 400.0, 0.0, 0.15, 1.5, 0.010, 0.0, 0.0, 0.45, 0.20, 1.0, 0.0, {}, HEAVY),
}

VARIANTS = {
    **PKGS,
    "base": {},                                   # no change: the start state's own levers (1965 builds wave 3)
    # 1965 builds wave 3: the pro-growth road from the approved 1964-12 state (section 7-8 of GROWTH-STRUCTURE-VS-ASIA, dated 1965-01; not canon).
    "fast65": {k: [("1965-01", v)] for k, v in {
        "export.fund_gap": 1.0, "export.book_wide": 1.0, "export.book_kerala": 1.0, "credit.export_rate": 0.03, "credit.export_lc": 0.5,
        "tfp.learn_on": 1.0, "firms.pool_payout": 0.35, "labour.index_scale": 0.6, "tfp.trade_scale": 0.2, "labour.factory_entry": 1.0,
        "credit.max_growth": 0.27, "hh.save_ext_on": 1.0, "mfg.path.korea_1960s": 1.0, "mfg.path.kerala_marine_spice_1960s": 1.0}.items()},
    # 1965 builds wave 3: the growth road = fast65 at the default pool payout, with import absorption (A3), the mutual guarantee and the
    # wage guard (A1). Policy levers, for the year proposal; not canon.
    "road65": {k: [("1965-01", v)] for k, v in {
        "export.fund_gap": 1.0, "export.book_wide": 1.0, "export.book_kerala": 1.0, "credit.export_rate": 0.03, "credit.export_lc": 0.5,
        "tfp.learn_on": 1.0, "labour.index_scale": 0.6, "tfp.trade_scale": 0.2, "labour.factory_entry": 1.0,
        "credit.max_growth": 0.22, "hh.save_ext_on": 1.0, "mfg.path.korea_1960s": 1.0, "mfg.path.kerala_marine_spice_1960s": 1.0,
        "fx.absorb_on": 1.0, "fx.import_target_share": 0.28, "fx.absorb_credit": 0.08, "credit.mutual_guar": 0.3,
        "labour.wage_guard": 0.02, "construction.mob_advance": 0.2, "construction.mason_flow": 0.025}.items()},
    "size1": {"plan.next.size": 1.0},
    "size1.5": {"plan.next.size": 1.5},
    "size2": {"plan.next.size": 2.0},
    "size3": {"plan.next.size": 3.0},
    "size4": {"plan.next.size": 4.0},
    "size2_aid2": {"plan.next.size": 2.0, "aid_mult": 2.0},
    "size2_aid3": {"plan.next.size": 2.0, "aid_mult": 3.0},
    "size3_aid4": {"plan.next.size": 3.0, "aid_mult": 4.0},
    # Capacity probes (2026-12-06, placeholders, not designs): "rs:<Rust lever>" is a dated schedule [(from, value), ...] sent straight to
    # the Rust engine through a temporary LEVER_MAP row; "soe.capex_inject.<company>" puts Rs lakh a month of public capital into a company.
    "cap_share": {"plan.next.size": 1.0, **CAP_SHARE},
    "factories": {"plan.next.size": 1.0, **FACTORIES},
    "tfp": {"plan.next.size": 1.0, **TFP},
    "all_1.0": {"plan.next.size": 1.0, **CAP_SHARE, **FACTORIES, **TFP},
    "all_1.5_aid2": {"plan.next.size": 1.5, "aid_mult": 2.0, **CAP_SHARE, **FACTORIES, **TFP},
    # 1963 builds W2 tests (design 6.2): T2 a financed Plan, T3 a monetised one. Dated from 1963-08.
    "t2": {"plan.target_gdp_share": 0.09, "tax.sales.rate": "+0.02", "aid_mult": 2.0, "finance.pf_rate": 0.14},
    "t3": {"plan.target_gdp_share": 0.09, "plan.monetise_cap_gdp": 0.04},
    # W4 tests (design 6.2), one lever group each on the Second Plan's size (size 1.0), from 1963-01.
    "t4": {"plan.next.size": 1.0, "credit.dfi.lakh_pa": "+1000", "dfi.export_test_on": 1.0, "mfg.path.malaysia_1960s": 1.0},
    "t5": {"plan.next.size": 1.0, "credit.dfi.lakh_pa": "+1000", "dfi.export_test_on": 0.0, "mfg.path.malaysia_1960s": 1.0},
    "t6": {"plan.next.size": 1.0, "tech.licence_open": 1.0, "labour.train_scale": 2.5, "tfp.edu_scale": 1.2},
    "t7": {"plan.next.size": 1.0, "fx.rs_regime": 1.0},
    "size4_imf": {"plan.next.size": 4.0, "bop.imf_standby.on": 1.0},
    "size4_cons": {"plan.next.size": 4.0, "bop.consortium.on": 1.0},
    "struct2": {"plan.next.size": 2.0, "fdi.ftz": 1.0, "fdi.tax_holiday": 1.0, "credit.dfi.lakh_pa": "+300", "mfg.path.malaysia": 1.0},
}

KEYS = ("nominal_gdp", "real_gdp", "export_value", "import_value", "fiscal_revenue", "fiscal_expenditure", "fiscal_balance",
        "plan_purchases", "public_debt", "ext_debt", "fdi_disbursed", "investment", "plan_project_grants", "plan_effective", "plan_rho_fin",
        "plan_mw_added", "plan_irrigated_ha_added", "plan_road_km_added", "plan_port_kt_added", "plan_school_seats_added",
        "plan_hospital_beds_added", "plan_commissioned_real", "pf_fund", "monetised_this_month", "bop_imf_drawn", "bop_consortium_drawn",
        "fx_rate", "fx_reserves", "ext_aid_grant", "ext_aid_loan", "ext_debt_service", "sterilised", "bank_rate", "port_ratio",
        "export_book_orders", "import_struct_food", "import_struct_int", "import_struct_cap", "plan_fx_import", "ext_short_debt", "ext_prepaid",
        "ext_prepaid_short", "ext_prepaid_conc", "pf_withdrawn", "cover_surplus_flag", "tfp_growth", "export_subsidy_paid", "export_pioneers", "export_pull_capex",
        # A11/A9 (2026-12-07): the poverty measure v2 and the household accounts for the growth-to-consumption audit
        "cpi", "poverty_headcount", "poverty_headline", "poverty_annual_hcr", "poverty_annual_gap", "poverty_monthly_unadj_hcr",
        "poverty_basket_index", "consumption_gini_total", "mean_sol", "saving_rate", "hh_wage_income", "hh_property_income", "rev_hh_tax",
        "rev_sales_tax", "gov_inkind_paid")


def main(variant, out, years=10):
    pkl = Path(os.environ.get("KSIM_LA_PKL", "runs/v3-approved/1962-12/sim.pkl"))   # a halt snapshot instead (2026-12-06, the 1963 June card)
    sim = pickle.loads(pkl.read_bytes())
    Y.sync_levers(sim)                                    # levers added to the yaml after the approved state was pickled (1963 builds)
    base, _, extra = variant.partition("+")      # "pkg_a+fx.crawl_cover_k=0.5,bop.consortium.on=0" adds levers to a variant (from 1963-08)
    spec = dict(VARIANTS[base])
    froms = {}                                    # "key@1963-01=val" dates an added lever (default 1963-08)
    sub = 0.0                                     # "sub10": a 10% export subsidy on light manufactures (modern_mfg) and marine goods (fisheries)
    for kv in filter(None, extra.split(",")):
        if kv.startswith("sub") and "=" not in kv:
            sub = int(kv[3:]) / 100.0
            continue
        k, _, x = kv.partition("=")
        k, _, at = k.partition("@")
        spec[k] = float(x)
        if at:
            froms[k] = at
    extra_keys = {kv.partition("=")[0].partition("@")[0] for kv in filter(None, extra.split(",")) if "=" in kv}
    if "gov.flag_only" not in spec and "gov.flag_only" not in extra_keys:
        # V3-395 (A27) makes the Government's adoptions flags from 1964-01 (the user decides). A look-ahead has no user at the halts, so it stands in for one who
        # accepts what the Government proposes (tax steps, wage floors, ration steps), as the old auto path did: otherwise the tax steps that financed package
        # (a)'s prepayments never happen (T7: debt at 90% of its peak by 1970, not 77%). Pass `+gov.flag_only=1` to see the flags-only path.
        sim.levers.set("gov.flag_only", 0, "1964-01")
    if sub > 0:
        vec = [0.0] * 13
        vec[4] = vec[7] = sub                     # fisheries, modern_mfg (the 13 v3 sectors)
        sim.levers.set("export.subsidy", vec, "1963-08")
    for name, v in spec.items():
        if name == "aid_mult":                    # Western project credit: aid.scale times v from 1963-08, its later dated steps kept
            a = sim.levers.t["aid.scale"]
            a["changes"] = [{"from": "1963-08", "value": float(sim.L("aid.scale", "1963-07")) * v}] +                 [{**c, "value": float(c["value"]) * v} for c in a["changes"] if c["from"] > "1963-08"]
            continue
        if name.startswith("rs:"):
            rs = name[3:]
            B.LEVER_MAP.append((f"rs.{rs}", rs, "set"))
            sim.levers.t[f"rs.{rs}"] = {"value": RS_BASE.get(rs, 1.0), "changes": [{"from": f, "value": x} for f, x in v],
                                        "note": "probe only"}
            continue
        if name not in sim.levers.t:
            B.ensure_lever(sim.levers, name)
        if isinstance(v, list):
            for f, x in v:
                sim.levers.set(name, x, f)
            continue
        frm = froms.get(name) or "1963-08" if base.startswith("pkg_") or bool(extra) else "1964-01" if name.startswith("mfg.") else ("1963-08" if name.startswith(("plan.", "finance.pf", "tax.")) else "1963-01")
        if isinstance(v, str):
            v = float(sim.L(name, sim.state.label) or 0.0) + float(v)    # relative to the start state's month (1962-12 for the approved year)
        sim.levers.set(name, v, frm)
        if name in extra_keys:                    # an override from `frm` replaces the package's later dated steps of that lever
            sim.levers.t[name]["changes"] = [c for c in sim.levers.t[name]["changes"] if c["from"] <= frm]
    cap = []
    orig = E._write

    def w(s, eng, o):
        cap.append({k: (float(o[k]) if k in o and o[k] is not None and not hasattr(o[k], "__len__") else None) for k in KEYS}
                   | {"cons_sum": float(sum(o.get("cell_consumption", []))), "sav_sum": float(sum(o.get("cell_saving", []))),
                      "poverty_line_rs": [float(x) for x in o.get("poverty_line_rs", [])],
                      "sector_real": [float(x) for x in o.get("sector_output_real", [])], "credit_routes": [float(x) for x in o.get("credit_routes", [])], "licence": [float(x) for x in o.get("fx_licence", [])]})
        return orig(s, eng, o)
    E._write = w
    rows, t0 = [], time.time()
    for i in range(12 * years):
        r = sim.step()
        m = sim.m
        ex = (m.get("annual_rs") or {})
        rows.append({"label": sim.state.label, "gdp": r.get("gdp"), "cpi": r.get("cpi"), "unemp": r.get("unemployment"),
                     "poverty": r.get("poverty"), "cover": r.get("cover"), "loans": r.get("loans"),
                     "pop": r.get("pop"), "approval": r.get("approval"), "real_gdp_idx": ex.get("real_gdp_index"),
                     "gini": ex.get("gini_between_cells"), "ca": ex.get("current_account_lakh"), **cap[-1],
                     "remit": float(m["income_sources"][3]) if m.get("income_sources") is not None else None,
                     "w_pub": float((m.get("econ_rs_input") or {}).get("public_wage_bill") or 0.0)})
        if i % 12 == 11:
            print(variant, sim.state.label, f"{time.time() - t0:.0f}s", flush=True)
            Path(out).write_text(json.dumps(rows))
    Path(out).write_text(json.dumps(rows))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 10)
