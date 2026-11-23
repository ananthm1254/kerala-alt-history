"""V3-52: dated Bank Rate, CRR, SLR and advance-rate ceilings; the lending rate follows Bank Rate + spread, capped by the ceiling."""
import numpy as np

from kerala_sim.core_v3.levers import Levers
from kerala_sim.core_v3.tick import build


def run(n, **kw):
    L = Levers.load()
    for k, v in kw.items():
        L.t[k.replace("__", ".")]["value"] = v
        L.t[k.replace("__", ".")]["changes"] = []
    sim = build(levers=L)
    rows = []
    for _ in range(n):
        sim.run(1); rows.append((sim.state.label, dict(sim.m["credit"]), float(sim.m["bank_rate"]), float(sim.m["r_L"])))
    return sim, rows


def test_dated_levers():
    L = Levers.load()
    assert L.at("rbk.bank_rate", "1961-12") == 0.04 and L.at("rbk.bank_rate", "1963-01") == 0.045
    assert L.at("rbk.bank_rate", "1964-09") == 0.05 and L.at("rbk.bank_rate", "1965-02") == 0.06
    assert L.at("bank.crr", "1962-08") == 0.05 and L.at("bank.crr", "1962-09") == 0.03
    assert L.at("bank.slr", "1964-08") == 0.2 and L.at("bank.slr", "1964-09") == 0.25
    assert L.at("credit.rate_ceiling", "1964-08") == 0.0 and L.at("credit.rate_ceiling", "1964-09") == 0.09 and L.at("credit.rate_ceiling", "1965-02") == 0.10


def test_ceiling_caps_the_lending_rate_and_cover_rule_stays_separate():
    sim, rows = run(48, rbk__rate_step=0.0, credit__slack__on=0, credit__tight_term__on=0, credit__deepen__on=0)    # the cutover spread (V3-281/282 move it by design)
    for lab, c, br, rl in rows:
        ceil = c["ceiling"]
        assert (rl <= ceil + 1e-12) if ceil > 0 else True
    lab, c, br, rl = rows[-1]
    assert abs(br - 0.06) < 1e-12                                  # no cover-rule add: the dated Bank Rate alone
    assert abs(rl - (br + 0.015)) < 2e-3                           # Bank Rate + the cutover spread (lending 5.5% at a 4% Bank Rate)
    sim2, rows2 = run(48, rbk__cover_rate_steps=1)
    assert rows2[-1][2] > rows[-1][2]                              # the cover rule's add stacks on top


def test_cutover_rates_unchanged_and_invariants():
    sim, rows = run(3)
    assert abs(rows[0][3] - 0.055) < 2e-3
    h = sim.run(2)
    for r in h:
        assert all(abs(r["checks"][k]) < 1e-9 for k in ("I-1", "I-2", "I-3", "I-4"))


def test_cover_rate_steps_switch():
    sim, rows = run(48, rbk__cover_rate_steps=0)
    assert abs(rows[-1][2] - 0.06) < 1e-12 and not any(c["rate_binds"] for _, c, _, _ in rows)
    assert Levers.load().at("rbk.cover_rate_steps", "1962-01") == 0                    # V3-60: default off (user, 2026-11-22)
