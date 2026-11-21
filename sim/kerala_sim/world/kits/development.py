"""Development Fund kit v1 (timeline/1951/_year.md part 1: B1, B3, B4, C1, D1, D2). Amounts in Rs
lakh. Pure functions; the engine (T-0029) keeps the state. A-51c, A-51d, A-51g; null parameters are skipped and
listed in out["skipped"]."""
from __future__ import annotations

import copy
import math
from pathlib import Path
import yaml

from ...paths import SIM
from kerala_sim import yamlcache

PATH = SIM / "params" / "development.yaml"
PROJECTS_PATH = SIM / "params" / "projects.yaml"
ACCOUNTS = ("edu_health", "industry_jv", "private_credit")
HEALTH_KINDS = ("medical_college", "health_centre")
EDUCATION_KINDS = ("polytechnic", "college", "school", "scholarship")
INDUSTRY_KINDS = ("fertiliser", "minerals", "chemicals", "shipyard", "factory")      # T-0125: "factory" is a new works with a Rs lakh output (A-IN)
THERMAL_KINDS = ("thermal",)                         # T-0125 step 3 (A-TH): a coal-fired unit, MW into the supply, coal burned when hydro falls short
SCHEME_KINDS = ("scheme", "estate")                  # T-0125: an export scheme (a programme) and an industrial estate (a building)
PORT_KINDS = ("harbour",)                            # T-0125 step 8 (E1): a fishing harbour; no output beyond the port study
IRRIGATION_KINDS = ("irrigation", "flood_control")      # T-0087 item 1 (B1): works that put acres under supply or protect them from floods
WORKS_KINDS = ("transmission", "study")                 # T-0087 item 1: the transmission line, a survey; no output beyond what other engines read
SOURCE_NAMES = {
    "world_bank": "the World Bank",
    "colombo_canada": "Canada under the Colombo Plan",
    "colombo_australia": "Australia under the Colombo Plan",
    "colombo_uk": "Britain under the Colombo Plan",
    "colombo_nz": "New Zealand under the Colombo Plan",
    "us_tca": "the United States (technical cooperation)",
    "us_eximbank": "the US Export-Import Bank",
    "partner": "the foreign partner",
    "private_group": "the promoting group",
    "japan_credit": "Japan (textile machinery credit)",
    "supplier_credit": "the plant's suppliers",
    "london_market": "the London market",
}
FINANCE_KINDS = ("loan", "grant", "equity", "supplier_credit")
DEBT_KINDS = ("loan", "supplier_credit")


def load(path: Path | None = None, projects_path: Path | None = None) -> dict:
    """Read both YAML files (utf-8). Return the development dict with an added key "projects" = the list from
    projects.yaml. ValueError if: the three account keys are not exactly ACCOUNTS; an account share is negative; a
    project id repeats; a project's account is not in ("edu_health", "industry_jv"); a project's kind is not in
    HEALTH_KINDS + EDUCATION_KINDS + INDUSTRY_KINDS + ("hydro",); a non-programme project's fund_share is not null
    and not in (0, 1]."""
    p_dev = Path(path) if path is not None else PATH
    p_proj = Path(projects_path) if projects_path is not None else PROJECTS_PATH

    dev_data = yamlcache.load(p_dev) or {}
    proj_data = yamlcache.load(p_proj) or {}

    data = copy.deepcopy(dev_data)
    projects = proj_data.get("projects", [])
    data["projects"] = projects

    acc_dict = data.get("accounts", {})
    if set(acc_dict.keys()) != set(ACCOUNTS) or len(acc_dict) != len(ACCOUNTS):
        raise ValueError(f"Account keys must be exactly {ACCOUNTS}, got {list(acc_dict.keys())}")

    for a, share in acc_dict.items():
        if share is not None and float(share) < 0.0:
            raise ValueError(f"Account share for '{a}' cannot be negative: {share}")

    seen_ids = set()
    valid_kinds = HEALTH_KINDS + EDUCATION_KINDS + INDUSTRY_KINDS + IRRIGATION_KINDS + WORKS_KINDS + THERMAL_KINDS + PORT_KINDS + SCHEME_KINDS + ("hydro",)
    for p in projects:
        pid = p.get("id")
        if pid in seen_ids:
            raise ValueError(f"Duplicate project id: {pid}")
        seen_ids.add(pid)

        acc = p.get("account")
        if acc not in ("edu_health", "industry_jv"):
            raise ValueError(f"Project '{pid}' account must be in ('edu_health', 'industry_jv'), got '{acc}'")

        k = p.get("kind")
        if k not in valid_kinds:
            raise ValueError(f"Project '{pid}' kind '{k}' is invalid")

        if not p.get("programme"):
            fs = p.get("fund_share")
            if fs is not None and not (0.0 < float(fs) <= 1.0):
                raise ValueError(f"Project '{pid}' fund_share must be in (0, 1], got {fs}")

        if "finance" in p and p.get("finance") is not None:
            if p.get("loan_fact") is not None:
                raise ValueError(f"Project '{pid}' has both finance and loan_fact")
            if p.get("fund_share") is not None:
                raise ValueError(f"Project '{pid}' has both finance and fund_share")
            tot_share = 0.0
            for entry in p["finance"]:
                src = entry.get("source")
                if src not in SOURCE_NAMES:
                    raise ValueError(f"Project '{pid}' invalid finance source '{src}'")
                knd = entry.get("kind")
                if knd not in FINANCE_KINDS:
                    raise ValueError(f"Project '{pid}' invalid finance kind '{knd}'")
                sh = entry.get("share")
                if sh is None or not (0.0 < float(sh) < 1.0):
                    raise ValueError(f"Project '{pid}' finance share must be in (0, 1), got {sh}")
                tot_share += float(sh)
            if not (tot_share < 1.0):
                raise ValueError(f"Project '{pid}' sum of finance shares must be < 1, got {tot_share}")

    return data


