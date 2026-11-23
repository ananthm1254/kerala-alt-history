"""urban_ext (V3-216 to V3-226): the urban core's U2 to U4 parts, as plugins of urban_core.UrbanCore (each has monthly, annual, flags, publish).
  LandHousing (U2, lever urban.land.on): urban land conversion from dry land and paddy (lambda_pad), formal and informal dwelling stocks, rents, house and land
      prices; mortgage and informal housing loan demand are PUBLISHED, not posted to the ledger (held: the construction demand they finance is already in the
      construction sector's demand, so posting the whole flow would double count; posting the difference from the cutover path waits for a housing term in the
      investment function). The paddy lost to conversion feeds the rice crop as h["urban_paddy_rel"] against the real path's own paddy decline (crop_core).
  Muni (U3, lever urban.muni.on): the transport graph (kNN road edges and the open rail lines, Dijkstra) is in urban_core._speed; this plugin carries municipal
      finance: property revenue, need, bonds capped at a multiple of revenue, and the share rho of the statewide road growth that reaches each town.
  Census (U4, lever urban.census.on): a beta distribution of village non-farm shares inside each taluk gives the census-town population by the three tests,
      the census-urban share, agglomeration events and the log. Named places are never made here: events carry real taluks and, as PROPOSALS, candidate real
      settlements from the Hydrogen registry.
The primacy, public-housing and FAR stabilisers raise halt-card flags and apply nothing."""
from __future__ import annotations

import hashlib

import numpy as np
from scipy.stats import beta as beta_dist

from .urban_data import N


