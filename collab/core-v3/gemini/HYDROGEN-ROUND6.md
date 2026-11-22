# Hydrogen, round 6: data for the remaining domains (prompts 10-13)

Hydrogen at medium answered on 2026-11-22. The four share links are `x2R0FFKS6ftu` (prompt 10), `YlK1lRtcU4oM` (11), `sHQj84UZp5dh` (12) and `UjEvW6nyGMTA` (13).
- **Full text:** `raw/hydrogen-p10.txt` to `raw/hydrogen-p13.txt`.
- **Tables:** split out as CSVs in `hydrogen-r6/p10` to `p13`. The CSVs keep Hydrogen's source columns, with the URLs.
- **Prose:** each folder's `_prose.txt`.

**Overall:**
- Prompts 12 and 13 are useful.
- Prompt 10 is partial: rice and coconut are good, but the other crops are thin.
- Prompt 11 mostly failed: no Kerala strike series, no year-by-year land-reform series, no Plan outlay against spending.
- Most sub-regional data (South Canara, Kanyakumari, Shenkottai) is missing in all four answers.
- Hydrogen relied on online sources only. Several gaps need the printed Economic Reviews.

## Prompt 10: crops, commodities, fisheries, exports

| File | What it holds | Use |
|---|---|---|
| `1A_Kerala_Rice_Coconut` | Rice and coconut every year, 1955-56 to 1990-91: area and output (DES Compendium 2023) | **Good.** Rice: 1.05 Mt in 1960-61, peak 1.38 Mt in 1972-73, falling to 1.09 Mt by 1990-91 as the area shrinks from 875k to 559k ha. Coconut: 3.1 to 4.2 billion nuts. |
| `1B_Kerala_Other_Crops` | Rubber every year 1980-91, and 5-yearly before; tea, arecanut, pepper, cardamom, ginger and cashew roughly every ten years; coffee, tapioca and banana area only | Benchmarks only. Farm-harvest prices exist only for raw cashew (Rs 77/quintal in 1960-61, Rs 1,380 in 1990-91) and rubber (Rs 21/kg in 1989-91). |
| `2_Plantations` | Smallholding shares of rubber and tea area; rubber wages 1989-91; dates of plantation minimum-wage revisions | Rubber: smallholdings went from 25% of the area (1955) to 75% (1995). Tea is about 95% estates. |
| `3_Cashew` | **India** every year 1961-78: raw-nut imports, local purchases and kernel exports. Kerala factories: 211 (1966), 260 (1980), 269 (1981); 150,000 workers in 1980 | Imports fell from 170k t (1970s) to 16-20k t (1978-81), when East Africa began processing its own nuts. Kerala accounts for most of India's processing. |
| `4_Coir` | India coir exports every year 1970-91 (tonnes and Rs lakh), averages by decade; about 400,000 Kerala coir workers in the 1980s | Volume fell from 73k t (1950s) to 25k t (1980s). |
| `5A_Marine_Fish_Landings` | Kerala landings: points before 1975, then every year to 1990, split mechanised / motorised / traditional from 1975; Karnataka 1985-90 | The landings from 1975 are good. |
| `5B_Fleet_Size_Indo_Norwegian_Project` | Craft counts (21,000 country craft in 1961-62; 3,038 mechanised boats in 1979-80; about 10,000 outboard-motor craft in 1990); the Indo-Norwegian Project's dates | |
| `6A_Commodity_Exports` | **India** export values in 1960-61, 1970-71, 1980-81 and 1990-91 (tea and coffee, cashew, spices, fish); India coffee 1965-76 | No Kerala export series, and no split between abroad and the rest of India. |
| `6B_Export_Duties` | Duty rates for 1974-75; the coffee duty steps of 1976 | Thin. The schedule from June 1966 is missing. |

**My flags:**
- **Pepper in 1970-71 reads 11,750 ha.** Hydrogen itself calls this a probable typo for about 117,500 ha. Use 117,500.
- **India spices exports in 1980-81 read Rs 11 crore.** This is a misprint in the source table; the real figure is more than Rs 100 crore. Do not use it.
- **The fish landings before 1975 jump about** (110k t in 1955, 301k t in 1957, 350k t in 1960, 192k t in 1962). Different sources are mixed. Use the decade averages (181k, 301k, 380k, 378k t) and the yearly series from 1975.
- **Rice disagrees slightly across sources.** 1961-62 is 988,200 t in 1A but 1,003,964 t in prompt 11 (Prasad and Kuruvila). The gap is within 2%; use 1A, the DES series.
- **Coconut output fell in 1980-81** to 3.0 billion nuts. This matches the spread of root wilt (prompt 12) and is not a fault.

