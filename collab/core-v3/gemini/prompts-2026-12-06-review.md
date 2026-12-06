# Gemini prompt, 2026-12-06 (second): Neon checks the build against its design

The user sends this to the notebook "Kerala Alt History Simulation Research" (Neon), in the same chat as `structural_engine_change.md` if
possible. Save the answer to `collab/core-v3/gemini/raw/` (suggested name `structural_engine_review.md`). It feeds the Third Plan halt
(June 1963) and the next build items.

Attach or paste with it:
- `collab/core-v3/THIRD-PLAN-LOOKAHEAD-1963-72.md`, sections 6, 6A and 6B (the package runs before and after the fixes);
- `rust/kerala_econ/DEVIATIONS.md`, rows D-217 to D-224 (what was built, lever by lever);
- your own answer, `structural_engine_change.md`, if the chat no longer holds it.

---

## Neon: review the 1963 build of your structural design, and say what to change

**Context.** Your design (W1-W5: the FX priority waterfall and crisis route, the Plan project ledger and its financing, the 1960s
industries and era gates, bounded policy-linked productivity, the tests and the three packages) was built overnight on 2026-12-06 in the
Rust engine `kerala_econ` and the bridge. Everything is behind dated levers, on from 1963-01; the approved 1962 year replays unchanged.
The runs are ten years from the approved 1962-12 state (shocks off, normal rain). Nothing was tuned to your bands.

**What was built as you designed it**
- W1: the priority waterfall (food, export inputs ring-fenced at 0.65, Plan capital, consumer goods), the IMF stand-by and the aid
  consortium as levers (off by default), a one-year gap between automatic devaluations. The 1968 collapse is gone: its cause was fuel
  imports cut, which stopped the Cochin port's own recipe and with it every shipment, not raw cashew.
- W2: the nine-class project ledger with gestation and overruns; the Plan stated as a share of GDP or a five-year envelope; tax, the
  Provident Fund (a payroll deduction), bank credit, external credit and a monetisation ceiling. Commissioning adds MW, irrigated
  hectares, road km, port tonnage, hospital beds and school seats.
- W3: the 1960s path (`malaysia_1960s`: cashew steam drums, powered coir defibering, food canning, prawn trawling for export, a tyre
  plant), the era gates in the bridge, and the FDI pool ramp (Rs 150 / 450 / 1,200 lakh for 1963-66 / 1967-71 / 1972-76).
- W4: productivity growth with a frontier cap (`tfp.gmax_*`), the technology-import and development-bank channels, and a level gain
  from commissioned infrastructure.
- W5: tests T1-T10 and the presets pkg_a, pkg_b and pkg_c with your lever values.

**Where the build departs from the design**
1. **The class table:** only gestation, overrun and unit cost are read. ICOR, the foreign-exchange share and depreciation come from the
   recipe each class builds, so **the Plan's import content is not your 30-60% FX share** but whatever the recipes buy abroad.
2. **Not built:**
   - capacity-driven export supply (exports still come from the existing export orders, so export capacity is the traditional crops
     and a few plants);
   - the land-tenure and education feeds into productivity;
   - school seats into the education core (its capacity is teachers);
   - the Provident Fund as a ledger liability (it is a memo);
   - the era gates' power, port and skills conditions (the gates are dates only).
3. **Added after the first runs** (D-222 to D-224):
   - the consortium lends only up to 6 months of cover;
   - reserves above 6 months repay external debt at 10% of the excess a month;
   - the crawl's lower cover edge now follows the licence trigger (it sat at 2.5 months, under the 3.0 trigger, and stalled growth at
     1.5%);
   - packages (a) and (b) set the crawl's PPP weight to 1.0;
   - a devaluation now passes into importables' prices at 0.25 times their import share (+9% on the consumer index in a year for a 30%
     devaluation);
   - India's export tariff reaches the Rust trade.

**The results, 1963-72** (section 6B; your band in brackets)

