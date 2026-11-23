# Growth build plan (2026-11-23): making decisions reach growth

Source design: Neon Prompt F (`gemini/raw/neon-f.txt`, in the notebook "Kerala Alt History Simulation Research"), with Neon E2
(`gemini/raw/neon-e2.txt`) and Hydrogen E1 data (`gemini/raw/hydrogen-e1.txt`). Audit: `GROWTH-AUDIT-2026-11-23.md`. Faults: G1-G7, N1-N5
in `docs/engine/faults.md`. Every block below has a switch (default 1 once tested), a bit-identical off path, a neutral December 1961
cutover, dated levers with notes and tier, a V3-n entry and its own test file (v3 rules).

## Order (by impact on making decisions matter)
| Step | Block | Switch | Fixes | Wakes |
|---|---|---|---|---|
| B0 | `bank.fail_share` as a one-month pulse; uninsured loss written off the cells' deposits V too | (bug fix) | bug: V kept, so households spent out of lost deposits (CPI x19 in the sweep) | - |
| B1 | Capital stock by sector, WIP gestation pipeline, capacity = A x M x K / (12 nu); replaces `prod.cap_pull` and `capacity.accelerator` in the on branch; tree crops keep crop_core vintages, fisheries converts investment to vessels, public admin stays payroll-led | `cap.v2.on` | cap, G1, G4, N2 | capacity.*, invest.*, fdi.* (completed capital, FTZ export term), plan.next.alloc, crop.pl.*, works |
| B2 | Term lending and a DFI window: L_wc first, then term credit (phi_term 0.20/mo, 72-month loans), retained profit 0.6 of domestic profit, leverage cap 0.55, `bank.directed.<sector>`, export rediscount; binds when investment surges, SLR crowding, CRR/SLR raised or deposits fall | `credit.term.on` | G2 | credit.refinance, credit.proj.*, bank.crr/slr, rbk.rate_step, invest.credit_share, export.credit.* |
| B3 | Plan envelope: base x scale x next.size + pass-throughs (revenue 0.5, aid 0.7, project credit 1.0, small savings 0.6); `plan.quality` (capital per rupee), `plan.overrun` (build months, cost), maintenance link | `plan.v2.on` | G3, N1 (partly) | plan.*, aid.scale, budget.real_growth, tax levers through revenue |
| B4 | Infrastructure into capacity: M_s = per-head power, surface roads, rail, port indices to sector elasticities (0.02-0.10); export port bonus; condition recovery; gate-off fallback; thermal share | `infra.prod.on` | infra dead levers; faults.md infra items | infra.split8/9, infra.maint, infra.power.* |
| B5 | Labour: educated and general pools; participation rising with schooling; emigration; theta by sector with a capital-deepening offset; informal absorption only on general excess (retires 0.3 x dLF); Lewis rule on general unemployment | `labour.pool.on` | G6, N5 | labour.*, wage rule |
| B6 | Lever-response tests (Neon F table 6.2) and red-flag bands (6.3); sweep with additive steps for zero defaults | tests | G7 | - |

## Targets (Neon F 6.3, Hydrogen E1)
- 1961-policy baseline 1962-71: growth 2.0-3.6% a year, investment 6-11% of output, ICOR 3.5-5.5, unemployment 1971 10.5-14.5%
  (educated 20-32%), inflation 2-10% a year. Real Kerala: BES 1965-66 9.0%, NSS 1972-73 CDS about 12.5%; live register 1.42 lakh (1965)
  to 2.94 lakh (1970).
- East-Asia package: 4.5-6.8% a year, investment 16-24% of output by 1971, unemployment 5-8% (never under 3%), cover >= 2 months.
- Bad Plan (scale 2, quality 0.6, overrun 1.5): growth under 2.5%, CPI +15% above base, private investment crowded out, cover < 2.5.

## Open calibration question for the user
The engine's Plan is 1.8% of output at the cutover; real Kerala Plan outlay was about 5-6% of NSDP (KSPB, Hydrogen E1 section 6) and total
investment about 8.5-10% of NSDP. B1 back-solves an own-account investment wedge so the 1962 path is kept; raising the Plan to the real
level is then a policy decision at the 1962 June halt (`plan.scale`, `plan.next.size`), not a recalibration of the approved 1961 state.
