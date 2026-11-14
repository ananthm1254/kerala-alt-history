# Ten-year test run, 1957-1966 (Claude, 2026-11-14; NOT CANON)

The user asked for a 10-year run "to see what the data would come out based on current parameters/model".

**Setup.**
- Runs from the approved 1956 World with `sim/steer/1957.yaml`: autonomous, no user inputs.
- 5 seeds (1957-1961), each 1957-01 to 1966-12. No errors or halts.
- Driver: the scratch script `decade.py`. Output: `C:/Users/anant/kerala-oc/decade/seed*.json` (not in git).
- The code is main at T-0122.
- Tables give the median over seeds, with [min-max] where the seeds differ.

## ECONOMY (median [min-max] over seeds)
| year | GDP Rs cr | real g% | CPI | poverty% | unemp% | X/GDP | reserves | netlend% | debt% | gsave% |
| 1957 | 601 | 1.02 [0.94-1.07] | 393 | 45.0 [45.0-45.2] | 4.9 | 19.1 | 6475 [6469-6526] | -2.22 [-2.23--2.21] | 6.3 | 6.1 |
| 1958 | 628 [625-629] | 2.18 [1.66-2.29] | 406 | 45.7 [45.7-46.2] | 5.1 [5.0-5.3] | 18.4 | 6612 [6561-6814] | -1.46 [-1.51--1.45] | 7.6 | 5.9 |
| 1959 | 671 [669-674] | 3.32 [2.57-3.40] | 424 | 45.4 [45.2-45.8] | 5.0 [4.9-5.2] | 18.4 [18.4-18.5] | 6960 [6737-7358] | -0.80 [-0.89--0.76] | 8.5 | 6.0 |
| 1960 | 716 [714-720] | 4.23 [4.03-4.39] | 418 | 43.7 [43.5-43.9] | 4.6 [4.2-4.8] | 18.2 [18.1-18.2] | 7259 [6716-7612] | -0.09 [-0.18-0.03] | 8.8 [8.7-8.9] | 6.3 |
| 1961 | 708 [699-722] | -0.05 [-1.33-2.20] | 417 [417-418] | 45.4 [44.2-46.4] | 5.0 [4.3-5.5] | 18.2 [17.9-18.4] | 7376 [7073-8295] | -1.29 [-1.51--1.08] | 9.9 [9.8-10.1] | 6.2 [6.1-6.4] |
| 1962 | 734 [726-741] | 0.34 [-0.47-1.12] | 417 | 44.7 [44.2-45.1] | 7.2 [6.6-7.8] | 18.4 [18.3-18.6] | 8183 [7989-9734] | -1.26 [-1.52--0.98] | 10.7 [10.6-11.0] | 6.2 [6.1-6.2] |
| 1963 | 802 [800-810] | 2.45 [0.96-3.18] | 418 | 41.2 [40.6-41.6] | 8.2 [7.6-8.5] | 18.5 [18.4-18.6] | 9546 [9198-11102] | -1.15 [-1.44--1.12] | 10.8 [10.7-11.4] | 6.5 [6.5-6.6] |
| 1964 | 901 [896-905] | 3.90 [3.71-4.22] | 418 | 35.5 [35.3-35.8] | 8.5 [8.1-8.9] | 18.5 [18.5-18.6] | 11486 [10714-12491] | -0.97 [-1.13--0.81] | 10.8 [10.6-11.5] | 7.0 [6.9-7.0] |
| 1965 | 999 [992-1004] | 2.72 [2.44-3.11] | 418 | 32.7 [32.5-33.5] | 9.0 [8.6-9.7] | 18.6 [18.6-18.8] | 12811 [11727-13640] | -0.66 [-0.80--0.53] | 10.8 [10.6-11.7] | 7.3 |
| 1966 | 1169 [1157-1173] | 2.17 [1.90-2.44] | 418 | 24.2 [24.1-24.6] | 9.1 [8.6-10.0] | 19.0 [19.0-19.2] | 14855 [13525-16529] | -0.31 [-0.51--0.15] | 10.1 [9.8-10.8] | 7.8 [7.7-7.8] |

