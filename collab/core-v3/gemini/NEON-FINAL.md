# Neon, final review round (prompt PROMPT-NEON-FINAL.md)

Neon answered on 2026-11-22 (share link `zA70FlGQKIdb`). The raw text is `raw/neon-final.txt`; the tables are in `neon-final/`
(11 CSVs, plus `_prose.txt`). **The user asked Neon to answer Q1-Q7 only**, so Q8 (informal credit) and Q9 (pay, tax and aid) are
unanswered. One row of table 7A is malformed. Each figure below is Neon's recommendation unless it is marked as history. None is
built yet; each one goes to its engine's builds as a logged lever.

## Q1. Credit-deposit drift (tables 1A, 1B)

- **Diagnosis:** the fall from 0.31 to 0.16 is an artefact of the specification. Credit demand is a flow (0.55 of a month's output),
  while deposits are a stock that grows with the monetised deficit.
- **Recommendation:** make credit a stock target, in months of non-public output:
  - working capital on inventories 1.50 (range 1.20-2.20);
  - term investment credit 0.50 (0.35-0.80);
  - formal household credit 0.15 (0.10-0.20);
  - total 2.15.
- **SLR:** banks hold 0.28 of deposits in government securities (0.25-0.32).
- **Expected C-D path for the kingdom:** 0.34, 0.37, 0.41, 0.44, 0.47 (1962-66; an estimate).
- **History:** India's scheduled banks ran a C-D ratio of 73-80% in 1961-66 and an investment-deposit ratio of 27-31%. Kerala's
  commercial banks were at 65.8% in 1969.
- **Conflict:** the 1961-12 canon state is 0.31. Neon's path starts there and rises, so it fits the canon start.

## Q2. Rice price shortfall (table 2A)

The model reaches about 1.70 by 1966 against the real 2.34. Neon ranks four missing mechanisms, with their share of the gap in index points:

| Rank | Mechanism | Gap | Parameters |
|---|---|---|---|
| 1 | **Dual market.** PL 480 wheat is an imperfect substitute, and only the open market clears. | 0.30 | open-market elasticity 0.13 (not 0.28); wheat counts as 0.50 t of rice per t; open-market share 0.42 of rice |
| 2 | **Interstate cordon and smuggling.** | 0.20 | price wedge 0.25 over the Madras price |
| 3 | **Hoarding and speculative stocks.** | 0.14 | 5% of the home crop withheld in a crisis |
| 4 | **Substitutes and black-market feedback.** | 0.05 | |

The four together close the 0.64 gap. History: food articles rose 14.0% in 1965-66 and 41.5% in 1966-67, against 1964-65.

## Q3. Opinion scale (tables 3A, 3B)

- **Answer:** in a linear form the 10-14 point cap must win. A saturating form keeps both targets:
  - kappa_loss 1.15 and kappa_gain 0.42 for small shocks;
  - saturation scales of 4.0 (loss) and 2.0 (gain) flow points;
  - a 10% fall then peaks at 12.9 points.
- **A salience multiplier** of 1.35 on administered ration prices.
- Electoral anchors for India and Kerala are in 3B.

## Q4. Devaluation pass-through (tables 4A, 4B)

- **Pass-through floors:** landed import cost is a floor that demand cannot cancel. Fuel passes 0.80 of a devaluation through (it is
  canalised); licensed machinery passes 0.65.
- **Target for a 30% devaluation:** the CPI +8.5% after 12 months (7-11%), with real demand -3.0%.
  - Our model gives 14.1% (real-rate channels off) and about 17% (on), so it overshoots.
- **Elasticities:**
  - exports 0.30 in the first year and 0.80 in the long run;
  - imports -0.25 under quantitative restrictions.
- **History:**
  - India's June 1966 devaluation was 21.6% net for exports and 42.3% for imports, once export subsidies and import duties are counted.
  - India's CPI-AL (1960-61 = 100) went 159 (Apr 1966), 170 (Jun), 181 (Aug), 187 (Nov). The monthly series runs to 1967 in 4B.

## Q5. Wage-price loop gain (table 5A)

- **Diagnosis:** the low gain comes from non-tradables having only about 15% weight in the CPI. A gain of 0.15-0.22 needs nominal
  wages to feed into agriculture too, not only into non-tradables.
- **Labour cost share and import cost share by sector:**

| Sector | Labour share a_L | Import share a_T |
|---|---|---|
| Construction | 0.50 | 0.22 |
| Trade | 0.62 | 0.07 |
| Finance | 0.72 | 0.03 |
| Other services | 0.82 | 0.05 |
| Other traditional industry | 0.52 | 0.12 |
| Non-tradables, weighted | 0.65 | 0.10 |

- **Mark-up:** slope 0.25 on utilisation.
- **Economy-wide loop gain with farm wages:** 0.18.
- **Note:** Q4 says a devaluation raises the CPI too much, and Q5 says the overall CPI rises too little. They do not conflict: the
  devaluation is a level shock to import costs, while the shortfall comes from a missing wage spiral in agriculture.

## Q6. Reserve cover trigger (tables 6A, 6B)

- **Import window:** 6 months, not 12 (and not 3).
- **Three tiers:**

| Tier | Trigger (months of imports) | Licence cut |
|---|---|---|
| Caution | 3.0 | 15% |
| Stringent | 2.3 | 30% |
| Crisis | 1.8 | 45% |

- **The Plan:** new starts freeze at 2.3 months. Ongoing projects taper over 9 months to a local-currency floor of 0.55 of the
  baseline Plan.
- **History:** India ran at 2.22-3.27 months of total reserves in 1961-66, and only 1.03-1.98 months of liquid foreign currency.
  The emergency import squeeze came in 1964-65.

## Q7. Project gate (table 7A)

- **Skill shares:** engineers 0.05, technicians and overseers 0.14, skilled craftsmen 0.81. These are close to ours.
- **Headroom:** civil engineers 30% above Plan need. Specialised technicians 12% in 1961-62, rising to 22% in 1965-66.
- **Build times:** minor works (roads, social) 18 months, medium irrigation and industry 48, major hydro and dams 72.
- **Foreign-exchange commitment horizon:** 12 months for minor works, 21 for medium and major.
- **Sources Neon names:** Census 1961 Vol. VII (Kerala) Part II-B(ii) Table B-V for the 1961 stock by occupation; India's Third Plan need
  was 50,000 degree engineers and 90,000 diploma technicians.

## What goes where

- **Credit (finance.py):** the stock-target credit demand and the SLR. This could fix the C-D drift (V3-53/54 area).
- **Rice price (india.py, market_trade):** a dual-market rice block with the open-market elasticity, the cordon wedge and crisis
  hoarding. This is the biggest gap left in 1964-66.
- **Opinion (politics_core):** the saturating approval form and the ration salience.
- **Devaluation (rer.py, market_trade):** cost floors for fuel and machinery, and the elasticities. This bears on the pending
  devaluation decision.
- **Prices (production.py, market_trade):** sector cost shares and the agricultural wage link.
- **Reserves and the gate (finance.py, project_gate.py):** the tiered cover rule with a 6-month window, the Plan taper, and the build
  times.
- **Not answered:** Q8 (informal credit) and Q9 (pay, tax, aid). They can be asked in a later round if needed.
