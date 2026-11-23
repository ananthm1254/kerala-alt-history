# Hydrogen, round 12: data for the new cores, 1955-1975 (prompt D2)

Source: Gemini Hydrogen (medium), chat https://gemini.google.com/app/9074c0ffc4631a1e. Prompt: `PROMPT-D-NEW-CORES.md`, section "Prompt D2 for Hydrogen".
Full text: `raw/hydrogen-r12.txt`. Tables: `hydrogen-r12/` (8 CSVs, 128 data rows, `flag` column E = Gemini's Status is "Estimate").
Condensed by Claude (Haiku). Values are copied as Gemini gave them, with no changes. They have not been checked against the printed sources. The checks below are internal-consistency checks only.

Notes on the split:
- Each numbered topic is one pipe table (header row plus data rows). The split was done by `C:/Users/anant/AppData/Local/Temp/claude/4d1b5d278d1e03e0/82c4830f-509f-4952-b73f-084ea95b75de/scratchpad/split_r12.py`. It asserts the column count per row, the row counts (128 in total) and that every row appears verbatim in the raw text. All 128 passed.
- Cells packed with "/" or "&" (for example `258 / 312 / 495`) are kept as one cell. They are not reshaped.
- Prose notes outside the tables (the topic 7 and topic 8 notes in parentheses) are in no CSV.

## 1. Crime, policing, political violence, courts (`01_crime.csv`, 23 rows, 8 E)
- Kerala total IPC cognisable crimes, cases: 1957, 1960, 1965, 1970, 1975.
- Kerala murder, rioting and burglary/theft: 1957, 1965, 1975 (packed cells). Police strength and sanctioned posts: 1957, 1965, 1975.
- Kerala police firings (1957-59 and 1960-75), political killings (1957-66, 1967-75), undertrial prisoners and pending subordinate court cases: 1960, 1968, 1975. Most of these are estimates.
- India: IPC cases 1955-1975 in five-year steps; murder/riots 1955, 1960, 1975; police 1960, 1970, 1975; pending cases in million (1961, 1971, 1975).
- Ceylon: grave crimes 1955-1975; police strength 1955, 1965, 1975; political killings 1958 and 1971 (estimates).
- Sources named: NCRB Crime in India, Kerala Police admin. reports, KLA records, Law Commission reports.

## 2. Forests, land conversion, submergence, Kuttanad (`02_forests.csv`, 12 rows, 4 E)
- Kerala recorded forest area, sq km: 1956, 1965, 1971, 1975 (the 1971 jump is attributed to the private forest vesting).
- Kerala actual tree cover, sq km: 1955, 1965, 1975 (estimate; Chattopadhyay 1985, KFRI).
- Kerala forest by district, 1972 (Idukki/Kottayam, Palakkad, Cannanore, Quilon) in one packed cell.
- Cumulative forest lost 1955-75: plantations (~1,150, E), colonisation (~1,420, E), reservoir submergence (~340, reported).
- Kuttanad: salinity 1955 and 1974-75 (text milestones) and pre/post-1975 ppt range; sand extraction 1955-75 (negligible, E).
- India recorded forest 1955, 1965, 1975; India forest diverted 1951-75 (41,357 sq km). Ceylon natural forest % and sq km, 1956, 1970, 1975.

## 3. Abkari, excise, prohibition, hooch (`03_abkari_excise.csv`, 10 rows, 5 E)
- Prohibition coverage, 1956 to April 1967 and May 1967 to 1975 (text values).
- Kerala total excise revenue, Rs crore: 1957-58, 1960-61, 1966-67; then 1967-68, 1970-71, 1975-76 (two rows around the 1967 repeal).
- Kerala excise split by head 1970-71 (estimate); licensed toddy and arrack shops 1960-61, 1968-69, 1974-75 (estimate); arrack and toddy volumes 1968-69 and 1974-75 (estimate); registered tappers 1961, 1971, 1975 (estimate).
- Hooch tragedy deaths, two periods (estimate).
- India state excise duties, Rs crore: 1960-61, 1970-71, 1975-76. Ceylon excise, LKR million: 1955, 1965, 1970, 1975.

## 4. Public employment, teachers, police, reservation (`04_public_employment.csv`, 9 rows, 0 E)
- Kerala state government employees (excl. aided teachers and PSUs): 1957, 1965, 1970, 1975.
- Kerala school teachers (govt and aided, paid via treasury): 1957-58, 1965-66, 1970-71, 1975-76.
- Police share of core state civil posts: 1960, 1970, 1975.
- Reservation quotas under the 1958 rules: one row, total 50% by community (text in the cell).
- Actual community shares of posts and of gazetted posts, 1968-70 (one snapshot, Nettur Commission).
- India central regular civilian employees 1956, 1965, 1971, 1975 (million); state employees 1961, 1971, 1975 (million). Ceylon public sector employees 1955-1975.
- No breakdown by department was given.

## 5. Strikes, disputes, hartals (`05_industrial_disputes.csv`, 9 rows, 2 E)
- Kerala strikes and lockouts: 1957, 1960, 1965, 1970, 1975.
- Kerala man-days lost ('000): 1957, 1960, 1965; then 1967, 1970, 1972, 1974, 1975. Years are irregular.
- Kerala hartal and bandh days: 1957-59 (18 statewide, 42 regional, E) and two period averages (1960-69 and 1970-75, E).
- India disputes 1955-1975 (five-year steps); India man-days in million, 1955-1975 with 1974 added.
- Ceylon strikes and man-days ('000), 1955-1975 in five-year steps.

## 6. Marine fisheries and prawn exports (`06_marine_fisheries.csv`, 11 rows, 1 E)
- Kerala marine landings ('000 t): 1956, 1960, 1965, 1970, 1975.
- Kerala landings by group, 1961-65 and 1971-75 averages (oil sardine, mackerel, prawns, other); stated totals 264.3 and 406.3.
- Kerala traditional craft: 1957, 1965, 1973-75. Mechanised boats: 1954-55, 1960, 1966, 1970, 1975-76 (INP and state).
- Trawlers active, 1960, 1968, 1975 (estimate).
- Prawn/marine export volume ('000 t, Kerala ports) and value (Rs crore, Cochin port), in different years (see Checks).
- India marine landings and mechanised boats, 1955-1975. Ceylon landings and mechanised craft, 1955-1975.

## 7. World market shares and price elasticities (`07_export_shares.csv`, 10 rows, 4 E)
- Shares of world volume, five-year steps 1955-1975: India (Kerala-grown) cashew kernels, pepper and coir; Ceylon coir (1960, 1970, 1975) and Ceylon rubber.
- India natural rubber share of world exports: one range value (<0.1%) with a 1975 note.
- Price elasticities (estimates from the literature, one range per commodity): cashew demand and supply, pepper demand and supply, coir demand, Ceylon rubber demand and supply.

## 8. Asian FDI competitors and regional pool (`08_fdi_rivals.csv`, 44 rows, 20 E)
- Six economies (Malaysia, Singapore, Taiwan, South Korea, Ceylon/Sri Lanka, India), 7 rows each, in one 1960, 1965, 1970, 1975, 1980, 1985 grid.
- Rows per economy: manufacturing wage (USD/hour); labour productivity (constant 1980 USD); statutory tax and holiday (text cells); REER (1980=100); strike man-days per 1,000 workers; first EPZ year (text milestone); inward FDI (USD million).
- Regional pool: US manufacturing FDI into developing Asia and Japanese manufacturing FDI notifications, USD million per year, same six years.
- Sources named: ILO, UNIDO INDSTAT, GGDC 10-sector database, UNCTAD WIR, IMF IFS, Labour Bureau/DGE&T, Bank of Korea, Central Bank of Ceylon/Sri Lanka, DGBAS, BEA, MOF Japan.

## Checks

Internal consistency only. Nothing here is judged against real history.

**Arithmetic that does not reconcile**
- Topic 6: the 1961-65 average total of 264.3 (row 79) against 1960 = 344.7 and 1965 = 339.2 (row 78). If the average is a five-year mean, 1961-64 average about 246, below both endpoints. Check the averaging basis.
- Topic 6 (prawn exports): volume is "Kerala ports (Cochin/Quilon)" but value is "Cochin port" (rows 83-84). The periods also differ: 1960-61 value against 1961-62 volume. Implied value per tonne: 1968-69 Rs 18.45 crore / 18.2k t = about Rs 10,100/t; 1974-75 Rs 54.80 crore / 34.6k t = about Rs 15,800/t.
- Topic 2: cumulative loss components sum to about 2,910 sq km (1,150 + 1,420 + 340), but the net fall in Kerala tree cover over 1955-75 is about 1,950 sq km (10,800 to 8,850). Gross and net may differ; the basis is not stated.
- Topic 2: recorded forest area rises from 9,050 (1956) to 11,220 (1975) while actual tree cover falls. The 1971 step is a definitional change, so the recorded series is not comparable across 1971.
- Topic 7 (natural rubber): one cell says "<0.1%" and also "~0.2% in 1975". The two cannot both be the stated value.
- Topic 7 (cashew): short-run elasticity −0.35 lies outside the range given in the same cell (−0.45 to −0.85).
- Topic 7 (coir): India (fibre, yarn and mats) and Ceylon (raw mattress/bristle fibre) are different categories, so the shares are not additive. India 64% + Ceylon 32% in 1960 is 96%, and 1975 is 94%. The gap is other producers, not an error, but the categories should not be summed.
- Topic 3 (Kerala and India excise): Kerala and India use Rs crore. Ceylon uses LKR million. Do not compare directly.

**Jumps of 10x or more between listed years**
- Topic 6: Ceylon mechanised craft 1958 = 12 to 1965 = 1,420 (118x). Source note: Colombo Plan/FAO motorisation programme.
- Topic 6: India mechanised boats ~50 (1955) to ~3,200 (1965), about 64x. The 1955 value is approximate.
- Topic 8: South Korea inward FDI 1 (1960) to 11 (1965), 11x; and 6 (1980) to 234 (1985), 39x. The 1980 dip is explained in the source note.
- Topic 8: Sri Lanka inward FDI 0.1 (1975) to 43.0 (1980), 430x. Source note: post-1977 liberalisation.
- Topic 8: Singapore strikes 95 (1965) to 5 (1970), 19x. Source note: 1968 Employment Act.
- Topic 8: Sri Lanka strikes 540 (1970) to 28 (1975), 19x. The source names the 1970 peak; no note explains the 1975 level.

**Units and bases that change**
- Topic 5: Kerala man-days are in '000 and India in million. Kerala's share of India's man-days is about 16% in 1960 (1,058k / 6.54M) and about 2% in 1975 (501k / 21.90M). Check before use.
- Topic 8: strike rates have three bases: per 1,000 non-agricultural workers (Malaysia), per 1,000 organised workers (India), and per 1,000 workers (Singapore, Taiwan, Korea, Sri Lanka).
- Topic 1: pending cases are in cases for Kerala and in million cases for India.
- Topic 8: tax and holiday cells mix percentages and years in text. EPZ cells use "—" and text.

**Sums that do add**
- Reservation quotas total 50% (topic 4).
- Community shares of posts total 100.0 and gazetted shares total 100.0 (topic 4).
- Excise split by head totals 100% (topic 3).
- Fish group averages match the stated totals 264.3 and 406.3 (topic 6, see the averaging check above).
- Ceylon forest %s match sq km over 65,610 sq km (44.0%, 36.5%, 33.8%).
- Hartal averages: about 24 days over 1960-69 (2.4/yr) and about 21 over 1970-75 (3.5/yr). The source note says "avg. 2.5-3.5/yr", a rounding difference.

**Estimates inside rows marked Reported (not flagged E)**
- Topic 8: Malaysia inward FDI (row 115), Singapore inward FDI (row 122) and India inward FDI (row 150) say "1960-65 est." in the source cell.
- Topic 8: Reported rows with "~" approximations, e.g. Singapore wage (row 116), Taiwan wage (row 123), Korea wage (row 130).
- Topic 7: shares given as "~" in Reported rows (cashew, pepper, coir and rubber, rows 94, 96, 98, 101).
- Topic 3: "~58% dry" prohibition coverage (row 44) is Reported.
- Topic 6: India mechanised boats "~50" (row 86) is Reported.

**Gaps (years and splits asked by prompt D2, 1955-1975)**
- Topic 1: no Kerala row for 1955 or the early 1950s, although the prompt says Crime in India from 1953. No district breakdown of crime (asked "by head and district"). Kerala murder, riot and theft heads exist only for 1957, 1965 and 1975.
- Topic 2: "by district" is only 1972. No district-level forest or cover series for other years.
- Topic 3: excise by head is one year (1970-71, estimate). Shops and volumes are sparse (1960-61, 1968-69, 1974-75).
- Topic 4: no breakdown by department. Community shares are one snapshot (1968-70).
- Topic 5: Kerala man-days are missing for 1955, 1956, 1958-59, 1961-64, 1966, 1968-69, 1971 and 1973. Hartal days are estimates only.
- Topic 6: no Kerala landings for 1955. Trawlers are estimates at 1960, 1968 and 1975.
- Topic 7: no year-by-year elasticities; the literature gives ranges only.
- Topic 8: no gaps in the six-year grid.
