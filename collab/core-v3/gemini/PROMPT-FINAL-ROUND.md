# Final Gemini round: the combined prompt (archived)

**Superseded 2026-11-22:** split into PROMPT-NEON-FINAL.md (review) and PROMPT-HYDROGEN-ROUND7.md (data). Kept for the record; do not paste.

Built 2026-11-22 from DESIGN-VS-GEMINI.md (open questions 1 and 3-11; 2 is superseded) and CROP-LAYER.md section 7. Where the crop
layer (V3-62 to V3-65, on by default) changed a number, the prompt gives the current figure.

---

You are advising on a monthly stock-flow-consistent simulation of the economy of an independent Kingdom of Kerala, 1962-66.
- The kingdom has 22.89 million people in December 1961, 1.354 times real Kerala. It includes South Canara, Kanyakumari and Shenkottai, in 76 taluks.
- It has its own currency, pegged to the Indian rupee at the start, and one aggregate commercial bank.
- Money is in Rs lakh a month unless stated.
- The model starts from an approved December 1961 state, and its 1962-66 path is compared with real Kerala and India.

Answer each of the ten questions below in turn. For each one:
- Give your reasoning briefly, then the numbers.
- Put every number we can use in a CSV table. Its header line starts with `region` or `year`, for example:
  - `region,parameter,value,unit,low,high,source`
  - `year,series,value,unit,source`
  Give each table a tag line just above it, such as `Q3A. Rice price mechanisms`.
- Name a source for every figure: author and year, or report and table.
  - If a figure is your own estimate, write `estimate` in the source column and say how you got it.
  - Never invent a citation.
- If no evidence exists, say so, and give a reasoned range instead.

**Q1. Credit-deposit drift.**
- Bank loans to firms start at Rs 3,530 lakh against deposits of Rs 11,391 lakh: a ratio of 0.31, fixed by the 1961 state.
- Credit demand is 0.55 of a month's non-public output, falling with the lending rate (elasticity 0.4).
- The supply caps never bind: the capital-adequacy limit is 5,500-10,000 and the liquidity limit 5,700-6,500, and loans stay at 0.5-0.6 of the cap.
- The government's deficit is monetised (notes rise 58% in five years), so deposits grow and the ratio falls to about 0.16 by 1966.
- An earlier answer of yours gave a band of 0.50-0.70.

Questions:
- Should credit demand include investment finance, working capital on inventories and formal household credit? By how much?
- Or is a falling ratio the right behaviour for a deficit-financed economy with administered interest rates in the early 1960s?
- What ratio path would you expect for 1962-66? Indian scheduled-bank and Kerala figures, if they exist.

**Q2. Rice price shortfall.** The model has:
- central rice and PL 480 wheat entered as multiples of the kingdom's own 1961 central import (220 kt): about +900 kt a year of rice and wheat by 1965, against about 500 kt of private inflow lost from the Southern Rice Zone;
- the real central rice of 1964-66: 435, 720 and 752 kt (real-Kerala units);
- a home crop of 11.21 lakh t (1964-65), falling to 9.97 lakh t (1965-66);
- a rice own-price elasticity of 0.28.

Its open-market rice price reaches about 1.7 by 1966 (1961 = 1), against the real 2.34.
- What mechanisms make the real price rise so much more? For example hoarding and speculative stocks, a black-market premium, interstate movement controls, or a shift to costlier substitutes.
- Rank them by size, and give parameter values.

**Q3. Opinion scale.**
- Your approval equation with kappa_loss 1.20 and kappa_gain 0.45 gives a 10% permanent fall in living standards a peak approval loss of 39 points. You also asked for a cap of 10-14 points.
- We scaled the kappas to 0.38 and 0.14, so a Rs 2 a maund ration price rise now gives about a third of your test effect.

Questions:
- Which of the two targets should win?
- Give a consistent pair of kappa values, plus a rule that satisfies both: a cap, a saturating function or a different half-life.
- What evidence on Indian state elections or price protests fixes these values?

**Q4. Devaluation pass-through.**
- A 30% devaluation in June 1962 raises the CPI 14.1% after 12 months with the real-exchange-rate channels off.
- With the channels on (exports expand), it was about 17%.
- Your target was 7-11%.
- Fuel rises 7% and machinery 9%, against your 18-22%.
- Demand falls to 0.8 of supply, and the price rule pulls domestic prices down.

Questions:
- Should import-price pass-through to tradables be a level that demand cannot cancel?
- Should a devaluation cut real demand or raise it in a small open economy under import licensing in the 1960s?
- What are the right export and import elasticities?
- What was India's CPI path after the June 1966 devaluation, month by month or quarter by quarter?

**Q5. Wage-price loop gain.**
- Non-tradable unit cost uses wage indexation of 0.70, a labour-cost weight a_L of 0.55 and an import-cost weight a_T of 0.15. These are our guesses; you gave no values.
- The loop gain is 0.059, against your 0.21.
- The model's CPI rises about 14% from 1962 to 1966 (annual means), against CPI-AL +50%.

Questions:
- What are reasonable values of a_L and a_T for Kerala's non-tradable sectors (construction, trade, finance, other services, other traditional industry)?
- Should utilisation raise the mark-up faster than 0.30 in a rice-shortage year?

**Q6. Reserve cover trigger.**
- The rule fires at 3.25 months of imports, on a 12-month import window. The cutover value is 3.74.
- Your 4.0 on a 3-month window would fire in month 1 (cutover 4.08).
- Licence cuts reach 40%, and the Plan freezes to overhead when free reserves reach zero.

Questions:
- What trigger, window and licence-cut pattern fit a 1960s Indian-style import-licensing regime?
- How fast should Plan spending slow when reserves run short?

**Q7. Project gate.**
- We have no data on graded construction labour.
- The skill stock is set 30% above the Plan's need: engineers 5%, technicians 15%, skilled workers 80%.
- Build times are 24-48 months, and the foreign-exchange horizon is 12 months.
- All of these are guesses.

What stocks and lags would you use for Kerala 1961-66, and where is the evidence?

**Q8. Informal credit level.**
- The model's informal household debt is Rs 5.4 crore, an 80% share, because formal household debt is only Rs 134 lakh.
- A per-household figure from the All-India Rural Debt and Investment Survey 1961-62 implies about ten times more.

Questions:
- Should household debt be rebuilt from the survey, as debt per household by community, class and division?
- Should it then feed consumption and the poverty measure?
- Give Kerala's figures by class if the survey has them.

**Q9. Public pay indexation and the tax base.**
- Government dearness allowance follows prices at 0.5; your earlier value was 0.75.
- Tax buoyancy is 1.1, a guess: revenue +62% against nominal GDP +45%.

Questions:
- What were Kerala's real values for 1962-66?
- How should central transfers (Finance Commission awards and Plan grants) enter, as a dated lever? Give Kerala's 1962-66 receipts.

**Q10. Crop data** (real Kerala, unless stated):
- (a) The farm-gate value of tapioca, banana, pulses and vegetables in 1960-61, against rice. Tapioca's harvest months.
- (b) Published elasticities of coconut planting to the copra price. The non-bearing share of the 1960s coconut area.
- (c) Coconut yield loss from root wilt, by district, 1960-80.
- (d) Rubber yield by tapping age and clone (RRII 105, PB 86, unselected seedlings). Tapped area against total area by year, 1960-75.
- (e) Coconut, rice and tapioca area in Kanyakumari district, Shenkottai taluk and South Canara district in 1960-61 or 1961.
