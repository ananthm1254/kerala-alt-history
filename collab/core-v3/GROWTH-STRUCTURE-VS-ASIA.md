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

## 7. Built and measured (2026-12-06, same session)

The user's aim (2026-12-06): "make the engine behave to provide a possibility of these growth paths, not that it needs to in the year run".
So every road is a lever that is off by default; only the bug fix is on.

**F4 was a bug (D-232, V3-373, on from 1963-01).**
- A company project built under a civil or civic archetype (port, grid lines, water, hotels, shops, private schools and hospitals) was
  paid for and added no plant.
- Package (a): growth 4.5% → 5.0%, unemployment in 1972 8.4% → 5.0%, ICOR 5.7 → 5.2, CPI 1.38 → 1.53. Port Trust plant 674 → 941 (was
  falling to 515); power board 728 → 1,534.

**F5 is minor (quirk, not fixed).** The input "bottlenecks" are a month-to-month restocking sawtooth (cement, textiles and the smelter
swing 5-8% around their level). The 0.999 threshold counts every dip. The cost is about 0.1% of GDP.

**The export pull was dormant because of a design limit, not policy.** With D46 alone a line's export investment was `invest_kappa` x pull
x its *existing* plant. Garments, with 3 units of plant and a 43% export return, could add about 0.03 units a month.

**D48 levers (D-233, V3-374), all off by default:**
- `export.fund_gap`: a small line orders its whole gap.
- `export.book_wide`: gloves, chip assembly, consumer electronics, pharmaceuticals and auto components join the export book.
- `credit.export_rate`: preferential export credit, its interest subsidy paid by the Treasury.

**Results, package (a) with the fix, 1963-72.** The light lines (garments, gloves, electronics, chip assembly, pharmaceuticals, auto
parts) are opened from 1964.

| Variant | Growth | ICOR | Exports % GDP | Manufactures % of exports | Garments / gloves / electronics, units a month in 1972 | CPI 1972 | Reserves (months) |
|---|---|---|---|---|---|---|---|
| package (a) | 5.0 | 5.2 | 20 | 12 | 20 / 0 / 0 | 1.53 | 11.5 |
| + lines, FTZ, fund_gap, book_wide | 4.9 | 5.4 | 23 | 20 | 17 / 200 / 2 | 1.38 | 12.4 |
| + export credit at 3% | 4.9 | 5.6 | 24 | 30 | 100 / 267 / 99 | 1.53 | 12.9 |
| + crawl PPP 1.0, access and max growth 0.6 | 4.9 | 5.8 | 25 | 31 | 132 / 247 / 123 | 1.72 | 13.2 |
| + learning from exports x2.5, mfg TFP cap 0.08 | 5.0 | 5.7 | 26 | 32 | 154 / 238 / 144 | 1.69 | 13.2 |
| export credit mix + 15% devaluation | 4.8 | 7.2 | 25 | 28 | 141 / 166 / 104 | 2.30 | 17.6 |
| strongest mix + 20% devaluation | 4.7 | 7.8 | 26 | 28 | 146 / 140 / 89 | 2.72 | 19.0 |

