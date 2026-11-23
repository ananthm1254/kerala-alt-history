"""environment (V3-260, round 12; Neon section 2, review points of NEW-CORES-R12; Hydrogen item 2): forest by district, the Kuttanad salinity and the Thanneermukkom bund, river sand, and the
hazard multipliers that follow from forest loss and the sand deficit.
Switch `env.on` (1). Off: nothing computed reaches another core (puncha, hazard rates, prawn recruitment, the budget); bit-identical. The reports stay in m["environment"] when on.
Forest F_d (ha, nine 1961 districts, a fixed land geography: Idukki, Malappuram and the other later districts are inside Kottayam and Kozhikode; the taluk slots carry people, not forest) starts at
the 1961 tree cover (Hydrogen: 10,800 km2 in 1955, 9,650 in 1965, interpolated; 1961 shares from the 1972 district concentration, GUESS) and moves by
 dF_d = - plantations - other plantations - colonisation - encroachment - reservoirs + regrowth, clipped to [0, F_d0] (F_d0 = the 1961 forest).
Plantations: new estate area of the crop core's vintage areas (rubber, tea, coffee) x the share taken from forest (`env.plant_forest_share`), plus the crops the vintage models do not carry (cardamom,
eucalyptus, state plantations: `env.other_plant_ha_yr`, derived from Hydrogen's 1,150 km2 less the modelled crops); colonisation: dated lever `env.colonisation_ha_yr`; encroachment: eta pop_idx^e
(1 - guard_eff)/(1 - guard_eff0) F/F0, guard_eff = guard_eff0 (budget share / its 1961 value)^0.5 x state capacity (statecap A over A0 when present); reservoirs: dated district lever `env.reservoir_ha_yr`;
regrowth: `env.regrow_ha_yr` (1 + 0.5 (guard budget / 1961 - 1)); the regrowth is the gap between Hydrogen's gross losses (2,910 km2 over 1955-75) and its net tree-cover fall (1,950 km2): the basis is not stated, the
gap is carried as natural regrowth and afforestation (logged V3-260).
Kuttanad: bund completion B follows the dated lever `env.bund` (ramped at 1/`env.bund_ramp` a month) and the reference path B_ref follows `env.bund_ref` (the real record, Phase 1 1965, Phase 2 1975,
which rice.crop_real already carries); salinity S = s(month) (1 - psi_b B) (Q/Q0)^-0.5 in December-May, Q the month's rain ratio. The puncha multiplier for the crop core is the season mean of
(1 - gamma_s S_act) over the same with B_ref, applied to the Kuttanad share of puncha: exactly 1.0 on the default path (no double count with the real crop, BRIEF section 14 point 5), moving only when the bund
lever departs from the record. The prawn recruitment multiplier 1 - gamma_p B goes to fisheries (relative to 1961, B = 0): the bund cut the backwater prawn nursery.
Sand: extraction M_d = min(theta Y_const (1 - reg) w_d, cap_ratio M0_d), deficit D = max(0, D + M - replenishment), replenishment in the monsoon months x the rain ratio.
Hazards: m_flood = 1 + theta_f l^1.3 + theta_s D/D_ref, m_slide = 1 + theta_l l^1.5 x highrange, l = 1 - F/F0, aggregated to statewide multipliers on hazard_core's event rates by lever weights.
Money: guard-budget and bund capex are posted as deviations from the reference (guard share over its 1961 value; bund cost x (dB - dB_ref)) through m["G_purch"] (`pay`, after fiscal.plan); timber and sand
royalties are held (royalty index published). No draws (the rain is the only driver and the world core owns it). Held: forest guards as a payroll cadre, wildlife, timber into construction, mangroves."""
from __future__ import annotations

import numpy as np

DIST = ("trivandrum", "quilon", "alleppey", "kottayam", "ernakulam", "trichur", "palghat", "kozhikode", "cannanore")
ND = len(DIST)
PL = ("rubber", "tea", "coffee")
HA_KM2 = 100.0


