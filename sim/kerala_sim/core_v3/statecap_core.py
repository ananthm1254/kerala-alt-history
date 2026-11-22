"""statecap_core (round 3, V3-69; design collab/core-v3/ROUND3-ENGINES.md section 2, Neon round 3 engine 2): state capacity and implementation.

A REPORTER (BRIEF section 10): it publishes m["statecap"] and moves no lever and no money, so a run with statecap.on = 1 is the old path. A later
switch (statecap.gate) would apply the gated lever values; that needs the user's approval, because approved canon Acts carry dated effects.
Each month:
  * administrative capacity A: gains from training, public pay above private wages (against 1961), literacy growth and IT; losses from patronage,
    transfer churn and instability (President's Rule months, theta_PR), all measured from their 1961 values so A stays at A0 with nothing changed;
  * corruption K moves toward sigma(rho0 + rho1 rents - rho2 audit - rho3 press - rho4 competition - rho5 A); rents are the licence cut and the
    open-to-ration rice price wedge against 1961; rho0 makes the target K0 at the baseline;
  * every Act or measure on the legislature register (when the legislature core is on) gets a record: the lag before enforcement, coverage C on a
    logistic toward C_max = (A / a_ref)(1 - psi_R R) at speed r A, resistance R (stakes during the lag and freezes, less the beneficiaries' organisation),
    a litigation freeze (expected share frozen in a plain run, a draw on sim.rng("statecap") with shocks; at most 60 months), leakage
    L = clip(L_min + phi_K K (1 - 0.5 A) - phi_org Org, 0, 0.8), and for each applied set_param effect the value it would take if gated,
    old + C (new - old);
  * PDS leakage on the same formula (L_min fixed so 1961 gives statecap.pds_leak0) and Plan absorption (0.5 + 0.6 A) / (0.5 + 0.6 A0), reported
    beside project_gate (which already delays and withholds the Plan: not applied, so the two do not stack)."""
from __future__ import annotations

import math

import numpy as np

from .education_core import lit_scale


def sig(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-40.0, min(40.0, x))))


def logit(p: float) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def prev_label(label: str) -> str:
    y, m = int(label[:4]), int(label[5:7])
    y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return f"{y:04d}-{m:02d}"


