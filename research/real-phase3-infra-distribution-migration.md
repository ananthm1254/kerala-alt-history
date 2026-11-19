# Real-world baseline for engines I1 (infrastructure), D1 (distribution), K2 (migration)

Researched 2026-11-19. Tags: [P] primary/official, [S] scholarly, [W] Wikipedia/secondary/aggregator. NEEDS-DATA = not found.
Tool caveat: many official hosts (kseb.in, core.ac.uk, opendocs.ids.ac.uk, indiabudget.gov.in) returned 403/503, so a lot of this
rests on search summaries or Wikipedia. Items marked "(summary)" were not read in the original document; verify before treating as canon.
CSVs are in `research/data/` (columns year,value,unit,source,tag; the item name is inside `unit`).

---
## I1 INFRASTRUCTURE

### I1.1 Hydro and thermal stations (CSV: kerala_hydro_projects.csv) [W throughout]
| Station | River | Commissioned | MW | Notes / conflicts | Source |
|---|---|---|---|---|---|
| Pallivasal | Muthirapuzha (Periyar trib.) | unit 1 Mar 1940, unit 2 Feb 1941, unit 3 Feb 1942 | 3x4.5 raised to 3x5 in 1950 (15 MW); +3x7.5 later = 37.5 | second-stage date not stated; storage Kundala + Mattupetty (sizes not stated) | en.wikipedia.org/wiki/Pallivasal_Hydro_Electric_Project |
| Sengulam | Muthirapuzha | 1954 (dam 1957) | 48 (4x12); wiki history says 51.2 after 2002 uprating | storage 0.71 Mm3 as printed (doubtful) | wiki/Sengulam_Dam |
| Poringalkuthu | Chalakudy | 1957; 16 MW left-bank ext. 1999 | 36 | | wiki/Kerala_State_Electricity_Board |
| Neriamangalam | Periyar | 1961 (wiki) vs 1963 (KSEB page, summary) | 77.5 (wiki) vs 52.65 (expert-eyes) | CONFLICT; may be stage 1 vs with extension | same + expert-eyes.org/power.html |
| Panniar | Muthirapuzha trib. | 29 Dec 1963 (KSEB, summary) | 32 (wiki) / 30 (expert-eyes) | | same |
| Sholayar | Chalakudy | power station 1966 (KSEB table); dam article says dam 1965 / station 1961 | 54 (3x18) | gross storage 153.6 Mm3 (5.42 tmcft) | wiki/Sholayar_Dam |
| Sabarigiri | Pamba and Kakki | 1966 | 300 original; 340 after 2005-09 R&M | Pamba dam work began 1962; Kakki/Pamba dams 1966; Anathodu 1967; Moozhiyar 1979; Kullar/Gavi/Meenar 1990 diversion; effective storage Pamba 31.45 + Kakki 447.76 Mm3 | wiki/Sabarigiri_Hydro_Electric_Project |
| Kuttiyadi | Kuttiyadi | 1972 | 225 (wiki) vs 75 (CEA/expert-eyes) | CONFLICT unresolved (75 MW is likely first stage; extension added later) | KSEB wiki table |
| Idukki | Periyar | stage I (3x130): trial run 4 Oct 1975, commercial 12 Feb 1976; stage II 1986 (summary) | 780 | gross 1.996 km3 (70.5 tmcft), active 1.460 km3; dam work began 30 Apr 1969 (infobox says 1963); cost NEEDS-DATA | wiki/Idukki_Dam |
| Idamalayar | Idamalayar | units Feb 1987 (KSEB milestone 3 Feb 1987); wiki table says 1985 (dam) | 75 (2x37.5) | gross 1,089 Mm3; cost NEEDS-DATA (wiki Rs 539.5 cr is a 2007 irrigation figure, scope unclear) | wiki/Idamalayar_Dam |
| Lower Periyar | Periyar | 1997 | 180 | | KSEB wiki table |
| Kakkad | Kakki trib. | 1999 | 50 | | same |
| Brahmapuram diesel (Kochi) | - | 1997 | 106.6 | | same |
| Kayamkulam (Rajiv Gandhi CCPP, NTPC) | - | 1998 | 359.58 | | same |

