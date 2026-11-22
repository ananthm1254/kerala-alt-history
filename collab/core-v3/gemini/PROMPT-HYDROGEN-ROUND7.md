# Hydrogen, round 7: the prompt (paste everything below the line)

Split on 2026-11-22 from PROMPT-FINAL-ROUND.md: the data questions (its Q8-Q10, and the India price series from Q4). The review
questions went to PROMPT-NEON-FINAL.md.

---

Collect real historical data for a simulation of Kerala's economy, 1960-75. Real Kerala means the state within its 1956 borders, unless a
question names other areas.

Rules for every answer:
- Put every figure in a CSV table. Its header line starts with `region` or `year`, for example:
  - `region,year,series,value,unit,status,source`
  - `year,month,series,value,unit,status,source`
  Give each table a tag line just above it, such as `H1A. Debt per household by class`.
- The `status` column is `reported` (taken from a source) or `estimate` (yours; say in a note how you got it).
- Name a source for every row: author and year, or report and table, with a link if one exists. Never invent a citation.
- If no data exist for something, say so in a line, and do not fill the gap with guesses.
- After the tables, list anything inconsistent between sources.

**H1. Household debt (All-India Rural Debt and Investment Survey 1961-62, and the Reserve Bank's rural credit surveys).**
- Kerala's average debt per rural household, total and by class: cultivators by size of holding, agricultural labourers, artisans, other non-cultivators.
- The share of that debt owed to each lender: moneylenders, traders, landlords, relatives, cooperatives, commercial banks, government.
- Interest rates charged by each lender.
- The same for urban households, if the survey or the National Sample Survey has them.
- Kerala against the all-India average, for each figure.

**H2. Public pay, the tax base and central transfers, Kerala 1960-61 to 1970-71, each year.**
- Dearness allowance rates for state government employees, and the consumer price index they were linked to.
- State tax revenue by main tax (land revenue, agricultural income tax, sales tax, excise, stamps and registration, motor vehicles), and state income (NSDP) at current prices.
- Central transfers to Kerala: the share of central taxes, Finance Commission grants, Plan grants and loans, and other grants.

**H3. India's prices after the June 1966 devaluation.**
- India's consumer price index for agricultural labourers and for industrial workers, and the wholesale price index, monthly or quarterly, January 1965 to December 1968.
- The wholesale prices of imported fuel (kerosene, diesel) and machinery over the same months, if available.

**H4. Crop data** (real Kerala, unless stated).
- (a) Farm-gate value of tapioca, banana and plantains, pulses and vegetables in 1960-61, next to rice. Tapioca's harvest months, as the share harvested in each month.
- (b) Published estimates of the response of coconut planting or area to the copra or coconut price (elasticities, with the study and period). The share of non-bearing palms in the coconut area in the 1960s.
- (c) Coconut yield loss from root wilt, by district, 1960-80.
- (d) Rubber yield by tapping age and by clone (RRII 105, PB 86, unselected seedlings). Tapped area against total area, each year 1960-75.
- (e) Coconut, rice and tapioca area in Kanyakumari district, Shenkottai taluk and South Canara district, in 1960-61 or 1961.