**The road now opens:**
- manufactures reach 30% of exports (Korea's were most of its exports);
- first factories fire;
- new industries start.

**But growth does not rise yet.** The lines plateau at 100-270 units a month (about 2% of GDP; Korea's export manufactures were about 15%
by 1972). Three causes, from month-by-month traces of each line's margin:

1. **The wage-cost squeeze.** Unit cost rises about 17% by 1971 (wages outrun productivity) while the export price is flat, so the export
   return falls under the hurdle. This holds even with the learning term raised (TFP growth 1.3% → 1.5%).
   - Korea held unit labour cost down: productivity in export plants rose about 3% a year, and the won was devalued repeatedly.
   - Missing: TFP that is specific to a line and rises with its cumulative exports (a learning curve), in place of the economy-wide
     bounded rule.
2. **Devaluation turns into inflation.** A 15-35% devaluation lifts CPI to 2.3-2.7 by 1972. With the crawl following prices, the real
   rate gain is gone in about three years.
   - Missing (or a policy): a wage and price pact, or a slower pass-through, as Korea's and Taiwan's tight money gave. The engine has
     `labour.*` and the pass-through levers; test a tripartite pact at the halt.
3. **Lenders' gates for small firms.** The gap is ordered, but the investor pool's own funds, leverage and coverage tests (on thin
   margins) refuse much of it. Korea's export loans came with the letter of credit as collateral.
   - Missing: export orders as collateral (`underwrite` counting a share of the order book's revenue).

Not yet built: M2 (the absorption rule; reserves still 12-19 months) and M4 (interest-elastic saving), as the analysis says. These matter
once (1) to (3) let the lines scale.

**Next (proposed):**
- (1) a learning curve by line;
- (3) order-book collateral;
- then M2;
- each behind a lever, off by default;
- rerun this table.

## 8. The growth goal: what lifted growth to 6.5% (2026-12-06, after Neon answer 2)

Runs: package (a) from the 1962 approved state, 1963-72, one seed (the economy does not vary by seed). Growth is the compound growth of
annual real GDP 1963 to 1972 (earlier tables used a month-to-month figure; this one is on yearly totals).

| Variant (each row adds to the one above) | Growth 1963-72 | 1967-72 | CPI 1972 | Unemployment 1972 | Reserves (months) |
|---|---|---|---|---|---|
| package (a), fixes D-232, D-240 | 4.96 | 5.2 | 1.54 | 5.3 | 11.4 |
| + the D48/D49 export road (`O_x1`) | 5.23 | 5.5 | 1.68 | 5.1 | 12.9 |
| + small-firm pools keep 65% of profit (`firms.pool_payout` 0.35, D-242) | 5.78 | 6.75 | 2.45 | 5.0 | 21.4 |
| + wage pact (`labour.index_scale` 0.6), crawl at the config's pass-through | 6.01 | 6.6 | 2.15 | 4.2 | 20.3 |
| + service overtime (`prod.svc_overtime` 1.18, D-245) | 5.85 | 6.3 | 2.13 | 4.4 | 20.1 |
| + the work-sharing fade (`labour.share_fade`, D-246, engine fault, on from 1963-01) | **6.56** | 7.3 | 1.72 | 3.8 | 19.3 |
| + women's entry to paid work (`labour.women_on`, D-247, default pace and ceiling) | **6.86** | 7.9 | 1.49 | 3.8 | 20.0 |
| + the same at a faster pace and higher ceiling (rate 0.010, cap 0.06) | **6.99** | 8.2 | 1.37 | 3.9 | 20.4 |
| package (a) with the fade only (the slow road) | 5.22 | 5.5 | 1.30 | 6.5 | 11.9 |

Sector growth, best row: rice 3.9, plantations 6.7, coconut 3.8, cashew 11.5, fisheries 7.9, manufacturing 14.0, construction 7.4,
trade and transport 8.1, finance and real estate 2.8, public administration 6.7. Inside Neon's fast band for farming, manufacturing and
trade; below it for construction (11-14) and finance and real estate (5.5-7).

**What did nothing or harm:** the chitty channel (D-243) and house-building (`construction.res_scale` 1.3-1.6) leave growth unchanged;
book-value revaluation of leverage (D-241) has no effect (leverage never binds; the bank's room does); appreciation by the crawl's cover
term (`fx.crawl_cover_k` 0.04-0.15) deflates the economy (growth 3.1-4.5%, reserves rise further); `rbk.sterilise_share` alone has no
effect (its cover trigger is 0); credit growth 25-30% and a 10% Plan raise prices only.

**The binding limit now is labour.** By 1972 every labour division is at 4-5% unemployment; wages then rise about 12% a year and 1972
inflation reaches 25% with a growth dip. Beyond 6.5% the engine needs faster labour productivity (line learning is on; trade scale
economies, M8, are not built) or more workers: women's entry (D-247, built on the user's steer) adds 0.3-0.4 points and cools the 1972 spiral (inflation 25% -> 19-22%).

**Still open:** M2 (import absorption by shortage; reserves stay 19-21 months), Neon's primary K_eff accounting, trade scale TFP,
construction capacity (7.4% against 11-14%), the 1972 wage spiral.

### 8.1 Revisions after Neon answers 3 and 4 and Hydrogen answer 1 (2026-12-06)

| Variant | Growth 1963-72 | CPI 1972 | Trade %/yr | Finance and real estate %/yr |
|---|---|---|---|---|
| Fast road with women's entry at Neon's pace (0.0035, ceiling 0.03), trade-scale productivity 0.2 | **6.96** | 1.57 | 9.0 | 2.9 |
| + traders' input margin 0.08 (cost-neutral) | 6.77 | 1.78 | 9.2 (retail 2.4 -> 4.2) | 2.2 |
| Slow road (fixes only) | 5.23 | 1.30 | 4.9 | 3.5 |

- Service overtime had a sector-index bug; fixed, it does nothing: services are demand-bound, not capacity-bound.
- Retail's capacity is ample (about 900 a month against 620 made in 1972); its price rise is wage cost-push, not shortage.
- The services gap is demand: households' spending does not shift to services as incomes rise, banks' output ignores the loan book, and
  businesses buy no buses, repairs or hotels. Neon answer 4 designs all three (margins by kind of good and source with the border leak;
  FISIM bank output; Working-Leser household shares and business service demand). Not yet built.

### 8.2 Services builds (Neon answer 4) and the payout squeeze (2026-12-06)

| Variant (1963-72) | Growth | CPI 1972 | Banking %/yr | Freight %/yr | Buses %/yr |
|---|---|---|---|---|---|
| Fast road (payout 0.35) | 6.96 | 1.57 | 2.5 | 7.6 | 1.4 |
| + margins by source D-250 | 6.82 | 1.65 | | 8.9 | |
| + bank output D-251 | 6.89 | 1.51 | 15.9 | | |
| + business services and tilt D-252 | 6.92 | 1.62 | | | |
| + all three | 6.72 | 1.68 | 15.9 | 8.9 | 4.2 |
| Slow road + all three | 5.28 | 1.35 | 15.9 | 6.1 | 3.7 |
| Fast road, payout 0.55 | 6.69 | | | | |
| Fast road, no payout cut | 6.04 | 1.13 | | | |

- The services builds lift services (finance and real estate 2.9 -> 4.3%/yr, banking 16%) but cost a little growth: trade and transport are
  labour-intensive and labour binds on the fast road.
- The fast road's forced saving is the payout cut: households' real property income falls by three quarters in 1964 and spending by a
  fifth to 1965. Without it growth is 6.0%. A phased cut, or a household saving channel (bank deposits, provident fund) that funds the
  same investment without the trough, is the better road.
