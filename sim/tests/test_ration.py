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
