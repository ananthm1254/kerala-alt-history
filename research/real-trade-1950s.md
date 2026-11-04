# Real trade of Travancore-Cochin and Kerala, c. 1950-56 (T-0092 Part A)

Purpose: the real record behind the econ engine's export shares (`sim/params/econ_external.yaml`). Every line is
sourced and tagged `[S]` checked, `[W]` weak, `[C]` conflicting, `[?]` not found (AGENTS.md rule 4). "Not found" is
recorded as such: the engine's shares are grade C and stay grade C where this file finds nothing.

Tags mean:
- `[S]` the words are on a page I fetched, and the figure is quoted from it;
- `[W]` a secondary compilation, an arithmetic step of mine, or a figure seen only in a search extract that I could
  not re-fetch and therefore could not check word for word;
- `[C]` sources disagree;
- `[?]` searched and not found.

## Sources (fetched, except where marked)

- **S1** Mohammad Shoeb Ansari, "Rubber industry of India: Post independence to pre-reform period", *International
  Journal of Commerce and Economics* 1(2), 2019, pp. 35-37.
  `https://commercejournal.in/assets/archives/2019/vol1issue2/4-3-16-113.pdf` (PDF fetched, text extracted).
  Contains Table 1 (area, production, yield, 1948-49 to 1987-88) and Table 2 (production, consumption, imports of
  natural and synthetic rubber).
- **S2** V. R. Pillai, "Agricultural Price Variations and Price Support Policies: A Case Study of Travancore-Cochin",
  *Indian Journal of Agricultural Economics*, October-December 1956.
  `https://doi.org/10.22004/ag.econ.297071` (landing page fetched; the full text is served on it).
  Gives 1950 acreage and output of the Travancore-Cochin plantations and 1953-54 output values. The specific figures
  below are tagged `[W]` because they were read in the search extract of the same page and I did not re-read the table
  word for word after the fetch.
- **S3** *Report on the Administration of Travancore-Cochin for the year 1124 M.E. (17 August 1948 - 16 August 1949)*,
  Government Press, Trivandrum. Digital Library of India copy, full text:
  `https://archive.org/stream/in.ernet.dli.2015.51613/2015.51613.Report-On-The-Administration-Of-Travancore-Cochin-1950_djvu.txt`
  (fetched, 730,584 characters). Chapters on customs and export duty, forests, minerals, cottage industries, fisheries,
  plantations. The year is 1948-49, the nearest administration report with a full text online; it is one to two years
  before the window and is used only where a structural fact (what was exported, where coffee went, the monazite ban)
  is at issue, not for 1950-56 levels.
- **S4** Government of India, *Second Five Year Plan*, chapter 13, "Programme for Agriculture".
  `https://agritech.tnau.ac.in/govt_schemes_services/fiveyrsplans/2planch13.htm` (fetched, HTML to text).
  All-India 1950-51 output and 1960-61 targets for pepper, cashew, tea, coffee, coconut oil, arecanut.
- **S5** Kerala budget speech, 1958-59 (presented 1958).
  `https://www.budget.kerala.gov.in/build/budget_speech/1958/1958.pdf` (PDF fetched, text extracted).
  Gives 1955-56 values of Kerala's export commodities, agricultural and industrial production, Cochin Port's 1956 and
  1957 exports of coir, cashew and pepper, and a January 1956 - January 1958 price index. "Kerala" here is the state
  from 1 November 1956 and therefore includes Malabar, which Travancore-Cochin did not.
- **S6** US Department of State, *Foreign Relations of the United States, 1948*, vol. I, part 2, document 101
  (memorandum on atomic energy materials, 1948). `https://history.state.gov/historicaldocuments/frus1948v01p2/d101`
  (fetched). The monazite export ban.
- **S7** *Foreign Relations of the United States, 1951*, vol. I, document 240.
  `https://history.state.gov/historicaldocuments/frus1951v01/d240` (fetched). The Indian Atomic Energy Act of 1948 as
  the basis of the embargo on atomic-energy materials.

