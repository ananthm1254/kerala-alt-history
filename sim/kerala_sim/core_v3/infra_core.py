"""infra_core (V3-104 to V3-110; collab/core-v3/GROWTH-3.md section 3): the physical infrastructure stocks and what they constrain. Wraps the legacy infra, capacity,
transport and development kernels as stocks (the 1961 seeds are the legacy opening: development.power supply 116.5 MW firm, the 1961 Kerala series of Neon round 9 A and
Hydrogen round 9 scaled to the 1.35x polity) and follows Neon round 9 A. Runs after works_core and the project gate (their completions are the additions), before production.

Stocks (statewide; the taluk keying of BRIEF 14 point 6 is held: Neon A has no taluk data, the divisions come from the same split by population):
  power MW installed (hydro, with firm energy = MW x 0.730 x CF x season x rain^e x condition), grid index, roads (total km, surfaced km), rail route-km, port capacity
  (100 kt a year), irrigated area (thousand ha), piped water (MLD), telephones (thousand lines).
Additions: the gate's completions in construction_utilities (sector 8) and trade_transport (sector 9) split by the dated levers infra.split8 and infra.split9 (a Plan
choice), at the 1961 unit costs of Neon A x the real completion (the gate already holds the FX and labour); the works' MW when a power work opens.
Losses: annual depreciation delta0 per asset, monthly 1-(1-d)^(1/12) (the table's annual rates: Neon's header said monthly), raised to d0 (1 + psi (1-mu)^1.5) when the
maintenance ratio mu < 1 (levers infra.maint, default 1; maintenance spending is inside the budget's purchases, so the money is held, mu is the lever).
Constraints (every one is exactly neutral at the cutover):
  power     rho = firm energy / demand, the priority tiers: domestic and commercial first; industry bears the cut. Output q of sector s x ((1 - omega_s) + omega_s rho_ind).
  irrigation  irr_rel = irrigated area / its real path (infra.irr_ref): HYV adoption (crop_core) and the rice crop (elasticity infra.eps_irr_yield).
  ports     congestion above the free utilisation cuts export volume (market_trade); effective capacity rises with the road and rail stocks (hinterland).
Reported: water coverage (health reads it later: held), telephone waiting list, villages electrified, T&D loss, power-cut index, road density, surfaced share.
Off (infra.on 0): nothing computed or applied."""
from __future__ import annotations

import numpy as np

ASSETS = ("power", "grid", "roads", "rail", "ports", "irrigation", "water", "telecom")
POWER, GRID, ROADS, RAIL, PORTS, IRRIG, WATER, TELECOM = range(8)
FACTOR_EXPONENT = 1.5                                                               # Neon A: gamma_a for every asset


def lv(sim, k):
    return float(sim.L(k))