class StateCapCore:
    name = "statecap_core"

    def calibrate(self, sim) -> None:
        L = sim.L
        self.A = self.A0 = float(L("statecap.A0"))
        self.K = self.K0 = float(L("statecap.K0"))
        self.base = None                     # the 1961 inputs, taken in the first month (some are formed only once the month has run)
        self.acts: dict[str, dict] = {}
        self.lit_prev = None
        self.freeze_events: list = []

    def _inputs(self, sim) -> dict:
        s, h, m, L = sim.state, sim.state.hist, sim.m, sim.L
        soc = getattr(sim, "society", None)
        lit = (float(soc.lit) if soc is not None and getattr(soc, "lit", None) is not None else float(L("labour.literacy_fallback"))) * lit_scale(sim)
        p_open = float(h.get("p_dom", np.ones(13))[0]) if "p_dom" in h else 1.0
        wedge = p_open / max(float(L("ration.price")) / max(s.cal.get("ration_price0", float(L("ration.price"))), 1e-9), 1e-9)
        cul = getattr(sim, "culture", None)
        return {"pay": float(h.get("pay_idx", 1.0)) / max(float(h.get("wi", 1.0)), 1e-9), "lit": lit, "lic": float(h.get("lic", 0.0)),
                "wedge": wedge, "press": float(getattr(cul, "press_idx", 1.0)) if cul is not None else 1.0}

    def step(self, sim) -> None:
        s, m, L = sim.state, sim.m, sim.L
        if float(L("statecap.on")) <= 0:
            return
        label = s.label
        x = self._inputs(sim)
        if self.base is None:
            self.base = dict(x)
            self.lit_prev = x["lit"]
            self.rho0 = logit(self.K0) - self._k_x(sim, x, self.A0)
        b = self.base
        # ---- capacity A
        dlit = x["lit"] - self.lit_prev
        self.lit_prev = x["lit"]
        gain = (float(L("statecap.a_train")) * (float(L("statecap.training")) - float(L("statecap.training0"))) + float(L("statecap.a_pay")) * (x["pay"] / b["pay"] - 1.0)
                + float(L("statecap.a_lit")) * dlit + float(L("statecap.a_it")) * float(L("statecap.it")))
        loss = (float(L("statecap.d_A")) * ((float(L("statecap.patronage")) - float(L("statecap.patronage0"))) + float(L("statecap.churn")))
                + float(L("statecap.theta_pr")) * float(L("statecap.instability"))) * self.A          # Neon's theta_PR is itself a monthly rate (0.015)
        self.A = float(np.clip(self.A + gain - loss, 0.1, 1.0))
        # ---- corruption K
        dk = float(L("statecap.k_speed"))
        self.K = float(np.clip((1.0 - dk) * self.K + dk * sig(self.rho0 + self._k_x(sim, x, self.A)), 0.0, 1.0))
        # ---- leakage and absorption
        org = float(L("statecap.org"))
        lmin = float(L("statecap.pds_leak0")) - float(L("statecap.phi_k")) * self.K0 * (1.0 - 0.5 * self.A0) + float(L("statecap.phi_org")) * float(L("statecap.org0"))

        def leak(o: float) -> float:
            return float(np.clip(lmin + float(L("statecap.phi_k")) * self.K * (1.0 - 0.5 * self.A) - float(L("statecap.phi_org")) * o, 0.0, 0.8))
        pds = leak(org)
        absorb = (0.5 + 0.6 * self.A) / (0.5 + 0.6 * self.A0)
        # ---- Acts on the register
        leg = getattr(sim, "legislature", None)
        if leg is not None:
            for rec in leg.register:
                k = rec["by"]
                a = self.acts.get(k)
                if a is None:
                    land = str(rec["id"]).startswith("land")
                    params = [str(f.get("param", "")) for f in rec["effects"] if f.get("type") == "set_param"]
                    fast = bool(params) and all(p.startswith(tuple(L("statecap.fast_prefixes"))) for p in params)     # rate and price measures: the treasury applies them at once
                    stakes = float(L("statecap.stakes_land")) if land else float(L("statecap.stakes"))
                    lag = int(L("statecap.lag_land")) if land else (0 if fast else int(L("statecap.lag")))
                    a = self.acts[k] = {"id": rec["id"], "handled": rec["handled"], "lag": lag, "stakes": stakes, "fast": fast, "C": 0.0, "R": 0.0, "F": 0.0,
                                        "frozen_m": 0, "Cmax": 0.0, "L": 0.0, "eff": {}}
                self._act_step(sim, a, rec, label, leak)
        m["statecap"] = {"A": self.A, "K": self.K, "pds_leak": pds, "plan_absorb": absorb,
                         "acts": {k: {kk: v for kk, v in a.items() if kk != "handled"} for k, a in self.acts.items()},
                         "gate": float(L("statecap.gate"))}

    def _k_x(self, sim, x, A) -> float:
        L, b = sim.L, (self.base or x)
        rents = float(L("statecap.w_lic")) * (x["lic"] - b["lic"]) + float(L("statecap.w_ration")) * (x["wedge"] / b["wedge"] - 1.0)
        return (float(L("statecap.rho_rents")) * rents - float(L("statecap.rho_audit")) * float(L("statecap.audit"))
                - float(L("statecap.rho_press")) * (x["press"] / b["press"] - 1.0) - float(L("statecap.rho_comp")) * float(L("statecap.competition"))
                - float(L("statecap.rho_A")) * A)

    def _act_step(self, sim, a: dict, rec: dict, label: str, leak) -> None:
        L = sim.L
        y0, m0 = int(a["handled"][:4]), int(a["handled"][5:7])
        age = (int(label[:4]) - y0) * 12 + int(label[5:7]) - m0
        org = float(L("statecap.org"))
        a["age"] = age
        in_lag = age < a["lag"]
        if in_lag or a["F"] > 0:
            a["R"] = float(np.clip(a["R"] + float(L("statecap.gamma_r")) * a["stakes"] * (1.0 if in_lag else a["F"]) - float(L("statecap.gamma_mob")) * org * a["R"], 0.0, 1.0))
        p_lit = float(L("statecap.nu_lit")) * a["R"] * (1.0 - float(L("statecap.shield")))
        p_rel = float(L("statecap.p_release"))
        if sim.shocks:
            rng = sim.rng("statecap")
            if a["F"] >= 1.0:
                a["frozen_m"] += 1
                if rng.random() < p_rel or a["frozen_m"] >= 60:
                    a["F"], a["frozen_m"] = 0.0, 0
            elif not in_lag and rng.random() < p_lit:
                a["F"], a["frozen_m"] = 1.0, 1
                self.freeze_events.append({"label": label, "act": a["id"]})
        else:
            a["F"] = float(np.clip(a["F"] * (1.0 - p_rel) + (1.0 - a["F"]) * (0.0 if in_lag else p_lit), 0.0, 1.0))
        a["Cmax"] = float(np.clip(self.A / float(L("statecap.a_ref")) * (1.0 - float(L("statecap.psi_r")) * a["R"]), 0.0, 1.0))      # Neon's A (1 - psi R), scaled so 1961 capacity reaches Neon's 0.85 tenancy coverage
        if not in_lag:
            if a["C"] <= 0.0:
                a["C"] = 0.02
            r = min(0.99, float(L("statecap.r_fast" if a["fast"] else "statecap.r_cov")) * self.A)
            a["C"] = float(np.clip(a["C"] + r * a["C"] * (1.0 - a["C"] / max(a["Cmax"], 1e-9)) * (1.0 - a["F"]), 0.0, 1.0))
        a["L"] = leak(org)
        for f in rec["effects"]:
            if f.get("type") == "set_param" and f.get("state") == "applied" and f["param"] in sim.levers.t:
                old = sim.levers.at(f["param"], prev_label(f["due"]))
                new = sim.levers.at(f["param"], label)
                if isinstance(old, (int, float)) and isinstance(new, (int, float)) and not isinstance(old, bool):
                    a["eff"][f["param"]] = {"old": float(old), "new": float(new), "gated": float(old) + a["C"] * (float(new) - float(old))}