Not used as a source: `dyuthi.cusat.ac.in/purl/3763` (a thesis giving Kerala's 1953-54 natural-rubber output as
19,759 t, 91.53% of India's) — the host did not respond when fetched (Windows error 10060), so the figure cannot be
checked and is not used below.

## 1. Rubber (the first question)

**Output.**
- India's natural rubber production: 1948-49 **15,394 t**; 1949-50 **15,944 t**; 1950-51 **15,830 t**; 1955-56
  **23,730 t**. `[S]` S1, Table 1.
- "Natural and synthetic rubber is the basic raw material for manufacturing rubber products. Most of the production,
  however, comes from Kerala." `[S]` S1. The same page: of 3.7 lakh hectares under rubber, 3.05 lakh are held by about
  3.5 lakh small growers, "who hold 80 percent of the rubber output and constitute nearly 99.86 per cent of the
  growers"; 487 estates above 20 hectares hold 65,000 hectares. `[S]` S1. (That is the post-independence structure, not
  a 1950 figure.)
- Travancore-Cochin's rubber output in 1950: **29,697,920 lb**, on **136,278 acres**. `[W]` S2 (search extract).
  29,697,920 lb x 0.45359237 kg/lb = **13,470 t** — my conversion `[W]`. That is 85% of India's 15,830 t for 1950-51
  and is consistent with S1's "most of the production comes from Kerala" `[S]`/`[W]` arithmetic.
- Travancore-Cochin rubber in 1953-54: **1,37,400 acres**, output value **Rs 5.45 crore**. `[W]` S2 (search extract).

**How much went to Indian manufacturers outside the state.** No source states a bilateral rubber flow, and none of the
sources mentions rubber exports abroad at all. What the sources do establish:
- India's natural-rubber **consumption** was **19,854 t** in 1950-51 and **28,445 t** in 1955-56. `[S]` S1, Table 2.
- India's natural-rubber **imports** were **4,170 t** in 1950-51 and **4,428 t** in 1955-56. `[S]` S1, Table 2.
- "The production of rubber has been increasing gradually during the years but has not kept pace with the increasing
  requirements in the country"; the paper's abstract says "the economy has largely been dependent of the import of
  rubber". `[S]` S1.
- Arithmetic: 1950-51 production 15,830 t + imports 4,170 t = 20,000 t against consumption 19,854 t; 1955-56
  23,730 + 4,428 = 28,158 t against 28,445 t. Domestic production was fully absorbed at home in both years `[W]`
  (my arithmetic on `[S]` figures). There was no exportable surplus, so Travancore-Cochin's ~13,000-14,000 t of the
  early 1950s went to Indian consumers — in practice the tyre and rubber-goods makers of Bombay, Calcutta and Madras
  `[W]` (not stated by any source; inference from the consumption/production gap).
- India's rubber exports abroad in 1950-56: `[?]`. S1 has no exports column and no sentence on exports; no Rubber
  Board series was reachable. The `[W]` inference above is that they were negligible-to-zero because India was a net
  importer throughout.
- The state regulated the trade: "Cochin Rubber (Production and Marketing) Act, XXXI of 1124". `[S]` S3 (list of
  enactments). Rubber was one of the "main commodities of export through land and sea customs" of
  Travancore-Cochin in 1124 M.E. (1948-49) — but "export" in that report is the customs boundary, which for
  Travancore-Cochin included the land and sea trade with the Indian Union, not only overseas trade (see section 3). `[S]`
  S3.

**Implication for the engine.** Rubber's `export_share` (share of output sold outside Kerala) is close to 1, almost all
to the rest of India, and the share sent abroad is close to 0 in 1950-56. Recommendation in
`collab/reports/T-0092.md`.

## 2. The other commodities

### Pepper
- India's black pepper production 1950-51: **26,000 t**; 1960-61 target **32,000 t**. `[S]` S4.
- Travancore-Cochin output: `[?]`. It is named as a crop of the "lesser uplands" of the state. `[S]` S3 (physical
  description), but no tonnage.
- Exports abroad: Cochin Port exported **2.13 lakh cwts (10,820 t), Rs 3.52 crore** of pepper in **1956**. `[S]` S5.
  That is the port's overseas trade and includes Malabar pepper brought to Cochin. In 1957 the same table gives 2.73
  lakh cwts, Rs 3.07 crore. `[S]` S5.
- Sales to the rest of India: `[?]`.
- The customs list of Travancore-Cochin's main exports includes pepper, and the export duty on it was raised from
  Rs 10 to Rs 15 per candy of 500 lb in 1124 M.E. `[S]` S3. That duty was a customs duty on the state's boundary, so it
  does not separate the Indian Union from overseas buyers. `[S]` S3.
