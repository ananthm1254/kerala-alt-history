"""Export Core v3's 1961-12 state for kerala_econ. Read-only on v3. Two targets:

  --target full (default, v2, Milestone 6): rust/kerala_econ/config/kerala_full/cutover_1961.toml at Core v3's own LEVELS, merged by
  the catalogue loader after overlay.toml (`[engine] cutover`). It holds the 450 cells (persons, disposable income, money), the opening
  ledger totals (firm deposits and loans, government deposits, external reserves, bank capital), the outside flows (public payroll,
  remittances) and the calibrator's targets: exports and value added by the 13 sectors, GDP, income and imports. The boot calibrator
  (econ-engine calibrate.rs) solves capacities to it in two passes (supply to demand at base prices; exports to v3's by sector).
  v3's divisions are travancore, cochin, malabar, canara, islands; the engine's are Travancore, Cochin, South Malabar, North Malabar,
  South Canara: malabar is split by the engine's 1961 census shares, canara maps to South Canara, islands is empty in 1961.
  Taluk link hours and electrification come from the same sources already (tools/gen_taluks.py: urban_taluk.csv, railways.csv).

  --target starter (v1): rust/kerala_econ/config/cutover_1961.toml for the starter fixtures, described below.

v1 notes.

What maps is the DISTRIBUTION: people, income and money across the 450 cells (the same division x settlement x community x class
grid), and the opening firm deposits, government deposits and external reserves. The LEVEL does not map: the Rust engine's goods
and capacities are placeholder fixtures on another scale, so persons are scaled to the fixtures' population and every rupee figure
by one factor that keeps total household income at the fixtures' level. Sector capacities, loans, public debt and the rest of v3's
ledger have no counterpart in the fixtures and are NOT exported. Run with the sim's Python:  python tools/export_econ_rs_cutover.py
"""
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))
from kerala_sim.core_v3 import state, tick  # noqa: E402

CONFIG = ROOT / "rust" / "kerala_econ" / "config"


def _toml(name: str) -> dict:
    return tomllib.loads((CONFIG / name).read_text(encoding="utf-8"))


def fixture_income() -> tuple[float, float]:
    """(persons, monthly disposable income) of the synthetic cells, as the compiler builds them."""
    cells, rates = _toml("cells.toml")["cells"], _toml("sol_consumption.toml")["buffer_stock"]["by_class"]["pit_rate"]
    cls = np.array(cells["cls_share"])
    stl = np.array(cells["set_share"])
    total = 0.0
    for source in range(3):
        w = np.outer(stl * np.array(cells["income_set_weight"]), cls * np.array(cells["income_class_weight"][source]))
        total += cells["opening_income"][source] * float((w / w.sum() * (1.0 - np.array(rates))).sum())
    return float(cells["persons"]), total


FULL = CONFIG / "kerala_full"


def _array(values) -> str:
    rows = [", ".join(f"{v:.10g}" for v in values[i:i + 6]) for i in range(0, len(values), 6)]
    return "[\n  " + ",\n  ".join(rows) + ",\n]"


def _to_engine_divisions(a: np.ndarray, malabar_south: float) -> np.ndarray:
    """(5, 3, 5, 6) in v3's divisions -> the engine's five divisions, raveled to 450 in its cell order (d, s, m, k)."""
    out = np.zeros_like(a)
    out[0], out[1] = a[0], a[1]
    out[2], out[3] = a[2] * malabar_south, a[2] * (1.0 - malabar_south)
    out[4] = a[3] + a[4]
    return out.ravel()


