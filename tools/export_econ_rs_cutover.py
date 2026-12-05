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
    # Milestone 9.5 (D-177 fix): v3's households' note share of their money, onto the catalogue's portfolio shares.
    hh_cash = pos("hh", "currency") / max(pos("hh", "currency") + pos("hh", "deposits"), 1e-9)
    base0 = [float(x) for x in _toml("kerala_full/banks.toml")["portfolio"]["share0"]]
    cash0 = hh_cash * (1.0 - base0[4])
    share0 = [cash0, 1.0 - cash0 - base0[2] - base0[3] - base0[4], base0[2], base0[3], base0[4]]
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
        "# Milestone 9.5 (D-177 fix): the firm loans open on the companies as working-capital loans by operating cost; the boot searches",
        "# its import corrections without them and rebuilds the opening with them, and the companies' lenders' history opens at their",
        "# operating cash (no month-1 DSCR lock-up). The RBK's reserve target opens at the banks' opening reserves (sterilisation takes",
        "# only new excess reserves).",
        "loans_by_deposits = false",
        "loans_by_cost = true",
        "res_target_at_open = true",
        f"# v3's holdings of public debt at the cutover (gov_debt_dom), for reference: banks {pos('bank', 'gov_debt_dom'):.6g}, "
        f"RBK {pos('rbk', 'gov_debt_dom'):.6g}.",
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
        "# Milestone 9.5 (D-177 fix): the households' opening note share is v3's (currency over currency and deposits, "
        f"{hh_cash:.4f}); small savings, chitty funds and gold keep the catalogue's shares and bank deposits take the rest.",
        "[portfolio]",
        f"share0 = [{', '.join(f'{x:.6g}' for x in share0)}]",
        "",
    ]
    # Milestone 7 (D-111): the poverty headcount of v3's first year from the cutover (mode 0), the target of pov_zeta. Run last:
    # stepping moves v3's state, which every figure above is read from.
    rows = [sim.step() for _ in range(24)]
    pov = float(np.mean([float(r["poverty"]) for r in rows]))
    mtot = float(np.mean([float(np.sum(r["M"])) for r in rows[:12]]))
    out = [line.replace("@POV@", f"{pov:.6g}").replace("@MTOT@", f"{mtot:.6g}") for line in out]
    own_lines, own_note = _ownership(sim, va)
    # Milestone 9.5: ownership is opt-in (--ownership). On, the opening repatriation (about 145 lakh a month) replaces the households'
    # purchases abroad (ext.other_imports_lakh_pa), and month-1 GDP (-5.2% of v3), imports and exports fall outside the cutover
    # tests' bands (phase9_5_REPORT.md); off until the netting is re-mapped.
    OWNERSHIP = "--ownership" in sys.argv
    if OWNERSHIP:
        # Milestone 9.5 (D-179 fix): the pools given outside owners, for the boot's search on the domestic opening.
        owned = [ln.split('"')[1] for ln in own_lines if ln.startswith("id = ")]
        k = next(i for i, ln in enumerate(out) if ln.startswith("res_target_at_open"))
        out = out[:k + 1] + [f"owned_companies = [{', '.join(repr(x).replace(chr(39), chr(34)) for x in owned)}]",
                             "other_imports_netted_lakh_pa = 0"] + out[k + 1:]
    if not OWNERSHIP:
        # Milestone 9D (D-179): off by default until 9.5 (on since: the boot nets the opening repatriation, D-179 fix). Switched on, the pools' foreign shares send about 140 lakh a month of profit abroad that
        # the boot does not take out of the households' calibrated surplus income: month-0 GDP falls 9.6% (phase9D_REPORT.md). The
        # shares are written as comments until the calibrator re-solves the opening income on them.
        own_lines = own_lines[:3] + ["# OFF: the exporter was run without --ownership."] + ["# " + ln for ln in own_lines[3:]]
    path = FULL / "cutover_1961.toml"
    path.write_text("\n".join(out + own_lines), encoding="utf-8", newline="\n")
    tomllib.loads(path.read_text(encoding="utf-8"))
    sa = _standalone()
    if sa is not None:
        rep, rice = sa
        # Milestone 9D (D-178): the engine's opening India rice leg (units a month), the base Core v3's Food Zone quota multiplies
        # (econ_rs_bridge.composites: base x pop_idx x v3's india qmult); the opening year's peak month.
        lev = [f'"trade.india_rice_units0" = {{ default = {rice:.6g}, changes = [] }}  # the opening India rice leg in its peak month, units (D-178)']
        if OWNERSHIP:
            # The 1961 BoP already holds the profit the foreign owners took out (v3's ownership core is neutral at the cutover), so
            # the Rust engine's opening repatriation comes out of the other payments abroad.
            new_other = max(0.0, 12.0 * (other_imports - rep))
            # Milestone 9.5 (D-179 fix): the boot searches its import corrections with these payments gross (and the pools domestic).
            out = [ln if not ln.startswith("other_imports_netted_lakh_pa") else
                   f"other_imports_netted_lakh_pa = {12.0 * other_imports - new_other:.6g}" for ln in out]
            out = [ln if not ln.startswith('"ext.other_imports_lakh_pa"') else
                   f'"ext.other_imports_lakh_pa" = {{ default = {new_other:.6g}, changes = [] }}  # v3 {12.0 * other_imports:.6g} less the '
                   f'opening repatriation {12.0 * rep:.6g} (D-179)' for ln in out]
            own_note += f"; opening repatriation {rep:.2f} lakh/mo netted from other imports {other_imports:.2f}"
        k = next(i for i, ln in enumerate(out) if ln.startswith('"ext.other_imports_lakh_pa"'))
        out = out[:k + 1] + lev + out[k + 1:]
        path.write_text("\n".join(out + own_lines), encoding="utf-8", newline="\n")
        tomllib.loads(path.read_text(encoding="utf-8"))
        own_note += f"; India rice leg {rice:.2f} units a month"
    print(own_note)
    print(f"wrote {path}: persons {persons.sum():.0f}, income {income.sum():.1f}, money {money.sum():.1f}, reserves {reserves:.1f}, "
          f"VA {va.sum():.1f}, exports {float(np.asarray(st.sec.export).sum()):.1f}")


