# Why the engine gives about 4% and Korea gave 10%: the engine's structure against real fast growers (2026-12-06)

Asked by the user: "a deep analysis of why the engine is not providing the growth figures by comparing the economic structure of the
engine with real world example countries and what it is missing to provide such growth numbers. Even though Kerala might not need it, it
would be good to have that option."

Method:
- Ten-year look-aheads from the approved 1962 state (`tools/plan_lookahead_10y.py`, with a probe that keeps every month's recipe, goods,
  labour and company telemetry). The runs are package (a), its 35% devaluation from 1964, and six diagnostic variants.
- Probe script and output: scratchpad `probe.py`, `pr_*.json`, `x_e*.json` (not kept).
- Comparator figures are sourced below. Comparators are guides, not targets.

## 1. The short answer

**Saving, finance and foreign exchange are not what holds the engine back. Demand is.**
- The engine already invests like Korea: 12% of GDP in 1963, rising to 20% by 1972 under package (a), and 24% under devaluation.
- But each rupee of capital adds a third as much output as in Korea or Taiwan. The capital-output ratio (ICOR) is 5.7 under package (a) and
  8.5 under devaluation. Korea and Taiwan ran about 2.4, and India about 4.5.
- Doubling firms' appetite to invest (`invest.scale` 2) adds 2 points of GDP to investment and **nothing** to growth.
- Modern manufacturing runs at 56-72% of its capacity all decade, and capital goods are always delivered (capex fill 1.00).

Korea grew because its factories sold to a world market that was, for a small seller, close to unlimited. In the engine, almost all
manufacturing sells only at home. The one channel to sell abroad (the D46 export pull) covers nine recipes, and in every run it has built
**no** first factory, even with a 35% devaluation, a free-trade zone and the light-export lines opened.

The foreign exchange that devaluation earns is the second leak. It is sterilised (7-8% of GDP a year in 1964-65) and piles up as reserves
(46% of GDP by 1972). Korea spent its foreign exchange, and borrowed more, on machinery and inputs.

## 2. The engine's decade (1963-72, normal rain, shocks off)

| | package (a) | (a) + 35% devaluation 1964 | Korea | Taiwan | Malaysia | Sri Lanka | India | Real Kerala |
|---|---|---|---|---|---|---|---|---|
| Real growth, % a year | 4.5 | 3.5 | 10.2 | 10.3 | 7.7 | 4.4 | 3.8 | about 3.3 (1960-70) |
| Investment, % of GDP (end) | 19.6 | 24.1 | 24.7 (to nearly 30 in 1969) | 24.6 | 16.8-20.2 | 16.5 | 17.2 | n/a |
| ICOR (investment over output gained) | 5.7 | 8.5 | about 2.4 | about 2.4 | about 2.4 | about 3.8 | about 4.5 | n/a |
| Exports, % of GDP (1972) | 19 | 24 | about 10 (1969), 20 (early 1970s) | n/a | n/a | n/a | n/a | n/a |
| Manufactures, share of exports (1972) | 10% | 9% | most | most | 5 → 7% (1961-70) | small | n/a | small |
| Manufacturing, % of output | 7 → 8 (modern; gross output) | 7 → 8 | 12.1 (1960) → 17.5 (1970) | 19.1 → 29.2 | 12.2 (1970) | 16.5 (1970) | 14.8 (1970) | 12.2 of NSDP (1970) |
| Reserves | 12.9 months; 19% of GDP | 24 months; 46% of GDP | 3.4 months | 5.3 months | n/a | 1.4 months | 4.6 months | n/a |
| Current account | about balanced | surplus 5-8% of GDP (1964-65) | deficits 1965-69, borrowed | n/a | n/a | n/a | n/a | n/a |
| Unemployment, 1972 | 8.4% | 11.8% | n/a | n/a | n/a | n/a | n/a | n/a |
| TFP growth a year | 1.2% (whole economy) | 1.3% | manufacturing about 3% (1966-90, Young) | n/a | n/a | n/a | n/a | n/a |

