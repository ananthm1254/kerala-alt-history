# Growth 3 (V3-99 to V3-113)

Build on Growth 2 (GROWTH-2.md), after the user's rule of 2026-11-22: "Not everything needs to built into engines, just if the levers are available based on the yearly simulation those can be modified to reproduce the scenario." Mechanisms are built only where the result must come from the state: the rice price and its anchor, and the physical infrastructure stocks. Aid, devaluation, the Plan's mix and the new taxes are dated levers.

## 1. The rice block (V3-99 to V3-103)

**Diagnosis (traced with `sim/core_v3_out/g3_rice.py`, 1962-71, before).** Rice output 16.0 to 18.8 thousand units a year, demand 19-20, the India leg 3.5 down to 0.17 after the Food Zone closure and statutory rationing, the world-market leg capped at 8% of cutover demand a month (about 0.6 a year, always at its cap), the open price x8 in ten years (1.05 to 8.06), CPI 1,855. It was a **mechanism fault, not only a real consequence**, in three places:
1. The price's flow gap divided demand by capacity x uref (the cutover capacity, ignoring the crop index) plus the India leg **minus the stock gap**. Once the India leg fell and the stock stayed under target, the denominator shrank and the flow term sat at its clip (+0.5) for six years, while the stock term (phi_s) counted the same gap again. No equilibrium existed. (V3-99, `foodp.flow_actual`: demand over the supply that exists: crop, India, smoothed world arrivals.)
2. The world-market ceiling (`row.cap_share`) was fixed while the home price ran away from the landed world price. (V3-100, `row.parity_on`: the ceiling opens with the log premium over the landed world price, up to 4x. Food stays protected from rationing, V3-85.)
3. Where the India quota binds, the parity pull to India's landed price was **released**, so nothing anchored the price at all. (V3-101, `foodp.row_anchor`: the margin moves to the landed world price plus a 15% wedge.)

**Supply response (V3-102).** `rice.resp_on`: the crop of each agricultural year responds to the 12-month real farm price at sowing (elasticity 0.2, a guess inside the 0.1-0.3 range). `hyv.on`: adoption of high-yielding varieties (IR8, Jaya, Taichung Native 1) = the real path's share (`hyv.ref_share`, Hydrogen round 6: 15.6% in 1969-70, 30% in 1984-85; 1966-69 interpolated estimates) x price^0.8 x (irrigated area over its real path)^0.6 x `hyv.supply` (a dated seed and fertiliser lever), capped at 75%; the yield gain is 0.6 x (A - A_ref). Both are 1.0 at the reference conditions, so the real crop in `rice.crop_real` (which already carries the real HYV spread) is not counted twice. The supply response is small (1971 crop about +2%); the price anchor is the big piece.

**Food aid (V3-103).** `aid.food_share`: PL 480 rice and wheat in kind as a dated share of the cutover monthly demand (default 0). Bought at the landed world price, matched by a grant (`transfer:grain_aid`), so not a draw on the reserve cover. The ration's central wheat (`ration.wheat_aid_share`, already 1.0: all central wheat is aid) is separate and is not counted twice. Aid at 4% of cutover demand lowers the 1966 rice price and adds reserves.

**Result.** 1971 rice price 1.83 (was 8.06); wage index 1.47 (was 2.94); CPI 668 (was 1,855). With only the V3-99 fix the 1971 CPI is 1,490; with V3-100 it is 1,332; with V3-101 676.

**Consequence for growth.** Growth 1965-71 is **+1.7%** (was +2.2%). The old 18-27% inflation spiral had been triggering the reserve-cover and real-exchange-rate realignments (1967, 1969-70) that bring the exporter mass in; with a 1971 CPI of 668 the unattended rule never fires (E = 1.00 throughout, reserves 2.4-5.2 thousand lakh above the floor). A dated realignment is a lever: `fx.border_mult` 1.3 from 1966-07 gives +2.1% (1962-66 +3.0), CPI 1,217, reserves 5,479 (`sim/core_v3_out/g3_dev.py`). That is a halt choice, not a default. The Growth 2 and stall-fix tests that read the unattended devaluation now run on the old rice block (`RICE_OLD` in the test files).

