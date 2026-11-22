# Growth 2 (V3-92 to V3-98)

Build on the stall fix (STALL-FIX.md), after the user's direction of 2026-11-22: (a) the kingdom can draw IMF stabilisation credit and Western project credit (who lends is narrative, the year cycle sets dated levers); (b) the threat of local unions deters foreign firms, so growth rests on domestic investment and FDI stays small. Steer the same day: only mechanisms that need state are built (gate, realignment, investment, wages); credit and FDI are dated levers.

**Built (levers in `sim/policy/params/core_v3.yaml`, entries V3-92 to V3-98 in ASSUMPTIONS.md, tests `tests/test_core_v3_growth2.py`):** the gate's smooth FX factor (V3-92); the real-exchange-rate trigger for realignment and slower pass-through (V3-93); one external credit channel with terms, the IMF stand-by as its stage-3 tranche (V3-94); a dated FDI inflow (V3-95); the Kaleckian private investment with ramp, finance cap and machinery cut (V3-96); the Lewis wage regime (V3-97).

## Before and after (seed 1962, default cut 1961-12)

Before = every new lever off (identical to the commit before the build, 5a981d46); after = defaults.

### Before
| year | growth % | per head % | unemp | I/Q | X | M | cover | reserves | Plan/mo | CPI | E | FDI net | ext. tranches outstanding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1962 | - | - | 0.081 | 0.088 | 13544 | 16331 | +3.15 | 4153 | 113 | 434 | 1.00 | 0 | 0 |
| 1963 | +4.6 | +2.5 | 0.084 | 0.093 | 14713 | 16002 | +3.03 | 4635 | 111 | 445 | 1.00 | 0 | 0 |
| 1964 | +3.7 | +1.6 | 0.080 | 0.094 | 15975 | 17825 | +2.96 | 4826 | 113 | 484 | 1.00 | 0 | 0 |
| 1965 | +2.1 | +0.1 | 0.074 | 0.096 | 17574 | 19340 | +3.09 | 5166 | 129 | 541 | 1.00 | 0 | 0 |
| 1966 | +0.7 | -1.3 | 0.075 | 0.091 | 17112 | 20688 | +1.83 | 3553 | 129 | 641 | 1.00 | 0 | 0 |
| 1967 | +0.8 | -1.1 | 0.088 | 0.080 | 16224 | 21370 | +1.58 | 2722 | 48 | 681 | 1.00 | 0 | 0 |
| 1968 | +1.6 | -0.3 | 0.096 | 0.075 | 16741 | 20864 | +1.43 | 2408 | 29 | 700 | 1.00 | 0 | 0 |
| 1969 | +1.2 | -0.7 | 0.102 | 0.074 | 17427 | 20824 | +1.30 | 2211 | 23 | 696 | 1.00 | 0 | 0 |
| 1970 | +2.2 | +0.3 | 0.106 | 0.087 | 25590 | 25592 | +2.41 | 5866 | 253 | 799 | 1.28 | 0 | 0 |
| 1971 | +5.2 | +3.2 | 0.102 | 0.089 | 29447 | 33259 | +2.07 | 6451 | 100 | 963 | 1.28 | 0 | 0 |

### After
| year | growth % | per head % | unemp | I/Q | X | M | cover | reserves | Plan/mo | CPI | E | FDI net | ext. tranches outstanding |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1962 | - | - | 0.081 | 0.089 | 13531 | 16356 | +3.09 | 4114 | 113 | 435 | 1.00 | 0 | 0 |
| 1963 | +4.6 | +2.6 | 0.083 | 0.093 | 14680 | 16117 | +2.88 | 4447 | 112 | 446 | 1.00 | 0 | 0 |
| 1964 | +3.8 | +1.8 | 0.079 | 0.099 | 15943 | 17747 | +3.24 | 5009 | 114 | 488 | 1.00 | 77 | 249 |
| 1965 | +2.4 | +0.4 | 0.072 | 0.102 | 17501 | 19800 | +3.03 | 5187 | 131 | 549 | 1.00 | 71 | 560 |
| 1966 | +0.0 | -1.9 | 0.074 | 0.095 | 16929 | 20947 | +1.80 | 3535 | 151 | 648 | 1.00 | 66 | 919 |
| 1967 | +3.2 | +1.2 | 0.082 | 0.103 | 23956 | 26539 | +2.96 | 7128 | 179 | 730 | 1.26 | 61 | 4002 |
| 1968 | +4.6 | +2.7 | 0.078 | 0.104 | 26067 | 30800 | +1.55 | 4261 | 212 | 879 | 1.26 | 56 | 3763 |
| 1969 | +3.5 | +1.5 | 0.073 | 0.106 | 34558 | 40864 | +2.22 | 9015 | 256 | 1107 | 1.58 | 52 | 11306 |
| 1970 | +1.2 | -0.7 | 0.075 | 0.097 | 35696 | 44543 | +1.64 | 5622 | 312 | 1464 | 1.58 | 48 | 14979 |
| 1971 | +0.8 | -1.0 | 0.083 | 0.071 | 31895 | 37728 | +1.15 | 3199 | 127 | 1855 | 1.58 | 44 | 16838 |

