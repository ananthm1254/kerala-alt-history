"""works_core (V3-88): the Second Plan's named works under construction at the cutover, carried across it as a project pipeline.
The approved World's development register at the cut (status, months done and total) lists the works that were building: at 1961-12 the electric
steel mill, the Walayar cement works, the light-engineering works, the Cochin export processing zone, the Alupuram smelter enlargement and the
Neriamangalam hydro scheme. The legacy opened them in the World and added their output to modern manufacturing; v3 had lost them at the cutover (no
named projects), so the Plan's capital reached only the generic rolling programmes. Each work here progresses by the project gate's speed v a month
(the Plan's freeze delays the works too), opens when its remaining months are done, ramps linearly over its own ramp months, and then
 - adds capacity to modern manufacturing (output / 12 / uref a month at full run),
 - sells its output (domestic part and export part) as extra demand for the sector, so the demand-led sector produces it,
 - replaces imports of intermediates and machinery by `works.import_subst` of its domestic sales (cement, steel, pumps and tyres were imported),
 - and the export processing zone opens a new export line of `works.epz_export_lakh`.
The hydro scheme's 45 MW is held (v3 has no power constraint). Cached at core_v3_out/works_<cut>.pkl from the approved World; off (works.on 0) = nothing."""
from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np
import yaml

from .cuts import OUT

MFG = 7
PROJECTS = Path(__file__).resolve().parents[2] / "params" / "projects.yaml"


def load_works(cut: str) -> list:
    path = OUT / f"works_{cut}.pkl"
    if not path.is_file():
        from .cuts import world as world_at
        w = world_at(cut)
        P = {p["id"]: p for p in yaml.safe_load(PROJECTS.read_text(encoding="utf-8"))["projects"]}
        rows = []
        for k, v in w.by_key["development"].state["projects"].items():
            if v.get("status") != "building" or not v.get("months_total"):
                continue
            p = P.get(k, {})
            rows.append({"id": k, "kind": p.get("kind"), "remaining": float(v["months_total"] - v["months_done"]), "out_lakh_pa": float(p.get("output_lakh") or 0.0),
                         "ramp": float(p.get("ramp_months") or 12), "jobs": float(p.get("jobs") or 0.0), "export_share": float(p.get("export_share") or 0.0),
                         "mw": float(p.get("power_mw") or 0.0), "cost_actual": float(v.get("cost_actual") or 0.0), "start": v.get("start_label")})
        path.write_bytes(pickle.dumps(rows, protocol=4))
    return pickle.loads(path.read_bytes())