## 2. Why the Plan's size and mix did nothing

Plan capital spending is **1.6% of output** (113 lakh a month against 7,015 of output). Doubling it adds 1.6% of output in demand and, at an ICOR of 3-4, about 0.4 points of growth at most through the stock of finished projects (eps_K 0.1 on a stock that is itself small). The old sensitivities (size 1.5: +2.1, size 2: +1.9) were dominated by the timing of the realignments, which the cover rule moved with the Plan's import bill. So it was **a real constraint of scale plus noise, not one fault.** What was missing was the physical channel: finished Plan projects added no sector capacity. The infrastructure core (section 3) adds it. Now, 1965-71 growth: base +1.7; Plan size 1.5 +2.3; size 2 +2.2; size 2 without the outside power additions +1.8; the Plan's power share cut to zero (utilities to irrigation, water and telecom) -0.6 against base; maintenance at 50% of required +0.5 (against +1.7).

## 3. The infrastructure core (V3-104 to V3-108), `core_v3/infra_core.py`

Stocks (statewide; the taluk keying is **held**: Neon A gives no taluk data to key on): installed power MW, grid index, roads (km and surfaced km), rail route-km, port capacity, net irrigated area, piped water MLD, telephone lines, each with a condition index. Seeds: the 1961 Kerala series of Neon A and Hydrogen round 9 x 1.35 (190 MW, 30,000 km of road, 38% surfaced, 377 thousand ha irrigated). The legacy opening differs (development.power 116.5 MW firm, development.irrigation 110,704 acres of Plan-built area); the lever notes say which was taken.
- **Additions.** The gate publishes completions by sector (`gate_compl_j`). Construction_utilities (45% of the Plan) splits over power, grid, irrigation, water and telecom, and trade_transport over roads, rail, ports and telecom, by the dated levers `infra.split8` and `infra.split9`, at the 1961 unit costs of Neon A (hydro 18 lakh a MW, on a supply curve that rises as prime sites go). The works' MW (Neriamangalam, 45 MW) enter when the work opens (it was held). `infra.ext` adds what is built outside the Plan (utility and Centre-financed plants, panchayat roads, private wells), a share of the cutover stock a year, hand-set to about half the real path. **Its money is not posted** (held).
- **Losses.** Annual depreciation per Neon A, monthly 1-(1-d)^(1/12). Under-maintenance (`infra.maint`, dated) raises it and wears the condition index. **Neon's flags resolved:** the table's rates are annual (its header said monthly); the stability bound holds on the monthly rate (asserted at build: worst case 0.039 for rural roads at zero maintenance); hydro potential read as 3,250 installed MW, energy from MW x load factor.
- **Constraints.** Power: priority tiers (domestic and commercial first, industry bears the cut), output x ((1 - omega_s) + omega_s x rho); demand from the electricity-using output, income per head and a trend; T&D loss rises with grid overload. Irrigation over its real path (`infra.irr_ref`) feeds HYV adoption and the rice crop. Ports: congestion cuts the export volume above 85% utilisation, the road and rail hinterland raising effective capacity.
- **Reported, not yet read:** water coverage (health reads it later), telephone waiting list, villages electrified, surfaced share.
- **Held:** reservoir mass balance and dry-season cuts, project hazards and hydro-site opposition, the road graph and inter-taluk arbitrage, the utility's own books and tariffs, power exports, the household connection logistic, the 35-45% power export share (flagged high).
- **Results.** Power supply over demand falls from 1.41 in 1962 to 0.99 in 1971 (balanced to 1970, then short); 1971 stocks 385 MW, 46,000 km of road, rail decaying to 980 route-km, irrigated area flat near 393 thousand ha against a real path up 18%. The cutover month is neutral to 1e-12. With `infra.on` 0 the run is bit-identical.

## 4. Faults (RERUN-1961 section 7 and the integration plan)

