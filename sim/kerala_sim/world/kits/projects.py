"""The K6 project kit (D33 section 3.3, A-IF-10..15): pure functions over a register of project dicts, used by the `infra` engine.

A project: {id, kind (hydro|thermal|berth), site, name, division, mw, storage, mt, cost_lakh, months, status (proposed|building|open|rejected),
proposed, started, spent, months_built, cost_actual, months_actual, opened}. Money comes from envelopes (Rs lakh by sub-sector) the engine
fills from the Annual Plan; a project in construction draws cost_actual / months_actual a month from its envelope, and stalls a month when the
envelope is short (the delay is then real). Draws use the World's rng, in the engine's fixed order, so a rerun is exact."""
from __future__ import annotations

import math


def hydro_cost(p: dict, mw: float, storage: bool, cpi_mult: float) -> float:
    """A-IF-11: Rs lakh = MW x cost a MW x (MW / 50)^scale x storage multiplier x CPI multiplier."""
    pr = p["projects"]
    c = float(pr["hydro_cost_lakh_mw"]) * (mw / 50.0) ** float(pr["scale_exponent"])
    if storage:
        c *= float(pr["storage_cost_mult"])
    return mw * c * cpi_mult


def hydro_months(p: dict, mw: float) -> int:
    """A-IF-12: 36 x (MW / 50)^0.3 months."""
    b = p["projects"]["build_months"]
    return max(12, int(round(float(b["base"]) * (mw / 50.0) ** float(b["exponent"]))))


def candidates_power(p: dict, sites: list[dict], register: dict, cpi_mult: float) -> list[dict]:
    """Hydro sites not yet in the register (and whose gate is open), plus a generic thermal unit; each with cost, months and MW, ordered by
    cost a MW (benefit per rupee, A-IF-14 without the regional weight, which the engine applies)."""
    used = {r.get("site") for r in register.values()}
    out = []
    for s in sites:
        if s["id"] in used:
            continue
        gate = (s.get("canon_gate") or "").strip()
        if gate and not (gate in used and register.get(f"infra:{gate}", {}).get("status") in ("building", "open")):
            continue
        mw, st = float(s["mw"]), bool(int(s.get("storage") or 0))
        out.append({"kind": "hydro", "site": s["id"], "name": f"{s['name']} hydro-electric scheme", "division": s["division"], "mw": mw, "storage": st,
                    "cost_lakh": hydro_cost(p, mw, st, cpi_mult), "months": hydro_months(p, mw)})
    th = float(p["projects"]["origination"]["thermal_unit_mw"])
    out.append({"kind": "thermal", "site": None, "name": f"a {th:.0f} MW coal-fired unit", "division": "cochin", "mw": th, "storage": False,
                "cost_lakh": th * float(p["projects"]["thermal_cost_lakh_mw"]) * cpi_mult, "months": int(p["projects"]["build_months"]["thermal"])})
    out.sort(key=lambda c: c["cost_lakh"] / max(c["mw"], 1e-9))
    return out


def needs_approval(p: dict, c: dict, cpi_mult: float) -> bool:
    """IF-U1 (b): over the threshold (at 1958-59 prices), or a hydro scheme above big_hydro_mw, is a proposal."""
    o = p["projects"]["origination"]
    return c["cost_lakh"] / max(cpi_mult, 1e-9) > float(o["approval_threshold_lakh"]) or (c["kind"] == "hydro" and c["mw"] > float(o["big_hydro_mw"]))


def draw_risk(p: dict, kind: str, rng) -> tuple[float, float]:
    """Lognormal (delay, overrun) multipliers by kind (A-51o's values)."""
    r = p["projects"]["risk"].get(kind) or p["projects"]["risk"]["thermal"]
    d = float(r["delay_median"]) * math.exp(float(r["delay_sigma"]) * float(rng.standard_normal()))
    o = float(r["overrun_median"]) * math.exp(float(r["overrun_sigma"]) * float(rng.standard_normal()))
    return max(1.0, d), max(1.0, o)


def start(reg: dict, pid: str, label: str, p: dict, rng) -> dict:
    pr = reg[pid]
    d, o = draw_risk(p, pr["kind"], rng)
    pr.update({"status": "building", "started": label, "months_actual": max(1, int(round(pr["months"] * d))), "cost_actual": pr["cost_lakh"] * o,
               "spent": 0.0, "months_built": 0})
    return pr


def committed_month(reg: dict, envelope: str) -> float:
    """Monthly spend of the projects building against an envelope."""
    return sum(r["cost_actual"] / r["months_actual"] for r in reg.values() if r["status"] == "building" and r["envelope"] == envelope)


def month(reg: dict, env: dict, label: str) -> list[dict]:
    """Each building project draws its month from its envelope; a short envelope stalls it (no month counted). Returns the projects that
    opened this month."""
    opened = []
    for pid in sorted(reg):
        r = reg[pid]
        if r["status"] != "building":
            continue
        need = r["cost_actual"] / r["months_actual"]
        have = env.get(r["envelope"], 0.0)
        if have + 1e-9 < need:
            continue                                     # stalled: the envelope cannot pay this month
        env[r["envelope"]] = have - need
        r["spent"] += need
        r["months_built"] += 1
        if r["months_built"] >= r["months_actual"]:
            r["status"], r["opened"] = "open", label
            opened.append(r)
    return opened
