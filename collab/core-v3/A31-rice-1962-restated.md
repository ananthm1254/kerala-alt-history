# A31: 1962's rice restated on the season-weighted rain basis (1964 builds)

**Why.** The rice series breaks at January 1963: from then the Rust crops read the month's rain ratio damped by its share of the season's rain
(`econ_rs.rain_weight_on` 1, V3-363, 1963 builds A8). 1962 was approved on the raw monthly ratio, whose dry-season spikes (1962 ratios of 3.55 in
February, 2.05 in May, 0.17 in November) moved the crops. The 1963 page's rice change (-14%) therefore mixed the weak 1963 monsoon with the change of basis.

**Method.** `tools/restate_1962_rice.py`: the 1962 steering year replayed in memory (`start_sim`, the 1962 steer re-applied each month as `resume` does),
once as approved and once with `econ_rs.rain_weight_on` set to 1 from 1962-01. Nothing was written into any approved file or run. The replay on the raw
basis gives the approved paddy to 1 t (1,299,269 t), so the replay is faithful; its real GDP is within 0.01% of the run's.

| 1962 | paddy (Mt) | rice (Mt, x0.67) | real GDP (Rs lakh, base prices) |
|---|---|---|---|
| Approved (raw rain) | 1.299 | 0.871 | 76,811 |
| **Restated (season-weighted rain)** | **1.191** | **0.798** | **74,812** |
| 1963 approved (season-weighted) | 1.119 | 0.749 | 75,457 |

**Growth 1963 on 1962, like for like (both on the season-weighted basis).** Rice **-6.1%** (the printed -13.9% on mixed bases); real GDP **+0.9%**
(the printed -1.8%). The weak 1963 monsoon cost rice about 6% (paddy -6.0%); the other 8 points of the printed fall were the change of rain basis. 1962's own
approved figures stay as approved (0.87 Mt; the restated 0.80 Mt is the comparison base for 1963 and after, and the figure to quote for growth).

**For the pages.** The 1963 page's rice row ("about 0.87 Mt (Rust basis) / 0.75 Mt") and real-growth row (-1.8%, "about level on a like basis for rice (estimate, A31)")
can quote the restated base: rice 0.80 Mt to 0.75 Mt (-6%), real GDP +0.9%. The approved 1963 page is not edited by this note (user's decision).
