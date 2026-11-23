"""V3-200: the community, identity and society_v2 facades."""
import numpy as np
import pytest

from kerala_sim.core_v3.facades_core import load_facades
from kerala_sim.core_v3.tick import build


def test_off_publishes_nothing_and_changes_nothing():
    a, b = build(), build()
    b.levers.set("facades.on", 0, "1961-12")
    for x in (a, b):
        x.levers.set("hartals.on", 0, "1961-12")                                    # V3-255: the hartals core reads the facades' protest events, so the economy is only unchanged with it off
    a.run(3); b.run(3)
    assert "society_facades" in a.m and "society_facades" not in b.m
    assert a.m["gdp"] == b.m["gdp"] and a.m["cpi"] == b.m["cpi"]                 # the facades apply nothing to the economy
    assert "facade_ch" not in b.state.hist


def test_cutover_month_is_neutral():
    sim = build()
    d = load_facades()
    sim.step()
    ch = sim.m["society_facades"]["channels"]
    v2 = ch["society_v2.month"]
    assert abs(v2["exclusion"]["dalit"] - d["v2"]["X"]["dalit"]) < 0.03     # January: the annual exclusion step runs as in legacy
    nat = ch["identity.state"]["national"]
    assert all(abs(nat[k] - d["n"][k]) < 0.01 for k in nat)
    assert abs(ch["community.pressure"]["org:nss"] - d["stock"]["org:nss"]) < 1e-3


def test_plain_takes_expectations_and_shocks_are_keyed():
    p = build(); p.run(6)
    assert p.m["society_facades"]["campaigns"] == 0 and p.m["society_facades"]["identity_fired"] == 0
    assert p.m["society_facades"]["exp_protests"] > 0
    a, b = build(shocks=True), build(shocks=True)
    a.run(12); b.run(12)
    assert a.m["society_facades"]["channels"]["identity.state"] == b.m["society_facades"]["channels"]["identity.state"]


def test_channel_reaches_the_government_agent():
    sim = build(politics=True, legislature=True, government=True)
    sim.run(2)
    vals = sim.government.fac.vals
    assert "community.pressure" in vals and "identity.pressure" in vals
    assert float(np.mean(list(vals["identity.pressure"].values()))) > 0
