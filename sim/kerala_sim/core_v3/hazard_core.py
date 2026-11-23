"""hazard_core (V3-202): light natural disasters (floods, landslides, cyclones) by division, with damage to the capital stock (sector capacity) and relief through
the ledger as government spending. Neon round 9 C (sections 1, 2, 6.2) cut to the three hazards the record anchors (Hydrogen round 9, 4B; disasters_kerala.csv).

Each month (hazard.on = 1): events of hazard h arrive at rate  rate_h x season_h[month] x (rain_ratio^beta_h / its mean over the 1901-60 table)  (the monsoon is the
one common driver, so floods and landslides cascade together; the cyclone has no rain driver). Each event destroys loss_h (Rs lakh, 1961 real) of capital, spread over
the sectors by the vulnerability matrix V_h and over the divisions by the weights w_h; deaths and damaged houses per event are published. The plain run takes the expected
number of events (and the mean severity); a shocks run draws Poisson events with lognormal severity on the core's own stream sim.rng("hazard") (Channel A, stock: it
writes only capacity; deaths are reported, not yet put into the cohort demography; epidemics belong to the health core).
No double count: the 1961 capacity and depreciation already carry the baseline disaster loss, and the 1961 budget the baseline relief. The core therefore applies only the
DEVIATION from the baseline (expected events at a normal monsoon): a wet year takes capacity down, a dry year gives a little back, and a dated `hazard.pulse` multiplier
(a scenario choice, a lever) adds a named flood or storm. Relief is the same deviation x hazard.relief_share, paid over three months (hazard.relief_lag), part cash
transfers to households (m["transfers"]) and part reconstruction purchases (m["G_purch"]); both post through fiscal.settle on the ledger, so the deficit and its financing
follow. Held: deaths into demography, insurance (hazard.insured = 0), coastal erosion, droughts (rice.crop_real and the rain indices carry them), epidemics (health core),
the monsoon latent-factor copula and the certainty-equivalent multiplier (plain-run Jensen bias)."""
from __future__ import annotations

import numpy as np

from . import kits

H = ("flood", "landslide", "cyclone")
DIVS = ("travancore", "cochin", "malabar", "canara", "islands")


class HazardCore:
    name = "hazard_core"

    def calibrate(self, sim) -> None:
        y0, arr, normal = kits.rain_arrays()
        ratio = arr / normal                                                    # (years, 12)
        beta = np.array(sim.L("hazard.rain_beta"), float)
        self.norm = np.array([[float(np.mean(ratio[:, mo] ** b)) for mo in range(12)] for b in beta])    # (3, 12)
        cap0 = np.asarray(sim.state.sec.cap, float)
        self.cap0_sum = float(cap0.sum())
        V = np.array(sim.L("hazard.vuln"), float)                                # (3, 13)
        self.vn = V / np.maximum((V * cap0).sum(axis=1, keepdims=True) / self.cap0_sum, 1e-12)           # capacity-weighted mean of 1
        self.kval0 = float(sim.L("hazard.k_gdp")) * 12.0 * self.cap0_sum
        sim.state.hist["hazard_ring"] = [0.0, 0.0, 0.0]                          # relief owed from the last three months (Rs lakh real)
        sim.state.hist["hazard_year"] = {"loss": 0.0, "deaths": 0.0, "houses": 0.0, "relief": 0.0, "dev": 0.0, "events": np.zeros(3)}

    def step(self, sim) -> None:
        if float(sim.L("hazard.on")) <= 0:
            return
        s, m, h = sim.state, sim.m, sim.state.hist
        mo = int(s.label[5:7])
        L = lambda k: sim.L(k)
        rate, loss = np.array(L("hazard.rate"), float), np.array(L("hazard.loss"), float)
        season = np.array(L("hazard.season"), float)[:, mo - 1]
        beta = np.array(L("hazard.rain_beta"), float)
        pulse = np.array(L("hazard.pulse"), float)
        rr = float(np.clip(m.get("rain_ratio", 1.0), 0.2, 4.0))
        mult = rr ** beta / self.norm[:, mo - 1]
        base_n = rate * season                                                    # the baseline events this month (a normal monsoon)
        lam = base_n * mult * pulse
        if "env_haz" in m:
            lam = lam * m["env_haz"]                                              # V3-260: forest loss and the sand deficit (environment core), 1.0 at the cutover
        sev = np.ones(3)
        if sim.shocks:
            rng = sim.rng("hazard")
            n = rng.poisson(lam).astype(float)
            sg = float(L("hazard.sev_sigma"))
            sev = np.array([float(np.exp(rng.normal(-0.5 * sg * sg, sg, int(k))).sum() / max(k, 1)) if k > 0 else 1.0 for k in n])
            ev = n
        else:
            ev = lam
        real = ev * sev * loss                                                    # Rs lakh, 1961 real
        dev = real - base_n * loss                                                # the deviation from the baseline already inside depreciation and the budget
        f = dev / self.kval0
        frac = (f[:, None] * self.vn).sum(axis=0)                                 # capacity share lost, by sector (>0 loses)
        s.sec.cap = np.asarray(s.sec.cap, float) * np.clip(1.0 - frac, 0.0, 1.0)
        # relief, from the deviation, paid over the lag profile, in nominal money
        ring = h["hazard_ring"]
        ring.append(float(dev.sum()) * float(L("hazard.relief_share")))
        prof = np.array(L("hazard.relief_lag"), float)
        owed = float(sum(prof[k] * ring[-1 - k] for k in range(len(prof)))) if len(ring) >= len(prof) else 0.0
        del ring[0]
        price = float(np.average(s.sec.price, weights=np.maximum(np.asarray(s.sec.cap, float), 1e-9)))          # the sectors' price index, 1.0 at the cutover
        amt = owed * (float(np.asarray(s.sec.cap).sum()) / self.cap0_sum) * price
        cash = amt * (1.0 - float(L("hazard.rebuild_share")))
        m["transfers"] = m["transfers"] + cash
        m["G_purch"] = m["G_purch"] + (amt - cash)
        w = np.array(L("hazard.div_w"), float)                                    # (3, 5)
        loss_div = (real[:, None] * w)
        deaths = ev * sev * np.array(L("hazard.deaths"), float)
        houses = ev * sev * np.array(L("hazard.houses"), float)
        applied = 0.0
        if float(L("hazard.deaths.on")) > 0:                                      # V3-245: the deviation from the baseline deaths goes into the cohort array
            ex = (ev * sev - base_n) * np.array(L("hazard.deaths"), float) * float(L("hazard.deaths.scale"))
            applied = sim.demography.apply_extra_deaths(sim, (ex[:, None] * w).sum(axis=0))
        y = h["hazard_year"]
        y["loss"] += float(real.sum()); y["deaths"] += float(deaths.sum()); y["houses"] += float(houses.sum()); y["relief"] += amt; y["dev"] += float(dev.sum()); y["events"] = y["events"] + ev
        m["hazard"] = {"events": ev.copy(), "loss_lakh": real.copy(), "deviation_lakh": float(dev.sum()), "relief_lakh": amt, "deaths": deaths.copy(), "houses": houses.copy(),
                       "loss_by_division": loss_div.sum(axis=0), "deaths_applied": applied, "cap_loss_frac": float(frac @ (np.asarray(s.sec.cap, float)) / max(float(np.asarray(s.sec.cap).sum()), 1e-9))}
        if mo == 12:
            m["hazard"]["year"] = dict(y)
            h["hazard_year"] = {"loss": 0.0, "deaths": 0.0, "houses": 0.0, "relief": 0.0, "dev": 0.0, "events": np.zeros(3)}
