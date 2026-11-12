"""T-0112: the 1956 builds (G6 Acts counter, G5 annual poverty, C3 Suez, C1 export credit)."""
import pytest


def test_g6_gate_c_counts_the_acts_the_house_passed():
    from kerala_sim.world import gate_c
    r = gate_c.run_seed((1, "1952-08", {}))
    y = r["per_year"]["1952"]
    assert y["acts_passed"] > 5 and y["acts_passed"] > y["gov_votes_passed"]          # was 0: only the government agent's own votes were counted


def _months(year, vals):
    return [{"label": f"{year}-{i + 1:02d}", "welfare": {"poverty_pct": v}} for i, v in enumerate(vals)]


def test_g5_annual_poverty_is_the_twelve_month_mean_from_1956_only():
    from kerala_sim.world.accounts import year_accounts
    vals = [41, 45, 50, 60, 58, 55, 52, 49, 47, 44, 42, 41]
    a = year_accounts(_months(1956, vals))["welfare"]
    assert abs(a["annual"]["poverty_pct"] - sum(vals) / 12) < 1e-9 and "series_break" in a["annual"]
    assert a["december"]["poverty_pct"] == 41                                   # beside the monthly and the December value
    assert "annual" not in year_accounts(_months(1955, vals))["welfare"]        # 1955 is unchanged


def test_c3_suez_factor_starts_and_ends_on_its_labels():
    from kerala_sim.world.kits import suez
    eu = 0.5
    assert suez.factor("1956-10", "tea", eu)[0] == 1.0                              # nothing before November 1956
    f_nov = suez.factor("1956-11", "tea", eu)[0]
    f_dec = suez.factor("1956-12", "tea", eu)[0]
    f_apr = suez.factor("1957-04", "tea", eu)[0]
    assert f_nov < f_dec < 1.0 and f_dec < f_apr < 1.0                              # the first month adds the delay; freight +25% bites harder than +15%
    assert suez.factor("1957-05", "tea", eu)[0] > 1.0                               # the delayed receipts arrive after the end
    assert suez.factor("1957-06", "tea", eu)[0] == 1.0                              # and the shock is over
    assert suez.factor("1956-12", "rice", eu)[0] == 1.0 and suez.factor("1956-12", "tea", 0.0)[0] == 1.0


SHARES = {"modern_mfg": 0.10, "plantations": 0.80, "cashew": 0.85, "coconut_coir": 0.60}
EXPORTS = {"modern_mfg": 30.0, "plantations": 80.0, "cashew": 40.0, "coconut_coir": 40.0}          # Rs lakh a month
ROW = 12 * 190.0                                                                                      # the previous year's rest-of-world exports, Rs lakh


def test_c1_takeup_ramp_and_nothing_before_july_1956():
    from kerala_sim.world.kits import export_credit as xc
    assert xc.takeup("1956-06") == 0.0 and xc.takeup("1956-07") == 0.30 and xc.takeup("1957-06") == 0.30
    assert 0.30 < xc.takeup("1958-07") < 0.60 and abs(xc.takeup("1959-07") - 0.60) < 1e-9 and xc.takeup("1962-01") == 0.60
    r = xc.compute("1956-06", 0.08, 0.03, SHARES, EXPORTS, ROW)
    assert not r["active"] and r["by_sector"] == {} and r["outstanding_lakh"] == 0.0


def test_c1_cut_rises_with_export_share_and_the_ceiling_binds():
    from kerala_sim.world.kits import export_credit as xc
    r = xc.compute("1956-08", 0.08, 0.03, SHARES, EXPORTS, ROW)
    assert r["by_sector"]["plantations"] > r["by_sector"]["modern_mfg"] > 0               # take-up and the exported share both rise with the export share
    assert abs(r["ceiling_lakh"] - 0.084 * ROW * 0.5) < 1e-9                              # 8.4% of last year's rest-of-world exports, at half in the first twelve months
    assert r["scale"] < 1.0 and abs(r["outstanding_lakh"] - r["ceiling_lakh"]) < 1e-6      # demand exceeds the ceiling: it binds
    assert abs(xc.compute("1957-07", 0.08, 0.03, SHARES, EXPORTS, ROW)["ceiling_lakh"] - 0.084 * ROW) < 1e-9      # in full from month 12
    small = xc.compute("1956-08", 0.08, 0.03, SHARES, {k: v / 100 for k, v in EXPORTS.items()}, ROW)
    assert small["scale"] == 1.0 and small["outstanding_lakh"] < small["ceiling_lakh"]
    assert small["by_sector"]["plantations"] > r["by_sector"]["plantations"]               # a binding ceiling thins every firm's financed share
    assert xc.compute("1956-08", 0.03, 0.03, SHARES, EXPORTS, ROW)["by_sector"]["plantations"] == 0.0     # no gap, no subsidy


def test_c1_hurdle_credit_falls_after_july_and_not_before():
    from kerala_sim.world.engines.firms_agent import FirmsAgent
    from kerala_sim.world.kits import export_credit as xc
    f = FirmsAgent()
    risks = {"power": 0.0, "credit": 0.08, "policy": 0.0, "riot": 0.0}
    f._xc = xc.compute("1956-06", 0.08, 0.03, SHARES, EXPORTS, ROW)
    assert f._credit_for("plantations", "1956-06", risks, 0.8)["credit"] == 0.08
    f._xc = xc.compute("1956-08", 0.08, 0.03, SHARES, EXPORTS, ROW)
    assert f._credit_for("plantations", "1956-08", risks, 0.8)["credit"] < 0.08
    assert f.hurdle(f._credit_for("plantations", "1956-08", risks, 0.8)) < f.hurdle(risks)    # a lower hurdle means more investment: exports respond upward


def test_c3_suez_delay_lost_then_caught_up():
    from kerala_sim.world.kits import suez
    eu = 0.4
    lag = eu * suez.cfg()["delay_months"]
    assert abs(suez.factor("1956-11", "pepper", eu)[1]["receipts_delayed"] - lag) < 1e-4
    assert abs(suez.factor("1957-05", "pepper", eu)[1]["receipts_caught_up"] - lag) < 1e-4
