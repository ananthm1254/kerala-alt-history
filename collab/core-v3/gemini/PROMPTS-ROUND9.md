# Gemini prompts, round 9: the remaining engines (2026-11-22)

There are five prompts. Paste each one into its own new chat:
- **Neon** for the four design prompts (A to D);
- **Hydrogen at medium** for the data prompt (E).

Save each answer's raw text under `collab/core-v3/gemini/raw/`. A Haiku scout condenses each one into `NEON-ROUND9-<A..D>.md` and `HYDROGEN-ROUND9.md`.

**Priority:** B (migration, needed before 1973) and C (shocks), then A, then D.

**What the project already holds,** so it is not asked again:
- the urban design (Neon round 4);
- the interest-group, skill-stock and Gulf-share design (Neon round 2);
- the health and education design (round 8);
- infrastructure, emigration, disaster, justice and environment data (Hydrogen round 6, prompts 12 and 13);
- the legacy World engines.

**The common preamble** (paste at the top of each Neon prompt):

> I am building a monthly stock-flow-consistent simulation of an independent Kerala from 1962 onward (a kingdom on the Travancore,
> Cochin, Malabar and South Canara territory, about 1.35 times real Kerala's population; 13 production sectors, 450 household cells by
> division x settlement x community x class, 80 taluk slots, a Plan with a project gate that rations FX, skills and finance, a ration system,
> a cohort demography kernel, an urban system, a political sentiment and election engine). Every number must be a dated lever, every effect
> measured against a 1961 baseline, draws only in ensembles (the plain run takes expected values), every flow through the ledger (no money
> created or lost). Give equations, parameter values with sources or stated ranges, stability conditions, the slot in the monthly order, and
> the outputs an encyclopaedia would cite (as indicators only: generate no names).

## Prompt A: Neon (design: infrastructure)

Design an **infrastructure engine** that sits beside the existing urban engine:

1. **Stocks by taluk:**
   - power: hydro capacity in MW, generation by month with the monsoon inflow, the grid and transmission losses, rural electrification;
   - roads by class (km, and surfaced share);
   - rail (km, and traffic);
   - ports (capacity, and the minor ports);
   - irrigation (net and gross irrigated area by source: canal, tank, well, lift);
   - piped water;
   - telephones.

   For each: the construction lag, unit costs at 1961 prices, depreciation and maintenance, and what happens when maintenance is short.
2. **The build process:**
   - Projects pass the existing project gate (FX, skills, finance).
   - How a completed project raises the stock.
   - Cost overruns and delays as hazards.
   - Hydro sites as a finite resource, and the environmental opposition to them.
3. **Effects:**
   - power on manufacturing capacity and on the diffusion of pumps and machines;
   - roads and rail on transport costs and market integration (the price gap between taluks);
   - irrigation on rice yields and second crops;
   - water on health;
   - congestion and shortages (power cuts) as rationing.
4. **Money flows:**
   - state electricity tariffs and the utility's accounts;
   - user charges;
   - capital spending heads;
   - imported equipment through the FX budget;
   - power sold to India.
5. **Calibration** for Kerala, 1961-1991: installed MW, generation in GWh, per-capita consumption, road km, irrigated area, villages electrified.
6. **Failure modes,** and what the engine should not hard-wire.

## Prompt B: Neon (design: migration and remittances)

Design a **migration and remittances engine**:

1. **Emigrant stocks** by skill group, destination and origin taluk:
   - destinations: Ceylon, Malaya and Singapore, Bombay and Madras, the rest of India, the Gulf, the West;
   - flows out, returns, deaths abroad;
   - chain migration through networks;
   - recruitment agents and their fees;
   - visas and destination demand as world-side levers (for example the 1973 and 1979 oil booms, and the Ceylon and Malaya restrictions of the 1950s-60s).
2. **Selection:**
   - who goes, by community, class, education and gender;
   - the effect on the home labour market (wage rises, labour shortages in construction and farming);
   - brain drain against skill upgrading.
3. **Remittances:**
   - per-emigrant amounts by destination and skill;
   - the share sent home;
   - the channels (formal through the banks against hawala), and which channel is used at what exchange-rate premium;
   - FX into the reserves;
   - which household cells receive them;
   - how they spend them: construction, land, gold, education, consumption.
4. **Internal migration:**
   - between taluks, and rural to urban (feeding the urban engine);
   - seasonal labour;
   - migrants from Tamil Nadu and the rest of India into Kerala as the wage gap opens.
5. **Return migration and shocks:**
   - mass returns (a Gulf war, a destination crisis);
   - the reintegration of returnees;
   - the housing and land price cycles that remittances drive.
6. **Calibration** for Kerala, 1961-1991:
   - emigrant stocks and remittances as a share of GDP;
   - the 1970s-80s Gulf build-up;
   - the 1987 and 1992 migration surveys, if known.

   The estimates disagree by two to three times. Say how to calibrate under that uncertainty.
7. **Failure modes:**
   - Dutch disease;
   - the remittance-driven construction boom and bust;
   - double counting with household income.