def live_cfg(cfg: dict, label: str) -> dict:
    """T-0087: a project with `active_from` after `label` does not exist yet (it is not in the state, the month's output or any total), so a run before
    the 1954 projects were added reproduces the approved months exactly. Returns cfg itself when nothing is filtered."""
    projs = cfg.get("projects", [])
    keep = [p for p in projs if str(p.get("active_from", "")) <= label]
    if len(keep) == len(projs):
        return cfg
    out = dict(cfg)
    out["projects"] = keep
    return out


def _fresh_project_state(p: dict) -> dict:
    return {"status": "planned", "start_label": None, "months_total": None, "months_done": 0, "cost_actual": None, "fund_need": None,
            "fund_paid": 0.0, "stalled_months": 0, "wait_loan_months": 0, "wait_budget_months": 0, "opened_label": None,
            "fund_covers_loan": False, "fund_first": False,
            "finance": {str(i): "pending" for i, _ in enumerate(p.get("finance", []))},
            "finance_wait": {str(i): 0 for i, _ in enumerate(p.get("finance", []))}}


def _months_between(a: str, b: str) -> int:
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])


def works_output(cfg: dict, state: dict, label: str, ramp_months: int) -> dict | None:
    """T-0087 item 1: the acres in use from the irrigation and flood-control projects, or None when cfg has none (so the output is absent before 1954).
    A project counts from the month after it completes (status "complete" or "open"), linearly over `ramp_months` (A-IR3)."""
    ps = [p for p in cfg.get("projects", []) if p.get("kind") in IRRIGATION_KINDS]
    if not ps:
        return None
    tot = {"irrigated_acres": 0.0, "protected_acres": 0.0, "stabilised_acres": 0.0}
    by = {}
    for p in ps:
        st = state["projects"].get(p["id"], {})
        if st.get("status") not in ("complete", "open") or not st.get("done_label"):
            continue
        frac = min(1.0, max(0.0, _months_between(st["done_label"], label) / float(max(1, ramp_months))))
        by[p["id"]] = frac
        for k in tot:
            tot[k] += float(p.get(k, 0.0) or 0.0) * frac
    return {**tot, "by_project": by}


def new_state(cfg: dict) -> dict:
    """{"accounts": {a: 0.0 for a in ACCOUNTS},
        "projects": {p["id"]: {"status": "planned", "start_label": None, "months_total": None, "months_done": 0,
                               "cost_actual": None, "fund_need": None, "fund_paid": 0.0, "stalled_months": 0,
                               "wait_loan_months": 0, "wait_budget_months": 0, "opened_label": None,
                               "fund_covers_loan": False,
                               "finance": {str(i): "pending" for i, _ in enumerate(p.get("finance", []))},
                               "finance_wait": {str(i): 0 for i, _ in enumerate(p.get("finance", []))}} for p in cfg["projects"]},
        "private": {"outstanding": 0.0, "capital": 0.0, "lent_total": 0.0, "defaults_total": 0.0},
        "running_total_lakh": 0.0,
        "loans": [],
        "debt_paid": {}}"""
    return {
        "accounts": {a: 0.0 for a in ACCOUNTS},
        "projects": {
            p["id"]: {
                "status": "planned",
                "start_label": None,
                "months_total": None,
                "months_done": 0,
                "cost_actual": None,
                "fund_need": None,
                "fund_paid": 0.0,
                "stalled_months": 0,
                "wait_loan_months": 0,
                "wait_budget_months": 0,
                "opened_label": None,
                "fund_covers_loan": False,
                "fund_first": False,
                "finance": {str(i): "pending" for i, _ in enumerate(p.get("finance", []))},
                "finance_wait": {str(i): 0 for i, _ in enumerate(p.get("finance", []))},
            }
            for p in cfg.get("projects", [])
            if "active_from" not in p                      # T-0087: the later projects join the state in their first month (month_step)
        },
        "private": {
            "outstanding": 0.0,
            "capital": 0.0,
            "lent_total": 0.0,
            "defaults_total": 0.0,
        },
        "running_total_lakh": 0.0,
        "loans": [],
        "debt_paid": {},
    }


def risk_for(cfg: dict, kind: str) -> dict:
    """cfg["risk"][kind] if present, else cfg["risk"]["default"]."""
    risk_dict = cfg.get("risk", {})
    if kind in risk_dict:
        return risk_dict[kind]
    return risk_dict.get("default", {})


def draw_build(cfg: dict, project: dict, rng) -> tuple[int, float]:
    """(months_total, cost_actual) for a project that starts now. r = risk_for(cfg, project["kind"]).
    If any of r's four values is None: return (int(project["build_months"]), float(project["cost_lakh"])) and draw
    nothing. Else, in this order, delay = rng.lognormal(math.log(r["delay_median"]), r["delay_sigma"]) and
    overrun = rng.lognormal(math.log(r["overrun_median"]), r["overrun_sigma"]);
    return (max(1, round(project["build_months"] * delay)), project["cost_lakh"] * overrun)."""
    r = risk_for(cfg, project.get("kind", ""))
    keys = ("delay_median", "delay_sigma", "overrun_median", "overrun_sigma")
    if any(r.get(k) is None for k in keys):
        return int(project["build_months"]), float(project["cost_lakh"])

    delay = rng.lognormal(math.log(float(r["delay_median"])), float(r["delay_sigma"]))
    overrun = rng.lognormal(math.log(float(r["overrun_median"])), float(r["overrun_sigma"]))
    months_total = max(1, round(float(project["build_months"]) * delay))
    cost_actual = float(project["cost_lakh"]) * overrun
    return months_total, cost_actual


