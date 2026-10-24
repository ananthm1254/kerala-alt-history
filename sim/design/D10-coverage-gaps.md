# D10. Coverage audit: what the deep design still leaves out (proposed, 2026-10-24)

*Status: **approved by the user 2026-10-24**, with the phase placement below. Asked by the user after D9: "What all other
gaps are missing?"*

## How the audit was done
I checked the approved D0 design and the D9 proposal against three lists:
1. **SPEC.md goal 2's domains**: political, military, diplomatic, economic, fiscal, social, caste, religious,
   demographic, migration, education, health, culture, sport, science, infrastructure, environment, geography, law.
2. **What a country's encyclopaedia actually covers**, using the headings of a national "outline" page (geography,
   history, politics and government, economy, society, culture). Sri Lanka was the reference.
3. **The knock-on chains** a reader would expect to see (interaction matrix D4): for each, "which engine would
   carry this?"

**What counts as a gap.** A gap is something no engine in D0, D9 or the ENGINES-ROADMAP catalogue owns, or owns only
as a fixed input. Items already planned (health, education, media, sport, defence and so on) are not repeated here
unless the plan misses an important part of them.

## Tier 1: structural gaps (cheap now, costly to retrofit; decide before or during phase A–B)
| Id | Gap | Why it matters | Proposal | Where |
|---|---|---|---|---|
| G-1 | **Cities with identity** | the user's point: cities are generic | city profiles and memory, siting competition | D9 §4.4a |
| G-2 | **Settlement classes** (rural, town, city) | urbanisation is a fixed 2011 path | place axis taluk × u | D9 §4.1 |
| G-3 | **A gazetteer of places** below the taluk: villages, temples, churches, mosques, markets, landmarks | every event needs a real place name; K8 casting needs home places | `sim/places/gazetteer.csv` from Census 2011 village names and the existing wiki places; events draw a place inside their taluk | D1, E-1 |
| G-4 | **The three natural zones** (coast, midland, highland) | crops, fisheries, landslides, settlement and the plantation frontier all follow them | taluk zone shares by area | D1 (one field), B-1 |
| G-5 | **Travel time between taluks** (roads, rail, waterways, coastal shipping) | market access, city hinterlands, migration, relief logistics | a taluk-to-taluk matrix by mode, improved by infrastructure projects | D-infra, needed by D-urban |
| G-6 | **Inter-industry links** (input–output table) | a coir slump should hit transport, trade and banks; today the economy has a margins stand-in | a 13-sector IO table scaled back from the real Kerala IO tables, in `econ_m` | econ (B or D) |
| G-7 | **Formal and informal work** | most workers were casual or self-employed; unions and minimum wages reach only part | a formality split inside the activity shares | D1, B-4 |
| G-8 | **People coming into Kerala** | the design tracks Malayalis abroad, not Tamil and other Indian workers in Kerala (arc D's work permits), refugees or returnees as a stock | an immigrant stock by origin, with permits and rights by param | D1 §2.4, D-mig |
| G-9 | **Local government** (panchayats, municipalities) | services, local taxes, local elections, later decentralisation | ledger sub-institutions and their elections | D2, politics, D-urban |

## Tier 2: domains the plan does not have at all
| Id | Gap | What it would simulate | Anchor (real) |
|---|---|---|---|
| G-10 | **Public administration and state capacity** | civil-service size and recruitment (a public service commission), pay, vacancies, corruption, the speed and quality of implementing policies. Every policy's effect would be scaled by capacity | Kerala PSC and staff data; Sri Lanka |
| G-11 | **Language** | Malayalam in schools, courts and government; the minority languages (Kannada, Tulu, Konkani, Tamil) and their rights; script and orthography choices; publishing in each | census language tables; the real language politics |
| G-12 | **National and regional identity** | the strength of a Kerala national identity against older loyalties (Travancore, Cochin, Malabar, Canara), pan-Indian feeling and community identity. It drives separatism, border disputes and support for the state | old society engine A-S15 (civic identity), politics' identity axis |
| G-13 | **Religious economy and pilgrimage** | temple administration (devaswom boards) and their money; church and mosque institutions; pilgrim flows (Sabarimala, Guruvayur, Hajj already partly); religious festivals' size; conversions; church disputes | devaswom accounts; pilgrim counts |
| G-14 | **Alcohol and excise** | toddy tapping (a large Ezhava livelihood), arrack, licensing and prohibition politics, and excise as a big revenue head | real Kerala excise history |
| G-15 | **Water and the backwaters** | rivers and irrigation projects; Kuttanad below-sea-level farming; salt-water barriers; inland navigation; drinking water | CWC and Kerala irrigation statistics |
| G-16 | **Energy beyond electricity** | kerosene, firewood and LPG for homes; diesel for boats and buses; the oil-import bill and price shocks | Energy Institute series (already in `sim/data`) |
| G-17 | **Transport operations** | traffic, not just capacity: ports' tonnage, coastal shipping, rail traffic, state buses, airports, accidents | port and railway statistics |
| G-18 | **Mining and minerals** | mineral sands (ilmenite, monazite: already a canon storyline), clay, laterite, sand mining and its damage | IREL and Kerala mining data |
| G-19 | **Household wealth: gold, land and chit funds** | Kerala households' gold holdings, gold loans, kuries and chit funds; wealth inequality, not only income inequality | RBI, NSS debt and investment surveys |
| G-20 | **The health system and the health transition** | not just epidemics: doctors, nurses and beds by place; private, mission and public care; Ayurveda; nutrition; maternal care; the later shift to chronic disease | SRS, NFHS, Kerala health statistics |
| G-21 | **Civil society and associational life** | libraries (the granthasala movement), reading rooms, arts clubs, co-operatives as movements, NGOs; they raise literacy, turnout and mobilisation | real Kerala library and co-op history |
| G-22 | **Family and household structure** | joint families and their partition, the end of matrilineal inheritance, marriage age, dowry, household size; drives fertility, land splitting and women's work | census household tables; NFHS |
| G-23 | **Smuggling and the shadow economy** | gold and goods across the semi-open border and by sea, especially after the Gulf boom; customs enforcement | real customs seizure history |
| G-24 | **Crime and policing in detail** | crime rates by type and place, police strength, prisons; today only riots and firings are modelled | NCRB Kerala |
| G-25 | **State symbols and national life** | the flag, anthem, holidays, the honours system, national days, the national calendar | canon decisions; the calendar |

## Tier 3: colour (light models when the story reaches them)
These are not ignored; each gets a light model only when the story reaches it.
- Wildlife and human–wildlife conflict;
- architecture and landmarks (as city profile assets);
- cuisine;
- fashion;
- popular music charts;
- minor sports;
- lotteries (a real Kerala state revenue source: may deserve Tier 2 once the fiscal engine needs it).

## Method gaps (how the simulation runs, not what it covers)
| Id | Gap | Proposal |
|---|---|---|
| M-1 | Prices are the same everywhere in Kerala | taluk price differences from travel time (G-5) and local supply: rice in a highland taluk in a bad month |
| M-2 | Agents have no expectations | adaptive expectations of inflation, prices and wages in households, firms and unions (a smoothing parameter each) |
| M-3 | Within-family and life-course paths are absent below K8 | optional microsimulated sample households (about 10,000) drawn from the cells, for biographies, mobility statistics and case stories; the cells stay the truth |
| M-4 | Long-run drift into implausibility | the plausibility envelopes (D6 §5), extended to the new domains as they arrive |

## Recommended placement
| When | Gaps |
|---|---|
| **Phase A (schema)** | G-2, G-3, G-4, G-7, G-8 as fields and axes; cheap now |
| **Phase B** | G-5 (needed by migration), G-6 (IO in `econ_m`), G-14 (excise is already a revenue head), G-16 (oil prices are already a driver), M-1, M-2 |
| **Phase C** | G-10 (capacity scales every policy, so it belongs with the decision layer), G-12 (identity feeds the agents and politics) |
| **Phase D** | G-1 with D-urban; G-9, G-11, G-13, G-15, G-17–G-25 by need-by date |
| **Phase E** | M-3 (sample households for narrative) |

Each accepted gap gets interaction-matrix rows before its code, as D4 requires.
