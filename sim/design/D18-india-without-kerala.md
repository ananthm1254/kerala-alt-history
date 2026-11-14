# D18. India without Kerala: accounting, then a reduced model by state (proposed, 2026-11-14)

*Status: **approved** (user, 2026-11-14, section 4 decisions as recommended); was proposed. Written in the T-0119 handover run (D17 phase W4). Only part A (accounting) is
built in that run, in shadow; part B is a design for the user to rule on. It continues `D17-world-deviation.md`
section 4.3, which fixed this model's inputs and outputs and left its design to this note.*

## 1. The problem
The record's India contains the real Kerala region (the twin: Kerala state, Kanniyakumari, Shenkottai, Dakshina
Kannada with Udupi, Lakshadweep). The alternate India does not. From 1 January 1957 (D17 U3) India in the World is

`India_alt = (India_record − twin) + response`

- **Accounting** (`India_record − twin`) is exact once the twin exists: no behaviour, only subtraction with units and
  years made to agree.
- **Response** is what India does differently because Kerala is outside it: lost foreign exchange, rubber and spices
  bought across a border, no central grain for a deficit state, fewer seats, other taxes and transfers. It cannot be
  computed from the record; it needs a small model (part B) and, where people in power choose, forks (D17 section 6).

## 2. Part A: accounting (build now, shadow)

