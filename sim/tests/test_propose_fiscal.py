"""B7: `world propose` shows the budget, the Annual Plan, the financing mix (from the kickoff's fiscal.json) and the links in force."""
from __future__ import annotations

import json

from kerala_sim.world import propose as P


def test_section_fiscal_bands(tmp_path):
    recs = [{"seed": s, "budget": {"revenue_lakh": 4000 + 10 * s, "tax_measures_lakh": 300, "spending_lakh": 6000, "deficit_lakh": 2000 - 10 * s,
                                   "recap": {"amount_lakh": 350}},
             "plan": {"outlay_lakh": 900 + s, "reserve_lakh": 50}, "financing": {"market_share": 0.4, "credit_share": 0.23},
             "plan_credit_draw": 124} for s in range(5)]
    (tmp_path / "fiscal.json").write_text(json.dumps(recs), encoding="utf-8")
    txt = "\n".join(P.section_fiscal(tmp_path))
    assert "| deficit | " in txt and "| of which tax measures | 300.00 | 300.00 | 300.00 |" in txt
    assert "recapitalisation" in txt and "outlay_lakh 902.00" in txt and "credit_share 0.23" in txt
    assert "No `fiscal.json`" in "\n".join(P.section_fiscal(tmp_path / "none"))


def test_section_links_lists_states():
    txt = "\n".join(P.section_links(1960))
    assert txt.startswith("Live in 1960: ") and "Off (9999" in txt
