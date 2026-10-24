# Gap analysis: the economy in `sim/` before the unified engine (2026-10-21)

## What exists and what it computes

| Piece | Where | Computes | Data behind it | Weakness |
|---|---|---|---|---|
| `engines/economy.py` v1 | annual, 1757–1947 | revenue = ρ × capacity × population × CPI; rice output and price; food-crisis mortality; pepper price | Nagam Aiya revenue 1807–1903; Allen–Studer south India CPI and rice; VOC pepper | Fiscal invalid after ~1910 (backtest); rice block untested |
| `engines/macro.py` v1 | annual, 1888–1947 | one number: GDP per head **relative to India**, R(t), from schooling, capital, land pressure, terms of trade, programme TFP, power | Maddison 2023 India/Ceylon; India literacy; Rao 1931–32 national income; India export prices 1927–39 | No sectors, no prices of its own, no regions; nominal level rescaled ×1.585 for 1948 (A-MA8b); backtest weak (no pre-1950 Kerala series) |
| `engines/firms.py` v1 | annual, 1888–1947 | modern capital by 13 sectors × 6 owners; 469 Kerala business groups (Yule process); deposits; bank panics | `params/firms.yaml` (assumptions); real trend dates | No backtest (D-7); scalar loops over groups; no output, profit, employment beyond fixed labour coefficients |
| fiscal v2 | inside `periods/y1888_1947.py` | land revenue fixed in money; customs/excise/stamps ∝ nominal output^1.15; income tax 1921, sales tax 1939; state-enterprise returns; reserve and debt rules | three Travancore revenue totals (1903, 1931, 1949) | Lives in a period script; five revenue heads, five spending heads; no COFOG |
| 1948 budget (ME 1124) | `periods/y1947_1948_canon.py::budget_1124` | revenue Rs 2,290 lakh, revenue spending Rs 2,133 lakh, capital Rs 100 lakh, overall +Rs 57 lakh | fiscal v2 carried forward ×1.03 plus approved new heads | One-off function |
| monthly W0 | `monthly/economy_m.py` | IMD rain vs 1901–46 normal; three rice crops; state imports with a 4-month look-ahead; ration and open-market premium; CPI = 0.8 × Δln India WPI + 0.35 × Δpremium; RBK note issue (100% backed) | IMD Kerala monthly rain; five India WPI anchors 1947–48 | Every parameter is an assumption (A-AG*, A-MO*); WPI is hard-coded to 1948; no money supply, credit, reserves dynamics, interest |
| legislature money | `legislature/money.py` | carries budget heads through demands, cut motions, guillotine, Appropriation and Finance Acts | — | Takes fiscal numbers as inputs (correctly) |
| politics sentiment | `politics/sentiment.py` | approval and grievance stocks from `growth`, `inflation`, `food`, `unemployment` (national scalars) | — | Wants these inputs; today they come from macro/economy_m or defaults (unemployment defaults to 0.10) |
| geography | `politics/geography.py` | 76 taluks (Census 2011 sub-districts) → 2011 districts → four divisions; versioned change log | Census 2011 | No economic attributes per taluk beyond 2011 worker mix, literacy, urban share |
| demography v1 | `engines/demography.py` | population by division × 3 communities, crude rates | censuses | No age structure (cohort v2 is on the roadmap, not built), so no labour force by age |

Canon numbers already fixed by approved 1947–48 runs that the new engine must reproduce or explain:
income per head Rs 285 (1.116 × India real; $1,097), GDP Rs 464 crore (rescaled), CPI 342 (Dec 1948, peak 367 Jul),
RBK notes Rs 19.6 crore, rice imports ~0.47 Mt in 1948, budget ME 1124 as above, reserve Rs 14.9 crore, debt Rs 1.83 crore,
modern sector Rs 29.4 crore (1913 prices), 548,000 modern workers, state share 53.5%, 469 groups.

## What is assumption with no data behind it
- The whole post-1947 money block (A-MO1–MO5): pass-through 0.8, food weight 0.35, Rs 30 currency a head.
- Rice (A-AG1–AG8): normal output 1.20 Mt, response shape, stocks, ration share, import rule.
- Firms (A-FI*): every sector growth rate, ownership shares, panic hazard; no Kerala company census before 1947.
- Macro land and schooling channels are literature-calibrated but untested on Kerala (no Kerala income series before 1960–61).
- Fiscal v2 buoyancy 1.15 and the land-revenue rule are fitted to three points.
- Labour: no model at all; "organised share 0.35" (A-K7) and the politics default unemployment of 10%.
- Remittances and emigration: a logged rate (A-AE10), no model.
- Trade: terms of trade held at 1.0 in 1948 (A-K2) pending the trade engine.

## What the roadmap still needs (economy rows, `ENGINES-ROADMAP.md` §2)
| Key | Need-by | Status before this engine |
|---|---|---|
| macro (sectors, quarterly flash) | 1948 | extend v1 (single scalar) |
| fiscal v3 (budget document, heads, debt) | 1948 | one-off budget function |
| money (RBK, peg, CPI, reserves, rates, bank runs, chit funds) | 1947 | v1 monthly CPI and notes only |
| trade (commodities at world prices, tariffs, India treaty) | 1948 (W1) | none |
| firms v2 (waves, groups, SOEs, failures, index) | 1948 (W1) | v1 to 1947 |
| agriculture (all crops, fish) | monthly | rice only |
| labour (unions, wages, strikes, unemployment) | 1947 | hazard only |
| migration (registration; Gulf ~1970) | 1948 / 1970 | none |
| tourism | 1960s | none |
| infrastructure (power, ports; returns) | 1948 | none |

## Consequences for the design
1. There is no sector, price, regional, household or external account anywhere: the unified engine is mostly new,
   with the old pieces wrapped as special cases (macro's relative-to-India R becomes the TFP/catch-up block; fiscal v2
   rules become the revenue functions of fiscal v3; `economy_m` becomes the monthly block unchanged for 1947–48).
2. Labour needs ages; demography v1 has none. The engine needs a cohort split it can own until demography v2 exists
   (age shares from real Kerala censuses applied to the division × community totals), consistent with demography totals.
3. Regional data: Census 2011 taluk attributes exist; district income (DES) and Census worker tables 1961–2011 are the
   anchors to fetch (data stream).
