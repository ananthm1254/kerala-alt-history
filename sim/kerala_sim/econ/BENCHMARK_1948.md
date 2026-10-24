# The 1948 economic benchmark (E0-5)

Status: **approved by the user as it stands** (2026-10-21; `state/decisions.md`). Canon: changes go through the user. The engine starts 1949 from this state.

**Pinned to canon (unchanged):** GDP Rs 464.2 crore (Rs 285 a head); the ME 1124 budget heads and its overall surplus
of Rs 56.9 lakh; population by division and community; the 548,000 modern workers by sector; investment 8.2% of GDP;
1948 rice imports of 0.472 Mt.

**New detail (for approval):** the sector split, division incomes, the workforce by sector and the expenditure side.
Sources and assumptions: `params/econ_benchmark_1948.yaml`, A-EC7 to A-EC13 in `sim/ENGINES.md`. Rebuild with
`python -m kerala_sim.econ benchmark --write` (from `sim/`).

**Points to note:**
- The sector structure is real Kerala's in 1950-51. Canon Kerala is richer (1.116 × India against real Kerala's
  0.85 in 1960-61) and has a larger state-run modern sector, so modern manufacturing (1.3% of GDP) may be too
  small. One option: raise its share from the canon modern capital stock. That would be a sovereign divergence
  channel, logged in the ledger.
- The farm split (rice and food 21%, plantations 18%, coconut 18%) values crops at 1960 world prices. That probably
  overstates plantations against rice. It is the weakest number here (A-EC9).
- Division incomes use the 2022-23 district pattern (A-EC13): Travancore 1.14 × the kingdom average, Malabar
  0.84. The other option is equal income per head in every division.
- Gross trade is not modelled yet. Exports are set equal to the rice imports, so the current account is zero
  until E1-3.
- The census "other services" category (25% of workers, including domestic service) is all counted under public
  administration, education and health. That is why its output per worker is low.

<!-- tables -->
| Sector | Rs crore | % of GDP | Workers ('000) | Rs per worker |
|---|---|---|---|---|
| rice_food | 99.2 | 21.4 | 1077 | 921 |
| plantations | 84.1 | 18.1 | 800 | 1,051 |
| coconut_coir | 83.3 | 18.0 | 846 | 985 |
| cashew | 10.4 | 2.2 | 163 | 637 |
| fisheries | 3.8 | 0.8 | 50 | 762 |
| forestry_mining | 9.7 | 2.1 | 129 | 754 |
| other_traditional | 28.7 | 6.2 | 422 | 680 |
| modern_mfg | 5.9 | 1.3 | 92 | 637 |
| construction_utilities | 6.4 | 1.4 | 66 | 969 |
| trade_transport_tourism | 67.8 | 14.6 | 462 | 1,467 |
| finance_realestate | 16.0 | 3.4 | 0 | 0 |
| public_admin_edu_health | 48.9 | 10.5 | 1391 | 351 |
| it_business | 0.0 | 0.0 | 0 | 0 |
| **total** | **464.2** | 100.0 | **5499** | 844 |

| Division | Population (M, mid-1948) | GDP Rs crore | Rs a head | relative to kingdom |
|---|---|---|---|---|
| Travancore | 7.57 | 242.1 | 320 | 1.14 |
| Cochin | 1.92 | 50.6 | 264 | 0.94 |
| Malabar | 5.57 | 130.9 | 235 | 0.84 |
| Canara | 1.45 | 40.6 | 280 | 0.99 |

| Expenditure (Rs crore) | Value | % of GDP |
|---|---|---|
| household consumption | 424.6 | 91.5 |
| government consumption | 21.0 | 4.5 |
| investment | 38.2 | 8.2 |
| exports | 28.5 | 6.1 |
| imports | -28.3 | -6.1 |
| indirect taxes (market prices less factor cost) | -19.9 | -4.3 |

| Net lending (Rs crore) | households | firms | state_enterprises | banks | government | rest_of_world |
|---|---|---|---|---|---|---|
| | 23.68 | -24.75 | 0.00 | 0.00 | 0.57 | 0.50 |
