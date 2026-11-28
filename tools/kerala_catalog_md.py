"""Parses docs/new_engine/econ_catalog_research.md into plain Python records (no fixes applied)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "docs" / "new_engine" / "econ_catalog_research.md"

DIVISIONS = [
    "agri_fishery_workers", "elementary_headload", "traditional_artisans", "construction_trades",
    "industrial_craft_mech", "plant_operators_drivers", "retail_hospitality_service", "clerical_admin_support",
    "edu_health_nursing", "general_graduates_assoc", "engineers_scientists_it", "managers_finance_prof",
]
REGIONS = ["india", "uk_europe", "usa_americas", "ussr_comecon", "gulf_mena", "east_se_asia", "row_other"]
BOM_GOODS = [
    "cement", "basic_steel", "bricks_tiles_glass", "timber_bamboo", "sand_agg_laterite", "electricals_cables",
    "capital_machinery", "freight_logistics", "electricity_ind",
]
CREW = [
    "engineers_scientists_it", "industrial_craft_mech", "construction_trades", "plant_operators_drivers",
    "elementary_headload",
]


def lines():
    return RESEARCH.read_text(encoding="utf-8").splitlines()


def section(start, stop):
    """Lines from the heading that starts with `start` up to the heading that starts with `stop`."""
    all_lines = lines()
    i = next(n for n, x in enumerate(all_lines) if x.startswith(start))
    j = next((n for n, x in enumerate(all_lines) if n > i and x.startswith(stop)), len(all_lines))
    return all_lines[i:j]


def rows(block):
    """Table rows whose first cell is a back-ticked id. An escaped or CES `|` inside backticks is kept."""
    for line in block:
        if not re.match(r"\|\s*`[a-z0-9_]+`\s*\|", line):
            continue
        protected = re.sub(r"`([^`]*)`", lambda m: "`" + m.group(1).replace("|", "\x00") + "`", line)
        cells = [c.strip().replace("\x00", "|") for c in protected.strip().strip("|").split("|")]
        if bare(cells[0]) not in ("id", "good_id", "from_id"):
            yield cells


def bare(cell):
    return cell.replace("`", "").strip()


def ticks(cell):
    return re.findall(r"`([^`]*)`", cell)


def pairs(text):
    return [(k, float(v)) for k, v in re.findall(r"([A-Za-z0-9_]+):\s*([0-9.]+)", text)]


def goods():
    out = []
    for c in rows(section("### Section 1:", "#### Representative `goods.toml`")):
        out.append(dict(
            id=bare(c[0]), sector_id=c[1], legacy_13=int(c[2]), unit=c[3], storable=c[4] == "true",
            spoilage=float(c[5]), spatial=c[6], exportable=c[7] == "true", importable=c[8] == "true",
            fx_class=bare(c[9]), port_intensity=float(c[10]), cet_omega=float(c[11]), armington_sigma=float(c[12]),
            era=c[13], source=bare(c[14]),
        ))
    return out


def _recipe(c, has_ces, has_rain):
    head = ticks(c[1])
    byproducts = pairs(" ".join(head[1:]))
    n = 3
    mode = c[2]
    inputs = [p for t in ticks(c[n]) for p in pairs(t)]
    n += 1
    ces = []
    if has_ces:
        m = re.match(r"([a-z]+)\(([0-9.]+)\):\s*(.*)", bare(c[n]))
        if m:
            ces.append(dict(name=m.group(1), sigma=float(m.group(2)), options=pairs(m.group(3))))
        n += 1
    lab = re.match(r"`([0-9.]+)`\s*\(`([^`]*)`\)", c[n])
    share, mix = float(lab.group(1)), pairs(lab.group(2))
    n += 1
    icor, build, dep, fx = float(c[n]), int(c[n + 1]), float(c[n + 2]), float(c[n + 3])
    n += 4
    markup = float(bare(c[n]))
    n += 1
    rain = 0.0
    if has_rain:
        rain = float(c[n])
        n += 1
    return dict(
        id=bare(c[0]), output=head[0], byproducts=byproducts, mode={"supply": "supply_led", "demand": "demand_led"}[mode],
        inputs=inputs, ces=ces, labour_share=share, labour_mix=[(DIVISIONS[int(k[1:])], v) for k, v in mix],
        icor=icor, build=build, dep=dep, fx_capex=fx, markup=markup, rain=rain, shed=int(c[n]), era=c[n + 1],
    )


def recipes():
    out = []
    for start, stop in [("#### 2.1", "#### 2.2"), ("#### 2.2", "#### 2.3"), ("#### 2.3", "#### 2.4")]:
        out += [_recipe(c, True, True) for c in rows(section(start, stop))]
    out += [_recipe(c, False, False) for c in rows(section("#### 2.4", "#### Representative `recipes.toml`"))]
    return out


def archetypes():
    out = []
    for c in rows(section("#### 3.1", "#### Representative `construction.toml`")):
        bom = [float(x) for x in bare(c[4]).split("/")]
        crew = [float(x) for x in bare(c[6]).split("/")]
        out.append(dict(
            id=bare(c[0]), stream=c[1], build=int(c[2]), mat=float(bare(c[3])), bom=list(zip(BOM_GOODS, bom)),
            lab=float(bare(c[5])), crew=list(zip(CREW, crew)), prof=float(bare(c[7])), fx=float(c[8]),
            dep=float(c[9]), unit=c[10],
        ))
    return out


def sol_matrix():
    """(tiers, {need: [share by tier]})."""
    block = section("#### 4.2", "#### 4.3")
    head = next(x for x in block if x.startswith("| Household Need"))
    tiers = [float(x) for x in re.findall(r"SoL = ([0-9.]+)", head)]
    return tiers, {bare(c[0]): [float(x) for x in c[1:1 + len(tiers)]] for c in rows(block)}


def need_map():
    out = []
    for c in rows(section("#### 4.3", "#### Representative `sol_consumption.toml`")):
        out.append(dict(need=bare(c[0]), sigma=float(c[1]), items=[p for t in ticks(c[2]) for p in pairs(t)]))
    return out


def services():
    out = {}
    for c in rows(section("#### 4.1", "#### 4.2")):
        a, b = re.findall(r"[0-9.]+", c[3])
        out[bare(c[0])] = dict(
            intermediate=float(c[1]), final=float(c[2]), export0=float(a), export1=float(b), urban=float(c[4]),
            tfp=float(c[5].rstrip("%")) / 100.0,
        )
    return out


def labour():
    out = []
    for c in rows(section("#### 5.1", "#### 5.2")):
        out.append(dict(
            id=bare(c[0]), isco=c[1], share=float(bare(c[2])), lfpr0=float(c[3]), wage_rel=float(c[4]),
            edu=bare(c[5]), attrition=float(c[6]), gulf=float(c[7]), union=float(c[8]), spill=float(c[9]),
            source=bare(c[10]),
        ))
    return out


def mobility():
    return [
        dict(src=bare(c[0]), dst=bare(c[1]), lag=int(c[2]), elast=float(c[3]), max_flow=float(c[4]))
        for c in rows(section("#### 5.2", "#### Representative `labour_groups.toml`"))
    ]


def tradables():
    out = []
    for c in rows(section("#### 6.1", "#### Representative `world.toml`")):
        out.append(dict(
            id=bare(c[0]), share0=float(c[1]), eps_d=float(c[2]), eps_s=float(c[3]), lag=int(c[4]),
            synth=float(c[5]) / 100.0, regions=list(zip(REGIONS, [float(x) for x in bare(c[6]).split("/")])),
            note=c[7].replace("`", ""),
        ))
    return out
