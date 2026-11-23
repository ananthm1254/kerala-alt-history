# Round 12 prompts: new cores the old-engine audit found missing (2026-11-23)

Source: `AUDIT-TRIAGE.md`, "Needs Gemini design". Send Neon (medium, chat mode) first; Hydrogen (medium, chat mode) can run in
parallel since it only gathers data. Save raw answers to `gemini/raw/neon-r12.txt` and `gemini/raw/hydrogen-r12.txt`, condense to
`NEON-ROUND12.md` and `HYDROGEN-ROUND12.md`.

## Prompt D1 for Neon (design)

You are designing extensions to a monthly stock-flow macro simulation of an independent Kingdom of Kerala (sovereign since
1947, population about 22.9 million at the end of 1961, a Westminster parliament, its own rupee and central bank, a planned economy similar
to India's but with stronger unions and literacy). The engine ("Core v3") is compact: each "core" is a small Python class with
`calibrate()`, `pre()` and `step()` called once a month, reads and writes a shared state, posts every money flow to a
double-entry ledger, and exposes every number a government might move as a dated lever (for example
`justice.police_per_lakh: {1962-01: 95}`). Each core has an on-switch; with it off, the economy path must be bit-identical.
Existing cores: households by cell (district x caste-community x class x settlement), demography by cohort, labour market,
production by 13 sectors, fiscal, finance and money, prices, trade, crops, plantations, urban, hazards (floods, landslides),
health, education, land tenure, politics (parties, sentiment, elections), legislature (Acts with dated effects), community
organisations (protest events, logged only), state capacity (capacity and leakage, a reporter).

Design these seven new cores, each in about one page, compactly and calibratable from 1960s data:

1. **Justice**: crime by broad type and district (property, violent, political, excise), reporting rate, police strength and
   clearance, courts' backlog and delay, prisons, police firings and custodial deaths, inter-party political killings (a
   self-exciting process). Drivers: unemployment, poverty, protest events, police per head, court budget.
2. **Environment**: forest cover by district and its loss to plantations, colonisation schemes, encroachment and reservoirs;
   Kuttanad salinity intrusion and its effect on the puncha rice crop; river sand mining; forest cover feeding flood and
   landslide hazard multipliers.
3. **Abkari (liquor)**: toddy, arrack and foreign liquor; licensed and illicit volumes; duty and price response; prohibition by
   district as a dated lever; the yearly shop rental auction; toddy tappers' employment; methanol poisoning incidents.
4. **Public payroll by cadre**: sanctioned posts per cadre (teachers, police, health, revenue, PWD, clerical) driven by service
   needs (school children, beds, population, roads), recruitment against the budget, vacancies, attrition, pay, and posts by
   community under a reservation quota with a merit pool.
5. **Hartals and protest consequences**: protest events turning into lost output days by sector and district, police
   response (links to justice), and a risk term in the firms' investment hurdle (strike, hartal, riot risk) plus a firm entry
   process.
6. **Fisheries**: fish stocks by group (a Schaefer model), three fleets (country craft, motorised, trawlers), a monsoon trawling
   ban as a lever, trawler-versus-country-boat clashes, prawn exports capped by cold-chain capacity.
7. **World price response**: Kerala as a large exporter of cashew, pepper, coir and rubber; how its export volume moves the world
   price (an inverse demand elasticity by good) and rival suppliers' response.

For each: state variables; monthly equations; links in and out of the existing cores (name them); money flows to post; levers
with suggested 1962 values; what to calibrate and from which kind of data; expected bands for Kerala 1962-75 so a test can
check them; red flags (results that mean a bug). Keep it compact enough to code in about 200-400 lines per core. Then rank the
seven by value for a realistic 1962-75 history and say which can share code.

## Prompt D2 for Hydrogen (data, 1955-1975, Kerala first, then India and Ceylon as comparators)

Gather sourced series (tables with year, value, unit, source) for:
1. Crime: cognisable crimes by head and district (Kerala Police / Crime in India from 1953), police strength, sanctioned posts,
   police firings, political killings, undertrial prisoners, pending court cases.
2. Forest: forest area and cover by district, area lost to plantations and colonisation, reservoir submergence, Kuttanad salinity
   and the Thottappally spillway, sand extraction if any.
3. Abkari: excise revenue by head, toddy and arrack volumes, number of shops, tappers employed, prohibition years, hooch tragedy
   deaths.
4. Public employment: state government employees by department, teachers, police, reservation quotas (Kerala's 1958 rules) and
   community shares of posts.
5. Hartals and strikes: man-days lost (Labour Bureau), number of strikes, hartal days if recorded.
6. Fisheries: marine landings by group, number of boats by type, mechanised boats introduced (Indo-Norwegian Project), prawn
   exports, trawler numbers.
7. World market shares: Kerala/India share of world cashew, pepper, coir and natural rubber exports, and price elasticity
   estimates from the literature.
8. FDI competitors, 1960-1985, for Malaysia, Singapore, Taiwan, South Korea, Ceylon/Sri Lanka and India: manufacturing wage
   in US dollars, manufacturing labour productivity, statutory corporate tax and tax-holiday length, real effective exchange rate
   index, strike man-days per 1,000 workers, export processing zone opening dates, and inward FDI by year; plus US and Japanese
   manufacturing FDI into developing Asia by year (the regional pool).

Mark estimates as estimates. Give one combined table per topic.
