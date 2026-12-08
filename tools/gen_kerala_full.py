"""Writes rust/kerala_econ/config/kerala_full/*.toml from the research tables.

Every departure from the research is a named fix below and is listed in kerala_full/AUDIT_LOG.md.
Run from the repository root: python tools/gen_kerala_full.py
"""
import json
try:
    import tomllib
except ModuleNotFoundError:  # Python before 3.11
    import tomli as tomllib

import kerala_catalog_md as md

OUT = md.ROOT / "rust" / "kerala_econ" / "config" / "kerala_full"
STARTER = md.ROOT / "rust" / "kerala_econ" / "config"

ERAS = ["1961", "1965", "1966", "1970s", "1980s", "1990s", "2000s+"]

# F-16 (Milestone 9A.5): "import terminal" recipes made crude oil, coal and alumina at home out of port handling and
# freight alone, booking imported goods as Kerala's output and value added (462 lakh a month of crude). Kerala mined none
# of them in 1961; the goods stay wholly imported (the loader opens a good with no base-era maker as an import).
DROP_RECIPES = {"crude_import_terminal", "coal_import_terminal", "bauxite_alumina_supply"}
# F-17 (Milestone 9A.5): the Cochin refinery was commissioned in 1966; refined fuels are wholly imported before it.
# A directive (`UnlockRecipe` or the refinery project) opens it.
# F-22 (Milestone 9A.5B, sourced; AUDIT_LOG.md): heavy capital goods (HMT Kalamassery: started 1963, production
# 1964-66; ALIND machinery 1969) and arc-furnace steel (Steel Complex Feroke 1969/1973-74; under construction at
# 1961-12) had no Kerala plant at the cutover: era 1965, so 1961 machinery and basic steel are wholly imported.
# Kept at 1961 with their real 1961 plants: the cement kiln (Travancore Cements, Nattakom, 1946/49; Malabar Cements,
# Walayar, 1978/84 is a later expansion), electricals and cables (ALIND Kundara 1946/48; TELK Angamaly 1963 later) and
# rubber goods and tyres (Travancore Rubber Works 1935/38; Premier Tyres, Kalamassery, September 1962 later).
ERA_OVERRIDE = {"cochin_oil_refinery": "1966", "heavy_cap_goods": "1965", "electric_arc_steel": "1965"}
# F-20 / F-21 (Milestone 9A.5B, user 2026-12-03; ESTIMATE weights): most cooking firewood was gathered, not bought, so
# the commercial firewood weight in cooking fuel falls 0.45 -> 0.15 and the purchased share moves to kerosene and
# household electricity; and fresh coconuts, a staple of Kerala cooking, join fresh food.
NEED_FIX = {
    "fuel_cooking_power": [("timber_bamboo", 0.15), ("electricity_dom", 0.38), ("refined_fuels", 0.47)],
    "protein_fresh_food": [("marine_fish_fresh", 0.30), ("milk_dairy", 0.24), ("veg_fruits", 0.20),
                           ("meat_poultry", 0.12), ("coconuts_raw", 0.14)],
}

# F-3: goods that 1961 recipes already use (by import, or as a refinery by-product) unlock in 1961.
# Domestic recipes keep their own later era.
ERA_FIX = ["vehicles_auto_parts", "precision_machinery", "ships_marine_vessels", "pharma_biotech",
           "medical_latex_gloves", "petrochem_plastics"]