- Main destinations: `[?]`. The 1958 speech shows the price of pepper falling to 59 (Jan 1956 = 100) by January 1958 and
  calls pepper a major export commodity. `[S]` S5.

### Tea
- India's tea production 1950-54: **613-644 million lb**; exports **427-470 million lb**; 1960-61 target 700 million lb
  production, 470-500 million lb exports. `[S]` S4. So roughly two-thirds of Indian tea was exported abroad `[W]`
  (my arithmetic).
- Travancore-Cochin tea output in 1950: **50,340,000 lb** (22,833 t, my conversion) on **81,170 acres**. `[W]` S2
  (search extract). 1953-54: **83,400 acres**, output value **Rs 11.18 crore**. `[W]` S2.
- "Extensive tea and cardamom plantations have sprung up on most of the higher elevations". `[S]` S3.
- Export or local sale: "The duty on tea is assessed at the time of its removal from the factories whether for export
  or for local sales." `[S]` S3 — the duty was the same either way, so the report does not split the two.
- Destinations: `[?]` (UK/London auctions is the standard story but no fetched source says it, so it is not recorded as
  a fact here).
- Shares of output sold outside the state: `[?]`.

### Coffee
- "No coffee is cured in the estates in the Ranges, but pulped coffee is exported to curing yards in the Indian
  Dominion for curing, where duty is assessed but refunded to the State Government." `[S]` S3. This is a direct
  statement that Travancore-Cochin's coffee went to the rest of India (in 1948-49), not abroad.
- India's coffee production: **25,000 t**, with a Coffee Board plan to 48,000 t. `[S]` S4.
- Travancore-Cochin acreage 1950: **5,694 acres**. `[W]` S2 (search extract). Output `[?]`.
- Coffee is named as a Cochin plantation crop alongside rubber, tea and cardamom. `[S]` S3.

### Cardamom
- "Extensive tea and cardamom plantations have sprung up on most of the higher elevations". `[S]` S3.
- Cardamom is also a forest product: "Firewood, charcoal, cardamom, sandal, bamboos, etc., are some of the most important
  items of minor forest produce". `[S]` S3. The right to collect and remove minor forest produce in Cochin was leased
  for 1123 and 1124 at Rs 25,575 a year. `[S]` S3. Land under the special Cardamom rules assigned in 1124: **22.79
  acres**. `[S]` S3.
- Output, exports, rest-of-India sales, destinations: `[?]`.

### Coir and coir products
- Coir is one of the "main commodities of export through land and sea customs", and "the bulk of the export duty was
  realised from the commodities produced from the coconut palm": **Rs 25.46 lakh, 48.6%** of export duty (total export
  duty Rs 52.42 lakh) in 1124 M.E. `[S]` S3.
- It was a cottage industry: "The manufacture of coir has always been a domestic occupation in the coastal areas"; the
  Government advanced Rs 15,000 each to new societies at Cherai and Kumbalanghy, and the Cochin Central Coir
  Co-operative Marketing Society at Mattaikheri received a free grant for staff and godown rent. `[S]` S3.
- Cochin Port exported **13.12 lakh cwts (66,650 t), Rs 9.24 crore** of coir in **1956**; 1957: 12.13 lakh cwts,
  Rs 6.44 crore. `[S]` S5.
- Travancore-Cochin output of coir and coir yarn: `[?]`. A "Survey of Production and Trade in Coir Yarn" was one of the
  post-war reconstruction schemes. `[S]` S3 (that the survey was undertaken, not its result).
- Sales to the rest of India and destinations abroad: `[?]`.

### Cashew kernels
- Cashew is **absent** from the 1124 M.E. customs list of Travancore-Cochin's main exports ("arecanuts, cocoanuts,
  coir, copra, cocoanut oil, cocoanut punnac, ginger, pepper, tea, cardamom, rubber, prawn and hides"). `[S]` S3. That
  is a fact about the list, not proof that none was shipped.
- By 1956, cashew was Cochin Port's largest of the three named earners: **6.68 lakh cwts (33,900 t), Rs 11.35 crore**
  in 1956; 1957: 5.31 lakh cwts, Rs 9.75 crore. `[S]` S5. The unit is cwts of kernels; the raw nut was imported from
  Africa and processed in Quilon/Kollam (widely stated, but not in these sources, so not recorded).
- India's cashewnut production 1950-51: **60,000 t**; 1960-61 target 80,000 t. `[S]` S4.
- Travancore-Cochin output, rest-of-India sales: `[?]`.

