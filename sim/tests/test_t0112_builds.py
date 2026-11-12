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


def test_c3_suez_delay_lost_then_caught_up():
    from kerala_sim.world.kits import suez
    eu = 0.4
    lag = eu * suez.cfg()["delay_months"]
    assert abs(suez.factor("1956-11", "pepper", eu)[1]["receipts_delayed"] - lag) < 1e-4
    assert abs(suez.factor("1957-05", "pepper", eu)[1]["receipts_caught_up"] - lag) < 1e-4