# F-4: break the cold-start loop hydro -> industrial water -> grid power -> hydro. The share goes to the markup.
DROP_INPUT = {("hydro_dam_gen", "industrial_water")}
# F-5: ISIC codes that served two legacy sectors get a suffixed code for the minority good.
SECTOR_SPLIT = {"toddy_sap": "A0129T", "tea_made": "C1079T"}
# F-6: traded goods without a world row borrow one. Kerala share 0: none of them is a price maker.
WORLD_PROXY = {
    "limestone": "bauxite_alumina", "clay_kaolin": "ilmenite_rare_earths", "port_handling": "svc_maritime_shipping",
    "liquor_beverages": "processed_food_spices", "cement": "basic_steel", "bricks_tiles_glass": "plywood_paper_furn",
    "traditional_craft_misc": "coir_yarn_mats", "svc_media_broadcast": "svc_it_software_bpo",
    "svc_edu_private": "svc_prof_eng_rd", "svc_health_private": "svc_prof_eng_rd",
}
# F-16 (Milestone 8.5, D-134): medicines are the hospitals' input and a priority import under licensing, not a
# consumer luxury (ASSUMPTION: the research put the good in the consumer licence class, which import licences cut first).
# The good keeps the research class as its `trade_group`, the Core v3 import group the cutover calibration counts it in.
FX_CLASS_FIX = {"pharma_biotech": "intermediate"}
# F-7: the only rival-supply vector the research gives is the black pepper snippet.
RIVALS = {
    "black_pepper": [0.12, 0.00, 0.14, 0.00, 0.00, 0.68, 0.06],
    # Milestone 5.5 (phase6_gemini_inputs 1.2): ESTIMATES of where Kerala's competing supply comes from, replacing
    # the copy of demand. Order: india, uk_europe, usa_americas, ussr_comecon, gulf_mena, east_se_asia, row_other.
    "crude_oil": [0.00, 0.00, 0.00, 0.15, 0.75, 0.10, 0.00],
    "paddy_rice": [0.65, 0.00, 0.15, 0.00, 0.00, 0.20, 0.00],
    "capital_machinery": [0.00, 0.40, 0.30, 0.15, 0.00, 0.15, 0.00],
    "raw_cashew_nuts": [0.00, 0.00, 0.00, 0.00, 0.00, 0.10, 0.90],
    "raw_rubber": [0.00, 0.00, 0.00, 0.00, 0.00, 0.90, 0.10],
    # Milestone 6 pre-fix 4 (D-82 follow-up), ESTIMATES of 1960s-70s rival supply: Indian coal and limestone,
    # Australian, Caribbean and African ores in row_other, Gulf and Singapore refineries, Cornish and Georgian kaolin.
    "coal_coke": [0.55, 0.05, 0.10, 0.10, 0.00, 0.05, 0.15],
    "natural_gas_lng": [0.00, 0.00, 0.05, 0.00, 0.55, 0.25, 0.15],
    "ilmenite_rare_earths": [0.10, 0.00, 0.15, 0.10, 0.00, 0.10, 0.55],
    "bauxite_alumina": [0.10, 0.00, 0.20, 0.10, 0.00, 0.05, 0.55],
    "iron_ore_scrap": [0.35, 0.05, 0.15, 0.15, 0.00, 0.00, 0.30],
    "refined_fuels": [0.05, 0.10, 0.10, 0.10, 0.45, 0.20, 0.00],
    "limestone": [0.80, 0.00, 0.00, 0.00, 0.05, 0.10, 0.05],
    "clay_kaolin": [0.40, 0.30, 0.20, 0.00, 0.00, 0.10, 0.00],
}

LEGACY_NAMES = ["rice_food", "plantations", "coconut_coir", "cashew", "fisheries", "forestry_mining",
                "other_traditional", "modern_mfg", "construction_utilities", "trade_transport_tourism",
                "finance_realestate", "public_admin_edu_health", "it_business"]
TFP_BY_LEGACY = ["agri", "agri", "agri", "mfg", "agri", "agri", "mfg", "mfg", "utilities", "services",
                 "services", "services", "services"]


