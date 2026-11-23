# Malaysia's 1960s-70s policies against the engine (exploration, 2026-11-23)

**Not canon; exploration only.** Source: a Gemini conversation the user had, https://share.gemini.google/lcPMJc5D0eA3. Raw text is in
`gemini/raw/malaysia-policy.txt`. Its facts are Gemini's and are not checked here; check one only if a decision rests on it.

**User's frame:** Malaysia is Kerala's rival and growth benchmark. Kerala would struggle to draw much foreign investment into industry at first
(strong unions, the labour climate), but that can change later.

Each item is classed as the user asked:
- **Policy:** the engine can already take it as a dated lever.
- **Engine fault:** the mechanism is missing, so the policy could not matter yet.
- **Not applicable:** no Kerala analogue worth building.

| Malaysian policy | Kerala analogue | Engine now | Class |
|---|---|---|---|
| FELDA land settlement and the switch from rubber to oil palm | Kerala's hill land is small, and most frontier is forest; the nearer analogue is replanting grants (rubber, coconut) and a modest oil-palm or rubber push in the eastern hills (real Kerala: the Rubber Board's replanting subsidy; Oil Palm India, 1977) | The crop core has plantation models and coconut planting levers (`crop.coconut.plant_ha`); I found no lever for replanting grants or a switch between crops | **Engine fault (small):** a replanting or crop-switch lever on the crop core |
| EPF: compulsory payroll savings invested in government bonds | A Kerala provident fund (real India had the EPF Act 1952; the kingdom's own scheme is a canon question) | Nothing | **Engine fault:** belongs in banking F6 (Plan finance) as a funding source, and in F2 (saving). Cheap to add there |
| Muda-style irrigation and double cropping with high-yield rice | Kerala's Kuttanad and Palakkad paddy, the Malampuzha and Peechi schemes | `infra.irrig.*` exists in the infrastructure core | **Policy:** the Plan's irrigation spending; check that it reaches double cropping and yield in the crop core |
| Pioneer Industries Ordinance (1958) and Investment Incentives Act (1968): tax holidays tied to exports and jobs | Tax holidays and export incentives for new firms | `export.subsidy` (V3-91) and `import.tariff` exist; FDI is a fixed dated amount (`fdi.lakh_pa`) that responds to nothing | **Engine fault:** FDI is set by hand. It needs a supply of FDI that responds to incentives, the labour climate, power and ports, wages and the exchange rate. This is where Kerala's union disadvantage should show, and where it can change later |
| Free Trade Zones (1971): duty-free, 100% foreign-owned, union curbs inside the zone | A Cochin export zone | `works.epz_export_lakh` (V3-88) adds a fixed export line | **Engine fault, the same as above:** the zone should draw FDI through the FDI mechanism, not as a fixed line. Curbing unions in a zone is a **policy** with a political cost (the labour and politics cores) |
| The electronics wave (the "Eight Samurai", 1972-75) | A later IT or electronics push | Sector 12 (IT) exists but has no workers at the cutover | Later; the post-2000 tech catch-up plan |
| NEP: redistribution through growth, equity targets for a group, quotas in education and jobs | Kerala's communal reservations (already in Travancore since 1936); land reform is Kerala's main redistribution | The society, land and education cores | **Policy and canon**, not a new mechanism. The Malaysian lesson worth keeping is the cost: quotas and licensing lowered domestic private investment and sent skilled people abroad |
| ICA (1975): licences on domestic firms tied to equity and hiring quotas | Industrial licensing (real India's licence raj) | `statecap` counts licence rents | **Policy:** a licensing-burden lever with a cost to private investment would fit when needed |
| State trust agencies buying foreign plantations (PERNAS, PNB; the 1981 Guthrie raid) | Buying out British estates (Harrisons, Malayalam Plantations, Kannan Devan; real Kerala's estates passed to Indian owners in the 1970s) | `fdi.repat` remits profit on a stock that starts at zero. I did not find the British estates' profit outflow modelled as foreign ownership | **Engine fault (needs a check):** foreign ownership of the estates, with its profit remittances, and a buy-out lever (a cost to the budget, less profit sent abroad) |
| PETRONAS (1974): oil rents | Kerala has no oil. Its mineral sands at Chavara are small. Its windfall is the Gulf remittance boom | Migration and remittances are deferred to before 1970 | Not applicable as oil; the Gulf boom plays this role |
| A competitive exchange rate and low inflation | The peg and devaluation | The `rer`, `dev` and `rbk` cores | **Policy:** already levers |

## What to take

1. **FDI that responds to the climate.** This is the most useful item and the one most tied to the user's point.
   - Today FDI is a hand-set amount.
   - A mechanism would make the inflow depend on: tax holidays and export incentives; a zone; the labour climate (the labour core's militancy
     reputation, which already drags capacity and drives capital flight); power and port capacity; wages relative to rivals; the exchange rate.
   - The FDI stock would raise productivity through the existing catch-up term (`growth.alpha_fdi`) and would remit profits.
   - Kerala would then draw little FDI in the 1960s because of its unions, and more if a government chose zones, industrial-relations law
     or incentives. It would pay the political cost of those choices.
2. **A provident fund**, inside banking F6: a payroll levy invested in government bonds, as a non-inflationary source for the Plan.
3. **Foreign ownership of the plantations, and a buy-out lever** (check first what the engine already does with estate profits).
4. **Replanting and crop-switch grants** on the crop core: small.

Items 2 and 4 are small and can go into the banking stages and the builds file without outside help. Item 1 is a real design job, and Neon would
help.

## Prompt C for Neon (if the user wants it)

> I am building a monthly stock-flow-consistent simulation of an independent Kerala from 1962 (about 23 million people, its own currency pegged
> to the rupee, 13 sectors, strong and politically active labour unions, a Five-Year Plan, and an export processing zone at Cochin as a
> possible policy). Foreign direct investment is now a hand-set inflow. Design a mechanism in which FDI into each sector responds to:
> - policy: tax holidays (the Pioneer Industries Ordinance, the Investment Incentives Act), export incentives, free trade zones (with or
>   without union curbs inside them), equity and licensing rules (Malaysia's ICA), and the exchange rate;
> - conditions: the labour climate (strike days, a militancy reputation), power and port capacity, wages and productivity relative to
>   competing sites (Malaysia, Singapore, Taiwan, Korea, Ceylon, India), political stability, and the existing FDI stock (agglomeration).
>
> Use the 1960s-80s experience of Malaysia (Penang's Bayan Lepas zone and the 1972-75 semiconductor firms), Singapore, Taiwan's Kaohsiung zone,
> Korea's Masan zone, Ceylon's 1978 zone, and India's Kandla zone. Give the equations, parameter ranges from the literature (cite them),
> calibration so that the 1961 baseline is unchanged (FDI near zero), the lags, profit remittance and reinvestment, technology spillovers to
> domestic firms, and failure modes:
> - enclaves with few local links;
> - footloose plants leaving when wages rise;
> - tax competition.
>
> Also cover two smaller items:
> 1. A government buy-out of foreign-owned plantations (the British estates): cost, financing, profit remittances saved, management risk.
> 2. A compulsory provident fund invested in government bonds: payroll rates, the saving effect against crowding out, and its use for Plan
>    finance.
>
> Give a levers table with realistic ranges and when a government of the period could plausibly set each, and the expected range of outcomes
> (FDI/GDP, manufactured exports, jobs) with the time lags. Also say what would show the model overstates the effect.

## Checked and designed (2026-11-23; the user asked for the small items to be done)

Prompt C goes to Neon (user). The small items, checked against the code:

1. **Replanting and new-planting grants: engine fault (small), build after F1.**
   - **Check.** The vintage plantation model (`world/kits/vintage.py`) already has a replanting subsidy: `Spec.sub_from`, `sub_to` and
     `sub_ha_yr`, which fell the oldest cohorts and replant them, in both the price-response and the reference stocks. v3 does not expose
     it as a lever, and has no extra new-planting lever. Coconut has `crop.coconut.plant_ha`.
   - **Build.**
     - Dated levers `crop.pl.<rubber|tea|coffee>.replant_ha` and `.newplant_ha` (ha a year, default 0), applied each month in `crop_core`
       to the model's stocks, as the existing subsidy is.
     - `crop.pl.grant_per_ha` (Rs a hectare, by crop; ESTIMATE from the Rubber Board's replanting subsidy, about Rs 1,000 a hectare in the
       1960s, GUESS) gives the cost.
     - The cost is paid government to households, added to `m["transfers"]` after `fiscal.plan`, as `hazard_core` does.
   - **Off path.** Bit-identical at 0. Oil palm is not a crop in the model; adding it is a later build if the user wants an oil-palm push.
2. **Foreign ownership of the estates, and a buy-out: engine fault, build after F1.**
   - **The old World engine (checked at the user's question).**
     - It holds foreign ownership in two places:
       - the company register: `foreign_sterling` owners, whose dividends are published in `finance.companies`;
       - the prod layer's split of operating surplus by owner type: household, group, state, foreign, co-operative (`prod.dist`).
     - Neither posts money abroad:
       - the register's dividends are read only for the share of investment that is financed (`firms_agent`);
       - the households engine uses the owner split only to place household surplus across divisions and classes. These are shares;
         `econ` keeps the totals.
     - I found no profit outflow among the World engine's balance-of-payments posts (`econ_m`), so the foreign share decided who in
       Kerala got the income, not whether it left. This was traced by search, not by a run.
     - v3 ported neither.
   - **Check.** All plantation profit goes to Kerala households as drawings. Nothing is remitted abroad, and `fdi.repat` acts only on new FDI
     (its stock starts at 0). The 1961 calibration of incomes and the balance of payments matches the data, so the real remittances of the
     British estates are folded into the calibrated flows.
   - **Build (neutral by construction).** Model only the change from the cutover ownership:
     - `estate.foreign_share` by crop, a dated lever. The cutover values come from the World engine's firms run
       (`runs/firms-1938-1947-s1938/sectors.json`, the 1947 capital by owner): European owners held 0.50 of the tea and coffee estates'
       capital and 0.22 of rubber. Carry them to 1961 unchanged, an ASSUMPTION; Indian buyers took over some sterling estates in the 1950s.
     - A buy-out lowers it.
     - The government pays `estate.price_mult` (GUESS 5) x the share's annual profit abroad, in foreign exchange, funded by the budget.
     - Thereafter it receives that profit share as non-tax revenue, instead of it leaving the country.
     - The receipt is the difference (cutover share - current share) x plantation profit x `estate.payout`.
     - `estate.mgmt_penalty` (default 0) lets a yield loss under state management be set.
     - If the share rises (new foreign estates), the extra profit flows out.
   - **Off path.** With `estate.on` 0 nothing moves.
3. **Provident fund: engine fault, goes into banking F6** (Plan finance).
   - A payroll levy on formal wages (`pf.rate`, employer and employee, dated, default 0 unless the user sets the kingdom's own scheme)
     invested in government bonds: a liability of the government, an asset of households.
   - It lowers the Plan's other borrowing.
   - In F2 it raises measured household saving by the part that is not offset (`pf.offset`, Neon range to come).
   - Recorded in the F6 row of `gemini/NEON-ROUND11.md`'s build plan.

## Update (2026-11-23): foreign ownership for every sector (user)

The user asked to bring foreign ownership back, noting that it matters for other industries too. Canon, recorded in `state/decisions.md`
on main: the European-owned estates pass to Kerala domestic groups during the year runs, with the date and form decided at a halt.

**The 1947 register by sector** (`runs/firms-1938-1947-s1938/sectors.json`, share of capital). "Outside" means Indian owners from outside
Kerala, who are foreign to the kingdom after 1947.

| Sector | European | Outside (India) | Mission |
|---|---|---|---|
| plantations (tea, coffee) | 0.50 | - | - |
| rubber | 0.22 | - | - |
| railways | 0.36 | - | - |
| coir | 0.13 | - | - |
| minerals | 0.15 | - | - |
| food and oil | 0.09 | 0.06 | - |
| textiles | 0.06 | 0.08 | - |
| engineering | 0.05 | 0.03 | - |
| chemicals and metals | - | 0.37 | - |
| cashew | - | 0.08 | - |
| tiles | - | 0.04 | 0.23 (Basel Mission) |

The harbour, power and finance were wholly state-owned.

**Design: one ownership layer, replacing the estate-only item 2 above.**
- **Owners.** The share of each v3 sector's operating surplus owned abroad, by owner: European, India and new FDI.
  - Map the register's sectors onto the 13 v3 sectors by capital weight.
  - Carry the 1947 shares to 1961, an ASSUMPTION.
  - The mission share is treated as domestic. The Basel Mission's tile works passed to the Commonwealth Trust, Indian-registered.
- **Profit outflow.** Each month the foreign-owned share of surplus x `own.payout` leaves:
  - the European share to the rest of the world, kind `transfer:profit_abroad`;
  - the India share through the India settlement, which is still a balance-of-payments outflow.
- **Neutrality.** The cutover outflow is folded into the calibrated 1961 flows, as in item 2. Only the change in shares, and the profit on new
  FDI, moves money, so the cutover month is unchanged.
- **Levers.**
  - `own.foreign_share.<sector>` and `own.india_share.<sector>`, dated.
  - A sale: `own.sale` (sector, owner, share, date, price multiple, buyer: domestic groups or the state).
    - Domestic groups pay out of firm deposits, which can draw bank credit after F3.
    - The state pays from the budget.
    - In both cases the payment leaves in foreign exchange.
  - `own.cap` with a date: a dilution rule, like the old engine's `rule_foreign_ownership_dilution` (India's FERA 1973 band). Foreign
    owners above the cap sell the excess to domestic groups.
- **Where new FDI goes.** New FDI (`fdi.lakh_pa` now, the Prompt C mechanism later) adds to the foreign share of its sector. This replaces the
  separate `fdi_stock` repatriation, so there is one profit outflow.
- **Build order.** After F1 lands. The Prompt C FDI design will plug into this layer.

## Built (2026-11-23): plantation grants and the ownership layer (V3-239 to V3-244)

Switches `crop.pl.grants.on` and `own.on`, default 1; at 0 each is bit-identical to d38f482b (GDP, CPI, cover compared with == over 60 months, plain and
shocks seed 7), and with both on and no lever set the path is also identical (both do nothing until a lever moves). Code: `core_v3/ownership.py` (the layer),
`crop_core.py` (`grants`, `pay_grants`, hooked after `fiscal.plan`), `finance.py` (one call in `pre`, one extend in `post`, the allowance F), tests in
`tests/test_core_v3_ownership.py`. Assumptions V3-239 to V3-244. What was built against the design:
- Grants: as designed (`crop.pl.<crop>.replant_ha`, `.newplant_ha`, `.grant_per_ha`). Replanting is bounded by the old area (the 1961 rubber seed is young), so
  it lifts output little; new planting is the lever that moves area.
- Ownership: replaces the estate-only item 2. `estate.mgmt_penalty` was not built (dropped). New FDI is reported by sector beside the register shares, not added to
  them, so the one `fdi.repat` outflow is unchanged (V3-242).
- The 1947 shares mapped to the 13 sectors: plantations 0.4385 European; coconut_coir 0.1332; forestry_mining 0.1494 (and 0.0035 Indian); other_traditional 0.0341
  (0.0622); modern_mfg 0.0319 (0.1665); trade_transport_tourism 0.0564 (the register's railways and harbour 0.282, scaled 0.2, GUESS); cashew 0.0788 Indian.

Scenario (seed 1962, shocks off, 120 months): the whole European plantation share sold 1965-01 at a price multiple of 5. Cover is the December 12-month cover;
GDP the year's sum, Rs lakh; the profit outflow is the year's net European plus FDI profit abroad (negative = profit kept at home).

| Year | Cover none | Cover domestic | Cover state | GDP none | GDP domestic | GDP state | Outflow none | Outflow domestic | Outflow state (receipt) |
|---|---|---|---|---|---|---|---|---|---|
| 1964 | 2.93 | 2.93 | 2.93 | 87,893 | 87,893 | 87,893 | 2.9 | 2.9 | 2.9 |
| 1965 | 2.52 | 1.54 | 1.68 | 95,265 | 96,250 | 96,249 | 8.8 | -1,501 | 8.8 (1,510) |
| 1966 | 2.51 | 2.18 | 1.38 | 100,331 | 102,026 | 104,005 | 14.3 | -1,143 | 14.3 (1,176) |
| 1967 | 2.41 | 1.94 | 1.82 | 103,806 | 105,494 | 109,660 | 19.4 | -613 | 19.4 (588) |
| 1968 | 1.60 | 2.31 | 1.70 | 109,528 | 109,922 | 112,430 | 24.1 | -147 | 24.1 (107) |
| 1969 | 1.90 | 2.44 | 1.53 | 117,377 | 116,212 | 115,971 | 28.4 | -15 | 28.4 (1) |
| 1970 | 1.31 | 2.16 | 1.37 | 129,637 | 128,221 | 130,336 | 32.3 | -17 | 32.3 (18) |
| 1971 | 1.37 | 1.85 | 1.18 | 148,298 | 146,781 | 153,968 | 36.0 | -62 | 36.0 (82) |

The price is Rs 7,852 lakh over 1965 (12 instalments), about 8 percent of that year's GDP, which takes the cover from 2.5 to 1.5 in the sale year. The plantation
surplus in the default path shrinks (wages outrun prices), so by 1969 the retained profit is about nothing: the price multiple is taken on the sale-month profit.
GDP differences after 1966 are mostly the licensing and devaluation feedback of the cover rule, not the layer itself.
