# Milestone 8 report: taluk clustering and head offices, import-first goods, FX floor, refinance and automatic infrastructure

Branch `exp/core-v3`, on Milestone 7.5 (`54be0524`). Changes are logged in `rust/kerala_econ/DEVIATIONS.md`, D-122 to D-131.
**In one line: every rule in the brief is built, off by default and tested; shadow parity, the 1962 live trial and the Python
safety tests are met; Gate A and Gate B are NOT met.** Gate A reaches 1.36x (the band starts at 1.45x). Gate B no longer
collapses after month 150, but it grows only 0.9 points a year faster than Gate A (the gate asks for 2.0). An ignored test
cannot be left failing in the suite, so both gates stay ignored diagnostics. I did not loosen any threshold or raise TFP.

## 1. Results

| # | Check | Limit | Result | Met |
|---|---|---|---|---|
| 1 | Rust `cargo test --release --workspace` | 0 failed | 68 passed (the 64 before + 4 new), 0 failed | yes |
| 2 | Python `test_core_v3_econ_rs.py` | all pass | 13 passed | yes |
| 3 | Clustering and head office | Kochi income and services up against the baseline | income share +32%, services +20%, local prices lead | yes |
| 4 | Import-first good, `min_sol` gate, snapshot | smooth ramp, imports, rich over poor, bit-identical | see 2.2 | yes |
| 5 | FX floor, auto-infrastructure | rate >= 0.98; queues, no over-build | see 2.3 | yes |
| 6 | Refinance and CAR retention | relieves pool rationing, exact ledger | see 2.4 | yes |
| 7 | Gate A (180 months) | 1.45-1.85x, unemployment [5%, 16%], CPI yoy <= 12% | **1.36x**, 9.7-18.8%, 6.1% | **no** |
| 8 | Gate B (180 months) | >= +2.0 pp over A, lines >= 60% in years 8 and 15, unemployment >= 3%, CPI <= 15% | **+0.91 pp**; garments 67% / 61%, gloves 60% / 48%; 7.9%; 4.3% | **no** |
| 9 | Shadow parity 1962-63 | GDP ±8%, CPI ±3%, imports ±15%, cover ±40%, poverty ±5 pts | -3.2%, -0.5%, -2.7%, +28%, +2.7 pts | yes |
| 10 | Live 1962 trial | 12 months, mode 0 and mode 2, no errors, halts and snapshot intact | no errors; ledger 2e-11; pickled run resumes bit for bit; one halt each | yes |

Gate tests: `cargo test --release -p econ-engine --test milestone7 -- --ignored --nocapture gate_`.

## 2. What was built

### 2.1 Taluks (D-123, D-124)
- Each recipe's location is now state: the untargeted plant at the base shares, plus any facility placed in a taluk. The
  share is recomputed by capacity, so the brief's formula holds exactly and keeps holding as plant wears. Test: a smelter
  extension in Kochi takes the recipe's Kochi share from 1.6% to 27.6%, equal to the capacity mix to 1e-12.
- Consumer services (`cluster_goods`) follow purchasing power, which is wage bills where plant stands, the public payroll
  (weighted to the capital and the poles) and remittances. Their demand moves at once and their plant follows at 2.5% a month.
- A head office in Kochi (60 units, managers, clerks and engineers): Kochi's income share goes 1.66% to 2.19% by month 36,
  its share of the services 1.63% to 1.96%, and local prices run 4% over the baseline in month 3 and 1% by month 36.
- `hq_corporate_office` is a supply-led recipe of era 1970s. **Open:** its services have no home buyer, so a stand-alone
  office loses money. A charge on the companies it serves is the missing piece.

### 2.2 Goods (D-125)
- `UnlockGood` with no home plant (consumer electronics, 24 months):
  - Adoption is 0.4% in month 1 and 52% by month 24, under the gate.
  - Demand is met by imports, and the price moves under 5% a month.
  - Cells above SoL 3.5 put more than twice the share of their durables budget on it than cells below 1.5.
  - A snapshot taken in month 10 resumes identically.
- **Deviation:** only goods that open after the cutover are gated (electronics 2.5, IT services 3.5). The brief's
  electricity (1.1) and vehicles (4.5) thresholds moved the calibrated 1961 opening: GDP +6%, cover +13%, and parity cover
  +49%, outside its band. Gating them needs a recalibration, which is a year-run choice.

### 2.3 FX floor and automatic infrastructure (D-126, D-129)
- With the floor, an FDI surge on the crawl leaves the rate at 0.980 (0.890 without it). Reserves end 12% higher, and more
  bank reserves are sterilised.
- Hydro runs at 1.10 of plant at the cutover, so automatic investment always finds it short.
  - Uncapped, the operator orders the whole gap (Rs 3,692 lakh) at the first review, then tops up Rs 211-402 lakh a
    quarter for growth, because plant already being built is netted off.
  - Capped, spending stays within 2.5% of GDP a year.

### 2.4 Refinance and bank capital (D-127, D-128)
- Rs 600 lakh a year over five years lends Rs 3,000 lakh to the pools and state companies. Their term credit rises 15%.
- The RBK's claim equals the banks' refinance owed, and every ledger row stays zero.
- Refinanced loans had to sit outside the banks' capital ceiling: inside it they crowded out the banks' own lending
  (pool credit fell 13%).
- Retention: banks under 15% capital keep their profit, and their capital at month 60 ends 5% higher.

### 2.5 An engine fault fixed (D-130)
The boot calibration ran the scenario's own levers. A refinance scenario therefore opened 9% larger than the same scenario
without it, which hid its growth. The three new instruments are now off while the 1961-12 opening is calibrated, then
restored.

