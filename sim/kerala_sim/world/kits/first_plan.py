"""The 1954 builds, pure functions (T-0087; params/first_plan_builds.yaml; ENGINES.md A-IR*, A-WE*, A-FL*, A-HR*, A-HX*, A-RG14/15, A-LD*).
The engines (engines/builds.py, engines/agriculture.py, engines/plantations.py, politics/highrange.py) keep the state and call these."""
from __future__ import annotations

import functools
import math

import yaml

from ... import paths

ACRES_PER_HA = 1.0 / 0.404686


@functools.lru_cache(maxsize=None)
def cfg() -> dict:
    return yaml.safe_load((paths.SIM / "params" / "first_plan_builds.yaml").read_text(encoding="utf-8"))


def month_index(label: str) -> int:
    return int(label[:4]) * 12 + int(label[5:7]) - 1


def label_of(idx: int) -> str:
    return f"{idx // 12:04d}-{idx % 12 + 1:02d}"


# ---- item 1: irrigation in the agriculture engine
def rice_multiplier(works: dict | None, rice_area_ha: float, c: dict | None = None) -> float:
    """A-IR2: 1 + (irrigated acres x irrigated_uplift + stabilised acres x stabilised_uplift) / rice area in acres. 1.0 with no works."""
    if not works:
        return 1.0
    c = (c or cfg())["irrigation"]
    gain = float(works.get("irrigated_acres", 0.0)) * float(c["irrigated_uplift"]) + float(works.get("stabilised_acres", 0.0)) * float(c["stabilised_uplift"])
    return 1.0 + gain / max(1.0, rice_area_ha * ACRES_PER_HA)


def flood_loss_factor(works: dict | None, c: dict | None = None) -> float:
    """A-IR4: the share of a flood's rice-arrival loss that is left after the protected acres: 1 - effect x min(1, protected / flood-prone acres)."""
    if not works:
        return 1.0
    c = (c or cfg())["irrigation"]
    return 1.0 - float(c["flood_effect"]) * min(1.0, float(works.get("protected_acres", 0.0)) / float(c["flood_prone_acres"]))


# ---- item 2: export crops
def monthly_acres(label: str, c: dict | None = None) -> dict:
    """The acres sold in `label` by crop: 20,000 a year from 1954-08, 100,000 in all (the split is the approved one). {} outside the programme."""
    e = (c or cfg())["export_crops"]
    if label < e["from"]:
        return {}
    months_in = month_index(label) - month_index(e["from"])
    total = float(e["total_acres"])
    per_month = float(e["acres_per_year"]) / 12.0
    if months_in * per_month >= total - 1e-9:
        return {}
    sold = min(per_month, total - months_in * per_month)
    return {k: sold * float(v) / total for k, v in e["split_acres"].items()}


def plant_ha(sales: dict, c: dict | None = None) -> dict:
    """Rubber, tea and coffee acres sold -> hectares planted (A-WE2); cardamom and pepper are recorded as acres only."""
    e = (c or cfg())["export_crops"]
    f = float(e["planted_fraction"]) * float(e["ha_per_acre"])
    return {k: sales.get(k, 0.0) * f for k in ("rubber", "tea", "coffee")}


def pfc_line(fact: str | None, c: dict | None = None) -> float:
    """The foreign credit line (Rs lakh) the Plantation Finance Corporation holds: 'arranged' the full line, 'partly' half, else 0."""
    p = (c or cfg())["export_crops"]["pfc"]
    return {"arranged": float(p["line_lakh"]), "partly": float(p["line_lakh"]) * float(p["partly_share"])}.get(str(fact), 0.0)


# ---- item 3: the debt-service check
def debt_ratio(service_lakh: float, exports_lakh: float) -> float:
    return float(service_lakh) / float(exports_lakh) if exports_lakh > 0 else 0.0


def breach(ratio: float, ceiling: float) -> bool:
    return ratio > ceiling


# ---- item 4-5: the high-range settlement and its exposure
def families_in(label: str, c: dict | None = None) -> float:
    """Settler families arriving in `label` (A-HR2): families_by_1958 spread evenly from the start to `until`, then the later pace. 0 before the start."""
    h = (c or cfg())["high_range"]
    if label < h["from"]:
        return 0.0
    n0 = month_index(h["until"]) - month_index(h["from"]) + 1
    return float(h["families_by_1958"]) / n0 if label <= h["until"] else float(h["later_families_per_month"])


def exposure_multiplier(ttnc_org: float, cpk_interest: float, families_settled: float, c: dict | None = None) -> float:
    """A-HX1: the hazard's multiplier rises with the TTNC's organisation, the CPK's interest and the settled scale; capped."""
    h = (c or cfg())["high_range"]["hazard"]
    m = 1.0 + float(h["ttnc_org_w"]) * max(0.0, ttnc_org / float(h["ttnc_org_ref"]) - 1.0)
    m += float(h["cpk_w"]) * max(0.0, cpk_interest / float(h["cpk_ref"]) - 1.0)
    m += float(h["scale_w"]) * families_settled / float((c or cfg())["high_range"]["families_by_1958"])
    return min(float(h["mult_cap"]), m)


def exposure_probability(mult: float, c: dict | None = None) -> float:
    """The monthly probability: 1 - exp(-base x mult / 12)."""
    return 1.0 - math.exp(-float((c or cfg())["high_range"]["hazard"]["base_per_year"]) * mult / 12.0)


# ---- item 7: the Liberation Day police response
def police_weights(restraint: float, radicalism: float, c: dict | None = None) -> dict:
    """A-LD5 / A-RG15: base weights dispersal / lathi charge / firing (the firing base is the hazard catalogue's own 0.15), the force outcomes scaled by the
    movement's radicalism (0.5 + radicalism / ref) and the firing by P3's multiplier (the 0.6 of the 'police restraint (P3)' rule); normalised."""
    ld = (c or cfg())["liberation_day"]
    mr = 0.5 + max(0.0, radicalism) / float(ld["radicalism_ref"])
    b = ld["base_weights"]
    w = {"dispersal": float(b["dispersal"]), "lathi_charge": float(b["lathi_charge"]) * mr, "firing": float(b["firing"]) * float(restraint) * mr}
    t = sum(w.values())
    return {k: v / t for k, v in w.items()}


def draw_outcome(weights: dict, u: float) -> str:
    acc = 0.0
    for k in ("dispersal", "lathi_charge", "firing"):
        acc += weights[k]
        if u < acc:
            return k
    return "firing" if weights["firing"] > 0 else "dispersal"


@functools.lru_cache(maxsize=None)
def police_restraint() -> float:
    """P3, read from hazards.yaml (the firing hazard's 'police restraint (P3)' rule); the yaml's own fallback otherwise."""
    try:
        h = yaml.safe_load((paths.SIM / "params" / "hazards.yaml").read_text(encoding="utf-8"))
        items = h.get("hazards", h) if isinstance(h, dict) else h
        for it in items:
            if isinstance(it, dict) and it.get("key") == "firing":
                for m in it.get("mults", []) or []:
                    if "P3" in str(m.get("name", "")):
                        return float(m["rule"])
    except Exception:
        pass
    return float(cfg()["liberation_day"]["restraint_fallback"])
