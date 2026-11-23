# Prompt G: review of the growth build (Neon, notebook "Kerala Alt History Simulation Research")

Sent 2026-11-23 to Neon, thinking High. Answer saved to `raw/neon-g.txt`.

---

You designed the growth build in your Prompt F answer (ranks 1-5, test table 6.2, red-flag bands 6.3). It is now built in Core v3
(the monthly stock-flow engine, cutover December 1961, 13 sectors). Please review what was built and the test results, and tell me
what to change. Kerala in this simulation is an independent kingdom from 1947; the user expects it can grow faster than real Kerala
under good policy (like Malaysia, about 7% a year 1966-73), and unemployment need not match the real record.

## What was built (each block has an on-switch, a bit-identical off path, and a neutral cutover)
- **B0 (V3-267) bank failures:** `bank.fail_share` now fires as a one-month pulse, and the uninsured loss leaves the cells' deposits.
- **B1 (V3-268) capital stock:** K by sector, with a WIP pipeline for private investment (lags 6-48 months), depreciation 2.5-8%, and
  capacity = A x M x K / (12 nu), with nu = [3.5, 4.0, 2.0, 2.0, 2.8, 2.8, 2.2, 3.8, 6.5, 3.2, 5.0, -, 2.0].
  - Arrivals: Plan completions (net of the infrastructure share, times Plan quality), named works and new FDI capital
    (export-zone ICOR 2.2, 80% of its output exported).
  - Private investment is split by destination share s0 exp(1.5 profit + 1.0 utilisation). It follows partial adjustment (0.15 a
    month) to a desired level scaled by K/K0, replacing the hard clip.
  - Neutral cutover: K0 = 12 nu cap0, with a constant wedge (own-account investment) back-solved to the 1961 sector growth.
  - Under the crop layer, sectors 0-2 keep its capacity, with processing capital at exponent 0.2.
- **B2 (V3-269) term credit:**
  - Desired investment above own funds (base, retained extra profit, FDI) is asked of the banks: by sector share, capped by leverage
    0.55 K, rationed by `bank.directed` weights.
  - Loans are amortised over 72 months, and working capital keeps first claim.
  - Room next month = 0.20 x the free room + amortisation + a DFI window (`credit.dfi.lakh_pa`), plus an export rediscount.
- **B3 (V3-270) Plan financing:**
  - Plan = base + 0.5 own-revenue buoyancy + 0.7 extra aid + project credit + 0.6 extra small savings.
  - `plan.target_gdp` sets the base as a share of output.
  - `plan.quality` scales the capital delivered; `plan.overrun` lengthens builds and cuts capital per rupee by sqrt(overrun).
  - `budget.auto_tax_on` switches the July tax ratchet.
- **B4 (V3-271) infrastructure:** power, roads, rail and ports enter sector capacity through M = exp(E log X). Per-head stocks are
  relative to the cutover (most sectors about 1.025 by 1966, modern manufacturing 1.043). Condition recovers with maintenance, and
  ports give an export bonus (elasticity 0.10).
- **B5 (V3-272) labour pools:**
  - Educated and general pools: u_ed 15% and u_gen 6.2% at the cutover, total 8.8%.
  - Informal absorption of excess general supply; u_gen enters the union wage rule.
- **Added at the merge (V3-274):**
  - The bug: the Project Gate's skilled-labour ratio throttled a bigger Plan for good, because the pool grew only at a fixed 3%
    enrolment.
  - The fix: training intake now rises with the shortage share (x1.0), and 5% of the shortage a month is recruited from the educated
    unemployed (scaled by u_ed/u_ed_ref).
  - The effect: a 1.5x Plan runs at gate speed 0.81 in 1963-64 and is back to 1.0 by late 1966.

## Results, 1962-71, seed 1962 (g = real output growth a year 1963-71; I/Y = investment over output; u = unemployment)

