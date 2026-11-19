# Pilot 1959, every new engine in shadow (2026-11-19, not canon)

Command (from `sim/`): `python tools/pilot_run.py backtests/pilot-1959-shadow/off.json 1959 off`. Autonomous, from the approved end-1958 World
(`world-1958-01_1958-12-steer-s1958/world_approved`), every link off (9999), after the `fx_prices` and `B-import-rules` fixes (commit
bcfad06d). Branch `claude/brave-rubin-22qp6n`: none of `adv/1959-spending`'s 1959 steering (Plan spending, budget pins, the Soviet
credit) is in this run, so its canon numbers are not the 1959 batch's.

**Run:** 12.9 s, no error, no halt, no fork. 19 shadow engines report monthly indicators (`shadow_ind`). The canon side is unchanged
(links off); CPI Dec 1959 424.0 (1939 = 100), the Kerala rupee at par (21 US cents, 1 INR).

The links inside canon engines (C1 consumption in `households`, K3 finance links, K7 health links, K8 small links) do not appear in
`shadow_ind`: they are off and have no shadow series of their own. `prod`, `research` and the D17 world engines publish yearly or in
channels, not monthly indicators.

## Shadow engines, January -> December 1959
| Engine | Indicator | Jan | Dec | Reading |
|---|---|---|---|---|
| abroad (K2) | emigrants, thousand | 375.7 | 371.5 | Ceylon and Malaya stocks shrinking (A-K2 access steps) |
| | of which Gulf, thousand | 2.1 | 3.4 | |
| | remittances, Rs lakh a month | 95.9 | 100.7 | |
| | NRI deposits, Rs lakh | 14.4 | 176.9 | **check 1** |
| abkari (C2) | revenue, Rs lakh a month | 39.9 | 36.7 | about Rs 460 lakh a year (as world-state notes); drifts down 8% |
| | tappers, thousand | 36.5 | 33.7 | monsoon dip June-July (28.9) and recovery |
| distribution (D1) | ration offtake share | 0.60 | 0.585 | lean-season rise 4.5%; the import cap never binds |
| education (D24) | literacy 15+, % | 63.7 | 64.3 | |
| environment (X2) | forest share | 0.294 | 0.292 | 8.3 km² lost by December |
| fisheries (X1) | landings, t a month | 21,987 | 22,146 | 20 mechanised boats; prawn exports flat at the cold-chain cap |
| infra (I1) | firm power, MW | 79.5 | 89.6 | demand 64.5 to 68.6 MW, no shortfall; one project building |
| justice (J1) | recorded crime per lakh | 167 | 155 | 1-2 custodial deaths, one force event; court delay 1.5 years |
| land (K1) | at-will share | 0.2245 | 0.2248 | about 140 evictions a month; no purchase, no tribunal (no act yet) |
| society_v2 (K4) | public posts ratio, dalit | 0.0 | 0.79 | **check 2** |
| sport_talent (K9) | medals | 0 | 0 | |
| trade (T1) | current account, Rs lakh a month | -107 | +187 | seasonal (export season); re-exports 0 (India's wedge 0) |
| worlddelta (D17) | population above the real record | 2.71 m | 3.15 m | **check 3**: the real series is flat |

## To check before any live date
1. **K2 NRI deposits start from zero in January 1959** and rise by about Rs 15 lakh a month (a quarter of formal remittances, A-K2-13).
   The stock has no opening value, so the indicator is a 1959 cumulation, not a balance. Indicator only (KR-U10), but it needs an opening
   stock or a relabel.
2. **K4's public-posts ratios are 0 in January** and about 0.78 (dalit) and 0.60 (Muslim) from February: the first month is not filled.
   An opening fault, shadow only.
3. **D17's population gap grows by 0.44 million in one year** (2.71 m to 3.15 m), and the canon population rises by the same amount
   (21.495 m to 21.938 m, +0.444 m, about 2.1%). So the real-record side of the comparison is flat through 1959 (held between censuses or
   not interpolated). This is a fault in `worlddelta`'s comparison series, not a divergence of alternate Kerala's growth.
4. Abkari revenue drifting down 8% over the year with tappers back near January's level: check against the excise head before C2's
   revenue link is dated.

# Link check and all-links experiment, 1959-61 (2026-11-19, not canon)
User: "run once with engine connections and link everything which can be turned on", after checking that the links are proper.
Files: `off.json` (links off, 1959-61; its 1959 is the run above), `all.json` (every switch on from 1959-01), `links_check.txt` (the
one-link tables). Tools: `tools/pilot_run.py ... all` (`PILOT_EXACT` for one or a few levers), `tools/onelink_table.py`.

## What the check found and fixed
- **Two dead links, fixed (commit f6a3f92f).** `abroad.links.remittance` (econ_m) and `distribution.links.ration_qty` (agriculture) read
  the lag store, which the World fills only for channels some engine declares as `~path`. Neither was declared, so both did nothing
  when live. Now declared; they act from 1959-02 and 1959-03. `tests/test_link_reads.py` scans every lagged link read and fails on an
  undeclared one.
- **Production cannot go live (not fixed: a build).** Its four switches `prod.live.index_to_econ_m`, `retire_trend_add`,
  `labour_tiers` and `investment_posts` are in `params/prod/prod.yaml` but no code reads them (D20 "Going live (later, a separate
  approval)" was never built). So the D23 links into production (`hh_demand`, `skills`, `location`, `taluk_pop`, research `prod_z` and
  `prod_adapt`) change only the shadow production engine. `pilot_run.py all` now sets them too, to no effect.