## SOCIETY / POLITICS / CROPS (December)
| year | pop M | literacy | urban% | rubber t(Dec) | tea t(Dec) | approval% | KSC int | CPK int | power MW | teachers | beds | colony tapioca t | new cardamom t | new pepper t | rice imp t(Dec) |
| 1957 | 21.20 | - | 14.1 | 1774 | 2209 | 31.4 [30.0-32.5] | 0.283 [0.261-0.293] | 0.233 [0.213-0.252] | 86 | 27706 | 7075 | 20129 | 0 | 0 | 37258 |
| 1958 | 21.83 | - | 14.4 | 1826 | 2204 | 31.1 [30.5-31.6] | 0.263 [0.243-0.287] | 0.219 [0.190-0.242] | 86 | 27880 | 7110 | 27663 | 9 | 29 | 42278 |
| 1959 | 22.48 | - | 14.7 | 2017 | 2209 | 30.3 [27.2-30.8] | 0.259 [0.233-0.280] | 0.220 [0.188-0.245] | 86 | 28066 [28066-28069] | 7157 | 34146 | 38 | 127 | 24600 [24597-24601] |
| 1960 | 23.16 | - | 15.0 | 2210 | 2237 | 31.5 [30.1-32.9] | 0.257 [0.244-0.285] | 0.215 [0.188-0.246] | 86 | 28314 [28310-28321] | 7209 | 37088 | 84 | 295 | 28134 [28040-28137] |
| 1961 | 23.83 | - | 15.3 | 2392 | 2274 | 30.3 [29.4-30.4] | 0.254 [0.225-0.275] | 0.206 [0.189-0.247] | 86 | 28593 [28588-28614] | 7278 [7278-7280] | 40030 | 137 | 520 | 38912 [38817-38914] |
| 1962 | 24.54 | - | 15.5 | 2601 | 2319 | 31.8 [30.2-32.7] | 0.255 [0.228-0.284] | 0.207 [0.179-0.238] | 86 | 28834 [28820-28871] | 7356 [7356-7361] | 42972 | 191 | 782 | 48728 [48537-48733] |
| 1963 | 25.28 | - | 15.8 | 2928 | 2369 | 29.6 [28.3-30.2] | 0.244 [0.219-0.271] | 0.207 [0.186-0.244] | 86 | 29131 [29109-29191] | 7424 [7422-7433] | 46548 | 235 | 1028 | 53461 [53423-53462] |
| 1964 | 26.05 | - | 16.1 | 3357 | 2410 | 27.7 [25.2-28.8] | 0.225 [0.208-0.260] | 0.211 [0.194-0.247] | 86 | 29543 [29513-29665] | 7507 [7502-7520] | 50124 | 263 | 1226 | 60000 |
| 1965 | 26.84 | - | 16.3 | 3805 | 2432 | 25.4 [19.4-28.3] | 0.206 [0.193-0.257] | 0.215 [0.190-0.245] | 86 | 30080 [30045-30286] | 7623 [7614-7651] | 53700 | 280 | 1374 | 60000 |
| 1966 | 27.66 | - | 16.6 | 4264 | 2445 | 24.6 [23.7-25.7] | 0.209 [0.189-0.245] | 0.215 [0.188-0.249] | 132 | 30724 [30676-31022] | 7774 [7764-7823] | 57276 | 292 | 1486 | 60000 |

## EVENTS (first seed in full, others counted)

## What the decade shows
- **Working as intended.**
  - Rubber output (December) rises from 1,774 t to 4,264 t as the 1955-58 land-sale trees bear from 1961 (T-0122 physical lead).
  - New cardamom reaches 292 t a year and new pepper 1,486 t; the colony plots grow 57,000 t of tapioca by 1966.
  - Reserves rise steadily, and the deficits stay at 0.3-2.2% of GDP.
  - Gross household saving rises from 6.1% to 7.8% of GDP.
- **Fault 1, serious: the input data stops in March 1960.**
  - The monthly drivers (India's wholesale prices, the rupee-dollar rate, world commodity prices) are held flat after it. The 1966
    devaluation and 1960s Indian inflation are missing.
  - The consumer index stays at 417-418 from 1960 to 1966 while the yearly deflator (WDI from 1960, A-EC-P1) rises: nominal GDP is
    up 63% on about 2% real growth a year.
  - So poverty falls from 45% to 24% from prices alone, and the 1963-66 economy figures are not usable.
  - Fix: extend the drivers past 1960. World Bank Pink Sheet monthly prices from 1960, the RBI wholesale index and the rupee rate are
    all public.
- **Fault 2: no general election.**
  - Elections are scheduled only by the steering file's `elections` entry, so the 1961 election (due by February 1961) never happens.
    Pattom's ministry rules to 1966.
- **Fault 3: draws that need the user are left pending for good.**
  - Government defeats pile up (seed 1957: 14 defeats and 5 no-confidence motions, all lost or unanswered), and the drawn
    government fall is never applied.
  - An autonomous run needs a default rule (for example: a defeat on a money bill means resignation; otherwise carry on; a drawn fall
    is applied).
- **Fault 4: population too high.**
  - Population grows from 21.2 to 27.7 M (2.7% a year, birth rate about 43). Real Kerala grew 2.3% a year in 1961-71 with a falling
    birth rate. Open item 15.
- **To check.**
  - Unemployment rises from 4.9% to 9.1%.
  - Growth stalls in 1961-62 (-0.05% and 0.34%): the First Plan works end and no Second Plan is decided without inputs.
  - Power stays at 86 MW until 1966 (no new project decided).
  - Rice imports reach the 60,000 t ceiling in December from 1964.
  - Adult literacy is missing from the December indicators (a reporting gap).
