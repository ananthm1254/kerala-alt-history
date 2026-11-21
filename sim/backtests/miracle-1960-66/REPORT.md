# A short economic miracle, 1960-66? Growth probe (2026-11-21, not canon)

User (2026-11-21): "shape an economic miracle short-lived for the next 5-6 years, similar to that of some other economies ... see if
revenue, engines and household/business wealth keeps up ... find what needs to be done for this to happen. You can refute if it is not
realistic."

## Method
`tools/miracle_probe.py` from the approved end-1959 World, autonomous, one seed (seeds do not move the economy, C3), 1960 to 1966.
Nothing on disk changes. Table: `python tools/miracle_table.py backtests/miracle-1960-66 B L T LT`.
- **B:** the drafted 1960 steer (status quo).
- **L, levers only** (what a 1960 halt can set today), from the July 1960 budget:
  - Plan pace 1.5, market borrowing 0.45, foreign credit 0.30;
  - tilts to industry 1.6, power 1.4, transport 1.3;
  - a successor Plan of 8% of GDP;
  - the taxation engine's budget link live.
- **T, engine stand-in:** +2 points a year of TFP growth in every sector from 1961, added by hand. This is **not a mechanism**: it stands
  in for one the engine lacks (below), to see whether revenue, the balance of payments and households would carry faster growth.
- **LT:** both.

The probes ran after the A-CS-5b fix to the communal tension index (commit 26f9bafc); before it every 1961 run crashed.

## December figures
| | 1960 | 1961 | 1962 | 1963 | 1964 | 1965 | 1966 |
|---|---|---|---|---|---|---|---|
| Real growth, B | 5.2 | 1.9 | 2.8 | 0.3 | 2.5 | 0.4 | 4.1 |
| Real growth, L | 5.2 | 2.6 | 2.5 | 0.8 | crash | | |
| Real growth, T | 5.2 | 3.4 | 4.0 | 1.7 | 4.6 | 2.7 | 6.0 |
| Real growth, LT | 5.2 | 4.2 | 4.1 | 1.8 | 4.1 | 2.3 | 6.7 |
| Investment % GDP, B / L | 7.8 / 7.8 | 9.2 / 9.2 | 8.9 / 10.0 | 8.9 / 9.8 | 8.2 / - | 5.7 / - | 5.5 / - |
| Revenue % GDP, B / LT | 6.1 / 6.1 | 6.0 / 6.0 | 6.1 / 6.4 | 6.2 / 6.5 | 6.3 / 6.6 | 6.3 / 6.5 | 6.4 / 6.7 |
| Overall balance % GDP, B / L | -2.4 / -2.4 | -4.3 / -5.9 | -4.7 / -5.8 | -6.0 / -6.5 | -1.8 / - | | |
| Debt % GDP, B / L | 10.4 / 10.4 | 14.8 / 16.6 | 18.4 / 20.3 | 23.6 / 25.3 | 18.9 / - | | |
| Exports % GDP, B | 17.8 | 17.3 | 17.0 | 16.9 | 16.9 | 17.3 | 17.8 |
| RBK cover, months, B / L | 5.3 / 5.5 | 3.8 / 3.8 | 2.1 / 2.1 | 1.4 / 1.0 | 6.1 / - | 7.8 / - | 10.1 / - |
| Peg, INR per Kerala rupee, B | 1.0 | 1.0 | 1.0 | 0.833 | 0.758 | 0.626 | 0.626 |
| Unemployment (labour engine) %, B | 3.6 | 3.5 | 5.0 | 6.7 | 8.2 | 8.9 | 9.1 |
| Bank deposits / loans, Rs lakh, B | 10,775 / 3,372 | 11,851 / 3,476 | 12,322 / 3,629 | 13,749 / 3,388 | 19,776 / 3,994 | | |

