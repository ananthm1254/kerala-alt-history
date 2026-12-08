"""politics_core (stage 3): wraps the existing kerala_sim.politics.PoliticalWorld (sentiment, movements, parties) and drives it from the v3 state.
The legislature kernel is not wired in this slice (named in the report). New: a cell living-standard signal (Gemini part 2, original equations):
  SoL_i = (C_i / seasonal factor) / (N^ae_i P^eff_i), P^eff_i = Laspeyres index at the cell's cutover budget shares with rice at the blended
  ration/open price and the sales tax on the non-rice goods; dSoL = ln(SoL_t / mean of the last 12 months);
  L = max(0, -dSoL), G+ = max(0, dSoL); h_prices = gamma_p max(0, dln P^eff - pi_tol); h_wages = gamma_w max(0, -dln(C/N^ae));
  G^sol_t = delta G^sol_{t-1} - kappa_loss L + kappa_gain G+; G^eff = clip(G^base + G^sol, 0.05, 0.95).
Seasonal consumption is divided out (V3-27) so the lean season is not read as a crisis. The cells' signals reach the seats by the seat's division, per
community and class. The legacy macro price and food-premium inputs are replaced by these (inflation input held at 0, as at the 1961-12 cutover, food 0)."""
from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np
from .cuts import DEFAULT, cache

CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "pw_1961-12.pkl"
IDX_WORKER, IDX_LABOURER, IDX_BUSINESS = 3, 2, 5


def load_pw(cut: str = DEFAULT):
    path = cache("pw", cut, CACHE)                                         # V3-73: keyed by the cut
    if path.is_file():
        return pickle.loads(path.read_bytes())
    from .cuts import world as world_at
    pw = world_at(cut).by_key["politics"].pw
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(pickle.dumps(pw, protocol=4))
    return pickle.loads(path.read_bytes())


def _lever(sim, key: str) -> float:
    return float(sim.L(key)) if key in sim.levers.t else 0.0


def event_tilt(sim, pw, a: float) -> float:
    """1965 builds F1 and F2 (V3-461, V3-462): the month's approval tilt (share, uniform over the electorate) from food distress, a local-poll swing and plain-run unrest.
    It is a separate term, taken out of pw.G before the kernel steps and put back after, so it fades when its cause does. Every part is 0 before 1965-01; with all off
    nothing is written."""
    h = sim.state.hist
    w_food, w_poll, unrest = _lever(sim, "politics.food_distress_w"), _lever(sim, "localpolls.signal_weight"), _lever(sim, "politics.unrest_plain_on")
    if w_food <= 0.0 and w_poll <= 0.0 and unrest <= 0.0:
        h.pop("pol_tilt", None)
        return 0.0
    z = h.setdefault("pol_tilt", {"food": 0.0, "poll": 0.0, "unrest": 0.0, "total": 0.0, "ring": []})
    # F1: food distress over the floor (last month's agitation level, strain_core.food_level)
    x = max(0.0, float(h.get("food_agit", {}).get("level", 0.0)) - float(sim.L("politics.food_distress_floor"))) if w_food > 0.0 else 0.0
    z["food"] += float(sim.L("politics.food_distress_adj")) * (-w_food * x - z["food"])
    if x > 0.0:
        pw.griev["prices"] = np.clip(pw.griev["prices"] + a * float(sim.L("politics.food_distress_griev")) * x, 0.0, 2.0)
    # F2: the last local poll's swing for or against the Government, fading over localpolls.signal_months
    z["poll"] = 0.0
    last = h.get("local_poll_signal")
    if w_poll > 0.0 and last:
        age = (int(sim.state.label[:4]) - int(last["label"][:4])) * 12 + int(sim.state.label[5:7]) - int(last["label"][5:7])
        span = float(sim.L("localpolls.signal_months"))
        if 0 < age <= span:
            z["poll"] = w_poll * float(last["swing"]) * (1.0 - (age - 1) / span)
    # F2: police firings and political killings over their own trailing mean, and hartal days far over the normal month
    z["unrest"] *= 0.5 ** (1.0 / float(sim.L("politics.unrest.halflife")))
    if unrest > 0.0:
        hit = h.get("justice", {}).get("approval_hit")
        if hit is not None:
            ring = z["ring"]
            if ring:
                z["unrest"] -= float(sim.L("politics.unrest.justice_w")) * max(0.0, float(hit) - sum(ring) / len(ring))
            z["ring"] = (ring + [float(hit)])[-12:]
        days = h.get("hartals", {}).get("days")
        if days is not None:
            free = float(sim.L("politics.unrest.hartal_free")) * float(sim.L("hartals.days0")) / 12.0
            z["unrest"] -= float(sim.L("politics.unrest.hartal_w")) * max(0.0, float(days) - free)
    else:
        z["unrest"] = 0.0
    z["total"] = z["food"] + z["poll"] + z["unrest"]
    return z["total"]