def power_balance(cfg: dict, state: dict, label: str) -> dict:
    """{"supply_mw", "base_load_mw", "available_mw", "need_mw", "factor", "skipped"}.
    supply = cfg["power"]["base_mw"] + sum of power_mw over projects with status "open" and kind "hydro"
    + the default supply path (T-0065 item 8, A-DV-P1): each entry of cfg["power"]["default_path"] (when its `enabled` is not false) adds
    its `mw` from its `online` month on, unless the entry's `project` is "open" (the project's own power_mw is then in the sum: counted once).
    If base_load_mw_1951 or base_load_growth_pa is None: base_load = 0.0 and "skipped" = ["power.base_load"]
    (month_step adds it to its own skipped list and leaves the "skipped" key out of out["power"]); else "skipped" = [].
    Else base_load = base_load_mw_1951 * (1 + growth) ** (year - 1951),
    with year = int(label[:4]).
    available = max(0.0, supply - base_load); need = sum of power_need_mw (None counts as 0) over open projects of the
    INDUSTRY_KINDS; factor = 1.0 if need == 0 else min(1.0, available / need)."""
    pw_cfg = cfg.get("power", {})
    supply = float(pw_cfg.get("base_mw", 0.0))
    for p in cfg.get("projects", []):
        if p.get("kind") == "hydro" and state.get("projects", {}).get(p["id"], {}).get("status") == "open":
            supply += float(p.get("power_mw") or 0.0)

    for e in (pw_cfg.get("default_path") or []):
        if e.get("enabled", True) is False or label < str(e["online"]):
            continue
        if e.get("project") and state.get("projects", {}).get(e["project"], {}).get("status") == "open":
            continue                                    # the Development Fund built it: its power_mw is in the sum above
        supply += float(e["mw"])

    bl_1951 = pw_cfg.get("base_load_mw_1951")
    growth = pw_cfg.get("base_load_growth_pa")
    if bl_1951 is None or growth is None:
        base_load = 0.0
        skipped = ["power.base_load"]
    else:
        skipped = []
        year = int(label[:4])
        base_load = float(bl_1951) * ((1.0 + float(growth)) ** (year - 1951))

    thermal = sum(float(p.get("power_mw") or 0.0) for p in cfg.get("projects", [])
                  if p.get("kind") in THERMAL_KINDS and state.get("projects", {}).get(p["id"], {}).get("status") == "open")
    supply += thermal                                    # T-0125 step 3 (A-TH1): a thermal unit adds its MW when it is online
    available = max(0.0, supply - base_load)

    need = 0.0
    for p in cfg.get("projects", []):
        if p.get("kind") in INDUSTRY_KINDS and state.get("projects", {}).get(p["id"], {}).get("status") == "open":
            need += float(p.get("power_need_mw") or 0.0)

    factor = 1.0 if need == 0.0 else min(1.0, available / need)

    res = {
        "supply_mw": float(supply),
        "base_load_mw": float(base_load),
        "available_mw": float(available),
        "need_mw": float(need),
        "factor": float(factor),
        "skipped": skipped,
    }
    if any(p.get("kind") in THERMAL_KINDS for p in cfg.get("projects", [])):
        res["thermal_mw"] = float(thermal)              # only once a thermal project exists in the config, so earlier months keep their record
    return res


HOURS_MONTH = 730.0


def thermal_dispatch(cfg: dict, pw: dict, month: int) -> dict:
    """T-0125 step 3 (A-TH2, A-TH3, weak): the coal unit runs at a floor load factor (`min_cf`) and rises to cover the gap between the demand
    (the base load plus the industrial need) and the hydro supply; in the dry months (`dry_months`) hydro yields only `dry_hydro_factor` of its
    capacity, so the gap opens there first. Coal: `coal_kg_per_kwh` (0.544, the standard Indian plant, [S] World Bank Fuel and Power 1960),
    delivered at `coal_rs_per_t` (Rs 46, the midpoint of Rs 40-52, [W]). Returns the MW online, the load factor, the coal in tonnes and Rs lakh."""
    th = cfg.get("thermal") or {}
    cap = float(pw.get("thermal_mw", 0.0))
    if cap <= 0.0 or not th:
        return {"mw": cap, "cf": 0.0, "kwh": 0.0, "coal_t": 0.0, "coal_lakh": 0.0}
    hydro = float(pw["supply_mw"]) - cap
    if month in [int(x) for x in th.get("dry_months", [])]:
        hydro *= float(th.get("dry_hydro_factor", 1.0))
    gap = max(0.0, float(pw["base_load_mw"]) + float(pw["need_mw"]) - hydro)
    out_mw = min(cap, max(float(th.get("min_cf", 0.0)) * cap, gap))
    cf = out_mw / cap
    kwh = out_mw * 1000.0 * HOURS_MONTH
    coal_t = kwh * float(th["coal_kg_per_kwh"]) / 1000.0
    return {"mw": cap, "cf": cf, "kwh": kwh, "coal_t": coal_t, "coal_lakh": coal_t * float(th["coal_rs_per_t"]) / 1.0e5}


