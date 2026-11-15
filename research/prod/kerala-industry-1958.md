# Kerala industry and establishment data, 1958-61 (goods-level production layer)

Compiled 2026-11-15. Outputs: `sim/data/manual/prod_kerala_industry_1958_61.csv` (505 rows) and `sim/data/manual/prod_large_works_1958.csv` (27 rows).
Raw downloads in /tmp/claude-0/prod_dl2/ (not in repo).

## Sources actually opened
| Source | URL | Used for |
|---|---|---|
| Statistical Abstract of Kerala 1959-60 (Dept of Statistics, Trivandrum) | https://archive.org/details/dli.csl.4372 (djvu text https://archive.org/download/dli.csl.4372/4372_djvu.txt; PDF is image-only, page = printed page + 8) | Table 11.1 factories 1959; Table 8.1 Census of Manufacturing Industries 1958; 16.2/16.3 co-ops; 22.1/22.2 toddy/arrack; 27.3 plan spend; 28.2 exports; 30.6 marine fish |
| Statistical Abstract of Kerala 1958-59 | https://archive.org/details/dli.csl.4472 | Table 11.1 factories 1958 (OCR text only) |
| Kerala District Gazetteers: Quilon (1964) dli.csl.3223; Ernakulam (1965) dli.csl.3235; Trivandrum (1962) dli.csl.3240; Trichur (1962) dli.csl.3246; Alleppey (1975) dli.csl.3214 | https://archive.org/details/dli.csl.NNNN | large works, cashew context |

## What is solid
- Factories Act returns 1958 and 1959 for all industries (registered, submitting returns, average daily workers, non-returning factories with official worker estimate). Grand totals cross-check: 1959 registered 1150+469+639=2258; workers 58,668+29,987+1,957=90,612; estimated 22,769+41,347+3,486=67,602. Total 1959 factory employment about 158,200 (returns plus estimates); 1958 about 165,800 (92,889+72,901).
- Census of Manufacturing Industries 1958 Table 8.1 (163 factories, 135 in table, 25,972 persons, value added Rs 82.72 million, productive capital Rs 242.3 million, ex-factory output Rs 270.7 million). Column sums and the value-added identity checked. Read from the page image, not OCR.
- Co-op coir/handloom 1959-60, toddy 1957-60, marine fish landing 1959-60 (154,142 t, Rs 28.69 million), exports 1956-60 (cashew kernels 25.9 to 36.7 thousand t; coir 79.0/68.0/71.1 thousand t foreign 1956-59).
- Gazetteer firm facts (capital, employment, capacity) are quoted with page; but dates are c.1960-64, not 1958.

## Uncertain
- Table 11.1 text is OCR. Row alignment for small rows (blank dash columns) may be shifted. Treat per-industry rows as +/-; totals reconcile.
- 1958 table's OCR does not separate 2m(i)/2m(ii)/s85 classes; 1959 does. Comparing 1958 vs 1959 rows by industry is therefore only valid on the sum of 1959 classes (e.g. cashew 1959 registered 14+156=170 vs 173 in 1958; coir 52+75+31=158 vs 153; cotton mills 262 vs 231).
- "Cotton mills" in the Factories Act include very small power/handloom-type units (2m(ii), s85); not comparable with real mills. Coir "factories" include mat and matting units, not only yarn spinning (yarn spinning is mostly household/co-op).
- Coir exports 1959-60 N.A. in source. The tonnage rows mix coir yarn, mats and fibre products.
- Gazetteer FACT capacity wording: stage-1 added 66,000 t ammonium sulphate "in addition to existing" 44,000 t superphosphate; stage-3 text says AS goes from 100,000 to 200,000 t. Recorded the stage-3 "from" figures as total c.1963.
- Plan Table 27.3 (Industry and Mining) was read from a small page image; moderate confidence.
- Cement factory row in works file: name and place not verified.

## Gaps (not found; no number invented)
- Annual Survey of Industries / Census of Indian Manufactures 1959, 1960, 1961 for Kerala: not located on archive.org (searches by title returned only later Calcutta-library ASI volumes, not checked). No Kerala fixed capital, wages, value added by industry beyond Census of Manufacturing Industries 1958 (covers only 163 factories). Next try: ASI 1959-61 State volumes (CSO), IIT/Gokhale-type digitisations, Planning Commission "Techno-Economic Survey of Kerala" (NCAER 1960-61, cited in Quilon gazetteer p.189; probably a rich source).
- Census of India 1961 Kerala industrial tables (workers by industry, household vs non-household): Part 7-A "Selected Crafts" exists (archive id censusofindia1960000unse, 1.0 MB text, NOT read), and Part II-B(i) General Economic Tables not found. Existing repo file kerala_census1961_edu_activity.csv holds some Census 1961 data.
- Handloom: number of looms and weavers outside co-ops: not found (only co-op societies 386, members 48,204). Beedi: workers appear only as Factories Act figures (1958: 86 factories, 1,122 returning + 1,836 estimated; 1959 power + non-power see rows). Tiles: only factory-act rows (1959: 152+55 ... see CSV).
- Fishing: number of fishermen, boats, mechanised boats, Indo-Norwegian Project data not found; Trichur and Trivandrum gazetteers mention fishing centres and Swedish experts but not read in detail.
- Coir: number of spinners/ratts, co-op output, export value not read; Alleppey gazetteer (112 coir factories at 31 Dec 1964) not extracted.
- Large works not covered: Kerala Soaps (Trichur), Malabar works (Feroke tiles, Western India Plywoods Baliapatam, Mavoor Gwalior Rayons (founded after 1958, unverified)); Kozhikode and Cannanore gazetteers on archive.org have garbage OCR (Arabic script) and need another route. Commonwealth Trust, Travancore Cements founding date, Cochin shipyard and TCC founding year not verified. Malabar and South Canara not covered at all in establishment data.
- Table 8.2 (district-wise distribution of factories 1959) is in the abstract, p.38, but not transcribed.

## Contradictions with existing project text
- research/real-1957-industry-steers.md merge notes already corrected Premier Tyres (production 27 May 1962); gazetteer confirms. FACT gazetteer says planned/erected 1944-47. Nothing new contradicting the baseline, but cashew workforce: the gazetteer's "about 100,000 workers directly and in ancillary industries" vs Factories Act total about 65,600 (1959) and 67,400 (1958) cashew workers.
