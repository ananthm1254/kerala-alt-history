"""A01 agriculture.food -> money.month: a stock gap raises the open-market rice premium and the CPI."""
from _common import step, world_before

MONTH = "1951-06"
WITHOUT_AMENDMENTS = True      # 1951-06 is an amended canon month (A-CA-1): the test needs the engines' own prices


def build(tmp_path):
    w = world_before(MONTH)

    def perturb(world):
        fs = world.by_key["agriculture"].fs
        fs.stock_t *= 0.7          # rice stock -30%
        # the ledger closes the rice account (I-4); a stock cut made outside any flow would trip it, so reopen it
        world.by_key["ledger"].ledger.open_physical("rice", fs.stock_t)

    def measure(world):
        step(world, MONTH)
        return {
            "open_market_premium": world.state["agriculture"]["food"]["open_market_premium"],
            "cpi_kerala": world.state["money"]["month"]["cpi_kerala"],
        }

    return w, perturb, measure, {"open_market_premium": +1, "cpi_kerala": +1}
