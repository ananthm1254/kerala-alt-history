"""urban_core (V3-204 reporter, V3-207 to V3-2xx full urban engine; design in collab/core-v3/URBAN.md, Neon round 4).
U1 (this file): taluk urban and rural populations on the 80 slots; effective size E_i on a centroid-distance graph; agglomeration productivity A_i,s
(sector eps/eta, infrastructure and congestion terms) entering the statewide sector TFP only as the employment-weighted mean of A_i,s / its cutover value
(h["urban_tfp"], read by production and market_trade; no 76 production functions); the firm-location logit; Harris-Todaro rural-to-urban moves between taluks;
the four Second Plan growth poles as dated pole levers; Zipf and primacy diagnostics. Stabilisers raise halt-card flags in m["urban"]["flags"] and apply nothing.
Switches: urban.on 0 = nothing computed (bit-identical); urban.core 0 = the old V3-204 reporter (publishes only, applies nothing).
Taluk populations in the cohort array are NOT edited: the moves are a published zero-sum overlay (self.mig) until the migration core writes them back (held).
U2 (housing and land), U3 (transport graph, municipal finance) and U4 (census towns, events) are in urban_housing.py, urban_muni.py and urban_census.py."""
from __future__ import annotations

import numpy as np

from ..world.crosswalk import slot_division
from .urban_data import UrbanGeo, N

NONFARM = np.array([3, 5, 6, 7, 8, 9, 10, 11, 12])
FARM = np.array([0, 1, 2, 4])


