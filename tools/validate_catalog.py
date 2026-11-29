"""Checks every TOML file in rust/kerala_econ/config/kerala_full. Exit code 0 = clean.

python tools/validate_catalog.py [directory]
"""
import math
import sys
try:
    import tomllib
except ModuleNotFoundError:  # Python before 3.11
    import tomli as tomllib
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[1] / "rust" / "kerala_econ" / "config" / "kerala_full"
FILES = ["engine", "sectors", "labour_groups", "goods", "recipes", "construction", "sol_consumption", "world",
         "companies", "banks", "policy_levers"]
FX_CLASSES = {"food_essential", "intermediate", "capital_machinery", "consumer", "luxury", "energy_fuel",
              "service_export"}
TOL = 1e-6

errors = []
warnings = []


def check(ok, message):
    if not ok:
        errors.append(message)


def warn(ok, message):
    if not ok:
        warnings.append(message)


def unit_sum(values, what):
    total = sum(values)
    check(abs(total - 1.0) <= TOL, f"{what}: sums to {total:.6f}")


def unique(items, what, key="id"):
    ids = [x[key] for x in items]
    for i in sorted({i for i in ids if ids.count(i) > 1}):
        errors.append(f"{what}: duplicate id {i}")
    return {x[key]: x for x in items}


