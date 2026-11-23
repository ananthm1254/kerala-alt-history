status: open
runner: agy (Gemini Flash), branch agy/T-0149 from exp/core-v3
created: 2026-11-24 by Claude (Neon growth review G, item G1)

# T-0149: Core v3 open demand-led sectors: spare capacity sold abroad and replacing imports (`cap.open_dl.on`, V3-276)

Why: in the demand-led sectors (6 other traditional, 7 modern manufacturing, 8-10, 12 it/business) output follows demand and capacity
only sets utilisation. Building capital (Plan, FDI, term credit) lowers utilisation, which lowers the destination share and investment:
capital does not raise output. Neon review G (condensed in `collab/core-v3/GROWTH-REVIEW-G.md`, row G1) asks for two channels by which
spare capacity becomes output: exports, and import substitution. The user wants decisions to show in growth; this Kerala can grow like
Malaysia under good policy.

## Rules
- Python: `C:/Users/anant/OneDrive/Documents/Claude/kerala-alt-history/.venv/Scripts/python.exe`, from `sim/` with `PYTHONPATH=.`.
  Build: `from kerala_sim.core_v3.tick import build; from kerala_sim.core_v3.levers import Levers; lv = Levers.load();
  t = lv.t[name]; t["changes"] = []; t["value"] = v; sim = build(seed=1962, levers=lv); r = sim.step()`.
- Switch `cap.open_dl.on`: at 0 **bit-identical** to today (60 months of gdp, cpi, cover with `==`). Default 1 once tested.
  Neutral at the cutover by construction (spare capacity measured against the cutover utilisation is 0 in December 1961).
- Every number is a lever in `sim/policy/params/core_v3.yaml` (value, unit, tier, note citing V3-276). Files are CRLF or mixed:
  edit with a Python **byte** replace that keeps `\r\n`; no `sed -i`, no text-mode rewrite; check `git diff --stat` after each edit.
  Add V3-276 at the end of `collab/core-v3/ASSUMPTIONS.md`.
- Test file `sim/tests/test_core_v3_open_dl.py` (mark `pytestmark = pytest.mark.xdist_group("open_dl")`). Run only your test file and
  `tests/test_core_v3_cap_v2.py tests/test_core_v3_growth_levers.py` (`-n 4 --dist loadgroup`); **not** the full suite. Cap all output
  (`| tail -20`). Commit on `agy/T-0149`; never switch branch, push or merge.

## Scope (files you may change)
`sim/kerala_sim/core_v3/market_trade.py` (the trade `step`, lines ~238-320: exports block and the import block), the yaml,
ASSUMPTIONS.md, your test, `collab/reports/T-0149.md`. Read-only: `capital_core.py` (capacity), `production.py` (prices).

## Build (only when `cal.get("cap_on")` and `cap.open_dl.on` > 0)
Let `dl = [6, 7, 8, 9, 10, 12]` (tradable ones get chi > 0). Capacity `cap_s = s.sec.cap[s]` (monthly real), output `q_s`.
Cutover utilisation `ubar_s = cal["q0"][s] / cap0_s` (store `cap0` in calibrate if not stored; take it from `s.sec.cap` at calibrate).
1. **Spare capacity:** `spare_s = max(0, cap_s - q_s / ubar_s)` (real, a month). 0 at the cutover.
2. **Export supply (vent for surplus):**
   `dX_s = chi_s x spare_s x rho_s^eps x (N/N0)^psi x f_port x infra_xport`, real, added to `X_nom[s]` at price `p[s]`.
   - `chi_s` = `cap.exp_share` (13-vector, monthly share of spare capacity sold abroad): 6: 0.15, 7: 0.30, 12: 0.35, others 0.
     With `fdi.ftz` > 0 add `cap.exp_ftz_add` 0.15 to sector 7.
   - `rho_s` = border over home price, relative to the cutover: `(E x import_world) / p_s` divided by its December 1961 value
     (store it in calibrate). `eps` = `cap.exp_comp_elast` 1.5.
   - `N/N0` = `sim.works.N / L("growth.N0")` (the exporter mass already used for xs), `psi` = `cap.exp_mass_elast` 0.5.
   - `f_port` = `m["infra"]["f_port"]` if present else 1; `infra_xport` = `m.get("infra_xport", 1.0)`.
   - Export the subtracted volume as `m["X_dl"]` (13-vector nominal) for the report. The added exports must enter the sector's demand
     the same way the existing `X_nom` does (check how `X_s` feeds `Nom`/demand below; do not count twice).
3. **Import substitution:** for import groups produced at home by a dl sector (map: `intermediates` and `machinery` -> sector 7;
   consumer manufactures (the group(s) whose `CONS_GOODS_OF_GROUP` good is supplied by sector 6/7; list them in the report) -> 6 or 7),
   `r_s = cap_s / (q_s / ubar_s)` (1 at the cutover) and `phi_g = clip(r_s ** -sigma_sub, cap.msub_floor 0.45, 1.25)`.
   Multiply `Mdem[g]` by `phi_g` **before** licences; add the substituted nominal `(1 - phi_g) x Mdem_before[g]` to domestic demand of
   sector s (`Nom[s]`, after `Nom` is formed). `sigma_sub` = `cap.msub_sigma` 1.0 (13-vector or scalar; your choice, say which).
   With phi > 1 (capacity short) imports rise and home demand falls by the same amount.
4. Publish `m["open_dl"] = {"spare": spare, "dX": dX_nom, "phi": phi_by_group, "msub": substituted_nominal}`.
5. **Tests:**
   - off path bit-identical for 60 months (gdp, cpi, cover with `==`), with `cap.open_dl.on` 0 against `git stash`-free reference: build
     the reference by running with the switch off before your edit and pasting the numbers (as in `test_core_v3_labour_pool.py`).
   - January 1962 output within 0.2% of the switch off.
   - 1962-71 (120 months): `plan.target_gdp` 0.05 raises 1971 real output (sum of `m["q"]`) more with the switch on than off (the gain at
     least 1.3x the off gain); `fdi.ftz` 1 with `fdi.hol.months` 60 raises sector-7 exports by 1971 against no zone.
   - Baseline 1963-71 growth (scratch script `growth_check.py` logic: real output `sum(m["q"])` by year, (Q71/Q63)^(1/8) - 1) stays in
     2.0-3.5% a year; report it.
6. Report `collab/reports/T-0149.md`: baseline, 5% Plan, export zone and the East-Asia package (`plan.target_gdp` 0.05, `aid.scale` 2,
   `fdi.ftz` 1, `fdi.hol.months` 60, `credit.dfi.lakh_pa` 500, `crop.pl.rubber.replant_ha` 8000, `hyv.supply` 2, `diffusion.extension` 1)
   with the switch off and on: growth 1963-71, 1971 output vs baseline, exports/output 1971, CPI 71/62, cover 1971; a code map. Set
   status: done. Stop and report if a run takes over 10 minutes or tests fail after two fix attempts.