class Works:
    name = "works_core"

    def calibrate(self, sim) -> None:
        self.rows = [dict(r, done=0.0, age=None) for r in load_works(sim.cut)]
        self.prev_out = 0.0
        self.prev_epz = 0.0
        self.log = []
        self.lnA = np.zeros(5)
        self.q_prev = None
        self.N = np.full(13, float(sim.L("growth.N0")))

    def _tfp(self, sim) -> None:
        """V3-90: productivity of the demand-led sectors (other_traditional .. finance), read by the pricing core next month as lower unit cost:
        ln A = catch-up (Nelson-Phelps: rate x remaining gap share x literacy ratio) + eps_K ln K (the stock of finished Plan projects)."""
        from .education_core import lit_scale
        h, cal = sim.state.hist, sim.state.cal
        L = lambda k: float(sim.L(k))
        lit = lit_scale(sim)
        n = sim.n_month()
        ratio = np.clip(L("growth.ratio0") * np.exp(self.lnA - L("growth.frontier_g") * n / 12.0), 1e-3, 0.999)          # A / A*: the frontier moves at frontier_g
        qs = np.asarray(h.get("q_sa_ema", np.ones(13)), float)[6:11]
        gY = np.clip((qs / np.maximum(self.q_prev, 1e-9) - 1.0) * 12.0, 0.0, 0.15) if self.q_prev is not None else np.zeros(5)      # annualised output growth of the sector
        self.q_prev = qs.copy()
        verd = np.asarray(sim.L("growth.verdoorn"), float) * gY                                                          # Kaldor-Verdoorn learning by doing
        logi = (L("growth.alpha_H") + L("growth.alpha_fdi") * float(h.get("fdi_gdp", 0.0))) * lit * (1.0 - ratio) * ratio                 # logistic catch-up; V3-95: the FDI term, alpha_fdi x H x FDI/Y (annual share)
        self.lnA = self.lnA + (L("growth.g_inn") + logi + verd) / 12.0
        K = float(cal["gate"]["K"]) if "gate" in cal and L("gate.on") > 0 else 1.0
        tfp = np.ones(13)
        tfp[6:11] = np.exp(self.lnA + L("growth.eps_K") * np.log(max(K, 1e-6)))
        h["growth_tfp"] = tfp
        sim.m["growth_tfp"] = tfp

    def _exporters(self, sim) -> None:
        """V3-91 (Neon round 10 section 1, extensive margin): the exporter mass N of other_traditional and modern_mfg enters with sunk-cost hysteresis,
        dN = eta (1 - N) Phi((ln q_eff - F_eff) / sigma_F) - delta N 1[ln q_eff < 0], q_eff = the real exchange rate (rer q) x (1 + export subsidy);
        the sunk cost F_eff = F0 exp(-theta_epz) once the export processing zone is open."""
        from math import erf, sqrt
        L = lambda k: float(sim.L(k))
        q = float(sim.state.hist.get("rer_q", 1.0))
        sub = np.asarray(sim.L("export.subsidy"), float)
        epz = any(r["kind"] == "estate" and r["age"] is not None for r in self.rows) and L("works.on") > 0
        F = L("growth.F0") * np.exp(-L("growth.theta_epz") * (1.0 if epz else 0.0))
        for j in (6, 7):
            lq = float(np.log(max(q * (1.0 + sub[j]), 1e-6)))
            phi = 0.5 * (1.0 + erf((lq - F) / (L("growth.sigma_F") * sqrt(2.0))))
            self.N[j] = float(np.clip(self.N[j] + L("growth.entry_eta") * (1.0 - self.N[j]) * phi - L("growth.exit_delta") * self.N[j] * (lq < 0.0), 0.02, 1.0))
        sim.m["exporters"] = self.N[[6, 7]].copy()

    def step(self, sim) -> None:
        m, h, s = sim.m, sim.state.hist, sim.state
        L = lambda k: float(sim.L(k))
        z = np.zeros(13)
        m["works"] = {"out_m": 0.0, "epz_m": 0.0, "opened": [], "building": 0}
        self._tfp(sim)
        self._exporters(sim)
        m["works_Nom"], m["works_X"], m["works_Msub"] = z, 0.0, 0.0
        if L("works.on") <= 0:
            return
        v = float(m.get("gate", {}).get("v", 1.0)) if float(sim.L("gate.on")) > 0 else 1.0
        v *= L("works.pace")
        overrun = max(1.0, float(sim.L("plan.overrun"))) if "plan.overrun" in sim.levers.t else 1.0
        out_m = dom_m = exp_m = epz_m = 0.0
        for r in self.rows:
            if r["age"] is None:
                r["done"] += v
                if r["done"] >= r["remaining"] * overrun:
                    r["age"] = 0.0
                    self.log.append((s.label, r["id"]))
                    m["works"]["opened"].append(r["id"])
                else:
                    m["works"]["building"] += 1
                    continue
            else:
                r["age"] += 1.0
            ramp = min(1.0, (r["age"] + 1.0) / max(r["ramp"], 1.0))
            if r["kind"] == "estate":
                epz_m += L("works.epz_export_lakh") / 12.0 * min(1.0, (r["age"] + 1.0) / L("works.epz_ramp"))
                continue
            o = r["out_lakh_pa"] / 12.0 * ramp
            out_m += o
            exp_m += o * r["export_share"]
        dom_m = out_m - exp_m
        m["works"].update({"out_m": out_m, "epz_m": epz_m})
        # capacity: modern manufacturing grows by the change in the works' full-run rate (real lakh a month at the base price, over the sector's utilisation norm)
        d_out = (out_m + epz_m) - (self.prev_out + self.prev_epz)
        self.prev_out, self.prev_epz = out_m, epz_m
        m["works"]["d_cap"] = d_out / float(s.cal["uref"][MFG])                        # V3-268: with cap.v2.on the capital block turns this into capital
        if d_out != 0.0 and not s.cal.get("cap_on"):
            s.sec.cap[MFG] += d_out / float(s.cal["uref"][MFG])
        p7 = float(m["p"][MFG])
        nom = z.copy()
        nom[MFG] = dom_m * p7                                                  # domestic sales of the works' output
        m["works_Nom"], m["works_X"] = nom, (exp_m + epz_m) * p7
        m["works_Msub"] = L("works.import_subst") * dom_m * p7
        m["works"]["jobs"] = float(sum(r["jobs"] * min(1.0, (r["age"] + 1.0) / max(r["ramp"], 1.0)) for r in self.rows if r["age"] is not None and r["kind"] != "estate"))