1965-71 means (a year): real growth +1.9% before, +2.2% after; per head 0.0% before, +0.3% after; 1962-66 +2.7% both. I/Q 0.085 before, 0.097 after. X and M (lakh a year, 1971) 29,447 and 33,259 before, 31,895 and 37,728 after; reserves in 1971 6,451 before, 3,199 after (lowest 3,136 after, never under the floor); unemployment 10.2% before, 8.3% after in 1971 (1969: 10.2% before, 7.3% after); CPI in 1971 963 before, 1,855 after (inflation 18-27% a year from 1968). Plan spending 1967-69: 48, 29, 23 lakh a month before, 179, 212, 256 after. FDI: 44-77 lakh a year net; external tranches outstanding 16,838 lakh in 1971 (21% of a year's output): the IMF stage-3 credit is drawn again each year the cover stays under 1.5.

Health and education backtest (`sim/tools/hed_backtest.py`): 1971 IMR 82.6 (was 84.2), CBR 33.7, CDR 15.2, 5+ literacy 59.7% (59.6%), high-school GER 0.356 (0.319), beds 21,134 (18,376), primary health centres 159 (128): the Plan's capital now flows, so the services built grow instead of stalling after 1966. Ledger check 4e-10.

## Off path

All levers of V3-92 to V3-97 off (the OFF set in the test file): 120 months from 1961-12, plain and with shocks (seed 1962), GDP, CPI, reserves, X, M, unemployment, population, Plan and real output equal commit 5a981d46 exactly (`sim/core_v3_out/dump_ref.py`, ref and new files compared with `==`). The credit, FDI and Kaleckian code reads nothing while off (credit.terms 0, fdi 0, kal_on 0).

## Sensitivity of 1965-71 growth (a year, per head, 1962-66, 1971 CPI)

Each new piece switched off alone (`sim/core_v3_out/g2_sens1.txt`): base +2.2 / +0.3 / +2.7 / 1855; smooth gate off +2.3 (CPI 1780); RER trigger off +1.4 (CPI 844); credit terms off +2.1; project credit off +2.1; FDI off +2.3; Kaleckian off +2.5 (CPI 1766); machinery cut off +2.2; Lewis off +2.3; all off +1.9 (CPI 963).
Policy levers (`g2_sens2.txt`): next plan size 1.5 +2.1, size 2 +1.9; manufacturing-heavy mix at size 1.5 +1.9; export subsidy 10% on other traditional and manufactures +1.9 (1962-66 +3.4, CPI 2547); project credit share 0.6 +2.3 (1962-66 +3.0, CPI 1691); FDI x10 +2.2; realignment step base 0.10 +2.0 and 0.30 +2.1; cap on E 1.3 +1.6; no devaluation rule +1.4; gate fx_min 0.1 +2.2; world income 6% +2.1; investment real-rate term off +2.3.
**The levers that move growth most:** the realignment (with its cap), which is the one piece that matters (+0.8 points: with it the exporter mass enters and exports roughly double by 1969-70); world income and the export subsidy; the project credit share (+0.2). Plan size and mix still do nothing for growth, and the pieces of the investment block hold it back slightly.

## Comparators (means 1966-71 unless marked; Hydrogen round 10 2A and 10 C)

| | real GDP growth % a year | investment % of output | reserves, months of imports | FDI % of output | ODA % of output |
|---|---|---|---|---|---|
| Malaysia (1966-73) | 7.7 (7.8 in 1966, 6.0 in 1970) | 16.8-20.2 (1965-70) | n/a | 2.4-3.8 | n/a |
| South Korea | 10.2 | 24.7 | 3.4 | 0.4 | 4.0 |
| Taiwan | 10.3 | 24.6 | 5.3 | 1.9 | 0.1 |
| Sri Lanka | 4.4 | 16.5 | 1.4 | 0.005 | 2.3 |
| India | 3.8 | 17.2 | 4.6 | 0.04 | 1.7 |
| Real Kerala SDP (1960-70) | about 3.3 (1.0 per head) | n/a | n/a | n/a | n/a |
| Engine, before | 1.9 (1965-71) | 8.5 | 1.3-3.1 | 0 | 0.9 (aid.scale) |
| Engine, after | 2.2 (1965-71) | 9.7 | 1.2-3.0 | 0.1 | 1.3 |

Comparators are guides, not targets.

## What still falls short

- Growth +2.2% is under real Kerala (3.3%) and far under Malaysia (7.7%). With the Plan running, the binding constraints are now inflation and the real exchange rate, not the gate.
- Inflation of 18-27% a year from 1968, in two parts. Direct pass-through is inside Neon's range (4.3% after 12 months of a 27% step). The persistent part is the rice block: flat capacity (crop layer), a shrinking India quota and a flex price pulled by the stock gap and parity, so rice prices rise even without a devaluation (49% in four years) and the CPI weight carries it into the wage chain. Each realignment is eroded within 18 months (q 1.06 to 0.66 by 1971), the cap E 1.58 is reached in 1969 and the next realignment is barred. A rice supply path (HYV seeds, the Gulf's effect on demand) and a food-price anchor need the year cycle or a crop-layer build.
- The IMF stage-3 credit is drawn each year while cover is under 1.5 (cooldown 12 months), so debt reaches 21% of output by 1971; there is no debt-service ceiling or conditionality yet (Neon's 20-25% breach rule is held).
- The Kaleckian block mostly responds to a negative real interest rate (the ceiling on lending rates against 20% inflation); the finance cap binds throughout, and K (finished Plan projects) rises little, so public-capital crowding-in is near zero.
- The Lewis regime changes wages little in the default run because the unions' own factor (labour_core) already sets the unionised wage; the profit-share rise is small.
- FDI is a lever with a small default; its catch-up term (alpha_fdi x 0.1% of output) is negligible by design.

## Questions for the user (canon)

1. Is project credit at 20% of Plan capital spending from 1964 (1.3% of output with the 1961 aid) the right default, or should aid.scale be lowered so project credit substitutes for part of the 1961 aid?
2. May the IMF credit be drawn repeatedly (the rule re-draws each 12 months of low cover), or should a standing arrangement limit it to one drawing per programme?
3. Export subsidy and duty drawback (Korean style), the devaluation cap (E 1.58) and the date of the first realignment are halt choices: which does the user want as default for the 1962+ year runs?