def main_full() -> None:
    sim = tick.build()
    st, cal = sim.state, sim.state.cal
    fin = cal["fin"]
    div = _toml("kerala_full/cells.toml")["cells"]["div_share"]
    south = div[2] / (div[2] + div[3])
    c = st.cells
    persons = _to_engine_divisions(np.asarray(c.persons, float), south)
    income = _to_engine_divisions(np.asarray(c.income, float), south)
    money = _to_engine_divisions(np.asarray(c.deposits, float), south)
    # An empty cell (none in 1961 after the split) keeps one person and no income.
    persons = np.maximum(persons, 1.0)
    pos = lambda i, j: float(st.ledger_pos[state.INSTITUTIONS.index(i), state.INSTRUMENTS.index(j)])
    # Milestone 7.5 (D-117): v3's cover is the economy's FX (-row reserves = RBK plus the banks), so the opening keeps that
    # basis. The RBK's own (rbk_fx_reserves) would open the engine at 2.4 months of cover, inside its halt band.
    reserves = pos("rbk", "reserves") + pos("bank", "reserves")
    firm_loans = -pos("firm", "loans")
    src0 = np.asarray(cal["src0"], float)
    va = np.asarray(st.sec.output, float)
    # Milestone 7 (D-106): imports by the engine's five FX groups from v3's nine import goods.
    m0 = dict(zip(state.IMPORT_GROUPS, np.asarray(cal["M0"], float)))
    groups = [m0["sugar"] + m0["other_food"], m0["kerosene_fuel"] + m0["fuel_inputs"], m0["intermediates"] + m0["raw_cashew"],
              m0["machinery"], m0["cloth"] + m0["other_consumer"]]
    imports_total = float(np.asarray(cal["M0"], float).sum() + cal["M_other_firm0"])
    flows0 = st.marks["flows_1961"][sim.cut]
    other_imports = sum(v for k, v in flows0.items() if k.startswith(("import|hh|", "services:foreign|")))
    out = [
        "# GENERATED by tools/export_econ_rs_cutover.py (--target full) from Core v3 at 1961-12: real levels, Rs lakh a month.",
        "# Merged after overlay.toml by the catalogue loader ([engine] cutover). Do not edit; re-run the exporter.",
        "[cells]",
        f"table_persons = {_array(persons)}",
        f"table_income = {_array(income)}",
        f"table_wealth = {_array(money)}",
        "keep_table_distribution = true",
        "# wage and surplus are starting guesses (re-solved at boot); public payroll and remittances are v3's.",
        f"opening_income = [{src0[0]:.6g}, {src0[2]:.6g}, {src0[1]:.6g}, {src0[3]:.6g}]",
        "",
        "[opening]",
        "totals_fixed = true",
        f"firm_deposits = {pos('firm', 'deposits') + pos('firm', 'currency'):.10g}",
        f"gov_deposits = {pos('gov', 'deposits'):.10g}",
        f"fx_reserves = {reserves:.10g}",
        f"# RBK only: {pos('rbk', 'reserves'):.10g}; the banks: {pos('bank', 'reserves'):.10g}",
        f"bank_equity = {float(st.sc['bank_capital']):.10g}",
        f"firm_loans = {firm_loans:.10g}",
        "# Milestone 9A: v3's external public debt (Gov's gov_debt_ext), carried as the engine's ExtDebt (Row's claim on Gov).",
        f"gov_ext_debt = {-pos('gov', 'gov_debt_ext'):.10g}",
        "",
        "# Milestone 9A.5: v3's baseline external finance at the cutover (finance.py cal['fin']): the aid loan (loan|row|gov,",
        "# Rs lakh a month, x12), the interest rate on external debt and its redemption rate (a month; amortisation years =",
        "# 1 / (12 x rate)). Lever defaults, so every kerala_full run carries them; a year run moves them by date.",
        "[levers]",
        f'"ext_aid.loan_lakh_pa" = {{ default = {12.0 * fin["aid0"]:.6g}, changes = [] }}',
        f'"ext_debt.interest_rate" = {{ default = {fin["r_ext"]:.6g}, changes = [] }}',
        f'"ext_debt.amort_years" = {{ default = {1.0 / (12.0 * fin["red_ext"]):.6g}, changes = [] }}',
        "# Milestone 9A.5B (D-163): v3's households' direct imports and foreign services at the cutover (import|hh|row and",
        "# services:foreign|gov|row, Rs lakh a month, x12): payments abroad the engine's goods market has no counterpart for.",
        f'"ext.other_imports_lakh_pa" = {{ default = {12.0 * other_imports:.6g}, changes = [] }}',
        "",
        "[cutover]",
        'source = "core_v3 1961-12"',
        f"export_by_sector = [{', '.join(f'{x:.6g}' for x in np.asarray(st.sec.export, float))}]",
        f"va_by_sector = [{', '.join(f'{x:.6g}' for x in va)}]",
        "# Milestone 9A.5: v3's autonomous demand by sector (market_trade cal['Z']: output above its modelled demand, held as a",
        "# constant: plantations, coconut, cashew and public administration). The Rust engine has no counterpart for it in the",
        "# traded sectors, so the sector parity compares those net of it (phase9A_5_REPORT.md).",
        f"va_autonomous_by_sector = [{', '.join(f'{x:.6g}' for x in np.asarray(cal['Z'], float))}]",
        "# Milestone 9A: v3's employment by sector at the cutover (persons), for the sector calibration's report.",
        f"emp_by_sector = [{', '.join(f'{x:.6g}' for x in np.asarray(st.sec.employment, float))}]",
        f"gdp = {float(np.asarray(cal['gdp0']).ravel()[0]):.6g}",
        f"income = {float(c.income.sum()):.6g}",
        f"imports = {float(np.asarray(cal['M0'], float).sum()):.6g}",
        "# Milestone 7: v3's imports by group (food_essential, energy_fuel, intermediate, capital_machinery, consumer) and in all",
        "# (the nine goods and firms' other imports); the calibrator holds them at the engine's own month 4-6 (import_months).",
        f"imports_by_group = [{', '.join(f'{x:.6g}' for x in groups)}]",
        "# Milestone 7.5 (D-117): the total is v3's mean import bill over 1962, the basis the shadow parity compares (its",
        "# cutover month's bill is imports_cutover).",
        "imports_total = @MTOT@",
        f"imports_cutover = {imports_total:.6g}",
        "import_months = 12",
        "import_window = 12",
        "import_passes = 8",
        "# v3's mean poverty headcount over 1962-63 (Milestone 7.5: two years, the shadow parity's window; its months swing",
        "# 0.38-0.63); the boot solves pov_zeta to it over the same months.",
        "poverty_target = @POV@",
        "poverty_months = 24",
        f"public_wage_bill = {src0[1]:.6g}",
        f"remittances = {src0[3]:.6g}",
        "",
    ]
    # Milestone 7 (D-111): the poverty headcount of v3's first year from the cutover (mode 0), the target of pov_zeta. Run last:
    # stepping moves v3's state, which every figure above is read from.
    rows = [sim.step() for _ in range(24)]
    pov = float(np.mean([float(r["poverty"]) for r in rows]))
    mtot = float(np.mean([float(np.sum(r["M"])) for r in rows[:12]]))
    out = [line.replace("@POV@", f"{pov:.6g}").replace("@MTOT@", f"{mtot:.6g}") for line in out]
    path = FULL / "cutover_1961.toml"
    path.write_text("\n".join(out), encoding="utf-8", newline="\n")
    tomllib.loads(path.read_text(encoding="utf-8"))
    print(f"wrote {path}: persons {persons.sum():.0f}, income {income.sum():.1f}, money {money.sum():.1f}, reserves {reserves:.1f}, "
          f"VA {va.sum():.1f}, exports {float(np.asarray(st.sec.export).sum()):.1f}")


