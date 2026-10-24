"""F03 econ.budget -> legislature: the budget makes the money bills. The July session lays the appropriation and finance
bills either way; what the budget channel carries into them is the figures, so the measure is the budget-day events
that present the budget with its revenue and expenditure."""
from _common import step, world_before

MONTH = "1951-07"
BUDGET = {"label": "ME 1126", "unit": "lakh", "revenue": 2657, "expenditure": 2900, "heads": {"education": 300},
          "source": "econ engine"}


def build(tmp_path):
    w = world_before(MONTH)
    leg = w.by_key["legislature"].leg
    leg.fiscal.pop("1951", None)          # baseline: no budget document reaches the House

    def perturb(world):
        world.by_key["legislature"].leg.set_fiscal(1951, BUDGET)

    def measure(world):
        rec = step(world, MONTH)
        leg = world.by_key["legislature"].leg
        with_figures = [e for e in rec["events"] if "presents the budget" in e["text"] and "revenue Rs" in e["text"]]
        money_bills = sum(1 for b in leg.bills.values() if b.is_money())
        assert money_bills > 0
        return {"budget_events_with_figures": float(len(with_figures))}

    return w, perturb, measure, {"budget_events_with_figures": +1}