### 2.1 Series
| Group | Series (India record, minus the twin) | India source in hand | Twin source |
|---|---|---|---|
| People | population, urban population, births, deaths | `country_year` IND (`pop`, WPP) | `twin_year` population rows |
| Income | GDP / NSDP at current prices; at constant prices; income per head | `country_year` IND (WDI, PWT, Maddison) | `twin_year` NSDP rows |
| Exports | value by Kerala's export lines (pepper, cashew kernels, coir, tea, rubber, cardamom, marine products, coconut oil) | FAOSTAT (`export_shares.csv`), `trade_year` | `twin_year` exports by good (T-0118 part B) |
| Foreign exchange | exports above plus the twin's remittances from abroad | `country_year` IND (WDI reserves, current account) | `twin_year` remittances |
| Food | food grain production, central allotment to the twin | not yet in hand (gap) | `twin_year` rice production, allotments where present |
| Fisc | central taxes raised in the twin region; transfers to the twin's states (devolution and grants) | not yet in hand (gap) | `twin_year` state finance rows |
| Seats | Lok Sabha seats of the twin (Kerala's, plus Nagercoil/Kanniyakumari, Mangalore, Udupi and the part of Tenkasi) | constant table by delimitation | `twin_persons.csv` / seat counts |

### 2.2 Rules
- **A-IR-1 Units.** Each pair is put in one unit before subtraction (Rs crore current; Rs crore at the twin's base
  converted by India's deflator ratio where bases differ). A pair whose units cannot be reconciled is not subtracted
  and is listed as a gap.
- **A-IR-2 Years.** An Indian fiscal year (April-March) is assigned to the calendar year in which it starts
  (FY 1956-57 counts as 1956). The rule is the same on both sides, so it cancels in the difference; a pair where one
  side is calendar and the other fiscal is flagged in the coverage note.
- **A-IR-3 Grades.** A difference takes the weaker grade of its two parts: sourced minus sourced is `S`; anything
  with an `E` value is `E` and keeps both rule ids.
- **A-IR-4 Share check.** For every pair the twin's share of India is reported (population about 4% in 1956, rubber
  over 90%, pepper 89% in 1971); a share outside [0, 1] is an error in the inputs, never clipped.

### 2.3 Output
- `sim/data/build_india_rest.py` writes `india_rest_year.csv` (series, year, india, twin, rest, unit, grade, rules)
  beside the twin tables (`sim/data/processed/twin/`, small, in git), and `india_rest_coverage.md`.
- `world.twin.india_rest(series, year)` reads it. Nothing in a run reads it yet.
- *As built (T-0119 run, 2026-11-14):* 10 series, 631 rows (population, GDP at current prices, remittances; seven
  outputs for Kerala state). Every territory row is grade E, because the twin's territory totals are estimates. Gaps:
  Lok Sabha seats, exports by good, grain allotments, central taxes and transfers. Tests `test_d18_india_rest.py`.
- Check V1 for India: `twin + rest = india` exactly for every row; the twin share of every series printed for 1956,
  1971, 1991, 2011.

## 3. Part B: the reduced model by state (design, not built)

### 3.1 Shape
A tier 1 model in deviations from the record (D17 section 4.6): no households, no firms, no taluks; yearly, with the
record as its baseline, so with no delta in it returns the record exactly.

| Block | State | Equations (in deviations, Δ = alternate − record) | Main inputs from Kerala |
|---|---|---|---|
| Balance of payments | exports, imports, invisibles, aid, reserves | ΔR = ΔX − ΔM + Δinvisibles + Δaid; ΔM = −κ_M × max(0, R* − R) (import controls answer a reserve gap) | lost exports of the twin's lines; lost remittances; treaty trade in rupees |
| Budget (Centre) | revenue, transfers to states, deficit | Δtransfers = −(twin's devolution and grants); Δrevenue = −(central taxes raised in the twin) + border duties | the twin's fiscal rows |
| Food | procurement, imports (PL 480), allotments | Δallotment = −(twin's allotment); ΔPL480 = θ_F × Δallotment | the twin's allotments |
| Prices | wholesale index | ΔlnP = φ_M ΔlnM − φ_Y ΔlnY_food | the money and food deltas |
| Output | GDP by three sectors | ΔlnY = ψ_M ΔlnM_capital (import compression) + accounting | the BoP block |
| Politics | seats, vote shares | seats = record − twin's seats; swing = σ × Δ(economic index) on the record's results | the twin's seats |

### 3.2 States
India is split into three: **Tamil Nadu**, **Karnataka** (the two neighbours that share the twin's border, its
migrants and its rice trade) and **the rest**. A finer split is not worth its data until a delta reaches another
state (D17 promotion rule).

### 3.3 Coefficients (all weak until tested)
| Id | Parameter | Proposed value | Basis / test |
|---|---|---|---|
| A-IN18-1 | κ_M, import cut per unit of reserve gap | 0.5 a year | judgement; V4 on 1957-58 and 1966 |
| A-IN18-2 | R*, reserve target | the record's own reserves each year | so the record replays with no delta |
| A-IN18-3 | θ_F, PL 480 share of a lost allotment's saving | 0.5 | judgement |
| A-IN18-4 | φ_M, φ_Y price responses | 0.5, 0.3 | judgement; V4 on 1965-67 |
| A-IN18-5 | ψ_M, output loss per unit of capital-goods import cut | 0.1 | judgement; V4 on 1957-58 and 1991 |
| A-IN18-6 | σ, swing per point of the economic index | 0.5 points | the politics engine's own swing rule |

V4 tests: India's 1957-58 foreign exchange crisis, the 1966 devaluation, the 1973 and 1979 oil shocks, 1991. Each is
run as a shock to the record-only model and must land inside a stated band of what happened.

### 3.4 What it does not do
- It decides no policy. Where a large delta meets a choice by people in power (a devaluation brought forward, a
  ration cut, a different Five-Year Plan), the fate engine (D17 W5) raises a fork for the user.
- No responses built up over 1947-56 are carried (A-WD2).

## 4. Decisions for the user
| # | Decision | Recommended | Alternative |
|---|---|---|---|
| U1 | Build part B now or wait | **Wait** until W1-W3 show India's deltas in shadow for 1957; build when the largest of them (foreign exchange, by D17's promotion rule) exceeds 1% of India's | build now on judgement |
| U2 | States in part B | **Tamil Nadu, Karnataka, rest** | India as one; or all states |
| U3 | India's 1957-58 crisis | **replay it as recorded** unless the fate engine finds the delta larger than the real margin (D17 margin rule) | treat it as a fork now |

**Ruled (user, 2026-11-14: 'take the recommended'):** U1 wait, U2 Tamil Nadu, Karnataka and the rest, U3 replay the 1957-58 crisis unless the
fate engine finds the delta larger than the real margin. Part A runs in shadow; part B is built when the foreign-exchange delta passes 1% of India's.
