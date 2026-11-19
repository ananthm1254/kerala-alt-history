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