Notes on the table:
- Comparator growth, investment and reserves are means for 1966-71 (Malaysia 1966-73), from Hydrogen round 10 as kept in `GROWTH-2.md`.
- ICOR is investment over growth.
- Manufacturing shares are from `research/data/manufacturing_pct_gdp_comparators_1960_1990.csv`.
- Korea's exports and investment are from Irwin (NBER w29299), and its TFP from Young (1995).
- The engine's "modern manufacturing" share excludes cashew, coir and other traditional processing, which real accounts count as
  manufacturing.

**What the engine looks like:** Ceylon and India in the 1960s, a tree-crop exporter with a welfare state and a home-market industry. That
is a fair picture of real Kerala, which grew about 3.3%. The engine is not wrong to give this. It simply has no road to the Korean
outcome even when policy asks for one.

## 3. What binds in the engine (each issue classed: bug, engine fault or policy, with its lever)

**F1. Manufacturing is demand-bound (engine fault: structure).**
- Modern manufacturing utilisation is 0.56 in 1963 and 0.72 in 1972, under the firms' 0.80 target. The utilisation term of the investment
  pull (`alpha_util` x (u − 0.80)) is negative, so factories do not expand.
- **Tests:**
  - `invest.scale` 2: investment +2 points of GDP, growth 4.4% (no change), ICOR 5.8.
  - Moving the Plan's port and half its hydro allocation to public factories: growth 4.5% (no change), and manufacturing utilisation falls
    to 0.52. The new plant stands idle.
  - Doubling the productivity ceilings (`tfp.gmax_*`, `tfp.front_growth`): TFP growth +0.04 points, growth unchanged.
- Supply-side pushes do nothing while home demand is the limit.

**F2. The export channel for manufactures is too narrow to matter (engine fault).**
- Only the nine `BOOK` recipes have an export pull or pioneers. Gloves (`latex_glove_line`), consumer electronics (`keltron_consumer_elec`)
  and chip assembly (`penang_osat_pkg`) are not book rows, so opening them only lets them export a fixed CET share of output they cannot
  sell at home.
- Export orders are capped at capacity *added above the 1962 base* (`world::book_orders_split`: `orders.min(dk x u0)`). Export capacity
  therefore depends on plant that home demand built first. Under devaluation home demand falls, less plant is added, and book orders
  **fall** from 10,448 to 3,377 over the decade.
- Pioneers: zero in every run. A pioneer needs a book recipe with no plant at all. The light lines either have some 1961 plant
  (garments: 22 units a month) or are not book rows.
- **Test:** opening garments, gloves, electronics and chip assembly from 1964 with the free-trade zone, with and without the 35%
  devaluation. They produce 7.8 units a month of gloves and 0.6 of electronics by 1972, against GDP of about 9,000 a month. Growth is 4.5%
  and 3.4%.
- Yet margins are there: under devaluation the world price over unit cost in 1966 is 1.49 for garments, 1.47 for gloves and 1.63 for chip
  assembly.
- The FDI pool paid 212 lakh in the whole decade (`fdi.pool_*`), against Malaysia's FDI of 2.4-3.8% of GDP.

**F3. Foreign exchange earned is sterilised, not spent (engine fault, partly policy).**
- Under devaluation the current account swings to a surplus of 5.5-7.5% of GDP (1964-65). The Reserve Bank sterilises 7-8% of GDP a
  year, and reserves rise from 8% to 46% of GDP.
- There is no channel from ample foreign exchange to more imported machinery, inputs or credit. Imports follow demand
  (`struct_import`), and demand is what is short.
- Real economies of the time were mostly foreign-exchange bound (the two-gap model). Korea ran current-account deficits in 1965-69 and
  financed them by borrowing. Kerala in the engine is in the other regime, short of demand, so devaluation adds its contraction and none
  of its relief.
- Policy part: the sterilisation share and the surplus card (A19's 7.5-month halt card) are levers. The missing part is an absorption
  rule.

**F4. Nearly half of company investment goes where it adds little (allocation; one suspected bug).**
- Of 161,000 lakh of company capex in 1963-72, the power board (`kseb_power`) takes 25.6% and the Port Trust 20.8%. Modern manufacturing
  takes 8.8%.
- **Suspected bug:** the Port Trust's plant *falls* from 655 to 515 units while it spends 33,500 lakh. At its capital per unit (about 30
  lakh) that money should have added about 870 units. To trace: where Plan "ports" projects (`plan::CLASSES`, recipe `port_cochin_ops`)
  land, and whether they are mothballed or auctioned.
