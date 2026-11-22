# Gemini prompts (pasted by the user, 2026-11-22)

## Prompt 1: Hydrogen, medium (data)

I am calibrating an economic simulation of Kerala, India, for 1960-1966. I need real, sourced figures. For every number give the source (Kerala Economic Review, Kerala Budget papers, Finance Commission reports, NSS rounds, Census, RBI Bulletin, Planning Commission, Statistical Abstract of Kerala, academic papers) and mark it as (sourced), (derived) or (estimate). Say plainly when no figure exists. Return each section as a CSV block with a source column, then short notes.

1. **Taxes and transfers, 1961-62 to 1966-67, by fiscal year:** Kerala's own tax revenue split into sales tax, agricultural income tax, land revenue, excise, stamps and registration, motor vehicles and other; the rate changes in each (sales tax rates, agricultural income tax slabs, land tax changes) with dates; the central share of taxes and grants (Third and Fourth Finance Commission awards), and Plan assistance; the state's revenue and fiscal deficit.
2. **Rice, 1961-1967, by year:** the central allotment of rice (and wheat) to Kerala in lakh tonnes, against what was asked for; Kerala's own rice output; the statutory/informal ration per adult per day or week and when it was cut (the 1964-66 crisis); open-market and ration prices of rice.
3. **Unemployment, 1961-1967:** Kerala unemployment and underemployment rates by year from NSS rounds or the live register (employment exchange registrations), with the definition used; labour force participation rates by age and sex from the 1961 Census.
4. **Growth and prices, 1960-61 to 1966-67:** Kerala state domestic product by sector (agriculture, plantations, fisheries, manufacturing, construction, trade, services) at constant prices, with growth rates; gross capital formation or Plan outlay as a share of SDP; the Kerala CPI for agricultural labourers and the working-class CPI by year; agricultural wage rates by year; and an explanation, with sources, of what drove the 1964-66 price spiral: the food shortage, imports, the 1966 devaluation (and expectations of it), wage changes, deficit financing.
5. **Legislation, 1962-1966:** the main Kerala Acts and Ordinances (land reform amendments, tax Acts, labour, education, cooperatives, rationing/food control), with dates, the subject and the economic effect of each. Include the periods of President's Rule.
6. **Land and literacy, 1960-1967:** the rent paid by tenants to landlords (in money or in paddy per acre) and any estimate of the total tenant surplus; agricultural land prices per acre by year or for any years available, by region; adult literacy for 1961 and 1971 (Census) and any surveys in between.

## Prompt 2: Neon, medium (design)

I am building a monthly stock-flow-consistent (SFC) simulation of a small, open, food-importing economy: Kerala in the 1960s, about 17 million people, rice-deficit, plantation exports (tea, rubber, coffee, spices, coir, cashew), a large non-tradable services and construction sector, a state government that runs deficits, and money and banking with reserve and liquidity ratios. The model has one signed balance sheet, households that spend from buffer stocks, Armington imports with a balance-of-payments identity, credit limited by capital and reserve ratios, and monthly tax collection. Tradable prices are set by world prices times the exchange rate. Wages are partly indexed to the cost of living (indexation share is a lever).

The problem: **non-tradable prices barely move.** Over 1962-66 the model's nominal output grows only 7% while the real record (and my older engine) shows about 45%, because the real Kerala CPI for agricultural labourers rose about 32% from 1960-61 to 1964-65 in a food-led spiral.

Please design the price formation for non-tradables (and for domestic food when supply is short):

1. Compare a **cost-push mark-up** (price = (1 + mark-up) × unit labour cost plus input cost, with partial monthly adjustment) against a **demand-supply adjustment** (price moves with excess demand or capacity utilisation), and recommend how to **blend** them.
2. Give the equations in a form I can code monthly, with suggested parameter values and ranges (mark-up, speed of adjustment, weight of the demand term, wage-indexation lag), and say what data would calibrate each.
3. Show how a rice-supply shock plus wage indexation produces a 1964-66 style spiral (about +30% over 4-5 years) and then settles, **without explosive instability**. State the stability condition, for example on the product of the indexation share and the food share of the CPI.
4. Say how the price level should feed back to money demand, credit, interest rates and government revenue so the model stays stock-flow consistent.
5. List the main failure modes (oscillation, runaway inflation, price stickiness) and the guard rails against each.

Keep it concrete and compact, and finish with a short pseudocode block for one monthly step.
