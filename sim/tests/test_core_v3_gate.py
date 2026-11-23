"""V3-55: the project gate. Neutral when it never binds; slows, freezes and mothballs under an FX shortage; skills drain only with theta_gulf."""
import numpy as np

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def mk(n, **kw):
    L = Levers.load()
    for k, v in kw.items():
        L.set(k.replace("__", "."), v, "1961-12")
    sim = build(levers=L)
    return sim, sim.run(n)


def test_neutral_when_not_binding():
    off = {k.replace(".", "__"): 0 for k in ("plan.v2.on", "cap.v2.on", "credit.term.on", "infra.prod.on", "labour.pool.on", "gate.skill_resp.on")}    # V3-270 to V3-274: the bigger Plan and the skill response bind the gate; the old neutrality is checked with them off
    s1, h1 = mk(30, infra__on=0, **off)                                          # Growth 3: the infrastructure core adds stock only from the gate's completions, so it is off here (the test is about the gate)
    s0, h0 = mk(30, gate__on=0, infra__on=0, **off)
    for r1, r0 in zip(h1, h0):
        assert abs(r1["gate"]["spent"] / r1["gate"]["budget"] - 1.0) < 1e-12
        assert abs(r1["cpi"] / r0["cpi"] - 1.0) < 1e-3 and abs(r1["gdp"] / r0["gdp"] - 1.0) < 1e-3
    assert abs(h1[0]["gate"]["v"] - 1.0) < 1e-12 and h1[0]["gate"]["active"] == 198


def test_fx_shortage_slows_projects_freezes_and_mothballs():
    sim, h = mk(14, rbk__cover_halt=5.0, gate__fx_mode=0)               # V3-92: the old freeze (the smooth factor never freezes on FX alone)
    g = [r["gate"] for r in h]
    assert min(x["v"] for x in g) == 0.0 and any(x["freeze"] for x in g)
    assert g[-1]["spent"] < 0.6 * g[-1]["budget"]                      # overhead only (0.05 for the mothballed half, 0.25 x ... for the rest)
    for r in h:
        assert all(abs(r["checks"][k]) < 1e-9 for k in ("I-1", "I-2", "I-3", "I-4"))


def test_skills_drain_only_with_theta_gulf():
    a, ha = mk(36, gate__theta_gulf=0.0)
    b, hb = mk(36, gate__theta_gulf=20.0)
    assert np.all(np.array(hb[-1]["gate"]["N"]) < np.array(ha[-1]["gate"]["N"]))
    assert np.all(np.array(ha[-1]["gate"]["N"]) >= 0.95 * np.array(ha[0]["gate"]["N"]))