def project_flows(cfg: dict, state: dict, label: str, power_factor: float, struck: set, thermal: dict | None = None, facts: dict | None = None,
                  caps: dict | None = None) -> dict:
    """T-0125 step 2 (G2, A-IN1-A-IN4): what the new works put into the economy this month, Rs lakh a month. Only a project with `output_lakh`
    counts (the old rows keep their physical output_value). A project online yields output_lakh / 12 x the ramp (linear over `ramp_months` from
    `ramp_start`) x the power factor (a plant that is short of power makes less), nothing in a strike month. `export_share` of it goes abroad by
    destination (`export_dest`, shares of the exports) and `export_good` names the line (tyres, cloth); `inputs` are tonnes a year at full run
    (rubber_t, cotton_t) with `cotton_price_rs_t` and the `cotton_from` clause. Jobs count at the ramp. Returns the totals and the lines."""
    tot: dict = {"output_lakh": 0.0, "jobs": 0.0, "exports": {}, "rubber_t": 0.0, "cotton_t": 0.0, "cotton_india_lakh": 0.0, "cotton_abroad_lakh": 0.0,
                 "by_project": {}}
    tot["light_entry_mult"] = 1.0
    tot["light_hurdle_relief"] = 0.0
    act = cfg.get("foreign_investment_act") or {}
    if act and label >= str(act["from"]):                  # B1 (A-IN9): the five-year tax holiday for new export factories lowers the light firms' hurdle
        tot["light_hurdle_relief"] += float(act.get("light_hurdle_relief", 0.0))
    for p in cfg.get("projects", []):
        pst = state["projects"].get(p["id"], {})
        if p.get("light_entry_mult") and pst.get("status") == "open":              # D2 (A-IN10): the Kottayam estate raises the light firms' entry rate
            tot["light_entry_mult"] *= float(p["light_entry_mult"])
        if p.get("export_add_lakh_pa") and pst.get("status") in ("running", "open"):   # F1 (A-IN11): the handloom export scheme adds exports, rising over its first year
            ramp = min(1.0, (_months_between(pst.get("start_label") or label, label) + 1.0) / 12.0)
            d = tot["exports"].setdefault(p.get("export_good") or "traditional_mfg", {})
            for dest, sh in (p.get("export_dest") or {"west": 1.0}).items():
                d[dest] = d.get(dest, 0.0) + float(p["export_add_lakh_pa"]) / 12.0 * ramp * float(sh)
        if p.get("output_lakh") is None:
            continue
        if pst.get("status") != "open":
            continue
        ramp_m = float(p.get("ramp_months", 12))
        since = _months_between(pst.get("opened_label") or label, label)
        ramp = min(1.0, (since + 1.0) / max(1.0, ramp_m))
        f = ramp * float(power_factor) * (0.0 if p["id"] in struck else 1.0)
        out_m = float(p["output_lakh"]) * f / 12.0
        tot["output_lakh"] += out_m
        tot["jobs"] += float(p.get("jobs") or 0.0) * ramp
        xs = float(p.get("export_share") or 0.0)
        good = p.get("export_good") or "manufactures"
        for dest, sh in (p.get("export_dest") or {}).items():
            amt = out_m * xs * float(sh)
            if amt:
                d = tot["exports"].setdefault(good, {})
                d[dest] = d.get(dest, 0.0) + amt
        inp = p.get("inputs") or {}
        tot["rubber_t"] += float(inp.get("rubber_t", 0.0)) * f / 12.0
        ct = float(inp.get("cotton_t", 0.0)) * f / 12.0
        if ct:
            tot["cotton_t"] += ct
            cost = ct * float(inp.get("cotton_price_rs_t", 1700.0)) / 1.0e5
            clause = (facts or {}).get(inp.get("cotton_fact")) in (inp.get("cotton_ok") or [])
            if clause:                                       # F2: India's clause grants the cotton at the home price
                tot["cotton_india_lakh"] += cost
            else:                                            # else imported from abroad, dearer by `cotton_abroad_premium` (A-IN6, weak)
                tot["cotton_abroad_lakh"] += cost * (1.0 + float(inp.get("cotton_abroad_premium", 0.15)))
        tot["by_project"][p["id"]] = round(out_m, 4)
    tot["uncapped"] = {g: dict(d) for g, d in tot["exports"].items()}
    for (good, dest), cap in (caps or {}).items():         # A-IN12: a Western ceiling caps the named export; the rest stays at home
        d = tot["exports"].get(good, {})
        if dest in d:
            d[dest] = min(d[dest], float(cap) / 12.0)
    if thermal is not None:
        tot["thermal"] = thermal
    return tot