def finite(node, where):
    if isinstance(node, dict):
        for k, v in node.items():
            finite(v, f"{where}.{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            finite(v, f"{where}[{i}]")
    elif isinstance(node, float):
        check(math.isfinite(node), f"{where}: not finite")


def positive(row, keys, what, strict=True):
    for k in keys:
        v = row.get(k)
        check(v is not None and (v > 0 if strict else v >= 0), f"{what}: {k} = {v}")


def share(row, keys, what):
    for k in keys:
        v = row.get(k)
        check(v is not None and 0 <= v <= 1, f"{what}: {k} = {v} is not in [0, 1]")


def main(directory):
    cfg = {}
    for name in FILES:
        path = directory / f"{name}.toml"
        try:
            cfg[name] = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as e:
            errors.append(f"{path.name}: {e}")
    # Engine-side files, not research tables: the cells and overlay (hand-written), taluks (tools/gen_taluks.py) and the
    # cutover targets (tools/export_econ_rs_cutover.py).
    engine_side = {"cells", "overlay", "taluks", "cutover_1961"}
    extra = {p.stem for p in directory.glob("*.toml")} - set(FILES) - engine_side
    check(not extra, f"unchecked TOML files: {sorted(extra)}")
    if errors:
        return
    finite(cfg, "config")

    eras = cfg["engine"]["catalog"]["eras"]
    base = cfg["engine"]["catalog"]["base_era"]
    check(base in eras and len(set(eras)) == len(eras), "engine.catalog: eras")

    def era(row, what):
        e = row.get("era_unlock")
        check(e in eras, f"{what}: era_unlock {e}")
        return eras.index(e) if e in eras else 0

    # Goods and sectors.
    goods = unique(cfg["goods"]["good"], "goods")
    sectors = unique(cfg["sectors"]["sector"], "sectors")
    names = cfg["sectors"]["sector_registry"]["legacy_13_names"]
    check(len(names) == 13, "legacy_13_names needs 13 names")
    listed = []
    for sid, s in sectors.items():
        check(0 <= s["legacy_13_sector"] < 13, f"sector {sid}: legacy sector")
        for g in s["goods"]:
            listed.append(g)
            check(g in goods and goods[g]["sector_id"] == sid, f"sector {sid}: member {g}")
    check(sorted(listed) == sorted(goods), "every good must be listed in exactly one sector")
    for gid, g in goods.items():
        what = f"good {gid}"
        s = sectors.get(g["sector_id"])
        check(s is not None, f"{what}: unknown sector {g['sector_id']}")
        check(s is None or s["legacy_13_sector"] == g["legacy_13_sector"], f"{what}: legacy sector differs")
        positive(g, ["base_price", "cet_omega", "armington_sigma"], what)
        share(g, ["spoilage_rate_mo", "port_intensity"], what)
        check(g["spatial_clear"] in ("local", "state"), f"{what}: spatial_clear")
        check(g["fx_class"] in FX_CLASSES, f"{what}: fx_class {g['fx_class']}")
        era(g, what)
    for sid, s in unique(cfg["sectors"]["service_structure"], "service_structure").items():
        check(sid in goods, f"service_structure {sid}: unknown good")
        unit_sum([s["intermediate_share"], s["final_share"]], f"service {sid} demand split")
        share(s, ["export_share_1961", "export_share_late"], f"service {sid}")

    # Labour.
    labour = unique(cfg["labour_groups"]["labour_division"], "labour")
    unit_sum([x["share_1961"] for x in labour.values()], "labour 1961 shares")
    for lid, x in labour.items():
        positive(x, ["share_1961", "lfpr0", "wage_rel"], f"labour {lid}")
        share(x, ["lfpr0", "gulf_propensity", "union_baseline", "edu_queue_spillover", "attrition_annual"],
              f"labour {lid}")
    for e in cfg["labour_groups"]["mobility_edge"]:
        what = f"mobility {e['from_id']}->{e['to_id']}"
        check(e["from_id"] in labour and e["to_id"] in labour, f"{what}: unknown division")
        positive(e, ["lag_months", "wage_prem_elast", "max_flow_mo"], what)

    # Levers.
    levers = cfg["policy_levers"]["levers"]

    # Recipes.
    recipes = unique(cfg["recipes"]["recipe"], "recipes")
    producers = {}
    for rid, r in recipes.items():
        what = f"recipe {rid}"
        outputs = [r["output_good"]] + [b["good"] for b in r["by_products"]]
        used = [i["good"] for i in r["leontief_inputs"]] + [o for c in r["ces_groups"] for o in c["options"]]
        for g in outputs + used:
            check(g in goods, f"{what}: unknown good {g}")
        for g in outputs:
            producers.setdefault(g, []).append(r)
        check(r["mode"] in ("supply_led", "demand_led"), f"{what}: mode")
        unit_sum([i["share"] for i in r["leontief_inputs"]] + [c["total_share"] for c in r["ces_groups"]]
                 + [r["labour_cost_share"], r["markup_base"]], f"{what} cost + labour + markup")
        unit_sum(r["labour_mix"].values(), f"{what} labour mix")
        for lid, v in r["labour_mix"].items():
            check(lid in labour and v > 0, f"{what}: labour mix {lid}")
        for i in r["leontief_inputs"]:
            positive(i, ["share"], what)
        for b in r["by_products"]:
            positive(b, ["qty"], what)
        for c in r["ces_groups"]:
            positive(c, ["total_share", "sigma"], what)
            check(len(c["options"]) >= 2 and len(set(c["options"])) == len(c["options"]), f"{what}: CES options")
        positive(r, ["icor", "build_months", "labour_cost_share", "depreciation_annual"], what)
        positive(r, ["markup_base", "rain_elasticity"], what, strict=False)
        share(r, ["fx_capex_share", "depreciation_annual", "markup_base", "rain_elasticity"], what)
        check(isinstance(r["shed_rank"], int) and r["shed_rank"] >= 0, f"{what}: shed_rank")
        for k in ("tfp_lever", "mat_eff_lever", "en_eff_lever"):
            check(r[k] in levers, f"{what}: unknown lever {r[k]}")
        era(r, what)
        for p in r.get("readiness_prerequisites", []):
            check(p in recipes, f"{what}: unknown prerequisite {p}")
    for gid in goods:
        check(gid in producers or goods[gid]["importable"], f"good {gid}: no recipe and not importable")

    def era_of(row):
        return eras.index(row["era_unlock"]) if row["era_unlock"] in eras else 0

    def available(g, e):
        """A recipe of era `e` can get good `g`: made by an unlocked recipe, or an unlocked import."""
        if g not in goods:
            return False
        imported = goods[g]["importable"] and era_of(goods[g]) <= e
        return imported or any(era_of(p) <= e for p in producers.get(g, []))

    for rid, r in recipes.items():
        e = era_of(r)
        for i in r["leontief_inputs"]:
            check(available(i["good"], e), f"recipe {rid}: input {i['good']} is locked in {eras[e]}")
        for c in r["ces_groups"]:
            check(any(available(o, e) for o in c["options"]), f"recipe {rid}: CES {c['name']} is locked")
        check(era_of(goods[r["output_good"]]) <= e, f"recipe {rid}: output unlocks after the recipe")

    # Cold start in every era: a storable good can open with stock; an unstorable one must be producible from
    # goods that already are. Imports do not count: every unstorable import still needs home port services.
    for e, label in enumerate(eras):
        ready = {g for g, x in goods.items() if x["storable"]}
        while True:
            new = {
                r["output_good"] for r in recipes.values()
                if era_of(r) <= e and r["output_good"] not in ready
                and all(i["good"] in ready for i in r["leontief_inputs"])
                and all(any(o in ready for o in c["options"]) for c in r["ces_groups"])
            }
            if not new:
                break
            ready |= new
        stuck = sorted(g for g in goods if g not in ready and any(era_of(p) <= e for p in producers.get(g, [])))
        check(not stuck, f"era {label}: unstorable goods deadlock from zero stock: {stuck}")

    # Construction.
    for aid, a in unique(cfg["construction"]["archetype"], "construction").items():
        what = f"archetype {aid}"
        unit_sum([a["cost_share_materials"], a["cost_share_labour"], a["cost_share_design_prof_services"]],
                 f"{what} cost shares")
        unit_sum(a["materials_bom"].values(), f"{what} materials")
        unit_sum(a["labour_crew"].values(), f"{what} crew")
        for g, v in a["materials_bom"].items():
            check(g in goods and v > 0, f"{what}: material {g}")
        for lid, v in a["labour_crew"].items():
            check(lid in labour and v > 0, f"{what}: crew {lid}")
        positive(a, ["build_months", "depreciation_annual", "cost_share_materials", "cost_share_labour"], what)
        share(a, ["fx_share", "depreciation_annual"], what)

    # Consumption.
    sol = cfg["sol_consumption"]
    needs = unique(sol["need_mapping"], "needs", key="need")
    tiers = sol["sol_tier"]
    check(all(b["sol"] > a["sol"] for a, b in zip(tiers, tiers[1:])), "sol tiers must ascend")
    for t in tiers:
        shares = {k: v for k, v in t.items() if k != "sol"}
        check(set(shares) == set(needs), f"sol tier {t['sol']}: needs differ from the mapping")
        unit_sum(shares.values(), f"sol tier {t['sol']}")
        check(all(v > 0 for v in shares.values()), f"sol tier {t['sol']}: shares must be positive")
    for nid, n in needs.items():
        positive(n, ["sigma"], f"need {nid}")
        unit_sum([i["weight"] for i in n["items"]], f"need {nid} weights")
        for i in n["items"]:
            check(i["id"] in goods and i["weight"] > 0, f"need {nid}: item {i['id']}")
        check(any(available(i["id"], eras.index(base)) for i in n["items"]), f"need {nid}: nothing in {base}")
    ration = sol["ration"]
    check(ration["need"] in needs and ration["ration_good"] in [i["id"] for i in needs[ration["need"]]["items"]],
          "ration need or good")

    # World.
    world = cfg["world"]
    regions = unique(world["region"], "regions")
    tradables = unique(world["tradable"], "tradables", key="good_id")
    for gid, t in tradables.items():
        what = f"tradable {gid}"
        check(gid in goods, f"{what}: unknown good")
        for key in ("demand_regions", "rival_supply_regions"):
            check(set(t[key]) == set(regions), f"{what}: {key} regions")
            unit_sum(t[key].values(), f"{what} {key}")
            check(all(v >= 0 for v in t[key].values()), f"{what}: negative weight")
        positive(t, ["eps_d", "eps_s", "rival_lag_months"], what)
        share(t, ["kerala_share0", "synthetic_subst_annual"], what)
        # AUDIT_LOG F-7: rival supply of a fuel or mineral is never where its buyers are.
        g = goods.get(gid, {})
        mineral = g.get("fx_class") == "energy_fuel" or str(g.get("sector_id", "")).startswith("B")
        warn(not (mineral and t["rival_supply_regions"] == t["demand_regions"]),
             f"{what}: energy/mineral good whose supply weights copy its demand weights")
    for gid, g in goods.items():
        if g["exportable"] or g["importable"]:
            check(gid in tradables, f"traded good {gid}: no world row")
    check(world["trade"]["quota_region"] in regions, "trade.quota_region")
    check(world["trade"]["quota_good"] in goods and world["trade"]["port_good"] in goods, "trade goods")
    n = len(world["shocks"]["groups"])
    check(len(world["shocks"]["correlation"]) == n and all(len(r) == n for r in world["shocks"]["correlation"]),
          "shock correlation shape")

    # Engine references.
    e = cfg["engine"]["engine"]
    for k in ("dom_priority_good", "dom_priority_input", "floor_staple_good", "floor_fuel_good"):
        check(e[k] in goods, f"engine.{k}: unknown good {e[k]}")
    check(e["dom_priority_lever"] in levers, "engine.dom_priority_lever")
    unit_sum([e["price_flow_weight"], e["price_inv_weight"]], "engine price weights")
    positive(cfg["engine"]["good_defaults"], ["price_eta", "price_clamp", "inv_target_months"], "good_defaults")

    # Companies and banks.
    banks = unique(cfg["banks"]["bank"], "banks")
    unit_sum([b["deposit_share"] for b in banks.values()], "bank deposit shares")
    unit_sum(cfg["banks"]["portfolio"]["share0"], "portfolio share0")
    for bid, b in banks.items():
        positive(b, ["deposit_share", "opening_equity"], f"bank {bid}")
    positive(cfg["banks"]["underwriting"], ["dscr_min", "ebitda_ema_weight", "max_leverage_private",
                                            "max_leverage_soe"], "underwriting")
    res = cfg["banks"]["resolution"]
    check(0 < res["car_fail"] < res["car_warn"] < res["car_target"], "resolution: car_fail < car_warn < car_target")
    companies = unique(cfg["companies"]["company"], "companies")
    owned = {}
    for cid, c in companies.items():
        what = f"company {cid}"
        check(c["bank"] in banks, f"{what}: unknown bank")
        check(c["kind"] in ("soe", "private_dom", "foreign_fdi", "sme_pool"), f"{what}: kind")
        unit_sum(c["ownership"].values(), f"{what} ownership")
        positive(c, ["max_leverage"], what)
        share(c, ["dividend_payout", "deposit_weight"], what)
        for r in c["can_expand_recipes"]:
            check(r in recipes, f"{what}: unknown recipe {r}")
        for f in c["facilities"]:
            check(f["recipe"] in recipes and 0 < f["capacity_share"] <= 1, f"{what}: facility {f['recipe']}")
            owned[f["recipe"]] = owned.get(f["recipe"], 0.0) + f["capacity_share"]
    for r, total in owned.items():
        check(total <= 1 + TOL, f"recipe {r}: facilities own {total} of it")
    unit_sum([c["deposit_weight"] for c in companies.values()], "company deposit weights")
    for k, section in (("pool_company", "firms"), ("company", "fdi")):
        check(cfg["companies"][section][k] in companies, f"{section}.{k}")
    for r in cfg["companies"]["fdi"]["recipes"]:
        check(r in recipes, f"fdi recipe {r}")

    for name, lever in levers.items():
        check(isinstance(lever.get("default"), (int, float)), f"lever {name}: default")

    if not errors:
        print(f"OK: {len(goods)} goods, {len(sectors)} sectors, {len(recipes)} recipes, {len(labour)} labour "
              f"divisions, {len(needs)} needs, {len(tradables)} world rows, {len(companies)} companies")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
    for message in warnings:
        print("WARNING", message)
    for message in errors:
        print("ERROR", message)
    sys.exit(1 if errors else 0)