class LandHousing:
    def __init__(self, core, sim):
        g, L = core.geo, sim.L
        self.core = core
        act = g.act
        self.Zu = core.Zu0.copy()
        w = np.where(g.zone == "Coast", 1.0, np.where(g.zone == "Midland", 0.7, 0.05)) * g.area * act
        self.Zpad0 = w / w.sum() * float(L("urban.paddy_ha0")) / 100.0               # km2 (1 km2 = 100 ha); ESTIMATE of the taluk split
        self.Zpad = self.Zpad0.copy()
        self.Zdry = np.maximum(g.area * float(L("urban.dry_share")) - self.Zu, 0.0) * act
        self.hh = float(L("urban.hh_size"))
        D = core.Nu / self.hh
        s0 = float(L("urban.slum0"))
        self.Hf = D * (1 - s0); self.Hs = D * s0
        self.Hf0 = self.Hf.copy(); self.D0f = self.Hf.copy()
        self.rent = np.ones(N); self.pz = np.ones(N); self.ph = np.ones(N)
        self.pz_abs0 = None
        self.starts = self.Hf * (float(L("urban.delta_h")))                            # last year's starts (replacement), completing next year
        self.n_prev = D.copy()
        self.t_year = 0
        self.ref_cum = 1.0
        self.slum = np.full(N, s0)
        self.mort = 0.0; self.infl = 0.0; self.conv_total = 0.0
        self.ph_y = np.full(N, float(L("urban.ph_y0")))
        self.pub_dw = 0.0
        self.same = True
        self.Zpad_ref = self.Zpad0.copy()                                           # the paddy stock under the real path's protection (urban.lambda_pad_ref)

    # -- accessors used by the core
    def price_rel(self):
        return np.maximum(self.pz, 1e-6)

    def rent_rel(self):
        return np.maximum(self.rent, 1e-6)

    def monthly(self, sim, core) -> None:
        pass

    def annual(self, sim, core, st) -> None:
        L = lambda k: float(sim.L(k))
        g = core.geo
        act = g.act
        self.t_year += 1
        q = np.asarray(sim.m["q"], float).sum()
        popn = float(np.asarray(sim.state.pop.n, float).sum())
        if not hasattr(self, "_q0"):
            self._q0, self._p0 = float(sim.state.cal["q0"].sum()), popn
        yinc = (q / self._q0) / (popn / self._p0)                                    # real income per head against the cutover
        wage = (np.maximum(st["E"], 1e-9) / max(st["Ebar"], 1e-9)) ** L("urban.omega_w")
        dens = np.maximum(core.Nu, 1.0) / np.maximum(self.Zu, 1e-3)
        dref = float(core.Nu0.sum() / core.Zu0.sum())
        pz_abs = (dens / dref) ** L("urban.zeta_z") * yinc ** L("urban.land_income_elast")
        if self.pz_abs0 is None:
            self.pz_abs0 = np.maximum((np.maximum(core.Nu0, 1.0) / core.Zu0 / dref) ** L("urban.zeta_z"), 1e-6)
        self.pz = pz_abs / self.pz_abs0                                               # land price relative to the cutover, by taluk
        pagri = (1.0 + L("urban.p_agri_growth")) ** self.t_year * yinc ** L("urban.land_income_elast")
        prem = pz_abs / (pagri * L("urban.m_bar"))
        # ---- land conversion (Neon section 4); the paddy share of it is cut by lambda_pad
        lam = L("urban.lambda_pad")
        want = L("urban.chi_z") * self.Zu * np.maximum(prem - 1.0, 0.0) ** L("urban.nu_z") * act
        convertible = self.Zdry + (1.0 - lam) * self.Zpad
        want = np.minimum(want, convertible)
        fpad = np.where(self.Zdry + self.Zpad > 0, (1.0 - lam) * self.Zpad / np.maximum(self.Zdry + (1.0 - lam) * self.Zpad, 1e-9), 0.0)
        from_pad = np.minimum(want * fpad, self.Zpad)
        from_dry = np.minimum(want - from_pad, self.Zdry)
        cap_ok = np.minimum(from_pad + from_dry, 0.7 * np.maximum(g.area, 1.0) - self.Zu)
        k = np.where(from_pad + from_dry > 0, np.maximum(cap_ok, 0.0) / np.maximum(from_pad + from_dry, 1e-12), 0.0)
        from_pad, from_dry = from_pad * k, from_dry * k
        self.Zpad -= from_pad; self.Zdry -= from_dry; self.Zu += from_pad + from_dry
        self.conv_total += float((from_pad + from_dry).sum())
        # ---- paddy against the real path: the real crop series already carries the paddy lost under the real protection history (V3-218, no double count), so the
        # rice crop moves only by the paddy stock over the shadow stock converted at the reference protection urban.lambda_pad_ref (1 while lambda_pad equals it)
        lam_r = L("urban.lambda_pad_ref")
        fpr = np.where(self.Zdry + self.Zpad_ref > 0, (1.0 - lam_r) * self.Zpad_ref / np.maximum(self.Zdry + (1.0 - lam_r) * self.Zpad_ref, 1e-9), 0.0)
        wr = np.minimum(L("urban.chi_z") * self.Zu * np.maximum(prem - 1.0, 0.0) ** L("urban.nu_z") * act, self.Zdry + (1.0 - lam_r) * self.Zpad_ref)
        self.Zpad_ref -= np.minimum(wr * fpr, self.Zpad_ref) * k
        if self.same and abs(lam - lam_r) < 1e-12:
            self.Zpad_ref = self.Zpad.copy()                                          # same protection since the cutover: the shadow is the stock itself, so the factor is exactly 1
        else:
            self.same = False
        rel = self.Zpad.sum() / max(float(self.Zpad_ref.sum()), 1e-9)
        sim.state.hist["urban_paddy_rel"] = float(np.clip(rel, 0.5, 1.2))
        # ---- housing
        D = core.Nu / self.hh
        gD = np.where(self.n_prev > 0, D / np.maximum(self.n_prev, 1e-9) - 1.0, 0.0)
        self.n_prev = D.copy()
        y = wage * yinc
        ph_y = self.ph * L("urban.ph_y0") / np.maximum(y, 1e-9)
        s0 = L("urban.slum0")
        s = np.clip(s0 * (ph_y / L("urban.ph_y0")) ** L("urban.slum_elast"), 0.0, 0.7)
        self.slum = s
        Df = D * (1.0 - s)
        # completions (last year's starts) less depreciation
        Hf = self.Hf * (1.0 - L("urban.delta_h")) + self.starts
        # public housing: only what the user's lever buys (state capital, applied to the taluks with the largest slum share)
        pub = L("urban.pub_housing_budget") / max(L("urban.dwelling_cost"), 1e-9)
        self.pub_dw = pub
        if pub > 0:
            top = np.argsort(-(self.slum * act))[:5]
            Hf[top] += pub / 5.0
        self.Hf = Hf
        ratio = np.where(self.Hf > 0, Df / np.maximum(self.Hf, 1e-9), 1.0)
        ratio0 = 1.0
        self.rent = self.rent * (ratio / ratio0) ** L("urban.xi_r")
        c_rel = (1.0 + L("urban.build_inflation")) ** self.t_year
        far_ref = float(sim.levers.at("urban.far", sim.cut))
        far = float(sim.levers.at("urban.far", sim.state.label))
        cs = L("urban.cost_share")
        self.ph = L("urban.theta_h") * self.rent + (1.0 - L("urban.theta_h")) * (cs * c_rel + (1.0 - cs) * self.pz * far_ref / far)
        # starts for next year: replacement, growth of formal demand and the price response
        resp = np.maximum(self.ph / c_rel - 1.0, -0.5)
        want_h = Df * (1.0 + np.maximum(gD, -0.5)) - self.Hf * (1.0 - L("urban.delta_h")) + L("urban.phi_h") * resp * self.Hf
        self.starts = np.maximum(want_h, 0.0) * act
        sdw = self.Hs
        self.Hs = sdw + (D * s - sdw) / 3.0
        val = L("urban.house_value0") * self.ph * float(sim.m.get("cpi", 1.0)) / float(sim.state.cal.get("cpi_ref", 1.0))
        self.mort = float((L("urban.ltv") * val * self.starts).sum())                  # lakh a year, published and held
        self.infl = float((L("urban.inf_loan_share") * L("urban.dwelling_cost") * np.maximum(self.Hs - sdw, 0.0)).sum())
        self.ph_y = ph_y

    def flags(self, sim, core) -> dict:
        f = {}
        act = core.geo.act
        w = core.Nu * act / max(float((core.Nu * act).sum()), 1e-9)
        sl = float((self.slum * w).sum())
        if sl > float(sim.L("urban.slum_trigger")):
            f["public_housing"] = {"slum_share": sl, "trigger": float(sim.L("urban.slum_trigger")), "offer": "set urban.pub_housing_budget (lakh a year)", "applied": False}
        if float((self.ph_y * w).sum()) > float(sim.L("urban.ph_y_trigger")):
            f["far_relaxation"] = {"price_to_income": float((self.ph_y * w).sum()), "offer": "dated lever urban.far", "applied": False}
        return f

    def publish(self, sim, core, out) -> None:
        act = core.geo.act
        w = core.Nu * act / max(float((core.Nu * act).sum()), 1e-9)
        out["land_housing"] = {"Zu": self.Zu.copy(), "Zpad": self.Zpad.copy(), "paddy_rel": float(sim.state.hist.get("urban_paddy_rel", 1.0)), "slum_share": float((self.slum * w).sum()),
                               "rent_idx": float((self.rent * w).sum()), "house_price_idx": float((self.ph * w).sum()), "land_price_idx": float((self.pz * w).sum()),
                               "price_to_income": float((self.ph_y * w).sum()), "mortgage_lakh_pa": self.mort, "informal_loans_lakh_pa": self.infl, "public_dwellings": self.pub_dw,
                               "converted_km2": self.conv_total, "held": "mortgage and informal loan flows are not posted to the ledger"}