- The infrastructure dividend (`plan::infra_mults`) is a level gain of a few per cent, which is plausible.

**F5. Factories lose months to input shortages despite ample reserves (engine fault; to trace).**
- Recipes losing output to a missing input, in months a year, steady over the decade:
  - fish trawlers and prawns, short of cold-chain storage: 8-11 months;
  - textile mills, short of petrochemicals: 6-8;
  - the smelter, short of bauxite: 6-9;
  - fertiliser, short of crude: 6-9;
  - cement, short of coal: 6;
  - transformers and metal fabrication, short of aluminium: 3-8.
- These inputs are importable and the licence is not binding (`fx_floor_binding` 0). The likely causes are imports landing a month after
  production (D-159's note) with thin input stocks, and the cold-chain plant never being expanded (a demand-led recipe that nobody
  orders).

**F6. Devaluation contracts (realistic on this export base).**
- Real wage income falls 15% in 1964-65 (pass-through to prices), and home demand and rice output fall.
- Export volume rises only about 3%. Three-quarters of exports are tree crops with 4-5 year gestation (supply-led) or price makers (cashew
  and coir: a cheaper rupee lowers their world price).
- This is the Krugman-Taylor "contractionary devaluation", and close to India in 1966. Korea's 1964-65 devaluation worked because what it
  sold was elastic light manufactures, and because exporters were shielded on inputs and credit (section 4, M3).
- Classed as not a fault. The faults are F2 and F3, which leave nothing elastic to sell.

**F7. Household saving does not respond to interest rates (missing mechanism).**
- Household saving is a buffer stock: spending falls when wealth is under 12 x λ months of income (`econ-households::demand`). Deposit
  rates move only the portfolio mix, not how much is saved.
- Korea's 1965 reform doubled the deposit ceiling from 15% to 30%. Time deposits rose from 2% of GDP (1964) to 21% (1969), and investment
  from 15% to nearly 30%.
- Not binding today, since finance is ample (F1). It becomes binding once demand is fixed.

**F8. Productivity growth is small and comes mostly from outside policy (follows from F1-F2).**
- TFP growth is 1.2% a year. The export-learning term (`tfp_beta_lbd` x export share) has little to work on because manufactured exports
  are tiny.
- Young (1995) finds most East Asian growth was capital and labour accumulation, and Korean manufacturing TFP was about 3% a year. That
  accumulation was productive because the plant ran full on export orders.

## 4. What the fast growers had and the engine lacks (each a mechanism behind a lever, off by default, opened at a Plan halt)