def month_step(
    cfg: dict,
    state: dict,
    label: str,
    transfer_lakh: float,
    facts: dict,
    revenue_now: float | None,
    revenue_base: float | None,
    rng,
    strike_mult: float = 1.0,
    caps: dict | None = None,
) -> tuple[dict, dict]:
    """One month. Never changes `state` in place (copy.deepcopy first). Returns (new_state, out)."""
    if label < cfg.get("act_from", "1951-08"):
        return copy.deepcopy(state), {"label": label, "active": False}

    cfg = live_cfg(cfg, label)
    st = copy.deepcopy(state)
    for p in cfg.get("projects", []):                      # T-0087: a World saved before a project existed gets its fresh record
        if p["id"] not in st["projects"]:
            st["projects"][p["id"]] = _fresh_project_state(p)
    if "loans" not in st:
        st["loans"] = []
    if "debt_paid" not in st:
        st["debt_paid"] = {}
    for p in cfg.get("projects", []):
        pid = p["id"]
        pst = st["projects"].get(pid)
        if pst is not None:
            if "finance" not in pst:
                pst["finance"] = {str(i): "pending" for i, _ in enumerate(p.get("finance", []))}
            if "finance_wait" not in pst:
                pst["finance_wait"] = {str(i): 0 for i, _ in enumerate(p.get("finance", []))}
            if "fund_first" not in pst:
                pst["fund_first"] = False

    skipped: list[str] = []
    events: list[dict] = []
    spent_lakh: dict[str, float] = {a: 0.0 for a in ACCOUNTS}
    reimbursed_lakh = 0.0

    # 2. Credit the transfer
    accounts = st["accounts"]
    total = sum(cfg.get("accounts", {}).values())
    credited: dict[str, float] = {}
    for a in ACCOUNTS:
        share = cfg.get("accounts", {}).get(a, 0.0)
        amt = float(transfer_lakh) * share / total if total > 0.0 else 0.0
        accounts[a] += amt
        credited[a] = amt

    # 3. Private credit line
    pc = cfg.get("private_credit", {})
    pc_keys = ("lend_max_lakh_pa", "loan_years", "interest_pa", "default_pa")
    if any(pc.get(k) is None for k in pc_keys):
        skipped.append("private_credit")
        lend = 0.0
        repay = 0.0
        defaults = 0.0
        interest = 0.0
        private_output_lakh_pa = 0.0
        private_jobs = 0.0
    else:
        priv = st["private"]
        outstanding = priv["outstanding"]
        capital = priv["capital"]
        lent_total = priv["lent_total"]
        defaults_total = priv["defaults_total"]

        defaults = outstanding * float(pc["default_pa"]) / 12.0
        outstanding -= defaults

        repay = outstanding / (float(pc["loan_years"]) * 12.0)
        interest = outstanding * float(pc["interest_pa"]) / 12.0
        outstanding -= repay
        accounts["private_credit"] += repay + interest

        lend = min(accounts["private_credit"], float(pc["lend_max_lakh_pa"]) / 12.0)
        accounts["private_credit"] -= lend
        outstanding += lend
        capital += lend - defaults
        lent_total += lend
        defaults_total += defaults

        priv["outstanding"] = outstanding
        priv["capital"] = capital
        priv["lent_total"] = lent_total
        priv["defaults_total"] = defaults_total

        if pc.get("output_per_lakh_capital") is None:
            private_output_lakh_pa = 0.0
            skipped.append("private_credit.output")
        else:
            private_output_lakh_pa = capital * float(pc["output_per_lakh_capital"])

        if pc.get("jobs_per_lakh_capital") is None:
            private_jobs = 0.0
            skipped.append("private_credit.jobs")
        else:
            private_jobs = capital * float(pc["jobs_per_lakh_capital"])

    # 4. Start projects
    external_secured_lakh = 0.0
    external_loan_lakh = 0.0
    external_grant_lakh = 0.0
    for p in cfg.get("projects", []):
        pid = p["id"]
        pst = st["projects"][pid]
        if pst["status"] == "planned":
            is_prog = bool(p.get("programme"))
            if (not is_prog and p.get("cost_lakh") is None) or (is_prog and p.get("annual_lakh") is None):
                skipped.append(f"project.{pid}")
                continue

            if label < p["start"]:
                continue

            if is_prog:
                pst["status"] = "running"
                pst["start_label"] = label
                continue

            has_finance = bool(p.get("finance"))
            if p.get("build_months") is None or (p.get("fund_share") is None and not is_prog and not has_finance):
                skipped.append(f"project.{pid}")
                continue

            if has_finance:
                fin_list = p["finance"]
                st_fin = pst["finance"]
                st_wait = pst["finance_wait"]
                for i, entry in enumerate(fin_list):
                    k = str(i)
                    if st_fin.get(k) == "pending":
                        v = ("fixed" if entry.get("fixed") else (facts.get(entry["fact"]) if facts is not None else None))      # T-0125: a leg that is always in (the promoting group's equity)
                        ok = (["fixed"] if entry.get("fixed") else entry.get("ok", []))
                        refused = entry.get("refused", [])
                        wait_max = entry.get("wait_max_months", cfg.get("loan_wait_max_months", 24))
                        if v in ok:
                            st_fin[k] = "secured"
                            events.append({
                                "kind": "finance secured",
                                "id": pid,
                                "name": p["name"],
                                "label": label,
                                "source": entry["source"],
                                "share": float(entry["share"]),
                            })
                        elif v in refused or st_wait.get(k, 0) >= wait_max:
                            st_fin[k] = "refused"
                            if v not in entry.get("silent_on", []):   # A-DV-F1: a leg the other leg of the same answer replaces ends silently
                                events.append({
                                    "kind": "finance refused",
                                    "id": pid,
                                    "name": p["name"],
                                    "label": label,
                                    "source": entry["source"],
                                    "outcome": v,
                                })
                        else:
                            st_wait[k] = st_wait.get(k, 0) + 1
                            if st_wait[k] == 1:
                                events.append({
                                    "kind": "waiting for finance",
                                    "id": pid,
                                    "name": p["name"],
                                    "label": label,
                                    "source": entry["source"],
                                })

                start_before = bool(p.get("start_before_finance"))
                if any(st_fin.get(str(i)) == "pending" for i in range(len(fin_list))) and not start_before:
                    continue

                secured_share = sum(
                    float(entry["share"])
                    for i, entry in enumerate(fin_list)
                    if st_fin.get(str(i)) == "secured"
                )
                fund_share_eff = 1.0 - secured_share
                months_total, cost_actual = draw_build(cfg, p, rng)
                fund_need = cost_actual * fund_share_eff
                pst["months_total"] = months_total
                pst["cost_actual"] = cost_actual
                pst["fund_need"] = fund_need
                pst["status"] = "building"
                pst["start_label"] = label
                if start_before:
                    pst["fund_first"] = True

                for i, entry in enumerate(fin_list):
                    if st_fin.get(str(i)) == "secured":
                        sh = float(entry["share"])
                        amount = cost_actual * sh
                        external_secured_lakh += amount
                        if entry.get("kind") in DEBT_KINDS:
                            external_loan_lakh += amount
                            st["loans"].append({
                                "project": pid,
                                "source": entry["source"],
                                "principal": amount,
                                "outstanding": amount,
                                "rate_pct": entry.get("rate_pct"),
                                "maturity_years": entry.get("maturity_years"),
                                "grace_years": entry.get("grace_years"),
                                "start_year": int(label[:4]),
                            })
                        else:
                            external_grant_lakh += amount

                events.append({"kind": "start", "id": pid, "name": p["name"], "label": label})
            else:
                # loan check
                if p.get("loan_fact"):
                    lf = p["loan_fact"]
                    v = facts.get(lf["name"]) if facts is not None else None
                    refused = lf.get("refused", [])
                    ok = lf.get("ok", [])
                    loan_wait_max = cfg.get("loan_wait_max_months", 24)
                    if v in refused or pst["wait_loan_months"] >= loan_wait_max:
                        pst["fund_covers_loan"] = True
                        events.append({"kind": "finance", "id": pid, "name": p["name"], "label": label})
                    elif v not in ok:
                        pst["wait_loan_months"] += 1
                        if pst["wait_loan_months"] == 1:
                            events.append({"kind": "waiting for the loan", "id": pid, "name": p["name"], "label": label})
                        continue

                # start
                months_total, cost_actual = draw_build(cfg, p, rng)
                share = 1.0 if pst["fund_covers_loan"] else float(p["fund_share"])
                fund_need = cost_actual * share
                pst["months_total"] = months_total
                pst["cost_actual"] = cost_actual
                pst["fund_need"] = fund_need
                pst["status"] = "building"
                pst["start_label"] = label
                events.append({"kind": "start", "id": pid, "name": p["name"], "label": label})

    # 4b. Later finance for fund_first projects
    for p in cfg.get("projects", []):
        pid = p["id"]
        pst = st["projects"][pid]
        if not pst.get("fund_first"):
            continue
        if pst["status"] not in ("building", "complete", "open"):
            continue
        if pst.get("start_label") == label:
            continue

        fin_list = p.get("finance", [])
        st_fin = pst["finance"]
        st_wait = pst["finance_wait"]
        cost_actual = float(pst["cost_actual"])

        for i, entry in enumerate(fin_list):
            k = str(i)
            if st_fin.get(k) == "pending":
                v = facts.get(entry["fact"]) if facts is not None else None
                ok = entry.get("ok", [])
                refused = entry.get("refused", [])
                wait_max = entry.get("wait_max_months", cfg.get("loan_wait_max_months", 24))
                if v in ok:
                    st_fin[k] = "secured"
                    sh = float(entry["share"])
                    amount = cost_actual * sh
                    accounts[p["account"]] += amount
                    reimbursed_lakh += amount
                    external_secured_lakh += amount
                    if entry.get("kind") in DEBT_KINDS:
                        external_loan_lakh += amount
                        st["loans"].append({
                            "project": pid,
                            "source": entry["source"],
                            "principal": amount,
                            "outstanding": amount,
                            "rate_pct": entry.get("rate_pct"),
                            "maturity_years": entry.get("maturity_years"),
                            "grace_years": entry.get("grace_years"),
                            "start_year": int(label[:4]),
                        })
                    else:
                        external_grant_lakh += amount
                    events.append({
                        "kind": "finance secured",
                        "id": pid,
                        "name": p["name"],
                        "label": label,
                        "source": entry["source"],
                        "share": sh,
                    })
                    events.append({
                        "kind": "repaid",
                        "id": pid,
                        "name": p["name"],
                        "label": label,
                        "source": entry["source"],
                        "amount": amount,
                    })
                elif v in refused or st_wait.get(k, 0) >= wait_max:
                    st_fin[k] = "refused"
                    if v not in entry.get("silent_on", []):   # A-DV-F1: a leg the other leg of the same answer replaces ends silently
                        events.append({
                            "kind": "finance refused",
                            "id": pid,
                            "name": p["name"],
                            "label": label,
                            "source": entry["source"],
                            "outcome": v,
                        })
                else:
                    st_wait[k] = st_wait.get(k, 0) + 1

    # 5. Pay for building projects and programmes
    # Optional (1951 industry-account choice): `overdraft` {account: {limit_lakh, rate_pa}} lets an account go
    # negative down to -limit, a bank loan against the Fund's future transfers; interest is added to the debt monthly.
    # A project with `priority: true` that stalls stops every later project of its account from paying that month.
    overdraft = cfg.get("overdraft") or {}
    overdraft_interest: dict[str, float] = {a: 0.0 for a in ACCOUNTS}
    for a, od in overdraft.items():
        if accounts[a] < 0.0:
            # same arithmetic as before; the amount is also reported (T-0048 item 5: the ledger posts it)
            overdraft_interest[a] = -accounts[a] * float(od["rate_pa"]) / 12.0
            accounts[a] -= overdraft_interest[a]
    blocked: set[str] = set()
    for p in cfg.get("projects", []):
        pid = p["id"]
        pst = st["projects"][pid]
        acc_name = p["account"]
        if pst["status"] == "building":
            due = pst["fund_need"] / pst["months_total"]
            floor = -float(overdraft[acc_name]["limit_lakh"]) if acc_name in overdraft else 0.0
            if acc_name not in blocked and accounts[acc_name] - due >= floor:
                accounts[acc_name] -= due
                spent_lakh[acc_name] += due
                pst["fund_paid"] += due
                pst["months_done"] += 1
                if pst.get("_stalled_run", 0) and label >= str(cfg.get("resume_event_from", "1960-01")):
                    events.append({"kind": "resumed", "id": pid, "name": p["name"], "label": label})     # C5 (A-DV-R1): no "finished" straight after "stalls"
                pst["_stalled_run"] = 0
                if pst["months_done"] >= pst["months_total"]:
                    pst["status"] = "complete"
                    pst["done_label"] = label
                    events.append({"kind": "complete", "id": pid, "name": p["name"], "label": label})
            else:
                if p.get("priority"):
                    blocked.add(acc_name)
                pst["stalled_months"] += 1
                stalled_run = pst.get("_stalled_run", 0) + 1
                pst["_stalled_run"] = stalled_run
                if stalled_run == 1:
                    events.append({"kind": "stalled", "id": pid, "name": p["name"], "label": label})
        elif pst["status"] == "running" and p.get("programme"):
            due = float(p.get("annual_lakh") or 0.0) / 12.0
            pay = max(0.0, min(due, accounts[acc_name]))
            accounts[acc_name] -= pay
            spent_lakh[acc_name] += pay
            pst["fund_paid"] += pay

    # 6. Open completed projects
    # Running programmes add their running_cost_lakh once in the month they start
    for p in cfg.get("projects", []):
        pid = p["id"]
        pst = st["projects"][pid]
        if p.get("programme") and pst["status"] == "running" and pst["start_label"] == label:
            rc = p.get("running_cost_lakh")
            if rc is not None:
                st["running_total_lakh"] += float(rc)

    has_complete = any(st["projects"][p["id"]]["status"] == "complete" for p in cfg.get("projects", []))
    if has_complete:
        if revenue_now is None or revenue_base is None:
            room = math.inf
            skipped.append("running_cost_cap")
        else:
            share = float(cfg.get("running_cost_cap", {}).get("share_of_revenue_growth", 0.3333))
            growth = max(0.0, float(revenue_now) - float(revenue_base))
            room = share * growth - st["running_total_lakh"]
    else:
        room = math.inf

    for p in cfg.get("projects", []):
        pid = p["id"]
        pst = st["projects"][pid]
        if pst["status"] == "complete":
            rc = float(p.get("running_cost_lakh") or 0.0)
            if rc <= room:
                pst["status"] = "open"
                pst["opened_label"] = label
                st["running_total_lakh"] += rc
                if room != math.inf:
                    room -= rc
                events.append({"kind": "open", "id": pid, "name": p["name"], "label": label})
            else:
                pst["wait_budget_months"] += 1
                if pst["wait_budget_months"] == 1:
                    events.append({"kind": "waiting for budget room", "id": pid, "name": p["name"], "label": label})

    # 7. Outputs
    pw = power_balance(cfg, st, label)
    for sk in pw.get("skipped", []):
        skipped.append(sk)
    out_power = {k: v for k, v in pw.items() if k != "skipped"}

    industry_output: dict[str, float] = {}
    strikes: list[str] = []
    ps_cfg = cfg.get("plant_strikes")
    if ps_cfg:
        factor = float(ps_cfg["factor"])
        base_pa = float(ps_cfg["base_pa"])
        p_month = 1.0 - math.exp(-(factor * base_pa * float(strike_mult)) / 12.0)
        for p in cfg.get("projects", []):
            if p.get("kind") in INDUSTRY_KINDS and st["projects"][p["id"]]["status"] == "open":
                val = float(p.get("output_value") or 0.0) * float(pw["factor"])
                u = rng.random()
                if u < p_month:
                    industry_output[p["id"]] = 0.0
                    strikes.append(p["id"])
                    events.append({
                        "kind": "strike",
                        "id": p["id"],
                        "name": p["name"],
                        "label": label,
                    })
                else:
                    industry_output[p["id"]] = val
    else:
        for p in cfg.get("projects", []):
            if p.get("kind") in INDUSTRY_KINDS and st["projects"][p["id"]]["status"] == "open":
                val = float(p.get("output_value") or 0.0) * float(pw["factor"])
                industry_output[p["id"]] = val

    th_out = thermal_dispatch(cfg, pw, int(label[5:7])) if "thermal_mw" in pw else None
    flows = project_flows(cfg, st, label, float(pw["factor"]), set(strikes), th_out, facts, caps) if any(p.get("output_lakh") is not None or p.get("kind") in THERMAL_KINDS + SCHEME_KINDS for p in cfg.get("projects", [])) else None

    cdr_cut = sum(
        float(p.get("cdr_cut_per_1000") or 0.0)
        for p in cfg.get("projects", [])
        if p.get("kind") in HEALTH_KINDS and st["projects"][p["id"]]["status"] == "open"
    )

    education_running_lakh = sum(
        float(p.get("running_cost_lakh") or 0.0)
        for p in cfg.get("projects", [])
        if p.get("kind") in EDUCATION_KINDS and st["projects"][p["id"]]["status"] in ("open", "running")
    )

    jobs = sum(
        float(p.get("jobs") or 0.0)
        for p in cfg.get("projects", [])
        if (p.get("kind") in INDUSTRY_KINDS or p.get("kind") == "hydro")
        and st["projects"][p["id"]]["status"] == "open"
    )

    out_private = {
        "outstanding": float(st["private"]["outstanding"]),
        "capital": float(st["private"]["capital"]),
        "lent": float(lend),
        "repaid": float(repay),
        "defaults": float(defaults),
        "interest": float(interest),
        "output_lakh_pa": float(private_output_lakh_pa),
        "jobs": float(private_jobs),
    }

    debt_outstanding_lakh = sum(float(l["outstanding"]) for l in st.get("loans", []))
    for l in st.get("loans", []):
        if l.get("rate_pct") is None or l.get("maturity_years") is None or l.get("grace_years") is None:
            skipped.append("finance.terms")
            break

    works = works_output(cfg, st, label, int((cfg.get("irrigation") or {}).get("ramp_months", 36)))

    out = {
        "label": label,
        "active": True,
        "credited": credited,
        "accounts": {a: float(accounts[a]) for a in ACCOUNTS},
        "private": out_private,
        "projects": {p["id"]: st["projects"][p["id"]]["status"] for p in cfg.get("projects", [])},
        "events": events,
        "power": out_power,
        "industry_output": industry_output,
        "jobs": float(jobs),
        "cdr_cut_per_1000": float(cdr_cut),
        "education_running_lakh": float(education_running_lakh),
        "running_total_lakh": float(st["running_total_lakh"]),
        "spent_lakh": {a: float(spent_lakh[a]) for a in ACCOUNTS},
        "external_secured_lakh": float(external_secured_lakh),
        "external_loan_lakh": float(external_loan_lakh),
        "external_grant_lakh": float(external_grant_lakh),
        "reimbursed_lakh": float(reimbursed_lakh),
        "debt_outstanding_lakh": float(debt_outstanding_lakh),
        "strikes": strikes,
        "overdraft_lakh": {a: max(0.0, -float(accounts[a])) for a in overdraft},
        "overdraft_interest_lakh": {a: float(overdraft_interest[a]) for a in ACCOUNTS},
        "skipped": sorted(list(set(skipped))),
    }
    if works is not None:
        out["works"] = works
    if flows is not None:
        out["flows"] = flows

    return st, out