class Muni:
    def __init__(self, core, sim):
        self.rho = np.ones(N)
        self.B = np.zeros(N)
        self.rev0 = None
        self.cover = 1.0
        self.capex_short = 0.0

    def monthly(self, sim, core) -> None:
        pass

    def annual(self, sim, core, st) -> None:
        L = lambda k: float(sim.L(k))
        land = core.land
        act = core.geo.act
        base = np.maximum(core.Nu0, 1.0)
        need = base * (core.Nu / base) * (1.0 + 0.5 * (st["C"] - 1.0))                  # need per urban person is constant in real terms, rising with congestion
        stock = np.where(land.Hf0 > 1.0, land.ph * land.Hf / np.maximum(land.Hf0, 1.0), core.Nu / base) if land is not None else core.Nu / base
        tax_base = base * stock
        if self.rev0 is None:
            self.rev0 = L("urban.muni_cover0") * need / np.maximum(tax_base, 1e-9)       # property tax rate calibrated so revenue covers need 1.1 times at the cutover
        rev = self.rev0 * tax_base * (1.0 + L("urban.muni_transfer"))
        due = need + L("urban.muni_interest") * self.B                                 # O&M and capex plus interest on the bonds
        gap = np.maximum(due - rev, 0.0)
        room = np.maximum(L("urban.b_bar") * rev - self.B, 0.0)                         # bonds are capped at a multiple of revenue
        borrow = np.minimum(gap, room)
        repay = np.minimum(self.B, 0.5 * np.maximum(rev - due, 0.0))
        self.B = np.maximum(self.B + borrow - repay, 0.0)
        self.rho = np.where(act, np.clip((rev + borrow) / np.maximum(due, 1e-9), 0.0, 1.0), 1.0)      # when the cap binds, capex is rationed first
        self.cover = float((rev * act).sum() / max(float((due * act).sum()), 1e-9))
        self.capex_short = float(((1 - self.rho) * due * act).sum())

    def flags(self, sim, core) -> dict:
        w = core.Nu * core.geo.act
        ins = float(((self.rho < 0.8) * w).sum() / max(w.sum(), 1.0))
        return {"municipal_stress": {"urban_share_rationed": ins, "applied": False}} if ins > float(sim.L("urban.muni_flag_share")) else {}

    def publish(self, sim, core, out) -> None:
        out["muni"] = {"rho": self.rho.copy(), "debt": self.B.copy(), "cover": self.cover, "capex_shortfall": self.capex_short}


