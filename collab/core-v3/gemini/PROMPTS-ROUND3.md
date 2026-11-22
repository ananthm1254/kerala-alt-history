# Gemini prompts, round 3: new engines (2026-11-22)

Two prompts, both for Neon at medium. Each designs two engines, so the answers stay deep enough.

## Prompt 5: Neon, medium (labour relations; state capacity)

I am building a monthly stock-flow-consistent (SFC) simulation of Kerala as an independent small open economy, from the 1960s onward. It has:
- about 17 million people, plantation exports, a rice deficit, high literacy and strong unions;
- coalition politics with communist, Congress and community parties;
- one signed balance sheet; firms, households, banks and the state as sectors;
- flex-price food and cost-push non-tradables, with lagged wage indexation;
- a legislature that passes Acts, which change dated parameters ("levers");
- a government agent that picks bills and Plan spending.

Every number must come from the engine (the narrative layer never sets outputs), and every behaviour must be steerable by dated levers.

Please design two engines. For each give:
- the state variables;
- monthly equations I can code;
- parameter values and ranges, with the real 1960s-80s Kerala or Indian data to calibrate them;
- how it links to the existing sectors without breaking SFC consistency;
- the stability conditions;
- the failure modes, with guard rails;
- short pseudocode.

1. **Labour relations.**
   - Union density by sector: plantations, coir, cashew, factory industry, construction, headload work, agriculture, public services.
   - The party links of each union, and how unions compete with each other.
   - What triggers strikes and lockouts: the real wage gap, firm profits, inflation, a party in or out of power, election years.
   - Strike length, and the output and wage loss.
   - Gheraos and the headload workers' monopoly on loading charges (*nokkukooli*).
   - Settlement through tripartite bargaining, with dearness allowance (DA) formulas.
   - **Capital flight:** firms delay investment or move to other states when "labour militancy" is high, and the reputation decays only slowly.
   - Levers: labour laws, an industrial relations Act, police posture and the stance of the government in office.
   - Calibrate to Kerala's high mandays lost in the 1970s and the slowdown of factory investment.
2. **State capacity and implementation.**
   - Every Act or programme has an implementation path:
     - a lag before enforcement starts;
     - coverage that rises along a curve towards a ceiling set by administrative capacity;
     - leakage (programme money or goods lost to corruption or poor targeting);
     - resistance from the groups it hurts (landlords evading a land ceiling, benami transfers);
     - litigation that can freeze it.
   - Administrative capacity is a stock. It grows with training, pay, literacy and computerisation. It decays with patronage hiring, transfers and political instability, such as President's Rule.
   - Corruption is a stock, driven by rents (licences, controls, rationing), audit and press levers, and party competition.
   - Calibrate to the delay of Kerala's land reform: the Act of 1963-64, with vesting from 1 Jan 1970. Also to PDS leakage estimates and the slow spending of Plan funds.

Keep it concrete and compact.

## Prompt 6: Neon, medium (diffusion of new methods; culture industries)

Same model as above: a monthly SFC simulation of independent Kerala from the 1960s, with dated levers, an engine that owns every number, and a narrative layer that only describes.

Please design two more engines, with the same items for each:
- the state variables;
- monthly equations;
- parameters with ranges and calibration data;
- the links to existing sectors;
- stability;
- failure modes and guard rails;
- pseudocode.

1. **Diffusion of new methods.**
   - Adoption as S-curves for high-yield rice, chemical fertiliser, pump sets and tractors, rubber replanting with clones, mechanised fishing boats, and later electronics, computers and software services.
   - The adoption rate depends on profitability, credit access (formal and informal), extension services, literacy, neighbours' adoption (peer effects by region), farm size and tenancy security, and imported input supply (through the foreign-exchange gate).
   - Adoption raises sector productivity in the production table with a lag.
   - Include dis-adoption when prices collapse, and policy levers: subsidies, extension spending, research stations, import licences.
   - Calibrate to Kerala's slow, partial Green Revolution in rice (high-yield adoption share by year), rubber replanting schemes and mechanised boats in the 1960s-70s.
2. **Culture industries** (Malayalam cinema, publishing and the press, theatre, music and art).
   - The engine should produce countable output from economic and social drivers: films a year, studios, books and newspapers with their circulation, theatre troupes.
   - Drivers: literacy, income, urbanisation, cinema halls, censorship and tax levers (entertainment tax), state film awards and subsidies, competition from other-language films, and diaspora audiences.
   - It should generate named, dated "notable works and events" for an encyclopaedia, drawn by seeded random draws weighted by the state. Examples: a landmark film, a literary movement, a censorship controversy, a studio collapse. Every generated item must carry the engine run's id.
   - Calibrate to real Malayalam cinema output (films a year from the 1950s to the 1980s), newspaper circulation (Malayala Manorama, Mathrubhumi) and the growth of library and reading-room movements.

Keep it concrete and compact.
