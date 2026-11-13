# T-0118 Part B: goods (the twin, 1956 to now)

Run date 2026-11-13. Table: `sim/data/manual/twin_year_partB.csv` (715 rows, 144 series, header `series,area,year,value,unit,source,grade,note`). Area codes: `KL` Kerala state, `IN` all India (added; not in the brief's list), `WORLD` once. No `KK`, `DK` or `LD` figure was found for any good. Nothing was scaled, summed or interpolated; a few quantities are only unit-converted (lakh tonnes to tonnes) and say so in the note.

Step 0 (district decoding) skipped by instruction: all `KL` rows are Kerala state or, for 1955-56, "ports of Kerala" (post-1956 state incl. Malabar, back-cast by the Statistical Abstract).

How the sources were reached: many Indian government hosts (dasd.gov.in, indianspices.com, eparlib, cusat.ac.in) refused connection from this machine; the Economic Survey archive PDFs (indiabudget.gov.in) were opened through the fetch tool, which saved the PDF, and the text was read with `pdftotext -layout`. Layout text of multi-column tables can misalign, so each table says which rows were trusted.

## 1. What was found, per line

**Pepper.** Kerala area and output, benchmark years 1960-61 to 2019-20 (keralaindustry.org, grade B; origin of its numbers not stated). India output FAOSTAT every 5 years 1961-2024. Kerala share of India: 89% (1971) and 33% (2019-20) from a 2025 journal paper (grade B). India share of world: output 25% and exports 20% in the 1960s, exports about 25% (1988) falling to 5% (2019), more than 75% of Indian output exported by early 1980s (ISAE 2024, grade B). India exports 32,980 t, US$86.9M in triennium ending 1990 (same paper). Kerala foreign and coastal exports 1955-56 (11,105 t foreign, 5,919 t coastal) from the Statistical Abstract table. Destination data: not obtained (1990 Lok Sabha table by country and the IPC 2018-22 table were seen only as summary or garbled).

**Cardamom.** Kerala area and output benchmark years (keralaindustry.org; integer thousand tonnes, early values rough). 2022-23 area and output (baseline A8). India output (FAOSTAT lumps nutmeg, mace and cardamom, series `cardamom_nutmeg_mace_india_output_t`: not cardamom alone). Kerala share 70.2% (2015, baseline), 28% (1992-93) and 56% (2008-09) from a blog (grade C). India share of world 57% in 1980 (summary only, C). 1955-56 exports by sea in cwt.

**Ginger and other spices.** India spices exports (Economic Survey 7.3(A)): 47.2 kt Rs 17 crore (1960-61), 46.9 kt Rs 39 crore (1970-71), 84.2 kt (1980-81, value printed Rs 11 crore which looks wrong), 103.3 kt Rs 462 crore (1990-91). Ginger India output FAOSTAT. Kerala ginger 1955-56 (two-thirds coastal). Arecanut 1955-56 only (all coastal).

**Natural rubber.** Kerala area and output 1960-61 to 2019-20 and 2022-23 (keralaindustry.org, baseline A8). India output yearly 1991-92 to 2003-04 and consumption (Economic Survey ch.8, A), FAOSTAT India every 5 years. 1955-56: India output 23,730 t (repo note); Kerala coastal shipments 21,384 t, almost nothing abroad. Kerala share: more than 90% of output and over 85% of area in 1998-99 (ES, A); 93%/94% for 1950-75 and 90%/78% for 2012 (summary only, C). India imports 214,433 t (2011-12) and 528,677 t (2022-23). Exports of rubber: "insignificant" (ES 2000-01 para 8.27), no series.

**Tea.** Kerala area and output benchmark years; 61.5 M kg and 5.51% of India in 2011-12. India: exports and value for 1960-61, 1970-71, 1980-81 (ES Table 7.3(A)); output, exports, value yearly 1997-98 to 2003-04 and calendar 1994-97 (ES). India share of world output 29% and of world trade 16% in 1999; 27% and 13% around 2003-04 (ES). 1955-56: Kerala 33,411 t foreign, 4,179 t coastal. Destinations: not found (ES text names none for tea).

**Coffee.** India output, exports (t) and value yearly 1990-91 to 2003-04, three editions of the Economic Survey that disagree (see conflicts). India exports 1960-61, 1970-71, 1980-81, 1990-91 (Table 7.3(A)). Kerala share of coffee area 24.7% (ES 2000-01, year not stated). Kerala output 2022-23 only (72,425 t) from baseline. Buyers named in text (Italy, Germany, Russia, USA, Spain, Belgium, Poland, Netherlands, Slovenia, Japan), without shares.

**Coconut, copra, coconut oil.** Kerala area and output (million nuts) benchmark years; India output FAOSTAT (coconuts, coconut oil); Kerala share 70% (1960-61) and 42% (2011-12), 35.8% (2015). 1955-56 coastal shipments (all to India, none abroad). No export series; no copra series after 1955-56.

**Coir.** India exports in tonnes and Rs lakh every year 1970-71 to 2018-19 (except 1989-90), from a CCRI page citing Coir Board (grade B). India coir fibre exports and world totals 1996-2001. USA about 37% and EU about 47% of Indian coir exports (undated). 1955-56: Kerala foreign 72,536 t, coastal 14,182 t. No Kerala output series, no Kerala share of Indian coir (a "80% of exports" claim and "60% of world white fibre" claim were seen as summaries only, not recorded).

**Cashew.** India kernel exports 1960-61, 1970-71, 1980-81 (ES Table 7.3(A)): 43.6 kt Rs 19 crore, 60.6 kt Rs 57 crore, 32.3 kt Rs 140 crore. 1999-2000 and 2000-01 (summary only, C). India raw nut output FAOSTAT. Kerala raw-nut imports by sea in value, 1953-54 to 1957-58 (Rs lakh). Kerala share of India cashew area: 23% (1987-88), 5.4% later (baseline). Kochi's port share of kernel exports 53% (2012), summary only. No raw-nut import quantity series, no destinations table.

**Fish and marine products.** India exports: 19,700 t Rs 2.46 crore (1950-51), 15,700 t Rs 3.92 crore (1960-61), 97,200 t Rs 531 crore (1987-88), 139,419 t Rs 893 crore (1990-91) (TNAU page, B); ES Table 7.3(A) for 1960-61/70-71/80-81 (fish and fish preparations: 19.9, 32.6, 69.4 kt). Destination shares of quantity by market 1995-96 to 2018-19 (six benchmark years; MPEDA via NABARD working paper 2020-II, B). Kerala fish output 2009-10 to 2018-19 (Handbook of Fisheries Statistics) and 2017-18 to 2022-23 (Economic Review 2023), which conflict. Kerala share of India marine landings about 25% (1987-96 and 1997-2008, summary only). 1955-56: fish and prawns 42,731 cwt foreign (Rs 31.85 lakh). No yearly Kerala marine landings 1956-1986.

**Timber.** 1955-56 value only: foreign Rs 114.80 lakh, coastal Rs 56.62 lakh. Nothing else found.

**Mineral sands.** Ilmenite Kerala vs India 2018-19 to 2020-21 (Indian Minerals Yearbook 2021, A). Titanium-ore exports 0.24 Mt and shares by country 2020-21: China 38, Japan 26, Korea 13, Belgium 12, Malaysia 9. Nothing for rutile, zircon or monazite (table columns misaligned), nothing before 2018. Historical items seen only in a search summary and not recorded: ilmenite exports from Chavara from 1922; IREL formed 1950; monazite 2,600 t in fiscal 1966 and Japan the main buyer (1960s Minerals Yearbook).

**Handloom and tiles.** Nothing found (baseline A9 is a gap too).

**Trade with the rest of India after 1956.** Only two datasets: the Kerala-ports sea-borne coastal trade 1955-56 and the repo author's all-routes estimates (grade C, `research/real-kerala-india-trade-1950s.md` section 6), and the GST-based 2018-19/2019-20 figures (goods from other states Rs 1,528 bn and 1,532 bn; to other states Rs 554 bn and 549 bn; deficit Rs 974 bn and 983 bn; foreign goods exports and imports each about Rs 150 bn in 2019-20; Khanna, GIFT, B). Nothing between 1960 and 2018 was found; later studies are likely in the Kerala Planning Board and CDS papers, not reached.

## 2. Conflicts between sources
- Kerala total fish output: Handbook (via NABARD) 562,620 t (2017-18) and 714,460 t (2018-19) vs Economic Review 2023 673,000 t and 802,000 t. Both rows kept.
- Coffee India exports: ES 1998-99 gives 1.00 lakh t (1990-91), 1.81 (1996-97), 1.79 (1997-98); ES 2000-01 gives 0.86, 1.63, 1.60; ES 2004-05 revises 1997-98 to 1.79 and later years upward (2.12 in 1998-99 against 1.94). Output 1998-99: 2.30 (ES 1998-99 estimate), 2.65 (later editions). All kept.
- Pepper: Kerala share 33% (2019-20) in the journal vs 64.8% (2015, Wikipedia-derived in baseline); the keralaindustry.org table shows Kerala output falling to 34.5 kt in 2019-20, which would be a lower share than 65%, so 64.8% is probably wrong or on another basis.
- Cardamom: baseline 70.2% (2015) vs blog 56% (2008-09); keralaindustry.org Kerala output 11.5 kt (2018-19) against 22,165 t in ER2023 (2022-23), so Kerala cardamom output swings a lot or the sources differ in basis.
- keralaindustry.org pepper area 1970-71 reads 12 ('000 ha) between 100 and 108: likely a typo. Rubber 2012-13 output 800 kt looks too high against 541 kt in 2017-18.
- Coir table values: the page says Rs lakh in the table and Rs million in its text. The Rs lakh unit is used.
- ES Table 7.3(A) 1980-81 spices: 84.2 kt for Rs 11 crore and $14M, against Rs 39 crore for 46.9 kt in 1970-71; probably a misprint in all editions.

## 3. Not found (leads tried)
- Spices Board statistics (state-wise area/production, exports by country): indianspices.com and dasd.gov.in refused connection. Needed for pepper, cardamom, ginger and destinations.
- Rubber Board *Indian Rubber Statistics*: not reached; the Dyuthi (CUSAT) theses that hold the 1950-75 tables (T1253, T1237) and tea thesis T0180 were unreachable. Kerala rubber output 1955-1990 year by year is a gap; only decade points exist.
- Tea Board and Coffee Board series, Kerala tea and coffee by year: not reached.
- Cashew: CEPCI series, raw nut imports by year, Kerala processing share. Indiastat pages show no values.
- Marine: MPEDA yearly series 1961-1995 (Indiastat headers only); Kerala marine landings 1956-1986 (CMFRI historical series).
- Minerals: Indian Minerals Yearbook back volumes, IREL annual reports, US Minerals Yearbook text (library.wisc.edu page showed only navigation).
- Cochin Port Trust traffic by commodity: not searched.
- State Planning Board Economic Review historical statistical appendix (1960s-1990s): not reached; only recent volumes seen.
- Kerala foreign exchange or trade after 1956 by commodity: not reached (Part C overlaps).
- Handloom, tiles, timber (after 1955-56), plywood: nothing.

## 4. Coverage summary
- Fully covered (yearly, a source in hand): coir India exports 1970-2019 (one gap year); tea and coffee India 1990s-2003 (with edition conflicts); rubber India 1991-92 to 2003-04.
- Benchmark years only: Kerala pepper, cardamom, rubber, tea, coconut area and output (1960-61 to 2019-20, nine points); India exports of coffee, tea, cashew, spices, fish (1960-61, 1970-71, 1980-81); marine export destinations (six years).
- One year only: Kerala sea-borne exports by commodity and by coastal/foreign split (1955-56).
- Not found: see section 3.

## 5. Brief notes
- The brief's area codes lack an all-India code; `IN` was used for India series and `WORLD` once. A later script must not read `IN` rows as Kerala.
- The brief asks for `KK` and `DK` rows where a source has them; none of these sources split Kanyakumari (rubber) or South Canara (cashew, arecanut, fish) from Tamil Nadu and Karnataka.
- Kerala figures from keralaindustry.org are grade B at best: the page does not say where its numbers come from. Re-check against Economic Review appendices if used for calibration.
- FAOSTAT cardamom is "Nutmeg, mace, cardamoms" combined; do not use it as cardamom.