class InfraCore:
    name = "infra_core"

    def calibrate(self, sim) -> None:
        self.on = float(sim.L("infra.on", sim.cut)) > 0
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        if not self.on:
            return
        L = lambda k: float(sim.L(k, sim.cut))
        v = lambda k: np.asarray(sim.L(k, sim.cut), float)
        self.mw = L("infra.power.mw0")
        self.grid = L("infra.grid.idx0")
        self.roads = L("infra.roads.km0")
        self.surf = L("infra.roads.surfaced0") * self.roads
        self.rail = L("infra.rail.km0")
        pop0 = float(s.marks["pop_total"])
        self.port = 1.0 / L("infra.port.u0")                                         # capacity in units of the cutover traffic (utilisation u0 at the cutover)
        self.nia = L("infra.irrig.kha0")
        self.wat = L("infra.water.cov0") * L("infra.water.lpcd") * pop0 / 1e6        # MLD
        self.tel = L("infra.tel.k0")
        self.cond = np.ones(8)                                                       # the condition index q of each asset
        self.pop0 = pop0
        w = v("infra.power.omega")
        self.omega = w
        out0 = cal["n0"].copy()
        self.ind0 = float((w * out0).sum())                                          # the electricity-using output at the cutover (nominal weights, real base)
        self.q0 = out0
        self.e_dem0 = 1.0
        self.e_sup0 = L("infra.power.slack0")                                        # supply over demand at the cutover (index, demand = 1)
        self.mw_ref = self.mw
        h["infra_irr_rel"] = 1.0
        h["infra_nia_ref0"] = float(sim.L("infra.irr_ref", sim.cut))
        self.rain = []
        self.dep = v("infra.dep0")                                                    # annual delta0 by asset
        self.psi = v("infra.psi")
        # stability bound (Neon A 6.1, read monthly): the worst monthly rate (mu = 0) stays under 0.05
        worst = 1.0 - (1.0 - np.minimum(self.dep * (1.0 + self.psi), 0.95)) ** (1.0 / 12.0)
        assert float(worst.max()) < 0.05 + 1e-12, worst

    # ---- helpers
    def _stocks(self) -> np.ndarray:
        """The eight physical stocks in ASSETS order (roads as surfaced km, the stock that wears)."""
        return np.array([self.mw, self.grid, self.surf, self.rail, self.port, self.nia, self.wat, self.tel], float)

    def _split(self, sim, j: int) -> np.ndarray:
        return np.asarray(sim.L("infra.split8" if j == 8 else "infra.split9"), float)

    def step(self, sim) -> None:
        if not self.on:
            return
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        L = lambda k: float(sim.L(k))
        n = sim.n_month()
        cost = np.asarray(sim.L("infra.cost"), float)                               # lakh (1961 prices) a unit: MW, 100 ckt-km, km, route-km, 100 kt a year, 1000 ha, MLD, 1000 lines
        # ---- depreciation (annual delta0 raised by under-maintenance), monthly
        mu = np.clip(np.asarray(sim.L("infra.maint"), float), 0.0, 1.0)
        d_a = np.minimum(self.dep * (1.0 + self.psi * (1.0 - mu) ** float(sim.L("infra.maint_exp"))), 0.95)     # V3-278 (Neon G7): the wear exponent a lever (was 1.5)
        d_m = 1.0 - (1.0 - d_a) ** (1.0 / 12.0)
        self.cond = np.clip(self.cond - np.asarray(sim.L("infra.alpha_deg"), float) * (1.0 - mu), np.asarray(sim.L("infra.q_min"), float), 1.0)
        self.mw *= 1.0 - d_m[POWER]; self.grid *= 1.0 - d_m[GRID]
        self.roads *= 1.0 - 0.5 * d_m[ROADS]; self.surf *= 1.0 - d_m[ROADS]          # surfaced km wear back to unsurfaced, the total km much less
        self.rail *= 1.0 - d_m[RAIL]
        self.port *= 1.0 - d_m[PORTS]
        self.nia *= 1.0 - d_m[IRRIG]; self.wat *= 1.0 - d_m[WATER]; self.tel *= 1.0 - d_m[TELECOM]
        # ---- additions: the gate's completions by sector (real lakh at 1961 prices), the works' MW
        add = np.zeros(8)
        prod_on = L("infra.prod.on") > 0
        compl_j = m.get("gate_compl_j")
        if compl_j is None and prod_on and L("gate.on") <= 0:                        # V3-271: with the gate off the Plan is a flow; its capital spending by sector still builds stocks
            a = np.asarray(cal.get("alloc_p", np.zeros(13)), float)
            px8 = max(float(np.asarray(m.get("p", np.ones(13)), float)[8]), 1e-9)
            compl_j = {j: float(m.get("Plan", 0.0)) * a[j] / px8 for j in (8, 9) if j < len(a)}
        for j, w in (compl_j or {}).items():
            if int(j) in (8, 9):
                add += float(w) * L("infra.plan_share") * self._split(sim, int(j))
        if prod_on:
            add *= float(m.get("plan_quality", 1.0))                                 # V3-271: project quality (T-0147) scales the assets a rupee of Plan builds
        units = add / np.maximum(cost, 1e-9)
        esc = 1.0 + L("infra.cost_escal") * max(0.0, self.mw - L("infra.power.mw0")) / max(L("infra.power.potential_mw"), 1.0)      # the hydro supply curve: dearer as prime sites go (Neon A 2.4)
        units[POWER] = add[POWER] / cost[POWER] / esc
        if L("works.on") > 0:
            for rid in m.get("works", {}).get("opened", []):
                for r in sim.works.rows:
                    if r["id"] == rid and r.get("mw", 0.0) > 0:
                        units[POWER] += float(r["mw"])
        old = self._stocks()
        ext = np.asarray(sim.L("infra.ext"), float) / 12.0                        # V3-108: additions from outside the Plan (utility borrowing, local bodies, private wells): a share of the cutover stock a year; their money is held (not posted)
        self.mw += units[POWER] + ext[POWER] * L("infra.power.mw0")
        self.grid += ext[GRID] * L("infra.grid.idx0"); self.rail += ext[RAIL] * L("infra.rail.km0")
        self.roads += ext[ROADS] * L("infra.roads.km0"); self.surf += ext[ROADS] * L("infra.roads.km0") * L("infra.roads.surfaced_add")
        self.port += ext[PORTS] / L("infra.port.u0")
        self.nia += ext[IRRIG] * L("infra.irrig.kha0"); self.wat += ext[WATER] * L("infra.water.cov0") * L("infra.water.lpcd") * self.pop0 / 1e6; self.tel += ext[TELECOM] * L("infra.tel.k0")
        self.grid += units[GRID] * 100.0 / L("infra.grid.unit_ckt_km")
        self.rail += units[RAIL]
        self.roads += units[ROADS] * L("infra.roads.km_per_unit"); self.surf += units[ROADS] * L("infra.roads.km_per_unit") * L("infra.roads.surfaced_add")
        self.port += units[PORTS] * 100.0 / L("infra.port.traffic0_kt")
        self.nia += units[IRRIG]; self.wat += units[WATER]; self.tel += units[TELECOM]
        if prod_on:                                                                  # V3-271: new assets come in at condition 1, and maintenance above the threshold restores condition
            new = self._stocks()
            self.cond = np.where(new > old, (self.cond * old + (new - old)) / np.maximum(new, 1e-12), self.cond)
            mu_v = np.broadcast_to(mu, (8,))
            self.cond = np.minimum(1.0, self.cond + L("infra.prod.restore") * np.maximum(0.0, mu_v - L("infra.prod.mu_restore")) * (1.0 - self.cond))
        # ---- the demand for power (index, 1 at the cutover) and the supply
        qn = np.asarray(h.get("q_sa_ema", cal["n0"]), float)
        ysa = float(qn.sum() / cal["n0"].sum())
        pop = float(s.cells.persons.sum()) / self.pop0
        ind = float((self.omega * qn).sum()) / max(self.ind0, 1e-9)
        dom_s = L("infra.power.dom_share")
        trend = (1.0 + L("infra.power.g_elec")) ** (n / 12.0)
        e_dom = dom_s * pop * (ysa / max(pop, 1e-9)) ** L("infra.power.eps_dom") * trend
        e_ind = (1.0 - dom_s) * ind ** L("infra.power.eps_ind") * trend
        e_dem = e_dom + e_ind
        self.rain.append(float(m.get("rain_ratio", 1.0))); del self.rain[:-12]
        rain_f = float(np.mean(self.rain)) ** L("infra.power.rain_elast")
        gl = e_dem / max((self.grid / L("infra.grid.idx0")) * L("infra.grid.slack0"), 1e-9)                  # the load on the grid against its stock
        tdl0 = L("infra.power.tdl")
        tdl = min(L("infra.power.tdl_max"), tdl0 + L("infra.power.tdl_beta") * max(0.0, gl - 1.0) + L("infra.power.tdl_cond") * (1.0 - self.cond[GRID]))
        e_sup = self.e_sup0 * (self.mw * self.cond[POWER] / L("infra.power.mw0")) * rain_f * (1.0 - tdl) / (1.0 - tdl0)
        rho_dom = min(1.0, e_sup / max(e_dom, 1e-9))
        rho_ind = min(1.0, max(0.0, e_sup - rho_dom * e_dom) / max(e_ind, 1e-9))              # the priority tiers: domestic and commercial first, industry bears the cut (Neon A 3.5)
        rho_ind = max(rho_ind, L("infra.power.rho_min"))
        f_pow = 1.0 - self.omega * (1.0 - rho_ind)
        # ---- irrigation against the real path
        nia_ref = float(sim.L("infra.irr_ref")) / h["infra_nia_ref0"] * L("infra.irrig.kha0")
        irr_rel = float(np.clip(self.nia * self.cond[IRRIG] / max(nia_ref, 1e-9), 0.2, 3.0))
        h["infra_irr_rel"] = irr_rel
        # ---- ports: capacity against the traffic, the road and rail stocks as the hinterland
        hint = (max(self.surf, 1e-9) / (L("infra.roads.surfaced0") * L("infra.roads.km0"))) ** 0.7 * (self.rail / L("infra.rail.km0")) ** 0.3
        cap_eff = self.port * self.cond[PORTS] * min(hint ** L("infra.port.eps_hint"), L("infra.port.hint_max"))
        u = float(h.get("infra_trade_real", 1.0)) / max(cap_eff, 1e-9)
        f_port = float(np.clip(1.0 - L("infra.port.loss") * max(0.0, u - L("infra.port.u_free")) / max(1.0 - L("infra.port.u_free"), 1e-9), L("infra.port.f_min"), 1.0))
        # ---- V3-271 (Neon F rank 4): the stocks raise sector capacity, M_s = X_pow^e_pow X_surf^e_surf X_port^e_port, each index 1 at the cutover
        if prod_on:
            h.setdefault("infra_cap_eff0", cap_eff)
            ph = pop if L("infra.prod.per_head") > 0 else 1.0
            x_pow = (0.65 * self.mw * self.cond[POWER] / L("infra.power.mw0") + 0.35 * self.grid * self.cond[GRID] / L("infra.grid.idx0")) / ph
            x_surf = (0.70 * self.surf * self.cond[ROADS] / (L("infra.roads.surfaced0") * L("infra.roads.km0")) + 0.30 * self.rail * self.cond[RAIL] / L("infra.rail.km0")) / ph
            x_port = cap_eff / max(h["infra_cap_eff0"], 1e-12) / ph
            X = np.maximum(np.array([x_pow, x_surf, x_port]), 1e-3)
            E = np.vstack([np.asarray(sim.L(k), float) for k in ("infra.prod.e_pow", "infra.prod.e_surf", "infra.prod.e_port")])
            lx = np.log(X)
            dn = np.asarray(sim.L("infra.prod.dn_scale"), float)                     # V3-278 (Neon G7): below the cutover stock the elasticity is scaled down (condition already cuts power, ports and irrigation directly)
            m["infra_M"] = np.exp(E.T @ np.where(lx < 0.0, dn * lx, lx))
            m["infra_xport"] = float(X[2] ** L("infra.prod.e_xport"))               # export volume bonus from port capacity (applied in market_trade with the capital block)
            m["infra_X"] = X.tolist()
        # ---- reports
        persons = max(float(s.cells.persons.sum()), 1.0)
        wat_cov = float(min(1.0, self.wat * self.cond[WATER] * 1e6 / (L("infra.water.lpcd") * persons) * (1.0 - L("infra.water.loss") * (1.0 - self.cond[WATER]))))
        waiting = max(0.0, L("infra.tel.demand0") * (ysa / max(pop, 1e-9)) ** L("infra.tel.eps") * pop - 0.9 * self.tel * self.cond[TELECOM])
        elec_vill = 1.0 - (1.0 - L("infra.elec.v0")) * float(np.exp(-L("infra.elec.rate") * max(0.0, self.grid / L("infra.grid.idx0") - 1.0)))
        m["infra"] = {"mw": self.mw, "rho_ind": rho_ind, "rho_dom": rho_dom, "pow_mult": f_pow, "e_dem": e_dem, "e_sup": e_sup, "tdl": tdl, "cut_index": 1.0 - rho_ind,
                      "gwh_year": self.mw * 8.76 * L("infra.power.cf") * self.cond[POWER] * rain_f, "roads_km": self.roads, "surfaced_share": self.surf / max(self.roads, 1e-9), "rail_km": self.rail,
                      "port_cap": cap_eff, "port_util": u, "f_port": f_port, "nia": self.nia * self.cond[IRRIG], "irr_rel": irr_rel, "water_cov": wat_cov, "tel_lines": self.tel, "tel_wait": waiting,
                      "villages_electrified": elec_vill, "add": add.tolist(), "units": units.tolist(), "grid": self.grid}

    def after(self, sim) -> None:
        """End of month: the traffic through the ports (real exports plus imports against the cutover) for next month's utilisation."""
        if not self.on:
            return
        h, m = sim.state.hist, sim.m
        p = np.maximum(np.asarray(m["p"], float), 1e-9)
        tr = float((np.asarray(m["X_s"], float) / p).sum()) + float(m["imports_total"]) / max(float(m["E"]) * float(m["import_world"]), 1e-9)
        h.setdefault("infra_traffic0", tr)
        h["infra_trade_real"] = tr / h["infra_traffic0"]