class PoliticsCore:
    name = "politics_core"

    def calibrate(self, sim) -> None:
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        self.pw = load_pw(sim.cut)
        self.elections = None                                                     # V3-74: an ElectionDriver once a steer names an election
        self.steer_events: list = []                                              # V3-75: the steer's opinion events ({label, months, event})
        from .news_v3 import NewsV3
        self.news = NewsV3(sim.cut)                                               # V3-78: political news (politics.news.on)
        pw = self.pw
        S, C, K, L = pw.G.shape
        self.shape = (S, C, K, L)
        cal["Gsol"] = np.zeros((S, C, K))
        self._n_ae = float(sim.L("politics.adult_equiv"))
        P = s.cells.persons
        seasf = cal["seasf0"]
        Peff0 = np.ones(P.shape)
        sol0 = (s.cells.cons / seasf) * 1e5 / np.maximum(self._n_ae * P * Peff0, 1e-9)
        h["sol_ring"] = [sol0.copy() for _ in range(12)]
        h["peff_prev"] = Peff0
        h["csa_prev"] = (s.cells.cons / seasf) / np.maximum(P, 1e-9)
        h["gdp_hist"] = []
        h["roll_base"] = P.sum(axis=(1, 3)).copy()                                 # V3-321: persons by division and community at the cut (the January roll's base)
        if sim.cut == DEFAULT:
            self.g_cut = 0.0145                                                   # the World's 1961 real growth (1.45 percent)
        else:                                                                     # V3-73: the World's real growth in the cut year
            from .prod_core import load_prod
            self.g_cut = float(load_prod(sim.cut)["y1961"]["real_growth_pct"]) / 100.0
        h["q_year"] = [float(s.sec.output.sum())] * 0

    def _to_seats(self, x, P) -> np.ndarray:
        """(D,U,C,K) cell values -> (S,C,K,L) seat arrays by the seat's division (persons-weighted over settlements)."""
        pw = self.pw
        num = (x * P).sum(axis=1)
        den = P.sum(axis=1)
        xd = np.where(den > 0, num / np.maximum(den, 1e-12), 0.0)             # (D,C,K)
        return xd[pw.E.div][..., None] * np.ones(self.shape)

    def step(self, sim) -> None:
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        pw = self.pw
        P = s.cells.persons
        Cc = s.cells.cons
        seasf = m["seasf"]
        # ---- the living-standard signal
        peff = np.where(P > 0, (cal["w0"] * m["Pc"]).sum(axis=-1), 1.0)                  # (D,U,C,K), 1.0 at the cutover
        csa = (Cc / seasf) / np.maximum(P, 1e-9)
        sol = (Cc / seasf) * 1e5 / np.maximum(self._n_ae * P * peff, 1e-9)
        ring = h["sol_ring"]
        mean12 = np.mean(ring, axis=0)
        dsol = np.where(mean12 > 0, np.log(np.maximum(sol, 1e-12) / np.maximum(mean12, 1e-12)), 0.0)
        ring.pop(0); ring.append(sol.copy())
        rs = m.get("econ_rs_cells")                                               # Milestone 7, econ_rs.mode 2: the Rust cells' signal
        if rs is not None:
            dsol = np.where(P > 0, rs["dsol"], 0.0)
            peff = np.where(P > 0, rs["p_eff"] / np.maximum(h.setdefault("peff_rs0", rs["p_eff"].copy()), 1e-12), 1.0)
        loss, gain = np.maximum(0.0, -dsol), np.maximum(0.0, dsol)
        dlnp = np.log(peff / h["peff_prev"])
        if rs is not None:
            # Milestone 8.5 (D-132): the wage signal on the Rust cells' own seasonally adjusted spending per adult equivalent
            # (SoL times their price level), against its own last month, not v3's seasonal factor and v3's cutover spending.
            csa_rs = np.where(P > 0, rs["sol"] * rs["p_eff"], 0.0)
            prev = h.get("csa_rs_prev")
            prev = csa_rs if prev is None else prev
            dlnc = np.where(P > 0, np.log(np.maximum(csa_rs, 1e-12) / np.maximum(prev, 1e-12)), 0.0)
            h["csa_rs_prev"] = csa_rs
        else:
            dlnc = np.log(np.maximum(csa, 1e-12) / np.maximum(h["csa_prev"], 1e-12))
        h["peff_prev"], h["csa_prev"] = peff, csa
        gp, gw, tol = float(sim.L("politics.gamma_p")), float(sim.L("politics.gamma_w")), float(sim.L("politics.pi_tol"))
        h_prices = gp * np.maximum(0.0, dlnp - tol)
        h_wages = gw * np.maximum(0.0, -dlnc)
        delta = 0.5 ** (1.0 / float(sim.L("politics.halflife")))
        gs_cell_inc = -float(sim.L("politics.kappa_loss")) * loss + float(sim.L("politics.kappa_gain")) * gain
        gain_seat = self._to_seats(gs_cell_inc, P)[..., 0]
        # ---- the macro inputs of the legacy politics engine, from the v3 state
        q = float(m["q"].sum())
        qh = h["gdp_hist"]
        qh.append(q)
        pop_g = float(np.log(P.sum() / s.marks["pop_total"]))
        if len(qh) >= 13:
            growth_total = float(np.sum(qh[-12:]) / np.sum(qh[-24:-12]) - 1.0) if len(qh) >= 24 else self.g_cut
        else:
            growth_total = self.g_cut
        pg = (cal["cbr0"] - cal["cdr0"]) / 1000.0
        growth = (1.0 + growth_total) / (1.0 + pg) - 1.0
        u_in = float(sim.L("politics.unemployment_default")) * m["unemp_rate"] / cal.get("u_ref", s.marks["unemployment_rate"])
        inp = {"growth": growth, "growth_neutral": 0.0, "inflation": 0.0, "union": float(sim.L("politics.union")), "food": 0.0,
               "events": self._events_now(s.label) + self._news(sim), "policy_effects": list(pw.policies_in_force), "unemployment": u_in}
        lg = h.get("land_grievance")                                              # V3-325: last month's land hurt (land.feed.on, politics link)
        if lg is not None and float(sim.L("land.feed.on")) > 0 and float(sim.L("land.feed.politics")) > 0:
            inp["land_hurt"] = {"grievance": lg, "k_land": float(sim.L("land.feed.k_land")), "k_landlord": float(sim.L("land.feed.k_landlord"))}
        # ---- one month: take the old living-standard tilt out, step the kernel, add the grievances, put the new tilt back
        gold = cal["Gsol"][..., None] * np.ones(self.shape)
        pw.G = np.clip(pw.G - gold, 0.0, 1.0)
        tilt_old = h.get("pol_tilt", {}).get("total", 0.0)                       # 1965 builds F1, F2: last month's event tilt comes out too
        if tilt_old:
            pw.G = np.clip(pw.G - tilt_old, 0.0, 1.0)
        n_hist = len(pw.history)
        rng = sim.rng("politics")
        pw.step(1.0 / 12.0, inp, rng, auto=True, legitimacy=pw.legitimacy())
        a = 1.0 - np.exp(-pw.P["griev_decay"] / 12.0)
        pw.griev["prices"] = np.clip(pw.griev["prices"] + a * self._to_seats(h_prices, P), 0.0, 2.0)
        pw.griev["wages"] = np.clip(pw.griev["wages"] + a * self._to_seats(h_wages, P), 0.0, 2.0)
        cal["Gsol"] = delta * cal["Gsol"] + gain_seat
        pw.G = np.clip(pw.G + cal["Gsol"][..., None] * np.ones(self.shape), 0.02, 0.98)
        tilt = event_tilt(sim, pw, a)
        if tilt:
            pw.G = np.clip(pw.G + tilt, 0.02, 0.98)
        from . import parties_v3                                                 # 1965 builds F4: parties the steer founds
        parties_v3.step(sim, self)
        if self.elections is not None:                                            # V3-74: the campaign window and the general election (steer only)
            self.elections.after_step(sim, pw)
            self.elections.maybe_run(sim, self)
        if any(x.get("kind") == "change_of_government" for x in pw.history[n_hist:]):
            h.pop("pol_tilt", None)                                              # the honeymoon reset replaced the approval stock: the old ministry's tilt goes with it
        from . import local_polls_v3                                             # V3-438 (A34): the five-yearly local polls (localpolls.on, from 1965-01)
        local_polls_v3.step(sim, self)
        if float(sim.L("politics.rolls.on")) > 0:                                 # V3-321: the January roll revision (from 1962-01)
            from . import vacancy_v3
            vacancy_v3.january_roll(sim, self)
        if float(sim.L("politics.byelection.on")) > 0:                            # V3-321: deaths vacate seats; by-elections follow (from 1962-01)
            from . import vacancy_v3
            vacancy_v3.byelections(sim, self)
        W = pw.E.W
        byk = (pw.G * W).sum(axis=(0, 1, 3)) / np.maximum(W.sum(axis=(0, 1, 3)), 1e-12)
        m["approval"] = float(pw.approval())
        m["approval_class"] = byk
        m["unrest"] = float(pw.unrest())
        m["gov"] = list(pw.gov.get("parties", []))

    def _news(self, sim) -> list:
        """V3-78: the month's news events (none when politics.news.on is 0: the old path)."""
        if float(sim.L("politics.news.on")) <= 0:
            return []
        camp = self.elections.campaign_label(sim.state.label) if self.elections is not None else None
        ev = self.news.month(sim, self.pw, camp)
        sim.m["news"] = {"n_active": len(self.news.active), "n_events": len(ev)}
        return ev

    def set_elections(self, entries: dict) -> None:
        """V3-74: the steering file's `elections` ({year: {month, system, cutoff, mmp_rule, accepted}})."""
        from .elections_v3 import ElectionDriver
        self.elections = ElectionDriver(entries) if entries else None

    def _events_now(self, label: str) -> list:
        """V3-75: the steer's opinion events active this month (the legacy _bridge `event`: from its label for `months` months)."""
        if not self.steer_events:
            return []
        from .cuts import months_since
        return [dict(e["event"]) for e in self.steer_events if 0 <= months_since(e["label"], label) < int(e["months"])]