## Prompt C: Neon (design: shocks and the world boundary)

Design a **shocks and boundary layer**:

1. **A hazard catalogue as one mechanism:**
   - natural: floods, droughts, landslides, cyclones, coastal erosion;
   - epidemic;
   - industrial: strikes, lockouts, factory accidents;
   - social: communal incidents, language agitation;
   - financial: bank failures, chit fund collapses;
   - political: scandals, assassinations, defections.

   For each:
   - a base rate and the drivers that move it, for example rainfall, grievances and leverage;
   - the size distribution;
   - spatial targeting by taluk;
   - duration;
   - the plain-run expected-value treatment against the ensemble draw.
2. **Damage and recovery:**
   - capital stocks destroyed by sector and taluk;
   - lost output;
   - deaths and displacement through demography;
   - relief, reconstruction spending and aid as ledger flows;
   - insurance (crop, and the bodies that existed);
   - famine dynamics when rice is short.
3. **The world boundary:**
   - world prices, world demand and the exchange rates as dated paths with shocks: the oil shocks, the 1966 devaluation, commodity booms and busts;
   - India as a neighbour that negotiates: water sharing, trade treaties, border disputes, refugees;
   - foreign aid and loans;
   - "world fate": real-world events that happen regardless of Kerala, against events the kingdom's choices can change. How should the engine tell these apart and condition on the kingdom's state?
4. **Negotiations:** a bargaining model for treaties, wage settlements and centre-state-style disputes, with outside options and leverage.
5. **Calibration:** Kerala's disaster record 1924-1991 (the 1924 and 1961 floods, droughts, the 1961 landslide), strike and mandays-lost series, and epidemic deaths.
6. **Failure modes:**
   - correlated shocks;
   - counting a shock twice through several engines;
   - plain-run bias.

## Prompt D: Neon (design: environment, justice, science and research, sport)

Design four smaller engines, each of them compact:

1. **Environment:**
   - forest cover by taluk;
   - encroachment and plantation clearing;
   - soil erosion and its effect on yields;
   - the fish stock with open access and mechanised trawling (a stock-recruitment model, and the monsoon trawl ban as a lever);
   - sand mining and backwater reclamation;
   - water pollution from the coir retting and the factories;
   - the hydro-dam conflicts.
2. **Justice and policing:**
   - crime by type, driven by income, inequality, urbanisation and police strength;
   - court backlogs;
   - police and judicial spending;
   - land and tenancy litigation from the land reforms;
   - the effect on state capacity and on investment.
3. **Science and research:**
   - research institutions and spending;
   - agricultural research and extension, feeding diffusion;
   - scientists as a skill stock;
   - patents or their proxies;
   - a space or nuclear programme as an option, with its costs.
4. **Sport:**
   - participation and facilities;
   - talent pipelines by sport (football, athletics, volleyball, cricket);
   - league structures;
   - international results as draws from a talent stock;
   - spending and attendance.

For each: the links to the rest of the engine, a calibration for Kerala from 1961 to 1991, and the indicators an encyclopaedia would cite.

## Prompt E: Hydrogen, medium (data: gaps for the remaining engines, 1955-91)

I need real data for a historical simulation of the region:
- present-day Kerala;
- Dakshina Kannada and Udupi (old South Canara);
- Kanyakumari district;
- Shenkottai taluk.

Give Kerala and the other parts separately where the sources allow. Mark every figure as **reported** (with source) or **estimated** (with method). Give it annually where it exists, otherwise every five years, as CSV blocks.

1. **Power:**
   - installed capacity by station;
   - generation;
   - consumption by class;
   - villages electrified;
   - KSEB tariffs and finances;
   - power exported or imported.
2. **Transport and irrigation:**
   - road km by class;
   - motor vehicles;
   - rail km;
   - cargo at Cochin and the minor ports;
   - net and gross irrigated area by source;
   - the major and minor irrigation projects with their completion years.
3. **Migration before and after 1973:**
   - Keralite stocks in Ceylon, Malaya and Singapore, Bombay and Madras, 1951-71;
   - Gulf stocks;
   - remittances;
   - the 1987 Migration Survey results;
   - in-migration from Tamil Nadu.
4. **Disputes and disasters:**
   - industrial disputes and mandays lost, 1957-91;
   - floods, droughts and landslides with deaths and damage, 1955-91 (more before 1968);
   - epidemic deaths.
5. **Environment:**
   - forest area over time;
   - the fish catch by craft and the trawler numbers;
   - sand mining, if any figure exists.
6. **Justice:** crime by head, police strength, and court pendency, 1961-91.
7. **Earlier gaps:**
   - the land-reform implementation series year by year;
   - Plan outlay against spending, by Plan;
   - exports by commodity, split between abroad and the rest of India.
8. **Sources:**
   - Kerala Economic Review and Statistics for Planning;
   - KSEB annual reports;
   - CDS working papers (Zachariah, Mathew, Rajan, Nair);
   - the Census;
   - the Labour Bureau;
   - Forest Department statistics.