### Coconut oil and copra
- Both are in the customs list of main exports; coconut products together paid 48.6% of export duty. `[S]` S3.
- Cesses: **4 annas per cwt on copra crushed** and **one anna per maund on oil seeds** crushed in mills, collected in
  the Cochin area and pooled with the Government of India. `[S]` S3. The copra cess collection fell in 1124 "due to the
  failure of the crop caused by abnormal drought in the previous year". `[S]` S3.
- India's coconut (oil) output 1950-51: **1.3 lakh tons**; 1960-61 target 2.1 lakh tons. `[S]` S4.
- Travancore-Cochin coconuts 1950: **6,63,800 acres**, **1,827.6 million nuts**. `[W]` S2 (search extract).
- Cochin Port 1956 exports of coconut oil/copra: `[?]` — the 1958 speech's three-commodity table covers only coir,
  cashew and pepper.
- Rest-of-India sales: `[?]`.

### Fish (and prawn)
- **Prawn** is in the customs list of main exports. `[S]` S3.
- The state ran a fisheries department with fish curing yards, a deep-sea fishing section and investigations, a model
  fish curing yard, a fish culture station at Airamthengu, fishery schools and a shark liver oil factory. `[S]` S3.
- Fish is a staple food: "Rice, fish and tapioca form the staple food of the people." `[S]` S3.
- Output, exports by volume and value, rest-of-India sales, destinations: `[?]`.

### Timber
- Cochin forests, 1124 M.E.: **21,729 tons of timber, 58,219 tons of firewood and 132,870 bamboos** extracted.
  `[S]` S3. Timber issued to government departments was worth **Rs 2,43,192**; free grants Rs 68,458. `[S]` S3.
- Travancore forest receipts from the sale of royalties and junglewood: **Rs 70.06 lakh** (against Rs 73.63 lakh in
  1123). `[S]` S3.
- Timber was exported and paid duty: "The rate of export duty on timber was revised and fixed at one anna per cubic
  foot on soft wood during the year." `[S]` S3. The quantities exported, and how much went to the rest of India, are
  `[?]`.

### Ilmenite, monazite, zircon, rutile
- 1124 M.E. mineral exports: "The total quantity of minerals exported during the year was **2,91,007 tons and 7 cwts. of
  ilmenite, 37 tons of zircon and 44 tons of rutile**." `[S]` S3. "China clay, mica and white sand were also exported in
  small quantities"; royalty on the sand exported Rs 4,410. `[S]` S3. "The main mineral exported was, as usual,
  ilmenite." `[S]` S3. The Government took over Travancore Minerals Co. Ltd. from 18 June 1949. `[S]` S3.
- Monazite: "Travancore formerly produced about 3,000 tons a year which was shipped to the U.K., U.S., France and
  Germany. In 1947 small sporadic shipments were made only to the U.K. ... but since September 1947 there has been a
  complete ban on exports." `[S]` S6. The Indian Atomic Energy Act of 1948 is "the basis for embargoing the export from
  India of all materials of importance to the development of atomic energy", and monazite sands are named as the
  principal source of thorium. `[S]` S7. Consistently, monazite is **not** in the 1124 export list, which does list
  ilmenite, zircon and rutile. `[S]` S3.
- Destinations of ilmenite: `[?]` (the report does not name buyers; the mineral sands trade was with the UK/US/Europe,
  but that is not in these sources).
- Share of mineral output sold outside the state: high for ilmenite (it was mined for export), effectively zero for
  monazite after September 1947. `[W]` (inference from the export list).

## 3. Travancore-Cochin's total exports and imports

- **Not found.** No fetched source gives Travancore-Cochin's total exports and imports for 1950-56, either foreign or
  with the rest of India. The 1948-49 administration report gives **customs revenue**, not trade values: "The total
  receipts under imports during 1124 was Rs. 18.87 lakhs against 24.48 lakhs in 1123" and "The total export duty
  collected during the year was Rs. 52.42 lakhs against Rs. 64.73 lakhs in 1123". `[S]` S3. Those are duties, not the
  value or volume of trade, and must not be used as trade totals.
