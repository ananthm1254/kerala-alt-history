"""culture_core (round 3, V3-71; design collab/core-v3/ROUND3-ENGINES.md section 4, Neon round 3 engine 4): culture industries, indicators only.

It posts nothing and re-splits no demand, so the macro run is identical with culture.on = 1 or 0 (tested). Each month, by Neon's equations, with
every scale fixed so the 1961 values are the culture.base levels (Neon's 1960 anchors x 1.354 for the kingdom where they are real-Kerala counts):
  cinema spending C_cin = theta Y_d (1 + eta_u Urb)(1 - entertainment tax)^eps (Y_d: household consumption, real against 1961);
  Malayalam share S_dom = sigma(b0 + b1 Lit + b2 film subsidy + b3 awards - b4 censorship - b5 other-language competition);
  films a month lambda = max(0.2/12, phi (S_dom C_cin + subsidy) / film cost x min(1.5, H / H_ref)); halls H follow cinema spending;
  press circulation moves to k x literate population x real income^eps (1 + 0.15 election) x max(0.35, newsprint FX share) (0.35: domestic mills);
  libraries grow with grants and new literates; book titles B = psi LIB^0.4 (circulation / 1e5)^0.5 (1 - 0.3 censorship);
  troupes move to kappa LIB^0.5 (1 + 0.25 competition) - gamma (H - H0).
Events (landmark film, literary movement, censorship row, studio collapse) are drawn only in an ensemble (shocks=True) on sim.rng("culture"),
hazards capped at 0.15 a month, and logged as {label, type, metrics, name: None}. NO NAMES ARE GENERATED: the real works and people of Malayalam
cinema and letters exist in this world (real-world facts), and invented ones are proposed canon; the year cycle fills the name from the real record
or from approved canon. press_idx (circulation against 1961) is read by statecap_core."""
from __future__ import annotations

import math

import numpy as np

from .education_core import lit_scale


def sig(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-40.0, min(40.0, x))))


def logit(p: float) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


class CultureCore:
    name = "culture_core"

    def calibrate(self, sim) -> None:
        self.ready = False
        self.press_idx = 1.0
        self.events: list = []

    def _inputs(self, sim) -> dict:
        s, m, L = sim.state, sim.m, sim.L
        soc = getattr(sim, "society", None)
        lit = (float(soc.lit) if soc is not None and getattr(soc, "lit", None) is not None else float(L("labour.literacy_fallback"))) * lit_scale(sim)
        P = np.asarray(s.cells.persons, float)
        urb = float(P.sum(axis=tuple(i for i in range(P.ndim) if i != 1))[1:].sum() / max(P.sum(), 1e-9)) if P.ndim >= 2 and P.shape[1] == 3 else float(L("culture.urb_fallback"))
        cpi = float(m.get("cpi", s.hist["cpi_hist"][-1]))
        return {"lit": lit, "urb": urb, "pop": float(P.sum()), "y": float(m.get("C_total", 0.0)) / max(cpi, 1e-9)}

    def _setup(self, sim, x: dict) -> None:
        L, b = sim.L, sim.L("culture.base")
        self.x0 = dict(x)
        self.H, self.lib, self.troupes = float(b["halls"]), float(b["libraries"]), float(b["troupes"])
        self.circ, self.H0 = float(b["circulation"]), float(b["halls"])
        self.cin0 = self._cin_raw(sim, x)
        self.b0 = logit(float(b["s_dom"])) - self._s_x(sim, x)
        self.films0 = float(b["films_year"]) / 12.0
        self.k_press = self.circ / self._press_raw(sim, x)
        self.psi = float(b["books_month"]) / (self.lib ** 0.4 * (self.circ / 1e5) ** 0.5 * (1.0 - 0.3 * float(L("culture.censorship"))))
        self.kap_t = self.troupes / (self.lib ** 0.5 * (1.0 + 0.25 * float(L("statecap.competition"))))
        self.lit_pop_prev = x["lit"] * x["pop"]
        self.ready = True

    def _cin_raw(self, sim, x) -> float:
        L = sim.L
        return x["y"] * (1.0 + float(L("culture.eta_u")) * x["urb"]) * (1.0 - float(L("culture.ent_tax"))) ** float(L("culture.eps_tax"))

    def _s_x(self, sim, x) -> float:
        L = sim.L
        return (float(L("culture.b_lit")) * x["lit"] + float(L("culture.b_subsidy")) * float(L("culture.film_subsidy")) + float(L("culture.b_awards")) * float(L("culture.awards"))
                - float(L("culture.b_censor")) * float(L("culture.censorship")) - float(L("culture.b_compete")) * float(L("culture.competition")))

    def _press_raw(self, sim, x) -> float:
        L = sim.L
        y_rel = x["y"] / max(self.x0["y"], 1e-9)
        return x["lit"] * x["pop"] * y_rel ** float(L("culture.eps_press")) * (1.0 + 0.15 * float(L("labour.election"))) * max(0.35, float(L("culture.newsprint_fx")))

    def step(self, sim) -> None:
        L, m = sim.L, sim.m
        if float(L("culture.on")) <= 0:
            return
        x = self._inputs(sim)
        if not self.ready:
            self._setup(sim, x)
        b = L("culture.base")
        cin = self._cin_raw(sim, x) / max(self.cin0, 1e-9)                       # cinema spending, real, against 1961
        s_dom = sig(self.b0 + self._s_x(sim, x))
        subsidy = float(L("culture.film_subsidy"))
        lam = max(0.2 / 12.0, self.films0 * (s_dom * cin + subsidy) / float(b["s_dom"]) * min(1.5, self.H / self.H0))
        sp = float(L("culture.speed"))
        self.H += sp * (self.H0 * cin - self.H)
        target = self.k_press * self._press_raw(sim, x)
        self.circ += sp * (target - self.circ)
        self.press_idx = self.circ / float(b["circulation"])
        lit_pop = x["lit"] * x["pop"]
        self.lib += float(L("culture.lib_grant")) + float(L("culture.lib_per_literate")) * max(0.0, lit_pop - self.lit_pop_prev)
        self.lit_pop_prev = lit_pop
        books = self.psi * self.lib ** 0.4 * (self.circ / 1e5) ** 0.5 * (1.0 - 0.3 * float(L("culture.censorship")))
        t_target = self.kap_t * self.lib ** 0.5 * (1.0 + 0.25 * float(L("statecap.competition"))) - float(L("culture.troupe_hall")) * (self.H - self.H0)
        self.troupes += sp * (max(0.0, t_target) - self.troupes)
        out = {"cinema_spend_idx": cin, "s_dom": s_dom, "films_month": lam, "halls": self.H, "circulation": self.circ, "press_idx": self.press_idx,
               "libraries": self.lib, "books_month": books, "troupes": self.troupes}
        if sim.shocks:
            rng = sim.rng("culture")
            cap = float(L("culture.event_cap"))
            hz = {"landmark_film": min(cap, float(L("culture.h_film")) * lam * s_dom), "literary_movement": min(cap, float(L("culture.h_letters")) * books / max(float(b["books_month"]), 1e-9)),
                  "censorship_row": min(cap, float(L("culture.h_censor")) * float(L("culture.censorship"))), "studio_collapse": min(cap, float(L("culture.h_collapse")) * max(0.0, 1.0 - cin))}
            for typ, p in hz.items():
                if rng.random() < p:
                    self.events.append({"label": sim.state.label, "type": typ, "name": None, "metrics": {k: round(float(v), 4) for k, v in out.items()}})
        m["culture"] = out