| # | Mechanism | Real precedent | In the engine now | Proposed |
|---|---|---|---|---|
| M1 | **Export pull for every tradable manufacturing recipe**, with export supply not tied to home-built plant, and pioneers that fire where a margin exists | Korea, Taiwan: 40% a year export growth from tiny bases, by firms set up to export | 9 book rows, orders capped at plant above 1962, no pioneer has ever fired | Widen `BOOK` to every exportable manufactures recipe (gloves, electronics, OSAT, pharma, auto parts, and D47's five); let export-pulled plant be ordered on the export margin alone; a pioneer may join a line that has some old plant. Classed engine fault (F2). |
| M2 | **Absorption rule** for surplus foreign exchange | Korea's deficits 1965-69; import liberalisation as reserves rose (1967 negative list) | sterilise; the A19 surplus card asks the user | Lever `fx.absorb_on`: reserves above a target cover → (a) automatic import liberalisation of machinery and inputs, (b) less sterilisation, letting credit expand, (c) the Plan's foreign-exchange share raised. Classed engine fault (F3). |
| M3 | **Exporters' input and credit regime** | Duty-free inputs, wastage allowances (1965), export credit at 6.5% when loans cost 26% | bonded licence and duty-free inputs in the FTZ (D-119); export subsidy (D46); development bank | Lever `credit.export_rate`: a preferential rate on loans for export orders, paid by the Treasury or the Reserve Bank as a subsidy on the ledger; wastage allowance as duty-free input share above need. |
| M4 | **Interest-rate reform and saving** | Korea 1965: deposits 15% → 30%, time deposits 2% → 21% of GDP | buffer-stock saving with no rate term | Lever `hh.saving_rate_elast`: the wealth target λ rises with the real deposit rate; deposits draw from gold and chitty. |
| M5 | **Firms' expectations of growth** | Planned "export targets", firms building ahead of demand | `firms.trend_growth_annual` (D-95), capped at 1.5x utilisation | Check its value: with M1 it may suffice; else link it to the export order book. |
| M6 | **Stronger learning from exporting** | Korean manufacturing TFP about 3% a year | `tfp.lbd_scale` on the export share | After M1, recalibrate so a sector exporting half its output gains 1-2 points of TFP a year. |
| M7 | **FDI at Malaysian scale** | Malaysia's FDI 2.4-3.8% of GDP; Penang 1971 | FDI pool about 21 lakh a year | Lever `fdi.pool_scale` for the 1970s FTZ years (Malaysia option). |
| M8 | **New labour-intensive lines** | Korea's wigs, footwear, plastics | D47 approved, not built | Build D47 after M1, so its lines get the export pull. |

Two faults to trace before any of these: **F4** (Port Trust capex not adding plant) and **F5** (input shortages with ample reserves). Each
may be a bug, and either can cost growth on its own.

## 5. What to expect (a judgement, not a run)

- M1 to M3 together open the Korean road as an option. If the build is right, a package that devalues, opens the light lines and runs
  the input and credit regime should show manufactured exports growing 25-40% a year from about 1965.
- Plant should then run near its target, the ICOR should fall towards 3, and growth should rise towards 6-8%. Reserves should be spent,
  not hoarded.
- Without the policy levers (packages as set), the engine should still give its present 4-4.5%. That is the Ceylon and India road, which
  real Kerala took.
- Kerala's own constraints stay in force: little land, strong unions with wages that rise early (`labour.*`), the remittance-driven
  Gulf boom, and the Malaysian rival. These should cap how far the Korean road can go, as Malaysia's did.

## 6. Proposed order (for the user)

1. Trace F4 and F5 (fix if bugs; inline, small).
2. **D48 design: an export-led manufacturing road** (M1, M2, M3, with M6's recalibration). Claude writes it in the main session; Neon
   reviews it; one worker builds it. Every part is behind a lever and off by default.
3. Build D47 on top (its lines become book rows).
4. M4 (saving and interest reform) and M7 (FDI scale) as a second pass, since they bind only once demand is fixed.
5. Rerun the policy probe (section 6D of the look-ahead) with the Korean road open, as section 6E.

## Sources

- Comparators 1966-71 (growth, investment, reserves, FDI): Hydrogen round 10, in `collab/core-v3/GROWTH-2.md`.
- Manufacturing shares: `research/data/manufacturing_pct_gdp_comparators_1960_1990.csv` (WDI, Bank of Korea, DGBAS, Kerala Economic
  Review).
- Korea's 1965 interest reform, time deposits, investment, exports as a share of GDP, and current-account deficits 1965-69: D. Irwin,
  "From Hermit Kingdom to Miracle on the Han", NBER w29299 (https://www.nber.org/papers/w29299); Econlib summary
  (https://www.econlib.org/doug-irwin-on-the-korean-miracle/); NBER chapter c9034 (https://www.nber.org/chapters/c9034.pdf).
- Korea's export incentives (preferential credit, wastage allowances 1965, duty-free inputs, local L/Cs): NBER c4066
  (https://nber.org/chapters/c4066.pdf); World Bank SWP 249
  (https://documents1.worldbank.org/curated/en/346251468739299894/pdf/Koreas-exerience-with-export-led-industrial-development.pdf);
  KDI K-Developedia (https://kdevelopedia.org/Development-Overview/all/export-promotion--38.do).
- Accumulation and TFP: A. Young, "The Tyranny of Numbers", QJE 110(3), 1995; NBER w4680 (https://www.nber.org/papers/w4680). The
  Korean manufacturing TFP figure (3.0% a year, 1966-90) is from a secondary review; check the original table before citing it on a page.
- Malaysia's export shares: `sim/design/D47-asian-export-recipes.md` section 1.
