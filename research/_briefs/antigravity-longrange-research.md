# Research brief for Antigravity: real-world baseline for the 1949–2025 outline

*Written 2026-10-21 by Claude for the user to hand to an Antigravity session. Claude reviews the output
afterwards (fact-check pass) before anything is used. Context: `canon/long-range-outline.md`.*

---

## Prompt (paste everything below this line into Antigravity)

You are doing **real-world historical and economic research** for an alternate-history project in this
repository (`kerala-alt-history`). Your job is only to collect **real, sourced facts and figures**. Do not write
any alternate history, do not edit anything outside `research/`, and do not change existing files.

### Rules
1. **Every figure and date carries a source**: author or body, title, year, and a URL if online, plus a page or
   table number where possible. Prefer statistical and primary sources (central bank annual reports, census
   reports, government budgets, FAO, IMF IFS, World Bank WDI, UN Comtrade, ILO, UNHCR, Kerala Migration Surveys by
   CDS Thiruvananthapuram, Planning Board economic reviews, academic papers and books) over Wikipedia or blogs.
   Wikipedia may be used to find a source, never as the only source for a number.
2. **Tag every line**: `[S]` checked against a cited source; `[W]` single weak or secondary source; `[C]` sources
   conflict (give both values and both sources); `[?]` could not find it (say so; never guess or fill in).
3. **Units and bases**: state the currency, unit, price basis (nominal or constant, which base year), and whether a
   figure is calendar or fiscal year.
4. Where a time series exists, also save it as a CSV in `research/data/` (columns: year, value, unit, source, tag)
   and reference the CSV from the note.
5. Keep notes factual and compact: headings, bullet points and tables. No speculation about Kerala's alternate
   path.

### Output files
Write one Markdown note per block below, named exactly as shown, each starting with a header like:
`# <title>` / `Compiled <date> by Antigravity for the 1949–2025 outline. Tags: [S] [W] [C] [?].` and ending with a
numbered **Sources** list.

---

### Block 1 → `research/real-1949-1955-korea-boom.md`
Start from the unverified Gemini notes in `research/_gemini/2026-10-21-korea-boom-travancore-cochin.md`:
confirm, correct or reject each figure there (say which), then fill the gaps below.
1. World prices 1948–1955, annual averages and the monthly peak with its month: natural rubber (Singapore RSS1 and
   New York), black pepper (Malabar/Tellicherry and New York spot; Kochi market), tea (London and Colombo auctions),
   coir yarn and mats (Alappuzha/Kochi), cashew kernels (export unit value), copra and coconut oil, ilmenite and
   monazite (contract or unit export values). Give the peak-to-1949 ratio and when each fell back. CSV per commodity.
2. Travancore-Cochin, 1948–1955: value and composition of exports (by commodity, to foreign countries and to the rest of
   India if available); what export duties existed before and after the federal financial integration of 1 April
   1950; the revenue-gap grant from the Centre; the state budgets 1950–51 to 1954–55 (revenue, spending on education,
   health, food subsidy, capital works).
3. India's natural rubber regime 1947–1955: the Rubber (Production and Marketing) Act 1947, the controlled price by date
   (and every revision), the export ban, and the world price at the same dates.
