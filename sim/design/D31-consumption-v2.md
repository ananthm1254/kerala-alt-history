# D31: Household consumption v2 (C1, phase 2 of D27)

Status: **design for approval, 2026-11-18**. Nothing built. Not canon: method only. Decisions C1-U1 to U7 in section 9.

## 1. What exists
`households` (D13) spreads income over 450 cells (division × settlement × community × class) and spends it with a **Linear Expenditure
System** (`kits/les.py`) on **6 goods** (rice, other food, clothing, fuel and light, housing, other):
- a subsistence floor per head (`gamma_1960`, priced by the cells' price index and a settlement factor);
- a fixed marginal propensity to spend the excess, by class (`beta`: owner 0.85 to labourer 0.96);
- since phase 3-4 went live (1957) the cells' own spending is the economy's consumption (kappa gone), and saving is income less spending;
- D23 L4 (`links.hh_demand`, 9999) can pass real spending by class and LES good to production's demand mix.

What it cannot do (D27 section 1): respond to inflation, expected wages, credit, interest, wealth or durables; tell toddy from rice or a
bicycle from soap. Production has 126 goods; its `goods.csv` already maps each to one LES category (`les_cat`).

## 2. What v2 does
1. **About 25 consumption groups** (C1-U1) built from production's goods (section 3), each with a production share map, so spending
   reaches production good by good.
2. **How much to spend** (the saving decision), per cell per month:
   - **permanent income with habit**: target spending = c₀ + mpc_class × permanent income + habit × last year's spending; permanent income is
     an exponential average of real income (lever `hh.c1.perm_weight`);
   - **expected inflation** (adaptive from the cell's own price index) lowers real money balances held, raising spending when prices are
     expected to rise (lever `hh.c1.infl_sens`);
   - **the real interest rate** on deposits (from money, or finance after F1) shifts saving (`hh.c1.rate_sens`, small; the evidence for
     poor households is weak);
   - **credit and wealth** from finance (D30 F4, F5) when those links are live;
   - **the floor** stays: a cell never spends less than subsistence while it has money or credit (the existing distress order covers the rest).
3. **What to spend it on**: a **QUAIDS** (quadratic almost-ideal demand system, Banks-Blundell-Lewbel 1997) over the 25 groups: budget
   shares depend on log prices and log real spending (with the quadratic term, so goods can be luxuries at one income and necessities at
   another). Group price indices come from production's good prices. A **demographic** shifter (children's share, household size from
   demography) and a **community** shifter (diet: fish, meat, beef, rice) enter the intercepts. The LES floor stays as a protected
   minimum quantity for food groups.
4. **Durables in lumps**: radios, bicycles, sewing machines, later fans, watches, two-wheelers, televisions: a stock per cell; purchase
   is a hazard on (income above an entry line × credit × the good's price and availability gate, the D22 era gates), so spending on
   durables jumps, and ownership rates by class become an output (the encyclopaedia's "households with a radio" figures).
5. **Remittance households**: cells receiving remittances (migration today; K2 later) keep a higher saving rate on that income and
   spend more on housing and durables (lever; evidence from the Kerala Migration Surveys is for later decades, so 1950s use is weak).

## 3. The 25 groups (draft; C1-U1)
| Group | From production goods (examples) | Old LES |
|---|---|---|
| rice | milled rice | rice |
| other cereals and tapioca | wheat, tapioca, ragi | other_food |
| pulses | pulses | other_food |
| fish | fresh, dried fish | other_food |
| meat and eggs | meat, eggs | other_food |
| milk and milk products | milk, ghee | other_food |
| edible oils | coconut oil, gingelly oil | other_food |
| vegetables and fruit | vegetables, banana, fruit | other_food |
| sugar and jaggery | sugar, jaggery | other_food |
| spices and condiments | pepper, chillies, salt | other_food |
| tea and coffee | tea, coffee | other_food |
| prepared food and meals out | hotels, bakery | other_food |
| **toddy and arrack** | toddy, arrack (C2 splits) | other |
| **foreign liquor and beer** | (C2) | other |
| **tobacco** | beedi, cigarettes, leaf, snuff (C2) | other |
| clothing and footwear | mill cloth, handloom, footwear | clothing |
| fuel and light | firewood, kerosene, electricity | fuel_light |
| housing (rent and upkeep) | housing services, tiles, repairs | housing_services |
| durables | radios, bicycles, sewing machines (section 2.4) | other |
| household goods | soap, matches, utensils, aluminium ware | other |
| medical | medicines, doctors | other |
| education | fees, books | other |
| transport and communication | bus, boat, rail fares; post | other |
| entertainment and religion | cinema, festivals, offerings | other |
| other services | barbers, washermen, domestic help | other |

The mapping is a table (`params/hh_groups.csv`: good → group, share), checked to cover every consumer good once.

## 4. Data and calibration
- **Budget shares by income class**: NSS consumer expenditure rounds (from the 1950s; Travancore-Cochin and Madras state tables) and the
  Kerala household surveys. A researcher sweep (Sonnet `researcher`) collects them into `research/consumption/` with sources before any
  parameter is set. No numbers here until then.
- **Elasticities**: estimated from the NSS shares across classes (the Engel curves) where prices are missing; price elasticities from
  published Indian QUAIDS studies where they exist, otherwise judgement graded C. Every estimate is a lever.
- **Saving rate**: matched to the phase 3-4 household saving already calibrated (A-HH-S1, gross saving), so 1957-58 does not move when v2
  is live with the old parameters (the continuity test).

## 5. Continuity with approved years
Approved years (to 1958) replay exactly: v2 is shadow until a `hh.c1.live_from` date. In shadow it computes the 25-group spending and
the saving decision beside the LES and publishes `households.c1` with the differences. A **collapse test**: with the 25 groups merged back
to 6 and the QUAIDS terms set to the LES equivalents, v2 gives the LES's numbers within rounding.

## 6. Outputs
- `households.c1`: spending by group × class × division, ownership of durables, saving rate by class, the inflation expectation.
- Production's demand mix by good (replaces D23 L4's 6-good route once live).
- Indicators: the food share (Engel), the alcohol and tobacco shares (C2), durables per 100 households, the household saving rate.

## 7. Code
- `kerala_sim/world/kits/quaids.py` (shares, the integrability checks: adding-up, homogeneity, symmetry; negativity checked on the grid).
- `kerala_sim/world/kits/c1_spend.py` (the saving decision, durables).
- `households.py` gains a v2 branch behind the switch; `params/households_v2.yaml` and its levers.
- `tests/test_c1_consumption.py`: the collapse test; adding-up; a price rise in fish lowers fish quantity and raises its share only within
  the elasticity band; a fall in income raises the food share; a durable is bought in a lump and ownership never falls below zero; all
  switches off replay 1959 exactly.

## 8. Assumptions (to be logged A-C1-*)
- A-C1-1: QUAIDS with demographic and community shifters (B, method).
- A-C1-2: permanent income as an exponential average, weight 0.3 a year (C; lever).
- A-C1-3: adaptive inflation expectations (B; lever on the speed).
- A-C1-4: durables as an ownership hazard on income, credit and price (C).
- A-C1-5: remittance income has a higher saving rate (C; weak before the 1970s).

## 9. Decisions for the user
| Id | Question | Options | Recommendation |
|---|---|---|---|
| C1-U1 | Granularity | (a) about 25 groups (D27 Q-U7, approved); the draft list in section 3 | **(a)** with the section 3 list; changes welcome |
| C1-U2 | Demand system | (a) QUAIDS; (b) AIDS (no quadratic term); (c) keep LES with more goods | **(a)**: needed for goods that change from luxury to necessity as Kerala gets richer |
| C1-U3 | The saving decision | (a) permanent income with habit, inflation and rate terms; (b) keep the fixed class propensities | **(a)** |
| C1-U4 | Durables | (a) a stock per cell with lumpy purchase; (b) a spending group only | **(a)** |
| C1-U5 | Research first | (a) a researcher sweep of NSS budget shares before calibration; (b) calibrate on judgement now | **(a)** |
| C1-U6 | Live date | (a) shadow in 1959 and 1960, live 1961-01 after the user reviews a shadow report; (b) live from 1960-01 | **(a)** |
| C1-U7 | Community diet shifters | (a) yes (fish, meat, beef by community, from survey evidence); (b) no | **(a)**, graded by the evidence found |

## 10. As built (2026-11-19)
Built as sections 2-7 with the recommended answers (C1-U1 to U7, approved 2026-11-19). A-C1-1..10 in ENGINES.md; levers
`households_v2.*` (the file is `households_v2.yaml`, so the prefix is `households_v2` rather than section 2's `hh.c1`). Shadow from
1959-01, live 9999. The research sweep (R-C1, `research/consumption/R-C1-consumption-data.md`) found no 1950s NSS state tables, so the
base shares are the Alleppey 1958-59 industrial-worker budget (urban; prepared meals 11.9%), and the quadratic terms are 0 (AIDS).

Changes from the design, for the record:
- **A calibration window (A-C1-10).** The first trial fixed each cell's ratio in January, a harvest month; v2 then over-spent through the
  lean season and the 1959 saving rate fell from 6.7% to about 0. v2 now passes the LES through for 12 months (1959), then fixes the
  ratio on the year's means. With all switches as shipped, 1959 and 1960 replay exactly.
- **Cross-price construction (A-C1-7).** The Slutsky matrix is built negative semi-definite at the base; the own-price targets are hit
  exactly. Negativity holds from about Rs 8 to Rs 30 a head a month and fails far from the base (an AIDS property): shares are clipped there.
- The demographic shifter (children's share) is not built: no data (NEEDS-DATA). Durables' unit prices are placeholders (NEEDS-DATA).
- Group prices: production's December good prices (lagged `prod.goods`), equal weights inside a group, times the cells' index; rice
  carries the households' own open-market premium. Foreign liquor, arrack, cigarettes and entertainment have no production good yet.

**Shadow report, 1959-60 (non-canon):**
- 1959: v2 equals the LES (calibration). Food share 56-60% on the QUAIDS split against 54-57% from the LES's b shares; radios and
  bicycles 3.1 per 100 households, sewing machines 1.5, wrist watches 8.7; durables about Rs 7 lakh a month.
- 1960 shadow: v2 spends 2.3% less than the LES in the year (Rs 61,772 against 63,229 lakh): income grew about 9% and permanent income
  (weight 0.3 a year) follows slowly, so the saving rate rises (about 9% of income on the year against 7%). Expected inflation 2.5% by December.
- **Live trial from 1960-01 (not shipped):** December 1960 food share 53.7% to 57.6%, the 12-month poverty headcount 49.9% to 50.8%, Gini
  0.357 to 0.368, household saving in December Rs 169 to 859 lakh, bank loans 10% lower, imports Rs 61 lakh lower. Findings for the user
  before a live date: the food share shift (the urban worker base) and the slower spending growth (permanent income's weight). Levers:
  `households_v2.perm_weight`, `households_v2.groups.*`. Proposed live date stays 1961-01 (C1-U6) after the user's review.
