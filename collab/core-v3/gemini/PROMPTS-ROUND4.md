# Gemini prompt, round 4: the urban engine (2026-11-22)

One prompt for Neon at medium. It asks for one engine only, so the answer goes deep enough.

## What exists now (for Claude, not for Gemini)
- **Legacy demography** holds people by division × settlement class (rural, town, city) × age × sex.
  - `world/engines/migration.py` moves rural people to towns and town people to cities each month.
  - The rates are statewide: rural → town 0.27% a year and town → city 3.0% a year. They are scaled by the job chance (unemployment against its 1952 level). There is an optional factor per division.
  - Its anchor is the urban share: 15.1% (1961), 16.3% (1971) and 18.7% (1981).
- **Politics geography** keeps a static urban share for each of the 76 taluks, from Census 2011. One statewide `urban_factor` scales these shares to the year. They are used only to draw the seats.
- **So no taluk has its own dynamic urbanisation.** Core v3 has no urban sector at all.
- **Canon:** the Second Plan's four coastal urban centres (Cochin, Calicut, Trivandrum, Mangalore, one in each division) get Rs 1,200 lakh. That money covers industrial land and sheds, water and drainage, workers' housing, town roads, port-side works and a town-planning trust in each centre (timeline/1958/11.md; build T-0132).

## Prompt 7: Neon, medium (urban system)

I am building a monthly stock-flow-consistent (SFC) simulation of Kerala as an independent small open economy from the 1960s to the present. It has:
- about 23 million people in 1962, growing about 2.2% a year then (the kingdom covers today's Kerala plus South Canara);
- 76 taluks in four divisions;
- one signed balance sheet, with households, firms, banks, the state and an informal credit sector;
- a production table by sector: rice, plantations, coir and cashew, fishing, factory industry, construction, trade, transport, public and other services;
- flex-price food, cost-push non-tradables and lagged wage indexation;
- a project gate for Plan investment, with foreign-exchange and skill rationing and work in progress;
- dated policy levers, and a legislature and government agent that change them.

Every number must come from the engine (the narrative layer never sets outputs), and every behaviour must be steerable by dated levers.

Please design an **urban system engine**. Give:
- the state variables;
- monthly or annual equations I can code;
- parameter values and ranges, calibrated to real data;
- the links to the existing sectors without breaking SFC consistency;
- the stability conditions;
- the failure modes, with guard rails;
- short pseudocode.

**Requirements**
1. **The unit is the taluk** (76 of them, with towns and cities inside them). Each taluk has:
   - an urban population and a rural population;
   - urban land and its price;
   - housing stock;
   - infrastructure stocks: water, sewerage, roads, power, transit;
   - urban employment by sector.

   Larger urban areas can be **agglomerations spanning several taluks** (for example Greater Cochin). Design how an agglomeration forms and how it is tracked.
2. **Agglomeration economies.**
   - Productivity in high-productivity sectors (factory industry, finance, trade, IT and software later, higher services) rises with the effective size and density of the urban area. Use something like A = A0·(effective size)^ε, with ε by sector.
   - Congestion costs grow with size and fall with transport and infrastructure stocks.
   - Give literature values for ε by sector and for the congestion terms. Calibrate to the Indian evidence, or to developing-country evidence where Indian is lacking.
3. **What drives urban growth.**
   - Firms in each sector choose where to locate. They weigh agglomeration productivity, land and wage costs, infrastructure and port access, and the project gate's industrial investments.
   - People migrate from rural areas to towns, and between towns, on the expected-income gap (Harris-Todaro, with informal-sector absorption), amenities, housing costs and networks of earlier movers.
   - Growth anchors to industrial investment, public investment and services growth, not to a fixed trend.
   - **Seeded growth poles:** a Plan can designate growth centres with a dated package of industrial land, sheds, water, drainage, workers' housing, roads, port works and a planning authority. The package raises infrastructure stocks and attracts firms. If the fundamentals are weak, it can fail.
   - **Organic emergence:** new towns and cities can arise where the fundamentals pull, for example around a new port, a dam, an industrial estate or a highway junction. Give a census-town rule for when a place counts as urban.
4. **The city-size distribution.**
   - The real cities stay, and the engine may grow megacities.
   - The country should stay **polycentric, like Germany rather than Korea or Japan.** No primate city should swallow the system.
   - Give a lever for the target shape, for example the Zipf exponent or the primacy ratio. Explain which forces push the distribution towards primacy and which towards polycentrism: a decentralised fiscal system, regional universities, rail and road networks, and capitals spread across divisions.
   - Show how to make it **emerge from these forces** rather than be imposed. If a cap is needed as a guard rail, say how to apply it without fudging outputs.
5. **The urban mechanics**, each as stocks with investment, depreciation and funding through the SFC accounts:
   - **Housing:** formal and informal (slum) stock, construction, rents and house prices; a housing finance link to banks and informal credit; public housing schemes.
   - **Urban land:** supply from conversion of farmland, the conversion of paddy land and the paddy-protection levers, the price, land-value capture, and town-planning schemes.
   - **Transport:**
     - intra-urban: buses, suburban rail and metro later;
     - inter-urban: roads, rail and ports.
     - Travel time shapes the effective size of a city, so better transport raises agglomeration without raising density.
   - **Infrastructure:** water, sewerage, power and solid waste. Each has a capacity per head and quality that shortfalls reduce, which feeds health and amenity.
   - **Municipal finance:** property tax, transfers from the state, municipal borrowing, and the planning trusts' land sales.
6. **Kerala specifics.** Kerala's settlement is a **rural-urban continuum**: dense, dispersed houses along roads and the coast, with the census-town boom of 2001-11. Design the definition rule so the engine can reproduce it.
7. **Calibration data.** Give the real data I can calibrate to:
   - Kerala's urban share by census, 1951-2011;
   - the population of the major cities (Thiruvananthapuram, Kochi, Kozhikode, Thrissur, Kollam, Kannur, Mangaluru) by census;
   - the number of census towns;
   - the land-price and rent series that exist;
   - India's and other countries' Zipf exponents;
   - Germany's city-size distribution as the target shape.
8. **Outputs** for an encyclopaedia: the city populations by year, the rise of named cities and suburbs, the dates of new towns, and the city rankings. Every generated named place must come from a seeded, state-weighted draw that carries the engine run's id. New places use real place names where real ones fit.

Keep it concrete and compact.