Key facts
- Pre-1976 Kerala was essentially all hydro; Idukki alone roughly doubled capacity in 1975-76 and again in 1986 (see existing kerala_power_capacity CSV).
- Thermal (diesel Brahmapuram 1997, NTPC gas/naphtha Kayamkulam 1998) arrived only after 1997, i.e. Kerala was ~100% hydro until then [W].
- Project costs for the 1950s are in real-project-costs-1945-1960.md; I found no cost for Idukki, Sabarigiri, Kuttiyadi, Idamalayar: NEEDS-DATA (try KSEB project reports, Planning Commission Five-Year Plan volumes on archive.org).
- Source conflict on Neriamangalam, Panniar, Sholayar and Kuttiyadi dates: do not use a single figure without choosing a source in canon.

### I1.2 Electricity use (CSV: kerala_per_capita_electricity.csv)
| Year | Kerala kWh/head | All-India kWh/head | Source | Tag |
|---|---|---|---|---|
| 1980-81 | 112.0 | 120.5 | expert-eyes.org/power/percap.html (no source credited) | W |
| 1989-90 | 171.0 | 236.0 | same | W |
| 1999-2000 | 261.8 | 354.75 | same | W |
- Kerala per head fell below the all-India average from the 1980s (growth 4.8%/yr 1980-90, 4.4%/yr 1990-2000 vs India 7.8% and 4.2%) [W].
- All-India per-capita domestic consumption (Economic Survey, summary): 7.0 kWh 1970-71, 13.5 kWh 1980-81, 38.2 kWh 1990-91 [P] (not Kerala).
- Gross generation, all plants in Kerala (MU, expert-eyes.org/power.html, [W]): 1998-99 7,843; 1999-2000 8,901; 2000-01 8,916; 2001-02 8,862; 2002-03 7,879; 2003-04 7,707; 2004-05 6,829 (drought year); 2005-06 7,732; 2006-07 9,181; 2007-08 10,918; 2008-09 8,092; 2009-10 9,225.
- Electrified villages, consumers by year, T&D losses, load-shedding years: NEEDS-DATA (target: KSEB "Power System Statistics" growth table, CEA General Review; kseb.in was unreachable). Census lighting: electricity main lighting source 70.2% of Kerala households 2001, 94.4% in 2011 [W via indiastat]; 1971/81/91 NEEDS-DATA.
- Documented drought load-shedding is NEEDS-DATA for 1983, 1987, 1992 etc.; 2004-05 generation dip above is consistent with a bad monsoon but is my inference only.

### I1.3 Roads and vehicles
- Current snapshot only (Wikipedia, ~2015-20): NH 1,812 km; SH 4,342; major district roads 27,470 (31,812 in 2019-20); urban 33,201; rural 158,775; total ~331,904 km [W] wiki/Roads_in_Kerala. RBI Handbook (MoRTH, summary): Kerala total 139,590 km 2003-04; 169,516 km 2005; ~259,932 km 2019 [P, series not consistent].
- Road length by class for 1951-2000 and motor vehicle registrations: NEEDS-DATA (candidates: Kerala Statistical Abstract, MoRTH Basic Road Statistics, RBI Handbook older editions, Kerala Economic Review).

### I1.4 Rail
| Date | Event | Source | Tag |
|---|---|---|---|
| 1930-35 (another source 1938) | Shoranur-Ernakulam converted metre to broad gauge with Cochin Harbour Terminus | trainweb.us/railkerala/articles/history.htm; en.wikipedia.org/wiki/Shoranur-Cochin_Harbour_section (summary) | W |
| 1975-76 | Ernakulam-Kottayam-Quilon-Trivandrum (220 km) metre to broad gauge, Rs 13.59 crore project; trains on BG 1977 | trainweb.us history; 24coaches.com (summary) | W |
| 1979 | Trivandrum-Kanyakumari BG (31 km in Kerala) | trainweb.us | W |
| 1989 | Ernakulam-Alleppey-Kayamkulam link completed (trainweb says "Ernakulam-Alappuzha"); 1992 Alappuzha-Kanyakumari | trainweb.us | W |
| 1998 | Kollam-Sengottai gauge conversion starts (NOT Konkan) | en.wikipedia.org/wiki/Kollam-Sengottai_Chord_Line | W |
- Konkan Railway through Kerala (Mangalore-Shoranur link, opened as Konkan railway 1998 in Goa/Karnataka): NEEDS-DATA for Kerala's section. Route km by gauge by year: NEEDS-DATA; trainweb gives current 1,148 km (111.4 km metre gauge) with no date.