## Prompt 11: labour, new farm methods, land reform, Plans, leakage

**Missing** (Hydrogen says these are not online):
- the Kerala dispute, worker and mandays-lost series, and anything by sector;
- union membership in Kerala by federation;
- year-by-year purchase certificates and ceiling land;
- Plan outlay against spending for the Second to Sixth Plans;
- estimates of PDS leakage;
- counts of bogus ration cards.

**What did come:**
- **Dates and law:**
  - The union federations' founding dates (CITU: May 1970).
  - The Headload Workers Act 1978 (Act 20 of 1980), in force from 1 January 1980; its rules came in 1981 and the welfare scheme in 1983.
  - The minimum-wage DA is linked to the DES cost-of-living index (base 1970 = 100); the CPI values are in `1b`.
  - Land reform: KARA 1960 was struck down in 1962 (Kunhikoman). KLRA 1963 came into force on 1 April 1964. The 1969 amendment vested landlords' rights in the state from 1 January 1970. Then came the stays (Narayanan Nair 1970, Malankara 1972) and Kesavananda (1973).
- **Firms that left because of labour unrest:** Gwalior Rayons, Mavoor (commissioned 1963 with 3,000 workers; locked out 1985-88; closed 2001). Toshiba Anand, Premier Cables and Madura Coats are named without detail.
- **New farm methods:**
  - The high-yielding share of the rice area: 15.6% in 1969-70, 30% in 1984-85 (India 56%) and 29% in 1990-91.
  - Fertiliser growth rates by decade, and NPK tonnes for 1980-81 (97.5k t) and 1990-91 (244k t).
  - Tractors: 418 in 1966 and 1,511 in 1972. Krishi Bhavans: 1987.
  - The rubber yield series (203 kg/ha in 1961-62, 664 in 1976-77).
- **Land reform totals:**
  - About 1.25 M tenants got land rights.
  - About 350,000 hutment dwellers (kudikidappukar) became owners.
  - Ceiling land: 150,000 acres declared surplus, 92,338 taken over by 1989.
- **Plans:** Kerala's Annual Plan outlays for 1970-71 and 1980-91 (Rs 46 crore in 1970-71, Rs 311 crore in 1980-81, Rs 660 crore in 1990-91); Karnataka's Plan totals.
- **PDS:**
  - The ration supplied 36% of rice eaten in 1972-73, 43% in 1977-78 and 41% in 1987-88.
  - Ration cards and shops, 1984-91. PDS rice: 5.3 lakh t in 1975, 13.8 lakh t in 1985.

**My flag:**
- **The PDS share** (36-43% of rice eaten) is the one real anchor for the ration engine's offtake. Use it to check the ration's share of rice in the kingdom, not as a target, because the kingdom's ration is canon and larger.

**What this means for the build:**
- The labour-relations engine has no strike series to calibrate against. It will need Indian or comparable-state data and logged assumptions, or a further prompt aimed at the Kerala Economic Review tables.
- State capacity and leakage have nothing numeric to fit to. The leakage rates become logged assumptions.

## Prompt 12: emigration, remittances, disasters

| File | Use |
|---|---|
| `1_Emigrants_Abroad` | The Kerala stock abroad each year 1973-90 (Kannan and Hari 2020, a reconstruction from KMS): 34k in 1973, 80k in 1980, 530k in 1990. Gulf only: 10k in the late 1950s. **Missing:** Ceylon, Malaya, Burma, the UK and US before 1973, and the migrants to Bombay, Madras, Delhi and Bangalore. |
| `2_Return_Flows` | Ceylon (India-wide: the Sirima-Shastri target was 525k; 445,588 had been repatriated by 1984; 700 families settled at Punalur); Burma (154k repatriated in 1963-66, 207k by 1976); Kuwait 1990 (more than 100k of the 110k Keralites there returned). |
| `3A_Annual_Remittances_to_Kerala` | **The key series:** Kannan and Hari, every year 1972-73 to 1990-91. Rs 8 crore (0.6% of state income) in 1972-73, Rs 348 crore (9.1%) in 1980-81, a peak of 13.8% in 1984-85, then 7.8% in 1990-91. |
| `3B_Per_Emigrant_Remittance_Skill_Mix` | Remittance per emigrant: Rs 33,131 a year (1980-85) and Rs 25,489 (1985-90). About 45% of emigrants were skilled or semi-skilled (1986). |
| `4_Disasters_and_Shocks` | 13 events: the Attappadi landslides (4 July 1961, 73 dead); flood years 1968, 1974, 1981, 1986 and 1989; brown planthopper in Kuttanad (1973-74, 15k ha); coconut root wilt (30% of palms by 1976, 41% by 1984-85); the 1982-83 drought (state income fell 0.12%); the 1987 drought (982k ha); the Idukki landslide of 1985 (55 dead). |