class EnvironmentCore:
    name = "environment_core"

    def calibrate(self, sim) -> None:
        L = lambda k: sim.L(k, sim.cut)
        tot = float(L("env.forest_km2_0")) * HA_KM2
        sh = np.asarray(L("env.forest_share0"), float)
        self.F0 = tot * sh / sh.sum()
        self.F = self.F0.copy()
        self.pop0 = float(sim.state.cells.persons.sum())
        self.area_prev = None
        self.q0c = None
        self.B = float(L("env.bund"))
        self.B_ref = float(L("env.bund_ref"))
        self.guard0 = float(L("env.guard_share0"))
        self.A0 = float(L("statecap.A0")) if "statecap.A0" in sim.levers.t else 1.0
        sw = np.asarray(L("env.sand_w"), float)
        self.sw = sw / sw.sum()
        self.M0 = float(L("env.sand_t_year0")) / 12.0 * self.sw
        self.D = np.zeros(ND)
        self.season: list = []                                        # (S_act, S_ref) since the last December
        sim.state.hist["environment"] = {"cum_loss": np.zeros((5, ND)), "puncha": 1.0, "capex": 0.0, "B_prev": self.B}

    @staticmethod
    def _ramp(B: float, tgt: float, months: float) -> float:
        st = 1.0 / max(months, 1.0)
        return float(np.clip(B + np.clip(tgt - B, -st, st), 0.0, 1.0))

    @staticmethod
    def _sal(sim, mo: int, B: float, rr: float) -> float:
        L = sim.L
        s_bar = float(np.asarray(L("env.sal_season"), float)[mo - 1])
        return float(np.clip(s_bar * (1.0 - float(L("env.psi_b")) * B) * rr ** float(L("env.q_exp")), 0.0, 1.0))

    def step(self, sim) -> None:
        """Start of the month, before the crop core: the stocks, the puncha and prawn multipliers, the hazard multipliers."""
        L, m, h = sim.L, sim.m, sim.state.hist
        if float(L("env.on")) <= 0.0:
            return
        z = h["environment"]
        mo = int(sim.state.label[5:7])
        gdp_prev = float(sim.history[-1]["gdp"]) if sim.history else 0.0
        loss0, D0 = 1.0 - self.F / np.maximum(self.F0, 1e-9), self.D.copy()                  # the hazard multipliers read the stocks at the start of the month (1.0 at the cutover)
        # ---- forest
        areas = np.array([float(sim.crop.pl[c].area.sum()) for c in PL]) if hasattr(sim.crop, "pl") else np.zeros(3)
        if self.area_prev is None:
            self.area_prev = areas.copy()
        dA = np.maximum(areas - self.area_prev, 0.0)
        self.area_prev = areas.copy()
        pw = np.asarray(L("env.plant_w"), float)
        pw = pw / pw.sum()
        plant = float((dA * np.asarray(L("env.plant_forest_share"), float)).sum()) * pw
        other = float(L("env.other_plant_ha_yr")) / 12.0 * pw
        colon = float(L("env.colonisation_ha_yr")) / 12.0 * np.asarray(L("env.col_w"), float)
        pop_idx = float(sim.state.cells.persons.sum()) / self.pop0
        gs = float(L("env.guard_share"))
        cap_rel = float(m["statecap"]["A"]) / self.A0 if (isinstance(m.get("statecap"), dict) and float(L("env.cap_link")) > 0.0) else 1.0
        g0 = float(L("env.guard_eff0"))
        geff = float(np.clip(g0 * (gs / self.guard0) ** 0.5 * min(cap_rel, 1.5), 0.0, 0.95))
        encr = float(L("env.encroach_ha_yr0")) / 12.0 * np.asarray(L("env.encroach_w"), float) * pop_idx ** float(L("env.landless_elast")) * (1.0 - geff) / (1.0 - g0) * self.F / self.F0
        res = np.asarray(L("env.reservoir_ha_yr"), float) / 12.0
        regrow = float(L("env.regrow_ha_yr")) / 12.0 * (1.0 + 0.5 * (gs / self.guard0 - 1.0)) * np.asarray(L("env.regrow_w"), float)
        Fn = np.clip(self.F - plant - other - colon - encr - res + regrow, 0.0, self.F0)
        z["cum_loss"] = z["cum_loss"] + np.vstack([plant + other, colon, encr, res, -regrow])
        self.F = Fn
        loss = 1.0 - self.F / np.maximum(self.F0, 1e-9)
        # ---- Kuttanad
        rr = float(np.clip(m.get("rain_ratio", 1.0), 0.4, 2.5))
        ramp = float(L("env.bund_ramp"))
        Bprev, Brefprev = self.B, self.B_ref
        self.B = self._ramp(self.B, float(L("env.bund")), ramp)
        self.B_ref = self._ramp(self.B_ref, float(L("env.bund_ref")), ramp)
        S = self._sal(sim, mo, self.B, rr)
        Sref = self._sal(sim, mo, self.B_ref, rr)
        if mo == 12:
            self.season = []
        if mo in (12, 1, 2, 3, 4):
            self.season.append((S, Sref))
        gs_ = float(L("env.gamma_s"))
        sa = float(np.mean([a for a, _ in self.season])) if self.season else 0.0
        sr = float(np.mean([b for _, b in self.season])) if self.season else 0.0
        m_kut = (1.0 - gs_ * sa) / max(1.0 - gs_ * sr, 1e-9)
        z["puncha"] = 1.0 - float(L("env.kut_puncha_share")) * (1.0 - m_kut) if mo in (3, 4) else 1.0
        m["env_puncha"] = z["puncha"]
        m["env_prawn_est"] = 1.0 - float(L("env.gamma_p")) * self.B
        # ---- sand
        pr = max(float(sim.state.sec.price[8]), 1e-9)
        if self.q0c is None:
            self.q0c = max(float(sim.state.sec.output[8]) / pr, 1e-9)
        idx = float(sim.state.sec.output[8]) / pr / self.q0c
        reg0 = float(sim.L("env.sand_reg", sim.cut))
        Mx = np.minimum(self.M0 * idx * (1.0 - float(L("env.sand_reg"))) / max(1.0 - reg0, 1e-9), float(L("env.sand_cap_ratio")) * self.M0)
        rep = float(np.asarray(L("env.sed_season"), float)[mo - 1]) * float(L("env.sed_ratio")) * float(L("env.sand_t_year0")) * self.sw * float(np.clip(rr, 0.5, 1.5))
        self.D = np.maximum(self.D + Mx - rep, 0.0)
        # ---- hazards
        hr = np.asarray(L("env.highrange"), float)
        m_flood_d = 1.0 + float(L("env.theta_f")) * loss0 ** 1.3 + float(L("env.theta_s")) * D0 / float(L("env.sand_dref"))
        m_slide_d = 1.0 + float(L("env.theta_l")) * loss0 ** 1.5 * hr
        wf, ws = np.asarray(L("env.haz_w_flood"), float), np.asarray(L("env.haz_w_slide"), float)
        mult = np.array([float(wf @ m_flood_d / wf.sum()), float(ws @ m_slide_d / ws.sum()), 1.0])
        m["env_haz"] = mult
        # ---- money: deviations from the reference only
        z["capex"] = float(L("env.bund_cost_lakh")) * ((self.B - Bprev) - (self.B_ref - Brefprev)) + (gs - self.guard0) * gdp_prev
        tot = float(self.F.sum()) / HA_KM2
        m["environment"] = {"forest_km2": tot, "forest_share": tot / float(L("env.area_km2")), "forest_d_km2": self.F / HA_KM2, "loss_d": loss.copy(), "cum_loss_km2": z["cum_loss"].sum(axis=1) / HA_KM2,
                            "bund": self.B, "bund_ref": self.B_ref, "salinity": S, "salinity_ref": Sref, "puncha_loss": gs_ * sa, "puncha_mult": z["puncha"], "prawn_est": m["env_prawn_est"],
                            "sand_deficit_t": float(self.D.sum()), "sand_extraction_t": float(Mx.sum()), "flood_mult": float(mult[0]), "slide_mult": float(mult[1]), "flood_d": m_flood_d.copy(),
                            "slide_d": m_slide_d.copy(), "guard_eff": geff, "capex_lakh": z["capex"], "royalty_idx": tot / (float(self.F0.sum()) / HA_KM2)}

    def pay(self, sim) -> None:
        """After fiscal.plan (which sets G_purch): the capex deviation is posted as government purchases of construction."""
        m = sim.m
        if float(sim.L("env.on")) <= 0.0 or "environment" not in m:
            return
        px = float(np.average(sim.state.sec.price, weights=np.maximum(np.asarray(sim.state.sec.cap, float), 1e-9)))
        c = sim.state.hist["environment"]["capex"] * px
        if c != 0.0:
            m["G_purch"] = m["G_purch"] + c