- For the whole of Kerala after 1 November 1956, the 1958 budget speech gives: "According to the figures for 1955-56 the
  total value of our export commodities was **Rs. 53.09 crore**; of this no less than **Rs. 47.86 crore** was the prices
  fetched by commercial crops and their bye-products." `[S]` S5. The same speech: "The value of the total production in
  agriculture during 1955-56 in Kerala ... was **Rs. 180 crore**. The total value of industrial production during the
  same year was merely **Rs. 20 crores**." `[S]` S5. "Kerala" here includes Malabar. `[S]` S5 (the speech records the
  state's creation on 1 November 1956).
- So: exports of goods were about **29% of agricultural plus industrial output** in 1955-56 (53.09 / 200) `[W]` (my
  arithmetic), and commercial crops were about 27% of that output `[W]`. This is the only total in the fetched record
  and it is a Kerala total, not a Travancore-Cochin one.
- Balance of trade with the rest of India (coasting trade) for Travancore-Cochin: `[?]`. The Statistical Abstract of
  India 1953-54 (archive.org `in.ernet.dli.2015.85810`) has India-level foreign-trade tables by article and
  coasting-trade totals, but its OCR is not reliable enough to quote commodity values without checking the page image,
  so no figure from it is used here.

## 4. Summary table: share of output sold outside the state

Columns: India = sold to the rest of India; Abroad = sold overseas. Both are shares of the commodity's own output.
Where the source does not split the two, the cell says so.

| Commodity | Sector in the engine | Sold to India | Sold abroad | Source | Tag |
|---|---|---|---|---|---|
| Rubber | plantations | ~1.0 (domestic absorption equalled production; no surplus to export) | ~0 | S1 Table 1-2 + arithmetic | `[W]` |
| Pepper | plantations | `[?]` | at least the 1956 Cochin Port flow (10,820 t; the port also ships Malabar pepper) | S3, S5 | `[S]` for the flow; shares `[?]` |
| Tea | plantations | `[?]` | ~2/3 of Indian tea exported abroad (427-470 of 613-644 million lb) | S4 | `[S]` India; T-C `[?]` |
| Coffee | plantations | ~1.0 (pulped coffee went to Indian curing yards) | ~0 | S3 | `[S]` for 1948-49 |
| Cardamom | plantations | `[?]` | `[?]` | S3 (crop exists) | `[?]` |
| Coir and coir products | coconut_coir | `[?]` | 66,650 t / Rs 9.24 crore via Cochin Port, 1956 | S5 | `[S]` flow; share `[?]` |
| Cashew kernels | cashew | `[?]` | 33,900 t / Rs 11.35 crore via Cochin Port, 1956 | S5 | `[S]` flow; share `[?]` |
| Coconut oil, copra | coconut_coir | `[?]` | `[?]` | S3 | `[?]` |
| Fish, prawn | fisheries | `[?]` | prawn exported (no figure) | S3 | `[?]` |
| Timber | forestry_mining | `[?]` | exported, duty 1 anna/cu ft on soft wood (no figure) | S3 | `[?]` |
| Ilmenite | forestry_mining | `[?]` | 291,007 t (1948-49) | S3 | `[S]` flow; share `[W]` high |
| Monazite | forestry_mining | 0 | 0 after Sept 1947 (ban) | S6, S7 | `[S]` |
| Handloom, tiles | other_traditional | `[?]` | `[?]` | S3 (industries exist) | `[?]` |
| Modern manufactures | modern_mfg | `[?]` | `[?]` | S5 (Rs 20 crore of industrial output, 1955-56) | `[?]` |

## 5. What this means for `econ_external.yaml`

- Rubber is the one commodity where the record is strong enough to move the number: output was absorbed inside India,
  India was a net importer, and nothing in the fetched record shows rubber going abroad. An `export_share` near 1 with
  the partner split weighted to India is what the record supports. The recommended number and split are in
  `collab/reports/T-0092.md`; the parameter file keeps 0.15 until Claude sets it (T-0092 Part B.2).
- For every other commodity the record gives flows (Cochin Port 1956, 1124 M.E. mineral exports) but **not** the
  commodity's output, so it cannot give a share of output. The new lines' shares are grade C judgement, anchored where
  possible: coffee to India (S3), monazite zero (S6/S7), ilmenite high (S3), and the direction of trade for coir,
  cashew and pepper from the port table (S5).
- A real test of the engine's export basket would need the Travancore-Cochin trade statistics or the Indian Rubber
  Statistics volumes, neither of which is online in a form I could fetch and check. That is a gap for a later task, not
  a licence to invent a share here.