def val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return repr(round(v, 10))
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(val(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {val(x)}" for k, x in v.items()) + " }" if v else "{}"
    raise TypeError(v)


def table(header, fields):
    return "\n".join([header] + [f"{k} = {val(v)}" for k, v in fields.items()]) + "\n"


def write(name, note, blocks):
    text = f"# GENERATED by tools/gen_kerala_full.py. {note}\n\n" + "\n".join(blocks)
    tomllib.loads(text)
    (OUT / name).write_text(text, encoding="utf-8", newline="\n")


def starter(name):
    return tomllib.loads((STARTER / name).read_text(encoding="utf-8"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    goods = md.goods()
    for g in goods:
        if g["id"] in ERA_FIX:
            g["era"] = "1961"
        g["sector_id"] = SECTOR_SPLIT.get(g["id"], g["sector_id"])
        if g["id"] in FX_CLASS_FIX:
            g["trade_group"], g["fx_class"] = g["fx_class"], FX_CLASS_FIX[g["id"]]
    by_id = {g["id"]: g for g in goods}
    services = md.services()

    # goods.toml
    blocks = []
    for g in goods:
        f = dict(id=g["id"], sector_id=g["sector_id"], legacy_13_sector=g["legacy_13"], unit=g["unit"],
                 base_price=1.0, storable=g["storable"], spoilage_rate_mo=g["spoilage"], spatial_clear=g["spatial"],
                 exportable=g["exportable"], importable=g["importable"], fx_class=g["fx_class"],
                 **({"trade_group": g["trade_group"]} if "trade_group" in g else {}),
                 port_intensity=g["port_intensity"], cet_omega=g["cet_omega"],
                 armington_sigma=g["armington_sigma"], era_unlock=g["era"], source_tag=g["source"])
        blocks.append(table("[[good]]", f))
    write("goods.toml", "Research section 1. Base prices are 1.0 Rs lakh a unit.", blocks)

    # sectors.toml
    sectors = {}
    for g in goods:
        sectors.setdefault(g["sector_id"], (g["legacy_13"], []))[1].append(g["id"])
    blocks = [table("[sector_registry]", dict(legacy_13_names=LEGACY_NAMES))]
    for sid, (legacy, members) in sorted(sectors.items()):
        blocks.append(table("[[sector]]", dict(id=sid, legacy_13_sector=legacy, goods=sorted(members))))
    for sid, s in services.items():
        blocks.append(table("[[service_structure]]", dict(
            id=sid, intermediate_share=s["intermediate"], final_share=s["final"], export_share_1961=s["export0"],
            export_share_late=s["export1"], urban_agglom_elast=s["urban"], tfp_drift_annual=s["tfp"])))
    write("sectors.toml", "ISIC codes used by the goods (research sections 1 and 4.1).", blocks)

    # recipes.toml
    blocks, tfp_levers = [], set()
    for r in recipes_used():
        markup = r["markup"]
        inputs = []
        for good, share in r["inputs"]:
            if (r["id"], good) in DROP_INPUT:
                markup += share
            else:
                inputs.append({"good": good, "share": share})
        tfp = f"prod.tfp.{TFP_BY_LEGACY[by_id[r['output']]['legacy_13']]}"
        tfp_levers.add(tfp)
        f = dict(id=r["id"], output_good=r["output"],
                 by_products=[{"good": g, "qty": q} for g, q in r["byproducts"]], mode=r["mode"],
                 leontief_inputs=inputs,
                 ces_groups=[{"name": c["name"], "total_share": c["options"][0][1], "sigma": c["sigma"],
                              "options": [g for g, _ in c["options"]]} for c in r["ces"]],
                 labour_cost_share=r["labour_share"], labour_mix=dict(r["labour_mix"]), icor=r["icor"],
                 build_months=r["build"], depreciation_annual=r["dep"], fx_capex_share=r["fx_capex"],
                 markup_base=markup, rain_elasticity=r["rain"], shed_rank=r["shed"], era_unlock=r["era"],
                 tfp_lever=tfp, mat_eff_lever="prod.eff.default", en_eff_lever="prod.eff.default")
        if r["id"] == "fact_fertiliser_chem":
            f["readiness_prerequisites"] = ["port_cochin_ops", "grid_dist_industrial"]
        blocks.append(table("[[recipe]]", f))
    # Milestone 8 (hand-written, ESTIMATE): a corporate or regional head office, placed in a city taluk by a directive
    # (SpawnCompany / AddFacilityProject); it works at its staffing (supply-led) and sells management and engineering
    # services, at home or abroad. Era 1970s: no plant at the cutover.
    blocks.append(table("[[recipe]]", dict(
        id="hq_corporate_office", output_good="svc_prof_eng_rd", by_products=[], mode="supply_led",
        leontief_inputs=[{"good": "svc_housing_rent", "share": 0.06}, {"good": "telecom_bandwidth", "share": 0.04},
                         {"good": "electricity_dom", "share": 0.03}],
        ces_groups=[], labour_cost_share=0.62,
        labour_mix={"managers_finance_prof": 0.35, "clerical_admin_support": 0.35, "engineers_scientists_it": 0.2,
                    "general_graduates_assoc": 0.1},
        icor=1.5, build_months=12, depreciation_annual=0.04, fx_capex_share=0.15, markup_base=0.25,
        rain_elasticity=0.0, shed_rank=2, era_unlock="1970s", tfp_lever="prod.tfp.services",
        mat_eff_lever="prod.eff.default", en_eff_lever="prod.eff.default")))
    # D47 (1965 builds A2, D-301): the five Asian export recipes, parameters by analogy (ESTIMATE), era 1970s (no plant at the cutover),
    # locked until mfg.path.korea_1960s / mfg.path.kerala_marine_spice_1960s or mfg.avail.<id>; appended keeps the cluster tables of the
    # 1961 recipes unchanged.
    D47 = [
        dict(id="rubber_footwear", output_good="rubber_tyres_goods", by_products=[], mode="demand_led",
             leontief_inputs=[{"good": "raw_rubber", "share": 0.25}, {"good": "cotton_synth_textiles", "share": 0.12},
                              {"good": "petrochem_plastics", "share": 0.06}, {"good": "electricity_ind", "share": 0.04},
                              {"good": "freight_logistics", "share": 0.04}, {"good": "port_handling", "share": 0.03}],
             ces_groups=[], labour_cost_share=0.30,
             labour_mix={"industrial_craft_mech": 0.55, "plant_operators_drivers": 0.25, "elementary_headload": 0.1,
                         "clerical_admin_support": 0.05, "managers_finance_prof": 0.05},
             icor=2.0, build_months=9, depreciation_annual=0.07, fx_capex_share=0.35, markup_base=0.16),
        dict(id="spice_oleoresin_oils", output_good="processed_food_spices", by_products=[], mode="demand_led",
             leontief_inputs=[{"good": "black_pepper", "share": 0.30}, {"good": "veg_fruits", "share": 0.08},
                              {"good": "petrochem_plastics", "share": 0.06}, {"good": "electricity_ind", "share": 0.04},
                              {"good": "freight_logistics", "share": 0.04}, {"good": "port_handling", "share": 0.02}],
             ces_groups=[], labour_cost_share=0.18,
             labour_mix={"industrial_craft_mech": 0.3, "plant_operators_drivers": 0.3, "engineers_scientists_it": 0.15,
                         "elementary_headload": 0.15, "managers_finance_prof": 0.1},
             icor=2.4, build_months=12, depreciation_annual=0.06, fx_capex_share=0.35, markup_base=0.28),
        dict(id="wig_hair_goods", output_good="apparel_garments", by_products=[], mode="demand_led",
             leontief_inputs=[{"good": "traditional_craft_misc", "share": 0.20}, {"good": "cotton_synth_textiles", "share": 0.05},
                              {"good": "petrochem_plastics", "share": 0.05}, {"good": "electricity_ind", "share": 0.02},
                              {"good": "freight_logistics", "share": 0.03}, {"good": "port_handling", "share": 0.03}],
             ces_groups=[], labour_cost_share=0.45,
             labour_mix={"industrial_craft_mech": 0.75, "plant_operators_drivers": 0.1, "clerical_admin_support": 0.08,
                         "managers_finance_prof": 0.07},
             icor=1.5, build_months=6, depreciation_annual=0.08, fx_capex_share=0.30, markup_base=0.17),
        dict(id="plastic_moulded_goods", output_good="traditional_craft_misc", by_products=[], mode="demand_led",
             leontief_inputs=[{"good": "petrochem_plastics", "share": 0.38}, {"good": "electricity_ind", "share": 0.06},
                              {"good": "freight_logistics", "share": 0.04}, {"good": "port_handling", "share": 0.03}],
             ces_groups=[], labour_cost_share=0.30,
             labour_mix={"plant_operators_drivers": 0.45, "industrial_craft_mech": 0.35, "clerical_admin_support": 0.1,
                         "managers_finance_prof": 0.1},
             icor=2.0, build_months=9, depreciation_annual=0.08, fx_capex_share=0.40, markup_base=0.19),
        dict(id="fish_freezing_canning", output_good="prawns_crustaceans", by_products=[], mode="demand_led",
             leontief_inputs=[{"good": "marine_fish_fresh", "share": 0.40}, {"good": "cold_chain_storage", "share": 0.10},
                              {"good": "fabricated_metals", "share": 0.05}, {"good": "electricity_ind", "share": 0.05},
                              {"good": "port_handling", "share": 0.04}, {"good": "freight_logistics", "share": 0.03}],
             ces_groups=[], labour_cost_share=0.15,
             labour_mix={"elementary_headload": 0.35, "industrial_craft_mech": 0.3, "plant_operators_drivers": 0.25,
                         "managers_finance_prof": 0.1},
             icor=2.6, build_months=12, depreciation_annual=0.07, fx_capex_share=0.40, markup_base=0.18),
    ]
    for r in D47:
        tot = sum(i["share"] for i in r["leontief_inputs"]) + r["labour_cost_share"] + r["markup_base"]
        assert abs(tot - 1.0) < 1e-9, (r["id"], tot)
        assert abs(sum(r["labour_mix"].values()) - 1.0) < 1e-9, r["id"]
        r.update(rain_elasticity=0.0, shed_rank=3, era_unlock="1970s",
                 tfp_lever="prod.tfp.agri" if r["id"] == "fish_freezing_canning" else "prod.tfp.mfg",
                 mat_eff_lever="prod.eff.default", en_eff_lever="prod.eff.default", appended=True)
    for r in D47:
        blocks.append(table("[[recipe]]", r))
    write("recipes.toml", "Research section 2. Shares of output value at base prices; "
          "inputs + CES + labour + markup = 1.", blocks)

    # construction.toml
    blocks = []
    for a in md.archetypes():
        blocks.append(table("[[archetype]]", dict(
            id=a["id"], stream=a["stream"], build_months=a["build"], cost_share_materials=a["mat"],
            cost_share_labour=a["lab"], cost_share_design_prof_services=a["prof"], fx_share=a["fx"],
            depreciation_annual=a["dep"], output_stock_unit=a["unit"],
            materials_bom={k: v for k, v in a["bom"] if v > 0},
            labour_crew={k: v for k, v in a["crew"] if v > 0})))
    write("construction.toml", "Research section 3.", blocks)

    # labour_groups.toml
    blocks = []
    for x in md.labour():
        blocks.append(table("[[labour_division]]", dict(
            id=x["id"], isco08=x["isco"], share_1961=x["share"], lfpr0=x["lfpr0"], wage_rel=x["wage_rel"],
            edu_prereq=x["edu"], attrition_annual=x["attrition"], gulf_propensity=x["gulf"],
            union_baseline=x["union"], edu_queue_spillover=x["spill"], source_tag=x["source"])))
    for e in md.mobility():
        blocks.append(table("[[mobility_edge]]", dict(
            from_id=e["src"], to_id=e["dst"], lag_months=e["lag"], wage_prem_elast=e["elast"],
            max_flow_mo=e["max_flow"])))
    write("labour_groups.toml", "Research section 5.", blocks)

    # sol_consumption.toml (buffer-stock behaviour carried over from the starter fixture)
    tiers, matrix = md.sol_matrix()
    blocks = []
    for i, sol in enumerate(tiers):
        blocks.append(table("[[sol_tier]]", dict(sol=sol, **{n: v[i] for n, v in matrix.items()})))
    for n in md.need_map():
        items = NEED_FIX.get(n["need"], n["items"])
        blocks.append(table("[[need_mapping]]", dict(
            need=n["need"], sigma=n["sigma"], items=[{"id": g, "weight": w} for g, w in items])))
    bs = starter("sol_consumption.toml")["buffer_stock"]
    by_class = bs.pop("by_class")
    blocks.append(table("[buffer_stock]", bs))
    blocks.append(table("[buffer_stock.by_class]", by_class))
    blocks.append(table("[ration]", dict(need="staple_food", ration_good="paddy_rice")))
    write("sol_consumption.toml", "Research sections 4.2-4.3; [buffer_stock] is the starter PLACEHOLDER.", blocks)

    # world.toml
    world = starter("world.toml")
    blocks = [table("[fx]", world["fx"])]
    trade = dict(world["trade"], quota_good="paddy_rice")
    blocks += [table("[trade]", trade), table("[shocks]", world["shocks"])]
    for r in world["region"]:
        blocks.append(table("[[region]]", {k: r[k] for k in
                      ["id", "port_share", "base_freight", "gdp_growth_annual", "fx_rel_base"]}))
    rows = {t["id"]: t for t in md.tradables()}
    for good, source in WORLD_PROXY.items():
        rows[good] = dict(rows[source], id=good, share0=0.0,
                          note=f"[ESTIMATE: proxy of {source}; no research row for {good}]")
    for good, t in rows.items():
        demand = dict(t["regions"])
        if good in RIVALS:
            rivals, basis = dict(zip(md.REGIONS, RIVALS[good])), "research"
        else:
            rivals, basis = demand, "proxy_of_demand"
        blocks.append(table("[[tradable]]", dict(
            good_id=good, kerala_share0=t["share0"], eps_d=t["eps_d"], eps_s=t["eps_s"], rival_lag_months=t["lag"],
            synthetic_subst_annual=t["synth"], rival_supply_basis=basis, trend_note=t["note"],
            demand_regions=demand, rival_supply_regions=rivals)))
    write("world.toml", "Research section 6; [fx], [trade], [shocks] and [[region]] are starter PLACEHOLDERS.", blocks)

    write_companies([r["id"] for r in recipes_used() if r["era"] == "1961"])
    write_banks()
    write_engine()
    write_levers(sorted(tfp_levers))


# F-8: the research gives no companies. Names follow the research's own recipe ids. Every figure is a PLACEHOLDER.
# A facility's capacity is a share of its recipe's capacity, which the 1961 calibrator (Milestone 6) will solve.
COMPANIES = [
    ("kseb_power", "soe", "travancore_bank", {"state": 1.0}, 3.0,
     ["hydro_dam_gen", "grid_dist_industrial", "grid_dist_domestic"]),
    ("cochin_port_trust", "soe", "federal_bank", {"state": 1.0}, 2.0, ["port_cochin_ops"]),
    ("alupuram_smelter", "private_dom", "south_indian_bank", {"dom_priv": 0.6, "indian_ext": 0.4}, 2.5,
     ["alupuram_smelter"]),
    ("fdi_sector", "foreign_fdi", "other_banks", {"foreign_fdi": 1.0}, 1.0, []),
]
# Milestone 5.5 (E-2): ten sector-cluster pools in place of one `sme_pool`. Each pool holds and expands the unowned
# 1961 plant of its recipes (econ-firms gives a recipe's residual capacity to the pool that lists it). The first
# is the main pool (`firms.pool_company`: design fees, maintenance, chitty). Clusters are the builder's grouping;
# banks are spread so each bank's share of pool plant is near its deposit share (one bank could not lend to all).
POOLS = [
    ("private_services_pool", "Private services", "other_banks", ["tourism_hospitality", "media_print_broadcast",
     "banking_chitty_finance", "private_schools_colleges", "private_hospitals", "public_admin_civic",
     "informal_repair_personal"]),
    ("agri_food_pool", "Farms and food processing", "travancore_bank", ["paddy_trad_1961", "wheat_import_only", "tapioca_smallholder",
     "horticulture_trad", "dairy_smallholder", "poultry_livestock", "toddy_tapping_trad", "copra_mill_pressing",
     "food_canning_proc", "cold_chain_plant", "liquor_distillery"]),
    ("plantations_spices_pool", "Plantations and spice gardens", "south_indian_bank", ["coconut_garden_trad", "rubber_estate_1961",
     "tea_estate_proc", "coffee_plantation", "pepper_vine_cult", "cardamom_highrange", "cashew_orchard_raw"]),
    ("fisheries_forestry_pool", "Fishing and forestry", "federal_bank", ["fishing_country_craft", "fishing_trawler_mech",
     "prawn_trawl_export", "forestry_logging"]),
    ("mining_quarry_pool", "Mines and quarries", "travancore_bank", [
     "quarry_limestone", "quarry_sand_laterite", "clay_kaolin_mining", "beach_sand_ilmenite", "scrap_iron_supply"]),
    ("traditional_mfg_pool", "Traditional industry", "federal_bank", ["cashew_manual_kollam", "coir_retting_handloom",
     "beedi_handloom_craft", "feroke_tiles_glass", "wood_plywood_paper"]),
    ("modern_mfg_pool", "Modern factories", "travancore_bank", ["textile_mill_1961", "rubber_tyre_plant",
     "fact_fertiliser_chem", "travancore_tio2_plant", "walayar_cement_kiln",
     "metal_fab_workshop", "telk_transformers"]),
    ("construction_pool", "Builders and contractors", "south_indian_bank", ["const_rural_housing", "const_urban_pucca",
     "const_ind_factory", "const_comm_civic", "const_civil_heavy"]),
    ("trade_logistics_pool", "Trade, transport and utilities", "south_indian_bank", ["retail_wholesale_ops", "warehousing_ops",
     "maritime_shipping_ops", "ksrtc_passenger_bus", "freight_road_rail", "water_supply_grid", "telecom_pstn_1961"]),
    ("housing_landlords_pool", "Landlords", "other_banks", ["housing_rental_stock"]),
]


def recipes_used():
    """The research recipes less F-16's, with F-17's eras."""
    out = []
    for r in md.recipes():
        if r["id"] in DROP_RECIPES:
            continue
        out.append(dict(r, era=ERA_OVERRIDE.get(r["id"], r["era"])))
    return out


def write_companies(recipes_1961):
    base = starter("companies.toml")
    firms = base["firms"]
    fdi = dict(base["fdi"], recipes=["textile_mill_1961", "rubber_tyre_plant"])
    blocks = [table("[firms]", firms), table("[fdi]", fdi)]
    old = {c["id"]: c for c in base["company"]}
    named = {r for c in COMPANIES for r in c[5]}
    pooled = [r for p in POOLS for r in p[3]]
    unowned = [r for r in recipes_1961 if r not in named]
    if sorted(pooled) != sorted(unowned):
        raise SystemExit(f"pools must cover the unowned 1961 recipes exactly: missing "
                         f"{sorted(set(unowned) - set(pooled))}, extra {sorted(set(pooled) - set(unowned))}")
    firms["pool_company"] = POOLS[0][0]
    blocks[0] = table("[firms]", firms)
    for cid, kind, bank, own, leverage, recipes in COMPANIES:
        src = old[cid]
        blocks.append(table("[[company]]", dict(
            id=cid, name=src["name"], kind=kind, bank=bank, ownership=own,
            deposit_weight=src["deposit_weight"], dividend_payout=src["dividend_payout"],
            max_leverage=leverage, can_expand_recipes=recipes,
            facilities=[{"recipe": r, "capacity_share": 1.0} for r in recipes], source_tag="[PLACEHOLDER]")))
    # F-12: the pools hold every unowned 1961 plant and can expand it. The old pool's deposit weight is split evenly
    # (opening deposits follow operating costs when `[calibration] deposit_months` is set).
    src = old["sme_pool"]
    for cid, name, bank, recipes in POOLS:
        blocks.append(table("[[company]]", dict(
            id=cid, name=name, kind="sme_pool", bank=bank, ownership={"dom_priv": 1.0},
            deposit_weight=round(src["deposit_weight"] / len(POOLS), 6), dividend_payout=src["dividend_payout"],
            max_leverage=1.0, can_expand_recipes=recipes, facilities=[], source_tag="[PLACEHOLDER]")))
    write("companies.toml", "All figures are PLACEHOLDERS (the research has no company data).", blocks)


def write_banks():
    base = starter("banks.toml")
    blocks = [table("[finance]", base["finance"]), table("[portfolio]", base["portfolio"])]
    blocks.append(table("[underwriting]", dict(dscr_min=1.25, ebitda_ema_weight=0.25, max_leverage_private=2.5,
                                               max_leverage_soe=3.0)))
    blocks.append(table("[distress]", dict(restruct_haircut=0.35, dividend_freeze_months=12, auction_haircut=0.60,
                                           auction_lag_months=6, entry_unmet_thresh=0.15, auction_discount=0.40)))
    blocks.append(table("[resolution]", dict(car_warn=0.06, car_fail=0.025, car_target=0.08, insured_share=0.70,
                                             pca_term_growth=0.50)))
    blocks.append(table("[fiscal]", dict(debt_gdp_target=0.55, step_max=0.08, step_gain=0.25, ratchet_band=0.05,
                                         rev_buoy=0.50, ss_share=0.60, min_share_gdp=0.04)))
    for b in base["bank"]:
        blocks.append(table("[[bank]]", b))
    write("banks.toml", "PLACEHOLDERS; the rule parameters are the Phase 4.5 spec defaults.", blocks)


def write_engine():
    e = starter("engine.toml")["engine"]
    e.pop("sector_names")
    e.update(dom_priority_good="electricity_dom", dom_priority_input="hydro_power_raw",
             floor_staple_good="paddy_rice", floor_fuel_good="timber_bamboo",
             price_flow_weight=0.70, price_inv_weight=0.30)
    blocks = [table("[engine]", e),
              table("[catalog]", dict(schema="kerala_full/1", eras=ERAS, base_era="1961")),
              # Research gives no price or stock behaviour: one default block, to be calibrated.
              table("[good_defaults]", dict(price_eta=0.12, price_clamp=0.04, cost_push_weight=0.75,
                                            inv_target_months=1.0, source_tag="[PLACEHOLDER]"))]
    write("engine.toml", "Not yet loadable by the Rust engine (see AUDIT_LOG.md).", blocks)


def write_levers(tfp_levers):
    base = starter("policy_levers.toml")["levers"]
    levers = {k: v["default"] for k, v in base.items() if not k.startswith(("prod.tfp.", "prod.eff.aluminium"))}
    levers.update({name: 1.0 for name in tfp_levers})
    levers.update({"bank.resolution_mode": 0.0, "fiscal.rule_on": 1.0, "fiscal.debt_gdp_target": 0.55,
                   "pub.da_pass_through": 0.80, "pub.employment_growth_annual": 0.0, "own.comp_share": 1.0,
                   "firm.maint_scale": 1.0})
    lines = ["[levers]"] + [f'"{k}" = {{ default = {val(float(v))}, changes = [] }}' for k, v in sorted(levers.items())]
    write("policy_levers.toml", "Starter levers plus the Phase 4.5 levers.", ["\n".join(lines) + "\n"])


if __name__ == "__main__":
    main()