4. Ceylon 1948–1955: export earnings and terms of trade by year, the rice ration price and subsidy cost by year,
   the 1952–53 budgets, and the hartal of August 1953 (date, the rice price change that triggered it, deaths,
   Dudley Senanayake's resignation and date).
5. Indian Rare Earths Ltd: incorporation date, shareholders, Alwaye plant commissioning date; India's ban on
   monazite exports (date, instrument); US stockpile purchases of titanium minerals and thorium 1950–53 if documented.
6. Specific checks on the Gemini notes: when UK tea rationing ended (Gemini says 1954; possibly October 1952) and
   when the London tea auctions reopened; whether Travancore restricted monazite exports before 1947 (under
   C. P. Ramaswami Iyer) and by which order; the Union export duty on pepper in 1950–52 (rate, dates); the
   revenue-gap grant to Travancore-Cochin (amount, years); the federal financial integration date (1 April 1950?).
7. Size of the windfall: Travancore-Cochin's state income (or the best estimate) c. 1950 against its export earnings,
   so the windfall can be put as a share of output.

### Block 2 → `research/real-ceylon-srilanka-1948-2009.md`
1. Ceylon Citizenship Act 1948 and the Indian and Pakistani Residents (Citizenship) Act 1949: how many estate
   Tamils were left stateless.
2. Sirimavo–Shastri Pact (1964) and the 1974 agreement: numbers agreed for repatriation to India and for Ceylon
   citizenship; actual repatriations by year; where repatriates settled in India (including any to Kerala's high
   ranges).
3. Malayalis in Ceylon c. 1946–1971: census counts, occupations, departures and returns.
4. Tamil estate workers in Travancore's High Ranges (Devikulam, Peermade, Munnar estates) c. 1931–1961: numbers and
   origin districts.
5. Sinhala Only Act (1956), the 1958 riots, the JVP insurrection of April 1971 (who, causes including educated
   unemployment, deaths, how it was put down), the 1972 constitution.
6. Sri Lanka's 1977 liberalisation: tariff and exchange-rate changes, Greater Colombo Economic Commission and the
   Katunayake FTZ (dates, firms, jobs and investment by 1983), tourist arrivals 1970–1995 (annual, CSV), Colombo port
   container and transshipment volumes 1980–2010 (CSV).
7. The civil war: Black July (dates, estimated deaths), refugee flows to India by wave (1983–87, 1989–91, 1996,
   2006–09) with numbers, sea routes and landing points, numbers in Tamil Nadu camps over time; IPKF (dates, strength,
   casualties); the Rajiv Gandhi assassination (date, place); Norwegian mediation from 2000–02; the war's end (May
   2009); estimates of the war's economic cost (% of GDP, sources).
8. Any documented LTTE smuggling, arms or fuel routes involving the Kerala coast, Lakshadweep waters or Kerala ports
   (cite court cases or reports; say `[?]` if none found).
9. Sri Lanka's tea: export volumes and world market share 1950–2010 (CSV), and South Indian (Kerala) tea exports
   over the same years, to see what shifted during the war.
10. Ceylon as the benchmark welfare state: GDP per head (Maddison Project), literacy, life expectancy and food-subsidy
    cost as a share of the budget, 1948–1977 (CSV).

### Block 3 → `research/real-1955-1975-kerala-india.md`
1. Kerala land reform: the Kerala Agrarian Relations Act 1960, the Land Reforms Act 1963 and the 1969 amendment
   (dates, ceilings, how many tenants got ownership, area redistributed).
2. The food crises: India's food imports and PL-480 by year 1955–1970; Kerala's rice deficit and ration supplies;
   the 1965–66 crisis in Kerala.
3. The Naxalite attacks in Kerala (Thalassery and Pulpally, November 1968; the 1970 killings in Wayanad):
   dates, people, numbers; educated unemployment in Kerala (live-register figures c. 1960–80).
4. India's devaluation of 6 June 1966 (old and new parity) and of September 1949 (pound and rupee parities);
   Ceylon's currency moves in 1949 and the 1960s.
5. The Indo-Norwegian Project at Neendakara (agreement date, scale, results).
6. Thumba: TERLS first launch (date, rocket), land acquisition, the church moved.
7. Cochin Shipyard (foundation and first ship), Keltron (founding date, products, early output), FACT and TCC
   expansion 1950–75.
8. Thorium and atomic policy: India's three-stage thorium programme (Bhabha, 1954), the IAEA (founded 1957), the NPT
   (1968; India's refusal), and world rare-earth and titanium markets 1950–2020 (China's rise to dominance from the
   1980s–90s, with production shares).
9. Kerala's physical limits for industry: population density by census 1951–2011; installed power capacity by year
   (hydro share) 1950–2020; usable land and paddy-land conversion.