class UrbanCore:
    name = "urban_core"

    # ------------------------------------------------------------------ calibration
    def calibrate(self, sim) -> None:
        n = np.asarray(sim.state.pop.n, float).sum(axis=(2, 3, 4))                 # (80, 3)
        tot = np.maximum(n.sum(axis=1), 1e-9)
        self.u0 = n[:, 1:].sum(axis=1) / tot
        target = float(sim.L("urban.share_1961"))
        self.kappa = target / max(float(n[:, 1:].sum() / n.sum()), 1e-12)          # the old reporter's scale
        self.agri = [int(i) for i in sim.L("urban.agri_sectors")]
        self.nf0 = {}
        self.div = slot_division(sim.cut_year)
        self.geo = UrbanGeo()
        g = self.geo
        # ---- 1961 urban stock: the towns file's taluk shares (Hydrogen round 5), scaled so the kingdom share is the census share (V3-207)
        # The towns file counts real people; the world state's taluk populations differ from the 1961 file by 9 to 29 percent by division (the state is the
        # kingdom's own 22.89 M), so the taluk's urban people are the file's counts times ONE kingdom-wide factor: ranks of towns follow the census, not the state's
        # taluk populations (V3-207).
        c0 = tot.copy()
        urb_file = g.u_file * g.pop_file
        sc = target * c0.sum() / max(float(urb_file.sum()), 1e-9)
        self.Nu = np.minimum(urb_file * sc, 0.97 * c0)
        self.Nu0 = self.Nu.copy()
        self.c0 = c0.copy()
        self.n_prev = c0.copy()
        self.mig = np.zeros(N)                                                      # cumulative net migration overlay by slot (zero-sum)
        self.mig_applied = np.zeros(N)                                              # V3-248: the part of it already written into the cohort array (urban.writeback.on)
        self.pend = np.zeros((N, N)) if float(sim.L("urban.writeback.on")) > 0 else None     # flows (slot j rural -> slot i urban) not yet written back
        self.Mst = np.zeros((N, N))                                                 # migrant stock from slot j (row) into the urban part of slot i (column)
        self.shift_prev = {}
        self._acc = {"L": np.zeros(13), "I": 0.0, "out": np.zeros(13), "n": 0}
        self.I_ref = None
        self.k = 12
        self.tfp_prev = np.ones(13); self.tfp_next = np.ones(13)
        self.pole_infra = np.zeros(N)                                               # cumulative pole infrastructure money (real lakh), by slot
        self.pole_months = np.zeros(N)
        self.ext = []
        self.surf0 = None; self._wat0 = None; self.road_rel = 1.0; self.rail0 = None
        self._speed(sim)
        # ---- sector employment weights on the slots: w[s, i], each row sums to 1 (V3-208: farm sectors on rural people, others tilted to urban people)
        a = np.asarray(sim.L("urban.a_urb"), float)
        nr = c0 - self.Nu
        w = a[:, None] * self.Nu[None, :] + (1.0 - a[:, None]) * nr[None, :]
        coastal = np.where(g.coast > 0, 1.0, float(sim.L("urban.inland_fish")))
        w[4] = w[4] * coastal
        w[~np.broadcast_to(g.act, w.shape)] = 0.0
        self.w = w / w.sum(axis=1, keepdims=True)
        self.w0 = self.w.copy()
        # ---- the reference state at the cutover (every effect is measured against it)
        Ls0 = np.maximum(self._ls_seed(sim), 1e-9)
        self.Ls0 = Ls0
        self.tfp0 = None
        st = self._state(sim, self.Nu, c0, self.w, Ls0, ref=True)
        self.ref = {"U": st["U"].sum(), "E": st["Ebar"], "dens": st["dens_mean"], "Nu": float(self.Nu.sum()), "MA": st["MA"].copy(), "Abar": st["Abar"].copy(),
                    "cap": st["cap"].copy()}
        self._check_bounds(sim)
        self._sim = sim
        self.diag = self._diagnose(sim, self.Nu, c0)
        self.flags = {}
        from .urban_ext import LandHousing, Muni, Census
        self.land = None; self.muni = None
        self._land, self._muni, self._census = LandHousing(self, sim), Muni(self, sim), Census(self, sim)
        self._plug = [(self._land, "urban.land.on"), (self._muni, "urban.muni.on"), (self._census, "urban.census.on")]
        self.ext = []

    def _ls_seed(self, sim):
        q = sim.m.get("L_s")
        if q is not None:
            return np.asarray(q, float)
        return np.asarray(sim.state.cal["emp0"], float)

    def _check_bounds(self, sim) -> None:
        """Neon section 7, no black hole: max(eps+eta) < alpha_z * zeta_z + alpha_w * omega_w (the land and wage feedback of the firm logit); asserted with the lever values."""
        L = sim.L
        gain = (np.asarray(L("urban.eps"), float) + np.asarray(L("urban.eta"), float)).max()
        back = float(L("urban.alpha_z")) * float(L("urban.zeta_z")) + float(L("urban.alpha_w")) * float(L("urban.omega_w"))
        self.bound = (float(gain), float(back))
        assert gain < back, f"urban: the no-black-hole bound fails (eps+eta {gain:.3f} >= land and wage feedback {back:.3f})"

    # ------------------------------------------------------------------ geography and speed
    def _speed(self, sim) -> None:
        """Travel time tau_ij (hours) on the distance graph: circuity x km / speed; the speed follows the surfaced road stock (the infrastructure core) by lever."""
        L = sim.L
        rel = 1.0
        inf = getattr(sim, "infra", None)
        if inf is not None and getattr(inf, "on", False):
            if self.surf0 is None:
                self.surf0 = max(float(inf.surf), 1e-9)
            rel = (max(float(inf.surf), 1e-9) / self.surf0) ** float(L("urban.road_elast"))
        self.road_rel = rel
        v = float(L("urban.v_inter")) * rel
        d = self.geo.dist * float(L("urban.circuity"))
        tau = d / v
        d_own = 0.5 * np.sqrt(np.maximum(self.geo.area, 1.0) * float(L("urban.own_area_share"))) * float(L("urban.circuity"))     # mean own-taluk trip, km
        tau[np.arange(N), np.arange(N)] = d_own / float(L("urban.v_intra"))
        tau = np.where(self.geo.act[:, None] & self.geo.act[None, :], tau, 1e3)
        if float(L("urban.graph.on")) > 0:                                            # U3: shortest paths on the road graph and the open rail lines (rail shortcuts the road)
            from scipy.sparse import csr_matrix
            from scipy.sparse.csgraph import dijkstra
            act = np.where(self.geo.act)[0]
            W = np.full((N, N), np.inf)
            k = int(L("urban.graph.k"))
            for i in act:
                nb = act[np.argsort(self.geo.dist[i, act])[1:k + 1]]
                for j in nb:
                    W[i, j] = W[j, i] = min(W[i, j], tau[i, j])
            inf = getattr(sim, "infra", None)
            rr = 1.0
            if inf is not None and getattr(inf, "on", False):
                if getattr(self, "rail0", None) is None:
                    self.rail0 = max(float(inf.rail), 1e-9)
                rr = (max(float(inf.rail), 1e-9) / self.rail0) ** float(L("urban.rail_elast"))
            v_rail = float(L("urban.v_rail")) * rr * float(L("urban.corridor_speed"))
            for li in L("urban.rail.lines_open"):
                sl = self.geo.rail_lines[int(li)]["slots"] if int(li) < len(self.geo.rail_lines) else []
                for a_, b_ in zip(sl[:-1], sl[1:]):
                    t_r = self.geo.dist[a_, b_] * float(L("urban.rail_circuity")) / v_rail + float(L("urban.rail_dwell"))
                    W[a_, b_] = W[b_, a_] = min(W[a_, b_], t_r)
            Wm = np.where(np.isfinite(W), W, 0.0)
            sp = dijkstra(csr_matrix(Wm), directed=False)
            off = ~np.eye(N, dtype=bool)
            tau = np.where(off & np.isfinite(sp) & (sp > 0), np.minimum(tau, sp), tau)
        self.tau = np.maximum(tau, 0.05)
        self.expd = np.exp(-float(L("urban.e_lambda")) * self.tau)

    # ------------------------------------------------------------------ the productivity state
    def _stocks(self, sim):
        """Statewide infrastructure quality relative to the cutover (1 when the infrastructure core is off or at the cutover)."""
        inf = getattr(sim, "infra", None)
        q_wat = 1.0
        if inf is not None and getattr(inf, "on", False):
            pop = float(np.asarray(sim.state.pop.n, float).sum())
            if self._wat0 is None:
                self._wat0 = float(inf.wat) / pop
            from .infra_core import WATER
            q_wat = (float(inf.wat) / pop / self._wat0) * float(inf.cond[WATER])
        return q_wat

    def _state(self, sim, Nu, Ntot, w, Ls, ref=False, pole_infra=None):
        L = sim.L
        g = self.geo
        act = g.act
        Lis = w * Ls[:, None]                                                       # (13, 80) employment by sector and slot
        U = Lis[NONFARM].sum(axis=0)
        E = self.expd @ U
        # size of urban land: partial compact growth (U2 replaces this with land conversion)
        if ref:
            self.Zu0 = np.maximum(np.minimum(Nu / float(L("urban.dens0")), 0.7 * np.maximum(g.area, 1.0)), 1e-3)
            Zu = self.Zu0
        elif getattr(self, "land", None) is not None:
            Zu = self.land.Zu
        else:
            Zu = self.Zu0 * (np.maximum(Nu, 1.0) / np.maximum(self.Nu0, 1.0)) ** float(L("urban.land_elast"))
        dens = np.maximum(Nu, 1.0) / np.maximum(Zu, 1e-3)
        Nu_tot = float(Nu[act].sum())
        dens_mean = float(Nu[act].sum() / max(Zu[act].sum(), 1e-9)) if ref else self.ref["dens"] * Nu_tot / self.ref["Nu"]
        Utot = float(U.sum())
        Ebar = float((U * E).sum() / max(Utot, 1e-9)) if ref else self.ref["E"] * Utot / self.ref["U"]
        # market access: gravity on population shares and the port
        Y = np.where(act, np.maximum(Ntot, 0.0), 0.0); Y = Y / max(Y.sum(), 1e-9)
        th = float(L("urban.theta_ma"))
        MA = (Y[None, :] * self.tau ** (-th)).sum(axis=1)
        ps, pw = g.port_slots, g.port_w
        tport = np.maximum(self.tau[:, ps], 0.25)
        MA = MA + float(L("urban.phi_port")) * (pw[None, :] * tport ** (-th)).sum(axis=1)
        if ref:
            self._ma_ref = max(float((MA * U).sum() / max(Utot, 1e-9)), 1e-9)               # the employment-weighted mean at the cutover
        MAr = MA / self._ma_ref
        pole_f = 1.0 + float(L("urban.omega_pole")) * (self.pole_infra if pole_infra is None else pole_infra) / 100.0
        q_wat = self._stocks(sim)
        # congestion: urban people per unit of road and transit capacity, relative to the cutover kingdom mean (shares by 1961 area and urban people)
        if ref:
            sh = 0.5 * g.area * act / max(float(g.area[act].sum()), 1e-9) + 0.5 * Nu / max(float(Nu.sum()), 1e-9)
            self.cap_sh = sh / sh.sum()
        pinf = self.pole_infra if pole_infra is None else pole_infra
        rho = self.muni.rho if getattr(self, "muni", None) is not None else 1.0                # the share of the statewide road growth that reaches each town (municipal finance)
        cap = np.maximum(self.cap_sh * (1.0 + (self.road_rel - 1.0) * rho) + pinf * float(L("urban.cap_per_lakh")), 1e-6)
        x = (Nu / max(float(self.Nu0.sum()), 1.0)) / cap / float(L("urban.cong_x0"))
        C = 1.0 + float(L("urban.kappa1")) * np.maximum(x, 0.0) ** float(L("urban.kappa2"))
        eps, eta, gam = (np.asarray(L(k), float) for k in ("urban.eps", "urban.eta", "urban.gamma"))
        cs = np.asarray(L("urban.cong_sector"), float)
        lnE = np.log(np.maximum(E, 1e-9) / max(Ebar, 1e-9))
        lnD = np.log(dens / max(dens_mean, 1e-9))
        lnO = np.log(np.maximum(q_wat * MAr * pole_f, 1e-9))
        lnA = eps[:, None] * lnE[None, :] + eta[:, None] * lnD[None, :] + gam[:, None] * lnO[None, :] - cs[:, None] * np.log(C)[None, :]
        A = np.exp(lnA)
        den = np.maximum(Lis.sum(axis=1), 1e-9)
        Abar = (Lis * A).sum(axis=1) / den
        return {"Lis": Lis, "U": U, "E": E, "Ebar": Ebar, "Zu": Zu, "dens": dens, "dens_mean": dens_mean, "MA": MA, "MAr": MAr, "C": C, "A": A, "Abar": Abar, "cap": cap,
                "x": x, "lnA": lnA}

    # ------------------------------------------------------------------ the month
    def step(self, sim) -> None:
        if float(sim.L("urban.on")) <= 0:
            return
        if float(sim.L("urban.core")) <= 0:
            return self._reporter(sim)
        s, m, h = sim.state, sim.m, sim.state.hist
        g = self.geo
        self.ext = [p for p, k in self._plug if float(sim.L(k)) > 0]               # plugins in force this month (each has its own on-lever)
        self.land = self._land if self._land in self.ext else None
        self.muni = self._muni if self._muni in self.ext else None
        if self.pend is not None and float(sim.L("urban.writeback.on")) > 0:
            self.writeback(sim)                                                      # V3-248: last year's moves go into the cohort array before it is read
        n_c = np.asarray(s.pop.n, float).sum(axis=(2, 3, 4)).sum(axis=1)             # cohort total by slot
        grow = np.where(self.n_prev > 0, n_c / np.maximum(self.n_prev, 1e-9), 1.0)
        self.Nu = self.Nu * grow                                                    # urban people grow with their taluk (births and deaths)
        self.n_prev = n_c
        Ntot = np.maximum(n_c + self.ov(), 1e-9)
        # in-situ channel: the logit of the urban share follows the non-farm share of output (the old reporter's channel, now a fraction of the move)
        mo = int(s.label[5:7])
        nf = self._nonfarm(m.get("q"), sim)
        ref = self.nf0.setdefault(mo, nf)
        lvl = float(sim.L("urban.beta_insitu")) * np.log(max(nf, 1e-9) / max(ref, 1e-9))
        d = lvl - self.shift_prev.get("lvl", 0.0)
        self.shift_prev["lvl"] = lvl
        if abs(d) > 0.0:
            u = np.clip(self.Nu / Ntot, 1e-6, 1 - 1e-6)
            u2 = 1.0 / (1.0 + np.exp(-(np.log(u / (1 - u)) + d)))
            self.Nu = np.where(Ntot > 1.0, u2 * Ntot, self.Nu)
        # ---- accumulate the year
        a = self._acc
        a["L"] += np.asarray(m["L_s"], float); a["I"] += float(m.get("I_real", 0.0)); a["out"] += np.asarray(m["out"], float); a["n"] += 1
        for c in self.ext:
            c.monthly(sim, self)
        if mo == 12:
            self.annual(sim, n_c)
        # the multiplier moves linearly over the next twelve months toward the new annual value
        kk = (mo % 12) / 12.0 if mo != 12 else 1.0
        tf = self.tfp_prev + (self.tfp_next - self.tfp_prev) * kk
        h["urban_tfp"] = tf
        self._publish(sim, n_c)

    def _nonfarm(self, q, sim) -> float:
        if q is None:
            return 1.0
        q = np.asarray(q, float)
        a = float(q[self.agri].sum() / max(q.sum(), 1e-12))
        return 1.0 - a

    # ------------------------------------------------------------------ the year
    def annual(self, sim, n_c) -> None:
        L = sim.L
        g = self.geo
        a = self._acc
        n = max(a["n"], 1)
        Ls = a["L"] / n
        Iy = a["I"]
        if self.I_ref is None:
            self.I_ref = max(Iy, 1e-9)
        Ntot = np.maximum(n_c + self.ov(), 1e-9)
        self._speed(sim)
        yr = int(sim.state.label[:4])
        # ---- poles: months of the year in which each package is active (dated levers)
        slots, flow, split = self._poles(sim)
        act_frac = np.zeros(N)
        pole_money = np.zeros(13)
        des = np.zeros((13, N))
        for j, (sl, lk) in enumerate(zip(slots, flow)):
            if sl < 0:
                continue
            mon = [float(sim.levers.at("urban.pole.lakh_pa", f"{yr}-{mm:02d}")[j]) for mm in range(1, 13)]
            act_frac[sl] = max(act_frac[sl], float(np.mean([x > 0 for x in mon])))
            money = float(np.mean(mon))                                              # real lakh a year, averaged over the year's months
            pole_money += money * split
            des[:, sl] += money * split
            self.pole_infra[sl] += money * float(L("urban.pole.infra_share"))
        self.pole_infra *= (1.0 - float(L("urban.pole.dep")))
        st = self._state(sim, self.Nu, Ntot, self.w, Ls)
        # ---- firm location: share each sector's new investment across the taluks
        beta = np.asarray(L("urban.beta_loc"), float)
        aw, az, ap = float(L("urban.alpha_w")), float(L("urban.alpha_z")), float(L("urban.alpha_pole"))
        wage = (np.maximum(st["E"], 1e-9) / max(st["Ebar"], 1e-9)) ** float(L("urban.omega_w"))
        pz = (np.maximum(st["dens"], 1e-9) / max(st["dens_mean"], 1e-9)) ** float(L("urban.zeta_z"))
        if getattr(self, "land", None) is not None:
            pz = self.land.price_rel()
        Pi = st["lnA"] - aw * np.log(wage)[None, :] - az * np.log(np.maximum(pz, 1e-9))[None, :] + ap * act_frac[None, :]
        sh = np.zeros((13, N))
        r = np.zeros(13)
        scale = float(np.clip(Iy / self.I_ref, 0.5, 2.0))
        out_sh = a["out"] / max(float(a["out"].sum()), 1e-9)
        for sct in range(13):
            if beta[sct] <= 0:
                continue
            z = self.w0[sct] * np.exp(np.clip(beta[sct] * (Pi[sct] - Pi[sct][g.act].max()), -30, 0))
            z[~g.act] = 0.0
            sh[sct] = z / max(z.sum(), 1e-300)
            Is = max(Iy * out_sh[sct], 1e-9)
            psi = min(float(L("urban.pole.max_share")), pole_money[sct] / Is) if pole_money[sct] > 0 else 0.0
            if psi > 0:
                dd = des[sct] / max(des[sct].sum(), 1e-9)
                sh[sct] = (1.0 - psi) * sh[sct] + psi * dd
            r[sct] = float(np.asarray(L("urban.loc_rate"), float)[sct]) * scale
            self.w[sct] = (1.0 - r[sct]) * self.w[sct] + r[sct] * sh[sct]
        # ---- migration (rural people of each slot into the urban part of every slot)
        self._migrate(sim, st, Ntot, pz)
        # ---- re-evaluate on the new state and set the multiplier path
        Ntot2 = np.maximum(n_c + self.ov(), 1e-9)
        st2 = self._state(sim, self.Nu, Ntot2, self.w, Ls)
        self.diag = self._diagnose(sim, self.Nu, Ntot2)
        for c in self.ext:
            c.annual(sim, self, st2)
        pas = float(L("urban.tfp_pass"))
        newm = 1.0 + pas * (st2["Abar"] / self.ref["Abar"] - 1.0)
        newm = np.clip(newm, float(L("urban.tfp_min")), float(L("urban.tfp_max")))
        newm = np.where(Ls > 0, newm, 1.0)
        self.tfp_prev = self.tfp_next.copy()
        self.tfp_next = newm
        self.st = st2
        self.shares = {"loc": sh, "pole_money": pole_money}
        self._acc = {"L": np.zeros(13), "I": 0.0, "out": np.zeros(13), "n": 0}

    def _poles(self, sim):
        L = sim.L
        names = L("urban.pole.taluk")
        slots = [self.geo.by_name.get(x, -1) for x in names]
        flow = np.asarray(L("urban.pole.lakh_pa"), float)
        return slots, flow, np.asarray(L("urban.pole.split"), float)

    # ------------------------------------------------------------------ Harris-Todaro migration
    def _migrate(self, sim, st, Ntot, pz) -> None:
        L = sim.L
        g = self.geo
        act = g.act
        sig, mu = float(L("urban.sigma")), float(L("urban.mu"))
        Nr = np.maximum(Ntot - self.Nu, 0.0)
        # formal jobs per urban worker: the non-farm formal sectors located in the slot, against its urban labour supply (calibrated so the kingdom mean is p_form0 at the cutover)
        formal = st["Lis"][np.array([7, 8, 9, 10, 11, 12])].sum(axis=0)
        supply = np.maximum(self.Nu * float(L("urban.lf_part")), 1.0)
        rho = formal / supply
        if not hasattr(self, "kp"):
            self.kp = float(L("urban.p_form0")) / max(float((rho * self.Nu)[act].sum() / self.Nu[act].sum()), 1e-9)
        pform = np.minimum(1.0, rho * self.kp)
        wage = (np.maximum(st["E"], 1e-9) / max(st["Ebar"], 1e-9)) ** float(L("urban.omega_w"))
        crowd = np.maximum((1.0 - pform) * self.Nu / np.maximum(self.Nu0, 1.0), 1e-6)
        winf = float(L("urban.w_inf")) * crowd ** (-float(L("urban.crowd_elast"))) * wage ** 0.5
        yexp = pform * float(L("urban.w_formal")) * wage + (1.0 - pform) * winf
        rent = np.maximum(pz, 1e-3) ** 1.0
        if getattr(self, "land", None) is not None:
            rent = self.land.rent_rel()
        Vi = np.log(np.maximum(yexp, 1e-9)) - float(L("urban.omega_h")) * np.log(rent) - float(L("urban.phi_am")) * np.log(st["C"])
        with np.errstate(divide="ignore", invalid="ignore"):
            net = np.log1p(self.Mst / np.maximum(Ntot, 1.0)[:, None])
        V = Vi[None, :] + float(L("urban.phi_net")) * net - float(L("urban.phi_dist")) * self.tau
        V = np.where(act[None, :], V, -1e9)
        Vstay = np.log(float(L("urban.y_rural"))) + float(L("urban.stay_cost"))
        ex = np.exp(sig * (V - Vstay))
        ex = np.where(act[None, :], ex, 0.0)
        p = ex / (1.0 + ex.sum(axis=1, keepdims=True))                              # share of the mover pool that goes to each destination; the rest stay
        flow = mu * Nr[:, None] * p
        flow = np.where(act[:, None], flow, 0.0)
        out = flow.sum(axis=1)
        cap = float(L("urban.out_cap")) * Ntot
        k = np.where(out > cap, cap / np.maximum(out, 1e-9), 1.0)
        flow = flow * k[:, None]
        into = flow.sum(axis=0)
        outv = flow.sum(axis=1)
        self.Nu = self.Nu + into
        self.mig += into - outv
        if getattr(self, "pend", None) is not None:
            self.pend += flow
        self.Mst += flow * (1.0 - np.eye(N))
        self.last_flow = flow
        self.last_V = Vi

    # ------------------------------------------------------------------ diagnostics
    def _components(self, Nu, Ntot):
        g = self.geo
        thr = float(self._sim.L("urban.agg_share"))
        u = Nu / np.maximum(Ntot, 1.0)
        ok = (u >= thr) & g.act
        idx = np.where(g.act)[0]
        parent = {i: i for i in idx}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        tmax = float(self._sim.L("urban.tau_comm"))
        oi = np.where(ok)[0]
        for a in oi:
            for b in oi:
                if a < b and self.tau[a, b] <= tmax:
                    parent[find(a)] = find(b)
        comp = {}
        for i in idx:
            comp.setdefault(find(i), []).append(int(i))
        return list(comp.values())

    def _diagnose(self, sim, Nu, Ntot):
        self._sim = sim
        comps = self._components(Nu, Ntot)
        tot = float(Nu.sum())
        rows = []
        for cmp in comps:
            pop = float(Nu[cmp].sum())
            if pop >= float(sim.L("urban.agg_min")):
                lead = max(cmp, key=lambda i: Nu[i])
                rows.append({"name": self.geo.hq[lead], "taluks": [self.geo.name[i] for i in cmp], "pop": pop})
        rows.sort(key=lambda r: -r["pop"])
        for i, r in enumerate(rows):
            r["rank"] = i + 1; r["share"] = r["pop"] / max(tot, 1e-9)
        z = float("nan")
        if len(rows) >= 3:
            lp = np.log([r["pop"] for r in rows]); lr = np.log(np.arange(1, len(rows) + 1) - 0.5)
            z = float(-np.polyfit(lp, lr, 1)[0])
        prim = rows[0]["share"] if rows else 0.0
        return {"agglo": rows, "zeta": z, "primacy": prim, "n_agglo": len(rows)}

    # ------------------------------------------------------------------ outputs
    def _publish(self, sim, n_c) -> None:
        m = sim.m
        Ntot = np.maximum(n_c + self.ov(), 1e-9)
        Nu = self.Nu
        u = Nu / Ntot
        d = np.asarray(self.div)
        by_div = {int(k): float(Nu[d == k].sum()) for k in range(5)}
        by_div_share = {int(k): float(Nu[d == k].sum() / max(Ntot[d == k].sum(), 1e-9)) for k in range(5)}
        flags = {}
        cap = float(sim.L("urban.primacy_cap"))
        if self.diag["primacy"] > cap:
            flags["primacy"] = {"primacy": self.diag["primacy"], "cap": cap, "instruments": ["property tax surcharge on the primate agglomeration", "freeze on new Plan industrial gates there",
                                "move 20 percent of transfers to second-tier towns", "tighter green-belt and paddy protection on its fringe"], "applied": False}
        for c in self.ext:
            flags.update(c.flags(sim, self))
        self.flags = flags
        m["urban"] = {"pop": float(Nu.sum()), "share": float(Nu.sum() / max(Ntot.sum(), 1e-9)), "taluk_pop": Nu.copy(), "taluk_share": u, "division_pop": by_div,
                      "division_share": by_div_share, "nonfarm_share": self._nonfarm(m.get("q"), sim), "taluk_total": Ntot, "net_migration": self.mig.copy(),
                      "agglo": self.diag["agglo"], "zeta": self.diag["zeta"], "primacy": self.diag["primacy"], "flags": flags, "tfp": sim.state.hist["urban_tfp"].copy(),
                      "bound": self.bound}
        for c in self.ext:
            c.publish(sim, self, m["urban"])

    # ------------------------------------------------------------------ the old reporter (urban.core 0)
    def _reporter(self, sim) -> None:
        s, m = sim.state, sim.m
        n = np.asarray(s.pop.n, float).sum(axis=(2, 3, 4))
        tot = n.sum(axis=1)
        u = np.clip(self.kappa * n[:, 1:].sum(axis=1) / np.maximum(tot, 1e-9), 1e-6, 1 - 1e-6)
        mo = int(s.label[5:7])
        nf = self._nonfarm(m.get("q"), sim)
        ref = self.nf0.setdefault(mo, nf)
        shift = float(sim.L("urban.beta")) * np.log(max(nf, 1e-9) / max(ref, 1e-9))
        lg = np.log(u / (1.0 - u)) + shift
        u = np.where(tot > 0, 1.0 / (1.0 + np.exp(-lg)), 0.0)
        up = u * tot
        d = np.asarray(self.div)
        by_div = {int(k): float(up[d == k].sum()) for k in range(5)}
        by_div_share = {int(k): float(up[d == k].sum() / max(tot[d == k].sum(), 1e-9)) for k in range(5)}
        m["urban"] = {"pop": float(up.sum()), "share": float(up.sum() / max(tot.sum(), 1e-9)), "taluk_pop": up, "taluk_share": u, "division_pop": by_div, "division_share": by_div_share,
                      "nonfarm_share": self._nonfarm(m.get("q"), sim)}

    # ------------------------------------------------------------------ V3-248: the overlay written into the cohort array (urban.writeback.on)
    def ov(self):
        """The overlay still outside the cohort array (all of it when writeback is off: mig - 0.0 is mig, bit for bit)."""
        return self.mig - self.mig_applied

    def writeback(self, sim) -> None:
        """Internal moves only (Gulf and other external migration stay out): the flows of the last migration step (rural people of slot j to the urban part of slot i) are taken
        out of the cohort array's rural settlement of j and put into the town or city settlement of i (split as the slot's existing town and city people). Migrants are drawn by
        age and sex weights (`urban.wb.age_w` for 0-14, 15-24, 25-34, 35-49, 50+; `urban.wb.sex_w`), so the young adult are over-represented (GUESS), and keep their community.
        Zero-sum for the kingdom; `n_prev` moves with the cohort so Nu is not scaled by the move a second time."""
        if not getattr(sim.demography, "cohort", False) or float(self.pend.sum()) <= 0.0:
            return
        N0 = sim.demography.core.N
        flow = self.pend
        aw = np.repeat(np.asarray(sim.L("urban.wb.age_w"), float), [15, 10, 10, 15, 51])[None, :, None, None]       # (1, 101, 1, 1)
        sw = np.asarray(sim.L("urban.wb.sex_w"), float)[None, None, :, None]
        rural = N0[:, 0]                                                             # (80, 101, 2, 5)
        comp = rural * aw * sw
        comp = comp / np.maximum(comp.sum(axis=(1, 2, 3), keepdims=True), 1e-9)       # the migrants' composition out of each slot
        out = flow.sum(axis=1)
        k = np.where(out > 0, np.minimum(1.0, float(sim.L("urban.wb.max_share")) * rural.sum(axis=(1, 2, 3)) / np.maximum(out, 1e-9)), 1.0)
        flow = flow * k[:, None]
        out = flow.sum(axis=1)
        into_comp = np.einsum("ji,jacs->iacs", flow, comp)                           # (80, 101, 2, 5)
        urb = N0[:, 1:].sum(axis=(2, 3, 4))
        wt = np.where(urb.sum(axis=1, keepdims=True) > 0, urb / np.maximum(urb.sum(axis=1, keepdims=True), 1e-9), np.array([[1.0, 0.0]]))      # (80, 2): town, city
        dN = np.zeros_like(N0)
        dN[:, 0] = -out[:, None, None, None] * comp
        dN[:, 1] = into_comp * wt[:, 0][:, None, None, None]
        dN[:, 2] = into_comp * wt[:, 1][:, None, None, None]
        sim.demography.add_array(sim, dN)
        d_slot = (dN.sum(axis=(1, 2, 3, 4)))
        self.n_prev = self.n_prev + d_slot
        self.mig_applied = self.mig.copy()
        self.pend = np.zeros((N, N))
        sim.m.setdefault("urban_wb", {})["moved"] = float(out.sum())