| scenario | g | 1971 Q vs base | I/Y 1962 | I/Y 1971 | Plan/Y 1971 | u 1962 | u 1971 | u_gen 71 | u_ed 71 | CPI 71/62 | cover 71 (months) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 2.25% | 0 | 6.5 | 6.3 | 1.8 | 10.1 | 10.4 | 8.3 | 15.4 | 1.75 | 1.59 |
| all new blocks off | 2.14% | -1.5% | 6.3 | 5.9 | 1.3 | 9.1 | 6.0 | - | - | 1.63 | 1.26 |
| plan.scale 1.5 | 2.45% | +1.9% | 7.3 | 7.9 | 3.2 | 10.0 | 10.1 | 8.0 | 14.9 | 1.71 | 1.69 |
| plan.target_gdp 5% | 3.18% | +8.9% | 7.0 | 12.3 | 4.3 | 10.0 | 8.7 | 6.9 | 12.9 | 2.13 | 1.31 |
| 5% Plan + aid x2 | 3.08% | +7.4% | 7.2 | 9.2 | 3.9 | 10.1 | 8.9 | 7.2 | 12.7 | 2.17 | 1.66 |
| bad Plan (x2, quality 0.6, overrun 1.5) | 2.05% | -1.0% | 7.7 | 10.0 | 3.4 | 9.9 | 10.6 | 8.4 | 15.7 | 2.00 | 1.17 |
| export zone (ftz 1, 60-month holiday) | 2.24% | -0.1% | same as base | | | | | | | | |
| DFI window 500 lakh a year | 2.25% | 0.0% | same | | | | | | | | |
| SLR 0.35 | 2.26% | 0.0% | same | | | | | | | | |
| rubber replanting 8,000 ha a year | 2.30% | +0.25% | 6.6 | 6.1 | 1.6 | | 10.4 | | | 1.75 | 1.54 |
| infrastructure maintenance x0.5 | 0.87% | -11.2% | 6.6 | 7.5 | 1.8 | 10.1 | 13.1 | 10.3 | 19.5 | 2.21 | 1.15 |
| East-Asia package (5% Plan, aid x2, zone, DFI 500, rubber 8,000, HYV x2, extension) | 4.10% | +16.4% | 7.2 | 9.4 | 3.4 | 10.1 | 7.3 | 5.8 | 11.0 | 2.18 | 1.65 |

## Diagnostics found while testing
1. **Demand-led sectors (6-10, 12):** output follows demand, and capacity only sets utilisation (prices). More capital lowers
   utilisation, which then lowers the destination share and investment. Supply-led capacity is mostly the crop layer (sectors 0-2,
   over half of capacity), which the capital stock barely moves.
2. **FDI is tiny.** The logit inflow is about 3.6 lakh a month against output of about 6,300 a month. The export zone moves the mix
   toward modern manufacturing (K 54 against 42 lakh by 1967) but not the total.
3. **Term credit rarely binds.** Retained extra profit usually covers the rise in desired investment. The credit limit is
   Lcar = equity / CAR, which sits below Lliq at the cutover, so SLR does not bind. (Indian banks had no capital-adequacy rule in the
   1960s; the binding limit then was liquidity and RBI credit policy.)
4. **The 5% Plan** is spent (the gate recovers), but CPI rises 2.13x over 1962-71 against 1.75x in the baseline, and cover falls to
   1.3 months.
5. **Half maintenance** costs 11% of 1971 output and pushes unemployment to 13%.
6. **The baseline Plan** is 1.8% of output, against a real Kerala Plan outlay of about 5-6% of NSDP. A user decision is due at the
   1962 June halt.

## What I need from you
1. A review of each block as built: any design error or mis-calibration, with the fix as a formula and the lever, ranked by its effect
   on whether decisions show in growth.
2. **The package result.** It gives 4.10% a year against your band of 4.5-6.8%. Which channels are too weak, and what is the smallest
   defensible change? Is the band itself right for a 1962 start?
3. **Demand-led sectors.**
   - Should capacity feed output through prices, exports (export share x relative cost) and import substitution, strongly enough that
     building capital raises output?
   - Or should some demand-led sectors (modern manufacturing, IT and business) become supply-constrained when they export?
   - Give the mechanism and parameters.
4. **The export zone and FDI.** How should a zone's draw be calibrated, using the Kaohsiung zone 1966, Masan 1970, Penang 1972 and
   Bayan Lepas? Give the expected FDI in lakh a year and the export share for a Kerala zone opened in 1963-65, and the lever values.
5. **Bank credit.** Should Lcar be replaced by an RBI credit-policy limit (credit-deposit ratio and selective credit control) for the
   1960s, so that SLR and directed credit bind? Give the formula.
6. **The maintenance elasticity.** Is −11% output for half maintenance over 10 years plausible? If not, which elasticity is too high?
7. **The inflation cost of a 5% Plan.** CPI 2.13x over the decade: is that plausible for deficit-financed Plan expansion in the
   1960s, and what should finance it instead (taxes, small savings, aid, borrowing)?
8. **Updated test bands (6.2-6.3)** for these results, keeping unemployment loose.

Answer in sections numbered as above. Keep formulas explicit and give lever names and defaults I can add to the YAML file.