def _ownership(sim, va) -> tuple[list[str], str]:
    """Milestone 9D (D-179): v3's sourced 1961 ownership (own.foreign_share.<sector>: the European owners; own.india_share.<sector>: Indian
    owners from outside Kerala; V3-239, the 1947 register carried to 1961) on the engine's sector pools. A pool's share is the mean of its
    recipes' v3 sectors weighted by v3's value added (ASSUMPTION: a sector's share holds in every pool that runs its recipes)."""
    goods = {g["id"]: g.get("legacy_13_sector", 0) for g in _toml("kerala_full/goods.toml")["good"]}
    out_good = {r["id"]: r["output_good"] for r in _toml("kerala_full/recipes.toml")["recipe"]}
    sh = {o: np.array([float(sim.L(f"own.{o}_share.{s}", sim.cut)) if f"own.{o}_share.{s}" in sim.levers.t else 0.0
                       for s in state.SECTORS]) for o in ("foreign", "india")}
    lines = ["", "# Milestone 9D (D-179): v3's 1961 foreign (European: foreign_fdi) and Indian (indian_ext) ownership on the sector pools,",
             "# value-added weighted over each pool's recipes' sectors (tools/export_econ_rs_cutover.py _ownership)."]
    note = []
    for c in _toml("kerala_full/companies.toml")["company"]:
        if c.get("kind") != "sme_pool":
            continue
        secs = sorted({goods[out_good[r]] for r in c.get("can_expand_recipes", []) if r in out_good and out_good[r] in goods})
        w = np.array([max(float(va[s]), 0.0) for s in secs])
        if not secs or w.sum() <= 0.0:
            continue
        fo, ind = (float(np.dot(w, sh[o][secs]) / w.sum()) for o in ("foreign", "india"))
        if fo + ind <= 0.0:
            continue
        lines += ["[[company]]", f'id = "{c["id"]}"',
                  f"ownership = {{ state = 0.0, dom_priv = {1.0 - fo - ind:.6g}, indian_ext = {ind:.6g}, foreign_fdi = {fo:.6g} }}"]
        note.append(f"{c['id']} foreign {fo:.4f} india {ind:.4f}")
    return lines, "ownership: " + ", ".join(note)


def _standalone() -> tuple[float, float] | None:
    """The engine's first standalone year on the cutover just written (normal rain, the opening inputs): profit sent abroad (Rs lakh a
    month, mean of the first three months) and India's rice leg in its peak month (paddy_rice import units x India's share of the rice
    import volume). None without the
    module (KERALA_ECON_PYMODULE overrides the module's folder)."""
    import os
    pm = Path(os.environ.get("KERALA_ECON_PYMODULE", ROOT / "rust" / "kerala_econ" / "target" / "pymodule"))
    if pm.is_dir():
        sys.path.insert(0, str(pm))
    try:
        import kerala_econ
    except ImportError:
        print("kerala_econ not importable: no repatriation netting, no India rice base")
        return None
    eng = kerala_econ.Engine.from_config_dir(str(FULL), None, 1962)
    cat, inp = eng.catalogue(), eng.opening_input()
    gi, ri = cat["goods"].index("paddy_rice"), cat["regions"].index("india")
    reps, rice = [], []
    for _ in range(12):
        o = eng.tick_month(inp)
        reps.append(sum(float(c["repatriated"]) for c in o["companies"]))
        leg = [a - b for a, b in zip(o["region_imports_real"], o["region_imports_real_nonrice"])]
        rice.append(float(o["good_imports"][gi]) * max(leg[ri], 0.0) / max(sum(leg), 1e-12))
    # The leg is seasonal (the lean months' imports are well above the mean): v3's quota ceiling (1.35 x the normal inflow) is read
    # against the opening year's peak month, so it does not bind in a normal year (ASSUMPTION, D-178).
    return float(np.mean(reps[:3])), float(np.max(rice))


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