### Block 4 → `research/real-gulf-migration-1970-2025.md`
1. Emigrants from Kerala and their remittances by year or survey round (Kerala Migration Surveys 1998–2023; earlier
   estimates such as Gulati and Mody 1983, Nair 1986; RBI remittance data), with destination split. CSV.
2. Remittances as a share of Kerala's NSDP/GSDP over time. CSV.
3. Kerala bank deposits (NRI deposits separately) and the credit–deposit ratio of Kerala banks 1970–2020. CSV.
4. Gulf shocks: the Kuwait evacuation of 1990 (numbers of Indians and Keralites airlifted), the 2008 crash, Saudi
   Nitaqat (2011), COVID-19 returnees (2020–21, NORKA registrations).
5. Korean construction firms in the Middle East 1974–85: contract values and numbers of Korean workers (the
   analogue for Kerala contractors).
6. Malayali-founded Gulf firms in remittance and retail: UAE Exchange, Lulu, and others (founding dates, scale).
7. How remittances were used: studies of Kerala and Philippine remittance spending (consumption, housing, land,
   investment shares) and evidence of Dutch disease (real exchange rate, wages, manufacturing) in remittance
   economies; remittances as % of GDP for the Philippines, Sri Lanka, Pakistan, Bangladesh and Kerala (CSV).
8. Access rules that decide who goes to the Gulf: India's Emigration Act 1983 and the ECR (emigration check required)
   passport category; the kafala sponsorship system; Gulf visa and labour-sourcing policies by nationality (the shift
   to South and South-East Asian labour from the late 1970s); bilateral labour agreements India and Sri Lanka signed
   with Gulf states (dates).
9. Hawala in the Kerala–Gulf remittance corridor (estimates of its share, enforcement history).

### Block 5 → `research/real-industry-comparators-1960-1995.md`
1. Manufacturing share of GDP and of exports, 1960, 1970, 1980, 1990: South Korea, Taiwan, Malaysia, Thailand,
   Mauritius, Sri Lanka, the Philippines, Ireland, India and Kerala. CSV.
2. Export-processing zones: Kandla (1965), Kaohsiung (1966), Masan (1970), Penang/Bayan Lepas (1972), Mauritius EPZ
   (1970), Katunayake (1978): dates, jobs at peak, main industries.
3. Corporatist wage-setting: Singapore's National Wages Council (1972), Austria's social partnership, the Swedish
   Saltsjöbaden model: dates and how they worked (brief).
4. Malaysia's latex-glove and rubber-goods industry growth (dates, export values).
5. Real Kerala's industrial history 1960–1995: share of manufacturing in Kerala's NSDP, labour-dispute data
   (mandays lost), the reputation for militancy (cite studies).
6. Free trade between a small neighbour and India, the closest analogues to Kerala's 1948 treaty: the India–Nepal
   Treaty of Trade and Transit (1950 and later versions), the 1989–90 trade dispute and blockade, rules-of-origin and
   value-added disputes; the India–Sri Lanka Free Trade Agreement (1998, in force 2000) and its rules of origin and
   quota fights (vanaspati, copper); India–Bhutan trade.
7. Korea and Taiwan's export turn: Korea's 1964–65 devaluation and interest-rate reform, Taiwan's 1958–61 reforms
   (dates, exchange-rate changes, export growth that followed); Sri Lanka's 1977 reforms for contrast.
8. Small-economy comparators' GDP per head, 1950–2020 (Maddison Project): Kerala (estimates), India, Sri Lanka,
   Malaysia, Thailand, Taiwan, South Korea, Mauritius, Singapore, Ireland, the Philippines (CSV).

### Block 6 → `research/real-it-finance-1965-2025.md`
1. India's IT export history: TCS (1968), Burroughs (1977), Texas Instruments Bangalore (1985, satellite link), STPI
   (1991), Y2K, NASSCOM export figures by year (CSV).
2. Technopark Thiruvananthapuram (1990), Infopark Kochi (2004): dates, firms and jobs over time; Kerala IT exports today.
3. Why Kerala lagged in IT (cite studies): engineering seats by year (private engineering colleges allowed in 2001),
   telecom bottlenecks, the Department of Telecommunications monopoly, international airports (Thiruvananthapuram
   international status, Cochin CIAL 1999).