| | (a) Malaysia-like | (b) Korea-like | (c) Indian-style |
|---|---|---|---|
| Real growth a year | 4.2% (5.0-6.5) | 4.0% (6.5-8.2) | 3.8% (3.0-4.2) |
| Manufacturing share 1972 | 8.8% (12-15) | 11.4% (16-20) | 9.5% (10-12) |
| Exports, % of GDP 1972 | 18% (24-28) | 15% (28-35) | 15% (13-17) |
| Reserve cover 1968 / 1972, months | 12.2 / 19.1 (3.2-4.5) | 14.1 / 24.5 (2.5-3.8) | 8.5 / 8.6 (1.8-2.8) |
| Consumer index 1972 (1962-12: 416) | 741 | 883 | 552 |
| Unemployment 1972 | 7.3% (6.5-8.0) | 10.3% (5.0-6.5) | 10.2% (10.5-12.5) |
| Public debt / external debt, % of GDP | 9 / 0 (38-46 / 12-17) | 7 / 0 (48-58 / 22-30) | 14 / 0 (55-68 / 16-22) |
| Investment, % of GDP | 20.3 | 21.7 | 19.9 |

Baselines:
- At the Second Plan's size the economy grows 2.4% a year.
- A Plan financed by tax, the Provident Fund and aid (T2) grows 3.5%.
- The same Plan monetised (T3) grows 0.3%.
- Directed credit and technology levers (T4-T6) move growth by a few hundredths of a point.
- The crawl (T7) gives 2.8%, against 2.9% for a fixed peg (section 6A).

**Our reading of what is wrong** (check it)
1. **The packages barely differ and miss (a) and (b) by 1-4 points.**
   - The capacity channel is the same engine for all three.
   - Manufacturing is 7% of output, so the policy elasticities act on a small base.
2. **Reserves pile up.**
   - Kerala's trade deficit, financed by remittances, turns into a surplus: imports fall from 29% to 14-17% of GDP.
   - The import plan is a residual of home supply, and the packages' 20-45% tariffs and import substitution close it.
   - Once the external debt is repaid (by 1968-69), nothing spends the surplus.
   - Possibly the Plan's imports are too low because the class FX share is not read (departure 1).
3. **Exports shrink as a share.**
   - Export capacity does not grow with GDP.
   - The real rate appreciated by 17-30% over the ten years.
4. **Debt is far below your bands** because the surpluses repay it, so the financing side never binds.

**Please answer, item by item, as a build note:**
1. **Verdict on each departure** (1-3 above): keep, change, or build as designed. In particular:
   - Should the class table's FX share drive the Plan's capital-goods imports (a Plan import line, licensed at tier 3)?
   - Would that alone bring cover near your bands?
2. **The import side.** Is an import plan that is a residual of home supply right for a 1960s economy with a 29% import share? Give a
   better import-demand rule: income and price elasticities, capital-goods imports tied to investment, intermediates tied to output,
   with 1960s values for India, Ceylon and Malaya.
3. **Capacity-driven export supply** (D-220, not built). Design it compactly:
   - how commissioned export plants and the 1960s path add export volume;
   - world demand and price elasticities for Kerala's goods (cashew, coir, tea, rubber, marine products, spices, light manufactures);
   - the levers.
4. **Why the packages land at 4% and not 5-8%:**
   - Is the gap the 7% manufacturing base, the recipes' ICOR, the missing export channel, or the bounded productivity caps?
   - Which two or three changes would most plausibly separate (a) and (b) from (c) without tuning?
5. **Reserve policy.** What a 1960s central bank and Treasury would do with cover above 6 months: liberalise licences, cut tariffs,
   revalue, sterilise, prepay, or stop drawing aid. Which of these should be engine rules and which halt levers, with thresholds?
6. **Checks.**
   - Are the 0.25 pass-through, the 6-month prepayment ceiling and the consortium cap reasonable?
   - Anything in D-217 to D-224 that contradicts your design or the 1960s record?

Give for each change: the levers (name, unit, default, range, year it may switch on), what is bridge-only against Rust code, the
order of build by effect, and the expected effect on the table above. Keep the canon fixed: an independent constitutional monarchy, the
Third Plan from 1 August 1963, Malaysia the rival, comparators as guides, not targets.
