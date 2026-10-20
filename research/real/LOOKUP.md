# Real-World Lookup Guide (1947 onward)

Where to find what really happened, by domain and era. Use it to fill `research/real/YYYY.md`, one file per year
(skeleton from `tools/month_plan.py --year YYYY`). Every line in that file needs a source. When sources disagree,
give both, as the calendar CSVs do. Record any dataset used by an engine in `sim/data/SOURCES.md`.

## Order of work for a year
1. **Calendar first.** The planner's schedule shows what this year's months must cover: scheduled events, real
   dated events and storylines.
2. **The world, month by month.**
   - Wikipedia's month articles ("July 1948") cover the 20th century day by day. For recent years use
     "Portal:Current events/July 2010".
   - Take only what touches this world: wars and crises near South Asia, commodity and oil shocks, the Cold War
     alignments, decolonisation, new international bodies, science and technology milestones, pandemics.
3. **India and the neighbours.**
   - Start from "YYYY in India", "YYYY in Sri Lanka" (or "Ceylon"), "YYYY in Pakistan", "YYYY in Burma" and
     "YYYY in the Maldives".
   - For Madras or Tamil Nadu and Mysore or Karnataka, use the state pages and the history articles. Their
     politics border Kerala, and so bear on Kanyakumari and Canara.
4. **Real Kerala (the most important layer).** What actually happened in Travancore-Cochin, Malabar district and
   South Canara to 1956, then in Kerala state:
   - politics;
   - strikes and agitations;
   - laws;
   - institutions founded;
   - companies;
   - films and books;
   - sport;
   - disasters.

   This shows what the region's own forces produced. Use the correlation table to decide each item's fate.
5. **The domains** (table below): sport results the engines need, the science and culture calendar, and price and
   macro series.
6. **People.** Real Kerala people's births, deaths and offices in our history this year, so P-2 can be applied.
7. **The correlation table** (`sim/MONTHLY.md` §3). Then ask the `fact-checker` agent to review the file.

## Sources by domain
| Domain | Sources | Era notes |
|---|---|---|
| World chronology | Wikipedia month articles; "YYYY" year articles; "Portal:Current events" | month articles are thin before about 1940 and patchy in places; cross-check big dates |
| India | "YYYY in India"; Election Commission of India (eci.gov.in) reports; RBI Handbook of Statistics; Planning Commission documents (from 1951) | Indian state elections help with the void and mirror fates |
| Ceylon / Sri Lanka | "YYYY in Sri Lanka"; Central Bank of Sri Lanka annual reports (from 1950); Department of Census and Statistics | the main small-country comparator |
| Real Kerala: politics | Kerala Legislative Assembly (niyamasabha.org) records; ECI Kerala results (in `sim/data/raw/wikipedia_kerala_elections`); "Timeline of Kerala"; Malayalam Wikipedia year pages ("1957" in ml.wikipedia) | Travancore-Cochin 1949–56: its assembly and ministries |
| Real Kerala: economy | Kerala State Planning Board *Economic Review* (yearly; spcb.kerala.gov.in has back issues); Travancore-Cochin Administration Reports; Coir Board and Cashew Export Promotion Council histories; Kerala State Industrial Development Corporation | GSDP series from about 1960 |
| Real Kerala: society | Census of India (1951 onward); SRS bulletins (from 1970); Kerala Migration Surveys (CDS, from 1998); NCRB *Crime in India*; Kerala education statistics | census tables by district are the anchor |
| Sport | Olympedia (olympedia.org); OCA results; Commonwealth Games Federation results; RSSSF (rsssf.org: Asian Cup, Asian Games football, Merdeka, Santosh Trophy, qualifiers); World Football Elo Ratings (eloratings.net); ESPNcricinfo and CricketArchive; World Athletics; FIDE and OlimpBase (Chess Olympiads); "YYYY in sports" | the real field for each event Kerala enters; the performance distributions by era |
| Science and academia | "YYYY in science"; nobelprize.org; histories of the real institutions (Thumba/VSSC, CDS, CESS, Technopark) | the space and atomic mirror options |
| Culture | "List of Malayalam films of YYYY"; Kerala State Film Awards (from 1969); Sahitya Akademi and Kerala Sahitya Akademi awards; festival date tables (Onam, Pooram, Easter, the Eids) | festival dates move with the calendar: look them up every year |
| Prices and macro | World Bank Pink Sheet (monthly commodity prices from 1960); IMF International Financial Statistics (exchange rates, CPI, reserves); Maddison Project (already in `sim/data`); oil prices (BP Statistical Review, EIA); INR/USD history; Indian CPI (Labour Bureau) | before 1960 use IMF IFS and the Indian index numbers |
| Weather and disasters | IMD Kerala subdivision rainfall (in `sim/data/raw` to 2015; IMD and ERA5 after); IBTrACS cyclone tracks; EM-DAT disasters database | real weather is world fate: it always happens |
| Health | WHO historical data; the smallpox eradication record; outbreak reports (cholera, Nipah 2018 and later, COVID-19) | real outbreak parameters for SEIR |

## Conventions
- **Dates:** ISO in data files. In text, "3 July 1948". Calendar CSV rows use `YYYY-MM` when only the month is
  known.
- **Summits** in `sim/calendar/real/` are the heads-of-state meeting only, not the ministerial days before it.
- **Disputes:** give both values and the sources, then pick one for canon with a note. Never invent a figure.
- **Access:** wikipedia.org and archive.org have sometimes been unreachable from this machine (2026-10-17). When
  that happens, use a mirror or a search snippet and say so in the source column.
