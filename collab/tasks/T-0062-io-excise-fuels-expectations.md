status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 7 (D8 B-11; `sim/design/D11-build-phase-B.md`)
depends: T-0056 and T-0060 merged

# T-0062: Input–output links in econ_m; excise and alcohol; fuels and the oil bill; adaptive expectations

**Refreshed 2026-10-27 by the batch-2 builder** against phaseB/T-0061. Split as allowed: IO and the expectations kit are built here; excise (G-14) and fuels (G-16) are deferred for want of research (see the report). It may be split in two
(IO plus expectations; excise plus fuels) if the refresh shows it is too large for one run.

## Goal
Four D10 gaps, all inside the monthly economy:
- **G-6, inter-industry links:** a coir slump should hit transport, trade and banks. A 13-sector IO table, scaled
  back from the real Kerala IO tables, propagates sector shocks in econ_m.
- **G-14, alcohol and excise:**
  - toddy tapping (a large Ezhava livelihood), arrack, licensing, and excise as a revenue head;
  - prohibition as a policy parameter for C-1.
- **G-16, fuels:** kerosene, firewood, diesel; the oil-import bill from the drivers' oil price; fuel in the CPI basket.
- **M-2, adaptive expectations:** households, firms and unions hold expected inflation, prices and wages, each with
  one smoothing parameter. T-0057 already uses the unions' one.

## Scope (exact; all under `sim/`)
- `kerala_sim/econ/io.py` (new), `kerala_sim/econ/monthly.py` (the `io_demand` form), `params/econ_io.yaml`, `params/econ_monthly.yaml` (seven `inputs:` rows)
- `kerala_sim/world/kits/expectations.py` (new), `tests/test_io_expectations.py`, `ENGINES.md`
- Not built: `kits/excise.py`, `params/excise.yaml`, `params/energy.yaml`, `data/manual/kerala_io_scaled.csv` (no tagged source for an IO table, excise or household fuels)

## Items
1. **IO:**
   - the technical coefficients A (13 × 13) are scaled back from the earliest real Kerala IO table, with the scaling
     rule stated (**A-IO-1**);
   - a month's sector shock propagates through intermediate demand, one round per month (**A-IO-2**);
   - the I-6 identity is kept with flat inputs.
2. **Excise:**
   - toddy and arrack output, from coconut palms tapped (T-0053's coconut area);
   - licences and the excise rate as policy parameters;
   - revenue into econ's excise head, with the head reconciled so it is not counted twice;
   - toddy tappers' employment by community, for politics later.
3. **Fuels:** household fuel demand by type, with the kerosene price from the oil driver. The oil bill is posted to
   row with its T-0052 leg. Fuel enters the CPI basket.
4. **Expectations:** one module, `update(expected, actual, lam)`. Households read it for consumption smoothing (A-EM1
   finally used); firms read it for investment.
5. Tests:
   - IO propagation conserves value;
   - an excise rate change moves revenue and toddy employment with the right signs;
   - an oil shock raises the CPI and the import bill;
   - P′;
   - the 1952 diff.

## Done when
- Every part runs in 1952, with P′ and the full suite passing.
- The sources for the IO table and the excise data are in the report.

## Refresh before dispatch
- Locate the earliest Kerala IO table: research, or the D10 source.
- Check the excise head in econ's fiscal state.

## Review
Reviewed and merged 2026-10-27, partial: IO demand link and the expectations kit. Excise and fuels deferred to T-0062b after a data intake.
