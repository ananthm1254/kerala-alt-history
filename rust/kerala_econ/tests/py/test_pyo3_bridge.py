"""The Python <-> Rust contract and the tick latency (release build)."""
import time
from pathlib import Path

import kerala_econ

CONFIG = str(Path(__file__).resolve().parents[2] / "config")


def month_input(cat):
    return {
        "public_wage_bill": 250.0,
        "gov_purchases_by_good": [("services_retail", 200.0)],
        "cell_remittances": [60.0 * s for s in cat["remittance_shares"]],
    }


def test_pyo3_contract_and_speed():
    eng = kerala_econ.Engine.from_config_dir(CONFIG, overlay_toml=None, seed=1962)
    cat = eng.catalogue()
    inp = month_input(cat)
    t0 = time.perf_counter()
    outs = [eng.tick_month(inp) for _ in range(60)]
    per_tick = (time.perf_counter() - t0) / 60
    for out in outs:
        for key in ("cell_consumption", "cell_saving", "cell_sol", "cell_dsol", "cell_p_eff", "cell_deprived"):
            assert len(out[key]) == 450, key
        for key in ("sector_output_real", "sector_output_nom", "sector_price", "sector_util"):
            assert len(out[key]) == 13, key
        assert len(out["good_prices"]) == len(cat["goods"])
        assert len(out["recipe_output"]) == len(cat["recipes"])
        assert out["ledger_max_row_err"] <= 1e-9
    assert (outs[0]["year"], outs[0]["month"], outs[-1]["year"], outs[-1]["month"]) == (1962, 1, 1966, 12)
    assert per_tick < 1e-3, f"{per_tick * 1e3:.3f} ms a tick"


def test_snapshot_round_trip():
    eng = kerala_econ.Engine.from_config_dir(CONFIG)
    inp = month_input(eng.catalogue())
    eng.tick_month(inp)
    blob = eng.snapshot_bytes()
    first = eng.tick_month(inp)
    eng.restore_bytes(blob)
    assert eng.tick_month(inp) == first


def test_pyo3_phase4_contract_and_performance():
    def build():
        return kerala_econ.Engine.from_config_dir(CONFIG, seed=1962)

    eng = build()
    cat = eng.catalogue()
    inp = month_input(cat)
    assert len(cat["regions"]) == 7 and len(cat["banks"]) == 4 and len(cat["companies"]) == 5
    for _ in range(60):
        eng.tick_month(inp)
    blob = eng.snapshot_bytes()
    t0 = time.perf_counter()
    outs = [eng.tick_month(inp) for _ in range(120)]
    per_tick = (time.perf_counter() - t0) / 120
    last = outs[-1]
    assert [c["id"] for c in last["companies"]] == cat["companies"]
    assert [b["id"] for b in last["banks"]] == cat["banks"]
    assert len(last["region_exports"]) == 7 and len(last["portfolio"]) == 5
    assert set(last["halt_flags"]) == {"fx_cover_crisis", "bank_stress", "fiscal_monetisation"}
    assert all(o["ledger_max_row_err"] <= 1e-9 for o in outs)
    other = build()
    other.restore_bytes(blob)
    assert [other.tick_month(inp) for _ in range(120)] == outs
    assert other.snapshot_bytes() == eng.snapshot_bytes()
    assert per_tick < 2.5e-3, f"{per_tick * 1e3:.3f} ms a tick"
    print(f"{per_tick * 1e3:.3f} ms a tick")