class Census:
    def __init__(self, core, sim):
        self.prev_rank = {}
        self.prev_comp = {}
        self.events = []
        self.ct_pop = np.zeros(N)
        self.ct_count = 0.0
        self.census_share = float(sim.L("urban.share_1961"))
        self.reg = None
        self._nf0 = None
        self.launched = set()
        self.min_share = {}
        self.ct_base = None

    def monthly(self, sim, core) -> None:
        pass

    def _registry(self):
        if self.reg is None:
            import pandas as pd
            from .urban_data import CSV
            p = CSV.parents[3].parent / "collab" / "core-v3" / "gemini" / "hydrogen-r5" / "settlement_registry.csv"
            self.reg = {}
            if p.is_file():
                d = pd.read_csv(p)
                for _, r in d.iterrows():
                    self.reg.setdefault(r.taluk_2011, []).append((r.settlement, str(r.tags)))
        return self.reg

    def _propose(self, run_key, taluk, year, kind):
        c = self._registry().get(taluk, [])
        if not c:
            return None
        h = int(hashlib.sha256(f"{run_key}|{taluk}|{year}|{kind}".encode()).hexdigest(), 16)
        return c[h % len(c)][0]

    def annual(self, sim, core, st) -> None:
        L = lambda k: float(sim.L(k))
        g = core.geo
        act = g.act
        yr = int(sim.state.label[:4])
        n_c = np.asarray(sim.state.pop.n, float).sum(axis=(2, 3, 4)).sum(axis=1)
        Ntot = np.maximum(n_c + core.ov(), 1.0)
        Nr = np.maximum(Ntot - core.Nu, 0.0)
        nf_s = core._nonfarm(sim.m.get("q"), sim)
        if self._nf0 is None:
            self._nf0 = nf_s
        # taluk mean male non-farm share: its 1961 value, lifted by the kingdom's non-farm structural change and the taluk's own urbanisation (ESTIMATE of the path)
        lift = L("urban.ct_lift") * (nf_s - self._nf0) + L("urban.ct_urb_lift") * (core.Nu / Ntot - core.Nu0 / np.maximum(core.c0, 1.0))
        mean = np.clip(g.nonfarm_male + lift, 0.03, 0.97)
        kap = L("urban.ct_conc")
        a, b = mean * kap, (1.0 - mean) * kap
        thr = L("urban.ct_nonag_thresh")
        dens_rural = Nr / np.maximum(g.area - st["Zu"], 1.0)
        dens_ok = (dens_rural >= L("urban.ct_dens_thresh")).astype(float)
        past = beta_dist.sf(thr, a, b)                                                 # share of the taluk's villages past the non-farm test
        self.ct_pop = Nr * past * dens_ok * L("urban.ct_size_share") * act            # villages of 5,000 or more are a share of the rural people (GUESS)
        if self.ct_base is None and sim.state.label >= str(sim.L("urban.ct_base_date")):
            self.ct_base = self.ct_pop.copy()                                          # the functional urban stock is calibrated on the censuses to 1981 and so already holds the census towns then: only the growth beyond them is added
        extra = np.maximum(self.ct_pop - self.ct_base, 0.0) if self.ct_base is not None else np.zeros(N)
        n_ct = float(extra.sum() / L("urban.ct_mean_size"))
        d_ct = n_ct - self.ct_count
        self.ct_count = n_ct
        self.census_share = float((core.Nu.sum() + extra.sum()) / max(Ntot[act].sum(), 1.0))
        run_key = "urban"
        if d_ct >= 1.0:
            top = int(np.argmax(extra - getattr(self, "_ct_prev", np.zeros(N))))
            self.events.append({"year": yr, "type": "NEW_CENSUS_TOWN", "n": round(d_ct), "lead_taluk": g.name[top], "proposed_place": self._propose(run_key, g.name[top], yr, "CT"), "status": "PROPOSED canon"})
        self._ct_prev = extra.copy()
        # ---- agglomerations: formed, absorbed, rank flips, poles
        comps = core.diag["agglo"]
        cur = {frozenset(a["taluks"]): a for a in comps}
        for k, a in cur.items():
            if k not in self.prev_comp:
                old = [p for p in self.prev_comp if p & k]
                if old:
                    self.events.append({"year": yr, "type": "SUBURB_ABSORBED", "agglomeration": a["name"], "taluks": sorted(k - set().union(*old)), "status": "simulation event"})
                else:
                    self.events.append({"year": yr, "type": "AGGLOMERATION_FORMED", "agglomeration": a["name"], "taluks": sorted(k), "pop": a["pop"], "status": "simulation event"})
        rank = {a["name"]: a["rank"] for a in comps}
        for nme, r in rank.items():
            if nme in self.prev_rank and self.prev_rank[nme] > r and r <= 5:
                self.events.append({"year": yr, "type": "RANK_FLIP", "agglomeration": nme, "rank": r, "was": self.prev_rank[nme], "status": "simulation event"})
        self.prev_rank, self.prev_comp = rank, cur
        slots, flow, _ = core._poles(sim)
        for j, sl in enumerate(slots):
            if sl < 0:
                continue
            nm = g.name[sl]
            if flow[j] > 0 and nm not in self.launched:
                self.launched.add(nm); self.events.append({"year": yr, "type": "GROWTH_POLE_LAUNCHED", "taluk": nm, "status": "canon (T-0132)"})
            sh = float(core.w[7, sl])
            self.min_share[nm] = max(self.min_share.get(nm, 0.0), sh) if flow[j] > 0 else self.min_share.get(nm, sh)       # the factory-location share at the end of the package
            if flow[j] <= 0 and nm in self.launched and ("stall", nm) not in self.launched and sh < L("urban.pole_stall_ratio") * self.min_share[nm]:
                self.launched.add(("stall", nm)); self.events.append({"year": yr, "type": "GROWTH_POLE_STALLED", "taluk": nm, "factory_share_now_vs_at_end": sh / max(self.min_share[nm], 1e-9), "status": "simulation event"})

    def flags(self, sim, core) -> dict:
        return {}

    def publish(self, sim, core, out) -> None:
        out["census"] = {"census_urban_share": self.census_share, "census_town_pop": float(self.ct_pop.sum()), "census_town_growth_pop": float(np.maximum(self.ct_pop - (self.ct_base if self.ct_base is not None else self.ct_pop), 0.0).sum()), "census_basis": "functional share to the base date, then plus the census-town growth beyond it", "census_towns": float(self.ct_count), "events": self.events[-40:], "n_events": len(self.events)}
