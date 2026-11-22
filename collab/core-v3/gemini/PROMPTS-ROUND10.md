# Gemini prompts, round 10: growth and the external constraint (2026-11-22)

There are two prompts. Paste each into its own new chat: **Neon** for the design (A), **Hydrogen at medium** for the data (B). Save the raw text under `collab/core-v3/gemini/raw/`.

**Why:** the v3 baseline grows about 1.5% a year over 1962-71, with output per head falling. Reserves run out in 1966 and the Plan freezes. The user's direction is that 1966-71 should be miracle or near-miracle growth years before the oil shock. That must come from mechanisms, not from targets.

## Prompt A: Neon (design: a growth engine for a small open economy under a peg)

> I am building a monthly stock-flow-consistent simulation of an independent Kerala from 1962 onward (a kingdom on the Travancore, Cochin,
> Malabar and South Canara territory, about 23 million people in 1962, its own currency pegged to the Indian rupee, reserves at its own central
> bank; 13 production sectors, of which plantations, coconut and coir, cashew, fisheries and rice are supply-led and modern manufacturing and
> services demand-led; 450 household cells; a Five-Year Plan whose capital spending passes a project gate that rations FX, skills and
> finance; a literacy stock by cohort; unemployment of 8-13%). Every number must be a dated lever, every effect measured against a 1961
> baseline, draws only in ensembles, every flow through the ledger. In the baseline, exports grow about 1.5% a year nominal while world
> rubber and tea prices fall by about 30% over 1961-70, reserves run out by 1966, and output per head falls. Design the mechanisms by
> which such an economy could achieve East-Asian-style growth in 1966-73 (South Korea, Taiwan, Singapore; Ceylon and India as the low
> end), with equations, parameter ranges from the literature (cite), stability conditions and the slot in the monthly order:

1. **Export-led industrialisation:**
   - how new export lines open (light manufactures, processed commodities, rubber goods, coir products, marine products), with entry costs, learning and market access;
   - export share growth as a function of the real exchange rate, capacity, quality and policy (export incentives, export processing zones, foreign firms);
   - how fast export growth can be sustained, and its limits.
2. **Catch-up productivity:**
   - convergence towards a frontier, with absorptive capacity from literacy, skills and foreign investment;
   - learning by doing in manufacturing;
   - the Lewis surplus-labour mechanism: wages held down while the labour reserve lasts, the turning point, and profit reinvestment.
3. **Investment:**
   - private investment driven by profits, utilisation, the interest rate and expected demand;
   - public investment through the Plan, crowding in;
   - the savings constraint and foreign capital (foreign direct investment, loans, aid).

   Realistic investment shares of GDP on a miracle path, and how fast they can rise.
4. **The external constraint:**
   - the balance of payments under a peg;
   - import rationing by priority (food, drugs, intermediates, machinery, consumer goods);
   - a devaluation's pass-through and its effect on exports and inflation (the 1966 Indian devaluation as a case);
   - stabilisation credit and conditionality;
   - Thirlwall's law: the growth rate consistent with the balance of payments, and how export-led growth relaxes it.

   What rule should an unattended run follow when reserves fall below about two months of imports?
5. **The Plan's role:**
   - what the Plan's sector mix and size must be for growth to accelerate (heavy industry against light exports, infrastructure, human capital);
   - gestation lags;
   - completed projects raising capacity.
6. **Calibration:**
   - what growth, investment share, export growth and TFP growth the mechanisms should give at the low, mid and high plausible settings;
   - what Kerala's real 1960s (about 3% growth) implies for the low case;
   - which two or three levers carry most of the difference between India-like and Korea-like outcomes.
7. **Failure modes:**
   - Dutch disease from remittances;
   - wage-push once the labour reserve ends;
   - over-borrowing;
   - an exchange-rate overshoot;
   - what not to hard-wire.

## Prompt B: Hydrogen, medium (data: growth comparators and Kerala's industry, 1955-75)

> I need real data for a historical simulation. Mark every figure **reported** (with source) or **estimated** (with method); annual where it
> exists; CSV blocks.

1. **Kerala, 1955-75:**
   - state domestic product by sector, at constant prices;
   - factory output and factory employment (Annual Survey of Industries, Census of Manufactures);
   - industrial production by product (tyres, rubber goods, coir products, cashew kernels, fertiliser, aluminium, rayon, cement);
   - exports by commodity, separating abroad from the rest of India where possible;
   - the investment share, if estimated.
2. **Comparators, 1960-75 (South Korea, Taiwan, Singapore, Ceylon/Sri Lanka, India):**
   - real GDP growth, and growth per head;
   - the investment and saving shares of GDP;
   - export growth, and the manufactures share of exports;
   - TFP growth estimates (Young, Kim and Lau, Collins and Bosworth);
   - devaluations and their size and dates;
   - reserves in months of imports;
   - foreign direct investment and aid as a share of GDP;
   - literacy around 1960.
3. **India's 1966 devaluation:**
   - export and import volumes and prices, 1965-69;
   - the inflation that followed;
   - the aid conditions.
4. **Sources:** Kerala Economic Review, the Statistics for Planning, CSO, ASI, the Penn World Table, the World Bank World Tables, the IMF IFS, and the growth-accounting literature.

## Prompt C: Hydrogen, medium (data: Malaysia, 1957-2010)

The user's aim (2026-11-22): Malaysia is the realistic path for the kingdom, given the similarities (plantation rubber, then palm oil, a
multi-community society, export-led industry from about 1970). After 2000, the plan is a tech-led catch-up with South Korea and Taiwan.

> I need real data on Malaysia (West Malaysia/Malaya where the series start earlier) for a historical simulation. Mark every figure
> **reported** (with source) or **estimated** (with method); annual where it exists; CSV blocks.

1. **Growth:** real GDP growth, GDP per head (constant prices and PPP), and population, 1957-2010.
2. **Structure:** sector shares of GDP and employment (agriculture split into rubber, palm oil and other; mining and tin; manufacturing; services), by year or every five years.
3. **Investment and finance:** investment and saving shares of GDP, FDI inflows as a share of GDP, the public development spending of the Malaysia Plans (First to Eighth: size, sector mix).
4. **Trade:** export growth, export composition (rubber, tin, palm oil, timber, petroleum, manufactures, electronics and semiconductors), the free trade zones from 1971 (Penang, the Bayan Lepas electronics cluster) and their exports and jobs.
5. **External:** the ringgit's exchange rate and regime changes, reserves in months of imports, external debt; the 1985-86 recession and the 1997-98 crisis (capital controls, the peg at 3.80).
6. **Human capital and labour:** literacy and enrolment by level, 1957-2000; unemployment; the turning point for wages.
7. **Policy:** the New Economic Policy (1971) and its targets, the Heavy Industries Corporation (HICOM, Proton), the Multimedia Super Corridor (1996); TFP estimates (Collins and Bosworth, Young, the World Bank's East Asian Miracle).
8. **Sources:** the Department of Statistics Malaysia, Bank Negara annual reports, the Malaysia Plan documents, the Penn World Table, the World Bank WDI, and the growth-accounting literature.
