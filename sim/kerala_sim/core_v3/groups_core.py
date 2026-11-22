"""groups_core (V3-57, Neon round 2 section 4a): seven interest groups with a clout weight, used ONLY as a steering weight on the government agent's bill choice.
Groups: landlords (owner class), planters (business), industrial unions (worker), agricultural unions (labourer), tenants (tenant), communities (middle class: the caste and religious
associations), Gulf households (remittance recipients; dormant before 1973). Clout
  C_i = (1 - d_C) C_i + d_C [a_w (W_i/W)^nu_w + a_n (N_i F_i/N)^nu_n + a_o O_i], normalised to sum 1;   O_i = clamp((1 - d_O) O_i + b_gr grievance + b_lit literacy, 0, 1)
with W_i the group's deposits on the balance sheet (cells by class), N_i its persons. Bill choice: each catalogue domain d gets the bias  scale x sum_i Omega_i C_i s_{i,d}  (logits added
through the agent's own `_steer_bias`), s the group's stance on the domain (estimates). The seat-based vote of legislature_core is untouched: this core never reads or writes it.
`groups.on` is 0 by default (pending the user): with it at 0 nothing is computed and the run is identical."""
from __future__ import annotations

import numpy as np

from .education_core import lit_scale

GROUPS = ("landlords", "planters", "industrial_unions", "agricultural_unions", "tenants", "communities", "gulf_households")
DOMAINS = ("spending", "foreign", "money", "industry", "tax", "land", "labour", "constitution", "food", "trade", "education", "social", "community", "language", "health", "defence", "power", "science", "transport")
CLASS_OF = (0, 5, 3, 2, 1, 4, None)                      # owner, business, worker, labourer, tenant, middle; Gulf households by remittance share


class GroupsCore:
    name = "groups_core"

    def calibrate(self, sim) -> None:
        h = sim.state.hist
        h["clout"] = np.ones(len(GROUPS)) / len(GROUPS)
        h["mob"] = np.full(len(GROUPS), float(sim.L("groups.mob0")))

    def _wealth_voters(self, sim):
        s, cal = sim.state, sim.state.cal
        c = s.cells
        dep = np.maximum(c.deposits, 0.0).sum(axis=(0, 1, 2))
        per = c.persons.sum(axis=(0, 1, 2))
        W = np.zeros(len(GROUPS)); N = np.zeros(len(GROUPS))
        rem = float(cal["Rtot0"] * sim.m["E"] / max(float(c.gross.sum()), 1e-9))        # remittances over household income: the Gulf households' weight
        for i, k in enumerate(CLASS_OF):
            if k is None:
                W[i] = rem * float(dep.sum()); N[i] = rem * float(per.sum())
            else:
                W[i], N[i] = float(dep[k]), float(per[k])
        return W, N

    def step(self, sim) -> None:
        if float(sim.L("groups.on")) <= 0:
            return
        h, m = sim.state.hist, sim.m
        lv = lambda k: float(sim.L(k))
        W, N = self._wealth_voters(sim)
        grievance = float(np.clip(m.get("unrest", m.get("unemp_rate", 0.0)), 0.0, 1.0))
        O = np.clip((1.0 - lv("groups.delta_o")) * h["mob"] + lv("groups.beta_gr") * grievance + lv("groups.beta_lit") * lv("groups.literacy") * lit_scale(sim), 0.0, 1.0)
        h["mob"] = O
        F = lv("groups.voter_share")
        target = lv("groups.a_w") * (W / max(W.sum(), 1e-9)) ** lv("groups.nu_w") + lv("groups.a_n") * (N * F / max(N.sum() * F, 1e-9)) ** lv("groups.nu_n") + lv("groups.a_o") * O
        C = (1.0 - lv("groups.delta_c")) * h["clout"] + lv("groups.delta_c") * target
        h["clout"] = C / C.sum()
        m["clout"] = h["clout"].copy()

    def bias(self, sim) -> tuple:
        """Logit biases by catalogue domain (a prefix key 'domain.') for the government agent."""
        h = sim.state.hist
        S = np.asarray(sim.L("groups.stance"), float)                      # (groups, domains)
        om = np.asarray(sim.L("groups.omega"), float)
        v = (om * h["clout"]) @ S
        sc = float(sim.L("groups.scale"))
        return tuple((f"{d}.", float(sc * v[j])) for j, d in enumerate(DOMAINS) if abs(v[j]) > 1e-12)
