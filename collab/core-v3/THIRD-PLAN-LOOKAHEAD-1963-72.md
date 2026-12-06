# The Third Plan: ten-year look-ahead and the Rust engine's growth levers (2026-12-06)

Written for the user before the 1963 build session (request: "what all levers or changes can be done in the rust engine to accommodate
the plan's structural changes and address current growth rate ... figures for the next 10 years with few different plan sizes").
These are look-aheads, not canon.

**Method:**
- Each variant starts from the approved state `runs/v3-approved/1962-12/sim.pkl` (Core v3 with the Rust engine, mode 2) and runs 120 months,
  1963-01 to 1972-12, with shocks off and normal rain.
- The script is `tools/plan_lookahead_10y.py` (about 25 seconds a variant).
- `plan.next.size` multiplies the Plan from 1963-08 and stays in force to 1972; there is no Fourth Plan yet.
- The "+aid" variants multiply `aid.scale` (Western project credit) by the factor from 1963-08.
- "struct2" adds every structural lever the bridge can reach today: the free-trade zone and the tax holiday from 1963, a development bank
  (+Rs 300 lakh a year) and the Malaysia-type export path from 1964.

## 1. Results

| Variant | Plan, % of GDP (1964 / 1966) | Real growth a year, 1963-72 | Real GDP per head, 1972 (1963 = 100) | Cover, months (1968 / 1972) | Consumer index 1972 (1962-12: 415.7) | Unemployment 1972 | Poverty 1972 | Treasury balance 1972, % of GDP | Public debt 1972, % of GDP | External debt 1972, % of GDP | Manufacturing share (1963 / 1972) | Approval 1972 |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|---:|
| Size 1.0 (the Second Plan's level) | 5.1 / 5.2 | 2.3% | 108 | 2.9 / 2.6 | 566 | 11.8% | 40.2% | -3.1 | 42 | 6 | 6.8 / 7.6 | 26% |
| Size 1.5 | 6.0 / 6.1 | 1.6% | 102 | 2.7 / 2.2 | 716 | 12.9% | 40.3% | -4.0 | 45 | 5 | 6.8 / 6.6 | 18% |
| Size 2.0 + aid ×2 | 6.9 / 7.0 | 0.9% | 96 | 2.6 / 2.4 | 763 | 13.1% | 45.1% | -5.5 | 55 | 10 | 6.8 / 6.2 | 9% |
| Size 2.0 + aid ×3 | 6.9 / 7.0 | 1.8% | 104 | 2.9 / 2.3 | 617 | 11.5% | 41.8% | -5.6 | 57 | 14 | 6.8 / 6.7 | 16% |
| Size 3.0 + aid ×4 | 8.7 / 8.8 | 0.9% | 96 | 2.6 / 2.4 | 729 | 13.3% | 47.7% | -8.0 | 70 | 18 | 6.8 / 6.6 | 9% |
| Size 2.0 (no aid) | 6.9 / 7.0 | **collapse 1968** | 8 | 0.0 / 0.0 | 1,716 | 46% | 99.8% | | | | 6.8 / 0 | 14% |
| Size 3.0 (no aid) | 8.7 / 8.8 | **collapse 1968** | 7 | 0.0 / 0.0 | 2,010 | 46% | 99.8% | | | | | 19% |
| Size 4.0 (no aid) | 10.5 / 10.6 | **collapse 1968** | 7 | 0.0 / 0.0 | 2,178 | 46% | 99.8% | | | | | 21% |
| struct2 (size 2 + every reachable structural lever) | 6.9 / 7.0 | **collapse 1968** | 10 | 0.0 / 0.0 | 1,535 | 42% | 99.7% | | | | | 15% |

India over 1963-72 grew about 3-4% a year. Malaya grew about 6%, Korea about 9% and Taiwan about 10% (Maddison; the 1960s, approximate).

## 2. What the runs say
1. **The engine has no growth channel for a Plan.**
   - At the Second Plan's level the Kingdom grows about 2.3% a year, and real income per head rises 8% in ten years.
   - A larger Plan does not raise growth. It lowers it, through prices (the consumer index rises 30-80% more), the deficit and the
     reserves.
   - The Plan's money is demand in the Rust engine (purchases of goods and works). It does not become capacity:
     - no project adds a plant, a power station or a road to the production side;
     - productivity drift (`econ_rs.tfp_drift_pa` 0.7-1.2% a year) is fixed;
     - the manufacturing share stays at 6-8% in every variant.
2. **"Size" is diluted.**
   - `plan.next.size` 4.0 raises Plan purchases only from 5% to 10.5% of GDP. The bridge scales the Plan's share of public purchases, not
     the whole envelope.
   - The design should state the Plan in rupees, or as a share of GDP.
3. **A balance-of-payments death spiral (engine fault, new build A17).**
   - Without extra credit, every Plan of twice the size or more runs reserve cover below about 1.6 months by late 1967.
   - The Rust engine's import licensing then rations the export industries' inputs as harshly as consumer imports:
     - in January 1968 raw cashew imports stop, cashew output goes to zero, forestry falls 94% and exports fall from Rs 1,533 to 154 lakh
       in one month;
     - reserves lose 40% in that month, and output falls about 70% within the year.
   - Nothing in 1960s Asia looked like that. A crisis meant devaluation, IMF and aid-consortium money, and import priority for exporters.
   - The automatic devaluation (`dev.auto` 1) does not stop it.
4. **External credit keeps a bigger Plan alive but does not make it grow.**
   - With aid ×3, a Plan twice the size survives, but growth is still 1.8% a year.
   - External debt reaches 14-18% of GDP, and public debt 57-70% of GDP.
5. **Unemployment rises** from 7.3% to 11-13% in every surviving variant, and approval falls to 9-26%. This is the labour-absorption
   problem already sent to Neon (prompt of 2026-12-05).
6. **The structural levers the bridge reaches do nothing before 1968.**
   - The free-trade zone and tax holiday bring almost no FDI by 1972 (Rs 15 lakh in the year). The FDI pool is calibrated to 1970s
     regional flows.
   - The "malaysia" path unlocks 1970s recipes (garments for export, latex gloves, semiconductor packaging). Most of them are anachronistic
     in 1964 and depend on that FDI.
7. **Year-to-year swings.** Real growth jumps between -2% and +9% from one year to the next even with normal rain. January output dips
   about 15% in some years (1966, 1968). This is volatility the calendar does not explain, and it belongs in A17.

## 3. The Rust engine's growth and structure levers today

**Reachable from a steer, a Bill or a halt** (v3 lever → Rust lever, `econ_rs_bridge.LEVER_MAP`, `RUST_ONLY`, `DIRECTIVE_MAP`, the composites):
| Area | Levers |
|---|---|
| The Plan | `plan.scale`, `plan.next.on/start/size/elast/alloc` (alloc not used by Rust: "the Rust envelope already follows nominal output") |
| Tax and trade | `tax.pit_scale`, `tax.sales.rate`, `tax.corp_rate`, `export.duty` by sector, `trade.export_duty.*`, `trade.export_quota.*`, `trade.dom_reserve_min.*`, `import.tariff_default`, `trade.india_rice_quota`, `india.rupee`, `india.settle_share` |
| Money, credit, FX | `rbk.bank_rate`, `bank.crr`, `bank.slr`, `credit.rate_ceiling`, `credit.dfi.lakh_pa` (development bank), `bank.directed_weight.*` (priority lending), `fx.border_mult` (the peg), `fx.min_rate`, `dev.auto` |
| External money | `aid.scale` (project credit), `ext_aid.*`, `ext_debt.*` |
| Industry | `fdi.endo.on`, `fdi.ftz`, `fdi.tax_holiday`, `soe.*` (state companies: capex injections, prices, utilisation), `own.state.*`, `mfg.path.*` (malaysia, korea_hci, taiwan_tech), `mfg.avail.*` (single recipes), `prod.cap_limit.*`, `good.avail.*` |
| Labour and building | `labour.emp_elasticity`, `labour.min_wage_rel`, `pub.emp_growth`, `construction.pub_housing_budget` |
| Food | `ration.*`, `fsc.*` |

**In the Rust engine with no route from v3 yet** (the Rust config's lever names; candidates for the bridge):
- `tfp.on`, `tfp.base_scale`, `tfp.edu_scale` (schooling to productivity), `tfp.fdi_scale` (technology spillover from FDI),
  `tfp.lbd_scale` (learning by doing);
- `invest.scale` (the private investment rule), `firm.maint_scale`, `construction.plan_capital_share` (the share of Plan works that becomes
  capital);
- `labour.train_scale` (training), `labour.gulf_rate` (emigration), `labour.militancy`;
- `fiscal.rule_on`, `fiscal.debt_gdp_target`, `rbk.res_target_mult`, `rbk.sterilise_share`;
- `fx.regime`, `fx.crawl_cover_k`, `fx.capital_licence_cap`, `fx.gold_licence_cap` (the licensing that caused the 1968 spiral),
  `fx.auto_devalue_step`;
- `soe.auto_infra_on` and its thresholds (the automatic infrastructure builder), `india.border_friction`.

## 4. What is missing (for the design)
1. Plan projects that build capacity: a project ledger in which Plan money buys capital by sector with a gestation lag, raising output
   and productivity when the project is commissioned, as v3's own projects core did for the World engine.
2. Productivity linked to policy: education, the development bank, technology import, export discipline and learning by doing, routed
   through the `tfp.*` levers with real 1960s-1990s elasticities.
3. Structural transformation: labour moving from farming and traditional industry to manufacturing and services, with the 1960s
   industries (fertiliser, rubber goods, coir and cashew processing, aluminium, chemicals, light engineering, textiles) available as
   recipes from 1963, not only the 1970s FTZ lines.
4. Balance-of-payments realism: an import-priority order (food, export inputs, Plan capital goods, then consumer goods), a crisis
   route (devaluation, IMF stand-by, consortium credit), and no collapse of exporters for lack of inputs.
5. A Plan stated in money terms (rupees or a share of GDP) with its financing visible: taxes, borrowing, credit, aid, deficit finance.
6. Institutions as levers: land reform's productivity effect, cooperative credit, power tariffs, port and transport capacity.

## 5. Capacity probes (placeholders, 2026-12-06)
The user asked for a dummy run with projects, infrastructure and factories added. These are placeholders, not designs. `rs:` levers reach
the Rust engine through a temporary LEVER_MAP row added inside the script only. All variants use the Second Plan's size (1.0) unless
stated.
- **cap_share:** Plan works become capital at 70% instead of 35% (`construction.plan_capital_share`), and the automatic power, grid and
  port builder is on (`soe.auto_infra_on`).
- **factories:** public capital injected from August 1963 to July 1968 (`soe.capex_inject.*`, Rs lakh a month), about Rs 1,260 lakh a
  year or 1.6% of GDP:
  - KSEB power 40;
  - Alupuram 15;
  - modern manufacturing 40;
  - Cochin port 10.

  Eight 1960s factories unlocked from 1964 (`mfg.avail.*`): FACT fertiliser, rubber tyres, Travancore titanium, Walayar cement, powered
  coir, steam-drum cashew, TELK transformers and metal fabrication.
- **tfp:** a stand-in for projects raising productivity: manufacturing and utilities +5% every two years to +20% by 1971; agriculture
  and services half that.
- **all:** the three together, at size 1.0, and at size 1.5 with credit ×2.

| Variant | Growth a year, 1963-72 | Income per head, 1972 (1963 = 100) | Manufacturing share (1963 / 1972) | Cover (1968 / 1972) | Consumer index 1972 | Unemployment 1972 | Public debt, % of GDP | Approval 1972 |
|---|---:|---:|---|---|---:|---:|---:|---:|
| Base (size 1.0) | 2.3% | 108 | 6.8 / 7.6 | 2.9 / 2.6 | 566 | 11.8% | 42 | 26% |
| factories | **2.8%** | 113 | 6.8 / **9.8** | 3.5 / **5.8** | 642 | 10.2% | 34 | 29% |
| tfp | **3.0%** | 115 | 6.8 / 7.1 | 3.1 / 2.5 | 593 | 9.6% | 37 | 23% |
| all, size 1.0 | **3.1%** | 116 | 6.9 / 9.0 | 2.8 / 2.5 | **964** | 9.7% | 36 | 22% |
| all, size 1.5 + credit ×2 | 2.3% | 108 | 6.8 / 8.3 | 2.7 / 2.2 | 1,051 | 10.3% | 44 | 12% |
| cap_share alone | **collapse 1968** | 8 | | 0 / 0 | 1,519 | 47% | | 16% |

**Findings:**
1. **Capacity matters; money alone does not.**
   - The factory placeholder is the best single lever. Growth rises by half a point, manufacturing reaches 9.8% of output, cover doubles
     on export earnings, and debt falls.
   - Productivity placeholders add 0.7 points.
   - Together they reach 3.1% a year: still a third of Korea's or Taiwan's pace.
2. **Capital alone breaks the reserves.** Turning more Plan works into capital without the export lines collapses the economy in 1968
   (the A17 spiral, through capital-goods imports).
3. **Inflation:** the full package at size 1.0 raises the consumer index 70% more than the base. The injections are financed by the
   Treasury, monetised, with no tax or credit behind them.
4. **A bigger Plan still subtracts.** Size 1.5 with credit lowers growth back to 2.3%.
5. **Exports shrink** from 22% of GDP to 11-18% by 1972 in every variant. The export lines do not keep pace: world demand and
   competitiveness are flat.
6. **The ceiling is in the mechanisms:**
   - factories built by injection, not by a project ledger with commissioning;
   - productivity by decree;
   - no learning, no skills, no export discipline;
   - labour absorption.

   These are what the Neon prompt asks for.

## 6. After the 1963 builds (Rust track, 2026-12-06): the packages and the lever tests, run on the rebuilt engine (BEFORE the reserve and crawl fixes; kept for the record, the table after the fixes is section 6A)
Method as in section 1 (approved 1962-12 state, 120 months, shocks off, normal rain; `tools/plan_lookahead_10y.py`). The engine now has the FX
priority waterfall and crisis route (V3-329), the Plan project ledger and Provident Fund (V3-330), the 1960s path, era gates and FDI ramp
(V3-332) and bounded productivity (V3-333), all ON from 1963-01 at neutral settings (the Second Plan's 5.1% share). Growth is the log-linear
fit of the annual real GDP series (the 1972 year is volatile). Bands are the design's guides, not targets; nothing was tuned to reach them.

| Variant | Real growth a year, 1963-72 | Real GDP per head 1972 (1963 = 100) | Plan, % of GDP (1964 / 1966) | Manufacturing share, % (1963 / 1972) | Exports, % of GDP (1963 / 1972) | Cover, months (1968 / 1972) | Consumer index 1972 (1962-12: 416) | Unemployment 1972 | Treasury balance 1972, % of GDP | Public debt, % of GDP | External debt, % of GDP | Investment, % of GDP |
|---|---:|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|
| size1 (Second Plan's level, neutral) | 2.9% | 110 | 6.0 / 6.0 | 6.9 / 6.5 | 22 / 21 | 3.3 / 3.4 | 607 | 11.3% | -3.1 | 44 | 5 | 17.6 |
| size2 (no aid) | 1.4% | 91 | 8.1 / 7.3 | 6.9 / 5.9 | 22 / 22 | 2.7 / 2.4 | 833 | 16.7% | -5.6 | 58 | 5 | 19.6 |
| size4 (no aid) | 0.1% | 81 | 11.6 / 10.0 | 6.9 / 6.5 | 22 / 23 | 2.6 / 2.1 | 1,115 | 21.9% | -8.4 | 70 | 5 | 20.9 |
| **pkg_a** (Malaysia-like, 8.0% of GDP) | **4.4%** | 123 | 9.5 / 9.4 | 6.8 / 9.3 | 23 / 14 | 17.9 / 18.9 | 694 | 9.6% | +0.4 | 19 | 9 | 17.9 |
| pkg_b (Korea-like, 10.5%) | 4.1% | 122 | 12.4 / 12.4 | 6.8 / 11.5 | 23 / 12 | 22.9 / 21.6 | 648 | 10.9% | -0.6 | 26 | 16 | 23.6 |
| pkg_c (Indian-style heavy, 10.0%) | 4.7% | 124 | 11.8 / 11.8 | 6.9 / 8.5 | 22 / 15 | 12.2 / 11.9 | 578 | 9.5% | -1.2 | 20 | 9 | 21.2 |

Lever tests (design 6.2), each against size1: T2 financed Plan (9% of GDP, tax +2 pp, aid x2, Provident Fund 14%) 3.6%, consumer index 471, cover 7.3 / 8.2, public debt 31%; T3 monetised Plan (9%, ceiling 4%) 0.5%, index 1,062, cover 2.7 / 2.4, public debt 68%; T4 directed credit with the export test (+Rs 1,000 lakh, 1960s path) 2.9%; T5 the same without the test 3.1%; T6 licensing, training and schooling 3.0%; T7 crawling peg 1.5% (unemployment 17%). T1 (size 2, no aid): no collapse, cover 2.4-2.7 (1968: 1.5-2.4 in the design). T8: size 4 with the stand-by +1.8% a year against -1.8% without. T9: era gates hold. T10: pkg_b real growth 4.1%, under the 10% cap, unemployment 10.9%.

**Reading:**
1. **The collapse is gone, and the Plan's size now matters in the right direction when it is financed.** Size 2 and 4 without aid or taxes no longer
   die in 1968 (they end 1.4% and 0.1% growth, with 17-22% unemployment, 58-70% public debt and a consumer index of 833-1,115), and a Plan
   financed by taxes, the Provident Fund and aid (T2) grows 3.6% with prices 22% above the base, while the same Plan monetised (T3) grows 0.5% with
   prices 75% above. The monetisation ceiling slows admissions only mildly (3-month average against 2% of GDP).
2. **The three packages land at 4.1-4.7% growth, below the design's bands for (a) and (b), above its band for (c).** They differ little
   because the capacity channel (power, roads, port, plant) is the same engine for all and manufacturing is 7% of output: the design's 5-8% needs a
   larger industrial base than the engine's 1962 cutover has. Manufacturing reaches 9.3% (a), 11.5% (b) and 8.5% (c) of output (bands 12-15, 16-20,
   10-12). Inflation is below the design's band for (b) and (c)'s deficits are small, because the Provident Fund and taxes the packages carry
   are real; (c)'s heavy plan is not as bad as its band because the same Plan money builds the same capacity.
3. **Reserves pile up (cover 12-23 months), and exports fall as a share of GDP (22% to 12-15%).** The packages stack aid x1.5-2.8 on a consortium
   at 1-3% of GDP for 60 months and a crawling peg; nothing in the engine spends the reserves (licences are already 1 above 3 months), and the
   rupee appreciates against the world as the money supply grows. This is a finding to settle at the Third Plan halt (lower the aid or the consortium's
   term, a lower peg), not an error to tune away here.
4. **Directed credit and technology levers move growth by a few hundredths of a point** (T4-T6). The real elasticities are applied to a sector that
   is 7% of output; the design's bands (+0.4 to +1.3 points) assume more. T5 (patronage) does not lose to T4 in this run: the 1972 year's
   volatility (about +-1 point) hides the +0.4% a year manufacturing productivity difference, which the Rust test shows directly.
5. **T7, the crawling peg, lowers growth** (1.5%, unemployment 17%). With `fx.rs_regime` 1 the crawl's deadband and the new licence rule interact
   badly in 1969-72; package (a) and (b) use it and still reach 4%+ because of their aid. Open item for the halt.

## 6A. After the reserve and crawl fixes (Rust track, 2026-12-06, V3-360, D-222)
Same method and state as section 6. New in the engine (levers ON from 1963-01 unless noted): the aid consortium lends only to fill a gap (`bop.consortium_cover_cap` 6 months),
reserves above 6 months of imports repay external debt early (`rbk.prepay_share` 0.10 a month), the crawl's lower cover edge follows the licence trigger with a
depreciation strength of 0.3 below it, and packages (a) and (b) set the crawl's PPP weight to 1.0 (`fx.crawl_ppp_weight`; the file's 0.40 otherwise). Section 6's
table is the same engine without them.

| Variant | Real growth a year, 1963-72 | Real GDP per head 1972 (1963 = 100) | Plan, % of GDP (1964 / 1966) | Manufacturing share, % (1963 / 1972) | Exports, % of GDP (1963 / 1972) | Cover, months (1968 / 1972) | Consumer index 1972 (1962-12: 416) | Unemployment 1972 | Treasury balance 1972, % of GDP | Public debt, % of GDP | External debt, % of GDP | Investment, % of GDP |
|---|---:|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|
| size1 | 2.9% | 110 | 6.0 / 6.0 | 6.9 / 6.4 | 22 / 21 | 3.3 / 3.4 | 607 | 11.4% | -3.1 | 44 | 5 | 17.6 |
| size2 (no aid) | 1.4% | 90 | 8.1 / 7.3 | 6.9 / 5.9 | 22 / 22 | 2.7 / 2.4 | 832 | 16.7% | -5.6 | 58 | 5 | 19.6 |
| size4 (no aid) | 0.2% | 82 | 11.6 / 10.0 | 6.9 / 6.6 | 22 / 23 | 2.6 / 2.2 | 1,110 | 21.7% | -8.4 | 70 | 5 | 20.9 |
| **pkg_a** (Malaysia-like) | **4.4%** | 123 | 9.4 / 9.4 | 6.8 / 8.1 | 23 / 17 | 11.7 / 14.7 | 708 | 8.2% | +2.4 | 10 | 0 | 19.7 |
| pkg_b (Korea-like) | 4.7% | 128 | 12.4 / 12.4 | 6.8 / 10.8 | 23 / 16 | 12.0 / 17.1 | 754 | 6.6% | +2.7 | 9 | 0 | 23.2 |
| pkg_c (Indian-style heavy) | 4.4% | 123 | 11.8 / 11.8 | 6.9 / 8.4 | 22 / 15 | 7.4 / 9.2 | 545 | 9.0% | -0.5 | 13 | 0 | 22.1 |

Lever tests: T2 (financed Plan) 3.5%, consumer index 468, cover 6.4 / 6.3; T3 (monetised Plan) 0.5%, index 1,061, cover 2.7 / 2.5; **T7 (crawling peg) 2.8%** (was 1.5%; the peg's 2.9%; unemployment 11.2% against 11.4%; the rupee at 1.70 against 1.15 and the index at 766, the price of the depreciation); T1, T8-T10 unchanged in kind (the size 2 and 4 runs carry no consortium and no crawl: their rows are as before).

**What the fixes did, and did not:**
1. **Reserves.** Package (a) cover fell from 17.9 / 18.9 to 11.7 / 14.7 months, (b) from 22.9 / 21.6 to 12.0 / 17.1 and (c) from 12.2 / 11.9 to 7.4 / 9.2; the external debt is repaid by 1968-69 (so debt shows 0%), the Treasury shows a surplus in (a) and (b) because the interest bill is gone and the taxes stay. Cover is still above the design's 3-4.5. Diagnosis (V3-360): not the licences (1.0 throughout); the loans nothing repaid (fixed), and a payments surplus that has nothing to do with aid: Kerala's trade deficit of 4,000-5,000 Rs lakh a year, financed by remittances, becomes a surplus because imports fall from 29% to 14-17% of GDP (the import plan is a residual of home supply, and the 20-45% tariffs and import substitution close it). With no debt left to repay the surplus piles up again (reserves +2-4,000 Rs lakh a year). A lower tariff gives cover 9 (tariff 0, package (a)); the closed economy is the package's own lever table, a halt choice, not an engine fault.
2. **Exports fall as a share (22% to 15-17%)** though less than before (12-15%). The fall is mostly structural: export capacity is the traditional crops and a few plants, and it does not grow with a 4.4% GDP (foreign-currency exports are flat at 1,300-1,600 a month); the real rate also appreciated (the crawl passes 40% of the inflation gap in the file's setting: about 30% real appreciation in ten years under (a) before the fix, 17% with the PPP weight at 1.0). Capacity-driven export supply (D-220) is the build that would turn this around; not done.
3. **T7 fault found:** the crawl's cover rule (lower edge 2.5 months, D-141) sat under the waterfall's trigger (3.0), so the cover drifted to 2.2-2.8 months with licences cut to 0.4-0.8 and only a 0.8%-a-year restoring term. Fixed by `fx.crawl_follow_trigger`, `fx.crawl_margin_months` and `fx.crawl_k_low`.

## 6B. After the devaluation pass-through (A5, V3-362) and the season-weighted rain (A8, V3-363): the final table of the 1963 Rust builds
Same method. The new price rule passes a devaluation, a tariff or a world-price move into importable goods' prices at 0.25 x their opening import share (a 30% devaluation
now lifts the consumer index about 9% in a year, the middle of the real range, against 3.7%); the rain ratio is damped in the dry months (shocks off here: no effect on these
runs). Baselines slow because imports cost more at the margin (the same reserve and crawl fixes as 6A).

| Variant | Real growth a year, 1963-72 | Real GDP per head 1972 (1963 = 100) | Plan, % of GDP (1964 / 1966) | Manufacturing share, % (1963 / 1972) | Exports, % of GDP (1963 / 1972) | Cover, months (1968 / 1972) | Consumer index 1972 (1962-12: 416) | Unemployment 1972 | Treasury balance 1972, % of GDP | Public debt, % of GDP | External debt, % of GDP | Investment, % of GDP |
|---|---:|---:|---|---|---|---|---:|---:|---:|---:|---:|---:|
| size1 | 2.4% | 116 | 6.0 / 5.9 | 7.0 / 6.7 | 22 / 19 | 2.7 / 2.6 | 569 | 10.3% | -3.8 | 45 | 5 | 15.6 |
| size2 (no aid) | 1.3% | 100 | 8.0 / 7.4 | 7.0 / 7.1 | 22 / 22 | 2.4 / 2.4 | 571 | 17.8% | -6.2 | 67 | 6 | 18.7 |
| size4 (no aid) | 0.3% | 86 | 11.4 / 10.3 | 7.0 / 6.3 | 22 / 26 | 2.5 / 2.5 | 662 | 19.4% | -8.4 | 91 | 6 | 17.7 |
| **pkg_a** (Malaysia-like) | **4.2%** | 129 | 9.3 / 9.3 | 6.9 / 8.8 | 23 / 18 | 12.2 / 19.1 | 741 | 7.3% | +2.1 | 9 | 0 | 20.3 |
| pkg_b (Korea-like) | 4.0% | 127 | 12.2 / 12.2 | 6.9 / 11.4 | 23 / 15 | 14.1 / 24.5 | 883 | 10.3% | +1.4 | 7 | 0 | 21.7 |
| pkg_c (Indian-style heavy) | 3.8% | 123 | 11.6 / 11.7 | 7.0 / 9.5 | 22 / 15 | 8.5 / 8.6 | 552 | 10.2% | -0.9 | 14 | 0 | 19.9 |

Lever tests: T2 3.5% (consumer index 494, cover 6.3 / 5.7); T3 0.3% (index 667, cover 2.5 / 2.7); T7 2.8% (unemployment 9.8%, index 610, cover 2.5 / 3.4); real GDP per head
is higher than in 6A for the slow runs although growth is lower (the population path moved with the new prices; not investigated).

Reading: the headline of 6A holds (collapse gone, packages 3.8-4.2%, below the design's bands for (a) and (b)), and the reserve pile is not cured: cover 19-25 months in (a) and (b)
by 1972 (the external debt is retired by 1968-69, then remittances and the import-substitution surplus keep adding). That is the next decision for the Third Plan halt:
a lower tariff, a capital-goods import programme, or a lower crawl. T7 is no longer a loss.

## 6C. After Neon's review builds (A19, V3-365 to V3-371, D-225 to D-230): the export book, structural imports, tiered reserves, PF as debt, feeds
Same method and columns as 6B, plus imports as % of GDP (1963 / 1972). Growth is given as the log-linear trend of the 120 monthly values and as the endpoint growth between annual means
(the two differ by up to 0.7 points when the path is not straight: the 6B audit, V3-371). The Plan column now counts purchases plus the FX share posted as imports (6B's figures were not
reproducible from the saved output; 6B size 1 recomputed gives about 6.0 / 5.9 on this definition). PF is debt from 1963-01, so Treasury balance and public debt are net of the Fund.

| Variant | Growth a year, trend / endpoint | Real GDP per head 1972 (1963 = 100) | Plan, % of GDP (1964 / 1966) | Manufacturing share, % (1963 / 1972) | Exports, % of GDP (1963 / 1972) | Imports, % of GDP (1963 / 1972) | Cover, months (1968 / 1972) | Consumer index 1972 | Unemployment 1972 | Treasury balance 1972, % of GDP | Public debt, % of GDP | External debt, % of GDP | Investment, % of GDP |
|---|---|---:|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| size1 | 2.2% / 2.8% | 114 | 6.1 / 6.1 | 7.0 / 6.2 | 22 / 19 | 30 / 24 | 2.7 / 2.4 | 556 | 11.4% | -3.9 | 48 | 5.5 | 15.8 |
| size2 (no aid) | 0.9% / 0.9% | 98 | 8.2 / 7.5 | 7.0 / 6.7 | 22 / 23 | 30 / 27 | 2.5 / 2.4 | 561 | 16.4% | -6.4 | 71 | 6.5 | 19.1 |
| **pkg_a** | **4.1% / 4.4%** | 129 | 9.6 / 9.6 | 6.9 / 7.8 | 23 / 17 | 30 / 18 | 12.0 / 12.6 | 635 | 8.1% | -6.8 | 63 | 1.8 | 19.6 |
| pkg_b | 4.0% / 4.3% | 128 | 12.4 / 12.5 | 6.9 / 9.7 | 23 / 15 | 30 / 16 | 13.3 / 13.7 | 710 | 9.0% | -10.0 | 80 | 2.1 | 22.3 |
| pkg_c | 4.0% / 4.1% | 126 | 11.8 / 11.9 | 7.0 / 9.4 | 22 / 15 | 29 / 17 | 10.1 / 8.0 | 550 | 9.3% | -5.6 | 47 | 6.2 | 19.6 |

Reading against Neon's expected table (guides, not targets):
- Growth: size 1 and the packages sit where 6B did on the endpoint statistic; the packages are 0.1-0.2 points lower on trend (the export book is stingier than D-119; pkg_a is 4.3% with the book off). Neon's +1.2 to +2.2 points from exports is not reproduced: plant capacity here follows the home market, so orders fill capacity but do not call it into being.
- Imports: the volume rule works (real imports per unit of real GDP stay 0.30-0.32 against 0.16-0.20 under the residual rule), but the nominal share still falls to 16-18% (24% in size 1) because the consumer index rises 50-70% while the rupee depreciates 7-17% (a real appreciation under the crawl). Neon's 22-28% is not met; the cause is the price level, not volume.
- Reserves: the tiers retire the BoP debt in 1965 and start concessional prepayment in 1966, but cover is still 12-14 months in (a) and (b) (8 in (c)) against Neon's 2.5-5.5: reserves gain 2-4k Rs lakh a year with the current account near zero (aid loans, remittances). The surplus card (7.5 months) now raises this at the Third Plan halt.
- Fiscal: PF as debt moves the 1972 balance to -5.6 to -10.0% of GDP and public debt to 47-80% (Neon 32-62%): pkg_b is above the band.
- Per head: the 6B anomaly was a statistic mismatch (V3-371), not population.

## 6D. After D46 (export-led investment, A20, V3-372, D-231) and the FAOSTAT world-demand calibration: X5 and the policy probe
Same method and columns as 6C (growth as trend and endpoint; Plan = purchases plus FX imports; manufacturing share of real output). The packages are as set in `tools/plan_lookahead_10y.py` (PPP weight 0.80, FTZ from 1966, export test on, general tariff 20% (a) and 25% (b)); D46 is on from 1963-01 in every row but the "D46 off" ones, and the world-demand calibration is in all. Probes are added to the package from 1963-08 (the devaluation from 1964-01); a probe replaces the package's later dated steps of the same lever. Reported, not targeted; one run each, shocks off, normal rain.

**X5: the packages with D46 on and off**

| Variant | Growth a year, trend / endpoint | Real GDP per head 1972 (1963 = 100) | Plan, % of GDP (1964 / 1966) | Manufacturing share, % (1963 / 1972) | Exports, % of GDP (1963 / 1972) | Imports, % of GDP (1963 / 1972) | Cover, months (1968 / 1972) | Consumer index 1972 | Unemployment 1972 | Treasury balance 1972, % of GDP | Public debt, % of GDP | External debt, % of GDP | Investment, % of GDP |
|---|---|---:|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| size1 (D46 on; no export line unlocked) | 2.0% / 2.0% | 106 | 6.1 / 6.1 | 7.0 / 6.6 | 22 / 21 | 30 / 24 | 2.7 / 2.7 | 533 | 12.2% | -4.8 | 53 | 6.1 | 16.2 |
| **pkg_a** | 4.3% / 4.5% | 130 | 9.6 / 9.6 | 6.9 / 8.0 | 23 / 18 | 30 / 19 | 12.2 / 12.9 | 590 | 8.2% | -6.6 | 64 | 1.9 | 19.6 |
| pkg_a, D46 off | 4.2% / 4.5% | 130 | 9.6 / 9.6 | 6.9 / 7.9 | 23 / 18 | 30 / 19 | 12.2 / 13.2 | 646 | 7.7% | -6.2 | 61 | 1.0 | 20.5 |
| **pkg_b** | 4.1% / 4.4% | 130 | 12.4 / 12.5 | 6.9 / 9.6 | 23 / 16 | 30 / 17 | 13.3 / 15.0 | 718 | 8.5% | -9.3 | 75 | 1.3 | 22.4 |
| pkg_b, D46 off | 4.1% / 4.4% | 129 | 12.4 / 12.5 | 6.9 / 9.6 | 23 / 16 | 30 / 17 | 13.4 / 14.9 | 731 | 8.3% | -9.3 | 75 | 1.1 | 22.7 |
| pkg_c | 4.0% / 4.1% | 126 | 11.8 / 11.9 | 7.0 / 9.5 | 22 / 15 | 29 / 18 | 10.2 / 8.4 | 554 | 9.1% | -5.3 | 47 | 6.0 | 19.8 |

**Probe on pkg_a**

| Variant | Growth a year, trend / endpoint | Real GDP per head 1972 (1963 = 100) | Plan, % of GDP (1964 / 1966) | Manufacturing share, % (1963 / 1972) | Exports, % of GDP (1963 / 1972) | Imports, % of GDP (1963 / 1972) | Cover, months (1968 / 1972) | Consumer index 1972 | Unemployment 1972 | Treasury balance 1972, % of GDP | Public debt, % of GDP | External debt, % of GDP | Investment, % of GDP |
|---|---|---:|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| **pkg_a** | 4.3% / 4.5% | 130 | 9.6 / 9.6 | 6.9 / 8.0 | 23 / 18 | 30 / 19 | 12.2 / 12.9 | 590 | 8.2% | -6.6 | 64 | 1.9 | 19.6 |
| pkg_a + crawl PPP weight 1.0 (package 0.80) | 4.3% / 4.5% | 131 | 9.6 / 9.6 | 6.9 / 7.9 | 23 / 19 | 30 / 20 | 12.3 / 13.6 | 614 | 7.8% | -6.1 | 62 | 1.0 | 19.9 |
| pkg_a + devaluation 20% (1964-01) | 3.9% / 4.1% | 126 | 9.5 / 9.5 | 6.9 / 7.9 | 23 / 20 | 30 / 21 | 14.8 / 21.2 | 709 | 11.0% | -5.9 | 57 | 0.0 | 22.1 |
| pkg_a + devaluation 35% (1964-01) | 4.4% / 3.5% | 121 | 9.6 / 9.4 | 6.9 / 8.1 | 23 / 25 | 30 / 26 | 18.8 / 24.0 | 625 | 10.4% | -6.2 | 63 | 0.0 | 24.1 |
| pkg_a + general tariff 10% (package 20%) | 4.2% / 4.5% | 130 | 9.6 / 9.6 | 6.9 / 7.8 | 23 / 19 | 30 / 21 | 8.8 / 10.5 | 591 | 8.2% | -7.6 | 68 | 5.8 | 19.0 |
| pkg_a + export subsidy 10% (light mfg, marine) | 4.3% / 4.5% | 130 | 9.6 / 9.6 | 6.9 / 8.1 | 23 / 18 | 30 / 19 | 11.8 / 12.6 | 603 | 8.3% | -6.6 | 64 | 2.2 | 19.6 |
| pkg_a without the FTZ (1966) and the export test | 4.3% / 4.5% | 130 | 9.6 / 9.6 | 6.9 / 8.0 | 23 / 18 | 30 / 19 | 12.3 / 12.9 | 586 | 8.2% | -6.6 | 64 | 1.9 | 19.4 |
| pkg_a + sales tax +4 points of rate | 4.3% / 4.5% | 130 | 9.6 / 9.6 | 6.9 / 8.0 | 23 / 18 | 30 / 19 | 13.1 / 13.7 | 583 | 8.0% | -6.2 | 63 | 0.7 | 19.8 |
| pkg_a + Provident Fund 8% | 4.2% / 4.4% | 129 | 9.6 / 9.6 | 6.9 / 7.9 | 23 / 19 | 30 / 21 | 8.1 / 10.0 | 661 | 8.6% | -4.4 | 42 | 5.7 | 19.0 |
| pkg_a + Provident Fund 14% | 4.3% / 4.5% | 130 | 9.6 / 9.6 | 6.9 / 8.0 | 23 / 18 | 30 / 19 | 11.7 / 12.4 | 608 | 8.3% | -6.3 | 61 | 2.4 | 19.4 |
| pkg_a + 1964 reform (dev 35% + subsidy 10% + tariff 10%; FTZ and test are in the package) | 4.2% / 3.0% | 116 | 9.6 / 9.4 | 6.9 / 8.1 | 23 / 28 | 30 / 28 | 15.1 / 20.0 | 565 | 10.8% | -8.5 | 70 | 0.0 | 23.0 |

**Probe on pkg_b**

| Variant | Growth a year, trend / endpoint | Real GDP per head 1972 (1963 = 100) | Plan, % of GDP (1964 / 1966) | Manufacturing share, % (1963 / 1972) | Exports, % of GDP (1963 / 1972) | Imports, % of GDP (1963 / 1972) | Cover, months (1968 / 1972) | Consumer index 1972 | Unemployment 1972 | Treasury balance 1972, % of GDP | Public debt, % of GDP | External debt, % of GDP | Investment, % of GDP |
|---|---|---:|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| **pkg_b** | 4.1% / 4.4% | 130 | 12.4 / 12.5 | 6.9 / 9.6 | 23 / 16 | 30 / 17 | 13.3 / 15.0 | 718 | 8.5% | -9.3 | 75 | 1.3 | 22.4 |
| pkg_b + crawl PPP weight 1.0 | 4.3% / 4.6% | 131 | 12.4 / 12.5 | 6.9 / 9.3 | 23 / 18 | 30 / 17 | 13.3 / 16.3 | 814 | 8.0% | -8.4 | 69 | 0.0 | 22.6 |
| pkg_b + devaluation 20% | 4.1% / 4.3% | 129 | 12.4 / 12.4 | 6.9 / 8.9 | 23 / 16 | 30 / 16 | 16.5 / 25.6 | 1078 | 11.8% | -8.8 | 63 | 0.0 | 20.7 |
| pkg_b + devaluation 35% | 5.5% / 4.9% | 136 | 12.5 / 12.3 | 6.9 / 9.6 | 23 / 19 | 30 / 19 | 17.8 / 23.9 | 739 | 7.1% | -8.4 | 65 | 0.0 | 23.1 |
| pkg_b + general tariff 10% (package 25%) | 4.2% / 4.6% | 131 | 12.5 / 12.4 | 6.9 / 9.3 | 23 / 18 | 30 / 18 | 8.1 / 10.9 | 806 | 8.4% | -10.4 | 75 | 5.8 | 21.3 |
| pkg_b + export subsidy 10% | 4.2% / 4.6% | 131 | 12.4 / 12.5 | 6.9 / 9.7 | 23 / 16 | 30 / 17 | 12.7 / 14.2 | 760 | 8.7% | -9.1 | 73 | 1.6 | 22.9 |
| pkg_b without the FTZ and the export test | 4.1% / 4.4% | 129 | 12.4 / 12.5 | 6.9 / 9.4 | 23 / 16 | 30 / 17 | 13.4 / 14.8 | 724 | 8.8% | -9.3 | 75 | 1.3 | 22.5 |
| pkg_b + sales tax +4 points of rate | 4.1% / 4.4% | 129 | 12.4 / 12.5 | 6.9 / 9.6 | 23 / 16 | 30 / 17 | 14.2 / 16.0 | 707 | 8.6% | -9.0 | 75 | 0.4 | 22.6 |
| pkg_b + Provident Fund 8% | 4.1% / 4.4% | 129 | 12.4 / 12.5 | 6.9 / 9.6 | 23 / 19 | 30 / 20 | 8.4 / 10.2 | 764 | 9.2% | -5.9 | 45 | 6.9 | 20.5 |
| pkg_b + Provident Fund 14% | 4.3% / 4.7% | 132 | 12.4 / 12.4 | 6.9 / 9.4 | 23 / 17 | 30 / 18 | 10.6 / 11.5 | 816 | 7.8% | -7.3 | 57 | 4.3 | 22.4 |
| pkg_b + 1964 reform | 4.9% / 4.0% | 126 | 12.6 / 12.3 | 6.9 / 10.1 | 23 / 21 | 30 / 22 | 12.3 / 15.8 | 765 | 12.2% | -10.4 | 69 | 0.0 | 22.3 |

**Probe on size1** (no 1960s path: no export line is unlocked, so D46 has nothing to pull; these rows show the policy acting through the rest of the engine)

| Variant | Growth a year, trend / endpoint | Real GDP per head 1972 (1963 = 100) | Plan, % of GDP (1964 / 1966) | Manufacturing share, % (1963 / 1972) | Exports, % of GDP (1963 / 1972) | Imports, % of GDP (1963 / 1972) | Cover, months (1968 / 1972) | Consumer index 1972 | Unemployment 1972 | Treasury balance 1972, % of GDP | Public debt, % of GDP | External debt, % of GDP | Investment, % of GDP |
|---|---|---:|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| size1 (D46 on; no export line unlocked) | 2.0% / 2.0% | 106 | 6.1 / 6.1 | 7.0 / 6.6 | 22 / 21 | 30 / 24 | 2.7 / 2.7 | 533 | 12.2% | -4.8 | 53 | 6.1 | 16.2 |
| size1 + devaluation 20% (peg step, 1964-01) | 2.1% / 2.0% | 106 | 6.1 / 6.1 | 7.0 / 6.6 | 22 / 20 | 30 / 23 | 2.6 / 2.6 | 570 | 13.1% | -4.6 | 50 | 5.7 | 15.8 |
| size1 + devaluation 35% | 3.0% / 2.6% | 111 | 6.1 / 6.1 | 7.0 / 7.0 | 22 / 19 | 30 / 22 | 3.7 / 2.5 | 577 | 11.6% | -3.6 | 46 | 5.6 | 16.6 |
| size1 + general tariff 10% (no change: already the 1962 level) | 2.0% / 2.0% | 106 | 6.1 / 6.1 | 7.0 / 6.6 | 22 / 21 | 30 / 24 | 2.7 / 2.7 | 533 | 12.2% | -4.8 | 53 | 6.1 | 16.2 |
| size1 + export subsidy 10% | 2.3% / 3.0% | 116 | 6.1 / 6.0 | 7.0 / 6.3 | 22 / 20 | 30 / 25 | 2.7 / 3.0 | 559 | 10.9% | -4.0 | 45 | 5.0 | 16.1 |
| size1 + FTZ 1966, export test, development bank Rs 600 lakh a year | 2.4% / 3.1% | 118 | 6.1 / 6.1 | 7.0 / 6.2 | 22 / 19 | 30 / 24 | 2.7 / 2.8 | 561 | 10.9% | -3.9 | 43 | 4.9 | 16.1 |
| size1 + 1964 reform (dev 35%, subsidy, tariff 10%, FTZ, test, bank) | 2.3% / 1.7% | 103 | 6.1 / 6.1 | 7.0 / 6.7 | 22 / 20 | 30 / 23 | 2.6 / 2.5 | 602 | 15.2% | -4.7 | 46 | 5.5 | 17.4 |

Levers used. The one-off devaluation is `fx.min_rate` (rupees per unit of the world unit; a floor under the crawl; the engine's `fx.peg_rate`, v3 `fx.border_mult`, is read only under a peg, so size1 uses that), set to 1.20 and 1.35 times the package's own rate of December 1963 (1.16): the rupee loses 17% and 26% of its value against the world unit and against India's rupee alike, because the engine has one rate for Kerala and India's rupee is the separate lever `india.rupee` (left at 1.0). The tariff is one general lever (`import.tariff_default`): the engine has no separate rate for inputs and machinery, so "lower tariffs on inputs and machinery" and "a general cut" are one probe (the export lines' inputs are already duty free under the bonded licence and the FTZ); size1's tariff is already 10%, so that row is unchanged. The tax probe raises the sales-tax rate 4 points (pkg_a 6.5% to 10.5%); it lifted 1972 revenue by about 0.4 points of GDP, not 2 (a rate on a base the Treasury already narrows). The subsidy is `export.subsidy` (v3 sector vector: 10% on modern_mfg and fisheries), paid by the Treasury as `trade.export_subsidy.<good>`. Diagnostics for pkg_a with D46: export-pulled capital Rs 1,677 lakh in ten years (0.14% of GDP), one pioneer plant; the same under the probes: devaluation 20% Rs 2,677 lakh and 3 pioneers, devaluation 35% Rs 2,199 lakh and 3, subsidy Rs 1,733 lakh; the subsidy bill is 0.24% (pkg_a) and 0.31% (pkg_b) of GDP a year (Rs 2,771 and 4,420 lakh over ten years), 0.09% in size1.

Reading:
- **X5, what D46 does to the packages.** Little. With the channel on, pkg_a grows 4.3% / 4.5% (4.2 / 4.5 off), manufacturing reaches 8.0% (7.9) and exports are 18% of GDP (18); pkg_b is unchanged in every growth and share column. The cause is the margin, not the channel: the export profit is positive in 1963-64 and again from 1969, and export-pulled capital by year is Rs 464 and 509 lakh in 1963-64, under 65 lakh a year in 1965-69 and 160-200 lakh in 1970-72. The package's rupee rises 8% in 1963-67 (1.16 to 1.26) while the consumer index rises by about half over the decade (6C), a real appreciation that closes the margin; from 1968 the 12-13 months of cover appreciate the rupee again (1.28 to 1.15 by 1972). The access ceiling also holds a line's orders to its track record, so D46 on is a limit as well as a pull (in the X1 test an unlimited book builds more plant than D46 does). Neon's +1.2 to +2.2 points of growth from exports are not reproduced. Engine fault (found, left): an opened line is seeded, so pioneers are rare (one in pkg_a).
- **What policy adds once the channel exists: the exchange rate is the lever that moves exports.** Devaluation 35% takes exports from 18% to 25% of GDP in pkg_a (16% to 19% in pkg_b; size1 falls 21% to 19%: no line is open), pioneers from 1 to 3, cover to 24 months and external debt to nil; trend growth 4.4% against 4.3% (a) and 5.5% against 4.1% (b), endpoint 3.5% against 4.5% (a) and 4.9% against 4.4% (b); consumer index 625 against 590 (a) and 739 against 718 (b); manufacturing share 8.1% (8.0) and 9.6% (9.6); unemployment 10.4% (8.2) and 7.1% (8.5). Devaluation 20% is smaller and worse on growth (3.9% / 4.1% in a; 4.1 / 4.3 in b). The endpoint falls in (a) because its path is not straight, the 6B and V3-371 effect again.
- **Crawl PPP weight 1.0 (a competitive crawl).** pkg_a: growth unchanged (4.3% / 4.5%), exports +1 point, cover 12.3 / 13.6, Treasury balance -6.1 (-6.6), consumer index 614 (590); pkg_b: growth 4.3% / 4.6% (4.1 / 4.4), exports 18% (16), balance -8.4 (-9.3), consumer index 814 (718). Reserves rise rather than fall: Neon's reserve expectation is not met, and D46 is not the cause (aid, remittances and the A19 import side are).
- **General tariff 10% (from 20% and 25%).** Cover falls to 8.8 / 10.5 (a) and 8.1 / 10.9 (b) (imports +2 and +1 point of GDP), the Treasury balance worsens by 1.0 and 1.1 points, external debt rises to 5.8%, growth moves -0.1 to +0.2, and manufacturing share is lower (7.8%, 9.3%).
- **Export subsidy 10% on light manufactures and marine goods.** Costs 0.24% (a) and 0.31% (b) of GDP a year; growth 0.0 (a) and +0.1 / +0.2 (b), manufacturing +0.1, exports unchanged: against a rupee in real appreciation a 10% subsidy does not reopen the margin. In size1 it lifts growth to 2.3% / 3.0% (2.0 / 2.0) through the Treasury's transfer and the existing lines.
- **FTZ 1966 and the export test.** Removing them from the packages changes growth by 0.0 (4.3% / 4.5%; 4.1 / 4.4) and lowers pkg_b's manufacturing share by 0.2: they matter little when the lines are seeded. In size1 the FTZ, the test and a Rs 600 lakh a year development bank give growth 2.4% / 3.1% (2.0 / 2.0), per head 118 (106), Treasury balance -3.9 (-4.8), public debt 43% (53%): the gain comes through the bank's credit and foreign investment, not the export lines.
- **Tax rise (sales +4 points).** Growth unchanged (4.3% / 4.5%; 4.1 / 4.4); Treasury balance +0.4 and +0.3 points; cover +1 month. **Provident Fund 8% against 14%:** at 8% the Treasury balance is -4.4 (a) and -5.9 (b) and public debt 42% and 45% (the Fund is debt and carries 4.5% interest), cover 8-10 months, growth 4.2% / 4.4% and 4.1 / 4.4; at 14% the balance is -6.3 and -7.3, debt 61% and 57%, growth 4.3 / 4.5 and 4.3 / 4.7. The packages' own rates (12-15% and 16-20%) sit above this range.
- **1964 reform (devaluation 35%, subsidy 10%, tariff 10%; the FTZ and the test are in the packages).** Exports 28% (a) and 21% (b) of GDP against 18% and 16%; pioneers 3; cover 20 and 16 months; trend growth 4.2% (a) and 4.9% (b), endpoint 3.0% and 4.0%; consumer index 565 and 765 (590, 718); Treasury balance -8.5 and -10.4 (-6.6, -9.3); unemployment 10.8% and 12.2% (8.2%, 8.5%). The export-led structure appears (exports up 5 to 10 points of GDP) but faster growth does not: the reform does not beat the packages on the endpoint in either, and unemployment rises (the cause is not diagnosed here: dearer imported inputs and a weak 1971-72 are the first suspects). In size1 the same reform with the FTZ, test and bank gives 2.3% / 1.7%, per head 103 (106).
- **Classification.** Policy decisions: the real exchange rate, the tariff, the subsidy, the Fund and the tax. Engine items: the channel is built and dormant under the packages' crawl (margins closed); pioneers are rare because an opened line is seeded; the lever for inputs and machinery tariffs separately from the general tariff does not exist. The reserve result is not a D46 item.
