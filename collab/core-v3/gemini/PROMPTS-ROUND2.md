# Gemini prompts, round 2 (2026-11-22)

## Prompt 3: Hydrogen, medium (data and checks)

I am calibrating an economic simulation of Kerala, India, for 1960-1967. I need real, sourced figures. For every number give the source (Kerala Economic Review, Statistical Abstract of Kerala, Kerala Budget papers, Food Department reports, RBI Bulletin, RBI Report on Currency and Finance, Statistical Tables relating to Banks in India, Commodity Boards (Tea, Rubber, Coffee, Coir, Spices), Cashew Export Promotion Council, Census, NSS, academic papers) and mark it as (sourced), (derived) or (estimate). Say plainly when no figure exists. Return each section as a CSV block with a source column, then short notes.

1. **Rice rationing, 1961-1967, by quarter or month where possible:**
   - the number of ration cards and the adults covered, before and after statutory rationing began;
   - the ration due per adult;
   - the rice and wheat actually issued through ration and fair-price shops, against the quantity due;
   - Kerala's procurement of paddy under the levy;
   - rice stocks held by the state and the Food Corporation in Kerala (or months of consumption);
   - the open-market price of rice by month, 1964-1967.
2. **Cost structure of non-tradable sectors** (construction, trade and hotels, transport, other services) in Kerala or South India around 1960-66, from input-output tables, the Annual Survey of Industries, or NSS enterprise surveys: the shares of wages, traded or imported inputs, and food in the value of output; and the gross margin or operating surplus as a share of output.
3. **Exports and trade, 1960-61 to 1967-68:**
   - Kerala's exports by commodity (tea, coffee, rubber, pepper, cardamom, cashew kernels, coir and coir products, marine products), in value (Rs crore) and volume, with world or unit prices;
   - the shares sold abroad and sold to the rest of India;
   - how the 6 June 1966 devaluation passed through to rupee prices and volumes;
   - what Kerala bought from the rest of India (rice, cloth, manufactures) where any estimate exists;
   - any estimate of remittances into Kerala from the rest of India, Ceylon, Malaya, the Persian Gulf and elsewhere, before 1970.
4. **Banking and credit, 1960-1967:**
   - scheduled commercial bank deposits and advances in Kerala by year, and the credit-deposit ratio;
   - the number of bank offices;
   - the RBI Bank Rate, the cash reserve ratio and the statutory liquidity ratio, with dates of change;
   - lending rates of banks, co-operatives and moneylenders;
   - the size of chitties (kuries) and moneylender credit in Kerala (registered chitty turnover, the Rural Credit Survey or All-India Rural Debt and Investment Survey);
   - the failure of the Palai Central Bank (1960) and its effects.
5. **Checks on your earlier answer.** Confirm or correct each, with sources:
   - (a) statutory rationing in Kerala began on 1 November 1964;
   - (b) a Kerala Bandh on 28 January 1966 over the rice ration cut;
   - (c) central grants to Kerala of Rs 28.99 crore in 1966-67: does this include Plan grants;
   - (d) whether Gulf or other foreign remittances were material to Kerala's economy or land prices before 1970;
   - (e) the male paddy field wage of Rs 1.82 a day in 1960-61 and Rs 3.66 in 1966-67, against your note of an 80% rise.

## Prompt 4: Neon, medium (design)

I am building a monthly stock-flow-consistent (SFC) simulation of Kerala as an independent small open economy from the 1960s onward. It has:
- about 17 million people, rice-deficit, with plantation exports;
- its own currency and central bank, with a Bank Rate and cash reserve and liquidity ratios;
- a state that runs Five-Year Plans;
- India as a large neighbour;
- one signed balance sheet, buffer-stock households and Armington imports with a balance-of-payments identity;
- credit limited by capital and reserve ratios;
- prices: flex-price food, cost-push mark-up non-tradables, and lagged wage indexation.

Every number must come from the engine (the narrative layer never sets outputs), and every behaviour must be steerable by dated parameters ("levers").

Please design these four pieces. For each, give equations I can code monthly, suggested parameter values and ranges with the data to calibrate them, the stability conditions, the failure modes with guard rails, and short pseudocode.

1. **Project gate for new capacity** (factories, dams, ports, plantations, hospitals).
   - Each project has a blueprint: total cost split into local and foreign-exchange (FX) parts, a build time, skilled labour needed by grade (engineers, technicians, skilled workers) during construction and operation, and the output or service it adds when it is finished.
   - How should projects queue?
   - How should scarce FX and skilled labour be rationed between them? Costs and delays must follow when they are short.
   - How should finished projects add capacity to the production table?
   - How should the stock of skilled labour grow from education and migration?
2. **Real exchange rate and Dutch disease.**
   - Remittance inflows (rising sharply from the 1970s with migration to the Persian Gulf) and export booms raise demand for non-tradables. That raises their prices and wages and squeezes the tradable sectors (agriculture, plantations, manufacturing).
   - How should this work with a managed exchange rate and reserves?
   - Give the stability condition and the parameters, such as the share of remittances spent on non-tradables and the elasticity of labour moving between sectors.
3. **India as a neighbour that makes decisions.**
   - India sets its rice exports to Kerala, its tariffs and its border rules.
   - Each of these should respond to India's own harvest, its politics and its relations with Kerala, with rules that are simple, steerable and plausible.
   - How should India's choices enter Kerala's rice balance and trade?
4. **Interest groups and informal credit.**
   - (a) Groups: landlords, planters, industrial and agricultural unions, tenants, caste and religious communities, Gulf households. Each needs clout from its wealth, its numbers and the franchise, which decays and grows. That clout should feed the government's choice of bills and the votes on them.
   - (b) An informal credit sector (chitties and moneylenders) alongside formal banks:
     - how it is sized;
     - its interest rate set against the bank rate;
     - default and contagion (for example, a chitty or small-bank collapse);
     - how it loses ground as banks spread, keeping the SFC accounts exact.

Keep it concrete and compact.