def main() -> None:
    if "--target" in sys.argv and sys.argv[sys.argv.index("--target") + 1] == "starter":
        main_starter()
    else:
        main_full()


def main_starter() -> None:
    sim = tick.build()
    st = sim.state if hasattr(sim, "state") else sim.st
    persons, income, money = (np.asarray(getattr(st.cells, n), float).ravel() for n in ("persons", "income", "deposits"))
    assert persons.size == 450
    fx_persons, fx_income = fixture_income()
    k = income.sum() / fx_income
    people = np.maximum(persons * fx_persons / persons.sum(), 1.0)                 # an empty v3 cell keeps one person
    pos = lambda i, j: float(st.ledger_pos[state.INSTITUTIONS.index(i), state.INSTRUMENTS.index(j)])
    external = -pos("row", "reserves")

    def array(values) -> str:
        rows = [", ".join(f"{v:.10g}" for v in values[i:i + 6]) for i in range(0, len(values), 6)]
        return "[\n  " + ",\n  ".join(rows) + ",\n]"

    out = [
        "# GENERATED by tools/export_econ_rs_cutover.py from Core v3 1961-12. Use as an overlay. Distribution from v3; LEVELS are the",
        f"# fixtures' (persons x {fx_persons / persons.sum():.6f}; money / {k:.6f}). Capacities, loans and public debt are not exported.",
        "[cells]",
        f"table_persons = {array(people)}",
        f"table_income = {array(income / k)}",
        f"table_wealth = {array(money / k)}",
        "",
        "[opening]",
        f"firm_deposits = {(pos('firm', 'deposits') + pos('firm', 'currency')) / k:.10g}",
        f"gov_deposits = {pos('gov', 'deposits') / k:.10g}",
        f"fx_reserves = {external / k:.10g}",
        "",
    ]
    (CONFIG / "cutover_1961.toml").write_text("\n".join(out), encoding="utf-8", newline="\n")
    print(f"wrote {CONFIG / 'cutover_1961.toml'}: scale {k:.4f}, persons {persons.sum():.0f}, income {income.sum():.1f}")


if __name__ == "__main__":
    main()