### I1.5 Ports
- Cochin: opened 26 May 1928; major port 1932; Board of Trustees under Major Port Trusts Act 1964; 16 berths + 2 wharves (current); [W] wiki/Kochi_Port.
- Traffic (CSV cochin_port_traffic.csv): >2.0 Mt in 1959-60 [S, existing file]; 13.144 Mt in 2000-01 [P, data.gov.in summary]; 17.43 Mt 2009-10; 34.55 Mt 2021-22. 1960-1999 series: NEEDS-DATA (candidates: Indian Ports Association statistics, "Pankajakshan, Port of Cochin" (GIPE), dyuthi.cusat.ac.in/xmlui/handle/purl/3135).
- Minor ports (Alleppey, Quilon, Calicut, Beypore) cargo: NEEDS-DATA.

### I1.6 Airports (all [W], wiki/Cochin_International_Airport)
- Cochin: airstrip on Willingdon Island 1936; naval airfield WW2 (INS Garuda later) with civilian use; CIAL project approved May 1993; Society July 1993; CIAL company March 1994 (authorised capital Rs 900 million); inaugurated 25 May 1999; first commercial flight 10 June 1999; operations moved 1 July 1999.
- Trivandrum (first airport in Kerala, fifth in India; no date found), Calicut (Karipur) international status dates: NEEDS-DATA.

### I1.7 Telecom
- Kerala telephone connections: 229,892 provided up to 31 Mar 1990 (Lok Sabha written answer, 1990, one of eparlib.nic.in/bitstream/123456789/848017/1/09_II_26-04-1990_p35_p37_u6627.pdf or neighbouring PDFs from the search; exact PDF unconfirmed) [P, summary]. Dec 1991 answer gives district waiting lists (Trivandrum 22,129 waiting). Other years, post offices: NEEDS-DATA.

### I1.8 Water supply, sanitation (census, [W] via indiastat aggregators; primary Census HLO tables not opened)
| Item | 1991 | 2001 | 2011 |
|---|---|---|---|
| Tap as main drinking water, % households | 17.7 | 20.4 | 29.3 |
| Well as main source, % | 76.2 | - | 62.0 |
| Water source within premises, % | - | 71.6 | 77.7 |
| Electricity as main lighting, % | - | 70.2 | 94.4 |
| Households without private latrine, % | - | - | ~5 |
- Kerala Water Authority founding (1984, from memory, not sourced here: NEEDS-DATA), 1961/1971/1981 census amenities: NEEDS-DATA.

### I1.9 Irrigation (CSV: kerala_irrigated_area_1990_2001.csv) [P]
Source: RBI Handbook of Statistics on Indian States, Table 46 (net) https://rbi.org.in/Scripts/PublicationsView.aspx?id=18167 and Table 45 (gross) id=18166, from Min. of Agriculture; thousand ha, fiscal years.
| Year | Net | Gross |
|---|---|---|
| 1990-91 | 333 | 383 |
| 1993-94 | 324 | 413 |
| 1994-95 | 358 | 506 |
| 1997-98 | 350 | 417 |
| 2000-01 | 381 | 458 |
- Earlier years (1960-61 to 1989-90) and project dates (Malampuzha, Peechi, Periyar Valley, Kallada, Chalakudy): NEEDS-DATA. Existing real-1954-build-data.md covers one project ayacut (21,349 ha designed).

---
## D1 DISTRIBUTION AND RETAIL (CSV: kerala_pds.csv)

