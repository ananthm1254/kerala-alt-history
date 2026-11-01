from kerala_sim.world.catalogue import Catalogue
from kerala_sim.world.kits import ration


def test_family_entries_and_reverse_rule():
    cat = Catalogue.load()
    r = cat.by_id["family.ration_issue_price_step.food.ration.issue_price.raise"]
    c = cat.by_id["family.ration_issue_price_step.food.ration.issue_price.cut"]
    assert r["politics"] == "tax_raised" and c["politics"] == "tax_cut"
    assert r["reverse_cooldown_months"] == 48 and r["cooldown_months"] == 18
    assert r["instrument"][0]["delta"] == 1.0 and c["instrument"][0]["delta"] == -1.0


def test_cost():
    assert ration.cost_lakh(18, 24, 30, 10000, 0.5) == 900.0
    assert ration.cost_lakh(40, 24, 30, 10000) == 0.0


def test_economic_cost_and_month_line():
    # parity Rs 600 a tonne = 22.39 a maund; no premium; 5% handling
    assert ration.economic_cost_rs_maund(600.0, 0.0) == __import__("pytest").approx(600 / 26.8 * 1.05)
    hi = ration.economic_cost_rs_maund(600.0, 0.10)
    assert hi > ration.economic_cost_rs_maund(600.0, 0.0)                      # the procured share pays the dearer domestic price
    line = ration.month_line(100000.0, 0.45, True, 17.0, 600.0, 0.0)
    assert line["quantity_t"] == 45000.0
    assert line["subsidy_lakh"] == __import__("pytest").approx((600 / 26.8 * 1.05 - 17.0) * 45000.0 * 26.8 / 1e5, rel=1e-4)
    assert ration.month_line(100000.0, 0.45, False, 17.0, 600.0, 0.0)["subsidy_lakh"] == 0.0
    assert ration.month_line(100000.0, 0.45, True, 99.0, 600.0, 0.0)["subsidy_lakh"] == 0.0     # an issue price above cost is no subsidy


def test_issue_price_starts_at_80_percent_of_the_1951_12_cost():
    from kerala_sim.world.engines.agriculture import landed_cost_lakh_per_tonne as L
    from kerala_sim.world.catalogue import Catalogue
    import yaml
    from kerala_sim import paths
    start = ration.start_issue_price(L("1951-12") * 1e5)
    d = yaml.safe_load((paths.SIM / "policy" / "params" / "tax_labour_food.yaml").read_text(encoding="utf-8"))["food.ration.issue_price"]["default"]
    assert abs(d - start) < 0.01 and abs(start / ration.economic_cost_rs_maund(L("1951-12") * 1e5, 0.03) - 0.8) < 1e-9