4. US immigration: the 1965 Immigration and Nationality Act, Kerala nurses in the US (numbers), H-1B (1990), and the
   7% per-country cap on employment green cards (how it works and India's backlog).
5. Mauritius as an investment route into India: the 1982/83 tax treaty, Mauritius's share of India's FDI by year,
   the 2016 protocol (CSV).
6. Singapore International Arbitration Centre (1991) and Dubai International Financial Centre (2004) common-law
   courts: dates and caseload; share of Indian parties at SIAC.
7. Kerala's own finance sector: Federal Bank, South Indian Bank, Catholic Syrian Bank, Muthoot and Manappuram
   (founding dates, size today); chit funds (KSFE).
8. Offshore delivery centres of the Big Four audit firms in India (when they began, headcount), and any in Kerala.
9. IT and services comparators: IT-BPM exports as % of GDP for the Philippines, Ireland, Israel, India and Sri Lanka
   over time (CSV); India's telecom history (DoT monopoly, VSNL 1986, satellite links for software firms, 1994 and
   1999 telecom policies).
10. What an offshore financial centre needs and how they fail: capital-account convertibility and pegs in small
    centres (Singapore, Hong Kong, Mauritius); India's FERA (1973) and capital controls; the FATF (1989) and its
    grey-listing of small centres; how Singapore and Hong Kong came through the 1997 Asian crisis; the 2008 crisis in
    Dubai (2009 Dubai World debt standstill).
11. Rule-of-law and stability measures with long histories (World Bank Worldwide Governance Indicators from 1996,
    Polity, V-Dem) for India, Sri Lanka, Singapore, Mauritius and Ireland, as yardsticks for a stability index.

### Block 7 → `research/real-kerala-misc-1950-2025.md`
1. Kerala's total fertility rate and crude birth and death rates 1950–2020 (SRS, NFHS). CSV.
2. Mullaperiyar: the 1886 lease, the 1970 supplementary agreements, the dispute since 1979, Supreme Court rulings
   (2006, 2014).
3. Silent Valley (project, campaign, shelved 1983, national park 1984); the 2018 floods (deaths, damage).
4. Kerala tourism arrivals (foreign and domestic) 1980–2020 and the "God's Own Country" campaign. CSV.
5. India's wars of 1962, 1965 and 1971: dates only, plus anything specific to Kerala.
6. Health as an export: Kerala nurses and doctors abroad (numbers by destination and period), Kerala's medical
   colleges by founding date, and the growth of medical tourism (2000s).
7. Ageing: Kerala's share of over-60s by census 1961–2011 and projections; return migration and its effects.

### Block 8 → `research/real-electoral-systems-mmp.md`
1. Germany's electoral law: the 1949 system and the 1953 and 1956 changes (two votes, 5% threshold, the three
   direct-mandate rule, overhang and levelling seats), and the 2023 reform.
2. New Zealand's change to MMP: the 1978 and 1981 "wrong winner" elections, the 1986 Royal Commission, the 1992 and
   1993 referendums (results), the first MMP election (1996).
3. Why parties adopt proportional representation: the Rokkan and Boix argument (incumbents switch when a rising
   socialist party threatens them under first-past-the-post), with the European cases they cite and the main
   criticisms (Cusack, Iversen and Soskice).
4. Other adopters of mixed systems and how they worked: Japan (1994, mixed but parallel), Italy (1993), Scotland and
   Wales (1999), Lesotho (2002), Bolivia, Venezuela; any dominant party that adopted PR while dominant.
5. Effects of MMP on government stability and coalitions: average cabinet duration and number of parties in
   Germany and New Zealand compared with FPTP systems (cite studies).
6. Real Kerala coalition politics for comparison: the fronts (UDF, LDF) and the 1957, 1959 (dismissal), 1960, 1967,
   1970 and 1977 governments, with dates and how each ended.

---

When done, list the files you wrote, and for each file the number of `[S]`, `[W]`, `[C]` and `[?]` lines.