| Year | Fact | Source | Tag |
|---|---|---|---|
| 1942-44 | Left-led producer-consumer cooperatives push in Malabar 1942; rationing official 1944; skeleton rationing in Travancore and Cochin 1943 | search summary of Kerala PDS literature (cppr.in/?p=15833; indiatogether.org/keralapds-poverty) | W |
| 1957 | First EMS ministry set up local food committees to supervise ration shops | same | W |
| 1964 | Informal rationing begins on the centre's assurance of 12 oz (about 340 g) rice per adult per day | Rajya Sabha debate 5 Mar 1974, rsdebate.nic.in/bitstream/123456789/451752/1/PD_87_05031974_11_p85_p109_10.pdf (summary) | P |
| 1965 | Statutory rationing in force ("from 1965 onwards") | Lok Sabha 13 Sep 1965 eparlib.sansad.in/bitstream/123456789/875071/1/03_XII_13-09-1965_p55_p73_PII.pdf (summary) | P |
| 1973 | about 12,000 ration shops; centre cut rice supply to Kerala from May 1973 | Lok Sabha 27 Aug 1973 (summary; PDF 503 on fetch) | P |
| 1974 | Supplyco formed | wiki/Kerala_State_Civil_Supplies_Corporation | W |
| 1983 | Kerala Rationing Order standard 320 g rice per adult per day | Lok Sabha 16 Mar 1983 (summary) | P |
| 1989 | PDS grain per person per year: Kerala 52 kg (WB 23, MP 9, Bihar 8, UP 6, Haryana 5) | CCS Working Paper 204 (2008), old.ccs.in/internship_papers/2008/PDS-in-Kerala-204.pdf p.5 | S |
| 1991 | about 95% of households held ration cards; 69.6 kg/consumer/yr; entitlement 13.8 kg/adult/month | same | S |
| c.1996 | 14,234 fair price shops (12,203 rural), about 400 households each; no one over 2 km from a shop | same p.6 | S |
| 1997 | requirement 48 lakh t, state output 10 lakh t, 24 lakh t through PDS; targeted PDS from June 1997 | same | S |
| 2005 | 1,067 Maveli stores (incl. 43 medical) | CAG 2005 Kerala commercial report ch. 2.1 (summary) | P |
| 2024 | 922 Maveli stores | Kerala Kaumudi (summary) | W |
Key facts
- Maveli stores are credited to Food Minister E. Chandrasekharan Nair; opening year NOT found (project timeline must not assume 1980s).
- Time series of ration shops/cards/offtake tonnes for 1965-1996, issue vs open-market prices: NEEDS-DATA. An IDE-JETRO paper (ir.ide.go.jp/record/43035, KSS053100_010) seems to carry a 1961-74 annual table but the download was blocked.
- Economic Census 1977/1980/1990 retail establishment counts, trade margins, intra-Kerala prices: NEEDS-DATA (not searched beyond one pass).
- The 2002 fall of PDS rice from 155 to 50 million kg/month appears in a search summary without a clear source: NEEDS-DATA.

---
## K2 INTERNATIONAL MIGRATION

### K2.1 Emigrant stock, Kerala (CSV: kerala_emigrants_stock.csv)
| Year | Kerala all countries (lakh) | Kerala in Gulf (lakh) | All-India in Gulf (lakh) |
|---|---|---|---|
| 1980 | 0.80 | 0.79 | 5.99 |
| 1985 | 2.58 | 2.42 | 9.31 |
| 1990 | 5.30 | 5.09 | 14.45 |
| 1995 | 9.95 | 9.63 | 26.18 |
| 2000 | 15.30 | 14.11 | 27.43 |
| 2005 | 19.73 | 17.52 | 37.17 |
| 2009 | 22.22 | 19.73 | 57.74 |
Source: Kannan and Hari, Indian Journal of Labour Economics 2020, Appendix Table 15 (pmc.ncbi.nlm.nih.gov/articles/PMC7571534) [S]; an interpolated reconstruction anchored on KMS rounds, not an official count.
Other estimates: Dept of Economics and Statistics, Kerala: 186,000 Kerala emigrants in Gulf 1980 and about 641,000 in the 1992-93 sample survey (CDS book, search summary) [S]; Zachariah and Rajan: about 1 lakh in 1981, 5.3 lakh 1990, 15.3 lakh 2000 [S]. The Kerala government also ran surveys in 1987 and 1992-93 (G. Nair, CDS WP, summary); the 1987 figures were not found.
KMS 1998: 1.36 million emigrants, 7.4 lakh return emigrants; Planning Board Economic Review had about 1.6 million; Saudi 37.5%, Gulf 93.9% (96.8% in six GCC states per Sunny et al.); Malappuram 22% of emigrants [S, summary of CDS WP 297 and WP 450]. Later KMS rounds (summary): 2003 about 1.84 M; 2008 about 2.19 M; 2011 about 2.28 M; 2014 2.36-2.40 M; 2018 about 2.1 M.
CONTRADICTION with existing real-gulf-migration-1970-2025.md: it says "1980-81 about 300,000 emigrants [W]". The sources above give 79,000 to 186,000 for 1980 and about 100,000 for 1981. Treat 300,000 as unsupported. Its "25,000-50,000 before the oil shock" has no source either; the NFHS table below cannot confirm it.