| Fault | Status |
|---|---|
| Cutover 1.9% below legacy output | **Held.** It sits in the December 1960 cut's rebuild (RERUN-1961 section 5, item 5). Making it level-neutral changes that cut's whole path and matters only when a real year runs on the 1960 cut; it needs its own lever and a calibration against legacy December 1960 at that cut |
| Rice cycle drifts at a December cut | **Held.** The price cycle's state (stock, flow EMA) is seeded for the 1961-12 cut; another December cut needs the same seeding by its harvest month. Waits for the 1960-12 cut to be used |
| `pw.year` never advances | **Does not reproduce.** The political world's clock advances through `pw.step` (14 months checked; test `test_pw_year_advances_in_a_politics_run`); it starts at 1962.0 at the 1961-12 cut, a 1/12 offset from the label. No change |
| The 1960 export duty flow has no reader | **Built, V3-112.** `export.duty` (rate by sector on export value, posts `tax:export_duty`), 0 by default so the cutover's flow inside the indirect-tax heads is not counted twice; the year cycle sets it from the legacy flow |
| Plantation tax and agricultural income tax levers | **Built, V3-112.** `tax.plantation.rate`, `tax.agri_income.rate`, `tax.agri_income.exempt_lakh`, posts `tax:plantation` and `tax:agri_income`; 0 by default (dated: the agricultural income tax commences 1962-04) |
| Rice import floor | **Built, V3-113.** `rice.import_floor`, a minimum monthly world order |
| By-elections, January rolls, appointment rule for vacant portfolios | **Held.** They need seat-level vacancy events and electoral-roll data that the legislature and government cores do not hold; a design note first |

## 5. Before and after (seed 1962, default cut 1961-12; before = commit e1cf5b12)

| year | growth % before | after | per head before | after | CPI before | after | X before | after | cover before | after | reserves before | after | Plan/mo before | after |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1963 | +4.6 | +4.7 | +2.6 | +2.6 | 446 | 442 | 14680 | 14755 | 2.88 | 3.13 | 4447 | 4794 | 111 | 111 |
| 1964 | +3.8 | +4.3 | +1.8 | +2.2 | 488 | 480 | 15943 | 16044 | 3.24 | 3.05 | 5009 | 5065 | 114 | 113 |
| 1965 | +2.4 | +1.5 | +0.4 | -0.5 | 549 | 517 | 17501 | 17631 | 3.03 | 3.00 | 5187 | 4969 | 131 | 129 |
| 1966 | +0.0 | +0.9 | -1.9 | -1.1 | 648 | 586 | 16929 | 17511 | 1.80 | 1.98 | 3535 | 3941 | 151 | 143 |
| 1967 | +3.2 | +1.4 | +1.2 | -0.5 | 730 | 561 | 23956 | 17298 | 2.96 | 2.57 | 7128 | 4590 | 179 | 108 |
| 1968 | +4.6 | +0.2 | +2.7 | -1.7 | 879 | 564 | 26067 | 18384 | 1.55 | 1.65 | 4261 | 3061 | 212 | 166 |
| 1969 | +3.5 | +2.6 | +1.5 | +0.6 | 1107 | 576 | 34558 | 19670 | 2.22 | 1.90 | 9015 | 3926 | 256 | 156 |
| 1970 | +1.2 | +3.1 | -0.7 | +1.1 | 1464 | 618 | 35696 | 20723 | 1.64 | 1.43 | 5622 | 3054 | 312 | 179 |
| 1971 | +0.8 | +2.0 | -1.0 | +0.1 | 1855 | 668 | 31895 | 21132 | 1.15 | 1.26 | 3199 | 2451 | 127 | 130 |