def interest_due_from_state(state: dict, last_label: str | None) -> dict[int, float]:
    """Rebuild the engine's `interest_due` for a World saved before T-0048 (T-0052 item 7), from the kit's own record.

    debt_service(state, y) stores the interest it computed for year y in state["debt_paid"][str(y)]["interest_lakh"]; the
    engine pays year y's interest in December y (T-0048 item 8). A World saved before that item has the stored interests
    but no `interest_due`, so the interest computed in December y-1 would never be posted. A year is still due when its
    December has not been stepped: y after the year of `last_label` (the last month stepped), or y equal to it with
    last_label before December. last_label None (no month stepped): every stored year is due. Returns {year: Rs lakh},
    only the years with interest above zero."""
    due: dict[int, float] = {}
    last_y = int(last_label[:4]) if last_label else None
    last_m = int(last_label[5:7]) if last_label else None
    for ystr, tot in (state.get("debt_paid") or {}).items():
        y = int(ystr)
        interest = float(tot.get("interest_lakh", 0.0))
        if interest <= 0.0:
            continue
        if last_y is None or y > last_y or (y == last_y and last_m < 12):
            due[y] = interest
    return due


def debt_service(state: dict, year: int) -> tuple[dict, dict]:
    """Debt service due in `year` on every loan in state["loans"], and the state after paying it (deep copy; the
    input is not changed). For each loan with no None among rate_pct, maturity_years and grace_years:
      age = year - start_year (a loan signed in 1952 has age 1 in 1953);
      if age < 1: nothing is due;
      interest = outstanding * rate_pct / 100;
      repay = 0.0 if age <= grace_years else min(outstanding, principal / (maturity_years - grace_years));
      outstanding -= repay.
    Loans with a None term are skipped (no service). Returns (new_state, {"year": year, "interest_lakh",
    "principal_lakh", "total_lakh", "by_loan": [{"project", "source", "interest", "repay", "outstanding"}]}).
    new_state["debt_paid"][str(year)] = the totals dict without "by_loan". If str(year) is already in
    state["debt_paid"], return (copy of state, that stored dict with "by_loan": []) and change nothing (so calling it
    twice for the same year never pays twice)."""
    new_state = copy.deepcopy(state)
    if "loans" not in new_state:
        new_state["loans"] = []
    if "debt_paid" not in new_state:
        new_state["debt_paid"] = {}

    year_str = str(year)
    if year_str in new_state["debt_paid"]:
        stored = dict(new_state["debt_paid"][year_str])
        stored["by_loan"] = []
        return new_state, stored

    interest_total = 0.0
    principal_total = 0.0
    by_loan = []

    for loan in new_state["loans"]:
        if (
            loan.get("rate_pct") is None
            or loan.get("maturity_years") is None
            or loan.get("grace_years") is None
        ):
            continue

        age = year - int(loan["start_year"])
        if age < 1:
            by_loan.append({
                "project": loan["project"],
                "source": loan["source"],
                "interest": 0.0,
                "repay": 0.0,
                "outstanding": float(loan["outstanding"]),
            })
            continue

        interest = float(loan["outstanding"]) * float(loan["rate_pct"]) / 100.0
        if age <= int(loan["grace_years"]):
            repay = 0.0
        else:
            repay = min(
                float(loan["outstanding"]),
                float(loan["principal"]) / (int(loan["maturity_years"]) - int(loan["grace_years"])),
            )

        loan["outstanding"] = float(loan["outstanding"]) - repay
        interest_total += interest
        principal_total += repay

        by_loan.append({
            "project": loan["project"],
            "source": loan["source"],
            "interest": float(interest),
            "repay": float(repay),
            "outstanding": float(loan["outstanding"]),
        })

    totals = {
        "year": year,
        "interest_lakh": float(interest_total),
        "principal_lakh": float(principal_total),
        "total_lakh": float(interest_total + principal_total),
    }
    new_state["debt_paid"][year_str] = copy.deepcopy(totals)

    res = dict(totals)
    res["by_loan"] = by_loan
    return new_state, res