## Findings
1. **The status quo has no boom and ends in a balance-of-payments crisis.**
   - Growth is 5.2% in 1960 (the harvest), then 1.9, 2.8 and 0.3.
   - The Annual Plan's deficits are largely created by the Reserve Bank: Rs 1,643 lakh of the 1960 budget's Rs 2,564 lakh in the preview.
   - These drain the reserves from 5.3 months of imports to about 1 month by mid-1963.
   - The RBK then devalues three times (November 1963 to 1965, 37% in all; peg 1.0 to 0.626 INR per Kerala rupee; the model's choice at
     an RBK fork, which the probe let stand: a steering run halts there). Consumer prices
     rise 30-49% a year in 1964, and unemployment reaches 9%.
   - The 1964-66 nominal figures (GDP, deposits, reserves, poverty) ride on that devaluation and inflation. Do not read them as growth.
   - The scale of the price response is unchecked (BUILDS-BEFORE-1961).
2. **The levers alone (L) add about half a point of growth and bring the crisis forward:**
   - cover 1.0 month in 1963, the deficit 6.5% of GDP, investment only 10% of GDP;
   - L crashes in 1964 with a complex number (queued).
3. **Revenue does not keep up.** Tax stays at about 6% of GDP in every run, even with the taxation engine's budget link live. A boom
   would be financed by the Reserve Bank, which is how the crisis comes.
4. **Exports do not respond.**
   - They are about 17% of GDP in every run, including T and LT.
   - Plantation, coir and cashew exports follow world prices and acreage.
   - Manufactures are priced off India's deflator, and nothing in the engine lets a cheaper or better Kerala sell more abroad.
5. **Household and business wealth.**
   - Household money (deposits) grows faster than GDP: 10,775 to 13,749 lakh by 1963, against GDP +6%.
   - Bank lending is flat: 3,372 to 3,388 lakh, so the banks lend out about a quarter of their deposits.
   - Saving piles up as idle deposits instead of funding firms.
   - No household net-worth or firm-equity stock is live: the finance links that carry them (K3) are off because of a lending fault.
6. **Even +2 points of TFP by hand (LT) gives about 4% a year in 1961-63, not 8-10%.**
   - Faster productivity raises output.
   - It does not raise investment (still 8-10% of GDP), exports or revenue, and the reserves still fall to 2-2.6 months in 1963.

## Why the engine cannot produce a miracle today
- **TFP** grows at India's frontier rate less 0.65 points (A-EC-G4). In sovereign mode the starting gap is 0 (`econ_pipeline.yaml`
  gap0), so there is no catch-up. The openness and infrastructure terms are in the docstring of `econ/production.py` only, not in the code.
- **Private investment** has no levers. The reinvestment shares and light-unit capital (`params/phase567.yaml`) and the firms' hurdle sit
  outside the lever tree. There is no tax holiday, no credit direction and no interest-rate response.
- **Credit:** the K3 finance links are off (bank lending 35% too low when on, D42).
- **Manufactured exports** have no price or quality response and no foreign-investment channel.
- **Saving:** C1's saving rule oscillates (D42), so it stays off.

## Verdict
**An East Asian 1960-66 miracle (8-10% a year) is not realistic for this Kerala.** The approved long-range outline already says so: its
export turn is c. 1966-72, after the Indian devaluation, with land reform as its precondition. The binding limits are:
- the reserves, which cannot carry the Plan already in force;
- revenue at 6% of GDP;
- investment under 10% of GDP;
- credit that does not reach firms;
- a peg to the Indian rupee.

Real comparators (secondary, [?]: `research/real/1960.md`) ran on investment of 22-27% of GDP with exports growing 20-47% a year.
**What is achievable:**
1. Avoid the 1963 crisis: a Plan the reserves can carry, and revenue that grows with it. Its growth cost is untested (no slower Plan was
   run); the June 1960 halt card shows the path for each pace.
2. Build the missing mechanisms in 1961-65, so that a boom is possible when the outline's turn comes, or earlier if the user moves it.