- **Chains.** `links.labour_div` acts only through `links.migration_pull` (division unemployment feeds the migration pull): alone it
  moves nothing; with it, migration flows move from 1960-02.
- **Switches with no reader** (on or off, nothing changes): `education.child_mortality`, `environment.proposals`,
  `fisheries.proposals`, `infra.air`, `infra.network`, `k8.foreign_dependence`, `trade.border` (the foreign reader is not built),
  `sport_talent.games`, `.actors_life`, `.proposals`. Most are on the handover's not-built lists.

## Which links act, 1959-61 (one at a time against off)
- **Act from 1959:** finance F1, F2, F6; C1 (`households_v2`); K1 `hh_rent`, `hh_class`, `politics`; K8 `world_price`,
  `capacity_payroll`; K2 `remittance`; D1 `ration_qty`; X1 `econ_output`; X2 `kuttanad`; K7 `poverty`, `staffing`.
- **Act from 1960-61** (January plans, July budgets, yearly engines): C2 `revenue`, `workforce`; F4, F5, F9; D24 `fertility`,
  `graduates_middle`, `payroll_driver`, `society_literacy`; I1 `irrigation`, `plan_heads`, `health_water`; K7 `research`; X2 `flood`;
  research `agri_yield`, `econ_tfp`; D23 `hh_income`.
- **Read but quiet here** (a condition that 1959-61 never meets, or only government `when` channels): every `channels` link; `fx_prices`
  (peg 1.0 throughout); I1 `power` (no shortfall), `import_cap` (never binds); X2 `landslide`; K1 `agri_tenure`, `finance_price`,
  `budget`, `tribunals`, `organisation` (no land act, flat land price); F3, F8; K2 `politics`; K9 `championship`; research `variants`.

## All links on: December figures against links off
| | 1959 off | 1959 all | 1960 off | 1960 all | 1961 off | 1961 all |
|---|---|---|---|---|---|---|
| growth per head | 4.8% | 5.9% | 4.3% | 2.9% | 1.2% | 1.1% |
| CPI (1939 = 100) | 424.0 | 424.0 | 433.2 | 432.7 | 426.7 | 426.3 |
| food share, % | 54.5 | 57.2 | 54.2 | 57.9 | 54.1 | 58.5 |
| household saving, Rs lakh a month | 108 | 88 | 135 | 604 | 146 | 747 |
| deprived, % | 11.2 | 10.9 | 10.6 | 10.4 | 10.4 | 9.9 |
| unemployment, % | 4.5 | 3.8 | 3.9 | 3.6 | 4.1 | 4.0 |
| bank loans, Rs lakh | 2,926 | 2,622 | 3,369 | 2,667 | 3,554 | 2,305 |
| RBK cover, months | 6.9 | 6.0 | 6.0 | 5.4 | 5.1 | 4.6 |
| current account, Rs lakh | -12 | -51 | -229 | -146 | -258 | -131 |
| investment, Rs lakh | 491 | 453 | 568 | 491 | 555 | 467 |
| acts passed (December) | 7 | 7 | 4 | 11 | 2 | 13 |

No error, no halt in three years. Readings, for the one-link pilots before any live date:
1. **Household saving five times higher from 1960** (C1's permanent-income saving, `households_v2` alone gives 146 to 640). About
   Rs 90 crore a year against GDP of about Rs 700 crore: a saving rate far above the 1950s record. The first thing to check in C1.
2. **Bank lending 35% lower by 1961**: F1's rate with C1's slower spending, as the 1959-60 all-links check found (-34%).
3. **Food share +4.4 points**: C1's Alleppey worker base, as noted in world-state.
4. **The legislature passes many more acts from 1960** (K1's `hh_class` and `politics` links alone move it): land grievance driving
   bills. Look at which acts before reading it as behaviour.
5. Growth per head is higher in 1959 and lower in 1960; investment is 8-16% lower throughout. The links compound (the 1959-60 note in
   world-state), so live dates should come one at a time.