### K2.2 India-level flows and GCC totals
- India labour outflow (CSV india_labour_emigration_outflow_1976_1997.csv; Nangia/IIPS 2001 Table 1) [S]: 4,200 (1976); 22,900 (1977); 69,000 (1978); 171,000 (1979); 236,200 (1980); 276,000 (1981, peak); 239,545 (1982); 224,995; 205,922; 163,035; 113,649 (1986, trough); 125,356 (1987); 169,844; 126,786; 141,816 (1990); 192,003 (1991); 416,784 (1992); about 415-438 thousand a year 1993-97. More than 90% go to the Middle East. India-wide, not Kerala-only.
- UN DESA (via B A Prakash 2023, Tables 5-6; CSV india_emigrant_stock_gcc_1990_2020.csv) [S]: Indian-born stock in GCC 1,955,742 (1990), 2,290,500 (1995), 2,739,088 (2000), 3,713,359 (2005); female share 28.3% in 1990, 27.4% in 2000. NOTE this is about 5 lakh higher than Kannan-Hari's 14.45 lakh for 1990; the two are not comparable (UN counts birthplace/other definitions).
- GCC total foreign labour 1975-2000: NEEDS-DATA.

### K2.3 Composition
- NFHS 1992-93 Kerala (Nangia 2001 Table 7; 1,302 emigrants in sample) [S]: Saudi 37.8%, UAE 25.9%, Oman 11.8%, other Gulf 13.0%, USA 3.8%, other 7.5%; 21% of households had an emigrant; about 20% of households contained a return migrant; mean duration 6.2 years; 44% sent remittances in past year.
- Kerala emigrants then: 7% female, 18% unmarried, 31% under 30; Muslims over two-fifths, Christians one-fifth, Hindus about one-third; 55% literate below middle, 25% high school or above, 1% illiterate; occupations: 49% production/transport/labourers, 14% sales, 11% professional/technical [S].
- 1998 religion split and district split other than Malappuram: NEEDS-DATA (the 2007 split was Muslim 48.2%, Hindu 33.3%, Christian 18.5%, summary).
- Average remittance 1998 about Rs 25,000 per emigrant (Nangia, citing KMS) [S].

### K2.4 Return and shocks
- 1990 Kuwait evacuation: about 176,000 Indians evacuated, roughly half from Kerala (about 88,000, approximate) [W, madrascourier.com summary]; MEA annual report says over 150,000 [P, summary]. Consistent with existing "80,000-100,000" file claim. Kerala-specific returnee count: NEEDS-DATA (Saith 1992, Development and Change 23(1):101-146).
- Not usable for 1990: the 173,000 returnees figure belongs to the later recession.

### K2.5 Pre-1970 emigration
- Malaya/Singapore Malayalees (CSV malaya_malayalee_population_1921_1957.csv) [W; census table not traced]: 17,190 (1921), 34,898 (1931), 44,889 (1947), 72,971 (1957, about 51,200 Federation + 21,783 Singapore); share of Indians 3.66% to 8.90%. Singapore 1947: 9,712 (1,489 female). Sandhu (1969) calls Malayalees the least settled Indian group (summary).
- Ceylon: Indian and Pakistani Residents (Citizenship) Act No. 3 of 1949, in force 5 Aug 1949; Parliamentary Elections Amendment Act No. 48 of 1949 removed the Indian Tamil franchise [P, srilankalaw.lk]. Malayali numbers in Ceylon (1931/1946/1971) and repatriation effect: NEEDS-DATA. The existing file's "30,000-35,000 in 1946" and "under 10,000 in 1971" are [W] with no traced source. The 1939 job-rules claim of about 20,000 Indians leaving is a secondary claim.
- Burma, East Africa, Britain, Bombay/Madras/Delhi internal: NEEDS-DATA. Remittances before 1980: NEEDS-DATA. Gulf-Kerala wage ratio: NEEDS-DATA.

---
## Remaining priorities (all NEEDS-DATA above)
Kerala consumers/villages electrified/T&D losses/load-shedding; road length by class and vehicles 1951-2000; Cochin traffic 1960-99; PDS counts and tonnes 1965-96; Economic Census retail counts; Ceylon/Burma Malayali numbers; 1987 and 1992-93 Kerala survey totals; Konkan Railway in Kerala; Trivandrum/Calicut airport dates; Kerala Water Authority date.
