# Technology catalogue 1900-2025: sources, uncertainty, gaps

Files: `sim/data/manual/prod_tech_catalogue.csv` (180 techniques, 86 goods covered), `sim/data/manual/prod_tech_diffusion.csv` (66 observations).

## How to read the source column
- `V:` = checked in this session through a search result or fetched page (still often a search summary, not the full document).
- `R(recall; pointer only, verify):` = year is from the researcher's background knowledge; the URL is only a pointer (mostly Wikipedia) and does NOT verify it.
- `UNSURE` = no usable source found; all year cells for such rows were blanked.
- `labour_per_output_vs_prev` and `capital_per_output_vs_prev` are blank in ALL rows: no sourced ratio was found. Do not fill by guess; candidate sources: Coir Board/Textile Committee studies, NCAER, CMFRI cost-earnings studies, Rubber Board cost of cultivation.

## Verified Kerala-specific dates (best items)
- Container ship: President Tyler berthed Ernakulam Wharf 27 Nov 1973, first container vessel at any Indian port (cochinport.gov.in/history). Vallarpadam ICTT 2010-11.
- Indo-Norwegian Project: agreement Jan 1953 (Kerala Museum); Onmanorama says 1952; schooners 1955, M-boats 1956, Kochi expansion Apr 1956, ended 1972. Outboard trials on thangu vallam c.1955 (FAO).
- FACT: ammonium sulphate 1947 (firewood gasification); naphtha-based stage-4 ammonia Oct 1971; Cochin Division urea 27 Apr 1973; RLNG 5 Oct 2013.
- Alupuram first Indian aluminium ingot 1943 (Hindalco claim; not cross-checked against Mettur).
- Electricity: Pallivasal 1940 (capacity 5 vs 13.5 MW in different sources); Idukki 1976 (390 MW), 1986 (780 MW); Brahmapuram diesel 6 May 1997; Kayamkulam PPA Jan 1995, opened c.1998; Cochin airport solar 19 Aug 2015.
- Telecom: Kerala first mobile call 17 Sep 1996 (Escotel); India first cellular call 31 Jul 1995 (some sources 29 Jul), Kolkata.
- Technopark est. July 1990.
- Hybrid coconut: first cross 1932/1934 Nileshwar; Chandra Sankara recommended 1985. RRII 105 released 1980; RRII est. 1955; first rubber estate Thattekad 1902.
- Cashew: first organised factory Kollam c.1925 (founder disputed); 170 factories by 1947.

## Contradictions and cautions
1. INP start: 1952 (Onmanorama) vs Jan 1953 (Kerala Museum).
2. Kerala boats: Onmanorama says almost 5,000 motorised boats by early 1970s; the CMFRI-derived series gives only 983 mechanised vessels in 1980. Probably different definitions (motorised vs mechanised); do not treat as a single series.
3. India rice HYV share 1969-70: one source gave both 4.5% and 11.5%; excluded. The HYV all-crop areas in the diffusion file are ALL crops, not rice.
4. Fabric output: two tables disagree for 1990-91 (22,930 vs 23,330 m sq m). The Table 7.15 numbers (budget archive) were fetched directly; the 1950-2000 and CICR numbers came through search summaries and the CICR URL was 404 on retrieval.
5. Tractors: FAO series (1981: 417,769) vs older estimates (>500,000 by 1980).
6. Fertiliser kg/ha series differ slightly by compiler (0.49 vs 0.52 in 1950-51; 94.90 vs 94.72 in 1999-00); the 2000-01 value (89.3) is lower than 1999-00 (94.9), suggests different series.
7. Kerala ATM 1993 rests on one weak article. Houseboat counts (400 in 2000; >1,000 in 2005; 1,200 in 2010) come from a low-reliability site and are not in the diffusion file.
8. Pallivasal capacity and first-stage details vary by source.

## Gaps (needed for backtests; not found)
- Kerala HYV share 1980-81, 1990-91 (Kerala Agricultural Statistics; Indiastat paywalled).
- Kerala fleet 1960-1975 and 1985-2000 by mechanised/motorised (CMFRI censuses 1980, 1990 data; Kurien 1985 EPW).
- Coir: dates of first defibering mill, motorised ratt, power loom matting; number of mills by year (Coir Board annual reports 1960s-70s).
- Cashew: shelling/roasting technology dates and mechanised share.
- Rubber: Kerala yield and clonal share 1950-1990 (Rubber Board Statistical Profile).
- Kerala per-capita electricity before 2009 and electrification rates; wind (Kanjikode/Ramakkalmedu) dates.
- Kerala telephone density 1991-2011 (DoT/TRAI state tables; RBI Handbook tables 117/129/142, direct download blocked by proxy).
- Powerloom counts in India/Kerala; Kerala handloom share.
- Paper (Punalur 1931, Velloor), Travancore Rayons 1946, Cochin Refinery 1966, Cochin Shipyard, Keltron, Infopark, UPI, CBS: unverified from recall or blank.
- All labour/capital ratios.

## Retrieval issues
RBI and indiabudget PDFs mostly returned 403/empty through the proxy; Indiastat tables are paywalled; only one indiabudget HTML page (TAB715) was fetched directly. Downloads in `/tmp/claude-0/prod_dl3/` (not committed).