1965-71 means: real growth +2.2 before, +1.7 after; per head +0.3 before, -0.3 after; I/Q 0.097 before, 0.078 after; CPI inflation 1966-71 about 27% a year before, 2.7% after; unemployment 1971 8.3% before, 10.5% after; lowest reserves 3,136 before, 2,407 after (above the floor); unemployment, E and the real exchange rate: E stays 1.00 after (1.00-1.58 before). Plan spending 1967-71 averages 217 a month before, 148 after (the gate holds the Plan when cover is under its reference, and the after run's cover is 1.4-2.6 months in those years).

**Rice balance 1971** (home crop, demand, India leg, world leg, price): old block 20.1, 20.6, 0.17, 0.57, 6.15; new block 18.9, 21.3, 0.17, 1.9, 1.83 (units: cutover rice units, summed over the year). **Power:** 385 MW in 1971, supply over demand 0.99. Health and education backtest (`sim/tools/hed_backtest.py`): 1971 IMR 76.3 (was 82.6), CBR 33.6, CDR 14.3, 5+ literacy 59.5%, high-school GER 0.313 (was 0.356), beds 20,716, primary health centres 159, ledger check 2e-10.

## 6. Sensitivity of 1965-71 growth (a year; per head in brackets; `sim/core_v3_out/sens.py`)

Base +1.7 (-0.3). Old rice block +1.7 (-0.2) but CPI 1,855. No world-market parity +1.7. No supply response +1.7. Food aid 4% of cutover demand +1.6 (1962-66 +3.3). `hyv.supply` 1.5 +1.8. Plan size 1.5 +2.3 (+0.3); size 2 +2.2 (+0.2); size 2 with no outside power +1.8; size 2 with 60% of utilities to power +2.3; size 2 manufacturing mix +1.6. Maintenance at 50% +0.5 (-1.4). Export subsidy 10% on other traditional and manufactures +2.0 (0.0; 1962-66 +3.7). Dated devaluation 1.3 from 1966-07: +2.1 (+0.1).

## 7. Comparators (guides, not targets)

Malaysia 7.7 (1966-73), South Korea 10.2, Taiwan 10.3, Ceylon 4.4, India 3.8, real Kerala SDP about 3.3 (1960-70). Engine: +1.7 (1965-71) by default, +2.1 with a dated devaluation. Investment 7.8% of output (1965-71) against 16-25%.

## 8. What still falls short

- **Growth +1.7% is under real Kerala (3.3%) and far under Malaysia.** The binding constraints are exports (flat in real terms without a realignment: 17.5 to 21.1 thousand lakh in ten years) and a small capital formation (I/Q 7-10%). The default no longer devalues because inflation is under control; the year cycle must choose the realignment.
- Rail decays (the trade_transport money is small and `infra.ext` for rail is 0.3% a year). Irrigated area stays flat while the real path rises 18%, so `irr_rel` falls to 0.88 and HYV adoption sits below the real path: the Plan's irrigation share is the lever.
- `infra.ext` is not posted: capital without balance-of-payments or fiscal strain (Neon A failure mode 4) until a utility and local-body ledger exists.
- The HYV and price responses are guesses (eps_area 0.2, eta 0.8, uplift 0.6, eps_irr 0.6). The rice price still rises 1.8x in a decade against a CPI of 1.5x.

## 9. Off path

All Growth 3 levers off (`foodp.flow_actual` 0, `row.parity_on` 0, `foodp.row_anchor` 0, `rice.resp_on` 0, `hyv.on` 0, `infra.on` 0; the aid, duty, tax and floor levers default to 0): 120 months from 1961-12, plain and with shocks (seed 1962), GDP, CPI, reserves, X, M, unemployment, population, Plan and real output equal commit e1cf5b12 exactly (`sim/core_v3_out/cmp_ref.py` against `ref_e1cf5b12.json`, compared with `==`).

## 10. Questions for the user (canon)

1. Which realignment is canon for 1965-67 (real India devalued 36.5% in June 1966; Hydrogen round 10 3B has the aid conditions)? The default now has none.
2. May the power board's outside-the-Plan building (unposted) stand until a utility ledger exists, or should the Plan carry all of power and the kingdom accept cuts from 1965?
3. May US food aid in kind (PL 480 rice and wheat) be a standing dated lever for 1965-67, the Food Zone crisis?
