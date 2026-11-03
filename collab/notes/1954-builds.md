# The 1954 builds (T-0087): what was built, and `_p1954_built` against the same run without them

Branch `builds/T-0087`. Ensemble `sim/runs/_p1954_built` (30 seeds, 1954 to the 1956 election, `steer/1954.yaml`, gate_c). Real data from T-0088 (`research/real-1954-build-data.md`) is in.

**Comparison base.** `_p1954_hh` did not record rice, plantation area or the high-range seats, so it cannot be compared on those. The base used here is `sim/runs/_p1954_nobuilds`: the same code and steering file with every 1954 build switched off (projects and settlement `active_from` moved to 2099, no 1954 news). It **includes the growth refit (A-EC-G3)**, so the differences below are the builds alone. The refit itself moves growth from 1.56% / 1.05% (1954 / 1955, one seed) to about 2.6% / 2.1%.

## Result (mean of 30 seeds; base → built)

| Measure | 1954 | 1955 | 1956 |
|---|---|---|---|
| Rice output, t | 1,123,844 → same | 1,158,027 → 1,158,095 | 1,161,663 → 1,162,968 |
| Irrigated acres in use (works) | 0 | 5,862 | 23,446 |
| Kuttanad acres protected | 0 | 41,667 | 83,333 |
| Rubber area, ha | 72,680 → same | 77,255 → 78,760 | 82,779 → 88,801 (6,022 ha from W-1E) |
| Tea area, ha | 33,702 → same | 33,800 → 34,043 | 33,902 → 34,874 |
| Coffee area, ha | 17,508 → same | 17,999 → 18,290 | 18,516 → 19,682 |
| Revenue, Rs lakh | 2,815 → same | 2,960 → 3,009 | 3,089 → 3,138 |
| Budget balance, Rs lakh (+ deficit) | 207.8 → same | -147.5 → -148.9 | 36.3 → 108.3 |
| Development Fund external debt, Rs lakh (Dec) | 118.8 → 160.8 | 113.4 → 190.8 | 108.1 → 185.5 |
| Plantation Finance Corporation drawn, Rs lakh | 0 | 35 | 119 |
| External debt service / exports | — | 0.0016-0.0019 (1955 service, written Jan 1956) | — |
| CPI | 360.2 → same | 362.1 → same | 379.4 → 379.3 |
| Approval, % | 33.3 → same | 33.1 → 33.1 | 32.7 → 32.6 |

- **Rice barely moves in the window.** The batch (60 months) is not finished by 1956, so only Malampuzha (Oct 1955) and the first ramp of the others count: +0.1% in 1956. At the full works the multiplier is about +2.4% (A-IR2). The spillway halves a flood's rice loss; the ensemble's floods are rare, so it does not show.
- **The debt-service check is far from the ceiling**: 0.2% of exports against 5%. It will not halt in this window.
- **Malayalam share, Devikulam / Peerumade** (base → built): Dec 1954 0.186 / 0.525 → 0.199 / 0.536; Jan 1956 0.186 / 0.525 → 0.229 / 0.562; Dec 1956 0.186 / 0.525 → 0.254 / 0.582 (about 4,400 families by the end of 1956).
- **TTNC seats in 1956**: 9.9 → 9.6 (range 8-11). The 1956 seat count is within the band of the base; the settlement and the practice gap move it by less than the seed spread.
- **Liberation Day (1954-08), 30 draws**: dispersal 15, lathi charge 13, firing 2 (deaths 2 and 7). Each is a proposal for the user.
- **Exposure (D3x) by Dec 1956**: 6 of 30 seeds (1954-10 one, 1955-04 two, 1955-05 one, 1956-05 one, 1956-10 one); 24 not. That is higher than 0.05 a year alone because the hazard rises with settled scale and the TTNC's organisation; check the 20% over two years against the user's intent before the steering run.

## What was built (by task item)
1. **Irrigation and flood control.** Project kinds `irrigation`, `flood_control`, plus `transmission` and `study`; the projects `tc_irrigation_batch` (Rs 578 lakh), `malampuzha` (Rs 530 lakh), `thottappally_spillway` (Rs 51.5 lakh, completes December 1954), `neriamangalam_investigation`, `transmission_line`, `hydro_neriamangalam` (Rs 290 lakh from 1955-01), `rhc_batch_4`, `engineering_college`. Projects carry `active_from`, so earlier months are unchanged. Acres come into use over 36 months; agriculture reads them (rice yield, Kuttanad flood loss).
2. **W-1E.** `engines/builds.py`: land sales from 1954-08, planting after a 12-month lag into the plantations engine, the Corporation's line from the `plantation_credit_1954` fact, institution records, a revenue entry and a cess entry.
3. **Foreign loans and the check.** The transmission line reads `london_loan_1954`, `colombo_transmission`, `wb_power_1954`; the check runs each January and halts above 0.05 (unit-tested).
4-5. **High-range settlement and exposure** (`politics/highrange.py`, hidden). 6. **Practice gap** (hidden, constant grievance inputs). 7. **Liberation Day.** 8. **SRC news** (`params/news_1954.yaml`).
- **B5 growth refit** (A-EC-G3): `growth_refit.trend_add` 0.010 from 1954 (World econ engine only).
- New `A-` rows: `sim/ENGINES.md`, section "1954 builds".

## Bug found and fixed on the way
`regional.correct_languages` (A-RG13) re-ran every month and reset the high-range seats to 0.186 / 0.525, undoing the settlement. It now skips a seat the settlement has moved.

## Known gaps (not built; each is in ENGINES.md)
- Private planting investment (A-WE4) and the Corporation's line (A-WE5) are recorded but **not posted** to the ledger or econ investment: no channel exists.
- The settlement does **not** move the demography array (taluk populations), only the political electorate cells.
- The practice gap acts through grievances, not the labour engine's public-job access or the educated queue (neither exists as a channel).
- The Rs 2,000 settlers' loan is booked as spending; no repayment. The land tax is not modelled.
- Weak, no source found: the transmission line's cost, the survey, the engineering college, land sale price.
- Hidden items: nothing in indicators, events or month digests; the ensemble's `digest_seeds.json` carries a `hidden_1954` key for this comparison only (research record, not for pages).
- The 1956 growth-refit fit is to the 2.3% trend, not the real 1954-55 jump (+7.3%).
- **Update 2026-11-03 (user):** the exposure hazard is now a flat 5% a year (A-HX1d, mult_cap 1). The 6-of-30 figure above is from the rising hazard.