**My flags:**
- **The estimates of emigrants and remittances disagree by two to three times.**
  - For 1980, Kannan and Hari give 80,000 emigrants and Rs 348 crore. Prakash (1998) gives Rs 824 crore.
  - The KMS reconstruction counts only emigrants who were still abroad or alive in 1998, so it undercounts the early years.
  - **Proposal:** use Kannan and Hari for the shape of the curve, and log the level as an assumption, with Prakash as the upper bound.
  - This matches the long-run observation that remittances in the linked runs sit at about 1% of GDP.
- **The 1961 Attappadi landslide (4 July 1961) falls inside the 1961 rerun year.**
  - The approved 1961 canon should already hold it or its kingdom equivalent. Check this before the rerun.
- **The disaster list is thin before 1968.** The legacy `disasters_kerala.csv` (14 rows) is still the base. These 13 events add to it after checking for overlaps.
- **Emigration before 1973 is missing:** Ceylon, Malaya, Bombay and the rest. The society facades still need the 1950s-60s stock from the legacy migration notes or the canon.

## Prompt 13: infrastructure, health, education, culture, environment, justice

- **Infrastructure:**
  - Roads: 17,283 km in 1960 and 18,037 km in 1970-71, then **94,145 km in 1980-81**. The jump comes from counting panchayat roads from then on (a definition change), so do not treat it as growth.
  - Vehicles: 86k (1970-71), 195k (1980-81), 648k (1990-91).
  - KSRTC: 901 buses in 1965.
  - Railway route: 888 km in 1960, 988 km in 1990.
  - Irrigation: about 381k ha gross; three dams with their command areas (Peechi 1959, Malampuzha 1966, Neyyar 1976).
  - Power: 109.5 MW and 441 GWh at KSEB's founding; the hydel stations by year (Sabarigiri, 340 MW, in 1966).
- **Health:**
  - Infant mortality: 61 (1970-71), 37 (1980-81), 21 (1990-91). Crude death rate: 9.2, 6.4, 6.1.
  - Beds: 21,777 (1971), 32,447 (1981), 38,726 (1991). Private beds in 1986: 49,030.
  - Doctors: 1,200 in 1960.
  - Family planning: the 1970 Ernakulam vasectomy camp (60,000 operations); 60% of couples using contraception in 1990-91.
- **Education:**
  - Schools and enrolment by level, 1956-91 (enrolment 32.7 lakh in 1960-61, 58.9 lakh in 1990-91; girls 49% in 1990).
  - Teachers.
  - Arts and science colleges: 28 in 1956-57, 174 in 1982-83.
  - The founding years of the medical and engineering colleges (`3b`).
- **Culture:**
  - Malayalam films: about 6 a year in the 1950s, 30 in the 1960s, 40 in the 1970s, and 127 in 1980.
  - Daily newspaper circulation: 341k in 1960, 688k in 1967.
  - Granthasala Sangham libraries: 47 in 1945, about 6,000 by 1977.
  - **Missing:** cinema halls and book titles.
- **Environment:**
  - Forest area as recorded (about 10,560 km² by revenue records); 1,900 km² of private forest vested in the state in 1971.
  - The High Range colonies of 1955.
  - The Silent Valley timeline, 1970-85 (`5b`).
- **Justice:** IPC crime in 1980 (rate 185.6 per lakh); police strength in 1956 (11,312) and 1981 (8.6 per 10,000).

**My flags:**
- **Many of these are canon in the kingdom,** for example the colleges, the dams, KSEB and the Silent Valley project. Use the real dates as the reference for how fast things were built, not as kingdom events.
- **The infant mortality and death rates fit the legacy `health_1945_1965.csv` series** from 1970 on. They are the backtest for the health facade.

## Questions for another prompt (optional)

A narrow prompt 14, sent with the Kerala Economic Review tables in mind, could ask for:
1. the Kerala industrial disputes series, 1957-90;
2. the year-by-year land-reform implementation series;
3. Plan outlay against spending, by Plan;
4. Kerala exports by commodity, split between abroad and the rest of India;
5. emigrant stocks before 1973 (Ceylon, Malaya, Bombay).

If Hydrogen still cannot reach them, these become logged assumptions, following the rule of filling missing data with marked estimates.