## 3. Gates

### Gate A: Milestone 7's neutral scenario plus floor 0.98, retention 0.15 and refinance Rs 2,000 lakh a year

| Month | Real GDP | CPI | CPI yoy | Unemp | Cover | FX rate | Invest |
|---|---|---|---|---|---|---|---|
| 1 | 6463 | 1.000 | 0.000 | 0.101 | 3.6 | 0.999 | 871 |
| 36 | 6508 | 1.081 | 0.032 | 0.106 | 2.8 | 1.027 | 1171 |
| 60 | 6777 | 1.151 | 0.024 | 0.116 | 3.1 | 1.059 | 1387 |
| 120 | 7621 | 1.160 | -0.003 | 0.159 | 4.0 | 1.050 | 1689 |
| 180 | 8792 | 1.277 | 0.061 | 0.186 | 3.4 | 1.058 | 2117 |

- 1.36x, against Milestone 7.5's 1.14x on the same opening. It grows 2.1% a year, with 2.6-2.9% a year after year 4.
- **Why it falls short:**
  - The first three years are flat. The fiscal rule cuts plan purchases as revenue settles after the cutover: public
    services output falls 20% in three years. This also happened in Milestone 7.5 and is not part of this milestone.
  - Later on, the economy hits import licences: cover pinned at 3.0 months, and machinery and pharmaceuticals, which
    are only imported, cost 2.5-3.6 times as much.
  - Power and the port run at 1.4 or more of plant.
- **What I tried:**
  - Refinance of 1,500 gave 1.35x with unemployment to 21%. 3,000 and rising schedules overheated late (CPI yoy to 20%)
    and grew less.
  - Educated-entrant drift from 0.04 down to 0 changed unemployment by under a point.
- Unemployment reaches 18.8% because the labour force grows 2.2% a year and educated unemployment reaches about 40%.

### Gate B: Gate A plus the East-Asia package and automatic infrastructure (capped at 1.5% of GDP)

| Month | Real GDP | CPI | Unemp | Cover | FX rate | Invest | FDI |
|---|---|---|---|---|---|---|---|
| 1 | 6600 | 1.000 | 0.095 | 3.6 | 0.999 | 890 | 34.6 |
| 60 | 7501 | 1.040 | 0.087 | 4.1 | 0.995 | 1962 | 460.5 |
| 120 | 9323 | 1.189 | 0.091 | 5.2 | 1.004 | 2828 | 597.3 |
| 156 | 9876 | 1.331 | 0.106 | 4.6 | 1.023 | 3384 | 678.4 |
| 180 | 10259 | 1.404 | 0.148 | 7.1 | 1.031 | 2817 | 751.1 |

- 1.55x (3.0% a year), with no month-150 stall and no crisis. FDI is 5.6% of GDP.
- **Why +2.0 points is out of reach:** the new policy raised Gate A from 0.9% to 2.1% a year, so Gate B would now need
  4.1% a year. At about 30% of GDP invested, the engine turns investment into growth weakly. Most of it replaces plant,
  and services and manufacturing run at 0.6-0.8 of plant, held back by demand.
- **The cap:** at the brief's 2.5% of GDP, the Treasury's grants for import-heavy hydro, on top of the refinance boom, ran
  a deficit near 7% of GDP. Licences shut from month 108 and reserves ran out in month 160 (GDP fell 25%). I set 1.5%
  in the Gate B scenario as an ASSUMPTION.
- Gloves fall to 48% of plant by year 15: their plant grows faster than their orders.

## 4. Departures from the brief
- **Snapshot tag:** `KE13`, not `KE11`, because 7.5 had already moved to `KE12` (D-122).
- **Electricity and vehicle thresholds** were not applied at the cutover (D-125, above).
- **Settings in the overlay:** `min_sol` lives in the hand-written overlay, not the generated `sol_consumption.toml`. The
  clustering tag is a `cluster_goods` list. `public_payroll_share` is optional, with a pole and capital default (D-123).
- **Housing:** the housing tilt places housing demand by purchasing power. Residential starts are not routed (D-123).
- **Ids:** the infrastructure recipes are the catalogue's own ids. The taluk is `kochi`.
- **Gate B scenario:** infrastructure capped at 1.5% of GDP, not 2.5%.
- **Gates A and B stay ignored:** they fail on their thresholds.

## 5. The 1962 live trial (`rust/kerala_econ/MODE2_TRIAL_1962.md`)
There is no approved 1962 steer, so both modes ran neutral 1962.
- Over the year, mode 2 against mode 0:
  - GDP +0.8%, CPI +0.4%, unemployment 9.9% against 9.4%, poverty 0.481 against 0.485.
  - The Treasury's net lending is within 1%. Cover is 4.1 against 3.2 months (the engines measure it differently).
- **Mean class approval is 0.24 in mode 2 against 0.33 in mode 0 (-28%).** This is the one large gap. The politics
  engine reads incomes the Rust engine distributes differently, and it should be looked at before mode 2 drives a year.
- Mode 2 runs the year in 13 s, against 2.6 s for mode 0.

## 6. Open choices for the year runs
1. **Refinance:** how much, and for whom. Rs 2,000 lakh a year is the calibrated level for these gates.
2. **Automatic infrastructure:** its cap, and Treasury grants against SOE borrowing. Hydro is short from the cutover.
3. **Cutover gating:** gating electricity and vehicles at the cutover needs a recalibrated opening.
4. **Head offices:** charging their services to the companies they serve.
5. **Early drag:** the fiscal rule's first-year cut to the plan, which drags every scenario's first three years.
